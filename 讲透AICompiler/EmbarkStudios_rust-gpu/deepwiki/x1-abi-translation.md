<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · extra page ABI Translation · fetched 2026-11-17 -->

# ABI Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/abi.rs](crates/rustc_codegen_spirv/src/abi.rs)
- [crates/rustc_codegen_spirv/src/attr.rs](crates/rustc_codegen_spirv/src/attr.rs)
- [crates/rustc_codegen_spirv/src/builder/spirv_asm.rs](crates/rustc_codegen_spirv/src/builder/spirv_asm.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/constant.rs](crates/rustc_codegen_spirv/src/codegen_cx/constant.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/declare.rs](crates/rustc_codegen_spirv/src/codegen_cx/declare.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs](crates/rustc_codegen_spirv/src/codegen_cx/entry.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/type_.rs](crates/rustc_codegen_spirv/src/codegen_cx/type_.rs)
- [crates/rustc_codegen_spirv/src/linker/duplicates.rs](crates/rustc_codegen_spirv/src/linker/duplicates.rs)
- [crates/rustc_codegen_spirv/src/linker/import_export_link.rs](crates/rustc_codegen_spirv/src/linker/import_export_link.rs)
- [crates/rustc_codegen_spirv/src/linker/zombies.rs](crates/rustc_codegen_spirv/src/linker/zombies.rs)
- [crates/rustc_codegen_spirv/src/spirv_type.rs](crates/rustc_codegen_spirv/src/spirv_type.rs)
- [crates/rustc_codegen_spirv/src/symbols.rs](crates/rustc_codegen_spirv/src/symbols.rs)
- [docs/src/codegen-args.md](docs/src/codegen-args.md)
- [tests/ui/lang/consts/nested-ref-in-composite.stderr](tests/ui/lang/consts/nested-ref-in-composite.stderr)
- [tests/ui/lang/core/ptr/allocate_const_scalar.stderr](tests/ui/lang/core/ptr/allocate_const_scalar.stderr)
- [tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr](tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr)

</details>



## Purpose and Scope

