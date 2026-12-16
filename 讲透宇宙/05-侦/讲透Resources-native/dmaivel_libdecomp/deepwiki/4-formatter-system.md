<!-- source: DeepWiki mcp.deepwiki.com · repo dmaivel/libdecomp · page 4 Formatter System · fetched 2026-11-16 -->

# Formatter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/formatter.h](include/libdecomp/formatter.h)
- [libdecomp/formatter.c](libdecomp/formatter.c)

</details>



The **Formatter System** is the final stage of the `libdecomp` pipeline, responsible for translating the reconstructed Control Flow Graph (CFG) and optimized Intermediate Language (IL) into human-readable source code. It uses a provider-consumer model where a generic formatting engine drives a language-specific implementation through a vtable.

### System Architecture

The system is built around the `DCFormatterContext` structure, which holds configuration state (such as indentation rules and naming prefixes), and the `DCFormatterImplementation` vtable, which defines the syntax for high-level language constructs.

#### Formatter Interaction Flow

The following diagram illustrates how the `DCFormatterContext` bridges the internal decompilation state to the final string output.

**Decompilation Output Generation**
```mermaid
graph TD
    subgraph "Natural Language Space (Output)"
        Code["Source Code String"]
    end

    subgraph "Code Entity Space (Internal)"
        Routine["DCLangRoutine"]
        Var["DCLangVariable"]
        Node["DCControlNode"]
    end

    subgraph "Formatter Subsystem"
        Ctx["DCFormatterContext"]
        Impl["DCFormatterImplementation (vtable)"]
        Utils["DC_Format* Utilities"]
    end

    Routine --> Utils
    Var --> Utils
    Node --> Impl
    
    Utils --> Ctx
    Impl --> Ctx
    Ctx --> Code
```
**Sources:** [include/libdecomp/formatter.h:9-47](), [libdecomp/formatter.c:26-35]()

---

### The DCFormatterContext and Implementation

The `DCFormatterContext` acts as the primary interface for customizing the appearance of the generated code. It includes settings for indentation and prefixes for different symbol types.

| Field | Purpose |
| :--- | :--- |
| `indent_char` / `indent_repeat` | Defines the character (e.g., ' ') and count per level. |
| `routine_prefix` | String prepended to function names (e.g., "sub_"). |
| `variable_prefix` | String prepended to local variables (e.g., "v"). |
| `argument_prefix` | String prepended to function arguments (e.g., "a"). |
| `assignment_format` | Printf-style string for assignments (e.g., "%s = %s%s"). |

The `DCFormatterImplementation` structure provides callbacks that the decompiler calls when encountering control structures or memory accesses.

**Formatter Implementation VTable**
```mermaid
classDiagram
    class DCFormatterImplementation {
        +fmt_function_header()
        +fmt_conditional_header()
        +fmt_else_header()
        +fmt_header_epilogue()
        +fmt_memory_location()
    }
    note for DCFormatterImplementation "Handles language-specific\nsyntax like 'if (...) {' vs 'if ... :'"
```
**Sources:** [include/libdecomp/formatter.h:9-15](), [include/libdecomp/formatter.h:17-47]()

For a deep dive into the context structure and utility functions, see [DCFormatterContext Interface](#4.1).

---

### Formatting Utilities

The system provides several `DC_Format*` utility functions to ensure consistent output across different language implementations. These functions handle the boilerplate of string concatenation and buffer management.

*   `DC_FormatAppend`: A variadic wrapper around `vsnprintf` and `strncat` for safe string building [[libdecomp/formatter.c:11-24]]().
*   `DC_FormatAppendRoutine`: Formats a routine name using the context's `routine_prefix` and the routine's virtual address [[libdecomp/formatter.c:26-29]]().
*   `DC_FormatAppendVariable`: Formats a variable name, distinguishing between parameters and locals via `is_param` [[libdecomp/formatter.c:31-35]]().
*   `DC_FormatIndent`: Appends the appropriate number of indentation characters based on the current nesting level [[libdecomp/formatter.c:37-44]]().

**Sources:** [libdecomp/formatter.c:11-44]()

---

### Built-in Language Formatters

`libdecomp` ships with four built-in formatters that demonstrate the flexibility of the system:

1.  **C (`DC_FormatterLangC`)**: Produces standard C code with curly braces, explicit types (`int32_t`), and pointer-based memory access.
2.  **Zig (`DC_FormatterLangZig`)**: Generates Zig code using `pub fn` syntax, strict integer types (`i32`), and `undefined` initialization.
3.  **Python (`DC_FormatterLangPython`)**: Uses whitespace-based indentation, `def` keywords, and `ctypes` for memory manipulation.
4.  **Expr (`DC_FormatterLangExpr`)**: A compact, expression-heavy format designed for quick analysis and debugging.

For details on these implementations and how to create your own, see [Built-in Language Formatters](#4.2).

**Sources:** [include/libdecomp/formatter.h:9-15](), [include/libdecomp/libdecomp.h:35-41]()

---

