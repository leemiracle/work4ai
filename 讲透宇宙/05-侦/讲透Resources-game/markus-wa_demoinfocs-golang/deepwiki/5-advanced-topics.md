<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 5 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/msg/cs_gameevents.pb.go](pkg/demoinfocs/msg/cs_gameevents.pb.go)
- [pkg/demoinfocs/msg/demo.pb.go](pkg/demoinfocs/msg/demo.pb.go)
- [pkg/demoinfocs/msg/gameevents.pb.go](pkg/demoinfocs/msg/gameevents.pb.go)
- [pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go](pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go)
- [pkg/demoinfocs/msg/te.pb.go](pkg/demoinfocs/msg/te.pb.go)
- [pkg/demoinfocs/msg/usermessages.pb.go](pkg/demoinfocs/msg/usermessages.pb.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)

</details>



This section covers advanced features and implementation details of the demoinfocs-golang library intended for power users, library contributors, and developers who need deep integration with the parsing system. Topics include the internal entity management architecture, low-level field decoding mechanisms, and advanced property handling techniques.

For basic usage patterns and API reference, see [Getting Started](#2) and [API Reference](#4). For examples of practical applications, see [Examples and Use Cases](#6).

## Entity System Architecture

The demoinfocs-golang library implements a sophisticated entity management system that handles the complex hierarchical data structures found in CS:GO and CS2 demo files. The Source 2 implementation (CS2) uses the `sendtables2` package, which provides a more advanced and flexible entity system compared to the original Source 1 implementation.

### Core Components Overview

```mermaid
graph TB
    subgraph "Entity Management Core"
        Parser["Parser<br/>pkg/demoinfocs/sendtables2"]
        Entity["Entity<br/>pkg/demoinfocs/sendtables2/entity.go"]
        Class["class<br/>pkg/demoinfocs/sendtables2/class.go"]
        Serializer["serializer<br/>pkg/demoinfocs/sendtables2/serializer.go"]
    end
    
    subgraph "Field System"
        Field["field<br/>pkg/demoinfocs/sendtables2/field.go"]
        FieldState["fieldState<br/>pkg/demoinfocs/sendtables2/field_state.go"]
        FieldDecoder["fieldDecoder<br/>pkg/demoinfocs/sendtables2/field_decoder.go"]
        FieldPath["fieldPath<br/>field navigation"]
    end
    
    subgraph "Data Processing"
        Reader["reader<br/>bit-level data reading"]
        NetMessages["CSVCMsg_PacketEntities<br/>network protocol"]
        PropertyHandlers["PropertyUpdateHandler<br/>update callbacks"]
    end
    
    Parser --> Entity
    Parser --> Class
    Class --> Serializer
    Serializer --> Field
    Entity --> FieldState
    Entity --> PropertyHandlers
    Field --> FieldDecoder
    FieldState --> FieldPath
    Reader --> FieldDecoder
    NetMessages --> Parser
    
    style Parser fill:#f9f9f9
    style Entity fill:#f0f8ff
    style FieldState fill:#f5f5f5
```

**Sources:** [pkg/demoinfocs/sendtables2/parser.go:59-71](), [pkg/demoinfocs/sendtables2/entity.go:16-30](), [pkg/demoinfocs/sendtables2/class.go:15-21]()

### Entity Creation and Management

The entity lifecycle in the Source 2 system follows a structured pattern managed by the `Parser.OnPacketEntities` method:

```mermaid
sequenceDiagram
    participant PM as "PacketEntities Message"
    participant P as "Parser.OnPacketEntities"
    participant E as "Entity"
    participant C as "class"
    participant H as "EntityHandlers"
    
    PM->>P: "CSVCMsg_PacketEntities"
    P->>P: "readUBitVar() entity index"
    P->>P: "readBits(2) command"
    
    alt Entity Creation (cmd & 0x02 != 0)
        P->>P: "readBits(classIdSize) classID"
        P->>C: "p.classesById[classID]"
        P->>E: "newEntity(index, serial, class)"
        P->>E: "readFields(baseline)"
        P->>E: "readFields(update)"
        P->>C: "class.createdHandlers"
        P->>E: "onCreateFinished"
    else Entity Update
        P->>E: "p.entities[index]"
        P->>E: "readFields(update)"
    else Entity Destruction
        P->>E: "e.Destroy()"
    end
    
    P->>H: "entityHandlers"
    P->>E: "updateHandlers"
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:472-613](), [pkg/demoinfocs/sendtables2/entity.go:267-282]()

## Field Models and Property Decoding

The Source 2 entity system uses a sophisticated field model system that supports different data organization patterns. Each field can be one of five distinct models, each with specific decoding and access patterns.

### Field Model Types

| Model | Constant | Description | Use Case |
|-------|----------|-------------|----------|
| Simple | `fieldModelSimple` | Single primitive value | Basic properties like health, position components |
| Fixed Array | `fieldModelFixedArray` | Fixed-size array of primitives | Weapon ammunition arrays, fixed buffers |
| Fixed Table | `fieldModelFixedTable` | Nested serializer with pointer semantics | Components like `CBodyComponent` |
| Variable Array | `fieldModelVariableArray` | Dynamic array of primitives | Player inventory, dynamic lists |
| Variable Table | `fieldModelVariableTable` | Dynamic array of nested objects | Equipment arrays, entity collections |

**Sources:** [pkg/demoinfocs/sendtables2/field.go:10-16](), [pkg/demoinfocs/sendtables2/field.go:95-128]()

### Property Access and Field Paths

The system uses `fieldPath` structures to navigate hierarchical entity data:

```mermaid
graph LR
    subgraph "Property Access Flow"
        EntityGet["Entity.Get(name)"]
        FieldPath["fieldPath"]
        FieldState["fieldState"]
        Value["interface{} value"]
    end
    
    subgraph "Path Resolution"
        SerializerCheck["serializer.getFieldPathForName"]
        FieldIndex["fieldIndexes map"]
        DotNotation["dot notation parsing"]
    end
    
    subgraph "State Navigation"
        StateGet["fieldState.get(fp)"]
        PathArray["fp.path[i] indices"]
        Hierarchy["nested fieldState"]
    end
    
    EntityGet --> FieldPath
    FieldPath --> SerializerCheck
    SerializerCheck --> FieldIndex
    SerializerCheck --> DotNotation
    FieldPath --> StateGet
    StateGet --> PathArray
    StateGet --> Hierarchy
    StateGet --> Value
    
    style FieldPath fill:#e6f3ff
    style FieldState fill:#f0f8e6
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:305-323](), [pkg/demoinfocs/sendtables2/field_state.go:13-30](), [pkg/demoinfocs/sendtables2/serializer.go:67-85]()

