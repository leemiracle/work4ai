<!-- source: DeepWiki mcp.deepwiki.com · repo evilpan/jni_helper · page 5 Setup and Configuration · fetched 2026-11-16 -->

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

