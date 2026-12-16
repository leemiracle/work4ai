<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 8 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)

</details>



## Purpose and Scope

This section provides comprehensive API documentation for d810-ng's core classes, functions, and modules. It serves as a reference for developers who want to:

- **Understand the internal architecture** of d810-ng's optimization framework
- **Extend the plugin** by creating custom optimization rules
- **Integrate d810-ng** into other IDA Pro workflows
- **Contribute** to the d810-ng codebase

For step-by-step tutorials on creating custom rules, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3). For architectural overviews, see [Core Architecture](#3).

**Detailed API Documentation:**
- [AST API](#8.1) - Abstract syntax tree representation and manipulation
- [Microcode Helpers API](#8.2) - Hex-Rays microcode wrappers and utilities
- [Optimization Rule Base Classes](#8.3) - Base classes for creating optimization rules
- [Z3 Utilities API](#8.4) - Symbolic analysis and Z3 integration
- [CFG Manipulation API](#8.5) - Control flow graph transformation utilities

## API Organization

D810's API is organized into five major subsystems, each providing distinct functionality while maintaining tight integration through shared abstractions.

```mermaid
graph TB
    subgraph "Layer 1: IDA Integration"
        IDA_TYPES["ida_hexrays types<br/>minsn_t, mop_t, mblock_t, mba_t"]
    end
    
    subgraph "Layer 2: Core Representations"
        AST_API["AST API<br/>d810.expr.ast<br/>AstBase, AstNode, AstLeaf<br/>AstConstant, AstProxy"]
        MICRO_API["Microcode Helpers API<br/>d810.hexrays.hexrays_helpers<br/>MicroInstruction, MicroOperand<br/>MicrocodeOpcode, MaturityLevel"]
    end
    
    subgraph "Layer 3: Analysis Engines"
        Z3_API["Z3 Utilities API<br/>d810.expr.z3_utils<br/>ast_to_z3_expression<br/>z3_check_mop_equality"]
        CFG_API["CFG Manipulation API<br/>d810.optimizers.flow.cfg_utils<br/>create_block, duplicate_block<br/>change_successor, verify_mba"]
    end
    
    subgraph "Layer 4: Extension Points"
        RULE_API["Optimization Rule Base Classes<br/>d810.optimizers.microcode.instructions.handler<br/>OptimizationRule<br/>InstructionOptimizationRule<br/>FlowOptimizationRule"]
    end
    
    subgraph "Layer 5: Infrastructure"
        LOG_API["Logging Framework<br/>d810.core.logging<br/>D810Logger<br/>LoggerConfigurator"]
        CACHE_API["Caching System<br/>d810.core.cache<br/>CacheImpl"]
    end
    
    IDA_TYPES -->|wraps| AST_API
    IDA_TYPES -->|wraps| MICRO_API
    
    AST_API -->|powers| Z3_API
    MICRO_API -->|manipulates| CFG_API
    
    AST_API -->|consumed by| RULE_API
    MICRO_API -->|consumed by| RULE_API
    Z3_API -->|used by| RULE_API
    CFG_API -->|used by| RULE_API
    
    AST_API -.->|logs with| LOG_API
    RULE_API -.->|logs with| LOG_API
    
    AST_API -.->|caches in| CACHE_API
```

**Sources:** [src/d810/expr/ast.py:12-166](), [src/d810/hexrays/hexrays_helpers.py:32-150](), [src/d810/core/logging.py:4-48](), [src/d810/core/cache.py:7-105]()

### Layer 1: IDA Integration

Raw types from the `ida_hexrays` module (`minsn_t`, `mop_t`, `mblock_t`, `mba_t`) provide the foundation. D810 wraps these in higher-level abstractions for safer, more maintainable code.

### Layer 2: Core Representations

| API Module | Purpose | Key Classes |
|------------|---------|-------------|
| **AST API** | Convert Hex-Rays microcode to an analyzable tree structure | `AstBase`, `AstNode`, `AstLeaf`, `AstConstant`, `AstProxy` |
| **Microcode Helpers API** | Type-safe wrappers around Hex-Rays primitives with modern Python idioms | `MicroInstruction`, `MicroOperand`, `MicrocodeOpcode`, `MaturityLevel`, `OperandType` |

### Layer 3: Analysis Engines

| API Module | Purpose | Key Functions |
|------------|---------|---------------|
| **Z3 Utilities API** | Convert AST to Z3 expressions for symbolic reasoning | `ast_to_z3_expression()`, `z3_check_mop_equality()` |
| **CFG Manipulation API** | Create, modify, and verify control flow graphs | `create_block()`, `duplicate_block()`, `change_successor()`, `verify_mba()` |

### Layer 4: Extension Points

| API Module | Purpose | Key Base Classes |
|------------|---------|------------------|
| **Optimization Rule Base Classes** | Abstract interfaces for implementing custom optimization rules | `OptimizationRule`, `InstructionOptimizationRule`, `FlowOptimizationRule`, `PatternMatchingRule` |

### Layer 5: Infrastructure

| API Module | Purpose | Key Classes |
|------------|---------|-------------|
| **Logging Framework** | Thread-safe logging with MDC support and maturity tracking | `D810Logger`, `LoggerConfigurator` |
| **Caching System** | High-performance caching with various eviction policies | `CacheImpl`, `LFU`, `lru_cache` |

## Common Patterns and Conventions

### Frozen/Mutable Object Pattern

D810 uses an immutable-by-default pattern for AST nodes to enable safe caching and sharing. The `AstProxy` class implements copy-on-write semantics.

```mermaid
stateDiagram-v2
    [*] --> Frozen: AST created and cached
    Frozen --> Frozen: Read operations<br/>(no copy needed)
    Frozen --> Mutable: First write operation<br/>(clone triggered)
    Mutable --> Mutable: Subsequent writes<br/>(no copy needed)
    Mutable --> [*]: AST consumed
```

**Key API Elements:**
- `AstBase.is_frozen` property - Check if an AST is immutable [src/d810/expr/p_ast.py:91]()
- `AstBase.freeze()` method - Make an AST immutable [src/d810/expr/p_ast.py:97]()
- `AstBase.clone()` method - Create a mutable copy [src/d810/expr/p_ast.py:94]()

**Sources:** [src/d810/expr/p_ast.py:80-135](), [src/d810/speedups/expr/c_ast.pyx:81-152]()

### Global Caching Architecture

D810 maintains global caches for performance, ensuring shared instances across subsystems.

| Cache | Purpose | Key | Location |
|-------|---------|-----|----------|
| `MOP_CONSTANT_CACHE` | Reuse constant `mop_t` objects | `(value, size)` | [src/d810/expr/utils.py:3]() |
| `MOP_TO_AST_CACHE` | Reuse AST templates | `(mop_key, str)` | [src/d810/expr/utils.py:3]() |

**Cache Key Generation:**

```mermaid
graph LR
    MOP["ida_hexrays.mop_t"] -->|get_mop_key| KEY["(type, size, ...)"]
    KEY -->|lookup| CACHE["MOP_TO_AST_CACHE"]
    CACHE -->|hit| PROXY["AstProxy(frozen_ast)"]
    CACHE -->|miss| BUILD["Build new AST"]
    BUILD -->|freeze + cache| CACHE
```

**Key Functions:**
- `get_mop_key()` - Generate hashable cache key from `mop_t` [src/d810/expr/ast.py:163]()
- `get_constant_mop()` - Retrieve cached constant operand [src/d810/expr/ast.py:162]()

**Sources:** [src/d810/expr/utils.py:132-136](), [src/d810/expr/ast.py:102-147](), [src/d810/expr/p_ast.py:55-68]()

### MDC Logging Pattern

D810's logging framework implements Mapped Diagnostic Context (MDC) for contextual logging. This allows maturity level and other context to be automatically included in all log messages within a scope.

```mermaid
sequenceDiagram
    participant Code
    participant D810Logger
    participant MDC_Storage
    
    Code->>D810Logger: update_maturity("LOCOPT")
    D810Logger->>MDC_Storage: set "maturity" = "LOCOPT"
    
    Code->>D810Logger: logger.info("Optimizing...")
    D810Logger->>MDC_Storage: get_mdc("maturity")
    MDC_Storage-->>D810Logger: "LOCOPT"
    D810Logger->>Log: "[LOCOPT] Optimizing..."
```

**Key API Elements:**
- `D810Logger.update_maturity(maturity: str)` - Set maturity in MDC [tests/unit/test_loggers.py:43]()
- `D810Logger.get_mdc(key: str)` - Retrieve value from MDC [tests/unit/test_loggers.py:44]()

**Sources:** [tests/unit/test_loggers.py:39-45](), [src/d810/core/logging.py:4-5]()

## Type System and Enumerations

D810 provides type-safe enumerations and metadata for Hex-Rays primitives, enabling structural pattern matching and efficient lookups.

```mermaid
classDiagram
    class OPCODES_INFO {
        +name: str
        +nb_operands: int
        +is_commutative: bool
        +symbol: str
    }
    
    class CTYPE_SIGNED_TABLE {
        +1: c_int8
        +2: c_int16
        +4: c_int32
        +8: c_int64
    }
    
    class AstBase {
        <<abstract>>
        +mop: mop_t
        +ast_index: int
        +is_node() bool
        +is_leaf() bool
        +is_constant() bool
    }
    
    class AstNode {
        +opcode: int
        +left: AstBase
        +right: AstBase
    }
    
    class AstLeaf {
        +name: str
        +mop: mop_t
    }
    
    AstBase <|-- AstNode
    AstBase <|-- AstLeaf
```

**Sources:** [src/d810/hexrays/hexrays_helpers.py:32-150](), [src/d810/expr/utils.py:6-17](), [src/d810/expr/ast.py:17-100]()

### Z3 Integration and Symbolic Analysis

D810 bridges the gap between IDA microcode and symbolic reasoning via Z3.

| Function | Input | Purpose |
|----------|-------|---------|
| `ast_to_z3_expression` | `AstNode \| AstLeaf` | Converts D810 AST to Z3 BitVec [src/d810/expr/z3_utils.py:173]() |
| `z3_check_mop_equality` | `mop_t, mop_t` | Semantically compares two operands [src/d810/expr/z3_utils.py:31]() |
| `create_z3_vars` | `list[AstLeaf]` | Generates symbolic variables for AST leaves [src/d810/expr/z3_utils.py:149]() |

**Sources:** [src/d810/expr/z3_utils.py:23-50](), [src/d810/expr/z3_utils.py:149-173]()

## Key API Interfaces

### AstBase Interface

All AST nodes implement the `AstBase` abstract interface (or the `AstBaseProtocol` for hot-reload safety).

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `is_node()` | `bool` | Check if instance is `AstNode` [src/d810/expr/ast.py:90]() |
| `is_leaf()` | `bool` | Check if instance is `AstLeaf` [src/d810/expr/ast.py:94]() |
| `is_constant()` | `bool` | Check if instance is constant [src/d810/expr/ast.py:98]() |
| `evaluate(dict)` | `int` | Symbolically execute with concrete values [src/d810/expr/p_ast.py:127]() |
| `get_depth_signature(depth)` | `list[str]` | Generate hierarchical key for pattern storage [src/d810/expr/p_ast.py:130]() |

**Sources:** [src/d810/expr/ast.py:80-101](), [src/d810/expr/p_ast.py:80-135]()

### PatternMatchingRule Interface

The `PatternMatchingRule` extends the basic optimization rule to provide pattern-based replacement logic.

| Attribute / Method | Purpose |
|--------------------|---------|
| `PATTERN` | Abstract property returning the search pattern [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:79]() |
| `REPLACEMENT_PATTERN` | Abstract property returning the replacement AST [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:84]() |
| `check_candidate()` | Optional hook for additional validation logic [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:127]() |
| `FUZZ_PATTERN` | Boolean flag to enable pattern variation generation [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:59]() |

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:57-131]()

## Subsection Navigation

The following subsections provide detailed API reference for each major component:

1. **[AST API](#8.1)** - Complete reference for `AstBase`, `AstNode`, `AstLeaf`, `AstConstant`, `AstProxy`, and AST builder functions.
2. **[Microcode Helpers API](#8.2)** - Reference for microcode wrappers, opcodes, and helper functions.
3. **[Optimization Rule Base Classes](#8.3)** - API for `OptimizationRule`, `InstructionOptimizationRule`, and `FlowOptimizationRule`.
4. **[Z3 Utilities API](#8.4)** - Reference for Z3 integration, AST-to-Z3 conversion, and symbolic checking.
5. **[CFG Manipulation API](#8.5)** - Reference for control flow graph transformation functions.

---

