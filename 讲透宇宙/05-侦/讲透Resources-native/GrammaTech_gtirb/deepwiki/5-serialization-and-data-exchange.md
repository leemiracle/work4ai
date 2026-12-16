<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/gtirb · page 5 Serialization and Data Exchange · fetched 2026-11-16 -->

# Serialization and Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/SymbolicExpression.hpp](include/gtirb/SymbolicExpression.hpp)
- [proto/ByteInterval.proto](proto/ByteInterval.proto)
- [proto/CodeBlock.proto](proto/CodeBlock.proto)
- [proto/DataBlock.proto](proto/DataBlock.proto)
- [proto/SymbolicExpression.proto](proto/SymbolicExpression.proto)
- [python/gtirb/serialization.py](python/gtirb/serialization.py)
- [python/tests/test_node_from_uuid.py](python/tests/test_node_from_uuid.py)
- [python/tests/test_serialization.py](python/tests/test_serialization.py)
- [src/SymbolicExpression.cpp](src/SymbolicExpression.cpp)
- [src/test/SymbolicExpression.test.cpp](src/test/SymbolicExpression.test.cpp)

</details>



This document covers GTIRB's cross-language serialization mechanisms and data interchange patterns. GTIRB uses Protocol Buffers as the primary serialization format to enable data exchange between C++, Python, Common Lisp, and Java APIs. The Python API additionally provides a sophisticated codec architecture for type-safe serialization of auxiliary data.

