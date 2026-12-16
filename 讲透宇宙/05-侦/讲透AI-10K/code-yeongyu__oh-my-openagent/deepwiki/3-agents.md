<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 3 Agents · fetched 2026-11-19 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/opencode-config.md](docs/reference/opencode-config.md)
- [packages/model-core/src/agent-model-requirements.ts](packages/model-core/src/agent-model-requirements.ts)
- [packages/model-core/src/model-requirements-agents.test.ts](packages/model-core/src/model-requirements-agents.test.ts)
- [packages/omo-opencode/src/agents/AGENTS.md](packages/omo-opencode/src/agents/AGENTS.md)
- [packages/omo-opencode/src/agents/utils.test.ts](packages/omo-opencode/src/agents/utils.test.ts)
- [packages/omo-opencode/src/cli/config-manager/generate-omo-config.test.ts](packages/omo-opencode/src/cli/config-manager/generate-omo-config.test.ts)
- [packages/omo-opencode/src/cli/doctor/checks/model-resolution.test.ts](packages/omo-opencode/src/cli/doctor/checks/model-resolution.test.ts)
- [packages/omo-opencode/src/cli/fallback-lane-policy.ts](packages/omo-opencode/src/cli/fallback-lane-policy.ts)
- [packages/omo-opencode/src/cli/model-fallback-providers.test.ts](packages/omo-opencode/src/cli/model-fallback-providers.test.ts)
- [packages/omo-opencode/src/cli/model-fallback.test.ts](packages/omo-opencode/src/cli/model-fallback.test.ts)
- [packages/omo-opencode/src/cli/model-fallback.ts](packages/omo-opencode/src/cli/model-fallback.ts)
- [packages/omo-opencode/src/cli/openai-only-model-catalog.ts](packages/omo-opencode/src/cli/openai-only-model-catalog.ts)
- [packages/omo-opencode/src/config/schema/agent-overrides.test.ts](packages/omo-opencode/src/config/schema/agent-overrides.test.ts)
- [packages/omo-opencode/src/config/schema/fallback-models.test.ts](packages/omo-opencode/src/config/schema/fallback-models.test.ts)
- [packages/omo-opencode/src/config/schema/fallback-models.ts](packages/omo-opencode/src/config/schema/fallback-models.ts)
- [packages/omo-opencode/src/hooks/model-fallback/hook.test.ts](packages/omo-opencode/src/hooks/model-fallback/hook.test.ts)
- [packages/omo-opencode/src/hooks/runtime-fallback/agent-resolver.ts](packages/omo-opencode/src/hooks/runtime-fallback/agent-resolver.ts)
- [packages/omo-opencode/src/hooks/runtime-fallback/fallback-models.test.ts](packages/omo-opencode/src/hooks/runtime-fallback/fallback-models.test.ts)
- [packages/omo-opencode/src/hooks/runtime-fallback/fallback-models.ts](packages/omo-opencode/src/hooks/runtime-fallback/fallback-models.ts)
- [packages/omo-opencode/src/plugin-handlers/plan-model-inheritance.test.ts](packages/omo-opencode/src/plugin-handlers/plan-model-inheritance.test.ts)
- [packages/omo-opencode/src/plugin-handlers/plan-model-inheritance.ts](packages/omo-opencode/src/plugin-handlers/plan-model-inheritance.ts)
- [packages/omo-opencode/src/plugin-handlers/prometheus-agent-config-builder.test.ts](packages/omo-opencode/src/plugin-handlers/prometheus-agent-config-builder.test.ts)
- [packages/omo-opencode/src/plugin-handlers/prometheus-agent-config-builder.ts](packages/omo-opencode/src/plugin-handlers/prometheus-agent-config-builder.ts)
- [packages/omo-opencode/src/plugin/event.model-fallback.test.ts](packages/omo-opencode/src/plugin/event.model-fallback.test.ts)
- [packages/omo-opencode/src/plugin/event.test.ts](packages/omo-opencode/src/plugin/event.test.ts)
- [packages/omo-opencode/src/shared/agent-variant.test.ts](packages/omo-opencode/src/shared/agent-variant.test.ts)
- [packages/omo-opencode/src/shared/agent-variant.ts](packages/omo-opencode/src/shared/agent-variant.ts)
- [packages/senpi-task/src/agents/builtin/fallback-chains.test.ts](packages/senpi-task/src/agents/builtin/fallback-chains.test.ts)
- [packages/senpi-task/src/agents/builtin/fallback-chains.ts](packages/senpi-task/src/agents/builtin/fallback-chains.ts)
- [packages/senpi-task/src/category/anthropic-lane.test.ts](packages/senpi-task/src/category/anthropic-lane.test.ts)