This document details how Rust types and function calling conventions (Application Binary Interface, or ABI) are translated to SPIR-V equivalents in the rust-gpu compiler backend. This translation layer is a fundamental component that enables Rust code to be executed on GPUs via SPIR-V. For information about the subsequent code generation process that uses these translated types, see [Code Generation](#3.1.2).

## Type Translation System

At the core of the ABI translation system is the `ConvSpirvType` trait, which provides a unified interface for converting Rust types to SPIR-V types.

```mermaid
classDiagram
    class ConvSpirvType {
        <<trait>>
        spirv_type(span: Span, cx: &CodegenCx) -> Word
    }
    
    class TyAndLayout {
        ty: Ty
        abi: Abi
        fields: FieldsShape
        size: Size
        align: Align
    }
    
    class FnAbi {
        args: Vec~ArgAbi~
        ret: ArgAbi
    }
    
    class PointeeTy {
        Ty(TyAndLayout)
        Fn(PolyFnSig)
    }
    
    ConvSpirvType <|.. TyAndLayout : "implements"
    ConvSpirvType <|.. FnAbi : "implements"
    ConvSpirvType <|.. PointeeTy : "implements"
```

The trait is implemented for:

1. `TyAndLayout`: Handles translation of normal Rust types with their layout information
2. `FnAbi`: Handles translation of function signatures
3. `PointeeTy`: Handles types that can be pointed to (used for pointer type translation)

Sources: [crates/rustc_codegen_spirv/src/abi.rs:284-299](). 

## Rust ABI Adjustments

The rust-gpu compiler makes several adjustments to the standard Rust ABI to accommodate SPIR-V's requirements:

```mermaid
flowchart TD
    RustcABI["Rustc ABI"] --> |"ABI Adjustments"| SpirvABI["SPIR-V Compatible ABI"]
    
    RustcABI --> ExternC["extern 'C' functions"]
    ExternC --> Unadjusted["Change to Unadjusted ABI"]
    
    RustcABI --> FnAbiQueries["Function ABI Queries"]
    FnAbiQueries --> Readjust["Readjust Function ABI"]
    
    Readjust --> PreferDirect["Prefer PassMode::Direct"]
    Readjust --> AvoidCast["Avoid PassMode::Cast"]
    Readjust --> HandleZST["Skip zero-sized types"]
    
    Unadjusted --> SpirvABI
    PreferDirect --> SpirvABI
    AvoidCast --> SpirvABI
    HandleZST --> SpirvABI
```

Key adjustments include:

1. Converting `extern "C"` functions to `extern "unadjusted"` to avoid C ABI limitations
2. Readjusting function ABIs to prefer `PassMode::Direct` instead of more complex modes
3. Skipping zero-sized types in parameter lists
4. Avoiding `PassMode::Cast` which isn't supported in SPIR-V

Sources: [crates/rustc_codegen_spirv/src/abi.rs:33-95]().

## Primitive Type Mapping

The translation of primitive Rust types to SPIR-V types follows straightforward mapping rules:

| Rust Type | SPIR-V Type | Notes |
|-----------|-------------|-------|
| `bool` | `OpTypeBool` | Direct mapping |
| `i8`, `u8` | `OpTypeInt 8 [1/0]` | Requires `Int8` capability |
| `i16`, `u16` | `OpTypeInt 16 [1/0]` | Requires `Int16` capability |
| `i32`, `u32` | `OpTypeInt 32 [1/0]` | Core type, always available |
| `i64`, `u64` | `OpTypeInt 64 [1/0]` | Requires `Int64` capability |
| `f32` | `OpTypeFloat 32` | Core type, always available |
| `f64` | `OpTypeFloat 64` | Requires `Float64` capability |

Sources: [crates/rustc_codegen_spirv/src/spirv_type.rs:96-147]().

## Aggregate Type Translation

More complex types like structs, tuples, and arrays follow a structured translation process:

### Struct Translation Process

```mermaid
flowchart TD
    Start["Rust Struct/Tuple"] --> TypeCheck["Check ABI Type"]
    TypeCheck --> |"Aggregate"| ExtractFields["Extract Fields"]
    ExtractFields --> TranslateFields["Translate Field Types"]
    ExtractFields --> CalculateOffsets["Calculate Field Offsets"]
    TranslateFields --> CreateStruct["Create OpTypeStruct"]
    CalculateOffsets --> AddOffsetDecorations["Add Offset Decorations"]
    CreateStruct --> AddFieldNames["Add Field Names"]
    AddFieldNames --> FinalType["Final SPIR-V Type"]
```

The translation process for structs:
1. Extracts all fields and their offsets
2. Translates each field type to its SPIR-V equivalent
3. Creates an `OpTypeStruct` with the translated field types
4. Adds member decorations for field offsets
5. Adds member names if available

Sources: [crates/rustc_codegen_spirv/src/abi.rs:598-739]().

### Array Translation

```mermaid
flowchart TD
    ArrayType["Rust Array Type"] --> ElementType["Translate Element Type"]
    ElementType --> CheckSized["Check if Sized"]
    CheckSized --> |"Sized"| GetCount["Get Array Count"]
    CheckSized --> |"Unsized"| RuntimeArray["Create OpTypeRuntimeArray"]
    GetCount --> |"Count > 0"| FixedArray["Create OpTypeArray"]
    GetCount --> |"Count = 0"| ZST["Create Zero-Sized Type"]
    FixedArray --> AddStride["Add ArrayStride Decoration"]
    RuntimeArray --> AddStride
    AddStride --> FinalType["Final SPIR-V Type"]
```

For arrays, the translation handles three cases:
1. Fixed-size arrays become `OpTypeArray`
2. Unsized arrays (like slices) become `OpTypeRuntimeArray`
3. Zero-sized arrays get special handling to create empty types

Sources: [crates/rustc_codegen_spirv/src/abi.rs:636-668]().

## Function ABI Translation

Function types in SPIR-V consist of a return type and zero or more parameter types:

```mermaid
flowchart LR
    FnAbi["Rust Function ABI"] --> ReturnType["Process Return Type"]
    FnAbi --> ArgumentTypes["Process Argument Types"]
    
    ReturnType --> |"PassMode::Ignore"| VoidReturn["OpTypeVoid"]
    ReturnType --> |"PassMode::Direct"| DirectReturn["Normal Type"]
    
    ArgumentTypes --> FilterIgnored["Skip Ignored Args"]
    ArgumentTypes --> ProcessModes["Process Pass Modes"]
    
    ProcessModes --> |"PassMode::Direct"| DirectArgs["Single Argument"]
    ProcessModes --> |"PassMode::Pair"| PairArgs["Two Arguments"]
    
    VoidReturn --> CreateFunction["Create OpTypeFunction"]
    DirectReturn --> CreateFunction
    DirectArgs --> CreateFunction
    PairArgs --> CreateFunction
    
    CreateFunction --> FinalFnType["Final SPIR-V Function Type"]
```

Key aspects of function ABI translation:
1. Return types with `PassMode::Ignore` (void) become `OpTypeVoid`
2. Arguments with `PassMode::Ignore` (zero-sized types) are skipped
3. Arguments with `PassMode::Pair` (e.g., tuples with two scalars) are split into two separate arguments

Sources: [crates/rustc_codegen_spirv/src/abi.rs:301-340]().

## Recursive Type Handling

Rust allows recursive types (types that contain pointers to themselves), but SPIR-V has limitations. A specialized mechanism is implemented to handle this:

```mermaid
flowchart TD
    PointerType["Pointer Type"] --> CheckCache["Check RecursivePointeeCache"]
    
    CheckCache --> |"Not in cache"| BeginTranslation["Begin Translation"]
    CheckCache --> |"Already defining"| EmitForward["Emit Forward Pointer"]
    CheckCache --> |"Already defined"| UseExisting["Use Existing ID"]
    
    BeginTranslation --> MarkDefining["Mark as Defining"]
    MarkDefining --> TranslatePointee["Translate Pointee Type"]
    TranslatePointee --> DefinePointer["Define OpTypePointer"]
    DefinePointer --> UpdateCache["Mark as Defined"]
    
    EmitForward --> ForwardPointer["Create OpTypeForwardPointer"]
    ForwardPointer --> MarkForward["Mark with Forward Pointer"]
    
    UseExisting --> ReturnID["Return Existing ID"]
```

This approach uses a `RecursivePointeeCache` with three possible states:
1. `Defining`: Currently in the process of translating
2. `DefiningWithForward`: Detected recursion, emitted a forward pointer
3. `Defined`: Translation is complete

Sources: [crates/rustc_codegen_spirv/src/abi.rs:177-261]().

## ScalarPair Handling

ScalarPair is a special ABI mechanism for handling types that contain exactly two scalar values:

```mermaid
flowchart TD
    ScalarPair["ScalarPair Type"] --> CheckNewtypeUnwrap["Check for Newtype"]
    
    CheckNewtypeUnwrap --> |"Single non-ZST field with same layout"| Unwrap["Unwrap to Field Type"]
    CheckNewtypeUnwrap --> |"Otherwise"| CreateStruct["Create Struct Type"]
    
    CreateStruct --> CalculateOffsets["Calculate Field Offsets"]
    CalculateOffsets --> TranslateScalarA["Translate First Scalar"]
    CalculateOffsets --> TranslateScalarB["Translate Second Scalar"]
    
    TranslateScalarA --> CombineFields["Combine into ADT Type"]
    TranslateScalarB --> CombineFields
    
    Unwrap --> FinalType["Final SPIR-V Type"]
    CombineFields --> FinalType
```

ScalarPair handling includes special optimizations:
1. Newtypes that wrap a pair are unwrapped to avoid unnecessary nesting
2. Offset calculations respect alignment requirements
3. Special handling for accessing elements in function ABI

Sources: [crates/rustc_codegen_spirv/src/abi.rs:374-443](), [crates/rustc_codegen_spirv/src/abi.rs:459-479]().

## Entry Point Interface Translation

Entry points in SPIR-V shaders have special requirements for their parameters:

```mermaid
flowchart TD
    EntryParam["Entry Point Parameter"] --> RefOrValue["Check Reference or Value"]
    
    RefOrValue --> |"Value"| InputSC["Input Storage Class"]
    RefOrValue --> |"&T"| ReadOnly["Read-only Reference"]
    RefOrValue --> |"&mut T"| ReadWrite["Read-write Reference"]
    
    ReadOnly --> StorageClassSource["Determine Storage Class Source"]
    ReadWrite --> StorageClassSource
    
    StorageClassSource --> |"From #[spirv] attribute"| AttrStorage["Use Attribute SC"]
    StorageClassSource --> |"From type"| TypeStorage["Use Type-deduced SC"]
    StorageClassSource --> |"Default"| DefaultSC["Use Default SC"]
    
    AttrStorage --> InterfaceVariableType["Determine Interface Type"]
    TypeStorage --> InterfaceVariableType
    DefaultSC --> InterfaceVariableType
    InputSC --> InterfaceVariableType
    
    InterfaceVariableType --> |"Needs Interface Block"| CreateBlock["Create Interface Block"]
    InterfaceVariableType --> |"Direct interface"| CreateVar["Create OpVariable"]
    
    CreateBlock --> AddBlockDecoration["Add Block Decoration"]
    AddBlockDecoration --> CreateBlockVar["Create Block Variable"]
    
    CreateVar --> AddDecorations["Add Interface Decorations"]
    CreateBlockVar --> AddDecorations
    
    AddDecorations --> EntryInterface["Add to OpEntryPoint Interface"]
```

The entry point interface translation process:
1. Determines whether parameters are passed by value or reference
2. Figures out the appropriate storage class (Input, Output, UniformConstant, etc.)
3. Creates interface blocks for certain storage classes (PushConstant, Uniform, StorageBuffer)
4. Adds the appropriate decorations (Location, BuiltIn, DescriptorSet, etc.)
5. Connects the parameters to the entry point interface

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs:56-213](), [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs:214-418](), [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs:419-629]().

