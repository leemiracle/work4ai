# Page: Overview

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

# Page: Purpose and Features

# Purpose and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Overview

APK-MITM is a command-line tool designed to automate the preparation of Android APK files for HTTPS inspection. It addresses the challenges posed by modern Android security features that prevent man-in-the-middle (MITM) examination of encrypted network traffic. For installation instructions, see [Installation and Requirements](#1.2).

The tool serves as a bridge between security researchers, developers, and Android applications by automating what would otherwise be a complex, manual process of disabling security mechanisms like certificate pinning and modifying network security configurations.

Sources: [package.json:1-13](), [README.md:1-4]()

## Core Problem Addressed

Inspecting HTTPS traffic is a fundamental technique for understanding how mobile applications work and for security analysis. However, modern Android apps employ several mechanisms that prevent such inspection:

1. **Network Security Configuration** - Introduced in Android 7, allows developers to customize security settings for app network communications
2. **Certificate Pinning** - A security technique that prevents man-in-the-middle attacks by hardcoding expected certificate information 

These security features, while beneficial for protecting user data, create significant obstacles for legitimate analysis of application behavior.

```mermaid
flowchart TD
    A["Android App"] --- B["Security Features"]
    B --- C["Certificate Pinning"]
    B --- D["Network Security Configuration"]
    B --- E["Restricted Trust Store"]
    
    F["APK-MITM Tool"] --"Disables"--> C
    F --"Modifies"--> D
    F --"Expands"--> E
    
    G["Security Researcher/Developer"] --"Uses"--> F
    H["HTTPS Inspection"] <--"Enables"--> F
```

**Diagram: APK-MITM's Role in Overcoming Android Security Features**

Sources: [README.md:7-9](), [README.md:19-29]()

## Key Features

APK-MITM provides a comprehensive set of features to automate the HTTPS inspection preparation process:

| Feature | Description |
|---------|-------------|
| **APK File Decoding** | Uses Apktool to disassemble APK files into modifiable components |
| **Network Security Configuration Replacement** | Modifies XML configuration to allow user-added certificates |
| **Certificate Pinning Bypass** | Removes various implementations of certificate pinning from app code |
| **APK File Rebuilding** | Reassembles and signs the modified APK for installation |
| **App Bundle Support** | Handles modern Android App Bundle formats (XAPK, APKS) |
| **Manual Modification Support** | Provides a `--wait` option to allow custom changes during patching |
| **Custom Certificate Integration** | Allows specific certificates to be added directly to the app |

Sources: [README.md:9-17](), [README.md:64-76]()

## Patching Process Workflow

APK-MITM employs a systematic approach to modify Android applications:

```mermaid
flowchart LR
    A["Input APK/App Bundle"] --> B["decodeAPK()"]
    B --> C["modifyManifest()"]
    C --> D["replaceNetworkConfig()"]
    D --> E["disablePinning()"]
    E --> F["Wait for Manual Changes?"]
    F --"Yes (--wait flag)"--> G["User Modifications"]
    G --> H["encodeAPK()"]
    F --"No"--> H
    H --> I["signAPK()"]
    I --> J["Output Patched APK"]

    subgraph "APK-MITM Main Process"
    B
    C
    D
    E
    H
    I
    end
```

**Diagram: APK-MITM Processing Workflow**

Sources: [README.md:41-60]()

## Certificate Pinning Bypass Techniques

APK-MITM addresses multiple certificate pinning implementations commonly found in Android applications:

```mermaid
classDiagram
    class "DisablePinning" {
        +process()
    }
    
    class "OkHttpPinning" {
        +bypass()
    }
    
    class "TrustManagerPinning" {
        +bypass()
    }
    
    class "WebViewPinning" {
        +bypass()
    }
    
    class "NetworkSecurityConfig" {
        +modify()
    }
    
    "DisablePinning" --> "OkHttpPinning" : handles
    "DisablePinning" --> "TrustManagerPinning" : handles
    "DisablePinning" --> "WebViewPinning" : handles
    "DisablePinning" --> "NetworkSecurityConfig" : uses
```

**Diagram: Certificate Pinning Bypass System**

The tool targets various pinning mechanisms including:

1. **OkHttp CertificatePinner** - A common library for certificate pinning in Android apps
2. **X509TrustManager implementations** - Custom trust validators that enforce certificate expectations
3. **SSLSocketFactory customizations** - Socket factories that implement pinning at the connection level
4. **WebView certificate verifiers** - Pinning implemented in WebView components

Sources: [README.md:13-14](), [README.md:88]()

## Application Bundle Support

Android applications are increasingly distributed as App Bundles rather than single APK files. APK-MITM supports:

- **XAPK files** - Extended APK format often found on third-party app stores like APKPure
- **APKS files** - Split APK format that can be exported using tools like SAI

The process for handling these bundles involves:
1. Extracting the bundle contents
2. Identifying the base APK
3. Applying patches to the base APK
4. Repackaging the bundle with the patched base APK

Sources: [README.md:64-67]()

## Custom Certificate Integration

For devices where adding system certificates is impossible (like Android TVs), APK-MITM provides an option to add certificates directly to the app's Network Security Configuration:

```mermaid
flowchart TD
    A["Custom Certificate File (.pem/.der)"] --"--certificate option"--> B["APK-MITM"]
    B --> C["Extract Certificate"]
    C --> D["Copy to APK Resources"]
    D --> E["Reference in Network Security Config"]
    E --> F["App Trusts Specific Certificate"]
```

**Diagram: Custom Certificate Integration Flow**

This feature allows HTTPS inspection on a wider range of devices without requiring system-level certificate installation.

Sources: [README.md:74-76]()

## Limitations and Considerations

APK-MITM operates by disassembling and modifying app code, which has inherent limitations:

1. **Disassembly Complexity** - Some apps, especially large or heavily obfuscated ones, may not decode or encode properly with Apktool
2. **Native Code Limitations** - Certificate pinning implemented in native binaries (e.g., Flutter apps) may be difficult or impossible to bypass
3. **Google Maps Integration** - Apps using Google Maps with API key restrictions may require additional manual modifications

For more complex cases, runtime-based approaches using tools like Frida may be more effective, though they typically require rooted devices.

Sources: [README.md:19-29](), [README.md:78-83]()

## Integration with External Tools

APK-MITM leverages established tools in the Android reverse engineering ecosystem:

1. **Apktool** - Used for decoding and encoding APK files
2. **uber-apk-signer** - Used for signing the modified APK files

The tool automatically downloads and manages these dependencies, but also supports custom tool paths for users who need specific versions or configurations.

Sources: [README.md:11-15](), [README.md:82-83](), [README.md:86-88]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/tasks/check-prerequisites.ts](src/tasks/check-prerequisites.ts)
- [src/utils/get-java-version.ts](src/utils/get-java-version.ts)
- [src/utils/user-error.ts](src/utils/user-error.ts)

</details>



This document outlines the steps necessary to install the APK-MITM tool and details all system requirements. It covers platform-specific considerations and dependency management. For information about using the tool after installation, see [Purpose and Features](#1.1).

## System Requirements

APK-MITM has several prerequisites that must be satisfied before installation:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| Node.js     | 14.0.0 or higher | Runtime environment for the tool |
| Java        | 8 or higher      | Required for APK manipulation tools |
| Disk Space  | ~100MB          | For tool installation and tool caches |
| Operating System | Windows, macOS, or Linux | Cross-platform support |
| `zip`/`unzip` utilities | Any recent version | Required only for app bundle patching on Linux/macOS |

Sources: [package.json:28-30](), [src/tasks/check-prerequisites.ts:9-10]()

### Dependency Relationship

APK-MITM manages a suite of dependencies, both at runtime and during the installation process:

```mermaid
graph TD
    User(["User"]) -->|"installs"| APKMITM["APK-MITM"]
    
    subgraph "System Requirements"
        APKMITM -->|"requires"| NodeJS["Node.js ≥14"]
        APKMITM -->|"requires"| Java["Java ≥8"]
        APKMITM -->|"requires for app bundles\non Linux/macOS"| ZipUtils["zip/unzip utilities"]
    end
    
    subgraph "Runtime Dependencies"
        APKMITM -->|"downloads & uses"| Apktool["Apktool"]
        APKMITM -->|"downloads & uses"| ApkSigner["UberApkSigner"]
        
        Apktool -->|"runs on"| Java
        ApkSigner -->|"runs on"| Java
    end
    
    subgraph "Node.js Dependencies"
        APKMITM -->|"requires"| NPMPackages["NPM Packages"]
        NPMPackages -->|"includes"| CrossZip["@tybys/cross-zip"]
        NPMPackages -->|"includes"| EnvPaths["env-paths"]
        NPMPackages -->|"includes"| Execa["execa"]
        NPMPackages -->|"includes"| OtherDeps["Other dependencies"]
    end
```

Sources: [package.json:31-43](), [src/tasks/check-prerequisites.ts:33-36]()

## Installation Process

APK-MITM is distributed as an npm package. The installation process involves checking prerequisites and installing the tool globally.

### Prerequisites Verification

Before installation, the system automatically verifies that all required dependencies are present:

```mermaid
flowchart TD
    Start([Start Installation]) --> CheckNode[Check Node.js Version]
    CheckNode -->|"Version ≥ 14"| CheckJava[Check Java Version]
    CheckNode -->|"Version < 14"| NodeError[Node.js Version Error]
    NodeError --> End([Installation Failed])
    
    CheckJava -->|"Version ≥ 8"| CheckTools[Check Additional Tools]
    CheckJava -->|"Version < 8"| JavaError[Java Version Error]
    JavaError --> End
    
    CheckTools -->|"App Bundle patching on Linux/macOS"| CheckZip[Check Zip Utilities]
    CheckTools -->|"Otherwise"| DownloadTools[Download Required Tools]
    
    CheckZip -->|"Available"| DownloadTools
    CheckZip -->|"Not Available"| ZipError[Zip Utilities Error]
    ZipError --> End
    
    DownloadTools --> Success([Installation Successful])
```

Sources: [src/tasks/check-prerequisites.ts:12-41](), [src/utils/get-java-version.ts:5-24]()

### Installation Steps

To install APK-MITM, follow these steps:

1. Ensure Node.js 14+ is installed
   ```bash
   node --version
   ```

2. Ensure Java 8+ is installed
   ```bash
   java -version
   ```

3. Install APK-MITM globally using npm
   ```bash
   npm install -g apk-mitm
   ```

4. For app bundle patching on Linux/macOS, ensure zip utilities are installed
   - On Debian/Ubuntu:
     ```bash
     sudo apt install zip unzip
     ```
   - On macOS with Homebrew:
     ```bash
     brew install zip unzip
     ```

5. Verify installation
   ```bash
   apk-mitm --version
   ```

Sources: [README.md:31-37](), [package.json:14]()

## Tool Management

APK-MITM automatically manages the required external tools (Apktool and UberApkSigner) during runtime:

```mermaid
sequenceDiagram
    participant User as "User"
    participant APKMITM as "APK-MITM"
    participant Check as "CheckPrerequisites"
    participant DownloadTools as "DownloadTools"
    participant Cache as "Tool Cache"
    participant Network as "Internet"
    
    User->>APKMITM: Run command
    APKMITM->>Check: checkPrerequisites()
    Check->>Check: Check Node.js version
    Check->>Check: Check Java version
    Check->>Check: Check zip utilities (if needed)
    Check->>DownloadTools: downloadTools()
    
    DownloadTools->>Cache: Check if tools exist in cache
    
    alt Tools not in cache
        DownloadTools->>Network: Download Apktool
        Network-->>DownloadTools: Apktool JAR
        DownloadTools->>Cache: Save Apktool
        
        DownloadTools->>Network: Download UberApkSigner
        Network-->>DownloadTools: UberApkSigner JAR
        DownloadTools->>Cache: Save UberApkSigner
    end
    
    DownloadTools-->>APKMITM: Tools ready
    APKMITM-->>User: Proceed with command
```

Sources: [src/tasks/check-prerequisites.ts:36-40]()

## Troubleshooting

### Common Installation Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| "No 'java' executable could be found!" | Java not installed or not in PATH | Install Java or add it to your PATH environment variable |
| Version error for Node.js | Outdated Node.js version | Update Node.js to version 14 or higher |
| Version error for Java | Outdated Java version | Update Java to version 8 or higher |
| Missing zip utilities | Not installed on Linux/macOS | Install using package manager (apt, brew, etc.) |
| Permission errors during npm install | Insufficient permissions | Use `sudo npm install -g apk-mitm` on Linux/macOS or run as administrator on Windows |

Sources: [src/utils/get-java-version.ts:16-20](), [src/tasks/check-prerequisites.ts:60-67]()

### Java Version Detection

The tool detects Java versions through the `java -version` command and uses a regex pattern to extract the major version number. The system correctly handles both legacy Java versions (1.8 = Java 8) and modern Java versions (11, 15, etc.).

```
Pattern: /"(?:1\.)?(?<major>\d+).*?"/
```

Examples of matched versions:
- `openjdk version "1.8.0_292"` → `8`
- `openjdk version "11.0.11"` → `11`
- `java version "15"` → `15`

Sources: [src/utils/get-java-version.ts:26-35]()

## System Architecture Context

APK-MITM's installation requirements fit within the larger system architecture:

```mermaid
flowchart TD
    User["User"] -->|"installs"| CLI["CLI Interface"]
    
    subgraph "Installation Components"
        CLI -->|"validates"| Prerequisites["Prerequisites Checker"]
        Prerequisites -->|"verifies"| NodeVersion["Node.js Version"]
        Prerequisites -->|"verifies"| JavaVersion["Java Version"]
        Prerequisites -->|"verifies"| ZipUtils["Zip Utilities"]
        Prerequisites -->|"triggers"| ToolDownload["Tool Downloader"]
    end
    
    subgraph "Runtime Components"
        CLI -->|"orchestrates"| PatchingSystem["Patching System"]
        PatchingSystem -->|"uses"| ApktoolTool["Apktool"]
        PatchingSystem -->|"uses"| SigningTool["UberApkSigner"]
        
        ApktoolTool -->|"requires"| Java
        SigningTool -->|"requires"| Java
    end
```

Sources: [src/tasks/check-prerequisites.ts:12-41](), [package.json:31-43]()

## Version Compatibility

APK-MITM is designed to work with specific versions of its dependencies:

| Component | Compatible Versions | Notes |
|-----------|---------------------|-------|
| Node.js | 14.x, 16.x, 18.x, 20.x | Tested and confirmed compatible |
| Java | 8 through 17 | Both Oracle JDK and OpenJDK are supported |
| Operating System | Windows 10+, macOS 10.15+, Ubuntu 20.04+, other modern Linux distros | Cross-platform by design |

Sources: [package.json:28-30](), [src/tasks/check-prerequisites.ts:9-10]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/cli.ts](src/cli.ts)
- [src/index.ts](src/index.ts)

</details>



