<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 7 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/formatter/formatter_spec.cr](spec/compiler/formatter/formatter_spec.cr)
- [spec/compiler/lexer/lexer_comment_spec.cr](spec/compiler/lexer/lexer_comment_spec.cr)
- [spec/compiler/lexer/lexer_doc_spec.cr](spec/compiler/lexer/lexer_doc_spec.cr)
- [spec/compiler/lexer/lexer_macro_spec.cr](spec/compiler/lexer/lexer_macro_spec.cr)
- [spec/compiler/lexer/lexer_spec.cr](spec/compiler/lexer/lexer_spec.cr)
- [spec/compiler/parser/parser_spec.cr](spec/compiler/parser/parser_spec.cr)
- [spec/compiler/parser/to_s_spec.cr](spec/compiler/parser/to_s_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/std/array_spec.cr](spec/std/array_spec.cr)
- [spec/std/bit_array_spec.cr](spec/std/bit_array_spec.cr)
- [spec/std/deque_spec.cr](spec/std/deque_spec.cr)
- [spec/std/enumerable_spec.cr](spec/std/enumerable_spec.cr)
- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [spec/std/hash_spec.cr](spec/std/hash_spec.cr)
- [spec/std/indexable_spec.cr](spec/std/indexable_spec.cr)
- [spec/std/iterator_spec.cr](spec/std/iterator_spec.cr)
- [spec/std/pointer_spec.cr](spec/std/pointer_spec.cr)
- [spec/std/set_spec.cr](spec/std/set_spec.cr)
- [spec/std/slice_spec.cr](spec/std/slice_spec.cr)
- [spec/std/static_array_spec.cr](spec/std/static_array_spec.cr)
- [src/array.cr](src/array.cr)
- [src/bit_array.cr](src/bit_array.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/syntax/ast.cr](src/compiler/crystal/syntax/ast.cr)
- [src/compiler/crystal/syntax/lexer.cr](src/compiler/crystal/syntax/lexer.cr)
- [src/compiler/crystal/syntax/parser.cr](src/compiler/crystal/syntax/parser.cr)
- [src/compiler/crystal/syntax/to_s.cr](src/compiler/crystal/syntax/to_s.cr)
- [src/compiler/crystal/syntax/token.cr](src/compiler/crystal/syntax/token.cr)
- [src/compiler/crystal/syntax/transformer.cr](src/compiler/crystal/syntax/transformer.cr)
- [src/compiler/crystal/tools/formatter.cr](src/compiler/crystal/tools/formatter.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/deque.cr](src/deque.cr)
- [src/enumerable.cr](src/enumerable.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/hash.cr](src/hash.cr)
- [src/indexable.cr](src/indexable.cr)
- [src/iterable.cr](src/iterable.cr)
- [src/iterator.cr](src/iterator.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)
- [src/pointer.cr](src/pointer.cr)
- [src/set.cr](src/set.cr)
- [src/slice.cr](src/slice.cr)
- [src/static_array.cr](src/static_array.cr)

</details>



This glossary defines technical terms, internal jargon, and domain-specific concepts used within the Crystal compiler and runtime. It serves as a reference for engineers to map conceptual logic to specific implementation details in the codebase.

## Compiler Pipeline Terms

### AST (Abstract Syntax Tree)
The tree representation of the source code. Nodes are defined as subclasses of `ASTNode` [src/compiler/crystal/syntax/ast.cr:1-10](). The `Parser` consumes tokens from the `Lexer` to produce this tree [src/compiler/crystal/syntax/parser.cr:84-88]().

### Semantic Analysis
The phase where the compiler verifies the logic of the AST and assigns types. It is primarily driven by visitors:
*   **TopLevelVisitor**: Discovers types (classes, modules, enums) and method definitions (`def`) [src/compiler/crystal/semantic/top_level_visitor.cr:1-5]().
*   **MainVisitor**: The primary visitor that resolves calls, instantiates methods, and performs type inference [src/compiler/crystal/semantic/main_visitor.cr:26-40](). It tracks variable types at specific points via `@vars` and cumulative types via `@meta_vars` [src/compiler/crystal/semantic/main_visitor.cr:60-66]().

### Macro Expansion
Compile-time metaprogramming where code is generated before final semantic analysis via the macro system and AST manipulation.

### CodeGen (Code Generation)
The final phase where the typed AST is translated into LLVM IR.
*   **CodeGenVisitor**: Traverses the AST and uses `LLVM::Builder` to emit instructions [src/compiler/crystal/codegen/codegen.cr:32-38]().
*   **LLVMTyper**: Maps Crystal types to their corresponding LLVM representations [src/compiler/crystal/codegen/codegen.cr:173-175]().

