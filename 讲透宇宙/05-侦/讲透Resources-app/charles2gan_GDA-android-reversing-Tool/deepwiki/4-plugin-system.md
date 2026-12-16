<!-- source: DeepWiki mcp.deepwiki.com · repo charles2gan/GDA-android-reversing-Tool · page 4 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JavaPlugin/com/gda/api/ClassInfo.class](JavaPlugin/com/gda/api/ClassInfo.class)
- [JavaPlugin/com/gda/api/ClassInfo.java](JavaPlugin/com/gda/api/ClassInfo.java)
- [JavaPlugin/com/gda/api/DexHeader.class](JavaPlugin/com/gda/api/DexHeader.class)
- [JavaPlugin/com/gda/api/DexHeader.java](JavaPlugin/com/gda/api/DexHeader.java)
- [JavaPlugin/com/gda/api/GDAInterface.class](JavaPlugin/com/gda/api/GDAInterface.class)
- [JavaPlugin/com/gda/api/GDAInterface.java](JavaPlugin/com/gda/api/GDAInterface.java)
- [JavaPlugin/com/gda/api/GdaDex.class](JavaPlugin/com/gda/api/GdaDex.class)
- [JavaPlugin/com/gda/api/GdaDex.java](JavaPlugin/com/gda/api/GdaDex.java)
- [JavaPlugin/com/gda/api/MethodInfo.class](JavaPlugin/com/gda/api/MethodInfo.class)
- [JavaPlugin/com/gda/api/MethodInfo.java](JavaPlugin/com/gda/api/MethodInfo.java)
- [python sample/GdaImport.py](python sample/GdaImport.py)
- [python sample/example6-deob.pyc](python sample/example6-deob.pyc)
- [python sample/example7-dumpJava.py](python sample/example7-dumpJava.py)
- [python sample/example8-decodestr.py](python sample/example8-decodestr.py)
- [python sample/example8-decodestr2.py](python sample/example8-decodestr2.py)
- [python sample/example9-disasmShellcode.py](python sample/example9-disasmShellcode.py)

</details>



The GDA (Generic Disassembler for Android) Plugin System provides an extensible architecture that allows users to enhance GDA's functionality through custom plugins. The plugin system supports both Python and Java plugins, enabling advanced operations such as code analysis, deobfuscation, and binary analysis.

