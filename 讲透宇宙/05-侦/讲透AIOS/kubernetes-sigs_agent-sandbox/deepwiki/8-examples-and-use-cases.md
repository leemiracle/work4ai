<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 8 Examples and Use Cases · fetched 2026-11-16 -->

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

