<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 3 Annotation System · fetched 2026-11-19 -->

# Annotation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/FIRRTL/FIRRTLAnnotations.md](docs/Dialects/FIRRTL/FIRRTLAnnotations.md)
- [include/circt/Dialect/FIRRTL/AnnotationDetails.h](include/circt/Dialect/FIRRTL/AnnotationDetails.h)
- [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h)
- [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp)
- [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp](lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp)
- [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp)
- [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir)
- [test/Dialect/FIRRTL/SFCTests/data-taps.fir](test/Dialect/FIRRTL/SFCTests/data-taps.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup-errors.fir](test/Dialect/FIRRTL/SFCTests/dedup-errors.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup.fir](test/Dialect/FIRRTL/SFCTests/dedup.fir)
- [test/Dialect/FIRRTL/annotations-errors.fir](test/Dialect/FIRRTL/annotations-errors.fir)
- [test/Dialect/FIRRTL/annotations-errors.mlir](test/Dialect/FIRRTL/annotations-errors.mlir)
- [test/Dialect/FIRRTL/annotations.fir](test/Dialect/FIRRTL/annotations.fir)
- [test/Dialect/FIRRTL/annotations.mlir](test/Dialect/FIRRTL/annotations.mlir)
- [test/Dialect/FIRRTL/grand-central-errors.mlir](test/Dialect/FIRRTL/grand-central-errors.mlir)
- [test/Dialect/FIRRTL/grand-central.mlir](test/Dialect/FIRRTL/grand-central.mlir)
- [test/firtool/name-preservation.fir](test/firtool/name-preservation.fir)

</details>



This document describes FIRRTL's annotation system, which provides a mechanism to attach arbitrary metadata to circuit elements and control compilation behavior. Annotations are used extensively throughout the FIRRTL compilation pipeline to communicate design intent, optimization directives, and transformation requirements.

