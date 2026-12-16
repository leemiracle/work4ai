<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · extra page UI v2 Automations · fetched 2026-11-19 -->

# UI v2 Automations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/events-coverage](scripts/events-coverage)
- [src/prefect/automations.py](src/prefect/automations.py)
- [src/prefect/client/orchestration/_automations/__init__.py](src/prefect/client/orchestration/_automations/__init__.py)
- [src/prefect/client/orchestration/_automations/client.py](src/prefect/client/orchestration/_automations/client.py)
- [src/prefect/events/__init__.py](src/prefect/events/__init__.py)
- [src/prefect/events/actions.py](src/prefect/events/actions.py)
- [src/prefect/events/filters.py](src/prefect/events/filters.py)
- [src/prefect/events/schemas/automations.py](src/prefect/events/schemas/automations.py)
- [src/prefect/events/schemas/deployment_triggers.py](src/prefect/events/schemas/deployment_triggers.py)
- [tests/events/client/test_automations_server_compatibility.py](tests/events/client/test_automations_server_compatibility.py)
- [tests/events/client/test_deployment_trigger_schema.py](tests/events/client/test_deployment_trigger_schema.py)
- [tests/events/server/actions/test_deleting_flow_run.py](tests/events/server/actions/test_deleting_flow_run.py)
- [tests/test_automations.py](tests/test_automations.py)
- [ui-v2/src/components/automations/action-details/action-details.stories.tsx](ui-v2/src/components/automations/action-details/action-details.stories.tsx)
- [ui-v2/src/components/automations/action-details/action-details.tsx](ui-v2/src/components/automations/action-details/action-details.tsx)
- [ui-v2/src/components/automations/automations-wizard/automation-schema.test.ts](ui-v2/src/components/automations/automations-wizard/automation-schema.test.ts)
- [ui-v2/src/components/automations/automations-wizard/automation-schema.ts](ui-v2/src/components/automations/automations-wizard/automation-schema.ts)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.stories.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.stories.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/use-edit-automation.test.ts](ui-v2/src/components/automations/automations-wizard/use-edit-automation.test.ts)
- [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts](ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts)
- [ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.stories.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.stories.tsx)
- [ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.test.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.test.tsx)
- [ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.test.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.test.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/index.ts](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/index.ts)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.test.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.test.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/rrule-schedule-form.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/rrule-schedule-form.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.test.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.test.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.test.ts](ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.test.ts)
- [ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.ts](ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.ts)
- [ui-v2/src/components/ui/cron-input/cron-input.test.tsx](ui-v2/src/components/ui/cron-input/cron-input.test.tsx)
- [ui-v2/src/components/ui/cron-input/cron-input.tsx](ui-v2/src/components/ui/cron-input/cron-input.tsx)
- [ui-v2/src/components/ui/cron-input/index.ts](ui-v2/src/components/ui/cron-input/index.ts)
- [ui-v2/src/components/ui/cron-input/utils.ts](ui-v2/src/components/ui/cron-input/utils.ts)
- [ui-v2/src/components/ui/schedule-badge/index.tsx](ui-v2/src/components/ui/schedule-badge/index.tsx)
- [ui-v2/src/components/ui/schedule-badge/schedule-badge.test.tsx](ui-v2/src/components/ui/schedule-badge/schedule-badge.test.tsx)
- [ui-v2/src/components/ui/timezone-select/timezone-select.test.tsx](ui-v2/src/components/ui/timezone-select/timezone-select.test.tsx)
- [ui-v2/src/components/ui/timezone-select/timezone-select.tsx](ui-v2/src/components/ui/timezone-select/timezone-select.tsx)

</details>



The Automations feature in UI v2 provides a graphical interface for creating and managing automated responses to system events and state changes. It utilizes a multi-step wizard pattern to guide users through configuring triggers, defining actions, and specifying automation metadata.

## Automation Wizard

The `AutomationWizard` is the central component for creating and editing automations. It uses a multi-step form architecture managed by `react-hook-form` and a schema-driven approach to validation and data transformation.

### Data Flow and Transformation

The wizard operates on a unified form schema defined in `automation-schema.ts`. Because the API structure for automations differs from the flat structure required by UI form fields, the system uses transformation utilities to map between the two. Specifically, the UI uses the constant `UNASSIGNED` to represent resource IDs that should be treated as `null` (inferred) by the backend [ui-v2/src/components/automations/automations-wizard/automation-schema.ts:2,37,43]().

| Direction | Function | Purpose |
| :--- | :--- | :--- |
| **API → Form** | `transformAutomationToFormValues` | Converts an `Automation` object into `AutomationWizardFormInput`. Handles converting `null` resource IDs to the `UNASSIGNED` constant [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:241-251](). |
| **Form → API** | `transformFormValuesToApi` | Converts validated `AutomationWizardSchema` output into an `AutomationUpdate` payload. Removes UI-only fields and ensures proper typing for the backend [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:258-267](). |

### Wizard Steps

The wizard consists of three distinct steps:

1.  **Trigger Step**: Defines the conditions under which the automation runs.
2.  **Actions Step**: Defines one or more actions to execute when the trigger fires.
3.  **Details Step**: Configures the name and description of the automation.

### Natural Language to Code Entity Mapping: Wizard Flow

