<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/AndroidReverse101 · page 3 Crackme Challenges · fetched 2026-11-16 -->

# Crackme Challenges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the progressive Crackme challenge series in AndroidReverse101. Crackme challenges are hands-on reverse engineering exercises designed to validate theoretical knowledge gained from the curriculum stages. Each challenge introduces increasingly sophisticated protection mechanisms, requiring integration of multiple reverse engineering techniques.

The challenge series consists of four progressive difficulty levels, each mapping to specific curriculum stages (see [Learning Curriculum](#2)). Detailed analysis of each individual challenge is covered in their respective sections: [Level 01](#3.1), [Level 02](#3.2), [Level 03](#3.3), and [Level 04](#3.4). For curriculum stage details, see [Stage 1](#2.1), [Stage 2](#2.2), and [Stage 3](#2.3).

**Sources**: [README.md:90-98]()

---

## Challenge Series Overview

The Crackme series implements a scaffolded learning approach where each level builds upon skills from previous challenges while introducing new attack surfaces and defense mechanisms. The progression ensures students develop comprehensive reverse engineering capabilities across all layers of Android application security.

### Challenge Progression Structure

```mermaid
graph TB
    subgraph "Level 01: Basic Security (⭐)"
        L1["UnCrackable-Level1.apk<br/>OWASP MSTG Foundation"]
        L1 --> L1C1["Root Detection<br/>3 implementation checks"]
        L1 --> L1C2["Debug Detection<br/>ApplicationInfo.isDebuggerConnected()"]
        L1 --> L1C3["Secret Validation<br/>AES-encrypted string"]
    end
    
    subgraph "Level 02: Native Analysis (⭐⭐)"
        L2["UnCrackable-Level2.apk<br/>OWASP MSTG Intermediate"]
        L2 --> L2C1["Enhanced Root Detection<br/>Native layer checks"]
        L2 --> L2C2["Native Library<br/>libfoo.so analysis"]
        L2 --> L2C3["JNI Validation<br/>Java ↔ Native bridge"]
    end
    
    subgraph "Level 03: Advanced Obfuscation (⭐⭐⭐)"
        L3["UnCrackable-Level3.apk<br/>OWASP MSTG Advanced"]
        L3 --> L3C1["ProGuard/R8 Obfuscation<br/>Symbol name mangling"]
        L3 --> L3C2["Anti-Tampering<br/>Signature verification"]
        L3 --> L3C3["Dynamic Code Loading<br/>DEX unpacking"]
    end
    
    subgraph "Level 04: Real-World Application (⭐⭐⭐⭐)"
        L4["r2pay v0.9 / v1.0<br/>radare2 CTF Challenge"]
        L4 --> L4C1["Payment Logic<br/>Transaction validation"]
        L4 --> L4C2["API Security<br/>Backend protocol"]
        L4 --> L4C3["Version Analysis<br/>Binary diff comparison"]
    end
    
    L1 -->|"Complexity Increase"| L2
    L2 -->|"Complexity Increase"| L3
    L3 -->|"Complexity Increase"| L4
    
    Stage1["Stage 1 Curriculum<br/>Day 1-20"] -.->|"Prepares for"| L1
    Stage2["Stage 2 Curriculum<br/>Day 21-50"] -.->|"Prepares for"| L2
    Stage2 -.->|"Prepares for"| L3
    Stage3["Stage 3 Curriculum<br/>Day 51-100"] -.->|"Prepares for"| L4
```

**Sources**: [README.md:90-98](), Diagram 5 from architecture overview

---

## Challenge Difficulty Levels

| Level | Application | Source | Difficulty | Primary Focus | Key Technologies |
|-------|------------|--------|------------|---------------|------------------|
| **01** | UnCrackable-Level1.apk | OWASP MSTG | ⭐ | Java-layer protections | Root detection, Debug detection, AES crypto |
| **02** | UnCrackable-Level2.apk | OWASP MSTG | ⭐⭐ | Native code analysis | JNI, `.so` libraries, Native hooking |
| **03** | UnCrackable-Level3.apk | OWASP MSTG | ⭐⭐⭐ | Advanced obfuscation | ProGuard/R8, Anti-tampering, DEX unpacking |
| **04** | r2pay v0.9/v1.0 | radare2 CTF | ⭐⭐⭐⭐ | Real-world security | Payment protocols, API security, Binary diffing |

**Sources**: [README.md:94-98](), Diagram 1 from architecture overview

---

## Curriculum Integration Map

The challenges are strategically placed throughout the curriculum to provide practical validation at appropriate learning stages. Each challenge requires cumulative knowledge from previous curriculum days.

### Challenge-to-Curriculum Mapping

```mermaid
graph LR
    subgraph "Stage 1: Days 1-20"
        D01["Day 1-9<br/>Computer Foundations"]
        D10["Day 10<br/>Dalvik vs ART"]
        D15["Day 15<br/>ARM Assembly Lab"]
        D16["Day 16-18<br/>IDA Pro / Ghidra"]
        D20["Day 20<br/>Intro CTF"]
    end
    
    subgraph "Stage 2: Days 21-50"
        D22["Day 22<br/>APK Decompilation"]
        D24["Day 24-25<br/>Smali Language"]
        D28["Day 28-29<br/>Frida Hooking"]
        D30["Day 30<br/>JNI Analysis"]
        D31["Day 31<br/>Xposed Framework"]
        D33["Day 33<br/>SSL Pinning Bypass"]
        D35["Day 35<br/>Crypto Reversal"]
        D39["Day 39<br/>Anti-Debugging"]
        D40["Day 40-41<br/>Unpacking"]
    end
    
    subgraph "Stage 3: Days 51-100"
        D60["Day 60<br/>Deep CTF Analysis"]
        D70["Day 70<br/>0-Day Discovery"]
        D100["Day 100<br/>Ultimate Challenge"]
    end
    
    subgraph "Challenges"
        L1["Level 01<br/>UnCrackable-Level1"]
        L2["Level 02<br/>UnCrackable-Level2"]
        L3["Level 03<br/>UnCrackable-Level3"]
        L4["Level 04<br/>r2pay"]
    end
    
    D01 --> D10 --> D20
    D20 --> L1
    
    D22 --> D24 --> D28
    D28 --> L1
    D28 --> D31
    D30 --> L2
    D31 --> L2
    
    D39 --> D40
    D40 --> L3
    
    D60 --> D70 --> D100
    D100 --> L4
    
    L1 -.->|"Skills Transfer"| L2
    L2 -.->|"Skills Transfer"| L3
    L3 -.->|"Skills Transfer"| L4
```

**Sources**: [README.md:17-81](), Diagram 2 from architecture overview

---

## Attack Surface Breakdown by Level

Each challenge exposes different attack surfaces, requiring specific toolchains and techniques taught in corresponding curriculum stages.

### Level-Specific Attack Surfaces

| Attack Surface | Level 01 | Level 02 | Level 03 | Level 04 |
|----------------|----------|----------|----------|----------|
| **Java Layer** | Root detection (3 checks), Debug detection, `MainActivity.a()` | Enhanced checks, JNI bridge calls | ProGuard obfuscation, Symbol mangling | Payment validation logic |
| **Native Layer** | - | `libfoo.so`, ARM assembly, Native functions | - | Binary versioning, Native crypto |
| **Crypto Layer** | `AES` decryption, Secret string | Native-level validation | Dynamic key generation | Transaction signing |
| **Anti-Analysis** | `ApplicationInfo.FLAG_DEBUGGABLE` | Native debug detection | Signature checks, Tamper detection | API authentication |
| **Dynamic Behavior** | Static protections | Static + Dynamic hooks | Runtime code loading | Network protocol |

**Sources**: Diagram 4 and Diagram 5 from architecture overview

---

## Bypass Methodology Progression

### Technique Evolution Across Levels

```mermaid
graph TD
    subgraph "Level 01 Bypass Techniques"
        L1T1["Smali Patching<br/>apktool d/b workflow"]
        L1T2["Xposed Hooking<br/>sg.vantagepoint.a.c methods"]
        L1T3["Frida Hooking<br/>Java.use 'MainActivity'"]
    end
    
    subgraph "Level 02 Bypass Techniques"
        L2T1["Native Hooking<br/>Interceptor.attach libc"]
        L2T2["IDA Pro Disassembly<br/>ARM instruction analysis"]
        L2T3["GDB/LLDB Debugging<br/>Breakpoint on JNI_OnLoad"]
    end
    
    subgraph "Level 03 Bypass Techniques"
        L3T1["Memory Dumping<br/>Runtime DEX extraction"]
        L3T2["Multi-layer Frida Scripts<br/>Nested hook chains"]
        L3T3["DEX Unpacking<br/>dex2oat analysis"]
    end
    
    subgraph "Level 04 Bypass Techniques"
        L4T1["Protocol Analysis<br/>Burp Suite proxy"]
        L4T2["Crypto Breaking<br/>Algorithm extraction"]
        L4T3["Binary Diff<br/>radiff2 v0.9 vs v1.0"]
    end
    
    Tools1["apktool<br/>baksmali<br/>Xposed<br/>Frida"]
    Tools2["IDA Pro<br/>Ghidra<br/>LLDB<br/>GDB"]
    Tools3["Frida-dexdump<br/>Memory mappers<br/>dex2oat"]
    Tools4["Burp Suite<br/>radare2<br/>Binary diff tools"]
    
    Tools1 -.->|"Static Analysis"| L1T1
    Tools1 -.->|"Dynamic Hooking"| L1T2
    Tools1 -.->|"Runtime Injection"| L1T3
    
    Tools2 -.->|"Disassembly"| L2T2
    Tools2 -.->|"Native Debug"| L2T3
    Tools1 -.->|"Advanced Hooks"| L2T1
    
    Tools3 -.->|"Runtime Extraction"| L3T1
    Tools1 -.->|"Complex Scripts"| L3T2
    Tools3 -.->|"AOT Analysis"| L3T3
    
    Tools4 -.->|"Network Intercept"| L4T1
    Tools1 -.->|"Crypto Hooks"| L4T2
    Tools4 -.->|"Version Compare"| L4T3
```

**Sources**: Diagram 3 from architecture overview, [README.md:111-119]()

---

## Directory Structure and File Organization

### Challenge File Layout

The Crackme challenges are organized in the repository under the `Crackmes/Android/` directory structure:

```
Crackmes/
└── Android/
    ├── Level_01/
    │   ├── UnCrackable-Level1.apk
    │   └── README.md
    ├── Level_02/
    │   ├── UnCrackable-Level2.apk
    │   └── README.md
    ├── Level_03/
    │   ├── UnCrackable-Level3.apk
    │   └── README.md
    └── Level_04/
        ├── r2pay-v0.9.apk
        ├── r2pay-v1.0.apk
        └── README.md
```

Each level directory contains:
- **APK file**: The challenge application binary
- **README.md**: Detailed analysis documentation including protection mechanisms, bypass techniques, and solution walkthroughs

**Sources**: Repository structure inference from [README.md:94-98]()

---

## Skill Prerequisites by Level

### Required Knowledge Matrix

| Skill Domain | Level 01 | Level 02 | Level 03 | Level 04 |
|--------------|----------|----------|----------|----------|
| **Assembly Language** | Basic ARM understanding | ARM32/ARM64 proficiency | - | ARM64 advanced |
| **Smali Language** | Read/modify Smali code | - | Obfuscated Smali analysis | - |
| **Frida Scripting** | Basic Java hooks | Native Interceptor.attach | Multi-target hooking | Protocol hooking |
| **Xposed Development** | Module development | - | - | - |
| **Native Analysis** | - | IDA Pro/Ghidra usage | - | Advanced disassembly |
| **Crypto Analysis** | AES algorithm understanding | - | Dynamic crypto analysis | Protocol crypto |
| **Network Analysis** | - | - | - | Burp Suite, Protocol analysis |
| **Binary Analysis** | - | - | DEX format knowledge | Binary diffing |

**Sources**: Diagram 5 from architecture overview, [README.md:28-81]()

---

## Learning Objectives by Challenge

### Level 01: Foundation Security Mechanisms
**Curriculum Alignment**: Days 1-20 (Stage 1), Days 21-32 (Stage 2)

**Learning Goals**:
- Identify and bypass root detection implementations
- Understand debug detection mechanisms using `ApplicationInfo.FLAG_DEBUGGABLE`
- Analyze AES cryptographic implementations in Android applications
- Master Smali code modification and APK repackaging workflow
- Implement Xposed and Frida hooks for Java-layer method interception

**Key Protection Mechanisms**:
1. Root detection: Three separate implementation checks
2. Debug detection: Runtime debugger connection monitoring
3. Secret validation: AES-encrypted string comparison

**Bypass Approaches**:
- **Static**: Smali patching via `apktool` decompile-modify-rebuild cycle
- **Dynamic (Xposed)**: Hook `sg.vantagepoint.a.c` methods to bypass checks
- **Dynamic (Frida)**: Runtime method replacement using `Java.use()` API

**Sources**: [README.md:94-96](), Diagram 5 from architecture overview

---

### Level 02: Native Code Security
**Curriculum Alignment**: Days 28-30 (Stage 2)

**Learning Goals**:
- Analyze JNI (Java Native Interface) bridge implementations
- Reverse engineer ARM native libraries (`.so` files)
- Use IDA Pro/Ghidra for disassembly and decompilation
- Implement native-level Frida hooks using `Interceptor.attach()`
- Debug native code with LLDB/GDB breakpoints

**Key Protection Mechanisms**:
1. Native library integration: `libfoo.so` validation logic
2. JNI method calls: Java-to-native function bridges
3. Enhanced root detection: Native-layer implementation

**Bypass Approaches**:
- **Native Hooking**: Frida `Interceptor.attach()` on native functions
- **Disassembly Analysis**: IDA Pro ARM instruction-level analysis
- **Runtime Debugging**: GDB/LLDB breakpoints on `JNI_OnLoad`

**Sources**: [README.md:97-98](), [README.md:59-60]() (Day 30 JNI)

---

### Level 03: Advanced Protection Mechanisms
**Curriculum Alignment**: Days 34, 39-41 (Stage 2)

**Learning Goals**:
- Analyze ProGuard/R8 obfuscated code structures
- Detect and bypass anti-tampering signature checks
- Extract dynamically loaded DEX files from memory
- Understand DEX unpacking and runtime code loading
- Implement multi-layer Frida hook chains

**Key Protection Mechanisms**:
1. Code obfuscation: ProGuard/R8 symbol name mangling
2. Anti-tampering: Application signature verification
3. Dynamic loading: Runtime DEX injection and execution

**Bypass Approaches**:
- **Memory Dumping**: Runtime DEX extraction using Frida-dexdump
- **Multi-layer Hooking**: Nested Frida scripts for complex protection
- **DEX Analysis**: `dex2oat` analysis for AOT-compiled code

**Sources**: [README.md:63]() (Day 34 obfuscation), [README.md:68-70]() (Days 39-41)

---

### Level 04: Real-World Application Security
**Curriculum Alignment**: Days 60-100 (Stage 3)

**Learning Goals**:
- Analyze payment application transaction validation logic
- Reverse engineer API communication protocols
- Perform binary differential analysis between versions
- Extract and analyze cryptographic signing implementations
- Integrate multiple reverse engineering techniques for comprehensive analysis

**Key Protection Mechanisms**:
1. Payment logic: Transaction validation and processing
2. API security: Backend communication protocol
3. Version evolution: Security improvements from v0.9 to v1.0

**Bypass Approaches**:
- **Protocol Analysis**: Burp Suite interception and replay
- **Crypto Breaking**: Algorithm extraction and reimplementation
- **Binary Diff**: `radiff2` comparison of v0.9 vs v1.0 implementations

**Sources**: Diagram 5 from architecture overview, [README.md:79-81]() (Days 60-100)

---

## Tool Utilization Matrix

### Required Tools by Challenge Level

```mermaid
graph TB
    subgraph "Static Analysis Tools"
        T1["apktool<br/>APK decompile/rebuild"]
        T2["baksmali<br/>DEX to Smali"]
        T3["jadx<br/>Java decompiler"]
        T4["IDA Pro<br/>Binary analysis"]
        T5["Ghidra<br/>NSA disassembler"]
        T6["radare2<br/>Binary framework"]
    end
    
    subgraph "Dynamic Analysis Tools"
        T7["Frida<br/>Runtime instrumentation"]
        T8["Xposed<br/>Framework hooks"]
        T9["LLDB/GDB<br/>Native debuggers"]
        T10["logcat<br/>Log monitoring"]
    end
    
    subgraph "Network Tools"
        T11["Burp Suite<br/>HTTP proxy"]
        T12["Wireshark<br/>Packet capture"]
    end
    
    subgraph "Utility Tools"
        T13["ADB<br/>Android Debug Bridge"]
        T14["Frida-dexdump<br/>Memory extraction"]
        T15["radiff2<br/>Binary diff"]
    end
    
    L1["Level 01"] --> T1
    L1 --> T2
    L1 --> T3
    L1 --> T7
    L1 --> T8
    L1 --> T13
    
    L2["Level 02"] --> T4
    L2 --> T5
    L2 --> T7
    L2 --> T9
    L2 --> T13
    
    L3["Level 03"] --> T7
    L3 --> T14
    L3 --> T3
    L3 --> T13
    
    L4["Level 04"] --> T6
    L4 --> T15
    L4 --> T11
    L4 --> T12
    L4 --> T7
    L4 --> T13
```

**Sources**: [README.md:111-119](), Diagram 3 from architecture overview

---

## Success Criteria and Validation

### Challenge Completion Indicators

Each Crackme challenge has specific success criteria that validate comprehension of reverse engineering concepts:

**Level 01 Success Criteria**:
- Extract the secret string hidden in the application
- Demonstrate at least one bypass method (Smali/Xposed/Frida)
- Document the protection mechanism analysis process

**Level 02 Success Criteria**:
- Identify and analyze the native library's validation logic
- Successfully hook native functions to bypass checks
- Demonstrate understanding of JNI bridge architecture

**Level 03 Success Criteria**:
- Extract obfuscated code from memory
- Bypass anti-tampering signature verification
- Analyze dynamically loaded DEX components

**Level 04 Success Criteria**:
- Reverse engineer payment validation logic
- Analyze and document API communication protocol
- Perform differential analysis between v0.9 and v1.0
- Extract cryptographic signing implementation

**Sources**: Inference from Diagram 5 learning objectives

---

## Challenge Progression Recommendations

### Recommended Learning Path

The optimal approach to the Crackme series follows a sequential progression:

1. **Complete Stage 1 Curriculum (Days 1-20)** before attempting Level 01
2. **Complete Days 21-32 (Stage 2 basics)** before attempting Level 01
3. **Master Frida and Xposed (Days 28-31)** before attempting Level 02
4. **Complete JNI analysis (Day 30)** before attempting Level 02
5. **Study obfuscation and unpacking (Days 34, 40-41)** before attempting Level 03
6. **Complete Stage 3 curriculum (Days 51-100)** before attempting Level 04

### Time Allocation Estimates

| Level | Estimated Time | Prerequisite Days | Skills Required |
|-------|----------------|-------------------|-----------------|
| 01 | 4-8 hours | Days 1-32 | Smali, Frida, Xposed basics |
| 02 | 8-12 hours | Days 1-30 + native analysis | IDA Pro, native hooking |
| 03 | 12-16 hours | Days 1-41 + obfuscation | Memory dumping, DEX analysis |
| 04 | 16-24 hours | Days 1-100 (complete) | Protocol analysis, binary diff |

**Sources**: Inference from curriculum structure and Diagram 2

---

## External Resources and References

### Official Challenge Sources

- **OWASP MSTG UnCrackable Series**: Level 01, 02, 03 are part of the OWASP Mobile Security Testing Guide's practical challenges
- **radare2 CTF**: Level 04 (r2pay) is from the radare2 community's CTF challenge collection

### Related CTF Platforms

Students should practice similar challenges on external platforms to reinforce skills:
- **CTFTime**: Android reverse engineering challenges
- **Hacker101 CTF**: Mobile security modules
- **HackTheBox**: Android application challenges

For more information on external learning resources, see [Tools and Ecosystem](#5).

**Sources**: [README.md:146-156](), [README.md:168-176]()

---

