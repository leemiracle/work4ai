<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/RegenerateDllExports.cmake](cmake/RegenerateDllExports.cmake)
- [docs/design/README.md](docs/design/README.md)
- [docs/design/autodiff.md](docs/design/autodiff.md)
- [docs/design/autodiff/basics.md](docs/design/autodiff/basics.md)
- [docs/design/autodiff/decorators.md](docs/design/autodiff/decorators.md)
- [docs/design/autodiff/ir-overview.md](docs/design/autodiff/ir-overview.md)
- [docs/design/autodiff/types.md](docs/design/autodiff/types.md)
- [docs/design/capabilities.md](docs/design/capabilities.md)
- [docs/design/casting.md](docs/design/casting.md)
- [docs/design/coding-conventions.md](docs/design/coding-conventions.md)
- [docs/design/decl-refs.md](docs/design/decl-refs.md)
- [docs/design/existential-types.md](docs/design/existential-types.md)
- [docs/design/experimental.md](docs/design/experimental.md)
- [docs/design/interfaces.md](docs/design/interfaces.md)
- [docs/design/ir.md](docs/design/ir.md)
- [docs/design/overview.md](docs/design/overview.md)
- [extras/macos-notarize.json](extras/macos-notarize.json)
- [extras/macos-sign.json](extras/macos-sign.json)
- [slang-tag-version.h.in](slang-tag-version.h.in)
- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)

</details>



This page defines Slang compiler terminology and connects each term to the code entities that implement or represent it. Its scope is the compiler front end, semantic checking, IR, standard-library declarations, and code-generation concepts visible in the cited source excerpts. [source/slang/slang-parser.cpp:97-110](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-emit.cpp:15-26]()

Sources: [source/slang/slang-parser.cpp:97-110](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-emit.cpp:15-26]()

## 1. Core Compiler Concepts

### Abstract Syntax Tree (AST)

The **Abstract Syntax Tree (AST)** is the compiler’s structured representation of parsed source. The parser builds declarations and expressions in an `ASTBuilder` context, while maintaining scopes used for declaration insertion and name lookup. The `Parser` stores the `ASTBuilder`, `NamePool`, token reader, current module, and current and lookup scopes. [source/slang/slang-parser.cpp:114-143]()

The parser creates and pushes scopes as it enters containers. A pushed container scope becomes the container’s `ownedScope`; lookup scopes can also be pushed without replacing that owned scope. [source/slang/slang-parser.cpp:155-179]()

Sources: [source/slang/slang-parser.cpp:114-143](), [source/slang/slang-parser.cpp:155-179]()

### Semantic Analysis (Checking)

**Semantic analysis**, also called **checking**, validates declarations and expressions and resolves their meaning. Declaration checking coordinates the broader checking flow because declarations contain statements, types, and expressions. Expression checking is implemented separately; overload resolution and conversions are called out as separate areas of checking logic. [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-check-expr.cpp:4-12]()

`DeclCheckState` records checking progress. For example, `moveTemp` creates a local temporary declaration and marks it `DefinitionChecked`. [source/slang/slang-check-expr.cpp:68-80]()

Sources: [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-check-expr.cpp:4-12](), [source/slang/slang-check-expr.cpp:68-80]()

### Intermediate Representation (IR)

**Intermediate Representation (IR)** is the compiler’s lower-level representation used in optimization and code generation. The lowering implementation describes the IR as a simpler SSA representation produced from the AST. IR instructions track their operands and uses; `IRUse::init` links a use into the used instruction’s use list, and `IRUse::clear` removes it. [source/slang/slang-lower-to-ir.cpp:54-61](), [source/slang/slang-ir.cpp:137-218]()

`slang-ir-insts.h` extends the core IR definitions with concrete instructions and a builder abstraction. The file includes generated instruction definitions through `slang-ir-insts.h.fiddle`. [source/slang/slang-ir-insts.h:4-20]()

Sources: [source/slang/slang-lower-to-ir.cpp:54-61](), [source/slang/slang-ir.cpp:137-218](), [source/slang/slang-ir-insts.h:4-20]()

