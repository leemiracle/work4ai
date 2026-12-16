<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 9 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/jdwplib.py](android_unpinner/jdwplib.py)

</details>



## Purpose and Scope

This section covers advanced technical topics for users who need to understand the internal mechanics of android-unpinner or extend its functionality. The material assumes familiarity with the basic architecture and workflows described in [Architecture](#3).

The advanced topics covered here include:

- **JDWP Protocol Implementation** ([9.1](#9.1)) - Low-level details of the custom Java Debug Wire Protocol client
- **Binary XML Manipulation** ([9.2](#9.2)) - Techniques for parsing and modifying Android's binary AndroidManifest.xml format
- **Additional Scripts** ([9.3](#9.3)) - Auxiliary Frida scripts and customization options

For basic usage patterns and CLI commands, see [Getting Started](#2). For the high-level architecture overview, see [Architecture](#3).

Sources: [android_unpinner/__main__.py:1-470](), [android_unpinner/jdwplib.py:1-494]()

## Gadget Configuration Modes

The Frida gadget can operate in two distinct modes, controlled by the `--listen` flag. Understanding these modes is essential for advanced use cases.

### Configuration Mode Comparison

| Mode | Config File | Behavior | Use Case |
|------|-------------|----------|----------|
| **script-directory** (default) | `gadget_config_file_script_directory` | Automatically loads all `.js` files from `/data/local/tmp/android-unpinner/` | Automated certificate unpinning with built-in scripts |
| **listen** | `gadget_config_file_listen` | Exposes a Frida server that external tools can connect to | Interactive debugging, custom script development, manual instrumentation |

The mode is selected at runtime via the `--listen` flag, which modifies the global `gadget_config_file` variable:

[android_unpinner/__main__.py:297-310]()

```mermaid
flowchart TB
    CLI["CLI Option: --listen"]
    
    subgraph "Configuration Selection"
        CALLBACK["_listen() callback"]
        GLOBAL["Global: gadget_config_file"]
    end
    
    subgraph "Default Mode"
        SCRIPT_DIR["gadget_config_file_script_directory"]
        AUTO_LOAD["Auto-load scripts from<br/>/data/local/tmp/android-unpinner/"]
        BUILTIN["Built-in unpinning scripts"]
    end
    
    subgraph "Listen Mode"
        LISTEN["gadget_config_file_listen"]
        SERVER["Expose Frida server"]
        MANUAL["Connect with frida-tools<br/>or custom clients"]
    end
    
    CLI --> CALLBACK
    CALLBACK -->|"flag=False"| SCRIPT_DIR
    CALLBACK -->|"flag=True"| LISTEN
    SCRIPT_DIR --> GLOBAL
    LISTEN --> GLOBAL
    SCRIPT_DIR --> AUTO_LOAD --> BUILTIN
    LISTEN --> SERVER --> MANUAL
```

**Diagram: Gadget Configuration Mode Selection**

Sources: [android_unpinner/__main__.py:26-27](), [android_unpinner/__main__.py:297-310]()

## Advanced JDWP Injection Workflow

The JDWP-based injection is the core technical innovation enabling non-rooted device operation. This workflow demonstrates how `JDWPClient` coordinates multiple low-level operations to inject Frida.

```mermaid
sequenceDiagram
    participant Main as start_app_on_device()
    participant ADB as adb wrapper
    participant JDWP as JDWPClient
    participant VM as Android VM (JDWP Server)
    
    Main->>ADB: adb shell am set-debug-app -w {package}
    Main->>ADB: adb shell am start -n {activity}
    Note over Main: App starts in suspended state
    
    Main->>ADB: adb shell pidof {package}
    ADB-->>Main: Process ID (pid)
    
    Main->>ADB: adb forward tcp:0 jdwp:{pid}
    ADB-->>Main: local_port
    
    Main->>JDWP: JDWPClient("127.0.0.1", local_port)
    
    JDWP->>VM: HANDSHAKE
    VM-->>JDWP: HANDSHAKE reply
    
    JDWP->>VM: Commands.GET_ID_SIZES
    VM-->>JDWP: IDSizes data
    
    JDWP->>VM: Commands.VERSION
    VM-->>JDWP: Version info
    
    JDWP->>VM: advance_to_breakpoint()<br/>"Landroid/app/Activity;", "onCreate"
    Note over JDWP,VM: Set breakpoint at Activity.onCreate
    
    JDWP->>VM: Commands.RESUME_VM
    Note over VM: VM resumes until breakpoint hit
    
    VM-->>JDWP: EVENT_COMPOSITE (breakpoint hit)
    JDWP-->>Main: thread_id
    
    Main->>JDWP: exec(thread_id, "cp /data/local/tmp/libgadget.so ...")
    JDWP->>VM: get_runtime(thread_id)
    JDWP->>VM: create_string(cmd)
    JDWP->>VM: invoke_method(Runtime.exec)
    VM-->>JDWP: Process object
    JDWP->>VM: invoke_method(Process.waitFor)
    VM-->>JDWP: exit_code
    
    Main->>JDWP: exec(thread_id, "cp /data/local/tmp/libgadget.config.so ...")
    Note over JDWP,VM: Same exec flow
    
    Main->>JDWP: load(thread_id, "/data/data/{package}/libgadget.so")
    JDWP->>VM: get_runtime(thread_id)
    JDWP->>VM: create_string(path)
    JDWP->>VM: invoke_method(Runtime.load)
    Note over VM: Frida gadget loaded into process
    
    Main->>JDWP: send_command(Commands.RESUME_VM)
    Note over VM: App continues execution with Frida active
```

**Diagram: JDWP Injection Sequence**

The key code entities involved:

- `start_app_on_device()` at [android_unpinner/__main__.py:193-239]()
- `inject_frida()` async function at [android_unpinner/__main__.py:218-239]()
- `JDWPClient` class at [android_unpinner/jdwplib.py:31-394]()
- `advance_to_breakpoint()` at [android_unpinner/jdwplib.py:223-264]()
- `exec()` method at [android_unpinner/jdwplib.py:351-375]()
- `load()` method at [android_unpinner/jdwplib.py:377-393]()

Sources: [android_unpinner/__main__.py:193-239](), [android_unpinner/jdwplib.py:31-394]()

## Architecture-Specific Gadget Selection

The tool supports four target architectures by bundling multiple Frida gadget variants. The selection logic maps Android ABI identifiers to the correct gadget binary.

```mermaid
flowchart LR
    subgraph "Detection"
        COPY["copy_files()"]
        ADB_CMD["adb shell getprop<br/>ro.product.cpu.abi"]
        ABI_STR["ABI string"]
    end
    
    subgraph "Normalization"
        MAP{"ABI Mapping"}
    end
    
    subgraph "Gadget Files"
        ARM["gadget_files['arm']<br/>frida-gadget-arm.so"]
        ARM64["gadget_files['arm64']<br/>frida-gadget-arm64.so"]
        X86["gadget_files['x86']<br/>frida-gadget-x86.so"]
        X86_64["gadget_files['x86_64']<br/>frida-gadget-x86_64.so"]
    end
    
    subgraph "Deployment"
        PUSH["adb push {gadget_file}<br/>/data/local/tmp/libgadget.so"]
    end
    
    COPY --> ADB_CMD
    ADB_CMD --> ABI_STR
    ABI_STR --> MAP
    
    MAP -->|"armeabi-v7a"| ARM
    MAP -->|"arm64-v8a"| ARM64
    MAP -->|"x86"| X86
    MAP -->|"x86_64"| X86_64
    
    ARM --> PUSH
    ARM64 --> PUSH
    X86 --> PUSH
    X86_64 --> PUSH
```

**Diagram: Architecture-Specific Gadget Selection**

The special case handling for 32-bit ARM at [android_unpinner/__main__.py:178-179]() converts the Android ABI name `armeabi-v7a` to the internal key `arm`. If the detected ABI is not in the dictionary, the code defaults to `arm64` at [android_unpinner/__main__.py:180]().

Sources: [android_unpinner/__main__.py:170-191]()

## XAPK Multi-APK Processing

XAPK files are ZIP archives containing split APKs. The tool handles these transparently by extracting all APK files before processing.

```mermaid
flowchart TD
    INPUT["Input: apk_files list"]
    
    subgraph "process_xapks()"
        ITERATE["Iterate over inputs"]
        CHECK{"Is XAPK?"}
        EXTRACT["find_apks_in_xapk()"]
        APPEND["Append to result list"]
    end
    
    subgraph "find_apks_in_xapk()"
        VALIDATE{"Check .xapk extension"}
        DIR["Create extraction_dir"]
        UNZIP["zipfile.ZipFile.extractall()"]
        WALK["os.walk() to find *.apk"]
        COLLECT["Collect all APK paths"]
    end
    
    OUTPUT["Output: Expanded APK list"]
    
    INPUT --> ITERATE
    ITERATE --> CHECK
    CHECK -->|"Yes"| EXTRACT
    CHECK -->|"No"| APPEND
    EXTRACT --> VALIDATE
    VALIDATE -->|"Valid"| DIR
    DIR --> UNZIP
    UNZIP --> WALK
    WALK --> COLLECT
    COLLECT --> APPEND
    APPEND --> OUTPUT
```

**Diagram: XAPK Processing Pipeline**

The `find_apks_in_xapk()` function at [android_unpinner/__main__.py:107-153]() performs the extraction, while `process_xapks()` at [android_unpinner/__main__.py:156-167]() integrates it into the workflow. All CLI commands that accept APK files first call `process_xapks()` to normalize the input.

Sources: [android_unpinner/__main__.py:107-167]()

## Method Invocation Internals

Understanding how `JDWPClient` invokes Java methods is crucial for extending the tool's capabilities. The `invoke_method()` function demonstrates the protocol's complexity.

### Method Invocation Flow

```mermaid
flowchart TB
    START["invoke_method(object_id, thread_id,<br/>class_sig, method_sig, arguments)"]
    
    subgraph "Resolution Phase"
        GET_CLASS["get_first_class_id(class_sig)"]
        CLASS_CACHE{"In _classes_cache?"}
        CLASSES_CMD["Commands.CLASSES_BY_SIGNATURE"]
        
        GET_METHOD["get_first_method_id(class_id, method_sig)"]
        METHOD_CACHE{"In _methods_cache?"}
        METHODS_CMD["Commands.METHODS"]
    end
    
    subgraph "Invocation Phase"
        BUILD_PACKET["Build invocation packet:<br/>object_id + thread_id +<br/>class_id + method_id +<br/>arguments + options"]
        SEND["send_command(Commands.INVOKE_METHOD)"]
        RESPONSE["Receive response packet"]
    end
    
    subgraph "Error Handling"
        CHECK_EX{"Exception thrown?"}
        GET_MSG["Invoke Throwable.toString()"]
        RAISE["Raise RuntimeError"]
    end
    
    RETURN["Return result bytes"]
    
    START --> GET_CLASS
    GET_CLASS --> CLASS_CACHE
    CLASS_CACHE -->|"No"| CLASSES_CMD
    CLASSES_CMD --> GET_METHOD
    CLASS_CACHE -->|"Yes"| GET_METHOD
    
    GET_METHOD --> METHOD_CACHE
    METHOD_CACHE -->|"No"| METHODS_CMD
    METHODS_CMD --> BUILD_PACKET
    METHOD_CACHE -->|"Yes"| BUILD_PACKET
    
    BUILD_PACKET --> SEND
    SEND --> RESPONSE
    RESPONSE --> CHECK_EX
    CHECK_EX -->|"Yes"| GET_MSG
    GET_MSG --> RAISE
    CHECK_EX -->|"No"| RETURN
```

**Diagram: Method Invocation Process**

Key implementation details:

- **Caching**: Class and method IDs are cached in `_classes_cache` and `_methods_cache` to avoid redundant lookups [android_unpinner/jdwplib.py:65-66]()
- **Exception Handling**: The last `object`-sized bytes of the response indicate whether an exception was thrown [android_unpinner/jdwplib.py:320-321]()
- **Error Messages**: If an exception occurred, the code invokes `Throwable.toString()` to get a human-readable message [android_unpinner/jdwplib.py:322-347]()

The `exec()` and `load()` methods are high-level wrappers around `invoke_method()` that specifically target `Runtime.exec()` and `Runtime.load()` respectively.

Sources: [android_unpinner/jdwplib.py:296-394]()

## Asynchronous Operation Model

The JDWP client uses Python's `asyncio` for concurrent I/O operations. This design enables efficient packet handling without blocking.

### Key Async Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `JDWPClient.__aenter__()` | [android_unpinner/jdwplib.py:110-134]() | Establishes connection, performs handshake, starts reader task |
| `_reader_task()` | [android_unpinner/jdwplib.py:140-156]() | Continuously reads packets, routes replies to waiters |
| `send_command()` | [android_unpinner/jdwplib.py:157-169]() | Sends command, waits asynchronously for reply |
| `inject_frida()` | [android_unpinner/__main__.py:218-239]() | Top-level async function orchestrating injection |

The reader task runs concurrently, processing incoming packets and notifying waiters via `asyncio.Event` objects stored in `_reply_waiter` [android_unpinner/jdwplib.py:61]().

Sources: [android_unpinner/jdwplib.py:31-169](), [android_unpinner/__main__.py:218-239]()

## Packet Structure and Binary Encoding

All JDWP communication uses a binary packet format defined by the Java Debug Wire Protocol specification. The `Packet` class encapsulates this format.

### Packet Layout

```
Bytes 0-3:   Total length (int32, big-endian)
Bytes 4-7:   Packet ID (int32, big-endian)
Byte 8:      Flags (0x00 for commands, 0x80 for replies)
Bytes 9-10:  Message (command code or error code, int16, big-endian)
Bytes 11+:   Data payload
```

Implementation at [android_unpinner/jdwplib.py:430-435]():

The `message` field has dual meaning:
- For commands: command set (byte 9) and command ID (byte 10), represented as `0xSSCC` in the `Commands` enum
- For replies: error code (0 indicates success)

String encoding uses length-prefixed UTF-8: 4-byte length followed by UTF-8 bytes [android_unpinner/jdwplib.py:490-493]().

Sources: [android_unpinner/jdwplib.py:396-435](), [android_unpinner/jdwplib.py:484-493]()

## IDSizes and Type System

The Java VM uses variable-sized identifiers for objects, methods, classes, etc. The `IDSizes` structure obtained via `Commands.GET_ID_SIZES` specifies these sizes for proper packet construction.

### IDSizes Structure

```mermaid
classDiagram
    class IDSizes {
        +int field
        +int method
        +int object
        +int reference
        +int frame
        __init__(data: bytes)
    }
    
    class JDWPClient {
        +IDSizes sizes
        send_command()
        get_first_class_id()
        get_first_method_id()
    }
    
    JDWPClient --> IDSizes : uses for encoding
    
    note for IDSizes "Obtained during handshake<br/>via Commands.GET_ID_SIZES<br/>All values in bytes"
```

**Diagram: IDSizes Type System**

The sizes are used throughout method invocation to correctly encode IDs:
- `self.sizes.reference` for class IDs [android_unpinner/jdwplib.py:184]()
- `self.sizes.method` for method IDs [android_unpinner/jdwplib.py:213]()
- `self.sizes.object` for object/thread IDs [android_unpinner/jdwplib.py:260](), [android_unpinner/jdwplib.py:320]()

Sources: [android_unpinner/jdwplib.py:438-459](), [android_unpinner/jdwplib.py:122-124]()

## Force Mode and Safety Prompts

The `--force` flag bypasses interactive confirmation prompts, enabling automation. It affects multiple decision points:

| Operation | Without --force | With --force |
|-----------|----------------|--------------|
| Overwrite existing patched APK | Prompt for confirmation | Automatic overwrite |
| Uninstall existing app | Prompt about data loss | Automatic uninstall |
| Overwrite pulled APK files | Prompt for confirmation | Automatic overwrite |

The flag sets a global variable at [android_unpinner/__main__.py:26]() that is checked before destructive operations:
- [android_unpinner/__main__.py:35-38]() - APK patching
- [android_unpinner/__main__.py:91-95]() - App installation
- [android_unpinner/__main__.py:460-463]() - Pulling APKs

Sources: [android_unpinner/__main__.py:26-27](), [android_unpinner/__main__.py:282-294]()

## Next Steps

For detailed information on specific advanced topics, refer to the following sections:

- **JDWP Protocol Deep Dive** ([9.1](#9.1)) - Complete protocol reference, packet structures, and command enumeration
- **Binary XML Manipulation** ([9.2](#9.2)) - AndroidManifest.xml chunk parsing and modification techniques
- **Additional Scripts** ([9.3](#9.3)) - Documentation of auxiliary Frida scripts like `hide-debugger.js`

For troubleshooting advanced scenarios, see [Troubleshooting](#10.3).

---