The following diagram maps the logical steps of the automation creation process to the React components and hooks that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define 'When' (Trigger)"]
        B["Define 'Do' (Actions)"]
        C["Define 'Who' (Metadata)"]
    end

    subgraph "Code Entity Space"
        A --> T_STEP["TriggerStep"]
        B --> A_STEP["ActionsStep"]
        C --> D_STEP["DetailsStep"]
        
        T_STEP --> WIZARD["AutomationWizard (automation-wizard.tsx)"]
        A_STEP --> WIZARD
        D_STEP --> WIZARD
        
        WIZARD --> SCHEMA["AutomationWizardSchema (automation-schema.ts)"]
        WIZARD --> FORM["useForm (react-hook-form)"]
WIZARD --> EDIT_HOOK["useEditAutomation (use-edit-automation.ts)"]
    end
```
**Sources:** [ui-v2/src/components/automations/automations-wizard/automation-schema.ts:224-235](), [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:97-102]()

---

## Trigger Configuration

The trigger configuration allows users to select from pre-defined templates or create a custom event trigger.

### Trigger Templates
The UI provides specialized fields for common orchestration events, identified by `TriggerTemplateSchema` [ui-v2/src/components/automations/automations-wizard/automation-schema.ts:116-122]():
*   **Deployment Status**: Configures triggers based on deployment availability.
*   **Flow Run State**: Triggers based on state transitions (e.g., "Failed", "Crashed").
*   **Work Pool/Queue Status**: Monitors the health of infrastructure components.

### Custom Triggers
The `CustomTriggerFields` component enables fine-grained control over `EventTrigger` schemas [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:45]():
*   **Posture**: `Reactive` (respond to presence of events) or `Proactive` (respond to absence of events) [src/prefect/events/schemas/automations.py:40-43,183-190]().
*   **Event Matching**: Selecting specific event names in the `expect` field [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:55-78]().
*   **Resource Filtering**: Filtering by specific resource IDs in the `match` field using `EventResourceCombobox` [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:80-107]().
*   **Thresholds and Duration**: Configuring `threshold` (event count) and `within` (time period) [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:109-144](). Proactive triggers require a minimum `within` period of 10 seconds [src/prefect/events/schemas/automations.py:211-215]().

**Sources:** [src/prefect/events/schemas/automations.py:146-208](), [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:45-211]()

---

## Action Configuration

Actions represent the "Do" part of an automation. The UI supports a variety of actions, defined in the backend by the `Action` base class [src/prefect/events/actions.py:14-17]().

### Action Types and Resolution
Each action is identified by a `type` string. The `ActionDetails` component uses `ACTION_TYPE_TO_STRING` to provide human-readable labels [ui-v2/src/components/automations/action-details/action-details.tsx:22-41]().

| Action Type | Code Entity | Description |
| :--- | :--- | :--- |
| `run-deployment` | `RunDeployment` | Runs a specific or inferred deployment with parameters [src/prefect/events/actions.py:60-85](). |
| `change-flow-run-state` | `ChangeFlowRunState` | Transitions a flow run to a new `StateType` [src/prefect/events/actions.py:100-121](). |
| `send-notification` | `SendNotification` | Sends a message via a notification block [src/prefect/events/actions.py:160-169](). |
| `call-webhook` | `CallWebhook` | Triggers an external HTTP endpoint [src/prefect/events/actions.py:147-158](). |
| `pause-work-pool` | `PauseWorkPool` | Pauses a specific or inferred work pool [src/prefect/events/actions.py:191-195](). |

### Natural Language to Code Entity Mapping: Action Logic

The following diagram illustrates how an automation action is represented in the system, bridging the gap between the UI components and the Pydantic schemas.

```mermaid
graph LR
    subgraph "Input Action"
        ACT["AutomationAction (action-details.tsx)"]
    end

    subgraph "UI Component Space"
        ACT --> DETAILS["ActionDetailsType"]
        DETAILS --> |"selected"| RES["DeploymentActionDetails"]
        DETAILS --> |"inferred"| INF["InferredAction"]
        DETAILS --> |"notifications"| NOTIF["BlockDocumentActionDetails"]
    end

    subgraph "Backend Schema Space"
        ACT --> PY_ACT["Action (actions.py)"]
        PY_ACT --> RUN["RunDeployment"]
        PY_ACT --> STATE["ChangeFlowRunState"]
        PY_ACT --> NOTI_S["SendNotification"]
    end
```
**Sources:** [src/prefect/events/actions.py:14-202](), [ui-v2/src/components/automations/action-details/action-details.tsx:83-186]()

---

## Editing and Deletion

### Edit Mode
Editing an automation involves a round-trip where the current state is fetched and transformed back into form values. The `useEditAutomation` hook manages this lifecycle:
*   **Fetching**: Retrieves the automation by ID [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:92-99]().
*   **Transformation**: The `transformActionToFormValue` function strips the `source` field (re-inferred by Zod during submission) and converts `null` IDs to `UNASSIGNED` [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:108-188]().
*   **Updating**: Sends a `PUT` request to the server using the `useReplaceAutomation` mutation [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:6-7]().

### Deployment-Linked Automations
The system supports `DeploymentTriggerTypes` which allow triggers to be defined directly within deployment YAML. These are translated into standard automations via the `as_automation()` method on the `Trigger` class [src/prefect/events/schemas/automations.py:81-101](). The `owner_resource` for these automations is typically prefixed with `prefect.deployment.` [src/prefect/events/schemas/automations.py:66-67]().

**Sources:** [src/prefect/events/schemas/automations.py:81-101](), [src/prefect/events/schemas/deployment_triggers.py:1-37](), [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:241-267]()

---

