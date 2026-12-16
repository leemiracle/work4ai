<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · extra page Basic Mode Workspaces · fetched 2026-11-19 -->

# Basic Mode Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/src/composables/prompt/useContextUserOptimization.ts](packages/ui/src/composables/prompt/useContextUserOptimization.ts)
- [packages/ui/src/composables/prompt/useContextUserTester.ts](packages/ui/src/composables/prompt/useContextUserTester.ts)
- [packages/ui/src/composables/prompt/useConversationOptimization.ts](packages/ui/src/composables/prompt/useConversationOptimization.ts)
- [packages/ui/src/composables/prompt/useConversationTester.ts](packages/ui/src/composables/prompt/useConversationTester.ts)
- [packages/ui/src/composables/prompt/usePromptOptimizer.ts](packages/ui/src/composables/prompt/usePromptOptimizer.ts)
- [packages/ui/src/composables/prompt/usePromptTester.ts](packages/ui/src/composables/prompt/usePromptTester.ts)
- [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts](packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts)
- [packages/ui/tests/integration/basic-workspace-logic.spec.ts](packages/ui/tests/integration/basic-workspace-logic.spec.ts)
- [packages/ui/tests/integration/context-user-optimization.spec.ts](packages/ui/tests/integration/context-user-optimization.spec.ts)
- [packages/ui/tests/integration/conversation-optimization.spec.ts](packages/ui/tests/integration/conversation-optimization.spec.ts)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)

</details>



## Purpose and Scope

Basic Mode provides a simplified interface for prompt optimization focused on single-prompt workflows. This page documents the two primary workspace components (`BasicSystemWorkspace` and `BasicUserWorkspace`) that implement the Basic Mode user interface, their split-panel architecture, session state management via `useBasicWorkspaceLogic`, and basic testing capabilities [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-143](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-140](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-78]().

A key feature in Basic Mode test variants is the single-image attachment capability, allowing users to test how text-based prompts (System or User) perform when processing multimodal inputs without switching to full Image Mode.

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-6](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-6](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-78]()

---

## Component Architecture & Implementation Mapping

The architecture bridges user intent in the Natural Language Space directly to Vue components, composables, and core services in the Code Entity Space.

**Diagram: Natural Language to Code Entity Space Mapping**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL1[""Optimize system prompt with template and model""]
        NL2[""Optimize user prompt with custom variable""]
        NL3[""Test single prompt with multimodal image attachment""]
    end

    subgraph "Code_Entity_Space"
        subgraph "Workspaces"
            BS["BasicSystemWorkspace.vue"]
            BU["BasicUserWorkspace.vue"]
        end
        subgraph "Composables"
            UBL["useBasicWorkspaceLogic.ts"]
        end
        subgraph "Core Services"
            PS["PromptService.optimizePromptStream"]
            HM["HistoryManager.createNewChain"]
        end
    end

    NL1 --> BS
    NL2 --> BU
    NL3 --> BS
    BS --> UBL
    BU --> UBL
    UBL --> PS
    UBL --> HM
```

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-143](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-140](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-209]()

---

## System vs. User Workspaces

While `BasicSystemWorkspace` and `BasicUserWorkspace` share the identical layout structure and underlying optimization orchestration via `useBasicWorkspaceLogic`, they target different optimization modes and template categories [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:68-82]().

| Aspect | BasicSystemWorkspace | BasicUserWorkspace |
|--------|---------------------|-------------------|
| **File Path** | `packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue` | `packages/ui/src/components/basic-mode/BasicUserWorkspace.vue` |
| **Optimization Mode** | `system` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:71]() | `user` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:71]() |
| **Template Category** | `optimize` [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:120-135]() | `userOptimize` [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:120-135]() |
| **Data Attribute** | `data-mode="basic-system"` [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:5]() | `data-mode="basic-user"` [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:5]() |

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-143](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-140](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:68-82]()

---

## Split-Panel Layout & Data Flow Architecture

The workspaces utilize a CSS Grid split-pane layout. Actions triggered from the input panels flow through `useBasicWorkspaceLogic` to invoke core streaming optimization services and persist state snapshots.

**Diagram: Data Flow and Execution Architecture**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserAction[""Trigger prompt optimization or test execution with image attachment""]
    end

    subgraph "Code_Entity_Space"
        subgraph "UI Layer"
            Input["InputPanel.vue"]
        end
        subgraph "Logic Layer"
            Logic["useBasicWorkspaceLogic.ts"]
        end
        subgraph "Service Layer"
            PromptSvc["PromptService.optimizePromptStream"]
        end
        subgraph "Storage Layer"
            SessionStore["BasicSessionStore"]
        end
    end

    UserAction --> Input
    Input --> Logic
    Logic --> PromptSvc
    PromptSvc --> SessionStore
```

Sources: [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:163-209](), [packages/ui/src/components/InputPanel.vue:1-155]()

### Layout Implementation Details
- **Grid Template**: Columns are defined dynamically via `gridTemplateColumns: "${mainSplitLeftPct}% 12px 1fr"` [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:18](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:18]().
- **State Synchronization**: Session persistence manages active split percentages, selected optimize/test models, template identifiers, and current chain states via `BasicSessionStore` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:37-66]().

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:15-26](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:15-26](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:37-66]()

---

## Session State and Persistence

Basic mode workspaces rely on Pinia session stores parameterized by `useBasicWorkspaceLogic`. 

### Key Persistence Features
- **Lightweight State References**: Stores maintain string keys (`selectedOptimizeModelKey`, `selectedTestModelKey`) and IDs (`selectedTemplateId`) rather than instantiated service objects [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:138-156]().
- **Version Tracking**: `chainId` and `versionId` link active editing sessions directly to persistent history chains handled by `HistoryManager` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:41-42](), [packages/ui/tests/integration/basic-workspace-logic.spec.ts:90-96]().

Sources: [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:37-156](), [packages/ui/tests/integration/basic-workspace-logic.spec.ts:35-77]()

---

## Basic Testing & Single-Image Attachment

Testing capabilities within Basic Mode are powered by test panels and orchestrated through `useBasicWorkspaceLogic`:
- **Multi-Variant Testing**: Side-by-side comparison of multiple prompt variants or test models.
- **Single-Image Attachment**: Allows attaching one image per test payload to evaluate multimodal prompts without switching modes.

Sources: [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-209]()

---

