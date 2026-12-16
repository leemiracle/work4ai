<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 3 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [config/constants/github.py](config/constants/github.py)
- [core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md](core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md)
- [core/agent_harness/prompts/skills/content/body.py](core/agent_harness/prompts/skills/content/body.py)
- [core/tool_framework/skill_guidance.py](core/tool_framework/skill_guidance.py)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [infrastructure/terminal/spinner_frames.py](infrastructure/terminal/spinner_frames.py)
- [integrations/github/tools/ci_health_scan/tool.py](integrations/github/tools/ci_health_scan/tool.py)
- [tests/cli/test_ask_progress.py](tests/cli/test_ask_progress.py)
- [tests/core/agent/orchestration/test_skill_view_tool.py](tests/core/agent/orchestration/test_skill_view_tool.py)
- [tests/core/agent/test_tool_registry.py](tests/core/agent/test_tool_registry.py)
- [tests/core/agent_harness/prompts/test_skill_success_criteria.py](tests/core/agent_harness/prompts/test_skill_success_criteria.py)
- [tests/core/tool_framework/test_skill_guidance.py](tests/core/tool_framework/test_skill_guidance.py)
- [tests/infrastructure/terminal/test_spinner_frames.py](tests/infrastructure/terminal/test_spinner_frames.py)
- [tests/tools/test_github_ci_health_scan.py](tests/tools/test_github_ci_health_scan.py)
- [tests/tools/test_registry.py](tests/tools/test_registry.py)
- [tests/tools/test_registry_skill_guidance.py](tests/tools/test_registry_skill_guidance.py)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tools/registry.py](tools/registry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)
- [tools/registry_skill_guidance.py](tools/registry_skill_guidance.py)

</details>



OpenSRE features a library of investigation and automation tools designed to retrieve telemetry across cloud platforms, databases, observability suites, and code repositories. These tools serve as the agent's actionable capabilities, enabling it to verify hypotheses by querying logs, metrics, traces, and infrastructure state.

The tool system manages auto-discovery, static descriptor indexing, skill guidance attachment, parameter extraction, and execution contracts [tools/registry.py:1-161](), [core/tool/contracts.py:13-155]().

---

### Tool Execution and Discovery Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLMPromptRequest"] --> B["AgentHarnessRunTurn"]
    end

    subgraph "Code Entity Space"
        B --> C["DefaultToolProvider"]
        C --> D["_load_registry_snapshot"]
        D --> E["collect_registered_tools_from_module"]
        E --> F["RegisteredTool.run"]
        F --> G["BaseToolOrDecoratedFunction"]
    end
```

- The agent plans tool usage in natural language, translated into a structured tool call by the LLM.
- The call is dispatched through `DefaultToolProvider` to a `RegisteredTool` [core/agent_harness/tools/tool_provider.py:39-44]().
- `RegisteredTool.run()` wraps either a function decorated with `@tool` or a subclass of `BaseTool` [core/tool/contracts.py:13-14]().

**Sources:** [core/agent_harness/tools/tool_provider.py:39-184](), [tools/registry.py:70-113](), [tools/registry_discovery.py:27-97](), [core/tool/contracts.py:13-55]()

---

## Tool Surface and Skill Guidance Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AgentToolSelectionContract"] --> B["PromptEnvelopeInjection"]
    end

    subgraph "Code Entity Space"
        B --> C["_load_surface_snapshot"]
        C --> D["build_descriptor_index"]
        D --> E["apply_skill_guidance"]
        E --> F["load_tool_skill_guidance"]
        F --> G["RegisteredToolSkillGuidance"]
    end
```

- Tools are surfaced via `_load_surface_snapshot()` which leverages static descriptor indexing in `tools/registry_index.py` or full dynamic discovery [tools/registry.py:120-161]().
- Workflow guidance (`SKILL.md`) is loaded via `load_tool_skill_guidance()` and attached to discovered tools through `apply_skill_guidance()` [core/tool_framework/skill_guidance.py:55-108](), [tools/registry_skill_guidance.py:80-125]().

**Sources:** [tools/registry.py:120-161](), [tools/registry_index.py:1-100](), [core/tool_framework/skill_guidance.py:55-108](), [tools/registry_skill_guidance.py:80-125]()

---

## Tool Families & Child Pages

The tool system is organized into major functional families, detailed in the following child sections:

- **3.1 Tool Registry & Development Patterns**: Covers `tools/registry.py`, `registry_discovery.py`, and `registry_index.py`, auto-discovery across `INTEGRATION_TOOL_PACKAGES`, `RegisteredTool` vs `BaseTool`, parameter schemas, skill guidance attachment, and failure telemetry. For details, see [Tool Registry & Development Patterns](#3.1).
- **3.2 Interactive Shell Action Tools**: Covers primitives in `tools/interactive_shell/` including `shell_run`, subprocess execution, risk classification, execution gates, `slash_invoke`, `ask_choice`, `update_plan`, and CLI command runners. For details, see [Interactive Shell Action Tools](#3.2).
- **3.3 System Tools & Local Agent Fleet**: Covers sandboxed Python execution, fleet monitoring of local coding agents, meters, pricing, lifecycle, agent memory, work items, scheduled loops, and git workspace scans in `tools/system/`. For details, see [System Tools & Local Agent Fleet](#3.3).
- **3.4 Observability & Cloud Tools**: Covers monitoring platforms (Grafana, Datadog, CloudWatch, Honeycomb, Coralogix, OpenSearch, OpenObserve, Signoz, VictoriaLogs, Splunk, New Relic, Groundcover, Sentry) and AWS tools (EKS, Lambda, S3, EC2, ELB, CloudTrail, SQS, RDS). For details, see [Observability & Cloud Tools](#3.4).
- **3.5 Database, Workflow & Incident Tools**: Covers databases (PostgreSQL, MySQL, MariaDB, MongoDB, ClickHouse, Redis, Snowflake, Azure SQL, Supabase, Kafka, RabbitMQ) and workflow/incident platforms (Prefect, Airflow, Dagster, Temporal, Jenkins, ArgoCD, Helm, Vercel, Railway, Yandex Cloud, PagerDuty, OpsGenie, Jira, Trello, ServiceNow). For details, see [Database, Workflow & Incident Tools](#3.5).
- **3.6 GitHub Tooling & CI Automation**: Covers the GitHub integration surface, client rate limiting, repository, action, file, and commit tools, MCP bridge, and the CI repair/analytics automation suites. For details, see [GitHub Tooling & CI Automation](#3.6).

**Sources:** [tools/registry.py:1-161](), [tools/registry_discovery.py:27-97](), [core/tool/contracts.py:13-155]()

---