For information about specific Grand Central transforms and interface generation, see [Grand Central Interface Generation](#3.2). For details on how annotations interact with the FIRRTL type system during lowering, see [FIRRTL to HW Lowering](#2.5).

## Purpose and Scope

Annotations in CIRCT serve as an extension mechanism to the FIRRTL IR, allowing:
- Attachment of metadata to specific circuit elements (modules, instances, ports, wires, etc.)
- Control of compiler passes and transformations
- Cross-module references and wiring specifications
- Generation of external collateral (interfaces, bindings, output files)

The annotation system provides the infrastructure for parsing, resolving, applying, and transforming annotations throughout the compilation flow.

Sources: [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:1-56]()

## Annotation Structure

Annotations are represented as JSON dictionaries with a mandatory `class` field and an optional `target` field:

```json
{
  "class": "firrtl.transforms.DontTouchAnnotation",
  "target": "~MyCircuit|MyModule>foo"
}
```

### Core Fields

| Field | Required | Description |
|-------|----------|-------------|
| `class` | Yes | Fully-qualified annotation class name (e.g., Java class in Scala FIRRTL Compiler) |
| `target` | No | Target string identifying the circuit element(s) to annotate |
| Additional fields | No | Arbitrary annotation-specific metadata |

### Annotation Lifecycle

```mermaid
graph LR
    JSON["JSON Annotation File<br/>(.anno.json)"]
    Raw["rawAnnotations<br/>Circuit Attribute"]
    Scatter["Scattered Annotations<br/>(Operation/Port Attributes)"]
    Apply["Applied/Transformed<br/>(Modified IR)"]
    Remove["Annotations Removed"]
    
    JSON -->|"Parse"| Raw
    Raw -->|"LowerAnnotations Pass"| Scatter
    Scatter -->|"Pass-Specific Logic"| Apply
    Apply -->|"Cleanup"| Remove
    
    Raw -.->|"Inline Syntax: %[[{...}]]"| Raw
```

Sources: [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:9-37](), [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp:24-62]()

## Target System

Targets identify specific hardware elements within a FIRRTL circuit using a hierarchical path syntax.

### Target Syntax

```
target ::= "~" circuit ("|" module ("/" instance ":" module)* (">" reference)?)?
reference ::= name ("[" index "]" | "." field)*
```

### Target Components

```mermaid
graph TB
    Target["Target String"]
    Circuit["Circuit Name<br/>~Foo"]
    Module["Module Name<br/>|Bar"]
    InstPath["Instance Path<br/>/inst1:Mod1/inst2:Mod2"]
    Ref["Reference<br/>&gt;wire.field[0]"]
    
    Target --> Circuit
    Target --> Module
    Target --> InstPath
    Target --> Ref
    
    style Target fill:#f9f9f9
```

### Target Types

| Type | Syntax Example | Description |
|------|----------------|-------------|
| Circuit | `~Foo` | Entire circuit |
| Module (Local) | `~Foo\|Bar` | All instances of module Bar |
| Instance (Non-local) | `~Foo\|Top/a:Bar` | Specific instance path |
| Component | `~Foo\|Bar>wire` | Named element in module |
| Aggregate | `~Foo\|Bar>bundle.field[2]` | Subfield/subindex of aggregate |

Sources: [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:56-115](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:26-58]()

## Annotation Processing Pipeline

### High-Level Flow

```mermaid
graph TB
    Input["Annotation JSON<br/>(External File or Inline)"]
    Parse["importAnnotationsFromJSONRaw<br/>lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp"]
    RawAttr["rawAnnotations Attribute<br/>on CircuitOp"]
    Lower["LowerAnnotationsPass<br/>lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp"]
    Resolve["Target Resolution<br/>resolveEntities, tokenizePath"]
    Apply["Annotation Application<br/>Registered Handlers"]
    Transform["Pass-Specific Transforms<br/>GrandCentral, Wiring, etc."]
    
    Input --> Parse
    Parse --> RawAttr
    RawAttr --> Lower
    Lower --> Resolve
    Resolve --> Apply
    Apply --> Transform
```

### Target Resolution Process

```mermaid
graph TB
    RawTarget["Raw Target String<br/>'~Foo|Bar/inst:Baz&gt;wire.field'"]
    Canonicalize["canonicalizeTarget<br/>Convert legacy format"]
    Tokenize["tokenizePath<br/>Parse into TokenAnnoTarget"]
    ResolveEnts["resolveEntities<br/>Lookup modules/instances"]
    FindField["findFieldID<br/>Resolve aggregate path"]
    Result["AnnoPathValue<br/>(instances, ref, fieldIdx)"]
    
    RawTarget --> Canonicalize
    Canonicalize --> Tokenize
    Tokenize --> ResolveEnts
    ResolveEnts --> FindField
    FindField --> Result
    
    Tokenize -.->|"TokenAnnoTarget"| TokenStruct["circuit: StringRef<br/>instances: [(mod, inst)]<br/>module: StringRef<br/>name: StringRef<br/>component: [TargetToken]"]
    Result -.->|"AnnoPathValue"| ResultStruct["instances: [InstanceOp]<br/>ref: AnnoTarget<br/>fieldIdx: unsigned"]
```

Sources: [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:140-346](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:60-121]()

## Key Components and Data Structures

### Annotation Target Representation

```mermaid
classDiagram
    class AnnoTarget {
        <<variant>>
        +OpAnnoTarget
        +PortAnnoTarget
    }
    
    class OpAnnoTarget {
        +Operation* op
        +getOp()
        +getType()
    }
    
    class PortAnnoTarget {
        +FModuleLike op
        +unsigned portNo
        +getPortNo()
        +getType()
    }
    
    class TokenAnnoTarget {
        +StringRef circuit
        +SmallVector instances
        +StringRef module
        +StringRef name
        +SmallVector component
        +toVector()
    }
    
    class AnnoPathValue {
        +SmallVector~InstanceOp~ instances
        +AnnoTarget ref
        +unsigned fieldIdx
        +isLocal()
    }
    
    AnnoTarget <|-- OpAnnoTarget
    AnnoTarget <|-- PortAnnoTarget
    TokenAnnoTarget --> AnnoPathValue : "resolved to"
    AnnoPathValue --> AnnoTarget : "contains"
```

Sources: [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:26-81]()

### Annotation Record System

The annotation system uses a registry pattern to map annotation classes to handler functions:

```mermaid
graph TB
    AnnoRecord["AnnoRecord<br/>(resolver, applier)"]
    Resolver["Resolver Function<br/>DictionaryAttr → AnnoPathValue"]
    Applier["Applier Function<br/>AnnoPathValue → LogicalResult"]
    Registry["annotationRecords<br/>StringMap&lt;AnnoRecord&gt;"]
    
    AnnoRecord --> Resolver
    AnnoRecord --> Applier
    Registry -->|"lookup by class"| AnnoRecord
    
    Resolver -.->|"stdResolve"| StdRes["Standard: Parse 'target' field"]
    Resolver -.->|"noResolve"| NoRes["No-target: Return circuit"]
    Resolver -.->|"tryResolve"| TryRes["Optional: Use target if present"]
    
    Applier -.->|"applyWithoutTarget"| Apply1["Remove target, attach to IR"]
    Applier -.->|"custom logic"| Apply2["Pass-specific transformation"]
```

Key annotation records are defined in [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:592-603]():

```cpp
static llvm::StringMap<AnnoRecord> annotationRecords{{
    {"circt.test", {stdResolve, applyWithoutTarget<true>}},
    {"circt.testLocalOnly", {stdResolve, applyWithoutTarget<>}},
    {"circt.testNT", {noResolve, applyWithoutTarget<>}},
    // ... auto-generated records from FIRRTLAnnotations.td
}};
```

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:139-236](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:576-628]()

