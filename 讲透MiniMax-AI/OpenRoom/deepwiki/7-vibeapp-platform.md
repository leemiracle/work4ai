<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 7 VibeApp Platform · fetched 2026-12-14 -->

# VibeApp Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



The VibeApp Platform is the micro-frontend architecture that enables independent mini-applications (VibeApps) to run in isolated iframes within the OpenRoom desktop environment. Each VibeApp is a self-contained React application that communicates with the AI agent through a structured message-passing system.

This page introduces the platform architecture, isolation model, and core contracts that all VibeApps must satisfy.

For detailed implementation, see the child pages:
- Runtime isolation, iframe architecture, and app registration → Page 7.1
- Lifecycle state machine and postMessage-based communication → Page 7.2
- Repository pattern and file storage integration → Page 7.3

For the AI workflow that generates VibeApp code, see Page 8.

## Development Modes

The VibeApp Platform supports two development modes through the `vibeContainerMock` system.

### Standalone Mode

VibeApps can run independently outside the Shell for faster development iteration:
- File operations delegated to `diskStorage` (IndexedDB)
- Actions communicate via local event bus
- No iframe isolation (runs in main window)
- `initVibeApp()` returns `mockManager` instead of real SDK

### Integrated Mode

Production mode where apps run inside the Shell:
- Full iframe isolation with `postMessage` communication
- Real `@gui/vibe-container` SDK integration
- Session-scoped file storage
- Window lifecycle managed by Shell

The mock system transparently handles both modes, allowing apps to be developed and tested standalone before integration into the Shell.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:1-11](), [apps/webuiapps/src/lib/vibeContainerMock.ts:237-331]()

---

## Platform Architecture

The VibeApp Platform implements a micro-frontend architecture where each app runs in a separate `iframe` with complete runtime isolation. The host application (Shell) manages window lifecycle, routing, and message brokering between apps and the AI agent.

### Isolation Model

Each VibeApp has:
- **Independent JavaScript runtime** — No shared global state with the host
- **Separate DOM tree** — Complete CSS isolation
- **Own React instance** — Independent component lifecycle
- **Scoped file storage** — Data isolated by character and mod context

### Communication Model

All cross-boundary communication uses `postMessage` through the `@/lib` abstraction layer. VibeApps communicate with:
- **The AI Agent** — Through action dispatching and agent action listeners
- **The Host Shell** — Through lifecycle reporting and window control
- **File Storage** — Through the repository pattern with session-scoped paths

Direct imports from `@gui/vibe-container` are prohibited. The `@/lib` module provides the only sanctioned API surface.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:1-331]()

---

## Host and App Structure

**VibeApp Platform: Host, Registry, and Communication Flow**

