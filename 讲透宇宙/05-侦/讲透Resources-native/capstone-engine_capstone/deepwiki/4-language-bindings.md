<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 4 Language Bindings · fetched 2026-11-16 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/java/capstone/Arm64_const.java](bindings/java/capstone/Arm64_const.java)
- [bindings/java/capstone/Arm_const.java](bindings/java/capstone/Arm_const.java)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/arm64_const.ml](bindings/ocaml/arm64_const.ml)
- [bindings/ocaml/arm_const.ml](bindings/ocaml/arm_const.ml)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/arm64_const.py](bindings/python/capstone/arm64_const.py)
- [bindings/python/capstone/arm_const.py](bindings/python/capstone/arm_const.py)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/tricore_const.py](bindings/python/capstone/tricore_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [pkgconfig.mk](pkgconfig.mk)

</details>



This page documents the language bindings provided by the Capstone disassembly engine, which enable developers to use Capstone's functionality from programming languages other than C/C++. For information about the core API itself, see [Core API](#2).

## Overview

Capstone provides official bindings for multiple programming languages including Python, Java, and OCaml. These bindings offer native interfaces to Capstone's functionality in a way that feels idiomatic for each language, while maintaining consistent behavior across all implementations.

```mermaid
graph TD
    A["Capstone Core C Library"] --> B["Binding Interface Layer"]
    B --> C["Python Binding (__init__.py)"]
    B --> D["Java Binding (Capstone.java)"]
    B --> E["OCaml Binding"]
    C --> F["Python Applications"]
    D --> G["Java Applications"]
    E --> H["OCaml Applications"]
```

Sources: [bindings/python/capstone/__init__.py](), [bindings/java/capstone/Capstone.java]()

## Binding Architecture

All language bindings share a similar architecture, consisting of:

1. A native interface layer that communicates with the C library
2. Classes or modules that mirror the C API in the target language
3. Architecture-specific constant definitions generated from C headers
4. Generated architecture-specific modules for detailed disassembly information

```mermaid
graph TD
    A["Native Capstone Library"] --> |"FFI/JNI/ctypes"| B["Language Interface Layer"]
    B --> C["Core Binding Classes"]
    B --> D["Generated Constants"]

    C --> E["Disassembler Class"]
    C --> F["Instruction Class"]
    C --> G["Architecture-specific Classes"]

    D --> H["Architecture Constants"]
    D --> I["Register Constants"]
    D --> J["Instruction Constants"]
    D --> K["Operand Type Constants"]
```

Sources: [bindings/const_generator.py](), [bindings/python/capstone/__init__.py](), [bindings/java/capstone/Capstone.java]()

## Python Bindings

The Python bindings are the most mature and feature-complete of all the language bindings. They provide a Pythonic interface to the Capstone engine, allowing for easy integration into Python projects. For details, see [Python Bindings](#4.1).

### Structure

The Python bindings are organized as follows:

```mermaid
graph TD
    A["Python Application"] --> B["capstone (__init__.py)"]
    B --> C["Cs Class"]
    B --> D["CsInsn Class"]
    B --> E["Utility Functions"]

    C --> F["cs_open()"]
    C --> G["cs_disasm()"]
    C --> H["cs_close()"]
    C --> I["Options/Settings"]

    D --> J["Instruction Properties"]
    D --> K["Instruction Methods"]

    B --> L["Architecture Modules"]
    L --> M["arm.py"]
    L --> N["x86.py"]
    L --> O["mips.py"]
    L --> P["..."]

    B --> Q["Constant Modules"]
    Q --> R["arm_const.py"]
    Q --> S["x86_const.py"]
    Q --> T["mips_const.py"]
    Q --> U["..."]
```

Sources: [bindings/python/capstone/__init__.py](), [bindings/python/capstone/arm_const.py]()

### Key Components

- `Cs`: Main disassembler class that manages the lifecycle of the disassembler instance [bindings/python/capstone/__init__.py:440-497]()
- `CsInsn`: Class representing a disassembled instruction with all its properties [bindings/python/capstone/__init__.py:790-841]()
- `cs_disasm_quick()`: Utility function for quick, one-off disassembly
- `cs_disasm_lite()`: Lightweight disassembly function returning tuples instead of `CsInsn` objects

### Using the Python Bindings

The following example demonstrates basic usage of the Python bindings:

```python
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

# Create a Capstone instance for x86-64
cs = Cs(CS_ARCH_X86, CS_MODE_64)

# Code to disassemble (machine bytes)
CODE = b"\x55\x48\x8b\x05\xb8\x13\x00\x00"

# Disassemble the code
for insn in cs.disasm(CODE, 0x1000):
    print(f"0x{insn.address:x}:\t{insn.mnemonic}\t{insn.op_str}")
```

For more detailed instruction information, you can enable detail mode:

```python
cs.detail = True
for insn in cs.disasm(CODE, 0x1000):
    # Access architecture-specific details
    if len(insn.operands) > 0:
        print(f"Instruction {insn.mnemonic} has {len(insn.operands)} operands")
```

Sources: [bindings/python/capstone/__init__.py:440-497](), [bindings/python/capstone/__init__.py:790-841]()

## Java Bindings

The Java bindings provide a Java interface to Capstone via JNI (Java Native Interface). They include a main `Capstone` class and architecture-specific constant files. For details, see [Java Bindings](#4.2).

### Structure

```mermaid
graph TD
    A["Java Application"] --> B["capstone.Capstone Class"]
    B --> C["JNI Interface"]
    C --> D["Native Capstone Library"]

    B --> E["CsInsn Class"]
    B --> F["OpInfo Interface"]

    G["Architecture-specific Classes"] --> F
    G --> H["Arm Class"]
    G --> I["X86 Class"]
    G --> J["Other Arch Classes"]

    K["Constant Classes"] --> L["Arm_const Class"]
    K --> M["X86_const Class"]
    K --> N["Other Const Classes"]
```

Sources: [bindings/java/capstone/Capstone.java](), [bindings/java/capstone/Arm_const.java]()

### Key Components

- `Capstone`: Main class representing a Capstone instance with methods to open, close, and disassemble code [bindings/java/capstone/Capstone.java:440-549]()
- `CsInsn`: Class representing a disassembled instruction
- `OpInfo`: Interface for architecture-specific operand information

### Using the Java Bindings

```java
import capstone.Capstone;
import static capstone.Capstone.*;

public class Example {
    public static void main(String[] args) {
        // Create a Capstone instance for x86-64
        Capstone cs = new Capstone(CS_ARCH_X86, CS_MODE_64);

        // Code to disassemble
        byte[] CODE = {0x55, 0x48, (byte)0x8b, 0x05, (byte)0xb8, 0x13, 0x00, 0x00};

        // Disassemble the code
        CsInsn[] insns = cs.disasm(CODE, 0x1000);
        for (CsInsn insn : insns) {
            System.out.printf("0x%x:\t%s\t%s\n",
                insn.address, insn.mnemonic, insn.opStr);
        }

        // Close the Capstone instance
        cs.close();
    }
}
```

Sources: [bindings/java/capstone/Capstone.java:440-549]()

## OCaml Bindings

Capstone provides OCaml bindings for functional programming language enthusiasts. The OCaml bindings consist of architecture-specific constant modules (such as `arm_const.ml` and `ppc_const.ml`) and a main binding module. For details on OCaml and other bindings, see [Other Bindings](#4.3).

Sources: [bindings/ocaml/arm_const.ml](), [bindings/ocaml/m68k_const.ml]()

## Constants Generation System

Capstone uses an automated system to generate architecture-specific constants for all language bindings. The `const_generator.py` script reads Capstone header files and generates language-specific constant files. This process is crucial for maintaining consistency and up-to-date constant definitions across all supported languages.

```mermaid
graph TD
    A["C Header Files (e.g., include/capstone/arm.h)"] --> B["const_generator.py"]
    B --> |"Language Templates (e.g., template['python'])"| C["Generated Constant Files"]
    C --> D["Python Constants (e.g., python/capstone/arm_const.py)"]
    C --> E["Java Constants (e.g., java/capstone/Arm_const.java)"]
    C --> F["OCaml Constants (e.g., ocaml/arm_const.ml)"]

    D --> G["arm_const.py"]
    D --> H["x86_const.py"]
    D --> I["..."]

    E --> J["Arm_const.java"]
    E --> K["X86_const.java"]
    E --> L["..."]

    F --> M["arm_const.ml"]
    F --> N["m68k_const.ml"]
    F --> O["..."]
```

This approach ensures that all language bindings have consistent constant definitions, and that they stay in sync with the core C library when new architectures or instructions are added. The `const_generator.py` script iterates through the C header files specified in its `include` list and applies language-specific templates to generate the corresponding constant files [bindings/const_generator.py:138-148]().

Sources: [bindings/const_generator.py:1-338](), [bindings/const_generator.py:9-11](), [bindings/const_generator.py:138-148]()

## Setup and Installation

### Python Bindings Installation

Python bindings are available on PyPI and can be installed via pip:

```
pip install capstone
```

For development or custom builds, you can build from source:

```
cd bindings/python
python setup.py build
python setup.py install
```

The Python binding setup script (`setup.py`) handles downloading or building the native Capstone library if needed [bindings/python/setup.py:182-211]().

Sources: [bindings/python/setup.py:182-211]()

### Java Bindings Installation

The Java bindings require the native Capstone library to be available on your system. The binding JAR file needs to be in your classpath, and the native library in your Java library path.

### OCaml Bindings Installation

The OCaml bindings can be installed via OPAM, the OCaml package manager, or built from source.

## Implementation Details

### Dynamic Library Loading

Both Python and Java bindings dynamically load the Capstone native library at runtime:

- Python uses `ctypes` to load the library and call native functions [bindings/python/capstone/__init__.py:491-550]()
- Java uses JNI (Java Native Interface) to communicate with the native library [bindings/java/capstone/Capstone.java:296-318]()

Sources: [bindings/python/capstone/__init__.py:491-550](), [bindings/java/capstone/Capstone.java:296-318]()

### Memory Management

The bindings handle memory management differently:

- Python bindings use Python's garbage collection and context managers
- Java bindings require explicit calls to `close()` to free resources
- OCaml bindings leverage OCaml's garbage collection

### Version Checking

All bindings perform version checking to ensure compatibility between the binding and the native library:

```python
# Python version checking
def cs_version():
    major = ctypes.c_int()
    minor = ctypes.c_int()
    combined = _cs.cs_version(ctypes.byref(major), ctypes.byref(minor))
    return (major.value, minor.value, combined)
```

```java
// Java version checking
int coreVersion = cs.cs_version(null, null);
int bindingVersion = (CS_API_MAJOR << 8) + CS_API_MINOR;
if (coreVersion != bindingVersion) {
    throw new RuntimeException("Different API version between core " + coreVersion +
            " & binding " + bindingVersion + " (CS_ERR_VERSION)");
}
```

Sources: [bindings/python/capstone/__init__.py:683-687](), [bindings/java/capstone/Capstone.java:442-447]()

---

