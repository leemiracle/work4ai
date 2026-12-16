<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 15 Agent Discovery · fetched 2026-11-16 -->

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

