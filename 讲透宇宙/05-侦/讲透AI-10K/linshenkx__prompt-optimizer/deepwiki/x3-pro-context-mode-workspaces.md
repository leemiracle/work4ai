<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · extra page Pro/Context Mode Workspaces · fetched 2026-11-19 -->

# Pro/Context Mode Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/TestAreaPanel.vue](packages/ui/src/components/TestAreaPanel.vue)
- [packages/ui/src/components/TestControlBar.vue](packages/ui/src/components/TestControlBar.vue)
- [packages/ui/src/components/context-mode/ContextEditor.vue](packages/ui/src/components/context-mode/ContextEditor.vue)
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue](packages/ui/src/components/context-mode/ContextUserTestPanel.vue)
- [packages/ui/src/components/context-mode/ConversationManager.vue](packages/ui/src/components/context-mode/ConversationManager.vue)
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue](packages/ui/src/components/context-mode/ConversationTestPanel.vue)
- [packages/ui/src/components/tool/ToolManagerModal.vue](packages/ui/src/components/tool/ToolManagerModal.vue)
- [packages/ui/src/composables/variable/index.ts](packages/ui/src/composables/variable/index.ts)
- [packages/ui/src/composables/variable/useTestVariableManager.ts](packages/ui/src/composables/variable/useTestVariableManager.ts)
- [packages/ui/src/composables/variable/useVariableAwareInputBridge.ts](packages/ui/src/composables/variable/useVariableAwareInputBridge.ts)
- [packages/ui/src/types/components.ts](packages/ui/src/types/components.ts)
- [packages/ui/tests/unit/composables/useTestVariableManager.renameVariable.spec.ts](packages/ui/tests/unit/composables/useTestVariableManager.renameVariable.spec.ts)

</details>



This page details the implementation and architecture of the two advanced Pro/Context Mode workspaces in the prompt optimization system: `ContextSystemWorkspace` and `ContextUserWorkspace`. These workspaces provide multi-turn conversation context management via `ConversationManager` and variable-based testing via `ContextUserTestPanel`.

---

## 1. Workspace Architecture Overview

Both `ContextSystemWorkspace` and `ContextUserWorkspace` utilize a split-pane layout with dedicated Pinia session stores (`useProMultiMessageSession` and `useProVariableSession`) to maintain application state across re-renders and workspace switches.

### Common Layout Pattern

The layout divides the interface into a primary left optimization pane and a right testing/evaluation pane.

**Diagram: Workspace UI Structure (Code Entity Mapping)**
```mermaid
graph TB
    subgraph "ProContextModeWorkspaceUI ["packages/ui/src/components/context-mode/"]"
        subgraph "LeftPane ["mainSplitLeftPct"]"
            CONV_MGR["ConversationManager.vue"]
            USER_INPUT["InputPanelUI.vue"]
        end
        
        subgraph "RightPane ["1fr"]"
            TEMP_VARS["TemporaryVariablesPanel.vue"]
            TEST_CTRL["TestControlBar.vue"]
            TEST_PANEL["ContextUserTestPanel.vue"]
        end
        
        CONV_MGR --> TEMP_VARS
        USER_INPUT --> TEST_CTRL
        TEST_CTRL --> TEST_PANEL
    end
```

Sources:
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]()
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-2]()
- [packages/ui/src/components/TestControlBar.vue:2-53]()

### Session Store Architecture

Each workspace binds to a specific sub-mode configuration:

| Workspace | Session Store | Sub-Mode Key | Stored State |
| :--- | :--- | :--- | :--- |
| **ContextSystemWorkspace** | `useProMultiMessageSession` | `pro-multi` | `conversationMessages`, `selectedMessageId`, tools, models, test variants [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-2]() |
| **ContextUserWorkspace** | `useProVariableSession` | `pro-variable` | `prompt`, `optimizedPrompt`, `reasoning`, versions, test variants [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]() |

Sources:
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]()
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-2]()

---

## 2. ContextSystemWorkspace (Pro-Multi Mode)

`ContextSystemWorkspace` handles multi-turn conversation contexts using `ConversationManager` (`[packages/ui/src/components/context-mode/ConversationManager.vue:2-100]()`) to manage sequences of system, user, assistant, and tool messages.

### Component Structure and Data Flow

**Diagram: System Mode Data Flow (Code Entity Mapping)**
```mermaid
graph TB
    subgraph "ContextSystemModule ["packages/ui/src/components/context-mode/"]"
        SESSION["useProMultiMessageSession"]
        CONV_MGR["ConversationManager.vue"]
        CONV_TEST["ConversationTestPanel.vue"]
        TOOL_MODAL["ToolManagerModal.vue"]
    end
    
    SESSION -- "messages" --> CONV_MGR
    CONV_MGR -- "open-tool-manager" --> TOOL_MODAL
    CONV_MGR -- "messageSelect" --> CONV_TEST
```

