<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 5 Agent Hypervisor and Runtime · fetched 2026-11-16 -->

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