### Target Caching for Performance

```mermaid
graph TB
    CircuitCache["CircuitTargetCache<br/>DenseMap&lt;Operation*, AnnoTargetCache&gt;"]
    ModCache["AnnoTargetCache<br/>Per-module cache"]
    Targets["DenseMap&lt;StringRef, AnnoTarget&gt;<br/>Name → Target mapping"]
    
    CircuitCache -->|"getOrCreateCacheFor(module)"| ModCache
    ModCache -->|"gatherTargets()"| Walk["Walk module operations"]
    Walk -->|"insertOp(), insertPort()"| Targets
    
    Targets -.->|"lookup(name)"| Target["AnnoTarget<br/>(OpAnnoTarget or PortAnnoTarget)"]
```

The caching system avoids repeatedly walking modules during annotation resolution:

Sources: [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:146-241](), [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:381-388]()

## LowerAnnotations Pass

The `LowerAnnotationsPass` is the central orchestrator that processes all annotations and distributes them throughout the IR.

### Pass Architecture

```mermaid
graph TB
    CircuitOp["CircuitOp<br/>(with rawAnnotations)"]
    PassInit["LowerAnnotationsPass::runOnOperation()"]
    ApplyLoop["For each annotation in rawAnnotations"]
    Lookup["getAnnotationHandler(class)"]
    Record["AnnoRecord<br/>(resolver + applier)"]
    Resolve["resolver(anno, state)"]
    Apply["applier(target, anno, state)"]
    Wiring["solveWiringProblems()"]
    Output["Scattered Annotations<br/>(on operations/ports)"]
    
    CircuitOp --> PassInit
    PassInit --> ApplyLoop
    ApplyLoop --> Lookup
    Lookup --> Record
    Record --> Resolve
    Resolve --> Apply
    ApplyLoop --> Wiring
    Apply --> Output
    
    Resolve -.->|"AnnoPathValue"| Target["instances: [InstanceOp]<br/>ref: AnnoTarget<br/>fieldIdx: unsigned"]
```

### Key Functions in LowerAnnotationsPass

| Function | Purpose | Location |
|----------|---------|----------|
| `applyAnnotation` | Apply single annotation using registered handler | [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:649-685]() |
| `legacyToWiringProblems` | Convert legacy source/sink annotations | [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:689-705]() |
| `solveWiringProblems` | Connect sources to sinks across hierarchy | [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:714-1138]() |

### ApplyState Context

The `ApplyState` structure carries context through annotation processing:

```cpp
struct ApplyState {
  CircuitOp circuit;
  SymbolTable &symTbl;
  CircuitTargetCache &targetCaches;
  InstancePathCache &instancePathCache;
  HierPathCache hierPathCache;
  CircuitNamespace &circuitNamespace;
  SmallVector<WiringProblem> wiringProblems;
  // ...
}
```

Sources: [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:294-344](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:634-647]()

## Standard Annotation Handlers

### Resolver Functions