### Lowering

**Lowering** translates the checked AST into IR. The lowering code emits instructions into an `IRGenContext`, which tracks the current insertion point, such as the basic block receiving emitted instructions. Lowering a statement may emit instructions or change that insertion point to reflect control flow. [source/slang/slang-lower-to-ir.cpp:54-61]()

An expression does not always correspond to one IR value. `LoweredValInfo` represents simple IR values, pointer-backed l-values, bound members and storage, swizzled l-values, and other AST-level or aggregate cases. This lets lowering preserve source-language concepts that do not map directly to one IR pointer or value. [source/slang/slang-lower-to-ir.cpp:63-82](), [source/slang/slang-lower-to-ir.cpp:116-158]()

Sources: [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-lower-to-ir.cpp:116-158]()

### L-Value and R-Value

An **l-value** denotes a location that can be read or written; an **r-value** is the value obtained from an expression. Slang supports l-values that cannot be represented as a single pointer, such as a vector swizzle, and l-values passed to `out` or `in out` parameters. `LoweredValInfo` carries this distinction into lowering; its `Ptr` flavor represents an l-value as an IR pointer, while other flavors represent more complex l-values. [source/slang/slang-lower-to-ir.cpp:71-82](), [source/slang/slang-lower-to-ir.cpp:124-158]()

Sources: [source/slang/slang-lower-to-ir.cpp:71-82](), [source/slang/slang-lower-to-ir.cpp:124-158]()

## 2. System Architecture Mapping

The diagrams below associate familiar compiler concepts with names that can be searched in the source tree. The parser’s `Parser` and `TokenReader`, semantic-checking code, and lowering’s `IRGenContext` and `LoweredValInfo` provide the code-side anchors shown here. [source/slang/slang-parser.cpp:114-143](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-lower-to-ir.cpp:54-82]()

### Data Flow: Source to IR

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Source["Source text"]
        Tokens["Tokens"]
        Tree["Parsed syntax tree"]
        Checked["Semantically checked program"]
        IR["Lowered SSA IR"]
    end

    subgraph "Code Entity Space"
        TokenReader["TokenReader"]
        Parser["Parser"]
        ASTBuilder["ASTBuilder"]
        DeclChecking["slang-check-decl.cpp"]
        ExprChecking["slang-check-expr.cpp"]
        IRGenContext["IRGenContext"]
        LoweredValInfo["LoweredValInfo"]
    end

    Source --> TokenReader
    TokenReader --> Parser
    Parser --> ASTBuilder
    ASTBuilder --> Tree
    Tree --> DeclChecking
    Tree --> ExprChecking
    DeclChecking --> Checked
    ExprChecking --> Checked
    Checked --> IRGenContext
    IRGenContext --> LoweredValInfo
    LoweredValInfo --> IR
```

Sources: [source/slang/slang-parser.cpp:114-143](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-check-expr.cpp:4-12](), [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-lower-to-ir.cpp:116-158]()

### IR to Target Output

The emission entry point includes multiple target emitter implementations and IR transformation headers. For SPIR-V, `slang-emit-spirv.cpp` translates a Slang IR module into a SPIR-V module, using an intermediate instruction structure to manage ordering constraints. For C-like targets, `CLikeSourceEmitter` selects source-language behavior based on the code-generation target. [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-spirv.cpp:25-38](), [source/slang/slang-emit-spirv.cpp:115-118](), [source/slang/slang-emit-c-like.cpp:47-117]()

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        SlangIR["Slang IR module"]
        Target["Requested output target"]
        Output["Target code or module"]
    end

    subgraph "Code Entity Space"
        EmitEntry["slang-emit.cpp"]
        SpirvEmitter["slang-emit-spirv.cpp"]
        SpvInst["SpvInst"]
        Sections["SpvLogicalSectionID"]
        CLikeEmitter["CLikeSourceEmitter"]
        TargetFormat["getTargetFormat"]
    end

    SlangIR --> EmitEntry
    Target --> TargetFormat
    TargetFormat --> CLikeEmitter
    EmitEntry --> SpirvEmitter
    SpirvEmitter --> Sections
    SpirvEmitter --> SpvInst
    SpvInst --> Output
    CLikeEmitter --> Output
```

