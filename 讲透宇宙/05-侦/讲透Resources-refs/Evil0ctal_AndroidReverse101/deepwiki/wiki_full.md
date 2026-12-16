# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

AndroidReverse101 is a comprehensive, structured educational repository designed to teach Android reverse engineering from foundational concepts to advanced exploitation techniques over a 100-day curriculum. The repository combines theoretical learning materials, hands-on Crackme challenges, and curated external resources to provide a complete learning path for security researchers, penetration testers, and reverse engineers.

This document provides a high-level overview of the entire repository structure, learning progression, and integration between curriculum stages and practical challenges. For detailed information about specific components:
- Curriculum stages and daily modules: see [Learning Curriculum](#2)
- Practical Crackme challenges: see [Crackme Challenges](#3)
- Android runtime internals: see [Android Internals Deep Dives](#4)
- Tool installation and setup: see [Tools and Ecosystem](#5)

**Sources**: [README.md:1-16]()

---

## Repository Structure and Organization

The repository is organized into four primary components that work together to deliver a complete learning experience. The physical directory structure maps directly to the pedagogical architecture.

```mermaid
graph TB
    Root["AndroidReverse101/<br/>(Repository Root)"]
    
    Root --> CurriculumDir["AndroidReverse101/<br/>(Curriculum Directory)"]
    Root --> CrackmesDir["Crackmes/<br/>(Challenge Directory)"]
    Root --> Config[".idea/, .gitignore<br/>(Project Configuration)"]
    Root --> Docs["README.md<br/>(Documentation)"]
    
    CurriculumDir --> Stage1Dir["第一阶段_计算机基础_逆向概论/<br/>(Day 1-20)"]
    CurriculumDir --> Stage2Dir["第二阶段_APK逆向基础/<br/>(Day 21-50)"]
    CurriculumDir --> Stage3Dir["第三阶段_高级逆向_CTF挑战/<br/>(Day 51-100)"]
    
    Stage1Dir --> Day01["Day_1_什么是逆向工程.md"]
    Stage1Dir --> Day10["Day_10_Dalvik_vs._ART_运行时.md"]
    Stage1Dir --> Day15["Day_15_手写_ARM_汇编代码_实验.md"]
    Stage1Dir --> Day20["Day_20_CTF_逆向挑战_初级.md"]
    
    Stage2Dir --> Day21["Day_21_APK_文件结构解析.md"]
    Stage2Dir --> Day28["Day_28_使用_Frida_Hook_Java_方法.md"]
    Stage2Dir --> Day33["Day_33_绕过_SSL_Pinning.md"]
    Stage2Dir --> Day41["Day_41_解密加固_APK_初级.md"]
    
    Stage3Dir --> Day60["Day_60_深入分析_CTF_逆向挑战.md"]
    Stage3Dir --> Day70["Day_70_逆向挖掘_0Day_漏洞.md"]
    Stage3Dir --> Day100["Day_100_终极挑战_逆向一个完整_APP.md"]
    
    CrackmesDir --> AndroidDir["Android/"]
    AndroidDir --> Level01["Level_01/<br/>UnCrackable-Level1.apk"]
    AndroidDir --> Level02["Level_02/<br/>UnCrackable-Level2.apk"]
    AndroidDir --> Level03["Level_03/<br/>UnCrackable-Level3.apk"]
    AndroidDir --> Level04["Level_04/<br/>r2pay-v0.9.apk, r2pay-v1.0.apk"]
    
    Level01 --> L1README["README.md<br/>(Analysis & Solutions)"]
    Level02 --> L2README["README.md<br/>(Native Analysis)"]
    
    Docs --> ExternalResources["External Resources<br/>(Lines 104-186)"]
    ExternalResources --> Tools["Tool Recommendations"]
    ExternalResources --> Communities["Forums & Communities"]
    ExternalResources --> CTF["CTF Platforms"]
    ExternalResources --> BugBounty["Bug Bounty Programs"]
```

**Directory Structure Breakdown**:

| Directory Path | Purpose | Key Files |
|---------------|---------|-----------|
| `AndroidReverse101/第一阶段_计算机基础_逆向概论/` | Stage 1 curriculum (Day 1-20) | 20 markdown files covering fundamentals |
| `AndroidReverse101/第二阶段_APK逆向基础/` | Stage 2 curriculum (Day 21-50) | 30 markdown files covering APK reverse engineering |
| `AndroidReverse101/第三阶段_高级逆向_CTF挑战/` | Stage 3 curriculum (Day 51-100) | 50 markdown files covering advanced techniques |
| `Crackmes/Android/Level_01/` | Basic OWASP challenge | `UnCrackable-Level1.apk`, `README.md` |
| `Crackmes/Android/Level_02/` | Intermediate challenge with native code | `UnCrackable-Level2.apk`, `README.md` |
| `Crackmes/Android/Level_03/` | Advanced obfuscation challenge | `UnCrackable-Level3.apk` |
| `Crackmes/Android/Level_04/` | Expert payment app security | `r2pay-v0.9.apk`, `r2pay-v1.0.apk` |
| `.idea/` | JetBrains IDE configuration | Project settings, SDK paths |

**Sources**: [README.md:17-87](), [README.md:90-98]()

---

## Three-Stage Learning Progression

The curriculum implements a carefully designed pedagogical progression from computer architecture fundamentals to advanced exploitation techniques. Each stage builds upon the previous one, with milestone days that validate learning through practical application.

### Stage Progression Model

```mermaid
graph LR
    subgraph Stage1["Stage 1: 计算机基础_逆向概论<br/>(Day 1-20)"]
        S1Start["Day_1_什么是逆向工程.md"]
        S1Arch["Day_3-9:<br/>CPU架构、ARM汇编"]
        S1Android["Day_10-14:<br/>Android运行时机制"]
        S1Tools["Day_15-19:<br/>工具与调试"]
        S1End["Day_20_CTF_逆向挑战_初级.md"]
        
        S1Start --> S1Arch
        S1Arch --> S1Android
        S1Android --> S1Tools
        S1Tools --> S1End
    end
    
    subgraph Stage2["Stage 2: APK逆向基础<br/>(Day 21-50)"]
        S2Start["Day_21_APK_文件结构解析.md"]
        S2Decompile["Day_22-26:<br/>反编译与重打包"]
        S2Dynamic["Day_27-31:<br/>Frida、Xposed动态调试"]
        S2Attack["Day_32-39:<br/>VIP破解、SSL Pinning"]
        S2Hardening["Day_40-41:<br/>加固与脱壳"]
        
        S2Start --> S2Decompile
        S2Decompile --> S2Dynamic
        S2Dynamic --> S2Attack
        S2Attack --> S2Hardening
    end
    
    subgraph Stage3["Stage 3: 高级逆向_CTF挑战<br/>(Day 51-100)"]
        S3CTF["Day_60_深入分析_CTF_逆向挑战.md"]
        S3Vuln["Day_70_逆向挖掘_0Day_漏洞.md"]
        S3Final["Day_100_终极挑战_逆向一个完整_APP.md"]
        
        S3CTF --> S3Vuln
        S3Vuln --> S3Final
    end
    
    S1End -->|"Prerequisites Met"| S2Start
    S2Hardening -->|"Core Skills Mastered"| S3CTF
    
    S1End -.->|"Applies to"| L01["Level_01/<br/>UnCrackable-Level1.apk"]
    S2Dynamic -.->|"Applies to"| L02["Level_02/<br/>UnCrackable-Level2.apk"]
    S2Attack -.->|"Applies to"| L03["Level_03/<br/>UnCrackable-Level3.apk"]
    S3Final -.->|"Applies to"| L04["Level_04/<br/>r2pay-v0.9/v1.0.apk"]
```

### Key Curriculum Milestones

| Day | File Path | Milestone Significance |
|-----|-----------|------------------------|
| Day 1 | `Day_1_什么是逆向工程.md` | Foundation: Introduces reverse engineering concepts |
| Day 10 | `Day_10_Dalvik_vs._ART_运行时.md` | Critical: Understanding Android runtime execution |
| Day 15 | `Day_15_手写_ARM_汇编代码_实验.md` | Hands-on: First practical assembly programming |
| Day 20 | `Day_20_CTF_逆向挑战_初级.md` | Validation: Stage 1 knowledge assessment |
| Day 28 | `Day_28_使用_Frida_Hook_Java_方法.md` | Gateway: Enables dynamic analysis techniques |
| Day 32 | `Day_32_破解_VIP_限制.md` | Application: First practical cracking scenario |
| Day 33 | `Day_33_绕过_SSL_Pinning.md` | Critical: Network security bypass |
| Day 40 | `Day_40_Android_加固原理.md` | Advanced: Understanding protection mechanisms |
| Day 60 | `Day_60_深入分析_CTF_逆向挑战.md` | Synthesis: Complex challenge analysis |
| Day 100 | `Day_100_终极挑战_逆向一个完整_APP.md` | Mastery: Complete application reverse engineering |

**Sources**: [README.md:17-87]()

---

## Crackme Challenge System

The repository includes a progressive series of four Crackme challenges that provide hands-on validation of curriculum skills. Each challenge corresponds to specific curriculum stages and introduces incrementally complex security mechanisms.

### Challenge Architecture and File Locations

```mermaid
graph TB
    ChallengeRoot["Crackmes/Android/"]
    
    ChallengeRoot --> L1["Level_01/"]
    ChallengeRoot --> L2["Level_02/"]
    ChallengeRoot --> L3["Level_03/"]
    ChallengeRoot --> L4["Level_04/"]
    
    L1 --> L1APK["UnCrackable-Level1.apk<br/>(OWASP MSTG)"]
    L1 --> L1Doc["README.md<br/>(Analysis Guide)"]
    
    L2 --> L2APK["UnCrackable-Level2.apk<br/>(Native Code)"]
    L2 --> L2Doc["README.md<br/>(Native Analysis)"]
    
    L3 --> L3APK["UnCrackable-Level3.apk<br/>(Obfuscation)"]
    
    L4 --> L4V09["r2pay-v0.9.apk<br/>(radare2 CTF)"]
    L4 --> L4V10["r2pay-v1.0.apk<br/>(Version Diff)"]
    
    subgraph L1Security["Level 01 Security Mechanisms"]
        L1Root["Root Detection:<br/>3 检测方法"]
        L1Debug["Debug Detection:<br/>isDebuggerConnected()"]
        L1Secret["Secret Validation:<br/>AES Decryption"]
    end
    
    subgraph L1Bypass["Level 01 Bypass Techniques"]
        L1B1["apktool + Smali修改"]
        L1B2["Xposed Hook:<br/>MainActivity.a()"]
        L1B3["Frida Hook:<br/>a.a() AES decrypt"]
    end
    
    subgraph L2Security["Level 02 Security Mechanisms"]
        L2Root["Enhanced Root Detection"]
        L2Native["Native Library:<br/>libfoo.so"]
        L2JNI["JNI Validation:<br/>stringFromJNI()"]
    end
    
    subgraph L2Bypass["Level 02 Bypass Techniques"]
        L2B1["Frida Interceptor.attach:<br/>Native Hooks"]
        L2B2["IDA Pro:<br/>ARM Disassembly"]
        L2B3["GDB/LLDB:<br/>Native Debugging"]
    end
    
    L1APK --> L1Security
    L1Security --> L1Bypass
    
    L2APK --> L2Security
    L2Security --> L2Bypass
    
    Stage1Curriculum["Day_10-19:<br/>Foundation Skills"] -.->|"Teaches"| L1Security
    Stage2Curriculum["Day_22-31:<br/>APK Reverse"] -.->|"Teaches"| L1Bypass
    Stage2Native["Day_30:<br/>逆向_JNI_和_Native_方法.md"] -.->|"Teaches"| L2Security
```

### Challenge Difficulty Progression

| Level | APK File | Difficulty | Security Features | Required Curriculum |
|-------|----------|------------|-------------------|---------------------|
| ⭐ Level 01 | `UnCrackable-Level1.apk` | Basic | Root detection, debug detection, AES encryption | Day 1-31 |
| ⭐⭐ Level 02 | `UnCrackable-Level2.apk` | Intermediate | Native code (.so), JNI validation | Day 1-31, Day 30 (JNI) |
| ⭐⭐⭐ Level 03 | `UnCrackable-Level3.apk` | Advanced | ProGuard obfuscation, anti-tampering | Day 1-41 (hardening) |
| ⭐⭐⭐⭐ Level 04 | `r2pay-v0.9.apk`, `r2pay-v1.0.apk` | Expert | Payment logic, API security, binary diffing | Day 1-100 (full curriculum) |

**Sources**: [README.md:90-98]()

---

## Tool Ecosystem Integration

The curriculum progressively introduces a comprehensive toolchain for Android reverse engineering. Each tool is introduced at specific curriculum days and applied in corresponding Crackme challenges.

### Tool Introduction Timeline

```mermaid
graph TB
    subgraph StaticAnalysis["Static Analysis Tools"]
        Jadx["jadx<br/>(Java Decompiler)"]
        Apktool["apktool<br/>(Resource Unpacker)"]
        Baksmali["baksmali<br/>(DEX → Smali)"]
        IDA["IDA Pro / Ghidra<br/>(Binary Analysis)"]
    end
    
    subgraph DynamicAnalysis["Dynamic Analysis Tools"]
        Frida["Frida<br/>(Dynamic Instrumentation)"]
        Xposed["Xposed Framework<br/>(System Hooks)"]
        LLDB["LLDB / GDB<br/>(Native Debuggers)"]
        Logcat["logcat<br/>(Runtime Logs)"]
    end
    
    subgraph NetworkAnalysis["Network Analysis Tools"]
        Burp["Burp Suite<br/>(HTTPS Proxy)"]
        Charles["Charles / reqable<br/>(HTTP Monitor)"]
        Wireshark["Wireshark<br/>(Packet Capture)"]
    end
    
    subgraph Targets["Analysis Targets"]
        APK["UnCrackable-Level1.apk"]
        DEX["classes.dex"]
        Smali["MainActivity.smali"]
        SO["libfoo.so"]
    end
    
    Day16["Day_16_反汇编工具介绍.md"] -->|"Introduces"| IDA
    Day22["Day_22_如何反编译_APK.md"] -->|"Introduces"| Jadx
    Day22 -->|"Introduces"| Apktool
    Day22 -->|"Introduces"| Baksmali
    Day27["Day_27_动态调试入门.md"] -->|"Introduces"| Logcat
    Day28["Day_28_使用_Frida_Hook_Java_方法.md"] -->|"Introduces"| Frida
    Day31["Day_31_Xposed_入门.md"] -->|"Introduces"| Xposed
    Day33["Day_33_绕过_SSL_Pinning.md"] -->|"Introduces"| Burp
    Day18["Day_18_如何调试_Native_层.md"] -->|"Introduces"| LLDB
    
    APK --> Jadx
    APK --> Apktool
    DEX --> Baksmali
    Baksmali --> Smali
    SO --> IDA
    
    Frida -.->|"Hooks"| DEX
    Frida -.->|"Hooks"| SO
    Xposed -.->|"Hooks"| DEX
    LLDB -.->|"Debugs"| SO
    Burp -.->|"Intercepts"| NetworkTraffic["Network Traffic"]
```

### Tool-to-Challenge Mapping

| Tool | Introduced | Applied in Challenge | Specific Use Case |
|------|-----------|---------------------|-------------------|
| `jadx` | Day 22 | Level 01, 02, 03 | Decompile APK to Java source |
| `apktool` | Day 22 | Level 01 | Unpack resources, decode Smali |
| `baksmali` | Day 22 | Level 01 | DEX to Smali for patching |
| `Frida` | Day 28 | All Levels | Runtime hooking (Java & Native) |
| `Xposed` | Day 31 | Level 01, 02 | System-level method hooks |
| `IDA Pro / Ghidra` | Day 16 | Level 02, 03 | Native code disassembly |
| `LLDB / GDB` | Day 18 | Level 02 | Native debugging with breakpoints |
| `Burp Suite` | Day 33 | Level 04 | SSL pinning bypass, API analysis |

**Sources**: [README.md:111-119]()

---

## External Resource Ecosystem

The repository integrates with a comprehensive external learning ecosystem including books, communities, CTF platforms, bug bounty programs, and security conferences. These resources supplement the curriculum and provide pathways for continued learning and professional development.

### Resource Categories and References

```mermaid
graph TB
    Curriculum["AndroidReverse101 Curriculum"]
    
    subgraph Books["📚 Books (Lines 104-110)"]
        B1["《Android 安全攻防实战》"]
        B2["《Android 逆向工程》"]
        B3["《Android Hacker's Handbook》"]
    end
    
    subgraph Communities["💬 Communities (Lines 130-145)"]
        C1["看雪安全论坛<br/>(bbs.kanxue.com)"]
        C2["吾爱破解论坛<br/>(52pojie.cn)"]
        C3["XDA Developers"]
        C4["Reddit r/ReverseEngineering"]
    end
    
    subgraph CTFPlatforms["🚩 CTF Platforms (Lines 146-157)"]
        CTF1["CTFTime<br/>(ctftime.org)"]
        CTF2["Hack The Box<br/>(hackthebox.eu)"]
        CTF3["PicoCTF"]
    end
    
    subgraph BugBounty["💰 Bug Bounty (Lines 168-176)"]
        BB1["HackerOne"]
        BB2["Bugcrowd"]
        BB3["Synack"]
    end
    
    subgraph Conferences["🎤 Conferences (Lines 158-167)"]
        CON1["DEF CON"]
        CON2["Black Hat"]
        CON3["HITB Security Conference"]
    end
    
    Curriculum -->|"References"| Books
    Curriculum -->|"Engages"| Communities
    
    Day20["Day_20_CTF_逆向挑战_初级.md"] -.->|"Practice"| CTFPlatforms
    Day60["Day_60_深入分析_CTF_逆向挑战.md"] -.->|"Compete"| CTFPlatforms
    Day70["Day_70_逆向挖掘_0Day_漏洞.md"] -.->|"Submit"| BugBounty
    Day100["Day_100_终极挑战_逆向一个完整_APP.md"] -.->|"Apply Skills"| BugBounty
    
    Curriculum -.->|"Network"| Conferences
    
    Communities -.->|"Q&A Support"| Curriculum
    CTFPlatforms -.->|"Real Challenges"| Curriculum
```

### External Integration Points

| Resource Type | Platform Examples | Curriculum Integration | Purpose |
|--------------|-------------------|----------------------|---------|
| **Books** | Android 安全攻防实战, Android Hacker's Handbook | Referenced throughout | Theoretical foundation |
| **Communities** | 看雪论坛, 吾爱破解, XDA Developers, Reddit | Ongoing engagement | Q&A, knowledge sharing |
| **CTF Platforms** | CTFTime, Hack The Box, PicoCTF | Day 20, Day 60 | Skill validation |
| **Bug Bounty** | HackerOne, Bugcrowd, Synack | Day 70, Day 100 | Real-world application |
| **Conferences** | DEF CON, Black Hat, HITCON | Post-curriculum | Professional networking |
| **Security Blogs** | Google Project Zero, 腾讯玄武实验室 | Continuous learning | Latest techniques |

**Sources**: [README.md:104-186]()

---

## Learning Objectives and Target Audience

AndroidReverse101 is designed for a broad audience ranging from beginners with no prior programming experience to intermediate security researchers seeking structured Android reverse engineering knowledge.

### Target Audience Profiles

| Profile | Prerequisites | Learning Path | Expected Outcomes |
|---------|---------------|---------------|-------------------|
| **Absolute Beginner** | None | Start from Day 1, complete all 100 days | Foundation in reverse engineering, basic cracking skills |
| **CS Student** | Basic programming | Skip to Day 10 (Android specifics), complete Days 10-100 | Android security expertise, CTF participation |
| **Security Researcher** | General security knowledge | Focus on Days 21-100, complete all Crackmes | Advanced exploitation, vulnerability discovery |
| **Penetration Tester** | Web/network security | Days 27-50 (dynamic analysis), Days 51-100 | Mobile app penetration testing certification |

### Skill Progression Model

```mermaid
graph LR
    Beginner["初学者<br/>(No Experience)"]
    Intermediate["中级<br/>(Basic Tools)"]
    Advanced["高级<br/>(Exploitation)"]
    Expert["专家<br/>(0-Day Discovery)"]
    
    Beginner -->|"Day 1-20:<br/>Foundation"| Intermediate
    Intermediate -->|"Day 21-50:<br/>APK Reverse"| Advanced
    Advanced -->|"Day 51-100:<br/>Advanced CTF"| Expert
    
    Beginner -.->|"Can Complete"| L01["Level_01:<br/>Basic Crackme"]
    Intermediate -.->|"Can Complete"| L02["Level_02:<br/>Native Code"]
    Advanced -.->|"Can Complete"| L03["Level_03:<br/>Obfuscation"]
    Expert -.->|"Can Complete"| L04["Level_04:<br/>Payment App"]
    
    Expert -->|"Qualified For"| BugBounty["Bug Bounty Programs"]
    Expert -->|"Qualified For"| CTF["Advanced CTF Competitions"]
```

### Core Competencies by Stage

**Stage 1 Competencies** (Day 1-20):
- Understanding CPU architectures (x86, ARM)
- Reading assembly language (ARM32, ARM64)
- Analyzing Android runtime mechanisms (Dalvik, ART)
- Using basic reverse engineering tools (IDA Pro, Ghidra)

**Stage 2 Competencies** (Day 21-50):
- Decompiling and repackaging APK files
- Reading and modifying Smali code
- Dynamic hooking with Frida and Xposed
- Bypassing root detection and SSL pinning
- Analyzing native libraries and JNI

**Stage 3 Competencies** (Day 51-100):
- Unpacking protected applications
- Protocol analysis and API reverse engineering
- Discovering 0-day vulnerabilities
- Complete application reverse engineering
- CTF competition participation

**Sources**: [README.md:8-14](), [README.md:188-196]()

---

## Repository Configuration and Development Environment

The repository includes IDE configuration for JetBrains products (PyCharm, IntelliJ IDEA) and Git configuration for collaborative development.

### Configuration Files

| File Path | Purpose | Contents |
|-----------|---------|----------|
| `.idea/` | JetBrains IDE settings | SDK paths, inspection profiles, project structure |
| `.gitignore` | Version control exclusions | IDE files, build artifacts, temporary files |
| `README.md` | Primary documentation | Curriculum index, challenge descriptions, resources |

**Sources**: File system structure

---

# Page: Learning Curriculum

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

# Page: Stage 1: Computer Foundations & Reverse Concepts (Day 1-20)

# Stage 1: Computer Foundations & Reverse Concepts (Day 1-20)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md)
- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md)
- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md)
- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md)
- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md)
- [README.md](README.md)

</details>



## Purpose and Scope

Stage 1 establishes the foundational knowledge required for Android reverse engineering, covering computer architecture, CPU instruction sets, assembly language programming, and Android system internals. This 20-day curriculum progresses from basic reverse engineering concepts through low-level programming to Android-specific mechanisms.

**Learning Objectives:**
- Understand computer architecture fundamentals (binary, hexadecimal, CPU instruction sets)
- Master ARM assembly language (ARM32/ARM64 instruction sets, registers, calling conventions)
- Comprehend Android runtime architecture (Dalvik VM vs ART, DEX/OAT file formats)
- Analyze Android system components (Zygote process, permission model, storage hierarchy)
- Utilize reverse engineering tools (IDA Pro, Ghidra, GDB/LLDB, readelf)

**Scope Boundaries:**
- Stage 1 focuses on foundational concepts and system architecture
- For APK-specific reverse engineering techniques (DEX decompilation, Smali manipulation, Frida hooking), see [Stage 2: APK Reverse Engineering Basics](#2.2)
- For advanced challenges and CTF competition preparation, see [Stage 3: Advanced Reverse & CTF Challenges](#2.3)
- For detailed tool usage and ecosystem, see [Tools and Ecosystem](#5)

**Sources:** [README.md:17-41]()

---

## Curriculum Structure and Learning Progression

Stage 1 spans 20 days organized into four thematic modules that build progressively on each other.

### Daily Learning Modules

| **Day** | **Topic** | **Category** | **Key Concepts** |
|---------|-----------|--------------|------------------|
| **Day 1** | What is Reverse Engineering? | Introduction | Real-world vs software RE, application scenarios |
| **Day 2** | Android RE History & Evolution | Context | APK cracking evolution, modern protections |
| **Day 3** | What is CPU Instruction Set? | Architecture | CISC vs RISC, ARM adoption rationale |
| **Day 4** | Number Systems & Hexadecimal | Fundamentals | Binary, decimal, hex conversion |
| **Day 5** | Assembly Language Basics | Programming | Assembly-machine code relationship, register roles |
| **Day 6** | x86 vs ARM Assembly | Comparison | Instruction set differences |
| **Day 7** | ARM Assembly Instructions | ARM | `MOV`, `ADD`, `SUB`, `LDR`, `STR` instructions |
| **Day 8** | Function Calls & Returns | Control Flow | `BL`, `BX`, `CALL`, `RET` instructions |
| **Day 9** | Android CPU Architecture | Android | ARMv7, ARMv8, ARM64 differences |
| **Day 10** | Dalvik vs ART Runtime | Runtime | Java VM execution model |
| **Day 11** | Android Process Management | System | Zygote process, app lifecycle |
| **Day 12** | Android Permission Mechanism | Security | `AndroidManifest.xml`, runtime permissions |
| **Day 13** | Android APP Directory Structure | Storage | `/data/data` directory analysis |
| **Day 14** | APK Loading Mechanism | Loading | Process parsing of APK files |
| **Day 15** | Writing ARM Assembly Code | Practical | Hands-on assembly programming |
| **Day 16** | Disassembly Tools Introduction | Tools | IDA Pro, Ghidra, objdump |
| **Day 17** | ELF File Parsing | Format | `readelf` analysis of `.so` files |
| **Day 18** | Debugging Native Layer | Debugging | LLDB/GDB debugging `.so` files |
| **Day 19** | Android APP Security Mechanisms | Security | SELinux, sandboxing, root detection |
| **Day 20** | CTF Reverse Challenge (Beginner) | Practice | Android reverse CTF problem |

**Sources:** [README.md:20-41]()

---

### Knowledge Dependency Graph

```mermaid
graph TB
    subgraph "Module 1: Computer Fundamentals (Day 1-4)"
        D1["Day 1<br/>Reverse Engineering Concepts"]
        D2["Day 2<br/>Android RE History"]
        D3["Day 3<br/>CPU Instruction Sets<br/>CISC vs RISC"]
        D4["Day 4<br/>Number Systems<br/>Binary/Hex Conversion"]
    end
    
    subgraph "Module 2: ARM Assembly (Day 5-9)"
        D5["Day 5<br/>Assembly Language Basics<br/>Registers & Machine Code"]
        D6["Day 6<br/>x86 vs ARM Comparison"]
        D7["Day 7<br/>ARM Instructions<br/>MOV/ADD/SUB/LDR/STR"]
        D8["Day 8<br/>Function Calls<br/>BL/BX/RET"]
        D9["Day 9<br/>Android CPU Architecture<br/>ARMv7/ARMv8/ARM64"]
        D15["Day 15<br/>ARM Assembly Lab<br/>Write & Execute Code"]
    end
    
    subgraph "Module 3: Android Internals (Day 10-14)"
        D10["Day 10<br/>Dalvik vs ART<br/>DEX/OAT Formats"]
        D11["Day 11<br/>Process Management<br/>Zygote/System Server"]
        D12["Day 12<br/>Permission System<br/>Normal/Dangerous/Special"]
        D13["Day 13<br/>Storage Structure<br/>/data/data/ hierarchy"]
        D14["Day 14<br/>APK Loading<br/>Process Parsing"]
    end
    
    subgraph "Module 4: Tools & Practice (Day 16-20)"
        D16["Day 16<br/>Disassembly Tools<br/>IDA Pro/Ghidra"]
        D17["Day 17<br/>ELF File Format<br/>readelf Analysis"]
        D18["Day 18<br/>Native Debugging<br/>LLDB/GDB"]
        D19["Day 19<br/>Security Mechanisms<br/>SELinux/Sandboxing"]
        D20["Day 20<br/>Beginner CTF Challenge"]
    end
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    
    D5 --> D6
    D6 --> D7
    D7 --> D8
    D8 --> D9
    D7 --> D15
    
    D9 --> D10
    D10 --> D11
    D11 --> D12
    D12 --> D13
    D13 --> D14
    
    D9 --> D16
    D15 --> D16
    D16 --> D17
    D17 --> D18
    D14 --> D19
    D18 --> D19
    D19 --> D20
    
    D10 -.prepares for.-> Stage2["Stage 2: APK Reverse<br/>Day 21-50"]
    D14 -.prepares for.-> Stage2
    D20 -.prepares for.-> Stage2
    
    style D1 fill:#f9f9f9
    style D10 fill:#f9f9f9
    style D15 fill:#f9f9f9
    style D20 fill:#f9f9f9
    style Stage2 fill:#e8e8e8
```

**Analysis:** The learning progression follows four distinct phases. Module 1 establishes fundamental concepts without which assembly language cannot be understood. Module 2 builds ARM-specific knowledge linearly, culminating in practical coding (Day 15). Module 3 introduces Android-specific systems that depend on understanding CPU architecture from Module 2. Module 4 synthesizes all previous knowledge into practical tool usage and challenge-solving. Critical milestone days (1, 10, 15, 20) represent inflection points where theoretical knowledge transitions to practical application.

**Sources:** [README.md:20-41]()

---

## Computer Architecture Fundamentals

### Number Systems and Data Representation

Android reverse engineering requires fluency in multiple number systems for analyzing memory dumps, bytecode, and machine instructions.

| **System** | **Base** | **Digits** | **Usage in RE** | **Example** |
|------------|----------|------------|-----------------|-------------|
| **Binary** | 2 | 0-1 | Machine code, bitwise operations | `0b11010110` |
| **Decimal** | 10 | 0-9 | Human-readable values | `214` |
| **Hexadecimal** | 16 | 0-9, A-F | Memory addresses, bytecode | `0xD6` |

**Practical Applications:**
- Memory addresses are displayed in hexadecimal: `0x7fff5fc01234`
- DEX bytecode instructions use hex encoding: `0x12` = `move-result` opcode
- ARM instruction encoding: `0xE3A00000` = `MOV R0, #0`

**Sources:** [README.md:25]()

---

### CPU Instruction Set Architectures

Android devices predominantly use ARM processors, requiring understanding of RISC vs CISC design philosophies.

| **Architecture Type** | **Design Philosophy** | **Example CPUs** | **Android Usage** |
|----------------------|----------------------|------------------|-------------------|
| **CISC** (Complex) | Variable-length instructions, many addressing modes | x86, x86-64 | Android Emulator (x86 images) |
| **RISC** (Reduced) | Fixed-length instructions, load-store architecture | ARM, MIPS | Physical Android devices (ARM) |

**ARM Architecture Generations:**

| **Version** | **Instruction Set** | **Register Width** | **Android Versions** |
|-------------|--------------------|--------------------|----------------------|
| **ARMv7** | ARM32 | 32-bit | Android 2.3 - present (32-bit apps) |
| **ARMv8-A** | ARM64 (AArch64) | 64-bit | Android 5.0+ (64-bit apps) |

**Sources:** [README.md:24](), [README.md:30]()

---

## ARM Assembly Language

### Register Architecture

ARM uses a register-based architecture where most operations occur in CPU registers rather than memory.

#### ARM32 Register Set

```mermaid
graph LR
    subgraph "General Purpose Registers"
        R0["R0<br/>Arg1/Return Value"]
        R1["R1<br/>Arg2"]
        R2["R2<br/>Arg3"]
        R3["R3<br/>Arg4"]
        R4["R4-R11<br/>Local Variables"]
        R12["R12<br/>Intra-Procedure"]
    end
    
    subgraph "Special Registers"
        R13["R13 (SP)<br/>Stack Pointer"]
        R14["R14 (LR)<br/>Link Register<br/>Return Address"]
        R15["R15 (PC)<br/>Program Counter<br/>Instruction Pointer"]
    end
    
    subgraph "ARM Calling Convention"
        FuncCall["Function Call<br/>BL instruction"]
        FuncRet["Function Return<br/>BX LR instruction"]
    end
    
    R0 --> FuncCall
    R1 --> FuncCall
    R2 --> FuncCall
    R3 --> FuncCall
    FuncCall --> R14
    R14 --> FuncRet
    FuncRet --> R0
    
    R13 -.manages.-> Stack["Call Stack<br/>Local Variables"]
    R15 -.points to.-> Code["Executable Code<br/>Instruction Stream"]
```

**Analysis:** ARM32 uses registers R0-R3 for function arguments and return values. R13 (SP) manages the call stack, R14 (LR) stores return addresses for function calls, and R15 (PC) points to the current instruction. Understanding this convention is essential for analyzing disassembled `.so` files.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:14-21]()

#### ARM64 Register Set

| **Register Type** | **ARM32** | **ARM64** | **Purpose** |
|-------------------|-----------|-----------|-------------|
| **General Purpose** | R0-R12 (32-bit) | X0-X30 (64-bit) | Computation, argument passing |
| **Stack Pointer** | R13 (SP) | SP | Stack management |
| **Link Register** | R14 (LR) | X30 (LR) | Return address storage |
| **Program Counter** | R15 (PC) | PC | Instruction pointer |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:14-21]()

---

### Core Instruction Set

ARM assembly instructions follow a consistent format enabling efficient reverse engineering analysis.

| **Instruction** | **Operation** | **ARM32 Syntax** | **ARM64 Syntax** | **Usage** |
|----------------|---------------|------------------|------------------|-----------|
| **MOV** | Move/Assignment | `MOV R0, #5` | `MOV X0, #5` | Load immediate value |
| **ADD** | Addition | `ADD R0, R1, R2` | `ADD X0, X1, X2` | R0 = R1 + R2 |
| **SUB** | Subtraction | `SUB R0, R1, #10` | `SUB X0, X1, #10` | R0 = R1 - 10 |
| **MUL** | Multiplication | `MUL R0, R1, R2` | `MUL X0, X1, X2` | R0 = R1 * R2 |
| **LDR** | Load from memory | `LDR R0, [R1]` | `LDR X0, [X1]` | Load word at address R1 |
| **STR** | Store to memory | `STR R0, [R1]` | `STR X0, [X1]` | Store word to address R1 |
| **CMP** | Compare | `CMP R0, R1` | `CMP X0, X1` | Set flags for conditional |
| **B** | Branch (jump) | `B label` | `B label` | Unconditional jump |
| **BL** | Branch with link | `BL function` | `BL function` | Call function, save LR |
| **BX/RET** | Return | `BX LR` | `RET` | Return from function |

**Practical Example - Function Implementation:**

ARM32 assembly function calculating `a + b`:
```assembly
.global add_numbers
add_numbers:
    ADD R0, R0, R1    @ R0 = R0 + R1
    BX LR             @ Return to caller
```

Equivalent C code:
```c
int add_numbers(int a, int b) {
    return a + b;
}
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:30-51](), [README.md:27-29]()

---

### Assembly Programming Workflow

```mermaid
graph LR
    Source["Assembly Source<br/>hello.s<br/>.global _start<br/>.section .text"]
    
    Assemble["GNU Assembler<br/>as -o hello.o hello.s"]
    
    Object["Object File<br/>hello.o<br/>ELF relocatable<br/>unlinked symbols"]
    
    Link["GNU Linker<br/>ld -o hello hello.o"]
    
    Binary["Executable Binary<br/>hello<br/>ELF executable<br/>ARM machine code"]
    
    Execute["Execution<br/>./hello<br/>CPU interprets<br/>machine instructions"]
    
    Debug["Debugging<br/>gdb ./hello<br/>disassemble _start<br/>info registers"]
    
    Source --> Assemble
    Assemble --> Object
    Object --> Link
    Link --> Binary
    Binary --> Execute
    Binary --> Debug
```

**Analysis:** ARM assembly code flows through the GNU toolchain (`as` assembler and `ld` linker) to produce ELF executables. The `gdb` debugger enables single-step tracing through machine instructions, essential for understanding native library behavior in Android apps.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:73-78](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:120-125]()

---

## Android Runtime Architecture

### Dalvik VM vs ART Runtime Comparison

Android evolved from interpreted Dalvik VM to compiled ART runtime, fundamentally changing reverse engineering approaches.

| **Characteristic** | **Dalvik VM** | **ART Runtime** |
|-------------------|---------------|-----------------|
| **Code Execution** | Interpreted + JIT compilation | AOT compilation + JIT optimization |
| **Android Versions** | Android 2.2 - 4.4 | Android 5.0+ (default runtime) |
| **Startup Speed** | Fast (direct DEX interpretation) | Slower first launch (AOT compilation) |
| **Runtime Performance** | Lower (repeated interpretation) | Higher (native machine code) |
| **Memory Usage** | Lower (bytecode only) | Higher (stores OAT files) |
| **Battery Consumption** | Higher (continuous interpretation) | Lower (reduced CPU cycles) |
| **Garbage Collection** | Stop-the-world GC | Concurrent GC |
| **File Format** | `.dex` (Dalvik Executable) | `.dex` + `.oat` (OAT compiled) |
| **Reverse Engineering** | Direct Smali manipulation | Requires hooking native code |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:16-36]()

---

### DEX and OAT File Formats

```mermaid
graph TB
    subgraph "Application Source"
        JavaKotlin["Java/Kotlin Source<br/>MainActivity.java<br/>DataModel.kt"]
        Compile["javac/kotlinc<br/>Compilation"]
        ClassFiles[".class Files<br/>JVM Bytecode"]
    end
    
    subgraph "DEX Bytecode (classes.dex)"
        DexCompile["dx/d8 Tool<br/>DEX Compiler"]
        DexFile["classes.dex<br/>Dalvik Executable<br/>Register-based bytecode"]
        DexStructure["DEX Structure:<br/>- magic: 'dex\\n035'<br/>- class_defs_size<br/>- method_ids<br/>- string_ids"]
    end
    
    subgraph "Dalvik Runtime (Android 2.2-4.4)"
        DalvikVM["Dalvik VM<br/>Interpreted Execution"]
        JIT["JIT Compiler<br/>Runtime Optimization<br/>Hotspot Detection"]
    end
    
    subgraph "ART Runtime (Android 5.0+)"
        AOTCompile["dex2oat<br/>AOT Compilation<br/>Install-time"]
        OATFile["base.odex (OAT)<br/>Native Machine Code<br/>ARM/ARM64 instructions"]
        ARTExec["ART VM<br/>Direct Execution<br/>Native Code"]
        JITOpt["Profile-guided JIT<br/>Runtime Hotspot<br/>Optimization"]
    end
    
    subgraph "Reverse Engineering Tools"
        Decompile["jadx<br/>DEX -> Java<br/>Decompilation"]
        Disassemble["baksmali<br/>DEX -> Smali<br/>Disassembly"]
        OATDump["oatdump<br/>OAT Inspection<br/>Machine Code Analysis"]
    end
    
    JavaKotlin --> Compile
    Compile --> ClassFiles
    ClassFiles --> DexCompile
    DexCompile --> DexFile
    DexFile --> DexStructure
    
    DexFile --> DalvikVM
    DalvikVM --> JIT
    
    DexFile --> AOTCompile
    AOTCompile --> OATFile
    OATFile --> ARTExec
    ARTExec --> JITOpt
    
    DexFile --> Decompile
    DexFile --> Disassemble
    OATFile --> OATDump
```

**Analysis:** Java/Kotlin source compiles to JVM `.class` files, then DEX bytecode via `dx`/`d8` tools. Dalvik interprets DEX directly with JIT optimization. ART precompiles DEX to native OAT files using `dex2oat` during installation, stored in `/data/dalvik-cache/` or `/data/app/*/oat/`. Reverse engineers use `jadx` for high-level decompilation, `baksmali` for Smali analysis, and `oatdump` for inspecting AOT-compiled machine code.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:40-61](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:64-81]()

---

### Runtime Execution Models

**Dalvik Execution Flow:**
```bash
# Inspect DEX structure
dexdump classes.dex

# Disassemble to Smali bytecode
baksmali d classes.dex -o output/

# Modify Smali code
vim output/com/example/MainActivity.smali

# Repackage APK
apktool b modified_app/
```

**ART Execution Flow:**
```bash
# Check runtime library in use
adb shell getprop persist.sys.dalvik.vm.lib.2
# Output: libart.so

# Inspect OAT cache directory
adb shell ls /data/dalvik-cache/arm64/

# Dump OAT file structure
adb shell oatdump --oat-file=/data/dalvik-cache/arm64/system@framework@boot.art

# Extract OAT file for analysis
adb shell dd if=/data/app/com.example-1/oat/arm64/base.odex of=/sdcard/base.odex
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:84-108]()

---

## Android System Architecture

### Process Management Hierarchy

```mermaid
graph TB
    subgraph "Kernel Layer"
        LinuxKernel["Linux Kernel<br/>Process Scheduler<br/>Memory Manager"]
    end
    
    subgraph "Init Process (PID 1)"
        Init["/init<br/>System Initialization<br/>Service Startup"]
    end
    
    subgraph "Zygote Process"
        Zygote64["/system/bin/app_process64<br/>Zygote64 Process<br/>Preloads Framework Classes"]
        Zygote32["/system/bin/app_process<br/>Zygote32 Process<br/>32-bit App Support"]
        ZygoteServer["ZygoteServer.acceptCommandPeer()<br/>Listens for Fork Requests"]
    end
    
    subgraph "System Server Process"
        SystemServer["system_server<br/>PID: ~1356<br/>Core System Services"]
        AMS["ActivityManagerService<br/>App Lifecycle Management<br/>Process Priority Control"]
        PMS["PackageManagerService<br/>APK Installation<br/>Permission Management"]
        WMS["WindowManagerService<br/>UI Rendering"]
    end
    
    subgraph "Application Processes"
        AppProc1["com.example.app<br/>Forked from Zygote<br/>Isolated Sandbox"]
        AppProc2["com.android.chrome<br/>Multi-Process Architecture"]
        AppProc3["com.whatsapp<br/>Background Service"]
    end
    
    subgraph "Native Processes"
        SurfaceFlinger["surfaceflinger<br/>Display Compositor"]
        MediaServer["mediaserver<br/>Audio/Video Processing"]
    end
    
    subgraph "OOM Priority Management"
        Priority["Process Priority Levels<br/>oom_adj values:<br/>0 = Foreground (protected)<br/>6 = Background (killable)<br/>15 = Cached (first to kill)"]
    end
    
    LinuxKernel --> Init
    Init --> Zygote64
    Init --> Zygote32
    Zygote64 --> ZygoteServer
    Zygote32 --> ZygoteServer
    
    ZygoteServer -.fork.-> SystemServer
    SystemServer --> AMS
    SystemServer --> PMS
    SystemServer --> WMS
    
    ZygoteServer -.fork.-> AppProc1
    ZygoteServer -.fork.-> AppProc2
    ZygoteServer -.fork.-> AppProc3
    
    Init --> SurfaceFlinger
    Init --> MediaServer
    
    AMS --> Priority
    Priority -.manages.-> AppProc1
    Priority -.manages.-> AppProc2
    Priority -.manages.-> AppProc3
```

**Analysis:** The Zygote process (located at `/system/bin/app_process` or `app_process64`) is the parent of all Android app processes. It preloads Android framework classes and resources, then forks child processes on demand via `ZygoteServer.acceptCommandPeer()`. System Server process hosts critical services like `ActivityManagerService` (AMS) for lifecycle management and `PackageManagerService` (PMS) for package operations. AMS manages process priorities using `oom_adj` values in `/proc/<pid>/oom_adj`, determining which processes to kill under memory pressure.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:12-21](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:25-82]()

---

### Process Inspection and Analysis

**Inspect Running Processes:**
```bash
# List all Android processes
adb shell ps -A

# Filter specific process types
adb shell ps -A | grep zygote
# Output: zygote64   1234  567   123456K fg

adb shell ps -A | grep system_server
# Output: system    1356  567   456789K fg

adb shell ps -A | grep com.example.app
```

**Query Process Memory and Priority:**
```bash
# Get detailed memory information
adb shell dumpsys meminfo com.example.app

# Check OOM adjustment level
adb shell cat /proc/<pid>/oom_adj
# Values: 0 (foreground), 6 (background), 15 (cached)

# View process activity state
adb shell dumpsys activity
```

**Process Lifecycle Management:**
```bash
# Force stop application process
adb shell am force-stop com.example.app

# Start foreground service (persistent)
adb shell am startservice com.example.app/.MyService

# Adjust OOM priority (requires root)
adb shell echo -17 > /proc/<pid>/oom_adj
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:30-100](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:104-158]()

---

### Android Permission System

Android implements a multi-tiered permission model enforced at runtime and by SELinux.

| **Permission Type** | **Risk Level** | **Grant Method** | **Examples** | **Declaration** |
|--------------------|----------------|------------------|--------------|-----------------|
| **Normal** | Low | Auto-granted at install | `INTERNET`, `ACCESS_NETWORK_STATE`, `VIBRATE` | `AndroidManifest.xml` |
| **Dangerous** | High (privacy) | Runtime user approval | `CAMERA`, `READ_CONTACTS`, `ACCESS_FINE_LOCATION` | Manifest + runtime request |
| **Special** | System-level | Manual settings or signature | `SYSTEM_ALERT_WINDOW`, `MANAGE_EXTERNAL_STORAGE` | Special APIs |

**Permission Request Flow (API 23+):**

```mermaid
graph TB
    App["Application<br/>Requests Permission"]
    
    Check["ContextCompat.checkSelfPermission()<br/>Context context<br/>String permission"]
    
    Granted{"Permission<br/>Already Granted?"}
    
    Request["ActivityCompat.requestPermissions()<br/>Activity activity<br/>String[] permissions<br/>int requestCode"]
    
    Dialog["System Permission Dialog<br/>User Decision:<br/>Allow / Deny / Deny Forever"]
    
    Callback["onRequestPermissionsResult()<br/>int requestCode<br/>String[] permissions<br/>int[] grantResults"]
    
    Execute["Execute Protected<br/>Functionality<br/>Camera, Location, etc."]
    
    Denied["Permission Denied<br/>Graceful Degradation"]
    
    App --> Check
    Check --> Granted
    Granted -->|Yes| Execute
    Granted -->|No| Request
    Request --> Dialog
    Dialog --> Callback
    Callback -->|GRANTED| Execute
    Callback -->|DENIED| Denied
```

**Analysis:** Android 6.0+ requires dangerous permissions to be requested at runtime. The app calls `checkSelfPermission()` to verify current permission status, then `requestPermissions()` to display a system dialog. User response triggers `onRequestPermissionsResult()` callback with grant results. Understanding this flow is essential for bypassing permission checks during reverse engineering.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:12-46]()

---

### Permission Management and Bypass Techniques

**Query Application Permissions:**
```bash
# List all system permissions
adb shell pm list permissions

# View app-specific permissions
adb shell dumpsys package com.example.app | grep permission

# Grant/revoke permissions (root required)
adb shell pm grant com.example.app android.permission.CAMERA
adb shell pm revoke com.example.app android.permission.CAMERA
```

**SELinux Integration:**
```bash
# Check SELinux enforcement mode
adb shell getenforce
# Output: Enforcing (enabled) or Permissive (logging only)

# Disable SELinux (root required)
adb shell setenforce 0

# View SELinux denials
adb shell dmesg | grep avc
```

**Permission Hook Examples:**

Using Frida to bypass `checkSelfPermission()`:
```javascript
Java.perform(function() {
    var ActivityCompat = Java.use("androidx.core.app.ActivityCompat");
    ActivityCompat.checkSelfPermission.implementation = function(context, permission) {
        console.log("Bypassing checkSelfPermission: " + permission);
        return 0;  // PERMISSION_GRANTED
    };
});
```

Modifying `AndroidManifest.xml` via APKTool:
```bash
apktool d app.apk -o decompiled/
vim decompiled/AndroidManifest.xml
# Add: <uses-permission android:name="android.permission.CAMERA"/>
apktool b decompiled -o modded.apk
jarsigner -verbose -keystore my.keystore modded.apk alias_name
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:50-129]()

---

## Android Application Storage

### Directory Structure Hierarchy

Android applications store data in isolated directories under `/data/data/<package_name>/`, accessible only with root privileges or via `run-as` for debuggable apps.

```mermaid
graph TB
    Root["/data/data/com.example.app/<br/>Application Root Directory<br/>Owner: u0_a123, Mode: 700"]
    
    subgraph "Cache & Temporary"
        Cache["cache/<br/>Temporary Files<br/>Cleared by System<br/>Low Memory"]
        CodeCache["code_cache/<br/>ART/JIT Compilation<br/>Optimized DEX<br/>OAT Files"]
    end
    
    subgraph "Persistent Storage"
        Files["files/<br/>Internal Storage<br/>Context.getFilesDir()<br/>Private to App"]
        FilesLog["files/logs/<br/>Application Logs"]
        FilesConfig["files/config.json<br/>Configuration Data"]
    end
    
    subgraph "Structured Data"
        Databases["databases/<br/>SQLite Storage<br/>openOrCreateDatabase()"]
        UserDB["databases/user.db<br/>Main Database File"]
        DBShm["databases/user.db-shm<br/>Shared Memory File"]
        DBWal["databases/user.db-wal<br/>Write-Ahead Log"]
    end
    
    subgraph "Key-Value Storage"
        SharedPrefs["shared_prefs/<br/>XML Preferences<br/>getSharedPreferences()"]
        SettingsXML["shared_prefs/settings.xml<br/>App Settings"]
        UserDataXML["shared_prefs/user_data.xml<br/>User Preferences"]
    end
    
    subgraph "Native Libraries"
        Lib["lib/<br/>Native .so Files<br/>System.loadLibrary()"]
        LibNative["lib/libnative.so<br/>JNI Implementation"]
    end
    
    subgraph "Component-Specific"
        AppWebView["app_webview/<br/>WebView Cache<br/>Cookies, LocalStorage"]
        AppFlutter["app_flutter/<br/>Flutter Assets<br/>Engine Resources"]
    end
    
    Root --> Cache
    Root --> CodeCache
    Root --> Files
    Files --> FilesLog
    Files --> FilesConfig
    Root --> Databases
    Databases --> UserDB
    Databases --> DBShm
    Databases --> DBWal
    Root --> SharedPrefs
    SharedPrefs --> SettingsXML
    SharedPrefs --> UserDataXML
    Root --> Lib
    Lib --> LibNative
    Root --> AppWebView
    Root --> AppFlutter
```

**Analysis:** The `/data/data/` directory structure mirrors Android's storage APIs. `files/` maps to `Context.getFilesDir()`, `databases/` to `SQLiteDatabase.openOrCreateDatabase()`, and `shared_prefs/` to `Context.getSharedPreferences()`. SQLite databases use WAL (Write-Ahead Logging) mode generating `.db-shm` and `.db-wal` auxiliary files. Native libraries in `lib/` are loaded via `System.loadLibrary()`.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:12-40]()

---

### Storage Mechanisms and Access Patterns

| **Storage Type** | **API** | **Access Scope** | **Persistence** | **Use Cases** |
|-----------------|---------|------------------|-----------------|---------------|
| **Internal Storage** | `Context.getFilesDir()` | Private (app only) | Until app uninstall | Configuration files, logs |
| **External Storage** | `Environment.getExternalStorageDirectory()` | Public (all apps) | Persistent | Media, downloads, shared files |
| **SharedPreferences** | `Context.getSharedPreferences()` | Private (app only) | Until app uninstall | Simple key-value settings |
| **SQLite Database** | `SQLiteDatabase.openOrCreateDatabase()` | Private (app only) | Until app uninstall | Structured relational data |
| **Cache** | `Context.getCacheDir()` | Private (app only) | Cleared by system | Temporary files, image cache |

**Internal Storage Access:**
```bash
# Access via run-as (debuggable apps only)
adb shell run-as com.example.app ls -l /data/data/com.example.app/files/

# Root access required for non-debuggable apps
adb shell
su
cd /data/data/com.example.app/files/
```

**External Storage Access:**
```bash
# Publicly accessible location
adb shell ls -l /sdcard/Android/data/com.example.app/

# Requires WRITE_EXTERNAL_STORAGE permission
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:50-70](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:74-121]()

---

### Data Extraction and Analysis Techniques

**SQLite Database Extraction:**
```bash
# Dump database schema and data
adb shell "sqlite3 /data/data/com.example.app/databases/user.db .dump"

# Execute specific query
adb shell "sqlite3 /data/data/com.example.app/databases/user.db 'SELECT * FROM users;'"

# Pull database for offline analysis
adb pull /data/data/com.example.app/databases/user.db .
sqlite3 user.db
.schema
.tables
SELECT * FROM sensitive_table;
```

**SharedPreferences Inspection:**
```bash
# View XML preferences
adb shell cat /data/data/com.example.app/shared_prefs/settings.xml

# Example output:
# <?xml version='1.0' encoding='utf-8' standalone='yes' ?>
# <map>
#     <string name="username">admin</string>
#     <boolean name="is_premium" value="false" />
# </map>

# Modify preferences (root required)
adb shell "echo '<string name=\"is_premium\">true</string>' >> /data/data/com.example.app/shared_prefs/settings.xml"
```

**Frida Hook for SharedPreferences:**
```javascript
Java.perform(function() {
    var SharedPreferencesImpl = Java.use("android.app.SharedPreferencesImpl");
    SharedPreferencesImpl.getString.implementation = function(key, defValue) {
        var value = this.getString(key, defValue);
        console.log("SharedPreferences.getString('" + key + "') = " + value);
        return value;
    };
});
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:124-212]()

---

## Reverse Engineering Tools

### Static Analysis Tools

Stage 1 introduces foundational binary analysis tools applicable to native Android libraries.

| **Tool** | **Primary Function** | **Input Format** | **Output Format** | **Key Use Cases** |
|---------|---------------------|------------------|-------------------|-------------------|
| **IDA Pro** | Interactive disassembler | ELF `.so`, ARM binaries | Assembly, pseudocode | Advanced native code analysis, debugging |
| **Ghidra** | NSA decompiler | ELF `.so`, DEX, APK | C-like pseudocode | Free alternative to IDA, automated analysis |
| **objdump** | GNU binutils disassembler | ELF `.so` files | Assembly listing | Quick disassembly, section inspection |
| **readelf** | ELF header parser | ELF `.so` files | Header information | Symbol table, section headers, dynamic linking |

**Sources:** [README.md:37]()

---

### ELF File Structure Analysis

Native Android libraries (`.so` files) use ELF (Executable and Linkable Format) containing multiple sections.

```mermaid
graph TB
    subgraph "ELF File Structure"
        ELFHeader["ELF Header<br/>Magic: 0x7F 'E' 'L' 'F'<br/>Class: 32/64-bit<br/>Machine: ARM/ARM64"]
        
        ProgramHeaders["Program Headers<br/>PT_LOAD segments<br/>Memory mapping info<br/>Execution layout"]
        
        SectionHeaders["Section Headers<br/>Section metadata<br/>Linking information"]
    end
    
    subgraph "Code & Data Sections"
        TextSection[".text<br/>Executable Code<br/>ARM Instructions<br/>Function Bodies"]
        
        RodataSection[".rodata<br/>Read-only Data<br/>String Literals<br/>Constants"]
        
        DataSection[".data<br/>Initialized Data<br/>Global Variables"]
        
        BssSection[".bss<br/>Uninitialized Data<br/>Zero-initialized"]
    end
    
    subgraph "Symbol & Relocation"
        Symtab[".symtab<br/>Symbol Table<br/>Function Names<br/>Variable Names"]
        
        Dynsym[".dynsym<br/>Dynamic Symbols<br/>External References<br/>JNI_OnLoad"]
        
        Rel[".rel.dyn / .rel.plt<br/>Relocation Entries<br/>Address Fixups"]
    end
    
    subgraph "Dynamic Linking"
        Dynamic[".dynamic<br/>Dynamic Section<br/>Shared Library Deps<br/>DT_NEEDED entries"]
        
        Got[".got / .got.plt<br/>Global Offset Table<br/>Function Pointers<br/>PLT Stubs"]
    end
    
    subgraph "Analysis Tools"
        ReadElf["readelf -h libnative.so<br/>ELF Header"]
        ReadElfSections["readelf -S libnative.so<br/>Section Headers"]
        ReadElfSymbols["readelf -s libnative.so<br/>Symbol Table"]
        ObjDump["objdump -d libnative.so<br/>Disassembly"]
        Strings["strings libnative.so<br/>String Extraction"]
    end
    
    ELFHeader --> ProgramHeaders
    ELFHeader --> SectionHeaders
    
    SectionHeaders --> TextSection
    SectionHeaders --> RodataSection
    SectionHeaders --> DataSection
    SectionHeaders --> BssSection
    SectionHeaders --> Symtab
    SectionHeaders --> Dynsym
    SectionHeaders --> Rel
    SectionHeaders --> Dynamic
    SectionHeaders --> Got
    
    ELFHeader --> ReadElf
    SectionHeaders --> ReadElfSections
    Symtab --> ReadElfSymbols
    Dynsym --> ReadElfSymbols
    TextSection --> ObjDump
    RodataSection --> Strings
```

**Analysis:** ELF files contain an ELF header identifying the architecture (ARM/ARM64), program headers defining memory layout, and section headers organizing code/data. The `.text` section contains ARM machine code, `.symtab` lists function/variable names (unless stripped), and `.dynamic` specifies shared library dependencies. The `readelf` tool parses headers and symbols, while `objdump` disassembles the `.text` section into ARM assembly.

**Sources:** [README.md:38]()

---

### Native Debugging with GDB and LLDB

Dynamic analysis of native code requires attaching debuggers to running processes.

**GDB Workflow:**
```bash
# Attach to running process
adb forward tcp:5039 tcp:5039
gdbserver :5039 --attach <pid>

# Connect from host
gdb
(gdb) target remote :5039
(gdb) set sysroot /path/to/android/system
(gdb) continue
```

**LLDB Workflow:**
```bash
# Attach LLDB to process
adb shell
su
lldb -p <pid>

# Common LLDB commands
(lldb) image list                    # List loaded libraries
(lldb) breakpoint set -n JNI_OnLoad  # Set breakpoint on function
(lldb) continue                      # Resume execution
(lldb) register read                 # View register state
(lldb) disassemble                   # Disassemble current function
(lldb) memory read 0x12345678        # Read memory address
```

**Debugging ARM Assembly:**
```bash
# Compile with debug symbols
as -g -o hello.o hello.s
ld -o hello hello.o

# Debug with GDB
gdb ./hello
(gdb) disassemble _start
(gdb) break _start
(gdb) run
(gdb) info registers
(gdb) stepi                          # Single-step instructions
(gdb) x/10i $pc                      # Examine next 10 instructions
```

**Sources:** [README.md:39](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:129-141]()

---

## Integration with Subsequent Stages

Stage 1 establishes prerequisites for advanced topics in later curriculum stages.

### Knowledge Application to Stage 2

| **Stage 1 Foundation** | **Stage 2 Application** | **Specific Techniques** |
|------------------------|-------------------------|-------------------------|
| ARM assembly language | Native library analysis | Reversing JNI functions, hooking `.so` exports |
| Dalvik/ART architecture | DEX decompilation | Understanding Smali bytecode, OAT unpacking |
| Process management | Dynamic debugging | Attaching Frida to app processes, monitoring lifecycle |
| Permission system | Permission bypass | Hooking `checkSelfPermission()`, manifest modification |
| Storage hierarchy | Data extraction | Dumping SQLite databases, reading SharedPreferences |
| ELF file format | Native debugging | Setting breakpoints in `.so` files, analyzing JNI calls |

**Sources:** [README.md:45-71]()

### Preparatory Skills for CTF Challenges

Day 20 introduces beginner-level CTF challenges that synthesize Stage 1 concepts. These challenges require:

- **Binary analysis**: Using `readelf`, `objdump` to inspect ELF structure
- **Assembly reading**: Interpreting ARM disassembly to understand control flow
- **Android internals**: Leveraging knowledge of process management and storage
- **Tool proficiency**: Applying IDA Pro/Ghidra for static analysis, GDB for dynamic debugging

Successful completion of Stage 1 enables students to approach Crackme Level 01 (basic root detection, debug detection, AES decryption) covered in [Level 01: UnCrackable-Level1](#3.1).

**Sources:** [README.md:41](), [README.md:96]()

---

## Summary

Stage 1: Computer Foundations & Reverse Concepts provides the theoretical and practical groundwork for Android reverse engineering through four progressive modules:

1. **Computer Architecture Fundamentals** (Day 1-4): Number systems, CPU instruction sets, CISC vs RISC
2. **ARM Assembly Language** (Day 5-9, 15): ARM32/ARM64 registers, instruction set, practical coding
3. **Android Runtime & System Components** (Day 10-14): Dalvik/ART, Zygote, permissions, storage hierarchy
4. **Reverse Engineering Tools** (Day 16-20): IDA Pro, Ghidra, ELF analysis, GDB/LLDB debugging, CTF challenges

Mastery of these topics enables progression to Stage 2's APK-specific techniques (Smali manipulation, Frida hooking, DEX unpacking) and ultimately Stage 3's advanced challenges (protocol analysis, vulnerability discovery, complete app reverse engineering).

**Sources:** [README.md:17-41]()

---

# Page: Stage 2: APK Reverse Engineering Basics (Day 21-50)

# Stage 2: APK Reverse Engineering Basics (Day 21-50)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Stage 2 (Days 21-50) provides comprehensive training in Android APK reverse engineering fundamentals. This stage bridges foundational computer architecture knowledge from [Stage 1](#2.1) with practical reverse engineering techniques. Students learn to decompile APKs, analyze DEX bytecode, manipulate Smali assembly, perform dynamic debugging with Frida and Xposed, and execute real-world attacks including VIP restriction bypass, SSL pinning circumvention, and cryptographic algorithm reversal.

This stage prepares students for [Stage 3](#2.3) advanced topics and provides the technical foundation for solving [Crackme Level 01](#3.1) and [Crackme Level 02](#3.2) challenges. For tool setup and ecosystem overview, see [Tools and Ecosystem](#5).

**Sources**: [README.md:45-71]()

---

## Stage 2 Learning Progression

Stage 2 follows a structured 30-day progression through four major technical domains:

| **Days** | **Domain** | **Core Skills** | **Milestone** |
|----------|------------|-----------------|---------------|
| 21-26 | Static Analysis | APK structure, DEX format, Smali language, repackaging, signing | Modify and rebuild APK |
| 27-31 | Dynamic Analysis | `logcat` monitoring, Frida hooking, JNI analysis, Xposed framework | Hook runtime behavior |
| 32-38 | Practical Attacks | VIP cracking, SSL pinning bypass, crypto reversal, protocol analysis, anti-update bypass, game hacking | Execute real exploits |
| 39-41 | Evasion Techniques | Anti-anti-debugging, hardening mechanisms, unpacking (脱壳) | Defeat protections |

**Sources**: [README.md:45-71]()

---

## APK Structure and Static Analysis (Days 21-26)

### Day 21-23: APK and DEX File Structure

The APK file format is a ZIP archive containing several critical components that define Android application structure and behavior.

```mermaid
graph TB
    APK["APK Package<br/>(application.apk)"]
    
    APK --> Manifest["AndroidManifest.xml<br/>Application metadata"]
    APK --> Resources["Resources<br/>(res/, assets/)"]
    APK --> DEX["classes.dex<br/>Dalvik Executable"]
    APK --> Native["lib/<br/>Native libraries"]
    APK --> META["META-INF/<br/>Signature files"]
    
    DEX --> HeaderItem["header_item<br/>Magic, version, checksums"]
    DEX --> StringIds["string_ids<br/>StringIdItem array"]
    DEX --> TypeIds["type_ids<br/>TypeIdItem array"]
    DEX --> ProtoIds["proto_ids<br/>ProtoIdItem array"]
    DEX --> FieldIds["field_ids<br/>FieldIdItem array"]
    DEX --> MethodIds["method_ids<br/>MethodIdItem array"]
    DEX --> ClassDefs["class_defs<br/>ClassDefItem array"]
    DEX --> Data["data<br/>Method code, debug info"]
    
    ClassDefs --> ClassDefItem["ClassDefItem<br/>class_idx, access_flags"]
    ClassDefItem --> ClassDataItem["class_data_item<br/>Field and method lists"]
    ClassDataItem --> EncodedMethod["encoded_method<br/>method_idx, code_off"]
    EncodedMethod --> CodeItem["code_item<br/>Bytecode instructions"]
    
    Manifest --> Permissions["<uses-permission><br/>android.permission.*"]
    Manifest --> Components["<activity>, <service><br/><receiver>, <provider>"]
    
    style APK fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DEX fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**DEX File Structure Components** (Day 23):

| **Structure** | **Type** | **Purpose** |
|---------------|----------|-------------|
| `header_item` | File header | Magic number `0x6465780A`, version, checksums |
| `StringIdItem` | String pool | All strings referenced in DEX |
| `TypeIdItem` | Type definitions | Class/interface descriptors |
| `ProtoIdItem` | Method prototypes | Return type and parameter types |
| `FieldIdItem` | Field definitions | Class fields with types |
| `MethodIdItem` | Method definitions | Method names and prototypes |
| `ClassDefItem` | Class definitions | Access flags, superclass, interfaces |
| `code_item` | Method bytecode | Dalvik VM instructions |

**Sources**: [README.md:50-52]()

### Day 24-25: Smali Language Fundamentals

Smali is the human-readable assembly language representation of DEX bytecode. Understanding Smali is critical for manual code modification and analysis.

```mermaid
graph LR
    JavaCode["Java Source<br/>.java files"]
    JavacCompile["javac compiler"]
    Bytecode["Java Bytecode<br/>.class files"]
    D8Compile["d8/dx tool"]
    DEX["DEX Bytecode<br/>classes.dex"]
    
    Baksmali["baksmali<br/>disassembler"]
    Smali["Smali Assembly<br/>.smali files"]
    SmaliTool["smali<br/>assembler"]
    
    JavaCode --> JavacCompile --> Bytecode --> D8Compile --> DEX
    DEX --> Baksmali --> Smali
    Smali --> SmaliTool --> DEX
    
    Smali --> Manual["Manual<br/>Modification"]
    Manual --> SmaliTool
```

**Core Smali Instruction Categories**:

| **Category** | **Instructions** | **Purpose** | **Example** |
|--------------|------------------|-------------|-------------|
| Data Movement | `move`, `move-result`, `move-exception` | Register operations | `move v0, v1` |
| Constants | `const`, `const/4`, `const-string` | Load immediate values | `const/4 v0, 0x1` |
| Arithmetic | `add-int`, `sub-int`, `mul-int`, `div-int` | Integer operations | `add-int v0, v1, v2` |
| Comparison | `if-eq`, `if-ne`, `if-lt`, `if-ge` | Conditional branches | `if-eq v0, v1, :label` |
| Method Calls | `invoke-virtual`, `invoke-static`, `invoke-direct` | Method invocation | `invoke-virtual {v0}, Lcom/example/Class;->method()V` |
| Field Access | `iget`, `iput`, `sget`, `sput` | Instance/static fields | `iget v0, v1, Lcom/example/Class;->field:I` |
| Return | `return`, `return-void`, `return-object` | Method return | `return v0` |

**Smali Method Structure Example**:

```smali
.method public isVip()Z
    .registers 2
    
    const/4 v0, 0x0        # Load false (0x0) into register v0
    
    return v0              # Return boolean value in v0
.end method
```

**Sources**: [README.md:53-54]()

### Day 26: APK Repackaging and Signing Workflow

After modifying Smali code or resources, APKs must be repackaged and signed before installation.

```mermaid
graph TB
    OriginalAPK["Original APK<br/>application.apk"]
    
    Apktool["apktool d<br/>application.apk"]
    DecodedDir["Decoded Directory<br/>application/"]
    
    DecodedDir --> SmaliFiles["smali/<br/>.smali files"]
    DecodedDir --> ResourceFiles["res/<br/>XML, images"]
    DecodedDir --> ManifestFile["AndroidManifest.xml"]
    DecodedDir --> ApktoolYml["apktool.yml<br/>Build metadata"]
    
    SmaliFiles --> Modify["Manual Modification<br/>Edit .smali files"]
    ResourceFiles --> ModifyRes["Edit Resources<br/>strings.xml, layouts"]
    ManifestFile --> ModifyManifest["Edit Manifest<br/>Permissions, components"]
    
    Modify --> Build["apktool b<br/>application/"]
    ModifyRes --> Build
    ModifyManifest --> Build
    
    Build --> UnsignedAPK["Unsigned APK<br/>application/dist/application.apk"]
    
    UnsignedAPK --> KeyGen["keytool -genkey<br/>Generate keystore"]
    KeyGen --> Keystore["my-release-key.jks"]
    
    UnsignedAPK --> AlignAPK["zipalign -v 4<br/>Align APK"]
    AlignAPK --> AlignedAPK["application-aligned.apk"]
    
    AlignedAPK --> SignAPK["apksigner sign<br/>--ks my-release-key.jks"]
    Keystore --> SignAPK
    SignAPK --> SignedAPK["application-signed.apk"]
    
    SignedAPK --> Install["adb install<br/>application-signed.apk"]
    
    OriginalAPK --> Apktool --> DecodedDir
```

**Command Workflow**:

```bash
# 1. Decompile APK
apktool d application.apk -o application/

# 2. Modify files in application/ directory
# Edit smali/, res/, AndroidManifest.xml

# 3. Rebuild APK
apktool b application/ -o application-unsigned.apk

# 4. Generate signing key (one-time)
keytool -genkey -v -keystore my-release-key.jks -keyalg RSA -keysize 2048 -validity 10000

# 5. Align APK
zipalign -v 4 application-unsigned.apk application-aligned.apk

# 6. Sign APK
apksigner sign --ks my-release-key.jks --out application-signed.apk application-aligned.apk

# 7. Install
adb install application-signed.apk
```

**Sources**: [README.md:55-56]()

---

## Dynamic Analysis Fundamentals (Days 27-31)

### Day 27: Dynamic Debugging with Logcat

`logcat` provides real-time access to Android system logs, enabling behavior observation during runtime.

**Log Priority Levels**:

| **Priority** | **Tag** | **Purpose** |
|--------------|---------|-------------|
| Verbose | `V` | Detailed diagnostic information |
| Debug | `D` | Debug messages for development |
| Info | `I` | General informational messages |
| Warning | `W` | Warning messages |
| Error | `E` | Error conditions |
| Fatal | `F` | Fatal errors leading to crashes |

**Common `logcat` Commands**:

```bash
# View all logs
adb logcat

# Filter by priority
adb logcat *:E  # Only errors

# Filter by tag
adb logcat ActivityManager:I *:S

# Save to file
adb logcat -f /sdcard/logcat.txt

# Clear buffer
adb logcat -c

# View specific app logs (requires app PID)
adb logcat --pid=$(adb shell pidof -s com.example.app)
```

**Sources**: [README.md:56]()

### Day 28-29: Frida Framework for Java Hooking

Frida is a dynamic instrumentation framework that enables runtime code manipulation without modifying the APK.

```mermaid
graph TB
    FridaServer["frida-server<br/>Running on Android device"]
    FridaClient["Frida Client<br/>Python/JavaScript on host"]
    
    TargetApp["Target Application<br/>com.example.app"]
    TargetProcess["App Process<br/>PID: 1234"]
    
    JavaLayer["Java Layer<br/>Dalvik/ART VM"]
    NativeLayer["Native Layer<br/>libnative.so"]
    
    FridaClient -->|USB/Network| FridaServer
    FridaServer -->|Inject| TargetProcess
    
    TargetProcess --> JavaLayer
    TargetProcess --> NativeLayer
    
    FridaScript["Frida Script<br/>hook.js"]
    
    FridaScript --> JavaInterceptor["Java.use()<br/>Hook Java methods"]
    FridaScript --> NativeInterceptor["Interceptor.attach()<br/>Hook native functions"]
    
    JavaInterceptor -->|Modify| MethodImpl["isVip() implementation"]
    JavaInterceptor -->|Read| FieldValues["Field values"]
    JavaInterceptor -->|Replace| ReturnValues["Return values"]
    
    NativeInterceptor -->|Hook| NativeFunc["strcmp(), memcpy()"]
    NativeInterceptor -->|Trace| FunctionCalls["Function call trace"]
    
    FridaClient --> FridaScript
```

**Frida Java Hook Pattern** (Day 28):

```javascript
// Attach to process
Java.perform(function() {
    // Get class reference
    var MainActivity = Java.use("com.example.app.MainActivity");
    
    // Hook method
    MainActivity.isVip.implementation = function() {
        console.log("[+] isVip() called");
        
        // Call original method
        var result = this.isVip();
        console.log("[+] Original result: " + result);
        
        // Override return value
        console.log("[+] Returning true");
        return true;
    };
});
```

**Frida Hook Scenarios** (Day 29):

| **Scenario** | **Target** | **Technique** |
|--------------|------------|---------------|
| Bypass root detection | `RootCheck.isRooted()` | Return `false` |
| Unlock VIP features | `User.isVip()` | Return `true` |
| Bypass SSL pinning | `OkHttpClient.certificatePinner()` | Replace with empty pinner |
| Dump encryption keys | `Cipher.init()` | Log `SecretKey` parameter |
| Trace method calls | Any method | Log arguments and returns |

**Sources**: [README.md:57-58]()

### Day 30: JNI and Native Method Reversal

JNI (Java Native Interface) enables Java code to call C/C++ native functions in `.so` libraries.

```mermaid
graph TB
    subgraph "Java Layer"
        JavaClass["Java Class<br/>NativeLib.java"]
        NativeMethod["native method<br/>public native String getSecret()"]
    end
    
    subgraph "JNI Bridge"
        JNIEnv["JNIEnv*<br/>JNI function table"]
        JavaVM["JavaVM*<br/>VM interface"]
        RegisterNatives["RegisterNatives()<br/>Dynamic registration"]
    end
    
    subgraph "Native Layer (.so)"
        JNI_OnLoad["JNI_OnLoad()<br/>Library initialization"]
        NativeImpl["Java_com_example_NativeLib_getSecret<br/>C++ implementation"]
        NativeFuncs["strcmp(), malloc()<br/>Standard C functions"]
    end
    
    JavaClass --> NativeMethod
    NativeMethod -->|JNI Call| JNIEnv
    JNIEnv --> JNI_OnLoad
    JNI_OnLoad --> RegisterNatives
    RegisterNatives --> NativeImpl
    NativeImpl --> NativeFuncs
    
    subgraph "Reverse Engineering Tools"
        IDA["IDA Pro / Ghidra<br/>Static analysis"]
        Frida["Frida Interceptor<br/>Dynamic hooking"]
        GDB["GDB / LLDB<br/>Debugger"]
    end
    
    NativeImpl -.analyzed by.-> IDA
    NativeImpl -.hooked by.-> Frida
    NativeImpl -.debugged by.-> GDB
```

**JNI Method Naming Convention**:

```
Java_<package>_<class>_<method>

Example:
Java: com.example.app.NativeLib.getSecret()
Native: Java_com_example_app_NativeLib_getSecret(JNIEnv* env, jobject thiz)
```

**JNI Function Signature Types**:

| **Java Type** | **JNI Type** | **C Type** |
|---------------|--------------|------------|
| `boolean` | `jboolean` | `unsigned char` |
| `int` | `jint` | `int32_t` |
| `long` | `jlong` | `int64_t` |
| `String` | `jstring` | Opaque reference |
| `Object` | `jobject` | Opaque reference |
| `Class` | `jclass` | Opaque reference |

**Frida Native Hook Example** (Day 30):

```javascript
// Hook native function by address
var baseAddr = Module.findBaseAddress("libnative.so");
var funcAddr = baseAddr.add(0x1234);  // Offset from IDA Pro

Interceptor.attach(funcAddr, {
    onEnter: function(args) {
        console.log("[+] Function called");
        console.log("[+] arg0: " + args[0]);
        console.log("[+] arg1: " + args[1].readCString());
    },
    onLeave: function(retval) {
        console.log("[+] Return value: " + retval);
    }
});

// Hook native function by name
var strcmp = Module.findExportByName("libc.so", "strcmp");
Interceptor.attach(strcmp, {
    onEnter: function(args) {
        console.log("[+] strcmp: " + args[0].readCString() + " vs " + args[1].readCString());
    }
});
```

**Sources**: [README.md:59]()

### Day 31: Xposed Framework

Xposed enables system-level hooking by modifying the Android runtime. Unlike Frida, Xposed hooks persist after reboot and work at a deeper system level.

```mermaid
graph TB
    XposedFramework["Xposed Framework<br/>Modified Android Runtime"]
    
    XposedInstaller["Xposed Installer<br/>Module management"]
    XposedModule["Xposed Module<br/>Custom .apk"]
    
    XposedInstaller --> XposedModule
    XposedModule --> ModuleCode["Module Code<br/>implements IXposedHookLoadPackage"]
    
    ModuleCode --> HandleLoadPackage["handleLoadPackage()<br/>Entry point"]
    HandleLoadPackage --> FindAndHookMethod["findAndHookMethod()"]
    
    FindAndHookMethod --> BeforeHook["beforeHookedMethod()<br/>Modify parameters"]
    FindAndHookMethod --> AfterHook["afterHookedMethod()<br/>Modify return value"]
    FindAndHookMethod --> ReplaceHook["replaceHookedMethod()<br/>Replace implementation"]
    
    TargetApp["Target Application<br/>Any app on system"]
    TargetApp --> HookedMethod["Hooked Method<br/>Modified behavior"]
    
    BeforeHook -.modifies.-> HookedMethod
    AfterHook -.modifies.-> HookedMethod
    ReplaceHook -.replaces.-> HookedMethod
    
    XposedFramework --> XposedModule
    XposedFramework --> TargetApp
```

**Xposed Module Implementation Pattern**:

```java
public class HookModule implements IXposedHookLoadPackage {
    @Override
    public void handleLoadPackage(XC_LoadPackage.LoadPackageParam lpparam) throws Throwable {
        // Only hook specific package
        if (!lpparam.packageName.equals("com.example.app"))
            return;
        
        // Hook method
        XposedHelpers.findAndHookMethod(
            "com.example.app.MainActivity",      // Class name
            lpparam.classLoader,                  // Class loader
            "isVip",                              // Method name
            new XC_MethodHook() {                 // Hook implementation
                @Override
                protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
                    XposedBridge.log("[+] isVip() called");
                }
                
                @Override
                protected void afterHookedMethod(MethodHookParam param) throws Throwable {
                    // Override return value
                    param.setResult(true);
                    XposedBridge.log("[+] Returning true");
                }
            }
        );
    }
}
```

**Xposed vs Frida Comparison**:

| **Feature** | **Xposed** | **Frida** |
|-------------|------------|-----------|
| **Installation** | Requires root and framework flash | Requires root or repackaged APK |
| **Persistence** | Hooks persist after reboot | Hooks lost after process restart |
| **Language** | Java/Kotlin | JavaScript/Python |
| **Scope** | System-wide hooks | Per-process hooks |
| **Development** | Compile APK module | Script files |
| **Performance** | Slight overhead | Minimal overhead |

**Sources**: [README.md:60]()

---

## Practical Attack Techniques (Days 32-38)

### Day 32: VIP Restriction Bypass

VIP feature unlocking is a common reverse engineering target demonstrating practical application of Smali modification and runtime hooking.

```mermaid
graph LR
    App["Application<br/>com.example.app"]
    
    VIPCheck["VIP Check Logic"]
    VIPCheck --> LocalCheck["Local Check<br/>SharedPreferences"]
    VIPCheck --> ServerCheck["Server Check<br/>API validation"]
    
    LocalCheck --> isPremium["isPremium()<br/>returns boolean"]
    ServerCheck --> validateToken["validateToken(String)<br/>returns boolean"]
    
    subgraph "Attack Methods"
        Method1["Smali Patching<br/>Modify .smali files"]
        Method2["Frida Hook<br/>Runtime modification"]
        Method3["Xposed Module<br/>System hook"]
    end
    
    Method1 --> SmaliEdit["Edit isPremium()<br/>return true"]
    SmaliEdit --> Repackage["apktool b + sign"]
    
    Method2 --> FridaScript["Java.use().implementation<br/>Override return"]
    
    Method3 --> XposedHook["findAndHookMethod<br/>afterHookedMethod"]
    
    App --> VIPCheck
```

**VIP Bypass Strategies**:

| **Technique** | **Target** | **Advantage** | **Limitation** |
|---------------|------------|---------------|----------------|
| Smali modification | `isPremium()` return value | Permanent, no runtime dependency | Requires repackaging, signature invalidation |
| Frida hook | Runtime method override | No APK modification needed | Must run Frida each time |
| Xposed module | System-level hook | Persistent across reboots | Requires Xposed framework |
| SharedPreferences edit | `/data/data/pkg/shared_prefs/` | Simple, direct data modification | May have server validation |

**Smali Modification Example**:

```smali
# Original method
.method public isPremium()Z
    .registers 3
    
    invoke-virtual {p0}, Lcom/example/User;->getSubscriptionStatus()I
    move-result v0
    
    const/4 v1, 0x1
    if-ne v0, v1, :cond_0
    
    const/4 v0, 0x1
    return v0
    
    :cond_0
    const/4 v0, 0x0
    return v0
.end method

# Modified method - always return true
.method public isPremium()Z
    .registers 2
    
    const/4 v0, 0x1    # Load true
    return v0           # Return immediately
.end method
```

**Sources**: [README.md:61]()

### Day 33: SSL Pinning Bypass

SSL certificate pinning prevents man-in-the-middle attacks by validating server certificates against a hardcoded set. Bypassing pinning enables API traffic analysis.

```mermaid
graph TB
    App["Android Application"]
    
    NetworkStack["Network Stack"]
    NetworkStack --> OkHttp["OkHttp 3.x<br/>HTTP client"]
    NetworkStack --> HttpsURLConnection["HttpsURLConnection<br/>Standard library"]
    NetworkStack --> Volley["Volley<br/>HTTP library"]
    
    OkHttp --> CertPinner["CertificatePinner<br/>Pin validation"]
    HttpsURLConnection --> TrustManager["X509TrustManager<br/>Certificate validation"]
    
    CertPinner --> PinCheck["check(hostname, peerCertificates)"]
    TrustManager --> CheckServerTrusted["checkServerTrusted()"]
    
    subgraph "Bypass Methods"
        FridaBypass["Frida Hook<br/>Disable pin checks"]
        XposedBypass["Xposed Module<br/>TrustMeAlready, SSLUnpinning"]
        ProxyBypass["Install CA Certificate<br/>System trust store"]
    end
    
    FridaBypass --> HookOkHttp["Hook CertificatePinner.check()<br/>Return immediately"]
    FridaBypass --> HookTrustManager["Replace TrustManager<br/>Accept all certificates"]
    
    XposedBypass --> SystemHook["Hook all SSL libraries<br/>Universal bypass"]
    
    ProxyBypass --> BurpSuite["Burp Suite<br/>Intercept HTTPS"]
    ProxyBypass --> Charles["Charles Proxy<br/>Monitor traffic"]
    
    App --> NetworkStack
```

**SSL Pinning Implementation Patterns**:

| **Library** | **Pinning Method** | **Hook Target** |
|-------------|-------------------|-----------------|
| OkHttp 3.x | `CertificatePinner.Builder().add()` | `CertificatePinner.check()` |
| Retrofit | OkHttp integration | Same as OkHttp |
| HttpsURLConnection | Custom `TrustManager` | `X509TrustManager.checkServerTrusted()` |
| Native (OpenSSL) | `SSL_CTX_set_verify()` | Native function hooks |

**Frida SSL Pinning Bypass Script**:

```javascript
Java.perform(function() {
    // OkHttp 3.x
    var CertificatePinner = Java.use("okhttp3.CertificatePinner");
    CertificatePinner.check.overload('java.lang.String', 'java.util.List').implementation = function(hostname, peerCertificates) {
        console.log("[+] SSL Pinning bypass for: " + hostname);
        return;  // Do nothing, skip validation
    };
    
    // TrustManager (HttpsURLConnection)
    var X509TrustManager = Java.use("javax.net.ssl.X509TrustManager");
    var SSLContext = Java.use("javax.net.ssl.SSLContext");
    
    // Create custom TrustManager that accepts all certificates
    var TrustManagers = [X509TrustManager.$new()];
    TrustManagers[0].checkServerTrusted.implementation = function(chain, authType) {
        console.log("[+] TrustManager.checkServerTrusted bypassed");
    };
    
    // Replace SSLContext TrustManager
    SSLContext.init.overload('[Ljavax.net.ssl.KeyManager;', '[Ljavax.net.ssl.TrustManager;', 'java.security.SecureRandom').implementation = function(keyManager, trustManager, secureRandom) {
        console.log("[+] SSLContext.init called, replacing TrustManager");
        this.init(keyManager, TrustManagers, secureRandom);
    };
});
```

**Xposed SSL Unpinning Modules**:
- **TrustMeAlready**: Universal SSL pinning bypass for most libraries
- **SSLUnpinning**: Hooks multiple SSL libraries including OkHttp, HttpsURLConnection, WebView

**Sources**: [README.md:62]()

### Day 35: Cryptographic Algorithm Reversal

Applications often implement custom encryption schemes. Reversing these algorithms enables data decryption and protocol understanding.

```mermaid
graph TB
    App["Application Logic"]
    
    CryptoLayer["Cryptography Layer"]
    CryptoLayer --> Symmetric["Symmetric Encryption"]
    CryptoLayer --> Asymmetric["Asymmetric Encryption"]
    CryptoLayer --> Hashing["Hash Functions"]
    
    Symmetric --> AES["AES<br/>Advanced Encryption Standard"]
    Symmetric --> DES["DES/3DES<br/>Data Encryption Standard"]
    Symmetric --> Custom["Custom XOR<br/>Stream ciphers"]
    
    Asymmetric --> RSA["RSA<br/>Public-key cryptography"]
    Asymmetric --> ECC["ECC<br/>Elliptic curve"]
    
    Hashing --> MD5["MD5<br/>Message digest"]
    Hashing --> SHA["SHA-1/SHA-256<br/>Secure hash"]
    Hashing --> HMAC["HMAC<br/>Keyed hash"]
    
    subgraph "Analysis Techniques"
        StaticAnalysis["Static Analysis<br/>Code reading"]
        DynamicAnalysis["Dynamic Analysis<br/>Runtime tracing"]
        AlgorithmID["Algorithm Identification<br/>Constant recognition"]
    end
    
    StaticAnalysis --> FindCipher["Find Cipher.getInstance()<br/>SecretKeySpec constructor"]
    StaticAnalysis --> TraceKeys["Trace key generation<br/>IV initialization"]
    
    DynamicAnalysis --> HookCrypto["Hook Cipher.doFinal()<br/>Log plaintext/ciphertext"]
    DynamicAnalysis --> DumpKeys["Dump SecretKey<br/>getEncoded()"]
    
    AlgorithmID --> MagicConstants["Recognize magic constants<br/>0x67452301 (MD5)"]
    AlgorithmID --> SBoxPatterns["S-box patterns<br/>AES lookup tables"]
    
    App --> CryptoLayer
```

**Common Crypto Implementation Indicators**:

| **Algorithm** | **Java API** | **Constants/Patterns** |
|---------------|--------------|------------------------|
| AES | `Cipher.getInstance("AES/CBC/PKCS5Padding")` | S-box: `0x63, 0x7c, 0x77...` |
| DES | `Cipher.getInstance("DES/ECB/PKCS5Padding")` | Initial permutation table |
| RSA | `Cipher.getInstance("RSA/ECB/PKCS1Padding")` | Public exponent: 65537 (0x10001) |
| MD5 | `MessageDigest.getInstance("MD5")` | Init values: `0x67452301, 0xefcdab89...` |
| SHA-256 | `MessageDigest.getInstance("SHA-256")` | Init values: `0x6a09e667, 0xbb67ae85...` |

**Frida Crypto Interception**:

```javascript
Java.perform(function() {
    // Hook AES encryption
    var Cipher = Java.use("javax.crypto.Cipher");
    
    Cipher.doFinal.overload('[B').implementation = function(input) {
        console.log("[+] Cipher.doFinal called");
        console.log("[+] Algorithm: " + this.getAlgorithm());
        console.log("[+] Input: " + bytesToHex(input));
        
        var result = this.doFinal(input);
        console.log("[+] Output: " + bytesToHex(result));
        
        return result;
    };
    
    // Hook key specification
    var SecretKeySpec = Java.use("javax.crypto.spec.SecretKeySpec");
    SecretKeySpec.$init.overload('[B', 'java.lang.String').implementation = function(key, algorithm) {
        console.log("[+] SecretKeySpec created");
        console.log("[+] Key: " + bytesToHex(key));
        console.log("[+] Algorithm: " + algorithm);
        
        return this.$init(key, algorithm);
    };
});

function bytesToHex(bytes) {
    var hex = "";
    for (var i = 0; i < bytes.length; i++) {
        hex += ("0" + (bytes[i] & 0xFF).toString(16)).slice(-2);
    }
    return hex;
}
```

**Sources**: [README.md:64]()

### Day 36-38: Protocol Analysis and Additional Attacks

**Day 36: WebSocket and API Request Analysis**

Network protocol analysis enables understanding of client-server communication patterns.

| **Protocol** | **Tool** | **Analysis Target** |
|--------------|----------|---------------------|
| HTTP/HTTPS | Burp Suite, Charles | REST API endpoints, request/response format |
| WebSocket | Wireshark, mitmproxy | Real-time bidirectional communication |
| MQTT | MQTT Explorer | IoT device communication |
| Protobuf | protoc decoder | Binary protocol messages |

**Day 37: Application Restriction Bypass**

Common restrictions include update enforcement, feature flags, and time-based limitations.

**Bypass Targets**:
- `isForceUpdate()`: Force application update checks
- `isFeatureEnabled()`: Feature flag controls
- `isExpired()`: Time-based trial limitations
- `isRegionAllowed()`: Geographic restrictions

**Day 38: Game Hacking Fundamentals**

Mobile game hacking focuses on in-app purchase bypass and game state manipulation.

**Common Targets**:
- `buyItem(itemId, price)`: In-app purchase logic
- `getGoldAmount()`: Currency balance queries
- `hasItem(itemId)`: Inventory checks
- `isLevelUnlocked(levelId)`: Content gating

**Sources**: [README.md:65-67]()

---

## Advanced Protection and Evasion (Days 39-41)

### Day 39: Anti-Anti-Debugging Techniques

Applications implement anti-debugging checks to detect reverse engineering attempts. Bypassing these protections is essential for dynamic analysis.

```mermaid
graph TB
    App["Application"]
    
    DebugChecks["Anti-Debug Mechanisms"]
    
    DebugChecks --> JavaChecks["Java-layer Checks"]
    DebugChecks --> NativeChecks["Native-layer Checks"]
    DebugChecks --> TimingChecks["Timing-based Detection"]
    
    JavaChecks --> isDebuggerConnected["Debug.isDebuggerConnected()<br/>android.os.Debug"]
    JavaChecks --> BuildFlags["BuildConfig.DEBUG<br/>Application flags"]
    JavaChecks --> TracerPid["Read /proc/self/status<br/>TracerPid field"]
    
    NativeChecks --> Ptrace["ptrace(PTRACE_TRACEME)<br/>Self-attach"]
    NativeChecks --> ProcStatus["fopen('/proc/self/status')<br/>Parse TracerPid"]
    NativeChecks --> SignalHandlers["signal(SIGTRAP)<br/>Breakpoint detection"]
    
    TimingChecks --> TimeDeltas["gettimeofday()<br/>Measure execution time"]
    TimingChecks --> InstructionCount["Count instructions<br/>Detect single-stepping"]
    
    subgraph "Bypass Strategies"
        HookJava["Frida Hook Java<br/>Return false"]
        HookNative["Frida Hook Native<br/>Intercept ptrace"]
        PatchSmali["Smali Patching<br/>Remove checks"]
        ModifyLinux["Modify /proc<br/>Hide TracerPid"]
    end
    
    HookJava --> isDebuggerConnected
    HookNative --> Ptrace
    PatchSmali --> BuildFlags
    ModifyLinux --> TracerPid
```

**Anti-Debug Detection Methods**:

| **Layer** | **Detection Method** | **Implementation** | **Bypass** |
|-----------|---------------------|-------------------|-----------|
| Java | `Debug.isDebuggerConnected()` | Checks if debugger attached | Hook and return `false` |
| Java | `ApplicationInfo.FLAG_DEBUGGABLE` | Check manifest flag | Patch manifest or hook |
| Native | `ptrace(PTRACE_TRACEME, 0)` | Self-attach prevents debugging | Hook `ptrace` return 0 |
| Native | `/proc/self/status` TracerPid | Read current tracer PID | Hook `fopen`/`fgets` |
| Native | `SIGTRAP` signal | Detect breakpoints | Hook `signal()` |
| Timing | `gettimeofday()` comparison | Detect slow execution | Hook time functions |

**Frida Anti-Debug Bypass**:

```javascript
Java.perform(function() {
    // Bypass Debug.isDebuggerConnected()
    var Debug = Java.use("android.os.Debug");
    Debug.isDebuggerConnected.implementation = function() {
        console.log("[+] Debug.isDebuggerConnected bypassed");
        return false;
    };
});

// Bypass native ptrace
Interceptor.attach(Module.findExportByName("libc.so", "ptrace"), {
    onEnter: function(args) {
        if (args[0].toInt32() === 0) {  // PTRACE_TRACEME
            console.log("[+] ptrace(PTRACE_TRACEME) detected, bypassing");
            args[0] = ptr(-1);  // Invalid request
        }
    }
});

// Bypass /proc/self/status read
Interceptor.attach(Module.findExportByName("libc.so", "fopen"), {
    onEnter: function(args) {
        var path = Memory.readCString(args[0]);
        if (path.indexOf("/proc/") !== -1 && path.indexOf("status") !== -1) {
            console.log("[+] fopen(" + path + ") intercepted");
            this.spoofed = true;
        }
    },
    onLeave: function(retval) {
        if (this.spoofed) {
            // Could replace with fake file handle
        }
    }
});
```

**Sources**: [README.md:68]()

### Day 40-41: Android Hardening and Unpacking (脱壳)

Application hardening (加固) encrypts DEX files and applies obfuscation to prevent reverse engineering. Unpacking (脱壳) reverses this protection.

```mermaid
graph TB
    OriginalAPK["Original APK<br/>classes.dex visible"]
    
    Hardening["Hardening Process<br/>360加固, 腾讯加固, 梆梆加固"]
    
    Hardening --> Encrypt["DEX Encryption<br/>Encrypt classes.dex"]
    Hardening --> Obfuscate["Code Obfuscation<br/>Rename classes/methods"]
    Hardening --> AntiDebug["Anti-Debug<br/>Inject detection code"]
    Hardening --> AntiHook["Anti-Hook<br/>Detect Frida/Xposed"]
    
    Encrypt --> Stub["Stub Application<br/>Decryption loader"]
    
    HardenedAPK["Hardened APK<br/>classes.dex encrypted"]
    
    HardenedAPK --> RuntimeLoad["Runtime Loading"]
    RuntimeLoad --> StubExec["Stub executes<br/>Application.onCreate()"]
    StubExec --> DecryptDEX["Decrypt DEX<br/>In memory"]
    DecryptDEX --> LoadClass["DexClassLoader<br/>Load decrypted DEX"]
    LoadClass --> OriginalCode["Original application<br/>execution"]
    
    subgraph "Unpacking Methods"
        MemoryDump["Memory Dump<br/>Extract from runtime"]
        FridaDump["Frida DumpDex<br/>Automated extraction"]
        ManualUnpack["Manual Analysis<br/>Hook loader"]
    end
    
    MemoryDump --> DumpTiming["Find DEX load point<br/>dump from /proc/pid/mem"]
    FridaDump --> AutoDump["Hook DexFile constructor<br/>Save to file"]
    ManualUnpack --> LoaderHook["Hook ClassLoader<br/>Trace DEX loading"]
    
    DecryptDEX -.dumped by.-> MemoryDump
    DecryptDEX -.dumped by.-> FridaDump
    LoadClass -.hooked by.-> ManualUnpack
    
    OriginalAPK --> Hardening --> HardenedAPK
```

**Common Hardening Solutions**:

| **Vendor** | **Protection Features** | **Difficulty** |
|------------|------------------------|----------------|
| 360 加固 | DEX encryption, anti-debugging, emulator detection | Medium |
| 腾讯加固 (Tencent) | Multi-DEX encryption, SO encryption, virtualization | High |
| 梆梆加固 (Bangcle) | VMP virtualization, code flattening, anti-hooking | Very High |
| 爱加密 (iJiami) | DEX encryption, resource encryption, anti-tampering | Medium |

**Frida-based Unpacking Approach**:

The `Frida-DEXDump` tool automates DEX extraction from memory.

```javascript
// Hook DexFile constructor to dump DEX
Java.perform(function() {
    var DexFile = Java.use("dalvik.system.DexFile");
    
    // Hook DexFile constructor
    DexFile.$init.overload('java.io.File').implementation = function(file) {
        console.log("[+] DexFile constructor called");
        console.log("[+] File: " + file.getAbsolutePath());
        
        var result = this.$init(file);
        
        // Dump DEX from memory
        var mCookie = this.mCookie.value;
        var dex_size = 0; // Determine from DexFile structure
        
        // Save to file
        var buffer = Memory.readByteArray(ptr(mCookie), dex_size);
        var outFile = new File("/sdcard/dumped_" + Date.now() + ".dex");
        // Write buffer to file
        
        return result;
    };
    
    // Hook ClassLoader.loadClass to identify loaded classes
    var BaseDexClassLoader = Java.use("dalvik.system.BaseDexClassLoader");
    BaseDexClassLoader.loadClass.overload('java.lang.String').implementation = function(className) {
        console.log("[+] Loading class: " + className);
        return this.loadClass(className);
    };
});
```

**Memory Dump Approach**:

```bash
# 1. Find target process
adb shell ps | grep com.example.app

# 2. Locate DEX in memory
adb shell cat /proc/[PID]/maps | grep dex

# 3. Dump memory region
adb shell su -c "dd if=/proc/[PID]/mem of=/sdcard/dumped.dex bs=1 skip=[START_ADDR] count=[SIZE]"

# 4. Pull DEX file
adb pull /sdcard/dumped.dex
```

**DEX Verification**:

```bash
# Verify DEX file header
hexdump -C dumped.dex | head
# Should start with: 64 65 78 0a (dex\n)

# Decompile with jadx
jadx dumped.dex -d output/
```

**Sources**: [README.md:69-70]()

---

## Tool Workflow Integration

This diagram shows how the Stage 2 tools interact in a typical reverse engineering workflow.

```mermaid
graph TB
    APK["Target APK<br/>application.apk"]
    
    subgraph "Static Analysis Phase"
        Jadx["jadx<br/>Java decompiler"]
        Apktool["apktool<br/>Resource decoder"]
        Baksmali["baksmali<br/>DEX disassembler"]
        
        APK --> Jadx --> JavaCode["Java Source<br/>.java files"]
        APK --> Apktool --> DecodedAPK["Decoded APK<br/>smali/, res/, AndroidManifest.xml"]
        DecodedAPK --> Baksmali --> SmaliCode["Smali Assembly<br/>.smali files"]
        
        JavaCode --> Analysis1["Code Analysis<br/>Identify logic"]
        SmaliCode --> Analysis2["Instruction Analysis<br/>Find hooks points"]
    end
    
    subgraph "Modification Phase"
        SmaliCode --> SmaliEdit["Manual Edit<br/>Modify .smali"]
        SmaliEdit --> ApktoolBuild["apktool b<br/>Rebuild APK"]
        ApktoolBuild --> Zipalign["zipalign<br/>Optimize APK"]
        Zipalign --> Apksigner["apksigner<br/>Sign APK"]
        Apksigner --> ModifiedAPK["Modified APK<br/>application-signed.apk"]
    end
    
    subgraph "Dynamic Analysis Phase"
        Device["Android Device<br/>Rooted"]
        
        FridaServer["frida-server<br/>Runtime instrumentation"]
        XposedFramework["Xposed Framework<br/>System hooks"]
        
        Device --> FridaServer
        Device --> XposedFramework
        
        FridaClient["Frida Client<br/>Python/JS scripts"]
        XposedModule["Xposed Module<br/>Custom APK"]
        
        FridaClient --> FridaServer
        XposedModule --> XposedFramework
        
        FridaScript["Hook Script<br/>hook.js"]
        FridaScript --> JavaHook["Java.use()<br/>Hook Java methods"]
        FridaScript --> NativeHook["Interceptor.attach()<br/>Hook native functions"]
        
        FridaClient --> FridaScript
    end
    
    subgraph "Network Analysis Phase"
        BurpSuite["Burp Suite<br/>HTTP proxy"]
        Device --> BurpSuite
        BurpSuite --> Traffic["Captured Traffic<br/>Requests/responses"]
        Traffic --> APIAnalysis["API Analysis<br/>Protocol understanding"]
    end
    
    subgraph "Debugging Phase"
        ADB["adb logcat<br/>Log monitoring"]
        IDA["IDA Pro<br/>Native debugging"]
        
        Device --> ADB --> Logs["Application Logs<br/>Behavior observation"]
        Device --> IDA --> NativeDebug["Native Debugging<br/>Breakpoints, step execution"]
    end
    
    Analysis1 --> SmaliEdit
    Analysis2 --> SmaliEdit
    Analysis1 --> FridaScript
    Analysis2 --> FridaScript
    
    ModifiedAPK --> Device
    
    JavaHook --> RuntimeData["Runtime Data<br/>Method calls, return values"]
    NativeHook --> RuntimeData
    APIAnalysis --> CryptoKeys["Crypto Keys<br/>Encryption parameters"]
    
    RuntimeData --> Report["Analysis Report<br/>Vulnerabilities, bypasses"]
    CryptoKeys --> Report
```

**Typical Workflow Sequence**:

1. **Initial Reconnaissance** (Day 21-23)
   - Extract APK with `adb pull`
   - Decompile with `jadx` to read Java source
   - Decode with `apktool` to access Smali and resources
   - Analyze `AndroidManifest.xml` for permissions and components

2. **Static Analysis** (Day 24-26)
   - Read Java code to understand application logic
   - Identify protection mechanisms (root detection, SSL pinning)
   - Locate target methods for modification
   - Edit Smali files to bypass restrictions
   - Rebuild, align, and sign modified APK

3. **Dynamic Analysis** (Day 27-31)
   - Install APK on rooted device
   - Monitor behavior with `adb logcat`
   - Inject Frida scripts to hook Java methods
   - Hook native functions with `Interceptor.attach()`
   - Use Xposed modules for persistent hooks

4. **Network Analysis** (Day 33, 36)
   - Configure Burp Suite proxy
   - Bypass SSL pinning with Frida
   - Capture API requests/responses
   - Analyze protocol structure and encryption

5. **Advanced Techniques** (Day 35, 39-41)
   - Reverse cryptographic algorithms
   - Bypass anti-debugging protections
   - Unpack hardened APKs
   - Dump DEX from memory

**Sources**: [README.md:45-71]()

---

## Knowledge Dependencies and Learning Path

Understanding the dependency relationships between Stage 2 topics is critical for effective learning progression.

```mermaid
graph TB
    subgraph "Prerequisites from Stage 1"
        S1_Assembly["Assembly Language<br/>Day 5-8"]
        S1_ARM["ARM Instructions<br/>Day 6-9"]
        S1_Runtime["Android Runtime<br/>Day 10-14"]
        S1_Tools["Reverse Tools<br/>Day 16-18"]
    end
    
    subgraph "Core Static Analysis (Week 1)"
        Day21["Day 21: APK Structure<br/>AndroidManifest.xml, resources, DEX"]
        Day22["Day 22: Decompilation<br/>jadx, apktool, baksmali"]
        Day23["Day 23: DEX Format<br/>File structure, bytecode"]
        Day24["Day 24-25: Smali<br/>Language syntax, instructions"]
        Day26["Day 26: Repackaging<br/>apktool build, signing"]
    end
    
    subgraph "Dynamic Analysis Fundamentals (Week 2)"
        Day27["Day 27: Debugging Intro<br/>logcat monitoring"]
        Day28["Day 28-29: Frida Java<br/>Hook Java methods"]
        Day30["Day 30: JNI Analysis<br/>Native method reversal"]
        Day31["Day 31: Xposed<br/>System-level hooks"]
    end
    
    subgraph "Practical Attacks (Week 3-4)"
        Day32["Day 32: VIP Bypass<br/>isVip() hook"]
        Day33["Day 33: SSL Pinning<br/>Certificate bypass"]
        Day35["Day 35: Crypto Reversal<br/>AES/RSA analysis"]
        Day36["Day 36: Protocol Analysis<br/>WebSocket, API"]
        Day37["Day 37: Restriction Bypass<br/>isForceUpdate()"]
        Day38["Day 38: Game Hacking<br/>buyItem() hook"]
    end
    
    subgraph "Protection Evasion (Week 5)"
        Day39["Day 39: Anti-Anti-Debug<br/>ptrace bypass"]
        Day40["Day 40-41: Unpacking<br/>Memory dump, DEX extraction"]
    end
    
    S1_Assembly --> Day23
    S1_ARM --> Day30
    S1_Runtime --> Day21
    S1_Tools --> Day22
    
    Day21 --> Day22
    Day22 --> Day23
    Day23 --> Day24
    Day24 --> Day26
    
    Day22 --> Day27
    Day27 --> Day28
    Day28 --> Day30
    Day28 --> Day31
    
    Day24 --> Day32
    Day28 --> Day32
    Day28 --> Day33
    Day28 --> Day35
    Day28 --> Day36
    Day32 --> Day37
    Day32 --> Day38
    
    Day28 --> Day39
    Day39 --> Day40
    
    Day32 -.applies to.-> Level01["Crackme Level 01<br/>Root/Debug detection"]
    Day30 -.applies to.-> Level02["Crackme Level 02<br/>Native code analysis"]
    Day40 -.applies to.-> Level03["Crackme Level 03<br/>Obfuscation & packing"]
```

**Critical Learning Paths**:

| **Path** | **Sequence** | **Rationale** |
|----------|-------------|---------------|
| **Smali Manipulation** | Day 21 → 22 → 23 → 24 → 26 | Must understand APK/DEX structure before Smali modification |
| **Frida Mastery** | Day 27 → 28 → 29 → 32/33/35 | Debugging fundamentals required before complex hooking |
| **Native Reversal** | Stage 1 ARM → Day 30 → Day 39 | ARM assembly knowledge prerequisite for JNI analysis |
| **Protection Bypass** | Day 28 + Day 24 → Day 32-38 | Requires both Smali and Frida skills |
| **Advanced Evasion** | Day 28 → Day 39 → Day 40 | Dynamic analysis enables unpacking |

**Branching Points**:

- **Day 28** (Frida): Enables multiple attack paths (Days 32, 33, 35, 36, 39)
- **Day 24** (Smali): Required for static modification (Days 26, 32)
- **Day 30** (JNI): Opens native layer analysis (Days 39, 40)

**Sources**: [README.md:45-71]()

---

## Integration with Crackme Challenges

Stage 2 skills directly map to Crackme challenge solutions:

| **Crackme Level** | **Applicable Days** | **Required Techniques** |
|-------------------|---------------------|-------------------------|
| [Level 01](#3.1) | Days 24-25, 28-29, 31, 32 | Smali patching, Frida Java hooks, Xposed modules for root/debug detection |
| [Level 02](#3.2) | Days 28-30, 39 | Frida native hooks, JNI analysis, IDA Pro disassembly |
| [Level 03](#3.3) | Days 28, 34, 40-41 | Code obfuscation analysis, memory dumping, DEX unpacking |

**Recommended Practice Timeline**:
- Complete Days 21-31 → Attempt Level 01
- Complete Days 30, 39 → Attempt Level 02
- Complete Days 40-41 → Attempt Level 03

**Sources**: [README.md:90-98]()

---

## Stage 2 Completion Checklist

By the end of Day 50, students should demonstrate proficiency in:

**Static Analysis**:
- [ ] Decompile APK with `jadx` and read Java source
- [ ] Decode APK with `apktool` to access Smali and resources
- [ ] Read and understand Smali instruction syntax
- [ ] Modify Smali code to change application behavior
- [ ] Rebuild, align, and sign modified APKs
- [ ] Analyze DEX file structure with hex editor

**Dynamic Analysis**:
- [ ] Monitor application logs with `adb logcat`
- [ ] Write Frida scripts to hook Java methods
- [ ] Hook native functions with `Interceptor.attach()`
- [ ] Create Xposed modules for persistent hooks
- [ ] Analyze JNI implementations in `.so` libraries

**Practical Attacks**:
- [ ] Bypass VIP restrictions by modifying membership checks
- [ ] Defeat SSL certificate pinning for API traffic capture
- [ ] Reverse AES/RSA encryption implementations
- [ ] Analyze WebSocket and REST API protocols
- [ ] Hook in-app purchase validation logic

**Protection Evasion**:
- [ ] Bypass `Debug.isDebuggerConnected()` checks
- [ ] Defeat `ptrace(PTRACE_TRACEME)` anti-debugging
- [ ] Unpack hardened APKs using memory dumping
- [ ] Extract encrypted DEX files from runtime

**Tool Proficiency**:
- [ ] jadx, apktool, baksmali (static analysis)
- [ ] Frida client and script development (dynamic analysis)
- [ ] Burp Suite, Charles (network analysis)
- [ ] IDA Pro, Ghidra (native analysis)

**Sources**: [README.md:45-71]()

---

# Page: Stage 3: Advanced Reverse & CTF Challenges (Day 51-100)

# Stage 3: Advanced Reverse & CTF Challenges (Day 51-100)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Stage 3 represents the culmination of the AndroidReverse101 curriculum, covering Days 51-100 and focusing on advanced reverse engineering techniques, Android application hardening/dehardening, protocol analysis, and vulnerability discovery. This stage synthesizes all knowledge from previous stages to tackle real-world security challenges including CTF competitions, 0-day vulnerability research, and complete application reverse engineering.

For foundational concepts and tools, see [Stage 1: Computer Foundations & Reverse Concepts](#2.1). For APK reverse engineering basics, see [Stage 2: APK Reverse Engineering Basics](#2.2). For practical application of Stage 3 skills, see [Level 03: UnCrackable-Level3](#3.3) and [Level 04: r2pay Payment App](#3.4).

**Sources:** [README.md:74-87]()

---

## Stage Overview

Stage 3 builds upon the dehardening techniques introduced at the end of Stage 2 (Days 40-41) and extends them to comprehensive security analysis, competition-level CTF challenges, and professional vulnerability research. Unlike the previous stages which follow daily module structures, Stage 3 focuses on milestone achievements at Days 60, 70, and 100, with intermediate days dedicated to mastering advanced techniques through self-directed learning and practical challenges.

### Prerequisites

Students entering Stage 3 must have completed:

| **Prerequisite Skill** | **Source Stage** | **Key Topics** |
|------------------------|------------------|----------------|
| DEX manipulation and Smali modification | Stage 2 (Days 24-26) | `apktool`, `baksmali`, APK repackaging |
| Dynamic instrumentation with Frida | Stage 2 (Days 28-29) | Java/Native hooking, runtime modification |
| Xposed framework usage | Stage 2 (Day 31) | System-level hooks, method interception |
| SSL pinning bypass | Stage 2 (Day 33) | Certificate validation bypass, HTTPS interception |
| Cryptographic algorithm analysis | Stage 2 (Day 35) | MD5, AES, RSA reverse engineering |
| Anti-debugging techniques | Stage 2 (Day 39) | `ptrace()` detection, debugger evasion |
| Basic hardening/unpacking | Stage 2 (Days 40-41) | DEX unpacking, shell analysis |

**Sources:** [README.md:45-71]()

---

## Learning Progression Architecture

```mermaid
graph TB
    subgraph "Stage 2 Foundation (Days 40-41)"
        S2D40["Day 40: Android 加固原理<br/>360/腾讯加固机制"]
        S2D41["Day 41: 解密加固 APK<br/>Frida DumpDex"]
    end
    
    subgraph "Stage 3 Advanced Techniques (Days 51-59)"
        S3D51["Days 51-55: Advanced Unpacking<br/>Multi-layer shell analysis<br/>Memory dumping techniques"]
        S3D56["Days 56-59: Protocol Reverse<br/>WebSocket analysis<br/>Custom protocol dissection"]
    end
    
    subgraph "Stage 3 CTF Mastery (Days 60-69)"
        S3D60["Day 60: 深入分析 CTF 逆向挑战<br/>Competition-level APK analysis<br/>Complex obfuscation bypass"]
        S3D61["Days 61-65: Advanced Frida<br/>Multi-process hooking<br/>Kernel-level analysis"]
        S3D66["Days 66-69: Exploit Development<br/>Memory corruption<br/>Native code exploitation"]
    end
    
    subgraph "Stage 3 Vulnerability Research (Days 70-99)"
        S3D70["Day 70: 逆向挖掘 0Day 漏洞<br/>Real-world app analysis<br/>Security flaw identification"]
        S3D71["Days 71-80: Fuzzing & Testing<br/>Dynamic testing frameworks<br/>Vulnerability validation"]
        S3D81["Days 81-90: Report Writing<br/>CVE documentation<br/>Responsible disclosure"]
        S3D91["Days 91-99: Bug Bounty Prep<br/>Platform-specific techniques<br/>Reproduction scripts"]
    end
    
    subgraph "Stage 3 Ultimate Challenge (Day 100)"
        S3D100["Day 100: 终极挑战<br/>逆向一个完整 APP<br/>Complete protocol restoration<br/>Crypto algorithm extraction<br/>VIP mechanism bypass"]
    end
    
    S2D40 --> S2D41
    S2D41 --> S3D51
    S3D51 --> S3D56
    S3D56 --> S3D60
    S3D60 --> S3D61
    S3D61 --> S3D66
    S3D66 --> S3D70
    S3D70 --> S3D71
    S3D71 --> S3D81
    S3D81 --> S3D91
    S3D91 --> S3D100
    
    S3D60 -.applies to.-> L3["Level 03: UnCrackable-Level3<br/>⭐⭐⭐"]
    S3D70 -.applies to.-> L4["Level 04: r2pay v0.9/v1.0<br/>⭐⭐⭐⭐"]
    S3D100 -.validates.-> L4
```

**Diagram: Stage 3 Learning Progression and Challenge Integration**

This diagram shows the progression from Stage 2's basic hardening concepts through Stage 3's advanced topics. Days 51-59 focus on advanced unpacking and protocol analysis, Days 60-69 on CTF-level challenges, Days 70-99 on professional vulnerability research, culminating in Day 100's comprehensive challenge. The dotted lines indicate where specific milestones map to Crackme challenges.

**Sources:** [README.md:74-81](), [README.md:94-98]()

---

## Core Competencies and Milestone Days

### Day 60: Deep CTF Reverse Engineering Analysis

Day 60 represents the first major milestone in Stage 3, focusing on competition-level Android reverse engineering challenges similar to those encountered in CTF competitions worldwide.

#### Learning Objectives

| **Competency** | **Description** | **Tools Required** |
|----------------|-----------------|-------------------|
| Multi-layer obfuscation bypass | Analyze ProGuard/R8/DexGuard protected applications | `jadx`, `JEB Decompiler`, custom scripts |
| Dynamic DEX loading analysis | Understand and extract dynamically loaded classes | Frida `Java.use()`, memory dumping |
| Anti-tampering circumvention | Bypass signature verification and integrity checks | `apktool`, Xposed, signature spoofing |
| Time-based challenge solving | Efficiently analyze complex APKs under time constraints | Automated Frida scripts, IDA Pro |

#### Technical Deep Dive: CTF APK Analysis Workflow

```mermaid
graph LR
    APK["CTF Challenge APK<br/>classes.dex + obfuscation"]
    
    APK --> Static["Static Analysis Phase"]
    APK --> Dynamic["Dynamic Analysis Phase"]
    
    Static --> S1["jadx decompilation<br/>Identify entry points"]
    Static --> S2["DEX structure analysis<br/>String encryption detection"]
    Static --> S3["Native library scan<br/>JNI method enumeration"]
    
    Dynamic --> D1["Frida hook setup<br/>Monitor class loading"]
    Dynamic --> D2["Memory dump analysis<br/>Extract hidden DEX"]
    Dynamic --> D3["Network traffic capture<br/>API endpoint discovery"]
    
    S1 --> Analysis["Comprehensive Analysis"]
    S2 --> Analysis
    S3 --> Analysis
    D1 --> Analysis
    D2 --> Analysis
    D3 --> Analysis
    
    Analysis --> Bypass["Bypass Strategy"]
    Bypass --> B1["Smali patching<br/>Remove anti-debug"]
    Bypass --> B2["Frida hook scripts<br/>Modify crypto checks"]
    Bypass --> B3["Memory manipulation<br/>Change validation logic"]
    
    B1 --> Flag["Extract Flag/Secret"]
    B2 --> Flag
    B3 --> Flag
```

**Diagram: CTF Challenge Analysis Workflow**

This workflow demonstrates the systematic approach to analyzing competition-level CTF challenges, combining static analysis (decompilation, structure analysis) with dynamic analysis (hooking, memory dumping) to develop bypass strategies.

**Sources:** [README.md:79]()

---

### Day 70: 0-Day Vulnerability Discovery

Day 70 transitions from competitive challenges to professional vulnerability research, teaching students how to identify, validate, and responsibly disclose security flaws in real-world Android applications.

#### Vulnerability Research Methodology

```mermaid
graph TB
    Target["Target Application<br/>Real-world APK"]
    
    Target --> Recon["Reconnaissance Phase"]
    Recon --> R1["APK structure analysis<br/>Identify attack surface"]
    Recon --> R2["Permission analysis<br/>AndroidManifest.xml"]
    Recon --> R3["Network endpoints<br/>API discovery"]
    
    R1 --> Surface["Attack Surface Map"]
    R2 --> Surface
    R3 --> Surface
    
    Surface --> Testing["Vulnerability Testing"]
    Testing --> T1["Input validation flaws<br/>SQL injection, XSS"]
    Testing --> T2["Authentication bypass<br/>JWT/token manipulation"]
    Testing --> T3["Cryptographic weaknesses<br/>Weak algorithms"]
    Testing --> T4["Native code bugs<br/>Buffer overflow, UAF"]
    
    T1 --> Validate["Validation & PoC"]
    T2 --> Validate
    T3 --> Validate
    T4 --> Validate
    
    Validate --> V1["Reproduce vulnerability<br/>Create test cases"]
    Validate --> V2["Assess impact<br/>CVSS scoring"]
    Validate --> V3["Write PoC script<br/>Demonstrate exploit"]
    
    V1 --> Disclosure["Responsible Disclosure"]
    V2 --> Disclosure
    V3 --> Disclosure
    
    Disclosure --> D1["Vendor notification<br/>90-day timeline"]
    Disclosure --> D2["CVE assignment<br/>Public database"]
    Disclosure --> D3["Bug bounty submission<br/>HackerOne/Bugcrowd"]
```

**Diagram: 0-Day Vulnerability Discovery and Disclosure Process**

This diagram outlines the professional vulnerability research lifecycle, from initial reconnaissance through attack surface mapping, testing, validation, and responsible disclosure. It emphasizes the structured approach required for legitimate security research.

**Sources:** [README.md:80]()

---

### Day 100: Ultimate Challenge - Complete Application Reversal

Day 100 represents the culmination of the entire curriculum, requiring students to perform a comprehensive reverse engineering analysis of a complex, real-world Android application.

#### Challenge Scope and Requirements

The Day 100 challenge encompasses all skills developed throughout the 100-day curriculum:

| **Analysis Component** | **Required Skills** | **Expected Deliverables** |
|------------------------|---------------------|---------------------------|
| Protocol restoration | Network traffic analysis, crypto reversal | Complete API documentation with request/response formats |
| Encryption algorithm extraction | DEX/native code analysis, algorithm identification | Reimplemented encryption functions in Python/Java |
| VIP mechanism bypass | Hook development, control flow analysis | Working bypass script (Frida/Xposed) |
| Anti-debugging circumvention | Anti-anti-debugging techniques | Debuggable APK or runtime bypass |
| Data extraction | Storage analysis, database reversal | Extracted user data, configuration files |
| Complete documentation | Technical writing | Comprehensive reverse engineering report |

**Sources:** [README.md:81]()

---

## Advanced Technique Integration

### Multi-Layer Hardening Analysis

Stage 3 extends the basic unpacking techniques from Day 41 to analyze sophisticated multi-layer hardening schemes employed by commercial protectors (360 加固, 腾讯加固, 梆梆加固, 爱加密).

```mermaid
graph TB
    Original["Original APK<br/>classes.dex"]
    
    Original --> Layer1["Layer 1: DEX Encryption<br/>classes.dex encrypted"]
    Layer1 --> L1Tech["Techniques:<br/>AES/RC4 encryption<br/>Custom DEX loader"]
    
    Layer1 --> Layer2["Layer 2: Native Protection<br/>Decryption in .so"]
    Layer2 --> L2Tech["Techniques:<br/>JNI implementation<br/>SO encryption"]
    
    Layer2 --> Layer3["Layer 3: Anti-Analysis<br/>Detection mechanisms"]
    Layer3 --> L3Tech["Techniques:<br/>Emulator detection<br/>Debugger detection<br/>Memory tampering checks"]
    
    Layer3 --> Layer4["Layer 4: Code Virtualization<br/>VM-based protection"]
    Layer4 --> L4Tech["Techniques:<br/>Custom VM interpreter<br/>Bytecode obfuscation"]
    
    subgraph "Unpacking Strategy"
        U1["Memory Dumping<br/>Runtime DEX extraction"]
        U2["Frida Tracing<br/>Hook decryption functions"]
        U3["DEX Repair<br/>Fix damaged headers"]
        U4["Deobfuscation<br/>Restore readable code"]
    end
    
    L1Tech -.bypass with.-> U1
    L2Tech -.bypass with.-> U2
    L3Tech -.bypass with.-> U2
    L4Tech -.bypass with.-> U4
```

**Diagram: Multi-Layer Hardening Protection and Bypass Strategies**

This diagram illustrates the nested protection layers in commercially hardened APKs and the corresponding bypass strategies. Each layer requires progressively more sophisticated techniques to analyze and defeat.

**Sources:** [README.md:69-70]()

---

## Integration with Crackme Challenge Series

Stage 3 skills directly apply to the advanced Crackme challenges in the repository.

### Level 03: UnCrackable-Level3 Mapping

```mermaid
graph LR
    S3Skills["Stage 3 Skills"]
    
    S3Skills --> S3S1["Multi-layer obfuscation<br/>Days 51-59"]
    S3Skills --> S3S2["Dynamic DEX loading<br/>Days 60-65"]
    S3Skills --> S3S3["Advanced Frida techniques<br/>Days 61-69"]
    
    L3["Level 03:<br/>UnCrackable-Level3.apk"]
    
    L3 --> L3C1["Code Obfuscation<br/>ProGuard/R8 protection"]
    L3 --> L3C2["Anti-Tampering<br/>Signature verification"]
    L3 --> L3C3["Dynamic Loading<br/>Hidden DEX classes"]
    
    S3S1 -.solves.-> L3C1
    S3S2 -.solves.-> L3C3
    S3S3 -.solves.-> L3C2
```

**Diagram: Stage 3 Skills to Level 03 Challenge Mapping**

**Sources:** [README.md:97]()

### Level 04: r2pay Payment App Analysis

The Level 04 challenge represents the pinnacle of the Crackme series, requiring comprehensive Stage 3 mastery:

```mermaid
graph TB
    L4["Level 04: r2pay-v0.9.apk & r2pay-v1.0.apk<br/>⭐⭐⭐⭐"]
    
    L4 --> C1["Payment Logic Security"]
    L4 --> C2["API Communication"]
    L4 --> C3["Version Differences"]
    
    C1 --> C1A["Transaction validation<br/>Amount manipulation"]
    C1 --> C1B["Balance verification<br/>Server-side checks"]
    
    C2 --> C2A["Protocol analysis<br/>Custom API format"]
    C2 --> C2B["Cryptographic signing<br/>Request authentication"]
    
    C3 --> C3A["Binary diffing<br/>v0.9 vs v1.0"]
    C3 --> C3B["Security improvements<br/>Patch analysis"]
    
    subgraph "Required Stage 3 Skills"
        SK1["Protocol Reversal<br/>Days 56-59"]
        SK2["Crypto Analysis<br/>Days 60-70"]
        SK3["Binary Comparison<br/>Days 71-80"]
        SK4["Complete Analysis<br/>Day 100"]
    end
    
    C1A -.requires.-> SK2
    C2A -.requires.-> SK1
    C2B -.requires.-> SK2
    C3A -.requires.-> SK3
    
    SK1 --> SK4
    SK2 --> SK4
    SK3 --> SK4
```

**Diagram: Level 04 r2pay Challenge Structure and Skill Requirements**

The r2pay challenge synthesizes all advanced techniques: protocol analysis to understand API communication, cryptographic reversal to break signing mechanisms, binary diffing to identify security patches, and comprehensive analysis skills to document the complete payment flow.

**Sources:** [README.md:98]()

---

## Professional Application Pathways

Stage 3 prepares students for professional security research careers through direct mapping to real-world platforms and competitions.

### CTF Competition Preparation

```mermaid
graph TB
    S3["Stage 3 Completion"]
    
    S3 --> CTFPrep["CTF Competition Readiness"]
    
    CTFPrep --> Platform1["CTFTime.org<br/>International competitions"]
    CTFPrep --> Platform2["Hacker101 CTF<br/>Web application security"]
    CTFPrep --> Platform3["PicoCTF<br/>Educational challenges"]
    CTFPrep --> Platform4["HackTheBox<br/>Penetration testing labs"]
    
    Platform1 --> Skills1["Mobile reverse engineering<br/>Android-specific tracks"]
    Platform2 --> Skills2["API security<br/>Web/mobile integration"]
    Platform3 --> Skills3["Beginner to advanced<br/>Skill progression"]
    Platform4 --> Skills4["Real-world scenarios<br/>Professional simulation"]
    
    subgraph "Competition Types"
        CT1["Jeopardy Style<br/>Individual challenges"]
        CT2["Attack-Defense<br/>Live exploitation"]
        CT3["King of the Hill<br/>Competitive scoring"]
    end
    
    Skills1 --> CT1
    Skills2 --> CT2
    Skills4 --> CT3
```

**Diagram: CTF Platform Integration and Competition Types**

**Sources:** [README.md:146-156]()

### Bug Bounty Program Integration

```mermaid
graph LR
    VulnDiscovery["Vulnerability Discovery<br/>Day 70 Skills"]
    
    VulnDiscovery --> Platforms["Bug Bounty Platforms"]
    
    Platforms --> HackerOne["HackerOne<br/>Major tech companies"]
    Platforms --> Bugcrowd["Bugcrowd<br/>Enterprise programs"]
    Platforms --> Synack["Synack<br/>Vetted researchers"]
    
    HackerOne --> H1Process["1. Target selection<br/>2. Scope analysis<br/>3. Vulnerability testing<br/>4. Report submission"]
    Bugcrowd --> BCProcess["1. Program enrollment<br/>2. Recon phase<br/>3. Exploit development<br/>4. Reward payout"]
    Synack --> SYProcess["1. Application process<br/>2. Mission assignments<br/>3. Professional testing<br/>4. Guaranteed bounties"]
    
    subgraph "Submission Requirements"
        SR1["Detailed write-up<br/>Impact assessment"]
        SR2["Proof of Concept<br/>Reproduction steps"]
        SR3["Video demonstration<br/>Visual evidence"]
        SR4["Remediation advice<br/>Fix recommendations"]
    end
    
    H1Process --> SR1
    BCProcess --> SR2
    SYProcess --> SR3
```

**Diagram: Bug Bounty Platform Workflow and Requirements**

Students completing Day 70 (0-Day vulnerability discovery) and Day 100 (complete app analysis) are prepared to submit professional-grade vulnerability reports to bug bounty platforms. The diagram shows the typical workflow for each major platform.

**Sources:** [README.md:168-176]()

---

## Advanced Toolchain Mastery

Stage 3 requires mastery of advanced tool combinations and custom script development.

### Advanced Frida Scripting Architecture

```mermaid
graph TB
    FridaScript["Advanced Frida Script"]
    
    FridaScript --> Module1["Java Layer Hooks<br/>Java.use() API"]
    FridaScript --> Module2["Native Layer Hooks<br/>Interceptor.attach()"]
    FridaScript --> Module3["Memory Operations<br/>Memory.read/write()"]
    
    Module1 --> M1A["Multi-class hooking<br/>Dynamic class loading"]
    Module1 --> M1B["Return value manipulation<br/>Argument modification"]
    
    Module2 --> M2A["Function interception<br/>ARM/ARM64 instructions"]
    Module2 --> M2B["Register manipulation<br/>Context modification"]
    
    Module3 --> M3A["DEX memory dumping<br/>Runtime extraction"]
    Module3 --> M3B["Data structure parsing<br/>Memory forensics"]
    
    subgraph "Script Examples"
        EX1["anti_debug_bypass.js<br/>Defeat ptrace detection"]
        EX2["ssl_pinning_bypass.js<br/>Trust all certificates"]
        EX3["crypto_tracer.js<br/>Log encryption calls"]
        EX4["memory_dumper.js<br/>Extract hidden DEX"]
    end
    
    M1A -.implements.-> EX1
    M1B -.implements.-> EX2
    M2A -.implements.-> EX3
    M3A -.implements.-> EX4
```

**Diagram: Advanced Frida Architecture and Script Types**

Stage 3 students develop sophisticated Frida scripts that combine Java and native layer hooks with memory operations to solve complex challenges. The diagram shows the modular architecture of advanced Frida scripts.

**Sources:** [README.md:113]()

---

## Network Protocol Analysis Techniques

### Protocol Reverse Engineering Workflow

```mermaid
graph TB
    App["Target Application"]
    
    App --> Capture["Traffic Capture Phase"]
    Capture --> C1["Burp Suite<br/>HTTP/HTTPS proxy"]
    Capture --> C2["Wireshark<br/>Packet-level capture"]
    Capture --> C3["mitmproxy<br/>Scriptable interception"]
    
    C1 --> Analysis["Protocol Analysis"]
    C2 --> Analysis
    C3 --> Analysis
    
    Analysis --> A1["Request structure<br/>Headers, parameters"]
    Analysis --> A2["Response parsing<br/>JSON/XML/Binary"]
    Analysis --> A3["Authentication flow<br/>Token generation"]
    
    A1 --> Reverse["Reverse Engineering"]
    A2 --> Reverse
    A3 --> Reverse
    
    Reverse --> R1["Signature algorithm<br/>HMAC/SHA256/MD5"]
    Reverse --> R2["Encryption scheme<br/>AES/DES/Custom"]
    Reverse --> R3["Timestamp validation<br/>Replay protection"]
    
    R1 --> Reimplement["Protocol Reimplementation"]
    R2 --> Reimplement
    R3 --> Reimplement
    
    Reimplement --> Output["Python/Java Client<br/>Automated API access"]
```

**Diagram: Network Protocol Reverse Engineering Workflow**

Protocol analysis is critical for Day 100's ultimate challenge and Level 04's r2pay payment app. This workflow demonstrates systematic protocol reversal from traffic capture through analysis to reimplementation.

**Sources:** [README.md:65](), [README.md:118]()

---

## Security Conference and Community Integration

Stage 3 completion prepares students for participation in professional security conferences and community engagement.

### Conference Track Alignment

| **Conference** | **Relevant Tracks** | **Stage 3 Skills Applied** |
|----------------|---------------------|----------------------------|
| DEF CON | Mobile Hacking Village, CTF Finals | Advanced reversing, exploit development |
| Black Hat | Mobile Security Summit | Vulnerability research, tool development |
| HITB Security Conference | Mobile Security, CTF | Protocol analysis, 0-day discovery |
| BSides | Local mobile security tracks | Community presentations, knowledge sharing |

**Sources:** [README.md:158-166]()

### Community Engagement Platforms

```mermaid
graph LR
    Graduate["Stage 3 Graduate"]
    
    Graduate --> Forums["Technical Forums"]
    Forums --> F1["看雪论坛 Kanxue<br/>Chinese RE community"]
    Forums --> F2["吾爱破解 52pojie<br/>Cracking discussions"]
    Forums --> F3["XDA Developers<br/>Android development"]
    Forums --> F4["Reddit r/ReverseEngineering<br/>Global community"]
    
    Graduate --> Contribution["Knowledge Contribution"]
    Contribution --> Writeups["CTF write-ups<br/>Challenge solutions"]
    Contribution --> Tools["Open-source tools<br/>Frida scripts"]
    Contribution --> Tutorials["Technical tutorials<br/>YouTube/blogs"]
    
    Graduate --> Mentorship["Community Mentorship"]
    Mentorship --> Teaching["Teach Stage 1-2 students"]
    Mentorship --> CodeReview["Review community solutions"]
    Mentorship --> QA["Answer forum questions"]
```

**Diagram: Community Engagement Pathways for Stage 3 Graduates**

**Sources:** [README.md:130-145]()

---

## Recommended Learning Resources for Stage 3

### Advanced Books and Publications

| **Resource** | **Focus Area** | **Stage 3 Relevance** |
|--------------|----------------|----------------------|
| Android Security Internals | System architecture, security mechanisms | Days 51-70 deep analysis |
| Android Hacker's Handbook | Exploitation techniques, vulnerability research | Day 70 0-day discovery |
| Android 漏洞与逆向分析 | Chinese-language vulnerability analysis | Days 70-100 research methodology |
| Mobile Application Hacker's Handbook | Cross-platform mobile security | Advanced protocol analysis |

**Sources:** [README.md:104-110]()

### Essential Tool Ecosystem

Stage 3 requires proficiency with the complete reverse engineering toolchain:

```mermaid
graph TB
    Toolchain["Stage 3 Toolchain"]
    
    Toolchain --> Static["Static Analysis"]
    Static --> ST1["jadx - Java decompiler"]
    Static --> ST2["IDA Pro - Binary analysis"]
    Static --> ST3["Ghidra - NSA disassembler"]
    Static --> ST4["JEB - Advanced DEX analysis"]
    
    Toolchain --> Dynamic["Dynamic Analysis"]
    Dynamic --> DT1["Frida - Runtime instrumentation"]
    Dynamic --> DT2["Xposed - Framework hooks"]
    Dynamic --> DT3["GDB/LLDB - Native debugging"]
    
    Toolchain --> Network["Network Analysis"]
    Network --> NT1["Burp Suite - HTTP proxy"]
    Network --> NT2["Wireshark - Packet capture"]
    Network --> NT3["mitmproxy - Python scripting"]
    Network --> NT4["reqable - API inspector"]
    
    Toolchain --> Unpacking["Unpacking Tools"]
    Unpacking --> UT1["Frida DumpDex<br/>Memory extraction"]
    Unpacking --> UT2["FART - DEX dumper"]
    Unpacking --> UT3["Custom scripts<br/>Tool development"]
```

**Diagram: Complete Stage 3 Toolchain Architecture**

**Sources:** [README.md:111-119]()

---

## Success Metrics and Graduation Criteria

Students successfully completing Stage 3 should be able to:

### Technical Proficiency Checklist

- [ ] **Advanced Unpacking**: Successfully unpack and analyze APKs protected by commercial hardening solutions (360, 腾讯, 梆梆)
- [ ] **CTF Competition**: Complete advanced Android CTF challenges within time constraints (Day 60 validation)
- [ ] **Protocol Reversal**: Fully reverse engineer and reimplement custom network protocols
- [ ] **Cryptographic Analysis**: Identify, analyze, and break weak cryptographic implementations
- [ ] **Vulnerability Discovery**: Identify and document at least one security vulnerability in a real-world application (Day 70 milestone)
- [ ] **Tool Development**: Create custom Frida/Xposed modules for specific analysis tasks
- [ ] **Complete Analysis**: Successfully complete Day 100's ultimate challenge - full app reversal
- [ ] **Professional Documentation**: Write comprehensive technical reports suitable for CVE submission or bug bounty platforms

### Practical Applications Achieved

| **Skill Category** | **Practical Outcome** | **Validation Method** |
|--------------------|----------------------|----------------------|
| CTF Participation | Top 50% placement in Android RE challenges | CTFTime.org ranking |
| Bug Bounty | First accepted vulnerability report | HackerOne/Bugcrowd submission |
| Tool Contribution | Published Frida script or analysis tool | GitHub repository with 10+ stars |
| Knowledge Sharing | Technical blog post or CTF write-up | Community engagement metrics |

**Sources:** [README.md:74-87]()

---

## Conclusion

Stage 3 represents the synthesis of all knowledge acquired throughout the AndroidReverse101 curriculum. By completing Days 51-100, students transition from learning discrete techniques to applying comprehensive analysis methodologies on real-world targets. The stage's milestone structure (Day 60 CTF analysis, Day 70 0-day discovery, Day 100 ultimate challenge) ensures progressive skill development while maintaining focus on practical, career-relevant capabilities.

Graduates of Stage 3 possess the technical proficiency, analytical mindset, and professional documentation skills required for careers in mobile security research, penetration testing, CTF competition, and bug bounty hunting. The integration with external platforms (CTF sites, bug bounty programs, security conferences) ensures that skills learned are immediately applicable to professional contexts.

**Sources:** [README.md:74-196]()

---

# Page: Crackme Challenges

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

# Page: Level 01: UnCrackable-Level1 (★)

# Level 01: UnCrackable-Level1 (★)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crackmes/Android/Level_01/README.md](Crackmes/Android/Level_01/README.md)
- [Crackmes/Android/Level_01/UnCrackable-Level1.apk](Crackmes/Android/Level_01/UnCrackable-Level1.apk)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **OWASP UnCrackable-Level1** challenge, a basic Android reverse engineering exercise designed to introduce fundamental security mechanisms and bypass techniques. This challenge serves as the entry point to the Crackme series and validates skills from Stage 1 of the curriculum ([2.1](#2.1)).

**Scope**: Analysis of root detection, debug detection, and secret string validation mechanisms; documentation of static and dynamic bypass methodologies using apktool, Xposed, and Frida.

**For intermediate and advanced challenges**: See Level 02 ([3.2](#3.2)), Level 03 ([3.3](#3.3)), and Level 04 ([3.4](#3.4)).

**Sources**: [Crackmes/Android/Level_01/README.md:1-10](), [README.md:96]()

---

## Challenge Overview

| Property | Value |
|----------|-------|
| **APK Name** | UnCrackable-Level1.apk |
| **Package** | `sg.vantagepoint.uncrackable1` |
| **Difficulty** | ⭐ (Basic) |
| **Source** | OWASP Mobile Security Testing Guide (MSTG) |
| **Objective** | Extract the secret string hidden within the application |
| **Protection Mechanisms** | Root detection (3 checks), Debug detection, AES-encrypted secret |

The application implements three layers of protection:
1. Device root status detection preventing execution on rooted devices
2. Application debug mode detection preventing debugger attachment
3. Secret string validation using AES/ECB/PKCS7Padding encryption

**Sources**: [Crackmes/Android/Level_01/README.md:1-10](), [Crackmes/Android/Level_01/README.md:80-88]()

---

## Application Architecture

### Package Structure

```mermaid
graph TB
    subgraph "Package: sg.vantagepoint.uncrackable1"
        MainActivity["MainActivity<br/>(Activity)"]
        ClassA["class a<br/>(Secret Validation)"]
    end
    
    subgraph "Package: sg.vantagepoint.a"
        ClassAA["class a<br/>(AES Crypto)"]
        ClassB["class b<br/>(Debug Detection)"]
        ClassC["class c<br/>(Root Detection)"]
    end
    
    subgraph "Package: owasp.mstg.uncrackable1"
        ResourcesR["R<br/>(Resources)"]
    end
    
    MainActivity -->|"verify()"| ClassA
    MainActivity -->|"onCreate()"| ClassC
    MainActivity -->|"onCreate()"| ClassB
    ClassA -->|"a.a()"| ClassAA
    
    style MainActivity fill:#f9f9f9
    style ClassA fill:#f9f9f9
    style ClassAA fill:#e8e8e8
    style ClassB fill:#e8e8e8
    style ClassC fill:#e8e8e8
```

**Diagram: Class Structure and Dependencies**

The application consists of five primary classes across three packages. `MainActivity` orchestrates protection checks and user interaction, while utility classes in `sg.vantagepoint.a` implement security mechanisms.

**Sources**: [Crackmes/Android/Level_01/README.md:16-77](), [Crackmes/Android/Level_01/README.md:88-89]()

### MainActivity Class Structure

```mermaid
graph LR
    subgraph "MainActivity"
        onCreate["onCreate()"]
        verify["verify(View)"]
        methodA["a(String)<br/>(Exit Dialog)"]
    end
    
    subgraph "Lifecycle"
        onCreate -->|"Check Root"| cA["c.a()"]
        onCreate -->|"Check Root"| cB["c.b()"]
        onCreate -->|"Check Root"| cC["c.c()"]
        onCreate -->|"Check Debug"| bA["b.a()"]
    end
    
    subgraph "Validation"
        verify -->|"Get Input"| EditText["R.id.edit_text"]
        verify -->|"Validate"| aA["a.a(String)"]
    end
    
    cA -->|"true"| methodA
    cB -->|"true"| methodA
    cC -->|"true"| methodA
    bA -->|"true"| methodA
    
    aA -->|"true"| Success["Success Dialog"]
    aA -->|"false"| Failure["Failure Dialog"]
    
    methodA -->|"System.exit(0)"| Exit["App Termination"]
```

**Diagram: MainActivity Method Flow**

The `onCreate()` method performs four protection checks on initialization. Any positive detection triggers `MainActivity.a(String)`, which displays an alert dialog and terminates the application via `System.exit(0)`. User input validation occurs through the `verify(View)` method, which delegates to `a.a(String)` for secret comparison.

**Sources**: [Crackmes/Android/Level_01/README.md:31-56](), [Crackmes/Android/Level_01/README.md:80-88](), [Crackmes/Android/Level_01/README.md:166-173]()

---

## Protection Mechanisms

### Root Detection Implementation

The application implements three distinct root detection checks via static methods in `sg.vantagepoint.a.c`:

| Method | Detection Strategy |
|--------|-------------------|
| `c.a()` | Check for Superuser binaries in common paths |
| `c.b()` | Check for root management applications |
| `c.c()` | Verify system build properties for root indicators |

Detection logic executes in `MainActivity.onCreate()` at [Crackmes/Android/Level_01/README.md:47]():

```java
if (c.a() || c.b() || c.c()) {
    a("Root detected!");
}
```

Any positive detection result triggers immediate application termination through the `MainActivity.a(String)` method, which invokes `System.exit(0)`.

**Sources**: [Crackmes/Android/Level_01/README.md:46-49](), [Crackmes/Android/Level_01/README.md:80-82](), [Crackmes/Android/Level_01/README.md:166-170]()

### Debug Detection Implementation

Debug detection utilizes `sg.vantagepoint.a.b.a(Context)` to check if the application is running in debuggable mode. This check reads the `ApplicationInfo.FLAG_DEBUGGABLE` flag from the application context.

Implementation in `MainActivity.onCreate()` at [Crackmes/Android/Level_01/README.md:50-51]():

```java
if (b.a(getApplicationContext())) {
    a("App is debuggable!");
}
```

This mechanism prevents attachment of Java-layer debuggers (e.g., Android Studio debugger, JDWP) by terminating execution when the debuggable flag is set.

**Sources**: [Crackmes/Android/Level_01/README.md:50-52](), [Crackmes/Android/Level_01/README.md:80-82]()

### Secret Validation Mechanism

```mermaid
graph TB
    UserInput["User Input<br/>String"]
    verify["MainActivity.verify()"]
    classA["a.a(String)"]
    methodB["a.b(String)<br/>(Hex to Bytes)"]
    classAA["sg.vantagepoint.a.a.a()<br/>(AES Decrypt)"]
    
    UserInput -->|"getText()"| verify
    verify --> classA
    
    subgraph "Secret Validation Flow"
        classA -->|"Hex Key"| methodB
        classA -->|"Base64 Ciphertext"| Base64Decode["Base64.decode()"]
        methodB -->|"Key Bytes"| classAA
        Base64Decode -->|"Encrypted Bytes"| classAA
        classAA -->|"Plaintext Bytes"| Compare["str.equals(plaintext)"]
    end
    
    Compare -->|"true"| Success["Success Dialog"]
    Compare -->|"false"| Failure["Failure Dialog"]
    
    HexKey["Key: 8d127684cbc37c17616d806cf50473cc"]
    Base64Secret["Ciphertext:<br/>5UJiFctbmgbDoLXmpL12mkno8HT4Lv8dlat8FxR2GOc="]
    
    HexKey -.-> methodB
    Base64Secret -.-> Base64Decode
```

**Diagram: Secret Validation and Decryption Flow**

The secret validation process involves three stages:

1. **Key Derivation**: Hexadecimal string `"8d127684cbc37c17616d806cf50473cc"` converts to byte array via `a.b(String)` at [Crackmes/Android/Level_01/README.md:113-120]()

2. **Ciphertext Preparation**: Base64-encoded string `"5UJiFctbmgbDoLXmpL12mkno8HT4Lv8dlat8FxR2GOc="` decodes to encrypted byte array

3. **AES Decryption**: `sg.vantagepoint.a.a.a(byte[], byte[])` performs AES/ECB/PKCS7Padding decryption at [Crackmes/Android/Level_01/README.md:140-145]()

The decrypted plaintext compares against user input using `String.equals()` at [Crackmes/Android/Level_01/README.md:110]().

**Sources**: [Crackmes/Android/Level_01/README.md:84-88](), [Crackmes/Android/Level_01/README.md:92-121](), [Crackmes/Android/Level_01/README.md:129-147]()

### AES Cipher Specification

```java
// sg.vantagepoint.a.a.a() implementation
SecretKeySpec secretKeySpec = new SecretKeySpec(bArr, "AES/ECB/PKCS7Padding");
Cipher cipher = Cipher.getInstance("AES");
cipher.init(2, secretKeySpec); // Mode: DECRYPT_MODE = 2
return cipher.doFinal(bArr2);
```

**Configuration**:
- Algorithm: AES (Advanced Encryption Standard)
- Mode: ECB (Electronic Codebook)
- Padding: PKCS7Padding
- Key Length: 128 bits (16 bytes)
- Operation: Decryption (mode = 2)

**Sources**: [Crackmes/Android/Level_01/README.md:132-147]()

---

## Attack Surface Analysis

```mermaid
graph TB
    subgraph "Static Analysis Targets"
        DEX["classes.dex"]
        Manifest["AndroidManifest.xml"]
        Resources["resources.arsc"]
        
        DEX -->|"baksmali"| Smali["Smali Assembly"]
        DEX -->|"jadx"| Java["Decompiled Java"]
        Manifest -->|"apktool"| XMLManifest["Decoded XML"]
    end
    
    subgraph "Dynamic Instrumentation Targets"
        MainActivityClass["MainActivity.class"]
        ClassA["a.class"]
        ClassAA["sg.vantagepoint.a.a.class"]
        ClassB["sg.vantagepoint.a.b.class"]
        ClassC["sg.vantagepoint.a.c.class"]
        
        MainActivityClass -->|"Hook onCreate()"| RootBypass["Bypass Root Check"]
        MainActivityClass -->|"Hook a(String)"| ExitBypass["Bypass Exit"]
        ClassA -->|"Hook a.a()"| SecretExtraction["Extract Secret"]
        ClassAA -->|"Hook a()"| DecryptionHook["Intercept Decryption"]
    end
    
    subgraph "Attack Vectors"
        StaticModification["Static Code Modification<br/>(Smali Patching)"]
        XposedHook["Xposed Framework<br/>(Java Layer Hooks)"]
        FridaHook["Frida<br/>(Runtime Instrumentation)"]
    end
    
    Smali --> StaticModification
    MainActivityClass --> XposedHook
    MainActivityClass --> FridaHook
    ClassA --> FridaHook
    ClassAA --> FridaHook
```

**Diagram: Attack Surface and Instrumentation Points**

Three primary attack vectors exist for bypassing protections:

1. **Static Modification**: Decompile APK, modify Smali bytecode to disable protection checks, repackage and re-sign
2. **Xposed Hooking**: Runtime Java method interception using Xposed Framework
3. **Frida Instrumentation**: Dynamic code injection and method hooking using Frida scripts

**Sources**: [Crackmes/Android/Level_01/README.md:151-158](), [Crackmes/Android/Level_01/README.md:175-183]()

---

## Bypass Methodologies

### Method 1: Static Smali Patching

**Approach**: Modify Smali bytecode to neutralize protection checks before repackaging.

**Process**:
1. Decompile APK using `apktool d UnCrackable-Level1.apk`
2. Locate `MainActivity.smali` in output directory
3. Modify check conditional branches to always skip protection logic
4. Repackage using `apktool b` and sign with custom keystore

**Target Locations**:
- Root detection checks: [Crackmes/Android/Level_01/README.md:47]()
- Debug detection check: [Crackmes/Android/Level_01/README.md:50-51]()
- Exit method invocation: [Crackmes/Android/Level_01/README.md:48]()

**Advantages**: No runtime dependencies, permanent modification
**Disadvantages**: Requires APK re-signing, signature verification may detect tampering

**Sources**: [Crackmes/Android/Level_01/README.md:177-180]()

### Method 2: Xposed Framework Hooking

**Implementation**: Hook `MainActivity.a(String)` to prevent application termination and hook `sg.vantagepoint.a.a.a()` to extract decrypted secret.

**Hook Implementation** at [Crackmes/Android/Level_01/README.md:190-231]():

```java
// Hook structure (reference only)
XposedHelpers.findAndHookMethod(
    "sg.vantagepoint.uncrackable1.MainActivity",
    loadPackageParam.classLoader,
    "a",
    String.class,
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) {
            param.setResult(false); // Bypass exit
        }
    }
);
```

**Hook Targets**:
| Target | Purpose |
|--------|---------|
| `MainActivity.a(String)` | Prevent `System.exit(0)` termination |
| `sg.vantagepoint.a.a.a(byte[], byte[])` | Intercept AES decryption output |

**Execution**:
1. Install Xposed Framework (EdXposed for Android 8+)
2. Deploy custom Xposed module with hooks
3. Enable module and reboot device
4. Monitor logcat for extracted secret: `adb logcat -s Xposed`

**Secret Output** at [Crackmes/Android/Level_01/README.md:250-252]():
```
🔑 SECRET: I want to believe
```

**Advantages**: No APK modification, reusable across app updates
**Disadvantages**: Requires rooted device, Xposed framework installation

**Sources**: [Crackmes/Android/Level_01/README.md:162-262](), [Crackmes/Android/Level_01/README.md:181-183]()

### Method 3: Frida Dynamic Instrumentation

**Approach**: Runtime method interception using Frida JavaScript API to bypass checks and extract secret.

**Hook Targets**:
- `MainActivity.a()` - Prevent termination
- `a.a()` - Validate arbitrary input as correct
- `sg.vantagepoint.a.a.a()` - Extract decryption result

**Advantages**: No APK modification, no permanent device modification, scriptable
**Disadvantages**: Requires Frida server on device, active session during execution

**Sources**: [Crackmes/Android/Level_01/README.md:158](), [README.md:57-58]()

---

## Secret Extraction Result

### Decryption Parameters

| Parameter | Value |
|-----------|-------|
| **Encryption Key (Hex)** | `8d127684cbc37c17616d806cf50473cc` |
| **Ciphertext (Base64)** | `5UJiFctbmgbDoLXmpL12mkno8HT4Lv8dlat8FxR2GOc=` |
| **Algorithm** | AES/ECB/PKCS7Padding |
| **Key Length** | 128 bits |
| **Plaintext Result** | `I want to believe` |

### Verification

Input the plaintext `I want to believe` into the application's text field and press "Verify" to receive the success dialog.

**Success Condition** at [Crackmes/Android/Level_01/README.md:61-63]():
```java
if (a.a(obj)) {
    create.setTitle("Success!");
    str = "This is the correct secret.";
}
```

**Sources**: [Crackmes/Android/Level_01/README.md:105](), [Crackmes/Android/Level_01/README.md:220-227](), [Crackmes/Android/Level_01/README.md:250-252]()

---

## Learning Outcomes

This challenge validates understanding of:

1. **Static Analysis**: APK structure, DEX file format, Smali bytecode, resource decompilation
2. **Dynamic Analysis**: Runtime method hooking, process instrumentation, memory inspection
3. **Android Security**: Root detection techniques, debug flag checking, application lifecycle
4. **Cryptography**: AES encryption implementation, key derivation from hex strings, Base64 encoding
5. **Tool Proficiency**: jadx, apktool, Xposed Framework, Frida, adb

**Next Challenge**: Level 02 ([3.2](#3.2)) introduces native library analysis and JNI validation, building upon these foundational techniques.

**Sources**: [README.md:96](), [Crackmes/Android/Level_01/README.md:257-261]()

---

# Page: Level 02: UnCrackable-Level2 (★★)

# Level 02: UnCrackable-Level2 (★★)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crackmes/Android/Level_02/UnCrackable-Level2.apk](Crackmes/Android/Level_02/UnCrackable-Level2.apk)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the intermediate OWASP Mobile Security Testing Guide (MSTG) UnCrackable-Level2 challenge, which introduces native code analysis and JNI (Java Native Interface) validation mechanisms. This challenge builds upon Level 01 by adding native library complexity, requiring reverse engineers to analyze both Java and ARM assembly code.

**Scope**: This page covers the challenge's architecture, protection mechanisms (enhanced root detection, native code obfuscation, JNI validation), analysis techniques (IDA Pro, Ghidra, Frida native hooking, GDB debugging), and multiple bypass approaches. For basic APK reverse engineering fundamentals, see [Stage 2: APK Reverse Engineering Basics](#2.2). For the foundational Level 01 challenge, see [Level 01: UnCrackable-Level1](#3.1). For advanced obfuscation techniques, see [Level 03: UnCrackable-Level3](#3.3).

**Sources**: [README.md:97]()

---

## Challenge Overview

UnCrackable-Level2 is the second challenge in the OWASP MSTG Crackme series, designed to teach native code reverse engineering. Unlike Level 01's pure Java implementation, Level 02 shifts critical validation logic into native libraries (`.so` files), requiring analysis of ARM assembly and understanding of the JNI bridge between Java and native code.

### Learning Objectives

| Objective | Description | Curriculum Mapping |
|-----------|-------------|-------------------|
| **Native Library Analysis** | Reverse engineer ARM assembly in `.so` files | Day 30: 逆向 JNI 和 Native 方法 |
| **JNI Understanding** | Analyze Java-to-native function calls | Day 30: JNI analysis techniques |
| **Native Hooking** | Hook native functions using Frida `Interceptor.attach()` | Day 28-29: Frida Hook 实战 |
| **Binary Disassembly** | Use IDA Pro/Ghidra for ARM code analysis | Day 16: 反汇编工具介绍 |
| **Dynamic Debugging** | Debug native code with GDB/LLDB | Day 18: 如何调试 Native 层 |

**Sources**: [README.md:28-87](), [README.md:111-115]()

---

## Technical Architecture

### Application Structure

```mermaid
graph TB
    subgraph "APK Package"
        Manifest["AndroidManifest.xml<br/>Permissions & Components"]
        DEX["classes.dex<br/>Java Bytecode"]
        LibDir["lib/[arch]/<br/>Native Libraries"]
        Resources["res/<br/>Resources"]
    end
    
    subgraph "Java Layer"
        MainActivity["MainActivity<br/>UI & Input Handler"]
        RootCheck["Root Detection<br/>Enhanced Checks"]
        DebugCheck["Debug Detection<br/>Anti-Debugging"]
        JNI_Interface["JNI Bridge<br/>native methods"]
    end
    
    subgraph "Native Layer (.so)"
        LibNative["libnative.so<br/>ARM Assembly"]
        StringValidation["String Validation Logic<br/>Native Implementation"]
        SecretKey["Secret Key Storage<br/>Obfuscated Strings"]
        CryptoLogic["Cryptographic Functions<br/>AES/XOR"]
    end
    
    DEX --> MainActivity
    MainActivity --> RootCheck
    MainActivity --> DebugCheck
    MainActivity --> JNI_Interface
    
    JNI_Interface -.System.loadLibrary.-> LibNative
    JNI_Interface -.JNI call.-> StringValidation
    StringValidation --> SecretKey
    StringValidation --> CryptoLogic
    
    LibDir --> LibNative
```

**Diagram**: UnCrackable-Level2 architectural layers showing Java-to-native code flow

**Sources**: [README.md:50-60]()

---

### Secret Validation Flow

```mermaid
sequenceDiagram
    participant User
    participant MainActivity
    participant JNI_Bridge
    participant libnative_so as "libnative.so"
    participant Native_Validator
    
    User->>MainActivity: "Input secret string"
    MainActivity->>MainActivity: "Check root status"
    
    alt Root Detected
        MainActivity-->>User: "Exit application"
    end
    
    MainActivity->>MainActivity: "Check debugger"
    
    alt Debugger Detected
        MainActivity-->>User: "Exit application"
    end
    
    MainActivity->>JNI_Bridge: "Call native method<br/>verify(String input)"
    JNI_Bridge->>libnative_so: "JNI_OnLoad()<br/>Library initialization"
    JNI_Bridge->>Native_Validator: "Java_sg_vantagepoint_uncrackable2_<br/>MainActivity_verify()"
    
    Native_Validator->>Native_Validator: "Decrypt stored secret<br/>(XOR/AES)"
    Native_Validator->>Native_Validator: "Compare input vs secret<br/>(strcmp/memcmp)"
    
    alt Match
        Native_Validator-->>JNI_Bridge: "return true"
        JNI_Bridge-->>MainActivity: "return true"
        MainActivity-->>User: "Success message"
    else Mismatch
        Native_Validator-->>JNI_Bridge: "return false"
        JNI_Bridge-->>MainActivity: "return false"
        MainActivity-->>User: "Failure message"
    end
```

**Diagram**: Secret validation sequence showing Java-to-native call flow through JNI

**Sources**: [README.md:30](), [README.md:59]()

---

## Protection Mechanisms

### Enhanced Root Detection

Level 02 implements multi-layered root detection extending Level 01's mechanisms:

| Detection Method | Implementation Layer | Technical Detail |
|-----------------|---------------------|------------------|
| **File Existence Checks** | Java | Check for `/system/app/SuperSU.apk`, `/system/xbin/su`, `/system/bin/su` |
| **Process Enumeration** | Java | Scan running processes for `su`, `magisk`, `supersu` |
| **Native Root Check** | Native (.so) | Additional filesystem checks from native code |
| **Build Tags** | Java | Detect `test-keys` in `android.os.Build.TAGS` |
| **SELinux Status** | Native | Check SELinux enforcement via native syscalls |

The enhanced detection requires bypassing both Java and native checks, increasing complexity compared to Level 01.

**Sources**: [README.md:58](), [README.md:32]()

---

### Native Code Obfuscation

The native library employs obfuscation techniques to hinder static analysis:

```mermaid
graph LR
    subgraph "Obfuscation Techniques in libnative.so"
        StringEnc["String Encryption<br/>XOR/Base64"]
        ControlFlow["Control Flow Flattening<br/>Indirect Jumps"]
        FunctionInline["Function Inlining<br/>Reduced Call Graph"]
        AntiDebug["Anti-Debug Checks<br/>ptrace detection"]
    end
    
    StringEnc --> ValidatorFunc["Validator Function<br/>Obfuscated Logic"]
    ControlFlow --> ValidatorFunc
    FunctionInline --> ValidatorFunc
    AntiDebug --> ValidatorFunc
    
    ValidatorFunc --> ARMAsm["ARM Assembly<br/>Machine Code"]
```

**Diagram**: Native obfuscation layers protecting the validation logic

**Sources**: [README.md:63]()

---

### JNI Validation Logic

The core secret validation is implemented in native code, bridged via JNI:

| Component | Description | Analysis Tool |
|-----------|-------------|---------------|
| **JNI Method Declaration** | `public native boolean verify(String input)` in Java | jadx, apktool |
| **JNI Function Signature** | `Java_sg_vantagepoint_uncrackable2_MainActivity_verify()` | IDA Pro, Ghidra |
| **Native Implementation** | ARM assembly performing string comparison | Disassembler |
| **Return Mechanism** | JNI environment pointer used to return `jboolean` | GDB, LLDB |

The JNI bridge transfers execution from the Dalvik/ART runtime to native code, requiring reverse engineers to understand both execution environments.

**Sources**: [README.md:59]()

---

## Analysis Approach

### Static Analysis Workflow

```mermaid
graph TD
    APK["UnCrackable-Level2.apk"]
    
    APK --> Jadx["jadx<br/>Decompile DEX"]
    APK --> Apktool["apktool<br/>Extract Resources"]
    APK --> Unzip["unzip<br/>Extract lib/ folder"]
    
    Jadx --> JavaCode["Java Source Code<br/>MainActivity.java"]
    Apktool --> SmaliCode["Smali Assembly<br/>MainActivity.smali"]
    Unzip --> SOFile["libnative.so<br/>ARM Binary"]
    
    JavaCode --> FindNative["Identify native methods<br/>verify(), other JNI calls"]
    
    SOFile --> IDA["IDA Pro / Ghidra<br/>Disassemble ARM"]
    SOFile --> Readelf["readelf<br/>Analyze ELF structure"]
    SOFile --> Strings["strings<br/>Extract string literals"]
    
    IDA --> ARMCode["ARM Assembly Code<br/>Function analysis"]
    Readelf --> ELFStructure["ELF Headers<br/>Section mapping"]
    Strings --> LiteralStrings["Embedded Strings<br/>Potential secrets"]
    
    ARMCode --> IdentifyLogic["Identify validation logic<br/>XOR/comparison operations"]
```

**Diagram**: Static analysis workflow for examining both Java and native layers

**Sources**: [README.md:51-52](), [README.md:37]()

---

### Dynamic Analysis Workflow

```mermaid
graph TD
    Device["Rooted Android Device<br/>or Emulator"]
    
    Device --> FridaServer["Frida Server<br/>Running on device"]
    Device --> GDBServer["gdbserver<br/>Attached to process"]
    
    FridaServer --> FridaScript["Frida Script<br/>JavaScript hooks"]
    GDBServer --> GDBClient["GDB Client<br/>Remote debugging"]
    
    FridaScript --> JavaHooks["Java Layer Hooks<br/>MainActivity methods"]
    FridaScript --> NativeHooks["Native Hooks<br/>Interceptor.attach"]
    
    JavaHooks --> LogInputs["Log user inputs<br/>Console output"]
    NativeHooks --> InterceptNative["Intercept native calls<br/>Read arguments"]
    
    GDBClient --> Breakpoints["Set breakpoints<br/>At critical addresses"]
    Breakpoints --> InspectRegisters["Inspect registers<br/>R0-R15, SP, PC"]
    Breakpoints --> InspectMemory["Inspect memory<br/>String buffers"]
    
    InspectRegisters --> ExtractSecret["Extract secret value<br/>From memory/registers"]
    InspectMemory --> ExtractSecret
    InterceptNative --> ExtractSecret
```

**Diagram**: Dynamic analysis workflow using Frida and GDB for runtime inspection

**Sources**: [README.md:56-59](), [README.md:39]()

---

## Bypass Techniques

### Method 1: Native Function Hooking with Frida

Frida's `Interceptor.attach()` enables hooking native functions by their memory addresses or exported symbols.

#### Approach

```mermaid
graph LR
    FridaScript["Frida Script<br/>JavaScript"]
    
    FridaScript --> LoadModule["Module.findExportByName<br/>'libnative.so', 'verify_func'"]
    LoadModule --> GetAddress["Obtain function address<br/>Memory pointer"]
    
    GetAddress --> AttachInterceptor["Interceptor.attach<br/>Hook function entry"]
    
    AttachInterceptor --> OnEnter["onEnter callback<br/>Log arguments"]
    AttachInterceptor --> OnLeave["onLeave callback<br/>Modify return value"]
    
    OnEnter --> ReadArgs["args[0], args[1]<br/>Read JNI parameters"]
    OnLeave --> ForceReturn["retval.replace(1)<br/>Force return true"]
```

**Diagram**: Frida native hooking flow using Interceptor API

#### Implementation Steps

1. **Identify target function**: Use `Module.enumerateExports()` or IDA Pro to find the JNI function name
2. **Attach interceptor**: Hook the function entry and exit points
3. **Log parameters**: Inspect arguments in `onEnter` to understand input/output
4. **Modify return value**: Override `retval` in `onLeave` to force successful validation

**Tool Mapping**: 
- Frida: Day 28-29 (使用 Frida Hook Java 方法, Frida Hook 实战)
- Native hooking: Day 30 (逆向 JNI 和 Native 方法)

**Sources**: [README.md:57-58](), [README.md:113]()

---

### Method 2: IDA Pro Static Analysis

IDA Pro provides powerful disassembly and decompilation for ARM binaries.

#### Approach

```mermaid
graph TD
    LoadSO["Load libnative.so<br/>into IDA Pro"]
    
    LoadSO --> AutoAnalysis["Auto-analysis<br/>Function identification"]
    
    AutoAnalysis --> FindJNI["Locate JNI functions<br/>Java_*_MainActivity_*"]
    
    FindJNI --> DecompileFunc["Decompile to pseudo-C<br/>F5 key"]
    
    DecompileFunc --> AnalyzeLogic["Analyze validation logic<br/>XOR, strcmp operations"]
    
    AnalyzeLogic --> IdentifySecret["Identify secret string<br/>In .rodata section"]
    
    IdentifySecret --> DecryptSecret["Manually decrypt<br/>Reverse XOR operation"]
    
    DecryptSecret --> ExtractPlaintext["Extract plaintext secret<br/>Input to app"]
```

**Diagram**: IDA Pro static analysis workflow for extracting validation logic

#### Analysis Targets

| Target | Location | Analysis Technique |
|--------|----------|-------------------|
| **JNI_OnLoad** | Export table | Entry point for library initialization |
| **verify function** | JNI exports | Main validation logic |
| **String constants** | `.rodata` section | Search for encrypted secrets |
| **XOR keys** | Immediate values | Identify decryption constants |
| **strcmp/memcmp** | Library calls | Final comparison operation |

**Tool Mapping**:
- IDA Pro: Day 16 (反汇编工具介绍)
- ARM assembly: Day 7 (ARM 汇编指令解析)
- ELF structure: Day 17 (ELF 文件解析)

**Sources**: [README.md:37](), [README.md:114]()

---

### Method 3: GDB Dynamic Debugging

GDB enables low-level debugging of native code execution with breakpoint control.

#### Approach

```mermaid
graph TD
    AttachGDB["Attach gdbserver<br/>to app process"]
    
    AttachGDB --> ConnectRemote["Connect GDB client<br/>Remote debugging"]
    
    ConnectRemote --> SetBreakpoint["Set breakpoint<br/>b *0x[address]"]
    
    SetBreakpoint --> TriggerValidation["Trigger validation<br/>Input test string"]
    
    TriggerValidation --> HitBreakpoint["Breakpoint hit<br/>Execution paused"]
    
    HitBreakpoint --> InspectState["Inspect execution state<br/>info registers"]
    
    InspectState --> ExamineMemory["Examine memory<br/>x/s $r0"]
    
    ExamineMemory --> StepThrough["Step through instructions<br/>stepi / nexti"]
    
    StepThrough --> ExtractSecret["Extract secret from memory<br/>x/s [address]"]
```

**Diagram**: GDB debugging workflow for runtime secret extraction

#### Debugging Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `attach [pid]` | Attach to running process | `attach 1234` |
| `b *0x[addr]` | Set breakpoint at address | `b *0x00007000` |
| `info registers` | Display register values | Shows R0-R15, PC, SP |
| `x/s $r0` | Examine string at R0 | Display null-terminated string |
| `stepi` | Step one instruction | Execute single ARM instruction |
| `continue` | Resume execution | Run until next breakpoint |

**Tool Mapping**:
- GDB/LLDB: Day 18 (如何调试 Native 层)
- ARM registers: Day 5 (汇编语言基础)
- Memory inspection: Day 15 (手写 ARM 汇编代码 实验)

**Sources**: [README.md:39](), [README.md:115]()

---

## Comparison with Level 01

### Protection Evolution

```mermaid
graph TB
    subgraph "Level 01: Java-Only"
        L1J["Java Root Detection<br/>File checks"]
        L1D["Java Debug Detection<br/>isDebuggerConnected()"]
        L1S["Java Secret Validation<br/>AES decrypt + compare"]
    end
    
    subgraph "Level 02: Java + Native"
        L2J["Enhanced Root Detection<br/>Java + Native checks"]
        L2D["Multi-Layer Debug Detection<br/>Java + ptrace"]
        L2S["Native Secret Validation<br/>JNI + ARM assembly"]
        L2O["Native Obfuscation<br/>String encryption"]
    end
    
    L1J -.complexity+.-> L2J
    L1D -.complexity+.-> L2D
    L1S -.complexity+.-> L2S
    L2S --> L2O
    
    L1J --> RequiresJavaSkills["Requires:<br/>Smali, Frida Java hooks"]
    L2J --> RequiresNativeSkills["Requires:<br/>ARM assembly, IDA Pro,<br/>Frida native hooks, GDB"]
```

**Diagram**: Protection mechanism evolution from Level 01 to Level 02

### Skill Progression

| Aspect | Level 01 | Level 02 | Skill Gap |
|--------|----------|----------|-----------|
| **Analysis Tools** | jadx, apktool | jadx, apktool, IDA Pro, GDB | Binary analysis tools |
| **Programming Knowledge** | Java, Smali | Java, Smali, ARM assembly | Low-level assembly |
| **Hooking Techniques** | Frida Java API | Frida Java + Native API | `Interceptor.attach()` |
| **Debugging** | Java debugger | Java + native debugger | GDB/LLDB usage |
| **Crypto Analysis** | Java AES | Native XOR/custom crypto | Memory analysis |

**Sources**: [README.md:96-97]()

---

## Curriculum Integration

### Prerequisite Knowledge

```mermaid
graph TB
    subgraph "Stage 1: Foundations (Day 1-20)"
        S1D5["Day 5: Assembly Basics<br/>Registers, instructions"]
        S1D7["Day 7: ARM Assembly<br/>MOV, LDR, STR, ADD"]
        S1D10["Day 10: Dalvik vs ART<br/>Runtime architecture"]
        S1D16["Day 16: Disassembly Tools<br/>IDA Pro, Ghidra"]
        S1D18["Day 18: Native Debugging<br/>GDB, LLDB"]
    end
    
    subgraph "Stage 2: APK Reverse (Day 21-50)"
        S2D22["Day 22: Decompile APK<br/>jadx, apktool"]
        S2D24["Day 24-25: Smali<br/>Language & modification"]
        S2D28["Day 28-29: Frida Hooks<br/>Java layer hooking"]
        S2D30["Day 30: JNI & Native<br/>libnative.so analysis"]
    end
    
    S1D5 --> S1D7
    S1D7 --> S1D16
    S1D16 --> S1D18
    S1D10 --> S2D22
    S2D22 --> S2D24
    S2D24 --> S2D28
    S2D28 --> S2D30
    
    S1D7 -.required for.-> Level02["Level 02<br/>UnCrackable-Level2"]
    S1D16 -.required for.-> Level02
    S1D18 -.required for.-> Level02
    S2D28 -.required for.-> Level02
    S2D30 -.required for.-> Level02
```

**Diagram**: Curriculum dependencies for UnCrackable-Level2 challenge

### Application of Learned Skills

| Day | Topic | Application in Level 02 |
|-----|-------|------------------------|
| **Day 7** | ARM 汇编指令解析 | Analyze native validation function assembly |
| **Day 16** | 反汇编工具介绍 | Use IDA Pro to disassemble `libnative.so` |
| **Day 18** | 如何调试 Native 层 | Debug native code with GDB to extract secrets |
| **Day 22** | 如何反编译 APK | Extract APK contents and analyze structure |
| **Day 24-25** | Smali 语言入门 | Understand Java-to-native call mechanism |
| **Day 28-29** | Frida Hook 实战 | Hook both Java and native functions |
| **Day 30** | 逆向 JNI 和 Native 方法 | Analyze JNI bridge and native validation |

**Sources**: [README.md:28-70]()

---

## Success Criteria

Successful completion of UnCrackable-Level2 requires:

1. **Secret Extraction**: Obtain the correct secret string through static or dynamic analysis
2. **Root Bypass**: Circumvent enhanced root detection mechanisms (Java + native)
3. **Debug Bypass**: Disable or bypass anti-debugging checks in both layers
4. **Validation Success**: Input the extracted secret and receive success confirmation

### Validation Methods

| Method | Approach | Difficulty |
|--------|----------|-----------|
| **Static Analysis** | IDA Pro disassembly + manual decryption | High (requires ARM knowledge) |
| **Dynamic Hooking** | Frida `Interceptor.attach()` to force return | Medium (requires hook scripting) |
| **Memory Dump** | GDB memory inspection at runtime | Medium (requires debugging skills) |
| **Hybrid** | Static analysis + dynamic validation | Low (combines both approaches) |

**Sources**: [README.md:97]()

---

## Progression to Level 03

UnCrackable-Level2 prepares reverse engineers for Level 03 by introducing:

- **Native code analysis**: Foundation for advanced obfuscation in Level 03
- **Multi-layer protection**: Understanding defense-in-depth strategies
- **Dynamic instrumentation**: Frida native hooks used extensively in Level 03
- **Binary reverse engineering**: Skills required for Level 03's complex anti-tampering

The progression path: Level 01 (Java basics) → **Level 02 (Java + Native)** → Level 03 (Advanced obfuscation + anti-tampering) → Level 04 (Real-world app security)

For the next challenge with advanced obfuscation, see [Level 03: UnCrackable-Level3](#3.3).

**Sources**: [README.md:96-97]()

---

# Page: Level 03: UnCrackable-Level3 (★★★)

# Level 03: UnCrackable-Level3 (★★★)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crackmes/Android/Level_03/UnCrackable-Level3.apk](Crackmes/Android/Level_03/UnCrackable-Level3.apk)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the advanced UnCrackable-Level3 challenge from the OWASP Mobile Security Testing Guide (MSTG), which represents a significant escalation in complexity from previous levels. This challenge introduces code obfuscation, anti-tampering mechanisms, and dynamic code loading techniques that require sophisticated analysis and bypass strategies.

Level 03 targets reverse engineers who have mastered basic APK analysis (see [Level 01: UnCrackable-Level1](#3.1)) and native code analysis (see [Level 02: UnCrackable-Level2](#3.2)), and are ready to tackle obfuscated code, signature verification, and runtime DEX unpacking. This challenge directly applies concepts from Stage 2 curriculum topics including code obfuscation (Day 34), cryptographic analysis (Day 35), anti-debugging (Day 39), and hardening/unpacking (Day 40-41) as documented in [Stage 2: APK Reverse Engineering Basics](#2.2).

**Sources:** [README.md:94-98]()

---

## Challenge Overview

UnCrackable-Level3 is the third installment in the OWASP MSTG Crackme series, designed to test advanced reverse engineering skills against real-world application protection mechanisms. Unlike the previous challenges that focused on specific protection techniques in isolation, Level 03 combines multiple defense layers:

| **Dimension** | **Details** |
|---------------|-------------|
| **Source** | OWASP Mobile Security Testing Guide (MSTG) |
| **Difficulty** | ⭐⭐⭐ (Advanced) |
| **Primary Protection** | Code obfuscation, anti-tampering, dynamic loading |
| **Target APK** | `UnCrackable-Level3.apk` |
| **Objective** | Extract the secret string from a heavily obfuscated application |
| **Required Skills** | Memory dumping, multi-layer hooking, DEX unpacking, obfuscation analysis |
| **Curriculum Stage** | Stage 2-3 (Days 34-41, Days 60+) |

The challenge simulates a production application that has been through commercial-grade hardening processes, making it significantly more realistic than academic examples.

**Sources:** [README.md:94-98]()

---

## Protection Mechanisms Architecture

```mermaid
graph TB
    APK["UnCrackable-Level3.apk"]
    
    subgraph "Layer 1: Static Obfuscation"
        Obfuscation["ProGuard/R8 Obfuscation"]
        Obfuscation --> ClassNames["Obfuscated Class Names<br/>a.b.c.d instead of meaningful names"]
        Obfuscation --> MethodNames["Obfuscated Method Names<br/>a() b() c() instead of descriptive names"]
        Obfuscation --> ControlFlow["Control Flow Obfuscation<br/>Spaghetti code logic"]
        Obfuscation --> StringEncryption["Encrypted String Literals<br/>Decrypted at runtime"]
    end
    
    subgraph "Layer 2: Anti-Tampering"
        Tampering["Signature Verification"]
        Tampering --> APKSignature["APK Signature Check<br/>PackageManager.getPackageInfo()"]
        Tampering --> CodeIntegrity["Code Integrity Verification<br/>CRC/Hash checks"]
        Tampering --> DebugCheck["Debug Build Detection<br/>ApplicationInfo.FLAG_DEBUGGABLE"]
    end
    
    subgraph "Layer 3: Dynamic Loading"
        DynamicLoad["Runtime DEX Loading"]
        DynamicLoad --> EncryptedDEX["Encrypted DEX Payload<br/>Hidden in assets/resources"]
        DynamicLoad --> DexClassLoader["DexClassLoader<br/>Load decrypted DEX at runtime"]
        DynamicLoad --> ReflectionCall["Reflection Invocation<br/>Call obfuscated methods"]
    end
    
    subgraph "Layer 4: Secret Logic"
        SecretLogic["Secret String Validation"]
        SecretLogic --> CryptoValidation["Cryptographic Validation<br/>AES/RSA algorithms"]
        SecretLogic --> NativeValidation["Native Code Check<br/>Optional JNI validation"]
    end
    
    APK --> Obfuscation
    APK --> Tampering
    APK --> DynamicLoad
    
    ClassNames -.hides.-> SecretLogic
    MethodNames -.hides.-> SecretLogic
    APKSignature -.protects.-> DynamicLoad
    CodeIntegrity -.protects.-> DynamicLoad
    EncryptedDEX -.contains.-> SecretLogic
    DexClassLoader -.loads.-> SecretLogic
    
    style APK fill:#f9f9f9
    style Obfuscation fill:#ffe6e6
    style Tampering fill:#fff4e6
    style DynamicLoad fill:#e6f3ff
    style SecretLogic fill:#e6ffe6
```

**Diagram: UnCrackable-Level3 Multi-Layer Protection Architecture**

This diagram illustrates the four-layer defense-in-depth strategy employed by UnCrackable-Level3. Each layer presents distinct challenges and must be addressed sequentially during the reverse engineering process.

**Sources:** [README.md:63-70](), [README.md:94-98]()

---

## Protection Layer Details

### 3.1 Code Obfuscation (ProGuard/R8)

UnCrackable-Level3 employs aggressive code obfuscation through ProGuard or R8 (Android's modern code shrinker). This transforms the application code to make static analysis extremely difficult.

| **Obfuscation Technique** | **Effect on Analysis** | **Curriculum Reference** |
|---------------------------|------------------------|--------------------------|
| **Class Name Obfuscation** | Classes named `a`, `b`, `c` instead of `MainActivity`, `ValidationService` | Day 34: Code Obfuscation |
| **Method Name Obfuscation** | Methods named `a()`, `b()`, `c()` instead of `validateSecret()`, `checkRoot()` | Day 34: Code Obfuscation |
| **Field Name Obfuscation** | Fields renamed to single letters, making data flow analysis difficult | Day 34: Code Obfuscation |
| **String Encryption** | String literals encrypted and decrypted at runtime | Day 35: Cryptographic Analysis |
| **Control Flow Obfuscation** | Code logic transformed into spaghetti code with artificial complexity | Day 34: Code Obfuscation |
| **Dead Code Injection** | Meaningless code blocks inserted to confuse analysis | Day 34: Code Obfuscation |

**Analysis Challenge:** Traditional static analysis with jadx or apktool produces difficult-to-read code. Understanding program logic requires dynamic analysis to observe runtime behavior and correlate obfuscated identifiers with actual functionality.

**Sources:** [README.md:63-64]()

---

### 3.2 Anti-Tampering Mechanisms

The application includes multiple anti-tampering checks that detect and respond to code modifications:

```mermaid
graph LR
    AppStart["Application Launch"]
    
    subgraph "Tampering Detection"
        SignCheck["Signature Verification"]
        IntegrityCheck["Code Integrity Check"]
        DebugCheck["Debug Detection"]
        InstallerCheck["Installer Package Check"]
    end
    
    AppStart --> SignCheck
    SignCheck --> IntegrityCheck
    IntegrityCheck --> DebugCheck
    DebugCheck --> InstallerCheck
    
    SignCheck -->|"Modified APK"| TamperDetected["Tampering Detected"]
    IntegrityCheck -->|"Modified DEX/SO"| TamperDetected
    DebugCheck -->|"Debuggable Build"| TamperDetected
    InstallerCheck -->|"Sideloaded APK"| TamperDetected
    
    TamperDetected --> ExitApp["Exit Application<br/>or Show Fake UI"]
    
    InstallerCheck -->|"All Checks Pass"| LoadDEX["Proceed to<br/>Dynamic DEX Loading"]
    
    style AppStart fill:#f9f9f9
    style TamperDetected fill:#ffcccc
    style ExitApp fill:#ff9999
    style LoadDEX fill:#ccffcc
```

**Diagram: Anti-Tampering Check Flow**

**Implementation Details:**

1. **APK Signature Verification**: Uses `PackageManager.GET_SIGNATURES` to retrieve the signing certificate and compares it against an expected hash
2. **CRC/Hash Verification**: Calculates checksums of critical code sections (classes.dex, native libraries) and validates against embedded values
3. **Debug Build Detection**: Checks `ApplicationInfo.flags & ApplicationInfo.FLAG_DEBUGGABLE` to detect debug builds
4. **Installer Package Validation**: Verifies the installer package name to detect sideloaded APKs

**Bypass Requirement:** These checks must be bypassed or hooked at runtime, as static patching triggers the signature verification. This requires dynamic instrumentation frameworks like Frida or Xposed.

**Sources:** [README.md:63-64]()

---

### 3.3 Dynamic Code Loading

The most sophisticated protection mechanism in Level 03 is dynamic DEX loading, where the core validation logic is encrypted and loaded at runtime:

```mermaid
sequenceDiagram
    participant App as "Application Process"
    participant Assets as "Assets/Resources"
    participant Decrypt as "Decryption Module"
    participant DexLoader as "DexClassLoader"
    participant SecretLogic as "Secret Validation"
    
    App->>Assets: Read encrypted DEX payload
    Assets-->>App: Encrypted bytes
    
    App->>Decrypt: Decrypt(encryptedDEX, key)
    Note over Decrypt: AES/DES decryption<br/>Key hardcoded or derived
    Decrypt-->>App: Decrypted DEX bytecode
    
    App->>DexLoader: new DexClassLoader(dexPath)
    DexLoader-->>App: ClassLoader instance
    
    App->>DexLoader: loadClass("obfuscated.class.name")
    DexLoader-->>App: Class object
    
    App->>SecretLogic: Invoke validation via Reflection
    Note over SecretLogic: Actual secret validation<br/>Hidden in dynamic DEX
    SecretLogic-->>App: Validation result
```

**Diagram: Dynamic DEX Loading Sequence**

**Key Components:**

- **Encrypted Payload Storage**: The secondary DEX file is encrypted and stored in `assets/` or embedded as a resource
- **Runtime Decryption**: A decryption routine (typically AES) decrypts the payload using a hardcoded key or key derivation function
- **DexClassLoader**: Android's `dalvik.system.DexClassLoader` loads the decrypted DEX into the runtime
- **Reflection Invocation**: The loaded classes are accessed via Java reflection to avoid static references

**Analysis Challenge:** Static analysis tools cannot see the secret validation logic because it doesn't exist in the primary DEX file. The analyst must either:
1. Dump the decrypted DEX from memory during runtime
2. Hook the DexClassLoader to intercept the loaded classes
3. Extract the encrypted DEX and decrypt it offline

**Sources:** [README.md:70-71]()

---

## Attack Surface and Entry Points

```mermaid
graph TB
    Analyst["Reverse Engineer"]
    
    subgraph "Analysis Entry Points"
        StaticEntry["Static Analysis Entry"]
        DynamicEntry["Dynamic Analysis Entry"]
        MemoryEntry["Memory Analysis Entry"]
    end
    
    subgraph "Static Analysis Targets"
        DecompileAPK["Decompiled APK<br/>jadx/apktool"]
        SmaliCode["Obfuscated Smali<br/>a.smali, b.smali"]
        ManifestXML["AndroidManifest.xml"]
        AssetsFolder["Assets Folder<br/>Encrypted DEX"]
    end
    
    subgraph "Dynamic Analysis Targets"
        RootCheck["Root Detection Methods"]
        SignatureCheck["Signature Verification"]
        DecryptionRoutine["DEX Decryption Routine"]
        DexLoaderCall["DexClassLoader.loadClass()"]
        ValidationMethod["Secret Validation Logic"]
    end
    
    subgraph "Memory Analysis Targets"
        LoadedClasses["Runtime Loaded Classes"]
        DecryptedDEX["Decrypted DEX in Memory"]
        StringBuffers["Decrypted String Buffers"]
        NativeMemory["Native Heap Memory"]
    end
    
    Analyst --> StaticEntry
    Analyst --> DynamicEntry
    Analyst --> MemoryEntry
    
    StaticEntry --> DecompileAPK
    StaticEntry --> SmaliCode
    StaticEntry --> ManifestXML
    StaticEntry --> AssetsFolder
    
    DynamicEntry --> RootCheck
    DynamicEntry --> SignatureCheck
    DynamicEntry --> DecryptionRoutine
    DynamicEntry --> DexLoaderCall
    DynamicEntry --> ValidationMethod
    
    MemoryEntry --> LoadedClasses
    MemoryEntry --> DecryptedDEX
    MemoryEntry --> StringBuffers
    MemoryEntry --> NativeMemory
    
    DecompileAPK -.reveals.-> ManifestXML
    ManifestXML -.contains.-> AssetsFolder
    
    DexLoaderCall -.loads.-> DecryptedDEX
    DecryptionRoutine -.produces.-> DecryptedDEX
    ValidationMethod -.accesses.-> StringBuffers
    
    style Analyst fill:#f9f9f9
    style StaticEntry fill:#ffe6e6
    style DynamicEntry fill:#e6f3ff
    style MemoryEntry fill:#e6ffe6
```

**Diagram: Analysis Entry Points and Target Mapping**

**Sources:** [README.md:63-71]()

---

## Bypass Techniques

### 4.1 Memory Dumping for DEX Extraction

Since the critical validation logic is loaded dynamically, the primary bypass strategy involves dumping the decrypted DEX from memory after it has been loaded by `DexClassLoader`.

**Technique: Frida Memory Dumping**

The analyst hooks `DexClassLoader` or monitors memory regions to intercept the decrypted DEX bytecode:

```javascript
// Conceptual Frida script structure
Java.perform(function() {
    var DexClassLoader = Java.use('dalvik.system.DexClassLoader');
    
    DexClassLoader.$init.overload(
        'java.lang.String', 
        'java.lang.String', 
        'java.lang.String', 
        'java.lang.ClassLoader'
    ).implementation = function(dexPath, optimizedDir, libraryPath, parent) {
        console.log('[+] DexClassLoader instantiated');
        console.log('[+] DEX Path: ' + dexPath);
        
        // Call original constructor
        var result = this.$init(dexPath, optimizedDir, libraryPath, parent);
        
        // Dump the loaded DEX
        dumpDexFile(dexPath);
        
        return result;
    };
});
```

**Tools and Curriculum Mapping:**

| **Tool/Technique** | **Purpose** | **Curriculum Day** |
|-------------------|-------------|-------------------|
| **Frida DumpDex** | Extract loaded DEX from memory | Day 41: Unpacking |
| **frida-dexdump** | Automated DEX dumping script | Day 41: Unpacking |
| **FRIDA-DEXDump** | Community tool for DEX extraction | Day 28-29: Frida Hooking |
| **Memory Scanner** | Search process memory for DEX magic bytes | Day 40: Hardening Principles |

**Sources:** [README.md:70-71]()

---

### 4.2 Multi-Layer Frida Hooking

A comprehensive Frida script must bypass multiple protection layers simultaneously:

```mermaid
graph TB
    FridaScript["Frida Bypass Script"]
    
    subgraph "Hook Targets"
        Hook1["Root Detection Bypass"]
        Hook2["Signature Check Bypass"]
        Hook3["Debug Detection Bypass"]
        Hook4["Installer Check Bypass"]
        Hook5["DEX Decryption Hook"]
        Hook6["DexClassLoader Hook"]
        Hook7["Validation Method Hook"]
    end
    
    FridaScript --> Hook1
    FridaScript --> Hook2
    FridaScript --> Hook3
    FridaScript --> Hook4
    FridaScript --> Hook5
    FridaScript --> Hook6
    FridaScript --> Hook7
    
    Hook1 -.bypasses.-> Layer1["Anti-Root Layer"]
    Hook2 -.bypasses.-> Layer2["Anti-Tamper Layer"]
    Hook3 -.bypasses.-> Layer2
    Hook4 -.bypasses.-> Layer2
    Hook5 -.intercepts.-> Layer3["Dynamic Loading Layer"]
    Hook6 -.intercepts.-> Layer3
    Hook7 -.reveals.-> Layer4["Secret Logic Layer"]
    
    Layer4 --> SecretString["Secret String Revealed"]
    
    style FridaScript fill:#e6f3ff
    style SecretString fill:#ccffcc
```

**Diagram: Multi-Layer Frida Hooking Strategy**

**Hook Priority and Dependencies:**

1. **Root Detection (Priority: High)**: Must be bypassed first, as detection may prevent further execution
2. **Anti-Tampering (Priority: High)**: Signature and integrity checks must be neutralized before DEX loading
3. **DEX Decryption (Priority: Critical)**: Intercept the decryption routine to capture the encryption key and decrypted payload
4. **DexClassLoader (Priority: Critical)**: Hook class loading to identify loaded classes and methods
5. **Validation Logic (Priority: Final)**: Hook the actual secret validation to extract or bypass the check

**Sources:** [README.md:57-58](), [README.md:70-71]()

---

### 4.3 DEX Unpacking Analysis

For offline analysis, the encrypted DEX can be extracted from the APK and decrypted:

**Analysis Workflow:**

```mermaid
graph LR
    APK["UnCrackable-Level3.apk"]
    
    APK --> Extract["Extract APK<br/>unzip or apktool"]
    Extract --> Assets["Locate Assets/<br/>Encrypted DEX"]
    
    Assets --> StaticAnalysis["Static Analysis<br/>Find Decryption Routine"]
    StaticAnalysis --> DecryptionKey["Extract Encryption Key"]
    
    DecryptionKey --> OfflineDecrypt["Offline Decryption<br/>Python/Java Script"]
    Assets --> OfflineDecrypt
    
    OfflineDecrypt --> DecryptedDEX["Decrypted DEX File"]
    DecryptedDEX --> AnalyzeDEX["Analyze with jadx/baksmali"]
    
    AnalyzeDEX --> SecretLogic["Understand Secret<br/>Validation Logic"]
    SecretLogic --> Solution["Extract Secret String"]
    
    style APK fill:#f9f9f9
    style DecryptionKey fill:#ffffcc
    style DecryptedDEX fill:#ccffcc
    style Solution fill:#99ff99
```

**Diagram: Offline DEX Unpacking Workflow**

**Key Steps:**

1. **Extract APK Contents**: Use `apktool d UnCrackable-Level3.apk` to extract all resources
2. **Locate Encrypted Payload**: Search `assets/` folder or resource arrays for suspicious byte arrays
3. **Identify Decryption Routine**: Use jadx to find methods that read the encrypted payload and perform decryption
4. **Extract Encryption Key**: Locate the hardcoded key or key derivation logic
5. **Decrypt Offline**: Implement the decryption algorithm in Python or Java to decrypt the payload
6. **Analyze Decrypted DEX**: Load the decrypted DEX into jadx for standard analysis

**Related Curriculum Topics:**
- Day 23: DEX File Structure (understanding DEX format)
- Day 35: Cryptographic Analysis (identifying encryption algorithms)
- Day 40-41: Hardening and Unpacking (unpacking techniques)

**Sources:** [README.md:70-71]()

---

## Complete Analysis Workflow

```mermaid
graph TB
    Start["Begin Analysis:<br/>UnCrackable-Level3.apk"]
    
    Start --> Phase1["Phase 1:<br/>Static Reconnaissance"]
    Phase1 --> DecompileAPK["Decompile with jadx/apktool"]
    DecompileAPK --> IdentifyProtections["Identify Protection Mechanisms"]
    IdentifyProtections --> CheckObfuscation["Verify Code Obfuscation"]
    IdentifyProtections --> CheckAntiTamper["Locate Anti-Tamper Checks"]
    IdentifyProtections --> CheckDynamicLoad["Find Dynamic Loading Code"]
    
    CheckDynamicLoad --> Phase2["Phase 2:<br/>Dynamic Analysis Setup"]
    Phase2 --> PrepareEnvironment["Prepare Rooted Device/Emulator"]
    PrepareEnvironment --> InstallFrida["Install Frida Server"]
    InstallFrida --> DevelopScript["Develop Bypass Script"]
    
    DevelopScript --> Phase3["Phase 3:<br/>Multi-Layer Bypass"]
    Phase3 --> BypassRoot["Bypass Root Detection"]
    BypassRoot --> BypassSignature["Bypass Signature Checks"]
    BypassSignature --> HookDecryption["Hook DEX Decryption"]
    HookDecryption --> DumpDEX["Dump Decrypted DEX"]
    
    DumpDEX --> Phase4["Phase 4:<br/>Secret Extraction"]
    Phase4 --> AnalyzeDecryptedDEX["Analyze Decrypted DEX"]
    AnalyzeDecryptedDEX --> FindValidation["Locate Validation Logic"]
    FindValidation --> HookValidation["Hook Validation Method"]
    HookValidation --> ExtractSecret["Extract Secret String"]
    
    ExtractSecret --> Phase5["Phase 5:<br/>Verification"]
    Phase5 --> TestSecret["Test Secret String"]
    TestSecret --> Success["Challenge Solved"]
    
    style Start fill:#f9f9f9
    style Phase1 fill:#ffe6e6
    style Phase2 fill:#fff4e6
    style Phase3 fill:#e6f3ff
    style Phase4 fill:#e6ffe6
    style Phase5 fill:#ffffcc
    style Success fill:#99ff99
```

**Diagram: Complete Analysis Workflow for UnCrackable-Level3**

**Phase Breakdown:**

| **Phase** | **Duration** | **Primary Skills** | **Tools** |
|-----------|--------------|-------------------|-----------|
| Phase 1: Static Reconnaissance | 30-60 min | Code reading, obfuscation analysis | jadx, apktool |
| Phase 2: Dynamic Setup | 15-30 min | Environment configuration | Frida, ADB |
| Phase 3: Multi-Layer Bypass | 2-4 hours | Frida scripting, hooking | Frida, objection |
| Phase 4: Secret Extraction | 1-2 hours | DEX analysis, crypto analysis | jadx, Python |
| Phase 5: Verification | 5-10 min | Testing | APK on device |

**Sources:** [README.md:94-98]()

---

## Curriculum Integration

UnCrackable-Level3 integrates knowledge from multiple curriculum stages, making it an excellent milestone challenge for assessing comprehensive skill acquisition.

### Stage 2 Integration (Day 21-50)

| **Day** | **Topic** | **Application to Level 03** |
|---------|-----------|----------------------------|
| Day 22 | Decompile APK | Initial static analysis with jadx |
| Day 24-25 | Smali Language | Understanding obfuscated Smali code |
| Day 28-29 | Frida Hooking | Multi-layer runtime hooks |
| Day 31 | Xposed Framework | Alternative to Frida for system-level hooks |
| Day 34 | Code Obfuscation | Understanding ProGuard/R8 obfuscation |
| Day 35 | Cryptographic Analysis | Analyzing DEX decryption routine |
| Day 39 | Anti-Debugging | Understanding anti-tampering mechanisms |
| Day 40-41 | Hardening & Unpacking | DEX unpacking and memory dumping |

### Stage 3 Integration (Day 51-100)

| **Day** | **Topic** | **Application to Level 03** |
|---------|-----------|----------------------------|
| Day 60 | Deep CTF Analysis | Systematic approach to multi-layer challenges |
| Day 70 | Vulnerability Discovery | Identifying weaknesses in protection mechanisms |

**Recommended Approach:** Complete Days 21-41 before attempting UnCrackable-Level3. The challenge serves as validation that the student has mastered Stage 2 skills and is ready for Stage 3 advanced topics.

**Sources:** [README.md:45-71]()

---

## Tools and Techniques Reference

### Essential Tools

| **Tool** | **Category** | **Purpose in Level 03** | **Installation** |
|----------|--------------|------------------------|------------------|
| **jadx** | Static Analysis | Decompile obfuscated code | `apt install jadx` |
| **apktool** | Static Analysis | Extract resources and Smali | `apt install apktool` |
| **Frida** | Dynamic Instrumentation | Runtime hooking and bypass | `pip install frida-tools` |
| **frida-dexdump** | Memory Analysis | Extract loaded DEX files | `npm install -g frida-dexdump` |
| **objection** | Mobile Pentesting | Automated Frida tasks | `pip install objection` |
| **ADB** | Device Interface | Deploy and debug APK | Android SDK |

### Advanced Techniques

```mermaid
graph TB
    Techniques["Advanced Reverse Engineering Techniques"]
    
    Techniques --> T1["String Decryption Analysis"]
    Techniques --> T2["Control Flow Deobfuscation"]
    Techniques --> T3["Reflection API Tracing"]
    Techniques --> T4["Class Loader Instrumentation"]
    Techniques --> T5["Memory Forensics"]
    Techniques --> T6["Binary Diffing"]
    
    T1 --> Tool1["Frida script to log decrypted strings"]
    T2 --> Tool2["IDA Pro CFG visualization"]
    T3 --> Tool3["Java.use() hooking in Frida"]
    T4 --> Tool4["DexClassLoader hook"]
    T5 --> Tool5["Process memory dump with FRIDA-DEXDump"]
    T6 --> Tool6["Compare original vs obfuscated code"]
    
    style Techniques fill:#f9f9f9
```

**Diagram: Advanced Techniques for Level 03**

**Sources:** [README.md:111-119]()

---

## Comparison with Other Levels

| **Aspect** | **Level 01 (⭐)** | **Level 02 (⭐⭐)** | **Level 03 (⭐⭐⭐)** |
|------------|-------------------|---------------------|----------------------|
| **Primary Protection** | Root detection, simple crypto | Native code, JNI validation | Obfuscation, tampering, dynamic loading |
| **Code Visibility** | Clear class/method names | Mixed Java/Native code | Fully obfuscated identifiers |
| **Analysis Complexity** | Single-layer protection | Two-layer (Java + Native) | Multi-layer defense-in-depth |
| **Static Analysis** | Straightforward | Moderate (requires ARM knowledge) | Extremely difficult (obfuscation) |
| **Dynamic Analysis** | Simple Frida hooks | Native hooking required | Multi-stage hooking + memory dump |
| **Time to Solve** | 1-2 hours | 3-5 hours | 6-10 hours |
| **Required Skills** | Basic Frida, Smali editing | IDA Pro, ARM assembly, GDB | Memory forensics, unpacking, advanced Frida |

**Progression Logic:**
- **Level 01** → **Level 02**: Adds native layer complexity
- **Level 02** → **Level 03**: Adds obfuscation and dynamic loading
- **Level 03** → **Level 04**: Adds real-world payment logic and API security (see [Level 04: r2pay Payment App](#3.4))

**Sources:** [README.md:94-98]()

---

## Learning Outcomes

Upon successfully completing UnCrackable-Level3, students will have demonstrated mastery of:

### Technical Skills

1. **Code Obfuscation Analysis**: Ability to reverse engineer ProGuard/R8 obfuscated code
2. **Anti-Tampering Bypass**: Understanding of signature verification and integrity check bypass techniques
3. **Dynamic Code Loading**: Analysis of DexClassLoader and runtime class loading mechanisms
4. **Memory Forensics**: Extraction of runtime-loaded DEX files from process memory
5. **Multi-Layer Hooking**: Development of complex Frida scripts with multiple concurrent hooks
6. **Cryptographic Analysis**: Identification and reverse engineering of encryption algorithms

### Methodological Skills

1. **Systematic Analysis**: Breaking down complex multi-layer protections into manageable components
2. **Tool Integration**: Combining static and dynamic analysis tools for comprehensive understanding
3. **Script Development**: Writing production-quality Frida scripts for automated analysis
4. **Documentation**: Creating detailed analysis reports and proof-of-concept code

### Readiness Assessment

Successful completion of Level 03 indicates readiness for:
- Stage 3 advanced topics (Days 60-100)
- Real-world Android application security assessments
- CTF competitions at intermediate-to-advanced level
- Bug bounty programs targeting Android applications
- Professional mobile security engineering roles

**Sources:** [README.md:74-81]()

---

## Next Steps

After mastering UnCrackable-Level3:

1. **Attempt Level 04**: Progress to [Level 04: r2pay Payment App](#3.4) which introduces payment logic security and API analysis
2. **Explore Stage 3 Content**: Begin advanced curriculum topics starting at Day 60
3. **Join CTF Competitions**: Apply skills to real CTF challenges on platforms listed in [Tools and Ecosystem](#5)
4. **Contribute to Community**: Share writeups and bypass scripts on forums like 看雪论坛 and 吾爱破解
5. **Real-World Applications**: Begin analyzing production Android applications with permission from app developers or through bug bounty programs

**Sources:** [README.md:74-81](), [README.md:146-176]()

---

# Page: Level 04: r2pay Payment App (★★★★)

# Level 04: r2pay Payment App (★★★★)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crackmes/Android/Level_04/r2pay-v0.9.apk](Crackmes/Android/Level_04/r2pay-v0.9.apk)
- [Crackmes/Android/Level_04/r2pay-v1.0.apk](Crackmes/Android/Level_04/r2pay-v1.0.apk)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the expert-level r2pay payment application challenge, which represents the culmination of the AndroidReverse101 Crackme series. This challenge tests comprehensive reverse engineering skills including payment logic analysis, API security assessment, cryptographic algorithm reversal, and binary differential analysis across multiple application versions.

**Prerequisites**: This challenge requires mastery of [Stage 3: Advanced Reverse & CTF Challenges](#2.3) concepts. For foundational techniques, see [Level 01: UnCrackable-Level1](#3.1), [Level 02: UnCrackable-Level2](#3.2), and [Level 03: UnCrackable-Level3](#3.3).

**Related Topics**: For general tool usage, see [Tools and Ecosystem](#5). For Android internals referenced in this challenge, see [Android Internals Deep Dives](#4).

---

## Challenge Overview

### Background and Context

The r2pay challenge is a realistic payment application created for the radare2 CTF competition. Unlike the OWASP UnCrackable series which focuses on isolated security mechanisms, r2pay presents a complete payment system with integrated security layers including transaction validation, cryptographic signing, API authentication, and anti-tampering protections.

**Sources**: [README.md:94-98]()

### Challenge Artifacts

| Artifact | Description | Purpose |
|----------|-------------|---------|
| `r2pay-v0.9.apk` | Initial version | Baseline security implementation |
| `r2pay-v1.0.apk` | Updated version | Enhanced security mechanisms |
| Backend API | Payment server | Transaction validation endpoint |
| Documentation | CTF writeups | Community analysis resources |

### Version Differences (v0.9 vs v1.0)

```mermaid
graph LR
    subgraph "v0.9 Implementation"
        V09Payment["PaymentActivity"]
        V09Crypto["CryptoUtils"]
        V09API["ApiClient"]
        V09Validation["TransactionValidator"]
        
        V09Payment --> V09Crypto
        V09Payment --> V09API
        V09API --> V09Validation
    end
    
    subgraph "v1.0 Implementation"
        V10Payment["PaymentActivity"]
        V10Crypto["CryptoUtils<br/>(Enhanced)"]
        V10API["SecureApiClient"]
        V10Validation["TransactionValidator<br/>(Hardened)"]
        V10Native["libnative-verify.so"]
        
        V10Payment --> V10Crypto
        V10Payment --> V10API
        V10API --> V10Validation
        V10Validation --> V10Native
    end
    
    V09Crypto -.upgraded to.-> V10Crypto
    V09API -.refactored to.-> V10API
    V09Validation -.hardened to.-> V10Validation
    
    Changes["Key Changes in v1.0"]
    Changes --> C1["Native code verification"]
    Changes --> C2["Enhanced crypto algorithms"]
    Changes --> C3["Additional integrity checks"]
    Changes --> C4["Obfuscated API endpoints"]
```

**Diagram: Version Evolution and Architecture Changes**

The primary differences include:
- **Native Layer Addition**: v1.0 introduces native code verification in `libnative-verify.so`
- **Cryptographic Enhancement**: Upgraded from basic AES to hybrid AES+RSA scheme
- **API Hardening**: Obfuscated endpoint URLs and added request signing
- **Integrity Checks**: Additional checksum validation for transaction data

**Sources**: [README.md:94-98](), High-level Diagram 5

---

## Application Architecture

### Payment Transaction Flow

```mermaid
graph TB
    User["User Input<br/>Amount, Recipient"]
    
    subgraph "Client Layer (APK)"
        MainActivity["MainActivity"]
        PaymentActivity["PaymentActivity"]
        TransactionBuilder["TransactionBuilder"]
        CryptoUtils["CryptoUtils"]
        ApiClient["ApiClient / SecureApiClient"]
        SignatureValidator["SignatureValidator"]
    end
    
    subgraph "Native Layer (v1.0 only)"
        LibVerify["libnative-verify.so"]
        JNI_verify["JNI: verifyTransaction()"]
        JNI_sign["JNI: signPayload()"]
    end
    
    subgraph "Network Layer"
        SSL["SSL/TLS Connection"]
        CertPinning["Certificate Pinning"]
    end
    
    subgraph "Backend API"
        Gateway["API Gateway"]
        Validator["Transaction Validator"]
        Database["Payment DB"]
    end
    
    User --> MainActivity
    MainActivity --> PaymentActivity
    PaymentActivity --> TransactionBuilder
    TransactionBuilder --> CryptoUtils
    CryptoUtils --> SignatureValidator
    SignatureValidator --> ApiClient
    
    ApiClient --> JNI_verify
    ApiClient --> JNI_sign
    JNI_verify --> LibVerify
    JNI_sign --> LibVerify
    
    ApiClient --> SSL
    SSL --> CertPinning
    CertPinning --> Gateway
    Gateway --> Validator
    Validator --> Database
    
    Database -.Response.-> Validator
    Validator -.JSON.-> Gateway
    Gateway -.Encrypted.-> SSL
    SSL -.Callback.-> ApiClient
    ApiClient -.Status.-> PaymentActivity
```

**Diagram: Complete Payment Transaction Architecture**

**Sources**: High-level Diagram 1, Diagram 4

### Core Components and Responsibilities

| Component | Class/File | Responsibility |
|-----------|-----------|----------------|
| Payment UI | `PaymentActivity.java` | User interaction, input validation |
| Transaction Builder | `TransactionBuilder.java` | Construct payment data structures |
| Cryptography | `CryptoUtils.java` | AES encryption, RSA signing |
| API Communication | `ApiClient.java` / `SecureApiClient.java` | HTTP requests, response parsing |
| Signature Validation | `SignatureValidator.java` | Verify transaction integrity |
| Native Verification | `libnative-verify.so` | ARM native validation logic |
| Network Security | `NetworkSecurityConfig.xml` | Certificate pinning configuration |

---

## Security Mechanisms

### Multi-Layer Protection Strategy

```mermaid
graph TB
    subgraph "Layer 1: Input Validation"
        Input["User Input"]
        Format["Format Validation"]
        Range["Range Checks"]
        Sanitization["Input Sanitization"]
        
        Input --> Format
        Format --> Range
        Range --> Sanitization
    end
    
    subgraph "Layer 2: Cryptographic Protection"
        Plaintext["Transaction Data"]
        AES["AES-256 Encryption"]
        RSA["RSA-2048 Signature"]
        HMAC["HMAC Integrity Check"]
        
        Plaintext --> AES
        AES --> RSA
        RSA --> HMAC
    end
    
    subgraph "Layer 3: Native Verification"
        JavaCheck["Java Validation"]
        JNI["JNI Bridge"]
        NativeVerify["Native verifyTransaction()"]
        ARM["ARM Assembly Logic"]
        
        JavaCheck --> JNI
        JNI --> NativeVerify
        NativeVerify --> ARM
    end
    
    subgraph "Layer 4: Network Security"
        API["API Request"]
        TLS["TLS 1.3"]
        Pinning["Certificate Pinning"]
        Auth["Request Authentication"]
        
        API --> TLS
        TLS --> Pinning
        Pinning --> Auth
    end
    
    subgraph "Layer 5: Server Validation"
        Backend["Backend Validator"]
        DBCheck["Database Verification"]
        RateLimit["Rate Limiting"]
        Fraud["Fraud Detection"]
        
        Backend --> DBCheck
        DBCheck --> RateLimit
        RateLimit --> Fraud
    end
    
    Sanitization --> Plaintext
    HMAC --> JavaCheck
    ARM --> API
    Auth --> Backend
```

**Diagram: Security Layer Stack in r2pay**

**Sources**: High-level Diagram 4, [README.md:74-81]()

### Cryptographic Implementation

The r2pay application implements a hybrid cryptographic scheme:

| Mechanism | Algorithm | Key Size | Purpose |
|-----------|-----------|----------|---------|
| Symmetric Encryption | AES-256-CBC | 256-bit | Encrypt transaction payload |
| Asymmetric Signature | RSA-2048 | 2048-bit | Sign encrypted data |
| Message Authentication | HMAC-SHA256 | 256-bit | Integrity verification |
| Key Derivation | PBKDF2 | N/A | Derive encryption keys |

**Key Storage Locations**:
- Public RSA key: Embedded in `assets/keys/public.pem`
- AES key derivation salt: Hardcoded in `CryptoUtils.java`
- HMAC secret: Stored in native library (v1.0)

**Sources**: [README.md:64-65](), High-level Diagram 4

---

## Security Analysis Techniques

### Static Analysis Workflow

```mermaid
graph LR
    APK["r2pay APK"]
    
    subgraph "Decompilation"
        Jadx["jadx<br/>Java decompilation"]
        Apktool["apktool<br/>Smali extraction"]
        Baksmali["baksmali<br/>DEX disassembly"]
    end
    
    subgraph "Native Analysis"
        Ghidra["Ghidra<br/>ARM disassembly"]
        IDA["IDA Pro<br/>Binary analysis"]
        Radare2["radare2<br/>Binary inspection"]
    end
    
    subgraph "Resource Extraction"
        Assets["Assets extraction"]
        Strings["String analysis"]
        Manifest["Manifest parsing"]
    end
    
    subgraph "Code Analysis"
        JavaCode["Java source review"]
        SmaliCode["Smali modification"]
        NativeCode["Native code reverse"]
        Crypto["Crypto algorithm ID"]
    end
    
    APK --> Jadx
    APK --> Apktool
    APK --> Baksmali
    APK --> Ghidra
    APK --> IDA
    APK --> Radare2
    
    Jadx --> JavaCode
    Apktool --> Assets
    Apktool --> Manifest
    Baksmali --> SmaliCode
    Ghidra --> NativeCode
    IDA --> NativeCode
    Radare2 --> NativeCode
    
    JavaCode --> Crypto
    NativeCode --> Crypto
    Assets --> Strings
```

**Diagram: Static Analysis Tool Chain for r2pay**

**Analysis Steps**:

1. **Java Layer Analysis**: Use `jadx` to decompile `classes.dex` and identify payment logic in `PaymentActivity`, `TransactionBuilder`, and `CryptoUtils` classes
2. **Smali Inspection**: Extract Smali code with `apktool` to analyze obfuscated methods and prepare for code patching
3. **Native Library Analysis**: Use `Ghidra` or `IDA Pro` to disassemble `libnative-verify.so` and identify ARM assembly verification logic
4. **Resource Analysis**: Extract `assets/` directory to find embedded keys, configuration files, and API endpoint definitions
5. **Cryptographic Analysis**: Identify encryption algorithms, key derivation methods, and signature schemes

**Sources**: [README.md:111-119](), High-level Diagram 3

### Dynamic Analysis Techniques

```mermaid
graph TB
    subgraph "Instrumentation Layer"
        Frida["Frida Framework"]
        FridaScript["JavaScript Hooks"]
        
        Frida --> FridaScript
    end
    
    subgraph "Java Hooks"
        JavaHook1["Hook: PaymentActivity.submitPayment()"]
        JavaHook2["Hook: CryptoUtils.encrypt()"]
        JavaHook3["Hook: CryptoUtils.sign()"]
        JavaHook4["Hook: ApiClient.sendRequest()"]
        
        FridaScript --> JavaHook1
        FridaScript --> JavaHook2
        FridaScript --> JavaHook3
        FridaScript --> JavaHook4
    end
    
    subgraph "Native Hooks"
        NativeHook1["Interceptor: verifyTransaction"]
        NativeHook2["Interceptor: signPayload"]
        NativeHook3["Interceptor: strcmp/memcmp"]
        
        FridaScript --> NativeHook1
        FridaScript --> NativeHook2
        FridaScript --> NativeHook3
    end
    
    subgraph "Memory Operations"
        MemDump["Memory Dumping"]
        MemScan["Memory Scanning"]
        MemPatch["Runtime Patching"]
        
        FridaScript --> MemDump
        FridaScript --> MemScan
        FridaScript --> MemPatch
    end
    
    subgraph "Monitoring"
        Logcat["logcat Logging"]
        FileOps["File System Monitor"]
        NetMon["Network Monitor"]
        
        Frida --> Logcat
        Frida --> FileOps
        Frida --> NetMon
    end
```

**Diagram: Dynamic Analysis Framework Using Frida**

**Key Hooking Targets**:

| Hook Target | Method Signature | Purpose |
|-------------|-----------------|---------|
| Payment Submission | `PaymentActivity.submitPayment(String amount, String recipient)` | Capture transaction parameters |
| Encryption | `CryptoUtils.encrypt(byte[] data, SecretKey key)` | Extract plaintext before encryption |
| Signature Generation | `CryptoUtils.sign(byte[] data, PrivateKey key)` | Capture signing process |
| API Communication | `ApiClient.sendRequest(String endpoint, JSONObject payload)` | Intercept network requests |
| Native Verification | `libnative-verify.so!verifyTransaction` | Bypass native checks |

**Sources**: [README.md:57-62](), [README.md:113](), High-level Diagram 3

### Network Protocol Analysis

```mermaid
graph LR
    subgraph "Interception Setup"
        Device["Android Device"]
        Proxy["Burp Suite Proxy"]
        CA["CA Certificate"]
        
        Device --> CA
        Device --> Proxy
    end
    
    subgraph "Certificate Pinning Bypass"
        Frida["Frida"]
        SSLScript["SSL Unpinning Script"]
        PinningCheck["TrustManager Hook"]
        
        Frida --> SSLScript
        SSLScript --> PinningCheck
    end
    
    subgraph "Traffic Analysis"
        Request["HTTP Requests"]
        Response["HTTP Responses"]
        Repeater["Burp Repeater"]
        Intruder["Burp Intruder"]
        
        Proxy --> Request
        Proxy --> Response
        Request --> Repeater
        Request --> Intruder
    end
    
    subgraph "Protocol Reverse"
        Headers["Header Analysis"]
        Payload["Payload Structure"]
        Crypto["Crypto Parameters"]
        Endpoints["API Endpoints"]
        
        Request --> Headers
        Request --> Payload
        Payload --> Crypto
        Request --> Endpoints
    end
```

**Diagram: Network Protocol Analysis Pipeline**

**API Endpoint Structure** (Example):

```
POST /api/v1/payment/submit
Headers:
  - X-API-Key: [Derived from device ID]
  - X-Signature: [RSA signature of payload]
  - X-Timestamp: [Unix timestamp]
  - Content-Type: application/json

Body:
{
  "transaction_id": "string",
  "encrypted_data": "base64",
  "hmac": "hex"
}
```

**Analysis Approach**:
1. Install Burp Suite CA certificate on device
2. Configure device proxy settings to route through Burp
3. Use Frida to bypass certificate pinning (see [Level 01](#3.1) SSL pinning bypass)
4. Capture API requests in Burp Suite proxy
5. Analyze request/response structure and cryptographic parameters
6. Use Burp Repeater to test modified requests
7. Identify authentication mechanisms and validation logic

**Sources**: [README.md:62](), [README.md:118](), High-level Diagram 3

### Binary Differential Analysis

```mermaid
graph TB
    subgraph "APK Comparison"
        V09["r2pay-v0.9.apk"]
        V10["r2pay-v1.0.apk"]
    end
    
    subgraph "Extraction"
        Extract09["Decompile v0.9"]
        Extract10["Decompile v1.0"]
        
        V09 --> Extract09
        V10 --> Extract10
    end
    
    subgraph "Java Diff"
        JavaDiff["diff -r v0.9/java v1.0/java"]
        NewClasses["New Classes"]
        ModifiedMethods["Modified Methods"]
        DeletedCode["Removed Code"]
        
        Extract09 --> JavaDiff
        Extract10 --> JavaDiff
        JavaDiff --> NewClasses
        JavaDiff --> ModifiedMethods
        JavaDiff --> DeletedCode
    end
    
    subgraph "Native Diff"
        BinaryDiff["BinDiff / Diaphora"]
        FunctionChanges["Function Changes"]
        NewFunctions["New Functions"]
        CFGChanges["CFG Modifications"]
        
        Extract09 --> BinaryDiff
        Extract10 --> BinaryDiff
        BinaryDiff --> FunctionChanges
        BinaryDiff --> NewFunctions
        BinaryDiff --> CFGChanges
    end
    
    subgraph "Analysis Results"
        SecurityChanges["Security Enhancements"]
        VulnFixes["Vulnerability Patches"]
        NewVulns["New Attack Surface"]
        
        ModifiedMethods --> SecurityChanges
        FunctionChanges --> SecurityChanges
        DeletedCode --> VulnFixes
        NewClasses --> NewVulns
        NewFunctions --> NewVulns
    end
```

**Diagram: Version Comparison and Differential Analysis**

**Differential Analysis Steps**:

1. **Decompile Both Versions**: Use `jadx` and `apktool` to extract Java and Smali code from both APKs
2. **Directory Comparison**: Run `diff -r` on decompiled directories to identify changed files
3. **Class-Level Diff**: Use tools like `jdiff` to compare Java class structures
4. **Method-Level Diff**: Analyze specific method changes using IDEs with diff viewers
5. **Native Binary Diff**: Use IDA Pro with BinDiff plugin or Ghidra with Diaphora to compare native libraries
6. **Resource Diff**: Compare `assets/`, `res/`, and `AndroidManifest.xml` for configuration changes
7. **Security Impact Assessment**: Determine which changes affect security mechanisms

**Key Changes to Identify**:
- New security checks added in v1.0
- Patched vulnerabilities from v0.9
- Changes in cryptographic implementation
- API endpoint modifications
- New native code introduction

**Sources**: High-level Diagram 5, [README.md:94-98]()

---

## Attack Surface

### Payment Logic Vulnerabilities

```mermaid
graph TB
    subgraph "Attack Vectors"
        A1["Amount Manipulation"]
        A2["Recipient Modification"]
        A3["Transaction Replay"]
        A4["Race Conditions"]
        A5["Integer Overflow"]
    end
    
    subgraph "Exploitation Techniques"
        E1["Smali Code Patching"]
        E2["Frida Runtime Hooking"]
        E3["Memory Manipulation"]
        E4["API Request Tampering"]
    end
    
    subgraph "Target Components"
        T1["TransactionBuilder.buildTransaction()"]
        T2["PaymentActivity.validateAmount()"]
        T3["ApiClient.sendRequest()"]
        T4["TransactionValidator.verify()"]
    end
    
    A1 --> E1
    A1 --> E2
    A2 --> E1
    A2 --> E4
    A3 --> E4
    A4 --> E2
    A5 --> E3
    
    E1 --> T1
    E1 --> T2
    E2 --> T1
    E2 --> T3
    E3 --> T1
    E4 --> T3
    E4 --> T4
```

**Diagram: Payment Logic Attack Surface and Exploitation**

**Common Vulnerabilities**:

| Vulnerability Type | Location | Exploitation Method |
|-------------------|----------|---------------------|
| Insufficient Amount Validation | `PaymentActivity.java:validateAmount()` | Modify range checks in Smali |
| Missing Transaction ID Uniqueness | `TransactionBuilder.java:generateTxId()` | Replay captured transactions |
| Client-Side Balance Check | `PaymentActivity.java:checkBalance()` | Hook method to return `true` |
| Weak Signature Verification | `SignatureValidator.java:verify()` | Bypass signature checks |
| Race Condition in Submit | `PaymentActivity.java:submitPayment()` | Multiple concurrent requests |

**Sources**: [README.md:61-62](), High-level Diagram 4

### Cryptographic Implementation Analysis

The cryptographic implementation presents multiple potential weaknesses:

**Encryption Chain**:
```
[Transaction Data] 
  → AES-256-CBC Encryption (Key derived from hardcoded salt)
  → RSA-2048 Signature (Private key in assets/)
  → HMAC-SHA256 (Secret in native library)
  → Base64 Encoding
  → API Transmission
```

**Attack Approaches**:
1. **Key Extraction**: Extract hardcoded AES salt from `CryptoUtils.java` or `strings.xml`
2. **Private Key Extraction**: Locate RSA private key in `assets/keys/` or native library
3. **HMAC Secret Recovery**: Reverse native library to extract HMAC secret
4. **Algorithm Downgrade**: Patch encryption code to use weaker algorithms
5. **Crypto Hook**: Use Frida to intercept encryption/decryption operations

**Frida Hook Example Pattern** (conceptual):
```javascript
Java.perform(function() {
    var CryptoUtils = Java.use("com.r2pay.crypto.CryptoUtils");
    
    CryptoUtils.encrypt.implementation = function(data, key) {
        console.log("[+] encrypt() called");
        console.log("[+] Plaintext: " + bytesToHex(data));
        var result = this.encrypt(data, key);
        console.log("[+] Ciphertext: " + bytesToHex(result));
        return result;
    };
});
```

**Sources**: [README.md:64-65](), [README.md:57-60](), High-level Diagram 4

### API Security Assessment

```mermaid
graph LR
    subgraph "API Attack Surface"
        Auth["Authentication"]
        Authz["Authorization"]
        Crypto["Cryptography"]
        RateLimit["Rate Limiting"]
        InputVal["Input Validation"]
    end
    
    subgraph "Attack Techniques"
        T1["Token Manipulation"]
        T2["Parameter Tampering"]
        T3["Signature Forgery"]
        T4["Replay Attacks"]
        T5["Brute Force"]
    end
    
    subgraph "Bypass Methods"
        B1["Modified API Requests"]
        B2["Token Generation"]
        B3["Signature Removal"]
        B4["Timestamp Manipulation"]
        B5["Distributed Requests"]
    end
    
    Auth --> T1
    Authz --> T2
    Crypto --> T3
    RateLimit --> T4
    InputVal --> T5
    
    T1 --> B1
    T1 --> B2
    T2 --> B1
    T3 --> B3
    T4 --> B4
    T5 --> B5
```

**Diagram: API Security Attack Methodology**

**API Security Checklist**:
- [ ] Authentication token generation algorithm
- [ ] Authorization check bypass possibilities
- [ ] Request signature validation strength
- [ ] Timestamp validation and replay protection
- [ ] Rate limiting implementation
- [ ] Input validation on server side
- [ ] Error message information leakage
- [ ] API endpoint enumeration

**Sources**: [README.md:65-66](), High-level Diagram 4

---

## Recommended Tools and Approaches

### Essential Toolchain

| Tool Category | Tools | Purpose in r2pay Analysis |
|--------------|-------|--------------------------|
| Decompilation | `jadx`, `apktool`, `baksmali` | Java and Smali code extraction |
| Binary Analysis | `IDA Pro`, `Ghidra`, `radare2` | Native library reverse engineering |
| Dynamic Instrumentation | `Frida`, `Xposed Framework` | Runtime hooking and manipulation |
| Network Analysis | `Burp Suite`, `Wireshark`, `mitmproxy` | API protocol analysis |
| Debugging | `Android Studio`, `LLDB`, `GDB` | Step-through debugging |
| Differential Analysis | `BinDiff`, `Diaphora`, `diff` | Version comparison |
| Cryptanalysis | `hashcat`, `john`, `openssl` | Cryptographic analysis |

**Sources**: [README.md:111-119](), High-level Diagram 3

### Staged Attack Methodology

```mermaid
graph TB
    Stage1["Stage 1: Reconnaissance"]
    Stage2["Stage 2: Static Analysis"]
    Stage3["Stage 3: Dynamic Analysis"]
    Stage4["Stage 4: Cryptanalysis"]
    Stage5["Stage 5: API Analysis"]
    Stage6["Stage 6: Exploitation"]
    Stage7["Stage 7: Version Comparison"]
    
    Stage1 --> S1A["APK extraction"]
    Stage1 --> S1B["Component enumeration"]
    Stage1 --> S1C["Resource analysis"]
    
    Stage2 --> S2A["Java decompilation"]
    Stage2 --> S2B["Native disassembly"]
    Stage2 --> S2C["Code flow analysis"]
    
    Stage3 --> S3A["Frida hooking"]
    Stage3 --> S3B["Method tracing"]
    Stage3 --> S3C["Memory inspection"]
    
    Stage4 --> S4A["Algorithm identification"]
    Stage4 --> S4B["Key extraction"]
    Stage4 --> S4C["Signature analysis"]
    
    Stage5 --> S5A["SSL unpinning"]
    Stage5 --> S5B["Traffic capture"]
    Stage5 --> S5C["Protocol reverse"]
    
    Stage6 --> S6A["Bypass implementation"]
    Stage6 --> S6B["Payload crafting"]
    Stage6 --> S6C["Validation bypass"]
    
    Stage7 --> S7A["Binary diffing"]
    Stage7 --> S7B["Security comparison"]
    Stage7 --> S7C["Attack adaptation"]
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6
    Stage6 --> Stage7
```

**Diagram: Progressive Attack Methodology for r2pay**

**Recommended Analysis Sequence**:

1. **Reconnaissance Phase**: Extract APK, enumerate components, identify security features
2. **Static Analysis Phase**: Decompile Java code, disassemble native libraries, map application flow
3. **Dynamic Analysis Phase**: Hook key methods, trace execution, monitor runtime behavior
4. **Cryptanalysis Phase**: Identify algorithms, extract keys, analyze signature schemes
5. **API Analysis Phase**: Bypass SSL pinning, capture traffic, reverse protocol
6. **Exploitation Phase**: Implement bypasses, craft payloads, test validation
7. **Version Comparison Phase**: Diff v0.9 and v1.0, identify security changes, adapt attacks

**Sources**: [README.md:74-81](), High-level Diagram 5

---

## Learning Objectives

Upon completing the r2pay challenge, practitioners should achieve the following competencies:

### Technical Skills

| Skill Category | Specific Competencies |
|---------------|----------------------|
| **Payment Logic Analysis** | Understanding transaction validation, state management, race condition identification |
| **Cryptographic Reverse** | Algorithm identification, key extraction, signature forgery detection |
| **Native Code Analysis** | ARM assembly reverse engineering, JNI bridge analysis, native hook implementation |
| **API Security** | Protocol reverse engineering, authentication bypass, request forgery |
| **Binary Differential** | Version comparison, security delta analysis, patch identification |

### Integration with Curriculum

The r2pay challenge directly applies concepts from:

- **[Stage 1: Foundations](#2.1)**: ARM assembly understanding from Days 5-9, CPU architecture from Days 3-9
- **[Stage 2: APK Reverse Basics](#2.2)**: Smali modification (Day 24-25), Frida hooking (Day 28-29), SSL pinning bypass (Day 33), crypto reversal (Day 35)
- **[Stage 3: Advanced Reverse & CTF](#2.3)**: CTF analysis (Day 60), vulnerability discovery (Day 70), complete app reverse (Day 100)

### Complexity Progression

```mermaid
graph LR
    Level01["Level 01<br/>Basic Protections<br/>⭐"] 
    Level02["Level 02<br/>Native Code<br/>⭐⭐"]
    Level03["Level 03<br/>Obfuscation<br/>⭐⭐⭐"]
    Level04["Level 04<br/>Payment App<br/>⭐⭐⭐⭐"]
    
    Level01 -->|"+ Native Layer"| Level02
    Level02 -->|"+ Obfuscation<br/>+ Anti-Tampering"| Level03
    Level03 -->|"+ Real Business Logic<br/>+ API Security<br/>+ Multi-Version"| Level04
    
    Skills1["Root Detection<br/>Debug Detection<br/>Simple Crypto"]
    Skills2["JNI Analysis<br/>Native Hooks<br/>Binary Disassembly"]
    Skills3["Memory Dumping<br/>DEX Unpacking<br/>Multi-Layer Hooks"]
    Skills4["Payment Logic<br/>API Protocols<br/>Version Diffing<br/>Crypto Breaking"]
    
    Level01 -.requires.-> Skills1
    Level02 -.requires.-> Skills2
    Level03 -.requires.-> Skills3
    Level04 -.requires.-> Skills4
```

**Diagram: Challenge Progression and Skill Requirements**

**Sources**: High-level Diagram 5, [README.md:94-98]()

---

## Advanced Topics

### Multi-Stage Protection Bypass

The r2pay application implements defense-in-depth requiring orchestrated bypass of multiple protection layers:

**Protection Stack**:
1. **Client-Side Validation**: Input sanitization, range checks, format validation
2. **Cryptographic Layer**: AES encryption, RSA signature, HMAC verification
3. **Native Verification**: ARM-based validation in `libnative-verify.so`
4. **Network Security**: SSL/TLS, certificate pinning, request authentication
5. **Server-Side Validation**: Backend verification, database consistency checks

**Bypass Strategy**:
- Layer 1: Patch Smali code or hook Java validation methods
- Layer 2: Extract keys and forge signatures
- Layer 3: Hook native functions or patch ARM assembly
- Layer 4: Frida SSL unpinning scripts
- Layer 5: Craft valid API requests mimicking legitimate transactions

**Sources**: High-level Diagram 4, [README.md:68-70]()

### Real-World Application

The r2pay challenge simulates real-world payment application security, providing practical experience for:

- **Bug Bounty Programs**: Payment logic vulnerabilities are high-value targets on platforms like HackerOne and Bugcrowd
- **Security Audits**: Financial app penetration testing requires similar analysis techniques
- **Compliance Testing**: PCI-DSS and financial regulatory compliance validation
- **Threat Modeling**: Understanding attacker methodologies for payment systems

**Career Preparation**: Completing this challenge prepares practitioners for professional roles in mobile application security testing, particularly in fintech domains.

**Sources**: [README.md:168-176](), High-level Diagram 6

---

## Summary

The r2pay payment application represents the apex of the AndroidReverse101 Crackme series, combining payment logic security, cryptographic implementation, native code analysis, API protocol reverse engineering, and version comparison techniques. This expert-level challenge requires mastery of all concepts from [Stage 1](#2.1), [Stage 2](#2.2), and [Stage 3](#2.3), providing comprehensive preparation for professional Android security analysis and CTF competitions.

**Key Takeaways**:
- Multi-layer security requires orchestrated bypass strategies
- Payment applications present unique attack surfaces beyond traditional app protections
- Version comparison reveals security evolution and new attack vectors
- Real-world payment systems require comprehensive security analysis spanning all application layers

**Next Steps**: After completing r2pay, practitioners should explore [external CTF platforms](#5) and [bug bounty programs](#5) to apply learned techniques in competitive and professional contexts.

**Sources**: [README.md:1-196](), High-level Diagrams 1-6

---

# Page: Android Internals Deep Dives

# Android Internals Deep Dives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose**: This section provides comprehensive technical deep-dives into Android's internal architecture and low-level mechanisms. These topics form the foundational knowledge required for effective Android reverse engineering, covering runtime execution models, process lifecycle, security enforcement, data storage, and assembly-level programming. 

**Scope**: The material covered includes Dalvik VM vs ART Runtime ([4.1](#4.1)), Android Process Management ([4.2](#4.2)), Android Permission System ([4.3](#4.3)), Android Application Storage Architecture ([4.4](#4.4)), and ARM Assembly Programming ([4.5](#4.5)). These topics correspond to Days 10-15 of the Stage 1 curriculum. For practical application of these concepts, see Stage 2: APK Reverse Engineering Basics ([2.2](#2.2)). For the complete learning progression, see Learning Curriculum ([2](#2)).

---

## Overview of Android Internal Systems

Android's internal architecture consists of multiple interconnected layers, each critical for reverse engineering analysis. Understanding these systems enables precise manipulation of application behavior, security bypass, and vulnerability discovery.

### Core System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APK["APK Package<br/>/data/app/"]
        DEX["DEX Bytecode<br/>classes.dex"]
        Native["Native Libraries<br/>lib/armeabi-v7a/"]
    end
    
    subgraph "Runtime Layer"
        ART["ART Runtime<br/>Android 5.0+"]
        Dalvik["Dalvik VM<br/>Android 4.4-"]
        DexOpt["dex2oat<br/>AOT Compilation"]
        OAT["OAT Files<br/>/data/dalvik-cache/"]
    end
    
    subgraph "Process Management Layer"
        Zygote["Zygote Process<br/>init.zygote"]
        SystemServer["System Server<br/>AMS, PMS, WMS"]
        AppProcess["App Process<br/>app_process"]
        LMK["Low Memory Killer<br/>OOM Adjuster"]
    end
    
    subgraph "Security Layer"
        Permissions["Permission System<br/>AndroidManifest.xml"]
        SELinux["SELinux<br/>MAC Enforcement"]
        Sandbox["App Sandbox<br/>/data/data/pkg/"]
    end
    
    subgraph "Storage Layer"
        InternalStorage["/data/data/pkg/files/"]
        SharedPrefs["/data/data/pkg/shared_prefs/"]
        SQLiteDB["/data/data/pkg/databases/"]
        ExternalStorage["/sdcard/Android/data/pkg/"]
    end
    
    subgraph "Native Layer"
        ARM32["ARMv7 Instructions<br/>32-bit"]
        ARM64["ARMv8 Instructions<br/>64-bit"]
        JNI["JNI Bridge<br/>Java_*"]
        SO["ELF Shared Objects<br/>.so files"]
    end
    
    APK --> DEX
    APK --> Native
    DEX --> ART
    DEX --> Dalvik
    ART --> DexOpt
    DexOpt --> OAT
    
    Zygote --> SystemServer
    Zygote --> AppProcess
    SystemServer --> LMK
    
    AppProcess --> ART
    AppProcess --> Permissions
    AppProcess --> Sandbox
    
    Sandbox --> InternalStorage
    Sandbox --> SharedPrefs
    Sandbox --> SQLiteDB
    Sandbox --> ExternalStorage
    
    Native --> ARM32
    Native --> ARM64
    Native --> JNI
    Native --> SO
    
    ART -.executes.-> Native
    Permissions -.enforces.-> SELinux
```

**Sources**: 
- [README.md:17-42]() (Stage 1 curriculum structure)
- [README.md:31]() (Day 10: Dalvik vs ART Runtime)
- [README.md:32]() (Day 11: Android Process Management)
- [README.md:33]() (Day 12: Android Permission Mechanism)
- [README.md:34]() (Day 13: Android APP Directory Structure)

---

## Runtime Execution Models

Android applications execute through two distinct runtime environments: **Dalvik VM** (legacy) and **ART Runtime** (modern). Understanding these execution models is critical for reverse engineering because they determine DEX bytecode structure, compilation artifacts, and hooking strategies.

### Dalvik vs ART Comparison

| Aspect | Dalvik VM | ART Runtime |
|--------|-----------|-------------|
| **Android Version** | Android 4.4 and earlier | Android 5.0+ |
| **Execution Mode** | JIT (Just-In-Time) | AOT (Ahead-Of-Time) |
| **Bytecode Format** | DEX (Dalvik Executable) | DEX → OAT |
| **Compilation Time** | Runtime interpretation + selective JIT | Installation-time full AOT |
| **Memory Efficiency** | Lower (interpreted overhead) | Higher (native code) |
| **Startup Performance** | Slower (runtime compilation) | Faster (pre-compiled) |
| **Disk Space** | Lower (no pre-compiled code) | Higher (OAT files in `/data/dalvik-cache/`) |
| **Reverse Engineering** | Direct DEX analysis | Requires OAT unpacking |
| **Debugging Tools** | `baksmali`, `smali` | `oatdump`, `dexdump` |

### Execution Flow Diagram

```mermaid
graph LR
    subgraph "Dalvik Execution"
        JavaCode1["Java/Kotlin<br/>Source Code"]
        DEX1["classes.dex<br/>DEX Bytecode"]
        DalvikVM["Dalvik VM<br/>Interpreter + JIT"]
        NativeCode1["ARM Machine Code<br/>JIT Compiled"]
    end
    
    subgraph "ART Execution"
        JavaCode2["Java/Kotlin<br/>Source Code"]
        DEX2["classes.dex<br/>DEX Bytecode"]
        Dex2Oat["dex2oat<br/>AOT Compiler"]
        OATFile["*.oat<br/>ELF Format"]
        ARTRuntime["ART Runtime<br/>Direct Execution"]
    end
    
    JavaCode1 --> DEX1
    DEX1 --> DalvikVM
    DalvikVM --> NativeCode1
    
    JavaCode2 --> DEX2
    DEX2 --> Dex2Oat
    Dex2Oat --> OATFile
    OATFile --> ARTRuntime
```

**Key Reverse Engineering Implications**:

- **Dalvik**: DEX files are directly interpretable. Tools like `baksmali` can decompile to Smali assembly. Dynamic hooking with Frida targets DEX methods directly.
- **ART**: DEX files are compiled to OAT format at installation. Requires additional steps to extract and analyze native code. Tools like `oatdump` inspect OAT structure.

**Sources**: 
- [README.md:31]() (Day 10: Dalvik vs ART Runtime reference)

---

## Process Lifecycle and Management

Android's process management system, centered around the **Zygote process**, is fundamental to understanding application startup, memory management, and security isolation. Reverse engineers must understand this architecture to properly attach debuggers, inject code, and analyze runtime behavior.

### Zygote Process Architecture

```mermaid
graph TD
    Init["init<br/>PID 1"]
    
    Init --> Zygote["zygote<br/>App Process Template"]
    Init --> SystemServer["system_server<br/>Core Services"]
    
    Zygote --> Preload["Preloaded Resources<br/>Framework Classes<br/>System Libraries"]
    
    Zygote --> AppProcess1["App Process 1<br/>com.example.app1"]
    Zygote --> AppProcess2["App Process 2<br/>com.example.app2"]
    Zygote --> AppProcess3["App Process 3<br/>com.example.app3"]
    
    SystemServer --> AMS["ActivityManagerService<br/>Process Management"]
    SystemServer --> PMS["PackageManagerService<br/>Package Installation"]
    SystemServer --> WMS["WindowManagerService<br/>Display Management"]
    
    AMS --> OOMAdj["OOM Adjuster<br/>Process Priority"]
    AMS --> LMK["Low Memory Killer<br/>Process Termination"]
    
    AppProcess1 --> Sandbox1["/data/data/com.example.app1/"]
    AppProcess2 --> Sandbox2["/data/data/com.example.app2/"]
    AppProcess3 --> Sandbox3["/data/data/com.example.app3/"]
```

### Process Priority Levels

| Priority Level | OOM Adj Value | Description | Kill Likelihood |
|----------------|---------------|-------------|-----------------|
| **Foreground** | 0 | Currently interacting with user | Very Low |
| **Visible** | 100 | Visible but not foreground | Low |
| **Service** | 300-500 | Running background service | Medium |
| **Cached (Empty)** | 900+ | Not running active components | High |

**Reverse Engineering Commands**:

```bash
# View all running processes
adb shell ps | grep <package_name>

# Get process priority (OOM adj)
adb shell cat /proc/<PID>/oom_adj

# Attach Frida to process
frida -U -n <package_name>

# Monitor process lifecycle
adb logcat | grep ActivityManager
```

**Sources**: 
- [README.md:32]() (Day 11: Android Process Management reference)

---

## Permission System Architecture

Android's permission system implements multi-layered access control through manifest declarations, runtime checks, and SELinux enforcement. Understanding permission mechanisms is critical for bypassing security restrictions and analyzing application attack surfaces.

### Permission Classification

```mermaid
graph TB
    Permissions["Android Permissions"]
    
    Permissions --> Normal["Normal Permissions<br/>Auto-granted at install"]
    Permissions --> Dangerous["Dangerous Permissions<br/>Runtime user approval"]
    Permissions --> Signature["Signature Permissions<br/>Same developer signature"]
    Permissions --> Special["Special Permissions<br/>System-level access"]
    
    Normal --> NormalExamples["INTERNET<br/>ACCESS_NETWORK_STATE<br/>VIBRATE"]
    
    Dangerous --> DangerousGroups["Permission Groups"]
    DangerousGroups --> Camera["CAMERA"]
    DangerousGroups --> Location["ACCESS_FINE_LOCATION<br/>ACCESS_COARSE_LOCATION"]
    DangerousGroups --> Storage["READ_EXTERNAL_STORAGE<br/>WRITE_EXTERNAL_STORAGE"]
    DangerousGroups --> Contacts["READ_CONTACTS<br/>WRITE_CONTACTS"]
    
    Signature --> SignatureExamples["BIND_VPN_SERVICE<br/>BIND_ACCESSIBILITY_SERVICE"]
    
    Special --> SpecialExamples["SYSTEM_ALERT_WINDOW<br/>WRITE_SETTINGS<br/>REQUEST_INSTALL_PACKAGES"]
```

### Permission Request Flow

```mermaid
sequenceDiagram
    participant App
    participant AndroidManifest["AndroidManifest.xml"]
    participant PMS["PackageManagerService"]
    participant AMS["ActivityManagerService"]
    participant User
    
    App->>AndroidManifest: Declare permission<br/>&lt;uses-permission&gt;
    AndroidManifest->>PMS: Parse at install time
    
    alt Normal Permission
        PMS->>PMS: Auto-grant
    else Dangerous Permission
        App->>AMS: requestPermissions()
        AMS->>User: Show permission dialog
        User->>AMS: Grant/Deny
        AMS->>App: onRequestPermissionsResult()
    end
    
    App->>PMS: checkSelfPermission()
    PMS->>App: PERMISSION_GRANTED/DENIED
```

### Permission Bypass Techniques

| Technique | Tool | Target | Difficulty |
|-----------|------|--------|------------|
| **Manifest Modification** | APKTool | `AndroidManifest.xml` | Low |
| **Runtime Hook** | Frida/Xposed | `checkSelfPermission()` | Medium |
| **SELinux Policy Patch** | Custom ROM | `sepolicy` | High |
| **Process Injection** | Frida | System processes | High |

**Example Frida Hook for Permission Bypass**:

```javascript
// Hook checkSelfPermission to always return GRANTED
Java.perform(function() {
    var Context = Java.use("android.content.Context");
    Context.checkSelfPermission.implementation = function(permission) {
        console.log("[+] checkSelfPermission called for: " + permission);
        return 0; // PackageManager.PERMISSION_GRANTED
    };
});
```

**Sources**: 
- [README.md:33]() (Day 12: Android Permission Mechanism reference)

---

## Storage Architecture and Data Persistence

Android applications store data in multiple locations with varying security boundaries. Understanding storage architecture is essential for data extraction, configuration manipulation, and vulnerability discovery.

### Application Storage Hierarchy

```mermaid
graph TB
    AppStorage["Application Storage"]
    
    AppStorage --> InternalPrivate["/data/data/pkg/<br/>Internal Private Storage"]
    AppStorage --> ExternalShared["/sdcard/Android/data/pkg/<br/>External Shared Storage"]
    
    InternalPrivate --> Files["/files/<br/>Application Files"]
    InternalPrivate --> Cache["/cache/<br/>Temporary Cache"]
    InternalPrivate --> SharedPrefs["/shared_prefs/<br/>XML Key-Value Store"]
    InternalPrivate --> Databases["/databases/<br/>SQLite Databases"]
    InternalPrivate --> CodeCache["/code_cache/<br/>Compiled Code"]
    InternalPrivate --> Lib["/lib/<br/>Native Libraries"]
    
    Files --> FilesContent["User documents<br/>Downloaded data<br/>Logs"]
    
    SharedPrefs --> PrefsContent["*.xml<br/>Preferences<br/>Settings<br/>Tokens"]
    
    Databases --> DBContent["*.db<br/>User data<br/>Application state<br/>Cached content"]
    
    ExternalShared --> ExternalFiles["/files/<br/>Public Files"]
    ExternalShared --> ExternalCache["/cache/<br/>Public Cache"]
```

### Storage Access Control

| Storage Location | Path Pattern | Permissions | Root Required | ADB Access |
|------------------|--------------|-------------|---------------|------------|
| **Internal Files** | `/data/data/pkg/files/` | App UID only | Yes | Yes (with run-as) |
| **Shared Preferences** | `/data/data/pkg/shared_prefs/` | App UID only | Yes | Yes (with run-as) |
| **SQLite Databases** | `/data/data/pkg/databases/` | App UID only | Yes | Yes (with run-as) |
| **External Storage** | `/sdcard/Android/data/pkg/` | Public read (varies) | No | Yes |

### Data Extraction Commands

```bash
# Extract entire app data directory (requires root)
adb shell su -c "tar -czf /sdcard/app_data.tar.gz /data/data/com.example.app/"
adb pull /sdcard/app_data.tar.gz

# Extract specific database (non-root, debuggable app)
adb shell run-as com.example.app cat databases/app.db > app.db

# View SharedPreferences
adb shell run-as com.example.app cat shared_prefs/settings.xml

# SQLite database analysis
adb shell
su
sqlite3 /data/data/com.example.app/databases/app.db
.tables
.schema table_name
SELECT * FROM table_name;
```

**Sources**: 
- [README.md:34]() (Day 13: Android APP Directory Structure reference)

---

## ARM Assembly and Native Code Analysis

Android applications frequently use native code (`.so` libraries) for performance-critical operations and security-sensitive logic. Understanding ARM assembly is essential for analyzing JNI methods, bypassing native protections, and reverse engineering cryptographic implementations.

### ARM Architecture Overview

```mermaid
graph LR
    subgraph "ARM32 (ARMv7)"
        Registers32["Registers<br/>R0-R12: General<br/>R13/SP: Stack Pointer<br/>R14/LR: Link Register<br/>R15/PC: Program Counter"]
        
        Instructions32["Common Instructions<br/>MOV: Move data<br/>ADD/SUB: Arithmetic<br/>LDR/STR: Load/Store<br/>BL/BX: Branch/Call"]
    end
    
    subgraph "ARM64 (ARMv8)"
        Registers64["Registers<br/>X0-X30: 64-bit<br/>W0-W30: 32-bit<br/>SP: Stack Pointer<br/>LR: Link Register<br/>PC: Program Counter"]
        
        Instructions64["Common Instructions<br/>MOV: Move data<br/>ADD/SUB: Arithmetic<br/>LDR/STR: Load/Store<br/>BL/BR: Branch/Call"]
    end
    
    JavaLayer["Java/Kotlin Layer<br/>DEX Bytecode"]
    JNI["JNI Interface<br/>Java_*_native()"]
    
    JavaLayer --> JNI
    JNI --> ARM32
    JNI --> ARM64
```

### ARM Instruction Reference Table

| Instruction | Syntax | Purpose | Example |
|-------------|--------|---------|---------|
| **MOV** | `MOV Rd, Op2` | Move data to register | `MOV R0, #0x10` |
| **ADD** | `ADD Rd, Rn, Op2` | Addition | `ADD R0, R1, R2` |
| **SUB** | `SUB Rd, Rn, Op2` | Subtraction | `SUB R0, R1, #5` |
| **LDR** | `LDR Rd, [Rn]` | Load from memory | `LDR R0, [R1]` |
| **STR** | `STR Rd, [Rn]` | Store to memory | `STR R0, [R1]` |
| **BL** | `BL label` | Branch with link (call) | `BL function` |
| **BX** | `BX Rn` | Branch and exchange | `BX LR` (return) |
| **CMP** | `CMP Rn, Op2` | Compare (sets flags) | `CMP R0, #0` |
| **B.EQ** | `B.EQ label` | Branch if equal | `B.EQ skip` |

### Native Code Analysis Workflow

```mermaid
graph TD
    SO["libname.so<br/>Native Library"]
    
    SO --> StaticAnalysis["Static Analysis"]
    SO --> DynamicAnalysis["Dynamic Analysis"]
    
    StaticAnalysis --> ReadELF["readelf<br/>ELF header analysis"]
    StaticAnalysis --> IDA["IDA Pro/Ghidra<br/>Disassembly"]
    StaticAnalysis --> Strings["strings<br/>Extract literals"]
    
    DynamicAnalysis --> Frida["Frida<br/>Interceptor.attach()"]
    DynamicAnalysis --> GDB["GDB/LLDB<br/>Breakpoint debugging"]
    DynamicAnalysis --> Strace["strace<br/>System call trace"]
    
    ReadELF --> Exports["Exported Functions<br/>JNI_OnLoad<br/>Java_*"]
    IDA --> DecompiledC["Decompiled C Code<br/>Function logic"]
    Frida --> RuntimeHook["Runtime Hooking<br/>Argument/Return modification"]
    GDB --> MemoryDump["Memory Inspection<br/>Register values"]
```

### JNI Method Naming Convention

JNI methods follow strict naming: `Java_<package>_<class>_<method>`

**Example**:
```c
// Native method declaration in Java
package com.example.app;
public native String decrypt(String encryptedData);

// Corresponding JNI implementation in C/C++
JNIEXPORT jstring JNICALL
Java_com_example_app_MainActivity_decrypt(JNIEnv *env, jobject thiz, jstring encrypted_data) {
    // Implementation
}
```

**Frida Hook for Native Function**:

```javascript
// Hook native function
Interceptor.attach(Module.findExportByName("libnative.so", "Java_com_example_app_MainActivity_decrypt"), {
    onEnter: function(args) {
        console.log("[+] decrypt() called");
        console.log("    Encrypted: " + Java.vm.getEnv().getStringUtfChars(args[2], null).readCString());
    },
    onLeave: function(retval) {
        var result = Java.vm.getEnv().getStringUtfChars(retval, null).readCString();
        console.log("    Decrypted: " + result);
    }
});
```

**Sources**: 
- [README.md:27-29]() (Day 6-8: ARM assembly and function calling)
- [README.md:36]() (Day 15: ARM Assembly Experiment reference)

---

## Knowledge Integration Map

The Android internal systems covered in this section form an interconnected knowledge graph. Mastery of one area enhances understanding of others.

```mermaid
graph TB
    Runtime["Runtime Execution<br/>Dalvik/ART<br/>Section 4.1"]
    
    Process["Process Management<br/>Zygote/System Server<br/>Section 4.2"]
    
    Permissions["Permission System<br/>Manifest/SELinux<br/>Section 4.3"]
    
    Storage["Storage Architecture<br/>/data/data/<br/>Section 4.4"]
    
    Assembly["ARM Assembly<br/>Native Code<br/>Section 4.5"]
    
    Runtime -.compiles to.-> Assembly
    Runtime -.executes in.-> Process
    
    Process -.enforces.-> Permissions
    Process -.isolates.-> Storage
    
    Permissions -.protects.-> Storage
    
    Assembly -.accesses.-> Storage
    Assembly -.runs in.-> Process
    
    Stage2["Stage 2 Application<br/>APK Reverse Basics<br/>Section 2.2"]
    
    Runtime --> Stage2
    Process --> Stage2
    Permissions --> Stage2
    Storage --> Stage2
    Assembly --> Stage2
```

### Topic Dependencies for Reverse Engineering Tasks

| Task | Required Knowledge | Relevant Sections |
|------|-------------------|-------------------|
| **Hook Java Methods** | Runtime execution model, process attachment | [4.1](#4.1), [4.2](#4.2) |
| **Bypass Permission Checks** | Permission system, Frida hooking | [4.3](#4.3), [4.1](#4.1) |
| **Extract Encrypted Data** | Storage architecture, ADB access | [4.4](#4.4), [4.2](#4.2) |
| **Reverse Native Crypto** | ARM assembly, JNI analysis | [4.5](#4.5), [4.1](#4.1) |
| **Unpack Protected APK** | ART compilation, OAT format | [4.1](#4.1), [4.5](#4.5) |
| **Analyze Process Memory** | Process management, memory layout | [4.2](#4.2), [4.5](#4.5) |

**Sources**: 
- [README.md:17-42]() (Stage 1 curriculum overview)
- [README.md:45-71]() (Stage 2 curriculum showing application)

---

## Curriculum Integration

These Android internals topics form the foundation for the progression through the 100-day curriculum:

**Stage 1 Foundation (Days 10-15)**: Deep-dive material in this section
- Day 10: [Dalvik vs ART Runtime](#4.1)
- Day 11: [Android Process Management](#4.2)
- Day 12: [Android Permission Mechanism](#4.3)
- Day 13: [Android APP Directory Structure](#4.4)
- Day 15: [ARM Assembly Experiment](#4.5)

**Stage 2 Application (Days 21-50)**: Practical application of internals knowledge
- Day 22: Decompile APK (requires runtime understanding)
- Day 24-25: Smali Language (requires DEX/ART knowledge)
- Day 28-29: Frida Hooking (requires process/runtime knowledge)
- Day 30: JNI Analysis (requires ARM assembly knowledge)
- Day 32: Crack VIP (applies permission/storage knowledge)

**Stage 3 Mastery (Days 51-100)**: Advanced synthesis
- Day 60: CTF Challenges (combines all internals knowledge)
- Day 70: Vulnerability Discovery (deep system understanding)
- Day 100: Complete APP Reverse (full stack mastery)

For detailed curriculum progression, see [Learning Curriculum](#2). For hands-on application of these concepts, see [Crackme Challenges](#3).

**Sources**: 
- [README.md:17-82]() (Complete curriculum structure)

---

# Page: Dalvik VM vs ART Runtime

# Dalvik VM vs ART Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical explanation of Android runtime environments: **Dalvik VM** and **ART (Android Runtime)**. It covers their architectural differences, execution methods (interpreted, JIT, AOT), file format specifications (DEX, OAT), performance characteristics, and implications for reverse engineering analysis.

For information about Android process management and lifecycle, see [Android Process Management](#4.2). For details on APK structure and loading mechanisms, see [Stage 1: Computer Foundations](#2.1).

**Sources:** [README.md:31](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:1-8]()

---

## Android Runtime Evolution

Android applications written in Java/Kotlin are compiled to **DEX (Dalvik Executable)** bytecode format. The runtime environment executing this bytecode has evolved through two major implementations:

| Runtime | Active Period | Primary Execution Method | Architecture Type |
|---------|--------------|-------------------------|-------------------|
| **Dalvik VM** | Android 2.2 - 4.4 | Interpreted + JIT compilation | Register-based VM |
| **ART Runtime** | Android 5.0+ | AOT + JIT compilation | Native compilation |

Dalvik VM operated similarly to traditional JVMs, interpreting bytecode at runtime with optional JIT optimization. ART introduced **AOT (Ahead-of-Time) compilation** at application installation, pre-compiling DEX bytecode to native machine code for improved performance.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:12-24]()

---

## Architecture Comparison

### Execution Flow Diagram

```mermaid
graph TB
    subgraph Dalvik["Dalvik VM (Android 2.2-4.4)"]
        DEX1["classes.dex<br/>DEX Bytecode"]
        Interpreter["Dalvik Interpreter<br/>Register-based"]
        JIT1["JIT Compiler<br/>(Optional)"]
        NativeCode1["Native Machine Code<br/>(Hotspot only)"]
        
        DEX1 --> Interpreter
        Interpreter --> JIT1
        JIT1 --> NativeCode1
        Interpreter -.runtime execution.-> CPU1["CPU Execution"]
        NativeCode1 --> CPU1
    end
    
    subgraph ART["ART Runtime (Android 5.0+)"]
        DEX2["classes.dex<br/>DEX Bytecode"]
        AOT["dex2oat Compiler<br/>(Install-time)"]
        OAT["base.odex/base.oat<br/>Native Machine Code"]
        JIT2["Profile-guided JIT<br/>(Android 7.0+)"]
        
        DEX2 -->|Installation| AOT
        AOT --> OAT
        OAT --> CPU2["CPU Execution"]
        OAT -.runtime profiling.-> JIT2
        JIT2 -.optimize hotspots.-> OAT
    end
    
    APK["APK Package"] --> DEX1
    APK --> DEX2
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:27-37](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:64-81]()

---

## Dalvik VM Architecture

### Register-Based Bytecode Design

Dalvik VM uses a **register-based architecture** rather than stack-based architecture used by standard JVM. This design reduces the number of instructions required for operations and is better suited for resource-constrained mobile devices.

**DEX File Format:** Dalvik bytecode is stored in `.dex` files with a compact structure optimized for mobile execution:

```mermaid
graph LR
    DEX["classes.dex"]
    
    DEX --> Header["Header Section<br/>magic: dex\\n035<br/>file_size, checksum"]
    DEX --> StringIds["String IDs<br/>string_ids_size<br/>string_ids_off"]
    DEX --> TypeIds["Type IDs<br/>type_ids_size<br/>type_ids_off"]
    DEX --> ProtoIds["Prototype IDs<br/>proto_ids_size<br/>proto_ids_off"]
    DEX --> FieldIds["Field IDs<br/>field_ids_size<br/>field_ids_off"]
    DEX --> MethodIds["Method IDs<br/>method_ids_size<br/>method_ids_off"]
    DEX --> ClassDefs["Class Definitions<br/>class_defs_size<br/>class_defs_off"]
    DEX --> Data["Data Section<br/>class data, code, debug info"]
```

### Dalvik Bytecode Analysis Commands

The `dexdump` tool parses DEX file structure:

```bash
dexdump classes.dex
```

The `baksmali` disassembler converts DEX bytecode to human-readable Smali assembly:

```bash
baksmali d classes.dex -o output/
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:40-61]()

---

## ART Runtime Architecture

### AOT Compilation Process

ART performs **Ahead-of-Time compilation** during application installation via the `dex2oat` compiler. This process transforms DEX bytecode into native machine code stored in `.oat` or `.odex` files:

```mermaid
graph TB
    Install["App Installation"]
    
    Install --> Extract["Extract APK<br/>/data/app/pkg-1/base.apk"]
    Extract --> DEX["Extract DEX<br/>classes.dex"]
    DEX --> dex2oat["dex2oat Compiler"]
    dex2oat --> OAT["Generate OAT<br/>/data/app/pkg-1/oat/arm64/base.odex"]
    dex2oat --> VDEX["Generate VDEX<br/>/data/app/pkg-1/oat/arm64/base.vdex"]
    
    OAT --> Cache["/data/dalvik-cache/<br/>arm64/data@app@pkg-1@base.apk@classes.dex"]
    
    Runtime["App Runtime Execution"]
    Cache --> Runtime
    OAT --> Runtime
```

**OAT File Locations:**

| File Type | Location | Purpose |
|-----------|----------|---------|
| `.odex` | `/data/app/[pkg]/oat/[arch]/base.odex` | Optimized DEX with native code |
| `.vdex` | `/data/app/[pkg]/oat/[arch]/base.vdex` | Verified DEX metadata |
| Cache | `/data/dalvik-cache/[arch]/` | System-wide cached compilations |

### Hybrid JIT/AOT Model (Android 7.0+)

Android 7.0 introduced a hybrid approach combining AOT and JIT compilation:

1. **Initial execution:** Quick installation with minimal AOT compilation
2. **Runtime profiling:** Profile-guided JIT identifies "hot" code paths
3. **Background optimization:** Device idle time triggers AOT compilation of hot methods
4. **Persistent optimization:** Compiled profiles persist across reboots

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:64-81]()

---

## Performance and Resource Characteristics

### Comparative Analysis

| Characteristic | Dalvik VM | ART Runtime |
|---------------|-----------|-------------|
| **Code Execution** | Interpreted + JIT | AOT + Profile-guided JIT |
| **Installation Time** | Fast (no compilation) | Slower (AOT compilation required) |
| **Runtime Performance** | Lower (repeated interpretation) | Higher (native code execution) |
| **Memory Usage** | Lower (load bytecode on-demand) | Higher (stores OAT files) |
| **Battery Consumption** | Higher (repeated compilation) | Lower (reduced runtime overhead) |
| **Garbage Collection** | Stop-the-world GC | Concurrent/generational GC |
| **Storage Space** | Lower (DEX only) | Higher (DEX + OAT/ODEX files) |

### Garbage Collection Evolution

Dalvik VM used a **stop-the-world** mark-and-sweep garbage collector that would pause application execution, causing UI jank. ART implements **concurrent garbage collection** with generational collection strategies, significantly reducing pause times and improving UI smoothness.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:27-37]()

---

## Reverse Engineering Implications

### Analysis Method Comparison

```mermaid
graph TB
    subgraph Dalvik_RE["Dalvik VM Reverse Engineering"]
        D_APK["APK Package"]
        D_Unpack["apktool d app.apk"]
        D_DEX["classes.dex<br/>Readable Bytecode"]
        D_Smali["Smali Assembly<br/>Human-readable"]
        D_Modify["Modify Smali<br/>vim MainActivity.smali"]
        D_Repack["apktool b app"]
        D_Sign["jarsigner"]
        
        D_APK --> D_Unpack
        D_Unpack --> D_DEX
        D_DEX --> D_Smali
        D_Smali --> D_Modify
        D_Modify --> D_Repack
        D_Repack --> D_Sign
    end
    
    subgraph ART_RE["ART Runtime Reverse Engineering"]
        A_APK["APK Package"]
        A_Extract["Extract OAT<br/>dd if=/data/app/pkg/oat/"]
        A_OAT["base.odex<br/>Native Machine Code"]
        A_Dump["oatdump --oat-file="]
        A_Disasm["ARM64 Assembly<br/>Harder to analyze"]
        A_Dynamic["Dynamic Hooking<br/>Frida/Xposed"]
        A_Hook["Hook Native Functions<br/>Interceptor.attach"]
        
        A_APK --> A_Extract
        A_Extract --> A_OAT
        A_OAT --> A_Dump
        A_Dump --> A_Disasm
        A_OAT --> A_Dynamic
        A_Dynamic --> A_Hook
    end
```

### Dalvik VM Reverse Engineering Workflow

Dalvik-based applications can be statically modified by decompiling to Smali, editing the assembly, and repackaging:

```bash
# Decompile APK
apktool d myapp.apk

# Edit Smali code
vim smali/com/example/MainActivity.smali

# Repackage
apktool b myapp

# Sign
jarsigner -verbose -keystore my.keystore myapp/dist/myapp.apk alias_name
```

**Tools:** `apktool`, `baksmali`, `smali`, `jarsigner`

### ART Runtime Reverse Engineering Workflow

ART applications execute native code from OAT files, requiring different analysis approaches:

1. **Static Analysis:** Extract and analyze OAT files

```bash
# Locate OAT file
adb shell ls /data/app/com.example-1/oat/arm64/

# Extract OAT file
adb pull /data/app/com.example-1/oat/arm64/base.odex

# Dump OAT contents
oatdump --oat-file=base.odex
```

2. **Dynamic Analysis:** Use runtime hooking frameworks

```javascript
// Frida hook example for ART runtime
Interceptor.attach(Module.findExportByName(null, 'open'), {
    onEnter: function(args) {
        console.log('open() called with: ' + Memory.readUtf8String(args[0]));
    }
});
```

**Tools:** `oatdump`, `Frida`, `GDB`, `IDA Pro`

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:84-108](), [README.md:112-113]()

---

## Runtime Detection and Analysis

### Device Runtime Identification

Determine which runtime a device uses:

```bash
# Check runtime library
adb shell getprop persist.sys.dalvik.vm.lib.2
# Output: libart.so (ART) or libdvm.so (Dalvik)

# Check execution mode
adb shell getprop dalvik.vm.execution-mode
# Output: jit, aot, or interpreter
```

### OAT Cache Inspection

Examine compiled OAT files on device:

```bash
# List dalvik-cache directory
adb shell ls /data/dalvik-cache/arm64/

# Example output:
# system@framework@boot.art
# system@framework@boot.oat
# data@app@com.example-1@base.apk@classes.dex
```

### DEX File Structure Analysis

Analyze DEX file metadata:

```bash
dexdump classes.dex
```

Example output structure:

```
Dex file version 035
magic: dex\n035\0
checksum: 0x12345678
signature: a1b2c3d4...
file_size: 1234567
header_size: 112
endian_tag: 0x12345678
link_size: 0
link_off: 0
map_off: 123456
string_ids_size: 5432
string_ids_off: 112
type_ids_size: 1234
type_ids_off: 23456
proto_ids_size: 987
proto_ids_off: 34567
field_ids_size: 2345
field_ids_off: 45678
method_ids_size: 3456
method_ids_off: 56789
class_defs_size: 456
class_defs_off: 67890
data_size: 987654
data_off: 78901
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:111-139](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:47-61]()

---

## File Format Specifications

### DEX File Components

```mermaid
graph TB
    DEXFile["DEX File Structure"]
    
    DEXFile --> HeaderSection["Header<br/>Version, checksum, sizes"]
    DEXFile --> StringPool["String Pool<br/>String IDs and data"]
    DEXFile --> TypeList["Type Definitions<br/>Class types, descriptors"]
    DEXFile --> ProtoList["Method Prototypes<br/>Return types, parameters"]
    DEXFile --> FieldList["Field Definitions<br/>Class, type, name"]
    DEXFile --> MethodList["Method Definitions<br/>Class, proto, name"]
    DEXFile --> ClassDefList["Class Definitions<br/>Access flags, interfaces"]
    DEXFile --> DataSection["Data Section<br/>Method bytecode, annotations"]
    
    ClassDefList --> ClassData["class_data_item<br/>Fields, methods"]
    ClassData --> CodeItem["code_item<br/>registers_size<br/>ins_size<br/>outs_size<br/>insns array"]
```

### OAT File Structure

OAT files produced by `dex2oat` contain:

| Section | Content |
|---------|---------|
| **OAT Header** | Version, DEX file count, compiler filter |
| **OAT DEX Files** | Original DEX files embedded |
| **OAT Classes** | Class metadata, method offsets |
| **Native Code** | Compiled ARM64/ARM machine code |
| **Relocation Info** | Address fixups for loading |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:40-61](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:64-77]()

---

## Practical Analysis Techniques

### Static DEX Analysis

Extract and analyze DEX bytecode:

```bash
# Extract DEX from APK
unzip app.apk classes.dex

# Dump DEX structure
dexdump classes.dex > dex_structure.txt

# Disassemble to Smali
baksmali d classes.dex -o smali_output/

# Examine specific class
cat smali_output/com/example/MainActivity.smali
```

### OAT File Extraction and Analysis

Extract compiled OAT files from device:

```bash
# Identify app's OAT directory
adb shell pm path com.example.app
# Output: package:/data/app/com.example.app-1/base.apk

# List OAT files
adb shell ls /data/app/com.example.app-1/oat/arm64/
# Output: base.odex, base.vdex

# Extract OAT file
adb pull /data/app/com.example.app-1/oat/arm64/base.odex

# Dump OAT contents
oatdump --oat-file=base.odex > oat_analysis.txt
```

### Runtime Hooking for ART

Use Frida to intercept runtime execution:

```javascript
// Hook Java method in ART
Java.perform(function() {
    var MainActivity = Java.use('com.example.MainActivity');
    MainActivity.checkVip.implementation = function() {
        console.log('[*] checkVip() hooked');
        return true; // Bypass VIP check
    };
});

// Hook native function in OAT
Interceptor.attach(Module.findExportByName('libart.so', '_ZN3art9ArtMethod6InvokeEPNS_6ThreadEPjjPNS_6JValueEPKc'), {
    onEnter: function(args) {
        console.log('[*] ArtMethod::Invoke called');
    }
});
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:142-160](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:98-108]()

---

## Tool Reference

### Analysis Tools by Runtime

| Tool | Purpose | Target Runtime | Usage |
|------|---------|----------------|-------|
| `dexdump` | DEX structure analysis | Dalvik | `dexdump classes.dex` |
| `baksmali` | DEX disassembler | Dalvik | `baksmali d classes.dex -o out/` |
| `smali` | Smali assembler | Dalvik | `smali a smali_dir/ -o classes.dex` |
| `apktool` | APK decompile/recompile | Dalvik/ART | `apktool d app.apk` |
| `oatdump` | OAT file analyzer | ART | `oatdump --oat-file=base.odex` |
| `dex2oat` | DEX to OAT compiler | ART | System tool (install-time) |
| `Frida` | Dynamic instrumentation | Dalvik/ART | `frida -U -n app` |
| `IDA Pro` | Binary disassembler | ART (native) | GUI-based analysis |

### Command Examples

```bash
# Dalvik workflow
apktool d app.apk
baksmali d app.apk -o smali/
vim smali/com/example/MainActivity.smali
smali a smali/ -o classes.dex
apktool b app

# ART workflow
adb shell pm path com.example
adb pull /data/app/com.example-1/oat/arm64/base.odex
oatdump --oat-file=base.odex
frida -U -n com.example -l hook.js
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:163-172](), [README.md:112-118]()

---

## Summary

The transition from Dalvik VM to ART Runtime represents a fundamental shift in Android's execution model. Dalvik's interpreted execution with JIT optimization provided flexibility and fast installation but suffered from runtime performance overhead. ART's AOT compilation delivers superior runtime performance and battery efficiency at the cost of increased installation time and storage requirements.

For reverse engineering, this evolution impacts analysis methodology:

- **Dalvik applications:** Direct Smali modification, bytecode-level analysis
- **ART applications:** Native code analysis, dynamic hooking, OAT file extraction

Modern reverse engineering requires proficiency with both static DEX analysis and dynamic runtime instrumentation to handle the hybrid JIT/AOT compilation model introduced in Android 7.0+.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_10_Dalvik_vs_ART_Runtime.md:175-180]()

---

# Page: Android Process Management

# Android Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical reference for Android process management mechanisms, covering the architecture, lifecycle, and analysis techniques for Android processes. Topics include the Zygote process architecture, System Server components, application process spawning, OOM (Out Of Memory) priority management, and reverse engineering methods for process inspection and manipulation.

For information about Android runtime execution environments that processes run within, see [Dalvik VM vs ART Runtime](#4.1). For details on how processes interact with the permission system, see [Android Permission System](#4.3).

**Sources:** [README.md:32](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:1-9]()

---

## Android Process Architecture

Android implements a specialized process model where applications do not create processes directly. Instead, all application processes are spawned (forked) from a parent process called **Zygote**. This architecture optimizes startup time by preloading common resources in the Zygote process before forking.

### Process Type Classification

| Process Type | Binary Path | Primary Function | Lifecycle |
|--------------|-------------|------------------|-----------|
| **Zygote** | `/system/bin/app_process` | Forks application processes, preloads common classes and resources | Persistent system process |
| **System Server** | Forked from Zygote | Hosts system services (AMS, PMS, WMS) | Persistent, critical for system operation |
| **Application Process** | `com.package.name` | Executes application code in isolated sandbox | Created on-demand, killed by OOM manager |
| **Native Daemon** | `/system/bin/*` | Provides low-level system services | Persistent or on-demand |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:12-21]()

### Android Process Hierarchy

```mermaid
graph TD
    Init["init<br/>/init (PID 1)"]
    Zygote["Zygote<br/>/system/bin/app_process<br/>PID: ~1234"]
    Zygote64["Zygote64<br/>/system/bin/app_process64<br/>PID: ~1235"]
    SystemServer["System Server<br/>system_server<br/>PID: ~1356"]
    App1["App Process 1<br/>com.example.app<br/>PID: ~2000"]
    App2["App Process 2<br/>com.another.app<br/>PID: ~2001"]
    App3["App Process 3<br/>com.third.app<br/>PID: ~2002"]
    
    Init -->|"fork()"| Zygote
    Init -->|"fork()"| Zygote64
    Zygote -->|"fork() + preload"| SystemServer
    Zygote -->|"fork()"| App1
    Zygote -->|"fork()"| App2
    Zygote64 -->|"fork()"| App3
    
    SystemServer -.->|"manages via AMS"| App1
    SystemServer -.->|"manages via AMS"| App2
    SystemServer -.->|"manages via AMS"| App3
```

**Diagram: Android Process Spawn Hierarchy**

The `init` process (PID 1) spawns Zygote processes, which then fork child processes for applications. System Server, forked early from Zygote, manages application lifecycle through `ActivityManagerService` (AMS).

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:25-54]()

---

## Zygote Process

The Zygote process serves as the template for all Android application processes. Its primary responsibility is to preload common Java classes, native libraries, and application resources before forking child processes.

### Zygote Architecture

**Key Implementation:**
- Main class: `ZygoteServer`
- Entry point: `app_process` binary at `/system/bin/app_process`
- Socket: Listens on `/dev/socket/zygote` for process spawn requests

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:25-29]()

### Zygote Process Fork Mechanism

```mermaid
sequenceDiagram
    participant AMS as "ActivityManagerService<br/>(System Server)"
    participant ZS as "ZygoteServer<br/>(Zygote Process)"
    participant Socket as "/dev/socket/zygote"
    participant App as "New App Process<br/>com.example.app"
    
    AMS->>Socket: "Write spawn request<br/>package: com.example.app<br/>uid: 10001"
    Socket->>ZS: "acceptCommandPeer()"
    ZS->>ZS: "ZygoteConnection.runOnce()"
    ZS->>ZS: "fork() syscall"
    ZS->>App: "Child process created"
    App->>App: "Load application classes"
    App->>AMS: "Signal process ready"
```

**Diagram: Zygote Process Spawning Sequence**

The `ActivityManagerService` in System Server requests process creation by writing to the Zygote socket. `ZygoteServer` accepts the connection and calls `fork()` to create a child process.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:40-53]()

### Inspecting Zygote Processes

Zygote processes can be identified using `adb`:

```bash
adb shell ps -A | grep zygote
```

Expected output:
```
zygote64   1234  567   123456K fg    00000000 S zygote64
zygote     1235  567   123456K fg    00000000 S zygote
```

The binary can be analyzed statically:
```bash
strings /system/bin/app_process
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:30-53]()

---

## System Server Process

The System Server process hosts critical Android system services including:
- `ActivityManagerService` (AMS) - Manages application lifecycle
- `PackageManagerService` (PMS) - Handles package installation and queries
- `WindowManagerService` (WMS) - Controls window display
- `PowerManagerService` - Power and wake lock management

### System Server Analysis

Identify the System Server process:
```bash
adb shell ps -A | grep system_server
```

Output:
```
system    1356  567   456789K fg    00000000 S system_server
```

Dump system service information:
```bash
adb shell dumpsys activity
```

This command queries `ActivityManagerService` to display running activities, tasks, and process information.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:57-81]()

---

## Application Process Lifecycle

Application processes follow a managed lifecycle controlled by `ActivityManagerService`. Processes are created on-demand when an application component (Activity, Service, BroadcastReceiver, ContentProvider) needs to execute.

### Process States

```mermaid
stateDiagram-v2
    [*] --> NotRunning: "App not launched"
    NotRunning --> Foreground: "User launches Activity"
    Foreground --> Visible: "Activity partially obscured"
    Visible --> Service: "Move to background,<br/>Service running"
    Service --> Background: "Service stops"
    Background --> Cached: "No components active"
    Cached --> [*]: "OOM killer terminates<br/>process"
    Foreground --> [*]: "User force-stops app"
    
    Foreground --> Foreground: "User interacts"
    Service --> Foreground: "User returns to app"
    Background --> Foreground: "User returns to app"
    Cached --> Foreground: "User relaunches app"
```

**Diagram: Application Process State Transitions**

Processes transition between states based on component visibility and user interaction. The Android runtime assigns priority levels to each state, influencing OOM killer decisions.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:84-101]()

### Inspecting Application Processes

List running application processes:
```bash
adb shell ps -A | grep com.example.app
```

View detailed memory information:
```bash
adb shell dumpsys meminfo com.example.app
```

Force-stop an application process:
```bash
adb shell am force-stop com.example.app
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:87-100]()

---

## Process Priority and OOM Management

Android implements an Out Of Memory (OOM) management system that assigns priority scores to processes. When system memory becomes constrained, the Low Memory Killer (LMK) terminates processes with the lowest priority scores first.

### OOM Priority Levels

| Priority Level | Process Type | OOM Adj Value | Kill Likelihood |
|----------------|--------------|---------------|-----------------|
| **0 (Highest)** | Foreground Activity | -17 to 0 | Never killed |
| **1** | Visible Activity (partially obscured) | 1 | Rarely killed |
| **2** | Service Process (active Service) | 2-5 | Killed on low memory |
| **3** | Background Activity (invisible) | 6-10 | Killed on low memory |
| **4 (Lowest)** | Cached/Empty Process | 11-15 | Highest kill priority |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:104-124]()

### OOM Score Implementation

Each process has an `oom_adj` value stored in `/proc/<PID>/oom_adj`. Lower values indicate higher priority.

Check a process's OOM adjustment:
```bash
adb shell cat /proc/1234/oom_adj
```

Example output interpretations:
```
0    # Foreground process, will not be killed
6    # Background process, may be killed on low memory
15   # Cached process, highest priority for killing
```

### Modifying OOM Priority

On rooted devices, OOM adjustment can be modified:
```bash
adb shell echo -17 > /proc/1234/oom_adj
```

Setting `oom_adj` to `-17` protects the process from the OOM killer, useful for debugging persistent services or preventing process termination during reverse engineering.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:115-131]()

---

## Process Management APIs

Android provides APIs for applications to query and influence process management behavior.

### ActivityManager API

The `ActivityManager` class provides methods to query running processes:

```java
ActivityManager am = (ActivityManager) getSystemService(Context.ACTIVITY_SERVICE);
List<ActivityManager.RunningAppProcessInfo> processes = am.getRunningAppProcesses();
for (ActivityManager.RunningAppProcessInfo process : processes) {
    Log.d("Process", "PID: " + process.pid + " Name: " + process.processName);
}
```

**Key Classes:**
- `android.app.ActivityManager`
- `ActivityManager.RunningAppProcessInfo` - Contains process ID, name, and importance level

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:135-142]()

### ProcessLifecycleOwner

`ProcessLifecycleOwner` allows applications to observe process lifecycle events:

```java
ProcessLifecycleOwner.get().getLifecycle().addObserver(new LifecycleObserver() {
    @OnLifecycleEvent(Lifecycle.Event.ON_STOP)
    public void onAppBackgrounded() {
        Log.d("Process", "App moved to background!");
    }
});
```

**Key Classes:**
- `androidx.lifecycle.ProcessLifecycleOwner`
- `androidx.lifecycle.LifecycleObserver`
- Lifecycle events: `ON_CREATE`, `ON_START`, `ON_RESUME`, `ON_PAUSE`, `ON_STOP`, `ON_DESTROY`

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:144-152]()

### Foreground Service for Process Persistence

Applications can run foreground services to increase process priority:

```java
startForegroundService(new Intent(this, MyService.class));
```

Foreground services display a persistent notification and are assigned higher OOM priority, making them resistant to process termination.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:154-157]()

---

## Process Analysis Techniques

### Using ADB Commands

**List all processes:**
```bash
adb shell ps -A
```

**List processes with extended information:**
```bash
adb shell ps -A -o PID,USER,NAME,VSZ,RSS
```

**Monitor real-time process activity:**
```bash
adb shell top
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:180-188]()

### Process-Specific Information via /proc

The `/proc` filesystem exposes process information:

| Path | Information |
|------|-------------|
| `/proc/<PID>/status` | Process state, UIDs, memory usage |
| `/proc/<PID>/oom_adj` | OOM adjustment value |
| `/proc/<PID>/cmdline` | Process command line |
| `/proc/<PID>/maps` | Memory mappings (libraries, heap, stack) |
| `/proc/<PID>/smaps` | Detailed memory statistics |

Example: View process memory mappings:
```bash
adb shell cat /proc/1234/maps
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:104-131]()

### Dumpsys Commands

**Activity Manager information:**
```bash
adb shell dumpsys activity
```

**Memory information for a specific package:**
```bash
adb shell dumpsys meminfo com.example.app
```

**Process statistics:**
```bash
adb shell dumpsys procstats
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:189-192]()

---

## Reverse Engineering Applications

### Hooking Process Management with Frida

Intercept `fork()` system calls in System Server to monitor process creation:

```javascript
frida -U -n system_server -e "
  Interceptor.attach(Module.findExportByName(null, 'fork'), {
    onEnter: function(args) {
      console.log('fork() called - new process spawning');
    },
    onLeave: function(retval) {
      console.log('fork() returned PID: ' + retval);
    }
  });
"
```

This technique monitors all application process spawns by hooking the `fork()` syscall in the System Server process.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:161-165]()

### Bypassing Background Process Limits

Android limits the number of background processes. This can be disabled on rooted devices:

```bash
adb shell setprop persist.sys.background_process_limit 0
```

This prevents automatic killing of background processes, useful for debugging multiple processes simultaneously.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:167-170]()

### CPU Affinity Manipulation

Restrict a process to specific CPU cores using `taskset`:

```bash
taskset -p 0x01 1234
```

This binds process 1234 to CPU core 0, useful for isolating process execution during analysis or reducing interference from other processes.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:172-175]()

### Process Management Hook Points

```mermaid
graph LR
    AMS["ActivityManagerService<br/>(System Server)"]
    Zygote["Zygote Process<br/>fork() syscall"]
    App["Application Process<br/>onCreate()"]
    OOM["OOM Killer<br/>/proc/PID/oom_adj"]
    
    Hook1["Frida Hook:<br/>fork() intercept"]
    Hook2["Frida Hook:<br/>ProcessLifecycleOwner"]
    Hook3["Root Modification:<br/>oom_adj write"]
    
    AMS -->|"requests spawn"| Zygote
    Zygote -->|"creates"| App
    OOM -->|"may kill"| App
    
    Hook1 -.->|"monitors"| Zygote
    Hook2 -.->|"monitors"| App
    Hook3 -.->|"protects"| OOM
```

**Diagram: Process Management Hook Points for Reverse Engineering**

Common hook points include: `fork()` syscall in Zygote for spawn monitoring, `ProcessLifecycleOwner` callbacks for lifecycle tracking, and `oom_adj` modification for process protection.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:161-176](), [README.md:113-114]()

---

## Summary

Android process management is built on the Zygote architecture, where all application processes are forked from a parent process that preloads common resources. Key components include:

- **Zygote Process**: Template process that forks application processes, located at `/system/bin/app_process`
- **System Server**: Hosts system services like `ActivityManagerService` and `PackageManagerService`
- **OOM Management**: Priority-based process killing using `/proc/<PID>/oom_adj` values
- **Process APIs**: `ActivityManager` and `ProcessLifecycleOwner` for process querying and lifecycle observation
- **Analysis Tools**: ADB commands (`ps`, `dumpsys`, `top`), `/proc` filesystem, and Frida for dynamic instrumentation

Understanding process management is essential for reverse engineering Android applications, particularly for debugging, hooking system services, and preventing process termination during analysis.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_11_Manajemen_Process_Android.md:1-220](), [README.md:32]()

---

# Page: Android Permission System

# Android Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the Android permission model, covering permission classification, runtime permission mechanisms, verification flow, SELinux integration, and reverse engineering techniques for analyzing and bypassing permission checks. The permission system is a critical security component that controls application access to sensitive resources and user data.

For information about broader Android security mechanisms including SELinux, see [Android Process Management](#4.2). For practical application of permission bypass techniques in challenges, see [Level 01: UnCrackable-Level1](#3.1).

**Sources:** [README.md:33](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:1-10]()

---

## Permission Model Overview

Android implements a **permission-based security model** where applications must declare and obtain permissions to access protected resources. This model operates at multiple layers: compile-time declaration in `AndroidManifest.xml`, install-time grants for normal permissions, and runtime requests for dangerous permissions (Android 6.0+).

The permission system integrates with:
- **PackageManager** - Manages permission grants and revocations
- **ActivityCompat** - Provides runtime permission request APIs
- **SELinux** - Enforces Mandatory Access Control (MAC) policies
- **System Server** - Validates permission checks at the system level

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:12-26]()

---

## Permission Classification

### Permission Types

Android categorizes permissions into three primary types based on risk level and grant mechanism:

| **Permission Type** | **Risk Level** | **Grant Mechanism** | **Examples** |
|---------------------|----------------|---------------------|--------------|
| **Normal Permission** | Low risk, no privacy concerns | Automatically granted at install time | `INTERNET`, `ACCESS_NETWORK_STATE`, `VIBRATE`, `BLUETOOTH` |
| **Dangerous Permission** | Accesses private user data or device controls | Requires explicit user approval at runtime (API 23+) | `READ_CONTACTS`, `CAMERA`, `ACCESS_FINE_LOCATION`, `READ_SMS` |
| **Special Permission** | System-level or high-risk operations | Requires system signature or special user action | `MANAGE_EXTERNAL_STORAGE`, `SYSTEM_ALERT_WINDOW`, `WRITE_SETTINGS` |

### Permission Classification Hierarchy

```mermaid
graph TD
    Permissions["Android Permissions"]
    
    Permissions --> Normal["Normal Permissions<br/>Auto-granted at install"]
    Permissions --> Dangerous["Dangerous Permissions<br/>Runtime approval required"]
    Permissions --> Special["Special Permissions<br/>System signature/special action"]
    
    Normal --> N1["INTERNET"]
    Normal --> N2["ACCESS_NETWORK_STATE"]
    Normal --> N3["VIBRATE"]
    Normal --> N4["BLUETOOTH"]
    
    Dangerous --> D1["READ_CONTACTS"]
    Dangerous --> D2["CAMERA"]
    Dangerous --> D3["ACCESS_FINE_LOCATION"]
    Dangerous --> D4["READ_SMS"]
    Dangerous --> D5["RECORD_AUDIO"]
    
    Special --> S1["MANAGE_EXTERNAL_STORAGE"]
    Special --> S2["SYSTEM_ALERT_WINDOW"]
    Special --> S3["WRITE_SETTINGS"]
    Special --> S4["REQUEST_INSTALL_PACKAGES"]
    
    subgraph "Grant Flow"
        Install["Install Time"]
        Runtime["Runtime Request"]
        SystemUI["System Settings/Signature"]
    end
    
    Normal -.-> Install
    Dangerous -.-> Runtime
    Special -.-> SystemUI
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:15-21]()

---

## Runtime Permission Flow (Android 6.0+)

### Permission Request Mechanism

Android 6.0 (API 23) introduced the runtime permission model for dangerous permissions. Applications must request permissions dynamically during execution rather than relying solely on manifest declarations.

#### Runtime Permission Request Flow

```mermaid
sequenceDiagram
    participant App["Application Code"]
    participant ActivityCompat["ActivityCompat.checkSelfPermission()"]
    participant PackageManager["PackageManager"]
    participant SystemUI["System Permission Dialog"]
    participant User["User"]
    participant Callback["onRequestPermissionsResult()"]
    
    App->>ActivityCompat: "checkSelfPermission(context, CAMERA)"
    ActivityCompat->>PackageManager: "Query permission status"
    PackageManager-->>ActivityCompat: "PERMISSION_DENIED"
    ActivityCompat-->>App: "Return PERMISSION_DENIED"
    
    App->>App: "requestPermissions(CAMERA, 100)"
    App->>SystemUI: "Display permission dialog"
    SystemUI->>User: "Show 'Allow Camera?' prompt"
    
    alt "User grants permission"
        User-->>SystemUI: "Tap Allow"
        SystemUI-->>PackageManager: "Grant CAMERA permission"
        PackageManager-->>Callback: "grantResults[0] = PERMISSION_GRANTED"
        Callback-->>App: "Permission granted, proceed"
    else "User denies permission"
        User-->>SystemUI: "Tap Deny"
        SystemUI-->>Callback: "grantResults[0] = PERMISSION_DENIED"
        Callback-->>App: "Permission denied, handle gracefully"
    end
```

### Code Implementation Pattern

The runtime permission request follows a standard pattern in application code:

**Permission Check:**
```java
if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) 
    != PackageManager.PERMISSION_GRANTED) {
    ActivityCompat.requestPermissions(this, new String[]{Manifest.permission.CAMERA}, 100);
}
```

**Result Handling:**
```java
@Override
public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, 
                                       @NonNull int[] grantResults) {
    if (requestCode == 100 && grantResults.length > 0 
        && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
        Log.d("Permission", "Camera permission granted!");
    }
}
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:29-46]()

---

## Permission Management Commands

### ADB Permission Query Commands

Android provides comprehensive command-line tools for inspecting and managing application permissions:

**List All System Permissions:**
```bash
adb shell pm list permissions
```

**Query Application Permissions:**
```bash
adb shell dumpsys package com.example.app | grep permission
```

**Grant Permission (Requires Root):**
```bash
adb shell pm grant com.example.app android.permission.CAMERA
```

**Revoke Permission (Requires Root):**
```bash
adb shell pm revoke com.example.app android.permission.CAMERA
```

### Permission Management Architecture

```mermaid
graph TB
    ADB["ADB Shell"]
    PM["pm (Package Manager)"]
    Dumpsys["dumpsys package"]
    
    PM --> List["pm list permissions<br/>Lists all system permissions"]
    PM --> Grant["pm grant pkg permission<br/>Grants permission to app"]
    PM --> Revoke["pm revoke pkg permission<br/>Revokes permission from app"]
    
    Dumpsys --> Query["dumpsys package pkg | grep permission<br/>Shows app's granted permissions"]
    
    ADB --> PM
    ADB --> Dumpsys
    
    subgraph "Permission Storage"
        PackageDB["/data/system/packages.xml<br/>Permission grants storage"]
        RuntimeDB["/data/system/users/0/runtime-permissions.xml<br/>Runtime permission state"]
    end
    
    Grant -.writes to.-> PackageDB
    Grant -.writes to.-> RuntimeDB
    Revoke -.writes to.-> RuntimeDB
    Query -.reads from.-> PackageDB
    Query -.reads from.-> RuntimeDB
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:50-69]()

---

## SELinux Integration

### SELinux Permission Enforcement

SELinux (Security-Enhanced Linux) provides **Mandatory Access Control (MAC)** that operates independently from the Android permission system. It enforces kernel-level policies that restrict process capabilities regardless of user permissions.

**SELinux Operating Modes:**

| **Mode** | **Behavior** | **Use Case** |
|----------|--------------|--------------|
| **Enforcing** | Blocks unauthorized access and logs violations | Production devices (default) |
| **Permissive** | Allows access but logs policy violations | Development/debugging |
| **Disabled** | No SELinux enforcement | Legacy systems (deprecated) |

**Query SELinux Status:**
```bash
adb shell getenforce
```
Output:
```
Enforcing
```

**Temporarily Disable SELinux (Requires Root):**
```bash
adb shell setenforce 0
```

### SELinux Policy Context

SELinux uses security contexts to control access:
- **Domain** - Process security context (e.g., `u:r:untrusted_app:s0`)
- **Type** - File/resource type (e.g., `u:object_r:app_data_file:s0`)
- **Policy** - Rules defining allowed operations

**Query SELinux Context:**
```bash
adb shell ls -Z /data/data/com.example.app
```

**View SELinux Denials:**
```bash
adb shell dmesg | grep avc
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:132-148]()

---

## Permission Bypass Techniques

### 1. Frida Hook for Permission Checks

Frida allows runtime hooking of `ActivityCompat.checkSelfPermission` to bypass permission verification:

**Bypass Script:**
```javascript
Java.perform(function() {
    var ActivityCompat = Java.use("androidx.core.app.ActivityCompat");
    ActivityCompat.checkSelfPermission.implementation = function(context, permission) {
        console.log("Bypassing checkSelfPermission: " + permission);
        return 0;  // Return PERMISSION_GRANTED
    };
});
```

**Execute Frida Hook:**
```bash
frida -U -n com.example.app -l bypass_permission.js
```

### 2. APKTool Manifest Modification

Modify `AndroidManifest.xml` to add or alter permission declarations:

**Decompile APK:**
```bash
apktool d app.apk -o decompiled/
vim decompiled/AndroidManifest.xml
```

**Add Permission:**
```xml
<uses-permission android:name="android.permission.CAMERA"/>
```

**Repackage and Sign:**
```bash
apktool b decompiled -o modded.apk
jarsigner -verbose -keystore my.keystore modded.apk alias_name
adb install modded.apk
```

### 3. Xposed Module for Runtime Permissions

Hook the `requestPermissions` method to automatically grant all permission requests:

**Xposed Hook Implementation:**
```java
findAndHookMethod("android.app.Activity", lpparam.classLoader, "requestPermissions",
    String[].class, int.class, new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) {
            Log.d("Xposed", "Bypassing requestPermissions");
            param.setResult(null);
        }
    }
);
```

### Permission Bypass Architecture

```mermaid
graph TB
    App["Application"]
    
    subgraph "Permission Verification Points"
        Check["ActivityCompat.checkSelfPermission()"]
        Request["ActivityCompat.requestPermissions()"]
        Manifest["AndroidManifest.xml"]
        SELinux["SELinux Policy Check"]
    end
    
    subgraph "Bypass Techniques"
        FridaHook["Frida Hook<br/>Hook checkSelfPermission()<br/>Return PERMISSION_GRANTED"]
        XposedHook["Xposed Module<br/>Hook requestPermissions()<br/>Auto-approve dialog"]
        APKMod["APKTool Modification<br/>Edit AndroidManifest.xml<br/>Add/modify permissions"]
        SEBypass["SELinux Bypass<br/>setenforce 0<br/>Hook setcon()"]
    end
    
    App --> Check
    App --> Request
    App --> Manifest
    App --> SELinux
    
    Check -.targeted by.-> FridaHook
    Request -.targeted by.-> XposedHook
    Manifest -.targeted by.-> APKMod
    SELinux -.targeted by.-> SEBypass
    
    FridaHook --> Runtime["Runtime Hooking<br/>No APK modification"]
    XposedHook --> System["System-Level Hook<br/>Works across apps"]
    APKMod --> Static["Static Patching<br/>Permanent modification"]
    SEBypass --> Kernel["Kernel-Level Bypass<br/>Requires root"]
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:78-129]()

---

## Permission Verification Architecture

The following diagram maps permission verification flow to actual code entities in the Android framework:

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code"]
        ManifestXML["AndroidManifest.xml<br/>&lt;uses-permission&gt;"]
    end
    
    subgraph "Framework Layer - androidx.core.app"
        ActivityCompat["ActivityCompat"]
        CheckMethod["checkSelfPermission(Context, String)<br/>Returns PERMISSION_GRANTED/DENIED"]
        RequestMethod["requestPermissions(Activity, String[], int)<br/>Triggers system dialog"]
    end
    
    subgraph "Framework Layer - android.content.pm"
        PackageManager["PackageManager"]
        CheckPermission["checkPermission(String, String)<br/>Queries permission database"]
        GrantRuntime["grantRuntimePermission(String, String, UserHandle)<br/>Updates permission state"]
    end
    
    subgraph "System Services"
        PackageManagerService["PackageManagerService<br/>/system/framework/services.jar"]
        PermissionDB["/data/system/packages.xml<br/>/data/system/users/0/runtime-permissions.xml"]
    end
    
    subgraph "Kernel Layer"
        SELinuxPolicy["SELinux Policy<br/>/sys/fs/selinux/policy"]
        KernelCheck["Kernel Permission Check<br/>Enforces MAC policies"]
    end
    
    AppCode --> CheckMethod
    AppCode --> RequestMethod
    ManifestXML -.declares.-> AppCode
    
    CheckMethod --> CheckPermission
    RequestMethod --> GrantRuntime
    
    CheckPermission --> PackageManagerService
    GrantRuntime --> PackageManagerService
    
    PackageManagerService --> PermissionDB
    PackageManagerService --> SELinuxPolicy
    
    SELinuxPolicy --> KernelCheck
    KernelCheck -.enforces.-> PackageManagerService
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:1-148]()

---

## Practical Analysis Workflow

### Permission Analysis Steps

1. **Extract Permission Declarations:**
```bash
apktool d target.apk -o decompiled/
grep "uses-permission" decompiled/AndroidManifest.xml
```

2. **Identify Runtime Permission Requests:**
Search for `checkSelfPermission` and `requestPermissions` calls in decompiled Java code (using jadx).

3. **Monitor Permission Checks at Runtime:**
```bash
frida -U -n com.example.app --codeshare script/permission-monitor
```

4. **Analyze Permission Denials:**
```bash
adb logcat | grep -i "permission denied"
adb shell dmesg | grep avc
```

### Analysis Tools Mapping

| **Analysis Target** | **Tool** | **Command/Code Entity** |
|---------------------|----------|-------------------------|
| Manifest permissions | APKTool | `apktool d app.apk` → `AndroidManifest.xml` |
| Runtime checks | Frida | Hook `ActivityCompat.checkSelfPermission` |
| Permission state | ADB | `adb shell dumpsys package pkg \| grep permission` |
| SELinux denials | ADB | `adb shell dmesg \| grep avc` |
| Static analysis | jadx | Search for `Manifest.permission.*` references |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:152-176](), [README.md:111-118]()

---

## Related Curriculum Topics

The Android permission system is introduced in **Day 12** of Stage 1 and applied throughout the curriculum:

- **Day 12:** Android permission mechanism fundamentals - [README.md:33]()
- **Day 27:** Dynamic debugging to observe permission checks - [README.md:56]()
- **Day 28-29:** Frida hooking to bypass permission verification - [README.md:57-58]()
- **Day 31:** Xposed framework for system-level permission hooks - [README.md:60]()

Practical application appears in:
- **Level 01 (UnCrackable-Level1):** Bypassing root detection using permission-related checks - see [Level 01: UnCrackable-Level1](#3.1)
- **Day 32:** Cracking VIP restrictions often involves permission manipulation - [README.md:61]()

**Sources:** [README.md:33](), [README.md:56-61]()

---

## References

**Official Documentation:**
- Android Permissions Guide: https://developer.android.com/guide/topics/permissions/
- Runtime Permissions: https://developer.android.com/training/permissions/requesting
- SELinux for Android: https://source.android.com/docs/security/features/selinux

**Reverse Engineering Tools:**
- Frida Dynamic Instrumentation: https://frida.re
- Xposed Framework: https://github.com/rovo89/XposedBridge
- APKTool: https://ibotpeaches.github.io/Apktool/

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_12_Mekanisme_Permission_Android.md:179-187](), [README.md:111-118]()

---

# Page: Android Application Storage Architecture

# Android Application Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical explanation of Android application storage architecture, including directory structures, storage mechanisms, access controls, and data persistence patterns. This page focuses on the file system organization and data storage layers used by Android applications.

For information about how applications are loaded into memory and executed, see [APK Loading Mechanism](#4.1). For details on how permissions control storage access, see [Android Permission System](#4.3). For process-level isolation that affects storage access, see [Android Process Management](#4.2).

**Sources:** [README.md:34](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:1-10]()

---

## Storage Architecture Overview

Android employs a multi-layered storage architecture that separates application data through process sandboxing, permission controls, and filesystem isolation. Each installed application receives a dedicated directory structure under `/data/data/<package_name>/` that contains all application-specific data.

### System-Level Storage Architecture

```mermaid
graph TB
    subgraph "Android Storage Layers"
        FS["Filesystem Layer<br/>/data partition"]
        SEC["Security Layer<br/>SELinux MAC + DAC"]
        PERM["Permission Layer<br/>AndroidManifest.xml"]
        APP["Application Layer<br/>Java/Kotlin APIs"]
    end
    
    subgraph "Storage Partitions"
        DATA["/data/data/<pkg>/<br/>Private App Data"]
        SDCARD["/sdcard/Android/data/<pkg>/<br/>External Storage"]
        CACHE["/data/data/<pkg>/cache/<br/>Temporary Cache"]
    end
    
    subgraph "Storage APIs"
        INTAPI["getFilesDir()<br/>getCacheDir()"]
        EXTAPI["getExternalStorageDirectory()<br/>getExternalFilesDir()"]
        SPAPI["getSharedPreferences()"]
        DBAPI["openOrCreateDatabase()"]
    end
    
    APP --> INTAPI
    APP --> EXTAPI
    APP --> SPAPI
    APP --> DBAPI
    
    INTAPI --> DATA
    EXTAPI --> SDCARD
    SPAPI --> DATA
    DBAPI --> DATA
    
    DATA --> PERM
    SDCARD --> PERM
    CACHE --> PERM
    
    PERM --> SEC
    SEC --> FS
    
    style DATA fill:#f9f9f9
    style SDCARD fill:#f9f9f9
    style CACHE fill:#f9f9f9
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:12-48](), [README.md:33-34]()

---

## Application Directory Structure

Upon installation, each Android application is allocated a private directory at `/data/data/<package_name>/` with specific subdirectories for different data types. Access to this directory requires either the application's own UID or root privileges.

### Standard Directory Layout

```mermaid
graph LR
    ROOT["/data/data/<pkg>/"]
    
    ROOT --> CACHE["cache/<br/>Temporary files"]
    ROOT --> CODECACHE["code_cache/<br/>ART compilation"]
    ROOT --> DB["databases/<br/>SQLite files"]
    ROOT --> FILES["files/<br/>Internal storage"]
    ROOT --> PREFS["shared_prefs/<br/>XML preferences"]
    ROOT --> LIB["lib/<br/>Native .so libs"]
    ROOT --> WEBVIEW["app_webview/<br/>WebView data"]
    
    DB --> DBFILE["user.db<br/>user.db-shm<br/>user.db-wal"]
    FILES --> LOGS["logs/<br/>config.json"]
    PREFS --> XMLFILES["settings.xml<br/>user_data.xml"]
    LIB --> SOFILES["libnative.so"]
    
    style ROOT fill:#f9f9f9
    style DB fill:#f9f9f9
    style FILES fill:#f9f9f9
    style PREFS fill:#f9f9f9
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:20-46]()

### Directory Function Reference

| Directory | Purpose | File Types | Root Access Required | Writable by App |
|-----------|---------|------------|---------------------|-----------------|
| `cache/` | Temporary cache data that can be cleared by system | General files | No (within app context) | Yes |
| `code_cache/` | ART runtime compilation cache for DEX optimization | OAT files | Yes | No (system managed) |
| `databases/` | SQLite database storage for structured data | `.db`, `.db-shm`, `.db-wal` | Yes | Yes |
| `files/` | Application-specific persistent files | Any file type | Yes | Yes |
| `shared_prefs/` | Key-value preference storage in XML format | `.xml` | Yes | Yes |
| `lib/` | Native shared libraries for JNI functionality | `.so` (ELF format) | Yes | No (install-time only) |
| `app_webview/` | WebView component local storage and cache | HTML, cookies, cache | Yes | Yes |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:49-60]()

---

## Storage Mechanisms

Android provides four primary storage mechanisms, each optimized for different data types and access patterns. The choice of mechanism affects data persistence, accessibility, and security characteristics.

### 1. Internal Storage

Internal storage provides private file storage accessible only to the owning application. Files are stored in `/data/data/<package_name>/files/` and are deleted when the application is uninstalled.

**API Pattern:**
```java
File file = new File(getFilesDir(), "config.json");
```

**Access via ADB (requires run-as or root):**
```bash
adb shell run-as com.example.app ls -l /data/data/com.example.app/files/
```

**Characteristics:**
- Private to the application (UID-based access control)
- Survives app process termination
- Deleted on app uninstall
- No special permissions required in `AndroidManifest.xml`

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:74-83]()

### 2. External Storage

External storage provides shared storage accessible to multiple applications. Requires `WRITE_EXTERNAL_STORAGE` permission for write access (API level < 29) and uses scoped storage in newer Android versions.

**API Pattern:**
```java
File file = new File(Environment.getExternalStorageDirectory(), "myfile.txt");
```

**Access via ADB:**
```bash
adb shell ls -l /sdcard/Android/data/com.example.app/
```

**Required Permissions:**
```xml
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"/>
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"/>
```

**Characteristics:**
- Accessible to other applications (with permissions)
- Persists after app uninstall (in scoped directories)
- Requires manifest permissions
- User can access via file manager

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:86-94](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:131-134]()

### 3. SharedPreferences

SharedPreferences provides lightweight key-value storage using XML serialization. Stored in `/data/data/<package_name>/shared_prefs/` with `.xml` extension.

**API Pattern:**
```java
SharedPreferences prefs = getSharedPreferences("settings", MODE_PRIVATE);
prefs.edit().putString("username", "admin").apply();
```

**File Format Example:**
```xml
<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <string name="username">admin</string>
    <boolean name="is_premium" value="false" />
</map>
```

**Access via ADB:**
```bash
adb shell cat /data/data/com.example.app/shared_prefs/settings.xml
```

**Characteristics:**
- Automatic XML serialization/deserialization
- Thread-safe read/write operations
- Supports primitive types and string sets
- Commits can be synchronous (`commit()`) or asynchronous (`apply()`)

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:98-108]()

### 4. SQLite Database

SQLite provides relational database storage for structured data. Databases are stored in `/data/data/<package_name>/databases/` with companion files for write-ahead logging (`.db-wal`) and shared memory (`.db-shm`).

**API Pattern:**
```java
SQLiteDatabase db = openOrCreateDatabase("user.db", MODE_PRIVATE, null);
db.execSQL("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)");
```

**Query via ADB:**
```bash
adb shell "sqlite3 /data/data/com.example.app/databases/user.db 'SELECT * FROM users;'"
```

**Database Files:**
- `user.db` - Main database file
- `user.db-shm` - Shared memory file for WAL mode
- `user.db-wal` - Write-Ahead Log for transaction durability

**Characteristics:**
- Full SQL query support
- ACID transaction guarantees
- Write-Ahead Logging (WAL) mode for concurrent access
- Automatic schema versioning support

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:112-121]()

---

## Storage Data Flow

The following diagram illustrates how data flows from application code through Android APIs to the filesystem, showing the relationship between storage mechanisms and actual file locations.

```mermaid
graph TB
    subgraph "Application Code Layer"
        APPCODE["Application Java/Kotlin Code"]
    end
    
    subgraph "Android Framework APIs"
        CTXAPI["Context.getFilesDir()<br/>Context.getCacheDir()"]
        ENVAPI["Environment.getExternalStorageDirectory()"]
        PREFAPI["Context.getSharedPreferences('name', MODE)"]
        SQLAPI["Context.openOrCreateDatabase('db', MODE, null)"]
    end
    
    subgraph "Storage Implementation"
        FILEIMP["FileOutputStream<br/>FileInputStream"]
        PREFIMP["SharedPreferencesImpl<br/>EditorImpl"]
        SQLIMP["SQLiteDatabase<br/>SQLiteOpenHelper"]
    end
    
    subgraph "Filesystem Destinations"
        INTPATH["/data/data/<pkg>/files/<br/>config.json, logs/"]
        CACHEPATH["/data/data/<pkg>/cache/<br/>temp files"]
        EXTPATH["/sdcard/Android/data/<pkg>/<br/>public files"]
        PREFPATH["/data/data/<pkg>/shared_prefs/<br/>settings.xml"]
        DBPATH["/data/data/<pkg>/databases/<br/>user.db, user.db-wal"]
    end
    
    APPCODE --> CTXAPI
    APPCODE --> ENVAPI
    APPCODE --> PREFAPI
    APPCODE --> SQLAPI
    
    CTXAPI --> FILEIMP
    ENVAPI --> FILEIMP
    PREFAPI --> PREFIMP
    SQLAPI --> SQLIMP
    
    FILEIMP --> INTPATH
    FILEIMP --> CACHEPATH
    FILEIMP --> EXTPATH
    PREFIMP --> PREFPATH
    SQLIMP --> DBPATH
    
    style INTPATH fill:#f9f9f9
    style CACHEPATH fill:#f9f9f9
    style EXTPATH fill:#f9f9f9
    style PREFPATH fill:#f9f9f9
    style DBPATH fill:#f9f9f9
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:74-121]()

---

## Reverse Engineering Storage Analysis

Analyzing application storage is a critical component of Android reverse engineering. The curriculum covers multiple techniques for extracting, modifying, and monitoring storage operations.

### Storage Extraction Workflow

```mermaid
graph TB
    APK["APK Package<br/>base.apk"]
    
    subgraph "Extraction Methods"
        PULL["adb pull /data/app/<pkg>/base.apk"]
        RUNASPULL["adb shell run-as <pkg><br/>cp file /sdcard/"]
        ROOTPULL["adb shell (root)<br/>cp /data/data/<pkg>/"]
    end
    
    subgraph "Target Data"
        DB["SQLite Databases<br/>/databases/user.db"]
        PREFS["SharedPreferences<br/>/shared_prefs/settings.xml"]
        FILES["Internal Files<br/>/files/config.json"]
        CACHE["Cache Files<br/>/cache/"]
    end
    
    subgraph "Analysis Tools"
        SQLITE["sqlite3<br/>DB Browser for SQLite"]
        XMLPARSE["XML Parser<br/>Text Editor"]
        FILEANALYZE["File Analysis<br/>strings, hexdump"]
    end
    
    APK --> PULL
    DB --> RUNASPULL
    DB --> ROOTPULL
    PREFS --> RUNASPULL
    PREFS --> ROOTPULL
    FILES --> RUNASPULL
    FILES --> ROOTPULL
    
    RUNASPULL --> DB
    RUNASPULL --> PREFS
    RUNASPULL --> FILES
    ROOTPULL --> DB
    ROOTPULL --> PREFS
    ROOTPULL --> FILES
    ROOTPULL --> CACHE
    
    DB --> SQLITE
    PREFS --> XMLPARSE
    FILES --> FILEANALYZE
    
    style DB fill:#f9f9f9
    style PREFS fill:#f9f9f9
    style FILES fill:#f9f9f9
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:124-173]()

### 1. APK Resource Extraction

Extract the APK package and decompile resources to analyze storage-related configurations:

```bash
adb pull /data/app/com.example.app/base.apk .
apktool d base.apk -o output/
```

Examine `AndroidManifest.xml` for storage permissions:
```xml
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"/>
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"/>
```

Repackage and sign:
```bash
apktool b output -o modded.apk
jarsigner -verbose -keystore my.keystore modded.apk alias_name
adb install modded.apk
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:125-141]()

### 2. SQLite Database Extraction

Export database contents using `sqlite3` command-line tool:

```bash
# Dump entire database structure and data
adb shell "sqlite3 /data/data/com.example.app/databases/user.db .dump"

# Execute specific query
adb shell "sqlite3 /data/data/com.example.app/databases/user.db 'SELECT * FROM users;'"

# Pull database for local analysis
adb pull /data/data/com.example.app/databases/user.db .
sqlite3 user.db
```

**Database File Components:**
- `user.db` - Main database file containing schema and data
- `user.db-shm` - Shared memory file for WAL coordination
- `user.db-wal` - Write-Ahead Log containing uncommitted transactions

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:144-154](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:193-197]()

### 3. SharedPreferences Hooking with Frida

Monitor and modify SharedPreferences operations at runtime using Frida:

```javascript
Java.perform(function() {
    var SharedPreferences = Java.use("android.app.SharedPreferencesImpl");
    SharedPreferences.getString.implementation = function(key, defValue) {
        console.log("Hooked SharedPreferences: " + key);
        return this.getString(key, defValue);
    };
});
```

Execute Frida script:
```bash
frida -U -n com.example.app -e "..."
```

**Hookable Classes:**
- `android.app.SharedPreferencesImpl` - Core implementation
- `android.app.SharedPreferencesImpl$EditorImpl` - Edit operations
- `android.app.ContextImpl.getSharedPreferences()` - Preference creation

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:157-172](), [README.md:57-58]()

### 4. File Access Interception

Hook file operations to monitor and log all file access patterns:

**Frida File Hooking:**
```javascript
Java.perform(function() {
    var File = Java.use("java.io.File");
    File.getAbsolutePath.implementation = function() {
        console.log("File Accessed: " + this.getAbsolutePath());
        return this.getAbsolutePath();
    };
});
```

**Xposed File Hooking:**
```java
findAndHookMethod("java.io.FileInputStream", "open", String.class, new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) {
        Log.d("Xposed", "File opened: " + param.args[0]);
    }
});
```

**Hookable File APIs:**
- `java.io.File.getAbsolutePath()`
- `java.io.FileInputStream.open()`
- `java.io.FileOutputStream.write()`
- `android.content.Context.openFileInput()`
- `android.content.Context.openFileOutput()`

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:175-185](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:204-212]()

---

## Storage Security Considerations

Android storage security relies on multiple layers of protection that must be understood for effective reverse engineering and security analysis.

### Access Control Mechanisms

| Protection Layer | Mechanism | Bypass Technique |
|-----------------|-----------|------------------|
| **UID Isolation** | Each app runs with unique UID; filesystem DAC enforces isolation | Root access or `run-as` command |
| **SELinux MAC** | Type enforcement policies restrict file access | SELinux permissive mode (requires root) |
| **Permission System** | Runtime permissions for external storage | Permission grant via `adb shell pm grant` |
| **App Sandbox** | Process isolation prevents inter-app access | Xposed/Frida framework hooks |
| **Signature Protection** | Shared UID requires same signing key | APK re-signing with matching certificate |

**Sources:** [README.md:33-34](), [README.md:40]()

### Storage Access Patterns

```mermaid
graph TB
    APP["Application Process<br/>UID: 10XXX"]
    
    subgraph "Access Control Checks"
        DAC["DAC Check<br/>File owner == Process UID"]
        MAC["SELinux MAC Check<br/>Type enforcement"]
        PERM["Permission Check<br/>Runtime permissions"]
    end
    
    subgraph "Storage Locations"
        PRIVATE["/data/data/<pkg>/<br/>Owner: app UID<br/>Mode: 0700"]
        SHARED["/sdcard/Android/data/<pkg>/<br/>World readable<br/>Requires permission"]
    end
    
    APP --> DAC
    DAC --> MAC
    MAC --> PERM
    
    PERM -->|"Allow"| PRIVATE
    PERM -->|"Allow + Permission"| SHARED
    PERM -->|"Deny"| BLOCKED["Access Denied<br/>SecurityException"]
    
    style PRIVATE fill:#f9f9f9
    style SHARED fill:#f9f9f9
    style BLOCKED fill:#f9f9f9
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:49-60]()

---

## Practical Analysis Techniques

The curriculum provides hands-on techniques for analyzing application storage during reverse engineering activities.

### Querying Storage Paths

List all application data directories:
```bash
adb shell ls /data/data/
```

Examine specific application structure:
```bash
adb shell ls -l /data/data/com.example.app/
```

View subdirectory contents:
```bash
adb shell ls /data/data/com.example.app/databases/
adb shell cat /data/data/com.example.app/shared_prefs/settings.xml
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:15-69](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:189-192]()

### Modifying SharedPreferences

Direct XML manipulation via ADB:
```bash
# View current preferences
adb shell cat /data/data/com.example.app/shared_prefs/settings.xml

# Modify preferences (requires root)
adb shell "echo '<string name=\"is_premium\">true</string>' >> /data/data/com.example.app/shared_prefs/settings.xml"
```

**Note:** Applications cache SharedPreferences in memory, so direct file modifications may require application restart to take effect.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:198-202]()

### SQLite Data Extraction

Export and analyze SQLite databases locally:
```bash
# Pull database file
adb pull /data/data/com.example.app/databases/user.db .

# Open with sqlite3
sqlite3 user.db

# View schema
.schema

# Query data
SELECT * FROM users;
```

**Alternative:** Use DB Browser for SQLite GUI tool for visual analysis.

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:193-197]()

---

## Tool Integration

The storage analysis techniques integrate with various reverse engineering tools covered in the curriculum.

### Tool Ecosystem for Storage Analysis

| Tool | Primary Use | Storage Capabilities |
|------|-------------|---------------------|
| `jadx` | Java decompilation | Analyze storage API usage in decompiled code |
| `apktool` | APK unpacking/repacking | Modify `AndroidManifest.xml` permissions |
| `Frida` | Dynamic instrumentation | Hook storage API calls at runtime |
| `Xposed` | Framework-level hooks | Intercept storage operations system-wide |
| `adb` | Android Debug Bridge | Pull/push files, query storage paths |
| `sqlite3` | Database CLI | Query and dump SQLite databases |
| `DB Browser for SQLite` | Database GUI | Visual database inspection |

**Sources:** [README.md:112-119](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:221-224]()

---

## References and Further Reading

**Official Documentation:**
- Android Storage Guide: https://developer.android.com/training/data-storage
- SQLite on Android: https://developer.android.com/training/data-storage/sqlite

**Reverse Engineering Resources:**
- Frida File Hooking: https://frida.re
- SQLite Browser: https://github.com/sqlitebrowser/sqlitebrowser

**Related Curriculum Days:**
- Day 12: Android Permission System (see [Android Permission System](#4.3))
- Day 13: Android APP Directory Structure
- Day 27: Dynamic Debugging Introduction
- Day 28-29: Frida Hook Java Methods

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_13_Struktur_Direktori_Android_APP.md:216-224](), [README.md:32-34](), [README.md:56-58]()

---

# Page: ARM Assembly Programming

# ARM Assembly Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md](AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers ARM assembly programming fundamentals as applied to Android reverse engineering. ARM assembly is the low-level instruction set that Android native code executes on the CPU. Understanding ARM assembly is essential for analyzing native libraries (`.so` files), debugging JNI code, and reversing obfuscated or protected applications.

This page covers ARM32 (ARMv7) and ARM64 (ARMv8/AArch64) architectures, instruction sets, register conventions, assembly/linking workflows, and debugging techniques. For information about CPU instruction set architecture concepts and CISC vs. RISC, see the curriculum materials in Day 3. For native library analysis in the context of APK reverse engineering, see section [3.2](#3.2) covering UnCrackable-Level2.

**Sources:** [README.md:17-42](), [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:1-180]()

---

## ARM Register Architecture

ARM processors organize registers differently between 32-bit and 64-bit architectures. Understanding register usage is fundamental to reading and writing ARM assembly code.

### Register Organization

```mermaid
graph TB
    subgraph ARM32["ARM32 (ARMv7) Register Set"]
        GP32["General Purpose: R0-R12"]
        SP32["SP (R13): Stack Pointer"]
        LR32["LR (R14): Link Register"]
        PC32["PC (R15): Program Counter"]
    end
    
    subgraph ARM64["ARM64 (AArch64) Register Set"]
        GP64["General Purpose: X0-X30"]
        SP64["SP: Stack Pointer"]
        LR64["LR (X30): Link Register"]
        PC64["PC: Program Counter"]
    end
    
    GP32 --> |"Function args (R0-R3)"| FuncArgs32["Function Arguments<br/>Return Values"]
    GP64 --> |"Function args (X0-X7)"| FuncArgs64["Function Arguments<br/>Return Values"]
    
    LR32 --> RetAddr32["Stores return address<br/>for BL instruction"]
    LR64 --> RetAddr64["Stores return address<br/>for BL instruction"]
    
    SP32 --> Stack32["Stack frame management"]
    SP64 --> Stack64["Stack frame management"]
```

### Register Comparison Table

| **Register Type** | **ARM32** | **ARM64** | **Purpose** |
|------------------|-----------|-----------|-------------|
| General Purpose | R0 - R12 | X0 - X30 | Data operations, function parameters |
| Stack Pointer | SP (R13) | SP | Points to top of stack |
| Link Register | LR (R14) | LR (X30) | Stores function return address |
| Program Counter | PC (R15) | PC | Points to current instruction |
| Function Args | R0 - R3 | X0 - X7 | First arguments passed to functions |
| Return Value | R0 | X0 | Function return value |

The key differences:
- ARM64 provides more general-purpose registers (31 vs 13)
- ARM64 uses 64-bit registers (X0-X30) with 32-bit access via W0-W30
- ARM64 can pass more arguments in registers (8 vs 4)

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:12-27]()

---

## Instruction Set

ARM assembly instructions fall into three main categories: data processing, memory access, and control flow. Each instruction typically follows the pattern `OPCODE destination, source1, source2`.

### Data Processing Instructions

```mermaid
graph LR
    subgraph DataProcessing["Data Processing Instructions"]
        MOV["MOV<br/>Move/Assignment"]
        ADD["ADD<br/>Addition"]
        SUB["SUB<br/>Subtraction"]
        MUL["MUL<br/>Multiplication"]
        CMP["CMP<br/>Compare"]
    end
    
    MOV --> Example1["MOV R0, #5<br/>R0 = 5"]
    ADD --> Example2["ADD R0, R0, #10<br/>R0 = R0 + 10"]
    SUB --> Example3["SUB R0, R0, #2<br/>R0 = R0 - 2"]
    MUL --> Example4["MUL R0, R1, R2<br/>R0 = R1 * R2"]
    CMP --> Example5["CMP R0, R1<br/>Compare R0 and R1<br/>Set flags"]
```

### Memory Access Instructions

```mermaid
graph TB
    subgraph MemoryOps["Memory Access Instructions"]
        LDR["LDR<br/>Load from Memory"]
        STR["STR<br/>Store to Memory"]
    end
    
    Memory["Memory Address Space"]
    Registers["Registers"]
    
    Memory -->|"LDR R0, [R1]<br/>R0 = *R1"| LDR
    LDR --> Registers
    
    Registers --> STR
    STR -->|"STR R0, [R1]<br/>*R1 = R0"| Memory
```

### Control Flow Instructions

```mermaid
graph TB
    subgraph ControlFlow["Control Flow Instructions"]
        B["B<br/>Unconditional Branch"]
        BL["BL<br/>Branch with Link<br/>(Function Call)"]
        BX["BX LR<br/>(ARM32 Return)"]
        RET["RET<br/>(ARM64 Return)"]
    end
    
    B --> DirectJump["B label<br/>Jump to label"]
    BL --> FuncCall["BL func<br/>Call function<br/>Save return address in LR"]
    BX --> Return32["BX LR<br/>Return to LR address"]
    RET --> Return64["RET<br/>Return to LR address"]
```

### Complete Instruction Reference

| **Instruction** | **Operation** | **ARM32 Syntax** | **ARM64 Syntax** | **Description** |
|----------------|---------------|------------------|------------------|-----------------|
| `MOV` | Assignment | `MOV R0, #5` | `MOV X0, #5` | Move immediate value to register |
| `ADD` | Addition | `ADD R0, R0, #10` | `ADD X0, X0, #10` | Add operands and store result |
| `SUB` | Subtraction | `SUB R0, R0, #2` | `SUB X0, X0, #2` | Subtract and store result |
| `MUL` | Multiplication | `MUL R0, R1, R2` | `MUL X0, X1, X2` | Multiply registers |
| `LDR` | Load Register | `LDR R0, [R1]` | `LDR X0, [X1]` | Load from memory address in R1/X1 |
| `STR` | Store Register | `STR R0, [R1]` | `STR X0, [X1]` | Store to memory address in R1/X1 |
| `CMP` | Compare | `CMP R0, R1` | `CMP X0, X1` | Compare and set flags |
| `B` | Branch | `B label` | `B label` | Unconditional jump to label |
| `BL` | Branch Link | `BL func` | `BL func` | Call function, save return address |
| `RET` | Return | `BX LR` | `RET` | Return from function |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:30-51](), [README.md:26-29]()

---

## Assembly and Linking Workflow

ARM assembly code follows a standard workflow using GNU toolchain utilities `as` (assembler) and `ld` (linker).

```mermaid
graph LR
    SourceCode["Source Code<br/>.s or .S file"]
    Assembler["GNU Assembler<br/>as"]
    ObjectFile["Object File<br/>.o file"]
    Linker["Linker<br/>ld"]
    Executable["Executable<br/>ELF binary"]
    
    SourceCode -->|"as -o file.o file.s"| Assembler
    Assembler --> ObjectFile
    ObjectFile -->|"ld -o file file.o"| Linker
    Linker --> Executable
    Executable -->|"./file"| Execution["Program Execution"]
```

### Basic Assembly File Structure

The assembly file typically contains three sections:

```mermaid
graph TB
    AsmFile[".s Assembly File"]
    
    AsmFile --> GlobalSection[".global _start<br/>Entry Point Declaration"]
    AsmFile --> DataSection[".section .data<br/>Initialized Data"]
    AsmFile --> TextSection[".section .text<br/>Executable Code"]
    
    DataSection --> DataContent["msg: .asciz 'Hello'<br/>len = . - msg"]
    TextSection --> CodeContent["_start:<br/>MOV R0, #1<br/>LDR R1, =msg<br/>..."]
```

### Example Build Process

The curriculum provides a complete Hello World example demonstrating the assembly and linking workflow:

**Assembly File Structure** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:56-72]()):
```assembly
.global _start
.section .data
msg:    .asciz "Hello, ARM!\n"
len = . - msg

.section .text
_start:
    MOV R0, #1          @ File descriptor 1 (stdout)
    LDR R1, =msg        @ Load string address
    LDR R2, =len        @ Load string length
    MOV R7, #4          @ write() syscall number
    SWI 0               @ Trigger syscall

    MOV R7, #1          @ exit() syscall number
    SWI 0
```

**Build Commands** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:73-78]()):
```bash
as -o hello.o hello.s
ld -o hello hello.o
./hello
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:54-78]()

---

## Calling Conventions and Interoperability

ARM assembly code can interoperate with C/C++ code following ARM Procedure Call Standard (APCS) conventions.

```mermaid
graph TB
    subgraph CallingConvention["ARM Calling Convention"]
        Args["Arguments<br/>ARM32: R0-R3<br/>ARM64: X0-X7"]
        RetVal["Return Value<br/>ARM32: R0<br/>ARM64: X0"]
        LinkReg["Link Register<br/>Stores return address"]
    end
    
    subgraph CCode["C Function"]
        CFunc["long add_numbers(long a, long b)"]
    end
    
    subgraph AsmCode["Assembly Implementation"]
        AsmFunc["add_numbers:<br/>ADD X0, X0, X1<br/>RET"]
    end
    
    CCode -->|"Maps to"| AsmCode
    Args -->|"X0=a, X1=b"| AsmFunc
    AsmFunc -->|"X0=result"| RetVal
```

### Function Call Example

The curriculum demonstrates C-to-Assembly interoperability with an addition function:

**Assembly Implementation** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:82-94]()):
```assembly
.global add_numbers
add_numbers:
    ADD X0, X0, X1  @ X0 = X0 + X1
    RET             @ Return
```

**Equivalent C Code** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:89-94]()):
```c
long add_numbers(long a, long b) {
    return a + b;
}
```

**Calling Assembly from Assembly** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:98-118]()):
```assembly
.global _start
_start:
    MOV X0, #5           @ First argument: a = 5
    MOV X1, #3           @ Second argument: b = 3
    BL add_numbers       @ Call function
    B _start             @ Loop

.global add_numbers
add_numbers:
    ADD X0, X0, X1       @ Result in X0
    RET                  @ Return to caller
```

### Calling Convention Rules

| **Element** | **ARM32** | **ARM64** |
|------------|----------|----------|
| Integer/Pointer Args | R0, R1, R2, R3 | X0, X1, X2, X3, X4, X5, X6, X7 |
| Additional Args | Stack | Stack |
| Return Value | R0 | X0 |
| Return Address | LR (R14) | LR (X30) |
| Return Instruction | `BX LR` | `RET` |
| Callee-Saved | R4-R11 | X19-X29 |
| Caller-Saved | R0-R3, R12 | X0-X18 |

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:82-126]()

---

## Debugging ARM Assembly

GDB (GNU Debugger) is the primary tool for debugging ARM assembly programs. It provides single-step execution, register inspection, and breakpoint capabilities.

```mermaid
graph TB
    Program["ARM Executable"]
    GDB["gdb ./program"]
    
    GDB --> Commands["Debugging Commands"]
    
    Commands --> Disasm["disassemble _start<br/>View disassembled code"]
    Commands --> InfoReg["info registers<br/>Display register values"]
    Commands --> Break["break _start<br/>Set breakpoint"]
    Commands --> Run["run<br/>Execute program"]
    Commands --> Step["stepi<br/>Single-step instruction"]
    Commands --> Examine["x/10wx $sp<br/>Examine memory"]
    
    Disasm --> Output1["Show instructions<br/>at entry point"]
    InfoReg --> Output2["R0-R15 or X0-X30<br/>values"]
    Break --> Output3["Pause execution<br/>at breakpoint"]
    Run --> Output4["Start program<br/>under debugger"]
    Step --> Output5["Execute one<br/>instruction"]
    Examine --> Output6["Display stack<br/>contents"]
```

### GDB Command Reference

The curriculum provides these essential GDB commands for debugging ARM assembly (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:129-142]()):

| **Command** | **Purpose** | **Example** |
|------------|------------|-------------|
| `gdb ./hello` | Start GDB on executable | `gdb ./hello` |
| `disassemble _start` | Disassemble function | Shows assembly instructions |
| `info registers` | Display register values | Shows R0-R15 or X0-X30 |
| `break _start` | Set breakpoint | Pauses at `_start` |
| `run` | Execute program | Runs until breakpoint |
| `stepi` | Single-step instruction | Executes one instruction |
| `continue` | Continue execution | Runs to next breakpoint |
| `x/10wx $sp` | Examine memory | Shows 10 words at stack pointer |

### Debugging Workflow

```mermaid
graph LR
    Start["Launch GDB<br/>gdb ./program"]
    SetBreak["Set Breakpoint<br/>break _start"]
    Run["Run Program<br/>run"]
    InspectReg["Inspect Registers<br/>info registers"]
    Step["Single Step<br/>stepi"]
    InspectMem["Examine Memory<br/>x/10wx $sp"]
    Continue["Continue<br/>continue"]
    
    Start --> SetBreak
    SetBreak --> Run
    Run --> InspectReg
    InspectReg --> Step
    Step --> InspectMem
    InspectMem --> Decision{"More<br/>debugging?"}
    Decision -->|Yes| Step
    Decision -->|No| Continue
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:129-142]()

---

## System Call Interface

ARM assembly interacts with the operating system through system calls. The calling convention differs between ARM32 and ARM64.

### ARM32 System Call Mechanism

```mermaid
graph LR
    Prepare["Prepare System Call"]
    R0["R0: File Descriptor"]
    R1["R1: Buffer Address"]
    R2["R2: Buffer Length"]
    R7["R7: Syscall Number"]
    SWI["SWI 0<br/>Trigger Syscall"]
    Kernel["Linux Kernel"]
    
    Prepare --> R0
    Prepare --> R1
    Prepare --> R2
    Prepare --> R7
    R0 --> SWI
    R1 --> SWI
    R2 --> SWI
    R7 --> SWI
    SWI --> Kernel
```

### Common System Calls

| **System Call** | **ARM32 Number (R7)** | **ARM64 Number (X8)** | **Arguments** |
|----------------|---------------------|---------------------|---------------|
| `exit` | 1 | 93 | R0/X0: exit code |
| `read` | 3 | 63 | R0/X0: fd, R1/X1: buffer, R2/X2: count |
| `write` | 4 | 64 | R0/X0: fd, R1/X1: buffer, R2/X2: count |
| `open` | 5 | 56 | R0/X0: filename, R1/X1: flags |
| `close` | 6 | 57 | R0/X0: fd |

The Hello World example demonstrates the `write()` syscall (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:64-71]()):
```assembly
MOV R0, #1          @ File descriptor 1 (stdout)
LDR R1, =msg        @ Load string address
LDR R2, =len        @ Load string length
MOV R7, #4          @ write() syscall
SWI 0               @ Trigger syscall
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:56-78]()

---

## Practical Applications in Android Reverse Engineering

ARM assembly knowledge is applied throughout the reverse engineering curriculum in multiple contexts:

### Native Library Analysis

```mermaid
graph TB
    APK["APK File"]
    Native["lib/armeabi-v7a/libnative.so<br/>lib/arm64-v8a/libnative.so"]
    
    APK --> Native
    
    Native --> Analysis["Analysis Techniques"]
    
    Analysis --> IDA["IDA Pro<br/>Disassemble .so files"]
    Analysis --> Ghidra["Ghidra<br/>Decompile ARM code"]
    Analysis --> GDB["GDB/LLDB<br/>Debug native code"]
    Analysis --> Frida["Frida<br/>Hook native functions"]
    
    IDA --> AsmView["View ARM instructions<br/>Identify algorithms"]
    Ghidra --> PseudoCode["Generate C pseudocode<br/>from ARM"]
    GDB --> Runtime["Runtime inspection<br/>Register values"]
    Frida --> Hook["Interceptor.attach<br/>Native function hooks"]
```

### Curriculum Integration

The ARM assembly concepts covered in this document are applied in these curriculum stages:

**Stage 1 - Foundations** (Day 5-9, 15-18):
- Day 5: Assembly Language Basics
- Day 6: x86 vs. ARM Assembly comparison
- Day 7: ARM Instruction Parsing (`MOV`, `ADD`, `SUB`, `LDR`, `STR`)
- Day 8: Function Calling and Returns (`BL`, `BX`, `RET`)
- Day 9: Android CPU Architecture (ARMv7, ARMv8, ARM64)
- Day 15: Writing ARM Assembly Code (experiments)
- Day 16: Disassembly Tools (IDA Pro, Ghidra)
- Day 18: Native Layer Debugging (LLDB/GDB)

**Stage 2 - APK Reverse** (Day 30):
- Day 30: Reversing JNI and Native Methods

**Sources:** [README.md:17-42](), [README.md:45-71]()

---

## Reference Materials

### Official ARM Documentation

The official ARM documentation provides comprehensive instruction set references:

- ARM Developer Documentation: https://developer.arm.com/documentation
- ARM Instruction Sets: https://developer.arm.com/architectures/instruction-sets

### Debugging Tools

- GDB (GNU Debugger): https://sourceware.org/gdb/
- Used throughout the curriculum for native code debugging

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:165-172]()

---

## Practical Exercises

The curriculum includes hands-on exercises for ARM assembly programming:

### Exercise 1: Hello World Program
Assemble and execute a basic Hello World program that uses system calls.

**Build Commands** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:146-151]()):
```bash
as -o hello.o hello.s
ld -o hello hello.o
./hello
```

### Exercise 2: Addition Function
Write and call an assembly function that performs addition.

**Build Commands** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:152-157]()):
```bash
as -o add.o add.s
ld -o add add.o
./add
```

### Exercise 3: Debug with GDB
Use GDB to step through assembly code and inspect registers.

**Debug Commands** (from [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:158-161]()):
```bash
gdb ./hello
```

**Sources:** [AndroidReverse101_Indonesian/Tahap_1_Dasar_Komputer_Konsep_Reverse/Day_15_Eksperimen_Menulis_Kode_ARM_Assembly.md:145-162]()

---

# Page: Tools and Ecosystem

# Tools and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive documentation of the reverse engineering tools, external learning resources, community platforms, and professional development opportunities referenced throughout the AndroidReverse101 curriculum. It covers the complete toolchain for Android reverse engineering, from static analysis and dynamic instrumentation to network interception and binary debugging, as well as the broader ecosystem of learning resources, CTF platforms, bug bounty programs, and security conferences.

For information about the learning curriculum structure, see [Learning Curriculum](#2). For practical application of these tools in challenges, see [Crackme Challenges](#3). For detailed technical deep-dives on Android internals, see [Android Internals Deep Dives](#4).

---

## Tool Classification and Purpose

The AndroidReverse101 curriculum integrates a comprehensive toolchain organized by analysis methodology and attack surface. Tools are categorized into five primary domains: static analysis, dynamic instrumentation, network interception, binary debugging, and hardening/protection analysis.

**Static Analysis Tools**

| Tool | Primary Function | Target Components | Curriculum Introduction |
|------|-----------------|-------------------|------------------------|
| `jadx` | Java decompiler | DEX bytecode → Java source | Day 22 |
| `apktool` | Resource unpacker/repacker | APK structure, resources, Smali | Day 22, Day 26 |
| `baksmali` | DEX disassembler | classes.dex → Smali assembly | Day 23, Day 24 |
| `dex2jar` | DEX to JAR converter | classes.dex → JAR format | Day 22 |
| IDA Pro | Binary disassembler/decompiler | Native libraries (.so files) | Day 16, Day 30 |
| Ghidra | Reverse engineering framework | Native binaries, ARM assembly | Day 16 |
| Hopper | Disassembler (macOS) | Native binaries | Day 16 |

**Dynamic Analysis Tools**

| Tool | Primary Function | Hook Level | Curriculum Introduction |
|------|-----------------|------------|------------------------|
| Frida | Dynamic instrumentation framework | Java + Native | Day 28-29 |
| Xposed Framework | System-level hooking framework | Java (Dalvik/ART) | Day 31 |
| `logcat` | System log monitoring | Android runtime logs | Day 27 |
| LLDB | Native debugger | Native libraries (.so) | Day 18 |
| GDB | GNU debugger | Native binaries, ARM code | Day 15, Day 18 |

**Network Analysis Tools**

| Tool | Primary Function | Protocol Support | Curriculum Introduction |
|------|-----------------|------------------|------------------------|
| Burp Suite | HTTP/HTTPS proxy and interceptor | HTTP, WebSocket | Day 33, Day 36 |
| Charles | HTTP monitoring proxy | HTTP/HTTPS | Day 33 |
| Fiddler | Web debugging proxy | HTTP/HTTPS | Supplementary |
| Wireshark | Packet capture and analysis | All protocols | Day 36 |
| mitmproxy | Interactive HTTPS proxy | HTTP/HTTPS | Supplementary |
| reqable | API inspection tool | REST, GraphQL | Supplementary |

Sources: [README.md:111-119]()

---

## Static Analysis Tool Workflow

```mermaid
graph TB
    APK["APK Package<br/>app.apk"]
    
    subgraph "Decompilation Pipeline"
        Jadx["jadx<br/>Java Decompiler"]
        JadxOut["Java Source Code<br/>.java files"]
        
        Apktool["apktool d app.apk<br/>Resource Unpacker"]
        ApktoolOut["Unpacked Resources<br/>+ Smali Files"]
        
        Baksmali["baksmali d classes.dex<br/>DEX Disassembler"]
        SmaliOut["Smali Assembly<br/>.smali files"]
        
        Dex2jar["dex2jar app.apk<br/>DEX to JAR"]
        JarOut["JAR Archive<br/>app.jar"]
    end
    
    subgraph "Native Analysis Pipeline"
        SO["Native Libraries<br/>libnative.so"]
        
        IDA["IDA Pro<br/>Binary Disassembler"]
        IDAOut["ARM Assembly<br/>+ Pseudocode"]
        
        Ghidra["Ghidra<br/>RE Framework"]
        GhidraOut["Decompiled C Code<br/>+ CFG Analysis"]
        
        Readelf["readelf -a<br/>ELF Parser"]
        ELFOut["ELF Structure<br/>Symbols, Sections"]
    end
    
    subgraph "Repackaging Pipeline"
        ModSmali["Modified Smali<br/>Patched Logic"]
        ApktoolB["apktool b<br/>Rebuild APK"]
        Unsigned["Unsigned APK<br/>app_modified.apk"]
        Jarsigner["jarsigner<br/>APK Signing"]
        Signed["Signed APK<br/>app_signed.apk"]
    end
    
    APK --> Jadx --> JadxOut
    APK --> Apktool --> ApktoolOut
    APK --> Baksmali
    APK --> Dex2jar --> JarOut
    
    ApktoolOut --> SmaliOut
    
    APK --> SO
    SO --> IDA --> IDAOut
    SO --> Ghidra --> GhidraOut
    SO --> Readelf --> ELFOut
    
    SmaliOut --> ModSmali
    ModSmali --> ApktoolB --> Unsigned
    Unsigned --> Jarsigner --> Signed
```

**Diagram: Static Analysis and Repackaging Workflow**

This diagram maps the complete static analysis pipeline from APK extraction through decompilation, native analysis, and repackaging. The decompilation pipeline shows how `jadx` targets high-level Java source recovery, while `apktool` and `baksmali` provide Smali-level access for precise modification. The native analysis pipeline demonstrates three complementary approaches: IDA Pro for assembly-level analysis, Ghidra for decompilation and control flow graphs, and `readelf` for ELF structure inspection. The repackaging pipeline shows the workflow taught in Day 26: Smali modification → `apktool b` rebuild → `jarsigner` signing.

Sources: [README.md:111-119](), Day 22 curriculum reference, Day 26 curriculum reference

---

## Dynamic Instrumentation Architecture

```mermaid
graph TB
    subgraph "Android Application Process"
        JavaLayer["Java/Kotlin Layer<br/>Dalvik/ART VM"]
        NativeLayer["Native Layer<br/>JNI + .so Libraries"]
        
        JavaMethod["Java Methods<br/>isVip(), onCreate()"]
        JNIMethod["JNI Functions<br/>Java_com_pkg_checkSecret"]
        NativeFunc["Native Functions<br/>AES_decrypt(), strcmp()"]
    end
    
    subgraph "Frida Instrumentation"
        FridaServer["frida-server<br/>Runtime on Device"]
        FridaScript["Frida Script<br/>JavaScript Hooks"]
        
        JavaHook["Java.use('com.pkg.MainActivity')<br/>Hook Java Methods"]
        NativeHook["Interceptor.attach(addr)<br/>Hook Native Functions"]
        
        JavaOverride["implementation: function()<br/>Override Return Value"]
        NativeReplace["onEnter/onLeave<br/>Modify Arguments/Return"]
    end
    
    subgraph "Xposed Framework"
        XposedModule["Xposed Module<br/>Java Hook Module"]
        XposedAPI["XposedHelpers.findAndHookMethod"]
        
        BeforeHook["beforeHookedMethod<br/>Pre-execution Hook"]
        AfterHook["afterHookedMethod<br/>Post-execution Hook"]
    end
    
    subgraph "Native Debugging"
        LLDBDebugger["LLDB Debugger<br/>lldb-server"]
        Breakpoints["Breakpoints<br/>b 0x12345678"]
        StepExec["Step Execution<br/>si, ni, c"]
        MemInspect["Memory Inspection<br/>x/16x $sp"]
    end
    
    JavaMethod --> JavaHook
    JavaHook --> JavaOverride
    JavaOverride --> FridaScript
    
    NativeFunc --> NativeHook
    NativeHook --> NativeReplace
    NativeReplace --> FridaScript
    
    FridaScript --> FridaServer
    
    JavaMethod --> XposedAPI
    XposedAPI --> BeforeHook
    XposedAPI --> AfterHook
    BeforeHook --> XposedModule
    AfterHook --> XposedModule
    
    NativeFunc --> Breakpoints
    Breakpoints --> StepExec
    StepExec --> MemInspect
    MemInspect --> LLDBDebugger
```

**Diagram: Dynamic Instrumentation Tool Architecture**

This diagram illustrates the multi-layered dynamic analysis architecture. Frida provides unified instrumentation across Java and Native layers through `Java.use()` for Java method hooking (Day 28-29) and `Interceptor.attach()` for native function interception (Day 30). The Xposed Framework operates at the Java layer using `XposedHelpers.findAndHookMethod()` with `beforeHookedMethod` and `afterHookedMethod` callbacks (Day 31). Native debugging via LLDB provides low-level control with breakpoints, step execution, and memory inspection (Day 18). Each tool targets specific attack surfaces: Frida for rapid prototyping and runtime modification, Xposed for persistent system-level hooks, and LLDB for detailed native code analysis.

Sources: [README.md:111-119](), Day 28-29 curriculum reference, Day 31 curriculum reference, Day 18 curriculum reference

---

## Network Traffic Interception Stack

The network analysis toolchain enables protocol analysis, SSL/TLS interception, and API reverse engineering. The curriculum introduces these tools progressively, beginning with basic HTTPS interception (Day 33) and advancing to WebSocket analysis (Day 36).

```mermaid
graph LR
    subgraph "Android Device"
        App["Application<br/>Network Requests"]
        
        HTTP["HTTP/HTTPS<br/>REST APIs"]
        WS["WebSocket<br/>Real-time Comm"]
        TCP["TCP/UDP<br/>Custom Protocols"]
    end
    
    subgraph "Proxy Layer"
        BurpProxy["Burp Suite<br/>127.0.0.1:8080"]
        CharlesProxy["Charles Proxy<br/>127.0.0.1:8888"]
        MitmProxy["mitmproxy<br/>127.0.0.1:8080"]
    end
    
    subgraph "Packet Capture"
        Wireshark["Wireshark<br/>Raw Packet Capture"]
        Tcpdump["tcpdump<br/>CLI Packet Dump"]
    end
    
    subgraph "SSL/TLS Handling"
        CertPin["Certificate Pinning<br/>OkHttp, TrustManager"]
        PinBypass["Frida SSL Bypass<br/>Hook checkServerTrusted()"]
        ProxyCert["Proxy CA Certificate<br/>Burp/Charles Root CA"]
    end
    
    subgraph "Analysis Capabilities"
        Intercept["Request/Response<br/>Interception"]
        Modify["Parameter Modification<br/>Replay Attacks"]
        Decode["Protocol Decode<br/>JSON, Protobuf, GraphQL"]
    end
    
    App --> HTTP
    App --> WS
    App --> TCP
    
    HTTP --> CertPin
    CertPin --> PinBypass
    PinBypass --> BurpProxy
    
    HTTP --> CharlesProxy
    HTTP --> MitmProxy
    
    WS --> BurpProxy
    TCP --> Wireshark
    TCP --> Tcpdump
    
    BurpProxy --> ProxyCert
    CharlesProxy --> ProxyCert
    
    BurpProxy --> Intercept
    Intercept --> Modify
    Modify --> Decode
```

**Diagram: Network Analysis Tool Stack**

This diagram details the network interception pipeline. Applications generate HTTP/HTTPS, WebSocket, and TCP/UDP traffic. HTTP(S) requests encounter certificate pinning protections (`OkHttp.CertificatePinner`, custom `TrustManager` implementations), which must be bypassed using Frida hooks targeting `checkServerTrusted()` methods (Day 33). Proxy tools (Burp Suite on `127.0.0.1:8080`, Charles on `127.0.0.1:8888`, mitmproxy) require installation of their root CA certificates on the device. Wireshark and `tcpdump` provide raw packet capture for custom protocols. The analysis flow progresses from interception through modification (parameter tampering, replay attacks) to protocol decoding (JSON, Protobuf, GraphQL parsing). Burp Suite's WebSocket support enables real-time protocol analysis (Day 36).

Sources: [README.md:118](), Day 33 curriculum reference, Day 36 curriculum reference

---

## Tool Integration with Curriculum Progression

The curriculum introduces tools in a carefully sequenced order, ensuring students master foundational concepts before advancing to complex toolchains.

| Curriculum Stage | Days | Core Tools Introduced | Primary Skills |
|-----------------|------|----------------------|----------------|
| **Stage 1: Foundations** | 1-20 | IDA Pro, Ghidra, `objdump`, `readelf`, GDB, LLDB | Binary analysis, ELF structure, ARM assembly debugging |
| **Stage 2: APK Reverse** | 21-50 | `jadx`, `apktool`, `baksmali`, Frida, Xposed, Burp Suite, `logcat` | Java decompilation, Smali modification, dynamic hooking, SSL bypass |
| **Stage 3: Advanced** | 51-100 | DumpDex, IDA scripting, Frida advanced, custom unpackers | DEX unpacking, protocol analysis, vulnerability discovery |

**Stage 1 Tool Introduction (Day 16-18)**

- Day 16: Static binary analysis using IDA Pro, Ghidra, and Hopper for ARM disassembly
- Day 17: ELF file structure analysis using `readelf -a`, `-h`, `-l`, `-S` flags
- Day 18: Native debugging with LLDB (`lldb-server`) and GDB for `.so` file analysis

**Stage 2 Tool Introduction (Day 22-33)**

- Day 22: APK decompilation pipeline: `jadx` for Java source, `apktool d` for resources and Smali
- Day 23: DEX structure analysis using `baksmali d classes.dex`
- Day 26: APK repackaging: `apktool b`, signing with `jarsigner` or `apksigner`
- Day 27: Runtime monitoring with `adb logcat` filtering by tag and priority
- Day 28-29: Frida Java hooking: `Java.use()`, `implementation` overrides, `fridump`
- Day 30: Native hooking: `Interceptor.attach()`, `onEnter`, `onLeave` callbacks
- Day 31: Xposed module development: `XposedHelpers.findAndHookMethod()`
- Day 33: SSL pinning bypass using Burp Suite + Frida scripts targeting `OkHttpClient`, `TrustManager`

**Stage 3 Tool Introduction (Day 40-41)**

- Day 40: Hardening analysis: 360 Jiagu, Tencent Legu, Alibaba Cloud protectors
- Day 41: DEX unpacking using Frida-based DumpDex, memory dumping at `attachBaseContext()`

Sources: [README.md:17-70](), curriculum structure

---

## Hardening and Protection Tool Ecosystem

Android application hardening tools implement multi-layer protection mechanisms including DEX encryption, native code obfuscation, anti-debugging, and integrity checks. The curriculum addresses both commercial hardening solutions and reverse engineering countermeasures.

**Commercial Hardening Solutions**

| Vendor | Product | Protection Mechanisms | Reverse Engineering Challenges |
|--------|---------|----------------------|-------------------------------|
| 360 | 360加固 (360 Jiagu) | DEX shell encryption, SO obfuscation, anti-debugging | Shell identification, memory dumping, hook detection bypass |
| Tencent | 腾讯乐固 (Legu) | VMP virtualization, control flow flattening, string encryption | VM instruction parsing, CFG reconstruction |
| Alibaba | 阿里云加固 | Multi-DEX encryption, resource encryption, anti-tampering | DEX unpacking, signature verification bypass |

**Reverse Engineering Platforms**

| Platform | Capabilities | Use Cases |
|----------|-------------|-----------|
| Cuckoo Sandbox | Automated dynamic analysis, behavior monitoring | Malware analysis, API call tracing |
| VirusTotal | Multi-engine malware scanning, static analysis | APK reputation checking, initial triage |
| DroidBox | Android sandbox with TaintDroid integration | Data flow analysis, privacy leak detection |
| AndroBugs | Automated vulnerability scanner | Security audit, configuration analysis |
| QARK | Quick Android Review Kit | Code vulnerability scanning, insecure component detection |

**Anti-Debugging and Anti-Analysis Techniques**

The curriculum teaches recognition and bypass of common protection mechanisms:

- **ptrace-based debugging detection**: `ptrace(PTRACE_TRACEME, 0, 0, 0)` self-attachment (Day 39)
- **Debugger port detection**: Scanning `/proc/net/tcp` for debugger connections
- **Timing-based detection**: Comparing execution timestamps to detect single-stepping
- **Emulator detection**: Checking `ro.kernel.qemu`, `/system/bin/qemu`, specific files/properties
- **Root detection**: `su` binary checks, Superuser/Magisk detection, SafetyNet API

Sources: [README.md:116-119](), Day 39 curriculum reference, Day 40 curriculum reference

---

## External Learning Resources

The curriculum integrates with a comprehensive ecosystem of external learning materials, providing theoretical foundations, practical examples, and current research.

### Book Recommendations

| Title (Chinese) | Title (English) | Focus Areas | Curriculum Relevance |
|----------------|----------------|-------------|---------------------|
| Android 安全攻防实战 | Android Security: Attack and Defense | Practical attack techniques | Stage 2 hands-on methods |
| Android 逆向工程 | Android Reverse Engineering | Systematic RE methodology | All stages foundation |
| Android Hacker's Handbook | Android Hacker's Handbook | Comprehensive security analysis | Advanced Stage 3 topics |
| Android 漏洞与逆向分析 | Android Vulnerability & Reverse Analysis | Vulnerability research | Day 70 vulnerability discovery |
| Android 安全攻防权威指南 | Android Security: Authoritative Guide | Complete security framework | Comprehensive reference |

### Official Documentation and Developer Resources

| Resource | URL Pattern | Content Focus |
|----------|------------|---------------|
| Android Developers | `developer.android.com` | Official API documentation, architecture guides |
| Android 开发者官网 (CN) | `developer.android.google.cn` | Localized documentation for Chinese developers |
| Android Developers Blog | `android-developers.googleblog.com` | Platform updates, best practices |
| Android Weekly | `androidweekly.net` | Curated weekly newsletter |
| Android Arsenal | `android-arsenal.com` | Library and tool catalog |
| AndroidX Tech | `androidx.tech` | AndroidX library documentation |
| Android Source | `source.android.com` | AOSP source code and internals |

These resources support Stage 1 foundation building (Day 10-14) by providing authoritative documentation on Android runtime mechanics, process management, and permission systems.

Sources: [README.md:104-128]()

---

## Community Platforms and Forums

```mermaid
graph TB
    subgraph "Chinese Security Communities"
        Kanxue["看雪论坛<br/>bbs.kanxue.com<br/>Reverse Engineering Focus"]
        Pojie["吾爱破解<br/>52pojie.cn<br/>Cracking & Reverse"]
        Anquanke["安全客<br/>anquanke.com<br/>Security News"]
        FreeBuf["FreeBuf<br/>freebuf.com<br/>Security Knowledge"]
        SecWiki["SecWiki<br/>sec-wiki.com<br/>Security Wiki"]
        SecPulse["安全脉搏<br/>secpulse.com<br/>Threat Intelligence"]
    end
    
    subgraph "International Communities"
        XDA["XDA Developers<br/>xda-developers.com<br/>Android Modding"]
        RedditDev["r/androiddev<br/>Android Development"]
        RedditRE["r/ReverseEngineering<br/>RE Techniques"]
        RedditMalware["r/Malware<br/>Malware Analysis"]
        RedditCTF["r/securityCTF<br/>CTF Challenges"]
        RedditNetSec["r/netsec<br/>Network Security"]
        RedditHacking["r/hacking<br/>General Hacking"]
        RedditHTH["r/HowToHack<br/>Learning Resources"]
    end
    
    subgraph "Community Functions"
        QA["Q&A Support<br/>Technical Help"]
        WriteUps["Challenge Writeups<br/>CTF Solutions"]
        Tools["Tool Sharing<br/>Script Exchange"]
        Research["Research Papers<br/>Technique Disclosure"]
    end
    
    Kanxue --> QA
    Pojie --> WriteUps
    XDA --> Tools
    RedditRE --> Research
    
    FreeBuf --> QA
    RedditCTF --> WriteUps
    Anquanke --> Research
```

**Diagram: Community Platform Ecosystem**

This diagram maps the community support infrastructure. Chinese platforms (看雪论坛 Kanxue, 吾爱破解 52pojie) provide specialized reverse engineering Q&A and cracking tutorials. International platforms (XDA Developers, Reddit communities) offer broader Android development context and English-language resources. Platform functions include Q&A support for curriculum questions, challenge writeups for CTF solutions (linked to Day 20, Day 60), tool sharing for Frida scripts and Xposed modules, and research paper dissemination for latest techniques. Students engage with these platforms for peer learning, troubleshooting tool issues, and accessing community-developed resources.

Sources: [README.md:130-144]()

---

## CTF Competition Platforms

Capture The Flag (CTF) competitions provide practical validation of reverse engineering skills. The curriculum explicitly integrates CTF practice at Day 20 (introductory challenge) and Day 60 (advanced analysis).

### CTF Platform Catalog

| Platform | URL | Difficulty Range | Focus Areas |
|----------|-----|-----------------|-------------|
| CTFTime | `ctftime.org` | All levels | Global CTF calendar, team rankings |
| Hacker101 CTF | `ctf.hacker101.com` | Beginner-Intermediate | Web security, mobile challenges |
| PicoCTF | `picoctf.org` | Beginner | Educational CTF, progressive difficulty |
| OverTheWire | `overthewire.org/wargames` | Beginner-Advanced | Linux fundamentals, binary exploitation |
| Hack The Box | `hackthebox.eu` | Intermediate-Expert | Realistic penetration testing scenarios |
| Root Me | `root-me.org` | All levels | Programming, cryptography, reverse |
| VulnHub | `vulnhub.com` | Intermediate-Advanced | Vulnerable VM images |
| RingZer0 CTF | `ringzer0ctf.com` | Intermediate | Cryptography, steganography |
| HackThisSite | `hackthissite.org` | Beginner-Intermediate | Web security basics |
| CTF365 | `ctf365.com` | Advanced | Continuous CTF environment |

### Curriculum-to-CTF Skill Mapping

```mermaid
graph LR
    subgraph "Stage 1 Skills"
        S1Skills["Assembly Reading<br/>ELF Analysis<br/>Basic Debugging"]
    end
    
    subgraph "Stage 2 Skills"
        S2Skills["Smali Modification<br/>Frida Hooking<br/>SSL Bypass<br/>Crypto Analysis"]
    end
    
    subgraph "Stage 3 Skills"
        S3Skills["DEX Unpacking<br/>Protocol Reverse<br/>Vulnerability Discovery"]
    end
    
    subgraph "CTF Challenge Types"
        Reverse["Reverse Engineering<br/>Flag Extraction"]
        Crypto["Cryptography<br/>Algorithm Breaking"]
        Pwn["Binary Exploitation<br/>Memory Corruption"]
        Mobile["Mobile Security<br/>Android/iOS Challenges"]
    end
    
    S1Skills --> Reverse
    S1Skills --> Pwn
    
    S2Skills --> Crypto
    S2Skills --> Mobile
    
    S3Skills --> Mobile
    S3Skills --> Pwn
    
    Day20["Day 20: Intro CTF"] -.->|Practice| Reverse
    Day60["Day 60: Deep CTF"] -.->|Compete| Mobile
```

**Diagram: CTF Platform Integration with Curriculum**

This diagram shows how curriculum skills map to CTF challenge categories. Stage 1 assembly and debugging skills apply to reverse engineering and binary exploitation (pwn) challenges. Stage 2 Smali, Frida, and crypto analysis skills target cryptography and mobile security challenges. Stage 3 advanced techniques (unpacking, protocol analysis) enable complex mobile exploitation. The curriculum explicitly integrates CTF practice: Day 20 introduces basic reverse challenges for skill validation, while Day 60 requires deep analysis of complex CTF targets, preparing students for competitive participation on platforms like Hack The Box and CTFTime.

Sources: [README.md:146-156](), Day 20 curriculum reference, Day 60 curriculum reference

---

## Bug Bounty Programs and Professional Development

The curriculum prepares students for professional security research through gradual progression from learning to competitive environments to paid vulnerability disclosure.

### Bug Bounty Platform Ecosystem

| Platform | Focus | Reward Range | Submission Process |
|----------|-------|--------------|-------------------|
| HackerOne | `hackerone.com` | Enterprise programs | Triaged by security teams |
| Bugcrowd | `bugcrowd.com` | Public/private programs | Platform-mediated disclosure |
| Synack | `synack.com` | Curated researcher network | Invitation-based access |
| Cobalt | `cobalt.io` | Pentesting platform | Coordinated assessments |
| YesWeHack | `yeswehack.com` | European focus | Multi-language support |
| Intigriti | `intigriti.com` | EU-based programs | GDPR-compliant disclosure |
| Open Bug Bounty | `openbugbounty.org` | Coordinated disclosure | Non-monetary recognition |

### Curriculum to Bug Bounty Progression

The AndroidReverse101 curriculum provides a structured path from learning to professional security research:

**Day 1-50: Skill Development Phase**
- Master technical fundamentals (assembly, Android internals, reverse engineering tools)
- Practice on controlled Crackme challenges (Level 01-04)
- Build portfolio of solved challenges and documented methodologies

**Day 51-70: Advanced Research Phase**
- Day 60: Analyze complex CTF challenges requiring multi-layer analysis
- Day 70: **0-Day Vulnerability Discovery** - systematic vulnerability research on real applications
- Develop responsible disclosure practices and professional communication skills

**Day 71-100: Professional Application Phase**
- Apply comprehensive skills to complete application analysis (Day 100 ultimate challenge)
- Transition from educational targets to bug bounty submissions
- Engage with bug bounty programs on HackerOne, Bugcrowd platforms

### Security Conferences

Professional networking and knowledge exchange occur at major security conferences:

| Conference | Focus | Location Pattern | Relevance to Android Reverse |
|------------|-------|-----------------|------------------------------|
| DEF CON | `defcon.org` | Las Vegas, USA | Mobile security village, Android talks |
| Black Hat | `blackhat.com` | Global (USA, EU, Asia) | Enterprise security, mobile research |
| RSA Conference | `rsaconference.com` | San Francisco, USA | Cryptography, enterprise security |
| ShmooCon | `shmoocon.org` | Washington DC, USA | Community-driven talks |
| HITB SecConf | `conference.hitb.org` | Global (Singapore, Amsterdam) | Exploit development, mobile security |
| CanSecWest | `cansecwest.com` | Vancouver, Canada | Advanced exploitation, Pwn2Own |
| Infiltrate | `infiltratecon.com` | Miami, USA | Offensive security research |
| BSides | `securitybsides.com` | Global community events | Local security communities |

These conferences provide opportunities for:
- **Technical Learning**: Latest Android exploitation techniques, hardening bypass methods
- **Networking**: Connect with security researchers, tool developers, industry professionals
- **Recruitment**: Job opportunities at security firms, bug bounty platforms, tech companies
- **Research Presentation**: Share original research, present 0-day findings (Day 70 skills)

Sources: [README.md:158-175]()

---

## Security Research Blogs and Threat Intelligence

Professional security blogs provide current research, vulnerability disclosures, and technique development that complement the curriculum's foundational content.

### Industry Security Blogs

| Organization | Blog URL | Content Focus | Curriculum Integration |
|--------------|----------|---------------|------------------------|
| Google Project Zero | `googleprojectzero.blogspot.com` | 0-day research, vulnerability analysis | Day 70 vulnerability research methodology |
| 360 Security Research | FreeBuf author page | Chinese security research, APT analysis | Real-world Android malware analysis |
| Tencent Security Response Center | `security.tencent.com` | Vulnerability disclosure, incident response | Enterprise security perspectives |
| Alibaba Security Threat Intelligence | `security.alibaba.com` | E-commerce security, mobile threats | Large-scale attack patterns |
| Tencent Xuanwu Lab | `xlab.tencent.com` | Advanced exploitation, browser security | Cutting-edge exploitation techniques |
| 360 Core Security Blog | `blogs.360.cn` | Kernel exploitation, mobile security | Low-level attack research |
| FreeBuf | `freebuf.com` | Security news, technical articles | Community knowledge sharing |
| 安全客 (Anquanke) | `anquanke.com` | Security news, threat intelligence | Current threat landscape |

### Research Integration Strategy

Security blogs complement the curriculum by providing:

1. **Latest Techniques**: Newly disclosed bypass methods for hardening protections (Day 40-41)
2. **Vulnerability Case Studies**: Real-world 0-day analysis informing Day 70 vulnerability research
3. **Tool Updates**: New Frida scripts, Xposed modules, analysis frameworks
4. **Threat Landscape**: Current malware campaigns, protection evolution trends

Students should actively follow these blogs to:
- Stay current with protection mechanism evolution (360/Tencent hardening updates)
- Learn from professional vulnerability disclosures (Project Zero methodology)
- Discover community-developed tools (FreeBuf/Anquanke tool releases)
- Understand enterprise security perspectives (Tencent/Alibaba threat intelligence)

Sources: [README.md:177-185]()

---

## Tool Environment Setup and Configuration

Successful completion of the AndroidReverse101 curriculum requires proper toolchain installation and configuration. For detailed environment setup, see [Getting Started](#6).

### Core Tool Installation

**Static Analysis Tools**
```
# jadx installation
wget https://github.com/skylot/jadx/releases/download/v1.4.7/jadx-1.4.7.zip
unzip jadx-1.4.7.zip

# apktool installation
wget https://raw.githubusercontent.com/iBotPeaches/Apktool/master/scripts/linux/apktool
wget https://bitbucket.org/iBotPeaches/apktool/downloads/apktool_2.9.0.jar
chmod +x apktool
```

**Dynamic Analysis Tools**
```
# Frida installation
pip install frida-tools
adb push frida-server-16.0.19-android-arm64 /data/local/tmp/
adb shell "chmod 755 /data/local/tmp/frida-server"

# Xposed Framework (requires rooted device)
# Install via Magisk module or EdXposed framework
```

**Network Tools**
```
# Burp Suite Community Edition
# Download from portswigger.net
java -jar burpsuite_community_v2023.10.jar

# Certificate installation
adb push burp-ca-cert.pem /sdcard/
# Install via Settings → Security → Install from SD card
```

### Development Environment

| Component | Tool | Purpose |
|-----------|------|---------|
| IDE | PyCharm / IntelliJ IDEA | Frida script development, Xposed module creation |
| Python Environment | Python 3.8+ | Frida scripting, automation tools |
| Java Development Kit | JDK 11+ | Xposed module compilation, APK signing |
| Android SDK | SDK Platform Tools | `adb`, `aapt`, `apksigner` utilities |
| Node.js | Node 16+ | Frida REPL, JavaScript tooling |

Sources: [README.md:111-119](), repository `.idea/` configuration

---

## Tool Selection Guide by Attack Surface

This decision matrix helps students select appropriate tools for specific reverse engineering objectives:

| Objective | Primary Tool | Alternative Tools | Curriculum Reference |
|-----------|-------------|-------------------|---------------------|
| Java source code recovery | `jadx` | `dex2jar` + JD-GUI, Procyon | Day 22 |
| Smali code modification | `apktool` | `baksmali/smali` direct | Day 24-26 |
| Runtime Java method hooking | Frida | Xposed Framework | Day 28-29, Day 31 |
| Native function analysis | IDA Pro | Ghidra, Binary Ninja | Day 16, Day 30 |
| Native runtime hooking | Frida `Interceptor` | LLDB scripting | Day 30 |
| SSL/TLS interception | Burp Suite + Frida bypass | Charles + custom hooks | Day 33 |
| Protocol analysis | Wireshark | `tcpdump`, Charles | Day 36 |
| DEX unpacking | Frida DumpDex | FART, DexHunter | Day 41 |
| Anti-debugging bypass | Frida anti-anti-debug | Binary patching | Day 39 |
| Root detection bypass | Xposed module | Frida script, Magisk Hide | Day 29 |

**Tool Combination Strategies**

Complex reverse engineering tasks require tool combination:

- **VIP Cracking (Day 32)**: `jadx` for logic analysis → Frida for runtime validation → `apktool` for permanent patch
- **SSL Bypass (Day 33)**: Burp Suite for traffic inspection → Frida for pinning bypass → `apktool` for certificate modification
- **Native Analysis (Day 30)**: IDA Pro for static analysis → LLDB for dynamic debugging → Frida for automated hooking
- **Hardened APK (Day 40-41)**: IDA for shell analysis → Frida DumpDex for unpacking → `jadx` for DEX analysis

Sources: Curriculum Day references throughout [README.md:17-70]()

---

## Summary

The AndroidReverse101 tools and ecosystem encompasses:

1. **Static Analysis**: `jadx`, `apktool`, `baksmali`, IDA Pro, Ghidra for code recovery and binary analysis
2. **Dynamic Instrumentation**: Frida, Xposed Framework, LLDB/GDB for runtime manipulation
3. **Network Analysis**: Burp Suite, Charles, Wireshark, mitmproxy for traffic interception
4. **Hardening/Protection**: 360 Jiagu, Tencent Legu analysis; unpacking tools
5. **External Resources**: Official documentation, books, learning websites
6. **Community Platforms**: 看雪论坛, 吾爱破解, XDA, Reddit communities
7. **Competitive Environments**: CTFTime, Hack The Box, PicoCTF platforms
8. **Professional Development**: HackerOne, Bugcrowd bug bounties; DEF CON, Black Hat conferences
9. **Research Blogs**: Google Project Zero, 360 Security, Tencent Xuanwu Lab

This comprehensive ecosystem supports the curriculum's progression from foundational tool introduction (Stage 1, Days 16-20) through practical application (Stage 2, Days 22-41) to advanced research and professional engagement (Stage 3, Days 51-100). Students develop not only technical proficiency with individual tools but also the strategic judgment to select and combine tools for complex reverse engineering challenges.

Sources: [README.md:102-185]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.idea/AndroidReverse101.iml](.idea/AndroidReverse101.iml)
- [.idea/misc.xml](.idea/misc.xml)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides setup instructions for the AndroidReverse101 learning environment, including repository structure, development environment configuration, IDE setup, and tool installation. For curriculum content and learning paths, see [Learning Curriculum](#2). For practical challenges, see [Crackme Challenges](#3). For detailed tool usage guides, see [Tools and Ecosystem](#5).

---

## Purpose and Scope

The AndroidReverse101 repository is structured as a self-contained learning environment combining theoretical curriculum documentation with practical challenge files. This page covers:

- **Repository structure**: Understanding the folder organization and file locations
- **Development environment**: Python SDK configuration and IDE setup
- **Tool installation**: Installing the reverse engineering toolchain
- **Environment verification**: Confirming proper setup before beginning the curriculum

This guide assumes basic command-line proficiency. Advanced tool usage and reverse engineering techniques are covered in subsequent curriculum stages.

**Sources**: [README.md:1-196]()

---

## Repository Structure

The repository follows a three-layer organization: curriculum documentation, practical challenges, and project configuration.

```mermaid
graph TB
    Root["AndroidReverse101/<br/>(Repository Root)"]
    
    Root --> Curriculum["AndroidReverse101/<br/>(Curriculum Directory)"]
    Root --> Crackmes["Crackmes/<br/>(Challenge Files)"]
    Root --> Config["Project Configuration"]
    Root --> Docs["README.md<br/>LICENSE"]
    
    Curriculum --> Stage1["第一阶段_计算机基础_逆向概论/<br/>(Stage 1: Day 1-20)"]
    Curriculum --> Stage2["第二阶段_APK逆向基础/<br/>(Stage 2: Day 21-50)"]
    Curriculum --> Stage3["第三阶段_高级逆向_CTF挑战/<br/>(Stage 3: Day 51-100)"]
    
    Stage1 --> Day01["Day_1_什么是逆向工程.md"]
    Stage1 --> Day10["Day_10_Dalvik_vs._ART_运行时.md"]
    Stage1 --> Day15["Day_15_手写_ARM_汇编代码_实验.md"]
    Stage1 --> Day20["Day_20_CTF_逆向挑战_初级.md"]
    
    Stage2 --> Day21["Day_21_APK_文件结构解析.md"]
    Stage2 --> Day28["Day_28_使用_Frida_Hook_Java_方法.md"]
    Stage2 --> Day33["Day_33_绕过_SSL_Pinning.md"]
    Stage2 --> Day41["Day_41_解密加固_APK_初级.md"]
    
    Stage3 --> Day60["Day_60_深入分析_CTF_逆向挑战.md"]
    Stage3 --> Day70["Day_70_逆向挖掘_0Day_漏洞.md"]
    Stage3 --> Day100["Day_100_终极挑战_逆向一个完整_APP.md"]
    
    Crackmes --> Android["Android/"]
    Android --> Level01["Level_01/<br/>UnCrackable-Level1.apk<br/>README.md"]
    Android --> Level02["Level_02/<br/>UnCrackable-Level2.apk<br/>README.md"]
    Android --> Level03["Level_03/<br/>UnCrackable-Level3.apk"]
    Android --> Level04["Level_04/<br/>r2pay-v0.9.apk<br/>r2pay-v1.0.apk"]
    
    Config --> IdeaDir[".idea/<br/>(IDE Configuration)"]
    Config --> GitIgnore[".gitignore"]
    
    IdeaDir --> IML["AndroidReverse101.iml<br/>(Python Module)"]
    IdeaDir --> Misc["misc.xml<br/>(SDK Settings)"]
```

### Directory Layout

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `AndroidReverse101/第一阶段_计算机基础_逆向概论/` | Stage 1 curriculum (Day 1-20) | 20 Markdown files covering foundational concepts |
| `AndroidReverse101/第二阶段_APK逆向基础/` | Stage 2 curriculum (Day 21-50) | 21 Markdown files covering APK analysis techniques |
| `AndroidReverse101/第三阶段_高级逆向_CTF挑战/` | Stage 3 curriculum (Day 51-100) | Advanced topics and CTF challenges |
| `Crackmes/Android/Level_01/` | Basic challenge | `UnCrackable-Level1.apk`, solution guide |
| `Crackmes/Android/Level_02/` | Intermediate challenge | `UnCrackable-Level2.apk`, solution guide |
| `Crackmes/Android/Level_03/` | Advanced challenge | `UnCrackable-Level3.apk` |
| `Crackmes/Android/Level_04/` | Expert challenge | `r2pay-v0.9.apk`, `r2pay-v1.0.apk` |
| `.idea/` | IDE configuration | PyCharm/IntelliJ project settings |

**Sources**: [README.md:17-81]()

---

## Prerequisites

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Windows 10+, macOS 10.14+, or Linux | Ubuntu 20.04+ recommended for Linux |
| **Python** | 3.11 or 3.12 | Version specified in `.idea/AndroidReverse101.iml` |
| **RAM** | 8GB minimum, 16GB recommended | Required for running Android emulators and IDA Pro |
| **Storage** | 50GB+ free space | Tools, SDKs, and APK samples |
| **JDK** | OpenJDK 11 or higher | Required for `apktool` and Android tools |
| **Android SDK** | Platform Tools 33+ | `adb`, `aapt`, `zipalign` |

### Knowledge Prerequisites

Users should have basic understanding of:
- Command-line terminal usage
- File system navigation
- Basic programming concepts (variables, functions, control flow)
- Markdown syntax (for reading curriculum)

No prior reverse engineering experience is required - the curriculum starts from fundamentals.

**Sources**: [README.md:8-13](), [.idea/AndroidReverse101.iml:7](), [.idea/misc.xml:6]()

---

## Python Development Environment

### Python SDK Installation

The repository uses Python 3.11 or 3.12 as configured in the IDE project files.

```mermaid
graph LR
    Python["Python 3.11/3.12<br/>Installation"]
    
    Python --> VirtualEnv["Virtual Environment<br/>.venv/"]
    Python --> ProjectSDK["Project SDK<br/>Configuration"]
    
    VirtualEnv --> Dependencies["Python Dependencies<br/>(if any)"]
    ProjectSDK --> IDEConfig[".idea/AndroidReverse101.iml<br/>.idea/misc.xml"]
    
    IDEConfig --> BlackFormatter["Black Formatter<br/>(Code Style)"]
```

#### Installation Steps

**macOS/Linux:**
```bash
# Install Python 3.11 or 3.12
# macOS with Homebrew:
brew install python@3.11

# Ubuntu/Debian:
sudo apt update
sudo apt install python3.11 python3.11-venv

# Create virtual environment
cd AndroidReverse101
python3.11 -m venv .venv

# Activate virtual environment
source .venv/bin/activate
```

**Windows:**
```powershell
# Download Python 3.11 from python.org and install
# Or use winget:
winget install Python.Python.3.11

# Create virtual environment
cd AndroidReverse101
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate
```

**Sources**: [.idea/AndroidReverse101.iml:4-9](), [.idea/misc.xml:3-6](), [.gitignore:131-137]()

---

## IDE Configuration

### PyCharm / IntelliJ IDEA Setup

The repository includes pre-configured IDE settings in the `.idea/` directory.

```mermaid
graph TB
    IDERoot[".idea/<br/>(IDE Configuration Directory)"]
    
    IDERoot --> ModuleFile["AndroidReverse101.iml<br/>(Python Module Definition)"]
    IDERoot --> MiscFile["misc.xml<br/>(SDK and Tools)"]
    
    ModuleFile --> ContentRoot["Content Root<br/>file://$MODULE_DIR$"]
    ModuleFile --> ExcludedFolder["Excluded: .venv/<br/>(Virtual Environment)"]
    ModuleFile --> SDK["Python SDK<br/>Python 3.11 (AndroidReverse101)"]
    
    MiscFile --> BlackComponent["Black Formatter<br/>Python 3.12 SDK"]
    MiscFile --> ProjectSDK["ProjectRootManager<br/>Python 3.12 SDK"]
```

#### Opening the Project

1. **Launch PyCharm or IntelliJ IDEA**
   - PyCharm Community Edition or Professional
   - IntelliJ IDEA Ultimate (with Python plugin)

2. **Open Project**
   - File → Open
   - Navigate to `AndroidReverse101` directory
   - Click "Open"

3. **Configure Python Interpreter**
   - Settings/Preferences → Project: AndroidReverse101 → Python Interpreter
   - Select the `.venv` virtual environment
   - If not detected, click "Add Interpreter" → "Existing Environment"
   - Point to `.venv/bin/python` (macOS/Linux) or `.venv\Scripts\python.exe` (Windows)

4. **Verify Configuration**
   - The IDE should recognize the project as a Python module
   - `.venv` directory should appear grayed out (excluded)
   - Python SDK version should show 3.11 or 3.12

#### IDE Settings Reference

The configuration files specify:

| File | Configuration | Purpose |
|------|---------------|---------|
| `.idea/AndroidReverse101.iml` | Module type: `PYTHON_MODULE` | Defines project as Python module |
| `.idea/AndroidReverse101.iml` | Content root: `$MODULE_DIR$` | Sets project root directory |
| `.idea/AndroidReverse101.iml` | Excluded: `.venv` | Prevents indexing of virtual environment |
| `.idea/AndroidReverse101.iml` | JDK: `Python 3.11 (AndroidReverse101)` | Python interpreter for project |
| `.idea/misc.xml` | Black SDK: `Python 3.12` | Code formatter configuration |
| `.idea/misc.xml` | ProjectRootManager: `Python 3.12` | Project-level Python SDK |

**Sources**: [.idea/AndroidReverse101.iml:1-10](), [.idea/misc.xml:1-7]()

---

## Reverse Engineering Toolchain Installation

The curriculum requires a comprehensive toolchain spanning static analysis, dynamic instrumentation, network interception, and debugging tools.

### Tool Installation Overview

```mermaid
graph TB
    Toolchain["Reverse Engineering Toolchain"]
    
    Toolchain --> StaticTools["Static Analysis Tools"]
    Toolchain --> DynamicTools["Dynamic Analysis Tools"]
    Toolchain --> NetworkTools["Network Analysis Tools"]
    Toolchain --> PlatformTools["Android Platform Tools"]
    Toolchain --> Debuggers["Native Debuggers"]
    
    StaticTools --> jadx["jadx<br/>(Java Decompiler)"]
    StaticTools --> apktool["apktool<br/>(Resource Unpacker)"]
    StaticTools --> dex2jar["dex2jar<br/>(DEX to JAR)"]
    StaticTools --> IDA["IDA Pro / Ghidra<br/>(Disassembler)"]
    
    DynamicTools --> Frida["Frida<br/>(Dynamic Instrumentation)"]
    DynamicTools --> Xposed["Xposed Framework<br/>(System Hooks)"]
    DynamicTools --> DroidBox["DroidBox<br/>(Sandbox)"]
    
    NetworkTools --> Burp["Burp Suite<br/>(HTTP Proxy)"]
    NetworkTools --> Charles["Charles Proxy<br/>(Traffic Monitor)"]
    NetworkTools --> Wireshark["Wireshark<br/>(Packet Analyzer)"]
    NetworkTools --> reqable["reqable<br/>(API Inspector)"]
    
    PlatformTools --> ADB["adb<br/>(Android Debug Bridge)"]
    PlatformTools --> aapt["aapt<br/>(Asset Packaging Tool)"]
    PlatformTools --> zipalign["zipalign<br/>(APK Optimizer)"]
    
    Debuggers --> LLDB["LLDB<br/>(Native Debugger)"]
    Debuggers --> GDB["GDB<br/>(GNU Debugger)"]
```

### Core Tool Installation

#### 1. Static Analysis Tools

**jadx - Java Decompiler**
```bash
# macOS
brew install jadx

# Linux
wget https://github.com/skylot/jadx/releases/latest/download/jadx-1.5.0.zip
unzip jadx-1.5.0.zip -d jadx
sudo mv jadx /opt/
sudo ln -s /opt/jadx/bin/jadx /usr/local/bin/jadx

# Windows
# Download from https://github.com/skylot/jadx/releases
# Extract and add to PATH
```

**apktool - APK Resource Decompiler**
```bash
# macOS
brew install apktool

# Linux/Windows
# Download from https://ibotpeaches.github.io/Apktool/
wget https://raw.githubusercontent.com/iBotPeaches/Apktool/master/scripts/linux/apktool
wget https://bitbucket.org/iBotPeaches/apktool/downloads/apktool_2.9.3.jar
chmod +x apktool
sudo mv apktool apktool_2.9.3.jar /usr/local/bin/
```

**IDA Pro / Ghidra - Binary Disassemblers**
- **IDA Pro**: Commercial license required - https://hex-rays.com/ida-pro/
- **Ghidra**: Free NSA tool - https://ghidra-sre.org/

**Curriculum Usage**: Day 16 (反汇编工具介绍), Day 22 (如何反编译 APK)

#### 2. Dynamic Analysis Tools

**Frida - Dynamic Instrumentation**
```bash
# Install Frida CLI
pip install frida-tools

# Verify installation
frida --version

# Install Frida server on Android device (match version with CLI)
# Download from https://github.com/frida/frida/releases
adb push frida-server-16.1.4-android-arm64 /data/local/tmp/frida-server
adb shell "chmod 755 /data/local/tmp/frida-server"
adb shell "/data/local/tmp/frida-server &"
```

**Xposed Framework - System-level Hooks**
- Requires rooted Android device
- Download Xposed Installer APK
- Installation varies by Android version (LSPosed for Android 8+)
- Documentation: https://xposed.info/

**Curriculum Usage**: Day 28-29 (使用 Frida Hook Java 方法), Day 31 (Xposed 入门)

#### 3. Network Analysis Tools

**Burp Suite - HTTP Proxy**
```bash
# Download Community Edition from https://portswigger.net/burp/communitydownload

# macOS
brew install --cask burp-suite

# Linux
# Extract downloaded JAR and run
java -jar burpsuite_community_v2023.10.jar
```

**Certificate Configuration for Android**:
1. Export Burp CA certificate
2. Convert to Android format: `openssl x509 -inform DER -in cacert.der -out cacert.pem`
3. Get hash: `openssl x509 -inform PEM -subject_hash_old -in cacert.pem | head -1`
4. Rename: `mv cacert.pem <hash>.0`
5. Push to device: `adb push <hash>.0 /system/etc/security/cacerts/`

**Wireshark - Packet Analyzer**
```bash
# macOS
brew install --cask wireshark

# Linux
sudo apt install wireshark

# Windows
# Download from https://www.wireshark.org/download.html
```

**Curriculum Usage**: Day 33 (绕过 SSL Pinning), Day 36 (分析 WebSocket & API 请求)

#### 4. Android Platform Tools

**Android SDK Platform Tools**
```bash
# macOS
brew install --cask android-platform-tools

# Linux
# Download from https://developer.android.com/studio/releases/platform-tools
wget https://dl.google.com/android/repository/platform-tools-latest-linux.zip
unzip platform-tools-latest-linux.zip
sudo mv platform-tools /opt/
echo 'export PATH=$PATH:/opt/platform-tools' >> ~/.bashrc
source ~/.bashrc

# Verify installation
adb version
```

**Required Components**:
- `adb` (Android Debug Bridge)
- `aapt` (Android Asset Packaging Tool)
- `zipalign` (APK alignment tool)

#### 5. Native Debuggers

**LLDB/GDB for Native Debugging**
```bash
# macOS (LLDB included with Xcode)
xcode-select --install

# Linux (GDB)
sudo apt install gdb gdb-multiarch

# Android NDK (includes LLDB)
# Download from https://developer.android.com/ndk/downloads
```

**Curriculum Usage**: Day 18 (如何调试 Native 层), Day 30 (逆向 JNI 和 Native 方法)

**Sources**: [README.md:111-119]()

---

## Tool Verification and Testing

### Environment Verification Matrix

After installation, verify all tools are accessible:

| Tool | Command | Expected Output | Curriculum First Use |
|------|---------|-----------------|---------------------|
| `jadx` | `jadx --version` | Version number | Day 22 |
| `apktool` | `apktool --version` | Version number | Day 22 |
| `frida` | `frida --version` | Version number | Day 28 |
| `adb` | `adb version` | Version and build info | Day 11 |
| `aapt` | `aapt version` | Version info | Day 21 |
| `java` | `java -version` | Java version (11+) | Day 22 |
| `python` | `python --version` | Python 3.11 or 3.12 | Day 1 |

### Quick Test Procedure

```mermaid
graph LR
    Start["Environment Setup Complete"]
    
    Start --> Test1["Test Static Tools:<br/>jadx, apktool"]
    Test1 --> Test2["Test Dynamic Tools:<br/>Frida, adb"]
    Test2 --> Test3["Test Network Tools:<br/>Burp Suite"]
    Test3 --> Test4["Test Python Environment:<br/>SDK, IDE"]
    
    Test1 --> Fail1["Install Missing Tools"]
    Test2 --> Fail2["Configure Android Device"]
    Test3 --> Fail3["Configure CA Certificate"]
    Test4 --> Fail4["Configure Python SDK"]
    
    Fail1 --> Test1
    Fail2 --> Test2
    Fail3 --> Test3
    Fail4 --> Test4
    
    Test4 --> Ready["Ready to Start Day 1"]
```

#### Testing Static Analysis Tools

```bash
# Test jadx with Level 01 Crackme
jadx Crackmes/Android/Level_01/UnCrackable-Level1.apk -d output/

# Test apktool
apktool d Crackmes/Android/Level_01/UnCrackable-Level1.apk -o output_apktool/

# Verify DEX files are extracted
ls output/resources/*.dex
```

#### Testing Dynamic Analysis Tools

```bash
# Connect Android device/emulator
adb devices

# Test Frida connection
frida-ps -U

# Test Frida on a running app
frida -U -f com.android.settings --no-pause
```

#### Testing Network Analysis Tools

1. Start Burp Suite
2. Configure proxy listener (default: 127.0.0.1:8080)
3. Test with curl:
   ```bash
   curl -x http://127.0.0.1:8080 http://example.com
   ```
4. Verify request appears in Burp Suite HTTP History

**Sources**: [README.md:111-119]()

---

## Android Device Configuration

### Device Setup for Reverse Engineering

```mermaid
graph TB
    Device["Android Device<br/>(Physical or Emulator)"]
    
    Device --> RootAccess["Root Access<br/>(Required for Advanced Topics)"]
    Device --> USB["USB Debugging<br/>(Developer Options)"]
    Device --> Network["Network Configuration<br/>(Proxy Settings)"]
    
    RootAccess --> Magisk["Magisk<br/>(Root Manager)"]
    RootAccess --> SystemPartition["/system Partition<br/>(Write Access)"]
    
    USB --> ADBConnection["adb devices<br/>(Connection)"]
    ADBConnection --> Shell["adb shell<br/>(Command Access)"]
    ADBConnection --> Install["adb install<br/>(APK Installation)"]
    ADBConnection --> Push["adb push/pull<br/>(File Transfer)"]
    
    Network --> ProxyCert["CA Certificate<br/>(Burp Suite)"]
    Network --> ProxySettings["Wi-Fi Proxy<br/>(Manual Configuration)"]
    
    Magisk --> FridaServer["Frida Server<br/>(Persistent Install)"]
    Magisk --> XposedFramework["Xposed/LSPosed<br/>(System Hooks)"]
```

### Recommended Android Setup

**For Beginners (Non-rooted)**:
- Android Emulator (Android Studio AVD)
- Suitable for: Day 1-20, basic APK analysis
- Limitations: No Xposed, limited Frida capabilities

**For Intermediate (Rooted)**:
- Rooted physical device (Pixel, OnePlus) or rooted emulator
- Suitable for: Day 21-50, full Frida and Xposed access
- Required for: SSL pinning bypass, system-level hooks

**For Advanced (Custom ROM)**:
- LineageOS or custom ROM with SELinux permissive
- Suitable for: Day 51-100, advanced challenges
- Required for: Deep system modifications, Level 03-04 Crackmes

### USB Debugging Configuration

```bash
# Enable Developer Options on device:
# Settings → About Phone → Tap "Build Number" 7 times

# Enable USB Debugging:
# Settings → Developer Options → USB Debugging → Enable

# Verify connection
adb devices
# Output: List of devices attached
# <device_id>    device

# Test shell access
adb shell whoami
# Output: shell (or root if rooted)
```

**Sources**: [README.md:19-41]()

---

## Next Steps

After completing the environment setup:

### Learning Path

| Stage | Description | Start Here |
|-------|-------------|------------|
| **Stage 1** | Computer Foundations & Reverse Concepts | [Stage 1: Foundations](#2.1) |
| **Stage 2** | APK Reverse Engineering Basics | [Stage 2: APK Reverse](#2.2) |
| **Stage 3** | Advanced Reverse & CTF Challenges | [Stage 3: Advanced](#2.3) |

### First Day Curriculum

Begin with **Day 1: 什么是逆向工程？** (What is Reverse Engineering?)

Location: `AndroidReverse101/第一阶段_计算机基础_逆向概论/Day_1_什么是逆向工程.md`

This introductory lesson covers:
- Real-world vs. software reverse engineering
- Application scenarios for reverse engineering
- Ethical and legal considerations
- Android-specific reverse engineering landscape

### Challenge Progression

| Level | Challenge | Prerequisites | Curriculum Stage |
|-------|-----------|---------------|------------------|
| ⭐ | [UnCrackable-Level1](#3.1) | Day 1-25 | Stage 1-2 Basics |
| ⭐⭐ | [UnCrackable-Level2](#3.2) | Day 26-30 | Stage 2 Native Analysis |
| ⭐⭐⭐ | [UnCrackable-Level3](#3.3) | Day 31-41 | Stage 2 Obfuscation |
| ⭐⭐⭐⭐ | [r2pay Payment App](#3.4) | Day 51-70 | Stage 3 Advanced |

### Additional Resources

- **Tool Documentation**: See [Tools and Ecosystem](#5) for detailed usage guides
- **Android Internals**: See [Android Internals Deep Dives](#4) for system architecture
- **Community Support**: Join forums listed in [README.md:130-145]()

**Sources**: [README.md:17-96]()

---

## Troubleshooting Common Issues

### Python SDK Issues

**Problem**: IDE cannot find Python interpreter
```
Solution:
1. Verify virtual environment exists: ls .venv/
2. Recreate if missing: python3.11 -m venv .venv
3. Configure in IDE: Settings → Python Interpreter → Add → Existing
4. Select .venv/bin/python
```

### Tool Installation Issues

**Problem**: `jadx` command not found
```
Solution (macOS):
brew install jadx

Solution (Linux):
Check PATH includes tool directory
echo $PATH
Add to ~/.bashrc: export PATH=$PATH:/path/to/jadx/bin
source ~/.bashrc
```

### ADB Connection Issues

**Problem**: Device not detected by `adb`
```
Solution:
1. Check USB debugging enabled on device
2. Verify USB connection mode is File Transfer/MTP
3. Revoke USB debugging authorizations (device settings)
4. Restart adb server: adb kill-server && adb start-server
5. Check device appears: adb devices
```

### Frida Connection Issues

**Problem**: Frida cannot connect to device
```
Solution:
1. Verify frida-server running on device:
   adb shell ps | grep frida
2. Restart frida-server:
   adb shell killall frida-server
   adb shell /data/local/tmp/frida-server &
3. Check version match:
   frida --version (host)
   adb shell /data/local/tmp/frida-server --version
4. Versions must match exactly
```

### Certificate Installation Issues

**Problem**: Burp Suite certificate not trusted on Android 7+
```
Solution:
Android 7+ requires system-level certificates
1. Root device
2. Push certificate to /system/etc/security/cacerts/
3. Set correct permissions: chmod 644
4. Reboot device
Alternative: Use Android 6 emulator for testing
```

**Sources**: [README.md:111-119](), [.idea/AndroidReverse101.iml:1-10](), [.idea/misc.xml:1-7]()