<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 6 Language Bindings · fetched 2026-11-16 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/Makefile](bindings/Makefile)
- [bindings/python/keystone/keystone.py](bindings/python/keystone/keystone.py)
- [bindings/python/sample.py](bindings/python/sample.py)
- [bindings/ruby/sample.rb](bindings/ruby/sample.rb)
- [include/keystone/riscv.h](include/keystone/riscv.h)
- [llvm/CMakeLists.txt](llvm/CMakeLists.txt)
- [llvm/include/llvm/MC/MCInstrDesc.h](llvm/include/llvm/MC/MCInstrDesc.h)
- [llvm/include/llvm/Object/ELFObjectFile.h](llvm/include/llvm/Object/ELFObjectFile.h)
- [llvm/include/llvm/Support/ELFRelocs/RISCV.def](llvm/include/llvm/Support/ELFRelocs/RISCV.def)

</details>



## Overview

Keystone Assembler Engine provides language bindings for multiple programming languages, allowing developers to use its powerful assembly capabilities from their preferred environments. This page documents the available language bindings, their architecture, and how to use them effectively.

For information about the core API that these bindings interface with, see [Core API](#2).

Sources: [bindings/Makefile:15-16]()

## Architecture of Language Bindings

The Keystone language bindings follow a consistent architectural pattern, providing idiomatic interfaces to the native C API while maintaining uniform functionality across languages.

### Language Binding Architecture

```mermaid
graph LR
    API["Keystone C API"] --> Python["Python Binding"]
    API --> Ruby["Ruby Binding"]
    API --> Rust["Rust Binding"]
    API --> NodeJS["Node.js Binding"]
    API --> CSharp["C# Binding"]
    API --> Go["Go Binding"]
    API --> Other["Other Bindings"]
    
    subgraph "Common Binding Layer Pattern"
        HighLevel["High-level Idiomatic API"]
        LowLevel["Low-level FFI"]
        ConstGen["Generated Constants"]
    end
    
    Python --> HighLevel
    Ruby --> HighLevel
    Rust --> HighLevel
    Rust --> LowLevel
    Python --> ConstGen
    Ruby --> ConstGen
```

Sources: [bindings/Makefile:15-16](), [bindings/python/keystone/keystone.py:136-199]()

### Binding Implementation Pattern

Most Keystone language bindings implement a similar pattern:

1. **Low-level FFI**: Direct interface to the Keystone C API using Foreign Function Interface
2. **Generated Constants**: Architecture-specific constants that are auto-generated from the C headers
3. **High-level API**: Idiomatic interface that follows language-specific conventions

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Binding as Language Binding
    participant API as Keystone C API
    participant Engine as Keystone Engine Core
    
    App->>Binding: Create assembler instance
    Binding->>API: ks_open()
    API->>Engine: Initialize engine
    API-->>Binding: Return handle
    
    App->>Binding: Set options (e.g., syntax)
    Binding->>API: ks_option()
    API-->>Binding: Return status
    
    App->>Binding: Assemble code
    Binding->>API: ks_asm()
    API->>Engine: Process assembly
    Engine-->>API: Return encoded bytes
    API-->>Binding: Return bytes and count
    Binding-->>App: Return bytes in language-native format
    
    App->>Binding: Clean up
    Binding->>API: ks_close()
    API->>Engine: Free resources
```

Sources: [bindings/python/keystone/keystone.py:87-95](), [bindings/python/keystone/keystone.py:136-168]()

## Available Language Bindings

Keystone officially supports the following language bindings:

| Language | Status | Implementation Details |
|----------|--------|------------------------|
| Python   | Stable | Full support via ctypes FFI |
| Ruby     | Stable | Ruby native extension |
| Rust     | Stable | Uses Rust FFI and idiomatic Rust patterns |
| Go       | Stable | Uses cgo to interface with C API |
| Node.js  | Stable | Node native extension |
| C#       | Stable | P/Invoke for .NET integration |
| OCaml    | Stable | OCaml C bindings |
| PowerShell | Stable | Uses .NET binding |
| VB6      | Available | COM interface |
| Haskell  | Available | Haskell FFI |

Sources: [bindings/Makefile:40-90]()

## Using the Python Binding

The Python binding is one of the most complete and well-documented bindings. Here's a detailed look at how it works and how to use it.

### Installation

The Python binding can be installed via pip:

```
pip install keystone-engine
```

### Basic Usage Pattern

```python
from keystone import *

# Initialize engine for X86 architecture, 32-bit mode
ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Assemble the code
encoding, count = ks.asm("add eax, ecx")

# Print the encoded bytes
print("Encoded: ", [hex(i) for i in encoding])
```

Sources: [bindings/python/sample.py:10-20](), [bindings/python/keystone/keystone.py:136-226]()

### Python Binding Architecture

```mermaid
classDiagram
    class Ks {
        +__init__(arch, mode)
        +asm(code, addr, as_bytes)
        +syntax
        +sym_resolver
        -_ksh: c_void_p
    }
    
    class KsError {
        +errno
        +message
        +stat_count
        +get_asm_count()
    }
    
    class FFI_Functions {
        +ks_version()
        +ks_arch_supported()
        +ks_open()
        +ks_close()
        +ks_errno()
        +ks_option()
        +ks_asm()
        +ks_free()
    }
    
    Ks --> KsError: raises
    Ks --> FFI_Functions: calls
```

Sources: [bindings/python/keystone/keystone.py:100-115](), [bindings/python/keystone/keystone.py:136-226]()

### Key Components of the Python Binding

1. **Library Loading**: Automatically finds and loads the appropriate Keystone shared library for the platform
2. **Ks Class**: Main interface for assembling code
3. **Error Handling**: Uses the `KsError` class to handle and report errors
4. **Symbol Resolution**: Provides a callback mechanism for resolving symbols
5. **Constants**: Architecture-specific constants imported from modules

Sources: [bindings/python/keystone/keystone.py:20-74](), [bindings/python/keystone/keystone.py:100-115]()

### Example: Symbol Resolution

```python
def sym_resolver(symbol, value):
    if symbol == "_label":
        value[0] = 0x1000
        return True
    return False

ks = Ks(KS_ARCH_X86, KS_MODE_32)
ks.sym_resolver = sym_resolver
encoding, count = ks.asm("jmp _label")
```

Sources: [bindings/python/sample.py:24-47](), [bindings/python/keystone/keystone.py:187-199]()

## Using the Ruby Binding

The Ruby binding provides a similar interface to the Python binding.

### Basic Usage

```ruby
require 'keystone'
include Keystone

# Initialize engine for X86 architecture, 32-bit mode
ks = Ks.new(KS_ARCH_X86, KS_MODE_32)

# Assemble the code
encoding, count = ks.asm("add eax, ecx")

# Print the encoded bytes
puts "Encoded: #{encoding.bytes.map { |b| "0x%02x" % b }.join(' ')}"
```

Sources: [bindings/ruby/sample.rb:10-22]()

## Using Other Language Bindings

All Keystone language bindings follow a similar pattern, making it easy to transition between languages. The typical workflow is:

1. Initialize the assembler with architecture and mode
2. Optionally set syntax or other options
3. Assemble code to get encoded bytes
4. Free resources when done

### Common Architecture Constants

All bindings provide constants for specifying architectures, modes, and options:

| Category | Common Constants |
|----------|------------------|
| Architectures | `KS_ARCH_X86`, `KS_ARCH_ARM`, `KS_ARCH_ARM64`, `KS_ARCH_MIPS`, etc. |
| Modes | `KS_MODE_16`, `KS_MODE_32`, `KS_MODE_64`, `KS_MODE_LITTLE_ENDIAN`, etc. |
| Syntax Options | `KS_OPT_SYNTAX_INTEL`, `KS_OPT_SYNTAX_ATT`, etc. |
| Error Codes | `KS_ERR_OK`, `KS_ERR_NOMEM`, `KS_ERR_ARCH`, etc. |

Sources: [bindings/python/keystone/keystone.py:7-8]()

## Implementation Details

### Dynamic Library Loading

Most bindings dynamically load the Keystone shared library at runtime. The Python binding, for example, searches for the library in several locations:

1. In the same directory as the binding module
2. In default system paths
3. In Python's library directory
4. In platform-specific locations (e.g., `/usr/local/lib/` on Unix systems)

Sources: [bindings/python/keystone/keystone.py:20-74]()

### Foreign Function Interface

The bindings use Foreign Function Interface (FFI) mechanisms to call into the C API. In Python, this is done using the `ctypes` module, which sets up function prototypes and handles data marshaling:

```python
# Setup function prototypes
_setup_prototype(_ks, "ks_open", kserr, c_uint, c_uint, POINTER(ks_engine))
_setup_prototype(_ks, "ks_asm", c_int, ks_engine, c_char_p, c_uint64, POINTER(POINTER(c_ubyte)), POINTER(c_size_t), POINTER(c_size_t))
```

Sources: [bindings/python/keystone/keystone.py:87-95]()

### Constant Generation

Constants for architectures, modes, and error codes are automatically generated from the C headers to ensure consistency across bindings:

```mermaid
graph TD
    Headers["C Header Files<br>keystone.h, *.h"] --> Generator["Constant Generator<br>const_generator.py"]
    Generator --> PythonConst["Python Constants<br>*.py"]
    Generator --> RustConst["Rust Constants<br>mod.rs"]
    Generator --> GoConst["Go Constants<br>*.go"]
    Generator --> OtherConst["Other Language<br>Constants"]
```

Sources: [bindings/Makefile:17-23]()

## Building and Testing Language Bindings

Keystone includes a build system for compiling and testing all language bindings:

```mermaid
graph LR
    Make["make bindings"] --> GenConst["Generate Constants"]
    GenConst --> BuildBindings["Build Language Bindings"]
    BuildBindings --> RunTests["Run Tests"]
    
    subgraph "Testing Framework"
        RunTests --> CompareOutput["Compare Output with Expected"]
        CompareOutput --> ReportResults["Report Test Results"]
    end
```

The build system ensures that all bindings produce consistent results by comparing their output with the expected output from the C API.

Sources: [bindings/Makefile:25-74]()

## Conclusion

The Keystone language bindings provide a convenient way to use the Keystone Assembler Engine from various programming languages. They follow a consistent pattern, making it easy to learn and use regardless of your preferred language.

For more detailed information about specific language bindings, refer to:
- [Python Bindings](#6.1)
- [Rust Bindings](#6.2)
- [Haskell and Other Bindings](#6.3)

---

