# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [package.json](package.json)

</details>



This document provides step-by-step instructions for setting up and using the JavaScript deobfuscator tool. It covers installation, basic usage patterns, and fundamental concepts needed to effectively deobfuscate JavaScript code.

For comprehensive details about all available tools and advanced features, see [User Guide](#3). For technical architecture information, see [Architecture](#4). For development and contribution guidelines, see [Development](#5).

## Prerequisites

The deobfuscator is a web-based tool that requires:

- Modern web browser with JavaScript enabled
- Basic understanding of JavaScript syntax and concepts
- For local development: Node.js and npm

**Browser Console Access**: Many features provide helpful information through the browser's developer console. Access it via `Ctrl+Shift+I` (Windows/Linux) or `Cmd+Option+I` (Mac), then select the Console tab.

Sources: [README.md:47-47]()

## Installation Options

### Option 1: Use Hosted Version (Recommended)

The tool is available online at the GitHub Pages deployment. Simply navigate to the hosted URL in your web browser - no installation required.

### Option 2: Local Development Setup

For local development or customization:

#### Local Setup Flow

```mermaid
flowchart TD
    Clone["git clone repository"]
    Install["npm install"]
    Start["npm start"]
    Browser["Open http://localhost:5173"]
    
    Clone --> Install
    Install --> Start
    Start --> Browser
    
    subgraph "Dependencies"
        Monaco["monaco-editor ^0.39.0"]
        JSBeautify["js-beautify ^1.14.8"]
        Vite["vite ^4.3.9"]
    end
    
    Install --> Monaco
    Install --> JSBeautify  
    Install --> Vite
```

**Installation Commands:**
```bash
git clone <repository-url>
cd deobfuscator
npm install
npm start
```

The development server will start on `http://localhost:5173`.

Sources: [package.json:3-6](), [package.json:8-14]()

## Basic Usage Workflow

### Initial Setup and First Use

#### Basic Deobfuscation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Monaco Editor"
    participant Storage as "SessionStorage"
    participant Tools as "Deobfuscation Tools"
    
    User->>Editor: "Paste obfuscated JavaScript code"
    Editor->>Storage: "Auto-save content"
    User->>Tools: "Click 'Format Document'"
    Tools->>Editor: "Apply js-beautify formatting"
    User->>Tools: "Apply formatting tools (simplifyString, etc.)"
    Tools->>Editor: "Transform selected code"
    User->>Tools: "Use evaluation tools (evalPush, evalStr)"
    Tools->>Editor: "Replace with evaluated results"
    Editor->>Storage: "Continuously save progress"
```

### Step-by-Step First Use

1. **Load the Application**: Open the tool in your web browser
2. **Paste Your Code**: Copy obfuscated JavaScript into the Monaco editor
3. **Format First**: Click "Format Document" to beautify the code structure
4. **Apply Formatting Tools**: Use tools like "Simplify String" and "Simplify Number"
5. **Use Evaluation Tools**: Build context with "Push" and evaluate with "Eval Selected"

**Automatic Saving**: Your work is automatically saved to `SessionStorage`, so page refreshes won't lose progress.

Sources: [README.md:7-7](), [index.html:43-63]()

## Tool Categories Overview

The deobfuscator provides two main categories of tools accessible via the navigation bar:

#### Tool Categories and Functions

```mermaid
graph TD
    subgraph "UI_Components"
        NavBar1["Formatting Tools Navbar"]
        NavBar2["Evaluation Tools Navbar"]
    end
    
    subgraph "Formatting_Tools"
        FormatDoc["beautify()"]
        SimplifyStr["simplifyString()"]
        SimplifyNum["simplifyNumber()"]  
        SimplifyAccess["simplifyAccess()"]
        SimplifyHex["simplifyHex()"]
    end
    
    subgraph "Evaluation_Tools"
        EvalPush["evalPush()"]
        EvalPop["evalPop()"]
        EvalStr["evalStr()"]
        EvalAuto["evalAuto()"]
        SyncVar["syncVar()"]
    end
    
    NavBar1 --> FormatDoc
    NavBar1 --> SimplifyStr
    NavBar1 --> SimplifyNum
    NavBar1 --> SimplifyAccess
    NavBar1 --> SimplifyHex
    
    NavBar2 --> EvalPush
    NavBar2 --> EvalPop
    NavBar2 --> EvalStr
    NavBar2 --> EvalAuto
    NavBar2 --> SyncVar
```

### Formatting Tools

These tools transform code syntax without executing it:

| Tool | Function | Purpose |
|------|----------|---------|
| Format Document | `beautify()` | Apply js-beautify formatting to entire document |
| Simplify String | `simplifyString()` | Convert escape sequences (e.g., `\x75` to `u`) |
| Simplify Number | `simplifyNumber()` | Convert hex numbers (e.g., `0xff` to `255`) |
| Simplify Object Access | `simplifyAccess()` | Convert bracket notation to dot notation |
| Simplify Hex Name | `simplifyHex()` | Rename `_0x[hex]` variables to shorter names |

### Evaluation Tools

These tools execute JavaScript code to reveal hidden values:

| Tool | Function | Purpose |
|------|----------|---------|
| Push | `evalPush()` | Add selected code to evaluation stack |
| Pop | `evalPop()` | Remove code from evaluation stack |
| Eval Selected | `evalStr()` | Evaluate and replace selected code |
| Auto Eval | `evalAuto()` | Automatically detect and evaluate variables |
| Sync Vars | `syncVar()` | Recursively replace variable references |

Sources: [README.md:13-43](), [README.md:44-80](), [index.html:44-60]()

## Keyboard Shortcuts

The tool provides keyboard shortcuts for frequently used evaluation tools:

| Shortcut | Function | Tool |
|----------|----------|------|
| `F8` | `evalPop()` | Remove from evaluation stack |
| `F9` | `evalPush()` | Add to evaluation stack |
| `F10` | `evalStr()` | Evaluate selected code |
| `Ctrl+F8` | `splitVar()` | Split concatenated variable declarations |
| `Ctrl+F9` | `simplifyAccess()` | Simplify object access notation |
| `Ctrl+F10` | `evalAuto()` | Automatic variable evaluation |

**Monaco Editor Features**: The editor also supports standard shortcuts like `Ctrl+F` (Find), `Ctrl+H` (Replace), `Ctrl+Z` (Undo), and `Ctrl+Y` (Redo).

Sources: [README.md:9-11]()

## Core Concepts

### Evaluation Stack Concept

The evaluation tools use a "code stack" system:

#### Evaluation Stack Process

```mermaid
stateDiagram-v2
    [*] --> EmptyStack
    EmptyStack --> StackWithCode : evalPush("var x = 5;")
    StackWithCode --> StackWithMoreCode : evalPush("var y = x * 2;")
    StackWithMoreCode --> EvaluateExpression : evalStr("y") on selected text
    EvaluateExpression --> ReplacedCode : Result: "10"
    ReplacedCode --> StackWithMoreCode : Continue working
    StackWithMoreCode --> StackWithCode : evalPop()
    StackWithCode --> EmptyStack : evalPop()
```

**Key Principle**: Build context incrementally by pushing variable declarations, then evaluate expressions using that context.

### Selection-Based Operations

Most tools operate on selected text, or the entire document if nothing is selected. This allows precise, targeted transformations.

Sources: [README.md:49-68]()

## Common Pitfalls and Best Practices

### Recommended Workflow Order

1. **Always format first**: Use "Format Document" before other operations to reduce corruption risk
2. **Build context gradually**: Use `evalPush()` to add variable declarations before evaluating expressions
3. **Work incrementally**: Transform small sections rather than applying tools to entire large files
4. **Monitor console**: Keep browser console open for debugging information

### Safety Considerations

- **Variable name collision**: `simplifyHex()` may cause name collisions - use with caution
- **Complex strings**: `simplifyString()` uses regex and may not handle complex escape sequences
- **Evaluation safety**: Evaluation tools execute code - ensure you trust the source

Sources: [README.md:21-21](), [README.md:41-41](), [README.md:27-27]()

## Next Steps

Once familiar with basic usage, explore:

- [User Guide](#3) for detailed explanations of all tools and advanced techniques
- [Architecture](#4) to understand how the system works internally
- [Development](#5) to contribute improvements or customize the tool

The tool is designed for iterative, manual deobfuscation rather than one-click automation. Mastery comes through practice with different types of obfuscated code.

Sources: [README.md:5-5]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/index.js](src/index.js)
- [src/tools.js](src/tools.js)

</details>



This guide provides comprehensive instructions for using all deobfuscation tools and features in the JavaScript deobfuscator. It covers both the formatting tools for syntax improvements and the evaluation tools for dynamic code analysis and transformation.

For information about installation and basic setup, see [Getting Started](#2). For technical details about the underlying architecture, see [Architecture](#4).

## Editor Overview

The deobfuscator uses the Monaco Editor, the same editor that powers Visual Studio Code, providing professional-grade editing capabilities including syntax highlighting, error detection, find/replace, and undo/redo functionality.

### Auto-Save and Persistence

Your work is automatically saved to the browser's SessionStorage whenever you make changes to the code. This means your progress is preserved even if you accidentally refresh the page or navigate away.

```mermaid
flowchart TD
    User["User Types Code"] --> Editor["Monaco Editor"]
    Editor --> AutoSave["onDidChangeContent()"]
    AutoSave --> SessionStorage["sessionStorage['decoder-text']"]
    PageLoad["Page Load"] --> SessionStorage
    SessionStorage --> InitialContent["Initial Editor Content"]
```

**Editor Auto-Save Workflow**

The editor initializes with either saved content from SessionStorage or a default example function. All content changes trigger automatic saving to preserve your work.

Sources: [src/index.js:14-27]()

### Selection-Based Operations

Most deobfuscation tools operate on selected text. If no text is selected, many tools will automatically operate on the entire document. This design allows for precise, targeted transformations or bulk processing as needed.

## Formatting Tools

Formatting tools improve code readability by transforming obfuscated syntax into cleaner, more readable forms. All formatting tools affect the selected text, or the entire document if no text is selected.

```mermaid
graph TD
    subgraph FormattingTools["Formatting Tools"]
        beautify["beautify()"]
        simplifyString["simplifyString()"]
        simplifyNumber["simplifyNumber()"]
        simplifyAccess["simplifyAccess()"]
        simplifyHex["simplifyHex()"]
        splitVar["splitVar()"]
    end
    
    subgraph Transformations["Code Transformations"]
        JSBeautify["js-beautify Library"]
        StringDecoding["Escape Sequence Decoding"]
        HexConversion["Hex to Decimal"]
        BracketToDot["Bracket to Dot Notation"]
        VarRenaming["Variable Renaming"]
        VarSplitting["Variable Declaration Splitting"]
    end
    
    beautify --> JSBeautify
    simplifyString --> StringDecoding
    simplifyNumber --> HexConversion
    simplifyAccess --> BracketToDot
    simplifyHex --> VarRenaming
    splitVar --> VarSplitting
```

**Formatting Tools and Their Transformations**

### Format Document

The `beautify()` function reformats JavaScript code using the js-beautify library with 2-space indentation. This should typically be your first step before applying other deobfuscation tools.

**Usage:** Click "Format Document" button or call `beautify()` in console

**Example:**
```javascript
// Before
function x(){console['log']("Hello world!");}

// After  
function x() {
  console['log']("Hello world!");
}
```

Sources: [src/tools.js:256-258]()

### Simplify String

The `simplifyString()` function decodes escape sequences in string literals, converting encoded strings back to readable text.

**Usage:** Select text containing encoded strings or use on entire document

**Example:**
```javascript
// Before
"\x75\x73\x65\x20\x73\x74\x72\x69\x63\x74"

// After
"use strict"
```

Sources: [src/tools.js:260-270]()

### Simplify Number

The `simplifyNumber()` function converts hexadecimal numbers to decimal format for improved readability.

**Usage:** Select text containing hex numbers or use on entire document

**Example:**
```javascript
// Before
var color = 0xff;

// After
var color = 255;
```

Sources: [src/tools.js:272-281]()

### Simplify Object Access

The `simplifyAccess()` function converts bracket notation to dot notation for object property access when the property names are valid identifiers.

**Usage:** Select text containing bracket notation or use on entire document
**Keyboard Shortcut:** Ctrl+F9

**Example:**
```javascript
// Before
document["body"]["style"]["color"] = "black";

// After
document.body.style.color = "black";
```

Sources: [src/tools.js:312-317](), [src/index.js:47-54]()

### Simplify Hex Names

The `simplifyHex()` function renames obfuscated variables that follow the pattern `_0x[hexcode]` to shorter, more readable names (a, b, c, etc.).

**Usage:** Select text containing hex-named variables or use on entire document

**Example:**
```javascript
// Before
var _0x1a2b = "hello";
console.log(_0x1a2b);

// After
var a = "hello";
console.log(a);
```

**Warning:** This method may cause variable name collisions and should be used carefully.

Sources: [src/tools.js:325-346]()

### Split Variables

The `splitVar()` function separates multiple variable declarations in a single statement into individual declarations, improving readability.

**Usage:** Select variable declaration statements
**Keyboard Shortcut:** Ctrl+F8

**Example:**
```javascript
// Before
var a = 1, b = 2, c = [1, 2, 3];

// After
var a = 1;
var b = 2;
var c = [1, 2, 3];
```

Sources: [src/tools.js:244-252](), [src/index.js:56-63]()

## Evaluation Tools

Evaluation tools provide dynamic code analysis by executing JavaScript expressions within a controlled context. These tools use an evaluation stack system to build up execution context incrementally.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Monaco Editor"
    participant Stack as "stackEval[]"
    participant Evaluator as "eval() Engine"
    
    User->>Editor: Select variable declaration
    User->>Stack: evalPush() - F9
    Stack->>Stack: Push selected code to stack
    
    User->>Editor: Select expression to evaluate
    User->>Evaluator: evalStr() - F10
    Evaluator->>Stack: Get current context
    Stack-->>Evaluator: Return stacked code
    Evaluator->>Evaluator: Execute: (function(){ [stack] return [expression]; })()
    Evaluator->>Editor: Replace selection with result
    
    User->>Stack: evalPop() - F8
    Stack->>Stack: Remove top stack entry
```

**Evaluation Tools Workflow**

### Understanding the Evaluation Stack

The evaluation stack (`window.stackEval`) is a crucial concept for the evaluation tools. It allows you to build up execution context by pushing variable declarations and other setup code, then evaluate expressions within that context.

Sources: [src/tools.js:4]()

### Push and Pop Context

**evalPush() - F9 Key:** Pushes selected text to the evaluation stack
**evalPop() - F8 Key:** Removes the most recent entry from the evaluation stack

These functions manage the execution context for other evaluation tools. Push variable declarations and setup code, then use other evaluation tools to analyze expressions within that context.

**Workflow Example:**
1. Select `var foo = {'baz': 'bar'};` and press F9 (evalPush)
2. Select `foo['baz']` and press F10 (evalStr)
3. The expression evaluates to `"bar"` and replaces the selected text

Sources: [src/tools.js:156-172](), [src/index.js:64-80]()

### Evaluate Selected Expression

The `evalStr()` function evaluates the selected JavaScript expression within the current evaluation stack context and replaces it with the JSON-stringified result.

**Usage:** Select an expression and press F10
**Keyboard Shortcut:** F10

The function wraps the evaluation in a try-catch block and only replaces the text if evaluation succeeds.

Sources: [src/tools.js:116-134](), [src/index.js:29-36]()

### Auto Evaluation

The `evalAuto()` function intelligently identifies and evaluates variables that were defined in the current evaluation stack context. It uses regex to detect variable declarations and automatically evaluates references to those variables throughout the selected text.

**Usage:** Select code containing variables from the stack context, or use on entire document
**Keyboard Shortcut:** Ctrl+F10

This tool can save significant time by automatically processing multiple variable references in bulk.

Sources: [src/tools.js:174-206](), [src/index.js:38-45]()

### Sync Variables

The `syncVar()` function performs recursive variable consolidation. Select a variable name, and the function will find all variables that are assigned to it and replace their usage throughout the code with the original variable.

**Example:**
```javascript
// Before (with 'foo' selected)
let bar = foo; 
let baz = bar; 
console.log(baz);

// After
console.log(foo);
```

This is a powerful but destructive operation that can significantly simplify obfuscated code.

Sources: [src/tools.js:75-108]()

## Keyboard Shortcuts

The deobfuscator provides keyboard shortcuts for the most commonly used evaluation tools:

| Keyboard Shortcut | Function | Purpose |
|------------------|----------|---------|
| F8 | `evalPop()` | Remove top item from evaluation stack |
| F9 | `evalPush()` | Add selected text to evaluation stack |
| F10 | `evalStr()` | Evaluate selected expression |
| Ctrl+F8 | `splitVar()` | Split variable declarations |
| Ctrl+F9 | `simplifyAccess()` | Convert bracket to dot notation |
| Ctrl+F10 | `evalAuto()` | Auto-evaluate stack variables |

Sources: [src/index.js:29-80]()

## Advanced Tools

### Hidden Evaluation Tools

Several experimental tools are available through the browser console but not exposed in the UI:

#### evalBareStr()
Similar to `evalStr()` but returns the raw result without JSON.stringify(), useful for extracting code from eval strings.

#### simplifyStringExp()
Extends `simplifyString()` to handle string concatenation (e.g., `"foo" + "bar"`). Only works with double quotes and should be used cautiously.

#### simplifyNumberExp()
Extends `simplifyNumber()` to evaluate mathematical expressions (e.g., `-1 + 2`). Works with regular numbers only.

Sources: [src/tools.js:136-154](), [src/tools.js:283-310]()

### Variable Management Tools

#### selectAllVarDeclaration()
Automatically selects all variable declaration statements in the document, useful for bulk operations on variable definitions.

#### subtituteAllVarAssigment()
Finds variable assignments and substitutes them into variable declarations, helping to consolidate scattered variable definitions.

Sources: [src/tools.js:39-73]()

## Best Practices and Workflow

### Recommended Deobfuscation Sequence

1. **Format First:** Always use `beautify()` to format the code before other operations
2. **Build Context:** Use `evalPush()` to build up the evaluation stack with variable declarations
3. **Apply Formatting:** Use formatting tools like `simplifyString()`, `simplifyAccess()`, etc.
4. **Evaluate Expressions:** Use `evalStr()` and `evalAuto()` to resolve obfuscated expressions
5. **Clean Up:** Use `syncVar()` and variable management tools to consolidate the code

### Monitoring Progress

Open the browser console (Ctrl+Shift+I) to see helpful debugging information from the evaluation tools, including the current evaluation stack contents and captured variables.

### Safety Considerations

- The evaluation tools execute JavaScript code, so be cautious with untrusted input
- Some tools like `simplifyHex()` and `syncVar()` can cause variable name collisions
- Always keep backups of your work, though the tool does provide automatic SessionStorage saving

Sources: [README.md:1-103]()

---

# Page: Architecture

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

# Page: Editor System

# Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [src/index.js](src/index.js)

</details>



## Purpose and Scope

The Editor System serves as the core user interface component of the JavaScript deobfuscator, providing an interactive code editing environment built on the Monaco Editor. This system handles editor initialization, custom keyboard shortcuts, text manipulation utilities, and integration with deobfuscation tools. For information about the deobfuscation algorithms themselves, see [Deobfuscation Engine](#4.2). For details about the HTML structure and UI components, see [User Interface](#4.3).

## Editor Initialization and Configuration

The Monaco Editor is initialized with JavaScript language support and TypeScript worker integration for enhanced language services. The editor is configured with word wrapping, automatic layout, and session persistence.

```mermaid
flowchart TD
    MonacoEnv["MonacoEnvironment setup"] --> TSWorker["TypeScript Worker initialization"]
    TSWorker --> CreateEditor["monaco.editor.create()"]
    CreateEditor --> Container["#container DOM element"]
    CreateEditor --> InitialValue["Load from sessionStorage or default"]
    CreateEditor --> JSLang["JavaScript language mode"]
    CreateEditor --> WordWrap["Word wrap enabled"]
    CreateEditor --> AutoLayout["Automatic layout enabled"]
    
    CreateEditor --> GlobalEditor["window.editor assignment"]
    CreateEditor --> ContentListener["onDidChangeContent listener"]
    ContentListener --> SessionSave["Save to sessionStorage"]
    
    InitialValue --> DefaultCode["Default function x() example"]
    InitialValue --> SessionStorage["sessionStorage['decoder-text']"]
```

Sources: [src/index.js:8-27](), [index.html:64]()

The editor initialization process begins with configuring the Monaco environment to use a TypeScript worker for language services [src/index.js:8-12](). The editor instance is created with specific configuration options including session storage integration for persistence [src/index.js:14-21]().

## Custom Actions and Keyboard Shortcuts

The system registers six custom editor actions with dedicated keyboard shortcuts to provide quick access to deobfuscation functions. These actions integrate directly with the deobfuscation tools through global function calls.

| Action | Keyboard Shortcut | Function Called | Purpose |
|--------|------------------|-----------------|---------|
| Evaluate Selected | F10 | `evalStr()` | Evaluate and replace selected code |
| Auto Eval | Ctrl+F10 | `evalAuto()` | Automatically detect and evaluate variables |
| Object Access | Ctrl+F9 | `simplifyAccess()` | Convert bracket to dot notation |
| Split Var | Ctrl+F8 | `splitVar()` | Split variable declarations |
| Eval Push | F9 | `evalPush()` | Add evaluation context to stack |
| Eval Pop | F8 | `evalPop()` | Remove evaluation context from stack |

```mermaid
graph TD
    EditorActions["Editor Custom Actions"] --> F8["F8: eval-pop"]
    EditorActions --> F9["F9: eval-push"] 
    EditorActions --> F10["F10: evaluate-selected"]
    EditorActions --> CtrlF8["Ctrl+F8: split-var"]
    EditorActions --> CtrlF9["Ctrl+F9: object-access"]
    EditorActions --> CtrlF10["Ctrl+F10: evaluate-auto"]
    
    F8 --> EvalPop["window.evalPop()"]
    F9 --> EvalPush["window.evalPush()"]
    F10 --> EvalStr["window.evalStr()"]
    CtrlF8 --> SplitVar["window.splitVar()"]
    CtrlF9 --> SimplifyAccess["window.simplifyAccess()"]
    CtrlF10 --> EvalAuto["window.evalAuto()"]
    
    EvalPop --> DeobfuscationTools["Deobfuscation Tools"]
    EvalPush --> DeobfuscationTools
    EvalStr --> DeobfuscationTools
    SplitVar --> DeobfuscationTools
    SimplifyAccess --> DeobfuscationTools
    EvalAuto --> DeobfuscationTools
```

Sources: [src/index.js:29-80]()

Each custom action is registered using the `editor.addAction()` method with specific keybinding configurations using Monaco's `KeyCode` and `KeyMod` enums [src/index.js:29-36](), [src/index.js:38-45](), [src/index.js:47-54](), [src/index.js:56-63](), [src/index.js:64-71](), [src/index.js:73-80]().

## Utility Functions System

The `utils` object provides a comprehensive set of text manipulation and selection management functions that serve as the bridge between the Monaco Editor API and the deobfuscation tools.

```mermaid
graph TD
    UtilsObject["utils object"] --> TransformSel["transformSelection(f)"]
    UtilsObject --> SelectedText["selectedText getter/setter"]
    UtilsObject --> StartSel["startSelection getter"]
    UtilsObject --> EndSel["endSelection getter"]
    UtilsObject --> TextProp["text getter/setter"]
    UtilsObject --> SelectAll["selectAllIfNone()"]
    UtilsObject --> RangeFromOffset["rangeFromOffset(start, end)"]
    UtilsObject --> SelectRangeList["selectRangeList(rangeList)"]
    
    TransformSel --> BulkEdit["Bulk text transformation"]
    SelectedText --> SingleEdit["Single selection editing"]
    StartSel --> OffsetCalc["Selection offset calculation"]
    EndSel --> OffsetCalc
    TextProp --> FullDocEdit["Full document manipulation"]
    SelectAll --> AutoSelect["Auto-select if no selection"]
    RangeFromOffset --> OffsetToRange["Convert offsets to Monaco Range"]
    SelectRangeList --> MultiSelect["Multiple selection management"]
```

Sources: [src/index.js:82-171]()

### Text Transformation Functions

The `transformSelection()` function provides bulk text transformation capabilities by applying a transformation function to all current selections [src/index.js:83-104](). This function creates edit operations for each selection and executes them atomically using Monaco's `executeEdits()` method.

### Selection Management

The utility system provides both getter and setter access to selected text through the `selectedText` property [src/index.js:105-124](). Position tracking is handled through `startSelection` and `endSelection` getters that convert Monaco positions to character offsets [src/index.js:125-132]().

### Document-Level Operations

Full document access is provided through the `text` getter and setter properties [src/index.js:133-145](). The setter uses `getFullModelRange()` to replace the entire document content while maintaining proper edit operation structure.

## Integration with Deobfuscation Tools

The editor system serves as the primary interface between user interactions and deobfuscation functionality. Global exposure of both the editor instance and utilities object enables seamless integration with the tools module.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Monaco Editor"
    participant Utils as "utils object"
    participant Tools as "Deobfuscation Tools"
    participant Storage as "SessionStorage"
    
    User->>Editor: "Keyboard shortcut (F8-F10)"
    Editor->>Tools: "Call registered action function"
    Tools->>Utils: "Access selection/text utilities"
    Utils->>Editor: "Get current selection/text"
    Tools->>Tools: "Process deobfuscation logic"
    Tools->>Utils: "Apply text transformations"
    Utils->>Editor: "Update editor content"
    Editor->>Storage: "Auto-save changes"
    Editor->>User: "Display updated code"
```

Sources: [src/index.js:23](), [src/index.js:171](), [src/index.js:25-27]()

The system exposes the editor instance globally as `window.editor` [src/index.js:23]() and the utilities object as `window.utils` [src/index.js:171](), enabling the deobfuscation tools to interact directly with the editor state. Automatic session persistence is maintained through the `onDidChangeContent` listener [src/index.js:25-27]().

## Session Persistence

The editor implements automatic session persistence using browser `sessionStorage` to maintain code content across page reloads. The persistence system operates transparently without user intervention.

| Storage Key | Purpose | Trigger |
|-------------|---------|---------|
| `decoder-text` | Current editor content | Every content change |

The editor loads initial content from `sessionStorage["decoder-text"]` or falls back to a default JavaScript function example [src/index.js:15-17](). Content changes trigger automatic saves through the change listener [src/index.js:25-27]().

Sources: [src/index.js:15-17](), [src/index.js:25-27]()

---

# Page: Deobfuscation Engine

# Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.js](src/index.js)
- [src/tools.js](src/tools.js)

</details>



The Deobfuscation Engine is the core system that performs JavaScript code transformation and evaluation operations. It provides a comprehensive set of tools for interactive deobfuscation, including stack-based evaluation, variable management, and code formatting utilities. This engine operates on text selections within the Monaco Editor and applies various transformation algorithms to simplify obfuscated JavaScript code.

For information about the editor integration and keyboard shortcuts, see [Editor System](#4.1). For details about the user interface components, see [User Interface](#4.3).

## Core Architecture

The deobfuscation engine is built around two main concepts: a **transformation pipeline** that operates on text selections, and an **evaluation stack** that maintains execution context for dynamic code evaluation.

### Transformation Pipeline Architecture

```mermaid
flowchart TD
    Input["User Selection/Text"]
    Utils["utils.transformSelection()"]
    Transform["Transformation Function"]
    Output["Modified Text"]
    Editor["Monaco Editor Update"]
    
    Input --> Utils
    Utils --> Transform
    Transform --> Output
    Output --> Editor
    
    subgraph "Transformation Categories"
        Eval["Evaluation Tools<br/>evalStr, evalAuto"]
        Format["Formatting Tools<br/>beautify, simplifyString"]
        Variable["Variable Tools<br/>splitVar, syncVar"]
    end
    
    Transform --> Eval
    Transform --> Format
    Transform --> Variable
```

Sources: [src/index.js:82-104](), [src/tools.js:116-134]()

### Evaluation Stack System

```mermaid
stateDiagram-v2
    [*] --> EmptyStack: "Initialize"
    EmptyStack --> HasContext: "evalPush()"
    HasContext --> MultiContext: "evalPush()"
    MultiContext --> HasContext: "evalPop()"
    HasContext --> EmptyStack: "evalPop()"
    
    HasContext --> EvaluateWithContext: "evalStr()/evalAuto()"
    MultiContext --> EvaluateWithContext: "evalStr()/evalAuto()"
    EmptyStack --> EvaluateSimple: "evalStr()"
    
    EvaluateWithContext --> HasContext: "Return Result"
    EvaluateWithContext --> MultiContext: "Return Result"
    EvaluateSimple --> EmptyStack: "Return Result"
    
    note right of HasContext
        stackEval.length > 0
        Context available for evaluation
    end note
    
    note right of EmptyStack
        stackEval.length == 0
        Direct evaluation only
    end note
```

Sources: [src/tools.js:4](), [src/tools.js:156-172]()

## Evaluation System

The evaluation system provides dynamic JavaScript execution capabilities with context management through a stack-based approach.

### Stack Management Functions

| Function | Purpose | Keyboard Shortcut |
|----------|---------|-------------------|
| `evalPush()` | Push selected code to evaluation stack | F9 |
| `evalPop()` | Remove top context from stack | F8 |
| `evalStr()` | Evaluate selection with current context | F10 |
| `evalAuto()` | Auto-evaluate variables in context | Ctrl+F10 |

### Evaluation Flow

```mermaid
sequenceDiagram
    participant User
    participant evalPush as "evalPush()"
    participant stackEval as "window.stackEval[]"
    participant evalStr as "evalStr()"
    participant JSEngine as "JavaScript eval()"
    
    User->>evalPush: "Select variable declarations"
    evalPush->>stackEval: "Push context code"
    
    User->>evalStr: "Select expression to evaluate"
    evalStr->>stackEval: "Get current context"
    stackEval-->>evalStr: "Return context code"
    
    evalStr->>JSEngine: "eval() with context wrapper"
    Note over JSEngine: (function(){<br/>  [context code]<br/>  return [expression];<br/>})();
    
    JSEngine-->>evalStr: "Return evaluated result"
    evalStr->>User: "Replace selection with result"
```

Sources: [src/tools.js:156-172](), [src/tools.js:116-134]()

### Context-Aware Evaluation

The `evalStr()` function operates in two modes depending on the evaluation stack state:

**With Context** ([src/tools.js:119-125]()):
```javascript
return stringify(eval(`
  (function(){
    ${stackEval.slice(-1)[0]}
    return ${text};
  })();
`));
```

**Without Context** ([src/tools.js:127]()):
```javascript
return stringify(eval("(" + text + ")"));
```

The `evalAuto()` function automatically identifies variables from the current context and evaluates their references throughout the selected code ([src/tools.js:174-206]()).

Sources: [src/tools.js:116-154](), [src/tools.js:174-206]()

## Variable Management Tools

The engine provides sophisticated variable manipulation capabilities for consolidating and restructuring variable declarations and assignments.

### Variable Analysis Functions

```mermaid
flowchart LR
    subgraph "Selection Tools"
        selectAllVar["selectAllVarDeclaration()"]
        expandBracket["expandBracket()"]
    end
    
    subgraph "Transformation Tools" 
        splitVar["splitVar()"]
        substituteVar["subtituteAllVarAssigment()"]
        syncVar["syncVar()"]
    end
    
    subgraph "Utility Functions"
        isBracketEven["isBracketEven()"]
        splitNested["splitNested()"]
        syncVarNested["syncVarNested()"]
    end
    
    selectAllVar --> splitVar
    selectAllVar --> substituteVar
    splitVar --> splitNested
    splitVar --> isBracketEven
    syncVar --> syncVarNested
    substituteVar --> syncVar
```

Sources: [src/tools.js:39-53](), [src/tools.js:244-252](), [src/tools.js:75-108]()

### Variable Declaration Processing

The `splitVar()` function transforms multi-variable declarations into individual statements:

**Input Pattern** ([src/tools.js:246]()):
```javascript
var a = 1, b = function(){}, c = [1,2,3];
```

**Output Pattern** ([src/tools.js:249]()):
```javascript
var a = 1;
var b = function(){};
var c = [1,2,3];
```

The `splitNested()` utility function handles complex nested structures while respecting bracket depth ([src/tools.js:222-242]()).

### Variable Synchronization

The `syncVar()` system consolidates variable references by identifying assignments and replacing all occurrences:

```mermaid
graph TD
    syncVar["syncVar()"]
    regex["RegExp: ^(var|let|const)? +(\\w+) += +VARNAME"]
    alternates["Collect alternate names"]
    replace["Replace all occurrences"]
    recursive["syncVarNested() recursion"]
    
    syncVar --> regex
    regex --> alternates
    alternates --> replace
    replace --> recursive
    recursive --> replace
```

Sources: [src/tools.js:75-91](), [src/tools.js:94-108]()

## Formatting Tools

The formatting system provides code beautification and syntax simplification operations.

### Formatting Tool Categories

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Code Structure** | `beautify()` | Format document with js-beautify |
| **Literal Simplification** | `simplifyString()`, `simplifyNumber()` | Decode escape sequences, convert hex |
| **Expression Evaluation** | `simplifyNumberExp()`, `simplifyStringExp()` | Evaluate mathematical/string expressions |
| **Syntax Conversion** | `simplifyAccess()` | Convert bracket notation to dot notation |
| **Variable Renaming** | `simplifyHex()` | Replace obfuscated hex variables |

### String and Number Processing

```mermaid
flowchart TD
    subgraph "String Processing"
        simplifyString["simplifyString()"]
        stringRegex["Regex: \"(\\|\"|[^\"])*?\""<br/>'(\\\"|[^'])*?'"]
        stringEval["JSON.stringify(eval(match))"]
    end
    
    subgraph "Number Processing" 
        simplifyNumber["simplifyNumber()"]
        hexRegex["Regex: \\b0x[a-fA-F0-9]+\\b"]
        numEval["JSON.stringify(eval(match))"]
    end
    
    subgraph "Access Pattern Processing"
        simplifyAccess["simplifyAccess()"]
        bracketRegex["Regex: \\[\"([\\w][\\w\\d_]*?)\\"\\]<br/>\\['([\\w][\\w\\d_]*?)'\\]"]
        dotNotation["Replace with .property"]
    end
    
    simplifyString --> stringRegex --> stringEval
    simplifyNumber --> hexRegex --> numEval  
    simplifyAccess --> bracketRegex --> dotNotation
```

Sources: [src/tools.js:260-270](), [src/tools.js:272-281](), [src/tools.js:312-317]()

### Variable Renaming System

The `simplifyHex()` function replaces obfuscated hexadecimal variable names with readable alternatives using the `colName()` utility:

**Column Name Generation** ([src/tools.js:7-18]()):
- Generates names in sequence: `a`, `b`, `c`, ..., `z`, `aa`, `ab`, etc.
- Avoids JavaScript reserved words
- Checks for naming conflicts in existing code

Sources: [src/tools.js:325-346](), [src/tools.js:7-18]()

## Utility Functions

The engine includes several utility functions that support the core transformation operations.

### Text Manipulation Utilities

```mermaid
classDiagram
    class UtilityFunctions {
        +colName(n) string
        +isBracketEven(str) boolean
        +stringify(obj) string
        +splitNested(str) array
    }
    
    class StringOperations {
        +colName() : "Generate variable names"
        +stringify() : "Safe object serialization"
    }
    
    class StructuralAnalysis {
        +isBracketEven() : "Validate bracket balance"
        +splitNested() : "Parse comma-separated values"
    }
    
    UtilityFunctions --> StringOperations
    UtilityFunctions --> StructuralAnalysis
```

### Safe Evaluation Wrapper

The `stringify()` function provides safe serialization for evaluation results ([src/tools.js:110-114]()):

- **Functions**: Returns `toString()` representation
- **Undefined**: Throws error to prevent silent failures  
- **Other types**: Uses `JSON.stringify()` for consistent formatting

### Bracket Balance Validation

The `isBracketEven()` function ensures code blocks are syntactically complete before processing ([src/tools.js:20-31]()):

- Tracks `()`, `[]`, and `{}` bracket pairs
- Returns `true` when all brackets are balanced
- Used by variable declaration selection to avoid partial statements

Sources: [src/tools.js:7-31](), [src/tools.js:110-114](), [src/tools.js:222-242]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [src/index.js](src/index.js)

</details>



This document explains the HTML structure, UI components, and user interaction patterns of the JavaScript deobfuscator tool. It covers the visual layout, navigation elements, and how user actions trigger deobfuscation functionality.

For information about the Monaco Editor integration and keyboard shortcuts, see [Editor System](#4.1). For details about the actual deobfuscation algorithms, see [Deobfuscation Engine](#4.2).

## HTML Structure and Layout

The application uses a simple three-section vertical layout implemented as a flexbox container. The main HTML structure consists of a navigation toolbar, an evaluation toolbar, and the editor container.

### Document Structure

```mermaid
flowchart TD
    HTML["html"]
    HEAD["head"]
    BODY["body"]
    
    HTML --> HEAD
    HTML --> BODY
    
    HEAD --> TITLE["title: 'Javascript Deobfuscator'"]
    HEAD --> META1["meta: viewport"]
    HEAD --> META2["meta: content-type"]
    HEAD --> SCRIPT["script: plausible analytics"]
    HEAD --> STYLE["style: CSS definitions"]
    
    BODY --> NAVBAR1["div#navbar: Formatting Tools"]
    BODY --> NAVBAR2["div#navbar: Evaluating Tools"]
    BODY --> CONTAINER["div#container: Monaco Editor"]
    BODY --> MODULE["script: ./src/index.js"]
    
    NAVBAR1 --> FORMAT_BUTTONS["Format Document, String, Number, Object Access, Hex Name"]
    NAVBAR1 --> HELP_BUTTON["Help button"]
    
    NAVBAR2 --> EVAL_BUTTONS["Push, Pop, Eval Selected, Auto Eval, Sync Vars"]
    NAVBAR2 --> DEV_TOOLS["Developer tools message"]
```

**Sources**: [index.html:1-69]()

### CSS Layout System

The application uses CSS flexbox for responsive layout management. The body element is configured as a column flexbox that fills the viewport height.

| Element | CSS Properties | Purpose |
|---------|---------------|---------|
| `body` | `display: flex; flex-direction: column; height: 100vh` | Vertical layout container |
| `#container` | `flex-grow: 1` | Editor takes remaining space |
| `#navbar` | `display: flex; align-items: center` | Horizontal button layout |
| `button` | `padding: 5px 10px; margin: 0px 5px` | Consistent button spacing |

**Sources**: [index.html:10-39]()

## Navigation Toolbars

The interface provides two distinct toolbars that categorize deobfuscation tools by their primary function.

### Formatting Tools Toolbar

The first navbar contains tools focused on code formatting and syntax simplification:

```mermaid
flowchart LR
    LABEL1["'Formatting Tools:'"]
    FORMAT["beautify()"]
    LABEL2["'Simplify:'"]
    STRING["simplifyString()"]
    NUMBER["simplifyNumber()"]
    ACCESS["simplifyAccess()"]
    HEX["simplifyHex()"]
    SPACER["flex-grow spacer"]
    HELP["gotoRepo()"]
    
    LABEL1 --> FORMAT
    FORMAT --> LABEL2
    LABEL2 --> STRING
    STRING --> NUMBER
    NUMBER --> ACCESS
    ACCESS --> HEX
    HEX --> SPACER
    SPACER --> HELP
```

**Sources**: [index.html:43-53]()

### Evaluation Tools Toolbar

The second navbar contains tools for dynamic code evaluation and variable management:

```mermaid
flowchart LR
    LABEL["'Evaluating Tools:'"]
    PUSH["evalPush()"]
    POP["evalPop()"]
    EVAL["evalStr()"]
    AUTO["evalAuto()"]
    SYNC["syncVar()"]
    SPACER["flex-grow spacer"]
    MESSAGE["'Developer tools message'"]
    
    LABEL --> PUSH
    PUSH --> POP
    POP --> EVAL
    EVAL --> AUTO
    AUTO --> SYNC
    SYNC --> SPACER
    SPACER --> MESSAGE
```

**Sources**: [index.html:54-63]()

## Editor Container Integration

The editor container serves as the mounting point for the Monaco Editor instance. The integration between the HTML structure and JavaScript initialization creates a seamless editing experience.

### Container Initialization Flow

```mermaid
sequenceDiagram
    participant HTML as "HTML Container"
    participant JS as "index.js Module"
    participant Monaco as "Monaco Editor"
    participant Session as "SessionStorage"
    
    HTML->>JS: "Load script module"
    JS->>HTML: "Query #container element"
    JS->>Session: "Load decoder-text or default"
    JS->>Monaco: "Create editor in container"
    Monaco->>HTML: "Render editor interface"
    JS->>Monaco: "Register keyboard actions"
    JS->>+Session: "Setup auto-save on content change"
```

**Sources**: [index.html:64](), [src/index.js:14-27]()

## User Interaction Patterns

The interface supports both mouse-driven and keyboard-driven workflows through multiple interaction mechanisms.

### Button Click Handlers

Each toolbar button directly invokes global functions through `onclick` attributes:

| Button Label | Function Call | Category |
|--------------|---------------|----------|
| Format Document | `beautify()` | Formatting |
| String | `simplifyString()` | Formatting |
| Number | `simplifyNumber()` | Formatting |
| Object Access | `simplifyAccess()` | Formatting |
| Hex Name | `simplifyHex()` | Formatting |
| Push | `evalPush()` | Evaluation |
| Pop | `evalPop()` | Evaluation |
| Eval Selected | `evalStr()` | Evaluation |
| Auto Eval | `evalAuto()` | Evaluation |
| Sync Vars | `syncVar()` | Evaluation |
| Help | `gotoRepo()` | Navigation |

**Sources**: [index.html:45-60]()

### Keyboard Shortcut Integration

The Monaco Editor provides keyboard shortcuts that duplicate toolbar functionality:

```mermaid
flowchart TD
    SHORTCUTS["Monaco Editor Actions"]
    
    SHORTCUTS --> F8["F8: evalPop()"]
    SHORTCUTS --> F9["F9: evalPush()"]
    SHORTCUTS --> F10["F10: evalStr()"]
    SHORTCUTS --> CTRL_F8["Ctrl+F8: splitVar()"]
    SHORTCUTS --> CTRL_F9["Ctrl+F9: simplifyAccess()"]
    SHORTCUTS --> CTRL_F10["Ctrl+F10: evalAuto()"]
    
    F8 --> EVAL_POP["Evaluation stack management"]
    F9 --> EVAL_PUSH["Evaluation stack management"]
    F10 --> EVAL_STR["Selected text evaluation"]
    CTRL_F8 --> SPLIT_VAR["Variable declaration splitting"]
    CTRL_F9 --> OBJECT_ACCESS["Bracket to dot notation"]
    CTRL_F10 --> AUTO_EVAL["Automatic variable evaluation"]
```

**Sources**: [src/index.js:29-80]()

## Global State Management

The interface maintains application state through global variables and browser storage mechanisms.

### Global Variable Exposure

The application exposes key objects to the global window scope for toolbar integration:

```mermaid
graph TD
    WINDOW["window object"]
    
    WINDOW --> EDITOR["window.editor: Monaco Editor instance"]
    WINDOW --> UTILS["window.utils: Editor utilities"]
    WINDOW --> FUNCTIONS["Global deobfuscation functions"]
    
    EDITOR --> INSTANCE["Monaco editor methods and properties"]
    
    UTILS --> TRANSFORM["transformSelection()"]
    UTILS --> SELECTED_TEXT["selectedText getter/setter"]
    UTILS --> TEXT["text getter/setter"]
    UTILS --> SELECTION_UTILS["Selection manipulation methods"]
    
    FUNCTIONS --> BEAUTIFY["beautify()"]
    FUNCTIONS --> SIMPLIFY_FUNCS["simplify* functions"]
    FUNCTIONS --> EVAL_FUNCS["eval* functions"]
```

**Sources**: [src/index.js:23](), [src/index.js:171]()

### Session Storage Integration

The application automatically persists editor content using browser session storage:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Editor as "Monaco Editor"
    participant Storage as "SessionStorage"
    participant Utils as "Utils Object"
    
    Note over Editor,Storage: Initialization
    Storage->>Editor: "Load saved 'decoder-text'"
    
    Note over User,Storage: Content Changes
    User->>Editor: "Edit code content"
    Editor->>Utils: "onDidChangeContent event"
    Utils->>Storage: "Save to 'decoder-text' key"
    
    Note over Editor,Storage: Page Reload
    Storage->>Editor: "Restore previous content"
```

**Sources**: [src/index.js:15-27]()

## Responsive Design Elements

The interface adapts to different screen sizes through flexible CSS layout techniques and Monaco Editor's automatic layout feature.

### Flexbox Layout Behavior

The CSS flexbox system ensures optimal space utilization across viewport sizes:

- Navigation toolbars maintain fixed height with horizontal scrolling if needed
- Editor container expands to fill remaining vertical space
- Button spacing remains consistent through margin and padding rules
- Spacer elements (`flex-grow: 1`) push help text and buttons to toolbar edges

**Sources**: [index.html:10-39]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to or modify the JavaScript deobfuscator tool. It covers the development environment setup, build system, toolchain, and workflow processes needed to work with the codebase effectively.

For detailed information about specific aspects of development, see:
- Build system configuration and npm workflows: [Build Configuration](#5.1)
- Automated deployment and CI processes: [CI/CD Pipeline](#5.2)  
- Project configuration files and settings: [Project Configuration](#5.3)

## Development Environment Overview

The deobfuscator tool is built as a modern web application using a JavaScript-based development stack. The development environment is designed for rapid iteration and easy deployment to GitHub Pages.

**Development Environment Architecture**
```mermaid
graph TB
    subgraph "Development Tools"
        NodeJS["Node.js Runtime"]
        NPM["npm Package Manager"]
        Vite["vite ^4.3.9<br/>Development Server"]
    end
    
    subgraph "Source Code"
        PackageJSON["package.json<br/>Project Configuration"]
        SrcIndex["src/index.js<br/>Main Application"]
        SrcTools["src/tools.js<br/>Deobfuscation Logic"]
        IndexHTML["index.html<br/>Application Shell"]
    end
    
    subgraph "Dependencies"
        Monaco["monaco-editor ^0.39.0"]
        JSBeautify["js-beautify ^1.14.8"]
        TypesBeautify["@types/js-beautify ^1.13.3"]
    end
    
    subgraph "Build Output"
        DistFolder["dist/<br/>Production Build"]
        DevServer["http://localhost:*<br/>Development Server"]
    end
    
    NodeJS --> NPM
    NPM --> PackageJSON
    PackageJSON --> Monaco
    PackageJSON --> JSBeautify
    PackageJSON --> TypesBeautify
    PackageJSON --> Vite
    
    Vite --> SrcIndex
    Vite --> SrcTools
    Vite --> IndexHTML
    
    Vite --> DevServer
    Vite --> DistFolder
```

Sources: [package.json:1-17](), [.github/workflows/build.yml:1-21]()

## Development Workflow

The development workflow follows standard npm-based patterns with Vite providing fast development iteration and optimized production builds.

**Development Workflow Process**
```mermaid
flowchart TD
    subgraph "Development Phase"
        Clone["git clone repository"]
        Install["npm install"]
        Start["npm start<br/>(vite serve)"]
        DevServer["Development Server<br/>localhost:port"]
        CodeEdit["Edit src/ files"]
    end
    
    subgraph "Build Phase"
        Build["npm run build<br/>(vite build --base=./)"]
        DistGenerated["dist/ folder created"]
        Preview["npm run preview<br/>(vite preview)"]
    end
    
    subgraph "Deployment Phase"
        Push["git push to master"]
        CI["GitHub Actions Build CI"]
        Deploy["Deploy to gh-pages branch"]
        LiveSite["GitHub Pages Live Site"]
    end
    
    Clone --> Install
    Install --> Start
    Start --> DevServer
    DevServer --> CodeEdit
    CodeEdit --> DevServer
    
    CodeEdit --> Build
    Build --> DistGenerated
    DistGenerated --> Preview
    
    Build --> Push
    Push --> CI
    CI --> Deploy
    Deploy --> LiveSite
```

Sources: [package.json:3-6](), [.github/workflows/build.yml:8-20]()

## Technology Stack

The project uses a focused set of modern web development tools optimized for building and deploying client-side applications.

| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| **Build System** | `vite` | ^4.3.9 | Development server and bundler |
| **Code Editor** | `monaco-editor` | ^0.39.0 | In-browser code editing interface |
| **Code Formatting** | `js-beautify` | ^1.14.8 | JavaScript code beautification |
| **Type Definitions** | `@types/js-beautify` | ^1.13.3 | TypeScript definitions for js-beautify |
| **Runtime** | Browser | N/A | Client-side execution environment |

**Technology Integration Map**
```mermaid
graph LR
    subgraph "Build Tools"
        ViteServe["vite serve"]
        ViteBuild["vite build --base=./"]
        VitePreview["vite preview"]
    end
    
    subgraph "Application Dependencies"
        MonacoEditor["monaco-editor"]
        JSBeautify["js-beautify"]
        BeautifyTypes["@types/js-beautify"]
    end
    
    subgraph "Source Files"
        SrcIndexJS["src/index.js"]
        SrcToolsJS["src/tools.js"]
        MainHTML["index.html"]
    end
    
    subgraph "Output Targets"
        DevLocalhost["Development: localhost"]
        ProdDist["Production: dist/"]
        GHPages["Deployment: GitHub Pages"]
    end
    
    ViteServe --> SrcIndexJS
    ViteServe --> SrcToolsJS
    ViteServe --> MainHTML
    ViteServe --> DevLocalhost
    
    ViteBuild --> SrcIndexJS
    ViteBuild --> SrcToolsJS
    ViteBuild --> MainHTML
    ViteBuild --> ProdDist
    
    SrcIndexJS --> MonacoEditor
    SrcToolsJS --> JSBeautify
    BeautifyTypes --> JSBeautify
    
    ProdDist --> GHPages
```

Sources: [package.json:8-16](), [package-lock.json:536-984]()

## Getting Started with Development

### Prerequisites

- **Node.js** (version 12 or higher based on engine requirements)
- **npm** (comes with Node.js)
- **Git** for version control

### Initial Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd deobfuscator
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

### Available npm Scripts

The project defines three main npm scripts in [package.json:3-7]():

| Script | Command | Purpose |
|--------|---------|---------|
| `npm start` | `vite serve` | Start development server with hot reloading |
| `npm run build` | `vite build --base=./` | Build for production with relative paths |
| `npm run preview` | `vite preview` | Preview production build locally |

### Development Server Features

When running `npm start`, Vite provides:
- **Hot Module Replacement (HMR)** for instant updates
- **TypeScript support** with type checking
- **Monaco Editor integration** with full language services
- **Fast bundling** using esbuild internally

### Project Structure for Development

```
deobfuscator/
├── src/
│   ├── index.js          # Main application entry point
│   └── tools.js          # Deobfuscation function implementations
├── index.html            # Application HTML shell
├── package.json          # Project configuration and dependencies
├── package-lock.json     # Locked dependency versions
└── .github/
    └── workflows/
        └── build.yml     # CI/CD automation
```

### Build Configuration

The build system uses Vite with specific configuration for GitHub Pages deployment. The `--base=./` flag in the build script ensures all asset paths are relative, which is required for GitHub Pages hosting.

Sources: [package.json:1-17](), [.github/workflows/build.yml:1-21](), [package-lock.json:652-698]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document describes the build system configuration for the JavaScript deobfuscator tool. It covers the Vite-based build pipeline, dependency management, NPM scripts, and the development workflow. For information about the CI/CD deployment pipeline, see [CI/CD Pipeline](#5.2).

## Build System Overview

The deobfuscator uses Vite as its primary build tool, providing fast development server capabilities and optimized production builds. The build system is configured to generate a static web application that can be deployed to GitHub Pages without server dependencies.

### Build Architecture

```mermaid
flowchart TD
    subgraph "Source Files"
        SrcJS["src/index.js"]
        SrcTools["src/tools.js"] 
        IndexHTML["index.html"]
    end
    
    subgraph "Build Tools"
        ViteConfig["vite ^4.3.9"]
        ESBuild["esbuild ^0.17.5"]
        Rollup["rollup ^3.21.0"]
        PostCSS["postcss ^8.4.23"]
    end
    
    subgraph "Dependencies"
        Monaco["monaco-editor ^0.39.0"]
        JSBeautify["js-beautify ^1.14.8"]
        Types["@types/js-beautify ^1.13.3"]
    end
    
    subgraph "Build Outputs"
        DistDir["dist/"]
        Assets["Static Assets"]
        Bundle["Bundled JavaScript"]
    end
    
    SrcJS --> ViteConfig
    SrcTools --> ViteConfig
    IndexHTML --> ViteConfig
    
    ViteConfig --> ESBuild
    ViteConfig --> Rollup
    ViteConfig --> PostCSS
    
    Monaco --> ViteConfig
    JSBeautify --> ViteConfig
    Types --> ViteConfig
    
    ViteConfig --> DistDir
    DistDir --> Assets
    DistDir --> Bundle
```

**Sources:** [package.json:1-17](), [package-lock.json:652-698]()

## Package Configuration

The build configuration is primarily defined in `package.json`, which specifies the project metadata, dependencies, and build scripts.

### Project Metadata

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `"deobfuscator"` | Package identifier |
| `license` | `"MIT"` | Open source license |

**Sources:** [package.json:2](), [package.json:16]()

### NPM Scripts

The project defines three core NPM scripts for different build scenarios:

```mermaid
flowchart LR
    subgraph "Development"
        Start["npm start"]
        StartCmd["vite serve"]
    end
    
    subgraph "Production"
        Build["npm run build"] 
        BuildCmd["vite build --base=./"]
    end
    
    subgraph "Preview"
        Preview["npm run preview"]
        PreviewCmd["vite preview"]
    end
    
    Start --> StartCmd
    Build --> BuildCmd
    Preview --> PreviewCmd
    
    StartCmd --> DevServer["Development Server\nHot Module Replacement"]
    BuildCmd --> ProdBuild["Production Build\nOptimized Assets"]
    PreviewCmd --> LocalPreview["Local Preview\nProduction Build"]
```

**Sources:** [package.json:3-7]()

#### Script Details

- **`start`**: Launches the Vite development server with hot module replacement
- **`build`**: Creates optimized production build with `--base=./` for relative paths (required for GitHub Pages)
- **`preview`**: Serves the production build locally for testing

## Dependencies

The project maintains a minimal dependency footprint with clear separation between production and development dependencies.

### Production Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `js-beautify` | `^1.14.8` | JavaScript code formatting |
| `monaco-editor` | `^0.39.0` | Code editor component |

**Sources:** [package.json:8-11]()

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `vite` | `^4.3.9` | Build tool and development server |
| `@types/js-beautify` | `^1.13.3` | TypeScript definitions for js-beautify |

**Sources:** [package.json:12-15]()

### Dependency Architecture

```mermaid
graph TD
    subgraph "Application Layer"
        App["Deobfuscator Application"]
    end
    
    subgraph "Production Dependencies"
        Monaco["monaco-editor"]
        Beautify["js-beautify"]
    end
    
    subgraph "Development Dependencies"
        Vite["vite"]
        Types["@types/js-beautify"]
    end
    
    subgraph "Vite Internal Dependencies"
        ESBuild["esbuild"]
        Rollup["rollup"]
        PostCSS["postcss"]
    end
    
    App --> Monaco
    App --> Beautify
    
    Vite --> ESBuild
    Vite --> Rollup  
    Vite --> PostCSS
    
    Types --> Beautify
```

**Sources:** [package-lock.json:536-540](), [package-lock.json:652-698]()

## Build Process

### Development Build

The development build process prioritizes speed and developer experience:

1. **Source Processing**: Vite processes source files with ESBuild for fast transpilation
2. **Hot Module Replacement**: Changes are reflected instantly without full page reload
3. **Development Server**: Serves files directly from memory with source maps

### Production Build

The production build optimizes for performance and deployment:

1. **Code Splitting**: Vite automatically splits code into optimal chunks
2. **Minification**: ESBuild minifies JavaScript and CSS
3. **Asset Optimization**: Static assets are optimized and cache-busted
4. **Base Path Configuration**: `--base=./` ensures relative paths for GitHub Pages deployment

### Build Output Structure

```mermaid
flowchart TD
    subgraph "Build Process"
        Source["Source Files"] 
        ViteBuild["vite build --base=./"]
        DistOutput["dist/ Directory"]
    end
    
    subgraph "Output Files"
        IndexHTML["index.html"]
        JSBundle["assets/*.js"]
        CSSFiles["assets/*.css"] 
        MonacoAssets["monaco-editor assets"]
    end
    
    Source --> ViteBuild
    ViteBuild --> DistOutput
    DistOutput --> IndexHTML
    DistOutput --> JSBundle
    DistOutput --> CSSFiles
    DistOutput --> MonacoAssets
```

**Sources:** [package.json:5]()

## Development Workflow

### Local Development

1. **Install Dependencies**: `npm install` - installs all dependencies from package-lock.json
2. **Start Development Server**: `npm start` - launches Vite dev server
3. **Development**: Make changes to source files with automatic reload
4. **Build Testing**: `npm run build && npm run preview` - test production build locally

### Dependency Management

The project uses `package-lock.json` to ensure reproducible builds across environments:

- **Exact Versions**: Lock file specifies exact versions of all dependencies
- **Dependency Tree**: Complete resolution of transitive dependencies
- **Security**: Integrity hashes for all packages

**Sources:** [package-lock.json:1-1055]()

### Build Performance

Vite's architecture provides several performance benefits:

- **ESBuild**: Fast TypeScript/JavaScript transpilation
- **Native ESM**: Leverages browser native ES modules in development
- **Rollup**: Efficient bundling for production
- **Tree Shaking**: Eliminates unused code from final bundle

**Sources:** [package-lock.json:79-113](), [package-lock.json:618-632]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [package.json](package.json)

</details>



This document covers the automated build and deployment pipeline for the deobfuscator tool, implemented using GitHub Actions and configured to deploy to GitHub Pages. The pipeline handles building the Vite application and deploying the static assets automatically on code changes.

For information about the build configuration and Vite setup, see [Build Configuration](#5.1). For details about project configuration files, see [Project Configuration](#5.3).

## Pipeline Overview

The CI/CD pipeline is implemented as a single GitHub Actions workflow that automatically builds and deploys the application whenever code is pushed to the master branch. The pipeline transforms the source code into a static website that can be served from GitHub Pages.

**CI/CD Pipeline Flow**
```mermaid
flowchart TD
    Push["Push to master branch"] --> Trigger["GitHub Actions Trigger"]
    Trigger --> Checkout["actions/checkout@v2"]
    Checkout --> Install["npm install"]
    Install --> Build["npm run build"]
    Build --> Deploy["JamesIves/github-pages-deploy-action"]
    Deploy --> Pages["GitHub Pages Site"]
    
    subgraph "Build Artifacts"
        Build --> DistFolder["./dist folder"]
        DistFolder --> StaticAssets["HTML, JS, CSS files"]
    end
    
    subgraph "Deployment Target"
        Deploy --> GhPagesBranch["gh-pages branch"]
        GhPagesBranch --> Pages
    end
```

Sources: [.github/workflows/build.yml:1-21](), [package.json:1-17]()

## GitHub Actions Workflow Configuration

The pipeline is defined in a single workflow file that specifies the build environment, triggers, and deployment steps.

**Workflow Structure**
```mermaid
graph TD
    WorkflowFile[".github/workflows/build.yml"] --> Name["name: Build CI"]
    WorkflowFile --> Triggers["on: push branches: [master]"]
    WorkflowFile --> Job["jobs: build"]
    
    Job --> RunsOn["runs-on: ubuntu-latest"]
    Job --> Steps["steps"]
    
    Steps --> Step1["actions/checkout@v2"]
    Steps --> Step2["Install dependencies"]
    Steps --> Step3["Build web"]
    Steps --> Step4["Deploy to gh-pages"]
    
    Step2 --> NpmInstall["npm install"]
    Step3 --> NpmBuild["npm run build"]
    Step4 --> DeployAction["JamesIves/github-pages-deploy-action@4.1.4"]
```

Sources: [.github/workflows/build.yml:1-21]()

### Workflow Triggers

The workflow is configured to run automatically on specific events:

| Trigger | Configuration | Purpose |
|---------|---------------|---------|
| Push to master | `on: push: branches: [ master ]` | Deploys production changes |

Sources: [.github/workflows/build.yml:3-5]()

### Build Job Configuration

The build job runs on `ubuntu-latest` and executes the following steps:

| Step | Action | Command | Purpose |
|------|--------|---------|---------|
| 1 | `actions/checkout@v2` | - | Clone repository |
| 2 | Install dependencies | `npm install` | Install build dependencies |
| 3 | Build web | `npm run build` | Generate production assets |
| 4 | Deploy to gh-pages | Deploy action | Publish to GitHub Pages |

Sources: [.github/workflows/build.yml:8-21]()

## Build Process Integration

The pipeline integrates with the npm build scripts defined in `package.json` to generate the production build.

**Build Script Execution Flow**
```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant NPM as "npm"
    participant Vite as "Vite Build"
    participant Dist as "dist/ folder"
    
    GHA->>NPM: npm install
    NPM->>NPM: Install js-beautify, monaco-editor
    NPM->>NPM: Install vite, @types/js-beautify
    
    GHA->>NPM: npm run build
    NPM->>Vite: vite build --base=./
    Vite->>Vite: Bundle src/index.js, src/tools.js
    Vite->>Vite: Process index.html
    Vite->>Vite: Optimize assets
    Vite->>Dist: Generate static files
```

Sources: [package.json:3-6](), [package.json:8-15]()

### Build Script Configuration

The build process uses the following npm script configuration:

```bash
# Development server
npm run start    # vite serve

# Production build  
npm run build    # vite build --base=./

# Preview build
npm run preview  # vite preview
```

The `--base=./` flag ensures that generated assets use relative paths, which is required for GitHub Pages deployment in a repository subdirectory.

Sources: [package.json:4-6]()

## Deployment Process

The deployment step uses the `JamesIves/github-pages-deploy-action` to publish the built assets to GitHub Pages.

**Deployment Configuration**
```mermaid
graph TD
    DeployAction["JamesIves/github-pages-deploy-action@4.1.4"] --> Config["Deployment Configuration"]
    
    Config --> Branch["branch: gh-pages"]
    Config --> Folder["folder: ./dist"]
    
    Branch --> GhPages["GitHub Pages Branch"]
    Folder --> BuildArtifacts["Built Static Assets"]
    
    GhPages --> LiveSite["Live Website"]
    BuildArtifacts --> LiveSite
```

Sources: [.github/workflows/build.yml:16-20]()

### Deployment Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `branch` | `gh-pages` | Target branch for GitHub Pages |
| `folder` | `./dist` | Source folder containing build artifacts |

The action automatically creates or updates the `gh-pages` branch with the contents of the `./dist` folder generated by the Vite build process.

Sources: [.github/workflows/build.yml:19-20]()

## Pipeline Execution Flow

The complete pipeline execution follows this sequence:

**End-to-End Pipeline Flow**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant Build as "Build Process"
    participant Pages as "GitHub Pages"
    participant User as "End User"
    
    Dev->>Repo: git push origin master
    Repo->>Actions: Trigger workflow
    Actions->>Actions: Checkout code
    Actions->>Build: npm install
    Build->>Build: Install dependencies
    Actions->>Build: npm run build
    Build->>Build: Vite build process
    Build->>Actions: Generate ./dist folder
    Actions->>Pages: Deploy to gh-pages branch
    Pages->>Pages: Update live site
    User->>Pages: Access deobfuscator tool
```

Sources: [.github/workflows/build.yml:1-21](), [package.json:5]()

### Pipeline Status and Monitoring

The pipeline status can be monitored through:

- GitHub Actions tab in the repository
- Build status badges (if configured)
- GitHub Pages deployment status
- Live site availability

Each pipeline run generates logs for debugging build or deployment issues, with detailed output from each step including dependency installation, build process, and deployment actions.

Sources: [.github/workflows/build.yml:1-21]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers the project-level configuration files that control repository behavior, build artifact management, and project metadata for the JavaScript deobfuscator tool. These configuration files establish the foundation for version control, GitHub integration, and project maintenance workflows.

For information about build system configuration and dependencies, see [Build Configuration](#5.1). For CI/CD workflow configuration, see [CI/CD Pipeline](#5.2).

## Git Configuration

The project uses Git for version control with specific ignore patterns to exclude generated files and dependencies from the repository.

### Ignore Patterns

The `.gitignore` file defines which files and directories should be excluded from version control:

| Pattern | Purpose | Description |
|---------|---------|-------------|
| `dist` | Build artifacts | Generated distribution files from Vite build process |
| `node_modules` | Dependencies | Installed npm packages and their dependencies |

Sources: [.gitignore:1-2]()

### Configuration File Structure

```mermaid
graph TB
    subgraph "Git Configuration"
        GitIgnore[".gitignore"]
        GitIgnore --> DistPattern["dist<br/>Build Artifacts"]
        GitIgnore --> NodePattern["node_modules<br/>npm Dependencies"]
    end
    
    subgraph "Generated Content"
        ViteBuild["vite build"]
        NpmInstall["npm install"]
        ViteBuild --> DistDir["dist/"]
        NpmInstall --> NodeDir["node_modules/"]
    end
    
    DistPattern -.-> DistDir
    NodePattern -.-> NodeDir
    
    subgraph "Version Control"
        Repository["Git Repository"]
        Repository --> TrackedFiles["Tracked Files<br/>Source Code Only"]
    end
    
    GitIgnore --> Repository
```

Sources: [.gitignore:1-2]()

## GitHub Configuration

The project includes GitHub-specific configuration files that enable platform features and community engagement.

### Sponsorship Configuration

GitHub Sponsors integration is configured through the `FUNDING.yml` file, which enables financial support for the project maintainer.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `github` | `willnode` | GitHub Sponsors username for project maintainer |

Sources: [.github/FUNDING.yml:1]()

### GitHub Integration Workflow

```mermaid
flowchart LR
    subgraph "Repository Setup"
        FundingYml[".github/FUNDING.yml"]
        FundingYml --> GitHubUser["github: willnode"]
    end
    
    subgraph "GitHub Features"
        Sponsors["GitHub Sponsors"]
        RepoSettings["Repository Settings"]
        GitHubUser --> Sponsors
        GitHubUser --> RepoSettings
    end
    
    subgraph "User Interface"
        SponsorButton["Sponsor Button"]
        RepoPage["Repository Page"]
        Sponsors --> SponsorButton
        SponsorButton --> RepoPage
    end
    
    subgraph "Funding Support"
        Donations["Financial Support"]
        ProjectMaintenance["Project Maintenance"]
        SponsorButton --> Donations
        Donations --> ProjectMaintenance
    end
```

Sources: [.github/FUNDING.yml:1]()

## Configuration Overview

The project uses a minimal configuration approach with only essential configuration files for core functionality.

### Configuration File Hierarchy

```mermaid
graph TD
    subgraph "Project Root"
        ProjectRoot["/"]
        ProjectRoot --> GitIgnore[".gitignore<br/>Version Control Exclusions"]
        ProjectRoot --> GitHubDir[".github/"]
    end
    
    subgraph "GitHub Directory"
        GitHubDir --> FundingYml["FUNDING.yml<br/>Sponsorship Config"]
    end
    
    subgraph "Configuration Purposes"
        GitIgnore --> VCS["Version Control<br/>Management"]
        FundingYml --> Community["Community<br/>Support"]
    end
    
    subgraph "Target Systems"
        VCS --> Git["Git Repository"]
        Community --> GitHub["GitHub Platform"]
    end
```

Sources: [.gitignore:1-2](), [.github/FUNDING.yml:1]()

### Configuration File Summary

| File Path | Purpose | Key Settings |
|-----------|---------|--------------|
| `.gitignore` | Version control exclusions | `dist`, `node_modules` |
| `.github/FUNDING.yml` | GitHub Sponsors integration | `github: willnode` |

The project maintains a lean configuration structure, focusing on essential repository management and community engagement features while avoiding unnecessary complexity in project setup.

Sources: [.gitignore:1-2](), [.github/FUNDING.yml:1]()