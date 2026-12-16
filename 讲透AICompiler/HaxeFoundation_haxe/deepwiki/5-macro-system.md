<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 5 Macro System · fetched 2026-11-17 -->

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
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
- [std/haxe/display/Position.hx](std/haxe/display/Position.hx)
- [std/haxe/macro/Compiler.hx](std/haxe/macro/Compiler.hx)
- [std/haxe/macro/ComplexTypeTools.hx](std/haxe/macro/ComplexTypeTools.hx)
- [std/haxe/macro/Context.hx](std/haxe/macro/Context.hx)
- [std/haxe/macro/MacroStringTools.hx](std/haxe/macro/MacroStringTools.hx)
- [std/haxe/macro/PositionTools.hx](std/haxe/macro/PositionTools.hx)
- [std/haxe/macro/Tools.hx](std/haxe/macro/Tools.hx)
- [std/haxe/macro/Type.hx](std/haxe/macro/Type.hx)
- [std/haxe/macro/TypeTools.hx](std/haxe/macro/TypeTools.hx)
- [std/haxe/macro/TypedExprTools.hx](std/haxe/macro/TypedExprTools.hx)
- [tests/unit/src/unit/issues/Issue9928.hx](tests/unit/src/unit/issues/Issue9928.hx)

</details>



The Haxe Macro System is a powerful metaprogramming facility that allows code generation and manipulation at compile-time. This page documents the internal architecture and components of the macro evaluation system, which enables the execution of Haxe code during compilation.

## Macro System Architecture

The macro system is integrated into the Haxe compiler's typing phase. This execution environment is implemented as an interpreter (the `eval` VM) that executes Haxe code with access to compiler internals through a specialized API. The `MacroContext` module serves as the primary bridge, linking the `eval` interpreter to the compiler's `Typer`.

### Macro Interaction Model

The following diagram illustrates how macro-related OCaml modules interact with the Haxe-side API definitions.

```mermaid
flowchart TD
    subgraph "Haxe Macro API [std/haxe/macro/]"
        HX_Context["Context.hx [Context]"]
        HX_Compiler["Compiler.hx [Compiler]"]
        HX_Type["Type.hx [Type]"]
    end

    subgraph "Compiler Macro Bridge [src/typing/]"
        ML_MacroContext["macroContext.ml [MacroContext]"]
        ML_MacroApi["macroApi.ml [MacroApi]"]
    end

    subgraph "Evaluation Engine [src/macro/eval/]"
        ML_Eval["eval.ml [Eval]"]
        ML_EvalJit["evalJit.ml [EvalJit]"]
        ML_EvalValue["evalValue.ml [EvalValue]"]
    end

    HX_Context -- "calls" --> ML_MacroContext
    ML_MacroContext -- "implements" --> ML_MacroApi
    ML_MacroContext -- "uses" --> ML_Eval
    ML_Eval -- "compiles via" --> ML_EvalJit
    ML_EvalJit -- "produces" --> ML_EvalValue
    ML_MacroApi -- "accesses" --> HX_Type
```

Sources:
- [src/typing/macroContext.ml:28-34]()
- [src/macro/macroApi.ml:23-75]()
- [std/haxe/macro/Context.hx:50-103]()
- [src/context/typecore.ml:125-132]()

## Evaluation

The `eval` interpreter is the heart of the macro system. It uses a JIT (Just-In-Time) pipeline to transform Haxe Typed AST into executable OCaml functions. It manages a sophisticated threading model and a dedicated debugger.

*   **JIT Pipeline**: Translates `TExpr` (Typed Expressions) into executable environments. The entry point for this transformation is often managed through `InterpImpl` (aliased to `Eval`) [src/typing/macroContext.ml:28-32]().
*   **Value Representation**: Uses a specialized value system to represent Haxe types at runtime, ensuring safety when decoding Haxe values back into compiler-internal types [src/typing/macroContext.ml:42-58]().
*   **Execution Hooks**: Macros can hook into various compiler stages such as `after_init_macros`, `after_typing`, and `on_generate` [src/macro/macroApi.ml:32-34]().

