<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/AndroidReverse101 · page 2 Learning Curriculum · fetched 2026-11-16 -->

# Learning Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AndroidReverse101 100-day progressive learning curriculum. The curriculum is structured as a sequential learning path divided into three stages of increasing complexity, covering foundational computer architecture through advanced Android reverse engineering techniques. Each stage builds upon previous knowledge and maps directly to practical Crackme challenges for skill validation.

For detailed coverage of individual stages, see:
- Stage 1 details: [Computer Foundations & Reverse Concepts](#2.1)
- Stage 2 details: [APK Reverse Engineering Basics](#2.2)  
- Stage 3 details: [Advanced Reverse & CTF Challenges](#2.3)

For hands-on application of curriculum concepts, see [Crackme Challenges](#3).

For tooling and ecosystem resources referenced throughout the curriculum, see [Tools and Ecosystem](#5).

---

## Curriculum Architecture

The curriculum follows a **100-day progressive learning model** where each day introduces a focused topic with theoretical explanation and practical experiments. The structure is designed for **new learners with no programming experience** to systematically progress to **advanced vulnerability discovery and exploitation**.

### Three-Stage Progression Model

```mermaid
graph TB
    subgraph Stage1["Stage 1: Computer Foundations (Day 1-20)"]
        S1_Foundation["Foundation Topics"]
        S1_Foundation --> S1_Architecture["CPU Architecture & Assembly<br/>Day 3-9"]
        S1_Foundation --> S1_Android["Android Runtime Mechanisms<br/>Day 10-14"]
        S1_Foundation --> S1_Tools["Reverse Engineering Tools<br/>Day 15-19"]
        S1_Architecture --> S1_Milestone["Day 20: CTF Challenge (Introductory)"]
        S1_Android --> S1_Milestone
        S1_Tools --> S1_Milestone
    end
    
    subgraph Stage2["Stage 2: APK Reverse Basics (Day 21-50)"]
        S2_Structure["APK Structure Analysis<br/>Day 21-23"]
        S2_Smali["Smali Language & Modification<br/>Day 24-26"]
        S2_Dynamic["Dynamic Analysis & Hooking<br/>Day 27-31"]
        S2_Attacks["Attack Techniques<br/>Day 32-41"]
        
        S2_Structure --> S2_Smali
        S2_Smali --> S2_Dynamic
        S2_Dynamic --> S2_Attacks
        S2_Attacks --> S2_Milestone["Day 40-41: Hardening & Unpacking"]
    end
    
    subgraph Stage3["Stage 3: Advanced Reverse & CTF (Day 51-100)"]
        S3_CTF["Deep CTF Analysis<br/>Day 60"]
        S3_Vuln["0-Day Vulnerability Discovery<br/>Day 70"]
        S3_Ultimate["Ultimate Challenge<br/>Day 100: Complete APP Reverse"]
        
        S3_CTF --> S3_Vuln
        S3_Vuln --> S3_Ultimate
    end
    
    S1_Milestone -->|"Enables"| S2_Structure
    S2_Milestone -->|"Enables"| S3_CTF
    
    Challenge1["Level 01: UnCrackable-Level1<br/>(Basic Protections)"]
    Challenge2["Level 02: UnCrackable-Level2<br/>(Native Code)"]
    Challenge3["Level 03: UnCrackable-Level3<br/>(Advanced Obfuscation)"]
    Challenge4["Level 04: r2pay<br/>(Payment App Security)"]
    
    S1_Milestone -.->|"Applies to"| Challenge1
    S2_Dynamic -.->|"Applies to"| Challenge2
    S2_Attacks -.->|"Applies to"| Challenge3
    S3_Ultimate -.->|"Applies to"| Challenge4
```

**Sources**: [README.md:17-87]()

---

## Stage 1: Computer Foundations & Reverse Concepts

**Duration**: Day 1-20  
**Objective**: Build foundational understanding of computer architecture, CPU instruction sets, assembly language, and Android runtime mechanisms.

### Daily Topic Breakdown

| Day | Topic File | Core Concepts |
|-----|-----------|---------------|
| Day 1 | `Day_1_什么是逆向工程.md` | Reverse engineering definition, real-world vs software reverse engineering |
| Day 2 | `Day_2_Android_逆向的历史与发展.md` | Android reverse engineering evolution, APK cracking history |
| Day 3 | `Day_3_什么是_CPU_指令集.md` | CISC vs RISC architectures, ARM adoption rationale |
| Day 4 | `Day_4_进制转换_为什么16进制很重要.md` | Binary, decimal, hexadecimal conversion, memory addressing |
| Day 5 | `Day_5_汇编语言基础.md` | Assembly-to-machine code relationship, register fundamentals |
| Day 6 | `Day_6_x86_vs._ARM_汇编.md` | x86 vs ARM instruction set differences |
| Day 7 | `Day_7_ARM_汇编指令解析.md` | `MOV`, `ADD`, `SUB`, `LDR`, `STR` instruction analysis |
| Day 8 | `Day_8_函数调用与返回.md` | `BL`, `BX`, `CALL`, `RET` instruction semantics |
| Day 9 | `Day_9_Android_CPU_架构解析.md` | ARMv7, ARMv8, ARM64 architectural differences |
| Day 10 | `Day_10_Dalvik_vs._ART_运行时.md` | Dalvik VM vs ART runtime, DEX execution mechanisms |
| Day 11 | `Day_11_Android_进程管理.md` | Zygote process architecture, application process lifecycle |
| Day 12 | `Day_12_Android_权限机制.md` | `AndroidManifest.xml` permission model, security implications |
| Day 13 | `Day_13_Android_APP_目录结构.md` | `/data/data` directory structure, application storage locations |
| Day 14 | `Day_14_APK_是如何加载的.md` | APK loading mechanism, process initialization |
| Day 15 | `Day_15_手写_ARM_汇编代码_实验.md` | ARM assembly programming laboratory |
| Day 16 | `Day_16_反汇编工具介绍.md` | IDA Pro, Ghidra, objdump tool introduction |
| Day 17 | `Day_17_ELF_文件解析.md` | `readelf` analysis of `.so` file structure |
| Day 18 | `Day_18_如何调试_Native_层.md` | LLDB/GDB debugging for native libraries |
| Day 19 | `Day_19_Android_APP_安全机制.md` | SELinux, application sandbox, root detection |
| Day 20 | `Day_20_CTF_逆向挑战_初级.md` | Introductory CTF reverse engineering challenge |

**Sources**: [README.md:17-41]()

### Stage 1 Knowledge Dependency Graph

```mermaid
graph LR
    Day01["Day_1_什么是逆向工程.md"]
    Day04["Day_4_进制转换_为什么16进制很重要.md"]
    Day05["Day_5_汇编语言基础.md"]
    Day06["Day_6_x86_vs._ARM_汇编.md"]
    Day07["Day_7_ARM_汇编指令解析.md"]
    Day10["Day_10_Dalvik_vs._ART_运行时.md"]
    Day11["Day_11_Android_进程管理.md"]
    Day12["Day_12_Android_权限机制.md"]
    Day13["Day_13_Android_APP_目录结构.md"]
    Day14["Day_14_APK_是如何加载的.md"]
    Day15["Day_15_手写_ARM_汇编代码_实验.md"]
    Day16["Day_16_反汇编工具介绍.md"]
    Day20["Day_20_CTF_逆向挑战_初级.md"]
    
    Day01 --> Day04
    Day04 --> Day05
    Day05 --> Day06
    Day06 --> Day07
    Day07 --> Day10
    Day07 --> Day15
    Day10 --> Day11
    Day11 --> Day12
    Day12 --> Day13
    Day13 --> Day14
    Day15 --> Day16
    Day14 --> Day20
    Day16 --> Day20
    
    Day20 -.->|"Validates"| Stage1Complete["Stage 1 Completion"]
```

**Sources**: [README.md:20-41]()

---

## Stage 2: APK Reverse Engineering Basics

**Duration**: Day 21-50  
**Objective**: Master APK structure, DEX decompilation, Smali language manipulation, dynamic debugging, and practical attack techniques.

### Daily Topic Breakdown

| Day | Topic File | Core Concepts |
|-----|-----------|---------------|
| Day 21 | `Day_21_APK_文件结构解析.md` | `AndroidManifest.xml`, resource files, DEX file structure |
| Day 22 | `Day_22_如何反编译_APK.md` | `jadx`, `apktool`, `baksmali` decompilation tools |
| Day 23 | `Day_23_DEX_文件结构解析.md` | `ClassDefItem`, `MethodIdItem`, `StringIdItem` structures |
| Day 24 | `Day_24_Smali_语言入门.md` | Smali code structure, instruction parsing |
| Day 25 | `Day_25_Smali_代码修改实验.md` | Manual Smali modification, VIP bypass techniques |
| Day 26 | `Day_26_APK_重新打包_签名.md` | `apktool` repackaging, APK signing process |
| Day 27 | `Day_27_动态调试入门.md` | `logcat` application behavior observation |
| Day 28 | `Day_28_使用_Frida_Hook_Java_方法.md` | Frida Java method hooking, return value modification |
| Day 29 | `Day_29_Frida_Hook_实战.md` | Root detection bypass using Frida |
| Day 30 | `Day_30_逆向_JNI_和_Native_方法.md` | `libnative.so` analysis, JNI reverse engineering |
| Day 31 | `Day_31_Xposed_入门.md` | Xposed Framework, Java method hooking |
| Day 32 | `Day_32_破解_VIP_限制.md` | `isVip()` method hooking, membership unlock |
| Day 33 | `Day_33_绕过_SSL_Pinning.md` | HTTPS interception, SSL pinning bypass |
| Day 34 | `Day_34_Android_代码混淆与解混淆.md` | ProGuard, R8 obfuscation mechanisms |
| Day 35 | `Day_35_逆向加密算法_MD5_AES_RSA.md` | Cryptographic algorithm analysis (MD5, AES, RSA) |
| Day 36 | `Day_36_分析_WebSocket_API_请求.md` | Burp Suite protocol analysis, WebSocket reverse engineering |
| Day 37 | `Day_37_破解应用限制_实战.md` | `isForceUpdate()` method bypass |
| Day 38 | `Day_38_游戏破解基础.md` | `buyItem()` hooking, in-app purchase simulation |
| Day 39 | `Day_39_反反调试.md` | `ptrace()` protection bypass techniques |
| Day 40 | `Day_40_Android_加固原理.md` | 360/Tencent hardening mechanisms |
| Day 41 | `Day_41_解密加固_APK_初级.md` | Frida DumpDex unpacking tool usage |

**Sources**: [README.md:45-71]()

### Stage 2 Attack Technique Mapping

```mermaid
graph TB
    subgraph StaticAnalysis["Static Analysis Techniques"]
        Day21["Day_21_APK_文件结构解析.md"]
        Day22["Day_22_如何反编译_APK.md"]
        Day23["Day_23_DEX_文件结构解析.md"]
        Day24["Day_24_Smali_语言入门.md"]
        Day25["Day_25_Smali_代码修改实验.md"]
        Day26["Day_26_APK_重新打包_签名.md"]
    end
    
    subgraph DynamicAnalysis["Dynamic Analysis Techniques"]
        Day27["Day_27_动态调试入门.md"]
        Day28["Day_28_使用_Frida_Hook_Java_方法.md"]
        Day29["Day_29_Frida_Hook_实战.md"]
        Day30["Day_30_逆向_JNI_和_Native_方法.md"]
        Day31["Day_31_Xposed_入门.md"]
    end
    
    subgraph PracticalAttacks["Practical Attack Applications"]
        Day32["Day_32_破解_VIP_限制.md<br/>(Requires: Smali + Frida)"]
        Day33["Day_33_绕过_SSL_Pinning.md<br/>(Requires: Frida + Burp Suite)"]
        Day35["Day_35_逆向加密算法_MD5_AES_RSA.md<br/>(Requires: Static + Dynamic)"]
        Day37["Day_37_破解应用限制_实战.md<br/>(Requires: Hooking)"]
        Day38["Day_38_游戏破解基础.md<br/>(Requires: Hooking)"]
        Day39["Day_39_反反调试.md<br/>(Requires: Advanced Techniques)"]
    end
    
    subgraph Hardening["Hardening & Unpacking"]
        Day40["Day_40_Android_加固原理.md"]
        Day41["Day_41_解密加固_APK_初级.md"]
    end
    
    Day25 --> Day32
    Day28 --> Day32
    Day28 --> Day33
    Day28 --> Day35
    Day22 --> Day35
    Day28 --> Day37
    Day28 --> Day38
    Day29 --> Day39
    Day39 --> Day40
    Day40 --> Day41
    
    Level01["Crackmes/Android/Level_01/README.md"]
    Level02["Crackmes/Android/Level_02/README.md"]
    
    Day32 -.->|"Validates"| Level01
    Day33 -.->|"Validates"| Level01
    Day30 -.->|"Validates"| Level02
    Day41 -.->|"Prepares for"| Level02
```

**Sources**: [README.md:48-71]()

---

## Stage 3: Advanced Reverse & CTF Challenges

**Duration**: Day 51-100  
**Objective**: Advanced hardening analysis, protocol reverse engineering, vulnerability discovery, and comprehensive application reverse engineering.

### Milestone Challenges

| Day | Topic File | Core Challenge |
|-----|-----------|---------------|
| Day 60 | `Day_60_深入分析_CTF_逆向挑战.md` | High-difficulty APK analysis, CTF competition preparation |
| Day 70 | `Day_70_逆向挖掘_0Day_漏洞.md` | Real application reverse engineering, security vulnerability discovery |
| Day 100 | `Day_100_终极挑战_逆向一个完整_APP.md` | Complete application reverse: crypto restoration, protocol analysis, VIP bypass |

**Sources**: [README.md:74-81]()

### Advanced Challenge Progression

```mermaid
graph TB
    Stage2Complete["Stage 2 Completion<br/>(Day 41: Unpacking Basics)"]
    
    Stage2Complete --> Gap["Day 42-59<br/>(Reserved for Advanced Topics)"]
    
    Gap --> Day60["Day_60_深入分析_CTF_逆向挑战.md"]
    Day60 --> Analysis["CTF Challenge Analysis Skills"]
    Analysis --> Techniques["Advanced Reverse Techniques"]
    
    Techniques --> Day70["Day_70_逆向挖掘_0Day_漏洞.md"]
    Day70 --> VulnDiscovery["Vulnerability Discovery Methodology"]
    VulnDiscovery --> Exploitation["Exploitation Techniques"]
    
    Exploitation --> Gap2["Day 71-99<br/>(Reserved for Specialized Topics)"]
    
    Gap2 --> Day100["Day_100_终极挑战_逆向一个完整_APP.md"]
    Day100 --> Ultimate["Complete Application Reverse"]
    
    Ultimate --> Skills["Integrated Skill Application"]
    Skills --> Crypto["Crypto Algorithm Restoration"]
    Skills --> Protocol["Protocol Analysis"]
    Skills --> VIPCrack["VIP Restriction Bypass"]
    
    Level03["Crackmes/Android/Level_03/README.md"]
    Level04["Crackmes/Android/Level_04/README.md"]
    
    Day60 -.->|"Applies to"| Level03
    Day100 -.->|"Applies to"| Level04
```

**Sources**: [README.md:74-87]()

---

## Curriculum-to-Challenge Mapping

The curriculum is designed with explicit mappings between theoretical learning stages and practical Crackme challenges. Each challenge validates skills from corresponding curriculum stages.

### Challenge Skill Requirements Matrix

| Challenge | Required Days | Key Skills | Difficulty |
|-----------|--------------|------------|-----------|
| **Level 01: UnCrackable-Level1** | Day 1-32 | Root detection bypass, debug detection bypass, AES decryption, Smali patching, Xposed/Frida hooking | ⭐ |
| **Level 02: UnCrackable-Level2** | Day 1-41 | All Level 01 skills + Native code analysis, JNI reverse engineering, IDA Pro/Ghidra usage, GDB debugging | ⭐⭐ |
| **Level 03: UnCrackable-Level3** | Day 1-60 | All Level 02 skills + Code obfuscation analysis, anti-tampering bypass, dynamic DEX loading, memory dumping | ⭐⭐⭐ |
| **Level 04: r2pay** | Day 1-100 | All Level 03 skills + Payment logic analysis, API security, cryptographic breaking, binary diffing | ⭐⭐⭐⭐ |

**Sources**: [README.md:90-98]()

### Skill Integration Flow

```mermaid
graph TD
    subgraph "Stage 1 Skills (Day 1-20)"
        S1Skills["Computer Architecture<br/>Assembly Language<br/>Android Runtime<br/>Basic Tools"]
    end
    
    subgraph "Stage 2 Skills (Day 21-50)"
        S2Skills["APK Structure<br/>Smali Language<br/>Dynamic Hooking<br/>Attack Techniques"]
    end
    
    subgraph "Stage 3 Skills (Day 51-100)"
        S3Skills["CTF Analysis<br/>Vulnerability Discovery<br/>Advanced Unpacking<br/>Protocol Reverse"]
    end
    
    subgraph "Challenge Applications"
        L01["Level_01: UnCrackable-Level1<br/>apktool, Xposed, Frida"]
        L02["Level_02: UnCrackable-Level2<br/>IDA Pro, GDB, Native Hooking"]
        L03["Level_03: UnCrackable-Level3<br/>Memory Dumping, DEX Unpacking"]
        L04["Level_04: r2pay<br/>Burp Suite, Binary Diff, Crypto"]
    end
    
    S1Skills --> S2Skills
    S2Skills --> S3Skills
    
    S1Skills -.->|"Enables"| L01
    S2Skills -.->|"Enables"| L01
    S2Skills -.->|"Enables"| L02
    S2Skills -.->|"Enables"| L03
    S3Skills -.->|"Enables"| L03
    S3Skills -.->|"Enables"| L04
```

**Sources**: [README.md:17-98]()

---

## Learning Objectives and Outcomes

Upon completing the 100-day curriculum, students will achieve:

### Technical Competencies

1. **Foundational Knowledge** (Stage 1)
   - CPU architecture understanding (x86, ARM, ARM64)
   - Assembly language proficiency (ARM instruction sets)
   - Android runtime mechanisms (Dalvik, ART, DEX/OAT)
   - Process management and permission models
   - Basic reverse engineering tool operation

2. **Core Reverse Engineering Skills** (Stage 2)
   - APK decompilation and repackaging
   - Smali language reading and modification
   - Dynamic instrumentation (Frida, Xposed)
   - Native code analysis (IDA Pro, GDB)
   - Cryptographic algorithm reversal
   - Network protocol interception (Burp Suite)
   - Anti-debugging and anti-tampering bypass

3. **Advanced Capabilities** (Stage 3)
   - DEX unpacking and dehardening
   - CTF competition participation
   - 0-day vulnerability discovery
   - Complete application reverse engineering
   - Protocol analysis and exploitation

### Practical Applications

| Skill Domain | Curriculum Coverage | Challenge Validation |
|--------------|-------------------|---------------------|
| **Root/Debug Detection Bypass** | Day 19, 29, 39 | Level 01, Level 02 |
| **VIP Restriction Cracking** | Day 25, 32 | Level 01 |
| **SSL Pinning Bypass** | Day 33, 36 | Level 01, Level 04 |
| **Native Code Analysis** | Day 17, 18, 30 | Level 02, Level 03 |
| **Cryptographic Reversal** | Day 35 | All Levels |
| **Code Obfuscation Analysis** | Day 34, 40, 41 | Level 03, Level 04 |
| **Payment Security Analysis** | Day 100 | Level 04 |

**Sources**: [README.md:8-14](), [README.md:85-87]()

---

## Pedagogical Design Principles

The curriculum follows a **spiral learning model** where concepts are introduced progressively and revisited with increasing complexity:

### Progressive Complexity Model

```mermaid
graph LR
    subgraph "Introduction"
        I1["Day 1: What is RE?"]
        I2["Day 10: Dalvik/ART Basics"]
        I3["Day 22: APK Decompilation"]
    end
    
    subgraph "Application"
        A1["Day 20: Basic CTF"]
        A2["Day 25: Smali Modification"]
        A3["Day 32: VIP Cracking"]
    end
    
    subgraph "Mastery"
        M1["Day 40-41: Unpacking"]
        M2["Day 60: Advanced CTF"]
        M3["Day 100: Complete APP"]
    end
    
    I1 --> A1
    I2 --> A2
    I3 --> A3
    
    A1 --> M1
    A2 --> M2
    A3 --> M3
```

### Daily Learning Structure

Each curriculum day follows a consistent format:

1. **Theoretical Foundation** - Concept introduction with diagrams
2. **Technical Deep Dive** - Code examples and file structure analysis
3. **Practical Experiment** - Hands-on laboratory or tool usage
4. **Validation Exercise** - Self-assessment or mini-challenge

**Sources**: [README.md:8-14]()

---

## Integration with External Ecosystem

The curriculum is not designed as an isolated learning path but integrates with broader reverse engineering and security communities:

### External Learning Resources

| Resource Type | Curriculum Integration Points | Purpose |
|--------------|------------------------------|---------|
| **Books** | Referenced throughout all stages | Deep theoretical knowledge |
| **Tools** | Introduced Day 16-18, 22, 28, 31, 33 | Practical skill development |
| **Communities** | Recommended for Q&A support | Problem-solving assistance |
| **CTF Platforms** | Day 20, 60 practice application | Competitive skill validation |
| **Bug Bounty Programs** | Day 70, 100 preparation | Professional application |
| **Security Conferences** | Post-curriculum networking | Career development |

**Sources**: [README.md:102-186]()

### Recommended Tool Ecosystem

The curriculum progressively introduces the following tool stack:

```mermaid
graph TB
    subgraph "Static Analysis (Day 16-22)"
        jadx["jadx"]
        apktool["apktool"]
        baksmali["baksmali/smali"]
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
    end
    
    subgraph "Dynamic Analysis (Day 27-31)"
        Frida["Frida"]
        Xposed["Xposed Framework"]
        LLDB["LLDB/GDB"]
        logcat["logcat"]
    end
    
    subgraph "Network Analysis (Day 33, 36)"
        Burp["Burp Suite"]
        Charles["Charles"]
        Wireshark["Wireshark"]
        reqable["reqable"]
    end
    
    subgraph "Unpacking Tools (Day 40-41)"
        FridaDump["Frida DumpDex"]
        Hardening["360/Tencent Hardening"]
    end
    
    Day16["Day_16_反汇编工具介绍.md"] --> IDA
    Day16 --> Ghidra
    Day22["Day_22_如何反编译_APK.md"] --> jadx
    Day22 --> apktool
    Day22 --> baksmali
    Day27["Day_27_动态调试入门.md"] --> logcat
    Day28["Day_28_使用_Frida_Hook_Java_方法.md"] --> Frida
    Day31["Day_31_Xposed_入门.md"] --> Xposed
    Day33["Day_33_绕过_SSL_Pinning.md"] --> Burp
    Day41["Day_41_解密加固_APK_初级.md"] --> FridaDump
```

**Sources**: [README.md:111-119]()

---

## Curriculum File Structure

The curriculum content is organized in a three-tier directory structure within the repository:

```
AndroidReverse101/
├── 第一阶段_计算机基础_逆向概论/
│   ├── Day_1_什么是逆向工程.md
│   ├── Day_2_Android_逆向的历史与发展.md
│   ├── Day_3_什么是_CPU_指令集.md
│   ├── Day_4_进制转换_为什么16进制很重要.md
│   ├── Day_5_汇编语言基础.md
│   ├── Day_6_x86_vs._ARM_汇编.md
│   ├── Day_7_ARM_汇编指令解析.md
│   ├── Day_8_函数调用与返回.md
│   ├── Day_9_Android_CPU_架构解析.md
│   ├── Day_10_Dalvik_vs._ART_运行时.md
│   ├── Day_11_Android_进程管理.md
│   ├── Day_12_Android_权限机制.md
│   ├── Day_13_Android_APP_目录结构.md
│   ├── Day_14_APK_是如何加载的.md
│   ├── Day_15_手写_ARM_汇编代码_实验.md
│   ├── Day_16_反汇编工具介绍.md
│   ├── Day_17_ELF_文件解析.md
│   ├── Day_18_如何调试_Native_层.md
│   ├── Day_19_Android_APP_安全机制.md
│   └── Day_20_CTF_逆向挑战_初级.md
├── 第二阶段_APK逆向基础/
│   ├── Day_21_APK_文件结构解析.md
│   ├── Day_22_如何反编译_APK.md
│   ├── Day_23_DEX_文件结构解析.md
│   ├── Day_24_Smali_语言入门.md
│   ├── Day_25_Smali_代码修改实验.md
│   ├── Day_26_APK_重新打包_签名.md
│   ├── Day_27_动态调试入门.md
│   ├── Day_28_使用_Frida_Hook_Java_方法.md
│   ├── Day_29_Frida_Hook_实战.md
│   ├── Day_30_逆向_JNI_和_Native_方法.md
│   ├── Day_31_Xposed_入门.md
│   ├── Day_32_破解_VIP_限制.md
│   ├── Day_33_绕过_SSL_Pinning.md
│   ├── Day_34_Android_代码混淆与解混淆.md
│   ├── Day_35_逆向加密算法_MD5_AES_RSA.md
│   ├── Day_36_分析_WebSocket_API_请求.md
│   ├── Day_37_破解应用限制_实战.md
│   ├── Day_38_游戏破解基础.md
│   ├── Day_39_反反调试.md
│   ├── Day_40_Android_加固原理.md
│   └── Day_41_解密加固_APK_初级.md
└── 第三阶段_高级逆向_CTF挑战/
    ├── Day_60_深入分析_CTF_逆向挑战.md
    ├── Day_70_逆向挖掘_0Day_漏洞.md
    └── Day_100_终极挑战_逆向一个完整_APP.md
```

**Sources**: [README.md:17-81]()

---

## Learning Path Summary

The AndroidReverse101 curriculum provides a comprehensive 100-day journey from fundamental computer architecture through advanced Android reverse engineering. The structured three-stage approach ensures systematic skill development with clear milestones and practical validation through Crackme challenges. Upon completion, students possess the technical capabilities to analyze real-world Android applications, discover security vulnerabilities, and participate in professional reverse engineering activities including CTF competitions and bug bounty programs.

**Sources**: [README.md:1-196]()

---

