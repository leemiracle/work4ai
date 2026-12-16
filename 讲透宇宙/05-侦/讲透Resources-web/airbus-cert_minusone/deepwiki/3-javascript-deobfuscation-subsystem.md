<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 3 JavaScript Deobfuscation Subsystem · fetched 2026-11-16 -->

# JavaScript Deobfuscation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/backend.rs](core/src/js/backend.rs)
- [core/src/js/mod.rs](core/src/js/mod.rs)

</details>



The JavaScript Deobfuscation Subsystem (`core/src/js`) provides a comprehensive environment for parsing, type-inferring, reducing, and reconstructing obfuscated JavaScript payloads [core/src/js/mod.rs:1-34](). It bridges abstract syntax trees (ASTs) generated via tree-sitter with concrete execution semantics, allowing the engine to resolve complex expressions, decode strings, unroll loops, and evaluate arbitrary primitive operations statically.

For details, see the child pages:
- [JavaScript Value Model and Rule Set](#3.1)
- [JavaScript Backend Pipelines](#3.2)
- [Primitive Evaluation Rules](#3.3)
- [Composite Data Structures](#3.4)
- [Control Flow, Variables and Functions](#3.5)
- [Encoding, Buffers and Regex Support](#3.6)
- [JavaScript Linter, Printer and Utilities](#3.7)

---

## Subsystem Architecture and Pipeline Flow

The JavaScript pipeline coordinates pre-processing transforms, iterative rule application through the core engine, and post-processing linting/formatting. 

```mermaid
graph TD
    subgraph "Frontend Entry"
        Src["RawJSString"]
    end
    
    subgraph "Preprocessing Pipeline"
        Rem["JavaScriptBackend::remove_extra_traced"]
        RemExtra["remove_javascript_extra"]
        Inline["InlineIife"]
        Aug["ExpandAugmentedAssignment"]
        Seq["ReduceSequenceExpression"]
        San["SanitizeVarNames"]
    end
    
    subgraph "Reduction Engine"
        TreeB["build_javascript_tree_for_storage"]
        RuleSet["JavaScriptDefaultRuleSet"]
        Strategy["JavaScriptStrategy"]
    end
    
    subgraph "Post-Processing Pipeline"
        Lint["JavaScriptBackend::lint_traced"]
        Clean["RemoveUnused / linter.rs"]
        Print["printer.rs (PrinterMode)"]
    end

    Src --> Rem
    Rem --> RemExtra --> Inline --> Aug --> Seq --> San --> TreeB
    TreeB --> RuleSet --> Strategy --> Lint
    Lint --> Clean --> Print
```
**Diagram 1:** *Bridge from Natural Language Deobfuscation concepts to Code Entities (`JavaScriptBackend`, `remove_javascript_extra`, `InlineIife`, `JavaScriptDefaultRuleSet`).*

Sources: [core/src/js/backend.rs:1-165](), [core/src/js/mod.rs:204-228]()

---

## 3.1 JavaScript Value Model and Rule Set

The subsystem defines a rich dynamic type representation via the `JavaScript` enum and primitive `Value` container [core/src/js/mod.rs:67-111](). This models numbers, strings, booleans, bigints, arrays, objects, regexes, first-class functions, buffers, bytes, iterators, and loop results. Equality semantics are implemented through custom equality functions `js_eq` [core/src/js/mod.rs:113-192]().

Rule sets are assembled using the macro `impl_javascript_ruleset!`, combining primitive reducers, arithmetic evaluators, control flow handlers, and pattern matchers into a unified `JavaScriptDefaultRuleSet` [core/src/js/mod.rs:204-228]().

For details, see [JavaScript Value Model and Rule Set](#3.1).

```mermaid
graph TD
    subgraph "Value Hierarchy"
        JS["JavaScript Enum"]
        Raw["Raw(Value)"]
        Arr["Array(Vec<JavaScript>)"]
        Obj["Object { map: IndexMap, to_string_override }"]
        Val["Value::Num / Str / Bool / BigInt"]
    end
    
    JS --> Raw --> Val
    JS --> Arr
    JS --> Obj
```
**Diagram 2:** *JavaScript Type Hierarchy (`JavaScript`, `Value`, `IndexMap`).*

Sources: [core/src/js/mod.rs:67-111]()

---

## 3.2 JavaScript Backend Pipelines

The `JavaScriptBackend` orchestrates pre-processing transformations, reduction passes, and post-processing steps [core/src/js/backend.rs:1-60](). The pipeline sequence removes comments, flattens IIFEs, expands augmented assignments, sanitizes variable names, and executes dead-code elimination [core/src/js/backend.rs:65-191](). Traced variants and steppers record intermediate states for UI visualization.

For details, see [JavaScript Backend Pipelines](#3.2).

Sources: [core/src/js/backend.rs:1-191]()

---

## 3.3 Primitive Evaluation Rules

Primitive values and basic operations are reduced via specialized modules handling arithmetic, strings, math builtins, booleans, comparisons, and special types (`undefined`, `NaN`, `null`).

For details, see [Primitive Evaluation Rules](#3.3).

### 3.3.1 Numbers and Arithmetic
Integer and floating-point reductions handle decimal, hex, octal, and binary formats, along with `parseInt`, `BigInt`, and `parseFloat` coercions [core/src/js/integer.rs](). Operators include unary signs, additions, multiplications, divisions, bitwise shifts, and bitwise logic adhering to `to_int32` semantics.

Sources: [core/src/js/mod.rs:230-240](), [core/src/js/integer.rs]()

### 3.3.2 Strings and Templates
String evaluations handle literal concatenation, escaping/unescaping, template strings, `fromCharCode`, and JSFuck constructor patterns [core/src/js/string.rs]().

Sources: [core/src/js/mod.rs:233](), [core/src/js/string.rs]()

### 3.3.3 Math Builtins
Mathematical functions are dispatched through a centralized handler table supporting precision helpers like `sumPrecise` and `two_sum` algorithms [core/src/js/math.rs]().

Sources: [core/src/js/math.rs]()

### 3.3.4 Booleans, Comparisons and Special Values
Conditionals, strict/loose comparators, `typeof` operators, and special values are managed through dedicated rule modules [core/src/js/bool.rs](), [core/src/js/comparator.rs](), [core/src/js/r#typeof.rs](), [core/src/js/specials.rs](), and ternary folding [core/src/js/ternary.rs]().

Sources: [core/src/js/bool.rs](), [core/src/js/comparator.rs](), [core/src/js/ternary.rs]()

---

## 3.4 Composite Data Structures

Composite data structures represent complex JavaScript entities such as vectors, dictionaries, iterators, and ambient global objects.

For details, see [Composite Data Structures](#3.4).

### 3.4.1 Arrays
Arrays support literal parsing, built-in methods (such as `concat`, `slice`, `map`, `filter`), flattening, and complex JSFuck array coercion patterns [core/src/js/array.rs]().

Sources: [core/src/js/array.rs]()

### 3.4.2 Objects, Objectify and Iterators
Field resolution and object synthesis (`objectify.rs`) convert dynamic member lookups into static properties [core/src/js/objects/object.rs](). Iterators and global object definitions track runtime state across scopes [core/src/js/iterator.rs](), [core/src/js/globals.rs]().

Sources: [core/src/js/objects/object.rs](), [core/src/js/iterator.rs](), [core/src/js/globals.rs]()

---

## 3.5 Control Flow, Variables and Functions

Control flow deobfuscation manages variable propagation, loop unrolling, branch predictability, and function invocation resolution.

For details, see [Control Flow, Variables and Functions](#3.5).

### 3.5.1 Variable Propagation and Loop Simulation
Variable tracking handles scope entry and exit, forwarding values across statements [core/src/js/var.rs](). Loops (`for`, `while`) and array iterator pipelines (`map`, `filter`) are simulated to eliminate dead code and resolve loop invariants [core/src/js/r#loop.rs](), along with `switch` statement reductions [core/src/js/r#switch.rs]().

Sources: [core/src/js/var.rs](), [core/src/js/r#loop.rs](), [core/src/js/r#switch.rs]()

### 3.5.2 Function Calls, eval and Sub-programs
Function resolutions are tiered based on function shapes (`FunctionShape`) and invocation contexts [core/src/js/functions/fncall.rs](), [core/src/js/functions/function.rs](). Depth guards prevent runaway recursion, and sub-program pipelines execute isolated evaluation contexts (`subprogram.rs`) [core/src/js/subprogram.rs]().

Sources: [core/src/js/subprogram.rs](), [core/src/js/functions/fncall.rs]()

---

## 3.6 Encoding, Buffers and Regex Support

Deobfuscation often encounters encoded payloads, Base64 strings, and regex obfuscation.

For details, see [Encoding, Buffers and Regex Support](#3.6).

The subsystem includes encoders/decoders for `atob` and `btoa` [core/src/js/b64.rs](), generic encode/decode builtins [core/src/js/encode_decode.rs](), Node.js `Buffer` emulation [core/src/js/node/buffer.rs](), type converters [core/src/js/converter.rs](), regular expression parsing [core/src/js/regex.rs](), and specialized JSFuck decoding helper utilities [core/src/js/jsfuck.rs]().

Sources: [core/src/js/b64.rs](), [core/src/js/jsfuck.rs](), [core/src/js/regex.rs]()

---

## 3.7 JavaScript Linter, Printer and Utilities

Finalized source code reconstruction relies on formatters, linters, and step-tracing utilities.

For details, see [JavaScript Linter, Printer and Utilities](#3.7).

The linter (`linter.rs`) reconstructs clean AST outputs [core/src/js/linter.rs](), the printer (`printer.rs`) handles formatting modes [core/src/js/printer.rs](), and utility modules support trace integration and step recording (`step.rs`, `trace.rs`) [core/src/js/step.rs](), [core/src/js/trace.rs]().

Sources: [core/src/js/linter.rs](), [core/src/js/printer.rs](), [core/src/js/trace.rs]()

---

