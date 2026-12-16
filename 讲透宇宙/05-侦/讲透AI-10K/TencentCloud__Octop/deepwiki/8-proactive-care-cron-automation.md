<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 8 Proactive Care & Cron Automation · fetched 2026-11-19 -->

# Proactive Care & Cron Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/preferences.ts](dashboard/src/api/modules/preferences.ts)
- [dashboard/src/hooks/useDashboardPushToast.module.less](dashboard/src/hooks/useDashboardPushToast.module.less)
- [dashboard/src/hooks/useDashboardPushToast.tsx](dashboard/src/hooks/useDashboardPushToast.tsx)
- [dashboard/src/pages/Chat/components/MinimalAgentSessionNav.tsx](dashboard/src/pages/Chat/components/MinimalAgentSessionNav.tsx)
- [dashboard/src/pages/Chat/hooks/chatStore.history.test.ts](dashboard/src/pages/Chat/hooks/chatStore.history.test.ts)
- [dashboard/src/pages/Chat/hooks/useChat.history.test.ts](dashboard/src/pages/Chat/hooks/useChat.history.test.ts)
- [dashboard/src/pages/Chat/hooks/useChatNavigation.test.tsx](dashboard/src/pages/Chat/hooks/useChatNavigation.test.tsx)
- [dashboard/src/pages/Chat/hooks/useChatNavigation.ts](dashboard/src/pages/Chat/hooks/useChatNavigation.ts)
- [dashboard/src/utils/dashboardPushToast.test.ts](dashboard/src/utils/dashboardPushToast.test.ts)
- [dashboard/src/utils/dashboardPushToast.ts](dashboard/src/utils/dashboardPushToast.ts)
- [src/octop/api/routers/preferences.py](src/octop/api/routers/preferences.py)
- [src/octop/infra/cron/delivery.py](src/octop/infra/cron/delivery.py)
- [src/octop/infra/cron/manager.py](src/octop/infra/cron/manager.py)
- [src/octop/infra/cron/trigger.py](src/octop/infra/cron/trigger.py)
- [src/octop/infra/proactive/scheduler.py](src/octop/infra/proactive/scheduler.py)
- [src/octop/infra/server.py](src/octop/infra/server.py)
- [src/octop/infra/users/preferences.py](src/octop/infra/users/preferences.py)
- [tests/integration/test_preferences_api.py](tests/integration/test_preferences_api.py)
- [tests/unit/cron/test_cron_delivery.py](tests/unit/cron/test_cron_delivery.py)
- [tests/unit/cron/test_cron_manager.py](tests/unit/cron/test_cron_manager.py)
- [tests/unit/cron/test_cron_trigger.py](tests/unit/cron/test_cron_trigger.py)
- [tests/unit/gateway/test_gateway_push.py](tests/unit/gateway/test_gateway_push.py)
- [tests/unit/proactive/test_scheduler.py](tests/unit/proactive/test_scheduler.py)
- [tests/unit/test_logging.py](tests/unit/test_logging.py)
- [tests/unit/users/test_preferences.py](tests/unit/users/test_preferences.py)

</details>



Octop provides a robust automation layer combining traditional time-based scheduling (`CronManager`) with intelligent, memory-driven engagement (`ProactiveCareService`). This subsystem allows agents to operate autonomously, executing scheduled maintenance, running periodic prompts, and initiating proactive care messages derived from long-term memory episodes.

As a parent page, this section introduces the high-level architecture. For detailed technical specifications, implementations, and API references, see the child pages:
- [Cron Jobs & Scheduling](#8.1) — Cron job model, trigger parsing, `CronManager` lifecycle, delivery execution, and dashboard controls.
- [Proactive Care Pipeline](#8.2) — `ProactiveCareScheduler`, config repository, episode selection, LLM generation, and multi-channel push delivery.

---

## Proactive Care Pipeline

The proactive care system gives agents "digital life" by analyzing historical memory episodes and pushing contextual care messages to users without requiring direct incoming prompts [src/octop/infra/proactive/service.py:3-11](). The pipeline handles candidate retrieval, deduplication via `CarePushRepo`, episode selection via `EpisodePicker`, personality alignment using workspace files like `SOUL.md`, and dispatch through the `Gateway` [src/octop/infra/proactive/service.py:140-194]().

### Proactive Care Logic Flow
The following diagram bridges the natural language concepts of user history and agent personality to the underlying code entities in the proactive care execution path.

**Diagram: ProactiveCare Pipeline Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User History"] --> B["Agent Personality"]
        B --> C["Care Message"]
    end

    subgraph "Code Entity Space"
        direction TB
        DB_Episodes[("Memory Episodes")]
        Repo_Push["CarePushRepo"]
        Picker["EpisodePicker"]
        LLM_Call["ainvoke_text"]
        GWay["Gateway"]

        DB_Episodes -- "list_episodes()" --> Picker
        Repo_Push -- "list_pushed_episode_ids()" --> Picker
        Picker -- "pick()" --> LLM_Call
        LLM_Call -- "push_text_from_session()" --> GWay
    end

    A -.-> DB_Episodes
    B -.-> LLM_Call
    C -.-> GWay
```
Sources: `[src/octop/infra/proactive/service.py:83-112]()`, `[src/octop/infra/proactive/picker.py:107-111]()`

For deep dives into the scheduler, prompt generation logic, and push channels, see [Proactive Care Pipeline](#8.2).

---

## Cron Automation & Scheduling

Recurring tasks, scheduled agent execution, and system maintenance are managed globally by the `CronManager` singleton, which wraps `APScheduler` [src/octop/infra/cron/manager.py:10-57](). It processes flexible trigger expressions—including intervals, cron crontab specifications with Unix weekday semantics, and single-shot dates—and routes execution through `CronDeliveryService` to ensure messages are properly checkpointed and delivered [src/octop/infra/cron/trigger.py:60-76](), [src/octop/infra/cron/delivery.py:49-88]().

### Cron Execution Flow
The sequence below illustrates how user-defined or system-scheduled cron triggers flow from `APScheduler` through delivery orchestration to the agent framework and gateway push channels.

**Diagram: Cron Job Execution & Management**
```mermaid
sequenceDiagram
    participant Web as "Dashboard (CronJobsPage)"
    participant API as "cron.py (FastAPI)"
    participant CM as "CronManager (APScheduler)"
    participant GWay as "Gateway (GlobalProcessor)"
    participant DB as "Database (cron_jobs table)"

    Web->>API: POST /api/cron/jobs (CronCreateSpec)
    API->>CM: create(spec)
    CM->>DB: INSERT cron_jobs
    CM->>CM: _schedule(CronJobRow)
    CM-->>API: CronJobRow
    API-->>Web: 201 Created

    Note over CM: APScheduler Trigger Fires

    CM->>CM: _run_job(CronJobRow)
    CM->>GWay: gateway.send(prompt, session_key)
    GWay->>GWay: Process via Agent Graph
    GWay-->>CM: Execution Result
    CM->>DB: UPDATE cron_jobs (last_run_at, last_status)
```
Sources: `[src/octop/api/routers/cron.py:67-90]()`, `[src/octop/infra/cron/manager.py:114-137]()`, `[src/octop/infra/cron/manager.py:256-265]()`

For full details on schedule parsing rules, error handling, session locking, and dashboard management, see [Cron Jobs & Scheduling](#8.1).

---