</details>



## Purpose and Scope

The agent system defines specialized roles, operating modes, model routing, and tool restrictions. The OpenCode edition has 11 built-in agents; most are created through factories registered in `builtin-agents.ts`, while Prometheus is configured separately. [packages/omo-opencode/src/agents/AGENTS.md:10-14]()

This parent page maps agent roles to their code entities and summarizes how permissions and model selection fit together. For implementation and prompt details, see the child pages linked below.

Sources: [packages/omo-opencode/src/agents/AGENTS.md:10-14]()

## Agent Groups

Agents divide work across orchestration, planning, execution, research, and review. Their `mode` identifies how an agent participates: `primary`, `subagent`, or `all`. [packages/omo-opencode/src/agents/AGENTS.md:14-14]()

| Group | Representative agents | Purpose |
|---|---|---|
| Orchestration | Sisyphus, Atlas, Sisyphus-Junior | Coordinate work, delegate tasks, or manage todo-oriented execution. |
| Planning | Prometheus, Metis, Momus | Create strategic plans, analyze before planning, and review plans. |
| Workers and specialists | Hephaestus, Oracle, Librarian, Explore, Multimodal-Looker | Perform deep implementation, consultation, research, code search, or visual analysis. |

These roles and agent modes are summarized in the built-in agent inventory. [packages/omo-opencode/src/agents/AGENTS.md:20-32]()

**Diagram: Agent roles mapped to code entities**

Sources: [packages/omo-opencode/src/agents/AGENTS.md:20-32]()

```mermaid
flowchart LR
    User["User task"] --> Sisyphus["Sisyphus"]
    Sisyphus --> Planning["Prometheus / Metis / Momus"]
    Sisyphus --> Workers["Hephaestus / Atlas / Sisyphus-Junior"]
    Sisyphus --> Specialists["Oracle / Librarian / Explore / Multimodal-Looker"]
    Planning --> PrometheusBuilder["prometheus-agent-config-builder.ts"]
    Workers --> BuiltinRegistry["builtin-agents.ts"]
    Specialists --> Restrictions["agent-tool-restrictions.ts"]
```

