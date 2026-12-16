<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · extra page End-to-End Test Suites · fetched 2026-11-13 -->

# End-to-End Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/tests/data/WebhookTest.json](src/backend/tests/data/WebhookTest.json)
- [src/backend/tests/data/dynamic_output_component.py](src/backend/tests/data/dynamic_output_component.py)
- [src/frontend/src/CustomNodes/GenericNode/components/NodeOutputParameter/NodeOutputs.tsx](src/frontend/src/CustomNodes/GenericNode/components/NodeOutputParameter/NodeOutputs.tsx)
- [src/frontend/src/CustomNodes/GenericNode/components/OutputComponent/index.tsx](src/frontend/src/CustomNodes/GenericNode/components/OutputComponent/index.tsx)
- [src/frontend/src/components/core/sidebarComponent/index.tsx](src/frontend/src/components/core/sidebarComponent/index.tsx)
- [src/frontend/src/modals/secretKeyModal/index.tsx](src/frontend/src/modals/secretKeyModal/index.tsx)
- [src/frontend/src/pages/FlowPage/components/PageComponent/__tests__/is-event-from-outside-element.test.tsx](src/frontend/src/pages/FlowPage/components/PageComponent/__tests__/is-event-from-outside-element.test.tsx)
- [src/frontend/src/pages/FlowPage/components/PageComponent/utils/is-event-from-outside-element.ts](src/frontend/src/pages/FlowPage/components/PageComponent/utils/is-event-from-outside-element.ts)
- [src/frontend/src/utils/__tests__/createNewFlow.test.ts](src/frontend/src/utils/__tests__/createNewFlow.test.ts)
- [src/frontend/tests/assets/flowtest.json](src/frontend/tests/assets/flowtest.json)
- [src/frontend/tests/core/features/actionsMainPage-shard-1.spec.ts](src/frontend/tests/core/features/actionsMainPage-shard-1.spec.ts)
- [src/frontend/tests/core/features/auto-login-off.spec.ts](src/frontend/tests/core/features/auto-login-off.spec.ts)
- [src/frontend/tests/core/features/componentHoverAdd.spec.ts](src/frontend/tests/core/features/componentHoverAdd.spec.ts)
- [src/frontend/tests/core/features/folders.spec.ts](src/frontend/tests/core/features/folders.spec.ts)
- [src/frontend/tests/core/features/freeze-path.spec.ts](src/frontend/tests/core/features/freeze-path.spec.ts)
- [src/frontend/tests/core/features/freeze.spec.ts](src/frontend/tests/core/features/freeze.spec.ts)
- [src/frontend/tests/core/features/globalVariables.spec.ts](src/frontend/tests/core/features/globalVariables.spec.ts)
- [src/frontend/tests/core/features/playground.spec.ts](src/frontend/tests/core/features/playground.spec.ts)
- [src/frontend/tests/core/features/right-click-dropdown.spec.ts](src/frontend/tests/core/features/right-click-dropdown.spec.ts)
- [src/frontend/tests/core/features/shareable-playground-auth.spec.ts](src/frontend/tests/core/features/shareable-playground-auth.spec.ts)
- [src/frontend/tests/core/features/stop-building.spec.ts](src/frontend/tests/core/features/stop-building.spec.ts)
- [src/frontend/tests/core/features/store-shard-2.spec.ts](src/frontend/tests/core/features/store-shard-2.spec.ts)
- [src/frontend/tests/core/features/traces.spec.ts](src/frontend/tests/core/features/traces.spec.ts)
- [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts](src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts)
- [src/frontend/tests/core/integrations/Basic Prompting.spec.ts](src/frontend/tests/core/integrations/Basic Prompting.spec.ts)
- [src/frontend/tests/core/integrations/Blog Writer.spec.ts](src/frontend/tests/core/integrations/Blog Writer.spec.ts)
- [src/frontend/tests/core/integrations/Document QA.spec.ts](src/frontend/tests/core/integrations/Document QA.spec.ts)
- [src/frontend/tests/core/integrations/Memory Chatbot.spec.ts](src/frontend/tests/core/integrations/Memory Chatbot.spec.ts)
- [src/frontend/tests/core/integrations/Simple Agent.spec.ts](src/frontend/tests/core/integrations/Simple Agent.spec.ts)
- [src/frontend/tests/core/integrations/Travel Planning Agent.spec.ts](src/frontend/tests/core/integrations/Travel Planning Agent.spec.ts)
- [src/frontend/tests/core/integrations/decisionFlow.spec.ts](src/frontend/tests/core/integrations/decisionFlow.spec.ts)
- [src/frontend/tests/core/integrations/similarity.spec.ts](src/frontend/tests/core/integrations/similarity.spec.ts)
- [src/frontend/tests/core/regression/generalBugs-shard-5.spec.ts](src/frontend/tests/core/regression/generalBugs-shard-5.spec.ts)
- [src/frontend/tests/core/regression/generalBugs-shard-9.spec.ts](src/frontend/tests/core/regression/generalBugs-shard-9.spec.ts)
- [src/frontend/tests/core/unit/chatInputOutput.spec.ts](src/frontend/tests/core/unit/chatInputOutput.spec.ts)
- [src/frontend/tests/core/unit/fileUploadComponent.spec.ts](src/frontend/tests/core/unit/fileUploadComponent.spec.ts)
- [src/frontend/tests/extended/features/actionsMainPage-shard-0.spec.ts](src/frontend/tests/extended/features/actionsMainPage-shard-0.spec.ts)
- [src/frontend/tests/extended/features/auto-save-off.spec.ts](src/frontend/tests/extended/features/auto-save-off.spec.ts)
- [src/frontend/tests/extended/features/autoLogin.spec.ts](src/frontend/tests/extended/features/autoLogin.spec.ts)
- [src/frontend/tests/extended/features/bulk-actions.spec.ts](src/frontend/tests/extended/features/bulk-actions.spec.ts)
- [src/frontend/tests/extended/features/deleteComponents.spec.ts](src/frontend/tests/extended/features/deleteComponents.spec.ts)
- [src/frontend/tests/extended/features/deleteFlows.spec.ts](src/frontend/tests/extended/features/deleteFlows.spec.ts)
- [src/frontend/tests/extended/features/dragAndDrop.spec.ts](src/frontend/tests/extended/features/dragAndDrop.spec.ts)
- [src/frontend/tests/extended/features/flowSettings.spec.ts](src/frontend/tests/extended/features/flowSettings.spec.ts)
- [src/frontend/tests/extended/features/loop-component.spec.ts](src/frontend/tests/extended/features/loop-component.spec.ts)
- [src/frontend/tests/extended/features/notifications.spec.ts](src/frontend/tests/extended/features/notifications.spec.ts)
- [src/frontend/tests/extended/features/stop-button-playground.spec.ts](src/frontend/tests/extended/features/stop-button-playground.spec.ts)
- [src/frontend/tests/extended/features/store-shard-1.spec.ts](src/frontend/tests/extended/features/store-shard-1.spec.ts)
- [src/frontend/tests/extended/features/userSettings.spec.ts](src/frontend/tests/extended/features/userSettings.spec.ts)
- [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts](src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts)
- [src/frontend/tests/extended/regression/general-bugs-move-flow-from-folder.spec.ts](src/frontend/tests/extended/regression/general-bugs-move-flow-from-folder.spec.ts)
- [src/frontend/tests/extended/regression/general-bugs-shard-3909.spec.ts](src/frontend/tests/extended/regression/general-bugs-shard-3909.spec.ts)
- [src/frontend/tests/extended/regression/generalBugs-shard-10.spec.ts](src/frontend/tests/extended/regression/generalBugs-shard-10.spec.ts)
- [src/frontend/tests/extended/regression/generalBugs-shard-13.spec.ts](src/frontend/tests/extended/regression/generalBugs-shard-13.spec.ts)
- [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts](src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts)
- [src/frontend/tests/extended/regression/generalBugs-shard-6.spec.ts](src/frontend/tests/extended/regression/generalBugs-shard-6.spec.ts)
- [src/frontend/tests/extended/regression/generalBugs-shard-7.spec.ts](src/frontend/tests/extended/regression/generalBugs-shard-7.spec.ts)
- [src/frontend/tests/utils/add-legacy-components.ts](src/frontend/tests/utils/add-legacy-components.ts)
- [src/frontend/tests/utils/await-bootstrap-test.ts](src/frontend/tests/utils/await-bootstrap-test.ts)
- [src/frontend/tests/utils/clean-old-folders.ts](src/frontend/tests/utils/clean-old-folders.ts)
- [src/frontend/tests/utils/go-to-settings.ts](src/frontend/tests/utils/go-to-settings.ts)
- [src/lfx/tests/data/WebhookTest.json](src/lfx/tests/data/WebhookTest.json)