Sources:
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:31-60]()
- [packages/ui/src/components/context-mode/ConversationManager.vue:1-141]()
- [packages/ui/src/components/tool/ToolManagerModal.vue:1-125]()

### ConversationManager Integration and Tool Calls

- **Role Management**: Supports role assignment (`system`, `user`, `assistant`, `tool`) via `ConversationManager.vue` (`[packages/ui/src/components/context-mode/ConversationManager.vue:118-132]()`).
- **Tool Definitions**: Allows users to manage function call definitions via `ToolManagerModal` (`[packages/ui/src/components/tool/ToolManagerModal.vue:1-175]()`). Tool execution results and calls are rendered through `ToolCallDisplay` (`[packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-78]()`).

Sources:
- [packages/ui/src/components/context-mode/ConversationManager.vue:118-132]()
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-120]()
- [packages/ui/src/components/tool/ToolManagerModal.vue:1-175]()

---

## 3. ContextUserWorkspace (Pro-Variable Mode)

`ContextUserWorkspace` optimizes a single user prompt while supporting variable-based testing via `ContextUserTestPanel` (`[packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-91]()`).

### Variable Management and Extraction

Variables are managed via `useTestVariableManager` (`[packages/ui/src/composables/variable/useTestVariableManager.ts:37-203]()`), which enforces a three-tier precedence model:

1. **Global Variables**: Persisted across sessions (`options.globalVariables`).
2. **Temporary Variables**: Scoped to the current test run (`testVariables`).
3. **Predefined Variables**: Built-in context parameters (`options.predefinedVariables`).

The `useVariableAwareInputBridge` (`[packages/ui/src/composables/variable/useVariableAwareInputBridge.ts:62-161]()`) synchronizes variable maps with input components, computes runtime placeholders, and manages persistence callbacks (`saveGlobalVariable`, `saveTemporaryVariable`).

Sources:
- [packages/ui/src/composables/variable/useTestVariableManager.ts:37-203]()
- [packages/ui/src/composables/variable/useVariableAwareInputBridge.ts:62-161]()
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-90]()

---

## 4. Shared Components and Logic

### Prompt Display Adapter Pattern

Workspaces map optimization states to `PromptPanelUI` using adapter hooks:
- `displayedOriginalPrompt`: Binds to the source string or active message content.
- `displayedOptimizedPrompt`: Binds to the optimization result.
- `displayedIsOptimizing`: Tracks asynchronous processing states.

Sources:
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:108-130]()

### ContextEditor Modal

`ContextEditor` (`[packages/ui/src/components/context-mode/ContextEditor.vue:1-155]()`) provides a full-screen editing container for managing conversation states, variables, and tool schemas concurrently, referencing standard interfaces defined in `[packages/ui/src/types/components.ts:148-203]()`.

Sources:
- [packages/ui/src/components/context-mode/ContextEditor.vue:1-155]()
- [packages/ui/src/types/components.ts:148-203]()

---

## 5. Testing Implementation and Tool Calls

Test execution relies on distinct composables depending on the mode:
- Single-user variable testing coordinated through `ContextUserTestPanel.vue` (`[packages/ui/src/components/context-mode/ContextUserTestPanel.vue:13-36]()`).
- Multi-turn conversation and tool calls rendered via `ConversationTestPanel.vue` (`[packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-120]()`) and controlled via `TestControlBar.vue` (`[packages/ui/src/components/TestControlBar.vue:2-53]()`).

Sources:
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-90]()
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-120]()
- [packages/ui/src/components/TestControlBar.vue:2-53]()

---

## 6. Key Functional Differences

| Feature | ContextSystemWorkspace | ContextUserWorkspace |
| :--- | :--- | :--- |
| **Input Type** | Multi-turn `ConversationMessage[]` | Single `string` prompt [packages/ui/src/types/components.ts:81-83]() |
| **Tool Support** | Full tool call definition and display | Not supported [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-78]() |
| **Variable Extraction** | Within individual messages | Global prompt level [packages/ui/src/composables/variable/useTestVariableManager.ts:37-87]() |
| **Workspace Mode** | `pro-multi` | `pro-variable` [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]() |

Sources:
- [packages/ui/src/types/components.ts:81-83]()
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-78]()
- [packages/ui/src/composables/variable/useTestVariableManager.ts:37-87]()
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]()

---