### Decoder Factory System

The field decoder system uses a factory pattern to handle different data types and encoding schemes:

```mermaid
graph TB
    subgraph "Decoder Selection"
        FindDecoder["findDecoder(field)"]
        TypeFactories["fieldTypeFactories map"]
        NameDecoders["fieldNameDecoders map"]
        TypeDecoders["fieldTypeDecoders map"]
        DefaultDecoder["defaultDecoder"]
    end
    
    subgraph "Specialized Decoders"
        FloatDecoder["floatFactory(encoder)"]
        VectorDecoder["vectorFactory(components)"]
        QuantizedDecoder["quantizedFactory(bitCount)"]
        SignedDecoder["signedDecoder"]
        UnsignedDecoder["unsignedDecoder"]
        StringDecoder["stringDecoder"]
    end
    
    subgraph "Field Properties"
        FieldType["field.fieldType.baseType"]
        VarName["field.varName"]
        Encoder["field.encoder"]
        BitCount["field.bitCount"]
    end
    
    FindDecoder --> TypeFactories
    FindDecoder --> NameDecoders
    FindDecoder --> TypeDecoders
    FindDecoder --> DefaultDecoder
    
    TypeFactories --> FloatDecoder
    TypeFactories --> VectorDecoder
    TypeFactories --> QuantizedDecoder
    
    TypeDecoders --> SignedDecoder
    TypeDecoders --> UnsignedDecoder
    TypeDecoders --> StringDecoder
    
    FieldType --> FindDecoder
    VarName --> FindDecoder
    Encoder --> FloatDecoder
    BitCount --> QuantizedDecoder
```

**Sources:** [pkg/demoinfocs/sendtables2/field_decoder.go:407-421](), [pkg/demoinfocs/sendtables2/field_decoder.go:10-37](), [pkg/demoinfocs/sendtables2/field_decoder.go:232-255]()

## Advanced Entity Management

### Property Update Handlers

The entity system provides a sophisticated callback mechanism for monitoring property changes. The `PropertyUpdateHandler` system allows registration of callbacks that fire when specific entity properties are modified.