</details>



## Purpose and scope

This page details the Playwright end-to-end (E2E) testing infrastructure within Langflow, focusing on test organization, shared utilities, test fixtures, specialized test execution patterns (such as serial execution and platform skips), and starter-project integration specifications. It bridges natural language test specifications to the concrete test files and helper modules located under `src/frontend/tests`.

Sources: [src/frontend/tests/core/features/freeze.spec.ts:1-22]()

## Playwright Test Organization

The end-to-end test suites are organized under `src/frontend/tests/core` and `src/frontend/tests/extended`, categorized by functional domain into subdirectories like `features`, `integrations`, `regression`, and `unit`. 

- **Feature Tests**: Validate isolated capabilities such as path freezing (`freeze.spec.ts`, `freeze-path.spec.ts`) [src/frontend/tests/core/features/freeze.spec.ts:8-22](), [src/frontend/tests/core/features/freeze-path.spec.ts:8-27](), build cancellation (`stop-building.spec.ts`) [src/frontend/tests/core/features/stop-building.spec.ts:13-173](), and file upload workflows (`fileUploadComponent.spec.ts`) [src/frontend/tests/core/unit/fileUploadComponent.spec.ts:22-34]().
- **Integration Tests**: Assemble multiple components on the canvas to verify end-to-end data flow and execution, such as decision-making flows (`decisionFlow.spec.ts`) [src/frontend/tests/core/integrations/decisionFlow.spec.ts:15-20]() and loop processing (`loop-component.spec.ts`) [src/frontend/tests/extended/features/loop-component.spec.ts:10-13]().
- **Regression Tests**: Preserve coverage against resolved defects, organized in numbered shards (`generalBugs-shard-3.spec.ts`, `generalBugs-shard-5.spec.ts`, `generalBugs-shard-9.spec.ts`) [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:10-14](), [src/frontend/tests/core/regression/generalBugs-shard-5.spec.ts:54-56](), [src/frontend/tests/core/regression/generalBugs-shard-9.spec.ts:11-14]().
- **Security & Session Cleanup**: Tests cross-session user isolation and database state cleanup (`user-flow-state-cleanup.spec.ts`) [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:10-17]().

