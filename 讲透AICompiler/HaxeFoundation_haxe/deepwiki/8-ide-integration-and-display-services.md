<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 8 IDE Integration and Display Services · fetched 2026-11-17 -->

# IDE Integration and Display Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/compilationCache.ml](src/compiler/compilationCache.ml)
- [src/compiler/displayOutput.ml](src/compiler/displayOutput.ml)
- [src/compiler/displayProcessing.ml](src/compiler/displayProcessing.ml)
- [src/compiler/server/serverCache.ml](src/compiler/server/serverCache.ml)
- [src/compiler/server/serverConfig.ml](src/compiler/server/serverConfig.ml)
- [src/context/commonCache.ml](src/context/commonCache.ml)
- [src/context/display/diagnostics.ml](src/context/display/diagnostics.ml)
- [src/context/display/diagnosticsPrinter.ml](src/context/display/diagnosticsPrinter.ml)
- [src/context/display/displayEmitter.ml](src/context/display/displayEmitter.ml)
- [src/context/display/displayException.ml](src/context/display/displayException.ml)
- [src/context/display/displayFields.ml](src/context/display/displayFields.ml)
- [src/context/display/displayJson.ml](src/context/display/displayJson.ml)
- [src/context/display/displayToplevel.ml](src/context/display/displayToplevel.ml)
- [src/context/memory.ml](src/context/memory.ml)
- [src/core/display/completionItem.ml](src/core/display/completionItem.ml)
- [src/core/displayTypes.ml](src/core/displayTypes.ml)
- [src/core/json/genjson.ml](src/core/json/genjson.ml)
- [src/core/type.ml](src/core/type.ml)
- [src/syntax/lexer.ml](src/syntax/lexer.ml)
- [src/syntax/parser.ml](src/syntax/parser.ml)
- [src/syntax/parserEntry.ml](src/syntax/parserEntry.ml)
- [src/typing/typeloadParse.ml](src/typing/typeloadParse.ml)
- [src/typing/typerDisplay.ml](src/typing/typerDisplay.ml)
- [std/haxe/display/Protocol.hx](std/haxe/display/Protocol.hx)
- [std/haxe/display/Server.hx](std/haxe/display/Server.hx)
- [tests/server/build.hxml](tests/server/build.hxml)
- [tests/server/src/Main.hx](tests/server/src/Main.hx)
- [tests/server/src/TestCase.hx](tests/server/src/TestCase.hx)
- [tests/server/src/cases/CsSafeTypeBuilding.hx](tests/server/src/cases/CsSafeTypeBuilding.hx)
- [tests/server/src/cases/display/issues/Issue10414.hx](tests/server/src/cases/display/issues/Issue10414.hx)
- [tests/server/src/cases/issues/Issue12001.hx](tests/server/src/cases/issues/Issue12001.hx)
- [tests/server/src/cases/issues/Issue12807.hx](tests/server/src/cases/issues/Issue12807.hx)
- [tests/server/src/utils/macro/DebugFailures.hx](tests/server/src/utils/macro/DebugFailures.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Macro.macro.hx](tests/server/test/templates/csSafeTypeBuilding/Macro.macro.hx)
- [tests/server/test/templates/issues/Issue12001/Macro.hx](tests/server/test/templates/issues/Issue12001/Macro.hx)
- [tests/server/test/templates/issues/Issue12001/Macro1.hx](tests/server/test/templates/issues/Issue12001/Macro1.hx)

</details>



The Haxe compiler provides a robust set of services designed to power Integrated Development Environments (IDEs). Unlike traditional compilers that only produce executable output, the Haxe compiler includes a specialized "display mode" that provides semantic information about the codebase, such as code completion, type information on hover, and real-time diagnostics.

To ensure high performance in interactive environments, Haxe utilizes a persistent **Compilation Server** that caches modules and dependencies in memory, allowing for near-instantaneous updates during an IDE session.

## High-Level Architecture

The IDE integration layer sits on top of the standard typing pipeline. When the compiler is invoked with specific display arguments (e.g., via JSON-RPC or `--display`), it switches its behavior from code generation to semantic analysis. The entry point for these services is often the `display_handler` class, which configures the `Common.context` for display tasks [src/context/display/displayJson.ml:60-117]().

### System Overview Diagram

This diagram illustrates how IDE requests flow through the compiler's display handlers to interact with the core typing engine and the compilation cache.

