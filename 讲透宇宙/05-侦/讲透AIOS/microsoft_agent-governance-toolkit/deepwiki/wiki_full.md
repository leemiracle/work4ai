# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/pr-size.yml](.github/workflows/pr-size.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed)
- [docs/COMPARISON.md](docs/COMPARISON.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md)
- [docs/compliance/nist-ai-rmf-alignment.md](docs/compliance/nist-ai-rmf-alignment.md)
- [docs/compliance/owasp-llm-top10-mapping.md](docs/compliance/owasp-llm-top10-mapping.md)
- [docs/compliance/soc2-mapping.md](docs/compliance/soc2-mapping.md)
- [docs/i18n/README.ja.md](docs/i18n/README.ja.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [docs/i18n/quickstart.ja.md](docs/i18n/quickstart.ja.md)
- [docs/i18n/quickstart.zh-CN.md](docs/i18n/quickstart.zh-CN.md)
- [docs/modern-agent-architecture-overview.md](docs/modern-agent-architecture-overview.md)
- [docs/packages/index.md](docs/packages/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/comparison.md](docs/reference/comparison.md)
- [examples/pipeline-governance/README.md](examples/pipeline-governance/README.md)
- [examples/pipeline-governance/demo.py](examples/pipeline-governance/demo.py)
- [examples/pipeline-governance/policies/pipeline-governance.cedar](examples/pipeline-governance/policies/pipeline-governance.cedar)
- [examples/pipeline-governance/requirements.txt](examples/pipeline-governance/requirements.txt)
- [examples/pipeline-governance/test_demo.py](examples/pipeline-governance/test_demo.py)
- [examples/policies/README.md](examples/policies/README.md)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [scripts/build-docs.sh](scripts/build-docs.sh)
- [scripts/getting_started.ipynb](scripts/getting_started.ipynb)

</details>



The Agent Governance Toolkit (AGT) provides a runtime governance layer that sits between AI agent frameworks and the actions they take. It enables deterministic policy enforcement, zero-trust identity, and reliability engineering for agentic systems across Python, TypeScript, .NET, Rust, and Go environments [README.md:29-32](). AGT governs what agents **do** (tool calls, resource access), not just what they say, reducing policy violation rates from ~26% (prompt-based) to 0.00% (kernel-enforced) [docs/modern-agent-architecture-overview.md:21-22]().

## Installation

The toolkit is distributed as a set of modular packages. You can install the full suite or specific components depending on your requirements.

### Python (PyPI)
The primary entry point for Python users is the `agent-governance-toolkit` package. Use the `[full]` extra for quick-start capabilities [README.md:62-67](), [docs/quickstart.md:8-9]().
```bash
pip install agent-governance-toolkit[full]
```

### Claude Code and CLI Tools
For Claude Code, AGT can be added as a plugin to enforce policies directly within the terminal environment [README.md:77-82]().
```text
/plugin marketplace add microsoft/agent-governance-toolkit
/plugin install agt-governance@agent-governance-toolkit
```

Newer CLI governance packages include:
*   **Antigravity CLI**: `@microsoft/agent-governance-antigravity-cli` [CHANGELOG.md:36]().
*   **OpenCode CLI**: `@microsoft/agent-governance-opencode` [CHANGELOG.md:36]().
*   **Claude Code**: `@microsoft/agent-governance-claude-code` [CHANGELOG.md:36]().

### Consolidated Python Distributions
As of v4.0.0, the toolkit consolidated 45 legacy packages into 5 primary distributions [CHANGELOG.md:29]():
*   `agent-governance-toolkit-core`: Policy engine, trust, audit, identity, and runtime core.
*   `agent-governance-toolkit-runtime`: Execution sandboxing, privilege rings, and hypervisor.
*   `agent-governance-toolkit-sre`: SLOs, circuit breakers, and observability.
*   `agent-governance-toolkit-cli`: Compliance verification, sandbox, and MCP trust tooling.
*   `agent-governance-toolkit[full]`: Meta-package for the complete stack.

### Multi-Language SDKs
*   **TypeScript/Node.js**: `npm install @microsoft/agent-governance-sdk` [README.md:28](), [docs/quickstart.md:22]()
*   **.NET 8.0+**: `dotnet add package Microsoft.AgentGovernance` [README.md:29](), [docs/quickstart.md:23]()
*   **Rust**: `cargo add agent-governance` [docs/quickstart.md:24]()
*   **Go**: `go get github.com/microsoft/agent-governance-toolkit/agent-governance-golang` [docs/quickstart.md:25]()

**Sources:** [README.md:62-82](), [docs/quickstart.md:8-25](), [CHANGELOG.md:29-36](), [docs/packages/index.md:12-25]()

## Architecture Overview

The governance layer functions as an interceptor. Every tool call or action initiated by an agent is evaluated against a `PolicyEvaluator` (Python) or `PolicyEngine` (TS/Go) before execution. AGT intercepts tool calls in deterministic application code *before* the model's intent reaches the wire [README.md:53-55]().

### Governance Interception Flow
"Natural Language Space" (Concepts) to "Code Entity Space" (Implementation)
```mermaid
graph LR
    subgraph "Agent_Loop"
        A["🤖 Agent Action Request"]
    end
    
    subgraph "AGT_Governance_Kernel"
        direction TB
        G["govern() wrapper<br>(agentmesh.governance)"] --> PE["PolicyEvaluator.evaluate()<br>(agent_os.policies)"]
        PE --> ID["AgentIdentity<br>(agentmesh.identity)"]
        ID --> AL["AuditLogger.log_decision()<br>(agent_os.audit_logger)"]
    end
    
    A -->|Interception| G
    AL -->|Allowed| T["External Tool / Resource"]
    PE -->|Denied| D["GovernanceDenied Exception"]
```
**Sources:** [README.md:53-56](), [docs/quickstart.md:29-37](), [docs/modern-agent-architecture-overview.md:34-42](), [docs/FAQ.md:59-62]()

## Quickstart: Your First Governed Agent

### 2-Line Integration (`govern()`)
Wrap any tool function with `govern()`. Policy enforcement, audit logging, and denial handling are automatic [docs/quickstart.md:27-33]().

```python
from agentmesh.governance import govern

# safe_tool evaluates policy.yaml on every call
safe_tool = govern(my_tool, policy="policy.yaml") 
```
**Sources:** [README.md:84-92](), [docs/quickstart.md:27-33]()

### Defining a YAML Policy
Policies define rules for blocking dangerous tools, detecting PII (like SSNs), or requiring human approval [docs/quickstart.md:39-65]().

```yaml
# policy.yaml
apiVersion: governance.toolkit/v1
name: agent-safety
default_action: allow
rules:
  - name: block-dangerous-tools
    condition: "action.type in ['delete_file', 'shell_exec', 'drop_table']"
    action: deny
    priority: 100
  - name: block-pii
    # Pattern updated in v4 to match space/dot/dash separators
    condition: "input_text matches '\\b\\d{3}[\\s.-]?\\d{2}[\\s.-]?\\d{4}\\b'"
    action: deny
    priority: 90
```
**Sources:** [docs/quickstart.md:39-65](), [CHANGELOG.md:49]()

### Programmatic Policy Engine
For fine-grained control, use the `PolicyEvaluator` API [docs/quickstart.md:139-175]().

```python
from agent_os.policies import PolicyEvaluator
from agent_os.policies.schema import PolicyDocument, PolicyRule, PolicyAction, PolicyCondition, PolicyOperator

policy = PolicyDocument(
    name="agent-safety",
    defaults=PolicyDefaults(action=PolicyAction.ALLOW),
    rules=[
        PolicyRule(
            name="block-delete",
            condition=PolicyCondition(field="tool_name", operator=PolicyOperator.IN, value=["delete_file"]),
            action=PolicyAction.DENY
        ),
    ],
)

evaluator = PolicyEvaluator(policies=[policy])
decision = evaluator.evaluate({"tool_name": "delete_file"}) # decision.allowed == False
```
**Sources:** [README.md:120-135](), [docs/quickstart.md:139-175]()

## Framework Integrations

The toolkit provides adapters for deep integration with popular frameworks, or you can use the generic `govern()` wrapper on any tool function [docs/quickstart.md:95-112]().

### Supported Frameworks
| Integration | Framework | Package / Adapter |
| :--- | :--- | :--- |
| **LangChain** | LangChain | `LangChainKernel` / `pip install agentmesh-langchain` |
| **OpenAI Agents** | OpenAI Agents SDK | `pip install openai-agents-agentmesh` |
| **CrewAI** | CrewAI | `pip install crewai-agentmesh` |
| **Google ADK** | Google ADK | `pip install adk-agentmesh` |
| **AutoGen** | AutoGen | `AutoGenKernel` |
| **LangGraph** | LangGraph v1.0 | `LangGraph v1.0 governance adapter` |

**Sources:** [docs/quickstart.md:95-119](), [CHANGELOG.md:42](), [CHANGELOG.md:31]()

## Agent Control Specification (ACS)
The toolkit incorporates the **Agent Control Specification (ACS)** as the AGT 5.0 policy layer [CHANGELOG.md:14-17](). ACS provides a stateless, deterministic policy decision runtime (`agt_core_engine`) with multi-language SDK bindings.

*   **Intervention Points**: Policies can be enforced at `agent_startup`, `pre_model_call`, `pre_tool_call`, and `agent_shutdown` [CHANGELOG.md:17]().
*   **Verdicts**: Evaluation results include `allow`, `deny`, `warn`, `escalate`, or `transform` [CHANGELOG.md:17]().

**Sources:** [CHANGELOG.md:14-17](), [README.md:73-75]()

## Verification and Compliance

### OWASP ASI 2026 Check
Verify your deployment covers the 10 risks in the OWASP Agentic Security Threats (ASI) reference architecture [README.md:32](), [docs/quickstart.md:121-137]().
```bash
agt verify
```
**Sources:** [README.md:32](), [docs/quickstart.md:121-137]()

### Installation Health
Use the `agt doctor` command to validate your environment setup, including package wiring and dependency health [CHANGELOG.md:46]().
```bash
agt doctor
```
**Sources:** [CHANGELOG.md:46](), [docs/LIMITATIONS.md:120-122]()

## Code Entity Mapping

The following diagram bridges high-level governance concepts to specific code implementation entities.

### Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Agent_Identity"["Agent Identity"]
        "Policy_Definition"["Policy Definition"]
        "Execution_Privilege"["Execution Privilege"]
        "Trust_Scoring"["Trust Scoring"]
    end

    subgraph "Code_Entity_Space"
        direction LR
        AgentIdentity["AgentIdentity<br>(agentmesh.core.identity)"]
        PolicyDocument["PolicyDocument<br>(agent_os.policies.schema)"]
        RingEnforcer["RingEnforcer<br>(agent_runtime.enforcement)"]
        TrustBridge["TrustBridge<br>(agentmesh.trust)"]
    end

    "Agent_Identity" --- AgentIdentity
    "Policy_Definition" --- PolicyDocument
    "Execution_Privilege" --- RingEnforcer
    "Trust_Scoring" --- TrustBridge
```
**Sources:** [README.md:75](), [docs/quickstart.md:19-22](), [docs/quickstart.md:139-175](), [docs/modern-agent-architecture-overview.md:134-153](), [CHANGELOG.md:21]()

### Execution Logic Mapping
```mermaid
graph TD
    subgraph "Agent_Execution_Lifecycle"
        "ToolCall"["Agent Tool Call Request"]
        "Eval"["Policy Evaluation"]
        "Audit"["Audit Recording"]
        "SRE"["Reliability Monitoring"]
    end

    subgraph "Code_Implementation_Entities"
        govern_wrap["govern() wrapper"]
        evaluate_call["PolicyEvaluator.evaluate()"]
        flight_recorder["GovernanceAuditLogger<br>(agent_os.audit_logger)"]
        slo_engine["SloEngine<br>(agent_sre.slo)"]
    end

    "ToolCall" --- govern_wrap
    "Eval" --- evaluate_call
    "Audit" --- flight_recorder
    "SRE" --- slo_engine
```
**Sources:** [README.md:77-80](), [docs/quickstart.md:25-37](), [docs/quickstart.md:171-175](), [docs/modern-agent-architecture-overview.md:47-53](), [CHANGELOG.md:46]()

---

# Page: Architecture Decision Records (ADRs)

# Architecture Decision Records (ADRs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/trust_cli.py](agent-governance-python/agent-mesh/src/agentmesh/cli/trust_cli.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py](agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/trust/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/endorsement.py](agent-governance-python/agent-mesh/src/agentmesh/trust/endorsement.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/levels.py](agent-governance-python/agent-mesh/src/agentmesh/trust/levels.py)
- [agent-governance-python/agent-mesh/tests/test_external_jwks.py](agent-governance-python/agent-mesh/tests/test_external_jwks.py)
- [agent-governance-python/agent-mesh/tests/test_rats_alignment.py](agent-governance-python/agent-mesh/tests/test_rats_alignment.py)
- [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py](agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_policy_engine_url_validation.py](agent-governance-python/agent-os/modules/control-plane/tests/test_policy_engine_url_validation.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py](agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/escalation.py](agent-governance-python/agent-os/src/agent_os/integrations/escalation.py)
- [agent-governance-python/agent-os/tests/test_escalation.py](agent-governance-python/agent-os/tests/test_escalation.py)
- [agent-governance-python/agent-os/tests/test_http_client_url_validation.py](agent-governance-python/agent-os/tests/test_http_client_url_validation.py)
- [agent-governance-python/agent-os/tests/test_security_hardening.py](agent-governance-python/agent-os/tests/test_security_hardening.py)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PUBLISHING.md](docs/PUBLISHING.md)
- [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md](docs/adr/0007-external-jwks-federation-for-cross-org-identity.md)
- [docs/adr/0008-cross-org-policy-federation.md](docs/adr/0008-cross-org-policy-federation.md)
- [docs/adr/0009-rfc-9334-rats-architecture-alignment.md](docs/adr/0009-rfc-9334-rats-architecture-alignment.md)
- [docs/adr/0012-cost-governance-observability-policies.md](docs/adr/0012-cost-governance-observability-policies.md)
- [docs/adr/0027-adopt-dual-stack-migration-for-mcp-2026-07-28.md](docs/adr/0027-adopt-dual-stack-migration-for-mcp-2026-07-28.md)
- [docs/adr/0028-agt-studio-unified-ui.md](docs/adr/0028-agt-studio-unified-ui.md)
- [docs/adr/0029-policy-distribution-and-registries.md](docs/adr/0029-policy-distribution-and-registries.md)
- [docs/adr/0030-action-bound-approval-protocol.md](docs/adr/0030-action-bound-approval-protocol.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/adr/index.md](docs/adr/index.md)
- [docs/compliance/nsa-mcp-alignment.md](docs/compliance/nsa-mcp-alignment.md)
- [docs/operations/advisory-to-blocking-graduation.md](docs/operations/advisory-to-blocking-graduation.md)
- [docs/operations/pre-commit-hook-template.md](docs/operations/pre-commit-hook-template.md)
- [docs/tutorials/32-e2e-encrypted-messaging.md](docs/tutorials/32-e2e-encrypted-messaging.md)
- [docs/tutorials/44-a2a-conversation-policy.md](docs/tutorials/44-a2a-conversation-policy.md)
- [scripts/ci/no-stubs.sh](scripts/ci/no-stubs.sh)
- [scripts/docs/.linkcheck-baseline.txt](scripts/docs/.linkcheck-baseline.txt)
- [scripts/docs/__init__.py](scripts/docs/__init__.py)
- [scripts/docs/check_frontmatter.py](scripts/docs/check_frontmatter.py)
- [scripts/docs/check_links.py](scripts/docs/check_links.py)
- [scripts/tests/test_docs_check_frontmatter.py](scripts/tests/test_docs_check_frontmatter.py)
- [scripts/tests/test_docs_check_links.py](scripts/tests/test_docs_check_links.py)
- [tests/ci/test_no_stubs.py](tests/ci/test_no_stubs.py)

</details>



This page documents the foundational architectural decisions that shape the Agent Governance Toolkit (AGT). These decisions ensure the system remains secure, performant, and predictable across its Python, TypeScript, .NET, Rust, and Go implementations.

## 1. ADR 0001: Ed25519 and Quantum-Safe Identity

**Status:** Accepted  
**Context:** The toolkit requires a globally unique, cryptographically verifiable identity for every agent to support zero-trust communication and audit accountability across diverse ecosystems. Single-org deployments rely on an `IdentityRegistry` to maintain known agents [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:8-10]().

**Decision:**  
The toolkit uses **Ed25519** (Edwards-curve Digital Signature Algorithm) for generating agent keypairs and signing identity assertions [docs/adr/index.md:18-18](). This forms the basis of the `did:mesh:` Decentralized Identifier (DID) format [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:8-8]().

**Rationale:**
- **Performance:** Ed25519 offers faster signing and verification compared to RSA, critical for keeping handshakes within strict SLAs [docs/adr/README.md:14-16]().
- **Security:** It provides high security with small keys, minimizing overhead in headers.
- **Interoperability:** Aligns with RFC 9334 (RATS) for evidence and attestation [docs/adr/index.md:22-22]().

**Implementation:**  
Identity is managed via the `AgentIdentity` class. In the cross-org case, identities are resolved through an `IdentityProvider` abstraction [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:41-43]().

### Identity Data Flow
**Title: Agent Identity Generation and Verification**
```mermaid
graph TD
    subgraph "Identity_Creation [AgentIdentity.create]"
        A["Seed_Generation"] --> B["Ed25519_Keypair"]
        B --> C["Private_Key"]
        B --> D["Public_Key"]
        D --> E["did:mesh:ID_String"]
    end

    subgraph "Verification_Flow [TrustHandshake.verify_peer]"
        F["HandshakeResponse [agentmesh.trust.handshake]"] --> G["IdentityProviderChain [agentmesh.identity]"]
        G --> H{"Provider_Match?"}
        H -- "LocalRegistry" --> I["Verify_did:mesh_Registry"]
        H -- "ExternalJWKS" --> J["Verify_did:web_JWKS"]
        I --> K["Verify_Ed25519_Signature"]
        J --> K
        K -- "Success" --> L["HandshakeResult.success"]
        K -- "Fail" --> M["HandshakeResult.failure"]
    end
```
**Sources:** [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:41-55](), [docs/adr/index.md:18-22]()

---

## 2. ADR 0002: Four Execution Rings for Runtime Privilege

**Status:** Accepted  
**Context:** Agents require granular access control to host resources. A binary "allow/deny" model cannot represent the nuance between different trust levels.

**Decision:**  
The toolkit implements a **4-tier execution ring model** to isolate agent privileges [docs/adr/index.md:19-19]().

| Ring | Level | Description |
| :--- | :--- | :--- |
| **Ring 0** | Root | Highest privilege; reserved for the governance kernel and policy enforcement. |
| **Ring 1** | Trusted | Agents with high trust scores and verified partner status. |
| **Ring 2** | Standard | Default ring for most agents; limited tool access. |
| **Ring 3** | Sandbox | Untrusted or probationary agents; strict resource isolation. |

**Consequences:**
- **Ring Assignment:** Assigned based on trust scores determined during `TrustHandshake` or based on `trust_tier` from `FederationPolicy` [agent-governance-python/agent-mesh/tests/test_external_jwks.py:67-77]().
- **Enforcement:** The `RingEnforcer` (Rust) or Hypervisor (Python) monitors for privilege escalation and enforces ring-based constraints [docs/ARCHITECTURE.md:40-43]().

**Sources:** [docs/adr/index.md:19-19](), [agent-governance-python/agent-mesh/tests/test_external_jwks.py:67-77](), [docs/ARCHITECTURE.md:40-43]()

---

## 3. ADR 0003: 200ms IATP Handshake SLA

**Status:** Accepted  
**Context:** The Inter-Agent Trust Protocol (IATP) handshake occurs before agents can negotiate tasks. High latency creates a "governance tax."

**Decision:**  
The IATP handshake protocol must complete within a **200ms Service Level Agreement (SLA)** [docs/adr/index.md:20-20]().

**Rationale:**
- **Efficiency:** Real-time multi-agent orchestration requires low-latency trust establishment.
- **Optimization:** To meet this SLA, policy evaluation must be optimized and deterministic [docs/adr/0008-cross-org-policy-federation.md:49-50]().

**Implementation:**  
The `TrustHandshake` class implements a challenge-response flow. To stay within the budget, cross-org identity resolution uses an `ExternalJWKSProvider` with cached keys [agent-governance-python/agent-mesh/tests/test_external_jwks.py:21-27]().

**Sources:** [docs/adr/index.md:20-20](), [docs/adr/0008-cross-org-policy-federation.md:49-50]()

---

## 4. ADR 0004: Deterministic Policy Evaluation

**Status:** Accepted  
**Context:** Governance must be predictable. Probabilistic models (LLMs) are unsuitable for security enforcement due to hallucinations.

**Decision:**  
Policy evaluation must be **deterministic** and occur outside LLM control loops [docs/adr/index.md:21-21]().

**Rationale:**
- **Fail-Closed Semantics:** Evaluation failures result in a rejection [docs/adr/index.md:24-24]().
- **Auditability:** Every decision must be attributable to specific rules defined in YAML or JSON schemas.

**Implementation:**  
The `PolicyEngine` enforces rules using `Condition` and `ConditionalPermission` classes [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:85-172](). In the `HttpClientTool`, validation logic for SSRF prevention is strictly coded to block private IPs and userinfo in URLs [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py:111-156]().

### Deterministic Tool Security Validation
**Title: Deterministic Tool Security Validation**
```mermaid
graph LR
    subgraph "Input_Validation [HttpClientTool._validate_url]"
        A["URL_String"] --> B{"Has_Scheme?"}
        B -- "Yes" --> C{"Has_UserInfo_@?"}
        C -- "No" --> D{"In_Blocked_Domains?"}
        D -- "No" --> E{"Is_Private_IP?"}
        E -- "No" --> F["Allow_Request"]
        B -- "No" --> G["Raise_ValueError"]
        C -- "Yes" --> G
        D -- "Yes" --> G
        E -- "Yes" --> G
    end
```
**Sources:** [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py:111-171](), [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:85-136]()

---

## 5. ADR 0007: External JWKS Federation

**Status:** Proposed  
**Context:** Single-registry identity models fail in cross-organizational scenarios. Org A needs to verify Org B's agents without a pre-shared registry [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:8-10]().

**Decision:**  
Add an external **JWKS (JSON Web Key Set)** federation layer using `did:web` and DNS-anchored discovery [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:37-41]().

**Implementation:**  
The `ExternalJWKSProvider` uses `FederationPolicy` to manage trusted endpoints [agent-governance-python/agent-mesh/tests/test_external_jwks.py:67-77](). It verifies tokens by fetching public keys from the issuer's `.well-known/jwks.json` [agent-governance-python/agent-mesh/tests/test_external_jwks.py:117-118]().

**Sources:** [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:37-64](), [agent-governance-python/agent-mesh/tests/test_external_jwks.py:21-32]()

---

## 6. ADR 0008: Cross-Org Policy Federation

**Status:** Proposed  
**Context:** When agents from different orgs interact, policies from both sides must be satisfied [docs/adr/0008-cross-org-policy-federation.md:11-12]().

**Decision:**  
Use **Policy Intersection** semantics: an invocation is permitted only if both the agent-side policy and tool-side policy independently allow it [docs/adr/0008-cross-org-policy-federation.md:68-71]().

**Implementation:**  
The tool side evaluates `AgentPolicyClaims` (signed by the caller) against its own local constraints [docs/adr/0008-cross-org-policy-federation.md:126-139]().

**Sources:** [docs/adr/0008-cross-org-policy-federation.md:65-84](), [docs/adr/0008-cross-org-policy-federation.md:126-139]()

---

## 7. ADR 0030: Action-Bound Approval Protocol

**Status:** Proposed  
**Context:** Existing approval mechanisms lack a durable security contract, leading to risks of parameter tampering between approval and execution [docs/adr/index.md:52-52]().

**Decision:**  
Define a versioned, **action-bound, fail-closed approval protocol**. Terminal resolutions are bound to an `action_digest` (SHA-256 of the JCS-serialized request).

**Implementation:**  
The `EscalationHandler` manages the lifecycle of approval requests, ensuring they are resolved via an `ApprovalBackend` such as `InMemoryApprovalQueue` [agent-governance-python/agent-os/src/agent_os/integrations/escalation.py:120-143](). Requests include a `context_snapshot` to ensure the state evaluated by the human matches the execution state [agent-governance-python/agent-os/src/agent_os/integrations/escalation.py:92-118]().

### Escalation and Approval Lifecycle
**Title: Human-in-the-Loop Approval Flow**
```mermaid
sequenceDiagram
    participant K as Agent_Kernel
    participant P as Policy_Engine
    participant H as EscalationHandler
    participant B as ApprovalBackend
    participant U as Human_User

    K->>P: execute(request)
    P->>P: evaluate_rules()
    P-->>K: Result(ESCALATE)
    K->>H: escalate(agent_id, action, reason)
    H->>B: submit(EscalationRequest)
    B-->>U: notify_pending()
    U->>B: approve(request_id, user_id)
    B->>H: resolve(request_id)
    H-->>K: EscalationDecision.ALLOW
    K->>K: resume_execution()
```
**Sources:** [agent-governance-python/agent-os/src/agent_os/integrations/escalation.py:120-184](), [agent-governance-python/agent-os/tests/test_escalation.py:157-177]()

---

# Page: Threat Model and Security Boundaries

# Threat Model and Security Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed)
- [docs/COMPARISON.md](docs/COMPARISON.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md)
- [docs/adr/0011-additive-policy-check-contract.md](docs/adr/0011-additive-policy-check-contract.md)
- [docs/compliance/nist-ai-rmf-alignment.md](docs/compliance/nist-ai-rmf-alignment.md)
- [docs/compliance/owasp-llm-top10-mapping.md](docs/compliance/owasp-llm-top10-mapping.md)
- [docs/compliance/soc2-mapping.md](docs/compliance/soc2-mapping.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/i18n/README.ja.md](docs/i18n/README.ja.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [docs/i18n/quickstart.ja.md](docs/i18n/quickstart.ja.md)
- [docs/i18n/quickstart.zh-CN.md](docs/i18n/quickstart.zh-CN.md)
- [docs/modern-agent-architecture-overview.md](docs/modern-agent-architecture-overview.md)
- [docs/packages/index.md](docs/packages/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/comparison.md](docs/reference/comparison.md)
- [docs/reference/nist-rfi-mapping.md](docs/reference/nist-rfi-mapping.md)
- [docs/security/owasp-compliance.md](docs/security/owasp-compliance.md)
- [docs/tutorials/README.md](docs/tutorials/README.md)
- [docs/tutorials/index.md](docs/tutorials/index.md)
- [docs/tutorials/retrofit-governance.md](docs/tutorials/retrofit-governance.md)
- [examples/quickstart/retrofit_governed.py](examples/quickstart/retrofit_governed.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides a technical deep dive into the security architecture of the Agent Governance Toolkit (AGT). It describes the STRIDE-based threat model, the four primary trust boundaries that define agentic interactions, and the specific implementation mechanisms used to mitigate the OWASP Agentic Top 10 risks.

## Scope and Purpose

The toolkit provides runtime governance infrastructure that sits between an autonomous AI agent and the resources it accesses [SECURITY.md:18-19](). Unlike traditional middleware, the agents AGT governs can reason, adapt, and attempt to circumvent controls [SECURITY.md:20-21](). The security model focuses on maintaining a "trust anchor" via a deterministic policy engine, cryptographic identity management, and a tamper-proof audit log [SECURITY.md:26-37](). Actions denied by the AGT kernel are structurally blocked because every tool call, message, and delegation is intercepted in deterministic application code *before* the model's intent reaches the wire [README.md:53-55]().

**Sources:** [README.md:53-57](), [SECURITY.md:16-37](), [SECURITY.md:41-50]()

## Trust Boundaries

The toolkit architecture is defined by four distinct trust boundaries where security controls are enforced [SECURITY.md:24-50]().

| Boundary | Description | Primary Threats |
| :--- | :--- | :--- |
| **Human → Agent** | Entry point for prompts and configuration. | Prompt injection, goal hijacking, and malicious instructions [SECURITY.md:43](). |
| **Agent → Agent** | Exchange of requests and trust assertions. | Identity spoofing and over-broad delegation [SECURITY.md:44-49](). |
| **Agent → Tool** | Execution of MCP tools and API calls. | Tool-call injection, unauthorized resource access, and destructive operations [README.md:47](), [SECURITY.md:47](). |
| **Agent → Platform** | Interaction with CI/CD and audit systems. | Audit tampering and supply chain compromise [SECURITY.md:45-48](). |

### Data Flow and Interception Points

The following diagram illustrates how the toolkit components intercept data flow across these boundaries, mapping natural language intent to governed code execution using specific classes in the `agent_os` and `agentmesh` packages.

**Handshake and Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["Human User"] -- "Prompt" --> SK["agent_os.mcp_gateway.MCPGateway"]
    end

    subgraph "CodeEntitySpace"
        SK -- "scan_response()" --> MRS["agent_os.mcp_response_scanner.MCPResponseScanner"]
        SK -- "redact()" --> CRD["agent_os.credential_redactor.CredentialRedactor"]
        
        SK -- "Handshake" --> TB["agentmesh.TrustBridge"]
        TB -- "verify()" --> AI["agentmesh.AgentIdentity"]
        
        SK -- "record_audit()" --> AS["agent_os.mcp_protocols.MCPAuditSink"]
        SK -- "check_rate_limit()" --> RLS["agent_os.mcp_protocols.MCPRateLimitStore"]
        
        SK -- "Evaluate" --> PE["agent_os.policies.PolicyEvaluator"]
    end

    subgraph "ExternalResources"
        SK -- "Governed Tool Call" --> Tools["MCP Tool Servers"]
    end
```
**Sources:** [README.md:116-133](), [SECURITY.md:26-50](), [CHANGELOG.md:21-22](), [CHANGELOG.md:37-41]()

## STRIDE Threat Analysis

The toolkit utilizes the STRIDE model to categorize and mitigate risks across all packages [SECURITY.md:39-50]().

| STRIDE Category | Example Risk | Primary Mitigation Implementation |
| :--- | :--- | :--- |
| **Spoofing** | Malicious agent impersonates a trusted peer. | `AgentIdentity` with Ed25519 key pairs and DID-based identity verification [SECURITY.md:44](). |
| **Tampering** | Policies or audit logs altered at rest. | Append-only audit log with cryptographic chaining and `IntegrityVerifier` for bytecode/hash checks [SECURITY.md:45](). |
| **Repudiation** | Agent denies taking a high-risk action. | Signed audit entries with Ed25519 signatures produced for every governed action [README.md:51-53](). |
| **Information Disclosure** | Agent leaks PII or secrets via tools. | `CredentialRedactor` and shared `PII_PATTERNS` strip secrets from tool parameters [CHANGELOG.md:31](). |
| **Denial of Service** | Runaway agents or cascading failures. | `RingEnforcer` command denylist and token-bucket `AgentRateLimiter` [CHANGELOG.md:21-22](). |
| **Elevation of Privilege** | Agent escapes sandbox to host system. | 4-tier execution privilege rings and `NonoSandboxProvider` (Landlock/Seatbelt) [CHANGELOG.md:20](). |

**Sources:** [SECURITY.md:39-50](), [CHANGELOG.md:14-22](), [CHANGELOG.md:31-33](), [CHANGELOG.md:48-49]()

## OWASP Agentic Top 10 Mitigations

The toolkit provides native coverage for the OWASP Agentic Security Initiative (ASI) Top 10 risks [README.md:32]().

### ASI-01: Agent Goal Hijacking (Prompt Injection)
**Mitigation:** AGT enforces security at the **tool-call boundary** via the `PolicyEvaluator`. Injected instructions attempting unauthorized tool calls are blocked by deterministic application code before execution, making prompt content irrelevant to enforcement [README.md:53-55]().

### ASI-02: Tool Misuse & Exploitation
**Mitigation:** The toolkit intercepts all tool calls, enforcing tool allow/deny lists and parameter sanitization. The `RingEnforcer` validates subprocess commands against a global `DENIED_COMMANDS` list with case-insensitive matching and shell metacharacter stripping (`;`, `&`, `|`) to prevent shell metacharacter injection [CHANGELOG.md:21-22]().

### ASI-03: Insecure Agent Identity
**Mitigation:** `AgentMesh` provides zero-trust identity using Ed25519 DIDs. The `mesh-relay` validates Entra JWTs on the WebSocket `connect` frame to ensure only verified agents can participate in the mesh [CHANGELOG.md:37]().

**Mitigation Mapping Architecture**
```mermaid
graph LR
    subgraph "ThreatVectors"
        PI["Prompt Injection (ASI-01)"]
        TM["Tool Misuse (ASI-02)"]
        SI["Insecure Identity (ASI-03)"]
    end

    subgraph "GatewayProtections(AgentOS)"
        direction TB
        PE["agent_os.policies.PolicyEvaluator"]
        RE["agent_os.runtime.RingEnforcer"]
        CRD["agent_os.integrations.base.PII_PATTERNS"]
    end

    subgraph "IdentityProtections(AgentMesh)"
        direction TB
        AMI["agentmesh.AgentIdentity"]
        MRY["agentmesh.relay.MeshRelay"]
    end

    PI --> PE
    TM --> RE
    TM --> CRD
    SI --> AMI
    SI --> MRY
```
**Sources:** [CHANGELOG.md:21-22](), [CHANGELOG.md:31-33](), [CHANGELOG.md:37-38](), [README.md:53-55](), [CHANGELOG.md:48-50]()

## Operational Security Guidance

To maintain the security boundaries described above, operators should adhere to the following deployment patterns:

1.  **Process Isolation:** Run the AGT policy engine as a separate process or sidecar, not embedded in the agent's own process, to prevent a compromised agent from modifying policy evaluation logic [SECURITY.md:53-55]().
2.  **External Audit Storage:** Enable audit logging to an external, append-only store where agents do not have write access to their own history [SECURITY.md:56-57]().
3.  **Budget Validation:** AGT rejects IEEE 754 special values (NaN, Infinity, negative numbers) in `CostGuard` budget parameters to prevent budget evasion [SECURITY.md:120-126]().
4.  **Sandbox Hardening:** Use the `NonoSandboxProvider` for kernel-enforced sandboxing via Landlock (Linux) or Seatbelt (macOS) with policy-driven egress proxying [CHANGELOG.md:20]().
5.  **Supply Chain:** Pin AGT dependency versions and verify SLSA provenance attestations for all releases [SECURITY.md:60]().

**Sources:** [SECURITY.md:51-61](), [SECURITY.md:114-129](), [CHANGELOG.md:19-22]()

---

# Page: Core Policy Engine

# Core Policy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py](agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/opa.py](agent-governance-python/agent-mesh/src/agentmesh/governance/opa.py)
- [agent-governance-python/agent-os/src/agent_os/policies/backends.py](agent-governance-python/agent-os/src/agent_os/policies/backends.py)
- [agent-governance-python/agent-os/src/agent_os/policies/cli.py](agent-governance-python/agent-os/src/agent_os/policies/cli.py)
- [agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py](agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py)
- [agent-governance-python/agent-os/src/agent_os/policies/dynamic_context.py](agent-governance-python/agent-os/src/agent_os/policies/dynamic_context.py)
- [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py](agent-governance-python/agent-os/src/agent_os/policies/evaluator.py)
- [agent-governance-python/agent-os/src/agent_os/policies/policy_schema.json](agent-governance-python/agent-os/src/agent_os/policies/policy_schema.json)
- [agent-governance-python/agent-os/src/agent_os/policies/schema.py](agent-governance-python/agent-os/src/agent_os/policies/schema.py)
- [agent-governance-python/agent-os/src/agent_os/policies/shared.py](agent-governance-python/agent-os/src/agent_os/policies/shared.py)
- [agent-governance-python/agent-os/tests/test_backend_decision_assurance_fields.py](agent-governance-python/agent-os/tests/test_backend_decision_assurance_fields.py)
- [agent-governance-python/agent-os/tests/test_dynamic_policy_conditions.py](agent-governance-python/agent-os/tests/test_dynamic_policy_conditions.py)
- [agent-governance-python/agent-os/tests/test_policy_backends.py](agent-governance-python/agent-os/tests/test_policy_backends.py)
- [agent-governance-python/agent-os/tests/test_policy_cli.py](agent-governance-python/agent-os/tests/test_policy_cli.py)
- [agent-governance-python/agent-os/tests/test_policy_language.py](agent-governance-python/agent-os/tests/test_policy_language.py)
- [agent-governance-python/agent-os/tests/test_shared_policy.py](agent-governance-python/agent-os/tests/test_shared_policy.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed)
- [docs/COMPARISON.md](docs/COMPARISON.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md)
- [docs/compliance/nist-ai-rmf-alignment.md](docs/compliance/nist-ai-rmf-alignment.md)
- [docs/compliance/owasp-llm-top10-mapping.md](docs/compliance/owasp-llm-top10-mapping.md)
- [docs/compliance/soc2-mapping.md](docs/compliance/soc2-mapping.md)
- [docs/i18n/README.ja.md](docs/i18n/README.ja.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [docs/i18n/quickstart.ja.md](docs/i18n/quickstart.ja.md)
- [docs/i18n/quickstart.zh-CN.md](docs/i18n/quickstart.zh-CN.md)
- [docs/modern-agent-architecture-overview.md](docs/modern-agent-architecture-overview.md)
- [docs/packages/index.md](docs/packages/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/comparison.md](docs/reference/comparison.md)
- [docs/security/audits/2026-06-09-dynamic-policy-conditions.md](docs/security/audits/2026-06-09-dynamic-policy-conditions.md)
- [docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md](docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md)
- [docs/specs/DYNAMIC-POLICY-CONDITIONS-1.0.md](docs/specs/DYNAMIC-POLICY-CONDITIONS-1.0.md)

</details>



The **Core Policy Engine** is the central enforcement subsystem of the Agent Governance Toolkit. It provides a deterministic, high-performance environment for evaluating declarative policies against agent actions, tool calls, and inter-agent communications. The engine is designed to operate with sub-millisecond latency (<0.1ms p99) and supports multiple policy languages including native YAML/JSON, Rego (Open Policy Agent), and Cedar [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:45-51](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:5-24]().

By intercepting tool calls and delegations in application code *before* the model's intent reaches the wire, the engine ensures that denied actions are structurally impossible, addressing the probabilistic nature of prompt-level safety [README.md:53-56](), [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:178-182]().

### Policy Definition and Structure

Policies are defined as versioned `PolicyDocument` objects containing metadata, rules, and defaults. The engine uses a structured schema to encapsulate governance logic, where each rule consists of a condition (evaluated against runtime context) and an associated action such as `allow`, `deny`, `audit`, or `require_approval` [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:27-42](), [agent-governance-python/agent-os/src/agent_os/policies/schema.py:145-169]().

**Key Components:**
*   **`PolicyRule`**: The atomic unit of governance. It defines a name, a condition, an action, and a priority level [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:159-163]().
*   **Dynamic Conditions**: Supports v1 dynamic runtime conditions like budget metrics and timestamps for budget-aware enforcement via the `DynamicConditionEvaluator` [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:21-21](), [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:61-61]().
*   **`PolicyDefaults`**: Fallback settings applied when no specific rule matches. The toolkit allows for a `default_action` (e.g., `allow` or `deny`) to be set at the document level [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:161-163]().
*   **Agent Identity**: Policies can be keyed against `agent_id` or `agent_did` (Ed25519-based DIDs) to ensure that identity is verified alongside action permission [agent-governance-python/agent-os/src/agent_os/policies/backends.py:64-66](), [README.md:141-144]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:27-62](), [agent-governance-python/agent-os/src/agent_os/policies/schema.py:145-172]().

For details on rule syntax and schema, see [Policy Schema and Rule Authoring](#2.1).

### Evaluation Pipeline

The `PolicyEvaluator` orchestrates the evaluation process. It processes context data through a pipeline that integrates native rules with external backends like `OPABackend` and `CedarBackend` [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:45-51](). YAML rules are typically evaluated first, followed by registered external backends in order [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:49-51]().

#### Natural Language to Code Entity Mapping: Evaluation
The following diagram illustrates how high-level governance requirements map to specific classes and methods within the evaluation pipeline.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'Is this tool call safe?'"] --> PE_EVAL["PolicyEvaluator.evaluate()"]
        ["'Run Rego logic'"] --> OPA_EVAL["OPABackend.evaluate()"]
        ["'Check Cedar permissions'"] --> CEDAR_EVAL["CedarBackend.evaluate()"]
    end

    subgraph "CodeEntitySpace"
        PE_EVAL["PolicyEvaluator.evaluate()"] --> PE_FILE["agent_os/policies/evaluator.py"]
        OPA_EVAL["OPABackend.evaluate()"] --> OPA_PY["agent_os/policies/backends.py"]
        CEDAR_EVAL["CedarBackend.evaluate()"] --> CEDAR_PY["agent_os/policies/backends.py"]
    end
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:141-163](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:169-181]().

For a deep dive into backend integration and the evaluation hierarchy, see [Policy Evaluation Pipeline and Backends](#2.2).

### Conflict Resolution and Scoping

The engine employs **fail-closed semantics**. If an external backend evaluation errors or a malformed policy is encountered, the decision defaults to a denial [agent-governance-python/agent-os/src/agent_os/policies/backends.py:182-192](), [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:179-182]().

**Resolution and Scoping:**
*   **Priority Matching**: Rules are evaluated based on defined priority levels; the first matching rule determines the decision [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:159-163]().
*   **Folder-Scoped Discovery**: The `_evaluate_scoped` method allows for hierarchical policy discovery. It loads `governance.yaml` files from the action path up to a defined `root_dir` and merges them [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:172-185]().
*   **Resolution Strategies**: The `PolicyConflictResolver` (documented in child pages) handles overlapping decisions using strategies like `DENY_OVERRIDES` or `PRIORITY_FIRST_MATCH`.

Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:159-192](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:86-94]().

For details on resolution logic, see [Conflict Resolution Strategies](#2.3).

### Operational Safeguards and Audit

The policy engine includes built-in mechanisms to maintain system stability and provide tamper-evident records of every decision.

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Strict Validation** | `_is_strict_true()` | Ensures OPA/Cedar responses are literal booleans to prevent truthy bypasses [agent-governance-python/agent-os/src/agent_os/policies/backends.py:97-108]() |
| **Audit Log Generation** | `PolicyDecision.audit_entry` | Generates structured audit data for downstream logging and compliance [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:27-34]() |
| **Fail-Closed Subprocess** | `_evaluate_cli()` | Used by backends to execute policy checks in isolated processes with strict error handling [agent-governance-python/agent-os/src/agent_os/policies/backends.py:186-186]() |
| **Ring Enforcement** | `RingEnforcer` | Validates commands and execution privileges to prevent rogue agent behavior [CHANGELOG.md:21-21]() |
| **Shadow Mode** | `GovernanceConfig` | Allows log-only enforcement to observe policy impact without blocking execution [docs/modern-agent-architecture-overview.md:47-53]() |

#### Natural Language to Code Entity Mapping: Safeguards
This diagram maps operational safety concepts to the specialized handlers in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'Tamper-evident logging'"] --> AUDIT["PolicyDecision.audit_entry"]
        ["'Privilege rings'"] --> RINGS["RingEnforcer"]
        ["'Strict bool check'"] --> STRICT_BOOL["_is_strict_true()"]
    end

    subgraph "CodeEntitySpace"
        AUDIT["PolicyDecision.audit_entry"] --> EVAL_PY["agent_os/policies/evaluator.py"]
        RINGS["RingEnforcer"] --> CHANGELOG["CHANGELOG.md"]
        STRICT_BOOL["_is_strict_true()"] --> BACKEND_PY["agent_os/policies/backends.py"]
    end
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:27-34](), [CHANGELOG.md:21-21](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:97-108]().

For details on stability patterns, see [Shadow Mode, Circuit Breaker, and Rate Limiting](#2.4). For the high-level integration wrapper, see [The govern() Wrapper and Multi-Stage Pipeline](#2.5).

---

# Page: Policy Schema and Rule Authoring

# Policy Schema and Rule Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py](agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/opa.py](agent-governance-python/agent-mesh/src/agentmesh/governance/opa.py)
- [agent-governance-python/agent-os/src/agent_os/policies/backends.py](agent-governance-python/agent-os/src/agent_os/policies/backends.py)
- [agent-governance-python/agent-os/src/agent_os/policies/cli.py](agent-governance-python/agent-os/src/agent_os/policies/cli.py)
- [agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py](agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py)
- [agent-governance-python/agent-os/src/agent_os/policies/dynamic_context.py](agent-governance-python/agent-os/src/agent_os/policies/dynamic_context.py)
- [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py](agent-governance-python/agent-os/src/agent_os/policies/evaluator.py)
- [agent-governance-python/agent-os/src/agent_os/policies/policy_schema.json](agent-governance-python/agent-os/src/agent_os/policies/policy_schema.json)
- [agent-governance-python/agent-os/src/agent_os/policies/schema.py](agent-governance-python/agent-os/src/agent_os/policies/schema.py)
- [agent-governance-python/agent-os/src/agent_os/policies/shared.py](agent-governance-python/agent-os/src/agent_os/policies/shared.py)
- [agent-governance-python/agent-os/tests/test_asi_starter_packs.py](agent-governance-python/agent-os/tests/test_asi_starter_packs.py)
- [agent-governance-python/agent-os/tests/test_backend_decision_assurance_fields.py](agent-governance-python/agent-os/tests/test_backend_decision_assurance_fields.py)
- [agent-governance-python/agent-os/tests/test_dynamic_policy_conditions.py](agent-governance-python/agent-os/tests/test_dynamic_policy_conditions.py)
- [agent-governance-python/agent-os/tests/test_policy_backends.py](agent-governance-python/agent-os/tests/test_policy_backends.py)
- [agent-governance-python/agent-os/tests/test_policy_cli.py](agent-governance-python/agent-os/tests/test_policy_cli.py)
- [agent-governance-python/agent-os/tests/test_policy_language.py](agent-governance-python/agent-os/tests/test_policy_language.py)
- [agent-governance-python/agent-os/tests/test_shared_policy.py](agent-governance-python/agent-os/tests/test_shared_policy.py)
- [docs/compliance/owasp-asi-policy-mapping.md](docs/compliance/owasp-asi-policy-mapping.md)
- [docs/security/audits/2026-06-09-dynamic-policy-conditions.md](docs/security/audits/2026-06-09-dynamic-policy-conditions.md)
- [docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md](docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md)
- [docs/specs/DYNAMIC-POLICY-CONDITIONS-1.0.md](docs/specs/DYNAMIC-POLICY-CONDITIONS-1.0.md)
- [docs/tutorials/28-build-custom-integration.md](docs/tutorials/28-build-custom-integration.md)
- [docs/tutorials/policy-as-code/01-your-first-policy.md](docs/tutorials/policy-as-code/01-your-first-policy.md)
- [docs/tutorials/policy-as-code/02-capability-scoping.md](docs/tutorials/policy-as-code/02-capability-scoping.md)
- [docs/tutorials/policy-as-code/03-rate-limiting.md](docs/tutorials/policy-as-code/03-rate-limiting.md)
- [docs/tutorials/policy-as-code/04-conditional-policies.md](docs/tutorials/policy-as-code/04-conditional-policies.md)
- [docs/tutorials/policy-as-code/05-approval-workflows.md](docs/tutorials/policy-as-code/05-approval-workflows.md)
- [docs/tutorials/policy-as-code/06-policy-testing.md](docs/tutorials/policy-as-code/06-policy-testing.md)
- [docs/tutorials/policy-as-code/README.md](docs/tutorials/policy-as-code/README.md)
- [docs/tutorials/policy-as-code/examples/01_first_policy.yaml](docs/tutorials/policy-as-code/examples/01_first_policy.yaml)
- [docs/tutorials/policy-as-code/examples/02_admin_policy.yaml](docs/tutorials/policy-as-code/examples/02_admin_policy.yaml)
- [docs/tutorials/policy-as-code/examples/02_reader_policy.yaml](docs/tutorials/policy-as-code/examples/02_reader_policy.yaml)
- [docs/tutorials/policy-as-code/examples/03_rate_limit_policy.yaml](docs/tutorials/policy-as-code/examples/03_rate_limit_policy.yaml)
- [docs/tutorials/policy-as-code/examples/04_env_policy.yaml](docs/tutorials/policy-as-code/examples/04_env_policy.yaml)
- [docs/tutorials/policy-as-code/examples/04_global_policy.yaml](docs/tutorials/policy-as-code/examples/04_global_policy.yaml)
- [docs/tutorials/policy-as-code/examples/04_support_team_policy.yaml](docs/tutorials/policy-as-code/examples/04_support_team_policy.yaml)
- [docs/tutorials/policy-as-code/examples/05_approval_policy.yaml](docs/tutorials/policy-as-code/examples/05_approval_policy.yaml)
- [docs/tutorials/policy-as-code/mcp-governance.md](docs/tutorials/policy-as-code/mcp-governance.md)
- [examples/pipeline-governance/README.md](examples/pipeline-governance/README.md)
- [examples/pipeline-governance/demo.py](examples/pipeline-governance/demo.py)
- [examples/pipeline-governance/policies/pipeline-governance.cedar](examples/pipeline-governance/policies/pipeline-governance.cedar)
- [examples/pipeline-governance/requirements.txt](examples/pipeline-governance/requirements.txt)
- [examples/pipeline-governance/test_demo.py](examples/pipeline-governance/test_demo.py)
- [examples/policies/README.md](examples/policies/README.md)
- [examples/policy-templates/edu-k12.yaml](examples/policy-templates/edu-k12.yaml)
- [examples/policy-templates/financial-services.yaml](examples/policy-templates/financial-services.yaml)
- [examples/policy-templates/general-saas.yaml](examples/policy-templates/general-saas.yaml)
- [examples/policy-templates/healthcare.yaml](examples/policy-templates/healthcare.yaml)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [tests/redteam/__init__.py](tests/redteam/__init__.py)
- [tests/redteam/test_asi.py](tests/redteam/test_asi.py)

</details>



This page provides a technical deep-dive into the declarative governance policy system used by the Agent Governance Toolkit. It covers the structural definition of policies, the logic of individual rules (including v1 dynamic conditions), resource budgeting, and the mechanisms for loading and validating these policies across native YAML, OPA/Rego, and Cedar backends.

## Policy Document Structure

A governance policy is a structured document (YAML or JSON) that defines how an agent's actions should be constrained, audited, or allowed. The toolkit uses a formal schema to ensure that policies are deterministic and verifiable.

### Core Schema Definition
The `PolicyDocument` is the primary container for rules and metadata. It is typically authored in YAML for readability and then parsed into Python objects for evaluation using `pydantic` models defined in `agent_os.policies.schema`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `version` | `str` | Schema version (e.g., "1.0") [agent-governance-python/agent-os/src/agent_os/policies/schema.py:190](). |
| `name` | `str` | Unique identifier for the policy [agent-governance-python/agent-os/src/agent_os/policies/schema.py:191](). |
| `rules` | `List[PolicyRule]` | An ordered list of governance rules to evaluate [agent-governance-python/agent-os/src/agent_os/policies/schema.py:193](). |
| `defaults` | `PolicyDefaults` | Fallback settings and sandbox resource limits [agent-governance-python/agent-os/src/agent_os/policies/schema.py:194](). |
| `inherit` | `bool` | Controls whether parent directory policies are loaded [agent-governance-python/agent-os/src/agent_os/policies/schema.py:195-198](). |
| `scope` | `str` | Glob pattern restricting policy application to specific paths [agent-governance-python/agent-os/src/agent_os/policies/schema.py:199-202](). |

### Policy Components Relationship
The following diagram illustrates how natural language requirements (e.g., "Block SQL Deletions") are mapped to code entities within the policy system.

**Policy Mapping: Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ["'Block deletion of databases'"]
        NL_LIMIT["'Limit to 3 tool calls'"]
        NL_DYN["'Only allow during business hours'"]
    end

    subgraph "Code Entity Space (agent_os.policies.schema)"
        PD["PolicyDocument"]
        PR["PolicyRule"]
        PC["PolicyCondition"]
        DC["DynamicCondition"]
        PDF["PolicyDefaults"]
        
        PD -->|contains| PR
        PR -->|defines| PC
        PR -->|optional| DC
        PD -->|references| PDF
    end

    NL_REQ -.->|implemented by| PR
    NL_LIMIT -.->|implemented by| PDF
    NL_DYN -.->|configured by| DC
    PC -->|evaluates| FIELD["field: 'tool_name'"]
    PC -->|uses| OP["PolicyOperator: 'eq'"]
    PR -->|prescribes| ACT["PolicyAction: 'deny'"]
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/schema.py:20-202](), [docs/tutorials/policy-as-code/README.md:41-42]()

## PolicyRule Structure

A `PolicyRule` is the fundamental unit of enforcement. It consists of a static condition, an optional dynamic condition, and an action.

### Conditions and Operators
Conditions are evaluated against the execution context (e.g., `tool_name`, `token_count`).
*   **Fields**: Strings representing context variables [agent-governance-python/agent-os/src/agent_os/policies/schema.py:106]().
*   **Operators**: Defined in `PolicyOperator`, including `eq`, `ne`, `gt`, `lt`, `gte`, `lte`, `in`, `not_in`, `matches` (regex), and `contains` [agent-governance-python/agent-os/src/agent_os/policies/schema.py:20-33]().

### Dynamic Conditions (v1)
`DynamicCondition` allows rules to trigger based on runtime metrics or temporal state [agent-governance-python/agent-os/src/agent_os/policies/schema.py:53-102]():
*   **Temporal**: `TIME_WINDOW` (requires `start_time`, `end_time`) and `DAY_OF_WEEK` [agent-governance-python/agent-os/src/agent_os/policies/schema.py:88-93]().
*   **Budgetary**: `TOKEN_COUNT_PER_WINDOW` and `COST_PER_WINDOW` (requires `window` and `limit`) [agent-governance-python/agent-os/src/agent_os/policies/schema.py:94-100]().

### Actions and Priority
When conditions match, the rule prescribes a `PolicyAction` [agent-governance-python/agent-os/src/agent_os/policies/schema.py:35-42]():
*   `allow`, `deny`, `audit`, `block`.

Rules include a `priority` (default 0). Higher priority rules are evaluated first [agent-governance-python/agent-os/src/agent_os/policies/schema.py:117]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/schema.py:35-128](), [agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py:1-50]()

## Budget Policies and Sandbox Safety

The toolkit supports resource budgeting and runtime isolation through `PolicyDefaults`.

### Budget and Sandbox Defaults
The `PolicyDefaults` class defines the agent's operating envelope [agent-governance-python/agent-os/src/agent_os/policies/schema.py:129-166]():
*   **Fail-Closed Semantics**: By default, `PolicyDefaults.action` is set to `DENY` [agent-governance-python/agent-os/src/agent_os/policies/schema.py:138-140]().
*   `max_tokens`: Hard limit on LLM tokens (default 4096) [agent-governance-python/agent-os/src/agent_os/policies/schema.py:141]().
*   `max_tool_calls`: Cap on tool invocations (default 10) [agent-governance-python/agent-os/src/agent_os/policies/schema.py:142]().
*   `max_cpu` / `max_memory_mb`: Resource constraints for sandbox providers [agent-governance-python/agent-os/src/agent_os/policies/schema.py:146-153]().
*   `network_default`: Default egress action (default `deny`) [agent-governance-python/agent-os/src/agent_os/policies/schema.py:158-165]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/schema.py:129-166]()

## Policy Starter Templates

The toolkit provides production-ready starter templates in `examples/policy-templates/` mapped to **OWASP ASI Top 10** risks [docs/compliance/owasp-asi-policy-mapping.md:1-10]().

| Template | Focus | Key Controls |
| :--- | :--- | :--- |
| `healthcare.yaml` | HIPAA / PHI | Blocks PHI fields (MRN, DEA), restricts shell execution [examples/policy-templates/healthcare.yaml](). |
| `financial-services.yaml` | PCI DSS | Blocks credit card PII, prevents destructive DB operations [examples/policy-templates/financial-services.yaml](). |
| `general-saas.yaml` | GDPR / SOC 2 | Blocks bulk email exfiltration, restricts SSH and sudo [examples/policy-templates/general-saas.yaml](). |
| `edu-k12.yaml` | FERPA / COPPA | Academic integrity guards, student ID protection [examples/policy-templates/edu-k12.yaml](). |

Sources: [agent-governance-python/agent-os/tests/test_asi_starter_packs.py:51-121](), [docs/compliance/owasp-asi-policy-mapping.md:21-86](), [examples/policy-templates/edu-k12.yaml:23-132]()

## Authoring and Loading Policies

### Loading Mechanisms
The `PolicyEvaluator` manages policy ingestion [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:45]():
*   `load_policies(directory)`: Loads all `.yaml`/`.yml` files from a path [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:63-70]().
*   `load_rego(...)`: Registers an `OPABackend` for Rego policies [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:85-110]().
*   `load_cedar(...)`: Registers a `CedarBackend` for AWS Cedar policies [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:112-139]().

### Policy Evaluation Data Flow
The `PolicyEvaluator` supports both flat and folder-scoped discovery. When `root_dir` is set and context contains a `path`, it performs hierarchical discovery of `governance.yaml` files [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:165-170]().

**Policy Discovery and Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Filesystem"
        YAML_POL["governance.yaml"]
        REGO_POL["agent.rego"]
        CEDAR_POL["mesh.cedar"]
    end
    
    subgraph "PolicyEvaluator (evaluator.py)"
        EV_LOAD["load_policies()"]
        EV_REGO["load_rego()"]
        EV_CEDAR["load_cedar()"]
        EVAL["evaluate(context, dynamic_context)"]
        
        EV_LOAD -->|Native| EVAL
        EV_REGO -->|OPABackend| EVAL
        EV_CEDAR -->|CedarBackend| EVAL
    end
    
    subgraph "Evaluation Pipeline"
        YAML_RULE["YAML Rule Evaluation"]
        BACKEND_CHECK["External Backend Check"]
        DEFAULT_ACT["Default Policy Action"]
        
        EVAL --> YAML_RULE
        YAML_RULE -->|No Match| BACKEND_CHECK
        BACKEND_CHECK -->|No Match| DEFAULT_ACT
    end
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:141-163](), [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:45-139](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:114-192]()

### External Policy Backends
The toolkit supports pluggable backends via the `ExternalPolicyBackend` protocol [agent-governance-python/agent-os/src/agent_os/policies/backends.py:47-70]().
*   **OPABackend**: Supports `remote` (REST API), `local` (`opa eval` CLI), and `builtin` modes [agent-governance-python/agent-os/src/agent_os/policies/backends.py:114-140]().
*   **CedarBackend**: Supports `cedarpy` (Rust bindings), `cli` (`cedar authorize`), and `builtin` modes [agent-mesh/src/agentmesh/governance/cedar.py:9-12]().

### Shared Policy Language
For cross-project portability between Agent-OS and Agent-Mesh, the `SharedPolicySchema` provides a unified model [agent-governance-python/agent-os/src/agent_os/policies/shared.py:80-89](). It supports scopes like `agent`, `tool`, `flow`, and `mesh` [agent-governance-python/agent-os/src/agent_os/policies/shared.py:34]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/shared.py:1-113](), [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:45-139](), [agent-mesh/src/agentmesh/governance/cedar.py:90-147]()

---

# Page: Policy Evaluation Pipeline and Backends

# Policy Evaluation Pipeline and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-governance-toolkit-core/pyproject.toml](agent-governance-python/agent-governance-toolkit-core/pyproject.toml)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py](agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py](agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py](agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/backend.py](agent-governance-python/agent-mesh/src/agentmesh/governance/backend.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py](agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py](agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/opa.py](agent-governance-python/agent-mesh/src/agentmesh/governance/opa.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/trace_sink.py](agent-governance-python/agent-mesh/src/agentmesh/governance/trace_sink.py)
- [agent-governance-python/agent-mesh/tests/conftest.py](agent-governance-python/agent-mesh/tests/conftest.py)
- [agent-governance-python/agent-mesh/tests/governance/test_stdout_audit_sink.py](agent-governance-python/agent-mesh/tests/governance/test_stdout_audit_sink.py)
- [agent-governance-python/agent-mesh/tests/governance/test_trace_sink.py](agent-governance-python/agent-mesh/tests/governance/test_trace_sink.py)
- [agent-governance-python/agent-mesh/tests/test_approval_bridge.py](agent-governance-python/agent-mesh/tests/test_approval_bridge.py)
- [agent-governance-python/agent-mesh/tests/test_backend.py](agent-governance-python/agent-mesh/tests/test_backend.py)
- [agent-governance-python/agent-mesh/tests/test_cedar.py](agent-governance-python/agent-mesh/tests/test_cedar.py)
- [agent-governance-python/agent-mesh/tests/test_govern_approval_coordinator.py](agent-governance-python/agent-mesh/tests/test_govern_approval_coordinator.py)
- [agent-governance-python/agent-mesh/tests/test_governance.py](agent-governance-python/agent-mesh/tests/test_governance.py)
- [agent-governance-python/agent-mesh/tests/test_opa.py](agent-governance-python/agent-mesh/tests/test_opa.py)
- [agent-governance-python/agent-mesh/tests/test_stdout_audit.py](agent-governance-python/agent-mesh/tests/test_stdout_audit.py)
- [agent-governance-python/agent-mesh/tests/test_webhook_transport_wiring.py](agent-governance-python/agent-mesh/tests/test_webhook_transport_wiring.py)
- [agent-governance-python/agent-os/benchmarks/bench_adapters.py](agent-governance-python/agent-os/benchmarks/bench_adapters.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/langgraph_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/langgraph_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/policies/backends.py](agent-governance-python/agent-os/src/agent_os/policies/backends.py)
- [agent-governance-python/agent-os/src/agent_os/policies/cli.py](agent-governance-python/agent-os/src/agent_os/policies/cli.py)
- [agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py](agent-governance-python/agent-os/src/agent_os/policies/dynamic_conditions.py)
- [agent-governance-python/agent-os/src/agent_os/policies/dynamic_context.py](agent-governance-python/agent-os/src/agent_os/policies/dynamic_context.py)
- [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py](agent-governance-python/agent-os/src/agent_os/policies/evaluator.py)
- [agent-governance-python/agent-os/src/agent_os/policies/policy_schema.json](agent-governance-python/agent-os/src/agent_os/policies/policy_schema.json)
- [agent-governance-python/agent-os/src/agent_os/policies/schema.py](agent-governance-python/agent-os/src/agent_os/policies/schema.py)
- [agent-governance-python/agent-os/src/agent_os/policies/shared.py](agent-governance-python/agent-os/src/agent_os/policies/shared.py)
- [agent-governance-python/agent-os/tests/test_backend_decision_assurance_fields.py](agent-governance-python/agent-os/tests/test_backend_decision_assurance_fields.py)
- [agent-governance-python/agent-os/tests/test_dynamic_policy_conditions.py](agent-governance-python/agent-os/tests/test_dynamic_policy_conditions.py)
- [agent-governance-python/agent-os/tests/test_langgraph_adapter.py](agent-governance-python/agent-os/tests/test_langgraph_adapter.py)
- [agent-governance-python/agent-os/tests/test_policy_backends.py](agent-governance-python/agent-os/tests/test_policy_backends.py)
- [agent-governance-python/agent-os/tests/test_policy_cli.py](agent-governance-python/agent-os/tests/test_policy_cli.py)
- [agent-governance-python/agent-os/tests/test_policy_language.py](agent-governance-python/agent-os/tests/test_policy_language.py)
- [agent-governance-python/agent-os/tests/test_shared_policy.py](agent-governance-python/agent-os/tests/test_shared_policy.py)
- [agent-governance-python/agent-os/tests/test_spec_audit_compliance_conformance.py](agent-governance-python/agent-os/tests/test_spec_audit_compliance_conformance.py)
- [docs/adr/0032-agt-emits-trace-v01-trust-records.md](docs/adr/0032-agt-emits-trace-v01-trust-records.md)
- [docs/dependency-audits/2026-06-09-structlog-26-constraint-widen.md](docs/dependency-audits/2026-06-09-structlog-26-constraint-widen.md)
- [docs/security/audits/2026-06-09-dynamic-policy-conditions.md](docs/security/audits/2026-06-09-dynamic-policy-conditions.md)
- [docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md](docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md)
- [docs/specs/AUDIT-COMPLIANCE-1.0.md](docs/specs/AUDIT-COMPLIANCE-1.0.md)
- [docs/specs/DYNAMIC-POLICY-CONDITIONS-1.0.md](docs/specs/DYNAMIC-POLICY-CONDITIONS-1.0.md)

</details>



The Policy Evaluation Pipeline is the central enforcement mechanism of the Agent Governance Toolkit. It provides a deterministic, high-performance execution path for validating agent actions against a multi-layered hierarchy of rules. The pipeline supports native YAML/JSON rules, external policy languages (OPA/Rego and Cedar), and specialized folder-scoped discovery.

## Policy Evaluation Lifecycle

The primary entry point for policy enforcement is the `PolicyEvaluator.evaluate()` method [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:141-164](). It processes a runtime `context` (containing fields like `tool_name`, `agent_id`, and `token_count`) through a strictly ordered precedence hierarchy.

### Precedence Hierarchy
Evaluation follows a "most specific to most general" and "native to external" flow:
1.  **Folder-Scoped Discovery**: If a `root_dir` is configured and the context contains a `path`, the evaluator performs a hierarchical walk from the action path up to the root to find and merge `governance.yaml` files [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:166-167]().
2.  **Native Rules**: Rules defined in the `PolicyDocument` objects, sorted by `priority` descending [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:159-160]().
3.  **External Backends**: If no native rule matches, the evaluator iterates through registered `ExternalPolicyBackend` implementations (e.g., OPA, Cedar) in registration order [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:71-83]().
4.  **Policy Defaults**: If no rules or backends yield a decision, the `defaults` section from the first policy (or a global allow) is applied [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:161-163]().

### Fail-Closed Semantics
The pipeline implements **Fail-Closed** semantics. In the `agent-os` implementation, any exception during folder discovery or external backend evaluation is caught and returns a `deny` decision with the error logged [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:187-203](). 

Security hardening ensures that `OPABackend` strict-bool validates OPA responses. A positive authorization decision requires the JSON literal `true`; any other shape (missing `result`, non-object body, truthy strings like `"denied"`, integers, or non-empty dicts) fails closed via the `_is_strict_true` helper [agent-governance-python/agent-os/src/agent_os/policies/backends.py:97-108](). Similarly, the evaluator itself was hardened to ensure that any backend returning an error immediately triggers a deny rather than falling through to a default "allow" action [docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md:9-26]().

### Evaluation Pipeline Data Flow
The following diagram illustrates the flow from a tool call to a final policy decision, bridging the intent to the code execution.

**Title: Policy Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language / Intent Space"
        UserIntent["User Intent / Agent Goal"]
    end

    subgraph "Code Entity Space: PolicyEvaluator.evaluate()"
        Trigger["Tool Call / Action"] --> Context["context: dict[str, Any]"]
        Context --> Discovery["discovery.discover_policies()"]
        Discovery --> Merge["merge.merge_policies()"]
        Merge --> NativeRules["PolicyRule evaluation"]
        
        NativeRules -- "Match Found" --> FinalDecision["PolicyDecision"]
        NativeRules -- "No Match" --> ExtBackends["ExternalPolicyBackend.evaluate()"]
        
        ExtBackends -- "OPABackend" --> OPA["agent_os.policies.backends.OPABackend"]
        ExtBackends -- "CedarBackend" --> Cedar["agent_os.policies.backends.CedarBackend"]
        
        OPA --> FinalDecision
        Cedar --> FinalDecision
        
        ExtBackends -- "No Match" --> Default["PolicyDefaults.action"]
        Default --> FinalDecision
    end

    FinalDecision --> Enforcement["PolicyAction (allow/deny/audit)"]
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:141-170](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:46-70](), [docs/security/audits/2026-06-12-evaluator-backend-error-fail-closed.md:52-59]()

## External Policy Backends

The toolkit allows offloading complex logic to specialized policy engines via the `ExternalPolicyBackend` protocol [agent-governance-python/agent-os/src/agent_os/policies/backends.py:46-70]().

### OPA/Rego Backend (`OPABackend`)
The `OPABackend` integrates the Open Policy Agent. It supports three primary modes:
*   **Remote OPA**: Sends JSON payloads to a REST API. It requires HTTPS for remote endpoints unless explicitly configured for local dev [agent-governance-python/agent-os/src/agent_os/policies/backends.py:202-205]().
*   **Local CLI**: Invokes the `opa eval` command via subprocess. On Windows, it avoids `/dev/stdin` dependencies and uses temporary directories for policy data [agent-governance-python/agent-os/src/agent_os/tests/test_policy_backends.py:153-196]().
*   **Built-in**: A regex-based fallback for simple Rego patterns (e.g., `input.tool_name == "..."`) used when no external engine is available [agent-governance-python/agent-os/src/agent_os/policies/backends.py:262-280]().

### Cedar Backend (`CedarBackend` / `CedarEvaluator`)
The Cedar backend provides integration for AWS's Cedar policy language. It supports:
*   **cedarpy**: High-performance Rust bindings for Python [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py:173-176]().
*   **CLI**: Subprocess calls to the `cedar authorize` command [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py:178-180]().
*   **Built-in**: Optimized regex matching for `permit`/`forbid` statements [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py:182-184]().

| Backend | Language | Best For | Implementation |
| :--- | :--- | :--- | :--- |
| **Native** | YAML/JSON | Simple attribute checks | `PolicyRule` [agent-governance-python/agent-os/src/agent_os/policies/schema.py:111]() |
| **OPA** | Rego | Kubernetes-style infra policies | `OPABackend` [agent-governance-python/agent-os/src/agent_os/policies/backends.py:114]() |
| **Cedar** | Cedar | Fine-grained ABAC/RBAC | `CedarBackend` [agent-governance-python/agent-os/src/agent_os/policies/backends.py:304]() |

Sources: [agent-governance-python/agent-os/src/agent_os/policies/backends.py:114-192](), [agent-governance-python/agent-mesh/src/agentmesh/governance/cedar.py:90-140]()

## Governance Wrappers and Adapters

### The `govern()` Wrapper
The `govern()` function provides a 2-line integration for any agent framework [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:7-15](). It wraps a callable in a `GovernedCallable` which handles policy evaluation, audit logging, and resource ring enforcement [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:152-163]().

### Conversation Monitoring and Audit
The toolkit records every governed action in an append-only audit log [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:4-8]().
*   **Merkle Integrity**: Entries added via `AuditLog` get automatic hash chaining to prevent tampering [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:6-8]().
*   **Signed Audit Entries**: The `SignedAuditEntry` class adds HMAC-SHA256 signatures to entries using a secret key [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:62-69]().
*   **TRACE Records**: For high-assurance scenarios, the `TRACEAuditSink` emits portable, signed TRACE v0.1 Trust Records at session close [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-44]().

**Title: Governance Wrapper and Audit Pipeline**
```mermaid
graph LR
    subgraph "Application Space"
        Agent["Agent / Tool"] --> Govern["govern() wrapper"]
    end

    subgraph "Code Entity Space: GovernedCallable"
        Govern --> Eval["PolicyEngine.evaluate()"]
        Eval --> Audit["AuditLog.add_entry()"]
        Audit --> Sink["AuditSink.write()"]
    end

    subgraph "Persistence / Evidence"
        Sink --> File["FileAuditSink"]
        Sink --> TRACE["TRACEAuditSink (Trust Record)"]
    end
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:152-180](), [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:139-142](), [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-64]()

## High-Assurance and Merging

### Folder-Level Governance and Overrides
When evaluating policies across a directory structure, hierarchical walk discovery is used [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:188-189]().
*   **Discovery Chain**: Policies are loaded from the action path up to the `root_dir` [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:189]().
*   **Merge Priority**: Rules are evaluated in descending priority. If a rule matches, its decision is final.
*   **Security Invariant**: Rules from parent levels that prescribe a `DENY` action are immutable and cannot be overridden by child policies [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:205-215]().

### Backend Decision Assurance
The `BackendDecision` class supports high-assurance fields for SMT-verified gates or TEE-attested PDPs:
*   `proof_artefact`: Content-address (e.g., SHA-256) of an underlying proof [agent-governance-python/agent-os/src/agent_os/policies/backends.py:93]().
*   `verification_pointers`: Named URLs for offline re-verification [agent-governance-python/agent-os/src/agent_os/policies/backends.py:94]().

## A2A Governance and Monitoring

### Structured Adaptation Hints
The `PolicyDecision` metadata field provides structured adaptation hints used by A2A monitoring layers. These include:
*   `blocked_tools`: List of tools the agent is restricted from calling [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:39]().
*   `backoff_seconds`: Recommended wait time before retrying an action [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:39]().
*   `retry_after`: Specific timestamp or duration for rate-limiting [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:40]().

### Dynamic Context
Evaluation can incorporate a `dynamic_context` containing runtime metrics like `token_count_per_window` or `cost_per_window` [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:144-152](). This allows the pipeline to enforce budget-aware policies alongside static attribute checks.

Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:27-42](), [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:108-112]()

---

# Page: Conflict Resolution Strategies

# Conflict Resolution Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-os/src/agent_os/policies/__init__.py](agent-governance-python/agent-os/src/agent_os/policies/__init__.py)
- [agent-governance-python/agent-os/src/agent_os/policies/context_accumulation.py](agent-governance-python/agent-os/src/agent_os/policies/context_accumulation.py)
- [agent-governance-python/agent-os/src/agent_os/policies/context_aggregation.py](agent-governance-python/agent-os/src/agent_os/policies/context_aggregation.py)
- [agent-governance-python/agent-os/src/agent_os/policies/context_audit.py](agent-governance-python/agent-os/src/agent_os/policies/context_audit.py)
- [agent-governance-python/agent-os/src/agent_os/policies/context_delegation.py](agent-governance-python/agent-os/src/agent_os/policies/context_delegation.py)
- [agent-governance-python/agent-os/src/agent_os/policies/context_envelope.py](agent-governance-python/agent-os/src/agent_os/policies/context_envelope.py)
- [agent-governance-python/agent-os/src/agent_os/policies/discovery.py](agent-governance-python/agent-os/src/agent_os/policies/discovery.py)
- [agent-governance-python/agent-os/src/agent_os/policies/merge.py](agent-governance-python/agent-os/src/agent_os/policies/merge.py)
- [agent-governance-python/agent-os/src/agent_os/policies/obligations.py](agent-governance-python/agent-os/src/agent_os/policies/obligations.py)
- [agent-governance-python/agent-os/tests/policies/test_context_accumulation.py](agent-governance-python/agent-os/tests/policies/test_context_accumulation.py)
- [agent-governance-python/agent-os/tests/policies/test_context_aggregation.py](agent-governance-python/agent-os/tests/policies/test_context_aggregation.py)
- [agent-governance-python/agent-os/tests/policies/test_context_audit_events.py](agent-governance-python/agent-os/tests/policies/test_context_audit_events.py)
- [agent-governance-python/agent-os/tests/policies/test_context_delegation.py](agent-governance-python/agent-os/tests/policies/test_context_delegation.py)
- [agent-governance-python/agent-os/tests/test_base_cedar_integration.py](agent-governance-python/agent-os/tests/test_base_cedar_integration.py)
- [agent-governance-python/agent-os/tests/test_folder_governance.py](agent-governance-python/agent-os/tests/test_folder_governance.py)
- [agent-governance-python/agent-os/tests/test_session_pinning_and_aliases.py](agent-governance-python/agent-os/tests/test_session_pinning_and_aliases.py)
- [docs/security/audits/2026-06-10-policy-pinning-failclosed.md](docs/security/audits/2026-06-10-policy-pinning-failclosed.md)

</details>



The Agent Governance Toolkit provides a deterministic mechanism for resolving overlapping or contradictory policy decisions. When multiple policies apply to a single agent action—such as a tool call, data export, or model invocation—the toolkit evaluates candidate decisions based on a configured strategy and a hierarchical scope model.

## Policy Scope Hierarchy

The toolkit uses a hierarchy to define the breadth of a policy's applicability. This hierarchy is used to determine specificity, where policies closer to the execution context (the agent) generally hold higher weight.

| Scope | Description |
| :--- | :--- |
| `AGENT` | Policies applied to a specific agent instance. |
| `ORGANIZATION` | Policies defined at the organizational level. |
| `TENANT` | Policies applied to a specific tenant or team. |
| `GLOBAL` | Platform-wide default policies. |

The Python implementation supports hierarchical discovery where policies are discovered from the action path up to a root directory using `discover_policies` [agent-governance-python/agent-os/src/agent_os/policies/discovery.py:22-41](). This process walks up the directory tree to find `governance.yaml` files, allowing for inheritance or isolation via the `inherit: false` flag in the `PolicyDocument` [agent-governance-python/agent-os/src/agent_os/policies/discovery.py:32-33]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/discovery.py:22-41](), [agent-governance-python/agent-os/src/agent_os/policies/schema.py:15-22](), [agent-governance-python/agent-os/src/agent_os/policies/conflict_resolution.py:22-22]()

## Conflict Resolution Strategies

The `PolicyEvaluator` and `merge_policies` logic determine how to select a winning decision when multiple rules match.

### 1. DENY_OVERRIDES (Security Invariant)
The toolkit enforces a hard security invariant where a `deny` decision from a parent policy cannot be overridden by a child policy. During the `merge_policies` phase, if a parent rule has `PolicyAction.DENY`, any child rule attempting to override it with the same name is dropped [agent-governance-python/agent-os/src/agent_os/policies/merge.py:55-65](). This matches Azure Policy semantics for immutable security boundaries.

### 2. PRIORITY_FIRST_MATCH (Default)
Within a single policy or a merged rule set, rules are evaluated based on their `priority` attribute. The `merge_policies` function returns a flat list of `PolicyRule` objects sorted by priority descending [agent-governance-python/agent-os/src/agent_os/policies/merge.py:91-92](). The evaluator then processes these in order, taking the first match.

### 3. MOST_SPECIFIC_WINS
In folder-scoped evaluation, rules from the most specific (deepest) directory can override rules from parent directories using the `override=True` flag in a `PolicyRule` [agent-governance-python/agent-os/src/agent_os/policies/merge.py:52-54](). Additionally, the `get_effective_defaults` function ensures that the `PolicyDefaults` from the most specific policy in the chain take precedence [agent-governance-python/agent-os/src/agent_os/policies/merge.py:95-109]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/merge.py:20-109](), [agent-governance-python/agent-os/src/agent_os/policies/schema.py:58-68](), [agent-governance-python/agent-os/src/agent_os/policies/__init__.py:18-24]()

## Implementation and Evaluation Pipeline

The evaluation pipeline manages the transition from raw policy documents to a final `PolicyDecision`.

### Data Flow: Decision Resolution
The following diagram illustrates how the toolkit processes multiple rule outputs into a final decision, bridging the gap between human-authored policy and code execution.

**Policy Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["'Deny dangerous shell commands'"]
        P2["'Allow local file reads'"]
    end

    subgraph "Code Entity Space"
        direction TB
        R1["PolicyRule(name='block-shell', action='deny', priority=100)"]
        R2["PolicyRule(name='allow-read', action='allow', priority=50)"]
        
        PE["PolicyEvaluator.evaluate(context)"]
        MP["merge_policies(policy_chain)"]
        
        EXT{"External Backends?"}
        OPA["OPABackend.evaluate()"]
        CEDAR["CedarBackend.evaluate()"]
        
        PD["PolicyDecision(allowed, action, matched_rule)"]
    end

    P1 -.-> R1
    P2 -.-> R2
    R1 --> MP
    R2 --> MP
    MP --> PE
    PE --> EXT
    EXT -->|"Rego"| OPA
    EXT -->|"Cedar"| CEDAR
    OPA --> PD
    CEDAR --> PD
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/evaluator.py:55-55](), [agent-governance-python/agent-os/src/agent_os/policies/merge.py:20-42](), [agent-governance-python/agent-os/src/agent_os/policies/backends.py:11-16]()

### Context Accumulation Governance (CAG)
Beyond static rules, the toolkit implements **Context Accumulation Governance**. Sensitivity and restrictions accumulate as an agent interacts with data. The `decide_next` function gates actions against an accumulated `ContextEnvelope` [agent-governance-python/agent-os/src/agent_os/policies/context_accumulation.py:72-79](). If sensitivity crosses a threshold (e.g., `DataClassification.RESTRICTED`), actions like `export` or `delegate` are constrained even if no specific rule blocks them [agent-governance-python/agent-os/src/agent_os/policies/context_accumulation.py:90-97]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/context_accumulation.py:53-121](), [agent-governance-python/agent-os/src/agent_os/policies/context_envelope.py:26-48](), [agent-governance-python/agent-os/src/agent_os/policies/context_aggregation.py:55-70]()

## Discovery and Merge Flow
The `PolicyEvaluator` uses `discover_policies` to build a chain of documents from the agent's location up to the workspace root.

**Discovery and Merge Flow**
```mermaid
graph LR
    subgraph "Storage"
        YAML["governance.yaml"]
        REGO["policy.rego"]
        CEDAR_F["policy.cedar"]
    end

    subgraph "Logic"
        DP["discover_policies(action_path, root)"]
        MP["merge_policies(policy_chain)"]
        PE["PolicyEvaluator"]
        B_INT["BaseIntegration._evaluate_policy()"]
    end

    YAML --> DP
    DP --> MP
    MP --> PE
    REGO --> PE
    CEDAR_F --> PE
    PE --> B_INT
```
Sources: [agent-governance-python/agent-os/src/agent_os/policies/discovery.py:22-60](), [agent-governance-python/agent-os/src/agent_os/policies/merge.py:20-34](), [agent-governance-python/agent-os/tests/test_base_cedar_integration.py:125-141]()

## Fail-Closed Semantics
The toolkit enforces **fail-closed** semantics during resolution to ensure security:

*   **Default Deny:** The system defaults to deny if no rules match or if an error occurs.
*   **Backend Errors:** If an external backend like `CedarBackend` or `OPABackend` crashes, the `BaseIntegration` wrapper catches the exception and returns a deny decision with a "fail-closed" reason [agent-governance-python/agent-os/tests/test_base_cedar_integration.py:160-168]().
*   **Path Traversal Protection:** `discover_policies` refuses to load policies if the `action_path` resolves outside the configured `root`, preventing attackers from planting hostile governance files [agent-governance-python/agent-os/src/agent_os/policies/discovery.py:54-60]().
*   **Monotonicity:** In CAG, sensitivity (via `DataClassification`) only ever rises and restrictions are only ever added, never dropped [agent-governance-python/agent-os/src/agent_os/policies/context_envelope.py:5-10]().

Sources: [agent-governance-python/agent-os/src/agent_os/policies/discovery.py:54-60](), [agent-governance-python/agent-os/tests/test_base_cedar_integration.py:160-168](), [agent-governance-python/agent-os/src/agent_os/policies/context_envelope.py:50-81]()

---

# Page: Shadow Mode, Circuit Breaker, and Rate Limiting

# Shadow Mode, Circuit Breaker, and Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/src/AgentGovernance/Hypervisor/KillSwitch.cs](agent-governance-dotnet/src/AgentGovernance/Hypervisor/KillSwitch.cs)
- [agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs](agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/KillSwitchTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/KillSwitchTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs)
- [agent-governance-python/agent-hypervisor/README.md](agent-governance-python/agent-hypervisor/README.md)
- [agent-governance-python/agent-hypervisor/docs/api-reference.md](agent-governance-python/agent-hypervisor/docs/api-reference.md)
- [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py](agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py)
- [agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py](agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py)
- [agent-governance-python/agent-mesh/docs/service-mesh-comparison.md](agent-governance-python/agent-mesh/docs/service-mesh-comparison.md)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/proxy.py](agent-governance-python/agent-mesh/src/agentmesh/cli/proxy.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/_shadow_impl.py](agent-governance-python/agent-mesh/src/agentmesh/governance/_shadow_impl.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py](agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/protocol_facets.py](agent-governance-python/agent-mesh/src/agentmesh/governance/protocol_facets.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/entra_agent_id.py](agent-governance-python/agent-mesh/src/agentmesh/identity/entra_agent_id.py)
- [agent-governance-python/agent-mesh/tests/test_event_bus.py](agent-governance-python/agent-mesh/tests/test_event_bus.py)
- [agent-governance-python/agent-mesh/tests/test_policy_rate_limit.py](agent-governance-python/agent-mesh/tests/test_policy_rate_limit.py)
- [agent-governance-python/agent-mesh/tests/test_protocol_facets.py](agent-governance-python/agent-mesh/tests/test_protocol_facets.py)
- [agent-governance-python/agent-mesh/tests/test_proxy.py](agent-governance-python/agent-mesh/tests/test_proxy.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/a2a_adapter.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/a2a_adapter.py)
- [agent-governance-python/agent-os/modules/emk/emk/store.py](agent-governance-python/agent-os/modules/emk/emk/store.py)
- [agent-governance-python/agent-os/modules/emk/tests/test_chroma_adapter.py](agent-governance-python/agent-os/modules/emk/tests/test_chroma_adapter.py)
- [agent-governance-python/agent-os/modules/iatp/README.md](agent-governance-python/agent-os/modules/iatp/README.md)
- [agent-governance-python/agent-os/modules/iatp/iatp/attestation.py](agent-governance-python/agent-os/modules/iatp/iatp/attestation.py)
- [agent-governance-python/agent-os/modules/iatp/iatp/tests/test_ed25519_attestation.py](agent-governance-python/agent-os/modules/iatp/iatp/tests/test_ed25519_attestation.py)
- [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py](agent-governance-python/agent-sre/src/agent_sre/cost/guard.py)
- [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py](agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py)
- [agent-governance-rust/agentmesh/examples/wire-protocol-rules.yaml](agent-governance-rust/agentmesh/examples/wire-protocol-rules.yaml)
- [agent-governance-rust/agentmesh/src/policy.rs](agent-governance-rust/agentmesh/src/policy.rs)
- [agent-governance-rust/agentmesh/src/protocol_facets.rs](agent-governance-rust/agentmesh/src/protocol_facets.rs)
- [agent-governance-rust/agentmesh/tests/protocol_facets_integration.rs](agent-governance-rust/agentmesh/tests/protocol_facets_integration.rs)
- [docs/ERROR_HANDLING.md](docs/ERROR_HANDLING.md)
- [examples/policy-templates/wire-protocol-rules.yaml](examples/policy-templates/wire-protocol-rules.yaml)

</details>



This page documents the reliability and safety mechanisms used to protect system stability within the Agent Governance Toolkit. These components ensure that governance enforcement does not cause cascading failures, that resource consumption remains within bounds, and that new policies can be tested safely before full enforcement.

## Shadow Mode (Log-Only Enforcement)

Shadow Mode allows administrators to evaluate the impact of new policies without blocking agent execution. When an agent or tool call is in shadow mode, the policy engine evaluates the request and logs the decision (e.g., `DENY`), but allows the execution to proceed as if it were `ALLOW`.

### Implementation Details
The toolkit uses a "backward-compatibility shim" approach to provide shadow mode functionality across different packages. 

Key characteristics:
*   **Shadow Evaluation:** The policy engine supports a `log` action in `PolicyRule` which allows monitoring without interference [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py:107-109]().
*   **Non-Blocking Logic:** The implementation ensures that governance does not become a point of failure for the agent's primary mission during testing phases.
*   **Advisory Layer Distinction:** While shadow mode simulates deterministic rules, the toolkit also utilizes an advisory layer which runs alongside deterministic decisions to provide non-blocking signals.
*   **Fail-Closed Protection:** Even in shadow mode contexts, the underlying engine maintains "fail-closed" semantics for evaluation errors to prevent bypasses, though the final action might be downgraded to a log [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py:160-169]().

**Sources:**
* [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py:84-170]()
* [agent-governance-rust/agentmesh/src/policy.rs:4-50]()

---

## Circuit Breaker Pattern

The Circuit Breaker prevents cascading failures by "tripping" when a specific failure threshold or error budget is reached. This stops further requests to a failing or rogue agent, allowing the system time to recover.

### State Machine
The implementation follows a standard state machine (Closed, Open, Half-Open). In the toolkit's SRE package and the Hypervisor, the circuit breaker state is explicitly tracked to prevent cascading failures.

The `CostGuard` in `agent-sre` acts as a high-level circuit breaker for financial and operational resources. It can trigger a "kill" action if thresholds (e.g., `kill_switch_threshold`) are reached, effectively opening the circuit for that agent or organization [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:134-135]().

### Integration with Sagas
The circuit breaker is integrated with the `SagaOrchestrator` to handle multi-step agent transactions. If a step fails, the orchestrator moves the saga to a `Compensating` state [agent-governance-python/agent-hypervisor/README.md:175-178](). If compensation fails or the circuit is open, the saga enters an `Escalated` state requiring manual intervention [agent-governance-python/agent-hypervisor/README.md:37-37]().

Title: "Circuit Breaker State Transition and Code Entities"
```mermaid
stateDiagram-v2
    [*] --> "Closed" : "Initialize"
    "Closed" --> "Open" : "FailureThresholdExceeded / CostGuard.check_and_charge"
    "Open" --> "HalfOpen" : "ResetTimeoutReached / SRE_SLO_Engine"
    "HalfOpen" --> "Closed" : "SuccessCount >= Limit / RecordSuccess()"
    "HalfOpen" --> "Open" : "FailureDetected / RecordFailure()"

    note right of "Closed"
        "Normal Operation"
        "SagaOrchestrator.execute_step"
    end note
```

**Sources:**
* [agent-governance-python/agent-hypervisor/README.md:32-79]()
* [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:120-170]()
* [agent-governance-python/agent-hypervisor/README.md:175-178]()

---

## Rate Limiting and Backpressure

The toolkit implements rate limiting at multiple layers: the policy layer, the hypervisor runtime, and the service proxy.

### Runtime Rate Limiting (Hypervisor)
The `AgentRateLimiter` class in the hypervisor enforces limits based on the agent's `ExecutionRing` [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:87-98](). It uses a `TokenBucket` algorithm [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:37-43]() to manage burst capacity and refill rates.

*   **Per-Ring Limits:** Higher-privilege rings (e.g., `RING_0_ROOT`) get more generous limits than restricted rings (e.g., `RING_3_SANDBOX`) [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:67-72]().
*   **Thread Safety:** All bucket mutations are guarded by a `threading.Lock` [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:111-111]().
*   **Unambiguous Keys:** Bucket keys use a tuple of `(agent_did, session_id)` to prevent collisions between DIDs containing colons [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:115-125]().

### Policy-Level Rate Limiting
The `PolicyEngine` (both Rust and Python) supports declarative rate limits within `PolicyRule` definitions [agent-governance-rust/agentmesh/src/policy.rs:18-42]().
*   **Schema:** Limits are defined as strings like `"100/hour"` [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py:42-45]().
*   **Validation:** Malformed rate limit strings are rejected at policy load time to prevent runtime crashes [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py:116-125]().

### Cost Guardrails
The `CostGuard` (found in `agent-sre`) monitors per-task and organizational budgets. It tracks `AgentBudget` objects [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:78-87]() and can trigger a `BudgetAction.KILL` if thresholds are reached [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:17-23](). It ensures that resource consumption does not exceed defined financial limits.

Title: "Rate Limit Check Sequence (Hypervisor and Governance)"
```mermaid
sequenceDiagram
    participant A as "🤖 Agent Loop"
    participant RL as "AgentRateLimiter"
    participant TB as "TokenBucket"
    participant PE as "PolicyEngine"
    participant CG as "CostGuard"

    A->>RL: "check(agent_did, session_id, ring)"
    RL->>TB: "consume(cost)"
    alt "Rate Limit Exceeded"
        TB-->>RL: "False"
        RL-->>A: "raise RateLimitExceeded"
    else "Tokens Available"
        TB-->>RL: "True"
        RL-->>A: "Allowed"
    end

    A->>PE: "evaluate(context)"
    Note over PE: "Checks PolicyRule.limit"
    PE-->>A: "PolicyDecision (Allow/Deny/RateLimit)"

    A->>CG: "check_and_charge(agent_id, task_id, cost)"
    alt "Budget Exhausted"
        CG-->>A: "allowed=False (BudgetAction.KILL)"
    else "Budget Available"
        CG-->>A: "allowed=True"
    end
```

**Sources:**
* [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:37-155]()
* [agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py:42-125]()
* [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:17-198]()

---

## Drift and Anomaly Detection

### Cost Anomaly Detection
The `CostAnomalyDetector` identifies spikes in resource consumption by maintaining a rolling baseline of costs [agent-governance-python/agent-sre/src/agent_sre/cost/anomaly.py:13-16](). It uses statistical thresholds (Z-score) to detect outliers in agent spending [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py:37-45]().

### Trust and Reputation
The `ReputationManager` within IATP tracks agent behavior and can "slash" reputation if anomalies (like hallucinations) are detected by other kernel modules like `cmvk` [agent-governance-python/agent-os/modules/iatp/README.md:40-50](). This creates a feedback loop where behavioral drift results in lower trust scores, which in turn triggers stricter rate limits or restricted `ExecutionRing` assignments.

Title: "Reliability and Stability Code Entities"
```mermaid
classDiagram
    class "AgentRateLimiter" {
        +check(agent_did, session_id, ring)
        +update_ring(agent_did, session_id, new_ring)
    }
    class "TokenBucket" {
        +capacity: float
        +tokens: float
        +consume(tokens)
    }
    class "CostGuard" {
        +check_and_charge(agent_id, task_id, cost)
        +get_budget(agent_id)
    }
    class "AgentBudget" {
        +daily_limit_usd: float
        +spent_today_usd: float
        +killed: bool
    }
    class "PolicyEngine" {
        +load_from_yaml(yaml)
        +evaluate(context)
    }
    class "CostAnomalyDetector" {
        +ingest(cost, agent_id)
        +baseline: Stats
    }
    
    "AgentRateLimiter" ..> "TokenBucket" : "uses"
    "CostGuard" ..> "AgentBudget" : "manages"
    "CostGuard" ..> "CostAnomalyDetector" : "utilizes"
    "PolicyEngine" ..> "PolicyRule" : "evaluates"
```

**Sources:**
* [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:37-175]()
* [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:120-185]()
* [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py:29-97]()

---

# Page: The govern() Wrapper and Multi-Stage Pipeline

# The govern() Wrapper and Multi-Stage Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-governance-toolkit-core/pyproject.toml](agent-governance-python/agent-governance-toolkit-core/pyproject.toml)
- [agent-governance-python/agent-mesh/services/api/package-lock.json](agent-governance-python/agent-mesh/services/api/package-lock.json)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/advisory.py](agent-governance-python/agent-mesh/src/agentmesh/governance/advisory.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/approval.py](agent-governance-python/agent-mesh/src/agentmesh/governance/approval.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py](agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py](agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py](agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/evidence_pipeline.py](agent-governance-python/agent-mesh/src/agentmesh/governance/evidence_pipeline.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py](agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/session_state.py](agent-governance-python/agent-mesh/src/agentmesh/governance/session_state.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/trace_sink.py](agent-governance-python/agent-mesh/src/agentmesh/governance/trace_sink.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/lifecycle.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/lifecycle.py)
- [agent-governance-python/agent-mesh/tests/governance/test_stdout_audit_sink.py](agent-governance-python/agent-mesh/tests/governance/test_stdout_audit_sink.py)
- [agent-governance-python/agent-mesh/tests/governance/test_trace_sink.py](agent-governance-python/agent-mesh/tests/governance/test_trace_sink.py)
- [agent-governance-python/agent-mesh/tests/test_approval_bridge.py](agent-governance-python/agent-mesh/tests/test_approval_bridge.py)
- [agent-governance-python/agent-mesh/tests/test_approval_strict.py](agent-governance-python/agent-mesh/tests/test_approval_strict.py)
- [agent-governance-python/agent-mesh/tests/test_govern_approval_coordinator.py](agent-governance-python/agent-mesh/tests/test_govern_approval_coordinator.py)
- [agent-governance-python/agent-mesh/tests/test_governance.py](agent-governance-python/agent-mesh/tests/test_governance.py)
- [agent-governance-python/agent-mesh/tests/test_stdout_audit.py](agent-governance-python/agent-mesh/tests/test_stdout_audit.py)
- [agent-governance-python/agent-mesh/tests/test_webhook_transport_wiring.py](agent-governance-python/agent-mesh/tests/test_webhook_transport_wiring.py)
- [agent-governance-python/agent-os/src/agent_os/intent.py](agent-governance-python/agent-os/src/agent_os/intent.py)
- [agent-governance-python/agent-os/src/agent_os/stateless.py](agent-governance-python/agent-os/src/agent_os/stateless.py)
- [agent-governance-python/agent-os/tests/test_adapter_str_no_leak.py](agent-governance-python/agent-os/tests/test_adapter_str_no_leak.py)
- [agent-governance-python/agent-os/tests/test_autogen_hooks.py](agent-governance-python/agent-os/tests/test_autogen_hooks.py)
- [agent-governance-python/agent-os/tests/test_integrations.py](agent-governance-python/agent-os/tests/test_integrations.py)
- [agent-governance-python/agent-os/tests/test_intent.py](agent-governance-python/agent-os/tests/test_intent.py)
- [agent-governance-python/agent-os/tests/test_intent_hardened.py](agent-governance-python/agent-os/tests/test_intent_hardened.py)
- [agent-governance-python/agent-os/tests/test_llamafirewall_adapter.py](agent-governance-python/agent-os/tests/test_llamafirewall_adapter.py)
- [agent-governance-python/agent-os/tests/test_pre_execute_check_contract.py](agent-governance-python/agent-os/tests/test_pre_execute_check_contract.py)
- [agent-governance-python/agent-os/tests/test_security_policy_enforcement.py](agent-governance-python/agent-os/tests/test_security_policy_enforcement.py)
- [agent-governance-python/agent-os/tests/test_spec_audit_compliance_conformance.py](agent-governance-python/agent-os/tests/test_spec_audit_compliance_conformance.py)
- [agent-governance-python/agent-os/tests/test_stateless.py](agent-governance-python/agent-os/tests/test_stateless.py)
- [agent-governance-typescript/src/discovery.ts](agent-governance-typescript/src/discovery.ts)
- [agent-governance-typescript/src/js-yaml.d.ts](agent-governance-typescript/src/js-yaml.d.ts)
- [agent-governance-typescript/src/kill-switch.ts](agent-governance-typescript/src/kill-switch.ts)
- [agent-governance-typescript/src/policy-backends/cedar.ts](agent-governance-typescript/src/policy-backends/cedar.ts)
- [agent-governance-typescript/src/policy-backends/opa.ts](agent-governance-typescript/src/policy-backends/opa.ts)
- [agent-governance-typescript/tests/discovery.test.ts](agent-governance-typescript/tests/discovery.test.ts)
- [docs/adr/0010-tee-keystore-sevsnp-attestation.md](docs/adr/0010-tee-keystore-sevsnp-attestation.md)
- [docs/adr/0032-agt-emits-trace-v01-trust-records.md](docs/adr/0032-agt-emits-trace-v01-trust-records.md)
- [docs/dependency-audits/2026-06-09-structlog-26-constraint-widen.md](docs/dependency-audits/2026-06-09-structlog-26-constraint-widen.md)
- [docs/specs/AUDIT-COMPLIANCE-1.0.md](docs/specs/AUDIT-COMPLIANCE-1.0.md)

</details>



The `govern()` wrapper is the primary high-level entry point for the Agent Governance Toolkit. It provides a "2-line integration" pattern that allows developers to wrap any Python callable—be it a tool, a function, or an entire agent—with a deterministic policy enforcement layer, audit logging, and an advisory defense-in-depth system [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:3-15]().

## The govern() Entry Point

The `govern()` function acts as a factory that returns a `GovernedCallable` [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:119-123](). This wrapper intercepts calls to the underlying function, builds a runtime context, and evaluates it against the configured policies before allowing execution [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:152-162]().

### GovernanceConfig
The `GovernanceConfig` dataclass defines the policy source, identity, and behavioral overrides for the wrapper [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:97-139]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `policy` | `Union[str, Policy]` | File path, YAML string, or `Policy` object [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:115](). |
| `agent_id` | `str` | Agent identifier for policy evaluation. Defaults to `"*"` [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:116](). |
| `audit` | `bool` | Enable audit logging. Defaults to `True` [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:117](). |
| `on_deny` | `Callable` | Custom handler for denials [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:119](). |
| `approval_handler` | `ApprovalHandler` | Human-in-the-loop handler [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:120](). |
| `advisory` | `AdvisoryCheck` | Non-deterministic defense-in-depth [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:121](). |
| `conflict_strategy` | `str` | Policy conflict resolution (e.g., `deny_overrides`) [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:122](). |
| `ring` | `ExecutionRing` | Privilege level for the agent (Ring 0-3) [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:123](). |
| `session_id` | `str` | Identifier for `RingBreachDetector` tracking [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:124](). |
| `approval_coordinator`| `ApprovalCoordinator`| Durable action-bound approval management [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:131](). |

**Sources:** [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:97-139](), [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py:119-123]()

---

## Multi-Stage Evaluation Pipeline

The toolkit enforces governance across distinct lifecycle stages. The `GovernedCallable` manages interception and context building required for these stages. Every call is tracked by a `RingBreachDetector` to ensure that a rogue agent cannot exceed its violation budget by calling multiple tools [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:42-46]().

### Execution Lifecycle and Code Entities
The following diagram bridges the logical stages of an agent execution to the specific classes and methods responsible for governance in the `agentmesh` package.

**Agent Governance Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["User Input"]
        ToolCall["Tool Execution"]
        ToolResult["Tool Output"]
        FinalOutput["Agent Response"]
    end

    subgraph "CodeEntitySpace (agentmesh.governance)"
        G_WRAP["GovernedCallable"]
        P_ENG["PolicyEngine"]
        P_OBJ["Policy / PolicyRule"]
        AUDIT["AuditLog / AuditEntry / TRACEAuditSink"]
        APPROVE["ApprovalCoordinator / ApprovalHandler"]
    end

    Input -->|"stage: pre_input"| G_WRAP
    G_WRAP --> P_ENG
    P_ENG -->|"references"| P_OBJ
    
    P_ENG -->|"if require_approval"| APPROVE
    P_ENG -->|"if allow"| EXEC["Function Execution / ToolCall"]
    P_ENG -->|"if deny"| G_DENY["raise GovernanceDenied"]
    
    ToolCall -->|"stage: pre_tool"| P_ENG
    ToolResult -->|"stage: post_tool"| P_ENG
    FinalOutput -->|"stage: pre_output"| P_ENG

    G_WRAP -.-> AUDIT
    G_WRAP -.-> S_STATE["SessionState / SessionAttribute"]
```

### Pipeline Stages and Resource Inference
The pipeline performs automatic resource type inference based on the action name to support ring-level enforcement [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:84-95]():
*   **Subprocess**: Inferred from tokens like `subprocess`, `exec`, `shell`, `spawn`, `fork`, `popen` [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:69-71]().
*   **Network**: Inferred from tokens like `network`, `http`, `https`, `request`, `fetch`, `url`, `dns` [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:72-75]().
*   **Filesystem**: Inferred from tokens like `write`, `filesystem`, `mkdir`, `rm`, `chmod`, `rename` [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:76-79]().

**Sources:** [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:65-95](), [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:42-60]()

---

## Human-in-the-Loop Approval Workflows

When a policy decision returns a `require_approval` action, the governance layer invokes the `ApprovalHandler`. The ADR-0030 protocol introduces an `ApprovalCoordinator` for action-bound approval chains, ensuring that decisions are durable and verifiable [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:125-132]().

### Approval Implementations
| Mechanism | Use Case | Implementation Reference |
| :--- | :--- | :--- |
| `AutoRejectApproval` | Fail-safe default for headless environments | [agent-governance-python/agent-mesh/src/agentmesh/governance/approval.py:111-133]() |
| `ConsoleApproval` | Blocks on CLI `input()` for development | [agent-governance-python/agent-mesh/src/agentmesh/governance/approval.py:198-203]() |
| `WebhookApproval` | Route dangerous actions to external APIs | [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py:20]() |
| `LegacyHandlerAdapter` | Bridge legacy synchronous handlers to the asynchronous protocol | [agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py:118-120]() |

The `ApprovalCoordinator` ensures that `require_approval` decisions are durable and linkable to audit logs via an `approval_request_id` [agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py:100-110](). Strict mode (`AGT_APPROVAL_STRICT=1`) rejects unsafe legacy behaviors like timeout auto-approval [agent-governance-python/agent-mesh/src/agentmesh/governance/approval.py:34-40]().

**Sources:** [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:125-137](), [agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py:3-21](), [agent-governance-python/agent-mesh/src/agentmesh/governance/approval.py:1-203]()

---

## Advisory Defense-in-Depth Layer

The Advisory layer provides a secondary, non-deterministic security check that runs alongside the deterministic policy engine [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:33]().

### Key Components
*   **AdvisoryCheck**: Abstract interface for non-deterministic checks like `PatternAdvisory` or `HttpAdvisory` [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py:31-38]().
*   **AdvisoryDecision**: Captures the result of an advisory check, which can be `ALLOW`, `DENY`, or `WARN` [agent-governance-python/agent-mesh/src/agentmesh/governance/advisory.py:1-20]().
*   **CompositeAdvisory**: Allows combining multiple advisory checks into a single evaluation [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py:37]().

**Sources:** [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:121](), [agent-governance-python/agent-mesh/src/agentmesh/governance/advisory.py:1-20]()

---

## Session State and Monotonic Ratchets

The toolkit tracks attributes that persist across calls using `SessionState` [agent-governance-python/agent-mesh/src/agentmesh/governance/session_state.py]().

### Monotonic Attributes
Attributes like `data_classification` use monotonic ratchets. Once an attribute moves to a higher level (e.g., from `PUBLIC` to `RESTRICTED`), it cannot be downgraded within that session to bypass filters. This is used for `TRACE` Trust Record emission [docs/adr/0032-agt-emits-trace-v01-trust-records.md:22-24]().

**Attribute Ratchet Logic**
```mermaid
graph LR
    subgraph "SessionState"
        S_ATTR["SessionAttribute: data_class"]
        ORDER["Order: PUBLIC < INTERNAL < RESTRICTED"]
        MONO["Behavior: Monotonic Ratchet"]
    end

    START((Start)) -->|"Read public.txt"| PUBLIC["State: PUBLIC"]
    PUBLIC -->|"Read payroll.db"| RESTRICTED["State: RESTRICTED"]
    RESTRICTED -->|"Attempt Reset to PUBLIC"| REJECT["REJECTED (Monotonic Violation)"]
    RESTRICTED -->|"Outbound Check"| EVAL["Policy: Deny if RESTRICTED and Dest=External"]
```

### TRACE Trust Record Emission
At session close, the `TRACEAuditSink` (driven by `GovernedCallable.close_session()`) emits a signed, portable evidence record (TRACE v0.1) [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-44](). This record is a signed JSON object containing:
*   `tool_transcript.hash`: SHA-256 of the `AuditEntry` list [docs/adr/0032-agt-emits-trace-v01-trust-records.md:61-63]().
*   `policy.bundle_hash`: SHA-256 of the policy bytes [docs/adr/0032-agt-emits-trace-v01-trust-records.md:54-55]().
*   `data_class`: The highest recorded classification for the session [docs/adr/0032-agt-emits-trace-v01-trust-records.md:58]().

Audit entries are cryptographically chained via `MerkleAuditChain`, providing tamper-evident logs where each entry contains a hash of the `previous_hash` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:6-8, 140-141]().

**Sources:** [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-64](), [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:57-190](), [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:62-94]()

---

# Page: Agent OS Kernel

# Agent OS Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/pyproject.toml](agent-governance-python/agent-hypervisor/pyproject.toml)
- [agent-governance-python/agent-mcp-governance/pyproject.toml](agent-governance-python/agent-mcp-governance/pyproject.toml)
- [agent-governance-python/agent-mesh/pyproject.toml](agent-governance-python/agent-mesh/pyproject.toml)
- [agent-governance-python/agent-os/CHANGELOG.md](agent-governance-python/agent-os/CHANGELOG.md)
- [agent-governance-python/agent-os/docs/api-reference.md](agent-governance-python/agent-os/docs/api-reference.md)
- [agent-governance-python/agent-os/pyproject.toml](agent-governance-python/agent-os/pyproject.toml)
- [agent-governance-python/agent-os/src/agent_os/__init__.py](agent-governance-python/agent-os/src/agent_os/__init__.py)
- [agent-governance-python/agent-os/src/agent_os/event_sink.py](agent-governance-python/agent-os/src/agent_os/event_sink.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/health.py](agent-governance-python/agent-os/src/agent_os/integrations/health.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_message_signer.py](agent-governance-python/agent-os/src/agent_os/mcp_message_signer.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_protocols.py](agent-governance-python/agent-os/src/agent_os/mcp_protocols.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_session_auth.py](agent-governance-python/agent-os/src/agent_os/mcp_session_auth.py)
- [agent-governance-python/agent-os/src/agent_os/memory_guard.py](agent-governance-python/agent-os/src/agent_os/memory_guard.py)
- [agent-governance-python/agent-os/src/agent_os/server/app.py](agent-governance-python/agent-os/src/agent_os/server/app.py)
- [agent-governance-python/agent-os/src/agent_os/server/models.py](agent-governance-python/agent-os/src/agent_os/server/models.py)
- [agent-governance-python/agent-os/tests/test_core_features.py](agent-governance-python/agent-os/tests/test_core_features.py)
- [agent-governance-python/agent-os/tests/test_event_sink.py](agent-governance-python/agent-os/tests/test_event_sink.py)
- [agent-governance-python/agent-os/tests/test_mcp_session_auth.py](agent-governance-python/agent-os/tests/test_mcp_session_auth.py)
- [agent-governance-python/agent-os/tests/test_server.py](agent-governance-python/agent-os/tests/test_server.py)
- [agent-governance-python/agent-primitives/pyproject.toml](agent-governance-python/agent-primitives/pyproject.toml)
- [agent-governance-python/agent-rag-governance/pyproject.toml](agent-governance-python/agent-rag-governance/pyproject.toml)
- [agent-governance-python/agent-sre/pyproject.toml](agent-governance-python/agent-sre/pyproject.toml)
- [scripts/ci/no-custom-crypto.sh](scripts/ci/no-custom-crypto.sh)

</details>



The **Agent OS Kernel** is the foundational governance layer of the toolkit, providing a secure, deterministic execution environment for autonomous AI agents. It operates as a "kernel" by intercepting agent actions (syscalls), evaluating them against defined policies, and ensuring that every operation is mathematically verified, audited, and resource-constrained [agent-governance-python/agent-os/src/agent_os/__init__.py:3-7]().

The kernel is designed as a layered architecture that bridges the gap between high-level agent frameworks (like LangChain or AutoGen) and low-level infrastructure. It supports both stateful execution via `KernelSpace` and request-response patterns via `StatelessKernel` [agent-governance-python/agent-os/src/agent_os/__init__.py:71-82](), [agent-governance-python/agent-os/src/agent_os/__init__.py:231-238]().

> [!IMPORTANT]
> The `agent-os-kernel` package is deprecated in favor of `agent-governance-toolkit-core`. Functionality is preserved for backward compatibility [agent-governance-python/agent-os/src/agent_os/__init__.py:5-9](), [agent-governance-python/agent-os/pyproject.toml:5-14]().

## Layered Architecture

The kernel is organized into four distinct layers, each handling a specific level of abstraction and security. These modules interoperate to address the full spectrum of agentic risks [agent-governance-python/agent-os/src/agent_os/__init__.py:42-52]().

### Layer 1: Primitives
Fundamental building blocks including mathematical verification and experience storage.
*   **CMVK (Core Mathematical Verification Kernel):** Handles low-level verification of agent state transitions and drift detection [agent-governance-python/agent-os/src/agent_os/__init__.py:45-45]().
*   **CAAS (Context-as-a-Service):** Manages pipelines for document ingestion, routing context, and managing context windows [agent-governance-python/agent-os/src/agent_os/__init__.py:46-46]().
*   **EMK (Episodic Memory Kernel):** Provides experience storage for AI agents, featuring append-only, immutable vector stores [agent-governance-python/agent-os/src/agent_os/__init__.py:47-47]().

### Layer 2: Infrastructure
Manages communication protocols, tool registries, and trust exchanges.
*   **IATP (Identity and Access Trust Protocol):** Implements the cryptographic handshake and mutual verification for agents [agent-governance-python/agent-os/src/agent_os/CHANGELOG.md:66-76]().
*   **AMB (Agent Message Bus):** A high-performance core for asynchronous agent communication found in `amb_core` [agent-governance-python/agent-os/src/agent_os/__init__.py:48-48]().
*   **ATR (Agent Tool Registry):** A decentralized marketplace for agent capabilities managing discovery and sandboxed execution [agent-governance-python/agent-os/src/agent_os/__init__.py:49-49]().

### Layer 3: Framework
The control plane and observability layer that manages the lifecycle of agents.
*   **Control Plane:** A deterministic kernel for zero-violation governance with POSIX-style signals, VFS, and kernel/user space separation [agent-governance-python/agent-os/src/agent_os/__init__.py:72-82]().
*   **Nexus:** The Trust Exchange control plane—a registry and communication board for AI agents [agent-governance-python/agent-os/src/agent_os/__init__.py:73-73]().
*   **Observability:** Production observability providing OpenTelemetry traces and Prometheus metrics via `GovernanceEventProcessor` [agent-governance-python/agent-os/src/agent_os/event_sink.py:101-112]().

### Layer 4: Intelligence
The highest level where governance policies are enforced on agent reasoning and actions.
*   **SCAK (Self-Correcting Agent Kernel):** Implements the logic for agents to self-correct based on policy feedback [agent-governance-python/agent-os/src/agent_os/__init__.py:50-50]().
*   **Mute-Agent:** Provides kernel-level decorators to split reasoning (`face_agent`) from execution (`mute_agent`) [agent-governance-python/agent-os/src/agent_os/mute.py:202-212]().

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Natural Language Space" of governance to the "Code Entity Space" of the Agent OS implementation.

```mermaid
graph TD
    subgraph "Natural Language Space (Governance Concepts)"
        A["'Is this prompt an attack?'"]
        B["'Who is this agent?'"]
        C["'Stop this agent immediately'"]
        D["'What did the agent do?'"]
        E["'Is this tool safe?'"]
        F["'Redact sensitive data'"]
    end

    subgraph "Code Entity Space (Agent OS Kernel)"
        A1["PromptInjectionDetector.detect()"]
        B1["AgentIdentity"]
        C1["agent_control_plane.kill_agent()"]
        D1["FlightRecorder"]
        E1["MCPSecurityScanner.scan()"]
        F1["CredentialRedactor"]
    end

    A -- "Evaluated by" --> A1
    B -- "Verified via" --> B1
    C -- "Enforced by" --> C1
    D -- "Logged via" --> D1
    E -- "Scanned by" --> E1
    F -- "Processed by" --> F1
```
Sources: [agent-governance-python/agent-os/src/agent_os/__init__.py:71-102](), [agent-governance-python/agent-os/src/agent_os/__init__.py:151-221](), [agent-governance-python/agent-os/src/agent_os/mcp_security.py:191-198]()

## Entrypoints: KernelSpace and StatelessKernel

The kernel provides two primary entrypoints for developers to integrate governance into their applications [agent-governance-python/agent-os/src/agent_os/__init__.py:71-102](), [agent-governance-python/agent-os/src/agent_os/__init__.py:231-242]().

1.  **`StatelessKernel`**: A lightweight, request-response style entrypoint for MCP (Model Context Protocol) and stateless operations via `stateless_execute` [agent-governance-python/agent-os/src/agent_os/__init__.py:231-238]().
2.  **`KernelSpace`**: A stateful environment managing long-running agent sessions, resource budgets, and the `AgentVFS` virtual filesystem [agent-governance-python/agent-os/src/agent_os/__init__.py:72-82]().

### Execution Lifecycle
When the kernel executes a task, it follows a structured lifecycle:
1.  **Intercept**: The action is intercepted at the `AgentControlPlane` or via `stateless_execute` [agent-governance-python/agent-os/src/agent_os/__init__.py:74-74](), [agent-governance-python/agent-os/src/agent_os/__init__.py:237-237]().
2.  **Security Scan**: Checks for malicious intent via `PromptInjectionDetector` [agent-governance-python/agent-os/src/agent_os/__init__.py:215-221]() or tool threats via `MCPSecurityScanner` [agent-governance-python/agent-os/src/agent_os/__init__.py:191-197]().
3.  **Policy Evaluation**: Checks the action against the `PolicyEngine` using rules defined in `PolicyRule` [agent-governance-python/agent-os/src/agent_os/__init__.py:85-86]().
4.  **Audit**: The operation is recorded in the `FlightRecorder` or an `MCPAuditSink` [agent-governance-python/agent-os/src/agent_os/__init__.py:81-81](), [agent-governance-python/agent-os/src/agent_os/__init__.py:180-180]().
5.  **Dispatch**: If allowed, the tool is executed; if a violation occurs, a `policy_violation` signal is raised [agent-governance-python/agent-os/src/agent_os/__init__.py:99-99]().

For details, see [KernelSpace and StatelessKernel](#3.1).

Sources: [agent-governance-python/agent-os/src/agent_os/__init__.py:71-242]()

## Nexus Trust Exchange

The **Nexus Trust Exchange** acts as the central control plane for the Agent OS Kernel. It facilitates secure inter-agent communication and identity management across different trust domains using the `IATP` (Identity and Access Trust Protocol) [agent-governance-python/agent-os/src/agent_os/CHANGELOG.md:66-76]().

### Kernel System Components

The diagram below illustrates the relationship between the entrypoints and the internal security modules of the kernel.

```mermaid
graph LR
    subgraph "Entrypoints & Interfaces"
        CLI["agent-os CLI"]
        MCP["MCPSessionAuthenticator"]
        AD["Adapters (BaseAgent, ToolUsingAgent)"]
    end

    subgraph "Agent OS Kernel Core"
        SK["stateless_execute"]
        KS["KernelSpace"]
        NTX["Nexus (IATP)"]
        CB["ContextScheduler"]
    end

    subgraph "Security & Governance"
        PID["PromptInjectionDetector"]
        PE["PolicyEngine"]
        MSS["MCPSecurityScanner"]
        CV["CredentialVault"]
        MG["MemoryGuard"]
    end

    CLI --> KS
    MCP --> SK
    AD --> PE
    SK --> PID
    SK --> PE
    SK --> MSS
    SK --> CV
    SK --> MG
    KS --> NTX
    KS --> CB
```
Sources: [agent-governance-python/agent-os/src/agent_os/__init__.py:123-238](), [agent-governance-python/agent-os/src/agent_os/memory_guard.py:12-16]()

## Subsystem Overviews

### Agent OS Modules (CMVK, CAAS, EMK, SCAK, IATP, Nexus, ATR)
Includes specialized modules like **CMVK** for mathematical safety proofs, **EMK** for episodic experience storage, and **IATP** for zero-trust identity [agent-governance-python/agent-os/src/agent_os/__init__.py:42-52]().
For details, see [Agent OS Modules (CMVK, CAAS, EMK, SCAK, IATP, Nexus, ATR)](#3.2).

### Control Plane and Agent Lifecycle
Focuses on the management of agent states (active, hibernated, muted) and enforcing operational boundaries through `AgentControlPlane` and `AgentContext` [agent-governance-python/agent-os/src/agent_os/__init__.py:72-82]().
For details, see [Control Plane and Agent Lifecycle](#3.3).

### Sandbox, Adversarial Hardening, and Prompt Injection
Covers the kernel's defenses against prompt injection via `PromptInjectionDetector` [agent-governance-python/agent-os/src/agent_os/__init__.py:215-221]() and tool poisoning detection via `MemoryGuard` which detects markup-wrapped tool poisoning [agent-governance-python/agent-os/src/agent_os/CHANGELOG.md:13-13]().
For details, see [Sandbox, Adversarial Hardening, and Prompt Injection](#3.4).

### RAG Governance
Documents the `agent-rag-governance` package, providing retrieval-time access control and vector store policy enforcement for RAG pipelines [agent-governance-python/agent-rag-governance/pyproject.toml:6-8]().
For details, see [RAG Governance](#3.5).

Sources: [agent-governance-python/agent-os/src/agent_os/__init__.py:1-251](), [agent-governance-python/agent-rag-governance/pyproject.toml:6-36]()

---

# Page: KernelSpace and StatelessKernel

# KernelSpace and StatelessKernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.json](.cspell.json)
- [.github/linters/markdown-link-check.json](.github/linters/markdown-link-check.json)
- [BREAKING_CHANGES.md](BREAKING_CHANGES.md)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/GovernanceClientAndPolicyEvaluationTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/GovernanceClientAndPolicyEvaluationTests.cs)
- [agent-governance-python/agent-os/CHANGELOG.md](agent-governance-python/agent-os/CHANGELOG.md)
- [agent-governance-python/agent-os/docs/api-reference.md](agent-governance-python/agent-os/docs/api-reference.md)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/governance_layer.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/governance_layer.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/mute_agent.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/mute_agent.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_control_plane_fail_closed.py](agent-governance-python/agent-os/modules/control-plane/tests/test_control_plane_fail_closed.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_kernel_space_integration.py](agent-governance-python/agent-os/modules/control-plane/tests/test_kernel_space_integration.py)
- [agent-governance-python/agent-os/src/agent_os/__init__.py](agent-governance-python/agent-os/src/agent_os/__init__.py)
- [agent-governance-python/agent-os/src/agent_os/credential_redactor.py](agent-governance-python/agent-os/src/agent_os/credential_redactor.py)
- [agent-governance-python/agent-os/src/agent_os/event_sink.py](agent-governance-python/agent-os/src/agent_os/event_sink.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/health.py](agent-governance-python/agent-os/src/agent_os/integrations/health.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py](agent-governance-python/agent-os/src/agent_os/mcp_gateway.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_message_signer.py](agent-governance-python/agent-os/src/agent_os/mcp_message_signer.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_protocols.py](agent-governance-python/agent-os/src/agent_os/mcp_protocols.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_response_scanner.py](agent-governance-python/agent-os/src/agent_os/mcp_response_scanner.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_session_auth.py](agent-governance-python/agent-os/src/agent_os/mcp_session_auth.py)
- [agent-governance-python/agent-os/src/agent_os/memory_guard.py](agent-governance-python/agent-os/src/agent_os/memory_guard.py)
- [agent-governance-python/agent-os/src/agent_os/server/app.py](agent-governance-python/agent-os/src/agent_os/server/app.py)
- [agent-governance-python/agent-os/src/agent_os/server/models.py](agent-governance-python/agent-os/src/agent_os/server/models.py)
- [agent-governance-python/agent-os/tests/test_core_features.py](agent-governance-python/agent-os/tests/test_core_features.py)
- [agent-governance-python/agent-os/tests/test_credential_redactor.py](agent-governance-python/agent-os/tests/test_credential_redactor.py)
- [agent-governance-python/agent-os/tests/test_e2e_governance_pipeline.py](agent-governance-python/agent-os/tests/test_e2e_governance_pipeline.py)
- [agent-governance-python/agent-os/tests/test_event_sink.py](agent-governance-python/agent-os/tests/test_event_sink.py)
- [agent-governance-python/agent-os/tests/test_maf_adapter.py](agent-governance-python/agent-os/tests/test_maf_adapter.py)
- [agent-governance-python/agent-os/tests/test_mcp_gateway.py](agent-governance-python/agent-os/tests/test_mcp_gateway.py)
- [agent-governance-python/agent-os/tests/test_mcp_pii_and_response_gateway.py](agent-governance-python/agent-os/tests/test_mcp_pii_and_response_gateway.py)
- [agent-governance-python/agent-os/tests/test_mcp_response_scanner.py](agent-governance-python/agent-os/tests/test_mcp_response_scanner.py)
- [agent-governance-python/agent-os/tests/test_mcp_session_auth.py](agent-governance-python/agent-os/tests/test_mcp_session_auth.py)
- [agent-governance-python/agent-os/tests/test_server.py](agent-governance-python/agent-os/tests/test_server.py)
- [docs/compliance/mcp-owasp-top10-mapping.md](docs/compliance/mcp-owasp-top10-mapping.md)
- [docs/conformance.md](docs/conformance.md)
- [docs/security/audits/2026-07-02-agent-os-credential-redaction.md](docs/security/audits/2026-07-02-agent-os-credential-redaction.md)
- [docs/tutorials/07-mcp-security-gateway.md](docs/tutorials/07-mcp-security-gateway.md)
- [scripts/ci/no-custom-crypto.sh](scripts/ci/no-custom-crypto.sh)

</details>



The **Agent OS Kernel** serves as the central policy enforcement point and runtime supervisor for autonomous AI agents. It operates as a deterministic "syscall" layer that intercepts agent actions—such as tool calls, network requests, and inter-agent communication—to ensure they comply with defined governance policies before execution [[agent-governance-python/agent-os/src/agent_os/__init__.py:3-9]]().

The kernel provides POSIX-inspired primitives with a policy violation guarantee through kernel-level enforcement [[agent-governance-python/agent-os/src/agent_os/mute.py:203-213]](). It is designed to be deployed either as a full stateful runtime (`KernelSpace`) or as a lightweight, request-response execution engine (`StatelessKernel`) [[agent-governance-python/agent-os/src/agent_os/stateless.py:233-239]]().

## Kernel Entrypoints and Lifecycle

The kernel is primarily accessed through two patterns: `KernelSpace` (stateful management) and `StatelessKernel` (request-response governance).

### KernelSpace and AgentContext
`KernelSpace` manages the lifecycle of stateful agents. It provides strict isolation between the trusted kernel and untrusted user-space agent code [[agent-governance-python/agent-os/src/agent_os/__init__.py:71-102]]().

*   **Identity Binding:** Every context is tied to a specific agent identity and state [[agent-governance-python/agent-os/src/agent_os/__init__.py:72-83]]().
*   **Resource Isolation:** Each context maintains its own `AgentVFS` mount and `MemoryBackend` [[agent-governance-python/agent-os/src/agent_os/__init__.py:77-84]]().
*   **Fail-Closed Syscalls:** A `KernelSpace` constructed without a policy engine fails closed, denying external syscalls like `SYS_EXEC` (tool execution) [[agent-governance-python/agent-os/src/agent_os/__init__.py:90-92]](). Self-scoped operations like `SYS_EXIT` and VFS reads/writes remain allowed for basic cleanup [[agent-governance-python/agent-os/src/agent_os/__init__.py:77-81]]().

### StatelessKernel
The `StatelessKernel` implements a fully stateless execution architecture compliant with the Model Context Protocol (MCP) specification targeted for June 2026 [[agent-governance-python/agent-os/src/agent_os/stateless.py:232-239]](). It enables horizontal scaling by ensuring no session state is stored in-process; instead, every request carries its own `ExecutionContext` [[agent-governance-python/agent-os/src/agent_os/stateless.py:234-236]]().

**Key Functions:**
*   `stateless_execute()`: A convenience helper for governed tool execution [[agent-governance-python/agent-os/src/agent_os/stateless.py:238-239]]().
*   **Approval Sanitization:** The kernel no longer honors caller-supplied `approved` flags in parameters. Approval must come from a trusted `IntentManager` or an injected `approval_provider` [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:30-41]]().
*   **Fail-Closed Policies:** `StatelessKernel` is deny-by-default for sensitive actions like `file_write` or `send_email` unless an explicit `approval_provider` is configured [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:35-49]]().

### The execute() Lifecycle
The kernel execution lifecycle orchestrates several subsystems to ensure "fail-closed" security. Every action is evaluated against the loaded policy set and recorded in the audit trail.

**The Execution Flow:**
1.  **Input Sanitization:** Parameters are stripped of untrusted approval flags [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:30-34]]().
2.  **Policy Evaluation:** The `PolicyEngine` matches the intent against loaded `PolicyRule` objects [[agent-governance-python/agent-os/src/agent_os/__init__.py:85-86]]().
3.  **Budget Check:** Verification of context windows and resource limits via the `ContextScheduler` [[agent-governance-python/agent-os/src/agent_os/context_budget.py:133-138]]().
4.  **Audit Logging:** Every decision is persisted as a signed `GovernanceEvent` [[agent-governance-python/agent-os/src/agent_os/event_sink.py:100-115]]().

### Lifecycle Sequence Diagram
"Kernel Execution Lifecycle (Code Entity Space)"
```mermaid
sequenceDiagram
    participant A as "agent_os.base_agent.BaseAgent"
    participant K as "agent_os.stateless.StatelessKernel"
    participant S as "agent_os.semantic_policy.SemanticPolicyEngine"
    participant B as "agent_os.context_budget.ContextScheduler"
    participant E as "agent_os.event_sink.GovernanceEventProcessor"

    A->>K: "execute(ExecutionRequest)"
    K->>K: "Strip caller-supplied 'approved' flag"
    K->>S: "evaluate(IntentClassification)"
    alt Policy DENIED
        S-->>K: "PolicyDecision(DENY)"
        K->>E: "on_event(GovernanceEventKind.POLICY_VIOLATION)"
        K-->>A: "ExecutionResult(success=False)"
    else Policy ALLOWED
        S-->>K: "PolicyDecision(ALLOW)"
        K->>B: "ContextScheduler.schedule()"
        B-->>K: "Budget OK"
        K->>E: "on_event(GovernanceEventKind.POLICY_CHECK)"
        K-->>A: "ExecutionResult(success=True)"
    end
```
Sources: [[agent-governance-python/agent-os/src/agent_os/stateless.py:233-243]](), [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:30-34]](), [[agent-governance-python/agent-os/src/agent_os/event_sink.py:52-67]](), [[agent-governance-python/agent-os/src/agent_os/context_budget.py:133-138]](), [[agent-governance-python/agent-os/src/agent_os/semantic_policy.py:225-230]]()

---

## Flight Recorder and Audit Logging

The kernel provides a tamper-evident auditing subsystem that captures every interaction via the `GovernanceEventProcessor` [[agent-governance-python/agent-os/src/agent_os/event_sink.py:100-115]]().

*   **GovernanceEvent:** An immutable envelope (Schema v1) containing timestamp, agent identity, and execution metadata [[agent-governance-python/agent-os/src/agent_os/event_sink.py:100-133]]().
*   **Tamper-Evident Signing:** Events are exportable as signed CloudEvents 1.0 via `GovernanceEvent.to_cloudevent()` and a `GovernanceEventSigner` (HMAC-SHA256) [[agent-governance-python/agent-os/src/agent_os/event_sink.py:142-167]]().
*   **Accounting Reconciliation:** The `GovernanceEventProcessor` tracks `submitted_count`, `delivered_count`, `failed_count`, and `dropped_count` to ensure no audit events are silently lost [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:15]]().
*   **Redaction:** The `CredentialRedactor` strips secrets from tool responses before they reach audit logs [[docs/compliance/mcp-owasp-top10-mapping.md:42-47]]().
*   **Fail-Closed Health:** The `GovServer` health check (`/health`) reflects actual audit health by probing the injection detector's audit trail [[agent-governance-python/agent-os/src/agent_os/server/app.py:127-133]]().

Sources: [[agent-governance-python/agent-os/src/agent_os/event_sink.py:100-167]](), [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:15-16]](), [[agent-governance-python/agent-os/src/agent_os/server/app.py:127-133]]()

---

## AgentVFS and MCP Gateway

The kernel intercepts I/O and external tool calls through two primary mechanisms:

### AgentVFS (Virtual Filesystem)
The `AgentVFS` provides a POSIX-like file abstraction for agents. It prevents directory traversal attacks by mapping agent-visible paths to isolated backends and enforcing `FileMode` permissions [[agent-governance-python/agent-os/src/agent_os/__init__.py:77-80]]().

### MCP Gateway and Security
The `MCPGateway` acts as a security proxy between MCP clients and servers, enforcing a 5-stage evaluation pipeline: Deny-list, Allow-list, Parameter Sanitization, Rate Limiting, and Human Approval [[docs/tutorials/07-mcp-security-gateway.md:135-148]]().

**Governance Features:**
*   **MCPSecurityScanner:** Static analyzer that inspects tool definitions for hidden instructions, prompt injection, and schema abuse [[docs/tutorials/07-mcp-security-gateway.md:25-27]]().
*   **MCPMessageSigner:** Provides HMAC-SHA256 signing of every tool call and response, with replay protection via the `MCPNonceStore` [[docs/compliance/mcp-owasp-top10-mapping.md:128-133]]().
*   **MCPResponseScanner:** Inspects tool outputs for injection payloads, PII, or credentials before they enter the agent's context [[agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:164-169]]().
*   **CredentialRedactor:** Regex-based masking of API keys, PEM blocks, and cloud credentials [[agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:30]]().

"MCP Tool Interception and Governance"
```mermaid
graph TD
    subgraph "Agent Runtime"
        Agent["agent_os.base_agent.ToolUsingAgent"]
    end

    subgraph "KernelSpace (Governance Layer)"
        Gateway["agent_os.mcp_gateway.MCPGateway"]
        Scanner["agent_os.mcp_security.MCPSecurityScanner"]
        Signer["agent_os.mcp_message_signer.MCPMessageSigner"]
        Redactor["agent_os.credential_redactor.CredentialRedactor"]
    end

    subgraph "External Tool"
        Server["MCP Tool Server"]
    end

    Agent -->|1. call_tool| Gateway
    Gateway -->|2. scan_definition| Scanner
    Gateway -->|3. verify_signature| Signer
    Gateway -->|4. forward_call| Server
    Server -->|5. tool_result| Redactor
    Redactor -->|6. redact_secrets| Gateway
    Gateway -->|7. safe_result| Agent
```
Sources: [[agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:125-149]](), [[docs/tutorials/07-mcp-security-gateway.md:135-148]](), [[agent-governance-python/agent-os/src/agent_os/mcp_message_signer.py:170-174]](), [[agent-governance-python/agent-os/src/agent_os/credential_redactor.py:152]]()

---

## Policy Loading and Configuration

The kernel utilizes specialized engines to load and enforce governance rules across different domains.

| Policy Category | Implementation | Description |
| :--- | :--- | :--- |
| **Access Control** | `SemanticPolicyEngine` | Evaluates intent and category-based rules for agent actions [[agent-governance-python/agent-os/src/agent_os/semantic_policy.py:225-230]](). |
| **Operational** | `ContextScheduler` | Manages `ContextPriority` and token budgets for LLM context windows [[agent-governance-python/agent-os/src/agent_os/context_budget.py:133-138]](). |
| **Security** | `MemoryGuard` | Detects tool poisoning (hidden instructions, destructive shell commands) in memory writes [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:13]](). |
| **Input/Output** | `PromptInjectionDetector` | Identifies adversarial prompts and jailbreak attempts via regex and canary tokens [[agent-governance-python/agent-os/src/agent_os/prompt_injection.py:216-222]](). |
| **Credential** | `CredentialVault` | Injects secrets into tool calls based on `CredentialProfile` and `InjectionContext` [[agent-governance-python/agent-os/src/agent_os/__init__.py:153-169]](). |

Sources: [[agent-governance-python/agent-os/src/agent_os/context_budget.py:133-138]](), [[agent-governance-python/agent-os/src/agent_os/prompt_injection.py:216-222]](), [[agent-governance-python/agent-os/agent-os/CHANGELOG.md:13]](), [[agent-governance-python/agent-os/src/agent_os/__init__.py:153-169]]()

---

# Page: Agent OS Modules (CMVK, CAAS, EMK, SCAK, IATP, Nexus, ATR)

# Agent OS Modules (CMVK, CAAS, EMK, SCAK, IATP, Nexus, ATR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-antigravity-cli/package-lock.json](agent-governance-antigravity-cli/package-lock.json)
- [agent-governance-antigravity-cli/package.json](agent-governance-antigravity-cli/package.json)
- [agent-governance-claude-code/package-lock.json](agent-governance-claude-code/package-lock.json)
- [agent-governance-claude-code/package.json](agent-governance-claude-code/package.json)
- [agent-governance-copilot-cli/package-lock.json](agent-governance-copilot-cli/package-lock.json)
- [agent-governance-copilot-cli/package.json](agent-governance-copilot-cli/package.json)
- [agent-governance-opencode/package-lock.json](agent-governance-opencode/package-lock.json)
- [agent-governance-opencode/package.json](agent-governance-opencode/package.json)
- [agent-governance-opencode/src/index.mjs](agent-governance-opencode/src/index.mjs)
- [agent-governance-opencode/test/plugin.test.mjs](agent-governance-opencode/test/plugin.test.mjs)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json](agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json)
- [agent-governance-python/agent-mesh/packages/mcp-trust-server/pyproject.toml](agent-governance-python/agent-mesh/packages/mcp-trust-server/pyproject.toml)
- [agent-governance-python/agent-mesh/services/api/src/services/audit.ts](agent-governance-python/agent-mesh/services/api/src/services/audit.ts)
- [agent-governance-python/agent-os/modules/amb/pyproject.toml](agent-governance-python/agent-os/modules/amb/pyproject.toml)
- [agent-governance-python/agent-os/modules/atr/pyproject.toml](agent-governance-python/agent-os/modules/atr/pyproject.toml)
- [agent-governance-python/agent-os/modules/caas/pyproject.toml](agent-governance-python/agent-os/modules/caas/pyproject.toml)
- [agent-governance-python/agent-os/modules/caas/requirements.txt](agent-governance-python/agent-os/modules/caas/requirements.txt)
- [agent-governance-python/agent-os/modules/cmvk/pyproject.toml](agent-governance-python/agent-os/modules/cmvk/pyproject.toml)
- [agent-governance-python/agent-os/modules/control-plane/pyproject.toml](agent-governance-python/agent-os/modules/control-plane/pyproject.toml)
- [agent-governance-python/agent-os/modules/emk/pyproject.toml](agent-governance-python/agent-os/modules/emk/pyproject.toml)
- [agent-governance-python/agent-os/modules/iatp/pyproject.toml](agent-governance-python/agent-os/modules/iatp/pyproject.toml)
- [agent-governance-python/agent-os/modules/mcp-kernel-server/pyproject.toml](agent-governance-python/agent-os/modules/mcp-kernel-server/pyproject.toml)
- [agent-governance-python/agent-os/modules/nexus/client.py](agent-governance-python/agent-os/modules/nexus/client.py)
- [agent-governance-python/agent-os/modules/nexus/escrow.py](agent-governance-python/agent-os/modules/nexus/escrow.py)
- [agent-governance-python/agent-os/modules/nexus/pyproject.toml](agent-governance-python/agent-os/modules/nexus/pyproject.toml)
- [agent-governance-python/agent-os/modules/observability/pyproject.toml](agent-governance-python/agent-os/modules/observability/pyproject.toml)
- [agent-governance-python/agent-os/tests/test_detection_module_wiring.py](agent-governance-python/agent-os/tests/test_detection_module_wiring.py)
- [agent-governance-python/agent-sandbox/README.md](agent-governance-python/agent-sandbox/README.md)
- [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox](agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox)
- [agent-governance-python/agent-sandbox/docker/agt-deny-shim.py](agent-governance-python/agent-sandbox/docker/agt-deny-shim.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/code_scanner.py](agent-governance-python/agent-sandbox/src/agent_sandbox/code_scanner.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/state.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/state.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py)
- [agent-governance-python/agent-sandbox/tests/test_azure_sandbox.py](agent-governance-python/agent-sandbox/tests/test_azure_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_azure_sandbox_integration.py](agent-governance-python/agent-sandbox/tests/test_azure_sandbox_integration.py)
- [agent-governance-python/agent-sandbox/tests/test_code_scanner.py](agent-governance-python/agent-sandbox/tests/test_code_scanner.py)
- [agent-governance-python/agent-sandbox/tests/test_deny_shim.py](agent-governance-python/agent-sandbox/tests/test_deny_shim.py)
- [agent-governance-python/agent-sandbox/tests/test_docker_sandbox.py](agent-governance-python/agent-sandbox/tests/test_docker_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_hyperlight_integration.py](agent-governance-python/agent-sandbox/tests/test_hyperlight_integration.py)
- [agent-governance-python/agent-sandbox/tests/test_hyperlight_sandbox.py](agent-governance-python/agent-sandbox/tests/test_hyperlight_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_ring_enforcement_wiring.py](agent-governance-python/agent-sandbox/tests/test_ring_enforcement_wiring.py)
- [agent-governance-python/agentmesh-integrations/adk-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/adk-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/agentmesh-avp/pyproject.toml](agent-governance-python/agentmesh-integrations/agentmesh-avp/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/mcp-receipt-governed/pyproject.toml](agent-governance-python/agentmesh-integrations/mcp-receipt-governed/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/nostr-wot/pyproject.toml](agent-governance-python/agentmesh-integrations/nostr-wot/pyproject.toml)
- [docs/dependency-audits/2026-06-12-caas-pypdf-6.12.0.md](docs/dependency-audits/2026-06-12-caas-pypdf-6.12.0.md)
- [docs/proposals/azure-aca-sandbox.md](docs/proposals/azure-aca-sandbox.md)

</details>



This page documents the internal kernel modules of the Agent OS. These modules provide the fundamental intelligence, memory, verification, and discovery primitives required for governed agent execution. They are organized into a layered architecture where lower-level mathematical primitives (Layer 1) support higher-level framework and intelligence services (Layers 3-4) [agent-governance-python/agent-os/modules/control-plane/pyproject.toml:8-8]().

## 1. CMVK: Cryptographic Message Verification Kit
The **CMVK** (Layer 1) is a mathematical drift detection library. It is designed as a "primitive" with minimal dependencies, focusing on calculating hallucination and drift scores between agent outputs using statistical methods [agent-governance-python/agent-os/modules/cmvk/pyproject.toml:8-8]().

*   **Role**: Provides mathematical verification of agent outputs to detect deviations from expected policy or ground truth.
*   **Implementation**: Relies strictly on `numpy` and optionally `scipy` for deterministic calculations [agent-governance-python/agent-os/modules/cmvk/pyproject.toml:41-42]().
*   **Key Interface**: The `ConsensusVerifier` enables multi-model agreement checks (e.g., GPT-4 vs Claude-3) to ensure response integrity.

**Sources:** [agent-governance-python/agent-os/modules/cmvk/pyproject.toml:1-40]()

---

## 2. CAAS: Context-as-a-Service
**CAAS** is a logic-only library for routing context and managing RAG (Retrieval-Augmented Generation) fallacies. It acts as a Layer 1 primitive for document ingestion and context window management, designed to be stateless and free of agent dependencies [agent-governance-python/agent-os/modules/caas/pyproject.toml:8-8]().

### Data Flow: Document to Context
1.  **Ingestion**: Documents are processed via `StructureParser` which handles PDF and HTML formats using `pypdf` and `beautifulsoup4` [agent-governance-python/agent-os/modules/caas/pyproject.toml:41-42]().
2.  **Enrichment**: Metadata and semantic markers are added to the ingested stream.
3.  **Verification**: Evaluates the relevance and factual alignment to detect RAG fallacies.
4.  **Gateway**: Ensures that context is only served to agents with appropriate trust levels.

| Component | Function |
| :--- | :--- |
| `ContextTriad` | Manages the relationship between Query, Context, and Response |
| `StructureParser` | Handles PDF/HTML ingestion (via `pypdf`, `beautifulsoup4`) [agent-governance-python/agent-os/modules/caas/pyproject.toml:41-42]() |
| `tiktoken` | Token-based budget enforcement for context windows [agent-governance-python/agent-os/modules/caas/pyproject.toml:45-45]() |

**Note on Security**: The `pypdf` dependency is pinned to version `6.13.3` to mitigate DoS and infinite-loop vulnerabilities [agent-governance-python/agent-os/modules/caas/requirements.txt:4-4]().

**Sources:** [agent-governance-python/agent-os/modules/caas/pyproject.toml:1-80](), [agent-governance-python/agent-os/modules/caas/requirements.txt:1-11]()

---

## 3. EMK: Episodic Memory Kernel
The **EMK** provides a mutable ledger of agent experiences. It supports causal reasoning and "sleep-cycle" memory compression to manage long-term agent state without context window overflow [agent-governance-python/agent-os/modules/emk/pyproject.toml:8-8]().

### Core Entities
*   **Episode**: The primary data unit, containing goals, actions, results, and reflections.
*   **MemoryCompressor**: Implements logic to summarize 1000+ episodes into concise semantic rules.
*   **FileAdapter**: Provides JSONL-based local storage for episodes.

### Memory Storage Adapters
*   `ChromaDBAdapter`: Vector-based semantic search for episodes [agent-governance-python/agent-os/modules/emk/pyproject.toml:45-47]().
*   `HuggingFace`: Utilities for offloading experience datasets via `huggingface_hub` [agent-governance-python/agent-os/modules/emk/pyproject.toml:48-50]().

**Sources:** [agent-governance-python/agent-os/modules/emk/pyproject.toml:1-89]()

---

## 4. SCAK: Self-Correcting Agent Kernel
**SCAK** is a Layer 4 intelligence module that extends the control plane. It monitors agent execution and applies "nudges" or "patches" when an agent deviates from its intended goal or policy. It implements the `KernelInterface` defined in the control plane [agent-governance-python/agent-os/modules/control-plane/pyproject.toml:103-105]().

### SCAK Execution Pipeline
This diagram maps the self-correction lifecycle to the logical components within the `agent_kernel` package.

```mermaid
graph TD
    subgraph "SCAK_Core_Loop"
        "AgentAction"["Agent_Action"] --> "Detector"["detector.py:Detector"]
        "Detector" --> "Eval"{"Violation_Detected?"}
        "Eval" -- "Yes" --> "Analyzer"["analyzer.py:Analyzer"]
        "Analyzer" --> "OutcomeAnalyzer"["outcome_analyzer.py:OutcomeAnalyzer"]
        "OutcomeAnalyzer" --> "Patcher"["patcher.py:Patcher"]
        "Patcher" --> "Nudge"["nudge_mechanism.py:NudgeMechanism"]
        "Nudge" --> "AgentAction"
        "Eval" -- "No" --> "Auditor"["completeness_auditor.py:CompletenessAuditor"]
    end

    subgraph "State_Management"
        "Analyzer" --> "MemManager"["memory_manager.py:MemoryManager"]
        "Patcher" --> "SemanticPurge"["semantic_purge.py:SemanticPurge"]
    end
```

**Sources:** [agent-governance-python/agent-os/modules/control-plane/pyproject.toml:103-106]()

---

## 5. IATP: Identity and Access Trust Protocol
**IATP** (Identity and Access Trust Protocol) is the Layer 2 protocol responsible for message security and inter-agent identity verification [agent-governance-python/agent-os/modules/iatp/pyproject.toml:8-8](). It acts as a sidecar architecture with typed IPC pipes to prevent cascading hallucinations.

### Protocol Characteristics
*   **SLA**: The IATP handshake is designed to complete within **200ms**.
*   **Identity Management**: Relies on `agentmesh-primitives` for core identity logic [agent-governance-python/agent-os/modules/iatp/pyproject.toml:54-54]().
*   **Transport**: Uses `fastapi` and `httpx` for secure sidecar communication [agent-governance-python/agent-os/modules/iatp/pyproject.toml:49-52]().
*   **CLI**: Provides an `iatp` command-line entrypoint for protocol management [agent-governance-python/agent-os/modules/iatp/pyproject.toml:89-89]().

```mermaid
graph TD
    subgraph "IATP_Identity_Verification"
        "Token"["JWT_Token"] --> "Parser"["iatp.security:TokenParser"]
        "Parser" --> "Resolver"["iatp.sidecar:JWKSResolver"]
        "Resolver" --> "Cache"{"JWKS_Cached?"}
        "Cache" -- "No" --> "Fetcher"["httpx.AsyncClient.get(jwks_url)"]
        "Fetcher" --> "Validator"["iatp.security:SignatureValidator"]
        "Cache" -- "Yes" --> "Validator"
        "Validator" --> "Identity"["iatp.models:AgentIdentity"]
    end
```

**Sources:** [agent-governance-python/agent-os/modules/iatp/pyproject.toml:1-94]()

---

## 6. Nexus Trust Exchange (Nexus)
**Nexus** acts as the control plane's registry and reputation system. It manages the lifecycle of agent identities and their associated trust scores across a distributed mesh [agent-governance-python/agent-os/modules/nexus/pyproject.toml:8-8]().

### Cryptography and Signing
Nexus utilizes Ed25519 for signature generation and verification.
*   **Dependencies**: Relies on the `cryptography` package and the `iatp` protocol for secure communication [agent-governance-python/agent-os/modules/nexus/pyproject.toml:28-29]().
*   **Data Models**: Uses `pydantic` for structured manifest and message validation [agent-governance-python/agent-os/modules/nexus/pyproject.toml:24-24]().

### Nexus Control Plane Entities
The Nexus system provides a registry and communication board for AI agents.

```mermaid
graph LR
    subgraph "Nexus_Internal_Entities"
        "Registry"["nexus.registry:AgentRegistry"]
        "Reputation"["nexus.reputation:ReputationEngine"]
        "Escrow"["nexus.escrow:EscrowManager"]
        "Arbiter"["nexus.arbiter:Arbiter"]
        "DMZ"["nexus.dmz:DMZProtocol"]
    end

    subgraph "External_Interface"
        "NexusClient"["nexus.client:NexusClient"]
    end

    "NexusClient" -- "register()" --> "Registry"
    "NexusClient" -- "verify_peer()" --> "Registry"
    "NexusClient" -- "sync_reputation()" --> "Reputation"
    "NexusClient" -- "submit_proof_of_outcome()" --> "Escrow"
    "NexusClient" -- "request_arbitration()" --> "Arbiter"
    "NexusClient" -- "transfer_data_dmz()" --> "DMZ"

    "Registry" -- "get_agent_manifest()" --> "Reputation"
    "Reputation" -- "update_score()" --> "Registry"
    "Escrow" -- "release_funds()" --> "Registry"
    "Arbiter" -- "resolve_dispute()" --> "Reputation"
```

**Sources:** [agent-governance-python/agent-os/modules/nexus/pyproject.toml:1-37](), [agent-governance-python/agent-os/modules/nexus/client.py:1-50](), [agent-governance-python/agent-os/modules/nexus/escrow.py:1-30]()

---

## 7. ATR: Agent Tool Registry
The **ATR** (Agent Tool Registry) provides decentralized discovery and security-hardened execution for agentic tools [agent-governance-python/agent-os/modules/atr/pyproject.toml:8-8]().

### Security and Sandboxing
*   **Isolation**: Supports sandboxed execution via `docker` to prevent host compromise [agent-governance-python/agent-os/modules/atr/pyproject.toml:46-48]().
*   **Validation**: Uses `pydantic` for strict tool schema enforcement [agent-governance-python/agent-os/modules/atr/pyproject.toml:42-42]().
*   **CLI**: Includes an `atr` CLI for registry interaction and tool management [agent-governance-python/agent-os/modules/atr/pyproject.toml:78-78]().

### Sandboxed Execution Backends
The toolkit provides multiple backends for sandboxed tool execution through the `SandboxProvider` ABC [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:37-45]().

| Provider | Mechanism | Use Case |
| :--- | :--- | :--- |
| `DockerSandboxProvider` | Hardened OCI containers [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:188-190]() | Local development, CI/CD |
| `HyperLightSandboxProvider` | KVM/mshv Micro-VMs [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py:5-10]() | Sub-ms cold starts, per-call isolation |
| `ACASandboxProvider` | Azure Container Apps [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py:10-15]() | Managed production multi-tenancy |
| `NonoSandboxProvider` | OS-native kernel sandbox [agent-governance-python/agent-sandbox/README.md:18-18]() | Linux/macOS Landlock/Seatbelt |

### Docker Sandbox Hardening
The `DockerSandboxProvider` implements multi-layer defense for tool execution:
1.  **Capability Drop**: All Linux capabilities are dropped (`--cap-drop=ALL`) [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:6-7]().
2.  **Privilege Blocking**: `no-new-privileges` is enforced [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:6-7]().
3.  **Minimal PATH**: The `Dockerfile.sandbox` pins `PATH` to `/usr/local/sandbox-bin` containing only allowed binaries like `python3` and `ls` [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox:26-35]().
4.  **Deny Shim**: Prohibited network tools (e.g., `curl`, `ssh`) are replaced by `agt-deny-shim.py` which logs attempted violations to `stderr` [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox:82-105]().

```mermaid
graph TD
    subgraph "Docker_Sandbox_Execution"
        "Provider"["DockerSandboxProvider.execute_code()"] --> "Scanner"["code_scanner.py:enforce_no_subprocess_execution"]
        "Scanner" --> "DockerAPI"["Docker_Daemon.containers.run()"]
        "DockerAPI" --> "Container"["Hardened_Container"]
        
        subgraph "Container_Runtime_Defenses"
            "Container" -- "PATH_Isolation" --> "SandboxBin"["/usr/local/sandbox-bin"]
            "Container" -- "Deny_Shim" --> "DenyShim"["agt-deny-shim.py"]
            "Container" -- "Kernel_Security" --> "SecOpts"["no-new-privileges, cap-drop"]
        end
        
        "DenyShim" -- "Violation_Log" --> "Result"["SandboxResult.stderr"]
        "SandboxBin" -- "Stdout" --> "Result"["SandboxResult.stdout"]
    end
```

**Sources:** [agent-governance-python/agent-os/modules/atr/pyproject.toml:1-81](), [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:1-205](), [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox:1-118](), [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:1-50]()

---

# Page: Control Plane and Agent Lifecycle

# Control Plane and Agent Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BREAKING_CHANGES.md](BREAKING_CHANGES.md)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/GovernanceClientAndPolicyEvaluationTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/GovernanceClientAndPolicyEvaluationTests.cs)
- [agent-governance-python/agent-hypervisor/README.md](agent-governance-python/agent-hypervisor/README.md)
- [agent-governance-python/agent-hypervisor/docs/api-reference.md](agent-governance-python/agent-hypervisor/docs/api-reference.md)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/_shadow_impl.py](agent-governance-python/agent-mesh/src/agentmesh/governance/_shadow_impl.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py](agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py)
- [agent-governance-python/agent-mesh/tests/test_external_jwks.py](agent-governance-python/agent-mesh/tests/test_external_jwks.py)
- [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py](agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/a2a_adapter.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/a2a_adapter.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/governance_layer.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/governance_layer.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/mute_agent.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/mute_agent.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_control_plane_fail_closed.py](agent-governance-python/agent-os/modules/control-plane/tests/test_control_plane_fail_closed.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_kernel_space_integration.py](agent-governance-python/agent-os/modules/control-plane/tests/test_kernel_space_integration.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_policy_engine_url_validation.py](agent-governance-python/agent-os/modules/control-plane/tests/test_policy_engine_url_validation.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py](agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py)
- [agent-governance-python/agent-os/modules/emk/emk/store.py](agent-governance-python/agent-os/modules/emk/emk/store.py)
- [agent-governance-python/agent-os/modules/emk/tests/test_chroma_adapter.py](agent-governance-python/agent-os/modules/emk/tests/test_chroma_adapter.py)
- [agent-governance-python/agent-os/modules/iatp/README.md](agent-governance-python/agent-os/modules/iatp/README.md)
- [agent-governance-python/agent-os/modules/iatp/iatp/attestation.py](agent-governance-python/agent-os/modules/iatp/iatp/attestation.py)
- [agent-governance-python/agent-os/modules/iatp/iatp/tests/test_ed25519_attestation.py](agent-governance-python/agent-os/modules/iatp/iatp/tests/test_ed25519_attestation.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/escalation.py](agent-governance-python/agent-os/src/agent_os/integrations/escalation.py)
- [agent-governance-python/agent-os/tests/test_e2e_governance_pipeline.py](agent-governance-python/agent-os/tests/test_e2e_governance_pipeline.py)
- [agent-governance-python/agent-os/tests/test_escalation.py](agent-governance-python/agent-os/tests/test_escalation.py)
- [agent-governance-python/agent-os/tests/test_http_client_url_validation.py](agent-governance-python/agent-os/tests/test_http_client_url_validation.py)
- [agent-governance-python/agent-os/tests/test_maf_adapter.py](agent-governance-python/agent-os/tests/test_maf_adapter.py)
- [agent-governance-python/agent-os/tests/test_security_hardening.py](agent-governance-python/agent-os/tests/test_security_hardening.py)
- [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md](docs/adr/0007-external-jwks-federation-for-cross-org-identity.md)
- [docs/adr/0008-cross-org-policy-federation.md](docs/adr/0008-cross-org-policy-federation.md)

</details>



The Agent Control Plane (`agent-control-plane`) represents **Layer 3: The Framework** of the Agent OS architecture. It serves as a deterministic kernel for zero-violation governance, managing the lifecycle of agents through POSIX-style signals, a Virtual File System (VFS), and strict kernel/user space separation. It bridges low-level primitives like mathematical verification and identity protocols to high-level orchestration, ensuring that agentic AI systems operate within defined operational boundaries.
Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:1-33](), [agent-governance-python/agent-hypervisor/README.md:32-39]()

## Core Architecture: KernelSpace and Governance Layer

The control plane is anchored by `KernelSpace`, which acts as the supervisor for agent execution. It manages `KernelState` and intercepts `SyscallRequest` calls to enforce policy before they reach the underlying OS or tools.

### Protection Rings and Syscalls
`KernelSpace` implements a protection model inspired by x86 architecture, categorizing execution into four rings:
*   **RING_0_KERNEL**: Most privileged; handles policy, audit, and signals.
*   **RING_1_DRIVERS**: Backend drivers, including VFS backends and tool executors.
*   **RING_2_SERVICES**: System services like monitoring and health checks.
*   **RING_3_USER**: Least privileged; where untrusted agent code resides.

All agent actions are mediated via `SyscallType` enums, such as `SYS_EXEC` (tool execution), `SYS_FORK` (agent spawning), and `SYS_READ/WRITE` (VFS operations).
Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:55-108]()

### Agent Lifecycle States
The `KernelState` manages the progression of an agent through its operational lifecycle:
*   **BOOTING**: Initial setup and resource allocation.
*   **RUNNING**: Active execution within the sandbox.
*   **DEGRADED**: State where some non-critical components have failed.
*   **PANIC**: Unrecoverable error state, often triggered by policy violations.
*   **SHUTDOWN**: Final state after `SYS_EXIT` or a `kill_agent` signal.

Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:145-151](), [agent-governance-python/agent-hypervisor/README.md:170-171]()

### Control Plane Data Flow
The following diagram illustrates how an agent interacts with the `KernelSpace` and its internal components to evaluate permissions and maintain operational boundaries.

**KernelSpace and Syscall Interception**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "AI_Agent"["AI Agent / Service"]
        "Security_Policy"["Security Policy (YAML/Rego)"]
    end

    subgraph "Code Entity Space: agent_control_plane"
        "KS"["kernel_space.py: KernelSpace"]
        "GL"["governance_layer.py: GovernanceLayer"]
        "PE"["policy_engine.py: PolicyEngine"]
        "VFS"["vfs.py: AgentVFS"]
    end

    "AI_Agent" -->|SyscallRequest| "KS"
    "KS" -->|check_alignment| "GL"
    "GL" -->|evaluate| "PE"
    "KS" -->|Local File Ops| "VFS"
    "Security_Policy" -->|Load| "PE"
    "KS" -->|SyscallResult| "AI_Agent"
```
Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:177-200](), [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/governance_layer.py:96-128](), [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:53-83]()

## Governance and Operational Boundaries

### Fail-Closed Semantics
The control plane is strictly **fail-closed**. Key hardening measures include:
*   **Kernel Hardening**: A `KernelSpace` without a `PolicyEngine` denies all external syscalls (e.g., `SYS_EXEC`, IPC) by default. Only self-scoped syscalls like `SYS_EXIT` and private `VFS` operations remain allowed.
*   **Governance Integrity**: If an `AlignmentRule` validator raises an exception, `GovernanceLayer.check_alignment` records a `validator_error` and returns `aligned=False`.
*   **Standardized Deny**: Across Python, .NET, and TypeScript, an empty policy set or omitted default action results in a `DENY` decision.

Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:201-206](), [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/governance_layer.py:202-220](), [BREAKING_CHANGES.md:67-75](), [BREAKING_CHANGES.md:103-116](), [BREAKING_CHANGES.md:148-155]()

### Mute Agent and Capability Validation
The `mute_agent` module implements the "Scale by Subtraction" philosophy. It uses `MuteAgentValidator` to ensure agents fail fast with `NULL` responses for out-of-scope requests.
*   **Shape Independence**: Validation strength is identical whether a request is an `ExecutionRequest` object or a raw dictionary.
*   **Strict Mode**: When `strict_mode=True`, any action not explicitly defined in the `AgentCapability` list is rejected.

Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/mute_agent.py:5-29](), [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/mute_agent.py:149-169](), [BREAKING_CHANGES.md:23-38]()

### Cross-Organization Federation
The control plane supports cross-org identity and policy federation:
*   **Identity**: Uses `ExternalJWKSProvider` to verify agents via `did:web` and DNS-anchored JWKS endpoints (`/.well-known/jwks.json`).
*   **Policy**: Implements **Intersection Semantics** where an invocation is permitted only if both the agent-side (Org X) and tool-side (Org Y) policies allow it.
*   **Evidence**: Uses content-hash-chained attestations to prove causal ordering of events across organizational boundaries.

Sources: [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:43-55](), [docs/adr/0008-cross-org-policy-federation.md:67-84](), [docs/adr/0008-cross-org-policy-federation.md:141-155](), [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py:21-27]()

## Flight Recorder and Audit Trails
Every syscall and policy decision is logged to the `FlightRecorder`.
*   **Forensic Audit**: Uses a SQLite backend to store a tamper-evident record of all agent actions.
*   **Metrics**: `KernelMetrics` tracks `syscall_count`, `policy_violations`, and `agent_crashes` for SRE observability.

Sources: [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:154-175](), [agent-governance-python/agent-os/modules/control-plane/tests/test_kernel_space_integration.py:191-200]()

## Execution Rings and Hypervisor
For multi-agent environments, the `Hypervisor` manages isolated sessions and assigns agents to rings based on trust scores.

| Ring | Level | Criteria | Code Symbol |
| :--- | :--- | :--- | :--- |
| **Ring 0** | Root | Reserved for Hypervisor core. | `ExecutionRing.RING_0` |
| **Ring 1** | Privileged | Trust Score > 0.95 + Consensus. | `ExecutionRing.RING_1_PRIVILEGED` |
| **Ring 2** | Standard | Trust Score > 0.60. | `ExecutionRing.RING_2_STANDARD` |
| **Ring 3** | Sandbox | Default for untrusted agents. | `ExecutionRing.RING_3_SANDBOX` |

Sources: [agent-governance-python/agent-hypervisor/README.md:118-122](), [agent-governance-python/agent-hypervisor/README.md:133-143](), [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/kernel_space.py:55-68]()

### Cross-Org Identity Verification
```mermaid
graph TD
    subgraph "Code Entity Space: agentmesh"
        "TH"["identity.TrustHandshake"]
        "IPC"["identity.IdentityProviderChain"]
        "LR"["identity.LocalRegistry"]
        "EJW"["identity.external_jwks.ExternalJWKSProvider"]
    end

    "TH" -->|verify_peer| "IPC"
    "IPC" -->|1. Resolve| "LR"
    "IPC" -->|2. Resolve| "EJW"
    "EJW" -->|Fetch JWKS| "DNS"["/.well-known/jwks.json"]
```
Sources: [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:43-51](), [agent-governance-python/agent-mesh/tests/test_external_jwks.py:21-27]()

---

# Page: Sandbox, Adversarial Hardening, and Prompt Injection

# Sandbox, Adversarial Hardening, and Prompt Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell-repo-terms.txt](.cspell-repo-terms.txt)
- [agent-governance-python/agent-compliance/docs/submissions/adversa-mcp-security-submission.md](agent-governance-python/agent-compliance/docs/submissions/adversa-mcp-security-submission.md)
- [agent-governance-python/agent-mesh/services/api/src/services/audit.ts](agent-governance-python/agent-mesh/services/api/src/services/audit.ts)
- [agent-governance-python/agent-mesh/tests/test_step_receipt_to_audit_chain.py](agent-governance-python/agent-mesh/tests/test_step_receipt_to_audit_chain.py)
- [agent-governance-python/agent-os/modules/nexus/client.py](agent-governance-python/agent-os/modules/nexus/client.py)
- [agent-governance-python/agent-os/modules/nexus/escrow.py](agent-governance-python/agent-os/modules/nexus/escrow.py)
- [agent-governance-python/agent-os/src/agent_os/cli/mcp_scan.py](agent-governance-python/agent-os/src/agent_os/cli/mcp_scan.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_security.py](agent-governance-python/agent-os/src/agent_os/mcp_security.py)
- [agent-governance-python/agent-os/src/agent_os/prompt_injection.py](agent-governance-python/agent-os/src/agent_os/prompt_injection.py)
- [agent-governance-python/agent-os/tests/test_allowlist_bypass_fix.py](agent-governance-python/agent-os/tests/test_allowlist_bypass_fix.py)
- [agent-governance-python/agent-os/tests/test_detection_module_wiring.py](agent-governance-python/agent-os/tests/test_detection_module_wiring.py)
- [agent-governance-python/agent-os/tests/test_mcp_scan_cli.py](agent-governance-python/agent-os/tests/test_mcp_scan_cli.py)
- [agent-governance-python/agent-os/tests/test_mcp_security.py](agent-governance-python/agent-os/tests/test_mcp_security.py)
- [agent-governance-python/agent-os/tests/test_policy_sandbox_fields.py](agent-governance-python/agent-os/tests/test_policy_sandbox_fields.py)
- [agent-governance-python/agent-os/tests/test_prompt_injection.py](agent-governance-python/agent-os/tests/test_prompt_injection.py)
- [agent-governance-python/agent-sandbox/README.md](agent-governance-python/agent-sandbox/README.md)
- [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox](agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox)
- [agent-governance-python/agent-sandbox/docker/agt-deny-shim.py](agent-governance-python/agent-sandbox/docker/agt-deny-shim.py)
- [agent-governance-python/agent-sandbox/pyproject.toml](agent-governance-python/agent-sandbox/pyproject.toml)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/code_scanner.py](agent-governance-python/agent-sandbox/src/agent_sandbox/code_scanner.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/state.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/state.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py)
- [agent-governance-python/agent-sandbox/tests/test_azure_sandbox.py](agent-governance-python/agent-sandbox/tests/test_azure_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_azure_sandbox_integration.py](agent-governance-python/agent-sandbox/tests/test_azure_sandbox_integration.py)
- [agent-governance-python/agent-sandbox/tests/test_code_scanner.py](agent-governance-python/agent-sandbox/tests/test_code_scanner.py)
- [agent-governance-python/agent-sandbox/tests/test_deny_shim.py](agent-governance-python/agent-sandbox/tests/test_deny_shim.py)
- [agent-governance-python/agent-sandbox/tests/test_docker_sandbox.py](agent-governance-python/agent-sandbox/tests/test_docker_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_hyperlight_integration.py](agent-governance-python/agent-sandbox/tests/test_hyperlight_integration.py)
- [agent-governance-python/agent-sandbox/tests/test_hyperlight_sandbox.py](agent-governance-python/agent-sandbox/tests/test_hyperlight_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_ring_enforcement_wiring.py](agent-governance-python/agent-sandbox/tests/test_ring_enforcement_wiring.py)
- [agent-governance-rust/agentmesh/README.md](agent-governance-rust/agentmesh/README.md)
- [agent-governance-rust/agentmesh/src/prompt_injection.rs](agent-governance-rust/agentmesh/src/prompt_injection.rs)
- [agent-governance-rust/agentmesh/tests/prompt_injection.rs](agent-governance-rust/agentmesh/tests/prompt_injection.rs)
- [docs/adr/0031-optional-embedding-detection-backend.md](docs/adr/0031-optional-embedding-detection-backend.md)
- [docs/proposals/AZURE-SANDBOX-ISOLATION-DESIGN.md](docs/proposals/AZURE-SANDBOX-ISOLATION-DESIGN.md)
- [docs/proposals/DOCKER-SANDBOX-ISOLATION-DESIGN.md](docs/proposals/DOCKER-SANDBOX-ISOLATION-DESIGN.md)
- [docs/proposals/HYPERLIGHT-SANDBOX-ISOLATION-DESIGN.md](docs/proposals/HYPERLIGHT-SANDBOX-ISOLATION-DESIGN.md)
- [docs/proposals/azure-aca-sandbox.md](docs/proposals/azure-aca-sandbox.md)
- [scripts/check_dependency_confusion.py](scripts/check_dependency_confusion.py)

</details>



This section details the multi-layered security mechanisms integrated into the Agent OS kernel and its supporting packages to defend against **OWASP Agentic Top 10** threats such as prompt injection, sandbox escapes, memory poisoning, and tool misuse. The kernel combines hardened sandboxing, adversarial detection, static security analysis, and trust gating to enforce safe execution of AI agent code and tooling interactions.

---

## Execution Sandboxing

To mitigate **Unexpected Code Execution (ASI-05)** and **Tool Misuse (ASI-02)**, the kernel enforces strict sandboxing of any code or commands executed on behalf of AI agents.

### SandboxProvider Interface

The `SandboxProvider` abstract base class defines a consistent backend-agnostic API for sandbox lifecycle and execution management [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:30-45]().

- `create_session(agent_id, policy, config)`: Provisions a sandbox environment with optional policy-driven constraints [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:190-192]().
- `execute_code(agent_id, session_id, code)`: Evaluates policy allow/deny, then runs code inside an existing session and returns an `ExecutionHandle` [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:194-198]().
- `destroy_session(agent_id, session_id)`: Tears down the sandbox and releases resources [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:200-201]().

### Concrete Implementations

| Provider | Isolation Primitive | Best For | Extra |
| :--- | :--- | :--- | :--- |
| `DockerSandboxProvider` | Hardened OCI container (runc/gVisor) | Local dev, CI, self-hosted runners | `agt-sandbox[docker]` [agent-governance-python/agent-sandbox/README.md:14-14]() |
| `HyperLightSandboxProvider` | KVM / mshv / WHP micro-VM | Sub-millisecond cold start, per-call VM isolation | `agt-sandbox[hyperlight]` [agent-governance-python/agent-sandbox/README.md:15-15]() |
| `ACASandboxProvider` | Azure Container Apps sandbox | Production, multi-tenant, managed infra | `agt-sandbox[azure]` [agent-governance-python/agent-sandbox/README.md:16-16]() |
| `MxcSandboxProvider` | OS-native (bubblewrap/AppContainer) | No-daemon environments, CI and laptops | Native MXC binary [agent-governance-python/agent-sandbox/README.md:17-17]() |
| `NonoSandboxProvider` | Kernel-native (Landlock/Seatbelt) | Pure-Python install, Linux/macOS only | `agt-sandbox[nono]` [agent-governance-python/agent-sandbox/README.md:18-18]() |

#### Docker Sandbox Provider
Runs each agent session in a hardened Docker container [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:5-11](). Containers are hardened by default: all Linux capabilities are dropped (`--cap-drop=ALL`), `no-new-privileges` is set, and a `pids_limit=128` is often applied [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:5-8](). It uses `_sanitize_env_vars` to block dangerous environment variables like `LD_PRELOAD`, `PYTHONPATH`, and `NODE_OPTIONS` [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:23-26](). The `Dockerfile.sandbox` provides a minimal-PATH variant that strips the execute bit off infra CLIs (e.g., `curl`, `ssh`, `kubectl`) and replaces them with a logging denial shim `agt-deny-shim.py` [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox:10-18](), [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox:82-105]().

#### Hyperlight Sandbox Provider
Implements hardware-level isolation using KVM, mshv, or WHP micro-VMs via the `hyperlight-sandbox` runtime [agent-governance-python/agent-sandbox/README.md:138-144](). Because the underlying runtime is `!Send`, the provider uses a `_SandboxWorker` OS thread per session to ensure all interactions with the `Sandbox` object occur on the thread that created it [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py:102-122]().

### Sandboxed Execution Data Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent Runtime"
    participant Kernel as "KernelSpace / StatelessKernel"
    participant Sandbox as "DockerSandboxProvider"
    participant Docker as "Docker Daemon"

    Agent->>Kernel: "execute_code(code)"
    Kernel->>Sandbox: "create_session(agent_id, policy, config)"
    Note over Sandbox: "docker_config_from_policy(policy)"
    Sandbox->>Sandbox: "_validate_resource_name(agent_id)"
    Sandbox->>Docker: "docker run --cap-drop ALL --security-opt no-new-privileges"
    Kernel->>Sandbox: "execute_code(session_id, code)"
    Sandbox->>Sandbox: "enforce_no_subprocess_execution(code)"
    Sandbox->>Docker: "docker exec (buffered stream)"
    Docker-->>Sandbox: "stdout/stderr (bytes)"
    Sandbox->>Sandbox: "_consume_stream_capped(max_bytes)"
    Sandbox-->>Kernel: "SandboxResult"
    Kernel-->>Agent: "ExecutionHandle"
```

**Sources:**
[agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:30-48](),
[agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:3-203](),
[agent-governance-python/agent-sandbox/README.md:12-66](),
[agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox:1-118]()

---

## Prompt Injection Detection and Input Hardening

The kernel defends against **Agent Goal Hijack (ASI-01)** via real-time input inspection and pre-deployment defense validation.

### Injection Detection Capabilities
The `PromptInjectionDetector` screens inputs for patterns where adversaries attempt to override system instructions or manipulate agent behavior [agent-governance-python/agent-os/src/agent_os/prompt_injection.py:5-8]().

- **Injection Types**: Classifies attacks into `DIRECT_OVERRIDE`, `DELIMITER_ATTACK`, `ENCODING_ATTACK`, `ROLE_PLAY`, `CONTEXT_MANIPULATION`, `CANARY_LEAK`, and `MULTI_TURN_ESCALATION` [agent-governance-python/agent-os/src/agent_os/prompt_injection.py:66-74]().
- **Threat Levels**: Assigns severity from `NONE` to `CRITICAL` [agent-governance-python/agent-os/src/agent_os/prompt_injection.py:77-83]().
- **Encoding Attacks**: Detects base64, hex, rot13, and unicode escape obfuscation [agent-governance-python/agent-os/src/agent_os/prompt_injection.py:14-15]().
- **Evidence Backends**: Supports pluggable backends like `EmbeddingSignalBackend` to contribute advisory evidence (e.g., kNN distance to known attacks) via `EvidenceSignal` without blocking on their own [agent-governance-python/agent-os/src/agent_os/prompt_injection.py:97-113](), [agent-governance-python/agent-os/src/agent_os/prompt_injection.py:152-164]().

### MCP Security Gateway and Scanner
The `MCPSecurityScanner` defends against **Tool Misuse (ASI-02)** and protocol-specific attacks by screening tool definitions for adversarial manipulation [agent-governance-python/agent-os/src/agent_os/mcp_security.py:5-22]().

- **Tool Poisoning**: Detects hidden instructions, invisible unicode (e.g., zero-width spaces `\u200b`), and markdown/HTML comments in tool descriptions [agent-governance-python/agent-os/src/agent_os/mcp_security.py:127-140]().
- **Rug Pull Detection**: Fingerprints tools using `ToolFingerprint` (hashing description and schema) to alert if definitions change silently between sessions [agent-governance-python/agent-os/src/agent_os/mcp_security.py:100-110](), [agent-governance-python/agent-os/src/agent_os/mcp_security.py:28-29]().
- **Cross-Server Attacks**: Detects tool impersonation and typosquatting across MCP server boundaries [agent-governance-python/agent-os/src/agent_os/mcp_security.py:19-20]().

### Multi-Language Detection Parity
The detection logic is ported to Rust in `agentmesh` for high-performance deterministic execution [agent-governance-rust/agentmesh/src/prompt_injection.rs:6-9]().

- **Sensitivity Modes**: `Strict`, `Balanced` (default), and `Permissive` [agent-governance-rust/agentmesh/src/prompt_injection.rs:67-75]().
- **Audit Handling**: Public findings use stable rule IDs or hashes (e.g., `blocklist:sha256:...`) rather than raw prompt excerpts to prevent secondary leakage [agent-governance-rust/agentmesh/src/prompt_injection.rs:7-9]().

---

## Adversarial Hardening and Red-Teaming

The toolkit provides automated utilities for security testing and pre-deployment evaluation.

### Prompt Defense Evaluator
The `PromptDefenseEvaluator` (in `agent-compliance`) performs static analysis of system prompts to check for defense vectors mapped to OWASP LLM and Agentic Top 10.

- **Scoring**: Maps findings to a grade scale based on coverage of vectors like `role-escape` and `data-leakage`.
- **Agentic Vectors**: Specifically checks for defenses against multi-sig approval requirements, least privilege, and skill provenance.

### Red-Team CLI
The `agt red-team` command group integrates static scanning with runtime adversarial playbooks.

- `scan`: Evaluates system prompt files against defense patterns.
- `attack`: Executes adversarial playbooks from the chaos framework against a target agent.

### Security Evaluation Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input (Natural Language)"]
        ToolDesc["MCP Tool Description"]
        SystemPrompt["System Prompt (Instruction)"]
    end

    subgraph "Code Entity Space"
        Detector["PromptInjectionDetector.detect()"]
        MCPScanner["MCPSecurityScanner.scan_tool()"]
        DefenseEval["PromptDefenseEvaluator.evaluate()"]
        Gateway["MCPGateway.intercept_tool_call()"]
        Redactor["CredentialRedactor.redact()"]
    end

    UserPrompt --> Detector
    ToolDesc --> MCPScanner
    SystemPrompt --> DefenseEval
    UserPrompt --> Gateway
    Gateway -- "Tool Result" --> Redactor
    Detector -- "Verdict" --> Audit["AuditLog (Hash-only)"]
    Redactor -- "Clean Output" --> Context["Agent Context"]
```

**Sources:**
[agent-governance-python/agent-os/src/agent_os/prompt_injection.py:5-190](),
[agent-governance-python/agent-os/src/agent_os/mcp_security.py:5-158](),
[agent-governance-rust/agentmesh/src/prompt_injection.rs:1-181]()

---

## Memory Guard and Integrity

To protect against **Memory & Context Poisoning (ASI-06)** and supply chain risks, the toolkit provides:
- **Resource Constraints**: `SandboxConfig` enforces `memory_mb`, `cpu_limit`, and `timeout_seconds` [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:76-81]().
- **Output Capping**: `_consume_stream_capped` prevents memory exhaustion via massive stdout/stderr streams by truncating at a byte limit [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:55-63]().
- **Network Egress**: `network_enabled` settings in `SandboxConfig` prevent data exfiltration by disabling network access by default [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:80-80]().
- **Dependency Confusion**: The `check_dependency_confusion.py` script prevents supply chain attacks by verifying package names against a `REGISTERED_PACKAGES` allowlist during CI and pre-commit hooks [scripts/check_dependency_confusion.py:4-34]().

**Sources:**
[agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:74-103](),
[agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:55-97](),
[scripts/check_dependency_confusion.py:4-121]()

---

# Page: RAG Governance

# RAG Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/pyproject.toml](agent-governance-python/agent-hypervisor/pyproject.toml)
- [agent-governance-python/agent-mcp-governance/pyproject.toml](agent-governance-python/agent-mcp-governance/pyproject.toml)
- [agent-governance-python/agent-mesh/pyproject.toml](agent-governance-python/agent-mesh/pyproject.toml)
- [agent-governance-python/agent-os/pyproject.toml](agent-governance-python/agent-os/pyproject.toml)
- [agent-governance-python/agent-primitives/pyproject.toml](agent-governance-python/agent-primitives/pyproject.toml)
- [agent-governance-python/agent-rag-governance/CHANGELOG.md](agent-governance-python/agent-rag-governance/CHANGELOG.md)
- [agent-governance-python/agent-rag-governance/LICENSE](agent-governance-python/agent-rag-governance/LICENSE)
- [agent-governance-python/agent-rag-governance/README.md](agent-governance-python/agent-rag-governance/README.md)
- [agent-governance-python/agent-rag-governance/pyproject.toml](agent-governance-python/agent-rag-governance/pyproject.toml)
- [agent-governance-python/agent-rag-governance/src/agent_rag_governance/__init__.py](agent-governance-python/agent-rag-governance/src/agent_rag_governance/__init__.py)
- [agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py](agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py)
- [agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py](agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py)
- [agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py](agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py)
- [agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py](agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py)
- [agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py](agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py)
- [agent-governance-python/agent-rag-governance/tests/test_audit.py](agent-governance-python/agent-rag-governance/tests/test_audit.py)
- [agent-governance-python/agent-rag-governance/tests/test_cedar_policy.py](agent-governance-python/agent-rag-governance/tests/test_cedar_policy.py)
- [agent-governance-python/agent-rag-governance/tests/test_content_scanner.py](agent-governance-python/agent-rag-governance/tests/test_content_scanner.py)
- [agent-governance-python/agent-rag-governance/tests/test_exceptions.py](agent-governance-python/agent-rag-governance/tests/test_exceptions.py)
- [agent-governance-python/agent-rag-governance/tests/test_governor.py](agent-governance-python/agent-rag-governance/tests/test_governor.py)
- [agent-governance-python/agent-rag-governance/tests/test_rate_limit_window.py](agent-governance-python/agent-rag-governance/tests/test_rate_limit_window.py)
- [agent-governance-python/agent-sre/pyproject.toml](agent-governance-python/agent-sre/pyproject.toml)
- [agent-governance-python/requirements/ci-build.txt](agent-governance-python/requirements/ci-build.txt)
- [agent-governance-python/requirements/ci-policy-test.txt](agent-governance-python/requirements/ci-policy-test.txt)
- [agent-governance-python/requirements/ci-safety.txt](agent-governance-python/requirements/ci-safety.txt)
- [agent-governance-python/requirements/ci-test.txt](agent-governance-python/requirements/ci-test.txt)

</details>



RAG Governance is provided by the `agent-rag-governance` package [[agent-governance-python/agent-rag-governance/pyproject.toml:6-8]](). It implements a retrieval-time security layer that closes the gap between write-time memory protection (`MemoryGuard`) and output-time quality enforcement (`ContentGovernance`) [[agent-governance-python/agent-rag-governance/README.md:7-16]](). This package ensures that agents cannot access unauthorized vector collections, prevents retrieval loops via rate limiting, and scans retrieved document chunks for PII or prompt injection payloads before they reach the LLM context [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:5-10]]().

### Governance Architecture

The governance layer is implemented as a wrapper around LangChain-compatible retrievers. The `RAGGovernor` class acts as the factory and configuration holder [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:161-185]](), while the `GovernedRetriever` intercepts calls to `.invoke()` or the legacy `.get_relevant_documents()` interface [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:44-52, 65-87]]().

To prevent governance bypass, async and streaming methods like `ainvoke`, `batch`, and `stream` are explicitly blocked in `GovernedRetriever`, raising a `NotImplementedError` if called [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:99-158]]().

**Data Flow: Governed Retrieval Pipeline**

This diagram illustrates the sequence of checks performed during a single retrieval call via `GovernedRetriever.invoke()` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:65-83]]().

```mermaid
sequenceDiagram
    participant A as "Agent/Caller"
    participant GR as "GovernedRetriever"
    participant RG as "RAGGovernor"
    participant UR as "Underlying Retriever"
    participant CS as "ContentScanner"
    participant AL as "AuditLogger"

    A->>GR: "invoke(query)"
    GR->>RG: "_execute(retriever, collection, query)"
    
    rect rgb(240, 240, 240)
    Note over RG: "Stage 1: Access Control"
    RG->>RG: "_check_collection(collection)"
    alt "is denied"
        RG-->>A: "raise CollectionDeniedError"
    end
    end

    rect rgb(240, 240, 240)
    Note over RG: "Stage 2: Rate Limiting"
    RG->>RG: "_check_rate(collection, query)"
    alt "is limited"
        RG-->>A: "raise RateLimitExceededError"
    end
    end

    RG->>UR: "invoke(query)"
    UR-->>RG: "List[Document]"

    rect rgb(240, 240, 240)
    Note over RG: "Stage 3: Content Scanning"
    RG->>CS: "scan(chunks)"
    CS-->>RG: "List[ScanResult]"
    end

    rect rgb(240, 240, 240)
    Note over RG: "Stage 4: Auditing"
    RG->>AL: "emit(RAGAuditEntry)"
    end

    RG-->>A: "clean_docs"
```
**Sources:** [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:44-87]](), [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:218-278]]()

---

### Policy Configuration (`RAGPolicy`)

Governance behavior is defined via the `RAGPolicy` dataclass. It supports explicit allow/deny lists, Cedar policy integration for fine-grained access control, and configurable rate limit windows [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:12-88]]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `allowed_collections` | `Optional[List[str]]` | Explicit allow list. `None` permits all (unless denied) [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:79]](). |
| `denied_collections` | `List[str]` | Collections always blocked, even if in allow list [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:80]](). |
| `cedar_policy` | `Optional[str]` | Inline Cedar policy string; takes precedence over lists [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:86]](). |
| `cedar_policy_path` | `Optional[str]` | Path to a `.cedar` file, loaded at construction [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:87-106]](). |
| `max_retrievals_per_minute` | `int` | Sliding-window cap per agent. `0` = unlimited [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:81]](). |
| `rate_limit_window_seconds`| `int` | Length of sliding window. Defaults to `60` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:82]](). |
| `content_policies` | `List[str]` | List of scanners: `"block_pii"`, `"block_injections"` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:83]](). |

**Cedar Integration:** If `cedar_policy` is provided, the policy engine uses `CedarBackend` from `agent_os` to evaluate access decisions [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:140-152]](). It maps the RAG retrieval to an `Action::"Retrieve"` against a `Collection::"<name>"` resource [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:145-162]](). If `agent_os` is unavailable, it falls back to list-based checks [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:141-143]]().

**Sources:** [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:12-162]]()

---

### Content Scanning and Protection

The `ContentScanner` provides deterministic, chunk-level protection using optimized regex patterns. This approach ensures low latency and zero LLM cost [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:3-11]]().

*   **Unicode Normalization:** Chunks are processed via `_normalize_for_matching` which uses `unicodedata.normalize("NFKC", ...)` and strips "format" category characters (Cf) to prevent obfuscation bypasses like zero-width spaces (U+200B) or mathematical-script lookalikes [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:21-56, 165]]().
*   **Injection Detection:** Monitors for patterns like "ignore previous instructions", "system prompt override", or code execution attempts (e.g., `exec(`, `eval(`) via `_INJECTION_PATTERNS` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:59-68, 167-176]]().
*   **PII Detection:** Scans for email addresses, phone numbers, SSNs, and credit card numbers (Visa, Mastercard, Amex, Discover) via `_PII_PATTERNS` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:71-105, 177-180]](). The Mastercard pattern specifically includes both legacy 5-series and modern 2-series BINs [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:90-91, 97-98]]().

**Code Entity Mapping: Scanner Implementation**

```mermaid
classDiagram
    class ContentScanner {
        -bool _check_injections
        -bool _check_pii
        +scan(chunks: List[str]) List[ScanResult]
        -_scan_chunk(index: int, text: str) ScanResult
    }
    class ScanResult {
        +int chunk_index
        +bool blocked
        +str category
        +str pattern_matched
    }
    class _INJECTION_PATTERNS {
        <<global>>
        +re.Pattern ignore_instructions
        +re.Pattern role_override
        +re.Pattern code_exec
    }
    class _PII_PATTERNS {
        <<global>>
        +re.Pattern email
        +re.Pattern phone
        +re.Pattern ssn
        +re.Pattern credit_card
    }
    ContentScanner ..> ScanResult : "creates"
    ContentScanner ..> _INJECTION_PATTERNS : "uses"
    ContentScanner ..> _PII_PATTERNS : "uses"
    ContentScanner ..> _normalize_for_matching : "calls"
```
**Sources:** [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:59-180]](), [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/content_scanner.py:21-56]]()

---

### Audit Logging and Traceability

The `AuditLogger` records structured `RAGAuditEntry` objects to a file or stdout [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:104-124]](). It uses a `threading.Lock` to ensure byte-level write atomicity in multi-threaded environments [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:134-143]]().

Key audit features:
1.  **Privacy-Safe:** Raw query text is never logged. Instead, a salted SHA-256 `query_hash` is stored via `RAGAuditEntry.hash_query` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:50-51, 71-97]](). The salt is sourced from the `AGENT_RAG_AUDIT_SALT` environment variable; if missing, a warning is emitted [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:91-93]]().
2.  **Outcome Tracking:** Logs the `decision` (`"allowed"`, `"denied"`, `"rate_limited"`) and the specific `policy_triggered` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:67-68]]().
3.  **Chunk Statistics:** Records `num_chunks_retrieved` vs `num_chunks_blocked` to monitor content policy effectiveness [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:65-66]]().

**Sources:** [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:43-101]](), [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/audit.py:152-185]]()

---

### Implementation Details

#### Rate Limiting
The `RateLimiter` implements a sliding-window algorithm. The window duration is configurable via `RAGPolicy.rate_limit_window_seconds` (default 60s) [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/policy.py:82]](). It tracks timestamps of successful retrievals per agent to enforce `max_retrievals_per_minute` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:186-202]](). Audit logs for rate-limited events include the hashed query and collection name to aid in troubleshooting [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:252-263]]().

#### Exception Hierarchy
All package-specific errors inherit from `RAGGovernanceError` [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py:8-9]]():
*   `CollectionDeniedError`: Raised when access is blocked by allow/deny lists or Cedar. Includes a machine-readable `reason` code (`"denied"`, `"not_allowed"`, or `"cedar_denied"`) [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py:24-43]]().
*   `RateLimitExceededError`: Raised when an agent exceeds the retrieval cap [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py:45-62]]().
*   `ContentScanError`: Raised when retrieved chunks are blocked (typically raised when *all* chunks are blocked; otherwise partial blocks are filtered silently) [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py:64-83]]().

**Sources:** [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/exceptions.py:1-83]](), [[agent-governance-python/agent-rag-governance/src/agent_rag_governance/governor.py:35-39]]()

---

# Page: AgentMesh: Identity and Trust

# AgentMesh: Identity and Trust

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py)
- [agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py](agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py](agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py](agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py)
- [agent-governance-python/agent-mesh/src/agentmesh/integrations/http_middleware.py](agent-governance-python/agent-mesh/src/agentmesh/integrations/http_middleware.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py](agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py](agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py)
- [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py](agent-governance-python/agent-mesh/src/agentmesh/telemetry.py)
- [agent-governance-python/agent-mesh/tests/test_identity.py](agent-governance-python/agent-mesh/tests/test_identity.py)
- [agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py](agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py)
- [agent-governance-python/agent-mesh/tests/test_otel_tracing.py](agent-governance-python/agent-mesh/tests/test_otel_tracing.py)
- [agent-governance-python/agent-runtime/src/agent_runtime/__init__.py](agent-governance-python/agent-runtime/src/agent_runtime/__init__.py)
- [agent-governance-python/agent-sre/src/agent_sre/__init__.py](agent-governance-python/agent-sre/src/agent_sre/__init__.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py](agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py](agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py)
- [agent-governance-python/agent-sre/tests/test_tracing.py](agent-governance-python/agent-sre/tests/test_tracing.py)
- [agent-governance-rust/agentmesh/src/identity_support.rs](agent-governance-rust/agentmesh/src/identity_support.rs)

</details>



AgentMesh is the "SSL for AI Agents" — a comprehensive trust, identity, and governance layer designed to secure production multi-agent systems. It serves as the cryptographic foundation and protocol bridge that transform autonomous agents into a governed, enterprise-ready mesh, underpinning secure inter-agent communication and lifecycle governance [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:3-9]().

Placed at Layers 1 and 2 of the Agent Governance Architecture, AgentMesh delivers zero-trust core identity management and protocol translation services essential for multi-agent collaboration.

---

### The AgentMesh Architecture

AgentMesh’s design is organized into functional layers that together govern an agent's authority, trustworthiness, and compliance:

| Layer     | Component                       | Responsibility                                                                                   |
| --------- | -------------------------------| ----------------------------------------------------------------------------------------------- |
| **Layer 4** | Reward & Learning Engine        | Manages per-agent trust scores, behavioral rewards, and adaptive learning [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:81-87]() |
| **Layer 3** | Governance & Compliance Plane  | Enforces policy evaluation, regulatory compliance, and audit logging [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:52-66]() |
| **Layer 2** | Trust & Protocol Bridge         | Implements inter-agent protocols, capability scoping, and trust handshakes [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:89-98]() |
| **Layer 1** | Identity & Zero-Trust Core      | Maintains agent identity issuance via Agent CA, Ed25519 DID-keypairs, and SPIFFE/SVID integration [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:67-79]() |

---

### Conceptual to Code Mapping: Identity and Trust

Below is a mapping of key natural language concepts in AgentMesh’s trust ecosystem to their core code entities.

**Diagram: Identity and Protocol Bridge Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ID["Agent Identity"]
        TH["Trust Handshake"]
        CAP["Capabilities"]
        SCORE["Trust Score"]
        CRED["Credential"]
        SPONSOR["Human Sponsor"]
        DELEGATION["Delegation Chain"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (agentmesh.identity / trust)"]
        AgentIdentity["class AgentIdentity"]
        AgentDID["class AgentDID"]
        TrustHandshake["class TrustHandshake"]
        CapabilityRegistry["class CapabilityRegistry"]
        TrustScore["class TrustScore"]
        CredentialManager["class CredentialManager"]
        HumanSponsor["class HumanSponsor"]
        DelegationLink["class DelegationLink"]
    end

    ID --> AgentIdentity
    ID --> AgentDID
    TH --> TrustHandshake
    CAP --> CapabilityRegistry
    SCORE --> TrustScore
    CRED --> CredentialManager
    SPONSOR --> HumanSponsor
    DELEGATION --> DelegationLink
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:67-98](), [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65-158](), [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:74-106]()

---

## Core Components Overview

### Agent Identity and Credential Lifecycle

Each agent possesses a unique, cryptographically anchored identity implemented via `AgentIdentity` [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65](). This identity integrates Ed25519 keypairs and `did:mesh:` decentralized identifiers (`AgentDID`), enabling tamper-proof verification [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:26-34](). 

Identity is linked to a human sponsor for accountability via `HumanSponsor` [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:20-35](). Credentials follow a strict lifecycle, managed by the `CredentialManager` [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:72](). In the Rust implementation, `Credential` objects include `token_hash` for secure verification and `rotation_count` to track lifecycle stages [agent-governance-rust/agentmesh/src/identity_support.rs:138-155]().

For an in-depth explanation, see the child page: [Agent Identity and Credential Lifecycle](#4.1).

---

### Trust Handshake, Scoring, and Decay

AgentMesh employs the Identity and Access Trust Protocol (IATP), implementing a cryptographic trust handshake via `TrustHandshake` [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:97](). This protocol enables mutual verification between agents before data exchange or tool execution.

Trust is quantified numerically using `TrustScore` [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:86](). The `RewardEngine` adjusts these scores based on behavioral signals, allowing for trust decay over time or rewards for compliant behavior [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:84]().

For a deep dive, see [Trust Handshake, Scoring, and Decay](#4.2).

---

### Federation and Cross-Organization Governance

Cross-organizational agent collaboration is facilitated by `ProtocolBridge` and `TrustBridge` [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:95-96](). These components allow agents from different administrative domains to interact while maintaining strict security boundaries.

AgentMesh supports delegation chains where a parent agent grants a subset of its capabilities to a child agent via `DelegationLink` [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:74](). `ScopeChain` ensures that capability narrowing is strictly enforced: a child agent can never possess more privileges than its parent, with depth limited by `DEFAULT_MAX_DEPTH` [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:160-173]().

For full details, see [Federation and Cross-Organization Governance](#4.3).

---

### Agent Lifecycle Management

The `agentmesh` package manages the end-to-end agent journey from provisioning to decommissioning. This includes status transitions between `active`, `suspended`, and `revoked` [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101]().

The `CredentialManager` supports rotation operations to maintain session continuity while updating cryptographic tokens, and `revocation_reason` is captured to audit security events [agent-governance-rust/agentmesh/src/identity_support.rs:149-151]().

For implementation details, see [Agent Lifecycle Management](#4.4).

---

### TypeScript SDK and MCP Proxy

The `@agentmesh/sdk` TypeScript package offers a high-performance interface for governance protocols, including support for the Model Context Protocol (MCP). It provides a secure wire protocol for end-to-end encrypted agent-to-agent messaging.

The SDK includes tools for policy validation and audit log generation, ensuring that agents running in Node.js or browser environments adhere to the same trust standards as the Python and Rust cores.

For detailed usage, see [TypeScript SDK and MCP Proxy](#4.5).

---

## Integration with the Agent Governance Ecosystem

AgentMesh acts as the authoritative source of identity and provides the cryptographic foundation for the entire stack.

**Diagram: System-Wide Trust and Identity Flow**
```mermaid
flowchart TD
    subgraph "AgentMesh" ["AgentMesh (Identity & Trust)"]
        AgentDID["class AgentDID"]
        Credential["class Credential"]
        Handshake["class TrustHandshake"]
        TrustScore["class TrustScore"]
    end

    subgraph "AgentOS" ["Agent OS (Kernel)"]
        Kernel["class GovernanceKernel"]
        PolicyEngine["class PolicyEngine"]
    end

    subgraph "AgentRuntime" ["Agent Runtime (Hypervisor)"]
        Hypervisor["class Hypervisor"]
        RingEnforcer["class RingEnforcer"]
    end

    subgraph "AgentSRE" ["Agent SRE (Reliability)"]
        SLO["class SLO"]
        ErrorBudget["class ErrorBudget"]
    end

    AgentDID --> Kernel
    Credential --> Hypervisor
    Handshake -->|Verified Result| PolicyEngine
    TrustScore -->|Ring Assignment| RingEnforcer
    Kernel -->|telemetry| SLO
    TrustScore -->|Health Signal| SLO
    SLO --> ErrorBudget
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:67-98](), [agent-governance-python/agent-runtime/src/agent_runtime/__init__.py:27-73](), [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-65]()

| Integrated Package | Interaction Pattern |
| ------------------ | ------------------- |
| **Agent OS**       | Uses `AgentIdentity` and `PolicyEngine` to verify tool-call permissions and enforce capability models [agent-governance-python/agent-mesh/src/agentmesh/__init__.py:62-70](). |
| **Agent Runtime**  | Consumes `TrustScore` via `RingEnforcer` to assign agents to specific execution rings (Ring 0-3) based on identity verification [agent-governance-python/agent-runtime/src/agent_runtime/__init__.py:45-51](). |
| **Agent SRE**      | Monitors identity health and trust scores as Service Level Indicators (SLIs). SLOs track handshake success rates via OTel telemetry [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:120-132](). |

---

This page serves as a high-level overview. For detailed technical information, please refer to the child pages:

- [Agent Identity and Credential Lifecycle](#4.1)  
- [Trust Handshake, Scoring, and Decay](#4.2)  
- [Federation and Cross-Organization Governance](#4.3)  
- [Agent Lifecycle Management](#4.4)  
- [TypeScript SDK and MCP Proxy](#4.5)

---

# Page: Agent Identity and Credential Lifecycle

# Agent Identity and Credential Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/tests/test_contributor_check.py](agent-governance-python/agent-compliance/tests/test_contributor_check.py)
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py](agent-governance-python/agent-discovery/src/agent_discovery/risk.py)
- [agent-governance-python/agent-discovery/tests/test_risk.py](agent-governance-python/agent-discovery/tests/test_risk.py)
- [agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py](agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py)
- [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py](agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py)
- [agent-governance-python/agent-mesh/src/agentmesh/encryption/bridge.py](agent-governance-python/agent-mesh/src/agentmesh/encryption/bridge.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py](agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py](agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py](agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py](agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py](agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py)
- [agent-governance-python/agent-mesh/src/agentmesh/integrations/http_middleware.py](agent-governance-python/agent-mesh/src/agentmesh/integrations/http_middleware.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/sandbox.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/sandbox.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/bridge.py](agent-governance-python/agent-mesh/src/agentmesh/trust/bridge.py)
- [agent-governance-python/agent-mesh/tests/test_ca_security.py](agent-governance-python/agent-mesh/tests/test_ca_security.py)
- [agent-governance-python/agent-mesh/tests/test_credential_lifecycle.py](agent-governance-python/agent-mesh/tests/test_credential_lifecycle.py)
- [agent-governance-python/agent-mesh/tests/test_expired_certs.py](agent-governance-python/agent-mesh/tests/test_expired_certs.py)
- [agent-governance-python/agent-mesh/tests/test_identity.py](agent-governance-python/agent-mesh/tests/test_identity.py)
- [agent-governance-python/agent-mesh/tests/test_mcp_integration.py](agent-governance-python/agent-mesh/tests/test_mcp_integration.py)
- [agent-governance-python/agent-mesh/tests/test_mtls.py](agent-governance-python/agent-mesh/tests/test_mtls.py)
- [agent-governance-python/agent-mesh/tests/test_sandbox.py](agent-governance-python/agent-mesh/tests/test_sandbox.py)
- [agent-governance-python/agent-os/modules/atr/atr/tools/safe/text_tool.py](agent-governance-python/agent-os/modules/atr/atr/tools/safe/text_tool.py)
- [agent-governance-python/agent-os/modules/caas/tests/test_time_decay.py](agent-governance-python/agent-os/modules/caas/tests/test_time_decay.py)
- [agent-governance-python/agent-os/modules/nexus/dmz.py](agent-governance-python/agent-os/modules/nexus/dmz.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py](agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py)
- [agent-governance-rust/agentmesh/src/identity_support.rs](agent-governance-rust/agentmesh/src/identity_support.rs)
- [agent-governance-typescript/agent-os-vscode/src/test/server/governanceServer.test.ts](agent-governance-typescript/agent-os-vscode/src/test/server/governanceServer.test.ts)

</details>



This section provides a technical deep dive into the identity management system of the Agent Governance Toolkit. Every agent within the mesh is treated as a first-class security principal, distinct from traditional service accounts, with cryptographically bound identities, human accountability, and a strictly governed lifecycle.

## Agent DID and Cryptographic Identity

The toolkit utilizes **Decentralized Identifiers (DIDs)** to uniquely identify agents across organizational boundaries. The standard format used is `did:mesh:<unique-id>` [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:26-31]() or `did:agentmesh:<name>` in the Rust implementation [agent-governance-rust/agentmesh/src/identity_support.rs:78]().

### Identity Generation
Identities are anchored by **Ed25519** keypairs in both Python [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:13]() and Rust [agent-governance-rust/agentmesh/src/identity_support.rs:9]() implementations.
*   **AgentDID**: A deterministic identifier generated using 128 bits of random hex entropy (32 hex characters) to ensure uniqueness and Sybil resistance [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:47-48]().
*   **AgentIdentity**: The core principal containing the DID, public key, capabilities, and metadata such as `sponsor_email` and `organization` [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65-106]().

### Core Identity and Certificate Authority (CA)
The toolkit includes a built-in `CertificateAuthority` (CA) that issues SPIFFE/SVID certificates for agent identities [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:119-126]().
*   **SponsorRegistry**: A registry of authorized human sponsors and their public keys used to verify registration requests [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:32-38]().
*   **RegistrationRequest**: Agents must provide a public key and a `sponsor_signature` signed by an authorized human to obtain an identity [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:58-74]().
*   **SVID Certificates**: The CA issues short-lived X.509 SVID certificates (default 15-min TTL) cryptographically bound to the agent's DID [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:95-107]().

### Data Flow: Identity Creation
The following diagram illustrates the transformation of metadata into a cryptographically signed `AgentIdentity` in the Python implementation.

**Agent Identity Creation Flow (Python)**
```mermaid
sequenceDiagram
    participant H as "Caller/Sponsor"
    participant AIC as "AgentIdentity.create()"
    participant ED as "cryptography.ed25519"
    participant DID as "AgentDID.generate()"
    
    H->>AIC: "name, sponsor, capabilities, org"
    AIC->>ED: "Ed25519PrivateKey.generate()"
    AIC->>DID: "Generate 128-bit hex ID"
    DID-->>AIC: "did:mesh:<hex>"
    AIC->>AIC: "Base64 encode Public Key"
    AIC->>AIC: "Hash PK for verification_key_id"
    AIC-->>H: "Return AgentIdentity (with _private_key)"
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:151-202]()

## Credential Lifecycle States

Unlike static API keys, agent credentials move through a managed state machine. The `status` field tracks the operational readiness of the agent [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101]().

| State | Description | Transition Trigger |
| :--- | :--- | :--- |
| **active** | Identity is valid and can participate in operations. | Default state upon creation [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101](). |
| **suspended** | Temporarily disabled; cannot participate in operations. | Policy violation or trust score drop [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101](). |
| **revoked** | Permanently invalidated; cannot be reactivated. | Security compromise or decommissioning [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:102](). |
| **expired** | Credential is past its `expires_at` timestamp. | Temporal passage beyond TTL [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:52](). |

Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101-102](), [agent-governance-rust/agentmesh/src/identity_support.rs:128-135](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:52]()

## Delegation and Scope Chains

The toolkit supports agent-to-agent delegation via **Scope Chains**, where a parent agent grants a subset of its capabilities to a child.

*   **MAX_DELEGATION_DEPTH**: A hard limit is enforced to prevent infinite chains. The Python implementation uses `DEFAULT_DELEGATION_MAX_DEPTH` [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:16-17](), while the Rust implementation defines `MAX_DELEGATION_DEPTH` in its core identity modules [agent-governance-rust/agentmesh/src/identity_support.rs:6]().
*   **Capability Narrowing**: A child agent's capabilities MUST be a strict subset of the parent's. This is verified by `verify_capability_narrowing()` which supports wildcard prefixes (e.g., `read:*`) [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:107-121]().
*   **Trust Capping**: Child agents are subject to a `max_initial_trust_score` invariant, ensuring a child's initial trust cannot exceed the lineage-bound cap [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:107-111]().
*   **User Context**: Supports On-Behalf-Of (OBO) flows by propagating `UserContext` (user_id, roles, permissions) through the chain [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:20-35]().

**Delegation Logic (Python)**
```mermaid
graph TD
    subgraph "ScopeChain_Verification"
        Depth["depth < max_depth?"]
        Narrow["Child_Caps ⊆ Parent_Caps"]
        Hash["Hash_Chain_Integrity"]
    end

    Depth -->|Yes| Narrow
    Narrow -->|Yes| Hash
    Hash -->|Valid| Allow["Authorized_Delegation"]
    Depth -->|No| Deny["DelegationDepthError"]
    Narrow -->|No| Deny["Capability_Mismatch"]
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:74-157](), [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:130-146]()

## Key Rotation and Revocation

### Key Rotation
The system supports short-lived credentials and auto-rotation to minimize the blast radius of token compromise.
*   **Credential Management**: The `Credential` model defines short-lived tokens (15-minute default TTL) [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:49]().
*   **Automatic Rotation**: The `rotate()` method marks the old credential as `rotated` but allows a brief overlap period for zero-downtime before the new credential takes over [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:150-176]().
*   **Saturating Arithmetic**: In Rust, expiration calculations use `saturating_add` to prevent arithmetic overflow when callers pass large TTL values [agent-governance-rust/agentmesh/src/identity_support.rs:172]().

### Revocation
Revocation status is propagated through the mesh to invalidate compromised identities or credentials instantly.
*   **Immediate Revocation**: The `revoke(reason)` method transitions a credential to the `revoked` state and records the timestamp [agent-governance-rust/agentmesh/src/identity_support.rs:207-211]().
*   **Verification**: The `verify_token()` method uses a `constant_time_eq` (Rust) or `hmac.compare_digest` (Python) to prevent timing side-channel attacks during token validation [agent-governance-rust/agentmesh/src/identity_support.rs:203-205](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:129-138]().

Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101-102](), [agent-governance-rust/agentmesh/src/identity_support.rs:138-216](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:150-176]()

## Mutual TLS and Identity Verification

The toolkit provides mTLS support for agent-to-agent communication by deriving X.509 certificates from Ed25519 agent identities [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:6-12]().

*   **Self-Signed Certificates**: `MTLSIdentityVerifier` generates certificates where the agent's DID is embedded in the Subject Alternative Name (SAN) [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:60-66]().
*   **RFC 8410 Binding**: Certificates are signed with the agent's Ed25519 key, cryptographically binding the TLS session to the `AgentIdentity` [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:79-85]().
*   **Ephemeral Contexts**: Support for ephemeral contexts ensures that private keys are handled securely in temporary directories with restricted permissions [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:157-164]().

Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:4-180]()

## Continuous Risk Scoring

The toolkit maintains a `RiskScore` (0-1000) for every agent, updated every ≤30s based on behavioral signals [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:63-75]().

*   **RiskSignals**: Individual events (identity verification, behavioral patterns, network activity, compliance) contributing to the score [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:31-48]().
*   **Recalculation**: The `RiskScorer` recalculates scores immediately upon receiving a `critical` severity signal [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:207-216]().
*   **Thresholds**: Risk levels are categorized from `minimal` to `critical` based on thresholds like `RISK_CRITICAL_THRESHOLD` [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:91-110]().

Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:1-216]()

## Implementation Details

### Key Classes and Entities
| Class | File Path | Responsibility |
| :--- | :--- | :--- |
| `AgentIdentity` | `agent_id.py` | Core principal for identity, signing, and metadata [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65](). |
| `AgentDID` | `agent_id.py` | Unique decentralized identifier for agents [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:26](). |
| `Credential` | `credentials.py` | Python implementation of ephemeral agent credentials [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:24](). |
| `ScopeChain` | `delegation.py` | Manages and verifies the integrity of delegation links [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:160](). |
| `CertificateAuthority` | `ca.py` | Issues SPIFFE/SVID certificates and handles registration [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:119](). |
| `RiskScorer` | `risk.py` | Continuous risk scoring engine based on signals [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:151](). |

**Credential Verification Logic (Rust)**
```mermaid
graph TD
    subgraph "Credential_Verification"
        C_Status["status == Active?"]
        C_Expiry["now < expires_at?"]
        C_Token["constant_time_eq(hash(token), token_hash)"]
    end

    C_Status -->|Yes| C_Expiry
    C_Expiry -->|Yes| C_Token
    C_Token -->|Match| V_Success["Valid_Credential"]
    C_Status -->|No| V_Fail["Invalid/Revoked"]
    C_Expiry -->|No| V_Fail
    C_Token -->|Mismatch| V_Fail
```
Sources: [agent-governance-rust/agentmesh/src/identity_support.rs:195-206]()

Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:1-202](), [agent-governance-rust/agentmesh/src/identity_support.rs:138-216](), [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:74-157](), [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:60-180](), [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:1-216](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:1-176](), [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:1-216]()

---

# Page: Trust Handshake, Scoring, and Decay

# Trust Handshake, Scoring, and Decay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/src/AgentGovernance/RateLimiting/RateLimiter.cs](agent-governance-dotnet/src/AgentGovernance/RateLimiting/RateLimiter.cs)
- [agent-governance-golang/packages/agentmesh/trust.go](agent-governance-golang/packages/agentmesh/trust.go)
- [agent-governance-python/agent-mesh/src/agentmesh/exceptions.py](agent-governance-python/agent-mesh/src/agentmesh/exceptions.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/identity/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py](agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_collector.py](agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_collector.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_verifier.py](agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_verifier.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py](agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/tee_keystore.py](agent-governance-python/agent-mesh/src/agentmesh/identity/tee_keystore.py)
- [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py](agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py](agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py)
- [agent-governance-python/agent-mesh/tests/identity/test_provider_chain.py](agent-governance-python/agent-mesh/tests/identity/test_provider_chain.py)
- [agent-governance-python/agent-mesh/tests/test_attestation.py](agent-governance-python/agent-mesh/tests/test_attestation.py)
- [agent-governance-python/agent-mesh/tests/test_attestation_binding.py](agent-governance-python/agent-mesh/tests/test_attestation_binding.py)
- [agent-governance-python/agent-mesh/tests/test_attestation_collector.py](agent-governance-python/agent-mesh/tests/test_attestation_collector.py)
- [agent-governance-python/agent-mesh/tests/test_attestation_verifier.py](agent-governance-python/agent-mesh/tests/test_attestation_verifier.py)
- [agent-governance-python/agent-mesh/tests/test_coverage_boost.py](agent-governance-python/agent-mesh/tests/test_coverage_boost.py)
- [agent-governance-python/agent-mesh/tests/test_handshake_security.py](agent-governance-python/agent-mesh/tests/test_handshake_security.py)
- [agent-governance-python/agent-mesh/tests/test_handshake_timeout.py](agent-governance-python/agent-mesh/tests/test_handshake_timeout.py)
- [agent-governance-python/agent-mesh/tests/test_spec_mesh_trust_conformance.py](agent-governance-python/agent-mesh/tests/test_spec_mesh_trust_conformance.py)
- [agent-governance-python/agent-mesh/tests/test_tee_keystore.py](agent-governance-python/agent-mesh/tests/test_tee_keystore.py)
- [agent-governance-rust/agentmesh-mcp/src/mcp/rate_limit.rs](agent-governance-rust/agentmesh-mcp/src/mcp/rate_limit.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/session.rs](agent-governance-rust/agentmesh-mcp/src/mcp/session.rs)
- [agent-governance-rust/agentmesh/src/trust_support.rs](agent-governance-rust/agentmesh/src/trust_support.rs)
- [agent-governance-typescript/src/context-poisoning.ts](agent-governance-typescript/src/context-poisoning.ts)
- [agent-governance-typescript/src/identity.ts](agent-governance-typescript/src/identity.ts)
- [agent-governance-typescript/src/metrics.ts](agent-governance-typescript/src/metrics.ts)
- [agent-governance-typescript/src/trust.ts](agent-governance-typescript/src/trust.ts)
- [agent-governance-typescript/tests/identity-parity.test.ts](agent-governance-typescript/tests/identity-parity.test.ts)
- [agent-governance-typescript/tests/identity.test.ts](agent-governance-typescript/tests/identity.test.ts)
- [agent-governance-typescript/tests/trust.test.ts](agent-governance-typescript/tests/trust.test.ts)
- [docs/security/audits/2026-05-26-identity-provider-chain.md](docs/security/audits/2026-05-26-identity-provider-chain.md)
- [docs/security/audits/2026-06-01-tee-keystore-abstraction.md](docs/security/audits/2026-06-01-tee-keystore-abstraction.md)
- [docs/security/audits/2026-06-25-capability-scope-tightening.md](docs/security/audits/2026-06-25-capability-scope-tightening.md)
- [docs/security/audits/2026-07-02-capability-subresource-path-preservation.md](docs/security/audits/2026-07-02-capability-subresource-path-preservation.md)
- [docs/specs/AGENTMESH-TRUST-COORDINATION-1.0.md](docs/specs/AGENTMESH-TRUST-COORDINATION-1.0.md)
- [examples/policy-templates/federation-policy.yaml](examples/policy-templates/federation-policy.yaml)

</details>



This page documents the cryptographic trust establishment protocol, the multi-dimensional scoring system, and the temporal decay mechanisms used to maintain agent accountability within the mesh.

## IATP Trust Handshake

The Identity and Access Trust Protocol (IATP) is an Ed25519-based challenge/response handshake designed for high-performance mutual verification between agents. It targets a **200ms SLA** for completion on standard hardware [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:192-192]().

### Handshake Lifecycle
1.  **Challenge Generation**: The responder generates a `HandshakeChallenge` containing a unique `challenge_id` and a random 32-byte `nonce`. It may also include an RFC 9334 `freshness_nonce` to prove Evidence liveness [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:27-52]().
2.  **Signature Response**: The initiator signs the nonce using its private Ed25519 key and returns a `HandshakeResponse` including its `agent_did`, `public_key`, and current `trust_score`. It can also propagate `user_context` for On-Behalf-Of (OBO) flows [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:60-83]().
3.  **Verification**: The responder verifies the signature using the peer's public key, checks that the peer DID is registered via an `IdentityProviderChain`, and ensures the trust score meets the required threshold [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:178-190]().

### Identity Provider Chain
To support cross-organization federation, the handshake uses an `IdentityProviderChain` [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py:162-176](). This allows resolving identities across different backends:
*   **LocalRegistryProvider**: Resolves `did:mesh:` DIDs for internal agents by wrapping the `IdentityRegistry` [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py:79-91]().
*   **ExternalJWKSProviderAdapter**: Resolves identities using JWTs and remote JWKS endpoints for cross-org federation [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py:111-131]().

**IATP Handshake Sequence**
```mermaid
sequenceDiagram
    participant A as "Initiator (AgentIdentity)"
    participant B as "Responder (TrustHandshake)"
    participant C as "IdentityProviderChain"

    Note over A,B: "Initiator calls TrustHandshake.initiate()"
    B->>B: "HandshakeChallenge.generate(require_freshness=True)"
    B-->>A: "challenge_id, nonce, freshness_nonce"
    A->>A: "AgentIdentity.sign(nonce)"
    A->>B: "HandshakeResponse(sig, public_key, did, freshness_nonce)"
    B->>C: "resolve(did)"
    C-->>B: "IdentityResult (trust_score, capabilities)"
    B->>B: "verify_signature(nonce, sig)"
    B-->>A: "HandshakeResult.success(verified=True)"
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:27-145](), [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py:162-196]()

## Trust Scoring System

Trust scores are represented on a scale of **0 to 1000** [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:69-69]().

### Trust Tiers
The `HandshakeResult` maps numeric scores to human-readable tiers used for policy enforcement [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:132-139]().

| Score Range (0-1000) | Tier | Description |
| :--- | :--- | :--- |
| 900 - 1000 | `verified_partner` | Fully audited, high-trust partners [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:132-133](). |
| 700 - 899 | `trusted` | Established agents with good history [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:134-135](). |
| 400 - 699 | `standard` | Default for newly registered agents [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:136-137](). |
| 0 - 399 | `untrusted` | Unknown or low-reputation agents [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:138-139](). |

### Confidential Computing Attestation
Trust is further bolstered by `AttestationEvidence`, which binds cryptographic identities to TEE (Trusted Execution Environment) hardware [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:116-132]().
*   **Report Data Binding**: The `compute_report_data_hash` function binds the agent DID, handshake challenge, and public key hash to the hardware attestation report [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:60-85]().
*   **Key Origin**: Agents can prove their keys are `TEE_GENERATED` or retrieved via `SKR` (Secure Key Release), preventing private key extraction [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:32-42]().

Sources: [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:125-145](), [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:60-113](), [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:173-175]()

## Trust Decay and Recovery

Trust is dynamic and must be maintained through consistent compliance.

### Temporal Decay
The system applies temporal decay to ensure historical trust does not authorize current behavior indefinitely. The `TrustManager` applies a `decayFactor` to scores over time [agent-governance-typescript/src/trust.ts:39-39](). In the TypeScript implementation, scores decay hourly based on the elapsed time since the last update [agent-governance-typescript/src/trust.ts:120-128]().

### Reward and Penalty
*   **RecordSuccess**: Increments the success count and increases the score by a reward factor (default 0.05) [agent-governance-typescript/src/trust.ts:85-92]().
*   **RecordFailure**: Decreases the score by a penalty factor (default 0.1). This asymmetric penalty ensures that trust is harder to gain than to lose [agent-governance-typescript/src/trust.ts:95-102]().

### Joint Liability and Collateral Slash
The toolkit implements accountability through sponsorship:
1.  **Sponsor Binding**: Every `AgentIdentity` is bound to a `HumanSponsor` [agent-governance-python/agent-mesh/src/agentmesh/identity/sponsor.py:15-25]().
2.  **Delegation Chains**: Agents can delegate capabilities using `DelegationLink` and `ScopeChain` [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py:35-45](). If a delegated agent violates policy, the parent's trust score can be impacted through joint liability.

**Trust Component Mapping**
```mermaid
classDiagram
    class TrustHandshake {
        +agent_did: str
        +identity_chain: IdentityProviderChain
        +initiate_handshake(peer_did)
        +verify_response(response)
    }
    class IdentityProviderChain {
        +providers: List~IdentityProvider~
        +resolve(peer_did)
    }
    class AttestationEvidence {
        +platform: str
        +report_data_hash: str
        +key_origin: KeyOrigin
        +matches_binding()
    }
    class HandshakeChallenge {
        +challenge_id: str
        +nonce: str
        +freshness_nonce: str
    }
    TrustHandshake "1" -- "1" HandshakeChallenge : "generates"
    TrustHandshake "1" -- "1" IdentityProviderChain : "uses"
    TrustHandshake "1" -- "0..1" AttestationEvidence : "verifies"
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:27-52](), [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py:162-190](), [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:116-139]()

## Capability Scoping and Tightening

Access control within the mesh is governed by `CapabilityGrant` objects, which follow the format `action:resource[:qualifier]` [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:15-25]().

### Least-Privilege Enforcement
The `CapabilityGrant` implementation enforces strict least-privilege scoping [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:101-155]().
*   **Qualifier Path Preservation**: To prevent privilege escalation, `parse_capability` preserves the full sub-resource path after the second colon. Dropping segments (historical behavior) caused leaf grants to collapse onto parents [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:80-106]().
*   **Fail-Closed Parsing**: Empty segments in capability strings (e.g., `write::table`) are rejected at parse time to prevent ambiguous matching [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:97-100]().
*   **Validation on Assignment**: The `CapabilityGrant` uses Pydantic's `validate_assignment` to ensure that if a `capability` string is updated, its derived components (`action`, `resource`, `qualifier`) are immediately synchronized [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:43-55]().

### TrustBridge and MCP Security
The `TrustGatedMCPServer` uses the `TrustBridge` to verify client identities before allowing tool access [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:196-203]().
*   **Circuit Breaker**: The server tracks consecutive failures per tool and opens a circuit breaker after 5 failures to prevent cascading errors [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:121-124]().
*   **Input Sanitization**: Tool descriptions are sanitized and truncated to 1000 characters to prevent prompt injection via tool metadata [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:156-164]().

**Capability Resolution Logic**
```mermaid
graph TD
    A["CapabilityGrant.matches(requested, resource_id)"] --> B{"Is Valid & Not Expired?"}
    B -- "No" --> C["Deny"]
    B -- "Yes" --> D{"Exact Match or Wildcard?"}
    D -- "Yes" --> E{"Resource ID Check"}
    D -- "No" --> F{"Colon Prefix Match?"}
    F -- "Yes" --> E
    F -- "No" --> G{"Component Match (Action/Resource)?"}
    G -- "Yes" --> H{"Qualifier Check"}
    G -- "No" --> C
    H -- "Match" --> E
    H -- "Mismatch/Omitted" --> C
    E -- "In Scope" --> I["Allow"]
    E -- "Out of Scope" --> C
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:101-155](), [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:93-175]()

---

# Page: Federation and Cross-Organization Governance

# Federation and Cross-Organization Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-mesh/src/agentmesh/exceptions.py](agent-governance-python/agent-mesh/src/agentmesh/exceptions.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/identity/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py](agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_collector.py](agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_collector.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_verifier.py](agent-governance-python/agent-mesh/src/agentmesh/identity/attestation_verifier.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py](agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py](agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/tee_keystore.py](agent-governance-python/agent-mesh/src/agentmesh/identity/tee_keystore.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py](agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py)
- [agent-governance-python/agent-mesh/tests/identity/test_provider_chain.py](agent-governance-python/agent-mesh/tests/identity/test_provider_chain.py)
- [agent-governance-python/agent-mesh/tests/test_attestation.py](agent-governance-python/agent-mesh/tests/test_attestation.py)
- [agent-governance-python/agent-mesh/tests/test_attestation_binding.py](agent-governance-python/agent-mesh/tests/test_attestation_binding.py)
- [agent-governance-python/agent-mesh/tests/test_attestation_collector.py](agent-governance-python/agent-mesh/tests/test_attestation_collector.py)
- [agent-governance-python/agent-mesh/tests/test_attestation_verifier.py](agent-governance-python/agent-mesh/tests/test_attestation_verifier.py)
- [agent-governance-python/agent-mesh/tests/test_external_jwks.py](agent-governance-python/agent-mesh/tests/test_external_jwks.py)
- [agent-governance-python/agent-mesh/tests/test_handshake_security.py](agent-governance-python/agent-mesh/tests/test_handshake_security.py)
- [agent-governance-python/agent-mesh/tests/test_handshake_timeout.py](agent-governance-python/agent-mesh/tests/test_handshake_timeout.py)
- [agent-governance-python/agent-mesh/tests/test_tee_keystore.py](agent-governance-python/agent-mesh/tests/test_tee_keystore.py)
- [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py](agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_policy_engine_url_validation.py](agent-governance-python/agent-os/modules/control-plane/tests/test_policy_engine_url_validation.py)
- [agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py](agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/escalation.py](agent-governance-python/agent-os/src/agent_os/integrations/escalation.py)
- [agent-governance-python/agent-os/tests/test_escalation.py](agent-governance-python/agent-os/tests/test_escalation.py)
- [agent-governance-python/agent-os/tests/test_http_client_url_validation.py](agent-governance-python/agent-os/tests/test_http_client_url_validation.py)
- [agent-governance-python/agent-os/tests/test_security_hardening.py](agent-governance-python/agent-os/tests/test_security_hardening.py)
- [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md](docs/adr/0007-external-jwks-federation-for-cross-org-identity.md)
- [docs/adr/0008-cross-org-policy-federation.md](docs/adr/0008-cross-org-policy-federation.md)
- [docs/security/audits/2026-05-26-identity-provider-chain.md](docs/security/audits/2026-05-26-identity-provider-chain.md)
- [docs/security/audits/2026-06-01-tee-keystore-abstraction.md](docs/security/audits/2026-06-01-tee-keystore-abstraction.md)
- [examples/policy-templates/federation-policy.yaml](examples/policy-templates/federation-policy.yaml)

</details>



This section documents the federation layer of the Agent Governance Toolkit, which enables secure, policy-gated interactions between agents belonging to different organizations. The federation system ensures that when agents cross organizational boundaries, governance is mutually enforced, trust is verified, and data classification levels are strictly respected.

## Overview

Federated governance extends the toolkit's zero-trust model to inter-organizational scenarios. It is primarily implemented via the `FederationEngine`, `ExternalJWKSProvider`, and `TrustHandshake`, which orchestrate a multi-step evaluation lifecycle to ensure that both the calling and called organizations' policies are satisfied. This system addresses the "Mutual Enforcement" requirement where no single organization can unilaterally override the security constraints of another during a collaborative task.

### Key Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Federation Engine** | `FederationEngine` | High-level orchestrator for cross-org policy and trust agreement evaluation. |
| **Identity Provider** | `ExternalJWKSProvider` | Verifies external agent identities using DNS-anchored JWKS [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:49-51](). |
| **Trust Agreement** | `OrgTrustAgreement` | Defines the bilateral trust relationship and shared constraints between two organizations. |
| **Federation Policy** | `FederationPolicy` | Configuration for trusted external endpoints and unknown issuer policies [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py:68-77](). |
| **Delegation Claims** | `DelegationClaims` | Signed JWT claims asserting agent-side constraints and authority scopes [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py:22](). |
| **Handshake Result** | `HandshakeResult` | Captures verification status, trust level, and external identity details [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:85-114](). |

**Sources:** [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:39-51](), [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py:21-27](), [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:85-114]()

---

## Federation Evaluation Lifecycle

The federation logic follows a multi-step evaluation lifecycle to resolve cross-organization requests. It operates on a **fail-closed** principle: if any check fails or if a required agreement is missing, the interaction is denied.

### 1. Identity Discovery and Verification (ADR-0007)
The system determines "who" the agent is using DNS-anchored `/.well-known/jwks.json` discovery [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:59-66]().
*   **Provider Chain**: The `IdentityProviderChain` resolves `did:web:` identities via the `ExternalJWKSProvider` [docs/adr/0007-external-jwks-federation-for-cross-org-identity.md:43-51]().
*   **Verification**: `ExternalJWKSProvider.verify()` validates the Ed25519 signature of the JWT, checks for expiration, and verifies key revocation status [agent-governance-python/agent-mesh/tests/test_external_jwks.py:100-123]().

### 2. Blocklist and Trust Agreement Check
The system checks if the partner domain is explicitly blocked or if a valid `OrgTrustAgreement` exists. Unknown issuers are handled according to the `unknown_endpoint_policy` (e.g., `deny` or `tofu`) [agent-governance-python/agent-mesh/tests/test_external_jwks.py:67-77]().

### 3. Trust Score and Mutual Enforcement (ADR-0008)
When Agent A (Org X) invokes Tool B (Org Y), the system applies **intersection semantics**. The invocation is permitted only if both organizations' policies independently allow it [docs/adr/0008-cross-org-policy-federation.md:68-83]().
*   **Agent Claims**: The agent attaches `DelegationClaims` asserting its permitted purposes, such as `authority_scope` and `data_residency` constraints [agent-governance-python/agent-mesh/tests/test_external_jwks.py:108-113]().
*   **Structured Denial**: When policies conflict, a `PolicyDenialReason` is returned with a unique `denial_id` for cross-org debugging without leaking policy internals [docs/adr/0008-cross-org-policy-federation.md:98-111]().

### 4. Attestation and TEE Binding
For high-assurance federation, agents provide `AttestationEvidence` bound to the handshake.
*   **Report Data Binding**: The `compute_report_data_hash` binds the attestation to the `agent_did`, `challenge_id`, and `public_key_hash` [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:60-85]().
*   **TEE Verification**: Evidence is checked for `key_origin` (e.g., `KeyOrigin.SKR` or `TEE_GENERATED`) to ensure private keys are TEE-bound [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:173-175]().

### Federation Pipeline Diagram

**Title: Federation Evaluation Lifecycle (Identity → Trust → Intersection Enforcement)**
```mermaid
graph TD
    subgraph "Identity Phase (ADR-0007)"
        [did_web] --> [ExternalJWKSProvider_verify]
        [ExternalJWKSProvider_verify] --> [JWT_Signature_Check]
        [JWT_Signature_Check] --> [Revocation_Check]
    end

    subgraph "Trust Phase (FederationPolicy)"
        [Revocation_Check] --> [FederationPolicy_Lookup]
        [FederationPolicy_Lookup] --> [Trust_Tier_Assignment]
    end

    subgraph "Evaluation Phase (ADR-0008)"
        [Trust_Tier_Assignment] --> [Policy_Intersection]
        [Policy_Intersection] --> [Attestation_Binding_Check]
        [Attestation_Binding_Check] --> [Delegation_Claims_Match]
        
        [Delegation_Claims_Match] --> [FederationDecision]
    end

    subgraph "Code Entities"
        [ExternalJWKSProvider]
        [FederationPolicy]
        [AttestationEvidence]
        [DelegationClaims]
    end
```
**Sources:** [agent-governance-python/agent-mesh/tests/test_external_jwks.py:100-123](), [docs/adr/0008-cross-org-policy-federation.md:65-83](), [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:60-85]()

---

## Trust Tiers and Data Classification

Organizations manage their federation posture via `FederationPolicy` and trust tiers.

### Federation Tiers
Defined in configuration, these tiers determine the baseline capabilities of external agents [agent-governance-python/agent-mesh/tests/test_external_jwks.py:121]():
*   **verified_partner**: High-assurance partners with explicit allowlist entries [agent-governance-python/agent-mesh/tests/test_external_jwks.py:73]().
*   **tofu**: "Trust On First Use" where the first contact from a domain is logged and trusted for subsequent contacts [agent-governance-python/agent-mesh/tests/test_external_jwks.py:190]().

### Trust Score Thresholds
The `HandshakeResult` maps numerical trust scores to qualitative levels used in policy evaluation [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:132-139]():
*   **Verified Partner**: Score >= `TIER_VERIFIED_PARTNER_THRESHOLD`.
*   **Trusted**: Score >= `TIER_TRUSTED_THRESHOLD`.
*   **Standard**: Score >= 400.
*   **Untrusted**: Score < 400.

**Sources:** [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py:68-77](), [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:132-139](), [agent-governance-python/agent-mesh/tests/test_external_jwks.py:67-77]()

---

## Cross-Org Evidence and Audit

Interactions across organizations require cryptographic linking of attestations for auditability.

### Content-Hash-Chained Attestations (ADR-0008)
Cross-org attestations reference each other by content hash to prove causal ordering without requiring the verifier to trust all intermediate signing keys [docs/adr/0008-cross-org-policy-federation.md:141-154]().

### Evidence Liveness Proof
The `HandshakeChallenge` includes an RFC 9334 `freshness_nonce` [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:32-35](). The responder must echo this nonce in their signed payload to prove evidence liveness and prevent replay attacks [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:75-76]().

### Federation Entity Mapping

**Title: Federation Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        [Cross_Org_Trust]
        [Policy_Federation]
        [Identity_Federation]
        [Attestation_Liveness]
    end

    subgraph "Code Entity Space"
        [ExternalJWKSProvider]
        [FederationPolicy]
        [AttestationEvidence]
        [HandshakeChallenge]
        [HandshakeResult]
    end

    [Cross_Org_Trust] -- "Managed_by" --> [FederationPolicy]
    [Identity_Federation] -- "Verified_via" --> [ExternalJWKSProvider]
    [Policy_Federation] -- "Result_in" --> [HandshakeResult]
    [Attestation_Liveness] -- "Proven_by" --> [HandshakeChallenge]
    [Attestation_Liveness] -- "Verified_in" --> [AttestationEvidence]
```
**Sources:** [agent-governance-python/agent-mesh/src/agentmesh/identity/external_jwks.py:21-27](), [agent-governance-python/agent-mesh/src/agentmesh/identity/attestation.py:116-131](), [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:27-52]()

---

## Fail-Closed Semantics and Security Hardening

The federation layer is designed with strict security boundaries to mitigate risks like SSRF and privilege escalation.

### Hostname and URL Validation
The `PolicyEngine` and `HttpClientTool` use strict hostname normalization and validation to prevent bypasses via userinfo or malformed DNS names [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:42-69]().
*   **Normalization**: Discards userinfo (`user@host`) and explicit ports during comparison [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:42-50]().
*   **Subdomain Matching**: A rule matches a host only if it is an exact match or a proper subdomain [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:71-83]().
*   **SSRF Prevention**: `HttpClientTool` rejects private IP ranges and URLs with userinfo [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py:123-140]().

### Tool Integrity and Content Hashing
To prevent "Veto" security gaps where tools are tampered with, the `ToolRegistry` enforces content hashing [agent-governance-python/agent-os/tests/test_security_hardening.py:144-156]().
*   **Verification**: `verify_tool_integrity` checks the current handler against the registered SHA-256 hex hash [agent-governance-python/agent-os/tests/test_security_hardening.py:166-168]().
*   **Interception**: The `ContentHashInterceptor` denies tool calls if the `content_hash` in metadata does not match the registry [agent-governance-python/agent-os/tests/test_security_hardening.py:65-78]().

**Sources:** [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py:39-83](), [agent-governance-python/agent-os/modules/atr/atr/tools/safe/http_client.py:111-156](), [agent-governance-python/agent-os/tests/test_security_hardening.py:49-91]()

---

# Page: Agent Lifecycle Management

# Agent Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/src/AgentGovernance/Audit/AuditLogger.cs](agent-governance-dotnet/src/AgentGovernance/Audit/AuditLogger.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AuditLoggerTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/AuditLoggerTests.cs)
- [agent-governance-golang/packages/agentmesh/audit.go](agent-governance-golang/packages/agentmesh/audit.go)
- [agent-governance-golang/packages/agentmesh/audit_test.go](agent-governance-golang/packages/agentmesh/audit_test.go)
- [agent-governance-golang/packages/agentmesh/client.go](agent-governance-golang/packages/agentmesh/client.go)
- [agent-governance-golang/packages/agentmesh/client_test.go](agent-governance-golang/packages/agentmesh/client_test.go)
- [agent-governance-golang/packages/agentmesh/conflict.go](agent-governance-golang/packages/agentmesh/conflict.go)
- [agent-governance-golang/packages/agentmesh/conflict_test.go](agent-governance-golang/packages/agentmesh/conflict_test.go)
- [agent-governance-golang/packages/agentmesh/doc.go](agent-governance-golang/packages/agentmesh/doc.go)
- [agent-governance-golang/packages/agentmesh/identity.go](agent-governance-golang/packages/agentmesh/identity.go)
- [agent-governance-golang/packages/agentmesh/identity_test.go](agent-governance-golang/packages/agentmesh/identity_test.go)
- [agent-governance-golang/packages/agentmesh/lifecycle.go](agent-governance-golang/packages/agentmesh/lifecycle.go)
- [agent-governance-golang/packages/agentmesh/lifecycle_test.go](agent-governance-golang/packages/agentmesh/lifecycle_test.go)
- [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py](agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py)
- [agent-governance-python/agent-mesh/src/agentmesh/encryption/bridge.py](agent-governance-python/agent-mesh/src/agentmesh/encryption/bridge.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py](agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py](agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/sandbox.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/sandbox.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/sigstore_provenance.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/sigstore_provenance.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/bridge.py](agent-governance-python/agent-mesh/src/agentmesh/trust/bridge.py)
- [agent-governance-python/agent-mesh/tests/test_ca_security.py](agent-governance-python/agent-mesh/tests/test_ca_security.py)
- [agent-governance-python/agent-mesh/tests/test_credential_lifecycle.py](agent-governance-python/agent-mesh/tests/test_credential_lifecycle.py)
- [agent-governance-python/agent-mesh/tests/test_mcp_integration.py](agent-governance-python/agent-mesh/tests/test_mcp_integration.py)
- [agent-governance-python/agent-mesh/tests/test_sandbox.py](agent-governance-python/agent-mesh/tests/test_sandbox.py)
- [agent-governance-python/agent-os/extensions/copilot/src/index.ts](agent-governance-python/agent-os/extensions/copilot/src/index.ts)
- [agent-governance-python/agent-sre/src/agent_sre/anomaly/rogue_detector.py](agent-governance-python/agent-sre/src/agent_sre/anomaly/rogue_detector.py)

</details>



The `agentmesh.lifecycle` module provides a comprehensive "birth-to-retirement" management framework for AI agents. It extends the core cryptographic identity model into a governed operational lifecycle, ensuring that every agent is provisioned with human accountability, monitored for health, secured with rotating credentials, and decommissioned safely to prevent "ghost" or "orphan" agents from persisting [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65-74]().

## Lifecycle State Machine

The toolkit enforces a formal state machine to manage agent transitions. This prevents security bypasses, such as activating an agent before it has received human approval or using a revoked credential.

### State Definitions
The `AgentIdentity` model tracks the status of an agent throughout its existence [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101-102](). The `Credential` also maintains its own lifecycle status [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:51-54]().

| State | Description |
| :--- | :--- |
| `active` | Operational state; agent is running and its cryptographic identity/credential is valid [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:52](). |
| `suspended` | Temporary pause; identity remains valid but is blocked from active participation [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101](). |
| `rotated` | Specific to credentials; the old credential remains valid for a brief overlap to allow zero-downtime rotation [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:150-160](). |
| `revoked` | Terminal state; the identity or credential is cryptographically invalidated and cannot be reused [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:140-149](). |
| `expired` | Terminal state for credentials; the TTL has been exceeded [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:52](). |

### Valid Transitions
Transitions are managed by the `CertificateAuthority` and `CredentialManager` based on proof-of-possession and administrative policy.

**State Transition Diagram**
```mermaid
graph TD
    "Provisioning"["Provisioning (RegistrationRequest)"] -- "CertificateAuthority.issue()" --> "Active"["Active Agent"]
    "Active" -- "Update Status" --> "Suspended"["Suspended Agent"]
    "Active" -- "RevocationList.add()" --> "Revoked"["Revoked Agent"]
    "Suspended" -- "Update Status" --> "Active"
    
    subgraph "Credential_Lifecycle"
    "C_Active"["Active Credential"] -- "rotate()" --> "C_Rotated"["Rotated (Overlap)"]
    "C_Active" -- "revoke()" --> "C_Revoked"["Revoked"]
    "C_Active" -- "TTL Expiry" --> "C_Expired"["Expired"]
    "C_Rotated" -- "TTL Expiry" --> "C_Expired"
    end
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:101-102](), [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:119-125](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:150-176]()

---

## Key Components

### Identity Provisioning (The CA)
The `CertificateAuthority` (CA) is the root of trust for the AgentMesh, issuing SPIFFE/SVID certificates for agent identities [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:1-14]().
*   **Registration Workflow**: Agents submit a `RegistrationRequest` containing their Ed25519 public key and a signature from a human sponsor [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:58-87]().
*   **Sponsor Verification**: The CA uses a `SponsorRegistry` to verify that the human sponsor is authorized before issuing credentials [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:32-41](). The CA verifies the Ed25519 signature over the agent name, sponsor email, and capabilities [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:197-210]().
*   **Credential Issuance**: Upon successful registration, the CA provides an SVID certificate, an access token, and a refresh token for subsequent rotations [agent-governance-python/agent-mesh/src/agentmesh/core/identity/ca.py:89-115]().

### Trust Handshake and Liveness
Agent health and mutual trust are verified during active operations via the `TrustHandshake`.
*   **Ed25519 Challenge**: Agents perform a challenge/response handshake to verify peer identities [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:178-190](). 
*   **200ms SLA**: Handshakes are optimized for low latency with a strict 200ms target [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:192-192]().
*   **Freshness Proof**: Handshakes include an RFC 9334 freshness nonce to prove liveness and prevent replay attacks [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:31-35]().

### Credential Management and Rotation
The `Credential` system manages ephemeral tokens for agent interactions, defaulting to a 15-minute TTL [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:9-12]().
*   **`Credential.rotate()`**: Generates a new `Credential` while marking the old one as `rotated`, linking them via `previous_credential_id` [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:150-176]().
*   **Proactive Renewal**: Agents use `is_expiring_soon()` to detect when they are within the `CREDENTIAL_ROTATION_THRESHOLD_SECONDS` window and trigger a rotation [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:117-127]().
*   **Zero TTL Safety**: The system honors explicit 0 TTL requests to "fail closed," ensuring immediately invalid credentials rather than defaulting to 15 minutes [agent-governance-python/agent-mesh/tests/test_credential_lifecycle.py:131-142]().

---

## Data Flow and Code Entities

The following diagram maps the lifecycle management concepts to specific code entities involved in identity resolution and trust establishment.

**Code Entity Mapping: Identity Resolution & Handshake**
```mermaid
sequenceDiagram
    participant A as "Agent Instance"
    participant TH as "TrustHandshake (trust/handshake.py)"
    participant IPC as "IdentityProviderChain (identity/provider_chain.py)"
    participant LRP as "LocalRegistryProvider"
    participant JWKS as "ExternalJWKSProviderAdapter"

    Note over A, TH: Handshake Initiation
    A->>TH: initiate(peer_did)
    TH->>IPC: resolve(peer_did)
    
    Note over IPC, JWKS: Identity Provider Chain
    IPC->>LRP: resolve(peer_did)
    LRP-->>IPC: IdentityResult (if did:mesh:)
    
    alt Not Local
        IPC->>JWKS: resolve(peer_did)
        JWKS-->>IPC: IdentityResult (if did:web:)
    end
    
    IPC-->>TH: IdentityResult
    TH->>TH: _verify_response(signature, challenge)
    TH-->>A: HandshakeResult(verified=True)
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/provider_chain.py:162-176](), [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:178-190](), [agent-governance-python/agent-mesh/src/agentmesh/trust/handshake.py:216-230]()

---

## Audit and Decommissioning

### Continuous Risk Scoring
The `RiskScorer` updates agent trust scores based on behavioral signals, identity verification, and compliance violations [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:151-160]().
*   **`RiskSignal`**: Individual events (e.g., "identity.verification") that contribute to the score [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:30-43]().
*   **Immediate Recalculation**: Critical signals trigger an immediate recalculation of the `RiskScore`, potentially leading to agent suspension [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:203-206]().

### Tamper-Evident Audit Logging
The lifecycle is recorded in a hash-chained audit log, ensuring that identity changes and governance decisions cannot be surreptitiously altered [agent-governance-golang/packages/agentmesh/audit.go:40-46]().
*   **`AuditLogger.Log`**: Appends a new entry where the `Hash` is computed from the current fields and the `PreviousHash` of the last entry [agent-governance-golang/packages/agentmesh/audit.go:57-89]().
*   **Integrity Verification**: The `Verify()` function recomputes the chain to detect tampering or unauthorized deletions [agent-governance-golang/packages/agentmesh/audit.go:94-114]().

### Retirement and Revocation
Agents are decommissioned by moving them to the `revoked` state, which propagates through the mesh.
*   **`RevocationList`**: Maintains a list of `RevocationEntry` objects, documenting the DID, timestamp, and reason for revocation [agent-governance-python/agent-mesh/src/agentmesh/identity/revocation.py:10-30]().
*   **Credential Revocation**: Individual credentials can be revoked immediately via `Credential.revoke(reason)` [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:140-149]().

**Code Entity Mapping: Lifecycle Security Controls**
```mermaid
graph TD
    "AgentIdentity"["AgentIdentity (identity/agent_id.py)"] --> "Status"["Status: active/suspended/revoked"]
    "Status" -- "Revoked" --> "RevocationList"["RevocationList (identity/revocation.py)"]
    "RiskScorer"["RiskScorer (identity/risk.py)"] -- "Calculates" --> "RiskScore"["RiskScore"]
    "RiskScore" -- "Triggers" --> "Status"
    "Credential"["Credential (identity/credentials.py)"] -- "Lifecycle" --> "rotate()"["rotate()"]
    "AuditLogger"["AuditLogger (agentmesh/audit.go)"] -- "Records" --> "AuditEntry"["AuditEntry (Hash-Chained)"]
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65-102](), [agent-governance-python/agent-mesh/src/agentmesh/identity/risk.py:151-160](), [agent-governance-python/agent-mesh/src/agentmesh/identity/credentials.py:150-176](), [agent-governance-golang/packages/agentmesh/audit.go:17-25]()

---

# Page: TypeScript SDK and MCP Proxy

# TypeScript SDK and MCP Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pipelines/AGENTS.md](.github/pipelines/AGENTS.md)
- [.gitignore](.gitignore)
- [agent-governance-python/agent-mesh/docker/.dockerignore](agent-governance-python/agent-mesh/docker/.dockerignore)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/package.json](agent-governance-python/agent-mesh/packages/mcp-proxy/package.json)
- [agent-governance-python/agent-mesh/services/api/package.json](agent-governance-python/agent-mesh/services/api/package.json)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/entra_verifier.py](agent-governance-python/agent-mesh/src/agentmesh/identity/entra_verifier.py)
- [agent-governance-python/agent-mesh/src/agentmesh/registry/app.py](agent-governance-python/agent-mesh/src/agentmesh/registry/app.py)
- [agent-governance-python/agent-mesh/src/agentmesh/registry/store.py](agent-governance-python/agent-mesh/src/agentmesh/registry/store.py)
- [agent-governance-python/agent-mesh/src/agentmesh/relay/app.py](agent-governance-python/agent-mesh/src/agentmesh/relay/app.py)
- [agent-governance-python/agent-mesh/tests/test_entra_verifier.py](agent-governance-python/agent-mesh/tests/test_entra_verifier.py)
- [agent-governance-python/agent-mesh/tests/test_registry.py](agent-governance-python/agent-mesh/tests/test_registry.py)
- [agent-governance-python/agent-mesh/tests/test_relay.py](agent-governance-python/agent-mesh/tests/test_relay.py)
- [agent-governance-python/agent-os/extensions/chrome/package.json](agent-governance-python/agent-os/extensions/chrome/package.json)
- [agent-governance-python/agent-os/extensions/cursor/package.json](agent-governance-python/agent-os/extensions/cursor/package.json)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json](agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package.json](agent-governance-python/agentmesh-integrations/copilot-governance/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json)
- [agent-governance-typescript/README.md](agent-governance-typescript/README.md)
- [agent-governance-typescript/agent-os-vscode/package.json](agent-governance-typescript/agent-os-vscode/package.json)
- [agent-governance-typescript/src/audit.ts](agent-governance-typescript/src/audit.ts)
- [agent-governance-typescript/src/client.ts](agent-governance-typescript/src/client.ts)
- [agent-governance-typescript/src/encryption/mesh-client.ts](agent-governance-typescript/src/encryption/mesh-client.ts)
- [agent-governance-typescript/src/encryption/registry-client.ts](agent-governance-typescript/src/encryption/registry-client.ts)
- [agent-governance-typescript/src/framework-adapter.ts](agent-governance-typescript/src/framework-adapter.ts)
- [agent-governance-typescript/src/index.ts](agent-governance-typescript/src/index.ts)
- [agent-governance-typescript/src/oci-manifest.ts](agent-governance-typescript/src/oci-manifest.ts)
- [agent-governance-typescript/src/policy.ts](agent-governance-typescript/src/policy.ts)
- [agent-governance-typescript/src/types.ts](agent-governance-typescript/src/types.ts)
- [agent-governance-typescript/tests/audit.test.ts](agent-governance-typescript/tests/audit.test.ts)
- [agent-governance-typescript/tests/context-poisoning.test.ts](agent-governance-typescript/tests/context-poisoning.test.ts)
- [agent-governance-typescript/tests/framework-adapter.test.ts](agent-governance-typescript/tests/framework-adapter.test.ts)
- [agent-governance-typescript/tests/mesh-client-event-hooks.test.ts](agent-governance-typescript/tests/mesh-client-event-hooks.test.ts)
- [agent-governance-typescript/tests/mesh-client-knock-bootstrap.test.ts](agent-governance-typescript/tests/mesh-client-knock-bootstrap.test.ts)
- [agent-governance-typescript/tests/mesh-client-knock.test.ts](agent-governance-typescript/tests/mesh-client-knock.test.ts)
- [agent-governance-typescript/tests/mesh-client-malformed-frame.test.ts](agent-governance-typescript/tests/mesh-client-malformed-frame.test.ts)
- [agent-governance-typescript/tests/mesh-client-pre-knock-buffer.test.ts](agent-governance-typescript/tests/mesh-client-pre-knock-buffer.test.ts)
- [agent-governance-typescript/tests/mesh-client-reconnect.test.ts](agent-governance-typescript/tests/mesh-client-reconnect.test.ts)
- [agent-governance-typescript/tests/oci-manifest.test.ts](agent-governance-typescript/tests/oci-manifest.test.ts)
- [agent-governance-typescript/tests/policy-parity.test.ts](agent-governance-typescript/tests/policy-parity.test.ts)
- [agent-governance-typescript/tests/registry-client.test.ts](agent-governance-typescript/tests/registry-client.test.ts)
- [docs/RELEASE.md](docs/RELEASE.md)
- [docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md](docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md)
- [scripts/ci/build_acs_python_wheel.sh](scripts/ci/build_acs_python_wheel.sh)
- [tests/ci/test_release_tooling.py](tests/ci/test_release_tooling.py)

</details>



The **TypeScript SDK** (`@microsoft/agent-governance-sdk`) and the **AgentMesh MCP Proxy** provide foundational governance capabilities for multi-agent systems within the Node.js ecosystem and Model Context Protocol (MCP) communications. These components ensure consistent agent identity management, policy enforcement with deterministic evaluation, audit logging with tamper-evidence, and hardened interception of agent-to-agent communication.

This page documents the implementation and design of the SDK’s core governance classes (`PolicyEngine`, `AgentIdentity`, `AuditLogger`) along with the MCP Proxy's role in enforcing governance at the network boundary. It also explains testing for policy parity across surfaces and security features such as rate limiting and input sanitization.

---

## TypeScript SDK (`@microsoft/agent-governance-sdk`)

The TypeScript SDK is published as the package `@microsoft/agent-governance-sdk`, providing governance primitives to Node.js and TypeScript agents [agent-governance-typescript/src/index.ts:1-75](). It mirrors functionality available in Python and .NET SDKs to guarantee cross-language parity [agent-governance-typescript/src/index.ts:59]().

### Core Components Overview

| Class / Module | Responsibilities | Key Methods / Concepts |
| :--- | :--- | :--- |
| `AgentIdentity` | Ed25519-based DID creation and signing | `generate()`, `sign()`, `verify()`, `toJSON()` [agent-governance-typescript/src/index.ts:3]() |
| `PolicyEngine` | Deterministic evaluation of YAML/JSON rules with expression support | `evaluate()`, `registerBackend()` [agent-governance-typescript/src/policy.ts:5-18]() |
| `AuditLogger` | Append-only log with hash-chain integrity verification | `log()`, `verify()`, `exportJSON()` [agent-governance-typescript/src/index.ts:15]() |
| `TrustManager` | Tracks and decays trust scores (0-1.0 scale) for peer agents | `recordSuccess()`, `recordFailure()`, `getTrustScore()` [agent-governance-typescript/src/index.ts:4]() |
| `AgentMeshClient` | Unified entry point tying identity, policy, and audit together | `executeWithGovernance()` [agent-governance-typescript/src/index.ts:16]() |
| `MeshClient` | High-level client for E2E encrypted agent-to-agent messaging | `connect()`, `send()`, `discover()` [agent-governance-typescript/src/encryption/mesh-client.ts:138-164]() |

Sources: [agent-governance-typescript/src/index.ts:1-195](), [agent-governance-typescript/src/types.ts:6-262](), [agent-governance-typescript/src/encryption/mesh-client.ts:138-164]()

### Detailed Component Descriptions

#### Agent Identity and Cryptography
The `AgentIdentity` class manages self-certifying agent identities using Ed25519 key pairs [agent-governance-typescript/src/index.ts:3]().
- **DID Derivation:** Identifiers follow the format `did:mesh:<sha256(public_key)[:32]>` [agent-governance-typescript/src/encryption/mesh-client.ts:36-42]().
- **Signing:** Uses Ed25519 signatures over timestamps for proof-of-possession (PoP) [agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:101-145]().
- **Serialization:** Supports `AgentIdentityJSON` for persistence and export [agent-governance-typescript/src/types.ts:9-23]().
- **Registration:** Agents register with the `RegistryServer` by providing public keys and a signature over a timestamp [agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:177-203]().

Sources: [agent-governance-typescript/src/types.ts:6-23](), [agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:34-145](), [agent-governance-typescript/src/encryption/mesh-client.ts:36-42]()

#### Policy Evaluation and Conflict Resolution
The `PolicyEngine` provides a robust evaluation pipeline supporting complex expressions [agent-governance-typescript/src/policy.ts:5]().
- **Expression Language:** Supports equality, numeric comparisons, `in` operators for arrays, and compound boolean logic (`or` / `and`) [agent-governance-typescript/src/policy.ts:205-212]().
- **Conflict Resolution:** The `PolicyConflictResolver` handles overlapping rules using strategies such as `DenyOverrides`, `PriorityFirstMatch`, and `MostSpecificWins` [agent-governance-typescript/src/policy.ts:43-147]().
- **Scope Hierarchy:** Resolves specificity where `Agent` (2) > `Tenant` (1) > `Global` (0) [agent-governance-typescript/src/policy.ts:34-38]().
- **External Backends:** Integrates with `OPABackend` (Rego) and `CedarBackend` for remote policy evaluation [agent-governance-typescript/src/index.ts:31-32]().

Sources: [agent-governance-typescript/src/policy.ts:33-212](), [agent-governance-typescript/src/types.ts:65-78](), [agent-governance-typescript/src/index.ts:31-32]()

#### Audit Logger and Integrity
The `AuditLogger` implements a tamper-evident log using SHA-256 hash chaining [agent-governance-typescript/src/index.ts:15]().
- **Tamper-Evidence:** Entries are signed with Ed25519 and chained to prevent history rewriting [agent-governance-typescript/src/index.ts:42-45]().
- **Credential Redaction:** Automatically redacts secrets during audit logging using `auditDigest` and `PLACEHOLDER_RE` [agent-governance-typescript/src/index.ts:35-45]().

Sources: [agent-governance-typescript/src/index.ts:15,35-45]()

---

### Data Flow in Governance Execution

The `AgentMeshClient` orchestrates the flow from request to audited result [agent-governance-typescript/src/index.ts:16]().

```mermaid
sequenceDiagram
    participant App as "Agent Application"
    participant Client as "AgentMeshClient [src/client.ts]"
    participant RingEnforcer as "RingEnforcer [src/rings.ts]"
    participant Policy as "PolicyEngine [src/policy.ts]"
    participant Facets as "FacetRegistry [src/protocol-facets.ts]"
    participant Audit as "AuditLogger [src/audit.ts]"
    participant KillSwitch as "KillSwitch [src/kill-switch.ts]"

    App->>Client: "executeWithGovernance(action, context)"
    Client->>RingEnforcer: "enforce(action, agentRing) [src/rings.ts]"
    alt "Ring Violation"
        RingEnforcer-->>Client: "RingBreachError [src/rings.ts]"
        Client->>KillSwitch: "trigger(agentId, reason) [src/kill-switch.ts]"
    end
    Client->>Facets: "extract(context) [src/protocol-facets.ts]"
    Note over Facets: "Populates sql.*, k8s.*"
    Facets-->>Client: "enrichedContext"
    Client->>Policy: "evaluatePolicy(agentDid, context) [src/policy.ts]"
    Note over Policy: "Resolves conflicts via PolicyConflictResolver"
    Policy-->>Client: "PolicyDecisionResult [src/types.ts]"
    Client->>Audit: "log(AuditEntry) [src/audit.ts]"
    Note over Audit: "Chains hash of previous entry"
    Audit-->>Client: "AuditEntry [with hash]"
    Client-->>App: "GovernanceResult [src/types.ts]"
```
Sources: [agent-governance-typescript/src/index.ts:5,15,16,18,57](), [agent-governance-typescript/src/policy.ts:43-81](), [agent-governance-typescript/src/types.ts:165-175]()

---

## Policy Parity and Surface Analysis

The SDK includes a `SurfaceParityChecker` to ensure governance consistency across different interfaces (CLI, IDE, API) [agent-governance-typescript/src/index.ts:59]().
- **Universal Rules:** Rules that apply regardless of the surface [agent-governance-typescript/src/types.ts:114]().
- **Surface Gaps:** Detected when a security rule exists for one surface (e.g., CLI) but is missing from another (e.g., API) [agent-governance-typescript/src/types.ts:129-137]().
- **Parity Report:** Generates a `SurfaceParityReport` containing a `parityScore` (0-100) and severity-rated recommendations [agent-governance-typescript/src/types.ts:140-149]().

Sources: [agent-governance-typescript/src/index.ts:59](), [agent-governance-typescript/src/types.ts:118-149]()

---

## AgentMesh MCP Proxy

The **AgentMesh MCP Proxy** (implemented via the `McpSecurityScanner` and related middleware) acts as a network-level firewall for Model Context Protocol (MCP) communications.

### Core Features
- **McpSecurityScanner:** Scans MCP tool definitions for threats including `tool_poisoning` (prompt injection), `typosquatting`, and `hidden_instruction` (homoglyphs/zero-width chars) [agent-governance-typescript/src/index.ts:26-27]().
- **Execution Rings:** Assigns agents to rings (Ring 0 Root to Ring 3 Sandbox) to enforce least-privilege tool access [agent-governance-typescript/src/types.ts:231-236]().
- **RingEnforcer:** Blocks tool calls if the agent's ring lacks sufficient privilege for the requested action [agent-governance-typescript/src/index.ts:57]().

Sources: [agent-governance-typescript/src/index.ts:26,57](), [agent-governance-typescript/src/types.ts:231-251]()

### MCP Proxy and Security Data Flow

This diagram maps the entities involved in protecting an MCP session.

```mermaid
graph TD
    subgraph "Proxy_Runtime"
        CLI["agentos-mcp_CLI"]
        Scanner["McpSecurityScanner_src_mcp_ts"]
        Enforcer["RingEnforcer_src_rings_ts"]
        PoisoningDetector["ContextPoisoningDetector_src_context_poisoning_ts"]
    end

    subgraph "Core_SDK_Entities"
        Identity["AgentIdentity_src_identity_ts"]
        PE["PolicyEngine_src_policy_ts"]
        KS["KillSwitch_src_kill_switch_ts"]
    end

    CLI --> Scanner
    CLI --> Enforcer
    CLI --> PoisoningDetector
    Enforcer --> Identity
    Scanner -->|McpScanResult| PE
    PoisoningDetector -->|ContextPoisoningScanResult| PE
    PE -->|PolicyDecisionResult| KS
    KS -->|KillSwitchResult| Kill["Terminate_Agent_Session"]
```
Sources: [agent-governance-typescript/src/index.ts:18,26,57,61](), [agent-governance-typescript/src/types.ts:111,117,138,150]()

---

## Summary of SDK Capabilities

| Feature | Description | Implementation Pointer |
| :--- | :--- | :--- |
| **Input Sanitization** | Detects malicious patterns in agent context entries | `ContextPoisoningDetector` [agent-governance-typescript/src/index.ts:61]() |
| **Rate Limiting** | Enforces "X actions per Y time" rules | `PolicyRule.limit` [agent-governance-typescript/src/types.ts:102]() |
| **E2E Encryption** | X3DH and Double Ratchet protocol for secure agent-to-agent wire communication | `SecureChannel` [agent-governance-typescript/src/index.ts:81]() |
| **Credential Vault** | Securely manages and injects credentials into agent sessions | `CredentialVault` [agent-governance-typescript/src/index.ts:36]() |
| **Lifecycle Manager** | Governs agent state transitions (e.g., `active` -> `suspended`) | `LifecycleManager` [agent-governance-typescript/src/index.ts:28]() |

Sources: [agent-governance-typescript/src/index.ts:1-195](), [agent-governance-typescript/src/types.ts:81-115]()

---

# Page: Agent Hypervisor and Runtime

# Agent Hypervisor and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/CHANGELOG.md](agent-governance-python/agent-hypervisor/CHANGELOG.md)
- [agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox](agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox)
- [agent-governance-python/agent-hypervisor/docs/sandbox-image.md](agent-governance-python/agent-hypervisor/docs/sandbox-image.md)
- [agent-governance-python/agent-hypervisor/pyproject.toml](agent-governance-python/agent-hypervisor/pyproject.toml)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/__init__.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py](agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py](agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py)
- [agent-governance-python/agent-hypervisor/tests/test_session_isolation.py](agent-governance-python/agent-hypervisor/tests/test_session_isolation.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_command_denylist.py](agent-governance-python/agent-hypervisor/tests/unit/test_command_denylist.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py](agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py](agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_sandbox_path.py](agent-governance-python/agent-hypervisor/tests/unit/test_sandbox_path.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py](agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py)
- [agent-governance-python/agent-mcp-governance/pyproject.toml](agent-governance-python/agent-mcp-governance/pyproject.toml)
- [agent-governance-python/agent-mesh/pyproject.toml](agent-governance-python/agent-mesh/pyproject.toml)
- [agent-governance-python/agent-os/pyproject.toml](agent-governance-python/agent-os/pyproject.toml)
- [agent-governance-python/agent-primitives/pyproject.toml](agent-governance-python/agent-primitives/pyproject.toml)
- [agent-governance-python/agent-rag-governance/pyproject.toml](agent-governance-python/agent-rag-governance/pyproject.toml)
- [agent-governance-python/agent-sre/pyproject.toml](agent-governance-python/agent-sre/pyproject.toml)

</details>



The Agent Hypervisor serves as the execution supervisor for autonomous AI agents, providing runtime isolation, privilege management, and transaction orchestration. While the **Core Policy Engine** handles deterministic policy decisions, the Hypervisor (implemented in the `agent-hypervisor` package) enforces these boundaries during live execution to prevent resource exhaustion, state corruption, and cascading failures in multi-agent environments [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:4-9]().

### System Architecture Overview

The Hypervisor operates as a middle layer between agent frameworks and the underlying infrastructure. It manages the lifecycle of **Shared Sessions**, where multiple agents interact within governed boundaries. Key runtime components include the `RingEnforcer` for resource-constrained access control [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:123-130]() and the `SessionIsolationManager` for directory-level sandboxing [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:110-115]().

Title: Agent Runtime Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language / Framework Space"
        User["Human User / Sponsor"]
        Framework["Agent Framework (LangChain/AutoGen/CrewAI)"]
    end

    subgraph "Code Entity Space: agent-governance-python/agent-hypervisor"
        RE["RingEnforcer [hypervisor/rings/enforcer.py]"]
        REM["RingElevationManager [hypervisor/rings/elevation.py]"]
        SIM["SessionIsolationManager [hypervisor/session/isolation.py]"]
        ARL["AgentRateLimiter [hypervisor/security/rate_limiter.py]"]
        BD["RingBreachDetector [hypervisor/rings/breach_detector.py]"]
        SS["SessionScope [hypervisor/session/isolation.py]"]
        TB["TokenBucket [hypervisor/security/rate_limiter.py]"]
    end

    User -->|Sponsors| Framework
    Framework -->|requests access| RE
    RE -->|checks| REM
    RE -->|enforces| SIM
    RE -->|monitors| BD
    RE -->|throttles| ARL
    ARL -->|uses| TB
    SIM -->|creates| SS
```
Sources: [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:123-130](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:110-115](), [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:13-20](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:49-59]()

---

### Execution Rings and Privilege Model
The toolkit implements an OS-inspired 4-tier privilege model. Agents are assigned to an `ExecutionRing` based on their trust score [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:43-51]().

*   **Ring 0 (Root):** Full system access. Standard agents are strictly forbidden from this ring [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:156-168]().
*   **Ring 1 (Privileged):** Requires high trust (0.90+) and SRE witness attestation [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:54-66]().
*   **Ring 2 (Standard):** Baseline for verified agents (0.60+ trust) [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:41-52]().
*   **Ring 3 (Sandbox):** Default for unverified agents; restricted network and filesystem access [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:82-88]().

The `AgentRateLimiter` enforces token-bucket limits per agent and per ring, ensuring higher-privilege rings receive more generous quotas [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:112-117](). The `RingEnforcer` further constrains resources like `max_concurrent_tools` and `subprocess_allowed` based on the active ring [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:59-89]().

For details, see [Execution Rings and Privilege Model](#5.1).

Sources: [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:59-89](), [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:41-66](), [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:112-117]()

---

### Saga Orchestration and Compensating Transactions
To handle complex, multi-step agent workflows, the Hypervisor utilizes the **Saga Pattern**. This ensures that if a multi-agent transaction fails mid-way, compensating actions are triggered to maintain system consistency. The orchestration layer manages sequences where steps define both execution and compensation logic. In the event of catastrophic agent failure, the `KillSwitch` can trigger compensation for all in-flight steps if no substitute agent is available [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:170-182]().

Title: Runtime Session Isolation Flow
```mermaid
sequenceDiagram
    participant A as Agent
    participant SIM as SessionIsolationManager [hypervisor/session/isolation.py]
    participant SS as SessionScope [hypervisor/session/isolation.py]
    
    A->>SIM: create_scope(session_id, agent_did, isolation_level)
    SIM->>SS: instantiate scope
    A->>SIM: check_access(session_id, path)
    SIM->>SS: is_path_allowed(path)
    Note over SS: Checks working_directory or granted_sessions
    SS-->>SIM: bool
    SIM-->>A: Access Decision (Fail-Closed)
```
Sources: [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:116-139](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:145-160](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:67-88]()

For details, see [Saga Orchestration and Compensating Transactions](#5.2).

---

### Session Management and Audit Trail
The Hypervisor manages the lifecycle of agent interactions through session objects and isolation scopes.
*   **Isolation Levels:** The `SessionIsolationManager` supports `SNAPSHOT`, `READ_COMMITTED`, and `SERIALIZABLE` levels [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:18-29]().
*   **Path Isolation:** Each session is assigned a scoped working directory under a base path (default `/var/agt/sessions`) [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:58-65]().
*   **Vector Clocks:** For distributed ordering and consistency, the `VectorClock` tracks logical time across agent interactions [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:26-33]().
*   **Cross-Session Access:** Under `READ_COMMITTED`, access to other sessions' data can be explicitly granted via `grant_cross_session_access` [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:161-175]().

For details, see [Session Management and Audit Trail](#5.3).

Sources: [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:18-29](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:116-143](), [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:26-40]()

---

### Runtime Responsibility Mapping

| Component | Responsibility | Code Entity |
|-----------|----------------|-------------|
| **Privilege Control** | Ring assignment & elevation | `RingElevationManager` [hypervisor/rings/elevation.py:19-20]() |
| **Resource Enforcement** | Resource-constrained ring checks | `RingEnforcer` [hypervisor/rings/enforcer.py:123-130]() |
| **Rate Limiting** | Token-bucket per agent/ring | `AgentRateLimiter` [hypervisor/security/rate_limiter.py:87-88]() |
| **Path Isolation** | Per-session working directories | `SessionScope` [hypervisor/session/isolation.py:49-59]() |
| **Access Control** | Fail-closed path validation | `SessionIsolationManager.check_access` [hypervisor/session/isolation.py:145-160]() |
| **Consistency** | Logical ordering of events | `VectorClock` [hypervisor/session/vector_clock.py]() |
| **Termination** | Secure session shutdown & handoff | `KillSwitch` [hypervisor/security/kill_switch.py:11-12]() |

Sources: [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:87-98](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:105-115](), [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:19-20](), [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:123-130]()

---

# Page: Execution Rings and Privilege Model

# Execution Rings and Privilege Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [action/README.md](action/README.md)
- [action/action.yml](action/action.yml)
- [agent-governance-dotnet/src/AgentGovernance/Hypervisor/KillSwitch.cs](agent-governance-dotnet/src/AgentGovernance/Hypervisor/KillSwitch.cs)
- [agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs](agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs)
- [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs](agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs)
- [agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs](agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/KillSwitchTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/KillSwitchTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/SandboxTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/SandboxTests.cs)
- [agent-governance-python/agent-discovery/src/agent_discovery/cli/main.py](agent-governance-python/agent-discovery/src/agent_discovery/cli/main.py)
- [agent-governance-python/agent-hypervisor/CHANGELOG.md](agent-governance-python/agent-hypervisor/CHANGELOG.md)
- [agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox](agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox)
- [agent-governance-python/agent-hypervisor/docs/sandbox-image.md](agent-governance-python/agent-hypervisor/docs/sandbox-image.md)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/__init__.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py](agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py](agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py](agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py)
- [agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py](agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py)
- [agent-governance-python/agent-hypervisor/tests/test_session_isolation.py](agent-governance-python/agent-hypervisor/tests/test_session_isolation.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_command_denylist.py](agent-governance-python/agent-hypervisor/tests/unit/test_command_denylist.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py](agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py](agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_sandbox_path.py](agent-governance-python/agent-hypervisor/tests/unit/test_sandbox_path.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py](agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py)
- [agent-governance-python/agent-mesh/tests/test_event_bus.py](agent-governance-python/agent-mesh/tests/test_event_bus.py)
- [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py](agent-governance-python/agent-sre/src/agent_sre/cost/guard.py)
- [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py](agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py)
- [agent-governance-rust/agentmesh/src/sandbox.rs](agent-governance-rust/agentmesh/src/sandbox.rs)
- [agent-governance-rust/agentmesh/src/sandbox_test.rs](agent-governance-rust/agentmesh/src/sandbox_test.rs)
- [agent-governance-rust/agentmesh/src/trust.rs](agent-governance-rust/agentmesh/src/trust.rs)
- [agent-governance-typescript/tests/sandbox.test.ts](agent-governance-typescript/tests/sandbox.test.ts)

</details>



The Agent Governance Toolkit employs a 4-tier execution ring model inspired by traditional operating system CPU rings. This model provides a graduated privilege system where an agent's capabilities are dynamically determined by its trust score, ensuring that low-trust or unverified agents operate within a restricted sandbox while highly trusted agents can perform administrative or system-level operations.

## 4-Tier Execution Ring Model

The toolkit categorizes agents into four distinct rings. As an agent's trust score (computed via the Identity and Access Trust Protocol - IATP) increases, it may be promoted to a higher-privilege ring.

| Ring | Name | Trust Score | Capabilities |
| :--- | :--- | :--- | :--- |
| **Ring 0** | **Root / System** | System-Only | Full system access, kernel-level operations, and administrative tool calls. |
| **Ring 1** | **Privileged** | > 0.95 + Consensus | Full network, full filesystem, subprocess allowed. |
| **Ring 2** | **Standard** | > 0.60 | Allowlisted network, scoped filesystem, subprocess allowed. |
| **Ring 3** | **Sandbox** | Default | No network, read-only filesystem, no subprocess. |

### Implementation and Enforcement
The model is defined in the `ExecutionRing` enumeration [agent-governance-python/agent-hypervisor/src/hypervisor/models.py:29-29](). In the hypervisor layer, these rings are used to determine rate limits and resource access [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:67-72](). Default limits for each ring (e.g., `RATE_LIMIT_RING_3`) are applied to the token buckets managed by the `AgentRateLimiter` [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:22-28]().

The `RingEnforcer` validates whether an agent's ring allows access to specific `ResourceType` categories (NETWORK, FILESYSTEM, SUBPROCESS, TOOL_EXECUTION) [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:22-29](). Ring-to-resource constraints are defined in the `RING_CONSTRAINTS` mapping [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:59-89]().

**Sources:** [agent-governance-python/agent-hypervisor/src/hypervisor/models.py:29-29](), [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:22-72](), [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:22-89]()

---

## Ring Elevation and Breach Detection

Privilege is not static. The `RingElevationManager` handles requests to move an agent to a higher ring for a specific duration [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:19-20]().

### Elevation Controls
*   **Trust Thresholds**: Elevation requires meeting specific `ELEVATION_TRUST_THRESHOLDS` [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:7-7](). For example, Ring 3 to Ring 2 requires a score of 0.6 [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:48-49]().
*   **TTL and Capping**: Elevations are temporary. The `RingElevationManager` enforces a `DEFAULT_TTL` [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:12-12]() and caps requests at `MAX_ELEVATION_TTL` [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:113-113]().
*   **Ring 0 Restriction**: Elevation to Ring 0 is explicitly forbidden via the elevation API to prevent privilege escalation to root [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:167-167]().
*   **Sponsorship**: Elevation to Ring 1 (Privileged) requires an external `attestation` token, often referred to as an SRE witness token [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:62-63]().
*   **Inheritance**: Child agents inherit parent ring - 1 (e.g., child of Ring 1 gets Ring 2) to prevent privilege escalation via spawning [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:88-91]().

### Breach Detection
The `RingBreachDetector` monitors for anomalous execution patterns [agent-governance-python/agent-hypervisor/src/hypervisor/rings/breach_detector.py:5-5]().
*   **Anomaly Scoring**: It tracks call frequency and detects breaches when agents attempt to bypass ring restrictions or exhibit high-frequency anomalous calls [agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py:115-166]().
*   **Circuit Breaker**: The detector can trip a circuit breaker for a specific `(agent_did, session_id)` pair if a breach is detected [agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py:154-154]().

**Sources:** [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py:7-91](), [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py:48-167](), [agent-governance-python/agent-hypervisor/src/hypervisor/rings/breach_detector.py:5-5](), [agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py:115-166]()

---

## Hardened Ring-3 Sandbox and Command Denylist

Ring-3 execution is enforced via a specialized Docker container (`Dockerfile.sandbox`) that employs a minimal-PATH strategy to prevent sandbox escapes [agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox]().

### Command Denylist Enforcement
The `RingEnforcer` includes a `check_command()` method for subprocess command validation [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:123-144]().
*   **DENIED_COMMANDS**: A global list of forbidden binaries including shells (`bash`, `sh`), network tools (`curl`, `wget`, `nc`), and compilers (`gcc`, `make`) [agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py:19-19]().
*   **Sanitization**: Matching is case-insensitive and strips shell metacharacters to prevent injection bypasses [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:123-144]().
*   **Result Detail**: Returns a `CommandCheckResult` indicating if the command is allowed and which denylist entry was matched [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:107-115]().

**Diagram: RingEnforcer Resource and Command Validation**
```mermaid
graph TD
    subgraph "RingEnforcer_check_resource"
        A["Request: ResourceType"] --> B{"Check RING_CONSTRAINTS"}
        B -- "Allowed" --> C["RingCheckResult(allowed=True)"]
        B -- "Denied" --> D["RingCheckResult(allowed=False)"]
    end

    subgraph "RingEnforcer_check_command"
        E["Request: Command String"] --> F["Strip Shell Metacharacters"]
        F --> G["Normalize Case"]
        G --> H{"In DENIED_COMMANDS?"}
        H -- "Yes" --> I["CommandCheckResult(allowed=False)"]
        H -- "No" --> J["CommandCheckResult(allowed=True)"]
    end
```
**Sources:** [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py:107-215](), [agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py:19-19]()

---

## Session Isolation and Resource Guarding

The privilege model is supported by strict session isolation and cost guarding to prevent cross-session data leakage and financial overruns.

### Isolation Levels
The `SessionIsolationManager` enforces three levels of isolation [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:105-110]():
1.  **SNAPSHOT**: Read-only point-in-time access; writes are local to the session scope [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:21-21]().
2.  **READ_COMMITTED**: Allows reading data from other sessions if explicit `granted_sessions` are provided [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:82-86]().
3.  **SERIALIZABLE**: Full isolation requiring `VectorClock` tracking for causal ordering [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:23-23]().

### CostGuard and Budgets
The `CostGuard` tracks per-task and per-agent costs, enforcing `per_agent_daily_limit` and `org_monthly_budget` [agent-sre/src/agent_sre/cost/guard.py:127-131]().
*   **Atomic Transactions**: `check_and_charge` fuses budget verification and cost reservation into a single locked transaction to prevent race conditions [agent-sre/src/agent_sre/cost/guard.py:195-197]().
*   **Kill Switch**: If an agent hits the `kill_switch_threshold` (defaulting to 95% of budget), the `CostGuard` can automatically set the `killed` status to `True` [agent-sre/src/agent_sre/cost/guard.py:134-161]().
*   **Anomaly Detection**: The `CostAnomalyDetector` uses Z-score analysis and a baseline of samples to identify suspicious spending spikes [agent-sre/tests/unit/test_cost_hardened.py:37-43]().

**Sources:** [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:18-110](), [agent-sre/src/agent_sre/cost/guard.py:120-203](), [agent-sre/tests/unit/test_cost_hardened.py:30-172](), [agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py:22-29]()

---

## Rate Limiting and Token Buckets

The `AgentRateLimiter` enforces execution frequency limits based on the assigned `ExecutionRing` [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:87-93]().

### Token Bucket Enforcement
*   **Per-Ring Capacity**: Higher rings are assigned more generous `capacity` and `refill_rate` [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:67-72]().
*   **Thread Safety**: All mutations to token buckets are guarded by a `threading.Lock` [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:111-111]().
*   **Collision Prevention**: Bucket keys use a tuple `(agent_did, session_id)` rather than a joined string to prevent DID colon collisions (e.g., `did:key:abc:s` vs `did:key:abc` + `s`) [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:115-125]().
*   **Stats Tracking**: The limiter tracks `total_requests` and `rejected_requests` per agent/session [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:76-85]().

**Diagram: Request Flow with Rate Limiting and Cost Guard**
```mermaid
sequenceDiagram
    participant A as "AI Agent"
    participant RL as "AgentRateLimiter"
    participant TB as "TokenBucket"
    participant CG as "CostGuard"

    A->>RL: check(agent_did, session_id, ring)
    RL->>TB: consume(cost=1.0)
    alt Tokens Available
        TB-->>RL: True
        RL->>CG: check_and_charge(agent_id, task_id, cost)
        alt Budget OK
            CG-->>RL: (Allowed, Reason, Alerts)
            RL-->>A: Allowed
        else Over Budget
            CG-->>RL: Rejected (Kill/Throttle)
            RL-->>A: Raise BudgetExceeded
        end
    else Limit Exceeded
        TB-->>RL: False
        RL-->>A: Raise RateLimitExceeded
    end
```

**Sources:** [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:37-155](), [agent-sre/src/agent_sre/cost/guard.py:187-203](), [agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py:153-167]()

---

## Sandbox Provider and Multi-Language Support

The toolkit provides abstract interfaces for sandboxed execution, allowing for backend-agnostic implementations across Rust, .NET, and Python.

### Sandbox Interface
The `SandboxProvider` trait (Rust) and `ISandboxProvider` interface (.NET) define the core lifecycle methods for sandboxed sessions [agent-governance-rust/agentmesh/src/sandbox.rs:158-201](), [agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs]().
*   **Session Lifecycle**: Includes `create_session`, `execute_code`, and `destroy_session` [agent-governance-rust/agentmesh/src/sandbox.rs:158-175]().
*   **Docker Backend**: Hardened Docker containers drop all capabilities (`--cap-drop ALL`), set `no-new-privileges`, and isolate network [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs:54-65]().

### Resource Constraints
Sandboxes are provisioned with specific resource limits defined in `SandboxConfig` [agent-governance-rust/agentmesh/src/sandbox.rs:84-91]():
*   **Memory**: Limited via `memory_mb` [agent-governance-rust/agentmesh/src/sandbox.rs:86-86]().
*   **CPU**: Limited via `cpu_limit` [agent-governance-rust/agentmesh/src/sandbox.rs:87-87]().
*   **Timeout**: Enforced per-execution via `timeout_seconds` [agent-governance-rust/agentmesh/src/sandbox.rs:85-85]().

**Diagram: Sandbox Session Lifecycle (Rust/Code Entities)**
```mermaid
graph LR
    subgraph "agentmesh::sandbox"
        A["SandboxProvider::create_session"] --> B["SessionHandle"]
        B --> C["SandboxProvider::execute_code"]
        C --> D["ExecutionHandle"]
        D --> E["SandboxResult"]
        E --> F["SandboxProvider::destroy_session"]
    end
```

**Sources:** [agent-governance-rust/agentmesh/src/sandbox.rs:82-201](), [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs:42-176](), [agent-governance-rust/agentmesh/src/sandbox_test.rs:9-178]()

---

## Kill Switch and Lifecycle Management

The toolkit provides mechanisms to terminate agents that violate policies or exhibit dangerous behavior.

### Kill Switch
The `KillSwitch` manages graceful termination with in-flight saga step handoff [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:153-169]().
*   **Handoff**: If a substitute agent is registered via `register_substitute`, the task is handed off [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:166-167]().
*   **Compensation**: If no substitute is available, `compensation_triggered` is set to `True` to undo in-flight operations [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:181-181]().

### Lifecycle States
Agent progression is managed by the `LifecycleManager`, which tracks states from `Provisioning` to `Decommissioned` [agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs]().
*   **Quarantine**: Agents suspected of a trust breach or ring violation can be moved to the `Quarantined` state [agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs:54-58]().
*   **Rotation**: Security-sensitive agents can enter a `Rotating` state for credential updates [agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs:159-162]().

**Sources:** [agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs:14-207](), [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py:153-210](), [agent-governance-python/agent-hypervisor/src/hypervisor/security/kill_switch.py:8-12]()

---

# Page: Saga Orchestration and Compensating Transactions

# Saga Orchestration and Compensating Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/README.md](agent-governance-dotnet/README.md)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernanceMcpServerBuilderExtensions.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernanceMcpServerBuilderExtensions.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernanceMcpServerOptionsSetup.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernanceMcpServerOptionsSetup.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernedMcpServerTool.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernedMcpServerTool.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceOptions.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceOptions.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceRuntime.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceRuntime.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs)
- [agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs](agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs)
- [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs](agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj](agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/McpGovernanceExtensionsTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/McpGovernanceExtensionsTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/OpaPolicyBackendAsyncTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/OpaPolicyBackendAsyncTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyBackendArgumentListTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyBackendArgumentListTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs)
- [agent-governance-python/agent-os/extensions/mcp-server/src/server.ts](agent-governance-python/agent-os/extensions/mcp-server/src/server.ts)
- [docs/packages/dotnet-sdk.md](docs/packages/dotnet-sdk.md)

</details>



This page documents the Saga orchestration subsystem used for managing multi-step agent transactions. It covers the implementation of forward execution, automatic compensation (rollback) on failure, retry logic with exponential backoff, and the integration with observability for distributed tracing.

## Overview

AI agents executing multi-step workflows face a classic distributed systems problem: partial state corruption when a middle step fails. The Saga pattern addresses this by pairing every forward action with a **compensating action** (undo logic).

The orchestration logic is implemented in the .NET SDK to ensure consistent transaction management for multi-agent shared sessions. It is a core feature of the `SagaOrchestrator` within the [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:126-126]() implementation.

### Key Components

| Component | Role |
| :--- | :--- |
| `SagaOrchestrator` | The core engine managing the lifecycle, execution, and compensation of sagas [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:126-126](). |
| `SagaStep` | Represents an individual unit of work with an `Execute` function and an optional `Compensate` delegate [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:51-97](). |
| `SagaState` | Enum representing the status of the transaction: `Pending`, `Executing`, `Committed`, `Compensating`, `Aborted`, `Escalated` [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:8-27](). |
| `StepState` | Tracks the status of an individual step within a saga (e.g., `Committed`, `Compensated`, `CompensationFailed`) [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:32-46](). |

**Sources:** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:8-126]()

---

## Saga Execution Lifecycle

The `SagaOrchestrator` executes steps sequentially via `ExecuteAsync`. If a step fails after exhausting its `MaxAttempts`, the orchestrator initiates a rollback by calling `CompensateAsync`, which executes the compensation actions of all previously successful steps in **reverse order** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:163-180]().

### Transaction Flow Diagram

The following diagram illustrates the transition from high-level transaction intent to specific code entities during a failure scenario.

**Saga Failure and Compensation Flow**
```mermaid
sequenceDiagram
    participant App as "Hypervisor / GovernanceKernel"
    participant Orch as "SagaOrchestrator"
    participant Step as "SagaStep (Current)"
    participant Prev as "SagaStep (Previous)"

    App->>Orch: "ExecuteAsync(saga, cancellationToken)"
    Note over Orch: "saga.State = SagaState.Executing"
    
    loop "Execution with Retries (MaxAttempts)"
        Orch->>Step: "Execute(cancellationToken)"
        alt "Success"
            Step-->>Orch: "StepState.Committed"
            Note over Orch: "Step.Result = result"
        else "Failure / Exception"
            Note over Orch: "attempt++"
            Note over Orch: "Backoff: 2^attempt seconds"
        end
    end

    alt "All Attempts Failed"
        Orch->>Orch: "CompensateAsync(saga, cancellationToken)"
        Note over Orch: "saga.State = SagaState.Compensating"
        loop "Reverse Order"
            Orch->>Prev: "Compensate(cancellationToken)"
            alt "Compensation Success"
                Prev-->>Orch: "StepState.Committed"
                Note over Orch: "Change to StepState.Compensated"
            else "Compensation Fails"
                Prev-->>Orch: "StepState.CompensationFailed"
                Note over Orch: "saga.State = SagaState.Escalated"
                Note over Orch: "Add to saga.FailedCompensations"
            end
        end
        Note over Orch: "saga.State = SagaState.Aborted (if not Escalated)"
    end

    Orch-->>App: "return bool (Success/Failure)"
```
**Sources:** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:163-180](), [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:193-215](), [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:96-96]()

---

## Saga States and Step Transitions

The system enforces strict state management for both the overall Saga and individual steps to ensure recovery and auditability.

### State Definitions

| State | Entity | Description |
| :--- | :--- | :--- |
| `Committed` | `StepState` | The specific step finished successfully and returned a result [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:39-39, 96-96](). |
| `Compensating`| `SagaState` | A failure occurred; the orchestrator is undoing previous steps [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:20-20](). |
| `Aborted` | `SagaState` | Compensation completed; the transaction is rolled back [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:23-23](). |
| `Escalated` | `SagaState` | **Critical State**: A compensation action failed. Requires manual intervention to resolve inconsistency [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:26-26](). |

### Concurrency and Locking
State mutations are protected by a per-saga `SyncRoot` lock to ensure thread safety during concurrent execution or cancellation [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:118-118](). The `SagaOrchestrator` uses these locks when updating `SagaState` or `StepState` [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:166-166, 197-197]().

**Sources:** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:8-46](), [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:118-119]()

---

## Implementation Details

### Step Execution and Retry Logic
The orchestrator manages step execution with built-in resilience:
1.  **Exponential Backoff Retries**: Transient failures trigger retries. The `ExecuteStepAsync` method uses `Task.Delay` with a backoff of `TimeSpan.FromSeconds(Math.Pow(2, attempt))` [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:208-208]().
2.  **Max Attempts**: Configured via `MaxAttempts` (default is 3). Legacy `MaxRetries` is supported as an alias for total attempts [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:69-80](). Tests verify that `MaxAttempts` correctly limits total tries [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs:80-97]().
3.  **Timeouts**: Steps are governed by a `Timeout` property (default 30s) and a `CancellationTokenSource` linked to the provided token [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:83-83]().
4.  **Result Storage**: The result of the `Execute` function is stored in `SagaStep.Result` upon successful completion [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:96-96]().

### Compensation Logic
The compensation logic is triggered upon a non-recoverable failure.
- **Compensate Delegate**: Each step defines an optional `Func<CancellationToken, Task>? Compensate` that reverses the forward action [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:93-93]().
- **Reverse Order**: The orchestrator iterates through `saga.Steps` in reverse, targeting only those with `StepState.Committed` [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:109-109](). This is validated in `Execute_LargeSaga_FailMiddle_CompensatesCorrectly` [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs:171-197]().
- **Escalation**: If a compensation delegate throws an exception, the action ID is added to `saga.FailedCompensations`, and the saga enters the `Escalated` state [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:111-111, 26-26]().

**Sources:** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:51-120](), [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs:55-226]()

---

## Code Entity Mapping

The following diagram maps the logical Saga components to their implementation classes and relationships within the .NET SDK.

**Entity-to-Code Mapping**
```mermaid
classDiagram
    class SagaOrchestrator {
        +CreateSaga() Saga
        +AddStep(Saga saga, SagaStep step)
        +ExecuteAsync(Saga saga, CancellationToken ct) Task~bool~
        -ExecuteStepAsync(Saga saga, SagaStep step, CancellationToken ct) Task~bool~
        -CompensateAsync(Saga saga, CancellationToken ct) Task
    }
    class Saga {
        +string Id
        +SagaState State
        +List~SagaStep~ Steps
        +List~string~ FailedCompensations
        +DateTime CreatedUtc
        +object SyncRoot
    }
    class SagaStep {
        +string ActionId
        +string AgentDid
        +StepState State
        +int MaxAttempts
        +TimeSpan Timeout
        +object Result
        +Func~CancellationToken, Task~object?~~ Execute
        +Func~CancellationToken, Task~? Compensate
    }
    class SagaState {
        <<enumeration>>
        Pending
        Executing
        Committed
        Compensating
        Aborted
        Escalated
    }

    SagaOrchestrator "1" --> "*" Saga : "manages"
    Saga "1" --> "*" SagaStep : "contains"
    SagaStep ..> StepState : "status"
    Saga ..> SagaState : "status"
```
**Sources:** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:8-120](), [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:126-142]()

---

## Distributed Tracing and Observability

The toolkit provides centralized OpenTelemetry (OTel) bootstrap for tracing agent transactions, including Saga execution spans.

### Telemetry and Auditing
While the .NET SDK provides the `SagaOrchestrator`, it integrates with the broader toolkit's observability patterns:
- **Audit Logging**: Successful and failed transactions are typically logged to the audit trail. In the MCP extension, tool calls are logged with outcomes like `SUCCESS` or `FAILURE` [agent-governance-python/agent-os/extensions/mcp-server/src/server.ts:188-212]().
- **Tracing**: Sagas generate distributed spans to track the lifecycle from `Pending` to `Committed` or `Aborted`.
- **Security in Tracing**: To prevent accidental plaintext telemetry export, exporters should enforce TLS for non-local endpoints.

**Sources:** [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:1-126]() (Orchestration logic), [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs:1-226]() (Validation and Retry testing), [agent-governance-python/agent-os/extensions/mcp-server/src/server.ts:188-212]() (Auditing integration example).

---

# Page: Session Management and Audit Trail

# Session Management and Audit Trail

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/src/AgentGovernance/Audit/AuditLogger.cs](agent-governance-dotnet/src/AgentGovernance/Audit/AuditLogger.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AuditLoggerTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/AuditLoggerTests.cs)
- [agent-governance-golang/packages/agentmesh/audit.go](agent-governance-golang/packages/agentmesh/audit.go)
- [agent-governance-golang/packages/agentmesh/audit_test.go](agent-governance-golang/packages/agentmesh/audit_test.go)
- [agent-governance-golang/packages/agentmesh/client.go](agent-governance-golang/packages/agentmesh/client.go)
- [agent-governance-golang/packages/agentmesh/client_test.go](agent-governance-golang/packages/agentmesh/client_test.go)
- [agent-governance-golang/packages/agentmesh/conflict.go](agent-governance-golang/packages/agentmesh/conflict.go)
- [agent-governance-golang/packages/agentmesh/conflict_test.go](agent-governance-golang/packages/agentmesh/conflict_test.go)
- [agent-governance-golang/packages/agentmesh/doc.go](agent-governance-golang/packages/agentmesh/doc.go)
- [agent-governance-golang/packages/agentmesh/identity.go](agent-governance-golang/packages/agentmesh/identity.go)
- [agent-governance-golang/packages/agentmesh/identity_test.go](agent-governance-golang/packages/agentmesh/identity_test.go)
- [agent-governance-golang/packages/agentmesh/lifecycle.go](agent-governance-golang/packages/agentmesh/lifecycle.go)
- [agent-governance-golang/packages/agentmesh/lifecycle_test.go](agent-governance-golang/packages/agentmesh/lifecycle_test.go)
- [agent-governance-python/agent-governance-toolkit-core/pyproject.toml](agent-governance-python/agent-governance-toolkit-core/pyproject.toml)
- [agent-governance-python/agent-hypervisor/CHANGELOG.md](agent-governance-python/agent-hypervisor/CHANGELOG.md)
- [agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox](agent-governance-python/agent-hypervisor/docker/Dockerfile.sandbox)
- [agent-governance-python/agent-hypervisor/docs/sandbox-image.md](agent-governance-python/agent-hypervisor/docs/sandbox-image.md)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/__init__.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/elevation.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py](agent-governance-python/agent-hypervisor/src/hypervisor/rings/enforcer.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/sandbox/__init__.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py](agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py)
- [agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py](agent-governance-python/agent-hypervisor/src/hypervisor/session/vector_clock.py)
- [agent-governance-python/agent-hypervisor/tests/test_session_isolation.py](agent-governance-python/agent-hypervisor/tests/test_session_isolation.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_command_denylist.py](agent-governance-python/agent-hypervisor/tests/unit/test_command_denylist.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py](agent-governance-python/agent-hypervisor/tests/unit/test_ring_enforcement.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py](agent-governance-python/agent-hypervisor/tests/unit/test_ring_improvements.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_sandbox_path.py](agent-governance-python/agent-hypervisor/tests/unit/test_sandbox_path.py)
- [agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py](agent-governance-python/agent-hypervisor/tests/unit/test_session_security.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/governance/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py](agent-governance-python/agent-mesh/src/agentmesh/governance/approval_bridge.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py](agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py](agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py](agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py)
- [agent-governance-python/agent-mesh/src/agentmesh/governance/trace_sink.py](agent-governance-python/agent-mesh/src/agentmesh/governance/trace_sink.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/sigstore_provenance.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/sigstore_provenance.py)
- [agent-governance-python/agent-mesh/tests/governance/test_stdout_audit_sink.py](agent-governance-python/agent-mesh/tests/governance/test_stdout_audit_sink.py)
- [agent-governance-python/agent-mesh/tests/governance/test_trace_sink.py](agent-governance-python/agent-mesh/tests/governance/test_trace_sink.py)
- [agent-governance-python/agent-mesh/tests/test_approval_bridge.py](agent-governance-python/agent-mesh/tests/test_approval_bridge.py)
- [agent-governance-python/agent-mesh/tests/test_govern_approval_coordinator.py](agent-governance-python/agent-mesh/tests/test_govern_approval_coordinator.py)
- [agent-governance-python/agent-mesh/tests/test_governance.py](agent-governance-python/agent-mesh/tests/test_governance.py)
- [agent-governance-python/agent-mesh/tests/test_stdout_audit.py](agent-governance-python/agent-mesh/tests/test_stdout_audit.py)
- [agent-governance-python/agent-mesh/tests/test_webhook_transport_wiring.py](agent-governance-python/agent-mesh/tests/test_webhook_transport_wiring.py)
- [agent-governance-python/agent-os/extensions/copilot/src/index.ts](agent-governance-python/agent-os/extensions/copilot/src/index.ts)
- [agent-governance-python/agent-os/tests/test_spec_audit_compliance_conformance.py](agent-governance-python/agent-os/tests/test_spec_audit_compliance_conformance.py)
- [agent-governance-python/agent-sre/src/agent_sre/anomaly/rogue_detector.py](agent-governance-python/agent-sre/src/agent_sre/anomaly/rogue_detector.py)
- [docs/adr/0032-agt-emits-trace-v01-trust-records.md](docs/adr/0032-agt-emits-trace-v01-trust-records.md)
- [docs/dependency-audits/2026-06-09-structlog-26-constraint-widen.md](docs/dependency-audits/2026-06-09-structlog-26-constraint-widen.md)
- [docs/specs/AUDIT-COMPLIANCE-1.0.md](docs/specs/AUDIT-COMPLIANCE-1.0.md)

</details>



The Agent Governance Toolkit provides a secure, multi-agent execution environment by managing the lifecycle of shared sessions and maintaining a tamper-proof audit trail. This system ensures that every agent action is authorized, ordered, and cryptographically verifiable across distributed runpoints.

## Session Lifecycle Management

The hypervisor and sandbox providers manage sessions through a deterministic state machine. Each session transitions through specific states to ensure that trust is established and resources are isolated.

### Session Lifecycle States
The toolkit defines a standardized lifecycle for agent sessions, typically managed within the hypervisor or sandbox providers. While implementation details vary by language, the conceptual flow follows:
*   **CREATED**: The session scope and unique identifiers are initialized.
*   **HANDSHAKING**: Mutual trust verification (IATP) and identity checks are in progress.
*   **ACTIVE**: The session is running and governed by the `PolicyEngine`.
*   **TERMINATING**: Resources are being reclaimed and final audit entries flushed.
*   **ARCHIVED**: The session history is moved to long-term storage or the audit sink is closed.

### Isolation and Resource Control
Sessions are enforced through a combination of containerization and path-based access control.
*   **Path Isolation**: The `SessionIsolationManager` creates a `SessionScope` with a unique `working_directory` under the base path [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:116-140]().
*   **Isolation Levels**: Supports `SNAPSHOT` (point-in-time reads), `READ_COMMITTED` (cross-session access with grants), and `SERIALIZABLE` (full isolation) [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:18-28]().
*   **Cross-Session Access**: Under `READ_COMMITTED`, a session can be explicitly granted access to another's data via `grant_access()` [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:90-98]().
*   **Fail-Closed Semantics**: If no scope exists for a `session_id`, access is denied by default [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:156-159]().

### Vector Clocks and Intent Locks
To manage distributed state and ordering, the toolkit utilizes causal tracking and locking mechanisms.
*   **Vector Clocks**: The `VectorClock` class implements standard component-wise comparison to detect concurrency. The `SERIALIZABLE` isolation level requires vector clocks to track causality across agents [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:30-32]().
*   **Intent Locks**: The `IntentLockManager` allows agents to acquire `READ`, `WRITE`, or `EXCLUSIVE` locks on resources. `SERIALIZABLE` sessions utilize these locks to prevent conflicting tool invocations [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:34-36]().

**Sources:**
* [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:18-88]()
* [agent-governance-python/agent-hypervisor/src/hypervisor/session/isolation.py:90-185]()

---

## Cryptographic Audit Trail

The toolkit implements a tamper-evident audit trail using hash-chaining and digital signatures (HMAC-SHA256 or Ed25519). This ensures that the history of governance decisions cannot be altered without detection.

### Audit Log Architecture
The `AuditLog` maintains an append-only chain of `AuditEntry` objects using a `MerkleAuditChain` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:3-8]().

| Feature | Implementation |
| :--- | :--- |
| **Hash Chaining** | Each entry contains a `previous_hash` linking it to the prior record [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:139-141](). |
| **Integrity Verification** | The `verify_hash()` method recomputes SHA-256 digests to detect tampering [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:192-204](). |
| **Signed Entries** | `SignedAuditEntry` adds an HMAC-SHA256 signature and a `content_hash` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:62-69](). |
| **Execution Context** | `_capture_env_context` snapshots `SANDBOX_ID`, `AGT_ENVIRONMENT`, and `OPENSHELL_COMPUTE_DRIVER` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:35-54](). |

### Verification Logic
Integrity is maintained through deterministic canonicalization:
1.  **Canonical JSON**: `SignedAuditEntry` uses `_canonical_payload()` with sorted keys to generate a stable hash input [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:143-169]().
2.  **Signature Verification**: `verify()` checks both the `content_hash` and the HMAC `signature` against the provided secret key using `hmac.compare_digest` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:187-202]().
3.  **Hash Chain Verification**: `HashChainVerifier` iterates through a sink to ensure every `previous_hash` matches the preceding entry's `content_hash`.

**Diagram: Audit Trail and Integrity Flow**
```mermaid
sequenceDiagram
    participant K as "GovernedCallable"
    participant L as "AuditLog"
    participant S as "AuditSink"
    participant V as "HashChainVerifier"

    K->>L: "log(event_type, agent_did, action)"
    L->>L: "Fetch MerkleAuditChain.last_hash"
    L->>L: "compute_hash(fields + previous_hash)" [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:172-190]
    L->>S: "write(SignedAuditEntry)" [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:36-38]
    Note over S: "Append-only storage (JSONL/SQLite)"
    
    rect "Verification Phase"
        V->>S: "Read entries"
        V->>V: "Recompute _canonical_payload()" [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:143-170]
        V->>V: "Verify HMAC signature (hmac.compare_digest)" [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:187-202]
        V->>V: "Check previous_hash == last_entry.content_hash"
        Note over V: "verify_integrity() returns (True, None)"
    end
```
**Sources:**
* [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:57-190]()
* [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:62-137]()
* [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:143-202]()

---

## Flight Recorder and Audit Sinks

The toolkit implements a "Flight Recorder" pattern using the `AuditSink` protocol for persistent, external backends.

### Structured Events
Audit entries capture extensive context for forensic reconstruction:
*   **Action Details**: `event_type`, `agent_did`, `action`, and `arguments_hash` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:92-104]().
*   **Governance Context**: `policy_decision`, `matched_rule`, and `policy_version` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:127-137]().
*   **Execution Enrichment**: `sandbox_id`, `environment`, and `compute_driver` are auto-populated from environment variables [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:161-170]().

### Portable Evidence (TRACE)
Per ADR 0032, AGT emits **TRACE v0.1 Trust Records** to provide portable, offline-verifiable evidence [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-44]().
*   **TRACEAuditSink**: A specialized sink that emits a signed JSON claim at session close [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-44]().
*   **Ed25519 Signatures**: Unlike the internal HMAC-chained logs, TRACE records use Ed25519 signatures, allowing regulators to verify the chain without access to internal HMAC secrets [docs/adr/0032-agt-emits-trace-v01-trust-records.md:8-13]().
*   **Content Coverage**: The record includes `tool_transcript.hash` (SHA-256 of the session's audit entries) and `policy.bundle_hash` [docs/adr/0032-agt-emits-trace-v01-trust-records.md:45-64]().

### Implementation Mapping
The toolkit maps high-level governance concepts to specific code entities across the monorepo:

**Diagram: Governance Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SESS["Session Lifecycle"]
        AUDIT["Audit Trail"]
        ISOL["Isolation Boundary"]
        FLIGHT["Flight Recorder"]
    end

    subgraph "Code Entity Space"
        SESS --> SessionScope["SessionScope (isolation.py)"]
        SESS --> IsolationLevel["IsolationLevel (isolation.py)"]
        
        AUDIT --> AuditLog["AuditLog (audit.py)"]
        AUDIT --> SignedAuditEntry["SignedAuditEntry (audit_backends.py)"]
        AUDIT --> AuditEntry_PY["AuditEntry (audit.py)"]
        AUDIT --> MerkleAuditChain["MerkleAuditChain (audit.py)"]
        
        ISOL --> SessionIsolationManager["SessionIsolationManager (isolation.py)"]
        ISOL --> _EnvContext["_EnvContext (audit.py)"]

        FLIGHT --> AuditSink["AuditSink (audit_backends.py)"]
        FLIGHT --> TRACEAuditSink["TRACEAuditSink (trace_sink.py)"]
        FLIGHT --> FileAuditSink["FileAuditSink (audit_backends.py)"]
    end
```

### Key Functions and Classes
*   **`AuditLog.log`**: High-level entry point to record an event [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:240-258]().
*   **`SignedAuditEntry.from_entry`**: Factory method to wrap a raw entry with cryptographic signatures [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:100-137]().
*   **`StdoutAuditSink.write`**: Flushes JSONL audit records to stdout, ensuring immediate persistence for container log drivers by calling `sys.stdout.flush()` [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:236-241]().
*   **`AuditEntry.compute_hash`**: Generates a SHA-256 digest of canonical fields for Merkle-chain linking [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:172-190]().
*   **`GovernedCallable.close_session()`**: Triggers the emission of the final TRACE record and closes the session audit sinks [agent-governance-python/agent-mesh/src/agentmesh/governance/govern.py:321-345]().

**Sources:**
* [agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py:172-204]()
* [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:32-55]()
* [agent-governance-python/agent-mesh/src/agentmesh/governance/audit_backends.py:228-245]()
* [docs/adr/0032-agt-emits-trace-v01-trust-records.md:42-91]()
* [docs/specs/AUDIT-COMPLIANCE-1.0.md:55-102]()

---

# Page: Agent SRE: Reliability and Observability

# Agent SRE: Reliability and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py)
- [agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py](agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py)
- [agent-governance-python/agent-mesh/README.md](agent-governance-python/agent-mesh/README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py](agent-governance-python/agent-mesh/src/agentmesh/cli/main.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py](agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py](agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py)
- [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py](agent-governance-python/agent-mesh/src/agentmesh/telemetry.py)
- [agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py](agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py)
- [agent-governance-python/agent-mesh/tests/test_otel_tracing.py](agent-governance-python/agent-mesh/tests/test_otel_tracing.py)
- [agent-governance-python/agent-os/README.md](agent-governance-python/agent-os/README.md)
- [agent-governance-python/agent-runtime/src/agent_runtime/__init__.py](agent-governance-python/agent-runtime/src/agent_runtime/__init__.py)
- [agent-governance-python/agent-sre/README.md](agent-governance-python/agent-sre/README.md)
- [agent-governance-python/agent-sre/docs/integration-guide.md](agent-governance-python/agent-sre/docs/integration-guide.md)
- [agent-governance-python/agent-sre/src/agent_sre/__init__.py](agent-governance-python/agent-sre/src/agent_sre/__init__.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py](agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py](agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py)
- [agent-governance-python/agent-sre/tests/test_tracing.py](agent-governance-python/agent-sre/tests/test_tracing.py)
- [docs/packages/agent-compliance.md](docs/packages/agent-compliance.md)
- [docs/packages/agent-hypervisor.md](docs/packages/agent-hypervisor.md)
- [docs/packages/agent-mesh.md](docs/packages/agent-mesh.md)
- [docs/packages/agent-os-vscode.md](docs/packages/agent-os-vscode.md)
- [docs/packages/agent-os.md](docs/packages/agent-os.md)
- [docs/packages/agent-sre.md](docs/packages/agent-sre.md)

</details>



Agent SRE is the reliability engineering layer of the Agent Governance Toolkit, designed to bring the discipline of Site Reliability Engineering (SRE) to the unique challenges of AI agent workloads. It applies proven SRE principles such as Service Level Objectives (SLOs), error budgets, chaos testing, progressive delivery, cost guardrails, and observability integrations to ensure AI agents operate reliably and transparently in production environments [agent-governance-python/agent-sre/README.md:3-7]().

This package addresses critical operational risks in AI systems, including cascading failures (ASI08), uncontrolled costs (ASI07), and lack of observability (ASI09), by providing primitives to define, measure, and enforce reliability targets [agent-governance-python/agent-sre/README.md:68-77](). It integrates deeply with core components such as Agent OS for governance enforcement, AgentMesh for identity and trust insights, and the Agent Hypervisor for runtime session management [agent-governance-python/agent-sre/docs/integration-guide.md:3-56]().

---

## Agent SRE Architecture and Code Entities

The architecture of Agent SRE encompasses multiple engines and integrations that work together to deliver reliability and observability across AI agents. The package is designed with an independence rule: core logic depends only on standard-library and widely-adopted infrastructure dependencies like `pydantic` and `pyyaml`, while vendor-specific observability platforms are handled via optional dependencies [agent-governance-python/agent-sre/README.md:48-56]().

### Agent SRE Component Map

```mermaid
graph TD
    subgraph "Agent SRE Engine [agent_sre]"
        SLO_C["SLO (class) [agent_sre/src/agent_sre/__init__.py]"] -->|"manages"| EB_T["ErrorBudget (class) [agent_sre/src/agent_sre/__init__.py]"]
        SLO_C -->|"aggregates"| SLI_I["SLI Indicators (TaskSuccessRate, PolicyCompliance, CostPerTask)"]
        SLO_T["load_slo_template (function)"] -->|"loads YAML"| SLO_C
        CG["CostGuard (class)"] -->|"enforces"| BUDGET["per_agent_daily_limit"]
    end

    subgraph "Persistence [agent_sre.slo.persistence]"
        MS["MeasurementStore (ABC)"]
        IMS["InMemoryMeasurementStore (class)"]
        SQS["SQLiteMeasurementStore (class)"]
        MS --- IMS
        MS --- SQS
    end

    subgraph "Delivery & Chaos [agent_sre]"
        CR["CanaryRollout (class)"] -->|"monitors"| RC["RollbackCondition (class)"]
        CE["ChaosExperiment (class)"] -->|"injects"| FT["Fault (class)"]
    end

    subgraph "Observability Sinks [agent_sre.integrations]"
        OTEL["OTelExporter [agent_sre/src/agent_sre/tracing/exporters.py]"]
        SENTRY["SentryExporter [agent_sre/src/agent_sre/integrations/sentry.py]"]
        LF["LangfuseExporter"]
    end

    SLO_C -.-> OTEL
    SLO_C -.-> SENTRY
    CR -.-> SLO_C
    CE -.-> SLO_C
    SLI_I --> MS
```

Sources:
[agent-governance-python/agent-sre/README.md:85-130](),
[agent-governance-python/agent-sre/docs/integration-guide.md:63-98](),
[agent-governance-python/agent-sre/src/agent_sre/__init__.py:1-20]()

---

## SLO Engine and Error Budgets

Agent SRE’s SLO engine enables precise definitions of reliability objectives by combining multiple Service Level Indicators (SLIs). Common indicators include `TaskSuccessRate`, `PolicyCompliance`, `HallucinationRate`, and `CostPerTask` [agent-governance-python/agent-sre/README.md:141-150](). These indicators feed into an `ErrorBudget` object that tracks allowable error tolerance over sliding windows [agent-governance-python/agent-sre/docs/integration-guide.md:141-149]().

To ensure measurements survive agent restarts, the toolkit provides a `MeasurementStore` abstraction. While `InMemoryMeasurementStore` is the default, production environments can use the `SQLiteMeasurementStore` for durable SLI tracking.

For detailed specification and usage, see [SLO Engine and Error Budgets](#6.1).

Sources:
[agent-governance-python/agent-sre/docs/integration-guide.md:7-34](),
[agent-governance-python/agent-sre/README.md:144-150]()

---

## Chaos Engineering and Fault Injection

To validate system resilience, Agent SRE incorporates a chaos framework designed to inject controlled faults into AI agent workflows. This allows teams to verify that their `Saga` compensation logic and circuit breakers function correctly under stress [agent-governance-python/agent-sre/README.md:77, 95]().

The chaos framework supports various fault modes:
- **Tool Timeouts**: Induces delays in specific tool calls to test agent patience and retry logic.
- **LLM Latency**: Simulates degradation in LLM provider response times to validate timeout handling.
- **Fault Injection**: Simulates tool failures to ensure the `SagaOrchestrator` correctly triggers `undo_api` calls.

For comprehensive coverage, see [Chaos Engineering and Fault Injection](#6.2).

Sources:
[agent-governance-python/agent-sre/README.md:95, 120-121]()

---

## Observability and Integrations

Agent SRE consolidates observability by collecting telemetry signals from across the toolkit ecosystem. It supports over 13 observability platforms as optional dependencies, including native OTLP export [agent-governance-python/agent-sre/README.md:49-50]().

The toolkit provides a centralized `bootstrap_otel()` function in `agentmesh.telemetry` to configure `TracerProvider` and `MeterProvider` for all components [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-41](). This bootstrap process reads configuration from standard environment variables like `OTEL_EXPORTER_OTLP_ENDPOINT` and `OTEL_SERVICE_NAME` [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:47-48]().

Key exporters include:
- `OTelExporter`: Native OpenTelemetry support for exporting agent-level traces with specific attributes like `agent.did`, `agent.trust_score`, and `policy.result` [agent-governance-python/agent-sre/docs/integration-guide.md:63-69]().
- `SentryExporter`: Captures incidents, exceptions, and SLO breaches. It supports both "Live mode" via a DSN and "Offline mode" for testing where events are stored in the `events` property [agent-governance-python/agent-sre/docs/integration-guide.md:73-133]().
- **Prometheus**: Exposed via a `/metrics` endpoint in the base server app, providing metrics like `agt_uptime_seconds` [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:47-66]().

### Telemetry Data Flow

```mermaid
graph LR
    subgraph "Agents & Kernel [agent_os]"
        KRN["StatelessKernel (Policy Events)"]
        MSH["AgentMesh (IATP Handshakes)"]
    end

    subgraph "Agent SRE [agent_sre]"
        TC["TraceCapture [agent_sre/docs/integration-guide.md:10]"]
        SLO["SLO Engine [agent_sre/src/agent_sre/__init__.py]"]
        BOOT["bootstrap_otel [agent_mesh/src/agentmesh/telemetry.py]"]
    end

    subgraph "Sinks [agent_sre.integrations]"
        OTEL["OTelExporter [agent_sre/src/agent_sre/tracing/exporters.py]"]
        SENTRY["SentryExporter [agent_sre/src/agent_sre/integrations/sentry.py]"]
        PROM["Prometheus /metrics [agent_mesh/src/agentmesh/server/__init__.py]"]
    end

    KRN --> TC
    MSH --> TC
    TC --> SLO
    SLO --> OTEL
    SLO --> SENTRY
    BOOT --> OTEL
    OTEL --> PROM
```

For implementation details and available integrations, see [Observability: OpenTelemetry, Prometheus, and Integrations](#6.3).

Sources:
[agent-governance-python/agent-sre/docs/integration-guide.md:58-160](),
[agent-governance-python/agent-sre/README.md:102-108](),
[agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-132](),
[agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:47-85]()

---

## Summary and Next Steps

Agent SRE provides a comprehensive package for improving AI agent reliability through:
- **SLOs and Error Budgets**: Defining what "reliable" means and tracking budget consumption [agent-governance-python/agent-sre/README.md:144-150]().
- **Cost Guardrails**: Limiting per-task and organizational spending to prevent runaway costs [agent-governance-python/agent-sre/README.md:75, 98]().
- **Chaos Testing**: Proactively identifying weaknesses in agent workflows [agent-governance-python/agent-sre/README.md:77]().
- **Unified Observability**: Integrating agent-specific signals into standard APM tools via OpenTelemetry and native exporters [agent-governance-python/agent-sre/docs/integration-guide.md:63-69](), [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-41]().

| Topic | Link |
|-------|------|
| SLO Engine and Error Budgets | [SLO Engine and Error Budgets](#6.1) |
| Chaos Engineering and Fault Injection | [Chaos Engineering and Fault Injection](#6.2) |
| Observability: OpenTelemetry, Prometheus, and Integrations | [Observability: OpenTelemetry, Prometheus, and Integrations](#6.3) |

Sources:
[agent-governance-python/agent-sre/README.md:60-77](),
[agent-governance-python/agent-sre/docs/integration-guide.md:1-5]()

---

# Page: SLO Engine and Error Budgets

# SLO Engine and Error Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/src/AgentGovernance/Hypervisor/KillSwitch.cs](agent-governance-dotnet/src/AgentGovernance/Hypervisor/KillSwitch.cs)
- [agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs](agent-governance-dotnet/src/AgentGovernance/Lifecycle/LifecycleManager.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/KillSwitchTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/KillSwitchTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/LifecycleManagerTests.cs)
- [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py](agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py)
- [agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py](agent-governance-python/agent-hypervisor/tests/test_rate_limiter.py)
- [agent-governance-python/agent-mesh/README.md](agent-governance-python/agent-mesh/README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py](agent-governance-python/agent-mesh/src/agentmesh/cli/main.py)
- [agent-governance-python/agent-mesh/tests/test_event_bus.py](agent-governance-python/agent-mesh/tests/test_event_bus.py)
- [agent-governance-python/agent-os/README.md](agent-governance-python/agent-os/README.md)
- [agent-governance-python/agent-sre/README.md](agent-governance-python/agent-sre/README.md)
- [agent-governance-python/agent-sre/docs/integration-guide.md](agent-governance-python/agent-sre/docs/integration-guide.md)
- [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py](agent-governance-python/agent-sre/src/agent_sre/cost/guard.py)
- [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py](agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py)
- [docs/packages/agent-compliance.md](docs/packages/agent-compliance.md)
- [docs/packages/agent-hypervisor.md](docs/packages/agent-hypervisor.md)
- [docs/packages/agent-mesh.md](docs/packages/agent-mesh.md)
- [docs/packages/agent-os-vscode.md](docs/packages/agent-os-vscode.md)
- [docs/packages/agent-os.md](docs/packages/agent-os.md)
- [docs/packages/agent-sre.md](docs/packages/agent-sre.md)

</details>



The SLO (Service Level Objective) Engine provides a framework for defining, measuring, and enforcing reliability targets for AI agents within the `agent-sre` package. It supports error budget calculation, burn rate alerts, cost guardrails, and circuit breaker patterns to maintain robustness under failure conditions. This page covers the definitions of SLOs and SLIs, the implementation of durable measurement persistence, burn rate alerting at multiple severity levels, the circuit breaker state machine, and the Grafana-based observability pipeline.

---

## SLO and SLI Definitions

The Agent SRE framework uses a precise modeling of **Service Level Indicators (SLI)** and **Service Level Objectives (SLO)**. The core philosophy is that AI agents fail non-deterministically, requiring reliability engineering adapted for non-binary outcomes [agent-governance-python/agent-sre/README.md:59-65]().

- **SLI (Service Level Indicator)**: A numeric measurement over time that quantifies some aspect of service reliability. The toolkit supports 7 SLI types [agent-governance-python/agent-sre/README.md:54-54]().
- **SLO (Service Level Objective)**: Combines one or more SLIs together with reliability targets and error budget thresholds to define a goal for overall system health [agent-governance-python/agent-sre/README.md:143-150]().

### Key Classes and Indicators

- **SLO**: The primary container for reliability targets, grouping multiple indicators and an `ErrorBudget` [agent-governance-python/agent-sre/README.md:143-150]().
- **Concrete SLIs**:
    - `TaskSuccessRate`: Measures the fraction of successfully completed tasks within a sliding window [agent-governance-python/agent-sre/docs/integration-guide.md:14-14]().
    - `PolicyCompliance`: Tracks adherence to governance rules, ensuring agents do not bypass security gates [agent-governance-python/agent-sre/docs/integration-guide.md:13-13]().
    - `CostPerTask`: Monitors financial efficiency and budget consumption [agent-governance-python/agent-sre/docs/integration-guide.md:32-33]().
    - `HallucinationRate`: Monitors the frequency of non-factual or grounded responses [agent-governance-python/agent-sre/README.md:141-141]().

### Concept to Code Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'95% of tasks must succeed over 24h'"]
        B["'Notify if budget exhausted'"]
        C["'Block if cost exceeds $2.00'"]
    end

    subgraph "Code Entity Space"
        A --> SLOClass["SLO (agent_sre.SLO)"]
        SLOClass --> TaskSuccessRate["TaskSuccessRate(target=0.95, window='24h')"]
        
        B --> EBTracker["ErrorBudget(total=0.01)"]
        EBTracker -- "Budget Exhausted" --> CB["CircuitBreaker (agent-sre architecture)"]

        C --> CG["CostGuard (agent_sre.cost.guard.CostGuard)"]
    end
```

Sources: 
[agent-governance-python/agent-sre/README.md:82-129](), 
[agent-governance-python/agent-sre/docs/integration-guide.md:8-20](),
[agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:120-125]()

---

## Error Budget Tracking and Persistence

The error budget abstracts how much unreliability can be tolerated. The engine tracks budget consumption as events are recorded via the `MeasurementStore` abstraction.

### Implementation Overview

- **Measurement Recording**: SLIs record discrete events via `append(name, value, timestamp, metadata)` which are then persisted to a backend.
- **Persistence Layers**:
    - **InMemory Store**: Thread-safe in-memory storage using locks to protect against torn state during concurrent agent execution.
    - **SQLite (Durable)**: Backend that preserves measurements across agent restarts. It includes strict validation checks to prevent path injection by resolving paths against safe roots like the system temp directory.

### Cost Guard and Anomaly Detection
The `CostGuard` class manages per-agent and per-task budgets [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:120-125](). It supports atomic `check_and_charge` operations to prevent race conditions where concurrent tasks might overshoot a daily limit [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py:160-171]().

- **CostAnomalyDetector**: Tracks a baseline of costs and flags spikes using Z-score thresholds [agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py:36-46]().
- **Budget Actions**: Supports `ALERT`, `THROTTLE`, and `KILL` actions when thresholds are breached [agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:17-23]().

Sources:
[agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:120-170](),
[agent-governance-python/agent-sre/tests/unit/test_cost_hardened.py:29-98]()

---

## Circuit Breaker and Trace Capture

To support failure isolation, the toolkit captures agent execution details in `TraceCapture` entities [agent-governance-python/agent-sre/docs/integration-guide.md:23-23](). This data feeds the SLO engine and the circuit breaker state machine.

- **TraceCapture**: Context manager that records spans for policy checks, tool calls, and LLM inferences [agent-governance-python/agent-sre/docs/integration-guide.md:23-34]().
- **Circuit Breaker States**:
    - **Closed**: Normal operation. Measurements flow to the SLO engine.
    - **Open**: Circuit is tripped due to budget exhaustion or cost limit violations [agent-governance-python/agent-sre/README.md:117-122](). Traffic is blocked to prevent cascading failures.
    - **Half-Open**: Trial state allowing limited traffic to verify recovery.

### Failure Isolation Data Flow

```mermaid
graph TD
    subgraph "Agent Execution"
        TC["TraceCapture (capture.py)"]
        SF["span.finish()"]
    end

    subgraph "SRE Control Plane"
        SLO["SLO Engine (agent_sre.SLO)"]
        EB["Error Budget (agent_sre.ErrorBudget)"]
        CB["Circuit Breaker (agent-sre architecture)"]
        CG["CostGuard (agent_sre.cost.guard.CostGuard)"]
    end

    TC -- "start_span()" --> SLO
    SF -- "record_task(success=True)" --> SLO
    SLO -- "Update Burn Rate" --> EB
    EB -- "Budget Exhausted" --> CB
    CG -- "Limit Exceeded" --> CB
    CB -- "Trip (Open State)" --> INC["Incident Manager (agent-sre)"]
```

Sources:
[agent-governance-python/agent-sre/README.md:82-129](), 
[agent-governance-python/agent-sre/docs/integration-guide.md:23-34](),
[agent-governance-python/agent-sre/src/agent_sre/cost/guard.py:120-136]()

---

## Burn Rate Alerts and Incident Management

Burn rate represents the speed at which the error budget is consumed relative to the SLO window. The engine supports distinct alerting levels and integration with external providers.

| Alert Level | Trigger Condition | Recommended Action |
|-------------|-------------------|-------------------|
| **Warning** | Elevated burn rate detected | Investigation of minor drift or latency spikes. |
| **Critical**| High burn rate | Immediate review of recent agent policy changes. |
| **Page**    | Budget exhaustion | Automated kill-switch (Circuit Breaker) activation and on-call notification. |

### Sentry Integration
The `SentryExporter` captures SLO breaches with full context, including budget remaining and burn rate [agent-governance-python/agent-sre/docs/integration-guide.md:154-160](). It supports both **Live mode** (via DSN) and **Offline mode** for testing [agent-governance-python/agent-sre/docs/integration-guide.md:73-78]().

### Rate Limiting and Token Buckets
The `AgentRateLimiter` enforces limits per agent and execution ring using `TokenBucket` primitives [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:87-98](). It ensures that even within a healthy budget, individual agents cannot overwhelm the system [agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:37-44]().

Sources:
[agent-governance-python/agent-sre/docs/integration-guide.md:71-160](),
[agent-governance-python/agent-hypervisor/src/hypervisor/security/rate_limiter.py:37-112]()

---

## Observability and Grafana Dashboards

Real-time monitoring is provided through integration with standard observability stacks and specialized VS Code views.

- **OpenTelemetry Export**: Agent traces include specific attributes like `agent.trust_score`, `agent.decision`, and `agent.policy_result` [agent-governance-python/agent-sre/docs/integration-guide.md:65-70]().
- **Grafana Dashboards**: Native support for Prometheus and Grafana to visualize P50/P95/P99 latency, policy compliance, and error budgets [docs/packages/agent-os-vscode.md:69-69]().
- **Governance Visualization Hub**: A unified dashboard in VS Code for real-time monitoring of SLOs, burn rates, and agent topology [docs/packages/agent-os-vscode.md:67-76]().
- **Real-time Status**: The VS Code status bar provides a visual indicator of connection state to the governance server: Live (green), Stale (yellow), and Disconnected (red) [docs/packages/agent-os-vscode.md:96-96]().

Sources:
[agent-governance-python/agent-sre/docs/integration-guide.md:58-70](), 
[docs/packages/agent-os-vscode.md:67-76](), [docs/packages/agent-os-vscode.md:92-98]()

---

# Page: Chaos Engineering and Fault Injection

# Chaos Engineering and Fault Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-contributor-guide.yml](.github/workflows/ai-contributor-guide.yml)
- [.github/workflows/ai-owasp-compliance.yml](.github/workflows/ai-owasp-compliance.yml)
- [.github/workflows/ai-release-notes.yml](.github/workflows/ai-release-notes.yml)
- [.github/workflows/ai-repo-health.yml](.github/workflows/ai-repo-health.yml)
- [.github/workflows/ai-security-scan.yml](.github/workflows/ai-security-scan.yml)
- [.github/workflows/ai-spec-drafter.yml](.github/workflows/ai-spec-drafter.yml)
- [agent-governance-python/agent-mesh/README.md](agent-governance-python/agent-mesh/README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py](agent-governance-python/agent-mesh/src/agentmesh/cli/main.py)
- [agent-governance-python/agent-os/README.md](agent-governance-python/agent-os/README.md)
- [agent-governance-python/agent-sre/README.md](agent-governance-python/agent-sre/README.md)
- [agent-governance-python/agent-sre/docs/integration-guide.md](agent-governance-python/agent-sre/docs/integration-guide.md)
- [docs/packages/agent-compliance.md](docs/packages/agent-compliance.md)
- [docs/packages/agent-hypervisor.md](docs/packages/agent-hypervisor.md)
- [docs/packages/agent-mesh.md](docs/packages/agent-mesh.md)
- [docs/packages/agent-os-vscode.md](docs/packages/agent-os-vscode.md)
- [docs/packages/agent-os.md](docs/packages/agent-os.md)
- [docs/packages/agent-sre.md](docs/packages/agent-sre.md)

</details>



Chaos Engineering in the Agent Governance Toolkit is a disciplined approach to proactively identify system weaknesses by injecting controlled faults and adversarial conditions. This practice validates the robustness and resilience of governance mechanisms such as the **Saga undo_api compensation logic**, **circuit breaker behavior**, and **behavior monitors** under realistic failure scenarios. Fault injection experiments are designed to simulate errors like tool timeouts, LLM latency spikes, cost anomalies, and cascading failures, allowing detection and remediation before affecting production workloads.

---

## ChaosExperiment Interface

The core abstraction for fault injection is the `ChaosExperiment` interface, which defines a repeatable, parameterized fault blast on target entities (agents, tools, infrastructure). These experiments describe the fault type, severity, schedule, target scope, and expected impact.

### Key Elements

- **ChaosEngine**: The primary subsystem for managing resilience tests. It encapsulates targets, duration, abort conditions, and a collection of faults [agent-governance-python/agent-sre/README.md:94-95]().
- **Fault Templates**: Represents a specific fault type with parameters defining the failure mode. There are 9 built-in fault templates including `tool_timeout`, `llm_latency`, and `error_injection` [agent-governance-python/agent-sre/README.md:53-54]().
- **AbortCondition**: Safety mechanism that monitors metrics (e.g., `error_rate`) and automatically stops an experiment if a threshold is breached to prevent excessive blast radius [agent-governance-python/agent-sre/README.md:98-99]().
- **Resilience Scoring**: After completion, experiments calculate an impact score based on baseline success rates, recovery time, and cost increases [agent-governance-python/agent-sre/README.md:120-121]().

### Lifecycle Data Flow

1. A `ChaosExperiment` is initialized with a target agent and a list of `Fault` objects.
2. The experiment is started, moving it into an active state via the `ChaosEngine` [agent-governance-python/agent-sre/README.md:94]().
3. Faults are injected into the system (e.g., wrapping tool calls or LLM requests) to measure impact on `SLO` metrics [agent-governance-python/agent-sre/README.md:119-120]().
4. The system monitors real-time metrics (success rate, latency, cost) via the `SLO Engine` [agent-governance-python/agent-sre/README.md:92-93]().
5. The `Incident Manager` correlates breaches and failures for postmortem analysis [agent-governance-python/agent-sre/README.md:98-99]().
6. Upon successful completion, a final resilience report is generated.

**Figure 1: Chaos Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant User as "SRE Engineer"
    participant Experiment as "ChaosEngine"
    participant Kernel as "StatelessKernel"
    participant SLO as "SLOEngine"
    
    User->>Experiment: "start()"
    Experiment->>Kernel: "inject_fault(FaultType)"
    Note right of Kernel: "Tool Timeout or LLM Latency"
    Kernel->>SLO: "record_event(success=False)"
    SLO->>Experiment: "get_metrics()"
    Experiment->>Experiment: "check_abort(metrics)"
    Note over Experiment: "If error_rate > 50%, stop"
    Experiment->>User: "complete(resilience_score)"
```

Sources:
- [agent-governance-python/agent-sre/README.md:53-57]()
- [agent-governance-python/agent-sre/README.md:92-100]()
- [agent-governance-python/agent-sre/README.md:119-123]()

---

## Chaos Library: Standard and Adversarial Fault Templates

The built-in chaos library provides a catalog of reusable fault injection templates targeting different system layers.

| Category | Template | Fault Logic | Validation Goal |
| :--- | :--- | :--- | :--- |
| **Tool Failures** | `tool_timeout` | Injects delays into tool execution | Validates Saga `undo_api` and retry logic [agent-governance-python/agent-sre/README.md:73](). |
| **LLM Performance** | `llm_latency` | Simulates slow LLM responses | Tests SLO latency alerting and circuit breakers [agent-governance-python/agent-sre/README.md:95](). |
| **Cost & Budget** | `cost_spike` | Simulates expensive tool/token usage | Validates `CostGuard` and per-task budgets [agent-governance-python/agent-sre/README.md:97](). |
| **Security** | `prompt_injection` | Injects adversarial payloads | Validates kernel-level defense against injection [agent-governance-python/agent-sre/README.md:76](). |
| **Infrastructure** | `trust_failure` | Simulates expired/revoked credentials | Tests IATP token refresh and fail-closed logic [docs/packages/agent-mesh.md:101-103](). |

### Resilience Calculation
The toolkit quantifies resilience by comparing performance under chaos against a baseline. The resilience scoring addresses **ASI10 — Inadequate Testing** by proving resilience through systematic fault injection [agent-governance-python/agent-sre/README.md:76]().

Sources:
- [agent-governance-python/agent-sre/README.md:53-55]()
- [agent-governance-python/agent-sre/README.md:69-77]()
- [docs/packages/agent-mesh.md:101-105]()

---

## Validating Governance Resilience Mechanisms

Chaos experiments act as testbeds to rigorously verify key reliability features of the toolkit:

### Saga Compensation Logic
By injecting `tool_timeout` faults during a multi-step transaction, the system verifies the compensation flow:
1. The step fails after the configured timeout.
2. The `SagaOrchestrator` transitions the saga to a compensating state [agent-governance-python/agent-sre/README.md:73]().
3. The `undo_api` for each committed step is executed in reverse order.
4. If compensation fails, the saga transitions to an escalated state for manual intervention.

### Circuit Breaker and SLO Integration
Chaos testing validates the `CircuitBreaker` state machine [agent-governance-python/agent-sre/README.md:95]():
- **Closed to Open**: Injected faults drive the `ErrorBudget` consumption [agent-governance-python/agent-sre/README.md:93](). When the burn rate exceeds thresholds, the circuit breaker opens.
- **Incident Correlation**: Fault-induced breaches are captured by the `Incident Manager` and exported via OpenTelemetry [agent-governance-python/agent-sre/README.md:98-102]().

### Cost Hardening Validation
Chaos experiments involving `cost_spike` faults validate the `CostGuard` [agent-governance-python/agent-sre/README.md:97](). These tests verify:
- **Anomaly Detection**: Correctly identifying spikes after a baseline is established.
- **Kill Switch Trigger**: When spend exceeds a defined threshold, the agent is automatically throttled or terminated [agent-governance-python/agent-sre/README.md:74]().

**Figure 2: Fault to Governance Mapping**
```mermaid
graph TD
    subgraph "Chaos Engineering Space"
        Fault["Fault (tool_timeout, cost_spike)"]
        Exp["ChaosEngine"]
        Abort["AbortCondition"]
    end

    subgraph "Governance Space"
        Saga["SagaOrchestrator"]
        CB["CircuitBreaker"]
        CG["CostGuard"]
        SLO["SLO Engine"]
    end

    Fault -->|induces failure| Saga
    Fault -->|induces spike| CG
    Saga -->|reports error| SLO
    CG -->|reports anomaly| SLO
    SLO -->|consumes budget| CB
    CB -->|trips| Exp
    Exp -->|checks| Abort
    Abort -->|stops| Exp
```

Sources:
- [agent-governance-python/agent-sre/README.md:73-77]()
- [agent-governance-python/agent-sre/README.md:84-100]()
- [agent-governance-python/agent-sre/README.md:119-129]()

---

## Adversarial Policy Testing

Chaos engineering extends into security testing of policy enforcement, using adversarial inputs as "faults" to validate kernel-level defenses. 

### Canary Rollouts and Regressions
The `CanaryRollout` system acts as a specialized chaos experiment for deployments [agent-governance-python/agent-sre/README.md:96](). 
- **Progressive Delivery**: Traffic is shifted incrementally (Shadow → 5% → 25% → 100%) while monitoring for regressions [agent-governance-python/agent-sre/README.md:96]().
- **Budget-Gated Rollout**: If the `Error Budget` is healthy, the canary proceeds; if exhausted, the rollout is blocked or reverted [agent-governance-python/agent-sre/README.md:117-118]().

### SLO Indicator Validation
Chaos experiments are used to validate custom `SLO` templates (e.g., `TaskSuccessRate`, `PolicyCompliance`) by ensuring they correctly capture specific failure modes [agent-governance-python/agent-sre/docs/integration-guide.md:8-14]().

**Figure 3: Adversarial Rollout Defense**
```mermaid
graph LR
    subgraph "Adversarial Chaos"
        V2["Agent v2 (Candidate)"]
        Hallucination["Hallucination Injection"]
    end

    subgraph "Rollout Defense"
        Canary["Canary (agent_sre.delivery)"]
        Rollback["Rollback Action"]
        V1["Agent v1 (Stable)"]
    end

    V2 -->|Metrics| Canary
    Hallucination -->|Regresses| V2
    Canary -->|Threshold Breached| Rollback
    Rollback -->|Revert to| V1
```

Sources:
- [agent-governance-python/agent-sre/README.md:96]()
- [agent-governance-python/agent-sre/README.md:117-120]()
- [agent-governance-python/agent-sre/docs/integration-guide.md:8-15]()

---

## Mapping Natural Language Concepts to Code Entities

**Figure 4: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Chaos Experiment"]
        NL2["Fault Injection"]
        NL3["Canary Rollout"]
        NL4["Policy Compliance"]
        NL5["Cost Guard"]
    end

    subgraph "Code Entity Space"
        CE1["ChaosEngine (agent_sre.README)"]
        CE2["Fault Templates (agent_sre.README)"]
        CE3["Canary (agent_sre.delivery)"]
        CE4["PolicyCompliance (agent_sre.slo.indicators)"]
        CE5["CostGuard (agent_sre.README)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
```

Sources:
- [agent-governance-python/agent-sre/README.md:92-97]()
- [agent-governance-python/agent-sre/docs/integration-guide.md:9-13]()

---

## Summary of Chaos Faults and Validation

| Fault Method | Targeted Component | Validation Logic |
| :--- | :--- | :--- |
| `tool_timeout` | `SagaOrchestrator` | Ensures compensation triggers and retry backoff is observed [agent-governance-python/agent-sre/README.md:73](). |
| `llm_latency` | `SLO Engine` | Validates p99 latency indicators and SLO alerting [agent-governance-python/agent-sre/README.md:95](). |
| `cost_spike` | `Cost Guard` | Verifies `CostGuard` per-task budget enforcement [agent-governance-python/agent-sre/README.md:97](). |
| `trust_failure` | `IATP Handshake` | Verifies that trust scores correctly influence SLO health [agent-governance-python/agent-sre/README.md:127](). |
| `policy_violation` | `PolicyCompliance` | Ensures compliance rate drops trigger circuit breaker [agent-governance-python/agent-sre/docs/integration-guide.md:12-14](). |

Sources:
- [agent-governance-python/agent-sre/README.md:116-130]()
- [agent-governance-python/agent-sre/docs/integration-guide.md:7-20]()

---

# Page: Observability: OpenTelemetry, Prometheus, and Integrations

# Observability: OpenTelemetry, Prometheus, and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py](agent-governance-python/agent-hypervisor/src/hypervisor/__init__.py)
- [agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py](agent-governance-python/agent-mcp-governance/src/agent_mcp_governance/__init__.py)
- [agent-governance-python/agent-mesh/README.md](agent-governance-python/agent-mesh/README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py](agent-governance-python/agent-mesh/src/agentmesh/cli/main.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py](agent-governance-python/agent-mesh/src/agentmesh/observability/_tls_utils.py)
- [agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py](agent-governance-python/agent-mesh/src/agentmesh/observability/tracing.py)
- [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py](agent-governance-python/agent-mesh/src/agentmesh/telemetry.py)
- [agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py](agent-governance-python/agent-mesh/tests/test_otel_bootstrap.py)
- [agent-governance-python/agent-mesh/tests/test_otel_tracing.py](agent-governance-python/agent-mesh/tests/test_otel_tracing.py)
- [agent-governance-python/agent-os/README.md](agent-governance-python/agent-os/README.md)
- [agent-governance-python/agent-runtime/src/agent_runtime/__init__.py](agent-governance-python/agent-runtime/src/agent_runtime/__init__.py)
- [agent-governance-python/agent-sre/README.md](agent-governance-python/agent-sre/README.md)
- [agent-governance-python/agent-sre/docs/integration-guide.md](agent-governance-python/agent-sre/docs/integration-guide.md)
- [agent-governance-python/agent-sre/src/agent_sre/__init__.py](agent-governance-python/agent-sre/src/agent_sre/__init__.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py](agent-governance-python/agent-sre/src/agent_sre/tracing/_tls_utils.py)
- [agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py](agent-governance-python/agent-sre/src/agent_sre/tracing/exporters.py)
- [agent-governance-python/agent-sre/tests/test_tracing.py](agent-governance-python/agent-sre/tests/test_tracing.py)
- [docs/packages/agent-compliance.md](docs/packages/agent-compliance.md)
- [docs/packages/agent-hypervisor.md](docs/packages/agent-hypervisor.md)
- [docs/packages/agent-mesh.md](docs/packages/agent-mesh.md)
- [docs/packages/agent-os-vscode.md](docs/packages/agent-os-vscode.md)
- [docs/packages/agent-os.md](docs/packages/agent-os.md)
- [docs/packages/agent-sre.md](docs/packages/agent-sre.md)

</details>



This page details the observability stack for the Agent Governance Toolkit (AGT). It covers the integration of distributed tracing via OpenTelemetry, metric collection with Prometheus, and specialized SRE integrations like Sentry and OpenLit. The architecture is designed to provide high-fidelity monitoring of agent lifecycles, policy enforcement, and multi-step transactions.

## 1. OpenTelemetry Integration

The toolkit utilizes OpenTelemetry (OTel) for distributed tracing and metrics across all governance components. It provides a centralized bootstrap mechanism to ensure consistent resource attributes (like Agent DID and Sandbox ID) across spans and metrics.

### 1.1. Centralized OTel Bootstrap
The `bootstrap_otel()` function in `agentmesh.telemetry` serves as the primary entry point for configuring OTel providers [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-65]().

*   **Resource Attributes**: Automatically attaches `service.name`, `service.version`, `agent.did`, and `sandbox.id` to all telemetry data [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:102-111]().
*   **Transport Security**: The exporter enforces TLS for non-local endpoints, raising a `ValueError` if plaintext `http://` is used for remote collectors [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:144-157]().
*   **Protocols**: Supports OTLP export via gRPC or HTTP for integration with platforms like Langfuse, LangSmith, Arize, and OpenLit [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:168-180]().
*   **Check Mechanism**: The `is_bootstrapped()` function allows components to verify if the telemetry layer is active [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:187-189]().

### 1.2. Governance Instrumentation
Instrumentation provides decorators and context managers for tracing critical governance operations. Key events such as trust verification and policy evaluation are captured to provide a complete audit trail of agent decisions.

*   **Semantic Conventions**: The toolkit defines specific agent-centric attributes such as `agent.did`, `agent.trust_score`, `agent.policy.decision`, and `agent.tool.name` [agent-governance-python/agent-sre/docs/integration-guide.md:65-69]().
*   **Trace Capture**: The `TraceCapture` class in `agent_sre.replay.capture` records execution traces including `POLICY_CHECK`, `TOOL_CALL`, and `DELEGATION` spans [agent-governance-python/agent-sre/docs/integration-guide.md:23-34]().
*   **Trust Handshakes**: Handshake processes are instrumented to monitor authentication latency and recording attributes like `trust_score` and `verified` status [agent-governance-python/agent-sre/docs/integration-guide.md:49-55]().

### 1.3. Distributed Tracing Flow
Agent-level traces are exported alongside infrastructure traces, enriched with agent-specific attributes like `agent.trust_score`, `agent.decision`, and `agent.policy_result` [agent-governance-python/agent-sre/docs/integration-guide.md:65-69]().

**Diagram: Telemetry Bootstrap and Flow**
```mermaid
sequenceDiagram
    participant App as "Agent Application"
    participant BT as "agentmesh.telemetry.bootstrap_otel"
    participant SDK as "opentelemetry.sdk"
    participant Coll as "OTLP Collector"

    App->>BT: "bootstrap_otel(service_name='my-agent')"
    BT->>SDK: "TracerProvider(resource=Resource(agent.did))" [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:115]
    BT->>SDK: "MeterProvider(resource=Resource(agent.did))" [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:122]
    App->>App: "agent_sre.replay.capture.TraceCapture()"
    App->>SDK: "start_span('POLICY_CHECK')" [agent-governance-python/agent-sre/docs/integration-guide.md:24]
    SDK->>Coll: "Export OTLP (agent.trust_score, agent.policy.decision)" [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:182]
```
Sources: [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-182](), [agent-governance-python/agent-sre/docs/integration-guide.md:23-70]()

---

## 2. Prometheus Metrics Collector

The toolkit exposes Prometheus metrics for both individual components and the runtime supervisor.

### 2.1. SLI/SLO Metrics
The `agent-sre` package generates metrics based on 7 types of Service Level Indicators (SLIs) [agent-governance-python/agent-sre/README.md:54]().

*   **Indicator Types**: Includes `TaskSuccessRate`, `PolicyCompliance`, `CostPerTask`, and `HallucinationRate` [agent-governance-python/agent-sre/docs/integration-guide.md:8-14]().
*   **Error Budgets**: Metrics feed into the `ErrorBudgetTracker`, which triggers circuit breakers when the burn rate exceeds thresholds [agent-governance-python/agent-sre/README.md:92-96]().

### 2.2. Component Metrics Endpoint
Components built with the toolkit can expose a `/metrics` endpoint for Prometheus scraping via `create_base_app` [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:26-48]().

*   **Base Metrics**: Standard metrics include `agt_uptime_seconds` with component-specific labels [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:61-66]().
*   **Health Checks**: Provides `/healthz` (liveness) and `/readyz` (readiness) endpoints for Kubernetes orchestration [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:39-46]().

Sources: [agent-governance-python/agent-sre/README.md:52-57](), [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:26-85](), [agent-governance-python/agent-sre/docs/integration-guide.md:8-14]()

---

## 3. SRE and Security Integrations

### 3.1. Sentry Integration
Agent SRE includes a native `SentryExporter` for capturing incidents, exceptions, and SLO breaches [agent-governance-python/agent-sre/docs/integration-guide.md:73-78]().

*   **Live vs. Offline Mode**: Supports live event transmission via DSN or an offline mode for testing where events are stored in memory [agent-governance-python/agent-sre/docs/integration-guide.md:88-133]().
*   **SLO Breaches**: When an SLO is breached, the `capture_slo_breach` method sends context including `burn_rate` and `budget_remaining` to Sentry [agent-governance-python/agent-sre/docs/integration-guide.md:154-160]().

### 3.2. Reliability Observability Architecture
The observability stack bridges the gap between agent logic and operational backends, ensuring that non-deterministic agent failures (such as cascading failures or budget exhaustion) are visible to SRE teams.

**Diagram: Observability Data Flow to Backends**
```mermaid
graph TD
    subgraph Instrumentation["Code Entity Space"]
        OTEL["agentmesh.telemetry.bootstrap_otel()"]
        SRE_SLO["agent_sre.SLO"]
        SRE_TRACE["agent_sre.replay.capture.TraceCapture"]
        SENTRY["agent_sre.integrations.sentry.SentryExporter"]
        SERVER["agentmesh.server.create_base_app()"]
    end

    subgraph Logic["SRE Engine"]
        EB["agent_sre.ErrorBudget"]
        CB["hypervisor.security.kill_switch.KillSwitch"]
        INC["agent_sre.IncidentManager"]
    end

    subgraph Physical["Physical Output"]
        PROM["Prometheus /metrics"]
        JAEGER["OTLP / Jaeger (Traces)"]
        SENTRY_API["Sentry Dashboard"]
        GRAF["Grafana Dashboards"]
        PD["PagerDuty Alerts"]
    end

    OTEL --> JAEGER
    SRE_TRACE --> JAEGER
    SRE_SLO --> EB
    EB --> CB
    EB --> PROM
    SERVER --> PROM
    PROM --> GRAF
    INC --> SENTRY
    SENTRY --> SENTRY_API
    EB -->|Burn Rate High| PD
```
Sources: [agent-governance-python/agent-sre/README.md:85-130](), [agent-governance-python/agent-sre/docs/integration-guide.md:60-117](), [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-132](), [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:26-85]()

---

## 4. Summary of Observability Entities

| Entity | Code Implementation | Role |
| :--- | :--- | :--- |
| **OTel Bootstrap** | `agentmesh.telemetry.bootstrap_otel` | Configures Tracer/Meter Providers with AGT resource attributes [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-65]() |
| **SLO Engine** | `agent_sre.SLO` | Defines and tracks agent-specific reliability targets [agent-governance-python/agent-sre/docs/integration-guide.md:143-148]() |
| **Sentry Exporter** | `agent_sre.integrations.sentry.SentryExporter` | Captures incidents and SLO breaches for alerting [agent-governance-python/agent-sre/docs/integration-guide.md:91-98]() |
| **Trace Capture** | `agent_sre.replay.capture.TraceCapture` | High-fidelity recording of policy checks and tool calls [agent-governance-python/agent-sre/docs/integration-guide.md:23-24]() |
| **Metrics Server** | `agentmesh.server.create_base_app` | Exposes Prometheus `/metrics` and health endpoints [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:26-48]() |

Sources: [agent-governance-python/agent-mesh/src/agentmesh/telemetry.py:32-65](), [agent-governance-python/agent-sre/docs/integration-guide.md:23-117](), [agent-governance-python/agent-mesh/src/agentmesh/server/__init__.py:26-85]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py](agent-governance-python/agent-os/src/agent_os/integrations/__init__.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/base.py](agent-governance-python/agent-os/src/agent_os/integrations/base.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py)
- [agent-governance-python/agent-os/tests/nexus/test_client.py](agent-governance-python/agent-os/tests/nexus/test_client.py)
- [agent-governance-python/agent-os/tests/nexus/test_escrow.py](agent-governance-python/agent-os/tests/nexus/test_escrow.py)
- [agent-governance-python/agent-os/tests/nexus/test_registry.py](agent-governance-python/agent-os/tests/nexus/test_registry.py)
- [agent-governance-python/agent-os/tests/test_async_adapters.py](agent-governance-python/agent-os/tests/test_async_adapters.py)
- [agent-governance-python/agent-os/tests/test_base_runtime_module_wiring.py](agent-governance-python/agent-os/tests/test_base_runtime_module_wiring.py)
- [agent-governance-python/agent-os/tests/test_bedrock_adapter.py](agent-governance-python/agent-os/tests/test_bedrock_adapter.py)
- [agent-governance-python/agent-os/tests/test_google_adk_adapter.py](agent-governance-python/agent-os/tests/test_google_adk_adapter.py)
- [agent-governance-python/agent-os/tests/test_langchain_middleware.py](agent-governance-python/agent-os/tests/test_langchain_middleware.py)
- [agent-governance-python/agent-os/tests/test_pii_patterns.py](agent-governance-python/agent-os/tests/test_pii_patterns.py)
- [agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml](agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml)

</details>



The Agent Governance Toolkit is designed to be framework-agnostic, providing a unified governance layer that can be injected into multiple AI agent orchestration systems. It realizes this goal through a tiered integration strategy:

- **Adapters** for in-process Python agent frameworks (LangChain, AutoGen, CrewAI, etc.).
- **Bridges** for network-level transport protocols (MCP, A2A, gRPC).
- **Extensions** for embedding governance in IDEs and developer tools (Copilot, Claude Code).
- **Platform Nodes** for visual and low-code orchestration (Haystack, LangGraph, Flowise).
- **RL Training Hooks** for reinforcement learning environments (Agent Lightning).

This page provides a high-level overview of these integration approaches and links to detailed child pages for each category.

---

## Integration Architecture

The core of the integration architecture is the `BaseIntegration` class [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111]() and its specialized implementations. These act as a centralized governance engine enforcing policies specified by a `GovernancePolicy` [agent-governance-python/agent-os/src/agent_os/integrations/base.py:153-177](). 

Modern integrations (v5.0+) route policy decisions through the `AdapterRuntimeBridge` [agent-governance-python/agent-os/src/agent_os/integrations/_v5_runtime_bridge.py:51-54](), which connects framework-specific hooks to the ACS-backed `AgtRuntime` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:10-22](). To avoid significant cold-start penalties from heavy AI SDKs, the toolkit uses a lazy loading mechanism via `_LAZY_ADAPTER_MAP` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:68-115]().

### Framework-to-Kernel Integration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Intent & Policies"]
    end

    subgraph "CodeEntitySpace"
        subgraph "PythonFrameworks"
            LC["langchain.agents"]
            AG["autogen_core"]
            CAI["crewai.hooks"]
            GADK["google.adk.agents"]
            SK["semantic_kernel.Kernel"]
            AWSB["boto3.client('bedrock-agent-runtime')"]
        end

        subgraph "GovernanceAdapters"
            LCA["LangChainKernel"]
            AGA["AutoGenKernel"]
            CAIA["CrewAIKernel"]
            GADKA["GoogleADKKernel"]
            SKW["SemanticKernelWrapper"]
            BK["BedrockKernel"]
        end

        BINT["BaseIntegration"]
        AV5B["AdapterRuntimeBridge"]
        PII["PII_PATTERNS"]
        RL["RateLimiter"]
    end

    User --> LC
    User --> AG
    User --> CAI

    LC --> LCA
    AG --> AGA
    CAI --> CAIA
    GADK --> GADKA
    SK --> SKW
    AWSB --> BK

    LCA & AGA & CAIA & GADKA & SKW & BK -- inherits --> BINT
    LCA & AGA & CAIA & GADKA & SKW & BK -- uses --> AV5B
    BINT --> PII
    BINT --> RL
```
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111](), [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-126](), [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189-199](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109](), [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158]()

---

## Python Framework Adapters

The toolkit embeds governance logic into popular Python-based agent frameworks through specialized adapter classes. These adapters perform the following key functions:

- **Intercept and govern tool calls** via `pre_tool_call` and `post_tool_call` hooks.
- **Apply content filtering** on model inputs and outputs using shared `PII_PATTERNS` [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111]().
- **Implement budget tracking** for tokens and tool call counts via `TokenBudgetTracker` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:171-171]().
- **Support human-in-the-loop** escalation via an `approval_resolver` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:176-176]().

### Supported Python Frameworks

- **LangChain:** via `LangChainKernel` using `as_middleware()` for native `AgentMiddleware` integration [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127]().
- **AutoGen:** via `AutoGenKernel` using `as_handler()` for `GovernanceInterventionHandler` hooks (`on_send`, `on_publish`, `on_response`) [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-126]().
- **CrewAI:** via `CrewAIKernel` using `as_hooks()` to register `before_tool_call` and `before_llm_call` decorators [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-117]().
- **Google ADK:** via `GoogleADKKernel` using `as_plugin()` for the 12 ADK lifecycle hooks or `get_callbacks()` for tool governance [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189-199]().
- **Semantic Kernel:** via `SemanticKernelWrapper` providing governance for function invocations and plugin loading [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109]().
- **AWS Bedrock:** via `BedrockKernel` wrapping the `boto3` Bedrock Agent Runtime client to enforce tool allow/block-lists and rate limiting [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158]().
- **Pydantic AI:** via `PydanticAIKernel` and `PydanticAIGovernanceCapability` for model-agnostic tool governance [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:108-109]().
- **LlamaIndex:** Integrated via the `llamaindex_agentmesh` package [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml:6-8]().

For detailed usage, see [Python Framework Adapters (LangChain, AutoGen, CrewAI, LlamaIndex, Pydantic AI)](#7.1).

---

## Protocol Bridges and Middleware

For cross-agent communication and network-level governance, the toolkit provides bridges that enforce identity and trust at the transport layer.

- **Model Context Protocol (MCP):** Includes `TrustGatedMCPServer` and `TrustGatedMCPClient` for secure tool discovery and execution.
- **A2A Protocol:** `A2AGovernanceAdapter` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:71-71]() implements the Identity and Access Trust Protocol (IATP) for peer-to-peer negotiation.
- **Django Middleware:** `AgentTrustMiddleware` intercepts HTTP requests to verify `X-Agent-DID` and `X-Agent-Signature` headers.

For implementation details, see [Protocol Bridges: MCP, A2A, gRPC, and Django Middleware](#7.2).

---

## IDE and Editor Extensions

The toolkit integrates governance into the developer's environment to provide real-time policy linting and compliance checking.

- **GitHub Copilot:** `@agentos` chat commands for reviewing agent code and validating policies.
- **Claude Code:** MCP-based tools like `agt_policy_status` and `agt_policy_check_text` for in-session governance.
- **CLI Tools:** The `agt-copilot` and `agt-antigravity` packages provide installers and diagnostic tools for editor plugins.

For installation instructions, see [IDE and Editor Extensions (Copilot, Claude Code, VS Code, Cursor, GitHub CLI, Antigravity, OpenCode)](#7.3).

---

## Visual and Low-Code Platform Integrations

Governance is exposed as pluggable components for visual pipeline builders.

- **Haystack:** Components like `GovernancePolicyChecker`, `TrustGate`, and `AuditLogger` enable drag-and-drop governance in Haystack pipelines [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml:1-15]().
- **LangGraph:** `TrustGate` and `PolicyCheckpoint` nodes for stateful graph governance via `LangGraphKernel` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:92-92]().
- **Flowise/Langflow:** Specialized governance and audit nodes for low-code flow orchestration [agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml:1-15]().

For detailed usage, see [Visual and Low-Code Platform Integrations (Flowise, Langflow, Haystack, Mastra, LangGraph)](#7.5).

### Visual Component Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PolicyYAML["governance.yaml"]
    end

    subgraph "CodeEntitySpace"
        subgraph "HaystackIntegration"
            GPC["GovernancePolicyChecker"]
            TG["TrustGate"]
            AL["AuditLogger"]
        end

        subgraph "Models"
            ATR["AgentTrustRecord"]
            AE["AuditEntry"]
        end
    end

    PolicyYAML --> GPC
    GPC --> TG
    TG --> ATR
    TG --> AL
    AL --> AE
```
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:68-115](), [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml:1-15]()

---

## RL Training Governance

The `agent-lightning` package provides integration for reinforcement learning workflows, ensuring that agents are trained within safety boundaries.

- **GovernedRunner:** Orchestrates RL training loops with policy checks.
- **PolicyReward:** Converts policy violations into reward penalties to steer agent behavior during training.

For detailed usage, see [RL Training Governance (Agent Lightning)](#7.4).

---

## Summary of Key Integration Entities

| Framework / Protocol | Integration Type | Key Code Entities |
| :--- | :--- | :--- |
| **LangChain** | Adapter | `LangChainKernel` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98](), `GovernanceMiddleware` |
| **AutoGen** | Adapter | `AutoGenKernel` [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90](), `GovernanceInterventionHandler` |
| **Google ADK** | Adapter | `GoogleADKKernel` [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189](), `ADKExecutionContext` |
| **Haystack** | Component | `GovernancePolicyChecker`, `TrustGate`, `AuditLogger` |
| **Semantic Kernel** | Adapter | `SemanticKernelWrapper` [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84](), `SKContext` |
| **AWS Bedrock** | Adapter | `BedrockKernel` [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136](), `BedrockContext` |
| **Pydantic AI** | Adapter | `PydanticAIKernel` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:109](), `GovernanceCapability` |

Sources: [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-107](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-126](), [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:156-199](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:59-84](), [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:120-136]()

---

# Page: Python Framework Adapters (LangChain, AutoGen, CrewAI, LlamaIndex, Pydantic AI)

# Python Framework Adapters (LangChain, AutoGen, CrewAI, LlamaIndex, Pydantic AI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py](agent-governance-python/agent-os/src/agent_os/integrations/__init__.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/anthropic_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/anthropic_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/base.py](agent-governance-python/agent-os/src/agent_os/integrations/base.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/pydantic_ai_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/pydantic_ai_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/smolagents_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/smolagents_adapter.py)
- [agent-governance-python/agent-os/tests/nexus/test_client.py](agent-governance-python/agent-os/tests/nexus/test_client.py)
- [agent-governance-python/agent-os/tests/nexus/test_escrow.py](agent-governance-python/agent-os/tests/nexus/test_escrow.py)
- [agent-governance-python/agent-os/tests/nexus/test_registry.py](agent-governance-python/agent-os/tests/nexus/test_registry.py)
- [agent-governance-python/agent-os/tests/test_adapter_exception_identity.py](agent-governance-python/agent-os/tests/test_adapter_exception_identity.py)
- [agent-governance-python/agent-os/tests/test_anthropic_hooks.py](agent-governance-python/agent-os/tests/test_anthropic_hooks.py)
- [agent-governance-python/agent-os/tests/test_async_adapters.py](agent-governance-python/agent-os/tests/test_async_adapters.py)
- [agent-governance-python/agent-os/tests/test_base_runtime_module_wiring.py](agent-governance-python/agent-os/tests/test_base_runtime_module_wiring.py)
- [agent-governance-python/agent-os/tests/test_bedrock_adapter.py](agent-governance-python/agent-os/tests/test_bedrock_adapter.py)
- [agent-governance-python/agent-os/tests/test_crewai_hooks.py](agent-governance-python/agent-os/tests/test_crewai_hooks.py)
- [agent-governance-python/agent-os/tests/test_google_adk_adapter.py](agent-governance-python/agent-os/tests/test_google_adk_adapter.py)
- [agent-governance-python/agent-os/tests/test_langchain_middleware.py](agent-governance-python/agent-os/tests/test_langchain_middleware.py)
- [agent-governance-python/agent-os/tests/test_pii_patterns.py](agent-governance-python/agent-os/tests/test_pii_patterns.py)
- [agent-governance-python/agent-os/tests/test_pydantic_ai_hooks.py](agent-governance-python/agent-os/tests/test_pydantic_ai_hooks.py)
- [agent-governance-python/agent-os/tests/test_semantic_kernel_hooks.py](agent-governance-python/agent-os/tests/test_semantic_kernel_hooks.py)
- [agent-governance-python/agent-os/tests/test_smolagents_hooks.py](agent-governance-python/agent-os/tests/test_smolagents_hooks.py)
- [agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml](agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml)

</details>



The Agent Governance Toolkit provides a set of framework-specific kernel adapters that enable governance capabilities over popular AI frameworks and agent SDKs in Python. These adapters seamlessly wrap framework-native agent, crew, or model objects to:

- Intercept tool and LLM calls.
- Enforce declarative governance policies (allow/block lists, content filters, token and call budgets).
- Provide pre-execution policy gating (`pre_execute` hook).
- Detect semantic drift via post-execution callbacks.
- Maintain tamper-proof audit trails and provenance.
- Support human-in-the-loop escalation workflows.
- Integrate with Cedar and OPA evaluation engines transparently.
- Use native lifecycle hook systems or middleware decorators where available.
- Offer legacy `wrap()` methods for backward compatibility (deprecated).

This page documents the Python kernel adapters covering LangChain, AutoGen, CrewAI, Google ADK, OpenAI Agents SDK, LlamaIndex, Pydantic AI, and others.

---

## Adapter Architecture and Data Flow

All kernel adapters subclass `BaseIntegration` which provides core governance facilities including policy evaluation, context management, and hooks for pre/post execution events [agent-governance-python/agent-os/src/agent_os/integrations/base.py:6-7](), [agent-governance-python/agent-os/src/agent_os/integrations/base.py:128-140]().

Each adapter adapts lifecycle and tooling semantics from its target framework into these governance hooks, enabling a unified enforcement of policies. Key governance concepts implemented include:

- **Pre-Execute Hook**: Intercepts and evaluates tool calls, prompts, or message payloads before invocation [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:141-170]().
- **Tool Guard Decorator**: Wraps individual tool call methods to enforce allow/block lists and content policies [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:56-62]().
- **Callback Patterns**: Uses framework-native callback or hook registrations (e.g., LangChain `AgentMiddleware`, CrewAI hooks, AutoGen intervention handlers).
- **Audit Trail Recording**: Logs execution events with relevant metadata using `emit_skill_audit_event` [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:182-190]().

### Natural Language to Code Entity Space Mapping

The following diagram bridges the high-level framework concepts to the specific code entities responsible for governance:

Title: Framework to Governance Entity Mapping
```mermaid
graph TD
    subgraph "Natural-Language-Space-(Framework-User)"
        A["User invokes Agent/Chain/Runnable"]
        B["User triggers Tool Call"]
        C["Agent Shield Guardrails"]
        D["Pydantic AI Tool Call"]
    end

    subgraph "Code-Entity-Space-(Governance-Adapters)"
        A --> LC_MW["LangChainKernel.as_middleware()"]
        A --> AG_H["AutoGenKernel.as_handler()"]
        A --> CR_H["CrewAIKernel.as_hooks()"]
        A --> SK_F["SemanticKernelWrapper.as_filter()"]
        A --> SM_CB["SmolagentsKernel.as_step_callback()"]
        A --> BD_W["BedrockKernel.wrap()"]
        A --> ADK_P["GoogleADKKernel.as_plugin()"]
        D --> PA_GC["PydanticAIGovernanceCapability"]

        LC_MW --> BRIDGE["AdapterRuntimeBridge.evaluate_input()"]
        AG_H --> BRIDGE
        CR_H --> BRIDGE
        SK_F --> BRIDGE
        SM_CB --> BRIDGE
        BD_W --> BRIDGE
        ADK_P --> BRIDGE
        PA_GC --> BRIDGE

        BRIDGE --> ACS["agt.policies.runtime.AgtRuntime"]
        ACS -->|Deny| PVE["PolicyViolationError"]
    end
```
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/base.py:128-140](), [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-127](), [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-117](), [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158](), [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:68-115]()

---

## Framework-Specific Adapters

### LangChainKernel
`LangChainKernel` provides governance for LangChain agents and chains using the `AgentMiddleware` system [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:7-9]().

- **Middleware Integration**: Implements `as_middleware()` returning a `GovernanceMiddleware` that hooks into `wrap_tool_call` and `wrap_model_call` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:105-107]().
- **AGT 5.0 Backend**: Policy decisions are routed through `AgtRuntime` (the ACS-backed engine). Legacy `GovernancePolicy` is translated to an AGT manifest via `governance_to_acs_manifest` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:10-22]().
- **PII Detection**: Scans memory writes for patterns like SSNs or API keys using the shared `PII_PATTERNS` constant [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:10-22](), [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127](), [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111]()

### AutoGenKernel
`AutoGenKernel` supports Microsoft AutoGen (v0.4+) via native intervention handlers [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:6-9]().

- **Intervention Handler**: The `GovernanceInterventionHandler` intercepts `on_send`, `on_publish`, and `on_response` [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-102]().
- **Message Dropping**: If a policy violation occurs in `on_send`, the handler returns `DropMessage` to block traffic [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:169-170]().
- **Transform Verdicts**: Supports AGT-DELTA D1.1 to rewrite `FunctionCall` arguments or message content before forwarding [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:19-22]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:6-22](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-102]()

### CrewAIKernel
`CrewAIKernel` leverages native execution hooks (`@before_tool_call`, etc.) introduced in CrewAI 0.80+ [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:6-9]().

- **Global Hooks**: Registers process-wide hooks that intercept every tool and LLM call [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-97]().
- **Gating Logic**: `before_tool_call` logic returns `False` to block execution or `None` to allow [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:181-189]().
- **Unregistration**: Since CrewAI hooks are global, `unregister()` is provided to clear internal state [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:166-177]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:6-9](), [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-97](), [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:166-177]()

### SemanticKernelWrapper
`SemanticKernelWrapper` provides governance for Microsoft Semantic Kernel [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109]().

- **Function Filtering**: Primary integration via `SKGovernanceFilter`, which acts as a `GovernanceFunctionFilter` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:110-110]().
- **Audit Tracking**: `SKContext` tracks loaded plugins, function invocation history, and cumulative token usage [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:59-82]().
- **Bridge Evaluation**: Uses `AdapterRuntimeBridge` to evaluate `input` and `pre_tool_call` intervention points [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:167-187]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:59-109](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:167-187]()

### GoogleADKKernel
`GoogleADKKernel` provides governance for Google ADK (Agent Development Kit) workflows using native callback hooks or runner-scoped plugins [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:7-23]().

- **Lifecycle Hooks**: Implements a `GovernancePlugin` with all 12 ADK lifecycle hooks, including `before_tool_callback` and `after_tool_callback` [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:11-15]().
- **Execution Context**: `ADKExecutionContext` tracks invocation IDs, agent names, and cumulative token usage [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:156-188]().
- **Cancellation**: Supports SIGKILL / cancellation for running invocations via the `cancelled` state in the context [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:186-187]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:7-23](), [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:156-188]()

### PydanticAIKernel
The `PydanticAIKernel` provides model-agnostic governance for agents built with Pydantic AI [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:18-18]().

- **Governance Capability**: Uses `PydanticAIGovernanceCapability` to wrap agent tool calls and enforce policy boundaries [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:108-109]().
- **Tool Interception**: Intercepts Pydantic AI's tool execution loop to perform pre-execution allow/block list checks and argument scanning [agent-governance-python/agent-os/src/agent_os/integrations/pydantic_ai_adapter.py:22-24]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:108-109](), [agent-governance-python/agent-os/src/agent_os/integrations/pydantic_ai_adapter.py:22-24]()

### LlamaIndex Integration
Integration with LlamaIndex is provided via the `LlamaIndexKernel` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:103-103](). 

- **Migration Path**: The standalone `llamaindex_agentmesh` package is deprecated in favor of `agent-governance-toolkit-integrations[llamaindex]` [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml:5-15]().
- **Usage**: The kernel wraps query engines, chat engines, and agents to intercept retrieval and tool calls [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:26-29]().
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:103-103](), [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml:5-15]()

---

## Core Technical Patterns

### Shared PII Detection
The toolkit consolidates PII detection patterns into a single shared constant `PII_PATTERNS` in `agent_os.integrations.base` to prevent sync drift across adapters. This tuple includes compiled regexes for:
- **SSN**: U.S. Social Security Numbers with separator variants [agent-governance-python/agent-os/src/agent_os/integrations/base.py:107-107]().
- **Email**: Simple RFC-5322-ish match [agent-governance-python/agent-os/src/agent_os/integrations/base.py:108-108]().
- **Credit Cards**: Visa and Mastercard PANs [agent-governance-python/agent-os/src/agent_os/integrations/base.py:109-109]().
- **Secrets**: Inline credential assignments (e.g., `password=`, `api_key:`) [agent-governance-python/agent-os/src/agent_os/integrations/base.py:110-110]().

### Data Flow: Framework to Policy Engine

Title: Request Governance Lifecycle
```mermaid
sequenceDiagram
    participant F as "AI-Framework-(e.g.-LangChain)"
    participant A as "Framework-Adapter-(e.g.-LangChainKernel)"
    participant B as "AdapterRuntimeBridge"
    participant P as "AgtRuntime-(ACS-Engine)"

    F->>A: "Intercept Call (Tool/LLM)"
    A->>B: "evaluate_input() / evaluate_pre_tool_call()"
    B->>P: "evaluate(intervention_point, context)"
    P-->>B: "Verdict (allow/deny/transform/escalate)"
    alt Deny
        B-->>A: "BridgeResult(allow=False)"
        A-->>F: "Raise PolicyViolationError"
    else Transform
        B-->>A: "BridgeResult(transformed_body)"
        A-->>F: "Continue with rewritten input"
    else Escalate
        B->>A: "Trigger ApprovalCallback"
        A-->>F: "Wait for Human Approval"
    end
```
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:10-22](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:10-22](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:8-20]()

---

## Adapter Comparison Table

| Adapter Class | Integration Method | Native Hook Points | Primary Source |
| :--- | :--- | :--- | :--- |
| `LangChainKernel` | `as_middleware()` | `wrap_tool_call`, `wrap_model_call` | [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127]() |
| `AutoGenKernel` | `as_handler()` | `on_send`, `on_publish`, `on_response` | [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-127]() |
| `CrewAIKernel` | `as_hooks()` | `before_tool_call`, `after_tool_call` | [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-117]() |
| `SemanticKernelWrapper` | `wrap()` / `as_filter()` | `on_function_invocation` | [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109]() |
| `GoogleADKKernel` | `as_plugin()` | `before_tool_callback`, `after_agent_callback` | [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189-216]() |
| `BedrockKernel` | `wrap(client)` | Action-group events | [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158]() |

Sources: [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-127](), [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-117](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109](), [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189-216](), [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158]()

---

# Page: Protocol Bridges: MCP, A2A, gRPC, and Django Middleware

# Protocol Bridges: MCP, A2A, gRPC, and Django Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.json](.cspell.json)
- [.github/linters/markdown-link-check.json](.github/linters/markdown-link-check.json)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py](agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py](agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py)
- [agent-governance-python/agent-mesh/src/agentmesh/integrations/http_middleware.py](agent-governance-python/agent-mesh/src/agentmesh/integrations/http_middleware.py)
- [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py](agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py)
- [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py](agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py)
- [agent-governance-python/agent-mesh/tests/test_coverage_boost.py](agent-governance-python/agent-mesh/tests/test_coverage_boost.py)
- [agent-governance-python/agent-mesh/tests/test_identity.py](agent-governance-python/agent-mesh/tests/test_identity.py)
- [agent-governance-python/agent-mesh/tests/test_spec_mesh_trust_conformance.py](agent-governance-python/agent-mesh/tests/test_spec_mesh_trust_conformance.py)
- [agent-governance-python/agent-os/src/agent_os/credential_redactor.py](agent-governance-python/agent-os/src/agent_os/credential_redactor.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py](agent-governance-python/agent-os/src/agent_os/mcp_gateway.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_response_scanner.py](agent-governance-python/agent-os/src/agent_os/mcp_response_scanner.py)
- [agent-governance-python/agent-os/tests/test_credential_redactor.py](agent-governance-python/agent-os/tests/test_credential_redactor.py)
- [agent-governance-python/agent-os/tests/test_mcp_gateway.py](agent-governance-python/agent-os/tests/test_mcp_gateway.py)
- [agent-governance-python/agent-os/tests/test_mcp_pii_and_response_gateway.py](agent-governance-python/agent-os/tests/test_mcp_pii_and_response_gateway.py)
- [agent-governance-python/agent-os/tests/test_mcp_response_scanner.py](agent-governance-python/agent-os/tests/test_mcp_response_scanner.py)
- [agent-governance-rust/agentmesh/src/identity_support.rs](agent-governance-rust/agentmesh/src/identity_support.rs)
- [agent-governance-rust/agentmesh/src/trust_support.rs](agent-governance-rust/agentmesh/src/trust_support.rs)
- [docs/compliance/mcp-owasp-top10-mapping.md](docs/compliance/mcp-owasp-top10-mapping.md)
- [docs/conformance.md](docs/conformance.md)
- [docs/security/audits/2026-06-25-capability-scope-tightening.md](docs/security/audits/2026-06-25-capability-scope-tightening.md)
- [docs/security/audits/2026-07-02-agent-os-credential-redaction.md](docs/security/audits/2026-07-02-agent-os-credential-redaction.md)
- [docs/security/audits/2026-07-02-capability-subresource-path-preservation.md](docs/security/audits/2026-07-02-capability-subresource-path-preservation.md)
- [docs/specs/AGENTMESH-TRUST-COORDINATION-1.0.md](docs/specs/AGENTMESH-TRUST-COORDINATION-1.0.md)
- [docs/tutorials/07-mcp-security-gateway.md](docs/tutorials/07-mcp-security-gateway.md)

</details>



This page provides a detailed technical overview of the protocol bridges implemented in the Agent Governance Toolkit. These bridges enable integration with communication standards such as the Model Context Protocol (MCP), Agent-to-Agent (A2A) task negotiation, gRPC transport, and HTTP/Django middleware, ensuring that agent identity and policy governance are enforced consistently across diverse environments.

---

## 1. Model Context Protocol (MCP) Integration

The toolkit implements a security-hardened version of the Model Context Protocol (MCP) to gate tool access and protect against tool-based attacks like poisoning and rug pulls.

### Trust-Gated MCP Gateway
The `MCPGateway` acts as a security interceptor between MCP clients and servers [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:125-133](). It enforces a five-stage evaluation pipeline for every tool call [docs/tutorials/07-mcp-security-gateway.md:135-148]():
1.  **Deny-list Check**: Immediate block if the tool is explicitly forbidden.
2.  **Allow-list Check**: Verification that the tool is in the permitted set.
3.  **Parameter Sanitization**: Scanning arguments against `_BUILTIN_DANGEROUS_PATTERNS` (e.g., SSNs, credit cards, shell injection) [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:45-53]().
4.  **Rate Limiting**: Enforcement of per-agent call budgets using an `MCPRateLimitStore` [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:177-183]().
5.  **Human Approval**: Optional `approval_callback` for tools designated as `sensitive_tools` [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:140-141]().

### Trust-Gated MCP Server and Client
The `TrustGatedMCPServer` provides a high-level implementation for exposing tools with AgentMesh trust verification [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:93-101]().
- **Tool Registration**: Tools are registered via `register_tool()`, which sanitizes descriptions to prevent description-based prompt injection [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:131-165]().
- **Identity Verification**: Uses `verify_client()` to check Agent DIDs against the `TrustBridge` [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:177-203]().
- **Circuit Breaker**: Implements a circuit breaker that tracks consecutive failures per tool to prevent cascading failures [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:121-124]().

### MCP Security Scanner
The `MCPSecurityScanner` performs static analysis of MCP tool definitions to detect "hidden instructions" or prompt injection payloads embedded in tool descriptions [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:15-16]().
- **Response Scanning**: The `MCPResponseScanner` inspects tool outputs for PII or credential leaks using `ResponsePolicy` (BLOCK, SANITIZE, or LOG) [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:64-75]().
- **Credential Redaction**: Uses `CredentialRedactor` to detect and mask sensitive tokens like OpenAI keys, AWS secrets, and PEM blocks [agent-governance-python/agent-os/src/agent_os/credential_redactor.py:42-154]().

#### Data Flow: MCP Gateway Tool Call

```mermaid
sequenceDiagram
    participant A as "Agent / MCP Client"
    participant G as "MCPGateway"
    participant RS as "MCPRateLimitStore"
    participant S as "MCP Server"

    A->>G: call_tool(tool_name, params)
    G->>G: check_deny_list(tool_name)
    G->>G: sanitize_params(params)
    G->>RS: check_budget(agent_id)
    alt Budget Exceeded
        RS-->>G: Limit Reached
        G-->>A: RateLimitError
    else Allowed
        G->>S: execute_tool()
        S-->>G: tool_response
        G->>G: redact_secrets(tool_response)
        G-->>A: sanitized_response
    end
```

**Sources**: [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:125-193](), [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:93-176](), [agent-governance-python/agent-os/src/agent_os/credential_redactor.py:60-154](), [docs/tutorials/07-mcp-security-gateway.md:135-148]()

---

## 2. A2A Protocol Integration (AgentMesh)

Agent-to-Agent (A2A) communication is governed by the `AgentMesh` package, which provides zero-trust identity and secure messaging.

### Identity and Task Negotiation
A2A interactions rely on `AgentIdentity` and Decentralized Identifiers (DIDs).
- **DID Structure**: Agents use `did:mesh:` identifiers generated from 128 bits of entropy [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:26-48](). In Rust, the `AgentDID` struct handles `did:agentmesh:` parsing [agent-governance-rust/agentmesh/src/identity_support.rs:68-95]().
- **Handshake**: The toolkit implements mutual verification using Ed25519 challenge/response protocols [docs/specs/AGENTMESH-TRUST-COORDINATION-1.0.md:65-66]().
- **Capability Scoping**: Access is controlled via `CapabilityGrant` objects using the `action:resource[:qualifier]` format [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:15-33]().
- **Credential Issuance**: The `Credential` struct supports time-bound tokens with specific `capabilities` and `resources`, using constant-time byte comparison for token verification [agent-governance-rust/agentmesh/src/identity_support.rs:158-205]().

### Trusted Agent Cards
The `TrustedAgentCard` serves as a cryptographically signed discovery card [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:20-48]().
- **Signature Verification**: Cards are signed by an `AgentIdentity` and verified using the embedded public key [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:49-60]().
- **Card Registry**: The `CardRegistry` manages a verified cache of agent cards with TTL-based expiration [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:129-174]().

#### Code Entity Space: A2A Identity & Capabilities

```mermaid
graph TD
    subgraph "agentmesh-python"
        AID["AgentIdentity"]
        DID["AgentDID"]
        CapGrant["CapabilityGrant"]
        TAC["TrustedAgentCard"]
    end
    subgraph "agentmesh-rust"
        RDID["AgentDID"]
        RCred["Credential"]
        HSponsor["HumanSponsor"]
    end

    AID -->|contains| DID
    AID -->|signs| TAC
    CapGrant -->|authorizes| AID
    RDID -->|identifies| RCred
    RCred -->|references| RDID
    AID -->|linked to| HSponsor
```

**Sources**: [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:26-114](), [agent-governance-python/agent-mesh/src/agentmesh/trust/capability.py:15-106](), [agent-governance-rust/agentmesh/src/identity_support.rs:68-193](), [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:20-128]()

---

## 3. gRPC and Transport Layer

The toolkit uses gRPC for high-throughput, cross-language communication, supported by robust identity primitives.

- **SPIFFE Integration**: Supports `SVID` (SPIFFE Verifiable Identity Document) and `SPIFFEIdentity` for platform-level trust [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:194-205]().
- **Secure Token Exchange**: Credentials are issued with SHA-256 token hashes and URL-safe base64 encoding for transmission across gRPC boundaries [agent-governance-rust/agentmesh/src/identity_support.rs:173-179]().
- **Constant-Time Verification**: All transport-level token checks use `constant_time_eq` to prevent timing side-channel attacks [agent-governance-rust/agentmesh/src/identity_support.rs:37-45]().

**Sources**: [agent-governance-rust/agentmesh/src/identity_support.rs:37-205](), [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:194-205]()

---

## 4. Middleware and Framework Integrations

The toolkit provides middleware for standard web frameworks to enforce governance at the ingress.

### AgentTrustMiddleware for Django / HTTP
The `AgentTrustMiddleware` (and equivalent HTTP middleware) gates requests based on identity headers [agent-governance-python/agent-mesh/tests/test_coverage_boost.py:7-8]().
- **Header Verification**: Inspects `X-Agent-DID` and `X-Agent-Signature` to ensure requests originate from a verified agent identity.
- **PII Protection**: Integrates with `CredentialRedactor` patterns (SSN, Email, Credit Card) to scan inbound/outbound traffic for data leaks [agent-governance-python/agent-os/src/agent_os/credential_redactor.py:159-178]().

### Protocol Bridge Summary

| Protocol | Bridge Entity | Security Controls and Features |
| :--- | :--- | :--- |
| **MCP** | `MCPGateway` | Five-stage evaluation, parameter sanitization, rate limiting, and response scanning [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:135-170](). |
| **A2A** | `TrustGatedMCPServer` | DID verification via `TrustBridge` and capability-based access control [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:93-101](). |
| **gRPC** | `Credential` (Rust) | Ed25519 signing, constant-time verification, and saturating expiration math [agent-governance-rust/agentmesh/src/identity_support.rs:172-205](). |
| **HTTP** | `AgentTrustMiddleware` | Header-based identity verification and PII scanning via `CredentialRedactor` [agent-governance-python/agent-os/src/agent_os/credential_redactor.py:42-49](). |
| **Identity** | `AgentIdentity` | Ed25519 keypairs, 128-bit entropy DIDs, and human sponsor linkage [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:65-86](). |

**Sources**: [agent-governance-python/agent-os/src/agent_os/mcp_gateway.py:125-170](), [agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py:93-176](), [agent-governance-rust/agentmesh/src/identity_support.rs:37-212](), [agent-governance-python/agent-mesh/src/agentmesh/identity/agent_id.py:26-114]()

---

# Page: IDE and Editor Extensions (Copilot, Claude Code, VS Code, Cursor, GitHub CLI, Antigravity, OpenCode)

# IDE and Editor Extensions (Copilot, Claude Code, VS Code, Cursor, GitHub CLI, Antigravity, OpenCode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pipelines/AGENTS.md](.github/pipelines/AGENTS.md)
- [agent-governance-antigravity-cli/package-lock.json](agent-governance-antigravity-cli/package-lock.json)
- [agent-governance-antigravity-cli/package.json](agent-governance-antigravity-cli/package.json)
- [agent-governance-claude-code/package-lock.json](agent-governance-claude-code/package-lock.json)
- [agent-governance-claude-code/package.json](agent-governance-claude-code/package.json)
- [agent-governance-copilot-cli/package-lock.json](agent-governance-copilot-cli/package-lock.json)
- [agent-governance-copilot-cli/package.json](agent-governance-copilot-cli/package.json)
- [agent-governance-opencode/package-lock.json](agent-governance-opencode/package-lock.json)
- [agent-governance-opencode/package.json](agent-governance-opencode/package.json)
- [agent-governance-opencode/src/index.mjs](agent-governance-opencode/src/index.mjs)
- [agent-governance-opencode/test/plugin.test.mjs](agent-governance-opencode/test/plugin.test.mjs)
- [agent-governance-python/agent-mesh/docker/.dockerignore](agent-governance-python/agent-mesh/docker/.dockerignore)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json](agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/package.json](agent-governance-python/agent-mesh/packages/mcp-proxy/package.json)
- [agent-governance-python/agent-mesh/services/api/package.json](agent-governance-python/agent-mesh/services/api/package.json)
- [agent-governance-python/agent-os/extensions/chrome/package.json](agent-governance-python/agent-os/extensions/chrome/package.json)
- [agent-governance-python/agent-os/extensions/copilot/package-lock.json](agent-governance-python/agent-os/extensions/copilot/package-lock.json)
- [agent-governance-python/agent-os/extensions/copilot/package.json](agent-governance-python/agent-os/extensions/copilot/package.json)
- [agent-governance-python/agent-os/extensions/cursor/package.json](agent-governance-python/agent-os/extensions/cursor/package.json)
- [agent-governance-python/agent-os/extensions/mcp-server/package-lock.json](agent-governance-python/agent-os/extensions/mcp-server/package-lock.json)
- [agent-governance-python/agent-os/extensions/mcp-server/package.json](agent-governance-python/agent-os/extensions/mcp-server/package.json)
- [agent-governance-python/agent-os/modules/caas/requirements.txt](agent-governance-python/agent-os/modules/caas/requirements.txt)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json](agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package.json](agent-governance-python/agentmesh-integrations/copilot-governance/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json)
- [agent-governance-typescript/agent-os-vscode/package.json](agent-governance-typescript/agent-os-vscode/package.json)
- [agent-governance-typescript/agent-os-vscode/src/enterprise/auth/ssoProvider.ts](agent-governance-typescript/agent-os-vscode/src/enterprise/auth/ssoProvider.ts)
- [agent-governance-typescript/agent-os-vscode/src/extension.ts](agent-governance-typescript/agent-os-vscode/src/extension.ts)
- [agent-governance-typescript/agent-os-vscode/src/test/webviews/workflowDesignerPanel.test.ts](agent-governance-typescript/agent-os-vscode/src/test/webviews/workflowDesignerPanel.test.ts)
- [agent-governance-typescript/agent-os-vscode/src/webviews/metricsDashboard/MetricsDashboardPanel.ts](agent-governance-typescript/agent-os-vscode/src/webviews/metricsDashboard/MetricsDashboardPanel.ts)
- [agent-governance-typescript/agent-os-vscode/src/webviews/onboarding/OnboardingPanel.ts](agent-governance-typescript/agent-os-vscode/src/webviews/onboarding/OnboardingPanel.ts)
- [agent-governance-typescript/agent-os-vscode/src/webviews/policyEditor/PolicyEditorPanel.ts](agent-governance-typescript/agent-os-vscode/src/webviews/policyEditor/PolicyEditorPanel.ts)
- [agent-governance-typescript/agent-os-vscode/src/webviews/workflowDesigner/WorkflowDesignerPanel.ts](agent-governance-typescript/agent-os-vscode/src/webviews/workflowDesigner/WorkflowDesignerPanel.ts)
- [docs/RELEASE.md](docs/RELEASE.md)
- [docs/dependency-audits/2026-06-03-eslint-10.4.1-mcp-server.md](docs/dependency-audits/2026-06-03-eslint-10.4.1-mcp-server.md)
- [docs/dependency-audits/2026-06-03-typescript-eslint-plugin-8.60.1-mcp-server.md](docs/dependency-audits/2026-06-03-typescript-eslint-plugin-8.60.1-mcp-server.md)
- [docs/dependency-audits/2026-06-03-vitest-4.1.8-mcp-server.md](docs/dependency-audits/2026-06-03-vitest-4.1.8-mcp-server.md)
- [docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md](docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md)
- [docs/dependency-audits/2026-06-09-types-node-25.9.2-copilot.md](docs/dependency-audits/2026-06-09-types-node-25.9.2-copilot.md)
- [docs/dependency-audits/2026-06-09-types-node-25.9.2-mcp-server.md](docs/dependency-audits/2026-06-09-types-node-25.9.2-mcp-server.md)
- [docs/dependency-audits/2026-06-09-typescript-eslint-eslint-plugin-8.61.0-mcp-server.md](docs/dependency-audits/2026-06-09-typescript-eslint-eslint-plugin-8.61.0-mcp-server.md)
- [docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-copilot.md](docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-copilot.md)
- [docs/dependency-audits/2026-06-11-types-node-25.9.3-copilot.md](docs/dependency-audits/2026-06-11-types-node-25.9.3-copilot.md)
- [docs/dependency-audits/2026-06-11-types-node-25.9.3-mcp-server.md](docs/dependency-audits/2026-06-11-types-node-25.9.3-mcp-server.md)
- [docs/dependency-audits/2026-06-11-typescript-eslint-parser-8.61.0-mcp-server.md](docs/dependency-audits/2026-06-11-typescript-eslint-parser-8.61.0-mcp-server.md)
- [docs/dependency-audits/2026-06-12-caas-pypdf-6.12.0.md](docs/dependency-audits/2026-06-12-caas-pypdf-6.12.0.md)
- [scripts/ci/build_acs_python_wheel.sh](scripts/ci/build_acs_python_wheel.sh)
- [tests/ci/test_release_tooling.py](tests/ci/test_release_tooling.py)

</details>



The Agent Governance Toolkit provides a comprehensive suite of IDE and editor extensions designed to integrate governance, safety, and compliance checks directly into the developer workflow. These extensions enable developers to create, test, and deploy agents using natural language while ensuring 0% policy violations through real-time interception, multi-model verification (CMVK), and automated auditing.

## GitHub Copilot Extension (@agentos)

The `@agentos` GitHub Copilot extension is a specialized chat participant that allows developers to manage the agent lifecycle through natural language commands within GitHub.com or VS Code.

### Implementation and Commands
The extension is implemented as a Node.js service using `express` and `@octokit/webhooks` to handle chat requests and verify GitHub signatures [agent-governance-python/agent-os/extensions/copilot/package.json:41-45](). The extension is configured with specific capabilities for chat and actions [agent-governance-python/agent-os/extensions/copilot/package.json:67-71]().

It exposes several chat commands defined in its manifest [agent-governance-python/agent-os/extensions/copilot/package.json:80-172]().

| Command | Description | Example Usage |
|:---|:---|:---|
| `create` | Generates a new agent from natural language | `@agentos create agent for processing customer feedback` [agent-governance-python/agent-os/extensions/copilot/package.json:82-88]() |
| `design` | Designs a multi-step workflow for complex tasks | `@agentos design workflow to generate daily reports` [agent-governance-python/agent-os/extensions/copilot/package.json:90-95]() |
| `templates` | Browses 50+ pre-built agent templates | `@agentos templates devops` [agent-governance-python/agent-os/extensions/copilot/package.json:97-103]() |
| `test` | Detects edge cases and generates scenarios | `@agentos test this agent` [agent-governance-python/agent-os/extensions/copilot/package.json:105-110]() |
| `debug` | Debugs agent failures and gets fix suggestions | `@agentos why did this agent fail?` [agent-governance-python/agent-os/extensions/copilot/package.json:112-117]() |
| `review` | Performs CMVK multi-model code review | `@agentos review` [agent-governance-python/agent-os/extensions/copilot/package.json:119-124]() |
| `policy` | Shows or configures safety policies | `@agentos policy` [agent-governance-python/agent-os/extensions/copilot/package.json:126-131]() |
| `compliance` | Checks against GDPR, HIPAA, SOC2, PCI DSS | `@agentos compliance gdpr` [agent-governance-python/agent-os/extensions/copilot/package.json:133-139]() |
| `security` | Runs a security audit on agent code | `@agentos security` [agent-governance-python/agent-os/extensions/copilot/package.json:141-146]() |
| `deploy` | Deploys the agent to GitHub Actions | `@agentos deploy` [agent-governance-python/agent-os/extensions/copilot/package.json:148-153]() |
| `optimize` | Gets performance optimization suggestions | `@agentos optimize` [agent-governance-python/agent-os/extensions/copilot/package.json:155-160]() |
| `audit` | View recent safety audit logs | `@agentos audit` [agent-governance-python/agent-os/extensions/copilot/package.json:162-167]() |

**Sources:** [agent-governance-python/agent-os/extensions/copilot/package.json:41-172]()

## Claude Code Plugin and MCP Server

The toolkit includes a governance plugin for Claude Code and an associated MCP server to provide standardized safety interfaces for LLMs [agent-governance-python/agent-os/extensions/mcp-server/package.json:2-9]().

### Core Functionality
The Claude Code plugin integrates with the governance layer using specialized hooks and tools:
*   **Hooks**: `SessionStart`, `UserPromptSubmit`, and `PreToolUse` hooks intercept interactions to evaluate safety against local policies.
*   **MCP Tools**: The `@microsoft/agentos-mcp-server` provides tools for the model to check its own compliance [agent-governance-python/agent-os/extensions/mcp-server/package.json:21-30]().
    *   `agt_policy_status`: Returns the current enforcement state.
    *   `agt_policy_check_text`: Validates specific text/code snippets against the policy engine.

The MCP server implementation uses `@modelcontextprotocol/sdk` and `zod` for schema validation [agent-governance-python/agent-os/extensions/mcp-server/package.json:42-46](). It is designed for use with Claude Desktop and other MCP-compliant hosts [agent-governance-python/agent-os/extensions/mcp-server/package.json:4-25]().

**Sources:** [agent-governance-python/agent-os/extensions/mcp-server/package.json:1-63]()

## VS Code and Cursor Extensions

The VS Code extension (`@microsoft/agent-os-vscode`) provides rich interactive panels and kernel-level safety. Cursor, built on VS Code, leverages the same safety kernel to block destructive operations and verify suggestions.

### Core Architecture
The extension initializes several core and enterprise components upon activation [agent-governance-typescript/agent-os-vscode/src/extension.ts:92-115]():
*   **Core Services**: `PolicyEngine`, `CMVKClient`, and `AuditLogger` [agent-governance-typescript/agent-os-vscode/src/extension.ts:77-79]().
*   **Enterprise Services**: `EnterpriseAuthProvider` (SSO) [agent-governance-typescript/agent-os-vscode/src/extension.ts:81-108](), `RBACManager`, `CICDIntegration`, and `ComplianceManager` [agent-governance-typescript/agent-os-vscode/src/extension.ts:109-111]().
*   **Visual Panels**:
    *   **Workflow Designer**: A visual canvas for designing agent workflows [agent-governance-typescript/agent-os-vscode/src/extension.ts:27]().
    *   **Policy Editor**: Panel for editing YAML policies [agent-governance-typescript/agent-os-vscode/src/extension.ts:26]().
    *   **Metrics Dashboard**: Visualizes SLOs and safety stats [agent-governance-typescript/agent-os-vscode/src/extension.ts:28]().

### Visual Data Providers
The extension uses a 3-slot sidebar redesign to aggregate data into a unified view via `SidebarProvider` [agent-governance-typescript/agent-os-vscode/src/extension.ts:48-51](). Data sources include:
*   `AuditLogProvider`: Recent safety events [agent-governance-typescript/agent-os-vscode/src/extension.ts:121]().
*   `PoliciesProvider`: Active governance rules [agent-governance-typescript/agent-os-vscode/src/extension.ts:122]().
*   `StatsProvider`: Safety metrics and trends [agent-governance-typescript/agent-os-vscode/src/extension.ts:123]().

### Cursor Specific Configuration
The Cursor extension (`@microsoft/agent-os-cursor`) extends VS Code capabilities with specific interceptions for the Cursor Composer [agent-governance-python/agent-os/extensions/cursor/package.json:203-207](). It includes policies to block destructive SQL, file deletions, and secret exposure [agent-governance-python/agent-os/extensions/cursor/package.json:132-146]().

**VS Code Extension Component Interaction**
```mermaid
graph TD
    subgraph "VS_Code_UI"
        A["SidebarProvider"] --> B["AuditLogProvider"]
        A --> C["PoliciesProvider"]
        A --> D["StatsProvider"]
    end

    subgraph "Extension_Core_TypeScript"
        G["PolicyEngine"]
        H["AuditLogger"]
        I["CMVKClient"]
        J["EnterpriseAuthProvider"]
    end

    subgraph "Webview_Panels_React"
        K["WorkflowDesignerPanel"]
        L["PolicyEditorPanel"]
        M["MetricsDashboardPanel"]
    end

    B & D --> H
    C --> G
    K --> G
    M --> H
    J --> N["Entra_ID_SSO"]
```
**Sources:** [agent-governance-typescript/agent-os-vscode/src/extension.ts:12-142](), [agent-governance-python/agent-os/extensions/cursor/package.json:1-229]()

## CLI Extensions: GitHub CLI, Antigravity, and OpenCode

### Antigravity CLI (`agt-antigravity`)
The Antigravity CLI is a governance installer for developer protection policies. It provides hooks to ensure policies are applied at the shell level.
*   **Commands**: `install`, `update`, `policy`, `doctor`.
*   **Functionality**: Implements shell-level interception for agentic operations via the `agent-governance-antigravity-cli` package.

### AGT Copilot CLI (`agt-copilot`)
This package installs governance extensions into the Copilot CLI environment [agent-governance-copilot-cli/package.json:4]().
*   **Functionality**: Provides protection against prompt poisoning and unauthorized SDK loading via `poisoning.mjs` and `sdk-loader.mjs` [agent-governance-copilot-cli/package.json:17]().
*   **Commands**: `install`, `update`, `uninstall`, `doctor` [agent-governance-copilot-cli/package.json:7-17]().
*   **Dependencies**: Utilizes `@microsoft/agent-governance-sdk` for core policy logic [agent-governance-copilot-cli/package.json:35-36]().

### OpenCode Plugin
The OpenCode plugin (`@microsoft/agent-governance-opencode`) provides in-process tool execution hooks.
*   **Hooks**: `tool.execute.before` and `tool.execute.after` for intercepting tool calls [agent-governance-opencode/src/index.mjs]().
*   **Secret Redaction**: Automatically scans tool inputs and outputs to redact sensitive credentials before they are logged or returned to the LLM.

## Entity Mapping: Intent to Implementation

**Extension Entity Mapping**
```mermaid
graph TD
    subgraph "User_Interaction"
        NL1["@agentos review"]
        NL2["agt-copilot install"]
        NL3["agt-antigravity install"]
        NL4["Claude Code PreToolUse"]
    end

    subgraph "Code_Implementation"
        NL1 --> CMVK["CMVKClient"]
        NL2 --> AGTCLI["agt-copilot.mjs"]
        NL3 --> AGTANT["agt-antigravity.mjs"]
        NL4 --> CLHOOK["pre-tool-use.mjs"]
    end

    subgraph "Kernel_Hooks"
        CMVK --> K1["policyEngine.evaluate"]
        NL2 --> K2["poisoning.mjs"]
        NL3 --> K3["hook-runtime.mjs"]
        CLHOOK --> K4["lib/policy.mjs"]
    end
```
**Sources:** [agent-governance-python/agent-os/extensions/copilot/package.json:119-124](), [agent-governance-typescript/agent-os-vscode/src/extension.ts:98-101](), [agent-governance-copilot-cli/package.json:17]()

## Summary of Extension Packages

| Package | Purpose | Primary Entry Point |
|:---|:---|:---|
| `@microsoft/agent-os-copilot-extension` | GitHub Copilot Chat commands | `dist/index.js` [agent-governance-python/agent-os/extensions/copilot/package.json:6]() |
| `@microsoft/agent-os-vscode` | VS Code governance UI | `src/extension.ts` [agent-governance-typescript/agent-os-vscode/src/extension.ts:92]() |
| `@microsoft/agentos-mcp-server` | MCP server for safety tools | `dist/cli.js` [agent-governance-python/agent-os/extensions/mcp-server/package.json:8]() |
| `@microsoft/agent-governance-copilot-cli` | Copilot CLI safety installer | `bin/agt-copilot.mjs` [agent-governance-copilot-cli/package.json:7]() |

**Sources:** [agent-governance-python/agent-os/extensions/copilot/package.json:1-10](), [agent-governance-typescript/agent-os-vscode/src/extension.ts:1-10](), [agent-governance-python/agent-os/extensions/mcp-server/package.json:1-10](), [agent-governance-copilot-cli/package.json:1-10]()

---

# Page: RL Training Governance (Agent Lightning)

# RL Training Governance (Agent Lightning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/pyproject.toml](agent-governance-python/agent-compliance/pyproject.toml)
- [agent-governance-python/agent-lightning/pyproject.toml](agent-governance-python/agent-lightning/pyproject.toml)
- [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py](agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py)
- [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py](agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py)
- [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py](agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py)
- [agent-governance-python/agent-lightning/tests/test_lightning_comprehensive.py](agent-governance-python/agent-lightning/tests/test_lightning_comprehensive.py)
- [agent-governance-python/agent-marketplace/pyproject.toml](agent-governance-python/agent-marketplace/pyproject.toml)
- [agent-governance-python/agent-mesh/src/agentmesh/integrations/crewai/agent.py](agent-governance-python/agent-mesh/src/agentmesh/integrations/crewai/agent.py)
- [agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml](agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml)
- [agent-governance-python/agent-os/examples/customer-service/main.py](agent-governance-python/agent-os/examples/customer-service/main.py)
- [agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml](agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml)
- [agent-governance-python/agent-os/examples/ecommerce-support/main.py](agent-governance-python/agent-os/examples/ecommerce-support/main.py)
- [agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml](agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml)
- [agent-governance-python/agent-os/examples/hr-recruiting/main.py](agent-governance-python/agent-os/examples/hr-recruiting/main.py)
- [agent-governance-python/agent-os/examples/iot-smart-home/main.py](agent-governance-python/agent-os/examples/iot-smart-home/main.py)
- [agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml](agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml)
- [agent-governance-python/agent-os/modules/caas/src/caas/gateway/trust_gateway.py](agent-governance-python/agent-os/modules/caas/src/caas/gateway/trust_gateway.py)
- [agent-governance-python/agent-os/modules/caas/tests/test_pragmatic_truth.py](agent-governance-python/agent-os/modules/caas/tests/test_pragmatic_truth.py)
- [agent-governance-python/agent-os/modules/cmvk/src/cmvk/benchmarks.py](agent-governance-python/agent-os/modules/cmvk/src/cmvk/benchmarks.py)
- [agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/flight_recorder.py](agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/flight_recorder.py)
- [agent-governance-python/agent-os/modules/nexus/arbiter.py](agent-governance-python/agent-os/modules/nexus/arbiter.py)

</details>



The `agent-lightning` package provides a comprehensive framework for integrating reinforcement learning (RL) workflows with the Agent Governance Toolkit's policies and safety guardrails. Its core purpose is to ensure that agents learning by trial and error remain compliant with organizational governance policies during training. This is achieved by converting policy violations—such as unauthorized SQL commands or budget breaches—into reward penalties that guide the agent toward safer behavior from the very first training episode [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:7-9]().

---

## Overview and Integration

Agent Lightning acts as a bridge connecting RL training engines (like those based on PPO, GRPO, etc.) with the governance and policy enforcement layer offered by the Agent OS Kernel. This integration yields RL environments and runners that enforce compliance dynamically and generate precise reward signals reflecting both task performance and governance adherence [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:93-114]().

### Core Components

| Component | Description |
| :--- | :--- |
| `GovernedRunner` | The primary runner that wraps the Agent OS `KernelSpace`, enforcing policy evaluation and capturing violations with each agent action [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:93-98](). |
| `PolicyReward` | Computes final RL rewards by integrating base task rewards with penalties from policy violations and bonuses for clean execution [agent-governance-python/agent-lightning/src/agent_lightning_gov/reward.py:33-35](). |
| `GovernedEnvironment` | Gymnasium-compatible environment wrapping a `KernelSpace` to provide standard RL interfaces with built-in governance enforcement [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:57-68](). |
| `FlightRecorderEmitter` | Exports detailed audit logs from Agent OS `FlightRecorder` to the RL training store for observability and post-hoc analysis [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:57-65](). |

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:93-114](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:57-87](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/reward.py:31-37]()

---

## Code Entity Space Mapping

To clarify how RL training concepts map onto the implementation, the following diagrams connect natural language constructs to specific classes and methods within the codebase.

### RL Training Governance Integration Architecture

Title: "RL Governance Integration Mapping"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    RLTrainer["RL Trainer"]
    SafetyGuardrails["Safety Guardrails (Policies)"]
    RewardSignal["Reward Signal"]
  end

  subgraph "CodeEntitySpace"
    AgentLightningTrainer["agentlightning.Trainer"]
    GovernedRunner["agent_lightning_gov.runner.GovernedRunner"]
    KernelSpace["agent_os.KernelSpace"]
    PolicyReward["agent_lightning_gov.reward.PolicyReward"]
    GovernedRollout["agent_lightning_gov.runner.GovernedRollout"]
  end

  RLTrainer --> AgentLightningTrainer
  SafetyGuardrails --> GovernedRunner
  SafetyGuardrails --> KernelSpace
  RewardSignal --> PolicyReward

  AgentLightningTrainer -->|executes_actions_via| GovernedRunner
  AgentLightningTrainer -->|queries| PolicyReward
  GovernedRunner -->|wraps_and_calls| KernelSpace
  GovernedRunner -->|produces| GovernedRollout
  PolicyReward -->|consumes_rollout_violations| GovernedRollout
```

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:93-114](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/reward.py:31-37](), [agent-governance-python/agent-lightning/tests/test_lightning_comprehensive.py:31-44]()

---

## Governed Execution and Rollouts

### GovernedRunner

The `GovernedRunner` class fulfills the core role of executing agent tasks under governance. It wraps an Agent OS `KernelSpace` instance, thereby ensuring each agent action passes policy evaluation and enforcement layers before execution. This design enables real-time capture of violations such as disallowed tool calls or cost overruns [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:93-98]().

A typical runner is initialized with parameters to configure failure handling [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:116-132]():
- `fail_on_violation`: If set `True`, the runner raises `PolicyViolationError` immediately on policy violation (fail-fast) [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:133-134]().
- `log_violations`: Enables automatic logging of each violation for audit trails [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:139-140]().
- `violation_callback`: Optional user callback invoked upon every violation event [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:135-136]().

### Execution Lifecycle

`GovernedRunner` supports lifecycle hooks compatible with Agent-Lightning [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:150-184]():

- `init(agent)`: Called once during setup to bind the agent and setup kernel hooks [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:150-161]().
- `init_worker(worker_id, store)`: Configures worker-local state and storage coordination [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:162-172]().
- `step(task_input)`: Executes one training step, capturing violations via `contextvars` (`_active_violations_ctx`) to maintain concurrency safety [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:228-285](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:29-34]().
- `teardown()`: Final cleanup and summary logging of total violations [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:174-180]().

### GovernedRollout Structure

Every call to `step()` returns a `GovernedRollout` dataclass [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:81-96]():

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `task_input` | `Any` | Input provided to the agent |
| `task_output` | `Any` | Agent response or action output |
| `success` | `bool` | Indicates if the execution completed without unhandled exceptions |
| `violations` | `list[PolicyViolation]` | All policy violations encountered during this step |
| `total_penalty` | `float` | Sum of penalties from all violations (auto-calculated in `__post_init__`) [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:92-94]() |
| `execution_time_ms`| `float` | Wall-clock time for execution |

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:78-143](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:228-285]()

---

## Policy-Aware Reward Calculation

### PolicyReward Class

`PolicyReward` implements the reward shaping formula:
`Final Reward = Base Reward + Penalty + Clean Execution Bonus` [agent-governance-python/agent-lightning/src/agent_lightning_gov/reward.py:31-37]().

It aggregates penalties from `PolicyViolation` objects. Each violation has a `penalty` derived from its severity via the `SEVERITY_PENALTIES` map [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:59-64]():
- **Critical**: 100.0
- **High**: 50.0
- **Medium**: 10.0
- **Low**: 1.0

If a caller provides an explicit penalty, the `PolicyViolation.__post_init__` method respects that value instead of overwriting it from the severity table [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:74-78]().

### Reward Calculation Flow

Title: "Reward Signal Conversion Pipeline"
```mermaid
graph LR
  subgraph "agent_os_kernel"
    KS["KernelSpace"]
    PV["PolicyViolation"]
  end

  subgraph "agent_lightning_gov"
    GR["GovernedRollout"]
    PR["PolicyReward"]
    RC["RewardConfig"]
    FR["Final Reward Signal"]
  end

  KS -->|on_policy_violation| PV
  PV -->|aggregated_violations| GR
  RC --> PR
  GR --> PR
  PR --> FR
  FR -->|feed_reward| Trainer["RL Trainer"]
```

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:44-74](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/reward.py:31-37]()

---

## GovernedEnvironment

The `GovernedEnvironment` class provides a Gymnasium-compatible interface for RL training, integrating the Agent OS Kernel's governance directly into the environment's `step` and `reset` methods [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:57-87](). This allows standard RL algorithms to interact with a governed agent without needing to explicitly handle policy checks.

### Environment Configuration

The `EnvironmentConfig` dataclass [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:24-43]() allows customization of environment behavior:
- `max_steps`: Maximum steps per episode (default 100).
- `violation_penalty`: Base penalty applied for each policy violation (default -10.0).
- `terminate_on_critical`: If `True`, the episode ends immediately upon a critical policy violation.
- `step_penalty`: Small penalty per step to encourage efficiency (default -0.1).
- `success_bonus`: Reward for successful task completion (default 10.0).
- `reset_kernel_state`: Whether to reset the kernel's internal state on environment reset.

### Environment Lifecycle

- `__init__(kernel, task_generator, reward_fn, config)`: Initializes the environment with an Agent OS `KernelSpace`, an optional function to generate initial states, a custom reward function, and configuration [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:89-110]().
- `_setup_hooks()`: Registers a callback (`_handle_violation`) with the kernel's `on_policy_violation` hook to capture violations during execution [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:127-140]().
- `_pull_kernel_violations()`: If the kernel does not support hooks, the environment attempts to poll for violations using `get_recent_violations()` from the kernel [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:142-175]().
- `reset()`: Resets the environment to an initial state, optionally resetting the kernel and generating a new task [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:208-224]().
- `step(action)`: Executes an agent action, passes it to the kernel, collects observations, calculates rewards (including penalties for violations), and determines if the episode is terminated or truncated [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:226-279]().

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:24-279]()

---

## Auditing and Observability

`FlightRecorderEmitter` provides a bridge to the Agent OS auditing infrastructure by exporting kernel events and violation logs into the Agent-Lightning training store [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:58-80]().

- **Span Mapping**: Maps `FlightRecorder` entries to `LightningSpan` format. It handles `policy_check`, `signal`, and `tool_call` entry types, mapping them to attributes like `agent_os.policy_name`, `agent_os.policy_result`, and `agent_os.tool_name` [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:110-174]().
- **State Tracking**: Maintains a `_last_position` to support `get_new_spans()`, ensuring only new entries are converted during polling loops [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:108-200]().
- **Filtering**: Allows selective inclusion of `policy_checks`, `signals`, and `tool_calls` during initialization [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:91-105]().

### Flight Recorder Emitter Data Flow

Title: "Audit Log Export Workflow"
```mermaid
graph TD
  subgraph "Agent OS Kernel"
    FR["agent_os.FlightRecorder"]
    FR_Entry["Flight Recorder Entry (policy_check, tool_call, etc)"]
  end

  subgraph "Agent Lightning Governance"
    FRE["agent_lightning_gov.emitter.FlightRecorderEmitter"]
    LS["agent_lightning_gov.emitter.LightningSpan"]
    LStore["LightningStore (Agent-Lightning)"]
  end

  FR -- "records events" --> FR_Entry
  FR_Entry -- "polled/streamed" --> FRE
  FRE -- "converts to" --> LS
  LS -- "emitted to" --> LStore
```

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:58-80](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:110-174](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:196-200]()

---

# Summary of Key Classes

| Class | Role | Location |
| :--- | :--- | :--- |
| `GovernedRunner` | Wraps `KernelSpace` for policy-enforced RL steps | [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:97]() |
| `GovernedRollout` | Stores outputs and violation penalties | [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:81]() |
| `PolicyReward` | Shapes rewards based on governance violations | [agent-governance-python/agent-lightning/src/agent_lightning_gov/reward.py:33]() |
| `GovernedEnvironment` | Gymnasium-compatible governed RL environment | [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:57]() |
| `PolicyViolation` | Record of a violation with associated penalty | [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:47]() |
| `FlightRecorderEmitter` | Adapts Agent OS audit logs to Lightning spans | [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:58]() |
| `LightningSpan` | Data structure for Agent-Lightning compatible spans | [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:25]() |

**Sources:** [agent-governance-python/agent-lightning/src/agent_lightning_gov/runner.py:1-100](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/environment.py:1-60](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:25](), [agent-governance-python/agent-lightning/src/agent_lightning_gov/emitter.py:58]()

---

# Page: Visual and Low-Code Platform Integrations (Flowise, Langflow, Haystack, Mastra, LangGraph)

# Visual and Low-code Platform Integrations (Flowise, Langflow, Haystack, Mastra, LangGraph)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pipelines/AGENTS.md](.github/pipelines/AGENTS.md)
- [agent-governance-python/agent-mesh/docker/.dockerignore](agent-governance-python/agent-mesh/docker/.dockerignore)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/package.json](agent-governance-python/agent-mesh/packages/mcp-proxy/package.json)
- [agent-governance-python/agent-mesh/services/api/package.json](agent-governance-python/agent-mesh/services/api/package.json)
- [agent-governance-python/agent-os/extensions/chrome/package.json](agent-governance-python/agent-os/extensions/chrome/package.json)
- [agent-governance-python/agent-os/extensions/cursor/package.json](agent-governance-python/agent-os/extensions/cursor/package.json)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json](agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package.json](agent-governance-python/agentmesh-integrations/copilot-governance/package.json)
- [agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json)
- [agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml](agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml)
- [agent-governance-typescript/agent-os-vscode/package.json](agent-governance-typescript/agent-os-vscode/package.json)
- [docs/RELEASE.md](docs/RELEASE.md)
- [docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md](docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md)
- [scripts/ci/build_acs_python_wheel.sh](scripts/ci/build_acs_python_wheel.sh)
- [tests/ci/test_release_tooling.py](tests/ci/test_release_tooling.py)

</details>



This section documents the governance adapters and components designed for visual flow builders and low-code AI platforms. These integrations allow developers to drag-and-drop governance nodes into their pipelines, ensuring that policy enforcement, trust scoring, and audit logging are baked into the visual representation of the agent's logic.

## Integration Architecture

The toolkit provides native adapters that translate platform-specific events (like a node execution in Flowise or a state transition in LangGraph) into standardized governance checks within the `agent-os-kernel` and `agentmesh-platform`. These adapters leverage the `BaseIntegration` class `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:9-18]()` to provide consistent policy enforcement across different visual environments.

### Data Flow for Visual Integrations
1.  **Intercept**: The platform-specific component intercepts the input or tool call.
2.  **Evaluate**: The component calls `BaseIntegration.pre_execute()` or a specific `GovernanceKernel` to check policies (Cedar/OPA/Native). In AGT 5.0, these decisions are routed through the `AgtRuntime` (ACS-backed engine) via the `AdapterRuntimeBridge` `[agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:77-81]()`.
3.  **Gate**: If denied, a `PolicyViolationError` `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:82-82]()` is raised or a "Drop" signal is sent to the platform.
4.  **Audit**: Every decision is recorded in the `FlightRecorder` or the integration's internal audit trail via `GovernanceEventType` `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:75-81]()`.

Title: "Visual Governance Pipeline"
```mermaid
graph TD
    subgraph "Visual_Platform" ["Visual Platform (Flowise/Langflow/Haystack)"]
        "UI_Canvas" ["UI_Canvas"] --> "Node" ["Governance_Node_or_Component"]
        "Node" --> "Tool" ["Agent_Tool_or_LLM"]
    end

    subgraph "AGT_Core" ["Agent Governance Toolkit"]
        "Node" -- "pre_execute(ctx, data)" --> "PE" ["PolicyEvaluator"]
        "PE" -- "evaluate()" --> "ACS" ["AgtRuntime_ACS_Backend"]
        "Node" -- "record_event()" --> "FR" ["FlightRecorder_Audit"]
    end

    subgraph "Mesh" ["AgentMesh"]
        "Node" -- "get_score(did)" --> "TS" ["TrustManager"]
    end

    "PE" -.->|Decision| "Node"
    "TS" -.->|Trust_Score| "Node"
```
Sources: `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:113-144]()`, `[agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:77-81]()`

---

## Flowise Governance Nodes

The toolkit provides a set of custom nodes for **Flowise**, enabling visual policy enforcement. These nodes wrap the underlying `BaseIntegration` logic to provide a low-code experience.

| Node Name | Code Entity Reference | Purpose |
| :--- | :--- | :--- |
| `GovernanceNode` | `FlowiseGovernanceAdapter` | Main entry point for loading `GovernancePolicy` `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:107-159]()` into a flow. |
| `TrustGateNode` | `TrustBridge` / `IATP` | Blocks flow execution if the interacting agent's trust score is below a threshold. |
| `AuditNode` | `SignedAuditEntry` | Explicitly signs and logs the data passing through this point in the graph using `GovernanceEventType.POLICY_CHECK`. |
| `RateLimiterNode` | `RateLimiter` | Enforces token-bucket rate limits using the `RateLimiter` class `[agent-governance-python/agent-os/src/agent_os/integrations/rate_limiter.py:169-169]()`. |

An example implementation is provided in the `flowise-agentmesh` integration package `[agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml:6-7]()`.

Sources: `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:75-81]()`, `[agent-governance-python/agent-os/src/agent_os/integrations/rate_limiter.py:169-169]()`, `[agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml:1-10]()`

---

## Langflow Components

For **Langflow**, governance is implemented as custom components that can be inserted between LLMs and Tools via the `langflow-agentmesh` package `[agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml:6-7]()`.

*   **Governance Gate**: A component that wraps any `Tool` call, applying `pre_execute` logic.
*   **Trust Router**: Routes the flow to different branches based on the `TrustScore` of the session.
*   **Audit Logger**: Captures the inputs and outputs of the preceding node and sends them to the `FlightRecorder`.
*   **Compliance Checker**: Validates the flow's output against `PII_PATTERNS` `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:60-65]()` and `blocked_patterns`.

Sources: `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:60-65]()`, `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:107-159]()`, `[agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml:1-10]()`

---

## Haystack Pipeline Components

The Haystack integration utilizes specialized components for pipeline-level enforcement, as defined in the `haystack-agentmesh` integration package `[agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml:6-7]()`.

### Key Components
1.  **GovernancePolicyChecker**: A component that takes `query` and `documents` as input and runs them through the `PolicyEvaluator`.
2.  **TrustGate**: Intercepts the pipeline to verify the `AgentIdentity` of the caller using the `IATP` protocol.
3.  **AuditLogger**: A middleware component that records pipeline traces using `GovernanceLogger`.

Sources: `[agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml:1-10]()`

---

## LangGraph Trust-Gated Checkpoints

The **LangGraph** integration focuses on state transitions and trust-scored checkpoints, primarily managed via the `LangGraphKernel` provided by the `langgraph-trust` package `[agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml:6-7]()`.

*   **TrustGate**: A node that inspects the `StateGraph` and prevents transitions if the cumulative risk score exceeds defined thresholds.
*   **PolicyCheckpoint**: Automatically evaluates governance policies whenever the graph hits a checkpoint, emitting `GovernanceEventType.CHECKPOINT_CREATED` `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:80-80]()`.
*   **trust_edge**: A conditional edge that uses `AgentMesh` trust scores to determine the next node in the graph.

Title: "LangGraph State Governance"
```mermaid
stateDiagram-v2
    [*] --> "StartNode"
    "StartNode" --> "TrustGate" : "Transition_Request"
    state "TrustGate" {
        direction LR
        "CheckScore" : "TrustManager.get_score()"
        "CheckPolicy" : "PolicyEvaluator.evaluate()"
    }
    "TrustGate" --> "Denied" : "PolicyViolationError"
    "TrustGate" --> "ApprovedNode" : "Decision_ALLOW"
    "ApprovedNode" --> [*]
```
Sources: `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:75-81]()`, `[agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml:1-10]()`

---

## Mastra TypeScript Middleware

The **Mastra** (TypeScript) integration provides middleware for governing agents in the JS/TS ecosystem via the `@microsoft/agentmesh-mastra` package `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:2-3]()`.

*   **@agentmesh/mastra Middleware**: Implements governance, trust verification, and audit middleware for Mastra AI agents `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:4-4]()`. It maintains parity with the Python `BaseIntegration` logic and depends on `@mastra/core` `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:36-39]()`.
*   **Data Flow**:
    1.  Mastra agent receives a request.
    2.  The middleware calls the internal `PolicyEngine` (exposed via the TypeScript SDK) to evaluate the request.
    3.  If allowed, the agent executes; otherwise, the middleware triggers a policy violation response.
*   **Audit Implementation**: Mastra specific audit logging is handled by `src/audit.ts` `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts]()`.

Sources: `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:1-48]()`, `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json:1-23]()`, `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts]()`

---

## Specialized Providers and Adapters

### Structural Authorization Gates Adapter
The `structural-authz-agentmesh` adapter consumes external policy decisions and delegation scope chains `[agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml:6-7]()`. It maps organizational hierarchies (Organization > Team > Agent) to the visual graph structure.

### Nostr Web of Trust (NostrWoTProvider)
Integrates decentralized trust signals from the Nostr protocol into the toolkit's trust scoring. It allows agents to use "Web of Trust" signatures to boost or decay trust scores based on social graph attestations.

### Agent Veil Protocol (AVPProvider)
An adapter for the Agent Veil Protocol, focusing on privacy-preserving governance. It ensures that sensitive policy evaluation happens within a "Veil" (TEE or encrypted enclave) before returning a boolean ALLOW/DENY to the visual platform.

---

## Summary of Integration Entities

Title: "Visual Platform Entity Mapping"
```mermaid
classDiagram
    class "Flowise" {
        +GovernanceNode
        +TrustGateNode
    }
    class "Langflow" {
        +GovernanceGate
        +ComplianceChecker
    }
    class "MastraMiddleware" {
        +evaluatePolicy()
        +auditAction()
    }
    class "BaseIntegration" {
        +pre_execute()
        +post_execute()
    }
    class "PolicyEvaluator" {
        +evaluate()
    }

    "Flowise" --|> "BaseIntegration" : "implements"
    "Langflow" --|> "BaseIntegration" : "implements"
    "MastraMiddleware" ..> "PolicyEvaluator" : "calls"
```
Sources: `[agent-governance-python/agent-os/src/agent_os/integrations/base.py:113-144]()`, `[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:1-10]()`

---

# Page: Agent Marketplace and Plugin Governance

# Agent Marketplace and Plugin Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/pyproject.toml](agent-governance-python/agent-compliance/pyproject.toml)
- [agent-governance-python/agent-lightning/pyproject.toml](agent-governance-python/agent-lightning/pyproject.toml)
- [agent-governance-python/agent-marketplace/README.md](agent-governance-python/agent-marketplace/README.md)
- [agent-governance-python/agent-marketplace/pyproject.toml](agent-governance-python/agent-marketplace/pyproject.toml)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py](agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py](agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py)
- [agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py](agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py)
- [agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py](agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py)
- [agent-governance-python/agent-marketplace/tests/test_marketplace.py](agent-governance-python/agent-marketplace/tests/test_marketplace.py)
- [agent-governance-python/agent-marketplace/tests/test_parse_dependency.py](agent-governance-python/agent-marketplace/tests/test_parse_dependency.py)
- [agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py](agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json)
- [agent-governance-python/agent-mesh/tests/test_marketplace.py](agent-governance-python/agent-mesh/tests/test_marketplace.py)
- [agent-governance-python/agent-mesh/tests/test_otel_sdk.py](agent-governance-python/agent-mesh/tests/test_otel_sdk.py)
- [agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml](agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml)
- [agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml](agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml)
- [agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml](agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml)
- [agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml](agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml)
- [agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py](agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py)
- [agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py](agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py)

</details>



The Agent Marketplace is the central hub for discovering, verifying, installing, and governing plugins that extend agent capabilities. It supports a variety of plugin formats and enforces rigorous governance via cryptographic signature verification, restricted-import scanning, trust scoring, and policy enforcement.

This governance ensures that plugins conform to security and operational standards before and during runtime, enabling safe integration of third-party tools. The core functionality resides in the `agent-marketplace` package, providing a dedicated security contract for plugin lifecycle management [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:3-20]().

---

## Marketplace Architecture and Component Mapping

The marketplace layers encompass discovery, installation, and verification. The following diagram maps the high-level natural language concepts to core code entities.

**Agent Marketplace High-Level Component Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PD["Plugin Discovery"]
        IN["Installation & Verification"]
        TE["Trust Evaluation & Signing"]
        PE["Policy Enforcement"]
        WB["Workflow Bundling"]
    end

    subgraph "Code_Entity_Space"
        PR["PluginRegistry"]
        PI["PluginInstaller"]
        PM["PluginManifest"]
        PS["PluginSigner"]
        MP["MarketplacePolicy"]
        PTS["PluginTrustStore"]
        WFB["WorkflowBundle"]
    end

    PD --> PR
    IN --> PI
    IN --> PS
    TE --> PM
    TE --> PTS
    PE --> MP
    WB --> WFB

    PR -.-> "agent_marketplace/registry.py::PluginRegistry"
    PI -.-> "agent_marketplace/installer.py::PluginInstaller"
    PM -.-> "agent_marketplace/manifest.py::PluginManifest"
    PS -.-> "agentmesh/marketplace/_marketplace_impl.py::PluginSigner"
    MP -.-> "agent_marketplace/marketplace_policy.py::MarketplacePolicy"
    PTS -.-> "agent_marketplace/trust_tiers.py::PluginTrustStore"
    WFB -.-> "agent_marketplace/workflow_bundle.py::WorkflowBundle"
```

The modular design ensures clear separation of concerns:
- `PluginRegistry`: Manages in-memory and file-based persistence of plugin manifests with semver-aware version matching via `_semver_tuple` [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191]().
- `PluginInstaller`: Orchestrates downloads, SHA-256 verification, and restricted-import scanning [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:67-79]().
- `PluginManifest`: Defines the declarative schema for metadata, capabilities, and dependencies [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:45-59]().
- `PluginSigner`: Handles canonical JSON serialization and Ed25519 signing [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
- `MarketplacePolicy`: Defines rules for plugin compliance and enforcement.
- `PluginTrustStore`: Manages persistent trust scores and event history for plugins.

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:67-94](), [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:45-92]().

---

## Plugin Lifecycle and Registry

The plugin lifecycle begins with registration in the `PluginRegistry`. This registry maintains manifests and supports operations like `register`, `unregister`, and `get_plugin` [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:159-191]().

The `PluginInstaller` manages deployment with several critical security guards:
- **Signature Verification**: Validates Ed25519 signatures against a set of `_trusted_keys` frozen at construction time to prevent runtime mutation [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:89-93](), [agent-governance-python/agent-marketplace/tests/test_marketplace.py:134-148]().
- **Artifact Integrity**: Downloads `.zip` artifacts and verifies the SHA-256 hex digest against `manifest.artifact_sha256` [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:164-166]().
- **Import Sandboxing**: Scans `*.py` files for `RESTRICTED_MODULES` like `subprocess`, `os`, and `ctypes` at install-time [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60]().
- **Atomic Writes**: Manifests are written atomically via `_atomic_write_yaml` to prevent torn writes [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:171-171]().

The toolkit supports multiple plugin types: `POLICY_TEMPLATE`, `INTEGRATION`, `AGENT`, and `VALIDATOR` [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:36-42]().

For detailed lifecycle mechanics and registry interactions, see [Plugin Lifecycle and Registry](#8.1).

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:137-186](), [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:36-42]().

---

## Trust Tiers and Marketplace Policy

The marketplace categorizes plugins into trust tiers (e.g., `revoked`, `probationary`, `standard`, `trusted`, `verified`). These tiers govern runtime access and are determined by a trust score. Each tier has specific capability limits, such as token budgets and tool access restrictions.

**Plugin Verification and Installation Flow**

```mermaid
sequenceDiagram
    participant CLI as "agentmesh plugin install"
    participant REG as "PluginRegistry"
    participant PI as "PluginInstaller"
    participant V as "verify_signature"
    participant MP as "MarketplacePolicy"
    participant PTS as "PluginTrustStore"

    CLI->>REG: get_plugin(name, version)
    REG-->>CLI: PluginManifest
    CLI->>PI: install(name, version)
    PI->>V: verify_signature(manifest, public_key)
    V-->>PI: valid
    PI->>PI: _fetch_artifact (SHA-256 check)
    PI->>PI: scan_source_files (AST check)
    PI->>PTS: compute_initial_score(manifest)
    PTS-->>PI: initial_score
    PI->>MP: evaluate_plugin_compliance(manifest, initial_score)
    MP-->>PI: compliance_result
    alt If compliant
        PI-->>CLI: Installation Path
    else If non-compliant
        PI--xCLI: MarketplaceError (policy violation)
    end
```

Key security attributes included in the trust evaluation:
- **Canonicalization**: Signatures are generated against stable JSON using `sort_keys=True` and `ensure_ascii=True` to ensure byte-identical output across machines [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
- **Dependency Resolution**: Supports requirement specifiers to resolve plugin dependencies [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:155-158]().
- **Format Adaptation**: The system supports verifying manifests with strict version validation [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

For comprehensive detail on trust tier rules and policy enforcement logic, see [Trust Tiers and Marketplace Policy](#8.2).

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:99-136](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

---

## Security Scanning and Policy Enforcement

Policy enforcement occurs via the `MarketplacePolicy` class and install-time scanning utilities.

The toolkit provides automated scanning for vulnerabilities:
- **Restricted Modules**: The `RESTRICTED_MODULES` set blocks imports of `subprocess`, `os`, `shutil`, `ctypes`, and `importlib` during install-time AST scanning [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60]().
- **On-disk Verification**: The `ARTIFACT_FILENAME` (`.artifact.zip`) is retained in the plugin directory to allow re-verification of the hash [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:62-64]().
- **Version Integrity**: Version strings are validated against an ASCII-only regex `_ASCII_DIGITS_RE` to prevent Unicode digit bypasses that could crash registry sorting [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:33-33](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:122-123](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:62-64](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:108-127]().

---

## Summary and Further Reading

The Agent Marketplace system provides:
- **Plugin Registry Management**: Version tracking and manifest persistence [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:150-191]().
- **Cryptographic Verification**: Ed25519-based signing of canonical manifests [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
- **Static Analysis**: Install-time scanning for restricted Python imports [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60]().
- **Trust Management**: Support for tiered trust levels and capability limits.

For technical details on installation and lifecycle mechanics, see [Plugin Lifecycle and Registry](#8.1).

For policy details and trust tier management, see [Trust Tiers and Marketplace Policy](#8.2).

**Sources:**
- [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:1-186]()
- [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:1-158]()
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py:1-191]()

---

# Page: Plugin Lifecycle and Registry

# Plugin Lifecycle and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-marketplace/README.md](agent-governance-python/agent-marketplace/README.md)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py](agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py](agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py](agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py](agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py](agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py](agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py](agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/usage_trust.py](agent-governance-python/agent-marketplace/src/agent_marketplace/usage_trust.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py](agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py)
- [agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py](agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py)
- [agent-governance-python/agent-marketplace/tests/test_batch.py](agent-governance-python/agent-marketplace/tests/test_batch.py)
- [agent-governance-python/agent-marketplace/tests/test_cli_exit_codes.py](agent-governance-python/agent-marketplace/tests/test_cli_exit_codes.py)
- [agent-governance-python/agent-marketplace/tests/test_cli_paths.py](agent-governance-python/agent-marketplace/tests/test_cli_paths.py)
- [agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py](agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py)
- [agent-governance-python/agent-marketplace/tests/test_marketplace.py](agent-governance-python/agent-marketplace/tests/test_marketplace.py)
- [agent-governance-python/agent-marketplace/tests/test_parse_dependency.py](agent-governance-python/agent-marketplace/tests/test_parse_dependency.py)
- [agent-governance-python/agent-marketplace/tests/test_registry_concurrency_and_dup_check.py](agent-governance-python/agent-marketplace/tests/test_registry_concurrency_and_dup_check.py)
- [agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py](agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py)
- [agent-governance-python/agent-marketplace/tests/test_trust_tiers.py](agent-governance-python/agent-marketplace/tests/test_trust_tiers.py)
- [agent-governance-python/agent-marketplace/tests/test_workflow_bundle.py](agent-governance-python/agent-marketplace/tests/test_workflow_bundle.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json)
- [agent-governance-python/agent-mesh/tests/test_marketplace.py](agent-governance-python/agent-mesh/tests/test_marketplace.py)
- [agent-governance-python/agent-mesh/tests/test_otel_sdk.py](agent-governance-python/agent-mesh/tests/test_otel_sdk.py)
- [agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py](agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py)
- [agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py](agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py)

</details>



The Plugin Lifecycle and Registry system provides a secure framework for discovering, installing, and managing agent plugins. It ensures that third-party extensions—whether they originate from GitHub, Microsoft Copilot, or Anthropic Claude formats—are validated against governance policies, cryptographically verified, and executed within controlled boundaries.

## Plugin Registry and Management

The `PluginRegistry` serves as the central metadata store for all available plugins. It supports semver-aware versioning, substring-based search, and persistence to a JSON-based storage file [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:27-56]().

### Key Implementation Details
- **Version Resolution**: When a version is not specified during retrieval via `get_plugin`, the registry automatically selects the latest version using a semver-compliant comparison [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:133-158]().
- **Concurrency Control**: The registry uses a re-entrant lock (`threading.RLock`) to ensure that concurrent registration, unregistration, and lookup operations do not result in torn state or race conditions [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:52-56]().
- **Duplicate Protection**: `register()` performs a check-before-insert validation to ensure a specific name and version combination isn't already present before mutating the internal state [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:96-105]().
- **Compliance Enforcement**: If a `MarketplacePolicy` is provided, the registry invokes `evaluate_plugin_compliance` during the registration flow to reject non-compliant plugins before they enter the system [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:77-88]().

### Registry Data Flow
"Plugin Registration and Search Flow"
```mermaid
graph TD
    subgraph "Registry_Space"
        PR["PluginRegistry [registry.py]"]
        SF["registry.json [File Storage]"]
    end

    subgraph "Action_Space"
        REG["register(manifest)"]
        GET["get_plugin(name, version)"]
        SCH["search(query)"]
    end

    REG -->|1. validate_name/version| PM["PluginManifest"]
    PM -->|2. Compliance Check| EPC["evaluate_plugin_compliance()"]
    EPC -->|3. Success| PR
    PR -->|4. _persist()| SF
    GET --> PR
    SCH --> PR
    PR -->|Return| RM["PluginManifest"]
```
Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:60-108](), [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:133-183]()

## Plugin Installation and Security Guards

The `PluginInstaller` handles the physical deployment of plugin assets. It includes security guards to prevent common exploitation techniques and ensures the integrity of the installed plugin.

### Security Mechanisms and Sandboxing
- **Import Sandboxing**: During installation, `scan_source_files` uses the `ast` module to inspect every `.py` file for imports from `RESTRICTED_MODULES` (e.g., `subprocess`, `os`, `shutil`, `ctypes`, `importlib`). If violations are found, the installation is aborted and files are purged [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:173-183]().
- **Artifact Verification**: If a manifest declares an `artifact_url`, the installer downloads the ZIP archive, verifies its SHA-256 digest against `artifact_sha256`, and keeps a copy as `.artifact.zip` for on-load re-verification [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:165-166](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:64-64]().
- **TOCTOU Guard**: The installer freezes the `trusted_keys` mapping at construction time using `MappingProxyType` to prevent Time-of-Check Time-of-Use (TOCTOU) mutations where an attacker might try to inject a malicious public key during the installation process [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:89-92]().
- **Atomic Writes**: Manifests are written to disk using `_atomic_write_yaml`, which writes to a temporary file and uses `os.replace` to ensure the final `agent-plugin.yaml` is never in a partially-written state [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:171-171]().

### Sandbox Implementation Logic
| Component | Security Role |
| :--- | :--- |
| `RESTRICTED_MODULES` | Frozenset of standard library modules blocked from plugin import (subprocess, os, shutil, ctypes, importlib) [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:51-60](). |
| `_verify_on_disk` | Re-verifies manifest signatures and artifact SHA-256 hashes whenever plugins are listed [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:218-243](). |
| `_resolve_dependencies` | Recursively installs required plugins while checking for circular dependencies [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:245-271](). |
| `verify_signature` | Validates the Ed25519 signature in the manifest against the author's public key [agent-governance-python/agent-marketplace/src/agent_marketplace/signing.py:53-70](). |

Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:67-186](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:218-271]()

## Schema Adapters and Capability Extraction

The toolkit supports multiple plugin manifest formats through a canonical adapter layer. This allows the governance engine to treat heterogeneous formats (Copilot, Claude, Generic) as a unified `PluginManifest`.

### Format Detection and Transformation
The system identifies and adapts external formats to the internal `PluginManifest` schema:
- **Format Detection**: `detect_manifest_format` inspects raw data keys (e.g., `schema_version` for Copilot or `tools` for Claude) to identify the source platform [agent-governance-python/agent-marketplace/src/agent_marketplace/schema_adapters.py:66-82]().
- **Canonical Adaptation**: `adapt_to_canonical` transforms platform-specific JSON/YAML into the standard `PluginManifest` object [agent-governance-python/agent-marketplace/src/agent_marketplace/schema_adapters.py:85-115]().
- **Capability Extraction**: The system extracts tool definitions and permissions from external formats to populate the `capabilities` field in the canonical manifest [agent-governance-python/agent-marketplace/src/agent_marketplace/schema_adapters.py:141-170]().

"Natural Language Manifest to Code Entity Mapping"
```mermaid
graph LR
    subgraph "External_Manifest_Space"
        CP["Copilot plugin.json"]
        CL["Claude manifest.yaml"]
        GP["Generic agent-plugin.yaml"]
    end

    subgraph "Code_Entity_Space"
        DMF["detect_manifest_format() [schema_adapters.py]"]
        ATC["adapt_to_canonical() [schema_adapters.py]"]
        PM["PluginManifest [manifest.py]"]
        PT["PluginType [manifest.py]"]
    end

    CP --> DMF
    CL --> DMF
    GP --> DMF
    DMF --> ATC
    ATC --> PM
    PM --> PT
```
Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/schema_adapters.py:66-115](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:36-65]()

## CLI Commands and Batch Evaluation

The `agentmesh plugin` CLI provides the primary interface for managing the plugin lifecycle. For high-volume environments, the `batch` module allows for scanning and evaluating entire directories of plugins.

### CLI Command Reference
The CLI facilitates management and verification:
- **install / uninstall**: Manages the physical presence of plugins on the local system [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:90-119]().
- **verify**: Checks a plugin manifest for schema compliance and can auto-detect and adapt Copilot/Claude formats [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:166-231]().
- **list / search**: Provides discovery of installed or registry-available plugins [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:121-164]().

### Batch Policy Evaluation
The `evaluate_batch` function scans a directory for `agent-plugin.yaml` files and evaluates each against a governance policy [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:10-12]().
- **Discovery**: `_discover_manifests` recursively finds manifests while deduplicating via resolved absolute paths to prevent symlink loops [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:175-200]().
- **Rule Enforcement**: Evaluates rules such as `require_signature`, `allowed_types`, and `min_description_length` [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:104-172]().
- **Reporting**: Produces a `BatchResult` containing compliance counts and a breakdown of violations by severity [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:58-73]().

"CLI to Internal Implementation Mapping"
```mermaid
graph TD
    subgraph "CLI_Layer"
        PI["agentmesh plugin install"]
        PV["agentmesh plugin verify"]
        PL["agentmesh plugin list"]
    end

    subgraph "Implementation_Layer"
        INS["PluginInstaller [installer.py]"]
        REG["PluginRegistry [registry.py]"]
        SA["schema_adapters.py"]
        BAT["batch.py"]
    end

    subgraph "Data_Entity_Space"
        PM["PluginManifest"]
        AD[".artifact.zip"]
        RJ["registry.json"]
        BR["BatchResult"]
    end

    PI --> INS
    PV --> SA
    PL --> REG
    INS --> PM
    INS --> AD
    REG --> RJ
    BAT --> BR
```
Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:90-231](), [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:1-73]()

## Quality and Workflow Bundles

Beyond simple installation, the marketplace provides frameworks for assessing plugin quality and grouping components into deployable units.

### Multi-Dimensional Quality Assessment
The `QualityAssessor` provides scores (0-100) and letter grades (A-F) across dimensions like `SECURITY_POSTURE`, `DOCUMENTATION`, and `TEST_COVERAGE` [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:16-33]().
- **Security Posture**: Checks for OWASP compliance, MCP safety scanning, and prompt injection defense [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:124-155]().
- **Reporting**: Generates a `QualityAssessmentReport` with top recommendations for improvement [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:66-97]().

### Workflow Bundles
`WorkflowBundle` allows packaging related agents, skills, and tools into a single unit with shared dependencies and a unified governance policy [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py:3-7]().
- **Component Types**: Supports `AGENT`, `SKILL`, `TOOL`, and `KNOWLEDGE` components [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py:16-22]().
- **Bundle Validation**: The `BundleRegistry` ensures bundles have at least one component and no duplicate component names before registration [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py:78-97]().

Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:1-155](), [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py:1-97]()

## Trust Tiers and Progressive Capabilities

The toolkit implements a tiered trust model that maps numerical trust scores (0-1000) to specific capability limits. This ensures that plugins only receive permissions corresponding to their verified reliability.

### Tier Definitions and Limits
Trust is categorized into five tiers, each with associated resource and access constraints [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:30-36]():

| Tier | Score Range | Token Budget | Tool Calls | Access Level |
| :--- | :--- | :--- | :--- | :--- |
| **revoked** | 0-299 | 0 | 0 | read-only |
| **probationary** | 300-499 | 1,000 | 5 | read-only |
| **standard** | 500-699 | 5,000 | 25 | read-write |
| **trusted** | 700-899 | 20,000 | 100 | read-write |
| **verified** | 900-1000 | 100,000 | 500 | full |

Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:30-82]()

### Initial Scoring and Dynamic Adjustment
- **Initial Score**: Newly registered plugins are assigned a score based on heuristics: a base of 500, +100 for cryptographic signatures, +50 for declared capabilities, and -50 for short descriptions [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:158-186]().
- **Event Recording**: The `PluginTrustStore` maintains a history of trust events. `record_event()` allows for dynamic adjustment of scores (e.g., deducting points for policy violations) [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:194-223]().
- **Capability Filtering**: `filter_capabilities()` strips high-privilege capabilities (like `network`, `filesystem`, or `admin`) if the plugin's current tier does not meet the minimum requirement [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:85-90](), [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:135-155]().

Sources: [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:135-223]()

---

# Page: Trust Tiers and Marketplace Policy

# Trust Tiers and Marketplace Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-marketplace/README.md](agent-governance-python/agent-marketplace/README.md)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py](agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py](agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py](agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py](agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py](agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py](agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py](agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/usage_trust.py](agent-governance-python/agent-marketplace/src/agent_marketplace/usage_trust.py)
- [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py](agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py)
- [agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py](agent-governance-python/agent-marketplace/tests/test_artifact_fetch.py)
- [agent-governance-python/agent-marketplace/tests/test_batch.py](agent-governance-python/agent-marketplace/tests/test_batch.py)
- [agent-governance-python/agent-marketplace/tests/test_cli_exit_codes.py](agent-governance-python/agent-marketplace/tests/test_cli_exit_codes.py)
- [agent-governance-python/agent-marketplace/tests/test_cli_paths.py](agent-governance-python/agent-marketplace/tests/test_cli_paths.py)
- [agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py](agent-governance-python/agent-marketplace/tests/test_installer_atomic_and_verify.py)
- [agent-governance-python/agent-marketplace/tests/test_marketplace.py](agent-governance-python/agent-marketplace/tests/test_marketplace.py)
- [agent-governance-python/agent-marketplace/tests/test_parse_dependency.py](agent-governance-python/agent-marketplace/tests/test_parse_dependency.py)
- [agent-governance-python/agent-marketplace/tests/test_registry_concurrency_and_dup_check.py](agent-governance-python/agent-marketplace/tests/test_registry_concurrency_and_dup_check.py)
- [agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py](agent-governance-python/agent-marketplace/tests/test_sandbox_scan.py)
- [agent-governance-python/agent-marketplace/tests/test_trust_tiers.py](agent-governance-python/agent-marketplace/tests/test_trust_tiers.py)
- [agent-governance-python/agent-marketplace/tests/test_workflow_bundle.py](agent-governance-python/agent-marketplace/tests/test_workflow_bundle.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/installer.py)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_challenge.json)
- [agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json](agent-governance-python/agent-mesh/tests/snapshots/handshake_response.json)
- [agent-governance-python/agent-mesh/tests/test_marketplace.py](agent-governance-python/agent-mesh/tests/test_marketplace.py)
- [agent-governance-python/agent-mesh/tests/test_otel_sdk.py](agent-governance-python/agent-mesh/tests/test_otel_sdk.py)
- [agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py](agent-governance-python/agent-sre/src/agent_sre/slo/persistence.py)
- [agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py](agent-governance-python/agent-sre/tests/unit/test_sli_persistence.py)

</details>



This section documents the governance framework for the Agent Marketplace, detailing how plugins are categorized into trust tiers, how their reputations are managed, and how `MarketplacePolicy` enforces safety constraints on third-party extensions.

## Trust Tiers

The toolkit implements a five-tier trust model to categorize agents and plugins based on their verified identity, historical performance, and safety record. Each tier maps to a specific range of trust scores (0-1000) and carries distinct operational boundaries.

### Tier Definitions

| Tier | Trust Score Range | Description | Default Privileges |
| :--- | :--- | :--- | :--- |
| **revoked** | 0 - 299 | Explicitly banned or failed to meet minimum standards. | `max_token_budget: 0`, `max_tool_calls: 0`, `allowed_tool_access: read-only`. |
| **probationary** | 300 - 499 | New or untrusted entities. Subject to strict rate limits. | `max_token_budget: 1000`, `max_tool_calls: 5`, `allowed_tool_access: read-only`. |
| **standard** | 500 - 699 | Default tier for verified identities with neutral history. | `max_token_budget: 5000`, `max_tool_calls: 25`, `allowed_tool_access: read-write`. |
| **trusted** | 700 - 899 | Entities with long-term positive reputation and sponsorship. | `max_token_budget: 20000`, `max_tool_calls: 100`, `allowed_tool_access: read-write`. |
| **verified** | 900 - 1000 | First-party or audited entities with high-assurance signatures. | `max_token_budget: 100000`, `max_tool_calls: 500`, `allowed_tool_access: full`. |

The `TRUST_TIERS` dictionary defines these ranges, and `TIER_ORDER` specifies their hierarchy [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:30-38](). Each tier has a corresponding `PluginTrustConfig` that specifies `max_token_budget`, `max_tool_calls`, and `allowed_tool_access` [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:45-54](), [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:56-82]().

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:30-82]()

### Dynamic Trust Computation

Trust scores are dynamically adjusted via the `record_event()` mechanism, which captures usage signals and policy violations.

*   **Initial Score**: The `compute_initial_score()` function assigns a base score of 500 (standard floor). It adds bonuses for cryptographic signatures (+100) and declared capabilities (+50), while penalizing short descriptions (-50) [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:158-186]().
*   **Tier Transition**: The `get_trust_tier()` function maps a given score to its corresponding tier name [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:97-115](). 
*   **Capability Filtering**: The `filter_capabilities()` function prunes a plugin's declared capabilities based on the minimum tier requirements defined in `_TIER_CAPABILITY_REQUIREMENTS`. For example, "network" requires a minimum index of 2 (standard+), while "admin" requires index 4 (verified only) [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:85-90](), [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:135-155]().
*   **Trust Store**: The `PluginTrustStore` class manages persistent storage of plugin trust scores and event history in a JSON file [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:194-203](). The `record_event()` method updates a plugin's score based on a `delta` value and logs the event [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:220-230]().

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:85-230]()

## Marketplace Policy Enforcement

The `MarketplacePolicy` defines global and organization-specific guardrails. It is evaluated during plugin registration in `PluginRegistry.register()` [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:77-86]() and can be checked in batch across directories.

### Batch Evaluation and CLI
The toolkit provides a `BatchResult` model and `evaluate_batch()` function to scan directories of manifests against a governance policy [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:58-72]().

*   **Policy Rules**: Rules defined in YAML (e.g., `require_signature`, `allowed_types`, `max_dependencies`) are evaluated by `_evaluate_manifest()` [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:80-101](), [agent-governance-python/agent-marketplace/src/agent_marketplace/batch.py:104-172]().
*   **CLI Verification**: The `agentmesh plugin verify` command supports format detection for Copilot, Claude, and generic plugins [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:166-224]().

### Signature and Integrity Requirements
Enforcement of Ed25519 signatures and SHA-256 artifact hashes ensures supply-chain integrity.

*   **Canonicalization**: `PluginManifest.signable_bytes()` produces a deterministic representation by excluding the signature field and using sorted keys to ensure stability across machines [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]().
*   **Signature Verification**: The `verify_signature()` function validates the Base64-encoded signature against the manifest's signable bytes using trusted public keys [agent-governance-python/agent-marketplace/src/agent_marketplace/signing.py:53-73]().
*   **Trusted Keys**: `PluginInstaller` maintains a frozen `_trusted_keys` map to prevent runtime injection of unauthorized public keys [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:81-93]().

### Data Flow: Registration to Enforcement

The following diagram illustrates how a plugin manifest is processed through the trust and policy layers.

**Plugin Governance Data Flow**
```mermaid
graph TD
    A["PluginManifest"] --> B["PluginRegistry.register()"]
    B --> C["evaluate_plugin_compliance()"]
    C --> D["MarketplacePolicy Check"]
    D -->|Failure| E["MarketplaceError (Reject)"]
    D -->|Success| F["PluginRegistry.register()"]
    
    subgraph "Install-Time Security"
    G["PluginInstaller.install()"] --> H["verify_signature()"]
    H --> I["_fetch_artifact()"]
    I --> J["SHA-256 Verification"]
    J --> K["PluginInstaller.scan_source_files()"]
    K --> L["RESTRICTED_MODULES Check"]
    L --> M["Atomic Manifest Write"]
    end
    
    F -.-> G
```
**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:60-86](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:99-186](), [agent-governance-python/agent-marketplace/src/agent_marketplace/manifest.py:136-156]()

## Implementation Details

### Quality and Compliance Assessment
The `QualityAssessor` provides multi-dimensional scoring (A-F) across dimensions like `SECURITY_POSTURE`, `DOCUMENTATION`, and `TEST_COVERAGE` [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:15-33]().

*   **Security Posture**: Evaluates `has_owasp`, `has_mcp_safety`, and `has_signing` to generate a `DimensionResult` [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:123-155]().
*   **Workflow Bundles**: Related components (agents, skills, tools) can be grouped into a `WorkflowBundle` with shared governance [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py:35-44](). The `BundleRegistry` ensures that component names within a bundle are unique [agent-governance-python/agent-marketplace/src/agent_marketplace/workflow_bundle.py:77-96]().

### Registry Integrity and State
The marketplace maintains state in a directory resolved via `_agentmesh_home()` [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:59-66]().

*   **State Directory**: Defaults to `.agentmesh` in the CWD or is overridden by the `AGENTMESH_HOME` environment variable [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:61-66]().
*   **Thread Safety**: `PluginRegistry` uses a re-entrant lock (`threading.RLock`) to protect the in-memory `_plugins` dictionary during `register`, `unregister`, and `search` operations [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:42-55]().

**Trust and Compliance Entity Mapping**
```mermaid
classDiagram
    class PluginManifest {
        +String name
        +String version
        +String signature
        +signable_bytes()
    }
    class PluginRegistry {
        +register(manifest, mcp_servers)
        +get_plugin(name, version)
        +search(query)
    }
    class PluginTrustStore {
        +get_score(plugin_name)
        +set_score(plugin_name, score)
        +record_event(plugin_name, event, delta)
    }
    class PluginTrustConfig {
        +int max_token_budget
        +int max_tool_calls
        +String allowed_tool_access
    }
    class QualityAssessor {
        +assess_security()
        +assess_documentation()
        +assess_testing()
    }
    class PluginInstaller {
        +install(name, version)
        +uninstall(name)
        +scan_source_files(path)
    }
    
    PluginRegistry --> PluginManifest : "manages"
    PluginTrustStore --> PluginManifest : "tracks reputation for"
    PluginTrustConfig --> PluginTrustStore : "limits defined by"
    QualityAssessor --> PluginManifest : "evaluates"
    PluginInstaller --> PluginRegistry : "resolves from"
```
**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:45-54](), [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:27-47](), [agent-governance-python/agent-marketplace/src/agent_marketplace/quality_assessment.py:120-122](), [agent-governance-python/agent-marketplace/src/agent_marketplace/cli_commands.py:81-82](), [agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py:67-85]()

### Persistence Backends
The `PluginRegistry` supports file-based persistence via `storage_path` [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:42-54](). It serializes the internal `_plugins` map to JSON, ensuring that the marketplace state survives process restarts [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:203-215](). Similarly, `PluginTrustStore` persists trust events and scores to a JSON file to maintain long-term reputation data [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:232-243]().

**Sources:** [agent-governance-python/agent-marketplace/src/agent_marketplace/registry.py:42-215](), [agent-governance-python/agent-marketplace/src/agent_marketplace/trust_tiers.py:194-243]()

---

# Page: Compliance and Security Scanning

# Compliance and Security Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md](agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md)
- [agent-governance-python/agent-compliance/pyproject.toml](agent-governance-python/agent-compliance/pyproject.toml)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py](agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_agt_cli.py](agent-governance-python/agent-compliance/tests/test_agt_cli.py)
- [agent-governance-python/agent-compliance/tests/test_cli_api_retry.py](agent-governance-python/agent-compliance/tests/test_cli_api_retry.py)
- [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py](agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py)
- [agent-governance-python/agent-compliance/tests/test_prompt_defense.py](agent-governance-python/agent-compliance/tests/test_prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_red_team_cli.py](agent-governance-python/agent-compliance/tests/test_red_team_cli.py)
- [agent-governance-python/agent-lightning/pyproject.toml](agent-governance-python/agent-lightning/pyproject.toml)
- [agent-governance-python/agent-marketplace/pyproject.toml](agent-governance-python/agent-marketplace/pyproject.toml)
- [agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml](agent-governance-python/agent-os/examples/carbon-auditor/pyproject.toml)
- [agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml](agent-governance-python/agent-os/examples/defi-sentinel/pyproject.toml)
- [agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml](agent-governance-python/agent-os/examples/grid-balancing/pyproject.toml)
- [agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml](agent-governance-python/agent-os/examples/pharma-compliance/pyproject.toml)

</details>



The `agent-compliance` package provides a unified framework for verifying that AI agents and their governing policies adhere to security best practices and regulatory requirements. It serves as the auditing and verification layer of the Agent Governance Toolkit, integrating OWASP-aligned risk mitigation, automated security scanning, supply chain guards, and policy integrity verification [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:4-17]().

The primary entry point for these functions is the `agt` CLI, which namespaces governance commands including `verify` (OWASP ASI compliance), `integrity` (module tampering detection), `lint-policy` (policy validation), `test` (policy fixture replay), and `red-team` (adversarial testing) [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:7-14]().

### Governance and Compliance Architecture

The compliance stack bridges high-level regulatory requirements (like GDPR or NIST AI RMF) with low-level technical enforcements (like SHA-256 integrity hashes and bytecode checks). It ensures that every component—from the `PolicyEngine` to the `AgentIdentity` system—operates within a verified "Trust Tier".

**Compliance Entity Mapping**

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        REQ1["OWASP ASI 2026"]
        REQ2["GDPR / SOC2 / NIST AI RMF"]
        REQ3["Organization Policy"]
        REQ4["Supply Chain Trust"]
        REQ5["Credential Security"]
        REQ6["Contributor Reputation"]
    end

    subgraph "Code-Entity-Space"
        ["agt_CLI"] -- "verify" --> ["GovernanceVerifier"]
        ["agt_CLI"] -- "integrity" --> ["IntegrityVerifier"]
        ["agt_CLI"] -- "lint-policy" --> ["lint-policy_command"]
        ["agt_CLI"] -- "test" --> ["agt_test"]
        ["agt_CLI"] -- "cred" --> ["cred_command"]
        ["agt_CLI"] -- "red-team" --> ["red_team_command"]
        ["agt_CLI"] -- "contributor-check" --> ["agt-contributor-check"]
    end

    REQ1 --> ["GovernanceVerifier"]
    REQ2 --> ["GovernanceVerifier"]
    REQ3 --> ["lint-policy_command"]
    REQ4 --> ["IntegrityVerifier"]
    REQ5 --> ["cred_command"]
    REQ6 --> ["agt-contributor-check"]
```
Sources: [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:7-14](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:198-208](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:81-83]()

---

## [OWASP Agentic Top 10 Compliance](#9.1)

The toolkit provides coverage for the **OWASP Top 10 for Agentic Applications (2026)**. This compliance is verified via the `agt verify` command, which checks controls mapped to specific toolkit modules [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:178-185](). Static analysis of system prompts is performed by the `PromptDefenseEvaluator`, which checks for defenses against 17 attack vectors (12 OWASP LLM and 5 OWASP Agentic/ASI) including role-escape, instruction-override, and data-leakage [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-22](), [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:69-84]().

For details, see [OWASP Agentic Top 10 Compliance](#9.1).

---

## [Governance Attestation and PR Validation](#9.2)

Governance attestation ensures that every change to an agentic system is documented and reviewed against safety gates. The `PromptDefenseEvaluator` produces a `PromptDefenseReport` including a letter grade (A-F) based on `GRADE_THRESHOLD_LIST` and coverage metrics [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:45-51](), [agent-governance-python/agent-compliance/tests/test_prompt_defense.py:112-125](). These reports are used to validate PRs against required checklist sections.

For details, see [Governance Attestation and PR Validation](#9.2).

---

## [Security Scanner and Plugin Auditing](#9.3)

The toolkit employs a multi-layered security approach to audit plugins and skills. The `agt red-team` subcommand group provides utilities for adversarial testing, combining `PromptDefenseEvaluator` static scans with adversarial playbook execution via the chaos framework [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:4-15](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:53-67](). Additionally, the `agt cred` command group manages credential vaulting and auditing, including the `agt-credential-audit` tool to detect "credential laundering" patterns [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:200-201](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8]().

**Security Verification Pipeline**

```mermaid
flowchart LR
    subgraph "Artifacts"
        A[/"System_Prompts"/]
        B[/"Source_Modules"/]
        C[/"Adversarial_Playbooks"/]
    end

    subgraph "Verification_Logic"
        PD["PromptDefenseEvaluator"]
        IV["IntegrityVerifier"]
        AR["AdversarialRunner"]
    end

    subgraph "Security_Controls"
        RV["Regex_Vectors"]
        SH["SHA256_Hashes"]
        CF["Chaos_Faults"]
    end

    subgraph "Results"
        R1["PromptDefenseReport"]
        R2["IntegrityManifest"]
        R3["RedTeamAssessment"]
    end

    A --> PD
    B --> IV
    C --> AR
    
    PD --> RV
    IV --> SH
    AR --> CF
    
    RV --> R1
    SH --> R2
    CF --> R3
```
Sources: [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:74-84](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:33-48](), [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:40-54]()

For details, see [Security Scanner and Plugin Auditing](#9.3).

---

## [Policy Linting, Integrity Verification, and Promotion](#9.4)

To prevent misconfiguration and tampering, the toolkit provides automated linting and integrity checks:

*   **Policy Linting:** The `agt lint-policy` command validates YAML policy files to catch logic errors [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:11-11]().
*   **Integrity Verification:** The `agt integrity` command generates and verifies SHA-256 manifests (`integrity.json`) for source files and critical functions [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:7-14](). It detects tampering by comparing live hashes against the manifest [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:88-102]().
*   **Regression Testing:** The `agt test` command allows developers to replay policy test fixtures against policy rules to report verdict mismatches [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:204-218]().

For details, see [Policy Linting, Integrity Verification, and Promotion](#9.4).

---

## [Extended Compliance Frameworks (SOC2, EU AI Act, NIST, ISO 42001)](#9.5)

The toolkit provides infrastructure to support enterprise compliance standards through `RuntimeEvidence` manifests and reputation tracking. The `agt-contributor-check` tool evaluates GitHub contributor profiles for signals of coordinated inauthentic behavior (account-shape anomalies, cross-repo spray), helping maintain supply chain security for frameworks like the EU AI Act [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-9](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:164-180]().

For details, see [Extended Compliance Frameworks (SOC2, EU AI Act, NIST, ISO 42001)](#9.5).

---
**Sources:**
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:4-218]()
* [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-113]()
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:4-91]()
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-180]()
* [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-14]()
* [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py:7-102]()

---

# Page: OWASP Agentic Top 10 Compliance

# OWASP Agentic Top 10 Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-contributor-guide.yml](.github/workflows/ai-contributor-guide.yml)
- [.github/workflows/ai-owasp-compliance.yml](.github/workflows/ai-owasp-compliance.yml)
- [.github/workflows/ai-release-notes.yml](.github/workflows/ai-release-notes.yml)
- [.github/workflows/ai-repo-health.yml](.github/workflows/ai-repo-health.yml)
- [.github/workflows/ai-security-scan.yml](.github/workflows/ai-security-scan.yml)
- [.github/workflows/ai-spec-drafter.yml](.github/workflows/ai-spec-drafter.yml)
- [agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md](agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py](agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_agt_cli.py](agent-governance-python/agent-compliance/tests/test_agt_cli.py)
- [agent-governance-python/agent-compliance/tests/test_cli_api_retry.py](agent-governance-python/agent-compliance/tests/test_cli_api_retry.py)
- [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py](agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py)
- [agent-governance-python/agent-compliance/tests/test_prompt_defense.py](agent-governance-python/agent-compliance/tests/test_prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_red_team_cli.py](agent-governance-python/agent-compliance/tests/test_red_team_cli.py)
- [agent-governance-python/agent-os/tests/test_asi_starter_packs.py](agent-governance-python/agent-os/tests/test_asi_starter_packs.py)
- [docs/compliance/owasp-asi-policy-mapping.md](docs/compliance/owasp-asi-policy-mapping.md)
- [examples/policy-templates/edu-k12.yaml](examples/policy-templates/edu-k12.yaml)
- [examples/policy-templates/financial-services.yaml](examples/policy-templates/financial-services.yaml)
- [examples/policy-templates/general-saas.yaml](examples/policy-templates/general-saas.yaml)
- [examples/policy-templates/healthcare.yaml](examples/policy-templates/healthcare.yaml)
- [tests/redteam/__init__.py](tests/redteam/__init__.py)
- [tests/redteam/test_asi.py](tests/redteam/test_asi.py)

</details>



The Agent Governance Toolkit provides a comprehensive implementation for mitigating the **OWASP Top 10 for Agentic Applications (ASI 2026)**. Compliance is achieved through a multi-layered defense strategy involving the Agent OS kernel, AgentMesh identity, and the `agent-compliance` verification suite.

## Mapping Overview

The toolkit covers all risks defined in the OWASP Agentic Security Initiative (ASI 2026) through specialized policy templates, runtime interceptors, and verification commands.

### OWASP ASI 2026 Coverage
| Risk ID | OWASP Risk Name | Primary Mitigation Mechanism | Toolkit Component |
| :--- | :--- | :--- | :--- |
| **ASI-01** | Agent Goal Hijack | `PromptDefenseEvaluator` & Policy Guardrails | `agent_compliance.prompt_defense` |
| **ASI-02** | Tool Misuse & Exploitation | Capability Sandboxing & `ToolAliasRegistry` | `agent_os.integrations` |
| **ASI-03** | Identity & Privilege Abuse | `AgentIdentity` & `CredentialAudit` | `agentmesh.identity` / `agent_compliance` |
| **ASI-04** | Agentic Supply Chain | `IntegrityVerifier` & Plugin Sandboxing | `agent_compliance.integrity` |
| **ASI-05** | Unexpected Code Execution | Execution Rings & `asi05-block-code-execution` | `agent_runtime` / `agent_os` |
| **ASI-06** | Memory & Poisoning | `Context Integrity Firewall` & PII Protection | `agent_os` / `agent_rag_governance` |
| **ASI-07** | Insecure Inter-Agent Comm | `SecureChannel` & `asi07-hidden-channel-guard` | `agentmesh.governance` |
| **ASI-08** | Policy Bypass | Circuit Breakers & `PolicyConflictResolver` | `agent_sre` / `agent_os` |
| **ASI-09** | Human-Agent Trust | Trust Firewall & `Trust Scoring` | `agentmesh.trust` |
| **ASI-10** | Rogue Agents | Charter Enforcement & `OrphanDetector` | `agent_os` / `agentmesh.lifecycle` |

Sources: [docs/compliance/owasp-asi-policy-mapping.md:21-86](), [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-22](), [agent-governance-python/agent-os/tests/test_asi_starter_packs.py:123-142]()

---

## Technical Implementation and Data Flow

The compliance architecture bridges natural language security requirements into code-enforced constraints. The toolkit uses **Starter Policy Packs** (Healthcare, Financial, SaaS, Edu-K12) that pre-map rules to ASI risk IDs using the `asiXX-` prefix naming convention [agent-governance-python/agent-os/tests/test_asi_starter_packs.py:49-54]().

### Prompt Defense and Policy Enforcement
The `PromptDefenseEvaluator` performs static analysis of system prompts against 17 attack vectors, including 5 specific to OWASP ASI [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-10](). This ensures that defensive language (e.g., "never break character") is present before deployment.

**Title: Prompt Defense and Policy Enforcement Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace(OWASP-ASI)"
        GoalHijack["ASI-01: Agent Goal Hijack"]
        ExcessAgency["ASI-03: Identity & Privilege Abuse"]
        ToolMisuse["ASI-02: Tool Misuse"]
    end

    subgraph "Compliance-Logic(agent_compliance/)"
        PDE["PromptDefenseEvaluator (prompt_defense.py)"]
        CA["CredentialAudit (credential_audit.py)"]
    end

    subgraph "AgentOS(agent_os/)"
        PE["PolicyEvaluator (evaluator.py)"]
        PD["PolicyDocument (schema.py)"]
        Starter["edu-k12.yaml (ASI-Starter)"]
    end

    subgraph "AgentMesh(agent_mesh/)"
        DID["AgentIdentity (agent_id.py)"]
        TR["TrustManager (trust.py)"]
    end

    PDE -- "evaluate(prompt)" --> GoalHijack
    PE -- "matches regex" --> GoalHijack
    PE -- "evaluate(action)" --> ToolMisuse
    DID -- "did:mesh identity" --> ExcessAgency
    CA -- "detect_spray_credentials" --> ExcessAgency
    
    PE -- "load_yaml()" --> PD
    PD -- "contains" --> Starter
```
Sources: [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:73-84](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8](), [examples/policy-templates/edu-k12.yaml:42-150](), [docs/compliance/owasp-asi-policy-mapping.md:21-44]()

---

## CLI Verification and Red-Teaming

The `agt` unified CLI provides a namespace for all compliance and security scanning commands [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:7-18]().

### Unified Compliance Commands
- **`agt verify`**: Executes compliance verification against the OWASP ASI 2026 framework.
- **`agt red-team scan`**: Uses the `PromptDefenseEvaluator` to grade system prompts (A-F) based on coverage of 17 vectors [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:80-96]().
- **`agt red-team attack`**: Executes adversarial playbooks from the chaos framework to simulate active attacks [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:218-235]().
- **`agt cred audit`**: Scans for "credential laundering" where PR merges are used as spray credentials across repos [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8]().

### Automated Workflows
The toolkit includes GitHub Actions for continuous compliance:
- **`ai-owasp-compliance.yml`**: Automates weekly compliance audits.
- **`ai-security-scan.yml`**: Performs a weekly full security audit using LLMs to catch issues static analysis misses [ .github/workflows/ai-security-scan.yml:6-19]().
- **`ai-spec-drafter.yml`**: Generates engineering specs with mandatory "Security Considerations" for new features [ .github/workflows/ai-spec-drafter.yml:55-62]().

**Title: Compliance and Integrity Verification Surface**
```mermaid
graph LR
    subgraph "Unified-CLI(agt)"
        AgtV["agt verify"]
        AgtRT["agt red-team scan"]
        AgtA["agt red-team attack"]
        AgtC["agt cred audit"]
    end

    subgraph "Core-Verification-Logic"
        PDE["PromptDefenseEvaluator (prompt_defense.py)"]
        AR["AdversarialRunner (adversarial.py)"]
        CR["CredentialAudit (credential_audit.py)"]
    end

    subgraph "Compliance-Outputs"
        PDR["PromptDefenseReport"]
        Grade["Grade (A-F)"]
        Risk["Risk Level (LOW/MED/HIGH)"]
    end

    AgtRT --> PDE
    AgtA --> AR
    AgtC --> CR
    PDE --> PDR
    PDE --> Grade
    CR --> Risk
```
Sources: [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:178-185](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py:53-67](), [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:45-51]()

---

## Detailed Mitigation Examples

### ASI-01: Agent Goal Hijack
Mitigated through the `PromptDefenseEvaluator` which checks for `role-escape` and `instruction-override` patterns [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:85-137](). Starter packs include `asi01-prompt-injection-override` rules [docs/compliance/owasp-asi-policy-mapping.md:23]().

### ASI-03: Identity & Privilege Abuse
The `CredentialAudit` tool detects inauthentic behavior by analyzing contributor reputation and "claw patterns" in PR citations [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-9](). Policies like `asi03-block-privilege-escalation` enforce DID-based identity boundaries [docs/compliance/owasp-asi-policy-mapping.md:37]().

### ASI-02: Tool Misuse & Exploitation
The toolkit enforces `asi02-block-shell-execution` and `asi02-block-network-exfiltration` across all starter packs [docs/compliance/owasp-asi-policy-mapping.md:31-32](). The `TestASIStarterPacks` suite validates that these rules correctly deny known-bad tool calls [agent-governance-python/agent-os/tests/test_asi_starter_packs.py:5-9]().

### ASI-06: Memory & Context Poisoning
The `asi06-context-budget-limit` rule prevents context-filling attacks, while PII protection rules (e.g., `asi06-block-pii-ssn`) prevent sensitive data leakage through poisoning [docs/compliance/owasp-asi-policy-mapping.md:53-66]().

Sources: [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:85-137](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8](), [docs/compliance/owasp-asi-policy-mapping.md:21-86](), [agent-governance-python/agent-os/tests/test_asi_starter_packs.py:117-122]()

---

# Page: Governance Attestation and PR Validation

# Governance Attestation and PR Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pipelines/esrp-publish.yml](.github/pipelines/esrp-publish.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/policy-validation.yml](.github/workflows/policy-validation.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secret-scanning.yml](.github/workflows/secret-scanning.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CHARTER.md](CHARTER.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py](agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py](agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [scripts/cluster_detect.py](scripts/cluster_detect.py)
- [scripts/contributor_check.py](scripts/contributor_check.py)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/contributor_check_allowlist.json](scripts/contributor_check_allowlist.json)
- [scripts/credential_audit.py](scripts/credential_audit.py)
- [scripts/tests/test_contributor_check.py](scripts/tests/test_contributor_check.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)
- [scripts/tests/test_contributor_dampening.py](scripts/tests/test_contributor_dampening.py)
- [scripts/tests/test_contributor_scenarios.py](scripts/tests/test_contributor_scenarios.py)
- [scripts/tests/test_credential_audit.py](scripts/tests/test_credential_audit.py)

</details>



The Agent Governance Toolkit provides automated validation of Pull Request (PR) descriptions to ensure they comply with organizational governance standards. This is primarily handled by the `governance-attestation` logic within the `agent-compliance` package and the CI workflows. These tools enforce that developers complete a mandatory seven-section checklist before code can be merged, ensuring a "shift-left" approach to compliance.

## Overview and Purpose

Governance attestation acts as a manual "gate" where developers must explicitly acknowledge compliance with specific reviews (Security, Privacy, RAI, etc.). The toolkit automates the verification of these checklists to prevent "rubber-stamping" or incomplete submissions. The `agent-compliance` package (aliased as `agent_governance_toolkit`) provides the unified installer and `agt` CLI for these runtime and CI-time enforcement tasks [[.github/copilot-instructions.md:9-11]]().

### The Seven Required Sections
By default, the validator expects the following sections in the PR body:
1.  **1) Security review**
2.  **2) Privacy review**
3.  **3) CELA review**
4.  **4) Responsible AI review**
5.  **5) Accessibility review**
6.  **6) Release Readiness / Safe Deployment**
7.  **7) Org-specific Launch Gates**

Sources: [[.github/copilot-instructions.md:120-125]](), [[.github/copilot-instructions.md:137-154]]()

## Implementation: Attestation Validator

The core logic is implemented in the `agent-compliance` package. The validator uses regular expressions to parse Markdown headings and verify checkbox states within the PR body. It is integrated into the broader CI pipeline which detects changes across the monorepo using `paths-filter` [[.github/workflows/ci.yml:36-38]]().

### Data Flow: PR Validation
The following diagram illustrates how a PR body is processed from the GitHub Action context down to the validation logic.

**PR Validation Sequence**
```mermaid
sequenceDiagram
    participant GH as "GitHub_Action_Context"
    participant CI as "ci.yml_(Job:_changes)"
    participant PY as "agent_compliance.governance"
    participant VAL as "validate_attestation()"

    GH->>CI: "Trigger_on_pull_request"
    CI->>PY: "Execute_validation_logic"
    PY->>VAL: "Calls_validate_attestation(pr_body)"
    VAL->>VAL: "Parse_Markdown_headings_(##_or_###)"
    loop "For_each_Required_Section"
        VAL->>VAL: "Count_checked_boxes_([x]_or_[X])"
    end
    VAL-->>CI: "Return_ValidationResult"
    CI->>GH: "Exit_with_code_0_or_1"
```
Sources: [[.github/workflows/ci.yml:19-33]](), [[.github/copilot-instructions.md:116-125]]()

### Key Functions and Outputs

#### PR Body Requirements
The validator enforces strict PR description standards. Every PR must include a Summary, Problem (for non-trivial fixes), Changes (documented via a Markdown table for 3+ files), and Testing verification [[.github/copilot-instructions.md:120-135]]().

#### Validation Result Object
The validator returns a result containing:
*   **status**: `pass` if all sections are valid, otherwise `fail`.
*   **errors**: A list of specific failures (e.g., "Missing section", "Multiple checkboxes marked").
*   **message**: A formatted summary intended for PR comments.

Sources: [[.github/copilot-instructions.md:116-154]](), [[.github/CODEOWNERS:1-11]]()

## Checkbox Validation Rules

The validator enforces strict "Exactly One" semantics for checkboxes within each governance section to ensure unambiguous attestation.

| State | Pattern | Validation Result |
| :--- | :--- | :--- |
| **Checked** | `[x]` or `[X]` | Validates as a selection |
| **Unchecked** | `[ ]` | Ignored |
| **Valid Section** | Exactly 1 checked box | PASS |
| **Invalid Section** | 0 or >1 checked boxes | FAIL |

### Example Valid Section
```markdown
## 1) Security review
- [ ] ✅ Yes
- [x] ⚠️ Not needed (explain below)
- [ ] ❌ No
```
Sources: [[.github/copilot-instructions.md:136-154]]()

## GitHub Action Integration

The toolkit's CI workflow manages the execution of these checks across different language stacks. It uses a sophisticated `changes` job to determine which language-specific or package-specific tests to run based on modified file paths [[.github/workflows/ci.yml:19-141]]().

**Action Data Mapping**
```mermaid
graph TD
    subgraph "GitHub_Environment"
        PR_BODY["github.event.pull_request.body"]
        ACTOR["github.actor"]
    end

    subgraph "CI_Workflow_Logic"
        PATH_FILTER["dorny/paths-filter_(ci.yml:36)"]
        GATE["contributor-check.yml_(Job:_analysis)"]
    end

    subgraph "agent_compliance_Package"
        VAL_LOGIC["validate_attestation()"]
        REPUTATION["contributor_check.py"]
    end

    PR_BODY --> VAL_LOGIC
    ACTOR --> GATE
    GATE --> REPUTATION
    PATH_FILTER --> VAL_LOGIC
    VAL_LOGIC -->|status| GITHUB_OUTPUT[/"$GITHUB_OUTPUT"/]
```
Sources: [[.github/workflows/ci.yml:19-58]](), [[.github/workflows/contributor-check.yml:33-44]]()

## Automated Security and Deployment Gates

Beyond manual attestation, the toolkit integrates automated security and supply chain gates.

### Security Scanning
*   **CodeQL**: Automated analysis for Python and JavaScript/TypeScript is performed on every PR and push to `main` [[.github/workflows/codeql.yml:1-45]]().
*   **OpenSSF Scorecard**: Monitors the repository's security posture, including branch protection and dependency pinning [[.github/workflows/scorecard.yml:1-40]]().

### Supply Chain Security
The toolkit implements robust supply chain protections:
*   **SBOM Generation**: Generates SPDX and CycloneDX SBOMs using `anchore/sbom-action` upon release [[.github/workflows/sbom.yml:25-39]]().
*   **Attestation**: Uses `actions/attest-build-provenance` and `actions/attest-sbom` to provide SLSA provenance and verifiable build artifacts [[.github/workflows/sbom.yml:41-67]]().
*   **ESRP Publishing**: Official releases are published via Microsoft's ESRP (Electronic Software Release Process) pipeline [[.github/pipelines/esrp-publish.yml:1-18]]().

Sources: [[.github/workflows/codeql.yml:1-45]](), [[.github/workflows/sbom.yml:1-78]](), [[.github/workflows/scorecard.yml:1-40]](), [[.github/pipelines/esrp-publish.yml:1-18]]()

## Maintainer Approval and Reputation

To ensure repository health, the toolkit enforces PR hygiene and maintainer oversight via `CODEOWNERS` and contribution policies.

### Maintainer Gate
Every pull request requires an approving review from a code owner (e.g., `@MohammadHaroonAbuomar` or `@liamcrumm`) [[.github/CODEOWNERS:1-11]](). This requirement is enforced by branch protection rules.

### Contributor Reputation and DCO
*   **DCO Sign-off**: All commits must include a `Signed-off-by` trailer [[CONTRIBUTING.md:11-24]]().
*   **Contributor Check**: A dedicated workflow evaluates external contributions for profile risk and coordinated activity [[.github/workflows/contributor-check.yml:1-102]]().
*   **AI-Generated Content**: The project has strict standards for detecting and managing AI-assisted contributions to prevent technical hallucinations [[.github/copilot-instructions.md:164-165]]().

Sources: [[.github/CODEOWNERS:1-11]](), [[GOVERNANCE.md:1-40]](), [[.github/workflows/contributor-check.yml:1-102]](), [[CONTRIBUTING.md:1-24]]()

---

# Page: Security Scanner and Plugin Auditing

# Security Scanner and Plugin Auditing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/supply-chain-check.yml](.github/workflows/supply-chain-check.yml)
- [.github/workflows/weekly-security-audit.yml](.github/workflows/weekly-security-audit.yml)
- [.safety.yml](.safety.yml)
- [agent-governance-golang/examples/policy-yaml/policy.yaml](agent-governance-golang/examples/policy-yaml/policy.yaml)
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py](agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/supply_chain.py](agent-governance-python/agent-compliance/src/agent_compliance/supply_chain.py)
- [agent-governance-python/agent-compliance/tests/test_security_scanner.py](agent-governance-python/agent-compliance/tests/test_security_scanner.py)
- [agent-governance-python/agent-compliance/tests/test_supply_chain.py](agent-governance-python/agent-compliance/tests/test_supply_chain.py)
- [agent-governance-python/agent-mesh/docker/examples/policies/sandbox-policy.yaml](agent-governance-python/agent-mesh/docker/examples/policies/sandbox-policy.yaml)
- [agent-governance-python/agent-mesh/src/agentmesh/events/bus.py](agent-governance-python/agent-mesh/src/agentmesh/events/bus.py)
- [agent-governance-python/agent-mesh/src/agentmesh/server/sidecar.py](agent-governance-python/agent-mesh/src/agentmesh/server/sidecar.py)
- [agent-governance-python/agent-mesh/tests/test_server.py](agent-governance-python/agent-mesh/tests/test_server.py)
- [agent-governance-python/agent-os/src/agent_os/agents_compat.py](agent-governance-python/agent-os/src/agent_os/agents_compat.py)
- [scripts/check_dependency_scorecard.py](scripts/check_dependency_scorecard.py)
- [scripts/check_lockfile_integrity.py](scripts/check_lockfile_integrity.py)
- [scripts/extract_workflow_shell.py](scripts/extract_workflow_shell.py)
- [scripts/tests/test_check_dependency_scorecard.py](scripts/tests/test_check_dependency_scorecard.py)
- [scripts/tests/test_check_lockfile_integrity.py](scripts/tests/test_check_lockfile_integrity.py)
- [tests/ci/__init__.py](tests/ci/__init__.py)
- [tests/ci/fixtures/workflow.yml](tests/ci/fixtures/workflow.yml)
- [tests/ci/test_extract_workflow_shell.py](tests/ci/test_extract_workflow_shell.py)

</details>



The Security Scanner is a core subsystem within the `agent-compliance` package designed to automate security validation for AI agents and their plugins. It orchestrates a multi-tool scanning pipeline to detect secrets, vulnerabilities, and dangerous code patterns. This subsystem is a critical component of the toolkit's "Shift-Left" governance strategy, ensuring that security regressions and supply chain attacks are identified during development or PR review rather than at runtime.

## SecurityScanner and Supply Chain Guard

The security auditing logic is primarily handled by the `SecurityScanner` class for code patterns and secrets [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:202-203](). It integrates with the marketplace validation flow to ensure plugins meet baseline security requirements [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:15-16]().

### Multi-Tool Security Scanning Pipeline
The `SecurityScanner` class orchestrates external security tools and internal regex-based scanners, aggregating findings into structured `SecurityFinding` objects.

- **Secret Detection**: Invokes `detect-secrets` to scan for hardcoded credentials. The `SecurityScanner.scan_secrets()` method orchestrates this process [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:300-301](). It filters out common test patterns defined in `ALLOWED_TEST_PATTERNS` [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:103-113]().
- **Dependency Auditing**: Runs `pip-audit` for Python and `npm audit` for Node.js to identify known vulnerabilities (CVEs) [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:360-361]().
- **Static Analysis**: Detects dangerous function usage. The `SecurityScanner.scan_code_patterns()` method includes regex checks for dangerous patterns like `eval()`, `exec()`, `pickle.loads()`, and `os.system()` [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:207-228]().
- **Supply Chain Guard**: The `SupplyChainGuard` class detects poisoning attempts such as freshly published packages (< 7 days), unpinned versions, and typosquatting [agent-governance-python/agent-compliance/src/agent_compliance/supply_chain.py:3-11]().

### Severity Levels and Enforcement
Findings are classified into four severity levels defined in `SEVERITY_CONFIG` [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:60-73](). In CI/CD environments, the scanner blocks merges based on the `is_blocking()` logic [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:157-160]().

| Severity | Emoji | Blocks | Description |
| :--- | :--- | :--- | :--- |
| **critical** | 🔴 | True | Immediate security risk [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:61-65]() |
| **high** | 🟡 | True | Serious vulnerability [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:66-66]() |
| **medium** | 🟠 | False | Security improvement recommended [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:67-71]() |
| **low** | 🟢 | False | Best practice suggestion [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:72-73]() |

**Sources:**
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:60-73]()
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:116-174]()
- [agent-governance-python/agent-compliance/src/agent_compliance/supply_chain.py:212-213]()

## Security Scanner Data Flow

The `SecurityScanner` orchestrates various external tools and internal checks to produce a consolidated list of `SecurityFinding` objects.

### Scanning Lifecycle Diagram
```mermaid
graph TD
    subgraph "Input"
        PluginDir[("Plugin Directory")]
        SecurityExemptions[".security-exemptions.json"]
    end

    subgraph "SecurityScanner (agent_compliance/security/scanner.py)"
        A["SecurityScanner.scan()"]
        B["SecurityScanner.load_exemptions()"]
        C["SecurityScanner.scan_secrets()"]
        D["SecurityScanner.scan_dependencies()"]
        E["SecurityScanner.scan_code_patterns()"]
        F["SecurityScanner.scan_markdown_code_blocks()"]
        G["SecurityScanner.is_exempted()"]
        H["SecurityFinding"]
    end

    subgraph "External Tools"
        DetectSecrets[("detect-secrets")]
        PipAudit[("pip-audit")]
        NpmAudit[("npm audit")]
    end

    PluginDir --> A
    SecurityExemptions --> B
    B --> G

    A --> C
    A --> D
    A --> E
    A --> F

    C --> DetectSecrets
    D --> PipAudit
    D --> NpmAudit

    DetectSecrets --> H
    PipAudit --> H
    NpmAudit --> H
    E --> H
    F --> H

    H --> G
    G -- "If not exempted" --> Findings[("List of SecurityFinding")]
```

**Sources:**
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:252-269]()
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:300-358]()
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:360-449]()
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:451-509]()

## Specialized Scanning Features

### Markdown Code Block Scanning
The toolkit audits code blocks within markdown files (like `SKILL.md`). The `SecurityScanner.scan_markdown_code_blocks()` method [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:511-550]() extracts code blocks using the regex `_CODE_BLOCK_RE` [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:206-206]() and applies security pattern matching for Python, JavaScript, and shell scripts.

### Security Exemptions
To manage false positives, the toolkit supports a `.security-exemptions.json` format. The `SecurityScanner.load_exemptions()` method [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:271-298]() loads these rules and filters out expired entries based on the `expires` field [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:289-290]().

**Example `.security-exemptions.json` format:**
```json
{
    "version": "1.0",
    "exemptions": [
        {
            "category": "secrets",
            "file": "tests/fixtures/mock.py",
            "line": 10,
            "justification": "Test fixture with mock credentials",
            "approved_by": "security-team",
            "expires": "2099-12-31"
        }
    ]
}
```

**Sources:**
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:271-298]()
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:511-550]()

## Component Mapping: Natural Language to Code Entity
This diagram maps high-level security concepts to specific classes and methods in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SecretScan["Secret Scanning"]
        DepScan["Dependency Auditing"]
        SupplyChain["Supply Chain Guard"]
        LockIntegrity["Lockfile Integrity"]
    end

    subgraph "Code Entity Space"
        SecurityScanner_scan_secrets["SecurityScanner.scan_secrets()"]
        SecurityScanner_scan_dependencies["SecurityScanner.scan_dependencies()"]
        SupplyChainGuard["SupplyChainGuard"]
        CheckLockfile["check_lockfile_integrity.py"]
    end

    SecretScan --> SecurityScanner_scan_secrets
    DepScan --> SecurityScanner_scan_dependencies
    SupplyChain --> SupplyChainGuard
    LockIntegrity --> CheckLockfile
```

**Sources:**
- [agent-governance-python/agent-compliance/src/agent_compliance/security/scanner.py:300-301]()
- [agent-governance-python/agent-compliance/src/agent_compliance/supply_chain.py:212-213]()
- [scripts/check_lockfile_integrity.py:3-9]()

## Automated Security Workflows
The toolkit employs several GitHub Actions and specialized scripts to maintain security posture:

- **Weekly Security Audit**: Monday 8:00 UTC schedule that runs dependency confusion checks via `check_dependency_confusion.py`, security skills scans using `security_scan.py`, and weak crypto checks [.github/workflows/weekly-security-audit.yml:4-103]().
- **Workflow Security Check**: Ensures `pull_request_target` RCE fixes are never reverted (MSRC-111178 regression check), specifically checking for HEAD ref checkouts and `persist-credentials: false` [.github/workflows/weekly-security-audit.yml:130-166]().
- **Supply Chain Check**: A PR gate that prevents co-modification of scanner code and dependencies (trip-wire) [.github/workflows/supply-chain-check.yml:49-78](). It also enforces version pinning for npm packages [.github/workflows/supply-chain-check.yml:84-132]().
- **Lockfile Integrity**: The `check_lockfile_integrity.py` script verifies lockfile hashes against upstream registry metadata (npm, crates.io, PyPI) to catch lockfile poisoning [scripts/check_lockfile_integrity.py:10-12]().

### Security Workflow Component Mapping

```mermaid
graph TD
    subgraph "GitHub Actions"
        WeeklyAudit["weekly-security-audit.yml"]
        SupplyChainGate["supply-chain-check.yml"]
    end

    subgraph "Audit Scripts"
        DepConfusion["check_dependency_confusion.py"]
        Scorecard["check_dependency_scorecard.py"]
        LockVerify["check_lockfile_integrity.py"]
        WorkflowShell["extract_workflow_shell.py"]
    end

    WeeklyAudit -- "Runs" --> DepConfusion
    SupplyChainGate -- "Invokes" --> Scorecard
    SupplyChainGate -- "Invokes" --> LockVerify
    WeeklyAudit -- "Analyzes CI" --> WorkflowShell
```

**Sources:**
- [.github/workflows/weekly-security-audit.yml:39-40]()
- [.github/workflows/supply-chain-check.yml:166-167]()
- [scripts/check_lockfile_integrity.py:3-5]()
- [scripts/extract_workflow_shell.py:3-4]()

---

# Page: Policy Linting, Integrity Verification, and Promotion

# Policy Linting, Integrity Verification, and Promotion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [action/README.md](action/README.md)
- [action/action.yml](action/action.yml)
- [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs](agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs)
- [agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs](agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/SandboxTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/SandboxTests.cs)
- [agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md](agent-governance-python/agent-compliance/docs/prompt-defense-vectors.md)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py](agent-governance-python/agent-compliance/src/agent_compliance/cli/red_team.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/integrity.py](agent-governance-python/agent-compliance/src/agent_compliance/integrity.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py](agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py)
- [agent-governance-python/agent-compliance/src/agent_compliance/verify.py](agent-governance-python/agent-compliance/src/agent_compliance/verify.py)
- [agent-governance-python/agent-compliance/tests/test_agt_cli.py](agent-governance-python/agent-compliance/tests/test_agt_cli.py)
- [agent-governance-python/agent-compliance/tests/test_cli_api_retry.py](agent-governance-python/agent-compliance/tests/test_cli_api_retry.py)
- [agent-governance-python/agent-compliance/tests/test_integrity_and_verify.py](agent-governance-python/agent-compliance/tests/test_integrity_and_verify.py)
- [agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py](agent-governance-python/agent-compliance/tests/test_integrity_cli_roundtrip.py)
- [agent-governance-python/agent-compliance/tests/test_prompt_defense.py](agent-governance-python/agent-compliance/tests/test_prompt_defense.py)
- [agent-governance-python/agent-compliance/tests/test_red_team_cli.py](agent-governance-python/agent-compliance/tests/test_red_team_cli.py)
- [agent-governance-python/agent-discovery/src/agent_discovery/cli/main.py](agent-governance-python/agent-discovery/src/agent_discovery/cli/main.py)
- [agent-governance-rust/agentmesh/src/sandbox.rs](agent-governance-rust/agentmesh/src/sandbox.rs)
- [agent-governance-rust/agentmesh/src/sandbox_test.rs](agent-governance-rust/agentmesh/src/sandbox_test.rs)
- [agent-governance-rust/agentmesh/src/trust.rs](agent-governance-rust/agentmesh/src/trust.rs)
- [agent-governance-typescript/tests/sandbox.test.ts](agent-governance-typescript/tests/sandbox.test.ts)

</details>



This section covers the mechanisms used to ensure the correctness, security, and controlled deployment of governance policies. It details the tools for identifying common authoring mistakes, the cryptographic verification of the governance engine via the `IntegrityVerifier`, and the automated workflows for promoting policy changes through CI/CD environments.

## Policy Linting

The policy validation workflow provides static analysis of YAML policy files to catch common errors before they reach the evaluation engine. It validates against the expected schema and ensures that policies are correctly formatted for the `PolicyEvaluator`.

### Implementation and Validation Logic
Policy validation is primarily driven by the `agent_compliance.lint_policy` module.
*   **Schema Validation**: The `lint_file` function checks for required top-level fields: `version`, `name`, and `rules` [agent-governance-python/agent-compliance/src/agent_compliance/lint_policy.py:32-32](). It further validates that `rules` is a list and not empty [agent-governance-python/agent-compliance/src/agent_compliance/lint_policy.py:270-277]().
*   **Value Constraints**: The linter enforces a strict allowlist for operations (e.g., `eq`, `contains`, `matches`) and actions (e.g., `allow`, `deny`, `audit`, `block`, `escalate`, `rate_limit`) [agent-governance-python/agent-compliance/src/agent_compliance/lint_policy.py:24-30]().
*   **AST-Based Line Mapping**: To provide precise error locations, the `_LineMap` class uses the `pyyaml` AST (`MappingNode`, `ScalarNode`) to resolve line numbers for specific keys, avoiding the inaccuracies of simple string grepping [agent-governance-python/agent-compliance/src/agent_compliance/lint_policy.py:112-152]().
*   **Conflict Detection**: The linter identifies overlapping rules where multiple entries have identical conditions but different actions, which could lead to non-deterministic evaluation [agent-governance-python/agent-compliance/src/agent_compliance/lint_policy.py:302-315]().

### CLI and GitHub Action Integration
The linter is invoked via the `agt lint-policy` command [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:11-11](). In CI/CD, the `Agent Governance Verify` GitHub Action can be configured to evaluate policies and fail if warnings or errors are found [action/action.yml:31-34](). The `policy-evaluate` command in the action uses `PolicyEvaluator` to check specific contexts against loaded policies [action/action.yml:137-172]().

**Diagram: Policy Linting and Validation Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PolicyYAML["policy.yaml"]
        LintReport["Lint_Result_Summary"]
    end

    subgraph "Code_Entity_Space"
        CLI["agent_compliance.cli.agt:cli"]
        LintFile["agent_compliance.lint_policy:lint_file"]
        LineMap["agent_compliance.lint_policy:_LineMap"]
        Result["agent_compliance.lint_policy:LintResult"]
    end

    PolicyYAML --> CLI
    CLI --> LintFile
    LintFile --> LineMap
    LintFile --> Result
    Result --> LintReport
```

Sources: [agent-governance-python/agent-compliance/src/agent_compliance/lint_policy.py:1-320](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:1-218](), [action/action.yml:9-34](), [action/action.yml:137-172]()

---

## Integrity Verification

Integrity verification ensures that the governance modules and their critical evaluation functions have not been tampered with. The `IntegrityVerifier` provides a "who watches the watcher" mechanism critical for high-assurance environments.

### The IntegrityVerifier Mechanism
The toolkit uses cryptographic hashing to maintain integrity across the governance stack:
1.  **File Hashing**: The `_hash_file` function calculates SHA-256 hashes for all files in the `GOVERNANCE_MODULES` list [agent-governance-python/agent-compliance/src/agent_compliance/integrity.py:177-183]().
2.  **Bytecode Hashing**: For runtime protection, the `_hash_function_bytecode` function uses `marshal.dumps(func.__code__)` to hash the compiled code object of sensitive functions [agent-governance-python/agent-compliance/src/agent_compliance/integrity.py:186-205](). This detects if a function's logic has been swapped (e.g., renaming global lookups or changing argument signatures) even if the file hash remains unchanged [agent-governance-python/agent-compliance/tests/test_integrity_and_verify.py:142-204]().
3.  **Manifest Verification**: The `IntegrityVerifier.verify()` method compares live hashes against an `integrity.json` manifest [agent-governance-python/agent-compliance/src/agent_compliance/integrity.py:315-330]().
4.  **Critical Functions**: The system specifically monitors `PolicyEngine.evaluate`, `PolicyConflictResolver.resolve`, `AuditChain.add_entry`, and `CardRegistry.is_verified` [agent-governance-python/agent-compliance/src/agent_compliance/integrity.py:60-65]().

### Security and Reputation Checks
The `agent-compliance` package includes tools to verify the integrity of the contributor supply chain:
*   **Contributor Reputation**: `contributor_check.py` evaluates GitHub profiles for coordinated inauthentic behavior and account-shape anomalies [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-16]().
*   **Credential Laundering**: `credential_audit.py` detects when merged PRs are used as "spray credentials" across other repositories [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8]().
*   **Prompt Defense**: `prompt_defense.py` evaluates system prompts for defense against 17 attack vectors (OWASP LLM Top 10 + OWASP ASI) [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-22]().

**Diagram: Integrity Verification Architecture**
```mermaid
graph TD
    subgraph "Storage_Space"
        Manifest["integrity.json"]
        Modules["GOVERNANCE_MODULES"]
    end

    subgraph "Code_Entity_Space"
        Verifier["agent_compliance.integrity:IntegrityVerifier"]
        HashFile["agent_compliance.integrity:_hash_file"]
        HashBytecode["agent_compliance.integrity:_hash_function_bytecode"]
        Report["agent_compliance.integrity:IntegrityReport"]
        MainCLI["agent_compliance.cli.agt:cli"]
    end

    MainCLI -- "agt integrity" --> Verifier
    Verifier -- "reads" --> Manifest
    Verifier --> HashFile
    Verifier --> HashBytecode
    HashFile -- "scans" --> Modules
    HashBytecode -- "inspects" --> Modules
    Verifier --> Report
```

Sources: [agent-governance-python/agent-compliance/src/agent_compliance/integrity.py:1-210](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:183-183](), [agent-governance-python/agent-compliance/tests/test_integrity_and_verify.py:101-204](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/contributor_check.py:4-16](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/credential_audit.py:4-8](), [agent-governance-python/agent-compliance/src/agent_compliance/prompt_defense.py:5-22]()

---

## Promotion Workflow and CI/CD Gates

The toolkit implements a structured promotion workflow managed through GitHub Actions to move policies and agent code through maturity levels.

### Promotion Gates in CI/CD
Policy and code changes are promoted through the following automated gates:
*   **Governance Verification Gate**: The `agent-governance-verify` action runs the `governance-verify` command, checking for `OWASP_ASI_CONTROLS` compliance [agent-governance-python/agent-compliance/src/agent_compliance/verify.py:59-110](), [action/action.yml:106-124]().
*   **Marketplace Verification**: For plugin promotion, the `marketplace-verify` command validates plugin manifests against marketplace policy requirements [action/action.yml:126-135]().
*   **Regression Testing**: The `agt test` command replays policy test fixtures to ensure changes do not introduce regressions in policy decisions [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:204-218]().
*   **Policy Evaluation**: The `policy-evaluate` command allows CI to verify that specific input contexts result in the expected `allow`/`deny` verdicts [action/action.yml:137-172]().

### GitHub Action Implementation
The `action/action.yml` file serves as a composite entry point that installs the `agent-governance-toolkit[full]` package and executes the requested verification command (`governance-verify`, `marketplace-verify`, `policy-evaluate`, or `all`) [action/action.yml:60-172](). The toolkit version is enforced as an exact release or pre-release (e.g., 3.7.0 or 3.7.0rc1) [action/action.yml:82-85]().

**Diagram: CI/CD Promotion Workflow**
```mermaid
graph TD
    subgraph "Developer_Workflow"
        PR_Creation["Pull Request Creation"]
        Code_Changes["Code/Policy Changes"]
    end

    subgraph "GitHub_Actions_CI_CD"
        Governance_Verify_Action["action/action.yml"]
        Marketplace_Verify["agent_marketplace.cli_commands:verify"]
        Policy_Test["agent_compliance.cli.agt:test"]
    end

    PR_Creation --> Code_Changes
    Code_Changes --> Governance_Verify_Action
    Governance_Verify_Action -- "command=governance-verify" --> ASI_Check["agent_compliance.verify:GovernanceVerifier"]
    Governance_Verify_Action -- "command=marketplace-verify" --> Marketplace_Verify
    Governance_Verify_Action -- "command=policy-evaluate" --> Policy_Test
    
    ASI_Check --> Status["status=pass/fail"]
```

Sources: [action/action.yml:1-172](), [agent-governance-python/agent-compliance/src/agent_compliance/verify.py:59-110](), [agent-governance-python/agent-compliance/src/agent_compliance/cli/agt.py:204-218]()

---

## Sandbox Integrity and Verification

The toolkit also enforces integrity at the execution level through sandboxed environments.

*   **Sandbox Providers**: The `SandboxProvider` trait in Rust defines the lifecycle for hardened execution [agent-governance-rust/agentmesh/src/sandbox.rs:158-201](). A similar `ISandboxProvider` interface exists in the .NET SDK [agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs:1-25]().
*   **Docker Hardening**: The `DockerSandboxProvider` manages hardened containers with dropped capabilities (`--cap-drop ALL`), no-new-privileges, and network isolation [agent-governance-rust/agentmesh/src/sandbox.rs:9-11](), [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs:54-65]().
*   **Resource Limits**: Integrity of the host system is maintained by strictly limiting memory, CPU, and timeout durations for every sandbox session [agent-governance-rust/agentmesh/src/sandbox.rs:82-104](), [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs:67-73]().
*   **Trust Scoring**: The `TrustManager` tracks agent behavior and adjusts trust scores (0-1000 scale), which can trigger sandbox level adjustments or revocation [agent-governance-rust/agentmesh/src/trust.rs:4-42]().

**Diagram: Sandbox Execution Lifecycle**
```mermaid
graph TD
    subgraph "Runtime_Host"
        Provider["agent_governance_rust.agentmesh.sandbox:DockerSandboxProvider"]
        Container["Hardened Docker Container"]
    end

    subgraph "Code_Entity_Space"
        Create["create_session"]
        Execute["execute_code"]
        Destroy["destroy_session"]
        Result["agent_governance_rust.agentmesh.sandbox:SandboxResult"]
    end

    Create --> Provider
    Provider --> Container
    Execute --> Container
    Container --> Result
    Destroy --> Container
```

Sources: [agent-governance-rust/agentmesh/src/sandbox.rs:1-221](), [agent-governance-rust/agentmesh/src/sandbox_test.rs:133-161](), [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs:15-160](), [agent-governance-rust/agentmesh/src/trust.rs:4-101]()

---

# Page: Extended Compliance Frameworks (SOC2, EU AI Act, NIST, ISO 42001)

# Extended Compliance Frameworks (SOC2, EU AI Act, NIST, ISO 42001)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MAINTAINERS.md](MAINTAINERS.md)
- [agent-governance-python/agent-compliance/tests/test_contributor_check.py](agent-governance-python/agent-compliance/tests/test_contributor_check.py)
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py](agent-governance-python/agent-discovery/src/agent_discovery/risk.py)
- [agent-governance-python/agent-discovery/tests/test_risk.py](agent-governance-python/agent-discovery/tests/test_risk.py)
- [agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py](agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py](agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py)
- [agent-governance-python/agent-mesh/tests/test_expired_certs.py](agent-governance-python/agent-mesh/tests/test_expired_certs.py)
- [agent-governance-python/agent-mesh/tests/test_mtls.py](agent-governance-python/agent-mesh/tests/test_mtls.py)
- [agent-governance-python/agent-os/modules/atr/atr/tools/safe/text_tool.py](agent-governance-python/agent-os/modules/atr/atr/tools/safe/text_tool.py)
- [agent-governance-python/agent-os/modules/caas/tests/test_time_decay.py](agent-governance-python/agent-os/modules/caas/tests/test_time_decay.py)
- [agent-governance-python/agent-os/modules/nexus/dmz.py](agent-governance-python/agent-os/modules/nexus/dmz.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py](agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py)
- [agent-governance-typescript/agent-os-vscode/src/test/server/governanceServer.test.ts](agent-governance-typescript/agent-os-vscode/src/test/server/governanceServer.test.ts)
- [docs/ADOPTERS.md](docs/ADOPTERS.md)
- [docs/COMMUNITY.md](docs/COMMUNITY.md)
- [docs/GOVERNANCE.md](docs/GOVERNANCE.md)
- [docs/MAINTAINERS.md](docs/MAINTAINERS.md)
- [docs/compliance/eu-ai-act-checklist.md](docs/compliance/eu-ai-act-checklist.md)
- [docs/proposals/LFAI-PROPOSAL.md](docs/proposals/LFAI-PROPOSAL.md)
- [docs/proposals/OWASP-ASI-PROPOSAL.md](docs/proposals/OWASP-ASI-PROPOSAL.md)
- [examples/policies/african-regulatory/rego/jurisdiction-router.rego](examples/policies/african-regulatory/rego/jurisdiction-router.rego)
- [examples/policies/india-regulatory/README.md](examples/policies/india-regulatory/README.md)
- [examples/policies/india-regulatory/aadhaar-pii-protection.yaml](examples/policies/india-regulatory/aadhaar-pii-protection.yaml)
- [examples/policies/india-regulatory/certin-2022-directions.yaml](examples/policies/india-regulatory/certin-2022-directions.yaml)
- [examples/policies/india-regulatory/dpdp-data-protection.yaml](examples/policies/india-regulatory/dpdp-data-protection.yaml)
- [examples/policies/india-regulatory/rbi-data-localization.yaml](examples/policies/india-regulatory/rbi-data-localization.yaml)
- [examples/policies/india-regulatory/rego/aadhaar-pii-protection.rego](examples/policies/india-regulatory/rego/aadhaar-pii-protection.rego)
- [examples/policies/india-regulatory/rego/certin-2022-directions.rego](examples/policies/india-regulatory/rego/certin-2022-directions.rego)
- [examples/policies/india-regulatory/rego/dpdp-data-protection.rego](examples/policies/india-regulatory/rego/dpdp-data-protection.rego)
- [examples/policies/india-regulatory/rego/rbi-data-localization.rego](examples/policies/india-regulatory/rego/rbi-data-localization.rego)
- [examples/policies/india-regulatory/rego/sebi-governance.rego](examples/policies/india-regulatory/rego/sebi-governance.rego)

</details>



The Agent Governance Toolkit (AGT) provides a comprehensive mapping and technical implementation for major regulatory and security frameworks. This page documents the toolkit's alignment with SOC2 Type II, the EU AI Act, NIST AI RMF, ISO 42001, and CIS Controls v8.1, providing the technical evidence, data flows, and schemas required for compliance audits.

## SOC2 Type II: Trust Service Criteria Mapping

The toolkit addresses SOC2 Type II controls across Security, Availability, and Processing Integrity. The core enforcement mechanism relies on the `PolicyEvaluator` and the 4-tier execution ring model.

### Technical Implementation
*   **CC5.1 (Risk Mitigation):** Every agent action is evaluated by `PolicyEvaluator` before execution.
*   **CC6.7 (Privilege Restriction):** Implementation of **Execution Rings (Ring 0-3)** where Ring 0 is reserved for the kernel and Ring 3 for untrusted sandboxed agents.
*   **CC7.1 (Tamper-Evident Logging):** Use of `MerkleAuditChain` with SHA-256 hash chaining to provide inclusion proofs for audit logs.
*   **CC1.4 (Accountability):** Role-Based Access Control (RBAC) with 4 roles: `READER`, `WRITER`, `ADMIN`, and `AUDITOR`.

### SOC2 Compliant Tool Call Pipeline
The following diagram illustrates how a tool call satisfies SOC2 Security and Processing Integrity criteria through the AGT pipeline.

**SOC2 Compliant Tool Call Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User wants to delete a record"]
    end

    subgraph "Code Entity Space"
        Agent["Agent Logic"]
        Evaluator["PolicyEvaluator.evaluate()"]
        Rings["RingEnforcer.check_privilege()"]
        Audit["AuditEntry"]
        Redactor["CredentialRedactor.redact()"]
        Gateway["MCPGateway"]
    end

    UserIntent --> Agent
    Agent -- "Request Tool Call" --> Evaluator
    Evaluator -- "CC5.1: Policy Check" --> Rings
    Rings -- "CC6.7: Privilege Check" --> Gateway
    Gateway -- "Audit Logic" --> Audit
    Audit -- "CC7.1: Signed Entry" --> Redactor
    Redactor -- "C1: PII Redaction" --> FinalLog["Immutable Audit Store"]
```
Sources: [docs/proposals/LFAI-PROPOSAL.md:61-73](), [docs/COMMUNITY.md:71-71]()

---

## EU AI Act (Regulation 2024/1689)

The toolkit maps specifically to requirements for **High-Risk AI Systems** (Annex III) and provides tools for Fundamental Rights Impact Assessments (FRIA), post-market monitoring, and Data Provenance.

### High-Risk Classification and Indicators
The toolkit includes a risk classifier that evaluates agent profiles against EU AI Act risk tiers and specific high-risk indicators [docs/compliance/eu-ai-act-checklist.md:76-78]().

| Component | Location | Mechanism |
|-----------|----------|-----------|
| `RiskLevel` Enum | `compliance_checker.py` | 4 tiers: Unacceptable, High, Limited, Minimal [docs/compliance/eu-ai-act-checklist.md:81-81]() |
| `RiskClassifier` | `compliance_checker.py` | Maps `HIGH_RISK_DOMAINS` and `HIGH_RISK_CAPABILITIES` [docs/compliance/eu-ai-act-checklist.md:82-82]() |
| `assess_risk_category` | `agent_control_plane/compliance.py` | Keyword-based indicator assessment (e.g., biometrics, critical infrastructure) [docs/compliance/eu-ai-act-checklist.md:83-83]() |

### Technical Documentation and Record-Keeping
*   **Art. 11 (Technical Documentation):** The toolkit generates technical documentation evidence via the Annex IV exporter, supporting Article 11 revalidation against the evidence pipeline [docs/compliance/eu-ai-act-checklist.md:16-16]().
*   **Art. 12 (Logging):** High-risk systems must enable automatic recording of events. AGT implements this via `AuditEntry` and structured traces [docs/proposals/LFAI-PROPOSAL.md:72-72]().
*   **Art. 14 (Human Oversight):** Supported through human-in-the-loop approval gates and `MCP Security Gateway` parameter sanitization [docs/compliance/eu-ai-act-checklist.md:177-177]().

### Conformity Assessment
The toolkit provides a `compliance_checker.py` tool to perform conformity assessments, though currently, several articles (Art. 6, 9, 26) are rated as **Partial with High conformity risk** [docs/compliance/eu-ai-act-checklist.md:22-35]().

---

## NIST AI RMF 1.0 Alignment

The toolkit is assessed against the NIST AI Risk Management Framework, addressing functions like Govern, Map, Measure, and Manage [docs/COMMUNITY.md:72-72]().

### Key Mappings
*   **GOVERN:** Implemented via the core policy engine and `CapabilitySandbox` which enforces governance policies on all tool calls [docs/proposals/LFAI-PROPOSAL.md:63-66]().
*   **MAP:** Identification of shadow AI agents and inventory reconciliation using `RiskScorer` [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:1-10]().
*   **MEASURE:** Provided by `SloEngine` and `ErrorBudgetTracker` for tracking reliability and performance metrics [docs/proposals/LFAI-PROPOSAL.md:82-82]().
*   **MANAGE:** Risk response mechanisms include the `CircuitBreaker` and `KillSwitch` for emergency termination of anomalous agents [docs/proposals/LFAI-PROPOSAL.md:71-73]().

Sources: [docs/proposals/LFAI-PROPOSAL.md:63-73](), [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:1-20]()

---

## ISO 42001 and CIS Controls v8.1

The toolkit provides the infrastructure for ISO 42001 (AI Management System) through its monitoring and reliability modules.

### ISO 42001: Monitoring and Analysis
The **Agent SRE** package provides monitoring and analysis via the `rogue_detector.py` which performs composite behavioral risk scoring, entropy deviation analysis, and capability profile violation checks [docs/compliance/eu-ai-act-checklist.md:110-110]().

### CIS Controls v8.1 Mapping
*   **Control 3 (Data Protection):** Addressed by `pii_leakage` policy packs and `MTLSIdentityVerifier` which ensures encrypted agent-to-agent communication [examples/policies/african-regulatory/rego/jurisdiction-router.rego:37-37](), [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:60-66]().
*   **Control 6 (Access Control Management):** Enforced via `Execution Rings` and `AgentIdentity` (Ed25519 DIDs) which provide strict privilege boundaries and authorization provenance [docs/proposals/LFAI-PROPOSAL.md:20-20](), [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:7-13]().

---

## Incident Response Workflow

The toolkit defines a structured workflow for handling AI-specific incidents (e.g., tool misuse, anomalous behavior, or prompt injection).

1.  **Detection:** `rogue_detector.py` identifies behavioral anomalies while `Prompt Injection Detection` blocks malicious input patterns [docs/compliance/eu-ai-act-checklist.md:110-110](), [docs/proposals/LFAI-PROPOSAL.md:65-65]().
2.  **Containment:** The `KillSwitch` provides emergency termination, and `CircuitBreaker` isolate failing components to prevent cascading failure [docs/proposals/LFAI-PROPOSAL.md:71-73]().
3.  **Analysis:** Structured audit logging through `IncidentTimeline` allows for the reconstruction of the full decision context for post-incident batch audits [docs/proposals/LFAI-PROPOSAL.md:72-72]().

**Incident Response Flow**
```mermaid
graph LR
    subgraph "Detection Layer"
        RD["rogue_detector.py"]
        PID["PromptInjectionDetector"]
    end

    subgraph "Containment Layer"
        KS["KillSwitch.terminate()"]
        CB["CircuitBreaker.open()"]
    end

    subgraph "Reporting Layer"
        Audit["AuditEntry"]
        IT["IncidentTimeline.reconstruct()"]
    end

    RD --> KS
    PID --> CB
    KS --> Audit
    CB --> Audit
    Audit --> IT
```

Sources: [docs/compliance/eu-ai-act-checklist.md:110-112](), [docs/proposals/LFAI-PROPOSAL.md:63-73]()

---

# Page: .NET SDK (Microsoft.AgentGovernance)

# .NET SDK (Microsoft.AgentGovernance)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [agent-governance-claude-code/.claude-plugin/plugin.json](agent-governance-claude-code/.claude-plugin/plugin.json)
- [agent-governance-claude-code/test/sync-marketplace.test.mjs](agent-governance-claude-code/test/sync-marketplace.test.mjs)
- [agent-governance-dotnet/README.md](agent-governance-dotnet/README.md)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj](agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernanceMcpServerBuilderExtensions.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernanceMcpServerBuilderExtensions.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernanceMcpServerOptionsSetup.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernanceMcpServerOptionsSetup.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernedMcpServerTool.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernedMcpServerTool.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceOptions.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceOptions.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceRuntime.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceRuntime.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md)
- [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj](agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj](agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/McpGovernanceExtensionsTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/McpGovernanceExtensionsTests.cs)
- [agent-governance-typescript/tests/verify.test.ts](agent-governance-typescript/tests/verify.test.ts)
- [docs/packages/dotnet-sdk.md](docs/packages/dotnet-sdk.md)
- [scripts/sync-claude-marketplace-version.mjs](scripts/sync-claude-marketplace-version.mjs)
- [scripts/sync-version.py](scripts/sync-version.py)

</details>



The `.NET SDK` (`Microsoft.AgentGovernance`) provides a high-performance, .NET 8.0 native implementation of the Agent Governance Toolkit [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj:4-8](). It is designed for seamless integration with the **Microsoft Agent Framework (MAF)**, **Semantic Kernel**, and **Model Context Protocol (MCP)**, offering a suite of tools for policy enforcement, zero-trust identity, and Site Reliability Engineering (SRE) for autonomous agents [agent-governance-dotnet/README.md:8-10]().

The SDK is distributed as signed NuGet packages, including specialized extensions for MCP and Microsoft Agents [agent-governance-dotnet/README.md:22-27]().

## System Architecture

The .NET SDK is organized around the `GovernanceKernel`, which acts as a central facade for the various governance subsystems [agent-governance-dotnet/README.md:50-57](). It targets `net8.0` and provides specialized extensions for the official Model Context Protocol C# SDK [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj:4-9]().

### Code-to-System Mapping
The following diagram illustrates how .NET code entities map to the governance system's logical components.

**Diagram: .NET SDK Entity Mapping**
```mermaid
graph TD
    subgraph "ApplicationSpace"
        [AgentApp] --> |"calls"| GK["GovernanceKernel"]
        [AgentApp] --> |"uses"| SO["SagaOrchestrator"]
        [McpServer] --> |"extension"| AMB["IMcpServerBuilder.WithGovernance"]
        [Microsoft.Agents.AI] --> |"extension"| MAFE["AIAgentBuilder.WithGovernance"]
    end

    subgraph "Microsoft.AgentGovernanceSDK"
        GK["GovernanceKernel"] --> PE["PolicyEngine"]
        GK["GovernanceKernel"] --> AE["AuditEmitter"]
        GK["GovernanceKernel"] --> RL["RateLimiter"]
        GK["GovernanceKernel"] --> SE["SloEngine"]
        GK["GovernanceKernel"] --> CB["CircuitBreaker"]
        GK["GovernanceKernel"] --> PID["PromptInjectionDetector"]
        
        AMB["IMcpServerBuilder.WithGovernance"] --> GM["GovernedMcpServerTool"]
        GM["GovernedMcpServerTool"] --> |"wraps"| GK
        GM["GovernedMcpServerTool"] --> |"uses"| MRS["McpResponseSanitizer"]

        MAFE["AIAgentBuilder.WithGovernance"] --> GMW["GovernanceMiddleware"]
        GMW["GovernanceMiddleware"] --> |"wraps"| GK
    end

    subgraph "IdentityAndTrust"
        AI["AgentIdentity"] --> |"supports"| Ed25519["Ed25519 (C#)"]
        AI["AgentIdentity"] --> |"supports"| ECDSA["ECDSA P-256"]
        AI["AgentIdentity"] --> |"supports"| HMAC["Compatibility/HMAC"]
        TV["TrustVerifier"] --> |"verifies"| AI
        FTS["FileTrustStore"] --> |"stores"| AI
    end
```
Sources: [agent-governance-dotnet/README.md:46-72](), [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md:27-41](), [docs/packages/dotnet-sdk.md:145-157](), [docs/packages/dotnet-sdk.md:165-180](), [docs/packages/dotnet-sdk.md:165-188](), [agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj:9]()

## Key Components

### GovernanceKernel
The `GovernanceKernel` is the primary entry point, wiring together the `PolicyEngine`, `AuditEmitter`, and various security guards [agent-governance-dotnet/README.md:50-57](). Developers evaluate tool calls using `EvaluateToolCall(agentId, toolName, args)` [agent-governance-dotnet/README.md:60-64](). Configuration is managed via `GovernanceOptions`, which controls toggles like `EnableRings`, `EnableCircuitBreaker`, and `EnablePromptInjectionDetection` [agent-governance-dotnet/README.md:53-56]().

### Model Context Protocol (MCP) Integration
The `Microsoft.AgentGovernance.Extensions.ModelContextProtocol` package adds governance to MCP servers. By calling `.WithGovernance()`, it wires policy evaluation, MCP tool-definition scanning, and response sanitization for servers built with `IMcpServerBuilder` [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md:27-41](). It requires an authenticated agent identity by default (`RequireAuthenticatedAgentId = true`) [agent-governance-dotnet/README.md:117-125](). Identity resolution is handled via an `AgentIdResolver` which maps a `ClaimsPrincipal` to a DID [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md:35-37]().

### Policy Engine
The `PolicyEngine` handles YAML and JSON policy rules [agent-governance-dotnet/README.md:120-130](). It supports native rules, OPA/Rego, and Cedar backends [agent-governance-dotnet/README.md:149-173](). It uses various conflict resolution strategies like `DenyOverrides`, `AllowOverrides`, and `PriorityFirstMatch` [agent-governance-dotnet/README.md:140-146]().

### Security and Identity
*   **AgentIdentity**: Provides DID-based identity (e.g., `did:mesh:`, `did:mcp:`) supporting sponsor metadata, delegation, and .NET 8 compatibility signing [agent-governance-dotnet/README.md:189-195](). It supports native asymmetric signing using `ECDSA P-256` and JWKS export [docs/packages/dotnet-sdk.md:145-157]().
*   **TrustVerifier**: Provides peer verification using challenge-response protocols to ensure a peer possesses the signing key for their DID.
*   **FileTrustStore**: A persistent storage mechanism for trusted agent identities and their associated metadata.
*   **Execution Rings**: Implements a 4-tier privilege model (Ring 0–3) where agent capabilities (like write access or network calls) are restricted based on trust score thresholds [docs/packages/dotnet-sdk.md:165-188]().

### Reliability (SRE)
*   **SloEngine**: Tracks Service Level Objectives (SLOs) and consumes error budgets based on agent performance [agent-governance-dotnet/README.md:8-10]().
*   **CircuitBreaker**: A state machine that prevents cascading failures during high-latency governance evaluations, enabled via `GovernanceOptions.EnableCircuitBreaker` [agent-governance-dotnet/README.md:56-57]().
*   **Rate Limiting**: Sliding window rate limiter integrated into the policy engine, supporting expressions like "100/minute" [agent-governance-dotnet/README.md:178-182]().
*   **SagaOrchestrator**: Manages multi-step agent transactions, ensuring atomicity through compensating actions.

## Data Flow: Tool Call Evaluation

The following diagram bridges the natural language intent of an agent calling a tool to the specific code execution path in the .NET SDK.

**Diagram: .NET Tool Call Governance Flow**
```mermaid
sequenceDiagram
    participant A as "Agent / MCP Client"
    participant GK as "GovernanceKernel"
    participant PID as "PromptInjectionDetector"
    participant PE as "PolicyEngine"
    participant AE as "AuditEmitter"

    A->>GK: EvaluateToolCall("file_write", args)
    GK->>PID: ScanText(args)
    Note over PID: "PromptInjectionDetector"
    PID-->>GK: "DetectionResult (IsInjection)"
    
    GK->>PE: Evaluate(agentId, context)
    Note over PE: "PolicyEngine.Evaluate()"
    PE-->>GK: "PolicyDecision (Allowed/Denied)"
    
    GK->>AE: Emit(GovernanceEvent)
    GK-->>A: "ToolCallResult (Allowed/Denied)"
```
Sources: [agent-governance-dotnet/README.md:46-72](), [docs/packages/dotnet-sdk.md:46-72]()

## Child Pages

For detailed technical documentation and implementation guides, see:

*   **[GovernanceKernel and Middleware](#10.1)**: Covers the `GovernanceKernel.EvaluateToolCall` entrypoint, `GovernanceMiddleware` for ASP.NET Core, `AgentIdentity` (Ed25519 in C#), `FileTrustStore`, `AuditEmitter`, and integration with Microsoft Agent Framework and Semantic Kernel.
*   **[SRE, Security, and Testing in .NET](#10.2)**: Covers the .NET `SloEngine`, `ErrorBudgetTracker`, `CircuitBreaker` state machine, `RateLimiter`, `PromptInjectionDetector` (regex/encoding/canary token detection), `GovernanceMetrics` telemetry, and the comprehensive test suite (SagaOrchestrator, PromptInjection, ExecutionRings, SRE tests).

---
**Sources:**
* [agent-governance-dotnet/README.md:8-10]()
* [agent-governance-dotnet/README.md:22-27]()
* [agent-governance-dotnet/README.md:46-72]()
* [agent-governance-dotnet/README.md:117-130]()
* [agent-governance-dotnet/README.md:140-146]()
* [agent-governance-dotnet/README.md:149-173]()
* [agent-governance-dotnet/README.md:178-182]()
* [agent-governance-dotnet/README.md:189-195]()
* [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj:4-8]()
* [agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj:9]()
* [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj:4-9]()
* [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md:27-41]()
* [docs/packages/dotnet-sdk.md:145-157]()
* [docs/packages/dotnet-sdk.md:165-180]()
* [docs/packages/dotnet-sdk.md:165-188]()

---

# Page: GovernanceKernel and Middleware

# GovernanceKernel and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [agent-governance-claude-code/.claude-plugin/plugin.json](agent-governance-claude-code/.claude-plugin/plugin.json)
- [agent-governance-claude-code/test/sync-marketplace.test.mjs](agent-governance-claude-code/test/sync-marketplace.test.mjs)
- [agent-governance-dotnet/AgentGovernance.sln](agent-governance-dotnet/AgentGovernance.sln)
- [agent-governance-dotnet/examples/AspNetMiddleware/AspNetMiddleware.csproj](agent-governance-dotnet/examples/AspNetMiddleware/AspNetMiddleware.csproj)
- [agent-governance-dotnet/examples/AspNetMiddleware/Controllers/AdminController.cs](agent-governance-dotnet/examples/AspNetMiddleware/Controllers/AdminController.cs)
- [agent-governance-dotnet/examples/AspNetMiddleware/Controllers/ItemsController.cs](agent-governance-dotnet/examples/AspNetMiddleware/Controllers/ItemsController.cs)
- [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs](agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs)
- [agent-governance-dotnet/examples/AspNetMiddleware/Program.cs](agent-governance-dotnet/examples/AspNetMiddleware/Program.cs)
- [agent-governance-dotnet/examples/AspNetMiddleware/README.md](agent-governance-dotnet/examples/AspNetMiddleware/README.md)
- [agent-governance-dotnet/examples/AspNetMiddleware/SkipGovernanceAttribute.cs](agent-governance-dotnet/examples/AspNetMiddleware/SkipGovernanceAttribute.cs)
- [agent-governance-dotnet/examples/AspNetMiddleware/appsettings.json](agent-governance-dotnet/examples/AspNetMiddleware/appsettings.json)
- [agent-governance-dotnet/examples/AspNetMiddleware/policies/aspnet.yaml](agent-governance-dotnet/examples/AspNetMiddleware/policies/aspnet.yaml)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj](agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj)
- [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj](agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj)
- [agent-governance-dotnet/src/AgentGovernance/Policy/ConflictResolution.cs](agent-governance-dotnet/src/AgentGovernance/Policy/ConflictResolution.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/Policy.cs](agent-governance-dotnet/src/AgentGovernance/Policy/Policy.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyDecision.cs](agent-governance-dotnet/src/AgentGovernance/Policy/PolicyDecision.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs](agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs](agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/IdentityRegistry.cs](agent-governance-dotnet/src/AgentGovernance/Trust/IdentityRegistry.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/Jwk.cs](agent-governance-dotnet/src/AgentGovernance/Trust/Jwk.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/TrustVerifier.cs](agent-governance-dotnet/src/AgentGovernance/Trust/TrustVerifier.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentIdentityTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/AgentIdentityTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/JwkTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/JwkTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyAdvancedTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyAdvancedTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyEngineTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyEngineTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/TrustVerifierTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/TrustVerifierTests.cs)
- [agent-governance-typescript/tests/verify.test.ts](agent-governance-typescript/tests/verify.test.ts)
- [scripts/sync-claude-marketplace-version.mjs](scripts/sync-claude-marketplace-version.mjs)
- [scripts/sync-version.py](scripts/sync-version.py)

</details>



The .NET SDK (`Microsoft.AgentGovernance`) provides a high-performance, type-safe implementation of the governance stack for .NET 8.0 applications [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj:4-8](). The `GovernanceKernel` serves as the primary facade, orchestrating policy evaluation, identity verification, and reliability patterns like circuit breakers and rate limiting [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj:7-8]().

## GovernanceKernel Entrypoint

The `GovernanceKernel` class is the central integration point for developers. It wires together the `PolicyEngine`, `AuditEmitter`, and various middleware components to provide a unified API for governing agent actions.

### Key Responsibilities
*   **Initialization**: Loads YAML or JSON policies and configures the `ConflictResolutionStrategy` (e.g., `DenyOverrides`, `PriorityFirstMatch`) [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:30-31]().
*   **Tool Call Evaluation**: Provides the `EvaluateToolCall` method to intercept and validate agent tool requests before execution.
*   **Component Management**: Manages the lifecycle of `SagaOrchestrator`, `SloEngine`, and optional security components like the `PromptInjectionDetector`.

### Policy Evaluation Logic
The kernel leverages the `PolicyEngine` to process requests. The engine maintains thread-safe collections of policies and external backends using a `_snapshotLock` to ensure atomic observation during evaluation [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:15-21]().

Sources: [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:13-31](), [agent-governance-dotnet/src/AgentGovernance/AgentGovernance.csproj:7-8]()

---

## GovernanceMiddleware and Integrations

The toolkit provides specialized middleware and extensions to integrate with modern agent protocols and frameworks.

### ASP.NET Core Middleware
The `GovernanceCheckMiddleware` example demonstrates how to intercept inbound HTTP requests and convert them into synthetic "tool calls" for evaluation [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:11-23]().
*   **Synthetic Tool Naming**: Requests are mapped to a tool name format: `HTTP_{METHOD}_{routeTemplate}` (e.g., `HTTP_GET_/api/items/{id}`) [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:67-67]().
*   **Identity Resolution**: Resolves agent identity from the authenticated `HttpContext.User`, falling back to `did:agentmesh:http-anonymous` for unauthenticated requests [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:133-158]().
*   **Fail-Closed Design**: The middleware catches evaluation exceptions and returns a `500 Internal Server Error` to prevent unauthorized access during system failures [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:83-102]().
*   **Bypass Mechanism**: Endpoints decorated with `SkipGovernanceAttribute` bypass the check [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:45-50]().

### Model Context Protocol (MCP) Integration
The `Microsoft.AgentGovernance.Extensions.ModelContextProtocol` package adds governance to `IMcpServerBuilder` via `WithGovernance(...)` [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj:9-10]().

### Microsoft Agent Framework (MAF) Integration
The `Microsoft.AgentGovernance.Extensions.Microsoft.Agents` package enables policy enforcement via `WithGovernance()` extension methods on `AIAgentBuilder` [agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj:7-10](). It targets `Microsoft.Agents.AI` (v1.13.0+) [agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj:31-32]().

### Data Flow: Agent Loop to Policy Decision
Title: ".NET Governance Evaluation Pipeline"
```mermaid
graph TD
    subgraph "InboundSpace [Agent Framework]"
        A["Agent/McpServer"] -->|"WithGovernance"| B["GovernanceCheckMiddleware"]
        B -->|"ResolveAgentId"| C["AgentIdentity (did:mesh:...)"]
    end

    subgraph "KernelSpace [GovernanceKernel]"
        C --> D["GovernanceKernel.EvaluateToolCall"]
        D --> E["ToolContext: {tool_name, args}"]
    end

    subgraph "PolicySpace [PolicyEngine]"
        E --> F["PolicyEngine.Evaluate"]
        F --> G["External Backends (OPA/Cedar)"]
        G --> H["PolicyDecision (Allow/Deny/Warn)"]
    end

    subgraph "ResponseSpace [Enforcement]"
        H --> I{"Allowed?"}
        I -->|"Yes"| J["Proceed to Tool Execution"]
        I -->|"No"| K["Block & Return 403/429 Response"]
    end
```
Sources: [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:159-208](), [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:42-131](), [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj:9-10]()

---

## AgentIdentity and Cryptographic Trust

The toolkit uses agent identities with Decentralized Identifier (DID) support to ensure non-repudiation and zero-trust security.

### Implementation Details
*   **DID Formats**: Supports `did:mesh:`, `did:agentmesh:` (legacy), and `did:mcp:` prefixes [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs:52-62]().
*   **Signing Algorithms**: Supports native asymmetric signing using `EcdsaP256` and legacy `Compatibility` (HMAC-based) modes [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs:27-38]().
*   **Lifecycle Status**: Identities track status as `Active`, `Suspended`, or `Revoked` [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs:12-22]().
*   **Trust Verification**: `TrustVerifier.VerifyPeer` validates that a peer possesses the private key corresponding to its claimed DID using a 32-byte challenge [agent-governance-dotnet/tests/AgentGovernance.Tests/TrustVerifierTests.cs:12-21]().

### Identity Code Mapping
Title: "AgentIdentity and Trust Entities"
```mermaid
classDiagram
    class AgentIdentity {
        +String Did
        +byte[] PublicKey
        +IdentityStatus Status
        +IdentitySigningAlgorithm SigningAlgorithm
        +IsActive() Boolean
        +Sign(data) byte[]
    }
    class TrustVerifier {
        +VerifyPeer(peerId, identity, challenge, signature) Boolean
    }
    class PolicyEngine {
        +Evaluate(agentDid, context) PolicyDecision
    }
    class GovernanceCheckMiddleware {
        +InvokeAsync(context) Task
        -ResolveAgentId(context) String
    }
    
    AgentIdentity --> TrustVerifier : "Proof Material"
    GovernanceCheckMiddleware ..> AgentIdentity : "Resolves Identity"
    PolicyEngine ..> AgentIdentity : "Uses Normalized DID"
```
Sources: [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs:44-190](), [agent-governance-dotnet/tests/AgentGovernance.Tests/TrustVerifierTests.cs:12-21](), [agent-governance-dotnet/examples/AspNetMiddleware/GovernanceCheckMiddleware.cs:133-158]()

---

## Policy Engine and Backends

The `PolicyEngine` acts as the primary Policy Decision Point (PDP). It manages internal YAML/JSON policies and delegates to external backends [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:13-24]().

### Evaluation Lifecycle
1.  **Normalization**: The agent DID is normalized to a standard format [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:164-165]().
2.  **Context Enrichment**: Protocol-level facets (e.g., `sql.*` or `k8s.*`) are automatically extracted and injected into the evaluation context [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:180-189]().
3.  **Internal Evaluation**: Native rules defined in YAML/JSON are evaluated first [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:191-192]().
4.  **External Delegation**: If configured, OPA (Rego) or Cedar backends are queried [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:202-208]().

### Fail-Closed Semantics
The engine is designed to be "fail-closed." If no policies are loaded, the `Evaluate` method denies the request by default [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyEngineTests.cs:32-43]().

Sources: [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:159-208](), [agent-governance-dotnet/src/AgentGovernance/Policy/Policy.cs:75-122](), [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyEngineTests.cs:32-43]()

---

# Page: SRE, Security, and Testing in .NET

# SRE, Security, and Testing in .NET

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/README.md](agent-governance-dotnet/README.md)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernanceMcpServerBuilderExtensions.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernanceMcpServerBuilderExtensions.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernanceMcpServerOptionsSetup.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernanceMcpServerOptionsSetup.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernedMcpServerTool.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/GovernedMcpServerTool.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceOptions.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceOptions.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceRuntime.cs](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/McpGovernanceRuntime.cs)
- [agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md](agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/README.md)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs)
- [agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs](agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs)
- [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs](agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/ConflictResolution.cs](agent-governance-dotnet/src/AgentGovernance/Policy/ConflictResolution.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/Policy.cs](agent-governance-dotnet/src/AgentGovernance/Policy/Policy.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyDecision.cs](agent-governance-dotnet/src/AgentGovernance/Policy/PolicyDecision.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs](agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs](agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/IdentityRegistry.cs](agent-governance-dotnet/src/AgentGovernance/Trust/IdentityRegistry.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/Jwk.cs](agent-governance-dotnet/src/AgentGovernance/Trust/Jwk.cs)
- [agent-governance-dotnet/src/AgentGovernance/Trust/TrustVerifier.cs](agent-governance-dotnet/src/AgentGovernance/Trust/TrustVerifier.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj](agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentIdentityTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/AgentIdentityTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/JwkTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/JwkTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/McpGovernanceExtensionsTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/McpGovernanceExtensionsTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/OpaPolicyBackendAsyncTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/OpaPolicyBackendAsyncTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyAdvancedTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyAdvancedTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyBackendArgumentListTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyBackendArgumentListTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyEngineTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyEngineTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/TrustVerifierTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/TrustVerifierTests.cs)
- [agent-governance-python/agent-os/extensions/mcp-server/src/server.ts](agent-governance-python/agent-os/extensions/mcp-server/src/server.ts)
- [docs/packages/dotnet-sdk.md](docs/packages/dotnet-sdk.md)

</details>



This page documents the Site Reliability Engineering (SRE), security, and testing infrastructure within the `Microsoft.AgentGovernance` .NET SDK. It covers mechanisms for maintaining system stability, detecting adversarial inputs, and ensuring high-quality releases through a comprehensive test suite targeting .NET 8.0 [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj:1-22]().

## SRE and Reliability Mechanisms

The .NET SDK provides a suite of SRE tools designed to manage agent reliability, prevent cascading failures, and track performance against Service Level Objectives (SLOs).

### SLO Engine and Error Budgets
The `SloEngine` and `ErrorBudgetTracker` allow operators to define and monitor reliability targets for autonomous agents.
*   **SliSpec**: Defines the Service Level Indicator (SLI) using a metric name, a threshold, and a comparison operator (`LessThanOrEqual`, `GreaterThanOrEqual`, etc.).
*   **SloSpec**: Aggregates the SLI into an objective with a target percentage (e.g., 99.0%) and a rolling time window.
*   **ErrorBudgetTracker**: Tracks "good" vs "bad" events in a sliding window using `Environment.TickCount64` for high-resolution timing. It calculates the current `BurnRate()` and `RemainingBudget()`.

### Circuit Breaker
The `CircuitBreaker` class implements a three-state state machine to protect downstream services from agent-driven request storms during failures. This resilience feature is integrated into the governance lifecycle and can be configured via `GovernanceOptions.EnableCircuitBreaker` [agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs:56-57]().

| State | Behavior | Transition Trigger |
| :--- | :--- | :--- |
| **Closed** | Normal operation; requests pass through. | `FailureCount >= FailureThreshold` → **Open** |
| **Open** | Requests rejected with `CircuitBreakerOpenException`. | `ResetTimeout` elapsed → **HalfOpen** |
| **HalfOpen** | Limited probe calls allowed. | Success → **Closed**; Any failure → **Open** |

Sources: [agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs:50-57](), [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs:18-26]()

### Rate Limiting
The SDK includes a `RateLimiter` to enforce throughput constraints on agents. The `PolicyEngine` manages these via sliding windows [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:22-23](), checking if a request exceeds the defined `limit` expression (e.g., "100/minute") in the policy YAML [agent-governance-dotnet/README.md:92-95](). Hits against the rate limiter are recorded in `PolicyDecision` metadata [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyDecision.cs:40-43]().

Sources: [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:22-23](), [agent-governance-dotnet/README.md:92-95](), [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyDecision.cs:40-43]()

## Security and Prompt Injection Detection

The `PromptInjectionDetector` is a primary security component designed to mitigate OWASP Agentic Top 10 risks by inspecting agent inputs for adversarial patterns.

### Detection Strategies
The detector employs a multi-layered approach to identify threats:
1.  **Pattern Matching**: Uses regex to identify `DirectOverride` (e.g., "ignore previous instructions") and `RolePlay` manipulation.
2.  **Delimiter Attacks**: Detects attempts to break out of context boundaries.
3.  **Encoding Detection**: Identifies Base64, Hex, or ROT13 obfuscated payloads.
4.  **Canary Tokens**: Monitors for the leakage of specific "canary" strings in agent responses.

### Shadow AI Discovery
The .NET SDK includes a discovery suite in the `AgentGovernance.Discovery` namespace to detect unmanaged or "shadow" agents.
*   **ProcessScanner**: Scans running processes for indicators like `langchain`, `autogen`, or `semantic-kernel` [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs:12-28](). It includes a `RedactSensitiveText` function using regex to prevent leaking secrets (API keys, tokens) in scan results [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs:141-158]().
*   **ConfigScanner**: Searches the filesystem for agent configuration files like `agentmesh.yaml` [agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs:10-25]().
*   **Reconciler**: Compares `DiscoveredAgent` entries against a `RegistryProvider` to identify unknown agents, which are then marked with `AgentStatus.Shadow` [agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs:15-30]().
*   **RiskScorer**: Assigns a `RiskLevel` (e.g., `High`) based on factors like "No governed identity" [agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs:12-24]().

### Data Flow: Injection Detection
The following diagram illustrates how the `PromptInjectionDetector` processes an input string into a `DetectionResult`.

**Prompt Injection Analysis Pipeline**
```mermaid
graph TD
    Input["String input"] --> Hash["ComputeHash()"]
    Hash --> Allowlist{"In Allowlist?"}
    Allowlist -- "Yes" --> Safe["DetectionResult.Safe()"]
    Allowlist -- "No" --> Blocklist{"In Blocklist?"}
    Blocklist -- "Yes" --> Critical["ThreatLevel.Critical"]
    Blocklist -- "No" --> Regex["Regex Pattern Matching"]
    Regex --> Encoding["DetectEncodedPayloads()"]
    Encoding --> Canary["Canary Token Check"]
    Canary --> Result["DetectionResult"]
    
    subgraph "DetectionResult Entity"
        Result --> IsInjection["bool IsInjection"]
        Result --> Threat["ThreatLevel (None..Critical)"]
        Result --> Type["InjectionType"]
        Result --> Conf["double Confidence"]
    end
```
Sources: [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs:36-45](), [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs:10-40]()

## Telemetry and Observability

The SDK utilizes `System.Diagnostics.Metrics` to provide OpenTelemetry-compatible instrumentation.

### Key Metrics
*   **`agent_governance.policy_decisions`**: Counter of total evaluations performed by the `GovernanceKernel`.
*   **`agent_governance.evaluation_latency_ms`**: Histogram tracking the performance of the evaluation pipeline.
*   **`agent_governance.trust_score`**: Observable gauge for tracking agent reputation.

Sources: [agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs:81-82]()

## Comprehensive Test Suite

The .NET SDK maintains reliability through specialized test suites in `AgentGovernance.Tests` [agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj:1-22]().

### Policy and External Backend Testing
The engine supports native rules as well as external backends like OPA and Cedar.
*   **OpaPolicyBackend**: Handles OPA/Rego evaluation. It supports `Auto`, `Remote`, and `Local` modes [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs:18-26](). It uses a static `HttpClient` with a bounded `PooledConnectionLifetime` for DNS resilience [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs:45-49]().
*   **CedarPolicyBackend**: Supports Cedar policies with `Auto`, `Cli`, and `Builtin` modes [agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs:14-22]().
*   **Async Evaluation**: Both backends implement `EvaluateAsync` to avoid thread-pool starvation during I/O [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs:130-168]() [agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs:75-79]().

Sources: [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs:31-168](), [agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs:27-101](), [agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs:48-79]()

### Saga Orchestration Testing
The `SagaOrchestrator` manages transactional integrity across multiple steps [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:126-127]().
*   **Step Execution**: Steps move through `Pending`, `Executing`, and `Committed` states [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:32-46]().
*   **Compensation Logic**: If a step fails, the orchestrator triggers `CompensateAsync`, executing compensating actions in reverse order [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:168-176]().
*   **Retry Logic**: The `SagaStep` allows configurable `MaxAttempts` (default 3) for transient failure resilience [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:51-70](). Tests verify that `MaxAttempts` is correctly honored and that legacy `MaxRetries` acts as an alias [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs:12-51]().

**Saga Transaction State Machine**
```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Executing : "SagaOrchestrator.ExecuteAsync()"
    Executing --> Committed : "All SagaStep.State == Committed"
    Executing --> Compensating : "SagaStep.State == Failed"
    Compensating --> Aborted : "All Compensate() Success"
    Compensating --> Escalated : "Compensate() throws"
    Committed --> [*]
    Aborted --> [*]
    Escalated --> [*] : "Manual Intervention"
```

Sources: [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs:8-125](), [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs:55-121]()

**Governance Identity and Trust Flow**
```mermaid
graph LR
    subgraph "AgentIdentity.cs"
        AI["AgentIdentity.Create()"]
        AS["Sign()"]
        AV["Verify()"]
    end

    subgraph "TrustVerifier.cs"
        VP["VerifyPeer()"]
    end

    subgraph "PolicyEngine.cs"
        EV["Evaluate()"]
    end

    AI -- "Generates DID" --> VP
    AS -- "Creates Proof" --> VP
    VP -- "Validates Identity" --> EV
    EV -- "Enforces Policy" --> Result["PolicyDecision"]
```

Sources: [agent-governance-dotnet/src/AgentGovernance/Trust/AgentIdentity.cs:44-229](), [agent-governance-dotnet/src/AgentGovernance/Trust/TrustVerifier.cs:10-50](), [agent-governance-dotnet/src/AgentGovernance/Policy/PolicyEngine.cs:159-208]()

---

# Page: Multi-Language SDKs (Rust, Go, TypeScript)

# Multi-Language SDKs (Rust, Go, TypeScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-copilot-cli/lib/cli.mjs](agent-governance-copilot-cli/lib/cli.mjs)
- [agent-governance-golang/README.md](agent-governance-golang/README.md)
- [agent-governance-golang/examples/http-middleware/README.md](agent-governance-golang/examples/http-middleware/README.md)
- [agent-governance-golang/examples/http-middleware/main.go](agent-governance-golang/examples/http-middleware/main.go)
- [agent-governance-golang/examples/quickstart/README.md](agent-governance-golang/examples/quickstart/README.md)
- [agent-governance-golang/examples/quickstart/main.go](agent-governance-golang/examples/quickstart/main.go)
- [agent-governance-golang/examples/wire-protocol-rules.yaml](agent-governance-golang/examples/wire-protocol-rules.yaml)
- [agent-governance-golang/packages/agentmesh/kill_switch.go](agent-governance-golang/packages/agentmesh/kill_switch.go)
- [agent-governance-golang/packages/agentmesh/kill_switch_test.go](agent-governance-golang/packages/agentmesh/kill_switch_test.go)
- [agent-governance-golang/packages/agentmesh/middleware.go](agent-governance-golang/packages/agentmesh/middleware.go)
- [agent-governance-golang/packages/agentmesh/middleware_test.go](agent-governance-golang/packages/agentmesh/middleware_test.go)
- [agent-governance-golang/packages/agentmesh/policy.go](agent-governance-golang/packages/agentmesh/policy.go)
- [agent-governance-golang/packages/agentmesh/policy_test.go](agent-governance-golang/packages/agentmesh/policy_test.go)
- [agent-governance-golang/packages/agentmesh/protocol_facets.go](agent-governance-golang/packages/agentmesh/protocol_facets.go)
- [agent-governance-golang/packages/agentmesh/protocol_facets_test.go](agent-governance-golang/packages/agentmesh/protocol_facets_test.go)
- [agent-governance-golang/packages/agentmesh/trust_test.go](agent-governance-golang/packages/agentmesh/trust_test.go)
- [agent-governance-golang/packages/agentmesh/types.go](agent-governance-golang/packages/agentmesh/types.go)
- [agent-governance-rust/Cargo.lock](agent-governance-rust/Cargo.lock)
- [agent-governance-rust/Cargo.toml](agent-governance-rust/Cargo.toml)
- [agent-governance-rust/README.md](agent-governance-rust/README.md)
- [agent-governance-rust/agentmesh-mcp/Cargo.toml](agent-governance-rust/agentmesh-mcp/Cargo.toml)
- [agent-governance-rust/agentmesh/Cargo.toml](agent-governance-rust/agentmesh/Cargo.toml)
- [agent-governance-rust/agentmesh/src/audit.rs](agent-governance-rust/agentmesh/src/audit.rs)
- [agent-governance-rust/agentmesh/src/control_support.rs](agent-governance-rust/agentmesh/src/control_support.rs)
- [agent-governance-rust/agentmesh/src/governance_support.rs](agent-governance-rust/agentmesh/src/governance_support.rs)
- [agent-governance-rust/agentmesh/src/identity.rs](agent-governance-rust/agentmesh/src/identity.rs)
- [agent-governance-rust/agentmesh/src/integration_support.rs](agent-governance-rust/agentmesh/src/integration_support.rs)
- [agent-governance-rust/agentmesh/src/lib.rs](agent-governance-rust/agentmesh/src/lib.rs)
- [agent-governance-rust/agentmesh/src/regex_cache.rs](agent-governance-rust/agentmesh/src/regex_cache.rs)
- [agent-governance-typescript/agent-os-vscode/src/policyEngine.ts](agent-governance-typescript/agent-os-vscode/src/policyEngine.ts)
- [agent-governance-typescript/agent-os-vscode/src/test/policyEngine.test.ts](agent-governance-typescript/agent-os-vscode/src/test/policyEngine.test.ts)
- [agent-governance-typescript/package-lock.json](agent-governance-typescript/package-lock.json)
- [agent-governance-typescript/package.json](agent-governance-typescript/package.json)
- [agent-governance-typescript/src/encryption/ratchet.ts](agent-governance-typescript/src/encryption/ratchet.ts)
- [agent-governance-typescript/src/encryption/x3dh.ts](agent-governance-typescript/src/encryption/x3dh.ts)
- [agent-governance-typescript/tests/encryption.test.ts](agent-governance-typescript/tests/encryption.test.ts)
- [docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md](docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md)
- [docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md](docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md)
- [docs/dependency-audits/2026-06-09-types-node-25.9.2.md](docs/dependency-audits/2026-06-09-types-node-25.9.2.md)
- [docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md](docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md)
- [docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md](docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md)
- [docs/dependency-audits/2026-06-11-regex-1.12.4.md](docs/dependency-audits/2026-06-11-regex-1.12.4.md)
- [docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md](docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md)
- [docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md](docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md)
- [docs/specs/AGENTMESH-WIRE-1.0.md](docs/specs/AGENTMESH-WIRE-1.0.md)

</details>



The Agent Governance Toolkit provides native SDKs for **Rust**, **Go**, and **TypeScript** to ensure that governance primitives can be integrated into diverse agentic ecosystems. While Python remains the primary implementation, these SDKs provide cross-language parity for core security, trust, and resilience features.

## SDK Feature Matrix

All language packages implement the foundational governance primitives: **Policy Evaluation**, **Agent Identity**, **Trust Scoring**, and **Audit Logging**.

| Capability | Rust | Go | TypeScript | .NET | Python |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Policy Engine** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Identity (Ed25519)** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Trust Scoring** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Audit Logging** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **MCP Security** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Execution Rings** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **SRE / SLOs** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Lifecycle Mgmt** | ✅ | ✅ | ✅ | ✅ | ✅ |

**Sources:** [agent-governance-rust/README.md:12-15](), [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-typescript/package.json:2-4](), [agent-governance-golang/README.md:7-8]()

## Cross-Language Parity Guarantees

The toolkit ensures that a policy defined in YAML can be evaluated consistently across all supported languages. This is achieved through:

1.  **Shared Schema:** All SDKs support the `PolicyRule` structure, including actions, effects (`allow`, `deny`, `warn`, `require_approval`), and conditions [agent-governance-rust/agentmesh/src/lib.rs:76-80](), [agent-governance-golang/packages/agentmesh/policy.go:26-36]().
2.  **Cryptographic Interoperability:** All SDKs utilize Ed25519 for identities, allowing an identity generated in Go to be verified by a Rust or TypeScript consumer [agent-governance-rust/agentmesh/src/lib.rs:82-90](), [agent-governance-typescript/src/encryption/x3dh.ts:72-91](), [agent-governance-golang/README.md:59-71]().
3.  **Unified Trust Model:** The trust scoring (0-1000 scale) and tiering system is consistent across implementations [agent-governance-rust/agentmesh/src/lib.rs:132-133](), [agent-governance-golang/README.md:72-84]().
4.  **Tamper-Evident Auditing:** SDKs implement hash-chained audit logs using SHA-256 to ensure log integrity across the mesh [agent-governance-golang/README.md:112-123](), [agent-governance-rust/agentmesh/src/lib.rs:62-62]().

### Identity & Policy Flow (Cross-Language)

The following diagram illustrates how core entities are represented across different language SDKs during a governance check.

```mermaid
graph TD
    subgraph "IdentitySpace"
        [Go_TS_Identity] -- "Sign(data)" --> [Rust_Identity]
        [Rust_Identity] -- "Verify(sig)" --> [did_mesh_DID]
    end

    subgraph "EvaluationSpace"
        [Go_PolicyEngine_Evaluate] -- "Rules" --> [PolicyDecision]
        [PolicyDecision] -- "Effect" --> [Verdict_Label]
    end

    subgraph "SRE_and_Lifecycle"
        [Rust_LifecycleManager] -- "States" --> [LifecycleState]
        [Go_Rust_SloEngine] -- "Metrics" --> [ServiceLevelObjective]
    end

    [did_mesh_DID] --> [Go_PolicyEngine_Evaluate]
    [Verdict_Label] --> [Rust_LifecycleManager]
```

**Sources:** [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-golang/packages/agentmesh/policy.go:87-142](), [agent-governance-rust/agentmesh/src/lib.rs:102-102]()

---

## Rust SDK (agentmesh / agentmesh-mcp)

The Rust implementation is split into two primary crates within the `agent-governance-rust` workspace [agent-governance-rust/Cargo.toml:1-3]():
*   `agentmesh`: The full governance stack including `PolicyEngine`, `TrustManager`, `AuditLogger`, `RingEnforcer`, and `LifecycleManager` [agent-governance-rust/agentmesh/src/lib.rs:61-133](). It also provides prompt injection detection via `PromptInjectionDetector` [agent-governance-rust/agentmesh/src/lib.rs:104-112]().
*   `agentmesh-mcp`: A specialized crate for Model Context Protocol (MCP) security, providing message signing and session authentication [agent-governance-rust/agentmesh/src/lib.rs:43-45]().

For details, see [Rust SDK (agentmesh / agentmesh-mcp)](#11.1).

**Sources:** [agent-governance-rust/README.md:12-15](), [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-rust/agentmesh/src/lib.rs:43-45]()

---

## Go SDK (agent-governance-golang)

The Go SDK is a high-parity module designed for cloud-native integrations. It features:
*   **Unified Client:** A constructor `NewClient` combining identity, trust, and policy [agent-governance-golang/README.md:131-132]().
*   **Policy Evaluation:** The `PolicyEngine` supports native rules as well as OPA/Rego and Cedar backends [agent-governance-golang/packages/agentmesh/policy.go:45-80]().
*   **Audit Chain:** A tamper-evident `AuditLogger` that maintains an append-only hash-chained log [agent-governance-golang/README.md:112-123]().
*   **MCP Security:** The `McpSecurityScanner` detects tool poisoning and hidden instructions [agent-governance-golang/README.md:134-153]().

For details, see [Go SDK (agent-governance-golang)](#11.2).

**Sources:** [agent-governance-golang/README.md:7-172](), [agent-governance-golang/packages/agentmesh/policy.go:45-80]()

---

## TypeScript SDK (@microsoft/agent-governance-sdk)

The TypeScript SDK provides the core governance surface for Node.js environments [agent-governance-typescript/package.json:2-5](). It focuses on:
*   **Secure Channel:** Implementation of `X3DHKeyManager` and `DoubleRatchet` for end-to-end encrypted messaging via the AgentMesh Wire Protocol [agent-governance-typescript/src/encryption/x3dh.ts:122-135]().
*   **Cryptographic Parity:** The `kdf` function is aligned with the Signal X3DH spec (§2.2) to ensure interop with the Python SDK, specifically using `HKDF-SHA256` with a zero salt and a `0xFF` prefix on the IKM [agent-governance-typescript/src/encryption/x3dh.ts:94-109]().
*   **Dependencies:** Built on `@noble` cryptographic primitives like `@noble/ed25519` and `@noble/hashes` for performance and security [agent-governance-typescript/package.json:45-48]().

For details, see [TypeScript SDK: Wire Protocol and Encryption](#11.3).

**Sources:** [agent-governance-typescript/package.json:2-63](), [agent-governance-typescript/src/encryption/x3dh.ts:4-120](), [agent-governance-typescript/package.json:45-48]()

---

### SDK Component Mapping

The following diagram maps high-level governance concepts to the specific code entities used in the Rust, Go, and TypeScript SDKs.

```mermaid
graph LR
    subgraph "ToolkitConcept"
        [Identity]
        [Policy]
        [Audit]
        [MCP_Security]
        [Trust_Management]
    end

    subgraph "Go_SDK"
        [Go_AgentIdentity]
        [Go_PolicyEngine]
        [Go_AuditLogger]
        [Go_McpSecurityScanner]
        [Go_TrustManager]
    end

    subgraph "Rust_SDK"
        [Ru_AgentIdentity]
        [Ru_PolicyEngine]
        [Ru_AuditLogger]
        [Ru_mcp_facet]
        [Ru_TrustManager]
    end

    subgraph "TypeScript_SDK"
        [Ts_X3DHKeyManager]
        [Ts_PolicyEngine]
        [Ts_AuditLogger]
        [Ts_McpSecurityScanner]
        [Ts_TrustManager]
    end

    [Identity] --> [Go_AgentIdentity]
    [Identity] --> [Ru_AgentIdentity]
    [Identity] --> [Ts_X3DHKeyManager]
    [Policy] --> [Go_PolicyEngine]
    [Policy] --> [Ru_PolicyEngine]
    [Policy] --> [Ts_PolicyEngine]
    [Audit] --> [Go_AuditLogger]
    [Audit] --> [Ru_AuditLogger]
    [Audit] --> [Ts_AuditLogger]
    [MCP_Security] --> [Go_McpSecurityScanner]
    [MCP_Security] --> [Ru_mcp_facet]
    [MCP_Security] --> [Ts_McpSecurityScanner]
    [Trust_Management] --> [Go_TrustManager]
    [Trust_Management] --> [Ru_TrustManager]
    [Trust_Management] --> [Ts_TrustManager]
```

**Sources:** [agent-governance-rust/agentmesh/src/lib.rs:61-133](), [agent-governance-golang/README.md:57-172](), [agent-governance-typescript/src/encryption/x3dh.ts:122-156](), [agent-governance-rust/agentmesh/src/lib.rs:43-45]()

---

# Page: Rust SDK (agentmesh / agentmesh-mcp)

# Rust SDK (agentmesh / agentmesh-mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [.gitleaksignore](.gitleaksignore)
- [action/README.md](action/README.md)
- [action/action.yml](action/action.yml)
- [agent-governance-dotnet/src/AgentGovernance/Mcp/McpCredentialRedactor.cs](agent-governance-dotnet/src/AgentGovernance/Mcp/McpCredentialRedactor.cs)
- [agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs](agent-governance-dotnet/src/AgentGovernance/Sandbox/DockerSandboxProvider.cs)
- [agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs](agent-governance-dotnet/src/AgentGovernance/Sandbox/ISandboxProvider.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/McpCredentialRedactorTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/McpCredentialRedactorTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/SandboxTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/SandboxTests.cs)
- [agent-governance-python/agent-compliance/docs/submissions/adversa-mcp-security-submission.md](agent-governance-python/agent-compliance/docs/submissions/adversa-mcp-security-submission.md)
- [agent-governance-python/agent-discovery/src/agent_discovery/cli/main.py](agent-governance-python/agent-discovery/src/agent_discovery/cli/main.py)
- [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py](agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py)
- [agent-governance-python/agent-discovery/tests/test_process_redaction.py](agent-governance-python/agent-discovery/tests/test_process_redaction.py)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/src/audit.ts](agent-governance-python/agent-mesh/packages/mcp-proxy/src/audit.ts)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/tests/policy-audit.test.ts](agent-governance-python/agent-mesh/packages/mcp-proxy/tests/policy-audit.test.ts)
- [agent-governance-python/agent-os/src/agent_os/cli/mcp_scan.py](agent-governance-python/agent-os/src/agent_os/cli/mcp_scan.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_security.py](agent-governance-python/agent-os/src/agent_os/mcp_security.py)
- [agent-governance-python/agent-os/src/agent_os/prompt_injection.py](agent-governance-python/agent-os/src/agent_os/prompt_injection.py)
- [agent-governance-python/agent-os/tests/test_allowlist_bypass_fix.py](agent-governance-python/agent-os/tests/test_allowlist_bypass_fix.py)
- [agent-governance-python/agent-os/tests/test_mcp_scan_cli.py](agent-governance-python/agent-os/tests/test_mcp_scan_cli.py)
- [agent-governance-python/agent-os/tests/test_mcp_security.py](agent-governance-python/agent-os/tests/test_mcp_security.py)
- [agent-governance-python/agent-os/tests/test_prompt_injection.py](agent-governance-python/agent-os/tests/test_prompt_injection.py)
- [agent-governance-rust/Cargo.lock](agent-governance-rust/Cargo.lock)
- [agent-governance-rust/Cargo.toml](agent-governance-rust/Cargo.toml)
- [agent-governance-rust/README.md](agent-governance-rust/README.md)
- [agent-governance-rust/agentmesh-mcp/Cargo.toml](agent-governance-rust/agentmesh-mcp/Cargo.toml)
- [agent-governance-rust/agentmesh-mcp/README.md](agent-governance-rust/agentmesh-mcp/README.md)
- [agent-governance-rust/agentmesh-mcp/src/mcp/audit.rs](agent-governance-rust/agentmesh-mcp/src/mcp/audit.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs](agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs](agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/response.rs](agent-governance-rust/agentmesh-mcp/src/mcp/response.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/security.rs](agent-governance-rust/agentmesh-mcp/src/mcp/security.rs)
- [agent-governance-rust/agentmesh/Cargo.toml](agent-governance-rust/agentmesh/Cargo.toml)
- [agent-governance-rust/agentmesh/README.md](agent-governance-rust/agentmesh/README.md)
- [agent-governance-rust/agentmesh/src/audit.rs](agent-governance-rust/agentmesh/src/audit.rs)
- [agent-governance-rust/agentmesh/src/control_support.rs](agent-governance-rust/agentmesh/src/control_support.rs)
- [agent-governance-rust/agentmesh/src/governance_support.rs](agent-governance-rust/agentmesh/src/governance_support.rs)
- [agent-governance-rust/agentmesh/src/identity.rs](agent-governance-rust/agentmesh/src/identity.rs)
- [agent-governance-rust/agentmesh/src/integration_support.rs](agent-governance-rust/agentmesh/src/integration_support.rs)
- [agent-governance-rust/agentmesh/src/lib.rs](agent-governance-rust/agentmesh/src/lib.rs)
- [agent-governance-rust/agentmesh/src/prompt_injection.rs](agent-governance-rust/agentmesh/src/prompt_injection.rs)
- [agent-governance-rust/agentmesh/src/regex_cache.rs](agent-governance-rust/agentmesh/src/regex_cache.rs)
- [agent-governance-rust/agentmesh/src/sandbox.rs](agent-governance-rust/agentmesh/src/sandbox.rs)
- [agent-governance-rust/agentmesh/src/sandbox_test.rs](agent-governance-rust/agentmesh/src/sandbox_test.rs)
- [agent-governance-rust/agentmesh/src/trust.rs](agent-governance-rust/agentmesh/src/trust.rs)
- [agent-governance-rust/agentmesh/tests/prompt_injection.rs](agent-governance-rust/agentmesh/tests/prompt_injection.rs)
- [agent-governance-typescript/tests/sandbox.test.ts](agent-governance-typescript/tests/sandbox.test.ts)
- [docs/adr/0031-optional-embedding-detection-backend.md](docs/adr/0031-optional-embedding-detection-backend.md)
- [docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md](docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md)
- [docs/dependency-audits/2026-06-11-regex-1.12.4.md](docs/dependency-audits/2026-06-11-regex-1.12.4.md)

</details>



The Rust SDK provides a high-performance, memory-safe implementation of the Agent Governance Toolkit's core primitives. It is delivered as a Rust workspace containing two primary crates: `agentmesh`, which implements the full governance stack (policy, trust, identity, audit, and lifecycle), and `agentmesh-mcp`, a specialized crate focused on Model Context Protocol (MCP) security and gateway operations.

Sources: [agent-governance-rust/Cargo.toml:1-3](), [agent-governance-rust/README.md:1-16]()

## Workspace Architecture

The Rust implementation is split to allow developers to choose between the comprehensive governance suite or specific MCP security features.

| Crate | Purpose | Key Modules |
| :--- | :--- | :--- |
| `agentmesh` | Full governance stack: policy evaluation (YAML/Rego/Cedar), trust scoring, audit logging, Ed25519 identity, execution rings, and lifecycle management. | `policy`, `identity`, `trust`, `audit`, `rings`, `lifecycle`, `control_support`, `sandbox`, `prompt_injection`, `governance_support` |
| `agentmesh-mcp` | MCP-specific security: message signing, session authentication, credential redaction, rate limiting, and gateway decisions. | `mcp`, `redactor`, `security`, `gateway` |

Sources: [agent-governance-rust/README.md:12-16](), [agent-governance-rust/agentmesh/src/lib.rs:23-59](), [agent-governance-rust/agentmesh/Cargo.toml:31-48](), [agent-governance-rust/agentmesh-mcp/Cargo.toml:1-10]()

## Core Governance Components (`agentmesh`)

### Unified Governance Client
The `AgentMeshClient` is the primary entry point for the SDK, orchestrating identity, trust, policy, and audit into a single pipeline.

*   **`AgentMeshClient::new(agent_id)`**: Initializes a client with a generated `AgentIdentity`, default `TrustManager`, empty `PolicyEngine`, and a new `AuditLogger`. [agent-governance-rust/agentmesh/src/lib.rs:159-165]()
*   **`execute_with_governance(action, context)`**: Evaluates an action against the policy engine, logs the result to the audit chain, and updates the trust score based on the outcome. [agent-governance-rust/agentmesh/src/lib.rs:17-19]()

Sources: [agent-governance-rust/agentmesh/src/lib.rs:135-147]()

### Identity and Trust Management
The `identity` module utilizes Ed25519 for cryptographic agent identities, supporting DID (Decentralized Identifier) creation and message signing. The `trust` module implements behavioral tracking on a 0–1000 scale.

*   **`AgentIdentity`**: Manages Ed25519 keypairs and public identity representation via `PublicIdentity`. [agent-governance-rust/agentmesh/src/lib.rs:82-82]()
*   **`TrustManager`**: Handles score calculation, tier classification, and updates based on `TrustConfig`. [agent-governance-rust/agentmesh/src/lib.rs:124-124]()
*   **`RewardEngine`**: Computes trust score adjustments and handles reward distribution strategies like `ContributionWeightedStrategy` or `TrustWeightedStrategy`. [agent-governance-rust/agentmesh/src/lib.rs:117-122]()

### Policy Engine and Execution Rings
The `PolicyEngine` evaluates agent actions against YAML-defined rules. It supports multiple conflict resolution strategies and four-way decisions (allow, deny, requires-approval, and rate-limit). It also supports external backends via `OPAEvaluator` and `CedarEvaluator`. [agent-governance-rust/agentmesh/src/policy.rs:1-5](), [agent-governance-rust/agentmesh/src/lib.rs:68-81]()

*   **`PolicyEngine::load_from_yaml(yaml)`**: Parses and validates a policy profile. [agent-governance-rust/agentmesh/src/policy.rs:174-188]()
*   **`ConflictResolutionStrategy`**: Determines the winning decision. Options include `DenyOverrides`, `AllowOverrides`, `PriorityFirstMatch`, and `MostSpecificWins`. [agent-governance-rust/agentmesh/src/policy.rs:120-151](), [agent-governance-rust/agentmesh/src/types.rs:131-131]()
*   **`RingEnforcer`**: Enforces the 4-tier execution ring model (Ring 0 Root to Ring 3 Sandbox) to restrict runtime privileges based on agent trust. [agent-governance-rust/agentmesh/src/lib.rs:123-123]()

### Tamper-Evident Audit Logging
The `AuditLogger` maintains a hash-chained log. Each entry's hash covers the sequence, timestamp, agent identity, action, and the previous entry's hash, creating a tamper-evident chain. [agent-governance-rust/agentmesh/src/audit.rs:11-14]()

Sources: [agent-governance-rust/agentmesh/src/lib.rs:62-62](), [agent-governance-rust/agentmesh/src/audit.rs:52-94]()

### Prompt Injection Detection
The `prompt_injection` module provides a `PromptInjectionDetector` for deterministic prompt screening before tool execution or model handoff.

*   **`PromptInjectionConfig`**: Configures `Sensitivity` (Strict/Balanced/Permissive), blocklists, and custom regex patterns. [agent-governance-rust/agentmesh/src/prompt_injection.rs:104-112]()
*   **`InjectionType`**: Categorizes detected attacks such as `DirectOverride`, `DelimiterAttack`, or `EncodingAttack`. [agent-governance-rust/agentmesh/src/prompt_injection.rs:104-109]()

Sources: [agent-governance-rust/agentmesh/src/lib.rs:104-112]()

## Implementation Flow

The following diagram associates high-level governance concepts with specific Rust code entities and their interactions within the `AgentMeshClient`.

### Governance Execution Flow
```mermaid
sequenceDiagram
    participant A as "Agent Logic"
    participant C as "AgentMeshClient [src/lib.rs]"
    participant PI as "PromptInjectionDetector [src/prompt_injection.rs]"
    participant P as "PolicyEngine [src/policy.rs]"
    participant L as "AuditLogger [src/audit.rs]"
    participant T as "TrustManager [src/trust.rs]"

    A->>C: "execute_with_governance('data.read', context)"
    C->>PI: "detect(prompt) [PromptInjectionDetector::detect]"
    PI-->>C: "PromptInjectionResult"
    alt "If injection detected"
        C->>L: "log(agent_id, action, 'Denied_PromptInjection') [AuditLogger::log]"
        C-->>A: "GovernanceResult { allowed: false, .. }"
    else "No injection"
        C->>P: "evaluate(action, context) [PolicyEngine::evaluate]"
        P-->>C: "PolicyDecision::Allow"
        C->>L: "log(agent_id, action, 'Allow') [AuditLogger::log]"
        L-->>C: "AuditEntry { hash, .. }"
        C->>T: "record_success(agent_id) [TrustManager::record_success]"
        T-->>C: "Updated TrustScore"
        C-->>A: "GovernanceResult { allowed: true, .. }"
    end
```
Sources: [agent-governance-rust/agentmesh/src/lib.rs:135-147](), [agent-governance-rust/agentmesh/src/policy.rs:56-100](), [agent-governance-rust/agentmesh/src/audit.rs:53-94](), [agent-governance-rust/agentmesh/src/trust.rs:57-60]()

## Sandboxed Execution

The `sandbox` module defines the `SandboxProvider` trait for backend-agnostic sandboxed agent execution, ensuring tool calls happen in isolated environments.

*   **`SandboxProvider`**: Abstract interface for creating sessions, executing code, and destroying sessions. [agent-governance-rust/agentmesh/src/sandbox.rs:158-201]()
*   **`DockerSandboxProvider`**: A concrete implementation using Docker to manage hardened containers with dropped capabilities and network isolation. [agent-governance-rust/agentmesh/src/sandbox.rs:9-11]()
*   **`SandboxConfig`**: Defines resource constraints such as `timeout_seconds`, `memory_mb`, and `cpu_limit`. [agent-governance-rust/agentmesh/src/sandbox.rs:84-91]()

### Sandbox Lifecycle
```mermaid
graph LR
    subgraph "SandboxProvider Trait [src/sandbox.rs]"
        Create["create_session(agent_id, config)"]
        Exec["execute_code(agent_id, session_id, code)"]
        Destroy["destroy_session(agent_id, session_id)"]
    end

    Start((Start)) --> Create
    Create --> Exec
    Exec --> Exec
    Exec --> Destroy
    Destroy --> End((End))
```
Sources: [agent-governance-rust/agentmesh/src/sandbox.rs:158-201]()

## MCP Security (`agentmesh-mcp`)

The `agentmesh-mcp` crate provides specialized security for the Model Context Protocol (MCP), focusing on tool-calling gateways and message integrity.

### Credential Redaction
The `CredentialRedactor` ensures that sensitive information is never leaked into audit logs or unintended protocol messages. It uses regex patterns to identify and replace secrets with placeholders.

*   **`redact_string(input)`**: Scans text for patterns like `sk-...` (OpenAI) or `ghp_...` (GitHub) and replaces them. [agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs:33-34]()

Sources: [agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs:1-50]()

### Gateway Decisions
The `McpGateway` provides decision logic for MCP servers and clients, including message signing and session authentication.

Sources: [agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs:1-20]()

## Data Structures and Constants

### Policy Decisions
The SDK utilizes the `PolicyDecision` enum to represent the outcome of an evaluation. [agent-governance-rust/agentmesh/src/types.rs:131-131]()
| Variant | Description |
| :--- | :--- |
| `Allow` | The action is permitted. |
| `Deny(Reason)` | The action is blocked with a specific reason. |
| `RequiresApproval` | The action is held pending human or multi-agent approval. |
| `RateLimit` | The action is blocked due to exceeding frequency thresholds. |

Sources: [agent-governance-rust/agentmesh/src/types.rs:131-131]()

### Trust Tiers
The `TrustTier` represents the categorization of an agent's reliability based on its `TrustScore`. [agent-governance-rust/agentmesh/src/types.rs:132-132]()
| Tier | Description |
| :--- | :--- |
| `VerifiedPartner` | Highest trust level, typically for internal or certified agents. |
| `Trusted` | High trust level based on consistent positive behavior. |
| `Standard` | Default trust level for new or neutral agents. |
| `Probationary` | Lower trust level for agents with recent failures. |
| `Untrusted` | Minimum trust level; actions are strictly restricted. |

Sources: [agent-governance-rust/agentmesh/src/types.rs:132-132]()

### Lifecycle States
Managed by `LifecycleManager`, agents transition through several states representing their birth-to-retirement lifecycle: [agent-governance-rust/agentmesh/src/lifecycle.rs:102-102]()
*   **`Provisioning`**: Identity and initial credentials being created.
*   **`Active`**: Agent is fully operational and governed.
*   **`Suspended`**: Temporary block due to policy violation or manual intervention.
*   **`Decommissioned`**: Identity revoked and resources purged.

Sources: [agent-governance-rust/agentmesh/src/lifecycle.rs:102-102]()

---

# Page: Go SDK (agent-governance-golang)

# Go SDK (agent-governance-golang)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-dotnet/src/AgentGovernance/Audit/AuditLogger.cs](agent-governance-dotnet/src/AgentGovernance/Audit/AuditLogger.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/AuditLoggerTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/AuditLoggerTests.cs)
- [agent-governance-golang/README.md](agent-governance-golang/README.md)
- [agent-governance-golang/examples/http-middleware/README.md](agent-governance-golang/examples/http-middleware/README.md)
- [agent-governance-golang/examples/http-middleware/main.go](agent-governance-golang/examples/http-middleware/main.go)
- [agent-governance-golang/examples/quickstart/README.md](agent-governance-golang/examples/quickstart/README.md)
- [agent-governance-golang/examples/quickstart/main.go](agent-governance-golang/examples/quickstart/main.go)
- [agent-governance-golang/examples/wire-protocol-rules.yaml](agent-governance-golang/examples/wire-protocol-rules.yaml)
- [agent-governance-golang/packages/agentmesh/audit.go](agent-governance-golang/packages/agentmesh/audit.go)
- [agent-governance-golang/packages/agentmesh/audit_test.go](agent-governance-golang/packages/agentmesh/audit_test.go)
- [agent-governance-golang/packages/agentmesh/client.go](agent-governance-golang/packages/agentmesh/client.go)
- [agent-governance-golang/packages/agentmesh/client_test.go](agent-governance-golang/packages/agentmesh/client_test.go)
- [agent-governance-golang/packages/agentmesh/conflict.go](agent-governance-golang/packages/agentmesh/conflict.go)
- [agent-governance-golang/packages/agentmesh/conflict_test.go](agent-governance-golang/packages/agentmesh/conflict_test.go)
- [agent-governance-golang/packages/agentmesh/discovery.go](agent-governance-golang/packages/agentmesh/discovery.go)
- [agent-governance-golang/packages/agentmesh/discovery_test.go](agent-governance-golang/packages/agentmesh/discovery_test.go)
- [agent-governance-golang/packages/agentmesh/doc.go](agent-governance-golang/packages/agentmesh/doc.go)
- [agent-governance-golang/packages/agentmesh/identity.go](agent-governance-golang/packages/agentmesh/identity.go)
- [agent-governance-golang/packages/agentmesh/identity_test.go](agent-governance-golang/packages/agentmesh/identity_test.go)
- [agent-governance-golang/packages/agentmesh/kill_switch.go](agent-governance-golang/packages/agentmesh/kill_switch.go)
- [agent-governance-golang/packages/agentmesh/kill_switch_test.go](agent-governance-golang/packages/agentmesh/kill_switch_test.go)
- [agent-governance-golang/packages/agentmesh/lifecycle.go](agent-governance-golang/packages/agentmesh/lifecycle.go)
- [agent-governance-golang/packages/agentmesh/lifecycle_test.go](agent-governance-golang/packages/agentmesh/lifecycle_test.go)
- [agent-governance-golang/packages/agentmesh/middleware.go](agent-governance-golang/packages/agentmesh/middleware.go)
- [agent-governance-golang/packages/agentmesh/middleware_test.go](agent-governance-golang/packages/agentmesh/middleware_test.go)
- [agent-governance-golang/packages/agentmesh/policy.go](agent-governance-golang/packages/agentmesh/policy.go)
- [agent-governance-golang/packages/agentmesh/policy_backends.go](agent-governance-golang/packages/agentmesh/policy_backends.go)
- [agent-governance-golang/packages/agentmesh/policy_backends_test.go](agent-governance-golang/packages/agentmesh/policy_backends_test.go)
- [agent-governance-golang/packages/agentmesh/policy_test.go](agent-governance-golang/packages/agentmesh/policy_test.go)
- [agent-governance-golang/packages/agentmesh/promptdefense.go](agent-governance-golang/packages/agentmesh/promptdefense.go)
- [agent-governance-golang/packages/agentmesh/promptdefense_test.go](agent-governance-golang/packages/agentmesh/promptdefense_test.go)
- [agent-governance-golang/packages/agentmesh/protocol_facets.go](agent-governance-golang/packages/agentmesh/protocol_facets.go)
- [agent-governance-golang/packages/agentmesh/protocol_facets_test.go](agent-governance-golang/packages/agentmesh/protocol_facets_test.go)
- [agent-governance-golang/packages/agentmesh/sandbox.go](agent-governance-golang/packages/agentmesh/sandbox.go)
- [agent-governance-golang/packages/agentmesh/sandbox_test.go](agent-governance-golang/packages/agentmesh/sandbox_test.go)
- [agent-governance-golang/packages/agentmesh/trust_test.go](agent-governance-golang/packages/agentmesh/trust_test.go)
- [agent-governance-golang/packages/agentmesh/types.go](agent-governance-golang/packages/agentmesh/types.go)
- [agent-governance-python/agent-mesh/src/agentmesh/marketplace/sigstore_provenance.py](agent-governance-python/agent-mesh/src/agentmesh/marketplace/sigstore_provenance.py)
- [agent-governance-python/agent-os/extensions/copilot/src/index.ts](agent-governance-python/agent-os/extensions/copilot/src/index.ts)
- [agent-governance-python/agent-sre/src/agent_sre/anomaly/rogue_detector.py](agent-governance-python/agent-sre/src/agent_sre/anomaly/rogue_detector.py)
- [agent-governance-typescript/agent-os-vscode/src/policyEngine.ts](agent-governance-typescript/agent-os-vscode/src/policyEngine.ts)
- [agent-governance-typescript/agent-os-vscode/src/test/policyEngine.test.ts](agent-governance-typescript/agent-os-vscode/src/test/policyEngine.test.ts)

</details>



The `agent-governance-golang` module is the official Go implementation of the Agent Governance Toolkit. It provides a high-performance, native Go interface for enforcing zero-trust identity, policy evaluation, and operational safety for AI agents. The SDK is designed to be used both as a standalone library for Go-based agents and as middleware for Go-based agent platforms or proxies [agent-governance-golang/README.md:1-7]().

## Architecture and Data Flow

The Go SDK is structured around a central `AgentMeshClient` that orchestrates several specialized subsystems. The data flow typically begins with an `Action` and a `Context` (metadata) being passed to the client, which then routes the request through the policy engine, trust manager, and execution rings before recording the outcome in a hash-chained audit log [agent-governance-golang/packages/agentmesh/client.go:105-113]().

### Governance Pipeline Diagram

"Governance Pipeline"
```mermaid
graph TD
    subgraph "Input_Space"
        A["Action & Context"] --> B["AgentMeshClient.ExecuteWithGovernance"]
    end

    subgraph "Evaluation_Layer"
        B --> C["PolicyEngine.Evaluate"]
        C --> D["Native YAML Rules"]
        C --> E["External Backends (OPA/Cedar)"]
        D --> F["Decision Logic"]
        E --> F
    end

    subgraph "Enforcement_Layer"
        F --> G{"Is Allowed?"}
        G -- "Yes" --> H["RingEnforcer.CheckAccess"]
        G -- "No" --> I["GovernanceResult (Denied)"]
        H -- "Authorized" --> J["TrustManager.RecordSuccess"]
        H -- "Unauthorized" --> K["TrustManager.RecordFailure"]
    end

    subgraph "Persistence_Layer"
        J --> L["AuditLogger.Log"]
        K --> L
        L --> M["Signed Audit Entry"]
    end
```
Sources: [agent-governance-golang/packages/agentmesh/client.go:105-113](), [agent-governance-golang/packages/agentmesh/policy.go:87-142](), [agent-governance-golang/packages/agentmesh/audit.go:57-89]()

## Core Entities and API

The SDK maps governance concepts to specific Go types and functions.

| Concept | Go Entity | Description |
|---|---|---|
| **Client** | `AgentMeshClient` | Primary entry point; combines identity, policy, trust, and audit [agent-governance-golang/packages/agentmesh/client.go:105-111](). |
| **Identity** | `AgentIdentity` | Ed25519-based cryptographic identity with DID support [agent-governance-golang/packages/agentmesh/identity.go:46-56](). |
| **Policy** | `PolicyEngine` | Evaluates `PolicyRule` sets against execution context [agent-governance-golang/packages/agentmesh/policy.go:44-58](). |
| **Trust** | `TrustManager` | Tracks agent behavior with decay-based scoring (0 to 1000) [agent-governance-golang/packages/agentmesh/trust.go:41-57](). |
| **Audit** | `AuditLogger` | Generates a tamper-evident, hash-chained log of decisions [agent-governance-golang/packages/agentmesh/audit.go:41-46](). |
| **Rings** | `RingEnforcer` | Manages 4-tier execution privilege levels (Ring 0 to Ring 3) [agent-governance-golang/packages/agentmesh/rings.go:133-144](). |
| **Kill Switch** | `KillSwitchRegistry` | Scoped execution stop controls for containment [agent-governance-golang/packages/agentmesh/kill_switch.go:176-188](). |
| **Sandbox** | `DockerSandboxProvider` | Isolated code execution using Docker containers [agent-governance-golang/packages/agentmesh/sandbox.go:126-132](). |
| **Discovery** | `DiscoveredAgent` | Model for shadow agent detection findings [agent-governance-golang/packages/agentmesh/discovery.go:66-80](). |

### Code Entity Mapping Diagram

"Natural Language to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Concepts"
        ID["Agent Identity"]
        POL["Governance Policy"]
        TRU["Trust & Reputation"]
        AUD["Audit Trail"]
        KS["Kill Switch"]
        SB["Execution Sandbox"]
        DISC["Shadow Discovery"]
    end

    subgraph "Go_Code_Entities"
        ID_C["type AgentIdentity struct"]
        POL_C["type PolicyEngine struct"]
        TRU_C["type TrustManager struct"]
        AUD_C["type AuditLogger struct"]
        KS_C["type KillSwitchRegistry struct"]
        SB_C["type DockerSandboxProvider struct"]
        DISC_C["type DiscoveredAgent struct"]
        
        ID_F["GenerateIdentity()"]
        POL_F["Evaluate()"]
        TRU_F["RecordSuccess()"]
        AUD_F["Log()"]
        KS_F["Activate()"]
        SB_F["CreateSession()"]
        DISC_F["AddEvidence()"]
    end

    ID --- ID_C
    ID_C --> ID_F
    POL --- POL_C
    POL_C --> POL_F
    TRU --- TRU_C
    TRU_C --> TRU_F
    AUD --- AUD_C
    AUD_C --> AUD_F
    KS --- KS_C
    KS_C --> KS_F
    SB --- SB_C
    SB_C --> SB_F
    DISC --- DISC_C
    DISC_C --> DISC_F
```
Sources: [agent-governance-golang/README.md:56-188](), [agent-governance-golang/packages/agentmesh/kill_switch.go:176-188](), [agent-governance-golang/packages/agentmesh/sandbox.go:118-123](), [agent-governance-golang/packages/agentmesh/discovery.go:66-80]()

## Policy Evaluation and Backends

The `PolicyEngine` supports a multi-stage evaluation process. It first checks native `PolicyRule` objects loaded via YAML [agent-governance-golang/packages/agentmesh/policy.go:87-97](). If no native rule matches, it delegates to registered external backends.

### Supported Backends
*   **YAML:** Native rules with support for action wildcard matching and condition evaluation [agent-governance-golang/packages/agentmesh/policy.go:98-104]().
*   **OPA/Rego:** Integration via `NewOPABackend`. Supports `OPARemote`, `OPACLI`, or `OPABuiltin` modes [agent-governance-golang/packages/agentmesh/policy_backends.go:36-41](). It includes URL validation to prevent SSRF by blocking metadata endpoints and internal IPs [agent-governance-golang/packages/agentmesh/policy_backends.go:173-191]().
*   **Cedar:** Integration via `NewCedarBackend` with `CedarCLI` or `CedarBuiltin` modes [agent-governance-golang/packages/agentmesh/policy_backends.go:343-348](). It uses regex-based parsing for the built-in evaluator to match `permit` and `forbid` statements [agent-governance-golang/packages/agentmesh/policy_backends.go:27-33]().

Evaluation is **fail-closed**: if any backend returns an error or a non-allow decision, the entire request is denied [agent-governance-golang/packages/agentmesh/policy.go:131-141]().

Sources: [agent-governance-golang/packages/agentmesh/policy.go:87-142](), [agent-governance-golang/packages/agentmesh/policy_backends.go:23-348]()

## Tamper-Evident Audit Logging

The `AuditLogger` maintains an append-only hash-chain where each `AuditEntry` contains the SHA-256 hash of the current entry and the `PreviousHash` of the preceding record [agent-governance-golang/packages/agentmesh/audit.go:18-25]().

### Verification and Seams
*   **Chain Integrity:** `Verify()` recomputes hashes for the entire chain to detect tampering using `subtle.ConstantTimeCompare` to prevent timing attacks [agent-governance-golang/packages/agentmesh/audit.go:94-114]().
*   **Log Rollover:** When `MaxEntries` is reached, oldest entries are evicted. A `seamHash` is retained to anchor the surviving chain [agent-governance-golang/packages/agentmesh/audit.go:61-75]().
*   **Hashing Logic:** `computeHash` uses length-prefixed encoding of fields (versioned via `auditHashVersion`) to prevent collision attacks possible with simple separators [agent-governance-golang/packages/agentmesh/audit.go:146-178]().

Sources: [agent-governance-golang/packages/agentmesh/audit.go:40-178]()

## Isolated Execution (Sandbox)

The `DockerSandboxProvider` implements the `SandboxProvider` interface to provide hardened code execution environments [agent-governance-golang/packages/agentmesh/sandbox.go:126-132]().

*   **Resource Limits:** `SandboxConfig` allows setting `MemoryMB`, `CPULimit`, and `TimeoutSeconds` [agent-governance-golang/packages/agentmesh/sandbox.go:69-76]().
*   **Hardening:** Containers are created with `ReadOnlyFS` by default and network access can be disabled [agent-governance-golang/packages/agentmesh/sandbox.go:106-115]().
*   **Safety:** Uses `crypto/rand` for session IDs; failure to acquire entropy triggers a panic to prevent predictable identifiers [agent-governance-golang/packages/agentmesh/sandbox.go:26-32]().
*   **Validation:** `agentID` is validated against `containerIDPattern` to prevent shell injection [agent-governance-golang/packages/agentmesh/sandbox.go:179-188]().

Sources: [agent-governance-golang/packages/agentmesh/sandbox.go:26-188]()

## Shadow Discovery

The Go SDK includes a discovery module to identify "shadow" AI agents running in the environment without governance [agent-governance-golang/packages/agentmesh/discovery.go:49-52]().

*   **Evidence Collection:** `DiscoveryEvidence` captures signals from processes, config files, or GitHub repos [agent-governance-golang/packages/agentmesh/discovery.go:35-42]().
*   **Confidence Formula:** Aggregates multiple signals using a noisy-OR formula: `combined = 1 - (1 - prior) * (1 - new)` [agent-governance-golang/packages/agentmesh/discovery.go:84-116]().
*   **Scanners:** Includes rules for detecting credentials (e.g., `openai-api-key`) and frameworks (e.g., `langchain`, `autogen`) [agent-governance-golang/packages/agentmesh/discovery.go:197-203]().
*   **Timeouts:** Process listing is bounded by `processListTimeout` (10s) to prevent stalls from slow WMI providers or `ps` calls [agent-governance-golang/packages/agentmesh/discovery.go:29-33]().

Sources: [agent-governance-golang/packages/agentmesh/discovery.go:29-203]()

## Middleware Integrations

The SDK provides native Go middleware for wrapping agent operations and HTTP servers.

*   **GovernedOperation:** A common struct to encapsulate tool calls, prompts, and inputs for governance tracking [agent-governance-golang/packages/agentmesh/middleware.go:22-30]().
*   **Middleware Stack:** `CreateGovernanceMiddlewareStack` composes policy evaluation, SLO tracking, and prompt defense [agent-governance-golang/packages/agentmesh/middleware.go:126-152]().
*   **Kill Switch Integration:** `KillSwitchMiddleware` blocks execution when a scoped kill switch is active and populates metadata with the decision reason [agent-governance-golang/packages/agentmesh/middleware.go:155-183]().
*   **Identity Resolution:** Supports `HTTPAgentIDResolver` to extract agent identity from headers, including a `LegacyTrustedHeaderAgentIDResolver` for migration which is marked as **Deprecated** for production due to lack of cryptographic verification [agent-governance-golang/packages/agentmesh/middleware.go:89-123]().

Sources: [agent-governance-golang/packages/agentmesh/middleware.go:21-191]()

---

# Page: TypeScript SDK: Wire Protocol and Encryption

# TypeScript SDK: Wire Protocol and Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent-governance-copilot-cli/lib/cli.mjs](agent-governance-copilot-cli/lib/cli.mjs)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/entra_verifier.py](agent-governance-python/agent-mesh/src/agentmesh/identity/entra_verifier.py)
- [agent-governance-python/agent-mesh/src/agentmesh/registry/app.py](agent-governance-python/agent-mesh/src/agentmesh/registry/app.py)
- [agent-governance-python/agent-mesh/src/agentmesh/registry/store.py](agent-governance-python/agent-mesh/src/agentmesh/registry/store.py)
- [agent-governance-python/agent-mesh/src/agentmesh/relay/app.py](agent-governance-python/agent-mesh/src/agentmesh/relay/app.py)
- [agent-governance-python/agent-mesh/tests/test_entra_verifier.py](agent-governance-python/agent-mesh/tests/test_entra_verifier.py)
- [agent-governance-python/agent-mesh/tests/test_registry.py](agent-governance-python/agent-mesh/tests/test_registry.py)
- [agent-governance-python/agent-mesh/tests/test_relay.py](agent-governance-python/agent-mesh/tests/test_relay.py)
- [agent-governance-typescript/README.md](agent-governance-typescript/README.md)
- [agent-governance-typescript/package-lock.json](agent-governance-typescript/package-lock.json)
- [agent-governance-typescript/package.json](agent-governance-typescript/package.json)
- [agent-governance-typescript/src/audit.ts](agent-governance-typescript/src/audit.ts)
- [agent-governance-typescript/src/client.ts](agent-governance-typescript/src/client.ts)
- [agent-governance-typescript/src/encryption/mesh-client.ts](agent-governance-typescript/src/encryption/mesh-client.ts)
- [agent-governance-typescript/src/encryption/ratchet.ts](agent-governance-typescript/src/encryption/ratchet.ts)
- [agent-governance-typescript/src/encryption/registry-client.ts](agent-governance-typescript/src/encryption/registry-client.ts)
- [agent-governance-typescript/src/encryption/x3dh.ts](agent-governance-typescript/src/encryption/x3dh.ts)
- [agent-governance-typescript/src/framework-adapter.ts](agent-governance-typescript/src/framework-adapter.ts)
- [agent-governance-typescript/src/index.ts](agent-governance-typescript/src/index.ts)
- [agent-governance-typescript/src/oci-manifest.ts](agent-governance-typescript/src/oci-manifest.ts)
- [agent-governance-typescript/src/policy.ts](agent-governance-typescript/src/policy.ts)
- [agent-governance-typescript/src/types.ts](agent-governance-typescript/src/types.ts)
- [agent-governance-typescript/tests/audit.test.ts](agent-governance-typescript/tests/audit.test.ts)
- [agent-governance-typescript/tests/context-poisoning.test.ts](agent-governance-typescript/tests/context-poisoning.test.ts)
- [agent-governance-typescript/tests/encryption.test.ts](agent-governance-typescript/tests/encryption.test.ts)
- [agent-governance-typescript/tests/framework-adapter.test.ts](agent-governance-typescript/tests/framework-adapter.test.ts)
- [agent-governance-typescript/tests/mesh-client-event-hooks.test.ts](agent-governance-typescript/tests/mesh-client-event-hooks.test.ts)
- [agent-governance-typescript/tests/mesh-client-knock-bootstrap.test.ts](agent-governance-typescript/tests/mesh-client-knock-bootstrap.test.ts)
- [agent-governance-typescript/tests/mesh-client-knock.test.ts](agent-governance-typescript/tests/mesh-client-knock.test.ts)
- [agent-governance-typescript/tests/mesh-client-malformed-frame.test.ts](agent-governance-typescript/tests/mesh-client-malformed-frame.test.ts)
- [agent-governance-typescript/tests/mesh-client-pre-knock-buffer.test.ts](agent-governance-typescript/tests/mesh-client-pre-knock-buffer.test.ts)
- [agent-governance-typescript/tests/mesh-client-reconnect.test.ts](agent-governance-typescript/tests/mesh-client-reconnect.test.ts)
- [agent-governance-typescript/tests/oci-manifest.test.ts](agent-governance-typescript/tests/oci-manifest.test.ts)
- [agent-governance-typescript/tests/policy-parity.test.ts](agent-governance-typescript/tests/policy-parity.test.ts)
- [agent-governance-typescript/tests/registry-client.test.ts](agent-governance-typescript/tests/registry-client.test.ts)
- [docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md](docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md)
- [docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md](docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md)
- [docs/dependency-audits/2026-06-09-types-node-25.9.2.md](docs/dependency-audits/2026-06-09-types-node-25.9.2.md)
- [docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md](docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md)
- [docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md](docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md)
- [docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md](docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md)
- [docs/specs/AGENTMESH-WIRE-1.0.md](docs/specs/AGENTMESH-WIRE-1.0.md)

</details>



The `@microsoft/agent-governance-sdk` TypeScript package provides the reference implementation of the **AgentMesh Wire Protocol v1.0**. It enables end-to-end encrypted (E2EE), authenticated, and governed communication between AI agents. The SDK manages the full cryptographic lifecycle, from identity generation and key agreement (X3DH) to session persistence (Double Ratchet) and relay-mediated transport.

## Core Cryptographic Architecture

The SDK implements a layered security model where governance policies are evaluated before encryption (at the initiator) and after decryption (at the receiver).

### Cryptographic Stack
| Layer | Responsibility | Implementation |
| :--- | :--- | :--- |
| **Identity** | Ed25519 Keypairs & DIDs | `X3DHKeyManager` [[agent-governance-typescript/src/encryption/x3dh.ts:122-135]]() |
| **Key Agreement** | X3DH (Extended Triple DH) | `X3DHKeyManager.initiate` [[agent-governance-typescript/src/encryption/x3dh.ts:210-245]]() |
| **Session Ratchet** | Forward Secrecy & Healing | `DoubleRatchet` [[agent-governance-typescript/src/index.ts:80]]() |
| **Channel** | Envelope & Message Padding | `SecureChannel` [[agent-governance-typescript/src/index.ts:81]]() |
| **Transport** | WebSocket Relay & Persistence | `MeshClient` [[agent-governance-typescript/src/encryption/mesh-client.ts:138-165]]() |

Sources: [[agent-governance-typescript/src/encryption/x3dh.ts:4-12]](), [[agent-governance-typescript/src/index.ts:77-85]](), [[agent-governance-typescript/src/encryption/mesh-client.ts:4-14]]()

## Identity and X3DH Key Management

Agents are identified by a **DID** (Decentralized Identifier) derived from an Ed25519 public key. The SDK uses `X3DHKeyManager` to handle the conversion of Ed25519 signing keys to X25519 Diffie-Hellman keys for secure key agreement.

### Key Derivation and Interoperability
The SDK follows the Signal X3DH specification (§2.2) to ensure cross-runtime parity with the Python and Rust SDKs. It uses a specific KDF construction:
`HKDF-SHA256(salt=0x00x32, IKM=0xFFx32 || dhConcat, info="AgentMesh_X3DH_v1")` [[agent-governance-typescript/src/encryption/x3dh.ts:107-109]](). This specific implementation fixes a salt/IKM alignment issue to restore parity with the Python SDK [[agent-governance-typescript/src/encryption/x3dh.ts:27-40]]().

### Key Entities in X3DH
- **Identity Key (IK):** Long-term Ed25519 key used for identity and signing pre-keys [[agent-governance-typescript/src/encryption/x3dh.ts:131-135]]().
- **Signed Pre-Key (SPK):** An intermediate X25519 key signed by the Identity Key to provide non-interactive key agreement [[agent-governance-typescript/src/encryption/x3dh.ts:158-164]]().
- **One-Time Pre-Keys (OTK):** Ephemeral keys consumed upon session initiation to provide stronger security guarantees [[agent-governance-typescript/src/encryption/x3dh.ts:166-175]]().

Sources: [[agent-governance-typescript/src/encryption/x3dh.ts:4-175]](), [[agent-governance-typescript/tests/encryption.test.ts:202-211]]()

## MeshClient and Wire Protocol v1.0

The `MeshClient` is the primary entry point for agent communication. It manages a WebSocket connection to an **AgentMesh Relay** and coordinates with an **AgentMesh Registry** for peer discovery and pre-key bundle retrieval.

### Message Flow Diagram
The following diagram bridges the protocol logic to specific code entities within the TypeScript SDK.

Title: AgentMesh E2EE Message Flow (Code Entity Space)
```mermaid
sequenceDiagram
    participant A as ["MeshClient(Alice)"]
    participant R as ["RegistryClient"]
    participant L as ["Relay(WebSocket)"]
    participant B as ["MeshClient(Bob)"]

    Note over A: "MeshClient.connect()"
    A->>L: "send({'type':'connect', 'signature':...})"
    L-->>A: "{'type':'connected'}"
    
    Note over A: "MeshClient.send(bob_did, 'Hello')"
    A->>R: "RegistryClient.discover(bob_did)"
    R-->>A: "DiscoverResult / PreKeyBundle"
    
    Note over A: "X3DHKeyManager.initiate(bundle)"
    Note over A: "SecureChannel.encrypt(payload)"
    
    A->>L: "send({'type':'message', 'ciphertext':...})"
    L->>B: "relay_forward({'type':'message', ...})"
    
    Note over B: "MeshClient.onMessage()"
    Note over B: "SecureChannel.decrypt(ciphertext)"
    B-->>A: "MeshClient.send(alice_did, 'Reply')"
```
Sources: [[agent-governance-typescript/src/encryption/mesh-client.ts:138-165]](), [[agent-governance-typescript/src/encryption/registry-client.ts:19-25]](), [[agent-governance-typescript/src/encryption/x3dh.ts:210-245]]()

### KNOCK Intent Protocol
Before a full E2EE session is established, the initiator sends a `KNOCK` frame. This allows the receiver's governance policy to inspect the **intent** of the connection before consuming a one-time pre-key or establishing a ratchet session [[agent-governance-typescript/src/encryption/mesh-client.ts:145-147]]().

- **Knock Pending Queue:** Handles race conditions where encrypted messages might arrive at the relay before the `KNOCK` has been fully processed by the receiver [[agent-governance-typescript/src/encryption/mesh-client.ts:142-143]]().
- **Timeout:** Configurable via `knockTimeout` (default 30s) [[agent-governance-typescript/src/encryption/mesh-client.ts:88-89]]().

## Relay and Registry Integration

The SDK interacts with two primary backend services.

### 1. Registry Service
The `RegistryClient` facilitates:
- **Registration:** Publishing the agent's public key, capabilities, and metadata [[agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:177-185]]().
- **Discovery:** Searching for agents by capability or display name [[agent-governance-typescript/src/encryption/registry-client.ts:19-25]]().
- **Pre-key Distribution:** Uploading and fetching X3DH pre-key bundles [[agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:42-50]]().

### 2. Relay Service
The Relay is a store-and-forward service that:
- **Routes Messages:** Forwards ciphertext between online agents [[agent-governance-python/agent-mesh/src/agentmesh/relay/app.py:165-172]]().
- **Offline Storage:** Stores messages in an `InboxStore` if the recipient is disconnected [[agent-governance-python/agent-mesh/src/agentmesh/relay/app.py:173-178]]().
- **Authentication:** Verifies `connect` frames using Ed25519-Timestamp proof-of-possession [[agent-governance-python/agent-mesh/src/agentmesh/relay/app.py:77-91]]().

Sources: [[agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:5-30]](), [[agent-governance-python/agent-mesh/src/agentmesh/relay/app.py:1-40]]()

## Reliability and Persistence

The TypeScript SDK includes advanced features for production reliability:

- **Auto-Reconnect:** Automatically attempts to reconnect to the relay with exponential backoff if the WebSocket closes [[agent-governance-typescript/src/encryption/mesh-client.ts:94-100]]().
- **Pre-Knock Buffering:** Buffers encrypted frames that arrive out-of-order before the corresponding KNOCK is accepted, preventing message loss during session establishment [[agent-governance-typescript/src/encryption/mesh-client.ts:101-118]]().
- **Context-Poisoning Detection:** The `ContextPoisoningDetector` scans for adversarial patterns like system prompt injection or instruction overrides within the message context [[agent-governance-typescript/src/index.ts:61]]().

### Reconnection Logic (Code Mapping)
Title: MeshClient Reconnection and Replay (Natural Language to Code)
```mermaid
graph TD
    subgraph "NaturalLanguageEvents"
        Disconnect["NetworkDrop"]
        Retry["ExponentialBackoff"]
        Resume["SessionResumed"]
    end

    subgraph "CodeEntitySpace"
        EventHandler["MeshClient.disconnectHandlers"]
        Timer["MeshClient.reconnectTimer"]
        WS["MeshClient.ws"]
        Reconnect["MeshClient.reconnect()"]
    end

    Disconnect --> EventHandler
    EventHandler --> Reconnect
    Reconnect --> Timer
    Timer -- "reconnectBaseDelayMs" --> WS
    WS --> Resume
```
Sources: [[agent-governance-typescript/src/encryption/mesh-client.ts:147-160]](), [[agent-governance-typescript/src/encryption/mesh-client.ts:88-100]]()

## Security Boundaries and Verification

- **OCI Manifest Verification:** The `OciManifestAdapter` supports verifying agent identities against OCI (Open Container Initiative) manifests to ensure the running agent code matches the registered identity [[agent-governance-typescript/src/index.ts:62]]().
- **Entra ID Bridging:** Supports Phase 6.c of the protocol, allowing agents to upgrade from anonymous-tier to verified-tier by presenting an Entra-signed JWT [[agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:76-88]]().
- **Fail-Closed Semantics:** If signature verification fails at any stage (X3DH, Relay Connect, or Registry Proof), the SDK immediately terminates the session or rejects the request [[agent-governance-typescript/tests/encryption.test.ts:169-176]](), [[agent-governance-python/agent-mesh/src/agentmesh/registry/app.py:131-145]]().

Sources: [[agent-governance-python/agent-mesh/src/agentmesh/relay/app.py:34-41]](), [[agent-governance-typescript/tests/encryption.test.ts:184-197]](), [[agent-governance-typescript/src/index.ts:62]]()

---

# Page: Agent Control Specification (ACS) and Policy Engine

# Agent Control Specification (ACS) and Policy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [docs/dependency-audits/2026-06-02-policy-engine-node-remove-openclaw.md](docs/dependency-audits/2026-06-02-policy-engine-node-remove-openclaw.md)
- [docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md](docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [policy-engine/Cargo.lock](policy-engine/Cargo.lock)
- [policy-engine/sdk/dotnet/Directory.Build.props](policy-engine/sdk/dotnet/Directory.Build.props)
- [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj](policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj)
- [policy-engine/sdk/node/package-lock.json](policy-engine/sdk/node/package-lock.json)
- [policy-engine/sdk/node/package.json](policy-engine/sdk/node/package.json)
- [policy-engine/sdk/node/test/real-framework-adapters.mjs](policy-engine/sdk/node/test/real-framework-adapters.mjs)
- [policy-engine/sdk/node/test/standalone-real-frameworks.mjs](policy-engine/sdk/node/test/standalone-real-frameworks.mjs)
- [policy-engine/sdk/python/Cargo.toml](policy-engine/sdk/python/Cargo.toml)
- [policy-engine/sdk/python/build.rs](policy-engine/sdk/python/build.rs)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)

</details>



The **Agent Control Specification (ACS)** represents the AGT 5.0 policy layer, providing a stateless, deterministic, and fail-closed policy decision runtime. Embedded within the `policy-engine/` directory, ACS acts as a **Policy Decision Point (PDP)** that intercepts and governs the complete agent loop—from initial user input to final model output.

ACS is designed for high-performance, cross-language environments where policy evaluation must be decoupled from agent framework logic while maintaining strict security invariants. It is the core engine powering the deterministic enforcement capabilities of the Agent Governance Toolkit.

## Architecture and Design Goals

ACS is built on a "stateless invariant" principle, ensuring that policy decisions are reproducible and do not rely on hidden side effects. It integrates into the agent loop at specific **Intervention Points**, providing a unified control plane across different frameworks like LangChain, AutoGen, and CrewAI [.github/copilot-instructions.md:5-21]().

### Policy Decision Flow
The following diagram illustrates how ACS mediates the agent loop, mapping high-level stages to the internal runtime logic and the specific SDK intervention points defined in the core engine.

**ACS Agent Loop Mediation and Code Entity Mapping**
```mermaid
graph TD
    User["User/System Input"] -- "InterventionPoint::INPUT" --> PDP["NativeRuntimeClient (PDP)"]
    PDP -- "Verdict::ALLOW" --> Model["Model Execution"]
    PDP -- "Verdict::DENY / TRANSFORM" --> User
    
    Model -- "InterventionPoint::PRE_MODEL_CALL" --> PDP
    PDP -- "InterventionPoint::POST_MODEL_CALL" --> ToolDispatch["Tool Call Dispatcher"]
    
    ToolDispatch -- "InterventionPoint::PRE_TOOL_CALL" --> PDP
    PDP -- "Execute" --> Tool["Tool Execution"]
    Tool -- "InterventionPoint::POST_TOOL_CALL" --> PDP
    
    PDP -- "InterventionPoint::OUTPUT" --> Final["Final Agent Output"]
    Final -- "InterventionPoint::AGENT_SHUTDOWN" --> PDP

    subgraph "Code Entities"
        PDP_ENTITY["NativeRuntimeClient::from_path"]
        CORE["agent_control_specification_core"]
        VERDICTS["enum Verdict (allow/deny/warn/transform/escalate)"]
        IP["enum InterventionPoint"]
    end
```
Sources: [policy-engine/Cargo.lock:43-57](), [policy-engine/sdk/python/Cargo.toml:13-15]()

## Key Components

The ACS ecosystem consists of the core Rust-based engine and a set of multi-language SDKs that provide native bindings for various development environments.

### 1. ACS Runtime Core and Manifest Schema
The heart of the system is the `agent_control_specification_core` Rust crate [policy-engine/Cargo.lock:43-57](). It defines the **Manifest Schema**, which acts as the source of truth for policies, tools, and annotators.
*   **Intervention Points:** Standardized hooks (e.g., `input`, `pre_tool_call`, `post_model_call`, `agent_startup`) where policy is enforced.
*   **Verdict Types:** Decisions returned by the engine: `allow`, `warn`, `deny`, `escalate`, and `transform`.
*   **Annotators:** Dispatchers that enrich context using classifiers (e.g., `OpenAI Moderation`, `LlamaGuard`, `LakeraGuard`) or custom endpoints [policy-engine/sdk/python/Cargo.toml:14-14]().
*   **Fail-Closed:** The system is designed to fail-closed, ensuring that any error during evaluation defaults to a restrictive posture [scripts/contributor_check_action.py:32-36]().

For details, see [ACS Runtime Core and Manifest Schema](#12.1).

### 2. Multi-Language SDK Bindings
ACS provides native bindings to ensure sub-millisecond policy evaluation without the overhead of a network-based PDP [.github/copilot-instructions.md:5-30]().
*   **Python:** Thin surface over Rust via PyO3, providing `NativeRuntimeClient` and extensive adapters [policy-engine/sdk/python/Cargo.toml:13-15]().
*   **Node.js:** Powered by `napi-rs` with framework support for LangChain and OpenAI [policy-engine/sdk/node/package.json:11-19]().
*   **C# / .NET:** Native bindings for .NET 8.0+ via the `Microsoft.AgentGovernance` namespace [policy-engine/sdk/dotnet/Directory.Build.props:1-5]().
*   **Rust & Go:** Direct native support for systems-level agent development [policy-engine/Cargo.lock:24-60]().

For details, see [ACS SDK Bindings and Framework Adapter Matrix](#12.2).

## Framework Adapter Matrix

ACS includes a rich set of "stateless adapters" that wrap common agent framework components to provide non-invasive governance [.github/copilot-instructions.md:21-21]().

**Framework Adapter Mapping**
```mermaid
graph LR
    subgraph "Framework Adapters"
        LC["LangChain"]
        AG["AutoGen"]
        CR["CrewAI"]
        OA["OpenAI Agents"]
    end

    subgraph "Core Engine (Rust)"
        AC["AgentControl::from_path"]
        CORE["agent_control_specification_core"]
        PYO3["pyo3::extension-module"]
    end

    LC -- "wraps" --> AC
    AG -- "wraps" --> AC
    CR -- "wraps" --> AC
    OA -- "wraps" --> AC
    AC -- "NativeRuntimeClient" --> PYO3
    PYO3 -- "ffi" --> CORE
```
Sources: [policy-engine/sdk/node/package-lock.json:12-18](), [policy-engine/sdk/python/Cargo.toml:13-15]()

| Framework | Adapter Distribution | Key Dependencies |
| :--- | :--- | :--- |
| **LangChain** | `agent-control-specification` | `@langchain/core`, `langchain` [policy-engine/sdk/node/package-lock.json:13-17]() |
| **OpenAI Agents** | `agent-control-specification` | `@openai/agents` [policy-engine/sdk/node/package-lock.json:15-15]() |
| **Anthropic** | `agent-control-specification` | `@anthropic-ai/sdk` [policy-engine/sdk/node/package-lock.json:12-12]() |
| **Rig** | `agent_control_specification_rig` | `rig-core` [policy-engine/Cargo.lock:100-108]() |

## Production Deployment and Security

ACS is designed for production readiness with a focus on high-availability and security.

*   **Execution Modes:** Supports `enforce` (blocking) and `evaluate_only` (shadow/log-only) modes.
*   **Shift-Left Governance:** Integrates with CI/CD via pre-commit hooks and PR-time gates to validate policies before they reach production [docs/tutorials/45-shift-left-governance.md:7-11]().
*   **Contributor Reputation:** Screens for signals of coordinated inauthentic behavior or "credential laundering" at the PR stage [docs/tutorials/45-shift-left-governance.md:133-147]().
*   **Statelessness:** The runtime does not retain mutable state between evaluations, ensuring horizontal scalability and deterministic results.

For details, see [ACS Production Deployment, Security Model, and Generator](#12.3).

Sources: [policy-engine/Cargo.lock:43-57](), [.github/copilot-instructions.md:5-21](), [docs/tutorials/45-shift-left-governance.md:35-57](), [scripts/contributor_check_action.py:32-36]()

---

# Page: ACS Runtime Core and Manifest Schema

# ACS Runtime Core and Manifest Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ai-agent-runner/action.yml](.github/actions/ai-agent-runner/action.yml)
- [.github/ci/actions.toml](.github/ci/actions.toml)
- [.github/ci/workflows.toml](.github/ci/workflows.toml)
- [.github/release-tools/release-tools.in](.github/release-tools/release-tools.in)
- [.github/release-tools/release-tools.txt](.github/release-tools/release-tools.txt)
- [.github/workflows/ai-pr-review.yml](.github/workflows/ai-pr-review.yml)
- [.github/workflows/policy-engine-ci.yml](.github/workflows/policy-engine-ci.yml)
- [policy-engine/Cargo.lock](policy-engine/Cargo.lock)
- [policy-engine/sdk/node/scripts/fetch-opa.mjs](policy-engine/sdk/node/scripts/fetch-opa.mjs)
- [policy-engine/sdk/python/Cargo.toml](policy-engine/sdk/python/Cargo.toml)
- [policy-engine/sdk/python/build.rs](policy-engine/sdk/python/build.rs)
- [scripts/ci/generate_workflows.py](scripts/ci/generate_workflows.py)
- [tests/ci/test_generate_workflows.py](tests/ci/test_generate_workflows.py)

</details>



The **Agent Control Specification (ACS)** serves as the high-performance, stateless policy decision runtime for the Agent Governance Toolkit. It is implemented in Rust within the `agt_core_engine` (represented by the `agent_control_specification_core` crate) to provide deterministic, fail-closed enforcement across the entire agent execution lifecycle [policy-engine/Cargo.lock:43-45](). ACS is vendored into AGT as the 5.0 policy layer, providing native performance with multi-language SDK bindings.

## Overview and Intervention Points

The ACS runtime intercepts agent execution at discrete **Intervention Points**. These points allow the governance layer to inspect state, verify identities, and apply transformations before or after critical operations.

| Intervention Point | Description |
|:---|:---|
| `agent_startup` | Initialized when the agent process or session begins. |
| `input` | Triggered when user or external system input is received. |
| `pre_model_call` | Executed immediately before the LLM/Model request is dispatched. |
| `post_model_call` | Executed after the model returns a response but before the agent processes it. |
| `pre_tool_call` | Intercepts tool execution requests (e.g., database queries, API calls). |
| `post_tool_call` | Inspects the results returned by a tool before they are passed back to the model. |
| `output` | Final check on the agent's response to the user. |
| `agent_shutdown` | Cleanup and final audit logging when the session terminates. |

Sources: [policy-engine/Cargo.lock:43-57](), [.github/workflows/ai-pr-review.yml:67-73]()

## Manifest Schema

The ACS behavior is defined by a **Manifest**, a declarative configuration that binds policies to specific intervention points, tools, and annotators.

### Key Components
*   **Policies**: Logic containers evaluated against an execution context. ACS supports multiple backends including native rules, OPA/Rego, and Cedar [policy-engine/Cargo.lock:47-53]().
*   **Intervention Points**: Hook locations within the agent loop where policies are applied.
*   **Tools**: Definitions of allowed capabilities and their associated governance constraints.
*   **Annotators**: Logic that enriches the context, such as PII scanners, sentiment analyzers, or budget trackers.
*   **Approval Blocks**: Definitions for manual or automated approval gates required for high-risk actions.

### Verdict Types
ACS evaluation results in a structured verdict:
1.  **Allow**: Execution proceeds normally.
2.  **Deny**: Execution is blocked (fail-closed by default).
3.  **Warn**: Execution proceeds, but a warning is logged or returned to the user.
4.  **Escalate**: The action requires human intervention or higher-level approval.
5.  **Transform**: The input or output is modified (e.g., PII redaction) before proceeding.

Sources: [policy-engine/Cargo.lock:12-30](), [.github/workflows/ai-pr-review.yml:53-60]()

## IFC Label Flow and Annotators

ACS utilizes an **Information Flow Control (IFC)** model where data is enriched by annotators as it moves through the agent loop.

### Annotator Dispatchers
The `agent_control_specification_annotators` crate manages the dispatch of context-enrichment tasks [policy-engine/Cargo.lock:33-40]():
*   **Classifier**: Categorizes text or data into predefined buckets (e.g., intent classification).
*   **LLM Judge**: Uses a secondary LLM to evaluate complex properties like "helpfulness" or "safety."
*   **Endpoint**: Dispatches context to external REST/gRPC services for specialized analysis.

### LLM Annotator Provider Presets
ACS includes built-in presets for major LLM providers to facilitate "LLM-as-a-Judge" patterns:
*   **OpenAI / Azure OpenAI**: Integrated via `agent_control_specification_openai` [policy-engine/Cargo.lock:71-78]().
*   **Bedrock / Gemini / Ollama**: Supported through standard provider adapters.

Sources: [policy-engine/Cargo.lock:33-40](), [policy-engine/Cargo.lock:71-78]()

## Technical Architecture

The following diagram bridges the high-level policy definitions to the underlying Rust implementation.

### ACS Core Data Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        P1["'Deny access to financial tools'"]
        P2["'Redact PII from output'"]
    end

    subgraph "Code_Entity_Space_agt_core_engine"
        M["Manifest_Schema"] --> AC["agent_control_specification_core"]
        AC --> AN["agent_control_specification_annotators"]
        
        subgraph "Internal_Crates"
            AC -- "evaluate" --> OPA["OPABackend"]
            AC -- "evaluate" --> CDR["CedarBackend"]
        end
        
        AN -- "dispatch" --> OP["agent_control_specification_openai"]
    end

    subgraph "Runtime_Decision"
        V["Verdict (Allow/Deny/Transform)"]
        OT["OTEL_Telemetry_Bridge"]
    end

    P1 --> M
    P2 --> M
    OPA --> V
    CDR --> V
    V --> OT
```
Sources: [policy-engine/Cargo.lock:12-108](), [policy-engine/sdk/python/Cargo.toml:13-16]()

## Stateless Invariants and Fail-Closed Semantics

The ACS runtime is strictly **stateless** and **deterministic**.

*   **Fail-Closed**: If an annotator fails or a policy evaluation errors, the system defaults to a `Deny` verdict to ensure security [policy-engine/Cargo.lock:43-57]().
*   **Stateless Invariants**: The engine does not persist session data between calls; all necessary state must be passed via the **Snapshot Contract** in the request context.
*   **OTEL Telemetry Bridge**: All decisions and latency metrics are exported via the `agent_control_specification_otel` crate for observability [policy-engine/Cargo.lock:81-87]().

### SDK Implementation Parity
The core engine is exposed to multiple languages through native bindings.

| SDK | Implementation Mechanism | Package/Crate |
|:---|:---|:---|
| **Rust** | Direct Dependency | `agent_control_specification_core` [policy-engine/Cargo.lock:43-45]() |
| **Python** | PyO3 Extension | `agent_control_specification_py` [policy-engine/sdk/python/Cargo.toml:2-15]() |
| **Node.js** | napi-rs Addon | `agent-control-specification-node` [policy-engine/Cargo.lock:12-21]() |

Sources: [policy-engine/Cargo.lock:81-87](), [policy-engine/sdk/python/Cargo.toml:9-11](), [policy-engine/Cargo.lock:12-21]()

## The acs-generate CLI

The `acs-generate` utility provides a guided workflow for creating manifests and Rego/Cedar policies from natural language threat statements.

### Generation and Validation Pipeline
```mermaid
graph LR
    subgraph "User_Input"
        TS["Threat Statements"]
    end

    subgraph "acs-generate_CLI"
        G["Generator_Logic"]
        V["Validator (jsonschema)"]
    end

    subgraph "Artifacts"
        MN["manifest.yaml"]
        RP["policy.rego"]
    end

    TS --> G
    G --> V
    V --> MN
    V --> RP
```
Sources: [policy-engine/Cargo.lock:49-49](), [policy-engine/sdk/python/Cargo.toml:13-16](), [.github/workflows/policy-engine-ci.yml:98-100]()

### CI/CD Integration
ACS manifests and core logic are validated through a dedicated CI pipeline that ensures cross-language parity and checksum integrity for binaries like OPA [policy-engine/sdk/node/scripts/fetch-opa.mjs:36-44](), [.github/workflows/policy-engine-ci.yml:5-17]().

Sources: [policy-engine/sdk/node/scripts/fetch-opa.mjs:36-44](), [.github/workflows/policy-engine-ci.yml:5-17]()

---

# Page: ACS SDK Bindings and Framework Adapter Matrix

# ACS SDK Bindings and Framework Adapter Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/pyproject.toml](agent-governance-python/agent-hypervisor/pyproject.toml)
- [agent-governance-python/agent-mcp-governance/pyproject.toml](agent-governance-python/agent-mcp-governance/pyproject.toml)
- [agent-governance-python/agent-mesh/pyproject.toml](agent-governance-python/agent-mesh/pyproject.toml)
- [agent-governance-python/agent-os/pyproject.toml](agent-governance-python/agent-os/pyproject.toml)
- [agent-governance-python/agent-primitives/pyproject.toml](agent-governance-python/agent-primitives/pyproject.toml)
- [agent-governance-python/agent-rag-governance/pyproject.toml](agent-governance-python/agent-rag-governance/pyproject.toml)
- [agent-governance-python/agent-sre/pyproject.toml](agent-governance-python/agent-sre/pyproject.toml)
- [docs/dependency-audits/2026-06-02-policy-engine-node-remove-openclaw.md](docs/dependency-audits/2026-06-02-policy-engine-node-remove-openclaw.md)
- [docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md](docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md)
- [policy-engine/sdk/dotnet/Directory.Build.props](policy-engine/sdk/dotnet/Directory.Build.props)
- [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj](policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj)
- [policy-engine/sdk/node/package-lock.json](policy-engine/sdk/node/package-lock.json)
- [policy-engine/sdk/node/package.json](policy-engine/sdk/node/package.json)
- [policy-engine/sdk/node/test/real-framework-adapters.mjs](policy-engine/sdk/node/test/real-framework-adapters.mjs)
- [policy-engine/sdk/node/test/standalone-real-frameworks.mjs](policy-engine/sdk/node/test/standalone-real-frameworks.mjs)

</details>



The Agent Control Specification (ACS) SDK bindings provide multi-language access to the stateless, deterministic policy engine. These bindings act as the **Policy Decision Point (PDP)** within an agent's execution loop, intercepting actions at specific intervention points to enforce governance.

## SDK Matrix and Artifacts

ACS is implemented as a core Rust library (`agt_core_engine`) with high-performance bindings for major ecosystems. The versioning of these SDKs is managed independently of the main toolkit to allow for a faster release cadence (currently `0.3.1-beta.0`).

| Language | Binding Technology | Package Name | Primary Entry Point |
| :--- | :--- | :--- | :--- |
| **Rust** | Native Crate | `agent-control-specification` | `AgentControl::from_path` |
| **Python** | PyO3 | `agent-control-specification` | `NativeRuntimeClient.from_path` |
| **Node.js** | napi-rs | `agent-control-specification` | `AgentControl.fromPath` |
| **.NET** | P/Invoke | `AgentControlSpecification` | `AgentControl.FromPath` |
| **Go** | cgo | `agent-governance-golang` | `NewClient` |

Sources: [policy-engine/sdk/node/package-lock.json:2-10](), [policy-engine/sdk/node/package.json:2-3](), [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj:7-8](), [docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md:13-24]()

---

## Implementation Architecture

The bindings follow a "Thin Wrapper" pattern where the core logic remains in Rust to ensure cross-language parity in policy evaluation. The native bindings are distributed as platform-specific optional dependencies to minimize install size while maintaining performance.

### Data Flow Diagram: Host to Native Runtime
The following diagram illustrates how a host application in a high-level language communicates with the native ACS core.

```mermaid
graph TD
    subgraph "Host_Language_Space_(Python/Node/.NET/Go)"
        A["Host_Agent_Loop"] -- "input/tool_call" --> B["SDK_Adapter"]
        B -- "JSON/FFI" --> C["NativeRuntimeClient_/_AgentControl"]
    end

    subgraph "Native_Runtime_Space_(Rust_Core)"
        C -- "P/Invoke_/_PyO3_/_NAPI" --> D["agt_core_engine"]
        D -- "Evaluation" --> E["Policy_Evaluator"]
        E -- "Verdict_(Allow/Deny/Warn)" --> D
    end

    D -- "Result_Object" --> B
    B -- "Exception_if_Blocked" --> A
```
Sources: [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:15-36](), [policy-engine/sdk/node/package.json:54-56](), [policy-engine/sdk/node/test/real-framework-adapters.mjs:5-15]()

---

## Python SDK (PyO3)

The Python SDK is a thin surface over the Rust core, built with `maturin` and `PyO3`. It orchestrates async execution and host framework integration.

### Key Components
- **Native Bindings**: The Python binding enables high-speed policy evaluation by bridging Python objects to the Rust core via `PyO3`.
- **Packaging**: Distributed as the `agent-control-specification` pip package.
- **Legacy Integration**: While the ACS Python SDK is the modern standard for stateless policy, legacy stateful components like `agentmesh_platform` [agent-governance-python/agent-mesh/pyproject.toml:6-14]() and `agent_os_kernel` [agent-governance-python/agent-os/pyproject.toml:6-14]() have been consolidated into `agent-governance-toolkit-core` to simplify the dependency graph.

Sources: [agent-governance-python/agent-mesh/pyproject.toml:1-14](), [agent-governance-python/agent-os/pyproject.toml:1-14](), [agent-governance-python/agent-hypervisor/pyproject.toml:1-14]()

---

## Node.js SDK (napi-rs)

The Node.js SDK provides native performance via `napi-rs`. It targets Node.js >= 18 and includes optional native packages for different OS/CPU architectures [policy-engine/sdk/node/package.json:60-61]().

### Key Classes and Functions
- `AgentControl.fromPath(manifestPath)`: Initializes the runtime from a YAML/JSON manifest [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:29]().
- `AgentControlBlockedError`: Thrown when a policy evaluation results in a `DENY` verdict [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:9]().
- **Adapters**:
    - `createLangChainAdapter(control)`: Wraps LangChain `RunnableLambda` [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:30]().
    - `createAnthropicAdapter(control)`: Wraps the Anthropic SDK client [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:91]().
    - `createOpenAIAgentsAdapter(control)`: Wraps `@openai/agents` Runners [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:63]().

### Build and Test
The Node SDK uses a build pipeline involving `napi build` and `tsc` [policy-engine/sdk/node/package.json:54-56](). It includes smoke tests against real frameworks like LangChain, Anthropic, and OpenAI Agents [policy-engine/sdk/node/package.json:64-70]().

Sources: [policy-engine/sdk/node/package.json:1-95](), [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:1-105](), [policy-engine/sdk/node/test/real-framework-adapters.mjs:1-40]()

---

## .NET SDK (P/Invoke)

The .NET SDK targets `net8.0` [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj:3]() and provides a thin wrapper around the native library using P/Invoke.

### Project Configuration
- **Core Package**: `AgentControlSpecification` [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj:7]().
- **Native Library Import**: Uses `AgentControlSpecification.NativeLibrary.targets` to bundle the appropriate native binary for the target runtime [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj:19]().
- **Visibility**: Uses `InternalsVisibleToAttribute` to allow the test suite to access internal evaluation logic [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj:14-17]().

Sources: [policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj:1-21](), [policy-engine/sdk/dotnet/Directory.Build.props:1-10]()

---

## SDK Feature Parity and Smoke Testing

To ensure the multi-language bindings behave identically, the toolkit employs "Artifact Smoke Tests" that run the same policy manifest against different language runtimes.

### Entity Mapping: SDK Components to Code
This diagram maps the conceptual SDK components to their specific implementation entities across the codebase.

```mermaid
classDiagram
    class AgentControl {
        <<Interface>>
        +fromPath(path)
        +evaluate_intervention_point(request)
    }

    class NodeSDK {
        +package: "agent-control-specification"
        +binding: "napi-rs"
        +adapter: "createLangChainAdapter"
        +file: "policy-engine/sdk/node/package.json"
    }

    class DotNetSDK {
        +package: "AgentControlSpecification"
        +binding: "P/Invoke"
        +target: "net8.0"
        +file: "policy-engine/sdk/dotnet/src/AgentControlSpecification/AgentControlSpecification.csproj"
    }

    class PythonSDK {
        +package: "agent-control-specification"
        +binding: "PyO3"
        +legacy_ref: "agent_os_kernel"
        +file: "agent-governance-python/agent-os/pyproject.toml"
    }

    NodeSDK ..|> AgentControl : "Implements"
    DotNetSDK ..|> AgentControl : "Implements"
    PythonSDK ..|> AgentControl : "Implements"
```

### Verification Pipeline
1. **Manifest Parity**: All SDKs must support loading the standard ACS manifest schema.
2. **Framework Matrix**: Verification tests in `policy-engine/sdk/node/test/real-framework-adapters.mjs` ensure that adapters for LangChain, OpenAI, and Anthropic correctly intercept and block violations [policy-engine/sdk/node/test/real-framework-adapters.mjs:1-50]().
3. **Fail-Closed Semantics**: Runtime errors must fail closed to `deny`. Verification tests ensure that a `DENY` verdict correctly propagates as a language-native exception [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:9]().

Sources: [policy-engine/sdk/node/test/standalone-real-frameworks.mjs:15-105](), [policy-engine/sdk/node/package.json:57-58](), [policy-engine/sdk/node/test/real-framework-adapters.mjs:5-30]()

---

## Dependency Management and Security

ACS SDKs follow strict dependency auditing to prevent supply chain attacks.
- **Native Packages**: Platform-specific native binaries (e.g., `agent-control-specification-linux-x64-gnu`) are declared as `optionalDependencies` in Node.js [policy-engine/sdk/node/package.json:40-51]().
- **Lockfile Synchronization**: The `package-lock.json` for Node.js is strictly synchronized with the native artifact set produced by the release flow to ensure integrity hashes match [docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md:1-15]().
- **Consolidation**: Legacy packages such as `agentmesh_platform` [agent-governance-python/agent-mesh/pyproject.toml:6-14]() and `agent_sre` [agent-governance-python/agent-sre/pyproject.toml:6-14]() are now deprecation stubs that redirect to the core toolkit, ensuring a clean migration path for users.

Sources: [policy-engine/sdk/node/package-lock.json:23-34](), [docs/dependency-audits/2026-06-04-acs-node-lockfile-sync.md:1-47](), [agent-governance-python/agent-sre/pyproject.toml:1-14]()

---

# Page: ACS Production Deployment, Security Model, and Generator

# ACS Production Deployment, Security Model, and Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clusterfuzzlite/build.sh](.clusterfuzzlite/build.sh)
- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/workflows/cflite.yml](.github/workflows/cflite.yml)
- [Dockerfile](Dockerfile)
- [agent-governance-python/agentmesh-integrations/openshell-skill/README.md](agent-governance-python/agentmesh-integrations/openshell-skill/README.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/compliance/nist-rfi-2026-00206.md](docs/compliance/nist-rfi-2026-00206.md)
- [docs/deployment/README.md](docs/deployment/README.md)
- [docs/deployment/azure-foundry-agent-service.md](docs/deployment/azure-foundry-agent-service.md)
- [docs/deployment/openclaw-sidecar.md](docs/deployment/openclaw-sidecar.md)
- [docs/integrations/openshell.md](docs/integrations/openshell.md)
- [docs/tutorials/34-maf-integration.md](docs/tutorials/34-maf-integration.md)
- [examples/openshell-governed/README.md](examples/openshell-governed/README.md)
- [examples/openshell-governed/demo.py](examples/openshell-governed/demo.py)
- [examples/openshell-governed/policies/sandbox-policy.yaml](examples/openshell-governed/policies/sandbox-policy.yaml)
- [policy-engine/Cargo.lock](policy-engine/Cargo.lock)
- [policy-engine/sdk/python/Cargo.toml](policy-engine/sdk/python/Cargo.toml)
- [policy-engine/sdk/python/build.rs](policy-engine/sdk/python/build.rs)
- [scripts/docker/dev-entrypoint.sh](scripts/docker/dev-entrypoint.sh)
- [scripts/docker/run-tests.sh](scripts/docker/run-tests.sh)

</details>



The Agent Control Specification (ACS) is a stateless, deterministic policy decision runtime designed for high-assurance agentic workflows. It serves as the Policy Decision Point (PDP) for the Agent Governance Toolkit (AGT), providing a fail-closed mechanism to govern the agent loop from input to output.

## 1. Production Deployment Modes

ACS operates in two primary modes that govern how the host application reacts to policy engine verdicts. These modes are set at the binding level during an evaluation request.

| Mode | Behavior | Production Use Case |
| :--- | :--- | :--- |
| `evaluate_only` | The runtime computes the verdict but the host does not block execution. Transforms are not applied. | Shadow mode, A/B testing policies, and measuring false-positive rates without impacting availability. |
| `enforce` | The host MUST act on the verdict. `deny` results block execution, and `transform` verdicts replace the policy target. | Active production enforcement, automated remediation, and security guarding. |

### Fail-Closed Posture and Graduation
ACS is designed with a strict **fail-closed** security model. Any internal error during manifest loading, snapshot parsing, or policy evaluation MUST yield a `deny` verdict. This is critical for maintaining a secure posture in autonomous systems where unhandled exceptions could otherwise lead to unauthorized tool execution.

Organizations typically graduate from `evaluate_only` (advisory) to `enforce` (blocking) after a minimum observation period with zero false positives.

**Sources:**
- [policy-engine/sdk/python/Cargo.toml:13-15]()
- [docs/deployment/openclaw-sidecar.md:32-38]()
- [docs/integrations/openshell.md:139-146]()

---

## 2. Security Model and Invariants

The ACS security model relies on core invariants to ensure auditability and safety in production environments:

1.  **Statelessness:** The runtime `agt_core_engine` (implemented in the `agent_control_specification_core` crate) MUST NOT retain mutable state between calls. All decision data must be contained within the `Snapshot` provided by the host.
2.  **Determinism:** Given the same `Manifest`, `Snapshot`, and `Mode`, the runtime must produce identical verdicts and transformed targets.
3.  **I/O Isolation:** The runtime performs no network or disk I/O during evaluation. All external checks (LLM judges, classifiers) are delegated to host-supplied `Dispatchers`.

### Multi-Layered Defense
In production, ACS is often layered with runtime isolation tools like **NVIDIA OpenShell**. While OpenShell enforces "where" an agent can go (network/filesystem), ACS enforces "who" the agent is and "should" they perform the action based on trust scores that decay upon violation.

**Sources:**
- [policy-engine/Cargo.lock:43-57]()
- [docs/integrations/openshell.md:28-31]()
- [docs/integrations/openshell.md:116-134]()
- [examples/openshell-governed/demo.py:37-40]()

---

## 3. The Generator and Guided Init (`acs-generate`)

The `acs-generate` CLI is a guided toolchain that automates the creation of ACS manifests and underlying Rego/Cedar policies from high-level threat statements.

### Data Flow: Threat Statement to Policy
The generator maps "Natural Language Space" (security requirements) to "Code Entity Space" (Rego/Cedar logic and YAML manifests).

Title: ACS Generation and Policy Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TS["Threat Statement: 'Block destructive shell commands'"]
        UI["acs-generate Guided UI"]
    end

    subgraph "Code_Entity_Space"
        MGen["Manifest (agent_control_specification_core)"]
        YAML["sandbox-policy.yaml (apiVersion: governance.toolkit/v1)"]
        REGO["policy.rego (OPA Backend)"]
        CEDAR["policy.cedar (Cedar Backend)"]
    end

    TS --> UI
    UI --> MGen
    
    MGen --> YAML
    MGen --> REGO
    MGen --> CEDAR

    YAML -- "defines" --> RULE["block-dangerous-shell"]
    RULE -- "uses" --> COND["condition: {field: action, operator: matches}"]
```

**Sources:**
- [policy-engine/Cargo.lock:12-21]()
- [policy-engine/Cargo.lock:90-97]()
- [examples/openshell-governed/policies/sandbox-policy.yaml:1-7]()

---

## 4. Production Readiness Checklist

Before deploying ACS to a production environment, the following components must be configured:

1.  **Intervention Points:** Map the agent loop to standard points (e.g., `input`, `pre_tool_call`, `output`).
2.  **Identity Verification:** Ensure agents have `AgentIdentity` (Ed25519 DIDs) for non-repudiation.
3.  **Trust Thresholds:** Configure `trust_threshold` to block agents whose scores decay due to violations.
4.  **Telemetry:** Configure `TelemetrySink` (e.g., `OtelMetricsTelemetrySink`) to export metrics like `policy_decisions_total`.

### Kubernetes Sidecar Reference Deployment
ACS is frequently deployed as a sidecar to autonomous agents (e.g., OpenClaw) on Azure Kubernetes Service (AKS).

Title: Kubernetes Sidecar Deployment Architecture
```mermaid
graph LR
    subgraph "AKS_Pod [openclaw-governed]"
        A["OpenClaw Container (Agent Logic)"]
        S["Governance Sidecar (agent_control_specification)"]
        A -- "localhost:8081/api/v1/execute" --> S
    end
    
    subgraph "Control_Plane"
        CM["ConfigMap: openclaw-policies"]
        P["Prometheus (Metrics)"]
    end
    
    CM -- "Mounts YAML" --> S
    S -- "localhost:9091/metrics" --> P
```

**Sources:**
- [docs/deployment/openclaw-sidecar.md:44-67]()
- [docs/deployment/openclaw-sidecar.md:181-200]()
- [examples/openshell-governed/demo.py:30-32]()

---

## 5. AgentDojo Benchmark and AGT Spec Extensions

ACS behavior is validated using the **AgentDojo** benchmark harness, measuring precision against prompt injection and tool misuse. The toolkit includes specific adapters for frameworks like **Microsoft Agent Framework (MAF)** to ensure these benchmarks can be run in governed environments.

### AGT Specification Extensions
ACS implements the following standards to ensure interoperability:

*   **AGT-MANIFEST-1.0:** Defines the YAML grammar for rules and intervention points.
*   **AGT-RESOLUTION-1.0:** Governs how conflicting policies are merged (e.g., `priority` fields).
*   **AGT-SNAPSHOT-1.0:** Specifies the JSON schema for the state document passed to the runtime.
*   **AGT-EVIDENCE-1.0:** Standardizes the format of the audit entries produced.

Title: ACS Evaluation and Evidence Flow
```mermaid
graph LR
    subgraph "Host_Runtime [agent_os.integrations.maf_adapter]"
        S["Snapshot (AGT-SNAPSHOT-1.0)"]
        H["GovernancePolicyMiddleware"]
    end

    subgraph "ACS_Engine [agent_control_specification_core]"
        PE["PolicyEngine (Rust)"]
        M["Manifest (YAML/Rego/Cedar)"]
    end

    S --> PE
    M --> PE
    PE --> V["Verdict (allow/deny)"]
    V --> E["AuditTrailMiddleware (AGT-EVIDENCE-1.0)"]
    E --> LOG["audit.jsonl (Merkle Chain)"]
```

**Sources:**
- [policy-engine/sdk/python/Cargo.toml:9-11]()
- [docs/tutorials/34-maf-integration.md:38-61]()
- [docs/tutorials/34-maf-integration.md:119-130]()
- [policy-engine/Cargo.lock:33-41]()

---

# Page: CI/CD, Release Engineering, and Supply Chain Security

# CI/CD, Release Engineering, and Supply Chain Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pipelines/esrp-publish.yml](.github/pipelines/esrp-publish.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/policy-validation.yml](.github/workflows/policy-validation.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secret-scanning.yml](.github/workflows/secret-scanning.yml)
- [.github/workflows/supply-chain-check.yml](.github/workflows/supply-chain-check.yml)
- [.github/workflows/weekly-security-audit.yml](.github/workflows/weekly-security-audit.yml)
- [CHARTER.md](CHARTER.md)
- [agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py](agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py](agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py)
- [scripts/check_dependency_scorecard.py](scripts/check_dependency_scorecard.py)
- [scripts/check_lockfile_integrity.py](scripts/check_lockfile_integrity.py)
- [scripts/extract_workflow_shell.py](scripts/extract_workflow_shell.py)
- [scripts/tests/test_check_dependency_scorecard.py](scripts/tests/test_check_dependency_scorecard.py)
- [scripts/tests/test_check_lockfile_integrity.py](scripts/tests/test_check_lockfile_integrity.py)
- [tests/ci/__init__.py](tests/ci/__init__.py)
- [tests/ci/fixtures/workflow.yml](tests/ci/fixtures/workflow.yml)
- [tests/ci/test_extract_workflow_shell.py](tests/ci/test_extract_workflow_shell.py)

</details>



The Agent Governance Toolkit employs a robust CI/CD infrastructure designed to ensure the integrity, security, and reliability of its multi-language monorepo. This infrastructure is split between **GitHub Actions** for continuous integration and AI-augmented developer workflows, and **Azure DevOps (ESRP)** for secure, Microsoft-compliant release publishing. The system integrates automated security scanning, SBOM generation, and specialized supply chain checks to maintain high governance standards across all packages.

## CI/CD Infrastructure Overview

The toolkit's automation strategy is divided into three primary domains:
1.  **Continuous Integration (GitHub):** Validates code quality, security, and cross-framework compatibility on every pull request [.github/workflows/ci.yml:1-124]().
2.  **Supply Chain Protection:** Implements rigorous dependency pinning gates, release-age cooling-off periods, and SBOM generation [.github/workflows/supply-chain-check.yml:1-167]().
3.  **Release Engineering (ESRP):** A hardened publishing pipeline that handles signing and distribution to PyPI, npm, and NuGet via Microsoft's Engineering Software Repository Platform [.github/pipelines/esrp-publish.yml:1-18]().

### System Component Mapping

The following table and diagram bridge the high-level CI/CD concepts to the specific workflow files and pipeline entities used in the codebase.

| Domain | GitHub Workflow / Pipeline | Primary Responsibility |
| :--- | :--- | :--- |
| **CI Core** | `ci.yml` | Path-based filtering, `ruff` linting, `pytest`, .NET/Rust/Go tests [.github/workflows/ci.yml:19-33]() |
| **Policy Guard** | `policy-validation.yml` | Validates YAML policy schema using `agent_os.policies.cli` [.github/workflows/policy-validation.yml:61-74]() |
| **Publishing** | `publish.yml` | Artifact building, Sigstore signing, and SLSA provenance [.github/workflows/publish.yml:145-160]() |
| **ESRP** | `esrp-publish.yml` | Official Microsoft release to PyPI, npm, and NuGet via `EsrpRelease` task [.github/pipelines/esrp-publish.yml:1-18]() |
| **Security Audit** | `weekly-security-audit.yml` | Scans for dependency confusion, weak crypto, and CI injection [.github/workflows/weekly-security-audit.yml:1-132]() |
| **Supply Chain** | `supply-chain-check.yml` | Trip-wire for co-modification and 7-day cooling-off checks [.github/workflows/supply-chain-check.yml:49-167]() |

### Workflow Entity Relationships

This diagram maps the CI/CD logical flow to the specific GitHub Action jobs and Azure DevOps stages defined in the repository.

```mermaid
graph TD
    subgraph "GitHub_Actions_ci_yml"
        ["changes_job"] -- "dorny/paths-filter" --> ["lint_job"]
        ["changes_job"] -- "dorny/paths-filter" --> ["test_job"]
        ["changes_job"] -- "dorny/paths-filter" --> ["test_dotnet_job"]
    end

    subgraph "GitHub_Actions_publish_yml"
        ["resolve-python-matrix"] --> ["build-python"]
        ["build-python"] -- "actions/attest-build-provenance" --> ["attest_job"]
    end

    subgraph "Azure_DevOps_esrp_publish_yml"
        ["Unified_ESRP_Release"] -- "parameter:target" --> ["pypiPackages"]
        ["Unified_ESRP_Release"] -- "parameter:target" --> ["npmPackages"]
        ["Unified_ESRP_Release"] -- "parameter:target" --> ["rustPackages"]
    end

    subgraph "Security_Pipeline"
        ["supply_chain_check_yml"] -- "scripts/check_release_age.py" --> ["cooling_off_gate"]
        ["anchore_sbom_action_sbom_yml"]
        ["dependency_review_action_dependency_review_yml"]
        ["github_codeql_action_codeql_yml"]
    end

    ["attest_job"] -.-> ["pypiPackages"]
    ["test_job"] -.-> ["resolve-python-matrix"]
```

Sources: [.github/workflows/ci.yml:19-33](), [.github/workflows/publish.yml:145-160](), [.github/pipelines/esrp-publish.yml:1-18](), [.github/workflows/codeql.yml:1-45](), [.github/workflows/supply-chain-check.yml:149-167]()

## Continuous Integration and AI-Augmented Workflows

The CI pipeline provides exhaustive coverage for the monorepo's primary Python packages, the .NET SDK, and multi-language targets (Rust, Go, TypeScript). The pipeline uses path-based filtering via `dorny/paths-filter` to optimize execution time by only running jobs relevant to the changed files [.github/workflows/ci.yml:35-93]().

*   **Standard CI:** Executes `ruff` for linting, `pytest` for Python packages, and `dotnet test` for the `Microsoft.AgentGovernance` SDK [.github/workflows/ci.yml:142-160]().
*   **Policy Validation:** Automatically validates YAML/YML policy files using the `agent_os.policies.cli` and runs dedicated CLI tests to ensure schema compliance [.github/workflows/policy-validation.yml:107-117]().
*   **Weekly Audits:** A specialized workflow runs every Monday to detect dependency confusion, weak cryptography, and workflow security regressions (e.g., MSRC-111178) [.github/workflows/weekly-security-audit.yml:1-132]().
*   **Documentation Deployment:** The MkDocs site is automatically rebuilt and deployed to GitHub Pages upon changes to the `docs/` directory or `mkdocs.yml` config [.github/workflows/docs.yml:1-75]().

For details, see [Continuous Integration and AI-Augmented Workflows](#13.1).

Sources: [.github/workflows/ci.yml](), [.github/workflows/policy-validation.yml](), [.github/workflows/weekly-security-audit.yml](), [.github/workflows/docs.yml]()

## Release Engineering and ESRP

The toolkit follows a "Build in GitHub, Publish in Azure DevOps" model to comply with Microsoft's secure publishing requirements. While GitHub Actions builds the artifacts and generates provenance, the actual distribution to public registries is handled by the **Engineering Software Repository Platform (ESRP)** [.github/pipelines/esrp-publish.yml:4-5]().

*   **Artifact Integrity:** Python packages are built using `python -m build` within GitHub Actions [.github/workflows/publish.yml:158-160]().
*   **Provenance:** Every release includes SLSA build provenance attestation via `actions/attest-build-provenance` to ensure the artifact was built in the expected environment [.github/workflows/publish.yml:153-155]().
*   **ESRP Publishing:** The Azure DevOps pipeline publishes to PyPI, npm, NuGet, Rust, and Go using the official Microsoft publishing path [.github/pipelines/esrp-publish.yml:25-36]().
*   **Container Publishing:** Container images for core components (e.g., `trust-engine`, `policy-server`, `governance-sidecar`) are built and attested for GHCR [.github/workflows/publish-containers.yml:41-73]().

For details, see [Release Publishing and ESRP](#13.2).

Sources: [.github/workflows/publish.yml](), [.github/pipelines/esrp-publish.yml](), [.github/workflows/publish-containers.yml]()

## Supply Chain Security

The toolkit implements a multi-layered defense-in-depth strategy for supply chain security, focusing on dependency integrity and vulnerability discovery.

*   **SBOM Generation:** On every release, Software Bill of Materials (SBOMs) are automatically generated in SPDX and CycloneDX formats via `anchore/sbom-action` [.github/workflows/sbom.yml:25-40]().
*   **Trip-Wire Gate:** A specialized job refuses to let a PR modify both supply-chain scanner code and dependency manifests simultaneously, preventing attackers from bypassing gates [.github/workflows/supply-chain-check.yml:49-80]().
*   **7-Day Cooling-Off:** New dependency versions must be at least 7 days old before they can be merged, mitigating "blast-radius" effects of compromised package releases [.github/workflows/supply-chain-check.yml:149-167]().
*   **CodeQL and Scorecard:** Automated CodeQL analysis for Python and JS/TS [.github/workflows/codeql.yml:31-45]() and OpenSSF Scorecard monitoring to verify the repository's security posture [.github/workflows/scorecard.yml:14-40]().
*   **Dependency Review:** A mandatory scan on PRs blocks dependencies with `moderate` or higher severity vulnerabilities and enforces a strict license allowlist [.github/workflows/dependency-review.yml:23-50]().

For details, see [Supply Chain Security: SBOM, CodeQL, and Fuzzing](#13.3).

Sources: [.github/workflows/sbom.yml](), [.github/workflows/supply-chain-check.yml](), [.github/workflows/codeql.yml](), [.github/workflows/scorecard.yml](), [.github/workflows/dependency-review.yml]()

---

# Page: Continuous Integration and AI-Augmented Workflows

# Continuous Integration and AI-Augmented Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ai-agent-runner/action.yml](.github/actions/ai-agent-runner/action.yml)
- [.github/ci/actions.toml](.github/ci/actions.toml)
- [.github/ci/workflows.toml](.github/ci/workflows.toml)
- [.github/pipelines/esrp-publish.yml](.github/pipelines/esrp-publish.yml)
- [.github/release-tools/release-tools.in](.github/release-tools/release-tools.in)
- [.github/release-tools/release-tools.txt](.github/release-tools/release-tools.txt)
- [.github/workflows/ai-contributor-guide.yml](.github/workflows/ai-contributor-guide.yml)
- [.github/workflows/ai-owasp-compliance.yml](.github/workflows/ai-owasp-compliance.yml)
- [.github/workflows/ai-pr-review.yml](.github/workflows/ai-pr-review.yml)
- [.github/workflows/ai-release-notes.yml](.github/workflows/ai-release-notes.yml)
- [.github/workflows/ai-repo-health.yml](.github/workflows/ai-repo-health.yml)
- [.github/workflows/ai-security-scan.yml](.github/workflows/ai-security-scan.yml)
- [.github/workflows/ai-spec-drafter.yml](.github/workflows/ai-spec-drafter.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/policy-engine-ci.yml](.github/workflows/policy-engine-ci.yml)
- [.github/workflows/policy-validation.yml](.github/workflows/policy-validation.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secret-scanning.yml](.github/workflows/secret-scanning.yml)
- [.github/workflows/sync-atr-community-rules.yml](.github/workflows/sync-atr-community-rules.yml)
- [.github/workflows/workflow-lint.yml](.github/workflows/workflow-lint.yml)
- [.shellcheckrc](.shellcheckrc)
- [CHARTER.md](CHARTER.md)
- [agent-governance-python/agent-os/Dockerfile.test](agent-governance-python/agent-os/Dockerfile.test)
- [agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py](agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py](agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py)
- [agent-governance-python/requirements/ci-docs.txt](agent-governance-python/requirements/ci-docs.txt)
- [policy-engine/sdk/node/scripts/fetch-opa.mjs](policy-engine/sdk/node/scripts/fetch-opa.mjs)
- [scripts/ci/generate_workflows.py](scripts/ci/generate_workflows.py)
- [tests/ci/test_generate_workflows.py](tests/ci/test_generate_workflows.py)

</details>



This page details the Continuous Integration (CI) infrastructure and the suite of AI-powered workflows that govern the `microsoft/agent-governance-toolkit`. The system combines traditional deterministic checks (linting, testing, security scanning) with LLM-augmented agents that perform deep semantic analysis of Pull Requests and repository health.

## CI Workflow Architecture

The primary CI pipeline is defined in `.github/workflows/ci.yml`. It ensures that every contribution meets the baseline technical requirements for the toolkit's multi-language and multi-package structure. The workflow utilizes `dorny/paths-filter` to optimize execution by only running jobs relevant to the modified files [[.github/workflows/ci.yml:36-39]]().

### Deterministic Jobs

The CI pipeline executes the following parallel jobs:

| Job | Responsibility | Implementation |
|:---|:---|:---|
| `lint` | Static analysis of Python packages using `ruff`. | [[.github/workflows/ci.yml:211-236]]() |
| `test` | Unit and integration testing across Python 3.11-3.13 matrix. | [[.github/workflows/ci.yml:238-301]]() |
| `security` | Dependency vulnerability scanning via `safety`. | [[.github/workflows/ci.yml:352-375]]() |
| `test-dotnet` | Build and test the .NET 8.0 SDK (`Microsoft.AgentGovernance`). | [[.github/workflows/ci.yml:377-390]]() |
| `build-pypi` | Validates that Python packages can be built into PEP 517 wheels. | [[.github/workflows/ci.yml:303-350]]() |
| `scorecard` | OpenSSF Scorecard analysis for supply chain security. | [[.github/workflows/scorecard.yml:15-30]]() |
| `codeql` | Semantic code analysis for Python and TypeScript. | [[.github/workflows/codeql.yml:23-45]]() |
| `dependency-review` | Scans for license compliance and high-severity vulnerabilities. | [[.github/workflows/dependency-review.yml:19-24]]() |
| `policy-validation` | Validates YAML policy files using the `agent_os.policies.cli`. | [[.github/workflows/policy-validation.yml:28-74]]() |
| `workflow-lint` | Validates GitHub Actions YAML syntax and shell scripts via `actionlint` and `shellcheck`. | [[.github/workflows/workflow-lint.yml:18-53]]() |

### Path-Based Execution
The CI workflow uses complex filtering logic to map file changes to specific package tests. It detects changes in core Python packages (`agent-os`, `agent-mesh`, etc.), .NET, TypeScript, Rust, and Go [[.github/workflows/ci.yml:39-82]](). A custom step composes a JSON list of changed Python packages to gate the `lint` and `test` matrices, ensuring only modified modules consume runner minutes [[.github/workflows/ci.yml:142-163]]().

**Sources:**
- [[.github/workflows/ci.yml:1-390]]()
- [[.github/workflows/codeql.yml:1-45]]()
- [[.github/workflows/policy-validation.yml:1-122]]()
- [[.github/workflows/workflow-lint.yml:1-65]]()

---

## AI-Augmented Workflows

Beyond standard CI, the toolkit employs a consolidated AI PR review pipeline that runs multiple specialized agents in parallel to perform deep analysis of contributions. These agents are orchestrated via the `ai-agent-runner` composite action [[.github/actions/ai-agent-runner/action.yml]]().

### AI Agent Pipeline Flow

The following diagram illustrates how a Pull Request triggers the AI-augmented review layer and maps the workflow names to their corresponding agent types.

**PR AI Analysis Lifecycle**
```mermaid
graph TD
    PR["Pull Request Created/Updated"] --> Runner[".github/actions/ai-agent-runner"]
    
    subgraph "AI PR Review Pipeline (.github/workflows/ai-pr-review.yml)"
        Runner --> Reviewer["agent-type: code-reviewer"]
        Runner --> SecScanner["agent-type: security-scanner"]
        Runner --> Breaking["agent-type: breaking-change-detector"]
        Runner --> DocsSync["agent-type: docs-sync-checker"]
        Runner --> TestGen["agent-type: test-generator"]
    end
    
    Reviewer --> Unified["Post unified summary"]
    SecScanner --> Unified
    Breaking --> Unified
    DocsSync --> Unified
    TestGen --> Unified
    
    Unified --> Comment["PR Comment (Verdict Table)"]
```
**Sources:**
- [[.github/workflows/ai-pr-review.yml:29-170]]()
- [[.github/actions/ai-agent-runner/action.yml]]()

### Specialized AI Agents

The `AI PR Review` workflow triggers five distinct analysis roles [[.github/workflows/ai-pr-review.yml:43-170]]():

1.  **Code Reviewer (`code-reviewer`):** Focuses on policy engine correctness, trust/identity (SPIFFE/crypto), and Pydantic model gaps [[.github/workflows/ai-pr-review.yml:45-72]]().
2.  **Security Scanner (`security-scanner`):** Specifically hunts for prompt injection defense bypasses, sandbox escapes, and race conditions [[.github/workflows/ai-pr-review.yml:74-100]]().
3.  **Breaking Change Detector (`breaking-change-detector`):** Analyzes public API surfaces for changes that would break compatibility for downstream users [[.github/workflows/ai-pr-review.yml:102-119]]().
4.  **Docs Sync Checker (`docs-sync-checker`):** Verifies that new public APIs have docstrings and that documentation is in sync [[.github/workflows/ai-pr-review.yml:121-141]]().
5.  **Test Generator (`test-generator`):** Identifies coverage gaps in security-critical paths [[.github/workflows/ai-pr-review.yml:143-169]]().

Additionally, a **Weekly Full Security Audit** runs a full repository scan to catch issues that static tools might miss, posting results as a GitHub issue [[.github/workflows/ai-security-scan.yml:19-66]](). First-time contributors are also greeted by an **AI Contributor Guide** that analyzes their issue or PR to suggest relevant packages and guidance [[.github/workflows/ai-contributor-guide.yml:6-119]]().

**Sources:**
- [[.github/workflows/ai-pr-review.yml:1-170]]()
- [[.github/workflows/ai-security-scan.yml:1-66]]()
- [[.github/workflows/ai-contributor-guide.yml:1-119]]()

---

## Fork Safety and Maintainer Approval Gate

To protect the repository from malicious contributions, the toolkit implements a strict security model for workflows that require elevated permissions or access to AI models.

### `pull_request_target` and Context Isolation
AI workflows use the `pull_request_target` event to allow access to `GITHUB_TOKEN` and AI model secrets while running in the context of the **base** branch [[.github/workflows/ai-pr-review.yml:17]]().
- **Checkout Policy:** Workflows are pinned to the base branch reference and avoid checking out the PR head ref directly in the privileged context [[.github/workflows/ai-pr-review.yml:27]]().
- **Fork Safety Check:** Workflows explicitly check if the head repo matches the repository to notify maintainers of fork PR execution [[.github/workflows/ai-pr-review.yml:172-174]]().

### Security Governance Mapping
The following diagram maps the relationship between untrusted PR code and the trusted AI review runners.

**Workflow Security Boundaries**
```mermaid
graph LR
    subgraph "Untrusted Environment (Fork)"
        ForkCode["PR Head Code (Untrusted)"]
    end
    
    subgraph "Trusted Environment (microsoft/agent-governance-toolkit)"
        PRT["pull_request_target Context"]
        Runner[".github/actions/ai-agent-runner"]
        Secrets["AI Model Secrets (GPT-4o)"]
        Audit["ai-security-scan.yml"]
    end
    
    ForkCode -- "Diff Context" --> Runner
    PRT -- "Provides" --> Secrets
    Runner -- "Evaluates" --> ForkCode
    Audit -- "Weekly Scan" --> PRT
    
    subgraph "Code Entities"
        PolicyEngine["policy-engine/"]
        Sandbox["agent-governance-python/agent-sandbox/"]
        AgentMesh["agent-governance-python/agent-mesh/"]
    end
    
    Runner -- "Checks Correctness of" --> PolicyEngine
    Runner -- "Checks Security of" --> Sandbox
    Runner -- "Verifies Identity in" --> AgentMesh
```

**Sources:**
- [[.github/workflows/ai-pr-review.yml:12-28]]()
- [[.github/workflows/ai-pr-review.yml:172-174]]()
- [[.github/workflows/ai-security-scan.yml:1-66]]()

---

## Release Engineering and ESRP

The toolkit separates CI from CD. While GitHub Actions handles builds and testing, official publishing to PyPI, npm, and NuGet is performed via **ESRP Release** in Azure DevOps.

### Publishing Workflow
1. **Matrix Resolution:** The `resolve-python-matrix` job dynamically builds a list of publishable Python packages [[.github/workflows/publish.yml:57-143]]().
2. **Build:** GitHub Actions builds packages and generates a release manifest [[.github/workflows/publish.yml:26-51]]().
3. **Supply Chain Security:**
    - **SBOM Generation:** The toolkit generates SBOMs in SPDX and CycloneDX formats using `anchore/sbom-action` [[.github/workflows/sbom.yml:25-40]]().
    - **Attestation:** Release artifacts and SBOMs receive build provenance attestations [[.github/workflows/sbom.yml:41-67]]().
    - **Container Images:** Images for components like `trust-engine` and `policy-server` are built, pushed to GHCR, and attested [[.github/workflows/publish-containers.yml:136-158]]().
4. **Azure DevOps Integration:** The unified `esrp-publish.yml` pipeline handles the final publishing step to Microsoft-approved registries [[.github/pipelines/esrp-publish.yml:1-210]]().

**Sources:**
- [[.github/workflows/publish.yml:1-145]]()
- [[.github/workflows/sbom.yml:1-78]]()
- [[.github/workflows/publish-containers.yml:1-184]]()
- [[.github/pipelines/esrp-publish.yml:1-210]]()

---

# Page: Release Publishing and ESRP

# Release Publishing and ESRP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pipelines/AGENTS.md](.github/pipelines/AGENTS.md)
- [.github/pipelines/esrp-publish.yml](.github/pipelines/esrp-publish.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/policy-validation.yml](.github/workflows/policy-validation.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secret-scanning.yml](.github/workflows/secret-scanning.yml)
- [CHARTER.md](CHARTER.md)
- [agent-governance-python/agent-mesh/docker/.dockerignore](agent-governance-python/agent-mesh/docker/.dockerignore)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/package.json](agent-governance-python/agent-mesh/packages/mcp-proxy/package.json)
- [agent-governance-python/agent-mesh/services/api/package.json](agent-governance-python/agent-mesh/services/api/package.json)
- [agent-governance-python/agent-os/extensions/chrome/package.json](agent-governance-python/agent-os/extensions/chrome/package.json)
- [agent-governance-python/agent-os/extensions/cursor/package.json](agent-governance-python/agent-os/extensions/cursor/package.json)
- [agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py](agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py](agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json](agent-governance-python/agentmesh-integrations/copilot-governance/package-lock.json)
- [agent-governance-python/agentmesh-integrations/copilot-governance/package.json](agent-governance-python/agentmesh-integrations/copilot-governance/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/src/audit.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tests/index.test.ts)
- [agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json](agent-governance-python/agentmesh-integrations/mastra-agentmesh/tsconfig.json)
- [agent-governance-typescript/agent-os-vscode/package.json](agent-governance-typescript/agent-os-vscode/package.json)
- [docs/RELEASE.md](docs/RELEASE.md)
- [docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md](docs/dependency-audits/2026-06-08-mastra-zod-release-dry-run.md)
- [scripts/ci/build_acs_python_wheel.sh](scripts/ci/build_acs_python_wheel.sh)
- [tests/ci/test_release_tooling.py](tests/ci/test_release_tooling.py)

</details>



The Agent Governance Toolkit (AGT) employs a split CI/CD lifecycle designed to meet security and compliance requirements for Open Source Software (OSS) publishing. While build validation and artifact attestation occur within GitHub Actions, the final distribution to public registries (PyPI, npm, NuGet, crates.io, and Go) is performed through Azure DevOps (ADO) pipelines utilizing the **Engineering System for Release Publishing (ESRP)** [[.github/pipelines/esrp-publish.yml:4-5]]().

## Split CI/CD Lifecycle

The publishing process is divided into two distinct environments to ensure that high-privilege publishing credentials never reside in the GitHub repository.

### 1. Build and Attestation (GitHub Actions)
GitHub Actions handles the compilation and security hardening of artifacts.
*   **Artifact Generation:** Builds wheels for Python, `.tgz` for npm, and `.nupkg` for NuGet [[.github/workflows/publish.yml:141-162]]().
*   **Verification:** A `release-manifest.json` is generated by `scripts/ci/generate_release_manifest.py` to record every expected artifact family and dry-run state [[.github/workflows/publish.yml:30-44]]().
*   **Hardening:** Release build tools are installed via pinned versions, and workflows use hash-pinned actions [[.github/workflows/publish.yml:154-162]]().
*   **Signing & Provenance:** Generates **SLSA Provenance** attestations and GitHub build provenance to link artifacts back to the source workflow [[.github/workflows/sbom.yml:41-67]]().

### 2. ESRP Publishing (Azure DevOps)
The `esrp-publish.yml` pipeline in Azure DevOps is the authoritative path for public distribution.
*   **Identity:** Uses Managed Identity for authentication to ESRP [[.github/pipelines/esrp-publish.yml:13]]().
*   **Signing:** Integrates with Azure Key Vault for Authenticode and package signing [[.github/pipelines/esrp-publish.yml:14-15]]().
*   **Approval:** Enforces a manual gate for release-gated triggers via `trigger: none` [[.github/pipelines/esrp-publish.yml:21]]().

### Build and Publish Data Flow

The following diagram illustrates the handoff between GitHub and Azure DevOps:

**Figure 1: Cross-Platform Release Flow**
```mermaid
graph TD
    subgraph "GitHub_Actions [.github/workflows/publish.yml]"
        A["build-python"] --> B["actions/attest-build-provenance"]
        B --> C["GitHub_Artifacts"]
        D["generate_release_manifest.py"] --> E["release-manifest.json"]
    end

    subgraph "Azure_DevOps [.github/pipelines/esrp-publish.yml]"
        F["EsrpRelease@11_Task"] --> G["Azure_Key_Vault_Certs"]
        G --> H["Public_Registries_PyPI_NPM_NuGet"]
    end

    E -.->|"Manual_Verification"| F
    C -.->|"Download_Artifacts"| F
```
Sources: [[.github/workflows/publish.yml:26-50]](), [[.github/workflows/publish.yml:141-162]](), [[.github/pipelines/esrp-publish.yml:1-18]]()

## ESRP Publishing Pipeline Implementation

The unified publishing pipeline `.github/pipelines/esrp-publish.yml` supports multi-target releases and provides a `dryRun` parameter for validation without actual distribution [[.github/pipelines/esrp-publish.yml:38-41]]().

### Package Targets
The pipeline manages distinct package ecosystems. Python packages are consolidated into core and integration distributions [[.github/pipelines/esrp-publish.yml:68-83]]().

| Ecosystem | Registry | Packages (Consolidated v4.0.0) |
| :--- | :--- | :--- |
| **Python** | PyPI | `agent-governance-toolkit-core`, `agent-governance-toolkit-integrations`, `agent-discovery`, `agent-lightning`, `agent-control-specification` [[.github/pipelines/esrp-publish.yml:73-97]]() |
| **npm** | npmjs.org | `agentmesh-copilot-governance`, `agent-governance-sdk`, `agent-governance-claude-code`, `agent-governance-opencode` [[.github/pipelines/esrp-publish.yml:108-132]]() |
| **NuGet** | NuGet.org | `Microsoft.AgentGovernance` and associated native runtime assets [[.github/pipelines/esrp-publish.yml:191-205]]() |
| **Rust** | crates.io | `agentmesh`, `agentmesh-mcp`, `agent-control-specification-core` [[.github/pipelines/esrp-publish.yml:177-190]]() |

### The EsrpRelease Task
The core of the publishing logic resides in the `EsrpRelease@11` task. It handles the secure transmission of signed artifacts to public registries.

**Figure 2: ESRP Task Configuration Space**
```mermaid
classDiagram
    class EsrpRelease_Task {
        +ContentType: "PyPI" | "NPM" | "NuGet"
        +dryRun: boolean
        +pypiPackages: object[]
        +npmPackages: object[]
        +rustPackages: object[]
    }
    
    class ReleaseManifest {
        +generate_release_manifest.py
        +package_name: string
        +version: string
        +is_dry_run: boolean
    }

    EsrpRelease_Task ..> ReleaseManifest : "Validates against"
```
Sources: [[.github/pipelines/esrp-publish.yml:25-183]](), [[.github/workflows/publish.yml:30-44]]()

## Pre-flight Validation and Security

Before any package is sent to ESRP, AGT enforces strict security and integrity checks:

### 1. Release Tooling Hardening
*   **Hash Pins:** Workflows like `ci.yml` and `sbom.yml` use hash-pinned actions (e.g., `actions/checkout@df4cb1c069e1874edd31b4311f1884172cec0e10`) [[.github/workflows/ci.yml:35]](), [[.github/workflows/sbom.yml:23]]().
*   **Path Filtering:** The CI pipeline uses `dorny/paths-filter` to trigger specific language jobs (Python, .NET, Rust, Go, TypeScript) based on modified files [[.github/workflows/ci.yml:19-34]]().
*   **Workflow Safety:** Permissions are strictly scoped to `contents: read` at the top level, with specific jobs granted `write` permissions only where necessary (e.g., for attestations or packages) [[.github/workflows/publish.yml:22-23]](), [[.github/workflows/publish-containers.yml:41-45]]().

### 2. Artifact Integrity
*   **Sigstore & Provenance:** AGT utilizes `actions/attest-build-provenance` to generate SLSA attestations for all releases, including container images [[.github/workflows/publish-containers.yml:152-159]]() and source archives [[.github/workflows/sbom.yml:56-61]]().
*   **Dependency Review:** The `dependency-review.yml` workflow blocks PRs that introduce moderate or higher severity vulnerabilities and enforces license compliance [[.github/workflows/dependency-review.yml:23-25]]().
*   **CodeQL:** Static analysis is performed on every push to `main` and every PR for Python and JavaScript/TypeScript [[.github/workflows/codeql.yml:3-7]]().

### 3. Native Runtime Artifacts (ACS)
The Agent Control Specification (ACS) requires specialized publishing of native binaries for Node and .NET [[.github/pipelines/esrp-publish.yml:134-160]]().
*   **Node Native:** Builds native `.node` modules for Linux (x64/arm64), Darwin (x64/arm64), and Win32 [[.github/pipelines/esrp-publish.yml:138-160]]().
*   **Dotnet Native:** Packages `libagent_control_specification_core` as native runtime assets for multiple RIDs [[.github/pipelines/esrp-publish.yml:191-205]]().

### 4. Supply Chain Controls
*   **SBOM Generation:** The `sbom.yml` workflow generates SPDX and CycloneDX manifests for all released artifacts using `anchore/sbom-action` [[.github/workflows/sbom.yml:25-40]]().
*   **Scorecard:** The OpenSSF Scorecard workflow monitors the repository for security best practices, requiring read-only permissions for analysis [[.github/workflows/scorecard.yml:9-29]]().
*   **Container Publishing:** Container images for core components (trust-engine, policy-server, etc.) are built with multi-platform support (linux/amd64, linux/arm64) and attested via GitHub [[.github/workflows/publish-containers.yml:136-159]]().

### 5. Policy Validation
*   **Integrity Verification:** The `policy-validation.yml` workflow finds and validates all YAML policy files using the `agent_os.policies.cli validate` command [[.github/workflows/policy-validation.yml:61-74]]().
*   **Testing:** Automated tests ensure policy logic is correct before release [[.github/workflows/policy-validation.yml:76-118]]().

## Package Metadata and Identification
The toolkit uses standardized naming and versioning across its various language SDKs to ensure consistency during the publishing process.

| Code Entity | File Path | Identifier |
| :--- | :--- | :--- |
| VS Code Extension | `agent-governance-typescript/agent-os-vscode/package.json` | `@microsoft/agent-os-vscode` [[agent-governance-typescript/agent-os-vscode/package.json:2]]() |
| Mastra Integration | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json` | `@microsoft/agentmesh-mastra` [[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:2]]() |
| MCP Proxy | `agent-governance-python/agent-mesh/packages/mcp-proxy/package.json` | `@microsoft/agentmesh-mcp-proxy` [[.github/pipelines/esrp-publish.yml:115]]() |

**Figure 3: Code Entity to Package Mapping**
```mermaid
graph LR
    subgraph "Code_Entities"
        VSCode["agent-os-vscode/package.json"]
        Mastra["mastra-agentmesh/package.json"]
        CorePy["agent-governance-toolkit-core"]
    end

    subgraph "Registry_Packages"
        NPM1["@microsoft/agent-os-vscode"]
        NPM2["@microsoft/agentmesh-mastra"]
        PyPI1["agent-governance-toolkit-core"]
    end

    VSCode --> NPM1
    Mastra --> NPM2
    CorePy --> PyPI1
```
Sources: [[agent-governance-typescript/agent-os-vscode/package.json:1-5]](), [[agent-governance-python/agentmesh-integrations/mastra-agentmesh/package.json:1-4]](), [[.github/pipelines/esrp-publish.yml:73-132]]()

Sources: [[.github/workflows/publish.yml:1-162]](), [[.github/pipelines/esrp-publish.yml:1-205]](), [[.github/workflows/publish-containers.yml:1-184]](), [[.github/workflows/sbom.yml:1-78]](), [[.github/workflows/dependency-review.yml:1-51]](), [[.github/workflows/scorecard.yml:1-40]](), [[.github/workflows/policy-validation.yml:1-122]](), [[.github/workflows/ci.yml:1-158]]()

---

# Page: Supply Chain Security: SBOM, CodeQL, and Fuzzing

# Supply Chain Security: SBOM, CodeQL, and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clusterfuzzlite/build.sh](.clusterfuzzlite/build.sh)
- [.cspell-repo-terms.txt](.cspell-repo-terms.txt)
- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/workflows/cflite.yml](.github/workflows/cflite.yml)
- [.github/workflows/supply-chain-check.yml](.github/workflows/supply-chain-check.yml)
- [.github/workflows/weekly-security-audit.yml](.github/workflows/weekly-security-audit.yml)
- [Dockerfile](Dockerfile)
- [agent-governance-python/agent-mesh/tests/test_step_receipt_to_audit_chain.py](agent-governance-python/agent-mesh/tests/test_step_receipt_to_audit_chain.py)
- [agent-governance-python/agent-os/tests/test_policy_sandbox_fields.py](agent-governance-python/agent-os/tests/test_policy_sandbox_fields.py)
- [agent-governance-python/agent-sandbox/pyproject.toml](agent-governance-python/agent-sandbox/pyproject.toml)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/proposals/AZURE-SANDBOX-ISOLATION-DESIGN.md](docs/proposals/AZURE-SANDBOX-ISOLATION-DESIGN.md)
- [docs/proposals/DOCKER-SANDBOX-ISOLATION-DESIGN.md](docs/proposals/DOCKER-SANDBOX-ISOLATION-DESIGN.md)
- [docs/proposals/HYPERLIGHT-SANDBOX-ISOLATION-DESIGN.md](docs/proposals/HYPERLIGHT-SANDBOX-ISOLATION-DESIGN.md)
- [scripts/check_dependency_confusion.py](scripts/check_dependency_confusion.py)
- [scripts/check_dependency_scorecard.py](scripts/check_dependency_scorecard.py)
- [scripts/check_lockfile_integrity.py](scripts/check_lockfile_integrity.py)
- [scripts/docker/dev-entrypoint.sh](scripts/docker/dev-entrypoint.sh)
- [scripts/docker/run-tests.sh](scripts/docker/run-tests.sh)
- [scripts/extract_workflow_shell.py](scripts/extract_workflow_shell.py)
- [scripts/tests/test_check_dependency_scorecard.py](scripts/tests/test_check_dependency_scorecard.py)
- [scripts/tests/test_check_lockfile_integrity.py](scripts/tests/test_check_lockfile_integrity.py)
- [tests/ci/__init__.py](tests/ci/__init__.py)
- [tests/ci/fixtures/workflow.yml](tests/ci/fixtures/workflow.yml)
- [tests/ci/test_extract_workflow_shell.py](tests/ci/test_extract_workflow_shell.py)

</details>



This section details the defense-in-depth strategies employed to secure the Agent Governance Toolkit's supply chain. The toolkit integrates automated Software Bill of Materials (SBOM) generation, continuous static analysis via CodeQL, proactive dependency review, security auditing, and automated fuzzing via ClusterFuzzLite to ensure the robustness of the policy engine and input validation layers.

## SBOM Generation and Attestation

The toolkit ensures transparency and traceability of its components by generating SBOMs in both SPDX and CycloneDX formats during the release process.

### Implementation and Workflow
The SBOM generation is handled by the `SBOM Generation` workflow `[.github/workflows/sbom.yml:4-9]()`. It triggers on every published release or via manual dispatch.

1.  **Generation**: Uses `anchore/sbom-action` to scan the repository root and produce `sbom.spdx.json` (SPDX format) and `sbom.cdx.json` (CycloneDX format) `[.github/workflows/sbom.yml:25-40]()`.
2.  **Attestation**: For official releases, the workflow uses `actions/attest-sbom` to create a cryptographically signed attestation of the SPDX SBOM `[.github/workflows/sbom.yml:41-47]()`. This provides a non-forgeable link between the release artifacts and their composition.
3.  **Provenance**: The workflow also attests to the source provenance by downloading the release archive and signing it `[.github/workflows/sbom.yml:48-61]()`.
4.  **Distribution**: The generated JSON files and attestations are uploaded directly to the GitHub Release assets using the GitHub CLI `[.github/workflows/sbom.yml:68-78]()`.

### Data Flow: Release to Attested SBOM
Title: "SBOM Generation Pipeline"
```mermaid
graph TD
    subgraph "GitHub_Actions:_sbom.yml"
        node_release["Release_Published"] --> node_checkout["Checkout_Code"]
        node_checkout --> node_spdx["anchore/sbom-action_SPDX"]
        node_checkout --> node_cdx["anchore/sbom-action_CycloneDX"]
        node_spdx --> node_attest_sbom["actions/attest-sbom"]
        node_checkout --> node_archive["gh_release_download_archive"]
        node_archive --> node_attest_prov["actions/attest-build-provenance"]
        node_attest_sbom --> node_upload["gh_release_upload"]
        node_attest_prov --> node_upload
        node_cdx --> node_upload
    end
    node_upload --> release_assets[("GitHub_Release_Assets")]
```
**Sources:** `[.github/workflows/sbom.yml:4-78]()`

---

## Dependency Review and Anti-Poisoning

To prevent the introduction of vulnerable or malicious dependencies, the toolkit enforces strict gates on Pull Requests and utilizes specialized scanning logic.

### Dependency Review and Licensing
The toolkit monitors dependency changes via the `Supply Chain Check` workflow `[.github/workflows/supply-chain-check.yml:1-5]()`. It scans manifest formats that declare runtime/build dependencies including `package.json`, `Cargo.toml`, `pyproject.toml`, and `go.mod` `[.github/workflows/supply-chain-check.yml:7-25]()`.

### Dependency Confusion Prevention
The toolkit maintains a strict security posture against dependency confusion. The `Weekly Security Audit` workflow runs a `dependency-confusion-check` job `[.github/workflows/weekly-security-audit.yml:13-14]()`. This job executes `scripts/check_dependency_confusion.py` with the `--strict` flag against all source files `[.github/workflows/weekly-security-audit.yml:27-39]()`. 

The `scripts/check_dependency_confusion.py` script contains a `REGISTERED_PACKAGES` allowlist `[scripts/check_dependency_confusion.py:34-150]()` to detect unregistered PyPI package names in `pip install` commands.

### Automated Supply Chain Checks
The `Supply Chain Check` workflow `[.github/workflows/supply-chain-check.yml:1-2]()` acts as a trip-wire. It refuses to let a PR modify both supply-chain scanner code (e.g., `scripts/check_release_age.py` `[.github/workflows/supply-chain-check.yml:27-27]()`) and dependency manifests (e.g., `pyproject.toml`, `package.json` `[.github/workflows/supply-chain-check.yml:12-23]()`) in the same change `[.github/workflows/supply-chain-check.yml:47-75]()`.

Key checks include:
*   **Version Pinning**: All `package.json` files must use exact versions; `^` or `~` ranges are prohibited `[.github/workflows/supply-chain-check.yml:100-128]()`.
*   **Release Age**: A 7-day cooling-off period is enforced for newly pinned versions via `scripts/check_release_age.py` `[.github/workflows/supply-chain-check.yml:147-164]()`.
*   **Lockfile Presence**: The workflow ensures that directories with dependencies also contain a corresponding lockfile (e.g., `package-lock.json`) `[.github/workflows/supply-chain-check.yml:133-144]()`.

**Sources:** `[scripts/check_dependency_confusion.py:34-150]()`, `[.github/workflows/weekly-security-audit.yml:13-53]()`, `[.github/workflows/supply-chain-check.yml:1-164]()`

---

## Static Analysis and Weekly Security Audits

The toolkit employs continuous static analysis and scheduled security audits to identify complex vulnerabilities.

### CodeQL Analysis
Deep semantic analysis is performed for Python and JavaScript/TypeScript codebases via the `CodeQL` workflow `[.github/workflows/codeql.yml:1-3]()`. This analysis runs on every push to `main`, all pull requests, and on a weekly schedule `[.github/workflows/codeql.yml:4-13]()`. The workflow uses `github/codeql-action/init` and `github/codeql-action/analyze` to detect common vulnerabilities `[.github/workflows/codeql.yml:36-42]()`.

### Weekly Security Audit
The `Weekly Security Audit` workflow `[.github/workflows/weekly-security-audit.yml:1-5]()` runs every Monday:
*   **Security Skills Scan**: Runs `scripts/security_scan.py` to audit for high-severity violations `[.github/workflows/weekly-security-audit.yml:67-73]()`.
*   **Weak Cryptography Check**: Scans for insecure hashing like `hashlib.md5` or `hashlib.sha1` in production Python code `[.github/workflows/weekly-security-audit.yml:98-113]()`.
*   **Serialization Check**: Detects unsafe `pickle.load` usage `[.github/workflows/weekly-security-audit.yml:115-128]()`.
*   **Workflow Security (MSRC-111178)**: Ensures `pull_request_target` workflows never checkout untrusted HEAD refs `[.github/workflows/weekly-security-audit.yml:132-156]()`. This checks for unsafe `ref:.*head\.sha` patterns `[.github/workflows/weekly-security-audit.yml:144-145]()`.
*   **Expression Injection**: Scans for unsafe interpolation of `github.event` data into `run:` blocks `[.github/workflows/weekly-security-audit.yml:175-195]()`.

### OpenSSF Scorecard
The project maintains high supply chain standards verified by the `OpenSSF Scorecard` workflow `[.github/workflows/scorecard.yml:1-7]()`. This analyzes the repository for security best practices and publishes results to the GitHub Security tab `[.github/workflows/scorecard.yml:25-40]()`.

**Sources:** `[.github/workflows/codeql.yml:1-45]()`, `[.github/workflows/weekly-security-audit.yml:1-195]()`, `[.github/workflows/scorecard.yml:1-40]()`

---

## Fuzzing with ClusterFuzzLite

The toolkit utilizes ClusterFuzzLite for continuous fuzzing, providing malformed data to critical functions to find crashes or logic errors.

### Fuzz Targets and CI Integration
Fuzzing is integrated via the `ClusterFuzzLite` workflow `[.github/workflows/cflite.yml:1-2]()`. The build environment uses `Dockerfile` which pins the base image via digest for reproducibility `[Dockerfile:6-6]()` and installs necessary dependencies including the `opa` CLI for policy evaluation `[Dockerfile:35-40]()`.

The fuzzing build script `[.clusterfuzzlite/build.sh:1-2]()` installs internal governance packages like `agent-os`, `agent-mesh`, and `agent-compliance` `[.clusterfuzzlite/build.sh:16-23]()` before compiling harnesses using `atheris` `[.clusterfuzzlite/build.sh:24-29]()`.

Title: "Fuzzing Targets and Code Association"
```mermaid
graph LR
    subgraph "Natural_Language_Target"
        T1["Policy_YAML_Fuzzing"]
        T2["Input_Validation_Fuzzing"]
        T3["Condition_Evaluation_Fuzzing"]
    end

    subgraph "Code_Entity_Space"
        E1["agent_os.policies.cli:validate"]
        E2["agent_compliance.supply_chain:SupplyChainGuard"]
        E3["agent_os.mcp_auth_enforcement:McpAuthPolicy.check"]
    end

    subgraph "Fuzz_Harnesses"
        H1["fuzz_policy_yaml.py"]
        H2["fuzz_input_validation.py"]
        H3["fuzz_condition_eval.py"]
    end

    T1 --> H1 --> E1
    T2 --> H2 --> E2
    T3 --> H3 --> E3
```

### CI Enforcement
Policy integrity is further guarded by the `Policy Validation` workflow `[.github/workflows/policy-validation.yml:1-8]()`. It automatically finds and validates policy files using the `agent_os.policies.cli` `[.github/workflows/policy-validation.yml:61-72]()` and runs specialized policy tests `[.github/workflows/policy-validation.yml:114-117]()`.

**Sources:** `[Dockerfile:1-40]()`, `[.clusterfuzzlite/build.sh:1-30]()`, `[.github/workflows/cflite.yml:1-82]()`, `[.github/workflows/policy-validation.yml:1-122]()`

---

## Security-Sensitive Path Ownership

The project utilizes `CODEOWNERS` to enforce mandatory human review for paths that impact the security posture of the toolkit.

### CODEOWNERS Mapping
Title: "Security-Sensitive Path Ownership"
```mermaid
graph LR
    subgraph "Security_Sensitive_Logic"
        node_sandbox["Sandbox_Isolation"] --- path_sandbox["agent-governance-python/agent-sandbox/**"]
        node_trust["Trust_Handshake"] --- path_trust["agent-governance-python/agent-mesh/**"]
        node_policy["Policy_Engine"] --- path_policy["policy-engine/**"]
    end
    
    subgraph "Enforcement"
        path_sandbox --> node_owner["@maintainers"]
        path_trust --> node_owner
        path_policy --> node_owner
        node_owner --> gate["Maintainer_Review_Gate"]
    end
```

### Security-Sensitive Paths
The `CI` workflow uses `paths-filter` to detect changes in these sensitive areas and trigger appropriate security jobs `[.github/workflows/ci.yml:36-38]()`:
*   **Policy Engine**: `policy-engine/**` `[.github/workflows/ci.yml:41-41]()`.
*   **Agent OS**: `agent-governance-python/agent-os/**` `[.github/workflows/ci.yml:43-43]()`.
*   **Agent Mesh**: `agent-governance-python/agent-mesh/**` `[.github/workflows/ci.yml:44-44]()`.
*   **Sandbox**: `agent-governance-python/agent-sandbox/**` `[.github/workflows/ci.yml:55-55]()`. This includes `SandboxProvider` implementations like `DockerSandboxProvider` and `HyperLightSandboxProvider` `[agent-governance-python/agent-sandbox/src/agent_sandbox/__init__.py:9-15]()`.
*   **Workflows**: `.github/workflows/**` `[.github/workflows/ci.yml:78-78]()`.

**Sources:** `[agent-governance-python/agent-sandbox/src/agent_sandbox/__init__.py:9-15]()`, `[.github/workflows/ci.yml:19-94]()`

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clusterfuzzlite/build.sh](.clusterfuzzlite/build.sh)
- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/workflows/cflite.yml](.github/workflows/cflite.yml)
- [Dockerfile](Dockerfile)
- [agent-governance-python/agentmesh-integrations/openshell-skill/README.md](agent-governance-python/agentmesh-integrations/openshell-skill/README.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/compliance/nist-rfi-2026-00206.md](docs/compliance/nist-rfi-2026-00206.md)
- [docs/deployment/README.md](docs/deployment/README.md)
- [docs/deployment/azure-foundry-agent-service.md](docs/deployment/azure-foundry-agent-service.md)
- [docs/deployment/openclaw-sidecar.md](docs/deployment/openclaw-sidecar.md)
- [docs/integrations/openshell.md](docs/integrations/openshell.md)
- [docs/tutorials/34-maf-integration.md](docs/tutorials/34-maf-integration.md)
- [examples/openshell-governed/README.md](examples/openshell-governed/README.md)
- [examples/openshell-governed/demo.py](examples/openshell-governed/demo.py)
- [examples/openshell-governed/policies/sandbox-policy.yaml](examples/openshell-governed/policies/sandbox-policy.yaml)
- [scripts/docker/dev-entrypoint.sh](scripts/docker/dev-entrypoint.sh)
- [scripts/docker/run-tests.sh](scripts/docker/run-tests.sh)

</details>



This page provides a high-level overview of the deployment strategies for the Agent Governance Toolkit. The toolkit is designed to be flexible, supporting cloud-native orchestrators, serverless environments, and managed AI services. It can be deployed as a standalone sidecar to intercept traffic or as in-process middleware for deeper integration.

## Deployment Patterns

The toolkit supports three primary architectural patterns for production deployment [docs/deployment/README.md:48-72]().

| Pattern | Implementation | Use Case |
| :--- | :--- | :--- |
| **Sidecar** | Kubernetes Pod / Container Group | Intercepting tool calls and API traffic for existing agents (e.g., OpenClaw) without code changes [docs/deployment/openclaw-sidecar.md:3-3](). |
| **Middleware** | In-process Library Integration | Native integration with frameworks like Azure AI Foundry or Microsoft Agent Framework (MAF) [docs/tutorials/34-maf-integration.md:113-149](). |
| **Serverless** | Azure Container Apps / AWS Fargate | Scale-to-zero scenarios and simpler operational overhead [docs/deployment/README.md:83-87](). |

### Architecture Mapping: Natural Language to Code Entities

The following diagram maps high-level deployment concepts to the specific code entities and services that implement them.

**Deployment Entity Mapping**
```mermaid
graph TD
    subgraph "Deployment_Scenarios"
        AKS_Sidecar["AKS Sidecar"] --> agentmesh_platform["agentmesh-platform"]
        Foundry_Service["Azure AI Foundry Agent Service"] --> maf_adapter["maf_adapter.py"]
        OpenClaw_Governed["OpenClaw Governed"] --> Governance_Sidecar["Governance Sidecar"]
    end

    subgraph "Code_Entities"
        agentmesh_platform --> AuditLogger["agentmesh.AuditLogger"]
        maf_adapter --> GovernancePolicyMiddleware["GovernancePolicyMiddleware"]
        Governance_Sidecar --> Sidecar_API["FastAPI Sidecar API"]
    end

    subgraph "Infrastructure"
        AuditLogger --> SignedAuditEntry["SignedAuditEntry"]
        GovernancePolicyMiddleware --> PolicyDocument["PolicyDocument"]
        Sidecar_API --> Uvicorn["Uvicorn Server"]
    end
```
Sources: [docs/deployment/README.md:20-43](), [docs/deployment/openclaw-sidecar.md:43-66](), [docs/tutorials/34-maf-integration.md:20-22](), [docs/tutorials/34-maf-integration.md:119-123]()

---

## Azure Deployment Options

The toolkit is optimized for the Azure ecosystem, leveraging Managed Identities and Azure Monitor for secure, observable operations.

### 1. Azure Kubernetes Service (AKS)
This is the recommended path for enterprise production workloads. Governance is typically deployed as a **Sidecar** container within the same Pod as the AI Agent. This allows the governance layer to intercept traffic to enforce policies before they reach external APIs [docs/deployment/openclaw-sidecar.md:43-66]().
*   **Best For:** Multi-agent systems, high availability, and full infrastructure control [docs/deployment/README.md:78-81]().
*   **Audit Logging:** Supports tamper-evident logs via `AuditTrailMiddleware` [docs/tutorials/34-maf-integration.md:122-122]() or the `agentmesh` audit chain.
*   For details, see [Azure Deployment (AKS, Container Apps, Foundry)](#14.1).

### 2. Azure AI Foundry Agent Service
Integrates directly into the Microsoft Agent Framework (MAF) as in-process middleware. It provides governance layers to protect agents within the Foundry ecosystem [docs/tutorials/34-maf-integration.md:24-35]().
*   **Best For:** Teams already using Azure AI Foundry who want zero-sidecar overhead [docs/deployment/README.md:88-92]().
*   **Components:** Includes `GovernancePolicyMiddleware`, `CapabilityGuardMiddleware`, and `AuditTrailMiddleware` [docs/tutorials/34-maf-integration.md:119-123]().
*   For details, see [Azure Deployment (AKS, Container Apps, Foundry)](#14.1).

### 3. Azure Container Apps (ACA)
A serverless approach that supports "scale-to-zero." The toolkit can run as an init container or a sidecar within a Container App environment [docs/deployment/README.md:20-20]().
*   **Best For:** Rapid prototyping and unpredictable workloads [docs/deployment/README.md:83-87]().
*   For details, see [Azure Deployment (AKS, Container Apps, Foundry)](#14.1).

**Cloud Service Interaction**
```mermaid
graph LR
    AI_Agent["AI Agent"] -- "Tool Call" --> Sidecar_Execute["/api/v1/execute"]
    Sidecar_Execute -- "Check Policy" --> GovernancePolicyMiddleware["GovernancePolicyMiddleware"]
    GovernancePolicyMiddleware -- "Log" --> AuditTrailMiddleware["AuditTrailMiddleware"]
    
    subgraph "Azure_Resources"
        GovernancePolicyMiddleware -.-> Azure_Key_Vault["Azure Key Vault"]
        AuditTrailMiddleware -.-> Azure_Monitor["Azure Monitor"]
    end
```
Sources: [docs/deployment/openclaw-sidecar.md:89-101](), [docs/tutorials/34-maf-integration.md:119-130](), [docs/deployment/README.md:67-70]()

---

## Specialized Runtimes

### OpenClaw Sidecar
The toolkit provides a specific configuration for securing **OpenClaw** autonomous agents. The governance sidecar acts as a critical guardrail, enforcing prompt injection detection and governed execution via a dedicated sidecar API [docs/deployment/openclaw-sidecar.md:29-37]().
*   **Deployment:** Usually via Docker Compose for local testing or AKS for production [docs/deployment/openclaw-sidecar.md:79-100]().
*   **Integration:** Requires explicit calls from the agent orchestration layer to the sidecar's `/api/v1/execute` and `/api/v1/detect/injection` endpoints [docs/deployment/openclaw-sidecar.md:103-107]().

### NVIDIA OpenShell Integration
Deploy the toolkit alongside **NVIDIA OpenShell** sandboxes. While OpenShell provides runtime isolation (filesystem, network, syscalls), the toolkit provides identity, trust scoring, and policy decisions [docs/integrations/openshell.md:3-5]().
*   **Interaction:** Governance decides *who can* act via `GovernanceSkill` [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py:21-25](); OpenShell enforces *where* they can act [docs/integrations/openshell.md:152-159]().

---

## CI/CD and Containerization

The toolkit provides standardized `Dockerfile` and `docker-compose.yml` configurations to ensure consistent environments across dev, test, and production [Dockerfile:1-132]().

*   **Multi-Stage Builds:** The `Dockerfile` uses stages to separate base dependencies, development tools, and testing environments [Dockerfile:6-129]().
*   **Native SDKs:** The build process includes compiling the Rust-based Agent Control Specification (ACS) Python SDK using `maturin` [Dockerfile:98-113]().
*   **Local Development:** `docker-compose.yml` defines `dev`, `test`, and `dashboard` services, ensuring proper UID/GID mapping for host volumes [docker-compose.yml:1-55]().
*   **Fuzzing:** Supply chain security is maintained through weekly batch fuzzing via `ClusterFuzzLite` [.github/workflows/cflite.yml:26-27](), with custom build scripts for the Python governance packages [.clusterfuzzlite/build.sh:16-24]().

---

## Infrastructure and Configuration

### Kubernetes & Helm
Production deployments use Helm to manage the lifecycle of the AgentMesh components.
*   **Images:** Sidecar images are built using `Dockerfile.sidecar` (found in `agent-os/`) and pushed to private registries [docs/deployment/openclaw-sidecar.md:160-168]().
*   **Policies:** Policies are typically loaded from a `ConfigMap` and mounted to the sidecar [docs/deployment/openclaw-sidecar.md:170-179]().
*   For details, see [Kubernetes and Helm Configuration](#14.2).

### Local Development
For local testing, a `docker-compose.yml` is provided for the OpenClaw sidecar, defining the `governance-sidecar` service with built-in health checks [docs/deployment/openclaw-sidecar.md:128-150]().

---

## Related Pages
- [Azure Deployment (AKS, Container Apps, Foundry)](#14.1) — Detailed Azure implementation guides.
- [Kubernetes and Helm Configuration](#14.2) — Helm chart values and operator setup.

Sources: [docs/deployment/README.md:1-92](), [docs/deployment/openclaw-sidecar.md:1-183](), [docs/integrations/openshell.md:1-174](), [docs/tutorials/34-maf-integration.md:1-215](), [Dockerfile:1-132](), [docker-compose.yml:1-55](), [.clusterfuzzlite/build.sh:1-30]()

---

# Page: Azure Deployment (AKS, Container Apps, Foundry)

# Azure Deployment (AKS, Container Apps, Foundry)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-mesh/services/api/src/services/audit.ts](agent-governance-python/agent-mesh/services/api/src/services/audit.ts)
- [agent-governance-python/agent-os/modules/nexus/client.py](agent-governance-python/agent-os/modules/nexus/client.py)
- [agent-governance-python/agent-os/modules/nexus/escrow.py](agent-governance-python/agent-os/modules/nexus/escrow.py)
- [agent-governance-python/agent-os/tests/test_detection_module_wiring.py](agent-governance-python/agent-os/tests/test_detection_module_wiring.py)
- [agent-governance-python/agent-sandbox/README.md](agent-governance-python/agent-sandbox/README.md)
- [agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox](agent-governance-python/agent-sandbox/docker/Dockerfile.sandbox)
- [agent-governance-python/agent-sandbox/docker/agt-deny-shim.py](agent-governance-python/agent-sandbox/docker/agt-deny-shim.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/code_scanner.py](agent-governance-python/agent-sandbox/src/agent_sandbox/code_scanner.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/state.py](agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/state.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/__init__.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/__init__.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/provider.py)
- [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py](agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py)
- [agent-governance-python/agent-sandbox/tests/test_azure_sandbox.py](agent-governance-python/agent-sandbox/tests/test_azure_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_azure_sandbox_integration.py](agent-governance-python/agent-sandbox/tests/test_azure_sandbox_integration.py)
- [agent-governance-python/agent-sandbox/tests/test_code_scanner.py](agent-governance-python/agent-sandbox/tests/test_code_scanner.py)
- [agent-governance-python/agent-sandbox/tests/test_deny_shim.py](agent-governance-python/agent-sandbox/tests/test_deny_shim.py)
- [agent-governance-python/agent-sandbox/tests/test_docker_sandbox.py](agent-governance-python/agent-sandbox/tests/test_docker_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_hyperlight_integration.py](agent-governance-python/agent-sandbox/tests/test_hyperlight_integration.py)
- [agent-governance-python/agent-sandbox/tests/test_hyperlight_sandbox.py](agent-governance-python/agent-sandbox/tests/test_hyperlight_sandbox.py)
- [agent-governance-python/agent-sandbox/tests/test_ring_enforcement_wiring.py](agent-governance-python/agent-sandbox/tests/test_ring_enforcement_wiring.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/README.md](agent-governance-python/agentmesh-integrations/openshell-skill/README.md)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/__init__.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/cli.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/skill.py)
- [agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py](agent-governance-python/agentmesh-integrations/openshell-skill/tests/test_skill.py)
- [docs/compliance/nist-rfi-2026-00206.md](docs/compliance/nist-rfi-2026-00206.md)
- [docs/deployment/README.md](docs/deployment/README.md)
- [docs/deployment/azure-foundry-agent-service.md](docs/deployment/azure-foundry-agent-service.md)
- [docs/deployment/openclaw-sidecar.md](docs/deployment/openclaw-sidecar.md)
- [docs/integrations/openshell.md](docs/integrations/openshell.md)
- [docs/proposals/azure-aca-sandbox.md](docs/proposals/azure-aca-sandbox.md)
- [docs/tutorials/34-maf-integration.md](docs/tutorials/34-maf-integration.md)
- [examples/openshell-governed/README.md](examples/openshell-governed/README.md)
- [examples/openshell-governed/demo.py](examples/openshell-governed/demo.py)
- [examples/openshell-governed/policies/sandbox-policy.yaml](examples/openshell-governed/policies/sandbox-policy.yaml)

</details>



This page provides technical guidance for deploying the Agent Governance Toolkit across three primary Azure patterns. The toolkit is designed to be cloud-native, supporting sidecar architectures for high-control environments, serverless containers for rapid scaling, and in-process middleware for managed AI services [docs/deployment/README.md:1-20]().

## Architecture Patterns Overview

The toolkit supports three distinct integration styles on Azure, allowing developers to balance operational overhead against governance isolation [docs/deployment/README.md:46-72]().

### Azure Deployment Topology
```mermaid
graph TD
    subgraph "Azure_Cloud"
        subgraph "Managed_Infrastructure"
            AKV["Azure Key Vault (Secrets/DIDs)"]
            AM["Azure Monitor (Otel/Metrics)"]
            MI["Managed Identity"]
        end

        subgraph "AKS_(High_Control)"
            subgraph "Pod_[openclaw-governed]"
                AgentApp["OpenClaw Container"]
                GovSidecar["Governance Sidecar [agentmesh.server.sidecar]"]
                AgentApp <--> GovSidecar
            end
        end

        subgraph "Container_Apps_(Serverless)"
            subgraph "Container_Group"
                CAA_Agent["Agent Container"]
                CAA_Gov["Governance Sidecar [agentmesh.server.sidecar]"]
                CAA_Agent <--> CAA_Gov
            end
        end

        subgraph "AI_Foundry_(Managed)"
            subgraph "Agent_Service"
                subgraph "In-Process_[maf_adapter]"
                    MAF["Microsoft Agent Framework"]
                    GovMW["GovernancePolicyMiddleware"]
                    MAF --- GovMW
                end
            end
        end
    end

    GovSidecar --> AKV
    GovSidecar --> AM
    GovMW --> AM
    CAA_Gov --> AKV
```
Sources: [docs/deployment/README.md:48-72](), [docs/deployment/openclaw-sidecar.md:42-67](), [docs/tutorials/34-maf-integration.md:38-61]()

---

## 1. Azure AI Foundry Agent Service (In-Process)

For teams using Azure AI Foundry, governance is implemented as a series of middleware layers within the Microsoft Agent Framework (MAF). This pattern eliminates sidecar latency and simplifies the operational model by running the governance logic in-process [docs/deployment/README.md:88-92]().

### Implementation Details
The integration utilizes the `maf_adapter.py` which provides middleware layers that plug directly into MAF's pipeline [docs/tutorials/34-maf-integration.md:118-130]().

| Middleware | Role | Logic Reference |
|:---|:---|:---|
| `GovernancePolicyMiddleware` | Enforces declarative policies (tokens, rate limits, patterns). | [docs/tutorials/34-maf-integration.md:126-126]() |
| `CapabilityGuardMiddleware` | Tool-level allow/deny lists and capability sandboxing. | [docs/tutorials/34-maf-integration.md:127-129]() |
| `AuditTrailMiddleware` | Tamper-proof audit logging of every agent action. | [docs/tutorials/34-maf-integration.md:130-130]() |
| `RogueDetectionMiddleware` | Behavioral anomaly detection with risk thresholds. | [docs/deployment/azure-foundry-agent-service.md:149-153]() |

### Data Flow: Foundry Integration
The following diagram illustrates how the governance middleware intercepts requests within the `AgentKernel` pipeline [docs/tutorials/34-maf-integration.md:38-61]().

```mermaid
sequenceDiagram
    participant U as "User Message"
    participant MAF as "AgentKernel"
    participant AL as "AuditTrailMiddleware"
    participant GP as "GovernancePolicyMiddleware"
    participant CG as "CapabilityGuardMiddleware"
    participant LLM as "LLM + Tool Logic"

    U->>MAF: invoke(text)
    MAF->>AL: process_request()
    AL->>GP: process_request()
    Note over GP: Check rules/PII
    GP->>CG: process_request()
    Note over CG: Check allowed_tools
    CG->>LLM: execute()
    LLM-->>MAF: Response
    MAF-->>U: Final Content
```
Sources: [docs/tutorials/34-maf-integration.md:38-61](), [docs/tutorials/34-maf-integration.md:132-146]()

---

## 2. Azure Kubernetes Service (AKS) Sidecar

The AKS deployment pattern utilizes a sidecar container to provide a "governance-as-a-service" boundary. This is recommended for multi-agent systems requiring strict isolation [docs/deployment/README.md:78-82]().

### Configuration Components
- **Identity:** Uses Azure Managed Identity to retrieve agent DIDs and private keys.
- **Communication:** The agent application (e.g., OpenClaw) communicates with the sidecar over `localhost:8081` via HTTP [docs/deployment/openclaw-sidecar.md:59-60]().
- **Deployment:** Managed via standard Kubernetes Deployment manifests with two containers in one pod [docs/deployment/openclaw-sidecar.md:183-185]().
- **Storage:** Policies load from a Kubernetes `ConfigMap` [docs/deployment/openclaw-sidecar.md:170-179]().

### Sidecar API Endpoints
The sidecar exposes the following endpoints for the agent to call [docs/deployment/openclaw-sidecar.md:88-101]():

| Endpoint | Purpose |
|:---|:---|
| `/health` | Kubernetes liveness/readiness probe. |
| `/api/v1/detect/injection` | Scans inputs for prompt injection before they reach the agent. |
| `/api/v1/execute` | Governed execution of tool calls against policy. |
| `/api/v1/metrics` | Latency, violation counts, and check counts. |

### Code-to-Entity Mapping: AKS Sidecar
This diagram bridges the deployment components to specific server entrypoints and core classes [docs/deployment/openclaw-sidecar.md:42-63]().

```mermaid
graph LR
    subgraph "Kubernetes_Pod_[openclaw-governed]"
        AgentApp["OpenClaw Container [localhost:8080]"]
        subgraph "Sidecar_Container_[localhost:8081]"
            Server["FastAPI Server [Dockerfile.sidecar]"]
            Skill["GovernanceSkill"]
            Audit["AuditLogger [agentmesh-platform]"]
        end
    end
    
    AgentApp -- "POST /api/v1/execute" --> Server
    Server -- "evaluate()" --> Skill
    Skill -- "log()" --> Audit
```
Sources: [docs/deployment/openclaw-sidecar.md:42-63](), [docs/deployment/openclaw-sidecar.md:163-168](), [docs/deployment/openclaw-sidecar.md:92-97]()

---

## 3. Azure Container Apps (Serverless)

Azure Container Apps (ACA) is ideal for scale-to-zero scenarios and serverless container workloads [docs/deployment/README.md:83-87]().

### ACA Sandbox Provider
The toolkit provides a specialized `ACASandboxProvider` that maps agent sessions to Azure Container Apps sandboxes within a sandbox group [agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py:1-20]().

- **Lifecycle:** Each session creation provisions a sandbox via `SandboxGroupClient` [agent-governance-python/agent-sandbox/README.md:60-64]().
- **Network Isolation:** Policies are enforced via egress policies, applying a default-deny action unless explicitly allowed [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:182-183]().
- **Resource Constraints:** `memory_mb` and `cpu_limit` from `SandboxConfig` are forwarded to the Azure data plane [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:78-80]().

### Code Entity Mapping: ACA Deployment
```mermaid
graph TD
    subgraph "Azure_Container_App"
        subgraph "Container_Group"
            Agent["Agent Process"]
            Sidecar["Governance Sidecar"]
        end
        
        subgraph "agent_sandbox"
            ACA_Provider["ACASandboxProvider"]
            S_Config["SandboxConfig"]
        end
        
        subgraph "azure_containerapps_sandbox"
            GroupClient["SandboxGroupClient"]
            SandboxClient["SandboxClient"]
        end
    end
    
    Agent -- "execute_code" --> ACA_Provider
    ACA_Provider -- "docker_config_from_policy" --> S_Config
    ACA_Provider -- "create_session" --> GroupClient
    GroupClient -- "result" --> SandboxClient
```
Sources: [docs/deployment/README.md:58-64](), [agent-governance-python/agent-sandbox/src/agent_sandbox/sandbox_provider.py:64-91](), [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:144-146]()

---

## 4. Shared Azure Infrastructure Integration

Regardless of the compute choice, the toolkit integrates with standard Azure platform services to ensure enterprise-grade security and observability.

### Managed Identity and Security
The toolkit leverages Azure Managed Identity for authenticating to cloud data planes. All resource names are validated against strict regex (e.g., `_DOCKER_NAME_RE`) to prevent injection into ARM or data-plane URLs [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:121-137]().

### Monitoring and Metrics
The sidecar and middleware layers expose governance metrics (violations, latency, trust scores) which can be ingested by Azure Monitor or Prometheus [docs/deployment/openclaw-sidecar.md:38-39]().

Sources: [docs/deployment/README.md:66-72](), [docs/deployment/openclaw-sidecar.md:30-40](), [agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py:121-137]()

---

# Page: Kubernetes and Helm Configuration

# Kubernetes and Helm Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clusterfuzzlite/build.sh](.clusterfuzzlite/build.sh)
- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/workflows/cflite.yml](.github/workflows/cflite.yml)
- [Dockerfile](Dockerfile)
- [agent-governance-python/agent-mesh/README.md](agent-governance-python/agent-mesh/README.md)
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py](agent-governance-python/agent-mesh/src/agentmesh/cli/main.py)
- [agent-governance-python/agent-os/README.md](agent-governance-python/agent-os/README.md)
- [agent-governance-python/agent-sre/README.md](agent-governance-python/agent-sre/README.md)
- [agent-governance-python/agent-sre/docs/integration-guide.md](agent-governance-python/agent-sre/docs/integration-guide.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/packages/agent-compliance.md](docs/packages/agent-compliance.md)
- [docs/packages/agent-hypervisor.md](docs/packages/agent-hypervisor.md)
- [docs/packages/agent-mesh.md](docs/packages/agent-mesh.md)
- [docs/packages/agent-os-vscode.md](docs/packages/agent-os-vscode.md)
- [docs/packages/agent-os.md](docs/packages/agent-os.md)
- [docs/packages/agent-sre.md](docs/packages/agent-sre.md)
- [scripts/docker/dev-entrypoint.sh](scripts/docker/dev-entrypoint.sh)
- [scripts/docker/run-tests.sh](scripts/docker/run-tests.sh)

</details>



This page details the Kubernetes and container-based deployment infrastructure for the Agent Governance Toolkit. It covers the configuration for the AgentMesh sidecar, the `agent-sre` observability stack, the specialized GitHub Actions governance gate, and the Docker-based development environments.

---

## AgentMesh Helm and Kubernetes Configuration

The AgentMesh components leverage Kubernetes primitives to ensure zero-trust security, workload identity, and hardened execution environments. The toolkit provides a specialized governance sidecar for seamless integration into existing agent pods.

### Governance Sidecar Deployment
The governance sidecar is a unified container providing policy enforcement and trust verification alongside agent containers. It is designed to be lightweight and exposes a REST API for local tool-call validation.

Key configuration for the sidecar includes:
- **Port Mapping**: The sidecar typically listens on port `8081` (configurable via `AGT_PORT`).
- **Policy Volume**: Policies are mounted into `/etc/agt/policies` (configurable via `AGT_POLICY_DIR`).
- **Signal Handling**: Uses `tini` as the entrypoint for proper signal handling in Kubernetes.
- **Health Checks**: Includes a `HEALTHCHECK` targeting the `/health` endpoint.

### Hardened Pod Security Contexts
The toolkit emphasizes security-first configuration in Kubernetes manifests. A standard governed agent pod follows these security best practices:

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Non-Root Execution** | `useradd --uid 1000 dev` | Prevents privilege escalation within the container [Dockerfile:121-124](). |
| **Reproducibility** | Digest Pinning | Base images are pinned via SHA256 digests [Dockerfile:6](). |
| **Package Hardening** | Hash Verification | OPA CLI and dependencies are verified via checksums [Dockerfile:38-39](). |
| **User Isolation** | `user` in Compose | Matches host UID/GID to prevent root-owned file leaks [docker-compose.yml:13-13](). |

### Kubernetes Deployment Mapping
This diagram bridges the conceptual Kubernetes deployment to the specific code entities and files that manage them.

```mermaid
graph TD
    subgraph "Kubernetes_Pod"
        AC["Agent Container"]
        SC["Governance Sidecar"]
    end

    subgraph "Code_Entity_Space"
        SC -->|"implements"| SM["agentmesh.cli.main"]
        SC -->|"configures"| DF["Dockerfile"]
        AC -->|"governed_by"| GG["agent_compliance.scanner"]
    end

    subgraph "File_System"
        DF --- F1["Dockerfile"]
        SM --- F2["agent-governance-python/agent-mesh/src/agentmesh/cli/main.py"]
        GG --- F3["agent-governance-python/agent-compliance/src/agent_compliance/scanner.py"]
    end

    classDef code font-family:monospace;
    SM:::code
    GG:::code
    F1:::code
    F2:::code
    F3:::code
```

**Sources:**
- [Dockerfile:6-124]()
- [docker-compose.yml:13-13]()
- [agent-governance-python/agent-mesh/src/agentmesh/cli/main.py:1-20]()
- [agent-governance-python/agent-compliance/src/agent_compliance/scanner.py:1-50]()

---

## Agent SRE Observability Stack

The `agent-sre` package provides the reliability layer for Kubernetes deployments, integrating with Prometheus and Grafana via OpenTelemetry [agent-governance-python/agent-sre/README.md:101-107]().

### Prometheus and Grafana Integration
Agent SRE traces are exported using the `OTelExporter` to a standard OTel collector, which then feeds into Prometheus and Grafana [agent-governance-python/agent-sre/docs/integration-guide.md:63-69]().
- **Metrics**: Captures agent-specific attributes like `agent.trust_score`, `agent.decision`, and `agent.policy_result` [agent-governance-python/agent-sre/docs/integration-guide.md:69]().
- **SLO Monitoring**: The `SLO` engine tracks Service Level Indicators (SLIs) such as `TaskSuccessRate` and `PolicyCompliance` [agent-governance-python/agent-sre/docs/integration-guide.md:8-14]().
- **Alerting**: Integrates with Sentry for capturing SLO breaches and incidents [agent-governance-python/agent-sre/docs/integration-guide.md:135-160]().

### SRE Operator Logic
The SRE logic coordinates reliability patterns across the cluster:
- **Circuit Breakers**: Automatically trips when error budgets are exhausted [agent-governance-python/agent-sre/README.md:95-97]().
- **Chaos Injection**: Uses fault templates (e.g., `tool_timeout`, `llm_latency`) to validate resilience in the cluster [agent-governance-python/agent-sre/README.md:94]().

**Sources:**
- [agent-governance-python/agent-sre/README.md:84-129]()
- [agent-governance-python/agent-sre/docs/integration-guide.md:1-192]()

---

## Docker Compose and Development Environment

The toolkit uses a comprehensive `Dockerfile` and `docker-compose.yml` to maintain parity between development, testing, and production.

### Multi-Stage Dockerfile
The main `Dockerfile` uses a multi-stage build:
1.  **Base**: Installs system dependencies like `nodejs`, `python`, and the `opa` CLI [Dockerfile:6-40]().
2.  **Dev**: Performs editable installs of monorepo packages (e.g., `agent-os`, `agent-mesh`, `agent-sre`) [Dockerfile:42-97]().
3.  **Native Build**: Compiles the `agent_control_specification` Python SDK using Rust and `maturin` [Dockerfile:98-113]().
4.  **Test**: Sets the entrypoint to `pytest` [Dockerfile:129-131]().

### Local Orchestration
The `docker-compose.yml` defines three primary services:
- **dev**: Persistent environment with bind-mounted workspace [docker-compose.yml:2-17]().
- **test**: Runs the full suite of package tests across 11 packages using `scripts/docker/run-tests.sh` [docker-compose.yml:19-30](); [scripts/docker/run-tests.sh:6-18]().
- **dashboard**: Launches the Agent Hypervisor visualization dashboard using Streamlit [docker-compose.yml:31-52]().

### Supply Chain and Fuzzing
The container environment also supports security fuzzing. The `.clusterfuzzlite/build.sh` script prepares the environment for `atheris`-based fuzzing of core governance packages [.clusterfuzzlite/build.sh:16-24]().

### Development Architecture Mapping
This diagram maps the Docker Compose services to the specific scripts and packages they orchestrate.

```mermaid
graph LR
    subgraph "Docker_Compose"
        D_DEV["service: dev"]
        D_TEST["service: test"]
        D_DASH["service: dashboard"]
    end

    subgraph "Code_Entity_Space"
        D_TEST -->|"executes"| RTS["run-tests.sh"]
        D_DASH -->|"runs"| ST_APP["streamlit app.py"]
        D_DEV -->|"entrypoint"| DEP["dev-entrypoint.sh"]
    end

    subgraph "Packages_and_Scripts"
        RTS --- F_RTS["scripts/docker/run-tests.sh"]
        ST_APP --- F_APP["agent-governance-python/agent-hypervisor/examples/dashboard/app.py"]
        DEP --- F_DEP["scripts/docker/dev-entrypoint.sh"]
    end

    classDef code font-family:monospace;
    RTS:::code
    ST_APP:::code
    DEP:::code
    F_RTS:::code
    F_APP:::code
    F_DEP:::code
```

**Sources:**
- [Dockerfile:1-132]()
- [docker-compose.yml:1-55]()
- [scripts/docker/run-tests.sh:6-18]()
- [.clusterfuzzlite/build.sh:16-24]()

---

## Summary of Configuration Files

| File Path | Purpose |
| :--- | :--- |
| `Dockerfile` | Multi-stage build for core services, native SDK compilation, and dev environments [Dockerfile:1-132](). |
| `docker-compose.yml` | Orchestrates dev, test, and dashboard services with host UID/GID matching [docker-compose.yml:1-55](). |
| `scripts/docker/run-tests.sh` | Iterates through all packages to execute `pytest` suites [scripts/docker/run-tests.sh:1-38](). |
| `.clusterfuzzlite/build.sh` | Prepares environment for automated fuzzing of governance logic [.clusterfuzzlite/build.sh:1-30](). |
| `.github/workflows/cflite.yml` | CI/CD integration for weekly and PR-based fuzzing [.github/workflows/cflite.yml:1-82](). |

**Sources:**
- [Dockerfile:1-132]()
- [docker-compose.yml:1-55]()
- [scripts/docker/run-tests.sh:1-38]()
- [.clusterfuzzlite/build.sh:1-30]()
- [.github/workflows/cflite.yml:1-82]()

---

# Page: Agent Discovery

# Agent Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [.gitleaksignore](.gitleaksignore)
- [agent-governance-dotnet/src/AgentGovernance/Mcp/McpCredentialRedactor.cs](agent-governance-dotnet/src/AgentGovernance/Mcp/McpCredentialRedactor.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/McpCredentialRedactorTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/McpCredentialRedactorTests.cs)
- [agent-governance-python/agent-discovery/pyproject.toml](agent-governance-python/agent-discovery/pyproject.toml)
- [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py](agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py)
- [agent-governance-python/agent-discovery/tests/test_process_redaction.py](agent-governance-python/agent-discovery/tests/test_process_redaction.py)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/src/audit.ts](agent-governance-python/agent-mesh/packages/mcp-proxy/src/audit.ts)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/tests/policy-audit.test.ts](agent-governance-python/agent-mesh/packages/mcp-proxy/tests/policy-audit.test.ts)
- [agent-governance-rust/agentmesh-mcp/README.md](agent-governance-rust/agentmesh-mcp/README.md)
- [agent-governance-rust/agentmesh-mcp/src/mcp/audit.rs](agent-governance-rust/agentmesh-mcp/src/mcp/audit.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs](agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs](agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/response.rs](agent-governance-rust/agentmesh-mcp/src/mcp/response.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/security.rs](agent-governance-rust/agentmesh-mcp/src/mcp/security.rs)

</details>



The `agent-discovery` package provides the tools and frameworks necessary to identify, inventory, and govern "Shadow AI"—agents operating within an environment that are not yet registered in the official governance registry. It enables organizations to maintain a complete view of their agentic footprint by scanning infrastructure, codebases, and active processes. [agent-governance-python/agent-discovery/pyproject.toml:5-9]()

## Purpose and Scope

As AI agent deployment becomes decentralized, organizations often face the "Shadow AI" challenge where agents are created and deployed without central oversight. The Agent Discovery subsystem addresses this by:
- **Scanning**: Automatically detecting agent configurations, active processes, and source code artifacts using the `agent-discovery scan` command. [agent-governance-python/agent-discovery/pyproject.toml:66-66]()
- **Inventorying**: Maintaining a deduplicated record of discovered agents with associated evidence.
- **Reconciling**: Comparing discovered agents against the known "Governance Registry" to highlight ungoverned entities.
- **Risk Scoring**: Prioritizing remediation efforts by assigning risk levels (CRITICAL to LOW) based on agent capabilities, identity status, and framework type.

**Sources:** [agent-governance-python/agent-discovery/pyproject.toml:5-26](), [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:194-205]()

---

## High-Level Architecture

The discovery process follows a pipeline from raw data collection to actionable risk assessment. The following diagram illustrates how the discovery package bridges the gap between the "Natural Language Space" (business risk and policy) and the "Code Entity Space" (scanners and models).

**Agent Discovery Pipeline**
```mermaid
graph TD
    subgraph "Infrastructure & Code (Code Entity Space)"
        A["ProcessScanner"] -->|"Evidence"| D["AgentInventory"]
        B["GitHubScanner"] -->|"Evidence"| D
        C["ConfigScanner"] -->|"Evidence"| D
    end

    subgraph "Processing Logic"
        D -->|"DiscoveredAgent"| E["Reconciler"]
        F["RegistryProvider"] -->|"AgentRecord"| E
    end

    subgraph "Governance (Natural Language Space)"
        E -->|"ShadowAgent"| G["RiskScorer"]
        G -->|"RiskLevel"| H["Remediation Priority"]
        H --> I["ComplianceViolation"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [agent-governance-python/agent-discovery/pyproject.toml:65-66](), [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:194-215]()

---

## Key Components

### Scanner Architecture
The toolkit utilizes a pluggable scanner architecture to gather `Evidence` from multiple disparate sources to build a high-confidence profile of an agent. [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:22-27]()

- **`ProcessScanner`**: Detects AI agent processes by inspecting command lines for signatures matching known frameworks like `langchain`, `autogen`, and `crewai`. [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:30-97]() It automatically redacts secrets found in command-line arguments using `SECRET_PATTERNS` for API keys, tokens, and private keys. [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:99-123]()
- **`ConfigScanner`**: Inspects local files and environment variables for agent configurations and framework-specific artifacts.
- **`GitHubScanner`**: Scans repositories for agent source code, `pyproject.toml` dependencies, and configuration files. This scanner is available via the `github` optional dependency. [agent-governance-python/agent-discovery/pyproject.toml:47-49]()

For details on how scanners function and how to implement custom ones, see [Scanner Architecture and Agent Inventory](#15.1).

### Inventory and Deduplication
The `AgentInventory` manages `DiscoveredAgent` objects. Because multiple scanners might find the same agent (e.g., both a running process and a config file), the system uses fingerprinting to generate a stable deduplication key.

Confidence is aggregated across multiple signals. The system distinguishes between different agent types (e.g., `langchain`, `autogen`, `mcp-server`) which influences both the detection logic and the subsequent risk assessment. [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:30-78]()

### Reconciliation and Risk Scoring
Once an inventory is established, the `Reconciler` compares the discovered list against a `RegistryProvider` (such as the AgentMesh registry). [agent-governance-python/agent-discovery/pyproject.toml:50-52]() Any discovered agent not found in the registry is flagged as a `ShadowAgent`.

The `RiskScorer` evaluates these agents by aggregating several factors, including identity status (DID/SPIFFE), ownership, and the inherent risk of the framework used (e.g., autonomous agents are scored higher than simple tools).

For details on the reconciliation logic and scoring algorithms, see [Reconciliation, Risk Scoring, and CI/CD Integration](#15.2).

---

## Relationship to Agent Lifecycle

While **Agent Discovery** finds existing agents, the **AgentMesh Lifecycle** manages the authorized registration and state transitions. Discovery acts as the "safety net," ensuring that agents that bypassed official provisioning are eventually brought under management.

**Discovery vs. Registry Integration**
```mermaid
sequenceDiagram
    participant S as "ProcessScanner"
    participant D as "AgentInventory"
    participant R as "Reconciler"
    participant G as "RegistryProvider"
    participant RS as "RiskScorer"

    S->>D: "AddEvidence(DiscoveredAgent)"
    D->>R: "Reconcile()"
    R->>G: "LookupAgent(Fingerprint)"
    G-->>R: "404 Not Found"
    R->>R: "Create ShadowAgent"
    R->>RS: "score(ShadowAgent)"
    RS-->>R: "RiskAssessment(Level=HIGH)"
    Note over R: Trigger Alert for High Risk Shadow AI
```
**Sources:** [agent-governance-python/agent-discovery/pyproject.toml:50-55](), [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:215-218]()

---

## Child Pages

- **[Scanner Architecture and Agent Inventory](#15.1)**: Deep dive into `DiscoveredAgent` models, `Evidence` collection, and the pluggable scanner logic for processes and configurations.
- **[Reconciliation, Risk Scoring, and CI/CD Integration](#15.2)**: Details on the `Reconciler`, the `RiskScorer` priority matrix, and how to automate shadow AI detection in CI/CD pipelines.

---

# Page: Scanner Architecture and Agent Inventory

# Scanner Architecture and Agent Inventory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [.gitleaksignore](.gitleaksignore)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs)
- [agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs](agent-governance-dotnet/src/AgentGovernance/Discovery/RiskScorer.cs)
- [agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs](agent-governance-dotnet/src/AgentGovernance/GovernanceKernel.cs)
- [agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs](agent-governance-dotnet/src/AgentGovernance/Hypervisor/SagaOrchestrator.cs)
- [agent-governance-dotnet/src/AgentGovernance/Mcp/McpCredentialRedactor.cs](agent-governance-dotnet/src/AgentGovernance/Mcp/McpCredentialRedactor.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/CedarPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/ExternalPolicyBackend.cs)
- [agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs](agent-governance-dotnet/src/AgentGovernance/Policy/OpaPolicyBackend.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/McpCredentialRedactorTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/McpCredentialRedactorTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/OpaPolicyBackendAsyncTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/OpaPolicyBackendAsyncTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyBackendArgumentListTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/PolicyBackendArgumentListTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/SagaOrchestratorAdvancedTests.cs)
- [agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs](agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs)
- [agent-governance-python/agent-discovery/pyproject.toml](agent-governance-python/agent-discovery/pyproject.toml)
- [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py](agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py)
- [agent-governance-python/agent-discovery/tests/test_process_redaction.py](agent-governance-python/agent-discovery/tests/test_process_redaction.py)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/src/audit.ts](agent-governance-python/agent-mesh/packages/mcp-proxy/src/audit.ts)
- [agent-governance-python/agent-mesh/packages/mcp-proxy/tests/policy-audit.test.ts](agent-governance-python/agent-mesh/packages/mcp-proxy/tests/policy-audit.test.ts)
- [agent-governance-python/agent-os/extensions/mcp-server/src/server.ts](agent-governance-python/agent-os/extensions/mcp-server/src/server.ts)
- [agent-governance-rust/agentmesh-mcp/README.md](agent-governance-rust/agentmesh-mcp/README.md)
- [agent-governance-rust/agentmesh-mcp/src/mcp/audit.rs](agent-governance-rust/agentmesh-mcp/src/mcp/audit.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs](agent-governance-rust/agentmesh-mcp/src/mcp/gateway.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs](agent-governance-rust/agentmesh-mcp/src/mcp/redactor.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/response.rs](agent-governance-rust/agentmesh-mcp/src/mcp/response.rs)
- [agent-governance-rust/agentmesh-mcp/src/mcp/security.rs](agent-governance-rust/agentmesh-mcp/src/mcp/security.rs)

</details>



The `agent-discovery` package provides a pluggable architecture for detecting "Shadow AI"—unregistered or ungoverned agents operating within an environment. It achieves this through a multi-layered scanning approach, fingerprint-based deduplication, and a centralized inventory that tracks evidence of agent existence across processes, filesystems, and source control.

## Pluggable Scanner Architecture

The discovery system relies on specialized scanners that implement detection logic for different environments. The architecture is designed to be extensible, allowing for new detection vectors to be added as plugins via the `BaseScanner` and `registry` [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:27-27]().

### Core Scanner Implementations

| Detection Vector | Implementation Class | Implementation Detail |
|:---|:---|:---|
| **Process Scanning** | `ProcessScanner` | Inspects running process command lines for signatures of known AI frameworks. Uses `ps aux` on Unix [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:166-182]() and `wmic` on Windows [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:126-161](). |
| **Config/File Scanning** | `ConfigScanner` | Recursively walks directories for agent manifests (e.g., `agentmesh.yaml`), `requirements.txt`, or framework-specific config files [agent-governance-dotnet/src/AgentGovernance/Discovery/ConfigScanner.cs:1-20](). |
| **GitHub Scanning** | `GitHubScanner` | Inspects repository contents and dependency manifests via the GitHub API to detect agentic patterns in source code. Enabled via the `github` optional dependency [agent-governance-python/agent-discovery/pyproject.toml:47-49](). |

### Framework Signatures
The `ProcessScanner` maintains a list of `AGENT_SIGNATURES` [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:30-97]() to identify agents:
*   **LangChain**: Matches `langchain`, `langgraph`, or `langserve` (85% confidence) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:31-36]().
*   **AutoGen**: Matches `autogen` or `groupchat` (80% confidence) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:43-48]().
*   **MCP**: Matches `mcp.server`, `mcp_server`, or `model.context.protocol` (90% confidence) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:67-72]().

### Credential Redaction in Scans
A critical security feature is the automatic redaction of secrets during the discovery phase. This ensures that the inventory does not become a repository for leaked credentials.

*   **Python Implementation**: The `_redact_secrets` function [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:118-123]() uses `SECRET_PATTERNS` [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:100-115]() to scrub:
    *   OpenAI tokens (`sk-...`) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:102-102]().
    *   GitHub PATs (`ghp_...`, `github_pat_...`) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:103-105]().
    *   AWS Access Keys (`AKIA...`) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:107-107]().
    *   Private Keys (`-----BEGIN ... PRIVATE KEY-----`) [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:109-113]().
*   **.NET Implementation**: Uses `RedactSensitiveText` [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs:141-141]() with a 250ms regex timeout to prevent ReDoS attacks [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs:39-39]().

**Discovery Pipeline: From Raw Observation to Inventory**
```mermaid
graph TD
    subgraph "Observation_Space"
        PI["Process_List (ps_aux / wmic)"]
        GH["GitHub_API_Response"]
        FS["Local_Filesystem_Walk"]
    end

    subgraph "Scanners"
        PS["ProcessScanner (Python/C#)"]
        GS["GitHubScanner (Python)"]
        CS["ConfigScanner (C#)"]
    end

    subgraph "Security_Layer"
        CR_PY["_redact_secrets (Python)"]
        CR_CS["RedactSensitiveText (.NET)"]
    end

    subgraph "Inventory_Models"
        DA["DiscoveredAgent"]
        EV["Evidence"]
        FP["ComputeFingerprint"]
    end

    PI --> PS
    GH --> GS
    FS --> CS
    
    PS --> CR_PY
    GS --> CR_PY
    CS --> CR_CS
    
    CR_PY & CR_CS -->| "sanitized data" | DA
    DA -->| "contains" | EV
    DA -->| "deduplicated by" | FP
```

**Sources:**
- [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:30-215]()
- [agent-governance-dotnet/src/AgentGovernance/Discovery/ProcessScanner.cs:36-158]()
- [agent-governance-python/agent-discovery/pyproject.toml:46-55]()

---

## Agent Inventory and Models

The `AgentInventory` [agent-governance-dotnet/src/AgentGovernance/Discovery/AgentInventory.cs:1-20]() acts as the source of truth for detected agents. It uses a fingerprinting mechanism to ensure that the same agent detected by multiple scanners is merged into a single record.

### Data Models

The discovery system utilizes several primary models for tracking and classification:

1.  **`DiscoveredAgent`**: Represents a logical agent merged across observations. It tracks a `Fingerprint`, `Confidence` score, and a list of `Evidence` [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs:1-20]().
2.  **`Evidence`**: Captures a single supporting signal, including the `Scanner` name, `DetectionBasis` (Process, ConfigFile, etc.), and the `RawData` dictionary containing sanitized metadata [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs:30-45]().
3.  **`ShadowAgent`**: A model produced by the `Reconciler` representing a `DiscoveredAgent` that does not have a corresponding entry in the official registry [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs:50-65]().

### Fingerprinting and Deduplication
The `AgentInventory.Ingest()` method handles deduplication. If an agent with the same fingerprint exists, new evidence is appended to the existing record, and the confidence score is updated to the highest value among all evidence pieces [agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs:55-60]().

**Code Entity Mapping: Discovery Models**
```mermaid
classDiagram
    class DiscoveredAgent {
        +string Fingerprint
        +string Name
        +string AgentType
        +double Confidence
        +List~Evidence~ Evidence
        +ComputeFingerprint(Dictionary) string
    }
    class Evidence {
        +string Scanner
        +DetectionBasis Basis
        +string Source
        +double Confidence
        +Dictionary~string, string~ RawData
    }
    class AgentInventory {
        +List~DiscoveredAgent~ Agents
        +Ingest(ScanResult)
    }
    class ProcessScanner {
        +scan() ScanResult
    }
    class Reconciler {
        +Reconcile() List~ShadowAgent~
    }

    AgentInventory "1" *-- "many" DiscoveredAgent : "manages"
    DiscoveredAgent "1" *-- "many" Evidence : "contains"
    ProcessScanner ..> DiscoveredAgent : "produces"
    Reconciler ..> AgentInventory : "consumes"
```

**Sources:**
- [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs:1-65]()
- [agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs:11-60]()
- [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:21-27]()

---

## CLI Commands and Operations

The discovery system is exposed through the `agent-discovery` CLI, defined in the `agent_discovery.cli.main:main` entrypoint [agent-governance-python/agent-discovery/pyproject.toml:66-66]().

### Primary CLI Commands

| Command | Implementation | Description |
|:---|:---|:---|
| `agent-discovery scan` | `ProcessScanner.scan()` | Triggers registered scanners to search local host or cloud targets [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:215-225](). |
| `agent-discovery inventory` | `AgentInventory.list()` | Displays the current state of the inventory, listing all discovered agents and their confidence levels. |
| `agent-discovery reconcile` | `Reconciler.Reconcile()` | Compares the inventory against the registry to identify "Shadow Agents" [agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs:1-25](). |

### Scan Workflow
1.  **Collection**: `ProcessScanner` iterates through active processes using `_get_processes()` [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:187-191]().
2.  **Detection**: Checks the process command line against `AGENT_SIGNATURES` [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:30-97]().
3.  **Redaction**: Captured command lines are passed through `_redact_secrets` to strip tokens [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:118-123]().
4.  **Fingerprinting**: A unique ID is generated via `ComputeFingerprint()` using metadata like `pid` or `cmdline` [agent-governance-dotnet/src/AgentGovernance/Discovery/DiscoveryModels.cs:15-18]().
5.  **Ingestion**: The resulting `ScanResult` is ingested into the `AgentInventory`, where it is merged with existing data [agent-governance-dotnet/tests/AgentGovernance.Tests/ShadowDiscoveryTests.cs:55-55]().

**Sources:**
- [agent-governance-python/agent-discovery/src/agent_discovery/scanners/process.py:118-225]()
- [agent-governance-python/agent-discovery/pyproject.toml:65-66]()
- [agent-governance-dotnet/src/AgentGovernance/Discovery/Reconciler.cs:1-30]()

---

# Page: Reconciliation, Risk Scoring, and CI/CD Integration

# Reconciliation, Risk Scoring, and CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-compliance/tests/test_contributor_check.py](agent-governance-python/agent-compliance/tests/test_contributor_check.py)
- [agent-governance-python/agent-discovery/pyproject.toml](agent-governance-python/agent-discovery/pyproject.toml)
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py](agent-governance-python/agent-discovery/src/agent_discovery/risk.py)
- [agent-governance-python/agent-discovery/tests/test_risk.py](agent-governance-python/agent-discovery/tests/test_risk.py)
- [agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py](agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py)
- [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py](agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py)
- [agent-governance-python/agent-mesh/tests/test_expired_certs.py](agent-governance-python/agent-mesh/tests/test_expired_certs.py)
- [agent-governance-python/agent-mesh/tests/test_mtls.py](agent-governance-python/agent-mesh/tests/test_mtls.py)
- [agent-governance-python/agent-os/modules/atr/atr/tools/safe/text_tool.py](agent-governance-python/agent-os/modules/atr/atr/tools/safe/text_tool.py)
- [agent-governance-python/agent-os/modules/caas/tests/test_time_decay.py](agent-governance-python/agent-os/modules/caas/tests/test_time_decay.py)
- [agent-governance-python/agent-os/modules/nexus/dmz.py](agent-governance-python/agent-os/modules/nexus/dmz.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py](agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py)
- [agent-governance-typescript/agent-os-vscode/src/test/server/governanceServer.test.ts](agent-governance-typescript/agent-os-vscode/src/test/server/governanceServer.test.ts)

</details>



This page documents the reconciliation and risk prioritization mechanisms within the `agent-discovery` package. These systems compare discovered "shadow" agents against the official governance registry and calculate risk levels to prioritize remediation. It also details how to integrate these checks into CI/CD pipelines for continuous governance.

## Reconciliation Architecture

The reconciliation process identifies discrepancies between the observed agent fleet (discovered by scanners) and the desired state (defined in the Governance Registry).

### Reconciler and RegistryProvider

The reconciliation logic orchestrates the comparison between the `AgentInventory` and authorized state.

*   **RegistryProvider**: An abstraction for connecting to the source of truth (e.g., a central database, a Git repository of policy files, or the AgentMesh `LifecycleManager` storage).
*   **Reconciliation Logic**:
    1.  Fetch authorized agents from `RegistryProvider`.
    2.  Load discovered agents from the `AgentInventory`.
    3.  Perform a join on `Fingerprint`.
    4.  Categorize results into `AgentStatus.REGISTERED`, `AgentStatus.UNREGISTERED`, or `AgentStatus.SHADOW` [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:13-18]().

### Reconciliation Data Flow

The following diagram illustrates the flow from discovery to reconciliation, mapping system components to code entities.

**Reconciliation Pipeline: Discovery to Registry**
```mermaid
graph TD
    subgraph "Discovery_Space"
        Scanner["ProcessScanner"] --> Inventory["AgentInventory"]
        Inventory --> DiscoveredAgent["DiscoveredAgent (agent_discovery/models.py)"]
    end

    subgraph "Governance_Space"
        Registry["Governance_Registry"] --> RegProvider["RegistryProvider"]
        RegProvider --> AuthAgent["Authorized_Agent_Definition"]
    end

    subgraph "Code_Entities"
        DiscoveredAgent -- "Fingerprint" --> Reconciler["Reconciler.reconcile()"]
        AuthAgent -- "Join" --> Reconciler
        Reconciler --> Result["ReconciliationResult"]
    end

    Result --> Shadow["AgentStatus.SHADOW (agent_discovery/models.py)"]
    Result --> Matched["AgentStatus.REGISTERED (agent_discovery/models.py)"]
```

Sources:
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:13-18]()
- [agent-governance-python/agent-discovery/pyproject.toml:6-44]()

## Risk Scoring and Prioritization

Once a "shadow agent" (an unauthorized agent) is identified, the `RiskScorer` assigns a severity level to help security teams prioritize response.

### Scoring Criteria

The `RiskScorer` evaluates `DiscoveredAgent` attributes across several dimensions [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:21-31]():

| Risk Level | Criteria Examples | Score Threshold |
| :--- | :--- | :--- |
| **CRITICAL** | Score >= 75. Often triggered by no identity + shadow status + high-risk type [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:87-88](). | >= 75 |
| **HIGH** | Score >= 50. Triggered by high-risk agent types (e.g., `autogen`, `crewai`, `langchain`, `openai-agents`) [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:34-34](), [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:89-90](). | >= 50 |
| **MEDIUM** | Score >= 25. Triggered by medium-risk types (e.g., `mcp-server`, `semantic-kernel`, `pydantic-ai`) or missing owners [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:35-35](), [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:91-92](). | >= 25 |
| **LOW** | Score >= 10. Minimal risk factors or registered status [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:93-94](). | >= 10 |

### Implementation in Code

The `RiskScorer.score()` function calculates a numeric score (0-100) by aggregating factors like identity presence, owner assignment, and agent type [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:37-86](). The logic includes clamping to ensure scores remain within the 0-100 range even with future-dated timestamps to prevent negative risk scores from clock skew [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:66-70](), [agent-governance-python/agent-discovery/tests/test_risk.py:83-99]().

**Risk Scoring Logic**
```mermaid
graph LR
    subgraph "agent_discovery.risk"
        DA["DiscoveredAgent (agent_discovery/models.py)"] --> RS["RiskScorer.score()"]
        RS --> RA["RiskAssessment (agent_discovery/models.py)"]
    end

    subgraph "Risk_Factors_(risk.py)"
        ID["Identity_Check_(DID/SPIFFE)"] -- "+30" --> RS
        OWN["Owner_Check"] -- "+20" --> RS
        TYPE["HIGH_RISK_TYPES (risk.py:34)"] -- "+15" --> RS
        TIME["Time_Decay_Signal"] -- "max(delta, 0)" --> RS
    end

    subgraph "RiskLevel"
        RA --> C["CRITICAL (>=75)"]
        RA --> H["HIGH (>=50)"]
        RA --> M["MEDIUM (>=25)"]
        RA --> L["LOW (>=10)"]
    end
```

Sources:
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:21-102]()
- [agent-governance-python/agent-discovery/tests/test_risk.py:15-99]()

## CLI Integration: `reconcile` command

The `agent-discovery` CLI provides a direct interface for these operations. The entry point for the CLI is defined in the package metadata [agent-governance-python/agent-discovery/pyproject.toml:65-66]().

```bash
# Reconciliation typically involves comparing a scanned inventory against a known registry
agent-discovery reconcile --registry ./governance/registry.yaml --inventory ./data/inventory.json

# Perform risk scoring on discovered agents
agent-discovery score --inventory ./data/inventory.json
```

## CI/CD Integration

Integrating discovery into CI/CD ensures that no shadow agents are introduced during the development lifecycle.

### Continuous Shadow Agent Detection

The toolkit is designed to run within CI pipelines to scan repositories for agent configuration files or code patterns. This integrates with the broader governance suite:

*   **Contributor Risk**: Evaluates GitHub contributor profiles for suspicious behavior. Future-dated account timestamps are clamped and flagged as suspicious signals via `check_account_shape` [agent-governance-python/agent-compliance/tests/test_contributor_check.py:28-47]().
*   **Identity Verification**: The `MTLSIdentityVerifier` ensures that discovered agents can be cryptographically bound to an `AgentIdentity` using Ed25519 keys and X.509 certificates [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:60-66]().
*   **Compliance Gates**: Agents are evaluated against frameworks like the EU AI Act. Non-compliant agents (e.g., those missing human oversight or transparency disclosures) are blocked from deployment using the `EUAIActComplianceChecker` [agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py:133-144]().

### Supply Chain and Time-Based Decay

Reconciliation and risk scoring often utilize time-based signals. The `agent-discovery` package uses a linear day-based threshold for risk [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:71-76](). Additionally, policy bundles used in deployment can be validated against Citadel Access Contracts to ensure constraints like rate limits are compatible [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py:95-127]().

**CI/CD Governance Flow**
```mermaid
sequenceDiagram
    participant Dev as "Developer_PR"
    participant CI as "CI_Pipeline"
    participant Disc as "agent-discovery"
    participant Scorer as "RiskScorer"
    participant Comp as "EUAIActComplianceChecker"

    Dev->>CI: Push Code
    CI->>Disc: agent-discovery scan
    Disc-->>CI: DiscoveredAgent List
    CI->>Disc: agent-discovery reconcile
    Disc->>Scorer: score(agent)
    Scorer-->>CI: RiskAssessment (Level)
    CI->>Comp: check_compliance(agent_profile)
    alt RiskLevel >= HIGH OR Compliance == FAIL
        CI-->>Dev: Block PR (Governance Violation)
    else RiskLevel < HIGH
        CI-->>Dev: Pass (Governance Attested)
    end
```

Sources:
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:87-98]()
- [agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py:97-103]()
- [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:137-152]()
- [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py:95-127]()

## Summary of Key Classes

| Class | File Path | Role |
| :--- | :--- | :--- |
| `RiskScorer` | `agent_discovery/risk.py` | Calculates risk scores (0-100) based on identity, ownership, and agent type [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:21-31](). |
| `MTLSIdentityVerifier` | `agentmesh/identity/mtls.py` | Creates self-signed certs from Ed25519 agent identities for mTLS verification [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:60-66](). |
| `EUAIActComplianceChecker` | `examples/06-eu-ai-act-compliance/demo.py` | Classifies agent risk levels (Unacceptable/High/Limited) per EU regulations [agent-governance-python/agent-mesh/examples/06-eu-ai-act-compliance/demo.py:46-71](). |
| `PolicyBundle` | `agent_os/integrations/citadel/policy_bundle.py` | Represents a governance policy bundle bound to an access contract [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py:30-46](). |

Sources:
- [agent-governance-python/agent-discovery/src/agent_discovery/risk.py:21-36]()
- [agent-governance-python/agent-mesh/src/agentmesh/identity/mtls.py:60-77]()
- [agent-governance-python/agent-os/src/agent_os/integrations/citadel/policy_bundle.py:30-60]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-hypervisor/pyproject.toml](agent-governance-python/agent-hypervisor/pyproject.toml)
- [agent-governance-python/agent-mcp-governance/pyproject.toml](agent-governance-python/agent-mcp-governance/pyproject.toml)
- [agent-governance-python/agent-mesh/pyproject.toml](agent-governance-python/agent-mesh/pyproject.toml)
- [agent-governance-python/agent-os/pyproject.toml](agent-governance-python/agent-os/pyproject.toml)
- [agent-governance-python/agent-primitives/pyproject.toml](agent-governance-python/agent-primitives/pyproject.toml)
- [agent-governance-python/agent-rag-governance/pyproject.toml](agent-governance-python/agent-rag-governance/pyproject.toml)
- [agent-governance-python/agent-sre/pyproject.toml](agent-governance-python/agent-sre/pyproject.toml)
- [policy-engine/Cargo.lock](policy-engine/Cargo.lock)
- [policy-engine/sdk/python/Cargo.toml](policy-engine/sdk/python/Cargo.toml)
- [policy-engine/sdk/python/build.rs](policy-engine/sdk/python/build.rs)

</details>



The Agent Governance Toolkit (AGT) is engineered for high-throughput, low-latency environments where governance checks must not become the bottleneck for agentic workflows. Performance testing focuses on the overhead added to the "hot path" of agent execution: policy evaluation, kernel interception, framework adapters, and audit logging.

## Executive Summary

The primary design goal is to ensure that governance enforcement is 1,000–10,000× faster than a typical LLM API round-trip (which ranges from 200ms to 2000ms). Benchmarks confirm that policy enforcement adds **< 0.1 ms** per action.

| Metric | Performance | Throughput |
| :--- | :--- | :--- |
| **Policy Evaluation (10 Rules)** | **0.012 ms** (p50) | ~76K ops/sec |
| **Kernel Enforcement (Allow)** | **0.103 ms** (p50) | ~9.7K ops/sec |
| **Concurrent Throughput (1k Agents)** | **~47K ops/sec** | Sustained Scaling |
| **Audit Write Overhead** | **~2 µs** | ~285K ops/sec |
| **Circuit Breaker Check** | **0.0005 ms** | ~1.83M ops/sec |
| **Adapter Overhead (e.g., OpenAI)** | **0.005 ms** | ~166K ops/sec |
| **Prompt Defense Scan (Static)** | **< 5 ms** | Deterministic Regex |

**Bottom Line:** Governance overhead is invisible to end users, representing a negligible fraction of end-to-end latency in LLM workflows.

Sources: [agent-governance-python/agent-mesh/pyproject.toml:104-109](), [agent-governance-python/agent-os/pyproject.toml:114-116]()

---

## 1. Policy Evaluation Latency

The policy engine, specifically the evaluation path within the Agent Control Specification (ACS) and the `PolicyEvaluator`, is the core enforcement path. Latency scales linearly with rule count, but even complex policies maintain sub-millisecond p99 latency.

| Benchmark | ops/sec | p50 (ms) | p95 (ms) |
| :--- | :---: | :---: | :---: |
| Single rule evaluation | 84,489 | 0.011 | 0.014 |
| 10-rule policy | 76,406 | 0.012 | 0.017 |
| 100-rule policy | 32,025 | 0.030 | 0.039 |

**Implementation Detail:** The evaluation logic is designed to be stateless and deterministic. ACS leverages Rust for high-performance evaluation, with bindings for Python (`agent_control_specification_py`), Node.js (`agent-control-specification-node`), and .NET [policy-engine/Cargo.lock:12-13](), [policy-engine/Cargo.lock:90-91]().

### Policy Evaluation Hot Path
The following diagram maps the performance-critical path from the framework adapter to the policy engine entities.

"Policy Evaluation Hot Path"
```mermaid
graph TD
    subgraph "Framework_Space"
        A["FrameworkAdapter"] -- "pre_execute()" --> B["GovernancePolicy"]
    end

    subgraph "Core_Policy_Engine"
        B -- "evaluate()" --> C["PolicyEvaluator"]
        C -- "Dispatch" --> D["PolicyConfig"]
    end

    subgraph "Code_Entities"
        PE_Class["agent_control_specification_core::PolicyEngine"]
        PC_Enum["agent_control_specification_core::PolicyDecision"]
        M_Struct["agent_control_specification_core::Manifest"]
        NR_Client["agent_control_specification_py::NativeRuntimeClient"]
    end

    C --- PE_Class
    D --- PC_Enum
    B --- M_Struct
    A --- NR_Client
```
Sources: [policy-engine/sdk/python/Cargo.toml:1-15](), [policy-engine/Cargo.lock:43-45]()

---

## 2. Kernel Throughput and Scaling

The kernel execution path includes policy evaluation, audit logging, and context management. Throughput is stable at ~47K ops/sec even when scaling to 1,000 concurrent agents.

| Concurrency | Total ops | Wall time (s) | ops/sec |
| :--- | :---: | :---: | :---: |
| 50 agents | 10,000 | 0.216 | 46,329 |
| 500 agents | 50,000 | 1.085 | 46,089 |
| **1,000 agents** | **100,000** | **2.124** | **47,085** |

The `agent_os_kernel` package maintains high performance by minimizing transitive dependencies and using optimized libraries like `pynacl` and `cryptography` for identity verification [agent-governance-python/agent-os/pyproject.toml:53-54]().

Sources: [agent-governance-python/agent-os/pyproject.toml:5-14](), [agent-governance-python/agent-os/pyproject.toml:35-57]()

---

## 3. Agent SRE and Observability

Reliability engineering operations, including fault injection and SLO tracking, are designed to run alongside every agent action with minimal overhead.

| Operation | Component | p50 (µs) | p99 (µs) |
| :--- | :--- | :---: | :---: |
| SLI Recording | `SLO` / `ObjectiveEvaluation` | 2.40 | 11.10 |
| Circuit Breaker Check | `CircuitBreaker` | 0.50 | 1.00 |
| Chaos Injection | `ChaosExperiment` | 1.20 | 6.60 |

The `agent_sre` package utilizes `opentelemetry-sdk` for efficient telemetry export, ensuring that observability does not significantly impact agent latency [agent-governance-python/agent-sre/pyproject.toml:41-43]().

"SRE and Observability Data Flow"
```mermaid
graph TD
    subgraph "SRE_Runtime"
        A["AgentAction"] -- "record_task()" --> B["SloEngine"]
        A -- "check()" --> C["CircuitBreaker"]
        A -- "inject()" --> D["ChaosExperiment"]
    end

    subgraph "Code_Entities"
        SLO_Class["agent_sre::SloEngine"]
        CB_Class["agent_sre::CircuitBreaker"]
        EB_Class["agent_sre::ErrorBudgetTracker"]
        OTEL_Exp["opentelemetry_exporter_otlp_proto_grpc"]
    end

    B --- SLO_Class
    C --- CB_Class
    B --- EB_Class
    B --- OTEL_Exp
```
Sources: [agent-governance-python/agent-sre/pyproject.toml:32-46](), [policy-engine/Cargo.lock:81-83]()

---

## 4. Benchmark Suite

The toolkit includes a dedicated suite of benchmarking scripts for regression testing and performance validation.

### Available Benchmarks
- **bench_policy**: Measures `PolicyEngine` latency and manifest load times using the `criterion` crate in Rust [policy-engine/Cargo.lock:48-48]().
- **bench_kernel**: Measures kernel throughput and concurrency scaling.
- **bench_audit**: Measures `AuditLogger` write and hash-chain performance.
- **bench_chaos**: Measures fault injection and SRE primitive overhead.
- **injection_benchmark**: Measures the efficacy and overhead of prompt injection detection using a 280-row synthetic corpus.
- **AgentDojo ACS Benchmark**: A harness for measuring ACS behavior on banking agent tasks, validating the impact of policies on agent success rates.

### Prompt Injection Evaluation Fixture
The toolkit includes a standalone prompt-injection evaluation fixture. This fixture provides a reproducible corpus and harness for inspecting prompt-injection detectors on labeled synthetic examples.

#### Optional Embedding Evidence Signal
An **optional, default-off** embedding evidence signal is available for retrieval-time access control and injection detection.
- **Dependency**: The Python implementation requires the `embedding` extra, providing `fastembed` [agent-governance-python/agent-os/pyproject.toml:61-63]().
- **Role**: It acts as an evidence signal only, providing a nearest-neighbor margin based on cosine similarity without blocking execution directly.

"Prompt Defense Evaluation Flow"
```mermaid
graph TD
    A["System Prompt"] -- "evaluate()" --> B["PromptInjectionDetector"]
    B -- "Match Regex/Canary" --> C["DefenseRule"]
    B -- "Embedding Check" --> D["FastEmbedSignal"]
    C -- "Check Threshold" --> E["Finding"]
    E -- "Aggregate" --> F["Report"]

    subgraph "Code_Entities"
        PID_Class["agent_control_specification_core::PromptInjectionDetector"]
        FE_Extra["agent_os_kernel[embedding]"]
        RAG_Gov["agent-rag-governance::RAGGovernor"]
    end

    B --- PID_Class
    D --- FE_Extra
    F --- RAG_Gov
```
Sources: [agent-governance-python/agent-os/pyproject.toml:61-63](), [agent-governance-python/agent-rag-governance/pyproject.toml:34-36](), [policy-engine/Cargo.lock:43-57]()

---

# Page: Contributing and Community

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [docs/ADOPTERS.md](docs/ADOPTERS.md)
- [docs/COMMUNITY.md](docs/COMMUNITY.md)
- [docs/GOVERNANCE.md](docs/GOVERNANCE.md)
- [docs/MAINTAINERS.md](docs/MAINTAINERS.md)
- [docs/compliance/eu-ai-act-checklist.md](docs/compliance/eu-ai-act-checklist.md)
- [docs/proposals/LFAI-PROPOSAL.md](docs/proposals/LFAI-PROPOSAL.md)
- [docs/proposals/OWASP-ASI-PROPOSAL.md](docs/proposals/OWASP-ASI-PROPOSAL.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)

</details>



The Agent Governance Toolkit (AGT) is a multi-language monorepo designed for the runtime governance of AI agents. This page provides a high-level overview of the contribution landscape, including repository structure, legal requirements (CLA/DCO), AI-assisted contribution policies, the `AGENTS.md` routing system, and community governance models.

## Repository Structure and Routing

The toolkit is organized as a monorepo containing core Python packages, multiple language SDKs, and extensive integration examples. To ensure efficient reviews, contributors are encouraged to use the `AGENTS.md` routing system.

### Monorepo Layout
The repository uses a flat structure for major language implementations and specific directories for core modules.

| Change Area | Canonical Path |
|:---|:---|
| **Published Python Packages** | `agent-governance-python/` [CONTRIBUTING.md:133-133]() |
| **Core Python Kernel/OS** | `packages/agent-os` (`agent_os_kernel`) [.github/copilot-instructions.md:12-12]() |
| **AgentMesh (Identity/Trust)** | `packages/agent-mesh` (`agentmesh_platform`) [.github/copilot-instructions.md:13-13]() |
| **.NET SDK** | `agent-governance-dotnet/` [CONTRIBUTING.md:148-149]() |
| **Go SDK** | `agent-governance-golang/` [CONTRIBUTING.md:127-127]() |
| **Rust SDK** | `packages/agent-mesh/sdks/rust/` [.github/copilot-instructions.md:28-28]() |
| **TypeScript SDK** | `packages/agent-mesh/sdks/typescript/` [.github/copilot-instructions.md:27-27]() |
| **Documentation** | `docs/` [CONTRIBUTING.md:137-137]() |
| **Framework Integrations** | `examples/` or `agent-governance-python/agentmesh-integrations/` [CONTRIBUTING.md:154-155]() |

### The AGENTS.md Routing System
Each major subdirectory contains an `AGENTS.md` file. These files serve as local instruction sets that take precedence over the root instructions. They capture area-specific commands, boundaries, and review expectations [CONTRIBUTING.md:143-144]().

**Contributor Routing Logic**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    A["I want to contribute a change"]
    end

    subgraph "Code_Entity_Space"
    B["Read root AGENTS.md"]
    C{"Language/Area?"}
    D["agent-governance-python/"]
    E["agent-governance-dotnet/"]
    F["agent-governance-golang/"]
    H["docs/"]
    I["examples/"]
    
    J["Read local AGENTS.md (if present)"]
    K["Submit PR"]
    end

    A --> B
    B --> C
    C -- "Python" --> D
    C -- ".NET" --> E
    C -- "Go" --> F
    C -- "Documentation" --> H
    C -- "Examples/Integrations" --> I
    D --> J
    E --> J
    F --> J
    H --> J
    I --> J
    J --> K
```
Sources: [CONTRIBUTING.md:122-150](), [.github/copilot-instructions.md:7-32]()

## Contribution Requirements

### CLA and DCO
1.  **Contributor License Agreement (CLA):** Most contributions require a signed CLA with Microsoft [CONTRIBUTING.md:3-5](). A bot automatically checks this on PR submission [CONTRIBUTING.md:7-9]().
2.  **Developer Certificate of Origin (DCO):** Every commit must include a `Signed-off-by` trailer (e.g., `git commit -s`) to certify the right to submit the code [CONTRIBUTING.md:11-15](). This is verified by CI checks in the pull request [CONTRIBUTING.md:24-24]().

### Attribution and Prior Art
AGT enforces a strict attribution policy. If a contribution implements functionality similar to an existing project, the contributor **must** credit that project in the PR description and code comments [CONTRIBUTING.md:160-164](). PRs found to contain uncredited derivatives will be closed [CONTRIBUTING.md:166-166]().

### AI-Assisted Contributions and Quality Gates
AI tools are welcomed but held to high standards.
- **Responsibility:** The contributor must review and stand behind every line submitted [docs/reference/contributing.md:112-112]().
- **Reputation Checks:** The `Contributor Reputation Check` workflow [.github/workflows/contributor-check.yml:1-8]() uses `contributor_check_action.py` to screen for account-shape anomalies, cross-repo patterns, and credential signals [.github/actions/contributor-check/action.yml:2-5]().
- **Consolidated Reporting:** If filing issues from automated scanners or LLM-assisted reviews, contributors must consolidate low-severity findings into a single tracking issue [CONTRIBUTING.md:99-104]().

For details on the development environment, PR pipeline (including `code-reviewer` and `security-scanner`), and setup for various languages, see [Contribution Workflow and Development Setup](#17.1).

## Community Governance

The project operates under a merit-based governance model, ensuring high-quality contributions through sustained activity and peer review.

### Roles and Advancement
The project defines clear paths for community members to advance in responsibility [GOVERNANCE.md:12-30]():
- **Contributor:** Anyone who submits PRs or participates in discussions [GOVERNANCE.md:14-17]().
- **Reviewer:** Contributors with 3+ merged PRs in a specific area and 1+ months of activity [GOVERNANCE.md:18-23]().
- **Maintainer:** Sustained contribution over 2+ months, 5+ merged PRs, and nomination by consensus [GOVERNANCE.md:24-28](). Maintainers are listed in `.github/CODEOWNERS` [.github/CODEOWNERS:10-11]().
- **Project Lead:** Sets overall technical direction and resolves disputes [GOVERNANCE.md:30-32]().

### Decision-Making and Escalation
Significant changes require maintainer consensus. Contributors must escalate to a maintainer before proceeding with [.github/copilot-instructions.md:104-112]():
- New packages or modules that change the repo structure.
- Cross-cutting changes spanning 3+ packages.
- Security model changes (identity, trust, policy engine).
- Breaking API changes to public interfaces.

**Governance and Community Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    Role["Community Roles (Contributor, Maintainer)"]
    Prin["Governance Principles"]
    Dec["Decision-Making & Escalation"]
    end

    subgraph "Code_Entity_Space"
    CONTRIB["CONTRIBUTING.md"]
    GOVERNANCE["GOVERNANCE.md"]
    MAINTAINERS["MAINTAINERS.md"]
    CODEOWNERS[".github/CODEOWNERS"]
    CHARTER["CHARTER.md"]
    
    Role -- "Advancement Path in" --> GOVERNANCE
    Role -- "List of members in" --> MAINTAINERS
    Role -- "Permissions via" --> CODEOWNERS
    
    Prin -- "Openness/Neutrality in" --> GOVERNANCE
    Prin -- "Mission Statement" --> CHARTER
    
    Dec -- "Voting Thresholds" --> GOVERNANCE
    Dec -- "Escalation Rules" --> CONTRIB
end
```
Sources: [GOVERNANCE.md:1-114](), [CONTRIBUTING.md:1-30](), [.github/CODEOWNERS:1-11](), [MAINTAINERS.md:1-34]()

## Communication and Conduct
- **Code of Conduct:** The project follows the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/) [CONTRIBUTING.md:26-28]().
- **Security Reporting:** Vulnerabilities should be reported via `SECURITY.md`, not through public issues [GOVERNANCE.md:103-105]().
- **Adopters:** Organizations using AGT in production or evaluation (e.g., Microsoft, Dayos, Nobulex, Vortex MSP) are encouraged to add themselves to `docs/ADOPTERS.md` [docs/ADOPTERS.md:5-28]().
- **Compliance Alignment:** The toolkit maps to standards like [EU AI Act](docs/compliance/eu-ai-act-checklist.md) and OWASP Agentic Top 10 [docs/COMMUNITY.md:67-74]().

For details on the maintainer list, `CHARTER.md`, and the `RELEASE.md` process, see [Project Governance and Maintainers](#17.2).

Sources: [CONTRIBUTING.md:1-166](), [GOVERNANCE.md:1-114](), [.github/copilot-instructions.md:1-116](), [.github/workflows/contributor-check.yml:1-32](), [.github/actions/contributor-check/action.yml:1-37](), [docs/ADOPTERS.md:1-66](), [docs/COMMUNITY.md:1-90]()

---

# Page: Contribution Workflow and Development Setup

# Contribution Workflow and Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pipelines/esrp-publish.yml](.github/pipelines/esrp-publish.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/policy-validation.yml](.github/workflows/policy-validation.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/quality-gates.yml](.github/workflows/quality-gates.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secret-scanning.yml](.github/workflows/secret-scanning.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CHARTER.md](CHARTER.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [agent-governance-python/agent-mesh/AGENTS.md](agent-governance-python/agent-mesh/AGENTS.md)
- [agent-governance-python/agent-mesh/tests/test_registration_auth.py](agent-governance-python/agent-mesh/tests/test_registration_auth.py)
- [agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py](agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py](agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [docs/dependency-audits/README.md](docs/dependency-audits/README.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [scripts/ci/no-unauthed-registration.sh](scripts/ci/no-unauthed-registration.sh)
- [scripts/ci/vendored-patch-audit.sh](scripts/ci/vendored-patch-audit.sh)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)

</details>



This page documents the standardized workflow for contributing to the Agent Governance Toolkit (AGT), the configuration of the multi-language development environment, and the automated AI-augmented review pipelines that safeguard the monorepo's integrity.

## 1. Fork-and-PR Workflow

The toolkit follows a standard fork-and-PR model with mandatory legal, identity, and security gates.

### 1.1 Legal and Identity Requirements
*   **CLA**: Most contributions require a Contributor License Agreement (CLA) declaring the right to grant usage rights [CONTRIBUTING.md:3-9]().
*   **DCO**: All commits must include a `Signed-off-by` trailer (`git commit -s`) certifying the Developer Certificate of Origin [CONTRIBUTING.md:11-24](). A CI check validates this for every commit in a pull request [CONTRIBUTING.md:24-24]().
*   **Attribution**: Implementing functionality similar to existing projects requires explicit credit in PR descriptions and code comments. Copying patterns without attribution is unacceptable [CONTRIBUTING.md:160-168]().
*   **Maintainer Approval**: Every pull request requires an approving review from a code owner listed in `.github/CODEOWNERS` [.github/CODEOWNERS:1-10](). This is enforced by branch protection rules [GOVERNANCE.md:38-38]().

### 1.2 Repository Routing
As a multi-language monorepo, contributors must use the correct paths to ensure appropriate reviewer assignment. Choosing the right path up front makes review faster [CONTRIBUTING.md:124-124]().

| Area | Canonical Path | Use Case |
| :--- | :--- | :--- |
| **Published Python packages** | `agent-governance-python/` | First-party reusable Python packages [CONTRIBUTING.md:133-133]() |
| **Python runtime and product code** | repo root | Core governance behavior and Python apps [CONTRIBUTING.md:134-134]() |
| **Standalone .NET SDK** | `agent-governance-dotnet/` | Canonical path for .NET implementation [CONTRIBUTING.md:148-149]() |
| **Standalone Go SDK** | `agent-governance-golang/` | Canonical path for Go implementation [CONTRIBUTING.md:127-127]() |
| **Docs site** | `docs/` | Reference docs, tutorials, architecture [CONTRIBUTING.md:137-137]() |
| **Runnable examples** | `examples/` | Self-contained integrations and worked examples [CONTRIBUTING.md:138-138]() |
| **GitHub automation** | `.github/` | CI, PR automation, templates [CONTRIBUTING.md:141-141]() |

**Sources:** [CONTRIBUTING.md:1-168](), [.github/CODEOWNERS:1-11](), [GOVERNANCE.md:38-44]()

---

## 2. Development Environment Setup

The toolkit supports multiple languages, with the core governance engine and CLI based in Python, and critical performance paths in Rust.

### 2.1 Language-Specific Setup
Contributors should install the package they are working on in editable mode (`-e`) to enable local testing [CONTRIBUTING.md:50-54]().

*   **Python**: `pip install -e agent-os/[dev]` [CONTRIBUTING.md:51](). For a full install including all extras, use `pip install -e ".[full]"` [.github/copilot-instructions.md:42-42]().
*   **TypeScript**: `npm install && npm test` in `agent-governance-python/agent-mesh/sdks/typescript` [CONTRIBUTING.md:62-63]().
*   **.NET**: `dotnet build && dotnet test` in `agent-governance-dotnet` [CONTRIBUTING.md:69-70]().
*   **Rust**: `cargo build && cargo test` in `agent-governance-rust` [CONTRIBUTING.md:76-77]().
*   **Go**: `go build ./... && go test ./...` in `agent-governance-golang` [CONTRIBUTING.md:83-84]().

### 2.2 Docker and Container Development
For multi-component testing (e.g., Trust Engine, Policy Server, Audit Collector), the toolkit provides a Docker-based setup [.github/workflows/publish-containers.yml:48-78]().
*   **Trust Engine / Policy Server**: Shared context at the root, using `agent-governance-python/agent-mesh/docker/Dockerfile` [.github/workflows/publish-containers.yml:51-56]().
*   **Governance Sidecar**: Uses `agent-governance-python/agent-os/Dockerfile.sidecar` [.github/workflows/publish-containers.yml:75-77]().

### 2.3 Pre-push Checklist
Before pushing, contributors should run local validation:
1.  **Linting**: The CI runs `ruff check` for Python. Run it locally: `ruff check --fix .` [CONTRIBUTING.md:87-91]().
2.  **Testing**: Run tests for the specific package, e.g., `cd agent-os && pytest` [CONTRIBUTING.md:56-57]().
3.  **PR Description**: PRs must follow a specific template including Summary, Changes, and Testing sections [.github/copilot-instructions.md:137-154]().

**Development Setup Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Development_Environment"["Development Environment"]
        "Local_Testing"["Local Testing"]
        "Code_Quality"["Code Quality"]
    end

    subgraph "Code_Entity_Space"
        "PIP_EDITABLE"["pip install -e .[full]"]
        "PYTEST"["pytest tests/test_policy.py"]
        "RUFF"["ruff check --select E,F,W"]
        "AGENT_OS"["agent-os/[dev]"]
        "AGENT_MESH"["agent-mesh/[dev]"]
        "DOCKER_COMPOSE"["docker-compose.yml"]
    end

    "Development_Environment" --- "PIP_EDITABLE"
    "Development_Environment" --- "AGENT_OS"
    "Development_Environment" --- "AGENT_MESH"
    "Development_Environment" --- "DOCKER_COMPOSE"
    "Local_Testing" --- "PYTEST"
    "Code_Quality" --- "RUFF"
```

**Sources:** [CONTRIBUTING.md:32-92](), [.github/copilot-instructions.md:36-94](), [.github/workflows/publish-containers.yml:48-78]()

---

## 3. CI/CD and AI PR Review Pipelines

The toolkit utilizes a sophisticated CI pipeline that runs specialized agents and security scanners to guide contributors.

### 3.1 Continuous Integration (CI)
The primary CI workflow triggers on push to `main` and pull requests [.github/workflows/ci.yml:1-7](). It uses a `paths-filter` to dynamically determine which language-specific jobs (Python, .NET, TS, Rust, Go) to run based on modified files [.github/workflows/ci.yml:36-141]().

### 3.2 AI-Augmented Workflows
The toolkit employs AI agents to automate high-toil review tasks:
*   **code-reviewer**: Best practices and architectural alignment [.github/copilot-instructions.md:106-114]().
*   **security-scanner**: Scans for OWASP Agentic Top 10 risks, prompt injection, and sandbox escapes [.github/copilot-instructions.md:160-165]().
*   **breaking-change-detector**: Monitors public API surface changes [.github/copilot-instructions.md:109-111]().
*   **docs-sync-checker**: Ensures `mkdocs` and `AGENTS.md` files are updated alongside code [.github/workflows/docs.yml:1-14]().

### 3.3 Supply Chain and Security Scanning
*   **CodeQL**: Runs weekly and on PRs for Python and JS/TS [.github/workflows/codeql.yml:1-45]().
*   **SBOM**: Generates SPDX and CycloneDX manifests for every release using `anchore/sbom-action` [.github/workflows/sbom.yml:25-40]().
*   **OpenSSF Scorecard**: Monitors repository security posture [.github/workflows/scorecard.yml:1-40]().

**Sources:** [.github/workflows/ci.yml:1-141](), [.github/workflows/codeql.yml:1-45](), [.github/workflows/sbom.yml:1-78](), [.github/workflows/scorecard.yml:1-40]()

---

## 4. Release Engineering and Publishing

The toolkit uses a split CI/CD lifecycle: builds occur in GitHub Actions, while publishing to official registries (PyPI, npm, NuGet) is orchestrated via Azure DevOps for ESRP compliance.

### 4.1 Publishing Pipeline
The `Publish Packages` workflow generates a `release-manifest.json` [.github/workflows/publish.yml:30-44]() which is consumed by the ESRP pipeline [.github/pipelines/esrp-publish.yml:2-16]().
*   **Python**: Published via ESRP to PyPI [.github/pipelines/esrp-publish.yml:68-103]().
*   **npm**: Published via ESRP to npmjs.org [.github/pipelines/esrp-publish.yml:104-133]().
*   **NuGet**: Published via ESRP for .NET SDK [.github/pipelines/esrp-publish.yml:207-220]().

### 4.2 Attestation and Provenance
Releases include Sigstore-based build provenance attestations [.github/workflows/publish.yml:148-149]() and SBOM attestations [.github/workflows/sbom.yml:41-47]().

**Sources:** [.github/workflows/publish.yml:1-162](), [.github/pipelines/esrp-publish.yml:1-220](), [.github/workflows/sbom.yml:1-78]()

---

## 5. Contributor Reputation and Governance

### 5.1 Contributor Reputation Check
The toolkit evaluates non-maintainer contributors for signals of coordinated inauthentic behavior [.github/workflows/contributor-check.yml:33-43](). This uses `scripts/contributor_check_action.py` to aggregate risk based on account age, activity patterns, and cross-repo activity [.github/copilot-instructions.md:162-165]().

### 5.2 Maintainership
Maintainer roles are earned through merit-based advancement [GOVERNANCE.md:9-9]().
*   **Reviewer**: 3+ merged PRs and active participation for 1+ month [GOVERNANCE.md:22-22]().
*   **Maintainer**: 5+ merged PRs and sustained contribution for 2+ months [GOVERNANCE.md:27-28](). Maintainers are the code owners listed in `.github/CODEOWNERS` [GOVERNANCE.md:38-38]().

**Governance and Review Logic**
```mermaid
graph TD
    "PR_OPEN"["PR Opened"] --> "CODEOWNERS_GATE"["CODEOWNERS Review Required"]
    "PR_OPEN" --> "CONTRIBUTOR_CHECK"["Contributor Reputation Check"]
    
    subgraph "CI_Quality_Gates"
        "CI_TESTS"["CI.yml (Tests/Lint)"]
        "SBOM_GEN"["SBOM Generation"]
        "CODEQL"["CodeQL Analysis"]
    end

    "CODEOWNERS_GATE" --> "MAINTAINER_APPROVAL"["Maintainer Approval"]
    "CONTRIBUTOR_CHECK" -- "High Risk" --> "BLOCK_MERGE"["Manual Triage Required"]
    "CI_TESTS" -- "Pass" --> "MAINTAINER_APPROVAL"
    "MAINTAINER_APPROVAL" --> "MERGE_TO_MAIN"["Merge to main"]
```

**Sources:** [GOVERNANCE.md:1-114](), [.github/CODEOWNERS:1-11](), [.github/workflows/contributor-check.yml:1-102](), [CONTRIBUTING.md:1-168]()

---

# Page: Project Governance and Maintainers

# Project Governance and Maintainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [docs/ADOPTERS.md](docs/ADOPTERS.md)
- [docs/COMMUNITY.md](docs/COMMUNITY.md)
- [docs/GOVERNANCE.md](docs/GOVERNANCE.md)
- [docs/MAINTAINERS.md](docs/MAINTAINERS.md)
- [docs/compliance/eu-ai-act-checklist.md](docs/compliance/eu-ai-act-checklist.md)
- [docs/proposals/LFAI-PROPOSAL.md](docs/proposals/LFAI-PROPOSAL.md)
- [docs/proposals/OWASP-ASI-PROPOSAL.md](docs/proposals/OWASP-ASI-PROPOSAL.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [scripts/cluster_detect.py](scripts/cluster_detect.py)
- [scripts/contributor_check.py](scripts/contributor_check.py)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/contributor_check_allowlist.json](scripts/contributor_check_allowlist.json)
- [scripts/credential_audit.py](scripts/credential_audit.py)
- [scripts/tests/test_contributor_check.py](scripts/tests/test_contributor_check.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)
- [scripts/tests/test_contributor_dampening.py](scripts/tests/test_contributor_dampening.py)
- [scripts/tests/test_contributor_scenarios.py](scripts/tests/test_contributor_scenarios.py)
- [scripts/tests/test_credential_audit.py](scripts/tests/test_credential_audit.py)

</details>



The Agent Governance Toolkit operates under a meritocratic governance model designed to ensure the safety, stability, and vendor-neutrality of the ecosystem. This page details the roles within the community, the technical charter, the automated reputation systems used to vet contributors, and the security-sensitive paths protected by explicit maintainer oversight.

## 1. Governance Model and Roles

The project follows a tiered participation model where responsibilities and privileges are earned through sustained contribution. Decisions are made through "rough consensus," with the Project Lead acting as a tie-breaker when necessary [GOVERNANCE.md:42-53]().

### 1.1 Community Roles

| Role | Responsibility | Requirement for Advancement |
| :--- | :--- | :--- |
| **Contributor** | Submits PRs, files issues, participates in discussions. | Sign CLA/DCO and follow Code of Conduct [GOVERNANCE.md:14-16](). |
| **Reviewer** | Provides technical feedback and approves PRs in specific areas. | 3+ merged PRs in a package + 1 month active triage [GOVERNANCE.md:18-22](). |
| **Maintainer** | Write access, merges PRs, sets technical direction. | 5+ merged PRs + 2+ months activity + nomination [GOVERNANCE.md:24-28](). |
| **Project Lead** | Final arbiter for disputes, represents project externally. | Appointed/Elected per governance rules [GOVERNANCE.md:30-32](). |

### 1.2 Technical Steering Committee (TSC) and Decision-Making
The project operates under a [Technical Charter](CHARTER.md) that defines the TSC structure and amendment process [GOVERNANCE.md:95-98](). Significant changes to architecture, public APIs, or the security model require rough consensus with a quorum of 50% of maintainers [GOVERNANCE.md:83-90](). Maintainers are required to disclose conflicts of interest and recuse themselves from relevant votes [GOVERNANCE.md:73-81](). Succession planning ensures continuity, requiring a supermajority (2/3) for Project Lead election [GOVERNANCE.md:58-71]().

Current maintainers include representatives from Microsoft, MythologIQ, Dayos, and Robert Half Inc. [MAINTAINERS.md:9-24]().

**Sources:** [GOVERNANCE.md:1-114](), [MAINTAINERS.md:1-55](), [CONTRIBUTING.md:1-165]()

---

## 2. Contributor Reputation and Vetting

To protect against "coordinated inauthentic behavior" and supply chain attacks, the toolkit employs a specialized reputation checking system to vet contributors before they gain influence over security-sensitive code.

### 2.1 Reputation Signals (`contributor_check.py`)
The `contributor_check.py` script evaluates GitHub profiles for signals of coordinated inauthentic behavior: account-shape anomalies, cross-repo spray, and network coordination [scripts/contributor_check.py:4-9]().

**Key Detection Functions:**
*   `check_account_shape()`: Analyzes account age, repo velocity (e.g., >0.5 repos/day), and follower/following ratios [scripts/contributor_check.py:147-207]().
*   `check_spray_pattern()`: Detects if a contributor is "spraying" similar PRs or issues across many repositories [scripts/contributor_check.py:28-28]().
*   `compute_risk()`: Categorizes users as LOW, MEDIUM, or HIGH risk based on signal counts [scripts/contributor_check.py:137-144]().

### 2.2 Reputation Check Workflow
The `contributor-check.yml` workflow automates vetting for every new PR or issue from a non-maintainer [.github/workflows/contributor-check.yml:4-7](). It uses a `gate` job to resolve repository RBAC, exempting users with `admin` or `maintain` roles from the check [.github/workflows/contributor-check.yml:33-69]().

### 2.3 Cluster Detection (`cluster_detect.py`)
The `cluster_detect.py` script identifies "cluster" accounts by analyzing shared characteristics across multiple users, such as shared forks or synchronized filing patterns. It categorizes the cluster risk as HIGH if it contains ≥5 accounts and ≥8 edges [scripts/cluster_detect.py:4-139]().

**Reputation System Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Suspicious_Contributor"["Suspicious Contributor"]
        "Account_Farming"["Account Farming"]
        "Credential_Laundering"["Credential Laundering"]
        "Coordinated_Inauthentic_Behavior"["Coordinated Inauthentic Behavior"]
        "Batch_Account_Creation"["Batch Account Creation"]
    end

    subgraph "Code_Entity_Space"
        "contributor_check_py"["scripts/contributor_check.py"]
        "credential_audit_py"["scripts/credential_audit.py"]
        "cluster_detect_py"["scripts/cluster_detect.py"]
        
        "check_account_shape"["check_account_shape()"]
        "check_spray_pattern"["check_spray_pattern()"]
        "compute_risk"["compute_risk()"]
        "search_issues"["_search_issues()"]
        "batch_naming"["_check_batch_naming()"]
        "shared_forks"["detect_shared_forks()"]
        "risk_level"["risk_level()"]
    end

    "Suspicious_Contributor" --> "contributor_check_py"
    "Account_Farming" --> "check_account_shape"
    "Credential_Laundering" --> "credential_audit_py"
    "Coordinated_Inauthentic_Behavior" --> "cluster_detect_py"
    "Batch_Account_Creation" --> "batch_naming"

    "contributor_check_py" --> "check_account_shape"
    "contributor_check_py" --> "check_spray_pattern"
    "contributor_check_py" --> "compute_risk"
    "check_spray_pattern" --> "_search_issues"

    "cluster_detect_py" --> "shared_forks"
    "cluster_detect_py" --> "risk_level"
```

**Sources:** [scripts/contributor_check.py:1-210](), [.github/workflows/contributor-check.yml:1-102](), [scripts/cluster_detect.py:1-139](), [scripts/tests/test_contributor_check.py:1-196]()

---

## 3. Security-Sensitive Paths and CI Automation

The project enforces strict oversight for security-critical components and utilizes automated checks for compliance and safety.

### 3.1 Maintainer Approval Gate
Every pull request requires an approving review from a maintainer listed in `.github/CODEOWNERS` [.github/CODEOWNERS:1-10](). This is enforced via branch protection and the "Protect" ruleset [.github/CODEOWNERS:3-6](). Only the Project Lead can bypass this requirement [.github/CODEOWNERS:8]().

### 3.2 Automated Compliance Checks
The toolkit includes automated scanning for regulatory alignment. The `compliance_checker.py` utility classifies agent profiles into risk tiers (Unacceptable, High, Limited, Minimal) based on domain and capability analysis [docs/compliance/eu-ai-act-checklist.md:46-53]().

**Governance Control Flow**
```mermaid
graph TD
    subgraph "CI_CD_Pipeline"
        "CC_workflow"["contributor-check.yml"]
        "DCO_workflow"["dco.yml"]
        "SCAN_action"["Security Scanner Action"]
    end

    subgraph "Code_Enforcement"
        "CODEOWNERS_file"["CODEOWNERS"]
        "SIGN_req"["DCO Sign-off requirement"]
        "POL_verify"["Policy Integrity Verification"]
    end

    subgraph "Maintainer_Roles"
        "M1"["@MohammadHaroonAbuomar"]
        "M2"["@liamcrumm"]
        "PL"["@imran-siddique (Lead)"]
    end

    "CC_workflow" -- "Vets Reputation" --> "CODEOWNERS_file"
    "DCO_workflow" -- "Verifies Identity" --> "SIGN_req"
    "CODEOWNERS_file" -- "Requires Review From" --> "M1"
    "CODEOWNERS_file" -- "Requires Review From" --> "M2"
    "PL" -- "Dispute Resolution" --> "CODEOWNERS_file"
```

**Sources:** [.github/CODEOWNERS:1-11](), [docs/compliance/eu-ai-act-checklist.md:1-112](), [GOVERNANCE.md:38-39]()

---

## 4. Release and Supply Chain Process

### 4.1 Developer Certificate of Origin (DCO)
Every commit must include a `Signed-off-by` trailer certifying the right to submit code under the project's license [CONTRIBUTING.md:11-15](). To sign off, contributors use the `git commit -s` flag [CONTRIBUTING.md:17-21](). A CI check verifies this trailer for all commits in a pull request [CONTRIBUTING.md:24]().

### 4.2 Release Management
Releases follow [Semantic Versioning](https://semver.org/) and are documented in `RELEASE.md` [GOVERNANCE.md:91-93](). The release process is automated via GitHub Actions with trusted publishing and SLSA build provenance [GOVERNANCE.md:93](). Package maintainers have specific publish rights to registries like PyPI, npm, NuGet, and crates.io [MAINTAINERS.md:25-34]().

**Sources:** [CONTRIBUTING.md:11-25](), [GOVERNANCE.md:91-93](), [MAINTAINERS.md:25-34]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [agent-governance-copilot-cli/lib/cli.mjs](agent-governance-copilot-cli/lib/cli.mjs)
- [agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed](agent-governance-python/agentmesh-integrations/openshell-skill/openshell_agentmesh/py.typed)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [agent-governance-rust/Cargo.lock](agent-governance-rust/Cargo.lock)
- [agent-governance-rust/Cargo.toml](agent-governance-rust/Cargo.toml)
- [agent-governance-rust/README.md](agent-governance-rust/README.md)
- [agent-governance-rust/agentmesh-mcp/Cargo.toml](agent-governance-rust/agentmesh-mcp/Cargo.toml)
- [agent-governance-rust/agentmesh/Cargo.toml](agent-governance-rust/agentmesh/Cargo.toml)
- [agent-governance-rust/agentmesh/src/audit.rs](agent-governance-rust/agentmesh/src/audit.rs)
- [agent-governance-rust/agentmesh/src/control_support.rs](agent-governance-rust/agentmesh/src/control_support.rs)
- [agent-governance-rust/agentmesh/src/governance_support.rs](agent-governance-rust/agentmesh/src/governance_support.rs)
- [agent-governance-rust/agentmesh/src/identity.rs](agent-governance-rust/agentmesh/src/identity.rs)
- [agent-governance-rust/agentmesh/src/integration_support.rs](agent-governance-rust/agentmesh/src/integration_support.rs)
- [agent-governance-rust/agentmesh/src/lib.rs](agent-governance-rust/agentmesh/src/lib.rs)
- [agent-governance-rust/agentmesh/src/regex_cache.rs](agent-governance-rust/agentmesh/src/regex_cache.rs)
- [agent-governance-typescript/package-lock.json](agent-governance-typescript/package-lock.json)
- [agent-governance-typescript/package.json](agent-governance-typescript/package.json)
- [agent-governance-typescript/src/encryption/ratchet.ts](agent-governance-typescript/src/encryption/ratchet.ts)
- [agent-governance-typescript/src/encryption/x3dh.ts](agent-governance-typescript/src/encryption/x3dh.ts)
- [agent-governance-typescript/tests/encryption.test.ts](agent-governance-typescript/tests/encryption.test.ts)
- [docs/COMPARISON.md](docs/COMPARISON.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md)
- [docs/adr/0011-additive-policy-check-contract.md](docs/adr/0011-additive-policy-check-contract.md)
- [docs/compliance/nist-ai-rmf-alignment.md](docs/compliance/nist-ai-rmf-alignment.md)
- [docs/compliance/owasp-llm-top10-mapping.md](docs/compliance/owasp-llm-top10-mapping.md)
- [docs/compliance/soc2-mapping.md](docs/compliance/soc2-mapping.md)
- [docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md](docs/dependency-audits/2026-06-03-js-yaml-4.2.0-ts-sdk.md)
- [docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md](docs/dependency-audits/2026-06-03-typescript-eslint-parser-8.60.1-ts-sdk.md)
- [docs/dependency-audits/2026-06-09-types-node-25.9.2.md](docs/dependency-audits/2026-06-09-types-node-25.9.2.md)
- [docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md](docs/dependency-audits/2026-06-09-typescript-eslint-parser-8.61.0-typescript.md)
- [docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md](docs/dependency-audits/2026-06-11-cedar-policy-4.11.1.md)
- [docs/dependency-audits/2026-06-11-regex-1.12.4.md](docs/dependency-audits/2026-06-11-regex-1.12.4.md)
- [docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md](docs/dependency-audits/2026-06-11-types-node-25.9.3-typescript.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/i18n/README.ja.md](docs/i18n/README.ja.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [docs/i18n/quickstart.ja.md](docs/i18n/quickstart.ja.md)
- [docs/i18n/quickstart.zh-CN.md](docs/i18n/quickstart.zh-CN.md)
- [docs/modern-agent-architecture-overview.md](docs/modern-agent-architecture-overview.md)
- [docs/packages/index.md](docs/packages/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/comparison.md](docs/reference/comparison.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/reference/nist-rfi-mapping.md](docs/reference/nist-rfi-mapping.md)
- [docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md](docs/security/audits/2026-06-22-x3dh-kdf-spec-fix.md)
- [docs/security/owasp-compliance.md](docs/security/owasp-compliance.md)
- [docs/specs/AGENTMESH-WIRE-1.0.md](docs/specs/AGENTMESH-WIRE-1.0.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [docs/tutorials/README.md](docs/tutorials/README.md)
- [docs/tutorials/index.md](docs/tutorials/index.md)
- [docs/tutorials/retrofit-governance.md](docs/tutorials/retrofit-governance.md)
- [examples/quickstart/retrofit_governed.py](examples/quickstart/retrofit_governed.py)
- [mkdocs.yml](mkdocs.yml)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)

</details>



This page provides a comprehensive reference for the domain-specific terminology, architectural components, and acronyms used throughout the Agent Governance Toolkit (AGT). It bridges the gap between high-level governance concepts and their technical implementation in the codebase.

## Core Concepts

### Policy Engine
The primary subsystem responsible for deterministic evaluation of agent actions against defined rules. It operates with sub-millisecond latency (<0.1ms) to ensure governance does not become a performance bottleneck [README.md:53-55]().

*   **Implementation**: Defined in `agent_os.policies.PolicyEvaluator` [README.md:126-129]() and provided by the `agent-governance-toolkit-core` package [CHANGELOG.md:29]().
*   **Data Flow**: Intercepts tool calls and resource access requests via the `govern()` wrapper [README.md:87-90](), returning a `PolicyDecision` [agent-governance-rust/agentmesh/src/lib.rs:131-133]() based on `PolicyRule` criteria [README.md:157-168]().
*   **Backends**: Supports native YAML/JSON rules, Open Policy Agent (Rego) via `regorus` [agent-governance-rust/Cargo.toml:25](), and Amazon Cedar via `cedar-policy` [agent-governance-rust/Cargo.toml:17]().
*   **ACS Integration**: The Agent Control Specification (ACS) acts as the v5.0 policy layer, providing a stateless, deterministic Policy Decision Point (PDP) across the agent loop [CHANGELOG.md:17]().

### Agent Identity (DID)
A zero-trust identity model where every agent is assigned a Decentralized Identifier (DID). Identities are backed by Ed25519 cryptographic keypairs [agent-governance-rust/agentmesh/src/lib.rs:82]().

*   **Implementation**: `AgentIdentity` class in Rust [agent-governance-rust/agentmesh/src/lib.rs:82](), Python, and TypeScript [agent-governance-typescript/package.json:2-4]().
*   **Lifecycle**: Managed by the `LifecycleManager` module, covering birth-to-retirement states [agent-governance-rust/agentmesh/src/lib.rs:102]().
*   **Verification**: Supports Microsoft Entra Agent ID bridge with JWT verification [CHANGELOG.md:37]().

### Execution Rings
A 4-tier privilege model (Ring 0 to Ring 3) used to isolate agent execution based on trust scores. Ring 0 represents the highest privilege (Root), while Ring 3 is a restricted sandbox [agent-governance-rust/agentmesh/src/lib.rs:123]().

*   **Implementation**: Managed by the `RingEnforcer` class [agent-governance-rust/agentmesh/src/lib.rs:123]().
*   **Security**: Includes command denylist enforcement in `check_command()` to prevent shell injection [CHANGELOG.md:21]().

### IATP (Identity and Access Trust Protocol)
The control plane protocol used for inter-agent trust negotiation. It facilitates the exchange of trust signals and handles the cryptographic handshake [agent-governance-rust/agentmesh/src/lib.rs:125-129]().

*   **Implementation**: Handled by `TrustHandshake` [agent-governance-rust/agentmesh/src/lib.rs:128]().
*   **Trust Scoring**: Managed by `TrustManager` [agent-governance-rust/agentmesh/src/lib.rs:124]() on a 0-1000 scale [agent-governance-rust/agentmesh/src/lib.rs:132]().

---

## Mapping: Natural Language to Code Entities

### Diagram 1: Governance Execution Flow
This diagram shows how a "Tool Call" is intercepted and processed by specific code entities, including the v5.0 ACS layer and sandboxing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentAction"]
        B["GovernanceCheck"]
        C["SandboxIsolation"]
    end

    subgraph "CodeEntitySpace"
        A -->|"govern()"| D["agentmesh.governance.govern"]
        D -->|"evaluate()"| E["agent_os.policies.PolicyEvaluator"]
        E -->|"ACS_PDP"| ACS["agt_core_engine"]
        ACS -->|"PolicyRule"| F["agentmesh.governance_support.OrgPolicyRule"]
        F --> G{"PolicyDecision"}
        G -->|"allowed=True"| H["agent_sandbox.base.SandboxProvider"]
        H -->|"execute()"| J["agent_sandbox.nono_provider.NonoSandboxProvider"]
    end

    G -->|"allowed=False"| I["GovernanceDenied"]
```
**Sources**: [README.md:87-92](), [agent-governance-rust/agentmesh/src/lib.rs:103-133](), [CHANGELOG.md:17-20]().

### Diagram 2: Identity and Trust Handshake
This diagram maps the "Trust Handshake" concept to the underlying cryptographic and registry implementations, including the TEE abstraction.

```mermaid
graph LR
    subgraph "TrustConcepts"
        TH["TrustHandshake"]
        ID["AgentIdentity"]
        TS["TrustStore"]
        TEE["SecureKeyStore"]
    end

    subgraph "CodeImplementation"
        TH --- TH_C["agentmesh.trust_support.TrustHandshake"]
        ID --- ID_C["agentmesh.identity.AgentIdentity"]
        TS --- TS_C["agentmesh.identity_support.KeyStore"]
        TEE --- TEE_C["agentmesh.identity_support.TEEKeyHandle"]
    end

    TH_C -->|"verify()"| ID_C
    TH_C -->|"load_keys()"| TS_C
    TS_C -->|"secure_storage"| TEE_C
```
**Sources**: [agent-governance-rust/agentmesh/src/lib.rs:82-90](), [agent-governance-rust/agentmesh/src/lib.rs:128](), [CHANGELOG.md:35]().

---

## Technical Terms & Acronyms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **A2A** | Agent-to-Agent communication protocol for task negotiation. | [agent-governance-rust/agentmesh/src/lib.rs:127]() |
| **ACS** | Agent Control Specification; the stateless, deterministic policy decision runtime. | [CHANGELOG.md:17]() |
| **ATR** | Agent Tool Registry; for decentralized tool discovery and sandboxed execution. | [agent-governance-rust/agentmesh/src/lib.rs:126]() |
| **DIB** | Decision Bill of Materials; reconstruction of full decision context. | [docs/tutorials/index.md:42]() |
| **IATP** | Identity and Access Trust Protocol; handles the trust handshake. | [agent-governance-rust/agentmesh/src/lib.rs:128]() |
| **MCP** | Model Context Protocol; used for tool-calling and resource access. | [agent-governance-rust/agentmesh/src/lib.rs:43-45]() |
| **Saga** | Orchestration pattern for multi-step transactions with compensation. | [agent-governance-rust/agentmesh/src/lib.rs:61]() |
| **SLO** | Service Level Objective; used to track reliability and error budgets. | [agent-governance-rust/agentmesh/src/lib.rs:66-67]() |
| **SVID** | SPIFFE Verifiable Identity Document; used for agent authentication. | [agent-governance-rust/agentmesh/src/lib.rs:89]() |
| **TEE** | Trusted Execution Environment; used for attested key management. | [CHANGELOG.md:35]() |

**Sources**: [agent-governance-rust/agentmesh/src/lib.rs:43-129](), [CHANGELOG.md:17-35](), [docs/tutorials/index.md:42]().

---

## Package Roles

The toolkit is organized into a mono-repo with specialized packages, each serving a distinct governance role.

| Package Name | Language/Stack | Primary Responsibility |
| :--- | :--- | :--- |
| **Agent OS** | Python | Core kernel evaluating policies and intercepting tool calls [CHANGELOG.md:24](). |
| **Agent Mesh** | Rust/TS/Go | Nervous system providing identity, trust, and relay [agent-governance-rust/agentmesh/src/lib.rs:4-8](). |
| **Agent Runtime** | Python/Rust | Orchestration layer for execution and sandboxing [CHANGELOG.md:29](). |
| **Agent SRE** | Python/.NET | Reliability engineering: SLOs, circuit breakers, and health reporting [agent-governance-rust/agentmesh/src/lib.rs:63-67](). |
| **Agent CLI** | Python | Unified CLI (`agt`) for verification and policy linting [CHANGELOG.md:29](). |
| **Agent Discovery**| Rust/Python | Shadow AI discovery across processes and repositories [agent-governance-rust/agentmesh/src/lib.rs:91-94](). |
| **Agent Hypervisor**| Python/Rust | Supervisor for sessions and privilege rings [agent-governance-rust/agentmesh/src/lib.rs:123](). |
| **Agent Sandbox** | Python | Execution isolation providers (Docker, Nono/Landlock, ACA) [CHANGELOG.md:20](). |

**Sources**: [CHANGELOG.md:20-30](), [agent-governance-rust/agentmesh/src/lib.rs:4-123]().