For details, see [Evaluation](#5.1).

Sources:
- [src/typing/macroContext.ml:28-58]()
- [src/macro/macroApi.ml:23-43]()
- [src/context/typecore.ml:125-132]()

## Macro API

The Macro API provides the bridge between the interpreted Haxe code and the OCaml compiler internals. It is primarily exposed through the `haxe.macro` package.

*   **Context**: `haxe.macro.Context` is the primary entry point for querying the compiler, reporting errors, and resolving types [std/haxe/macro/Context.hx:50-58](). It loads functions from the compiler using a `load` mechanism [std/haxe/macro/Context.hx:57]().
*   **Compiler**: `haxe.macro.Compiler` provides configuration-level access, such as defining compiler flags via `define` or adding class paths via `addClassPath` [std/haxe/macro/Compiler.hx:67-80]().
*   **Type/Expr**: Macros manipulate code using the `Expr` (untyped AST) and `Type` (typed AST) structures. The `MacroApi` module defines the `compiler_api` record which includes methods for `type_expr`, `resolve_type`, and `define_module` [src/macro/macroApi.ml:23-54]().

For details, see [API](#5.2).

Sources:
- [std/haxe/macro/Context.hx:50-111]()
- [std/haxe/macro/Compiler.hx:32-80]()
- [src/macro/macroApi.ml:23-75]()

## Coroutines

Haxe supports a compile-time coroutine transformation system. While distinct from the macro interpreter, it is integrated into the typing and transformation pipeline.

*   **Transformation**: The compiler checks for coroutine contexts during field initialization [src/typing/typeloadFields.ml:129-132]().
*   **Configuration**: Coroutine behavior is controlled via metadata, retrieved through `CoroConfig.get_coroutine_config` [src/typing/typeloadFields.ml:130]().
*   **Context**: The `typer_globals` structure maintains a `continuation_api` for managing the state machine generation [src/context/typecore.ml:124]().

For details, see [Coroutines](#5.3).

Sources:
- [src/typing/typeloadFields.ml:129-132]()
- [src/context/typecore.ml:124-124]()

## Macro Execution Flow

This diagram bridges the natural language concept of "Macro Execution" to the code entities that handle the transition from Haxe code to the compiler's internal `Typer`.

```mermaid
sequenceDiagram
    participant HX as "Haxe Source (@:build/@:genericBuild)"
    participant TM as "TyperManager [typecore.ml]"
    participant MC as "MacroContext [macroContext.ml]"
    participant API as "MacroApiImpl [macroContext.ml]"
    participant EV as "Eval/Interp [eval.ml]"

    HX->>TM: Trigger Macro
    TM->>MC: do_macro / do_load_macro
    MC->>API: setup compiler_api
    MC->>EV: call macro function
    EV->>API: get_type / type_expr
    API->>TM: Typer.type_expr
    TM-->>API: TExpr
    API-->>EV: encode_expr(TExpr)
    EV-->>MC: return Result
    MC-->>TM: decode_expr(Result)
```

Sources:
- [src/context/typecore.ml:125-127]()
- [src/typing/macroContext.ml:31-34]()
- [src/typing/macroContext.ml:98-114]()

## Summary Table: Core Macro Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `compiler_api` | [src/macro/macroApi.ml:23]() | Record defining all functions available to the Haxe macro engine. |
| `MacroApiImpl` | [src/typing/macroContext.ml:31]() | Functor application that provides the concrete OCaml implementation of the API. |
| `do_macro` | [src/context/typecore.ml:125]() | Hook in `typer_globals` called by the typer to execute an expression macro. |
| `Context` | [std/haxe/macro/Context.hx:50]() | Haxe-side class that users call; uses `load()` to access `compiler_api`. |
| `typer_expr` | [src/context/typecore.ml:136]() | Contextual state including `macro_depth` to prevent infinite macro recursion. |

Sources:
- [src/macro/macroApi.ml:23-75]()
- [src/typing/macroContext.ml:31-34]()
- [src/context/typecore.ml:125-147]()
- [std/haxe/macro/Context.hx:50-60]()

---

