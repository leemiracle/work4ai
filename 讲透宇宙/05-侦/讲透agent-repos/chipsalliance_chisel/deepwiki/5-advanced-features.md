<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This page documents advanced Chisel features for complex hardware designs, including debug observability, cross-module wiring, non-hardware metadata, hierarchical design patterns, and conditional hardware inclusion.

For core language features including basic data types, modules, and connections, see [Core Language Reference](#3). For standard library components like DecoupledIO, see [Standard Library](#4).

## Probes and Debug

The probe system provides non-invasive observation and forcing of internal signals without affecting the design's logical structure. Probes enable debugging and verification flows while maintaining design modularity.

### Probe Types

**Probe Type System**

```mermaid
graph TB
    subgraph "Probe Type Hierarchy"
        Data["Data[T]"]
        Probe["Probe[T]<br/>(read-only)"]
        RWProbe["RWProbe[T]<br/>(read-write)"]
        
        Data -->|"probe(_)"| Probe
        Data -->|"rwprobe(_)"| RWProbe
    end
    
    subgraph "Probe Operations"
        Probe -->|"read(_)"| ReadValue["Read Value"]
        RWProbe -->|"read(_)"| ReadValue
        RWProbe -->|"define(_, _)"| ForceValue["Force Value"]
    end
```

Chisel provides two probe types:
- `Probe[T]`: Read-only probe for observation
- `RWProbe[T]`: Read-write probe for observation and forcing

Each probe is optionally associated with a `Layer`, which controls when the probe logic is included in the design. The probe type modifier is stored in `Data._probeInfoVar` and accessed via the `probeInfo` option.

Sources: [core/src/main/scala/chisel3/Data.scala:374-376]()

### Probe Creation and Usage

**Creating Probes**

Probes wrap existing `Data` to provide a reference without modifying the original signal's connectivity:

```mermaid
graph LR
    InternalWire["Wire(UInt)"] -->|"probe(_)"| ReadProbe["Probe[UInt]"]
    InternalReg["Reg(UInt)"] -->|"rwprobe(_)"| WriteProbe["RWProbe[UInt]"]
    
    ReadProbe -->|"read(_)"| Observer["Debug Logic"]
    WriteProbe -->|"define(_, value)"| Forcer["Force Value"]
```

Probes enable cross-module observation without adding ports to module boundaries. The probe connections are established using `ProbeDefine` and `ProbeRead` operations in the internal IR.

**Probe Information Storage**

The probe modifier information is maintained in the `Data.ProbeInfo` case class, which contains:
- `writable`: Boolean indicating if the probe is read-write
- `color`: Optional `Layer` association for conditional inclusion

Sources: [core/src/main/scala/chisel3/Data.scala:374-481]()

### Probe Connection Semantics

**Connection Types for Probes**

```mermaid
graph TB
    subgraph "Probe Connection Cases"
        Case1["probe := probe<br/>ProbeDefine"]
        Case2["probe := data<br/>ProbeDefine + ProbeExpr"]
        Case3["data := probe<br/>Connect + ProbeRead"]
        Case4["rwprobe := data<br/>ProbeDefine + RWProbeExpr"]
    end
```

Probe connections are handled specially in the connection operators:
- Two probes connect via `ProbeDefine` 
- Probe to non-probe requires `ProbeExpr` or `RWProbeExpr` wrapping
- Non-probe to probe requires `ProbeRead` to extract the value
- Probes cannot participate in bi-directional connections (`<>`)

The connection logic distinguishes probes from regular `Data` using `DataMirror.hasProbeTypeModifier()`.

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:123-131](), [core/src/main/scala/chisel3/RawModule.scala:196-225]()

## Cross-Module References

Cross-module references enable signal connections across module boundaries without explicit port declarations, primarily through the `BoringUtils` API and secret port mechanism.

### BoringUtils

**Cross-Module Connection Pattern**

```mermaid
graph TB
    subgraph "Module Hierarchy"
        ParentMod["Parent Module"]
        ChildA["Child Module A"]
        ChildB["Child Module B"]
        
        ParentMod --> ChildA
        ParentMod --> ChildB
        
        SignalA["signal in A"] -.->|"BoringUtils.bore"| SignalB["signal in B"]
    end
```

`BoringUtils` provides these key functions:
- `bore`: Create a connection from a source signal to a sink across module boundaries
- `tap`: Read a signal from elsewhere in the hierarchy
- `drive`: Write to a signal from elsewhere in the hierarchy

These operations generate `SecretPortBinding` connections that bypass normal port visibility rules.

Sources: [core/src/main/scala/chisel3/internal/Binding.scala:79]()

### Secret Port Mechanism

**Secret Port Connection Flow**