```mermaid
graph TB
    subgraph "Handler Registration"
        PropertyBind["Entity.BindProperty"]
        PropertyOnUpdate["Property.OnUpdate"]
        UpdateHandlers["entity.updateHandlers map"]
    end
    
    subgraph "Handler Types"
        BindFactory["bindFactoryByType map"]
        VectorBind["ValTypeVector → *r3.Vector"]
        IntBind["ValTypeInt → *int"]
        StringBind["ValTypeString → *string"]
        FloatBind["ValTypeFloat32 → *float32"]
        BoolBind["ValTypeBoolInt → *bool"]
    end
    
    subgraph "Update Execution"
        ReadFields["entity.readFields"]
        PropertyValue["PropertyValue creation"]
        HandlerExecution["handler(PropertyValue)"]
        VariableUpdate["variable assignment"]
    end
    
    PropertyBind --> BindFactory
    PropertyOnUpdate --> UpdateHandlers
    BindFactory --> VectorBind
    BindFactory --> IntBind
    BindFactory --> StringBind
    BindFactory --> FloatBind
    BindFactory --> BoolBind
    
    ReadFields --> PropertyValue
    PropertyValue --> HandlerExecution
    HandlerExecution --> VariableUpdate
    UpdateHandlers --> HandlerExecution
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:89-136](), [pkg/demoinfocs/sendtables2/entity.go:153-155](), [pkg/demoinfocs/sendtables2/entity.go:456-468]()

### Entity Position Tracking

A specialized example of the property handler system is position tracking for player entities. The system monitors multiple coordinate properties and combines them into 3D position vectors:

```mermaid
graph LR
    subgraph "Position Properties"
        CellX["CBodyComponent.m_cellX"]
        CellY["CBodyComponent.m_cellY"] 
        CellZ["CBodyComponent.m_cellZ"]
        VecX["CBodyComponent.m_vecX"]
        VecY["CBodyComponent.m_vecY"]
        VecZ["CBodyComponent.m_vecZ"]
    end
    
    subgraph "Position Calculation"
        CoordFromCell["coordFromCell(cell, offset)"]
        Position["r3.Vector{X, Y, Z}"]
    end
    
    subgraph "Update System"
        OnPositionUpdate["Entity.OnPositionUpdate"]
        PropertyHandlers["Property.OnUpdate handlers"]
        PositionChanged["position change detection"]
    end
    
    CellX --> CoordFromCell
    CellY --> CoordFromCell
    CellZ --> CoordFromCell
    VecX --> CoordFromCell
    VecY --> CoordFromCell
    VecZ --> CoordFromCell
    
    CoordFromCell --> Position
    
    OnPositionUpdate --> PropertyHandlers
    PropertyHandlers --> PositionChanged
    PositionChanged --> Position
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:207-231](), [pkg/demoinfocs/sendtables2/entity.go:233-249](), [pkg/demoinfocs/sendtables2/entity.go:196-205]()

### Entity Filtering and Queries

The parser provides methods for filtering and finding entities based on various criteria:

```mermaid
graph TB
    subgraph "Entity Access Methods"
        FindEntity["Parser.FindEntity(index)"]
        FindByHandle["Parser.FindEntityByHandle(handle)"]
        FilterEntity["Parser.FilterEntity(callback)"]
    end
    
    subgraph "Handle Processing"
        Handle2Idx["handle2idx(handle)"]
        SerialForHandle["serialForHandle(handle)"]
        SerialCheck["e.GetSerial() validation"]
    end
    
    subgraph "Entity Storage"
        EntitiesMap["p.entities map[int32]*Entity"]
        EntityIndex["entity.index"]
        EntitySerial["entity.serial"]
    end
    
    FindEntity --> EntitiesMap
    FindByHandle --> Handle2Idx
    FindByHandle --> SerialForHandle
    Handle2Idx --> EntitiesMap
    SerialForHandle --> SerialCheck
    SerialCheck --> EntitySerial
    
    FilterEntity --> EntitiesMap
    FilterEntity --> EntityIndex
    
    style EntitiesMap fill:#f0f8ff
    style Handle2Idx fill:#fff8f0
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:394-427](), [pkg/demoinfocs/sendtables2/entity.go:398-404]()

## Custom Property Handlers and Binding

### Type-Safe Property Binding

The entity system provides a type-safe binding mechanism that automatically converts property values to appropriate Go types:

```mermaid
graph LR
    subgraph "Binding Interface"
        BindProperty["Entity.BindProperty(prop, variable, type)"]
        PropertyValueType["st.PropertyValueType enum"]
        BindFactory["bindFactoryByType[type]"]
    end
    
    subgraph "Supported Types"
        ValTypeVector["ValTypeVector → r3.Vector"]
        ValTypeInt["ValTypeInt → int"]
        ValTypeString["ValTypeString → string"]
        ValTypeFloat32["ValTypeFloat32 → float32"]
        ValTypeBoolInt["ValTypeBoolInt → bool"]
        ValTypeArray["ValTypeArray → []PropertyValue"]
    end
    
    subgraph "Runtime Binding"
        VariablePointer["*variable (pointer)"]
        HandlerCreation["PropertyUpdateHandler creation"]
        AutomaticConversion["automatic type conversion"]
    end
    
    BindProperty --> PropertyValueType
    PropertyValueType --> BindFactory
    BindFactory --> ValTypeVector
    BindFactory --> ValTypeInt
    BindFactory --> ValTypeString
    BindFactory --> ValTypeFloat32
    BindFactory --> ValTypeBoolInt
    BindFactory --> ValTypeArray
    
    BindFactory --> HandlerCreation
    HandlerCreation --> VariablePointer
    HandlerCreation --> AutomaticConversion
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:95-131](), [pkg/demoinfocs/sendtables2/entity.go:133-135]()

This advanced entity management system provides the foundation for all higher-level game state tracking in the demoinfocs-golang library, enabling efficient and type-safe access to the complex hierarchical data structures present in CS:GO and CS2 demo files.

---