This document provides a comprehensive overview of the APK-MITM system architecture and component organization. It explains how the different parts of the system work together to achieve the goal of patching Android APK files for HTTPS traffic inspection. For information about specific patching tasks, see [Patching Tasks](#4).

## System Overview

APK-MITM follows a modular architecture designed around a central CLI interface that orchestrates various patching operations. The system handles both individual APK files and app bundles (XAPK, APKS) through specialized patching processes.

```mermaid
graph TD
    User(("User")) -->|"invokes"| CLI["CLI Interface"]
    CLI -->|"orchestrates"| PatchAPK["APK Patching"]
    CLI -->|"orchestrates"| PatchAppBundle["App Bundle Patching"]
    
    PatchAPK -->|"applies"| Tasks["Task Orchestration"]
    PatchAppBundle -->|"uses"| PatchAPK
    
    Tasks --> ModifyManifest["Modify Manifest"]
    Tasks --> DisableCertPinning["Disable Certificate Pinning"]
    Tasks --> CreateNetSecConfig["Create Network Security Config"]
    Tasks --> CopyCertificate["Copy Certificate File"]
    
    PatchAPK -->|"uses"| Tools["External Tools"]
    
    subgraph "External Tools"
        Tools --> Apktool["Apktool"]
        Tools --> UberApkSigner["UberApkSigner"]
    end
    
    subgraph "Utilities"
        Utilities["Utility Functions"]
        Utilities --> ObserveProcess["Process Observation"]
        Utilities --> FileSystem["FS Operations"]
        Utilities --> DownloadTools["Tool Download"]
    end
    
    CLI -->|"uses"| Utilities
    Tasks -->|"uses"| Utilities
    Tools -->|"uses"| Utilities
```

Sources: [src/cli.ts](), [src/index.ts]()

## Core Components

The APK-MITM system consists of several core components that work together:

1. **CLI Interface**: Entry point that processes user arguments, sets up the environment, and initiates the appropriate patching task.

2. **Patching Tasks**:
   - **APK Patching**: Handles patching of individual APK files
   - **App Bundle Patching**: Manages extraction, patching, and repackaging of app bundles (XAPK, APKS)

3. **Patch Operations**:
   - Manifest modification
   - Certificate pinning disablement
   - Network security configuration creation
   - Certificate file integration

4. **External Tool Integration**:
   - Apktool: For APK decoding/encoding
   - UberApkSigner: For signing patched APKs

5. **Utility Functions**:
   - File system operations
   - Process observation
   - Tool downloading and caching

Sources: [src/cli.ts:16-29](), [src/cli.ts:41-151]()

## Processing Flow

The following diagram illustrates the end-to-end flow of APK-MITM's patching process:

```mermaid
flowchart TB
    Start(["CLI Invocation"]) --> ParseArgs["Parse Arguments"]
    ParseArgs --> DetermineTask["Determine Task Type"]
    
    DetermineTask -->|"APK"| DecodeAPK["Decode APK with Apktool"]
    DetermineTask -->|"XAPK/APKS Bundle"| ExtractBundle["Extract Bundle"]
    
    ExtractBundle --> IdentifyBaseAPK["Identify Base APK"]
    IdentifyBaseAPK --> DecodeAPK
    
    DecodeAPK --> ApplyPatches["Apply Patches"]
    
    ApplyPatches --> ModManifest["Modify AndroidManifest.xml"]
    ApplyPatches --> CreateNSC["Create Network Security Config"]
    ApplyPatches --> DisablePinning["Disable Certificate Pinning"]
    ApplyPatches -->|"If provided"| AddCert["Add Certificate"]
    
    ModManifest --> WaitFlag{"Wait Flag?"}
    CreateNSC --> WaitFlag
    DisablePinning --> WaitFlag
    AddCert --> WaitFlag
    
    WaitFlag -->|"Yes"| UserMod["Wait for User Modifications"]
    WaitFlag -->|"No"| BuildAPK
    UserMod --> BuildAPK["Encode APK with Apktool"]
    
    BuildAPK --> SignAPK["Sign APK with UberApkSigner"]
    
    SignAPK -->|"Single APK"| OutputAPK["Output Patched APK"]
    SignAPK -->|"Bundle"| RepackBundle["Repackage Bundle"]
    RepackBundle --> OutputBundle["Output Patched Bundle"]
    
    OutputAPK --> End(["Completed"])
    OutputBundle --> End
```

Sources: [src/cli.ts:157-204](), [package.json:31-43]()

## TaskOptions Structure

The `TaskOptions` interface serves as a configuration container for patching operations, encapsulating all necessary parameters:

```mermaid
classDiagram
    class TaskOptions {
      +string inputPath
      +string outputPath
      +boolean skipDecode
      +boolean skipPatches
      +boolean debuggable
      +string certificatePath
      +string mapsApiKey
      +Apktool apktool
      +UberApkSigner uberApkSigner
      +string tmpDir
      +boolean wait
      +boolean isAppBundle
    }
    
    class Tool {
      <<abstract>>
      +string name
      +object version
    }
    
    class Apktool {
      +decode(inputPath, outputPath)
      +encode(inputPath, outputPath, useAapt2)
    }
    
    class UberApkSigner {
      +sign(inputPaths, options)
    }
    
    TaskOptions --> Apktool : contains
    TaskOptions --> UberApkSigner : contains
    Tool <|-- Apktool : extends
    Tool <|-- UberApkSigner : extends
```

Sources: [src/cli.ts:16-29](), [src/cli.ts:79-83]()

## Component Interaction

The following diagram shows how different components interact during the patching process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant TaskDeterminer as "Task Determiner"
    participant PatchAPK as "APK Patcher"
    participant PatchBundle as "App Bundle Patcher"
    participant Tools as "External Tools"
    participant Patches as "Patching Tasks"
    
    User->>CLI: Invoke with arguments
    CLI->>TaskDeterminer: Determine task type
    
    alt APK File
        TaskDeterminer->>PatchAPK: Create APK patching task
    else App Bundle
        TaskDeterminer->>PatchBundle: Create bundle patching task
        PatchBundle->>PatchAPK: Use for patching extracted APK
    end
    
    PatchAPK->>Tools: Decode APK
    PatchAPK->>Patches: Apply patches
    
    Patches->>Patches: Modify manifest
    Patches->>Patches: Disable certificate pinning
    Patches->>Patches: Create network security config
    Patches->>Patches: Add certificate (if provided)
    
    PatchAPK->>Tools: Encode APK
    PatchAPK->>Tools: Sign APK
    
    alt App Bundle
        PatchAPK->>PatchBundle: Return patched APK
        PatchBundle->>PatchBundle: Repackage bundle
    end
    
    CLI->>User: Return patched output
```

Sources: [src/cli.ts:94-146]()

## External Dependencies

APK-MITM relies on several external tools and libraries:

1. **Core External Tools**:
   - **Apktool**: Used for decoding and encoding APK files
   - **UberApkSigner**: Used for signing patched APK files

2. **Node.js Dependencies**:
   - Process execution: `execa`
   - File system operations: Node.js built-in, enhanced with custom utilities
   - Command-line interface: `yargs-parser`
   - Task visualization: `listr`, `rxjs`
   - XML manipulation: `xml-js`
   - Temporary file management: `tempy`
   - Archive handling: `@tybys/cross-zip`

```mermaid
graph TD
    APK_MITM["APK-MITM System"] -->|"uses"| Apktool["Apktool (Java)"]
    APK_MITM -->|"uses"| UberApkSigner["UberApkSigner (Java)"]
    
    APK_MITM -->|"depends on"| NodeLibs["Node.js Libraries"]
    
    subgraph "Node.js Dependencies"
        NodeLibs --> Execa["execa"]
        NodeLibs --> YargsParser["yargs-parser"]
        NodeLibs --> Listr["listr"]
        NodeLibs --> RxJS["rxjs"]
        NodeLibs --> XMLJS["xml-js"]
        NodeLibs --> Tempy["tempy"]
        NodeLibs --> CrossZip["@tybys/cross-zip"]
        NodeLibs --> FSUtils["fs utilities"]
    end
    
    APK_MITM -->|"outputs"| PatchedAPK["Patched APK/Bundle"]
    APK_MITM -->|"requires input"| OriginalAPK["Original APK/Bundle"]
```

Sources: [package.json:31-43]()

## Error Handling Architecture

APK-MITM implements a structured error handling system to provide meaningful feedback to users:

```mermaid
graph TD
    Error["Error Occurs"] --> ErrorType{"Error Type?"}
    
    ErrorType -->|"UserError"| SimpleMessage["Display Simple Message"]
    ErrorType -->|"Command Error"| FormatCommand["Format Command Error"]
    ErrorType -->|"Other Error"| ShowStack["Show Stack Trace"]
    
    FormatCommand --> Highlight["Highlight Important Messages"]
    FormatCommand --> DeEmphasize["De-emphasize Less Relevant Info"]
    
    Highlight --> Display["Display to User"]
    DeEmphasize --> Display
    SimpleMessage --> Display
    ShowStack --> Display
    
    Display --> ShowLogs["Show Path to Full Logs"]
    ShowLogs --> CheckArch{"ARM Architecture?"}
    
    CheckArch -->|"Yes"| ShowWarning["Show ARM Warning"]
    CheckArch -->|"No"| Exit["Exit Process"]
    
    ShowWarning --> Exit
```

Sources: [src/cli.ts:206-300]()

## Development Considerations

The architecture of APK-MITM is designed to be:

1. **Modular**: Different components have specific responsibilities
2. **Extensible**: New patching methods can be added
3. **User-friendly**: Detailed error messages and progress reporting
4. **Cross-platform**: Works on various operating systems

The system has special handling for ARM-based systems, which are not officially supported, and includes detailed logging to help with troubleshooting.

Sources: [src/cli.ts:291-300](), [package.json:28-30]()

---

# Page: High-Level Design

# High-Level Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/cli.ts](src/cli.ts)
- [src/patch-apk.ts](src/patch-apk.ts)
- [src/patch-app-bundle.ts](src/patch-app-bundle.ts)

</details>



This document presents the high-level design of APK-MITM, a command-line tool that automates the process of patching Android APK files to enable HTTPS traffic inspection. It covers the major architectural components, their interactions, and the key design principles that guide the system's implementation.

For information about component interactions in greater detail, see [Component Interactions](#2.2). For information about the external dependencies used by the system, see [External Dependencies](#2.3).

## System Overview

APK-MITM is designed to modify Android APK files to disable certificate pinning and add network security configurations that allow for HTTPS inspection through man-in-the-middle proxies. The tool supports both individual APK files and Android App Bundles (XAPK/APKS).

### Key Capabilities

- Decode and modify APK files using Apktool
- Disable various certificate pinning implementations
- Create or modify network security configurations
- Add custom certificates for HTTPS inspection
- Make applications debuggable (optional)
- Handle Android App Bundles (XAPK/APKS format)
- Sign patched applications with UberApkSigner

## Architectural Components

### Main Component Diagram

```mermaid
graph TD
    User["User"] --> CLI["CLI Interface"]
    CLI --> DetermineTask["determineTask()"]
    DetermineTask -->|"APK"| PatchAPK["patchApk()"]
    DetermineTask -->|"XAPK"| PatchXAPK["patchXapkBundle()"]
    DetermineTask -->|"APKS"| PatchAPKS["patchApksBundle()"]
    
    PatchXAPK --> ExtractBundle["Extract Bundle"]
    PatchXAPK --> FindBaseAPK["Find Base APK"]
    PatchXAPK --> PatchAPK
    PatchXAPK --> SignAll["Sign All APKs"]
    PatchXAPK --> Repackage["Repackage Bundle"]
    
    PatchAPKS --> ExtractBundle
    PatchAPKS --> PatchAPK
    PatchAPKS --> SignAll
    PatchAPKS --> Repackage
    
    PatchAPK --> CheckPrereq["checkPrerequisites()"]
    PatchAPK --> DecodeAPK["apktool.decode()"]
    PatchAPK --> ApplyPatches["applyPatches()"]
    PatchAPK --> WaitOption["Wait (optional)"]
    PatchAPK --> EncodeAPK["apktool.encode()"]
    PatchAPK --> SignAPK["uberApkSigner.sign()"]
    
    ApplyPatches --> ModifyManifest["Modify AndroidManifest.xml"]
    ApplyPatches --> DisablePinning["Disable Certificate Pinning"]
    ApplyPatches --> CreateNetSecConfig["Create Network Security Config"]
    ApplyPatches --> AddCert["Add Certificate"]
    
    DecodeAPK --> Apktool["Apktool"]
    EncodeAPK --> Apktool
    SignAPK --> UberApkSigner["UberApkSigner"]
    SignAll --> UberApkSigner
```

Sources: [src/cli.ts:39-151](), [src/patch-apk.ts:12-94](), [src/patch-app-bundle.ts:14-90]()

## Core Components

### 1. Command-Line Interface (CLI)

The CLI is the entry point for users to interact with APK-MITM. It handles argument parsing, determines the appropriate patching task, and orchestrates the execution of the patching process.

Key responsibilities:
- Parse command-line arguments using `yargs-parser`
- Determine the appropriate task based on the input file type
- Configure external tools (Apktool and UberApkSigner)
- Manage temporary directories
- Handle errors and provide user feedback

The CLI defines a `TaskOptions` interface that configures the entire patching process:

```mermaid
classDiagram
    class TaskOptions {
        +String inputPath
        +String outputPath
        +Boolean skipDecode
        +Boolean skipPatches
        +Boolean debuggable
        +String certificatePath
        +String mapsApiKey
        +Apktool apktool
        +UberApkSigner uberApkSigner
        +String tmpDir
        +Boolean wait
        +Boolean isAppBundle
    }
```

Sources: [src/cli.ts:16-29](), [src/cli.ts:41-151]()

### 2. APK Patching Process

The core functionality is implemented in the `patchApk` function, which creates a sequence of tasks for patching an individual APK file. Tasks are managed using the `Listr` library, which provides progress reporting and task orchestration.

Key steps:
1. Check prerequisites
2. Decode the APK using Apktool
3. Apply patches to modify the APK
4. Optionally wait for user modifications
5. Encode the patched APK 
6. Sign the patched APK

The encoding process includes a fallback mechanism - if encoding with AAPT2 fails, the system will try again with AAPT.

Sources: [src/patch-apk.ts:12-94]()

### 3. App Bundle Handling

APK-MITM extends its capabilities to handle Android App Bundles (XAPK/APKS format) through two specialized functions:

- `patchXapkBundle`: For XAPK bundles
- `patchApksBundle`: For APKS bundles

Both use a common `patchAppBundle` function that:
1. Extracts the bundle using the `cross-zip` library
2. Identifies the base APK
3. Patches the base APK using the `patchApk` function
4. Signs all APKs in the bundle
5. Repackages the bundle

Sources: [src/patch-app-bundle.ts:14-89]()

### 4. External Tool Integration

APK-MITM integrates with external Java-based tools:

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +String name
        +Object version
        #String jarPath()
    }
    
    class Apktool {
        +decode(inputPath, outputPath)
        +encode(inputPath, outputPath, useAapt2)
        -run(args, logName)
    }
    
    class UberApkSigner {
        +sign(inputPaths, options)
    }
    
    Tool <|-- Apktool
    Tool <|-- UberApkSigner
```

- **Apktool**: For decoding and encoding APK files
- **UberApkSigner**: For signing the patched APKs

These tools are abstracted through wrapper classes that extend a common `Tool` class, making it easier to manage their execution and output.

Sources: [package.json:31-44]()

## Processing Flow

### End-to-End Application Flow

```mermaid
flowchart LR
    Start([CLI Invocation]) --> ParseArgs[Parse Arguments]
    ParseArgs --> CheckArgs[Check Argument Validity]
    CheckArgs --> DetermineTask[Determine Task Type]
    
    DetermineTask -->|APK| DecodeAPK[Decode APK with Apktool]
    DetermineTask -->|XAPK/APKS Bundle| ExtractBundle[Extract Bundle]
    ExtractBundle --> IdentifyBase[Identify Base APK]
    IdentifyBase --> DecodeAPK
    
    DecodeAPK --> ApplyPatches[Apply Patches]
    
    subgraph "Patching Process"
        ApplyPatches --> ModManifest[Modify AndroidManifest.xml]
        ApplyPatches --> CreateNSC[Create Network Security Config]
        ApplyPatches --> DisablePinning[Disable Certificate Pinning]
        ApplyPatches -->|If provided| AddCert[Add Certificate]
    end
    
    ApplyPatches --> Wait{Wait Flag?}
    Wait -->|Yes| UserMod[Wait for User Modifications]
    Wait -->|No| EncodeAPK
    UserMod --> EncodeAPK[Encode APK with Apktool]
    
    EncodeAPK --> EncodeMethod{AAPT2 Success?}
    EncodeMethod -->|No| FallbackAApt[Fallback to AAPT]
    EncodeMethod -->|Yes| SignAPK
    FallbackAApt --> SignAPK[Sign APK with UberApkSigner]
    
    SignAPK -->|Single APK| OutputAPK[Output Patched APK]
    SignAPK -->|Bundle| SignAll[Sign All APKs in Bundle]
    SignAll --> Repack[Repackage Bundle]
    Repack --> OutputBundle[Output Patched Bundle]
    
    OutputAPK --> CleanTemp[Clean Temporary Files]
    OutputBundle --> CleanTemp
    CleanTemp --> End([Completed])
```

Sources: [src/cli.ts:39-151](), [src/patch-apk.ts:12-94](), [src/patch-app-bundle.ts:14-89]()

This diagram illustrates the complete flow from CLI invocation to final output. The process handles different input types, applies various patches, and includes options for user customization.

## Patching Operations

The patching process involves several key operations:

1. **Manifest Modification**: Updates the AndroidManifest.xml to include network security configuration references
2. **Certificate Pinning Bypass**: Disables various certificate pinning implementations in the app's code
3. **Network Security Configuration**: Creates or modifies the XML configuration to allow HTTPS inspection
4. **Certificate Integration**: Adds custom certificates to the app for HTTPS inspection

These operations are applied as part of the `applyPatches` function, which is called during the APK patching process.

## Design Principles

APK-MITM follows several key design principles:

1. **Modularity**: The system is divided into distinct components with clear responsibilities
2. **Task-Based Architecture**: The patching process is organized as a sequence of discrete tasks
3. **Extensibility**: The design allows for easy addition of new patching capabilities
4. **Error Handling**: The system includes robust error reporting and fallback mechanisms
5. **User Experience**: Progress reporting and clear feedback are provided throughout the process

Sources: [src/cli.ts:132-150](), [src/patch-apk.ts:62-80]()

## Configuration Structure

```mermaid
classDiagram
    class CLI {
        +parseArgs()
        +determineTask()
        +showHelp()
        +showVersions()
    }
    
    class TaskOptions {
        +String inputPath
        +String outputPath
        +Boolean skipDecode
        +Boolean skipPatches
        +Boolean debuggable
        +String certificatePath
        +String mapsApiKey
        +Apktool apktool
        +UberApkSigner uberApkSigner
        +String tmpDir
        +Boolean wait
        +Boolean isAppBundle
    }
    
    class PatchingFunctions {
        +patchApk(TaskOptions)
        +patchXapkBundle(TaskOptions)
        +patchApksBundle(TaskOptions)
    }
    
    CLI --> TaskOptions : creates
    PatchingFunctions --> TaskOptions : consumes
```

Sources: [src/cli.ts:16-29](), [src/cli.ts:41-151](), [src/patch-apk.ts:12-94](), [src/patch-app-bundle.ts:14-22]()

This diagram shows how the CLI creates a `TaskOptions` object that configures the patching process, which is then consumed by the patching functions.

## Error Handling

APK-MITM includes a comprehensive error handling system that:

1. Captures and formats errors from external tools
2. Provides fallback mechanisms for common failure scenarios
3. Generates user-friendly error messages
4. Preserves logs for troubleshooting

The system defines a custom `UserError` class for user-facing errors and has specialized error formatting for external tool errors.

Sources: [src/cli.ts:132-150](), [src/cli.ts:206-231]()

## Summary

The APK-MITM tool follows a modular, task-based architecture to automate the patching of Android APK files. It consists of a CLI interface, core patching functionality, app bundle handling, and integration with external tools. The system is designed with a focus on modularity, extensibility, and user experience, making it a robust solution for enabling HTTPS inspection of Android applications.

---

# Page: Component Interactions

# Component Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/patch-apk.ts](src/patch-apk.ts)
- [src/patch-app-bundle.ts](src/patch-app-bundle.ts)
- [src/tasks/apply-patches.ts](src/tasks/apply-patches.ts)
- [src/tasks/copy-certificate-file.ts](src/tasks/copy-certificate-file.ts)

</details>



This page details how the different components of APK-MITM interact with each other to achieve the core functionality of patching Android APK files. It explains the communication flows, dependencies, and sequences among the various code modules. For a high-level overview of the architecture and design principles, see [High-Level Design](#2.1).

## Core Component Relationships

APK-MITM consists of several interacting components that work together to decode, patch, and rebuild Android applications. Below is a diagram showing the primary component relationships.

```mermaid
graph TD
    subgraph "Entry Point"
        CLI["CLI (cli.ts)"]
    end

    subgraph "Task Orchestrators"
        PatchAPK["patchApk (patch-apk.ts)"]
        PatchAppBundle["patchAppBundle (patch-app-bundle.ts)"]
    end

    subgraph "Core Patching"
        ApplyPatches["applyPatches (tasks/apply-patches.ts)"]
        ModifyManifest["modifyManifest (tasks/modify-manifest.ts)"]
        CreateNetSecConfig["createNetworkSecurityConfig (tasks/create-netsec-config.ts)"]
        DisableCertPinning["disableCertificatePinning (tasks/disable-certificate-pinning.ts)"]
        CopyCertFile["copyCertificateFile (tasks/copy-certificate-file.ts)"]
    end

    subgraph "External Tools"
        Apktool["Apktool"]
        UberApkSigner["UberApkSigner"]
    end

    CLI -->|"calls with TaskOptions"| PatchAPK
    CLI -->|"calls with TaskOptions"| PatchAppBundle
    PatchAppBundle -->|"calls for base.apk"| PatchAPK
    
    PatchAPK -->|"calls"| ApplyPatches
    PatchAPK -->|"uses"| Apktool
    PatchAPK -->|"uses"| UberApkSigner
    
    ApplyPatches -->|"calls"| ModifyManifest
    ApplyPatches -->|"calls"| CreateNetSecConfig
    ApplyPatches -->|"calls"| DisableCertPinning
    ApplyPatches -->|"calls"| CopyCertFile
```

Sources: [src/cli.ts:40-151](src/cli.ts:40-151), [src/patch-apk.ts:12-94](src/patch-apk.ts:12-94), [src/patch-app-bundle.ts:14-81](src/patch-app-bundle.ts:14-81), [src/tasks/apply-patches.ts:9-53](src/tasks/apply-patches.ts:9-53)

## Component Flow Sequence

The following diagram illustrates the execution sequence of components when processing an APK file. It shows how control flows from the CLI through various processing stages.

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI (cli.ts)"
    participant DetTask as "determineTask"
    participant PatchAPK as "patchApk"
    participant PatchBundle as "patchAppBundle"
    participant ApplyPatch as "applyPatches"
    participant Apktool as "Apktool"
    participant UberSigner as "UberApkSigner"

    User->>CLI: Execute with input path
    CLI->>DetTask: determineTask(inputPath)
    DetTask-->>CLI: Return taskFunction (patchApk or patchXapk/patchApks)
    
    alt If input is single APK
        CLI->>PatchAPK: patchApk(options)
        PatchAPK->>Apktool: decode(inputPath, decodeDir)
        Apktool-->>PatchAPK: decoding complete
        PatchAPK->>ApplyPatch: applyPatches(decodeDir, options)
        ApplyPatch-->>PatchAPK: patches applied
        PatchAPK->>Apktool: encode(decodeDir, tmpApkPath)
        Apktool-->>PatchAPK: encoding complete
        PatchAPK->>UberSigner: sign([tmpApkPath], options)
        UberSigner-->>PatchAPK: signing complete
    else If input is app bundle (XAPK/APKS)
        CLI->>PatchBundle: patchXapkBundle/patchApksBundle(options)
        PatchBundle->>PatchBundle: Extract bundle
        PatchBundle->>PatchBundle: Find base APK
        PatchBundle->>PatchAPK: patchApk with baseApkPath
        PatchAPK-->>PatchBundle: base APK patched
        PatchBundle->>UberSigner: sign all APKs
        UberSigner-->>PatchBundle: all APKs signed
        PatchBundle->>PatchBundle: Repackage bundle
    end
    
    CLI-->>User: Output patched file
```

Sources: [src/cli.ts:40-151](src/cli.ts:40-151), [src/cli.ts:157-204](src/cli.ts:157-204), [src/patch-apk.ts:12-94](src/patch-apk.ts:12-94), [src/patch-app-bundle.ts:22-81](src/patch-app-bundle.ts:22-81)

## Task Options Flow

The `TaskOptions` interface plays a crucial role in the component interactions as it carries the configuration and context between the different components. Below is a diagram showing how `TaskOptions` flows through the system.

```mermaid
classDiagram
    class TaskOptions {
        inputPath: string
        outputPath: string
        skipPatches: boolean
        certificatePath?: string
        mapsApiKey?: string
        apktool: Apktool
        uberApkSigner: UberApkSigner
        tmpDir: string
        wait: boolean
        isAppBundle: boolean
        debuggable: boolean
        skipDecode: boolean
    }

    class CLI {
        main()
        determineTask(inputPath)
        getErrorMessage(error, options)
    }

    class PatchAPK {
        patchApk(options: TaskOptions)
        showAppBundleWarning()
    }

    class PatchAppBundle {
        patchXapkBundle(options: TaskOptions)
        patchApksBundle(options: TaskOptions)
        patchAppBundle(options: TaskOptions, config)
    }

    class ApplyPatches {
        applyPatches(decodeDir, options)
    }

    CLI --> TaskOptions : creates
    TaskOptions --> PatchAPK : passed to
    TaskOptions --> PatchAppBundle : passed to
    PatchAPK --> ApplyPatches : passes subset of options
    PatchAppBundle --> PatchAPK : creates modified options
```

Sources: [src/cli.ts:16-29](src/cli.ts:16-29), [src/patch-apk.ts:12-41](src/patch-apk.ts:12-41), [src/patch-app-bundle.ts:22-63](src/patch-app-bundle.ts:22-63), [src/tasks/apply-patches.ts:9-20](src/tasks/apply-patches.ts:9-20)

## Listr Task Orchestration

A key pattern in APK-MITM is the use of Listr for task orchestration. Components interact by creating and executing Listr task lists, which provide a structured way to run sequential operations with progress reporting.

```mermaid
graph TD
    subgraph "Task Orchestrators"
        PatchAPK["patchApk"]
        PatchAppBundle["patchAppBundle"]
    end

    subgraph "Listr Task Lists"
        APKTasks["APK Task List"]
        BundleTasks["Bundle Task List"]
        PatchTasks["Patch Task List"]
        EncodeTasks["Encode Task List"]
    end

    PatchAPK -->|"returns"| APKTasks
    PatchAppBundle -->|"returns"| BundleTasks
    APKTasks -->|"includes"| PatchTasks
    APKTasks -->|"includes"| EncodeTasks
    
    subgraph "Context Sharing"
        TaskContext["Task Context Object"]
    end
    
    APKTasks -->|"passes/updates"| TaskContext
    BundleTasks -->|"passes/updates"| TaskContext
    PatchTasks -->|"passes/updates"| TaskContext
```

Sources: [src/patch-apk.ts:22-93](src/patch-apk.ts:22-93), [src/patch-app-bundle.ts:28-80](src/patch-app-bundle.ts:28-80), [src/tasks/apply-patches.ts:21-52](src/tasks/apply-patches.ts:21-52)

## External Tool Integration

APK-MITM integrates with external tools, primarily Apktool and UberApkSigner, to perform key operations. The following diagram shows how these tools are initialized and used across components.

```mermaid
graph TD
    CLI["CLI (cli.ts)"] -->|"initializes"| Apktool["Apktool (tools/apktool.ts)"]
    CLI -->|"initializes"| UberApkSigner["UberApkSigner (tools/uber-apk-signer.ts)"]
    
    Apktool -->|"extends"| Tool["Tool (abstract class)"]
    UberApkSigner -->|"extends"| Tool
    
    PatchAPK["patchApk (patch-apk.ts)"] -->|"uses for decode/encode"| Apktool
    PatchAPK -->|"uses for signing"| UberApkSigner
    
    PatchAppBundle["patchAppBundle (patch-app-bundle.ts)"] -->|"only uses for signing"| UberApkSigner
    
    subgraph "Tool Operations"
        ApktoolDecode["decode(inputPath, outputPath)"]
        ApktoolEncode["encode(inputPath, outputPath, useAapt2)"]
        UberSign["sign(inputPaths, options)"]
    end
    
    Apktool -->|"provides"| ApktoolDecode
    Apktool -->|"provides"| ApktoolEncode
    UberApkSigner -->|"provides"| UberSign
```

Sources: [src/cli.ts:79-83](src/cli.ts:79-83), [src/patch-apk.ts:30-78](src/patch-apk.ts:30-78), [src/patch-app-bundle.ts:71-73](src/patch-app-bundle.ts:71-73)

## APK vs. App Bundle Processing

APK-MITM handles both single APK files and app bundles (XAPK/APKS). The following diagram illustrates the differences and similarities in how these are processed.

```mermaid
graph TD
    subgraph "Input Determination"
        CLI["CLI (cli.ts)"]
        DetermineTask["determineTask()"]
    end
    
    CLI -->|"calls"| DetermineTask
    
    subgraph "Processing Path"
        SingleAPK["Single APK Processing"]
        AppBundle["App Bundle Processing"]
    end
    
    DetermineTask -->|"if .apk extension"| SingleAPK
    DetermineTask -->|"if .xapk/.apks extension"| AppBundle
    
    SingleAPK -->|"calls directly"| PatchAPK["patchApk()"]
    AppBundle -->|"calls"| PatchBundle["patchXapkBundle() or patchApksBundle()"]
    PatchBundle -->|"extracts bundle"| ExtractBundle["Extract Bundle"]
    ExtractBundle -->|"finds base APK"| FindBase["Find base.apk"]
    FindBase -->|"for base APK only"| PatchAPK
    
    PatchAPK -->|"produces"| SignedAPK["Signed Patched APK"]
    PatchBundle -->|"signs all APKs"| SignAll["Sign All APKs in Bundle"]
    SignAll -->|"produces"| RepackagedBundle["Repackaged Bundle"]
```

Sources: [src/cli.ts:157-204](src/cli.ts:157-204), [src/patch-app-bundle.ts:22-81](src/patch-app-bundle.ts:22-81)

## Patch Application Process

The `applyPatches` function orchestrates the application of various patches to the decoded APK. The diagram below shows how these patches are organized and applied.

```mermaid
graph TD
    ApplyPatches["applyPatches (tasks/apply-patches.ts)"]
    
    subgraph "Patch Tasks"
        ModifyManifest["modifyManifest"]
        CreateNetSecConfig["createNetworkSecurityConfig"]
        DisableCertPinning["disableCertificatePinning"]
        CopyCertFile["copyCertificateFile"]
    end
    
    ApplyPatches -->|"first task"| ModifyManifest
    ApplyPatches -->|"conditional task"| CopyCertFile
    ApplyPatches -->|"creates file"| CreateNetSecConfig
    ApplyPatches -->|"final task"| DisableCertPinning
    
    subgraph "Patch Files"
        AndroidManifest["AndroidManifest.xml"]
        NSCFile["res/xml/nsc_mitm.xml"]
        CertFileInRaw["res/raw/certificate.pem/der"]
        SmaliFiles["Smali Files (certificate pinning)"]
    end
    
    ModifyManifest -->|"modifies"| AndroidManifest
    CreateNetSecConfig -->|"creates/updates"| NSCFile
    CopyCertFile -->|"copies to"| CertFileInRaw
    DisableCertPinning -->|"modifies"| SmaliFiles
    
    subgraph "Contextual Data"
        context["Task Context {usesAppBundle: boolean}"]
    end
    
    ModifyManifest -->|"updates"| context
```

Sources: [src/tasks/apply-patches.ts:9-53](src/tasks/apply-patches.ts:9-53), [src/tasks/copy-certificate-file.ts:9-18](src/tasks/copy-certificate-file.ts:9-18)

## Error Handling and Information Flow

APK-MITM implements error handling throughout the component chain, with a consistent approach to capturing, formatting, and presenting errors to users.

```mermaid
graph TD
    subgraph "Error Sources"
        ToolError["External Tool Errors"]
        UserError["User Errors (invalid inputs)"]
        ProcessError["Process Execution Errors"]
    end
    
    subgraph "Error Handling"
        CLI["CLI (cli.ts)"]
        GetErrorMessage["getErrorMessage()"]
        FormatCommandError["formatCommandError()"]
    end
    
    ToolError -->|"captured in"| CLI
    UserError -->|"captured in"| CLI
    ProcessError -->|"captured in"| CLI
    
    CLI -->|"calls"| GetErrorMessage
    GetErrorMessage -->|"for command errors"| FormatCommandError
    
    subgraph "Error Presentation"
        DisplayError["Display Formatted Error"]
        DisplayLogs["Reference to Log Files"]
        ExitProcess["Exit Process with Code 1"]
    end
    
    GetErrorMessage -->|"formatted message"| DisplayError
    CLI -->|"provides path"| DisplayLogs
    CLI -->|"calls"| ExitProcess
```

Sources: [src/cli.ts:132-150](src/cli.ts:132-150), [src/cli.ts:206-231](src/cli.ts:206-231)

## Wait Feature Interaction

The `wait` option allows users to make manual modifications to the decoded APK before it is repackaged. The following table shows how this feature interacts with other components:

| Component | Interaction with Wait Feature |
|-----------|-------------------------------|
| CLI | Parses the `--wait` flag and sets it in TaskOptions |
| PatchAPK | Adds a conditional task that pauses the process and waits for user input |
| Process Flow | Normal tasks → (If wait=true) Pause for user modifications → Encoding tasks |
| User Interface | Displays message and waits for any key press to continue |

Sources: [src/cli.ts:42-44](src/cli.ts:42-44), [src/patch-apk.ts:42-56](src/patch-apk.ts:42-56)

## Summary

APK-MITM uses a task-oriented architecture where components interact primarily through the orchestration of Listr task lists. The CLI component serves as the entry point, determining the correct task function based on the input file type. The core components communicate through a clearly defined `TaskOptions` interface, which carries the necessary configuration between them. External tools are integrated in a consistent manner, with the code built to handle both single APK files and app bundles through specialized processing paths that share common patching functionality.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This page documents the external dependencies used by APK-MITM. It covers both the Node.js package dependencies and external Java tools that are instrumental for the core functionality of APK-MITM. For information about how these tools are downloaded and managed, see [Tool Management](#5.3).

## Node.js Package Dependencies

APK-MITM relies on several Node.js packages for its functionality. These dependencies are defined in the package.json file and can be grouped by their purpose:

| Category | Dependency | Version | Purpose |
|----------|------------|---------|---------|
| **File Operations** | `@tybys/cross-zip` | 3.1.0 | Cross-platform zip file handling for app bundle extraction |
| | `globby` | 11.0.3 | Advanced file pattern matching and globbing |
| | `tempy` | 1.0.1 | Creates temporary directories and files |
| **Process Management** | `execa` | 5.0.0 | Process execution and handling |
| **User Interface** | `chalk` | 4.1.0 | Terminal text styling |
| | `listr` | 0.14.3 | Terminal task list UI with progress indicators |
| **Data Processing** | `xml-js` | 1.6.11 | XML manipulation (used for AndroidManifest.xml) |
| | `rxjs` | 7.1.0 | Reactive programming library (used with listr) |
| **Utilities** | `env-paths` | 2.2.1 | Manages platform-specific paths |
| | `escape-string-regexp` | 4.0.0 | Escapes special regex characters |
| | `follow-redirects` | 1.13.3 | HTTP client with redirect support |
| | `yargs-parser` | 20.2.7 | Command-line argument parsing |

Sources: [package.json:31-43]()

## External Java Tools

APK-MITM relies on two critical external Java tools that perform the core APK manipulation operations:

### Apktool

Apktool is a tool for reverse engineering Android APK files. In APK-MITM, it's used to:
- Decode APK files into a format that can be modified
- Re-encode modified APK files back into a valid APK format

### UberApkSigner

UberApkSigner is a tool for signing Android APK files. In APK-MITM, it's used to:
- Sign patched APK files after they've been modified and rebuilt
- Ensure the modified APK can be installed on Android devices

These tools are downloaded automatically by APK-MITM during runtime if they're not already available.

## External Tool Integration Architecture

The following diagram illustrates how the external Java tools are integrated into APK-MITM's architecture:

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +String name
        +Object version
        #String jarPath()
        #downloadIfNeeded()
    }
    
    class Apktool {
        +decode(inputPath, outputPath)
        +encode(inputPath, outputPath, useAapt2)
        -run(args, logName)
    }
    
    class UberApkSigner {
        +sign(inputPaths, options)
        -run(args)
    }
    
    class ToolDownloader {
        +download(url, destination)
        +getCachePath(toolName)
    }
    
    Tool <|-- Apktool
    Tool <|-- UberApkSigner
    Tool --> ToolDownloader : uses
    
    class PatchAPK {
        +execute(options)
    }
    
    PatchAPK --> Apktool : uses
    PatchAPK --> UberApkSigner : uses
```

Sources: [package.json:31-43]()

## Dependency Flow in APK-MITM

This diagram illustrates how the different dependencies are used throughout the APK-MITM workflow:

```mermaid
flowchart TD
    subgraph "Input/Output"
        Input["Input APK/Bundle"]
        Output["Patched APK/Bundle"]
    end

    subgraph "Core Processing"
        CLI["Command Line Interface"]
        APKPatch["APK Patching Process"]
        BundlePatch["App Bundle Patching"]
    end

    subgraph "External Tools"
        Apktool["Apktool"]
        UberSigner["UberApkSigner"]
    end

    subgraph "NodeJS Dependencies"
        FileOps["File Operations:
        - @tybys/cross-zip
        - globby
        - tempy"]
        
        ProcExec["Process Execution:
        - execa
        - follow-redirects"]
        
        UI["User Interface:
        - chalk
        - listr
        - rxjs"]
        
        XMLProc["XML Processing:
        - xml-js"]
        
        CLIUtils["CLI Utilities:
        - yargs-parser
        - env-paths"]
    end

    Input --> CLI
    CLI --> APKPatch
    CLI --> BundlePatch
    BundlePatch --> APKPatch
    
    APKPatch --> Apktool
    Apktool --> ProcExec
    APKPatch --> UberSigner
    UberSigner --> ProcExec
    
    APKPatch --> FileOps
    BundlePatch --> FileOps
    
    APKPatch --> XMLProc
    
    CLI --> CLIUtils
    CLI --> UI
    APKPatch --> UI
    
    APKPatch --> Output
    BundlePatch --> Output
```

Sources: [package.json:31-43]()

## Runtime Dependency Management

APK-MITM uses a dynamic approach to manage its external Java tool dependencies:

1. **On-demand downloads**: Java tools (Apktool and UberApkSigner) are downloaded only when needed
2. **Caching**: Downloaded tools are cached to avoid repeated downloads
3. **Version control**: Specific versions of tools are used to ensure compatibility

The diagram below shows the dependency management flow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI Interface"
    participant Cache as "Tool Cache"
    participant Downloader as "Tool Downloader"
    participant ExternalTool as "External Tool (Apktool/UberApkSigner)"

    User->>CLI: Execute APK-MITM
    CLI->>Cache: Check for cached tool
    alt Tool exists in cache
        Cache->>CLI: Return cached tool path
    else Tool not found
        CLI->>Downloader: Request tool download
        Downloader->>Downloader: Download from source
        Downloader->>Cache: Store in cache
        Cache->>CLI: Return tool path
    end
    CLI->>ExternalTool: Execute with proper arguments
    ExternalTool->>CLI: Return results
    CLI->>User: Display results
```

Sources: [package.json:31-43]()

## Role of Dependencies in APK Patching Process

The following table details how specific dependencies are used in the APK patching process:

| Phase | Primary Dependencies | External Tools | Purpose |
|-------|---------------------|---------------|---------|
| Input Processing | `yargs-parser` | - | Parse command-line arguments and options |
| APK Extraction | `@tybys/cross-zip`, `globby` | - | Extract APK bundles if necessary |
| APK Decoding | `execa` | Apktool | Convert APK to modifiable format |
| Manifest Modification | `xml-js` | - | Modify AndroidManifest.xml |
| Certificate Pinning Bypass | `globby` | - | Find and patch certificate pinning code |
| Network Security Config | `xml-js` | - | Create or modify network security config |
| Progress Reporting | `listr`, `chalk` | - | Show user-friendly progress |
| APK Rebuilding | `execa` | Apktool | Rebuild modified APK |
| APK Signing | `execa` | UberApkSigner | Sign the modified APK |

Sources: [package.json:31-43]()

## Node.js Engine Requirements

APK-MITM requires Node.js version 14 or higher as specified in the package.json file.

```
"engines": {
  "node": ">=14"
}
```

This requirement ensures compatibility with the modern JavaScript features used throughout the codebase.

Sources: [package.json:28-30]()

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/index.ts](src/index.ts)

</details>



The Core System of APK-MITM is the central orchestration layer that coordinates the various patching operations, handles task execution, and provides the main control flow for the application. This page covers the fundamental components and processes that make APK-MITM function as a coherent system for patching Android applications.

For information about specific patching operations, see [Patching Tasks](#4), and for details about the command-line interface specifically, see [Command-Line Interface](#3.1).

## Core Components

The Core System consists of several key components that work together to provide the main functionality of APK-MITM:

```mermaid
flowchart TB
    User(["User"]) -- "invokes" --> CLI["CLI (cli.ts)"]
    CLI -- "determines task" --> TaskDetermination["Task Determination"]
    TaskDetermination -- "APK file" --> PatchAPK["patchApk()"]
    TaskDetermination -- "App Bundle (.xapk/.apks)" --> AppBundlePatching["patchXapkBundle()/patchApksBundle()"]
    
    PatchAPK -- "uses" --> ApplyPatches["applyPatches()"]
    AppBundlePatching -- "extracts and uses" --> PatchAPK
    
    subgraph "Core System"
        TaskDetermination
        PatchAPK
        AppBundlePatching
        TaskOptions["TaskOptions interface"]
    end
    
    PatchAPK -- "configured via" --> TaskOptions
    AppBundlePatching -- "configured via" --> TaskOptions
    
    CLI -- "initializes" --> Tools["External Tools"]
    Tools -- "used by" --> PatchAPK
    
    subgraph "External Tools"
        Apktool["Apktool"]
        UberApkSigner["UberApkSigner"]
    end
    
    Tools --- Apktool
    Tools --- UberApkSigner
```

Sources: [src/cli.ts:8-12](), [src/cli.ts:157-204]()

### Main Components

1. **CLI Interface**: The entry point that parses command-line arguments and initiates the patching process
2. **Task Determination**: Logic that identifies the type of input file and selects the appropriate patching strategy
3. **APK Patching**: Core functionality for patching individual APK files
4. **App Bundle Handling**: Specialized processing for Android App Bundles (XAPK and APKS formats)
5. **Task Options**: Configuration structure that controls how patching is performed

Sources: [src/cli.ts:16-29](), [src/cli.ts:41-152]()

## Core System Workflow

The Core System follows a distinct workflow from initialization to completion:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI"
    participant TaskDet as "Task Determination"
    participant Tools as "External Tools"
    participant Task as "Patching Task"
    participant FS as "File System"
    
    User->>CLI: Execute with arguments
    CLI->>CLI: Parse arguments
    CLI->>TaskDet: Determine task type
    
    alt Is directory
        TaskDet-->>CLI: patchApk with skipDecode=true
    else Is .apk file
        TaskDet-->>CLI: patchApk
    else Is .xapk file
        TaskDet-->>CLI: patchXapkBundle
    else Is .apks/.zip file
        TaskDet-->>CLI: patchApksBundle
    end
    
    CLI->>FS: Create temporary directory
    CLI->>Tools: Initialize Apktool
    CLI->>Tools: Initialize UberApkSigner
    
    CLI->>Task: Create task with options
    CLI->>Task: Run task
    
    Task-->>CLI: Task completed
    
    CLI->>User: Display success message
    CLI->>FS: Clean up temporary files
```

Sources: [src/cli.ts:41-151](), [src/cli.ts:157-204]()

## Task Options Configuration

The Core System uses a standardized `TaskOptions` interface to configure the patching operations. This provides a consistent way to pass settings and dependencies to the various patching tasks.

| Option | Type | Description |
|--------|------|-------------|
| `inputPath` | string | Path to the input APK or bundle file |
| `outputPath` | string | Path where the patched file will be saved |
| `skipPatches` | boolean | Whether to skip applying the actual patches |
| `certificatePath` | string? | Optional path to a certificate file |
| `mapsApiKey` | string? | Optional Google Maps API key |
| `apktool` | Apktool | Initialized Apktool instance |
| `uberApkSigner` | UberApkSigner | Initialized UberApkSigner instance |
| `tmpDir` | string | Path to the temporary directory |
| `wait` | boolean | Whether to pause for manual modifications |
| `isAppBundle` | boolean | Whether the input is an app bundle |
| `debuggable` | boolean | Whether to make the app debuggable |
| `skipDecode` | boolean | Whether to skip the decoding step |

Sources: [src/cli.ts:16-29]()

## Task Determination Process

A key responsibility of the Core System is determining which task to run based on the input file:

```mermaid
flowchart TD
    Start["determineTask()"] --> CheckFileType["Check if input is file or directory"]
    
    CheckFileType -- "Directory" --> CheckYAML["Check for apktool.yml"]
    CheckYAML -- "Not found" --> Error["Throw UserError"]
    CheckYAML -- "Found" --> SetupDir["Setup for decoded directory:\n- skipDecode = true\n- taskFunction = patchApk"]
    
    CheckFileType -- "File" --> CheckExtension["Check file extension"]
    
    CheckExtension -- ".apk" --> SetupAPK["Setup for APK:\n- taskFunction = patchApk"]
    CheckExtension -- ".xapk" --> SetupXAPK["Setup for XAPK:\n- isAppBundle = true\n- taskFunction = patchXapkBundle"]
    CheckExtension -- ".apks/.zip" --> SetupAPKS["Setup for APKS:\n- isAppBundle = true\n- taskFunction = patchApksBundle"]
    CheckExtension -- "Other" --> ShowError["Show unsupported extension error"]
    
    SetupDir --> ReturnResult["Return task configuration"]
    SetupAPK --> ReturnResult
    SetupXAPK --> ReturnResult
    SetupAPKS --> ReturnResult
```

Sources: [src/cli.ts:157-204]()

## Error Handling

The Core System includes comprehensive error handling to provide clear feedback when issues occur during the patching process.

1. **User Errors**: Custom errors that indicate user-related issues (like invalid input)
2. **Command Errors**: Issues encountered when executing external tools like Apktool
3. **System Errors**: Other errors that might occur during processing

When an error occurs, the system:
1. Formats the error message for readability
2. Displays the location of log files
3. Exits with the appropriate status code

Sources: [src/cli.ts:132-150](), [src/cli.ts:206-231]()

## Temporary File Management

The Core System manages temporary files and directories throughout the patching process:

1. Creates a temporary directory for processing files
2. Stores log outputs in a subdirectory for troubleshooting
3. Cleans up temporary files after completion (unless `--keep-tmp-dir` is specified)

On Windows systems, the Core System includes special handling for the `EBUSY` error that can occur when attempting to delete temporary files.

Sources: [src/cli.ts:74-77](), [src/cli.ts:118-130]()

## Integration with Other Components

The Core System integrates with other major components of APK-MITM:

1. **External Tools**: Initializes and manages the Apktool and UberApkSigner tools
2. **Patching Tasks**: Executes the appropriate patching tasks based on input
3. **File System Utilities**: Manages file operations throughout the process

This integration layer ensures that all components work together seamlessly to provide the core functionality of APK-MITM.

Sources: [src/cli.ts:79-83](), [src/index.ts:1-3]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli.ts](src/cli.ts)

</details>



This page documents the command-line interface (CLI) of APK-MITM, including its command-line options, usage patterns, and internal architecture. The CLI acts as the primary entry point for users to interact with the APK-MITM tool, orchestrating the entire process of patching Android application files for HTTPS inspection.

For information about the actual APK patching process, see [APK Patching Process](#3.2). For App Bundle handling specifics, see [App Bundle Handling](#3.3).

## 1. CLI Overview

The APK-MITM CLI provides a simple interface for patching Android application files. At its core, the CLI:

1. Parses command-line arguments
2. Determines the appropriate task based on the input file
3. Sets up the environment and tools
4. Executes the patching process
5. Reports results to the user

The CLI supports various input file types including:
- APK files (`.apk`)
- App bundles (`.xapk`, `.apks`, `.zip`)
- Decoded APK directories (from prior Apktool operations)

Sources: [src/cli.ts:41-303](), [README.md:40-62]()

## 2. CLI Architecture

The CLI component orchestrates the entire patching workflow by determining the appropriate task, setting up tools, and connecting various subsystems together.

### 2.1 Component Interaction

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        main["main()"]
        parseArgs["parseArgs()"]
        determineTask["determineTask()"]
    end

    subgraph "Task Execution"
        patchApk["patchApk()"]
        patchXapkBundle["patchXapkBundle()"]
        patchApksBundle["patchApksBundle()"]
    end

    subgraph "Tools"
        apktool["Apktool"]
        uberApkSigner["UberApkSigner"]
    end

    subgraph "Error Handling"
        getErrorMessage["getErrorMessage()"]
        formatCommandError["formatCommandError()"]
    end

    main --> parseArgs
    main --> determineTask
    determineTask --> |"APK"| patchApk
    determineTask --> |"XAPK"| patchXapkBundle
    determineTask --> |"APKS/ZIP"| patchApksBundle
    
    main --> apktool
    main --> uberApkSigner
    
    patchApk --> |"result"| main
    patchXapkBundle --> |"result"| main
    patchApksBundle --> |"result"| main
    
    main --> |"error"| getErrorMessage
    getErrorMessage --> formatCommandError
```

Sources: [src/cli.ts:41-151](), [src/cli.ts:157-204]()

### 2.2 TaskOptions Interface

The `TaskOptions` interface serves as the configuration object that gets passed to the patching functions. It contains all necessary information for executing the patching tasks.

```mermaid
classDiagram
    class TaskOptions {
        inputPath: string
        outputPath: string
        skipPatches: boolean
        certificatePath?: string
        mapsApiKey?: string
        apktool: Apktool
        uberApkSigner: UberApkSigner
        tmpDir: string
        wait: boolean
        isAppBundle: boolean
        debuggable: boolean
        skipDecode: boolean
    }
    
    class Tool {
        <<abstract>>
        name: string
        version: object
    }
    
    class Apktool {
        frameworkPath: string
        customPath?: string
    }
    
    class UberApkSigner {
    }
    
    Tool <|-- Apktool
    Tool <|-- UberApkSigner
    TaskOptions --> Apktool : contains
    TaskOptions --> UberApkSigner : contains
```

Sources: [src/cli.ts:16-29]()

## 3. Command-Line Options

APK-MITM accepts a variety of command-line options to customize the patching process.

### 3.1 Basic Usage

The most basic usage of APK-MITM requires only a path to the input file:

```
apk-mitm <path-to-apk/xapk/apks/decoded-directory>
```

### 3.2 Available Options

| Option | Type | Description |
|--------|------|-------------|
| `--wait` | boolean | Pause before re-encoding to allow manual changes |
| `--tmp-dir <path>` | string | Specify directory for temporary files |
| `--keep-tmp-dir` | boolean | Don't delete the temporary directory after patching |
| `--debuggable` | boolean | Make the patched app debuggable |
| `--skip-patches` | boolean | Don't apply any patches (for troubleshooting) |
| `--apktool <path-to-jar>` | string | Use a custom version of Apktool |
| `--certificate <path-to-pem/der>` | string | Add specific certificate to network security config |
| `--maps-api-key <api-key>` | string | Add custom Google Maps API key |
| `--help` | boolean | Show help information |

Sources: [src/cli.ts:42-45](), [src/cli.ts:234-247](), [README.md:42-46]()

## 4. Task Determination Process

The CLI determines which task to execute based on the type and extension of the input file.

### 4.1 Task Selection Flow

```mermaid
flowchart TD
    Start["Input Path"] --> IsDir{"Is Directory?"}
    
    IsDir -->|"Yes"| HasApktoolYaml{"Has apktool.yml?"}
    HasApktoolYaml -->|"Yes"| PatchApkSkipDecode["patchApk with skipDecode=true"]
    HasApktoolYaml -->|"No"| UserError["Error: Not a valid decoded directory"]
    
    IsDir -->|"No"| CheckExt{"Check Extension"}
    
    CheckExt -->|".apk"| PatchApk["patchApk"]
    CheckExt -->|".xapk"| PatchXapkBundle["patchXapkBundle"]
    CheckExt -->|".apks/.zip"| PatchApksBundle["patchApksBundle"]
    CheckExt -->|"other"| UnsupportedExt["Error: Unsupported extension"]
    
    PatchApkSkipDecode --> Return["Return Task Function"]
    PatchApk --> Return
    PatchXapkBundle --> Return
    PatchApksBundle --> Return
```

Sources: [src/cli.ts:157-204]()

### 4.2 Task Execution Flow

After determining the appropriate task, the CLI executes it with the configured options:

```mermaid
flowchart TD
    Start["CLI main()"] --> DetermineTask["determineTask()"]
    DetermineTask --> SetupTools["Setup Tools (Apktool, UberApkSigner)"]
    SetupTools --> ExecuteTask["Execute Task Function"]
    ExecuteTask --> TaskComplete{"Task Completed?"}
    
    TaskComplete -->|"Success"| ShowOutput["Output Patched File Path"]
    TaskComplete -->|"Error"| HandleError["Show Error Message"]
    
    ShowOutput --> CleanupTmp{"Keep Tmp Dir?"}
    CleanupTmp -->|"No"| DeleteTmpDir["Delete Temporary Directory"]
    CleanupTmp -->|"Yes"| Exit["Exit"]
    
    DeleteTmpDir --> Exit
    HandleError --> ShowLogs["Show Logs Location"]
    ShowLogs --> CheckArm{"ARM Architecture?"}
    CheckArm -->|"Yes"| ShowArmWarning["Show ARM Warning"]
    CheckArm -->|"No"| ExitError["Exit with Error"]
    ShowArmWarning --> ExitError
```

Sources: [src/cli.ts:93-150]()

## 5. Error Handling and Outputs

The CLI provides comprehensive error reporting and output formatting to help users understand the patching process and troubleshoot issues.

### 5.1 Error Message Types

1. **User Errors**: Simple messages for user mistakes (e.g., unsupported file extension)
2. **Command Errors**: Formatted output from external tool failures
3. **System Errors**: Stack traces for unexpected errors

### 5.2 Error Message Formatting

The CLI formats error messages to improve readability:
- Replaces temporary directory paths with `<tmp_dir>`
- Highlights warning lines from Apktool output
- De-emphasizes less important information

Sources: [src/cli.ts:206-231](), [src/cli.ts:253-275](), [src/cli.ts:291-300]()

## 6. Special Cases and Warnings

### 6.1 App Bundle Detection

When the system detects an app bundle, it routes processing to the appropriate handler:
- `.xapk` files → `patchXapkBundle()`
- `.apks`/`.zip` files → `patchApksBundle()`

Sources: [src/cli.ts:180-192](), [README.md:64-66]()

### 6.2 Architecture Warnings

The system detects ARM-based devices and provides a warning about potential compatibility issues:

```
NOTE

apk-mitm doesn't officially support ARM-based devices (like Raspberry Pi's)
at the moment, so the error above might be a result of that. Please try
patching this APK on a device with a more common CPU architecture like x64
before reporting an issue.
```

Sources: [src/cli.ts:291-300]()

## 7. Implementation Details

The CLI's main functionality is implemented in the `main()` function in `cli.ts`. This function:

1. Parses command-line arguments using `yargs-parser`
2. Validates inputs and determines the appropriate task
3. Sets up the required tools (Apktool and UberApkSigner)
4. Configures and executes the task with the provided options
5. Handles the task result or any errors

The function also handles temporary directory management, error formatting, and user feedback.

Sources: [src/cli.ts:41-151]()

---

# Page: APK Patching Process

# APK Patching Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/patch-apk.ts](src/patch-apk.ts)
- [src/tasks/apply-patches.ts](src/tasks/apply-patches.ts)
- [src/tasks/copy-certificate-file.ts](src/tasks/copy-certificate-file.ts)

</details>



## Purpose and Scope

This page documents the core APK patching process in APK-MITM, which transforms a standard Android APK file into one that allows for HTTPS traffic inspection. This document covers the step-by-step workflow, how different patching tasks are orchestrated, and how the system handles various edge cases. For information about processing Android App Bundles (XAPK, APKS), see [App Bundle Handling](#3.3).

## Process Overview

The APK patching process consists of a sequential workflow that decodes, modifies, rebuilds, and signs an Android APK file. This process leverages external tools like Apktool and UberApkSigner while applying several security-focused modifications.

```mermaid
flowchart TD
    Start["APK Input"] --> Check["Check Prerequisites"]
    Check --> Decode["Decode APK with Apktool"]
    Decode --> Patches["Apply Patches"]
    
    subgraph "Applying Patches"
        Manifest["Modify Manifest"] --> Certificate["Copy Certificate\n(if provided)"]
        Certificate --> NetSec["Replace Network Security Config"]
        NetSec --> DisablePinning["Disable Certificate Pinning"]
    end
    
    Patches --> UserWait{"Wait for User\nModifications?"}
    UserWait -->|"Yes"| WaitStep["Wait for User Input"]
    UserWait -->|"No"| Encode
    WaitStep --> Encode["Encode APK with Apktool"]
    
    Encode --> AAPT2{"AAPT2\nSuccessful?"}
    AAPT2 -->|"Yes"| Sign
    AAPT2 -->|"No"| AAPT["Fallback to AAPT"]
    AAPT --> Sign["Sign APK with UberApkSigner"]
    
    Sign --> Output["Patched APK Output"]
```

Sources: [src/patch-apk.ts:12-94](), [src/tasks/apply-patches.ts:9-53]()

## Task Architecture

The APK patching process is implemented as a series of Listr tasks that run sequentially. Each task is responsible for a specific part of the patching process and can be conditionally skipped based on user options.

```mermaid
classDiagram
    class TaskOptions {
        String inputPath
        String outputPath
        Boolean skipDecode
        Boolean skipPatches
        Boolean debuggable
        String certificatePath
        String mapsApiKey
        Apktool apktool
        UberApkSigner uberApkSigner
        String tmpDir
        Boolean wait
        Boolean isAppBundle
    }
    
    class PatchAPK {
        <<function>>
        patchApk(options: TaskOptions)
    }
    
    class ListrTask {
        String title
        Function task()
        Boolean skip()
        Boolean enabled()
    }
    
    class ApplyPatches {
        <<function>>
        applyPatches(decodeDir, options)
    }
    
    PatchAPK -- TaskOptions : uses
    PatchAPK -- ListrTask : returns list of
    ApplyPatches -- ListrTask : returns list of
    
    note for TaskOptions "Configuration passed\nfrom CLI to patching process"
    note for ListrTask "Tasks are executed sequentially\nwith progress display"
```

Sources: [src/patch-apk.ts:12-94](), [src/tasks/apply-patches.ts:9-53]()

## Detailed Process Steps

### 1. Checking Prerequisites

Before patching begins, the system verifies that all required external tools and dependencies are available. This task ensures that the patching process can proceed without interruptions.

### 2. Decoding the APK

The system uses Apktool to decode the APK file into a directory structure that can be modified. This step is skippable with the `skipDecode` option, which is useful when working with already decoded APKs.

```
Input APK → Apktool decode → Decoded directory structure
```

The decoded directory is placed in a temporary location specified by `options.tmpDir` unless `skipDecode` is enabled, in which case `options.inputPath` is used directly.

Sources: [src/patch-apk.ts:27-31]()

### 3. Applying Patches

This step orchestrates the core modifications to the APK, which are executed as a series of sub-tasks:

#### 3.1 Modifying the Android Manifest

The AndroidManifest.xml file is modified to:
- Set the `debuggable` flag if requested
- Incorporate a Network Security Configuration reference
- Apply any Google Maps API key if specified

#### 3.2 Copying Certificate File (Conditional)

If a certificate path is provided via the `--certificate` flag, the certificate file is copied to the APK's resources directory for later reference in the Network Security Configuration.

```mermaid
graph LR
    CertFile["External Certificate File"] --> CopyOperation["Copy Operation"]
    CopyOperation --> RawDir["res/raw/ directory in APK"]
```

Sources: [src/tasks/copy-certificate-file.ts:9-18]()

#### 3.3 Replacing Network Security Configuration

A new Network Security Configuration (NSC) file is created at `res/xml/nsc_mitm.xml`. This configuration:
- Allows user-added certificates to be trusted
- References the custom certificate if one was provided
- Enables clear text traffic if needed

#### 3.4 Disabling Certificate Pinning

The system modifies the Smali code of the application to bypass various certificate pinning mechanisms commonly used in Android apps. This involves:
- Patching OkHttp CertificatePinner implementations
- Modifying TrustManager implementations
- Disabling various SSL/TLS verification mechanisms

Sources: [src/tasks/apply-patches.ts:9-53]()

### 4. User Modification Wait (Optional)

If the `wait` option is enabled, the process pauses after applying patches but before rebuilding the APK. This allows users to make additional manual modifications to the decoded APK files.

The system prompts the user to press any key to continue once they've finished their modifications.

Sources: [src/patch-apk.ts:42-56]()

### 5. Encoding the Patched APK

The decoded and modified APK directory is rebuilt into a new APK file using Apktool. The system attempts to use AAPT2 first for better performance and compatibility:

```mermaid
graph TD
    DecodedDir["Decoded Directory"] --> AAPT2["Encode with AAPT2"]
    AAPT2 -->|"Success"| TempAPK["Temporary APK"]
    AAPT2 -->|"Failure"| AAPT["Fallback: Encode with AAPT"]
    AAPT --> TempAPK
```

The encoded APK is temporarily stored at `options.tmpDir/tmp.apk`.

Sources: [src/patch-apk.ts:57-81]()

### 6. Signing the Patched APK

The final step is signing the patched APK using UberApkSigner. This process:
1. Signs the temporary APK
2. Optimizes it using zipalign
3. Copies the signed APK to the specified output path

Sources: [src/patch-apk.ts:82-92]()

## Data Flow During Patching

The following diagram illustrates how data and files flow through the patching process:

```mermaid
graph TD
    InputAPK["Input APK File"] --> DecodedDir["Decoded Directory Structure"]
    
    subgraph "File Modifications"
        DecodedDir --> AndroidManifest["AndroidManifest.xml"]
        DecodedDir --> SmaliFiles["Smali Code Files"]
        DecodedDir --> Resources["Resource Files"]
        
        Certificate["Certificate File\n(optional)"] --> |"Copy to"| Resources
        
        AndroidManifest --> |"Add network_security_config"| ModifiedManifest["Modified AndroidManifest.xml"]
        Resources --> |"Add"| NSCFile["network_security_config.xml"]
        SmaliFiles --> |"Patch certificate pinning"| ModifiedSmali["Modified Smali Files"]
    end
    
    ModifiedManifest --> RebuiltAPK["Rebuilt APK"]
    NSCFile --> RebuiltAPK
    ModifiedSmali --> RebuiltAPK
    Resources --> RebuiltAPK
    
    RebuiltAPK --> SignedAPK["Signed APK File"]
    SignedAPK --> OutputAPK["Output APK File"]
```

Sources: [src/patch-apk.ts:12-94](), [src/tasks/apply-patches.ts:9-53]()

## Task Execution and Error Handling

The entire patching process uses the Listr library to manage task execution, providing a clean, interactive command-line experience with proper progress indication.

For the encoding step, the system implements specific error handling:
1. First attempts encoding with AAPT2 (newer, faster)
2. If AAPT2 fails, falls back to AAPT (more compatible with older APKs)
3. Provides visual feedback of the fallback process 

```
Task: Encoding patched APK file
  ✔ Encoding using AAPT2
  ↓ Encoding using AAPT [fallback]
```

Sources: [src/patch-apk.ts:57-81]()

## Key Configuration Options

The following table summarizes the key configuration options that control the APK patching process:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `inputPath` | String | - | Path to the input APK file |
| `outputPath` | String | - | Path where the patched APK will be saved |
| `skipDecode` | Boolean | false | Skip the decoding step (use when inputPath points to an already decoded APK) |
| `skipPatches` | Boolean | false | Skip the patching steps (use when only rebuilding an APK) |
| `debuggable` | Boolean | false | Make the application debuggable |
| `certificatePath` | String | undefined | Path to a custom certificate to include in the APK |
| `mapsApiKey` | String | undefined | Google Maps API key to add to the manifest |
| `wait` | Boolean | false | Pause after patching for manual modifications |
| `tmpDir` | String | - | Directory to use for temporary files |

Sources: [src/patch-apk.ts:12-94]()

## Integration with External Tools

The APK patching process integrates with two primary external tools:

1. **Apktool**: Used for decoding and encoding APK files
2. **UberApkSigner**: Used for signing the patched APK

These tools are managed through wrapper classes that abstract their functionality and handle their execution. For more details on how these tools are integrated, see [Apktool Integration](#5.1) and [UberApkSigner Integration](#5.2).

Sources: [src/patch-apk.ts:12-94]()

---

# Page: App Bundle Handling

# App Bundle Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/patch-app-bundle.ts](src/patch-app-bundle.ts)

</details>



This page details the APK-MITM system component that processes and patches Android App Bundles (AABs) to enable HTTPS traffic inspection. Unlike traditional APK files, app bundles require additional extraction, processing, and repacking steps. For information about patching single APK files, see [APK Patching Process](#3.2).

## Purpose and Scope

APK-MITM supports patching applications distributed using Android App Bundles, providing the same certificate pinning bypass and security configuration modifications as with standard APK files. This page covers:

- The different app bundle formats supported by APK-MITM
- The complete workflow for extracting, patching, and repacking app bundles
- How base APKs are identified within bundles
- The process for signing and repackaging patched bundles

Sources: [README.md:64-68](), [src/patch-app-bundle.ts:1-9]()

## Supported Bundle Types

APK-MITM supports two types of app bundle formats:

| Format | File Extension | Source | Function |
|--------|----------------|--------|----------|
| XAPK   | *.xapk         | APKPure or similar sources | `patchXapkBundle` |
| APKS   | *.apks         | Exported via SAI (Split APKs Installer) | `patchApksBundle` |

Both formats are archives containing multiple APK files, with the main difference being their structure and metadata format.

Sources: [README.md:66-68](), [src/patch-app-bundle.ts:14-20]()

## App Bundle Patching Workflow

App bundle patching follows a structured process that extends the standard APK patching workflow.

### App Bundle Processing Flowchart

```mermaid
flowchart TD
    Start["User Provides App Bundle (.xapk/.apks)"] --> DetectType["Determine Bundle Type"]
    DetectType --> |"XAPK"| ExtractXAPK["Extract Bundle Contents"]
    DetectType --> |"APKS"| ExtractAPKS["Extract Bundle Contents"]
    
    ExtractXAPK --> ReadManifest["Read manifest.json"]
    ReadManifest --> FindBaseXAPK["Identify Base APK from Manifest"]
    
    ExtractAPKS --> FindBaseAPKS["Locate base.apk"]
    
    FindBaseXAPK --> PatchBase["Patch Base APK"]
    FindBaseAPKS --> PatchBase
    
    PatchBase --> SignAllAPKs["Sign All APKs in Bundle"]
    SignAllAPKs --> Repackage["Repackage into Bundle"]
    Repackage --> End["Output Patched Bundle"]
```

Sources: [src/patch-app-bundle.ts:22-81]()

## Bundle Handling Implementation

The app bundle patching process is implemented with two public functions that provide specialized handling for each bundle type, while sharing the core patching logic.

### Bundle Handling Components

```mermaid
classDiagram
    class "patchXapkBundle()" {
        +Handle XAPK files from APKPure
        +Call patchAppBundle with isXapk=true
    }
    
    class "patchApksBundle()" {
        +Handle APKS files from SAI
        +Call patchAppBundle with isXapk=false
    }
    
    class "patchAppBundle()" {
        -Internal function
        +Extract bundle
        +Find base APK
        +Patch base APK
        +Sign all APKs
        +Repackage bundle
    }
    
    class "patchApk()" {
        +Decode APK
        +Apply patches
        +Encode APK
    }
    
    patchXapkBundle --> patchAppBundle : uses
    patchApksBundle --> patchAppBundle : uses
    patchAppBundle --> patchApk : calls for base APK
```

Sources: [src/patch-app-bundle.ts:14-81]()

## Extraction and Base APK Identification

The first step in the app bundle patching process is extracting the bundle and identifying the base APK that needs to be patched.

### Bundle Extraction

APK-MITM uses the `@tybys/cross-zip` library to extract the bundle contents to a temporary directory. For Unix-based systems, it also ensures proper read/write permissions on the extracted files by running the `chmod -R u+rw` command.

```mermaid
flowchart LR
    Input["Input Bundle"] --> Extract["unzip()"]
    Extract --> TempDir["Temporary Directory"]
    
    subgraph "Unix Systems Only"
        TempDir --> SetPermissions["chmod -R u+rw"]
        SetPermissions --> ReadableFiles["Files with Read/Write Permissions"]
    end
```

Sources: [src/patch-app-bundle.ts:28-38]()

### Base APK Identification

The process for identifying the base APK differs depending on the bundle type:

- **APKS bundles**: The base APK is assumed to be named `base.apk` located in the root of the extracted directory.
- **XAPK bundles**: The base APK is identified by parsing the `manifest.json` file which contains metadata about the bundle.

For XAPK bundles, the `getXapkBaseName` function determines the base APK path through one of two methods:
1. If the manifest contains a `split_apks` array, it finds the APK with `id === 'base'`
2. Otherwise, it uses `${manifest.package_name}.apk` as the base APK filename

Sources: [src/patch-app-bundle.ts:39-54](), [src/patch-app-bundle.ts:83-89]()

## Patching Process

After identifying the base APK, APK-MITM patches it using the same `patchApk` function used for standalone APKs. This process includes:

1. Decoding the APK using Apktool
2. Modifying the AndroidManifest.xml
3. Creating or replacing the network security configuration
4. Disabling certificate pinning
5. Encoding the modified APK

This reuse of the standard APK patching logic ensures consistency across both standalone APKs and app bundles.

```mermaid
flowchart TD
    BaseAPK["Base APK from Bundle"] --> PatchAPK["patchApk() Function"]
    
    subgraph "Standard APK Patching Process"
        PatchAPK --> Decode["Decode with Apktool"]
        Decode --> ModifyManifest["Modify AndroidManifest.xml"]
        ModifyManifest --> CreateNetSec["Create Network Security Config"]
        CreateNetSec --> DisablePinning["Disable Certificate Pinning"]
        DisablePinning --> Encode["Encode with Apktool"]
    end
    
    Encode --> PatchedBaseAPK["Patched Base APK"]
```

Sources: [src/patch-app-bundle.ts:55-64]()

## Signing and Repackaging

After patching the base APK, all APKs in the bundle (including the patched base APK) need to be signed and repackaged.

### APK Signing

APK-MITM uses UberApkSigner to sign all APKs found within the bundle. It first identifies all APK files using a glob pattern (`**/*.apk`), then signs them with the zipalign option set to false (as alignment is typically handled during the initial build process).

```mermaid
flowchart TD
    BundleDir["Bundle Directory"] --> FindAPKs["Find All APKs (globby)"]
    FindAPKs --> APKList["List of APK Files"]
    APKList --> UberSigner["UberApkSigner.sign()"]
    UberSigner --> SignedAPKs["Signed APKs"]
```

Sources: [src/patch-app-bundle.ts:65-75]()

### Bundle Repackaging

The final step is to repackage the signed APKs back into a bundle. This is done using the `zip` function from the `@tybys/cross-zip` library, which compresses the contents of the bundle directory into the output path specified by the user.

```mermaid
flowchart LR
    BundleDir["Bundle Directory with Signed APKs"] --> Zip["zip()"]
    Zip --> OutputPath["Output Bundle (.xapk/.apks)"]
```

Sources: [src/patch-app-bundle.ts:76-79]()

## Complete Bundle Processing Sequence

The entire app bundle patching process is organized as a sequence of tasks using the Listr library, which provides a clean interface for running and displaying the progress of asynchronous tasks.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "APK-MITM CLI"
    participant Bundle as "Bundle Handler"
    participant Extractor as "Bundle Extractor"
    participant Parser as "Manifest Parser (XAPK only)"
    participant APKPatcher as "APK Patcher"
    participant Signer as "UberApkSigner"
    participant Packer as "Bundle Packer"
    
    User->>CLI: Provide bundle path (.xapk/.apks)
    CLI->>Bundle: Call patchXapkBundle/patchApksBundle
    Bundle->>Extractor: Extract bundle to temp directory
    Extractor-->>Bundle: Bundle extracted
    
    alt XAPK Bundle
        Bundle->>Parser: Read manifest.json
        Parser->>Parser: Identify base APK path
        Parser-->>Bundle: Return base APK path
    else APKS Bundle
        Bundle->>Bundle: Use default "base.apk"
    end
    
    Bundle->>APKPatcher: Patch base APK
    APKPatcher-->>Bundle: Return patched base APK
    
    Bundle->>Signer: Sign all APKs in bundle
    Signer-->>Bundle: All APKs signed
    
    Bundle->>Packer: Repackage signed APKs
    Packer-->>Bundle: Bundle repackaged
    Bundle-->>CLI: Return patched bundle path
    CLI-->>User: Display success message and path
```

Sources: [src/patch-app-bundle.ts:28-81]()

## Requirements and Considerations

When working with app bundles, be aware of the following requirements and considerations:

1. **Platform Requirements**: On Linux, both `zip` and `unzip` command-line utilities must be installed
2. **File Permissions**: The system ensures proper read/write permissions on Unix-based systems
3. **Bundle Structure Assumptions**: 
   - For APKS bundles, the base APK is assumed to be named "base.apk"
   - For XAPK bundles, the system relies on a valid manifest.json structure

Sources: [README.md:66-68](), [src/patch-app-bundle.ts:34-38]()

## Related Components

The app bundle handling functionality relies on several other components of the APK-MITM system:

1. The core APK patching process (see [APK Patching Process](#3.2))
2. External tool integration for Apktool and UberApkSigner (see [External Tool Integration](#5))
3. File system utilities for handling temporary directories and file operations

Sources: [src/patch-app-bundle.ts:1-13]()

---

# Page: Patching Tasks

# Patching Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tasks/apply-patches.ts](src/tasks/apply-patches.ts)
- [src/tasks/copy-certificate-file.ts](src/tasks/copy-certificate-file.ts)

</details>



## Purpose and Overview

The Patching Tasks system is responsible for modifying Android APK files to enable HTTPS traffic inspection. This page describes the core patching operations that transform a standard APK into one that allows intercepting encrypted HTTPS communications. For information on how these tasks are integrated into the overall APK patching process, see [APK Patching Process](#3.2).

The patching tasks modify various components of an Android application to:
- Configure the app to trust user-supplied certificates
- Disable built-in certificate verification mechanisms
- Ensure proper system configuration for traffic interception

Sources: [src/tasks/apply-patches.ts:1-53]()

## Patching Task Organization

The patching process is organized as a series of discrete tasks that are executed sequentially on a decompiled APK. These tasks are orchestrated by the central `applyPatches` function.

```mermaid
flowchart TD
    subgraph "applyPatches function"
        APFunc["applyPatches()"]
        APFunc --> ModifyManifest["Modify AndroidManifest.xml"]
        APFunc --> CopyCert["Copy Certificate File"]
        APFunc --> CreateNetSec["Create Network Security Config"]
        APFunc --> DisablePinning["Disable Certificate Pinning"]
    end
    
    ModifyManifest --> |"sets"| UsesAppBundle["context.usesAppBundle"]
    CopyCert --> |"conditional on"| CertificatePath["certificatePath parameter"]
    
    subgraph "Parameters"
        decodeDir["decodeDir: path to decoded APK"]
        debuggable["debuggable: enable debug mode"]
        certificatePath["certificatePath: custom certificate"]
        mapsApiKey["mapsApiKey: Google Maps API key"]
    end
    
    decodeDir --> APFunc
    debuggable --> APFunc
    certificatePath --> APFunc
    mapsApiKey --> APFunc
```

The `applyPatches` function creates a series of Listr tasks that represent each patching operation. It accepts the path to the decoded APK directory and configuration options that modify its behavior:

- `debuggable`: Flag to enable debug mode in the patched APK
- `certificatePath`: Optional path to a custom certificate to be included in the app
- `mapsApiKey`: Optional Google Maps API key to inject

Sources: [src/tasks/apply-patches.ts:9-53]()

## Core Patching Tasks

The patching process consists of four main tasks, each responsible for a specific modification to the APK:

### 1. Manifest Modification

This task modifies the `AndroidManifest.xml` file to:
- Set the `android:networkSecurityConfig` attribute to point to the custom network security configuration
- Optionally set the `android:debuggable` flag
- Optionally inject a Google Maps API key if provided
- Store whether the app uses app bundles in the context for later tasks

```mermaid
flowchart LR
    subgraph "Manifest Modification"
        direction TB
        MM["modifyManifest()"]
        MM --> ReadManifest["Read AndroidManifest.xml"]
        ReadManifest --> ParseXML["Parse XML"]
        ParseXML --> AddNetSecConfig["Add networkSecurityConfig attribute"]
        AddNetSecConfig --> SetDebuggable["Set debuggable flag (if enabled)"]
        SetDebuggable --> InjectMapsKey["Inject Maps API key (if provided)"]
        InjectMapsKey --> DetectAppBundle["Detect App Bundle usage"]
        DetectAppBundle --> WriteManifest["Write modified manifest"]
    end
```

This task runs first because it establishes the foundation for the security configuration that other tasks will build upon.

Sources: [src/tasks/apply-patches.ts:22-33]()

### 2. Certificate File Integration

If a certificate path is provided, this task copies the certificate file to the correct location within the APK structure:

```mermaid
flowchart LR
    subgraph "Certificate File Integration"
        direction TB
        CF["copyCertificateFile()"]
        CF --> CreateRawDir["Create res/raw directory"]
        CreateRawDir --> CopyFile["Copy certificate to res/raw/"]
    end
    
    CertPath["Certificate File Path"] --> CF
    DecodeDir["Decoded APK Directory"] --> CF
```

The certificate file is placed in the `res/raw/` directory of the APK, where it can be referenced by the Network Security Configuration. This task is skipped if no certificate path is provided.

Sources: [src/tasks/apply-patches.ts:34-39](), [src/tasks/copy-certificate-file.ts:1-18]()

### 3. Network Security Configuration

This task creates or replaces the app's Network Security Configuration file:

```mermaid
flowchart LR
    subgraph "Network Security Configuration"
        direction TB
        NSC["createNetworkSecurityConfig()"]
        NSC --> CreateXmlFile["Create nsc_mitm.xml file"]
        CreateXmlFile --> ConfigureTrustAnchors["Configure trust anchors"]
        ConfigureTrustAnchors --> EnableClearText["Enable cleartext traffic"]
        EnableClearText --> AllowUserCerts["Allow user certificates"]
        AllowUserCerts --> IncludeCert["Include custom certificate (if provided)"]
    end
```

The Network Security Configuration is an XML file that configures the app's network security policy. The patched configuration:
- Allows user-installed certificates to be trusted
- Enables cleartext (HTTP) traffic if necessary
- References the custom certificate if one was provided

This file is created at `res/xml/nsc_mitm.xml` and is referenced by the modified AndroidManifest.xml from the first task.

Sources: [src/tasks/apply-patches.ts:40-47]()

### 4. Certificate Pinning Bypass

This task disables certificate pinning mechanisms in the app's code:

```mermaid
flowchart TB
    subgraph "Certificate Pinning Bypass"
        direction TB
        DP["disableCertificatePinning()"]
        DP --> FindSmaliFiles["Find Smali Files"]
        FindSmaliFiles --> ProcessFiles["Process Files"]
        
        ProcessFiles --> IdentifyPinning["Identify Pinning Mechanisms"]
        IdentifyPinning --> PatchOkHttp["Patch OkHttp CertificatePinner"]
        IdentifyPinning --> PatchTrustManager["Patch X509TrustManager"]
        IdentifyPinning --> PatchSocketFactory["Patch SSLSocketFactory"]
        IdentifyPinning --> PatchCustomImpl["Patch Custom Implementations"]
        
        PatchOkHttp --> ModifySmali["Modify Smali Code"]
        PatchTrustManager --> ModifySmali
        PatchSocketFactory --> ModifySmali
        PatchCustomImpl --> ModifySmali
    end
```

Certificate pinning is a security technique used by apps to prevent MITM attacks by hardcoding trusted certificate information. This task scans the app's decompiled code (in Smali format) and applies various patches to disable these pinning mechanisms, including:

- Patching OkHttp's `CertificatePinner` class
- Modifying implementations of `X509TrustManager`
- Patching custom SSL socket factories
- Disabling other common certificate validation mechanisms

This is the most complex patching task as it needs to handle various pinning implementations across different libraries and custom code.

Sources: [src/tasks/apply-patches.ts:48-51]()

## Patching Task Dependencies and Flow

The patching tasks have dependencies and must be executed in a specific order to work correctly.

```mermaid
graph TD
    subgraph "Patching Task Flow"
        A["1. Modify Manifest"] -->|"Configures app to use"| B["3. Network Security Config"]
        C["2. Copy Certificate"] -->|"Makes certificate available to"| B
        B -->|"Allows trust of non-system CA"| D["4. Disable Certificate Pinning"]
    end
    
    subgraph "Input Files"
        AM["AndroidManifest.xml"]
        CERT["User Certificate (optional)"]
    end
    
    subgraph "Output Files"
        NSC["res/xml/nsc_mitm.xml"]
        RAWCERT["res/raw/<certificate>"]
        MODSMALI["Modified Smali Files"]
        MODAM["Modified AndroidManifest.xml"]
    end
    
    AM --> A
    A --> MODAM
    CERT --> C
    C --> RAWCERT
    B --> NSC
    D --> MODSMALI
```

The tasks execute in this order because:

1. **Manifest Modification** must happen first to configure the app to use the custom network security configuration and set other app-wide properties

2. **Certificate File Integration** copies the certificate file (if provided) to the location where it can be referenced by the network security configuration

3. **Network Security Configuration** creates the security policy that enables the app to trust user certificates and the custom certificate

4. **Certificate Pinning Bypass** modifies code that would otherwise bypass the network security configuration settings by implementing certificate pinning at the code level

This ordering ensures that all mechanisms that might prevent HTTPS inspection are properly disabled.

Sources: [src/tasks/apply-patches.ts:21-52]()

## Technical Implementation

The patching tasks are implemented using the Listr task library, which provides a structured way to:
- Execute tasks sequentially
- Display progress and status
- Handle errors and task dependencies

Each task is defined with a title for user feedback and a task function that performs the actual patching operation:

| Task | Title | Function | Conditional |
|------|-------|----------|-------------|
| 1 | Modifying app manifest | `modifyManifest()` | Always runs |
| 2 | Copying certificate file | `copyCertificateFile()` | Only if `certificatePath` is provided |
| 3 | Replacing network security config | `createNetworkSecurityConfig()` | Always runs |
| 4 | Disabling certificate pinning | `disableCertificatePinning()` | Always runs |

The `applyPatches` function returns the configured Listr task list, which is then executed by the caller, typically as part of a larger APK patching process.

Sources: [src/tasks/apply-patches.ts:21-52]()

## Patching Task Context Sharing

The patching tasks can share information through a context object. For example, the manifest modification task sets a `usesAppBundle` flag in the context that can be used by subsequent tasks or the calling process:

```mermaid
sequenceDiagram
    participant Caller as "Calling Process"
    participant AP as "applyPatches()"
    participant MM as "modifyManifest()"
    participant CF as "copyCertificateFile()"
    participant NSC as "createNetworkSecurityConfig()"
    participant DP as "disableCertificatePinning()"
    
    Caller->>AP: Execute with options
    AP->>MM: Execute
    MM-->>AP: Set context.usesAppBundle
    
    AP->>CF: Execute if certificatePath provided
    AP->>NSC: Execute
    AP->>DP: Execute
    
    AP-->>Caller: Return with updated context
```

This context sharing allows tasks to influence the behavior of subsequent tasks or provide information back to the calling process.

Sources: [src/tasks/apply-patches.ts:24-32]()

## Related Pages

For more detailed information about each individual patching task, refer to these specific pages:

- [Certificate Pinning Bypass](#4.1)
- [Manifest Modification](#4.2)
- [Network Security Configuration](#4.3)
- [Certificate File Integration](#4.4)

For information on how these tasks are integrated into the overall APK patching process, see [APK Patching Process](#3.2).

---

# Page: Certificate Pinning Bypass

# Certificate Pinning Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tasks/disable-certificate-pinning.ts](src/tasks/disable-certificate-pinning.ts)
- [src/tasks/smali/parse-head.ts](src/tasks/smali/parse-head.ts)
- [src/tasks/smali/patches.ts](src/tasks/smali/patches.ts)
- [src/tasks/smali/process-file.ts](src/tasks/smali/process-file.ts)
- [src/tasks/smali/types.ts](src/tasks/smali/types.ts)
- [src/utils/build-glob.ts](src/utils/build-glob.ts)

</details>



## Purpose and Scope

This page documents the certificate pinning bypass system in APK-MITM, which is a critical component that enables the tool to intercept HTTPS traffic from patched Android applications. The system works by identifying and modifying code patterns in decompiled APK files that implement certificate validation and pinning.

For information about how network security configurations are modified, see [Network Security Configuration](#4.3). For details on integrating custom certificates, see [Certificate File Integration](#4.4).

## Certificate Pinning Overview

Certificate pinning is a security mechanism implemented by mobile applications to restrict HTTPS connections to a specific set of trusted certificates, preventing man-in-the-middle attacks. For APK-MITM to function, this security mechanism must be bypassed in the target application.

```mermaid
flowchart LR
    subgraph "Normal Certificate Validation"
        App["Android App"] -->|"HTTPS Request"| Server["Server"]
        Server -->|"Presents Certificate"| App
        App -->|"Validates against\npinned certificates"| CertCheck["Certificate Check"]
        CertCheck -->|"Valid"| SecureConn["Secure Connection"]
        CertCheck -->|"Invalid"| ConnFail["Connection Failed"]
    end

    subgraph "With Certificate Pinning Bypass"
        AppPatched["Patched App"] -->|"HTTPS Request"| ServerProxy["Proxy"]
        ServerProxy -->|"Presents Proxy Certificate"| AppPatched
        AppPatched -->|"Validation always\nreturns success"| BypassCheck["Bypassed Check"]
        BypassCheck -->|"Always Valid"| InterceptedConn["Intercepted Connection"]
        ServerProxy -->|"Forwards Request"| ActualServer["Actual Server"]
    end
```

Sources: [src/tasks/smali/patches.ts:1-97]()

## Bypass System Architecture

The certificate pinning bypass system in APK-MITM uses a pattern-matching and code replacement approach to neutralize different certificate validation implementations.

```mermaid
classDiagram
    class "disableCertificatePinning" {
        +Execute(directoryPath, task)
    }
    
    class "processSmaliFile" {
        +Process(filePath, log)
        -createMethodPattern(signature)
        -selectorMatchesClass(patch, smaliHead)
    }
    
    class "parseSmaliHead" {
        +Parse(contents)
    }
    
    class "smaliPatches" {
        +Array~SmaliPatch~
    }
    
    class "SmaliPatch" {
        +selector: SmaliPatchSelector
        +methods: SmaliMethodPatch[]
    }
    
    class "SmaliPatchSelector" {
        +type: "interface" | "class"
        +name: string
    }
    
    class "SmaliMethodPatch" {
        +name: string
        +signature: string
        +replacementLines: string[]
    }
    
    "disableCertificatePinning" --> "processSmaliFile" : uses
    "processSmaliFile" --> "parseSmaliHead" : uses
    "processSmaliFile" --> "smaliPatches" : applies
    "smaliPatches" *-- "SmaliPatch"
    "SmaliPatch" *-- "SmaliPatchSelector"
    "SmaliPatch" *-- "SmaliMethodPatch"
```

Sources: 
- [src/tasks/disable-certificate-pinning.ts:1-29]()
- [src/tasks/smali/process-file.ts:1-110]()
- [src/tasks/smali/parse-head.ts:1-34]()
- [src/tasks/smali/types.ts:1-39]()

## Processing Flow

The certificate pinning bypass process follows a systematic approach to identify and modify security-related code in the decompiled APK:

```mermaid
flowchart TD
    Start["disableCertificatePinning()"] --> ScanFiles["Scan for all .smali files"]
    ScanFiles --> ProcessLoop["For each Smali file"]
    
    ProcessLoop --> ReadFile["Read file content"]
    ReadFile --> ParseHead["Parse Smali header\n(parseSmaliHead)"]
    ParseHead --> CheckInterface{"Is interface?"}
    
    CheckInterface -->|"Yes"| Skip["Skip file"]
    Skip --> NextFile["Next file"]
    NextFile --> ProcessLoop
    
    CheckInterface -->|"No"| FindPatches["Find applicable patches\nbased on class name\nor implemented interfaces"]
    
    FindPatches --> HasPatches{"Has applicable\npatches?"}
    HasPatches -->|"No"| Skip
    
    HasPatches -->|"Yes"| ApplyPatches["Apply method patches"]
    ApplyPatches --> WriteFile["Write modified file"]
    WriteFile --> SetFound["Mark pinning as found"]
    SetFound --> NextFile
    
    ProcessLoop --> CheckFound{"Pinning found?"}
    CheckFound -->|"No"| SkipTask["Skip task:\nNo certificate pinning found"]
    CheckFound -->|"Yes"| End["End"]
```

Sources: 
- [src/tasks/disable-certificate-pinning.ts:8-28]()
- [src/tasks/smali/process-file.ts:14-79]()

## Smali File Processing

The system processes Smali files (decompiled Dalvik bytecode) by:

1. Identifying class information from the Smali header
2. Matching the class against known certificate pinning implementations
3. Replacing the implementation of security-critical methods

### Header Parsing

The `parseSmaliHead` function extracts essential class information using regular expressions:

```mermaid
flowchart LR
    SmaliFile["Smali File"] --> Extract["Extract using RegExp"]
    Extract --> ClassInfo["Class Information"]
    
    subgraph "Class Information (SmaliHead)"
        Name["Class name"]
        Interfaces["Implemented interfaces"]
        IsInterface["Whether it's an interface"]
    end
    
    ClassInfo --> Name
    ClassInfo --> Interfaces
    ClassInfo --> IsInterface
```

Sources: [src/tasks/smali/parse-head.ts:1-33]()

### Method Patching

When a target class is identified, the system replaces security-critical methods with versions that bypass validation:

```mermaid
flowchart LR
    TargetMethod["Target Method"] --> PatternMatch["Match method signature"]
    PatternMatch --> ExtractBody["Extract method body"]
    ExtractBody --> ReplaceBody["Replace with bypass implementation"]
    ReplaceBody --> CommentOriginal["Comment out original code"]
    CommentOriginal --> AddMetadata["Add metadata comments"]
```

Sources: [src/tasks/smali/process-file.ts:36-66]()

## Patch Types

APK-MITM implements two main types of patches based on how target classes are selected:

### Class-Based Patches

These patches target specific class implementations by their fully qualified name:

| Target Class | Description |
|--------------|-------------|
| `com/squareup/okhttp/CertificatePinner` | OkHttp 2.5's certificate pinning implementation |
| `okhttp3/CertificatePinner` | OkHttp 3.x and 4.2's certificate pinning implementations |

### Interface-Based Patches

These patches target any class that implements specific security interfaces:

| Target Interface | Description |
|------------------|-------------|
| `javax/net/ssl/X509TrustManager` | Certificate validation interface |
| `javax/net/ssl/HostnameVerifier` | Hostname verification interface |

Sources: [src/tasks/smali/patches.ts:3-97]()

## Patch Implementations

The system implements several hardcoded patches for different certificate validation mechanisms:

### Trust Manager Bypasses

For classes implementing `X509TrustManager`, the following methods are patched:

```
checkClientTrusted([Ljava/security/cert/X509Certificate;Ljava/lang/String;)V
checkServerTrusted([Ljava/security/cert/X509Certificate;Ljava/lang/String;)V
getAcceptedIssuers()[Ljava/security/cert/X509Certificate;
```

These are replaced with implementations that return void or empty certificate arrays, effectively bypassing certificate validation.

### Hostname Verification Bypasses

For classes implementing `HostnameVerifier`, the `verify` method is patched to always return true:

```
verify(Ljava/lang/String;Ljavax/net/ssl/SSLSession;)Z
```

### OkHttp Certificate Pinner Bypasses

For OkHttp's `CertificatePinner` classes (both version 2.x and 3.x+), the `check` methods are patched to return immediately:

```
check(Ljava/lang/String;Ljava/util/List;)V
check$okhttp(Ljava/lang/String;Lkotlin/jvm/functions/Function0;)V
```

Sources: 
- [src/tasks/smali/patches.ts:20-95]()
- [src/tasks/smali/process-file.ts:82-91]()

## Integration with APK Patching Process

The certificate pinning bypass system is one component in the overall APK patching process:

```mermaid
flowchart TD
    DecodeAPK["Decode APK\n(Apktool)"] --> Patching["Apply Patches"]
    
    subgraph "Patching Process"
        Patching --> ModifyManifest["Modify\nAndroidManifest.xml"]
        Patching --> CreateNetSecConfig["Create Network\nSecurity Config"]
        Patching --> DisableCertPinning["Disable Certificate\nPinning"]
        Patching --> AddCertificate["Add Certificate\nFile (optional)"]
    end
    
    DisableCertPinning --> Glob["Find Smali files\n(Globby)"]
    Glob --> ProcessFiles["Process Smali files"]
    ProcessFiles --> ParseHeaders["Parse Smali headers"]
    ParseHeaders --> MatchPatches["Match against patch definitions"]
    MatchPatches --> ApplyPatches["Apply method patches"]
    
    Patching --> EncodeAPK["Encode APK\n(Apktool)"]
    EncodeAPK --> SignAPK["Sign APK\n(UberApkSigner)"]
```

Sources: 
- [src/tasks/disable-certificate-pinning.ts:8-28]()
- [src/tasks/smali/process-file.ts:14-79]()

## Limitations and Considerations

The certificate pinning bypass system relies on pattern matching against known implementations. While it covers the most common libraries and patterns (including OkHttp and Java's default SSL mechanisms), it may not bypass custom or obfuscated implementations.

If the tool reports "No certificate pinning logic found" but the app still blocks intercepted traffic, the app might be using:

1. Custom certificate validation logic with different signatures
2. Obfuscated class or method names
3. Native code (JNI) for certificate validation
4. Alternative security mechanisms

In such cases, manual inspection and modification of the decompiled code might be necessary, which can be facilitated by the `--wait` flag when running APK-MITM.

Sources: 
- [src/tasks/disable-certificate-pinning.ts:26]()
- [src/tasks/smali/patches.ts:3-97]()

---

# Page: Manifest Modification

# Manifest Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tasks/modify-manifest.ts](src/tasks/modify-manifest.ts)

</details>



This document explains how APK-MITM modifies the AndroidManifest.xml file in Android applications to enable HTTPS traffic inspection. Manifest modification is a crucial step in the patching process that configures the app to use a custom Network Security Configuration and enables optional debugging capabilities. For information about the Network Security Configuration creation itself, see [Network Security Configuration](#4.3).

## Purpose and Function

The manifest modification process serves several key functions in the APK-MITM workflow:

1. Configures the application to use a custom Network Security Configuration
2. Optionally makes the application debuggable
3. Optionally updates Google Maps API keys
4. Detects if the application uses App Bundle

```mermaid
flowchart TD
    subgraph "APK-MITM Patching Process"
        direction LR
        Decode["Decode APK"]
        Patches["Apply Patches"]
        Encode["Encode APK"]
        Sign["Sign APK"]
    end
    
    Decode --> Patches
    Patches --> Encode
    Encode --> Sign
    
    subgraph "Core Patching Tasks"
        direction TB
        ModifyManifest["modifyManifest()"] 
        DisablePinning["Disable Certificate Pinning"]
        CreateNSC["Create Network Security Config"]
        CopyCert["Copy Certificate"]
    end
    
    Patches --> ModifyManifest
    Patches --> DisablePinning
    Patches --> CreateNSC
    Patches --> CopyCert
    
    AndroidManifest["AndroidManifest.xml"] --- ModifyManifest
    ModifyManifest --> NSC["Custom Network Security Config Reference"]
    ModifyManifest --> Debug["Optional Debugging Flag"]
    ModifyManifest --> Maps["Optional Maps API Key Update"]
```

Sources: [src/tasks/modify-manifest.ts:4-49]()

## Implementation Details

The manifest modification is implemented as a standalone function that takes the path to the manifest file and optional parameters for debugging and Maps API key replacement.

```mermaid
classDiagram
    class modifyManifest {
        <<function>>
        +modifyManifest(path: string, debuggable: boolean, mapsApiKey: string) Promise
        -Read manifest XML
        -Modify application attributes
        -Update Maps API keys (if provided)
        -Write modified manifest
        -Return usesAppBundle status
    }
    
    modifyManifest --> xml2js : parses XML
    modifyManifest --> js2xml : generates XML
    modifyManifest --> FileSystem : reads/writes file
```

Sources: [src/tasks/modify-manifest.ts:4-49]()

### Function Signature and Parameters

The `modifyManifest` function accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| path | string | (required) | Path to the AndroidManifest.xml file |
| debuggable | boolean | false | Whether to make the app debuggable |
| mapsApiKey | string | '' | Google Maps API key to inject (if any) |

Sources: [src/tasks/modify-manifest.ts:4-8]()

### Manifest Modification Steps

The function performs several key modifications to the manifest file:

1. **Parse XML**: The manifest file is read and parsed into a JavaScript object structure
2. **Locate Key Elements**: The function finds the `manifest` and `application` elements
3. **Modify Application Attributes**: 
   - Adds `android:networkSecurityConfig="@xml/nsc_mitm"` to the application element
   - Optionally adds `android:debuggable="true"` if the debuggable flag is set
4. **Check for App Bundle**: Detects if the app uses App Bundle by looking for the `com.android.vending.splits` metadata
5. **Update Maps API Keys**: If a Maps API key is provided, it updates relevant metadata entries
6. **Write Back**: The modified XML is serialized and written back to the file

Sources: [src/tasks/modify-manifest.ts:9-46]()

## Manifest XML Transformation

Below is a representation of how the AndroidManifest.xml is transformed by the function:

```mermaid
graph LR
    subgraph "Before Modification"
        B_Manifest["manifest"]
        B_Application["application"]
    end
    
    subgraph "After Modification"
        A_Manifest["manifest"]
        A_Application["application"]
        A_NSC["android:networkSecurityConfig='@xml/nsc_mitm'"]
        A_Debug["android:debuggable='true' (optional)"]
        A_Maps["Maps API key (if updated)"]
    end
    
    B_Manifest --> A_Manifest
    B_Application --> A_Application
    A_Application --> A_NSC
    A_Application --> A_Debug
    A_Application --> A_Maps
```

Sources: [src/tasks/modify-manifest.ts:14-22]()

### Network Security Configuration Reference

The most critical change made to the manifest is the addition of the `android:networkSecurityConfig` attribute to the application element. This attribute points to a custom XML resource (`@xml/nsc_mitm`) that contains the necessary configurations to trust user-installed certificates, allowing HTTPS traffic inspection.

```xml
android:networkSecurityConfig="@xml/nsc_mitm"
```

This reference links to the Network Security Configuration XML created in a separate step of the patching process (see [Network Security Configuration](#4.3)).

Sources: [src/tasks/modify-manifest.ts:18]()

### Optional Debugging Flag

When the `debuggable` parameter is set to `true`, the function adds the `android:debuggable="true"` attribute to the application element. This allows debugging tools to attach to the application and can be useful for more advanced traffic inspection and analysis.

Sources: [src/tasks/modify-manifest.ts:21]()

### Google Maps API Key Replacement

If a Maps API key is provided through the `mapsApiKey` parameter, the function updates relevant metadata entries in the manifest. It specifically looks for metadata entries with the following names:

- `com.google.android.maps.v2.API_KEY`
- `com.google.android.geo.API_KEY`

When found, it replaces their values with the provided API key.

Sources: [src/tasks/modify-manifest.ts:31-44]()

### App Bundle Detection

The function also checks if the application uses App Bundle by looking for metadata with the name `com.android.vending.splits`. This information is returned from the function and can be used by other parts of the APK-MITM tool to appropriately handle App Bundle specific patching steps.

Sources: [src/tasks/modify-manifest.ts:24-29]()

## Integration with APK-MITM Workflow

The manifest modification function is typically called as part of the APK patching process, after the APK has been decoded and before it is re-encoded. The following diagram shows how it integrates with other key components:

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant PatchAPK as "APK Patching"
    participant ModifyManifest as "modifyManifest()"
    participant CreateNSC as "Create NSC"
    participant FS as "File System"
    
    CLI->>PatchAPK: start patching
    PatchAPK->>FS: read decoded manifest
    FS-->>PatchAPK: AndroidManifest.xml
    PatchAPK->>ModifyManifest: call with options
    ModifyManifest->>FS: read manifest
    FS-->>ModifyManifest: manifest content
    ModifyManifest->>ModifyManifest: modify application element
    ModifyManifest->>FS: write modified manifest
    ModifyManifest-->>PatchAPK: return {usesAppBundle}
    PatchAPK->>CreateNSC: create network security config
    CreateNSC->>FS: write nsc_mitm.xml
```

Sources: [src/tasks/modify-manifest.ts:4-49]()

## Return Value

The `modifyManifest` function returns an object with a single property:

| Property | Type | Description |
|----------|------|-------------|
| usesAppBundle | boolean | Indicates whether the app uses App Bundle |

This information is used by other components of APK-MITM to determine how to handle the rest of the patching process.

Sources: [src/tasks/modify-manifest.ts:48]()

## Technical Implementation

Under the hood, the manifest modification function uses the `xml-js` library to parse and serialize XML content. The actual manifest modifications are performed by manipulating the JavaScript object representation of the XML document.

The function works with the following data flow:

1. Read the AndroidManifest.xml file as a UTF-8 string
2. Convert the XML string to a JavaScript object using `xml.xml2js`
3. Locate and modify the required elements
4. Convert the JavaScript object back to XML using `xml.js2xml`
5. Write the modified XML back to the file

This approach provides a clean and maintainable way to modify XML files without having to deal with manual string parsing or complex XPath queries.

Sources: [src/tasks/modify-manifest.ts:9-46]()

---

# Page: Network Security Configuration

# Network Security Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tasks/create-netsec-config.ts](src/tasks/create-netsec-config.ts)

</details>



## Purpose and Scope

This document describes the Network Security Configuration component of APK-MITM, which is responsible for creating and implementing a custom network security configuration file in Android applications. This component is crucial for enabling HTTPS traffic interception by configuring applications to trust user-installed certificates.

For information about how this configuration is referenced in the Android Manifest, see [Manifest Modification](#4.2). For details on how certificates are integrated into the application, see [Certificate File Integration](#4.4).

## Overview

The Network Security Configuration is a core patching task that configures Android applications to accept user-installed certificates, enabling HTTPS interception by proxy tools. Without this configuration, modern Android applications would reject connections using certificates that aren't in the system's trusted certificate store.

```mermaid
flowchart TD
    subgraph "Network Security Configuration Process"
        direction TB
        A["APK Patching Process"] --> B["Create Network Security Config"]
        B -->|"generateConfig()"| C["Generate XML Content"]
        C -->|"Optional"| D["Add Custom Certificate Reference"]
        C --> E["Configure Trust Anchors"]
        E --> F["Write to res/xml/network_security_config.xml"]
        G["Manifest Modification"] -.->|"References"| F
    end
```

Sources: [src/tasks/create-netsec-config.ts:40-48]()

## Configuration Generation

The Network Security Configuration component generates an XML file that follows Android's network security configuration format. The configuration is intentionally permissive to allow for traffic interception.

### Configuration Settings

The generated configuration includes:

1. **Cleartext Traffic Permission**: Allows HTTP traffic (not just HTTPS)
2. **Trust Anchors Configuration**:
   - User certificates: Enables trust of user-installed certificates (necessary for proxy tools)
   - System certificates: Maintains trust of system certificates
   - Optional custom certificate: Includes a reference to a bundled certificate if provided

Here's the structure of the generated XML configuration:

```mermaid
graph TD
    A["network-security-config"] --> B["base-config"]
    B -->|"attribute"| B1["cleartextTrafficPermitted='true'"]
    B --> C["trust-anchors"]
    C --> D["certificates src='user'"]
    C --> E["certificates src='system'"]
    C -->|"optional"| F["certificates src='@raw/certificate_name'"]
```

Sources: [src/tasks/create-netsec-config.ts:4-26]()

## Implementation Details

### Main Function: createNetworkSecurityConfig

The main function responsible for creating the network security configuration file is `createNetworkSecurityConfig`. It accepts the target path where the configuration should be saved and an optional certificate path.

```mermaid
sequenceDiagram
    participant Caller as "APK Patching Process"
    participant Config as "createNetworkSecurityConfig"
    participant Generator as "generateConfig"
    participant FileSystem as "FileSystem Utilities"
    
    Caller->>Config: "Call with path and options"
    Config->>FileSystem: "Create directory structure"
    Config->>Generator: "Generate XML content"
    Generator-->>Config: "Return XML string"
    Config->>FileSystem: "Write XML to target path"
    Config-->>Caller: "Complete"
```

Sources: [src/tasks/create-netsec-config.ts:40-48]()

### Certificate Integration

When a certificate path is provided, a special block is added to the configuration to reference this certificate:

1. The certificate filename is processed to extract the resource name (without extension)
2. A reference to the certificate is added as `<certificates src="@raw/certificate_name" />`
3. This references the certificate file that will be placed in the app's `res/raw/` directory

Sources: [src/tasks/create-netsec-config.ts:28-38]()

## File Structure

The Network Security Configuration component interacts with the following files in the patched APK:

| File | Purpose |
|------|---------|
| `res/xml/network_security_config.xml` | The generated security configuration file |
| `res/raw/<certificate_name>` | Location for the optional custom certificate |
| `AndroidManifest.xml` | References the security configuration (modified by Manifest component) |

The relationship between these files is as follows:

```mermaid
graph TD
    A["AndroidManifest.xml"] -->|"references via\nandroid:networkSecurityConfig\nattribute"| B["res/xml/network_security_config.xml"]
    B -->|"may reference via\nsrc attribute"| C["res/raw/certificate_file"]
```

Sources: [src/tasks/create-netsec-config.ts:14-25](), [src/tasks/create-netsec-config.ts:35-37]()

## Integration with APK Patching Process

The Network Security Configuration component fits into the larger APK patching process as follows:

```mermaid
flowchart LR
    subgraph "APK Patching Process"
        A["Decode APK"] --> B["Apply Patches"]
        B --> C["Encode APK"]
        C --> D["Sign APK"]
    end
    
    subgraph "Apply Patches"
        B1["Modify Manifest"] --> B2["Create Network Security Config"]
        B2 --> B3["Disable Certificate Pinning"]
        B3 --> B4["Copy Certificate File"]
    end
    
    B --> "Apply Patches"
```

The `createNetworkSecurityConfig` function is called during the patching process to generate the necessary XML configuration file that enables HTTPS interception.

Sources: [src/tasks/create-netsec-config.ts:40-48]()

## Technical Implementation

The component consists of three main functions:

1. `createNetworkSecurityConfig` - Main exported function that orchestrates configuration creation
2. `generateConfig` - Generates the XML content with appropriate settings
3. `generateCertificateBlock` - Optional function for adding certificate references

This simple but effective implementation ensures that patched applications will:
- Trust user-installed certificates
- Allow cleartext traffic
- Optionally trust a specific bundled certificate

This enables HTTPS interception tools to inspect encrypted traffic without certificate validation errors.

Sources: [src/tasks/create-netsec-config.ts:4-48]()

---

# Page: Certificate File Integration

# Certificate File Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tasks/create-netsec-config.ts](src/tasks/create-netsec-config.ts)

</details>



## Purpose and Scope

This page documents how APK-MITM integrates custom SSL/TLS certificates into patched APK files. When intercepting HTTPS traffic, a custom certificate must be trusted by the application to prevent SSL verification failures. This component handles the process of embedding user-provided certificates into APKs and configuring them properly in the Network Security Configuration.

For information about how the Network Security Configuration file itself is created, see [Network Security Configuration](#4.3). For details on certificate pinning bypass techniques, see [Certificate Pinning Bypass](#4.1).

## Certificate Integration Overview

APK-MITM supports embedding user-provided certificates into patched APK files, enabling applications to trust specific certificates without requiring device-level installation. This feature is particularly useful for automated testing environments where installing certificates at the system level is not practical.

```mermaid
flowchart TB
    subgraph "Certificate Integration Process"
        direction LR
        UserCert["Custom Certificate File"] -->|"Provided via --certificate flag"| CertIntegration["Certificate Integration"]
        CertIntegration -->|"1. Copy certificate"| CopyToRaw["Copy to res/raw directory"]
        CertIntegration -->|"2. Reference in config"| AddToNetSec["Add reference in Network Security Config"]
    end

    subgraph "APK Structure Changes"
        direction TB
        ResDir["res/"] --> RawDir["raw/"]
        RawDir --> CertFile["certificate.pem/crt/der"]
        ResDir --> XmlDir["xml/"]
        XmlDir --> NetSecFile["network_security_config.xml"]
    end

    CopyToRaw -.-> CertFile
    AddToNetSec -.-> NetSecFile
```

Sources: [src/tasks/create-netsec-config.ts:5-26]()

## Certificate File Handling

When a certificate path is provided through the `--certificate` command-line option, APK-MITM performs two main operations:

1. **Certificate File Copying**: The certificate file is copied to the `res/raw` directory within the APK
2. **Certificate Reference Creation**: A reference to this certificate is added to the Network Security Configuration

### Certificate File Requirements

APK-MITM supports certificates in various formats, including:
- PEM format (`.pem`, `.crt`)
- DER format (`.der`)

The filename is preserved during integration, but the file extension is removed when referenced in the Network Security Configuration, as Android resources are always referenced without their file extensions.

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "APK-MITM CLI"
    participant NSConfig as "NetworkSecurityConfig Generator"
    participant FS as "File System Operations"
    participant APK as "APK Structure"
    
    User->>CLI: Invoke with --certificate /path/to/cert.pem
    CLI->>FS: Read certificate file
    FS-->>CLI: Certificate data
    CLI->>APK: Create res/raw directory (if needed)
    CLI->>APK: Copy certificate to res/raw/cert.pem
    CLI->>NSConfig: Generate config with certificate reference
    NSConfig->>NSConfig: Extract filename (cert.pem)
    NSConfig->>NSConfig: Remove extension (cert)
    NSConfig->>APK: Write config with <certificates src="@raw/cert" />
```

Sources: [src/tasks/create-netsec-config.ts:29-38]()

## Integration with Network Security Configuration

The certificate is integrated with Android's Network Security Configuration system, which is the modern approach to configuring SSL/TLS settings in Android apps. APK-MITM generates a network security configuration XML file that includes:

1. Default settings that allow cleartext traffic (for HTTP interception)
2. Trust settings for user-added certificates (for proxy interception)
3. A specific reference to the embedded certificate (when provided)
4. Trust settings for system certificates

When a certificate path is provided, APK-MITM generates a special XML block in the configuration:

```xml
<!-- Allow specific certificate -->
<certificates src="@raw/certificatename" />
```

This instructs the Android system to trust the specific certificate embedded in the APK's raw resources.

Sources: [src/tasks/create-netsec-config.ts:10-12](), [src/tasks/create-netsec-config.ts:29-38]()

## Certificate Reference Generation Process

APK-MITM carefully handles the certificate reference generation to ensure compatibility with Android's resource system:

1. Extract the base filename from the provided certificate path
2. Remove file extension (as Android resources are referenced without extensions)
3. Generate the XML reference using the `@raw/certificatename` format
4. Insert this reference into the Network Security Configuration XML

```mermaid
graph TD
    subgraph "Certificate Reference Generation"
        Input["Input: /path/to/mycert.pem"] --> Extract["Extract filename: mycert.pem"]
        Extract --> RemoveExt["Remove extension: mycert"]
        RemoveExt --> Generate["Generate XML reference: @raw/mycert"]
        Generate --> Insert["Insert into Network Security Config"]
    end

    subgraph "Network Security Config XML"
        NSC["network-security-config"] --> BaseConfig["base-config"]
        BaseConfig --> TrustAnchors["trust-anchors"]
        TrustAnchors --> UserCerts["certificates src='user'"]
        TrustAnchors --> CustomCert["certificates src='@raw/mycert'"]
        TrustAnchors --> SystemCerts["certificates src='system'"]
    end
```

Sources: [src/tasks/create-netsec-config.ts:29-38]()

## Technical Implementation

The implementation consists of two key functions:

1. `generateCertificateBlock` - Creates the XML reference to the embedded certificate
2. `generateConfig` - Generates the full Network Security Configuration XML

The process combines these elements to create a complete Network Security Configuration that includes the custom certificate reference.

### Certificate Block Generation

The certificate block generation extracts the filename and removes the extension to properly reference the resource:

```javascript
// Extract filename from path (e.g., "cert.pem" from "/path/to/cert.pem")
const fileName = pathUtils.basename(path);

// Remove file extension for Android resource reference (e.g., "cert" from "cert.pem")
const resourceName = fileName.replace(/\.[a-z\d]+$/, '');

// Generate XML reference block
return `\n
        <!-- Allow specific certificate -->
        <certificates src="@raw/${resourceName}" />\n`;
```

Sources: [src/tasks/create-netsec-config.ts:29-38]()

## Integration with APK Patching Process

In the broader context of APK-MITM's operation, certificate file integration is one step in the complete APK patching process:

```mermaid
flowchart TB
    APKInput["Input APK"] --> DecodeAPK["Decode APK"]
    DecodeAPK --> Patching["Apply Patches"]
    
    subgraph "Patching Process"
        direction LR
        ModifyManifest["Modify Android Manifest"]
        CreateNetSecConfig["Create Network Security Config"]
        CopyCertificate["Copy Certificate File"]
        DisablePinning["Disable Certificate Pinning"]
    end
    
    Patching --> ModifyManifest
    Patching --> CreateNetSecConfig
    Patching --> CopyCertificate
    Patching --> DisablePinning
    
    CertificateFile["User Certificate"] -.-> CopyCertificate
    ModifyManifest --> ReferenceNetSec["Add netSecConfig attribute"]
    CreateNetSecConfig --> ReferenceCert["Reference Certificate"]
    CopyCertificate --> ReferenceCert
    
    Patching --> EncodeAPK["Encode APK"]
    EncodeAPK --> SignAPK["Sign APK"]
    SignAPK --> OutputAPK["Patched APK"]
```

Sources: [src/tasks/create-netsec-config.ts:40-48]()

## Usage Examples

To integrate a custom certificate when using APK-MITM, provide the `--certificate` flag followed by the path to your certificate file:

```bash
apk-mitm --certificate /path/to/your/certificate.pem /path/to/app.apk
```

The certificate will be embedded in the APK and properly referenced in the Network Security Configuration.

## Certificate Integration File Structure

After patching, the APK will have the following additional files:

| Original Path | Destination Path | Purpose |
|---------------|------------------|---------|
| /path/to/your/certificate.pem | res/raw/certificate.pem | The certificate file itself |
| (generated) | res/xml/network_security_config.xml | Network Security Configuration referencing the certificate |

The `AndroidManifest.xml` will be updated to include a reference to the Network Security Configuration, enabling the Android system to use the embedded certificate.

Sources: [src/tasks/create-netsec-config.ts:5-26](), [src/tasks/create-netsec-config.ts:40-48]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/apktool.ts](src/tools/apktool.ts)
- [src/tools/uber-apk-signer.ts](src/tools/uber-apk-signer.ts)
- [src/utils/execute-jar.ts](src/utils/execute-jar.ts)

</details>



This document details how APK-MITM integrates with external command-line tools to perform APK patching operations. It explains the tool architecture, integration patterns, and execution mechanisms. For specific details on individual tools, see [Apktool Integration](#5.1), [UberApkSigner Integration](#5.2), and [Tool Management](#5.3).

## Tool Architecture

APK-MITM uses a consistent approach to integrate external tools, primarily Java-based command-line utilities that are executed as JAR files. The system employs an object-oriented architecture with a common base class for all tool integrations.

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +String name
        +Object version
        #String jarPath
    }
    
    class Apktool {
        +decode(inputPath, outputPath)
        +encode(inputPath, outputPath, useAapt2)
        -run(args, logName)
        -String path
        +name = "apktool"
        +version
    }
    
    class UberApkSigner {
        +sign(inputPaths, options)
        +name = "uber-apk-signer"
        +version
    }
    
    Tool <|-- Apktool
    Tool <|-- UberApkSigner
```

The architecture follows a simple inheritance pattern where each external tool is represented by a specialized class that extends the abstract `Tool` base class. This design provides a consistent interface for tool execution and version management.

Sources: [src/tools/apktool.ts:13-70](), [src/tools/uber-apk-signer.ts:5-34]()

## Tool Integration Pattern

APK-MITM follows a consistent pattern for integrating external tools:

1. **Tool Class Definition**: Each tool has a dedicated class that extends the `Tool` base class
2. **Version and Source Management**: Each tool specifies its version and download URL
3. **Functionality Wrapping**: Tool classes provide methods that wrap external tool functionality
4. **Process Observation**: Tool execution is observed to capture output and status

```mermaid
sequenceDiagram
    participant "APK Patching Process" as Process
    participant "Tool Class (e.g., Apktool)" as ToolClass
    participant "execute-jar Utility" as ExecuteJar
    participant "observe-process Utility" as ObserveProcess
    participant "External JAR" as JAR

    Process->>ToolClass: Call method (e.g., decode)
    ToolClass->>ToolClass: Prepare arguments
    ToolClass->>ExecuteJar: executeJar(path, args)
    ExecuteJar->>ExecuteJar: Create execa process
    ExecuteJar->>JAR: Execute via Java
    ToolClass->>ObserveProcess: Observe process execution
    ObserveProcess-->>Process: Return observable for progress
    JAR-->>ObserveProcess: Stream output
    ObserveProcess-->>Process: Forward processed output
```

This pattern ensures consistent execution and monitoring of external tools while providing a clean API for the rest of the application to use.

Sources: [src/tools/apktool.ts:18-51](), [src/tools/uber-apk-signer.ts:6-21](), [src/utils/execute-jar.ts:3-8]()

## Integrated Tools

### Apktool

Apktool is used for:
- Decoding APK files into a directory structure with extracted resources and decompiled code
- Encoding (rebuilding) the modified directory structure back into an APK file

The `Apktool` class provides two main methods:
- `decode(inputPath, outputPath)` - Decodes an APK file
- `encode(inputPath, outputPath, useAapt2)` - Encodes (builds) an APK from a directory

```mermaid
graph TD
    subgraph "Apktool Integration"
        A["Apktool.decode()"] -->|"Executes"| B["apktool.jar decode command"]
        C["Apktool.encode()"] -->|"Executes"| D["apktool.jar build command"]
        B -->|"Creates"| E["Decoded Directory Structure"]
        E -->|"Contains"| F["Smali Code Files"]
        E -->|"Contains"| G["Resources"]
        E -->|"Contains"| H["AndroidManifest.xml"]
        E -->|"Input for"| C
        D -->|"Produces"| I["Built APK File"]
    end
```

The `Apktool` class handles framework path management and provides options for using AAPT2 during encoding.

Sources: [src/tools/apktool.ts:13-70]()

### UberApkSigner

UberApkSigner is used for signing APK files after they have been modified and rebuilt. The `UberApkSigner` class provides:

- `sign(inputPaths, options)` - Signs one or more APK files with optional zipalign

```mermaid
graph TD
    subgraph "UberApkSigner Integration"
        A["UberApkSigner.sign()"] -->|"Executes"| B["uber-apk-signer.jar"]
        B -->|"Signs"| C["APK Files"]
        B -->|"Optional"| D["Runs zipalign"]
        C -->|"Produces"| E["Signed APK Files"]
    end
```

The signing process automatically allows re-signing of already signed APKs and overwrites the input files with signed versions.

Sources: [src/tools/uber-apk-signer.ts:5-34]()

## Tool Execution Mechanism

APK-MITM executes external JAR files using a common utility function that leverages Node.js's `execa` package for process spawning. The execution flow is as follows:

```mermaid
flowchart LR
    subgraph "Tool Execution Flow"
        A["Tool Method Call"] --> B["Prepare Arguments"]
        B --> C["executeJar() Utility"]
        C -->|"Spawns"| D["execa('java', ['-jar', path, ...args])"]
        D -->|"Executes"| E["Java Process"]
        E -->|"Runs"| F["External Tool JAR"]
        E -->|"Output"| G["observeProcess() Utility"]
        G -->|"Returns"| H["Observable Output Stream"]
    end
```

The `executeJar()` utility function provides a simple and consistent way to execute Java JAR files with arguments:

Table: executeJar Function

| Parameter | Description |
|-----------|-------------|
| path      | Path to the JAR file to execute |
| args      | Array of command-line arguments to pass to the JAR |

The function returns an `execa` process object that can be passed to the `observeProcess` utility for monitoring.

Sources: [src/utils/execute-jar.ts:3-8]()

## Tool Version Management

Each tool class includes version information and download URLs:

```mermaid
classDiagram
    class "ToolVersionInfo" {
        +String name
        +String? downloadUrl
    }
    
    class "Apktool" {
        +version: ToolVersionInfo
    }
    
    class "UberApkSigner" {
        +version: ToolVersionInfo
    }
    
    "ToolVersionInfo" <-- "Apktool" : returns
    "ToolVersionInfo" <-- "UberApkSigner" : returns
```

For example, Apktool uses version 2.9.3 and UberApkSigner uses version 1.3.0, both with GitHub-based download URLs. The version information is used for tool management, including downloading and caching tools when needed.

Sources: [src/tools/apktool.ts:58-69](), [src/tools/uber-apk-signer.ts:23-33]()

## Integration with APK Patching Process

The external tools are integral to the patching process, as illustrated below:

```mermaid
graph TD
    Start["APK Patching Process"] --> DecodeAPK["Apktool.decode()"]
    DecodeAPK --> APKDir["Decoded APK Directory"]
    APKDir --> PatchOperations["Apply Patches"]
    PatchOperations --> |"Modified Files"| EncodeAPK["Apktool.encode()"]
    EncodeAPK --> UnsignedAPK["Unsigned APK File"]
    UnsignedAPK --> SignAPK["UberApkSigner.sign()"]
    SignAPK --> SignedAPK["Signed APK File"]
    SignedAPK --> Output["Final Output"]
```

This workflow shows how the external tools are used at critical points in the APK patching process, providing the core functionality for manipulating and finalizing APK files.

Sources: [src/tools/apktool.ts:18-45](), [src/tools/uber-apk-signer.ts:6-21]()

## Custom Tool Path Support

The tool integration architecture supports using custom tool paths, allowing users to provide their own versions of the external tools if needed:

Table: Tool Path Options

| Tool | Custom Path Support | Default Behavior |
|------|---------------------|------------------|
| Apktool | Yes, via `options.customPath` | Uses downloaded version from `jarPath` |
| UberApkSigner | No | Always uses downloaded version from `jarPath` |

This flexibility allows advanced users to use specific tool versions if required for compatibility or other reasons.

Sources: [src/tools/apktool.ts:53-55](), [src/tools/apktool.ts:58-69]()

---

# Page: Apktool Integration

# Apktool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/apktool.ts](src/tools/apktool.ts)
- [src/utils/observe-process.ts](src/utils/observe-process.ts)

</details>



This document describes how APK-MITM integrates with Apktool, a tool for reverse engineering Android APK files. Apktool is used to decode APK files into editable formats, allowing APK-MITM to modify them, and then to rebuild the modified files into valid APKs. For information about signing the modified APKs, see [UberApkSigner Integration](#5.2). For details on how tools are managed, see [Tool Management](#5.3).

## Overview

Apktool provides APK-MITM with the critical ability to convert between binary APK files and editable project directories containing decompiled resources. This integration is essential to APK-MITM's patching workflow, forming a fundamental part of the APK modification pipeline.

```mermaid
flowchart LR
    subgraph "APK-MITM Workflow"
        direction LR
        APK["APK File"] --> |"decode()"| Decompiled["Decompiled Code"]
        Decompiled --> |"Apply Patches"| Modified["Modified Code"]
        Modified --> |"encode()"| PatchedAPK["Patched APK"]
    end
    
    subgraph "Apktool Integration"
        direction TB
        ApktoolClass["Apktool Class"] --> DecodeMethod["decode()"]
        ApktoolClass --> EncodeMethod["encode()"]
        DecodeMethod --> RunMethod["run()"]
        EncodeMethod --> RunMethod
        RunMethod --> ObserveProcess["observeProcess()"]
    end
    
    APK -.-> DecodeMethod
    PatchedAPK -.-> EncodeMethod
```

Sources: src/tools/apktool.ts, src/utils/observe-process.ts

## Apktool Class Architecture

APK-MITM implements Apktool integration through a class that extends the abstract `Tool` class.

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +String name
        +Object version
        #String jarPath()
    }
    
    class Apktool {
        -ApktoolOptions options
        +String name
        +Object version
        +decode(inputPath, outputPath)
        +encode(inputPath, outputPath, useAapt2)
        -run(args, logName)
        -String path
    }
    
    class ApktoolOptions {
        +String frameworkPath
        +String? customPath
    }
    
    Tool <|-- Apktool
    Apktool --> ApktoolOptions : uses
```

The Apktool class provides:
- Methods for decoding and encoding APKs
- Configuration via `ApktoolOptions`
- Version management and custom path handling
- Process execution and output transformation

Sources: src/tools/apktool.ts

## Decoding Process

The `decode` method transforms a binary APK file into a directory structure containing decompiled resources.

```mermaid
sequenceDiagram
    participant APK_MITM as "APK-MITM"
    participant Apktool_Class as "Apktool Class"
    participant Execute_Jar as "executeJar()"
    participant Observe_Process as "observeProcess()"
    participant File_System as "File System"
    
    APK_MITM->>Apktool_Class: decode(inputPath, outputPath)
    Apktool_Class->>Apktool_Class: run(['decode', ...], 'decoding')
    Apktool_Class->>Execute_Jar: executeJar(path, args)
    Execute_Jar->>Observe_Process: Return Process
    Observe_Process->>File_System: Create log file
    Observe_Process-->>Apktool_Class: Observable<string>
    Apktool_Class-->>APK_MITM: Formatted output Observable
```

The `decode` method accepts:
- `inputPath`: The path to the APK file to be decoded
- `outputPath`: The directory where the decompiled APK will be stored

The method executes Apktool with appropriate arguments and returns an Observable that emits process output lines.

Sources: src/tools/apktool.ts:18-30

## Encoding Process

The `encode` method rebuilds a modified APK from the directory containing the decompiled and modified resources.

```mermaid
sequenceDiagram
    participant APK_MITM as "APK-MITM"
    participant Apktool_Class as "Apktool Class"
    participant Execute_Jar as "executeJar()"
    participant Observe_Process as "observeProcess()"
    participant File_System as "File System"
    
    APK_MITM->>Apktool_Class: encode(inputPath, outputPath, useAapt2)
    Apktool_Class->>Apktool_Class: run(['build', ...], 'encoding-aapt2/aapt')
    Apktool_Class->>Execute_Jar: executeJar(path, args)
    Execute_Jar->>Observe_Process: Return Process
    Observe_Process->>File_System: Create log file
    Observe_Process-->>Apktool_Class: Observable<string>
    Apktool_Class-->>APK_MITM: Formatted output Observable
```

The `encode` method accepts:
- `inputPath`: The directory containing the decompiled APK
- `outputPath`: The path where the rebuilt APK will be stored
- `useAapt2`: A boolean flag indicating whether to use AAPT2 for building

The method selects the appropriate build tool (AAPT or AAPT2) based on the provided flag and returns an Observable for process output.

Sources: src/tools/apktool.ts:32-45

## Process Execution and Observation

The `run` method handles process execution, logging, and output transformation.

```mermaid
flowchart TD
    RunMethod["run(args, logName)"] --> ExecuteJar["executeJar(path, args)"]
    ExecuteJar --> ObserveProcess["observeProcess(process, logName)"]
    ObserveProcess --> Map["map(replace 'I: ' prefix)"]
    Map --> ReturnObservable["Return formatted Observable"]
    
    subgraph "observeProcess Implementation"
        ObserveFn["observeProcess()"] --> CreateLogs["Create logs directory"]
        CreateLogs --> OpenStream["Open log file stream"]
        OpenStream --> SetupListeners["Set up stdout/stderr listeners"]
        SetupListeners --> WaitProcess["Wait for process completion"]
        WaitProcess --> HandleError{"Error?"}
        HandleError -->|"Yes"| RenameLog["Rename to .failed.log"]
        HandleError -->|"No"| CloseStream["Close stream"]
        RenameLog --> CloseStream
    end
```

The process observation functionality:
1. Executes the Apktool JAR with appropriate arguments
2. Captures and logs all output
3. Handles process completion and errors
4. Creates detailed log files for debugging
5. Formats the output by removing prefix patterns

Sources: src/tools/apktool.ts:47-51, src/utils/observe-process.ts

## Configuration and Versioning

The Apktool class handles configuration through the `ApktoolOptions` interface and provides version information for the tool.

### Path Management

The class supports both default and custom paths for the Apktool JAR file:

```
private get path() {
  return this.options.customPath || this.jarPath
}
```

This allows flexibility in using:
- A system-provided Apktool
- A custom version specified by the user
- The default version downloaded by APK-MITM

### Version Information

The class provides version information including:
- Version name/number
- Download URL for the default version
- Special handling for custom versions

The default version used is Apktool 2.9.3, but this can be overridden using the `customPath` option.

Sources: src/tools/apktool.ts:53-69

## Integration with APK-MITM Workflow

The Apktool integration is a critical component in APK-MITM's patching workflow:

```mermaid
flowchart LR
    subgraph "APK-MITM Tool"
        CLICommand["CLI Command"] --> TaskOptions["TaskOptions"]
        TaskOptions --> PatchingTask["Patching Task"]
        
        PatchingTask --> DecodingStep["1. Decoding Step"]
        DecodingStep --> PatchingStep["2. Patching Step"]
        PatchingStep --> EncodingStep["3. Encoding Step"]
        EncodingStep --> SigningStep["4. Signing Step"]
        
        ApktoolInstance["Apktool Instance"] --> DecodingStep
        ApktoolInstance --> EncodingStep
    end
    
    subgraph "External Process"
        DecodingStep -->|"Executes"| ApktoolJar["Apktool JAR"]
        EncodingStep -->|"Executes"| ApktoolJar
        ApktoolJar -->|"Creates/Reads"| FileSystem["File System"]
    end
```

In this workflow:
1. The Apktool instance is created and configured as part of the `TaskOptions`
2. The decoding step uses Apktool to transform the APK into an editable form
3. APK-MITM applies various patches to the decompiled files
4. The encoding step uses Apktool to rebuild the modified APK
5. The signing step uses UberApkSigner to make the APK installable

Sources: src/tools/apktool.ts

## Error Handling and Logging

Detailed logging is a crucial aspect of the Apktool integration, helping users diagnose issues during the APK modification process.

```mermaid
flowchart TD
    Process["Apktool Process"] -->|"stdout"| LogFile["Log File"]
    Process -->|"stderr"| LogFile
    
    Process -->|"Completion Status"| Status{"Success?"}
    Status -->|"No"| FailedLog["Failed Log File"]
    Status -->|"Yes"| KeepLog["Keep Normal Log"]
    
    LogFile --> Formatting["Remove 'I: ' prefix"]
    Formatting --> EmitLines["Emit Output Lines"]
```

Key features of the logging system:
- All stdout and stderr output is captured in log files
- Log files are created in a `logs` directory
- Failed processes have their logs renamed with a `.failed.log` extension
- Output lines are formatted to remove unnecessary prefixes before being emitted

Sources: src/utils/observe-process.ts

## Summary

The Apktool integration provides APK-MITM with essential capabilities for:
1. Decompiling APKs into editable formats
2. Rebuilding modified APKs
3. Managing Apktool versions and configurations
4. Monitoring and logging the APK modification process

This integration is foundational to APK-MITM's ability to patch Android applications for HTTPS traffic inspection.

---

# Page: UberApkSigner Integration

# UberApkSigner Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/uber-apk-signer.ts](src/tools/uber-apk-signer.ts)
- [src/utils/execute-jar.ts](src/utils/execute-jar.ts)

</details>



## Purpose and Scope

This document details the integration of UberApkSigner within the APK-MITM tool. UberApkSigner is an external utility used to sign Android APKs after they have been patched by APK-MITM. This page covers the implementation of the UberApkSigner wrapper class, its interface with the core system, and its role in the signing process. For information about other external tool integrations such as Apktool, see [Apktool Integration](#5.1).

## Overview of UberApkSigner

UberApkSigner is a Java-based tool that handles APK signing with multiple signature schemes. In APK-MITM, it's used as the final step in the patching process to ensure that modified APKs are properly signed and can be installed on Android devices.

### Key Features Used

- Signing with multiple signature schemes (v1, v2, v3)
- Ability to resign already signed APKs
- Optional zipalign process integration

```mermaid
graph TD
    subgraph "External Tools"
        direction TB
        ToolAbstract["Tool abstract class"]
        UberApkSigner["UberApkSigner class"]
        
        ToolAbstract --> UberApkSigner
    end
    
    subgraph "Core System"
        direction TB
        APKPatch["APK Patching"]
        AppBundlePatch["App Bundle Patching"]
    end
    
    UberApkSigner --> APKPatch
    UberApkSigner --> AppBundlePatch
```

Sources: [src/tools/uber-apk-signer.ts:5-34]()

## Implementation Details

The UberApkSigner integration is implemented as a class that extends the abstract `Tool` class, providing a consistent interface for tool management within APK-MITM.

### Class Structure

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +String name
        +Object version
        #String jarPath()
    }
    
    class UberApkSigner {
        +String name = "uber-apk-signer"
        +Object version
        +sign(inputPaths, options)
    }
    
    Tool <|-- UberApkSigner
```

Sources: [src/tools/uber-apk-signer.ts:5-34]()

### Key Methods and Properties

- **name**: Identifies the tool as 'uber-apk-signer'
- **version**: Contains version information and download URL
- **sign()**: Main method that executes the signing process on one or more APK files

The `UberApkSigner` class maintains version information as an object with:
- Name (version string)
- Download URL for fetching the tool

Sources: [src/tools/uber-apk-signer.ts:23-33]()

## Signing Process Implementation

The signing process in APK-MITM leverages UberApkSigner through a simplified interface that handles command-line argument construction and process observation.

### Sign Method

The `sign` method accepts:
- An array of paths to APK files that need to be signed
- Options object with a `zipalign` flag (default: false)

```mermaid
sequenceDiagram
    participant APK as "APK-MITM Core"
    participant UAS as "UberApkSigner class"
    participant EJ as "executeJar utility"
    participant OP as "observeProcess utility"
    participant JAR as "UberApkSigner.jar"
    
    APK->>UAS: sign(inputPaths, options)
    UAS->>UAS: Build command arguments
    UAS->>EJ: executeJar(jarPath, args)
    EJ->>JAR: Execute JAR with Java
    UAS->>OP: observeProcess(process, 'signing')
    OP-->>APK: Process completion status
```

Sources: [src/tools/uber-apk-signer.ts:6-21](), [src/utils/execute-jar.ts:3-8]()

### Command Arguments

When calling UberApkSigner, these arguments are passed:

| Argument | Purpose |
|----------|---------|
| `--allowResign` | Permits signing of already signed APKs |
| `--overwrite` | Replaces existing output files |
| `--skipZipAlign` | Optional flag to skip zipalign process |
| `--apks [path]` | Specifies each APK to be signed |

This configuration enables APK-MITM to:
1. Process already-signed APKs (common when patching commercial apps)
2. Overwrite the input files with their signed versions
3. Optionally skip the zipalign process when not required

Sources: [src/tools/uber-apk-signer.ts:13-17]()

## Integration with Utility Functions

The UberApkSigner class relies on two key utility functions:

1. **executeJar**: Handles Java JAR execution with proper argument passing
2. **observeProcess**: Provides process monitoring and reporting during the signing operation

### executeJar Implementation

The `executeJar` utility function:
- Takes a JAR path and array of arguments
- Uses the `execa` library to spawn a Java process
- Captures both stdout and stderr in a combined stream for error reporting

Sources: [src/utils/execute-jar.ts:3-8]()

## UberApkSigner in the APK-MITM Workflow

UberApkSigner operates as the final step in the APK patching process, ensuring that modified APKs are properly signed for installation on Android devices.

```mermaid
flowchart LR
    DecodeAPK["Decode APK\n(Apktool)"] --> ModifyAPK["Apply Patches"]
    ModifyAPK --> EncodeAPK["Encode APK\n(Apktool)"]
    EncodeAPK --> SignAPK["Sign APK\n(UberApkSigner)"]
    SignAPK --> FinalAPK["Final Patched APK"]
    
    subgraph "UberApkSigner Process"
        direction TB
        PrepareArgs["Prepare Arguments"] --> ExecuteJAR["Execute JAR"]
        ExecuteJAR --> ObserveProgress["Observe Process"]
    end
    
    SignAPK -.-> UberApkSigner["UberApkSigner Process"]
```

The UberApkSigner integration is critical because:

1. Android requires all APKs to be properly signed with valid signatures
2. The patching process breaks original signatures
3. Without proper signing, patched APKs would not install on target devices

Sources: [src/tools/uber-apk-signer.ts:6-21]()

## Tool Version Management

The UberApkSigner class includes version management through the `version` getter property:

- Current version: 1.3.0
- Download URL: Constructed based on version number
- Downloaded and cached by the tool management system (see [Tool Management](#5.3))

Sources: [src/tools/uber-apk-signer.ts:24-33]()

## Conclusion

The UberApkSigner integration provides APK-MITM with essential APK signing capabilities. By wrapping the external UberApkSigner tool with a clean API, APK-MITM can effectively complete the patching workflow and produce properly signed APKs ready for installation on Android devices.

---

# Page: Tool Management

# Tool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/download-tool.ts](src/utils/download-tool.ts)

</details>



This page explains how APK-MITM manages external tools such as Apktool and UberApkSigner, which are essential for its operation. The Tool Management system is responsible for downloading, caching, and providing access to these tools. For specific information about how individual tools are used, see [Apktool Integration](#5.1) and [UberApkSigner Integration](#5.2).

## Architecture Overview

The Tool Management system ensures that required external tools are available when needed without requiring manual installation. It handles downloading, caching, and providing access to the Java-based tools that APK-MITM depends on.

```mermaid
graph TD
    subgraph "Tool Management System"
        ToolDownloader["createToolDownloadTask"]
        CacheSystem["getCachedPath"]
        ToolDownloader -->|uses| CacheSystem
    end
    
    subgraph "External Tools"
        ApktoolTool["Apktool Tool"]
        UberApkSignerTool["UberApkSigner Tool"]
    end
    
    subgraph "APK Processing"
        PatchAPK["Patch APK"]
        PatchAppBundle["Patch App Bundle"]
    end
    
    ToolDownloader -->|downloads| ApktoolTool
    ToolDownloader -->|downloads| UberApkSignerTool
    
    CacheSystem -->|stores| ApktoolTool
    CacheSystem -->|stores| UberApkSignerTool
    
    PatchAPK -->|uses| ApktoolTool
    PatchAPK -->|uses| UberApkSignerTool
    PatchAppBundle -->|uses| ApktoolTool
    PatchAppBundle -->|uses| UberApkSignerTool
```

Sources: [src/utils/download-tool.ts]()

## Tool Download and Caching System

APK-MITM uses a centralized system for downloading and caching external tools. This ensures that tools are only downloaded once and stored locally for future use, improving performance and allowing offline operation once tools have been cached.

### Download Process

When APK-MITM needs a specific external tool, it checks if the tool is already in the cache. If not, it downloads the tool and stores it in a platform-specific cache directory.

```mermaid
flowchart TD
    A["Start Tool Download"] --> B{"Is Tool Cached?"}
    B -->|"Yes"| C["Skip Download (Use Cached)"]
    B -->|"No"| D["Create Cache Directory"]
    D --> E["Download to Temporary File"]
    E --> F["Rename to Final Filename"]
    C --> G["End: Tool Ready"]
    F --> G
```

Sources: [src/utils/download-tool.ts:12-22](), [src/utils/download-tool.ts:24-50]()

### Cache Location

Tools are cached in a platform-specific directory determined by the `env-paths` library:
- On Windows: `%LOCALAPPDATA%\apk-mitm\Cache`
- On macOS: `~/Library/Caches/apk-mitm`
- On Linux: `~/.cache/apk-mitm`

Sources: [src/utils/download-tool.ts:10]()

## Download Task Creation

APK-MITM uses the Listr library for task management. The `createToolDownloadTask` function creates a Listr task for downloading a specific tool version.

```javascript
// Example usage
const downloadTask = createToolDownloadTask({
  name: 'apktool',
  version: {
    name: '2.6.1',
    downloadUrl: 'https://example.com/apktool-2.6.1.jar'
  }
});
```

The download task includes:
1. A title indicating what tool is being downloaded
2. A task function that checks if the tool has a download URL
3. Logic to generate a filename based on the tool name and version
4. A call to `downloadCachedFile` to handle the actual download

Sources: [src/utils/download-tool.ts:12-22]()

## Cached File Download Process

The `downloadCachedFile` function handles the actual process of downloading and caching a tool:

```mermaid
sequenceDiagram
    participant Task as "Listr Task"
    participant DownloadFn as "downloadCachedFile"
    participant FS as "File System"
    participant Download as "downloadFile Utility"
    
    Task->>DownloadFn: "Call with URL and filename"
    DownloadFn->>DownloadFn: "Construct cached path"
    DownloadFn->>FS: "Check if file exists"
    alt "File exists"
        FS-->>DownloadFn: "Yes"
        DownloadFn->>Task: "Skip download"
    else "File doesn't exist"
        FS-->>DownloadFn: "No"
        DownloadFn->>FS: "Create cache directory"
        DownloadFn->>Download: "Download to temp file"
        Download-->>DownloadFn: "Download complete"
        DownloadFn->>FS: "Rename temp file to final name"
    end
```

The download process includes:
1. Checking if the tool is already cached
2. Creating the cache directory if needed
3. Downloading to a temporary file to prevent corruption
4. Renaming to the final filename once download is complete

Sources: [src/utils/download-tool.ts:24-50]()

## Tool Version Management

Each tool has version information including a name and download URL. This allows APK-MITM to support specific versions of external tools and update them as needed.

```javascript
// Example tool version configuration
const toolVersion = {
  name: '2.6.1',
  downloadUrl: 'https://example.com/apktool-2.6.1.jar'
};
```

If a tool has no download URL (indicated by `!tool.version.downloadUrl`), the system assumes a custom version is being used and skips the download process.

Sources: [src/utils/download-tool.ts:14-16]()

## Integration with Main System

The tool management system integrates with the rest of APK-MITM through a series of steps:

```mermaid
flowchart TD
    A["Start APK-MITM"] --> B["Check Required Tools"]
    B --> C{"All Tools Available?"}
    C -->|"Yes"| D["Proceed with APK Patching"]
    C -->|"No"| E["Create Download Tasks"]
    E --> F["Execute Download Tasks"]
    F --> D
    
    subgraph "Tool Management System"
    E
    F
    end
    
    subgraph "APK Patching System"
    D
    end
```

This integration ensures that the necessary tools are always available when needed, without requiring the user to manually download and install them.

Sources: [src/utils/download-tool.ts:12-22]()

## Accessing Cached Tools

The `getCachedPath` function allows other parts of the system to locate cached tools:

```javascript
// Example usage
const toolPath = getCachedPath('apktool-2.6.1.jar');
// Returns full path to the cached tool file
```

This function joins the platform-specific cache directory path with the provided filename to create a complete path to the cached tool. Tool classes (Apktool, UberApkSigner) use this function to locate their JAR files.

Sources: [src/utils/download-tool.ts:52-54]()

## Implementation Details

### File Downloading

The tool download process uses a utility function called `downloadFile` which is imported from `./download-file`. This function handles the actual HTTP request to download the tool and provides progress information during the download.

The download process uses a temporary file (with `.dl` extension) to prevent corruption in case the download is interrupted. Once the download completes, the temporary file is renamed to the final filename.

```
// Download flow
1. Create temporary file: apktool-2.6.1.jar.dl
2. Download content to temporary file
3. Rename to final file: apktool-2.6.1.jar
```

Sources: [src/utils/download-tool.ts:40-48]()

### Process Observation

During download, the system uses `observeAsync` to report progress information. This allows the UI to display progress updates to the user. In non-TTY environments, verbose progress information is suppressed.

Sources: [src/utils/download-tool.ts:29-49]()

## Summary

The Tool Management system is a critical component of APK-MITM that:

1. Transparently manages dependencies on external Java tools
2. Provides on-demand downloading of required tools
3. Implements efficient caching to avoid redundant downloads
4. Ensures tool availability to the core APK patching processes

This system allows users to start using APK-MITM without needing to manually locate and install the required external tools, simplifying the user experience and ensuring consistent tool versions.

Sources: [src/utils/download-tool.ts]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/tool.ts](src/tools/tool.ts)
- [src/utils/download-file.ts](src/utils/download-file.ts)
- [src/utils/fs.ts](src/utils/fs.ts)
- [src/utils/observe-listr.ts](src/utils/observe-listr.ts)
- [src/utils/observe-process.ts](src/utils/observe-process.ts)

</details>



The APK-MITM codebase includes a collection of utility modules that provide essential support functions used throughout the application. These utilities abstract common operations such as file system management, process observation, and external tool management to promote code reuse and maintainability.

This document covers the utility layer of APK-MITM, focusing on three main areas:
- Process and task observation utilities
- File system operation wrappers
- Tool download and caching mechanisms

For information about how these utilities are used in the APK patching process, see [APK Patching Process](#3.2). For details on external tool integration, see [External Tool Integration](#5).

## Utility Architecture Overview

```mermaid
graph TD
    subgraph "Utility Layer"
        FS["File System Operations<br>(fs.ts)"]
        OP["Process Observation<br>(observe-process.ts)"]
        OL["Listr Observation<br>(observe-listr.ts)"]
        DF["File Download<br>(download-file.ts)"]
        DT["Tool Download<br>(download-tool.ts)"]
        OA["Async Observation<br>(observe-async.ts)"]
    end

    subgraph "Core System"
        CLI["Command Line Interface"]
        APK["APK Patching"]
        Bundle["App Bundle Handling"]
    end

    subgraph "Tool Management"
        Tool["Tool Base Class"]
        Apktool["Apktool"]
        Signer["UberApkSigner"]
    end

    OP --> OA
    OP --> FS
    OL --> CLI
    OP --> CLI
    FS --> APK
    FS --> Bundle
    DF --> DT
    DT --> Tool
    Tool --> Apktool
    Tool --> Signer
```

Sources: [src/utils/fs.ts](), [src/utils/observe-process.ts](), [src/utils/observe-listr.ts](), [src/utils/download-file.ts](), [src/tools/tool.ts]()

## File System Operations

APK-MITM uses a set of Promise-based file system operations to simplify asynchronous file handling. The `fs.ts` utility module wraps Node.js's native file system functions to provide a consistent Promise-based API throughout the codebase.

```mermaid
classDiagram
    class FSUtilities {
        +createWriteStream(path)
        +readFile(path, options?)
        +writeFile(path, data, options?)
        +copyFile(src, dest, flags?)
        +exists(path)
        +unlink(path)
        +rename(oldPath, newPath)
        +mkdir(path, options?)
        +rm(path, options?)
        +stat(path)
    }

    class NodeFS {
        +fs.createWriteStream()
        +fs.readFile()
        +fsp.writeFile()
        +fsp.copyFile()
        +fs.exists()
        +fsp.unlink()
        +fsp.rename()
        +fsp.mkdir()
        +fsp.rm()
        +fsp.stat()
    }

    FSUtilities --> NodeFS : wraps
```

The module exposes the following file operations:

| Function | Purpose | Async |
|----------|---------|-------|
| `createWriteStream` | Creates a writable stream for files | No |
| `readFile` | Reads a file's contents | Yes |
| `writeFile` | Writes data to a file | Yes |
| `copyFile` | Copies a file from source to destination | Yes |
| `exists` | Checks if a file exists | Yes |
| `unlink` | Deletes a file | Yes |
| `rename` | Renames/moves a file | Yes |
| `mkdir` | Creates a directory | Yes |
| `rm` | Removes a file or directory | Yes |
| `stat` | Gets file information | Yes |

Sources: [src/utils/fs.ts:1-15]()

## Process and Task Observation

APK-MITM employs a reactive programming approach for monitoring processes and tasks, using Observable patterns to track and report execution progress.

### Process Observation

The `observe-process.ts` utility provides a function for wrapping external child processes in an Observable that emits process output. This allows the application to stream and log process output in real-time.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant OP as "observeProcess()"
    participant OA as "observeAsync()"
    participant FS as "File System"
    participant Proc as "Child Process"
    
    Client->>OP: observeProcess(childProcess, logName)
    OP->>OA: observeAsync(callback)
    OA-->>Client: Return Observable
    
    activate OP
    OP->>FS: mkdir('logs')
    OP->>FS: createWriteStream(logFileName)
    
    OP->>Proc: Register stdout listener
    OP->>Proc: Register stderr listener
    
    Proc-->>OP: stdout data
    OP-->>Client: Emit log message
    OP->>FS: Write to log file
    
    Proc-->>OP: stderr data
    OP->>FS: Write to log file
    
    alt Process succeeds
        Proc-->>OP: Process completes
        OP-->>Client: Complete Observable
    else Process fails
        Proc-->>OP: Process error
        OP->>FS: Rename log to .failed.log
        OP-->>Client: Emit error
    end
    
    OP->>FS: Close log stream
    deactivate OP
```

Key features of the process observation utility:
- Creates a structured log directory
- Streams and logs all process output (stdout and stderr)
- Renames log files to `.failed.log` when processes fail
- Returns an Observable for reactive progress monitoring

Sources: [src/utils/observe-process.ts:1-33]()

### Listr Task Observation

The `observe-listr.ts` utility provides functionality to observe and report on the progress of Listr task lists. This is especially useful for integrations where APK-MITM's output needs to be redirected from the standard output.

```mermaid
classDiagram
    class observeListr {
        +function(listr: Listr): Observable~string~
    }
    
    class ObservableRenderer {
        -subscriber: Subscriber~string~
        -tasks: ReadonlyArray~ListrTaskObject~
        +constructor(tasks)
        +render()
        +end(error)
        +static nonTTY: boolean
    }
    
    class Listr {
        +setRenderer()
        +run()
    }
    
    observeListr --> ObservableRenderer : creates
    observeListr --> Listr : configures
    ObservableRenderer --> "Subscriber" : emits to
```

The `observeListr` function:
1. Takes a Listr task list as input
2. Sets a custom renderer (ObservableRenderer) that redirects output to an Observable
3. Runs the task list and reports progress through the Observable
4. Handles task state changes and error reporting

Sources: [src/utils/observe-listr.ts:1-62]()

## Tool Download and Caching

APK-MITM requires external tools like Apktool and UberApkSigner to function. The utility modules for downloading and caching these tools ensure they're available when needed.

### File Download Utility

The `download-file.ts` utility provides a function to download files from URLs with progress reporting:

```mermaid
flowchart TD
    Start["downloadFile(url, path)"] --> CreateObs["Create Observable"]
    CreateObs --> HTTPGet["HTTPS GET request"]
    
    HTTPGet --> CheckStatus{"Status code = 200?"}
    CheckStatus -->|No| Error["Emit error"]
    CheckStatus -->|Yes| Setup["Setup file stream"]
    
    Setup --> Extract["Extract content length"]
    Extract --> Progress["Calculate & report progress"]
    Progress --> Pipe["Pipe response to file"]
    
    Pipe --> DataEvent["On data chunk"]
    DataEvent --> UpdateProgress["Update progress"]
    UpdateProgress --> Report["Emit progress message"]
    Report --> DataEvent
    
    Pipe --> ErrorEvent["On error"]
    ErrorEvent --> EmitError["Emit error"]
    
    Pipe --> CloseEvent["On close"]
    CloseEvent --> Complete["Complete Observable"]

```

Key features:
- Follows HTTP redirects automatically
- Reports download progress as percentage and bytes
- Creates a writable file stream for the target path
- Handles network errors gracefully

Sources: [src/utils/download-file.ts:1-50]()

### Tool Caching System

The tool caching system (referenced in `tool.ts`) provides a mechanism for downloading and caching external tools. The abstract `Tool` class uses the `getCachedPath` function to determine where tool JAR files are stored.

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        #abstract name: string
        #abstract version: ToolVersion
        #jarPath(): string
    }
    
    class ToolVersion {
        <<interface>>
        +name: string
        +downloadUrl?: string
    }
    
    class DownloadTool {
        +getCachedPath(filename): string
        +downloadToolIfNeeded(url, filename): Observable
    }
    
    Tool --> ToolVersion : uses
    Tool --> DownloadTool : uses getCachedPath()
```

The tool caching system:
1. Defines a common interface for all external tools
2. Provides a standard way to reference tool JAR files
3. Downloads tools only when needed
4. Caches tools to avoid redundant downloads

Sources: [src/tools/tool.ts:1-16]()

## Integration with Other Components

The utility layer provides essential services to the rest of the APK-MITM system. The diagram below illustrates how these utilities are integrated with other components:

```mermaid
graph TD
    subgraph "Core Components"
        CLI["Command Line Interface"]
        APK["APK Patching"]
        Bundle["App Bundle Handling"]
        Patch["Patching Tasks"]
    end
    
    subgraph "Tool Management"
        Apktool["Apktool"]
        Signer["UberApkSigner"]
    end
    
    subgraph "Utility Layer"
        FS["File System (fs.ts)"]
        OP["Process Observation (observe-process.ts)"]
        OL["Listr Observation (observe-listr.ts)"]
        DL["Download Utilities"]
    end
    
    CLI -->|Uses| OL
    CLI -->|Configures| APK
    CLI -->|Configures| Bundle
    
    APK -->|Uses| FS
    APK -->|Uses| OP
    APK -->|Uses| Apktool
    APK -->|Uses| Signer
    
    Bundle -->|Uses| APK
    Bundle -->|Uses| FS
    
    Patch -->|Uses| FS
    
    Apktool -->|Uses| OP
    Signer -->|Uses| OP
    
    Apktool -->|Downloaded by| DL
    Signer -->|Downloaded by| DL
```

The utilities provide several key integration points:
- **File System Operations**: Used throughout the codebase for reading/writing configuration files, APK contents, and logs
- **Process Observation**: Used to monitor and log external tool execution (Apktool, UberApkSigner)
- **Listr Observation**: Used by the CLI to provide structured progress information
- **Download Utilities**: Used to acquire and manage external tool dependencies

Sources: [src/utils/fs.ts](), [src/utils/observe-process.ts](), [src/utils/observe-listr.ts](), [src/utils/download-file.ts]()

---

# Page: Process and Task Observation

# Process and Task Observation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/tool.ts](src/tools/tool.ts)
- [src/utils/download-file.ts](src/utils/download-file.ts)
- [src/utils/observe-listr.ts](src/utils/observe-listr.ts)
- [src/utils/observe-process.ts](src/utils/observe-process.ts)

</details>



This document covers the process and task observation subsystem of APK-MITM, which provides utilities for monitoring, logging, and reporting the progress of external processes and task lists. These utilities are critical for tracking the execution of external tools like Apktool and UberApkSigner, as well as providing feedback to users during lengthy operations.

For information about file system operations, see [File System Operations](#6.2).

## Overview

The Process and Task Observation subsystem consists of two main components:

1. **Process Observation**: Monitors external child processes, captures their output, and creates log files
2. **Task List Observation**: Observes task lists (using the Listr library) and reports their progress

Both components use RxJS Observables to stream progress information back to the caller, enabling real-time feedback in both CLI and programmatic contexts.

```mermaid
graph TD
    subgraph "Process Observation"
        observeProcess["observeProcess()"] -->|"creates"| ProcessObservable["Observable&lt;string&gt;"]
        ExternalProcess["ExecaChildProcess"] -->|"monitored by"| observeProcess
        observeProcess -->|"creates"| LogFiles["Log Files"]
    end
    
    subgraph "Task List Observation"
        observeListr["observeListr()"] -->|"creates"| ListrObservable["Observable&lt;string&gt;"]
        ListrTasks["Listr Tasks"] -->|"monitored by"| observeListr
        observeListr -->|"uses"| ObservableRenderer["ObservableRenderer"]
    end
    
    CallingCode["Calling Code"] -->|"subscribes to"| ProcessObservable
    CallingCode -->|"subscribes to"| ListrObservable
```

Sources: [src/utils/observe-process.ts:7-33](), [src/utils/observe-listr.ts:14-20]()

## Process Observation

The process observation component monitors external child processes (created using the `execa` library) and captures their standard output and error streams. It creates log files for debugging purposes and provides an Observable stream of the standard output for real-time progress reporting.

### observeProcess Function

The `observeProcess` function is the main entry point for process observation. It takes an `ExecaChildProcess` instance and a log name, and returns an Observable that emits log messages.

```mermaid
sequenceDiagram
    participant Caller
    participant observeProcess
    participant observeAsync
    participant ExecaProcess
    participant LogFile

    Caller->>observeProcess: observeProcess(process, logName)
    observeProcess->>observeAsync: observeAsync(async log => {...})
    observeAsync-->>observeProcess: Observable<string>
    observeProcess-->>Caller: Observable<string>
    
    Note over Caller: Subscribes to Observable
    
    observeProcess->>LogFile: Create log file
    ExecaProcess->>observeProcess: stdout data
    observeProcess->>Caller: Emit log message
    observeProcess->>LogFile: Write log data
    
    ExecaProcess->>observeProcess: stderr data
    observeProcess->>LogFile: Write log data
    
    alt Process succeeds
        ExecaProcess->>observeProcess: Process completed
        observeProcess->>LogFile: Close log file
        observeProcess->>Caller: Complete Observable
    else Process fails
        ExecaProcess->>observeProcess: Process error
        observeProcess->>LogFile: Rename to .failed.log
        observeProcess->>LogFile: Close log file
        observeProcess->>Caller: Error Observable
    end
```

Sources: [src/utils/observe-process.ts:7-33]()

The `observeProcess` function:

1. Creates a log directory if it doesn't exist
2. Creates a log file with the provided name
3. Attaches event listeners to the process's stdout and stderr streams
4. Pipes stdout and stderr to the log file
5. Emits stdout lines to the Observable subscriber
6. Renames the log file to `.failed.log` if the process fails
7. Closes the log file when the process completes

### Usage Example

Process observation is commonly used when executing external tools like Apktool and UberApkSigner. Here's a conceptual example of how it might be used:

```
const process = execa('java', ['-jar', apktoolPath, ...args])
const observable = observeProcess(process, 'apktool-decode')

observable.subscribe(
  message => console.log(message),
  error => console.error('Process failed:', error),
  () => console.log('Process completed successfully')
)
```

Sources: [src/utils/observe-process.ts:7-33]()

## Task List Observation

The task list observation component provides a way to monitor and report on the progress of task lists created with the Listr library. This is particularly useful for tracking multi-step operations in APK-MITM, such as patching an APK file.

### observeListr Function

The `observeListr` function takes a Listr instance, runs it, and returns an Observable that emits progress messages.

```mermaid
flowchart TD
    subgraph "observeListr Function"
        A["observeListr(listr)"] -->|"1. Sets renderer"| B["listr.setRenderer(ObservableRenderer)"]
        B -->|"2. Runs tasks"| C["listr.run()"]
        A -->|"3. Returns"| D["Observable&lt;string&gt;"]
    end
    
    subgraph "ObservableRenderer Class"
        E["constructor(tasks)"] -->|"Stores reference to"| F["subscriber"]
        G["render()"] -->|"For each task"| H["Listen to task events"]
        H -->|"On STATE event"| I["Report task status"]
        H -->|"On DATA event"| J["Report task data"]
        K["end(error)"] -->|"If error"| L["subscriber.error()"]
        K -->|"If success"| M["subscriber.complete()"]
    end
    
    D -->|"Passes subscriber via"| N["latestSubscriber variable"]
    N -->|"Used by"| F
```

Sources: [src/utils/observe-listr.ts:14-62]()

The `observeListr` function works by:

1. Creating an Observable that receives a subscriber
2. Storing the subscriber in a shared variable (`latestSubscriber`)
3. Setting a custom renderer (`ObservableRenderer`) on the Listr instance
4. Running the Listr tasks
5. The `ObservableRenderer` captures task progress and emits it to the subscriber

### ObservableRenderer

The `ObservableRenderer` class is a custom renderer for Listr that redirects task progress to an Observable.

It:
1. Connects to the subscriber provided by `observeListr`
2. Subscribes to events from each task
3. Emits progress messages for pending tasks
4. Emits data from tasks
5. Completes the Observable when all tasks are done or emits an error if a task fails

### Usage Example

Task list observation is used to report progress of complex operations that involve multiple steps. Here's a conceptual example:

```
const tasks = new Listr([
  {
    title: 'Decoding APK',
    task: () => decodeApk(options)
  },
  {
    title: 'Patching manifest',
    task: () => patchManifest(options)
  }
])

const observable = observeListr(tasks)

observable.subscribe(
  message => console.log(message),
  error => console.error('Tasks failed:', error),
  () => console.log('All tasks completed successfully')
)
```

Sources: [src/utils/observe-listr.ts:14-62]()

## Integration with APK-MITM

The Process and Task Observation utilities are integrated with various components of APK-MITM to provide monitoring and logging capabilities throughout the system.

```mermaid
graph TD
    subgraph "APK-MITM Components"
        CLI["CLI Interface"]
        Tools["External Tools"]
        ApkPatch["APK Patching"]
        AppBundle["App Bundle Patching"]
    end
    
    subgraph "Process and Task Observation"
        observeProcess["observeProcess()"]
        observeListr["observeListr()"]
    end
    
    Tools -->|"Uses for tool execution"| observeProcess
    CLI -->|"Uses for progress reporting"| observeListr
    ApkPatch -->|"Uses for multi-step operations"| observeListr
    AppBundle -->|"Uses for multi-step operations"| observeListr
    
    observeProcess -->|"Creates"| Logs["Log Files"]
    observeListr -->|"Reports"| Progress["Progress Messages"]
    
    Logs -->|"Help with"| Debugging["Debugging"]
    Progress -->|"Displayed in"| UserInterface["User Interface"]
```

Sources: [src/utils/observe-process.ts:7-33](), [src/utils/observe-listr.ts:14-62]()

### Tool Execution Monitoring

External tools like Apktool and UberApkSigner are executed as child processes, and their output is monitored using `observeProcess`. This allows APK-MITM to:

1. Capture tool output for debugging purposes
2. Provide real-time feedback to users
3. Detect and handle tool execution failures

### Task Progress Reporting

Complex operations like patching an APK file involve multiple steps, which are represented as Listr tasks. The `observeListr` utility allows APK-MITM to track and report progress of these operations.

## Technical Details

### Process Observation Technical Flow

The following table illustrates the technical flow of data in the Process Observation component:

| Step | Function/Method | Description |
|------|----------------|-------------|
| 1 | `observeProcess(process, logName)` | Called with an ExecaChildProcess and a log name |
| 2 | `observeAsync(async log => {...})` | Creates an Observable using a helper function |
| 3 | `fs.mkdir('logs', { recursive: true })` | Creates a log directory if it doesn't exist |
| 4 | `fs.createWriteStream(fileName)` | Creates a write stream for the log file |
| 5 | `process.stdout!.on('data', handler)` | Attaches a handler to the process's stdout |
| 6 | `log(data.toString().trim())` | Emits stdout lines to the Observable |
| 7 | `stream.write(data)` | Writes stdout data to the log file |
| 8 | `process.stderr!.on('data', handler)` | Attaches a handler to the process's stderr |
| 9 | `await process` | Waits for the process to complete |
| 10 | `fs.rename(fileName, failedFileName)` | Renames the log file if the process fails |
| 11 | `stream.close()` | Closes the log file |

Sources: [src/utils/observe-process.ts:7-33]()

### Task Observation Technical Flow

The following table illustrates the technical flow of data in the Task Observation component:

| Step | Function/Method | Description |
|------|----------------|-------------|
| 1 | `observeListr(listr)` | Called with a Listr instance |
| 2 | `new Observable(subscriber => {...})` | Creates a new Observable |
| 3 | `latestSubscriber = subscriber` | Stores the subscriber in a shared variable |
| 4 | `listr.setRenderer(ObservableRenderer)` | Sets a custom renderer on the Listr instance |
| 5 | `listr.run()` | Runs the Listr tasks |
| 6 | `ObservableRenderer.constructor(tasks)` | Creates the renderer with the tasks |
| 7 | `task.subscribe(event => {...})` | Subscribes to events from each task |
| 8 | `this.subscriber.next(message)` | Emits progress messages to the Observable |
| 9 | `this.subscriber.error(error)` | Emits an error if a task fails |
| 10 | `this.subscriber.complete()` | Completes the Observable when all tasks are done |

Sources: [src/utils/observe-listr.ts:14-62]()

## Use Cases

The Process and Task Observation subsystem is used in several key scenarios in APK-MITM:

1. **Tool Execution**: Monitoring the execution of external tools like Apktool and UberApkSigner
2. **Multi-step Operations**: Tracking progress of complex operations like patching an APK
3. **File Downloads**: Reporting progress when downloading tools or resources
4. **Debugging**: Capturing logs for troubleshooting

By providing a consistent way to monitor processes and tasks, this subsystem enables APK-MITM to offer better user feedback and simplifies error handling and debugging.

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/fs.ts](src/utils/fs.ts)

</details>



## Purpose and Scope

This document describes the file system utility functions used throughout the APK-MITM tool. These utilities provide a streamlined interface for common file system operations such as reading, writing, copying, and managing files and directories during the APK patching process. The file system operations are fundamental to many core functions within APK-MITM, including manipulation of APK contents, integration of security configurations, and management of certificates.

For information about how tools are downloaded and cached, see [Tool Download and Caching](#6.3).

## File System Utility Overview

APK-MITM implements a thin wrapper around Node.js's native file system functions to provide consistent promise-based interfaces for file operations. These utilities are exposed through a centralized module that is imported by other components that need to interact with the file system.

```mermaid
graph TD
    subgraph "Node.js File System Modules"
        NodeFS["fs module"]
        NodeFSP["fs.promises module"]
    end
    
    subgraph "APK-MITM File System Utilities"
        FSUtils["fs.ts Utility Module"]
    end
    
    NodeFS -->|"wrapped via promisify"| FSUtils
    NodeFSP -->|"direct export"| FSUtils
    
    FSUtils -->|"exports"| ReadOps["Read Operations
    - readFile
    - exists
    - stat"]
    
    FSUtils -->|"exports"| WriteOps["Write Operations
    - writeFile
    - createWriteStream"]
    
    FSUtils -->|"exports"| FileManagement["File Management
    - copyFile
    - unlink (delete)
    - rename
    - mkdir
    - rm"]
```

Sources: [src/utils/fs.ts:1-14]()

## Available File Operations

The file system utility module provides the following operations:

| Function | Purpose | Implementation Source |
|----------|---------|----------------------|
| `createWriteStream` | Creates a writable stream for a file | Direct export from fs |
| `readFile` | Reads a file asynchronously | Promisified fs.readFile |
| `writeFile` | Writes data to a file asynchronously | fs.promises |
| `copyFile` | Copies a file from one location to another | fs.promises |
| `exists` | Checks if a file or directory exists | Promisified fs.exists |
| `unlink` | Deletes a file | fs.promises |
| `rename` | Renames a file or moves it to a different location | fs.promises |
| `mkdir` | Creates a directory | fs.promises |
| `rm` | Removes files or directories | fs.promises |
| `stat` | Gets information about a file | fs.promises |

Sources: [src/utils/fs.ts:5-14]()

## Integration with APK-MITM Components

The file system utilities are used throughout the APK-MITM system by various components that need to perform file operations during the APK patching process.

```mermaid
flowchart LR
    FSUtils["fs.ts Utility Module"]
    
    subgraph "Core Patching Tasks"
        ModifyManifest["ModifyManifest
        - Read/write manifest XML"]
        CreateNetSec["CreateNetSecConfig
        - Create XML config files"]
        DisablePinning["DisableCertificatePinning
        - Modify smali files"]
        CopyCert["CopyCertificateFile
        - Copy cert to APK resources"]
    end
    
    FSUtils -->|"readFile/writeFile"| ModifyManifest
    FSUtils -->|"writeFile/mkdir"| CreateNetSec
    FSUtils -->|"readFile/writeFile"| DisablePinning
    FSUtils -->|"copyFile/exists"| CopyCert
    
    subgraph "Tool Management"
        ToolDownload["Tool Download
        - Save downloaded tools"]
        ToolExecution["Tool Execution
        - Read/write temp files"]
    end
    
    FSUtils -->|"createWriteStream/mkdir"| ToolDownload
    FSUtils -->|"readFile/writeFile"| ToolExecution
    
    subgraph "APK Processes"
        DecodeAPK["Decode APK
        - Extract APK contents"]
        EncodeAPK["Encode APK
        - Rebuild patched APK"]
        BundleHandling["App Bundle Handling
        - Extract/repack bundles"]
    end
    
    FSUtils -->|"mkdir/exists"| DecodeAPK
    FSUtils -->|"rename/stat"| EncodeAPK
    FSUtils -->|"mkdir/rm"| BundleHandling
```

Sources: [src/utils/fs.ts:1-14]()

## Implementation Details

The file system utilities module is implemented as a lightweight abstraction over Node.js's file system APIs. It provides a consistent promise-based interface, which simplifies asynchronous file operations across the codebase.

### Promisification Pattern

For compatibility and consistency, some callback-based functions from the `fs` module are converted to promise-based functions using Node.js's `util.promisify`:

```mermaid
sequenceDiagram
    participant App as "APK-MITM Component"
    participant FSUtils as "fs.ts Utils"
    participant Promisify as "util.promisify"
    participant NodeFS as "Node.js fs module"
    participant NodeFSP as "Node.js fs.promises"
    
    App->>FSUtils: Import file system utilities
    App->>FSUtils: Call readFile(path)
    FSUtils->>Promisify: Wrapped fs.readFile
    Promisify->>NodeFS: Convert callback to promise
    NodeFS-->>Promisify: Return promisified function
    Promisify-->>FSUtils: Return promise-based function
    
    App->>FSUtils: Call writeFile(path, data)
    FSUtils->>NodeFSP: Direct call to fs.promises.writeFile
    NodeFSP-->>FSUtils: Return promise
    FSUtils-->>App: Return promise
```

Sources: [src/utils/fs.ts:3-6]()

### Direct Exports vs Promisified Functions

The module uses two different approaches for exporting file system functions:

1. **Direct exports** from the `fs` module (e.g., `createWriteStream`)
2. **Promisified versions** of callback-based `fs` functions (e.g., `readFile`, `exists`)
3. **Direct exports** from the `fs.promises` module (e.g., `writeFile`, `copyFile`)

This approach provides a unified, promise-based API while minimizing transformation overhead.

## Common Usage Patterns

The file system utilities are typically used in the following patterns throughout the APK-MITM codebase:

### Reading and Writing Files

File reading and writing is commonly used for manipulating APK contents, such as modifying the AndroidManifest.xml file, creating network security configurations, and patching smali files to disable certificate pinning.

### File Existence Checking

Before performing operations on files or directories, the codebase often checks for their existence using the `exists` function to implement proper error handling and conditional logic.

### Directory Management

Creating, checking, and removing directories is essential for the APK decoding and encoding process, as well as for managing temporary files and tool downloads.

### File Copying

Copying files is primarily used for integrating certificates into the patched APK and for creating backups during critical operations.

## Error Handling Considerations

When using these file system utilities, error handling is crucial since file operations can fail due to various reasons including:
- Insufficient permissions
- Non-existent files or directories
- Disk space limitations
- File locking issues

Components that use these utilities should implement appropriate try-catch blocks to handle potential errors gracefully.

Sources: [src/utils/fs.ts:1-14]()

---

# Page: Tool Download and Caching

# Tool Download and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/download-tool.ts](src/utils/download-tool.ts)

</details>



This document explains how APK-MITM manages the downloading and caching of external tools like Apktool and UberApkSigner. It covers the mechanisms for efficiently handling tool dependencies, preventing unnecessary downloads, and ensuring file integrity during the download process.

For information about how these tools are integrated into the patching process, see [External Tool Integration](#5) and [Tool Management](#5.3).

## Purpose and Functionality

The tool download and caching system serves to:

1. Download required external tools automatically when needed
2. Cache tools locally to avoid repeated downloads
3. Manage the versioning of external dependencies
4. Ensure file integrity during the download process
5. Provide a consistent interface for tool access throughout the application

## System Architecture

The tool download and caching system is implemented with a modular architecture that leverages platform-specific cache locations and integrates with the task monitoring system.

```mermaid
flowchart TD
    A["createToolDownloadTask()"] --> B["Check if Tool\nNeeds Download"]
    B -->|"Already cached"| C["Skip Download"]
    B -->|"Not cached"| D["downloadCachedFile()"]
    D --> E["Ensure Cache\nDirectory Exists"]
    E --> F["Download to\nTemporary File"]
    F --> G["Rename to\nFinal Filename"]
    
    H["getCachedPath()"] --> I["Return Path\nin Cache Directory"]
    
    J["Tool Object"] --> A
    A --> K["Listr Task"]
    D --> L["observeAsync()"]
    L --> M["downloadFile()"]
```

Sources: [src/utils/download-tool.ts:12-22](), [src/utils/download-tool.ts:24-50](), [src/utils/download-tool.ts:52-54]()

## Cache Directory Management

APK-MITM uses platform-specific cache directories to store downloaded tool JAR files. This ensures appropriate file storage according to operating system conventions.

```mermaid
graph TD
    A["envPaths('apk-mitm')"] --> B["Platform-Specific\nCache Directory"]
    B --> C["Windows:\n%LOCALAPPDATA%\\apk-mitm\\Cache"]
    B --> D["macOS:\n~/Library/Caches/apk-mitm"]
    B --> E["Linux:\n~/.cache/apk-mitm"]
    
    F["Tool JAR Files"] --> G["apktool-2.6.1.jar"]
    F --> H["uber-apk-signer-1.2.1.jar"]
    
    B --- F
```

Sources: [src/utils/download-tool.ts:3-10]()

## Tool Download Process

The tool download process follows a careful workflow to ensure reliability and prevent file corruption.

### Download Workflow

```mermaid
sequenceDiagram
    participant CLI as "APK-MITM CLI"
    participant DL as "Download System"
    participant FS as "File System"
    participant Internet as "Internet"
    
    CLI->>DL: "createToolDownloadTask(tool)"
    DL->>FS: "Check if tool exists in cache"
    
    alt Tool already cached
        FS->>DL: "File exists"
        DL->>CLI: "Skip download (task.skip())"
    else Tool needs download
        FS->>DL: "File doesn't exist"
        DL->>FS: "Create cache directory if needed"
        DL->>Internet: "Request tool download"
        Internet->>DL: "Stream file data"
        DL->>FS: "Write to temporary file (.dl)"
        DL->>FS: "Rename temporary file to final name"
        DL->>CLI: "Download complete"
    end
```

Sources: [src/utils/download-tool.ts:12-50]()

## Code Implementation Details

### Creating a Tool Download Task

The system uses the `createToolDownloadTask` function to generate a Listr task that's responsible for downloading a specific tool. This integrates with the task observation system used throughout APK-MITM.

The function takes a `Tool` object, which specifies the tool's name, version, and download URL.

Sources: [src/utils/download-tool.ts:12-22]()

### File Downloading and Caching Logic

The `downloadCachedFile` function handles the core logic of downloading and caching external tools:

1. It first checks if the tool is already cached, skipping the download if it exists
2. Creates the cache directory if it doesn't exist
3. Downloads the file to a temporary location to prevent corruption in case of download failures
4. Renames the temporary file to the final filename once download completes successfully

Special care is taken to handle download progress reporting in both TTY and non-TTY environments.

Sources: [src/utils/download-tool.ts:24-50]()

### Cache Path Resolution

The system uses a consistent naming convention for cached tools based on the tool name and version:

```
${cachePath}/${tool.name}-${tool.version.name}.jar
```

Where `cachePath` is determined by the platform-specific cache directory.

The `getCachedPath` function centralizes this path resolution logic, making it available to other components that need to locate cached tools.

Sources: [src/utils/download-tool.ts:52-54]()

## Integration with Other Systems

The tool download and caching system integrates with several other components of APK-MITM:

```mermaid
graph TD
    A["Tool Download System"] -->|"Uses"| B["File System Utilities"]
    A -->|"Uses"| C["Process Observation"]
    A -->|"Downloads"| D["External Tools"]
    
    E["CLI Interface"] -->|"Initiates tool download"| A
    F["APK Patching"] -->|"Uses downloaded tools"| D
    G["App Bundle Patching"] -->|"Uses downloaded tools"| D
    
    D -->|"Stored in"| H["Cache Directory"]
    A -->|"Manages"| H
```

Sources: [src/utils/download-tool.ts:1-9]()

## File Corruption Prevention

To ensure file integrity, the system employs a two-step download process:

1. Files are downloaded with a temporary `.dl` extension
2. Once the download is complete, the file is renamed to its final name

This approach prevents scenarios where a partially downloaded tool might be mistakenly used, which could lead to unpredictable behavior or errors during the APK patching process.

Sources: [src/utils/download-tool.ts:40-48]()

## Cache Access

The cached tools are accessed by various components through the `getCachedPath` function, which provides a consistent way to resolve the path to a cached tool. This function is exported, allowing other modules to locate cached tools without duplicating path resolution logic.

Sources: [src/utils/download-tool.ts:52-54]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides comprehensive information for developers interested in contributing to the APK-MITM project. It covers the development environment setup, build process, testing approach, and troubleshooting common issues. For information about the system architecture, see [Architecture](#2).

## Development Environment Setup

Before you begin contributing to APK-MITM, you'll need to set up your development environment with the following prerequisites:

- **Node.js**: Version 14 or higher (as specified in package.json)
- **Yarn**: For package management
- **Git**: For version control
- **Java**: Required for running Apktool and UberApkSigner

### Setting Up Your Local Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/shroudedcode/apk-mitm.git
   cd apk-mitm
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Build the project:
   ```bash
   yarn build
   ```

Sources: [package.json:28-30](), [.github/workflows/ci.yml:34-42]()

## Development Workflow

The diagram below illustrates the typical development workflow for APK-MITM:

```mermaid
flowchart TD
    CloneRepo["Clone Repository"] --> InstallDeps["Install Dependencies (yarn)"]
    InstallDeps --> BuildProject["Build Project (tsc)"]
    BuildProject --> MakeChanges["Make Code Changes"]
    MakeChanges --> WatchMode["Run Watch Mode (tsc --watch)"]
    WatchMode --> TestChanges["Test Changes"]
    TestChanges --> FormatCode["Format Code (prettier)"]
    FormatCode --> CommitChanges["Commit Changes"]
    CommitChanges --> CreatePR["Create Pull Request"]
    
    subgraph "LocalDevelopment"
        WatchMode
        TestChanges
        FormatCode
    end
```

### Development Commands

APK-MITM provides several npm scripts to help with development:

| Command | Description |
|---------|-------------|
| `yarn build` | Builds the TypeScript code to JavaScript using tsc |
| `yarn watch` | Watches for changes and rebuilds automatically |
| `yarn format` | Formats code using Prettier |
| `yarn lint` | Checks code formatting with Prettier |
| `yarn test` | Runs the test suite (currently just checks TypeScript compilation) |

Sources: [package.json:16-22]()

## 7.1 Building the Project

APK-MITM is written in TypeScript and compiled to JavaScript. The build process is managed by the TypeScript compiler (tsc) as defined in the project's configuration.

```mermaid
flowchart LR
    TSSource["TypeScript Source (src/)"] --> TSCompiler["TypeScript Compiler (tsc)"]
    TSCompiler --> JSOutput["JavaScript Output (dist/)"]
    TSConfig["tsconfig.json"] --> TSCompiler
    
    subgraph "SourceFiles"
        TSSource
    end
    
    subgraph "BuildConfiguration"
        TSConfig
    end
    
    subgraph "OutputFiles"
        JSOutput
    end
```

### Build Configuration

The TypeScript configuration in `tsconfig.json` specifies:
- ES2018 as the target JavaScript version
- CommonJS module format
- Output directory as "dist"
- Strict type checking enabled

To build the project:

```bash
yarn build
```

For development, you can use watch mode to automatically recompile when files change:

```bash
yarn watch
```

Sources: [package.json:17-19](), [tsconfig.json:1-11]()

## 7.2 Testing and CI/CD

APK-MITM uses GitHub Actions for continuous integration and testing across multiple platforms.

```mermaid
flowchart TD
    GitHubPush["Push to GitHub"] --> GitHubActions["GitHub Actions CI"]
    
    GitHubActions --> LintJob["Lint Job: prettier --check"]
    GitHubActions --> TestJobs["Test Jobs: E2E Tests"]
    
    TestJobs --> LinuxEnv["Linux Environment"]
    TestJobs --> MacOSEnv["macOS Environment"]
    TestJobs --> WindowsEnv["Windows Environment"]
    
    LinuxEnv --> Node14Linux["Node.js 14 on Linux"]
    LinuxEnv --> Node16Linux["Node.js 16 on Linux"]
    MacOSEnv --> Node14MacOS["Node.js 14 on macOS"]
    MacOSEnv --> Node16MacOS["Node.js 16 on macOS"]
    WindowsEnv --> Node14Windows["Node.js 14 on Windows"]
    WindowsEnv --> Node16Windows["Node.js 16 on Windows"]
    
    subgraph "TestProcess"
        BuildPackage["yarn build"] --> DownloadExampleAPK["Download Example APK"]
        DownloadExampleAPK --> PatchExampleAPK["node bin/apk-mitm example.apk"]
    end
    
    Node14Linux --> BuildPackage
    Node16Linux --> BuildPackage
    Node14MacOS --> BuildPackage
    Node16MacOS --> BuildPackage
    Node14Windows --> BuildPackage
    Node16Windows --> BuildPackage
```

### CI/CD Pipeline

The CI pipeline runs on every push and pull request and consists of two main jobs:

1. **Lint Job**: Checks code formatting using Prettier
2. **E2E Test Job**: Runs on three operating systems (Linux, macOS, Windows) and two Node.js versions (14, 16), performing:
   - Building the package
   - Downloading an example APK (Telegram FOSS)
   - Patching the example APK using the built package

This approach ensures that APK-MITM works correctly across different environments.

Sources: [.github/workflows/ci.yml:1-50]()

## Code Structure

The codebase is organized as follows:

```mermaid
graph TD
    SrcDir["src/ TypeScript source"] --> DistDir["dist/ Compiled JavaScript"]
    BinDir["bin/ CLI executable"] --> DistDir
    
    subgraph "DevelopmentFiles"
        SrcDir
        PackageJSON["package.json"]
        TSConfig["tsconfig.json"]
        GithubWorkflows[".github/workflows/ci.yml"]
    end
    
    subgraph "BuildOutput"
        DistDir
    end
    
    subgraph "Distribution"
        BinDir
        DistDir
    end
```

The codebase follows this structure:
- `src/`: Contains the TypeScript source code
- `bin/`: Contains the CLI executable script
- `dist/`: Contains the compiled JavaScript (generated during build)

The `package.json` file specifies that only the `bin` and `dist` directories are included in the published package:

```json
"files": [
  "bin",
  "dist"
]
```

Sources: [package.json:24-27](), [tsconfig.json:3-5]()

## 7.3 Troubleshooting

This section covers common issues you might encounter during development and their solutions.

### Common Build Issues

| Issue | Solution |
|-------|----------|
| TypeScript compilation errors | Ensure Node.js ≥14, try deleting `node_modules` and running `yarn install` again |
| Missing dependencies | Run `yarn install` to ensure all dependencies are installed |
| Watch mode not detecting changes | Restart the watch process with `yarn watch` |

### Testing Issues

| Issue | Solution |
|-------|----------|
| Java errors when running tests | Ensure Java is installed and available in your PATH |
| Permission issues | Check file permissions in your project directory |
| APK patching failures | Make sure you have sufficient disk space and permissions |

### Platform-Specific Issues

| Platform | Common Issues | Solutions |
|----------|---------------|-----------|
| Windows | Path length limitations | Use a shorter path for your project |
| macOS | Permission issues | Ensure appropriate permissions for the project directory |
| Linux | Java version compatibility | Ensure a compatible Java version is installed |

Sources: [.github/workflows/ci.yml:19-32](), [package.json:28-30]()

## Contributing Guidelines

When contributing to APK-MITM, please follow these guidelines:

1. **Code Style**: The project uses Prettier for code formatting. Run `yarn format` before committing.

2. **Pull Requests**: Ensure your PR passes the CI checks. Include a clear description of your changes.

3. **Testing**: Make sure your changes work across different platforms (Windows, macOS, Linux).

4. **Dependencies**: Be cautious when adding new dependencies. Prefer lightweight, well-maintained packages.

Sources: [package.json:20-21](), [.github/workflows/ci.yml:4-17]()

---

# Page: Building the Project

# Building the Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document explains how to set up a development environment and build the APK-MITM project from source code. It is intended for developers who want to contribute to the project or modify it for their own purposes. For installation instructions for end users, see [Installation and Requirements](#1.2).

## Prerequisites

Before you can build APK-MITM, you need to have the following software installed:

- **Node.js**: Version 14 or higher (as specified in the engines field in package.json)
- **npm** or **yarn**: For managing dependencies
- **Git**: For cloning the repository

```mermaid
graph TD
    A["Prerequisites"] --> B["Node.js ≥14"]
    A --> C["npm/yarn"]
    A --> D["Git"]
    B --> E["Development Environment"]
    C --> E
    D --> E
    E --> F["APK-MITM Development"]
```

Sources: [package.json:28-30]()

## Getting the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/niklashigi/apk-mitm.git
cd apk-mitm
```

## Installing Dependencies

After cloning the repository, install the dependencies:

```bash
npm install
# or if you prefer yarn
yarn
```

This will install all the required dependencies listed in the package.json file, including development dependencies needed for building the project.

Sources: [package.json:31-55]()

## Project Structure

The APK-MITM project follows a typical TypeScript project structure:

```mermaid
graph TD
    A["Project Root"] --> B["src/"]
    A --> C["dist/"]
    A --> D["bin/"]
    A --> E["package.json"]
    A --> F["tsconfig.json"]
    
    B --> G["TypeScript Source Files"]
    C --> H["Compiled JavaScript Files"]
    D --> I["apk-mitm Executable"]
    
    G -->|"Compilation (tsc)"| H
```

- **src/**: Contains all the TypeScript source code
- **dist/**: Contains the compiled JavaScript code (generated when building)
- **bin/**: Contains the executable script that serves as the entry point for the command-line interface
- **package.json**: Defines project metadata, dependencies, and scripts
- **tsconfig.json**: TypeScript compiler configuration

Sources: [package.json:3-4](), [package.json:16-22](), [package.json:23-27](), [tsconfig.json:1-11]()

## Building the Project

To build the project, run:

```bash
npm run build
# or with yarn
yarn build
```

This command invokes the TypeScript compiler (`tsc`) which compiles the TypeScript files in the `src/` directory to JavaScript files in the `dist/` directory according to the configuration in `tsconfig.json`.

```mermaid
flowchart LR
    A["TypeScript Files (src/)"] -->|"tsc"| B["JavaScript Files (dist/)"]
    C["tsconfig.json"] -->|"Configures"| D["TypeScript Compiler"]
    D -->|"Executes"| E["Build Process"]
    E -->|"Produces"| B
    E -->|"Generates"| F["Type Definitions (.d.ts)"]
```

Sources: [package.json:17](), [tsconfig.json:2-9]()

## Development Workflow

The project provides several npm scripts to facilitate development:

### Watch Mode

For active development, you can use watch mode which automatically recompiles files when changes are detected:

```bash
npm run watch
# or with yarn
yarn watch
```

### Code Formatting

The project uses Prettier for code formatting. To format all files:

```bash
npm run format
# or with yarn
yarn format
```

### Linting

To check if all files adhere to the formatting standards:

```bash
npm run lint
# or with yarn
yarn lint
```

```mermaid
graph TD
    A["Development Workflow"] --> B["Watch Mode (yarn watch)"]
    A --> C["Format Code (yarn format)"]
    A --> D["Lint Code (yarn lint)"]
    A --> E["Build Project (yarn build)"]
    
    B -->|"Auto-recompiles on changes"| F["Continuous Development"]
    C -->|"Formats code with Prettier"| G["Consistent Code Style"]
    D -->|"Checks code with Prettier"| G
    E -->|"Produces production build"| H["Ready for Testing/Release"]
```

Sources: [package.json:16-22]()

## Project Dependencies

APK-MITM relies on several dependencies to function correctly. These are automatically installed when you run `npm install` or `yarn`.

### Runtime Dependencies

- **@tybys/cross-zip**: For cross-platform ZIP operations
- **chalk**: For colored console output
- **env-paths**: For managing environment paths
- **execa**: For executing child processes
- **follow-redirects**: For HTTP requests with redirect following
- **globby**: For file pattern matching
- **listr**: For terminal task lists
- **rxjs**: For reactive programming
- **tempy**: For creating temporary directories and files
- **xml-js**: For XML parsing and manipulation
- **yargs-parser**: For command-line argument parsing

### Development Dependencies

- Type definitions for various packages
- **prettier**: For code formatting
- **typescript**: For compiling TypeScript to JavaScript

Sources: [package.json:31-55]()

## Build Process Explained

The build process for APK-MITM follows a straightforward TypeScript compilation workflow:

```mermaid
flowchart TB
    A["Source Code (src/)"] --> B["TypeScript Compiler"]
    C["tsconfig.json"] --> B
    B --> D["Compiled JavaScript (dist/)"]
    B --> E["Type Declaration Files (.d.ts)"]
    D --> F["Executable Application"]
    
    subgraph "TypeScript Compilation"
        B
        C
    end
    
    subgraph "Build Artifacts"
        D
        E
    end
```

1. The TypeScript compiler reads the source files from the `src/` directory
2. It compiles them according to the settings in `tsconfig.json`:
   - Target: ES2018
   - Module system: CommonJS
   - Strict type checking
   - Declaration files generation
3. The compiled JavaScript files are placed in the `dist/` directory
4. The executable script in the `bin/` directory points to the main entry point in `dist/index.js`

Sources: [tsconfig.json:2-9](), [package.json:3-4](), [package.json:23-27]()

## Running the Built Application

After building the project, you can run the application directly from the project directory:

```bash
# If you've installed globally
apk-mitm [options]

# If running from the project directory
node ./bin/apk-mitm [options]
# or
./bin/apk-mitm [options]
```

## Troubleshooting Common Build Issues

### TypeScript Compilation Errors

If you encounter TypeScript compilation errors:

1. Make sure you have the correct version of TypeScript installed
2. Check for type errors in your code
3. Ensure your Node.js version is compatible (>=14)

### Missing Dependencies

If you see errors about missing packages:

1. Run `npm install` or `yarn` to ensure all dependencies are installed
2. Check if package-lock.json or yarn.lock has conflicts and consider removing it and reinstalling dependencies

### Execution Permission Issues

If you cannot execute the built application:

```bash
# Add execution permission to the bin script
chmod +x ./bin/apk-mitm
```

## Contributing to the Project

When contributing to the project, follow these best practices:

1. Always format your code using the provided script before committing
2. Ensure all TypeScript files compile without errors
3. Follow the existing code style and architecture
4. Add appropriate type definitions for new functionality

For more information about testing your changes and the CI/CD pipeline, refer to [Testing and CI/CD](#7.2).

Sources: [package.json:16-22](), [tsconfig.json:6-8]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package.json](package.json)

</details>



This document outlines the testing approach and Continuous Integration/Continuous Deployment (CI/CD) processes implemented in the APK-MITM project. It covers the various testing methodologies employed, the CI/CD pipeline configuration, and how these systems ensure code quality and reliability.

For information about building the project locally, see [Building the Project](#7.1).

## Testing Approach

APK-MITM employs a relatively straightforward but effective testing approach that focuses on ensuring the tool works properly across different environments.

### Type Checking as Initial Testing

The primary form of testing in APK-MITM uses TypeScript's static type checking capabilities as a first line of defense against errors. This is reflected in the package.json configuration:

```typescript
"scripts": {
  "test": "tsc",
  // other scripts
}
```

This approach leverages TypeScript's type system to catch potential type-related issues during the build process before they can manifest as runtime errors.

Sources: [package.json:16-22]()

### End-to-End Testing

Rather than using a unit testing framework, APK-MITM employs an end-to-end (E2E) testing approach that verifies the entire patching process works correctly. This approach tests the tool's functionality in a way that closely resembles real-world usage:

1. The project is built from source
2. A real APK file is downloaded (Telegram FOSS)
3. The tool is executed against the APK to verify the patching process completes successfully

This E2E approach tests the complete workflow to ensure the tool functions as expected on different operating systems and Node.js versions.

Sources: [.github/workflows/ci.yml:44-49]()

### Code Quality Checks

APK-MITM also incorporates code quality verification through automated formatting checks using Prettier:

```typescript
"scripts": {
  "format": "prettier --write .",
  "lint": "prettier --check ."
  // other scripts
}
```

These checks ensure consistent code style across the codebase.

Sources: [package.json:16-22]()

## CI/CD Pipeline

The project uses GitHub Actions to implement its CI/CD pipeline. The pipeline is defined in the ci.yml workflow file and runs on every push and pull request.

### CI/CD Workflow

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["Repository Event (Push or PR)"] --> B["Trigger GitHub Actions"]
        B --> C["Run Jobs in Parallel"]
        
        subgraph "Code Formatting Job"
            D["Checkout Repository"] --> E["Setup Node.js 14.x"]
            E --> F["Install Dependencies"]
            F --> G["Run Prettier Check (yarn lint)"]
        end
        
        subgraph "E2E Test Jobs (Matrix)"
            H["Checkout Repository"] --> I["Setup Node.js (14 or 16)"]
            I --> J["Install Dependencies"]
            J --> K["Build Package"]
            K --> L["Download Example APK"]
            L --> M["Run APK-MITM on Example"]
        end
        
        C --> D
        C --> H
    end
```

The CI/CD pipeline consists of two main job types that run in parallel:

1. **Code Formatting Check**: Ensures code adheres to the defined formatting standards
2. **End-to-End Tests**: Verifies the tool works correctly across different operating systems and Node.js versions

Sources: [.github/workflows/ci.yml:1-50]()

### Matrix Testing Strategy

The project implements a matrix testing strategy to ensure the tool functions correctly across various environments:

```mermaid
flowchart TD
    subgraph "Matrix Testing Strategy"
        A["E2E Test Job"] --> B["Operating System Matrix"]
        A --> C["Node.js Version Matrix"]
        
        B --> D["Linux (Ubuntu)"]
        B --> E["macOS"]
        B --> F["Windows"]
        
        C --> G["Node.js 14"]
        C --> H["Node.js 16"]
        
        I["Combination Examples"] --> J["Linux + Node 14"]
        I --> K["macOS + Node 16"]
        I --> L["Windows + Node 14"]
        
        M["fail-fast: false"] --> N["Jobs continue even if others fail"]
    end
```

The matrix strategy creates test jobs for each combination of:
- Operating Systems: Linux, macOS, and Windows
- Node.js versions: 14 and 16

The `fail-fast: false` configuration ensures that all test combinations run to completion even if one fails, providing a complete overview of compatibility issues.

Sources: [.github/workflows/ci.yml:18-31]()

### Platform-Specific Testing

The matrix testing approach is particularly important for APK-MITM because the tool interacts with the file system and external processes, which can behave differently across operating systems. Testing across platforms helps ensure:

1. File path handling works correctly on different OSes
2. External process execution functions properly
3. Downloaded tools (Apktool, UberApkSigner) work correctly in each environment

## Testing and Development Workflow

```mermaid
flowchart LR
    subgraph "Developer Workflow"
        A["Local Development"] --> B["Code Changes"]
        B --> C["Format Code (yarn format)"]
        C --> D["Type Check (yarn test)"]
        D --> E["Local E2E Test"]
        E --> F["Push Changes"]
        F --> G["GitHub Actions Runs"]
        G --> H["Review Results"]
    end
```

The recommended workflow for testing during development follows these steps:

1. Make code changes locally
2. Format code using `yarn format`
3. Run type checking with `yarn test`
4. Perform manual testing on an APK file
5. Push changes, triggering the GitHub Actions CI pipeline
6. Review the CI results to ensure all checks pass

Sources: [package.json:16-22](), [.github/workflows/ci.yml:1-50]()

## CI Configuration Details

The following table summarizes the key CI/CD configuration settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Trigger Events | Push, Pull Request | When CI/CD pipeline runs |
| Node.js Versions | 14, 16 | Supported runtime environments |
| Operating Systems | Linux, macOS, Windows | Supported platforms |
| Required Checks | Linting, E2E Test | Ensures code quality and functionality |
| Example APK | Telegram FOSS v7.0.0 | Used for E2E testing |
| Fail Fast | Disabled | Ensures all test combinations run |

Sources: [.github/workflows/ci.yml:2-31]()

## Future Testing Improvements

While the current testing approach is functional, there are opportunities for enhancement in future development:

1. **Unit Tests**: Implement unit tests for individual functions and components
2. **Multiple Test APKs**: Test against a wider variety of APKs with different certificate pinning implementations
3. **Verification Steps**: Add verification steps to confirm the patched APK works as expected
4. **Integration Tests**: Test specific patching modules in isolation

These improvements would strengthen the overall testing strategy while maintaining the valuable end-to-end testing approach currently in place.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides solutions for common issues encountered when using APK-MITM. It covers problems that may arise during installation, during the patching process, and after patching when using the modified APK. For information about building the project from source, see [Building the Project](#7.1), and for testing procedures, see [Testing and CI/CD](#7.2).

## Common Installation Issues

### Node.js and Java Requirements

APK-MITM requires Node.js 14+ and Java 8+ to function properly.

| Problem | Solution |
|---------|----------|
| `Command not found` error | Ensure APK-MITM is installed globally with `npm install -g apk-mitm` |
| Java errors during execution | Verify Java installation with `java -version` (should be 8+) |
| Node.js compatibility errors | Check Node.js version with `node -version` (should be 14+) |

### External Tool Dependencies

APK-MITM automatically downloads Apktool and UberApkSigner if they're not already installed. Issues can occur if these downloads fail.

```mermaid
flowchart TD
    Start["APK-MITM Start"] --> CheckTools["Check for Tools"]
    CheckTools -->|"Missing"| DownloadTools["Download Apktool/UberApkSigner"]
    CheckTools -->|"Present"| UseCached["Use Cached Tools"]
    DownloadTools -->|"Success"| UseCached
    DownloadTools -->|"Failure"| DownloadError["Tool Download Error"]
    
    subgraph "Common Issues"
        Network["Network Connectivity"]
        Permissions["File Permission Problems"]
        ProxySettings["Proxy Configuration"]
    end
    
    DownloadError --> Network
    DownloadError --> Permissions
    DownloadError --> ProxySettings
```

**Troubleshooting External Tool Issues:**

1. **Network connectivity issues**: Ensure you have a stable internet connection for downloading tools
2. **Proxy settings**: If using a corporate network, check if proxy settings are preventing downloads
3. **Permission problems**: Ensure the user has write permissions to the APK-MITM installation directory

Sources: [README.md:11-15](), [README.md:31-37]()

## Issues During Patching Process

### Decoding APK Files

One of the most common issues occurs during the APK decoding stage when Apktool fails to properly disassemble the application.

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| `brut.androlib.AndrolibException` | Complex or obfuscated APK | Try using a specific version of Apktool with `--apktool` flag |
| `java.io.IOException` | Corrupted APK file | Verify APK integrity or obtain a new copy |
| Memory-related errors | Large APK file | Increase Java heap size with `export JAVA_OPTS="-Xmx4g"` |
| `brut.common.BrutException` | Incompatible APK format | Check if the APK is encrypted or uses a custom format |

```mermaid
flowchart LR
    ApkInput["Input APK"] --> Apktool["Apktool Decode"]
    Apktool -->|"Success"| DecodedFiles["Decoded Files"]
    Apktool -->|"Failure"| DecodingError["Decoding Error"]
    
    DecodingError --> CustomApktool["Use Specific Apktool Version"]
    CustomApktool --> Retry["Retry Decode"]
```

**Troubleshooting Decoding Issues:**

1. **Use a specific Apktool version**: If the default Apktool version fails, try specifying a different version:
   ```
   apk-mitm example.apk --apktool /path/to/apktool.jar
   ```

2. **Increase memory allocation**: For large APKs, set `JAVA_OPTS="-Xmx4g"` before running APK-MITM

Sources: [README.md:81-82](), [README.md:112-113]()

### Certificate Pinning Bypass Failures

The certificate pinning bypass may not work for all applications, especially those with complex or native implementations.

```mermaid
flowchart TD
    FindSmali["Find Smali Files"] --> ProcessFiles["Process Files"]
    ProcessFiles --> ApplyPatches["Apply Patches"]
    
    ApplyPatches -->|"Standard Implementations"| Success["Successful Bypass"]
    ApplyPatches -->|"Native/Custom Implementations"| Failure["Bypass Failure"]
    
    subgraph "Challenging Implementations"
        Native["Native Code (C/C++)"]
        Flutter["Flutter Framework"]
        Custom["Custom Verification"]
    end
    
    Failure --> Native
    Failure --> Flutter
    Failure --> Custom
```

**Troubleshooting Certificate Pinning Issues:**

1. **Alternative approaches**: For apps using Flutter or native code, consider tools like [Frida](https://frida.re/) for runtime hooking
2. **Manual patching**: Use the `--wait` flag to make manual modifications to the code:
   ```
   apk-mitm example.apk --wait
   ```
3. **Check for native libraries**: Look for `.so` files in the `lib/` directory of the decoded APK that might contain certificate verification code

Sources: [README.md:19-29](), [README.md:68-72]()

## Post-Patching Issues

### Google Maps Not Working

If the app uses Google Maps and the map is broken after patching, the API key is likely restricted to the developer's certificate.

```mermaid
flowchart TD
    Start["Patched App"] --> CheckMaps["Check Google Maps Functionality"]
    CheckMaps -->|"Working"| Success["Success"]
    CheckMaps -->|"Not Working"| APIKeyIssue["API Key Restriction"]
    
    APIKeyIssue --> CreateKey["Create Unrestricted API Key"]
    CreateKey --> PatchWithWait["Patch with --wait Flag"]
    PatchWithWait --> ReplaceKey["Replace API_KEY in AndroidManifest.xml"]
```

**Resolution Steps:**

1. Create an unrestricted Google Maps API key in the [Google Cloud Console](https://console.cloud.google.com/google/maps-apis/apis/maps-android-backend.googleapis.com)
2. Run APK-MITM with the `--wait` flag to pause before rebuilding
3. Find and replace the `com.google.android.geo.API_KEY` value in `AndroidManifest.xml`

Sources: [README.md:79-80]()

### App Crashing After Patching

If the app crashes after patching, it could be due to various reasons related to the modifications made.

| Symptom | Possible Cause | Solution |
|---------|----------------|----------|
| App crashes on startup | Incompatible manifest modifications | Check for errors in the AndroidManifest.xml file |
| App crashes when accessing network | Incomplete certificate pinning bypass | Try manual modifications using the `--wait` flag |
| Specific features crash | Patching affected specific components | Use logcat to identify the crash cause |

**Troubleshooting App Crashes:**

1. **Check system logs**: Use `adb logcat` to view crash logs
2. **Verify network security config**: Ensure the network_security_config.xml file was properly created
3. **Incremental testing**: Patch without certain modifications to isolate the issue:
   ```
   apk-mitm example.apk --skip-patches
   ```

## Special Cases

### App Bundle Patching Issues

When patching app bundles (XAPK/APKS files), additional complications can arise.

```mermaid
flowchart TD
    InputBundle["Input Bundle (.xapk/.apks)"] --> ExtractBundle["Extract Bundle"]
    ExtractBundle --> IdentifyBaseAPK["Identify Base APK"]
    IdentifyBaseAPK --> PatchBase["Patch Base APK"]
    PatchBase --> Repackage["Repackage Bundle"]
    
    ExtractBundle -->|"Error"| ExtractionIssue["Extraction Issue"]
    IdentifyBaseAPK -->|"Error"| BaseIdentificationIssue["Base APK Identification Issue"]
    Repackage -->|"Error"| RepackagingIssue["Repackaging Issue"]
    
    subgraph "Common Issues"
        MissingTools["Missing zip/unzip Tools"]
        ComplexBundle["Complex Bundle Structure"]
        SplitAPKs["Split APK Compatibility"]
    end
    
    ExtractionIssue --> MissingTools
    BaseIdentificationIssue --> ComplexBundle
    RepackagingIssue --> SplitAPKs
```

**Troubleshooting App Bundle Issues:**

1. **Linux dependencies**: Ensure `zip` and `unzip` utilities are installed
2. **Manual extraction**: Try manually extracting the bundle and identifying the base APK
3. **SAI alternative**: Use [SAI](https://github.com/Aefyr/SAI) to export a more compatible APKS file

Sources: [README.md:64-66]()

### Certificate Issues

When working with certificate pinning, issues related to certificates are common.

```mermaid
flowchart TD
    Start["Start"] --> DeviceCert["Device Certificate Status"]
    DeviceCert -->|"User Certificate Installed"| StandardConfig["Standard Network Security Config"]
    DeviceCert -->|"Cannot Install Certificate"| CustomCert["Use --certificate Option"]
    
    CustomCert --> ProvideCert["Provide .pem/.der Certificate"]
    ProvideCert --> IncludeCert["Certificate Embedded in App"]
    
    StandardConfig --> TestProxy["Test with Proxy"]
    IncludeCert --> TestProxy
    
    TestProxy -->|"Success"| Success["Success"]
    TestProxy -->|"Failure"| CertificateIssue["Certificate Issue"]
    
    CertificateIssue --> CheckFormat["Check Certificate Format"]
    CertificateIssue --> VerifyTrust["Verify Trust Chain"]
```

**Certificate Troubleshooting:**

1. **Device without root access**: Use the `--certificate` option to embed the certificate directly in the app
2. **Certificate format issues**: Ensure the certificate is in PEM or DER format
3. **Trust chain problems**: Make sure the certificate is properly created and trusted by your proxy tool

Sources: [README.md:73-76]()

## Advanced Troubleshooting

### Diagnosing with Manual Patching

For complex troubleshooting, using the `--wait` flag allows for manual inspection and modification.

```mermaid
flowchart TB
    Start["apk-mitm --wait"] --> Decode["Decode APK"]
    Decode --> ApplyPatches["Apply Initial Patches"]
    ApplyPatches --> WaitForUser["Wait for User Modifications"]
    WaitForUser --> ManualChanges["Make Manual Changes"]
    ManualChanges --> BuildAPK["Build Modified APK"]
    
    subgraph "Manual Inspection Points"
        AndroidManifest["AndroidManifest.xml"]
        SmaliCode["Smali Code Files"]
        NetworkSecConfig["Network Security Config"]
        Resources["Resources"]
    end
    
    ManualChanges --> AndroidManifest
    ManualChanges --> SmaliCode
    ManualChanges --> NetworkSecConfig
    ManualChanges --> Resources
```

**Key Files to Examine:**

1. **AndroidManifest.xml**: Check for correct network security configuration reference
2. **network_security_config.xml**: Verify proper trust anchors configuration
3. **Smali code**: Look for remaining certificate pinning implementations in classes like:
   - OkHttp's CertificatePinner
   - X509TrustManager implementations
   - SSLContext initialization

Sources: [README.md:68-72]()

### Alternative Tools for Difficult Apps

When APK-MITM's static patching approach fails, consider these alternatives:

| Tool | Approach | Advantages | Disadvantages |
|------|----------|------------|--------------|
| [Frida](https://frida.re/) | Dynamic hooking | Works with native code | Often requires root |
| [mitmproxy android-unpinner](https://github.com/mitmproxy/android-unpinner) | Frida-based scripts | Better for complex apps | More complex setup |
| [APKLab](https://github.com/Surendrajat/APKLab) | Visual APK editing | Better for iterative changes | Requires VS Code |

**When to Use Alternatives:**

1. Apps with native (C/C++) certificate checking
2. Flutter applications
3. Apps with unusual certificate pinning implementations
4. When multiple patching attempts with APK-MITM fail

Sources: [README.md:19-29](), [README.md:98-100](), [README.md:102-104]()

## Common Error Messages and Solutions

| Error Message | Component | Possible Solution |
|---------------|-----------|------------------|
| `Exception in thread "main" brut.androlib.AndrolibException` | Apktool | Try an alternative Apktool version with `--apktool` |
| `Error: Command failed with exit code 1: java -jar...` | Java | Check Java installation and permissions |
| `INSTALL_PARSE_FAILED_MANIFEST_MALFORMED` | Android Install | Check manifest modifications for errors |
| `java.io.IOException: Cannot run program "aapt"` | Apktool | Ensure proper Apktool installation |
| `INSTALL_FAILED_VERIFICATION_FAILURE` | App Installation | Disable Play Protect during installation |
| `SSLHandshakeException` in app logs | Certificate | App still has working certificate pinning |

Sources: [README.md:81-82]()