```mermaid
graph TB
    Resolvers["Standard Resolvers"]
    
    Resolvers --> StdResolve["stdResolve<br/>Parse 'target' field<br/>Requires valid target"]
    Resolvers --> NoResolve["noResolve<br/>Return CircuitOp<br/>For no-target annotations"]
    Resolvers --> TryResolve["tryResolve<br/>Use target if present<br/>Else return CircuitOp"]
    
    StdResolve --> Parse["stdResolveImpl<br/>1. canonicalizeTarget<br/>2. tokenizePath<br/>3. resolveEntities"]
```

### Applier Functions

```mermaid
graph TB
    Appliers["Standard Appliers"]
    
    Appliers --> WithoutTarget["applyWithoutTarget<br/>Strip 'target' field<br/>Attach to IR"]
    Appliers --> Custom["Custom Appliers<br/>Pass-specific logic"]
    
    WithoutTarget --> Local["Local Target<br/>Direct attachment"]
    WithoutTarget --> NonLocal["Non-local Target<br/>1. scatterNonLocalPath<br/>2. buildNLA<br/>3. Add circt.nonlocal"]
    
    Custom --> DUT["applyDUTAnno<br/>Set module public"]
    Custom --> Convention["applyConventionAnno<br/>Set port convention"]
    Custom --> OutputDir["applyOutputDirAnno<br/>Set output_file attr"]
    Custom --> LoadMem["applyLoadMemoryAnno<br/>Set memory init"]
```

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:143-236](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:241-551]()

## Non-Local Annotations and NLAs

Non-local annotations reference circuit elements through instance hierarchies and require special handling.

### NLA (Non-Local Anchor) Generation

```mermaid
graph TB
    NonLocalAnno["Non-local Annotation<br/>~Foo|Top/a:Bar/b:Baz&gt;wire"]
    BuildNLA["buildNLA(target, state)"]
    HierPath["hw::HierPathOp<br/>[@Top::@a_sym, @Bar::@b_sym, @Baz]"]
    Scatter["Scatter along path"]
    
    NonLocalAnno --> BuildNLA
    BuildNLA --> SymAdd["Add inner_sym to instances"]
    SymAdd --> HierPath
    HierPath --> Scatter
    
    Scatter --> Top["@Top: No annotation"]
    Scatter --> InstA["InstanceOp 'a': inner_sym"]
    Scatter --> InstB["InstanceOp 'b': inner_sym"]
    Scatter --> Wire["WireOp 'wire': annotation<br/>+ circt.nonlocal = @nla"]
```

The `buildNLA` function creates hierarchical paths:

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:110-138](), [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:394-414]()

## Grand Central Annotations

Grand Central is a specialized annotation system for generating SystemVerilog interfaces and cross-module references (XMRs).

### Grand Central Annotation Classes

```mermaid
graph TB
    GC["Grand Central Annotations"]
    
    GC --> Extract["ExtractGrandCentralAnnotation<br/>Specifies output directory"]
    GC --> View["ViewAnnotation.companion<br/>Marks companion module"]
    GC --> Bundle["AugmentedBundleType<br/>Interface definition"]
    GC --> Ground["AugmentedGroundType<br/>Interface field (with id)"]
    GC --> Vector["AugmentedVectorType<br/>Array of fields"]
    GC --> MemTap["MemTapAnnotation<br/>Memory introspection"]
    
    Bundle --> Ground
    Bundle --> Vector
    Bundle --> Bundle
```

### Grand Central Processing Flow

```mermaid
graph TB
    Annos["Circuit-level<br/>Grand Central Annotations"]
    GCPass["GrandCentralPass<br/>lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp"]
    
    Annos --> GCPass
    GCPass --> Parse["fromAttr / fromViewAttr<br/>Parse AugmentedType"]
    Parse --> Traverse["traverseField / traverseBundle<br/>Build interface structure"]
    Traverse --> CreateIface["Create sv::InterfaceOp<br/>with signals"]
    CreateIface --> GenXMR["Generate XMR assignments<br/>sv.verbatim with symbols"]
    GenXMR --> YAML["Optional: Generate YAML<br/>hierarchy description"]
    
    CreateIface -.->|"InterfaceElemsBuilder"| IfaceData["iFaceName: StringAttr<br/>elementsList: Properties"]
    GenXMR -.->|"VerbatimXMRbuilder"| XMRData["val: Value<br/>str: StringAttr<br/>syms: ArrayAttr"]
```

