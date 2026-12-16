<!-- source: DeepWiki mcp.deepwiki.com · repo willnode/deobfuscator · page 3 User Guide · fetched 2026-11-16 -->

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

