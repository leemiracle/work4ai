<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/osx-re-101 · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides essential foundational resources and reference materials for newcomers to macOS and iOS reverse engineering. It covers the critical "Must read" resources that establish fundamental knowledge and the "Keep these handy" reference materials that serve as ongoing technical documentation during analysis work.

For deeper technical concepts about Mach-O format and system internals, see [Core Concepts](#3). For specialized security research techniques, see [Security Research](#4).

## Essential Learning Foundation

The knowledge base is organized around a progression from foundational understanding to specialized technical skills. New practitioners should begin with the must-read resources before moving into hands-on analysis work.

```mermaid
graph TD
    START["New Practitioner"] --> FOUNDATION["Must-Read Resources"]
    FOUNDATION --> REFERENCE["Reference Materials"]
    REFERENCE --> PRACTICE["Hands-on Analysis"]
    
    FOUNDATION --> BLOGS["Security Research Blogs"]
    FOUNDATION --> REPOS["GitHub Repositories"]
    FOUNDATION --> GUIDES["Technical Guides"]
    
    REFERENCE --> SPECS["Format Specifications"]
    REFERENCE --> ABI["ABI Documentation"]
    REFERENCE --> SYSCALLS["System Call References"]
    
    BLOGS --> "reverse.put.as"
    BLOGS --> "PaloAlto Networks Blog"
    BLOGS --> "Synack Research"
    
    REPOS --> "machO-tools"
    REPOS --> "iOSRE"
    
    GUIDES --> "pewpewthespells.com/re"
    
    SPECS --> "Mach-O_File_Format.pdf"
    SPECS --> "loader.h"
    
    ABI --> "Mac_OS_X_ABI_Function_Calls.pdf"
    
    SYSCALLS --> "osx-bsd-syscalls"
    SYSCALLS --> "syscalls.master"
    
    PRACTICE --> ANALYSIS["Binary Analysis"]
    PRACTICE --> DEBUGGING["System Debugging"]
    PRACTICE --> RESEARCH["Security Research"]
```

Sources: [README.md:6-20]()

## Must-Read Resources

### Core Security Research Blogs

These blogs provide ongoing coverage of macOS and iOS security research, vulnerability analysis, and reverse engineering techniques:

| Resource | Focus Area | Key Topics |
|----------|------------|------------|
| `reverse.put.as` | macOS/iOS Reverse Engineering | Binary analysis, malware research, kernel exploitation |
| `blog.paloaltonetworks.com/tag/mac-os-x/` | macOS Security Research | Threat analysis, malware investigation |
| `synack.com/blog/r-d-projects/os-x-security-research/` | OSX Security Research | Vulnerability research, exploitation techniques |
| `pewpewthespells.com/re.html` | Reverse Engineering | Technical guides, tool usage, methodology |

### Essential GitHub Repositories

Key repositories containing tools and resources for macOS/iOS reverse engineering:

```mermaid
graph LR
    TOOLS["Essential Tools"] --> MACHO["machO-tools"]
    TOOLS --> IOSRE["iOSRE"]
    
    MACHO --> ANALYSIS["Mach-O Analysis"]
    MACHO --> PARSING["Binary Parsing"]
    MACHO --> MODIFICATION["Binary Modification"]
    
    IOSRE --> JAILBREAK["iOS Jailbreaking"]
    IOSRE --> EXPLOITATION["iOS Exploitation"]
    IOSRE --> RESEARCH["iOS Research Tools"]
    
    ANALYSIS --> "otool"
    ANALYSIS --> "nm"
    ANALYSIS --> "lipo"
    
    PARSING --> "MachOParser"
    PARSING --> "MachOView"
    
    MODIFICATION --> "insert_dylib"
    MODIFICATION --> "optool"
    
    JAILBREAK --> "Cydia"
    JAILBREAK --> "Substrate"
    
    EXPLOITATION --> "kernel_exploit"
    EXPLOITATION --> "privilege_escalation"
```

Sources: [README.md:12-13]()

## Reference Materials

### Critical Technical Documentation

These documents should be kept readily accessible during analysis work as they contain essential format specifications and system call references:

| Document | Type | Purpose |
|----------|------|---------|
| `Mach-O_File_Format.pdf` | Format Specification | Complete Mach-O binary format reference |
| `Mac_OS_X_ABI_Function_Calls.pdf` | ABI Documentation | Function calling conventions and ABI details |
| `loader.h` | Source Headers | Mach-O structure definitions and constants |
| `osx-bsd-syscalls` | System Call Reference | BSD system call documentation |
| `syscalls.master` | System Call Table | Authoritative system call definitions |

### System Interface Mapping

The reference materials map directly to system components and source code structures:

```mermaid
graph TD
    BINARY["Mach-O Binary"] --> LOADER["loader.h structures"]
    BINARY --> FORMAT["Mach-O Format Specification"]
    
    LOADER --> HEADER["mach_header"]
    LOADER --> COMMANDS["load_command"]
    LOADER --> SEGMENTS["segment_command"]
    
    SYSCALLS["System Calls"] --> MASTER["syscalls.master"]
    SYSCALLS --> BSDREF["BSD Reference"]
    
    MASTER --> ENTRY["syscall entries"]
    MASTER --> NUMBERS["syscall numbers"]
    MASTER --> PROTOTYPES["function prototypes"]
    
    ABI["Function Calls"] --> CALLING["calling conventions"]
    ABI --> REGISTERS["register usage"]
    ABI --> STACK["stack layout"]
    
    FORMAT --> UNIVERSAL["Universal Binaries"]
    FORMAT --> SECTIONS["Section Layout"]
    FORMAT --> SYMBOLS["Symbol Tables"]
    
    HEADER --> "magic number"
    HEADER --> "cpu_type"
    HEADER --> "file_type"
    
    COMMANDS --> "LC_SEGMENT"
    COMMANDS --> "LC_SYMTAB"
    COMMANDS --> "LC_DYSYMTAB"
    
    SEGMENTS --> "__TEXT"
    SEGMENTS --> "__DATA"
    SEGMENTS --> "__LINKEDIT"
```

Sources: [README.md:16-20]()

## Resource Access Patterns

### Online vs. Local References

The foundational resources follow a specific access pattern designed for efficient learning and reference:

| Resource Type | Access Pattern | Use Case |
|---------------|----------------|----------|
| Security Blogs | Ongoing Reading | Current research, new techniques |
| GitHub Repositories | Clone/Fork | Tool installation, code examples |
| PDF Specifications | Local Download | Offline reference during analysis |
| Source Headers | Direct Browsing | Structure definitions, constants |
| Online References | Bookmark | Quick lookup during investigation |

### Integration with Analysis Workflow

These resources integrate directly into the reverse engineering workflow:

```mermaid
graph LR
    TARGET["Target Binary"] --> IDENTIFY["Identify Format"]
    IDENTIFY --> REFERENCE["Consult References"]
    
    REFERENCE --> MACHOPDF["Mach-O_File_Format.pdf"]
    REFERENCE --> LOADERH["loader.h"]
    
    MACHOPDF --> STRUCTURE["Understand Structure"]
    LOADERH --> CONSTANTS["Get Constants"]
    
    STRUCTURE --> ANALYSIS["Static Analysis"]
    CONSTANTS --> PARSING["Parse Headers"]
    
    ANALYSIS --> FUNCTIONS["Function Analysis"]
    FUNCTIONS --> ABI["ABI Documentation"]
    
    ABI --> CALLING["Calling Conventions"]
    CALLING --> DYNAMIC["Dynamic Analysis"]
    
    DYNAMIC --> SYSCALLS["System Calls"]
    SYSCALLS --> MASTER["syscalls.master"]
    SYSCALLS --> BSDREF["BSD Reference"]
    
    MASTER --> TRACE["System Call Tracing"]
    BSDREF --> UNDERSTAND["Understand Behavior"]
```

Sources: [README.md:6-20]()

## Preparation for Advanced Topics

These foundational resources prepare practitioners for the more advanced topics covered in subsequent sections:

- **Must-read blogs** provide context for current research directions and methodologies
- **GitHub repositories** offer practical tools and code examples for hands-on learning  
- **Format specifications** enable deep binary analysis required for malware research
- **ABI documentation** supports advanced debugging and exploitation techniques
- **System call references** facilitate kernel-level analysis and KEXT development

The progression from these foundational resources leads naturally into the core concepts covered in [Core Concepts](#3), specialized security techniques in [Security Research](#4), and advanced topics in [Advanced Topics](#5).

Sources: [README.md:1-128]()

---

