<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 4 Language Features · fetched 2026-11-19 -->

# Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-guide/00-introduction.md](docs/user-guide/00-introduction.md)
- [docs/user-guide/01-get-started.md](docs/user-guide/01-get-started.md)
- [docs/user-guide/02-conventional-features.md](docs/user-guide/02-conventional-features.md)
- [docs/user-guide/03-convenience-features.md](docs/user-guide/03-convenience-features.md)
- [docs/user-guide/04-modules-and-access-control.md](docs/user-guide/04-modules-and-access-control.md)
- [docs/user-guide/05-capabilities.md](docs/user-guide/05-capabilities.md)
- [docs/user-guide/06-interfaces-generics.md](docs/user-guide/06-interfaces-generics.md)
- [docs/user-guide/07-autodiff.md](docs/user-guide/07-autodiff.md)
- [docs/user-guide/08-compiling.md](docs/user-guide/08-compiling.md)
- [docs/user-guide/09-reflection.md](docs/user-guide/09-reflection.md)
- [docs/user-guide/09-targets.md](docs/user-guide/09-targets.md)
- [docs/user-guide/10-link-time-specialization.md](docs/user-guide/10-link-time-specialization.md)
- [docs/user-guide/toc.html](docs/user-guide/toc.html)
- [tools/slang-unit-test/unit-test-function-reflection.cpp](tools/slang-unit-test/unit-test-function-reflection.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of Slang's advanced language features that extend beyond basic shader programming constructs. These features facilitate enhanced productivity, expressiveness, and cross-platform shader development by enabling modular compilation, type-safe polymorphism, automatic differentiation, and fine-grained capability management.

Slang maintains strong compatibility with HLSL while integrating modern programming paradigms inspired by languages such as Swift, Rust, and C#. The compiler lowers high-level AST constructs into a strictly-typed SSA-form intermediate representation (IR), where many language features are elaborated and optimized before backend code generation.

For deep technical details, see the child pages:
- [Automatic Differentiation](#4.1)
- [Capabilities System](#4.2)
- [Interfaces & Generics](#4.3)
- [Module System & Link-Time Specialization](#4.4)
- [Built-in Types & Meta Programming](#4.5)
- [Neural & Standard Modules](#4.6)

---

## Language Feature Categories

Slang's advanced language features broadly fall into several interrelated categories:

| Category           | Purpose                                   | Key Constructs                         |
|--------------------|-------------------------------------------|--------------------------------------|
| **Type System**    | Polymorphism and type-level computation    | `interface`, `extension`, `associatedtype` |
| **Generics**       | Parameterized types and values              | `GenericDecl`, type and value parameters, `where` constraints |
| **Automatic Differentiation** | First-class support for derivative computations | `[Differentiable]`, `DifferentialPair<T>`, `fwd_diff` and `bwd_diff` operators |
| **Modules**        | Separate compilation and modularity         | `module`, `import`, `export`, access control |
| **Capabilities**   | Target and stage feature gating             | `CapabilityAtom`, `[require(...)]` attributes, `CapabilitySet` |
| **Built-ins and Meta Programming** | Meta-programmed built-in types and intrinsic expansions | `core.meta.slang`, `hlsl.meta.slang`, intrinsic op declarations |
| **Neural and Standard Modules** | Higher-level domain-specific modules       | `ILayer`, `FFLayer`, cooperative matrix/vector acceleration |

Sources: [docs/user-guide/00-introduction.md:1-96](), [docs/user-guide/toc.html:1-94]()

---

## Type System and Interfaces

Slang's type system extends traditional shader types with a rich hierarchy of interfaces enabling generic and modular shader code organization. For detailed mechanics on witness tables, existential types, and dynamic dispatch, see [Interfaces & Generics](#4.3).

### Core Interface Hierarchy

```mermaid
graph TB
    IComparable["IComparable"]
    IArithmetic["IArithmetic"]
    ILogical["ILogical"]
    IRangedValue["IRangedValue"]
    IDefaultInitializable["IDefaultInitializable"]
    
    IArithmetic --> IComparable
    ILogical --> IComparable
    
    BuiltinArith["ScalarTypes"]
    
    BuiltinArith -.conformance.-> IArithmetic
    BuiltinArith -.conformance.-> ILogical
    BuiltinArith -.conformance.-> IRangedValue
    BuiltinArith -.conformance.-> IDefaultInitializable
```

Sources: [source/slang/core.meta.slang:139-175](), [docs/user-guide/06-interfaces-generics.md:10-73]()

### Interface Declaration and Conformance

A Slang `interface` declares required methods and associated types, and concrete types declare conformance through inheritance syntax or `extension` blocks. The compiler checks conformance during semantic analysis via visitors like `SemanticsVisitor` [source/slang/slang-check-decl.cpp:104-114]().

Sources: [source/slang/slang-check-decl.cpp:100-114](), [docs/user-guide/06-interfaces-generics.md:10-73]()

---

## Generics and Specialization

Slang generics enable writing parameterized code with compile-time type and value parameters, constrained by interface conformance. For details on generics lowering and any-value marshalling, see [Interfaces & Generics](#4.3).

### Generic Declaration Structure

```mermaid
graph TB
    GenericDecl["GenericDecl"]
    GenericTypeParam["GenericTypeParamDecl"]
    GenericValueParam["GenericValueParamDecl"]
    InnerDecl["InnerDecl"]
    
    GenericDecl --> GenericTypeParam
    GenericDecl --> GenericValueParam
    GenericDecl --> InnerDecl
```

Sources: [source/slang/slang-check-decl.cpp:169-172](), [docs/user-guide/06-interfaces-generics.md:74-135]()

---

## Automatic Differentiation

Slang offers first-class language and compiler support for automatic differentiation, critical for differentiable rendering and machine learning applications. For forward- and backward-mode specifics, `DifferentialPair<T>`, transcribers, and primal hoisting, see [Automatic Differentiation](#4.1).

Sources: [docs/user-guide/07-autodiff.md:1-89](), [source/slang/core.meta.slang:130-138]()

---

## Module System and Capabilities

### Module Organization and Link-Time Specialization

Slang organizes code into named modules (e.g., `core`, `hlsl`), supporting separate compilation, semantic isolation, and binary serialization in a RIFF-based format. For precompilation, extern/export declarations, and link-time constant/type specialization, see [Module System & Link-Time Specialization](#4.4).

Sources: [docs/user-guide/10-link-time-specialization.md:1-118](), [source/slang/core.meta.slang:1-2]()

### Capabilities System

Capabilities indicate explicitly which features, target platforms, or shader model extensions are required or available during compilation. For capability atoms, `CapabilitySet`, target/stage management, and `slang-capabilities.capdef`, see [Capabilities System](#4.2).

Sources: [source/slang/slang-ir-insts.h:250-260](), [source/slang/hlsl.meta.slang:40-72]()

---

## Built-in Types and Meta Programming

Slang's standard library relies on meta-programming definitions (`core.meta.slang`, `hlsl.meta.slang`) and intrinsic expansions. For details on texture type generation (`slang-core-module-textures.cpp`) and the FIDDLE meta-programming system, see [Built-in Types & Meta Programming](#4.5).

Sources: [source/slang/core.meta.slang:1-200](), [source/slang/hlsl.meta.slang:1-72]()

---

## Neural and Standard Modules

Specialized domain libraries such as the neural standard module (`source/standard-modules/neural/`) provide abstractions like `ILayer`, `FFLayer`, cooperative matrix/vector acceleration, and bindless storage. For details on their build and deployment pipeline, see [Neural & Standard Modules](#4.6).

Sources: [docs/user-guide/toc.html:1-94]()

---

## Cross-Space Reference Diagrams

### 1. Natural Language Features to Slang Code Entities

```mermaid
graph TD
    NLTypeSystem["NaturalLanguageTypeSystem"]
    NLGenerics["NaturalLanguageGenerics"]
    NLAutodiff["NaturalLanguageAutomaticDifferentiation"]
    NLModules["NaturalLanguageModuleSystem"]
    NLCapabilities["NaturalLanguageCapabilities"]

    SlangInterfaces["InterfaceDecl"]
    SlangGenerics["GenericDecl"]
    SlangAutoDiff["DifferentialPair"]
    SlangModules["ModuleDecl"]
    SlangCapabilities["CapabilitySet"]

    NLTypeSystem --> SlangInterfaces
    NLGenerics --> SlangGenerics
    NLAutodiff --> SlangAutoDiff
    NLModules --> SlangModules
    NLCapabilities --> SlangCapabilities
```

Sources: [source/slang/slang-check-decl.cpp:100-123](), [source/slang/slang-ir-insts.h:250-260]()

### 2. Slang Modules and Capabilities to IR Entities

```mermaid
graph LR
    IRModule["IRModule"]
    IRCapabilities["IRRequireCapabilityAtomDecoration"]
    IRInterfaces["WitnessTable"]
    IRGenericDecl["IRGenericDecl"]

    ModuleSystem["ModuleSystem"]
    CapabilitySystem["CapabilitySystem"]
    InterfaceGenerics["InterfaceAndGenerics"]
    AutoDiffSystem["AutoDiffSystem"]

    ModuleSystem --> IRModule
    CapabilitySystem --> IRCapabilities
    InterfaceGenerics --> IRInterfaces
    InterfaceGenerics --> IRGenericDecl
    AutoDiffSystem --> IRModule
    AutoDiffSystem --> IRCapabilities
```

Sources: [source/slang/slang-ir-insts.h:250-260](), [source/slang/slang-lower-to-ir.cpp:11-83]()

---

## Child Pages

- [Automatic Differentiation](#4.1)
- [Capabilities System](#4.2)
- [Interfaces & Generics](#4.3)
- [Module System & Link-Time Specialization](#4.4)
- [Built-in Types & Meta Programming](#4.5)
- [Neural & Standard Modules](#4.6)

---

## Sources

- [source/slang/hlsl.meta.slang:1-72]()
- [source/slang/core.meta.slang:1-200]()
- [source/slang/slang-check-decl.cpp:100-123, 169-172]()
- [source/slang/slang-check-expr.cpp:28-42, 178-185]()
- [source/slang/slang-lower-to-ir.cpp:11-83]()
- [source/slang/slang-ir-insts.h:250-260]()
- [source/slang/slang-parser.cpp:100-105]()
- [docs/user-guide/06-interfaces-generics.md:10-135]()
- [docs/user-guide/07-autodiff.md:1-89]()
- [docs/user-guide/10-link-time-specialization.md:1-118]()

---

