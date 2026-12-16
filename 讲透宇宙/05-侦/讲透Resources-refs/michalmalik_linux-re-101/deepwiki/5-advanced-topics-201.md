<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/linux-re-101 · page 5 Advanced Topics (201) · fetched 2026-11-16 -->

# Advanced Topics (201)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers advanced concepts in Linux binary linking, loading, and runtime behavior that build upon the fundamentals covered in [Fundamentals (101)](#4). The 201-level materials focus on the intricate mechanisms of static and dynamic linking, position-independent code generation, procedure linkage tables, global offset tables, and binary relocations across multiple architectures.

For basic ELF structure and program execution concepts, see [Fundamentals (101)](#4). For binary protection and obfuscation techniques, see [Binary Protection and Obfuscation](#6). For kernel-level manipulation, see [Kernel and Rootkit Techniques](#9).

## Linking Architecture Overview

The Linux linking system operates through multiple interconnected components that handle symbol resolution, address binding, and code sharing. Understanding these mechanisms is essential for advanced reverse engineering tasks.

```mermaid
graph TB
    subgraph "Source Code Layer"
        SC["Source Code<br/>(.c, .cpp files)"]
        OBJ["Object Files<br/>(.o files)"]
    end
    
    subgraph "Static Linking Path"
        AR["Archive Libraries<br/>(.a files)"]
        SLINK["Static Linker<br/>(ld)"]
        SEXE["Static Executable<br/>(fully resolved)"]
    end
    
    subgraph "Dynamic Linking Path"
        SO["Shared Objects<br/>(.so files)"]
        DLINK["Dynamic Linker<br/>(ld-linux.so)"]
        DEXE["Dynamic Executable<br/>(runtime resolution)"]
    end
    
    subgraph "Runtime Components"
        PLT["Procedure Linkage Table<br/>(.plt section)"]
        GOT["Global Offset Table<br/>(.got/.got.plt sections)"]
        DYNSYM["Dynamic Symbol Table<br/>(.dynsym section)"]
        RELA["Relocation Tables<br/>(.rela.* sections)"]
    end
    
    SC --> OBJ
    OBJ --> AR
    OBJ --> SO
    
    OBJ --> SLINK
    AR --> SLINK
    SLINK --> SEXE
    
    OBJ --> DLINK
    SO --> DLINK
    DLINK --> DEXE
    
    DEXE --> PLT
    DEXE --> GOT
    DEXE --> DYNSYM
    DEXE --> RELA
    
    PLT --> GOT
    GOT --> DYNSYM
    RELA --> GOT
```

Sources: [README.md:61-73]()

## Static vs Dynamic Linking Mechanisms

The choice between static and dynamic linking affects binary structure, memory layout, and runtime behavior significantly.

| Aspect | Static Linking | Dynamic Linking |
|--------|----------------|-----------------|
| Symbol Resolution | Compile-time | Runtime |
| Binary Size | Larger (includes all code) | Smaller (references shared code) |
| Memory Usage | Higher (duplicate libraries) | Lower (shared library instances) |
| Startup Time | Faster (no runtime resolution) | Slower (symbol resolution overhead) |
| Dependency Management | Self-contained | Requires runtime libraries |
| Security Implications | Isolated address space | Shared library vulnerabilities |

```mermaid
graph LR
    subgraph "Static Linking Process"
        SOBJ["Object File<br/>(undefined symbols)"]
        SLIB["Static Library<br/>(.a archive)"]
        SLD["ld (static linker)"]
        SBIN["Static Binary<br/>(all symbols resolved)"]
    end
    
    subgraph "Dynamic Linking Process"
        DOBJ["Object File<br/>(undefined symbols)"]
        DLIB["Shared Library<br/>(.so file)"]
        DLD["ld (link editor)"]
        DBIN["Dynamic Binary<br/>(references to .so)"]
        RTLD["Runtime Linker<br/>(ld-linux.so)"]
        LOADED["Loaded Process<br/>(resolved at runtime)"]
    end
    
    SOBJ --> SLD
    SLIB --> SLD
    SLD --> SBIN
    
    DOBJ --> DLD
    DLIB --> DLD
    DLD --> DBIN
    DBIN --> RTLD
    DLIB --> RTLD
    RTLD --> LOADED
```

Sources: [README.md:62-65]()

## PLT and GOT Interaction Model

The Procedure Linkage Table (PLT) and Global Offset Table (GOT) work together to enable lazy binding and position-independent function calls in dynamically linked binaries.

```mermaid
graph TD
    subgraph "Function Call Flow"
        CALL["Function Call<br/>(call func@plt)"]
        PLT_ENTRY["PLT Entry<br/>(.plt section)"]
        GOT_ENTRY["GOT Entry<br/>(.got.plt section)"]
        RESOLVER["Dynamic Linker<br/>(_dl_runtime_resolve)"]
        TARGET["Target Function<br/>(in shared library)"]
    end
    
    subgraph "First Call (Lazy Binding)"
        CALL --> PLT_ENTRY
        PLT_ENTRY --> GOT_ENTRY
        GOT_ENTRY --> RESOLVER
        RESOLVER --> TARGET
        RESOLVER --> GOT_ENTRY
    end
    
    subgraph "Subsequent Calls (Direct)"
        CALL2["Subsequent Call<br/>(call func@plt)"]
        PLT_ENTRY2["PLT Entry<br/>(same entry)"]
        GOT_ENTRY2["GOT Entry<br/>(now contains real address)"]
        TARGET2["Target Function<br/>(direct jump)"]
    end
    
    CALL2 --> PLT_ENTRY2
    PLT_ENTRY2 --> GOT_ENTRY2
    GOT_ENTRY2 --> TARGET2
```

### PLT Structure Analysis

Each PLT entry follows a specific pattern that varies by architecture:

**x86-64 PLT Entry Structure:**
```
<func@plt>:
    jmp    *0x200xxx(%rip)    # GOT entry
    push   $index             # relocation index
    jmp    <.plt.0>           # resolver trampoline
```

**x86 PLT Entry Structure:**
```
<func@plt>:
    jmp    *0x804xxxx         # GOT entry
    push   $index             # relocation index
    jmp    <.plt.0>           # resolver trampoline
```

Sources: [README.md:66]()

## Position Independent Code Implementation

Position Independent Code (PIC) enables shared libraries and ASLR by ensuring code can execute at any memory address without modification.

```mermaid
graph TB
    subgraph "PIC Implementation Strategies"
        PC_REL["PC-Relative Addressing<br/>(RIP-relative on x64)"]
        GOT_ACCESS["GOT-Based Access<br/>(for external symbols)"]
        PIC_REG["PIC Register<br/>(EBX on x86)"]
    end
    
    subgraph "Code Models"
        SMALL["Small Code Model<br/>(default for most binaries)"]
        MEDIUM["Medium Code Model<br/>(large data, small code)"]
        LARGE["Large Code Model<br/>(both code and data large)"]
        KERNEL["Kernel Code Model<br/>(negative addresses)"]
    end
    
    subgraph "Architecture Differences"
        X86_PIC["x86 PIC<br/>(EBX register based)"]
        X64_PIC["x86-64 PIC<br/>(RIP-relative)"]
        ARM_PIC["ARM PIC<br/>(PC-relative)"]
        MIPS_PIC["MIPS PIC<br/>(GP register)"]
    end
    
    PC_REL --> SMALL
    GOT_ACCESS --> MEDIUM
    PIC_REG --> X86_PIC
    PC_REL --> X64_PIC
```

### PIC Code Generation Patterns

**x86-64 PIC Function Call:**
```assembly
call    func@plt              # PLT-based call
mov     %rax, symbol(%rip)    # RIP-relative data access
```

**x86 PIC Function Setup:**
```assembly
call    __x86.get_pc_thunk.bx # Get current PC into EBX
add     $offset, %ebx         # Calculate GOT base
call    *func@GOT(%ebx)       # GOT-based function call
```

Sources: [README.md:67-70]()

## Relocation Processing Architecture

Binary relocations adjust addresses and references when loading executables and shared libraries at runtime.

| Relocation Type | Description | Architecture | Usage |
|-----------------|-------------|--------------|--------|
| `R_X86_64_RELATIVE` | Base address adjustment | x86-64 | PIC executables |
| `R_X86_64_GLOB_DAT` | Global data access | x86-64 | GOT entries |
| `R_X86_64_JUMP_SLOT` | Function address resolution | x86-64 | PLT entries |
| `R_X86_64_64` | Absolute 64-bit address | x86-64 | Static relocations |
| `R_386_RELATIVE` | Base address adjustment | x86 | PIC executables |
| `R_386_GLOB_DAT` | Global data access | x86 | GOT entries |

```mermaid
graph LR
    subgraph "Relocation Processing Flow"
        BINARY["Binary File<br/>(with relocation tables)"]
        LOADER["Program Loader<br/>(execve system call)"]
        RTLD["Runtime Linker<br/>(ld-linux.so)"]
        RELA_SEC[".rela.* Sections<br/>(relocation entries)"]
        PROCESSING["Relocation Processing<br/>(address calculations)"]
        PATCHING["Memory Patching<br/>(final address binding)"]
        EXECUTION["Ready for Execution<br/>(all addresses resolved)"]
    end
    
    BINARY --> LOADER
    LOADER --> RTLD
    BINARY --> RELA_SEC
    RELA_SEC --> RTLD
    RTLD --> PROCESSING
    PROCESSING --> PATCHING
    PATCHING --> EXECUTION
```

### Relocation Entry Structure

**ELF64_Rela Structure:**
```c
typedef struct {
    Elf64_Addr    r_offset;   /* Address to patch */
    Elf64_Xword   r_info;     /* Relocation type and symbol */
    Elf64_Sxword  r_addend;   /* Addend for calculation */
} Elf64_Rela;
```

**Relocation Calculation Formula:**
```
final_address = symbol_value + addend + base_address
```

Sources: [README.md:71-72]()

## Dynamic Symbol Resolution

The dynamic symbol resolution process involves multiple data structures working together to locate and bind function and variable addresses at runtime.

```mermaid
graph TB
    subgraph "Symbol Resolution Components"
        HASH[".hash Section<br/>(traditional hash table)"]
        GNU_HASH[".gnu.hash Section<br/>(GNU hash table)"]
        DYNSYM[".dynsym Section<br/>(dynamic symbol table)"]
        DYNSTR[".dynstr Section<br/>(dynamic string table)"]
        VERSYM[".gnu.version Section<br/>(symbol versions)"]
        VERDEF[".gnu.version_d Section<br/>(version definitions)"]
    end
    
    subgraph "Resolution Process"
        LOOKUP["Symbol Lookup<br/>(by name)"]
        HASH_PROBE["Hash Table Probe<br/>(find symbol entry)"]
        VERSION_CHECK["Version Check<br/>(compatibility)"]
        ADDRESS_BIND["Address Binding<br/>(GOT/PLT update)"]
    end
    
    LOOKUP --> HASH
    LOOKUP --> GNU_HASH
    HASH --> DYNSYM
    GNU_HASH --> DYNSYM
    DYNSYM --> DYNSTR
    HASH_PROBE --> VERSION_CHECK
    VERSYM --> VERSION_CHECK
    VERDEF --> VERSION_CHECK
    VERSION_CHECK --> ADDRESS_BIND
```

### GNU Hash Table Structure

The `DT_GNU_HASH` mechanism provides faster symbol lookup compared to traditional ELF hash tables:

**GNU Hash Bucket Structure:**
```c
struct gnu_hash_table {
    uint32_t nbuckets;      /* Number of hash buckets */
    uint32_t symoffset;     /* Offset of first hashed symbol */
    uint32_t bloom_size;    /* Size of bloom filter */
    uint32_t bloom_shift;   /* Bloom filter shift */
    /* Followed by bloom filter, buckets, chain */
};
```

Sources: [README.md:72]()

## Advanced Linking Techniques

Advanced linking scenarios involve complex symbol resolution, weak symbols, symbol interposition, and custom linking strategies.

### Symbol Interposition Mechanisms

| Technique | Method | Use Case | Limitations |
|-----------|--------|----------|-------------|
| `LD_PRELOAD` | Environment variable | Function replacement | Process-wide effect |
| Symbol Versioning | `.symver` directives | API compatibility | Complex setup |
| Weak Symbols | `__attribute__((weak))` | Optional dependencies | Link-time only |
| IFUNC | Indirect functions | Runtime dispatch | Architecture-specific |

```mermaid
graph TD
    subgraph "Symbol Resolution Priority"
        MAIN_EXEC["Main Executable<br/>(highest priority)"]
        LD_PRELOAD_LIBS["LD_PRELOAD Libraries<br/>(override system libs)"]
        DIRECT_DEPS["Direct Dependencies<br/>(explicit links)"]
        INDIRECT_DEPS["Indirect Dependencies<br/>(transitive deps)"]
        SYSTEM_LIBS["System Libraries<br/>(lowest priority)"]
    end
    
    MAIN_EXEC --> LD_PRELOAD_LIBS
    LD_PRELOAD_LIBS --> DIRECT_DEPS
    DIRECT_DEPS --> INDIRECT_DEPS
    INDIRECT_DEPS --> SYSTEM_LIBS
```

Sources: [README.md:16,31,61-73]()

## Code Model Implications

Different code models affect how the linker generates addresses and references, impacting binary size and runtime performance.

### x86-64 Code Models

**Small Code Model (default):**
- Code and data within 2GB of each other
- Uses 32-bit displacements
- Most efficient for typical applications

**Medium Code Model:**
- Code within 2GB, data anywhere
- Uses 64-bit addresses for data
- Larger binary size

**Large Code Model:**
- Both code and data anywhere
- All addresses are 64-bit
- Significant size and performance impact

Sources: [README.md:67]()

This advanced material provides the foundation for understanding complex binary analysis scenarios, custom tooling development, and sophisticated reverse engineering techniques that go beyond basic ELF structure analysis.

---