## Intrinsic Type Translation

Certain Rust types can be marked with attributes like `#[spirv(generic_image_type)]` to indicate special SPIR-V types:

```mermaid
flowchart TD
    CheckAttributes["Check for #[spirv(...)] Attributes"] --> |"Has Attribute"| IntrinsicType["Process Intrinsic Type"]
    CheckAttributes --> |"No Attribute"| NormalTranslation["Normal Type Translation"]
    
    IntrinsicType --> |"generic_image_type"| ImageType["OpTypeImage"]
    IntrinsicType --> |"sampler"| SamplerType["OpTypeSampler"]
    IntrinsicType --> |"acceleration_structure"| AccelType["OpTypeAccelerationStructureKHR"]
    IntrinsicType --> |"ray_query"| RayQueryType["OpTypeRayQueryKHR"]
    
    ImageType --> TypeParams["Process Type Parameters"]
    TypeParams --> FinalIntrinsicType["Final SPIR-V Type"]
    
    SamplerType --> FinalIntrinsicType
    AccelType --> FinalIntrinsicType
    RayQueryType --> FinalIntrinsicType
    NormalTranslation --> FinalType["Final SPIR-V Type"]
```

Intrinsic types allow Rust code to interact with SPIR-V specific features:
1. Images and textures with specific formats and dimensions
2. Samplers for texture sampling operations
3. Acceleration structures for ray tracing
4. Ray queries for ray intersection testing