Sources: [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-spirv.cpp:25-38](), [source/slang/slang-emit-spirv.cpp:76-94](), [source/slang/slang-emit-spirv.cpp:115-162](), [source/slang/slang-emit-c-like.cpp:47-117]()

## 3. Specialized Terminology

| Term | Definition | Code pointer |
|---|---|---|
| **Capability set** | A collection of capabilities used to describe target or feature support. `IRCapabilitySet` exposes it through `getCaps()`. | [source/slang/slang-ir-insts.h:27-32]() |
| **Decoration** | IR metadata represented by an `IRDecoration` instruction. Specific subclasses carry information such as a source declaration, target-specific definition, intrinsic operation, or name hint. | [source/slang/slang-ir-insts.h:34-50](), [source/slang/slang-ir-insts.h:75-143](), [source/slang/slang-ir-insts.h:212-222]() |
| **Diagnostic sink** | The destination used to report diagnostics. IR diagnostic helpers use a `DiagnosticSink` to report call-site information. | [source/slang/slang-ir.cpp:57-80]() |
| **Existential** | A value whose interface type hides a concrete type and its conformance witness. Opening an existential exposes a value of the hidden concrete type while retaining knowledge of its interface conformance. | [source/slang/slang-check-expr.cpp:161-179]() |
| **FIDDLE** | The marker used in the IR instruction header to connect declarations with generated instruction definitions. | [source/slang/slang-ir-insts.h:17-20]() |
| **Magic type** | A standard-library type marked with `__magic_type` so the compiler recognizes it as a special type. For example, `IBufferDataLayout` is marked as a builtin magic type. | [source/slang/hlsl.meta.slang:18-32]() |
| **Module** | A unit represented by a `ModuleDecl` in parser state; the parser tracks the current module while parsing. | [source/slang/slang-parser.cpp:132-143](), [source/slang/slang-parser.cpp:199-201]() |
| **Name hint** | An IR decoration that supplies a desired name for symbol naming or debug information. | [source/slang/slang-ir-insts.h:212-222]() |
| **Target-specific decoration** | IR metadata that carries target capabilities and can optionally carry a type predicate and scrutinee. | [source/slang/slang-ir-insts.h:75-103]() |
| **Witness** | Evidence that a concrete type conforms to an interface. Existential opening treats a value as a concrete type, a witness of conformance, and the concrete value. | [source/slang/slang-check-expr.cpp:165-179]() |

Sources: [source/slang/slang-ir-insts.h:27-50](), [source/slang/slang-ir-insts.h:75-143](), [source/slang/slang-ir-insts.h:212-222](), [source/slang/slang-ir.cpp:57-80](), [source/slang/slang-check-expr.cpp:161-179](), [source/slang/slang-ir-insts.h:17-20](), [source/slang/hlsl.meta.slang:18-32](), [source/slang/slang-parser.cpp:132-143]()

## 4. Backend & Target Concepts

### SPIR-V Logical Sections

Although a SPIR-V module is encoded as a linear stream of words, the specification imposes ordering constraints on instructions. `SpvLogicalSectionID` groups instructions into logical sections such as `Capabilities`, `EntryPoints`, `Annotations`, `ConstantsAndTypes`, and `FunctionDefinitions`. [source/slang/slang-emit-spirv.cpp:46-74](), [source/slang/slang-emit-spirv.cpp:76-94]()

`SpvInstParent` represents a parent that holds child instructions and can append them or recursively flatten them into SPIR-V words. `SpvInst` is the mutable representation of an instruction and can itself act as a parent. This structure supports emission where instruction ordering and function or block containment matter. [source/slang/slang-emit-spirv.cpp:99-118](), [source/slang/slang-emit-spirv.cpp:125-162]()

Sources: [source/slang/slang-emit-spirv.cpp:46-94](), [source/slang/slang-emit-spirv.cpp:99-118](), [source/slang/slang-emit-spirv.cpp:125-162]()

