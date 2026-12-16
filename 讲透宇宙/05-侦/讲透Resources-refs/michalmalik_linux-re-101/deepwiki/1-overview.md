<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/linux-re-101 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `linux-re-101` repository serves as a curated knowledge base for Linux reverse engineering, providing structured access to essential resources, documentation, and learning materials. This collection focuses specifically on Linux-based binary analysis, system internals, and security research techniques rather than general reverse engineering concepts.

The knowledge base is organized as a learning-oriented resource collection that progresses from fundamental concepts to specialized advanced topics. For specific technical implementations of analysis tools, see [Analysis Tools and Techniques](#10). For hands-on practice materials, see [Practical Exercises and Challenges](#11).

## Knowledge Base Architecture

The repository follows a hierarchical organization structure designed to support both systematic learning and quick reference access:

```mermaid
graph TD
    A["README.md<br/>Central Index"] --> B["Keep these handy<br/>Quick References"]
    A --> C["Must read<br/>Core Concepts"]
    A --> D["101 - Fundamentals<br/>Beginner Topics"]
    A --> E["201 - Advanced<br/>Deep Dive Topics"]
    A --> F["Specialized Domains"]
    
    F --> G["Packers & Obfuscation"]
    F --> H["Exploitation Techniques"]
    F --> I["Anti-techniques & Evasion"]
    F --> J["Virus & Infection Methods"]
    F --> K["Kernel & Rootkits"]
    F --> L["Analysis Tools & Methods"]
    F --> M["Research & Development"]
    F --> N["Practical Exercises"]
    
    B --> D
    C --> D
    D --> E
    E --> G
    E --> H
    E --> I
```

**Sources:** [README.md:1-280]()

## Resource Organization Structure

The knowledge base categorizes resources into distinct functional areas that correspond to different aspects of Linux reverse engineering:

```mermaid
graph LR
    subgraph "Foundation Layer"
        A["syscall.2.html<br/>System Call Reference"]
        B["ELF_Format.pdf<br/>Binary Structure"]
        C["x86-64.org ABI<br/>Architecture Specs"]
    end
    
    subgraph "Core Knowledge"
        D["elf-binaries-analysis<br/>ELF Understanding"]
        E["linux-system-calls<br/>Kernel Interface"]
        F["linux-anti-debugging<br/>Evasion Techniques"]
    end
    
    subgraph "Advanced Topics"
        G["plt-got-mechanisms<br/>Dynamic Linking"]
        H["position-independent-code<br/>PIC Implementation"]
        I["binary-relocations<br/>Address Resolution"]
    end
    
    subgraph "Specialized Areas"
        J["runtime-encryption<br/>Binary Protection"]
        K["shellcode-development<br/>Exploitation"]
        L["elf-virus-techniques<br/>Infection Methods"]
        M["kernel-rootkits<br/>System Manipulation"]
    end
    
    A --> D
    B --> D
    C --> G
    D --> G
    E --> F
    G --> H
    H --> I
    I --> J
    D --> K
    K --> L
    F --> M
```

**Sources:** [README.md:6-17](), [README.md:18-33](), [README.md:59-74]()

## Learning Progression Pathways

The knowledge base supports multiple learning tracks based on experience level and specialization goals:

| **Level** | **Section** | **Focus Areas** | **Key Resources** |
|-----------|-------------|----------------|------------------|
| Reference | Keep these handy | Quick lookups | `syscall.2.html`, ELF specs, ABI docs |
| Foundation | Must read | Core concepts | ELF analysis, system calls, anti-debugging |
| Beginner | 101 | Fundamentals | Assembly guides, ELF dissection, startup process |
| Intermediate | 201 | Advanced linking | PLT/GOT, PIC, relocations, dynamic linking |
| Specialized | Domain-specific | Expert topics | Exploitation, malware, kernel, tools |

**Sources:** [README.md:6-17](), [README.md:18-33](), [README.md:34-58](), [README.md:59-74]()

## Technical Domain Ecosystem

The knowledge base covers interconnected technical domains that build upon each other:

```mermaid
graph TB
    subgraph "Binary Analysis Foundation"
        A["ELF Format Structure<br/>elf-binaries-analysis"]
        B["System Call Interface<br/>linux-system-calls"]
        C["Memory Layout<br/>program-startup-process"]
    end
    
    subgraph "Execution Environment"
        D["Dynamic Linking<br/>plt-got-mechanisms"]
        E["Program Loading<br/>statically-linked-programs"]
        F["ABI Conventions<br/>x86-64-abi-specs"]
    end
    
    subgraph "Security & Evasion"
        G["Anti-debugging<br/>linux-anti-debugging"]
        H["Code Obfuscation<br/>runtime-encryption"]
        I["Binary Protection<br/>elf-packers-encrypters"]
    end
    
    subgraph "Analysis & Tools"
        J["Static Analysis<br/>radare2-analysis"]
        K["Dynamic Analysis<br/>gdb-debugging-tips"]
        L["Specialized Tools<br/>elfparser-lief"]
    end
    
    A --> D
    B --> C
    C --> E
    F --> D
    A --> G
    G --> H
    H --> I
    A --> J
    C --> K
    J --> L
```

**Sources:** [README.md:75-92](), [README.md:107-125](), [README.md:199-215](), [README.md:237-249]()

## Navigation and Usage Patterns

The knowledge base supports different usage patterns based on user needs:

```mermaid
flowchart TD
    A["Entry Point<br/>README.md"] --> B{"Usage Pattern?"}
    
    B -->|"Quick Reference"| C["Keep these handy<br/>syscall.2.html<br/>ELF_Format.pdf<br/>ABI specifications"]
    
    B -->|"Systematic Learning"| D["Learning Path<br/>Must read → 101 → 201<br/>→ Specialization"]
    
    B -->|"Problem Solving"| E["Domain-Specific<br/>Direct to relevant section<br/>Cross-reference related topics"]
    
    C --> F["Applied Analysis<br/>Real-world application"]
    D --> F
    E --> F
    
    F --> G["Knowledge Validation<br/>Practical exercises<br/>Tool application"]
    
    G --> H["Skill Development<br/>Advanced specialization<br/>Research contribution"]
```

**Sources:** [README.md:1-5](), [README.md:192-198](), [README.md:216-236]()

## Resource Integration Framework

The knowledge base emphasizes the interconnected nature of Linux reverse engineering concepts, where understanding in one area enhances comprehension in others. Each resource type serves specific functions:

- **Documentation resources** provide authoritative technical specifications
- **Educational content** offers structured learning with practical examples  
- **Tool resources** enable hands-on analysis and development
- **Research materials** present cutting-edge techniques and methodologies

The curated nature ensures that each resource has been selected for its relevance to Linux-specific reverse engineering challenges, avoiding generic materials that don't address the unique aspects of Linux binary analysis and system internals.

**Sources:** [README.md:4](), [README.md:216-280]()

---

