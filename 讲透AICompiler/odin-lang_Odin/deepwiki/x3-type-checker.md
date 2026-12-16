<!-- source: DeepWiki mcp.deepwiki.com · repo odin-lang/Odin · extra page Type Checker · fetched 2026-11-17 -->

# Type Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/check_decl.cpp](src/check_decl.cpp)
- [src/check_expr.cpp](src/check_expr.cpp)
- [src/check_stmt.cpp](src/check_stmt.cpp)
- [src/check_type.cpp](src/check_type.cpp)
- [src/checker.cpp](src/checker.cpp)
- [src/checker.hpp](src/checker.hpp)
- [src/entity.cpp](src/entity.cpp)
- [src/parser.cpp](src/parser.cpp)
- [src/parser.hpp](src/parser.hpp)
- [src/types.cpp](src/types.cpp)

</details>



The type checker is a fundamental component of the Odin compiler responsible for static analysis and verification of type safety throughout the program. It ensures that operations are performed on compatible types, expressions have appropriate types, and type conversions are valid according to the language rules.

This document focuses on the design and implementation of the type checker in the Odin compiler. For information about the parser that creates the AST before type checking, see [Parser](#2.1.2), and for information about the backend code generation that follows type checking, see [Backend](#2.2).

## Core Concepts and Components

The type checker implements several core concepts:

- **Type Verification**: Ensuring expressions have appropriate types for their context
- **Type Inference**: Deducing types of expressions and variables when not explicitly specified
- **Type Compatibility**: Determining if one type can be assigned to or compared with another
- **Polymorphic Type Resolution**: Handling generic types and polymorphic procedures

### Key Data Structures

```mermaid
classDiagram
    class CheckerContext {
        +Checker* checker
        +Scope* scope
        +DeclInfo* decl
        +Type* type_hint
        +i32 stmt_flags
        +bool in_enum_type
        +bool allow_polymorphic_types
        +bool no_polymorphic_errors
        +bool in_polymorphic_specialization
    }
    
    class Operand {
        +AddressingMode mode
        +Type* type
        +ExactValue value
        +Ast* expr
        +BuiltinProcId builtin_id
        +Entity* proc_group
    }
    
    class Type {
        +TypeKind kind
        +union {TypeBasic, TypePointer, ...} variants
        +i64 cached_size
        +i64 cached_align
        +u32 flags
    }
    
    class Entity {
        +EntityKind kind
        +u64 id
        +u64 flags
        +EntityState state
        +Token token
        +Scope* scope
        +Type* type
        +Ast* identifier
        +DeclInfo* decl_info
    }
    
    CheckerContext --> Checker: refers to
    CheckerContext --> Scope: current scope
    CheckerContext --> DeclInfo: current declaration
    Operand --> Type: result type
    Operand --> Ast: source expression
    Entity --> Type: associated type
```

Sources: [src/checker.hpp:35-167](). [src/entity.cpp:162-287](). [src/types.cpp:321-334]().

### Type Addressing Modes

The `AddressingMode` enum represents how an expression's value is addressed in memory. This is crucial for determining valid operations on expressions.

| Mode | Description | Examples |
|------|-------------|----------|
| `Addressing_Invalid` | Invalid value | Type checking error |
| `Addressing_NoValue` | Expression produces no value | Procedure calls with no return value |
| `Addressing_Value` | Computed value (rvalue) | Expressions like `a + b` |
| `Addressing_Variable` | Addressable variable (lvalue) | Variable references |
| `Addressing_Constant` | Compile-time constant | Numeric literals, constant values |
| `Addressing_Type` | A type expression | Type literals like `int` |
| `Addressing_ProcGroup` | Procedure group (overloaded) | Overloaded procedure names |
| `Addressing_MapIndex` | Map index expression | Map lookups |
| `Addressing_OptionalOk` | Optional value with boolean | Results from operations that can fail |

Sources: [src/parser.hpp:9-28](). [src/check_expr.cpp:70-84]().

## Type Checking Process

The type checking process follows the AST traversal pattern. The entry point functions include `check_expr`, `check_stmt`, and `check_type`.

```mermaid
flowchart TD
    A["AST Node"] --> B{"Node Type?"}
    
    B -->|"Expression"| C["check_expr()"]
    B -->|"Statement"| D["check_stmt()"]
    B -->|"Type"| E["check_type()"]
    
    C --> C1["check_expr_base()"]
    C1 --> C2{"Expression Kind?"}
    C2 -->|"Binary"| C3["check binary expression"]
    C2 -->|"Unary"| C4["check unary expression"]
    C2 -->|"Call"| C5["check call expression"]
    C2 -->|"..."| C6["..."]
    
    D --> D1{"Statement Kind?"}
    D1 -->|"Assignment"| D2["check assignment"]
    D1 -->|"Declaration"| D3["check declaration"]
    D1 -->|"If/For/etc"| D4["check control flow"]
    D1 -->|"..."| D5["..."]
    
    E --> E1["resolve type expressions"]
    E1 --> E2["build type structure"]
```

Sources: [src/check_expr.cpp:69-84](). [src/check_stmt.cpp:64-143](). [src/check_type.cpp:32-63]().

### Type Checking Context

The `CheckerContext` carries important state through the type checking process, including:

- The current scope (`scope`)
- The current declaration being checked (`decl`)
- Type hints for expressions (`type_hint`)
- Statement flags for control flow (`stmt_flags`)
- Polymorphic type handling flags (`allow_polymorphic_types`, `no_polymorphic_errors`)

Sources: [src/checker.hpp:355-500]().

## Special Type Checking Features

### Type Distance and Assignment Compatibility

The Odin type checker uses a "type distance" metric to determine how compatible types are for assignment or conversion. The function `check_distance_between_types` calculates this distance:

```mermaid
flowchart TD
    A["check_distance_between_types(source, target)"] --> B{"Are types identical?"}
    B -->|"Yes"| C["Distance = 0 (exact match)"]
    B -->|"No"| D{"Source untyped?"}
    
    D -->|"Yes"| E["Calculate distance based on\nuntyped to typed conversion"]
    D -->|"No"| F{"Special cases?"}
    
    F -->|"Enum ↔ Base Type"| G["Distance = 3"]
    F -->|"Pointer ↔ rawptr"| H["Distance = 5"]
    F -->|"Union variants"| I["Check each variant"]
    F -->|"Polymorphic types"| J["Check type specialization"]
    F -->|"Any type target"| K["Distance = MAX (lowest priority)"]
    F -->|"None of the above"| L["Distance = -1 (incompatible)"]
```

Sources: [src/check_expr.cpp:661-980]().

### Type Inference

Odin supports type inference where the type of a variable can be deduced from its initialization expression. During assignment checking, the type checker handles this scenario:

```mermaid
flowchart TD
    A["check_init_variable"] --> B{"Variable has explicit type?"}
    
    B -->|"Yes"| C["Check assignment compatibility"]
    B -->|"No"| D["Infer type from expression"]
    
    D --> E{"Is expression typed?"}
    E -->|"Yes"| F["Use expression type"]
    E -->|"No, untyped"| G["Convert to default type"]
    
    G --> H{"Is untyped nil?"}
    H -->|"Yes"| I["Error: cannot use untyped nil"]
    H -->|"No"| J["Use default type for constant"]
    
    F --> K["Assign inferred type to variable"]
    J --> K
```

Sources: [src/check_decl.cpp:4-124]().

### Polymorphic Type Checking

Polymorphic type checking is a complex aspect of the type checker, involving specialized functions to handle generic types and instantiation:

```mermaid
flowchart TD
    A["check_polymorphic_procedure_assignment"] --> B{"Is polymorphic?"}
    B -->|"Yes"| C["find_or_generate_polymorphic_procedure"]
    B -->|"No"| D["Regular type checking"]
    
    C --> E{"Found in cache?"}
    E -->|"Yes"| F["Use cached instantiation"]
    E -->|"No"| G["Create specialized instance"]
    
    G --> H["Clone AST nodes"]
    H --> I["Check specialized procedure type"]
    I --> J["Add to polymorphic cache"]
    J --> K["Schedule for checking"]
```

Sources: [src/check_expr.cpp:364-642]().

## Error Handling and Reporting

The type checker reports detailed error messages when type inconsistencies are found. It provides suggestions when possible, such as for mistyped identifiers:

```mermaid
flowchart TD
    A["Type error detected"] --> B["Format error message"]
    B --> C{"Can suggest alternative?"}
    
    C -->|"Yes"| D["Add 'Did you mean?' suggestions"]
    C -->|"No"| E["Show basic error"]
    
    D --> F["check_did_you_mean_print()"]
    E --> G["error() / error_line()"]
    
    F --> H["Final error output"]
    G --> H
```

Sources: [src/check_expr.cpp:153-216](). [src/parser.cpp:489-568]().

## Type Checking Special Cases

### Map Types

```mermaid
flowchart TD
    A["Map operation"] --> B{"Operation type?"}
    
    B -->|"Index (get)"| C["add_map_get_dependencies()"]
    B -->|"Assignment (set)"| D["add_map_set_dependencies()"]
    B -->|"Reserve"| E["add_map_reserve_dependencies()"]
    
    C --> F["Add runtime dependency"]
    D --> F
    E --> F
```

Sources: [src/check_expr.cpp:309-338]().

### Subtype Relationships

Odin supports subtyping relationships through special entity flags:

```mermaid
flowchart TD
    A["check_struct_fields"] --> B["Process field attributes"]
    
    B --> C{"Field has 'using'?"}
    C -->|"Yes"| D["Add EntityFlag_Using"]
    C -->|"No"| E{"Field has 'subtype'?"}
    
    E -->|"Yes"| F["Add EntityFlag_Subtype"]
    E -->|"No"| G["Standard field"]
    
    D --> H["populate_using_entity_scope()"]
    F --> I["Check field type allows subtyping"]
```

Sources: [src/check_type.cpp:103-224]().

## Optimization and Performance

The type checker employs several optimization strategies:

1. **Type Caching**: Type information is cached to avoid redundant computation
2. **Lazy Type Checking**: Some types are only fully resolved when needed
3. **Polymorphic Specialization Cache**: Specialized versions of polymorphic procedures are cached

```mermaid
flowchart TD
    A["Type Checker Optimization"] --> B["Type Caching"]
    A --> C["Polymorphic Specialization Cache"]
    A --> D["Lazy Type Checking"]
    
    B --> B1["cached_size, cached_align in Type struct"]
    C --> C1["GenProcsData cache in Entity.Procedure"]
    D --> D1["AstFile_IsLazy flag"]
```

Sources: [src/types.cpp:330-333](). [src/entity.cpp:249-251]().

## Integration with the Compiler Pipeline

The type checker sits between the parser and the backend code generation:

```mermaid
flowchart LR
    A["Parser"] --> B["AST"]
    B --> C["Type Checker"]
    C --> D["Checked AST with Types"]
    D --> E["Backend (LLVM/TB)"]
    
    C --> C1["check_file"]
    C1 --> C2["check_scope_decls"]
    C2 --> C3["check_entity_decl"]
```

Sources: [src/checker.cpp:11-14](). [src/check_scope.cpp:342-362]().

---

