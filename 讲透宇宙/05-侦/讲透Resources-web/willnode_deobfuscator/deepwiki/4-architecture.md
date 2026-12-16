<!-- source: DeepWiki mcp.deepwiki.com · repo willnode/deobfuscator · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/index.js](src/index.js)
- [src/tools.js](src/tools.js)

</details>



This document provides a comprehensive technical overview of the JavaScript deobfuscator tool's system architecture. It explains how the major components integrate together to provide an interactive code editing and transformation environment.

The architecture covers the core application structure, component interactions, and data flow patterns. For information about specific deobfuscation algorithms and tool implementations, see [Deobfuscation Engine](#4.2). For details about the Monaco Editor integration and user interface mechanics, see [Editor System](#4.1) and [User Interface](#4.3).

## System Overview

The deobfuscator is architected as a single-page web application built around the Monaco Editor. The system consists of three primary layers: the editor integration layer, the core deobfuscation engine, and the user interface layer.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Browser Environment"
        HTML["index.html<br/>Application Shell"]
        SessionStorage["sessionStorage<br/>Content Persistence"]
    end
    
    subgraph "Editor Integration Layer"
        IndexJS["src/index.js<br/>Editor Setup & Actions"]
        MonacoEditor["monaco-editor<br/>Code Editor Instance"]
        Utils["utils Object<br/>Text Manipulation API"]
        TSWorker["TypeScript Worker<br/>Language Services"]
    end
    
    subgraph "Deobfuscation Engine"
        ToolsJS["src/tools.js<br/>Core Deobfuscation Functions"]
        StackEval["window.stackEval<br/>Evaluation Context Stack"]
        FormattingTools["Formatting Functions<br/>(beautify, simplify*)"]
        EvaluationTools["Evaluation Functions<br/>(evalStr, evalPush, evalPop)"]
    end
    
    subgraph "External Dependencies"
        JSBeautify["js-beautify<br/>Code Formatting Library"]
        MonacoLib["monaco-editor Library<br/>Editor Framework"]
    end
    
    HTML --> IndexJS
    IndexJS --> MonacoEditor
    IndexJS --> Utils
    IndexJS --> ToolsJS
    MonacoEditor --> TSWorker
    MonacoEditor --> SessionStorage
    ToolsJS --> StackEval
    ToolsJS --> FormattingTools
    ToolsJS --> EvaluationTools
    ToolsJS --> JSBeautify
    MonacoEditor --> MonacoLib
    Utils --> MonacoEditor
```

Sources: [src/index.js:1-172](), [src/tools.js:1-351](), [package.json:8-11]()

## Core Components

### Editor Integration Layer

The editor integration layer is responsible for initializing the Monaco Editor and binding custom actions to keyboard shortcuts. This layer is implemented primarily in `src/index.js`.

```mermaid
graph LR
    subgraph "Editor Initialization"
        MonacoEnv["MonacoEnvironment<br/>Worker Configuration"]
        EditorCreate["monaco.editor.create()<br/>Editor Instance"]
        WindowEditor["window.editor<br/>Global Reference"]
    end
    
    subgraph "Custom Actions Registration"
        F8Action["F8: evalPop<br/>KeyCode.F8"]
        F9Action["F9: evalPush<br/>KeyCode.F9"]
        F10Action["F10: evalStr<br/>KeyCode.F10"]
        CtrlF8["Ctrl+F8: splitVar<br/>CtrlCmd|F8"]
        CtrlF9["Ctrl+F9: simplifyAccess<br/>CtrlCmd|F9"]
        CtrlF10["Ctrl+F10: evalAuto<br/>CtrlCmd|F10"]
    end
    
    subgraph "Utility Functions"
        TransformSelection["transformSelection()<br/>Batch Text Editing"]
        SelectedText["selectedText getter/setter<br/>Selection Management"]
        RangeUtils["rangeFromOffset()<br/>Position Conversion"]
    end
    
    MonacoEnv --> EditorCreate
    EditorCreate --> WindowEditor
    WindowEditor --> F8Action
    WindowEditor --> F9Action
    WindowEditor --> F10Action
    WindowEditor --> CtrlF8
    WindowEditor --> CtrlF9
    WindowEditor --> CtrlF10
    
    TransformSelection --> SelectedText
    SelectedText --> RangeUtils
```

The `utils` object provides a comprehensive API for text manipulation within the Monaco Editor:

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `transformSelection()` | Apply transformation function to all selected ranges | [src/index.js:83-104]() |
| `selectedText` | Get/set text in current selection | [src/index.js:105-124]() |
| `selectAllIfNone()` | Auto-select all text if nothing is selected | [src/index.js:146-150]() |
| `rangeFromOffset()` | Convert text offsets to Monaco Range objects | [src/index.js:151-161]() |

Sources: [src/index.js:6-81](), [src/index.js:82-172]()

### Deobfuscation Engine Architecture

The deobfuscation engine is organized into two main categories of tools: formatting tools for syntax improvements and evaluation tools for dynamic code execution.

```mermaid
graph TB
    subgraph "Formatting Tools Category"
        beautify["beautify()<br/>Code Formatting"]
        simplifyString["simplifyString()<br/>Escape Sequence Decoding"]
        simplifyNumber["simplifyNumber()<br/>Hex to Decimal Conversion"]
        simplifyAccess["simplifyAccess()<br/>Bracket to Dot Notation"]
        simplifyHex["simplifyHex()<br/>Obfuscated Variable Renaming"]
        splitVar["splitVar()<br/>Variable Declaration Splitting"]
    end
    
    subgraph "Evaluation Tools Category"
        evalStr["evalStr()<br/>Expression Evaluation"]
        evalPush["evalPush()<br/>Context Stack Push"]
        evalPop["evalPop()<br/>Context Stack Pop"]
        evalAuto["evalAuto()<br/>Auto Variable Detection"]
        syncVar["syncVar()<br/>Variable Consolidation"]
    end
    
    subgraph "Variable Management Tools"
        selectAllVarDeclaration["selectAllVarDeclaration()<br/>Variable Selection"]
        subtituteAllVarAssigment["subtituteAllVarAssigment()<br/>Assignment Substitution"]
        syncVarNested["syncVarNested()<br/>Recursive Variable Sync"]
    end
    
    subgraph "Evaluation Context"
        stackEval["window.stackEval[]<br/>Execution Context Stack"]
        stringify["stringify()<br/>Result Serialization"]
    end
    
    evalPush --> stackEval
    evalPop --> stackEval
    evalStr --> stackEval
    evalStr --> stringify
    evalAuto --> stackEval
    syncVar --> syncVarNested
```

Sources: [src/tools.js:4](), [src/tools.js:116-134](), [src/tools.js:156-172](), [src/tools.js:174-206](), [src/tools.js:256-346]()

## Data Flow Architecture

The system follows a clear data flow pattern from user input through the Monaco Editor to the deobfuscation tools and back to the editor display.

```mermaid
sequenceDiagram
    participant User
    participant MonacoEditor
    participant utils
    participant SessionStorage
    participant DeobfuscationTool
    participant stackEval
    
    User->>MonacoEditor: "Input obfuscated code"
    MonacoEditor->>SessionStorage: "Auto-save content"
    Note over SessionStorage: "sessionStorage['decoder-text']"
    
    User->>MonacoEditor: "Press F10 (evalStr)"
    MonacoEditor->>utils: "getSelection()"
    utils->>DeobfuscationTool: "transformSelection(evalStr)"
    
    alt "Context Stack Available"
        DeobfuscationTool->>stackEval: "Get current context"
        stackEval-->>DeobfuscationTool: "Return context string"
        DeobfuscationTool->>DeobfuscationTool: "eval() with context"
    else "No Context"
        DeobfuscationTool->>DeobfuscationTool: "eval() expression directly"
    end
    
    DeobfuscationTool->>utils: "Return transformed text"
    utils->>MonacoEditor: "executeEdits()"
    MonacoEditor->>User: "Display updated code"
```

### Text Manipulation Pipeline

The core text manipulation follows this pipeline for all deobfuscation operations:

```mermaid
flowchart LR
    subgraph "Input Processing"
        UserSelection["User Selection<br/>or Full Text"]
        SelectionCheck["utils.selectAllIfNone()<br/>Auto-select if empty"]
    end
    
    subgraph "Transformation Engine"
        TransformFunc["utils.transformSelection()<br/>Apply transformation"]
        RegexMatch["Pattern Matching<br/>Tool-specific regex"]
        Evaluation["Code Evaluation<br/>with stackEval context"]
        Replacement["Text Replacement<br/>stringify() results"]
    end
    
    subgraph "Output Processing"
        EditorUpdate["editor.executeEdits()<br/>Update Monaco content"]
        SessionSave["Auto-save to<br/>sessionStorage"]
    end
    
    UserSelection --> SelectionCheck
    SelectionCheck --> TransformFunc
    TransformFunc --> RegexMatch
    RegexMatch --> Evaluation
    Evaluation --> Replacement
    Replacement --> EditorUpdate
    EditorUpdate --> SessionSave
```

Sources: [src/index.js:25-27](), [src/index.js:83-104](), [src/tools.js:116-154]()

## Integration Points

### Monaco Editor Integration

The system integrates with Monaco Editor through several key integration points:

| Integration Point | Implementation | Purpose |
|------------------|----------------|---------|
| Worker Configuration | `MonacoEnvironment.getWorker` | TypeScript language services |
| Custom Actions | `editor.addAction()` | Keyboard shortcut bindings |
| Content Persistence | `onDidChangeContent` | Auto-save functionality |
| Selection Management | `utils` object methods | Text range operations |

### External Library Integration

```mermaid
graph LR
    subgraph "Core Application"
        IndexJS["src/index.js"]
        ToolsJS["src/tools.js"]
    end
    
    subgraph "External Libraries"
        MonacoLib["monaco-editor<br/>^0.39.0"]
        JSBeautifyLib["js-beautify<br/>^1.14.8"]
        TypeScript["@types/js-beautify<br/>^1.13.3"]
    end
    
    subgraph "Build System"
        Vite["vite ^4.3.9<br/>Build Tool"]
        Package["package.json<br/>Dependency Management"]
    end
    
    IndexJS --> MonacoLib
    ToolsJS --> JSBeautifyLib
    ToolsJS --> TypeScript
    Package --> Vite
    Vite --> IndexJS
    Vite --> ToolsJS
```

The application imports and utilizes external libraries through ES6 module syntax:
- Monaco Editor provides the core editing interface with `KeyCode` and `KeyMod` enums for shortcuts
- js-beautify handles code formatting operations
- TypeScript definitions ensure type safety for external library usage

Sources: [src/index.js:1-4](), [src/tools.js:1-2](), [package.json:8-15]()

### Global State Management

The application manages global state through several window-attached objects:

```mermaid
graph TB
    subgraph "Global State Objects"
        windowEditor["window.editor<br/>Monaco Editor Instance"]
        windowUtils["window.utils<br/>Text Manipulation API"]
        windowStackEval["window.stackEval<br/>Evaluation Context Stack"]
        windowTools["window.*<br/>Deobfuscation Functions"]
    end
    
    subgraph "State Interactions"
        EditorContent["Editor Content<br/>Live JavaScript Code"]
        EvalContext["Evaluation Context<br/>Variable Definitions"]
        SessionData["Session Storage<br/>Persistent State"]
    end
    
    windowEditor --> EditorContent
    windowStackEval --> EvalContext
    windowUtils --> EditorContent
    windowTools --> EvalContext
    EditorContent --> SessionData
```

All deobfuscation functions are attached to the global `window` object, enabling their use from keyboard shortcuts and potential external integrations. The `stackEval` array maintains execution context across multiple evaluation operations, allowing for complex deobfuscation workflows.

Sources: [src/index.js:23](), [src/index.js:171](), [src/tools.js:4](), [src/tools.js:116-351]()

---

