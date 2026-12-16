<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 1 Overview · fetched 2026-11-16 -->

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

