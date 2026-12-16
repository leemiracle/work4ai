<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 3 Symbolic Algebra (amoco.cas) · fetched 2026-11-16 -->

# Symbolic Algebra (amoco.cas)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/expressions.py](amoco/cas/expressions.py)
- [amoco/cas/mapper.py](amoco/cas/mapper.py)

</details>



The `amoco.cas` package serves as the core Computer Algebra System (CAS) for Amoco. It provides a rich hierarchy of symbolic expressions, functional state maps (`mapper`), execution tracing, and interfaces to SMT solvers. These symbolic abstractions allow Amoco to perform static analysis, path predicate generation, and symbolic execution across diverse instruction set architectures.

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- **3.1** [Expression Classes](#3.1)
- **3.2** [Mappers and State Tracking](#3.2)
- **3.3** [SMT Solver Integration](#3.3)

---

## 3.1. Expression Classes

All symbolic data representation in Amoco relies on the expression class hierarchy rooted at `exp` [amoco/cas/expressions.py:10-12](). Expressions are immutable-like objects representing constants, registers, variables, memory pointers, operations, and vectors. 

The package defines various bit-mask categories (`et_cst`, `et_reg`, `et_mem`, `et_ptr`, `et_vec`, etc.) [amoco/cas/expressions.py:83-99]() to rapidly query expression types via type flags. Expressions support overloaded operators for arithmetic, bitwise manipulation, and slicing, making it straightforward to construct and simplify complex symbolic expressions derived from instruction semantics.

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub6 ["Code Entity Space"]
    
    sub5 -->|"Core Base Class"| sub6
    sub5 -->|"Constant Value"| sub6
    sub5 -->|"Register"| sub6
    sub5 -->|"Memory Access"| sub6

    sub6 --> A["exp (amoco/cas/expressions.py:107)"]
    A --> B["cst (Constant)"]
    A --> C["reg (Register)"]
    A --> D["mem (Memory Reference)"]
    A --> E["ptr (Pointer Expression)"]
    A --> F["op / uop (Operations)"]
    A --> G["slc (Slicing)"]
```

*Title: Expression Hierarchy Mapping*

For details on individual expression classes, type masks, and simplification heuristics, see [Expression Classes](#3.1).

**Sources:**
- `amoco/cas/expressions.py:1-2471`

---

## 3.2. Mappers and State Tracking

A `mapper` is a symbolic functional representation of the execution of a set of instructions [amoco/cas/mapper.py:33-35](). It maps storage locations (registers and memory pointers) to their respective symbolic expressions. 

Key components of the state tracking framework include:
- **Mappings (`__map`)**: Ordered lists of variable or register assignments reflecting execution order [amoco/cas/mapper.py:43-47]().
- **Memory Maps (`__Mem`)**: Symbolic memory zones managing reads, writes, and pointer aliasing resolution [amoco/cas/mapper.py:48-49, 183-202]().
- **Conditions (`conds`)**: Predicates collected along an execution path that must hold true [amoco/cas/mapper.py:50]().

```mermaid
graph TD
    sub7 ["Execution Flow"]
    sub8 ["Mapper Architecture"]

    sub7 -->|"Instruction List"| sub8
    sub7 -->|"State Updates"| sub8

    sub8 --> M["mapper (amoco/cas/mapper.py:33)"]
    M --> MAP["generation / __map"]
    M --> MEM["MemoryMap (__Mem)"]
    M --> CND["conds (Path Conditions)"]
```

*Title: Mapper State Architecture*

For details on state tracking, expression composition, memory aliasing, and functional block maps, see [Mappers and State Tracking](#3.2).

**Sources:**
- `amoco/cas/mapper.py:1-496`

---

## 3.3. SMT Solver Integration

To reason about feasibility, path constraints, and branch targets during advanced static analysis, Amoco translates expressions into representations compatible with SMT-LIB and the Z3 solver backend. 

The SMT integration module handles:
- Translating Amoco `exp` objects and `mapper` conditions into SMT assertions.
- Managing solver contexts and variable bindings.
- Performing satisfiability queries used primarily in solver-assisted path-predicate disassembly and control flow graph recovery.

For details on translation routines, Z3 interface usage, and path-predicate queries, see [SMT Solver Integration](#3.3).

---

