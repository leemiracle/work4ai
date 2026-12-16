<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 2 Core API · fetched 2026-11-16 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [kstool/CMakeLists.txt](kstool/CMakeLists.txt)
- [kstool/getopt.cpp](kstool/getopt.cpp)
- [kstool/getopt.h](kstool/getopt.h)
- [kstool/kstool.cpp](kstool/kstool.cpp)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)
- [llvm/keystone/ks_priv.h](llvm/keystone/ks_priv.h)
- [suite/fuzz/gentargets.sh](suite/fuzz/gentargets.sh)

</details>



The Core API of Keystone Assembler Engine provides the fundamental functions required to assemble code for supported architectures. This document explains the main API functions, data types, and common usage patterns for interacting with the Keystone engine. For information about language-specific bindings, see [Language Bindings](#6).

## Overview of Core API

The Keystone Core API provides a consistent interface for assembling code across multiple architectures. It handles the entire process from parsing assembly text to generating machine code bytes, while exposing a minimal set of functions for simplicity and ease of use.

```mermaid
graph TD
    subgraph "Keystone Core API"
        A["Engine Management"] --> |"ks_open()"|B["Initialization"]
        B --> |"ks_option()"|C["Configuration"]
        C --> |"ks_asm()"|D["Assembly"]
        D --> |"ks_free()"|E["Memory Management"]
        E --> |"ks_close()"|F["Finalization"]
        
        G["Error Handling"] --> |"ks_errno()"|H["Error Code"]
        H --> |"ks_strerror()"|I["Error Description"]
    end
    
    subgraph "User Application"
        UA["User Code"] --> |"uses"|A
        D --> |"returns"|UB["Machine Code"]
        H --> |"reports"|UC["Error State"]
    end
```

Sources: [include/keystone/keystone.h:218-339](), [llvm/keystone/ks.cpp:28-598]()

## Core API Function Categories

The Keystone Core API consists of the following function categories:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Version Management | `ks_version()` | Retrieve API version information |
| Architecture Support | `ks_arch_supported()` | Check if an architecture is supported |
| Engine Management | `ks_open()`, `ks_close()` | Create and destroy engine instances |
| Assembly | `ks_asm()` | Convert assembly code to machine code |
| Options | `ks_option()` | Configure engine options |
| Error Handling | `ks_errno()`, `ks_strerror()` | Retrieve and interpret error information |
| Memory Management | `ks_free()` | Free memory allocated by the engine |

Sources: [include/keystone/keystone.h:218-339](), [llvm/keystone/ks.cpp:28-716]()

## API Lifecycle and Workflow

The typical workflow when using the Keystone API follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant KS as "Keystone API"
    
    App->>KS: ks_open(architecture, mode)
    KS-->>App: Return engine handle
    
    App->>KS: ks_option(handle, option, value)
    KS-->>App: Return status
    
    App->>KS: ks_asm(handle, assembly, address)
    KS-->>App: Return encoded bytes
    
    App->>KS: ks_free(encoded)
    
    App->>KS: ks_close(handle)
```

Sources: [kstool/kstool.cpp:95-359](), [include/keystone/keystone.h:243-260](), [include/keystone/keystone.h:325-330]()

## Engine Management

### Initialization and Finalization

To use Keystone, you must first initialize an engine instance with the desired architecture and mode, then clean up when done.

```mermaid
graph LR
    A["ks_open(arch, mode, &ks)"] --> B["Engine Handle"]
    B --> C["Use Engine"]
    C --> D["ks_close(ks)"]
```

#### ks_open

```c
ks_err ks_open(ks_arch arch, int mode, ks_engine **ks);
```

Creates a new instance of the Keystone engine for the specified architecture and mode.

- Parameters:
  - `arch`: The architecture to use (e.g., `KS_ARCH_X86`, `KS_ARCH_ARM`)
  - `mode`: Mode flags (e.g., `KS_MODE_32`, `KS_MODE_ARM`)
  - `ks`: Pointer to receive the engine handle

- Return value: `KS_ERR_OK` on success, or an error code

#### ks_close

```c
ks_err ks_close(ks_engine *ks);
```

Releases all resources used by the engine instance.

- Parameters:
  - `ks`: Engine handle returned by `ks_open()`

- Return value: `KS_ERR_OK` on success, or an error code

Sources: [include/keystone/keystone.h:243-260](), [llvm/keystone/ks.cpp:259-550]()

## Assembly Operations

### Assembling Code

The main functionality of Keystone is to assemble code, converting text assembly into machine code bytes.

```mermaid
graph TD
    A["Assembly Text"] --> B["ks_asm()"]
    B --> C["Machine Code"]
    B --> D["Count of Statements"]
    B --> |"On Error"|E["Error State"]
```

#### ks_asm

```c
int ks_asm(ks_engine *ks, const char *string, uint64_t address, 
           unsigned char **encoding, size_t *encoding_size, 
           size_t *stat_count);
```

Assembles the given assembly string into machine code.

- Parameters:
  - `ks`: Engine handle
  - `string`: Assembly string (use `;` or `\n` to separate statements)
  - `address`: Address where the code will run (for relative addressing)
  - `encoding`: Pointer to receive the encoded bytes (must be freed with `ks_free()`)
  - `encoding_size`: Pointer to receive the size of encoded data
  - `stat_count`: Pointer to receive the number of statements successfully processed

- Return value: 0 on success, -1 on failure

Sources: [include/keystone/keystone.h:325-330](), [llvm/keystone/ks.cpp:604-716]()

## Options and Configuration

Keystone allows configuring various options for the engine.

#### ks_option

```c
ks_err ks_option(ks_engine *ks, ks_opt_type type, size_t value);
```

Sets options for the engine.

- Parameters:
  - `ks`: Engine handle
  - `type`: Option type (e.g., `KS_OPT_SYNTAX`)
  - `value`: Option value (e.g., `KS_OPT_SYNTAX_INTEL`)

- Return value: `KS_ERR_OK` on success, or an error code

Available options:

| Option Type | Description | Possible Values |
|-------------|-------------|----------------|
| `KS_OPT_SYNTAX` | Assembly syntax for x86 | `KS_OPT_SYNTAX_INTEL`, `KS_OPT_SYNTAX_ATT`, `KS_OPT_SYNTAX_NASM` |
| `KS_OPT_SYM_RESOLVER` | Symbol resolver callback | Function pointer to resolver function |

Sources: [include/keystone/keystone.h:297-298](), [llvm/keystone/ks.cpp:554-591]()

## Error Handling

Keystone provides detailed error reporting through error codes and descriptive messages.

```mermaid
graph LR
    A["ks_asm() returns -1"] --> B["ks_errno(ks)"]
    B --> C["Error Code"]
    C --> D["ks_strerror(code)"]
    D --> E["Error Description"]
```

#### ks_errno

```c
ks_err ks_errno(ks_engine *ks);
```

Returns the last error code from the engine.

- Parameters:
  - `ks`: Engine handle

- Return value: Error code from `ks_err` enum

#### ks_strerror

```c
const char *ks_strerror(ks_err code);
```

Returns a human-readable description of the error.

- Parameters:
  - `code`: Error code from `ks_errno()`

- Return value: String describing the error

Error codes fall into several categories:

| Error Range | Description |
|-------------|-------------|
| 0-127 | API and general errors |
| 128-511 | Generic assembly errors |
| 512+ | Architecture-specific errors |

Common error codes:

| Error Code | Description |
|------------|-------------|
| `KS_ERR_OK` | No error |
| `KS_ERR_NOMEM` | Out of memory |
| `KS_ERR_ARCH` | Unsupported architecture |
| `KS_ERR_MODE` | Invalid/unsupported mode |
| `KS_ERR_ASM_MNEMONICFAIL` | Invalid mnemonic |
| `KS_ERR_ASM_INVALIDOPERAND` | Invalid operand |

Sources: [include/keystone/keystone.h:271-284](), [llvm/keystone/ks.cpp:40-147]()

## Architecture and Mode Support

Keystone supports multiple architectures and operation modes.

```mermaid
graph TD
    A["Keystone"] --> B["Architectures"]
    B --> C["KS_ARCH_X86"]
    B --> D["KS_ARCH_ARM"]
    B --> E["KS_ARCH_ARM64"]
    B --> F["KS_ARCH_MIPS"]
    B --> G["KS_ARCH_PPC"]
    B --> H["KS_ARCH_SPARC"]
    B --> I["KS_ARCH_SYSTEMZ"]
    B --> J["KS_ARCH_HEXAGON"]
    B --> K["KS_ARCH_EVM"]
    B --> L["KS_ARCH_RISCV"]
    
    A --> M["Modes"]
    M --> N["Word Size"]
    N --> O["KS_MODE_16/32/64"]
    M --> P["Endianness"]
    P --> Q["KS_MODE_LITTLE/BIG_ENDIAN"]
    M --> R["Processor Modes"]
    R --> S["KS_MODE_ARM/THUMB"]
    R --> T["KS_MODE_V8"]
```

#### Architecture Check

```c
bool ks_arch_supported(ks_arch arch);
```

Checks if the given architecture is supported.

- Parameters:
  - `arch`: Architecture to check

- Return value: True if supported, false otherwise

Sources: [include/keystone/keystone.h:57-68](), [include/keystone/keystone.h:72-100](), [llvm/keystone/ks.cpp:152-188]()

## Memory Management

Keystone allocates memory for the encoded instructions that must be explicitly freed.

#### ks_free

```c
void ks_free(unsigned char *p);
```

Frees memory allocated by `ks_asm()`.

- Parameters:
  - `p`: Pointer to memory allocated by `ks_asm()`

Sources: [include/keystone/keystone.h:338-339](), [llvm/keystone/ks.cpp:594-598]()

## Symbol Resolution

Keystone allows custom resolution of undefined symbols during assembly through a callback mechanism.

```mermaid
graph TD
    A["Assembly with Symbols"] --> B["ks_asm()"]
    B --> |"Symbol Lookup"|C["Custom Symbol Resolver"]
    C --> |"Return Symbol Value"|B
    B --> D["Assembled Code"]
```

#### Symbol Resolver Callback

```c
typedef bool (*ks_sym_resolver)(const char *symbol, uint64_t *value);
```

Callback function to resolve symbol values.

- Parameters:
  - `symbol`: Symbol name to resolve
  - `value`: Pointer to store the resolved value

- Return value: True if the symbol was resolved, false otherwise

Register a symbol resolver with `ks_option(ks, KS_OPT_SYM_RESOLVER, (size_t)resolver_func)`.

Sources: [include/keystone/keystone.h:167-170]()

## API Usage Example

Here's a simple example showing the full API lifecycle:

```c
#include <keystone/keystone.h>
#include <stdio.h>
#include <stdlib.h>

int main() {
    ks_engine *ks;
    ks_err err;
    size_t count;
    unsigned char *encode;
    size_t size;
    
    // Initialize engine in X86-32 mode
    err = ks_open(KS_ARCH_X86, KS_MODE_32, &ks);
    if (err != KS_ERR_OK) {
        printf("ERROR: failed on ks_open(), error = %s\n", ks_strerror(err));
        return -1;
    }
    
    // Assemble a simple instruction
    if (ks_asm(ks, "add eax, ebx", 0, &encode, &size, &count) != 0) {
        printf("ERROR: failed on ks_asm() with count = %zu, error = %s\n", 
               count, ks_strerror(ks_errno(ks)));
        return -1;
    }
    
    // Print the encoded bytes
    printf("Assembled: ");
    for (size_t i = 0; i < size; i++) {
        printf("%02x ", encode[i]);
    }
    printf("\n");
    
    // Free memory and close engine
    ks_free(encode);
    ks_close(ks);
    
    return 0;
}
```

Sources: [kstool/kstool.cpp:95-359]()

## Internal Structure

The Keystone engine has a complex internal structure that connects to LLVM's backend for assembly processing.

```mermaid
graph TD
    A["ks_engine Struct"] --> B["Architecture (arch)"]
    A --> C["Mode (mode)"]
    A --> D["Error Number (errnum)"]
    A --> E["Syntax (syntax)"]
    
    A --> F["LLVM Components"]
    F --> G["TargetRegistry (TheTarget)"]
    F --> H["SourceMgr (SrcMgr)"]
    F --> I["MCAsmBackend (MAB)"]
    F --> J["MCRegisterInfo (MRI)"]
    F --> K["MCAsmInfo (MAI)"]
    F --> L["MCInstrInfo (MCII)"]
    F --> M["MCSubtargetInfo (STI)"]
    F --> N["MCObjectFileInfo (MOFI)"]
    
    A --> O["Symbol Resolver"]
```

Sources: [llvm/keystone/ks_priv.h:37-64]()

## API Versioning

Keystone uses semantic versioning with API_MAJOR and API_MINOR components.

```mermaid
graph LR
    A["ks_version()"] --> B["API Version"]
    B --> C["KS_API_MAJOR (0)"]
    B --> D["KS_API_MINOR (9)"]
```

Sources: [include/keystone/keystone.h:41-48](), [llvm/keystone/ks.cpp:28-37]()

---

