<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 9 Automations System · fetched 2026-11-19 -->

# Automations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/automations/automation-setup-panel.test.tsx](__tests__/components/automations/automation-setup-panel.test.tsx)
- [__tests__/components/features/home/automation-run-health.test.ts](__tests__/components/features/home/automation-run-health.test.ts)
- [src/api/automation-form-session.ts](src/api/automation-form-session.ts)
- [src/api/automation-setup-types.ts](src/api/automation-setup-types.ts)
- [src/components/features/automations/setup/automation-setup-panel.tsx](src/components/features/automations/setup/automation-setup-panel.tsx)
- [src/components/features/automations/setup/automation-setup-prompt-stack.tsx](src/components/features/automations/setup/automation-setup-prompt-stack.tsx)
- [src/components/features/home/featured-automations/automation-run-health.ts](src/components/features/home/featured-automations/automation-run-health.ts)
- [src/manifests/types.ts](src/manifests/types.ts)
- [src/utils/automation-edit-draft.ts](src/utils/automation-edit-draft.ts)

</details>



The Automations System provides a robust framework for creating, managing, and monitoring automated agent workflows. Unlike standard interactive conversations, automations are designed to be triggered by external events (webhooks) or schedules (cron), allowing agents to perform repetitive tasks like PR reviews, security scanning, or daily status reports autonomously.

## System Architecture

The automations feature is implemented as a sidecar service that interfaces with the OpenHands agent-server [src/api/automation-service/automation-service.api.ts:1-60](). It uses a manifest-driven approach where automation capabilities and UI forms are defined by an interface specification [src/components/features/automations/setup/automation-setup-panel.tsx:25-53]().

### Automation Topology
```mermaid
graph TB
    subgraph "Frontend (Agent Canvas)"
        UI["AutomationSetupPanel<br/>src/components/features/automations/setup/automation-setup-panel.tsx"]
        Service["AutomationService<br/>src/api/automation-service/automation-service.api.ts"]
        FormSession["AutomationFormSession<br/>src/api/automation-form-session.ts"]
    end

    subgraph "Automation Sidecar (/api/automation)"
        API["Automation API Engine"]
        Scheduler["Cron/Event Scheduler"]
        GitSync["Git Sync Subsystem"]
    end

    subgraph "Agent Server (/api)"
        Sandbox["Agent Sandbox"]
        Bash["Bash Command Execution"]
        LLM["LLM Integration"]
    end

    UI --> FormSession
    UI --> Service
    Service --> API
    API --> Scheduler
    API --> GitSync
    Scheduler --> Sandbox
    Sandbox --> Bash
    Bash --> LLM
```

**Sources:**
- [src/api/automation-service/automation-service.api.ts:1-60]()
- [src/components/features/automations/setup/automation-setup-panel.tsx:25-53]()
- [src/api/automation-form-session.ts:1-38]()

---

## Core Subsystems

### Automation Service and API
The `AutomationService` acts as the primary transport layer for automation management [src/api/automation-service/automation-service.api.ts:1-60](). It handles communication with local sidecars and backend transports, supporting multi-step creation flows, draft validation, tarball uploads, and server-side draft execution [__tests__/components/automations/automation-setup-panel.test.tsx:149-167]().

For details, see [Automation Service and API](#9.1).

**Sources:**
- [src/api/automation-service/automation-service.api.ts:1-60]()
- [__tests__/components/automations/automation-setup-panel.test.tsx:149-167]()

### Automation Types and Manifests
Automations are defined by `AutomationSpec`, `AutomationRun`, and form draft specifications [src/api/automation-setup-types.ts:1-79](). The system uses manifest-setup dialogs, draft form sessions [`src/api/automation-form-session.ts`](), repository source utilities [`src/utils/automation-repo-sources.ts`](), and edit draft mappers [src/utils/automation-edit-draft.ts:103-159]() to configure schedules and timeouts.

For details, see [Automation Types and Manifests](#9.2).

**Sources:**
- [src/api/automation-setup-types.ts:1-79]()
- [src/api/automation-form-session.ts:1-38]()
- [src/utils/automation-edit-draft.ts:103-159]()

### Automation UI: List, Detail, and Activity
The UI provides a comprehensive management interface via dashboards, `AutomationSetupPanel` [src/components/features/automations/setup/automation-setup-panel.tsx:24-25](), and activity log viewers [src/components/features/automations/setup/automation-setup-panel.tsx:102-102](). Users can monitor execution history, check run statuses [src/components/features/home/featured-automations/automation-run-health.ts:19-42](), filter trigger sources [src/components/features/home/featured-automations/automation-run-health.ts:73-80](), and configure parameters.

For details, see [Automation UI: List, Detail, and Activity](#9.3).

**Sources:**
- [src/components/features/automations/setup/automation-setup-panel.tsx:24-102]()
- [src/components/features/home/featured-automations/automation-run-health.ts:19-80]()

### Automation Git Sync
The Git Sync subsystem allows automations to be synchronized with remote repositories using configuration forms, remote URL parsing utilities, and status components on dedicated routes.

For details, see [Automation Git Sync](#9.4).

**Sources:**
- [src/api/automation-service/automation-service.api.ts:1-60]()

---

## Telemetry and Monitoring

The automations system integrates with telemetry services to track user interactions, setup funnels, and draft validation states across the automation engine.

### Telemetry Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Setup["Automation Setup Form Session"]
        Health["Automation Run Health Check"]
    end

    subgraph "Code Entity Space"
        FormSession["initializeAutomationFormSession<br/>src/api/automation-form-session.ts"]
        EditDraft["setupDraftFromAutomation<br/>src/utils/automation-edit-draft.ts"]
        RunHealth["deriveRunHealth<br/>src/components/features/home/featured-automations/automation-run-health.ts"]
        ServiceAPI["AutomationService<br/>src/api/automation-service/automation-service.api.ts"]
    end

    Setup --> FormSession
    FormSession --> EditDraft
    EditDraft --> ServiceAPI
    Health --> RunHealth
```

| Event Name / Action | Trigger Point | Code Location |
|---|---|---|
| `initializeAutomationFormSession` | Session state boot | [src/api/automation-form-session.ts:31-33]() |
| `setupDraftFromAutomation` | Automation edit transition | [src/utils/automation-edit-draft.ts:103-159]() |
| `deriveRunHealth` | Run health badge resolution | [src/components/features/home/featured-automations/automation-run-health.ts:19-42]() |

**Sources:**
- [src/api/automation-form-session.ts:31-33]()
- [src/utils/automation-edit-draft.ts:103-159]()
- [src/components/features/home/featured-automations/automation-run-health.ts:19-42]()

---