Tests make use of Playwright annotations and tags such as `@release`, `@workspace`, `@components`, `@api`, `@database`, and `@workspace` to control test filtering and execution grouping [src/frontend/tests/core/features/freeze.spec.ts:8-11](), [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:10-12](), [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:10-14](). Furthermore, test files that manage shared file system or database resources configure serial execution mode using `test.describe.configure({ mode: "serial" })` to prevent race conditions [src/frontend/tests/core/unit/fileUploadComponent.spec.ts:19-20]().

**Title: "PlaywrightTestDirectoryStructure"**

```mermaid
graph TD
    TestRoot["src/frontend/tests"] --> CoreDir["core/"]
    TestRoot --> ExtDir["extended/"]
    CoreDir --> CoreFeat["features/"]
    CoreDir --> CoreInteg["integrations/"]
    CoreDir --> CoreReg["regression/"]
    CoreDir --> CoreUnit["unit/"]
    ExtDir --> ExtFeat["features/"]
    ExtDir --> ExtInteg["integrations/"]
    ExtDir --> ExtReg["regression/"]
    CoreFeat --> FreezeSpec["freeze.spec.ts"]
    CoreFeat --> StopBuildSpec["stop-building.spec.ts"]
    CoreUnit --> FileUploadSpec["fileUploadComponent.spec.ts"]
    CoreInteg --> DecisionSpec["decisionFlow.spec.ts"]
    ExtReg --> BugShard3["generalBugs-shard-3.spec.ts"]
```