Sources: [crates/rustc_codegen_spirv/src/abi.rs:789-896](), [crates/rustc_codegen_spirv/src/attr.rs:58-69]().

## Linking and Import/Export

After the initial type translation, rust-gpu performs linking to connect imported and exported symbols:

```mermaid
flowchart LR
    TranslatedModules["Translated Modules"] --> TypeMap["Build Type Map"]
    TypeMap --> MatchImportExport["Match Import/Export Pairs"]
    
    MatchImportExport --> CheckTypes["Check Type Compatibility"]
    CheckTypes --> |"Types Match"| BuildRewriteRules["Build Rewrite Rules"]
    CheckTypes --> |"Types Don't Match"| Error["Error: Type Mismatch"]
    
    BuildRewriteRules --> KillLinkage["Remove Linkage Instructions"]
    BuildRewriteRules --> RewriteUses["Rewrite ID Uses"]
    
    KillLinkage --> LinkedModule["Linked SPIR-V Module"]
    RewriteUses --> LinkedModule
```

The import/export linking process:
1. Identifies all exported symbols and their types
2. Matches imported symbols with their exported counterparts
3. Verifies type compatibility between imports and exports
4. Builds rewrite rules to replace imported IDs with exported ones
5. Removes linkage instructions and updates all uses

Sources: [crates/rustc_codegen_spirv/src/linker/import_export_link.rs:8-285]().

