<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 2 Type System · fetched 2026-11-17 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.ml](src/codegen/codegen.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/abstract.ml](src/core/abstract.ml)
- [src/core/error.ml](src/core/error.ml)
- [src/core/tFunctions.ml](src/core/tFunctions.ml)
- [src/core/tPrinting.ml](src/core/tPrinting.ml)
- [src/core/tType.ml](src/core/tType.ml)
- [src/core/tUnification.ml](src/core/tUnification.ml)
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
- [src/typing/tanon_identification.ml](src/typing/tanon_identification.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [tests/unit/src/unit/issues/Issue9577.hx](tests/unit/src/unit/issues/Issue9577.hx)

</details>



The Haxe type system is the central component of the compiler, responsible for ensuring type safety through static type checking, performing bidirectional type inference, and managing the representation of Haxe types during the compilation pipeline.

## Core Type System Architecture

The type system processes the untyped Abstract Syntax Tree (AST) produced by the parser and transforms it into a Typed AST. This process involves type loading, resolution of identifiers, and strict validation of language rules.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserCode["Haxe Source Code"]
        Inferred["Implicit Types"]
        Checked["Type Safety"]
    end

    subgraph "Code Entity Space"
        Parser["Parser (src/parsing)"]
        Typer["typer.ml (Main Entry)"]
        TExpr["texpr.ml (Typed AST)"]
        TType["tType.ml (Internal Types)"]
        TypeCore["typecore.ml (Context)"]
        
        Parser -->|"Ast.expr"| Typer
        Typer -->|"type_expr"| TypeCore
        TypeCore -->|"T.t"| TType
        Typer -->|"T.texpr"| TExpr
    end

    UserCode -.-> Parser
    Inferred -.-> Typer
    Checked -.-> TypeCore
```
Sources: [src/typing/typer.ml:143-165](), [src/context/typecore.ml:129-168](), [src/core/tType.ml:4-73]()

## Type Representation

Haxe types are internally represented as a variant type `t` in the `Type` module. This structure allows the compiler to handle various Haxe constructs like classes, enums, abstracts, and anonymous structures uniformly.

### Internal Type Structure
The following table maps Haxe language constructs to their internal compiler representations defined in `src/core/tType.ml`:

| Haxe Construct | Internal Type (`Type.t`) | Description |
|--------------|-------------------------|-------------|
| `class`, `interface` | `TInst(tclass, params)` | Class instances and interfaces. |
| `enum` | `TEnum(tenum, params)` | Enum instances. |
| `abstract` | `TAbstract(tabstract, params)` | Abstract types (e.g., `Int`, `Float`). |
| `typedef` | `TType(tdef, params)` | Type aliases. |
| `{ field: T }` | `TAnon(anon)` | Anonymous structures. |
| `T1 -> T2` | `TFun(args, ret)` | Function types. |
| `Dynamic` | `TDynamic(t)` | Dynamic types. |
| Unknown/Inferred | `TMono(tmono)` | Type variables used during inference. |

Sources: [src/core/tType.ml:75-135](), [src/typing/typer.ml:38-72]()

## The Typing Context

The `typer` record (often referred to as `ctx`) is the primary state container during the typing phase. It is divided into sub-contexts that track different scopes:

*   **`typer_module` (`ctx.m`)**: Tracks imports, usings, and the current module being typed [src/context/typecore.ml:54-62]().
*   **`typer_class` (`ctx.c`)**: Tracks the current class and the type of `this` [src/context/typecore.ml:64-68]().
*   **`typer_field` (`ctx.f`)**: Tracks local variables and field-level metadata [src/context/typecore.ml:149-157]().
*   **`typer_expr` (`ctx.e`)**: Tracks expression-specific state like the expected return type and loop nesting [src/context/typecore.ml:136-147]().

```mermaid
classDiagram
    class typer {
        +com: context
        +t: basic_types
        +g: typer_globals
        +m: typer_module
        +c: typer_class
        +f: typer_field
        +e: typer_expr
    }
    typer *-- typer_module
    typer *-- typer_class
    typer *-- typer_field
    typer *-- typer_expr
    
    class typer_field {
        +curfield: tclass_field
        +locals: (string, tvar) PMap.t
        +untyped: bool
    }
```
Sources: [src/context/typecore.ml:159-174](), [src/context/typecore.ml:149-157]()

## Major Subsystems

The type system is composed of several specialized subsystems that interact to validate code.

### Type Checking
The type checker validates that expressions match their expected types and that class/interface hierarchies are correct. It handles field access resolution via `field_access` [src/typing/fields.ml:108-164]() and ensures visibility rules (public/private) are respected through `check_field_access` [src/typing/typeload.ml:38-79]().
For details, see [Type Checking](#2.1).
Sources: [src/typing/fields.ml:108-164](), [src/typing/typeload.ml:38-79]()

### Type Inference
Haxe uses a constraint-based inference system. When a type is not explicitly provided, the compiler creates a `TMono` (monomorph) via `spawn_monomorph` [src/typing/typer.ml:45-46](). As the expression is typed, constraints are added to this monomorph until it is bound to a concrete type. The `Monomorph` module handles the classification and checking of these constraints [src/core/tUnification.ml:133-232]().
For details, see [Type Inference](#2.2).
Sources: [src/core/tUnification.ml:133-232](), [src/typing/typer.ml:45-46]()

### Type Unification
Unification is the core algorithm used to determine if two types are compatible. It is managed through a `unification_context` [src/core/tUnification.ml:52-71]() which defines flags for transitive casts, abstract casts, and structural subtyping. The system uses a recursive stack to prevent infinite loops during complex unifications [src/core/tUnification.ml:90-109]().
For details, see [Type Unification](#2.3).
Sources: [src/core/tUnification.ml:52-71](), [src/core/tUnification.ml:90-109]()

## Interaction with Other Systems

*   **Macros**: The type system provides the `compiler_api` [src/macro/macroApi.ml:23-75]() to the macro engine. Macros can trigger the typer to resolve types via `get_type` or perform expression typing via `type_expr` [src/macro/macroApi.ml:29-40]().
*   **Optimization**: The output of the type system (Typed AST) is the input for the optimization pipeline. Inlining, for instance, uses an `inline_context` derived from the `typer` [src/optimization/inline.ml:93-101]().
*   **Code Generation**: Each generator iterates over the `module_def` and `texpr` structures produced by the typer. Modules are created and managed via `ModuleLevel` functions [src/typing/typeloadModule.ml:46-58]().

Sources: [src/macro/macroApi.ml:23-75](), [src/optimization/inline.ml:93-101](), [src/typing/typeloadModule.ml:46-58]()

---