```mermaid
graph LR
    Source["Source Data"] -->|"secretConnection"| SecretPort["SecretPortBinding"]
    SecretPort -->|"Connect/ProbeDefine"| Sink["Sink Data"]
    
    SecretPort -.->|"skips visibility"| ModuleBoundary["Module Boundary"]
```

The secret port mechanism enables cross-module wiring by:
1. Creating `SecretPortBinding` on the drilled signals
2. Bypassing normal visibility checks in connection validation
3. Generating appropriate connection commands (`Connect`, `ProbeDefine`, `PropAssign`)

The connection logic is handled in `RawModule.secretConnection()`, which determines the correct command type based on whether the signals are probes, properties, or regular data.

**Visibility Override**

Secret ports are specifically excluded from visibility checks:
```
case Some(pb: SecretPortBinding) => true // Ignore secret to not require visibility
```

This allows connections that would normally be rejected by the visibility system.

Sources: [core/src/main/scala/chisel3/RawModule.scala:196-225](), [core/src/main/scala/chisel3/Data.scala:698-699]()

### DataMirror Reflection API

The `DataMirror` object provides reflection capabilities for querying and manipulating hardware structures, which is used internally by BoringUtils:

**DataMirror Capabilities**

```mermaid
graph TB
    DataMirror["DataMirror API"]
    
    DataMirror --> QueryDir["specifiedDirectionOf()"]
    DataMirror --> QueryType["hasProbeTypeModifier()"]
    DataMirror --> Traverse["collectMembers()"]
    DataMirror --> CheckAlign["checkAlignmentTypeEquivalence()"]
```

Key functions include:
- Querying direction and type information
- Traversing aggregate structures
- Checking type compatibility for connections

Sources: [core/src/main/scala/chisel3/Data.scala:15-16](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:14]()

## Properties and Object Model

Properties provide a mechanism for embedding non-hardware metadata and configuration information in Chisel designs.

### Property Types

**Property Type System**

```mermaid
classDiagram
    class Property["Property[T]"] {
        <<abstract>>
        +getPropertyType: PropertyType
    }
    
    class Class {
        +ports: Seq[Property]
        +commands: Seq[Command]
    }
    
    class DynamicObject {
        +getReference: Property[ClassType]
        +setSourceClassRef(): Unit
    }
    
    class StaticObject {
        +getInstanceModule: BaseModule
        +getReference: Property[ClassType]
    }
    
    Property <|-- ClassProperty["Property[ClassType]"]
    Class --> ClassProperty
    DynamicObject --> ClassProperty
    StaticObject --> ClassProperty
```

Properties differ from regular `Data` in several ways:
- Not synthesized to hardware signals
- Used for parameterization, metadata, and configuration
- Have their own type system (`PropertyType`)
- Can only be ports of `Class` modules, not regular `Module`s

Sources: [core/src/main/scala/chisel3/Data.scala:14](), [core/src/main/scala/chisel3/properties mentioned in multiple files]()

### Class and Object Model

**Class Definition and Instantiation**

```mermaid
graph TB
    ClassDef["Class Definition"]
    DefObject1["DefObject (DynamicObject)"]
    DefObject2["DefObject (DynamicObject)"]
    
    ClassDef -->|"instantiate"| DefObject1
    ClassDef -->|"instantiate"| DefObject2
    
    DefObject1 -->|"getReference"| PropRef1["Property[ClassType]"]
    DefObject2 -->|"getReference"| PropRef2["Property[ClassType]"]
```

The class/object model includes:
- `Class`: A module containing only `Property` ports and operations
- `DynamicObject`: Runtime-instantiated objects of a class
- `StaticObject`: Compile-time references to class instances
- `DefObject`: FIRRTL command for object instantiation

**Object Lifecycle**

Objects go through specific naming and reference setup:
1. `DynamicObject` created and added to module's `_ids`
2. During naming phase, `forceName()` is called on the object
3. Object's `Property[ClassType]` reference is updated with the object's ref
4. Source class reference is updated to point to the instantiated object

Sources: [core/src/main/scala/chisel3/RawModule.scala:121-134]()

### Property Connections

**Property Assignment**

```mermaid
graph LR
    PropSource["Property[T] source"] -->|"PropAssign"| PropSink["Property[T] sink"]
    
    OpaqueRec["Opaque Record<br/>(Property wrapper)"] -->|"extract Property"| PropSource
```

Properties use `PropAssign` commands instead of regular `Connect`:
- Property-to-property connections use `PropAssign` IR command
- Properties can be wrapped in opaque `Record` types
- Connection semantics ensure both sides have matching `PropertyType`

The connection logic distinguishes properties using `getPropertyType` and handles them specially in both `MonoConnect` and secret connections.

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:156-157](), [core/src/main/scala/chisel3/RawModule.scala:211]()

