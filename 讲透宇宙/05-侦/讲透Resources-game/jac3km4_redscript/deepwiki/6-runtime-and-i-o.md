<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 6 Runtime and I/O · fetched 2026-11-16 -->

# Runtime and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/reds/boot.reds](assets/reds/boot.reds)
- [crates/compiler/backend/tests/data/implicit-convert.reds](crates/compiler/backend/tests/data/implicit-convert.reds)
- [crates/compiler/backend/tests/data/patmat.reds](crates/compiler/backend/tests/data/patmat.reds)
- [crates/compiler/backend/tests/data/result-type.reds](crates/compiler/backend/tests/data/result-type.reds)
- [crates/compiler/backend/tests/data/super.reds](crates/compiler/backend/tests/data/super.reds)
- [crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap](crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap)
- [crates/compiler/frontend/src/modules.rs](crates/compiler/frontend/src/modules.rs)
- [crates/io/src/bundle.rs](crates/io/src/bundle.rs)
- [crates/io/src/instr.rs](crates/io/src/instr.rs)
- [crates/scc/shared/src/report.rs](crates/scc/shared/src/report.rs)
- [crates/syntax/formatter/tests/formatted.rs](crates/syntax/formatter/tests/formatted.rs)

</details>



This section documents the runtime support systems and data serialization mechanisms that enable REDscript execution. The runtime and I/O subsystem consists of three main components: the Boot Library providing intrinsic functions, the Bundle Format for binary script serialization, and the AST data structures. For information about the compilation pipeline that produces these runtime artifacts, see [Compiler Components](#4). For details about language-level processing, see [Language Processing](#5).

## System Overview

The runtime and I/O infrastructure provides the foundation for REDscript execution through three interconnected subsystems:

```mermaid
graph TB
    subgraph "Runtime Support"
        BootLib["boot.reds<br/>Boot Library"]
        Intrinsics["Intrinsic Functions"]
        BootLib --> Intrinsics
    end
    
    subgraph "Data Serialization"
        Bundle["ScriptBundle"]
        BundleReader["BundleReader"]
        BundleWriter["WriteableBundle"]
        Bundle --> BundleReader
        Bundle --> BundleWriter
    end
    
    subgraph "Memory Representation"
        AST["AST Nodes"]
        Definitions["Definition Types"]
        StringPools["StringPool Collections"]
        AST --> Definitions
        Bundle --> StringPools
    end
    
    subgraph "Runtime Engine"
        InstrSet["Instruction Set"]
        TypeSystem["Runtime Types"]
        InstrSet --> TypeSystem
    end
    
    Intrinsics -.-> InstrSet
    Definitions --> Bundle
    TypeSystem --> Bundle
    
    Compiler[Compiler Backend] --> Bundle
    Runtime[REDengine Runtime] --> Bundle
    Runtime --> Intrinsics
```

**Sources:** [assets/reds/boot.reds](), [crates/io/src/bundle.rs](), [crates/io/src/instr.rs]()

## Boot Library Integration

The boot library serves as the bridge between compiled REDscript code and the runtime engine, providing essential intrinsic functions that cannot be implemented in REDscript itself:

```mermaid
graph LR
    subgraph "Array Operations"
        ArrayClear["ArrayClear<A>"]
        ArraySize["ArraySize<A>"]
        ArrayPush["ArrayPush<A>"]
        ArrayPop["ArrayPop<A>"]
        ArrayResize["ArrayResize<A>"]
    end
    
    subgraph "Type Conversions"
        ToString["ToString<A>"]
        EnumInt["EnumInt<A>"]
        IntEnum["IntEnum<A>"]
        ToVariant["ToVariant<A>"]
        FromVariant["FromVariant<A>"]
    end
    
    subgraph "Reference Management"
        AsRef["AsRef<A>"]
        Deref["Deref<A>"]
        RefToWeakRef["RefToWeakRef<A>"]
        WeakRefToRef["WeakRefToRef<A>"]
        IsDefined["IsDefined"]
    end
    
    subgraph "Function Abstractions"
        Function0["Function0<R>"]
        Function1["Function1<A,R>"]
        Function2["Function2<A,B,R>"]
    end
    
    Compiler2[Frontend] -.->|uses definitions| ArrayClear
    Compiler2 -.->|uses definitions| ToString
    Compiler2 -.->|uses definitions| AsRef
    Runtime2[Runtime Engine] --> ArrayClear
    Runtime2 --> ToString
    Runtime2 --> AsRef
```

**Sources:** [assets/reds/boot.reds:9-309]()

## Bundle Format Architecture

The `ScriptBundle` format provides efficient binary serialization for compiled REDscript programs, using string deduplication and indexed references:

```mermaid
graph TB
    subgraph "Bundle Header"
        Magic["Magic: 'REDS'"]
        Version["Version: 14"]
        Tables["Table Headers"]
        Magic --> Version
        Version --> Tables
    end
    
    subgraph "String Storage"
        StringData["StringData Section"]
        CNames["CName Pool"]
        TweakDbIds["TweakDB ID Pool"]
        Resources["Resource Pool"]
        Strings["String Pool"]
        
        StringData --> CNames
        StringData --> TweakDbIds
        StringData --> Resources
        StringData --> Strings
    end
    
    subgraph "Definition Storage"
        DefHeaders["Definition Headers"]
        DefBodies["Definition Bodies"]
        DefHeaders --> DefBodies
    end
    
    Tables --> StringData
    Tables --> DefHeaders
    
    BundleReader --> Magic
    ScriptBundle --> CNames
    WriteableBundle --> StringData
```

**Sources:** [crates/io/src/bundle.rs:67-88](), [crates/io/src/bundle.rs:108-167]()

## Instruction Set and Runtime Operations

The runtime instruction set provides low-level operations that map directly to REDengine capabilities:

| Category | Instructions | Purpose |
|----------|-------------|---------|
| Constants | `I32Const`, `StringConst`, `CNameConst` | Load literal values |
| Control Flow | `Jump`, `JumpIfFalse`, `Conditional` | Program flow control |
| Function Calls | `InvokeStatic`, `InvokeVirtual` | Function invocation |
| Array Operations | `ArrayPush`, `ArrayPop`, `ArraySize` | Dynamic array manipulation |
| Type Operations | `ToString`, `ToVariant`, `DynamicCast` | Runtime type conversions |
| Reference Operations | `AsRef`, `Deref`, `WeakRefToRef` | Reference management |

**Sources:** [crates/io/src/instr.rs:14-236]()

## Data Flow and Integration

The runtime and I/O systems integrate to provide complete script execution support:

```mermaid
flowchart LR
    Source["REDscript Source"] --> Frontend["Compiler Frontend"]
    Frontend --> Backend["Compiler Backend"]
    Backend --> Bundle["ScriptBundle"]
    
    Bundle --> BundleReader["BundleReader"]
    BundleReader --> Runtime["REDengine Runtime"]
    
    Runtime --> Intrinsics["Boot Library Intrinsics"]
    Runtime --> Instructions["Instruction Execution"]
    
    Instructions --> ArrayOps["Array Operations"]
    Instructions --> TypeOps["Type Conversions"]
    Instructions --> RefOps["Reference Management"]
    
    ArrayOps -.-> Intrinsics
    TypeOps -.-> Intrinsics
    RefOps -.-> Intrinsics
    
    Bundle --> StringPools["StringPool<T>"]
    Bundle --> Definitions["Definition Storage"]
```

**Sources:** [crates/io/src/bundle.rs:116-133](), [crates/io/src/bundle.rs:415-496](), [assets/reds/boot.reds:22-309]()

---

