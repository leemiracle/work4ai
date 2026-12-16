# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The JNI Helper toolkit is a comprehensive solution for automating the analysis of Java Native Interface (JNI) functions in Android applications. This system extracts JNI method signatures from Android APK files and applies them to multiple reverse engineering platforms, significantly improving the readability and analysis of native code components.

The toolkit addresses the common challenge faced by reverse engineers when analyzing Android applications that use native libraries: manually identifying and typing JNI function signatures. By automating this process, the system transforms cryptic function names like `Java_com_example_MainActivity_nativeMethod` into properly typed functions with meaningful parameter information.

For information about the core extraction functionality, see [Core Extraction Tool](#2). For details about individual reverse engineering tool integrations, see [Reverse Engineering Tool Plugins](#3). For setup and installation guidance, see [Setup and Configuration](#5).

## System Architecture

The JNI Helper system follows a two-phase architecture: extraction and application. The extraction phase analyzes Android APK files to identify JNI method signatures, while the application phase applies these signatures to various reverse engineering tools through specialized plugins.

### Core Component Architecture

```mermaid
graph TB
    APK["Android APK Files"] --> EXTRACT["extract_jni.py"]
    EXTRACT --> JSON["signature.json"]
    
    subgraph "Reverse Engineering Tools"
        GHIDRA_PLUGIN["ghidra/jni_helper.py"]
        IDA_PLUGIN["ida/jni_helper.py"] 
        BINJA_PLUGIN["binary_ninja/jni_helper.py"]
        R2_PLUGIN["r2/jni_helper.py"]
    end
    
    JSON --> GHIDRA_PLUGIN
    JSON --> IDA_PLUGIN
    JSON --> BINJA_PLUGIN
    JSON --> R2_PLUGIN
    
    subgraph "Development Infrastructure"
        DEMO["demo_apk/"]
        CI["GitHub Actions Workflow"]
        REQUIREMENTS["requirements.txt"]
    end
    
    DEMO --> CI
    CI --> EXTRACT
    EXTRACT --> REQUIREMENTS
    
    subgraph "Type Definitions"
        JNI_HEADERS["Headers/"]
        IDA_JNI_H["ida/jni.h"]
        BINJA_JNI_H["binary_ninja/jni.h"]
    end
    
    JNI_HEADERS --> IDA_JNI_H
    JNI_HEADERS --> BINJA_JNI_H
    IDA_JNI_H --> IDA_PLUGIN
    BINJA_JNI_H --> BINJA_PLUGIN
```

Sources: [README.md:1-111]()

### Data Flow and Processing Pipeline

```mermaid
flowchart LR
    subgraph "APK Analysis"
        APK_INPUT["APK File Input"] --> DEX_EXTRACT["DEX Bytecode Analysis"]
        APK_INPUT --> SO_EXTRACT["Native Library Extraction"]
        DEX_EXTRACT --> JAVA_METHODS["Java Native Method Discovery"]
        SO_EXTRACT --> SYM_EXTRACT["Native Symbol Extraction"]
    end
    
    subgraph "Signature Generation"
        JAVA_METHODS --> SIG_GEN["JNI Signature Generation"]
        SYM_EXTRACT --> SIG_GEN
        SIG_GEN --> JSON_OUTPUT["signature.json"]
    end
    
    subgraph "Tool Application"
        JSON_OUTPUT --> PLUGIN_PROC["Plugin Processing"]
        PLUGIN_PROC --> TYPE_APP["Function Type Application"]
        PLUGIN_PROC --> SYM_ENH["Symbol Enhancement"]
        TYPE_APP --> ENHANCED["Enhanced RE Analysis"]
        SYM_ENH --> ENHANCED
    end
    
    subgraph "Supported Platforms"
        ENHANCED --> GHIDRA_OUT["Ghidra Analysis"]
        ENHANCED --> IDA_OUT["IDA Pro Analysis"]
        ENHANCED --> BINJA_OUT["Binary Ninja Analysis"]
        ENHANCED --> R2_OUT["Radare2 Analysis"]
    end
```

Sources: [README.md:10-37]()

## Key Components

### Core Extraction Tool

The `extract_jni.py` script serves as the central component of the system. It analyzes Android APK files using the `androguard` library to extract DEX bytecode and native libraries, then correlates Java native method declarations with their corresponding native implementations to generate comprehensive JNI signatures.

The tool supports parallel processing through multiprocessing capabilities and outputs structured JSON data that serves as the universal interface for all reverse engineering tool plugins.

### Signature Format

The system generates `signature.json` files containing structured JNI method information. This standardized format includes method names, parameter types, return types, and mapping information that enables consistent application across different reverse engineering platforms.

### Plugin Ecosystem

The toolkit includes plugins for four major reverse engineering platforms:

| Tool | Plugin File | Capabilities |
|------|-------------|--------------|
| Ghidra | `ghidra/jni_helper.py` | C source parsing and function signature application |
| IDA Pro | `ida/jni_helper.py` | C header parsing and type information application |
| Binary Ninja | `binary_ninja/jni_helper.py` | TypeParser integration and function type updates |
| Radare2 | `r2/jni_helper.py` | r2pipe interface and command generation |

### Development Infrastructure

The system includes comprehensive development and testing infrastructure:

- **Demo Application**: A complete Android project in `demo_apk/` with both Java and native components for testing
- **CI/CD Pipeline**: GitHub Actions workflow that automatically builds the demo APK and validates the extraction process
- **Dependencies Management**: Python requirements specification and JNI header files for cross-platform compatibility

## Workflow Overview

```mermaid
sequenceDiagram
    participant USER as "Reverse Engineer"
    participant EXTRACT as "extract_jni.py"
    participant JSON as "signature.json"
    participant PLUGIN as "RE Tool Plugin"
    participant TOOL as "Reverse Engineering Tool"
    
    USER->>EXTRACT: "Provide APK file"
    EXTRACT->>EXTRACT: "Analyze DEX bytecode"
    EXTRACT->>EXTRACT: "Extract native libraries"
    EXTRACT->>EXTRACT: "Generate JNI signatures"
    EXTRACT->>JSON: "Write structured signatures"
    JSON-->>USER: "Signature file ready"
    
    USER->>PLUGIN: "Load signature.json"
    PLUGIN->>JSON: "Parse signature data"
    PLUGIN->>TOOL: "Apply function types"
    PLUGIN->>TOOL: "Enhance symbol names"
    TOOL-->>USER: "Improved analysis interface"
```

Sources: [README.md:8-11](), [README.md:22-37]()

## System Benefits

The JNI Helper toolkit provides several key advantages for reverse engineers:

- **Automation**: Eliminates manual identification and typing of JNI functions
- **Multi-Platform Support**: Consistent signature application across four major reverse engineering tools
- **Accuracy**: Automated correlation between Java declarations and native implementations
- **Scalability**: Parallel processing support for large APK files
- **Maintainability**: Standardized JSON interface enables easy extension to additional tools

The system transforms the traditionally time-intensive process of JNI function analysis into an automated workflow, allowing reverse engineers to focus on higher-level analysis rather than manual signature identification.

Sources: [README.md:6](), [README.md:45-66](), [README.md:82-86]()

---

# Page: Core Extraction Tool

# Core Extraction Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extract_jni.py](extract_jni.py)

</details>



## Purpose and Scope

The Core Extraction Tool is the central component of the JNI Helper toolkit, implemented in `extract_jni.py`. This tool analyzes Android APK files to automatically extract JNI (Java Native Interface) method signatures and native function symbols, generating standardized output consumed by reverse engineering tool plugins.

The tool processes both Java bytecode (DEX files) and native libraries (SO files) within APK packages, producing a comprehensive mapping between Java native method declarations and their corresponding C/C++ function signatures. For information about applying these signatures to specific reverse engineering tools, see [Reverse Engineering Tool Plugins](#3).

## Architecture Overview

The extraction tool follows a multi-stage processing pipeline that separates APK analysis from signature generation:

```mermaid
graph TD
    APK["APK Input File"] --> EXTRACT["extract_dex_files()"]
    APK --> SOEXTRACT["extract_so_files()"]
    
    EXTRACT --> DEX1["classes.dex"]
    EXTRACT --> DEX2["classes2.dex"] 
    EXTRACT --> DEXN["classes{n}.dex"]
    
    SOEXTRACT --> SO1["lib/arm64-v8a/*.so"]
    SOEXTRACT --> SO2["Native Libraries"]
    
    DEX1 --> POOL["Multiprocessing Pool"]
    DEX2 --> POOL
    DEXN --> POOL
    
    POOL --> PROC1["parse_dex_proc()"]
    POOL --> PROC2["parse_dex_proc()"]
    POOL --> PROCN["parse_dex_proc()"]
    
    PROC1 --> JNIMETHOD["JNIMethod Objects"]
    PROC2 --> JNIMETHOD
    PROCN --> JNIMETHOD
    
    SO1 --> ELFPARSE["get_exported_functions()"]
    SO2 --> ELFPARSE
    
    ELFPARSE --> SYMBOLS["Native Symbols"]
    JNIMETHOD --> MERGE["Signature Assembly"]
    SYMBOLS --> MERGE
    
    MERGE --> OUTPUT["signature.json"]
```

*Core extraction pipeline showing parallel DEX processing and SO symbol extraction*

Sources: [extract_jni.py:185-192](), [extract_jni.py:213-220](), [extract_jni.py:256-313]()

## Core Data Structures

### JNIMethod Class

The `JNIMethod` class represents a single JNI method binding, encapsulating the mapping between Java method declarations and native C function signatures:

| Property | Description | Example |
|----------|-------------|---------|
| `jclass` | Fully qualified Java class name | `com.evilpan.demo.MainActivity` |
| `name` | Java method name | `nativeTest` |
| `descriptor` | Smali method descriptor | `(Ljava/lang/String;)I` |
| `native_name` | Mangled C function name | `Java_com_evilpan_demo_MainActivity_nativeTest` |
| `native_args` | C function parameters with types | `[("JNIEnv *", "env"), ("jobject", "thiz"), ("jstring", "a1")]` |
| `native_ret` | C return type | `jint` |

The class implements JNI name mangling according to Oracle's specification, handling Unicode characters and method overloading through the `escape()` function and `overload` detection logic.

Sources: [extract_jni.py:92-167](), [extract_jni.py:83-90](), [extract_jni.py:169-182]()

### File Representation

The tool uses namedtuples for efficient file data handling:

```mermaid
classDiagram
    class DexFile {
        +string name
        +bytes data
    }
    
    class SoFile {
        +string name  
        +bytes data
    }
    
    class JNIMethod {
        +string jclass
        +string name
        +string descriptor
        +List~string~ args
        +string ret
        +bool static
        +bool overload
        +native_name property
        +native_args property
        +native_ret property
        +as_json property
    }
    
    DexFile --> JNIMethod : "parse_dex_proc()"
    SoFile --> "Native Symbols" : "get_exported_functions()"
```

*Core data structures and their relationships*

Sources: [extract_jni.py:27-28](), [extract_jni.py:92-167]()

## Processing Pipeline

### DEX File Analysis

The DEX processing pipeline uses multiprocessing to handle large APK files efficiently:

```mermaid
sequenceDiagram
    participant Main as "parse_apk()"
    participant Pool as "multiprocessing.Pool"
    participant Worker as "parse_dex_proc()"
    participant Parser as "parse_class_def()"
    
    Main->>Main: "extract_dex_files(apk)"
    Main->>Pool: "pool.imap(parse_dex_proc, dexes)"
    
    loop For each DEX file
        Pool->>Worker: "DexFile(name, data)"
        Worker->>Worker: "dx.DEX(dex.data)"
        Worker->>Worker: "d.get_classes()"
        
        loop For each class
            Worker->>Parser: "parse_class_def(cdef)"
            Parser->>Parser: "JNIMethod.from_method(em)"
            Parser-->>Worker: "List[JNIMethod]"
        end
        
        Worker-->>Pool: "dex, count, dexInfo"
    end
    
    Pool-->>Main: "Aggregated results"
```

*DEX processing workflow with multiprocessing*

The `parse_dex_proc()` function operates in isolated processes to avoid memory issues with large DEX files. Each worker suppresses androguard logging through `supress_andro_log()` to maintain clean output.

Sources: [extract_jni.py:232-253](), [extract_jni.py:276-296](), [extract_jni.py:315-319]()

### Native Library Analysis

SO file processing extracts exported function symbols using the `elftools` library:

```mermaid
graph LR
    SO["SO File"] --> ELF["ELFFile(BytesIO)"]
    ELF --> SECTIONS["Symbol Table Sections"]
    SECTIONS --> SYMBOLS["iter_symbols()"]
    SYMBOLS --> FILTER["STT_FUNC && !SHN_UNDEF"]
    FILTER --> JNI_FILTER["startswith('Java_') || in JNI_COMMON"]
    JNI_FILTER --> OUTPUT["Symbol Map"]
```

*Native symbol extraction from SO files*

The `get_exported_functions()` function filters for function symbols that are defined (not `SHN_UNDEF`) and match JNI naming conventions or common JNI functions like `JNI_OnLoad`.

Sources: [extract_jni.py:194-210](), [extract_jni.py:222-229](), [extract_jni.py:30-42]()

### Type System Mapping

The `get_type()` function implements the mapping between Java type descriptors and JNI C types:

| Java Descriptor | JNI C Type | Notes |
|-----------------|------------|-------|
| `I` | `jint` | Primitive integer |
| `Ljava/lang/String;` | `jstring` | Special string handling |
| `[I` | `jintArray` | Primitive array |
| `[Ljava/lang/Object;` | `jobjectArray` | Object array |
| `Lcom/example/Foo;` | `jobject` | Generic object reference |

Sources: [extract_jni.py:45-69]()

## Output Format

The tool generates a JSON structure with two main sections:

### DEX Information Structure

```json
{
  "dexInfo": {
    "__COMMON__": [
      {
        "mangle": "JNI_OnLoad",
        "ret": "jint",
        "args": ["JavaVM * vm", "void * reserved"]
      }
    ],
    "com.example.MainActivity": [
      {
        "mangle": "Java_com_example_MainActivity_nativeMethod",
        "ret": "jint",
        "args": ["JNIEnv * env", "jobject thiz", "jstring a1"],
        "name": "nativeMethod",
        "sig": "(Ljava/lang/String;)I"
      }
    ]
  },
  "soInfo": {
    "lib/arm64-v8a/native-lib.so": {
      "Java_com_example_MainActivity_nativeMethod": 4096,
      "JNI_OnLoad": 8192
    }
  }
}
```

The `dexInfo` section contains method signatures organized by Java class, while `soInfo` maps native function names to their memory addresses within specific SO files.

Sources: [extract_jni.py:274-275](), [extract_jni.py:307-312](), [extract_jni.py:153-160]()

## Command-Line Interface

The tool provides a command-line interface with the following options:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `apk` | positional | required | Path to APK file |
| `-j, --workers` | int | `cpu_count()` | Number of parallel worker processes |
| `-o, --outfile` | string | stdout | Output file for JSON results |

Example usage:
```bash
python3 extract_jni.py app.apk -j 8 -o signatures.json
```

The tool automatically detects the number of CPU cores and uses them for parallel processing by default.

Sources: [extract_jni.py:321-339]()

## Performance Considerations

### Multiprocessing Architecture

The tool uses Python's `multiprocessing.Pool` with `imap()` for memory-efficient streaming processing of large DEX files. Each worker process operates independently to avoid GIL limitations and memory sharing issues.

### Progress Monitoring

Rich progress bars provide real-time feedback during processing:

```mermaid
graph LR
    PROGRESS["Rich Progress"] --> BAR["BarColumn"]
    PROGRESS --> PERCENT["Percentage"]  
    PROGRESS --> TIME["TimeRemaining"]
    PROGRESS --> ELAPSED["TimeElapsed"]
    
    BAR --> STYLE_COMPLETE["bar.complete"]
    BAR --> STYLE_FINISHED["bar.finished"] 
    BAR --> STYLE_PULSE["bar.pulse"]
```

*Progress reporting components*

The progress tracking uses byte-level granularity based on DEX file sizes for accurate completion estimates.

### Memory Management

- DEX files are processed as byte streams without full loading into memory
- Worker processes are isolated to prevent memory leaks
- ELF parsing uses `BytesIO` wrappers for efficient binary data handling

Sources: [extract_jni.py:262-273](), [extract_jni.py:276-296](), [extract_jni.py:194-210]()

---

# Page: Reverse Engineering Tool Plugins

# Reverse Engineering Tool Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja/README.md](binary_ninja/README.md)
- [binary_ninja/jni_helper.py](binary_ninja/jni_helper.py)
- [ida/README.md](ida/README.md)
- [ida/jni_helper.py](ida/jni_helper.py)
- [ida/jni_helper3.py](ida/jni_helper3.py)

</details>



This document covers the plugin ecosystem that applies extracted JNI signatures to various reverse engineering platforms. The plugins consume standardized `signature.json` files generated by the core extraction tool and enhance analysis capabilities across multiple reverse engineering environments.

For information about the core JNI signature extraction process, see [Core Extraction Tool](#2). For detailed documentation of individual plugins, see [IDA Pro Plugin](#3.1), [Binary Ninja Plugin](#3.2), [Ghidra Plugin](#3.3), and [Radare2 Plugin](#3.4).

## Plugin Architecture Overview

The JNI Helper toolkit implements a unified plugin architecture that provides consistent functionality across different reverse engineering platforms. Each plugin follows the same basic workflow while adapting to platform-specific APIs and conventions.

```mermaid
graph TB
    subgraph "Universal Interface"
        JSON["signature.json<br/>Standardized JNI Signatures"]
        HEADERS["jni.h<br/>JNI Type Definitions"]
    end
    
    subgraph "Plugin Implementations"
        IDA_PLUGIN["JNIHelperPlugin<br/>ida/jni_helper3.py"]
        BINJA_PLUGIN["JNIHelper<br/>binary_ninja/jni_helper.py"]
        GHIDRA_PLUGIN["jni_helper.py<br/>ghidra/"]
        R2_PLUGIN["jni_helper.py<br/>radare2/"]
    end
    
    subgraph "Platform Integration"
        IDA_API["IDA Pro API<br/>idaapi, idc, idautils"]
        BINJA_API["Binary Ninja API<br/>BinaryView, TypeParser"]
        GHIDRA_API["Ghidra Scripting<br/>currentProgram"]
        R2_API["Radare2 r2pipe<br/>Command Interface"]
    end
    
    subgraph "Enhanced Analysis"
        FUNCTIONS["Function Signatures<br/>Applied"]
        TYPES["JNI Types<br/>Defined"]
        SYMBOLS["Symbol Names<br/>Enhanced"]
    end
    
    JSON --> IDA_PLUGIN
    JSON --> BINJA_PLUGIN
    JSON --> GHIDRA_PLUGIN
    JSON --> R2_PLUGIN
    
    HEADERS --> IDA_PLUGIN
    HEADERS --> BINJA_PLUGIN
    HEADERS --> GHIDRA_PLUGIN
    HEADERS --> R2_PLUGIN
    
    IDA_PLUGIN --> IDA_API
    BINJA_PLUGIN --> BINJA_API
    GHIDRA_PLUGIN --> GHIDRA_API
    R2_PLUGIN --> R2_API
    
    IDA_API --> FUNCTIONS
    BINJA_API --> TYPES
    GHIDRA_API --> SYMBOLS
    R2_API --> FUNCTIONS
```

Sources: [binary_ninja/jni_helper.py:17-135](), [ida/jni_helper3.py:85-103](), [ida/jni_helper.py:85-112]()

## Common Interface and Data Flow

All plugins share a common data processing workflow that transforms the JSON signature data into platform-specific function type information. The process involves loading JNI headers, parsing signature data, and applying type information to identified functions.

```mermaid
sequenceDiagram
    participant User as "Reverse Engineer"
    participant Plugin as "RE Tool Plugin"
    participant JSON as "signature.json"
    participant Headers as "jni.h"
    participant Platform as "RE Platform API"
    participant Binary as "Target Binary"
    
    User->>Plugin: "Execute Plugin"
    Plugin->>Headers: "Load JNI Types"
    Headers-->>Plugin: "Type Definitions"
    Plugin->>Platform: "Define User Types"
    Plugin->>User: "Request signature.json"
    User-->>Plugin: "Select JSON File"
    Plugin->>JSON: "Parse Signatures"
    JSON-->>Plugin: "Method Metadata"
    
    loop "For Each JNI Function"
        Plugin->>Binary: "Find Function by Name"
        Binary-->>Plugin: "Function Address"
        Plugin->>Platform: "Apply Type Signature"
        Platform->>Binary: "Update Function Type"
    end
    
    Plugin->>User: "Report Results"
```

Sources: [binary_ninja/jni_helper.py:98-131](), [ida/jni_helper3.py:59-83]()

## Core Plugin Components

### Signature Loading and Parsing

Each plugin implements signature loading functionality that reads the `signature.json` file and extracts method metadata. The common structure includes class names, method signatures, return types, and mangled function names.

| Component | IDA Implementation | Binary Ninja Implementation |
|-----------|-------------------|----------------------------|
| File Selection | `ida_kernwin.ask_file()` | `get_form_input([OpenFileNameField()])` |
| JSON Parsing | Standard `json.load()` | Standard `json.load()` |
| Data Structure | `Dict[str, Tuple[str, str]]` | `Dict[str, FunctionType]` |
| Method Iteration | `data["dexInfo"].items()` | `meta["dexInfo"].items()` |

Sources: [ida/jni_helper3.py:20-33](), [binary_ninja/jni_helper.py:98-131]()

### JNI Header Integration

All plugins require JNI header files to properly define JNI types and function signatures. The integration approach varies by platform but follows similar patterns.

```mermaid
graph LR
    subgraph "Header Processing"
        JNI_H["jni.h<br/>Header File"]
        PARSE["Type Parser<br/>Platform Specific"]
        TYPES["Type Database<br/>Updated"]
    end
    
    subgraph "IDA Integration"
        IDA_PARSE["idc.parse_decl()"]
        IDA_APPLY["idc.apply_type()"]
    end
    
    subgraph "Binary Ninja Integration"
        BN_PARSE["TypeParser.parse_types_from_source()"]
        BN_APPLY["bv.define_user_type()"]
    end
    
    JNI_H --> IDA_PARSE
    JNI_H --> BN_PARSE
    
    IDA_PARSE --> IDA_APPLY
    BN_PARSE --> BN_APPLY
    
    IDA_APPLY --> TYPES
    BN_APPLY --> TYPES
```

Sources: [ida/jni_helper3.py:43-46](), [binary_ninja/jni_helper.py:55-76]()

### Function Identification and Enhancement

The plugins identify JNI functions using consistent naming patterns and apply enhanced type information to improve analysis quality.

#### Function Matching Patterns

All plugins target functions with these naming conventions:
- `Java_*` - Standard JNI method implementations
- `JNI_OnLoad` - Library initialization function  
- `JNI_OnUnload` - Library cleanup function
- `_JNIEnv::*` - C++ JNI interface methods (Binary Ninja specific)

#### Binary Ninja Advanced Features

The Binary Ninja plugin includes additional functionality for C++ JNI interface methods:

```python
# C++ symbol fixing logic
for fn in self.bv.functions:
    name = fn.symbol.short_name
    if name.startswith("_JNIEnv::"):
        vtype = self.sigmap.get(fn.symbol.short_name)
        if vtype is not None:
            fn.type = vtype
```

Sources: [binary_ninja/jni_helper.py:32-54](), [ida/jni_helper3.py:68-76]()

## Plugin Installation and Execution Models

### IDA Pro Plugin System

The IDA plugins implement the standard `idaapi.plugin_t` interface with these key components:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `wanted_name` | "JNI Helper" | Plugin menu display name |
| `wanted_hotkey` | "Ctrl-Alt-j" | Keyboard shortcut |
| `comment` | "Import JSON Signature file" | Brief description |
| `flags` | 0 | Plugin behavior flags |

The plugin lifecycle includes `init()`, `run()`, and `term()` methods following IDA's plugin architecture.

Sources: [ida/jni_helper3.py:85-103](), [ida/jni_helper.py:85-112]()

### Binary Ninja Script Execution

The Binary Ninja implementation uses a direct script execution model rather than a formal plugin interface. The `JNIHelper` class is instantiated and executed immediately:

```python
jh = JNIHelper(bv)
jh.start()
```

The script integrates with Binary Ninja's UI through `get_form_input()` for file selection and uses the platform's type system for signature application.

Sources: [binary_ninja/jni_helper.py:133-135]()

## Error Handling and Validation

The plugins implement comprehensive error handling for common failure scenarios:

### File Access and Parsing Errors
- Missing `jni.h` header files with fallback file selection dialogs
- JSON parsing failures with error reporting  
- Invalid function declarations with silent failure modes

### Function Application Failures
- Functions not found in target binary (logged but non-fatal)
- Type parsing errors with detailed error messages
- Platform API call failures with status reporting

The plugins provide detailed logging output to help users track the signature application process and identify any issues.

Sources: [binary_ninja/jni_helper.py:14-15](), [ida/jni_helper3.py:16-17]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/README.md](ida/README.md)
- [ida/jni_helper.py](ida/jni_helper.py)
- [ida/jni_helper3.py](ida/jni_helper3.py)

</details>



This document covers the IDA Pro plugin component of the JNI Helper toolkit, which applies extracted JNI function signatures to IDA Pro for enhanced reverse engineering analysis of Android native libraries.

The plugin automatically identifies JNI functions in loaded native libraries and applies proper type information and function signatures based on data from the signature JSON file generated by the core extraction tool. For information about generating the signature JSON file, see [Core Extraction Tool](#2). For other reverse engineering tool plugins, see [Reverse Engineering Tool Plugins](#3).

## Plugin Architecture

The IDA Pro plugin consists of two versions to accommodate different IDA Pro releases and their API changes:

```mermaid
graph TB
    subgraph "IDA Pro Plugin Versions"
        V1["jni_helper.py<br/>IDA Pro < 7.4"]
        V2["jni_helper3.py<br/>IDA Pro 7.4+"]
    end
    
    subgraph "Core Components"
        PLUGIN["JNIHelperPlugin<br/>Main Plugin Class"]
        LOADER["load_methods()<br/>JSON Parser"]
        APPLIER["apply_signature()<br/>Type Applicator"]
        CHECKER["is_jni_header_loaded()<br/>Header Validator"]
    end
    
    subgraph "IDA Pro API"
        API_OLD["idc.AskFile()<br/>idc.GetFunctionName()"]
        API_NEW["ida_kernwin.ask_file()<br/>idc.get_func_name()"]
    end
    
    subgraph "Input Sources"
        JSON["signature.json<br/>JNI Signatures"]
        HEADER["jni.h<br/>JNI Type Definitions"]
    end
    
    V1 --> API_OLD
    V2 --> API_NEW
    V1 --> PLUGIN
    V2 --> PLUGIN
    
    PLUGIN --> LOADER
    PLUGIN --> APPLIER
    PLUGIN --> CHECKER
    
    LOADER --> JSON
    CHECKER --> HEADER
    APPLIER --> HEADER
```

**Plugin Version Compatibility**

| IDA Pro Version | Plugin File | API Changes |
|-----------------|-------------|-------------|
| < 7.4 | `jni_helper.py` | Uses `idc.AskFile()`, `idc.GetFunctionName()` |
| 7.4+ | `jni_helper3.py` | Uses `ida_kernwin.ask_file()`, `idc.get_func_name()` |

Sources: [ida/jni_helper.py:1-113](), [ida/jni_helper3.py:1-107](), [ida/README.md:26]()

## Plugin Class Structure

The plugin implements the standard IDA Pro plugin interface through the `JNIHelperPlugin` class:

```mermaid
classDiagram
    class JNIHelperPlugin {
        +flags: int
        +comment: str
        +help: str
        +wanted_name: str
        +wanted_hotkey: str
        +init() PLUGIN_OK
        +run(arg) void
        +term() void
    }
    
    class PluginMethods {
        +load_methods() dict
        +is_jni_header_loaded() bool
        +load_jni_header() void
        +apply_signature(ea, sig) void
        +main() void
        +log(fmt, args) void
    }
    
    JNIHelperPlugin --> PluginMethods : uses
```

**Plugin Properties**

| Property | Value | Purpose |
|----------|-------|---------|
| `wanted_name` | "JNI Helper" | Plugin menu display name |
| `wanted_hotkey` | "Ctrl-Alt-j" | Keyboard shortcut |
| `comment` | "Import JSON Signature file" | Plugin description |
| `help` | "Apply JSON Signature to JNI functions" | Help text |

Sources: [ida/jni_helper3.py:85-93](), [ida/jni_helper.py:85-93]()

## Installation and Setup

### Installation Locations

The plugin file must be copied to one of IDA Pro's plugin directories:

```mermaid
graph LR
    subgraph "Installation Paths"
        USER["User Plugin Directory<br/>get_user_idadir()/plugins"]
        SYSTEM_MAC["macOS System<br/>$IDA_HOME/ida.app/Contents/MacOS/plugins"]
        SYSTEM_WIN["Windows System<br/>%IDA_HOME%/plugins"]
    end
    
    subgraph "Plugin Files"
        OLD["jni_helper.py<br/>IDA < 7.4"]
        NEW["jni_helper3.py<br/>IDA 7.4+"]
    end
    
    OLD --> USER
    OLD --> SYSTEM_MAC
    OLD --> SYSTEM_WIN
    NEW --> USER
    NEW --> SYSTEM_MAC
    NEW --> SYSTEM_WIN
```

### Plugin Activation

The plugin can be activated through multiple methods:

| Method | Action |
|--------|--------|
| Menu | Edit → Plugins → JNI Helper |
| Hotkey | Ctrl-Alt-j |
| Script | Alt-F7 (run as script) |

Sources: [ida/README.md:5-26]()

## Usage Workflow

### Signature Application Process

The plugin follows a systematic workflow to apply JNI signatures:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "JNIHelperPlugin"
    participant IDA as "IDA Pro API"
    participant JSON as "signature.json"
    participant Header as "jni.h"
    
    User->>Plugin: Activate (Ctrl-Alt-j)
    Plugin->>Plugin: is_jni_header_loaded()
    
    alt JNI Header Not Loaded
        Plugin->>User: Ask for jni.h file
        User->>Plugin: Select jni.h
        Plugin->>IDA: idc_parse_types(jni_h)
    end
    
    Plugin->>User: Ask for signature.json
    User->>Plugin: Select JSON file
    Plugin->>JSON: Load signature data
    JSON-->>Plugin: Return method signatures
    
    Plugin->>IDA: Get all functions
    IDA-->>Plugin: Function list
    
    loop For each function
        Plugin->>Plugin: Check if JNI function
        alt Is JNI Function
            Plugin->>Plugin: apply_signature(ea, sig)
            Plugin->>IDA: Apply type information
        end
    end
    
    Plugin->>User: Display results summary
```

### Function Identification Logic

The plugin identifies JNI functions using specific naming patterns:

```mermaid
flowchart TD
    START["Function Analysis Start"] --> CHECK_NAME["Check Function Name"]
    CHECK_NAME --> JAVA_PREFIX{"Starts with 'Java_'?"}
    CHECK_NAME --> JNI_FUNC{"Is 'JNI_OnLoad' or 'JNI_OnUnload'?"}
    
    JAVA_PREFIX -->|Yes| APPLY["Apply JNI Signature"]
    JNI_FUNC -->|Yes| APPLY
    JAVA_PREFIX -->|No| SKIP["Skip Function"]
    JNI_FUNC -->|No| SKIP
    
    APPLY --> SUCCESS["Signature Applied Successfully"]
    APPLY --> FAILED["Signature Not Found"]
    
    SUCCESS --> NEXT["Next Function"]
    FAILED --> NEXT
    SKIP --> NEXT
```

Sources: [ida/jni_helper3.py:68-76](), [ida/jni_helper.py:68-76]()

## Core Functions

### JSON Signature Loading

The `load_methods()` function parses the signature JSON file:

```mermaid
graph LR
    subgraph "JSON Structure"
        JSON_ROOT["signature.json"]
        DEX_INFO["dexInfo"]
        CLASSES["Class Names"]
        METHODS["Method Arrays"]
    end
    
    subgraph "Method Properties"
        MANGLE["mangle: Function Name"]
        RET["ret: Return Type"]
        ARGS["args: Parameter Types"]
    end
    
    subgraph "Output"
        DICT["directMethods Dictionary"]
        KEY["Key: mangle"]
        VALUE["Value: (ret, args)"]
    end
    
    JSON_ROOT --> DEX_INFO
    DEX_INFO --> CLASSES
    CLASSES --> METHODS
    METHODS --> MANGLE
    METHODS --> RET
    METHODS --> ARGS
    
    MANGLE --> KEY
    RET --> VALUE
    ARGS --> VALUE
    KEY --> DICT
    VALUE --> DICT
```

### Signature Application

The `apply_signature()` function applies type information to functions:

```mermaid
flowchart TD
    START["apply_signature(ea, sig)"] --> GET_NAME["Get Function Name"]
    GET_NAME --> PARSE_SIG["Parse ret, args from sig"]
    PARSE_SIG --> BUILD_DECL["Build Declaration String"]
    BUILD_DECL --> PARSE_DECL["idc.parse_decl()"]
    PARSE_DECL --> APPLY_TYPE["idc.apply_type()"]
    APPLY_TYPE --> LOG["Log Success"]
    
    BUILD_DECL --> FORMAT["Format: 'ret name(args)'"]
```

**Function Signature Format**

| Component | Example | Description |
|-----------|---------|-------------|
| Return Type | `jstring` | JNI return type |
| Function Name | `Java_com_example_MainActivity_test` | Mangled JNI name |
| Parameters | `JNIEnv *env, jobject thiz, jint param` | JNI parameter list |

Sources: [ida/jni_helper3.py:48-57](), [ida/jni_helper.py:49-57]()

## Plugin Lifecycle

### Initialization and Termination

```mermaid
stateDiagram-v2
    [*] --> PLUGIN_ENTRY
    PLUGIN_ENTRY --> INIT : Plugin Load
    INIT --> READY : Return PLUGIN_OK
    READY --> RUN : User Activation
    RUN --> READY : Execution Complete
    READY --> TERM : Plugin Unload
    TERM --> [*]
    
    note right of INIT
        log("plugin init")
        return idaapi.PLUGIN_OK
    end note
    
    note right of RUN
        main() execution
        Signature application
    end note
    
    note right of TERM
        log("plugin term")
        Cleanup
    end note
```

### Error Handling and Logging

The plugin provides comprehensive logging and error reporting:

```mermaid
graph TB
    subgraph "Logging Levels"
        INFO["Info Messages<br/>Success counts"]
        WARN["Warnings<br/>Missing JNI headers"]
        ERROR["Errors<br/>Failed signatures"]
    end
    
    subgraph "Output Destinations"
        CONSOLE["IDA Console<br/>log() function"]
        DIALOG["IDA Dialogs<br/>idaapi.info()"]
    end
    
    subgraph "Error Categories"
        HEADER_ERR["JNI Header Missing"]
        SIG_ERR["Signature Not Found"]
        PARSE_ERR["Declaration Parse Error"]
    end
    
    INFO --> CONSOLE
    WARN --> DIALOG
    ERROR --> CONSOLE
    
    HEADER_ERR --> WARN
    SIG_ERR --> ERROR
    PARSE_ERR --> ERROR
```

**Sample Output**

```
[+] plugin init
[+] plugin run
[+] loading signature file: /path/to/signature.json
[+] loaded 14 methods from JSON
[+] apply 0x9f8 JNI_OnLoad
[+] apply 0xabc Java_com_example_MainActivity_test
```

Sources: [ida/jni_helper3.py:16-18](), [ida/jni_helper.py:13-14](), [ida/README.md:28-43]()

## Version Differences

### API Migration (IDA Pro 7.4+)

The main differences between plugin versions reflect IDA Pro API changes:

| Function | Old API | New API |
|----------|---------|---------|
| File Dialog | `idc.AskFile()` | `ida_kernwin.ask_file()` |
| Function Name | `idc.GetFunctionName()` | `idc.get_func_name()` |
| Print Statement | `print "[+]", fmt % args` | `print("[+]", fmt % args)` |
| Exception Handling | try/except block | Direct return check |

### Compatibility Considerations

```mermaid
graph LR
    subgraph "IDA Pro Versions"
        OLD["< 7.4<br/>Legacy API"]
        NEW["7.4+<br/>Modern API"]
    end
    
    subgraph "Plugin Selection"
        CHECK["Check IDA Version"]
        USE_OLD["Use jni_helper.py"]
        USE_NEW["Use jni_helper3.py"]
    end
    
    OLD --> CHECK
    NEW --> CHECK
    CHECK --> USE_OLD
    CHECK --> USE_NEW
```

Sources: [ida/jni_helper.py:14](), [ida/jni_helper3.py:16](), [ida/jni_helper.py:18](), [ida/jni_helper3.py:21](), [ida/jni_helper.py:38-41](), [ida/jni_helper3.py:39-40]()

---

# Page: Binary Ninja Plugin

# Binary Ninja Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary_ninja/README.md](binary_ninja/README.md)
- [binary_ninja/jni_helper.py](binary_ninja/jni_helper.py)

</details>



## Purpose and Scope

The Binary Ninja plugin automates the application of JNI method signatures to native Android libraries for enhanced reverse engineering analysis. This plugin integrates with Binary Ninja's type system to apply extracted JNI function signatures from `signature.json` files and provides proper type information for both Java native methods and JNI interface functions.

For information about generating the required signature files, see [Core Extraction Tool](#2). For other reverse engineering tool integrations, see [Reverse Engineering Tool Plugins](#3).

## Plugin Architecture

The Binary Ninja plugin consists of a single script that leverages Binary Ninja's TypeParser API to enhance function signatures in native Android libraries.

### Core Plugin Structure

```mermaid
graph TB
    subgraph "Plugin Entry Point"
        SCRIPT["jni_helper.py"]
        MAIN["JNIHelper class"]
    end
    
    subgraph "Input Files"
        JNI_H["jni.h header"]
        SIG_JSON["signature.json"]
    end
    
    subgraph "Binary Ninja APIs"
        TYPE_PARSER["TypeParser"]
        BINARY_VIEW["BinaryView"]
        FUNCTION_TYPE["FunctionType"]
    end
    
    subgraph "Processing Steps"
        INIT["init_header()"]
        APPLY["apply_signatures()"] 
        FIX["fix_cpp_symbols()"]
    end
    
    SCRIPT --> MAIN
    JNI_H --> INIT
    SIG_JSON --> APPLY
    
    MAIN --> INIT
    MAIN --> APPLY
    MAIN --> FIX
    
    INIT --> TYPE_PARSER
    APPLY --> TYPE_PARSER
    FIX --> FUNCTION_TYPE
    
    TYPE_PARSER --> BINARY_VIEW
```

Sources: [binary_ninja/jni_helper.py:1-135]()

### Data Flow and Processing Pipeline

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        A1["Load jni.h header"] --> A2["TypeParser.parse_types_from_source()"]
        A2 --> A3["Extract JNINativeInterface_ members"]
        A3 --> A4["Build sigmap dictionary"]
    end
    
    subgraph "Signature Application Phase"
        B1["Load signature.json"] --> B2["Parse dexInfo methods"]
        B2 --> B3["Match function names in BinaryView"]
        B3 --> B4["Generate C declarations"]
        B4 --> B5["Parse with TypeParser"]
        B5 --> B6["Apply FunctionType to matched functions"]
    end
    
    subgraph "C++ Symbol Fixing Phase"
        C1["Find _JNIEnv:: symbols"] --> C2["Lookup in sigmap"]
        C2 --> C3["Apply correct FunctionType"]
    end
    
    A4 --> B1
    B6 --> C1
    
    subgraph "Binary Ninja Integration"
        BV["BinaryView.get_functions_by_name()"]
        TP["TypeParser.default.parse_types_from_source()"]
        FT["Function.type assignment"]
    end
    
    B3 --> BV
    A2 --> TP
    B5 --> TP
    B6 --> FT
    C3 --> FT
```

Sources: [binary_ninja/jni_helper.py:25-131]()

## Technical Implementation

### JNIHelper Class Structure

The plugin implements a single `JNIHelper` class that manages the entire signature application process:

| Method | Purpose | Key APIs Used |
|--------|---------|---------------|
| `init_header()` | Parse jni.h and extract JNI interface definitions | `TypeParser.parse_types_from_source()` |
| `apply_signatures()` | Apply extracted signatures to native methods | `BinaryView.get_functions_by_name()` |
| `fix_cpp_symbols()` | Fix C++ JNI environment method signatures | `Function.type` assignment |
| `parse_source()` | Generic C source parsing helper | `TypeParser.default` |

Sources: [binary_ninja/jni_helper.py:17-131]()

### Type System Integration

The plugin integrates deeply with Binary Ninja's type system by:

1. **Parsing JNI Headers**: Uses `TypeParser` to convert jni.h into Binary Ninja type definitions [binary_ninja/jni_helper.py:78-90]()
2. **Defining User Types**: Registers JNI types like `JNIEnv`, `jobject`, etc. via `bv.define_user_type()` [binary_ninja/jni_helper.py:69]()
3. **Function Signature Mapping**: Extracts function pointers from `JNINativeInterface_` structure [binary_ninja/jni_helper.py:70-75]()

### Signature Application Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Plugin as "JNIHelper"
    participant BN as "Binary Ninja"
    participant FS as "File System"
    
    User->>Plugin: "Run Script"
    Plugin->>FS: "Load jni.h header"
    FS-->>Plugin: "JNI header content"
    Plugin->>BN: "TypeParser.parse_types_from_source()"
    BN-->>Plugin: "Parsed JNI types"
    Plugin->>BN: "define_user_type() for each JNI type"
    
    Plugin->>User: "Choose signature.json file"
    User-->>Plugin: "signature.json path"
    Plugin->>FS: "Load signature.json"
    FS-->>Plugin: "JNI method signatures"
    
    loop "For each native method"
        Plugin->>BN: "get_functions_by_name(mangle)"
        BN-->>Plugin: "Function object or None"
        Plugin->>Plugin: "Build C declaration string"
    end
    
    Plugin->>BN: "parse_types_from_source(declarations)"
    BN-->>Plugin: "Parsed function types"
    
    loop "Apply signatures"
        Plugin->>BN: "function.type = parsed_type"
        Plugin->>BN: "function.reanalyze()"
    end
    
    loop "Fix C++ symbols"
        Plugin->>BN: "Apply _JNIEnv:: method signatures"
    end
```

Sources: [binary_ninja/jni_helper.py:25-54](), [binary_ninja/jni_helper.py:98-131]()

## Usage and Integration

### Running the Plugin

The plugin is executed as a Binary Ninja script rather than a permanent plugin installation:

1. **Load Script**: File → Run Script → Select `jni_helper.py` [binary_ninja/README.md:1-3]()
2. **Header Selection**: Plugin automatically locates `jni.h` or prompts for manual selection [binary_ninja/jni_helper.py:56-61]()
3. **Signature File**: User selects the `signature.json` file generated by `extract_jni.py` [binary_ninja/jni_helper.py:99-101]()

### Expected Output

The plugin provides detailed logging of its operations:

```
[+] plugin start, bv=<BinaryView: '/path/to/libdemocpp.so', len 0x4aa08>
[+] init_header success.
[+] loaded 229 JNI interface
[+] fix 0x127016 Java_com_evilpan_demoapk_FacadeCpp_testStatic -> jint(JNIEnv* env, jclass clazz, jint a1)
[+] cpp fix 0x1ecfc _JNIEnv::FindClass
```

Sources: [binary_ninja/README.md:8-24]()

### Analysis Enhancement

The plugin transforms Binary Ninja's analysis by:

- **Function Signatures**: Converts generic function signatures to typed JNI method signatures
- **Parameter Types**: Applies correct JNI types (`JNIEnv*`, `jobject`, `jstring`, etc.)
- **C++ Method Resolution**: Fixes PLT entries for `_JNIEnv::` method calls
- **Pseudo-C Improvement**: Enhances decompiled output readability

Sources: [binary_ninja/README.md:26-44]()

## Dependencies and Requirements

### Binary Ninja API Dependencies

The plugin requires specific Binary Ninja API modules:

| Import | Purpose |
|--------|---------|
| `binaryninja.TypeParser` | Parse C source code into Binary Ninja types |
| `binaryninja.BinaryView` | Access to loaded binary and its functions |  
| `binaryninja.types.FunctionType` | Function signature type definitions |
| `binaryninja.interaction` | User interface for file selection |

Sources: [binary_ninja/jni_helper.py:5-12]()

### File Dependencies

- **JNI Header**: `headers/jni.h` containing JNI type definitions [binary_ninja/jni_helper.py:56]()
- **Signature Data**: `signature.json` generated by the core extraction tool [binary_ninja/jni_helper.py:99]()

Sources: [binary_ninja/jni_helper.py:56-61](), [binary_ninja/jni_helper.py:99-103]()

---

# Page: Ghidra Plugin

# Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra/Makefile](ghidra/Makefile)
- [ghidra/README.md](ghidra/README.md)
- [ghidra/jni.h.gdt](ghidra/jni.h.gdt)
- [ghidra/jni_helper.py](ghidra/jni_helper.py)

</details>



This document covers the Ghidra plugin component of the JNI Helper toolkit, specifically the `jni_helper.py` script that applies extracted JNI method signatures to native libraries analyzed in Ghidra. This plugin automates the process of applying correct function signatures, parameter types, and return types to JNI functions within Ghidra's analysis environment.

For information about extracting JNI signatures from APK files, see [Core Extraction Tool](#2). For other reverse engineering tool plugins, see [IDA Pro Plugin](#3.1), [Binary Ninja Plugin](#3.2), and [Radare2 Plugin](#3.4).

## Plugin Architecture

The Ghidra plugin operates as a Python script that integrates with Ghidra's scripting API to enhance JNI function analysis:

```mermaid
graph TB
    subgraph "Input Sources"
        JSON["signature.json<br/>JNI Method Signatures"]
        GDT["jni.h.gdt<br/>Ghidra Data Types"]
    end
    
    subgraph "Ghidra Plugin Components"
        HELPER["jni_helper.py<br/>Main Script"]
        LOADER["load_methods()<br/>JSON Parser"]
        TYPEUTIL["TypeUtil<br/>Type Manager"]
    end
    
    subgraph "Ghidra APIs"
        DTM["DataTypeManagerService<br/>Type System"]
        SM["SymbolTable<br/>Symbol Access"]
        FUNC["Function API<br/>Signature Updates"]
    end
    
    subgraph "Target Analysis"
        SYMBOLS["Java_* Symbols<br/>JNI_OnLoad/OnUnload"]
        ENHANCED["Enhanced Functions<br/>Proper Signatures"]
    end
    
    JSON --> LOADER
    GDT --> TYPEUTIL
    LOADER --> HELPER
    TYPEUTIL --> HELPER
    
    HELPER --> DTM
    HELPER --> SM
    HELPER --> FUNC
    
    SM --> SYMBOLS
    FUNC --> ENHANCED
    DTM --> TYPEUTIL
```

**Plugin Execution Flow**

Sources: [ghidra/jni_helper.py:90-117]()

## Core Components

### TypeUtil Class

The `TypeUtil` class manages JNI type definitions and applies function signatures:

```mermaid
classDiagram
    class TypeUtil {
        -namespace: "jni.h"
        -plugin: DataTypeManagerService
        -manager: DataTypeManager
        +__init__()
        +loadJNIHeader()
        +getParam(paramType, paramName)
        +getRet(retType)
        +getType(typeName)
        +applySignature(addr, sig)
    }
    
    class DataTypeManagerService {
        +getDataTypeManagers()
        +openArchive(File, boolean)
    }
    
    class ParameterImpl {
        +ParameterImpl(name, type, program, source)
    }
    
    class ReturnParameterImpl {
        +ReturnParameterImpl(type, program)
    }
    
    TypeUtil --> DataTypeManagerService
    TypeUtil --> ParameterImpl
    TypeUtil --> ReturnParameterImpl
```

**Type Management System**

The `TypeUtil` class handles JNI type definitions by loading the `jni.h.gdt` archive and providing methods to create function parameters and return types with proper JNI typing.

Sources: [ghidra/jni_helper.py:41-88]()

### Method Loading and Symbol Processing

The plugin processes JNI signatures through a systematic approach:

| Component | Function | Description |
|-----------|----------|-------------|
| `load_methods()` | JSON Processing | Parses signature file and creates method lookup table |
| `getSymbolIterator("Java_*", True)` | Symbol Discovery | Finds all JNI direct method symbols |
| `getFunction("JNI_OnLoad")` | Common Symbols | Locates standard JNI lifecycle functions |
| `applySignature(addr, sig)` | Signature Application | Updates function with correct types |

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "jni_helper.py"
    participant TypeUtil as "TypeUtil"
    participant Ghidra as "Ghidra APIs"
    participant Binary as "Loaded Binary"
    
    User->>Script: "Execute Script"
    Script->>User: "askFile() - Select JSON"
    User->>Script: "Provide signature.json"
    Script->>Script: "load_methods()"
    Script->>TypeUtil: "TypeUtil()"
    TypeUtil->>Ghidra: "loadJNIHeader()"
    Ghidra-->>TypeUtil: "DataTypeManager"
    Script->>Ghidra: "getSymbolIterator('Java_*')"
    Ghidra-->>Script: "Symbol Iterator"
    loop "For each JNI symbol"
        Script->>Binary: "getFunctionAt(addr)"
        Binary-->>Script: "Function object"
        Script->>TypeUtil: "applySignature(addr, sig)"
        TypeUtil->>Ghidra: "updateFunction()"
    end
    Script->>User: "Log results"
```

**Script Execution Workflow**

Sources: [ghidra/jni_helper.py:90-117](), [ghidra/jni_helper.py:25-38]()

## Installation and Setup

### File Installation

The plugin requires specific files to be installed in Ghidra's script directory:

| File | Destination | Purpose |
|------|-------------|---------|
| `jni_helper.py` | `~/ghidra_scripts/` | Main plugin script |
| `jni.h.gdt` | `~/ghidra_scripts/data/` | JNI type definitions |

The installation process is automated through the provided Makefile:

```mermaid
graph LR
    subgraph "Installation Process"
        MAKE["make install"]
        MKDIR["install -d ~/ghidra_scripts/data"]
        COPY_GDT["install jni.h.gdt"]
        COPY_PY["install jni_helper.py"]
    end
    
    subgraph "Target Locations"
        SCRIPTS_DIR["~/ghidra_scripts/"]
        DATA_DIR["~/ghidra_scripts/data/"]
    end
    
    MAKE --> MKDIR
    MAKE --> COPY_GDT
    MAKE --> COPY_PY
    
    MKDIR --> DATA_DIR
    COPY_GDT --> DATA_DIR
    COPY_PY --> SCRIPTS_DIR
```

**Installation Process**

Sources: [ghidra/Makefile:1-5]()

### Script Execution

The plugin is executed through Ghidra's Script Manager interface:

1. **Access**: `Window -> Script Manager -> jni_helper.py (Run Script)`
2. **File Selection**: User selects JSON signature file via file dialog
3. **Processing**: Script applies signatures to detected JNI functions
4. **Results**: Console output shows applied signatures and skipped symbols

Sources: [ghidra/README.md:10-14]()

## Signature Application Process

### JNI Symbol Detection

The plugin identifies JNI functions through two methods:

```mermaid
flowchart TD
    subgraph "Symbol Detection Strategy"
        START["Start Processing"]
        DIRECT["getSymbolIterator('Java_*', True)"]
        COMMON["getFunction('JNI_OnLoad')<br/>getFunction('JNI_OnUnload')"]
        COMBINE["itertools.chain(direct_symbols, common_symbols)"]
    end
    
    subgraph "Symbol Processing"
        LOOKUP["methods.get(name, None)"]
        APPLY["applySignature(addr, sig)"]
        SKIP["Add to skipped list"]
    end
    
    START --> DIRECT
    START --> COMMON
    DIRECT --> COMBINE
    COMMON --> COMBINE
    COMBINE --> LOOKUP
    LOOKUP -->|"Signature found"| APPLY
    LOOKUP -->|"No signature"| SKIP
```

**Symbol Detection and Processing Flow**

Sources: [ghidra/jni_helper.py:94-116]()

### Function Signature Updates

The `applySignature()` method updates Ghidra functions with proper JNI typing:

| Parameter | Type Processing | Example |
|-----------|-----------------|---------|
| Return Type | `getRet(retType)` | `jstring` → `ReturnParameterImpl` |
| Parameters | `getParam(t, n)` | `JNIEnv * env` → `ParameterImpl` |
| Storage | `DYNAMIC_STORAGE_FORMAL_PARAMS` | Automatic parameter storage |
| Source | `USER_DEFINED` | Mark as user-applied signature |

The signature application process parses parameter strings, creates appropriate Ghidra type objects, and updates the function definition through Ghidra's Function API.

Sources: [ghidra/jni_helper.py:76-87](), [ghidra/jni_helper.py:62-74]()

## Usage Example

Based on the demo output, the plugin processes multiple JNI functions:

```mermaid
graph TB
    subgraph "Processing Results"
        JSON_INPUT["app-debug.json<br/>14 methods loaded"]
        
        APPLIED["Applied Signatures"]
        A1["Java_com_evilpan_demojni_MainActivity_c_1stringFromJNI"]
        A2["Java_com_evilpan_demojni_MainActivity_c_1testArray"]
        A3["Java_com_evilpan_demojni_MainActivity_c_1testClass"]
        A4["JNI_OnLoad"]
        A5["JNI_OnUnload"]
        
        SKIPPED["Skipped Symbols"]
        S1["Java_com_evilpan_demojni_MainActivity_c_1testOverload<br/>(Generic symbol)"]
    end
    
    JSON_INPUT --> APPLIED
    APPLIED --> A1
    APPLIED --> A2
    APPLIED --> A3
    APPLIED --> A4
    APPLIED --> A5
    
    JSON_INPUT --> SKIPPED
    SKIPPED --> S1
```

**Example Processing Results**

The plugin successfully applies signatures to specific mangled JNI method names while skipping generic symbols that lack specific signature information.

Sources: [ghidra/README.md:18-35]()

---

# Page: Radare2 Plugin

# Radare2 Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [r2/README.md](r2/README.md)
- [r2/jni.h](r2/jni.h)
- [r2/jni_helper.py](r2/jni_helper.py)

</details>



## Purpose and Scope

The Radare2 plugin provides automated JNI signature application for native Android libraries within the Radare2 reverse engineering framework. This plugin consumes JNI method signatures extracted by the core extraction tool and applies them to enhance the analysis of native functions with proper type information and parameter names.

For information about generating the signature data consumed by this plugin, see the Core Extraction Tool documentation at [2](#2). For details on other reverse engineering tool integrations, see [3](#3).

## Plugin Architecture

The Radare2 plugin implements a Python-based script that integrates with Radare2's r2pipe interface to programmatically apply JNI function signatures. The plugin operates as a standalone script that can be loaded during Radare2 analysis sessions.

```mermaid
graph TB
    ENV["JNI_OUT Environment Variable"] --> JSON["signature.json"]
    JSON --> LOAD_METHODS["load_methods()"]
    LOAD_METHODS --> METHODS_DICT["Method Signatures Dictionary"]
    
    R2PIPE["r2pipe.open()"] --> R2_SESSION["Radare2 Session"]
    JNI_H["r2/jni.h"] --> TYPE_DEFS["JNI Type Definitions"]
    
    R2_SESSION --> EXPORT_ENUM["Export Enumeration (iEj)"]
    EXPORT_ENUM --> JAVA_FUNCS["Java_ Prefixed Functions"]
    EXPORT_ENUM --> JNI_LIFECYCLE["JNI_OnLoad/JNI_OnUnload"]
    
    METHODS_DICT --> APPLY_SIG["apply_signature()"]
    JAVA_FUNCS --> APPLY_SIG
    TYPE_DEFS --> APPLY_SIG
    
    JNI_LIFECYCLE --> APPLY_LOAD_UNLOAD["apply_load_unload()"]
    
    APPLY_SIG --> ENHANCED_FUNCS["Enhanced Function Analysis"]
    APPLY_LOAD_UNLOAD --> ENHANCED_FUNCS
```

Sources: [r2/jni_helper.py:1-101]()

## Core Functions

### Signature Loading

The `load_methods()` function processes the signature JSON file to create a lookup dictionary of JNI method signatures keyed by their mangled names.

```mermaid
graph LR
    JNI_OUT_VAR["JNI_OUT env var"] --> SIG_FILE["signature.json file"]
    SIG_FILE --> JSON_LOAD["json.load()"]
    JSON_LOAD --> DEX_INFO["dexInfo extraction"]
    DEX_INFO --> METHODS_LOOP["Method iteration"]
    METHODS_LOOP --> MANGLE_KEY["mangle name as key"]
    MANGLE_KEY --> OUTPUT_DICT["methods dictionary"]
```

**Key Implementation Details:**
- Reads signature file path from `JNI_OUT` environment variable
- Extracts method data from `dexInfo` section of JSON
- Creates dictionary mapping mangled names to method information
- Each method entry contains return type, parameter types, and parameter names

Sources: [r2/jni_helper.py:20-33]()

### Signature Application

The `apply_signature()` function performs the core work of applying JNI signatures to functions within Radare2.

```mermaid
graph TD
    FUNC_INFO["Function Information"] --> ADDR_EXTRACT["Extract vaddr and name"]
    METHOD_INFO["Method Signature Info"] --> PARSE_SIGNATURE["Parse ret/args"]
    
    ADDR_EXTRACT --> R2_SEEK["r2.cmd('s {addr}; af')"]
    PARSE_SIGNATURE --> ARG_PROCESSING["Process argument types/names"]
    
    ARG_PROCESSING --> TYPE_CONVERSION["Convert types to int32_t for afs"]
    TYPE_CONVERSION --> DECL_BUILD["Build function declaration"]
    
    R2_SEEK --> AFS_CMD["r2.cmd('afs {decl}')"]
    DECL_BUILD --> AFS_CMD
    
    AFS_CMD --> REANALYSIS["r2.cmd('afva')"]
    REANALYSIS --> CUSTOM_TYPES["Apply custom types with afvt"]
```

**Type Handling Approach:**
- Uses `int32_t` placeholders for `afs` command due to Radare2 limitations
- Applies actual JNI types using `afvt` command after initial signature application
- Handles complex JNI types like `JNIEnv*`, `jobject`, `jstring`, etc.

Sources: [r2/jni_helper.py:35-71]()

## Integration with Radare2

### r2pipe Communication

The plugin establishes communication with Radare2 through the r2pipe interface, enabling programmatic control of the analysis session.

```mermaid
graph LR
    PLUGIN_INIT["Plugin Initialization"] --> R2PIPE_OPEN["r2pipe.open()"]
    R2PIPE_OPEN --> TYPE_LOAD["Load JNI headers (to jni.h)"]
    TYPE_LOAD --> EMU_SETUP["Enable emulation (aei;aeim;)"]
    EMU_SETUP --> EXPORT_SCAN["Scan exports (iEj)"]
    EXPORT_SCAN --> FUNC_PROCESSING["Process Java_ functions"]
```

**Key Radare2 Commands Used:**
- `to jni.h` - Load JNI type definitions
- `aei;aeim;` - Initialize emulation environment  
- `iEj` - Enumerate exported functions in JSON format
- `af` - Analyze function
- `afs` - Set function signature
- `afva` - Re-analyze function with new signature
- `afvt` - Set variable type

Sources: [r2/jni_helper.py:86-101]()

### Function Identification

The plugin identifies JNI functions by scanning exported symbols and matching against specific patterns.

| Function Pattern | Handler Function | Purpose |
|------------------|------------------|---------|
| `Java_*` | `apply_signature()` | Apply extracted JNI method signatures |
| `JNI_OnLoad` | `apply_load_unload()` | Handle library initialization |
| `JNI_OnUnload` | `apply_load_unload()` | Handle library cleanup |

Sources: [r2/jni_helper.py:91-98]()

## JNI Type System

The plugin leverages a comprehensive JNI header file to provide accurate type information for native function parameters and return values.

```mermaid
graph TB
    JNI_H_FILE["r2/jni.h"] --> PRIMITIVE_TYPES["Primitive Types"]
    JNI_H_FILE --> REFERENCE_TYPES["Reference Types"]
    JNI_H_FILE --> FUNCTION_POINTERS["Function Pointers"]
    
    PRIMITIVE_TYPES --> JBOOLEAN["jboolean (uint8_t)"]
    PRIMITIVE_TYPES --> JINT["jint (int32_t)"]
    PRIMITIVE_TYPES --> JLONG["jlong (int64_t)"]
    
    REFERENCE_TYPES --> JOBJECT["jobject (void*)"]
    REFERENCE_TYPES --> JSTRING["jstring"]
    REFERENCE_TYPES --> JARRAY["jarray types"]
    
    FUNCTION_POINTERS --> JNI_INTERFACE["JNINativeInterface"]
    FUNCTION_POINTERS --> JNI_INVOKE["JNIInvokeInterface"]
```

**Type Mapping Strategy:**
- Standard JNI primitive types map to their C equivalents
- Reference types are handled as opaque pointers
- Function pointers maintain their JNI interface structure
- Special handling for `va_list` in TinyC environments

Sources: [r2/jni.h:28-178]()

## Usage and Configuration

### Environment Setup

The plugin requires the `JNI_OUT` environment variable to specify the location of the signature JSON file generated by the extraction tool.

**Basic Usage:**
```bash
JNI_OUT=../demo/app-debug.json r2 -i jni_helper.py ../demo/lib/armeabi-v7a/libnative-c.so
```

**Configuration Parameters:**
- `JNI_OUT` - Path to signature JSON file (required)
- Target binary path - Native library to analyze
- `-i` flag - Instructs Radare2 to load the plugin script

Sources: [r2/README.md:7-24]()

### Plugin Output

The plugin provides verbose logging of its operations, showing the progress of signature application:

```
[+] loading signature file: ../demo/app-debug.json
[+] loaded 14 methods from JSON
[+] apply 0xabc @ Java_com_evilpan_demojni_MainActivity_c_1stringFromJNI
[+] apply 0xb70 @ Java_com_evilpan_demojni_MainActivity_c_1testOverload__I
```

Sources: [r2/README.md:10-21]()

## Current Limitations and Future Development

### Known Limitations

The plugin currently has several limitations that affect its functionality:

| Limitation | Impact | Workaround |
|------------|--------|------------|
| `afs` command type restrictions | Cannot directly apply complex JNI types | Use `int32_t` placeholder then `afvt` |
| Variable renaming | Cannot rename local variables | Manual renaming required |
| Type linking | Limited type relationship handling | Future `tl` command integration |

### Planned Improvements

The development roadmap includes several enhancements to improve the plugin's capabilities:

- **Variable Renaming**: Use `afvR` command to rename local variables based on JNI conventions
- **Enhanced Signatures**: Implement proper `afs` command support for complex types
- **Type Linking**: Integrate `tl` command for better type relationship management

Sources: [r2/README.md:26-35]()

## Integration with Extraction Pipeline

The Radare2 plugin operates as part of the broader JNI analysis pipeline, consuming data produced by the core extraction tool and providing enhanced analysis capabilities.

```mermaid
sequenceDiagram
    participant EXTRACT as "extract_jni.py"
    participant JSON as "signature.json"
    participant R2_PLUGIN as "r2/jni_helper.py"
    participant RADARE2 as "Radare2 Session"
    
    EXTRACT->>JSON: Generate signatures
    Note over JSON: Contains dexInfo with<br/>method signatures
    
    R2_PLUGIN->>JSON: load_methods()
    JSON-->>R2_PLUGIN: Method dictionary
    
    R2_PLUGIN->>RADARE2: r2pipe.open()
    RADARE2-->>R2_PLUGIN: Session handle
    
    R2_PLUGIN->>RADARE2: Load JNI types
    R2_PLUGIN->>RADARE2: Enumerate exports
    RADARE2-->>R2_PLUGIN: Function list
    
    loop For each Java_ function
        R2_PLUGIN->>RADARE2: apply_signature()
        RADARE2-->>R2_PLUGIN: Enhanced function
    end
    
    R2_PLUGIN->>RADARE2: Handle JNI lifecycle
    Note over RADARE2: Analysis complete with<br/>JNI signatures applied
```

Sources: [r2/jni_helper.py:81-101]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This document covers the development workflow, testing infrastructure, and CI/CD pipeline for the JNI Helper toolkit. It explains how the project maintains code quality, automates builds, and validates functionality across the extraction tool and reverse engineering plugins.

For detailed information about the CI/CD pipeline implementation, see [CI/CD Pipeline](#4.1). For specifics about the demo application used in testing, see [Demo Application](#4.2).

## Development Workflow Overview

The JNI Helper project follows a continuous integration approach where every code change triggers automated testing using a demo Android application. The development cycle integrates APK building, JNI signature extraction, and plugin validation into a unified workflow.

### CI/CD Integration Flow

```mermaid
graph TD
    DEV["Developer Push"] --> TRIGGER["GitHub Actions Trigger"]
    TRIGGER --> CHECKOUT["actions/checkout@v4"]
    CHECKOUT --> JAVA_SETUP["actions/setup-java@v4<br/>Oracle JDK 17"]
    JAVA_SETUP --> APK_BUILD["./gradlew assembleDebug"]
    APK_BUILD --> DEPS["pip3 install -r requirements.txt"]
    DEPS --> TEST["./extract_jni.py demo_apk/app-debug.apk"]
    TEST --> DECISION{"startsWith(github.ref, 'refs/tags/')"}
    DECISION -->|Yes| RELEASE["softprops/action-gh-release@v2"]
    DECISION -->|No| END["Workflow Complete"]
    RELEASE --> END
    
    APK_BUILD --> APK_FILE["app-debug.apk"]
    APK_FILE --> TEST
    APK_FILE --> RELEASE
```

This diagram shows the automated workflow from code push to potential release, with the demo APK serving as the primary test artifact.

Sources: [.github/workflows/main.yml:1-30]()

### Build and Test Matrix

| Stage | Tool | Purpose | Output |
|-------|------|---------|--------|
| Checkout | `actions/checkout@v4` | Source code retrieval | Working directory |
| Java Setup | `actions/setup-java@v4` | Oracle JDK 17 installation | Java environment |
| APK Build | `./gradlew assembleDebug` | Demo application compilation | `app-debug.apk` |
| Dependencies | `pip3 install` | Python packages installation | Runtime environment |
| Extraction Test | `./extract_jni.py` | JNI signature extraction | `signature.json` |
| Release | `action-gh-release@v2` | Tagged release creation | GitHub release |

Sources: [.github/workflows/main.yml:11-29]()

## Testing Strategy

The testing approach validates the complete pipeline from APK analysis to signature generation. The system uses the demo application as a controlled test case containing known JNI methods and native libraries.

### Test Execution Flow

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant GRADLE as "gradlew assembleDebug"
    participant APK as "app-debug.apk"
    participant EXTRACT as "extract_jni.py"
    participant OUTPUT as "signature.json"
    
    CI->>GRADLE: "cd demo_apk && bash ./gradlew assembleDebug --stacktrace"
    GRADLE->>APK: Generate debug APK
    APK-->>CI: "demo_apk/app/build/outputs/apk/debug/app-debug.apk"
    CI->>EXTRACT: "./extract_jni.py demo_apk/app/build/outputs/apk/debug/app-debug.apk"
    EXTRACT->>APK: Analyze DEX and SO files
    EXTRACT->>OUTPUT: Generate JNI signatures
    OUTPUT-->>CI: Validation complete
    
    Note over GRADLE,APK: "--stacktrace for debugging"
    Note over EXTRACT,OUTPUT: Tests full extraction pipeline
```

The test validates that `extract_jni.py` can successfully process the demo APK and generate valid JNI signature data without errors.

Sources: [.github/workflows/main.yml:19-23]()

## Continuous Integration Pipeline

The CI system runs on Ubuntu with specific permissions to enable release creation. The workflow triggers on every push event, ensuring immediate feedback on code changes.

### Pipeline Configuration

The workflow uses Oracle JDK 17 for Android development compatibility and installs Python dependencies before running extraction tests. The `contents: write` permission enables automated release creation when version tags are pushed.

```mermaid
flowchart LR
    PUSH["git push"] --> UBUNTU["runs-on: ubuntu-latest"]
    UBUNTU --> PERMISSIONS["contents: write"]
    PERMISSIONS --> ORACLE_JDK["Oracle JDK 17"]
    ORACLE_JDK --> GRADLEW["bash ./gradlew assembleDebug"]
    GRADLEW --> PIP["pip3 install -r requirements.txt"]
    PIP --> EXTRACT_TEST["./extract_jni.py app-debug.apk"]
    
    TAG_PUSH["git push --tags"] --> TAG_CHECK["startsWith(github.ref, 'refs/tags/')"]
    TAG_CHECK --> RELEASE_ACTION["softprops/action-gh-release@v2"]
    RELEASE_ACTION --> ARTIFACT["files: app-debug.apk"]
    RELEASE_ACTION --> NOTES["generate_release_notes: true"]
```

The pipeline supports both continuous testing and automated releases, with the demo APK serving as both test input and release artifact.

Sources: [.github/workflows/main.yml:5-29]()

## Local Development Setup

For local development, developers need to replicate the CI environment components:

### Required Tools
- **Java Development Kit**: Oracle JDK 17 for Android compatibility
- **Python Environment**: Python 3 with dependencies from `requirements.txt`
- **Android SDK**: For APK building and debugging
- **Gradle Wrapper**: Included in `demo_apk` directory

### Development Commands

```bash
# Build demo APK locally
cd demo_apk
bash ./gradlew assembleDebug --stacktrace

# Install Python dependencies
pip3 install -r requirements.txt

# Test extraction pipeline
./extract_jni.py demo_apk/app/build/outputs/apk/debug/app-debug.apk
```

This mirrors the exact commands used in the CI pipeline, ensuring consistency between local and automated testing environments.

Sources: [.github/workflows/main.yml:14-23]()

## Release Management

The CI system automatically creates GitHub releases when version tags are pushed. The release includes the demo APK as an artifact and generates release notes automatically.

### Release Trigger Mechanism

```mermaid
graph LR
    TAG["git tag v1.0.0"] --> PUSH["git push origin v1.0.0"]
    PUSH --> REF_CHECK["startsWith(github.ref, 'refs/tags/')"]
    REF_CHECK --> ACTION["softprops/action-gh-release@v2"]
    ACTION --> FILES["files: app-debug.apk"]
    ACTION --> NOTES["generate_release_notes: true"]
    FILES --> RELEASE["GitHub Release Created"]
    NOTES --> RELEASE
```

The release process ensures that every tagged version includes a tested APK artifact that demonstrates the toolkit's functionality.

Sources: [.github/workflows/main.yml:24-29]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



## Purpose and Scope

This document describes the GitHub Actions CI/CD pipeline that automates the build, test, and release process for the JNI Helper toolkit. The pipeline ensures code quality by automatically building the demo Android application, running JNI extraction tests, and creating releases when tagged. For information about the demo application structure, see [Demo Application](#4.2). For details about project dependencies, see [Dependencies and Requirements](#5.1).

## Pipeline Overview

The CI/CD pipeline is implemented as a single GitHub Actions workflow that performs comprehensive validation of the entire JNI Helper toolkit. It validates both the Android application build process and the core JNI extraction functionality.

### Workflow Structure

```mermaid
flowchart TD
    Push["Push Event"] --> Trigger["GitHub Actions Trigger"]
    Trigger --> Setup["Environment Setup"]
    Setup --> JDK["Setup JDK 17"]
    JDK --> Build["Build Demo APK"]
    Build --> Dependencies["Install Python Dependencies"]
    Dependencies --> Test["Run JNI Extraction Test"]
    Test --> TagCheck{"Git Tag?"}
    TagCheck -->|Yes| Release["Create GitHub Release"]
    TagCheck -->|No| End["End"]
    Release --> End
    
    Build --> APK["app-debug.apk"]
    APK --> Test
    APK --> Release
```

**Workflow Components**
- Trigger: Any push to the repository
- Environment: `ubuntu-latest` with `contents: write` permissions
- Build Target: Demo APK using Gradle wrapper
- Test Target: JNI extraction on built APK
- Release Condition: Git tag presence

Sources: [.github/workflows/main.yml:1-30]()

## Build Process

The build process centers around compiling the demo Android application, which serves as both a test case and an example of JNI integration patterns.

### Build Configuration

```mermaid
sequenceDiagram
    participant GA as "GitHub Actions"
    participant Checkout as "actions/checkout@v4"
    participant Java as "actions/setup-java@v4"
    participant Gradle as "gradlew assembleDebug"
    participant Output as "app-debug.apk"
    
    GA->>Checkout: "Repository checkout"
    Checkout-->>GA: "Source code"
    GA->>Java: "Setup JDK 17 Oracle"
    Java-->>GA: "Java environment"
    GA->>Gradle: "cd demo_apk && bash ./gradlew assembleDebug"
    Gradle-->>Output: "Build artifact"
    Output-->>GA: "demo_apk/app/build/outputs/apk/debug/app-debug.apk"
```

**Build Steps**
1. **Repository Checkout**: Uses `actions/checkout@v4` for source retrieval
2. **Java Setup**: Configures Oracle JDK 17 via `actions/setup-java@v4`
3. **APK Assembly**: Executes `gradlew assembleDebug` in demo_apk directory
4. **Artifact Generation**: Produces `app-debug.apk` in standard Android build path

| Step | Action | Configuration | Output |
|------|--------|---------------|---------|
| Checkout | `actions/checkout@v4` | Default | Source code |
| Java Setup | `actions/setup-java@v4` | Oracle JDK 17 | Java environment |
| APK Build | `gradlew assembleDebug` | Debug variant | `app-debug.apk` |

Sources: [.github/workflows/main.yml:11-19]()

## Testing Process

The testing phase validates the core functionality by running `extract_jni.py` against the freshly built demo APK, ensuring the entire toolchain operates correctly.

### Test Execution Flow

```mermaid
graph LR
    Deps["pip3 install -r requirements.txt"] --> ExtractTest["./extract_jni.py demo_apk/app/build/outputs/apk/debug/app-debug.apk"]
    ExtractTest --> ValidationPass["Test Success"]
    ExtractTest --> ValidationFail["Test Failure"]
    
    subgraph "Dependencies"
        RequirementsTxt["requirements.txt"]
        PythonLibs["androguard, pyelftools, rich"]
    end
    
    subgraph "Test Target"
        APKPath["demo_apk/app/build/outputs/apk/debug/app-debug.apk"]
        ExtractScript["extract_jni.py"]
    end
    
    RequirementsTxt --> Deps
    PythonLibs --> Deps
    APKPath --> ExtractTest
    ExtractScript --> ExtractTest
```

**Test Components**
- **Dependency Installation**: Installs Python packages from `requirements.txt`
- **JNI Extraction Test**: Executes core extraction tool on demo APK
- **Validation**: Confirms successful signature extraction and JSON generation

The test validates the complete extraction pipeline by processing a known APK with JNI methods, ensuring the `extract_jni.py` tool correctly identifies and processes native method signatures.

Sources: [.github/workflows/main.yml:20-23]()

## Release Process

The release process automatically creates GitHub releases when git tags are pushed, including the demo APK as a downloadable artifact.

### Release Trigger and Configuration

```mermaid
flowchart TD
    TagPush["Git Tag Push"] --> Condition["startsWith(github.ref, 'refs/tags/')"]
    Condition -->|True| ReleaseAction["softprops/action-gh-release@v2"]
    Condition -->|False| Skip["Skip Release"]
    
    ReleaseAction --> AttachAPK["Attach app-debug.apk"]
    ReleaseAction --> GenerateNotes["Generate Release Notes"]
    
    AttachAPK --> GitHubRelease["GitHub Release Created"]
    GenerateNotes --> GitHubRelease
    
    subgraph "Release Artifacts"
        APKFile["demo_apk/app/build/outputs/apk/debug/app-debug.apk"]
        ReleaseNotes["Auto-generated release notes"]
    end
    
    APKFile --> AttachAPK
    ReleaseNotes --> GenerateNotes
```

**Release Configuration**
- **Trigger Condition**: `startsWith(github.ref, 'refs/tags/')`
- **Action**: `softprops/action-gh-release@v2`
- **Attached Files**: Demo APK from build output
- **Release Notes**: Automatically generated from commits

The release process ensures that each tagged version includes a working demo APK that demonstrates the JNI Helper capabilities, providing users with immediate access to test artifacts.

Sources: [.github/workflows/main.yml:24-29]()

## Pipeline Configuration

The workflow is configured with specific permissions and runtime environment settings to support the complete build-test-release cycle.

### Environment and Permissions

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Workflow Name | `CI` | Identifier for GitHub Actions |
| Trigger | `on: push` | Activates on any repository push |
| Runner | `ubuntu-latest` | Linux environment for builds |
| Permissions | `contents: write` | Enables release creation |

**Key Configuration Details**
- **Ubuntu Latest**: Provides consistent Linux environment with required build tools
- **Contents Write Permission**: Essential for creating GitHub releases and uploading artifacts
- **Push Trigger**: Ensures validation on every code change, maintaining code quality

The minimal configuration approach reduces complexity while ensuring comprehensive validation of the JNI Helper toolkit across its primary use cases.

Sources: [.github/workflows/main.yml:1-10]()

---

# Page: Demo Application

# Demo Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_apk/app/src/main/cpp/native-lib.c](demo_apk/app/src/main/cpp/native-lib.c)
- [demo_apk/app/src/main/cpp/native-lib.cpp](demo_apk/app/src/main/cpp/native-lib.cpp)
- [demo_apk/app/src/main/java/com/evilpan/demoapk/MainActivity.java](demo_apk/app/src/main/java/com/evilpan/demoapk/MainActivity.java)

</details>



## Purpose and Scope

The demo application is a test Android APK located in the `demo_apk/` directory that serves as a comprehensive example for testing JNI signature extraction and validation. This application demonstrates various JNI patterns, method registration techniques, and parameter types that the extraction tool must handle correctly. The demo APK is built and analyzed automatically in the CI/CD pipeline to ensure the extraction tool functions properly across different JNI implementation styles.

For information about the CI/CD pipeline that builds and tests this application, see [CI/CD Pipeline](#4.1). For details about the core extraction tool that processes this demo APK, see [Core Extraction Tool](#2).

## Application Architecture

The demo application implements a dual-language native library approach, providing both C and C++ implementations of similar JNI functionality to test the extraction tool's ability to handle different native coding styles.

```mermaid
graph TB
    subgraph "Java Layer"
        MA["MainActivity"]
        FC["FacadeC"]
        FCC["FacadeCpp"]
        FAC["Facade"]
        UTIL["Util"]
    end
    
    subgraph "Native Layer"
        NLIBC["native-lib.c"]
        NLIBCPP["native-lib.cpp"]
    end
    
    subgraph "JNI Registration Methods"
        STATIC["Static Registration<br/>(Function Name Convention)"]
        DYNAMIC["Dynamic Registration<br/>(RegisterNatives)"]
    end
    
    MA --> FC
    MA --> FCC
    MA --> FAC
    
    FC --> NLIBC
    FCC --> NLIBCPP
    FAC --> NLIBC
    FAC --> NLIBCPP
    
    NLIBC --> STATIC
    NLIBC --> DYNAMIC
    NLIBCPP --> STATIC
    NLIBCPP --> DYNAMIC
    
    UTIL -.-> NLIBC
    UTIL -.-> NLIBCPP
```

**Application Architecture Overview**

Sources: [demo_apk/app/src/main/java/com/evilpan/demoapk/MainActivity.java:1-32](), [demo_apk/app/src/main/cpp/native-lib.c:1-116](), [demo_apk/app/src/main/cpp/native-lib.cpp:1-114]()

## Java Component Structure

The Java layer consists of multiple facade classes that expose different types of JNI method calls to test various extraction scenarios.

```mermaid
classDiagram
    class MainActivity {
        +onCreate(Bundle savedInstanceState)
        -setupUI()
        -callNativeMethods()
    }
    
    class FacadeC {
        +stringFromJNI() String
        +testOverload() int
        +testOverload(int i) int
        +testOverload(long i, float j, double k) int
        +testStatic(int i) int
        +testClass(Object context) int
        +testArray(int[] input) void
        +static_callback(String data) void
    }
    
    class FacadeCpp {
        +stringFromJNI() String
        +testOverload() int
        +testOverload(int i) int
        +testOverload(long i, float j, double k) int
        +testStatic(int i) int
        +testClass(Object context) int
        +testArray(int[] input) void
        +static_callback(String data) void
    }
    
    class Facade {
        +cDynamic3(String input) String
        +cppDynamic3(String input) String
    }
    
    class Util {
        +encode(String data) String
    }
    
    MainActivity --> FacadeC
    MainActivity --> FacadeCpp
    MainActivity --> Facade
    FacadeC ..> Util
    FacadeCpp ..> Util
```

**Java Class Hierarchy and JNI Method Declarations**

The `MainActivity` class orchestrates calls to both C and C++ facades, demonstrating the extraction tool's ability to identify JNI methods across multiple classes and implementation languages.

Sources: [demo_apk/app/src/main/java/com/evilpan/demoapk/MainActivity.java:10-31]()

## Native Implementation Components

### C Implementation (native-lib.c)

The C implementation demonstrates traditional JNI patterns using C-style function pointers and manual environment handling.

```mermaid
flowchart TD
    subgraph "JNI_OnLoad Registration"
        ONLOAD["JNI_OnLoad"]
        GETENV["GetEnv(JNI_VERSION_1_6)"]
        FINDCLASS["FindClass('com/evilpan/demoapk/Facade')"]
        REGISTER["RegisterNatives(methods[])"]
    end
    
    subgraph "Dynamic Methods"
        CDYN1["c_dynamic1"]
        CDYN2["c_dynamic2"] 
        CDYN3["c_dynamic3"]
    end
    
    subgraph "Static Methods"
        CSTRING["Java_com_evilpan_demoapk_FacadeC_stringFromJNI"]
        COVERLOAD1["Java_com_evilpan_demoapk_FacadeC_testOverload__"]
        COVERLOAD2["Java_com_evilpan_demoapk_FacadeC_testOverload__I"]
        COVERLOAD3["Java_com_evilpan_demoapk_FacadeC_testOverload__JFD"]
        CSTATIC["Java_com_evilpan_demoapk_FacadeC_testStatic"]
        CCLASS["Java_com_evilpan_demoapk_FacadeC_testClass"]
        CARRAY["Java_com_evilpan_demoapk_FacadeC_testArray"]
    end
    
    subgraph "Helper Functions"
        ENCODE["encode(JNIEnv*, jstring)"]
    end
    
    ONLOAD --> GETENV
    GETENV --> FINDCLASS
    FINDCLASS --> REGISTER
    
    REGISTER --> CDYN1
    REGISTER --> CDYN2
    REGISTER --> CDYN3
    
    CDYN1 --> ENCODE
    CDYN2 --> ENCODE
    CDYN3 --> ENCODE
    
    CCLASS --> ENCODE
```

**C Native Library Function Registration and Call Flow**

The C implementation uses both static function naming conventions and dynamic registration through `RegisterNatives()` to demonstrate different JNI binding approaches.

Sources: [demo_apk/app/src/main/cpp/native-lib.c:38-56](), [demo_apk/app/src/main/cpp/native-lib.c:62-116]()

### C++ Implementation (native-lib.cpp)

The C++ implementation provides equivalent functionality using modern C++ syntax and automatic type handling.

```mermaid
flowchart TD
    subgraph "JNI_OnLoad Registration (C++)"
        ONLOADCPP["JNI_OnLoad (extern C)"]
        GETENV_CPP["vm->GetEnv(JNI_VERSION_1_6)"]
        FINDCLASS_CPP["env->FindClass('com/evilpan/demoapk/Facade')"]
        REGISTER_CPP["env->RegisterNatives(methods[])"]
    end
    
    subgraph "Dynamic Methods (C++)"
        CPPDYN1["cpp_dynamic1"]
        CPPDYN2["cpp_dynamic2"]
        CPPDYN3["cpp_dynamic3"]
    end
    
    subgraph "Static Methods (C++)"
        CPPSTRING["Java_com_evilpan_demoapk_FacadeCpp_stringFromJNI"]
        CPPOVERLOAD1["Java_com_evilpan_demoapk_FacadeCpp_testOverload__"]
        CPPOVERLOAD2["Java_com_evilpan_demoapk_FacadeCpp_testOverload__I"]
        CPPOVERLOAD3["Java_com_evilpan_demoapk_FacadeCpp_testOverload__JFD"]
        CPPSTATIC["Java_com_evilpan_demoapk_FacadeCpp_testStatic"]
        CPPCLASS["Java_com_evilpan_demoapk_FacadeCpp_testClass"]
        CPPARRAY["Java_com_evilpan_demoapk_FacadeCpp_testArray"]
    end
    
    subgraph "Helper Functions (C++)"
        ENCODE_CPP["encode(JNIEnv*, jstring)"]
    end
    
    ONLOADCPP --> GETENV_CPP
    GETENV_CPP --> FINDCLASS_CPP
    FINDCLASS_CPP --> REGISTER_CPP
    
    REGISTER_CPP --> CPPDYN1
    REGISTER_CPP --> CPPDYN2
    REGISTER_CPP --> CPPDYN3
    
    CPPDYN1 --> ENCODE_CPP
    CPPDYN2 --> ENCODE_CPP
    CPPDYN3 --> ENCODE_CPP
```

**C++ Native Library Function Registration and Call Flow**

The C++ implementation demonstrates the same JNI patterns as the C version but uses C++ syntax, testing the extraction tool's ability to handle both language variants.

Sources: [demo_apk/app/src/main/cpp/native-lib.cpp:39-52](), [demo_apk/app/src/main/cpp/native-lib.cpp:59-114]()

## JNI Pattern Coverage

The demo application implements a comprehensive set of JNI patterns to validate the extraction tool's capabilities.

| Pattern Type | C Implementation | C++ Implementation | Purpose |
|--------------|------------------|-------------------|---------|
| Static Registration | `Java_com_evilpan_demoapk_FacadeC_*` | `Java_com_evilpan_demoapk_FacadeCpp_*` | Traditional JNI naming convention |
| Dynamic Registration | `c_dynamic1`, `c_dynamic2`, `c_dynamic3` | `cpp_dynamic1`, `cpp_dynamic2`, `cpp_dynamic3` | Runtime method binding |
| Method Overloading | `testOverload__`, `testOverload__I`, `testOverload__JFD` | Same pattern | Name mangling for overloaded methods |
| Static Methods | `testStatic` with `jclass` parameter | Same pattern | Class-level method calls |
| Instance Methods | Methods with `jobject thiz` parameter | Same pattern | Object instance method calls |
| Complex Parameters | `testClass(jobject context)` | Same pattern | Object parameter passing |
| Array Parameters | `testArray(jintArray input)` | Same pattern | Array handling |
| Callbacks | `static_callback` invocation | Same pattern | Native-to-Java callbacks |

Sources: [demo_apk/app/src/main/cpp/native-lib.c:48-52](), [demo_apk/app/src/main/cpp/native-lib.cpp:42-46](), [demo_apk/app/src/main/cpp/native-lib.c:62-116](), [demo_apk/app/src/main/cpp/native-lib.cpp:59-114]()

## Method Registration Analysis

The demo application uses two primary JNI method registration techniques that the extraction tool must identify and process correctly.

### Static Registration Methods

Static registration follows the JNI naming convention where method names are constructed using the pattern:
`Java_<package_name>_<class_name>_<method_name>`

```mermaid
graph LR
    subgraph "Static Method Naming Pattern"
        JAVA["Java_"]
        PKG["com_evilpan_demoapk_"]
        CLASS["FacadeC_" ]
        METHOD["stringFromJNI"]
    end
    
    subgraph "Overloaded Method Naming"
        BASE["testOverload"]
        MANGLE1["testOverload__"]
        MANGLE2["testOverload__I"]
        MANGLE3["testOverload__JFD"]
    end
    
    JAVA --> PKG
    PKG --> CLASS
    CLASS --> METHOD
    
    BASE --> MANGLE1
    BASE --> MANGLE2
    BASE --> MANGLE3
```

**JNI Static Method Naming Convention and Overload Mangling**

Sources: [demo_apk/app/src/main/cpp/native-lib.c:62-85](), [demo_apk/app/src/main/cpp/native-lib.cpp:59-83]()

### Dynamic Registration Methods

Dynamic registration occurs in the `JNI_OnLoad` function using the `RegisterNatives` API, mapping Java method names to native function pointers.

```mermaid
sequenceDiagram
    participant JVM as "Java Virtual Machine"
    participant ONLOAD as "JNI_OnLoad"
    participant ENV as "JNIEnv"
    participant FACADE as "Facade Class"
    
    JVM->>ONLOAD: "Library load event"
    ONLOAD->>ENV: "GetEnv(JNI_VERSION_1_6)"
    ENV-->>ONLOAD: "JNIEnv* env"
    ONLOAD->>ENV: "FindClass('com/evilpan/demoapk/Facade')"
    ENV-->>ONLOAD: "jclass cls"
    ONLOAD->>ENV: "RegisterNatives(cls, methods[], count)"
    ENV->>FACADE: "Bind native functions"
    ONLOAD-->>JVM: "JNI_VERSION_1_6"
```

**Dynamic JNI Method Registration Sequence**

The `JNINativeMethod` array structure maps Java method signatures to native function pointers:

- `cDynamic1`: `(Ljava/lang/String;)Ljava/lang/String;` → `c_dynamic1`
- `cDynamic2`: `(Ljava/lang/String;)Ljava/lang/String;` → `c_dynamic2`  
- `cDynamic3`: `(Ljava/lang/String;)Ljava/lang/String;` → `c_dynamic3`

Sources: [demo_apk/app/src/main/cpp/native-lib.c:48-54](), [demo_apk/app/src/main/cpp/native-lib.cpp:42-50]()

## Signature Types and Parameter Validation

The demo application exercises various JNI signature patterns to ensure the extraction tool correctly identifies parameter types and return values.

| Method Signature | JNI Type Signature | Native Parameters | Purpose |
|------------------|-------------------|-------------------|---------|
| `stringFromJNI()` | `()Ljava/lang/String;` | `JNIEnv*, jobject` | Basic string return |
| `testOverload()` | `()I` | `JNIEnv*, jobject` | No parameters, int return |
| `testOverload(int)` | `(I)I` | `JNIEnv*, jobject, jint` | Single primitive parameter |
| `testOverload(long, float, double)` | `(JFD)I` | `JNIEnv*, jobject, jlong, jfloat, jdouble` | Multiple primitive types |
| `testStatic(int)` | `(I)I` | `JNIEnv*, jclass, jint` | Static method (jclass vs jobject) |
| `testClass(Object)` | `(Ljava/lang/Object;)I` | `JNIEnv*, jobject, jobject` | Object parameter |
| `testArray(int[])` | `([I)V` | `JNIEnv*, jobject, jintArray` | Array parameter |

Sources: [demo_apk/app/src/main/cpp/native-lib.c:68-116](), [demo_apk/app/src/main/cpp/native-lib.cpp:66-114]()

## Usage in Testing Pipeline

The demo application serves as a validation mechanism in the automated testing pipeline, providing a known set of JNI methods for extraction verification.

The application build process generates:
- `app-debug.apk`: Complete APK package
- Native libraries (`.so` files) containing JNI implementations  
- DEX bytecode with Java method declarations

These artifacts are processed by the extraction tool to generate `signature.json`, which is then validated against expected results to ensure the tool correctly identifies all JNI patterns implemented in the demo application.

Sources: [demo_apk/app/src/main/java/com/evilpan/demoapk/MainActivity.java:16-30]()

---

# Page: Setup and Configuration

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headers/README.md](headers/README.md)
- [headers/jni.h](headers/jni.h)
- [requirements.txt](requirements.txt)

</details>



This document provides installation instructions, dependency requirements, and configuration steps for the JNI Helper toolkit. It covers the essential setup needed to use the core extraction tool `extract_jni.py` and configure JNI headers for various reverse engineering platforms.

For detailed information about specific tool plugins, see [Reverse Engineering Tool Plugins](#3). For development workflow setup, see [Development and Testing](#4).

## System Requirements

The JNI Helper toolkit requires a Python 3 environment and access to Android APK files for analysis. The system supports multiple reverse engineering platforms and can be deployed on Windows, Linux, and macOS.

```mermaid
graph TB
    subgraph "Runtime Environment"
        Python3["Python 3.x Runtime"]
        OS["Operating System<br/>Windows/Linux/macOS"]
    end
    
    subgraph "Python Dependencies"
        androguard["androguard<br/>APK Analysis Library"]
        rich["rich<br/>Terminal Output Formatting"]
        pyelftools["pyelftools<br/>ELF Binary Parsing"]
    end
    
    subgraph "Target Analysis Tools"
        Ghidra["Ghidra NSA Tool"]
        IDA["IDA Pro Disassembler"]
        BinNinja["Binary Ninja Platform"]
        Radare2["Radare2 Framework"]
    end
    
    subgraph "Input Files"
        APK["Android APK Files"]
        SO["Native Libraries (.so)"]
    end
    
    Python3 --> androguard
    Python3 --> rich
    Python3 --> pyelftools
    
    androguard --> APK
    pyelftools --> SO
    
    Python3 --> Ghidra
    Python3 --> IDA
    Python3 --> BinNinja
    Python3 --> Radare2
```

**Setup Dependencies Architecture**

Sources: [requirements.txt:1-4](), [headers/README.md:6-42]()

## Python Dependencies Installation

The toolkit requires three core Python libraries specified in `requirements.txt`. These dependencies provide APK analysis capabilities and terminal output formatting.

| Dependency | Purpose | Key Functionality |
|------------|---------|-------------------|
| `androguard` | Android APK analysis | DEX bytecode parsing, APK structure analysis |
| `rich` | Terminal output formatting | Colored console output, progress indicators |
| `pyelftools` | ELF binary parsing | Native library (.so) symbol extraction |

### Installation Steps

Install all dependencies using pip:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install androguard rich pyelftools
```

### Dependency Verification

Verify the installation by checking import capabilities:

```python
import androguard
import rich
from elftools.elf.elffile import ELFFile
```

Sources: [requirements.txt:1-4]()

## JNI Headers Configuration

The `headers/jni.h` file provides comprehensive JNI type definitions and function declarations required by reverse engineering tools. This header enables proper type recognition and function signature application across different analysis platforms.

```mermaid
flowchart LR
    subgraph "JNI Header Structure"
        TYPES["JNI Type Definitions<br/>jint, jlong, jobject"]
        CONSTS["JNI Constants<br/>JNI_OK, JNI_ERR"]
        STRUCTS["JNI Structures<br/>JNINativeInterface_"]
        FUNCS["JNI Function Pointers<br/>GetMethodID, CallObjectMethod"]
    end
    
    subgraph "Tool Integration"
        GhidraParser["Ghidra C Parser<br/>File -> Parse C Source"]
        IDAParser["IDA Header Parser<br/>File -> Load -> Parse C Header"]
        BinjaTypes["Binary Ninja TypeParser<br/>Header Integration"]
        R2Types["Radare2 Type System<br/>to command"]
    end
    
    TYPES --> GhidraParser
    CONSTS --> GhidraParser
    STRUCTS --> GhidraParser
    FUNCS --> GhidraParser
    
    TYPES --> IDAParser
    STRUCTS --> IDAParser
    
    TYPES --> BinjaTypes
    STRUCTS --> BinjaTypes
    
    TYPES --> R2Types
    STRUCTS --> R2Types
```

**JNI Header Integration Flow**

### Core JNI Type Definitions

The header defines essential JNI types used throughout the toolkit:

- **Primitive Types**: `jint`, `jlong`, `jbyte`, `jboolean`, `jchar`, `jshort`, `jfloat`, `jdouble`
- **Reference Types**: `jobject`, `jclass`, `jstring`, `jarray` and array variants
- **System Types**: `JNIEnv`, `JavaVM`, `jmethodID`, `jfieldID`
- **Constants**: `JNI_OK`, `JNI_ERR`, `JNI_VERSION_1_8`

### Platform-Specific Configurations

The header includes compatibility definitions for different platforms:

- **Windows**: `JNIEXPORT`, `JNIIMPORT`, `JNICALL` calling conventions [headers/jni.h:28-30]()
- **Binary Ninja**: Special typedef handling for `__int64` and `va_list` [headers/jni.h:32-45]()
- **Cross-platform**: C++ and C compatibility through conditional compilation [headers/jni.h:52-121]()

Sources: [headers/jni.h:1-1965](), [headers/README.md:1-44]()

## Tool-Specific Setup

Each reverse engineering platform requires specific configuration steps to properly load and utilize the JNI headers.

### Ghidra Configuration

Ghidra uses its C source parser to load JNI type definitions:

1. **Load Header**: File → Parse C Source
2. **Parse Options**: Use the following compiler definitions:
   ```
   -D_X86_ -D__STDC__ -D_GNU_SOURCE -D__WORDSIZE=64
   -Dva_list=void * -D__DO_NOT_DEFINE_COMPILE -D_Complex
   -D_WCHAR_T -D__NO_STRING_INLINES -D__signed__
   -D__extension__="" -D_Bool="bool" -D__GLIBC_HAVE_LONG_LONG=1
   ```

### IDA Pro Configuration

IDA Pro provides direct C header file parsing:

1. **Load Header**: File → Load File → Parse C Header File
2. **Select File**: Choose `headers/jni.h`
3. **Apply Types**: Types are automatically applied to function signatures

### Binary Ninja Configuration

Binary Ninja integrates through its TypeParser system:

1. **Header Integration**: The header includes specific Binary Ninja compatibility fixes
2. **Type Application**: JNI types are applied through the plugin's TypeParser integration
3. **Compilation Flags**: Use `-fdeclspec -x c -std=c99` for proper parsing

### Radare2 Configuration

Radare2 loads types through its type system commands:

1. **Load Types**: Use `to <path>` command to load from C header
2. **Alternative**: Use the specialized `r2/jni.h` variant for better compatibility
3. **Verify Loading**: Check loaded types with type system commands

Sources: [headers/README.md:6-44]()

## Environment Verification

After completing the setup, verify the installation by running basic functionality tests:

### Core Dependencies Test

```python
# Test androguard APK analysis capability
from androguard.core.bytecodes.apk import APK

# Test rich terminal output
from rich.console import Console
console = Console()

# Test pyelftools ELF parsing
from elftools.elf.elffile import ELFFile
```

### JNI Header Integration Test

For each configured reverse engineering tool:

1. **Ghidra**: Verify JNI types appear in the Data Type Manager
2. **IDA Pro**: Check that JNI function signatures are recognized  
3. **Binary Ninja**: Confirm JNI types are available in the type system
4. **Radare2**: Validate types are loaded with `t` command

### Extraction Tool Test

Verify the core extraction functionality:

```bash
python extract_jni.py --help
```

This should display the command-line options for the JNI signature extraction tool.

Sources: [requirements.txt:1-4](), [headers/jni.h:1-1965]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headers/jni.h](headers/jni.h)
- [requirements.txt](requirements.txt)

</details>



This document covers the software dependencies, system requirements, and prerequisite components needed to run the JNI Helper toolkit. This includes Python package dependencies for APK analysis and JNI header files for reverse engineering tool integration.

For information about setting up JNI headers and type definitions specifically for reverse engineering tools, see [JNI Headers and Type Definitions](#5.2).

## Python Dependencies

The JNI Helper toolkit requires three core Python packages defined in [requirements.txt:1-4](). These dependencies provide essential functionality for Android APK analysis, binary parsing, and terminal output formatting.

| Package | Purpose | Usage Context |
|---------|---------|---------------|
| `androguard` | Android APK analysis and DEX parsing | Primary tool for extracting Java native method signatures |
| `rich` | Enhanced terminal output and formatting | User interface improvements for CLI tools |
| `pyelftools` | ELF binary file parsing | Analysis of native `.so` libraries within APK files |

**Dependency Architecture**

```mermaid
graph TD
    subgraph "Python Runtime Environment"
        PYTHON["python3"]
    end
    
    subgraph "Core Dependencies"
        AG["androguard"]
        RICH["rich"] 
        ELF["pyelftools"]
    end
    
    subgraph "Analysis Targets"
        APK["Android APK Files"]
        DEX["DEX Bytecode"]
        SO["Native .so Libraries"]
    end
    
    subgraph "JNI Helper Components"
        EXTRACT["extract_jni.py"]
        PLUGINS["RE Tool Plugins"]
    end
    
    PYTHON --> AG
    PYTHON --> RICH
    PYTHON --> ELF
    
    AG --> APK
    AG --> DEX
    ELF --> SO
    
    AG --> EXTRACT
    RICH --> EXTRACT
    ELF --> EXTRACT
    
    EXTRACT --> PLUGINS
    
    APK --> DEX
    APK --> SO
```

Sources: [requirements.txt:1-4]()

## JNI Header Files

The toolkit includes comprehensive JNI header definitions in [headers/jni.h:1-1965]() that provide type definitions and function declarations for the Java Native Interface. These headers enable proper type mapping between Java and native code across different reverse engineering platforms.

**JNI Type System**

```mermaid
graph LR
    subgraph "Primitive Types"
        JINT["jint (long)"]
        JLONG["jlong (__int64)"]
        JBYTE["jbyte (signed char)"]
        JBOOLEAN["jboolean (unsigned char)"]
        JCHAR["jchar (unsigned short)"]
        JSHORT["jshort (short)"]
        JFLOAT["jfloat (float)"]
        JDOUBLE["jdouble (double)"]
    end
    
    subgraph "Object Types"
        JOBJECT["jobject"]
        JCLASS["jclass"]
        JSTRING["jstring"]
        JTHROWABLE["jthrowable"]
    end
    
    subgraph "Array Types"
        JARRAY["jarray"]
        JINTARRAY["jintArray"]
        JBYTEARRAY["jbyteArray"]
        JOBJECTARRAY["jobjectArray"]
    end
    
    subgraph "Function Identifiers"
        JMETHODID["jmethodID"] 
        JFIELDID["jfieldID"]
    end
    
    JOBJECT --> JCLASS
    JOBJECT --> JSTRING
    JOBJECT --> JTHROWABLE
    JOBJECT --> JARRAY
    
    JARRAY --> JINTARRAY
    JARRAY --> JBYTEARRAY
    JARRAY --> JOBJECTARRAY
```

### Key JNI Definitions

The header file provides essential type definitions and constants used throughout the JNI Helper system:

**Core Type Definitions** [headers/jni.h:48-68]():
- `jint` mapped to `long` for 32-bit integers
- `jlong` mapped to `__int64` for 64-bit integers  
- `jbyte` mapped to `signed char` for byte values
- `jboolean` with constants `JNI_FALSE` (0) and `JNI_TRUE` (1)

**Function Interface Structure** [headers/jni.h:219-773]():
The `JNINativeInterface_` struct defines function pointers for all JNI operations including:
- Object creation and manipulation
- Method and field access
- Array operations
- String handling
- Exception management

**Binary Ninja Compatibility** [headers/jni.h:32-45]():
Special preprocessor definitions ensure compatibility with Binary Ninja's type parser:
- Custom `__int64` typedef for 64-bit integer support
- `va_list` and variadic argument macros
- Compiler-specific decorations (`-fdeclspec -x c -std=c99`)

Sources: [headers/jni.h:1-24](), [headers/jni.h:48-68](), [headers/jni.h:32-45](), [headers/jni.h:219-773]()

## Runtime Dependencies

The JNI Helper toolkit operates within a multi-language environment requiring coordination between Python analysis tools and reverse engineering platforms.

**Runtime Dependency Flow**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant PY as "Python Environment"
    participant AG as "androguard"
    participant ELF as "pyelftools"
    participant HEADERS as "headers/jni.h"
    participant TOOLS as "RE Tools"
    
    DEV->>PY: "Install requirements.txt"
    PY->>AG: "Import androguard package"
    PY->>ELF: "Import pyelftools package" 
    
    DEV->>AG: "Analyze APK file"
    AG-->>ELF: "Extract .so libraries"
    ELF-->>AG: "Parse ELF symbols"
    
    AG->>HEADERS: "Generate JNI signatures"
    HEADERS->>TOOLS: "Apply type definitions"
    TOOLS-->>DEV: "Enhanced analysis"
```

### System Requirements

**Python Environment**:
- Python 3.x interpreter
- Package management via `pip` or equivalent
- Standard library modules for multiprocessing and JSON handling

**Development Dependencies**:
- Access to Android APK files for analysis
- One or more supported reverse engineering tools:
  - Ghidra (free, NSA-developed)
  - IDA Pro (commercial disassembler) 
  - Binary Ninja (modern RE platform)
  - Radare2 (open source framework)

**Platform Compatibility**:
The toolkit supports cross-platform operation with platform-specific considerations in [headers/jni.h:28-30]():
- Windows: `JNIEXPORT __declspec(dllexport)`, `JNIIMPORT __declspec(dllimport)`
- Calling convention: `JNICALL __stdcall`
- 64-bit integer handling via `__int64` typedef

Sources: [requirements.txt:1-4](), [headers/jni.h:28-30](), [headers/jni.h:34-35]()

## Installation Prerequisites

Before using the JNI Helper toolkit, ensure the following components are properly configured:

1. **Python Package Installation**:
   ```bash
   pip install -r requirements.txt
   ```

2. **JNI Header Availability**:
   The [headers/jni.h]() file must be accessible to reverse engineering tools for type parsing and signature application.

3. **Reverse Engineering Tool Configuration**:
   Each supported tool requires specific setup procedures documented in their respective plugin sections (see [Reverse Engineering Tool Plugins](#3)).

The dependency architecture ensures that core analysis functionality (`androguard`, `pyelftools`) remains separated from presentation layers (`rich`) while maintaining consistent JNI type definitions across all supported reverse engineering platforms.

Sources: [requirements.txt:1-4](), [headers/jni.h:1-1965]()

---

# Page: JNI Headers and Type Definitions

# JNI Headers and Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headers/README.md](headers/README.md)

</details>



This document covers the JNI header files and type definitions that enable the JNI Helper toolkit to provide accurate type information to reverse engineering tools. These headers define the standard JNI data types, function signatures, and calling conventions that are essential for proper analysis of Android native libraries.

The headers serve as a bridge between the extracted JNI signatures from `extract_jni.py` and the type systems of various reverse engineering platforms. For information about the core extraction process, see [Core Extraction Tool](#2). For tool-specific plugin implementations, see [Reverse Engineering Tool Plugins](#3).

## Header File Organization

The JNI Helper toolkit includes standardized header files that define JNI types and structures for consistent use across different reverse engineering tools. These headers are located in the `headers/` directory and provide the foundational type definitions needed for accurate native code analysis.

**JNI Type System Integration**
```mermaid
graph TB
    subgraph "Standard JNI Types"
        JINT["jint"]
        JLONG["jlong"] 
        JSTRING["jstring"]
        JOBJECT["jobject"]
        JARRAY["jarray"]
    end
    
    subgraph "Header Files"
        JNI_H["jni.h"]
        R2_JNI["r2/jni.h"]
        HEADERS_DIR["headers/"]
    end
    
    subgraph "Tool-Specific Integration"
        GHIDRA_PARSE["Ghidra Parse C Source"]
        IDA_HEADER["IDA Parse C Header"]
        R2_TYPES["Radare2 Type Loading"]
        BINJA_TYPES["Binary Ninja TypeParser"]
    end
    
    JINT --> JNI_H
    JLONG --> JNI_H
    JSTRING --> JNI_H
    JOBJECT --> JNI_H
    JARRAY --> JNI_H
    
    JNI_H --> HEADERS_DIR
    R2_JNI --> HEADERS_DIR
    
    HEADERS_DIR --> GHIDRA_PARSE
    HEADERS_DIR --> IDA_HEADER
    R2_JNI --> R2_TYPES
    HEADERS_DIR --> BINJA_TYPES
```

Sources: [headers/README.md:1-45]()

## Tool-Specific Configuration

Each reverse engineering tool requires specific configuration and parsing options to properly interpret the JNI header files and type definitions.

### Ghidra Configuration

Ghidra uses its "Parse C Source" functionality to load JNI type definitions. The parsing requires specific preprocessor definitions to handle platform-specific types and compiler extensions.

**Ghidra Parse Options**
```mermaid
graph LR
    subgraph "Ghidra Parser Input"
        MENU["File -> Parse C Source"]
        HEADERS["JNI Header Files"]
    end
    
    subgraph "Required Parse Options"
        X86["-D_X86_"]
        STDC["-D__STDC__"]
        GNU["-D_GNU_SOURCE"]
        WORDSIZE["-D__WORDSIZE=64"]
        VA_LIST["-Dva_list=void *"]
        NO_COMPILE["-D__DO_NOT_DEFINE_COMPILE"]
        COMPLEX["-D_Complex"]
        WCHAR["-D_WCHAR_T"]
        NO_INLINES["-D__NO_STRING_INLINES"]
        SIGNED["-D__signed__"]
        EXTENSION["-D__extension__=\"\""]
        BOOL["-D_Bool=\"bool\""]
        LONG_LONG["-D__GLIBC_HAVE_LONG_LONG=1"]
        SIGSET["-D__need_sigset_t"]
        ALIGNED["-Daligned_u64=uint64_t"]
    end
    
    MENU --> HEADERS
    HEADERS --> X86
    HEADERS --> STDC  
    HEADERS --> GNU
    HEADERS --> WORDSIZE
    HEADERS --> VA_LIST
    HEADERS --> NO_COMPILE
    HEADERS --> COMPLEX
    HEADERS --> WCHAR
    HEADERS --> NO_INLINES
    HEADERS --> SIGNED
    HEADERS --> EXTENSION
    HEADERS --> BOOL
    HEADERS --> LONG_LONG
    HEADERS --> SIGSET
    HEADERS --> ALIGNED
```

The complete set of parse options ensures compatibility with GCC extensions and platform-specific definitions commonly found in JNI headers.

Sources: [headers/README.md:6-28]()

### IDA Pro Integration

IDA Pro provides straightforward header file loading through its file menu system, requiring minimal configuration compared to other tools.

| Tool Function | Menu Path | File Type |
|---------------|-----------|-----------|
| Load JNI Headers | File → Load File → Parse C Header File | `.h` files |
| Apply Type Info | Automatic after parsing | JNI function signatures |

Sources: [headers/README.md:30-32]()

### Radare2 Type Loading

Radare2 uses its type system commands to load JNI definitions, with specific support for the custom `r2/jni.h` header file optimized for Radare2's type parser.

**Radare2 Type Commands**
```mermaid
graph TD
    subgraph "Radare2 Type System"
        TO_CMD["to command"]
        TO_DASH["to - (open editor)"]
        TO_PATH["to <path> (load from header)"]
        TOS_PATH["tos <path> (load from Sdb)"]
    end
    
    subgraph "JNI Header Sources"
        R2_JNI_H["r2/jni.h"]
        STANDARD_H["Standard jni.h"]
        SDB_DB["Parsed Sdb database"]
    end
    
    TO_PATH --> R2_JNI_H
    TO_PATH --> STANDARD_H
    TOS_PATH --> SDB_DB
    
    R2_JNI_H --> TO_CMD
```

The Radare2-specific `r2/jni.h` file provides optimized type definitions that work better with Radare2's type parser than standard JNI headers.

Sources: [headers/README.md:34-44]()

## Type Definition Mapping

The JNI Helper toolkit maintains consistent type mappings across all supported reverse engineering tools to ensure accurate analysis results.

### Core JNI Type Mappings

| JNI Type | C/C++ Equivalent | Size (bits) | Description |
|----------|------------------|-------------|-------------|
| `jboolean` | `unsigned char` | 8 | Java boolean type |
| `jbyte` | `signed char` | 8 | Java byte type |
| `jchar` | `unsigned short` | 16 | Java char type |
| `jshort` | `short` | 16 | Java short type |
| `jint` | `int` | 32 | Java int type |
| `jlong` | `long long` | 64 | Java long type |
| `jfloat` | `float` | 32 | Java float type |
| `jdouble` | `double` | 64 | Java double type |

### Reference Type Mappings

| JNI Type | Description | Usage |
|----------|-------------|-------|
| `jobject` | Generic Java object reference | Base type for all Java objects |
| `jclass` | Java class object reference | Class metadata and reflection |
| `jstring` | Java string object reference | String handling in native code |
| `jarray` | Generic Java array reference | Base type for all Java arrays |
| `jobjectArray` | Java object array reference | Arrays of Java objects |
| `jbooleanArray` | Java boolean array reference | Primitive boolean arrays |
| `jbyteArray` | Java byte array reference | Primitive byte arrays |

## Usage Across Reverse Engineering Tools

The header files and type definitions integrate differently with each reverse engineering platform, but maintain consistent JNI semantics across all tools.

**Cross-Tool Type Integration Flow**
```mermaid
sequenceDiagram
    participant Extract as "extract_jni.py"
    participant Headers as "JNI Headers"
    participant Ghidra as "Ghidra Plugin"
    participant IDA as "IDA Plugin"
    participant R2 as "Radare2 Plugin"
    participant BN as "Binary Ninja Plugin"
    
    Extract->>Headers: Reference standard JNI types
    Headers->>Ghidra: Parse C Source with defines
    Headers->>IDA: Load C Header File
    Headers->>R2: Load r2/jni.h via 'to' command
    Headers->>BN: TypeParser integration
    
    Note over Ghidra,BN: All tools receive consistent<br/>JNI type definitions
    
    Ghidra-->>Extract: Apply function signatures
    IDA-->>Extract: Apply type information
    R2-->>Extract: Apply type commands
    BN-->>Extract: Update function types
```

This integration ensures that JNI function signatures extracted by the core tool are consistently applied across all supported reverse engineering platforms, regardless of their internal type system implementations.

Sources: [headers/README.md:1-45]()

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_apk/.idea/other.xml](demo_apk/.idea/other.xml)
- [demo_apk/app/build.gradle.kts](demo_apk/app/build.gradle.kts)

</details>



This document covers the project organization, build configuration, and development environment setup for the JNI Helper toolkit. It focuses on the structural aspects of the codebase and how different components are organized and built together.

For installation and dependency management, see [Dependencies and Requirements](#5.1). For development workflow and CI/CD processes, see [CI/CD Pipeline](#4.1).

## Project Organization

The JNI Helper repository follows a modular structure that separates the core extraction functionality from the various tool plugins and supporting components.

```mermaid
graph TD
    subgraph "Root Directory"
        ROOT["/"]
        EXTRACT["extract_jni.py"]
        REQ["requirements.txt"]
        README["README.md"]
    end
    
    subgraph "Plugin Directory"
        PLUGINS["/plugins/"]
        IDA["ida_jni_helper.py"]
        GHIDRA["ghidra_jni_helper.py"]
        BINJA["binja_jni_helper.py"]
        R2["r2_jni_helper.py"]
    end
    
    subgraph "Demo APK Project"
        DEMO["/demo_apk/"]
        APP["/demo_apk/app/"]
        GRADLE["build.gradle.kts"]
        CMAKE["CMakeLists.txt"]
        JAVA["/src/main/java/"]
        CPP["/src/main/cpp/"]
    end
    
    subgraph "Headers Directory"
        HEADERS["/headers/"]
        JNI_H["jni.h"]
        GHIDRA_H["ghidra_jni.h"]
        IDA_H["ida_jni.h"]
        BINJA_H["binja_jni.h"]
    end
    
    subgraph "CI/CD Configuration"
        GH_ACTIONS["/.github/workflows/"]
        BUILD_YML["build.yml"]
    end
    
    ROOT --> EXTRACT
    ROOT --> PLUGINS
    ROOT --> DEMO
    ROOT --> HEADERS
    ROOT --> GH_ACTIONS
    
    PLUGINS --> IDA
    PLUGINS --> GHIDRA
    PLUGINS --> BINJA
    PLUGINS --> R2
    
    DEMO --> APP
    APP --> GRADLE
    APP --> CMAKE
    APP --> JAVA
    APP --> CPP
    
    HEADERS --> JNI_H
    HEADERS --> GHIDRA_H
    HEADERS --> IDA_H
    HEADERS --> BINJA_H
    
    GH_ACTIONS --> BUILD_YML
```

Sources: [demo_apk/app/build.gradle.kts:1-52](), [demo_apk/.idea/other.xml:1-340]()

## Demo APK Build Configuration

The demo APK serves as a test case for the JNI extraction functionality and provides a concrete example of Android application with native code components.

### Android Application Configuration

The demo APK is configured as a standard Android application with native code support:

```mermaid
graph LR
    subgraph "Android Build Configuration"
        APP_CONFIG["applicationId: com.evilpan.demoapk"]
        API_CONFIG["compileSdk: 33<br/>minSdk: 24<br/>targetSdk: 33"]
        VERSION["versionCode: 1<br/>versionName: 1.0"]
    end
    
    subgraph "Native Build System"
        CMAKE_CONFIG["CMake 3.22.1"]
        CMAKE_PATH["CMakeLists.txt path"]
        NATIVE_LIB["Native Libraries"]
    end
    
    subgraph "Build Features"
        VIEW_BINDING["viewBinding: true"]
        JAVA_COMPAT["Java 1.8 compatibility"]
        MINIMAL_DEPS["Minimal dependencies"]
    end
    
    APP_CONFIG --> CMAKE_CONFIG
    API_CONFIG --> CMAKE_PATH
    VERSION --> NATIVE_LIB
    
    CMAKE_CONFIG --> VIEW_BINDING
    CMAKE_PATH --> JAVA_COMPAT
    NATIVE_LIB --> MINIMAL_DEPS
```

Key configuration details from [demo_apk/app/build.gradle.kts:1-52]():

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `namespace` | `com.evilpan.demoapk` | Application package identifier |
| `compileSdk` | 33 | Android API level for compilation |
| `minSdk` | 24 | Minimum supported Android version |
| `targetSdk` | 33 | Target Android API level |
| `externalNativeBuild.cmake.version` | 3.22.1 | CMake version for native builds |
| `externalNativeBuild.cmake.path` | `src/main/cpp/CMakeLists.txt` | Native build configuration |

Sources: [demo_apk/app/build.gradle.kts:5-37]()

### Build Types and Optimization

The build configuration includes standard Android build types with minimal optimization to ensure clear JNI signatures for testing:

- **Debug Build**: Default configuration for development and testing
- **Release Build**: Configured with `isMinifyEnabled = false` to preserve native function signatures
- **ProGuard**: Disabled to maintain clear JNI method names for extraction

Sources: [demo_apk/app/build.gradle.kts:19-27]()

## IDE Configuration and Development Environment

The project includes comprehensive IDE configuration for Android Studio and IntelliJ IDEA to support development across different Android device targets.

### Device Selection Configuration

The IDE configuration maintains a comprehensive list of Android device profiles for testing:

```mermaid
graph TD
    subgraph "Device Categories"
        PHONES["Phones"]
        TABLETS["Tablets"]
        WEARABLES["Wearables"]
        FOLDABLES["Foldables"]
    end
    
    subgraph "Manufacturer Coverage"
        GOOGLE["Google Pixel Series"]
        SAMSUNG["Samsung Galaxy Series"]
        MOTOROLA["Motorola Devices"]
        FUJITSU["Fujitsu Devices"]
        SHARP["Sharp Devices"]
        LENOVO["Lenovo Devices"]
    end
    
    subgraph "API Level Coverage"
        API_27["API Level 27"]
        API_28_31["API Levels 28-31"]
        API_32_34["API Levels 32-34"]
    end
    
    PHONES --> GOOGLE
    TABLETS --> SAMSUNG
    WEARABLES --> GOOGLE
    FOLDABLES --> SAMSUNG
    
    GOOGLE --> API_32_34
    SAMSUNG --> API_28_31
    MOTOROLA --> API_27
```

The device selection includes modern Android devices spanning API levels 27-34, ensuring compatibility testing across different Android versions and form factors.

Sources: [demo_apk/.idea/other.xml:1-340]()

### Supported Device Profiles

The configuration includes profiles for various device types:

| Device Type | Examples | API Levels | Screen Densities |
|-------------|----------|------------|------------------|
| Phones | Pixel 6-9 series, Galaxy S20-S24 | 29-34 | 420-600 dpi |
| Tablets | Galaxy Tab S8, Pixel Tablet | 33-34 | 320-340 dpi |
| Foldables | Pixel Fold, Galaxy Z Fold5 | 33-34 | 390-420 dpi |
| Wearables | Pixel Watch | 30 | 320 dpi |

Sources: [demo_apk/.idea/other.xml:39-340]()

## Build System Integration

The build system integrates with the overall JNI Helper toolkit through automated workflows and dependency management.

### Native Build Integration

The CMake configuration enables native code compilation and JNI library generation:

```mermaid
sequenceDiagram
    participant GRADLE as "Gradle Build"
    participant CMAKE as "CMake System"
    participant NDK as "Android NDK"
    participant APK as "APK Output"
    participant EXTRACT as "extract_jni.py"
    
    GRADLE->>CMAKE: Configure native build
    NOTE over CMAKE: CMakeLists.txt processing
    CMAKE->>NDK: Compile native sources
    NDK->>APK: Package native libraries
    APK->>EXTRACT: Input for JNI extraction
    EXTRACT->>EXTRACT: Generate signature.json
    
    Note over GRADLE,CMAKE: External native build configuration
    Note over CMAKE,NDK: Native library compilation
    Note over APK,EXTRACT: JNI signature extraction workflow
```

The build process creates native libraries that contain JNI functions, which are then processed by the extraction tool to generate type signatures for reverse engineering tools.

Sources: [demo_apk/app/build.gradle.kts:32-37]()

### Dependency Management

The demo APK uses minimal dependencies to reduce complexity and ensure clear JNI extraction results:

```mermaid
graph LR
    subgraph "Active Dependencies"
        NONE["No runtime dependencies"]
        TEST_RUNNER["AndroidJUnitRunner"]
    end
    
    subgraph "Commented Dependencies"
        APPCOMPAT["androidx.appcompat"]
        MATERIAL["material design"]
        CONSTRAINT["constraintlayout"]
        JUNIT["junit testing"]
        ESPRESSO["espresso testing"]
    end
    
    NONE --> TEST_RUNNER
    TEST_RUNNER -.-> APPCOMPAT
    TEST_RUNNER -.-> MATERIAL
    TEST_RUNNER -.-> CONSTRAINT
    TEST_RUNNER -.-> JUNIT
    TEST_RUNNER -.-> ESPRESSO
```

The minimal dependency approach ensures that the generated APK contains primarily the native code components needed for JNI extraction testing, without additional complexity from third-party libraries.

Sources: [demo_apk/app/build.gradle.kts:43-51]()

## Development Workflow Integration

The project structure supports a development workflow that integrates build processes with JNI extraction and testing across multiple reverse engineering platforms.

### Build and Test Cycle

```mermaid
flowchart TD
    subgraph "Development Phase"
        CODE_CHANGE["Code Changes"]
        LOCAL_BUILD["Local Build"]
        UNIT_TEST["Unit Testing"]
    end
    
    subgraph "CI/CD Phase"
        PUSH["Git Push"]
        CI_BUILD["CI Build Process"]
        APK_GEN["APK Generation"]
        EXTRACT_RUN["JNI Extraction"]
        PLUGIN_TEST["Plugin Testing"]
    end
    
    subgraph "Validation Phase"
        SIGNATURE_VALID["Signature Validation"]
        TOOL_COMPAT["Tool Compatibility"]
        RELEASE_READY["Release Preparation"]
    end
    
    CODE_CHANGE --> LOCAL_BUILD
    LOCAL_BUILD --> UNIT_TEST
    UNIT_TEST --> PUSH
    
    PUSH --> CI_BUILD
    CI_BUILD --> APK_GEN
    APK_GEN --> EXTRACT_RUN
    EXTRACT_RUN --> PLUGIN_TEST
    
    PLUGIN_TEST --> SIGNATURE_VALID
    SIGNATURE_VALID --> TOOL_COMPAT
    TOOL_COMPAT --> RELEASE_READY
```

The build system ensures that changes to the demo APK automatically trigger the full JNI extraction and plugin testing pipeline, maintaining consistency across all supported reverse engineering tools.

Sources: [demo_apk/app/build.gradle.kts:1-52](), [demo_apk/.idea/other.xml:1-340]()