## Type Deduplication

To optimize the SPIR-V module, rust-gpu performs type deduplication:

```mermaid
flowchart TD
    Module["SPIR-V Module"] --> DuplicateSearch["Search for Duplicate Types"]
    DuplicateSearch --> BuildTypeMap["Build Type Equivalence Map"]
    BuildTypeMap --> RewriteRules["Create Rewrite Rules"]
    RewriteRules --> UpdateReferences["Update All References"]
    UpdateReferences --> RemoveDuplicates["Remove Duplicate Definitions"]
    RemoveDuplicates --> OptimizedModule["Optimized Module"]
```

Deduplication applies to:
1. Type definitions with the same structure
2. Constants with the same value and type
3. Extensions and capabilities
4. External instruction imports

Sources: [crates/rustc_codegen_spirv/src/linker/duplicates.rs:14-340]().

## Type-Related Zombie Handling

Rust-GPU uses a "zombie" system to mark and track invalid operations or types:

```mermaid
flowchart TD
    InvalidOperation["Invalid Operation/Type"] --> MarkZombie["Mark as Zombie"]
    MarkZombie --> SpreadInfection["Spread Zombie Infection"]
    
    SpreadInfection --> UsesMarked["Mark Values Using Zombies"]
    UsesMarked --> FunctionsUsing["Mark Functions Using Zombies"]
    
    FunctionsUsing --> EntryPointCheck["Check Entry Points"]
    EntryPointCheck --> |"Entry Point Uses Zombie"| ReportError["Report Error with Chain"]
    EntryPointCheck --> |"No Entry Points Affected"| RemoveZombies["Remove Zombie Code"]
    
    ReportError --> FinalModule["Final Module"]
    RemoveZombies --> FinalModule
```

The zombie system helps with:
1. Marking invalid operations (e.g., unsupported pointer casts)
2. Tracking infection through the dependency graph
3. Providing detailed error messages when entry points are affected
4. Cleaning up zombified code that doesn't affect entry points

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:15-201](), [crates/rustc_codegen_spirv/src/linker/zombies.rs:202-284]().

In conclusion, ABI translation in rust-gpu involves a complex set of transformations to bridge the gap between Rust's type system and SPIR-V's requirements, enabling shader code written in Rust to execute efficiently on GPUs.

---

