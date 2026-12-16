<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 3 Agent OS Kernel · fetched 2026-11-16 -->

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

