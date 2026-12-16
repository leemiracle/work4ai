<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page introduces `android-unpinner`, a tool for bypassing Android certificate pinning on non-rooted devices. It explains the tool's purpose, how it works at a high level, its key technical innovations, and how it compares to alternative approaches.

For detailed information about specific subsystems, see:
- Installation and basic usage: [Getting Started](#2)
- Detailed system architecture: [Architecture](#3)
- Core technical components: [Core Components](#4)

## Purpose and Scope

`android-unpinner` removes certificate pinning from Android applications without requiring a rooted device. Certificate pinning is a security mechanism where apps validate server certificates against a known set of certificates or public keys, preventing man-in-the-middle (MITM) attacks. While this enhances security, it also prevents legitimate traffic inspection and analysis during security testing.

The tool modifies APK files to make them debuggable, then uses the Java Debug Wire Protocol (JDWP) to inject Frida instrumentation at runtime, which executes unpinning scripts that bypass certificate validation checks.

**Primary use case**: Security researchers and developers who need to inspect HTTPS traffic from Android applications for testing, debugging, or security analysis.

Sources: [README.md:1-14](), [android_unpinner/__main__.py:1-27]()

## What is Certificate Pinning?

Certificate pinning prevents apps from trusting system-wide certificate authorities by validating that the server's certificate matches a hardcoded certificate or public key. When pinning is active, even if you install a trusted CA certificate on your device, the app will reject your proxy's certificate because it doesn't match the pinned value.

`android-unpinner` defeats this by using Frida scripts to hook into the SSL/TLS validation code at runtime and force all certificates to be accepted.

Sources: [README.md:1-11]()

## High-Level Workflow

The following diagram shows the complete end-to-end workflow from user command to unpinned application:

```mermaid
flowchart TD
    User["User executes:<br/>android-unpinner all app.apk"]
    
    Input{Input Type?}
    ProcessXAPK["find_apks_in_xapk()<br/>Extract split APKs"]
    
    PatchAPK["patch_apk_file()<br/>frida_tools.apk.make_debuggable()"]
    Zipalign["build_tools.zipalign()"]
    Sign["build_tools.sign()"]
    
    Install["install_apk()<br/>adb install"]
    
    CopyFiles["copy_files()<br/>Push gadget & scripts"]
    DetectArch["adb shell getprop ro.product.cpu.abi"]
    
    StartApp["start_app_on_device()<br/>am set-debug-app -w"]
    
    JDWP["jdwplib.JDWPClient<br/>Establish connection"]
    Breakpoint["advance_to_breakpoint()<br/>Activity.onCreate"]
    CopyGadget["client.exec()<br/>cp libgadget.so"]
    LoadGadget["client.load()<br/>System.load()"]
    Resume["RESUME_VM"]
    
    Execute["Frida Gadget executes<br/>httptoolkit-unpinner.js"]
    Unpinned["App running with<br/>pinning bypassed"]
    
    User --> Input
    Input -->|".apk"| PatchAPK
    Input -->|".xapk"| ProcessXAPK
    ProcessXAPK --> PatchAPK
    
    PatchAPK --> Zipalign
    Zipalign --> Sign
    Sign --> Install
    
    Install --> CopyFiles
    CopyFiles --> DetectArch
    DetectArch --> StartApp
    
    StartApp --> JDWP
    JDWP --> Breakpoint
    Breakpoint --> CopyGadget
    CopyGadget --> LoadGadget
    LoadGadget --> Resume
    
    Resume --> Execute
    Execute --> Unpinned
```

**Key phases:**
1. **APK Processing**: Extract (if XAPK), patch AndroidManifest.xml to enable debugging, optimize and sign
2. **Device Setup**: Install patched APK, push Frida gadget and scripts
3. **Runtime Injection**: Start app in debug mode, inject gadget via JDWP
4. **Unpinning**: Frida scripts hook SSL validation and disable pinning

Sources: [android_unpinner/__main__.py:30-240](), [android_unpinner/__main__.py:327-356]()

## Key Technical Innovations

### 1. JDWP-Based Injection (No Root Required)

The most significant innovation is using the Java Debug Wire Protocol to inject Frida gadget without requiring root access. When an app is marked as debuggable, Android allows debuggers to connect via JDWP. The tool exploits this by:

1. Setting a breakpoint at `android.app.Activity.onCreate`
2. Copying the Frida gadget library to the app's data directory
3. Invoking `System.load()` to load the gadget
4. Resuming execution

This approach works on stock Android devices without any system modifications.

Sources: [android_unpinner/__main__.py:218-239](), [README.md:8-9]()

### 2. Minimal APK Modification

Unlike tools that modify DEX bytecode, `android-unpinner` only touches `AndroidManifest.xml` to set the `android:debuggable="true"` attribute. This is less invasive and less likely to break app functionality or trigger anti-tampering checks.

The `frida_tools.apk.make_debuggable()` function performs binary XML manipulation to inject the debuggable flag without unpacking or recompiling the entire APK.

Sources: [android_unpinner/__main__.py:30-48](), [README.md:6-7]()

### 3. Self-Contained Tool

The tool bundles all required dependencies:
- Android Platform Tools (`adb` for all platforms)
- Android Build Tools (`aapt2`, `zipalign`, `apksigner`)
- Frida Gadget (native libraries for ARM/x86, 32/64-bit)
- Unpinning scripts

This eliminates the need for users to install Android SDK or other dependencies.

Sources: [README.md:10-11]()

## System Architecture

The following diagram maps the major system components to their code implementation:

```mermaid
graph TB
    subgraph CLI["CLI Layer"]
        ClickCLI["rich_click CLI<br/>@cli.command decorators"]
        AllCmd["all_cmd()"]
        InstallCmd["install_cmd()"]
        PatchCmd["patch_apks()"]
        StartCmd["start_app()"]
        PushCmd["push_resources()"]
    end
    
    subgraph APK["APK Processing"]
        FindXAPK["find_apks_in_xapk()"]
        PatchFile["patch_apk_file()"]
        FridaTools["frida_tools.apk.make_debuggable()"]
        BuildTools["build_tools module"]
        Zipalign["build_tools.zipalign()"]
        SignAPK["build_tools.sign()"]
        PackageName["build_tools.package_name()"]
    end
    
    subgraph Device["Device Communication"]
        ADBWrapper["vendor.platform_tools.adb()"]
        ADBBinaries["platform_tools/{darwin,linux,win32}/adb"]
        SetDevice["set_device()"]
        GetPackages["get_packages()"]
    end
    
    subgraph Runtime["Runtime Instrumentation"]
        JDWPClient["jdwplib.JDWPClient"]
        AdvanceBreakpoint["advance_to_breakpoint()"]
        ExecCommand["exec()"]
        LoadLibrary["load()"]
        GadgetFiles["gadget_files dict<br/>frida-gadget-{arch}.so"]
        GadgetConfig["gadget_config_file<br/>libgadget.config.so"]
        Scripts["scripts/httptoolkit-unpinner.js"]
    end
    
    ClickCLI --> AllCmd
    ClickCLI --> InstallCmd
    ClickCLI --> PatchCmd
    ClickCLI --> StartCmd
    ClickCLI --> PushCmd
    
    AllCmd --> FindXAPK
    AllCmd --> PatchFile
    AllCmd --> ADBWrapper
    AllCmd --> JDWPClient
    
    PatchFile --> FridaTools
    PatchFile --> Zipalign
    Zipalign --> SignAPK
    
    BuildTools --> PackageName
    BuildTools --> Zipalign
    BuildTools --> SignAPK
    
    ADBWrapper --> ADBBinaries
    ADBWrapper --> SetDevice
    
    JDWPClient --> AdvanceBreakpoint
    JDWPClient --> ExecCommand
    JDWPClient --> LoadLibrary
    
    LoadLibrary --> GadgetFiles
    GadgetFiles --> GadgetConfig
    GadgetConfig --> Scripts
```

**Component Responsibilities:**

| Component | Code Location | Purpose |
|-----------|--------------|---------|
| CLI Layer | `__main__.py:247-470` | User interface, command routing, option parsing |
| APK Processing | `__main__.py:30-73`, `vendor/frida_tools/` | Modify APKs, handle XAPKs, sign and optimize |
| Device Communication | `vendor/platform_tools/` | ADB operations, device detection, package management |
| Runtime Instrumentation | `jdwplib.py`, `vendor/frida/` | JDWP protocol, gadget injection, script execution |

Sources: [android_unpinner/__main__.py:247-470](), [android_unpinner/__main__.py:30-240]()

## Component Interaction Flow

This diagram shows how code components interact during the `android-unpinner all` command:

```mermaid
sequenceDiagram
    participant User
    participant all_cmd
    participant process_xapks
    participant patch_apk_file
    participant install_apk
    participant copy_files
    participant start_app_on_device
    participant JDWPClient
    
    User->>all_cmd: android-unpinner all app.apk
    all_cmd->>process_xapks: process_xapks(apk_files)
    process_xapks-->>all_cmd: list[Path]
    
    all_cmd->>patch_apk_file: patch_apk_files(apks)
    patch_apk_file->>patch_apk_file: frida_tools.apk.make_debuggable()
    patch_apk_file->>patch_apk_file: build_tools.zipalign()
    patch_apk_file->>patch_apk_file: build_tools.sign()
    patch_apk_file-->>all_cmd: *.unpinned.apk files
    
    all_cmd->>install_apk: install_apk(patched)
    install_apk->>install_apk: adb("uninstall")
    install_apk->>install_apk: adb("install")
    install_apk-->>all_cmd: installed
    
    all_cmd->>copy_files: copy_files()
    copy_files->>copy_files: adb("shell getprop ro.product.cpu.abi")
    copy_files->>copy_files: adb("push gadget")
    copy_files->>copy_files: adb("push scripts")
    copy_files-->>all_cmd: files copied
    
    all_cmd->>start_app_on_device: start_app_on_device(package_name)
    start_app_on_device->>start_app_on_device: adb("shell am set-debug-app -w")
    start_app_on_device->>start_app_on_device: adb("shell am start")
    start_app_on_device->>start_app_on_device: adb("forward tcp:0 jdwp:pid")
    
    start_app_on_device->>JDWPClient: async with JDWPClient()
    JDWPClient->>JDWPClient: advance_to_breakpoint()
    JDWPClient->>JDWPClient: exec("cp libgadget.so")
    JDWPClient->>JDWPClient: load("/data/data/.../libgadget.so")
    JDWPClient->>JDWPClient: send_command(RESUME_VM)
    JDWPClient-->>start_app_on_device: gadget injected
    
    start_app_on_device-->>all_cmd: app running
    all_cmd-->>User: All done! 🎉
```

Sources: [android_unpinner/__main__.py:327-356](), [android_unpinner/__main__.py:193-239]()

## Comparison to Other Approaches

The following table compares `android-unpinner` to alternative certificate unpinning methods:

| Approach | Requires Root? | Requires APK Modification? | Requires Desktop Connection? | DEX Code Modified? | Key Trade-off |
|----------|---------------|---------------------------|----------------------------|-------------------|---------------|
| **android-unpinner** | ❌ No | ✅ Yes (AndroidManifest only) | ✅ Yes (for startup) | ❌ No | Active connection needed when launching |
| **Rooted Device + Frida** | ✅ Yes | ❌ No | ❌ No | ❌ No | Must hide from root detection |
| **apk-mitm** | ❌ No | ✅ Yes (extensive) | ❌ No | ✅ Yes | More invasive patching, static approach |
| **objection** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes (embeds Frida) | More complex setup, modifies DEX |
| **frida + LIEF** | ❌ No | ✅ Yes | ✅ Yes | ❌ No | Requires app to have native library |

**Key Advantages of android-unpinner:**
- No root requirement avoids the cat-and-mouse game of hiding root
- Minimal APK modification reduces chance of breaking apps or triggering anti-tamper
- Self-contained with all dependencies bundled
- Dynamic runtime instrumentation allows flexible script modification

**Key Disadvantages:**
- Requires desktop connection when launching (can't persist unpinning without connection)
- Modifies AndroidManifest.xml (may trigger some anti-tamper checks)
- Less feature-rich than full frameworks like objection

Sources: [README.md:48-73]()

## Architecture Layers

The system is organized into distinct layers, each with clear responsibilities:

```mermaid
graph TB
    subgraph L1["Layer 1: User Interface"]
        L1A["rich_click framework<br/>CLI decorators & options"]
    end
    
    subgraph L2["Layer 2: Orchestration"]
        L2A["Command handlers<br/>all_cmd, install_cmd, etc."]
        L2B["Workflow functions<br/>process_xapks, patch_apk_files"]
    end
    
    subgraph L3["Layer 3: Domain Logic"]
        L3A["APK Operations<br/>patch_apk_file, find_apks_in_xapk"]
        L3B["Device Operations<br/>install_apk, start_app_on_device"]
        L3C["Resource Operations<br/>copy_files, get_packages"]
    end
    
    subgraph L4["Layer 4: External Tools"]
        L4A["frida_tools.apk<br/>make_debuggable"]
        L4B["build_tools<br/>zipalign, sign, package_name"]
        L4C["platform_tools.adb<br/>ADB wrapper"]
    end
    
    subgraph L5["Layer 5: Protocol Implementation"]
        L5A["jdwplib.JDWPClient<br/>Custom JDWP protocol"]
    end
    
    subgraph L6["Layer 6: Native Binaries & Assets"]
        L6A["ADB binaries<br/>darwin/linux/win32"]
        L6B["Build tool binaries<br/>aapt2, zipalign, apksigner"]
        L6C["Frida gadgets<br/>arm/arm64/x86/x86_64"]
        L6D["JavaScript scripts<br/>httptoolkit-unpinner.js"]
    end
    
    L1A --> L2A
    L2A --> L2B
    L2B --> L3A
    L2B --> L3B
    L2B --> L3C
    L3A --> L4A
    L3A --> L4B
    L3B --> L4C
    L3B --> L5A
    L3C --> L4C
    L4B --> L6B
    L4C --> L6A
    L5A --> L6C
    L5A --> L4C
    L6C --> L6D
```

Sources: [android_unpinner/__main__.py:1-470]()

## Key Components Overview

Brief overview of the major systems (detailed pages linked):

### CLI Interface ([page 3.1](#3.1))
- Built with `rich-click` for enhanced CLI formatting
- Provides commands: `all`, `install`, `patch_apks`, `start_app`, `push_resources`, `list_packages`, `get_apks`, `package_name`
- Global options: `--verbose`, `--force`, `--listen`, `--device`

### APK Processing Pipeline ([page 3.2](#3.2))
- XAPK extraction via `zipfile` module
- AndroidManifest.xml modification via `frida_tools.apk.make_debuggable()`
- Optimization with `zipalign`
- Signing with `apksigner` using bundled keystore

### Device Communication ([page 3.3](#3.3))
- Platform-specific ADB binary selection
- Device targeting via serial number
- Package management operations
- File transfer operations

### Runtime Instrumentation ([page 3.4](#3.4))
- JDWP connection establishment
- Breakpoint-based injection
- Frida gadget loading
- Script execution in JavaScript runtime

### JDWP Injection System ([page 4.1](#4.1))
The custom JDWP implementation in `jdwplib.py` is the core technical innovation, enabling injection without root access.

### Certificate Unpinning Scripts ([page 4.4](#4.4))
The `httptoolkit-unpinner.js` script hooks various SSL/TLS libraries to bypass certificate validation.

Sources: [android_unpinner/__main__.py:247-470](), [README.md:1-94]()

## Data Flow Summary

The typical data flow through the system:

1. **Input**: User provides APK/XAPK file(s)
2. **Processing**: APK is modified to be debuggable, optimized, and signed → produces `*.unpinned.apk`
3. **Deployment**: Modified APK installed on device, Frida resources pushed
4. **Injection**: App started in debug mode, JDWP connection established
5. **Loading**: Frida gadget copied to app directory and loaded via `System.load()`
6. **Execution**: Gadget loads unpinning scripts from `/data/local/tmp/android-unpinner/`
7. **Runtime**: Scripts hook SSL validation methods, bypass pinning
8. **Output**: App running with all certificates accepted, traffic interceptable

Sources: [android_unpinner/__main__.py:327-356]()

## Platform Support

The tool supports multiple dimensions of cross-platform compatibility:

**Host Platforms:**
- macOS (darwin)
- Linux
- Windows (win32)

Platform detection: `sys.platform` → selects appropriate ADB and build tool binaries

**Target Architectures:**
- ARM 32-bit (`armeabi-v7a` → `frida-gadget-arm.so`)
- ARM 64-bit (`arm64-v8a` → `frida-gadget-arm64.so`)
- x86 32-bit (`x86` → `frida-gadget-x86.so`)
- x86 64-bit (`x86_64` → `frida-gadget-x86_64.so`)

Architecture detection: `adb shell getprop ro.product.cpu.abi` → selects appropriate gadget

Sources: [android_unpinner/__main__.py:170-191](), [README.md:10]()

## Next Steps

To learn more about specific aspects of the system:
- [Getting Started](#2) - Installation and basic usage
- [Architecture](#3) - Detailed architectural documentation
- [Core Components](#4) - Deep dives into technical implementations
- [Command Reference](#10.1) - Complete CLI reference

---

