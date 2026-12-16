<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed)
- [docs/COMPARISON.md](docs/COMPARISON.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md)
- [docs/adr/0011-additive-policy-check-contract.md](docs/adr/0011-additive-policy-check-contract.md)
- [docs/assets/icons/agent-compliance.svg](docs/assets/icons/agent-compliance.svg)
- [docs/assets/icons/agent-hypervisor.svg](docs/assets/icons/agent-hypervisor.svg)
- [docs/assets/icons/agent-lightning.svg](docs/assets/icons/agent-lightning.svg)
- [docs/assets/icons/agent-marketplace.svg](docs/assets/icons/agent-marketplace.svg)
- [docs/assets/icons/agent-mesh.svg](docs/assets/icons/agent-mesh.svg)
- [docs/assets/icons/agent-os.svg](docs/assets/icons/agent-os.svg)
- [docs/assets/icons/agent-runtime.svg](docs/assets/icons/agent-runtime.svg)
- [docs/assets/icons/agent-sre.svg](docs/assets/icons/agent-sre.svg)
- [docs/compliance/nist-ai-rmf-alignment.md](docs/compliance/nist-ai-rmf-alignment.md)
- [docs/compliance/owasp-llm-top10-mapping.md](docs/compliance/owasp-llm-top10-mapping.md)
- [docs/compliance/soc2-mapping.md](docs/compliance/soc2-mapping.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/i18n/README.ja.md](docs/i18n/README.ja.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [docs/i18n/quickstart.ja.md](docs/i18n/quickstart.ja.md)
- [docs/i18n/quickstart.zh-CN.md](docs/i18n/quickstart.zh-CN.md)
- [docs/index.md](docs/index.md)
- [docs/modern-agent-architecture-overview.md](docs/modern-agent-architecture-overview.md)
- [docs/packages/index.md](docs/packages/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/comparison.md](docs/reference/comparison.md)
- [docs/reference/nist-rfi-mapping.md](docs/reference/nist-rfi-mapping.md)
- [docs/security/owasp-compliance.md](docs/security/owasp-compliance.md)
- [docs/stylesheets/mslearn.css](docs/stylesheets/mslearn.css)
- [docs/tutorials/README.md](docs/tutorials/README.md)
- [docs/tutorials/index.md](docs/tutorials/index.md)
- [docs/tutorials/retrofit-governance.md](docs/tutorials/retrofit-governance.md)
- [examples/quickstart/retrofit_governed.py](examples/quickstart/retrofit_governed.py)
- [mkdocs.yml](mkdocs.yml)

</details>



The **Agent Governance Toolkit (AGT)** is a comprehensive runtime infrastructure designed to govern AI agent actions, ensuring security, reliability, and compliance across diverse agentic ecosystems. Unlike model-level safety tools that attempt to filter text via prompts, this toolkit operates at the application layer to intercept and govern **agent actions**—such as tool calls, resource access, and inter-agent communication—using deterministic policies and zero-trust identity [README.md:43-56](), [docs/index.md:59-68]().

The toolkit provides comprehensive coverage for the **OWASP Agentic Top 10** risks and is validated by Microsoft-signed, production-quality releases [README.md:32-35](), [CHANGELOG.md:8-10](). It is compatible with major frameworks including LangChain, AutoGen, CrewAI, OpenAI Agents, and Google ADK [README.md:39-40](), [docs/quickstart.md:110-112]().

## System Architecture

AGT is designed as an operating-system-inspired governance layer for AI agents, providing core functionalities like a kernel, capability model, process isolation, and audit logging. This architecture is implemented across multiple languages including **Python**, **TypeScript**, **.NET**, **Rust**, and **Go**, with the **Agent Control Specification (ACS)** serving as the AGT 5.0 policy layer [CHANGELOG.md:14-18](), [docs/quickstart.md:21-25]().

### Architecture Layers Diagram
The following diagram illustrates how the toolkit's components (Code Entity Space) mediate between the AI Agent and the external environment (Natural Language Space).

```mermaid
graph TD
    subgraph "FrameworkSpace [Natural Language Space]"
        A["AI_Agent (LangChain/AutoGen/CrewAI)"]
    end

    subgraph "GovernanceLayer [Code Entity Space]"
        B["StatelessKernel [agent_os.kernel]"]
        C["PolicyEvaluator [agent_os.policies]"]
        D["AgentIdentity (Ed25519) [agentmesh.identity]"]
        E["Nexus_Trust_Exchange [agent_os.nexus]"]
        ACS["ACS_Engine [agt_core_engine]"]
    end

    subgraph "ExecutionSpace [Code Entity Space]"
        F["ExecutionRings (0-3) [agent_hypervisor.rings]"]
        G["SagaOrchestrator [agent_runtime.saga]"]
        H["Flight_Recorder (Audit Log) [agent_os.audit]"]
    end

    A -->|"execute()"| B
    B -->|"evaluate()"| C
    C -->|"evaluate_manifest()"| ACS
    C -->|"verify_identity()"| D
    B -->|"Nexus Control Plane"| E
    E -->|"run_in_ring()"| F
    F -->|"compensate()"| G
    B -->|"write()"| H
```
Sources: [docs/index.md:117-129](), [CHANGELOG.md:17-18](), [docs/tutorials/README.md:28-48]()

## Key Packages

Following the **v5.0.0 alignment**, the toolkit is distributed through a streamlined set of core packages and language-specific SDKs [CHANGELOG.md:14-18]().

| Package Family | Purpose |
|:---|:---|
| `agent-governance-toolkit-core` | Core logic: `PolicyEvaluator`, `PolicyRule` engine, and base identity primitives [docs/quickstart.md:11-19](). |
| `agent-os` | Kernel layer: Interception, `StatelessKernel`, and `Nexus` control plane [docs/index.md:140-144](). |
| `agent-mesh` | Zero-trust networking: `AgentIdentity` (Ed25519), trust scoring, and `IATP` handshakes [docs/index.md:145-149](). |
| `agent-runtime` | Execution sandboxing: `Execution Rings` (0-3) and session lifecycle management [docs/index.md:150-154](). |
| `agent-sre` | Reliability: `SloEngine`, circuit breakers, and chaos testing [docs/index.md:155-159](). |
| `agent-compliance` | Unified CLI: `agt verify` for OWASP checks, policy linting, and attestation [docs/index.md:160-164](). |
| `Microsoft.AgentGovernance` | .NET 8.0 SDK providing `GovernanceKernel` and `SagaOrchestrator` [docs/tutorials/README.md:74](). |
| `agent-control-specification` | Stateless policy decision runtime (ACS) and multi-language SDK bindings [CHANGELOG.md:17-18](). |

Sources: [CHANGELOG.md:14-42](), [docs/index.md:137-164](), [docs/tutorials/README.md:70-79]()

## Core Interaction Flow

When an agent attempts an action, the `govern()` wrapper or the `PolicyEvaluator` evaluates the request against defined `PolicyRule` objects before any code is executed. This process is deterministic and ensures that unauthorized actions are **structurally impossible** [README.md:53-56](), [docs/quickstart.md:27-37]().

### Policy Enforcement Diagram
This diagram maps the code entities involved in a typical governed tool execution flow across package boundaries.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Kernel as "StatelessKernel [agent_os.kernel]"
    participant Policy as "PolicyEvaluator [agent_os.policies]"
    participant Mesh as "TrustBridge [agentmesh.trust]"
    participant Hyper as "Hypervisor [agent_hypervisor.runtime]"
    participant Audit as "AuditEmitter [agent_os.audit]"

    Agent->>Kernel: execute(action, params)
    Kernel->>Policy: evaluate(context)
    Note over Policy: Checks PolicyRule (field, operator, value)
    Policy-->>Kernel: PolicyAction (ALLOW/DENY)
    Kernel->>Mesh: verify_identity(AgentIdentity)
    Note over Mesh: Checks Ed25519 Signature & Trust Score
    Mesh-->>Kernel: TrustScore (0-1000)
    Kernel->>Hyper: execute_in_ring(ring_level=3)
    Hyper-->>Kernel: Tool Result
    Kernel->>Audit: emit(SignedAuditEntry)
    Kernel-->>Agent: Result (with Hash Chain)
```
Sources: [docs/quickstart.md:27-86](), [docs/index.md:117-129](), [CHANGELOG.md:24-25]()

## Wiki Navigation

To dive deeper into specific areas of the toolkit, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation guides for Python, npm, NuGet, Rust, and Go. Includes the 2-line `govern()` quickstart and framework adapter setup [docs/quickstart.md:5-25](), [docs/quickstart.md:95-119]().
*   **[Architecture Decision Records (ADRs)](#1.2)**: Documents technical rationale, including the use of Ed25519 for identity, the 4-ring privilege model, and the 200ms IATP handshake SLA [CHANGELOG.md:35-36]().
*   **[Threat Model and Security Boundaries](#1.3)**: A detailed look at the STRIDE-based threat model and how AGT mitigates risks like prompt injection and tool misuse [README.md:51-54](), [docs/tutorials/README.md:39]().

For specific framework integration examples, the repository includes samples for **LangChain**, **AutoGen**, **CrewAI**, **LlamaIndex**, and **OpenAI Agents** [docs/quickstart.md:110-112]().

Sources: [README.md:39-40](), [docs/tutorials/README.md:17-105]()

---

