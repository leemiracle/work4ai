<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/test_scope_rules.py](.github/ci/test_scope_rules.py)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CI.md](CI.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [SETUP.md](SETUP.md)
- [core/agent_harness/prompts/action/text.py](core/agent_harness/prompts/action/text.py)
- [core/agent_harness/prompts/opensre_system_prompt.md](core/agent_harness/prompts/opensre_system_prompt.md)
- [core/agent_harness/spi/prompt_chrome.py](core/agent_harness/spi/prompt_chrome.py)
- [core/agent_harness/turns/action_driver.py](core/agent_harness/turns/action_driver.py)
- [core/agent_harness/turns/display_text.py](core/agent_harness/turns/display_text.py)
- [core/agent_harness/turns/orchestrator.py](core/agent_harness/turns/orchestrator.py)
- [docs/good-first-issues/README.md](docs/good-first-issues/README.md)
- [gateway/tests/test_harness_behaviour_border.py](gateway/tests/test_harness_behaviour_border.py)
- [infrastructure/deployment/packaging/sync_release_version.py](infrastructure/deployment/packaging/sync_release_version.py)
- [infrastructure/scheduling/scheduler/loop_constants.py](infrastructure/scheduling/scheduler/loop_constants.py)
- [infrastructure/scheduling/scheduler/loop_prompt.py](infrastructure/scheduling/scheduler/loop_prompt.py)
- [infrastructure/scheduling/scheduler/loops.py](infrastructure/scheduling/scheduler/loops.py)
- [infrastructure/scheduling/scheduler/runner.py](infrastructure/scheduling/scheduler/runner.py)
- [infrastructure/scheduling/scheduler/storage/__init__.py](infrastructure/scheduling/scheduler/storage/__init__.py)
- [infrastructure/scheduling/scheduler/storage/run_store.py](infrastructure/scheduling/scheduler/storage/run_store.py)
- [infrastructure/scheduling/scheduler/storage/task_store.py](infrastructure/scheduling/scheduler/storage/task_store.py)
- [infrastructure/scheduling/scheduler/types.py](infrastructure/scheduling/scheduler/types.py)
- [integrations/_catalog_impl.py](integrations/_catalog_impl.py)
- [integrations/catalog.py](integrations/catalog.py)
- [integrations/cli.py](integrations/cli.py)
- [integrations/effective_models.py](integrations/effective_models.py)
- [integrations/registry.py](integrations/registry.py)
- [integrations/store.py](integrations/store.py)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [ruff.toml](ruff.toml)
- [surfaces/cli/commands/cron.py](surfaces/cli/commands/cron.py)
- [surfaces/interactive_shell/ui/action_rendering.py](surfaces/interactive_shell/ui/action_rendering.py)
- [surfaces/shared/doctor_checks.py](surfaces/shared/doctor_checks.py)
- [tests/cli/test_cron_command.py](tests/cli/test_cron_command.py)
- [tests/cli/test_integrations.py](tests/cli/test_integrations.py)
- [tests/cli/test_integrations_setup_github.py](tests/cli/test_integrations_setup_github.py)
- [tests/core/agent/orchestration/test_action_prompt.py](tests/core/agent/orchestration/test_action_prompt.py)
- [tests/core/agent/orchestration/test_quiet_shell_display.py](tests/core/agent/orchestration/test_quiet_shell_display.py)
- [tests/core/agent/prompts/test_goal_contract.py](tests/core/agent/prompts/test_goal_contract.py)
- [tests/core/agent/prompts/test_system_prompt_markdown.py](tests/core/agent/prompts/test_system_prompt_markdown.py)
- [tests/core/agent_harness/test_action_turn_outcome.py](tests/core/agent_harness/test_action_turn_outcome.py)
- [tests/core/agent_harness/turns/test_generic_tool_payload.py](tests/core/agent_harness/turns/test_generic_tool_payload.py)
- [tests/core/agent_harness/turns/test_update_plan_display.py](tests/core/agent_harness/turns/test_update_plan_display.py)
- [tests/integrations/test_catalog_multi_instance.py](tests/integrations/test_catalog_multi_instance.py)
- [tests/integrations/test_cli_spec_setup.py](tests/integrations/test_cli_spec_setup.py)
- [tests/integrations/test_configured_integration_services.py](tests/integrations/test_configured_integration_services.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/integrations/test_registry_invariants.py](tests/integrations/test_registry_invariants.py)
- [tests/integrations/test_setup_spec_env_round_trip.py](tests/integrations/test_setup_spec_env_round_trip.py)
- [tests/interactive_shell/test_harness_api_border.py](tests/interactive_shell/test_harness_api_border.py)
- [tests/interactive_shell/ui/test_action_rendering.py](tests/interactive_shell/ui/test_action_rendering.py)
- [tests/packaging/test_sync_release_version.py](tests/packaging/test_sync_release_version.py)
- [tests/quality/test_pytest_duplicate_module_collection.py](tests/quality/test_pytest_duplicate_module_collection.py)
- [tests/scheduler/test_cron_rate_limit.py](tests/scheduler/test_cron_rate_limit.py)
- [tests/scheduler/test_executor.py](tests/scheduler/test_executor.py)
- [tests/scheduler/test_run_store.py](tests/scheduler/test_run_store.py)
- [tests/scheduler/test_runner.py](tests/scheduler/test_runner.py)
- [tests/scheduler/test_task_store.py](tests/scheduler/test_task_store.py)
- [tests/scheduler/test_types.py](tests/scheduler/test_types.py)
- [tests/shared/test_surface_border.py](tests/shared/test_surface_border.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for the core concepts, abbreviations, and domain-specific terms used throughout the OpenSRE codebase. It serves as a technical reference for engineers to map high-level SRE terminology to specific implementation details in the code.

## Core Concepts

### Agent Harness
The core runtime environment that orchestrates agent behavior, including prompt assembly, tool execution, session management, and LLM interaction. It's the central component for running agent turns.
*   **Implementation**: The `core/agent_harness` package contains the primary logic. Key components include `action_driver.py` for turn execution and `orchestrator.py` for overall flow.
*   **Key Files**: `core/agent_harness/turns/action_driver.py` [], `core/agent_harness/turns/orchestrator.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### ReAct Turn
A single iteration within the agent's "Reason-Act" loop. During a ReAct turn, the agent receives a prompt, reasons about the next action, selects and executes a tool, and observes the tool's output. This process repeats until a goal is achieved or a stopping condition is met.
*   **Implementation**: The `run_react_agent_with_telemetry` function in `infrastructure.analytics.react_turn` is central to executing a ReAct turn. The `ActionTurnPlan` dataclass encapsulates the plan for a single action turn.
*   **Key Files**: `core/agent_harness/turns/action_driver.py:143-163` [], `infrastructure/analytics/react_turn.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### ActionTurnPlan
A dataclass that encapsulates the complete plan and context for executing a single action-oriented turn. It includes the agent instance, user message, LLM client, iteration limits, deferred replies, prompt context, historical messages, and prompt size metrics.
*   **Implementation**: Defined as `ActionTurnPlan` in `core/agent_harness/turns/action_driver.py`.
*   **Key File**: `core/agent_harness/turns/action_driver.py:143-163` []
Sources: `core/agent_harness/turns/action_driver.py`

### TurnSnapshot
A point-in-time capture of an agent's state during a single ReAct loop iteration, used for persistence, UI rendering, and WAL recovery. It includes the prompt, tool calls, observations, and agent thoughts.
*   **Implementation**: Defined in `core/agent_harness/turns/turn_snapshot.py`.
*   **Key File**: `core/agent_harness/turns/turn_snapshot.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### PromptEnvelope
The structured container for assembling the full prompt sent to the LLM. It organizes prompt components into different "tiers" (e.g., `STABLE`, `CONTEXT`, `VOLATILE`, `EPHEMERAL`) based on their volatility and caching characteristics. This helps optimize LLM interactions, especially with providers that support caching markers (like Anthropic).
*   **Implementation**: The `build_action_system_prompt_envelope` function in `core/agent_harness/prompts` constructs this envelope.
*   **Key Files**: `core/agent_harness/prompts/action/text.py` [], `core/agent_harness/prompts/kernel/envelope.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### Skill / SKILL.md
A natural-language card or document (`SKILL.md`) that guides the agent's reasoning and workflow for a specific task. Skills are human-owned and define high-level steps, prerequisites, and success criteria. They can include references to small supporting scripts but are not meant to be deterministic pipelines.
*   **Implementation**: `SKILL.md` files are located in `core/agent_harness/prompts/skills/`, `integrations/`, and `tools/` directories. The `prepare_active_skill` function handles skill activation.
*   **Key Files**: `AGENTS.md:3-32` [], `pyproject.toml:164-171` [], `core/agent_harness/turns/skill_activation.py` []
Sources: `AGENTS.md`, `pyproject.toml`, `core/agent_harness/turns/action_driver.py`

### Skill Prerequisite Gate
A mechanism within a skill that checks if certain conditions are met before the skill can proceed. These gates ensure that the agent has the necessary information, credentials, or environment setup to execute the skill effectively.
*   **Implementation**: Skill prerequisites are defined within the `SKILL.md` files and evaluated during skill activation.
*   **Key File**: `core/agent_harness/turns/skill_activation.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### Task Plan and Plan Evidence
The `task plan` is a structured, multi-step outline of the agent's intended actions to achieve a goal. `Plan evidence` refers to the outputs and observations collected during the execution of plan steps, which are used to update the plan's status and progress.
*   **Implementation**: Functions like `plan_advanced_this_turn` and `record_deliverable_shown` in `core/agent_harness/task_plan/evidence.py` manage plan evidence. The `update_plan` tool is used by the agent to modify the plan.
*   **Key Files**: `core/agent_harness/task_plan/evidence.py` [], `core/agent_harness/task_plan/conclusion.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### SessionGoal / run_until
A `SessionGoal` represents a long-term objective for the agent that may span multiple turns. The `run_until` method or concept defines the conditions under which the agent should continue executing turns to achieve this goal, or when it should stop.
*   **Implementation**: The `Goal` class in `core/agent/goals.py` defines the goal structure. The `build_goal_reviewer` function evaluates goal progress.
*   **Key Files**: `core/agent/goals.py` [], `core/agent_harness/turns/goal_review.py` []
Sources: `core/agent_harness/turns/action_driver.py`

### RegisteredTool
An abstraction representing a tool that has been discovered and made available to the agent. It includes metadata like name, description, input schema, and the underlying callable function.
*   **Implementation**: Tools are registered via `tools/registry.py` and discovered through `registry_discovery.py`. The `@tool` decorator is used to mark functions as tools.
*   **Key Files**: `tools/registry.py` [], `tools/registry_discovery.py` [], `core/tool_framework/tool_decorator.py` []
Sources: `CONTRIBUTING.md`

### Tool Surface
Defines the context or interface through which a tool is exposed and can be invoked. Examples include `chat` (for interactive conversation), `action` (for agent-driven tool calls), or `investigation`. A tool can be available on one or more surfaces.
*   **Implementation**: The `surfaces` parameter in the `@tool` decorator specifies where a tool is available.
*   **Key File**: `CONTRIBUTING.md:95-95` []
Sources: `CONTRIBUTING.md`

### Slash_invoke
A mechanism within the interactive shell (REPL) to execute specific commands or tools directly using a slash prefix (e.g., `/goal`, `/integrations`). These commands often provide direct control over the session or access to meta-functionality.
*   **Implementation**: Handled by the `SLASH_COMMANDS` registry in `surfaces/interactive_shell/commands/registry.py`.
*   **Key File**: `surfaces/interactive_shell/commands/registry.py` []
Sources: `surfaces/interactive_shell/commands/registry.py`

### Exclusive Stdin
A state in the interactive shell where a specific command or process temporarily takes over standard input, preventing other shell interactions until it completes. This is common for interactive prompts or sub-processes.
*   **Implementation**: Managed within the `prompt_toolkit` UI components in `surfaces/interactive_shell/ui/`.
*   **Key File**: `surfaces/interactive_shell/ui/` []
Sources: `surfaces/interactive_shell/ui/`

### IntegrationSpec
A data structure that defines the configuration requirements and metadata for a specific external service integration (e.g., Grafana, Datadog). It includes details like environment variables, secrets, validation rules, and multi-instance support.
*   **Implementation**: Defined in `integrations/registry.py` and used by `integrations/_catalog_impl.py` for resolution.
*   **Key Files**: `integrations/registry.py` [], `integrations/_catalog_impl.py` []
Sources: `integrations/_catalog_impl.py`, `integrations/registry.py`

### StrictConfigModel
A Pydantic-based model used for defining and validating configuration for integrations. It enforces strict type checking and data validation, ensuring that integration configurations adhere to a defined schema.
*   **Implementation**: Used extensively across `integrations/` to define configuration classes.
*   **Key File**: `integrations/` (various `config.py` files within integration directories) []
Sources: `integrations/_catalog_impl.py`

### Multi-instance Config
A feature allowing the agent to manage and interact with multiple distinct instances of the same integration (e.g., multiple Grafana instances, each with its own URL and credentials).
*   **Implementation**: Supported by the integration registry and catalog, allowing configurations to be scoped by an instance name.
*   **Key Files**: `integrations/registry.py` [], `integrations/_catalog_impl.py` []
Sources: `integrations/_catalog_impl.py`, `integrations/registry.py`

### Hosted Gateway
A server-side component that provides a multi-transport agent service, allowing external clients (e.g., Slack, Telegram) to interact with OpenSRE agents. It manages session pools, turn execution, and messaging.
*   **Implementation**: The `gateway/` package contains the core logic, including `GatewayController` and various transport implementations.
*   **Key Files**: `gateway/controller.py` [], `gateway/transports/` []
Sources: `gateway/controller.py`

### PromptJob / PromptQueue
`PromptJob` represents a request to the hosted gateway to process a prompt. `PromptQueue` is the mechanism used to queue these jobs for asynchronous processing by `PromptWorker` instances, ensuring efficient handling of incoming requests.
*   **Implementation**: Found in `gateway/web/prompt_routes.py` and `gateway/web/prompt_worker.py`.
*   **Key Files**: `gateway/web/prompt_routes.py` [], `gateway/web/prompt_worker.py` []
Sources: `gateway/web/prompt_routes.py`

### ScheduledTask / TaskKind / ExecutionClaim
`ScheduledTask` is a definition of a task to be executed at a future time or on a recurring schedule. `TaskKind` categorizes these tasks (e.g., `CRON`, `LOOP`). An `ExecutionClaim` is a lease acquired by a scheduler instance to execute a specific task, preventing duplicate runs in a distributed environment.
*   **Implementation**: Defined and managed within `infrastructure/scheduling/scheduler/`.
*   **Key Files**: `infrastructure/scheduling/scheduler/runner.py` [], `infrastructure/scheduling/scheduler/storage/task_store.py` []
Sources: `infrastructure/scheduling/scheduler/runner.py`, `infrastructure/scheduling/scheduler/storage/task_store.py`

### Manual Loop
A type of scheduled task that represents a recurring workflow or skill execution, often initiated or configured by a user. These loops continuously monitor conditions or perform actions based on a defined schedule or trigger.
*   **Implementation**: Managed by `infrastructure/scheduling/scheduler/loops.py`. Examples include `pr-ci` or `main-ci` loops.
*   **Key File**: `infrastructure/scheduling/scheduler/loops.py` []
Sources: `infrastructure/scheduling/scheduler/loops.py`

### CI Repair Loop
A specialized manual loop designed to automatically detect, diagnose, and attempt to fix CI failures. It monitors CI pipelines, identifies root causes, and can trigger `ci_fix` actions.
*   **Implementation**: Part of the `ci_repair_loop` system, often involving `tools/ci_fix/`.
*   **Key File**: `tools/ci_fix/` []
Sources: `tools/ci_fix/`

### ci_fix ship
The final stage of the CI repair process where a proposed fix (generated by `ci_fix`) is applied, tested, and potentially merged back into the codebase. This involves verification steps to ensure the fix is effective.
*   **Implementation**: Handled by the `ci_fix` tool and its associated workflows.
*   **Key File**: `tools/ci_fix/` []
Sources: `tools/ci_fix/`

### BootStep
A discrete stage in the `configure_process` lifecycle, executed during application startup. Each `BootStep` performs a specific initialization task, such as loading environment variables, setting up logging, or verifying tool availability.
*   **Implementation**: Defined in `bootstrap/adapters.py` and executed by `bootstrap/entrypoint.py`.
*   **Key Files**: `bootstrap/adapters.py` [], `bootstrap/entrypoint.py` []
Sources: `bootstrap/adapters.py`

### Process Profile
A configuration that defines the capabilities and operational mode of an OpenSRE process. Examples include `CLI_PROFILE` (for command-line execution) or `GATEWAY_PROFILE` (for the hosted service), each enabling or disabling specific features like network access, shell execution, or UI components.
*   **Implementation**: Defined in `bootstrap/process_profile.py`.
*   **Key File**: `bootstrap/process_profile.py` []
Sources: `bootstrap/process_profile.py`

### anonymous_id
A unique, non-personally identifiable identifier assigned to an OpenSRE installation. It's used for telemetry and usage analytics to track aggregate adoption and feature usage without identifying individual users.
*   **Implementation**: Managed by `infrastructure/analytics/install_state.py`.
*   **Key File**: `infrastructure/analytics/install_state.py` []
Sources: `infrastructure/analytics/install_state.py`

### Masking
The process of redacting sensitive information (e.g., API keys, personal data) from logs, prompts, and outputs to prevent accidental exposure.
*   **Implementation**: Handled by `infrastructure/safety/masking.py`.
*   **Key File**: `infrastructure/safety/masking.py` []
Sources: `infrastructure/safety/masking.py`

### Guardrail Kill Switch
A safety mechanism that allows for immediate disabling of certain agent capabilities or features, typically in response to unexpected or undesirable behavior. It acts as an emergency stop.
*   **Implementation**: Part of the `infrastructure/safety/guardrails.py` system.
*   **Key File**: `infrastructure/safety/guardrails.py` []
Sources: `infrastructure/safety/guardrails.py`

### TurnPhase
A distinct stage within a single agent turn, such as `PLANNING`, `TOOL_EXECUTION`, `OBSERVATION`, or `RESPONSE_GENERATION`. Tracking turn phases helps in understanding agent progress and debugging.
*   **Implementation**: Used internally within the agent harness to manage turn flow.
*   **Key File**: `core/agent_harness/turns/orchestrator.py` []
Sources: `core/agent_harness/turns/orchestrator.py`

### CPR Sequences
An abbreviation for "Code, Plan, Review" sequences, referring to a common pattern in agentic workflows where the agent first generates code, then plans its execution, and finally reviews the outcome. This is a specific type of ReAct-like loop.
*   **Implementation**: Not explicitly a code entity, but a conceptual workflow pattern guided by skills and agent reasoning.
*   **Key File**: `core/agent_harness/prompts/skills/` (skills often embody these sequences) []
Sources: `core/agent_harness/prompts/skills/`

### Install Channel / Origin
The source or method through which OpenSRE was installed. Examples include `release` (stable builds), `main` (rolling development builds), or `dev` (local source checkout). This information can influence updates and feature availability.
*   **Implementation**: Tracked by `infrastructure/analytics/install_state.py` and used in release workflows.
*   **Key Files**: `infrastructure/analytics/install_state.py` [], `.github/workflows/release.yml` []
Sources: `infrastructure/analytics/install_state.py`, `.github/workflows/release.yml`

## Core Concepts

### 8-Package Tier System
The architectural framework of OpenSRE, enforcing strict import boundaries via `.importlinter.strict`. The tiers progress from low-level configuration to high-level surfaces.
*   **Tiers**: `config` → `core`/`infrastructure` → `tools`/`integrations` → `bootstrap` → `surfaces`/`gateway`.
*   **Key File**: `.importlinter.strict` [CI.yml:81-83](), [AGENTS.md:18-18]()

### ReAct Loop
The "Reason-Act" pattern where the agent thinks, selects a tool, observes the output, and repeats until a diagnosis is reached. In OpenSRE, this is orchestrated by the `Agent` and its host.
*   **Implementation**: Managed in `core/agent/react_loop.py` and limited by `MAX_INVESTIGATION_LOOPS`.
*   **Key Files**: `core/agent/react_loop.py` [], [core/agent_harness/AGENTS.md:3-7](), [config/constants/investigation.py:50]()

### AgentSession & HeadlessAgent
The `AgentSession` is the primary entry point for running investigations, while `HeadlessAgent` is the decoupled execution model that can run without a TTY.
*   **Implementation**: `AgentSession` manages the lifecycle (start, chat, investigate), while `HeadlessAgent` handles the turn-based logic.
*   **Key Files**: `core/agent_harness/session/` [], `core/agent_harness/turns/headless_agent.py` [], [core/agent_harness/AGENTS.md:11-28]()

### PromptEnvelope & PromptTier
The prompt assembly system that categorizes instructions by volatility to optimize LLM caching (e.g., Anthropic cache markers).
*   **Tiers**: `STABLE`, `CONTEXT`, `VOLATILE`, `EPHEMERAL`.
*   **Key Files**: `core/agent_harness/prompts/kernel/envelope.py` [], `core/agent_harness/prompts/action/assemble.py` []

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP Bridge** | Model Context Protocol bridge. Allows OpenSRE to use tools from external MCP servers (e.g., GitHub, PostHog, Sentry). | [config/constants/github.py:26]() |
| **Evidence Mapper** | A framework for normalizing raw tool outputs into structured investigation evidence. | [core/agent_harness/turns/evidence_kind.py:52-58]() |
| **TurnConcurrencyGate** | A mechanism to manage process-level vs session-level concurrency in the gateway. | [gateway/README.md]() |
| **WAL Recovery** | Write-Ahead Log recovery. Reconstructing session state from JSONL snapshots after a crash. | [core/agent_harness/session/persistence/]() |
| **Netrunner Verbs** | The internal vocabulary for REPL spinner animations and status updates. | [surfaces/interactive_shell/runtime/]() |
| **Plan_only Latch** | A mode where the agent generates an investigation plan without executing tools. | [core/agent_harness/task_plan/prompt.py]() |

---

## System Architecture Mapping

### ReAct Turn Execution Flow
This diagram maps the natural language "Investigate this alert" to the specific code entities handling the ReAct loop and tool execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Alert"]
        InvestigationLoop["Investigation Loop"]
        RCAReport["RCA Report"]
    end

    subgraph "Code Entity Space"
        AgentSessionInvestigate["core/agent_harness/session/AgentSession.investigate()"]
        RunTurn["core/agent_harness/turns/action_driver.py:run_turn()"]
        AssembleActionPrompt["core/agent_harness/prompts/action/text.py:build_action_system_prompt_envelope()"]
        ToolDecorator["core/tool_framework/tool_decorator.py:@tool"]
        TurnSnapshot["core/agent_harness/turns/turn_snapshot.py:TurnSnapshot"]
    end

    UserPrompt --> AgentSessionInvestigate
    AgentSessionInvestigate --> RunTurn
    RunTurn --> AssembleActionPrompt
    AssembleActionPrompt --> ToolDecorator
    ToolDecorator --> RunTurn
    RunTurn --> TurnSnapshot
    TurnSnapshot --> RCAReport
```
**Sources**: [core/agent_harness/turns/action_driver.py:1-11](), [core/agent_harness/prompts/action/text.py:41-43](), [CONTRIBUTING.md:87-101]()

### Integration Resolution Logic
This diagram illustrates how a service name (e.g., "Grafana") is resolved into a configured client using the Integration Registry.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ServiceName["Service Name (e.g., 'Grafana')"]
    end

    subgraph "Resolution Pipeline"
        IntegrationRegistry["integrations/registry.py:IntegrationRegistry"]
        CatalogImpl["integrations/_catalog_impl.py:IntegrationCatalog"]
        ResolveIntegration["integrations/_catalog_impl.py:resolve_integration()"]
    end

    subgraph "Configuration Storage"
        LocalStore["~/.opensre/integrations.json (Local Store)"]
        EnvVars["config/constants/ (Environment Variables)"]
    end

    ServiceName --> IntegrationRegistry
    IntegrationRegistry --> CatalogImpl
    CatalogImpl --> ResolveIntegration
    LocalStore --> ResolveIntegration
    EnvVars --> ResolveIntegration
```
**Sources**: [integrations/_catalog_impl.py:1-20](), [integrations/registry.py:1-10](), [README.md:131-135]()

---

## Domain Concepts

### Synthetic RCA Suites
Benchmarks like `hermes_rca` or `rds_postgres` that use mock backends to evaluate agent accuracy.
*   **Implementation**: Scored on Axis 1 (Efficiency) and Axis 2 (Accuracy).
*   **Key Files**: `tests/synthetic/` [], [README.md:79-81](), [Makefile:132-143]()

### CloudOpsBench
A specialized benchmark framework for cloud infrastructure incidents.
*   **Implementation**: Uses `bench_agent` and `scoring` modules to evaluate performance against the `cloud-ops-bench-dataset`.
*   **Key File**: `tests/benchmarks/cloudopsbench/` [Makefile:145-154]()

### Duration-Balanced Sharding
A CI optimization technique that uses `pytest-file-durations.json` to split tests into equal-time shards.
*   **Implementation**: Orchestrated by `ci_sharding.py` in the GitHub Actions workflow.
*   **Key File**: `.github/workflows/ci.yml` [CI.yml:152-154]()

---

**Sources**:
*   [README.md:65-85]() (Project purpose and benchmarks)
*   [core/agent_harness/AGENTS.md:1-105]() (Harness architecture and session rules)
*   [AGENTS.md:1-60]() (General development conventions and package rules)
*   [CI.yml:1-203]() (CI structure and sharding)
*   [Makefile:1-163]() (Commands and benchmarks)
*   [integrations/_catalog_impl.py:1-250]() (Integration constants and resolution)
*   [CONTRIBUTING.md:72-102]() (Tool development patterns)
*   [docs/configuration/environment-variables.mdx:1-195]() (Configuration and reasoning effort)