Sources: [src/frontend/tests/core/unit/fileUploadComponent.spec.ts:19-20](), [src/frontend/tests/core/features/freeze.spec.ts:1-22](), [src/frontend/tests/core/integrations/decisionFlow.spec.ts:1-20](), [src/frontend/tests/extended/features/loop-component.spec.ts:1-13](), [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:1-16]()

### Test setup and resilience patterns

To handle environment differences and timing variations, E2E tests incorporate conditional skipping and explicit initialization waits. For instance, tests prone to runner-specific rendering flakiness on Windows CI environments verify platform parameters via `testInfo.project.name` or `process.platform` to conditionally bypass execution [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts:18-21](), [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:14-17]().

Initialization routines use `awaitBootstrapTest` to ensure the application client is fully loaded before executing user actions [src/frontend/tests/core/integrations/decisionFlow.spec.ts:4-20](), [src/frontend/tests/extended/features/userSettings.spec.ts:2-13]().

**Title: "TestExecutionFlowAndResilience"**

```mermaid
flowchart LR
    TestStart["testCallback"] --> Bootstrap["awaitBootstrapTest(page)"]
    Bootstrap --> PlatformCheck["test.skip if Windows CI"]
    PlatformCheck --> SetupFlow["openBlankFlow / openStarterProject"]
    SetupFlow --> UserActions["Interact with ReactFlow Canvas"]
    UserActions --> Assertions["expect assertions & API validation"]
```

Sources: [src/frontend/tests/core/integrations/decisionFlow.spec.ts:1-25](), [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts:12-21](), [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:10-17]()

Sources: [src/frontend/tests/core/integrations/decisionFlow.spec.ts:1-25](), [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts:12-21](), [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:10-17]()

## Shared Test Utilities and Fixtures

The test suites rely on a rich set of shared helpers and custom fixtures imported from `../../fixtures` and utility modules under `src/frontend/tests/utils`.

### Core Utility Functions

| Utility Function | Module Path | Purpose / Description |
|---|---|---|
| `awaitBootstrapTest` | `utils/await-bootstrap-test.ts` | Waits for application initialization and modal dismissal [src/frontend/tests/core/integrations/decisionFlow.spec.ts:4-20]() |
| `openBlankFlow` | `utils/flow/open-blank-flow.ts` | Navigates to a fresh, empty workspace canvas [src/frontend/tests/core/unit/fileUploadComponent.spec.ts:11-38]() |
| `openStarterProject` | `utils/flow/open-starter-project.ts` | Loads pre-built templates like Basic Prompting [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:7-17]() |
| `addComponentFromSidebar` | `utils/flow/add-component-from-sidebar.ts` | Searches and injects graph components via the sidebar [src/frontend/tests/core/unit/fileUploadComponent.spec.ts:10-46]() |
| `adjustScreenView` / `zoomOut` | `utils/adjust-screen-view.ts` | Adjusts ReactFlow canvas zoom and viewport alignment [src/frontend/tests/extended/features/loop-component.spec.ts:3-8]() |
| `seedLoopbackProvider` & `configureLoopbackOpenAI` | `utils/seed-loopback-provider.ts` | Mocks or provisions model provider credentials for offline model runs [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:16-18]() |
| `createActiveUserViaApi` | `utils/auth/manage-users-via-api.ts` | Provisions backend user accounts programmatically for session isolation tests [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:2-83]() |
| `replaceComponentCode` | `utils/flow/replace-component-code.ts` | Dynamically updates a custom component's Python script definition [src/frontend/tests/core/features/stop-building.spec.ts:8-153]() |

Additionally, individual test suites define specialized local helpers. For example, `addComponentAtPosition` in `generalBugs-shard-5.spec.ts` computes bounding boxes, drags component title handles to specific coordinate targets on `#react-flow-id`, and polls until movement completes [src/frontend/tests/core/regression/generalBugs-shard-5.spec.ts:10-52]().

**Title: "SharedUtilityMappings"**