For details, see [Sisyphus (Main Orchestrator)](#3.1), [Planning Agents](#3.2), and [Worker Agents](#3.3).

Sources: [packages/omo-opencode/src/agents/AGENTS.md:12-14](), [packages/omo-opencode/src/agents/AGENTS.md:20-46]()

## Agent Modes and Tool Permissions

Agent factories follow the `createXXXAgent(model) → AgentConfig` pattern and carry a static `mode` property. Tool restrictions are defined separately in `agent-tool-restrictions.ts`; examples include denying `write`, `edit`, or delegation tools to read-only specialists. Prometheus uses a path-based `.md`-only write hook rather than a tool-based restriction. [packages/omo-opencode/src/agents/AGENTS.md:14-14](), [packages/omo-opencode/src/agents/AGENTS.md:34-46]()

**Diagram: Agent mode and permission definitions mapped to code entities**

Sources: [packages/omo-opencode/src/agents/AGENTS.md:14-14](), [packages/omo-opencode/src/agents/AGENTS.md:34-46](), [packages/omo-opencode/src/agents/AGENTS.md:90-99]()

```mermaid
flowchart TD
    AgentFactory["createXXXAgent(model)"] --> AgentConfig["AgentConfig"]
    AgentFactory --> AgentMode["AgentFactory.mode"]
    AgentMode --> Primary["primary"]
    AgentMode --> Subagent["subagent"]
    AgentMode --> All["all"]
    AgentConfig --> Restrictions["agent-tool-restrictions.ts"]
    Restrictions --> ReadOnly["Oracle / Librarian / Explore"]
    Restrictions --> Vision["Multimodal-Looker"]
    Restrictions --> Planner["Prometheus: prometheus-md-only hook"]
```

Sources: [packages/omo-opencode/src/agents/AGENTS.md:14-14](), [packages/omo-opencode/src/agents/AGENTS.md:34-46](), [packages/omo-opencode/src/agents/AGENTS.md:90-99]()

## 3.1 Sisyphus (Main Orchestrator)

Sisyphus is the main orchestrator. The agent inventory describes it as planning and delegating work; Sisyphus-Junior is a category-spawned executor with its own agent definition. [packages/omo-opencode/src/agents/AGENTS.md:20-22](), [packages/omo-opencode/src/agents/AGENTS.md:31-32]()

For details, see [Sisyphus (Main Orchestrator)](#3.1).

Sources: [packages/omo-opencode/src/agents/AGENTS.md:20-22](), [packages/omo-opencode/src/agents/AGENTS.md:31-32]()

## 3.2 Planning Agents

Prometheus is the strategic planner and is configured through a dedicated builder rather than the regular `agentSources` factory registry. Metis provides pre-planning analysis, and Momus reviews plans. [packages/omo-opencode/src/agents/AGENTS.md:12-12](), [packages/omo-opencode/src/agents/AGENTS.md:28-31]()

For details, see [Planning Agents](#3.2).

Sources: [packages/omo-opencode/src/agents/AGENTS.md:12-12](), [packages/omo-opencode/src/agents/AGENTS.md:28-31]()

## 3.3 Worker Agents

The worker and specialist group includes Hephaestus for autonomous deep execution, Atlas for todo-oriented coordination, and specialists for consultation, documentation search, codebase search, and multimodal analysis. [packages/omo-opencode/src/agents/AGENTS.md:23-27](), [packages/omo-opencode/src/agents/AGENTS.md:30-32]()

For details, see [Worker Agents](#3.3).

Sources: [packages/omo-opencode/src/agents/AGENTS.md:23-27](), [packages/omo-opencode/src/agents/AGENTS.md:30-32]()

## 3.4 Agent-Model Matching

The model requirements registry defines provider-aware fallback chains for agents, including Sisyphus, Hephaestus, Oracle, Librarian, Explore, Prometheus, Metis, Momus, and Atlas. Agent configuration resolution follows the documented pipeline of override, category default, provider fallback, and system default. [packages/model-core/src/agent-model-requirements.ts:4-25](), [packages/model-core/src/agent-model-requirements.ts:26-63](), [packages/model-core/src/agent-model-requirements.ts:64-110](), [packages/model-core/src/agent-model-requirements.ts:111-166](), [packages/omo-opencode/src/agents/AGENTS.md:108-108]()

**Diagram: Agent names mapped to model requirement entities**

Sources: [packages/model-core/src/agent-model-requirements.ts:4-25](), [packages/model-core/src/agent-model-requirements.ts:26-63](), [packages/model-core/src/agent-model-requirements.ts:64-110](), [packages/model-core/src/agent-model-requirements.ts:111-166]()

```mermaid
flowchart LR
    Agent["Agent name"] --> Requirements["AGENT_MODEL_REQUIREMENTS"]
    Requirements --> Sisyphus["sisyphus"]
    Requirements --> Hephaestus["hephaestus"]
    Requirements --> Oracle["oracle"]
    Requirements --> Librarian["librarian"]
    Requirements --> Explore["explore"]
    Requirements --> Planner["prometheus / metis / momus"]
    Requirements --> Atlas["atlas"]
    Requirements --> Fallback["fallbackChain"]
    Fallback --> Providers["providers + model + variant"]
```

For details, see [Agent-Model Matching](#3.4).

Sources: [packages/model-core/src/agent-model-requirements.ts:4-25](), [packages/model-core/src/agent-model-requirements.ts:26-63](), [packages/model-core/src/agent-model-requirements.ts:64-110](), [packages/model-core/src/agent-model-requirements.ts:111-166](), [packages/omo-opencode/src/agents/AGENTS.md:108-108]()

## 3.5 Dynamic Prompt Building

The agent directory includes `dynamic-agent-prompt-builder.ts` and related modules for core prompt sections, policy sections, tool categorization, and category-skill guidance. [packages/omo-opencode/src/agents/AGENTS.md:83-87]()

**Diagram: Prompt-building modules mapped to assembled prompt inputs**

Sources: [packages/omo-opencode/src/agents/AGENTS.md:83-87]()

```mermaid
flowchart LR
    PromptBuilder["dynamic-agent-prompt-builder.ts"] --> Core["dynamic-agent-core-sections.ts"]
    PromptBuilder --> Policy["dynamic-agent-policy-sections.ts"]
    PromptBuilder --> Tools["dynamic-agent-tool-categorization.ts"]
    PromptBuilder --> Skills["dynamic-agent-category-skills-guide.ts"]
    Core --> Prompt["Agent prompt"]
    Policy --> Prompt
    Tools --> Prompt
    Skills --> Prompt
```

For details, see [Dynamic Prompt Building](#3.5).

Sources: [packages/omo-opencode/src/agents/AGENTS.md:83-87]()

---

