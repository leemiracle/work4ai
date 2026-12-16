<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 3 Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genjs.ml](src/generators/genjs.ml)
- [src/generators/genjvm.ml](src/generators/genjvm.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genshared.ml](src/generators/genshared.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [src/generators/jvm/jvmClass.ml](src/generators/jvm/jvmClass.ml)
- [src/generators/jvm/jvmCode.ml](src/generators/jvm/jvmCode.ml)
- [src/generators/jvm/jvmFunctions.ml](src/generators/jvm/jvmFunctions.ml)
- [src/generators/jvm/jvmMethod.ml](src/generators/jvm/jvmMethod.ml)
- [src/generators/jvm/jvmVerificationTypeInfo.ml](src/generators/jvm/jvmVerificationTypeInfo.ml)
- [std/Reflect.hx](std/Reflect.hx)
- [std/Type.hx](std/Type.hx)
- [std/cpp/EnumBase.hx](std/cpp/EnumBase.hx)
- [std/cpp/_std/Reflect.hx](std/cpp/_std/Reflect.hx)
- [std/cpp/_std/Type.hx](std/cpp/_std/Type.hx)
- [std/flash/Boot.hx](std/flash/Boot.hx)
- [std/flash/_std/Reflect.hx](std/flash/_std/Reflect.hx)
- [std/flash/_std/Type.hx](std/flash/_std/Type.hx)
- [std/js/Boot.hx](std/js/Boot.hx)
- [std/js/_std/Reflect.hx](std/js/_std/Reflect.hx)
- [std/js/_std/Std.hx](std/js/_std/Std.hx)
- [std/js/_std/Type.hx](std/js/_std/Type.hx)
- [std/neko/Boot.hx](std/neko/Boot.hx)
- [std/neko/_std/Reflect.hx](std/neko/_std/Reflect.hx)
- [std/neko/_std/Type.hx](std/neko/_std/Type.hx)
- [std/php/Boot.hx](std/php/Boot.hx)
- [std/php/_std/Reflect.hx](std/php/_std/Reflect.hx)
- [std/php/_std/Type.hx](std/php/_std/Type.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/misc/jvm/projects/StructuralSam/Main.hx](tests/misc/jvm/projects/StructuralSam/Main.hx)
- [tests/misc/jvm/projects/StructuralSam/Setup.hx](tests/misc/jvm/projects/StructuralSam/Setup.hx)
- [tests/misc/jvm/projects/StructuralSam/compile.hxml.stdout](tests/misc/jvm/projects/StructuralSam/compile.hxml.stdout)
- [tests/misc/jvm/projects/StructuralSam/project/test/Listeners.java](tests/misc/jvm/projects/StructuralSam/project/test/Listeners.java)
- [tests/unit/src/unit/issues/Issue10571.hx](tests/unit/src/unit/issues/Issue10571.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)

</details>



The Code Generation system in Haxe is responsible for translating the fully typed and optimized AST (Abstract Syntax Tree) into various target languages and formats. This stage occurs after the typing and filtering passes, serving as the final step in the compilation pipeline. The system is designed to be modular, with a shared infrastructure in `src/generators/` that supports diverse outputs ranging from high-level source code (JavaScript, Python) to low-level bytecode (JVM, HashLink).

## Generation Pipeline and Lifecycle

The transition to code generation is managed by the `compiler_stage` [src/context/common.ml:142-143](). The process typically begins after the `CFilteringDone` stage and is signaled by `CGenerationStart`.

The compiler context `Common.context` maintains a list of `callbacks` that allow logic to be injected at various points of the generation lifecycle:
- `add_before_save`: Called before the type state is persisted [src/context/common.ml:74-75]().
- `add_after_generation`: Triggered once the target-specific generator has finished its execution [src/context/common.ml:83-84]().

### Macro Interaction
Macros can hook into the generation phase using the `MacroApi`. Specifically, `on_generate` allows macros to inspect or modify the list of types just before they are passed to the generator [src/typing/macroContext.ml:152-156]().

Sources: [src/context/common.ml:128-160](), [src/typing/macroContext.ml:147-161]().

## Shared Infrastructure

While each target has a unique generator, they interact with a common set of compiler structures. The `Gctx` (Generator Context) module provides shared utilities for feature tracking and target configuration [src/generators/gctx.ml:1-50]().

### Target Initialization
The `compiler.ml` module handles the setup for each platform, defining target-specific flags and locating the appropriate standard library `_std` directories [src/compiler/compiler.ml:73-159]().

| Target | Setup Logic | Key Defines |
| :--- | :--- | :--- |
| **JS** | [src/compiler/compiler.ml:105-122]() | `js_es`, `js_es5` |
| **C++** | [src/compiler/compiler.ml:129-134]() | `hxcpp_api_level`, `cppia` |
| **JVM** | [src/compiler/compiler.ml:135-139]() | (Uses `java` std) |
| **HL** | [src/compiler/compiler.ml:145-155]() | `hl_ver` |

Sources: [src/compiler/compiler.ml:73-159](), [src/generators/gctx.ml:1-50]().

## Target Generators

Haxe supports a wide array of targets, each implemented in the `src/generators/` directory.

### [C++ Target](#3.1)
The C++ generator (`gencpp.ml`) translates Haxe code into C++ source files compatible with the `hxcpp` runtime. It handles complex tasks like mapping Haxe's dynamic features to static C++ types and generating build XMLs for the hxcpp build tool [src/generators/gencpp.ml:105-130]().
- For details, see [C++ Target](#3.1).

### [JVM Target](#3.2)
The JVM backend (`genjvm.ml`) skips source code generation and directly produces Java bytecode. It manages a constant pool and maps Haxe types to JVM signatures [src/generators/genjvm.ml:171-212]().
- For details, see [JVM Target](#3.2).

### [PHP Target](#3.3)
The PHP generator (`genphp7.ml`) targets PHP 7.1+. It relies on a specialized `Boot` class to handle Haxe-specific runtime behaviors like reflection and core type simulation [std/php/Boot.hx:36-59]().
- For details, see [PHP Target](#3.3).

### [Python Target](#3.4)
The Python generator (`genpy.ml`) produces Python 3 code. It includes a transformation pass to adapt Haxe expressions to Python's syntax and scoping rules [src/generators/genpy.ml:103-110]().
- For details, see [Python Target](#3.4).

### [HashLink Target](#3.5)
The HashLink generator (`genhl.ml`) outputs bytecode for the HashLink VM. It defines the bytecode structure in `hlcode.ml` [src/generators/hlcode.ml:227-240]() and can generate C code via `hl2c.ml` [src/generators/hl2c.ml:42-57]().
- For details, see [HashLink Target](#3.5).

### [JavaScript Target](#3.6)
The JS generator (`genjs.ml`) produces ECMAScript compatible code. It supports various output styles, including "flattened" output for smaller file sizes [src/generators/genjs.ml:34-37]().
- For details, see [JavaScript Target](#3.6).

### [Lua Target](#3.7)
The Lua generator (`genlua.ml`) emits Lua code, frequently utilizing table-based structures to simulate Haxe classes and namespaces.
- For details, see [Lua Target](#3.7).

## Runtime and Bootstrapping

Every target requires a "Boot" or runtime support layer to bridge the gap between Haxe's high-level semantics and the target's native behavior. These are typically found in the `std/<target>/_std/` or `std/<target>/` directories.

### System Architecture: Haxe to Target Runtime
The following diagram illustrates how the compiler links generated code to the target's runtime system (using JavaScript as an example).

Title: Haxe to JS Runtime Mapping
```mermaid
graph TD
    subgraph "Compiler Space (OCaml)"
        COM["Common.context"] -- "com.platform = Js" --> GEN["genjs.ml"]
        GEN -- "gen_expr" --> OUT["output.js"]
    end

    subgraph "Target Runtime Space (JS/Haxe)"
        OUT -- "Calls" --> BOOT["js.Boot"]
        BOOT -- "implements" --> INST["__instanceof"]
        OUT -- "Calls" --> TYPE["Type.typeof"]
    end

    subgraph "Code Entities"
        GEN_FN["genjs.ml: print_expr"]
        BOOT_FN["std/js/Boot.hx: __instanceof"]
        STD_FN["std/js/_std/Type.hx: typeof"]
    end
```
Sources: [src/generators/genjs.ml:459-1120](), [std/js/Boot.hx:165-207](), [std/js/_std/Type.hx:192-229]().

### Feature Tracking
The generator uses a feature-based system to include only necessary runtime code. The `__feature__` macro in Haxe code tells the compiler to only include specific logic if that feature is used [std/js/Boot.hx:30-38]().

Title: Feature Dependency Association
```mermaid
graph LR
    subgraph "Entity Association"
        FEAT["Feature: 'js.Boot.isClass'"] 
        CODE["std/js/Boot.hx:30"]
        COMP["genjs.ml: has_feature"]
    end
    FEAT --- CODE
    FEAT --- COMP
```

Sources: [std/js/Boot.hx:29-40](), [src/generators/genjs.ml:139-140]().

## Summary of Core Generation Files

| File | Role |
| :--- | :--- |
| `src/context/common.ml` | Defines the compilation stages and callback system [src/context/common.ml:128-145](). |
| `src/generators/gctx.ml` | Common generator context and feature management. |
| `src/generators/genshared.ml` | Shared logic used by multiple backends. |
| `src/compiler/compiler.ml` | Orchestrates the initialization of target platforms [src/compiler/compiler.ml:73-159](). |
| `src/generators/hlcode.ml` | Defines the HashLink bytecode format and instructions [src/generators/hlcode.ml:98-214](). |

Sources: [src/context/common.ml:1-160](), [src/generators/gctx.ml:1-50](), [src/compiler/compiler.ml:1-225](), [src/generators/hlcode.ml:1-250]().

---

