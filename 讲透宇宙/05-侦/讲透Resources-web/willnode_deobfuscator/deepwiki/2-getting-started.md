<!-- source: DeepWiki mcp.deepwiki.com · repo willnode/deobfuscator · page 2 Getting Started · fetched 2026-11-16 -->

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