### Type Layout

A **data layout** identifies how buffer data is laid out for a target or use. In `hlsl.meta.slang`, `IBufferDataLayout` is the interface for buffer layouts. Its implementations include `DefaultDataLayout`, `DefaultPushConstantDataLayout`, `Std140DataLayout`, `Std430DataLayout`, `ScalarDataLayout`, and `CDataLayout`. [source/slang/hlsl.meta.slang:18-71]()

`Std140DataLayout` and `Std430DataLayout` carry target requirements in the standard-library declarations. `AppendStructuredBuffer` takes a layout type parameter `L`, defaulting to `DefaultDataLayout`; its documentation describes that parameter as relevant to SPIR-V generation and ignored on other targets. [source/slang/hlsl.meta.slang:40-61](), [source/slang/hlsl.meta.slang:102-125]()

Sources: [source/slang/hlsl.meta.slang:18-71](), [source/slang/hlsl.meta.slang:102-125]()

### Target Code Generation

`slang-emit.cpp` includes emitter implementations for multiple output formats, including HLSL, GLSL, C++, CUDA, Metal, WGSL, LLVM, and the VM. The C-like emitter maps a `CodeGenTarget` to a `SourceLanguage`; for example, `CPPSource` maps to `CPP`, `CUDASource` to `CUDA`, and `WGSL` to `WGSL`. [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-c-like.cpp:47-102]()

```mermaid
flowchart LR
    subgraph "Code Generation Entities"
        Emit["slang-emit.cpp"]
        CLike["CLikeSourceEmitter"]
        TargetMap["getSourceLanguage"]
        Spirv["slang-emit-spirv.cpp"]
        SpirvStructure["SpvInstParent"]
        HlslInclude["slang-emit-hlsl.cpp"]
        CppInclude["slang-emit-cpp.cpp"]
        CudaInclude["slang-emit-cuda.cpp"]
    end

    IR["IR module"] --> Emit
    Emit --> Spirv
    Emit --> CLike
    CLike --> TargetMap
    CLike --> HlslInclude
    CLike --> CppInclude
    CLike --> CudaInclude
    Spirv --> SpirvStructure
```

Sources: [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-c-like.cpp:47-117](), [source/slang/slang-emit-spirv.cpp:125-162]()

## 5. Meta-Programming & Built-ins

### Standard Library (Core/HLSL Meta)

Slang’s `.meta.slang` files declare language-level types, interfaces, modifiers, and target-aware built-ins. `core.meta.slang` defines aliases such as `float32_t`, `int32_t`, and `uint32_t`, and declares language syntax for modifiers including `constexpr`, `pervertex`, `unorm`, and `snorm`. [source/slang/core.meta.slang:1-28](), [source/slang/core.meta.slang:34-78]()

The HLSL compatibility library declares `IBufferDataLayout` and concrete buffer-layout types, along with resource types such as `AppendStructuredBuffer`. Attributes including `__magic_type`, `__intrinsic_type`, and `__intrinsic_op` connect declarations to compiler-recognized types or operations. [source/slang/hlsl.meta.slang:18-71](), [source/slang/hlsl.meta.slang:121-130]()

Sources: [source/slang/core.meta.slang:1-28](), [source/slang/core.meta.slang:34-78](), [source/slang/hlsl.meta.slang:18-71](), [source/slang/hlsl.meta.slang:121-130]()

### Capability System

A **capability** describes support for a feature or target condition. `IRCapabilitySet` stores the IR-level capability set, and `IRTargetSpecificDecoration` associates target capabilities with a definition; it can also include a type predicate and type scrutinee. [source/slang/slang-ir-insts.h:27-32](), [source/slang/slang-ir-insts.h:75-103]()

The semantic-checking utilities provide `diagnoseCapabilityErrors`, which suppresses capability diagnostics when the `IgnoreCapabilities` compiler option is set. [source/slang/slang-check-impl.h:17-39]()

Sources: [source/slang/slang-ir-insts.h:27-32](), [source/slang/slang-ir-insts.h:75-103](), [source/slang/slang-check-impl.h:17-39]()