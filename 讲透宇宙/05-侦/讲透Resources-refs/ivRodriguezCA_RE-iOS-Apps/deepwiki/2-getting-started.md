<!-- source: DeepWiki mcp.deepwiki.com · repo ivRodriguezCA/RE-iOS-Apps · page 2 Getting Started · fetched 2026-11-16 -->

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