For information about specific Protocol Buffers schemas and codec implementations, see [Protocol Buffers and Codecs](#5.1). For details about error handling patterns during serialization, see [Error Handling](#5.2).

## Cross-Language Serialization Architecture

GTIRB's serialization system operates at two levels: Protocol Buffers for core IR data structures, and language-specific codec systems for extensible auxiliary data. This design enables both strong cross-language compatibility and extensibility within individual language APIs.

```mermaid
graph TB
    subgraph "Python API"
        PyIR["IR (Python)"]
        PyModule["Module (Python)"]
        PyAuxData["AuxData (Python)"]
        PySerializer["Serialization"]
        PyCodecs["Codec Registry"]
    end
    
    subgraph "Protocol Buffers Layer"
        ProtoIR["IR.proto"]
        ProtoModule["Module.proto"]
        ProtoSymExpr["SymbolicExpression.proto"]
        ProtoBuf["Binary Protocol Buffer"]
    end
    
    subgraph "C++ API"
        CppIR["gtirb::IR"]
        CppModule["gtirb::Module"]  
        CppSymExpr["gtirb::SymbolicExpression"]
        CppContext["gtirb::Context"]
    end
    
    PyIR -->|"toProtobuf()"| ProtoIR
    PyModule -->|"toProtobuf()"| ProtoModule
    PyAuxData -->|"PySerializer.encode()"| ProtoBuf
    
    ProtoIR -->|"serialize()"| ProtoBuf
    ProtoModule -->|"serialize()"| ProtoBuf
    ProtoSymExpr -->|"serialize()"| ProtoBuf
    
    ProtoBuf -->|"parse()"| ProtoIR
    ProtoBuf -->|"parse()"| ProtoModule
    ProtoBuf -->|"PySerializer.decode()"| PyAuxData
    
    ProtoIR -->|"fromProtobuf()"| CppIR
    ProtoModule -->|"fromProtobuf()"| CppModule
    ProtoSymExpr -->|"fromProtobuf()"| CppSymExpr
    
    PyCodecs -.-> PySerializer
    CppContext -.-> CppIR
```

Sources: [python/gtirb/serialization.py:652-875](), [src/SymbolicExpression.cpp:69-127](), [proto/SymbolicExpression.proto:15-125]()

## Protocol Buffers Integration

Protocol Buffers serve as GTIRB's primary serialization format, providing schema-defined, versioned, cross-language data exchange. Each core GTIRB entity has a corresponding `.proto` definition that specifies its binary representation.

```mermaid
graph LR
    subgraph "Core GTIRB Entities"
        IRNode["gtirb::IR"]
        ModuleNode["gtirb::Module"]
        SymExpr["gtirb::SymbolicExpression"]
        ByteInt["gtirb::ByteInterval"]
    end
    
    subgraph "Protocol Buffer Schemas"
        IRProto["IR.proto"]
        ModuleProto["Module.proto"]  
        SymExprProto["SymbolicExpression.proto"]
        ByteIntProto["ByteInterval.proto"]
    end
    
    subgraph "Serialization Functions"
        ToProto["toProtobuf()"]
        FromProto["fromProtobuf()"]
        Serialize["SerializeToOstream()"]
        Parse["ParseFromIstream()"]
    end
    
    IRNode -->|"converts to"| IRProto
    ModuleNode -->|"converts to"| ModuleProto
    SymExpr -->|"converts to"| SymExprProto
    ByteInt -->|"converts to"| ByteIntProto
    
    IRProto --> ToProto
    ModuleProto --> ToProto
    SymExprProto --> ToProto
    ByteIntProto --> ToProto
    
    ToProto --> Serialize
    Parse --> FromProto
    
    FromProto --> IRNode
    FromProto --> ModuleNode
    FromProto --> SymExpr
    FromProto --> ByteInt
```

Sources: [proto/SymbolicExpression.proto:24-34](), [proto/ByteInterval.proto:31-39](), [src/SymbolicExpression.cpp:69-105]()

The Protocol Buffer definitions include support for complex nested structures. For example, `SymbolicExpression.proto` defines variant types for different symbolic expression forms:

| Proto Message | C++ Type | Purpose |
|---------------|----------|---------|
| `SymAddrConst` | `gtirb::SymAddrConst` | "Symbol + Offset" expressions |
| `SymAddrAddr` | `gtirb::SymAddrAddr` | "(Sym1 - Sym2) / Scale + Offset" expressions |
| `SymAttribute` | `gtirb::SymAttribute` | Relocation attribute flags |

## Python Codec Architecture

The Python API extends basic Protocol Buffer serialization with a sophisticated codec system for auxiliary data. The `Serialization` class manages a registry of type-specific codecs that provide type-safe encoding and decoding of complex data structures.

```mermaid
graph TB
    subgraph "Serialization Class"
        SerializationClass["Serialization"]
        CodecRegistry["codecs: Dict[str, Type[Codec]]"]
        ParseType["_parse_type()"]
        DecodeTree["_decode_tree()"]
        EncodeTree["_encode_tree()"]
    end
    
    subgraph "Built-in Codecs"
        StringCodec["StringCodec"]
        UUIDCodec["UUIDCodec"]
        MappingCodec["MappingCodec"]
        SequenceCodec["SequenceCodec"]
        VariantCodec["VariantCodec"]
        IntCodecs["Int64Codec, Uint32Codec, etc."]
    end
    
    subgraph "Type System"
        SubtypeTree["SubtypeTree"]
        TypeParser["Type Name Parser"]
        TypeHints["mapping<string,sequence<UUID>>"]
    end
    
    subgraph "Data Flow"
        RawBytes["Binary Data"]
        PythonObj["Python Objects"]
        TypeName["Type Name String"]
    end
    
    SerializationClass --> CodecRegistry
    SerializationClass --> ParseType
    SerializationClass --> DecodeTree
    SerializationClass --> EncodeTree
    
    CodecRegistry --> StringCodec
    CodecRegistry --> UUIDCodec
    CodecRegistry --> MappingCodec
    CodecRegistry --> SequenceCodec
    CodecRegistry --> VariantCodec
    CodecRegistry --> IntCodecs
    
    TypeName --> ParseType
    ParseType --> SubtypeTree
    SubtypeTree --> DecodeTree
    SubtypeTree --> EncodeTree
    
    RawBytes --> DecodeTree
    DecodeTree --> PythonObj
    PythonObj --> EncodeTree
    EncodeTree --> RawBytes
    
    DecodeTree -.-> CodecRegistry
    EncodeTree -.-> CodecRegistry
```

Sources: [python/gtirb/serialization.py:652-701](), [python/gtirb/serialization.py:702-875](), [python/gtirb/serialization.py:143-188]()

### Codec Registration and Type Parsing

The codec system uses string-based type names that are parsed into structured type trees. Each codec handles a specific type pattern and can recursively invoke other codecs for nested types:

| Codec Class | Type Name | Purpose |
|-------------|-----------|---------|
| `StringCodec` | `"string"` | UTF-8 encoded strings |
| `UUIDCodec` | `"UUID"` | UUIDs and Node references |
| `MappingCodec` | `"mapping<K,V>"` | Dictionary-like structures |
| `SequenceCodec` | `"sequence<T>"` | List-like structures |
| `VariantCodec` | `"variant<T1,T2,...>"` | Union types |

The `SubtypeTree` class represents parsed type names as a recursive structure that captures both the primary type and its generic parameters.

## Cross-Language UUID Resolution

A critical aspect of GTIRB's serialization is maintaining object identity across language boundaries through UUID-based references. The `UUIDCodec` demonstrates this pattern by attempting to resolve UUIDs to actual Node objects during deserialization.

```mermaid
sequenceDiagram
    participant PyObj as "Python Object"
    participant UUIDCodec as "UUIDCodec"
    participant BinaryStream as "Binary Stream"
    participant CacheFn as "get_by_uuid()"
    participant IRCache as "IR UUID Cache"
    
    Note over PyObj,IRCache: Encoding Process
    PyObj->>UUIDCodec: encode(Node/UUID)
    UUIDCodec->>BinaryStream: write(uuid.bytes)
    
    Note over PyObj,IRCache: Decoding Process  
    BinaryStream->>UUIDCodec: read(16 bytes)
    UUIDCodec->>UUIDCodec: UUID(bytes)
    UUIDCodec->>CacheFn: get_by_uuid(uuid)
    CacheFn->>IRCache: lookup(uuid)
    
    alt Node Found
        IRCache-->>CacheFn: return Node
        CacheFn-->>UUIDCodec: return Node
        UUIDCodec-->>PyObj: return Node
    else Node Not Found
        IRCache-->>CacheFn: return None
        CacheFn-->>UUIDCodec: return None
        UUIDCodec-->>PyObj: return raw UUID
    end
```

Sources: [python/gtirb/serialization.py:564-602](), [python/tests/test_serialization.py:91-157](), [python/tests/test_node_from_uuid.py:13-86]()

## Error Handling and Graceful Degradation

The serialization system includes robust error handling that enables graceful degradation when encountering unknown data types. The `UnknownData` class preserves binary data that cannot be decoded, allowing it to be re-encoded without loss.

When the decoder encounters an unknown codec name, it catches the `UnknownCodecError` and returns the entire binary blob as `UnknownData`. During encoding, `UnknownData` instances are written directly to the output stream without interpretation.

Sources: [python/gtirb/serialization.py:645-651](), [python/gtirb/serialization.py:849-852](), [python/gtirb/serialization.py:863-867]()

---