## Hierarchical Design

Hierarchical design in Chisel enables creation of reusable hardware modules with the `Definition`/`Instance` pattern and `@instantiable`/`@public` annotations.

### Definition and Instance Pattern

**Definition/Instance Hierarchy**

```mermaid
graph TB
    subgraph "Definition Pattern"
        Proto["Proto[MyModule]<br/>(original)"]
        Def["Definition[MyModule]"]
        
        Proto --> Def
        
        Def -->|"Instance.apply"| Inst1["Instance[MyModule]<br/>(Clone)"]
        Def -->|"Instance.apply"| Inst2["Instance[MyModule]<br/>(Clone)"]
        Def -->|"Instance.apply"| Inst3["Instance[MyModule]<br/>(Clone)"]
    end
    
    subgraph "Instance Content"
        Inst1 --> ModClone1["ModuleClone[MyModule]"]
        ModClone1 --> Ports1["Cloned Ports"]
    end
```

The hierarchical design system uses:
- `Proto[T]`: Wrapper around the original module instance
- `Definition[T]`: Reusable template created from a proto
- `Instance[T]`: Instantiation of a definition, containing a clone
- `Underlying[T]`: Union type that can be either `Proto` or `Clone`

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-74]()

### Instantiable and Public Annotations

**Access Control in Hierarchical Design**

```mermaid
graph LR
    InstClass["@instantiable<br/>class MyModule"] -->|"generates"| DefAPI["Definition[MyModule]"]
    
    DefAPI -->|"Instance(def)"| InstObj["Instance[MyModule]"]
    
    PublicVal["@public val counter"] -->|"accessible via"| InstObj
    PrivateVal["private val internal"] -.->|"not accessible"| InstObj
```

The `@instantiable` and `@public` annotations work together:
- `@instantiable`: Marks a class as suitable for the Definition/Instance pattern
- `@public`: Exposes specific fields for access from instances
- Macro-generated `_lookup` method handles member access
- `Lookupable` typeclass provides the lookup mechanism

**Instance Member Access**

Member lookup follows this pattern:
1. User calls `instance.memberName` 
2. Macro generates call to `instance._lookup(_.memberName)`
3. `Lookupable` typeclass resolves the member in the instance's context
4. Returns the correctly recontextualized value

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:46-67]()

### Module Cloning

**ClonePorts Record Structure**

```mermaid
classDiagram
    class ClonePorts {
        <<Record>>
        +elements: ListMap[String, Data]
        +apply(field: String): Data
    }
    
    class ModuleClone {
        +_portsRecord: ClonePorts
        +_madeFromDefinition: Boolean
    }
    
    ClonePorts --> ModuleClone : "_portsRecord"
    
    class BaseModule {
        +getChiselPorts(): Seq[(String, Data)]
    }
    
    BaseModule -->|"cloneIORecord"| ClonePorts
```

The cloning process:
1. `BaseModule.cloneIORecord()` creates a fake parent `ModuleClone`
2. Ports are extracted using `getChiselPorts()` 
3. A `ClonePorts` record is created containing cloned port data
4. Direction information is fixed up using `Module.assignCompatDir()`
5. For `Module` subclasses, implicit clock/reset are connected

Sources: [core/src/main/scala/chisel3/Module.scala:356-391]()

### Lookupable Typeclass

**Lookupable Type Resolution**

```mermaid
graph TB
    UserCode["user: Instance[A]<br/>val x = inst.field"]
    
    UserCode --> Macro["@public macro"]
    Macro -->|"generates"| LookupCall["inst._lookup(_.field)"]
    
    LookupCall --> TypeClass["Lookupable[B]<br/>typeclass instance"]
    
    TypeClass --> DataLookup["Lookupable[Data]"]
    TypeClass --> ModuleLookup["Lookupable[BaseModule]"]
    TypeClass --> InstLookup["Lookupable[Instance]"]
    
    DataLookup -->|"instanceLookup"| RecontextData["Recontextualized<br/>Data in instance"]
```

The `Lookupable` typeclass provides:
- `type C`: The return type of the lookup
- `instanceLookup`: Lookup member in an instance context
- `definitionLookup`: Lookup member in a definition context

Different implementations handle:
- `Data`: Returns recontextualized data with proper binding
- `BaseModule`: Returns the cloned module
- `Instance[T]`: Returns a new instance with updated underlying

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Lookupable.scala mentioned in Instance.scala:63]()

### Imported Definitions

**External Definition Import**

