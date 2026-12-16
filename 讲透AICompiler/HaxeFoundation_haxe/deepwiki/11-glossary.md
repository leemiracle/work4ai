<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/CHANGES.txt](extra/CHANGES.txt)
- [src-json/define.json](src-json/define.json)
- [src/codegen/dump.ml](src/codegen/dump.ml)
- [src/compiler/args.ml](src/compiler/args.ml)
- [src/compiler/compiler.ml](src/compiler/compiler.ml)
- [src/compiler/generate.ml](src/compiler/generate.ml)
- [src/compiler/haxe.ml](src/compiler/haxe.ml)
- [src/compiler/server/server.ml](src/compiler/server/server.ml)
- [src/compiler/server/serverCompilationContext.ml](src/compiler/server/serverCompilationContext.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/common.ml](src/context/common.ml)
- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/context/parallel.ml](src/context/parallel.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/define.ml](src/core/define.ml)
- [src/core/globals.ml](src/core/globals.ml)
- [src/core/meta.ml](src/core/meta.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/generators/gctx.ml](src/generators/gctx.ml)
- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genphp7.ml](src/generators/genphp7.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [src/macro/eval/evalContext.ml](src/macro/eval/evalContext.ml)
- [src/macro/eval/evalDebug.ml](src/macro/eval/evalDebug.ml)
- [src/macro/eval/evalDebugMisc.ml](src/macro/eval/evalDebugMisc.ml)
- [src/macro/eval/evalDebugSocket.ml](src/macro/eval/evalDebugSocket.ml)
- [src/macro/eval/evalDecode.ml](src/macro/eval/evalDecode.ml)
- [src/macro/eval/evalEmitter.ml](src/macro/eval/evalEmitter.ml)
- [src/macro/eval/evalEncode.ml](src/macro/eval/evalEncode.ml)
- [src/macro/eval/evalExceptions.ml](src/macro/eval/evalExceptions.ml)
- [src/macro/eval/evalHash.ml](src/macro/eval/evalHash.ml)
- [src/macro/eval/evalJit.ml](src/macro/eval/evalJit.ml)
- [src/macro/eval/evalMain.ml](src/macro/eval/evalMain.ml)
- [src/macro/eval/evalMisc.ml](src/macro/eval/evalMisc.ml)
- [src/macro/eval/evalPrinting.ml](src/macro/eval/evalPrinting.ml)
- [src/macro/eval/evalPrototype.ml](src/macro/eval/evalPrototype.ml)
- [src/macro/eval/evalStdLib.ml](src/macro/eval/evalStdLib.ml)
- [src/macro/eval/evalString.ml](src/macro/eval/evalString.ml)
- [src/macro/eval/evalValue.ml](src/macro/eval/evalValue.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [src/prebuild.ml](src/prebuild.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [std/eval/vm/Context.hx](std/eval/vm/Context.hx)
- [std/haxe/display/Display.hx](std/haxe/display/Display.hx)
- [std/js/Syntax.hx](std/js/Syntax.hx)
- [std/php/Generator.hx](std/php/Generator.hx)
- [std/php/Syntax.hx](std/php/Syntax.hx)
- [std/php/Syntax.macro.hx](std/php/Syntax.macro.hx)
- [tests/display/src/cases/Issue8712.hx](tests/display/src/cases/Issue8712.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/TestPhp.hx](tests/unit/src/unit/TestPhp.hx)
- [tests/unit/src/unit/TestSyntaxModule.hx](tests/unit/src/unit/TestSyntaxModule.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)
- [tests/unit/src/unit/issues/Issue7590.hx](tests/unit/src/unit/issues/Issue7590.hx)
- [tests/unit/src/unit/issues/Issue8053.hx](tests/unit/src/unit/issues/Issue8053.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used throughout the Haxe compiler implementation.

## Core Compiler Concepts

### Common.context (`com`)
The central state object for a compilation task. It stores compiler configuration, defines, the module cache, and references to the standard library. In macro contexts, a separate `macro_com` is often used.
*   **Implementation**: `Common.context` class in [src/context/common.ml:223-335]().
*   **Key Fields**: `com.types` (list of typed modules), `com.defines` (active compiler flags), and `com.callbacks` (hooks for various compilation stages defined in `compiler_callbacks` [src/context/common.ml:55-106]()).
*   **Compiler Stages**: Tracked via `compiler_stage` enum (e.g., `CTypingDone`, `CGenerationStart`) [src/context/common.ml:128-144]().

### Typer Context (`ctx`)
The ephemeral state used during the typing phase. It tracks local variables, the current class/field being typed, and the unification stack.
*   **Implementation**: `Typecore.typer` record in [src/context/typecore.ml:191-236]().
*   **Key Functions**: `type_ident_raise` in [src/typing/typer.ml:204-225]() is a primary entry point for resolving identifiers into typed expressions.

### Module and Module Type
A **Module** corresponds to a single `.hx` file. A module contains one or more **Module Types** (Classes, Enums, Typedefs, or Abstracts).
*   **Data Structures**: `module_def` and `module_type` in [src/core/tType.ml:231-275]().
*   **Lookup**: Managed by `module_lut`, which maps paths to module definitions and handles redefinition checks [src/context/common.ml:167-206]().

**Sources**: [src/context/common.ml:55-206](), [src/context/typecore.ml:191-236](), [src/typing/typer.ml:204-225]().

---

## Type System Jargon

### Monomorph (`TMono`)
A type variable that represents a type not yet known. During type inference, monomorphs are "bound" to concrete types via unification.
*   **Implementation**: `TMono` variant of `t` in [src/core/tType.ml:128-131]().
*   **Binding**: Handled in `Monomorph.bind` in [src/core/tType.ml:450-470]().
*   **Spawning**: New monomorphs are created using `spawn_monomorph` in [src/typing/typer.ml:45-46]().

### Unification
The process of checking if two types are compatible or making them compatible by binding monomorphs.
*   **Logic**: Primarily located in [src/core/tUnification.ml:150-500]().
*   **Operators**: `unify_min` is used to find a common supertype for a list of expressions [src/typing/typer.ml:152-158]().

### Follow
The act of stripping away type aliases (`TType`) and resolving monomorphs to see the underlying "real" type.
*   **Implementation**: `follow` function in [src/core/tType.ml:380-405]().

### Abstract Cast
The mechanism by which `abstract` types define implicit conversions to/from other types using `@:to` and `@:from` methods.
*   **Implementation**: [src/context/abstractCast.ml:10-150]().

**Sources**: [src/core/tType.ml:128-470](), [src/typing/typer.ml:45-158]().

---

## Macro & Evaluation System

### Eval (The Interpreter)
The modern OCaml-based interpreter used for running macros and the `eval` target. It uses a JIT-like approach to transform typed expressions into bytecode.
*   **Implementation**: [src/macro/eval/evalMain.ml:1-100]() and [src/macro/eval/evalJit.ml:1-200]().
*   **Value Representation**: `value` type in [src/macro/eval/evalValue.ml:30-100]().

### Encoding / Decoding
The process of converting between Haxe-space values (used by macros) and OCaml-space compiler entities (like `t` or `texpr`).
*   **Logic**: `EvalEncode` [src/macro/eval/evalEncode.ml:1-100]() and `EvalDecode` [src/macro/eval/evalDecode.ml:1-100]().
*   **Safety**: `safe_decode` handles runtime exceptions during value conversion [src/typing/macroContext.ml:42-58]().

**Sources**: [src/typing/macroContext.ml:42-58](), [src/macro/eval/evalValue.ml:30-100]().

---

## Code Generation Terms

### Physical Field
A field that actually exists at runtime in the target language. Some Haxe fields (like those in interfaces or certain abstracts) are not "physical".
*   **Check**: `is_physical_field` in [src/core/tType.ml:560-580]().
*   **Context**: Used in generators like `genhl` to determine if a field requires a slot [src/generators/genhl.ml:156-158]().

### DCE (Dead Code Elimination)
The process of removing unused types and fields. It operates by "marking" used entities starting from the `main` method.
*   **Implementation**: [src/optimization/dce.ml:1-300]().

**Sources**: [src/core/tType.ml:560-580](), [src/generators/genhl.ml:156-158]().

---

## Data Flow Diagrams

### From Source to Typed IR
This diagram maps the natural language steps of "Loading a Type" to the specific OCaml modules and functions responsible for them.

Title: Type Loading Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Code (.hx)"]
        B["Resolution"]
        C["Structure Building"]
        D["Field Typing"]
    end

    subgraph "Code Entity Space"
        E["Parser::parse_module"]
        F["Typeload::load_module"]
        G["TypeloadModule::create_module_types"]
        H["TypeloadFields::type_class_field"]
    end

    A --> E
    E --> F
    F --> B
    B --> G
    G --> C
    C --> H
    H --> D
```
**Sources**: [src/typing/typeload.ml:173-182](), [src/typing/typeloadModule.ml:62-100](), [src/typing/typeloadFields.ml:174-210]().

### Macro Execution Pipeline
Mapping the macro call process to the `Eval` interpreter entities.

Title: Macro Execution Bridge
```mermaid
graph LR
    subgraph "Macro Request"
        M1["@:autoBuild"]
        M2["Context.typeExpr()"]
    end

    subgraph "Eval Interpreter"
        E1["MacroContext::typing_timer"]
        E2["EvalJit::compile"]
        E3["EvalMain::run"]
        E4["EvalEncode::encode_expr"]
    end

    M1 --> E1
    E1 --> E2
    E2 --> E3
    M2 --> E4
    E4 --> E3
```
**Sources**: [src/typing/macroContext.ml:64-97](), [src/macro/eval/evalMain.ml:28-50](), [src/macro/eval/evalJit.ml:50-120]().

---

## Common Abbreviations

| Abbreviation | Full Name | Description | Pointer |
| :--- | :--- | :--- | :--- |
| **AST** | Abstract Syntax Tree | The raw tree produced by the parser. | [src/syntax/ast.ml]() |
| **T-AST / IR** | Typed AST | The tree after type checking and inference. | [src/core/tType.ml]() |
| **DCE** | Dead Code Elimination | Removal of unreachable code. | [src/optimization/dce.ml]() |
| **JIT** | Just-In-Time | Refers to the `eval` interpreter's execution mode. | [src/macro/eval/evalJit.ml]() |
| **HXB** | Haxe Binary | Binary serialization format for modules/caching. | [src/context/common.ml:207-212]() |

**Sources**: [src/syntax/ast.ml:1-50](), [src/core/tType.ml:1-100](), [src/optimization/dce.ml:1-50](), [src/macro/eval/evalJit.ml:1-30](), [src/context/common.ml:207-212]().