Title: Compilation Pipeline Data Flow
```mermaid
graph TD
    "SourceText" -- "Lexer.next_token" --> "TokenStream"
    "TokenStream" -- "Parser.parse" --> "ASTNode"
    "ASTNode" -- "TopLevelVisitor" --> "Program"
    "ASTNode" -- "MainVisitor" --> "TypedAST"
    "TypedAST" -- "CodeGenVisitor" --> "LLVM_Module"
    "LLVM_Module" -- "LLVM_TargetMachine" --> "ObjectFile"

    subgraph "Syntax_Space"
        "TokenStream"
        "ASTNode"
    end

    subgraph "Semantic_Space"
        "Program"
        "TypedAST"
    end

    subgraph "LLVM_Space"
        "LLVM_Module"
    end
```
Sources: [src/compiler/crystal/syntax/parser.cr:84-88](), [src/compiler/crystal/codegen/codegen.cr:32-42]()

---

## Type System Concepts

### Program
The root object of the compilation process. It acts as the global namespace and holds references to all types, global variables, and compiler settings [src/compiler/crystal/types.cr:8-12]().

### Type Hierarchy
All types inherit from the abstract class `Type` [src/compiler/crystal/types.cr:3-6]().
*   **ModuleType**: A type that can contain other types (Classes, Modules) [src/compiler/crystal/types.cr:32-34]().
*   **VirtualType**: Represents a type and all its subclasses, used for polymorphism [src/compiler/crystal/types.cr:208-210]().
*   **MetaclassType**: The type of a class itself, holding class methods [src/compiler/crystal/types.cr:123-127]().

### Method Resolution
The process of finding the correct `Def` for a `Call`.
*   **Lookup**: Done via `lookup_matches` which considers overloads and type restrictions [src/compiler/crystal/semantic/call.cr:113-118]().

Sources: [src/compiler/crystal/types.cr:3-12](), [src/compiler/crystal/semantic/call.cr:113-118]()

---

## Runtime and Standard Library Terms

### Fiber
A cooperative execution unit (coroutine) managed by the Crystal `Scheduler`.

### GC (Garbage Collector)
Crystal uses the Boehm-Demers-Weiser conservative garbage collector integration (`src/gc/boehm.cr`).

### Array Buffer and Capacity
An `Array(T)` is implemented using an internal buffer and reallocated when capacity is exceeded [src/array.cr:28-31](). The capacity determines how many elements can be stored without resizing [src/array.cr:64-68]().

### Hash Open Addressing
A `Hash(K, V)` implements an open addressing collision resolution method using linear probing [src/hash.cr:43-48]().

Title: Runtime Concepts to Code Entities
```mermaid
graph LR
    "DynamicArray" --> "Array_T"
    "KeyValStore" --> "Hash_K_V"
    "Coroutine" --> "Fiber"
    "RawMemory" --> "Pointer_T"
    
    "Array_T" --- "src/array.cr"
    "Hash_K_V" --- "src/hash.cr"
    "Fiber" --- "src/fiber.cr"
    "Pointer_T" --- "src/pointer.cr"
```
Sources: [src/array.cr:28-49](), [src/hash.cr:43-48]()

---

## Infrastructure and Tooling

### Crystal Command
The unified CLI for the compiler (`build`, `run`, `spec`, `tool`, `init`, `docs`).

### Formatter
A tool that parses source code and rewrites it according to standard style guidelines using `Crystal::Formatter` [src/compiler/crystal/tools/formatter.cr:8-10]().

Sources: [src/compiler/crystal/tools/formatter.cr:4-15]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **IR** | Intermediate Representation | Refers to LLVM IR generated during CodeGen [src/compiler/crystal/codegen/codegen.cr:1-10]() |
| **LHS / RHS** | Left/Right Hand Side | Used in assignments and binary expressions [src/compiler/crystal/syntax/parser.cr:136-137]() |
| **IVar / CVar** | Instance/Class Variable | Variables prefixed with `@` or `@@` |
| **EOF** | End Of File | A token type indicating the end of the source stream [src/compiler/crystal/syntax/lexer.cr:150-153]() |
| **Splat** | Splat Operator (`*`) | Used for passing multiple arguments or destructuring [src/compiler/crystal/syntax/parser.cr:179-182]() |

Sources: [src/compiler/crystal/codegen/codegen.cr:1-10](), [src/compiler/crystal/syntax/parser.cr:136-182](), [src/compiler/crystal/syntax/lexer.cr:150-153]()