<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This page provides a comprehensive introduction to APK-MITM, a command-line tool that automates the process of preparing Android APK files for HTTPS inspection. The document covers the tool's purpose, high-level architecture, and primary workflows. For detailed information about specific features, see [Purpose and Features](#1.1), and for installation instructions, see [Installation and Requirements](#1.2).

## What is APK-MITM?

APK-MITM is a CLI application that modifies Android application packages (APKs) to disable security features that prevent man-in-the-middle (MITM) inspection of HTTPS traffic. It automates the tedious process of bypassing certificate pinning and modifying network security configurations, allowing security professionals and developers to inspect encrypted traffic between Android applications and their servers.

```mermaid
graph TB
    User["User"] -->|"invokes"| CLI["CLI Command"]
    CLI -->|"initiates"| PatchingProcess["Patching Process"]
    PatchingProcess -->|"produces"| PatchedAPK["Patched APK"]
    PatchedAPK -->|"allows"| HTTPSInspection["HTTPS Traffic Inspection"]
    
    subgraph "Security Features Bypassed"
        CertificatePinning["Certificate Pinning"]
        NetworkSecurityConfig["Network Security Configuration"]
        TrustManagers["Custom TrustManagers"]
    end
    
    PatchingProcess -.->|"disables"| CertificatePinning
    PatchingProcess -.->|"modifies"| NetworkSecurityConfig
    PatchingProcess -.->|"patches"| TrustManagers
```

Sources: [package.json:1-13](). [README.md:1-17]()

## Key Components

APK-MITM is organized around several core components that work together to enable the patching process:

```mermaid
classDiagram
    class CLI {
        "Entry point"
        "Parses command options"
        "Orchestrates patching process"
    }
    
    class APKPatcher {
        "Handles single APK patching"
        "Controls patch sequence"
    }
    
    class BundlePatcher {
        "Handles app bundle patching"
        "Extracts/repackages bundles"
    }
    
    class PatchingTasks {
        "ModifyManifest"
        "DisableCertPinning"
        "CreateNetSecConfig" 
        "CopyCertificate"
    }
    
    class ExternalTools {
        "Apktool"
        "UberApkSigner"
    }
    
    class Utilities {
        "Process observation"
        "File system operations"
        "Tool downloads"
    }
    
    CLI --> APKPatcher: "orchestrates"
    CLI --> BundlePatcher: "orchestrates"
    APKPatcher --> PatchingTasks: "applies"
    BundlePatcher --> APKPatcher: "uses"
    APKPatcher --> ExternalTools: "uses"
    BundlePatcher --> ExternalTools: "uses"
    PatchingTasks --> Utilities: "uses"
    ExternalTools --> Utilities: "uses"
```

Sources: [package.json:31-43](). [README.md:11-15]()

## End-to-End Workflow

The following diagram illustrates the complete workflow from command invocation to producing a patched APK:

```mermaid
flowchart TD
    Start["CLI Invocation"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> DetermineInputType["Determine Input Type"]
    
    DetermineInputType -->|"APK"| DecodeAPK["Decode APK with Apktool"]
    DetermineInputType -->|"App Bundle\n(XAPK/APKS)"| ExtractBundle["Extract Bundle"]
    ExtractBundle --> FindBaseAPK["Identify Base APK"]
    FindBaseAPK --> DecodeAPK
    
    DecodeAPK --> PatchingPhase["Apply Patches"]
    
    subgraph "Patching Operations"
        direction TB
        PatchingPhase --> ModifyManifest["Modify AndroidManifest.xml"]
        PatchingPhase --> CreateNetSecConfig["Create Network Security Config"]
        PatchingPhase --> DisablePinning["Disable Certificate Pinning"]
        PatchingPhase --> AddCertificate["Add Custom Certificate (Optional)"]
    end
    
    PatchingPhase --> WaitCheck{Wait Flag Set?}
    WaitCheck -->|"Yes"| WaitForUser["Wait for User Modifications"]
    WaitCheck -->|"No"| EncodeAPK
    WaitForUser --> EncodeAPK["Encode APK with Apktool"]
    
    EncodeAPK --> SignAPK["Sign APK with UberApkSigner"]
    
    SignAPK -->|"Single APK"| OutputSingleAPK["Output Patched APK"]
    SignAPK -->|"App Bundle"| RepackageBundle["Repackage Bundle"]
    RepackageBundle --> OutputBundle["Output Patched Bundle"]
    
    OutputSingleAPK --> End["Process Complete"]
    OutputBundle --> End
```

