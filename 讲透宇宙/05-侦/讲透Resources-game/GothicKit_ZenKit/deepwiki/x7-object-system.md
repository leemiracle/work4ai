<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Object System · fetched 2026-11-16 -->

# Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/CutsceneLibrary.hh](include/zenkit/CutsceneLibrary.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [include/zenkit/Object.hh](include/zenkit/Object.hh)
- [src/Archive.cc](src/Archive.cc)
- [src/Boxes.cc](src/Boxes.cc)
- [src/CutsceneLibrary.cc](src/CutsceneLibrary.cc)
- [src/Object.cc](src/Object.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/TestCutsceneLibrary.cc](tests/TestCutsceneLibrary.cc)

</details>



The Object System provides a polymorphic serialization framework that enables type-safe loading and saving of game data structures through ZenGin archives. It serves as the foundation for serializing all complex data types in ZenKit, including Virtual Objects (VOBs), world data, cutscene libraries, and materials. For details on the underlying archive serialization mechanisms, see [Archive Formats](#2.2.1).

**Sources:** [include/zenkit/Object.hh:1-112](), [src/Object.cc:1-15](), [src/Archive.cc:1-592]()

---

## Object Base Class

The `Object` class is an abstract base class that all serializable types derive from. It defines the interface for polymorphic serialization and type identification.

```mermaid
classDiagram
    class Object {
        <<abstract>>
        +get_object_type() ObjectType
        +get_version_identifier(GameVersion) uint16_t
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class VirtualObject {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class CutsceneLibrary {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class Material {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class World {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    Object <|-- VirtualObject
    Object <|-- CutsceneLibrary
    Object <|-- Material
    Object <|-- World
```

**Core Methods:**

| Method | Purpose |
|--------|---------|
| `get_object_type()` | Returns the `ObjectType` enum value identifying the concrete type |
| `get_version_identifier(GameVersion)` | Returns the version number for this object type in the specified game version |
| `load(ReadArchive&, GameVersion)` | Deserializes object state from an archive |
| `save(WriteArchive&, GameVersion)` | Serializes object state to an archive |

The base implementation provides default no-op behavior for all methods, allowing derived classes to override only what they need.

**Sources:** [include/zenkit/Object.hh:100-111](), [src/Object.cc:1-15]()

---

## Object Type System

The `ObjectType` enum provides a comprehensive type registry for all serializable objects in ZenKit. Each concrete object type has a unique enum value used for type identification during deserialization.

### ObjectType Enum Structure

The enum is organized into logical categories:

```mermaid
graph TB
    ObjectType["ObjectType Enum"]
    
    ObjectType --> VOB["VOB Types<br/>(0-43)"]
    ObjectType --> Support["Support Types<br/>(oCNpcTalent...zCWaypoint)"]
    ObjectType --> Cutscene["Cutscene Types<br/>(zCCSBlock...zCCSProps)"]
    ObjectType --> Meta["Meta Types<br/>(unknown, ignored)"]
    
    VOB --> Base["zCVob<br/>zCVobLevelCompo"]
    VOB --> Items["oCItem<br/>oCNpc"]
    VOB --> Interactive["oCMOB hierarchy<br/>(oCMobBed, oCMobFire, etc)"]
    VOB --> Triggers["zCTrigger hierarchy<br/>(zCMover, oCTriggerScript, etc)"]
    VOB --> Zones["Zone VOBs<br/>(oCZoneMusic, zCZoneZFog, etc)"]
    
    Support --> Visual["Visual Types<br/>(zCMesh, zCModel, zCMorphMesh)"]
    Support --> World["World Types<br/>(oCWorld, zCWayNet, zCWaypoint)"]
    Support --> Material["zCMaterial"]
```

### Type Categories

| Category | Range | Examples |
|----------|-------|----------|
| **VOB Types** | 0-43 | `zCVob`, `oCItem`, `oCNpc`, `zCTrigger`, `oCMobDoor` |
| **Support Objects** | 44+ | `zCEventManager`, `zCMesh`, `zCModel`, `oCWorld`, `zCMaterial` |
| **Cutscene Types** | | `zCCSBlock`, `zCCutscene`, `oCMsgConversation`, `zCCSLib` |
| **Special Values** | | `unknown`, `ignored` |

The `is_vobject(ObjectType)` helper function determines if a type represents a Virtual Object by checking if it falls within the VOB range (< `ObjectType::ignored`).

**Sources:** [include/zenkit/Object.hh:12-91](), [src/Archive.cc:29-101]()

---

## Object Type Registration

### The ZK_OBJECT Macro

Derived classes use the `ZK_OBJECT` macro to declare their object type. This macro expands to provide both a static `TYPE` constant and an override of `get_object_type()`:

```cpp
// Macro definition
#define ZK_OBJECT(s)                                                    \
public:                                                                 \
    static constexpr ObjectType TYPE = s;                               \
    ObjectType get_object_type() const override {                       \
        return s;                                                       \
    }
```

### Class Name to ObjectType Mapping

The archive system maintains bidirectional mappings between ZenGin class names and `ObjectType` values:

```mermaid
graph LR
    ClassName["Class Name String<br/>(from archive)"]
    OBJECTS["OBJECTS map<br/>string → ObjectType"]
    CLASS_NAMES["CLASS_NAMES map<br/>ObjectType → string"]
    ObjectType["ObjectType Enum"]
    
    ClassName -->|"read_object()"| OBJECTS
    OBJECTS --> ObjectType
    ObjectType -->|"write_object()"| CLASS_NAMES
    CLASS_NAMES --> ClassName
```

**Key Mappings (Examples):**

| Class Name String | ObjectType |
|-------------------|------------|
| `"zCVob"` | `ObjectType::zCVob` |
| `"oCNpc:zCVob"` | `ObjectType::oCNpc` |
| `"oCMobDoor:oCMobInter:oCMOB:zCVob"` | `ObjectType::oCMobDoor` |
| `"zCCSLib"` | `ObjectType::zCCSLib` |
| `"oCWorld:zCWorld"` | `ObjectType::oCWorld` |

The class name strings include the full inheritance chain using colon separators, reflecting the original ZenGin C++ hierarchy.

**Sources:** [src/Archive.cc:29-175](), [include/zenkit/Object.hh:93-99]()

---

## Polymorphic Serialization

The object system implements polymorphic serialization through virtual `load()` and `save()` methods combined with factory-based object instantiation.

### Reading Objects (Deserialization)

```mermaid
sequenceDiagram
    participant Client
    participant ReadArchive
    participant Factory["Object Factory<br/>(switch statement)"]
    participant Object["Concrete Object"]
    
    Client->>ReadArchive: read_object(version)
    ReadArchive->>ReadArchive: read_object_begin(obj)
    Note over ReadArchive: Reads class_name, version, index
    
    ReadArchive->>Factory: Look up class_name
    Factory->>Factory: Switch on ObjectType
    Factory-->>ReadArchive: std::make_shared<ConcreteType>()
    
    ReadArchive->>ReadArchive: Cache object by index
    ReadArchive->>Object: load(*this, version)
    Object->>ReadArchive: read_string(), read_int(), etc
    Object-->>Object: Populate fields
    
    ReadArchive->>ReadArchive: read_object_end()
    ReadArchive-->>Client: std::shared_ptr<Object>
```

The `ReadArchive::read_object()` method follows this algorithm:

1. **Read Object Header** - Calls `read_object_begin()` to extract class name, version, and index
2. **Handle Special Cases**:
   - `class_name == "\xA7"`: Reference to existing object - return from cache
   - `class_name == "%"`: Empty/null object - skip and return `nullptr`
3. **Factory Instantiation** - Large switch statement creates appropriate concrete type
4. **Cache Object** - Store `shared_ptr` in `_m_cache` map by index
5. **Deserialize** - Call `object->load(*this, version)` 
6. **Verify Completion** - Call `read_object_end()` to ensure all data consumed

**Sources:** [src/Archive.cc:255-527](), [include/zenkit/Archive.hh:133-145]()

### Writing Objects (Serialization)

```mermaid
sequenceDiagram
    participant Client
    participant WriteArchive
    participant Cache["Object Cache"]
    participant Object["Concrete Object"]
    
    Client->>WriteArchive: write_object(obj, version)
    
    alt Object in Cache
        WriteArchive->>Cache: Check _m_cache
        WriteArchive->>WriteArchive: write_ref(name, index)
        Note over WriteArchive: Writes reference marker
    else New Object
        WriteArchive->>Object: obj->get_object_type()
        WriteArchive->>WriteArchive: Look up class name
        WriteArchive->>WriteArchive: write_object_begin(name, class, ver)
        WriteArchive->>Cache: Store object → index
        WriteArchive->>Object: obj->save(*this, version)
        Object->>WriteArchive: write_string(), write_int(), etc
        WriteArchive->>WriteArchive: write_object_end()
    end
```

The serialization process handles object identity to avoid duplicating shared objects:

1. **Check Cache** - If object pointer exists in `_m_cache`, write a reference instead
2. **Get Type Info** - Retrieve `ObjectType` and look up class name string
3. **Write Header** - Call `write_object_begin()` with name, class, version
4. **Cache Object** - Store pointer → index mapping
5. **Serialize** - Call `object->save(*this, version)`
6. **Close Object** - Call `write_object_end()`

**Sources:** [src/Archive.cc:544-591](), [include/zenkit/Archive.hh:262-275]()

---

## Object Caching and References

The archive system implements object caching to handle shared references and circular dependencies. Each archive maintains a cache mapping object indices to `shared_ptr<Object>` instances.

### Reference Mechanism

```mermaid
graph TB
    subgraph "First Occurrence"
        Full["[myVob zCVob 1 42]<br/>...fields...<br/>[]"]
    end
    
    subgraph "Reference"
        Ref["[myVob § 0 42]<br/>[]"]
    end
    
    subgraph "Object Cache"
        Cache["_m_cache<br/>uint32_t → shared_ptr<br/><br/>42 → shared_ptr&lt;VirtualObject&gt;"]
    end
    
    Full -->|"First read:<br/>Store in cache"| Cache
    Ref -->|"Reference read:<br/>Look up index 42"| Cache
    
    style Full fill:#f9f9f9
    style Ref fill:#f9f9f9
    style Cache fill:#e8e8e8
```

**Reference Markers:**

| Marker | Meaning |
|--------|---------|
| `class_name == "\xA7"` (section symbol) | Reference to previously serialized object |
| `class_name == "%"` | Empty/null object placeholder |
| `index > 0` | Unique identifier within archive |

When reading:
- First occurrence: Object is instantiated, deserialized, and cached by index
- Subsequent references: Cache lookup returns same `shared_ptr` instance

When writing:
- First occurrence: Full serialization with unique index
- Subsequent uses: Reference marker with original index

This ensures object identity is preserved and prevents infinite recursion when serializing object graphs with cycles.

**Sources:** [src/Archive.cc:258-275](), [src/Archive.cc:568-574](), [include/zenkit/Archive.hh:258]()

---

## Version Handling

Objects implement version-specific serialization to maintain compatibility across Gothic 1 and Gothic 2 formats.

### Version Identifier System

```mermaid
graph LR
    Object["Object Instance"]
    Version["get_version_identifier()"]
    G1["Gothic 1 Version"]
    G2["Gothic 2 Version"]
    
    Object --> Version
    Version -->|GameVersion::GOTHIC_1| G1
    Version -->|GameVersion::GOTHIC_2| G2
    
    G1 --> Write1["Written to archive<br/>as version field"]
    G2 --> Write2["Written to archive<br/>as version field"]
```

Each concrete object type can define different version identifiers for different game versions by overriding `get_version_identifier(GameVersion)`:

```cpp
class ConversationMessageEvent : Object {
    uint16_t get_version_identifier(GameVersion game) const override {
        // Returns appropriate version for the game
        return game == GameVersion::GOTHIC_1 ? 12345 : 17408;
    }
};
```

### Conditional Serialization

The `GameVersion` parameter passed to `load()` and `save()` enables format-specific logic:

**Example from CutsceneLibrary:**

```cpp
void ConversationMessageEvent::load(ReadArchive& r, GameVersion version) {
    this->type = r.read_enum();
    
    if (r.is_save_game()) {
        // Save-game specific fields
        this->high_priority = r.read_bool();
        this->used = r.read_bool();
        this->deleted = r.read_bool();
    }
    
    this->text = r.read_string();
    this->name = r.read_string();
}
```

The version system allows objects to:
- Skip fields not present in older versions
- Apply format-specific parsing logic
- Handle save-game vs. regular archive differences
- Maintain backward compatibility

**Sources:** [include/zenkit/Object.hh:106](), [src/CutsceneLibrary.cc:13-37](), [include/zenkit/Misc.hh:10-17]()

---

## Factory Pattern Implementation

The object instantiation uses a centralized factory implemented as a large switch statement in `ReadArchive::read_object()`:

```mermaid
graph TB
    ReadObjectBegin["read_object_begin()"]
    ClassNameLookup["OBJECTS.find(class_name)"]
    Switch["switch(ObjectType)"]
    
    Factory["Factory Cases"]
    
    ReadObjectBegin --> ClassNameLookup
    ClassNameLookup --> Switch
    
    Switch --> Case1["case ObjectType::zCVob:<br/>make_shared&lt;VirtualObject&gt;()"]
    Switch --> Case2["case ObjectType::oCNpc:<br/>make_shared&lt;VNpc&gt;()"]
    Switch --> Case3["case ObjectType::zCCSLib:<br/>make_shared&lt;CutsceneLibrary&gt;()"]
    Switch --> Case4["case ObjectType::zCMaterial:<br/>make_shared&lt;Material&gt;()"]
    Switch --> CaseN["... 70+ cases ..."]
    
    Case1 --> Return["shared_ptr&lt;Object&gt;"]
    Case2 --> Return
    Case3 --> Return
    Case4 --> Return
    CaseN --> Return
```

The factory handles over 70 different object types, each mapped to its corresponding concrete class. Unknown types log an error and return `nullptr`.

**Sources:** [src/Archive.cc:283-508]()

---