```mermaid
graph TD
    subgraph "Natural Language Space (IDE)"
        IDE["IDE (VS Code, IntelliJ, etc.)"]
    end

    subgraph "Code Entity Space (Haxe Compiler)"
        JSONRPC["Jsonrpc_handler.jsonrpc_handler"]
        DISP_JSON["DisplayJson.display_handler"]
        TYPER_DISP["TyperDisplay"]
        COMP_CACHE["CompilationCache.t"]
        DIAG["Diagnostics.run"]
    end

    IDE -- "JSON-RPC Request" --> JSONRPC
    JSONRPC -- "Method Dispatch" --> DISP_JSON
    DISP_JSON -- "enable_display" --> TYPER_DISP
    TYPER_DISP -- "find_module" --> COMP_CACHE
    TYPER_DISP -- "emit_diagnostics" --> DIAG
    DIAG -- "json_of_diagnostics" --> IDE
```
**Sources:** [src/context/display/displayJson.ml:60-117](), [src/typing/typerDisplay.ml:176-180](), [src/compiler/displayOutput.ml:88-93]()

## Display Protocol

The communication between the IDE and the Haxe compiler is primarily handled via a **JSON-RPC** protocol. This protocol allows the IDE to request specific services at particular byte offsets in source files. The `DisplayMode.t` type defines the different kinds of display requests the compiler can handle, such as `DMHover`, `DMDefinition`, or `DMSignature` [src/core/displayTypes.ml:162-180]().

Key services provided by the protocol include:
*   **Completion:** Providing a list of available fields, types, or keywords. This is handled by functions like `raise_toplevel` [src/typing/typerDisplay.ml:176-179]() and `handle_syntax_completion` [src/compiler/displayOutput.ml:12-37]().
*   **Hover:** Returning the type and documentation for the symbol under the cursor via `DisplayHover` exceptions [src/compiler/displayOutput.ml:48-57]().
*   **Diagnostics:** Reporting syntax and typing errors across the workspace using `Diagnostics.run` [src/compiler/displayOutput.ml:88-93]().
*   **Signature Help:** Providing information about function arguments during a call [src/typing/typerDisplay.ml:185-186]().

For details, see [Display Protocol](#8.1).

## Compilation Server

The **Compilation Server** is a persistent process that maintains a `CompilationCache` [src/compiler/compilationCache.ml](). It significantly speeds up IDE services by:
1.  **Module Caching:** Storing the typed AST of modules in a `module_lut` so they don't need to be re-parsed [src/context/display/displayJson.ml:136-138]().
2.  **HXB Support:** Utilizing the **Haxe Binary (HXB)** format to read module data from the cache using `hxb_reader_api_com` [src/context/display/displayJson.ml:119-168]().
3.  **Task Management:** Running background tasks like class path exploration to populate the server state [src/context/display/displayToplevel.ml:111-127]().

For details, see [Compilation Server](#8.2).

## Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| **TyperDisplay** | `src/typing/typerDisplay.ml` | Logic for converting typed expressions (`TField`, `TLocal`) into completion items [src/typing/typerDisplay.ml:27-150](). |
| **DisplayOutput** | `src/compiler/displayOutput.ml` | High-level handlers for display exceptions and diagnostic emission [src/compiler/displayOutput.ml:48-93](). |
| **DisplayJson** | `src/context/display/displayJson.ml` | Implements the JSON-RPC API and manages the `display_handler` state [src/context/display/displayJson.ml:60-117](). |
| **CompletionItem** | `src/core/display/completionItem.ml` | Defines types for completion results, including `CompletionModuleType` [src/core/display/completionItem.ml:49-72](). |
| **Parser** | `src/syntax/parser.ml` | Handles syntax-level completion (e.g., after `extends` or `package`) via `SyntaxCompletion` exceptions [src/syntax/parser.ml:73-82](). |

### Data Flow: Completion Request

When an IDE requests completion, the compiler follows a path from the raw byte offset to a typed expression.

```mermaid
sequenceDiagram
    participant IDE
    participant DJ as DisplayJson.display_handler
    participant TD as TyperDisplay
    participant DF as DisplayFields
    participant CC as CompilationCache

    IDE->>DJ: textDocument/completion (file, offset)
    DJ->>DJ: set_display_file(file, offset)
    DJ->>CC: Get cached context
    DJ->>TD: completion_item_of_expr
    TD->>DF: collect(ctx, e, dk, with_type)
    DF->>TD: PMap of CompletionItem.t
    TD->>DJ: raise DisplayException
    DJ->>IDE: JSON-RPC Result (CompletionList)
```
**Sources:** [src/context/display/displayJson.ml:69-117](), [src/typing/typerDisplay.ml:27-50](), [src/context/display/displayFields.ml:136-161]()

## Related Child Pages
*   **[Display Protocol](#8.1)**: Deep dive into JSON-RPC structures, display modes, and result formatting.
*   **[Compilation Server](#8.2)**: Technical details on the cache, HXB format, and server-side optimization.

**Sources:**
* [src/typing/typerDisplay.ml:1-180]()
* [src/compiler/displayOutput.ml:1-101]()
* [src/context/display/displayJson.ml:1-215]()
* [src/core/displayTypes.ml:162-260]()
* [src/context/display/displayToplevel.ml:111-163]()
* [src/syntax/parser.ml:52-82]()

---

