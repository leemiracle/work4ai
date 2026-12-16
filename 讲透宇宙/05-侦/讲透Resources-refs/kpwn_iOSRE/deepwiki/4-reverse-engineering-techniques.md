<!-- source: DeepWiki mcp.deepwiki.com · repo kpwn/iOSRE · page 4 Reverse Engineering Techniques · fetched 2026-11-16 -->

# Reverse Engineering Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/Bypassing-AMFI.md](wiki/Bypassing-AMFI.md)
- [wiki/Disassemblers.md](wiki/Disassemblers.md)

</details>



This document provides a comprehensive overview of practical methodologies and techniques for analyzing iOS binaries, bypassing security protections, and understanding system behavior. The techniques covered range from static analysis of Mach-O files to dynamic analysis of running processes, with emphasis on real-world approaches used by security researchers.

For detailed information about specific tools, see [Disassemblers and Analysis Tools](#4.1). For firmware-specific techniques, see [Firmware Analysis and Extraction](#4.2). For security mechanism bypass methods, see [Security Bypass Techniques](#4.3). For browser-focused analysis, see [WebKit and Browser Exploitation](#4.4).

## Reverse Engineering Workflow

The iOS reverse engineering process typically follows a structured workflow that progresses from static analysis to dynamic analysis, with iterative refinement based on findings.

### iOS Reverse Engineering Methodology

```mermaid
graph TD
    A["Target Identification"] --> B["Static Analysis Phase"]
    B --> C["Mach-O Binary Analysis"]
    C --> D["Disassembly & CFG Reconstruction"]
    D --> E["Symbol Resolution"]
    E --> F["Dynamic Analysis Phase"]
    F --> G["Runtime Instrumentation"]
    G --> H["Behavior Monitoring"]
    H --> I["Security Assessment"]
    I --> J["Bypass Development"]
    J --> K["Exploitation"]
    
    B --> L["Code Signing Verification"]
    L --> M["Entitlements Analysis"]
    M --> F
    
    F --> N["Debugging Setup"]
    N --> O["Process Attachment"]
    O --> G
    
    I --> P["AMFI Analysis"]
    P --> Q["dyld Hook Points"]
    Q --> J
    
    style C fill:#e1f5fe
    style G fill:#e8f5e8
    style P fill:#fff3e0
```

**Static Analysis Phase**
- Binary format analysis using Mach-O parsers
- Disassembly with tools like IDA Pro, Hopper, or Capstone Engine
- Control flow graph reconstruction
- Cross-reference analysis for function calls and data access

**Dynamic Analysis Phase**  
- Runtime instrumentation using debuggers or frameworks
- System call tracing and monitoring
- Memory analysis and heap inspection
- Network traffic analysis

Sources: [wiki/Disassemblers.md:1-8]()

## Static Analysis Techniques

Static analysis forms the foundation of iOS reverse engineering, focusing on understanding binary structure and code flow without execution.

### Mach-O Analysis Workflow

```mermaid
graph LR
    A["Mach-O Binary"] --> B["mach_header Structure"]
    B --> C["Load Commands"]
    C --> D["LC_SEGMENT_64"]
    C --> E["LC_DYLD_INFO"]
    C --> F["LC_CODE_SIGNATURE"]
    
    D --> G["__TEXT Segment"]
    D --> H["__DATA Segment"]
    
    G --> I["__text Section"]
    G --> J["__cstring Section"]
    
    E --> K["Binding Info"]
    E --> L["Export Trie"]
    
    F --> M["CodeDirectory"]
    F --> N["Entitlements"]
    
    style B fill:#e3f2fd
    style F fill:#fff3e0
    style M fill:#ffebee
```

**Key Analysis Points:**
- Header validation and architecture detection
- Load command parsing for segment layout
- Symbol table analysis for function identification
- Code signature verification and entitlements extraction

### Disassembly Tool Comparison

| Tool | Strengths | Limitations | Use Cases |
|------|-----------|-------------|-----------|
| IDA Pro | Advanced analysis, powerful scripting | Expensive, arm64 support limited | Complex binary analysis |
| Hopper | Affordable, good ARM support | Limited advanced features | General disassembly |
| Capstone Engine | Open source, scriptable | Requires custom loader | Automated analysis |

Sources: [wiki/Disassemblers.md:1-8]()

## Dynamic Analysis Techniques

Dynamic analysis involves runtime examination of iOS applications and system components to understand behavior and identify vulnerabilities.

### Runtime Analysis Framework

```mermaid
graph TB
    A["Target Process"] --> B["debugserver"]
    A --> C["Frida Framework"]
    A --> D["LLDB Debugger"]
    
    B --> E["GDB Protocol"]
    C --> F["JavaScript Instrumentation"]
    D --> G["Python Scripting"]
    
    E --> H["Breakpoint Management"]
    F --> I["Function Hooking"]
    G --> J["Memory Inspection"]
    
    H --> K["Execution Control"]
    I --> K
    J --> K
    
    K --> L["Runtime Behavior Analysis"]
    L --> M["Vulnerability Identification"]
    
    style A fill:#e8f5e8
    style C fill:#e3f2fd
    style L fill:#fff3e0
```

**Runtime Instrumentation Techniques:**
- Function hooking and interception
- Memory patching and runtime modification
- System call monitoring and analysis
- Inter-process communication tracing

Sources: [wiki/Disassemblers.md:7-8]()

## Security Bypass Methodologies

iOS security bypass techniques target specific enforcement mechanisms, with AMFI (AppleMobileFileIntegrity) being a primary focus.

### AMFI Bypass Attack Surface

```mermaid
graph TD
    A["AMFI Enforcement"] --> B["MAC Framework Hooks"]
    B --> C["mach_o_loading Functions"]
    B --> D["mmap Syscall"]
    B --> E["Page Fault Handler"]
    
    C --> F["dyld Dynamic Loader"]
    F --> G["sniffLoadCommands"]
    F --> H["crashIfInvalidSignature"]
    
    G --> I["Load Command Validation"]
    H --> J["Signature Verification"]
    
    I --> K["Executable Segment Check"]
    J --> L["Page Hash Validation"]
    
    K --> M["textreloc Attack Vector"]
    L --> N["Overlapping Segments"]
    
    style A fill:#ffebee
    style F fill:#e8f5e8
    style M fill:#fff3e0
    style N fill:#fff3e0
```

**Historical Attack Vectors:**
- `textreloc` segment marking to bypass protection
- Overlapping segments to confuse validation
- Load command manipulation in stack memory
- Timing attacks between validation phases

### dyld Attack Chain

The dynamic loader represents a critical attack surface due to its role in Mach-O loading and code signature enforcement.

```mermaid
sequenceDiagram
    participant dyld as "dyld Loader"
    participant stack as "Stack Memory"
    participant amfi as "AMFI Framework"
    participant kernel as "XNU Kernel"
    
    dyld->>stack: "Copy load commands (rw- memory)"
    dyld->>dyld: "sniffLoadCommands() validation"
    dyld->>amfi: "Check executable segment requirement"
    amfi->>dyld: "Validation passed"
    dyld->>kernel: "mmap() segments"
    kernel->>dyld: "Segments mapped"
    dyld->>dyld: "crashIfInvalidSignature() check"
    dyld->>kernel: "Page fault triggers hash validation"
    kernel->>amfi: "Signature verification"
    amfi->>kernel: "Enforcement decision"
```

**Key Vulnerabilities:**
- Chicken-and-egg problem in load command validation
- Stack-based load command processing
- Timing window between validation phases
- Segment overlap confusion

Sources: [wiki/Bypassing-AMFI.md:1-17]()

## Analysis Tool Integration

Modern iOS reverse engineering requires integration of multiple tools and techniques for comprehensive analysis.

### Tool Chain Integration

```mermaid
graph LR
    A["IPSW Firmware"] --> B["img4tool"]
    B --> C["Decrypted Kernelcache"]
    C --> D["IDA Pro / Hopper"]
    D --> E["Static Analysis Results"]
    
    F["Live iOS Device"] --> G["debugserver"]
    G --> H["LLDB / Frida"]
    H --> I["Dynamic Analysis Results"]
    
    E --> J["Vulnerability Research"]
    I --> J
    J --> K["Exploit Development"]
    
    style C fill:#e3f2fd
    style E fill:#e8f5e8
    style I fill:#fff3e0
    style J fill:#ffebee
```

**Integration Strategies:**
- Static analysis results inform dynamic analysis targets
- Runtime findings validate static analysis hypotheses  
- Cross-referencing between tools improves accuracy
- Automated scripting bridges tool gaps

## Methodology Best Practices

Effective iOS reverse engineering follows established methodologies that maximize analysis efficiency and minimize detection.

### Analysis Progression Framework

| Phase | Techniques | Tools | Expected Outcomes |
|-------|------------|-------|-------------------|
| Reconnaissance | Binary identification, format analysis | `file`, `otool`, `codesign` | Architecture, signing status |
| Static Analysis | Disassembly, CFG reconstruction | IDA Pro, Hopper, Capstone | Function catalog, call graphs |
| Dynamic Analysis | Runtime instrumentation, behavior monitoring | Frida, LLDB, debugserver | Execution flows, runtime state |
| Vulnerability Assessment | Security mechanism analysis, bypass research | Custom scripts, exploitation frameworks | Attack vectors, exploit primitives |

**Critical Success Factors:**
- Systematic approach to avoid missing attack surfaces
- Documentation of findings for reproducibility
- Iterative refinement based on new discoveries
- Integration of multiple analysis perspectives

Sources: [wiki/Disassemblers.md:1-8](), [wiki/Bypassing-AMFI.md:1-17]()

---

