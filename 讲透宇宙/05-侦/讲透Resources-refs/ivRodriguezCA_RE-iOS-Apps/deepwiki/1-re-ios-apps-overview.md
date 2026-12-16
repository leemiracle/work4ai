<!-- source: DeepWiki mcp.deepwiki.com · repo ivRodriguezCA/RE-iOS-Apps · page 1 RE-iOS-Apps Overview · fetched 2026-11-16 -->

# RE-iOS-Apps Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Introduction.md](Introduction.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the RE-iOS-Apps repository, a comprehensive course designed to teach iOS application reverse engineering. The course covers practical techniques for analyzing and exploiting real-world vulnerabilities found in production iOS applications. Rather than focusing on theoretical concepts, RE-iOS-Apps demonstrates actual vulnerabilities discovered in App Store applications, using a custom-built sample application called "CoinZa" that incorporates these security issues.

This overview introduces the course structure, key concepts, and learning path. For detailed setup instructions, see [Getting Started](#2). For specific reverse engineering techniques, refer to the [iOS Reverse Engineering Process](#3).

Sources: [README.md:1-9]()

## Course Structure

RE-iOS-Apps is divided into 5 core modules that progressively build knowledge and skills in iOS application reverse engineering:

```mermaid
graph TD
    A["RE-iOS-Apps Course"]
    A --> B["Prerequisites & Introduction"]
    B --> C["Module 1: Environment Setup"]
    C --> D["Module 2: Decrypting iOS Applications"]
    D --> E["Module 3: Static Analysis"]
    E --> F["Module 4: Dynamic Analysis & Exploitation"]
    F --> G["Module 5: Binary Patching"]
    G --> H["Final Thoughts & Resources"]
```

Each module provides step-by-step instructions for a specific phase of the reverse engineering process, enabling both beginners and experienced developers to follow along.

Sources: [README.md:7-25](), [Introduction.md:1-21]()

## Module Descriptions

### Prerequisites and Introduction
Establishes the foundation for the course, covering basic requirements and introducing key concepts in iOS application security. This section clarifies what will and won't be covered in the course, setting clear expectations.

### Module 1: Environment Setup
Provides detailed instructions for configuring a proper iOS reverse engineering environment, including the installation and configuration of necessary tools based on iOS version compatibility.

### Module 2: Decrypting iOS Applications
Explains various methods and tools for decrypting iOS applications from the App Store. Different approaches are covered based on iOS version compatibility:

| iOS Version | Primary Decryption Tools |
|-------------|--------------------------|
| iOS < 11    | Clutch                   |
| iOS 11.x    | bfinject                 |
| iOS 12.x    | frida-ios-dump           |
| iOS 8-13    | Bagbak                   |

### Module 3: Static Analysis
Covers techniques for examining an application's code, resources, and configuration without executing it. This includes analyzing:
- App structure and frameworks
- Class and method implementations
- Configuration files
- Security settings

### Module 4: Dynamic Analysis and Exploitation
Explores methods for analyzing applications during runtime and exploiting discovered vulnerabilities. Key focus areas include:
- URL scheme injection
- Cross-Site Scripting (XSS) vulnerabilities
- Man-in-the-Middle (MitM) attacks
- Runtime manipulation using tools like Cycript and Frida
- Jailbreak detection bypass

### Module 5: Binary Patching
Demonstrates techniques for modifying iOS application binaries to change functionality or bypass security controls, with a focus on using Hopper Disassembler.

### Final Thoughts and Resources
Provides concluding insights and additional reference materials for continued learning in iOS application security.

Sources: [README.md:15-25](), [Introduction.md:9-19]()

## RE-iOS-Apps Workflow

The following diagram illustrates the complete iOS reverse engineering workflow covered in this course:

```mermaid
flowchart TD
    A["App Store iOS Application"] --> B["Jailbroken Device (Module 1)"]
    B --> C["App Decryption (Module 2)"]
    C --> D["Decrypted IPA File"]
    
    D --> E["Static Analysis (Module 3)"]
    B --> F["Dynamic Analysis (Module 4)"]
    D --> G["Binary Patching (Module 5)"]
    
    E --> H["Vulnerability Discovery"]
    F --> H
    G --> I["Security Control Bypass"]
    
    subgraph "Analysis Techniques"
        E --- E1["Class & Method Analysis"]
        E --- E2["Configuration Review"]
        E --- E3["Binary Disassembly"]
        
        F --- F1["URL Scheme Testing"]
        F --- F2["WebView Testing"]
        F --- F3["Network Interception"]
        F --- F4["Runtime Manipulation"]
        
        G --- G1["Assembly Modification"]
        G --- G2["Binary Repackaging"]
    end
```

This workflow demonstrates how the different modules interconnect and build upon each other to form a comprehensive reverse engineering process.

Sources: [README.md:7-9](), [Introduction.md:4-7]()

## Case Study: CoinZa Application

The course uses a custom-built iOS application called "CoinZa" which contains vulnerabilities commonly found in production applications. This sample app serves as a practical learning tool throughout the course.

```mermaid
graph TD
    A["CoinZa iOS Application"]
    
    A --> B["Security Vulnerabilities"]
    
    B --> C["Configuration Issues"]
    B --> D["Implementation Flaws"]
    B --> E["Third-party Library Issues"]
    
    C --> C1["Firebase Admin SDK Exposure"]
    C --> C2["Hardcoded Encryption Keys"]
    C --> C3["App Transport Security Disabled"]
    C --> C4["Custom URL Scheme Mishandling"]
    
    D --> D1["Insecure WebView Implementation"]
    D --> D2["Weak Jailbreak Detection"]
    D --> D3["Client-side Validation of Pro Status"]
    
    E --> E1["AFNetworking 2.5.1 SSL Validation Bug"]
    
    subgraph "Exploitation Techniques"
        C4 --- T1["URL Scheme Injection"]
        D1 --- T2["Cross-Site Scripting"]
        C3 & E1 --- T3["Man-in-the-Middle Attack"]
        D2 & D3 --- T4["Runtime Manipulation"]
        D2 --- T5["Binary Patching"]
    end
```

The CoinZa application demonstrates vulnerabilities including exposed credentials, insecure data storage, weak encryption, URL scheme injection points, and more. Each module uses this application to show the practical application of reverse engineering techniques.

Sources: [README.md:3-5](), [Introduction.md:3-4]()

## Tools Ecosystem

The course covers a comprehensive set of tools for iOS application reverse engineering:

| Category | Tools | Purpose |
|----------|-------|---------|
| **Environment Setup** | iTunnel, Cydia Impactor | SSH over USB, App installation |
| **Decryption** | Clutch, bfinject, frida-ios-dump, Bagbak | Extract decrypted IPA from jailbroken device |
| **Static Analysis** | Hopper Disassembler, Ghidra, class-dump-z, momdec | Binary analysis, class extraction |
| **Dynamic Analysis** | Cycript, Frida, Bettercap | Runtime manipulation, network interception |
| **Binary Patching** | Hopper Disassembler | Modify assembly instructions |

These tools form the backbone of the practical work performed throughout the course modules.

Sources: [README.md:7-9]()

## Intended Audience

This course is designed for:

1. Security researchers interested in iOS application vulnerabilities
2. iOS developers looking to improve their application security
3. Penetration testers expanding into mobile application testing
4. Anyone interested in understanding how iOS applications can be reverse engineered

The course assumes basic knowledge of iOS development concepts but does not require advanced expertise in assembly language or low-level iOS internals.

Sources: [Introduction.md:9-17]()

## What Is Not Covered

The course explicitly excludes the following topics:

- How to jailbreak iOS devices
- iOS operating system exploitation
- Tweak development for jailbroken devices
- Mobile backend API hacking
- In-depth ARM assembly language

These limitations help maintain the course's focus on iOS application reverse engineering rather than broader iOS security topics.

Sources: [Introduction.md:9-17]()

## Getting Started

To begin the course, it's recommended to:

1. Review the [Prerequisites](#2.1) section to ensure you have the necessary knowledge and tools
2. Set up your [Environment](#2.2) according to the instructions in Module 1
3. Follow each module sequentially, as concepts build upon previous modules

Note that Module 2 requires a jailbroken device, but you can temporarily skip this module and return to it when you obtain access to a jailbroken device.

Sources: [Introduction.md:19-21]()

---

