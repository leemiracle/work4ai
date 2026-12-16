<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 6 Structure Definition System · fetched 2026-11-16 -->

# Structure Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STRUCTURES.md](STRUCTURES.md)
- [binder_trace/binder_trace/overrides.py](binder_trace/binder_trace/overrides.py)
- [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct](binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct)

</details>



The Structure Definition System is the foundational mechanism that enables binder-trace to correctly interpret Android Binder IPC transactions across different Android versions. This system maintains version-specific definitions of AIDL interfaces and Parcelable structures, and provides the runtime logic to select and load the correct definitions based on the target device's Android version.

This page covers the architectural design of the structure system and how it integrates with the parsing pipeline. For details on the `.struct` file format and their contents, see [Structure Files](#6.1). For information about complex types that require custom parsing logic beyond structure definitions, see [Override System](#6.2).

## The Android Versioning Challenge

Android Binder interfaces lack backward and forward compatibility guarantees. Interface definitions are only required to be internally consistent within a single Android build, which creates fundamental challenges for a cross-version tracing tool.

### Method Numbering Instability

AIDL interface methods are assigned integer codes based on their declaration order. When Android source code changes, these assignments can shift:

```mermaid
graph LR
    subgraph V1["Android Version N"]
        M1V1["getPid() → 0"]
        M2V1["getName() → 1"]
    end
    
    subgraph V2["Android Version N+1"]
        M0V2["getId() → 0"]
        M1V2["getPid() → 1"]
        M2V2["getName() → 2"]
    end
    
    V1 -.->|"method added"| V2
    
    style M1V1 fill:#f9f9f9
    style M1V2 fill:#f9f9f9
```

In this example, when `getId()` is added to an interface, the method codes for `getPid()` and `getName()` shift. A structure definition created for Version N will incorrectly map method codes when used against Version N+1.

**Sources:** [STRUCTURES.md:3-24]()

### Structural Drift

Similar incompatibilities arise from:

- **Method removal**: Decrements subsequent method codes
- **Argument modification**: Changes parameter parsing sequences
- **Parcelable field changes**: Alters deserialization logic for complex types

This means structure definitions must precisely match the target Android build. The system cannot simply "update to the latest version" - it must maintain version-specific definition sets.

**Sources:** [STRUCTURES.md:24-27]()

## Architecture Overview

```mermaid
graph TB
    subgraph Sources["AOSP Source Code"]
        AIDL["AIDL Interface<br/>Definitions"]
        Parcelables["Parcelable<br/>Implementations"]
    end
    
    subgraph Generator["Structure Generator"]
        Extract["java-aidl-generator"]
    end
    
    subgraph Repository["binder_trace/structs/"]
        V9["android-9.0.0_r*/"]
        V10["android-10.0.0_r*/"]
        V11["android-11.0.0_r*/"]
        V12["android-12.0.0_r*/"]
        V13["android-13.0.0_r*/"]
        V14["android-14.0.0_r*/"]
    end
    
    subgraph Runtime["Runtime Components"]
        CLI["CLI -a flag"]
        StructStore["StructureStore"]
        Parser["ParcelParser"]
    end
    
    AIDL --> Extract
    Extract --> V9
    Extract --> V10
    Extract --> V11
    Extract --> V12
    Extract --> V13
    Extract --> V14
    
    CLI -->|"selects version"| StructStore
    V9 -.->|"loads"| StructStore
    V10 -.->|"loads"| StructStore
    V11 -.->|"loads"| StructStore
    V12 -.->|"loads"| StructStore
    V13 -.->|"loads"| StructStore
    V14 -.->|"loads"| StructStore
    
    StructStore -->|"provides definitions"| Parser
    
    Parcelables -.->|"complex types"| Overrides["overrides.py"]
    Overrides -->|"supplements"| Parser
```

The structure definition system spans from build-time generation to runtime parsing:

1. **Generation**: Structure files are generated from AOSP source code for specific Android releases
2. **Storage**: Version-specific directories contain `.struct` JSON files defining interfaces
3. **Selection**: User specifies Android version via CLI `-a` flag
4. **Loading**: `StructureStore` loads the appropriate structure set
5. **Usage**: `ParcelParser` queries structures during deserialization

**Sources:** Diagram 5 from high-level architecture

## Structure File Organization

Structure files are organized in a hierarchical directory structure mirroring Android's package namespace:

```mermaid
graph TD
    Root["structs/"]
    
    Root --> V10["android-10.0.0_r47/"]
    Root --> V11["android-11.0.0_r25/"]
    Root --> VN["android-X.X.X_rYY/"]
    
    V10 --> A10["android/"]
    V10 --> C10["com/"]
    
    A10 --> AF10["app/"]
    A10 --> AC10["content/"]
    A10 --> AO10["os/"]
    
    AF10 --> IF1["IActivityManager.struct"]
    AF10 --> IF2["IApplicationThread.struct"]
    
    AC10 --> IF3["IContentProvider.struct"]
    
    AO10 --> IF4["IServiceManager.struct"]
    
    C10 --> CG["google/"]
    CG --> CA["android/"]
    CA --> CM["media/"]
    CM --> IF5["IMediaPlayer.struct"]
```

Each Android version directory follows this pattern:
- **Root level**: `structs/android-{VERSION}_r{RELEASE}/`
- **Package structure**: Mirrors Java package hierarchy (`android.app.IActivityManager` → `android/app/IActivityManager.struct`)
- **File naming**: Interface or class name with `.struct` extension

**Sources:** [binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99]()

## Structure File Format

Structure files are JSON documents with a standardized schema:

```mermaid
graph TD
    Root["IGraphicBufferSource.struct"]
    
    Root --> Meta["Metadata"]
    Root --> Type["type: 'Interface'"]
    Root --> Calls["calls[]"]
    
    Meta --> Prod["produced_on"]
    Meta --> Src["source_location"]
    Meta --> Full["full_name"]
    Meta --> Producer["producer"]
    
    Calls --> C1["Call 1"]
    Calls --> C2["Call 2"]
    Calls --> CN["Call N"]
    
    C1 --> Code1["code: 1"]
    C1 --> Name1["name: 'configure'"]
    C1 --> In1["in: []"]
    C1 --> Out1["out: []"]
    C1 --> OneWay1["oneWay: false"]
    
    In1 --> InParam1["omxNode: 'readStrongBinder'"]
    In1 --> InParam2["dataSpace: 'readInt32'"]
    
    Out1 --> OutParam1["__exception: 'readException'"]
```

### Field Definitions

| Field | Type | Purpose |
|-------|------|---------|
| `produced_on` | ISO 8601 timestamp | Generation time for debugging |
| `source_location` | string | AOSP source path (often empty) |
| `full_name` | string | Fully qualified interface name |
| `producer` | string | Generator identifier (`java-aidl-generator`) |
| `type` | string | Always `"Interface"` for AIDL definitions |
| `name` | string | Short interface name |
| `calls` | array | Method definitions |

### Call Specification

Each call object defines a single interface method:

```json
{
    "code": 1,
    "in": [
        {"omxNode": "readStrongBinder"},
        {"dataSpace": "readInt32"}
    ],
    "name": "configure",
    "oneWay": false,
    "out": [
        {"__exception": "readException"}
    ]
}
```

| Field | Description |
|-------|-------------|
| `code` | Integer method identifier used in Binder transactions |
| `name` | Human-readable method name |
| `oneWay` | Boolean indicating asynchronous call (no reply expected) |
| `in` | Array of input parameter specifications |
| `out` | Array of output parameter specifications |

### Parameter Specifications

Parameters are represented as single-key objects where:
- **Key**: Parameter name (or `__exception` for error handling, `__return` for return values)
- **Value**: ParcelParser method name to deserialize this type

Common deserializer methods include:
- `readInt32`, `readInt64`, `readFloat`, `readDouble`, `readBool`
- `readString8`, `readString16`
- `readStrongBinder`, `readFileDescriptor`
- `readParcelable`, `readException`
- `readByteVector`, `readInt32Vector`

**Sources:** [binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99]()

## Runtime Structure Selection

```mermaid
sequenceDiagram
    participant User
    participant CLI as "__main__.py"
    participant Injector as "FridaInjector"
    participant Store as "StructureStore"
    participant FS as "File System"
    participant Parser as "ParcelParser"
    
    User->>CLI: "binder-trace -a 11 ..."
    CLI->>Injector: "android_version=11"
    Injector->>Store: "load_structures(11)"
    Store->>FS: "list(structs/android-11.0.0_r*/)"
    FS-->>Store: "android-11.0.0_r25/"
    Store->>FS: "read all .struct files"
    FS-->>Store: "JSON structure data"
    Store->>Store: "build lookup tables"
    Store-->>Injector: "structures loaded"
    
    Note over Parser: "During parsing..."
    Parser->>Store: "get_interface('android.app.IActivityManager')"
    Store-->>Parser: "interface definition"
    Parser->>Store: "get_method(interface, code=5)"
    Store-->>Parser: "method specification"
```

The structure selection process occurs during initialization:

1. **User specification**: User provides Android version via `-a` flag (e.g., `-a 11` for Android 11)
2. **Directory matching**: System locates `structs/android-11.0.0_r*/` directory
3. **Batch loading**: All `.struct` files in the version directory are loaded into memory
4. **Index building**: `StructureStore` builds lookup tables by interface name and method code
5. **Query interface**: `ParcelParser` queries structures during transaction parsing

### Version Matching Logic

The system supports partial version matching:
- `-a 11` matches any Android 11 release (`android-11.0.0_r*`)
- Multiple release directories may exist for the same major version
- The system selects the first matching directory (alphabetically)

**Sources:** [binder_trace/overrides.py:19-22]() (ANDROID_VERSION constant indicates version-specific loading)

## Integration with Parsing

The structure system integrates tightly with the Parcel deserialization pipeline:

```mermaid
graph LR
    subgraph Input["Raw Transaction"]
        InterfaceName["Interface Token"]
        MethodCode["Method Code"]
        ParcelData["Parcel Bytes"]
    end
    
    subgraph Lookup["Structure Resolution"]
        Query1["StructureStore.get_interface()"]
        Query2["interface.get_method(code)"]
        MethodDef["Method Definition"]
    end
    
    subgraph Parsing["Deserialization"]
        InParams["Parse 'in' params"]
        OutParams["Parse 'out' params"]
        ReadOps["readInt32(), readString16()..."]
    end
    
    subgraph Output["Structured Data"]
        Fields["Field objects"]
        Blocks["Block objects"]
    end
    
    InterfaceName --> Query1
    MethodCode --> Query2
    Query1 --> MethodDef
    Query2 --> MethodDef
    
    MethodDef --> InParams
    MethodDef --> OutParams
    ParcelData --> ReadOps
    
    InParams --> ReadOps
    OutParams --> ReadOps
    
    ReadOps --> Fields
    Fields --> Blocks
```

### Parsing Workflow

1. **Interface resolution**: Parser extracts interface token from Parcel header, queries `StructureStore` for interface definition
2. **Method lookup**: Parser uses method code to retrieve specific call specification from interface
3. **Parameter iteration**: For each parameter in `in` array (TRANSACT) or `out` array (REPLY):
   - Extract parameter name and deserializer method name
   - Invoke corresponding `ParcelParser.read*()` method
   - Wrap result in `Field` object
4. **Tree construction**: Fields are organized into a hierarchical `Block` structure

**Sources:** See [Parcel Deserialization](#5.5) for detailed parsing logic

## Relationship with Override System

The structure system handles standard AIDL interface definitions, but certain complex Parcelable types require custom parsing logic not expressible in `.struct` files. The override system complements structures:

```mermaid
graph TB
    subgraph StructSystem["Structure System"]
        StructFiles[".struct Files"]
        StdTypes["Standard Types:<br/>int32, string, bool, etc."]
    end
    
    subgraph OverrideSystem["Override System"]
        OverridePy["overrides.py"]
        ComplexTypes["Complex Types:<br/>Uri, IntentFilter,<br/>CharSequence, etc."]
    end
    
    subgraph Parser["ParcelParser"]
        CheckType["Determine type"]
        UsageDecision{{"Has override?"}}
        UseStruct["Use structure definition"]
        UseOverride["Use override handler"]
    end
    
    StructFiles --> StdTypes
    OverridePy --> ComplexTypes
    
    CheckType --> UsageDecision
    UsageDecision -->|"No"| UseStruct
    UsageDecision -->|"Yes"| UseOverride
    
    StdTypes -.-> UseStruct
    ComplexTypes -.-> UseOverride
```

### Division of Responsibility

| System | Handles | Example Types |
|--------|---------|---------------|
| **Structure System** | AIDL-defined interfaces and simple Parcelables | `IActivityManager`, `IContentProvider`, primitive types, standard collections |
| **Override System** | Complex runtime-constructed Parcelables | `android.net.Uri`, `android.content.IntentFilter`, `CharSequence` (with spans), `android.graphics.Bitmap` |

### Override Priority

When parsing a Parcelable:
1. `ParcelParser` calls `parcelableHasOverride(type)` to check for custom handler
2. If override exists, `parcelableOverride()` invokes type-specific parsing function
3. Otherwise, parser attempts to load structure from `.struct` files
4. If no structure found, parsing fails with `ParseError`

**Sources:** [binder_trace/overrides.py:25-101]()

## Limitations and Trade-offs

### Version Precision Requirement

The structure system's accuracy depends on exact version matching:

```mermaid
graph LR
    Device["Device:<br/>android-11.0.0_r25"]
    
    Exact["Structures:<br/>android-11.0.0_r25"]
    Close["Structures:<br/>android-11.0.0_r40"]
    Wrong["Structures:<br/>android-12.0.0_r1"]
    
    Device -->|"Perfect match"| Exact
    Device -->|"May have drift"| Close
    Device -->|"Likely incompatible"| Wrong
    
    Exact --> Result1["High accuracy"]
    Close --> Result2["Partial accuracy"]
    Wrong --> Result3["Parsing failures"]
    
    style Result1 fill:#f9f9f9
    style Result2 fill:#f9f9f9
    style Result3 fill:#f9f9f9
```

- **Perfect match**: Structures generated from same AOSP tag as device firmware
- **Minor version difference**: May work if no relevant interfaces changed between releases
- **Major version mismatch**: Likely to produce incorrect results or parse errors

### Coverage Constraints

Per [STRUCTURES.md:35](), achieving "100% accuracy across all devices" is acknowledged as impossible because:
- Android devices ship with vendor-modified frameworks
- Custom OEM interfaces are not in AOSP
- Minor firmware updates may alter interface definitions
- Not all AOSP release tags have generated structures

### Requesting New Structures

Users requiring structures for specific Android versions can request generation by providing an AOSP tag from the [official build list](https://source.android.com/docs/setup/about/build-numbers#source-code-tags-and-builds).

**Sources:** [STRUCTURES.md:28-35]()

## Version Metadata

Each override file contains a version marker indicating its target Android release:

```python
ANDROID_VERSION = "android-11.0.0_r25"
```

This serves as documentation but is not currently enforced at runtime. Future enhancements may validate consistency between loaded structures and override implementations.

**Sources:** [binder_trace/overrides.py:22]()

---