```mermaid
graph TB
    subgraph Shell["Shell (Host Application)"]
        WindowMgr["WindowManager\nopenWindow/closeWindow"]
        Registry["APP_STATIC_REGISTRY\nappRegistry.ts"]
        Router["Route Table\nrouters/index.tsx"]
        
        WindowMgr --> Registry
        WindowMgr --> Router
    end
    
    subgraph Agent["AI Agent (ChatPanel)"]
        RunConv["runConversation\nmulti-turn tool loop"]
        ToolExec["Tool Execution\napp_action tool"]
        DispatchAction["dispatchAgentAction\nvibeContainerMock.ts:104-211"]
        
        RunConv --> ToolExec
        ToolExec --> DispatchAction
    end
    
    subgraph IframeA["iframe: VibeApp (e.g., Diary)"]
        IndexA["index.tsx\nreportLifecycle"]
        ComponentsA["React Components\nUI + State"]
        RepositoriesA["repositories/\nCRUD wrappers"]
        ActionsA["actions/\nconstants.ts + handlers"]
        LibA["@/lib\nvibeContainerMock wrapper"]
        
        IndexA --> LibA
        ComponentsA --> LibA
        RepositoriesA --> LibA
        ActionsA --> LibA
    end
    
    subgraph FileSystem["Session Storage"]
        DiskStorage["diskStorage (IndexedDB)\ngetFile/putTextFilesByJSON"]
        SessionPath["~/.openroom/sessions/\n{charId}/{modId}/apps/{AppName}/"]
    end
    
    WindowMgr -->|"iframe src route"| IndexA
    DispatchAction -->|"postMessage\n{action_type, params}"| LibA
    LibA -->|"sendAgentMessage\n{action_result}"| DispatchAction
    
    RepositoriesA -->|"createAppFileApi"| DiskStorage
    DiskStorage -->|"scoped to session"| SessionPath
    
    IndexA -->|"AppLifecycle enum\nLOADING→DOM_READY→LOADED"| WindowMgr
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:15-22](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211](), [apps/webuiapps/src/lib/vibeContainerMock.ts:70-73]()

---

## Core Contracts

Every VibeApp must satisfy three platform-level contracts.

### 1. Lifecycle Reporting

The app's `index.tsx` must report lifecycle states using the `AppLifecycle` enum through `reportLifecycle` from `@/lib`. The state machine follows this sequence:

```
LOADING (1) → DOM_READY (2) → LOADED (3)    [success path]
LOADING (1) → DOM_READY (2) → ERROR (4)      [error path]
```

Additional states exist for cleanup: `UNLOADING (5)` and `DESTROYED (6)`.

Only `index.tsx` may call `reportLifecycle`. No other component should access this API.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:15-22]()

### 2. Action System

Each app defines a unique `APP_ID` in `actions/constants.ts`. This identifier scopes all bidirectional communication:

| Direction | API | Purpose |
|---|---|---|
| App → Agent | `reportAction(APP_ID, actionType, params?)` | Notify Agent of user interactions |
| Agent → App | `useAgentActionListener(APP_ID, handler)` | Receive and handle Agent commands |

The action flow uses an event bus pattern:

**Agent → App Flow**
1. Agent calls `app_action` tool with `{app_id, action_type, params}`
2. `dispatchAgentAction` translates parameters and routes to app
3. `onAgentMessage` callbacks in the app's iframe receive the action
4. App handler processes the action and returns a result
5. `sendAgentMessage` sends `{action_result}` back to Agent

**App → Agent Flow**
1. User interacts with app UI
2. App calls `reportAction` to notify Agent
3. `sendAgentMessage` emits the user action
4. `userActionCallbacks` in the host forward to ChatPanel
5. Agent receives the action in the next conversation turn

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:49-68](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211](), [apps/webuiapps/src/lib/vibeContainerMock.ts:216-219]()

### 3. File Storage via Repository Pattern

Apps store data as JSON files at session-scoped paths: `~/.openroom/sessions/{charId}/{modId}/apps/{AppName}/data/`. 

All file access must use `createAppFileApi(appName)` from `@/lib`, which handles path prefixing automatically. The file API supports four operations:

| Operation | Tool Name | Implementation |
|---|---|---|
| Read file | `file_read` | `getFile(file_path)` |
| Write file | `file_write` | `putTextFilesByJSON({files})` |
| List directory | `file_list` | `listFiles(path)` |
| Delete file | `file_delete` | `deleteFilesByPaths({file_paths})` |

Each app's `repositories/` directory wraps these primitives into typed CRUD interfaces. Components never call `@/lib` file APIs directly.

Sources: [apps/webuiapps/src/lib/fileTools.ts:89-179](), [apps/webuiapps/src/lib/vibeContainerMock.ts:244-281]()

---

## Key Boundaries

## Communication Boundaries

**Permitted and Prohibited Communication Patterns**

```mermaid
graph TB
    subgraph Prohibited["❌ Prohibited"]
        DirectVibe["Direct @gui/vibe-container imports"]
        RawPostMsg["Raw window.postMessage calls"]
        PathConcat["Manual path construction\n/nas/{AppName}/..."]
    end
    
    subgraph Allowed["✓ Required (@/lib APIs)"]
        ReportLC["reportLifecycle\n(AppLifecycle enum)"]
        ReportAct["reportAction\n(APP_ID, type, params)"]
        ListenAct["useAgentActionListener\n(APP_ID, handler)"]
        FileAPI["createAppFileApi\n(appName)"]
        VibeInfo["fetchVibeInfo\n(user/character/settings)"]
    end
    
    subgraph Runtime["Runtime Flow"]
        AgentTool["Agent\napp_action tool"]
        MockMgr["vibeContainerMock\nmockManager"]
        DiskStore["diskStorage\nIndexedDB"]
        
        AgentTool -->|"dispatchAgentAction"| MockMgr
        MockMgr -->|"onAgentMessage callbacks"| ListenAct
        ListenAct --> AppHandler["App Action Handler"]
        
        AppHandler --> ReportAct
        ReportAct -->|"sendAgentMessage"| MockMgr
        MockMgr -->|"userActionCallbacks"| AgentTool
        
        FileAPI -->|"getFile/putTextFilesByJSON"| DiskStore
        ReportLC -->|"lifecycle state"| MockMgr
    end
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:237-331](), [apps/webuiapps/src/lib/fileTools.ts:1-268]()

---

## Standard Directory Structure

Each VibeApp follows a standardized directory layout under `apps/webuiapps/src/pages/{AppName}/`:

| Path | Role | Required |
|---|---|---|
| `index.tsx` | Entry point; calls `reportLifecycle` only | ✓ |
| `components/` | React UI components | ✓ |
| `pages/` | Multi-page routing (optional) | |
| `store/` | State management (Context/Reducer) | ✓ |
| `actions/constants.ts` | `APP_ID` and action type definitions | ✓ |
| `actions/handlers.ts` | Action handler registration | ✓ |
| `repositories/` | Typed file CRUD wrappers | ✓ |
| `styles/` | CSS variables and CSS Modules | ✓ |
| `i18n/en.ts`, `i18n/zh.ts` | Translations (English + Chinese) | ✓ |
| `mock/` | TypeScript mock data for development | |
| `data/` | JSON seed data (deployed to session storage) | |
| `meta/guide.md` | App documentation (bilingual) | ✓ |
| `meta/meta.yaml` | App metadata (name, description, prompts) | ✓ |
| `types.ts` | Shared TypeScript type definitions | |

### Critical Files

**`actions/constants.ts`**
```typescript
export const APP_ID = 5; // Unique identifier
export const APP_NAME = 'Diary';

export const ACTION_TYPES = {
  CREATE_ENTRY: 'CREATE_ENTRY',
  UPDATE_ENTRY: 'UPDATE_ENTRY',
  // ...
};
```

**`repositories/{Collection}Repository.ts`**
```typescript
import { createAppFileApi } from '@/lib';

const fileAPI = createAppFileApi('Diary');

export async function createEntry(entry: DiaryEntry) {
  await fileAPI.writeFile(`data/entries/${entry.id}.json`, entry);
}
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:244-281]()

---

## App Registration

Every VibeApp must be registered in two places in the host project before it is reachable:

1. **`src/lib/appRegistry.ts`** — An entry in `APP_STATIC_REGISTRY` describing the app's `APP_ID`, display name, description, and other metadata.
2. **`src/routers/index.tsx`** — A route entry that maps a URL path to the app's `index.tsx` component.

Registration is the final step of the [Creation Pipeline](#3.2) (Stage 06-integration) when an app is generated via the AI workflow.

Sources: [.claude/workflow/rules/app-definition.md:56-78]()

---