```mermaid
graph TB
    ExtDef["External Definition<br/>(another compilation)"]
    
    ExtDef -.->|"ImportDefinition<br/>annotation"| DefRegistry["Builder.importedDefinitionMap"]
    
    DefRegistry -->|"Instance.apply(def)"| ExtModule["ImportedDefinitionExtModule"]
    
    ExtModule -->|"generates"| BlackBox["DefBlackBox<br/>(FIRRTL)"]
```

Imported definitions allow referencing modules from other compilations:
1. External definition annotated with `ImportDefinition`
2. Definition name stored in `Builder.importedDefinitionMap`
3. `Instance.apply()` checks if definition exists
4. If not, creates `ImportedDefinitionExtModule` wrapper
5. Wrapper generates `DefBlackBox` with external module reference

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:127-199]()

## Layer System

The layer system provides conditional inclusion of hardware components, typically for debug, verification, or optional features.

### Layer Concepts

**Layer Hierarchy and Enablement**

```mermaid
graph TB
    subgraph "Layer Definition"
        Layer1["Layer: Debug"]
        Layer2["Layer: Verification"]
        Layer3["Layer: Debug.Verbose"]
        
        Layer1 --> Layer3
    end
    
    subgraph "Hardware Design"
        BaseHW["Base Hardware"]
        
        LayerBlock1["layer(Debug) { ... }"]
        LayerBlock2["layer(Verification) { ... }"]
        LayerBlock3["layer(Debug.Verbose) { ... }"]
        
        BaseHW --> LayerBlock1
        BaseHW --> LayerBlock2
        LayerBlock1 --> LayerBlock3
    end
    
    subgraph "Compilation Control"
        EnabledLayers["Builder.enabledLayers"]
        EnabledLayers -->|"controls inclusion"| LayerBlock1
        EnabledLayers -->|"controls inclusion"| LayerBlock2
        EnabledLayers -->|"controls inclusion"| LayerBlock3
    end
```

Layers provide:
- Conditional hardware inclusion based on compile-time settings
- Hierarchical organization (layers can have sub-layers)
- Isolation of verification/debug logic from production logic
- Association with probes for conditional observability

Sources: [core/src/main/scala/chisel3/Module.scala:15](), [core/src/main/scala/chisel3/RawModule.scala:189]()

### Layer Integration with Probes

**Probe-Layer Association**

```mermaid
graph LR
    Signal["Hardware Signal"] -->|"probe(_, layer)"| ColoredProbe["Probe with Layer"]
    
    ColoredProbe -->|"included when"| LayerEnabled["Layer Enabled"]
    ColoredProbe -.->|"omitted when"| LayerDisabled["Layer Disabled"]
```

Probes can be associated with layers through the `ProbeInfo.color` field:
- When a layer is enabled, probes colored with that layer are included
- When a layer is disabled, associated probes are omitted
- This enables conditional debug observability

The probe's layer information is stored in `Data.ProbeInfo`:
```
case class ProbeInfo(writable: Boolean, color: Option[Layer])
```

Sources: [core/src/main/scala/chisel3/Data.scala:374-481]()

### Layer Block Context

**Block Context for Layers**

```mermaid
graph TB
    Module["RawModule"] --> Body["_body: Block"]
    
    Body -->|"pushBlock"| LayerBlock["Layer Block"]
    
    LayerBlock -->|"addCommand"| LayerCmd1["Command 1"]
    LayerBlock -->|"addCommand"| LayerCmd2["Command 2"]
    
    LayerBlock -->|"popBlock"| Body
```

Layer blocks are represented as `Block` regions:
- Each layer block is a separate `Block` in the IR
- Commands within a layer are added to the layer's block
- The `Builder.currentBlock` tracks the active block context
- Module components track enabled layers in `DefModule.layers`

The `withRegion` method manages block context for layer execution:
```
private[chisel3] def withRegion[A](newRegion: Block)(thunk: => A): A
```

Sources: [core/src/main/scala/chisel3/RawModule.scala:70-76](), [core/src/main/scala/chisel3/RawModule.scala:189]()

### Layer Registration and Usage

Layers must be registered with the builder:
- Modules track their enabled layers in `Builder.enabledLayers`
- When instantiating from a definition, layers are added via `layer.addLayer`
- Layer information flows through to FIRRTL `DefModule` components

The layer system integrates with the broader module hierarchy to enable selective hardware inclusion based on compilation options.

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:195-196]()


## Summary

Chisel's advanced features provide powerful abstractions for complex hardware design:

1. **Decoupled Interfaces**: Manage data transfer with flow control
2. **Layer System**: Conditionally include hardware for different purposes
3. **DataView System**: Create different views of hardware data types
4. **Hierarchical Hardware**: Create reusable, parameterizable designs
5. **Cross-Module References**: Connect signals across module boundaries

These features enable the construction of complex, modular, and reusable hardware designs while maintaining clarity and abstraction.

---

