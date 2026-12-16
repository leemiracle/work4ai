<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/pbtk · page 5 Architecture and Development · fetched 2026-11-16 -->

# Architecture and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/__init__.py](extractors/__init__.py)
- [utils/common.py](utils/common.py)
- [utils/descpb_to_proto.py](utils/descpb_to_proto.py)
- [utils/nest_messages.py](utils/nest_messages.py)
- [views/fuzzer.ui](views/fuzzer.ui)

</details>



This document covers the internal architecture of pbtk, including its plugin system, data processing pipeline, and core infrastructure components. It explains how the various subsystems work together to extract, process, and utilize protobuf definitions.

For information about using the plugin system to add new extractors or transports, see the Plugin System section below. For details about the user-facing GUI workflow, see [GUI Workflow](#2.1). For information about the specific extraction methods, see [Extraction Methods](#3).

## Core Architecture Overview

The pbtk system is built around a plugin-based architecture with centralized data processing and external tool integration:

```mermaid
graph TB
    subgraph "Plugin Registration Layer"
        REG["@register_extractor<br/>@register_transport<br/>Decorator System"]
        EXT_DICT["extractors OrderedDict<br/>transports OrderedDict"]
    end
    
    subgraph "Core Processing Infrastructure"
        COMMON["utils/common.py<br/>BASE_PATH management<br/>assert_installed()<br/>load_proto_msgs()"]
        NEST["utils/nest_messages.py<br/>nest_and_print_to_files()<br/>merge_and_rename()"]
        DESC["utils/descpb_to_proto.py<br/>descpb_to_proto()<br/>FileDescriptor → .proto"]
    end
    
    subgraph "External Tool Integration"
        PROTOC["protoc compiler<br/>utils/external/protoc"]
        DEX2JAR["dex2jar converter<br/>utils/external/dex2jar"]
        JAD["JAD decompiler<br/>utils/external/jad"]
    end
    
    subgraph "Data Storage System"
        PROTOS["~/.pbtk/protos/<br/>Extracted .proto files"]
        ENDPOINTS["~/.pbtk/endpoints/<br/>JSON endpoint configs"]
        TEMP["TemporaryDirectory<br/>protoc compilation"]
    end
    
    subgraph "GUI Framework"
        FUZZER["views/fuzzer.ui<br/>QTreeWidget pbTree<br/>QTabWidget tabs"]
        MYFRAME["MyFrame custom widget<br/>Interactive visualization"]
    end
    
    REG --> EXT_DICT
    EXT_DICT --> COMMON
    COMMON --> NEST
    NEST --> DESC
    
    COMMON --> PROTOC
    COMMON --> DEX2JAR  
    COMMON --> JAD
    
    COMMON --> PROTOS
    COMMON --> ENDPOINTS
    COMMON --> TEMP
    
    FUZZER --> COMMON
    MYFRAME --> FUZZER
    
    PROTOC --> TEMP
    TEMP --> COMMON
```

**Sources:** [utils/common.py:1-264](), [utils/nest_messages.py:1-262](), [utils/descpb_to_proto.py:1-242](), [views/fuzzer.ui:1-287]()

## Plugin Registration System

The plugin system uses Python decorators to register extractors and transports into centralized dictionaries. This allows for modular extension of pbtk's capabilities:

```mermaid
graph LR
    subgraph "Plugin Decorator Implementation"
        REG_EXT["register_extractor(**kwargs)<br/>def register_extractor_decorate(func)"]
        REG_TRANS["register_transport(**kwargs)<br/>def register_transport_decorate(func)"]
    end
    
    subgraph "Plugin Storage"
        EXT_DICT["extractors = OrderedDict()<br/>extractors[name] = {'func': func, **kwargs}"]
        TRANS_DICT["transports = OrderedDict()<br/>transports[name] = {'func': func, **kwargs}"]
    end
    
    subgraph "Plugin Metadata"
        EXT_META["name, desc, pick_url<br/>depends (for assert_installed)"]
        TRANS_META["name, desc, ui_tab<br/>ui_data_form, enforce_int_parameter"]
    end
    
    REG_EXT --> EXT_DICT
    REG_TRANS --> TRANS_DICT
    EXT_META --> EXT_DICT
    TRANS_META --> TRANS_DICT
    
    subgraph "Plugin Execution"
        MAIN["extractor_main(extractor)<br/>CLI entry point"]
        ASSERT["assert_installed(modules, binaries)<br/>Dependency checking"]
    end
    
    EXT_DICT --> MAIN
    EXT_DICT --> ASSERT
```

The `register_extractor` decorator accepts these parameters:
- `name`: Internal identifier for the extractor
- `desc`: Human-readable description for GUI display  
- `pick_url`: Boolean indicating if extractor accepts URLs vs files
- `depends`: Dictionary for `assert_installed()` dependency checking

The `register_transport` decorator accepts:
- `name`: Internal identifier for JSON data files
- `desc`: Description for GUI protocol selection
- `ui_tab`: Tab name in fuzzer GUI
- `ui_data_form`: Description of protocol data format
- `enforce_int_parameter`: Whether protocol data keys must be integers

**Sources:** [utils/common.py:47-72](), [utils/common.py:249-264]()

## Data Processing Pipeline

The data processing pipeline transforms raw extracted protobuf metadata into organized `.proto` files through a multi-stage process:

### Stage 1: Message Nesting and Organization

```mermaid
flowchart TD
    INPUT["Raw Message Objects<br/>msg_path_to_obj dict<br/>msg_to_referrers dict"]
    
    NEST_FUNC["nest_and_print_to_files()<br/>msg_path_to_obj, msg_to_referrers"]
    
    subgraph "Nesting Logic"
        MERGE["merge_and_rename()<br/>Single referrer in same package"]
        FIX_NAMING["fix_naming()<br/>Update references and imports"]
        ENUM_DEDUP["Enum field deduplication<br/>enumfield_to_enums dict"]
    end
    
    subgraph "File Organization"
        PATH_TO_FILE["path_to_file OrderedDict<br/>FileDescriptorProto objects"]
        PATH_TO_DEFINES["path_to_defines defaultdict<br/>Message definition tracking"]
    end
    
    OUTPUT["Generated .proto files<br/>With proper nesting and imports"]
    
    INPUT --> NEST_FUNC
    NEST_FUNC --> MERGE
    MERGE --> FIX_NAMING
    FIX_NAMING --> ENUM_DEDUP
    ENUM_DEDUP --> PATH_TO_FILE
    PATH_TO_FILE --> PATH_TO_DEFINES
    PATH_TO_DEFINES --> OUTPUT
```

**Sources:** [utils/nest_messages.py:21-178](), [utils/nest_messages.py:180-224](), [utils/nest_messages.py:230-260]()

### Stage 2: Proto File Generation

```mermaid
flowchart TD
    FDP["FileDescriptorProto<br/>Structured protobuf metadata"]
    
    DESCPB["descpb_to_proto(desc)<br/>Main conversion function"]
    
    subgraph "Conversion Components"
        SYNTAX["Syntax declaration<br/>proto2/proto3"]
        PACKAGE["Package declaration<br/>desc.package"]
        IMPORTS["Import statements<br/>desc.dependency"]
        PARSE_MSG["parse_msg(desc, scopes, syntax)<br/>Recursive message parsing"]
    end
    
    subgraph "Field Processing"
        FMT_FIELD["fmt_field(field, scopes, blocks, syntax)<br/>Field formatting"]
        FMT_VALUE["fmt_value(val, options, desc)<br/>Value formatting"]
        MIN_NAME["min_name(name, scopes)<br/>Optimal type name resolution"]
    end
    
    PROTO_OUTPUT["Generated .proto file content<br/>Human-readable format"]
    
    FDP --> DESCPB
    DESCPB --> SYNTAX
    DESCPB --> PACKAGE  
    DESCPB --> IMPORTS
    DESCPB --> PARSE_MSG
    
    PARSE_MSG --> FMT_FIELD
    FMT_FIELD --> FMT_VALUE
    FMT_FIELD --> MIN_NAME
    
    SYNTAX --> PROTO_OUTPUT
    PACKAGE --> PROTO_OUTPUT
    IMPORTS --> PROTO_OUTPUT
    FMT_FIELD --> PROTO_OUTPUT
```

**Sources:** [utils/descpb_to_proto.py:29-48](), [utils/descpb_to_proto.py:50-111](), [utils/descpb_to_proto.py:134-183]()

## External Tool Integration

pbtk integrates with several external tools through subprocess execution and path management:

| Tool | Purpose | Path Configuration | Usage |
|------|---------|-------------------|-------|
| `protoc` | Compile `.proto` files to Python classes | `utils/external/protoc/protoc` | `load_proto_msgs()` function |
| `dex2jar` | Convert DEX files to JAR format | `utils/external/dex2jar/d2j-dex2jar.sh` | Java extractor preprocessing |
| `jad` | Decompile Java bytecode to source | `utils/external/jad/jad` | Java extractor analysis |

### Tool Path Resolution

```mermaid
graph TD
    PLATFORM["platform detection<br/>win32, darwin, linux"]
    ARCH["architecture detection<br/>64bit vs 32bit"]
    
    subgraph "Path Construction"
        EXTERNAL["Path(dirname(realpath(__file__))) / 'external'"]
        PROTOC_PATH["protoc + platform suffix<br/>.exe for win32, _osx for darwin"]
        DEX2JAR_PATH["d2j-dex2jar + platform extension<br/>.bat for win32, .sh otherwise"]
        JAD_PATH["jad + platform suffix<br/>.exe for win32, _osx for darwin"]
    end
    
    subgraph "Tool Execution"
        SUBPROCESS["subprocess.run(args, stderr=PIPE)<br/>Error handling via returncode"]
        TEMPDIR["TemporaryDirectory<br/>Isolated compilation environment"]
    end
    
    PLATFORM --> PROTOC_PATH
    PLATFORM --> DEX2JAR_PATH
    PLATFORM --> JAD_PATH
    ARCH --> PROTOC_PATH
    
    EXTERNAL --> PROTOC_PATH
    EXTERNAL --> DEX2JAR_PATH
    EXTERNAL --> JAD_PATH
    
    PROTOC_PATH --> SUBPROCESS
    SUBPROCESS --> TEMPDIR
```

**Sources:** [utils/common.py:30-42](), [utils/common.py:170-199]()

## File System Organization

pbtk uses a structured directory layout for data storage with platform-specific base paths:

```mermaid
graph TD
    subgraph "Platform Detection"
        PLATFORM_CHECK["platform != 'win32'"]
        UNIX_PATH["Path(environ['HOME']) / '.pbtk'"]
        WIN_PATH["Path(environ['APPDATA']) / 'pbtk'"]
    end
    
    subgraph "Directory Structure"
        BASE_PATH["BASE_PATH<br/>Platform-specific root"]
        PROTOS_DIR["BASE_PATH / 'protos'<br/>Extracted .proto definitions"]
        ENDPOINTS_DIR["BASE_PATH / 'endpoints'<br/>JSON endpoint configurations"]
    end
    
    subgraph "Data Management Functions"
        INSERT_ENDPOINT["insert_endpoint(base_path, obj)<br/>Merge and store endpoint configs"]
        EXTRACTOR_SAVE["extractor_save(base_path, folder, outputs)<br/>Save extractor results"]
        MAKEDIRS["makedirs(exist_ok=True)<br/>Directory creation"]
    end
    
    PLATFORM_CHECK --> UNIX_PATH
    PLATFORM_CHECK --> WIN_PATH
    UNIX_PATH --> BASE_PATH
    WIN_PATH --> BASE_PATH
    
    BASE_PATH --> PROTOS_DIR
    BASE_PATH --> ENDPOINTS_DIR
    
    PROTOS_DIR --> EXTRACTOR_SAVE
    ENDPOINTS_DIR --> INSERT_ENDPOINT
    MAKEDIRS --> PROTOS_DIR
    MAKEDIRS --> ENDPOINTS_DIR
```

### Endpoint Storage Format

Endpoints are stored as JSON files organized by hostname, with automatic merging of duplicate endpoints and data samples:

```mermaid
graph LR
    URL["endpoint URL<br/>urlparse(url).hostname"]
    
    subgraph "File Organization"
        HOSTNAME_JSON["hostname.json<br/>OrderedDict structure"]
        MERGE_LOGIC["Merge logic<br/>Same URL + pb_param"]
        SAMPLE_MERGE["Sample deduplication<br/>Protobuf-URL simplification"]
    end
    
    subgraph "JSON Structure"
        REQUEST["request object<br/>url, transport, pb_param, samples"]
        RESPONSE["response object<br/>Optional response data"]
        PROTO_META["proto_path, proto_msg<br/>Generated from .proto filename"]
    end
    
    URL --> HOSTNAME_JSON
    HOSTNAME_JSON --> MERGE_LOGIC
    MERGE_LOGIC --> SAMPLE_MERGE
    SAMPLE_MERGE --> REQUEST
    REQUEST --> RESPONSE
    REQUEST --> PROTO_META
```

**Sources:** [utils/common.py:21-28](), [utils/common.py:97-147](), [utils/common.py:212-245]()

## Protobuf Compilation System

The protobuf compilation system converts `.proto` files into Python classes for runtime use:

```mermaid
flowchart TD
    PROTO_PATH["proto_path<br/>Input .proto file"]
    
    subgraph "Import Resolution"
        PROTO_DIR["Path(proto_path).parent"]
        TO_IMPORT["to_import list<br/>Recursive import discovery"]
        IMPORT_REGEX["findall('import(?:\\s*weak|public)?\\s*\"(.+?)\"\\s*;')"]
    end
    
    subgraph "Protoc Execution"
        PROTOC_ARGS["[protoc, --proto_path, --python_out, proto_files]"]
        TEMPDIR["TemporaryDirectory<br/>Isolated compilation"]
        MODULE_IMPORT["import_module(module_name)<br/>Dynamic Python import"]
    end
    
    subgraph "Message Iteration"
        ITERATE_PROTO["iterate_proto_msg(module, base)<br/>Recursive class discovery"]
        GETMEMBERS["getmembers(module)<br/>isclass(cls) and issubclass(cls, Message)"]
        YIELD_MSGS["yield base + name, cls<br/>Fully qualified name mapping"]
    end
    
    PROTO_PATH --> PROTO_DIR
    PROTO_DIR --> TO_IMPORT
    TO_IMPORT --> IMPORT_REGEX
    IMPORT_REGEX --> PROTOC_ARGS
    
    PROTOC_ARGS --> TEMPDIR
    TEMPDIR --> MODULE_IMPORT
    MODULE_IMPORT --> ITERATE_PROTO
    
    ITERATE_PROTO --> GETMEMBERS
    GETMEMBERS --> YIELD_MSGS
```

The system also supports source info extraction for debugging:

```mermaid
graph LR
    RET_SOURCE_INFO["ret_source_info=True"]
    
    subgraph "Source Info Mode"
        INCLUDE_FLAGS["--include_source_info<br/>--include_imports<br/>-o desc_info"]
        FILE_DESC_SET["FileDescriptorSet.FromString(fd.read())<br/>Binary descriptor format"]
        YIELD_DESC["yield FileDescriptorSet, arg_proto_path"]
    end
    
    RET_SOURCE_INFO --> INCLUDE_FLAGS
    INCLUDE_FLAGS --> FILE_DESC_SET
    FILE_DESC_SET --> YIELD_DESC
```

**Sources:** [utils/common.py:150-209](), [utils/common.py:204-208]()

---

