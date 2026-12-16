<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 20 Automations and Calendar · fetched 2026-11-19 -->

# Automations and Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/models/automations.py](backend/open_webui/models/automations.py)
- [backend/open_webui/routers/automations.py](backend/open_webui/routers/automations.py)
- [backend/open_webui/utils/automations.py](backend/open_webui/utils/automations.py)
- [backend/open_webui/utils/subagents.py](backend/open_webui/utils/subagents.py)
- [backend/open_webui/utils/timers.py](backend/open_webui/utils/timers.py)
- [src/lib/apis/automations/index.ts](src/lib/apis/automations/index.ts)
- [src/lib/components/AutomationModal.svelte](src/lib/components/AutomationModal.svelte)
- [src/lib/components/automations/AutomationEditor.svelte](src/lib/components/automations/AutomationEditor.svelte)
- [src/lib/components/automations/ScheduleDropdown.svelte](src/lib/components/automations/ScheduleDropdown.svelte)
- [src/lib/components/automations/TerminalDropdown.svelte](src/lib/components/automations/TerminalDropdown.svelte)
- [src/routes/(app)/automations/+page.svelte](src/routes/(app)/automations/+page.svelte)
- [src/routes/(app)/automations/[id]/+page.svelte](src/routes/(app)/automations/[id]/+page.svelte)

</details>



The **Automations and Calendar** module integrates scheduled AI task automation with calendar event management in Open WebUI. It provides a robust architecture for authoring, scheduling, and running recurring chat and channel automations using iCalendar RRULEs, alongside a calendar workspace that manages events, recurrence, RSVP, and time-based alerts.

Sources: [backend/open_webui/utils/automations.py:1-16]()

---

## System Architecture

The core architecture spans across SvelteKit frontend components (`src/routes/(app)/automations/+page.svelte`, `AutomationEditor.svelte`), FastAPI router endpoints (`backend/open_webui/routers/automations.py`), background worker loops (`backend/open_webui/utils/automations.py`), and SQLAlchemy database models (`backend/open_webui/models/automations.py`). 

### Bridging Natural Language Space to Code Entity Space: Management Layer

The diagram below associates user-facing workspace views and actions with their corresponding frontend components, API endpoints, and SQLAlchemy database models.

```mermaid
graph TD
    subgraph "Natural Language / UI Layer"
        UI_LIST["AutomationListView"]
        UI_EDIT["AutomationEditor.svelte"]
        UI_MODAL["AutomationModal.svelte"]
    end

    subgraph "Code Entity Space (Frontend & API)"
        UI_LIST --> |"getAutomationItems()"| API_LIST["/api/v1/automations/list"]
        UI_EDIT --> |"getAutomationById()"| API_GET["/api/v1/automations/{id}"]
        UI_MODAL --> |"createAutomation()"| API_CREATE["/api/v1/automations/create"]
    end

    subgraph "Backend Router & Models"
        API_LIST --> ROUTER["open_webui.routers.automations"]
        API_GET --> ROUTER
        API_CREATE --> ROUTER
        ROUTER --> TABLE["AutomationTable"]
        TABLE --> MODEL["Automation"]
    end
```
Sources: [backend/open_webui/routers/automations.py:158-201](), [backend/open_webui/models/automations.py:19-38](), [src/routes/(app)/automations/+page.svelte:130-152](), [src/lib/apis/automations/index.ts:60-135]()

---

## Execution and Scheduling Pipeline

Background execution is driven by a unified polling mechanism that handles automation triggers, calendar alerts, and chat timers.

### Bridging Natural Language Space to Code Entity Space: Scheduler Loop

The diagram below maps the background scheduling worker loop to its internal execution functions and task handlers in the codebase.

```mermaid
graph TD
    subgraph "Background Engine"
        LOOP["scheduler_worker_loop"]
    end

    subgraph "Scheduler Subtasks"
        LOOP --> |"Automations.claim_due()"| AUTO_CHECK["ClaimDueAutomations"]
        LOOP --> |"_check_calendar_alerts()"| CAL_CHECK["CheckCalendarAlerts"]
        LOOP --> |"claim_due_timers()"| TIMER_CHECK["ClaimDueTimers"]
    end

    subgraph "Execution Entities"
        AUTO_CHECK --> EXEC["execute_automation"]
        EXEC --> REQ["_build_request"]
        REQ --> CHAT["chat_completion"]
        EXEC --> RUN_TABLE["AutomationRuns"]
    end
```
Sources: [backend/open_webui/utils/automations.py:68-128](), [backend/open_webui/models/automations.py:41-55]()

---

## Scheduled Automations

The scheduled automation system enables users to configure recurring AI tasks driven by prompts, selected models, and rules defined in iCalendar format. Automations execute headlessly in the backend at scheduled intervals and can route responses directly into new chats, existing folders, or shared channels.

Users interact with automations through views such as `AutomationEditor.svelte`, `AutomationModal.svelte`, and related menu components. Behind the scenes, `AutomationTable` handles database persistence while `AutomationRuns` tracks execution outcomes.

For detailed implementation specifics, run history management, and trigger mechanics, see the **[Scheduled Automations](#20.1)** child page.

Sources: [backend/open_webui/models/automations.py:41-156](), [src/lib/components/automations/AutomationEditor.svelte:35-216](), [src/lib/components/AutomationModal.svelte:45-91]()

---

## Calendar Workspace

The Calendar workspace provides event planning, recurrence rules, RSVP tracking, and reminder alerts. It integrates with the automation scheduler by displaying scheduled automation runs alongside user-created events in calendar views.

The scheduler evaluates upcoming calendar events and automation runtimes using configurable lookahead parameters like `CALENDAR_ALERT_LOOKAHEAD_MINUTES`.

For detailed component architecture, event recurrence logic, and UI workflows, see the **[Calendar Workspace](#20.2)** child page.

Sources: [backend/open_webui/utils/automations.py:56](), [backend/open_webui/utils/automations.py:116-122]()

---

## Security and Permissions

Access to automations and calendar features is governed by global configuration flags and role-based permissions:

- **Feature Flags**: Global toggles (`automations.enable`, `calendar.enable`) control whether the subsystems are active.
- **Role-Based Access Control**: Non-admin users must possess specific permission strings (`features.automations`, `features.calendar`) to interact with the endpoints.
- **Resource Limits**: Automation creation is restricted by limits on maximum count per user (`automations.max_count`) and minimum execution interval (`automations.min_interval`) enforced by `check_automation_limits()`.

Sources: [backend/open_webui/routers/automations.py:44-145]()

---

# Summary

The **Automations and Calendar** module combines background AI task scheduling with calendar-based event management. It relies on a unified worker loop (`scheduler_worker_loop`), persistent SQLAlchemy models (`Automation`, `AutomationRun`), and SvelteKit frontend components.

- Scheduled automations support recurring AI chats and channel postings.
- The calendar workspace coordinates events, reminders, and virtual event expansions.
- Fine-grained permission checks and resource limits secure backend execution.

For detailed documentation, refer to the child pages:
- **[Scheduled Automations](#20.1)**
- **[Calendar Workspace](#20.2)**

---

Sources:
- [backend/open_webui/utils/automations.py:1-128]()
- [backend/open_webui/models/automations.py:19-156]()
- [backend/open_webui/routers/automations.py:35-145]()
- [src/routes/(app)/automations/+page.svelte:130-152]()
- [src/lib/components/automations/AutomationEditor.svelte:35-216]()
- [src/lib/components/AutomationModal.svelte:45-91]()

---

