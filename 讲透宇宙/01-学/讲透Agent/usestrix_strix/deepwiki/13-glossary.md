<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 13 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/instructions.mdx](docs/usage/instructions.mdx)
- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [strix/runtime/deferred_session.py](strix/runtime/deferred_session.py)
- [strix/runtime/session_manager.py](strix/runtime/session_manager.py)
- [strix/skills/custom/dependency_cve_scanning.md](strix/skills/custom/dependency_cve_scanning.md)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [strix/tools/finish/tool.py](strix/tools/finish/tool.py)
- [strix/tools/reporting/tool.py](strix/tools/reporting/tool.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_deferred_session.py](tests/test_deferred_session.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_local_sources.py](tests/test_local_sources.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_reporting_fields.py](tests/test_reporting_fields.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_session_entries.py](tests/test_session_entries.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the Strix codebase. It serves as a comprehensive reference for engineers to understand how high-level security concepts map to specific code entities and data flows across the system.

## Purpose and Scope

Strix is an autonomous AI penetration testing platform built around a multi-agent graph, a containerized execution sandbox, and specialized security skill packs. This page provides definitive technical definitions, implementation details, and code pointers for core architectural primitives, runtime mechanics, analysis scopes, and reporting artifacts.

---

## Core Architecture & Coordination Terms

### Graph of Agents
The multi-agent collaboration model in Strix where a root orchestrator agent (`strix`) spawns and manages child specialist agents (e.g., reconnaissance, exploitation, analysis) to tackle large security assessments collaboratively [strix/core/agents.py:56-72]().
*   **Implementation**: Coordinated centrally via `AgentCoordinator` and driven by agent-to-agent communication tools [strix/core/agents.py:56-72](), [strix/tools/agents_graph/tools.py:117-176]().
*   **Sources**: [strix/core/agents.py:56-72](), [strix/tools/agents_graph/tools.py:117-176]()

### Agent Coordinator
The central state manager and registry for the agent graph. It maintains parent-child topologies, agent statuses, mailboxes, and synchronization locks.
*   **Implementation**: `AgentCoordinator` class in [strix/core/agents.py:56-72]().
*   **Key Responsibilities**: Tracking `statuses` (`running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused`), managing `wait_kinds`, delivering inter-agent messages, and persisting snapshot states to disk [strix/core/agents.py:56-72]().
*   **Sources**: [strix/core/agents.py:56-72]()

### WaitKind
An enumeration categorizing why an agent has parked or entered a waiting state, dictating how the scheduler resumes it.
*   **Definition**: `WaitKind = Literal["user", "agents", "stalled"]` in [strix/core/agents.py:38-38]().
*   **Usage**: Determines whether an agent is waiting on external user input (`user`), on peer subagents (`agents`), or has stalled (`stalled`).
*   **Sources**: [strix/core/agents.py:38-38]()

### Turn Guard & Agent Loop
The fundamental execution loop governing individual agent inference turns, tool execution, error recovery, and compaction.
*   **Implementation**: `run_agent_loop` in [strix/core/execution.py:1-42]().
*   **Turn Guard**: Mechanisms within the model wrapper and execution loop that protect against runaway tool calls, content guardrails, and model refusals [strix/core/execution.py:178-190]().
*   **Sources**: [strix/core/execution.py:1-42](), [strix/core/execution.py:178-190]()

---

## Sandbox & Runtime Environment Terms

### Sandbox Session & Docker Client
The isolated containerized execution environment where agents run shell commands, interact with browsers, and execute tools against targets.
*   **Implementation**: Managed via `open_agent_session` in [strix/core/sessions.py:32-39]() and `StrixDockerSandboxClient` in [strix/runtime/docker_client.py:1-10]().
*   **Capabilities**: Configured with raw socket capabilities (`NET_ADMIN`, `NET_RAW`) for tools like `nmap`, along with log rotation and resource limits.
*   **Sources**: [strix/core/sessions.py:32-39]()

### Caido Proxy Sidecar
An embedded HTTP/HTTPS proxy and interception engine running inside the sandbox container used for inspecting, modifying, and replaying web traffic during application tests.
*   **Implementation**: Bootstrapped via `caido_bootstrap` and handled within container sessions [strix/runtime/caido_bootstrap.py:1-10]().
*   **Sources**: [strix/runtime/caido_bootstrap.py:1-10]()

### MCP (Model Context Protocol)
The protocol integration layer allowing Strix agents to discover and invoke external Model Context Protocol servers and tools.
*   **Implementation**: Configured via `mcp-servers.json` and managed through client sessions that expose external tools directly to the agent tool catalog [tests/test_reporting_fields.py:77-85]().
*   **Sources**: [tests/test_reporting_fields.py:77-85]()

---

## Scope, Analysis & Intelligence Terms

### Diff-Scope
Target analysis scoping strategy that adjusts the assessment boundary based on git diffs or file selectors (`auto`, `diff`, `full`), optimizing agent focus on newly modified or relevant code paths.
*   **Implementation**: Integrated into target inference and workspace staging modules [strix/core/inputs.py:39-56]().
*   **Sources**: [strix/core/inputs.py:39-56]()

### Reachability
Static and dynamic usage analysis verifying whether a vulnerable dependency or code pattern is actually reachable via application call paths.
*   **Implementation**: Documented in dependency scanning playbooks [strix/skills/custom/dependency_cve_scanning.md:1-20]() and recorded via structured `reachability` fields in vulnerability reports [tests/test_reporting_fields.py:105-141]().
*   **Sources**: [strix/skills/custom/dependency_cve_scanning.md:1-20](), [tests/test_reporting_fields.py:105-141]()

### Contextual CVSS
CVSS v3.1 scoring adjusted or contextualized with specific environmental metrics, reachability assessments, and counterevidence fields.
*   **Implementation**: Calculated using the `cvss` library inside reporting tools [strix/tools/reporting/tool.py:135-154]() and tested in [tests/test_reporting_fields.py:105-141]().
*   **Sources**: [strix/tools/reporting/tool.py:135-154](), [tests/test_reporting_fields.py:105-141]()

### Dedupe Model
A specialized deduplication mechanism that compares newly discovered findings against existing reports using signature matching, dependency identity rules, and LLM-assisted judge prompts to prevent duplicate vulnerability reporting.
*   **Implementation**: `check_duplicate` and `_check_dependency_duplicate` in [strix/report/dedupe.py:1-20]() (referenced via [tests/test_reporting_fields.py:12-16]()).
*   **Sources**: [strix/report/dedupe.py:1-20](), [tests/test_reporting_fields.py:12-16]()

---

## Tooling & Output Terms

### Spill Writer (Output Store)
Mechanism for bounding large tool outputs, spilling excess content to workspace files, and returning truncated summaries to the agent context window to preserve token limits.
*   **Implementation**: Managed across tool execution modules and state writers [strix/tools/reporting/tool.py:1-10]().
*   **Sources**: [strix/tools/reporting/tool.py:1-10]()

### Run Artifacts
The structured bundle of files generated in `strix_runs/<run-name>/` during and after a scan execution.
*   **Contents**: Includes `penetration_test_report.md`, `vulnerabilities/*.md`, `vulnerabilities.json`, `vulnerabilities.csv`, `findings.sarif`, and `run.json`.
*   **Implementation**: Written via artifact writers in [strix/report/writer.py:1-20]().
*   **Sources**: [strix/report/writer.py:1-20]()

### SARIF (Static Analysis Results Interchange Format)
Standardized JSON-based interchange format (SARIF 2.1.0) used by Strix to export vulnerability findings mapped to STRIDE and security taxonomies for CI/CD pipeline integration.
*   **Implementation**: Generated during the reporting phase [strix/report/writer.py:1-20]().
*   **Sources**: [strix/report/writer.py:1-20]()

---

## System Mapping: Natural Language to Code Entities

### Scan Execution & Agent Loop Architecture
This diagram maps high-level scan execution concepts to their concrete Python implementations in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLScan["User Security Scan"]
        NLLoop["Agent Execution Turn"]
    end

    subgraph "CodeEntitySpace"
        CLI["strix.interface.main:main()"] --> Runner["strix.core.runner:run_strix_scan()"]
        Runner --> Loop["strix.core.execution:run_agent_loop()"]
        Loop --> Coord["strix.core.agents:AgentCoordinator"]
        Loop --> Compaction["strix.llm.compaction:maybe_compact()"]
    end

    NLScan --> CLI
    NLLoop --> Loop
```
**Sources**: [strix/core/execution.py:1-42](), [strix/core/agents.py:56-72]()

### Vulnerability Reporting & Deduplication Pipeline
This diagram bridges vulnerability discovery concepts to the underlying reporting and deduplication code modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLPoc["Vulnerability Discovery & PoC"]
        NLDedupe["Duplicate Finding Check"]
        NLSarif["SARIF / Report Export"]
    end

    subgraph "CodeEntitySpace"
        Tool["strix.tools.reporting.tool:_do_create()"] --> State["strix.report.state:ReportState"]
        State --> Dedupe["strix.report.dedupe:check_duplicate()"]
        State --> Writer["strix.report.writer:write_run_record()"]
        Writer --> SarifExport["SARIF & Markdown Export"]
    end

    NLPoc --> Tool
    NLDedupe --> Dedupe
    NLSarif --> Writer
```
**Sources**: [strix/tools/reporting/tool.py:105-141](), [strix/report/writer.py:1-20](), [tests/test_reporting_fields.py:12-16]()

---

## Consolidated Terminology Reference

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Graph of Agents** | Collaborative multi-agent network with root and subagents. | [strix/core/agents.py:56-72]() |
| **AgentCoordinator** | Central registry managing graph state, mailboxes, and statuses. | [strix/core/agents.py:56-72]() |
| **WaitKind** | Reason why an agent is parked (`user`, `agents`, `stalled`). | [strix/core/agents.py:38-38]() |
| **Turn Guard** | Safeguards preventing runaway turns, guardrail errors, and tool misuse. | [strix/core/execution.py:178-190]() |
| **Sandbox Session** | Isolated container environment running target code and security tools. | [strix/core/sessions.py:32-39]() |
| **Caido Proxy** | Embedded HTTP proxy sidecar for traffic interception and replay. | [strix/runtime/caido_bootstrap.py:1-10]() |
| **MCP** | Model Context Protocol integration exposing external tool servers. | [tests/test_reporting_fields.py:77-85]() |
| **Diff-Scope** | Scoping strategy filtering analysis by git diffs or file subsets. | [strix/core/inputs.py:39-56]() |
| **Reachability** | Verification of whether vulnerable code paths are called by the app. | [strix/skills/custom/dependency_cve_scanning.md:1-20]() |
| **Contextual CVSS** | CVSS v3.1 base scoring combined with environmental metrics and evidence. | [strix/tools/reporting/tool.py:135-154]() |
| **Dedupe Model** | LLM-assisted and signature-based duplicate vulnerability suppression. | [strix/report/dedupe.py:1-20]() |
| **Run Artifacts** | Persistent output bundle in `strix_runs/` (`run.json`, reports, CSV). | [strix/report/writer.py:1-20]() |
| **SARIF** | Standardized JSON export format for static analysis and findings. | [strix/report/writer.py:1-20]() |

**Sources**: [strix/core/agents.py:38-72](), [strix/core/execution.py:178-190](), [strix/core/sessions.py:32-39](), [strix/runtime/caido_bootstrap.py:1-10](), [strix/tools/reporting/tool.py:135-154](), [strix/report/writer.py:1-20](), [strix/report/dedupe.py:1-20](), [tests/test_reporting_fields.py:12-16](), [tests/test_reporting_fields.py:77-85](), [strix/skills/custom/dependency_cve_scanning.md:1-20](), [strix/core/inputs.py:39-56]()