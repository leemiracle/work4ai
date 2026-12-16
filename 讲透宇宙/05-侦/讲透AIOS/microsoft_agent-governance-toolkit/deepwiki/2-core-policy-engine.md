<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 2 Core Policy Engine · fetched 2026-11-16 -->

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