Key Grand Central data structures:

| Type | Purpose | Location |
|------|---------|----------|
| `InterfaceElemsBuilder` | Accumulates interface definition | [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:567-580]() |
| `VerbatimXMRbuilder` | Constructs XMR assignment strings | [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:555-563]() |
| `CompanionInfo` | Tracks companion module information | [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:540-545]() |

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:1-780](), [test/Dialect/FIRRTL/grand-central.mlir:1-577]()

## Common Annotation Classes

### Built-in FIRRTL Annotations

| Annotation Class | Purpose | Handler |
|------------------|---------|---------|
| `firrtl.transforms.DontTouchAnnotation` | Prevent optimization | Applied as attribute |
| `sifive.enterprise.firrtl.MarkDUTAnnotation` | Mark design-under-test | `applyDUTAnno` |
| `firrtl.transforms.NoDedupAnnotation` | Prevent module deduplication | Checked by Dedup pass |
| `firrtl.passes.InlineAnnotation` | Mark for module inlining | ModuleInliner pass |
| `firrtl.annotations.LoadMemoryAnnotation` | Initialize memory contents | `applyLoadMemoryAnno` |

### Directory and Output Control

| Annotation Class | Purpose |
|------------------|---------|
| `firrtl.transforms.BlackBoxTargetDirAnno` | Set blackbox output directory |
| `sifive.enterprise.firrtl.OutputDirAnnotation` | Set module output directory |
| `sifive.enterprise.grandcentral.ExtractGrandCentralAnnotation` | Grand Central output location |

### Wiring and Connectivity

| Annotation Class | Purpose |
|------------------|---------|
| `firrtl.transforms.DontTouchAnnotation` | Mark source for wiring |
| Legacy `SourceAnnotation`/`SinkAnnotation` | Connect signals across hierarchy |

Sources: [include/circt/Dialect/FIRRTL/AnnotationDetails.h:25-37](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:592-603]()

## Annotation JSON Import

Annotations are imported from JSON files using the LLVM JSON library:

```mermaid
graph LR
    JSONFile["Annotation JSON File<br/>.anno.json"]
    Import["importAnnotationsFromJSONRaw<br/>lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp"]
    Array["json::Array<br/>of json::Objects"]
    Convert["convertJSONToAttribute<br/>for each field"]
    Dict["DictionaryAttr<br/>for each annotation"]
    RawAnnos["rawAnnotations<br/>ArrayAttr on CircuitOp"]
    
    JSONFile --> Import
    Import --> Array
    Array --> Convert
    Convert --> Dict
    Dict --> RawAnnos
```

The import process validates:
- JSON is an array of objects
- Each object has required fields
- Field values are convertible to MLIR attributes

Sources: [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp:24-62]()

## Testing and Examples

### Test Organization

The test suite demonstrates annotation functionality:

| Test File | Focus Area |
|-----------|------------|
| `test/Dialect/FIRRTL/annotations.fir` | Basic annotation parsing and scattering |
| `test/Dialect/FIRRTL/annotations.mlir` | Annotation lowering and target resolution |
| `test/Dialect/FIRRTL/grand-central.mlir` | Grand Central interface generation |
| `test/Dialect/FIRRTL/annotations-errors.fir` | Error handling for malformed annotations |
| `test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/` | End-to-end Grand Central tests |

### Example: DontTouchAnnotation

From [test/Dialect/FIRRTL/annotations.fir:1-56]():

```firrtl
circuit Foo: %[[
  {
    "class": "circt.testNT",
    "string": "a",
    "integer": 42,
    "boolean": true
  }
]]
  public module Foo:
    skip
```

This demonstrates inline annotation syntax with various JSON data types.

### Example: Non-local Annotation

From [test/Dialect/FIRRTL/annotations.mlir:556-586]():

```mlir
firrtl.circuit "Foo" attributes {
  rawAnnotations = [
    {
      class = "circt.test",
      target = "~Foo|Foo/bar:Bar/baz:Baz"
    }
  ]
}
```

This creates a hierarchical path annotation that traverses instances.

Sources: [test/Dialect/FIRRTL/annotations.fir:1-110](), [test/Dialect/FIRRTL/annotations.mlir:1-700](), [test/Dialect/FIRRTL/grand-central.mlir:1-577]()

---

