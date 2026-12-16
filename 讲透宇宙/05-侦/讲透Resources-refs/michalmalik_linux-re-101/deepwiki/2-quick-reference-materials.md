<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/linux-re-101 · page 2 Quick Reference Materials · fetched 2026-11-16 -->

# Quick Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the fundamental reference materials from the "Keep these handy" section of the linux-re-101 knowledge base. These are essential documentation resources that Linux reverse engineers need immediate access to during binary analysis, system call investigation, and low-level code examination.

These materials provide authoritative specifications and cross-references for core Linux systems. For comprehensive learning materials and tutorials, see [Essential Readings](#3). For hands-on exercises and practical application, see [Practical Exercises and Challenges](#11).

## Reference Material Architecture

```mermaid
graph TB
    subgraph "Quick Reference Ecosystem"
        A[syscall.2.html<br/>"man7.org/linux/man-pages"]
        B[ELF_Format.pdf<br/>"skyfree.org specification"]
        C[lxr.free-electrons.com<br/>"Linux Cross Reference"]
        D[w3challs.com/syscalls<br/>"Syscall table reference"]
        
        subgraph "ABI Specifications"
            E[x86-64.org/abi.pdf<br/>"System V ABI x86-64"]
            F[linux-mips.org/ABI<br/>"MIPS documentation"]
            G[arm.com/aaelf.pdf<br/>"ELF for ARM"]
            H[arm.com/aaelf64.pdf<br/>"ELF for ARM64"]
        end
        
        I[dsohowto.pdf<br/>"Shared libraries guide"]
    end
    
    subgraph "Analysis Context"
        J["Binary Analysis<br/>ELF parsing, section analysis"]
        K["System Call Analysis<br/>Register mapping, argument parsing"]
        L["Architecture Support<br/>x86-64, ARM, MIPS, ARM64"]
        M["Dynamic Linking<br/>PLT/GOT, shared libraries"]
    end
    
    A --> K
    B --> J
    C --> J
    C --> K
    D --> K
    E --> L
    F --> L
    G --> L
    H --> L
    I --> M
    
    J --> M
    K --> L
```

Sources: [README.md:6-16]()

## System Call Reference Integration

```mermaid
graph LR
    subgraph "System Call Analysis Workflow"
        A["Binary<br/>ELF executable"]
        B["Disassembly<br/>syscall instructions"]
        C["Register Analysis<br/>%rax, %rdi, %rsi, %rdx"]
        D["syscall.2.html<br/>man7.org reference"]
        E["w3challs.com<br/>syscall table"]
        F["Architecture ABI<br/>calling conventions"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    subgraph "Reference Data"
        G["Syscall Numbers<br/>__NR_* constants"]
        H["Register Mapping<br/>input/output/error"]
        I["Return Values<br/>success/error codes"]
        J["Architecture Variants<br/>x86, x86-64, ARM, MIPS"]
    end
    
    D --> G
    D --> H
    D --> I
    E --> G
    E --> J
    F --> H
    F --> J
```

Sources: [README.md:8](), [README.md:11](), [README.md:12-15]()

## System Call References

The system call documentation provides the foundational mapping between assembly instructions and kernel interfaces across all supported Linux architectures.

| Resource | URL Pattern | Coverage |
|----------|-------------|----------|
| `syscall.2.html` | `man7.org/linux/man-pages/man2/syscall.2.html` | Register usage, calling conventions, error handling |
| `w3challs.com/syscalls` | Cross-reference table | Syscall numbers, architecture variants |
| `lxr.free-electrons.com` | Linux source cross-reference | Kernel implementation details |

### Architecture-Specific Register Mappings

```mermaid
graph TB
    subgraph "System Call Interface"
        A["syscall instruction<br/>assembly code"]
        B["Register Allocation<br/>per architecture"]
        
        subgraph "x86-64 Registers"
            C["%rax: syscall number"]
            D["%rdi: arg1"]
            E["%rsi: arg2"] 
            F["%rdx: arg3"]
            G["%r10: arg4"]
            H["%r8: arg5"]
            I["%r9: arg6"]
        end
        
        subgraph "ARM Registers"
            J["r7: syscall number"]
            K["r0-r6: arguments"]
            L["r0: return value"]
        end
        
        subgraph "MIPS Registers"
            M["$v0: syscall number"]
            N["$a0-$a3: arguments"]
            O["$v0: return value"]
        end
    end
    
    A --> B
    B --> C
    B --> J
    B --> M
```

Sources: [README.md:8](), [README.md:11](), [README.md:12-15]()

## ELF Format Documentation

The ELF specification documents provide comprehensive coverage of binary structure, section types, and linking mechanisms.

| Document | Format | Primary Use |
|----------|---------|-------------|
| `ELF_Format.pdf` | PDF specification | Complete format reference |
| `ELF.txt` | Plain text | Quick lookup and grep-friendly |
| `lxr.free-electrons.com` | Source browser | Implementation verification |

### ELF Structure Reference Flow

```mermaid
graph TD
    subgraph "ELF Analysis Process"
        A["ELF Binary<br/>executable/shared library"]
        B["ELF Header<br/>e_ident, e_machine, e_entry"]
        C["Program Headers<br/>PT_LOAD, PT_DYNAMIC, PT_INTERP"]
        D["Section Headers<br/>.text, .data, .bss, .symtab"]
        
        subgraph "Reference Materials"
            E["ELF_Format.pdf<br/>section 1-4: headers"]
            F["ELF_Format.pdf<br/>section 5: program loading"]
            G["ELF_Format.pdf<br/>section 6: dynamic linking"]
        end
        
        subgraph "Code Entities"
            H["Elf64_Ehdr<br/>header structure"]
            I["Elf64_Phdr<br/>program header"]
            J["Elf64_Shdr<br/>section header"]
            K["Elf64_Sym<br/>symbol table entry"]
        end
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    G --> J
    G --> K
```

Sources: [README.md:9](), [README.md:10]()

## ABI Specifications

Application Binary Interface specifications define calling conventions, data layout, and linking behavior for each supported architecture.

### Architecture Coverage Matrix

| Architecture | ABI Document | Key Specifications |
|--------------|--------------|-------------------|
| x86-64 | `x86-64.org/abi.pdf` | System V ABI, calling conventions, stack layout |
| MIPS | `linux-mips.org/ABI/` | Register usage, function calling, data types |
| ARM | `arm.com/aaelf.pdf` | AAPCS, relocation types, exception handling |
| ARM64 | `arm.com/aaelf64.pdf` | AAPCS64, memory model, threading |

### ABI Integration with Binary Analysis

```mermaid
graph LR
    subgraph "ABI Reference Application"
        A["Binary Analysis<br/>function calls, data layout"]
        B["Calling Convention<br/>parameter passing"]
        C["Stack Frame<br/>rbp, rsp management"]
        D["Return Values<br/>register allocation"]
        
        subgraph "ABI Documents"
            E["System V ABI x86-64<br/>function calling standard"]
            F["MIPS ABI<br/>register conventions"]
            G["ARM AAPCS<br/>procedure call standard"]
            H["ARM64 AAPCS64<br/>64-bit calling standard"]
        end
        
        subgraph "Implementation Details"
            I["Parameter Registers<br/>%rdi, %rsi, %rdx, %rcx"]
            J["Stack Alignment<br/>16-byte boundary"]
            K["Red Zone<br/>128-byte area"]
            L["Callee-Saved<br/>%rbx, %rbp, %r12-r15"]
        end
    end
    
    A --> B
    B --> E
    E --> I
    E --> J
    E --> K
    E --> L
    
    A --> F
    A --> G  
    A --> H
```

Sources: [README.md:12-15]()

## Dynamic Linking Reference

The shared library documentation provides essential guidance for understanding PLT/GOT mechanisms and runtime linking behavior.

### Shared Library Analysis Framework

```mermaid
graph TB
    subgraph "Dynamic Linking Reference"
        A["dsohowto.pdf<br/>Ulrich Drepper guide"]
        B["Shared Library<br/>.so file analysis"]
        C["Symbol Resolution<br/>runtime binding"]
        
        subgraph "Key Concepts"
            D["Position Independent Code<br/>PIC compilation"]
            E["Global Offset Table<br/>GOT entries"]
            F["Procedure Linkage Table<br/>PLT stubs"]
            G["Dynamic Symbol Table<br/>.dynsym section"]
        end
        
        subgraph "Analysis Tools Integration"
            H["readelf -d<br/>dynamic section"]
            I["objdump -R<br/>relocations"]
            J["ldd command<br/>dependency tracking"]
            K["LD_DEBUG<br/>runtime tracing"]
        end
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    
    B --> H
    B --> I
    B --> J
    B --> K
```

Sources: [README.md:16]()

## Reference Material Cross-Correlation

The reference materials form an interconnected system where ELF specifications, system call documentation, and ABI standards complement each other during reverse engineering analysis.

| Analysis Task | Primary Reference | Supporting References |
|---------------|-------------------|----------------------|
| Function call analysis | ABI specification | ELF symbol tables, syscall documentation |
| Binary parsing | ELF format PDF | Architecture-specific ABI, Linux cross-reference |
| System call tracing | `syscall.2.html` | Syscall table, architecture ABI |
| Dynamic analysis | Shared library guide | ELF dynamic section, PLT/GOT documentation |

Sources: [README.md:6-16]()

---

