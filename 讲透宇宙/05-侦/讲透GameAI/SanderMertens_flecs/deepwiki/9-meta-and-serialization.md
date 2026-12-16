<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 9 Meta and Serialization · fetched 2026-11-12 -->

# Meta and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/mixins/meta/decl.hpp
- include/flecs/addons/json.h
- include/flecs/addons/meta.h
- src/addons/json/deserialize.c
- src/addons/json/json.c
- src/addons/json/json.h
- src/addons/json/serialize_value.c
- src/addons/meta/cursor.c
- src/addons/meta/meta.c
- test/meta/project.json
- test/meta/src/Cursor.c
- test/meta/src/DeserializeFromJson.c
- test/meta/src/SerializeToJson.c
- test/meta/src/main.c

</details>



The Meta and Serialization system provides runtime type reflection, JSON serialization/deserialization, and HTTP-based remote access to ECS data. This enables data inspection, persistence, network communication, and integration with external tools without requiring compile-time code generation.

**Scope**: This page covers the type reflection system (`EcsType`, `EcsTypeSerializer`), meta cursor API for type-agnostic data manipulation, JSON serialization/deserialization of entities and components, and the REST API for remote access. For entity-related metadata like names and documentation, see [Entities and Components](#2.2). For the declarative Flecs Script DSL, see [Flecs Script](#8).

## Type Reflection System

Flecs uses a reflection system where types are represented as entities with specialized components. When a type is registered, it receives an `EcsType` component that identifies its kind, along with additional components that store structural information.

### Type Component Hierarchy

```mermaid
graph TB
    UserType["User Type (Struct/Enum/etc.)"]
    
    subgraph "Core Components"
        EcsComponent["EcsComponent<br/>size, alignment"]
        EcsType["EcsType<br/>kind, existing, partial"]
    end
    
    subgraph "Type Kind Components"
        EcsPrimitive["EcsPrimitive<br/>primitive_kind"]
        EcsStruct["EcsStruct<br/>members: vec&lt;ecs_member_t&gt;"]
        EcsEnum["EcsEnum<br/>underlying_type"]
        EcsBitmask["EcsBitmask"]
        EcsArray["EcsArray<br/>type, count"]
        EcsVector["EcsVector<br/>type"]
        EcsOpaque["EcsOpaque<br/>as_type, callbacks"]
    end
    
    subgraph "Member/Constant Entities"
        EcsMember["EcsMember<br/>type, count, offset, unit"]
        EcsConstant["EcsConstant<br/>value"]
    end
    
    subgraph "Generated Metadata"
        EcsTypeSerializer["EcsTypeSerializer<br/>ops: vec&lt;ecs_meta_op_t&gt;"]
    end
    
    UserType --> EcsComponent
    UserType --> EcsType
    
    EcsType -.->|kind=PrimitiveType| EcsPrimitive
    EcsType -.->|kind=StructType| EcsStruct
    EcsType -.->|kind=EnumType| EcsEnum
    EcsType -.->|kind=BitmaskType| EcsBitmask
    EcsType -.->|kind=ArrayType| EcsArray
    EcsType -.->|kind=VectorType| EcsVector
    EcsType -.->|kind=OpaqueType| EcsOpaque
    
    EcsStruct -.->|child entities| EcsMember
    EcsEnum -.->|child entities| EcsConstant
    EcsBitmask -.->|child entities| EcsConstant
    
    UserType --> EcsTypeSerializer
```

**Type Registration Flow**: When `ecs_struct_init`, `ecs_enum_init`, or similar functions are called, Flecs creates a type entity with `EcsComponent` (for use as a component) and `EcsType` (metadata). An observer on `EcsType` automatically generates the `EcsTypeSerializer` component containing pre-compiled reflection operations.

Sources: [include/flecs/addons/meta.h:113-125](), [src/addons/meta/meta.c:173-225]()

### Type Kind Categories

| Type Kind | Description | Example |
|-----------|-------------|---------|
| `EcsPrimitiveType` | Built-in scalar types | `ecs_i32_t`, `ecs_f64_t`, `ecs_bool_t`, `ecs_string_t` |
| `EcsStructType` | Composite types with named members | C structs with reflection data |
| `EcsEnumType` | Integer types with named constants | C enums with automatic or manual values |
| `EcsBitmaskType` | Flag types with named bits | Bit flags with combinable constants |
| `EcsArrayType` | Fixed-size inline arrays | `Position[10]` |
| `EcsVectorType` | Dynamic arrays | `ecs_vec_t` wrapper |
| `EcsOpaqueType` | Custom types with user callbacks | Types requiring custom serialization |

Sources: [include/flecs/addons/meta.h:95-110](), [src/addons/meta/meta.c:80-95]()

### Type Serializer Generation

The `EcsTypeSerializer` component stores a sequence of operations (`ecs_meta_op_t`) that describe how to traverse a type's structure. These operations are generated once when the type is registered and cached for efficient repeated use.

```mermaid
graph LR
    subgraph "Type Registration"
        StructInit["ecs_struct_init()"]
        TypeComponent["Add EcsType component"]
    end
    
    subgraph "Observer Triggered"
        OnSetObserver["OnSet(EcsType) observer"]
        OpGen["flecs_meta_type_serializer_init()"]
    end
    
    subgraph "Operation Generation"
        Analyze["Analyze type structure"]
        GenOps["Generate op sequence"]
        PushOp["EcsOpPushStruct"]
        MemberOps["Member ops (Forward/Primitive)"]
        PopOp["EcsOpPop"]
    end
    
    subgraph "Result"
        Serializer["EcsTypeSerializer<br/>cached operations"]
    end
    
    StructInit --> TypeComponent
    TypeComponent --> OnSetObserver
    OnSetObserver --> OpGen
    OpGen --> Analyze
    Analyze --> GenOps
    GenOps --> PushOp
    GenOps --> MemberOps
    GenOps --> PopOp
    PushOp --> Serializer
    MemberOps --> Serializer
    PopOp --> Serializer
```

**Operation Types**: The serializer uses operations like `EcsOpPushStruct` (enter struct), `EcsOpPushArray`/`EcsOpPushVector` (collections), and `EcsOpPop` (exit scope). For structs, `EcsOpPushStruct` includes a name index for member lookup.

Sources: [src/addons/meta/meta.c:11-28](), [src/addons/meta/meta.c:45-67]()

### Meta Operation Sequence Example

For a struct `Position { i32 x; i32 y; }`, the operation sequence would be:

| Index | Op Kind | Name | Type | Offset | Size |
|-------|---------|------|------|--------|------|
| 0 | `EcsOpPushStruct` | - | Position | 0 | 8 |
| 1 | `EcsOpI32` | "x" | ecs_i32_t | 0 | 4 |
| 2 | `EcsOpI32` | "y" | ecs_i32_t | 4 | 4 |
| 3 | `EcsOpPop` | - | - | - | - |

Sources: [test/meta/src/SerializeToJson.c:131-152]()

## Meta Cursor

The meta cursor API (`ecs_meta_cursor_t`) provides type-agnostic navigation and manipulation of typed data. It interprets `EcsTypeSerializer` operations to traverse structures, arrays, and other type constructs at runtime.

### Cursor Architecture

```mermaid
graph TB
    subgraph "Cursor State"
        Cursor["ecs_meta_cursor_t"]
        Scope["scope[32]<br/>stack of scopes"]
        Depth["depth<br/>current nesting level"]
    end
    
    subgraph "Scope Information"
        ScopeData["ecs_meta_scope_t"]
        Ops["ops: ecs_meta_op_t*<br/>operation array"]
        OpsCur["ops_cur<br/>current operation index"]
        Ptr["ptr: void*<br/>data pointer"]
        ElemCount["elem_count/elem<br/>for collections"]
    end
    
    subgraph "Navigation Operations"
        Push["ecs_meta_push()<br/>Enter struct/array"]
        Next["ecs_meta_next()<br/>Move to next member/elem"]
        Pop["ecs_meta_pop()<br/>Exit scope"]
        Member["ecs_meta_member()<br/>Jump to member by name"]
        Elem["ecs_meta_elem()<br/>Jump to array element"]
    end
    
    subgraph "Value Operations"
        SetInt["ecs_meta_set_int()"]
        SetFloat["ecs_meta_set_float()"]
        SetString["ecs_meta_set_string()"]
        SetEntity["ecs_meta_set_entity()"]
        GetPtr["ecs_meta_cursor_get_ptr()"]
    end
    
    Cursor --> Scope
    Scope --> ScopeData
    ScopeData --> Ops
    ScopeData --> OpsCur
    ScopeData --> Ptr
    
    Push -.-> Depth
    Next -.-> OpsCur
    Pop -.-> Depth
    Member -.-> OpsCur
    
    SetInt --> GetPtr
    SetFloat --> GetPtr
    SetString --> GetPtr
```

**Cursor Creation**: `ecs_meta_cursor(world, type, ptr)` initializes a cursor for a type entity and data pointer. The cursor maintains a stack of scopes (max depth 32) as it navigates nested structures.

Sources: [src/addons/meta/cursor.c:38-45](), [src/addons/meta/cursor.c:102-152]()

### Cursor Navigation Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Cursor as "ecs_meta_cursor_t"
    participant Scope as "Current Scope"
    participant Ops as "Operation Array"
    participant Memory as "Data Memory"
    
    App->>Cursor: ecs_meta_cursor(world, type, ptr)
    Cursor->>Scope: Initialize scope[0]
    Scope->>Ops: Load type serializer ops
    
    App->>Cursor: ecs_meta_push()
    Cursor->>Scope: depth++, create child scope
    Scope->>Ops: Advance to first member op
    
    App->>Cursor: ecs_meta_set_int(value)
    Cursor->>Ops: Get current op
    Ops->>Memory: Calculate ptr + offset via flecs_meta_cursor_get_ptr
    Memory->>Memory: Write value
    
    App->>Cursor: ecs_meta_next()
    Cursor->>Ops: ops_cur += op_count
    
    App->>Cursor: ecs_meta_pop()
    Cursor->>Scope: depth--
```

**Dotmember Navigation**: The cursor supports nested member access, automatically pushing/popping scopes as needed. The cursor temporarily adjusts depth and restores it after the operation.

Sources: [src/addons/meta/cursor.c:15-35](), [src/addons/meta/cursor.c:102-152]()

## JSON Serialization

The JSON addon provides serialization and deserialization of entities, components, query results, and type information. It builds on the meta reflection system to convert typed data to/from JSON format.

### Serialization Architecture

```mermaid
graph TB
    subgraph "Serialization Entry Points"
        PtrToJson["ecs_ptr_to_json()<br/>Serialize typed value"]
        EntityToJson["ecs_entity_to_json()<br/>Serialize entity"]
        IterToJson["ecs_iter_to_json()<br/>Serialize query results"]
        WorldToJson["ecs_world_to_json()<br/>Serialize all entities"]
        TypeInfoToJson["ecs_type_info_to_json()<br/>Serialize type schema"]
    end
    
    subgraph "Type Serialization"
        SerCtx["ecs_json_ser_ctx_t<br/>cached serializers"]
        TypeSer["EcsTypeSerializer"]
        OpExec["Execute ops"]
        SerValue["flecs_json_ser_value()<br/>per type kind"]
    end
    
    subgraph "Entity Serialization"
        GetType["Get entity type"]
        SerName["Serialize name/path"]
        SerTags["Serialize tags"]
        SerPairs["Serialize pairs"]
        SerComponents["Serialize component values"]
    end
    
    subgraph "Output"
        StrBuf["ecs_strbuf_t<br/>string builder"]
        JsonString["JSON string"]
    end
    
    PtrToJson --> SerCtx
    EntityToJson --> GetType
    IterToJson --> EntityToJson
    WorldToJson --> IterToJson
    
    SerCtx --> TypeSer
    TypeSer --> OpExec
    OpExec --> SerValue
    
    GetType --> SerName
    GetType --> SerTags
    GetType --> SerPairs
    GetType --> SerComponents
    
    SerValue --> StrBuf
    SerComponents --> SerValue
    StrBuf --> JsonString
```

**Serialization Workflow**: Functions like `ecs_ptr_to_json()` use the `EcsTypeSerializer` to walk the type structure, executing operations sequentially. For each primitive, the appropriate JSON representation is written. For structs, JSON objects are created. Arrays become JSON arrays.

Sources: [include/flecs/addons/json.h:169-188](), [src/addons/json/serialize_value.c:232-247]()

### JSON Serialization Functions

| Function | Serializes | Example Output |
|----------|------------|----------------|
| `ecs_ptr_to_json()` | Typed value | `{"x":10, "y":20}` |
| `ecs_array_to_json()` | Array of values | `[{"x":1}, {"x":2}]` |
| `ecs_entity_to_json()` | Single entity | `{"name":"Foo", "components":{...}}` |
| `ecs_type_info_to_json()` | Type schema | `{"struct":{"members":[{"name":"x", "type":"i32"}]}}` |

Sources: [include/flecs/addons/json.h:136-203]()

### JSON Entity Format

An entity serialized with `ecs_entity_to_json()` produces this structure:

```json
{
  "name": "EntityName",
  "tags": ["Tag1", "Tag2"],
  "pairs": {
    "Relationship": "Target",
    "ChildOf": "Parent"
  },
  "components": {
    "Position": {"x": 10, "y": 20},
    "Velocity": {"x": 1, "y": 0}
  }
}
```

**Serialization Options** (`ecs_entity_to_json_desc_t`):
- `serialize_entity_id`: Include numeric entity ID
- `serialize_doc`: Include documentation metadata
- `serialize_full_paths`: Use full paths vs. simple names
- `serialize_values`: Include component values (else just names)

Sources: [include/flecs/addons/json.h:220-234]()

### Deserialization Architecture

```mermaid
graph TB
    subgraph "Deserialization Entry Points"
        PtrFromJson["ecs_ptr_from_json()<br/>Deserialize to typed value"]
        EntityFromJson["ecs_entity_from_json()<br/>Deserialize to entity"]
        WorldFromJson["ecs_world_from_json()<br/>Deserialize world state"]
    end
    
    subgraph "JSON Parsing"
        Tokenizer["flecs_json_parse()<br/>Token extraction"]
        TokenType["ecs_json_token_t<br/>type detection"]
        Expect["flecs_json_expect()<br/>validation"]
    end
    
    subgraph "Type Deserialization"
        MetaCursor["ecs_meta_cursor_t"]
        CursorSet["ecs_meta_set_*()<br/>value assignment"]
    end
    
    subgraph "Entity Deserialization"
        ParseIds["Parse 'ids' array"]
        ParseValues["Parse 'values' object"]
        ApplyIds["ecs_add_id() per tag/pair"]
        EnsureEntity["flecs_json_ensure_entity()<br/>create/lookup"]
    end
    
    PtrFromJson --> Tokenizer
    EntityFromJson --> ParseIds
    WorldFromJson --> EntityFromJson
    
    Tokenizer --> TokenType
    TokenType --> Expect
    
    Expect --> MetaCursor
    MetaCursor --> CursorSet
    
    ParseIds --> ApplyIds
    ParseValues --> MetaCursor
    EnsureEntity --> ApplyIds
```

**Deserialization Process**: JSON input is tokenized into structural elements (braces, brackets, commas) and values (strings, numbers, booleans). For typed values, a meta cursor navigates the type structure while parsing JSON, setting values as it goes. For entities, IDs are added first, then component values are deserialized using cursors.

Sources: [src/addons/json/deserialize.c:104-159](), [src/addons/json/json.c:42-134]()

### JSON Token Types

| Token Type | Description | Example |
|------------|-------------|---------|
| `JsonObjectOpen` | `{` | Start of object |
| `JsonObjectClose` | `}` | End of object |
| `JsonArrayOpen` | `[` | Start of array |
| `JsonArrayClose` | `]` | End of array |
| `JsonString` | `"text"` | String literal |
| `JsonNumber` | `123.45` | Numeric value |
| `JsonLargeInt` | Large integer | Detected when > 15 digits |
| `JsonBoolean` | `true`/`false` | Boolean value |
| `JsonNull` | `null` | Null value |

Sources: [src/addons/json/json.h:14-30](), [src/addons/json/json.c:93-109]()

## REST API

The REST addon provides an HTTP server that exposes ECS data and operations through REST endpoints. It leverages JSON serialization to enable remote inspection, modification, and querying of entities.

### REST Endpoint Reference

| Endpoint | Method | Purpose | Example |
|----------|--------|---------|---------|
| `/entity/:path` | GET | Serialize entity | `/entity/Player` → entity JSON |
| `/query` | GET | Execute query | `?expr=Position, Velocity` |
| `/world` | GET | Serialize world | Returns all entities |
| `/type_info/:path` | GET | Get type schema | `/type_info/Position` |

**Query Parameters**: GET requests support serialization parameters like `?values=true` to control output format. Query endpoints support `?offset=0&limit=1000` for pagination.

Sources: [include/flecs/addons/json.h:236-263]()

### Custom Type Serialization

For types requiring special handling, use `EcsOpaque` to provide custom serialization callbacks:

```c
ecs_opaque(world, {
    .entity = ecs_id(MyType),
    .type.as_type = ecs_id(MySerializableType),
    .type.serialize = my_serialize_fn
});
```

Opaque types delegate serialization to another type or provide custom per-member assignment logic via the `ecs_serializer_t` interface.

Sources: [include/flecs/addons/meta.h:125](), [src/addons/json/serialize_value.c:99-104]()

---

**Related Pages**:
- For details on type registration and metadata, see [Meta Reflection](#9.1).
- For details on JSON formats and conversion, see [JSON Serialization](#9.2).
- For details on the HTTP server and remote access, see [REST API](#9.3).

---

