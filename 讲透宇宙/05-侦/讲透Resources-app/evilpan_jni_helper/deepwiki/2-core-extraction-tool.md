<!-- source: DeepWiki mcp.deepwiki.com · repo evilpan/jni_helper · page 2 Core Extraction Tool · fetched 2026-11-16 -->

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

