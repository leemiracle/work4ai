<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 10 Plugins and Extensions · fetched 2026-11-17 -->

# Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-json/meta.json](src-json/meta.json)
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

</details>



The Haxe compiler provides a robust system for extending its functionality through external plugins and built-in configuration mechanisms. The primary extension point is the **Eval Plugin** system, which allows OCaml-based code to be loaded into the compiler's internal macro interpreter (`eval`). Additionally, the compiler's behavior is extended and configured via a comprehensive system of **Defines** and **Metadata**.

## Eval Plugin System

The Eval plugin system allows developers to write OCaml extensions that interface directly with the Haxe macro interpreter. This is primarily used to expose native system capabilities (like `Luv` for I/O or `Pcre2` for regex) or high-performance OCaml logic to Haxe macros.

### Plugin Loading API
Plugins are loaded at runtime using the `eval.vm.Context.loadPlugin` API. This mechanism allows the compiler to dynamically link OCaml shared libraries and register new native functions into the `eval` environment. The standard library initialization for `eval` is handled in `EvalStdLib`, which sets up built-in OCaml-backed classes like `String`, `Array`, and `eval.Vector` [src/macro/eval/evalStdLib.ml:45-90]().

### OCaml-Haxe Interoperability
The bridge between OCaml and Haxe's `eval` interpreter relies on critical modules for value conversion and environment management:
*   **EvalValue**: Defines the core `value` type, including `VInstance`, `VFunction`, and `VPrototype` [src/macro/eval/evalValue.ml:189-210]().
*   **EvalEncode**: Converts OCaml values and structures into `EvalValue.value` types that the interpreter can process [src/macro/eval/evalEncode.ml:1-20]().
*   **EvalDecode**: Extracts OCaml data from Haxe interpreter values [src/macro/eval/evalDecode.ml:1-20]().
*   **EvalHash**: Manages the hashing of field names and paths to allow fast lookup within the interpreter [src/macro/eval/evalHash.ml:24-30]().

### Architecture Diagram: Plugin Execution Flow
The following diagram illustrates how a Haxe macro call triggers a plugin function through the `eval` JIT and Emitter layers.

**Plugin Call Stack**
```mermaid
graph TD
    subgraph "Haxe Macro Space"
        H["Haxe Macro Code"]
    end

    subgraph "Compiler Internal (eval)"
        JIT["evalJit.ml (jit_expr)"]
        EMIT["evalEmitter.ml (apply)"]
        CTX["evalContext.ml (env)"]
    end

    subgraph "OCaml Plugin Space"
        DEC["EvalDecode (v -> OCaml)"]
        PLG["Plugin Logic (OCaml)"]
        ENC["EvalEncode (OCaml -> v)"]
    end

    H -->|"calls native method"| JIT
    JIT -->|"generates exec function"| EMIT
    EMIT -->|"executes"| DEC
    DEC --> PLG
    PLG --> ENC
    ENC -->|"returns EvalValue.value"| CTX
```
**Sources:** [src/macro/eval/evalJit.ml:194-200](), [src/macro/eval/evalEmitter.ml:75-80](), [src/macro/eval/evalContext.ml:91-113]().

For details on implementing OCaml plugins and value conversion, see [Plugin Architecture](#10.1).

---

## Compiler Defines and Metadata

The compiler uses a structured JSON-based system to define available flags and metadata. This ensures consistency between the compiler's internal logic and the documentation/IDE services.

### Compiler Defines
Defines (passed via `-D`) control various aspects of the compilation process, such as target versions, optimization levels, and debugging features.
*   **Registry**: All supported defines are listed in `src-json/define.json`.
*   **Access**: Within the compiler, these are accessed via the `Common.context.defines` map. For example, `eval` checks for `Define.EvalDebugger` to initialize its debug socket [src/macro/eval/evalMain.ml:54-65]().

### Metadata
Metadata (annotated with `@:`) allows developers to provide hints to the compiler regarding type handling, optimization (e.g., `@:keep`), or target-specific behavior.
*   **Registry**: All supported metadata entries are listed in `src-json/meta.json` [src-json/meta.json:1-150]().
*   **Processing**: Metadata is handled during the typing and optimization phases. In the `eval` interpreter, metadata is converted to a Haxe-accessible object via `Texpr.build_metadata` and attached to prototypes [src/macro/eval/evalPrototype.ml:181-185]().

### Entity Mapping: Configuration to Code
This diagram shows how JSON-defined configurations map to the internal `Common` context and the `eval` environment.

**Configuration Mapping**
```mermaid
graph LR
    subgraph "JSON Definitions"
        D_JSON["define.json"]
        M_JSON["meta.json"]
    end

    subgraph "Compiler Logic"
        COM["Common.context"]
        DEF["Define.t (OCaml GADT)"]
        META["Meta.t (OCaml GADT)"]
    end

    subgraph "Macro Interpreter"
        E_MAIN["evalMain.ml (GlobalState)"]
        E_PROTO["evalPrototype.ml (create_static_prototype)"]
    end

    D_JSON -.->|"generates"| DEF
    M_JSON -.->|"generates"| META
    DEF -->|"stored in"| COM
    COM -->|"read by"| E_MAIN
    META -->|"processed by"| E_PROTO
```
**Sources:** [src/macro/eval/evalMain.ml:38-53](), [src/macro/eval/evalPrototype.ml:178-185](), [src-json/meta.json:1-20]().

For details on the JSON structure and how to add new flags, see [Compiler Defines and Metadata](#10.2).

---

