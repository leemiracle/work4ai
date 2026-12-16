<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/AndroidReverse101 · page 1 Overview · fetched 2026-11-16 -->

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

