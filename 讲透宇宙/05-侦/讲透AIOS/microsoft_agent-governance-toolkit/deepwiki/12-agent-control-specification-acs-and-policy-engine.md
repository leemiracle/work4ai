<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 12 Agent Control Specification (ACS) and Policy Engine · fetched 2026-11-16 -->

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

