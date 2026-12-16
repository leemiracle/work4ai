<!-- source: DeepWiki mcp.deepwiki.com · repo willnode/deobfuscator · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [package.json](package.json)
- [src/index.js](src/index.js)

</details>



This document provides a comprehensive overview of the JavaScript Deobfuscator tool, a browser-based application designed for interactive JavaScript code deobfuscation. The system provides manual tools and an integrated development environment for transforming obfuscated JavaScript code into readable format through iterative refinement processes.

For detailed usage instructions, see [User Guide](#3). For technical implementation details, see [Architecture](#4). For development and contribution information, see [Development](#5).

## System Purpose

The JavaScript Deobfuscator is a web-based tool that assists developers in manually deobfuscating JavaScript code, particularly code obfuscated by automatic tools like obfuscator.io. Unlike automated deobfuscation solutions, this system provides interactive tools that require human judgment and JavaScript knowledge to progressively transform obfuscated code into readable format.

**Core System Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        HTML["index.html"]
        Navbar["#navbar toolbars"]
        Container["#container editor mount"]
    end
    
    subgraph "Editor Integration"
        Monaco["monaco.editor"]
        Actions["Custom Actions (F8-F10)"]
        Utils["utils object"]
        SessionStorage["sessionStorage persistence"]
    end
    
    subgraph "Tool Functions"
        Formatting["Formatting Tools"]
        Evaluation["Evaluation Tools"]
        Hidden["Hidden Tools"]
    end
    
    subgraph "Build System"
        Vite["vite build system"]
        Dependencies["monaco-editor + js-beautify"]
    end
    
    HTML --> Monaco
    Navbar --> Formatting
    Navbar --> Evaluation
    Monaco --> Actions
    Actions --> Utils
    Monaco --> SessionStorage
    Formatting --> Utils
    Evaluation --> Utils
    Vite --> HTML
    Dependencies --> Monaco
    
    style Monaco fill:#f9f9f9
    style Utils fill:#f9f9f9
    style Vite fill:#f9f9f9
```

Sources: [src/index.js:1-172](), [index.html:1-70](), [package.json:1-17]()

## Core Components

The system consists of four primary architectural layers that work together to provide the deobfuscation functionality:

### Editor Foundation

The application is built around the Monaco Editor, the same code editor that powers Visual Studio Code. The editor is initialized in [src/index.js:14-21]() with JavaScript language support, word wrapping, and automatic layout adjustment.

```mermaid
graph LR
    subgraph "Monaco Editor Integration"
        Create["monaco.editor.create()"]
        Model["editor.getModel()"]
        Actions["editor.addAction()"]
        Selections["editor.getSelections()"]
    end
    
    subgraph "Custom Utilities"
        Utils["utils object"]
        TransformSelection["transformSelection()"]
        SelectedText["selectedText getter/setter"]
        TextProperty["text getter/setter"]
    end
    
    subgraph "Persistence"
        SessionGet["sessionStorage get"]
        SessionSet["sessionStorage set"]
        AutoSave["onDidChangeContent()"]
    end
    
    Create --> Model
    Actions --> Utils
    Model --> Selections
    Utils --> TransformSelection
    Utils --> SelectedText
    Utils --> TextProperty
    Model --> AutoSave
    AutoSave --> SessionSet
    Create --> SessionGet
```

Sources: [src/index.js:8-27](), [src/index.js:82-171]()

### Tool Categories

The deobfuscation functionality is organized into two main categories accessible through the toolbar interface:

| Tool Category | Functions | Purpose |
|---------------|-----------|---------|
| Formatting Tools | `beautify()`, `simplifyString()`, `simplifyNumber()`, `simplifyAccess()`, `simplifyHex()` | Code structure and syntax improvements |
| Evaluation Tools | `evalPush()`, `evalPop()`, `evalStr()`, `evalAuto()`, `syncVar()` | Dynamic code evaluation and variable resolution |

**Tool Function Mapping**

```mermaid
graph TB
    subgraph "UI Buttons"
        FormatBtn["Format Document button"]
        StringBtn["String button"]
        NumberBtn["Number button"]
        AccessBtn["Object Access button"]
        HexBtn["Hex Name button"]
        PushBtn["Push button"]
        PopBtn["Pop button"]
        EvalBtn["Eval Selected button"]
        AutoBtn["Auto Eval button"]
        SyncBtn["Sync Vars button"]
    end
    
    subgraph "Function Calls"
        Beautify["beautify()"]
        SimplifyString["simplifyString()"]
        SimplifyNumber["simplifyNumber()"]
        SimplifyAccess["simplifyAccess()"]
        SimplifyHex["simplifyHex()"]
        EvalPush["evalPush()"]
        EvalPop["evalPop()"]
        EvalStr["evalStr()"]
        EvalAuto["evalAuto()"]
        SyncVar["syncVar()"]
    end
    
    subgraph "Keyboard Shortcuts"
        F8["F8 -> evalPop()"]
        F9["F9 -> evalPush()"]
        F10["F10 -> evalStr()"]
        CtrlF8["Ctrl+F8 -> splitVar()"]
        CtrlF9["Ctrl+F9 -> simplifyAccess()"]
        CtrlF10["Ctrl+F10 -> evalAuto()"]
    end
    
    FormatBtn --> Beautify
    StringBtn --> SimplifyString
    NumberBtn --> SimplifyNumber
    AccessBtn --> SimplifyAccess
    HexBtn --> SimplifyHex
    PushBtn --> EvalPush
    PopBtn --> EvalPop
    EvalBtn --> EvalStr
    AutoBtn --> EvalAuto
    SyncBtn --> SyncVar
    
    F8 --> EvalPop
    F9 --> EvalPush
    F10 --> EvalStr
    CtrlF8 --> SimplifyAccess
    CtrlF9 --> EvalAuto
```

Sources: [index.html:44-62](), [src/index.js:29-80]()

### Evaluation System

The evaluation tools implement a stack-based execution context system that allows incremental building of JavaScript execution environments for code evaluation:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "monaco.editor"
    participant Stack as "Evaluation Stack"  
    participant Eval as "JavaScript eval()"
    participant Utils as "utils object"
    
    User->>Editor: "Select variable declaration"
    User->>Stack: "evalPush() - F9"
    Stack->>Stack: "Push selected code to stack"
    
    User->>Editor: "Select expression to evaluate"
    User->>Eval: "evalStr() - F10"
    Eval->>Stack: "Get current stack context"
    Eval->>Eval: "Execute: stack + selected code"
    Eval->>Utils: "Replace selection with result"
    Utils->>Editor: "Update editor content"
    
    User->>Stack: "evalPop() - F8"
    Stack->>Stack: "Remove last pushed code"
```

Sources: [src/index.js:64-80](), [README.md:49-79]()

## Technology Stack

The application is built with modern web technologies optimized for client-side operation:

**Dependencies and Build Configuration**

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        Monaco["monaco-editor ^0.39.0"]
        JSBeautify["js-beautify ^1.14.8"]
        TSWorker["TypeScript Worker"]
    end
    
    subgraph "Development Dependencies" 
        Vite["vite ^4.3.9"]
        Types["@types/js-beautify ^1.13.3"]
    end
    
    subgraph "Build Outputs"
        DevServer["vite serve"]
        ProdBuild["vite build --base=./"]
        Preview["vite preview"]
    end
    
    subgraph "Deployment"
        GitHubPages["GitHub Pages"]
        GitHubActions["GitHub Actions CI"]
    end
    
    Monaco --> TSWorker
    JSBeautify --> Monaco
    Vite --> DevServer
    Vite --> ProdBuild
    Vite --> Preview
    ProdBuild --> GitHubPages
    GitHubActions --> ProdBuild
    
    style Monaco fill:#f9f9f9
    style Vite fill:#f9f9f9
    style GitHubPages fill:#f9f9f9
```

Sources: [package.json:8-16](), [src/index.js:1-4](), [src/index.js:8-12]()

## Key Architectural Characteristics

The system exhibits several important architectural properties that define its operational behavior:

### Client-Side Architecture
The application runs entirely in the browser with no server dependencies. All processing occurs client-side using JavaScript evaluation and text manipulation through the Monaco Editor API.

### Session Persistence
User work is automatically preserved using `sessionStorage["decoder-text"]` as implemented in [src/index.js:16-17]() and [src/index.js:25-27](). This ensures code is retained across browser refreshes but cleared when the session ends.

### Professional Editor Integration
The Monaco Editor provides enterprise-grade editing capabilities including syntax highlighting, error detection, find/replace functionality, and keyboard shortcuts that match Visual Studio Code conventions.

### Iterative Workflow Design
Rather than providing one-click automated deobfuscation, the system is designed for manual, iterative refinement where users progressively transform obfuscated code using specialized tools while maintaining full control over the process.

### Extensible Tool Architecture
The separation between UI controls in [index.html:44-62](), editor actions in [src/index.js:29-80](), and utility functions in [src/index.js:82-171]() creates a modular architecture that can be extended with additional deobfuscation tools.

Sources: [src/index.js:1-172](), [index.html:1-70](), [package.json:1-17](), [README.md:1-103]()

---

