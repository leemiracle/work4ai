<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/linux-re-101 · page 11 Practical Exercises and Challenges · fetched 2026-11-16 -->

# Practical Exercises and Challenges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers hands-on exercises, crackmes, CTF challenges, and practical tutorials designed to develop Linux reverse engineering skills. The materials range from beginner-friendly crackmes to advanced exploitation challenges, with step-by-step analysis guides using various tools.

For information about analysis tools and methodologies, see [Analysis Tools and Techniques](#10). For exploitation theory and techniques, see [Exploitation Techniques](#7).

## Challenge Categories and Types

The practical exercises in the linux-re-101 knowledge base are organized into several categories, each targeting different skill levels and reverse engineering domains.

### Challenge Type Classification

```mermaid
graph TB
    subgraph "Challenge Categories"
        A["IOLI-crackme"] --> B["Basic Binary Analysis"]
        C["wapiflapi/exrs"] --> D["RE & Exploitation Learning"]
        E["Modern Binary Exploitation"] --> F["Advanced Exploitation"]
        G["Beginners RE Book Exercises"] --> H["Structured Learning Path"]
    end
    
    subgraph "Skill Levels"
        B --> I["Beginner Level"]
        D --> J["Intermediate Level"] 
        F --> K["Advanced Level"]
        H --> I
    end
    
    subgraph "Analysis Domains"
        I --> L["Static Analysis"]
        I --> M["Dynamic Analysis"]
        J --> N["Vulnerability Research"]
        J --> O["Anti-Analysis Evasion"]
        K --> P["Exploitation Development"]
        K --> Q["Advanced Debugging"]
    end
```

Sources: [README.md:192-198]()

### Tool-Based Learning Workflows

```mermaid
graph LR
    subgraph "Challenge Solving Workflow"
        A["Binary Sample"] --> B["Static Analysis Tools"]
        B --> C["radare2/r2"]
        B --> D["objdump/readelf"]
        
        A --> E["Dynamic Analysis Tools"]
        E --> F["gdb"]
        E --> G["strace/ltrace"]
        
        C --> H["Disassembly Analysis"]
        F --> I["Runtime Debugging"]
        
        H --> J["Pattern Recognition"]
        I --> J
        J --> K["Solution Development"]
        
        K --> L["Exploit/Keygen/Patch"]
    end
    
    subgraph "Learning Progression"
        M["IOLI-crackme"] --> N["dustri.org tutorials"]
        N --> O["radare2 walkthroughs"]
        O --> P["Advanced Challenges"]
        P --> Q["Real-world Samples"]
    end
```

Sources: [README.md:194-216]()

## Core Challenge Collections

### IOLI Crackme Series

The IOLI crackme collection serves as the foundational exercise set for learning basic reverse engineering techniques. These challenges progress from simple password checking to more complex obfuscation and anti-debugging techniques.

| Challenge Level | Focus Area | Key Learning Objectives |
|----------------|------------|------------------------|
| crackme0x00 | Basic debugging | String analysis, basic flow control |
| crackme0x01-0x03 | Input validation | Assembly reading, conditional logic |
| crackme0x04-0x06 | Algorithm analysis | Mathematical operations, loop structures |
| crackme0x07-0x09 | Advanced techniques | Anti-debugging, obfuscation |

The IOLI challenges are specifically designed to be solved using `radare2`, with comprehensive walkthroughs available that demonstrate practical usage of r2 commands and analysis techniques.

Sources: [README.md:195](), [README.md:202]()

### Educational Exercise Repositories

The `wapiflapi/exrs` repository provides a structured collection of exercises specifically designed for learning reverse engineering and exploitation techniques. These exercises bridge the gap between basic crackmes and real-world vulnerability research.

```mermaid
graph TB
    subgraph "wapiflapi/exrs Structure"
        A["exrs Repository"] --> B["Reverse Engineering Exercises"]
        A --> C["Exploitation Exercises"]
        
        B --> D["Binary Analysis Tasks"]
        B --> E["Algorithm Reconstruction"]
        B --> F["Obfuscation Defeating"]
        
        C --> G["Buffer Overflow Challenges"]
        C --> H["Format String Exploits"]
        C --> I["Return-Oriented Programming"]
    end
    
    subgraph "Skill Development Path"
        D --> J["Static Analysis Mastery"]
        E --> K["Code Understanding"]
        G --> L["Exploitation Fundamentals"]
        I --> M["Advanced Exploitation"]
    end
```

Sources: [README.md:194]()

### Modern Binary Exploitation Course Materials

The Modern Binary Exploitation course provides advanced challenges that focus on contemporary exploitation techniques and modern mitigation bypasses.

**Challenge Categories:**
- Stack-based buffer overflows
- Heap exploitation techniques  
- Return-oriented programming (ROP)
- Address space layout randomization (ASLR) bypasses
- Stack canary defeats
- Format string exploitation

Sources: [README.md:196](), [README.md:104]()

## Analysis Tutorials and Walkthroughs

### Radare2-Based Analysis Guides

The knowledge base includes comprehensive tutorials demonstrating practical analysis techniques using `radare2` as the primary analysis framework.

#### Core r2 Analysis Workflows

```mermaid
graph TD
    subgraph "radare2 Analysis Pipeline"
        A["r2 binary_file"] --> B["aaa - Auto Analysis"]
        B --> C["pdf @ main - Disassemble Function"]
        C --> D["VV - Visual Mode"]
        
        D --> E["Static Analysis Phase"]
        E --> F["s - Seek to Address"]
        E --> G["px - Hexdump"]
        E --> H["iz - Strings Analysis"]
        
        A --> I["ood - Debug Mode"]
        I --> J["Dynamic Analysis Phase"]
        J --> K["db - Set Breakpoints"]
        J --> L["dc - Continue Execution"]
        J --> M["dr - Register Analysis"]
    end
    
    subgraph "Challenge Solving Techniques"
        N["String Analysis"] --> O["Cross-reference Tracking"]
        O --> P["Control Flow Analysis"]
        P --> Q["Algorithm Reconstruction"]
        Q --> R["Solution Development"]
    end
```

Sources: [README.md:202-213]()

### GDB-Based Debugging Tutorials

The collection includes extensive GDB tutorials covering both basic debugging techniques and advanced analysis methods.

**Key GDB Tutorial Topics:**
- `gdb` command fundamentals and workflow
- Breakpoint setting and management
- Register and memory examination
- Stack frame analysis
- Advanced debugging techniques for anti-debugging bypasses

#### GDB Analysis Methodology

| Analysis Phase | GDB Commands | Purpose |
|---------------|--------------|---------|
| Initial Setup | `gdb ./binary`, `set disassembly-flavor intel` | Environment preparation |
| Static Analysis | `disas main`, `info functions` | Code structure analysis |
| Dynamic Setup | `break main`, `run` | Execution control |
| Runtime Analysis | `stepi`, `info registers`, `x/20x $esp` | Execution tracking |
| Advanced Debugging | `catch syscall`, `info proc mappings` | System interaction analysis |

Sources: [README.md:201]()

## Specialized Analysis Domains

### Golang Binary Analysis

The knowledge base includes specific resources for analyzing Go binaries, which present unique challenges due to Go's runtime and compilation characteristics.

**Go-Specific Analysis Challenges:**
- Runtime type information extraction
- Goroutine analysis
- Go-specific calling conventions
- Binary size and complexity management

Sources: [README.md:208-210]()

### Linux Malware Specimens

Real-world Linux malware samples provide advanced challenges for developing practical analysis skills in a security context.

```mermaid
graph LR
    subgraph "Malware Analysis Workflow"
        A["Linux Malware Sample"] --> B["Static Triage"]
        B --> C["String Extraction"]
        B --> D["Import Analysis"] 
        B --> E["Packer Detection"]
        
        A --> F["Dynamic Analysis"]
        F --> G["Behavioral Monitoring"]
        F --> H["Network Analysis"]
        F --> I["File System Monitoring"]
        
        C --> J["IOC Extraction"]
        G --> J
        J --> K["Threat Attribution"]
    end
    
    subgraph "Analysis Tools Integration"
        L["radare2"] --> M["Static Analysis"]
        N["strace/ltrace"] --> O["System Call Monitoring"]
        P["Wireshark/tcpdump"] --> Q["Network Traffic Analysis"]
    end
```

Sources: [README.md:210](), [README.md:217]()

## Learning Progression Framework

### Beginner to Advanced Pathway

The practical exercises follow a structured progression from basic concepts to advanced techniques:

1. **Foundation Level:** IOLI crackmes 0x00-0x03
2. **Intermediate Level:** IOLI crackmes 0x04-0x06, basic `wapiflapi/exrs` challenges
3. **Advanced Level:** Modern Binary Exploitation challenges, real malware analysis
4. **Expert Level:** Custom challenge development, novel technique research

### Skill Assessment Checkpoints

| Checkpoint | Required Capabilities | Validation Exercises |
|------------|----------------------|---------------------|
| Basic RE Skills | Static analysis, basic debugging | Complete IOLI 0x00-0x03 |
| Intermediate Skills | Algorithm reconstruction, simple exploits | Solve `wapiflapi/exrs` RE challenges |
| Advanced Skills | Complex exploitation, anti-analysis defeat | Complete MBE challenge set |
| Expert Skills | Original research, tool development | Analyze novel malware samples |

Sources: [README.md:192-198](), [README.md:199-216]()

## Integration with Analysis Tools

The practical exercises are designed to work seamlessly with the analysis tools documented in the knowledge base, providing hands-on experience with:

- **Static Analysis:** `radare2`, `objdump`, `readelf`, custom parsers
- **Dynamic Analysis:** `gdb`, `strace`, `ltrace`, custom debugging scripts  
- **Specialized Tools:** Binary modification tools, custom analysis frameworks
- **Development Tools:** Exploit development frameworks, shellcode generators

For comprehensive tool documentation, see [Analysis Tools and Techniques](#10).

Sources: [README.md:199-216](), [README.md:237-248]()

---

