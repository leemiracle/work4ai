<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 5 ComfyUI Workflow Integration · fetched 2026-11-12 -->

# ComfyUI Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/page.tsx/settings/ai-models/page.tsx)
- ai-fusion-video-web/lib/api/comfyui-workflow.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java
- ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java

</details>



## Purpose and Scope

The ComfyUI Workflow Integration subsystem in `ai-fusion-video` (融光) bridges external ComfyUI node graph execution servers with the platform's media generation pipeline. It provides a standardized framework to ingest ComfyUI workflows (in both UI and API JSON formats), bind dynamic node inputs and outputs to system-level parameters, enforce rigorous validation and live test execution gates, maintain immutable workflow versions, and bind published workflows directly to `AiModel` entities for image and video generation tasks [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:87-91](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]().

This is a **PARENT** page. It provides a high-level architectural overview of the subsystem. For deeper implementation details, refer to the following child pages:
- **[Workflow Editor & Bindings UI](#5.1)** — The 6-step workflow wizard, API vs UI format JSON parsing, node inspection, input/output binding editor, and version actions.
- **[ComfyUI Backend Service & Schema](#5.2)** — `ComfyUiWorkflowService` transactional operations, validation/test status gates, code normalization, model binding validation, and database schemas.

---

## Subsystem Architecture & Code Entity Mapping

The ComfyUI integration bridges frontend configuration workflows with backend persistence layers and external ComfyUI REST/WebSocket services. 

```mermaid
graph TD
    UI["ComfyUiWorkflowManagerDialog.tsx"] -->|HTTP Client| API["comfyui-workflow.ts"]
    API -->|REST Endpoints| Controller["ComfyUiWorkflowController"]
    Controller -->|Delegates| Service["ComfyUiWorkflowService.java"]
    Service -->|Persists Workflows| WMapper["ComfyUiWorkflowMapper"]
    Service -->|Persists Versions| VMapper["ComfyUiWorkflowVersionMapper"]
    Service -->|Validates Binding| AMapper["AiModelMapper"]
    Service -->|Executes Test| DocService["ComfyUiWorkflowDocumentService"]
    WMapper --> DB[("afv_comfyui_workflow")]
    VMapper --> DBV[("afv_comfyui_workflow_version")]
    AMapper --> DBModel[("afv_ai_model")]
```
*Sources: [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:27-159](), [ai-fusion-video-web/lib/api/comfyui-workflow.ts:115-170](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:28-41](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-46]()*

---

## Workflow Lifecycle & Versioning State Machine

Workflows transition through distinct phases—from initial draft creation and JSON normalization to validation, live connectivity testing, publication, and binding to an active model.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Draft : "createWorkflow()"
    Draft --> Validated : "validateVersion()"
    Validated --> Tested : "testVersion()"
    Tested --> Published : "publishVersion()"
    Published --> ActiveModel : "validateModelBinding()"
    ActiveModel --> TaskExecution : "Image/Video Task"
```
*Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:42-127](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:90-158]()*

---

## 5.1 Workflow Editor & Bindings UI

The frontend workflow management interface allows administrators to import ComfyUI API-JSON files, configure node input mappings (such as prompt text, dimensions, and seed values), designate output media roles, and execute online validation and dry-run tests directly from the settings panel [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:87-91]().

For detailed coverage of the 6-step workflow wizard, API versus UI JSON parsing strategies, node inspection tools, and version management actions, see [Workflow Editor & Bindings UI](#5.1).

*Sources: [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:27-159](), [ai-fusion-video-web/lib/api/comfyui-workflow.ts:1-170]()*

---

## 5.2 ComfyUI Backend Service & Schema

The backend subsystem manages transaction boundaries, schema consistency, code normalization, and publication gates. Core operations are encapsulated inside `ComfyUiWorkflowService`, backed by immutable version tables (`afv_comfyui_workflow_version`) and foreign key constraints linking generation tasks to specific verified workflow versions [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:28-117](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]().

For detailed coverage of transactional service methods, status gating rules, model binding checks, and async task execution polling design notes, see [ComfyUI Backend Service & Schema](#5.2).

*Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:28-146](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:28-158]()*

---