For information about specific plugin implementations, see [Python Plugins](#4.1), [Java Plugins](#4.2), and [Frida Integration](#4.3).

## Plugin System Architecture

GDA's plugin system is designed with a layered architecture that exposes core functionality to both Python and Java plugins:

**Plugin System Architecture Diagram**
```mermaid
graph TD
    GDACore["GDA Core"] --> NativeInterface["Native Interface Layer"]
    NativeInterface --> PyInterface["Python Interface (GdaImport.py)"] & JavaInterface["Java Interface (com.gda.api)"]
    PyInterface --> PyPlugins["Python Plugins"]
    JavaInterface --> JavaPlugins["Java Plugins"]
    PyPlugins --> AnalysisPlugins["Analysis Plugins"] & DeobPlugins["Deobfuscation Plugins"] & DataPlugins["Data Export Plugins"]
```

Sources: [python sample/GdaImport.py:1-191](), [JavaPlugin/com/gda/api/GDAInterface.java:1-210]()

### Core Components

The plugin system consists of these key components:

1. **Native Interface Layer**: Provides core functionality through native C/C++ code
2. **Language Interfaces**:
   - **Python Interface**: Implemented in `GdaImport.py`, defines Python-compatible functions for accessing GDA features
   - **Java Interface**: Implemented in `com.gda.api.GDAInterface`, uses JNA (Java Native Access) to call native functions
3. **Plugin Types**:
   - **Python Plugins**: Scripts that import the `GdaImport` module and implement the `GDA_MAIN(gda_obj)` function
   - **Java Plugins**: Classes that use the `com.gda.api` package interfaces

## Python Plugin Development

Python plugins are implemented as Python scripts that use the GDA Python API to analyze and manipulate DEX files.

### Interface Overview

Python plugins use the `GDAInterface` class from `GdaImport.py`:

**Python Plugin Interface Diagram**
```mermaid
graph TD
    GdaImport["GdaImport.py"] --> GDAInterface["GDAInterface Class"]
    GDAInterface --> InterfaceFuncs["Interface Functions"]
    GDAInterface --> DataStructs["Data Structures"]
    DataStructs --> DexHeader["DexHeader"] & MethodInfo["MethodInfo"] & ClassInfo["ClassInfo"] & GdaDex["GdaDex"]
    InterfaceFuncs --> FileOps["File Operations"] & AnalysisFuncs["Analysis Functions"] & ModifyFuncs["Modification Functions"]
    FileOps --> GetAppString["GetAppString()"] & DumpBin["DumpBin()"]
    AnalysisFuncs --> GetSmaliCode["GetSmaliCodeById()"] & GetJavaCode["GetJavaCodeById()"]
    ModifyFuncs --> SetString["SetStringById()"] & SetMethodName["SetMethodName()"]
```

Sources: [python sample/GdaImport.py:89-187]()

### Key Data Structures

Python plugins work with these primary data structures:

| Structure | Description | Key Fields | Source |
|-----------|-------------|------------|--------|
| `GdaDex` | Represents a DEX file | DexHeader, MethodTable, ClassTable | [python sample/GdaImport.py:81-87]() |
| `DexHeader` | DEX file header information | magic, checksum, signature, etc. | [python sample/GdaImport.py:20-45]() |
| `MethodInfo` | Information about a method | idx, methodName, offset, size, etc. | [python sample/GdaImport.py:47-65]() |
| `ClassInfo` | Information about a class | idx, className, sourceFileIdx, etc. | [python sample/GdaImport.py:68-77]() |

### Creating a Python Plugin

To create a Python plugin:

1. Import the `GdaImport` module
2. Define a `GDA_MAIN(gda_obj)` function that takes a GDAInterface object
3. Use the interface to access and manipulate DEX data
4. Return an integer value (typically 0 for success)

Example Python plugin structure:

```python
import GdaImport

def GDA_MAIN(gda_obj):
    gda = gda_obj
    Dex0 = gda.DexList[0]  # Access first DEX file
    
    # Your plugin logic here
    # ...
    
    # Log results
    gda.log("Plugin execution completed")
    return 0  # Return success
```

Sources: [python sample/example7-dumpJava.py:1-18](), [python sample/example8-decodestr.py:1-63]()

### Example Plugins

GDA includes several example Python plugins:

1. **String Decoder** - Decodes obfuscated strings in DEX files
   - See [python sample/example8-decodestr.py:1-63]()
   - Demonstrates how to analyze and modify strings in a DEX file

2. **Java Code Dumper** - Extracts Java code from classes
   - See [python sample/example7-dumpJava.py:1-18]()
   - Shows how to iterate through classes and export their code to files

3. **Binary Disassembler** - Disassembles binary data
   - See [python sample/example9-disasmShellcode.py:1-10]()
   - Demonstrates using the disassembly capabilities of GDA

## Java Plugin Development

Java plugins use the `com.gda.api` package to interact with GDA's core functionality.

### Interface Overview

Java plugins use the `GDAInterface` class:

**Java Plugin Interface Diagram**
```mermaid
graph TD
    GDAAPIPackage["com.gda.api Package"] --> GDAInterface["GDAInterface Class"]
    GDAInterface --> JNAFunctions["JNA Functions"]
    GDAInterface --> DataStructs["Data Structures"]
    DataStructs --> DexHeader["DexHeader"] & MethodInfo["MethodInfo"] & ClassInfo["ClassInfo"] & GdaDex["GdaDex"]
    JNAFunctions --> FileOps["File Operations"] & AnalysisFuncs["Analysis Functions"] & ModifyFuncs["Modification Functions"]
    FileOps --> GetAppString["GetAppString()"] & DumpBin["DumpBin()"]
    AnalysisFuncs --> GetSmaliCode["GetSmaliCodeById()"] & GetJavaCode["GetJavaCodeById()"]
    ModifyFuncs --> SetString["SetStringById()"] & SetMethodName["SetMethodName()"]
```

Sources: [JavaPlugin/com/gda/api/GDAInterface.java:1-210]()

### Key Data Structures

Java plugins work with these primary classes:

| Class | Description | Key Fields | Source |
|-------|-------------|------------|--------|
| `GdaDex` | Represents a DEX file | dexHeader, MethodTable, ClassTable | [JavaPlugin/com/gda/api/GdaDex.java:1-13]() |
| `DexHeader` | DEX file header information | magic, checksum, signature, etc. | [JavaPlugin/com/gda/api/DexHeader.java:1-27]() |
| `MethodInfo` | Information about a method | idx, methodName, offset, size, etc. | [JavaPlugin/com/gda/api/MethodInfo.java:1-23]() |
| `ClassInfo` | Information about a class | idx, className, sourceFileIdx, etc. | [JavaPlugin/com/gda/api/ClassInfo.java:1-17]() |

### Creating a Java Plugin

To create a Java plugin:

1. Import the `com.gda.api` package 
2. Create a class that uses the `GDAInterface` class
3. Initialize the interface with GDA's native functions
4. Use the interface to access and manipulate DEX data

The Java plugin system uses JNA (Java Native Access) to connect with GDA's native functions, as demonstrated in the `GDAInterface.java` file.

Sources: [JavaPlugin/com/gda/api/GDAInterface.java:31-80]()

## Plugin Execution Flow

The following diagram illustrates how plugins interact with GDA and the target application:

**Plugin Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant User
    participant GDA
    participant Plugin
    participant Target

    User->>GDA: Load APK/DEX
    GDA->>GDA: Parse DEX file
    User->>GDA: Select and run plugin
    GDA->>Plugin: Initialize with GDAInterface
    Plugin->>GDA: Request data via interface
    GDA->>Target: Analyze/Modify
    Target->>GDA: Return results
    GDA->>Plugin: Provide requested data
    Plugin->>GDA: Return analysis results
    GDA->>User: Display results
```

## Plugin Capabilities

GDA plugins can perform various operations:

### DEX File Analysis
- Examine DEX file structures
- Extract method and class information
- Analyze code patterns

Sources: [python sample/example7-dumpJava.py:1-18]()

### Code Deobfuscation
- Decode obfuscated strings
- Restore meaningful class and method names
- Reconstruct control flow

Sources: [python sample/example8-decodestr.py:1-63](), [python sample/example8-decodestr2.py:1-74]()

### Binary Analysis
- Disassemble binary data
- Analyze shellcode
- Extract hidden information

Sources: [python sample/example9-disasmShellcode.py:1-10]()

## Plugin API Reference

### Core Python API Methods

| Method | Description | Source |
|--------|-------------|--------|
| `GetAppString(dexId=0)` | Get strings from the application | [python sample/GdaImport.py:121-122]() |
| `log(str)` | Output log messages | [python sample/GdaImport.py:124-125]() |
| `GetStringById(idx, dexId=0)` | Get string by its index | [python sample/GdaImport.py:136-137]() |
| `SetStringById(idx, str, dexId=0)` | Set/modify string by its index | [python sample/GdaImport.py:139-140]() |
| `GetSmaliCodeById(idx, dexId=0)` | Get smali code for a method | [python sample/GdaImport.py:156-158]() |
| `GetJavaCodeById(idx, dexId=0)` | Get Java code for a method | [python sample/GdaImport.py:160-161]() |
| `DisasmBinData(data, dataLen, dexId=0)` | Disassemble binary data | [python sample/GdaImport.py:186-187]() |
| `DumpHexData(offset, size, width, mode, dexId)` | Get hex data from DEX file | [python sample/GdaImport.py:180-181]() |

### Core Java API Methods

| Method | Description | Source |
|--------|-------------|--------|
| `GetAppString(int dexId)` | Get strings from the application | [JavaPlugin/com/gda/api/GDAInterface.java:85-87]() |
| `log(String str)` | Output log messages | [JavaPlugin/com/gda/api/GDAInterface.java:88-90]() |
| `GetStringById(int idx, int dexId)` | Get string by its index | [JavaPlugin/com/gda/api/GDAInterface.java:103-105]() |
| `SetStringById(int idx, String str, int dexId)` | Set/modify string by its index | [JavaPlugin/com/gda/api/GDAInterface.java:106-108]() |
| `GetSmaliCodeById(int idx, int dexId)` | Get smali code for a method | [JavaPlugin/com/gda/api/GDAInterface.java:118-120]() |
| `GetJavaCodeById(int idx, int dexId)` | Get Java code for a method | [JavaPlugin/com/gda/api/GDAInterface.java:121-123]() |
| `DisasmBinData(byte[] bytes, int dexId)` | Disassemble binary data | [JavaPlugin/com/gda/api/GDAInterface.java:151-153]() |
| `DumpHexData(int offset, int size, int width, int mode, int dexId)` | Get hex data from DEX file | [JavaPlugin/com/gda/api/GDAInterface.java:136-138]() |

## Best Practices

When developing GDA plugins:

1. **Handle errors gracefully**: Check return values and handle exceptions
2. **Log important information**: Use `gda.log()` to output plugin status
3. **Clean up resources**: Close any files or resources your plugin opens
4. **Optimize for performance**: Process only the necessary data
5. **Document your plugin**: Include comments explaining the plugin's purpose and usage

## Further Resources

For more information about specific plugin types:
- Python Plugins: See [Python Plugins](#4.1)
- Java Plugins: See [Java Plugins](#4.2)
- Frida Integration: See [Frida Integration](#4.3)

---

