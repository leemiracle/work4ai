<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/pbtk · page 3 Extraction Methods · fetched 2026-11-16 -->

# Extraction Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/from_binary.py](extractors/from_binary.py)
- [extractors/jar_extract.py](extractors/jar_extract.py)
- [extractors/web_extract.py](extractors/web_extract.py)

</details>



This page covers the different methods pbtk uses to extract protobuf definitions from various sources. These extraction methods form the first step in pbtk's three-stage workflow, where .proto files are reconstructed from target applications before being used to define endpoints and test APIs.

For information about using the extracted protobuf definitions to communicate with APIs, see [Communication Protocols](#4). For details about the GUI workflow that orchestrates these extraction methods, see [GUI Workflow](#2.1).

## Overview

pbtk implements a plugin-based extraction system that can analyze multiple types of sources to recover protobuf message structures. The system uses the `@register_extractor` decorator to register different extraction methods, each specialized for specific file types or analysis techniques.

## Extractor Plugin Architecture

```mermaid
graph TB
    subgraph "Registration System"
        REG["@register_extractor decorator<br/>utils/common.py"]
        MAIN["extractor_main()<br/>utils/common.py"]
    end
    
    subgraph "Extractor Implementations"
        JAR["jar_extract()<br/>extractors/jar_extract.py<br/>Handles: *.jar, *.dex, *.apk"]
        WEB["pburl_extract()<br/>extractors/web_extract.py<br/>Handles: http://*"]
        BIN["from_binary()<br/>extractors/from_binary.py<br/>Handles: *.dll, *.so"]
    end
    
    subgraph "Supporting Tools"
        JARWRAP["JarWrapper<br/>utils/java_wrapper.py"]
        JAD["JAD Decompiler<br/>External binary"]
        DEX2JAR["dex2jar<br/>External tool"]
        CHROME["Chrome Browser<br/>Remote debugging API"]
        PROTOC["protoc compiler<br/>FileDescriptorProto parsing"]
    end
    
    subgraph "Output Generation"
        NEST["nest_and_print_to_files()<br/>utils/nest_messages.py"]
        DESCPB["descpb_to_proto()<br/>utils/descpb_to_proto.py"]
        PROTOS["~/.pbtk/protos/<br/>.proto files"]
    end
    
    REG --> JAR
    REG --> WEB
    REG --> BIN
    MAIN --> REG
    
    JAR --> JARWRAP
    JAR --> JAD
    JAR --> DEX2JAR
    WEB --> CHROME
    BIN --> PROTOC
    
    JAR --> NEST
    WEB --> PROTOS
    BIN --> DESCPB
    
    NEST --> PROTOS
    DESCPB --> PROTOS
```

The extraction system uses a decorator-based plugin architecture where each extractor registers itself with metadata including name, description, file type support, and dependencies.

Sources: [extractors/jar_extract.py:40-42](), [extractors/web_extract.py:48-51](), [extractors/from_binary.py:28-29](), [utils/common.py:15]()

## Extraction Method Classification

| Method | Target Sources | Analysis Technique | Primary Use Cases |
|--------|---------------|-------------------|-------------------|
| `jar_extract` | Java/Android applications | Bytecode decompilation + pattern matching | APK reverse engineering, JAR analysis |
| `pburl_extract` | Web applications | Browser automation + JavaScript hooking | Google Maps API discovery, web protobuf-URL capture |
| `from_binary` | Native binaries | Embedded metadata parsing | C++ application analysis, shared library analysis |

## Input Processing Workflow

```mermaid
sequenceDiagram
    participant USER as "User Input"
    participant GUI as "GUI/CLI Interface"
    participant REG as "Plugin Registry"
    participant EXT as "Selected Extractor"
    participant TOOLS as "External Tools"
    participant OUTPUT as "File System"
    
    USER->>GUI: "Provide input file/URL"
    GUI->>REG: "Find compatible extractor"
    REG->>GUI: "Return extractor function"
    GUI->>EXT: "Call extractor with input"
    
    alt Java/Android Files
        EXT->>TOOLS: "dex2jar, JAD decompilation"
        TOOLS->>EXT: "Decompiled source code"
        EXT->>EXT: "Parse method calls, switches"
    else Web URLs
        EXT->>TOOLS: "Launch Chrome with debugging"
        TOOLS->>EXT: "JavaScript execution context"
        EXT->>EXT: "Hook protobuf-URL functions"
    else Binary Files
        EXT->>EXT: "Scan for .proto signatures"
        EXT->>EXT: "Parse FileDescriptorProto"
    end
    
    EXT->>OUTPUT: "Generate .proto files"
    EXT->>GUI: "Yield progress updates"
```

Each extractor follows a common pattern of accepting input, using specialized analysis techniques, and generating standardized .proto file outputs that can be consumed by the rest of pbtk's pipeline.

Sources: [extractors/jar_extract.py:43-252](), [extractors/web_extract.py:52-130](), [extractors/from_binary.py:30-78]()

## Common Infrastructure

All extractors share common infrastructure provided by `utils/common.py`:

- **Plugin Registration**: The `@register_extractor` decorator registers extractors with metadata including dependencies and supported file types
- **Progress Reporting**: Extractors yield `('_progress', (message, progress))` tuples to update the GUI
- **File Output**: Extractors yield `(filename, content)` tuples to save .proto files to `~/.pbtk/protos/`
- **Error Handling**: The `extractor_main()` function provides consistent CLI interface and error handling

### Extractor Function Signature

```python
@register_extractor(name='extractor_name', 
                    desc='Description', 
                    depends={'binaries': ['tool1'], 'modules': ['module1']})
def extractor_function(input_path):
    # Analysis logic
    yield '_progress', ('Status message', progress_fraction)
    yield 'output.proto', proto_content
```

Sources: [extractors/jar_extract.py:40-43](), [extractors/web_extract.py:48-52](), [extractors/from_binary.py:28-30]()

## Analysis Techniques by Source Type

### Java/Android Bytecode Analysis
The `jar_extract` method uses a multi-stage decompilation and pattern matching approach:

1. **Library Detection**: Scan for CodedInputStream/CodedOutputStream signatures to identify protobuf implementations
2. **Code Decompilation**: Use JAD to convert bytecode to readable Java source
3. **Pattern Matching**: Parse switch statements and method calls to reconstruct field definitions
4. **Message Nesting**: Use `nest_messages.py` to organize related message types

### Web Application JavaScript Hooking
The `pburl_extract` method uses Chrome's remote debugging protocol:

1. **Browser Launch**: Start Chrome with `--remote-debugging-port`
2. **Script Interception**: Hook JavaScript protobuf-URL generation functions
3. **Runtime Capture**: Capture protobuf structures during actual API calls
4. **URL Pattern Analysis**: Extract endpoint patterns and parameter mappings

### Binary Metadata Parsing
The `from_binary` method searches for embedded FileDescriptorProto data:

1. **Signature Scanning**: Search for `.proto` strings in binary data
2. **Varint Parsing**: Use protobuf varint decoding to find message boundaries
3. **Descriptor Parsing**: Parse embedded FileDescriptorProto structures
4. **Proto Generation**: Convert descriptors to human-readable .proto syntax

Sources: [extractors/jar_extract.py:254-963](), [extractors/web_extract.py:131-442](), [extractors/from_binary.py:30-78]()

---

