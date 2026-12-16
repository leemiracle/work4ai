<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 4 Application Preparation · fetched 2026-11-16 -->

# Application Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk_builder/apk_builder.py](apk_builder/apk_builder.py)
- [apk_builder/appmon.keystore](apk_builder/appmon.keystore)
- [apk_builder/getlibs.sh](apk_builder/getlibs.sh)
- [ipa_installer/ipa_installer.py](ipa_installer/ipa_installer.py)

</details>



Application Preparation encompasses the tools and processes required to modify target mobile applications for dynamic analysis with AppMon. This involves injecting instrumentation libraries, modifying application binaries, and handling code signing to create inspectable versions of iOS and Android applications that can be monitored at runtime.

For information about the actual runtime monitoring and instrumentation capabilities, see [Dynamic Analysis Tools](#5). For platform-specific monitoring scripts that get executed after preparation, see [Monitoring Scripts](#6).

## Overview

AppMon's application preparation workflow transforms original mobile applications into instrumented versions that can be analyzed using Frida-based dynamic instrumentation. The preparation process differs significantly between iOS and Android platforms due to their distinct packaging formats, code signing requirements, and runtime architectures.

```mermaid
flowchart TB
    subgraph input["Input Applications"]
        OriginalIPA["Original IPA Files"]
        OriginalAPK["Original APK Files"]
    end
    
    subgraph preparation["Preparation Tools"]
        IPAInstaller["ipa_installer.py<br/>iOS Preparation"]
        APKBuilder["apk_builder.py<br/>Android Preparation"]
    end
    
    subgraph artifacts["Preparation Artifacts"]
        ModifiedIPA["Modified IPA<br/>+ FridaGadget.dylib<br/>+ Re-signed"]
        ModifiedAPK["Modified APK<br/>+ Frida Libraries<br/>+ Smali Patches"]
    end
    
    subgraph deployment["Deployment"]
        IOSDevice["iOS Device<br/>ios-deploy"]
        AndroidDevice["Android Device<br/>ADB Install"]
    end
    
    OriginalIPA --> IPAInstaller
    OriginalAPK --> APKBuilder
    
    IPAInstaller --> ModifiedIPA
    APKBuilder --> ModifiedAPK
    
    ModifiedIPA --> IOSDevice
    ModifiedAPK --> AndroidDevice
```

**Sources:** [ipa_installer/ipa_installer.py:1-225](), [apk_builder/apk_builder.py:1-222]()

## Core Preparation Components

The application preparation system consists of two main components that handle platform-specific modification workflows:

| Component | File | Purpose | Output |
|-----------|------|---------|--------|
| IPA Installer | `ipa_installer/ipa_installer.py` | iOS application modification and deployment | Re-signed IPA with FridaGadget.dylib |
| APK Builder | `apk_builder/apk_builder.py` | Android application modification and signing | Modified APK with Frida libraries |

## iOS Application Preparation Workflow

The iOS preparation process involves binary injection, code signing, and device deployment through the `ipa_installer.py` tool:

```mermaid
flowchart TD
    subgraph input["Input Processing"]
        IPAFile["IPA File Input"]
        MobileProvision["embedded.mobileprovision<br/>getMobileProvisionFile()"]
        DevIdentity["Developer Identity<br/>getDeveloperId()"]
        DeviceUUID["Device UUID<br/>getDeviceUUID()"]
    end
    
    subgraph extraction["IPA Extraction"]
        WorkDir["/tmp/appmon_ipa/<br/>work directory"]
        UnzipIPA["unzip IPA → Payload/"]
        FindExecutable["getMachOExecutable()<br/>locate main binary"]
    end
    
    subgraph injection["Library Injection"]
        FridaGadget["FridaGadget.dylib<br/>copy to app bundle"]
        OptoolInject["optool install<br/>inject load command"]
        RemoveCodeSig["remove _CodeSignature/"]
    end
    
    subgraph signing["Code Signing"]
        SignDylib["codesign FridaGadget.dylib"]
        SignApp["codesign app bundle"]
        NodeAppleSign["node-applesign<br/>ipa-resign.js"]
    end
    
    subgraph deployment["Device Deployment"]
        IOSDeploy["ios-deploy install"]
        LaunchScript["generate launch script"]
        StartApp["launch instrumented app"]
    end
    
    IPAFile --> WorkDir
    MobileProvision --> NodeAppleSign
    DevIdentity --> NodeAppleSign
    DeviceUUID --> IOSDeploy
    
    WorkDir --> UnzipIPA
    UnzipIPA --> FindExecutable
    
    FindExecutable --> FridaGadget
    FridaGadget --> OptoolInject
    OptoolInject --> RemoveCodeSig
    
    RemoveCodeSig --> SignDylib
    SignDylib --> SignApp
    SignApp --> NodeAppleSign
    
    NodeAppleSign --> IOSDeploy
    IOSDeploy --> LaunchScript
    LaunchScript --> StartApp
```

### Key iOS Preparation Functions

The iOS preparation workflow is implemented through several key functions in `ipa_installer.py`:

- `getMachOExecutable()` - Locates the main executable binary within the app bundle using `Info.plist` parsing or file type detection
- `getDeveloperId()` - Retrieves iPhone Developer identity hash for code signing
- `getMobileProvisionFile()` - Searches for and selects appropriate provisioning profiles
- `getDeviceUUID()` - Detects connected iOS device and retrieves UUID

**Sources:** [ipa_installer/ipa_installer.py:83-102](), [ipa_installer/ipa_installer.py:55-62](), [ipa_installer/ipa_installer.py:64-81](), [ipa_installer/ipa_installer.py:103-118]()

### iOS Binary Modification Process

The core iOS modification process involves precise binary manipulation:

1. **Extraction**: IPA files are unzipped to access the `Payload/` directory containing the `.app` bundle
2. **Library Injection**: `FridaGadget.dylib` is copied into the app bundle and a load command is injected using `optool`
3. **Code Signature Removal**: The existing `_CodeSignature/` directory is removed to allow re-signing
4. **Re-signing**: Both the Frida library and the entire app bundle are code-signed with developer certificates

**Sources:** [ipa_installer/ipa_installer.py:162-196]()

## Android Application Preparation Workflow

The Android preparation process involves APK decompilation, Smali bytecode modification, library injection, and APK reconstruction:

```mermaid
flowchart TD
    subgraph input["APK Analysis"]
        APKFile["APK File Input"]
        AAPTDump["aapt dump badging<br/>extract package info"]
        FindActivity["launchable-activity<br/>get main activity"]
    end
    
    subgraph decompilation["APK Decompilation"]
        ApktoolDecode["apktool decode<br/>extract APK contents"]
        SmaliPath["smali/<pkg>/<activity>.smali<br/>target bytecode file"]
        ManifestCheck["AndroidManifest.xml<br/>permission check"]
    end
    
    subgraph modification["Bytecode Modification"]
        SmaliPatch["inject System.loadLibrary<br/>frida-gadget call"]
        DirectMethods["SMALI_DIRECT_METHODS<br/>static constructor"]
        PrologueInject["SMALI_PROLOGUE<br/>method prologue"]
        AddInternet["add INTERNET permission"]
    end
    
    subgraph libraries["Library Injection"]
        FridaLibs["unzip lib.zip<br/>Frida native libraries"]
        LibDir["lib/ directory<br/>architecture-specific"]
        GetLibsScript["getlibs.sh<br/>download script"]
    end
    
    subgraph rebuild["APK Rebuild"]
        ApktoolBuild["apktool build<br/>recompile APK"]
        ZipAlign["zipalign -v -p 4<br/>optimize APK"]
        APKSigner["apksigner sign<br/>appmon.keystore"]
        Verification["signature verification"]
    end
    
    APKFile --> AAPTDump
    AAPTDump --> FindActivity
    FindActivity --> ApktoolDecode
    
    ApktoolDecode --> SmaliPath
    ApktoolDecode --> ManifestCheck
    
    SmaliPath --> SmaliPatch
    ManifestCheck --> AddInternet
    SmaliPatch --> DirectMethods
    SmaliPatch --> PrologueInject
    
    GetLibsScript --> FridaLibs
    FridaLibs --> LibDir
    
    DirectMethods --> ApktoolBuild
    PrologueInject --> ApktoolBuild
    AddInternet --> ApktoolBuild
    LibDir --> ApktoolBuild
    
    ApktoolBuild --> ZipAlign
    ZipAlign --> APKSigner
    APKSigner --> Verification
```

### Android Smali Bytecode Injection

The Android preparation process modifies Smali bytecode to load the Frida gadget library. Two injection strategies are used:

1. **Static Constructor Injection**: Creates a new `<clinit>()` method if none exists
2. **Prologue Injection**: Adds library loading code to existing method prologues

The injection targets are determined by analyzing the decompiled Smali structure:

**Sources:** [apk_builder/apk_builder.py:53-71](), [apk_builder/apk_builder.py:127-161]()

### Android Library Management

Frida native libraries are managed through the `getlibs.sh` script and `lib.zip` archive:

- **Library Download**: `getlibs.sh` retrieves the latest Frida gadget libraries for multiple Android architectures
- **Architecture Support**: Libraries are organized for `arm64`, `arm64-v8a`, `armeabi`, `armeabi-v7a`, `x86`, and `x86_64`
- **Library Injection**: Native libraries are extracted into the APK's `lib/` directory during build

**Sources:** [apk_builder/getlibs.sh:1-27](), [apk_builder/apk_builder.py:167-173]()

## Code Signing and Certificates

Both platforms require code signing to deploy modified applications:

### iOS Code Signing
- Uses developer certificates and provisioning profiles
- Requires `iPhone Developer` identity for device deployment
- Handled through `codesign` and `node-applesign` tools

### Android Code Signing
- Uses `appmon.keystore` for APK signing
- Keystore password: `appmon`
- Verification through `apksigner` tool with v1 and v2 scheme support

**Sources:** [ipa_installer/ipa_installer.py:179-186](), [apk_builder/apk_builder.py:196-208]()

## Output Artifacts

Application preparation generates several artifacts for deployment and analysis:

| Platform | Artifact | Location | Purpose |
|----------|----------|----------|---------|
| iOS | Modified IPA | `apps/<name>-injected-resigned.ipa` | Instrumented application |
| iOS | Launch Script | `apps/<name>/launch_<name>.sh` | Device deployment script |
| iOS | Extracted App | `apps/<name>/Payload/<name>.app` | Unpacked application bundle |
| Android | Modified APK | `<name>-appmon.apk` | Instrumented application |

The preparation process ensures that applications are ready for dynamic analysis with appropriate instrumentation libraries and valid code signatures for their target platforms.

**Sources:** [ipa_installer/ipa_installer.py:192-219](), [apk_builder/apk_builder.py:210-218]()

---

