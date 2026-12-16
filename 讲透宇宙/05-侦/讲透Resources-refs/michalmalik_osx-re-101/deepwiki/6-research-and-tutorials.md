<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/osx-re-101 · page 6 Research and Tutorials · fetched 2026-11-16 -->

# Research and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the comprehensive collection of research papers, practical tutorials, and real-world case studies that form the advanced learning materials for macOS and iOS reverse engineering. These resources bridge theoretical knowledge with practical application, providing both academic insights and hands-on guidance for security researchers and reverse engineers.

For foundational concepts and basic techniques, see [Core Concepts](#3). For specialized security research topics, see [Security Research](#4). For advanced kernel-focused topics, see [Advanced Topics](#5).

## Research Categories and Learning Pathways

The research and tutorial ecosystem spans multiple interconnected domains, each contributing to the overall understanding of Apple platform security.

### Research Domain Architecture

```mermaid
graph TB
    subgraph "Practical Tutorials"
        A[CrackmeAnalysis]
        B[BinaryReversing] 
        C[HopperDisassemblerTutorials]
        D[LLDBDebugging]
    end
    
    subgraph "iOS Research"
        E[JailbreakDevelopment]
        F[iOSKernelExploitation]
        G[SandboxEscaping]
        H[SecureEnclaveAnalysis]
    end
    
    subgraph "macOS Kernel Research"
        I[XNUKernelExploitation]
        J[KernelHeapAnalysis]
        K[PrivilegeEscalation]
        L[KextDebugging]
    end
    
    subgraph "System Analysis"
        M[OpenBSMAuditing]
        N[MACFFramework]
        O[IPCAnalysis]
        P[SandboxAnalysis]
    end
    
    subgraph "Vulnerability Research"
        Q[UseAfterFreeExploits]
        R[HeapExploitation]
        S[CVEAnalysis]
        T[ExploitDevelopment]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    F --> G
    G --> H
    
    I --> J
    J --> K
    K --> L
    
    M --> N
    N --> O
    O --> P
    
    Q --> R
    R --> S
    S --> T
    
    B --> I
    D --> L
    F --> I
    H --> N
    P --> Q
```

Sources: [README.md:52-79]()

### Tutorial and Research Progression

```mermaid
graph LR
    subgraph "Entry Level"
        A[crackme_reversing]
        B[hopper_analysis]
        C[basic_debugging]
    end
    
    subgraph "Intermediate"
        D[ios_app_reversing] 
        E[kernel_debugging]
        F[vulnerability_analysis]
    end
    
    subgraph "Advanced"
        G[jailbreak_development]
        H[kernel_exploitation]
        I[secure_enclave_research]
    end
    
    subgraph "Expert"
        J[zero_day_research]
        K[exploit_chain_development]
        L[system_internals_research]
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
    
    F --> H
    E --> G
    D --> I
```

Sources: [README.md:54-78]()

## Research Topic Classification

The research materials are organized into distinct categories based on technical focus and complexity level.

| Category | Focus Area | Key Techniques | Target Audience |
|----------|------------|----------------|-----------------|
| **Practical Reversing** | Binary analysis, crackmes | Static analysis, debugging, decompilation | Beginners to Intermediate |
| **iOS Security** | Mobile platform security | Jailbreaking, kernel exploitation, sandbox escape | Intermediate to Advanced |
| **Kernel Research** | System-level security | Privilege escalation, heap exploitation, KEXT analysis | Advanced to Expert |
| **System Analysis** | Platform internals | IPC analysis, auditing, monitoring | Intermediate to Advanced |
| **Vulnerability Research** | Security flaws and exploits | CVE analysis, exploit development, fuzzing | Advanced to Expert |

Sources: [README.md:52-79]()

## Reverse Engineering and Analysis Tutorials

### Practical Binary Analysis

The tutorial collection includes comprehensive guides for hands-on reverse engineering using industry-standard tools and techniques.

**Core Analysis Techniques:**
- `qwertyoruiop_crackme` - Advanced crackme solving with keygen development
- `sandwich_crackme` - Foundation-level binary analysis tutorial  
- `ldpreload_solving` - Dynamic analysis using library preloading
- `hopper_decompiler_analysis` - Static analysis with Hopper Disassembler v3.9.9

**Tool-Specific Tutorials:**
- Hopper Disassembler decompilation and analysis workflows
- LLDB debugging techniques for macOS applications
- Dynamic analysis with `LD_PRELOAD` injection methods
- Binary modification and patching techniques

Sources: [README.md:54-58]()

### iOS Application Reverse Engineering

**Mobile-Specific Techniques:**
- `lyft_ios_reversing` - Real-world iOS application analysis case study
- `ios_812_jailbreak_analysis` - Jailbreak exploit analysis and techniques
- iOS application structure analysis and runtime manipulation
- Mobile sandbox escape and privilege escalation methods

Sources: [README.md:59-60]()

## Kernel Research and Exploitation

### XNU Kernel Security Research

The kernel research section covers advanced topics in macOS and iOS kernel security, including exploitation techniques and defensive mechanisms.

```mermaid
graph TD
    subgraph "Kernel Attack Vectors"
        A[use_after_free_cve_2016_1828]
        B[kernel_heap_exploitation]
        C[privilege_escalation_chains]
        D[el_capitan_kernel_attacks]
    end
    
    subgraph "iOS Kernel Research"
        E[ios_10_kernel_heap]
        F[pegasus_kernel_vulnerability]
        G[ios_93_jailbreak_analysis]
        H[kernel_cache_analysis]
    end
    
    subgraph "Exploitation Techniques"
        I[xnu_kernel_sniper_attacks]
        J[complete_privilege_escalation]
        K[kernel_vulnerability_chaining]
        L[exploit_reliability_techniques]
    end
    
    subgraph "Defense Analysis"
        M[ios_security_enhancements]
        N[sandbox_deepdive_analysis]
        O[secure_enclave_research]
        P[ios_10_security_features]
    end
    
    A --> C
    B --> A
    C --> J
    D --> I
    
    E --> F
    F --> G
    G --> H
    
    I --> K
    J --> L
    K --> L
    
    M --> N
    N --> O
    O --> P
    
    C --> M
    L --> N
```

Sources: [README.md:61-76]()

### Advanced Kernel Analysis Topics

**Privilege Escalation Research:**
- `cve_2016_1828_use_after_free` - Complete macOS privilege escalation analysis
- `keenlab_osx_privilege_escalation` - Single vulnerability to full system compromise
- `el_capitan_kernel_attacks` - XNU kernel exploitation in El Capitan

**iOS Kernel Security:**
- `ios_10_kernel_heap_revisited` - Heap exploitation techniques and mitigations
- `pegasus_ios_kernel_vulnerability` - Analysis of advanced persistent threats
- `ios_security_behind_scenes` - Comprehensive iOS security architecture

**System Internals Analysis:**
- `apple_sandbox_quagmire` - Deep sandbox implementation analysis  
- `macos_ipc_deep_dive` - Inter-process communication security research
- `secure_enclave_demystified` - Hardware security module analysis

Sources: [README.md:61-76]()

## System Monitoring and Analysis Research

### Security Monitoring Frameworks

Advanced research in system monitoring covers both real-time analysis and forensic investigation techniques.

```mermaid
graph LR
    subgraph "Auditing Systems"
        A[openbsm_auditing]
        B[real_time_monitoring]
        C[cozy_openbsm_research]
    end
    
    subgraph "Detection Systems" 
        D[game_engine_threat_detection]
        E[macf_process_monitoring]
        F[behavioral_analysis]
    end
    
    subgraph "Analysis Techniques"
        G[audit_log_analysis]
        H[system_call_tracing]
        I[event_correlation]
    end
    
    A --> B
    B --> C
    C --> G
    
    D --> E
    E --> F
    F --> H
    
    G --> I
    H --> I
    
    A --> D
    B --> E
    C --> F
```

Sources: [README.md:77-78]()

**Key Research Areas:**
- `openbsm_get_cozy` - Comprehensive OpenBSM auditing framework analysis
- `realtime_macos_auditing` - Live system monitoring and event analysis
- `game_engine_threat_detection` - Novel threat detection using Apple's frameworks
- `macf_security_framework` - Mandatory Access Control framework research

## Vulnerability Research and Case Studies

### Historical Vulnerability Analysis

The research collection includes detailed analysis of significant security vulnerabilities and their exploitation techniques.

**Critical CVE Analysis:**
- **CVE-2016-1828**: Use-after-free vulnerability leading to complete privilege escalation
- **PEGASUS**: Advanced persistent threat targeting iOS kernel vulnerabilities  
- **iOS 9.3.3 Jailbreak**: Complete jailbreak chain analysis and security implications

**Exploitation Methodology:**
- Vulnerability discovery and analysis techniques
- Exploit reliability and weaponization methods
- Mitigation bypass and persistence mechanisms
- Chain exploitation for maximum impact

Sources: [README.md:67-73]()

### Research Methodology Framework

```mermaid
graph TB
    subgraph "Discovery Phase"
        A[vulnerability_research]
        B[fuzzing_techniques] 
        C[code_audit_methods]
    end
    
    subgraph "Analysis Phase"
        D[root_cause_analysis]
        E[exploitability_assessment]
        F[impact_evaluation]
    end
    
    subgraph "Development Phase"
        G[poc_development]
        H[exploit_weaponization]
        I[reliability_testing]
    end
    
    subgraph "Documentation Phase"
        J[technical_writeup]
        K[mitigation_analysis]
        L[disclosure_process]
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
    
    F --> G
    E --> I
    D --> H
```

Sources: [README.md:61-78]()

## Specialized Research Areas

### Secure Enclave and Hardware Security

Advanced research into Apple's hardware security implementations and their analysis techniques.

**Hardware Security Research:**
- `secure_enclave_processor_demystified` - Complete SEP architecture analysis
- Hardware-based attestation and secure boot mechanisms
- Cryptographic implementation analysis and side-channel research
- Hardware debugging and extraction techniques

### macOS Rootkit Development Research

**Advanced Persistence Research:**
- `crafting_macos_rootkits` - Comprehensive rootkit development guide
- `mac_os_x_kernel_rootkits_revisited` - Modern kernel-level persistence techniques
- Stealth techniques and detection evasion methods
- System integrity bypass mechanisms

Sources: [README.md:47-48, 75]()

## Research Application and Practice

The research materials provide both theoretical foundations and practical implementation guidance, enabling researchers to apply advanced concepts in real-world scenarios. Each research area builds upon foundational knowledge while introducing cutting-edge techniques and methodologies for Apple platform security analysis.

**Integration Points:**
- Theoretical research connects to practical implementation guides
- Historical vulnerability analysis informs current security practices  
- Advanced exploitation techniques support defensive mechanism development
- System analysis research enables comprehensive security monitoring

Sources: [README.md:52-79]()

---