Sources: [README.md:40-62]()

## Certificate Pinning Bypass

A key feature of APK-MITM is its ability to automatically detect and disable various certificate pinning implementations. The diagram below illustrates the certificate pinning bypass system:

```mermaid
graph TD
    Start["Certificate Pinning Bypass"] --> FindSmali["Find Smali Files"]
    FindSmali --> ProcessSmali["Process Smali Files"]
    ProcessSmali --> AnalyzeHeaders["Analyze Class Headers"]
    
    AnalyzeHeaders --> ApplyPatches["Apply Appropriate Patches"]
    
    subgraph "Patch Types"
        ClassPatches["Class-based Patches"]
        InterfacePatches["Interface-based Patches"] 
        MethodPatches["Method Replacement Patches"]
    end
    
    subgraph "Common Targets"
        OkHttp["OkHttp CertificatePinner"]
        TrustManager["X509TrustManager"]
        SSLSocketFactory["SSLSocketFactory"] 
        CertificatePinner["Custom Certificate Pinners"]
    end
    
    ApplyPatches --> ClassPatches
    ApplyPatches --> InterfacePatches
    ApplyPatches --> MethodPatches
    
    ClassPatches --> OkHttp
    ClassPatches --> CertificatePinner
    InterfacePatches --> TrustManager
    InterfacePatches --> SSLSocketFactory
```

Sources: [README.md:88]()

## Usage Scenarios

APK-MITM supports several usage scenarios:

| Scenario | Description | Command Example |
|----------|-------------|----------------|
| Basic APK Patching | Patch a single APK to disable certificate pinning | `apk-mitm example.apk` |
| App Bundle Patching | Patch applications distributed as Android App Bundles (XAPK, APKS) | `apk-mitm example.xapk` |
| Manual Modifications | Allow for manual file modifications during the patching process | `apk-mitm example.apk --wait` |
| Custom Certificate | Include a specific certificate in the app's trusted store | `apk-mitm example.apk --certificate proxy-cert.pem` |

Sources: [README.md:40-62](). [README.md:64-76]()

## External Tool Integration

APK-MITM relies on two primary external tools that are automatically downloaded and managed:

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        "string name"
        "object version"
        "jarPath()"
    }
    
    class Apktool {
        "decode(inputPath, outputPath)"
        "encode(inputPath, outputPath, useAapt2)"
        "run(args, logName)"
    }
    
    class UberApkSigner {
        "sign(inputPaths, options)"
    }
    
    Tool <|-- Apktool
    Tool <|-- UberApkSigner
    
    note for Apktool "Disassembles/reassembles APK files"
    note for UberApkSigner "Signs APKs with debug certificates"
```

Sources: [README.md:11-15](). [README.md:86-88]()

## Technical Requirements

To run APK-MITM, the following prerequisites are needed:

- Node.js version 14 or higher
- Java version 8 or higher
- For app bundle processing on Linux: `zip` and `unzip` utilities

For more detailed installation instructions, see [Installation and Requirements](#1.2).

Sources: [package.json:28-30](). [README.md:31-37]()

## Limitations

APK-MITM employs code modification rather than runtime hooking, which has both advantages and limitations:

- **No Root Required**: Works without requiring a rooted device
- **Complex Apps**: May encounter issues when disassembling and reassembling complex applications
- **Native Code**: Cannot bypass certificate pinning implemented in native code (e.g., Flutter apps)
- **Google Maps**: Apps using Google Maps with API key restrictions may require additional manual patching

For more advanced patching scenarios and troubleshooting, see [Troubleshooting](#7.3).

Sources: [README.md:19-30](). [README.md:78-82]()

---

