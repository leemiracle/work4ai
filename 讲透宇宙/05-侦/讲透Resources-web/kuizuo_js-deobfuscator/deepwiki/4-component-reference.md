<!-- source: DeepWiki mcp.deepwiki.com · repo kuizuo/js-deobfuscator · page 4 Component Reference · fetched 2026-11-16 -->

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/components/AstOutput.vue](website/components/AstOutput.vue)
- [website/components/CodeEditor.vue](website/components/CodeEditor.vue)
- [website/components/DeObfuscatorOutput.vue](website/components/DeObfuscatorOutput.vue)
- [website/components/OutputViewer.vue](website/components/OutputViewer.vue)
- [website/utils/deobfuscate.worker.ts](website/utils/deobfuscate.worker.ts)

</details>



This document provides a technical reference for the major components in the js-deobfuscator web application, focusing on their interfaces, relationships, and integration patterns. The components covered include the Monaco Editor integrations, output display systems, and web worker processing architecture.

For detailed implementation guides on individual component categories, see [Code Editor Components](#4.1), [Output and Processing Components](#4.2), and [State Management](#4.3).

## Component Hierarchy

The web application is built around several key Vue components that work together to provide the code editing, processing, and output visualization experience.

```mermaid
graph TD
    App["app.vue<br/>Main Application"]
    
    subgraph "Input Side"
        CodeEditor["CodeEditor.vue<br/>Monaco Editor Wrapper"]
        SourceInput["Source Input Interface"]
    end
    
    subgraph "Output Side"
        OutputViewer["OutputViewer.vue<br/>Tab Container"]
        DeObfuscatorOutput["DeObfuscatorOutput.vue<br/>Processed Code Display"]
        AstOutput["AstOutput.vue<br/>AST Visualization"]
    end
    
    subgraph "Processing Layer"
        DeobWorker["deobfuscate.worker.ts<br/>Web Worker"]
        DeobCore["Deob Class<br/>Core Engine"]
    end
    
    subgraph "Monaco Integration"
        MonacoEditor["MonacoEditor<br/>Base Editor Component"]
        MonacoInstance["monaco.editor.IStandaloneCodeEditor<br/>Editor Instance"]
    end
    
    App --> CodeEditor
    App --> OutputViewer
    
    CodeEditor --> MonacoEditor
    DeObfuscatorOutput --> MonacoEditor
    AstOutput --> MonacoEditor
    MonacoEditor --> MonacoInstance
    
    OutputViewer --> DeObfuscatorOutput
    OutputViewer --> AstOutput
    
    DeObfuscatorOutput --> DeobWorker
    DeobWorker --> DeobCore
    
    CodeEditor -.->|"cursor position"| AstOutput
    DeObfuscatorOutput -.->|"results"| AstOutput
```

**Sources:** [website/components/CodeEditor.vue:1-47](), [website/components/OutputViewer.vue:1-39](), [website/components/DeObfuscatorOutput.vue:1-95](), [website/components/AstOutput.vue:1-167](), [website/utils/deobfuscate.worker.ts:1-22]()

## Component Interfaces

### CodeEditor Component

The `CodeEditor` component provides a standardized Monaco Editor wrapper with cursor tracking capabilities.

| Property | Type | Description |
|----------|------|-------------|
| `language` | `'javascript' \| 'json'` | Editor language mode |
| `v-model` | `string` | Two-way binding for code content |

Key interface methods:
- Exposes `$editor` reference to underlying `monaco.editor.IStandaloneCodeEditor`
- Updates global `editorCursor.value` on cursor position changes [website/components/CodeEditor.vue:17-19]()

**Sources:** [website/components/CodeEditor.vue:6-8](), [website/components/CodeEditor.vue:10](), [website/components/CodeEditor.vue:17-19]()

### OutputViewer Component

The `OutputViewer` acts as a tab container managing the display of deobfuscation results.

```mermaid
graph LR
    OutputViewer["OutputViewer"]
    
    subgraph "Tab Management"
        DeobTab["'deob' Tab"]
        AstTab["'ast' Tab"]
    end
    
    subgraph "Components"
        DeObfuscatorOutput["DeObfuscatorOutput"]
        AstOutput["AstOutput"]
    end
    
    OutputViewer --> DeobTab
    OutputViewer --> AstTab
    DeobTab --> DeObfuscatorOutput
    AstTab --> AstOutput
    
    OutputViewer -.->|"keep-alive"| DeObfuscatorOutput
    OutputViewer -.->|"keep-alive"| AstOutput
```

The tab configuration is defined as:
- `tabs` object maps tab keys to component references [website/components/OutputViewer.vue:7-10]()
- Uses `keep-alive` wrapper for component instance preservation [website/components/OutputViewer.vue:28-30]()

**Sources:** [website/components/OutputViewer.vue:7-10](), [website/components/OutputViewer.vue:28-30]()

### DeObfuscatorOutput Component

The primary output component handles deobfuscation processing and result display.

**Processing Interface:**
- Creates `DeobfuscatorWorker` instance [website/components/DeObfuscatorOutput.vue:9]()
- Sends `{ code, options }` via `worker.postMessage()` [website/components/DeObfuscatorOutput.vue:36]()
- Receives `{ code, parseTime }` response [website/components/DeObfuscatorOutput.vue:15-20]()

**User Actions:**
- `run()` - Triggers deobfuscation process [website/components/DeObfuscatorOutput.vue:28-37]()
- `copy()` - Copies output to clipboard using `useClipboard` composable [website/components/DeObfuscatorOutput.vue:13]()
- `download()` - Downloads output as JavaScript file [website/components/DeObfuscatorOutput.vue:42-48]()

**Sources:** [website/components/DeObfuscatorOutput.vue:9](), [website/components/DeObfuscatorOutput.vue:28-37](), [website/components/DeObfuscatorOutput.vue:13](), [website/components/DeObfuscatorOutput.vue:42-48]()

### AstOutput Component

The `AstOutput` component provides AST visualization with advanced highlighting and filtering capabilities.

**Serialization Pipeline:**
```mermaid
graph TD
    AstValue["ast.value<br/>Raw AST Object"]
    Serializer["JSON.stringify<br/>with Custom Replacer"]
    FilterLogic["Key Filtering Logic"]
    CircularHandler["Circular Reference Handler"]
    JsonOutput["serialized.value<br/>JSON String"]
    
    AstValue --> Serializer
    Serializer --> FilterLogic
    FilterLogic --> CircularHandler
    CircularHandler --> JsonOutput
    
    subgraph "Filter Options"
        HideEmpty["hideEmptyKeys"]
        HideLocation["hideLocationData"]
        CustomHide["hideKeys array"]
    end
    
    FilterLogic --> HideEmpty
    FilterLogic --> HideLocation
    FilterLogic --> CustomHide
```

**Highlighting System:**
- Builds `positionMap` from serialized AST to map JSON positions to source code ranges [website/components/AstOutput.vue:69-74]()
- Calculates `highlightRange` based on `editorCursor.value` [website/components/AstOutput.vue:76-83]()
- Creates Monaco decorations for visual highlighting [website/components/AstOutput.vue:105-112]()

**Sources:** [website/components/AstOutput.vue:11-55](), [website/components/AstOutput.vue:69-74](), [website/components/AstOutput.vue:76-83](), [website/components/AstOutput.vue:105-112]()

## Web Worker Integration

The deobfuscation processing is handled in a separate Web Worker to maintain UI responsiveness.

```mermaid
sequenceDiagram
    participant UI as "DeObfuscatorOutput"
    participant Worker as "deobfuscate.worker.ts"
    participant Deob as "Deob Class"
    
    UI->>Worker: "postMessage({ code, options })"
    Worker->>Worker: "performance.now() start"
    Worker->>Deob: "new Deob(code, options)"
    Worker->>Deob: "deob.run()"
    Deob-->>Worker: "{ code: output }"
    Worker->>Worker: "performance.now() end"
    Worker->>UI: "postMessage({ code, parseTime })"
    
    Note over UI,Worker: Error handling via worker.onerror
```

**Worker Message Protocol:**
- Input: `{ code: string, options: Options }` [website/utils/deobfuscate.worker.ts:5]()
- Output: `{ code: string, parseTime: string }` [website/utils/deobfuscate.worker.ts:18]()
- Performance timing is measured using `performance.now()` [website/utils/deobfuscate.worker.ts:11](), [website/utils/deobfuscate.worker.ts:17]()

**Sources:** [website/utils/deobfuscate.worker.ts:1-22](), [website/components/DeObfuscatorOutput.vue:15-26]()

## Monaco Editor Configuration

All components using Monaco Editor share consistent configuration patterns:

| Option | Value | Purpose |
|--------|-------|---------|
| `automaticLayout` | `true` | Auto-resize with container |
| `theme` | `isDark ? 'vs-dark' : 'vs'` | Theme switching |
| `fontSize` | `12` | Consistent text size |
| `tabSize` | `2` | Standard indentation |
| `minimap.enabled` | `false` | Disabled for space efficiency |

**Read-only vs Editable:**
- `CodeEditor`: Editable input [website/components/CodeEditor.vue:29-40]()
- `DeObfuscatorOutput`: Read-only output [website/components/DeObfuscatorOutput.vue:84]()
- `AstOutput`: Read-only JSON display [website/components/AstOutput.vue:156]()

**Sources:** [website/components/CodeEditor.vue:29-40](), [website/components/DeObfuscatorOutput.vue:81-90](), [website/components/AstOutput.vue:153-162]()

## State Management Integration

Components interact with global reactive state through composables and refs:

- `editorCursor.value` - Shared cursor position tracking
- `loading.value` - Processing state indicator  
- `error.value` - Error state management
- `ast.value` - Parsed AST data
- `options.value` - Deobfuscation configuration

For detailed state management architecture, see [State Management](#4.3).

**Sources:** [website/components/CodeEditor.vue:18](), [website/components/DeObfuscatorOutput.vue:3](), [website/components/AstOutput.vue:4]()

---