```mermaid
graph TD
    TestFile["Test Spec File"] --> FixtureMod["../../fixtures"]
    TestFile --> Bootstrap["awaitBootstrapTest"]
    TestFile --> FlowHelpers["openBlankFlow / openStarterProject"]
    TestFile --> SidebarHelper["addComponentFromSidebar"]
    TestFile --> CodeReplace["replaceComponentCode"]
    Bootstrap --> BootstrapUtil["src/frontend/tests/utils/await-bootstrap-test.ts"]
    FlowHelpers --> FlowUtil["src/frontend/tests/utils/flow/"]
    SidebarHelper --> SidebarUtil["src/frontend/tests/utils/flow/add-component-from-sidebar.ts"]
    CodeReplace --> CodeUtil["src/frontend/tests/utils/flow/replace-component-code.ts"]
```

Sources: [src/frontend/tests/core/features/stop-building.spec.ts:8-153](), [src/frontend/tests/core/regression/generalBugs-shard-5.spec.ts:10-52](), [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:7-18]()

Sources: [src/frontend/tests/core/features/stop-building.spec.ts:8-153](), [src/frontend/tests/core/regression/generalBugs-shard-5.spec.ts:10-52](), [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:7-18]()

## Starter-Project Integration Specs

Starter projects are heavily tested to guarantee that out-of-the-box workflows load correctly and execute successfully. 

### Basic Prompting and Chat Integration
- **Playground Clipboard & Code Generation**: `generalBugs-shard-3.spec.ts` seeds the loopback provider, opens `TEXTS.templateBasicPrompting`, configures OpenAI loopback bindings, sends a prompt in the playground modal, and validates that clicking `copy-code-button` correctly populates `navigator.clipboard.readText()` with execution snippets [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:16-52]().
- **Output Inspection**: `chatInputOutputUser-shard-1.spec.ts` loads the Basic Prompting template, executes the `Chat Output` node, waits for `TEXTS.toastBuiltSuccessfully`, and verifies that output inspection metadata (`Sender`, `Type`, `User`) is viewable [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts:13-49]().
- **Chat Memory**: `generalBugs-shard-9.spec.ts` attaches a `Message History` component to the Basic Prompting graph context and validates multi-turn memory retrieval across playground chat prompts [src/frontend/tests/core/regression/generalBugs-shard-9.spec.ts:15-130]().

### Advanced Canvas Interactions and Flow Controls
- **Stop Building**: `stop-building.spec.ts` constructs a flow containing a custom component injected with a Python script executing `time.sleep(10000)` [src/frontend/tests/core/features/stop-building.spec.ts:107-158](). It triggers a run, asserts that `stop_building_button` appears, clicks it, and verifies the `build stopped` status message [src/frontend/tests/core/features/stop-building.spec.ts:160-172]().
- **Session Cleanup**: `user-flow-state-cleanup.spec.ts` verifies data isolation by creating a test user via API (`createActiveUserViaApi`), logging into separate sessions, and ensuring user-owned flows do not leak across authentication sessions [src/frontend/tests/core/features/user-flow-state-cleanup.spec.ts:10-196]().

**Title: "StarterProjectExecutionFlow"**

```mermaid
flowchart LR
    StartProj["openStarterProject(page, TEXTS.templateBasicPrompting)"] --> Seed["seedLoopbackProvider(page)"]
    Seed --> Config["configureLoopbackOpenAI(page)"]
    Config --> RunNode["button_run_chat output"]
    RunNode --> Toast["TEXTS.toastBuiltSuccessfully"]
    Toast --> PlaygroundModal["Playground Chat Interface"]
    PlaygroundModal --> SendMsg["sendPlaygroundMessage(...)"]
    SendMsg --> MemoryAssert["Assert multi-turn context persistence"]
```

Sources: [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts:13-49](), [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:16-52](), [src/frontend/tests/core/regression/generalBugs-shard-9.spec.ts:15-130]()

Sources: [src/frontend/tests/extended/integrations/chatInputOutputUser-shard-1.spec.ts:13-49](), [src/frontend/tests/extended/regression/generalBugs-shard-3.spec.ts:16-52](), [src/frontend/tests/core/regression/generalBunn-shard-9.spec.ts:15-130]()

---

