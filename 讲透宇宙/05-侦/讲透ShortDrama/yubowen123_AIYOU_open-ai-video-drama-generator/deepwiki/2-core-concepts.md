<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 2 Core Concepts · fetched 2026-11-12 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- types.ts

</details>



This page introduces the fundamental concepts and architectural patterns that underpin the AIYOU platform. Understanding these core abstractions is essential for working with any part of the system, as they form the foundation for the node-based workflow engine, state management, and AI service integration.

For detailed information about specific subsystems, see:
- Node system architecture and execution: [Node System](#2.1)
- State management with Zustand stores: [State Management](#2.2)  
- Complete type definitions: [Type System](#2.3)

---

## The Node-Based Paradigm

AIYOU is built around a **node-based workflow system** where content generation pipelines are constructed by connecting specialized nodes in a directed acyclic graph (DAG). Each node represents a discrete operation—from prompt input to video generation—and nodes communicate by passing data through typed connections.

**Core Node Structure:**

```typescript
interface AppNode {
  id: string;
  type: NodeType;           // One of 18+ predefined types
  x: number; y: number;     // Canvas position
  width?: number; height?: number;
  title: string;
  status: NodeStatus;       // IDLE | WORKING | SUCCESS | ERROR
  data: { /* node-specific data */ };
  inputs: string[];         // IDs of connected upstream nodes
}
```

This architecture enables:
- **Composability**: Complex workflows built from simple, reusable nodes
- **Visual Programming**: Users construct pipelines on a canvas without writing code
- **Dependency Tracking**: Automatic resolution of node execution order
- **Incremental Execution**: Only re-execute nodes affected by changes

Sources: [types.ts:198-392]()

---

## Node Type Hierarchy

The platform provides 18+ specialized node types organized into five functional categories:

| Category | Node Types | Purpose |
|----------|-----------|---------|
| **Input/Analysis** | `PROMPT_INPUT`, `VIDEO_ANALYZER`, `IMAGE_EDITOR`, `DRAMA_ANALYZER` | Bring content into workflows and analyze existing media |
| **Script Generation** | `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, `DRAMA_REFINED` | Create narrative structure and episode breakdowns |
| **Character Design** | `CHARACTER_NODE`, `STYLE_PRESET` | Generate character profiles, expression sheets, 3-view references |
| **Storyboard** | `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, `STORYBOARD_SPLITTER` | Plan shots, generate storyboard grids, extract individual panels |
| **Video Generation** | `SORA_VIDEO_GENERATOR`, `STORYBOARD_VIDEO_GENERATOR`, `VIDEO_EDITOR`, child nodes | Produce final video content using AI services |

### Node Type Enumeration

```typescript
enum NodeType {
  // Input & Analysis
  PROMPT_INPUT = 'PROMPT_INPUT',
  VIDEO_ANALYZER = 'VIDEO_ANALYZER',
  IMAGE_EDITOR = 'IMAGE_EDITOR',
  DRAMA_ANALYZER = 'DRAMA_ANALYZER',
  
  // Script
  SCRIPT_PLANNER = 'SCRIPT_PLANNER',
  SCRIPT_EPISODE = 'SCRIPT_EPISODE',
  DRAMA_REFINED = 'DRAMA_REFINED',
  
  // Character
  CHARACTER_NODE = 'CHARACTER_NODE',
  STYLE_PRESET = 'STYLE_PRESET',
  
  // Storyboard
  STORYBOARD_GENERATOR = 'STORYBOARD_GENERATOR',
  STORYBOARD_IMAGE = 'STORYBOARD_IMAGE',
  STORYBOARD_SPLITTER = 'STORYBOARD_SPLITTER',
  
  // Video
  SORA_VIDEO_GENERATOR = 'SORA_VIDEO_GENERATOR',
  SORA_VIDEO_CHILD = 'SORA_VIDEO_CHILD',
  STORYBOARD_VIDEO_GENERATOR = 'STORYBOARD_VIDEO_GENERATOR',
  STORYBOARD_VIDEO_CHILD = 'STORYBOARD_VIDEO_CHILD',
  VIDEO_EDITOR = 'VIDEO_EDITOR',
}
```

Sources: [types.ts:32-53]()

---

## Connections and Data Flow

### Connection Structure

Nodes are linked through a simple connection model:

```typescript
interface Connection {
  id?: string;
  from: string;  // Source node ID
  to: string;    // Target node ID
}
```

Each `AppNode` maintains an `inputs` array containing IDs of nodes it connects from. This redundant storage pattern enables O(1) lookups for upstream dependencies without traversing the connection graph.

**Data Flow Direction:**

```mermaid
graph LR
    ScriptPlanner["SCRIPT_PLANNER<br/>(upstream source)"]
    ScriptEpisode["SCRIPT_EPISODE<br/>(downstream target)"]
    
    ScriptPlanner -->|"connection: {from: script-1, to: episode-1}"| ScriptEpisode
    
    note1["ScriptEpisode.inputs = ['script-1']"]
    ScriptEpisode -.->|"stores reference"| note1
```

### Input Order and Multi-Input Nodes

Some nodes accept multiple inputs with specific ordering requirements. The `inputs` array preserves connection order, and nodes like `STORYBOARD_VIDEO_GENERATOR` use `data.sortedInputIds` for explicit reordering:

```typescript
// Character references must be ordered consistently
node.data.sortedInputIds = ['char-1', 'char-2', 'storyboard-1']
```

Sources: [types.ts:403-407](), [App.tsx:1255-1260]()

---

## Validation and Dependency Rules

### Node Dependency Graph

The system enforces strict connection rules through `NODE_DEPENDENCY_RULES` to prevent invalid workflows:

**Validation Rules:**

```mermaid
graph TB
    subgraph "Valid Connections"
        SP[SCRIPT_PLANNER] --> SE[SCRIPT_EPISODE]
        SE --> SBG[STORYBOARD_GENERATOR]
        SBG --> SBI[STORYBOARD_IMAGE]
        SBI --> SBS[STORYBOARD_SPLITTER]
        SBS --> SVG[STORYBOARD_VIDEO_GENERATOR]
        
        CN[CHARACTER_NODE] --> SVG
        STY[STYLE_PRESET] -.-> SBI
        STY -.-> CN
    end
    
    subgraph "Validation Checks"
        V1["validateConnection(from, to, connections)"]
        V2["Check: Type compatibility"]
        V3["Check: Circular dependencies"]
        V4["Check: Duplicate connections"]
    end
```

### Validation Function

```typescript
function validateConnection(
  fromNode: AppNode,
  toNode: AppNode,
  connections: Connection[]
): { valid: boolean; error?: string }
```

The validation system checks:
1. **Type Compatibility**: Only allowed node type pairs can connect
2. **Circular Dependencies**: Prevents cycles in the DAG
3. **Duplicate Connections**: No redundant connections between same nodes
4. **Input Constraints**: Some nodes only accept specific input types

Sources: [App.tsx:24](), [App.tsx:1176-1207]()

---

## Node Lifecycle and Status Management

### Status State Machine

Every node progresses through a well-defined lifecycle represented by `NodeStatus`:

```typescript
enum NodeStatus {
  IDLE = 'IDLE',         // Initial state, ready to execute
  WORKING = 'WORKING',   // Currently executing/generating
  SUCCESS = 'SUCCESS',   // Execution completed successfully
  ERROR = 'ERROR'        // Execution failed
}
```

**Status Transition Diagram:**

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> WORKING: handleNodeAction(GENERATE)
    WORKING --> SUCCESS: Generation complete
    WORKING --> ERROR: Generation failed
    SUCCESS --> WORKING: handleNodeAction(RETRY)
    ERROR --> WORKING: handleNodeAction(RETRY)
    SUCCESS --> [*]: Node deleted
    ERROR --> [*]: Node deleted
```

### Status Updates in Code

Status transitions occur in the main action handler:

```typescript
// Start execution
setNodes(prev => prev.map(n => 
  n.id === nodeId ? { ...n, status: NodeStatus.WORKING } : n
));

// Complete successfully
setNodes(prev => prev.map(n =>
  n.id === nodeId ? { ...n, status: NodeStatus.SUCCESS, data: { ...result } } : n
));

// Handle error
setNodes(prev => prev.map(n =>
  n.id === nodeId ? { ...n, status: NodeStatus.ERROR, data: { error: message } } : n
));
```

Sources: [types.ts:55-60](), [App.tsx:560-575]()

---

## Execution Model

### Execution Pipeline

Node execution follows a strict pipeline: **Validation → Queue → Execute → Complete**

**Execution Flow:**

```mermaid
graph TB
    User["User Action<br/>(click Generate)"]
    Validate["ValidationPipeline<br/>canExecuteNode()"]
    Queue["ExecutionQueue<br/>handleNodeAction()"]
    Execute["AI Service Call<br/>(geminiService, soraService, etc)"]
    Progress["ProgressTracking<br/>(update node.status, node.data.progress)"]
    Error["ErrorHandling<br/>(retry logic, fallback models)"]
    Complete["Update Store<br/>(setNodes with result)"]
    
    User --> Validate
    Validate -->|"valid"| Queue
    Validate -->|"invalid"| Error
    Queue --> Execute
    Execute --> Progress
    Progress -->|"success"| Complete
    Progress -->|"failure"| Error
    Error -->|"retry"| Queue
    Complete --> User
```

### Validation Before Execution

```typescript
function canExecuteNode(node: AppNode, nodes: AppNode[]): boolean {
  // All upstream nodes must be in SUCCESS status
  const upstreamNodes = nodes.filter(n => node.inputs.includes(n.id));
  return upstreamNodes.every(n => n.status === NodeStatus.SUCCESS);
}
```

### Execution Handler Structure

The main action handler coordinates all node operations:

```typescript
const handleNodeAction = async (
  nodeId: string,
  action: 'GENERATE' | 'RETRY' | 'DELETE' | 'SAVE'
) => {
  const node = nodesRef.current.find(n => n.id === nodeId);
  
  // Validation
  if (!canExecuteNode(node, nodesRef.current)) {
    return; // Cannot execute yet
  }
  
  // Update status
  setNodes(prev => prev.map(n =>
    n.id === nodeId ? { ...n, status: NodeStatus.WORKING } : n
  ));
  
  // Execute based on node type
  switch (node.type) {
    case NodeType.SCRIPT_PLANNER:
      await executeScriptPlanner(node);
      break;
    case NodeType.CHARACTER_NODE:
      await executeCharacterGeneration(node);
      break;
    // ... other cases
  }
};
```

Sources: [App.tsx:1383-1392](), [App.tsx:24]()

---

## State Architecture Overview

The platform uses a **multi-tiered state management architecture** with clear separation of concerns:

**State Tiers:**

```mermaid
graph TB
    subgraph "In-Memory State (Zustand)"
        EditorStore["EditorStore<br/>nodes, connections, groups"]
        UIStore["UIStore<br/>modal visibility, panels"]
        NotificationStore["NotificationStore<br/>toasts, alerts"]
    end
    
    subgraph "Persistent State (LocalStorage)"
        LLMConfig["LLM Configuration<br/>GEMINI_API_KEY, provider"]
        SoraConfig["Sora Configuration<br/>API keys, models"]
        UserDefaults["User Defaults<br/>grid configs, platforms"]
    end
    
    subgraph "Cloud State (Backend/COS)"
        ProjectDB["SQLite/PostgreSQL<br/>workflows, user data"]
        TencentCOS["Tencent COS<br/>media assets"]
    end
    
    Components["React Components"] --> EditorStore
    Components --> UIStore
    Components --> NotificationStore
    
    EditorStore -.sync.-> ProjectDB
    EditorStore -.serialize.-> UserDefaults
    UIStore -.persist.-> UserDefaults
    
    MediaAssets["Media Upload"] --> TencentCOS
```

### Store Responsibilities

| Store | Purpose | Persistence |
|-------|---------|-------------|
| `EditorStore` | Canonical node graph state (nodes, connections, groups, workflows) | Synced to backend via `syncMiddleware` |
| `UIStore` | Ephemeral UI state (modals, panels, context menus) | LocalStorage for user preferences |
| `NotificationStore` | User feedback (toasts, model fallback alerts) | None (transient) |

For complete details, see [State Management](#2.2).

Sources: [App.tsx:106-147]()

---

## Type System Overview

AIYOU uses TypeScript extensively to enforce correctness at compile time. The type system defines:

### Core Type Hierarchy

```mermaid
graph TB
    AppNode["AppNode<br/>id, type, status, data, inputs"]
    NodeType["NodeType enum<br/>18+ node types"]
    NodeStatus["NodeStatus enum<br/>IDLE/WORKING/SUCCESS/ERROR"]
    
    Data["data: object"]
    ScriptData["Script-specific:<br/>scriptTheme, scriptOutline"]
    CharacterData["Character-specific:<br/>generatedCharacters[]"]
    StoryboardData["Storyboard-specific:<br/>storyboardShots[]"]
    VideoData["Video-specific:<br/>videoUri, taskGroups[]"]
    
    Connection["Connection<br/>from, to"]
    Workflow["Workflow<br/>nodes[], connections[], groups[]"]
    
    AppNode --> NodeType
    AppNode --> NodeStatus
    AppNode --> Data
    
    Data --> ScriptData
    Data --> CharacterData
    Data --> StoryboardData
    Data --> VideoData
    
    Workflow --> AppNode
    Workflow --> Connection
```

### Key Type Definitions

**Node Data Variants** (discriminated union based on `NodeType`):

```typescript
// Each node type has specific data fields
data: {
  // Common
  prompt?: string;
  model?: string;
  error?: string;
  progress?: number;
  
  // SCRIPT_PLANNER specific
  scriptTheme?: string;
  scriptGenre?: string;
  scriptOutline?: string;
  
  // CHARACTER_NODE specific
  generatedCharacters?: CharacterProfile[];
  
  // STORYBOARD_IMAGE specific
  storyboardGridImages?: string[];
  storyboardGridType?: '6' | '9' | '16' | '25';
  
  // SORA_VIDEO_GENERATOR specific
  taskGroups?: SoraTaskGroup[];
  
  // ... 50+ fields total
}
```

For the complete type catalog, see [Type System](#2.3).

Sources: [types.ts:198-392]()

---

## Workflows and Persistence

### Workflow Structure

A `Workflow` is a serializable snapshot of the entire canvas state:

```typescript
interface Workflow {
  id: string;
  title: string;
  thumbnail: string;
  nodes: AppNode[];
  connections: Connection[];
  groups: Group[];
  projectId?: string; // Backend sync ID
}
```

Workflows enable:
- **Save/Load**: Persist entire pipelines to LocalStorage or backend
- **Templates**: Reusable workflow patterns (e.g., "Character Design Pipeline")
- **Versioning**: Track changes via backend project system
- **Export**: Share workflows as JSON files

### Workflow Actions

The system provides workflow management utilities:

```typescript
// Save current canvas as workflow
saveCurrentAsWorkflow(title: string): void

// Load workflow (replaces canvas)
loadWorkflow(workflowId: string): void

// Save selected nodes as reusable template
saveGroupAsWorkflow(nodeIds: string[], title: string): void

// Create new empty workflow
createNewWorkflow(): void
```

Sources: [types.ts:416-424](), [App.tsx:1394-1397]()

---

## Error Handling and Resilience

### Error Propagation

Errors are captured at multiple levels:

1. **API Level**: Services return `{ success: boolean, error?: string }`
2. **Node Level**: Errors stored in `node.data.error` with `status: ERROR`
3. **UI Level**: `NotificationStore` displays user-facing messages

**Error Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Node
    participant Service as "AI Service"
    participant Store as "EditorStore"
    participant Notification
    
    User->>Node: Click Generate
    Node->>Service: generateScriptPlanner()
    Service-->>Node: Error: API_KEY_MISSING
    Node->>Store: Update node.status = ERROR
    Node->>Store: Update node.data.error = "API key missing"
    Node->>Notification: Show toast with error
    Notification-->>User: Display error message
```

### Retry Logic

Failed nodes can be retried via the `RETRY` action:

```typescript
handleNodeAction(nodeId, 'RETRY')
// Resets status to WORKING and re-executes the node
```

For video generation, retry includes:
- Clearing previous error state
- Re-validating upstream dependencies
- Using cached intermediate results when available

Sources: [App.tsx:550-575]()

---

## Summary

The AIYOU platform is built on these core concepts:

| Concept | Key Points |
|---------|------------|
| **Nodes** | Discrete operations with type-specific data, managed via `AppNode` interface |
| **Connections** | Directed edges forming a DAG, validated by dependency rules |
| **Status Lifecycle** | Four-state machine (IDLE → WORKING → SUCCESS/ERROR) with retry capability |
| **Execution Model** | Pipeline-based: validate → queue → execute → update |
| **State Management** | Three-tier: Zustand stores (in-memory), LocalStorage (config), Backend (sync) |
| **Type System** | Comprehensive TypeScript types ensuring compile-time correctness |
| **Workflows** | Serializable graph snapshots for save/load/template functionality |
| **Error Handling** | Multi-level capture with user-friendly notifications and retry logic |

These abstractions enable the construction of complex AI-powered content generation pipelines through simple visual programming on a node-based canvas.

Sources: [types.ts:1-637](), [App.tsx:1-3547]()

---

