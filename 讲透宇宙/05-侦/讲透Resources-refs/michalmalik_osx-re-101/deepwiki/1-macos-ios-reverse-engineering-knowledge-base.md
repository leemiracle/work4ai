<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/osx-re-101 · page 1 macOS & iOS Reverse Engineering Knowledge Base · fetched 2026-11-16 -->

# macOS & iOS Reverse Engineering Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This knowledge base serves as a comprehensive index and learning resource for macOS and iOS reverse engineering, security research, and kernel-level development. It provides a curated collection of external resources organized into logical categories to support researchers, security professionals, and developers working with Apple's operating systems.

The knowledge base covers foundational concepts, advanced exploitation techniques, malware analysis, kernel extension development, and practical tools. It is designed as a progressive learning resource, from basic concepts to cutting-edge research topics.

For specific technical implementations and code examples, see the specialized sections: [Getting Started](#2) for foundational resources, [Core Concepts](#3) for Mach-O format details, [Security Research](#4) for offensive/defensive techniques, and [Advanced Topics](#5) for kernel-level research.

## Knowledge Base Organization

The knowledge base is structured as a hierarchical learning progression, with each category building upon previous concepts while maintaining clear separation of domains.

### Resource Categories and Technical Domains

```mermaid
graph TB
    subgraph "Foundation["Foundation Layer"]"
        A["Must Read Resources"]
        B["Reference Materials"]
    end
    
    subgraph "Core["Core Technical Concepts"]"
        C["Mach-O Format"]
        D["XNU Kernel"]
        E["Darwin BSD Layer"]
    end
    
    subgraph "Analysis["Analysis Techniques"]"
        F["Static Analysis"]
        G["Dynamic Analysis"]
        H["Kernel Debugging"]
    end
    
    subgraph "Security["Security Research"]"
        I["Malware Analysis"]
        J["Anti-debugging"]
        K["Binary Infection"]
        L["Exploitation"]
    end
    
    subgraph "Advanced["Advanced Topics"]"
        M["KEXT Development"]
        N["iOS Jailbreaking"]
        O["Kernel Exploitation"]
        P["Forensic Analysis"]
    end
    
    subgraph "Tools["Tools and Frameworks"]"
        Q["Hopper Disassembler"]
        R["LLDB Debugger"]
        S["OpenBSM Auditing"]
        T["MACF Framework"]
    end
    
    A --> C
    B --> D
    C --> F
    D --> G
    E --> H
    F --> I
    G --> J
    H --> K
    I --> L
    J --> M
    K --> N
    L --> O
    M --> P
    Q --> F
    R --> G
    S --> P
    T --> M
```

Sources: [README.md:6-128]()

### Technical Architecture Mapping

This diagram shows how the knowledge base categories map to specific Apple system components and development frameworks:

```mermaid
graph LR
    subgraph "Apple_System["Apple System Architecture"]"
        A["ApplicationLayer"]
        B["DarwinBSD"]
        C["XNUKernel"]
        D["HardwareLayer"]
    end
    
    subgraph "FileFormats["File Formats and Structures"]"
        E["MachOLoader"]
        F["UniversalBinary"]
        G["KernelExtensions"]
        H["SystemCallTable"]
    end
    
    subgraph "AnalysisFrameworks["Analysis Frameworks"]"
        I["HopperEngine"]
        J["LLDBFramework"]
        K["OpenBSMAudit"]
        L["MACFFramework"]
    end
    
    subgraph "SecurityDomains["Security Research Domains"]"
        M["BinaryInfection"]
        N["AntiDebugging"]
        O["KernelExploitation"]
        P["iOSJailbreaking"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
    
    I --> M
    J --> N
    K --> O
    L --> P
    
    E --> M
    G --> O
    C --> P
```

Sources: [README.md:16-20](), [README.md:82-96]()

## Resource Classification

The knowledge base categorizes resources based on their technical depth and application domain:

| Category | Technical Focus | Key Resources | Application Domain |
|----------|----------------|---------------|-------------------|
| **Must Read** | Foundation concepts | reverse.put.as, PaloAlto research | Entry-level learning |
| **Reference** | Technical specifications | Mach-O format docs, ABI specs | Daily reference |
| **Basics** | Core concepts | Binary format analysis, execution flow | Fundamental understanding |
| **Security Research** | Offensive/Defensive | Malware analysis, anti-debugging | Security professionals |
| **KEXT Development** | Kernel programming | TrustedBSD, MACF integration | System developers |
| **Advanced Research** | Cutting-edge topics | Kernel exploitation, iOS research | Research community |

Sources: [README.md:6-14](), [README.md:15-21](), [README.md:22-36]()

## Learning Progression Framework

```mermaid
graph TD
    START["New Researcher"] --> FOUNDATION["Must Read Foundation"]
    
    FOUNDATION --> REFERENCE["Establish Reference Library"]
    REFERENCE --> BASICS["Master Mach-O Basics"]
    
    BASICS --> SPECIALIZATION{"Choose Specialization"}
    
    SPECIALIZATION --> MALWARE["Malware Analysis Track"]
    SPECIALIZATION --> KEXT["KEXT Development Track"]
    SPECIALIZATION --> IOS["iOS Research Track"]
    SPECIALIZATION --> FORENSICS["Forensics Track"]
    
    MALWARE --> MAL_BASICS["Binary Infection Techniques"]
    MALWARE --> MAL_ADVANCED["Anti-debugging Methods"]
    
    KEXT --> KEXT_BASICS["Kernel Extension Development"]
    KEXT --> KEXT_ADVANCED["MACF Integration"]
    
    IOS --> IOS_BASICS["iOS Architecture"]
    IOS --> IOS_ADVANCED["Jailbreak Development"]
    
    FORENSICS --> FOR_BASICS["Artifact Analysis"]
    FORENSICS --> FOR_ADVANCED["OpenBSM Auditing"]
    
    MAL_BASICS --> RESEARCH["Advanced Research"]
    MAL_ADVANCED --> RESEARCH
    KEXT_BASICS --> RESEARCH
    KEXT_ADVANCED --> RESEARCH
    IOS_BASICS --> RESEARCH
    IOS_ADVANCED --> RESEARCH
    FOR_BASICS --> RESEARCH
    FOR_ADVANCED --> RESEARCH
    
    RESEARCH --> PRACTICE["Practical Application"]
    PRACTICE --> CRACKMES["Crackmes and Challenges"]
    PRACTICE --> REALWORLD["Real-world Projects"]
```

Sources: [README.md:6-36](), [README.md:37-51](), [README.md:80-96]()

## Core Technical Domains

### Mach-O Binary Format Analysis

The knowledge base extensively covers the Mach-O executable format, which is fundamental to macOS and iOS reverse engineering:

- **Universal Binary structure** and multi-architecture support
- **Mach-O loader.h structures** from XNU kernel source
- **Dynamic linking mechanisms** compared to ELF format
- **Binary infection techniques** and modification methods

Key technical resources include Apple's `loader.h` header definitions and practical analysis tools for binary manipulation.

### XNU Kernel and System Interface

Coverage includes kernel-level programming and system interaction:

- **BSD system calls** interface and `syscalls.master` definitions
- **Kernel Extension (KEXT)** development and debugging
- **MACF (Mandatory Access Control Framework)** integration
- **OpenBSM auditing** for system monitoring

### Security Research Applications

The knowledge base supports both offensive and defensive security research:

- **Binary infection** and **malware persistence** mechanisms
- **Anti-debugging techniques** and **obfuscation methods**
- **Kernel exploitation** and **privilege escalation**
- **iOS jailbreaking** and **mobile security analysis**

Sources: [README.md:22-35](), [README.md:37-50](), [README.md:80-96]()

## Practical Applications and Tools

### Analysis Tools Integration

The knowledge base references specific tools and their applications:

| Tool Category | Specific Tools | Primary Use Case |
|---------------|---------------|------------------|
| **Disassemblers** | Hopper Disassembler | Static binary analysis |
| **Debuggers** | LLDB, kernel debugging | Dynamic analysis |
| **System Monitoring** | OpenBSM, MACF hooks | Runtime behavior analysis |
| **Binary Manipulation** | Mach-O tools, custom loaders | Binary modification |

### Research and Development Workflow

```mermaid
graph LR
    subgraph "Analysis_Phase["Analysis Phase"]"
        A["Static_Analysis"]
        B["Dynamic_Analysis"]
        C["Kernel_Analysis"]
    end
    
    subgraph "Tools_Integration["Tools Integration"]"
        D["Hopper_Disasm"]
        E["LLDB_Debug"]
        F["OpenBSM_Audit"]
    end
    
    subgraph "Development_Phase["Development Phase"]"
        G["KEXT_Development"]
        H["Binary_Modification"]
        I["Exploit_Development"]
    end
    
    subgraph "Validation_Phase["Validation Phase"]"
        J["Kernel_Debugging"]
        K["System_Monitoring"]
        L["Forensic_Analysis"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    G --> J
    H --> K
    I --> L
```

Sources: [README.md:52-78](), [README.md:98-113]()

## Repository Structure and Maintenance

This knowledge base is maintained as a curated collection in the `README.md` file, with resources organized by technical domain and complexity level. The structure supports progressive learning while maintaining clear separation between foundational concepts and advanced research topics.

The repository serves as an index to external resources rather than containing implementation code, making it a living reference that can be updated as the reverse engineering landscape evolves.

Sources: [README.md:1-128]()

---

