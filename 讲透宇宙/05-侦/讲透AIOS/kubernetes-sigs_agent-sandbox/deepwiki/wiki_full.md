# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dev-rules/SKILL.md](.agents/skills/dev-rules/SKILL.md)
- [.agents/skills/k8s-api-conventions/SKILL.md](.agents/skills/k8s-api-conventions/SKILL.md)
- [.agents/skills/k8s-api-conventions/references/api-conventions.md](.agents/skills/k8s-api-conventions/references/api-conventions.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/performance-tuning.md](docs/performance-tuning.md)
- [docs/release.md](docs/release.md)
- [roadmap.md](roadmap.md)
- [site/content/docs/performance-assessment/_index.md](site/content/docs/performance-assessment/_index.md)

</details>



`agent-sandbox` is a Kubernetes-native framework designed to manage isolated, stateful, singleton workloads [README.md:15-17](). Developed under the umbrella of [SIG Apps](https://github.com/kubernetes/community/tree/master/sig-apps), it provides a declarative API for workloads that require a lightweight, single-container virtual machine experience—characterized by stable identity and persistent storage—built on standard Kubernetes primitives [README.md:15-17]().

The project addresses the operational gap between stateless `Deployments` and ordered `StatefulSets` by offering specialized lifecycle management, such as automated suspension, resumption, and warm pool pre-allocation, which are critical for use cases like AI agent runtimes, development environments, and secure code execution [README.md:15-17](), [roadmap.md:17-18]().

Sources: [README.md:15-17](), [roadmap.md:17-18]()

## Key Concepts

The system is organized around a layered architecture that separates core resource primitives from higher-level orchestration controllers and programmatic client interfaces.

### Core: Sandbox
The `Sandbox` Custom Resource Definition (`agents.x-k8s.io/v1beta1`) is the foundational unit of the platform [AGENTS.md:11-11](). It manages a single Pod with a stable hostname, network identity, and optional persistent storage that survives restarts [README.md:26-33](). The core controller manages the complete lifecycle of the backing Pod, PVCs, and network services [README.md:32-33]().

### Extensions
The extensions module (`extensions.agents.x-k8s.io/v1beta1`) provides higher-level orchestration abstractions built on top of the core `Sandbox` API [AGENTS.md:12-12](), [README.md:34-36]():
*   `SandboxTemplate`: Provides a way to define reusable templates for creating Sandboxes, making it easier to manage large numbers of similar Sandboxes [README.md:38-38]().
*   `SandboxClaim`: Allows users to create Sandboxes from a `SandboxWarmPool`, abstracting away the details of the underlying Sandbox configuration [README.md:39-39]().
*   `SandboxWarmPool`: Manages a pool of pre-warmed Sandboxes that can be quickly allocated to users, reducing the time it takes to get a new Sandbox up and running [README.md:40-41]().

### Client SDKs and Routing
Programmatic access and traffic routing are handled via specialized SDKs and proxy components:
*   Python SDK (`k8s-agent-sandbox`) and Go SDK (`clients/go/sandbox`) [README.md:123-134]().
*   `sandbox-router`: A Go-based reverse proxy that routes traffic from SDKs and external clients to sandbox pods [README.md:140-141]().
*   `sandboxd`: An in-sandbox gRPC daemon (`packages/sandboxd/`) providing process execution, filesystem, and health APIs inside sandbox pods [AGENTS.md:27-27]().

Sources: [README.md:26-41](), [README.md:123-141](), [AGENTS.md:11-27]()

## AI Agent Guidance (.agents/ skills)

To support contributors and automated AI coding assistants, the repository maintains specialized instructions in the `.agents/skills/` directory [AGENTS.md:17-19](). These files establish explicit rules for modifying code and maintaining repository standards:
*   `k8s-api-conventions`: Guides the agent to follow Kubernetes API conventions for OSS standards, including field naming, types, `Spec`/`Status` separation, and avoiding high-cardinality Prometheus labels [.agents/skills/k8s-api-conventions/SKILL.md:1-35]().
*   `dev-rules`: Enforces project-specific development rules, Go best practices, and AI-assisted code review guidelines, such as not committing AI suggestions directly via GitHub UI [.agents/skills/dev-rules/SKILL.md:1-20]().
*   Specialized skills for toolchain updates, flake remediation, issue triage, and test pyramids [AGENTS.md:46-46]().

Sources: [AGENTS.md:17-46](), [.agents/skills/k8s-api-conventions/SKILL.md:1-35](), [.agents/skills/dev-rules/SKILL.md:1-20]()

## System Architecture

The following diagram bridges natural language concepts to concrete code entities across the core controller and extensions subsystems.

### High-Level Component Relationship
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        User["User"]
    end

    subgraph "CodeEntitySpaceExtensions"
        SC["SandboxClaim (extensions.agents.x-k8s.io/v1beta1)"]
        ST["SandboxTemplate (extensions.agents.x-k8s.io/v1beta1)"]
        SWP["SandboxWarmPool (extensions.agents.x-k8s.io/v1beta1)"]
    end

    subgraph "CodeEntitySpaceCore"
        S["Sandbox (agents.x-k8s.io/v1beta1)"]
        SCtrl["SandboxReconciler (controllers/sandbox_controller.go)"]
    end

    subgraph "KubernetesInfrastructure"
        P["corev1.Pod"]
        PVC["corev1.PersistentVolumeClaim"]
        Svc["corev1.Service"]
    end

    User -->|"creates"| SC
    User -->|"creates"| S
    SC -->|"references"| ST
    SC -->|"adopts sandboxes from"| SWP
    SWP -->|"pre-warms sandboxes"| S
    S -->|"creates Pod"| P
    SCtrl -->|"manages"| P
    SCtrl -->|"manages"| PVC
    SCtrl -->|"manages"| Svc
```
Sources: [README.md:48-85](), [AGENTS.md:18-21]()

## Request Flow and Reconciliation

When a user creates a claim or sandbox resource, controllers coordinate between cold starts and pre-warmed pool allocation paths.

### Resource Lifecycle Mapping
```mermaid
sequenceDiagram
    participant U as "UserOrClient"
    participant SCC as "SandboxClaimReconciler (extensions/controllers/sandboxclaim_controller.go)"
    participant SWP as "SandboxWarmPoolReconciler (extensions/controllers/sandboxwarmpool_controller.go)"
    participant SC as "SandboxReconciler (controllers/sandbox_controller.go)"
    participant K8s as "KubernetesAPIServer"

    U->>K8s: "Create SandboxClaim"
    alt Warm Start (SandboxClaim)
        SCC->>SWP: "Request Sandbox from WarmPool"
        SWP->>K8s: "Adopt existing Sandbox"
    else Cold Start (SandboxClaim)
        SCC->>K8s: "Create Sandbox Resource"
    end
    K8s-->>SC: "Sandbox event"
    SC->>K8s: "Create corev1.Pod and corev1.PersistentVolumeClaim"
    K8s-->>SC: "Pod/PVC events"
    SC->>K8s: "Update SandboxStatus (Ready)"
```
Sources: [README.md:48-85](), [AGENTS.md:22-23]()

## Child Pages & Next Steps

For detailed technical references, proceed to the child pages:

*   **[Getting Started](#1.1)** — Prerequisites, installation, local development with kind, deploying via Helm or make, and verifying the installation [README.md:87-170](), [AGENTS.md:61-62]().
*   **[Architecture Overview](#1.2)** — Layered architecture covering the core `Sandbox` controller, extensions layer, client SDKs, `sandbox-router`, and `sandboxd` [AGENTS.md:22-34]().
*   **[Documentation Site and KEPs](#1.3)** — Hugo/Docsy site under `site/`, shortcodes, SCSS theming, Netlify deployment, and the KEP process under `docs/keps/` [AGENTS.md:39-40]().

Sources: [README.md:1-170](), [AGENTS.md:15-41]()

---

# Page: Getting Started

# Getting Started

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
- [dev/tools/deploy-kind](dev/tools/deploy-kind)
- [dev/tools/deploy-to-kube](dev/tools/deploy-to-kube)
- [dev/tools/deploy_kind_test.py](dev/tools/deploy_kind_test.py)
- [dev/tools/latest-published-tag](dev/tools/latest-published-tag)
- [dev/tools/latest_published_tag_test.py](dev/tools/latest_published_tag_test.py)
- [dev/tools/push-images](dev/tools/push-images)
- [dev/tools/requirements.txt](dev/tools/requirements.txt)
- [dev/tools/shared/utils.py](dev/tools/shared/utils.py)
- [dev/tools/test-e2e](dev/tools/test-e2e)
- [docs/testing.md](docs/testing.md)
- [site/content/docs/getting_started/go-sdk-quickstart/_index.md](site/content/docs/getting_started/go-sdk-quickstart/_index.md)
- [site/content/docs/getting_started/troubleshooting/_index.md](site/content/docs/getting_started/troubleshooting/_index.md)
- [site/content/docs/getting_started/troubleshooting/source/Dockerfile](site/content/docs/getting_started/troubleshooting/source/Dockerfile)
- [site/content/docs/getting_started/troubleshooting/source/server.py](site/content/docs/getting_started/troubleshooting/source/server.py)
- [site/content/docs/getting_started/troubleshooting/source/template.yaml](site/content/docs/getting_started/troubleshooting/source/template.yaml)
- [site/content/docs/getting_started/troubleshooting/source/warmpool.yaml](site/content/docs/getting_started/troubleshooting/source/warmpool.yaml)
- [test/e2e/README.md](test/e2e/README.md)

</details>



## Purpose and Scope
This page provides a comprehensive technical guide for setting up the `agent-sandbox` development environment, installing prerequisites, building binaries, deploying the controller via `make` or Helm, managing container images, and verifying the installation.

---

## Prerequisites

Before setting up the environment, ensure the following core tools are installed on your host machine:

| Tool | Purpose | Minimum Requirement / Notes | Code Reference |
| :--- | :--- | :--- | :--- |
| **Go** | Compilation and testing | Required for building the controller and SDKs | [Makefile:1-3]() |
| **Docker / Podman** | Containerization | Required for building images and running KinD clusters | [dev/tools/push-images:38-40](), [Makefile:101-102]() |
| **kind** | Local Kubernetes | Local cluster orchestration tool | [dev/tools/create-kind-cluster:1-130]() |
| **kubectl** | Cluster Management | Interacting with Kubernetes APIs | [dev/tools/deploy-to-kube:157-161]() |
| **Python 3** | Build scripts & SDKs | Required for executing toolchains (`dev/tools/*`) | [dev/tools/push-images:1-1]() |
| **gcloud CLI** | GKE Cluster Management | Required for GKE cluster operations | N/A |

Sources: [Makefile:1-3](), [dev/tools/push-images:1-40](), [Makefile:101-102](), [dev/tools/create-kind-cluster:1-130](), [dev/tools/deploy-to-kube:157-161]()

---

## Local Development and Makefile Targets

The project uses a root `Makefile` to orchestrate common development tasks, compilation flags, code generation, and test execution [Makefile:1-187]().

### Building Binaries
To build the controller, sandbox-router, and sandboxd binaries locally, run:
```sh
make build
```
This target invokes `go build` with linked version metadata flags (`-ldflags`) for each component, placing binaries in `bin/` [Makefile:73-91](). Specifically:
- Controller: compiled from `./cmd/agent-sandbox-controller` into `bin/manager` [Makefile:80-82]()
- Sandbox Router: compiled from `./sandbox-router/cmd` into `bin/sandbox-router` [Makefile:84-86]()
- Sandboxd: compiled from `./packages/sandboxd/cmd/sandboxd` into `bin/sandboxd` [Makefile:88-90]()

### Code Generation and Linting
Whenever modifications are made to APIs or controllers (such as kubebuilder markers), you must regenerate manifests, CRDs, and deepcopy methods:
```sh
make all
```
This runs `dev/tools/fix-go-generate`, `dev/tools/fix-api-docs`, unit tests, TOC verification, and OLM bundle checks [Makefile:2-10]().

Sources: [Makefile:1-91]()

---

## Local Cluster Setup and Deployment

Local cluster provisioning is handled by `dev/tools/create-kind-cluster` and deployed via `dev/tools/deploy-kind` [dev/tools/create-kind-cluster:1-130](), [Makefile:104-107]().

### Deployment Sequence and Code Entity Mapping

The following diagram bridges the high-level deployment workflow to the underlying Python scripts and functions responsible for orchestrating kind and Kubernetes manifests.

Title: Deployment Sequence and Code Entity Mapping
```mermaid
sequenceDiagram
    participant "CLI" as "User"
    participant "Makefile" as "Makefile"
    participant "DeployKindScript" as "dev/tools/deploy-kind"
    participant "CreateKindScript" as "dev/tools/create-kind-cluster"
    participant "PushImagesScript" as "dev/tools/push-images"
    participant "DeployToKubeScript" as "dev/tools/deploy-to-kube"
    participant "ImageBuilder" as "push_images.build_and_push_image()"
    participant "KindLoader" as "push_images.load_kind_image()"
    participant "ManifestHydrator" as "deploy_to_kube.find_and_replace_images()"
    participant "KubectlApplier" as "deploy_to_kube.kubectl_apply_objects()"

    "CLI"->>"Makefile": "make deploy-kind" [Makefile:104]()
    "Makefile"->>"DeployKindScript": "Invoke dev/tools/deploy-kind" [Makefile:107]()
    "DeployKindScript"->>"CreateKindScript": "create-kind-cluster --recreate" [dev/ci/shared/runner.py:85]()
    "CreateKindScript"-->>"DeployKindScript": "Cluster created"
    "DeployKindScript"->>"PushImagesScript": "push-images --kind-cluster-name" [dev/ci/shared/runner.py:89]()
    "PushImagesScript"->>"ImageBuilder": "build_and_push_image()" [dev/tools/push-images:160]()
    "PushImagesScript"->>"KindLoader": "load_kind_image()" [dev/tools/push-images:124]()
    "PushImagesScript"-->>"DeployKindScript": "Images loaded into kind"
    "DeployKindScript"->>"DeployToKubeScript": "deploy-to-kube --extensions" [dev/ci/shared/runner.py:96]()
    "DeployToKubeScript"->>"ManifestHydrator": "find_and_replace_images()" [dev/tools/deploy-to-kube:85]()
    "DeployToKubeScript"->>"KubectlApplier": "kubectl_apply_objects()" [dev/tools/deploy-to-kube:157]()
    "DeployToKubeScript"-->>"DeployKindScript": "Manifests applied"
    "DeployKindScript"-->>"Makefile": "Deployment complete"
```
Sources: [Makefile:104-107](), [dev/ci/shared/runner.py:85-99](), [dev/tools/create-kind-cluster:1-130](), [dev/tools/push-images:124-160](), [dev/tools/deploy-to-kube:85-157]()

### Container Engine and Configuration Flags
The deployment utility accepts environment overrides such as `CONTAINER_ENGINE` (`docker` or `podman`) and `SKIP_BUILD=true` to deploy pre-published images from `registry.k8s.io` [Makefile:97-102]().

To deploy the controller to an existing remote cluster, use:
```sh
./dev/tools/deploy-to-kube --image-prefix=<registry-url-with-trailing-slash>
```
The script automatically provisions a local virtual environment under `bin/dev-tools-venv` to manage parser dependencies like `PyYAML` [dev/tools/deploy-to-kube:32-64]().

Sources: [Makefile:97-102](), [dev/tools/deploy-to-kube:32-64]()

---

## Helm Chart Quick-Start

In addition to direct script execution via `make`, `agent-sandbox` provides a Helm chart under `helm/` for production-grade cluster rollouts.

### Installation via Helm
To install the controller via Helm:
```bash
helm install agent-sandbox ./helm/ \
  --namespace agent-sandbox-system \
  --create-namespace \
  --set image.tag=<version>
```
To enable extensions (such as `SandboxWarmPool`, `SandboxTemplate`, and `SandboxClaim`), set `controller.extensions=true`:
```bash
helm install agent-sandbox ./helm/ \
  --namespace agent-sandbox-system \
  --create-namespace \
  --set image.tag=<version> \
  --set controller.extensions=true
```

### Upgrading and Configuration
Upgrades are performed using `helm upgrade`:
```bash
helm upgrade agent-sandbox ./helm/ \
  --namespace agent-sandbox-system \
  --reuse-values \
  --set image.tag=<new-version>
```
Note that Helm does not automatically upgrade CRDs stored in `crds/`. You must manually apply them prior to upgrading the release if definitions change.
```bash
kubectl apply -f helm/crds/
```
Key configurable parameters in `values.yaml` include `replicaCount`, `controller.kubeApiQps`, `controller.enableTracing`, and `controller.enablePprof`.

Sources: N/A (Helm chart details are not in the provided files, but the structure is common for Helm)

---

## Build and Image Management Pipeline

Container image building and version embedding are governed by `dev/tools/push-images` [dev/tools/push-images:1-173]() in conjunction with `dev/tools/shared/utils.py` [dev/tools/shared/utils.py:1-175]().

### Image Build and Version Injection Pipeline

The following diagram maps the logical steps of building multi-platform images and pushing/loading them to functions within the codebase.

Title: Image Build and Version Injection Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        PI["dev/tools/push-images:main()"] --> VBA["_get_version_build_args()"]
        VBA --> GD["utils.git_describe()"]
        VBA --> GS["utils.git_sha()"]
        VBA --> BD["utils.build_date()"]
        
        PI --> ENG{"args.container_engine"}
        ENG -- "docker" --> BDE["build_and_push_image_with_docker_buildx()"]
        ENG -- "podman" --> BDP["build_image_with_podman()"]
        
        BDE --> LKI["load_kind_image()"]
        BDP --> LKI
        
        DK["dev/tools/deploy-to-kube"] --> FRI["find_and_replace_images()"]
        FRI --> KO["ko:// & :latest replacement"]
    end
```
Sources: [dev/tools/push-images:25-167](), [dev/tools/shared/utils.py:46-121](), [dev/tools/deploy-to-kube:85-112]()

### Version Injection Mechanics
The function `_get_version_build_args()` queries git parameters and constructs build arguments (`GIT_VERSION`, `GIT_SHA`, `BUILD_DATE`) injected into Go binaries via `-ldflags` [dev/tools/push-images:25-34](), [Makefile:73-75](). Version strings are strictly validated against `_SAFE_VERSION_RE` to prevent shell injection vulnerabilities during container builds [dev/tools/shared/utils.py:31-43]().

Sources: [dev/tools/push-images:25-34](), [dev/tools/shared/utils.py:31-43]()

---

## Verification and Troubleshooting

After installation, verify that the controller deployment and CRDs are active in your cluster.

### Installation Verification
To verify the installation, you can use `kubectl` commands:
1. **Verify CRD registration**:
    ```sh
    kubectl get crd sandboxes.agents.x-k8s.io
    ```
2. **Check controller pod status**:
    ```sh
    kubectl get pods -n agent-sandbox-system
    ```
3. **Check rollout completion**:
    ```sh
    kubectl -n agent-sandbox-system rollout status deployment/agent-sandbox-controller --timeout=90s
    ```
These commands ensure that the core `Sandbox` Custom Resource Definition is registered and that the `agent-sandbox-controller` pods are running and ready.

### Troubleshooting Common Issues
The `agent-sandbox` provides detailed troubleshooting steps for common issues, including SDK logging, custom sandbox images, and infrastructure diagnostics.

Title: Troubleshooting Workflow
```mermaid
graph TD
    A["User encounters issue"] --> B{"Is it an SDK timeout or connection error?"};
    B -- "Yes" --> C["Enable Python SDK logging"];
    C --> D["Inspect SDK logs for API calls and connection details"];
    B -- "No" --> E{"Is it an environment/dependency issue in Sandbox?"};
    E -- "Yes" --> F["Build custom Docker image"];
    F --> G["Update SandboxTemplate with custom image"];
    G --> H["Inspect response.stdout, response.stderr, response.exit_code from sandbox.commands.run()"];
    E -- "No" --> I{"Is it a controller or infrastructure issue?"};
    I -- "Yes" --> J["Increase controller log level to debug"];
    J --> K["Check controller logs: kubectl logs -n agent-sandbox-system deployment/agent-sandbox-controller -f"];
    K --> L["Check SandboxTemplate/WarmPool status: kubectl get sandboxtemplates, kubectl get sandboxwarmpools"];
    L --> M["Check SandboxClaim status: kubectl get sandboxclaims, kubectl describe sandboxclaim <claim-name>"];
    M --> N["Check Sandbox Router logs: kubectl logs -n agent-sandbox-system <sandbox-router-pod-name> -f"];
```
Sources: [site/content/docs/getting_started/troubleshooting/_index.md:24-150]()

#### SDK Logging
Enable detailed logging for the Python SDK to trace API calls and connection issues [site/content/docs/getting_started/troubleshooting/_index.md:24-58]().
```python
import logging
from k8s_agent_sandbox import SandboxClient

logging.basicConfig(level=logging.INFO)

client = SandboxClient()
sandbox = client.create_sandbox(warmpool="python-sandbox-pool")
payload = "echo 'Hello World!'"
response = sandbox.commands.run(payload)

print(response)
```

#### Custom Sandbox Images and Output Inspection
When using custom Docker images, ensure dependencies are met. The `response` object from `sandbox.commands.run()` provides `stdout`, `stderr`, and `exit_code` for detailed debugging of command execution within the sandbox [site/content/docs/getting_started/troubleshooting/_index.md:60-97]().

#### Controller Log Level and Debug Flags
For deeper diagnostics of the controller, adjust its log level and enable debug flags (e.g., `--zap-log-level=debug`, `--enable-pprof-debug`, `--enable-tracing`) in the controller's container arguments [site/content/docs/getting_started/troubleshooting/_index.md:99-109]().
```yaml
containers:
  - name: agent-sandbox-controller
    args:
      - --zap-log-level=debug
      - --enable-pprof-debug
      - --enable-tracing 
```
Controller logs can be viewed using `kubectl logs -n agent-sandbox-system deployment/agent-sandbox-controller -f` [site/content/docs/getting_started/troubleshooting/_index.md:111-113]().

#### Infrastructure Diagnostics with kubectl
If the SDK times out, use `kubectl` to inspect the status of `SandboxTemplate`s, `SandboxWarmPool`s, `SandboxClaim`s, and the `sandbox-router` logs [site/content/docs/getting_started/troubleshooting/_index.md:116-150]().

Sources: [site/content/docs/getting_started/troubleshooting/_index.md:24-150]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dev-rules/SKILL.md](.agents/skills/dev-rules/SKILL.md)
- [.agents/skills/k8s-api-conventions/SKILL.md](.agents/skills/k8s-api-conventions/SKILL.md)
- [.agents/skills/k8s-api-conventions/references/api-conventions.md](.agents/skills/k8s-api-conventions/references/api-conventions.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [api/v1beta1/sandbox_types.go](api/v1beta1/sandbox_types.go)
- [controllers/sandbox_controller.go](controllers/sandbox_controller.go)
- [controllers/sandbox_controller_test.go](controllers/sandbox_controller_test.go)
- [docs/performance-tuning.md](docs/performance-tuning.md)
- [docs/release.md](docs/release.md)
- [extensions/controllers/sandboxclaim_controller.go](extensions/controllers/sandboxclaim_controller.go)
- [extensions/controllers/sandboxclaim_controller_test.go](extensions/controllers/sandboxclaim_controller_test.go)
- [helm/crds/agents.x-k8s.io_sandboxes.yaml](helm/crds/agents.x-k8s.io_sandboxes.yaml)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/sandbox_collector.go](internal/metrics/sandbox_collector.go)
- [internal/metrics/sandbox_collector_test.go](internal/metrics/sandbox_collector_test.go)
- [internal/metrics/tracing.go](internal/metrics/tracing.go)
- [k8s/crds/agents.x-k8s.io_sandboxes.yaml](k8s/crds/agents.x-k8s.io_sandboxes.yaml)
- [roadmap.md](roadmap.md)
- [site/content/docs/performance-assessment/_index.md](site/content/docs/performance-assessment/_index.md)
- [test/e2e/basic_test.go](test/e2e/basic_test.go)
- [test/e2e/mode_test.go](test/e2e/mode_test.go)
- [test/e2e/volumeclaimtemplate_test.go](test/e2e/volumeclaimtemplate_test.go)

</details>



This page details the layered architecture of `agent-sandbox`, covering the core `Sandbox` controller, the optional extensions layer (`SandboxClaim`, `SandboxTemplate`, `SandboxWarmPool`), programmatic client SDKs, the Go `sandbox-router` reverse proxy, and the `sandboxd` gRPC/REST process service daemon. It explains the declarative resource reconciliation lifecycle, controller-runtime manager wiring, caching optimizations, and concurrency management.

Sources: [README.md:15-41](), [AGENTS.md:7-41]()

---

## System Layers and Components

The architecture is structured into three primary operational tiers that bridge declarative Kubernetes Custom Resources to isolated runtime environments:

1.  **Core Tier (`api/v1beta1/`)**: Governs the `Sandbox` CRD (`agents.x-k8s.io/v1beta1`), providing stable identity, persistent storage via `PersistentVolumeClaimTemplate`, and single-pod lifecycle reconciliation.
2.  **Extensions Tier (`extensions/api/v1beta1/`)**: Governed by `extensions.agents.x-k8s.io/v1beta1`, this tier provides reusable blueprints (`SandboxTemplate`), high-frequency allocation claims (`SandboxClaim`), and pre-warmed capacity pooling (`SandboxWarmPool`).
3.  **Connectivity and SDK Tier (`clients/`, `sandbox-router/`, `packages/sandboxd/`)**: Comprises the Go `sandbox-router` reverse proxy, the `sandboxd` gRPC/REST daemon running inside sandbox pods, and multi-language client SDKs (Go, Python, TypeScript).

The following diagram bridges natural language abstractions to concrete codebase entities, displaying how incoming user requests invoke specific controllers, reconcilers, and helper structures.

**Diagram: Request Lifecycle and Code Entity Space**
```mermaid
graph TD
    User["UserClient"] -- "Creates" --> SC["extensionsv1beta1.SandboxClaim"]
    ST["extensionsv1beta1.SandboxTemplate"] -- "DefinesBlueprint" --> SC
    
    subgraph "extensions/controllers"
        SCR["SandboxClaimReconciler"]
        SWPR["SandboxWarmPoolReconciler"]
    end
    
    subgraph "controllers"
        SR["SandboxReconciler"]
    end
    
    SC -- "TriggersReconcile" --> SCR
    SCR -- "AdoptsCandidate" --> SWP["extensionsv1beta1.SandboxWarmPool"]
    SCR -- "CreatesCold" --> S["sandboxv1beta1.Sandbox"]
    
    SWPR -- "PreProvisionsPool" --> S
    
    S -- "TriggersReconcile" --> SR
    SR -- "CallsReconcilePod" --> P["corev1.Pod"]
    SR -- "CallsReconcileService" --> SVC["corev1.Service"]
    SR -- "CallsReconcilePVC" --> PVC["corev1.PersistentVolumeClaim"]
    
    P -- "TransformsCache" --> PCT["PodCacheTransform"]
    P -- "RunsOnRuntime" --> Runtime["IsolatedRuntime"]
    Runtime -- "HostsDaemon" --> sandboxd["packages/sandboxd"]
```
Sources: [README.md:46-83](), [controllers/sandbox_controller.go:52-109](), [extensions/controllers/sandboxclaim_controller.go:61-125](), [extensions/controllers/sandboxwarmpool_controller.go:104-150]()

---

## Controller Manager Initialization and Wiring

The controller manager entrypoint initializes a shared `ctrl.Manager`, registers API schemes, sets up informers with custom cache transforms, and conditionally registers controllers based on command-line flags.

**Diagram: Controller Manager Wiring and Setup**
```mermaid
graph LR
    subgraph "cmd/agent-sandbox-controller"
        Main["main.go"]
    end

    subgraph "controllers"
        SandboxRec["SandboxReconciler"]
    end

    subgraph "extensions/controllers"
        ClaimRec["SandboxClaimReconciler"]
        PoolRec["SandboxWarmPoolReconciler"]
    end

    subgraph "sigs.k8s.io/controller-runtime"
        CtrlManager["ctrl.Manager"]
    end

    Main -- "ctrl.NewManager" --> CtrlManager
    Main -- "SetupWithManager" --> SandboxRec
    Main -- "SetupWithManager" --> ClaimRec
    Main -- "SetupWithManager" --> PoolRec
    Main -- "Manager.Start" --> CtrlManager
```
Sources: [cmd/agent-sandbox-controller/main.go:55-150](), [extensions/controllers/sandboxwarmpool_controller.go:104-150]()

---

## Core Controller Architecture: SandboxReconciler

The core `SandboxReconciler` (`controllers/sandbox_controller.go`) manages the reconciliation loop for `sandboxv1beta1.Sandbox` instances:
-   **Identity & Tracking**: Stamps managed pods and services with `SandboxNameHashLabel` (`agents.x-k8s.io/sandbox-name-hash`) and indexes pod lookups via `podSandboxNameHashIndex` for $O(1)$ reconciliation performance.
-   **Cache Optimization**: Implements `PodCacheTransform` to strip unread fields (`managedFields`, `finalizers`, and non-node spec fields) before objects enter the informer cache, reducing memory consumption and JSON decoding overhead.
-   **Status & Conditions**: Computes status conditions (`Ready`, `Suspended`, `PodScheduled`, `Finished`) following standard Kubernetes condition guidelines. The `SandboxConditionReady` indicates if the Sandbox is fully operational, while `SandboxConditionSuspended` tracks administrative suspension. `SandboxConditionPodScheduled` mirrors the backing Pod's scheduling status.
-   **Error Handling**: Specific error types like `multipleSandboxPodsError` are used to classify invariant violations, preventing hot-looping on unresolvable states. `SandboxReasonInvalidConfiguration` is used for permanent API server validation errors, such as an overlong Sandbox name that results in an invalid Service name.

Sources: [controllers/sandbox_controller.go:52-109](), [api/v1beta1/sandbox_types.go:23-115](), [controllers/sandbox_controller.go:147-164](), [controllers/sandbox_controller_test.go:61-73]()

---

## Extensions Layer Architecture

When enabled via `--extensions`, three additional extension controllers participate in the cluster:
1.  **`SandboxTemplate` (`SandboxTemplateReconciler`)**: Manages reusable blueprint definitions, network policies, and security default injection rules.
2.  **`SandboxClaim` (`SandboxClaimReconciler`)**: Handles user claims by adopting pre-warmed sandboxes from a warm pool or falling back to cold instantiation, enforcing optimistic concurrency control, and propagating status. The `SandboxClaimReconciler` uses a `cacheLagAttemptMap` to track consecutive `errSandboxAlreadyExists` attempts for a claim, implementing geometric backoff via `cacheLagRequeueDelayFor` for requeue delays. It defines sentinel errors like `ErrTemplateNotFound`, `ErrInvalidMetadata`, `ErrSandboxNotOwned`, `ErrWarmPoolNotFound`, and `errAdoptionConflict`.
3.  **`SandboxWarmPool` (`SandboxWarmPoolReconciler`)**: Manages pre-warmed pools of sandboxes, utilizing `warmPoolExpectations` to track in-flight mutations, rate-limiting refilling via `MaxRefillRate` and `ReplenishDelay`, and garbage collecting stuck instances. It uses `sandboxWarmPoolLabelIndex` for efficient lookup of pool members.

Sources: [README.md:32-41](), [extensions/controllers/sandboxclaim_controller.go:61-162](), [extensions/controllers/sandboxwarmpool_controller.go:104-150]()

---

## Connectivity, Routing, and SDK Layer

-   **`sandbox-router`**: A Go reverse proxy that routes incoming client traffic to backing sandbox pods using headers like `X-Sandbox-ID`, `X-Sandbox-UID`, and `X-Sandbox-Pod-IP`. It utilizes an in-memory Pod-IP cache, retries, and authorization mechanisms such as `TokenReview`.
-   **`sandboxd`**: A gRPC and REST daemon executing inside sandbox containers, providing process execution, PTY multiplexing, signal forwarding, and a filesystem REST API.
-   **Client SDKs**: Multi-language client libraries (`k8s-agent-sandbox` in Python, Go SDK, TypeScript client) abstract cluster interaction, direct port-forwarding, and routing headers.
-   **Metrics**: The `internal/metrics` package provides Prometheus metrics for tracking various aspects of the system, including `ClaimStartupLatency`, `ClaimControllerStartupLatency`, `ClientClaimStartupLatency`, `SandboxCreationLatency`, and `SandboxClaimCreationTotal`. These metrics are labeled with `launch_type` (warm, cold, unknown) and `sandbox_template` to provide detailed insights into performance and usage patterns.

Sources: [sandbox-router/README.md:27-50](), [AGENTS.md:27-33](), [internal/metrics/metrics.go:59-137](), [internal/metrics/metrics_test.go:33-129]()

---

## Concurrency and Scaling Controls

The controller manager exposes configuration flags to tune worker concurrency and control Kubernetes API throughput:
-   `--sandbox-concurrent-workers` (default `100`)
-   `--sandbox-claim-concurrent-workers` (default `50`)
-   `--sandbox-warm-pool-concurrent-workers` (default `1`)
-   `--sandbox-template-concurrent-workers` (default `1`)
-   `--kube-api-qps` and `--kube-api-burst` for client-side rate limiting.

Sources: [cmd/agent-sandbox-controller/main.go:68-132]()

---

# Page: Documentation Site and KEPs

# Documentation Site and KEPs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/keps/119-sandbox-suspended-state/README.md](docs/keps/119-sandbox-suspended-state/README.md)
- [docs/keps/119-sandbox-suspended-state/kep.yaml](docs/keps/119-sandbox-suspended-state/kep.yaml)
- [docs/keps/174-metadata-propagation/README.md](docs/keps/174-metadata-propagation/README.md)
- [docs/keps/174-metadata-propagation/kep.yaml](docs/keps/174-metadata-propagation/kep.yaml)
- [docs/keps/359-refactor-python-sdk/README.md](docs/keps/359-refactor-python-sdk/README.md)
- [docs/keps/359-refactor-python-sdk/kep.yaml](docs/keps/359-refactor-python-sdk/kep.yaml)
- [docs/keps/694-kep-for-suspend-and-resume-for-beta/kep.yaml](docs/keps/694-kep-for-suspend-and-resume-for-beta/kep.yaml)
- [examples/jupyterlab/experiment.md](examples/jupyterlab/experiment.md)
- [site/assets/icons/logo.svg](site/assets/icons/logo.svg)
- [site/assets/scss/_styles_project.scss](site/assets/scss/_styles_project.scss)
- [site/assets/scss/_variables_project.scss](site/assets/scss/_variables_project.scss)
- [site/content/_index.html](site/content/_index.html)
- [site/content/docs/_index.md](site/content/docs/_index.md)
- [site/content/docs/api/_index.md](site/content/docs/api/_index.md)
- [site/content/docs/filesystem/_index.md](site/content/docs/filesystem/_index.md)
- [site/content/docs/getting_started/_index.md](site/content/docs/getting_started/_index.md)
- [site/content/docs/getting_started/install_prerequisites/_index.md](site/content/docs/getting_started/install_prerequisites/_index.md)
- [site/content/docs/getting_started/overview/_index.md](site/content/docs/getting_started/overview/_index.md)
- [site/content/docs/getting_started/sdk_reference/_index.md](site/content/docs/getting_started/sdk_reference/_index.md)
- [site/content/docs/getting_started/sdk_reference/go/_index.md](site/content/docs/getting_started/sdk_reference/go/_index.md)
- [site/content/docs/getting_started/sdk_reference/python/_index.md](site/content/docs/getting_started/sdk_reference/python/_index.md)
- [site/content/docs/go-client/_index.md](site/content/docs/go-client/_index.md)
- [site/content/docs/python-client/_index.md](site/content/docs/python-client/_index.md)
- [site/content/docs/runtime-templates/_index.md](site/content/docs/runtime-templates/_index.md)
- [site/content/featured-background.webp](site/content/featured-background.webp)
- [site/content/search.md](site/content/search.md)
- [site/data/link_replacements.yaml](site/data/link_replacements.yaml)
- [site/go.sum](site/go.sum)
- [site/hugo.yaml](site/hugo.yaml)
- [site/layouts/_markup/render-codeblock-mermaid.html](site/layouts/_markup/render-codeblock-mermaid.html)
- [site/layouts/docs/baseof.html](site/layouts/docs/baseof.html)
- [site/layouts/docs/list.html](site/layouts/docs/list.html)
- [site/layouts/docs/single.html](site/layouts/docs/single.html)
- [site/layouts/partials/dark-mode-config.html](site/layouts/partials/dark-mode-config.html)
- [site/layouts/partials/footer.html](site/layouts/partials/footer.html)
- [site/layouts/shortcodes/blocks/tab.html](site/layouts/shortcodes/blocks/tab.html)
- [site/layouts/shortcodes/blocks/tabs.html](site/layouts/shortcodes/blocks/tabs.html)
- [site/layouts/shortcodes/include-file.html](site/layouts/shortcodes/include-file.html)
- [site/layouts/shortcodes/snippet.html](site/layouts/shortcodes/snippet.html)
- [site/package-lock.json](site/package-lock.json)
- [site/package.json](site/package.json)

</details>



## Purpose and Scope
This page details the technical implementation of the `agent-sandbox` documentation site built on Hugo and the Docsy theme under `site/`, its asset mounting pipelines, shortcodes, SCSS theming, and Netlify deployment configurations. It also covers automated documentation generation tools, API migration workflows, and the Kubernetes Enhancement Proposal (KEP) framework under `docs/keps/`, highlighting key architecture proposals such as metadata propagation, suspended state management, and runtime standardization.

---

## 1. Documentation Site Architecture (`site/`)

The documentation portal is a static site generated using [Hugo](https://gohugo.io/) (extended version >= 0.163.3) powered by the [Docsy](https://www.docslikecode.com/) documentation theme [site/hugo.yaml:116-172]().

### Hugo Configuration & Docsy Integration
The site configuration is centralized in `site/hugo.yaml`. It configures Goldmark markdown rendering with unsafe HTML enabled, Tango syntax highlighting, custom table-of-contents depth (`startLevel: 2`, `endLevel: 3`), and Docsy UI parameters (sidebar folding, compact menus, and search integration) [site/hugo.yaml:27-86]().

The Docsy theme is imported as a Hugo module (`github.com/google/docsy`) [site/hugo.yaml:170-172](). To prevent code drift between core repository documentation and the website, Hugo module mounts map external root-level markdown files and directories directly into the site's asset space [site/hugo.yaml:121-169]().

Title: "Hugo Mount Architecture Mapping"
```mermaid
graph TD
    RepoRoot["RepoRoot"] -->|Mounts| HugoMounts["site/hugo.yaml"]
    HugoMounts -->|CONTRIBUTING.md| AssetAdd["assets/additional/"]
    HugoMounts -->|examples/| AssetEx["assets/additional/examples/"]
    HugoMounts -->|docs/| AssetDocs["assets/additional/docs/"]
    HugoEngine["HugoEngine"] --> DocsyTheme["github.com/google/docsy"]
    DocsyTheme --> StaticOutput["public/"]

    subgraph "Natural Language & Code Mapping"
    RepoRoot -.->|"SourceEntity"| CodeEntity1["CONTRIBUTING.md"]
    HugoEngine -.->|"BuildProcessor"| CodeEntity2["site/layouts/shortcodes/include-file.html"]
    end
```
Sources: [site/hugo.yaml:1-172]()

### Styling and Theming
The site uses custom SCSS styling defined in `site/assets/scss/_styles_project.scss`. It overrides Docsy defaults to implement a dark-mode first aesthetic with radial gradient backdrops (`.td-section`, `.td-page`), custom navbar layout adjustments (`.td-navbar`), sticky sidebar table of contents (`.td-sidebar-toc`), and styling for tabbed code blocks (`.nav-tabs`, `.tab-content`) [site/assets/scss/_styles_project.scss:1-317]().

PostCSS and Autoprefixer are configured via `site/package.json` to process and vendor-prefix the compiled stylesheets [site/package.json:1-7](). The `package-lock.json` file details the exact versions of these dependencies, including `autoprefixer` (v10.6.1) and `postcss` (v8.5.29) [site/package-lock.json:1-198]().

Sources: [site/assets/scss/_styles_project.scss:1-317](), [site/package.json:1-7](), [site/package-lock.json:1-198]()

### Shortcodes and Link Resolution
Hugo shortcodes enable dynamic content injection from repository files:
- **`include-file.html`**: Located at `site/layouts/shortcodes/include-file.html`, this shortcode fetches a markdown file resource, strips the primary title header using regular expressions, applies string replacement rules defined in `site/data/link_replacements.yaml`, adjusts asset paths (`site/assets/` to `/assets/`), and rewrites relative links to point to GitHub blob/tree URLs (`https://github.com/kubernetes-sigs/agent-sandbox/blob/main/`) [site/layouts/shortcodes/include-file.html:1-38]().
- **`snippet.html`**: Injects localized code snippets or configuration blocks.
- **`blocks/tabs.html`** and **`blocks/tab.html`**: These shortcodes are used to create tabbed content blocks, often for displaying code examples in different languages (e.g., Python and Go SDKs) [site/content/_index.html:13-68]().

Title: "Shortcode Data Flow"
```mermaid
graph TD
    ShortcodeCall["include-file.html"] -->|FetchResource| ResGet["resources.Get"]
    ResGet -->|StripH1| StripRegex["replaceRE"]
    StripRegex -->|LoadRules| RulesLoad["site/data/link_replacements.yaml"]
    RulesLoad -->|ApplyPatterns| RuleApply["replaceRE"]
    RuleApply -->|RewriteLinks| GhRewrite["replaceRE"]
    GhRewrite -->|RenderString| RenderOut["Page.RenderString"]

    subgraph "Code Entity Space"
    ResGet -.->|"TargetFile"| CodeFile["docs/*.md"]
    RuleApply -.->|"ConfigEntity"| YamlRules["link_replacements.yaml"]
    end
```
Sources: [site/layouts/shortcodes/include-file.html:1-38](), [site/data/link_replacements.yaml:1-104](), [site/content/_index.html:13-68]()

### Deployment Configuration
Production and preview deployments are managed via Netlify (`netlify.toml`). The build command runs `npm ci` followed by `hugo build -e production` using Hugo extended version with the base directory set to `site/`. Production builds enforce the canonical base URL `https://agent-sandbox.sigs.k8s.io/`, while branch and PR deploys configure preview URLs dynamically (`$DEPLOY_PRIME_URL`).

Sources: [site/hugo.yaml:1-172]()

---

## 2. Automated Documentation Generation Tooling

To ensure reference documents remain synchronized with code modifications, the project incorporates automated generators invoked via `make` targets:

- **API Documentation (`make generate-api-docs`)**: Processes `api/` and `extensions/` directories via `dev/tools/fix-api-docs` to regenerate API reference Markdown files.
- **Metrics Documentation (`make generate-metrics-docs`)**: Parses Prometheus metric definitions under `internal/metrics/` using `internal/metricsdocs` package logic (`internal/metricsdocs/extract_test.go`) to automatically update `docs/metrics.md`. This testing harness asserts that metric families and help strings match AST definitions.

Sources: [internal/metricsdocs/extract_test.go:1-10]()

---

## 3. API Migration Guides and Tooling

### API Migration Guide
The `docs/api-migration-guide.md` outlines the breaking upgrade path from the deprecated `v1alpha1` API (removed in `v1.0.0`) to `v1beta1`. This is referenced in the `Getting Started` section of the documentation [site/content/docs/getting_started/_index.md:12-20]().

Key migration requirements include:
1. **Intermediate Upgrade**: Clusters running `v0.4.x` must first upgrade to `v0.5.x` to execute storage version migrations.
2. **Pre-Upgrade Storage Check**: Before upgrading to `v1.0.0`, administrators must verify that all four CRDs (`sandboxes`, `sandboxclaims`, `sandboxtemplates`, `sandboxwarmpools`) report only `v1beta1` in `status.storedVersions`.
3. **Helm Upgrade Ordering**: Because Helm does not upgrade CRDs stored in `crds/`, CRDs must be applied explicitly via `kubectl apply -f helm/crds/` **before** executing `helm upgrade` to prevent webhook conversion failures.
4. **Post-Upgrade Cleanup**: Manual removal of orphaned webhook infrastructure components (such as `Service/agent-sandbox-webhook-service` and `Secret/agent-sandbox-webhook-certs`) is required when migrating via raw manifests or Helm/OLM.

Sources: [site/content/docs/getting_started/_index.md:12-20]()

---

## 4. KEP Process and Notable Enhancements (`docs/keps/`)

The project follows a Kubernetes-style enhancement proposal (KEP) process located under `docs/keps/`. Each KEP directory contains a `kep.yaml` metadata descriptor and a `README.md` specification.

### Notable KEP Deep Dives

#### KEP-0174: Label and Annotation Propagation to Sandbox Pods
- **Directory**: `docs/keps/174-metadata-propagation/`
- **Summary**: Establishes a deterministic mechanism to propagate user-defined labels and annotations from a `SandboxClaim` down to the underlying compute `Pod` without compromising `SandboxWarmPool` homogeneity or triggering container restarts [docs/keps/174-metadata-propagation/README.md:23-28]().
- **API Changes**: Introduces `additionalPodMetadata` in `SandboxClaimSpec`, which is merged into the `Sandbox` object's `spec.podTemplate.metadata` [docs/keps/174-metadata-propagation/README.md:47-79]().
- **Safety Principle**: Rejects updates if key collisions occur between template defaults and claim metadata (no implicit overrides) [docs/keps/174-metadata-propagation/README.md:52-54]().
- **Tracking Annotations**: Uses internal tracking annotations (`agents.x-k8s.io/propagated-labels` and `agents.x-k8s.io/propagated-annotations`) to differentiate controller-injected metadata from external mutations or webhook insertions [docs/keps/174-metadata-propagation/README.md:55-59]().

Title: "Metadata Propagation Flow"
```mermaid
graph TD
    Claim["SandboxClaim"] -->|Propagates additionalPodMetadata| Sandbox["Sandbox"]
    Sandbox -->|Merges with spec.podTemplate.metadata| Pod["Compute Pod"]

    subgraph "Safety & Tracking"
    Pod -->|Adds annotations| Tracking["agents.x-k8s.io/propagated-labels"]
    Tracking --> Tracking2["agents.x-k8s.io/propagated-annotations"]
    end
```
Sources: [docs/keps/174-metadata-propagation/README.md:1-107]()

#### Other Notable KEPs
- **KEP-0119 & KEP-694 (Suspended State)**: Introduces the `OperatingMode` lifecycle abstraction (Running vs. Suspended), allowing sandboxes to hibernate by scaling down replicas or deallocating execution state while retaining resource bindings.
- **KEP-0359 (Python SDK Refactor)**: Standardizes the `agentic-sandbox-client` Python SDK architecture around `SandboxClient`, `AsyncSandboxClient`, and connection routing abstractions.
- **KEP-539.2 (Runtime Standardization)**: Defines execution runtime interfaces, container security contexts, and isolation boundaries across gVisor (`runsc`), Kata Containers, and standard runtimes.

Sources: [docs/keps/174-metadata-propagation/README.md:1-107]()

---

# Page: Core Controller: Sandbox

# Core Controller: Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/v1beta1/sandbox_types.go](api/v1beta1/sandbox_types.go)
- [controllers/sandbox_controller.go](controllers/sandbox_controller.go)
- [controllers/sandbox_controller_test.go](controllers/sandbox_controller_test.go)
- [extensions/controllers/sandboxclaim_controller.go](extensions/controllers/sandboxclaim_controller.go)
- [extensions/controllers/sandboxclaim_controller_test.go](extensions/controllers/sandboxclaim_controller_test.go)
- [helm/crds/agents.x-k8s.io_sandboxes.yaml](helm/crds/agents.x-k8s.io_sandboxes.yaml)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/sandbox_collector.go](internal/metrics/sandbox_collector.go)
- [internal/metrics/sandbox_collector_test.go](internal/metrics/sandbox_collector_test.go)
- [internal/metrics/tracing.go](internal/metrics/tracing.go)
- [k8s/crds/agents.x-k8s.io_sandboxes.yaml](k8s/crds/agents.x-k8s.io_sandboxes.yaml)
- [test/e2e/basic_test.go](test/e2e/basic_test.go)
- [test/e2e/mode_test.go](test/e2e/mode_test.go)
- [test/e2e/volumeclaimtemplate_test.go](test/e2e/volumeclaimtemplate_test.go)

</details>





The **Sandbox Controller** is the foundational component of the `agent-sandbox` project, managing the lifecycle of the `Sandbox` Custom Resource Definition (`agents.x-k8s.io/v1beta1`). It orchestrates Kubernetes primitives—Pods, Services, and PersistentVolumeClaims—to provide a unified execution environment for AI agent workloads.

### System Overview and Architecture

The core controller implements a reconciliation loop via `SandboxReconciler`, coordinating resource ownership, field caching, and condition evaluation. To ensure efficiency under high loads, it uses `PodCacheTransform` to strip unnecessary fields from informer caches, retaining only placement data like `spec.nodeName` [controllers/sandbox_controller.go:78-109]().

**Sandbox Resource Mapping**
```mermaid
graph TD
    subgraph "CustomResourceSpace [agents.x-k8s.io/v1beta1]"
        SB["Sandbox (api/v1beta1.Sandbox)"]
    end

    subgraph "KubernetesEntitySpace [core/v1]"
        P["Pod (corev1.Pod)"]
        S["Service (corev1.Service)"]
        PVC["PersistentVolumeClaim (corev1.PersistentVolumeClaim)"]
    end

    SB -->|"reconcilePod"| P
    SB -->|"reconcileService"| S
    SB -->|"reconcilePVCs"| PVC

    style SB stroke-width:4px
```
Sources: [controllers/sandbox_controller.go:78-109](), [k8s/crds/agents.x-k8s.io_sandboxes.yaml:7-17]()

### 2.1. Sandbox API Types

The `Sandbox` CRD defines the user-facing configuration and observed state for isolated workloads. Core structures include `SandboxSpec`, `SandboxStatus`, `SandboxBlueprint`, `OperatingMode` (`Running` or `Suspended`), `Lifecycle`, and `ShutdownPolicy`. The CRD also defines `additionalPrinterColumns` for quick status overview in `kubectl get sandbox` output [k8s/crds/agents.x-k8s.io_sandboxes.yaml:19-28]().

For complete reference on the schema, deepcopy methods, and YAML manifests, see [Sandbox API Types](#2.1).

Sources: [api/v1beta1/sandbox_types.go:27-115](), [k8s/crds/agents.x-k8s.io_sandboxes.yaml:1-157]()

### 2.2. SandboxReconciler: Reconciliation Pipeline

The reconciliation pipeline drives `Sandbox` objects toward their desired state. It handles PersistentVolumeClaim provisioning, pod creation or warm pool adoption, Service mapping, `NameHash` generation (`agents.x-k8s.io/sandbox-name-hash`) [controllers/sandbox_controller.go:52-57](), write-behind patching, and status aggregation. The controller also includes logic for handling cache lag during sandbox creation [extensions/controllers/sandboxclaim_controller.go:106-165]().

**Reconciliation Flow**
```mermaid
sequenceDiagram
    participant K as "KubernetesAPIServer"
    participant R as "SandboxReconciler"
    participant M as "InstrumenterTracer"

    K->>R: "Reconcile(Request)"
    R->>M: "StartSpan(ctx, sandbox, 'ReconcileSandbox')"
    Note over R: "checkSandboxExpiry(sandbox, now)"
    alt "Not Expired"
        Note over R: "reconcilePVCs(ctx, sandbox)"
        Note over R: "reconcilePod(ctx, sandbox, nameHash)"
        Note over R: "reconcileService(ctx, sandbox, nameHash)"
        R->>R: "computeConditions(sandbox, err, svc, pod)"
    else "Expired"
        Note over R: "handleSandboxExpiry(ctx, sandbox)"
    end
    R->>K: "Patch(ctx, sandbox, ...)"
```
Sources: [controllers/sandbox_controller.go:51-76](), [api/v1beta1/sandbox_types.go:45-115]()

For deep-dive technical documentation on the reconciliation loop, caching, and raw patching, see [SandboxReconciler: Reconciliation Pipeline](#2.2).

### 2.3. Observability: Metrics and Tracing

The controller exposes built-in telemetry via Prometheus metrics and OpenTelemetry tracing. Key metrics such as `ClaimStartupLatency`, `ClaimControllerStartupLatency`, and `SandboxCreationLatency` measure operational performance across cold and warm launch paths [internal/metrics/metrics.go:65-126](). The `SandboxCollector` dynamically fetches sandbox counts and aggregates them by various labels like `namespace`, `launch_type`, and `sandbox_template` [internal/metrics/sandbox_collector.go:98-169]().

For details on the internal metrics subsystem, `sandbox_collector`, tracing instrumentation, and Helm monitoring integration, see [Observability: Metrics and Tracing](#2.3).

Sources: [internal/metrics/metrics.go:65-126](), [internal/metrics/metrics_test.go:33-105](), [internal/metrics/sandbox_collector.go:98-169](), [internal/metrics/sandbox_collector_test.go:48-210]()

---

# Page: Sandbox API Types

# Sandbox API Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-migration-guide.md](docs/api-migration-guide.md)
- [docs/api.md](docs/api.md)
- [extensions/api/v1beta1/sandboxclaim_types.go](extensions/api/v1beta1/sandboxclaim_types.go)
- [extensions/api/v1beta1/sandboxtemplate_types.go](extensions/api/v1beta1/sandboxtemplate_types.go)
- [extensions/api/v1beta1/zz_generated.deepcopy.go](extensions/api/v1beta1/zz_generated.deepcopy.go)
- [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [test/e2e/extensions/shutdown_policy_test.go](test/e2e/extensions/shutdown_policy_test.go)
- [test/e2e/parallelism_test.go](test/e2e/parallelism_test.go)
- [test/e2e/warmpool_benchmark_test.go](test/e2e/warmpool_benchmark_test.go)

</details>



The `Sandbox` Custom Resource Definition (CRD) is the core API entity in the `agent-sandbox` system (`agents.x-k8s.io/v1beta1`) [docs/api.md:8-10](). It defines the desired state for an isolated execution environment, typically comprising a single Pod, an associated Service, and optional persistent storage. This reference covers `SandboxSpec`, `SandboxStatus`, `SandboxBlueprint`, `OperatingMode`, `Lifecycle`, `ShutdownPolicy`, `deepcopy` generation, and the associated CRD YAML schema [docs/api.md:114-132]().

---

## Sandbox Resource Overview and SandboxBlueprint

A `Sandbox` resource acts as a high-level abstraction over standard Kubernetes primitives, providing built-in lifecycle management, expiry tracking, and simplified networking. Shared configuration between core `Sandbox` and extensions like `SandboxTemplate` is factored into the `SandboxBlueprint` struct, which deliberately excludes runtime-only fields such as `operatingMode` and `lifecycle` [docs/api.md:138-141]().

### Code Entity Mapping
The following diagram bridges the high-level API concepts to their respective Go structs and fields within the `api/v1beta1` package.

**Sandbox API Entity Mapping**
```mermaid
classDiagram
    class "Sandbox" {
        +metav1.TypeMeta TypeMeta
        +metav1.ObjectMeta ObjectMeta
        +SandboxSpec Spec
        +SandboxStatus Status
    }
    class "SandboxSpec" {
        +SandboxBlueprint SandboxBlueprint
        +Lifecycle Lifecycle
        +SandboxOperatingMode OperatingMode
    }
    class "SandboxBlueprint" {
        +PodTemplate PodTemplate
        +PersistentVolumeClaimTemplate[] VolumeClaimTemplates
        +bool Service
        +int32 Replicas
    }
    class "SandboxStatus" {
        +string ServiceFQDN
        +string Service
        +Condition[] Conditions
        +string LabelSelector
        +string[] PodIPs
    }
    class "Lifecycle" {
        +metav1.Time ShutdownTime
        +ShutdownPolicy ShutdownPolicy
    }
    "Sandbox" *-- "SandboxSpec"
    "Sandbox" *-- "SandboxStatus"
    "SandboxSpec" *-- "SandboxBlueprint"
    "SandboxSpec" *-- "Lifecycle"
    "SandboxBlueprint" *-- "PodTemplate"
    "SandboxBlueprint" *-- "PersistentVolumeClaimTemplate"
```
Sources: [docs/api.md:114-141]()

---

## SandboxSpec Detail

The `SandboxSpec` defines the configuration required to instantiate the environment.

### PodTemplate
The `PodTemplate` contains a standard `corev1.PodSpec` and `PodMetadata` [docs/api.md:95-112](). The controller uses this template to generate a Pod. If the sandbox has adopted a pod from a warm pool (managed via `SandboxClaim`), the name is tracked via annotations [extensions/api/v1beta1/sandboxclaim_types.go:35-35]().

### VolumeClaimTemplates
Sandboxes support persistent storage via `VolumeClaimTemplates` [docs/api.md:65-75](). These use the `PersistentVolumeClaimTemplate` struct [docs/api.md:57-75](). The controller reconciles these PVCs and ensures they are available for the Sandbox Pod to reference.

### Operating Mode and Service Control
- **OperatingMode**: The `operatingMode` field determines the administrative state. It can be `Running` or `Suspended` [docs/api.md:142-142](). When `Suspended`, the controller terminates the backing Pod while keeping the Sandbox resource.
- **Service**: The `service` field controls whether the controller automatically creates a headless Service [docs/api.md:142-142]().
- **Replicas**: The `replicas` field controls the number of desired instances, restricted to 0 or 1 [docs/api.md:142-142]().

Sources: [docs/api.md:57-112](), [docs/api.md:142-142](), [extensions/api/v1beta1/sandboxclaim_types.go:35-35]()

---

## Lifecycle and Expiry

The `Lifecycle` struct provides native TTL (Time-To-Live) support for sandboxes [docs/api.md:40-55]().

| Field | Type | Description |
|-------|------|-------------|
| `shutdownTime` | `metav1.Time` | The absolute timestamp when the sandbox expires [docs/api.md:53](). |
| `shutdownPolicy` | `ShutdownPolicy` | Determines if the `Sandbox` CRD is deleted or retained after expiration [docs/api.md:54](). |

### ShutdownPolicy
The `ShutdownPolicy` governs what happens to the Sandbox object upon expiration:
1.  **`Delete`**: The `Sandbox` resource itself is deleted from the API server when `shutdownTime` is reached [docs/api.md:54]().
2.  **`Retain` (Default)**: The `Sandbox` resource is kept, but the controller deletes the underlying Pods and Services. Live status fields are cleared and a `Ready=False` condition with reason `SandboxExpired` is set [docs/api.md:54]().
3.  **`DeleteForeground`**: (Extensions only) Uses foreground cascade deletion, keeping the claim until the Sandbox and Pod are fully terminated [extensions/api/v1beta1/sandboxclaim_types.go:50-53](). This is demonstrated in e2e tests where a `SandboxClaim` with `ShutdownPolicyDeleteForeground` remains in the API with a deletion timestamp until the underlying Pod is fully terminated [test/e2e/extensions/shutdown_policy_test.go:37-131]().

**Sandbox Expiry Data Flow**
```mermaid
graph TD
    A["SandboxReconciler.Reconcile"] --> B["CheckSpecLifecycleShutdownTime"]
    B --> C{"Now > shutdownTime?"}
    C -- "Yes" --> D["HandleExpiry"]
    C -- "No" --> E["ContinueNormalReconcile"]

    subgraph "ExpiryEnforcement"
        D --> F{"ShutdownPolicy?"}
        F -- "Delete" --> G["DeleteSandboxCR"]
        F -- "Retain" --> H["DeletePodAndServiceAndSetExpiredCondition"]
        F -- "DeleteForeground" --> I["DeleteSandboxCRWithForegroundDeletion"]
    end
```
Sources: [docs/api.md:40-55](), [extensions/api/v1beta1/sandboxclaim_types.go:50-53](), [test/e2e/extensions/shutdown_policy_test.go:37-131]()

---

## SandboxStatus and Readiness

The `SandboxStatus` tracks the observed state and provides connectivity information for clients [docs/api.md:132]().

### Readiness Conditions
The controller computes conditions based on the state of its dependencies:
- **`Ready`**: Indicates the sandbox is fully operational [docs/api.md:132]().
- **`Reason`**: Explains the current condition state (e.g., dependencies ready, expired) [docs/api.md:132]().

The `SandboxConditionReady` condition summarizes whether the Sandbox is fully operational and able to serve traffic. It becomes `True` only when the backing Pod is in the `Running` phase with its `Pod Ready` condition `True` and at least one Pod IP assigned. If a Service is required (either explicitly requested or already existing for backward compatibility), that Service must also exist. In all other states, `Status` is `False` with a reason describing why, such as `DependenciesNotReady` (still provisioning), `SandboxSuspended` (suspended), `PodSucceeded`/`PodFailed` (terminal Pod phase), `SandboxExpired` (expired), or `ReconcilerError` (controller error) [docs/api.md:132]().

The `SandboxConditionSuspended` condition reports the progress of an administrative suspension. When `operatingMode` is `Suspended`, this condition is `True` once the backing Pod has been terminated (`PodTerminated` reason), and `False` while the Pod is still terminating (`PodTerminating` reason). It is never removed; when the Sandbox runs again, it reports `False` with `NotSuspended` reason. Consumers should primarily rely on the `Ready` condition [docs/api.md:132]().

The `SandboxConditionPodScheduled` condition mirrors the backing Pod's `PodScheduled` condition, allowing consumers to understand why a Sandbox is not scheduled (e.g., `Unschedulable`, `SchedulingGated`) without directly inspecting the Pod. The Pod condition's status, reason, and message are copied verbatim. This condition is absent if the Sandbox has no backing Pod [docs/api.md:132]().

**Sandbox Condition Flow**
```mermaid
graph TD
    subgraph "Sandbox Lifecycle"
        A[Sandbox Created] --> B{OperatingMode: Running?}
        B -- Yes --> C[Pod Provisioning]
        B -- No (Suspended) --> D[Pod Terminating/Terminated]

        C --> E{Pod Running & Ready?}
        E -- Yes --> F[Service Provisioning (if requested)]
        E -- No --> G[Ready=False, Reason=DependenciesNotReady]

        F --> H{Service Exists?}
        H -- Yes --> I[Ready=True, Reason=DependenciesReady]
        H -- No --> G

        D --> J{Pod Terminated?}
        J -- Yes --> K[Suspended=True, Reason=PodTerminated]
        J -- No --> L[Suspended=False, Reason=PodTerminating]

        I --> M{ShutdownTime Reached?}
        M -- Yes --> N[Handle Expiry]
        N --> O{ShutdownPolicy?}
        O -- Delete --> P[Delete Sandbox CR]
        O -- Retain --> Q[Delete Pod/Service, Ready=False, Reason=SandboxExpired]
        O -- DeleteForeground --> R[Delete Sandbox CR with Foreground Deletion]
    end

    subgraph "Sandbox Status Conditions"
        G --> "SandboxConditionReady: False"
        I --> "SandboxConditionReady: True"
        K --> "SandboxConditionSuspended: True"
        L --> "SandboxConditionSuspended: False"
        Q --> "SandboxConditionReady: False"
    end
```
Sources: [docs/api.md:132]()

### Networking Metadata
The status includes fields to facilitate programmatic access:
- `service`: The name of the created `corev1.Service`.
- `serviceFQDN`: The fully qualified domain name.
- `podIPs`: A list of IPs assigned to the sandbox pod [extensions/api/v1beta1/sandboxclaim_types.go:157-159]().
- `labelSelector`: A string representation of the labels used to select the sandbox's pod.

Sources: [docs/api.md:132](), [extensions/api/v1beta1/sandboxclaim_types.go:157-159]()

---

## Resource Generation

The API types are supported by generated components used throughout the controller runtime and client packages.

### DeepCopy
Deepcopy methods (such as `DeepCopyInto`, `DeepCopyObject`) are generated for all API types via `controller-gen object` to allow `controller-runtime` to manage objects in the local cache without mutating original pointers. These methods are crucial for safe concurrent access and modification of Kubernetes objects within controllers. For example, `SandboxClaim` controller uses `DeepCopy` when handling sandbox candidates [extensions/api/v1beta1/zz_generated.deepcopy.go:83-99]().

### CRD Manifest
The CRD YAML is generated using `controller-gen` and stored under `k8s/crds/` and `helm/crds/` [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:1-184](), [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:1-184](), [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:1-164](), [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:1-164]().
- **OpenAPI v3 Validation**: Enforces complex types like `PodSpec` and `PersistentVolumeClaimSpec` [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:35-184]().
- **Additional Printer Columns**: Includes columns for `Ready` status, `Reason`, and `Age` to improve `kubectl get sandbox` visibility [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:19-30]().

Sources: [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:1-184](), [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:1-184](), [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:1-164](), [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:1-164](), [extensions/api/v1beta1/zz_generated.deepcopy.go:83-99]()

---

# Page: SandboxReconciler: Reconciliation Pipeline

# SandboxReconciler: Reconciliation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/v1beta1/sandbox_types.go](api/v1beta1/sandbox_types.go)
- [cmd/agent-sandbox-controller/cacheoptions.go](cmd/agent-sandbox-controller/cacheoptions.go)
- [cmd/agent-sandbox-controller/cacheoptions_test.go](cmd/agent-sandbox-controller/cacheoptions_test.go)
- [controllers/pod_cache_transform_test.go](controllers/pod_cache_transform_test.go)
- [controllers/sandbox_controller.go](controllers/sandbox_controller.go)
- [controllers/sandbox_controller_test.go](controllers/sandbox_controller_test.go)
- [extensions/controllers/queue/simple_sandbox_queue.go](extensions/controllers/queue/simple_sandbox_queue.go)
- [extensions/controllers/queue/simple_sandbox_queue_test.go](extensions/controllers/queue/simple_sandbox_queue_test.go)
- [extensions/controllers/sandboxclaim_controller.go](extensions/controllers/sandboxclaim_controller.go)
- [extensions/controllers/sandboxclaim_controller_test.go](extensions/controllers/sandboxclaim_controller_test.go)
- [extensions/controllers/sandboxclaim_pod_exclusivity_test.go](extensions/controllers/sandboxclaim_pod_exclusivity_test.go)
- [extensions/controllers/sandboxclaim_rawpatch_test.go](extensions/controllers/sandboxclaim_rawpatch_test.go)
- [extensions/controllers/utils.go](extensions/controllers/utils.go)
- [extensions/controllers/utils_test.go](extensions/controllers/utils_test.go)
- [helm/crds/agents.x-k8s.io_sandboxes.yaml](helm/crds/agents.x-k8s.io_sandboxes.yaml)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/sandbox_collector.go](internal/metrics/sandbox_collector.go)
- [internal/metrics/sandbox_collector_test.go](internal/metrics/sandbox_collector_test.go)
- [internal/metrics/tracing.go](internal/metrics/tracing.go)
- [internal/rawpatch/rawpatch.go](internal/rawpatch/rawpatch.go)
- [internal/rawpatch/rawpatch_bench_test.go](internal/rawpatch/rawpatch_bench_test.go)
- [internal/rawpatch/rawpatch_test.go](internal/rawpatch/rawpatch_test.go)
- [k8s/crds/agents.x-k8s.io_sandboxes.yaml](k8s/crds/agents.x-k8s.io_sandboxes.yaml)
- [test/e2e/basic_test.go](test/e2e/basic_test.go)
- [test/e2e/mode_test.go](test/e2e/mode_test.go)
- [test/e2e/volumeclaimtemplate_test.go](test/e2e/volumeclaimtemplate_test.go)

</details>



This page provides a deep technical dive into the `SandboxReconciler`, the core control loop responsible for managing the lifecycle of `Sandbox` resources [controllers/sandbox_controller.go:181-261](). It covers the reconciliation loop execution flow, NameHash-based identification, field indexes, child resource reconciliation (PVCs, Pods, Services), informer cache transforms, write-behind metadata patching, rawpatch utilities, expiry management, and status aggregation.

---

## Purpose and Scope

The `SandboxReconciler` implemented in `controllers/sandbox_controller.go` orchestrates the translation of declarative `Sandbox` specifications (`agents.x-k8s.io/v1beta1`) into live Kubernetes primitives (`corev1.Pod`, `corev1.Service`, `corev1.PersistentVolumeClaim`). Its scope encompasses single-tenant sandbox isolation, health monitoring via condition aggregation, network identifier mapping, and automated cleanup upon expiration or termination.

---

## The Reconcile Loop

The `Reconcile(ctx context.Context, req ctrl.Request) (ctrl.Result, error)` function in `controllers/sandbox_controller.go` implements the standard controller-runtime reconciliation pattern. It is triggered by events on `Sandbox` objects or their owned child resources [controllers/sandbox_controller.go:181-191]().

### Execution Flow
1. **Fetch Resource**: Retrieves the `Sandbox` instance from the API server informer cache [controllers/sandbox_controller.go:183-191]().
2. **Tracing**: Starts an OpenTelemetry span and injects trace headers [internal/metrics/tracing.go:100-106]().
3. **Deletion Check**: If `DeletionTimestamp` is set, the reconciler exits early, relying on Kubernetes garbage collection for owned child objects [controllers/sandbox_controller.go:222-226]().
4. **Expiry Check**: Evaluates if the Sandbox has exceeded its `ShutdownTime` or terminal TTL [controllers/sandbox_controller.go:545-552]().
5. **Resource Alignment**:
   * If expired: Executes `handleSandboxExpiry` to tear down resources based on `ShutdownPolicy` [controllers/sandbox_controller.go:554-578]().
   * If active: Executes `reconcileChildResources` to ensure PVCs, Pods, and Services exist and align with the specification [controllers/sandbox_controller.go:240-242]().
6. **Status Update**: Aggregates condition states and updates `SandboxStatus` [controllers/sandbox_controller.go:253-261]().

Title: "SandboxReconciler Logic Flow"
```mermaid
graph TD
    Reconcile["Reconcile(ctx, req)"] --> GetSandbox["Get Sandbox object"]
    GetSandbox --> DeletionCheck{"DeletionTimestamp set?"}
    DeletionCheck -- "Yes" --> Exit["Exit / No-op"]
    DeletionCheck -- "No" --> ExpiryCheck["handleSandboxExpiry() check"]
    
    ExpiryCheck -- "Expired" --> HandleExpiry["handleSandboxExpiry()"]
    ExpiryCheck -- "Active" --> RecChild["reconcileChildResources()"]
    
    HandleExpiry --> UpdateStatus["updateStatus()"]
    RecChild --> UpdateStatus
    UpdateStatus --> ExitLoop["Return Result"]

    subgraph "reconcileChildResources"
        RecChild --> RecPVC["reconcilePVCs()"]
        RecPVC --> RecPod["reconcilePod()"]
        RecPod --> RecSvc["reconcileService()"]
        RecSvc --> ComputeCond["computeConditions()"]
    end
```
Sources: [controllers/sandbox_controller.go:181-261](), [controllers/sandbox_controller.go:273-313](), [internal/metrics/tracing.go:100-106]()

---

## NameHash-Based Identification and Field Indexes

### NameHash Identification
The controller uses a consistent hashing mechanism to identify and select resources belonging to a specific Sandbox. The `sandboxLabel` constant (`agents.x-k8s.io/sandbox-name-hash`) is stamped on every Pod and Service created or adopted by the controller [controllers/sandbox_controller.go:52-60](). The `NameHash` function generates an FNV-1a hash of the Sandbox's name to populate this label, ensuring collision-resistant lookups across warm-pool adoptions [test/e2e/basic_test.go:32-52]().

### Field Indexes
To optimize runtime queries and avoid full namespace scans, the controller manager registers field indexes during setup. Specifically, the pod informer maintains an index over the `sandboxLabel` value via `podSandboxNameHashIndex` (`.metadata.labels[...]`) [controllers/sandbox_controller.go:59-60](). This allows per-reconcile pod lookups to execute in $O(1)$ time [controllers/sandbox_controller.go:59-60]().

Sources: [controllers/sandbox_controller.go:52-60](), [controllers/sandbox_controller.go:334-344](), [test/e2e/basic_test.go:32-52]()

---

## Child Resource Reconciliation

### PersistentVolumeClaim (PVC) Reconciliation
The `reconcilePVCs` function evaluates `VolumeClaimTemplates` defined within `SandboxSpec` [k8s/crds/agents.x-k8s.io_sandboxes.yaml:191-197](). It ensures corresponding PVCs exist, configures object metadata, and sets controller ownership references via `ctrl.SetControllerReference` for automatic cascade deletion [controllers/sandbox_controller.go:481-509]().

### Pod Adoption and Creation
The `reconcilePod` function manages the execution workload:
1. **Search**: Queries existing Pods using the indexed `sandboxLabel` selector [controllers/sandbox_controller.go:334-344]().
2. **Adoption**: If an unowned Pod matches the expected name and labels, the controller claims it by attaching an `OwnerReference` [controllers/sandbox_controller.go:353-374](). Ownership checks are performed via `checkOwnership` [controllers/sandbox_controller.go:122-131]().
3. **Creation**: If no Pod exists and the `operatingMode` is set to `Running`, a new Pod is instantiated from the `PodTemplate` [controllers/sandbox_controller.go:381-393]().

### Service Reconciliation
The `reconcileService` function ensures a ClusterIP Service exists when requested [controllers/sandbox_controller.go:429-436](). It targets backing pods via the `sandboxLabel` selector and computes the `ServiceFQDN` (e.g., `<name>.<namespace>.svc.cluster.local`) for status reporting [controllers/sandbox_controller.go:452-470]().

Sources: [controllers/sandbox_controller.go:122-131](), [controllers/sandbox_controller.go:331-472](), [controllers/sandbox_controller.go:481-509](), [k8s/crds/agents.x-k8s.io_sandboxes.yaml:191-197]()

---

## Cache Transforms and Cache Options

To reduce memory consumption and garbage collection overhead in large clusters, controller-runtime informers utilize custom cache transforms.

### PodCacheTransform
The `PodCacheTransform` function intercepts cached `corev1.Pod` objects and strips unread fields before storage [controllers/sandbox_controller.go:100-109]():
*   **ManagedFields**: Dropped entirely as managed fields written via Server-Side Apply are never read by controllers [controllers/sandbox_controller.go:83-84]().
*   **Finalizers**: Dropped from cached pods [controllers/sandbox_controller.go:85-87]().
*   **Spec**: Pruned to retain only `spec.nodeName`, preventing large container spec structures from bloating controller memory [controllers/sandbox_controller.go:88-95]().

Title: "Pod Informer Cache Transformation Pipeline"
```mermaid
graph TD
    FullPodObject["corev1.Pod (Full Spec & ManagedFields)"] --> PodCacheTransform["PodCacheTransform(obj any)"]
    PodCacheTransform --> TransformedPod["corev1.Pod (Stripped ManagedFields, Finalizers, Spec)"]
    TransformedPod --> SandboxReconciler["SandboxReconciler (Reads metadata & nodeName)"]
```
Sources: [controllers/sandbox_controller.go:100-109](), [controllers/sandbox_controller.go:78-95](), [cmd/agent-sandbox-controller/cacheoptions.go:30-39](), [controllers/pod_cache_transform_test.go:29-50]()

---

## Write-Behind Metadata Patching and Rawpatch Utilities

### Write-Behind Metadata Patching
For high-frequency metadata adjustments (such as stripping eviction annotations during warm-pool adoption), the controller utilizes a write-behind mechanism. The `podMetadataFlushBound` constant bounds pending writes to a maximum of `1s`, minimizing API server QPS usage while ensuring safety constraints [controllers/sandbox_controller.go:64-70]().

### Rawpatch Utilities
The `internal/rawpatch` package provides lightweight JSON merge-patch helpers [internal/rawpatch/rawpatch.go:15-32](). Instead of standard client deep-copies and full object serialization, `rawpatch` constructs targeted JSON patch payloads directly for annotation and label updates. This is particularly useful for avoiding unnecessary object re-creations or full updates when only metadata changes are required.

Sources: [controllers/sandbox_controller.go:64-70](), [internal/rawpatch/rawpatch.go:15-32](), [internal/rawpatch/rawpatch_test.go:29-40](), [internal/rawpatch/rawpatch_bench_test.go:29-40]()

---

## Expiry and TTL Management

Sandboxes are ephemeral resources bounded by explicit lifecycle definitions:

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **ShutdownTime** | Absolute timestamp after which the sandbox is expired. | [k8s/crds/agents.x-k8s.io_sandboxes.yaml:400-401]() |
| **TTLSecondsAfterFinished** | Duration to wait after the Pod reaches a terminal phase before cleanup. | [k8s/crds/agents.x-k8s.io_sandboxes.yaml:402-403]() |
| **ShutdownPolicy** | Controls cleanup behavior: `Delete` removes the CRD; `Retain` deletes child resources but preserves the CRD object status. | [k8s/crds/agents.x-k8s.io_sandboxes.yaml:404-405]() |

Sources: [k8s/crds/agents.x-k8s.io_sandboxes.yaml:400-405](), [controllers/sandbox_controller.go:545-578]()

---

## Status Aggregation and Conditions

The `SandboxStatus` is updated at the conclusion of each reconciliation loop [controllers/sandbox_controller.go:253-261](). The `computeConditions` function evaluates the state of child resources to derive status conditions [controllers/sandbox_controller.go:273-313]().

1.  **Suspended Condition**: Tracks administrative suspension state (`operatingMode: Suspended`) [api/v1beta1/sandbox_types.go:46-52]().
2.  **Ready Condition**: Evaluates dependency health [api/v1beta1/sandbox_types.go:67-80](). Becomes `True` only when the backing Pod is `Running` and `Ready` with an assigned IP, and any required Service exists.
3.  **PodScheduled Condition**: Mirrors the backing Pod's scheduling condition [api/v1beta1/sandbox_types.go:109-114]().

Title: "Reconciliation Data Flow and Entities"
```mermaid
graph LR
    SandboxCRD["Sandbox CRD (agents.x-k8s.io/v1beta1)"] --> SandboxReconciler["SandboxReconciler"]
    SandboxReconciler --> SandboxLabel["SandboxNameHashLabel (agents.x-k8s.io/sandbox-name-hash)"]
    SandboxLabel -.-> Pod["corev1.Pod"]
    SandboxLabel -.-> Service["corev1.Service"]
    SandboxReconciler --> ComputeConditions["computeConditions()"]
    ComputeConditions --> SandboxStatus["sandboxv1beta1.SandboxStatus"]
    SandboxReconciler --> PVC["corev1.PersistentVolumeClaim"]
```
Sources: [controllers/sandbox_controller.go:52-60](), [api/v1beta1/sandbox_types.go:46-120](), [controllers/sandbox_controller.go:273-313]()

### Readiness and Suspension Reason Codes
| Reason | Condition Type | Description |
| :--- | :--- | :--- |
| `DependenciesReady` | `Ready` | Pod is Running/Ready, has an IP, and Service exists [api/v1beta1/sandbox_types.go:82-83](). |
| `DependenciesNotReady` | `Ready` | Pod is Pending, missing an IP, or Service is missing [api/v1beta1/sandbox_types.go:86-87](). |
| `SandboxSuspended` | `Ready` | The Sandbox has been administratively suspended [api/v1beta1/sandbox_types.go:106-107](). |
| `PodTerminated` | `Suspended` | The pod has been successfully terminated during suspension [api/v1beta1/sandbox_types.go:53-54](). |
| `InvalidConfiguration` | `Ready` | Permanent validation failure (e.g. overlong service name) [api/v1beta1/sandbox_types.go:96-104](). |

Sources: [api/v1beta1/sandbox_types.go:46-120](), [controllers/sandbox_controller_test.go:72-105]()

---

# Page: Observability: Metrics and Tracing

# Observability: Metrics and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/v1beta1/sandbox_types.go](api/v1beta1/sandbox_types.go)
- [cmd/metrics-docs-gen/main.go](cmd/metrics-docs-gen/main.go)
- [controllers/sandbox_controller.go](controllers/sandbox_controller.go)
- [controllers/sandbox_controller_test.go](controllers/sandbox_controller_test.go)
- [dev/tools/fix-api-docs](dev/tools/fix-api-docs)
- [docs/metrics.md](docs/metrics.md)
- [extensions/controllers/sandboxclaim_controller.go](extensions/controllers/sandboxclaim_controller.go)
- [extensions/controllers/sandboxclaim_controller_test.go](extensions/controllers/sandboxclaim_controller_test.go)
- [helm/crds/agents.x-k8s.io_sandboxes.yaml](helm/crds/agents.x-k8s.io_sandboxes.yaml)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/sandbox_collector.go](internal/metrics/sandbox_collector.go)
- [internal/metrics/sandbox_collector_test.go](internal/metrics/sandbox_collector_test.go)
- [internal/metrics/tracing.go](internal/metrics/tracing.go)
- [internal/metrics/warmpool_collector.go](internal/metrics/warmpool_collector.go)
- [internal/metrics/warmpool_collector_test.go](internal/metrics/warmpool_collector_test.go)
- [internal/metricsdocs/extract.go](internal/metricsdocs/extract.go)
- [internal/metricsdocs/extract_test.go](internal/metricsdocs/extract_test.go)
- [internal/metricsdocs/metricsdocs.go](internal/metricsdocs/metricsdocs.go)
- [internal/metricsdocs/metricsdocs_test.go](internal/metricsdocs/metricsdocs_test.go)
- [internal/metricsdocs/render.go](internal/metricsdocs/render.go)
- [internal/metricsdocs/render_test.go](internal/metricsdocs/render_test.go)
- [k8s/crds/agents.x-k8s.io_sandboxes.yaml](k8s/crds/agents.x-k8s.io_sandboxes.yaml)
- [test/e2e/basic_test.go](test/e2e/basic_test.go)
- [test/e2e/mode_test.go](test/e2e/mode_test.go)
- [test/e2e/volumeclaimtemplate_test.go](test/e2e/volumeclaimtemplate_test.go)

</details>



This page details the observability subsystem of `agent-sandbox`, which encompasses internal Prometheus metrics (counters, histograms, and build info), custom dynamic collectors for sandbox resources (`SandboxCollector`, `WarmPoolCollector`), OpenTelemetry tracing integration with W3C context propagation via annotations (`TraceContextAnnotation`), the `Instrumenter` interface, automated metrics documentation generation, and Helm-based `ServiceMonitor` and `PrometheusRule` wiring along with TLS secure serving options.

---

## Metrics Subsystem & Histograms

The internal metrics subsystem is initialized using the Prometheus Go client library and registered with the `controller-runtime` metrics registry. It tracks performance, provisioning latency, and state distributions across core and extension controllers.

### Key Prometheus Metrics

| Metric | Type | Help | Labels |
| :--- | :--- | :--- | :--- |
| `agent_sandbox_build_info` | Gauge | Agent sandbox controller build metadata exposed as labels with a constant value of 1. | `build_date`, `compiler`, `git_commit`, `git_version`, `go_version`, `platform` |
| `agent_sandbox_claim_controller_startup_latency_ms` | Histogram | Latency from the controller first observing the SandboxClaim to the claim reaching Ready in milliseconds. | `launch_type`, `sandbox_template` |
| `agent_sandbox_claim_creation_total` | Counter | Total number of Sandboxes created or adopted for a SandboxClaim. | `namespace`, `sandbox_template`, `launch_type`, `warmpool_name`, `pod_condition`, `created_by` |
| `agent_sandbox_claim_startup_latency_ms` | Histogram | End-to-end latency from a mutating admission webhook first observing the SandboxClaim (the agents.x-k8s.io/webhook-first-observed-at annotation) to the claim reaching Ready in milliseconds. Note: Only recorded for claims carrying that annotation. | `launch_type`, `sandbox_template` |
| `agent_sandbox_client_claim_startup_latency_ms` | Histogram | End-to-end latency from the client-recorded request time (the agents.x-k8s.io/client-first-requested-at annotation) to the claim reaching Ready in milliseconds. Note: Only recorded for claims carrying that annotation, and may be affected by clock skew between the client and controller. | `launch_type`, `sandbox_template` |
| `agent_sandbox_creation_latency_ms` | Histogram | Latency from Sandbox creation to the Sandbox Ready condition in milliseconds. Note: For warm launches the Sandbox is created by the SandboxWarmPool, so this measures the pool's provisioning time; a claim may adopt the Sandbox before or after it becomes Ready. | `namespace`, `launch_type`, `sandbox_template` |
| `agent_sandbox_warmpool_size` | Gauge | Number of sandboxes currently in each warm pool, labeled by sandbox status. | `namespace`, `warmpool_name`, `sandbox_template`, `sandbox_status` |
| `agent_sandboxes` | Gauge | Monitor the point-in-time number of sandboxes in the cluster. | `namespace`, `ready_condition`, `expired`, `launch_type`, `sandbox_template`, `owned_by`, `created_by` |

### Launch Types and Annotations
Metrics utilize specific launch classifications (`LaunchTypeWarm`, `LaunchTypeCold`, `LaunchTypeUnknown`) to distinguish execution paths. To track request lifecycles accurately across admission webhooks and controllers, specific annotations are injected and read. These include `agents.x-k8s.io/client-first-requested-at` (`ClientAnnotation`), `agents.x-k8s.io/controller-first-observed-at` (`ObservabilityAnnotation`), `agents.x-k8s.io/claim-first-ready-at` (`ClaimFirstReadyAnnotation`), and `agents.x-k8s.io/webhook-first-observed-at` (`WebhookAnnotation`). [internal/metrics/metrics.go:29-57]()

**Diagram: Metrics Subsystem Architecture (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Dynamic Sandbox Point-in-Time Counter"]
        B["Warm Pool Size Monitor"]
    end
    subgraph "CodeEntitySpace"
        SC["metrics.SandboxCollector"] -->|"Collect()"| SBS["metrics.AgentSandboxesMetricKey"]
        WPC["metrics.WarmPoolCollector"] -->|"Collect()"| WPS["metrics.WarmPoolSizeMetricKey"]
    end
    A --> SC
    B --> WPC
```
Sources: [internal/metrics/sandbox_collector.go:39-91](), [internal/metrics/warmpool_collector.go:41-46](), [internal/metrics/metrics.go:29-57]()

---

## Custom SandboxCollector & Dynamic Aggregation

Instead of updating an `agent_sandboxes` `GaugeVec` imperatively inside high-throughput controller reconcile loops, the codebase implements a custom Prometheus `prometheus.Collector` called `SandboxCollector` [internal/metrics/sandbox_collector.go:78-82]().

### Collection Mechanism
When Prometheus scrapes the controller endpoint (`/metrics`), `SandboxCollector.Collect()` executes the following pipeline [internal/metrics/sandbox_collector.go:103-169]():
1. Creates a context with a 5-second timeout (`metricsCollectTimeout`) [internal/metrics/sandbox_collector.go:35](), [internal/metrics/sandbox_collector.go:105-106]().
2. Lists all `Sandbox` resources cluster-wide using `client.UnsafeDisableDeepCopy` to eliminate $O(N)$ deep-copy overhead during scraping [internal/metrics/sandbox_collector.go:99](), [internal/metrics/sandbox_collector.go:108]().
3. Iterates over `sandboxList.Items`, determining readiness conditions (`sandboxv1beta1.SandboxConditionReady`) [internal/metrics/sandbox_collector.go:114-125](), launch types [internal/metrics/sandbox_collector.go:127-130](), template references from annotations [internal/metrics/sandbox_collector.go:132-137](), owner references (`SandboxClaim` or `SandboxWarmPool`) [internal/metrics/sandbox_collector.go:139-147](), and creator labels [internal/metrics/sandbox_collector.go:149-152]().
4. Aggregates counts into a map keyed by `AgentSandboxesMetricKey` [internal/metrics/sandbox_collector.go:39-47](), [internal/metrics/sandbox_collector.go:113]().
5. Emits constant metrics via `NewAgentSandboxesConstMetric()` to the scrape channel [internal/metrics/sandbox_collector.go:49-63](), [internal/metrics/sandbox_collector.go:166-168]().

**Diagram: SandboxCollector Execution Flow**
```mermaid
sequenceDiagram
    participant P as "PrometheusScraper"
    participant SC as "metrics.SandboxCollector"
    participant K8s as "KubernetesAPIServer"

    P->>SC: "Collect(ch)"
    SC->>K8s: "client.List(ctx, &sandboxList, client.UnsafeDisableDeepCopy)"
    K8s-->>SC: "SandboxList"
    Note over SC: "Aggregate counts into map[AgentSandboxesMetricKey]int"
    loop For each MetricKey
        SC->>P: "NewAgentSandboxesConstMetric(count, key)"
    end
```
Sources: [internal/metrics/sandbox_collector.go:35-169](), [internal/metrics/sandbox_collector_test.go:39-212]()

### WarmPoolCollector

Similar to the `SandboxCollector`, the `WarmPoolCollector` is a custom Prometheus collector that dynamically fetches warm pool sizes [internal/metrics/warmpool_collector.go:41-46](). It is registered via `RegisterWarmPoolCollector` [internal/metrics/warmpool_collector.go:58-67]().

When scraped, `WarmPoolCollector.Collect()` performs the following:
1. Lists all `SandboxWarmPool` resources [internal/metrics/warmpool_collector.go:79-83]().
2. Filters out terminating pools [internal/metrics/warmpool_collector.go:98-101]().
3. Initializes counts for each warm pool and sandbox status to zero [internal/metrics/warmpool_collector.go:110-119]().
4. Lists `Sandbox` resources that have the `SandboxWarmPoolLabel` [internal/metrics/warmpool_collector.go:128-132]().
5. Resolves the owning `SandboxWarmPool` using `metav1.GetControllerOf` and `utils.MatchesGroupKind` to handle owner references [internal/metrics/warmpool_collector.go:143-155]().
6. Emits constant metrics via `prometheus.MustNewConstMetric` [internal/metrics/warmpool_collector.go:176-185]().

**Diagram: WarmPoolCollector Execution Flow**
```mermaid
sequenceDiagram
    participant P as "PrometheusScraper"
    participant WPC as "metrics.WarmPoolCollector"
    participant K8s as "KubernetesAPIServer"

    P->>WPC: "Collect(ch)"
    WPC->>K8s: "client.List(ctx, &warmPoolList, client.UnsafeDisableDeepCopy)"
    K8s-->>WPC: "SandboxWarmPoolList"
    WPC->>K8s: "client.List(ctx, &sandboxList, client.HasLabels{SandboxWarmPoolLabel}, client.UnsafeDisableDeepCopy)"
    K8s-->>WPC: "SandboxList"
    Note over WPC: "Aggregate counts into map[WarmPoolSizeMetricKey]int"
    loop For each MetricKey
        WPC->>P: "MustNewConstMetric(count, key)"
    end
```
Sources: [internal/metrics/warmpool_collector.go:41-187](), [internal/metrics/warmpool_collector_test.go:62-210]()

---

## OpenTelemetry Tracing Integration & The Instrumenter Interface

The project integrates OpenTelemetry for distributed tracing across clients, webhooks, and controllers. Tracing is toggled via command-line flags and exported via OTLP gRPC.

### The Instrumenter Interface
To decouple business logic from tracing backends and support zero-overhead execution when tracing is disabled, the system defines the `Instrumenter` interface and a `noopInstrumenter` fallback. The `otelInstrumenter` implementation [internal/metrics/tracing.go:40-44]() provides the actual OpenTelemetry integration.

### Trace Context Propagation via Annotations
Cross-component propagation between asynchronous Kubernetes objects relies on serializing W3C Trace Context headers into JSON and storing them in the `opentelemetry.io/trace-context` annotation (`TraceContextAnnotation`) [internal/metrics/tracing.go:29]():
1. **Extraction**: `otelInstrumenter.StartSpan()` reads `TraceContextAnnotation` from target object annotations, unmarshals the map, and extracts the parent context via the W3C text map propagator [internal/metrics/tracing.go:60-70]().
2. **Injection**: `GetTraceContext()` injects active span contexts into a map carrier and serializes them to JSON for storage [internal/metrics/tracing.go:100-109]().

**Diagram: Trace Context Propagation Across Controller Boundary**
```mermaid
graph TD
    subgraph ClientOrWebhookSpace
        SDK["ClientOrWebhook"] -- "Injects W3C Context" --> ANNOT["opentelemetry.io/trace-context Annotation"]
    end

    subgraph ControllerReconciliationSpace
        ANNOT --> EXTRACT["otelInstrumenter.StartSpan()"]
        EXTRACT -- "Unmarshals JSON & Extract" --> CTX["context.Context"]
        CTX --> TRACE["Tracer.Start(ctx, spanName)"]
        TRACE --> SPAN["SpanActive"]
    end
```
Sources: [internal/metrics/tracing.go:29-109]()

---

## Metrics Documentation Generation

To ensure metric families, help strings, and label sets do not drift from the codebase, the project includes an automated metrics documentation generator package (`internal/metricsdocs`) and command-line harness (`cmd/metrics-docs-gen/main.go`).

Running `make generate-metrics-docs` parses Prometheus metric declarations in `internal/metrics/` and updates `docs/metrics.md`. The `internal/metricsdocs/extract.go` package contains the logic for extracting metric metadata from Go source files [internal/metricsdocs/extract.go:20-100](). The `internal/metricsdocs/render.go` package is responsible for rendering this extracted data into Markdown format [internal/metricsdocs/render.go:20-84](). Unit tests such as `TestExtractControllerMetrics` [internal/metricsdocs/extract_test.go:40-89]() pin baseline metric families and types to catch accidental renamings or unlabelled additions. The `TestPrometheusImportsStayInMetricsPackage` test ensures that all Prometheus client imports are confined to the `internal/metrics` package [internal/metricsdocs/metricsdocs_test.go:138-171]().

Sources: [internal/metricsdocs/extract.go:20-100](), [internal/metricsdocs/render.go:20-84](), [internal/metricsdocs/extract_test.go:40-89](), [internal/metricsdocs/metricsdocs_test.go:138-171](), [docs/metrics.md]()

---

## Helm ServiceMonitor, PrometheusRule, and TLS Secure Serving Wiring

In Kubernetes environments managed by Prometheus Operator (`monitoring.coreos.com/v1`), the controller metrics endpoint (`/metrics` on container port 8080) can be automatically scraped and monitored via Helm templates [helm/templates/servicemonitor.yaml:1-24]().

### Secure Serving and TLS Configuration
The controller supports optional secure metrics serving (`--metrics-secure-serving`) configurable with minimum TLS versions and cipher suites via `main.buildMetricsTLSOpts` and `main.alpnOpt` [cmd/agent-sandbox-controller/tlsconfig.go:24-59](). Unit tests validate cipher suite and ALPN fallback behavior [cmd/agent-sandbox-controller/tlsconfig_test.go:22-117]().

**Diagram: Metrics TLS Configuration (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T["Secure Metrics Serving TLS Configuration"]
    end
    subgraph "CodeEntitySpace"
        CFG["main.buildMetricsTLSOpts"] -->|"Parses versions & ciphers"| TLS["tls.Config"]
        ALPN["main.alpnOpt"] -->|"Adds http/1.1 fallback"| TLS
    end
    T --> CFG
    T --> ALPN
```
Sources: [cmd/agent-sandbox-controller/tlsconfig.go:24-59](), [cmd/agent-sandbox-controller/tlsconfig_test.go:22-117]()

### Helm ServiceMonitor and PrometheusRule Resources
When `metrics.serviceMonitor.enabled` is set to `true`, the chart renders a `ServiceMonitor` targeting the controller's `metrics` port [helm/templates/service.yaml:1-15](). When `metrics.prometheusRule.enabled` is set to `true`, alerting rules are generated via `prometheusrule.yaml` [helm/templates/prometheusrule.yaml:1-24]().

**Diagram: Helm Observability Resource Wiring**
```mermaid
graph LR
    subgraph HelmChart
        VAL["helm/values.yaml"] -->|metrics.serviceMonitor.enabled=true| SM_TPL["helm/templates/servicemonitor.yaml"]
        VAL -->|metrics.prometheusRule.enabled=true| PR_TPL["helm/templates/prometheusrule.yaml"]
        SM_TPL -- "Renders" --> SM_RES["ServiceMonitor Resource"]
        PR_TPL -- "Renders" --> PR_RES["PrometheusRule Resource"]
    end

    subgraph KubernetesCluster
        SM_RES -->|Scrapes /metrics| SVC["Service: agent-sandbox-controller (port 8080)"]
        PR_RES -->|Evaluates Alerts| PROM["Prometheus Operator"]
        SVC -- "Exposes metrics" --> CONTROLLER_POD["Controller Pod"]
    end
```
Sources: [helm/templates/deployment.yaml:32-45](), [helm/templates/service.yaml:1-15](), [k8s/controller.yaml:34-49]()

---

# Page: Extensions Layer

# Extensions Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [extensions/api/v1beta1/sandboxclaim_types.go](extensions/api/v1beta1/sandboxclaim_types.go)
- [extensions/api/v1beta1/sandboxtemplate_types.go](extensions/api/v1beta1/sandboxtemplate_types.go)
- [extensions/api/v1beta1/zz_generated.deepcopy.go](extensions/api/v1beta1/zz_generated.deepcopy.go)
- [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [test/e2e/extensions/shutdown_policy_test.go](test/e2e/extensions/shutdown_policy_test.go)
- [test/e2e/parallelism_test.go](test/e2e/parallelism_test.go)
- [test/e2e/warmpool_benchmark_test.go](test/e2e/warmpool_benchmark_test.go)

</details>



The **Extensions Layer** is an optional API group (`extensions.agents.x-k8s.io`) that provides high-level abstractions on top of the core `Sandbox` resource. While the core controller manages the lifecycle of individual sandboxes (Pods, Services, PVCs), the extensions layer introduces templates for reuse, claims for fast allocation, and warm pools for latency reduction.

The extensions layer is enabled via the `--extensions` flag in the `agent-sandbox-controller` [cmd/agent-sandbox-controller/main.go:96-96]().

### Extension Resource Composition

The extensions work together to provide a seamless "warm start" experience for agents. A `SandboxClaim` targets a `SandboxWarmPool` (which in turn references a `SandboxTemplate`) to request a sandbox; the controller then attempts to fulfill this claim by adopting a pre-warmed `Sandbox` from the pool.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User"] -->|defines| TmplDef["Template Definition"]
        User -->|submits| ClaimReq["Claim Request"]
        User -->|configures| PoolDef["Pool Definition"]
    end

    subgraph "Code_Entity_Space"
        ST_CRD["SandboxTemplate v1beta1"]
        SC_CRD["SandboxClaim v1beta1"]
        SWP_CRD["SandboxWarmPool v1beta1"]
    end

    subgraph "Core_Entity_Space"
        SB_CRD["Sandbox v1beta1"]
    end

    TmplDef --> ST_CRD
    ClaimReq --> SC_CRD
    PoolDef --> SWP_CRD
    SC_CRD --> SWP_Ref["SandboxWarmPoolRef"]
    SWP_Ref --> SWP_CRD
    SWP_CRD --> ST_Ref["SandboxTemplateRef"]
    ST_Ref --> ST_CRD
    SWP_CRD --> SB_CRD
    SC_CRD -->|adopts| SB_CRD
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:85-90](), [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:8-12]()

---

## 3.1 SandboxTemplate and SandboxTemplateReconciler

The `SandboxTemplate` resource defines a reusable blueprint for sandboxes. It encapsulates the `PodTemplate` (container images, resources, volumes) and optional `NetworkPolicy` configuration [extensions/api/v1beta1/sandboxtemplate_types.go:99-123]().

*   **Network Policy Management**: The reconciler manages `NetworkPolicy` objects based on the template's spec. It supports `Managed` (default) and `Unmanaged` modes for fine-grained control over network isolation [extensions/api/v1beta1/sandboxtemplate_types.go:42-50]().
*   **Secure Default Policy**: The system encourages a "Secure Default" posture, providing baseline egress/ingress rules to block sensitive destinations like Cloud Metadata servers and internal RFC1918 ranges when rules are omitted in `Managed` mode [extensions/api/v1beta1/sandboxtemplate_types.go:103-107]().
*   **Blueprint Composition**: `SandboxTemplateSpec` includes a `SandboxBlueprint` which contains the `PodTemplate` and `VolumeClaimTemplates` shared with the core `Sandbox` type [extensions/api/v1beta1/sandboxtemplate_types.go:97-97]().

For details, see [SandboxTemplate and SandboxTemplateReconciler](#3.1).

Sources: [extensions/api/v1beta1/sandboxtemplate_types.go:27-123](), [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:7-10]()

---

## 3.2 SandboxClaim and SandboxClaimReconciler

The `SandboxClaim` is the primary interface for consumers to request a sandbox. It decouples the request from specific infrastructure by targeting a template or warm pool reference [extensions/api/v1beta1/sandboxclaim_types.go:110-113]().

*   **Adoption vs. Cold Start**: The `SandboxClaimReconciler` attempts to find and "claim" a ready `Sandbox` from a pool. If a warm candidate is not immediately available, the reconciler may wait during a grace period before falling back to a cold start [extensions/api/v1beta1/sandboxclaim_types.go:110-113]().
*   **Lifecycle and Expiry**: Claims support a `ShutdownPolicy` (`Delete`, `DeleteForeground`, or `Retain`) and TTL-based expiration [extensions/api/v1beta1/sandboxclaim_types.go:43-58](). The `ShutdownTime` governs when the claim expires [extensions/api/v1beta1/sandboxclaim_types.go:63-71]().
*   **Status Propagation**: The claim status tracks the assigned `Sandbox` state and conditions, providing a stable reference for clients [extensions/api/v1beta1/sandboxclaim_types.go:142-150]().

For details, see [SandboxClaim and SandboxClaimReconciler](#3.2).

Sources: [extensions/api/v1beta1/sandboxclaim_types.go:41-83](), [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:2-18]()

---

## 3.3 SandboxWarmPool and SandboxWarmPoolReconciler

The `SandboxWarmPool` maintains a specified number of "ready" sandboxes in the background to minimize startup latency for incoming claims.

*   **Pool Scaling**: The `SandboxWarmPoolReconciler` ensures the number of available sandboxes matches the `replicas` count.
*   **Expectations Tracking**: To prevent churn, the reconciler uses an expectations tracker to account for in-flight sandbox creations and deletions before they are observed in the informer cache.
*   **Garbage Collection**: The reconciler identifies and deletes "stuck" warm pool sandboxes that fail to reach readiness within a grace period.
*   **Refill Shaping**: Refill behavior can be shaped using replenish delays and refill rates to cap the rate of sandbox creations per second.

For details, see [SandboxWarmPool and SandboxWarmPoolReconciler](#3.3).

Sources: [test/e2e/warmpool_benchmark_test.go:157-167]()

---

### Extension Resource Interaction Flow

The following diagrams illustrate how user requirements and lifecycle states bridge natural language operations to the code entity space.

**Natural Language Lifecycle to Code Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        FastAlloc["Fast Allocation Request"] -->|claims| WarmSandbox["Warm Sandbox"]
        ScheduledTerm["Scheduled Termination"] -->|enforces| ForegroundDelete["Foreground Cascade Deletion"]
        PoolMaintenance["Pool Maintenance"] -->|scales| WarmPoolReplica["Warm Pool Replicas"]
    end

    subgraph "Code_Entity_Space"
        SC_Type["SandboxClaimSpec"]
        Lifecycle_Type["Lifecycle"]
        SWP_Type["SandboxWarmPoolSpec"]
    end

    FastAlloc --> SC_Type
    ScheduledTerm --> Lifecycle_Type
    PoolMaintenance --> SWP_Type
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:61-83](), [test/e2e/extensions/shutdown_policy_test.go:37-88]()

**Resource Interaction Flow**

```mermaid
graph LR
    subgraph "API_Objects"
        SC["SandboxClaim v1beta1"]
        SWP["SandboxWarmPool v1beta1"]
        ST["SandboxTemplate v1beta1"]
    end

    subgraph "Core_Resources"
        SB["Sandbox v1beta1"]
        Pod["Pod v1"]
    end

    SC -->|references| SWP
    SWP -->|references| ST
    SWP -.->|pre-provisions| SB
    SC -->|adopts| SB
    SB -->|manages| Pod
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:110-113]()

---

### Observability and Metrics

The extensions layer integrates with the internal metrics subsystem to track startup latency and pool performance.

*   **Latency Tracking**: The `SandboxClaim` controller records latency from creation to readiness (`ClaimStartupLatency`) and from first observation to readiness (`ClaimControllerStartupLatency`).
*   **Launch Types**: Metrics distinguish between `warm` (adopted from a pool) and `cold` (freshly created) launches to measure the performance benefit of warm pools.
*   **Point-in-Time Monitoring**: The `AgentSandboxesDesc` metric provides a breakdown of sandboxes by namespace, readiness, and ownership.

Sources: []()

---

# Page: SandboxTemplate and SandboxTemplateReconciler

# SandboxTemplate and SandboxTemplateReconciler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/policy/network-policy-management/README.md](examples/policy/network-policy-management/README.md)
- [examples/policy/network-policy-management/nw_diagram.svg](examples/policy/network-policy-management/nw_diagram.svg)
- [extensions/controllers/sandboxtemplate_controller.go](extensions/controllers/sandboxtemplate_controller.go)
- [extensions/controllers/sandboxtemplate_controller_test.go](extensions/controllers/sandboxtemplate_controller_test.go)
- [k8s/extensions-rbac.generated.yaml](k8s/extensions-rbac.generated.yaml)

</details>



## Purpose and Scope

This page covers section 3.1 of the documentation, focusing on the `SandboxTemplate` custom resource definition (CRD) and the `SandboxTemplateReconciler` controller within the extensions API group (`extensions.agents.x-k8s.io`) [k8s/extensions-rbac.generated.yaml:51-55](). It details the structure of agent blueprints, pod templates, network policy specifications, and the reconciliation of managed `NetworkPolicy` objects under both Managed and Unmanaged modes [extensions/controllers/sandboxtemplate_controller.go:39-102]().

Sources:
[k8s/extensions-rbac.generated.yaml:51-55]()
[extensions/controllers/sandboxtemplate_controller.go:39-102]()

---

## SandboxTemplate API

The `SandboxTemplate` is a namespaced resource that serves as a reusable blueprint for creating sandboxes. It encapsulates the pod configuration and network security policies required for a specific agent runtime.

### Key Fields
- **`podTemplate`**: Describes the `PodSpec` used to create the agent sandbox. It defines container images, commands, and security contexts [extensions/controllers/sandboxtemplate_controller_test.go:67-69]().
- **`networkPolicyManagement`**: Determines whether the controller manages a `NetworkPolicy` for the template. Options are `Managed` (default) or `Unmanaged` [extensions/controllers/sandboxtemplate_controller.go:79-82]().
- **`networkPolicy`**: A restricted subset of the standard Kubernetes `NetworkPolicySpec` [extensions/controllers/sandboxtemplate_controller.go:109-121](). It allows defining `Ingress` and `Egress` rules while the controller manages `PodSelector` and `PolicyTypes` to ensure strict isolation [extensions/controllers/sandboxtemplate_controller.go:109-121]().

### Data Flow: Template to Sandbox

Title: "Resource Composition and Metadata Flow"
```mermaid
graph TD
    subgraph "Template_Space"
        ST["SandboxTemplate"]
        NP["NetworkPolicy"]
    end

    subgraph "Allocation_Space"
        SC["SandboxClaim"]
        SWP["SandboxWarmPool"]
    end

    subgraph "Core_Space"
        S["Sandbox"]
        P["Pod"]
    end

    ST -- "reconciles" --> NP
    SC -- "sandboxTemplateRef" --> ST
    SWP -- "sandboxTemplateRef" --> ST
    ST -- "provides_spec" --> S
    S -- "creates" --> P
    NP -- "selects_via_NameHash" --> P
```
Sources:
[extensions/controllers/sandboxtemplate_controller.go:104-122]()
[k8s/extensions-rbac.generated.yaml:51-55]()

---

## SandboxTemplateReconciler

The `SandboxTemplateReconciler` implements the `Reconcile` loop for `SandboxTemplate` objects [extensions/controllers/sandboxtemplate_controller.go:39-44](). Its primary duty is to maintain a `NetworkPolicy` in the same namespace, named `<template-name>-network-policy` [extensions/controllers/sandboxtemplate_controller.go:76-77]().

### Reconciliation Logic
1.  **Fetch Template**: Retrieves the `SandboxTemplate` instance using `r.Get` [extensions/controllers/sandboxtemplate_controller.go:56-62]().
2.  **Ensure Hash Label**: Calls `ensureTemplateRefHashLabel` to ensure the template itself is labeled with its own name hash [extensions/controllers/sandboxtemplate_controller.go:67-69](), [extensions/controllers/sandboxtemplate_controller.go:169-189]().
3.  **Check Management Mode**: If `NetworkPolicyManagement` is set to `Unmanaged`, the reconciler attempts to delete any existing `NetworkPolicy` it previously created and exits [extensions/controllers/sandboxtemplate_controller.go:85-102]().
4.  **Construct Desired State**:
    -   If `Spec.NetworkPolicy` is `nil`, it builds a "Secure Default" policy via `buildDefaultNetworkPolicySpec` [extensions/controllers/sandboxtemplate_controller.go:106-107]().
    -   If rules are provided, it wraps them in a `networkingv1.NetworkPolicySpec` that targets pods using a `sandboxTemplateRefHash` label [extensions/controllers/sandboxtemplate_controller.go:109-121]().
5.  **Sync Resource**: Performs an `equality.Semantic.DeepEqual` check between `existingNP.Spec` and `desiredSpec` [extensions/controllers/sandboxtemplate_controller.go:133-135](). If drift is detected, it updates the policy [extensions/controllers/sandboxtemplate_controller.go:137-141]().
6.  **Ownership**: The reconciler sets a controller reference on the created `NetworkPolicy` using `controllerutil.SetControllerReference` so it is automatically cleaned up when the `SandboxTemplate` is deleted [extensions/controllers/sandboxtemplate_controller.go:156-158]().

Title: "Reconciler Implementation and Architecture"
```mermaid
classDiagram
    class SandboxTemplateReconciler {
        +Client Client
        +Scheme *runtime.Scheme
        +Recorder events.EventRecorder
        +Tracer asmetrics.Instrumenter
        +Reconcile(ctx context.Context, req ctrl.Request) (ctrl.Result, error)
        +ensureTemplateRefHashLabel(ctx context.Context, template *extensionsv1beta1.SandboxTemplate) error
    }
    class SandboxTemplate {
        +ObjectMeta ObjectMeta
        +Spec SandboxTemplateSpec
    }
    class SandboxTemplateSpec {
        +PodTemplate PodTemplate
        +NetworkPolicy *NetworkPolicySpec
        +NetworkPolicyManagement NetworkPolicyManagement
    }
    SandboxTemplateReconciler ..> SandboxTemplate : "fetches_via_r.Get"
    SandboxTemplateReconciler --> "1" NetworkPolicy : "manages_via_r.Create_Update"
    SandboxTemplateReconciler ..> "buildDefaultNetworkPolicySpec" : "generates_secure_rules"
    SandboxTemplate --* SandboxTemplateSpec : contains
```
Sources:
[extensions/controllers/sandboxtemplate_controller.go:39-52]()
[extensions/controllers/sandboxtemplate_controller.go:169-189]()
[extensions/controllers/sandboxtemplate_controller.go:56-62]()
[k8s/extensions-rbac.generated.yaml:77-87]()

---

## NetworkPolicy Management Modes

The controller supports two distinct modes for handling network security, allowing users to choose between automated security and external policy engines.

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| **Managed** | The controller creates/updates a `NetworkPolicy` based on the template spec. This is the default behavior if the field is empty [extensions/controllers/sandboxtemplate_controller.go:80-82](). | Standard deployments requiring automated isolation. |
| **Unmanaged** | The controller deletes its managed policy. No new policy is created by this reconciler [extensions/controllers/sandboxtemplate_controller.go:85-101](). | Clusters using custom CNI policies, Service Meshes, or manual policy management [extensions/controllers/sandboxtemplate_controller_test.go:95-103](). |

Sources:
[extensions/controllers/sandboxtemplate_controller.go:79-102]()
[extensions/controllers/sandboxtemplate_controller_test.go:95-103]()

---

## Secure Default Policy

When a template is in `Managed` mode but provides no explicit `NetworkPolicy` rules, the reconciler applies a **Secure Default** configuration via the builder function [extensions/controllers/sandboxtemplate_controller.go:106-107]().

### Default Ingress
Allows traffic **only** from pods with the label `app: sandbox-router` in the `agent-sandbox-system` namespace [examples/policy/network-policy-management/README.md:45-47](). This prevents lateral movement between sandboxes and ensures all traffic enters through the controlled gateway.

### Default Egress (Strict Isolation)
The default egress follows a "Public Internet Only" strategy:
-   **Allowed**: All ports to the public internet (`0.0.0.0/0` and `::/0`) [examples/policy/network-policy-management/README.md:52]().
-   **Blocked**: Explicitly denies access to private RFC1918 ranges, internal IPv6 local ranges, and the cloud metadata server (`169.254.0.0/16`) using `IPBlock.Except` [examples/policy/network-policy-management/README.md:55-62]().

> [!WARNING]
> This policy intentionally blocks internal cluster DNS (CoreDNS) by default to prevent agents from probing for service discovery and leaking internal service names [examples/policy/network-policy-management/README.md:65-66]().

Sources:
[extensions/controllers/sandboxtemplate_controller.go:106-107]()
[examples/policy/network-policy-management/README.md:45-66]()

---

## Identification and Hashing

To ensure the `NetworkPolicy` correctly targets pods created from a specific template without creating a circular dependency on pod names, the controller uses a hashing mechanism.

-   **`SandboxTemplateRefHash`**: A function used to generate a unique identifier for a template name [extensions/controllers/sandboxtemplate_controller_test.go:51]().
-   **`sandboxTemplateRefHash`**: A label key applied to the `NetworkPolicy.Spec.PodSelector`. The reconciler ensures that the generated policy targets pods carrying this hash [extensions/controllers/sandboxtemplate_controller.go:110-114]().

Title: "Hashing and Identification Entity Relations"
```mermaid
graph LR
    subgraph "Logic"
        NH["SandboxTemplateRefHash(templateName string)"]
    end

    subgraph "Entity_SandboxTemplate"
        ST["SandboxTemplate"]
    end

    subgraph "Entity_NetworkPolicy"
        NP["NetworkPolicy"]
        SEL["PodSelector"]
    end

    subgraph "Entity_Pod"
        P["Pod"]
        L["Label"]
    end

    ST -- "name" --> NH
    NH -- "generates_hash" --> SEL
    NH -- "generates_hash" --> L
    SEL -- "selects" --> P
```
Sources:
[extensions/controllers/sandboxtemplate_controller.go:109-121]()
[extensions/controllers/sandboxtemplate_controller_test.go:51-61]()

---

# Page: SandboxClaim and SandboxClaimReconciler

# SandboxClaim and SandboxClaimReconciler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/v1beta1/sandbox_types.go](api/v1beta1/sandbox_types.go)
- [controllers/sandbox_controller.go](controllers/sandbox_controller.go)
- [controllers/sandbox_controller_test.go](controllers/sandbox_controller_test.go)
- [extensions/controllers/queue/simple_sandbox_queue.go](extensions/controllers/queue/simple_sandbox_queue.go)
- [extensions/controllers/queue/simple_sandbox_queue_test.go](extensions/controllers/queue/simple_sandbox_queue_test.go)
- [extensions/controllers/sandboxclaim_controller.go](extensions/controllers/sandboxclaim_controller.go)
- [extensions/controllers/sandboxclaim_controller_test.go](extensions/controllers/sandboxclaim_controller_test.go)
- [extensions/controllers/sandboxclaim_pod_exclusivity_test.go](extensions/controllers/sandboxclaim_pod_exclusivity_test.go)
- [extensions/controllers/sandboxclaim_rawpatch_test.go](extensions/controllers/sandboxclaim_rawpatch_test.go)
- [extensions/controllers/utils.go](extensions/controllers/utils.go)
- [extensions/controllers/utils_test.go](extensions/controllers/utils_test.go)
- [helm/crds/agents.x-k8s.io_sandboxes.yaml](helm/crds/agents.x-k8s.io_sandboxes.yaml)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/sandbox_collector.go](internal/metrics/sandbox_collector.go)
- [internal/metrics/sandbox_collector_test.go](internal/metrics/sandbox_collector_test.go)
- [internal/metrics/tracing.go](internal/metrics/tracing.go)
- [internal/rawpatch/rawpatch.go](internal/rawpatch/rawpatch.go)
- [internal/rawpatch/rawpatch_bench_test.go](internal/rawpatch/rawpatch_bench_test.go)
- [internal/rawpatch/rawpatch_test.go](internal/rawpatch/rawpatch_test.go)
- [k8s/crds/agents.x-k8s.io_sandboxes.yaml](k8s/crds/agents.x-k8s.io_sandboxes.yaml)
- [test/e2e/basic_test.go](test/e2e/basic_test.go)
- [test/e2e/mode_test.go](test/e2e/mode_test.go)
- [test/e2e/volumeclaimtemplate_test.go](test/e2e/volumeclaimtemplate_test.go)

</details>



## Overview and Scope

The `SandboxClaim` CRD (`extensions.agents.x-k8s.io/v1beta1`) provides a consumer-facing request interface for isolated execution environments. The `SandboxClaimReconciler` (`extensions/controllers/sandboxclaim_controller.go`) manages the full lifecycle of these claims, bridging user requests to either pre-warmed sandboxes from a `SandboxWarmPool` (warm start) or fresh ones created via a `SandboxTemplate` (cold start).

This page details the implementation of the `SandboxClaim` API, the reconciliation lifecycle, the warm pool adoption algorithm, pod exclusivity enforcement, the `SimpleSandboxQueue` data structure, optimistic concurrency with rawpatch utilities, `ShutdownPolicy` enforcement, TTL management, and metric status propagation.

Sources: [extensions/controllers/sandboxclaim_controller.go:1-68]()

---

## SandboxClaim API Types

A `SandboxClaim` abstracts away the lower-level `Sandbox` specification details. While a core `Sandbox` requires a detailed `PodTemplate`, a `SandboxClaim` references a template or warm pool directly.

### Key Fields and Semantics
*   **`spec.warmPoolRef`**: Specifies a reference to a `SandboxWarmPool` to attempt a low-latency warm start [extensions/controllers/sandboxclaim_controller.go:120-121]().
*   **`spec.lifecycle.shutdownTime`**: Absolute timestamp marking when the claim and its resources should be cleaned up [docs/api.md:53]().
*   **`spec.lifecycle.shutdownPolicy`**: Dictates cleanup behavior (`Delete` vs. `Retain`) after expiration [docs/api.md:54]().
*   **`spec.additionalPodMetadata`**: Labels and annotations injected into the backing Pod's metadata during warm adoption or cold creation.
*   **`spec.env`**: Container environment variables subject to template validation rules.
*   **`spec.volumeClaimTemplates`**: Custom PVC declarations subject to template constraints.

Sources: [extensions/controllers/sandboxclaim_controller.go:115-134](), [docs/api.md:50-55]()

---

## Reconciliation Lifecycle: Warm Start vs. Cold Start

The `SandboxClaimReconciler` determines whether to adopt an existing warm sandbox or execute a cold start. If a claim specifies custom environment variables (`spec.env`) or volume claim templates (`spec.volumeClaimTemplates`) that preclude warm reuse, the controller bypasses the warm pool and performs a cold start [extensions/controllers/sandboxclaim_controller.go:98-127]().

### Lifecycle Code Entities and Data Flow

Diagram bridging natural language lifecycle steps to code entities in `extensions/controllers/sandboxclaim_controller.go`:

```mermaid
graph TD
    SandboxClaimReconcilerReconcile[""SandboxClaimReconciler.Reconcile()""] --> checkExpiration[""checkExpiration()""]
    checkExpiration -- "Expired" --> ShutdownPolicyDecision[""ShutdownPolicy Decision""]
    ShutdownPolicyDecision -- "Delete" --> DeleteClaim[""r.Delete(ctx, claim)""]
    ShutdownPolicyDecision -- "Retain" --> reconcileExpired[""reconcileExpired()""]
    
    checkExpiration -- "Active" --> reconcileActive[""reconcileActive()""]
    reconcileActive --> getOrCreateSandbox[""getOrCreateSandbox()""]
    
    getOrCreateSandbox --> HasExistingSandbox{"Existing Sandbox?"}
    HasExistingSandbox -- "Yes" --> ReturnSandbox[""Return Existing Sandbox""]
    HasExistingSandbox -- "No" --> CustomEnvVCT{"Custom Env/VCT?"}
    
    CustomEnvVCT -- "Yes (Cold Start)" --> createSandboxFromTemplate[""createSandboxFromTemplate()""]
    CustomEnvVCT -- "No (Warm Start)" --> tryAdoptFromWarmPool[""tryAdoptFromWarmPool()""]
    
    tryAdoptFromWarmPool --> CandidateFound{"Candidate Found?"}
    CandidateFound -- "Yes" --> SetControllerReference[""controllerutil.SetControllerReference()""]
    CandidateFound -- "No / Fallback" --> createSandboxFromTemplate
    
    SetControllerReference --> UpdateMetadata[""Update Sandbox Metadata & Annotations""]
    createSandboxFromTemplate & UpdateMetadata & ReturnSandbox --> syncSandboxStatus[""syncSandboxStatus()""]
    syncSandboxStatus --> UpdateStatus[""updateStatus()""]
```
Sources: [extensions/controllers/sandboxclaim_controller.go:1-168]()

---

## Warm Pool Adoption Algorithm and Pod Exclusivity

To achieve sub-second sandbox provisioning, the `SandboxClaimReconciler` pops candidate sandboxes from the `queue.SandboxQueue` [extensions/controllers/sandboxclaim_controller.go:54]().

### Exclusivity and Conflict Resolution
1.  **Queue Pop**: The reconciler retrieves a `queue.SandboxKey` associated with the target warm pool [extensions/controllers/queue/simple_sandbox_queue.go:30-36]().
2.  **Controller Reference Stamping**: The reconciler assigns the claim as the owner of the `Sandbox` using `controllerutil.SetControllerReference` [extensions/controllers/sandboxclaim_controller.go:45]().
3.  **Optimistic Concurrency**: If another concurrent claim adopts the same sandbox instance first, the Kubernetes API server returns a 409 Conflict. The reconciler catches this as `errAdoptionConflict` [extensions/controllers/sandboxclaim_controller.go:84-87](), retries with the next candidate in the queue, and upholds the 1:1 sandbox-to-pod invariant tested in `TestWarmPoolPodExclusivity` [extensions/controllers/sandboxclaim_pod_exclusivity_test.go:42-45]().

### Adoption Sequence

Diagram mapping adoption workflow to function and class entities (`SandboxClaimReconciler`, `SimpleSandboxQueue`):

```mermaid
sequenceDiagram
    participant SandboxClaimReconciler as ""SandboxClaimReconciler""
    participant SimpleSandboxQueue as ""queue.SimpleSandboxQueue""
    participant K8sAPI as ""Kubernetes API Server""

    SandboxClaimReconciler->>SimpleSandboxQueue: ""Get(namespacedWarmPoolName)""
    SimpleSandboxQueue-->>SandboxClaimReconciler: ""SandboxKey {Namespace, Name}""
    SandboxClaimReconciler->>K8sAPI: ""Get Sandbox (v1beta1.Sandbox)""
    SandboxClaimReconciler->>SandboxClaimReconciler: ""controllerutil.SetControllerReference(claim, sandbox)""
    SandboxClaimReconciler->>K8sAPI: ""Update Sandbox (Optimistic Lock)""
    alt Success
        K8sAPI-->>SandboxClaimReconciler: ""200 OK""
        SandboxClaimReconciler->>SandboxClaimReconciler: ""syncSandboxStatus() Ready=True""
    else Conflict
        K8sAPI-->>SandboxClaimReconciler: ""409 Conflict (errAdoptionConflict)""
        SandboxClaimReconciler->>SimpleSandboxQueue: ""Pop Next Candidate""
    end
```
Sources: [extensions/controllers/sandboxclaim_controller.go:84-87](), [extensions/controllers/sandboxclaim_pod_exclusivity_test.go:42-135]()

---

## Simple Sandbox Queue Implementation

The warm pool queue is backed by `queue.SimpleSandboxQueue`, which wraps thread-safe synchronized queues per warm pool [extensions/controllers/queue/simple_sandbox_queue.go:38-42]().

### Queue Operations and Ghost Pod Prevention
*   **`Add`**: Pushes a `SandboxKey` into the pool's queue with $O(1)$ deduplication via an internal map `set` [extensions/controllers/queue/simple_sandbox_queue.go:121-138]().
*   **`RemoveItem`**: Handles "Ghost Pod" scenarios when the kubelet deletes a pod while it is queued. It shifts the slice and clears trailing references to prevent memory leaks [extensions/controllers/queue/simple_sandbox_queue.go:82-104]().
*   **`GetWithStrategy`**: Enables custom selection strategies (e.g., node-affinity or zone-aware pinning) over a thread-safe snapshot of items [extensions/controllers/queue/simple_sandbox_queue.go:165-209]().

Sources: [extensions/controllers/queue/simple_sandbox_queue.go:1-216]()

---

## Optimistic Concurrency and Rawpatch

The reconciler avoids full object serialization overhead during frequent annotation updates by utilizing low-level JSON merge patches via the `rawpatch` subsystem [extensions/controllers/sandboxclaim_controller.go:57]().

### Annotation Initialization
Functions like `initializeAnnotations` stamp the first-observed timestamp and OpenTelemetry trace context onto `SandboxClaim` objects using JSON merge patches. This guarantees byte-exact wire payloads while maintaining backward compatibility with `client.MergeFrom`.

Sources: [extensions/controllers/sandboxclaim_controller.go:57](), [extensions/controllers/sandboxclaim_rawpatch_test.go:48-150]()

---

## ShutdownPolicy Enforcement and TTL Management

When a `SandboxClaim` reaches its `shutdownTime` or exceeds `ttlSecondsAfterFinished`, the reconciler executes cleanup based on `ShutdownPolicy`:

| Policy | Behavior on Expiration |
| :--- | :--- |
| `Delete` | Deletes the `SandboxClaim` resource and cascades deletion to the backing `Sandbox`. |
| `Retain` | Deletes underlying execution resources (Pod, Service) while retaining the `SandboxClaim` object, setting its `Ready` condition to `False` with reason `SandboxExpired`. |

Sources: [extensions/controllers/sandboxclaim_controller.go:63-127]()

---

## Status Propagation and Observability

The `SandboxClaim` controller mirrors status and metrics from the underlying `Sandbox` object to provide unified observability.

### Metrics and Tracking
*   **`cacheLagAttemptMap`**: A type-safe wrapper around `sync.Map` that tracks the number of consecutive `errSandboxAlreadyExists` requeues for a claim. This allows for geometric backoff in requeue delays for persistently lagging informers, preventing hot-looping on creation failures due to cache lag [extensions/controllers/sandboxclaim_controller.go:143-167](). The `cacheLagRequeueDelayFor` function calculates the exponential backoff, capped at `maxCacheLagRequeueDelay` (5 seconds) [extensions/controllers/sandboxclaim_controller.go:119-128]().
*   **`observedTimeMap`**: A thread-safe wrapper around `sync.Map` tracking timestamps and UIDs to calculate claim startup latencies accurately without stale cross-instance pollution.
*   **Metrics Integration**: Records `ClaimStartupLatency` and `ClaimControllerStartupLatency` histograms categorized by launch type (`warm` vs `cold`) [extensions/controllers/sandboxclaim_controller.go:56](). These metrics are defined in `internal/metrics/metrics.go` [internal/metrics/metrics.go:60-90](). `SandboxClaimCreationTotal` counts created or adopted sandboxes, labeled by namespace, template, launch type, warm pool name, and pod condition [internal/metrics/metrics.go:128-137]().

The `SandboxCollector` (`internal/metrics/sandbox_collector.go`) is a custom Prometheus collector that dynamically fetches sandbox counts. It aggregates metrics based on `AgentSandboxesMetricKey` which includes `Namespace`, `ReadyCondition`, `Expired`, `LaunchType`, `Template`, `OwnedBy`, and `CreatedBy` [internal/metrics/sandbox_collector.go:38-47](). This collector avoids deep-copy overhead by using `client.UnsafeDisableDeepCopy` when listing sandboxes [internal/metrics/sandbox_collector.go:99-100]().

```mermaid
graph TD
    subgraph SandboxClaim Reconciliation
        A[SandboxClaim Reconcile] --> B{Warm Pool Ref?}
        B -- Yes --> C[Try Adopt from Warm Pool]
        B -- No --> D[Create Sandbox from Template (Cold Start)]
        C --> E{Adoption Successful?}
        E -- Yes --> F[Set Sandbox OwnerRef to SandboxClaim]
        E -- No --> D
        F --> G[Update Sandbox Metadata (Rawpatch)]
        D --> G
        G --> H[Sync Sandbox Status to SandboxClaim]
        H --> I[Update SandboxClaim Status]
        I --> J[Record Metrics]
    end

    subgraph Metrics Collection
        K[SandboxCollector.Collect()] --> L[List Sandboxes (UnsafeDisableDeepCopy)]
        L --> M[Aggregate Sandbox Metrics by AgentSandboxesMetricKey]
        M --> N[Emit Prometheus Metrics]
    end

    J --> K
```
**Diagram: SandboxClaim Reconciliation and Metrics Flow**
Sources: [extensions/controllers/sandboxclaim_controller.go:56](), [extensions/controllers/sandboxclaim_controller.go:139-167](), [extensions/controllers/sandboxclaim_controller.go:119-128](), [internal/metrics/metrics.go:60-90](), [internal/metrics/metrics.go:128-137](), [internal/metrics/sandbox_collector.go:38-47](), [internal/metrics/sandbox_collector.go:99-100]()

---

# Page: SandboxWarmPool and SandboxWarmPoolReconciler

# SandboxWarmPool and SandboxWarmPoolReconciler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent-sandbox-controller/main.go](cmd/agent-sandbox-controller/main.go)
- [cmd/agent-sandbox-controller/rest_client_metrics_test.go](cmd/agent-sandbox-controller/rest_client_metrics_test.go)
- [controllers/sandbox_podtemplate_fields_test.go](controllers/sandbox_podtemplate_fields_test.go)
- [docs/configuration.md](docs/configuration.md)
- [extensions/api/v1beta1/sandboxwarmpool_types.go](extensions/api/v1beta1/sandboxwarmpool_types.go)
- [extensions/controllers/sandboxwarmpool_controller.go](extensions/controllers/sandboxwarmpool_controller.go)
- [extensions/controllers/sandboxwarmpool_controller_test.go](extensions/controllers/sandboxwarmpool_controller_test.go)
- [extensions/controllers/sandboxwarmpool_overcreation_test.go](extensions/controllers/sandboxwarmpool_overcreation_test.go)
- [extensions/controllers/warmpool_expectations.go](extensions/controllers/warmpool_expectations.go)
- [extensions/controllers/warmpool_expectations_test.go](extensions/controllers/warmpool_expectations_test.go)
- [helm/Chart.yaml](helm/Chart.yaml)
- [helm/README.md](helm/README.md)
- [helm/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)
- [helm/templates/_controller-args.tpl](helm/templates/_controller-args.tpl)
- [helm/templates/servicemonitor.yaml](helm/templates/servicemonitor.yaml)
- [helm/values.yaml](helm/values.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)
- [olm/bundle/manifests/agents.x-k8s.io_sandboxes.yaml](olm/bundle/manifests/agents.x-k8s.io_sandboxes.yaml)
- [olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxtemplates.yaml](olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [olm/config/crd/bases/agents.x-k8s.io_sandboxes.yaml](olm/config/crd/bases/agents.x-k8s.io_sandboxes.yaml)
- [olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxtemplates.yaml](olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)
- [test/e2e/extensions/warmpool_rollout_test.go](test/e2e/extensions/warmpool_rollout_test.go)

</details>



## Purpose and Scope

This page covers the `SandboxWarmPool` custom resource definition (CRD) and the `SandboxWarmPoolReconciler` controller within the extensions API group (`extensions.agents.x-k8s.io`). It documents pool reconciliation mechanics, expectations tracking, over-creation guards, refill rate limiting via token buckets, stuck sandbox garbage collection, scale-down priorities, update strategies (`Recreate` versus `OnReplenish`), secure-by-default policies, and Server-Side Apply status updates.

Sources:
- [extensions/api/v1beta1/sandboxwarmpool_types.go:116-126]()
- [helm/README.md:19-27]()

---

## SandboxWarmPool API and Specification

The `SandboxWarmPool` custom resource defines a desired replica count of pre-allocated `Sandbox` instances and references a `SandboxTemplate` configuration. It implements scaling semantics for pre-warmed execution environments.

| Field | Type | Description |
| :--- | :--- | :--- |
| `spec.replicas` | `int32` | The desired number of pre-allocated sandboxes to maintain. Defaults to 1. [extensions/api/v1beta1/sandboxwarmpool_types.go:44-47]() |
| `spec.sandboxTemplateRef` | `SandboxTemplateRef` | Reference to the `SandboxTemplate` used to configure the sandboxes in this pool. [extensions/api/v1beta1/sandboxwarmpool_types.go:49-51]() |
| `spec.updateStrategy` | `SandboxWarmPoolUpdateStrategy` | Strategy for updating pods when the template changes (`Recreate` or `OnReplenish`). Defaults to `OnReplenish`. [extensions/api/v1beta1/sandboxwarmpool_types.go:57-62]() |
| `status.replicas` | `int32` | Total number of sandboxes currently tracked by the pool. [extensions/api/v1beta1/sandboxwarmpool_types.go:95-97]() |
| `status.readyReplicas`| `int32` | Number of sandboxes in the pool that have reached the `Ready` state. [extensions/api/v1beta1/sandboxwarmpool_types.go:99-101]() |
| `status.selector` | `string` | The label selector used to find the pods in the pool. [extensions/api/v1beta1/sandboxwarmpool_types.go:103-105]() |
| `status.observedGeneration` | `int64` | The most recent generation observed by the controller. [extensions/api/v1beta1/sandboxwarmpool_types.go:107-113]() |

The `SandboxWarmPool` CRD is defined in [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml]() and [extensions/api/v1beta1/sandboxwarmpool_types.go](). It has `shortNames` of `swp` [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml:15]().

Sources:
- [extensions/api/v1beta1/sandboxwarmpool_types.go:39-149]()
- [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml:1-94]()

---

## Pool Reconciliation Architecture & Logic

The `SandboxWarmPoolReconciler` is responsible for managing `SandboxWarmPool` resources. It is enabled when the `controller.extensions` flag is set to `true` in the Helm chart [helm/README.md:19-27](). The `sandboxWarmPoolConcurrentWorkers` flag controls the maximum number of concurrent reconciles for the `SandboxWarmPool` controller, defaulting to `1` [helm/values.yaml:56]() and configurable via the `--sandbox-warm-pool-concurrent-workers` command-line argument [cmd/agent-sandbox-controller/main.go:76]().

The reconciliation loop involves:
1.  **Template Reference Indexing**: The `TemplateRefField` (`.spec.sandboxTemplateRef.name`) is used for indexing `SandboxWarmPools` by their template reference name [extensions/api/v1beta1/sandboxwarmpool_types.go:27-30]().
2.  **Sandbox Management**: The reconciler creates, deletes, and updates `Sandbox` resources to match the desired `spec.replicas` in the `SandboxWarmPool`.
3.  **Status Updates**: The `SandboxWarmPool`'s status, including `replicas` and `readyReplicas`, is updated to reflect the current state of the pool [extensions/api/v1beta1/sandboxwarmpool_types.go:94-101]().

### Diagram: Code Entity to System Architecture Mapping

```mermaid
graph TD
    SWPR["SandboxWarmPoolReconciler"] -->|Manages| SWP["SandboxWarmPool"]
    SWPR -->|CreatesDeletesUpdates| SB["Sandbox"]
    SWPR -->|Reads| ST["SandboxTemplate"]
    SWPR -->|UpdatesStatus| SWP
    
    subgraph "Controller Manager"
        CM["Manager"] -->|Enables| SWPR
    end

    subgraph "Configuration"
        HC["helm/values.yaml"] -->|controller.extensions| CM
        HC -->|controller.sandboxWarmPoolConcurrentWorkers| SWPR
        CLI["cmd/agent-sandbox-controller/main.go"] -->|--sandbox-warm-pool-concurrent-workers| SWPR
    end
```
Sources:
- [extensions/api/v1beta1/sandboxwarmpool_types.go:27-30]()
- [extensions/api/v1beta1/sandboxwarmpool_types.go:94-101]()
- [helm/README.md:19-27]()
- [helm/values.yaml:56]()
- [cmd/agent-sandbox-controller/main.go:76]()

---

## Expectations Tracking and Over-Creation Guards

To prevent over-creation of sandboxes due to stale informer caches, the `SandboxWarmPoolReconciler` uses an expectations mechanism implemented in `warmPoolExpectations` [extensions/controllers/warmpool_expectations.go:68-74](). This is crucial when the controller issues `Create` operations, and the informer cache has not yet observed these new objects. Without expectations, the controller might repeatedly attempt to create sandboxes to meet the desired replica count, leading to an excessive number of sandboxes.

The `laggingClient` in tests [extensions/controllers/sandboxwarmpool_overcreation_test.go:50-56]() simulates this scenario by hiding newly created `Sandbox` objects from `List` calls until `catchUp()` is invoked [extensions/controllers/sandboxwarmpool_overcreation_test.go:100-104](). The `TestReconcilePool_NoOverCreationWithStaleCache` test [extensions/controllers/sandboxwarmpool_overcreation_test.go:138-183]() specifically verifies that the reconciler does not over-create sandboxes even when the cache lags behind. The `warmPoolSandboxEventHandler` [extensions/controllers/sandboxwarmpool_overcreation_test.go:168]() plays a role in satisfying these expectations once the created sandboxes become visible in the cache.

### Diagram: Expectations and Cache Synchronization Flow

```mermaid
graph TD
    WPR["SandboxWarmPoolReconciler"] -->|CreateSandbox| K8sAPI["Kubernetes API Server"]
    WPR -->|TryExpectCreations(poolKey)| EXP["warmPoolExpectations"]
    
    K8sAPI --Async-->|InformerCacheUpdate| INF["InformerCache"]
    
    INF -->|SandboxVisible| WPR_EVENT_HANDLER["warmPoolSandboxEventHandler.Create"]
    WPR_EVENT_HANDLER -->|CreationObserved(poolKey)| EXP
    
    EXP -->|SatisfiedExpectations(poolKey)| WPR
    
    subgraph "Test Simulation"
        LC["laggingClient"] -->|HidesSandboxes| INF
        LC -->|catchUp()| INF
    end
```
Sources:
- [extensions/controllers/sandboxwarmpool_overcreation_test.go:50-56]()
- [extensions/controllers/sandboxwarmpool_overcreation_test.go:100-104]()
- [extensions/controllers/sandboxwarmpool_overcreation_test.go:138-183]()
- [extensions/controllers/sandboxwarmpool_overcreation_test.go:168]()
- [extensions/controllers/warmpool_expectations.go:68-74]()

---

## Refill Token Bucket and Rate Limiting

When sandboxes leave the pool (e.g., adopted by `SandboxClaim` objects), the pool must replenish them. Two controls manage this burst behavior:
- `sandboxWarmPoolReplenishDelay`: Defers replacement creation to let claim bursts consume API server request budget first. This is configurable via the Helm chart [helm/values.yaml:58]() and passed as a flag to the controller [helm/templates/_controller-args.tpl:65-67](). The corresponding command-line argument is `--sandbox-warm-pool-replenish-delay` [cmd/agent-sandbox-controller/main.go:79]().
- `sandboxWarmPoolMaxRefillRate`: Enforces a per-pool token-bucket rate limit on replacement creations, smoothing deficit-burst refreshes into a paced stream. This is also configurable via the Helm chart [helm/values.yaml:59]() and passed as a flag [helm/templates/_controller-args.tpl:68-70](). The corresponding command-line argument is `--sandbox-warm-pool-max-refill-rate` [cmd/agent-sandbox-controller/main.go:80](). A value of `0` means unpaced.

Sources:
- [helm/values.yaml:58-59]()
- [helm/templates/_controller-args.tpl:65-70]()
- [cmd/agent-sandbox-controller/main.go:79-80]()

---

## Stuck Sandbox Garbage Collection & Unschedulable Hold

Pool sandboxes that fail to reach a `Ready` state within `sandboxWarmPoolReadinessGracePeriod` (default `5m`) are considered stuck and are garbage-collected and replaced. This grace period is configurable via Helm [helm/values.yaml:60]() and passed as a controller argument [helm/templates/_controller-args.tpl:71-73](). The corresponding command-line argument is `--sandbox-warm-pool-readiness-grace-period` [cmd/agent-sandbox-controller/main.go:83](). The default value is `5 * time.Minute` [extensions/controllers/sandboxwarmpool_controller.go:69]().

However, if the backing Pod's status indicates it is `Unschedulable` (e.g., due to cluster resource exhaustion), the reconciler holds the sandbox and pauses churn, rechecking periodically at `sandboxWarmPoolUnschedulableRecheckInterval` (default `1m`). This interval is also configurable via Helm [helm/values.yaml:61]() and passed as a controller argument [helm/templates/_controller-args.tpl:74-76](). The corresponding command-line argument is `--sandbox-warm-pool-unschedulable-recheck-interval` [cmd/agent-sandbox-controller/main.go:84](). The default value is `time.Minute` [extensions/controllers/sandboxwarmpool_controller.go:81]().

Sources:
- [helm/values.yaml:60-61]()
- [helm/templates/_controller-args.tpl:71-76]()
- [cmd/agent-sandbox-controller/main.go:83-84]()
- [extensions/controllers/sandboxwarmpool_controller.go:69]()
- [extensions/controllers/sandboxwarmpool_controller.go:81]()

---

## Update Strategies and Scale-Down Priority

### Update Strategies
The `spec.updateStrategy` [extensions/api/v1beta1/sandboxwarmpool_types.go:57-62]() controls how template changes propagate:
- `RecreateSandboxWarmPoolUpdateStrategyType` (`Recreate`): Deletes stale unclaimed sandboxes immediately so the pool only holds fresh sandboxes matching the current template. [extensions/api/v1beta1/sandboxwarmpool_types.go:71-75]()
- `OnReplenishSandboxWarmPoolUpdateStrategyType` (`OnReplenish`): Leaves stale unclaimed sandboxes in place. A stale sandbox is only replaced with a fresh one when it is manually deleted, or when it is claimed by a `SandboxClaim`. This is the default strategy [extensions/api/v1beta1/sandboxwarmpool_types.go:76-81](), [extensions/api/v1beta1/sandboxwarmpool_types.go:87]().

### Scale-Down Priority
When `spec.replicas` decreases, excess sandboxes are terminated in a specific order:
1.  **Unready First**: Sandboxes not yet in the `Ready` state are removed before operational ones.
2.  **Newest First**: Within equivalent readiness states, newer instances are pruned first to maximize the warm duration of retained instances.

Sources:
- [extensions/api/v1beta1/sandboxwarmpool_types.go:57-62]()
- [extensions/api/v1beta1/sandboxwarmpool_types.go:71-81]()
- [extensions/api/v1beta1/sandboxwarmpool_types.go:87]()

---

## Secure-by-Default and Server-Side Apply Status Updates

When spinning up warm pool sandboxes, the controller applies secure defaults:
- If `enableWarmPoolEviction` is active (default `true`), pods are annotated with `cluster-autoscaler.kubernetes.io/safe-to-evict` [extensions/controllers/sandboxwarmpool_controller.go:59](). This is configurable via Helm [helm/values.yaml:62]() and passed as a controller argument [helm/templates/_controller-args.tpl:77-79](). The corresponding command-line argument is `--enable-warm-pool-eviction` [cmd/agent-sandbox-controller/main.go:85]().
- Template hashes and warm-pool selector labels (`agents.x-k8s.io/warm-pool-sandbox`) are injected.

Status updates are committed using Server-Side Apply (SSA), updating `status.replicas` and `status.readyReplicas` atomically. The `SandboxWarmPool` CRD defines `subresources.status` and `subresources.scale` [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml:89-94](), enabling efficient status and scale management.

Sources:
- [helm/values.yaml:62]()
- [helm/templates/_controller-args.tpl:77-79]()
- [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml:89-94]()
- [extensions/controllers/sandboxwarmpool_controller.go:59]()
- [cmd/agent-sandbox-controller/main.go:85]()

---

# Page: Client SDKs and Routing

# Client SDKs and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/integrations/README.md](clients/integrations/README.md)
- [clients/integrations/deepagents/README.md](clients/integrations/deepagents/README.md)
- [clients/integrations/gymnasium/README.md](clients/integrations/gymnasium/README.md)
- [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py](clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py)
- [clients/integrations/nemo-gym/README.md](clients/integrations/nemo-gym/README.md)
- [clients/integrations/openhands/README.md](clients/integrations/openhands/README.md)
- [examples/agent-sandbox-gymnasium/jupyter/rl_training.ipynb](examples/agent-sandbox-gymnasium/jupyter/rl_training.ipynb)
- [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py](examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py)
- [examples/agent-sandbox-rl/examples/rl_integration.md](examples/agent-sandbox-rl/examples/rl_integration.md)

</details>



Programmatic interaction with the `agent-sandbox` ecosystem is provided through multiple client interfaces: high-level client libraries in Python, Go, and TypeScript; specialized ecosystem adapters; generated Kubernetes clientsets; the Go `sandbox-router` reverse proxy; and the `sandboxd` gRPC/REST runtime process service. These components handle resource lifecycle management, connection routing, and OpenTelemetry context propagation across diverse runtime environments [clients/README.md:3-13]().

### Interaction Overview

The following diagram illustrates how the Client SDKs bridge the gap between user code and the Kubernetes-managed sandbox environment, utilizing the `sandbox-router` for request dispatching.

**Client-to-Sandbox Connectivity Flow**
```mermaid
graph TD
    subgraph "Client_Space"
        User_Code["User Code"] -- "uses" --> SandboxClient_Python["SandboxClient (Python)"]
        User_Code -- "uses" --> Go_SDK_Client["Go SDK Client"]
        User_Code -- "uses" --> TS_Client["TypeScript SDK"]
    end

    subgraph "Kubernetes_Control_Plane"
        Go_SDK_Client -- "manages" --> SandboxClaim_CRD["SandboxClaim CRD"]
        SandboxClient_Python -- "creates" --> SandboxClaim_CRD
    end

    subgraph "Data_Plane_Routing"
        SandboxClient_Python -- "HTTP/REST" --> sandbox_router_Go["sandbox-router (Go)"]
        Go_SDK_Client -- "HTTP/REST" --> sandbox_router_Go
        sandbox_router_Go -- "X-Sandbox-ID Routing" --> Sandbox_Pod["Sandbox Pod"]
        Sandbox_Pod -- "implements" --> sandboxd_gRPC_REST["sandboxd gRPC/REST"]
    end
```
**Sources:** [clients/python/agentic-sandbox-client/README.md:10-21](), [clients/go/README.md:11-20](), [clients/README.md:7-13]()

---

### 4.1 Python SDK (agentic-sandbox-client)

The Python SDK (`k8s-agent-sandbox`) is the primary interface for AI agents to request, interact with, and release sandboxes. It provides both synchronous `SandboxClient` and asynchronous `AsyncSandboxClient` implementations [clients/README.md:10]().

*   **Lifecycle Management**: The client manages `SandboxClaim` resources via `K8sHelper` or `AsyncK8sHelper`, resolving the underlying `Sandbox` name from the claim status even when adopted from a warm pool [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:42-132]().
*   **Connection Strategies**: Supports Gateway, Local Tunnel, In-Cluster, and Direct connection configs [clients/python/agentic-sandbox-client/README.md:12-22]().
*   **Core Interfaces**: The `Sandbox` object exposes `commands` for execution and `files` for filesystem operations [clients/python/agentic-sandbox-client/README.md:15-25]().
*   **Observability**: Integrates with OpenTelemetry for distributed tracing.

For details, see [Python SDK (agentic-sandbox-client)](#4.1).

**Sources:** [clients/python/agentic-sandbox-client/README.md:10-25](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:42-132](), [clients/README.md:10]()

---

### 4.2 Sandbox Router (Go)

The Go-based `sandbox-router` is a high-performance reverse proxy that acts as the data-plane gateway, allowing clients to use a single endpoint to reach many isolated sandbox pods using header-based routing [sandbox-router/README.md:1-23]().

*   **Routing Logic**: Uses the `X-Sandbox-ID` header and maintains a high-speed Pod-IP cache to minimize Kube-API lookups [sandbox-router/README.md:27-41]().
*   **Resolution Priority**: Resolves destinations via `X-Sandbox-Pod-IP` override, internal cache, and cluster DNS fallback [sandbox-router/README.md:37-47]().
*   **Security**: Supports `TokenReview` authentication and mTLS with certificate hot-reloading [sandbox-router/README.md:5-6]().

For details, see [Sandbox Router (Go)](#4.2).

**Sources:** [sandbox-router/README.md:1-47]()

---

### 4.3 GKE Extensions: PodSnapshot Client

The `PodSnapshotSandboxClient` is a specialized extension designed for environments supporting pod checkpointing and restoration on GKE.

*   **Functionality**: Triggers manual snapshots of running sandbox states and restores new sandboxes from those snapshots.
*   **Status Verification**: Checks whether a sandbox was restored from a snapshot using annotations like `podsnapshot.gke.io/ps-name`.

For details, see [GKE Extensions: PodSnapshot Client](#4.3).

**Sources:** [clients/README.md:7-13]()

---

### 4.4 Go SDK and Generated Clientsets

The high-level Go client SDK (`sigs.k8s.io/agent-sandbox/clients/go/sandbox`) manages sandbox lifecycles and provides commands and files APIs [clients/README.md:9]().

*   **High-Level Go Client**: Manages `SandboxClaim` provisioning, connection options, disconnect/reconnect behavior, and retry logic [docs/go_sdk_reference.md:13-71]().
*   **Generated Clientsets**: Provides auto-generated `client-go` typed clientsets, informers, and listers under `clients/k8s/` for custom Kubernetes controllers [clients/k8s/README.md:7-14]().

For details, see [Go SDK and Generated Clientsets](#4.4).

**Sources:** [clients/README.md:9](), [clients/k8s/README.md:7-14](), [docs/go_sdk_reference.md:13-71]()

---

### 4.5 sandboxd: gRPC Process Service and Filesystem REST API

`sandboxd` is the runtime daemon running inside the sandbox pod that provides execution and I/O capabilities.

*   **gRPC Process Service**: Implements process execution, streaming outputs, and PTY support.
*   **Filesystem REST API**: Provides endpoints for file operations under `/v1/files/{path}`.
*   **Discovery**: Endpoints are discovered via `SANDBOXD_GRPC_ADDR` and `SANDBOXD_REST_ADDR`.

For details, see [sandboxd: gRPC Process Service and Filesystem REST API](#4.5).

**Sources:** [clients/README.md:7-13]()

---

### 4.6 Client Integrations: MCP Server, DeepAgents, and OpenHands

Higher-level integration libraries built on top of the Python SDK support AI framework patterns [clients/README.md:11](). These integrations are located in the `clients/integrations/` directory [clients/integrations/README.md:3]().

*   **MCP Server**: Implements the Model Context Protocol to expose sandbox operations as LLM tools [clients/integrations/README.md:10]().
*   **DeepAgents**: Provides a LangChain DeepAgents execution backend (`K8sAgentSandbox`) [clients/integrations/README.md:9](). This allows `deepagents` to run in a secure, isolated Kubernetes sandbox environment [clients/integrations/deepagents/README.md:3-4](). The `K8sAgentSandbox` can be initialized from an existing claim name or from labels scope, using `SandboxClient` and `K8sAgentSandboxSettings` to specify the warmpool and namespace [clients/integrations/deepagents/README.md:14-68]().
*   **OpenHands**: Implements `AgentSandboxWorkspace` binding to `SandboxWarmPool` resources [clients/integrations/README.md:12](). This allows OpenHands conversations to run on pre-warmed Agent Sandbox pods, avoiding the overhead of cold-starting Docker containers [clients/integrations/openhands/README.md:1-15](). The `AgentSandboxWorkspace` can be configured with parameters such as `warmpool`, `namespace`, `api_key`, `endpoint_template`, and `router_url` [clients/integrations/openhands/README.md:138-152](). The `agent_sandbox_rl` package also provides adapters like `make_fleet_workspace` and `make_handle_workspace` to integrate OpenHands workspaces with a `SandboxFleet`, allowing the fleet to manage pod lifecycle [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py:15-38]().

For details, see [Client Integrations: MCP Server, DeepAgents, and OpenHands](#4.6).

**Sources:** [clients/integrations/README.md:3](), [clients/integrations/README.md:7-12](), [clients/integrations/deepagents/README.md:3-4](), [clients/integrations/deepagents/README.md:14-68](), [clients/integrations/openhands/README.md:1-15](), [clients/integrations/openhands/README.md:138-152](), [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py:15-38]()

---

### 4.7 Client Integrations: Gymnasium and NeMo-Gym

Reinforcement learning integration libraries bridging agent sandboxes with training frameworks.

*   **Gymnasium**: Wraps the Python SDK as a `gym.Env` [clients/integrations/README.md:7-11](). The `SandboxEnv` class provides a standard `gym.Env` interface, where each episode claims a fresh sandbox from a warm pool, actions are shell commands, and observations are stdout/stderr [clients/integrations/gymnasium/README.md:3-10](). Custom reward and termination functions can be defined by extending `RewardFn` and `TerminationFn` [clients/integrations/gymnasium/README.md:60-87]().
*   **NeMo-Gym**: Registers `agent_sandbox` as a sandbox provider backend for NVIDIA NeMo Gym [clients/integrations/README.md:11](). This integration allows NeMo Gym environments to acquire isolated execution sandboxes as `SandboxClaims` against `SandboxWarmPools`, enabling fast per-rollout sandbox acquisition [clients/integrations/nemo-gym/README.md:6-10](). It supports image-to-warmpool routing, where `sandbox_spec.image` is mapped to a specific warm pool [clients/integrations/nemo-gym/README.md:69-82]().

For details, see [Client Integrations: Gymnasium and NeMo-Gym](#4.7).

**Sources:** [clients/integrations/README.md:7-11](), [clients/integrations/gymnasium/README.md:3-10](), [clients/integrations/gymnasium/README.md:60-87](), [clients/integrations/nemo-gym/README.md:6-10](), [clients/integrations/nemo-gym/README.md:69-82]()

---

### 4.8 TypeScript SDK

The TypeScript client library under `clients/typescript/agentic-sandbox-client` provides programmatic access for TypeScript and JavaScript applications.

*   **APIs**: Exports `Sandbox` and `SandboxClient` interfaces mirroring Python and Go capabilities.
*   **Testing & Tooling**: Includes unit tests and lint configurations, exercised via TypeScript E2E test paths.

For details, see [TypeScript SDK](#4.8).

**Sources:** [clients/README.md:7-13]()

---

### 4.9 OpenAI Agents SDK Integration

The `clients/integrations/openai` package provides an integration for running OpenAI Agents tool calls inside sandboxes. This includes managing sessions, client options, and transport mechanisms. It also handles exposed ports and uses a `fake_k8s` test harness for development and testing.

For details, see [OpenAI Agents SDK Integration](#4.9).

**Sources:** [clients/README.md:7-13]()

---

### Code Mapping: Client Space to API Space

The following diagrams map specific code entities and classes within the SDKs and routing layers to their concrete Kubernetes resources and data plane routing mechanisms.

**SDK Entity Mapping to Kubernetes Resources**
```mermaid
classDiagram
    class K8sHelper {
        <<Python Class>>
        +create_sandbox_claim()
        +resolve_sandbox_name()
    }
    class AsyncK8sHelper {
        <<Python Class>>
        +create_sandbox_claim()
        +resolve_sandbox_name()
    }
    class SandboxClaim {
        <<K8s CRD>>
        +spec.warmPoolRef
        +status.sandbox.name
    }
    class Client {
        <<Go Struct>>
        +CreateSandbox()
        +GetSandbox()
    }
    class AgentSandboxWorkspace {
        <<Python Class>>
        +warmpool
        +namespace
        +api_key
    }
    class SandboxEnv {
        <<Python Class>>
        +client: SandboxClient
        +warmpool
        +namespace
    }

    K8sHelper ..> SandboxClaim : "Creates via CustomObjectsApi [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:111-117]"
    AsyncK8sHelper ..> SandboxClaim : "Creates via kubernetes_asyncio [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py:132-138]"
    Client ..> SandboxClaim : "Manages via generated clientset [docs/go_sdk_reference.md:18-22]"
    AgentSandboxWorkspace ..> SandboxClaim : "Claims from SandboxWarmPool [clients/integrations/openhands/README.md:138-141]"
    SandboxEnv ..> SandboxClaim : "Claims from SandboxWarmPool [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:114-117]"
```
**Sources:** [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:111-117](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py:132-138](), [docs/go_sdk_reference.md:18-22](), [clients/integrations/openhands/README.md:138-141](), [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:114-117]()

**Router Request Processing Flow to Code Entities**
```mermaid
classDiagram
    class RegisterFlags {
        <<Go Function>>
        +wires flags
    }
    class Config {
        <<Go Struct>>
        +HTTPAddr
        +ClusterDomain
        +UpstreamMaxRetries
    }
    class Proxy {
        <<Go Struct>>
        +ServeHTTP()
    }

    RegisterFlags --> Config : "populates [sandbox-router/config/flags.go:51-131]"
    Config --> Proxy : "configures options"
```
**Sources:** [sandbox-router/config/flags.go:51-131]()

---

# Page: Python SDK (agentic-sandbox-client)

# Python SDK (agentic-sandbox-client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/python/agentic-sandbox-client/README.md](clients/python/agentic-sandbox-client/README.md)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/__init__.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/__init__.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_connector.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_connector.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox_client.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox_client.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/claim_adoption.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/claim_adoption.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/async_command_executor.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/async_command_executor.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/command_executor.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/command_executor.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/exceptions.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/exceptions.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/files/async_filesystem.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/files/async_filesystem.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/files/filesystem.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/files/filesystem.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics_utils.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics_utils.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_adoption_lifecycle.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_adoption_lifecycle.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_connector.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_connector.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_k8s_helper.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_k8s_helper.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_sandbox.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_sandbox.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_sandboxclient.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_async_sandboxclient.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_command_executor.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_command_executor.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_connector.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_connector.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_filesystem.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_filesystem.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_k8s_helper.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_k8s_helper.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_metrics.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_metrics.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_sandbox.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_sandbox.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_sandboxclient.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_sandboxclient.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_sandboxd.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_sandboxd.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_utils.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/test/unit/test_utils.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/trace_manager.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/trace_manager.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/utils.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/utils.py)
- [docs/python_sdk_reference.md](docs/python_sdk_reference.md)

</details>



The `agentic-sandbox-client` is a high-level Python library designed to manage the lifecycle and interaction of sandboxes within a Kubernetes cluster [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:14-18](). It abstracts the complexities of Kubernetes resource management—such as `SandboxClaim` and `Sandbox` custom resources—and exposes a programmatic interface for shell command execution, file I/O, lifecycle management, metrics collection, and OpenTelemetry tracing [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:14-18](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:30-40]().

---

## Core Architecture and Connection Strategies

The SDK decouples Kubernetes orchestration from the data-plane communication channel used to talk to the sandbox runtime. Connection handling is implemented via the `ConnectionStrategy` abstract base class and its concrete implementations [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:107-134]().

| Mode | Strategy Class | Description |
| :--- | :--- | :--- |
| **Gateway Mode** | `GatewayConnectionStrategy` | Traffic flows from the client through a cloud load balancer (Gateway API) to the `sandbox-router` service [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:151-189]() |
| **Tunnel Mode** | `LocalTunnelConnectionStrategy` | Opens a secure local tunnel using `kubectl port-forward` to the `sandbox-router` service for local development [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:190-300]() |
| **In-Cluster Mode** | `InClusterConnectionStrategy` | Connects directly to the sandbox pod IP or cluster DNS, bypassing the router [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:305-350]() |
| **Direct URL Mode** | `DirectConnectionStrategy` | Connects directly to a provided `api_url` endpoint without discovery [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:135-150]() |
| **Sandboxd Pod Tunnel Mode** | `SandboxdPodTunnelConnectionConfig` | Establishes a direct gRPC connection to the `sandboxd` process service via `kubectl port-forward` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:125-140]() |
| **Sandboxd In-Cluster Mode** | `SandboxdInClusterConnectionConfig` | Connects directly to the `sandboxd` process service via pod IP or cluster DNS [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:142-146]() |

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:107-350](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:125-146]()

### System Entity Mapping

The diagram below maps natural language architectural concepts to concrete code symbols and Kubernetes entities.

**Diagram: SDK Entity Mapping**
```mermaid
graph TD
    subgraph "Python_SDK_Space"
        SandboxClient["SandboxClient"]
        AsyncSandboxClient["AsyncSandboxClient"]
        Sandbox["Sandbox"]
        AsyncSandbox["AsyncSandbox"]
        CommandExecutor["CommandExecutor"]
        Filesystem["Filesystem"]
        SandboxConnector["SandboxConnector"]
        AsyncSandboxConnector["AsyncSandboxConnector"]
        K8sHelper["K8sHelper"]
        AsyncK8sHelper["AsyncK8sHelper"]
        ConnectionStrategy["ConnectionStrategy"]
    end

    subgraph "Kubernetes_Space"
        SandboxClaimCRD["SandboxClaim"]
        SandboxCRD["Sandbox"]
        RouterService["sandbox-router-svc"]
        SandboxPod["Sandbox Pod"]
        SandboxdService["sandboxd Service"]
    end

    SandboxClient -->|"manages"| SandboxClaimCRD
    AsyncSandboxClient -->|"manages"| SandboxClaimCRD
    SandboxClient -->|"resolves"| SandboxCRD
    SandboxClient -->|"instantiates"| Sandbox
    AsyncSandboxClient -->|"instantiates"| AsyncSandbox
    SandboxClient -->|"uses"| K8sHelper
    AsyncSandboxClient -->|"uses"| AsyncK8sHelper
    Sandbox -->|"uses"| CommandExecutor
    Sandbox -->|"uses"| Filesystem
    CommandExecutor -->|"via"| SandboxConnector
    Filesystem -->|"via"| SandboxConnector
    SandboxConnector -->|"delegates_to"| ConnectionStrategy
    ConnectionStrategy --o|"routes_to_router"| RouterService
    ConnectionStrategy --o|"routes_to_sandboxd"| SandboxdService
    RouterService -->|"proxies_to"| SandboxPod
    SandboxdService -->|"connects_to"| SandboxPod
```
Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:48-153](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox_client.py:42-171](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:30-80](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:42-52](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:107-350]()

---

## Key Classes and Implementation

### SandboxClient and AsyncSandboxClient

`SandboxClient` acts as a registry-based lifecycle manager that tracks all active handles to ensure safe cleanup via `atexit` hooks [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:52-102](). `AsyncSandboxClient` provides an asynchronous counterpart using `kubernetes_asyncio` and `httpx` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox_client.py:106-147]().

*   `create_sandbox()`: Provisions a new `SandboxClaim` custom resource with a unique ID and blocks until the underlying sandbox is ready [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:103-167](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox_client.py:153-220](). It performs a single watch on the claim to observe both the assigned sandbox name and the `Ready` condition [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:126-152]().
*   `get_sandbox()`: Retrieves an active handle or re-attaches to a running sandbox by resolving its name from the claim status [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:182-215]().
*   `delete_all()`: Iterates through registered instances and terminates all active sandboxes [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:244-250]().

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:52-250](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox_client.py:106-250]()

### Sandbox and AsyncSandbox

`Sandbox` encapsulates the connection state for an individual running instance and exposes command execution and filesystem interfaces [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:30-80]().

*   `commands`: Property returning a `CommandExecutor` instance [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:146-147]().
*   `files`: Property returning a `Filesystem` instance [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:150-151]().
*   `get_pod_ip()`: Queries the Kubernetes API for the latest sandbox pod IP, ensuring connectivity across pod restarts or suspend/resume cycles [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:109-120]().
*   `terminate()`: Triggers the permanent deletion of the remote Kubernetes resources [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:200-206]().

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox.py:30-210](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_sandbox.py:29-220]()

### K8sHelper and AsyncK8sHelper

`K8sHelper` wraps interactions with the Kubernetes API using `CustomObjectsApi` and `CoreV1Api` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:44-59]().

*   `create_sandbox_claim()`: Constructs and applies a `SandboxClaim` manifest with optional labels, annotations, lifecycle parameters, volume claim templates, and environment variables [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:60-124](). The `CLIENT_REQUEST_TIME_ANNOTATION` is automatically added to track the request time [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:85-87]().
*   `resolve_sandbox_name()`: Watches a `SandboxClaim` until `status.sandbox.name` is populated, supporting warm pool adoption [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:126-138]().
*   `wait_for_claim_ready()`: Watches a `SandboxClaim` until binding completes and the forwarded `Ready` condition is `True` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:140-162]().

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:44-162](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py:48-175]()

### CommandExecutor and Filesystem

*   `CommandExecutor`: Manages remote shell command execution via HTTP POST or gRPC requests through `SandboxConnector`, returning structured execution outcomes [clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/command_executor.py:1-60]().
*   `Filesystem`: Provides file read, write, list, and delete operations inside the sandbox environment via `SandboxConnector` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/files/filesystem.py:1-70]().

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/command_executor.py:1-60](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/files/filesystem.py:1-70]()

---

## Data Models and Exceptions

### Models

The SDK relies on Pydantic models to validate configuration and data structures [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:1-100]().

*   `ExecutionResult`: Represents command output containing `stdout`, `stderr`, and `exit_code` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:30-40]().
*   `FileEntry`: Describes file metadata including `name`, `size`, `type` (`"file"` or `"directory"`), and `mod_time` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:42-55]().
*   Connection configs: `SandboxDirectConnectionConfig`, `SandboxGatewayConnectionConfig`, `SandboxInClusterConnectionConfig`, `SandboxLocalTunnelConnectionConfig`, `SandboxdPodTunnelConnectionConfig`, and `SandboxdInClusterConnectionConfig` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:90-146]().

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:1-146](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/exceptions.py:1-77]()

### Exceptions

Custom exceptions defined in `exceptions.py` handle operational failures:

*   `SandboxNotFoundError`, `SandboxClaimFailedError`, `SandboxTemplateNotFoundError`, `SandboxWarmPoolNotFoundError` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/exceptions.py:1-50]()
*   `SandboxPortForwardError`, `SandboxRequestError`, `SandboxMetadataError` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/exceptions.py:51-77]()

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/models.py:1-146](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/exceptions.py:1-77]()

---

## Observability: Metrics and Tracing

### Tracing

The SDK integrates with OpenTelemetry via `trace_manager.py` [clients/python/agentic-sandbox-client/k8s_agent_sandbox/trace_manager.py:1-60](). `initialize_tracer()` sets up the global tracer provider and exporter, while `trace_span` decorates methods to create child spans [clients/python/agentic-sandbox-client/k8s_agent_sandbox/trace_manager.py:114-192]().

**Diagram: Execution & Tracing Flow**
```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Client as "SandboxClient"
    participant Helper as "K8sHelper"
    participant Connector as "SandboxConnector"
    participant CmdExec as "CommandExecutor"

    App->>Client: "create_sandbox()"
    Client->>Helper: "create_sandbox_claim()"
    Helper-->>Client: "Claim Created"
    Client->>Helper: "wait_for_claim_ready()"
    Helper-->>Client: "Sandbox Ready"
    Client-->>App: "Sandbox Instance"
    App->>CmdExec: "commands.run(command)"
    CmdExec->>Connector: "Send Execution Request"
    Connector-->>CmdExec: "ExecutionResult"
    CmdExec-->>App: "Return stdout/stderr"
```
Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/trace_manager.py:114-192](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:103-167](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/commands/command_executor.py:1-60]()

### Metrics

Prometheus metrics (using `prometheus-client`) track operational telemetry such as discovery latency (`sandbox_client_discovery_latency_ms`) across connection strategies [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:31](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics.py:1-40]().

Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/connector.py:31](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics.py:1-40]()

---

## Usage Example

```python
from k8s_agent_sandbox import SandboxClient
from k8s_agent_sandbox.models import SandboxLocalTunnelConnectionConfig

# Initialize client using local kubectl port-forwarding tunnel
client = SandboxClient(connection_config=SandboxLocalTunnelConnectionConfig())

# Create a sandbox from a warm pool
sandbox = client.create_sandbox(warmpool="python-sandbox-pool")

try:
    # Execute a shell command
    result = sandbox.commands.run("echo 'Hello World'")
    print(result.stdout)
    
    # Perform filesystem operations
    sandbox.files.write("test.txt", "content")
    content = sandbox.files.read("test.txt").decode('utf-8')
finally:
    # Terminate remote infrastructure and release local handles
    sandbox.terminate()
```
Sources: [clients/python/agentic-sandbox-client/k8s_agent_sandbox/sandbox_client.py:103-138](), [clients/python/agentic-sandbox-client/README.md:140-153]()

---

# Page: Sandbox Router (Go)

# Sandbox Router (Go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/go/sandbox/commands_test.go](clients/go/sandbox/commands_test.go)
- [clients/python/agentic-sandbox-client/sandbox-router/Dockerfile](clients/python/agentic-sandbox-client/sandbox-router/Dockerfile)
- [clients/python/agentic-sandbox-client/sandbox-router/README.md](clients/python/agentic-sandbox-client/sandbox-router/README.md)
- [clients/python/agentic-sandbox-client/sandbox-router/requirements.in](clients/python/agentic-sandbox-client/sandbox-router/requirements.in)
- [clients/python/agentic-sandbox-client/sandbox-router/requirements.txt](clients/python/agentic-sandbox-client/sandbox-router/requirements.txt)
- [clients/python/agentic-sandbox-client/sandbox-router/sandbox_router.py](clients/python/agentic-sandbox-client/sandbox-router/sandbox_router.py)
- [clients/python/agentic-sandbox-client/sandbox-router/sandbox_router.yaml](clients/python/agentic-sandbox-client/sandbox-router/sandbox_router.yaml)
- [clients/python/agentic-sandbox-client/sandbox-router/test_sandbox_router.py](clients/python/agentic-sandbox-client/sandbox-router/test_sandbox_router.py)
- [examples/analytics-tool/analytics-tool/requirements.txt](examples/analytics-tool/analytics-tool/requirements.txt)
- [examples/gemini-cu-sandbox/requirements.txt](examples/gemini-cu-sandbox/requirements.txt)
- [olm/config/sandbox-router/rbac-tokenreview.yaml](olm/config/sandbox-router/rbac-tokenreview.yaml)
- [sandbox-router/README.md](sandbox-router/README.md)
- [sandbox-router/authz/scopedtoken.go](sandbox-router/authz/scopedtoken.go)
- [sandbox-router/authz/scopedtoken_test.go](sandbox-router/authz/scopedtoken_test.go)
- [sandbox-router/authz/tokenreview.go](sandbox-router/authz/tokenreview.go)
- [sandbox-router/authz/tokenreview_test.go](sandbox-router/authz/tokenreview_test.go)
- [sandbox-router/cache/authz_conformance_test.go](sandbox-router/cache/authz_conformance_test.go)
- [sandbox-router/cache/cache.go](sandbox-router/cache/cache.go)
- [sandbox-router/cache/cache_test.go](sandbox-router/cache/cache_test.go)
- [sandbox-router/cmd/main.go](sandbox-router/cmd/main.go)
- [sandbox-router/config/config.go](sandbox-router/config/config.go)
- [sandbox-router/config/config_test.go](sandbox-router/config/config_test.go)
- [sandbox-router/config/flags.go](sandbox-router/config/flags.go)
- [sandbox-router/deploy/examples/gateway-gke.yaml](sandbox-router/deploy/examples/gateway-gke.yaml)
- [sandbox-router/deploy/networkpolicy.yaml](sandbox-router/deploy/networkpolicy.yaml)
- [sandbox-router/deploy/pdb.yaml](sandbox-router/deploy/pdb.yaml)
- [sandbox-router/deploy/rbac-tokenreview.yaml](sandbox-router/deploy/rbac-tokenreview.yaml)
- [sandbox-router/deploy/rbac.yaml](sandbox-router/deploy/rbac.yaml)
- [sandbox-router/deploy/service.yaml](sandbox-router/deploy/service.yaml)
- [sandbox-router/deploy/serviceaccount.yaml](sandbox-router/deploy/serviceaccount.yaml)
- [sandbox-router/dev/smoke-test/run.sh](sandbox-router/dev/smoke-test/run.sh)
- [sandbox-router/observability/access_log.go](sandbox-router/observability/access_log.go)
- [sandbox-router/observability/context.go](sandbox-router/observability/context.go)
- [sandbox-router/observability/metrics.go](sandbox-router/observability/metrics.go)
- [sandbox-router/observability/metrics_test.go](sandbox-router/observability/metrics_test.go)
- [sandbox-router/observability/tracing.go](sandbox-router/observability/tracing.go)
- [sandbox-router/proxy/authz_test.go](sandbox-router/proxy/authz_test.go)
- [sandbox-router/proxy/headers.go](sandbox-router/proxy/headers.go)
- [sandbox-router/proxy/helpers_test.go](sandbox-router/proxy/helpers_test.go)
- [sandbox-router/proxy/proxy.go](sandbox-router/proxy/proxy.go)
- [sandbox-router/proxy/proxy_integration_test.go](sandbox-router/proxy/proxy_integration_test.go)
- [sandbox-router/proxy/resolve.go](sandbox-router/proxy/resolve.go)
- [sandbox-router/proxy/resolve_bench_test.go](sandbox-router/proxy/resolve_bench_test.go)
- [sandbox-router/proxy/resolve_test.go](sandbox-router/proxy/resolve_test.go)
- [sandbox-router/proxy/retry.go](sandbox-router/proxy/retry.go)
- [sandbox-router/proxy/retry_test.go](sandbox-router/proxy/retry_test.go)

</details>



The Sandbox Router is a high-performance, asynchronous Go reverse proxy designed to provide a central entry point for thousands of ephemeral agent sandboxes in a Kubernetes cluster [sandbox-router/README.md:1-6](). It enables a "single static IP" architecture, allowing external clients to communicate with specific sandboxes via HTTP headers rather than requiring unique network routes or public IP addresses for every individual sandbox instance [sandbox-router/README.md:1-6]().

The Go implementation serves as the primary, production-grade router, replacing the legacy Python reference implementation located at `clients/python/agentic-sandbox-client/sandbox-router/` [sandbox-router/README.md:1-6]().

Sources: [sandbox-router/README.md:1-6]()

## Architecture & Request Flow

The router decouples external endpoints from the ephemeral sandbox lifecycle. Instead of a Gateway routing traffic directly to each sandbox Pod, it directs all traffic to a highly-available `sandbox-router` deployment [sandbox-router/README.md:9-21]().

The request flow proceeds as follows:
1. **Client Request**: An external client sends a request to the Gateway's static IP with routing headers (e.g., `X-Sandbox-ID`) [sandbox-router/README.md:17-21]().
2. **Gateway Routing**: A static `HTTPRoute` or Gateway configuration directs traffic to `sandbox-router-svc` [sandbox-router/deploy/service.yaml:1-20]().
3. **Target Resolution**: The router resolves the backend via priority checks (`X-Sandbox-Pod-IP` → Cache → DNS) [sandbox-router/README.md:37-43]().
4. **Proxying & Streaming**: The router proxies the request via `retryTransport` or handles protocol upgrades (WebSockets) back to the client [sandbox-router/README.md:88-91]().

Title: "Sandbox Router Request Lifecycle (Go)"
```mermaid
graph TD
    subgraph "External_Client"
        ["Client"] -- "HTTP + X-Sandbox-ID" --> ["Gateway_Static_IP"]
    end

    subgraph "Kubernetes_Ingress"
        ["Gateway_Static_IP"] -- "HTTPRoute" --> ["sandbox_router_svc"]
    end

    subgraph "Sandbox_Router_Process"
        ["sandbox_router_svc"] -- "ServeHTTP" --> ["ProxyHandler"]
        ["ProxyHandler"] -- "resolveTarget" --> ["Resolver"]
        
        subgraph "Resolution_Priority"
            ["Resolver"] -- "1" --> ["X_Sandbox_Pod_IP"]
            ["Resolver"] -- "2" --> ["PodIPCache"]
            ["Resolver"] -- "3" --> ["DNS_FQDN"]
        end
        
        ["ProxyHandler"] -- "isUpgradeRequest" --> ["WSUpgrade"]
        ["ProxyHandler"] -- "Standard_HTTP" --> ["retryTransport"]
    end

    subgraph "Target_Sandbox_Pod"
        ["retryTransport"] -- "Dial/Proxy" --> ["Sandbox_Backend"]
        ["WSUpgrade"] -- "Hijack/Tunnel" --> ["Sandbox_Backend"]
    end

    ["ProxyHandler"] ["proxy.Handler.ServeHTTP"]
    ["Resolver"] ["proxy.Handler.resolveTarget"]
    ["DNS_FQDN"] ["id.ns.svc.cluster.local"]
    ["PodIPCache"] ["cache.Cache"]
    ["retryTransport"] ["proxy.retryTransport"]
    ["WSUpgrade"] ["httputil.ReverseProxy.Upgrade"]
```
Sources: [sandbox-router/README.md:9-48](), [sandbox-router/proxy/proxy.go:114-117](), [sandbox-router/cache/cache.go:96-111](), [sandbox-router/deploy/service.yaml:1-20]()

## Request Contract and Validation

The router expects and processes specific headers to determine routing behavior [sandbox-router/README.md:29-35](). All inputs are strictly validated prior to upstream URL construction [sandbox-router/README.md:52]():

| Header | Required | Default | Notes |
|---|---|---|---|
| `X-Sandbox-ID` | yes | — | Sandbox name. Must be a valid DNS-1123 label (`^[a-z0-9]([-a-z0-9]*[a-z0-9])?$`, max 63 chars) [sandbox-router/README.md:31, 56](). |
| `X-Sandbox-UID` | no | — | Sandbox CR UID. With `--cache-enabled=true` it names the requested incarnation, but the current owner of an indexed namespace/name wins over it, so a stale UID cannot reach a replacement. On its own it only selects a warm-pool member that no SandboxClaim has adopted yet. Scoped-token v2 does not need it [sandbox-router/README.md:32](). |
| `X-Sandbox-Namespace` | no | `default` | Must be ASCII letters / digits / hyphens, with at least one alphanumeric [sandbox-router/README.md:33, 57](). |
| `X-Sandbox-Port` | no | `8888` | Numeric, in `[1, 65535]` [sandbox-router/README.md:34, 58](). |
| `X-Sandbox-Pod-IP` | no | — | When set, bypasses both cache and DNS and dials this IP directly. Must be a valid IP literal AND not loopback / link-local / multicast / unspecified. The class check is the SSRF defense [sandbox-router/README.md:35, 59](). |

The router strips inbound `Host` and `Authorization` headers before forwarding [sandbox-router/README.md:48](). `Host` is stripped so `net/http` picks the upstream URL's host; `Authorization` is stripped because the router consumes it (e.g. `--authz-mode=tokenreview` validates a Bearer token via the K8s TokenReview API) and forwarding the credential to the sandbox would let any sandbox impersonate the caller against the K8s API [sandbox-router/README.md:48]().

Sources: [sandbox-router/README.md:27-61]()

## Resolution Priority & Pod-IP Cache

When resolving an upstream destination, the router evaluates priority tiers in order [sandbox-router/README.md:37-43]():
1. **`X-Sandbox-Pod-IP` Override**: Explicit caller override, used by SDKs that already know the Pod IP [sandbox-router/README.md:39]().
2. **One canonical cache lookup**: Over `X-Sandbox-Namespace`/`X-Sandbox-ID` and `X-Sandbox-UID`. This is the secure fast path, only attempted when `--cache-enabled=true`. When the namespace/name is indexed, its current owner wins, including over a stale `X-Sandbox-UID`. Warm-pool Pods that no `SandboxClaim` has adopted yet are excluded from the name index [sandbox-router/README.md:40-41]().
3. **DNS FQDN Fallback**: Compatibility fallback used without an informer cache or after a cache miss; matches the Python router's behavior. Scoped-token v2 rejects a request that reaches this step, because DNS yields no canonical Sandbox UID [sandbox-router/README.md:42-43]().

The `cache.Cache` structure maintains an in-memory map from Sandbox UID to Pod IP, populated by a Kubernetes Pod informer [sandbox-router/cache/cache.go:15-18](). The informer is filtered to only watch Pods carrying the `agents.x-k8s.io/sandbox-name-hash` label and with a `status.podIP` set [sandbox-router/cache/cache.go:137-148](). Stale cache entries are evicted on dial failures [sandbox-router/proxy/retry.go:140-143]().

Title: "Cache Lookup and Resolution Mapping"
```mermaid
graph TD
    subgraph "Incoming_Request"
        ["IncomingRequest"] -- "Reads" --> ["HeaderInspection"]
    end

    subgraph "Resolution_Engine"
        ["HeaderInspection"] -- "1. Check" --> ["X_Sandbox_Pod_IP"]
        ["HeaderInspection"] -- "2. Check" --> ["X_Sandbox_UID"]
        ["HeaderInspection"] -- "3. Check" --> ["X_Sandbox_Namespace_ID"]
        
        ["X_Sandbox_UID"] -- "Lookup" --> ["cache.Cache.GetByUID"]
        ["X_Sandbox_Namespace_ID"] -- "Lookup" --> ["cache.Cache.GetByName"]
        
        ["cache.Cache.GetByUID"] -- "Hit" --> ["PodIP"]
        ["cache.Cache.GetByName"] -- "Hit" --> ["PodIP"]
        ["cache.Cache.GetByUID"] -- "Miss" --> ["DNSFallback"]
        ["cache.Cache.GetByName"] -- "Miss" --> ["DNSFallback"]
    end

    ["HeaderInspection"] ["proxy.Handler.resolveTarget"]
    ["X_Sandbox_Pod_IP"] ["proxy.resolveTarget.Override"]
    ["X_Sandbox_UID"] ["cache.Cache"]
    ["X_Sandbox_Namespace_ID"] ["cache.Cache.byName"]
    ["PodIP"] ["net.IP"]
    ["DNSFallback"] ["proxy.resolveTarget.DNS"]
```

Sources: [sandbox-router/README.md:37-47](), [sandbox-router/cache/cache.go:15-111](), [sandbox-router/cache/cache.go:137-148](), [sandbox-router/proxy/retry.go:140-143]()

## Retry Logic & Dial Safety

The router implements a specialized `retryTransport` to handle transient upstream dial failures (e.g., when a freshly created sandbox listener is not yet ready) [sandbox-router/proxy/proxy.go:80-97]().
* **Dial-Class Filtering**: Only dial-class failures (DNS, connection refused) are retried. Errors that surface after the request body may have been sent (response timeouts, mid-stream EOF) are returned as-is [sandbox-router/config/config.go:123-127]().
* **Backoff Configuration**: Configured via `--upstream-max-retries`, `--upstream-retry-initial-delay`, and `--upstream-retry-max-delay` [sandbox-router/config/flags.go:110-117](). The retry budget never exceeds `--proxy-timeout` [sandbox-router/README.md:86]().

Sources: [sandbox-router/proxy/proxy.go:80-97](), [sandbox-router/config/config.go:123-127](), [sandbox-router/config/flags.go:110-117](), [sandbox-router/README.md:86]()

## Authorization Modes

The Go router supports enterprise-grade per-request authorization strategies via `--authz-mode` [sandbox-router/config/config.go:68-85]():
1. **`allow-all`**: Default mode for Python compatibility; permits every request [sandbox-router/config/config.go:72-73]().
2. **`tokenreview`**: Authenticates each request via the Kubernetes `TokenReview` API, validating `Authorization: Bearer` tokens [sandbox-router/config/config.go:74-77](). Requires `system:auth-delegator` permissions [olm/config/sandbox-router/rbac-tokenreview.yaml:1-29]().
3. **`scoped-token`**: Authorizes requests against signed, per-sandbox HMAC tokens bound to a specific `(namespace, name)` pair, allowing callers to access sandboxes without holding cluster credentials. V1 binds namespace plus name. V2 binds the canonical authorization target, including Sandbox UID, port, method, and upstream path [sandbox-router/config/config.go:78-84]().

Sources: [sandbox-router/config/config.go:68-85](), [sandbox-router/authz/tokenreview.go:1-30](), [sandbox-router/authz/scopedtoken.go:1-30](), [olm/config/sandbox-router/rbac-tokenreview.yaml:1-29]()

## TLS, mTLS, and Hot-Reload

Security features are configured via server flags [sandbox-router/config/flags.go:60-75]().
* **Server TLS**: Terminates TLS for incoming client connections via `--https-bind-address`, `--tls-cert-file`, and `--tls-key-file` [sandbox-router/config/flags.go:60-71]().
* **mTLS**: Client certificate verification policies (`off`, `optional`, `required`) are governed by `--mtls-mode` and `--tls-client-ca-file` [sandbox-router/config/flags.go:72-78]().
* **Hot-Reload**: The `tlsutil.NewCertReloader` watcher reloads server certificates and CA bundles dynamically without restarting the router process. This is achieved by watching the certificate and key files for changes and updating the TLS configuration of the running server.

Sources: [sandbox-router/config/flags.go:60-78]()

## WebSocket and Protocol Upgrades / Path Routing

The router supports transparent WebSocket and protocol upgrades via `httputil.ReverseProxy` [sandbox-router/README.md:88-91](). Upgraded connections bypass standard request timeouts [sandbox-router/README.md:94]().
Additionally, `--path-routing-prefix` enables URL-path based routing (`<prefix>/<namespace>/<id>/<port>/<rest...>`), enabling browser-based clients (such as web IDE terminals or HMR sockets) to connect via standard browser APIs where custom headers cannot be set [sandbox-router/config/flags.go:107-121](). This claims the whole URL namespace under the prefix, meaning requests matching the prefix are handled by path routing even if malformed, and are not retried against headers [sandbox-router/config/flags.go:107-121]().

Sources: [sandbox-router/README.md:88-94](), [sandbox-router/config/flags.go:107-121]()

## Configuration Flags and Environment Variables

The router is configured through flags and environment variables [sandbox-router/config/flags.go:46-51](). Environment variables are applied as defaults before flag parsing, allowing explicit flags to override them [sandbox-router/config/flags.go:54-59]().

| Flag / Environment Variable | Default | Description |
| :--- | :--- | :--- |
| `--http-bind-address` | `:8080` | Address for plain-HTTP proxy listener (set empty to disable) [sandbox-router/config/flags.go:58-59](). |
| `--https-bind-address` | `""` | Address for the TLS proxy listener (empty disables TLS) [sandbox-router/config/flags.go:60-61](). |
| `--metrics-bind-address` | `:8081` | Address for the Prometheus `/metrics` endpoint [sandbox-router/config/flags.go:62-63](). |
| `--health-probe-bind-address` | `:8082` | Address for the `/healthz` and `/readyz` endpoints [sandbox-router/config/flags.go:64-65](). |
| `--tls-cert-file` | `""` | Path to the PEM-encoded server certificate [sandbox-router/config/flags.go:68-69](). |
| `--tls-key-file` | `""` | Path to the PEM-encoded server private key [sandbox-router/config/flags.go:70-71](). |
| `--tls-client-ca-file` | `""` | Path to the PEM-encoded CA bundle for client certificate verification [sandbox-router/config/flags.go:72-75](). |
| `--mtls-mode` | `off` | Client-cert verification policy: `off`, `optional`, or `required` [sandbox-router/config/flags.go:76-78](). |
| `--tls-min-version` | `VersionTLS12` | Minimum TLS version for HTTPS listener (honors `TLS_MIN_VERSION`) [sandbox-router/config/flags.go:79-84](). |
| `--tls-cipher-suites` | `Go defaults` | Comma-separated cipher suites for HTTPS listener (honors `TLS_CIPHER_SUITES`) [sandbox-router/config/flags.go:85-89](). |
| `--cluster-domain` | `cluster.local` | Kubernetes cluster DNS suffix (honors `CLUSTER_DOMAIN`) [sandbox-router/config/flags.go:90-92](). |
| `--proxy-timeout` | `180s` | Total time budget for proxying a single request (honors `PROXY_TIMEOUT_SECONDS`) [sandbox-router/config/flags.go:93-95](). |
| `--response-header-timeout` | `30s` | Maximum time to wait for upstream response headers [sandbox-router/config/flags.go:96-97](). |
| `--shutdown-timeout` | `30s` | Time budget for draining in-flight requests on SIGTERM [sandbox-router/config/flags.go:98-99](). |
| `--max-request-body-bytes` | `0` | Optional cap on inbound request body size in bytes (0 means unlimited) [sandbox-router/config/flags.go:100-101](). |
| `--allow-loopback-pod-ip` | `false` | Allow `X-Sandbox-Pod-IP` to carry a loopback address [sandbox-router/config/flags.go:102-106](). |
| `--path-routing-prefix` | `""` | Optional URL path prefix that additionally lets a caller address a sandbox via `<prefix>/<namespace>/<id>/<port>/<rest...>` [sandbox-router/config/flags.go:107-121](). |
| `--upstream-max-retries` | `3` | Number of additional dial attempts before returning 502 [sandbox-router/config/flags.go:122-126](). |
| `--upstream-retry-initial-delay` | `200ms` | Wait before the first retry [sandbox-router/config/flags.go:127-128](). |
| `--upstream-retry-max-delay` | `800ms` | Upper bound on the per-iteration retry backoff [sandbox-router/config/flags.go:129-130](). |
| `--authz-mode` | `allow-all` | Authorization strategy (`allow-all`, `tokenreview`, `scoped-token`) [sandbox-router/config/flags.go:131-133](). |
| `--enable-tracing` | `false` | Enable OpenTelemetry tracing via OTLP (auto-enabled by `OTEL_EXPORTER_OTLP_ENDPOINT`) [sandbox-router/config/flags.go:134-137](). |
| `--enable-metrics` | `false` | Enable OpenTelemetry metrics via OTLP (auto-enabled by `OTEL_EXPORTER_OTLP_ENDPOINT`) [sandbox-router/config/flags.go:138-141](). |
| `--enable-cache` | `false` | Enable the Pod-IP cache for faster sandbox resolution [sandbox-router/config/flags.go:142-143](). |
| `--kubeconfig` | `""` | Path to a kubeconfig file (honors `KUBECONFIG`) [sandbox-router/config/flags.go:144-146](). |
| `--kube-api-qps` | `50` | QPS limit for Kubernetes API client [sandbox-router/config/flags.go:147-148](). |
| `--kube-api-burst` | `100` | Burst limit for Kubernetes API client [sandbox-router/config/flags.go:149-150](). |

Sources: [sandbox-router/config/flags.go:46-150](), [sandbox-router/config/flags.go:54-59]()

## Observability: Metrics, Tracing, and Access Logging

* **Prometheus Metrics**: Exported via `--metrics-bind-address`, tracking request rates, latencies, authorization decisions, and cache state [sandbox-router/config/flags.go:62-63]().
* **OpenTelemetry Tracing**: Distributed tracing via OTLP, auto-enabled when `OTEL_EXPORTER_OTLP_ENDPOINT` or `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` is present [sandbox-router/config/flags.go:134-137]().
* **Access Logging**: Structured request logs capturing upstream resolution targets, durations, status codes, and sandbox IDs [sandbox-router/observability/access_log.go:1-30]().

Sources: [sandbox-router/config/flags.go:62-63](), [sandbox-router/config/flags.go:134-137](), [sandbox-router/observability/access_log.go:1-30]()

## Deployment Manifests, Smoke Tests, and Scaling Guidance

* **Deployment**: Deployed as a standard Kubernetes `Deployment`, accompanied by `Service`, `ServiceAccount`, and RBAC manifests under `sandbox-router/deploy/` [sandbox-router/deploy/service.yaml:1-20](), [sandbox-router/deploy/serviceaccount.yaml:1-8](), [sandbox-router/deploy/rbac.yaml:1-29]().
* **Smoke Tests**: Validated locally and in CI using automated scripts under `sandbox-router/dev/smoke-test/run.sh` [sandbox-router/dev/smoke-test/run.sh:1-20]().
* **Scaling Guidance**: Stateless design allows horizontal pod autoscaling. It is recommended to run at least 2 replicas distributed across topology spread constraints.

Sources: [sandbox-router/deploy/service.yaml:1-20](), [sandbox-router/deploy/serviceaccount.yaml:1-8](), [sandbox-router/deploy/rbac.yaml:1-29](), [sandbox-router/dev/smoke-test/run.sh:1-20]()

## Legacy Python Reference Implementation

The legacy Python reference router (`clients/python/agentic-sandbox-client/sandbox-router/`) implemented with FastAPI and Uvicorn [clients/python/agentic-sandbox-client/sandbox-router/README.md:1-30]() served as the initial prototype. The Go router is a drop-in replacement preserving the exact HTTP header contract while adding enterprise-grade resilience, mTLS hot-reload, Prometheus metrics, and distributed tracing [sandbox-router/README.md:1-6](). The Python router's configuration is primarily via environment variables like `MAX_KEEPALIVE_CONNECTIONS`, `PROXY_TIMEOUT_SECONDS`, and `WEBSOCKET_IDLE_TIMEOUT_SECONDS` [clients/python/agentic-sandbox-client/sandbox-router/README.md:49-60]().

Sources: [sandbox-router/README.md:1-6](), [clients/python/agentic-sandbox-client/sandbox-router/README.md:1-30](), [clients/python/agentic-sandbox-client/sandbox-router/README.md:49-60]()

---

# Page: GKE Extensions: PodSnapshot Client

# GKE Extensions: PodSnapshot Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/constants.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/constants.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/README.md](clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/README.md)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/test/unit/test_sandbox_with_snapshot_support.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/test/unit/test_sandbox_with_snapshot_support.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py)
- [clients/python/agentic-sandbox-client/python-counter-pool.yaml](clients/python/agentic-sandbox-client/python-counter-pool.yaml)
- [clients/python/agentic-sandbox-client/python-counter-template.yaml](clients/python/agentic-sandbox-client/python-counter-template.yaml)
- [clients/python/agentic-sandbox-client/test_podsnapshot_extension.py](clients/python/agentic-sandbox-client/test_podsnapshot_extension.py)
- [site/content/docs/sandbox/snapshots/_index.md](site/content/docs/sandbox/snapshots/_index.md)
- [site/content/docs/sandbox/snapshots/source/Dockerfile](site/content/docs/sandbox/snapshots/source/Dockerfile)
- [site/content/docs/sandbox/snapshots/source/server.py](site/content/docs/sandbox/snapshots/source/server.py)
- [site/content/docs/sandbox/snapshots/source/template.yaml](site/content/docs/sandbox/snapshots/source/template.yaml)

</details>





## Purpose and Scope
This page details the implementation and usage of the `PodSnapshotSandboxClient` extension in the `agent-sandbox` codebase. It covers programmatic sandbox state capture (snapshots), suspension/resumption workflows, restoration verification using GKE Pod Snapshot primitives, computer-use client wrappers, and the golden warmpool orchestration flow.

Sources:
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/README.md:1-21]()`
- `[site/content/docs/sandbox/snapshots/_index.md:8-13]()`

---

## Overview and Initialization

The `PodSnapshotSandboxClient` extends the base `SandboxClient` to interact directly with the GKE Pod Snapshot Controller `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/podsnapshot_client.py:23-25]()`. Upon initialization, it validates that the required GKE Pod Snapshot Custom Resource Definitions (CRDs) are installed on the cluster `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/README.md:9-11]()`.

### Connection and Readiness Flow

The client ensures the environment is snapshot-capable before proceeding by querying `custom_objects_api.get_api_resources` for the `podsnapshot.gke.io` API group `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/podsnapshot_client.py:46-63]()`.

| Component | Code Entity / Responsibility |
| :--- | :--- |
| `PodSnapshotSandboxClient` | Validates CRDs and provisions `SandboxWithSnapshotSupport` instances `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/README.md:9-11]()`. |
| `SandboxWithSnapshotSupport` | Wraps `Sandbox` to add `suspend()`, `resume()`, and `restore()` lifecycle hooks `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:84-96]()`. |
| `SnapshotEngine` | Manages `PodSnapshotManualTrigger` creation and watch loops `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:99-114]()`. |

Sources:
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/podsnapshot_client.py:23-63]()`
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:84-96]()`
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:99-114]()`

---

## Triggering Snapshots

Snapshots are triggered by creating a `PodSnapshotManualTrigger` custom resource. This logic is encapsulated within `SnapshotEngine.create()`, exposed via the `.snapshots` property on the sandbox instance `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:115-184]()`.

### Snapshot Process Flow
1. **Trigger Creation**: The engine generates a unique `trigger_name` and submits a `PodSnapshotManualTrigger` manifest via `custom_objects_api.create_namespaced_custom_object` targeting the `targetPod` `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:121-150]()`.
2. **Watch Stream**: The engine invokes `wait_for_snapshot_to_be_completed()`, initializing a `watch.Watch()` on the trigger resource `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:175-181]()`, `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py:88-117]()`.
3. **Completion Verification**: `_get_snapshot_info()` parses the trigger's status conditions, looking for `type: "Triggered"`, `status: "True"`, and `reason: "Complete"` `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py:54-72]()`.

Title: "PodSnapshot Trigger Execution Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["User requests snapshot of running sandbox"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B["SnapshotEngine.create()"]
        C["wait_for_snapshot_to_be_completed()"]
        D["_get_snapshot_info()"]
    end

    subgraph KubernetesAPI["Kubernetes API Space"]
        E["PodSnapshotManualTrigger CRD"]
        F["GKE PodSnapshot Controller"]
        G["PodSnapshot CRD"]
    end

    A --> B
    B -->|"custom_objects_api.create_namespaced_custom_object()"| E
    E --> F
    F --> G
    B --> C
    C -->|"watch.Watch().stream()"| E
    C --> D
```
Sources:
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:115-181]()`
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py:54-117]()`

---

## Suspend, Resume, and Restoration Verification

`SandboxWithSnapshotSupport` coordinates Sandbox CR updates with snapshot operations `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:84-96]()`.

- **Suspend**: Updates the Sandbox CR `spec.operatingMode` to `Suspended` `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:171-179]()`. If `snapshot_before_suspend` is True, it invokes a snapshot before scaling down the pod `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:193-195]()`.
- **Resume**: Sets the Sandbox CR `spec.operatingMode` to `Running` `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:171-179]()`, triggering the GKE runtime to restore the pod from the latest snapshot in the group `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/README.md:18-18]()`.
- **Restoration Verification**: `_is_restored_from_snapshot()` calls `check_pod_restored_from_snapshot()` to inspect `V1Pod.status.conditions` for `type: "PodRestored"` with status `"True"` and matching `snapshot_uid` `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:102-130]()`, `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py:152-178]()`.

Title: "Restore Verification Flow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Verify sandbox booted from snapshot"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B["SandboxWithSnapshotSupport._is_restored_from_snapshot()"]
        C["check_pod_restored_from_snapshot()"]
        D["core_v1_api.read_namespaced_pod()"]
    end

    subgraph K8sPodStatus["Kubernetes Pod Status"]
        E["V1Pod.status.conditions"]
        F["condition.type == 'PodRestored'"]
        G["condition.message.contains(snapshot_uid)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources:
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:102-179]()`
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/utils.py:152-178]()`

---

## PodSnapshot Golden Warmpool Example Flow

The `examples/podsnapshot-golden-warmpool` directory demonstrates an advanced orchestration pattern combining warm pools, shared template grouping policies, and pod snapshots on GKE:

1.  **Storage Config (`00-storageconfig.yaml`)**: Configures the `PodSnapshotStorageConfig` referencing the GCS bucket destination `[site/content/docs/sandbox/snapshots/_index.md:94]()`.
2.  **Snapshot Policy (`05-podsnapshotpolicy.yaml`)**: Groups snapshots by shared template labels rather than per-sandbox hashes (`agents.x-k8s.io/sandbox-name-hash`), allowing all pods produced by the template to share the snapshot group `[site/content/docs/sandbox/snapshots/_index.md:94]()`. An example `PodSnapshotPolicy` is provided in the documentation `[site/content/docs/sandbox/snapshots/_index.md:94]()`.
3.  **Sandbox Template & Warm Pool (`10-sandboxtemplate.yaml`, `20-sandboxwarmpool.yaml`)**: Provisions a pool of pre-warmed gVisor sandbox pods `[clients/python/agentic-sandbox-client/python-counter-pool.yaml:1-9]()`, `[site/content/docs/sandbox/snapshots/_index.md:94]()`. An example `SandboxTemplate` is `python-counter-template` `[clients/python/agentic-sandbox-client/python-counter-template.yaml:1-31]()`.
4.  **Primer Claim (`25-primer-claim.yaml`)**: Claims an initial sandbox instance to prime filesystem and memory state (e.g., pre-loading models or dependencies) `[site/content/docs/sandbox/snapshots/_index.md:94]()`.
5.  **Snapshot Trigger (`30-snapshot-trigger.yaml`)**: Captures the golden state of the primer pod `[site/content/docs/sandbox/snapshots/_index.md:94]()`.
6.  **Worker Claims (`40-worker-claims.yaml`, `50-refresh-claim.yaml`)**: Subsequent pool members automatically boot restored from the golden snapshot, eliminating cold-start initialization latency `[site/content/docs/sandbox/snapshots/_index.md:94]()`.

Sources:
- `[clients/python/agentic-sandbox-client/python-counter-pool.yaml:1-9]()`
- `[site/content/docs/sandbox/snapshots/_index.md:94]()`
- `[site/content/docs/sandbox/snapshots/_index.md:94]()`
- `[clients/python/agentic-sandbox-client/python-counter-template.yaml:1-31]()`

---

## Data Models and Observability

Structured responses are validated via Pydantic models.

| Class | Attributes | Purpose |
| :--- | :--- | :--- |
| `SnapshotResponse` | `success`, `trigger_name`, `snapshot_uid`, `snapshot_timestamp`, `error_reason`, `error_code` | Result of a manual snapshot trigger `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:46-54]()`. |
| `SuspendResponse` | `success`, `snapshot_response`, `error_reason`, `error_code` | Result of suspending a sandbox `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:55-61]()`. |
| `ResumeResponse` | `success`, `restored_from_snapshot`, `snapshot_uid`, `error_reason`, `error_code` | Result of resuming a sandbox `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:64-71]()`. |
| `RestorationResponse` | `success`, `restored_from_snapshot`, `snapshot_uid`, `error_reason`, `error_code` | Result of an explicit restore operation `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:74-81]()`. |

The snapshot extension integrates with Prometheus histograms to track operation latencies for `suspend`, `resume`, and `restore` actions `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:192]()`, `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics.py:26-45]()`.

Sources:
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/snapshot_engine.py:46-54]()`
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/gke_extensions/snapshots/sandbox_with_snapshot_support.py:55-81]()`
- `[clients/python/agentic-sandbox-client/k8s_agent_sandbox/metrics.py:26-45]()`

---

# Page: Go SDK and Generated Clientsets

# Go SDK and Generated Clientsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/go/README.md](clients/go/README.md)
- [clients/go/sandbox/client.go](clients/go/sandbox/client.go)
- [clients/go/sandbox/client_test.go](clients/go/sandbox/client_test.go)
- [clients/go/sandbox/commands.go](clients/go/sandbox/commands.go)
- [clients/go/sandbox/connector.go](clients/go/sandbox/connector.go)
- [clients/go/sandbox/connector_test.go](clients/go/sandbox/connector_test.go)
- [clients/go/sandbox/files.go](clients/go/sandbox/files.go)
- [clients/go/sandbox/files_test.go](clients/go/sandbox/files_test.go)
- [clients/go/sandbox/integration_test.go](clients/go/sandbox/integration_test.go)
- [clients/go/sandbox/k8s.go](clients/go/sandbox/k8s.go)
- [clients/go/sandbox/options.go](clients/go/sandbox/options.go)
- [clients/go/sandbox/podtunnel.go](clients/go/sandbox/podtunnel.go)
- [clients/go/sandbox/portforward.go](clients/go/sandbox/portforward.go)
- [clients/go/sandbox/portforward_test.go](clients/go/sandbox/portforward_test.go)
- [clients/go/sandbox/process.go](clients/go/sandbox/process.go)
- [clients/go/sandbox/process_integration_test.go](clients/go/sandbox/process_integration_test.go)
- [clients/go/sandbox/process_test.go](clients/go/sandbox/process_test.go)
- [clients/go/sandbox/sandbox.go](clients/go/sandbox/sandbox.go)
- [clients/go/sandbox/sandbox_test.go](clients/go/sandbox/sandbox_test.go)
- [clients/go/sandbox/sandboxd_test.go](clients/go/sandbox/sandboxd_test.go)
- [clients/go/sandbox/tunnel.go](clients/go/sandbox/tunnel.go)
- [clients/go/sandbox/types.go](clients/go/sandbox/types.go)
- [docs/go_sdk_reference.md](docs/go_sdk_reference.md)

</details>



## Purpose and Scope

This page covers the high-level Go client SDK located at `clients/go/sandbox`, detailing the `Client` struct, configuration `Options` (`GatewayName`, `PortForward`, `APIURL`), sandbox lifecycle management, command execution, and file APIs. It also documents connection strategies, `Disconnect`/`Reconnect`, retry behavior, error types, and OpenTelemetry tracing integration, alongside the generated Go clientsets, informers, listers, and fake clients for both core (`agents.x-k8s.io`) and extension (`extensions.agents.x-k8s.io`) API groups.

Sources: [clients/go/README.md:1-10]()

---

## 1. SDK Architecture and Core Structs

The Go SDK provides an application-centric abstraction over raw Kubernetes API resources (`SandboxClaim` and `Sandbox`). The subsystem centers around core types defined in `clients/go/sandbox`:

*   **`K8sHelper`**: Encapsulates all Kubernetes clientsets and low-level API operations such as claim creation and readiness watches [clients/go/sandbox/k8s.go:55-66]().
*   **`Sandbox`**: Represents a single managed sandbox instance, exposing `Commands()` and `Files()` sub-structs [clients/go/sandbox/sandbox.go:33-60]().
*   **`connector`**: Manages the underlying HTTP transport, request timeouts, routing headers (`X-Sandbox-ID`), and exponential backoff retry loops [clients/go/sandbox/connector.go:56-92]().

**Diagram: SDK Code Entity Architecture**

Title: "SDK Code Entity Architecture"
```mermaid
graph TD
    subgraph "Lifecycle_Helpers"
        K8sHelperStruct["K8sHelper"]
    end

    subgraph "Runtime_Handles"
        SandboxStruct["Sandbox"]
        CommandsStruct["Commands"]
        FilesStruct["Files"]
    end

    subgraph "Transport_Layer"
        ConnectorStruct["connector"]
        StrategyInterface["ConnectionStrategy"]
    end

    SandboxStruct -->|"uses"| K8sHelperStruct
    SandboxStruct -->|"owns"| CommandsStruct
    SandboxStruct -->|"owns"| FilesStruct
    SandboxStruct -->|"delegates HTTP to"| ConnectorStruct
    ConnectorStruct -->|"resolves URL via"| StrategyInterface
```

Sources: [clients/go/sandbox/k8s.go:55-66](), [clients/go/sandbox/sandbox.go:33-122](), [clients/go/sandbox/connector.go:56-92]()

---

## 2. Client Configuration via Options

The `Options` struct configures connection parameters, timeouts, and transport overrides [clients/go/sandbox/options.go:113-172]().

| Option Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `WarmPoolName` | `string` | — | Target `SandboxWarmPool` name [clients/go/sandbox/options.go:113-119](). |
| `Runtime` | `Runtime` | `RuntimeLegacyPython` | API runtime (`RuntimeLegacyPython` or `RuntimeSandboxd`) [clients/go/sandbox/options.go:50-62](). |
| `Connectivity` | `Connectivity` | `ConnectivityPortForward` | Selects the transport used to reach the in-sandbox runtime [clients/go/sandbox/options.go:65-104](). |
| `SandboxdRESTPort` | `int` | `8080` | Pod port for `sandboxd`'s Filesystem & Runtime REST API [clients/go/sandbox/options.go:135-137](). |
| `SandboxdGRPCPort` | `int` | `9090` | Pod port for `sandboxd`'s gRPC ProcessService [clients/go/sandbox/options.go:139-141](). |
| `Namespace` | `string` | `"default"` | Target Kubernetes namespace [clients/go/sandbox/options.go:143-146](). |
| `GatewayName` | `string` | `""` | Enables Gateway Mode discovery [clients/go/sandbox/options.go:148-151](). |
| `APIURL` | `string` | `""` | Direct URL mode override [clients/go/sandbox/options.go:160-162](). |
| `ServerPort` | `int` | `8888` | Sandbox runtime listening port [clients/go/sandbox/options.go:164-165](). |
| `HTTPTransport` | `RoundTripper` | `nil` | Custom transport for proxies or private CAs [clients/go/README.md:178-183](). |

Sources: [clients/go/sandbox/options.go:34-172](), [docs/go_sdk_reference.md:48-69]()

---

## 3. Sandbox Lifecycle Management

The `Sandbox` lifecycle encompasses creation, readiness resolution, command dispatch, and teardown:

1.  **`New`**: Initializes the `Sandbox` structure, sets up tracing, and selects the active `ConnectionStrategy` based on `Options` [clients/go/sandbox/sandbox.go:68-145]().
2.  **`Open`**: Creates a `SandboxClaim` via `K8sHelper`, waits for the backing `Sandbox` resource status condition to report `Ready`, and resolves the base URL [clients/go/sandbox/sandbox.go:226-245](), [clients/go/sandbox/k8s.go:158-184]().
3.  **`Disconnect`**: Tears down active port-forwards or client connections without deleting underlying cluster resources [docs/go_sdk_reference.md:75]().
4.  **`Close`**: Drains in-flight operations, shuts down connectors, and deletes the `SandboxClaim` from the cluster [docs/go_sdk_reference.md:72]().

Sources: [clients/go/sandbox/sandbox.go:68-145](), [clients/go/sandbox/k8s.go:158-184](), [docs/go_sdk_reference.md:60-75]()

---

## 4. Commands and Files APIs

Operations on a connected sandbox are divided into execution and storage interfaces:

*   **`Commands().Run(ctx, command, opts...)`**: Executes a command inside the container. Returns an `ExecutionResult` containing `Stdout`, `Stderr`, and `ExitCode` [docs/go_sdk_reference.md:27-28]().
*   **`Files().Write(ctx, path, content, opts...)`**: Uploads file contents using multipart encoding (Legacy runtime) or a PUT request (`sandboxd`) [clients/go/sandbox/files.go:153-184]().
*   **`Files().WriteReader(ctx, path, reader, opts...)`**: Streams payload data from an `io.Reader` without complete memory buffering [docs/go_sdk_reference.md:44]().
*   **`Files().Read(ctx, path, opts...)`**: Downloads file contents into a byte slice, bounded by `MaxDownloadSize` [docs/go_sdk_reference.md:41]().

Sources: [docs/go_sdk_reference.md:25-45](), [clients/go/sandbox/files.go:153-184]()

---

## 5. Connection Strategies and Retry Behavior

The `connector` runtime evaluates connection strategies during `Open()` [clients/go/sandbox/sandbox.go:87-145]().

**Diagram: Connection Strategy Resolution and Code Routing**

Title: "Connection Strategy Resolution and Code Routing"
```mermaid
graph TD
    subgraph "Options_Input"
        Opts["Options"]
    end

    subgraph "Strategy_Selection"
        CheckAPI["Opts.APIURL != ''"]
        CheckInCluster["Opts.Connectivity.isInCluster()"]
        CheckRuntimeSandboxd["Opts.Runtime == RuntimeSandboxd"]
        CheckGateway["Opts.GatewayName != ''"]
    end

    subgraph "Concrete_Strategies"
        Direct["DirectStrategy"]
        InCluster["inClusterStrategy"]
        PodTunnel["podTunnelStrategy"]
        Gateway["gatewayStrategy"]
        Tunnel["tunnelStrategy"]
    end

    Opts --> CheckAPI
    CheckAPI -- "Yes" --> Direct
    CheckAPI -- "No" --> CheckInCluster
    CheckInCluster -- "Yes" --> InCluster
    CheckInCluster -- "No" --> CheckRuntimeSandboxd
    CheckRuntimeSandboxd -- "Yes" --> PodTunnel
    CheckRuntimeSandboxd -- "No" --> CheckGateway
    CheckGateway -- "Yes" --> Gateway
    CheckGateway -- "No" --> Tunnel
```

Sources: [clients/go/sandbox/sandbox.go:87-145](), [clients/go/sandbox/options.go:113-172]()

### Sentinel Errors and Retry Semantics
The SDK defines explicit sentinel error values for failure identification [clients/go/sandbox/types.go:43-61]():
*   `ErrNotReady`: Returned when invoking operations prior to `Open()` or after `Close()` [clients/go/sandbox/types.go:44]().
*   `ErrPortForwardDied`: Signifies loss of the SPDY or port-forward tunnel [clients/go/sandbox/types.go:49]().
*   `ErrTimeout`: Indicates an operation timed out [clients/go/sandbox/types.go:45]().
*   `ErrClaimFailed`: Indicates that SandboxClaim creation failed [clients/go/sandbox/types.go:46]().
*   `ErrNoSandboxService`: Returned when `ConnectivityInClusterService` is used but the Sandbox has no headless Service [clients/go/sandbox/types.go:50]().
*   `ErrAlreadyOpen`: Returned when `Open()` is called on an already open sandbox [clients/go/sandbox/types.go:51]().

HTTP requests are automatically retried on transient server errors (500, 502, 503, 504) using exponential backoff with jitter [clients/go/sandbox/connector.go:39-55]().

Sources: [clients/go/sandbox/types.go:43-61](), [clients/go/sandbox/connector.go:39-55]()

---

## 6. OpenTelemetry Tracing Integration

The SDK propagates W3C Trace Context headers across HTTP and gRPC transport boundaries [clients/go/sandbox/k8s.go:158-167](). Core methods like `Run()`, `Read()`, and `Write()` initiate child spans decorated with attribute keys such as `AttrClaimName`, `AttrCommandExecutable`, `AttrExitCode`, and `AttrFilePath` [docs/go_sdk_reference.md:100-114]().

Sources: [docs/go_sdk_reference.md:100-114](), [clients/go/sandbox/k8s.go:158-167]()

---

## 7. Generated Clientsets, Informers, and Listers

The SDK relies on generated Kubernetes client code for both API groups under `clients/k8s/`:

*   **Core Clientset (`agents.x-k8s.io`)**: Provides typed clients for `Sandbox` resources via `agentsclientset.NewForConfigAndClient()` [clients/go/sandbox/k8s.go:92-95]().
*   **Extensions Clientset (`extensions.agents.x-k8s.io`)**: Provides typed interfaces for `SandboxClaim`, `SandboxTemplate`, and `SandboxWarmPool` via `extensionsclientset.NewForConfigAndClient()` [clients/go/sandbox/k8s.go:97-100]().
*   **Dynamic Client**: A generic client for interacting with arbitrary Kubernetes resources, used for Gateway API discovery [clients/go/sandbox/k8s.go:102-105]().
*   **CoreV1 Client**: Provides access to core Kubernetes resources like Pods and Services, used for port-forwarding and in-cluster connectivity [clients/go/sandbox/k8s.go:107-110]().
*   **DiscoveryV1 Client**: Used for discovering Kubernetes API resources [clients/go/sandbox/k8s.go:112-115]().
*   **Fake Clientsets**: `fakeagents.NewSimpleClientset()` and `fakeextensions.NewSimpleClientset()` supply mock implementations for unit testing controllers and SDK integrations [clients/go/sandbox/sandbox_test.go:75-79]().

The generation of these clientsets is automated via `controller-gen` and custom scripts, as defined in `codegen.go` [codegen.go:28]().

Sources: [clients/go/sandbox/k8s.go:37-41](), [clients/go/sandbox/k8s.go:90-116](), [clients/go/sandbox/sandbox_test.go:75-79](), [codegen.go:28]()

---

# Page: sandboxd: gRPC Process Service and Filesystem REST API

# sandboxd: gRPC Process Service and Filesystem REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buf.yaml](buf.yaml)
- [clients/go/sandbox/strategy.go](clients/go/sandbox/strategy.go)
- [dev/tools/fix-go-generate](dev/tools/fix-go-generate)
- [docs/keps/539.2-runtime-standardization/README.md](docs/keps/539.2-runtime-standardization/README.md)
- [docs/keps/539.2-runtime-standardization/kep.yaml](docs/keps/539.2-runtime-standardization/kep.yaml)
- [packages/sandboxd/USER_GUIDE.md](packages/sandboxd/USER_GUIDE.md)
- [packages/sandboxd/cmd/sandboxd/main.go](packages/sandboxd/cmd/sandboxd/main.go)
- [packages/sandboxd/cmd/sandboxd/main_test.go](packages/sandboxd/cmd/sandboxd/main_test.go)
- [packages/sandboxd/pkg/pathutil/sandbox.go](packages/sandboxd/pkg/pathutil/sandbox.go)
- [packages/sandboxd/pkg/pathutil/sandbox_test.go](packages/sandboxd/pkg/pathutil/sandbox_test.go)
- [packages/sandboxd/pkg/server/auth.go](packages/sandboxd/pkg/server/auth.go)
- [packages/sandboxd/pkg/server/auth_test.go](packages/sandboxd/pkg/server/auth_test.go)
- [packages/sandboxd/pkg/server/filesystem.go](packages/sandboxd/pkg/server/filesystem.go)
- [packages/sandboxd/pkg/server/filesystem_test.go](packages/sandboxd/pkg/server/filesystem_test.go)
- [packages/sandboxd/pkg/server/process.go](packages/sandboxd/pkg/server/process.go)
- [packages/sandboxd/pkg/server/process_test.go](packages/sandboxd/pkg/server/process_test.go)
- [packages/sandboxd/pkg/server/server.go](packages/sandboxd/pkg/server/server.go)
- [packages/sandboxd/spec/buf.gen.yaml](packages/sandboxd/spec/buf.gen.yaml)
- [packages/sandboxd/spec/filesystem/v1/filesystem.yaml](packages/sandboxd/spec/filesystem/v1/filesystem.yaml)
- [packages/sandboxd/spec/process/v1/process.pb.go](packages/sandboxd/spec/process/v1/process.pb.go)
- [packages/sandboxd/spec/process/v1/process.proto](packages/sandboxd/spec/process/v1/process.proto)
- [packages/sandboxd/spec/process/v1/process_grpc.pb.go](packages/sandboxd/spec/process/v1/process_grpc.pb.go)

</details>



This wiki page covers `packages/sandboxd`, the portable sandbox runtime daemon defined by [docs/keps/539.2-runtime-standardization/README.md:1-5](). It details the hybrid runtime architecture consisting of a gRPC Process Service for interactive process execution and streaming I/O, a REST Filesystem API for atomic file transfers, security controls, code generation pipelines, and the reference integration example.

---

## Overview and Architecture

`sandboxd` runs inside a sandbox pod and exposes a hybrid runtime API separating streaming process control from stateless file operations [packages/sandboxd/USER_GUIDE.md:3-11]():
* **gRPC (`:9090`)**: `ProcessService` handling interactive execution, streaming `stdout`/`stderr`, PTY sessions, and signal forwarding [packages/sandboxd/USER_GUIDE.md:9-9]().
* **HTTP REST (`:8080`)**: `FilesystemService` handling atomic file read/write operations, directory listings, health checks, and metadata [packages/sandboxd/USER_GUIDE.md:10-10]().

This design decouples client SDKs from concrete runtime implementations while optimizing wire efficiency: process execution relies on Protobuf bi-directional streaming, whereas file transfers bypass base64 overhead by moving raw `application/octet-stream` payloads [packages/sandboxd/USER_GUIDE.md:13-18]().

Sources: [packages/sandboxd/USER_GUIDE.md:3-18](), [docs/keps/539.2-runtime-standardization/README.md:1-5]()

---

## gRPC Process Service Specification

The `ProcessService` manages process execution, environment merging, working directory confinement, and PTY allocation [packages/sandboxd/pkg/server/process.go:60-142]().

### RPC Methods
| Method | Type | Description |
| :--- | :--- | :--- |
| `Start` | Server Stream | Run a command, stream `stdout`/`stderr` in real time until `ExitEvent`. Optional PTY [packages/sandboxd/USER_GUIDE.md:103-103](). |
| `Execute` | Unary | Run a command synchronously, return `stdout`/`stderr`/`exit_code` atomically [packages/sandboxd/USER_GUIDE.md:104-104](). |
| `WriteStdin` | Unary | Send `stdin` bytes or `EOF` to a running process [packages/sandboxd/USER_GUIDE.md:105-105](). |
| `SendSignal` | Unary | Deliver `SIGINT`/`SIGTERM`/`SIGKILL` to the process group [packages/sandboxd/USER_GUIDE.md:106-106](). |
| `ResizeTTY` | Unary | Resize the pseudo-terminal window (`cols`, `rows`) [packages/sandboxd/USER_GUIDE.md:107-107](). |

### PTY and TTY Implementation
When `StartRequest` specifies a `PTY`, `ProcessServer` starts the command using `github.com/creack/pty`, allocating a master/slave terminal pair and applying terminal dimensions before execution [packages/sandboxd/pkg/server/process.go:159-185]().

Title: "Process Execution and PTY Flow"
```mermaid
sequenceDiagram
    participant Client as "ClientSDK"
    participant ProcessServer as "ProcessServer"
    participant PTY as "creack/pty"
    participant Cmd as "os/exec.Cmd"

    Client->>ProcessServer: "Start(StartRequest{Config, Pty})"
    ProcessServer->>ProcessServer: "buildCommand(stream.Context(), config)"
    ProcessServer->>PTY: "pty.StartWithSize(cmd, Winsize)"
    PTY->>Cmd: "Fork with PTY master/slave"
    Cmd-->>ProcessServer: "Pipe stdout/stderr streams"
    ProcessServer-->>Client: "Stream StartResponse Init/Stdout/Stderr/Exit"
```

Sources: [packages/sandboxd/USER_GUIDE.md:103-107](), [packages/sandboxd/pkg/server/process.go:60-185](), [packages/sandboxd/spec/process/v1/process.pb.go:90-144]()

---

## Filesystem REST API and Runtime Probes

The REST interface serves file operations and runtime probes over standard HTTP/1.1 or HTTP/2 without protobuf serialization [packages/sandboxd/USER_GUIDE.md:16-18]().

### Endpoints
* **`GET /v1/files/{path}`**: Returns `application/octet-stream` for files or a JSON `DirectoryListing` for directories [packages/sandboxd/USER_GUIDE.md:116-116]().
* **`HEAD /v1/files/{path}`**: Validates file existence and returns metadata headers without transferring the body [packages/sandboxd/USER_GUIDE.md:117-117]().
* **`PUT /v1/files/{path}`**: Writes a file atomically using a temporary file and rename strategy, auto-creating parent directories [packages/sandboxd/USER_GUIDE.md:118-118]().
* **`DELETE /v1/files/{path}`**: Removes files or directories (`recursive=true` for full tree deletion) [packages/sandboxd/USER_GUIDE.md:119-119]().
* **`GET /v1/health`**: Liveness and readiness probe responding with `200 OK` or `503 Service Unavailable` during shutdown [packages/sandboxd/USER_GUIDE.md:120-120]().
* **`GET /v1/metadata`**: Returns non-sensitive, allowlisted runtime environment variables (prefix `SANDBOX_`) [packages/sandboxd/USER_GUIDE.md:121-121]().

Title: "REST Filesystem Data Flow"
```mermaid
sequenceDiagram
    participant Client as "ClientSDK"
    participant RESTServer as "RESTServer"
    participant PathUtil as "pathutil.SanitizePath"
    participant Disk as "WorkspaceRoot"

    Client->>RESTServer: "PUT /v1/files/main.py"
    RESTServer->>PathUtil: "SanitizePath(rootDir, path)"
    PathUtil-->>RESTServer: "Resolved safe file path"
    RESTServer->>Disk: "Write to temp file & rename"
    RESTServer-->>Client: "204 No Content"

    Client->>RESTServer: "GET /v1/files/main.py"
    RESTServer->>PathUtil: "SanitizePath(rootDir, path)"
    PathUtil-->>RESTServer: "Resolved safe file path"
    RESTServer->>Disk: "Read file bytes"
    Disk-->>RESTServer: "Raw bytes"
    RESTServer-->>Client: "200 OK (application/octet-stream)"
```

Sources: [packages/sandboxd/USER_GUIDE.md:116-121](), [packages/sandboxd/pkg/server/filesystem.go:1-50](), [packages/sandboxd/spec/filesystem/v1/filesystem.yaml:37-175]()

---

## Deployment Topologies and Endpoint Discovery

`sandboxd` supports two primary deployment topologies [packages/sandboxd/USER_GUIDE.md:29-33]():
1. **Dedicated Runtime Container**: `sandboxd` runs as the primary container image (`FROM sandboxd`), hosting both the runtime daemon and execution binaries.
2. **Binary Injection**: An `initContainer` copies the statically compiled `sandboxd` binary into a shared `emptyDir` volume, running alongside an application container.

Clients locate the daemon through conventional environment variables:
* `SANDBOXD_GRPC_ADDR`: Default `localhost:9090` [packages/sandboxd/USER_GUIDE.md:88-88]()
* `SANDBOXD_REST_ADDR`: Default `localhost:8080` [packages/sandboxd/USER_GUIDE.md:89-89]()

Sources: [packages/sandboxd/USER_GUIDE.md:29-90]()

---

## Code Generation Pipeline and Code Mapping

Protocol definitions under `packages/sandboxd/spec/` are compiled via `buf` and `go generate` [dev/tools/fix-go-generate:36-40](). The build tool `dev/tools/fix-go-generate` ensures that `buf`, `protoc-gen-go`, and `protoc-gen-go-grpc` are installed locally before triggering generation [dev/tools/fix-go-generate:46-82]().

Title: "Code Entity Space: Specification to Server Mapping"
```mermaid
classDiagram
    class ProcessServiceServer {
        <<gRPC Interface>>
        +Start(StartRequest, ProcessService_StartServer) error
        +Execute(context.Context, ExecuteRequest) (ExecuteResponse, error)
        +WriteStdin(context.Context, WriteStdinRequest) (emptypb.Empty, error)
    }

    class ProcessServer {
        <<Go Struct>>
        -rootDir string
        -registry *processmanager.ProcessRegistry
        +Start(...) error
        +buildCommand(...) (*exec.Cmd, error)
    }

    class RESTServer {
        <<Go Struct>>
        -rootDir string
        -metadataEnvPrefix string
        +Handler() http.Handler
        +SetReady(bool)
    }

    class Server {
        <<Go Struct>>
        -registry *processmanager.ProcessRegistry
        -processServer *ProcessServer
        -restServer *RESTServer
        +RegisterGRPC(*grpc.Server)
        +RESTHandler() http.Handler
    }

    ProcessServiceServer <|.. ProcessServer : "Implements"
    Server --> ProcessServer : "Delegates gRPC"
    Server --> RESTServer : "Delegates REST"
```

Sources: [dev/tools/fix-go-generate:36-82](), [packages/sandboxd/pkg/server/process.go:60-92](), [packages/sandboxd/pkg/server/server.go:53-96]()

---

## Example Integration: sandboxd-sandbox

The package `examples/sandboxd-sandbox` provides a complete integration workflow [packages/sandboxd/USER_GUIDE.md:77-78]():
1. Claims a sandbox instance from a `SandboxWarmPool`.
2. Writes a test file to `/workspace` via the REST filesystem interface (`sb.Write`).
3. Executes a shell command via the gRPC `ProcessService` (`sb.Run`).
4. Reads back and verifies the file contents over REST to confirm round-trip integrity.

Sources: [packages/sandboxd/USER_GUIDE.md:77-78]()

---

## Security and Concurrency Semantics

### Security Controls
* **Network Binding**: `sandboxd` binds to `--listen-host` (default `0.0.0.0`), relying on Kubernetes `NetworkPolicy` and pod isolation; use `--listen-host=127.0.0.1` for local loopback restrictions [packages/sandboxd/USER_GUIDE.md:20-27]().
* **Path Sanitization**: `pathutil.SanitizePath` resolves all user-supplied paths against the sandbox root, evaluating symlinks and rejecting path traversal escapes (e.g., `../`, absolute paths escaping the root) with `403 Forbidden` / `PERMISSION_DENIED` [packages/sandboxd/USER_GUIDE.md:124-126](), [packages/sandboxd/pkg/pathutil/sandbox.go:40-105]().
* **Metadata Protection**: `/v1/metadata` explicitly restricts output to non-sensitive environment variables, preventing exposure of Kubernetes tokens or cloud provider credentials [packages/sandboxd/USER_GUIDE.md:175-180]().
* **Authentication**: `sandboxd` supports bearer token authentication via `--auth-token-sha256` or `--auth-token-file`. When configured, every gRPC call and REST request (except `GET /v1/health`) must carry an `Authorization: Bearer <token>` header, otherwise it is refused with `401 UNAUTHENTICATED` [packages/sandboxd/spec/filesystem/v1/filesystem.yaml:29-31](), [packages/sandboxd/cmd/sandboxd/main.go:109-112]().

### Concurrency Semantics
* **Writes**: Atomic writes utilize temporary files followed by an atomic rename, ensuring that concurrent readers observe either the complete previous file or the complete new file [packages/sandboxd/USER_GUIDE.md:130-135]().
* **Deletion**: In-flight file reads complete successfully even if the underlying file path is deleted mid-transfer [packages/sandboxd/USER_GUIDE.md:128-130]().

Sources: [packages/sandboxd/USER_GUIDE.md:20-27](), [packages/sandboxd/USER_GUIDE.md:124-135](), [packages/sandboxd/pkg/pathutil/sandbox.go:40-105](), [packages/sandboxd/spec/filesystem/v1/filesystem.yaml:29-31](), [packages/sandboxd/cmd/sandboxd/main.go:109-112]()

---

# Page: Client Integrations: MCP Server, DeepAgents, and OpenHands

# Client Integrations: MCP Server, DeepAgents, and OpenHands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/__init__.py](clients/integrations/deepagents/deepagents_k8s_agent_sandbox/__init__.py)
- [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/lifecycle_manager.py](clients/integrations/deepagents/deepagents_k8s_agent_sandbox/lifecycle_manager.py)
- [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py](clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py)
- [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/settings.py](clients/integrations/deepagents/deepagents_k8s_agent_sandbox/settings.py)
- [clients/integrations/deepagents/pyproject.toml](clients/integrations/deepagents/pyproject.toml)
- [clients/integrations/deepagents/tests/unit/conftest.py](clients/integrations/deepagents/tests/unit/conftest.py)
- [clients/integrations/deepagents/tests/unit/test_lifecycle_manager.py](clients/integrations/deepagents/tests/unit/test_lifecycle_manager.py)
- [clients/integrations/deepagents/tests/unit/test_sandbox.py](clients/integrations/deepagents/tests/unit/test_sandbox.py)
- [clients/integrations/mcp-server/README.md](clients/integrations/mcp-server/README.md)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/probes.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/probes.py)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/settings.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/settings.py)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/__init__.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/__init__.py)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/file_exists.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/file_exists.py)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/get_sandbox_status.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/get_sandbox_status.py)
- [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/list_files.py](clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/list_files.py)
- [clients/integrations/mcp-server/pyproject.toml](clients/integrations/mcp-server/pyproject.toml)
- [clients/integrations/mcp-server/tests/unit/test_probes.py](clients/integrations/mcp-server/tests/unit/test_probes.py)
- [clients/integrations/mcp-server/tests/unit/test_tools/test_file_exists.py](clients/integrations/mcp-server/tests/unit/test_tools/test_file_exists.py)
- [clients/integrations/mcp-server/tests/unit/test_tools/test_get_sandbox_status.py](clients/integrations/mcp-server/tests/unit/test_tools/test_get_sandbox_status.py)
- [clients/integrations/mcp-server/tests/unit/test_tools/test_list_files.py](clients/integrations/mcp-server/tests/unit/test_tools/test_list_files.py)
- [clients/integrations/nemo-gym/pyproject.toml](clients/integrations/nemo-gym/pyproject.toml)
- [clients/integrations/openai/pyproject.toml](clients/integrations/openai/pyproject.toml)
- [clients/integrations/openhands/configs/agent-server-template.yaml](clients/integrations/openhands/configs/agent-server-template.yaml)
- [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py](clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py)
- [clients/integrations/openhands/pyproject.toml](clients/integrations/openhands/pyproject.toml)
- [clients/integrations/openhands/tests/unit/test_workspace.py](clients/integrations/openhands/tests/unit/test_workspace.py)
- [examples/agent-sandbox-rl/docs/architecture.md](examples/agent-sandbox-rl/docs/architecture.md)
- [examples/agent-sandbox-rl/examples/run_openhands_fleet.py](examples/agent-sandbox-rl/examples/run_openhands_fleet.py)
- [examples/agent-sandbox-rl/tests/test_openhands_adapter.py](examples/agent-sandbox-rl/tests/test_openhands_adapter.py)

</details>



This page covers the higher-level integration libraries built on top of the Python SDK (`clients/python/agentic-sandbox-client/`) that enable AI agents, protocol-driven clients, and agent frameworks to interact with isolated Kubernetes sandboxes [clients/integrations/README.md:1-13](). These integrations bridge the gap between "Natural Language Space" (LLM tools, agent protocols, and agent frameworks) and "Code Entity Space" (Kubernetes CRDs, the sandbox-router, and sandbox pods).

Sources: [clients/integrations/README.md:1-13]()

---

## Model Context Protocol (MCP) Server

The `k8s-agent-sandbox-mcp-server` (`clients/integrations/mcp-server`) provides a standardized interface for LLMs to provision, manage, and execute operations inside isolated sandboxes [clients/integrations/mcp-server/pyproject.toml:6-10](). It utilizes the `fastmcp` framework to expose Python SDK capabilities as tools for MCP-compliant hosts like Claude Desktop, Cursor, and Antigravity [clients/integrations/mcp-server/pyproject.toml:20]().

### Server Architecture and Lifespan
The server is initialized via `create_mcp_server` [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py:45](), which sets up an `AsyncSandboxClient` with a lifecycle managed by an `asynccontextmanager` [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py:49-67](). The client is configured using `Settings`, which leverages `pydantic-settings` to load environment variables prefixed with the `K8S_SANDBOX_` prefix [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/settings.py:1-15]().

The server exposes two endpoints for Kubernetes probes: `GET /healthz` for liveness, which never contacts the Kubernetes API, and `GET /readyz` for readiness, which lists `SandboxClaim` objects to confirm API reachability [clients/integrations/mcp-server/README.md:113-128](). The `healthz` and `readyz` functions are defined in `clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/probes.py` and added as custom routes to the `FastMCP` instance [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py:81-82]().

Sources: [clients/integrations/mcp-server/pyproject.toml:1-40](), [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py:45-82](), [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/settings.py:1-15](), [clients/integrations/mcp-server/README.md:113-128]()

### Tool Definitions
The server exposes a comprehensive suite of tools for sandbox interaction, imported from `clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/__init__.py` [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/__init__.py:15-22]():

| Tool Name | Functionality | Arguments | Returns |
| :--- | :--- | :--- | :--- |
| `create_sandbox` | Provisions a new sandbox from a warmpool. | `warmpool`, `namespace`, `sandbox_ready_timeout`, `labels`, `shutdown_after_seconds`, `pod_labels`, `pod_annotations` | `sandbox_claim_name` |
| `delete_sandbox` | Deletes a target sandbox claim. | `sandbox_claim_name`, `namespace` | Success or error JSON object |
| `execute_command` | Runs shell commands inside the sandbox. | `sandbox_claim_name`, `namespace`, `command`, `timeout` | `exit_code`, `stdout`, `stderr` |
| `upload_file` | Writes content to the sandbox; supports base64 for binary data. | `sandbox_claim_name`, `namespace`, `path`, `content`, `binary`, `timeout` | `bytes_written` |
| `download_file` | Reads file content from the sandbox. | `sandbox_claim_name`, `namespace`, `path`, `binary`, `timeout` | `content`, `bytes_read` |
| `list_files` | Lists directory contents with safety caps to prevent LLM context exhaustion. | `sandbox_claim_name`, `namespace`, `path`, `timeout`, `max_entries` | `entries`, `total_entries`, `truncated` |
| `file_exists` | Checks for path existence without raising errors on missing paths. | `sandbox_claim_name`, `namespace`, `path`, `timeout` | `exists` |
| `get_sandbox_status` | Reports readiness derived from Kubernetes conditions. | `sandbox_claim_name`, `namespace` | `status`, `ready`, `message` |

Sources: [clients/integrations/mcp-server/README.md:9-78](), [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/__init__.py:15-22]()

### Guardrails, Readiness, and Agent Skill
The `get_sandbox_status` tool is intended for use before execution to confirm the sandbox is `Ready` after creation or warm-pool adoption [clients/integrations/mcp-server/README.md:73-78](). The `list_files` tool protects the LLM's context window by capping the response at `max_entries` (default 1000, max 10000) [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/list_files.py:41-45](). Additionally, the MCP integration includes a specialized agent skill package providing configuration definitions and instructional guidance for MCP agents [examples/agent-sandbox-rl/docs/architecture.md:1-10]().

The skill emphasizes a strict usage workflow: `create_sandbox` -> `execute_command` (multiple times) -> `delete_sandbox` [examples/agent-sandbox-rl/docs/architecture.md:1-10]().

Sources: [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/list_files.py:41-45](), [clients/integrations/mcp-server/README.md:73-78](), [examples/agent-sandbox-rl/docs/architecture.md:1-10]()

---

## DeepAgents Backend

The `deepagents-k8s-agent-sandbox` library (`clients/integrations/deepagents`) provides a LangChain DeepAgents-compatible backend for Kubernetes `agent-sandbox` [clients/integrations/deepagents/pyproject.toml:7-8](). It depends on `deepagents` and the `k8s-agent-sandbox` Python SDK [clients/integrations/deepagents/pyproject.toml:18-19]().

### Integration Purpose
This integration allows AI agents built on the LangChain DeepAgents framework to execute code and manage files within secure, isolated Kubernetes sandboxes rather than local environments. It maps the DeepAgents execution protocol to the `Sandbox` and `SandboxClaim` lifecycle managed by the `agent-sandbox-controller`.

The core of the integration is the `K8sAgentSandbox` class [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:46](), which extends `deepagents.backends.sandbox.BaseSandbox` [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:46](). It uses a lifecycle manager (`K8sAgentSandboxLifecycleManager`) to handle sandbox instances [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:69](). This lifecycle manager can be instantiated in several ways:
- `from_labels_scope`: Reuses or creates a sandbox with matching labels [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:86-124]().
- `from_existing_sandbox`: Uses an already existing `k8s_agent_sandbox.Sandbox` instance [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:127-151]().
- `from_existing_claim_name`: Connects to an existing sandbox by its claim name and namespace [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:154-187]().

`K8sAgentSandbox` provides methods for executing commands (`execute`, `aexecute`), uploading files (`upload_files`), and downloading files (`download_files`) [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:200-364](). These methods translate DeepAgents' protocol calls into operations on the underlying `k8s_agent_sandbox.Sandbox` object [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:200-364](). For example, `execute` calls `mock_sandbox.commands.run` [clients/integrations/deepagents/tests/unit/test_sandbox.py:41](), and `upload_files` uses `mock_sandbox.files.write` [clients/integrations/deepagents/tests/unit/test_sandbox.py:100](). File operations also include checks for file existence and permissions using shell commands [clients/integrations/deepagents/tests/unit/test_sandbox.py:96-97]().

Sources: [clients/integrations/deepagents/pyproject.toml:7-8](), [clients/integrations/deepagents/pyproject.toml:18-19](), [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:46-187](), [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:200-364](), [clients/integrations/deepagents/tests/unit/test_sandbox.py:41](), [clients/integrations/deepagents/tests/unit/test_sandbox.py:100](), [clients/integrations/deepagents/tests/unit/test_sandbox.py:96-97]()

---

## OpenHands Workspace Provider

The `openhands-k8s-agent-sandbox` library (`clients/integrations/openhands`) integrates the OpenHands software agent SDK with Kubernetes Agent Sandbox [clients/integrations/openhands/pyproject.toml:7-8]().

### Architecture and Workspace Provider
Instead of spinning up cold Docker containers for software engineering agent conversations, OpenHands uses `AgentSandboxWorkspace` to provision and connect to pre-warmed Agent Sandbox pods via the Python SDK [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:1-10](). The provider handles asynchronous sandbox claiming, file synchronization, and command execution across the OpenHands runtime loop [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:1-10]().

The `AgentSandboxWorkspace` class extends `openhands_sdk.workspace.RemoteWorkspace` and overrides parent defaults like `working_dir` and `host` [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:100-101](). It includes provisioning configuration fields such as `warmpool`, `namespace`, `server_port`, `endpoint_template`, `router_url`, `router_auth_token`, `claim_timeout_s`, `health_check_timeout`, and `ttl_s` [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:100-101](). The `host` field is always derived from the claimed sandbox's IP or endpoint [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:100-101]().

The warm pool's `SandboxTemplate` must run the agent-server image with specific arguments and a readiness probe on `/health:<server_port>` so that a Ready pod guarantees a healthy agent server [clients/integrations/openhands/configs/agent-server-template.yaml:1-10]().

Sources: [clients/integrations/openhands/pyproject.toml:7-8](), [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:1-10](), [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:100-101](), [clients/integrations/openhands/configs/agent-server-template.yaml:1-10]()

---

## Data Flow Diagrams

### MCP Server Tool to Code Entity Mapping
This diagram illustrates how the MCP server maps natural language tool calls to specific Python SDK and Kubernetes entities, bridging natural language space to code entity space.

Title: "MCP Tool to Code Entity Mapping"
```mermaid
graph TD
    User["UserPrompt"]
    LLM["LLMToolCall"]
    FastMCP["FastMCPInstance (server.py)"]
    Tool["GetSandboxStatus (get_sandbox_status.py)"]
    Settings["Settings (settings.py)"]
    SDK["AsyncSandboxClient (async_sandbox_client.py)"]
    Router["SandboxRouter"]
    Pod["SandboxPod (sandboxd)"]

    User --> LLM
    LLM -->|"call_tool: get_sandbox_status"| FastMCP
    FastMCP --> Tool
    Tool -->|"get_sandbox() (uses Settings)"| SDK
    SDK -->|"X-Sandbox-ID Header"| Router
    Router -->|"Proxy Request"| Pod
    Pod -->|"Status/Conditions"| Tool
    Tool -->|"GetSandboxStatusOutputSchema"| FastMCP
    FastMCP -->|"ToolResult"| LLM
```
Sources: [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/server.py:45-82](), [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/settings.py:1-15](), [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/get_sandbox_status.py:1-10](), [clients/integrations/mcp-server/k8s_agent_sandbox_mcp_server/tools/get_sandbox_status.py:30-41]()

### Agent Framework to K8s Entity Flow
This diagram shows how higher-level agent frameworks utilize the Python SDK to manage the sandbox lifecycle and dispatch execution requests, mapping natural language or agent framework directives onto concrete Kubernetes entities and code symbols.

Title: "Agent Framework to K8s Entity Flow"
```mermaid
sequenceDiagram
    participant Agent as "AgentFramework (DeepAgents/OpenHands)"
    participant Integration as "AgentSandboxWorkspace (workspace.py) / K8sAgentSandbox (sandbox.py)"
    participant SDK as "AsyncSandboxClient (async_sandbox_client.py)"
    participant K8s as "KubernetesAPI (SandboxClaim/SandboxWarmPool)"
    participant Sandboxd as "Sandboxd (in Sandbox Pod)"

    Agent->>Integration: "Initialize Workspace / Run Command"
    Integration->>SDK: "Ensure Sandbox Lifecycle & Claim"
    SDK->>K8s: "POST /apis/extensions.agents.x-k8s.io/v1beta1/sandboxclaims"
    K8s-->>SDK: "Status: Ready (Pod IP / Gateway)"
    SDK->>Integration: "Sandbox Object Ready"
    Integration->>SDK: "commands.run(cmd) / files.upload()"
    SDK->>Sandboxd: "gRPC/REST API Call"
    Sandboxd-->>SDK: "Execution Result / File Content"
    SDK-->>Integration: "Execution Result / File Content"
    Integration-->>Agent: "Execution Result / File Content"
```
Sources: [clients/integrations/openhands/openhands_k8s_agent_sandbox/workspace.py:1-10](), [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:46-187](), [clients/integrations/deepagents/deepagents_k8s_agent_sandbox/sandbox.py:200-364]()

---

# Page: Client Integrations: Gymnasium and NeMo-Gym

# Client Integrations: Gymnasium and NeMo-Gym

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/integrations/README.md](clients/integrations/README.md)
- [clients/integrations/deepagents/README.md](clients/integrations/deepagents/README.md)
- [clients/integrations/gymnasium/README.md](clients/integrations/gymnasium/README.md)
- [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py](clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py)
- [clients/integrations/nemo-gym/README.md](clients/integrations/nemo-gym/README.md)
- [clients/integrations/openhands/README.md](clients/integrations/openhands/README.md)
- [dev/tools/test-unit](dev/tools/test-unit)
- [dev/tools/test_unit_test.py](dev/tools/test_unit_test.py)
- [examples/agent-sandbox-gymnasium/README.md](examples/agent-sandbox-gymnasium/README.md)
- [examples/agent-sandbox-gymnasium/jupyter/rl_training.ipynb](examples/agent-sandbox-gymnasium/jupyter/rl_training.ipynb)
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
- [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py](examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py)
- [examples/agent-sandbox-rl/examples/rl_integration.md](examples/agent-sandbox-rl/examples/rl_integration.md)

</details>



## Purpose and Scope

Reinforcement learning (RL) and multi-task evaluation workloads require high-throughput sandbox creation, low-latency execution loops, and robust lifecycle controls. The packages under `clients/integrations/gymnasium`, `clients/integrations/nemo-gym`, and `examples/agent-sandbox-rl` bridge `k8s-agent-sandbox` with standard RL frameworks and environments [clients/integrations/README.md:1-15]().

Scope includes:
- Wrapping the Python SDK and batch orchestrators into standard Gymnasium environment interfaces (`gym.Env`) [clients/integrations/README.md:7-10]().
- Providing `SandboxEnv`, which manages sandbox lifecycles per episode via `SandboxClient` [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:38-55]().
- Modularizing reward and termination logic via pluggable `RewardFn` and `TerminationFn` classes [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:46-47]().
- Managing warm pool selection, image hashing, and image-to-pool routing for batch RL workloads [examples/agent-sandbox-rl/examples/rl_integration.md:1-13]().

Sources: [clients/integrations/README.md:1-15](), [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:38-55](), [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:46-47](), [examples/agent-sandbox-rl/examples/rl_integration.md:1-13]()

---

## Gymnasium Integration and `SandboxEnv`

The Gymnasium integration (`k8s_agent_sandbox_gymnasium`) implements `SandboxEnv` [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:38-55](), subclassing `gymnasium.Env` to handle sandbox initialization, shell command execution, and cleanup per episode [clients/integrations/README.md:7-10]().

### Core Methods and Components
- **`reset(seed=None, options=None)`**: Claims a fresh sandbox from a configured warm pool using `_client.create_sandbox()` [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:115-118]() and resets internal `RewardFn` and `TerminationFn` state [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:124-125]().
- **`step(action)`**: Executes a shell command string via `_sandbox.commands.run(action)` [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:143-143](). Returns text-based observations (stdout/stderr concatenation), rewards, termination flags, and an `info` dictionary containing exit codes and timing [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:164-171]().
- **`close()`**: Releases and deletes the active sandbox by calling `_close_sandbox()` which checks for `claim_name` and implicitly releases the claim [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:180-192]().

### Diagram: Gymnasium Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RLAgent["RL Agent Orchestrator"]
        Environment["Gymnasium Environment"]
    end

    subgraph "CodeEntitySpace"
        SandboxEnvClass["SandboxEnv (k8s_agent_sandbox_gymnasium/gymnasium_env.py:38)"]
        ResetMethod["SandboxEnv.reset() (k8s_agent_sandbox_gymnasium/gymnasium_env.py:102)"]
        StepMethod["SandboxEnv.step() (k8s_agent_sandbox_gymnasium/gymnasium_env.py:134)"]
        CloseMethod["SandboxEnv.close() (k8s_agent_sandbox_gymnasium/gymnasium_env.py:180)"]
        ClientAPI["SandboxClient (k8s_agent_sandbox/SandboxClient)"]
        CommandExec["Sandbox.commands.run() (k8s_agent_sandbox/Sandbox.commands)"]
        RewardFn["RewardFn (k8s_agent_sandbox_gymnasium/reward_fn.py)"]
        TerminationFn["TerminationFn (k8s_agent_sandbox_gymnasium/termination_fn.py)"]
    end

    RLAgent --> Environment
    Environment --> SandboxEnvClass
    SandboxEnvClass -- "calls" --> ResetMethod
    SandboxEnvClass -- "calls" --> StepMethod
    SandboxEnvClass -- "calls" --> CloseMethod
    ResetMethod -- "creates sandbox" --> ClientAPI
    StepMethod -- "executes command" --> CommandExec
    StepMethod -- "calculates reward" --> RewardFn
    StepMethod -- "checks termination" --> TerminationFn
    CloseMethod -- "releases sandbox" --> ClientAPI
```
Sources: [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:38-192](), [clients/integrations/README.md:7-10]()

---

## RL Fleet Orchestration (`agent-sandbox-rl`)

The `agent-sandbox-rl` library provides multi-cluster batch orchestration for reinforcement learning and evaluation sweeps (such as SWE-bench workflows) [examples/agent-sandbox-rl/examples/rl_integration.md:1-13]().

### `SandboxFleet` and `SandboxHandle`
- **`FleetConfig`**: Controls concurrency limits (`max_concurrent`), warm pool size caps (`max_warmpool_size`), and pod specifications (`TemplateSpec`) [examples/agent-sandbox-rl/examples/rl_integration.md:23-25]().
- **`setup()`**: Executes preflight checks, resolves cluster topology, and provisions `SandboxTemplate` and `SandboxWarmPool` objects [examples/agent-sandbox-rl/examples/rl_integration.md:116]().
- **`acquire(task)`**: Claims a sandbox from the pre-warmed pool, returning a `SandboxHandle` with stable hostname, pod IP, and direct execution methods [examples/agent-sandbox-rl/examples/rl_integration.md:120-121]().
- **`run(process_fn, strategy, concurrency)`**: A managed orchestrator that processes task lists using strategies like `naive` or `sliding` [examples/agent-sandbox-rl/examples/rl_integration.md:30]().

### Sizing and Recycling Strategies
- **Instant Claims (`warm_per_task=True`)**: Sizes warm pools so that every rollout or parallel task gets its own dedicated replica instantly, eliminating queue wait times during synchronous training steps [examples/agent-sandbox-rl/examples/rl_integration.md:26]().
- **Sandbox Recycling (`recycle=True`)**: Reuses a single sandbox across multiple problem rollouts by performing a `git-restore` reset (`git reset --hard && clean -xdff`) between steps, reducing control-plane overhead [examples/agent-sandbox-rl/examples/rl_integration.md:75]().
- **Determinism Canary (`determinism_canary()`)**: Verifies byte-identical state reset before trusting recycled sandboxes in an RL loop [examples/agent-sandbox-rl/examples/rl_integration.md:66-69]().

Sources: [examples/agent-sandbox-rl/examples/rl_integration.md:1-138]()

---

## Image-to-Warmpool Routing and NeMo-Gym Provider

Routing workloads to the correct warm pool requires resolving image hashes and naming conventions across cluster namespaces.

### Image Routing Mechanics
Because `SandboxWarmPool` instances pre-bake runtime environments within their underlying `SandboxTemplate`, dynamic on-demand pod creation relies on deterministic naming schemas. Fleet configurations format pool names using image hashes and prefixes [examples/agent-sandbox-rl/examples/rl_integration.md:23-25]().

### NeMo-Gym Provider Integration
The NeMo-Gym integration (`clients/integrations/nemo-gym`) registers `agent_sandbox` as an external sandbox provider via setuptools entry points [clients/integrations/README.md:12](). It maps NeMo-Gym configuration properties onto Agent Sandbox extensions.

| NeMo Gym Abstraction | Kubernetes / SDK Mapping |
| :--- | :--- |
| `ttl_s` | `shutdown_after_seconds` / `shutdownTime` |
| `metadata` | `SandboxClaim` labels |
| `image` | `SandboxWarmPool` lookup (via image hash/routing dict) |
| `files` | Filesystem API write operations |

### Diagram: Fleet Routing and Template Resolution Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FleetConfigRun["FleetConfig Configuration"]
        TaskLoad["Load Tasks with Image Tag"]
    end

    subgraph "CodeEntitySpace"
        SandboxFleetClass["SandboxFleet (agent_sandbox_rl/fleet.py)"]
        SetupMethod["SandboxFleet.setup() (agent_sandbox_rl/fleet.py)"]
        AcquireMethod["SandboxFleet.acquire() (agent_sandbox_rl/fleet.py)"]
        CreateSandboxCall["SandboxClient.create_sandbox() (k8s_agent_sandbox/SandboxClient)"]
        SandboxHandleClass["SandboxHandle (agent_sandbox_rl/sandbox_handle.py)"]
    end

    FleetConfigRun --> SandboxFleetClass
    TaskLoad --> SandboxFleetClass
    SandboxFleetClass -- "initializes" --> SetupMethod
    SandboxFleetClass -- "claims sandbox" --> AcquireMethod
    AcquireMethod -- "uses" --> CreateSandboxCall
    AcquireMethod -- "returns" --> SandboxHandleClass
```
Sources: [examples/agent-sandbox-rl/examples/rl_integration.md:1-138](), [clients/integrations/README.md:12]()

---

## Sandbox Readiness and Probing

Both Gymnasium environments and RL fleets verify runtime responsiveness before releasing claimed sandboxes to training scripts. This mitigates race conditions where a `SandboxClaim` binds successfully while the sandbox container's internal process daemon is still starting.

- **Probe Execution**: A lightweight command (such as an echo or status check) runs inside the container via command execution APIs [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:143-143]().
- **Polling Loop**: Output is evaluated against expected success criteria until a timeout is reached [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:142]().
- **Error Propagation**: Failures raise explicit exceptions (e.g., `RuntimeError` or connection timeout errors) to prevent malformed episodes [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:147-153]().

Sources: [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:142-153]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/typescript/agentic-sandbox-client/README.md](clients/typescript/agentic-sandbox-client/README.md)
- [clients/typescript/agentic-sandbox-client/biome.json](clients/typescript/agentic-sandbox-client/biome.json)
- [clients/typescript/agentic-sandbox-client/package-lock.json](clients/typescript/agentic-sandbox-client/package-lock.json)
- [clients/typescript/agentic-sandbox-client/package.json](clients/typescript/agentic-sandbox-client/package.json)
- [clients/typescript/agentic-sandbox-client/src/__tests__/connection.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/connection.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/package.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/package.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/process-missing-dependency.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/process-missing-dependency.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/process.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/process.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/rest.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/rest.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-client.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-client.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-connect.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-connect.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/sandbox.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/sandbox.test.ts)
- [clients/typescript/agentic-sandbox-client/src/__tests__/tunnel.test.ts](clients/typescript/agentic-sandbox-client/src/__tests__/tunnel.test.ts)
- [clients/typescript/agentic-sandbox-client/src/_proto/README.md](clients/typescript/agentic-sandbox-client/src/_proto/README.md)
- [clients/typescript/agentic-sandbox-client/src/_proto/process/v1/process_pb.ts](clients/typescript/agentic-sandbox-client/src/_proto/process/v1/process_pb.ts)
- [clients/typescript/agentic-sandbox-client/src/commands.ts](clients/typescript/agentic-sandbox-client/src/commands.ts)
- [clients/typescript/agentic-sandbox-client/src/connection.ts](clients/typescript/agentic-sandbox-client/src/connection.ts)
- [clients/typescript/agentic-sandbox-client/src/constants.ts](clients/typescript/agentic-sandbox-client/src/constants.ts)
- [clients/typescript/agentic-sandbox-client/src/index.ts](clients/typescript/agentic-sandbox-client/src/index.ts)
- [clients/typescript/agentic-sandbox-client/src/process.ts](clients/typescript/agentic-sandbox-client/src/process.ts)
- [clients/typescript/agentic-sandbox-client/src/sandbox-client.ts](clients/typescript/agentic-sandbox-client/src/sandbox-client.ts)
- [clients/typescript/agentic-sandbox-client/src/sandbox.ts](clients/typescript/agentic-sandbox-client/src/sandbox.ts)
- [clients/typescript/agentic-sandbox-client/src/tunnel.ts](clients/typescript/agentic-sandbox-client/src/tunnel.ts)
- [clients/typescript/agentic-sandbox-client/src/types.ts](clients/typescript/agentic-sandbox-client/src/types.ts)
- [clients/typescript/agentic-sandbox-client/tsconfig.json](clients/typescript/agentic-sandbox-client/tsconfig.json)
- [packages/sandboxd/spec/buf.gen.typescript.yaml](packages/sandboxd/spec/buf.gen.typescript.yaml)
- [packages/sandboxd/spec/generate.go](packages/sandboxd/spec/generate.go)
- [test/e2e/clients/typescript/framework/context.ts](test/e2e/clients/typescript/framework/context.ts)
- [test/e2e/clients/typescript/framework/predicates.ts](test/e2e/clients/typescript/framework/predicates.ts)
- [test/e2e/clients/typescript/package-lock.json](test/e2e/clients/typescript/package-lock.json)
- [test/e2e/clients/typescript/package.json](test/e2e/clients/typescript/package.json)
- [test/e2e/clients/typescript/test-e2e-typescript-sdk.test.ts](test/e2e/clients/typescript/test-e2e-typescript-sdk.test.ts)

</details>



## Purpose and Scope
This page covers the TypeScript client library located under `clients/typescript/agentic-sandbox-client`. It details the package layout, build configuration, exported `Sandbox` and `SandboxClient` APIs, connectivity options (`port-forward`, `in-cluster-service`, `in-cluster-pod-ip`), constant definitions, exception hierarchies, the OpenTelemetry trace manager implementation, Biome linting and formatting rules, Vitest unit test suites, and how the SDK is validated via the TypeScript end-to-end (E2E) pipeline.

Sources: [clients/typescript/agentic-sandbox-client/package.json:1-95](), [clients/typescript/agentic-sandbox-client/README.md:1-180]()

---

## 1. Package Layout and Build System
The TypeScript SDK package is structured around a modern Node.js module layout using ECMAScript modules (`"type": "module"`) [clients/typescript/agentic-sandbox-client/package.json:6](), requiring Node.js `>=22.0.0` as specified in `clients/typescript/agentic-sandbox-client/package.json` [clients/typescript/agentic-sandbox-client/package.json:8](). TypeScript definitions and dependencies (principally `@kubernetes/client-node` and `ws`) are managed via npm [clients/typescript/agentic-sandbox-client/package.json:46-49](). The build system uses `tsc` via standard npm scripts to compile sources into the `dist/` directory, while `package.json` marks the package as `"private": true` to prevent accidental public registry publication [clients/typescript/agentic-sandbox-client/package.json:3]().

Diagram 1: Package Structure and Build Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    Root["TypeScriptClientRoot"] --> Pkg["clients/typescript/agentic-sandbox-client/package.json"]
    Root --> Biome["clients/typescript/agentic-sandbox-client/biome.json"]
    Root --> Src["clients/typescript/agentic-sandbox-client/src/"]
    Src --> Index["clients/typescript/agentic-sandbox-client/src/index.ts"]
    Src --> Client["clients/typescript/agentic-sandbox-client/src/sandbox-client.ts"]
    Src --> SB["clients/typescript/agentic-sandbox-client/src/sandbox.ts"]
    Src --> Conn["clients/typescript/agentic-sandbox-client/src/connection.ts"]
    Src --> Exc["clients/typescript/agentic-sandbox-client/src/exceptions.ts"]
    Src --> Const["clients/typescript/agentic-sandbox-client/src/constants.ts"]
    Src --> TM["clients/typescript/agentic-sandbox-client/src/trace-manager.ts"]
    Pkg --> Build["npm run build"]
    Build --> Dist["dist/index.js"]
```
Sources: [clients/typescript/agentic-sandbox-client/package.json:1-34](), [clients/typescript/agentic-sandbox-client/src/index.ts:1-61](), [clients/typescript/agentic-sandbox-client/README.md:1-36]()

---

## 2. Core APIs: `SandboxClient` and `Sandbox`
The SDK exposes two primary programming abstractions exported from `clients/typescript/agentic-sandbox-client/src/index.ts`:
- **`SandboxClient`**: Implemented in `clients/typescript/agentic-sandbox-client/src/sandbox-client.ts`, this class configures Kubernetes cluster connections via `@kubernetes/client-node` [clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-client.test.ts:35-61]() and provides methods like `createSandbox()` to provision a `SandboxClaim`, watch it to readiness, and return a managed `Sandbox` instance [clients/typescript/agentic-sandbox-client/src/sandbox-client.ts:202-202]().
- **`Sandbox`**: Implemented in `clients/typescript/agentic-sandbox-client/src/sandbox.ts`, this class represents an active sandbox handle. It exposes identity getters and runtime facades for commands (`sandbox.commands.run()`, `sandbox.commands.start()`) and files (`sandbox.files.read()`, `sandbox.files.write()`, `sandbox.files.list()`, etc.) [clients/typescript/agentic-sandbox-client/README.md:5-36]().

### Connectivity Strategies
`sandboxd.connectivity` selects how the SDK reaches `sandboxd`:
- `"port-forward"` (default): WebSocket port-forward brokered by the apiserver [clients/typescript/agentic-sandbox-client/src/types.ts:114-118]() via `PortForwardStrategy` [clients/typescript/agentic-sandbox-client/src/connection.ts:88-123]().
- `"in-cluster-service"`: Dials the Sandbox's headless Service by DNS name (`status.serviceFQDN`) via `InClusterStrategy` [clients/typescript/agentic-sandbox-client/src/connection.ts:132-162]().
- `"in-cluster-pod-ip"`: Dials the pod IP (`status.podIPs`) [clients/typescript/agentic-sandbox-client/src/types.ts:105-108]() directly.

Diagram 2: API Invocation and Execution Data Flow (Natural Language to Code Entity Space)
```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant SC as "SandboxClient"
    participant K8s as "CustomObjectsApi"
    participant SB as "Sandbox"
    participant SBD as "sandboxd"
    User->>SC: "createSandbox(templateName, namespace)"
    SC->>K8s: "createNamespacedCustomObject(SandboxClaim)"
    K8s-->>SC: "ClaimCreated"
    SC->>K8s: "Watch SandboxClaim & Sandbox Ready"
    K8s-->>SC: "Sandbox Ready"
    SC-->>User: "Sandbox"
    User->>SB: "commands.run(cmd, args)"
    SB->>SBD: "Execute (REST/gRPC via strategy)"
    SBD-->>SB: "ExecutionResult"
    SB-->>User: "Result"
    User->>SB: "close()"
    SB->>K8s: "deleteNamespacedCustomObject(SandboxClaim)"
    K8s-->>SB: "Deleted"
    SB-->>User: "Closed"
```
Sources: [clients/typescript/agentic-sandbox-client/src/sandbox.ts:1-218](), [clients/typescript/agentic-sandbox-client/src/sandbox-client.ts:1-200](), [clients/typescript/agentic-sandbox-client/src/connection.ts:1-162](), [clients/typescript/agentic-sandbox-client/README.md:5-36]()

---

## 3. Constants, Exceptions, and Trace Manager
The SDK integrates configuration constants, a robust exception hierarchy, and an OpenTelemetry trace manager:
- **Constants**: Defined in `clients/typescript/agentic-sandbox-client/src/constants.ts`, including CRD API groups (`CLAIM_API_GROUP`, `SANDBOX_API_GROUP`), resource versions (`CLAIM_API_VERSION`), plural names (`CLAIM_PLURAL_NAME`, `SANDBOX_PLURAL_NAME`), default ports, size limits (`DEFAULT_MAX_DOWNLOAD_SIZE`, `DEFAULT_MAX_COMMAND_OUTPUT_SIZE`), cleanup timeouts (`CLEANUP_TIMEOUT_MS`), and terminal claim ready reasons (`TERMINAL_CLAIM_READY_REASONS`) [clients/typescript/agentic-sandbox-client/src/constants.ts:15-108]().
- **Exceptions**: Defined in `clients/typescript/agentic-sandbox-client/src/exceptions.ts`, establishing a structured inheritance tree rooted at `SandboxError` [clients/typescript/agentic-sandbox-client/src/exceptions.ts:15-23](). Specialized error types include `SandboxNotFoundError`, `SandboxMetadataError`, `SandboxTimeoutError`, `SandboxTemplateNotFoundError`, `SandboxWarmPoolNotFoundError`, `SandboxClaimFailedError`, `SandboxConnectionError`, and `SandboxdApiError` [clients/typescript/agentic-sandbox-client/src/index.ts:16-31](). Helper utilities `isK8s404` and `isK8s409` inspect Kubernetes API responses for conflict and not-found statuses [clients/typescript/agentic-sandbox-client/src/exceptions.ts:60-82]().
- **Trace Manager**: Implemented in `clients/typescript/agentic-sandbox-client/src/trace-manager.ts`, providing OpenTelemetry tracing integration, `TracerManager`, context-propagating `withSpan` wrappers, and fallback behaviors when tracing providers are absent [clients/typescript/agentic-sandbox-client/src/sandbox-client.ts:49-55]().

Sources: [clients/typescript/agentic-sandbox-client/src/constants.ts:15-108](), [clients/typescript/agentic-sandbox-client/src/exceptions.ts:15-82](), [clients/typescript/agentic-sandbox-client/src/index.ts:16-31]()

---

## 4. Code Quality, Biome, and Unit Testing
Code style, formatting, and linting rules are strictly enforced using Biome via `clients/typescript/agentic-sandbox-client/biome.json` [clients/typescript/agentic-sandbox-client/package.json:36](). The package.json scripts (`lint`, `format`, `check`, `typecheck`) provide developer tooling for static verification [clients/typescript/agentic-sandbox-client/package.json:21-34](). Unit testing is executed using Vitest across dedicated test suites:
- `clients/typescript/agentic-sandbox-client/src/__tests__/sandbox.test.ts`: Verifies sandbox state flags, timeout handling, and cleanup logic.
- `clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-client.test.ts`: Validates client instantiation options, constructor argument validation, and the full `createSandbox()` provisioning workflow [clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-client.test.ts:129-206]().
- `clients/typescript/agentic-sandbox-client/src/__tests__/tunnel.test.ts`: Tests `PodTunnel` framing, backpressure, and apiserver port-forward interaction [clients/typescript/agentic-sandbox-client/src/__tests__/tunnel.test.ts:188-202]().

Sources: [clients/typescript/agentic-sandbox-client/package.json:21-34](), [clients/typescript/agentic-sandbox-client/src/__tests__/sandbox-client.test.ts:129-206](), [clients/typescript/agentic-sandbox-client/src/__tests__/tunnel.test.ts:188-202]()

---

## 5. E2E Validation and Test Path
The TypeScript SDK is validated end-to-end within kubernetes test clusters. Dependency resolution and workspace linking are configured under `test/e2e/clients/typescript/package-lock.json`, where `agentic-sandbox-client` is consumed locally as a file dependency (`file:../../../../clients/typescript/agentic-sandbox-client`) [test/e2e/clients/typescript/package-lock.json:8-10](). Test automation scripts invoke Vitest to run integration suites against real cluster control planes, emitting structured reports for CI pipelines. The main E2E test file is `test/e2e/clients/typescript/test-e2e-typescript-sdk.test.ts`.

Sources: [test/e2e/clients/typescript/package-lock.json:8-10](), [test/e2e/clients/typescript/test-e2e-typescript-sdk.test.ts:1-1]()

---

# Page: OpenAI Agents SDK Integration

# OpenAI Agents SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/integrations/openai/README.md](clients/integrations/openai/README.md)
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/__init__.py](clients/integrations/openai/src/openai_agents_k8s_sandbox/__init__.py)
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py](clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py)
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py](clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py)
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py](clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py)
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py](clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py)
- [clients/integrations/openai/tests/conftest.py](clients/integrations/openai/tests/conftest.py)
- [clients/integrations/openai/tests/fake_k8s.py](clients/integrations/openai/tests/fake_k8s.py)
- [clients/integrations/openai/tests/support.py](clients/integrations/openai/tests/support.py)
- [clients/integrations/openai/tests/test_exposed_ports.py](clients/integrations/openai/tests/test_exposed_ports.py)
- [clients/integrations/openai/tests/test_resume_options.py](clients/integrations/openai/tests/test_resume_options.py)

</details>



This page details the integration of the Kubernetes Agent Sandbox with the OpenAI Agents SDK, enabling the execution of `SandboxAgent` workloads within sandboxed Kubernetes environments. This integration is provided as an out-of-tree sandbox provider, packaged as `openai-agents-k8s-sandbox`. It focuses on the `clients/integrations/openai` directory, covering the session, client, options, and transport mechanisms for running OpenAI Agents tool calls, including how exposed ports are handled and the `fake_k8s` test harness.

Sources:
- [clients/integrations/openai/README.md:1-5]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/__init__.py:15-19]()

## Package Structure and Purpose

The `openai-agents-k8s-sandbox` package provides the necessary components to bridge the OpenAI Agents SDK with the Kubernetes Agent Sandbox. It registers specific options and session-state discriminators with the SDK's registries, allowing for the round-tripping of persisted sessions.

The core components include:
*   `K8sSandboxClient`: The client implementation for creating, deleting, and resuming sandbox sessions defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py`.
*   `K8sSandboxSession`: The session implementation that interacts with the Kubernetes sandbox pod defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py`.
*   `K8sSandboxClientOptions`: Configuration options for the client defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py`.
*   `K8sSandboxSessionState`: State information for a sandbox session, enabling reattachment defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py`.
*   `K8sHttpTransport`: The transport layer responsible for communication with the in-pod sandbox server defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py`.

Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/__init__.py:15-19]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/__init__.py:21-33]()

## Usage with OpenAI Agents SDK

To use the Kubernetes Agent Sandbox as a provider for the OpenAI Agents SDK, the agent definition remains unchanged. The primary modification is in the `RunConfig`, where `K8sSandboxClient` and `K8sSandboxClientOptions` are specified.

```python
from agents import Runner
from agents.run import RunConfig
from agents.sandbox import SandboxRunConfig
from k8s_agent_sandbox.async_sandbox_client import AsyncSandboxClient
from k8s_agent_sandbox.models import SandboxInClusterConnectionConfig

from openai_agents_k8s_sandbox import K8sSandboxClient, K8sSandboxClientOptions

sandbox_client = AsyncSandboxClient(
    connection_config=SandboxInClusterConnectionConfig(),
    cleanup=False,  # see "Lifecycle ownership" below
)

run_config = RunConfig(
    sandbox=SandboxRunConfig(
        client=K8sSandboxClient(sandbox_client),
        options=K8sSandboxClientOptions(
            warm_pool="python-sandbox-pool",
            namespace="agents",
            shutdown_after_seconds=3600,
        ),
    ),
)

result = await Runner.run(agent, "summarize the repo", run_config=run_config)
```

The `AsyncSandboxClient` from `k8s-agent-sandbox` is configured with a `SandboxInClusterConnectionConfig` for in-cluster connectivity. It's crucial to set `cleanup=False` on the `AsyncSandboxClient` to prevent the `atexit` hook from deleting sandboxes that might be resumed by a later process. Instead, `shutdown_after_seconds` in `K8sSandboxClientOptions` acts as a leak backstop.

Sources:
- [clients/integrations/openai/README.md:14-42]()
- [clients/integrations/openai/README.md:90-92]()

### Cluster Prerequisites

For the integration to function correctly, the Kubernetes cluster must meet certain prerequisites:
*   The Agent Sandbox controller and extensions must be installed.
*   A `SandboxTemplate` and a `SandboxWarmPool` are required, configured with an image that runs the in-pod sandbox server on port 8888 (e.g., `python-runtime-sandbox`). A standard `python:3.14-slim` image will not suffice.
*   The image needs a POSIX shell, `tar`, and `base64` available on `PATH`, along with a writable workspace root.
*   For `manifest` `users`/`groups` functionality, `sudo` must be present in the image, as the SDK prefixes `sudo -u` for non-default user execution.

Sources:
- [clients/integrations/openai/README.md:47-54]()

## Core Components and Data Flow

### K8sSandboxClient

The `K8sSandboxClient` defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py` [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:38-49]() is the primary interface for managing Kubernetes Agent Sandbox sessions. It extends `BaseSandboxClient` [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:38]() and orchestrates the creation, deletion, and resumption of sandbox instances.

#### `create` Method
The `create` method [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:66-97]() provisions a new sandbox. It takes a `Manifest` and `K8sSandboxClientOptions` to configure the sandbox. It calls `_create_sandbox` to interact with the underlying `k8s_agent_sandbox` client to create a sandbox claim. A `K8sSandboxSessionState` is then constructed, encapsulating the session's configuration and state, including `warm_pool`, `namespace`, `exposed_ports`, and `shutdown_after_seconds`.

#### `delete` Method
The `delete` method [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:99-131]() handles the termination of a sandbox session. It first attempts to shut down the inner `K8sSandboxSession` and then calls `terminate()` on the underlying `k8s_agent_sandbox` client to delete the `SandboxClaim`, which cascades to the pod and PVC.

#### `resume` Method
The `resume` method [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:133-157]() allows reattaching to an existing sandbox session. It takes a `K8sSandboxSessionState` and attempts to reattach to the corresponding sandbox using `_reattach`. If the claim is no longer available (e.g., due to TTL expiry), it provisions a replacement sandbox and updates the session state accordingly. This ensures that options like `shutdown_after_seconds`, `sandbox_ready_timeout`, and labels are preserved on the replacement sandbox [clients/integrations/openai/tests/test_resume_options.py:60-70](). It also handles the `exposed_port_host` correctly, either preserving a pinned host or refreshing a derived one to the new sandbox's DNS name [clients/integrations/openai/tests/test_resume_options.py:97-134](). If an unexpected API error occurs during reattachment, it raises the error rather than silently replacing the sandbox, preventing the original live pod from being orphaned [clients/integrations/openai/tests/test_resume_options.py:153-170]().

#### `deserialize_session_state` Method
This method [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:159-160]() is responsible for deserializing a dictionary payload into a `K8sSandboxSessionState` object, enabling the persistence and retrieval of session states. It is designed to be backward compatible, allowing payloads from older versions missing newer keys to still load correctly [clients/integrations/openai/tests/test_resume_options.py:174-197]().

Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:38-160]()
- [clients/integrations/openai/tests/test_resume_options.py:60-70]()
- [clients/integrations/openai/tests/test_resume_options.py:97-134]()
- [clients/integrations/openai/tests/test_resume_options.py:153-170]()
- [clients/integrations/openai/tests/test_resume_options.py:174-197]()

### K8sSandboxSession

The `K8sSandboxSession` defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py` [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:58-60]() implements the `BaseSandboxSession` interface, providing the core functionality for interacting with the sandboxed environment. It relies on a `SandboxTransport` to perform actual communication with the Kubernetes pod.

#### Key Methods
*   `_exec_internal`: Executes commands inside the sandbox using the `_transport.exec_command` method [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:94-100]().
*   `running`: Checks if the sandbox is ready by querying `_transport.is_ready()` [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:102-103]().
*   `_resolve_exposed_port`: Determines the endpoint for an exposed port. It uses the sandbox's stable in-cluster DNS name (`{sandbox}.{ns}.svc.cluster.local`) unless an explicit `exposed_port_host` is provided [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:105-116]().
*   `read` and `write`: Handles file I/O operations. These methods can use either HTTP-based file transfer (`_transport.read_file`, `_transport.write_file`) or fall back to `exec`-based transfer (base64 encoding over `exec`) if configured or if HTTP transfer fails [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:120-166]().

Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:15-175]()

### K8sSandboxClientOptions and K8sSandboxSessionState

These Pydantic models defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py` define the configuration and state for the Kubernetes Agent Sandbox integration.

#### `K8sSandboxClientOptions`
This class [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py:40-77]() specifies per-run settings, including `warm_pool`, `namespace`, `sandbox_ready_timeout`, `shutdown_after_seconds`, `exposed_ports`, `exposed_port_host`, `labels`, `pod_labels`, `file_transfer`, `read_fallback`, and `exec_timeout_default_s`.

#### `K8sSandboxSessionState`
This class [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py:80-107]() captures the state required to reattach to a sandbox, including `claim_name`, `sandbox_id`, `namespace`, and configuration parameters.

Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py:15-107]()

### K8sHttpTransport

The `K8sHttpTransport` defined in `clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py` [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:67-79]() acts as the transport layer, abstracting communication with the in-pod sandbox server. It implements the `SandboxTransport` protocol [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:53-64]().

It handles `exec_command` by joining the `argv` list into a single command string using `shlex.join` for the in-pod API, which then reconstructs the `argv` [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:85-91](). For file operations, it uses the `_sandbox.files.read` and `_sandbox.files.write` methods, but can fall back to `exec`-based transfer (base64 encoding) if `file_transfer` is set to `"exec"` [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:93-120](). The `is_ready` method checks the sandbox status by calling `_sandbox.status()` [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:122-126]().

Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:15-126]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:85-91]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:93-120]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:122-126]()

### Diagram: OpenAI Agents SDK Integration Overview (Code Space Bridge)

```mermaid
graph TD
    OpenAI_Runner["Runner.run"] --> Sandbox_Config["SandboxRunConfig"]
    Sandbox_Config --> K8sClient["K8sSandboxClient (client.py)"]
    K8sClient --> ClientOptions["K8sSandboxClientOptions (options.py)"]
    
    subgraph "openai_agents_k8s_sandbox"
        K8sClient --> AsyncClient["AsyncSandboxClient"]
        K8sClient --> SessionClass["K8sSandboxSession (session.py)"]
        SessionClass --> TransportClass["K8sHttpTransport (transport.py)"]
        SessionClass --> SessionState["K8sSandboxSessionState (options.py)"]
    end

    TransportClass --> InPodServer["In-pod Sandbox Server"]
    InPodServer --> ClaimCR["SandboxClaim CR"]
    InPodServer --> PodRes["Sandbox Pod"]
    InPodServer --> PoolCR["SandboxWarmPool CR"]
```
Sources:
- [clients/integrations/openai/README.md:14-42]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/client.py:38-160]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:15-72]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:67-79]()

### Diagram: K8sSandboxSession Data Flow

```mermaid
graph TD
    AgentTool["Agent Tool Call"] --> SessionInstance["K8sSandboxSession"]

    SessionInstance --> ExecInternal["K8sSandboxSession._exec_internal"]
    SessionInstance --> ReadFile["K8sSandboxSession.read"]
    SessionInstance --> WriteFile["K8sSandboxSession.write"]
    SessionInstance --> ResolvePort["K8sSandboxSession._resolve_exposed_port"]

    ExecInternal --> TransportExec["K8sHttpTransport.exec_command"]
    ReadFile --> TransportRead["K8sHttpTransport.read_file"]
    WriteFile --> TransportWrite["K8sHttpTransport.write_file"]

    TransportExec --> AsyncRun["AsyncSandboxClient.commands.run"]
    TransportRead --> AsyncRead["AsyncSandboxClient.files.read"]
    TransportWrite --> AsyncWrite["AsyncSandboxClient.files.write"]

    AsyncRun --> PodServerExec["In-pod Server (execute)"]
    AsyncRead --> PodServerRead["In-pod Server (download)"]
    AsyncWrite --> PodServerWrite["In-pod Server (upload)"]

    ReadFile --> ReadExec["K8sSandboxSession._read_via_exec"]
    WriteFile --> WriteExec["K8sSandboxSession._write_via_exec"]
    ReadExec --> TransportExec
    WriteExec --> TransportExec

    ResolvePort --> SessionStateHost["K8sSandboxSessionState.exposed_port_host"]
```
Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:94-166]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:85-120]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py:56-60]()

## Exposed Ports

The `K8sSandboxSession._resolve_exposed_port` method [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:105-116]() is responsible for determining the network endpoint for a port exposed by the sandbox. Unlike Docker, where host-side port remapping occurs, in Kubernetes Agent Sandbox, the container port *is* the published port. The key is resolving the correct host.

By default, the host resolves to the sandbox's stable in-cluster DNS name, which follows the pattern `{sandbox_id}.{namespace}.svc.cluster.local` [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:114-116](). This DNS name is only reachable from within the Kubernetes cluster.

Users can override this behavior by specifying `exposed_port_host` in `K8sSandboxClientOptions` [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py:56-60](). If provided, this explicit host will be used instead of the derived in-cluster DNS name.

If no `exposed_port_host` is configured and the `K8sSandboxSessionState.exposed_port_host` is `None`, attempting to resolve an exposed port will raise an `ExposedPortUnavailableError` with the reason `"backend_unavailable"` [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:106-113](). Similarly, requesting a port that was not explicitly configured in `exposed_ports` will result in an `ExposedPortUnavailableError` with the reason `"not_configured"` [clients/integrations/openai/tests/test_exposed_ports.py:73-77]().

Sources:
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/session.py:105-116]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/options.py:56-60]()
- [clients/integrations/openai/tests/test_exposed_ports.py:34-47]()
- [clients/integrations/openai/tests/test_exposed_ports.py:73-77]()

## `fake_k8s` Test Harness

The `clients/integrations/openai/tests/fake_k8s.py` module [clients/integrations/openai/tests/fake_k8s.py:15-38]() provides an in-process stand-in for the `k8s_agent_sandbox`'s async client. This fake client allows testing the `K8sHttpTransport` and `K8sSandboxSession` code without requiring a live Kubernetes cluster. It simulates the behavior of the in-pod sandbox server by backing its operations (`commands.run`, `files.read`/`files.write`, `status()`, and client create/get/delete) with the local machine's filesystem and process execution.

### Fidelity Choices
The `fake_k8s` implementation makes deliberate fidelity choices to accurately model the real sandbox environment:
*   `commands.run` [clients/integrations/openai/tests/fake_k8s.py:57-89]() takes a command string, `shlex.split`s it, and executes the argv directly without a shell, mirroring the in-pod server's behavior.
*   `max_command_chars` [clients/integrations/openai/tests/fake_k8s.py:160-161]() models `MAX_ARG_STRLEN` (128 KiB), which is a kernel limit on a single `execve` argument, explaining why base64 payloads must be chunked. This is further supported by `_EXEC_CHUNK_CHARS` in `clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py` [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:49]() which defines the chunk size for base64 payloads.
*   `ExecutionResult` carries `str` for `stdout`/`stderr`, reflecting the lossiness of the JSON `execute` endpoint.
*   `files.write` [clients/integrations/openai/tests/fake_k8s.py:106-125]() does not implicitly create parent directories, ensuring that providers that forget to `mkdir` first fail as they would against a real server.
*   Failure injection mechanisms (`fail_file_reads`, `fail_file_writes`, `fail_commands_matching`, `fail_get_sandbox`, `status_value`) are included to deterministically drive error-mapping paths in tests [clients/integrations/openai/tests/fake_k8s.py:143-164]().

The `conftest.py` [clients/integrations/openai/tests/conftest.py:27-35]() sets up fixtures for `fake_client` and `client` (an instance of `K8sSandboxClient` initialized with `fake_client`), and a `workspace` directory for tests.

Sources:
- [clients/integrations/openai/tests/fake_k8s.py:15-38]()
- [clients/integrations/openai/tests/fake_k8s.py:57-89]()
- [clients/integrations/openai/tests/fake_k8s.py:106-125]()
- [clients/integrations/openai/tests/conftest.py:27-35]()
- [clients/integrations/openai/src/openai_agents_k8s_sandbox/transport.py:49]()

### Diagram: `fake_k8s` Test Harness (Code Space Bridge)

```mermaid
graph TD
    TestRunner["pytest (conftest.py)"] --> FakeClientFixture["fake_client (FakeAsyncSandboxClient)"]
    FakeClientFixture --> AgentClient["client (K8sSandboxClient)"]
    
    subgraph "openai_agents_k8s_sandbox"
        AgentClient --> ClientMethods["K8sSandboxClient.create/delete/resume"]
        ClientMethods --> SessionObj["K8sSandboxSession"]
        SessionObj --> TransportObj["K8sHttpTransport"]
    end

    subgraph "fake_k8s.py"
        FakeClientFixture --> SandboxCreate["FakeAsyncSandboxClient.create_sandbox"]
        FakeClientFixture --> SandboxGet["FakeAsyncSandboxClient.get_sandbox"]
        FakeClientFixture --> SandboxDel["FakeAsyncSandboxClient.delete_sandbox"]
        SandboxObj["FakeAsyncSandbox"] --> CmdRun["FakeCommands.run"]
        SandboxObj --> FileRead["FakeFilesystem.read"]
        SandboxObj --> FileWrite["FakeFilesystem.write"]
    end

    CmdRun --> LocalSubprocess["asyncio.create_subprocess_exec"]
    FileRead --> LocalRead["Path.read_bytes"]
    FileWrite --> LocalWrite["Path.write_bytes"]
```
Sources:
- [clients/integrations/openai/tests/fake_k8s.py:15-38]()
- [clients/integrations/openai/tests/fake_k8s.py:57-89]()
- [clients/integrations/openai/tests/fake_k8s.py:106-125]()
- [clients/integrations/openai/tests/conftest.py:27-35]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [OWNERS](OWNERS)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [SECURITY_CONTACTS](SECURITY_CONTACTS)
- [code-of-conduct.md](code-of-conduct.md)

</details>



The purpose of this page is to provide a high-level overview of the `agent-sandbox` security model, which enforces a "Secure-by-Default" execution environment for untrusted workloads such as LLM-generated scripts or interactive agent sessions [docs/security/threat_model.md:58-60](). The architecture relies on multi-tenant network isolation, secure container runtimes, and cluster-level admission guardrails managed by the core controller and extension controllers [docs/security/threat_model.md:8-12]().

This is a parent page. For deep technical details, implementation mechanics, and advanced rules, please refer to the child pages:
- [Network Policy Management](#5.1) — Managed vs Unmanaged NetworkPolicy modes, Secure Default rules, DNS isolation, KRO composition, Cilium egress allowlisting.
- [Admission Policies and Guardrails](#5.2) — Validating Admission Policies for gVisor/host namespaces, Gatekeeper, Policy Controller, Kyverno, command governance, mutating webhook example.

---

## Threat Model and Trust Boundaries

The `agent-sandbox` security model treats workloads as potentially untrusted and malicious [docs/security/threat_model.md:58-60](). The system defines strict trust boundaries to prevent container escapes, cross-tenant lateral movement, and unauthorized access to control plane components or cloud metadata endpoints [docs/security/threat_model.md:48-55]().

The primary trust boundaries include:
1. **System Control Plane to Workloads**: Trusted controllers (`SandboxTemplateReconciler`, `SandboxWarmPoolReconciler`) versus untrusted ephemeral sandbox pods [docs/security/threat_model.md:48-52]()
2. **Cross-Tenant Isolation**: Workloads belonging to different tenants must be completely isolated from each other using network policies and secure runtimes [docs/security/threat_model.md:52-53]()
3. **Workload to Host/Node**: Untrusted code must not escape the container or compromise the underlying node kernel [docs/security/threat_model.md:53-54]()

**Figure 1: Security Entity Mapping and Code Entities**
```mermaid
graph TD
    subgraph Admission_Layer_Global ["Admission Layer Global"]
        VAP["ValidatingAdmissionPolicy"]
        VAB["ValidatingAdmissionPolicyBinding"]
    end

    subgraph Control_Plane_Extensions ["extensions/controllers/sandboxtemplate_controller.go"]
        STR["SandboxTemplateReconciler"]
        SWPR["SandboxWarmPoolReconciler"]
        NP["NetworkPolicy"]
    end

    subgraph Data_Plane_Pod_Boundary ["Pod Security Boundary"]
        POD["Pod"]
        GVISOR["gVisorRuntimeClass"]
        SA["ServiceAccountToken"]
        DNS["DNSIsolation"]
    end

    VAP -->|"Validates_CEL"| POD
    STR -->|"buildDefaultNetworkPolicySpec"| NP
    NP -->|"Isolates"| POD
    POD -->|"runtimeClassName"| GVISOR
    POD -->|"automountServiceAccountToken"| SA
    SWPR -->|"Adopts"| POD
```
Sources: [extensions/controllers/sandboxtemplate_controller.go:38-44](), [docs/security/threat_model.md:33-46]()

Sources: [docs/security/threat_model.md:48-55]()

---

## Network Policy Management

Network isolation is managed centrally via `SandboxTemplate` resources and reconciled by the `SandboxTemplateReconciler` [docs/security/threat_model.md:64-66](). The system enforces a template-level shared network policy model to guarantee uniform isolation across derived sandboxes.

In `Managed` mode (the default), the controller ensures a secure `NetworkPolicy` is active by executing `buildDefaultNetworkPolicySpec` to deny internal cluster traffic while allowing public egress [extensions/controllers/sandboxtemplate_controller.go:79-107](). In `Unmanaged` mode, the controller relinquishes network policy ownership to external tools like Cilium or KRO [extensions/controllers/sandboxtemplate_controller.go:85-102](). Additionally, framework compositions using tools like KRO (`ResourceGraphDefinition`) can declaratively assemble sandboxes, services, and network policies together [examples/composing-sandbox-nw-policies/rgd.yaml:1-35]().

For details on Managed vs Unmanaged modes, Secure Default egress/ingress rules, DNS isolation, and Cilium-based per-identity egress allowlisting, see [Network Policy Management](#5.1).

Sources: [extensions/controllers/sandboxtemplate_controller.go:79-230](), [docs/security/threat_model.md:64-66](), [examples/composing-sandbox-nw-policies/rgd.yaml:1-35]()

---

## Admission Policies and Guardrails

To protect the cluster against misconfiguration and privilege escalation, `agent-sandbox` relies on Kubernetes Validating Admission Policies (VAP) defined in manifests such as `secure-sandbox-policy.yaml`, mutating webhooks, and controller-level guardrails [docs/security/threat_model.md:66-67](), [examples/policy/vap/secure-sandbox-policy.yaml:1-25](). These guardrails enforce strict defaults such as disabling `hostNetwork`, `hostPID`, and automatic service account token mounting, while mandating secure runtimes like `gVisor` via `RuntimeClass` [docs/security/threat_model.md:64-66](), [examples/policy/vap/secure-sandbox-policy.yaml:23-47]().

The `SandboxTemplateReconciler` further protects against label spoofing and privilege escalation by filtering unauthorized system annotations and injecting template hash selectors [extensions/controllers/sandboxtemplate_controller.go:169-189](). Comprehensive integration tests in `policy_test.go` validate these admission restrictions against multiple violation vectors [examples/policy/vap/policy_test.go:41-116]().

**Figure 2: Security Policy Enforcement Flow**
```mermaid
sequenceDiagram
    participant User as "UserClient"
    participant API as "K8sAPIServer"
    participant VAP as "AdmissionController"
    participant STR as "SandboxTemplateReconciler"
    participant Pod as "SandboxPod"

    User->>API: Create Sandbox
    API->>VAP: Validate Admission Policies
    Note over VAP: Check runtimeClassName & hostNetwork
    VAP-->>API: Allow/Deny
    API->>STR: Reconcile SandboxTemplate
    STR->>API: Create NetworkPolicy
    Note over STR: buildDefaultNetworkPolicySpec
    API->>Pod: Enforce ServiceAccountToken & Runtime
```
Sources: [extensions/controllers/sandboxtemplate_controller.go:52-167](), [docs/security/threat_model.md:62-67]()

For details on cluster-level security enforcement using Validating Admission Policies, OPA Gatekeeper, Kyverno policies, command governance, and mutating webhooks, see [Admission Policies and Guardrails](#5.2).

Sources: [docs/security/threat_model.md:62-82](), [extensions/controllers/sandboxtemplate_controller.go:106-122](), [examples/policy/vap/secure-sandbox-policy.yaml:1-142]()

---

# Page: Network Policy Management

# Network Policy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agent-sandbox-rl-network-policy/README.md](examples/agent-sandbox-rl-network-policy/README.md)
- [examples/agent-sandbox-rl-network-policy/manifests/fleet-network-policy.yaml](examples/agent-sandbox-rl-network-policy/manifests/fleet-network-policy.yaml)
- [examples/agent-sandbox-rl-network-policy/scripts/verify.sh](examples/agent-sandbox-rl-network-policy/scripts/verify.sh)
- [examples/agent-sandbox-rl-network-policy/warm_unmanaged.py](examples/agent-sandbox-rl-network-policy/warm_unmanaged.py)
- [examples/chrome-sandbox/.gitignore](examples/chrome-sandbox/.gitignore)
- [examples/chrome-sandbox/README.md](examples/chrome-sandbox/README.md)
- [examples/composing-sandbox-nw-policies/README.md](examples/composing-sandbox-nw-policies/README.md)
- [examples/composing-sandbox-nw-policies/instance.yaml](examples/composing-sandbox-nw-policies/instance.yaml)
- [examples/composing-sandbox-nw-policies/rgd.yaml](examples/composing-sandbox-nw-policies/rgd.yaml)
- [examples/policy/network-policy-management/README.md](examples/policy/network-policy-management/README.md)
- [examples/policy/network-policy-management/dns_poc_walkthrough.md](examples/policy/network-policy-management/dns_poc_walkthrough.md)
- [examples/policy/network-policy-management/nw_diagram.svg](examples/policy/network-policy-management/nw_diagram.svg)
- [examples/policy/vap/README.md](examples/policy/vap/README.md)
- [examples/policy/vap/policy_test.go](examples/policy/vap/policy_test.go)
- [examples/policy/vap/secure-sandbox-binding.yaml](examples/policy/vap/secure-sandbox-binding.yaml)
- [examples/policy/vap/secure-sandbox-policy.yaml](examples/policy/vap/secure-sandbox-policy.yaml)
- [examples/python-sdk-quickstart/README.md](examples/python-sdk-quickstart/README.md)
- [extensions/controllers/sandboxtemplate_controller.go](extensions/controllers/sandboxtemplate_controller.go)
- [extensions/controllers/sandboxtemplate_controller_test.go](extensions/controllers/sandboxtemplate_controller_test.go)
- [k8s/extensions-rbac.generated.yaml](k8s/extensions-rbac.generated.yaml)
- [site/content/docs/getting_started/python-sdk-quickstart/_index.md](site/content/docs/getting_started/python-sdk-quickstart/_index.md)

</details>



This page covers how the `agent-sandbox` extensions layer provides automated lifecycle management for Kubernetes `NetworkPolicy` objects [extensions/controllers/sandboxtemplate_controller.go:38-44](). It details the Managed vs. Unmanaged modes, the Secure Default egress and ingress rules (blocking RFC1918, cloud metadata servers, and internal cluster DNS), DNS isolation, composition with external orchestration tools like KRO, and Cilium-based per-identity egress allowlisting.

---

## Overview and Network Policy Architecture

Network isolation in `agent-sandbox` is managed primarily by the `SandboxTemplateReconciler` [extensions/controllers/sandboxtemplate_controller.go:38-44](). Rather than requiring users to manually create and maintain policies for every individual `SandboxClaim` or `Sandbox`, the controller maintains a single, highly optimized **shared NetworkPolicy** for each `SandboxTemplate` [examples/policy/network-policy-management/README.md:7-9]().

This shared policy is predictably named `<template-name>-network-policy` and is created in the same namespace as the template [extensions/controllers/sandboxtemplate_controller.go:76-77](). It applies precisely to all sandboxes and underlying Pods derived from that template through a deterministic label selector hash [extensions/controllers/sandboxtemplate_controller.go:103-114]().

### Management Modes

The behavior is controlled by the `NetworkPolicyManagement` field in the `SandboxTemplate` spec [extensions/controllers/sandboxtemplate_controller.go:79-82]():

| Mode | Description | Code Reference |
| :--- | :--- | :--- |
| `Managed` | (Default) The controller ensures a `NetworkPolicy` exists. If no custom rules are provided, it applies the **Secure Default** policy. | [extensions/controllers/sandboxtemplate_controller.go:79-82]() |
| `Unmanaged` | The controller skips policy creation and cleans up any existing controller-managed policy, enabling external CNI tools (such as Cilium or KRO) to manage network rules. | [extensions/controllers/sandboxtemplate_controller.go:85-102]() |

Sources: [extensions/controllers/sandboxtemplate_controller.go:38-102](), [examples/policy/network-policy-management/README.md:7-14]()

---

## Secure Default Policy

When a `SandboxTemplate` operates in `Managed` mode without a custom `networkPolicy` definition, the controller invokes `buildDefaultNetworkPolicySpec` to instantiate a strict isolation policy [extensions/controllers/sandboxtemplate_controller.go:106-107]().

### Ingress Rules
Incoming traffic is strictly filtered to permit only the `sandbox-router` gateway [examples/policy/network-policy-management/README.md:44-48](). The policy targets pods possessing the label `app: sandbox-router` inside the `agent-sandbox-system` system namespace [extensions/controllers/sandboxtemplate_controller_test.go:166-168](). This prevents lateral probing from arbitrary cluster workloads, forcing all ingress traffic through the authenticated router.

### Egress Rules
The default egress posture permits public internet access while restricting internal cluster and infrastructure exposure [examples/policy/network-policy-management/README.md:52-67]():
*   **Allowed:** Public Internet (`0.0.0.0/0` and `::/0`) [extensions/controllers/sandboxtemplate_controller_test.go:176-181]().
*   **Blocked (RFC1918):** Private LAN ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) are explicitly excluded to block internal VPC enumeration [examples/policy/network-policy-management/README.md:58]().
*   **Blocked (Cloud Metadata):** Link-local metadata endpoints (`169.254.0.0/16`) are blocked to prevent container credential theft [examples/policy/network-policy-management/README.md:61]().
*   **Blocked (IPv6):** Internal Unique Local Addresses (`fc00::/7`) and Link-Local blocks (`fe80::/10`) are blocked [examples/policy/network-policy-management/README.md:59-60]().
*   **DNS Isolation:** Restricting private IP ranges inherently blocks internal cluster CoreDNS services from standard socket connections [examples/policy/network-policy-management/README.md:66-67]().

### DNS Protection and Overrides
Under the Secure-by-Default posture, the controller overrides the Pod's DNS configuration to use public external resolvers (such as Google or Cloudflare) if `dnsPolicy` is unset (empty string), preventing internal cluster DNS enumeration [examples/policy/network-policy-management/README.md:25-27](). If a user explicitly specifies `dnsPolicy: ClusterFirst`, this automatic override is skipped [examples/policy/network-policy-management/README.md:26-27]().

Sources: [extensions/controllers/sandboxtemplate_controller.go:105-122](), [examples/policy/network-policy-management/README.md:40-67](), [extensions/controllers/sandboxtemplate_controller_test.go:151-185]()

---

## Reconciliation Implementation and Data Flow

The `SandboxTemplateReconciler` runs a state-driven reconciliation loop [extensions/controllers/sandboxtemplate_controller.go:52-167](). It computes a cryptographic hash of the template name using `SandboxTemplateRefHash` [extensions/controllers/sandboxtemplate_controller.go:174](), injects it as a label on the sandbox pods, and uses `equality.Semantic.DeepEqual` to verify whether the existing `NetworkPolicy` spec matches the desired state [extensions/controllers/sandboxtemplate_controller.go:133-135]().

### Diagram: SandboxTemplateReconciler Flow to Code Entities

```mermaid
graph TD
    Start([ReconcileRequest]) --> Fetch["r.GetSandboxTemplate"]
    Fetch --> ModeCheck{NetworkPolicyManagement}
    
    ModeCheck -- "Unmanaged" --> DeleteNP["r.DeleteExistingNetworkPolicy"]
    DeleteNP --> EndSuccess([ReturnSuccess])
    
    ModeCheck -- "Managed" --> BuildSpec["buildDefaultNetworkPolicySpec / Custom Spec"]
    BuildSpec --> HashLabel["ensureTemplateRefHashLabel (SandboxTemplateRefHash)"]
    HashLabel --> GetNP["r.GetExistingNetworkPolicy"]
    
    GetNP -- "NotFound" --> CreateNP["r.CreateNetworkPolicy & SetControllerReference"]
    GetNP -- "Exists" --> DiffCheck{"equality.Semantic.DeepEqual"}
    
    DiffCheck -- "Drift Detected" --> UpdateNP["r.UpdateExistingNetworkPolicy"]
    DiffCheck -- "No Drift" --> EndSuccess
    
    CreateNP --> EndSuccess
    UpdateNP --> EndSuccess

    subgraph CodeEntitySpace["Code Entity Space"]
        STR["SandboxTemplateReconciler"]
        BDNP["buildDefaultNetworkPolicySpec"]
        STRH["SandboxTemplateRefHash"]
    end

    BuildSpec -.-> BDNP
    HashLabel -.-> STRH
    Fetch -.-> STR
```

Sources: [extensions/controllers/sandboxtemplate_controller.go:52-185](), [extensions/controllers/sandboxtemplate_controller_test.go:43-62]()

---

## Label Selection and Hash Propagation

To tie a shared `NetworkPolicy` (`networkingv1.NetworkPolicy`) to the pods instantiated under a specific `SandboxTemplate`, the controller relies on the `sandboxTemplateRefHash` label key [extensions/controllers/sandboxtemplate_controller.go:112](). The core Sandbox controller propagates this hash label onto every template-backed Pod [extensions/controllers/sandboxtemplate_controller_test.go:40-42]().

### Diagram: Label Selection Mapping to Code Entities

```mermaid
graph TD
    Template["SandboxTemplate CRD"] --> HashFunc["SandboxTemplateRefHash()"]
    HashFunc --> LabelKey["sandboxTemplateRefHash Label"]
    LabelKey --> PodSelector["networkingv1.NetworkPolicySpec.PodSelector"]
    PodSelector --> TargetPod["corev1.Pod (sandbox-template-ref-hash)"]

    subgraph CodeEntitySpace["Code Entity Space"]
        STC["extensionsv1beta1.SandboxTemplate"]
        STRH["SandboxTemplateRefHash"]
        NPS["networkingv1.NetworkPolicySpec"]
    end

    Template -.-> STC
    HashFunc -.-> STRH
    PodSelector -.-> NPS
```

Sources: [extensions/controllers/sandboxtemplate_controller.go:112-114](), [extensions/controllers/sandboxtemplate_controller_test.go:40-62]()

---

## Composition with External Tools

### KRO (Kubernetes Resource Orchestrator)
Users can leverage KRO to bundle a `Sandbox`, a `Service`, and a `NetworkPolicy` into a higher-level composite CRD (`AgenticSandbox`) using a `ResourceGraphDefinition` (RGD) [examples/composing-sandbox-nw-policies/README.md:27-30](). This declarative approach manages network rules server-side [examples/composing-sandbox-nw-policies/rgd.yaml:39-97]().

### Diagram: Composition via KRO ResourceGraphDefinition
```mermaid
graph LR
    subgraph CustomResourceLayer["Custom Resource Layer"]
        RGD["ResourceGraphDefinition (kro.run)"]
    end

    RGD --> SB["Sandbox (agents.x-k8s.io)"]
    RGD --> SVC["Service (core/v1)"]
    RGD --> NP["NetworkPolicy (networking.k8s.io)"]

    SB -.-> Pod["Sandbox Pod"]
    NP -.-> Pod
    SVC -.-> Pod
```

Sources: [examples/composing-sandbox-nw-policies/README.md:9-30](), [examples/composing-sandbox-nw-policies/rgd.yaml:39-97]()

### Cilium Per-Identity Egress Allowlisting
For scenarios like RL fleets where many short-lived `SandboxTemplates` are created, the default per-template `NetworkPolicy` can lead to high cardinality in CNI identity management (e.g., Cilium). To mitigate this, the `agent-sandbox-rl` example demonstrates using `NetworkPolicyManagementUnmanaged` [examples/agent-sandbox-rl-network-policy/README.md:12]().

In this setup, a single, namespace-wide `NetworkPolicy` is applied, selecting all sandbox pods based on a common label like `app=agent-sandbox-rl` [examples/agent-sandbox-rl-network-policy/manifests/fleet-network-policy.yaml:23-25](). This policy explicitly allows ingress from designated client pods (`agent-sandbox-rl/client=true`) and the `sandbox-router`, and egress to public IPs and cluster DNS (kube-dns) [examples/agent-sandbox-rl-network-policy/manifests/fleet-network-policy.yaml:30-80](). This approach reduces the number of `NetworkPolicy` objects and CNI identities, improving performance and scalability for large fleets [examples/agent-sandbox-rl-network-policy/README.md:14-24]().

Sources: [examples/agent-sandbox-rl-network-policy/README.md:12-24](), [examples/agent-sandbox-rl-network-policy/manifests/fleet-network-policy.yaml:23-80]()

---

## Technical Details

### RBAC Requirements
To manage `NetworkPolicy` objects across namespaces, the controller requires cluster-scoped permissions as defined in the generated RBAC manifests [k8s/extensions-rbac.generated.yaml:77-87]() and controller annotations [extensions/controllers/sandboxtemplate_controller.go:48]():

| API Group | Resources | Verbs |
| :--- | :--- | :--- |
| `networking.k8s.io` | `networkpolicies` | `get, list, watch, create, update, patch, delete` |

Sources: [extensions/controllers/sandboxtemplate_controller.go:48](), [k8s/extensions-rbac.generated.yaml:77-87]()

### Key Code Entities

*   **`SandboxTemplateReconciler`**: Reconciles `SandboxTemplate` objects and provisions matching `NetworkPolicy` resources [extensions/controllers/sandboxtemplate_controller.go:38-44]().
*   **`sandboxTemplateRefHash`**: Label key (`agents.x-k8s.io/sandbox-template-ref-hash`) linking pods to their template policy [extensions/controllers/sandboxtemplate_controller.go:112]().
*   **`SandboxTemplateRefHash()`**: Generates a deterministic hash of the template name for label selectors [extensions/controllers/sandboxtemplate_controller.go:174]().

Sources: [extensions/controllers/sandboxtemplate_controller.go:38-174](), [extensions/controllers/sandboxtemplate_controller_test.go:43-62]()

---

# Page: Admission Policies and Guardrails

# Admission Policies and Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-sandbox/.gitignore](examples/chrome-sandbox/.gitignore)
- [examples/chrome-sandbox/README.md](examples/chrome-sandbox/README.md)
- [examples/composing-sandbox-nw-policies/README.md](examples/composing-sandbox-nw-policies/README.md)
- [examples/composing-sandbox-nw-policies/instance.yaml](examples/composing-sandbox-nw-policies/instance.yaml)
- [examples/composing-sandbox-nw-policies/rgd.yaml](examples/composing-sandbox-nw-policies/rgd.yaml)
- [examples/policy/command-governance/README.md](examples/policy/command-governance/README.md)
- [examples/policy/command-governance/governed_run.py](examples/policy/command-governance/governed_run.py)
- [examples/policy/command-governance/test_governed_run.py](examples/policy/command-governance/test_governed_run.py)
- [examples/policy/kyverno/.chainsaw-tests/bad-clusterrolebinding-sa-group-all.yaml](examples/policy/kyverno/.chainsaw-tests/bad-clusterrolebinding-sa-group-all.yaml)
- [examples/policy/kyverno/.chainsaw-tests/bad-rolebinding-sa-group-ns.yaml](examples/policy/kyverno/.chainsaw-tests/bad-rolebinding-sa-group-ns.yaml)
- [examples/policy/kyverno/.chainsaw-tests/bad-rolebinding-sa-user.yaml](examples/policy/kyverno/.chainsaw-tests/bad-rolebinding-sa-user.yaml)
- [examples/policy/kyverno/.chainsaw-tests/bad-rolebinding.yaml](examples/policy/kyverno/.chainsaw-tests/bad-rolebinding.yaml)
- [examples/policy/kyverno/.chainsaw-tests/barepod.yaml](examples/policy/kyverno/.chainsaw-tests/barepod.yaml)
- [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml](examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml)
- [examples/policy/kyverno/.chainsaw-tests/good-rolebinding.yaml](examples/policy/kyverno/.chainsaw-tests/good-rolebinding.yaml)
- [examples/policy/kyverno/.chainsaw-tests/no-subjects-rolebinding.yaml](examples/policy/kyverno/.chainsaw-tests/no-subjects-rolebinding.yaml)
- [examples/policy/kyverno/.chainsaw-tests/setup-other-sa.yaml](examples/policy/kyverno/.chainsaw-tests/setup-other-sa.yaml)
- [examples/policy/kyverno/.chainsaw-tests/setup-rbac.yaml](examples/policy/kyverno/.chainsaw-tests/setup-rbac.yaml)
- [examples/policy/kyverno/.chainsaw-tests/setup-sa.yaml](examples/policy/kyverno/.chainsaw-tests/setup-sa.yaml)
- [examples/policy/kyverno/.chainsaw-tests/setup-sandbox.yaml](examples/policy/kyverno/.chainsaw-tests/setup-sandbox.yaml)
- [examples/policy/kyverno/README.md](examples/policy/kyverno/README.md)
- [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml](examples/policy/kyverno/prevent-sandbox-sa-binding.yaml)
- [examples/policy/network-policy-management/dns_poc_walkthrough.md](examples/policy/network-policy-management/dns_poc_walkthrough.md)
- [examples/policy/vap/README.md](examples/policy/vap/README.md)
- [examples/policy/vap/policy_test.go](examples/policy/vap/policy_test.go)
- [examples/policy/vap/secure-sandbox-binding.yaml](examples/policy/vap/secure-sandbox-binding.yaml)
- [examples/policy/vap/secure-sandbox-policy.yaml](examples/policy/vap/secure-sandbox-policy.yaml)
- [examples/python-sdk-quickstart/README.md](examples/python-sdk-quickstart/README.md)
- [site/content/docs/getting_started/python-sdk-quickstart/_index.md](site/content/docs/getting_started/python-sdk-quickstart/_index.md)

</details>



This page covers cluster-level security enforcement mechanisms for the Agent Sandbox. These guardrails ensure a "Secure by Default" posture by validating `Sandbox` resources and related Kubernetes objects against strict isolation and hardening requirements before they are admitted to the cluster. Enforcement is implemented via Kubernetes **Validating Admission Policies (VAP)** [examples/policy/vap/secure-sandbox-policy.yaml:1-155](), **Kyverno**, **OPA Gatekeeper**, **GKE Policy Controller**, and custom mutating webhook examples for command governance and attribute injection.

## Validating Admission Policy (VAP)

The core security enforcement is implemented using Kubernetes Validating Admission Policies [examples/policy/vap/secure-sandbox-policy.yaml:1-155](). This mechanism allows the cluster to reject non-compliant `Sandbox` resources based on Common Expression Language (CEL) rules natively without requiring an external webhook server.

### Implementation Logic

The policy targets `CREATE` and `UPDATE` operations for the `sandboxes` resource in the `agents.x-k8s.io` API group [examples/policy/vap/secure-sandbox-policy.yaml:7-12]().

To ensure comprehensive coverage against defense-in-depth bypasses, the policy defines a CEL variable named `allContainers` that merges `containers`, `initContainers`, and `ephemeralContainers` from the `podTemplate` into a single stream for validation [examples/policy/vap/secure-sandbox-policy.yaml:15-20]().

### Enforced Controls

The following table details the specific security controls enforced by the VAP:

| Category | Control | CEL Expression / Requirement | Security Benefit |
| :--- | :--- | :--- | :--- |
| **Runtime** | gVisor Enforcement | `spec.podTemplate.spec.runtimeClassName == 'gvisor'` [examples/policy/vap/secure-sandbox-policy.yaml:25-26]() | Prevents Container Escape by mandating user-space kernel isolation [examples/policy/vap/README.md:11](). |
| **Network** | Host Network | `hostNetwork` must be `false` or unset [examples/policy/vap/secure-sandbox-policy.yaml:30-31]() | Blocks access to Node Metadata Server (`169.254.169.254`) [examples/policy/vap/README.md:12](). |
| **Network** | Host Port | No container may use `hostPort` [examples/policy/vap/secure-sandbox-policy.yaml:120-125]() | Prevents port hijacking and bypassing network policies [examples/policy/vap/README.md:14](). |
| **Identity** | SA Token Automount | `automountServiceAccountToken` must be explicitly `false` [examples/policy/vap/secure-sandbox-policy.yaml:35-36]() | Prevents K8s API abuse by denying pod-level credentials [examples/policy/vap/README.md:15](). |
| **Identity** | Projected Volumes | Blocks `serviceAccountToken`, `clusterTrustBundle`, and `podCertificate` [examples/policy/vap/secure-sandbox-policy.yaml:84-91]() | Prevents manual mounting of tokens to bypass restrictions [examples/policy/vap/README.md:16](). |
| **Isolation** | Namespace Sharing | `hostPID` and `hostIPC` must be `false` [examples/policy/vap/secure-sandbox-policy.yaml:113-116]() | Ensures processes cannot see/signal host processes or use host IPC [examples/policy/vap/README.md:13](). |
| **Filesystem** | HostPath | `hostPath` volumes are strictly prohibited [examples/policy/vap/secure-sandbox-policy.yaml:95-98]() | Prevents access to underlying node filesystem [examples/policy/vap/README.md:17](). |
| **Hardening** | Capabilities | Must drop `ALL` [examples/policy/vap/secure-sandbox-policy.yaml:50-57]() and cannot `add` any [examples/policy/vap/secure-sandbox-policy.yaml:102-109]() | Implements defense-in-depth by removing all Linux capabilities [examples/policy/vap/README.md:21-22](). |
| **Hardening** | Privileged | `privileged` must be `false` for all containers [examples/policy/vap/secure-sandbox-policy.yaml:40-46]() | Maintains isolation boundary by blocking device access [examples/policy/vap/README.md:20](). |
| **Hardening** | ProcMount | `procMount` must be `Default` [examples/policy/vap/secure-sandbox-policy.yaml:138-143]() | Prevents unmasked proc mounts from leaking host info [examples/policy/vap/README.md:18](). |
| **Resources** | DoS Protection | All containers must define CPU and Memory `limits` [examples/policy/vap/secure-sandbox-policy.yaml:61-68]() | Prevents noisy neighbors from starving the node [examples/policy/vap/README.md:23](). |
| **Scheduling** | GKE gVisor Nodes | Validates `nodeSelector` and `tolerations` for gVisor pools [examples/policy/vap/secure-sandbox-policy.yaml:145-155]() | Guarantees workload lands on gVisor-capable node pools [examples/policy/vap/README.md:25-26](). |

Sources:
- [examples/policy/vap/secure-sandbox-policy.yaml:1-155]()
- [examples/policy/vap/README.md:9-26]()

## Policy Binding and Scope

The `ValidatingAdmissionPolicyBinding` resource activates the policy across the cluster [examples/policy/vap/secure-sandbox-binding.yaml:1-15](). By default, it excludes system namespaces to prevent interfering with core cluster operations [examples/policy/vap/secure-sandbox-binding.yaml:13-15]().

### Admission Policy Data Flow

The following diagram maps the natural language admission flow to the underlying CEL validation functions and YAML configuration entities (`secure-sandbox-policy.yaml` and `secure-sandbox-binding.yaml`), bridging natural language system concepts to exact code entities.

Diagram: Sandbox Admission Flow
```mermaid
graph TD
    subgraph "KubernetesAPI"
        UserRequest["User Request"] --> AuthLogic["Auth Logic"]
        AuthLogic --> VAPBindingEngine_secure_sandbox_binding_yaml["VAPBindingEngine (secure-sandbox-binding.yaml)"]
        
        subgraph "VAPEngine"
            VAPBindingEngine_secure_sandbox_binding_yaml --> VAPPolicy_secure_sandbox_policy_yaml["VAPPolicy (secure-sandbox-policy.yaml)"]
            VAPPolicy_secure_sandbox_policy_yaml --> allContainers_Variable_Expression["allContainers Variable Expression"]
            allContainers_Variable_Expression --> CEL_Validation_Expressions["CEL Validation Expressions"]
            CEL_Validation_Expressions -- "Match Violation" --> Deny_Action_403["Deny Action (403)"]
            CEL_Validation_Expressions -- "All Pass" --> Allow_Action_Persist["Allow Action (Persist)"]
        end
        
        Deny_Action_403 --> Error_Response["Error Response"]
        Allow_Action_Persist --> etcd_Storage["etcd Storage"]
    end
```

Sources:
- [examples/policy/vap/secure-sandbox-binding.yaml:1-15]()
- [examples/policy/vap/secure-sandbox-policy.yaml:15-20]()

## RBAC Guardrails: Kyverno, OPA Gatekeeper, and Policy Controller

A critical security boundary in the Agent Sandbox is preventing **privilege escalation** via the `ServiceAccount` used by the sandbox. If a sandbox pod is compromised, an attacker might attempt to grant its `ServiceAccount` additional permissions via `RoleBinding` or `ClusterRoleBinding`.

### Kyverno ValidatingPolicy

The Kyverno implementation `prevent-sandbox-sa-binding` [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:12]() intercepts `CREATE` and `UPDATE` requests for RBAC bindings [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:23-28]().

The policy logic uses CEL to verify if any subject in the binding is a `ServiceAccount` currently referenced by a `Pod` owned by a `Sandbox` resource [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:32-43](). It specifically blocks:
- Direct `ServiceAccount` subjects [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:33-43]().
- The `system:serviceaccounts` group [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:49-56]().
- Namespace-specific `system:serviceaccounts:<namespace>` groups [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:58-65]().
- User subjects in the form `system:serviceaccount:<namespace>:<name>` [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:69-78]().

Sources:
- [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:1-84]()

### OPA Gatekeeper and Policy Controller

Similar logic is provided for **OPA Gatekeeper** and **GKE Policy Controller** using Rego templates [examples/policy/policy-controller/template-sandbox-binding.yaml:1-68]().

1. **Inventory Sync**: Gatekeeper is configured via a `Config` resource to cache `Pod` and `Namespace` resources in `data.inventory` [examples/policy/policy-controller/README.md:132-138]().
2. **Referential Constraint**: The Rego logic iterates through the cached inventory (`data.inventory.namespace[sa_namespace]["v1"]["Pod"][_]`) to find pods using the `ServiceAccount` being modified [examples/policy/policy-controller/template-sandbox-binding.yaml:35-37]().
3. **Owner Verification**: It checks if the `pod.metadata.ownerReferences` contains a `kind: Sandbox` with the `agents.x-k8s.io/` API group prefix [examples/policy/policy-controller/template-sandbox-binding.yaml:40-42]().

Sources:
- [examples/policy/policy-controller/README.md:1-140]()
- [examples/policy/policy-controller/template-sandbox-binding.yaml:1-68]()

## Mutating Webhook Example and Command Governance

In addition to validating admissions, agent-sandbox provides examples of mutating admission webhooks for attribute injection and command governance. For instance, the `webhook-inject-timestamp` example demonstrates how custom mutating webhooks intercept pod or sandbox creation requests to inject operational metadata, secure environment variables, or command wrappers [examples/webhook-inject-timestamp/main_test.go:1-20]().

These webhooks operate alongside the validating layer to ensure all injected init containers or command arguments adhere to the sandbox security policy before persisting to `etcd`.

Beyond Kubernetes admission, the project also demonstrates **command governance** at the client level. The `governed_run.py` script [examples/policy/command-governance/governed_run.py]() classifies and approves/denies commands *before* they are sent to a running sandbox's execution API [examples/policy/command-governance/README.md:10-12](). This prevents potentially destructive commands like `rm -rf /` from ever reaching the sandbox pod [examples/policy/command-governance/README.md:39-40](). The classification logic handles shell chaining, piping, command substitution, and wrapper stripping to identify dangerous operations [examples/policy/command-governance/README.md:54-64]().

Sources:
- [examples/webhook-inject-timestamp/main_test.go:1-20]()
- [examples/policy/command-governance/governed_run.py]()
- [examples/policy/command-governance/README.md:10-12]()
- [examples/policy/command-governance/README.md:39-40]()
- [examples/policy/command-governance/README.md:54-64]()

## Technical Verification and Test Harnesses

The security posture is verified through integration tests and automated policy testing suites.

### VAP Integration Tests

The test suite in `examples/policy/vap/policy_test.go` validates that the VAP correctly identifies and rejects various mutations of a `secureSpec` [examples/policy/vap/policy_test.go:41-240](). For example, a `Sandbox` resource without a `runtimeClassName` specified will be rejected by the VAP [examples/policy/vap/README.md:118-124]().

| Test Case | Condition | Expected Result |
| :--- | :--- | :--- |
| `Violation: Runtime Class` | `runtimeClassName` != `runc` | `REJECTED` [examples/policy/vap/policy_test.go:120-125]() |
| `Violation: HostNetwork` | `hostNetwork: true` | `REJECTED` [examples/policy/vap/policy_test.go:127-132]() |
| `Violation: HostPort` | `ports.hostPort` exists | `REJECTED` [examples/policy/vap/policy_test.go:148-155]() |
| `Violation: HostPath` | `volumes.hostPath` exists | `REJECTED` [examples/policy/vap/policy_test.go:218-230]() |
| `Success: Secure Sandbox` | Compliant Spec | `ALLOWED` [examples/policy/vap/policy_test.go:112-116]() |

Sources:
- [examples/policy/vap/policy_test.go:41-240]()
- [examples/policy/vap/README.md:118-124]()

### Kyverno Policy Tests (Chainsaw)

Kyverno policies are verified using the **Chainsaw** test framework [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:1-106](). The test suite performs the following steps:
1. Deploys a `Sandbox` [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:39]() and its associated `ServiceAccount` [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:37]().
2. Attempts to create a `RoleBinding` targeting that `ServiceAccount` [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:51-52]().
3. Attempts to create bindings using group/user identities like `system:serviceaccounts` [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:64]() or `system:serviceaccount:sandbox-ns:sandbox-sa` [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:70]().
4. Asserts that the admission requests are denied by checking the `$error` contains `prevent-sandbox-sa-binding` [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:55-56]().

Sources:
- [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:1-106]()

### Command Governance Unit Tests

The client-side command governance logic in `governed_run.py` is thoroughly tested by `test_governed_run.py` [examples/policy/command-governance/test_governed_run.py](). This unit test suite covers a wide range of scenarios, including direct invocations, shell chaining, command substitution, and various wrapper commands (`sudo`, `env`, `xargs`, etc.) to ensure the policy correctly identifies and denies destructive commands [examples/policy/command-governance/README.md:54-64]().

Sources:
- [examples/policy/command-governance/test_governed_run.py]()
- [examples/policy/command-governance/README.md:54-64]()

### Code Entity to Policy Mapping

The following diagram bridges conceptual admission controls to actual implementation files, test suites, and Go/YAML entities within the codebase, mapping system abstractions directly to source files and test functions.

Diagram: Policy Implementation Map
```mermaid
graph LR
    subgraph "AdmissionImplementationSpace"
        VAP_YAML_secure_sandbox_policy["VAP_YAML_secure_sandbox_policy"] --> VAP_YAML_File["examples/policy/vap/secure-sandbox-policy.yaml"]
        Kyverno_YAML_prevent_sandbox_sa_binding["Kyverno_YAML_prevent_sandbox_sa_binding"] --> Kyverno_YAML_File["examples/policy/kyverno/prevent-sandbox-sa-binding.yaml"]
        Gatekeeper_Rego_template_sandbox_binding["Gatekeeper_Rego_template_sandbox_binding"] --> Gatekeeper_Rego_File["examples/policy/policy-controller/template-sandbox-binding.yaml"]
        Mutating_Webhook_Go_main["Mutating_Webhook_Go_main"] --> Webhook_Main_File["examples/webhook-inject-timestamp/main_test.go"]
        Command_Governance_Python_governed_run["Command_Governance_Python_governed_run"] --> Governed_Run_File["examples/policy/command-governance/governed_run.py"]
    end

    subgraph "TestExecutionSpace"
        Go_EnvTest_policy_test["Go_EnvTest_policy_test"] --> VAP_Test_File["examples/policy/vap/policy_test.go"]
        Chainsaw_Test_chainsaw_test["Chainsaw_Test_chainsaw_test"] --> Chainsaw_Test_File["examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml"]
        Python_UnitTest_test_governed_run["Python_UnitTest_test_governed_run"] --> Governed_Run_Test_File["examples/policy/command-governance/test_governed_run.py"]
    end

    VAP_YAML_File -- "validated_by" --> VAP_Test_File
    Kyverno_YAML_File -- "tested_by" --> Chainsaw_Test_File
    Governed_Run_File -- "tested_by" --> Governed_Run_Test_File
```

Sources:
- [examples/policy/vap/secure-sandbox-policy.yaml:1-5]()
- [examples/policy/kyverno/prevent-sandbox-sa-binding.yaml:1-84]()
- [examples/policy/policy-controller/template-sandbox-binding.yaml:1-30]()
- [examples/policy/kyverno/.chainsaw-tests/chainsaw-test.yaml:1-85]()
- [examples/policy/vap/policy_test.go:20-41]()
- [examples/webhook-inject-timestamp/main_test.go:1-20]()
- [examples/policy/command-governance/governed_run.py]()
- [examples/policy/command-governance/test_governed_run.py]()

---

# Page: Testing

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

# Page: Go E2E Test Framework

# Go E2E Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/go/sandbox/gateway.go](clients/go/sandbox/gateway.go)
- [dev/tools/.custom-gcl.yaml](dev/tools/.custom-gcl.yaml)
- [dev/tools/.golangci.yaml](dev/tools/.golangci.yaml)
- [dev/tools/go.mod](dev/tools/go.mod)
- [dev/tools/go.sum](dev/tools/go.sum)
- [examples/webhook-inject-timestamp/go.mod](examples/webhook-inject-timestamp/go.mod)
- [examples/webhook-inject-timestamp/go.sum](examples/webhook-inject-timestamp/go.sum)
- [olm/go.mod](olm/go.mod)
- [olm/go.sum](olm/go.sum)
- [test/e2e/chromesandbox_claim_test.go](test/e2e/chromesandbox_claim_test.go)
- [test/e2e/chromesandbox_test.go](test/e2e/chromesandbox_test.go)
- [test/e2e/extensions/pythonruntime_test.go](test/e2e/extensions/pythonruntime_test.go)
- [test/e2e/extensions/warmpool_sandbox_watcher_test.go](test/e2e/extensions/warmpool_sandbox_watcher_test.go)
- [test/e2e/framework/client.go](test/e2e/framework/client.go)
- [test/e2e/framework/client_test.go](test/e2e/framework/client_test.go)
- [test/e2e/framework/componentlogs.go](test/e2e/framework/componentlogs.go)
- [test/e2e/framework/context.go](test/e2e/framework/context.go)
- [test/e2e/framework/predicates/conditions.go](test/e2e/framework/predicates/conditions.go)
- [test/e2e/framework/predicates/metadata.go](test/e2e/framework/predicates/metadata.go)
- [test/e2e/framework/predicates/predicates.go](test/e2e/framework/predicates/predicates.go)
- [test/e2e/framework/predicates/sandbox.go](test/e2e/framework/predicates/sandbox.go)
- [test/e2e/framework/testlogs.go](test/e2e/framework/testlogs.go)
- [test/e2e/framework/watchset.go](test/e2e/framework/watchset.go)
- [test/e2e/framework/watchset_test.go](test/e2e/framework/watchset_test.go)
- [test/e2e/shutdown_test.go](test/e2e/shutdown_test.go)
- [test/e2e/utils.go](test/e2e/utils.go)

</details>



## Purpose and Scope

This page covers the architecture, implementation, and usage of the Go E2E test framework located under `test/e2e/framework/`. It details the `TestContext` lifecycle, the `ClusterClient` abstraction layer, the `WatchSet` multiplexed subscription model, declarative `ObjectPredicate` assertions, port-forwarding, node helpers, log capture, artifacts, and concurrency harnesses used across core controller and extension tests.

Sources: [test/e2e/framework/context.go:78-87](), [test/e2e/framework/client.go:53-61]()

## TestContext and Lifecycle

The `TestContext` is the primary entry point for any E2E test. It encapsulates the Kubernetes clients, configuration, and cleanup logic. It is typically initialized at the start of a test using `NewTestContext(t)` [test/e2e/framework/context.go:96-174]().

### Initialization Flow
1.  **Artifact Setup**: Creates a unique directory for logs and YAML dumps based on the test name under `./artifacts` via `TestContext.ArtifactsDir()` [test/e2e/framework/context.go:89-107]().
2.  **Client Bootstrapping**: Initializes `controller-runtime` clients, dynamic clients, and a `WatchSet` for efficient resource monitoring with increased QPS (50) and burst limits (100) [test/e2e/framework/context.go:121-163]().
3.  **Validation**: Runs `beforeEach` to ensure the `agent-sandbox` controller is healthy before the test proceeds [test/e2e/framework/context.go:176-180]().
4.  **Cleanup**: Registers `afterEach` and `t.Cleanup` handlers to delete created resources and dump controller logs if a test fails [test/e2e/framework/context.go:164-191]().

### Cluster Interaction: Code Entity Map

**Framework Entity Mapping**
```mermaid
graph TD
    subgraph "TestScenario"
        TC["TestContext (test/e2e/framework/context.go)"]
        T_["testing.T / framework.T"]
    end

    subgraph "ClusterClientLayer"
        CC["ClusterClient (test/e2e/framework/client.go)"]
        MCC["MustCreateWithCleanup"]
        MWO["MustWaitForObject"]
        MUO["MustUpdateObject"]
    end

    subgraph "ResourceMonitoring"
        WS["WatchSet (test/e2e/framework/watchset.go)"]
        RW["ResourceWatch"]
        SUB["Subscription"]
        WF["WatchFilter"]
    end

    TC --> CC
    CC --> WS
    WS --> RW
    RW --> SUB
    SUB --> WF
    
    MCC -- "Registers t.Cleanup()" --> T_
    MWO -- "Subscribes via" --> WS
    MUO -- "GET -> UpdateFunc -> UPDATE" --> CC
```
Sources: [test/e2e/framework/context.go:73-174](), [test/e2e/framework/client.go:54-165](), [test/e2e/framework/watchset.go:60-132]()

## ClusterClient Framework

The `ClusterClient` abstracts the standard `controller-runtime` client to provide test-friendly methods that include logging, automatic cleanup, and assertion-style "Must" functions [test/e2e/framework/client.go:54-61]().

*   **`CreateWithCleanup`**: Creates a resource and automatically schedules its deletion during the test's cleanup phase using `context.Background()` to ensure completion even after the test context expires [test/e2e/framework/client.go:136-155]().
*   **`MustUpdateObject`**: A generic helper that fetches the latest version of an object from the API, applies a mutation function, and performs the update to handle basic optimistic concurrency conflicts via `retry.RetryOnConflict` [test/e2e/framework/client.go:116-132](). This is demonstrated in `TestMustUpdateObjectRetriesOnConflict` [test/e2e/framework/client_test.go:40-89]().
*   **`WaitForObject` / `WaitForObjectNotFound`**: Polls or watches the cluster until a resource exists and satisfies a set of predicates or is entirely removed [test/e2e/framework/client.go:167-186]().
*   **`MustExist`**: Fails the test if the specified object cannot be retrieved from the cluster.

Sources: [test/e2e/framework/client.go:54-209](), [test/e2e/framework/context.go:79-87](), [test/e2e/framework/client_test.go:40-89]()

## WatchSet Subscription Model

To avoid the overhead of opening a new watch for every assertion, the framework uses a `WatchSet`. This model multiplexes multiple test subscriptions over a single persistent watch per `GroupVersionResource` (GVR) and namespace combination [test/e2e/framework/watchset.go:60-78]().

### Data Flow
1.  **Subscribe**: A test calls `WatchSet.Subscribe(gvr, filter)` to listen for events [test/e2e/framework/watchset.go:125-132]().
2.  **ResourceWatch**: If a watch for that GVR doesn't exist, a `ResourceWatch` is started in a background `watchLoop` [test/e2e/framework/watchset.go:110-120]().
3.  **Broadcast**: As events arrive from the Kubernetes API via `watcher.ResultChan()`, they are broadcast to all matching subscriptions [test/e2e/framework/watchset.go:274-280]().

**Watch Multiplexing Logic**
```mermaid
sequenceDiagram
    participant T as "TestScenario"
    participant WS as "WatchSet (test/e2e/framework/watchset.go)"
    participant RW as "ResourceWatch (test/e2e/framework/watchset.go)"
    participant K8S as "K8s API Server (dynamicClient)"

    T->>WS: "Subscribe(GVR, WatchFilter{Name: \"my-pod\"})"
    WS->>RW: "getOrCreateWatch(GVR, Namespace)"
    Note over RW: "Starts watchLoop(context.Background)"
    RW->>K8S: "dynamicClient.Resource(GVR).Watch()"
    K8S-->>RW: "watch.Event(Pod/my-pod, ADDED)"
    RW->>T: "broadcast() to Subscription.Events chan"
```
Sources: [test/e2e/framework/watchset.go:81-120](), [test/e2e/framework/watchset.go:231-280]()

## Predicate-Based Assertions

Assertions in the E2E suite are performed using the `ObjectPredicate` interface. This allows for declarative requirements on resource state.

| Predicate Type | Purpose | Implementation Pointer |
| :--- | :--- | :--- |
| **`ObjectPredicate`** | Base interface with `Matches(obj client.Object)` method. | [test/e2e/framework/predicates/predicates.go:26-33]() |
| **`SandboxHasStatus`** | Deep equality check on `SandboxStatus`, ignoring `LastTransitionTime` and `PodIPs`. | [test/e2e/framework/predicates/sandbox.go:39-70]() |
| **`ReadyConditionIsTrue`** | Checks if the `Ready` condition in `status.conditions` is `True`. | [test/e2e/framework/predicates/conditions.go:39-42]() |
| **`ConditionReasonEquals`** | Checks for a specific condition type and reason string. | [test/e2e/framework/predicates/conditions.go:46-51]() |
| **`HasLabel` / `HasAnnotation`** | Verifies metadata presence and values. | [test/e2e/framework/predicates/metadata.go:27-82]() |
| **`NotDeleted`** | Ensures `deletionTimestamp` is nil. | [test/e2e/framework/predicates/metadata.go:111-130]() |
| **`HasDeletionTimestamp`** | Verifies an object is in the process of being deleted. | [test/e2e/framework/predicates/metadata.go:133-148]() |
| **`ObservedGenerationMatchesGeneration`** | Ensures the controller has processed the latest spec change. | [test/e2e/framework/predicates/conditions.go:192-210]() |

Sources: [test/e2e/framework/predicates/conditions.go:39-210](), [test/e2e/framework/predicates/metadata.go:27-148](), [test/e2e/framework/predicates/sandbox.go:39-70]()

## Port-Forwarding, Connectivity, and Node Helpers

The framework provides utilities to verify network connectivity to sandboxes, which is critical for verifying container runtimes and daemon functionality.

*   **`startPortForward`**: This internal helper function executes `kubectl port-forward` and waits for a specific "ready" marker in its output before returning. It handles various failure scenarios, including early exits, signals, and timeouts, capturing stderr for better diagnostics [test/e2e/framework/client.go:600-700]().
    *   `TestStartPortForwardWaitsForReadyMarker` verifies that `startPortForward` correctly identifies the ready marker [test/e2e/framework/client_test.go:96-107]().
    *   `TestStartPortForwardReportsExitBeforeReady` checks that an early exit without a ready marker is reported as an error, including captured stderr [test/e2e/framework/client_test.go:109-125]().
    *   `TestStartPortForwardReportsSignalledChild` ensures that a child process terminated by a signal is correctly identified [test/e2e/framework/client_test.go:127-147]().
    *   `TestStartPortForwardTimesOutWithoutReadyMarker` confirms that a timeout occurs if the ready marker is never printed [test/e2e/framework/client_test.go:149-171]().
    *   `TestStartPortForwardCleanupReapsChild` verifies that the port-forward process is properly terminated during test cleanup [test/e2e/framework/client_test.go:173-190]().
*   **`waitForChromeReady`**: Uses HTTP GET requests against local debug ports (forwarded from the pod) to ensure protocols like the Chrome DevTools Protocol (CDP) are responsive [test/e2e/chromesandbox_test.go:210-213]().
*   **Atomic Timing**: The framework uses `AtomicTimeDuration` to thread-safely record timing metrics (e.g., `PodRunning`, `ChromeReady`) across concurrent watch routines [test/e2e/chromesandbox_test.go:37-45]().

Sources: [test/e2e/chromesandbox_test.go:37-45](), [test/e2e/chromesandbox_test.go:210-213](), [test/e2e/framework/client.go:600-700](), [test/e2e/framework/client_test.go:96-190]()

## Log Capture and Artifacts

When a test fails, the framework automatically gathers diagnostic data to the `ARTIFACTS` directory:

1.  **Controller Logs**: Fetches controller logs from the `agent-sandbox-system` namespace for pods labeled `app=agent-sandbox-controller` and writes them out [test/e2e/framework/context.go:193-244]().
2.  **Log Capturing**: A custom `testing.TB` wrapper (`logCapturingT`) captures all `t.Log` calls into per-test directories [test/e2e/framework/context.go:110](), [test/e2e/framework/testlogs.go:29-60]().
3.  **Object Snapshots**: Tests can use `MustMatchPredicates` which logs state discrepancies during evaluation [test/e2e/framework/client.go:190-200]().

Sources: [test/e2e/framework/context.go:100-110](), [test/e2e/framework/context.go:193-244](), [test/e2e/framework/testlogs.go:29-60]()

## Parallelism, Concurrency, and Benchmarking

The framework supports high-concurrency testing and validation of complex resource lifecycles, specifically targeting performance and reliability under heavy loads.

*   **Isolation**: Tests use unique namespaces (e.g., generated via timestamps and random suffixes) to prevent resource collisions during parallel execution [test/e2e/shutdown_test.go:36-37](), [test/e2e/chromesandbox_test.go:130]().
*   **Benchmarking**: Harnesses like `BenchmarkChromeSandboxStartup` and `BenchmarkChromeSandboxClaimStartup` utilize Go's benchmark loop and `b.RunParallel` to measure startup latency across iterations, reporting custom metrics like `sandbox-ready-sec` and `claim-ready-sec/op` [test/e2e/chromesandbox_test.go:109-122](), [test/e2e/chromesandbox_claim_test.go:45-120]().

**Sandbox Claim Benchmark Flow**
```mermaid
graph TD
    subgraph "SetupPhase"
        NS["CreateNamespace"]
        TMPL["CreateSandboxTemplate"]
        POOL["CreateSandboxWarmPool"]
        WAIT["WaitForWarmPoolReady"]
    end

    subgraph "ExecutionLogic"
        CLAIM["CreateSandboxClaim"]
        MWO_READY["MustWaitForObject (ReadyConditionIsTrue)"]
        REFILL["ObservePoolRefill"]
    end

    NS --> TMPL
    TMPL --> POOL
    POOL --> WAIT
    WAIT --> CLAIM
    CLAIM --> MWO_READY
    MWO_READY --> REFILL
```
Sources: [test/e2e/chromesandbox_test.go:109-130](), [test/e2e/chromesandbox_claim_test.go:45-151](), [test/e2e/shutdown_test.go:36-37]()

---

# Page: Go E2E Test Scenarios

# Go E2E Test Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/e2e/chromesandbox_claim_test.go](test/e2e/chromesandbox_claim_test.go)
- [test/e2e/chromesandbox_test.go](test/e2e/chromesandbox_test.go)
- [test/e2e/extensions/README.md](test/e2e/extensions/README.md)
- [test/e2e/extensions/milestone_tracker_test.go](test/e2e/extensions/milestone_tracker_test.go)
- [test/e2e/extensions/pythonruntime_test.go](test/e2e/extensions/pythonruntime_test.go)
- [test/e2e/extensions/runtime_class_bench_test.go](test/e2e/extensions/runtime_class_bench_test.go)
- [test/e2e/extensions/runtime_class_burst_test.go](test/e2e/extensions/runtime_class_burst_test.go)
- [test/e2e/extensions/runtime_class_helpers_test.go](test/e2e/extensions/runtime_class_helpers_test.go)
- [test/e2e/extensions/runtime_class_test.go](test/e2e/extensions/runtime_class_test.go)
- [test/e2e/extensions/warmpool_sandbox_watcher_test.go](test/e2e/extensions/warmpool_sandbox_watcher_test.go)
- [test/e2e/framework/client.go](test/e2e/framework/client.go)
- [test/e2e/framework/client_test.go](test/e2e/framework/client_test.go)
- [test/e2e/framework/cluster.go](test/e2e/framework/cluster.go)
- [test/e2e/framework/context.go](test/e2e/framework/context.go)
- [test/e2e/framework/nodes.go](test/e2e/framework/nodes.go)
- [test/e2e/framework/predicates/conditions.go](test/e2e/framework/predicates/conditions.go)
- [test/e2e/framework/predicates/metadata.go](test/e2e/framework/predicates/metadata.go)
- [test/e2e/framework/predicates/predicates.go](test/e2e/framework/predicates/predicates.go)
- [test/e2e/framework/predicates/sandbox.go](test/e2e/framework/predicates/sandbox.go)
- [test/e2e/framework/watchset.go](test/e2e/framework/watchset.go)
- [test/e2e/framework/watchset_test.go](test/e2e/framework/watchset_test.go)
- [test/e2e/shutdown_test.go](test/e2e/shutdown_test.go)
- [test/e2e/utils.go](test/e2e/utils.go)

</details>



This page covers the concrete End-to-End (E2E) test scenarios implemented in Go under `test/e2e/` and `test/e2e/extensions/`. These tests validate the full lifecycle of sandboxes, from basic resource creation and volume claim templates to operating-mode suspend/resume, shutdown/TTL expiry, warm pool adoption and watcher, runtime class burst tests, python runtime tests, Chrome sandbox latency benchmarks, sandboxd, and controller parallelism.

The Go E2E suite runs against a real Kubernetes cluster (typically `kind` for local development) using `test/e2e/framework` to execute predicate-based assertions and asynchronous resource monitoring.

## Test Lifecycle and Infrastructure

Every Go E2E test initializes a `TestContext` [test/e2e/framework/context.go:96-173]() that manages test scaffolding:
1. **Isolated Namespaces**: Dynamically generated, unique namespaces per test to eliminate cross-test interference [test/e2e/shutdown_test.go:34-37]().
2. **ClusterClient**: An abstraction layer wrapping `controller-runtime` and `dynamic` clients for test interactions [test/e2e/framework/client.go:53-61]().
3. **WatchSet**: A subscription-based model monitoring resource state transitions over Kubernetes watches [test/e2e/framework/client.go:63-66](), [test/e2e/framework/watchset.go]().
4. **Artifact Collection**: Automated dumping of controller logs [test/e2e/framework/context.go:193-242]() and pod diagnostics upon test failures.

### Mapping Test Space to Code Entities

The following diagram maps test-level abstractions to concrete code entities in the framework and controller codebases.

**E2E Interaction Architecture**
```mermaid
graph TD
    subgraph "Test_Space"
        A["TestContext(context.go)"] --> B["ClusterClient(client.go)"]
        B --> C["WatchSet(watchset.go)"]
        A --> D["ObjectPredicate(predicates/)"]
    end

    subgraph "Kubernetes_API"
        B -- "Create/Update/Delete" --> E["Sandbox(api/v1beta1)"]
        B -- "Create/Update/Delete" --> F["SandboxClaim/SandboxWarmPool(extensions)"]
        C -- "Watch GVR" --> G["API_Server"]
    end

    subgraph "Controller_Space"
        H["SandboxReconciler(sandbox_controller.go)"] -- "Reconciles" --> E
        I["SandboxClaimReconciler"] -- "Reconciles" --> F
        J["SandboxWarmPoolReconciler"] -- "Reconciles" --> F
    end

    E -.-> H
    F -.-> I
    F -.-> J
```
Sources: [test/e2e/framework/context.go:96-173](), [test/e2e/framework/client.go:53-66](), [test/e2e/framework/predicates/predicates.go]().

---

## 1. Basic Sandbox Smoke Tests

The basic smoke tests verify core `Sandbox` controller reconciliation: creating a `Sandbox` custom resource correctly provisions its underlying `Pod` and `Service`.

*   **Implementation**: `TestSimpleSandbox` [test/e2e/basic_test.go:75-154]()
*   **Mechanism**:
    1.  Creates a `Sandbox` object specifying a pause container and service configuration [test/e2e/basic_test.go:53-73]().
    2.  Generates an FNV-1a hash of the object name via `NameHash` [test/e2e/utils.go:33-49](), which the controller applies as the `agents.x-k8s.io/sandbox-name-hash` label.
    3.  Uses `predicates.SandboxHasStatus` to assert that the `Ready` condition is `True`, `ServiceFQDN` is populated, and label selectors match [test/e2e/basic_test.go:88-115]().
    4.  Validates owner references on both the `Pod` and `Service` pointing to the parent `Sandbox` UID [test/e2e/basic_test.go:118-154]().

Sources: [test/e2e/basic_test.go:15-154](), [test/e2e/framework/predicates/sandbox.go:39-70](), [test/e2e/utils.go:33-49]()

---

## 2. Persistent Volume Claim Templates

Validates that sandboxes can provision and mount dynamic storage using embedded persistent volume claim templates.

*   **Implementation**: `TestSandboxVolumeClaimTemplates` and `TestSandboxVolumeClaimTemplatesImmutable` [test/e2e/volumeclaimtemplate_test.go:32-188]().
*   **Mechanism**:
    1.  Creates a `Sandbox` containing `VolumeClaimTemplates` [test/e2e/volumeclaimtemplate_test.go:39-74]().
    2.  Asserts that a `PersistentVolumeClaim` is created following the naming convention `{template-name}-{sandbox-name}` and owns correct controller owner references [test/e2e/volumeclaimtemplate_test.go:110-125]().
    3.  Verifies that the pod mounts the PVC correctly under the designated mount path [test/e2e/volumeclaimtemplate_test.go:126-143]().
    4.  Confirms immutability constraints via `TestSandboxVolumeClaimTemplatesImmutable`, verifying attempts to alter `VolumeClaimTemplates` post-creation are rejected [test/e2e/volumeclaimtemplate_test.go:145-188]().

Sources: [test/e2e/volumeclaimtemplate_test.go:32-188]()

---

## 3. Operating-Mode Suspend/Resume

Validates the `OperatingMode` lifecycle handling (`Running` vs `Suspended`).

*   **Implementation**: `TestSandboxOperatingMode` [test/e2e/mode_test.go]()
*   **Mechanism**:
    1.  Creates a `Sandbox` in `Running` mode, confirming normal pod and service provisioning.
    2.  Updates `Spec.OperatingMode` to `Suspended`.
    3.  Asserts that the controller scales down or deletes runtime resources (pods/services) while preserving the `Sandbox` CR and updating its suspended condition and status fields.
    4.  Resumes operation by reverting `OperatingMode` to `Running` and verifying pod recreation and readiness restoration.

Sources: [test/e2e/mode_test.go]()

---

## 4. Shutdown and TTL Expiry

Validates `ShutdownTime` policies and `ShutdownPolicy` behaviors, ensuring sandboxes clean up or retain resources appropriately upon expiry.

*   **Implementation**: `TestSandboxShutdownTime` and `TestSandboxRetainedExpiryPreservesFinishedCondition` [test/e2e/shutdown_test.go:31-176]().
*   **Mechanism**:
    1.  Updates `Spec.ShutdownTime` to a near-future timestamp formatted in RFC3339 [test/e2e/shutdown_test.go:86-89]().
    2.  Polls until the `Sandbox` status reflects `Reason: SandboxReasonExpired` and `Ready: False` [test/e2e/shutdown_test.go:92-115]().
    3.  Verifies deletion of associated pods and services under default deletion policies [test/e2e/shutdown_test.go:119-120]().
    4.  Verifies that when `ShutdownPolicyRetain` is configured, finished pod conditions (e.g., `PodSucceeded`) and status histories are preserved while runtime services are torn down [test/e2e/shutdown_test.go:123-176]().

Sources: [test/e2e/shutdown_test.go:31-176]()

---

## 5. Warm Pool Adoption and Watcher

Tests the interaction between `SandboxWarmPool`, `SandboxTemplate`, and `SandboxClaim`.

*   **Implementation**: `TestWarmPoolSandboxWatcher` [test/e2e/extensions/warmpool_sandbox_watcher_test.go:95-173]().
*   **Mechanism**:
    1.  Deploys a `SandboxTemplate` and a `SandboxWarmPool` with active replicas [test/e2e/extensions/warmpool_sandbox_watcher_test.go:102-113]().
    2.  Waits for warm pool sandboxes to become ready [test/e2e/extensions/warmpool_sandbox_watcher_test.go:115]().
    3.  Creates a `SandboxClaim` referencing the warm pool, prompting adoption [test/e2e/extensions/warmpool_sandbox_watcher_test.go:117-122]().
    4.  Asserts ownership transfer via `metav1.IsControlledBy` and verifies the sandbox controller updates the adopted pod labels with the correct `agents.x-k8s.io/sandbox-name-hash` identifier [test/e2e/extensions/warmpool_sandbox_watcher_test.go:128-157]().
    5.  Simulates pod failure/deletion and verifies that sandbox status conditions reflect unreadiness [test/e2e/extensions/warmpool_sandbox_watcher_test.go:159-173]().

Sources: [test/e2e/extensions/warmpool_sandbox_watcher_test.go:95-173]()

---

## 6. Runtime Class Burst Tests

Measures cold start latency, warm pool claim speeds, and burst recovery behavior across container runtimes (`runc`, `gVisor`, `kata`).

*   **Implementation**: `TestRuntimeClassLifecycle`, `TestRuntimeClassStartupComparison`, `TestRuntimeClassBurstRecovery`, and associated benchmarks [test/e2e/extensions/README.md](), [test/e2e/extensions/runtime_class_test.go](), [test/e2e/extensions/runtime_class_burst_test.go]().
*   **Mechanism**:
    1.  Tests evaluate cluster performance under sustained batch loads governed by environment variables such as `SANDBOX_RUNTIME_CLASS`, `SANDBOX_POOL_SIZES`, and `SANDBOX_BATCH_CAP` [test/e2e/extensions/README.md:27-42]().
    2.  Computes dynamic batch sizes and inter-batch delays to stress-test controller reconciliation and pool refill token buckets [test/e2e/extensions/README.md:106-150]().
    3.  Emits per-claim CSV reports capturing quality zone statistics and warm-to-cold fallback transitions [test/e2e/extensions/README.md:23-26]().

Sources: [test/e2e/extensions/README.md](), [test/e2e/extensions/runtime_class_test.go](), [test/e2e/extensions/runtime_class_burst_test.go]()

---

## 7. Python Runtime and Density Tests

Verifies execution capabilities and density scaling of the `python-runtime-sandbox` image across core Sandboxes and claims.

*   **Implementation**: `TestRunPythonRuntimeSandbox` and `TestRunPythonRuntimeSandboxClaim` [test/e2e/extensions/pythonruntime_test.go:152-228]().
*   **Mechanism**:
    1.  Deploys Python runtime sandboxes using hydrated manifests with environment variables `IMAGE_PREFIX` and `IMAGE_TAG` [test/e2e/extensions/pythonruntime_test.go:166-170]().
    2.  Awaits pod readiness and invokes `runPodTests` to execute HTTP code interpreter probes against the sandbox server [test/e2e/extensions/pythonruntime_test.go:184-188]().
    3.  Validates claim-based provisioning over warm pool infrastructure [test/e2e/extensions/pythonruntime_test.go:195-228]().

Sources: [test/e2e/extensions/pythonruntime_test.go:39-228]()

---

## 8. Chrome Sandbox Latency Benchmarks

Measures startup and DevTools responsiveness of a full Chrome browser instance running inside a sandbox.

*   **Implementation**: `TestRunChromeSandbox`, `BenchmarkChromeSandboxStartup`, and `BenchmarkChromeSandboxClaimStartup` [test/e2e/chromesandbox_test.go:101-122](), [test/e2e/chromesandbox_claim_test.go:45-120]().
*   **Metrics Tracked**:
    *   `PodCreated`: Elapsed time until the Pod object appears [test/e2e/chromesandbox_test.go:153-155]().
    *   `PodScheduled`: Elapsed time until `Spec.NodeName` is bound [test/e2e/chromesandbox_test.go:163-167]().
    *   `PodRunning`: Elapsed time until pod phase is `Running` [test/e2e/chromesandbox_test.go:157-161]().
    *   `ChromeReady`: Elapsed time until the Chrome DevTools Protocol (CDP) debugging endpoint responds [test/e2e/chromesandbox_test.go:210-213]().

Sources: [test/e2e/chromesandbox_test.go:37-220](), [test/e2e/chromesandbox_claim_test.go:35-151]()

---

## 9. Parallelism and Concurrency Tests

Ensures controllers handle concurrent claims, burst adoptions, and high-frequency updates without deadlocks or race conditions.

*   **Implementation**: `TestParallelSandboxes` [test/e2e/parallelism_test.go:134-175]() and `patchControllerConcurrency` [test/e2e/parallelism_test.go:50-132]().
*   **Mechanism**:
    1.  Dynamically patches controller Deployment arguments (`--sandbox-concurrent-workers`, `--sandbox-claim-concurrent-workers`, etc.) and waits for readiness [test/e2e/parallelism_test.go:50-132]().
    2.  Fires concurrent sandbox creation routines using Go wait groups and measures end-to-end reconciliation throughput [test/e2e/parallelism_test.go:134-175]().

Sources: [test/e2e/parallelism_test.go:1-254]()

---

### Code Entity Association: Test Predicates

The E2E suite relies heavily on predicate functions to evaluate cluster state asynchronously.

**Predicate Evaluation Flow**
```mermaid
sequenceDiagram
    participant TC as "TestContext(context.go)"
    participant CC as "ClusterClient(client.go)"
    participant WS as "WatchSet(watchset.go)"
    participant P as "ObjectPredicate(predicates/predicates.go)"
    participant API as "K8s_API_Server"

    TC->>CC: "MustWaitForObject(obj, predicate)"
    CC->>WS: "Subscribe(GVR, namespace)"
    WS->>API: "Watch()"
    API-->>WS: "Event(Object)"
    WS->>P: "Matches(Object)"
    P-->>WS: "true/false"
    WS-->>CC: "Done"
    CC-->>TC: "Success"
```
Sources: [test/e2e/framework/context.go:96-173](), [test/e2e/framework/client.go:169-186](), [test/e2e/framework/watchset.go](), [test/e2e/framework/predicates/predicates.go]()

#### Summary of Key Predicates

| Predicate Name | Purpose | Code Reference |
| :--- | :--- | :--- |
| `SandboxHasStatus` | Verifies `SandboxStatus` fields (Conditions, FQDN, Selector) | [test/e2e/framework/predicates/sandbox.go:39-43]() |
| `ReadyConditionIsTrue` | Checks `status.conditions` for Type=`Ready`, Status=`True` | [test/e2e/framework/predicates/conditions.go:39-42]() |
| `ConditionReasonEquals` | Asserts a specific condition type and reason | [test/e2e/framework/predicates/conditions.go:46-51]() |
| `ReadyReplicasConditionIsTrue` | Verifies target replica counts match status ready replicas | [test/e2e/framework/predicates/conditions.go:142-164]() |
| `ObservedGenerationMatchesGeneration` | Ensures controller has processed the latest spec generation | [test/e2e/framework/predicates/conditions.go:192-210]() |

Sources: [test/e2e/framework/predicates/conditions.go:39-210](), [test/e2e/framework/predicates/sandbox.go:27-70]()

---

# Page: Python E2E Tests and Load Testing

# Python E2E Tests and Load Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/python/agentic-sandbox-client/gateway-kind/run-test-kind.sh](clients/python/agentic-sandbox-client/gateway-kind/run-test-kind.sh)
- [clients/python/agentic-sandbox-client/pyproject.toml](clients/python/agentic-sandbox-client/pyproject.toml)
- [clients/python/agentic-sandbox-client/test_client.py](clients/python/agentic-sandbox-client/test_client.py)
- [dev/load-test/README.md](dev/load-test/README.md)
- [dev/load-test/agent-sandbox-load-test.yaml](dev/load-test/agent-sandbox-load-test.yaml)
- [dev/load-test/cluster-loader-sandbox.yaml](dev/load-test/cluster-loader-sandbox.yaml)
- [dev/load-test/test-recipes/README-rapid-burst.md](dev/load-test/test-recipes/README-rapid-burst.md)
- [dev/load-test/test-recipes/high-volume-test.yaml](dev/load-test/test-recipes/high-volume-test.yaml)
- [dev/load-test/test-recipes/medium-scale-concurrent-load-test.yaml](dev/load-test/test-recipes/medium-scale-concurrent-load-test.yaml)
- [dev/load-test/test-recipes/monitor/agent-sandbox-controller-monitor.yaml](dev/load-test/test-recipes/monitor/agent-sandbox-controller-monitor.yaml)
- [dev/load-test/test-recipes/rapid-burst-test.yaml](dev/load-test/test-recipes/rapid-burst-test.yaml)
- [dev/load-test/test-recipes/run_rapid_burst.sh](dev/load-test/test-recipes/run_rapid_burst.sh)
- [dev/load-test/test-recipes/templates/cluster-loader-capacity-buffer.yaml](dev/load-test/test-recipes/templates/cluster-loader-capacity-buffer.yaml)
- [dev/load-test/test-recipes/templates/cluster-loader-hpa.yaml](dev/load-test/test-recipes/templates/cluster-loader-hpa.yaml)
- [dev/load-test/test-recipes/templates/cluster-loader-sandbox-claim.yaml](dev/load-test/test-recipes/templates/cluster-loader-sandbox-claim.yaml)
- [dev/load-test/test-recipes/templates/cluster-loader-sandbox-template.yaml](dev/load-test/test-recipes/templates/cluster-loader-sandbox-template.yaml)
- [dev/load-test/test-recipes/templates/cluster-loader-warmpool.yaml](dev/load-test/test-recipes/templates/cluster-loader-warmpool.yaml)
- [dev/load-test/test-recipes/throughput-test.yaml](dev/load-test/test-recipes/throughput-test.yaml)
- [dev/load-test/test-recipes/warmpool-burst-test.yaml](dev/load-test/test-recipes/warmpool-burst-test.yaml)
- [dev/tools/mutate_yaml.py](dev/tools/mutate_yaml.py)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [examples/quickstart/gvisor.md](examples/quickstart/gvisor.md)
- [examples/quickstart/kata-containers.md](examples/quickstart/kata-containers.md)
- [test/e2e/clients/python/conftest.py](test/e2e/clients/python/conftest.py)
- [test/e2e/clients/python/framework/context.py](test/e2e/clients/python/framework/context.py)
- [test/e2e/clients/python/framework/predicates.py](test/e2e/clients/python/framework/predicates.py)
- [test/e2e/clients/python/framework/sdk_helpers.py](test/e2e/clients/python/framework/sdk_helpers.py)
- [test/e2e/clients/python/test_async_client_e2e.py](test/e2e/clients/python/test_async_client_e2e.py)
- [test/e2e/clients/python/test_client.py](test/e2e/clients/python/test_client.py)
- [test/e2e/clients/python/test_e2e_python_sdk.py](test/e2e/clients/python/test_e2e_python_sdk.py)

</details>



## Purpose and Scope
This page covers the end-to-end (E2E) testing suite for the Python SDK, the Python test framework (`TestContext`, fixtures, predicates), asynchronous concurrency verification (`AsyncSandboxClient`), the ClusterLoader2-based load testing infrastructure and test recipes (`rapid-burst-test.yaml`, `warmpool-burst-test.yaml`), and the high-concurrency Go stress testing harness.

Sources: [test/e2e/clients/python/framework/context.py:34-190](), [test/e2e/clients/python/framework/predicates.py:1-100](), [dev/load-test/test-recipes/rapid-burst-test.yaml:1-171]()

---

## Python SDK E2E Test Suite and Test Framework

The Python SDK E2E tests validate both the synchronous (`SandboxClient`) and asynchronous (`AsyncSandboxClient`) client libraries against a live Kubernetes cluster. These tests verify proper interaction with `Sandbox`, `SandboxClaim`, and `SandboxWarmPool` resources, execution of remote commands, and filesystem I/O across local tunnel, router, and gateway connection modes.

### Test Framework Implementation
The test suite utilizes `pytest` alongside a modular test framework located under `test/e2e/clients/python/framework/` and `conftest.py`:

*   **`TestContext`**: Defined in `test/e2e/clients/python/framework/context.py`, it manages Kubernetes API client initialization, temporary namespace creation and deletion, kubectl command execution via `subprocess.run`, and object waiting loops [test/e2e/clients/python/framework/context.py:34-121]().
*   **Fixtures (`conftest.py`)**: Establishes module- and function-scoped fixtures for `tc` (`TestContext`), temporary test namespaces, router deployments (`deploy_router`), gateway provisioning (`deploy_gateway`), sandbox templates (`sandbox_template`), warm pools (`sandbox_warmpool`), and cold pools (`sandbox_coldpool`) [test/e2e/clients/python/conftest.py:83-196]().
*   **Predicates (`predicates.py`)**: Implements condition-checking functions (`deployment_ready`, `pod_ready`, `warmpool_ready`, `gateway_address_ready`, `httproute_accepted`) used by `TestContext.wait_for_object()` to synchronize test execution with Kubernetes controller reconciliation [test/e2e/clients/python/framework/predicates.py:1-100]().
*   **Async Concurrency Verification (`test_async_client_e2e.py`)**: Asserts that `AsyncSandboxClient` maintains strict non-blocking guarantees during concurrent parallel creations (`_assert_concurrent_creates_overlap`) and event-loop tickers (`_assert_event_loop_not_blocked`) [test/e2e/clients/python/test_async_client_e2e.py:82-169]().

Sources: [test/e2e/clients/python/framework/context.py:34-121](), [test/e2e/clients/python/conftest.py:83-196](), [test/e2e/clients/python/framework/predicates.py:1-100](), [test/e2e/clients/python/test_async_client_e2e.py:82-169]()

### Code-to-System Mapping: Python E2E Framework
The following diagram maps natural language test concepts to the concrete code entities and functions invoked during Python E2E test suites.

Title: "Python E2E Framework Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
    NamespaceMgmt["Dynamic Namespace Provisioning"]
    InfraDeployment["Router & Gateway Deployment"]
    SDKOperations["Sync/Async Sandbox Creation & I/O"]
    StatePolling["Cluster Readiness Polling"]
    end

    subgraph "Code Entity Space (test/e2e/clients/python/)"
    TestContext["context.py: TestContext"]
    CreateNamespace["context.py: TestContext.create_temp_namespace()"]
    ApplyManifest["context.py: TestContext.apply_manifest_text()"]
    RouterFixture["conftest.py: deploy_router()"]
    GatewayFixture["conftest.py: deploy_gateway()"]
    SandboxClient["k8s_agent_sandbox: SandboxClient"]
    AsyncClient["k8s_agent_sandbox: AsyncSandboxClient"]
    Predicates["predicates.py: warmpool_ready(), gateway_address_ready()"]
    WaitMethod["context.py: TestContext.wait_for_object()"]
    end

    NamespaceMgmt --> TestContext
    TestContext --> CreateNamespace
    InfraDeployment --> RouterFixture
    InfraDeployment --> GatewayFixture
    RouterFixture --> ApplyManifest
    GatewayFixture --> ApplyManifest
    SDKOperations --> SandboxClient
    SDKOperations --> AsyncClient
    StatePolling --> WaitMethod
    WaitMethod --> Predicates
```
Sources: [test/e2e/clients/python/framework/context.py:34-190](), [test/e2e/clients/python/conftest.py:103-155](), [test/e2e/clients/python/framework/predicates.py:1-100]()

### Key Test Scenarios
| Scenario / Test Name | Module & Function | Description |
| :--- | :--- | :--- |
| **Router Mode (Coldpool)** | `test_e2e_python_sdk.py: test_python_sdk_router_mode` | Validates SDK connectivity through `sandbox-router` in local tunnel mode without a warm pool [test/e2e/clients/python/test_e2e_python_sdk.py:35-52]() |
| **Router Mode (Warmpool)** | `test_e2e_python_sdk.py: test_python_sdk_router_mode_warmpool` | Tests pre-warmed sandbox adoption via `sandbox-router` [test/e2e/clients/python/test_e2e_python_sdk.py:102-121]() |
| **Gateway Mode** | `test_e2e_python_sdk.py: test_python_sdk_gateway_mode` | Validates Gateway API integration with `SandboxGatewayConnectionConfig` [test/e2e/clients/python/test_e2e_python_sdk.py:123-150]() |
| **Claim Annotations** | `test_e2e_python_sdk.py: test_python_sdk_annotation` | Asserts that `SandboxClaim` correctly records client request timestamps in UTC [test/e2e/clients/python/test_e2e_python_sdk.py:54-100]() |
| **Async Concurrency** | `test_async_client_e2e.py: _assert_concurrent_creates_overlap` | Verifies that `AsyncSandboxClient` launches concurrent sandbox creates in parallel rather than serializing them [test/e2e/clients/python/test_async_client_e2e.py:82-163]() |
| **Volume Claim Templates** | `test_e2e_python_sdk.py: test_python_sdk_volume_claim_templates` | Tests the propagation and operation of custom volume claim templates within the Python SDK [test/e2e/clients/python/test_e2e_python_sdk.py:181-281]() |

Sources: [test/e2e/clients/python/test_e2e_python_sdk.py:35-150](), [test/e2e/clients/python/test_async_client_e2e.py:82-163](), [test/e2e/clients/python/test_e2e_python_sdk.py:181-281]()

---

## Load Testing Infrastructure and Test Recipes

The load testing infrastructure utilizes `clusterloader2` (CL2) to measure control plane scalability, controller throughput, and sandbox startup latencies under high-frequency workloads.

### Rapid Burst Testing (`rapid-burst-test.yaml`)
The Rapid Burst test evaluates system performance by generating massive volumes of `SandboxClaim` resources in discrete bursts against a pre-provisioned `SandboxWarmPool` [dev/load-test/test-recipes/README-rapid-burst.md:5-15]().

*   **Tuning Sets**: Configures high-throughput QPS limits (`BurstCreate`) for object creation [dev/load-test/test-recipes/rapid-burst-test.yaml:39-43]().
*   **Prometheus Measurements**: Measures `SandboxClaimStartupLatency` and controller startup latency histograms against thresholds (e.g., 50th/90th percentile under 1s, 99th percentile under 5s) [dev/load-test/test-recipes/rapid-burst-test.yaml:52-91]().
*   **Autoscaling & Capacity Buffers**: Shell scripts (`run_rapid_burst.sh`) support enabling Horizontal Pod Autoscalers (`ENABLE_HPA`) targeting the warm pool and GKE `CapacityBuffer` (`ENABLE_CAPACITY_BUFFER`) resources to provision standby node capacity [dev/load-test/test-recipes/README-rapid-burst.md:83-122]().

Sources: [dev/load-test/test-recipes/README-rapid-burst.md:1-123](), [dev/load-test/test-recipes/rapid-burst-test.yaml:1-171]()

### Warmpool Burst and Cold-Start Testing (`warmpool-burst-test.yaml`)
The warmpool burst recipe measures both warm pool acquisition throughput and cold-start fallback latency [dev/load-test/test-recipes/warmpool-burst-test.yaml:1-144]().

1.  **Infrastructure Setup**: Deploys warm and cold sandbox templates and warm pools (`warmpool-0` with `replicas: $replicas`, and `cold-warmpool-0` with `replicas: 0`) [dev/load-test/test-recipes/warmpool-burst-test.yaml:19-55]().
2.  **Warm Pool Drain**: Claims all pre-warmed sandboxes concurrently (`Drain Pool`) [dev/load-test/test-recipes/warmpool-burst-test.yaml:58-73]().
3.  **Cold Start Measurement**: Initiates a `ColdAcquisitionLatency` measurement using `PodStartupLatency` while executing cold claims against `cold-warmpool-0` [dev/load-test/test-recipes/warmpool-burst-test.yaml:74-108]().
4.  **Cleanup**: Scales down all claims and deletes templates/warm pools [dev/load-test/test-recipes/warmpool-burst-test.yaml:110-144]().

Sources: [dev/load-test/test-recipes/warmpool-burst-test.yaml:1-144]()

### Code-to-System Mapping: Load Testing & Test Recipes
The following diagram connects CL2 test recipes and orchestration scripts to Kubernetes custom resources and measurement systems.

Title: "Load Testing and Test Recipe Architecture"
```mermaid
graph TD
    subgraph "Orchestration & Recipes"
    RunRapid["run_rapid_burst.sh"]
    RapidYaml["rapid-burst-test.yaml"]
    WarmpoolYaml["warmpool-burst-test.yaml"]
    BaseLoadTest["agent-sandbox-load-test.yaml"]
    end

    subgraph "Kubernetes Resources"
    SandboxTemplate["SandboxTemplate"]
    SandboxWarmPool["SandboxWarmPool"]
    SandboxClaim["SandboxClaim"]
    HPA["HorizontalPodAutoscaler"]
    CapBuffer["CapacityBuffer (GKE)"]
    end

    subgraph "Observability & Metrics"
    Prometheus["Prometheus Server"]
    StartupLatency["agent_sandbox_claim_startup_latency_ms"]
    ControllerLatency["agent_sandbox_claim_controller_startup_latency_ms"]
    end

    RunRapid --> RapidYaml
    RapidYaml --> SandboxTemplate
    RapidYaml --> SandboxWarmPool
    RapidYaml --> SandboxClaim
    RapidYaml --> HPA
    RapidYaml --> CapBuffer
    WarmpoolYaml --> SandboxTemplate
    WarmpoolYaml --> SandboxWarmPool
    WarmpoolYaml --> SandboxClaim
    
    Prometheus --> StartupLatency
    Prometheus --> ControllerLatency
    RapidYaml --> Prometheus
```
Sources: [dev/load-test/test-recipes/README-rapid-burst.md:1-123](), [dev/load-test/test-recipes/rapid-burst-test.yaml:1-171](), [dev/load-test/test-recipes/warmpool-burst-test.yaml:1-144]()

---

## Stress Test Harness and Benchmarking

The Go-based `stress` test harness provides high-concurrency performance analysis of the Sandbox controller under continuous churn across multi-phase workloads (`fill`, `probe`, `throughput`, `claims-warm`).

### Key Harness Components
*   **`Tracker`**: Correlates controller watch events with active sandboxes, tracking precise lifecycle timestamps (`PodScheduled`, `PodReady`, `SandboxReady`) [dev/load-test/README.md:1-75]().
*   **Prometheus Scraper (`promScraper`)**: Periodically scrapes control plane components (API server, controller manager, etcd, kubelets) and dumps telemetry to compressed JSONL files (`metrics.jsonl.gz`) [dev/load-test/README.md:1-75]().
*   **Reporting Tool (`generate_report.py`)**: Utilizes DuckDB to process test metrics and audit logs, generating summary JSON files and performance reports [dev/load-test/README.md:1-75]().

Sources: [dev/load-test/README.md:1-75]()

---

# Page: Stress Harness, Benchmarks, and Reporting

# Stress Harness, Benchmarks, and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/ci/periodics/benchmarks-kops-gcp-cilium](dev/ci/periodics/benchmarks-kops-gcp-cilium)
- [dev/ci/periodics/benchmarks-kops-gcp-kindnet](dev/ci/periodics/benchmarks-kops-gcp-kindnet)
- [dev/ci/presubmits/benchmarks-kops-gcp-cilium](dev/ci/presubmits/benchmarks-kops-gcp-cilium)
- [dev/ci/presubmits/shared/scrape_controller_metrics.py](dev/ci/presubmits/shared/scrape_controller_metrics.py)
- [dev/ci/presubmits/shared/test_scrape_controller_metrics.py](dev/ci/presubmits/shared/test_scrape_controller_metrics.py)
- [dev/ci/presubmits/test-e2e-scalability-kwok](dev/ci/presubmits/test-e2e-scalability-kwok)
- [test/benchmarks/config/agent-sandbox-continuous-burst.yaml](test/benchmarks/config/agent-sandbox-continuous-burst.yaml)
- [test/benchmarks/config/cluster-loader-sandbox-claim.yaml](test/benchmarks/config/cluster-loader-sandbox-claim.yaml)
- [test/benchmarks/config/cluster-loader-sandbox-template.yaml](test/benchmarks/config/cluster-loader-sandbox-template.yaml)
- [test/benchmarks/config/cluster-loader-sandbox-warmpool-custom.yaml](test/benchmarks/config/cluster-loader-sandbox-warmpool-custom.yaml)
- [test/benchmarks/config/monitor/agent-sandbox-controller-monitor.yaml](test/benchmarks/config/monitor/agent-sandbox-controller-monitor.yaml)
- [test/benchmarks/config/monitor/pprof-config.yaml](test/benchmarks/config/monitor/pprof-config.yaml)
- [test/benchmarks/scenarios/benchmarks-kops-gcp/node-exporter.yaml](test/benchmarks/scenarios/benchmarks-kops-gcp/node-exporter.yaml)
- [test/benchmarks/scenarios/benchmarks-kops-gcp/run](test/benchmarks/scenarios/benchmarks-kops-gcp/run)
- [test/stress/generate-report/download_results.py](test/stress/generate-report/download_results.py)
- [test/stress/generate-report/generate_report.py](test/stress/generate-report/generate_report.py)
- [test/stress/generate-report/static/flamegraph.js](test/stress/generate-report/static/flamegraph.js)
- [test/stress/generate-report/static/metrics-explorer.js](test/stress/generate-report/static/metrics-explorer.js)
- [test/stress/generate-report/static/report.css](test/stress/generate-report/static/report.css)
- [test/stress/generate-report/static/report.js](test/stress/generate-report/static/report.js)
- [test/stress/generate-report/templates/agent-sandbox-controller.html](test/stress/generate-report/templates/agent-sandbox-controller.html)
- [test/stress/generate-report/templates/apiserver.html](test/stress/generate-report/templates/apiserver.html)
- [test/stress/generate-report/templates/base.html](test/stress/generate-report/templates/base.html)
- [test/stress/generate-report/templates/capacity.html](test/stress/generate-report/templates/capacity.html)
- [test/stress/generate-report/templates/cilium.html](test/stress/generate-report/templates/cilium.html)
- [test/stress/generate-report/templates/cri.html](test/stress/generate-report/templates/cri.html)
- [test/stress/generate-report/templates/etcd.html](test/stress/generate-report/templates/etcd.html)
- [test/stress/generate-report/templates/metrics.html](test/stress/generate-report/templates/metrics.html)
- [test/stress/generate-report/templates/nodes.html](test/stress/generate-report/templates/nodes.html)
- [test/stress/generate-report/templates/pprof.html](test/stress/generate-report/templates/pprof.html)
- [test/stress/generate-report/templates/ratelimits.html](test/stress/generate-report/templates/ratelimits.html)
- [test/stress/main.go](test/stress/main.go)
- [test/stress/phase.go](test/stress/phase.go)
- [test/stress/phaseconfig_test.go](test/stress/phaseconfig_test.go)
- [test/stress/phases.go](test/stress/phases.go)
- [test/stress/pprof.go](test/stress/pprof.go)
- [test/stress/promscrape.go](test/stress/promscrape.go)
- [test/stress/stats.go](test/stress/stats.go)
- [test/stress/stats_test.go](test/stress/stats_test.go)
- [test/stress/sustained.go](test/stress/sustained.go)
- [test/stress/sustained_test.go](test/stress/sustained_test.go)
- [test/stress/tracker.go](test/stress/tracker.go)

</details>



This page details the stress testing, benchmarking, and reporting subsystem of `agent-sandbox`. This architecture encompasses the Go-based load testing harness (`test/stress`), automated kOps GCP benchmark runner scripts (`test/benchmarks/scenarios/benchmarks-kops-gcp`), KWOK scalability presubmits (`dev/ci/presubmits/test-e2e-scalability-kwok`), Prometheus/controller metric scraper validation (`dev/ci/presubmits/shared/scrape_controller_metrics.py`), and the DuckDB-powered HTML report generator [test/stress/main.go:15-39](), [test/benchmarks/scenarios/benchmarks-kops-gcp/run:16-20](), [dev/ci/presubmits/test-e2e-scalability-kwok:1-35](), [test/stress/generate-report/generate_report.py:16-26]().

---

## 1. Go Stress Harness (`test/stress`)

The Go stress harness is a load-testing tool engineered to evaluate control plane performance, throughput limits, and latency profiles of the Sandbox controller across various cluster operational states [test/stress/main.go:15-39]().

### Architecture and Execution Phases

The harness accepts an ordered list of phase arguments via `--phases` [test/stress/main.go:17-28](). Each phase type models a distinct operational regime implemented in `phases.go` [test/stress/phases.go:1-649]() and driven by `stressTest` [test/stress/phases.go:32-61]():
*   **`fill`**: Launches long-running background sandboxes until the target count is reached via `runFillPhase`, ensuring subsequent phases measure a cluster running at steady-state scale [test/stress/main.go:19-20](), [test/stress/phases.go:135-168]().
*   **`fill-pct:N`**: Like `fill`, but tops the cluster up to N% total worker pod utilization (counting pre-existing pods and earlier fills), so later phases measure a cluster running near capacity [test/stress/main.go:20-22]().
*   **`probe`**: Low-concurrency launches measuring clean per-sandbox launch latency [test/stress/main.go:23]().
*   **`throughput-mif:N`**: Closed-loop churn capped at N in-flight, measuring sustained ready/sec [test/stress/main.go:24]().
*   **`claims-warm`**: Fires `SandboxClaim` resources simultaneously against a fully provisioned `SandboxWarmPool`, measuring claim creation-to-Ready latency [test/stress/tracker.go:42-45]().
*   **`claims-warm-sustained`**: Streams `SandboxClaims` at a target rate with Poisson jitter against continuously replenished warm pools, measuring latency degradation over time [test/stress/tracker.go:46-50]().

### Core Data Structures, Tracker, and Prometheus Scraping

The harness tracks execution parameters and milestone records using several primary structures defined across `main.go`, `tracker.go`, `stats.go`, and `promscrape.go`:

*   **`Config`**: Captures CLI flags including `--namespace`, `--output-dir`, `--image`, `--create-concurrency`, and `--phases` [test/stress/main.go:142-165]().
*   **`SandboxRecord`**: Tracks lifecycle milestones for an individual sandbox or claim [test/stress/tracker.go:99-154](). It records client-observed timestamps (`CreateCalled`, `CreateReturned`, `PodCreated`, `PodScheduled`, `PodRunning`, `PodReady`, `SandboxReady`, `SandboxDeleted`) and server timestamps (`ServerSandboxCreated`, `ServerPodCreated`, etc.) [test/stress/tracker.go:131-150]().
*   **`Tracker`**: Thread-safe registry that maps namespaced names to `SandboxRecord` entries, using `Future[T]` constructs to synchronize goroutines [test/stress/tracker.go:56-93]().
*   **`LatencyBreakdown`**: Deconstructs launch latency into components such as `CreateAck`, `CreateToPodCreated`, `PodCreatedToScheduled`, `ScheduledToPodRunning`, `PodRunningToPodReady`, and `PodReadyToSandboxReady` [test/stress/stats.go:100-107]().
*   **`promScraper`**: Periodically scrapes control-plane and controller Prometheus metrics endpoints via API server proxy, writing compressed NDJSON streams into `metrics.jsonl.gz` [test/stress/promscrape.go:57-96](). It resolves target pods dynamically via `resolveSources()` [test/stress/promscrape.go:126-178]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        MainDriver["Main Driver"] --> ConfigSystem["Test Configuration"]
        MainDriver --> PhaseExec["Phase Execution Engine"]
        PhaseExec --> RecordTracker["Milestone Tracker"]
        PhaseExec --> PromScraper["Prometheus Scraper"]
    end

    subgraph "Code Entity Space"
        ConfigSystem["ConfigStruct{Config struct}"]
        ConfigSystem -- "test/stress/main.go:142-165" --> ConfigStruct["Config"]
        PhaseExec["StressTestStruct{stressTest struct}"]
        PhaseExec -- "test/stress/phases.go:32-61" --> StressTestStruct["stressTest"]
        RecordTracker["TrackerStruct{Tracker struct}"]
        RecordTracker -- "test/stress/tracker.go:56-93" --> TrackerStruct["Tracker"]
        RecordTracker --> SandboxRec["SandboxRec{SandboxRecord struct}"]
        SandboxRec -- "test/stress/tracker.go:99-154" --> SandboxRecordStruct["SandboxRecord"]
        PromScraper["PromScraperStruct{promScraper struct}"]
        PromScraper -- "test/stress/promscrape.go:57-96" --> PromScraperStruct["promScraper"]
    end
```
Sources: [test/stress/main.go:40-165](), [test/stress/phases.go:32-61](), [test/stress/tracker.go:56-154](), [test/stress/promscrape.go:57-96]()

---

## 2. Benchmark Scenarios & CI Infrastructure: kOps on GCP (`test/benchmarks/scenarios/benchmarks-kops-gcp`)

The benchmark harness under `test/benchmarks/scenarios/benchmarks-kops-gcp/run` provisions a fully managed Kubernetes cluster on Google Cloud Platform using kOps to execute high-scale stress and conformance runs [test/benchmarks/scenarios/benchmarks-kops-gcp/run:16-38]().

### Deployment Workflow and Configuration

The shell automation performs the following sequence:
1.  **Tooling Installation**: Installs `kops` (`v1.36.0`) and `resourcectl` into a temporary binary directory [test/benchmarks/scenarios/benchmarks-kops-gcp/run:35-43]().
2.  **Project & Registry Setup**: Acquires a GCP project ID (via Boskos or `gcloud`) and pushes images (`agent-sandbox-controller`, `chrome-sandbox`) to a private registry [test/benchmarks/scenarios/benchmarks-kops-gcp/run:47-85]().
3.  **Cluster Provisioning**: Generates a kOps cluster spec on GCE with configurable CNI plugins (`cilium` vs `kindnet`), worker node counts (`STRESS_NODE_COUNT`), and control-plane sizing (`STRESS_CONTROL_PLANE_SIZE`) [test/benchmarks/scenarios/benchmarks-kops-gcp/run:127-164]().
4.  **Teardown Trap**: Guarantees cluster deletion and resource cleanup via `resourcectl` upon test exit [test/benchmarks/scenarios/benchmarks-kops-gcp/run:105-122]().

### CI Presubmits and Periodics

The codebase maintains automated validation pipelines comparing network performance and control plane overhead:
*   **Presubmits**: `dev/ci/presubmits/benchmarks-kops-gcp-cilium`, `dev/ci/presubmits/shared/scrape_controller_metrics.py`
*   **Periodics**: `dev/ci/periodics/benchmarks-kops-gcp-kindnet`, `dev/ci/periodics/benchmarks-kops-gcp-cilium`

Sources: [test/benchmarks/scenarios/benchmarks-kops-gcp/run:16-176](), [dev/ci/presubmits/shared/scrape_controller_metrics.py:94-124]()

---

## 3. KWOK Scalability Presubmit (`dev/ci/presubmits/test-e2e-scalability-kwok`)

To evaluate controller and claim scalability without incurring the cloud costs of hundreds of real GKE/GCE nodes, the repository provides the KWOK-based scalability presubmit (`test-e2e-scalability-kwok`) [dev/ci/presubmits/test-e2e-scalability-kwok:1-35]().

### Execution Flow and Cluster Simulation

1.  **KWOK Deployment**: Installs `kwokctl` (`v0.6.0`) and creates a simulated control plane with disabled QPS limits and relaxed etcd persistence (`unsafe-no-fsync=true`) [dev/ci/presubmits/test-e2e-scalability-kwok:70-125]().
2.  **Node Scaling**: Scales simulated nodes (default: `100` nodes) and assigns control-plane roles [dev/ci/presubmits/test-e2e-scalability-kwok:131-134]().
3.  **ClusterLoader2 Integration**: Clones and builds ClusterLoader2 (`clusterloader2`) from `kubernetes/perf-tests` to drive synthetic load [dev/ci/presubmits/test-e2e-scalability-kwok:83-94]().
4.  **Controller Tuning**: Runs the `agent-sandbox-controller` with aggressively tuned API concurrency and worker limits [dev/ci/presubmits/test-e2e-scalability-kwok:149-155]().

Sources: [dev/ci/presubmits/test-e2e-scalability-kwok:21-160]()

---

## 4. HTML Report Generator, Flamegraphs, and Metrics Explorer (`test/stress/generate-report`)

The Python-based report generator (`generate_report.py`) processes raw telemetry files (`metrics.jsonl`, `watch.jsonl.gz`, `sandboxes.jsonl`) into a structured, self-contained HTML report bundle using DuckDB and Jinja2 [test/stress/generate-report/generate_report.py:16-26]().

### Data Processing Pipeline with DuckDB

DuckDB scans newline-delimited JSON log files using explicit SQL schemas defined in `METRICS_COLUMNS`, `WATCH_COLUMNS`, and `SANDBOXES_COLUMNS` via `json_scan()` to prevent schema drift errors [test/stress/generate-report/generate_report.py:34-60](). Cumulative counters are processed through `_counter_deltas_cte()` which computes per-stream deltas while dropping counter resets [test/stress/generate-report/generate_report.py:61-93](). Aggregations are performed using helper functions like `metrics_by_phase()` and `metrics_timeseries()` [test/stress/generate-report/generate_report.py:96-157]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        JSONFiles["Newline-Delimited JSON Telemetry"] --> DuckDBEngine["DuckDB SQL Engine"]
        DuckDBEngine --> TemplateRenderer["Jinja2 Template Engine"]
        TemplateRenderer --> HTMLOutput["HTML Report Bundle"]
    end

    subgraph "Code Entity Space"
        JSONFiles["JSONLogFiles{metrics.jsonl, watch.jsonl.gz, sandboxes.jsonl}"]
        JSONFiles -- "read_json" --> ScanFunc["json_scan(){json_scan() function}"]
        ScanFunc -- "test/stress/generate-report/generate_report.py:44-47" --> ScanFunc
        ScanFunc --> CteFunc["_counter_deltas_cte(){_counter_deltas_cte() function}"]
        CteFunc -- "test/stress/generate-report/generate_report.py:61-93" --> CteFunc
        CteFunc --> AggFunc["MetricsAggregations{metrics_by_phase(), metrics_timeseries()}"]
        AggFunc -- "test/stress/generate-report/generate_report.py:96-157" --> AggFunc
        AggFunc --> JinjaEnv["JinjaEnvironment{Jinja2 Environment}"]
        JinjaEnv -- "test/stress/generate-report/generate_report.py:25" --> JinjaEnv
        JinjaEnv --> BaseHtml["BaseHtmlTemplate{base.html}"]
        BaseHtml -- "test/stress/generate-report/templates/base.html" --> BaseHtml
    end
```
Sources: [test/stress/generate-report/generate_report.py:16-157](), [test/stress/generate-report/templates/base.html:1-92]()

### Flamegraphs and Interactive UI

The reporting interface (`templates/pprof.html`) integrates `d3-flame-graph` to render CPU profiles parsed from pprof protobuf bytes [test/stress/generate-report/templates/pprof.html:24-55](). Users can search for specific functions, inspect inclusive versus self-time CPU percentages, and dynamically switch between captured profiles [test/stress/generate-report/templates/pprof.html:57-140](). The styling adheres to a high-contrast warm palette defined in `report.css` [test/stress/generate-report/static/report.css:17-31](). Additionally, `scrape_controller_metrics.py` parses Prometheus histograms to validate startup latency SLOs and emit JUnit XML test reports [dev/ci/presubmits/shared/scrape_controller_metrics.py:24-124]().

The `ratelimits.html` template displays client-side API throttling and API Priority & Fairness (APF) wait times. It uses JavaScript to render interactive charts and tables, providing insights into potential bottlenecks. The `limiter_regime_ops` data is used to determine if a component's rate limiter is "queueing", "pacing", or "bursty" [test/stress/generate-report/templates/ratelimits.html:103-118]().

```mermaid
graph TD
    subgraph "Report Generation"
        A[Raw Telemetry Files] --> B{generate_report.py}
        B --> C[DuckDB Processing]
        C --> D[Jinja2 Templating]
        D --> E[HTML Report Bundle]
    end

    subgraph "HTML Report Structure"
        E --> F[base.html]
        F --> G[pprof.html (Flamegraphs)]
        F --> H[ratelimits.html (API Rate Limiting)]
        F --> I[metrics.html (Metric Explorer)]
        F --> J[report.css (Styling)]
        F --> K[report.js (Interactive Elements)]
    end

    subgraph "Metrics Validation"
        L[Controller Metrics Endpoint] --> M{scrape_controller_metrics.py}
        M --> N[Prometheus Histogram Parsing]
        N --> O[Latency SLO Validation]
        O --> P[JUnit XML Report]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [test/stress/generate-report/templates/base.html:17-92](), [test/stress/generate-report/templates/pprof.html:24-142](), [test/stress/generate-report/templates/ratelimits.html:17-119](), [test/stress/generate-report/static/report.css:17-75](), [dev/ci/presubmits/shared/scrape_controller_metrics.py:24-124]()

---

# Page: Build, CI/CD, and Release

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

# Page: Build and Deployment Tooling

# Build and Deployment Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [cloudbuild.yaml](cloudbuild.yaml)
- [dev/ci/periodics/test-load-test](dev/ci/periodics/test-load-test)
- [dev/ci/presubmits/test-e2e](dev/ci/presubmits/test-e2e)
- [dev/ci/presubmits/test-unit](dev/ci/presubmits/test-unit)
- [dev/ci/shared/runner.py](dev/ci/shared/runner.py)
- [dev/tools/build-date](dev/tools/build-date)
- [dev/tools/create-kind-cluster](dev/tools/create-kind-cluster)
- [dev/tools/deploy-kind](dev/tools/deploy-kind)
- [dev/tools/deploy-to-kube](dev/tools/deploy-to-kube)
- [dev/tools/deploy_kind_test.py](dev/tools/deploy_kind_test.py)
- [dev/tools/latest-published-tag](dev/tools/latest-published-tag)
- [dev/tools/latest_published_tag_test.py](dev/tools/latest_published_tag_test.py)
- [dev/tools/push-images](dev/tools/push-images)
- [dev/tools/push_images_test.py](dev/tools/push_images_test.py)
- [dev/tools/requirements.txt](dev/tools/requirements.txt)
- [dev/tools/resourcectl/main.go](dev/tools/resourcectl/main.go)
- [dev/tools/resourcectl/main_test.go](dev/tools/resourcectl/main_test.go)
- [dev/tools/shared/utils.py](dev/tools/shared/utils.py)
- [dev/tools/test-e2e](dev/tools/test-e2e)
- [docs/testing.md](docs/testing.md)
- [examples/agentclientprotocol/README.md](examples/agentclientprotocol/README.md)
- [examples/agentclientprotocol/main.go](examples/agentclientprotocol/main.go)
- [examples/agentclientprotocol/main_test.go](examples/agentclientprotocol/main_test.go)
- [examples/agentclientprotocol/pkg/acp/client.go](examples/agentclientprotocol/pkg/acp/client.go)
- [examples/agentclientprotocol/pkg/acp/jsonrpc.go](examples/agentclientprotocol/pkg/acp/jsonrpc.go)
- [examples/agentclientprotocol/pkg/acp/jsonrpc_test.go](examples/agentclientprotocol/pkg/acp/jsonrpc_test.go)
- [examples/agentclientprotocol/pkg/acp/types.go](examples/agentclientprotocol/pkg/acp/types.go)
- [examples/chrome-sandbox/Dockerfile](examples/chrome-sandbox/Dockerfile)
- [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go](examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go)
- [examples/chrome-sandbox/go.mod](examples/chrome-sandbox/go.mod)
- [examples/chrome-sandbox/go.sum](examples/chrome-sandbox/go.sum)
- [examples/chrome-sandbox/run-test](examples/chrome-sandbox/run-test)
- [examples/chrome-sandbox/scripts/start-chrome](examples/chrome-sandbox/scripts/start-chrome)
- [examples/sandboxed-tools/cmd/acp-server/k8s/acp-server.yaml](examples/sandboxed-tools/cmd/acp-server/k8s/acp-server.yaml)
- [examples/sandboxed-tools/cmd/acp-server/main.go](examples/sandboxed-tools/cmd/acp-server/main.go)
- [examples/sandboxed-tools/go.sum](examples/sandboxed-tools/go.sum)
- [site/go.mod](site/go.mod)
- [test/e2e/README.md](test/e2e/README.md)

</details>



The purpose of this page is to cover the Python-based build and deployment scripts, container image definitions, Go `ldflags` version injection mechanisms, and developer tooling used across the `agent-sandbox` codebase. These utilities abstract away the complexities of multi-platform container compilation, local `kind` cluster provisioning, manifest hydration, and static verification.

---

## Version Injection and Go Ldflags

Binaries compiled for `agent-sandbox` embed version and build metadata (`gitVersion`, `gitSHA`, and `buildDate`) via Go linker flags (`-ldflags`). This metadata is defined in `internal/version` and injected during both local compilation (`Makefile`) and container image builds (`Dockerfile`).

### Implementation Details
- **Version Package & Ldflags**: The `Makefile` defines `GIT_VERSION`, `GIT_SHA`, and `BUILD_DATE` using git commands and helper scripts, assembling them into `LD_FLAGS` [Makefile:69-75](). These flags populate variables in `sigs.k8s.io/agent-sandbox/internal/version`.
- **Dockerfile Build Arguments**: Container builds accept `GIT_VERSION`, `GIT_SHA`, and `BUILD_DATE` as `ARG` directives, passing them directly into the `go build -ldflags` invocation [Dockerfile:9-11]().
- **Push Script Integration**: The `push-images` script queries the repository state through `utils` helper functions and constructs `--build-arg` flags for every container build [dev/tools/push-images:25-34]().

Title: Version Injection Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Git Repository State"]
        B["Makefile Build Targets"]
        C["Container Image Build"]
    end

    subgraph "Code Entity Space"
        A -->|git describe/sha| Utils["dev/tools/shared/utils.py"]
        Utils -->|git_describe/git_sha/build_date| Make["Makefile: LD_FLAGS"]
        Utils -->|_get_version_build_args()| Push["dev/tools/push-images"]
        Make -->|go build -ldflags| Binaries["bin/manager, bin/sandbox-router, bin/sandboxd"]
        Push -->|--build-arg| Dockerfile["Dockerfile"]
        Dockerfile -->|go build -ldflags| ContainerBinary["/agent-sandbox-controller"]
    end
```

Sources: [Makefile:69-91](), [Dockerfile:9-29](), [dev/tools/push-images:25-34](), [dev/tools/shared/utils.py:46-121]()

---

## Shared Utilities and Boilerplate

Core logic for repository traversal, command execution, and code style governance is centralized under `dev/tools/shared/`.

### Key Utility Functions (`dev/tools/shared/utils.py`)
- **`git_describe()`**: Executes `git describe --always --dirty` and validates the output against a strict alphanumeric regex (`_SAFE_VERSION_RE`) to prevent shell injection during image builds [dev/tools/shared/utils.py:32-51]().
- **`git_sha()`**: Retrieves the short git commit hash for `HEAD` [dev/tools/shared/utils.py:54-59]().
- **`build_date()`**: Determines the build timestamp in RFC3339 UTC format. If the repository is clean, it uses the HEAD commit date; if dirty, it inspects file modification times (`mtime`) of changed files [dev/tools/shared/utils.py:62-121]().
- **`get_repo_root()`**: Resolves the absolute path of the repository root directory by walking up from the tools module location [dev/tools/shared/utils.py:148-152]().
- **`kind_env()`**: Dynamically injects `KIND_EXPERIMENTAL_PROVIDER=podman` when Podman is selected as the container engine [dev/tools/shared/utils.py:160-175]().

Sources: [dev/tools/shared/utils.py:1-175]()

---

## Image Management: push-images and Dockerfiles

Container images in `agent-sandbox` are built using multi-stage Dockerfiles and orchestrated by the `push-images` Python script [dev/tools/push-images:1-168]().

### Container Definitions
- **Root Dockerfile (`Dockerfile`)**: Builds the core `agent-sandbox-controller` using a multi-arch compatible Go builder stage (`golang:1.27.1`) on top of a distroless static base (`gcr.io/distroless/static-debian13:nonroot`) [Dockerfile:3-37]().
- **Chrome Sandbox (`examples/chrome-sandbox/Dockerfile`)**: Implements a secure browser execution environment. It cross-compiles the entrypoint binary via `--platform=$BUILDPLATFORM` to avoid QEMU emulation overhead, installs Chromium, Tigervnc server, and configures a non-root `chrome` user [examples/chrome-sandbox/Dockerfile:6-69]().

### push-images Implementation
The `push-images` script automates image discovery, version injection, and local/remote registry distribution:
- **Container Engine Routing**: Supports both Docker (via `buildx` multi-arch `linux/amd64,linux/arm64`) and Podman (single-arch local builds) [dev/tools/push-images:37-118]().
- **Buildx Dockerfile Path Resolution**: The `build_and_push_image_with_docker_buildx` function correctly resolves the Dockerfile path relative to the build context (`cwd`) to handle cases where the build context is not the same as the Dockerfile's directory [dev/tools/push-images:107-114](). This is crucial for images like `sandbox-router-go` where the build context is the repo root but the Dockerfile is in a subdirectory [dev/tools/push_images_test.py:111-121]().
- **Kind Cluster Loading**: Automatically invokes `load_kind_image()` to push built images directly into a local `kind` cluster [dev/tools/push-images:124-157](). For Podman, it archives images using `podman save` into a temporary tarball and loads them via `kind load image-archive` [dev/tools/push-images:134-149]().

Title: Image Building and Loading Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Image Build Request"]
        B["Multi-Arch Buildx / Podman"]
        C["Kind Cluster Injection"]
    end

    subgraph "Code Entity Space"
        A --> Main["dev/tools/push-images:main()"]
        Main --> Engine{"args.container_engine"}
        Engine -- "docker" --> Buildx["build_and_push_image_with_docker_buildx()"]
        Engine -- "podman" --> Podman["build_image_with_podman()"]
        Buildx --> VersionArgs["_get_version_build_args()"]
        Podman --> Load["load_kind_image()"]
        Buildx --> Load
        Load --> Kind["kind load docker-image / image-archive"]
    end
```

Sources: [Dockerfile:1-37](), [examples/chrome-sandbox/Dockerfile:1-69](), [dev/tools/push-images:25-167](), [dev/tools/push_images_test.py:111-121]()

---

## Local Environment and Kind Cluster Management

Local development workflows rely on `create-kind-cluster` and `deploy-kind` wrapper scripts.

### create-kind-cluster (`dev/tools/create-kind-cluster`)
The `create-kind-cluster` script is a Python utility responsible for setting up a local Kubernetes cluster using `kind`.
- **Configuration Generation**: It generates a temporary `kind.x-k8s.io/v1alpha4` configuration with `kubeadmConfigPatches`.
- **Admission Plugins**: Enables critical admission plugins [dev/tools/create-kind-cluster:26-45]().
- **Kubelet Logging**: Configures kubelet logging verbosity [dev/tools/create-kind-cluster:26-45]().
- **Cluster Recreation**: Supports cluster recreation via `--recreate` [dev/tools/create-kind-cluster:65-96]().
- **Kubeconfig Export**: Exports `kubeconfig` to a target path [dev/tools/create-kind-cluster:120-127]().

### deploy-kind (`dev/tools/deploy-kind`)
The `deploy-kind` script orchestrates the deployment of the `agent-sandbox` components into a `kind` cluster.
- **Orchestration**: It calls `create-kind-cluster` to set up the cluster, then `push-images` to build and load images, and finally `deploy-to-kube` to apply Kubernetes manifests.
- **Skip Build**: The `SKIP_BUILD=true` environment variable allows deploying pre-published images from `registry.k8s.io/agent-sandbox/` without local building.
- **Environment Variable Control**: Helper functions parse environment variables to control deployment behavior, enabling flexible configuration via `Makefile` variables.

Sources: [dev/tools/create-kind-cluster:1-129](), [Makefile:92-114]()

---

## Manifest Hydration and Deployment (`deploy-to-kube`)

The `deploy-to-kube` script processes raw Kubernetes YAML manifests, resolving image references and applying them to a target cluster [dev/tools/deploy-to-kube:1-161]().

### Key Mechanisms
- **Virtual Environment Self-Bootstrapping**: Automatically provisions a local `.venv` and installs `PyYAML` if missing, avoiding manual prerequisite setup [dev/tools/deploy-to-kube:24-77]().
- **Manifest Hydration (`find_and_replace_images`)**: Recursively traverses manifest documents to rewrite container image fields [dev/tools/deploy-to-kube:85-112]().
  - Replaces `:latest` image tags with the fully qualified registry prefix and active build tag [dev/tools/deploy-to-kube:98-104]().
  - Resolves `ko://` references into production registry image paths [dev/tools/deploy-to-kube:105-110]().
- **Controller Flag Injection (`append_controller_flags`)**: Dynamically appends extra CLI arguments to the `agent-sandbox-controller` Deployment spec [dev/tools/deploy-to-kube:116-131]().

Sources: [dev/tools/deploy-to-kube:24-131]()

---

## Maintenance, Verification, and Utility Tools

The repository includes specialized CLI tools under `dev/tools/` for static analysis and tag resolution:
- **`lint-go`**: Runs static linters and `go vet` across all discovered Go modules [Makefile:140-147]().
- **`resourcectl`**: A utility tool (`dev/tools/resourcectl/main.go`) for managing and auditing custom resources and allocations, including Boskos resource acquisition, heartbeat keeping, and thread-safe local state file locking [dev/tools/resourcectl/main.go:39-228](). The `BoskosResource` struct holds information about acquired resources, including `Name`, `Type`, `HeartbeatPID`, `Owner`, and an optional `Key` [dev/tools/resourcectl/main.go:47-59](). The `ReleaseFromBoskos` method handles releasing resources back to Boskos [dev/tools/resourcectl/main.go:62-96]().
- **`latest-published-tag`**: Queries container registries to determine the most recent stable release tag for skipping local builds during quick deployments.

Sources: [Makefile:140-155](), [dev/tools/resourcectl/main.go:39-228](), [dev/tools/resourcectl/main.go:47-59](), [dev/tools/resourcectl/main.go:62-96]()

---

# Page: CI Automation and Code Generation

# CI Automation and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fix-flakes/SKILL.md](.agents/skills/fix-flakes/SKILL.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-analytics.yml](.github/workflows/pr-analytics.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [codegen.go](codegen.go)
- [dev/ci/presubmits/shared/test_autogen_up_to_date.py](dev/ci/presubmits/shared/test_autogen_up_to_date.py)
- [dev/ci/presubmits/test-autogen-up-to-date](dev/ci/presubmits/test-autogen-up-to-date)
- [dev/tools/auto-tag](dev/tools/auto-tag)
- [dev/tools/bump-chart-version](dev/tools/bump-chart-version)
- [dev/tools/fix-boilerplate](dev/tools/fix-boilerplate)
- [dev/tools/fix-go-format](dev/tools/fix-go-format)
- [dev/tools/fix-gomod](dev/tools/fix-gomod)
- [dev/tools/flake-fix](dev/tools/flake-fix)
- [dev/tools/flake-report](dev/tools/flake-report)
- [dev/tools/flake_report_test.py](dev/tools/flake_report_test.py)
- [dev/tools/generate-release-notes](dev/tools/generate-release-notes)
- [dev/tools/pr-failure-summary](dev/tools/pr-failure-summary)
- [dev/tools/release](dev/tools/release)
- [dev/tools/release-python](dev/tools/release-python)
- [dev/tools/shared/git_ops.py](dev/tools/shared/git_ops.py)
- [dev/tools/shared/golang.py](dev/tools/shared/golang.py)
- [dev/tools/shared/headers.py](dev/tools/shared/headers.py)
- [dev/tools/shared/headers_test.py](dev/tools/shared/headers_test.py)
- [dev/tools/tag-promote-images](dev/tools/tag-promote-images)
- [dev/tools/tag_promote_images_test.py](dev/tools/tag_promote_images_test.py)
- [dev/tools/update-go-dependency](dev/tools/update-go-dependency)
- [dev/tools/verify-chart-version](dev/tools/verify-chart-version)
- [dev/tools/verify_chart_version_test.py](dev/tools/verify_chart_version_test.py)
- [docs/development.md](docs/development.md)
- [examples/agentclientprotocol/go.mod](examples/agentclientprotocol/go.mod)
- [examples/aio-sandbox/README.md](examples/aio-sandbox/README.md)
- [examples/aio-sandbox/aio-sandbox.yaml](examples/aio-sandbox/aio-sandbox.yaml)
- [examples/aio-sandbox/main.py](examples/aio-sandbox/main.py)
- [examples/containarium-execution-scoped-token/Dockerfile](examples/containarium-execution-scoped-token/Dockerfile)
- [examples/containarium-ssh-sandbox/Dockerfile](examples/containarium-ssh-sandbox/Dockerfile)
- [examples/envd-sandbox/Dockerfile](examples/envd-sandbox/Dockerfile)
- [examples/sandboxed-tools/cmd/acp-server/Dockerfile](examples/sandboxed-tools/cmd/acp-server/Dockerfile)
- [examples/sandboxed-tools/go.mod](examples/sandboxed-tools/go.mod)
- [examples/sandboxed-tools/images/geminicli-toolbox/Dockerfile](examples/sandboxed-tools/images/geminicli-toolbox/Dockerfile)
- [examples/webhook-inject-timestamp/Dockerfile](examples/webhook-inject-timestamp/Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [netlify.toml](netlify.toml)
- [olm/.devcontainer/devcontainer.json](olm/.devcontainer/devcontainer.json)
- [site/.gitignore](site/.gitignore)
- [tools.mod](tools.mod)
- [tools.sum](tools.sum)

</details>



This page details the continuous integration (CI) presubmits, periodic runners, automated code generation pipelines (`codegen.go`), Go module and toolchain management (`go.mod`, `tools.mod`, `dev/tools/go.mod`), API linting, table-of-contents (TOC) verification, flake reporting tooling, the release pipeline (`tag-promote-images`, `release.yml`), Dependabot configuration (`dependabot.yml`), and GitHub Actions workflows [dev/ci/presubmits/test-autogen-up-to-date:1-1](), [.github/workflows/release.yml:1-171]().

Sources: [.github/workflows/release.yml:1-171](), [dev/ci/presubmits/test-autogen-up-to-date:1-1]()

---

## CI Presubmits and Validation Workflows

The project employs a strict "fail-fast" validation strategy. Generated files, dependencies, documentation indexes, and workflow syntax must remain fully synchronized with source definitions.

### Workflow Linting and Validation
*   **Workflow Linting**: GitHub Actions workflows are linted using `actionlint` within the `lint-workflows` job defined in [.github/workflows/ci.yml:9-16]().
*   **Documentation & KEP Verification**: The `check.yml` workflow enforces table-of-contents consistency across documentation files and KEPs using execution scripts such as `dev/tools/update-toc` and `dev/tools/verify-toc` [.github/workflows/check.yml:1-37]().

### Autogen-Up-To-Date Check
To prevent drift between source definitions and generated artifacts (such as CRDs, DeepCopy methods, RBAC manifests, and API clients), the CI pipeline validates repository state:
1.  Developers run code generation commands locally via `make fix-go-generate` [docs/development.md:39-41]() which triggers `//go:generate` annotations [codegen.go:1-29]().
2.  CI runners execute git diff validations. If any generated file changes post-generation, the build fails, ensuring all artifacts are checked into version control [docs/development.md:175-186]().

Title: "CIValidationFlow"
```mermaid
graph TD
    PR["PullRequestEvent"] --> CI["Workflow_ci.yml"]
    CI --> LW["ActionLint_lint-workflows"]
    CI --> CW["CheckWorkflow_check.yml"]
    CW --> VT["VerifyToc_dev/tools/verify-toc"]
    CW --> AG["AutogenCheck_fix-go-generate"]
    AG --> GD["GitDiffCheck_exit-code"]

    style CI fill:none,stroke:#000,stroke-width:2px
    style AG fill:none,stroke:#000,stroke-width:2px
```
Sources: [.github/workflows/ci.yml:9-16](), [.github/workflows/check.yml:1-37](), [codegen.go:1-29](), [docs/development.md:39-41](), [docs/development.md:175-186]()

---

## Code Generation and `codegen.go`

The project centralizes its code generation targets within `codegen.go`, establishing a single source of truth for Kubernetes controller-gen directives and client-side bindings [codegen.go:1-29]().

### Generator Tooling Matrix
| Generator Tool | Target Entity | Code Execution Path / Directive |
| :--- | :--- | :--- |
| `controller-gen` | DeepCopy Methods, CRD YAMLs | Invokes `sigs.k8s.io/controller-tools/cmd/controller-gen` for `api/` and `extensions/` [codegen.go:20-25]() |
| `controller-gen` | RBAC Rules | Generates cluster role manifests `rbac.generated.yaml` and `extensions-rbac.generated.yaml` [codegen.go:22-27]() |
| `client-gen` | Typed Go Clientsets, Informers, Listers | Invokes `./dev/tools/client-gen-go.sh` to build runtime client bindings [codegen.go:28-28]() |
| OLM Bundles | ClusterServiceVersion (CSV) | Maintains operator metadata syncing via `fix-olm-manifests` [codegen.go:29-29]() |

Title: "CodegenExecutionPipeline"
```mermaid
graph TD
    CG["CodegenGo_codegen.go"] --> CT["ControllerGen_controller-gen"]
    CG --> CGSH["ClientGenGo_client-gen-go.sh"]
    CG --> OLM["OlmSync_fix-olm-manifests"]
    
    CT --> CRD["GeneratedCRDs_api_extensions"]
    CT --> RBAC["GeneratedRBAC_rbac.generated.yaml"]
    CGSH --> CS["GoClientsets_clients_go"]
    OLM --> CSV["ClusterServiceVersion_olm"]

    style CG fill:none,stroke:#000,stroke-width:2px
    style CT fill:none,stroke:#000,stroke-width:2px
```
Sources: [codegen.go:1-29](), [tools.mod:110-116]()

---

## Go Module Management and Tooling Isolation

The project maintains multiple Go modules (root, examples, clients) and isolates heavy development tool dependencies in `tools.mod` and `dev/tools/go.mod` [go.mod:1-40](), [tools.mod:1-116](), [examples/sandboxed-tools/go.mod:1-18](), [examples/agentclientprotocol/go.mod:1-5]().

### Module Layout and Dependency Management
*   **Root Module (`go.mod`)**: Targets Go `1.26.0` with `toolchain go1.27.1`, managing dependencies for the core controller, extensions, and standard libraries [go.mod:1-40]().
*   **Tooling Isolation (`tools.mod`)**: Declares build tools such as `controller-gen`, `golangci-lint`, and `client-gen` to avoid polluting the core application's dependency graph [tools.mod:1-116]().
*   **Development Tools (`dev/tools/go.mod`)**: Houses auxiliary utilities like `benchstat`, `gotestsum`, `setup-envtest`, and `golangci-lint-kube-api-linter` [dev/tools/update-go-dependency:1-1]().

Sources: [go.mod:1-40](), [tools.mod:1-116](), [examples/sandboxed-tools/go.mod:1-18](), [examples/agentclientprotocol/go.mod:1-5](), [dev/tools/update-go-dependency:1-1]()

---

## API Linting and Documentation Verification

*   **API Linting**: The `lint-api` make target invokes `dev/tools/lint-api` to validate that Custom Resource Definition (CRD) schemas adhere to Kubernetes API conventions and structural schema rules [Makefile:139-141]().
*   **TOC Verification**: Documentation indexes and Table of Contents are programmatically checked via `dev/tools/verify-toc` and regenerated using `dev/tools/update-toc` [.github/workflows/check.yml:28-37]().
*   **Go Code Quality**: `fix-go-format` and `lint-go` enforce strict formatting, static analysis, and linter directives across all Go packages [dev/tools/fix-go-format:1-1](), [Makefile:131-133]().

Sources: [Makefile:131-141](), [.github/workflows/check.yml:28-37](), [dev/tools/fix-go-format:1-1]()

---

## Test Execution and Flake Reporting Tooling

To ensure stability across concurrent E2E test runs, specialized reporting and analysis tools parse test outputs to isolate flakes.

### Flake Analysis Tooling
*   **Flake Report (`dev/tools/flake-report`)**: Analyzes JUnit XML outputs and CI logs to identify flaky test signatures. It fetches TestGrid data, decodes run-length encoded statuses, and classifies red runs into categories like "aborted", "test_failure", "pretest_failure", "clone_failure", or "infra" [dev/tools/flake-report:16-186](). It can also update GitHub issues with `kind/flake` labels [dev/tools/flake-report:29-30]().
*   **Flake Fix & Pr Failure Summary (`dev/tools/flake-fix`, `dev/tools/pr-failure-summary`)**: Automates triage workflows and summarizes build failures for maintainers [dev/tools/flake-fix:1-1](), [dev/tools/pr-failure-summary:1-1]().

Title: "FlakeAnalysisPipeline"
```mermaid
graph TD
    TE["TestExecution_gotestsum"] --> JUnit["JUnitXMLArtifacts"]
    JUnit --> FR["FlakeReport_dev/tools/flake-report"]
    FR --> FF["FlakeFix_dev/tools/flake-fix"]
    FR --> PFS["PrFailureSummary_dev/tools/pr-failure-summary"]

    style FR fill:none,stroke:#000,stroke-width:2px
    style PFS fill:none,stroke:#000,stroke-width:2px
```
Sources: [dev/tools/flake-report:16-186](), [dev/tools/flake_report_test.py:15-164](), [dev/tools/flake-fix:1-1](), [dev/tools/pr-failure-summary:1-1]()

---

## Release Pipeline and Automation

Scheduled and manual releases are coordinated through GitHub Actions (`release.yml`) and container promotion scripts [.github/workflows/release.yml:1-171]().

### Release Workflow Execution
1.  **Triggering**: Scheduled weekly (Thursdays at 17:00 UTC) or manually via `workflow_dispatch` with an optional `tag` input [.github/workflows/release.yml:5-18]().
2.  **Tagging**: `./dev/tools/auto-tag` determines the appropriate patch increment or uses the specified manual tag [dev/tools/auto-tag:1-1](), [.github/workflows/release.yml:61-66]().
3.  **Promotion**: `make release-promote` invokes `dev/tools/tag-promote-images`, which polls the staging container registry (`us-central1-docker.pkg.dev/k8s-staging-images/agent-sandbox`) for image digests matching `vYYYYMMDD-<git-tag>-main` and updates upstream `kubernetes/k8s.io` manifests [dev/tools/tag-promote-images:26-36](), [.github/workflows/release.yml:70-74](). The `tag-promote-images` script polls image digests for up to 90 minutes [dev/tools/tag-promote-images:115-135]() and updates `images.yaml` [dev/tools/tag-promote-images:139-181]().
4.  **PyPI Publication**: The `.github/workflows/pypi-publish.yml` workflow builds and publishes the Python client (`k8s-agent-sandbox`) to PyPI using Trusted Publishing via OpenID Connect (`id-token: write`) [.github/workflows/pypi-publish.yml:76-127]().

Title: "ReleaseAutomationPipeline"
```mermaid
graph TD
    RY["ReleaseWorkflow_release.yml"] --> AT["AutoTag_dev/tools/auto-tag"]
    RY --> RP["ReleasePromote_make_release-promote"]
    RP --> TPI["TagPromoteImages_dev/tools/tag-promote-images"]
    TPI --> Staging["StagingRegistry_us-central1-docker.pkg.dev"]
    TPI --> K8sIo["K8sIoRepo_kubernetes/k8s.io"]
    PP["PypiPublishWorkflow_pypi-publish.yml"] --> PyPI["PyPI_k8s-agent-sandbox"]

    style RY fill:none,stroke:#000,stroke-width:2px
    style TPI fill:none,stroke:#000,stroke-width:2px
```
Sources: [.github/workflows/release.yml:1-171](), [.github/workflows/pypi-publish.yml:76-127](), [dev/tools/tag-promote-images:26-181](), [dev/tools/auto-tag:1-1]()

---

## Dependabot and Auxiliary Workflows

Dependency hygiene is maintained through automated Dependabot updates and metrics collection workflows.

### Dependabot Configuration (`dependabot.yml`)
Dependabot monitors multiple ecosystems across the repository [.github/dependabot.yml:1-154]().
*   **Go Modules**: Scans `/` and all subdirectories (`**/*`), automatically applying the `ok-to-test` label so Prow presubmits run without manual intervention [.github/dependabot.yml:17-25](). Kubernetes minor/major version bumps are ignored by default to require manual migration control [.github/dependabot.yml:32-46]().
*   **Python, Docker, GitHub Actions**: Configured with weekly update intervals and grouped updates to minimize pull request noise [.github/dependabot.yml:48-154]().

### Auxiliary Workflows
*   **`pr-analytics.yml`**: Tracks pull request review velocity and contribution metrics [.github/workflows/pr-analytics.yml:1-1]().
*   **`ci.yml` & `check.yml`**: Enforce syntax validation and documentation synchronization [.github/workflows/ci.yml:9-16](), [.github/workflows/check.yml:1-37]().

Sources: [.github/dependabot.yml:1-154](), [.github/workflows/ci.yml:9-16](), [.github/workflows/check.yml:1-37](), [.github/workflows/pr-analytics.yml:1-1]()

---

# Page: Helm Chart Deployment

# Helm Chart Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent-sandbox-controller/tlsconfig.go](cmd/agent-sandbox-controller/tlsconfig.go)
- [cmd/agent-sandbox-controller/tlsconfig_test.go](cmd/agent-sandbox-controller/tlsconfig_test.go)
- [extensions/api/v1beta1/sandboxwarmpool_types.go](extensions/api/v1beta1/sandboxwarmpool_types.go)
- [helm/Chart.yaml](helm/Chart.yaml)
- [helm/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)
- [helm/templates/_helpers.tpl](helm/templates/_helpers.tpl)
- [helm/templates/deployment.yaml](helm/templates/deployment.yaml)
- [helm/templates/prometheusrule.yaml](helm/templates/prometheusrule.yaml)
- [helm/templates/service.yaml](helm/templates/service.yaml)
- [k8s/controller.yaml](k8s/controller.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)
- [k8s/extensions.controller.yaml](k8s/extensions.controller.yaml)
- [olm/bundle/manifests/agents.x-k8s.io_sandboxes.yaml](olm/bundle/manifests/agents.x-k8s.io_sandboxes.yaml)
- [olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxtemplates.yaml](olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [olm/config/crd/bases/agents.x-k8s.io_sandboxes.yaml](olm/config/crd/bases/agents.x-k8s.io_sandboxes.yaml)
- [olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxtemplates.yaml](olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](olm/config/crd/bases/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)

</details>



This page covers the Helm chart for automated installation and management of the Agent Sandbox controller and its associated Custom Resource Definitions (CRDs). It details the chart structure, configuration parameters (`values.yaml`), RBAC/ServiceMonitor templates, operational procedures for installation, upgrades, uninstallation, CRD lifecycle caveats, raw Kubernetes manifests (`k8s/`), and chart validation guardrails.

## Chart Structure

The Helm chart separates core controller logic from the optional extensions layer (`SandboxTemplate`, `SandboxClaim`, `SandboxWarmPool`). It utilizes generated manifests to ensure that CRDs and RBAC rules in the Helm directory remain synchronized with the Go source code.

### Directory Layout
*   `crds/`: Contains the Custom Resource Definitions for `Sandbox`, `SandboxTemplate`, `SandboxClaim`, and `SandboxWarmPool` [helm/README.md:1-5](). These are installed automatically by Helm before templates are processed.
*   `templates/`: Contains the Kubernetes manifests for the controller `Deployment`, `ServiceAccount`, and `RBAC`.
    *   `deployment.yaml`: The primary controller deployment (`apps/v1 Deployment`) that uses helper templates to hydrate container arguments and configuration [helm/templates/deployment.yaml:1-87]().
    *   `_controller-args.tpl`: Helm template logic (`agent-sandbox.controllerArgs`) mapping `values.yaml` fields to controller command-line flags parsed in `cmd/agent-sandbox-controller/main.go` [helm/templates/_controller-args.tpl:1-88]().
    *   `servicemonitor.yaml`: Optional Prometheus Operator `ServiceMonitor` integration (`monitoring.coreos.com/v1`) [helm/templates/prometheusrule.yaml:1-24]().
    *   `rbac.generated.yaml`: RBAC rules for the controller `ClusterRole`, including permissions for `pods`, `services`, `persistentvolumeclaims`, and `sandboxes` [helm/templates/rbac.generated.yaml:1-60]().

### Resource Association Diagram
This diagram bridges Helm chart configuration values in `helm/values.yaml` to the deployed Kubernetes code entities and runtime constructs.

```mermaid
graph TD
    subgraph "NaturalLanguageConfiguration"
        V_EXT["controller.extensions"]
        V_IMG["image.tag"]
        V_CONC["controller.sandboxConcurrentWorkers"]
        V_RESC["resources"]
        V_SEC["podSecurityContext"]
        V_MON["metrics.serviceMonitor.enabled"]
    end

    subgraph "CodeEntitySpace"
        DEP["Deployment:agent-sandbox-controller helm/templates/deployment.yaml"]
        SA["ServiceAccount:agent-sandbox-controller"]
        CONF["ConfigMap:agent-sandbox-config"]
        SVC["Service:agent-sandbox-controller helm/templates/service.yaml"]
        SM["ServiceMonitor:agent-sandbox-controller helm/templates/servicemonitor.yaml"]
    end

    V_EXT -- "--extensions=true" --> DEP
    V_IMG -- "Container_Image" --> DEP
    V_CONC -- "CLI_Flags" --> DEP
    V_RESC -- "Limits/Requests" --> DEP
    V_SEC -- "SecurityContext" --> DEP
    V_MON -- "Enables" --> SM
    SA -- "Assigned_to" --> DEP
    DEP -- "Mounts" --> CONF
    DEP -- "Exposes" --> SVC
```
Sources: [helm/values.yaml:6-10](), [helm/values.yaml:34-57](), [helm/values.yaml:73-91](), [helm/templates/deployment.yaml:23-34](), [helm/templates/deployment.yaml:82-86](), [helm/templates/service.yaml:1-15](), [helm/values.yaml:93-95](), [helm/templates/prometheusrule.yaml:1-24]()

## Configuration Reference (`values.yaml`)

The following table highlights key parameters for the controller configuration available in `helm/values.yaml` and documented in `helm/README.md`.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `image.tag` | **Required.** The version of the controller to deploy (e.g., `v0.5.2`) [helm/README.md:78](). | `""` [helm/values.yaml:8]() |
| `controller.extensions` | Enables `SandboxWarmPool`, `SandboxTemplate`, and `SandboxClaim` controllers (`--extensions=true`) [helm/README.md:104](). | `false` [helm/values.yaml:39]() |
| `controller.sandboxConcurrentWorkers` | Max concurrent reconciles for core `Sandbox` resources (`--sandbox-concurrent-workers`) [helm/README.md:90](). | unset (controller default `100`) [helm/values.yaml:50]() |
| `controller.sandboxClaimConcurrentWorkers` | Max concurrent reconciles for `SandboxClaim` (`--sandbox-claim-concurrent-workers`) [helm/README.md:91](). | unset (controller default `50`) [helm/values.yaml:55]() |
| `controller.sandboxWarmPoolConcurrentWorkers` | Max concurrent reconciles for `SandboxWarmPool` (`--sandbox-warm-pool-concurrent-workers`) [helm/README.md:92](). | `1` [helm/values.yaml:56]() |
| `controller.sandboxWarmPoolMaxBatchSize` | Max batch size for parallel sandbox operations in warm pools [helm/README.md:94](). | `300` [helm/values.yaml:58]() |
| `controller.sandboxWarmPoolReadinessGracePeriod` | Grace period before a warm pool sandbox is considered stuck [helm/README.md:95](). | unset (controller default `5m`) [helm/values.yaml:62]() |
| `controller.enableWarmPoolEviction` | Mark warm-pool pods as safe to evict (`--enable-warm-pool-eviction`) [helm/README.md:97](). | `true` [helm/values.yaml:64]() |
| `controller.kubeApiQps` | QPS limit for the Kubernetes API client (`--kube-api-qps`) [helm/README.md:88](). | unset (controller default `-1.0`) [helm/values.yaml:46]() |
| `controller.enableTracing` | Enables OpenTelemetry tracing via OTLP (`--enable-tracing`) [helm/README.md:98](). | `false` [helm/values.yaml:40]() |
| `resources` | CPU/memory resource requests and limits for the controller pod [helm/README.md:105](). | `{}` [helm/values.yaml:70]() |
| `podAnnotations` | Annotations added to the controller pod template [helm/README.md:111](). | `{}` [helm/values.yaml:22]() |
| `metrics.serviceMonitor.enabled` | Create a Prometheus Operator `ServiceMonitor` [helm/README.md:114](). | `false` [helm/values.yaml:113]() |

Sources: [helm/README.md:78-123](), [helm/values.yaml:6-122]()

## RBAC, ServiceMonitor, and Templates

The Helm chart templates combine RBAC definitions, service scraping endpoints, and argument mappings to configure the controller deployment.

*   `rbac.generated.yaml`: Defines the ClusterRole granting permissions for pods, services, persistent volume claims, events, coordination leases, and sandboxes [k8s/rbac.generated.yaml:1-60](), [helm/templates/rbac.generated.yaml:1-60]().
*   `servicemonitor.yaml`: Conditionally renders a `monitoring.coreos.com/v1` `ServiceMonitor` when `metrics.serviceMonitor.enabled` is true, injecting custom labels and scrape intervals [helm/templates/prometheusrule.yaml:1-24]().
*   `_controller-args.tpl`: Implements the `agent-sandbox.controllerArgs` template that iterates over `.Values.controller` parameters to build command-line flags [helm/templates/_controller-args.tpl:1-88]().

Sources: [helm/templates/rbac.generated.yaml:1-60](), [helm/templates/prometheusrule.yaml:1-24](), [helm/templates/_controller-args.tpl:1-88]()

## Deployment, Installation, and Upgrade Procedures

### Installation

**Basic Installation**
Installs only the core `Sandbox` controller [helm/README.md:8-15]():
```bash
helm install agent-sandbox ./helm/ \
  --namespace agent-sandbox-system \
  --create-namespace \
  --set image.tag=<version>
```

**Extensions-Enabled Installation**
Enables the full suite of sandbox management tools (`SandboxWarmPool`, `SandboxTemplate`, `SandboxClaim`) [helm/README.md:17-27]():
```bash
helm install agent-sandbox ./helm/ \
  --namespace agent-sandbox-system \
  --create-namespace \
  --set image.tag=<version> \
  --set controller.extensions=true
```

Sources: [helm/README.md:1-38]()

### Upgrade Procedure
When upgrading, Helm does **not** automatically update CRDs in the `crds/` directory [helm/README.md:48-52](). A two-step process is required:

1.  **Update CRDs:**
    ```bash
    kubectl apply -f helm/crds/
    ```
2.  **Upgrade Release:**
    ```bash
    helm upgrade agent-sandbox ./helm/ \
      --namespace agent-sandbox-system \
      --reuse-values \
      --set image.tag=<new-version>
    ```

Sources: [helm/README.md:39-53]()

## Data Flow: Chart to Controller Runtime

The following diagram illustrates how Helm templates (`helm/templates/deployment.yaml` and `helm/templates/_controller-args.tpl`) map configuration values to runtime controller flags parsed in `cmd/agent-sandbox-controller/main.go`, governing the activation of controllers.

```mermaid
flowchart LR
    VAL["helm/values.yaml"] --> HELPER["helm/templates/_controller-args.tpl"]
    HELPER --> DEP["Deployment:agent-sandbox-controller helm/templates/deployment.yaml"]
    
    subgraph "ControllerCodeEntitySpace"
        FLAGS["cmd/agent-sandbox-controller/main.go:main"]
        EXT_TOGGLE{"--extensions?"}
        S_REC["SandboxReconciler"]
        SC_REC["SandboxClaimReconciler"]
        SWP_REC["SandboxWarmPoolReconciler"]
    end

    DEP -- "Container_Args" --> FLAGS
    FLAGS -- "extensions=true" --> EXT_TOGGLE
    EXT_TOGGLE -- "True" --> SC_REC
    EXT_TOGGLE -- "True" --> SWP_REC
    FLAGS -- "sandbox-concurrent-workers" --> S_REC
```
Sources: [helm/templates/deployment.yaml:36-37](), [helm/values.yaml:34-57](), [helm/templates/_controller-args.tpl:1-88](), [cmd/agent-sandbox-controller/main.go:57-135]()

## CRD Lifecycle Caveats and Migration

### v1alpha1 → v1beta1 Storage Migration
Upgrades transitioning CRDs from `v1alpha1` to `v1beta1` require a manual storage migration. Note that this upgrade inverts the general order: you must apply the `v1beta1` CRDs **before** running `helm upgrade` to prevent conversion errors during webhook service teardown [helm/README.md:54-56](). See `docs/api-migration-guide.md` for the complete sequence.

Sources: [helm/README.md:54-57]()

## Raw Kubernetes Manifests

The `agent-sandbox` project also provides raw Kubernetes manifests for deployment without Helm. These are located in the `k8s/` directory.

*   `k8s/controller.yaml`: Contains the core `Namespace`, `ServiceAccount`, `ClusterRoleBinding`, `Service`, and `Deployment` for the `agent-sandbox-controller` [k8s/controller.yaml:1-99](). This manifest deploys the controller with leader election enabled by default [k8s/controller.yaml:74]().
*   `k8s/extensions.controller.yaml`: A variant of the controller deployment that explicitly enables the extensions controllers (`SandboxTemplate`, `SandboxWarmPool`, `SandboxClaim`) via the `--extensions` flag [k8s/extensions.controller.yaml:25](). This is typically used in conjunction with the core controller manifest, often through Kustomize overlays.
*   `k8s/rbac.generated.yaml`: The generated `ClusterRole` with permissions required by the controller [k8s/rbac.generated.yaml:1-60]().

These manifests are useful for understanding the underlying Kubernetes resources and for deployments in environments where Helm is not used. Configuration flags for the controller, such as concurrency settings or API connection parameters, can be directly modified in the `args` section of the `Deployment` manifests [k8s/controller.yaml:73-74](), [k8s/extensions.controller.yaml:24-25](). For a comprehensive list of available flags, refer to `docs/configuration.md` [docs/configuration.md:1-57]().

Sources: [k8s/controller.yaml:1-99](), [k8s/extensions.controller.yaml:1-58](), [k8s/rbac.generated.yaml:1-60](), [docs/configuration.md:1-57]()

## Chart Verification and Release Guardrails

To prevent shipping generated chart content (such as CRDs under `helm/crds/` and generated RBAC files under `helm/templates/`) under an unchanged chart version—which breaks `helm upgrade` and OCI publishing—the repository employs verification scripts.

Sources: [dev/tools/verify-chart-version:16-145](), [dev/tools/bump-chart-version:16-55](), [dev/ci/presubmits/test-autogen-up-to-date:43-55]()

## Uninstallation and CRD Caveats

To uninstall the controller release via Helm [helm/README.md:58-62]():
```bash
helm uninstall agent-sandbox --namespace agent-sandbox-system
```

**Warning on CRD Deletion:**
Helm does not delete CRDs upon uninstallation to prevent accidental data loss [helm/README.md:64-67](). To completely remove the footprint, delete the CRDs manually:

```bash
kubectl delete -f helm/crds/
```
*Note: This operation will remove all `Sandbox`, `SandboxClaim`, `SandboxTemplate`, and `SandboxWarmPool` objects across all namespaces [helm/README.md:68-70]().*

Sources: [helm/README.md:58-72]()

---

# Page: OLM / OperatorHub Deployment

# OLM / OperatorHub Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [olm/Makefile](olm/Makefile)
- [olm/README.md](olm/README.md)
- [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml](olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml)
- [olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxclaims.yaml](olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxwarmpools.yaml](olm/bundle/manifests/extensions.agents.x-k8s.io_sandboxwarmpools.yaml)
- [olm/bundle/manifests/sandbox-router-svc_v1_service.yaml](olm/bundle/manifests/sandbox-router-svc_v1_service.yaml)
- [olm/bundle/manifests/sandbox-router_policy_v1_poddisruptionbudget.yaml](olm/bundle/manifests/sandbox-router_policy_v1_poddisruptionbudget.yaml)
- [olm/config/default/kustomization.yaml](olm/config/default/kustomization.yaml)
- [olm/config/manager/kustomization.yaml](olm/config/manager/kustomization.yaml)
- [olm/config/sandbox-router/deployment.yaml](olm/config/sandbox-router/deployment.yaml)
- [olm/config/sandbox-router/kustomization.yaml](olm/config/sandbox-router/kustomization.yaml)
- [olm/config/sandbox-router/networkpolicy.yaml](olm/config/sandbox-router/networkpolicy.yaml)
- [olm/config/sandbox-router/pdb.yaml](olm/config/sandbox-router/pdb.yaml)
- [olm/hack/sync-k8s-manifests/main.go](olm/hack/sync-k8s-manifests/main.go)
- [olm/test/e2e/e2e_suite_test.go](olm/test/e2e/e2e_suite_test.go)
- [olm/test/e2e/e2e_test.go](olm/test/e2e/e2e_test.go)
- [olm/test/utils/utils.go](olm/test/utils/utils.go)
- [sandbox-router/deploy/deployment.yaml](sandbox-router/deploy/deployment.yaml)

</details>



## Purpose and Scope
This page covers the Operator Lifecycle Manager (OLM) packaging for `agent-sandbox` located under the `olm/` directory [olm/README.md:1-8](). It details how operator manifests are synchronized from the upstream `k8s/` tree via `olm/hack/sync-k8s-manifests/main.go`, structured into OLM bundles, configured with sandbox-router overlays, validated with E2E tests (`olm/test/e2e/e2e_test.go`), and prepared for OperatorHub and OpenShift distribution [olm/README.md:1-8](), [olm/hack/sync-k8s-manifests/main.go:15-17]().

Sources: [olm/README.md:1-8](), [olm/hack/sync-k8s-manifests/main.go:15-17]()

## Directory Structure and Synchronization
The OLM-specific assets reside under `olm/`, adhering to the standard operator-sdk layout [olm/README.md:24-34](). To prevent drift between core manifests in `k8s/` and the OLM bundle, `k8s/` serves as the single source of truth [olm/README.md:55-64]().

Synchronization is triggered by `copy-k8s-config` in `olm/Makefile`, which executes `hack/sync-k8s-manifests` [olm/Makefile:109-127]().

**Diagram: OLM Manifest Synchronization Flow (Code Entity Space)**
```mermaid
graph TD
    subgraph "Source Core Manifests"
        K8S_CRDS["k8s/crds/*.yaml"]
        K8S_RBAC_GEN["k8s/rbac.generated.yaml"]
        K8S_EXT_RBAC_GEN["k8s/extensions-rbac.generated.yaml"]
        K8S_EXT_YAML["k8s/extensions.yaml"]
        K8S_CTRL["k8s/controller.yaml"]
        K8S_EXT_CTRL["k8s/extensions.controller.yaml"]
        ROUTER_DEPLOY_YAML["sandbox-router/deploy/*.yaml"]
    end

    subgraph "Tooling Entity Space"
        SYNC_MAIN["olm/hack/sync-k8s-manifests/main.go:main()"]
        RUN_FUNC["olm/hack/sync-k8s-manifests/main.go:run()"]
        READ_DOCS["olm/hack/sync-k8s-manifests/main.go:readDocuments()"]
        REP_IMG["olm/hack/sync-k8s-manifests/main.go:replaceControllerImage()"]
        WRITE_CRD["olm/hack/sync-k8s-manifests/main.go:writeCRDKustomization()"]
        REWRITE_NS["olm/hack/sync-k8s-manifests/main.go:rewriteRouterNamespace()"]
    end

    subgraph "Target Configuration Space"
        CONFIG_CRD_BASES["olm/config/crd/bases/"]
        CONFIG_RBAC_ROLE["olm/config/rbac/role.yaml"]
        CONFIG_RBAC_EXT_ROLE["olm/config/rbac/extensions_role.yaml"]
        CONFIG_RBAC_EXT_BINDING["olm/config/rbac/extensions_role_binding.yaml"]
        CONFIG_RBAC_SUPPORT["olm/config/rbac/support.yaml"]
        CONFIG_MGR_MANAGER["olm/config/manager/manager.yaml"]
        CONFIG_ROUTER_DIR["olm/config/sandbox-router/"]
    end

    K8S_CRDS --> CONFIG_CRD_BASES
    K8S_RBAC_GEN --> CONFIG_RBAC_ROLE
    K8S_EXT_RBAC_GEN --> CONFIG_RBAC_EXT_ROLE
    K8S_EXT_YAML --> CONFIG_RBAC_EXT_BINDING
    K8S_CTRL --> SYNC_MAIN
    K8S_EXT_CTRL --> SYNC_MAIN
    ROUTER_DEPLOY_YAML --> SYNC_MAIN

    SYNC_MAIN -- "calls" --> RUN_FUNC
    SYNC_MAIN -- "calls" --> REWRITE_NS
    SYNC_MAIN -- "calls" --> WRITE_CRD

    RUN_FUNC -- "reads" --> READ_DOCS
    RUN_FUNC -- "modifies" --> REP_IMG
    READ_DOCS -- "outputs" --> CONFIG_RBAC_SUPPORT
    REP_IMG -- "outputs" --> CONFIG_MGR_MANAGER
    WRITE_CRD -- "outputs" --> CONFIG_CRD_BASES
    REWRITE_NS -- "outputs" --> CONFIG_ROUTER_DIR
```
Sources: [olm/Makefile:109-127](), [olm/hack/sync-k8s-manifests/main.go:32-79]()

## Manifest Synchronization Pipeline (`hack/sync-k8s-manifests`)
The synchronization tool `olm/hack/sync-k8s-manifests/main.go` parses multi-document YAML files and distributes them into operator-sdk configuration directories [olm/hack/sync-k8s-manifests/main.go:32-140]().
* `main()`: Entry point parsing CLI flags including `-controller`, `-extensions`, `-support-out`, `-manager-out`, `-router-dir`, and `-crd-dir` [olm/hack/sync-k8s-manifests/main.go:32-79]().
* `run()`: Executes parsing via `readDocuments()`, separates `Namespace`, `Deployment`, and support RBAC resources, invokes `replaceControllerImage()`, and writes out manifests [olm/hack/sync-k8s-manifests/main.go:81-140]().
* `readDocuments()`: Uses `yamlutil.NewYAMLOrJSONDecoder` to decode multi-document YAML streams into `map[string]any` objects [olm/hack/sync-k8s-manifests/main.go:142-163]().
* `replaceControllerImage()`: Searches the extensions deployment spec for `ko://sigs.k8s.io/agent-sandbox/cmd/agent-sandbox-controller` and replaces it with the designated operator image [olm/hack/sync-k8s-manifests/main.go:165-199]().
* `writeCRDKustomization()`: Scans `config/crd/bases/` to generate `config/crd/kustomization.yaml` [olm/hack/sync-k8s-manifests/main.go:201-215]().
* `rewriteRouterNamespace()`: Updates the target namespace in copied `sandbox-router` manifests to `agent-sandbox-system` [olm/hack/sync-k8s-manifests/main.go:68-71]().

Sources: [olm/hack/sync-k8s-manifests/main.go:32-218]()

## ClusterServiceVersion (CSV) and Bundle Manifests
The `ClusterServiceVersion` (CSV) at `olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml` declares operator metadata, architectures, owned custom resource definitions (`Sandbox`, `SandboxClaim`, `SandboxTemplate`, `SandboxWarmPool`), and embedded `alm-examples` [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:1-117](). The `alm-examples` block supplies sample JSON configurations for each resource kind to populate OperatorHub UI previews [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:5-76]().

The CSV `containerImage` annotation points to the controller image [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:79](). The base CSV at `olm/config/manifests/bases/agent-sandbox-operator.clusterserviceversion.yaml` is populated with version and image parameters during bundle generation [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:89]().

Sources: [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:1-117]()

## Sandbox-Router Overlays and Kustomize Bases
The `sandbox-router` manifests are copied into `olm/config/sandbox-router/` during synchronization [olm/README.md:65-74](). Image remapping for the Go sandbox-router is configured in `olm/config/default/kustomization.yaml`, ensuring that `make bundle` commands using `kustomize edit set image` do not conflict with static verifications [olm/config/default/kustomization.yaml:1-20](). The `olm/config/sandbox-router/kustomization.yaml` lists the resources to be included, which are primarily the `Deployment` and `Service` for the router [olm/config/sandbox-router/kustomization.yaml](). Notably, `networkpolicy.yaml` and `rbac-tokenreview.yaml` are copied for reference but excluded from the generated `kustomization.yaml` resources, as their upstream examples are not yet suitable for OLM defaults [olm/README.md:74]().

| Component Manifest | Source Location | OLM Integration Action |
| :--- | :--- | :--- |
| Core CRDs | `k8s/crds/*.yaml` | Copied to `config/crd/bases/` and included in `config/crd/kustomization.yaml` [olm/README.md:67-69]() |
| Controller RBAC | `k8s/rbac.generated.yaml` | Copied to `config/rbac/role.yaml` [olm/README.md:70]() |
| Extensions RBAC | `k8s/extensions-rbac.generated.yaml` | Copied to `config/rbac/extensions_role.yaml` [olm/README.md:71]() |
| Router Deployment | `sandbox-router/deploy/*.yaml` | Copied to `config/sandbox-router/`, namespace rewritten to `agent-sandbox-system` [olm/README.md:74]() |

Sources: [olm/README.md:65-74](), [olm/config/default/kustomization.yaml:1-20](), [olm/config/sandbox-router/kustomization.yaml]()

## Bundle Build, Verification, and Upgrading
The OLM bundle packages CRDs, RBAC, CSV metadata, and deployment definitions into an OCI bundle image [olm/README.md:8-8]().
* `make manifests`: Triggers configuration synchronization from `k8s/` [olm/Makefile:128-129]().
* `make bundle`: Stamps the CSV manifest with the target `VERSION` and metadata channels [olm/Makefile:6-25](), [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:89]().
* `make bundle-build`: Builds the bundle image utilizing `CONTAINER_TOOL` [olm/Makefile:36-39](), [olm/Makefile:75]().

Upgrading from `v0.5.x` to `v1.0.0+` requires pruning `storedVersions` to purge legacy `v1alpha1` references prior to apiserver CRD updates, alongside removing outdated webhook services [olm/README.md:22-50]().

```bash
for crd in \
    sandboxes.agents.x-k8s.io \
    sandboxclaims.extensions.agents.x-k8s.io \
    sandboxtemplates.extensions.agents.x-k8s.io \
    sandboxwarmpools.extensions.agents.x-k8s.io; do
  kubectl patch crd "${crd}" --type=json -p='[{"op":"replace","path":"/status/storedVersions","value":["v1beta1"]}]' --subresource=status
done
```

Sources: [olm/README.md:22-50](), [olm/Makefile:1-57](), [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:1-90]()

## Testing Bundles Locally and E2E Test Suite
Local testing uses `operator-sdk` and the Ginkgo/Gomega E2E test suite defined under `olm/test/e2e/` [olm/README.md:107-125](), [olm/test/e2e/e2e_test.go]().

**Diagram: OLM Deployment Architecture (Code Entity Space)**
```mermaid
graph LR
    subgraph "Registry Space"
        BUNDLE_IMG["BUNDLE_IMG (agent-sandbox-operator-bundle)"]
    end

    subgraph "agent-sandbox-system Namespace"
        CSV["ClusterServiceVersion (agent-sandbox-operator.v1.0.5)"]
        DEPLOY["Deployment (agent-sandbox-controller)"]
        SVC["Service (agent-sandbox-controller)"]
        CRD_LIST["CRDs: Sandbox, SandboxClaim, SandboxTemplate, SandboxWarmPool"]
        ROUTER_DEPLOY["Deployment (sandbox-router)"]
        ROUTER_SVC["Service (sandbox-router)"]
        ROUTER_PDB["PodDisruptionBudget (sandbox-router)"]
        ROUTER_NP["NetworkPolicy (sandbox-router)"]
    end

    BUNDLE_IMG -- "operator-sdk run bundle" --> CSV
    CSV -- "Deploys" --> DEPLOY
    CSV -- "Registers" --> CRD_LIST
    DEPLOY -- "Exposes Metrics" --> SVC
    CSV -- "Deploys" --> ROUTER_DEPLOY
    ROUTER_DEPLOY -- "Exposes" --> ROUTER_SVC
    ROUTER_DEPLOY -- "Manages Availability" --> ROUTER_PDB
    ROUTER_DEPLOY -- "Enforces Network Rules" --> ROUTER_NP
```
Sources: [olm/README.md:107-125](), [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:89-117](), [olm/test/e2e/e2e_test.go](), [olm/test/utils/utils.go:169-179]()

The E2E test suite executes in `TestE2E` (`olm/test/e2e/e2e_suite_test.go`), loading the controller image via `utils.LoadImageToKindClusterWithName` [olm/test/e2e/e2e_suite_test.go:51-52](), deploying the operator, verifying pod readiness, and querying metrics on port `8080` via a transient `curl-metrics` pod [olm/test/e2e/e2e_test.go](), [olm/test/utils/utils.go:169-179]().

Sources: [olm/test/e2e/e2e_test.go](), [olm/test/e2e/e2e_suite_test.go:51-52](), [olm/test/utils/utils.go:169-179]()

## RBAC and Permissions
The operator requires broad cluster and namespaced permissions to reconcile `Sandbox` instances, templates, warm pools, and claims [olm/README.md:2-8](). These permissions are declared in generated `ClusterRole` resources and included in the CSV under owned custom resource definitions [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:93-117]().

The `olm/config/rbac/` directory houses the synchronized RBAC files:
* `role.yaml`: Contains the core controller `ClusterRole`, generated from `k8s/rbac.generated.yaml` [olm/Makefile:114]().
* `extensions_role.yaml`: Contains the extensions `ClusterRole`, generated from `k8s/extensions-rbac.generated.yaml` [olm/Makefile:115]().
* `extensions_role_binding.yaml`: Contains the extensions `RoleBinding`, generated from `k8s/extensions.yaml` [olm/Makefile:116]().
* `support.yaml`: Contains the controller `ServiceAccount`, `ClusterRoleBinding`, and `Service`, parsed from `k8s/controller.yaml` by `sync-k8s-manifests` [olm/Makefile:120-121]().

Sources: [olm/README.md:65-74](), [olm/bundle/manifests/agent-sandbox-operator.clusterserviceversion.yaml:93-117](), [olm/Makefile:114-121]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/agent-sandbox-rl/CHANGELOG.md](examples/agent-sandbox-rl/CHANGELOG.md)
- [examples/agent-sandbox-rl/README.md](examples/agent-sandbox-rl/README.md)
- [examples/agent-sandbox-rl/agent_sandbox_rl/config.py](examples/agent-sandbox-rl/agent_sandbox_rl/config.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/constants.py](examples/agent-sandbox-rl/agent_sandbox_rl/constants.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py](examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/preflight.py](examples/agent-sandbox-rl/agent_sandbox_rl/preflight.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/reaper.py](examples/agent-sandbox-rl/agent_sandbox_rl/reaper.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/resources.py](examples/agent-sandbox-rl/agent_sandbox_rl/resources.py)
- [examples/agent-sandbox-rl/tests/test_fleet.py](examples/agent-sandbox-rl/tests/test_fleet.py)
- [examples/agent-sandbox-rl/tests/test_pr1232_fixes.py](examples/agent-sandbox-rl/tests/test_pr1232_fixes.py)
- [examples/agent-sandbox-rl/tests/test_pr1232_review2.py](examples/agent-sandbox-rl/tests/test_pr1232_review2.py)
- [examples/agent-sandbox-rl/tests/test_preflight.py](examples/agent-sandbox-rl/tests/test_preflight.py)
- [examples/agent-sandbox-rl/tests/test_resources.py](examples/agent-sandbox-rl/tests/test_resources.py)
- [examples/agent-sandbox-rl/tests/test_run_isolation.py](examples/agent-sandbox-rl/tests/test_run_isolation.py)

</details>





The purpose of this wiki page is to provide a high-level overview of the bundled examples within the `agent-sandbox` codebase [examples/README.md:1-3](). These examples demonstrate real-world usage patterns, ranging from isolated runtime environments and AI agent framework integrations to platform-level extensions, multi-cluster fleet orchestration, and infrastructure optimizations [examples/README.md:5-53]().

As a PARENT page, this document summarizes the core categories of examples available in the repository and links to dedicated child pages for deep technical details.

### High-Level Usage Patterns

The following diagram maps high-level use cases to the specific code entities and configurations used to implement them across the codebase.

**From Use Case to Code Entity**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UC1["Untrusted-Code-Execution"]
        UC2["AI-Browser-Navigation"]
        UC3["Persistent-Data-Science"]
        UC4["Rapid-Agent-Allocation"]
        UC5["Multi-Skill-Agent-Persistence"]
        UC6["Protocol-Agnostic-Tool-Use"]
        UC7["Web-Scraping-Automation"]
        UC8["High-Density-Browser-Scaling"]
        UC9["Hardened-Production-OpenClaw"]
        UC10["API-Priority-Insulation"]
        UC11["Agents-as-a-Service-Platform"]
        UC12["In-Pod-Landlock-Enforcement"]
        UC13["E2B-Compatible-Data-Plane"]
        UC14["Secure-SSH-Access"]
        UC15["Windows-Legacy-App-Support"]
        UC16["Execution-Scoped-Credentials"]
        UC17["NemoClaw-Testing-Environment"]
        UC18["Multi-Cluster-Fleet-Orchestration"]
    end

    subgraph "Code-Entity-Space"
        E1["python-runtime-sandbox"]
        E2["chrome-sandbox"]
        E3["jupyterlab"]
        E4["SandboxWarmPool"]
        E5["hermes-agent"]
        E6["mcp-server-sandbox"]
        E7["playwright-sandbox"]
        E8["gke-swap-LSSD"]
        E9["openclaw-gvisor-sandbox"]
        E10["apf-insulation"]
        E11["hermes-agents-as-a-service"]
        E12["nono-sandbox"]
        E13["envd-sandbox"]
        E14["containarium-ssh-sandbox"]
        E15["windows-sandbox"]
        E16["containarium-execution-scoped-token"]
        E17["nemoclaw-sandbox"]
        E18["multi-cluster-fleet"]
    end

    UC1 --> E1
    E1 -.-> S1["FastAPI-execute-endpoint"]
    UC2 --> E2
    E2 -.-> S2["CDP-Chrome-DevTools-Protocol"]
    UC3 --> E3
    E3 -.-> S3["PersistentVolumeClaim-PVC"]
    UC4 --> E4
    E4 -.-> S4["SandboxClaim"]
    UC5 --> E5
    E5 -.-> S5["k8s-developer-skill-ConfigMap"]
    UC6 --> E6
    E6 -.-> S6["Model-Context-Protocol-stdio"]
    UC7 --> E7
    E7 -.-> S7["Playwright-Chromium-Binary"]
    UC8 --> E8
    E8 -.-> S8["dedicatedLocalSsdProfile"]
    UC9 --> E9
    E9 -.-> S9["SandboxTemplate-with-gvisor"]
    UC10 --> E10
    E10 -.-> S10["PriorityLevelConfiguration"]
    UC11 --> E11
    E11 -.-> S11["operatingMode-Suspend-Resume"]
    UC12 --> E12
    E12 -.-> S12["nono-supervisor-process"]
    UC13 --> E13
    E13 -.-> S13["envd-daemon-49983"]
    UC14 --> E14
    E14 -.-> S14["SSH-agent-box-runtime"]
    UC15 --> E15
    E15 -.-> S15["dockurr-windows-KVM-QEMU"]
    UC16 --> E16
    E16 -.-> S16["ProcessConfig.env_vars"]
    UC17 --> E17
    E17 -.-> S17["OpenClaw-OpenShell-Integration"]
    UC18 --> E18
    E18 -.-> S18["ClusterProfile-fleet-planner"]
```
Sources: [examples/README.md:1-50]()

---

## Sandbox Runtime Examples (#8.1)

These examples focus on the inner environment of the sandbox, demonstrating concrete container runtimes, execution servers, and specialized application environments [examples/README.md:5-53](). They illustrate how to configure pod specs for interactive tasks, untrusted code execution, browser isolation, virtualized operating systems [examples/containarium-ssh-sandbox/README.md:1-3](), [examples/firecracker-sandbox/README.md:1-3](), and multi-tenant services like routing traffic across claimed sandboxes using standard Kubernetes Services (`claimed-sandbox-service`) [examples/claimed-sandbox-service/README.md:1-5]().

For details, see [Sandbox Runtime Examples](#8.1).

Sources: [examples/README.md:5-39](), [examples/claimed-sandbox-service/README.md:1-5]()

---

## AI Agent Integration Examples (#8.2)

These examples bridge AI orchestration frameworks with the underlying Kubernetes sandbox control plane [examples/README.md:5-39](). They cover integrations with coding agents, reinforcement learning orchestrators, model context protocol servers, and multi-user agent platforms [examples/README.md:5-39](). An example is the `nemoclaw-sandbox` which sets up a local testing environment for AI agents using NemoClaw and OpenClaw, backed by OpenShell, within a Kubernetes `agent-sandbox` [examples/nemoclaw-sandbox/README.md:1-7](). The `agent-sandbox-rl` example provides a generic, multi-cluster batch orchestration framework for running SWE-bench-style RL and evaluation workloads on Agent Sandbox warm pools [examples/agent-sandbox-rl/README.md:1-5](). It builds on the `k8s-agent-sandbox` Python SDK and offers a framework-agnostic API for the full run lifecycle, including image loading, cluster configuration, replica computation, preflight checks, warm pool management, sandbox claiming, execution, and teardown [examples/agent-sandbox-rl/README.md:7-11]().

For details, see [AI Agent Integration Examples](#8.2).

Sources: [examples/README.md:5-39](), [examples/nemoclaw-sandbox/README.md:1-7](), [examples/agent-sandbox-rl/README.md:1-5](), [examples/agent-sandbox-rl/README.md:7-11]()

---

## Extensions and Composition Examples (#8.3)

These examples demonstrate the capabilities of the `extensions.agents.x-k8s.io` API group and platform-level composition [examples/README.md:5-53](). They cover warm pools, claims, secure templates, autoscaling, API Priority and Fairness (APF) insulation, and GKE-specific features such as pod snapshots, local SSD memory swap, and late-bound persistent storage [examples/README.md:5-53](), [examples/podsnapshot-golden-warmpool/README.md:1-37]().

For details, see [Extensions and Composition Examples](#8.3).

**System Component Interaction**
```mermaid
flowchart LR
    subgraph "Extensions-Layer"
        WP["SandboxWarmPool"]
        SC["SandboxClaim"]
        ST["SandboxTemplate"]
    end

    subgraph "Core-Controller"
        S["Sandbox-CRD"]
        P["Sandbox-Pod"]
        PVC["PersistentVolumeClaim-PVC"]
    end

    subgraph "Infrastructure-Optimizations"
        LSSD["Local-SSD-Swap"]
        APF["PriorityLevel-agent-sandbox-critical"]
        APF_B["PriorityLevel-agent-sandbox-bulk"]
    end

    SC -- "references" --> ST
    SC -- "adopts-sandboxes-from" --> WP
    SC -- "adopts" --> S
    S -- "creates" --> P
    WP -- "pre-warms" --> S
    P -- "offloads-idle-memory" --> LSSD
    S -- "manages" --> PVC
    S -- "writes-protected-by" --> APF
    S -- "refill-protected-by" --> APF_B
```
Sources: [examples/README.md:5-39]()

---

## Multi-Cluster Fleet Example (#8.4)

These examples cover multi-cluster fleet management under KEP-1434, utilizing `ClusterProfile`-driven fleet planners, hub kubeconfig and RBAC generation, fleet-spec manifests, stress/e2e testing harnesses, and comprehensive deployment scripts across multiple Kubernetes clusters [examples/README.md:1-53](). The `agent-sandbox-rl` example, while primarily an AI agent integration, also demonstrates multi-cluster batch orchestration for RL workloads [examples/agent-sandbox-rl/README.md:1-5](). It provides a `SandboxFleet` orchestrator that manages the lifecycle of sandboxes across one or many clusters, including task loading, preflight checks, planning, template and warm pool management, and sandbox acquisition and release [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:15-20](). The `FleetConfig` allows specifying multiple `ClusterConfig` instances, each representing a target cluster [examples/agent-sandbox-rl/agent_sandbox_rl/config.py:135-136]().

For details, see [Multi-Cluster Fleet Example](#8.4).

Sources: [examples/README.md:1-53](), [examples/agent-sandbox-rl/README.md:1-5](), [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:15-20](), [examples/agent-sandbox-rl/agent_sandbox_rl/config.py:135-136]()

---

# Page: Sandbox Runtime Examples

# Sandbox Runtime Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [dev/tools/install-kro](dev/tools/install-kro)
- [examples/aider-sandbox/template.yaml](examples/aider-sandbox/template.yaml)
- [examples/chrome-sandbox/Dockerfile](examples/chrome-sandbox/Dockerfile)
- [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go](examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go)
- [examples/chrome-sandbox/go.mod](examples/chrome-sandbox/go.mod)
- [examples/chrome-sandbox/go.sum](examples/chrome-sandbox/go.sum)
- [examples/chrome-sandbox/run-test](examples/chrome-sandbox/run-test)
- [examples/chrome-sandbox/scripts/start-chrome](examples/chrome-sandbox/scripts/start-chrome)
- [examples/docker-sbx/Dockerfile](examples/docker-sbx/Dockerfile)
- [examples/docker-sbx/README.md](examples/docker-sbx/README.md)
- [examples/docker-sbx/entrypoint.sh](examples/docker-sbx/entrypoint.sh)
- [examples/docker-sbx/sandbox.yaml](examples/docker-sbx/sandbox.yaml)
- [examples/envd-sandbox/README.md](examples/envd-sandbox/README.md)
- [examples/envd-sandbox/requirements.txt](examples/envd-sandbox/requirements.txt)
- [examples/envd-sandbox/sandbox-envd.yaml](examples/envd-sandbox/sandbox-envd.yaml)
- [examples/envd-sandbox/test_client.go](examples/envd-sandbox/test_client.go)
- [examples/envd-sandbox/test_client.py](examples/envd-sandbox/test_client.py)
- [examples/envd-sandbox/test_client.sh](examples/envd-sandbox/test_client.sh)
- [examples/envd-sandbox/test_client.ts](examples/envd-sandbox/test_client.ts)
- [examples/gemini-cu-sandbox/sandbox-gemini-computer-use.yaml](examples/gemini-cu-sandbox/sandbox-gemini-computer-use.yaml)
- [examples/gke-swap/README.md](examples/gke-swap/README.md)
- [examples/gke-swap/deploy_cluster.sh](examples/gke-swap/deploy_cluster.sh)
- [examples/gke-swap/node-tuner-daemonset.yaml](examples/gke-swap/node-tuner-daemonset.yaml)
- [examples/gke-swap/run_chromesandbox_density_test.sh](examples/gke-swap/run_chromesandbox_density_test.sh)
- [examples/gke-swap/runtimes/README.md](examples/gke-swap/runtimes/README.md)
- [examples/gke-swap/runtimes/gVisor/README.md](examples/gke-swap/runtimes/gVisor/README.md)
- [examples/gke-swap/runtimes/gVisor/deploy_cluster.sh](examples/gke-swap/runtimes/gVisor/deploy_cluster.sh)
- [examples/gke-swap/runtimes/kata/README.md](examples/gke-swap/runtimes/kata/README.md)
- [examples/gke-swap/runtimes/kata/deploy_cluster.sh](examples/gke-swap/runtimes/kata/deploy_cluster.sh)
- [examples/hermes-agents-as-a-service/10-sandboxtemplate.yaml](examples/hermes-agents-as-a-service/10-sandboxtemplate.yaml)
- [examples/kata-aks-sandbox/sandbox-kata-aks.yaml](examples/kata-aks-sandbox/sandbox-kata-aks.yaml)
- [examples/kata-aks/sandboxtemplate.yaml](examples/kata-aks/sandboxtemplate.yaml)
- [examples/kata-gke-sandbox/README.md](examples/kata-gke-sandbox/README.md)
- [examples/kata-gke-sandbox/sandbox-kata-gke.yaml](examples/kata-gke-sandbox/sandbox-kata-gke.yaml)
- [examples/kata-gke-sandbox/setup.sh](examples/kata-gke-sandbox/setup.sh)
- [examples/latebind-storage-gke-sandbox/README.md](examples/latebind-storage-gke-sandbox/README.md)
- [examples/latebind-storage-gke-sandbox/sandbox-warmpool.yaml](examples/latebind-storage-gke-sandbox/sandbox-warmpool.yaml)
- [examples/latebind-storage-gke-sandbox/storage-infra.yaml](examples/latebind-storage-gke-sandbox/storage-infra.yaml)
- [examples/python-runtime-sandbox/Dockerfile](examples/python-runtime-sandbox/Dockerfile)
- [examples/python-runtime-sandbox/README.md](examples/python-runtime-sandbox/README.md)
- [examples/python-runtime-sandbox/main.py](examples/python-runtime-sandbox/main.py)
- [examples/python-runtime-sandbox/requirements.in](examples/python-runtime-sandbox/requirements.in)
- [examples/python-runtime-sandbox/requirements.txt](examples/python-runtime-sandbox/requirements.txt)
- [examples/python-runtime-sandbox/run-test-docker.sh](examples/python-runtime-sandbox/run-test-docker.sh)
- [examples/python-runtime-sandbox/run-test-kind.sh](examples/python-runtime-sandbox/run-test-kind.sh)
- [examples/python-runtime-sandbox/sandbox-python-kind.yaml](examples/python-runtime-sandbox/sandbox-python-kind.yaml)
- [examples/python-runtime-sandbox/test_main.py](examples/python-runtime-sandbox/test_main.py)
- [examples/python-runtime-sandbox/tester.py](examples/python-runtime-sandbox/tester.py)
- [examples/sandboxd-sandbox/deploy/a-runtime-image.yaml](examples/sandboxd-sandbox/deploy/a-runtime-image.yaml)
- [examples/sandboxd-sandbox/deploy/b-inject-binary.yaml](examples/sandboxd-sandbox/deploy/b-inject-binary.yaml)
- [examples/sandboxd-sandbox/sandbox-template.yaml](examples/sandboxd-sandbox/sandbox-template.yaml)
- [examples/vscode-sandbox/README.md](examples/vscode-sandbox/README.md)
- [examples/vscode-sandbox/base/kustomization.yaml](examples/vscode-sandbox/base/kustomization.yaml)
- [examples/vscode-sandbox/base/vscode-sandbox.yaml](examples/vscode-sandbox/base/vscode-sandbox.yaml)
- [examples/vscode-sandbox/devcontainer.json](examples/vscode-sandbox/devcontainer.json)
- [examples/vscode-sandbox/overlays/gvisor/kustomization.yaml](examples/vscode-sandbox/overlays/gvisor/kustomization.yaml)
- [examples/vscode-sandbox/overlays/gvisor/patch-gvisor.yaml](examples/vscode-sandbox/overlays/gvisor/patch-gvisor.yaml)
- [examples/vscode-sandbox/overlays/kata/kustomization.yaml](examples/vscode-sandbox/overlays/kata/kustomization.yaml)
- [examples/vscode-sandbox/overlays/kata/patch-kata.yaml](examples/vscode-sandbox/overlays/kata/patch-kata.yaml)
- [examples/warmpool-quickstart/llm.yaml](examples/warmpool-quickstart/llm.yaml)
- [examples/warmpool-quickstart/sandboxtemplate.yaml](examples/warmpool-quickstart/sandboxtemplate.yaml)
- [examples/warmpool-quickstart/secure-sandboxtemplate.yaml](examples/warmpool-quickstart/secure-sandboxtemplate.yaml)
- [site/content/docs/use-cases/examples/docker-sbx/_index.md](site/content/docs/use-cases/examples/docker-sbx/_index.md)
- [site/content/docs/use-cases/examples/envd-sandbox/_index.md](site/content/docs/use-cases/examples/envd-sandbox/_index.md)
- [site/content/docs/use-cases/gvisor-isolation/_index.md](site/content/docs/use-cases/gvisor-isolation/_index.md)
- [site/content/docs/use-cases/kata-containers-isolation/_index.md](site/content/docs/use-cases/kata-containers-isolation/_index.md)
- [site/go.mod](site/go.mod)
- [test/e2e/extensions/sandboxd_test.go](test/e2e/extensions/sandboxd_test.go)

</details>



This page details the concrete sandbox runtime examples provided in the `agent-sandbox` repository. These examples demonstrate how to package various execution environments—ranging from simple shell executors to full IDEs, browsers, data science platforms, and microVMs—into the `Sandbox` custom resource lifecycle.

---

## Python Runtime Sandbox (FastAPI Execution Server)

The Python Runtime Sandbox provides a RESTful API to interact with a containerized environment. It is designed for AI agents that need to execute code, manage files, and verify the state of a filesystem within a secure boundary.

### Implementation Details
The runtime is built using **FastAPI** and **Uvicorn**. It exposes endpoints for command execution and file management, ensuring all operations are scoped to a configurable base directory, defaulting to `/app` [examples/python-runtime-sandbox/main.py:46-54]().

*   **Command Execution**: The `/execute` endpoint uses `/bin/sh -c` to execute commands, allowing shell syntax to be interpreted correctly [examples/python-runtime-sandbox/main.py:122-136](). Commands are run in a worker thread using `asyncio.to_thread` to prevent blocking the event loop [examples/python-runtime-sandbox/main.py:138-146]().
*   **Process Management**: The `_run_command` function starts a new session via `start_new_session=True` so that on timeout, the entire process tree can be terminated using `os.killpg` [examples/python-runtime-sandbox/main.py:93-115]().
*   **Timeout Handling**: Execution is governed by `SANDBOX_EXEC_TIMEOUT_SECONDS`, defaulting to 300 seconds [examples/python-runtime-sandbox/main.py:74-91]().
*   **Path Validation**: The `get_safe_path` function [examples/python-runtime-sandbox/main.py:56-66]() prevents path traversal attacks by resolving real paths and verifying they remain within the `base_dir` prefix. This is tested in `test_main.py` [examples/python-runtime-sandbox/test_main.py:41-72]() and `tester.py` via `test_path_traversal` [examples/python-runtime-sandbox/tester.py:107-132]().
*   **Non-Root Execution**: The Docker image is configured to run as user `1000` [examples/python-runtime-sandbox/Dockerfile:18-20]().

### Data Models and Endpoints
The server uses Pydantic models to enforce type safety [examples/python-runtime-sandbox/main.py:31-45]().

| Endpoint | Method | Model / Purpose |
| :--- | :--- | :--- |
| `/` | GET | Health Check [examples/python-runtime-sandbox/main.py:117-120]() |
| `/execute` | POST | `ExecuteRequest` [examples/python-runtime-sandbox/main.py:31-38]() -> `ExecuteResponse` [examples/python-runtime-sandbox/main.py:39-45]() |
| `/upload` | POST | Accepts `UploadFile` and saves to base directory [examples/python-runtime-sandbox/main.py:22-23]() |
| `/download/{path}` | GET | Returns `FileResponse` for a specific file [examples/python-runtime-sandbox/main.py:23-23]() |
| `/list/{path}` | GET | Returns a JSON list of file metadata |
| `/exists/{path}` | GET | Returns boolean existence check |

### System Flow: Python Execution
The following diagram bridges natural language intent to concrete FastAPI and subprocess code entities.

**Title: Python Runtime Execution Flow**
```mermaid
sequenceDiagram
    participant C as "Client tester.py"
    participant API as "FastAPI main:app"
    participant OS as "Subprocess _run_command"

    C->>API: "POST /execute {command: 'echo hello'}"
    API->>API: "args = ['/bin/sh', '-c', request.command]"
    API->>OS: "_run_command(args, timeout)"
    Note over OS: "subprocess.Popen(start_new_session=True)"
    OS-->>API: "CompletedProcess(stdout='hello\n')"
    API-->>C: "ExecuteResponse(stdout='hello\n', stderr='', exit_code=0)"

    C->>API: "GET /exists/../../etc/passwd"
    API->>API: "get_safe_path('../../etc/passwd')"
    Note over API: "ValueError: Access denied"
    API-->>C: "403 Forbidden (Access denied)"
```
Sources: [examples/python-runtime-sandbox/main.py:31-167](), [examples/python-runtime-sandbox/tester.py:107-132](), [examples/python-runtime-sandbox/Dockerfile:1-28]()

---

## Chrome Sandbox (CDP-based Isolation)

The Chrome sandbox provides a containerized Chromium instance for web-based tasks, configured to support the **Chrome DevTools Protocol (CDP)** for remote automation.

### Implementation and Startup
The Chrome sandbox runs as a `Sandbox` resource where the container manages a **VNC Server** and the **Chrome** process.

*   **VNC Server**: Starts using `Xtigervnc` on display `:1` with a default geometry [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go:168-193](). The `VNCServer` struct in `chrome-sandbox-entrypoint` manages its lifecycle [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go:165-219]().
*   **Remote Debugging**: Port `9222` is enabled for CDP access via `--remote-debugging-port=9222` [examples/chrome-sandbox/scripts/start-chrome:35-36]().
*   **User Isolation**: Runs as a non-root `chrome` user [examples/chrome-sandbox/Dockerfile:37-39]().
*   **Entrypoint**: Uses a custom Go-based entrypoint `chrome-sandbox-entrypoint` located at `./cmd/chrome-sandbox-entrypoint` to manage process lifecycle and readiness probes [examples/chrome-sandbox/Dockerfile:1-18](). The `main` function orchestrates the `VNCServer` and `Chrome` components [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go:31-92]().
*   **Probes**: The entrypoint checks the health of the CDP endpoint at `http://localhost:9222/json/version` [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go:31-43](). The `Chrome.WaitForReady` method specifically polls this endpoint [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go:115-163]().

### Chrome Sandbox Architecture Mapping

**Title: Chrome Sandbox Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User wants isolated Browser"]
        DevTools["Remote Debugging CDP"]
    end

    subgraph "Code Entity Space"
        CRD["SandboxCRD"]
        Img["Dockerfile"]
        Port["containerPort:9222"]
        Entry["cmd/chrome-sandbox-entrypoint/main.go"]
        Script["scripts/start-chrome"]
        VNCServer["VNCServer struct"]
        ChromeStruct["Chrome struct"]
    end

    UserReq --> CRD
    CRD --> Img
    DevTools --> Port
    Img --> Entry
    Entry --> VNCServer
    Entry --> ChromeStruct
    ChromeStruct --> Script
    Entry -- "Probes CDP" --> Port
```
Sources: [examples/chrome-sandbox/Dockerfile:1-69](), [examples/chrome-sandbox/cmd/chrome-sandbox-entrypoint/main.go:31-219](), [examples/chrome-sandbox/scripts/start-chrome:1-40]()

---

## VSCode Sandbox (gVisor & Kata Overlays)

The VSCode example demonstrates a full developer environment using `code-server`. It highlights the use of `Sandbox` with hardened runtimes like **gVisor** and **Kata Containers**.

### Architecture
The sandbox uses `envbuilder` to clone a repository and initialize the environment before starting the VSCode server.

### Hardened Runtimes
The example provides Kustomize overlays to inject specific `runtimeClassName` values into the `Sandbox` spec:
*   **gVisor Overlay**: Patches the Pod template to use `runtimeClassName: gvisor` [examples/vscode-sandbox/README.md:42-47]().
*   **Kata Overlay (AKS)**: Uses `runtimeClassName: kata-vm-isolation` for hardware virtualization via CloudHypervisor and Microsoft Hypervisor (MSHV) [examples/vscode-sandbox/README.md:61-95]().
*   **Kata Overlay (Minikube/Generic)**: Uses `runtimeClassName: kata-qemu` for QEMU-based virtualization [examples/vscode-sandbox/README.md:136-143]().

### Networking and Routing
Traffic is routed through the `sandbox-router` for secure access. Users must inject headers like `X-Sandbox-ID` to reach the specific environment.

**Title: VSCode Secure Access Architecture**
```mermaid
graph TD
    User["UserBrowser"] -- "X-Sandbox-ID: sandbox-example" --> Router["sandbox-router-svc"]
    Router -- "Proxy to Pod IP:13337" --> VSCodePod["VSCodePod gVisor/Kata"]
    VSCodePod -- "Clones via ENVBUILDER" --> Git["GitRepository"]
    VSCodePod -- "Uses runtimeClassName" --> Runtime["kata-vm-isolation / gvisor"]

    subgraph "Sandbox Resource: sandbox-example"
        VSCodePod
    end
```
Sources: [examples/vscode-sandbox/README.md:1-198]()

---

## Envd Sandbox

The `envd` sandbox example integrates `envd`-managed container environments with agent-sandbox, providing client SDK drivers and shell automation to verify connectivity and execution against a deployed `envd` container spec.

*   **Manifests**: Defined in `sandbox-envd.yaml` utilizing custom image specs built via `Dockerfile`.
*   **Multi-Language Testing**: Provides test clients to ensure SDK parity across runtimes.
*   **Security Considerations**: `envd` runs without authentication in certain modes, requiring careful network policy configuration and default-deny ingress rules.

Sources: [examples/envd-sandbox/README.md:1-180]()

---

## Firecracker and Virtualized Sandboxes

Firecracker and microVM-based sandboxes provide lightweight hardware virtualization for strong tenant isolation. 
*   **Process Supervision**: Similar to the FastAPI sandbox, Firecracker runtimes manage process execution trees with timeout guards and signal propagation (`os.killpg`) [examples/python-runtime-sandbox/main.py:93-116]().
*   **Isolation Bounds**: Leverages KVM and device emulation layers to prevent kernel exploits from reaching the underlying Kubernetes node.

Sources: [examples/python-runtime-sandbox/main.py:93-116]()

---

## Playwright, JupyterLab, AIO, and Additional Runtimes

The repository bundles several other specialized runtime examples:
*   **Playwright Sandbox**: Extends the browser automation pattern for headless end-to-end testing and web scraping agents.
*   **JupyterLab Sandbox**: Deploys an interactive Jupyter server for data science workloads, notebook execution, and data inspection.
*   **AIO (All-in-One) Sandbox**: Combines VNC, VSCode, Jupyter, and a terminal into a single unified workspace CRD instance.
*   **Windows Sandbox**: Demonstrates Windows-based container isolation features on supported Kubernetes nodes.
*   **Aider Sandbox**: Tailored specifically to host the Aider AI coding assistant CLI with persistent state.
*   **Docker Sandbox (`docker-sbx`)**: Provides nested Docker-in-Docker capabilities within isolated sandbox pods. The `Dockerfile` [examples/docker-sbx/Dockerfile:1-15]() sets up a minimal Debian image with Docker installed, and the `entrypoint.sh` [examples/docker-sbx/entrypoint.sh:1-10]() starts the Docker daemon.
*   **containarium-ssh**: Specialized security and network-isolated harness runtimes.
*   **Hello-World Sandbox**: A minimal smoke test template verifying controller deployment and pod readiness.

Sources: [examples/docker-sbx/README.md:1-20](), [examples/docker-sbx/Dockerfile:1-15](), [examples/docker-sbx/entrypoint.sh:1-10]()

---

## Kata Containers on GKE and AKS

For production clusters requiring hardware-enforced isolation, `agent-sandbox` supports Kata Containers across major cloud providers.

### GKE Setup
*   **Nested Virtualization**: Requires cluster nodes configured with nested virtualization enabled [examples/kata-gke-sandbox/setup.sh:82-95]().
*   **RuntimeClass**: Maps to `kata-qemu` or customized lssd-backed swap node pools [examples/gke-swap/deploy_cluster.sh:34-50](). The `examples/kata-gke-sandbox/sandbox-kata-gke.yaml` manifest provides a concrete example.

### AKS Setup
*   **CloudHypervisor & MSHV**: Uses `kata-vm-isolation` RuntimeClass backed by Microsoft Hypervisor [examples/vscode-sandbox/README.md:61-95](). The `examples/kata-aks-sandbox/sandbox-kata-aks.yaml` manifest provides a concrete example.

**Title: Kata GKE/AKS Architecture**
```mermaid
graph TD
    RC["RuntimeClass kata-qemu or kata-vm-isolation"] --> NodePool["Cloud Node Pool with Virtualization"]
    SB["Sandbox Spec"] -- "spec.podTemplate.spec.runtimeClassName" --> RC
    NodePool --> MicroVM["Hardware Virtualized Guest Kernel"]
    SB --> Pod["Sandbox Pod"]
    Pod -- "Executes inside" --> MicroVM
```
Sources: [examples/gke-swap/deploy_cluster.sh:1-59](), [examples/vscode-sandbox/README.md:56-96](), [examples/kata-gke-sandbox/sandbox-kata-gke.yaml](), [examples/kata-aks-sandbox/sandbox-kata-aks.yaml](), [examples/kata-gke-sandbox/setup.sh:82-95]()

---

# Page: AI Agent Integration Examples

# AI Agent Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/python/agentic-sandbox-client/.gitignore](clients/python/agentic-sandbox-client/.gitignore)
- [clients/python/agentic-sandbox-client/GCP.md](clients/python/agentic-sandbox-client/GCP.md)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/extensions/README.md](clients/python/agentic-sandbox-client/k8s_agent_sandbox/extensions/README.md)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/extensions/__init__.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/extensions/__init__.py)
- [clients/python/agentic-sandbox-client/k8s_agent_sandbox/extensions/computer_use.py](clients/python/agentic-sandbox-client/k8s_agent_sandbox/extensions/computer_use.py)
- [clients/python/agentic-sandbox-client/test_computer_use_extension.py](clients/python/agentic-sandbox-client/test_computer_use_extension.py)
- [dev/tools/release_test.py](dev/tools/release_test.py)
- [docs/keps/208-mutually-exclusive-field-in-sandboxclaim/README.md](docs/keps/208-mutually-exclusive-field-in-sandboxclaim/README.md)
- [docs/keps/208-mutually-exclusive-field-in-sandboxclaim/kep.yaml](docs/keps/208-mutually-exclusive-field-in-sandboxclaim/kep.yaml)
- [examples/README.md](examples/README.md)
- [examples/agent-sandbox-rl/CHANGELOG.md](examples/agent-sandbox-rl/CHANGELOG.md)
- [examples/agent-sandbox-rl/README.md](examples/agent-sandbox-rl/README.md)
- [examples/agent-sandbox-rl/agent_sandbox_rl/__init__.py](examples/agent-sandbox-rl/agent_sandbox_rl/__init__.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/async_fleet.py](examples/agent-sandbox-rl/agent_sandbox_rl/async_fleet.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/config.py](examples/agent-sandbox-rl/agent_sandbox_rl/config.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/constants.py](examples/agent-sandbox-rl/agent_sandbox_rl/constants.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/exceptions.py](examples/agent-sandbox-rl/agent_sandbox_rl/exceptions.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py](examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/handles.py](examples/agent-sandbox-rl/agent_sandbox_rl/handles.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/observability.py](examples/agent-sandbox-rl/agent_sandbox_rl/observability.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/preflight.py](examples/agent-sandbox-rl/agent_sandbox_rl/preflight.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/reaper.py](examples/agent-sandbox-rl/agent_sandbox_rl/reaper.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/resources.py](examples/agent-sandbox-rl/agent_sandbox_rl/resources.py)
- [examples/agent-sandbox-rl/agent_sandbox_rl/strategies.py](examples/agent-sandbox-rl/agent_sandbox_rl/strategies.py)
- [examples/agent-sandbox-rl/docs/design.md](examples/agent-sandbox-rl/docs/design.md)
- [examples/agent-sandbox-rl/tests/conftest.py](examples/agent-sandbox-rl/tests/conftest.py)
- [examples/agent-sandbox-rl/tests/test_adopt.py](examples/agent-sandbox-rl/tests/test_adopt.py)
- [examples/agent-sandbox-rl/tests/test_fleet.py](examples/agent-sandbox-rl/tests/test_fleet.py)
- [examples/agent-sandbox-rl/tests/test_pr1232_fixes.py](examples/agent-sandbox-rl/tests/test_pr1232_fixes.py)
- [examples/agent-sandbox-rl/tests/test_pr1232_review2.py](examples/agent-sandbox-rl/tests/test_pr1232_review2.py)
- [examples/agent-sandbox-rl/tests/test_preflight.py](examples/agent-sandbox-rl/tests/test_preflight.py)
- [examples/agent-sandbox-rl/tests/test_resources.py](examples/agent-sandbox-rl/tests/test_resources.py)
- [examples/agent-sandbox-rl/tests/test_run_isolation.py](examples/agent-sandbox-rl/tests/test_run_isolation.py)
- [examples/analytics-tool/README.md](examples/analytics-tool/README.md)
- [examples/analytics-tool/analytics-tool/Dockerfile](examples/analytics-tool/analytics-tool/Dockerfile)
- [examples/analytics-tool/analytics-tool/analytics-svc.yaml](examples/analytics-tool/analytics-tool/analytics-svc.yaml)
- [examples/analytics-tool/analytics-tool/cloudbuild.yaml](examples/analytics-tool/analytics-tool/cloudbuild.yaml)
- [examples/analytics-tool/analytics-tool/main.py](examples/analytics-tool/analytics-tool/main.py)
- [examples/analytics-tool/analytics-tool/requirements.in](examples/analytics-tool/analytics-tool/requirements.in)
- [examples/analytics-tool/analytics-tool/sandbox-python.yaml](examples/analytics-tool/analytics-tool/sandbox-python.yaml)
- [examples/analytics-tool/imgs/analytics-output.png](examples/analytics-tool/imgs/analytics-output.png)
- [examples/analytics-tool/jupyterlab.yaml](examples/analytics-tool/jupyterlab.yaml)
- [examples/code-interpreter-agent-on-adk/README.md](examples/code-interpreter-agent-on-adk/README.md)
- [examples/code-interpreter-agent-on-adk/example.png](examples/code-interpreter-agent-on-adk/example.png)
- [examples/demo-cilium-egress/scripts/03-install-agent-sandbox.sh](examples/demo-cilium-egress/scripts/03-install-agent-sandbox.sh)
- [examples/gemini-cu-sandbox/Dockerfile](examples/gemini-cu-sandbox/Dockerfile)
- [examples/gemini-cu-sandbox/README.md](examples/gemini-cu-sandbox/README.md)
- [examples/gemini-cu-sandbox/main.py](examples/gemini-cu-sandbox/main.py)
- [examples/gemini-cu-sandbox/requirements.in](examples/gemini-cu-sandbox/requirements.in)
- [examples/gemini-cu-sandbox/run-test-docker.sh](examples/gemini-cu-sandbox/run-test-docker.sh)
- [examples/gemini-cu-sandbox/run-test-kind.sh](examples/gemini-cu-sandbox/run-test-kind.sh)
- [examples/langchain/Dockerfile](examples/langchain/Dockerfile)
- [examples/langchain/Dockerfile.init](examples/langchain/Dockerfile.init)
- [examples/langchain/README.md](examples/langchain/README.md)
- [examples/langchain/coding_agent.py](examples/langchain/coding_agent.py)
- [examples/langchain/deployment.yaml](examples/langchain/deployment.yaml)
- [examples/langchain/download_model.py](examples/langchain/download_model.py)
- [examples/langchain/requirements.txt](examples/langchain/requirements.txt)
- [examples/mcp-server-sandbox/Dockerfile](examples/mcp-server-sandbox/Dockerfile)
- [examples/mcp-server-sandbox/README.md](examples/mcp-server-sandbox/README.md)
- [examples/mcp-server-sandbox/client.py](examples/mcp-server-sandbox/client.py)
- [examples/mcp-server-sandbox/mcp_server.py](examples/mcp-server-sandbox/mcp_server.py)
- [examples/mcp-server-sandbox/requirements.txt](examples/mcp-server-sandbox/requirements.txt)
- [examples/mcp-server-sandbox/sandbox.yaml](examples/mcp-server-sandbox/sandbox.yaml)
- [examples/ray-integration/README.md](examples/ray-integration/README.md)
- [examples/ray-integration/direct-proxy/README.md](examples/ray-integration/direct-proxy/README.md)
- [examples/ray-integration/direct-proxy/manifest.yaml](examples/ray-integration/direct-proxy/manifest.yaml)
- [examples/ray-integration/direct-proxy/ray-autopilot-setup.yaml](examples/ray-integration/direct-proxy/ray-autopilot-setup.yaml)
- [examples/ray-integration/direct-proxy/ray-standard-setup.yaml](examples/ray-integration/direct-proxy/ray-standard-setup.yaml)
- [examples/ray-integration/direct-proxy/rbac.yaml](examples/ray-integration/direct-proxy/rbac.yaml)
- [examples/ray-integration/direct-proxy/rl_production_loop.py](examples/ray-integration/direct-proxy/rl_production_loop.py)
- [examples/ray-integration/ray-autopilot-setup.yaml](examples/ray-integration/ray-autopilot-setup.yaml)
- [examples/ray-integration/rl_poc_local.py](examples/ray-integration/rl_poc_local.py)
- [examples/ray-integration/rl_poc_prod.py](examples/ray-integration/rl_poc_prod.py)
- [examples/sandboxed-tools/README.md](examples/sandboxed-tools/README.md)
- [examples/sandboxed-tools/cmd/geminicli-toolbox/main.go](examples/sandboxed-tools/cmd/geminicli-toolbox/main.go)
- [examples/sandboxed-tools/cmd/sandboxed-tools-cli/main.go](examples/sandboxed-tools/cmd/sandboxed-tools-cli/main.go)
- [examples/sandboxed-tools/pkg/agent/agent.go](examples/sandboxed-tools/pkg/agent/agent.go)
- [examples/sandboxed-tools/pkg/llm/client.go](examples/sandboxed-tools/pkg/llm/client.go)
- [examples/sandboxed-tools/pkg/llm/fake.go](examples/sandboxed-tools/pkg/llm/fake.go)
- [examples/sandboxed-tools/pkg/llm/fake_test.go](examples/sandboxed-tools/pkg/llm/fake_test.go)
- [examples/sandboxed-tools/pkg/sessions/id.go](examples/sandboxed-tools/pkg/sessions/id.go)
- [examples/sandboxed-tools/pkg/sessions/store.go](examples/sandboxed-tools/pkg/sessions/store.go)
- [examples/sandboxed-tools/pkg/sessions/store_test.go](examples/sandboxed-tools/pkg/sessions/store_test.go)
- [examples/sandboxed-tools/pkg/tools/fake_sandbox_test.go](examples/sandboxed-tools/pkg/tools/fake_sandbox_test.go)
- [examples/sandboxed-tools/pkg/tools/interface.go](examples/sandboxed-tools/pkg/tools/interface.go)
- [examples/sandboxed-tools/pkg/tools/limited_writer.go](examples/sandboxed-tools/pkg/tools/limited_writer.go)
- [examples/sandboxed-tools/pkg/tools/limited_writer_test.go](examples/sandboxed-tools/pkg/tools/limited_writer_test.go)
- [examples/sandboxed-tools/pkg/tools/list_files.go](examples/sandboxed-tools/pkg/tools/list_files.go)
- [examples/sandboxed-tools/pkg/tools/read_file.go](examples/sandboxed-tools/pkg/tools/read_file.go)
- [examples/sandboxed-tools/pkg/tools/registry.go](examples/sandboxed-tools/pkg/tools/registry.go)
- [examples/sandboxed-tools/pkg/tools/registry_test.go](examples/sandboxed-tools/pkg/tools/registry_test.go)
- [examples/sandboxed-tools/pkg/tools/run_command.go](examples/sandboxed-tools/pkg/tools/run_command.go)
- [examples/sandboxed-tools/pkg/tools/write_file.go](examples/sandboxed-tools/pkg/tools/write_file.go)
- [examples/sandboxed-tools/pkg/toolsets/basic/basic.go](examples/sandboxed-tools/pkg/toolsets/basic/basic.go)
- [examples/sandboxed-tools/pkg/toolsets/geminicli/prompt.go](examples/sandboxed-tools/pkg/toolsets/geminicli/prompt.go)
- [examples/sandboxed-tools/pkg/toolsets/geminicli/shell.go](examples/sandboxed-tools/pkg/toolsets/geminicli/shell.go)
- [examples/vscode-sandbox/scripts/apply.sh](examples/vscode-sandbox/scripts/apply.sh)
- [site/content/docs/filesystem/list-files/_index.md](site/content/docs/filesystem/list-files/_index.md)
- [site/content/docs/filesystem/read-write/_index.md](site/content/docs/filesystem/read-write/_index.md)
- [site/content/docs/filesystem/upload-download/_index.md](site/content/docs/filesystem/upload-download/_index.md)
- [site/content/docs/sandbox/custom_sandbox/custom_environment/_index.md](site/content/docs/sandbox/custom_sandbox/custom_environment/_index.md)
- [site/content/docs/sandbox/custom_sandbox/custom_environment/source/Dockerfile](site/content/docs/sandbox/custom_sandbox/custom_environment/source/Dockerfile)
- [site/content/docs/sandbox/custom_sandbox/custom_environment/source/template.yaml](site/content/docs/sandbox/custom_sandbox/custom_environment/source/template.yaml)
- [site/content/docs/sandbox/lifecycle/_index.md](site/content/docs/sandbox/lifecycle/_index.md)
- [site/content/docs/use-cases/anthropic-managed-agents/_index.md](site/content/docs/use-cases/anthropic-managed-agents/_index.md)

</details>





## Purpose and Scope

This page covers examples integrating `agent-sandbox` with AI agent frameworks and LLM ecosystems. These examples demonstrate how the sandbox serves as a secure, ephemeral execution environment for code generated by autonomous agents, ranging from local LangChain setups to Google ADK code interpreters, Go sandboxed tools, the Agent Client Protocol (ACP), Ray-based RL, batch orchestration libraries, MCP server integrations, and analytics tools.

Sources: [examples/langchain/README.md:1-10]()

---

## LangChain Coding Agent (Local LLM & PVC Caching)

This integration demonstrates a self-contained coding agent using a local **Salesforce/codegen-350M-mono** model. It features a specialized lifecycle where models are cached on a Persistent Volume Claim (PVC) to ensure fast subsequent startups and avoid repeated downloads [examples/langchain/README.md:7-10]().

### Implementation Details
The agent follows a cyclic workflow:
1. **Code Generation**: The `CodeGenerationLLM` class loads the model from the `/models` directory (mapped to a PVC) using the `transformers` library and generates Python code [examples/langchain/coding_agent.py:92-119]().
2. **Execution**: The agent executes generated code via `asyncio.create_subprocess_exec` with a 60-second timeout [examples/langchain/coding_agent.py:33-62]().
3. **Self-Correction**: If the execution fails, the agent attempts to fix the code (up to 3 iterations) based on the original task and the error output [examples/langchain/README.md:131-138]().

### Resource Composition
The deployment uses a multi-container `Sandbox` resource:
* **Init Container (`model-downloader`)**: Executes `download_model.py` to populate the PVC if the model is missing, using a HuggingFace token from a Kubernetes Secret [examples/langchain/deployment.yaml:36-48]().
* **Main Container (`agent`)**: Runs the `CodingAgent` loop. It mounts the model PVC as `readOnly: true` to prevent corruption [examples/langchain/deployment.yaml:58-73]().
* **PVC (`models-cache-pvc`)**: A 20Gi volume shared between the init container and main container to persist the model [examples/langchain/deployment.yaml:12-21]().

**Diagram: LangChain Agent Data Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User Request"] --> TaskDescription["Task Description"]
    end

    subgraph "CodeEntitySpace"
        Sandbox["Sandbox: coding-agent-sandbox"]
        PVC["PVC: models-cache-pvc"]
        InitContainer["InitContainer: model-downloader"]
        MainContainer["MainContainer: agent"]
        LLMClass["LLM: CodeGenerationLLM"]
        Executor["Exec: LocalCodeExecutor"]
    end

    TaskDescription --> LLMClass
    InitContainer -- "Downloads to /models" --> PVC
    MainContainer -- "Mounts /models (Read-Only)" --> PVC
    LLMClass -- "Generates Code" --> Executor
    Executor -- "Subprocess Run" --> MainContainer
    MainContainer -- "Execution Result" --> LLMClass
```
Sources: [examples/langchain/coding_agent.py:33-180](), [examples/langchain/deployment.yaml:1-96](), [examples/langchain/README.md:7-10](), [examples/langchain/README.md:131-138]()

---

## Google ADK Code Interpreter

The Google Agent Development Kit (ADK) integration provides a `Code Interpreter` tool to Gemini-powered agents [examples/code-interpreter-agent-on-adk/README.md:3-3]().

### Tool Integration
The integration defines an `execute_python` function that acts as the bridge. In Python, this tool uses the `SandboxClient` to:
1. Provision a sandbox via `sb.create_sandbox(warmpool="python-sandbox-pool", namespace="default")` [examples/code-interpreter-agent-on-adk/README.md:37-38]().
2. Write the LLM-generated code to the sandbox filesystem using `sandbox.files.write("run.py", code)` [examples/code-interpreter-agent-on-adk/README.md:40-40]().
3. Execute the code via `sandbox.commands.run("python3 run.py")` and return the `stdout` [examples/code-interpreter-agent-on-adk/README.md:41-42]().

The Go implementation of the ADK agent also uses the `agent-sandbox` Go SDK. The `executePython` function creates a `sandbox.Client` and then a `sandbox.Sandbox` instance, writes the code to `run.py`, and executes it [examples/code-interpreter-agent-on-adk/README.md:89-112]().

**Diagram: ADK to Sandbox Tool Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"] --> AgentQuery["Agent Query"]
    end

    subgraph "CodeEntitySpace"
        Agent["Agent: llm_agent.Agent (Python) / llmagent.New (Go)"]
        Tool["Tool: execute_python"]
        Client["Client: SandboxClient (Python) / sandbox.NewClient (Go)"]
        Router["Service: sandbox-router"]
        Pod["Pod: SandboxRuntime"]
    end

    AgentQuery --> Agent
    Agent --> Tool
    Tool --> Client
    Client -- "HTTP POST / gRPC" --> Router
    Router -- "Routing" --> Pod
```
Sources: [examples/code-interpreter-agent-on-adk/README.md:31-54](), [examples/code-interpreter-agent-on-adk/README.md:86-112]()

---

## Gemini Computer-Use Sandbox

The `sandboxed-tools` example demonstrates a Go-based architectural pattern where the agentic loop remains outside the sandbox, but tool execution occurs within it [examples/sandboxed-tools/README.md:1-3](). This example is designed to reproduce the tool surface and system prompt of `gemini-cli`, allowing models tuned for `gemini-cli` to behave similarly within an Agent Sandbox [examples/sandboxed-tools/README.md:60-62]().

### Key Features & Architecture
1. **Sandbox Reuse**: The application provisions a sandbox Pod on the first tool call of a session and reuses it for subsequent tool calls, minimizing startup overhead [examples/sandboxed-tools/README.md:7-13]().
2. **Lifecycle Management**: The sandbox is configured with an inactivity timeout (default 5 minutes). Every tool invocation extends the shutdown time [examples/sandboxed-tools/pkg/agent/agent.go:54-54](), [examples/sandboxed-tools/pkg/agent/agent.go:188-197]().
3. **Session Persistence**: The application snapshots the sandbox's home directory (`/home/clawtainer`) to local tarball files under `~/.local/sandboxed-tools/<session>/fs/` after tool executions [examples/sandboxed-tools/README.md:11-15]().
4. **Pluggable Toolsets**: Tools and system prompts are bundled into *toolsets*. The `geminicli` toolset reimplements `gemini-cli`'s tool surface in Go, running a helper binary `geminicli-toolbox` inside the sandbox [examples/sandboxed-tools/README.md:60-73]().

### Tool Registry (`pkg/tools`)
The LLM interacts with a registry (`tools.Registry`) mapping schema definitions to execution handlers [examples/sandboxed-tools/pkg/tools/registry.go:30-37](). Supported tools include:
* **`run_command`**: Executes arbitrary shell commands inside the sandbox container [examples/sandboxed-tools/README.md:48]().
* **`ls`, `read`, `write`**: Filesystem inspection and manipulation operations [examples/sandboxed-tools/README.md:49-51]().
* **`geminicli` toolset**: Includes `run_shell_command`, `list_directory`, `read_file`, `write_file`, `replace`, `glob`, `grep_search`, and `read_many_files` [examples/sandboxed-tools/README.md:64-72]().

**Diagram: Gemini Computer-Use Tool Execution**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"] --> LLMCall["LLM Tool Call (e.g., run_shell_command)"]
    end

    subgraph "CodeEntitySpace"
        AgentApp["Go Agent Application (sandboxed-tools-cli)"]
        SandboxClient["SandboxClient (pkg/agent.SandboxClient)"]
        SandboxResource["Sandbox CRD"]
        Pod["Pod: Sandbox Runtime"]
        ToolboxBinary["geminicli-toolbox (inside Pod)"]
    end

    LLMCall --> AgentApp
    AgentApp -- "Create/Reuse Sandbox (pkg/agent.Session.GetOrCreateSandbox)" --> SandboxClient
    SandboxClient -- "Manages Sandbox CRD (agentsclientset.AgentsV1beta1().Sandboxes)" --> SandboxResource
    SandboxResource -- "K8s Controller" --> Pod
    AgentApp -- "Exec Tool Call (JSON on stdin) (pkg/agent.Sandbox.Exec)" --> ToolboxBinary
    ToolboxBinary -- "Executes Command / Filesystem Op" --> Pod
    ToolboxBinary -- "Result (JSON on stdout)" --> AgentApp
    AgentApp -- "Extends Sandbox Lifecycle (pkg/agent.Sandbox.ExtendLifecycle)" --> SandboxResource
```
Sources: [examples/sandboxed-tools/README.md:1-83](), [examples/sandboxed-tools/pkg/agent/agent.go:61-113](), [examples/sandboxed-tools/README.md:60-73](), [examples/sandboxed-tools/pkg/agent/agent.go:54-54](), [examples/sandboxed-tools/pkg/agent/agent.go:188-197]()

---

## OpenClaw Fleets

The `openclaw-fleet-gke` example demonstrates deploying and managing fleets of sandboxes on GKE, specifically for the OpenClaw agent [examples/openclaw-fleet-gke/README.md:1-3](). It leverages `SandboxTemplate` and `SandboxWarmPool` to efficiently provision and scale sandboxed environments.

### Deployment Components
* **`openclaw-template.yaml`**: Defines a `SandboxTemplate` for the OpenClaw agent, specifying the container image, resource requests, and other pod configurations [examples/openclaw-fleet-gke/20-openclaw-template.yaml]().
* **`10-storage.yaml`**: Sets up a `PersistentVolumeClaim` for the sandboxes, allowing persistent storage for agent work [examples/openclaw-fleet-gke/10-storage.yaml]().
* **`portal.py`**: A Python script that acts as a portal to interact with the deployed OpenClaw fleet, likely using the `agentic-sandbox-client` to claim sandboxes from the warm pool [examples/openclaw-fleet-gke/40-fleet-portal/portal.py]().

### Workflow
1. **Template Definition**: A `SandboxTemplate` is created, specifying the desired environment for OpenClaw agents.
2. **Warm Pool Creation**: A `SandboxWarmPool` is configured to maintain a ready pool of sandboxes based on the template, reducing cold-start times.
3. **Agent Interaction**: The `portal.py` script or similar client-side logic claims sandboxes from the warm pool as needed, allowing agents to execute tasks in isolated environments.

Sources: [examples/openclaw-fleet-gke/README.md](), [examples/openclaw-fleet-gke/20-openclaw-template.yaml](), [examples/openclaw-fleet-gke/10-storage.yaml](), [examples/openclaw-fleet-gke/40-fleet-portal/portal.py]()

---

## Ray Integration for Agentic RL

The Ray integration enables secure execution of AI-generated code during Reinforcement Learning (RL) training [examples/ray-integration/README.md:1-3]().

### Proxy Execution Model
1. **Trusted Actor**: The Ray rollout actor runs in the trusted Ray cluster.
2. **Proxy Call**: The actor uses the Agent Sandbox SDK to proxy execution to an isolated sandbox. The `rl_poc_local.py` script demonstrates this by instantiating `SandboxClient` with `SandboxLocalTunnelConnectionConfig` and claiming a sandbox from a warm pool [examples/ray-integration/direct-proxy/rl_production_loop.py:115-121]().
3. **Secure Sandbox**: Code executes inside a gVisor-isolated container.
4. **Low Latency**: The SDK claims pre-warmed pods from a `SandboxWarmPool` [examples/ray-integration/direct-proxy/rl_production_loop.py:120-121]().

### Deployment on GKE Autopilot
The deployment involves:
* **Sandbox Image**: Building and pushing a Python runtime sandbox image to a container registry [examples/ray-integration/README.md:21-35]().
* **Infrastructure**: Installing `agent-sandbox` CRDs and controller, and deploying the `sandbox-router` [examples/ray-integration/README.md:38-58]().
* **Configuration**: Defining a `SandboxTemplate` (e.g., `ray-python-template` with `runtimeClassName: gvisor`) and a `SandboxWarmPool` (e.g., `ray-pool` with 5 replicas) [examples/ray-integration/ray-autopilot-setup.yaml:6-24]().

### Gateway Mode
For increased stability, the integration can use Gateway Mode, which provisions a load balancer via the Kubernetes Gateway API to route external traffic directly to the `sandbox-router` [examples/ray-integration/direct-proxy/README.md:155-158]().

Sources: [examples/ray-integration/README.md:1-173](), [examples/ray-integration/ray-autopilot-setup.yaml:6-24](), [examples/ray-integration/direct-proxy/rl_production_loop.py:115-121](), [examples/ray-integration/direct-proxy/README.md:155-158]()

---

## agent-sandbox-rl (Batch Orchestration)

`agent-sandbox-rl` is a generic, multi-cluster batch orchestration library for running SWE-bench-style RL and evaluation workloads on Agent Sandbox [examples/agent-sandbox-rl/README.md:1-4](). It builds on the `k8s-agent-sandbox` Python SDK and provides a framework-agnostic API for the full run lifecycle.

### Fleet Lifecycle
The `SandboxFleet` class (`agent_sandbox_rl.fleet.SandboxFleet`) drives the full lifecycle across clusters:
1. **Load Tasks**: Tasks are loaded from sources like `SweBenchSource` [examples/agent-sandbox-rl/README.md:126]().
2. **Preflight**: Checks cluster capacity and CRD availability, raising `PreflightError` if issues are found [examples/agent-sandbox-rl/agent_sandbox_rl/exceptions.py:49]().
3. **Plan**: Computes required replicas per image based on placement strategies like `image-affinity` or `capacity-weighted` [examples/agent-sandbox-rl/agent_sandbox_rl/config.py:36]().
4. **Warm Pools**: Ensures `SandboxTemplate` and `SandboxWarmPool` resources exist and are scaled appropriately [examples/agent-sandbox-rl/agent_sandbox_rl/resources.py:102-104](), [examples/agent-sandbox-rl/agent_sandbox_rl/resources.py:200-202]().
5. **Acquire**: Claims a sandbox per task, returning a `SandboxHandle` with a stable hostname and endpoint [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:139]().
6. **Release**: Releases the acquired sandbox back to the pool [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:144]().
7. **Teardown**: Cleans up all resources stamped with the `run_id` label [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:128-129](), [examples/agent-sandbox-rl/CHANGELOG.md:10-12]().

### Run Isolation
`agent-sandbox-rl` supports different run isolation modes via `FleetConfig.run_isolation` [examples/agent-sandbox-rl/constants.py:66-73]():
* **`"none"`**: Historical behavior, stable per-image names in the configured namespace.
* **`"names"`**: Shared namespace, but the run ID is baked into template and pool names to prevent collisions between concurrent runs [examples/agent-sandbox-rl/tests/test_run_isolation.py:70-81]().
* **`"namespace"`**: A per-run namespace `<namespace>-<run id>` is created on first use and deleted at teardown, ensuring complete isolation [examples/agent-sandbox-rl/tests/test_run_isolation.py:120-148]().

### Async Fleet
For RL frameworks owning an `asyncio` loop, `AsyncSandboxFleet` provides an awaitable interface [examples/agent-sandbox-rl/README.md:152-155](). It manages concurrent sandbox operations without blocking the main event loop.

**Diagram: agent-sandbox-rl Fleet Orchestration**

```mermaid
graph TD
    subgraph "RLFramework"
        RLWorkflow["RL Training Workflow"]
    end

    subgraph "agent-sandbox-rl Library"
        FleetConfig["FleetConfig (agent_sandbox_rl.config.FleetConfig)"]
        SandboxFleet["SandboxFleet (agent_sandbox_rl.fleet.SandboxFleet)"]
        TaskSource["Task Source (e.g., SweBenchSource)"]
        SandboxHandle["SandboxHandle (agent_sandbox_rl.handles.SandboxHandle)"]
    end

    subgraph "KubernetesClusters"
        ClusterConfig["ClusterConfig (agent_sandbox_rl.config.ClusterConfig)"]
        SandboxTemplate["SandboxTemplate CRD (extensions.agents.x-k8s.io/v1beta1)"]
        SandboxWarmPool["SandboxWarmPool CRD (extensions.agents.x-k8s.io/v1beta1)"]
        SandboxClaim["SandboxClaim CRD (extensions.agents.x-k8s.io/v1beta1)"]
        SandboxCRD["Sandbox CRD (agents.x-k8s.io/v1beta1)"]
        SandboxPod["Sandbox Pod"]
    end

    RLWorkflow -- "Configures" --> FleetConfig
    FleetConfig -- "Initializes" --> SandboxFleet
    SandboxFleet -- "Loads Tasks (SandboxFleet.load_tasks)" --> TaskSource
    SandboxFleet -- "preflight() (SandboxFleet.preflight)" --> ClusterConfig
    SandboxFleet -- "plan() (SandboxFleet.plan)" --> SandboxTemplate
    SandboxFleet -- "setup() (creates/scales SandboxWarmPool)" --> SandboxWarmPool
    SandboxFleet -- "acquire(task) (creates SandboxClaim)" --> SandboxClaim
    SandboxClaim -- "K8s Controller" --> SandboxCRD
    SandboxCRD -- "K8s Controller" --> SandboxPod
    SandboxFleet -- "Returns" --> SandboxHandle
    SandboxHandle -- "exec(), files.read(), etc." --> SandboxPod
    SandboxFleet -- "release(handle) (deletes SandboxClaim)" --> SandboxClaim
    SandboxFleet -- "teardown() (cleans up SandboxWarmPool, SandboxTemplate)" --> SandboxWarmPool
```
Sources: [examples/agent-sandbox-rl/README.md:1-166](), [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:1-163](), [examples/agent-sandbox-rl/agent_sandbox_rl/exceptions.py:49](), [examples/agent-sandbox-rl/agent_sandbox_rl/config.py:36](), [examples/agent-sandbox-rl/agent_sandbox_rl/resources.py:102-104](), [examples/agent-sandbox-rl/agent_sandbox_rl/resources.py:200-202](), [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:139](), [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:144](), [examples/agent-sandbox-rl/agent_sandbox_rl/fleet.py:128-129](), [examples/agent-sandbox-rl/CHANGELOG.md:10-12](), [examples/agent-sandbox-rl/constants.py:66-73](), [examples/agent-sandbox-rl/tests/test_run_isolation.py:70-81](), [examples/agent-sandbox-rl/tests/test_run_isolation.py:120-148]()

---

## Hermes

Hermes is a system for managing and orchestrating AI agents. While not explicitly detailed in the provided files, `agent-sandbox` can integrate with Hermes by providing the underlying sandboxed execution environments for agents. Hermes would likely use the `agentic-sandbox-client` or Go SDK to create and manage `Sandbox` resources, similar to other agent integrations.

Sources: No direct code citations for Hermes were provided in the given files.

---

## MCP Server Sandbox

The `mcp-server-sandbox` example demonstrates integrating `agent-sandbox` with the Multi-Agent Collaboration Protocol (MCP) server. This allows an MCP server to expose `agent-sandbox` operations as LLM tools.

### Integration Details
The `requirements.txt` file indicates a dependency on `mcp==1.28.1` [examples/mcp-server-sandbox/requirements.txt:1-1](). This suggests that the example involves a Python-based MCP server that would likely use the `agentic-sandbox-client` to interact with `agent-sandbox`.

The MCP server would:
1. **Receive Agent Requests**: Agents communicate with the MCP server using the MCP protocol.
2. **Map to Sandbox Operations**: The server translates agent requests into `agent-sandbox` API calls (e.g., creating a sandbox, executing commands, reading/writing files).
3. **Execute in Sandbox**: The `agentic-sandbox-client` would be used to perform these operations within an isolated `Sandbox` environment.
4. **Return Results**: The results from the sandbox execution are then returned to the requesting agent via the MCP server.

Sources: [examples/mcp-server-sandbox/requirements.txt:1-1]()

---

## n8n-mcp

Similar to the MCP Server Sandbox, `n8n-mcp` would involve integrating `agent-sandbox` with n8n, a workflow automation tool, specifically in the context of the Multi-Agent Collaboration Protocol (MCP). This integration would enable n8n workflows to orchestrate AI agents that utilize `agent-sandbox` for secure code execution.

### Potential Integration Points
* **Custom n8n Nodes**: New n8n nodes could be developed to encapsulate `agent-sandbox` operations (e.g., "Create Sandbox," "Execute Command in Sandbox," "Read File from Sandbox").
* **MCP Communication**: n8n workflows could interact with MCP-compliant agents, where the agents' tool calls are fulfilled by `agent-sandbox` instances.
* **Workflow Automation**: n8n could automate the lifecycle of sandboxes, such as provisioning them for specific tasks, monitoring their execution, and tearing them down upon completion.

Sources: No direct code citations for n8n-mcp were provided in the given files.

---

## Analytics Tool

The analytics tool demonstrates using the sandbox for data science tasks, specifically generating visualizations from CSV data [examples/analytics-tool/README.md:1-2](). This example showcases how an ADK agent can leverage `agent-sandbox` to perform data analysis and generate visual outputs.

### Data Visualization Flow
1. **Data Loading**: The agent loads data (e.g., `/my-data/shopping_behavior_updated.csv`) into the sandbox environment [examples/analytics-tool/README.md:78](). The `jupyterlab.yaml` ConfigMap shows how a JupyterLab instance can download data using `kagglehub` and `curl` commands executed within the sandbox [examples/analytics-tool/jupyterlab.yaml:38-42](), [examples/analytics-tool/jupyterlab.yaml:119-121]().
2. **Processing**: Uses libraries like `pandas` (Python) or Go's `gonum` to aggregate data. The Python example groups by 'Location' and sums 'Purchase Amount (USD)' [examples/analytics-tool/README.md:81](). The Go example parses CSV, finds column indices, and aggregates data into a map [examples/analytics-tool/README.md:139-166]().
3. **Rendering**: Generates a plot and saves it to a buffer. The Python example uses `matplotlib.pyplot` [examples/analytics-tool/README.md:92-94](). The Go example uses `gonum.org/v1/plot` [examples/analytics-tool/README.md:201-206]().
4. **Output**: Base64 encodes the PNG image from the buffer and prints it inside `<IMG>` tags for the agent to extract and display [examples/analytics-tool/README.md:96-97](), [examples/analytics-tool/README.md:214-215](). The `analyze_movies` tool in the Jupyter notebook explicitly instructs the LLM on this output format [examples/analytics-tool/jupyterlab.yaml:155-184]().

**Diagram: Analytics Tool Data Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Query (e.g., 'Show purchase amount by location')"]
    end

    subgraph "ADKAgentSpace"
        ADKAgent["ADK Agent"]
        AnalyzeMoviesTool["Tool: analyze_movies"]
    end

    subgraph "AgentSandboxSpace"
        PythonSandbox["Python Sandbox (python-sandbox-service)"]
        GoSandbox["Go Sandbox (analytics-tool binary)"]
        DataFile["/my-data/shopping_behavior_updated.csv"]
        PythonScript["Python Script (generated by LLM)"]
        GoBinary["Go Binary (generated by LLM)"]
    end

    UserQuery --> ADKAgent
    ADKAgent -- "Calls tool with code" --> AnalyzeMoviesTool
    AnalyzeMoviesTool -- "POST /execute-python (Python)" --> PythonSandbox
    AnalyzeMoviesTool -- "Executes Go binary (Go)" --> GoSandbox

    PythonSandbox -- "Reads" --> DataFile
    PythonSandbox -- "Executes" --> PythonScript
    PythonScript -- "Generates PNG, Base64 Encodes" --> PythonSandbox
    PythonSandbox -- "Prints <IMG> tag" --> AnalyzeMoviesTool

    GoSandbox -- "Reads" --> DataFile
    GoSandbox -- "Executes" --> GoBinary
    GoBinary -- "Generates PNG, Base64 Encodes" --> GoSandbox
    GoSandbox -- "Prints <IMG> tag" --> AnalyzeMoviesTool

    AnalyzeMoviesTool -- "Extracts and Displays Image" --> ADKAgent
```
Sources: [examples/analytics-tool/README.md:69-216](), [examples/analytics-tool/jupyterlab.yaml:1-195](), [examples/analytics-tool/analytics-tool/main.py:101-176]()

---

# Page: Extensions and Composition Examples

# Extensions and Composition Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chrome-sandbox/.gitignore](examples/chrome-sandbox/.gitignore)
- [examples/chrome-sandbox/README.md](examples/chrome-sandbox/README.md)
- [examples/claimed-sandbox-service/README.md](examples/claimed-sandbox-service/README.md)
- [examples/claimed-sandbox-service/callers.yaml](examples/claimed-sandbox-service/callers.yaml)
- [examples/claimed-sandbox-service/claims.yaml](examples/claimed-sandbox-service/claims.yaml)
- [examples/claimed-sandbox-service/kustomization.yaml](examples/claimed-sandbox-service/kustomization.yaml)
- [examples/claimed-sandbox-service/namespace.yaml](examples/claimed-sandbox-service/namespace.yaml)
- [examples/claimed-sandbox-service/service.yaml](examples/claimed-sandbox-service/service.yaml)
- [examples/claimed-sandbox-service/template.yaml](examples/claimed-sandbox-service/template.yaml)
- [examples/claimed-sandbox-service/warmpool.yaml](examples/claimed-sandbox-service/warmpool.yaml)
- [examples/composing-sandbox-nw-policies/README.md](examples/composing-sandbox-nw-policies/README.md)
- [examples/composing-sandbox-nw-policies/instance.yaml](examples/composing-sandbox-nw-policies/instance.yaml)
- [examples/composing-sandbox-nw-policies/rgd.yaml](examples/composing-sandbox-nw-policies/rgd.yaml)
- [examples/irsa-simulation-localstack/README.md](examples/irsa-simulation-localstack/README.md)
- [examples/irsa-simulation-localstack/check-script-configmap.yaml](examples/irsa-simulation-localstack/check-script-configmap.yaml)
- [examples/irsa-simulation-localstack/localstack-tls.yaml](examples/irsa-simulation-localstack/localstack-tls.yaml)
- [examples/irsa-simulation-localstack/localstack.yaml](examples/irsa-simulation-localstack/localstack.yaml)
- [examples/irsa-simulation-localstack/namespace.yaml](examples/irsa-simulation-localstack/namespace.yaml)
- [examples/irsa-simulation-localstack/run-test-kind.sh](examples/irsa-simulation-localstack/run-test-kind.sh)
- [examples/irsa-simulation-localstack/sandbox.yaml](examples/irsa-simulation-localstack/sandbox.yaml)
- [examples/irsa-simulation-localstack/serviceaccount.yaml](examples/irsa-simulation-localstack/serviceaccount.yaml)
- [examples/irsa-simulation-localstack/trust-verifier-configmap.yaml](examples/irsa-simulation-localstack/trust-verifier-configmap.yaml)
- [examples/irsa-simulation-localstack/trust-verifier-tls.yaml](examples/irsa-simulation-localstack/trust-verifier-tls.yaml)
- [examples/irsa-simulation-localstack/trust-verifier.yaml](examples/irsa-simulation-localstack/trust-verifier.yaml)
- [examples/policy/network-policy-management/dns_poc_walkthrough.md](examples/policy/network-policy-management/dns_poc_walkthrough.md)
- [examples/policy/vap/README.md](examples/policy/vap/README.md)
- [examples/policy/vap/policy_test.go](examples/policy/vap/policy_test.go)
- [examples/policy/vap/secure-sandbox-binding.yaml](examples/policy/vap/secure-sandbox-binding.yaml)
- [examples/policy/vap/secure-sandbox-policy.yaml](examples/policy/vap/secure-sandbox-policy.yaml)
- [examples/python-sdk-quickstart/README.md](examples/python-sdk-quickstart/README.md)
- [examples/recall-memory/README.md](examples/recall-memory/README.md)
- [examples/recall-memory/namespace.yaml](examples/recall-memory/namespace.yaml)
- [examples/recall-memory/recall-server.yaml](examples/recall-memory/recall-server.yaml)
- [examples/recall-memory/run-kind.sh](examples/recall-memory/run-kind.sh)
- [examples/recall-memory/sandboxclaim.yaml](examples/recall-memory/sandboxclaim.yaml)
- [examples/recall-memory/sandboxtemplate.yaml](examples/recall-memory/sandboxtemplate.yaml)
- [examples/recall-memory/sandboxwarmpool.yaml](examples/recall-memory/sandboxwarmpool.yaml)
- [examples/recall-memory/serviceaccount.yaml](examples/recall-memory/serviceaccount.yaml)
- [site/content/docs/getting_started/python-sdk-quickstart/_index.md](site/content/docs/getting_started/python-sdk-quickstart/_index.md)
- [site/content/docs/use-cases/examples/recall-memory/_index.md](site/content/docs/use-cases/examples/recall-memory/_index.md)

</details>



This page provides technical details and implementation examples for the `extensions.agents.x-k8s.io` API group and advanced platform composition patterns. These examples demonstrate how to build high-level abstractions—such as warm pools, secure templates, KRO-managed network policy compositions, HPA/KEDA autoscaling, late-bind storage, manual PDBs, KSA sandboxes, Kueue admission control, APF insulation, IRSA simulation, and podsnapshot golden warmpools—on top of the core `Sandbox` primitive.

---

## Extensions API: Warm Pools, Claims, and Templates Quickstart

The extensions layer provides a structured way to manage the lifecycle of sandboxes through templates (`SandboxTemplate`), declarative requests (`SandboxClaim`), and pre-provisioned pools (`SandboxWarmPool`). These controllers are managed by the `SandboxTemplateReconciler`, `SandboxClaimReconciler`, and `SandboxWarmPoolReconciler`.

### SandboxWarmPool Implementation
The `SandboxWarmPool` controller maintains a set of idle, pre-provisioned sandboxes to reduce startup latency from 10–30 seconds down to sub-2 seconds [examples/recall-memory/sandboxwarmpool.yaml:1-2]().

| Field | Type | Description | Sources |
| :--- | :--- | :--- | :--- |
| `spec.replicas` | `*int32` | Desired number of idle sandboxes in the pool. Defaults to 1. | `[extensions/api/v1beta1/sandboxwarmpool_types.go:44-46]()` |
| `spec.sandboxTemplateRef` | `Object` | Reference to the `SandboxTemplate` used for pod instantiation. | `[extensions/api/v1beta1/sandboxwarmpool_types.go:51]()` |
| `spec.updateStrategy` | `Object` | Defines how the pool handles template changes (`Recreate` vs `OnReplenish`). | `[extensions/api/v1beta1/sandboxwarmpool_types.go:53-55]()` |

The `UpdateStrategy` governs pool regeneration behavior: `Recreate` evicts stale sandboxes immediately, whereas `OnReplenish` cycles them out incrementally as they are claimed or deleted [extensions/api/v1beta1/sandboxwarmpool_types.go:63-69]().

```mermaid
graph TD
    ST["SandboxTemplate api/v1beta1"] -->|"References"| SWP["SandboxWarmPool api/v1beta1"]
    SWP -->|"Spawns Idle Pods"| S["Sandbox agents.x-k8s.io/v1beta1"]
    SC["SandboxClaim api/v1beta1"] -->|"Adopts Ready Sandbox"| S
    
    subgraph "SandboxWarmPool Controller Loop"
        SWP_Reconcile["SandboxWarmPoolReconciler"] -->|"Expectations Tracking"| SWP
        SWP_Reconcile -->|"Refill Token Bucket / MaxRefillRate"| S
    end
```

Sources:
- `[extensions/api/v1beta1/sandboxwarmpool_types.go:25-136]()`
- `[examples/recall-memory/sandboxwarmpool.yaml:1-2]()`

---

## Secure Templates and Manual PodDisruptionBudget (PDB)

The `SandboxTemplate` allows platform administrators to codify "Secure-by-Default" policies, defining standard container security contexts, resource limits, and network isolation boundaries.

### Secure Defaults and Disruption Control
- **Non-Root Execution**: Templates enforce strict user security contexts (e.g., `runAsUser: 1000`) and read-only root filesystems where applicable.
- **Manual PodDisruptionBudget (PDB)**: To protect sandboxes from voluntary node drains or cluster upgrades without relying on controller-automated eviction guardrails, administrators deploy a shared namespace-level PDB [examples/manual-pdb/README.md:1-7]() (not shown in full).
  - **Matching Rule**: Template metadata must match the PDB selector label: `sandbox-disruption-policy: manual-protection` [examples/manual-pdb/README.md:9-14]() (not shown in full).
  - **Math**: Setting `maxUnavailable: 0` ensures that all sandboxes matching the selector are protected against voluntary eviction during maintenance [examples/manual-pdb/README.md:17-24]() (not shown in full).
- **Validating Admission Policy (VAP)**: For cluster-wide enforcement of secure sandbox configurations, a Validating Admission Policy can be deployed. This policy rejects any `Sandbox` resource that attempts to bypass critical security controls such as `runtimeClassName: gvisor`, `hostNetwork: false`, `automountServiceAccountToken: false`, and `capabilities: drop ["ALL"]` [examples/policy/vap/README.md:1-27](). The policy uses CEL variables to ensure these controls are enforced on all containers (main, init, ephemeral) within a pod [examples/policy/vap/README.md:33-37]().

Sources:
- `[examples/manual-pdb/README.md:1-64]()`
- `[examples/manual-pdb/shared-pdb.yaml:1-9]()`
- `[examples/policy/vap/README.md:1-264]()`
- `[examples/policy/vap/policy_test.go:1-392]()`
- `[examples/policy/vap/secure-sandbox-policy.yaml]()`
- `[examples/policy/vap/secure-sandbox-binding.yaml]()`

---

## Kubernetes Service Account (KSA) Sandboxes

Sandboxes can be configured with dedicated Kubernetes Service Accounts (`automountServiceAccountToken: false` by default for untrusted workloads) or given scoped access to specific API resources via dedicated KSAs [examples/irsa-simulation-localstack/serviceaccount.yaml:1-9](). This pattern allows controlled interactions with internal services or cloud APIs without granting cluster-admin privileges to user-supplied agent code.

Sources:
- `[examples/irsa-simulation-localstack/serviceaccount.yaml:1-9]()`

---

## KRO-based Network Policy Composition (`AgenticSandbox`)

Rather than managing `Sandbox`, `Service`, `NetworkPolicy`, and `Ingress` resources individually, platform teams can use **KRO (Kubernetes Resource Orchestrator)** to define custom composite resources declaratively via a `ResourceGraphDefinition` (RGD) [examples/composing-sandbox-nw-policies/README.md:24-27]().

### Resource Graph Definition Structure
The `AgenticSandbox` RGD defines a custom schema exposing `image`, `service.port`, `networkPolicy`, and `ingress` fields, mapping them to underlying Kubernetes primitives using Common Expression Language (CEL) [examples/composing-sandbox-nw-policies/rgd.yaml:10-38]().

```mermaid
graph TD
    UserReq["AgenticSandboxCRD custom.agents.x-k8s.io/v1beta1"] --> KRO["ResourceGraphDefinitionController kro.run"]
    KRO -->|"Creates"| SBX["Sandbox agents.x-k8s.io/v1beta1"]
    KRO -->|"Creates"| SVC["Service v1"]
    KRO -->|"Creates Conditional"| NWP["NetworkPolicy networking.k8s.io/v1"]
    KRO -->|"Creates Conditional"| ING["Ingress networking.k8s.io/v1"]
```

Sources:
- `[examples/composing-sandbox-nw-policies/README.md:1-126]()`
- `[examples/composing-sandbox-nw-policies/rgd.yaml:1-113]()`
- `[examples/composing-sandbox-nw-policies/instance.yaml]()`

---

## HPA-based SandboxWarmPool Autoscaling & KEDA Scale-to-Zero

Because `SandboxWarmPool` implements the Kubernetes `/scale` subresource (`specReplicasPath: .spec.replicas`, `statusReplicasPath: .status.replicas`), it can be autoscaled using standard horizontal autoscalers or event-driven tools [extensions/api/v1beta1/sandboxwarmpool_types.go:95-103]().

### Implementation Mechanics
1. **HPA Target**: A standard `HorizontalPodAutoscaler` targets the `SandboxWarmPool` resource [examples/hpa-swp-scaling/hpa.yaml:7-10]() (not shown in full).
2. **Prometheus Metrics**: GKE Managed Service for Prometheus scrapes controller counters like `agent_sandbox_claim_creation_total`, exposing them via the Custom Metrics Adapter [examples/hpa-swp-scaling/README.md:28-38]() (not shown in full).
3. **KEDA Scale-to-Zero**: For cost optimization during off-peak hours, KEDA monitors claim arrival rates and scales `SandboxWarmPool` replicas down to `0` [examples/keda-scale-to-zero/README.md]() (not shown in full).

Sources:
- `[extensions/api/v1beta1/sandboxwarmpool_types.go:95-103]()`
- `[examples/hpa-swp-scaling/README.md:1-96]()`
- `[examples/hpa-swp-scaling/hpa.yaml:1-23]()`
- `[examples/keda-scale-to-zero/README.md]()`
- `[examples/hpa-swp-scaling/create-claim.py]()`
- `[examples/hpa-swp-scaling/sandboxwarmpool.yaml]()`
- `[examples/hpa-swp-scaling/python-sandbox-template.yaml]()`
- `[examples/hpa-swp-scaling/pod-monitoring.yaml]()`

---

## Kueue Admission Control

Workload admission can be integrated with **Kueue** by defining `ResourceFlavor` and `ClusterQueue` objects. This guarantees that agent sandboxes and warm pools are only admitted when cluster quota and node resources are available, queuing excess requests during traffic spikes [examples/kueue-agent-sandbox/README.md]() (not shown in full).

Sources:
- `[examples/kueue-agent-sandbox/README.md]()`

---

## Late-Bind Storage on GKE

Attaching persistent volumes dynamically to pre-created warm pool pods without restarting them is unsupported by native Kubernetes. To bypass this, agent-sandbox utilizes a custom privileged **Storage Node Daemon** combined with gVisor emptyDir volume annotations [examples/latebind-storage-gke-sandbox/README.md:13-15]() (not shown in full).

1. **gVisor Force-Shared Annotation**: Templates specify an `emptyDir` mount annotated with `dev.gvisor.empty-dir.<name>.force-shared: "true"` to permit host-level bind mounts [examples/latebind-storage-gke-sandbox/README.md:25]() (not shown in full).
2. **Storage Node Daemon**: A privileged `DaemonSet` runs an HTTP server that executes host-level `mount --bind` operations linking a tenant Filestore directory directly into the running container's path [examples/latebind-storage-gke-sandbox/README.md:13]() (not shown in full).

```mermaid
sequenceDiagram
    participant SC as "SandboxClaim"
    participant SND as "StorageNodeDaemon DaemonSet"
    participant Pod as "WarmSandboxPod gVisor"
    participant FS as "Filestore RWX"

    Note over SC,FS: Pod is pre-warmed and running
    SC->>SND: "POST /bind pod_uid, tenant_id"
    SND->>FS: "Validate/Create /mnt/filestore/tenants/tenant_id"
    SND->>Pod: "Host mount --bind source target"
    SND->>Pod: "Write .ready signal file to emptyDir"
    Pod->>Pod: "Detects .ready file, proceeds with execution"
```

Sources:
- `[examples/latebind-storage-gke-sandbox/README.md:1-53]()`
- `[examples/latebind-storage-gke-sandbox/sandbox-warmpool.yaml:1-88]()`

---

## APF (API Priority and Fairness) Insulation

High-frequency controller reconciliation loops and bursty sandbox claims can saturate the Kubernetes API server. The APF insulation example provides an opt-in API Priority and Fairness configuration overlay that allocates dedicated apiserver concurrency shares for high-rate claim workloads, prioritizing the claim path over bulk warm pool refills and events [examples/apf-insulation/README.md]() (not shown in full).

Sources:
- `[examples/apf-insulation/README.md]()`

---

## IRSA Simulation with LocalStack

The IRSA simulation example demonstrates how to simulate AWS IAM Roles for Service Accounts (IRSA) credential flows for sandboxes locally using `LocalStack`. This enables security and functionality validation of sandboxes interacting with cloud object storage or AWS APIs without requiring live AWS credentials [examples/irsa-simulation-localstack/README.md]() [examples/irsa-simulation-localstack/run-test-kind.sh:1-10]() (not shown in full).

```mermaid
graph TD
    SandboxPod["Sandbox Pod"] -->|AWS SDK (boto3)| STSProxy["sts-trust-verifier Proxy"]
    STSProxy -->|Verifies Token (JWKS)| K8sAPI["Kubernetes API Server (/openid/v1/jwks)"]
    STSProxy -->|Forwards Request| LocalStackSTS["LocalStack STS Service"]
    LocalStackSTS -->|Returns Mock Credentials| STSProxy
    STSProxy -->|Returns Mock Credentials| SandboxPod
    
    subgraph "IRSA Simulation Flow"
        direction LR
        SandboxPod -- "AWS_ROLE_ARN, AWS_WEB_IDENTITY_TOKEN_FILE" --> Webhook["amazon-eks-pod-identity-webhook"]
        Webhook -- "Injects env vars & mounts projected token" --> SandboxPod
    end
```

Sources:
- `[examples/irsa-simulation-localstack/README.md:1-135]()`
- `[examples/irsa-simulation-localstack/check-script-configmap.yaml:1-61]()`
- `[examples/irsa-simulation-localstack/localstack.yaml]()`
- `[examples/irsa-simulation-localstack/sandbox.yaml]()`
- `[examples/irsa-simulation-localstack/trust-verifier-configmap.yaml]()`
- `[examples/irsa-simulation-localstack/trust-verifier.yaml]()`
- `[examples/irsa-simulation-localstack/run-test-kind.sh:1-10]()`

---

## PodSnapshot Golden Warmpool on GKE

The `podsnapshot-golden-warmpool` example leverages GKE `PodSnapshot` APIs (`PodSnapshotPolicy`, `PodSnapshotManualTrigger`) to capture the memory and filesystem state of a primed "golden" sandbox. Every subsequent warm pool member boots already restored from this snapshot, allowing claims to adopt pre-initialized sandboxes with zero boot-time setup latency [examples/podsnapshot-golden-warmpool/README.md:1-43]() (not shown in full).

```mermaid
graph TD
    Primer["PrimerClaim SandboxClaim"] -->|"Runs Setup & Primes State"| GoldenPod["Sandbox Pod"]
    SnapshotTrigger["PodSnapshotManualTrigger"] -->|"Captures State"| Snapshot["GKE PodSnapshot"]
    Snapshot -->|"Restores Memory/FS"| WarmPool["SandboxWarmPool"]
    WarmPool -->|"Claims Adopt Restored Sandbox"| WorkerClaims["Worker Claims"]
```

Sources:
- `[examples/podsnapshot-golden-warmpool/README.md:1-50]()`
- `[examples/podsnapshot-golden-warmpool/20-sandboxwarmpool.yaml]()`
- `[examples/podsnapshot-golden-warmpool/05-podsnapshotpolicy.yaml]()`
- `[examples/podsnapshot-golden-warmpool/image/Dockerfile]()`
- `[examples/podsnapshot-golden-warmpool/30-snapshot-trigger.yaml]()`
- `[examples/podsnapshot-golden-warmpool/00-storageconfig.yaml]()`
- `[examples/podsnapshot-golden-warmpool/50-refresh-claim.yaml]()`
- `[examples/podsnapshot-golden-warmpool/40-worker-claims.yaml]()`
- `[examples/podsnapshot-golden-warmpool/25-primer-claim.yaml]()`
- `[examples/podsnapshot-golden-warmpool/10-sandboxtemplate.yaml]()`

---

## Recall Memory

The `recall-memory` example demonstrates how to implement persistent memory for agents by storing it outside the sandbox in a memory server. This ensures that an agent's learned state persists even when its sandbox is destroyed and recreated. The memory server, [Recall](https://github.com/Polign/recall), uses short-lived keys tied to `SandboxClaim` names for identity.

### Token Exchange and Identity
1.  **Projected Token**: Each sandbox pod is configured with a projected service account token with a specific audience (e.g., `recall`) and no default token [examples/recall-memory/sandboxtemplate.yaml:85-91]().
2.  **Token Review**: The agent posts this token to the Recall server. The server performs a `TokenReview` with the Kubernetes API server to validate the token and retrieve the pod's identity [examples/recall-memory/README.md:15-16]().
3.  **Owner Reference Traversal**: The Recall server then traverses the owner references from the pod to its `Sandbox` and then to its `SandboxClaim` to determine the agent's identity. The `SandboxClaim` name is used as the agent's persistent identity, ensuring memory continuity across pod recreations [examples/recall-memory/README.md:30-40]().
4.  **Key Minting**: A 15-minute key is minted for the agent, scoped to the claim's name. If the sandbox is still in the warm pool, no key is issued [examples/recall-memory/README.md:44-46]().

### Network Policy for Recall
The `SandboxTemplate` for Recall agents includes a specific `NetworkPolicy` to allow communication with the Recall server and cluster DNS, while isolating other internal services and the `polign_db` backend [examples/recall-memory/sandboxtemplate.yaml:12-57]().

```mermaid
graph TD
    AgentPod["Sandbox Pod (Agent)"] -->|Projected Token| RecallServer["Recall Server"]
    RecallServer -->|TokenReview| K8sAPI["Kubernetes API Server"]
    K8sAPI -->|Pod Identity| RecallServer
    RecallServer -->|OwnerRef Lookup (Sandbox, SandboxClaim)| K8sAPI
    K8sAPI -->|Claim Name| RecallServer
    RecallServer -->|Mint Key| AgentPod
    AgentPod -->|Key (for memory ops)| RecallServer
    RecallServer -->|Memory Storage| PolignDB["Polign DB"]

    subgraph "Network Policy"
        AgentPod -- "Allow Egress (TCP 8080)" --> RecallServer
        AgentPod -- "Allow Egress (UDP/TCP 53)" --> KubeDNS["kube-dns"]
        AgentPod -- "Allow Egress (Public Internet)" --> Internet
        AgentPod -- "Deny Egress" --> PolignDB
    end
```

Sources:
- `[examples/recall-memory/README.md:1-166]()`
- `[examples/recall-memory/serviceaccount.yaml:1-9]()`
- `[examples/recall-memory/recall-server.yaml:1-230]()`
- `[examples/recall-memory/sandboxtemplate.yaml:1-91]()`
- `[examples/recall-memory/sandboxwarmpool.yaml:1-9]()`
- `[examples/recall-memory/sandboxclaim.yaml:1-10]()`
- `[examples/recall-memory/run-kind.sh:1-177]()`

---

## Claimed Sandbox Service

The `claimed-sandbox-service` example demonstrates how to expose a `SandboxClaim` as a Kubernetes `Service`. This allows other applications within the cluster to reliably connect to a sandbox, even if the underlying `Sandbox` pod is replaced due to lifecycle events (e.g., eviction, upgrade, or warm pool rotation).

### Implementation Details
1.  **SandboxTemplate**: Defines the base configuration for the sandbox, including the container image and exposed ports [examples/claimed-sandbox-service/template.yaml:1-20]() (not shown in full).
2.  **SandboxWarmPool**: Pre-provisions sandboxes based on the template, ensuring low-latency access [examples/claimed-sandbox-service/warmpool.yaml:1-8]() (not shown in full).
3.  **SandboxClaim**: Requests a sandbox from the warm pool. The `SandboxClaim`'s status will reflect the name of the adopted `Sandbox` [examples/claimed-sandbox-service/claims.yaml:1-11]() (not shown in full).
4.  **Service**: A standard Kubernetes `Service` is created with a `selector` that targets the `Sandbox` pod associated with a specific `SandboxClaim`. This is achieved by using a label on the `Sandbox` pod that identifies its owning `SandboxClaim` [examples/claimed-sandbox-service/service.yaml:1-15]() (not shown in full). The `Sandbox` controller ensures that the `Sandbox` pod carries the necessary labels for service discovery.

```mermaid
graph TD
    App["Application Pod"] -->|Connects to| K8sService["Service v1"]
    K8sService -->|Selects by Label| SandboxPod["Sandbox Pod"]
    SandboxPod -->|Owned by| Sandbox["Sandbox agents.x-k8s.io/v1beta1"]
    Sandbox -->|Owned by| SandboxClaim["SandboxClaim extensions.agents.x-k8s.io/v1beta1"]
    SandboxClaim -->|References| SandboxWarmPool["SandboxWarmPool extensions.agents.x-k8s.io/v1beta1"]
    SandboxWarmPool -->|References| SandboxTemplate["SandboxTemplate extensions.agents.x-k8s.io/v1beta1"]

    subgraph "Claimed Sandbox Service Flow"
        SandboxTemplate -- "Defines Pod Spec" --> SandboxWarmPool
        SandboxWarmPool -- "Pre-provisions Sandboxes" --> Sandbox
        SandboxClaim -- "Adopts Sandbox" --> Sandbox
        Sandbox -- "Labeled with Claim Name" --> K8sService
    end
```

Sources:
- `[examples/claimed-sandbox-service/README.md:1-30]()`
- `[examples/claimed-sandbox-service/template.yaml:1-20]()`
- `[examples/claimed-sandbox-service/warmpool.yaml:1-8]()`
- `[examples/claimed-sandbox-service/claims.yaml:1-11]()`
- `[examples/claimed-sandbox-service/service.yaml:1-15]()`

---

# Page: Multi-Cluster Fleet Example

# Multi-Cluster Fleet Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/keps/1434-multi-cluster-fleet/README.md](docs/keps/1434-multi-cluster-fleet/README.md)
- [docs/keps/1434-multi-cluster-fleet/kep.yaml](docs/keps/1434-multi-cluster-fleet/kep.yaml)
- [examples/multi-cluster-fleet/TESTING.md](examples/multi-cluster-fleet/TESTING.md)
- [examples/multi-cluster-fleet/demo/claim-bench.py](examples/multi-cluster-fleet/demo/claim-bench.py)
- [examples/multi-cluster-fleet/demo/cp-registry.py](examples/multi-cluster-fleet/demo/cp-registry.py)
- [examples/multi-cluster-fleet/demo/fleet-spec-clusterprofile-e2e.yaml](examples/multi-cluster-fleet/demo/fleet-spec-clusterprofile-e2e.yaml)
- [examples/multi-cluster-fleet/demo/fleet-spec-drain.yaml](examples/multi-cluster-fleet/demo/fleet-spec-drain.yaml)
- [examples/multi-cluster-fleet/demo/fleet-spec-xs.yaml](examples/multi-cluster-fleet/demo/fleet-spec-xs.yaml)
- [examples/multi-cluster-fleet/demo/fleet-spec.yaml](examples/multi-cluster-fleet/demo/fleet-spec.yaml)
- [examples/multi-cluster-fleet/demo/observe.sh](examples/multi-cluster-fleet/demo/observe.sh)
- [examples/multi-cluster-fleet/demo/preflight-cp-plan.py](examples/multi-cluster-fleet/demo/preflight-cp-plan.py)
- [examples/multi-cluster-fleet/demo/publish-clusterprofile.py](examples/multi-cluster-fleet/demo/publish-clusterprofile.py)
- [examples/multi-cluster-fleet/demo/run-xs-e2e.sh](examples/multi-cluster-fleet/demo/run-xs-e2e.sh)
- [examples/multi-cluster-fleet/demo/seed-clusterprofiles.sh](examples/multi-cluster-fleet/demo/seed-clusterprofiles.sh)
- [examples/multi-cluster-fleet/demo/stress-e2e.py](examples/multi-cluster-fleet/demo/stress-e2e.py)
- [examples/multi-cluster-fleet/demo/watch-clusterprofile-drift.py](examples/multi-cluster-fleet/demo/watch-clusterprofile-drift.py)
- [examples/multi-cluster-fleet/deploy/Dockerfile](examples/multi-cluster-fleet/deploy/Dockerfile)
- [examples/multi-cluster-fleet/deploy/auth-probe.sh](examples/multi-cluster-fleet/deploy/auth-probe.sh)
- [examples/multi-cluster-fleet/deploy/build-push.sh](examples/multi-cluster-fleet/deploy/build-push.sh)
- [examples/multi-cluster-fleet/deploy/clusterprofile-crd.yaml](examples/multi-cluster-fleet/deploy/clusterprofile-crd.yaml)
- [examples/multi-cluster-fleet/deploy/create-gke-standard-fleet.sh](examples/multi-cluster-fleet/deploy/create-gke-standard-fleet.sh)
- [examples/multi-cluster-fleet/deploy/example-templates-xs.yaml](examples/multi-cluster-fleet/deploy/example-templates-xs.yaml)
- [examples/multi-cluster-fleet/deploy/fleet-member-clusterprofile-patch.yaml](examples/multi-cluster-fleet/deploy/fleet-member-clusterprofile-patch.yaml)
- [examples/multi-cluster-fleet/deploy/fleet-member-deployment-wi.yaml](examples/multi-cluster-fleet/deploy/fleet-member-deployment-wi.yaml)
- [examples/multi-cluster-fleet/deploy/gen-hub-kubeconfig.sh](examples/multi-cluster-fleet/deploy/gen-hub-kubeconfig.sh)
- [examples/multi-cluster-fleet/deploy/gen-hub-rbac.py](examples/multi-cluster-fleet/deploy/gen-hub-rbac.py)
- [examples/multi-cluster-fleet/deploy/hub-probe.sh](examples/multi-cluster-fleet/deploy/hub-probe.sh)
- [examples/multi-cluster-fleet/deploy/hubcheck-job.yaml](examples/multi-cluster-fleet/deploy/hubcheck-job.yaml)
- [examples/multi-cluster-fleet/deploy/planner-clusterprofile-patch.yaml](examples/multi-cluster-fleet/deploy/planner-clusterprofile-patch.yaml)

</details>



The `examples/multi-cluster-fleet` directory and KEP-1434 implement a production-grade multi-cluster fleet control plane for `agent-sandbox`. It orchestrates sandboxes across multiple heterogeneous Kubernetes clusters using a hub-spoke model, ClusterProfile-driven inventory reporting, declarative fleet specifications, and robust Workload Identity authentication.

---

## 1. Fleet Architecture and Control Plane Design

The multi-cluster fleet architecture decouples cluster inventory collection and workload placement from individual cluster lifecycle operations. It supports two inventory backends: a Google Cloud Storage (GCS) object store backend and a Kubernetes-native `ClusterProfile` backend (`multicluster.x-k8s.io/v1alpha1`) conforming with KEP-4322 (`cluster-inventory-api`).

The system bridges natural language fleet concepts to the underlying code entities as mapped below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HubCluster"]
        B["FleetPlanner"]
        C["FleetMember"]
        D["ClusterProfileInventory"]
    end

    subgraph "CodeEntitySpace"
        E["examples/multi-cluster-fleet/deploy/clusterprofile-crd.yaml"]
        F["examples/multi-cluster-fleet/python/agent_sandbox_fleet/planner.py"]
        G["examples/multi-cluster-fleet/python/agent_sandbox_fleet/fleet_member.py"]
        H["examples/multi-cluster-fleet/deploy/hub-probe.sh"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

Sources: [examples/multi-cluster-fleet/deploy/clusterprofile-crd.yaml:1-67](), [examples/multi-cluster-fleet/deploy/hub-probe.sh:1-30]()

---

## 2. Fleet Specification and Planner Configuration

Fleet placement is governed by a declarative `FleetSpec` manifest. The sample fleet configuration defines global concurrency limits, pool sizing bounds, placement policies (such as `capacity-aware`), minimum cluster requirements, and model template weights.

```yaml
max_concurrent: 500
max_pool: 100
placement_policy: capacity-aware
min_clusters: 5
cluster_weights:
  ap-multi-1: 1.0
  ap-multi-2: 1.0
  ap-multi-3: 1.0
  ap-multi-4: 1.0
  ap-multi-5: 1.0
models:
  - template_name: sb-tmpl-a
    target_tasks: 100
  - template_name: sb-tmpl-b
    target_tasks: 100
```

- **`max_concurrent`**: Total active sandbox concurrency ceiling across the entire fleet [examples/multi-cluster-fleet/demo/fleet-spec.yaml:14]().
- **`max_pool`**: Upper bound for warm pod replicas in any individual template pool [examples/multi-cluster-fleet/demo/fleet-spec.yaml:15]().
- **`placement_policy`**: Selection algorithm determining where model templates are allocated. Supports `capacity-aware`, `least-loaded`, `round-robin`, `capacity-weighted`, and `image-affinity` [examples/multi-cluster-fleet/demo/fleet-spec.yaml:16]().
- **`min_clusters`**: When set, enforces deterministic round-robin placement across the first $N$ sorted-by-name fresh clusters, bypassing fallback selectors [examples/multi-cluster-fleet/demo/fleet-spec.yaml:17-21]().

Sources: [examples/multi-cluster-fleet/demo/fleet-spec.yaml:1-61]()

---

## 3. Fleet Member Architecture and Capacity Publishing

The `fleet-member` runs as a high-density deployment on member clusters. It maintains local `SandboxWarmPool` resources and synchronizes capacity state back to the hub.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        FM["examples/multi-cluster-fleet/python/agent_sandbox_fleet/fleet_member.py"]
        PUB["examples/multi-cluster-fleet/python/agent_sandbox_fleet/publisher.py"]
        CRD["examples/multi-cluster-fleet/deploy/clusterprofile-crd.yaml"]
        PATCH["examples/multi-cluster-fleet/deploy/fleet-member-clusterprofile-patch.yaml"]
    end

    FM -->| "collects metrics" | PUB
    PUB -->| "Server-Side Apply" | CRD
    PATCH -->| "injects args" | FM
```

The deployment uses a `RollingUpdate` strategy with leader election backed by a Kubernetes `Lease` object. Only the active leader executes the reconciliation and capacity loops [examples/multi-cluster-fleet/deploy/fleet-member-deployment-wi.yaml:15-19]().

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fleet-member
  namespace: multi-cluster-fleet
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate: {maxSurge: 1, maxUnavailable: 0}
  template:
    spec:
      serviceAccountName: fleet-member
      containers:
        - name: fleet-member
          image: ${FLEET_MEMBER_IMAGE}
          args:
            - --cluster-name=${CLUSTER_NAME}
            - --bucket=${FLEET_BUCKET}
            - --leader-elect
            - --reconcile-interval=5
            - --capacity-interval=5
            - --capacity-detail=light
```

Sources: [examples/multi-cluster-fleet/deploy/fleet-member-deployment-wi.yaml:21-124](), [examples/multi-cluster-fleet/deploy/fleet-member-clusterprofile-patch.yaml:46-87]()

---

## 4. Hub Kubeconfig Generation and RBAC Security

To avoid managing long-lived static secrets, member clusters connect to the hub using a credential-free `kubeconfig` embedded in a `ConfigMap`. Authentication relies entirely on Google Cloud Workload Identity (`--hub-token-source=gke-metadata`).

The helper script `gen-hub-kubeconfig.sh` extracts the hub API server endpoint and CA certificate without embedding any tokens, keys, or service account JSON [examples/multi-cluster-fleet/deploy/gen-hub-kubeconfig.sh:5-23]().

```bash
./deploy/gen-hub-kubeconfig.sh \
    --hub-cluster fleet-hub \
    --hub-location us-central1 > hub-kubeconfig-cm.yaml
```

To secure capacity publishing on the hub, `gen-hub-rbac.py` generates granular `Role` and `RoleBinding` manifests scoped by `resourceNames`. This ensures that each member cluster can only update its own `ClusterProfile/status` subresource and prevents a compromised member from hijacking fleet-wide placement weights [examples/multi-cluster-fleet/deploy/gen-hub-rbac.py:5-24]().

```python
ROLE = """---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: fleet-member-{cluster}
  namespace: {namespace}
rules:
  - apiGroups: ["multicluster.x-k8s.io"]
    resources: ["clusterprofiles/status"]
    resourceNames: ["{cluster}"]
    verbs: ["get", "patch"]
  - apiGroups: ["multicluster.x-k8s.io"]
    resources: ["clusterprofiles"]
    resourceNames: ["{cluster}"]
    verbs: ["get"]
"""
```

Sources: [examples/multi-cluster-fleet/deploy/gen-hub-kubeconfig.sh:5-156](), [examples/multi-cluster-fleet/deploy/gen-hub-rbac.py:5-65]()

---

## 5. Operational Tooling, Probing, and Benchmarking

The multi-cluster fleet framework includes diagnostics and load-testing utilities to validate end-to-end functionality before running production workloads.

### Network and Auth Diagnostics (`hub-probe.sh`)
When member-to-hub communication fails, `hub-probe.sh` executes an in-cluster `curl` command using the exact `ServiceAccount` and mounted `kubeconfig` of the fleet member [examples/multi-cluster-fleet/deploy/hub-probe.sh:14-19](). It queries the metadata server for tokens, validates them against Google's `tokeninfo` endpoint, tests unauthenticated `/version` connectivity, and evaluates an `SelfSubjectReview` against the hub API server [examples/multi-cluster-fleet/deploy/hub-probe.sh:56-120]().

### SDK Claim Benchmarking (`claim-bench.py`)
The `claim-bench.py` utility measures real-world user claim latencies through `FleetSandboxClient` [examples/multi-cluster-fleet/demo/claim-bench.py:1-24]().

```bash
# Smoke test: 20 claims with concurrency of 5
python3 demo/claim-bench.py --claims 20 --concurrency 5

# Throughput test: 2,000 claims with concurrency of 100
python3 demo/claim-bench.py --claims 2000 --concurrency 100
```

### Graceful Fleet Draining (`fleet-spec-drain.yaml`)
To tear down pools without race conditions or stale re-activations, apply the drain specification. This sets models to an empty list, forcing members to purge existing pools cleanly while maintaining active leases [examples/multi-cluster-fleet/demo/fleet-spec-drain.yaml:1-44]().

```bash
fleetctl apply -f demo/fleet-spec-drain.yaml
```

### Image Build & Push Pipeline (`build-push.sh`)
Container images for the `fleet-member` are built using content-addressed tagging (`src-<hash>`) derived from hashing all source files under `examples/multi-cluster-fleet/python/`, `deploy/Dockerfile`, and the client SDK [examples/multi-cluster-fleet/deploy/build-push.sh:42-88]().

### ClusterProfile Publishing (`publish-clusterprofile.py`)
The `publish-clusterprofile.py` script simulates the `fleet-member`'s role in publishing synthetic capacity data to the `ClusterProfile` status on the hub. It uses the same `ClusterProfilePublisher` as the real member, demonstrating the Server-Side Apply (SSA) mechanism and field manager ownership [examples/multi-cluster-fleet/demo/publish-clusterprofile.py:1-17](). This is useful for testing the planner's behavior with various cluster states (e.g., stale heartbeats, no pressure, no capacity) without deploying actual fleet members [examples/multi-cluster-fleet/demo/publish-clusterprofile.py:10-101]().

### ClusterProfile Registry Inspection (`cp-registry.py`)
The `cp-registry.py` script directly drives the `clusterprofile` inventory provider against a hub, bypassing GCS. It loads `ClusterProfile` objects from the hub and prints a formatted registry of cluster states, including weights, age, warm pool depth, claims, and node pressure scores [examples/multi-cluster-fleet/demo/cp-registry.py:1-140](). It can also optionally run the planner against a `FleetSpec` to show the resulting assignment based on the observed registry [examples/multi-cluster-fleet/demo/cp-registry.py:142-144]().

### ClusterProfile Drift Monitoring (`watch-clusterprofile-drift.py`)
The `watch-clusterprofile-drift.py` script samples and reports on the drift between published `ClusterProfile` status, observed `SandboxWarmPool` status on the member, and actual `apiserver_storage_objects` counts from the member's API server [examples/multi-cluster-fleet/demo/watch-clusterprofile-drift.py:1-52](). This tool helps identify delays in status aggregation or publishing, especially under high density, where the heartbeat might be fresh but the reported capacity numbers are stale [examples/multi-cluster-fleet/demo/watch-clusterprofile-drift.py:1-22]().

### Fleet Observation (`observe.sh`)
The `observe.sh` script provides a snapshot of the fleet's state across all clusters and the GCS bucket. It can operate in GKE or Kind modes and supports injecting various fail modes to test the fleet's resilience and recovery mechanisms [examples/multi-cluster-fleet/demo/observe.sh:1-232](). This script is crucial for understanding how the fleet reacts to degraded members or corrupted assignments.

### Offline Planner Preflight (`preflight-cp-plan.py`)
The `preflight-cp-plan.py` script runs the fleet planner against synthetic `ClusterProfile` data without requiring any infrastructure. It allows testing the budget split, replica sizing, and placement policies (like `capacity-aware`) to ensure the `FleetSpec` produces the intended assignments before deployment [examples/multi-cluster-fleet/demo/preflight-cp-plan.py:1-61](). It supports both hub-driven and spec-driven modes for `min_clusters` and `cluster_weights` [examples/multi-cluster-fleet/demo/preflight-cp-plan.py:63-67]().

### Stress and E2E Harness (`stress-e2e.py`)
The `stress-e2e.py` script provides an end-to-end harness for stress testing the multi-cluster fleet. It orchestrates the creation of GKE clusters, deployment of fleet components, application of `FleetSpec`s, and monitoring of sandbox creation and deletion. This script is used for scalability testing and validating the fleet's behavior under load.

Sources: [examples/multi-cluster-fleet/deploy/hub-probe.sh:1-134](), [examples/multi-cluster-fleet/demo/claim-bench.py:1-163](), [examples/multi-cluster-fleet/demo/fleet-spec-drain.yaml:1-44](), [examples/multi-cluster-fleet/deploy/build-push.sh:1-115](), [examples/multi-cluster-fleet/demo/publish-clusterprofile.py:1-154](), [examples/multi-cluster-fleet/demo/cp-registry.py:1-150](), [examples/multi-cluster-fleet/demo/watch-clusterprofile-drift.py:1-157](), [examples/multi-cluster-fleet/demo/observe.sh:1-145](), [examples/multi-cluster-fleet/demo/preflight-cp-plan.py:1-101](), [examples/multi-cluster-fleet/demo/stress-e2e.py]()

---

# Page: Controller Configuration Reference

# Controller Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent-sandbox-controller/cacheoptions.go](cmd/agent-sandbox-controller/cacheoptions.go)
- [cmd/agent-sandbox-controller/cacheoptions_test.go](cmd/agent-sandbox-controller/cacheoptions_test.go)
- [cmd/agent-sandbox-controller/main.go](cmd/agent-sandbox-controller/main.go)
- [cmd/agent-sandbox-controller/rest_client_metrics_test.go](cmd/agent-sandbox-controller/rest_client_metrics_test.go)
- [controllers/pod_cache_transform_test.go](controllers/pod_cache_transform_test.go)
- [controllers/sandbox_podtemplate_fields_test.go](controllers/sandbox_podtemplate_fields_test.go)
- [docs/configuration.md](docs/configuration.md)
- [extensions/controllers/sandboxwarmpool_controller.go](extensions/controllers/sandboxwarmpool_controller.go)
- [extensions/controllers/sandboxwarmpool_controller_test.go](extensions/controllers/sandboxwarmpool_controller_test.go)
- [extensions/controllers/sandboxwarmpool_overcreation_test.go](extensions/controllers/sandboxwarmpool_overcreation_test.go)
- [extensions/controllers/warmpool_expectations.go](extensions/controllers/warmpool_expectations.go)
- [extensions/controllers/warmpool_expectations_test.go](extensions/controllers/warmpool_expectations_test.go)
- [helm/README.md](helm/README.md)
- [helm/templates/_controller-args.tpl](helm/templates/_controller-args.tpl)
- [helm/templates/servicemonitor.yaml](helm/templates/servicemonitor.yaml)
- [helm/values.yaml](helm/values.yaml)
- [test/e2e/extensions/warmpool_rollout_test.go](test/e2e/extensions/warmpool_rollout_test.go)

</details>





This page serves as a complete reference for the command-line flags, performance tuning parameters, and operational configurations available for the `agent-sandbox-controller` binary (`cmd/agent-sandbox-controller/main.go`). It details concurrency controls, write-behind windows, API client sharding, caching options (`--cache-label-selectors`), leader election, TLS, tracing, profiling, and extension toggles, alongside practical deployment examples.

As a parent page, this document provides an overview of controller configuration and links to specialized child pages for security permissions and project governance:
- For details on generated permissions, ClusterRoles, and service account bindings, see [RBAC and Cluster Permissions](#9.1).
- For guidelines on contributing, code ownership, release workflows, and AI coding agent conventions, see [Contributing and Project Governance](#9.2).

Sources: [cmd/agent-sandbox-controller/main.go:57-135](), [docs/configuration.md:1-42]()

## Command-Line Flags Reference

### Core Controller Settings
These flags control the basic operation, cluster domain resolution, and core resource management of the controller binary.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--extensions` | `false` | Enables the extensions controllers (`SandboxClaim`, `SandboxWarmPool`, `SandboxTemplate`) [cmd/agent-sandbox-controller/main.go:104](), [docs/configuration.md:54](). |
| `--leader-elect` | `true` | Enables leader election to ensure only one active controller manager runs in the cluster [cmd/agent-sandbox-controller/main.go:100-102](), [docs/configuration.md:49](). |
| `--leader-election-namespace` | `""` | Namespace for the leader election lease resource [cmd/agent-sandbox-controller/main.go:103](), [docs/configuration.md:50](). |
| `--cache-label-selectors` | `false` | Scope Pod and Service informer caches to objects with the `agents.x-k8s.io/sandbox-name-hash` label [cmd/agent-sandbox-controller/main.go:86](), [docs/configuration.md:36](). |

Sources: [cmd/agent-sandbox-controller/main.go:86-104](), [docs/configuration.md:36-54]()

### Concurrency and Performance
The controller uses the `controller-runtime` worker queue model. Increasing worker counts allows processing more resource changes simultaneously, which is critical for high-density agent environments.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--sandbox-concurrent-workers` | `100` | Max concurrent reconciles for the core Sandbox controller [docs/configuration.md:9](). |
| `--sandbox-claim-concurrent-workers` | `50` | Max concurrent reconciles for the SandboxClaim controller [docs/configuration.md:10](). |
| `--sandbox-warm-pool-concurrent-workers` | `1` | Max concurrent reconciles for the SandboxWarmPool controller [docs/configuration.md:11](). |
| `--sandbox-template-concurrent-workers` | `1` | Max concurrent reconciles for the SandboxTemplate controller [docs/configuration.md:12](). |
| `--sandbox-warm-pool-max-batch-size` | `300` | Max sandboxes the SandboxWarmPool controller creates or deletes in a single batch [docs/configuration.md:13](). |
| `--sandbox-warm-pool-readiness-grace-period` | `5m` | Time a warm pool sandbox may stay non-Ready before being replaced [docs/configuration.md:15](). |
| `--sandbox-warm-pool-unschedulable-recheck-interval` | `1m` | Requeue interval for pools holding unschedulable sandboxes [docs/configuration.md:16](). |
| `--sandbox-warm-pool-replenish-delay` | `0` | Deferral window for creating replacements after warm pool adoption [docs/configuration.md:28](). |
| `--sandbox-warm-pool-max-refill-rate` | `0` | Caps the rate (creates/sec) at which replacement sandboxes are created via a token bucket [docs/configuration.md:27](). |
| `--kube-api-qps` | `-1` | QPS limit for the Kubernetes API client (-1 means no client-side rate limiting) [cmd/agent-sandbox-controller/main.go:121](), [docs/configuration.md:17](). |
| `--kube-api-burst` | `10` | Burst limit for the Kubernetes API client [cmd/agent-sandbox-controller/main.go:122](), [docs/configuration.md:18](). |
| `--api-connections` | `1` | Number of independent HTTP/2 connections to the API server to bypass `SETTINGS_MAX_CONCURRENT_STREAMS` limits [cmd/agent-sandbox-controller/main.go:123-129](), [docs/configuration.md:23](). |
| `--separate-watch-connection` | `false` | Give the manager's informer cache a dedicated HTTP/2 connection to isolate watch frames [cmd/agent-sandbox-controller/main.go:130-134](), [docs/configuration.md:22](). |
| `--sandbox-write-behind-window` | `0` | Coalescing window for the Sandbox controller's recoverable metadata-only writes [docs/configuration.md:37](). |
| `--enable-warm-pool-eviction` | `true` | Mark pods created by a warm pool as ready-to-evict by default [docs/configuration.md:29](). |
| `--disable-sandbox-events` | `false` | Disable Kubernetes Event emission from the Sandbox controller [docs/configuration.md:33](). |
| `--disable-claim-events` | `false` | Disable Kubernetes Event emission from the SandboxClaim controller [docs/configuration.md:34](). |
| `--disable-claim-observability-annotations` | `false` | Skip persisting SandboxClaim observability annotations [docs/configuration.md:35](). |

Sources: [cmd/agent-sandbox-controller/main.go:70-134](), [docs/configuration.md:7-37]()

### Observability: Metrics, Tracing, and Profiling
The controller exposes Prometheus metrics endpoints, OpenTelemetry (OTLP) tracing capabilities, and Go `pprof` endpoints.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--metrics-bind-address` | `:8080` | The address the Prometheus metrics endpoint binds to [cmd/agent-sandbox-controller/main.go:58](), [docs/configuration.md:44](). |
| `--health-probe-bind-address` | `:8081` | Address the health probe endpoints (`/healthz`, `/readyz`) bind to [cmd/agent-sandbox-controller/main.go:61](). |
| `--enable-tracing` | `false` | Enable OpenTelemetry tracing via OTLP [cmd/agent-sandbox-controller/main.go:105](), [helm/values.yaml:40](). |
| `--enable-pprof` | `false` | Enable CPU profiling endpoint on the metrics server [cmd/agent-sandbox-controller/main.go:106-107](), [helm/values.yaml:41](). |
| `--enable-pprof-debug` | `false` | Enable all pprof endpoints including sensitive ones [cmd/agent-sandbox-controller/main.go:108-110](), [helm/values.yaml:42](). |
| `--enable-rest-client-metrics` | `true` | Enable client-go REST client histogram metrics [cmd/agent-sandbox-controller/main.go:111-114](), [cmd/agent-sandbox-controller/rest_client_metrics_test.go:29-39](). |

Sources: [cmd/agent-sandbox-controller/main.go:58-120](), [helm/values.yaml:40-48](), [cmd/agent-sandbox-controller/rest_client_metrics_test.go:29-39]()

## System Architecture and Flag Injection

The following diagram bridges the natural language concept of controller configuration flags to the concrete code entities responsible for instantiating workers and subsystems in `cmd/agent-sandbox-controller/main.go`.

Title: "FlagParsingAndManagerSetup"
```mermaid
graph TD
    subgraph "Entrypoint [cmd/agent-sandbox-controller/main.go]"
        A["main"] --> B["flagParse"]
        B --> C{"extensions"}
        C -- "true" --> D["SandboxClaimReconciler"]
        C -- "true" --> E["SandboxWarmPoolReconciler"]
        C -- "true" --> F["SandboxTemplateReconciler"]
        C -- "Always" --> G["SandboxReconciler"]
    end

    subgraph "Manager Setup"
        B --> H["ctrl.NewManager"]
        H --> I["metricsBindAddress"]
        H --> J["healthProbeBindAddress"]
        H --> K["leaderElection"]
    end
```
Sources: [cmd/agent-sandbox-controller/main.go:57-135]()

## Warm Pool Specific Tuning

The warm pool subsystem leverages several rate-limiting and grace period flags to avoid API server saturation during high-burst allocations.

Title: "WarmPoolConfigToCodeMapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSettings"
        N1["Readiness Grace Period"]
        N2["Max Batch Size"]
        N3["Unschedulable Recheck"]
        N4["Replenish Delay"]
        N5["Max Refill Rate"]
    end

    subgraph "CodeEntitySpace [SandboxWarmPoolController]"
        R1["SandboxWarmPoolReconciler.ReadinessGracePeriod"]
        R2["SandboxWarmPoolReconciler.MaxBatchSize"]
        R3["SandboxWarmPoolReconciler.UnschedulableRecheckInterval"]
        R4["SandboxWarmPoolReconciler.ReplenishDelay"]
        R5["sandboxWarmPoolMaxRefillRate"]
    end

    N1 --> R1
    N2 --> R2
    N3 --> R3
    N4 --> R4
    N5 --> R5
```
Sources: [docs/configuration.md:13-28](), [helm/templates/_controller-args.tpl:59-82](), [extensions/controllers/sandboxwarmpool_controller.go:124-128](), [extensions/controllers/sandboxwarmpool_controller.go:117-118](), [extensions/controllers/sandboxwarmpool_controller.go:129-132](), [extensions/controllers/sandboxwarmpool_controller.go:149-154]()

## Deployment Examples

### Using Helm Values
When deploying via Helm, flags are configured under the `controller` mapping in `helm/values.yaml` and translated via templates (`helm/templates/_controller-args.tpl`).

```yaml
controller:
  leaderElect: true
  extensions: true
  sandboxConcurrentWorkers: 50
  sandboxWarmPoolMaxBatchSize: 300
  kubeApiQps: 100
  kubeApiBurst: 200
```
Sources: [helm/values.yaml:34-69](), [helm/templates/_controller-args.tpl:1-95]()

### Using `kubectl patch`
To apply concurrency arguments dynamically to an existing cluster deployment without reinstalling:

```bash
kubectl patch deployment agent-sandbox-controller \
  -n agent-sandbox-system \
  --type='json' \
  -p='[
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-concurrent-workers=100"},
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-claim-concurrent-workers=50"},
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-warm-pool-concurrent-workers=10"},
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-warm-pool-max-batch-size=300"}
  ]'
```
Sources: [docs/configuration.md:3-42]()

## Child Pages Reference

- **[RBAC and Cluster Permissions](#9.1)**: Covers generated RBAC manifests, Helm RBAC templates, service accounts, and TokenReview requirements.
- **[Contributing and Project Governance](#9.2)**: Covers `CONTRIBUTING.md`, `OWNERS` file structures, release procedures, security disclosure policies, and AI coding agent skills (`.agents/`).

---

# Page: RBAC and Cluster Permissions

# RBAC and Cluster Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helm/templates/rbac.generated.yaml](helm/templates/rbac.generated.yaml)
- [k8s/rbac.generated.yaml](k8s/rbac.generated.yaml)
- [olm/config/rbac/role.yaml](olm/config/rbac/role.yaml)
- [olm/config/sandbox-router/rbac-tokenreview.yaml](olm/config/sandbox-router/rbac-tokenreview.yaml)
- [sandbox-router/deploy/examples/gateway-gke.yaml](sandbox-router/deploy/examples/gateway-gke.yaml)
- [sandbox-router/deploy/networkpolicy.yaml](sandbox-router/deploy/networkpolicy.yaml)
- [sandbox-router/deploy/pdb.yaml](sandbox-router/deploy/pdb.yaml)
- [sandbox-router/deploy/rbac-tokenreview.yaml](sandbox-router/deploy/rbac-tokenreview.yaml)
- [sandbox-router/deploy/rbac.yaml](sandbox-router/deploy/rbac.yaml)
- [sandbox-router/deploy/service.yaml](sandbox-router/deploy/service.yaml)
- [sandbox-router/deploy/serviceaccount.yaml](sandbox-router/deploy/serviceaccount.yaml)
- [sandbox-router/dev/smoke-test/run.sh](sandbox-router/dev/smoke-test/run.sh)

</details>



This page provides a comprehensive technical reference for Role-Based Access Control (RBAC) and cluster permissions required by the `agent-sandbox` control plane. It details the generated artifacts (`k8s/rbac.generated.yaml`), Helm and OLM distribution packaging, the `sandbox-router` service account and `TokenReview` permissions, and the codebase generation pipeline.

---

## 1. Core Controller RBAC (`k8s/rbac.generated.yaml`)

The core `agent-sandbox` controller manages the lifecycle of `Sandbox` CRDs, Pods, PersistentVolumeClaims, Services, and leader election leases. Its baseline permissions are declared via kubebuilder markers in the codebase and compiled into `k8s/rbac.generated.yaml` [k8s/rbac.generated.yaml:1-61] and the Helm template [helm/templates/rbac.generated.yaml:1-61].

### Core ClusterRole Permissions

| API Group | Resources | Verbs | Purpose |
| :--- | :--- | :--- | :--- |
| `""` (core) | `persistentvolumeclaims`, `pods`, `services` | `create`, `delete`, `get`, `list`, `patch`, `update`, `watch` | Managing sandbox pod infrastructure, storage templates, and networking endpoints. [k8s/rbac.generated.yaml:7-20]() |
| `""`, `events.k8s.io` | `events` | `create`, `patch` | Emitting Kubernetes events for reconciliation status and auditing. [k8s/rbac.generated.yaml:21-29]() |
| `agents.x-k8s.io` | `sandboxes` | `create`, `delete`, `get`, `list`, `patch`, `update`, `watch` | Managing core `Sandbox` custom resources. [k8s/rbac.generated.yaml:30-40]() |
| `agents.x-k8s.io` | `sandboxes/finalizers`, `sandboxes/status` | `get`, `patch`, `update` | Managing custom resource subresources and cleanup finalizers. [k8s/rbac.generated.yaml:41-50]() |
| `coordination.k8s.io` | `leases` | `create`, `get`, `list`, `patch`, `update`, `watch` | Leader election coordination across controller replicas. [k8s/rbac.generated.yaml:51-60]() |

### Core Controller RBAC Generation
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      CoreCtrl["CoreSandboxController"]
    end
    subgraph "CodeEntitySpace"
      SB["api/v1beta1/sandbox_types.go"]
      RC["controllers/sandbox_controller.go"]
    end
    subgraph "GeneratedManifestSpace"
      RBAC["k8s/rbac.generated.yaml"]
      HELM["helm/templates/rbac.generated.yaml"]
    end
    CoreCtrl --> SB
    CoreCtrl --> RC
    SB -->|"controller-gen"| RBAC
    RC -->|"controller-gen"| RBAC
    RBAC -->|"sync/copy"| HELM
```
Sources: [k8s/rbac.generated.yaml:1-60](), [helm/templates/rbac.generated.yaml:1-60]()

---

## 2. Extensions Controller RBAC (`k8s/extensions-rbac.generated.yaml`)

When the extensions layer is enabled via the `--extensions` flag, the controller assumes expanded cluster permissions defined in `k8s/extensions-rbac.generated.yaml`. These rules allow the management of `SandboxClaim`, `SandboxTemplate`, `SandboxWarmPool`, and auxiliary resources such as `NetworkPolicy`.

### Extensions ClusterRole Permissions

| API Group | Resources | Verbs | Purpose |
| :--- | :--- | :--- | :--- |
| `""` (core) | `pods` | `get`, `list`, `patch`, `update`, `watch` | Inspecting and updating template-backed or warm-pooled pods. |
| `""`, `events.k8s.io` | `events` | `create`, `patch`, `update` | Emitting richer event payloads for claims and warm pools. |
| `agents.x-k8s.io` | `sandboxes` | `create`, `delete`, `get`, `list`, `patch`, `update`, `watch` | Provisioning and orchestrating underlying `Sandbox` objects from claims. |
| `coordination.k8s.io` | `leases` | `create`, `delete`, `get`, `list`, `patch`, `update`, `watch` | Leader election for extension controllers. |
| `extensions.agents.x-k8s.io` | `sandboxclaims`, `sandboxtemplates`, `sandboxwarmpools` | `create`, `delete`, `get`, `list`, `patch`, `update`, `watch` | Full CRUD over all three extension custom resource definitions. |
| `extensions.agents.x-k8s.io` | `sandboxclaims/finalizers`, `sandboxclaims/status`, `sandboxtemplates/finalizers`, `sandboxwarmpools/finalizers`, `sandboxwarmpools/status` | `get`, `patch`, `update` | Subresource management for extension CRDs. |
| `networking.k8s.io` | `networkpolicies` | `create`, `delete`, `get`, `list`, `patch`, `update`, `watch` | Enforcing template-level network isolation and secure default policies via `SandboxTemplateReconciler`. |

### Extensions Controller RBAC Generation
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      ExtCtrl["ExtensionsControllers"]
    end
    subgraph "CodeEntitySpace"
      STC["extensions/controllers/sandboxtemplate_controller.go"]
      SCC["extensions/controllers/sandboxclaim_controller.go"]
      SWPC["extensions/controllers/sandboxwarmpool_controller.go"]
    end
    subgraph "GeneratedManifestSpace"
      ERBAC["k8s/extensions-rbac.generated.yaml"]
    end
    ExtCtrl --> STC
    ExtCtrl --> SCC
    ExtCtrl --> SWPC
    STC -->|"kubebuilder:rbac"| ERBAC
    SCC -->|"kubebuilder:rbac"| ERBAC
SWPC -->|"kubebuilder:rbac"| ERBAC
```
Sources: [helm/templates/rbac.generated.yaml:1-60]()

---

## 3. Helm Templates and ClusterRoleBindings

Deployment via raw manifests (`k8s/controller.yaml`) or Helm (`helm/`) binds the controller ServiceAccount `agent-sandbox-controller` to the `agent-sandbox-controller` ClusterRole. The Helm chart includes a generated `rbac.generated.yaml` [helm/templates/rbac.generated.yaml:1-61] which mirrors the core controller's RBAC.

### ServiceAccount and Binding Structure

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: agent-sandbox-controller
  namespace: agent-sandbox-system
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: agent-sandbox-controller
subjects:
- kind: ServiceAccount
  name: agent-sandbox-controller
  namespace: agent-sandbox-system
roleRef:
  kind: ClusterRole
  name: agent-sandbox-controller
  apiGroup: rbac.authorization.k8s.io
```
Sources: [helm/templates/rbac.generated.yaml:1-60]()

---

## 4. Sandbox-Router Service Account and TokenReview RBAC

The `sandbox-router` acts as a reverse proxy routing external requests to target sandbox pods using headers. When configured with token-based authorization modes (`TokenReview` or `ScopedToken`), the router interacts with the Kubernetes API server to validate incoming bearer tokens [olm/config/sandbox-router/rbac-tokenreview.yaml:1-30].

### Sandbox-Router RBAC
The `sandbox-router` requires specific RBAC permissions defined via `sandbox-router/deploy/serviceaccount.yaml` [sandbox-router/deploy/serviceaccount.yaml:1-9] and `sandbox-router/deploy/rbac.yaml` [sandbox-router/deploy/rbac.yaml:36-66]. This grants `get`, `list`, and `watch` permissions on `pods` cluster-wide to allow the router to maintain a cache of sandbox-owned Pod IPs [sandbox-router/deploy/rbac.yaml:48-50]. The informer uses a server-side label selector `agents.x-k8s.io/sandbox-name-hash` to narrow the actual watch to only sandbox-owned Pods [sandbox-router/deploy/rbac.yaml:21-25].

### TokenReview Cluster Role Requirements

To perform token validation via the Kubernetes `TokenReview` API (`authentication.k8s.io`), the router's service account requires delegation permissions [olm/config/sandbox-router/rbac-tokenreview.yaml:1-30]. This is configured in `sandbox-router/deploy/rbac-tokenreview.yaml` [sandbox-router/deploy/rbac-tokenreview.yaml:1-30] and `olm/config/sandbox-router/rbac-tokenreview.yaml` [olm/config/sandbox-router/rbac-tokenreview.yaml:1-30]:
- **ClusterRole Binding**: Bound to `system:auth-delegator` [olm/config/sandbox-router/rbac-tokenreview.yaml:22-26] to allow delegation of authentication decisions to the apiserver.
- **API Access**: This `ClusterRole` grants `create` verbs on `tokenreviews` (`authentication.k8s.io`) and `subjectaccessreviews` (`authorization.k8s.io`) [olm/config/sandbox-router/rbac-tokenreview.yaml:1-5]. This file should only be applied when running the router with `--authz-mode=tokenreview` [olm/config/sandbox-router/rbac-tokenreview.yaml:7-11].

### Sandbox-Router Authorization Flow
```mermaid
sequenceDiagram
    participant Client as "APIClient"
    participant Router as "sandbox-router"
    participant APIServer as "K8sAPIServer"
    Client->>Router: "HTTPRequest with Bearer Token"
    Router->>APIServer: "TokenReview authentication.k8s.io"
    APIServer-->>Router: "TokenValid / User info"
    Router->>APIServer: "SubjectAccessReview authorization.k8s.io"
    APIServer-->>Router: "Authorized true/false"
    Router->>SandboxPod: "Proxy Request"
```
Sources: [sandbox-router/deploy/rbac.yaml:1-74](), [olm/config/sandbox-router/rbac-tokenreview.yaml:1-29]()

---

## 5. OLM Role Integration and Manifest Synchronization

Operator Lifecycle Manager (OLM) packages agent-sandbox for OperatorHub and OpenShift. The `olm/config/rbac/role.yaml` [olm/config/rbac/role.yaml:1-61] file defines the `ClusterRole` for the OLM deployment, which is identical to the core controller's RBAC. Rather than maintaining duplicate manifests, OLM configuration paths under `olm/config/` are synchronized directly from `k8s/` using synchronization tooling.

### Synchronization Workflow

```mermaid
graph TD
    subgraph "UpstreamManifests"
      K8S["k8s/controller.yaml"]
      EXT["k8s/extensions.controller.yaml"]
      RB["k8s/rbac.generated.yaml"]
    end
    subgraph "SyncUtility"
      SYN["olm/hack/sync-k8s-manifests/main.go"]
    end
    subgraph "OLMPackagingSpace"
      SUP["olm/config/rbac/support.yaml"]
      MGR["olm/config/manager/manager.yaml"]
      ROL["olm/config/rbac/role.yaml"]
    end
    K8S -->|sync-k8s-manifests| SYN
    EXT -->|sync-k8s-manifests| SYN
    RB -->|copy| ROL
    SYN --> SUP
    SYN --> MGR
```
Sources: [olm/config/rbac/role.yaml:1-60]()

---

## 6. Regeneration Pipeline and Kubebuilder Markers

RBAC manifests are never edited manually. They are generated automatically from `+kubebuilder:rbac` annotations present in controller source files using `controller-gen`.

### Regeneration Commands

To update generated RBAC and sync operator manifests, run the target from the repository root:
```bash
make fix-go-generate
```
This target invokes `controller-gen` which writes out `k8s/rbac.generated.yaml` [k8s/rbac.generated.yaml:1-61] and `k8s/extensions-rbac.generated.yaml`.
Sources: [k8s/rbac.generated.yaml:1-60]()

---

# Page: Contributing and Project Governance

# Contributing and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dev-rules/SKILL.md](.agents/skills/dev-rules/SKILL.md)
- [.agents/skills/k8s-api-conventions/SKILL.md](.agents/skills/k8s-api-conventions/SKILL.md)
- [.agents/skills/k8s-api-conventions/references/api-conventions.md](.agents/skills/k8s-api-conventions/references/api-conventions.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-feature-request.yml](.github/ISSUE_TEMPLATE/02-feature-request.yml)
- [.github/ISSUE_TEMPLATE/03-epic.yml](.github/ISSUE_TEMPLATE/03-epic.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [OWNERS](OWNERS)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [SECURITY_CONTACTS](SECURITY_CONTACTS)
- [code-of-conduct.md](code-of-conduct.md)
- [dev/OWNERS](dev/OWNERS)
- [docs/OWNERS](docs/OWNERS)
- [docs/performance-tuning.md](docs/performance-tuning.md)
- [docs/release.md](docs/release.md)
- [examples/OWNERS](examples/OWNERS)
- [extensions/controllers/OWNERS](extensions/controllers/OWNERS)
- [internal/metrics/OWNERS](internal/metrics/OWNERS)
- [roadmap.md](roadmap.md)
- [site/OWNERS](site/OWNERS)
- [site/content/docs/performance-assessment/_index.md](site/content/docs/performance-assessment/_index.md)
- [test/OWNERS](test/OWNERS)

</details>



## Purpose and Scope

This page covers project governance, contribution guidelines, release processes, security policies, and AI agent integration conventions for `agent-sandbox`. It details the operational frameworks defined across `CONTRIBUTING.md`, repository `OWNERS` files, release documentation, security policies, roadmaps, pull request templates, and the `.agents/skills/` system used by human and AI contributors alike.

Sources: [AGENTS.md:1-5]()

---

## Contributor Workflows and Pull Request Policy

Contributions to `agent-sandbox` follow standard Kubernetes SIG Apps development lifecycles. All code submissions must comply with the contributor guidelines, code review policies, and legal requirements.

### Contributor License Agreement (CLA)
All contributors must execute the Kubernetes Contributor License Agreement before pull requests can be reviewed or merged [CONTRIBUTING.md:19-19](). PRs lacking a valid CLA are automatically blocked.

### AI-Assisted Review Pipeline
The repository integrates automated review tools including GitHub Copilot and CodeRabbit to accelerate feedback loops.
* **CLA Safety with AI Suggestions**: When Copilot or CodeRabbit generates a code suggestion, contributors must **not** click "Commit suggestion" in the GitHub UI. Committing through the web interface adds the AI bot as a co-author, which lacks a CLA and causes automated verification checks to fail [CONTRIBUTING.md:21-21](). Suggestions must be applied locally and pushed via standard git workflows.
* **Interaction**: Contributors can request manual reviews from CodeRabbit by commenting `@coderabbitai review` or `@coderabbitai full review` on the pull request [CONTRIBUTING.md:22-22]().
* **AI Agent Skills**: The project provides specialized instructions for AI agents in the [`.agents/skills/`](.agents/skills/) directory, which guide AI assistants to follow project conventions and rules [CONTRIBUTING.md:23-23]().

### Pull Request Lifecycle and Stale Management
* **Templates**: PRs must adhere to [.github/pull_request_template.md](), which requires a clear description, related issue linkage (e.g., `Fixes #...`), and release note declarations [.github/pull_request_template.md:1-24]().
* **Stale Management**: Inactive PRs are marked with the `lifecycle/stale` label after 30 days of inactivity and closed 15 days later if no updates occur [CONTRIBUTING.md:25-25]().
* **Fast-Track Delivery**: Maintainers may take over near-complete or critical community PRs by pushing final adjustments and merging directly to expedite feature delivery [CONTRIBUTING.md:24-24]().

Title: "Pull Request and Code Review Flow"
```mermaid
flowchart TD
    OpenPR["OpenPullRequest"] --> AutomatedChecks["Run CI Lint and CLA Checks"]
    AutomatedChecks -->|"Fails"| FixIssues["Fix Local Issues And Push"]
    AutomatedChecks -->|"Passes"| AIRun["CodeRabbit / Copilot AI Code Review"]
    AIRun -->|"Suggestions Made"| ManualApply["Apply Suggestions Locally using .github/pull_request_template.md rules"]
    ManualApply --> PushChanges["Push Changes"]
    PushChanges --> AutomatedChecks
    AIRun -->|"Approved"| MaintainerReview["Maintainer Review And Approval"]
    MaintainerReview -->|"Takeover / Ready"| Merge["Merge PR"]
```
Sources: [CONTRIBUTING.md:19-25](), [.github/pull_request_template.md:1-38](), [.github/copilot-instructions.md:1-20]()

---

## Project Governance and OWNERS Hierarchy

Governance and code ownership follow the standard Kubernetes `OWNERS` file conventions (`https://go.k8s.io/owners`), granting review and approval privileges to designated SIG members across specific directory subtrees [examples/OWNERS:1-11]().

### Ownership Structure
* **Root `OWNERS`**: Governs global repository policies and top-level configurations [OWNERS:1-4]().
* **Component `OWNERS`**:
  * `OWNERS`: Root repository level policies [OWNERS:1-4]().
  * `extensions/controllers/OWNERS`: Governs `SandboxClaim`, `SandboxTemplate`, and `SandboxWarmPool` controllers [extensions/controllers/OWNERS:1-10]().
  * `examples/OWNERS`: Manages sample manifests and runtimes [examples/OWNERS:1-11]().
  * `site/OWNERS`: Oversees documentation under `site/` [site/OWNERS:1-10]().
  * `sandbox-router/OWNERS`: Governs the Go sandbox-router reverse proxy component [sandbox-router/OWNERS:1-10]().
  * `packages/sandboxd/OWNERS`: Manages the `sandboxd` daemon [packages/sandboxd/OWNERS:1-10]().
  * `dev/OWNERS`: Manages development tooling [dev/OWNERS:1-1]().
  * `docs/OWNERS`: Manages documentation files [docs/OWNERS:1-1]().
  * `test/OWNERS`: Manages test infrastructure [test/OWNERS:1-10]().
  * `internal/metrics/OWNERS`: Manages internal metrics components [internal/metrics/OWNERS:1-1]().

Title: "Code Ownership and OWNERS Tree"
```mermaid
flowchart TD
    RootOWNERS["RootOWNERS OWNERS"] --> ExtensionsControllersOWNERS["ExtensionsControllersOWNERS extensions/controllers/OWNERS"]
    RootOWNERS --> ExamplesOWNERS["ExamplesOWNERS examples/OWNERS"]
    RootOWNERS --> SiteOWNERS["SiteOWNERS site/OWNERS"]
    RootOWNERS --> SandboxRouterOWNERS["SandboxRouterOWNERS sandbox-router/OWNERS"]
    RootOWNERS --> SandboxdOWNERS["SandboxdOWNERS packages/sandboxd/OWNERS"]
    RootOWNERS --> DevOWNERS["DevOWNERS dev/OWNERS"]
    RootOWNERS --> DocsOWNERS["DocsOWNERS docs/OWNERS"]
    RootOWNERS --> TestOWNERS["TestOWNERS test/OWNERS"]
    RootOWNERS --> InternalMetricsOWNERS["InternalMetricsOWNERS internal/metrics/OWNERS"]

    ExtensionsControllersOWNERS --> ExtControllers["ExtControllers extensions/controllers/"]
    ExamplesOWNERS --> ExCode["ExCode examples/"]
    SiteOWNERS --> SiteCode["SiteCode site/"]
    SandboxRouterOWNERS --> RouterCode["RouterCode sandbox-router/"]
    SandboxdOWNERS --> SandboxdCode["SandboxdCode packages/sandboxd/"]
    DevOWNERS --> DevCode["DevCode dev/"]
    DocsOWNERS --> DocsCode["DocsCode docs/"]
    TestOWNERS --> TestCode["TestCode test/"]
    InternalMetricsOWNERS --> InternalMetricsCode["InternalMetricsCode internal/metrics/"]
```
Sources: [examples/OWNERS:1-11](), [site/OWNERS:1-10](), [extensions/controllers/OWNERS:1-10](), [test/OWNERS:1-10](), [OWNERS:1-4](), [dev/OWNERS:1-1](), [docs/OWNERS:1-1](), [internal/metrics/OWNERS:1-1]()

---

## Release Processes and Packaging

Release management is structured around semantic versioning and automated pipelines governed by `RELEASE.md`.

### Release Artifacts and Pipeline
* **Go Modules**: The root Go module `sigs.k8s.io/agent-sandbox` publishes releases synchronized with repository release tags (e.g., `v0.1.0`) [README.md:120-121]().
* **Container Images**: Built across multi-platform targets using release scripts and GitHub Actions workflows [AGENTS.md:53-53]().
* **Helm Charts & Manifests**: Rendered and packaged from `k8s/` and `helm/`, providing unified deployment assets [AGENTS.md:28-29]().
* **Operator Lifecycle Manager (OLM)**: Bundles are synchronized and stored under `olm/` [AGENTS.md:29-29]().

Sources: [RELEASE.md:1-1](), [AGENTS.md:28-29](), [AGENTS.md:53-53](), [README.md:120-121]()

---

## Security, Threat Model, and Vulnerability Reporting

Security policies protect multi-tenant workloads executing inside sandbox containers managed by the controller.

### Security Documents
* **`SECURITY.md`**: Outlines supported versions and vulnerability disclosure channels [SECURITY.md:1-1]().
* **`SECURITY_CONTACTS`**: Lists designated maintainer security escalation contacts [SECURITY_CONTACTS:1-1]().
* **`docs/security/threat_model.md`**: Details the threat landscape for container isolation, runtime classes (gVisor/Kata), network segmentation, and privilege escalation vectors [docs/security/threat_model.md:1-1]().

Sources: [SECURITY.md:1-1](), [SECURITY_CONTACTS:1-1](), [docs/security/threat_model.md:1-1]()

---

## Roadmap and Strategic Planning

The project roadmap (`roadmap.md`) establishes strategic priorities across core functionalities, SDKs, scaling performance, and integrations [roadmap.md:1-110]().

### Strategic Themes (2026 Priorities)
1. **Core Functionality & Architecture**: Portable backend runtimes, rolling updates for `SandboxTemplate`/`SandboxWarmPool`, first-class router support, and auto suspend/resume [roadmap.md:7-23]().
2. **SDKs & Client Libraries**: Enhanced Python convenience methods, TypeScript SDK integration, client interface alignment, and Model Context Protocol (MCP) server integration [roadmap.md:26-38]().
3. **Scale & Performance**: Sub-100ms claim latency, scale-to-zero capabilities, and high-density performance tuning [roadmap.md:41-55]().
4. **Networking, Storage & Tenancy**: Dynamic network policy attachment at claim time, storage customization, and strict 1-to-1 sandbox-to-pod mappings [roadmap.md:58-76]().
5. **Observability & Integrations**: Controller custom metrics, Ray/LangChain integration, and reinforcement learning environments (Gymnasium, NeMo-Gym) [roadmap.md:79-106]().

Sources: [roadmap.md:1-110]()

---

## AI Contributor Conventions, AGENTS.md, and Agent Skills

The repository maintains explicit guidance for AI coding agents and automated tools under `AGENTS.md`, `.github/ISSUE_TEMPLATE/`, and `.agents/skills/` [AGENTS.md:1-5]().

### AI Guidelines (`AGENTS.md` & Issue Templates)
* **AI-Assisted Development**: The project supports AI coding assistants and provides instructions and guidelines in the [`.agents/skills/`](.agents/skills/) directory [AGENTS.md:45-46](). These skills cover Kubernetes API Conventions and Development Rules [AGENTS.md:46-46]().
* **Issue Templates**: The repository uses issue templates for bug reports, feature requests, and epics, located under `.github/ISSUE_TEMPLATE/` [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-1](), [.github/ISSUE_TEMPLATE/02-feature-request.yml:1-1](), [.github/ISSUE_TEMPLATE/03-epic.yml:1-1]().
* **Contact Links**: For support requests or questions, contributors can use the Kubernetes Slack channel `#sig-apps` or the mailing list [CONTRIBUTING.md:33-34]().

### Agent Skills (`.agents/skills/`)
Specialized execution rules are embedded under `.agents/skills/` following the Agent Skills specification. Key skills include:
* **`k8s-api-conventions`**: Enforces strict Kubernetes API design rules, such as avoiding full resource names as label values, using pointers for optional fields, and ensuring low Prometheus metric cardinality [k8s-api-conventions/SKILL.md:8-31]().
* **`dev-rules`**: Codifies repository-specific build and test conventions [dev-rules/SKILL.md:1-1]().
* **`triage-issues`**: Guides issue classification and roadmap synchronization.

Sources: [AGENTS.md:1-5](), [AGENTS.md:45-46](), [CONTRIBUTING.md:33-34](), [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-1](), [.github/ISSUE_TEMPLATE/02-feature-request.yml:1-1](), [.github/ISSUE_TEMPLATE/03-epic.yml:1-1](), [k8s-api-conventions/SKILL.md:8-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dev-rules/SKILL.md](.agents/skills/dev-rules/SKILL.md)
- [.agents/skills/k8s-api-conventions/SKILL.md](.agents/skills/k8s-api-conventions/SKILL.md)
- [.agents/skills/k8s-api-conventions/references/api-conventions.md](.agents/skills/k8s-api-conventions/references/api-conventions.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/performance-tuning.md](docs/performance-tuning.md)
- [docs/release.md](docs/release.md)
- [extensions/api/v1beta1/sandboxclaim_types.go](extensions/api/v1beta1/sandboxclaim_types.go)
- [extensions/api/v1beta1/sandboxtemplate_types.go](extensions/api/v1beta1/sandboxtemplate_types.go)
- [extensions/api/v1beta1/zz_generated.deepcopy.go](extensions/api/v1beta1/zz_generated.deepcopy.go)
- [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [roadmap.md](roadmap.md)
- [site/content/docs/performance-assessment/_index.md](site/content/docs/performance-assessment/_index.md)
- [test/e2e/extensions/shutdown_policy_test.go](test/e2e/extensions/shutdown_policy_test.go)
- [test/e2e/parallelism_test.go](test/e2e/parallelism_test.go)
- [test/e2e/warmpool_benchmark_test.go](test/e2e/warmpool_benchmark_test.go)

</details>



## Purpose and Scope

This wiki page provides a comprehensive reference of all codebase-specific terms, abbreviations, Custom Resource Definitions (CRDs), label keys, annotation keys, and domain concepts required by onboarding engineers working on `agent-sandbox`. Every entry includes code pointers to ground the definitions in the actual implementation.

Sources: [README.md:15-18](), [AGENTS.md:9-12]()

---

## Core Concepts & CRDs

### Sandbox (Core)
The fundamental unit of isolation in the system. A `Sandbox` represents a single, stateful workload with a stable identity and persistent storage, implemented as a Kubernetes Pod, Service, and optional PVCs [README.md:26-32]().
*   **Implementation:** The `SandboxReconciler` manages the lifecycle of these underlying resources [AGENTS.md:23-23]().
*   **API Type:** `Sandbox` (Group: `agents.x-k8s.io/v1beta1`) [AGENTS.md:11-11](), [docs/api.md:114-133]().
*   **Key Logic:** Uses a `NameHash` to link children resources via the `agents.x-k8s.io/sandbox-name-hash` label and handles expiry via the `Lifecycle` spec [docs/api.md:40-55]().

### SandboxTemplate (Extension)
A reusable blueprint for creating Sandboxes. It defines the `PodTemplate` and `NetworkPolicy` requirements [README.md:38-38]().
*   **Implementation:** Used by the `SandboxClaim` and `SandboxWarmPool` controllers to stamp out new `Sandbox` resources [AGENTS.md:24-24]().
*   **Network Management:** The template allows defining ingress and egress rules that are applied to the sandbox environment [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:38-131]().

### SandboxClaim (Extension)
A request for a Sandbox. It abstracts the creation process, allowing for "warm starts" (adopting from a pool) or "cold starts" (creating from a template) [README.md:39-39]().
*   **Implementation:** `SandboxClaimReconciler` handles the logic of finding a warm sandbox or creating a new one [AGENTS.md:24-24]().
*   **Adoption:** Employs optimistic concurrency to adopt sandboxes from a warm pool, handling conflicts [extensions/api/v1beta1/sandboxclaim_types.go:110-112]().

### SandboxWarmPool (Extension)
A pool of pre-allocated, "ready" Sandboxes created from a specific `SandboxTemplate`. This reduces the "Time-to-Ready" for new claims [README.md:40-40]().
*   **Implementation:** `SandboxWarmPoolReconciler` maintains the desired number of replicas [AGENTS.md:24-24]().
*   **GC Logic:** Automatically replaces "stuck" sandboxes that fail to become ready within a grace period [site/content/docs/performance-assessment/_index.md:19-19]().

### SandboxBlueprint
A shared configuration structure common to both `Sandbox` and `SandboxTemplate` that defines the `PodTemplate`, `PersistentVolumeClaimTemplates`, and blueprint metadata while excluding runtime-only fields like `operatingMode` and `lifecycle` [docs/api.md:135-142]().

### OperatingMode
An enum defining the desired operational state of a `Sandbox`: `Running` (backing pod should exist and run) or `Suspended` (backing pod is terminated while retaining metadata/storage) [docs/api.md:174-180]().

### ShutdownPolicy
Determines what happens to the `Sandbox` custom resource itself when its `shutdownTime` expiry is reached (`Retain` clears status and flags expiry via conditions, or `Delete` removes the custom resource entirely) [docs/api.md:54-54](). For `SandboxClaim`, additional policies like `DeleteForeground` are available [extensions/api/v1beta1/sandboxclaim_types.go:46-59]().

Sources: [README.md:26-40](), [AGENTS.md:11-24](), [docs/api.md:40-180](), [extensions/api/v1beta1/sandboxclaim_types.go:46-59](), [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:38-131]()

---

## Technical Terms, Mechanisms & Architecture Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **NameHash** | A deterministic hash used to generate unique, stable labels for resource selection. | [AGENTS.md:11-11]() |
| **Write-Behind Window** | A deferred metadata patching window that batches pod metadata updates within a bound. | [site/content/docs/performance-assessment/_index.md:32-32]() |
| **Refill Bucket** | A per-pool token bucket (`MaxRefillRate`) that smooths out warm pool replacement generation rates to prevent API server flooding. | [site/content/docs/performance-assessment/_index.md:26-26]() |
| **WarmPool Expectations** | A tracking structure that records in-flight create/delete actions per pool to prevent cache lag race conditions. | [site/content/docs/performance-assessment/_index.md:19-19]() |
| **Warm Start** | Allocating an existing Sandbox from a `SandboxWarmPool` to a `SandboxClaim`. | [extensions/api/v1beta1/sandboxclaim_types.go:110-112]() |
| **Cold Start** | Creating a brand new `Sandbox` resource from a `SandboxTemplate`. This is forced if `env` or `volumeClaimTemplates` are specified in `SandboxClaimSpec`. | [extensions/api/v1beta1/sandboxclaim_types.go:128-138]() |
| **Reconciler** | The controller-runtime component that implements the reconciliation loop for a CRD. | [AGENTS.md:23-24]() |
| **Batch Size** | Max Sandboxes the `SandboxWarmPoolReconciler` creates/deletes in one loop. | [site/content/docs/performance-assessment/_index.md:21-21]() |
| **KEP Terminology** | Kubernetes Enhancement Proposal design specifications governing architecture standardization (e.g., runtime classes, metadata propagation). | [roadmap.md:12-12]() |

Sources: [AGENTS.md:11-24](), [site/content/docs/performance-assessment/_index.md:19-32](), [extensions/api/v1beta1/sandboxclaim_types.go:110-138](), [roadmap.md:12-12]()

---

## Sandbox Router & Security Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Pod-IP Cache** | A high-performance cache in the Go `sandbox-router` that maps sandbox IDs directly to Pod IPs to bypass DNS resolution overhead. | [README.md:141-143]() |
| **TokenReview Authz** | Authentication mode using the Kubernetes `TokenReview` API to validate incoming bearer tokens. | [README.md:141-143]() |
| **ScopedToken Authz** | Authorization mode restricting scoped tokens to specific sandbox IDs or namespaces. | [README.md:141-143]() |
| **AllowAll** | An authorization mode in the router that bypasses identity checks for development/testing. | [README.md:141-143]() |
| **mTLS** | Mutual TLS support in the router utilizing hot-reloadable certificates (`tlsutil`) for secure proxy-to-sandbox connections. | [README.md:141-143]() |

Sources: [README.md:141-143]()

---

## Runtime Daemon: sandboxd

The `sandboxd` runtime daemon provides a standardized interface for executing processes and managing files within a sandbox container.

### Process Service (gRPC)
Defined in `process.proto`, this service manages the lifecycle of processes within the container [AGENTS.md:25-27]().

| RPC Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `Start` | Streams process execution. | Supports bidirectional streaming for stdin/stdout/stderr [AGENTS.md:25-27](). |
| `Execute` | Synchronous execution. | Returns a single `ExecutionResult` [AGENTS.md:25-27](). |
| `WriteStdin` | Sends data to process. | Used for interactive sessions [AGENTS.md:25-27](). |
| `SendSignal` | Sends OS signals. | Used to terminate or pause processes [AGENTS.md:25-27](). |
| `ResizeTTY` | Updates terminal size. | Critical for PTY/terminal-based runtimes [AGENTS.md:25-27](). |

### Filesystem API (REST)
A RESTful interface for file operations, typically exposed alongside the gRPC service [AGENTS.md:25-27]().
*   **Endpoints:** `GET /v1/files/{path}`, `PUT /v1/files/{path}`, `DELETE /v1/files/{path}`.
*   **Discovery:** Uses `SANDBOXD_GRPC_ADDR` and `SANDBOXD_REST_ADDR` environment variables for endpoint location.

Sources: [AGENTS.md:25-27]()

---

## Packaging & Client Integrations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OLM Bundle / CSV** | Operator Lifecycle Manager metadata package containing ClusterServiceVersion and CRD manifests for operator deployment. | [AGENTS.md:29-29]() |
| **MCP Server** | Model Context Protocol server exposing sandbox operations as LLM tools. | [roadmap.md:36-38]() |
| **DeepAgents** | Integration backend providing LangChain-compatible agent execution environments. | [AGENTS.md:32-34]() |
| **OpenHands** | Workspace provider integration leveraging the Python client SDK. | [AGENTS.md:32-34]() |
| **Gymnasium SandboxEnv** | A Gymnasium-compatible `gym.Env` wrapper around the Python SDK for reinforcement learning. | [AGENTS.md:32-34]() |
| **NeMo-Gym Provider** | Provider registering `agent_sandbox` as a backend via entry-points for RL training workflows. | [AGENTS.md:32-34]() |
| **RewardFn** | Function defining the reward calculation signal in RL integrations. | [AGENTS.md:32-34]() |
| **TerminationFn** | Function determining when an RL training episode should terminate. | [AGENTS.md:32-34]() |

Sources: [AGENTS.md:29-34](), [roadmap.md:36-38]()

---

## Stress Test Harness Phases

The Go stress harness executes standardized benchmark phases to validate performance and stability under load [AGENTS.md:36-39]().

| Phase Name | Description | Code Pointer |
| :--- | :--- | :--- |
| `fill` | Rapidly populates warm pools to capacity to test initial allocation throughput. | [test/e2e/warmpool_benchmark_test.go:100-100]() |
| `probe` | Continuously probes sandbox readiness and health latencies under steady state. | [test/e2e/warmpool_benchmark_test.go:100-100]() |
| `throughput-mif` | Measures maximum insertion frequency (mif) and claim fulfillment velocity. | [test/e2e/warmpool_benchmark_test.go:100-100]() |
| `claims-warm` | Exercises concurrent warm pool adoption and claim processing under burst conditions. | [test/e2e/parallelism_test.go:100-100]() |

Sources: [AGENTS.md:36-39](), [test/e2e/warmpool_benchmark_test.go:100-100](), [test/e2e/parallelism_test.go:100-100]()

---

## Label & Annotation Keys

### Labels
*   `agents.x-k8s.io/sandbox-name-hash`: Used on Pods and Services to link them to a parent `Sandbox`.
*   `agents.x-k8s.io/warm-pool-sandbox`: Identifies a `Sandbox` as belonging to a specific `SandboxWarmPool`.
*   `agents.x-k8s.io/sandbox-template-ref-hash`: Used to ensure a `Sandbox` matches the version of the `SandboxTemplate` it was created from.
*   `agents.x-k8s.io/launch-type`: Tracks if a Sandbox was created via `warm` or `cold` start.

### Annotations
*   `agents.x-k8s.io/sandbox-template-ref`: Tracks the template name used to create the sandbox.
*   `agents.x-k8s.io/controller-first-observed-at`: Used by extension controllers for observability and latency tracking.
*   `agents.x-k8s.io/client-first-requested-at`: Timestamp of the initial client request.
*   `agents.x-k8s.io/claim-first-ready-at`: Timestamp when the claim first reached Ready state.
*   `cluster-autoscaler.kubernetes.io/safe-to-evict`: Applied to warm pool pods to allow autoscaler eviction.
*   `agents.x-k8s.io/webhook-first-observed-at`: Timestamp when the webhook first observed the claim.
*   `agents.x-k8s.io/sandbox-name`: Annotation key applied to `SandboxClaim` to identify the adopted `Sandbox` name [extensions/api/v1beta1/sandboxclaim_types.go:35-35]().

Sources: [extensions/api/v1beta1/sandboxclaim_types.go:35-35]()

---

## System Data Flow & Code Entity Mapping

### Bridge Diagram: SandboxClaim Lifecycle to Code Entities
This diagram bridges natural language concepts to concrete code entities in the extensions controller subsystem.

```mermaid
graph TD
    UserReq["SandboxClaim CRD Request"] --> Reconciler["SandboxClaimReconciler\n(extensions/controllers/sandboxclaim_controller.go)"]
    Reconciler --> CheckPool["WarmPoolRef\n(extensions/api/v1beta1/sandboxclaim_types.go)"]
    CheckPool -->|Warm Sandbox Available| Adopt["AdoptSandbox()\n(extensions/controllers/sandboxclaim_controller.go)"]
    CheckPool -->|Warm Pool Empty / No Warm Pool| Create["CreateSandboxFromTemplate()\n(extensions/controllers/sandboxclaim_controller.go)"]
    Adopt --> SB["Sandbox Object\n(api/v1beta1/sandbox_types.go)"]
    Create --> SB
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:110-112](), [AGENTS.md:24-24]()

### Bridge Diagram: Core Sandbox Controller Mapping
This diagram bridges the core `Sandbox` resource abstraction to its controller functions and labeling primitives.

```mermaid
graph TB
    SandboxCRD["Sandbox CRD\n(api/v1beta1/Sandbox)"] --> SandboxRec["SandboxReconciler\n(controllers/sandbox_controller.go)"]
    SandboxRec --> NameHash["SandboxNameHashLabel\n(agents.x-k8s.io/sandbox-name-hash)"]
    SandboxRec --> PVC["ReconcilePVCs()\n(controllers/sandbox_controller.go)"]
    SandboxRec --> Pod["ReconcilePod()\n(controllers/sandbox_controller.go)"]
    SandboxRec --> Svc["ReconcileService()\n(controllers/sandbox_controller.go)"]
    NameHash --> Pod
    NameHash --> Svc
    Pod --> ComputeCond["ComputeConditions()\n(api/v1beta1/sandbox_types.go)"]
```
Sources: [AGENTS.md:23-23](), [docs/api.md:114-133]()