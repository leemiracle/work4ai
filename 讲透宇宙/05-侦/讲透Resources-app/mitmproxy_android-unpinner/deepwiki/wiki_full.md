# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides step-by-step instructions for installing android-unpinner and performing your first certificate unpinning operation. It covers installation methods, prerequisites, basic CLI usage, and common workflows for patching and running Android applications on non-rooted devices.

For detailed information about the CLI commands and their options, see [CLI Interface](#3.1). For troubleshooting issues during setup, see [Troubleshooting](#10.3). For advanced configuration options, see [Advanced Topics](#9).

## Prerequisites

Before using android-unpinner, ensure your environment meets the following requirements:

| Requirement | Description |
|------------|-------------|
| **Python Version** | Python 3.10 or later |
| **Android Device** | Physical device or emulator with USB debugging enabled |
| **USB Debugging** | Must be enabled in Developer Options on the target device |
| **APK File** | Local APK or XAPK file to unpin, or ability to extract APKs from device |
| **Operating System** | Windows, macOS (darwin), or Linux |

### Enabling USB Debugging

1. Enable Developer Options on your Android device (tap Build Number 7 times in Settings > About Phone)
2. Navigate to Settings > Developer Options
3. Enable "USB debugging"
4. Connect device via USB and authorize the computer when prompted

No root access is required. The tool works on non-rooted devices by making the APK debuggable and using JDWP injection.

**Sources:** [README.md:1-94]()

## Installation

android-unpinner bundles all dependencies including ADB, build tools, and Frida components, so no additional Android SDK installation is required.

### Installation with uv (Recommended)

Using the `uv` package manager provides the simplest installation:

```console
uv tool install git+https://github.com/mitmproxy/android-unpinner
```

This installs both `android-unpinner` and the shorter alias `aup`.

### Manual Installation

For development or when `uv` is not available:

```console
git clone https://github.com/mitmproxy/android-unpinner.git
cd android-unpinner
pip install -e .
```

### Verifying Installation

After installation, verify the tool is available:

```console
android-unpinner --help
```

You should see the main help menu listing all available commands.

**Sources:** [README.md:16-30](), [pyproject.toml:39-41]()

## Quick Start

The simplest way to unpin an application is using the `all` command, which performs the complete workflow in one step.

### Workflow Diagram: android-unpinner all

```mermaid
flowchart LR
    INPUT["Input: APK/XAPK file"]
    PATCH["patch_apk_files()<br/>Make debuggable"]
    INSTALL["install_apk()<br/>Install via ADB"]
    COPY["copy_files()<br/>Push Frida resources"]
    START["start_app_on_device()<br/>Inject & launch"]
    OUTPUT["Output: Running unpinned app"]
    
    INPUT --> PATCH
    PATCH --> INSTALL
    INSTALL --> COPY
    COPY --> START
    START --> OUTPUT
```

**Sources:** [android_unpinner/__main__.py:327-356]()

### Basic Usage Example

Connect your device via USB and run:

```console
android-unpinner all myapp.apk
```

This command executes the following sequence:

1. **Patches** the APK to be debuggable ([android_unpinner/__main__.py:30-51]())
2. **Installs** the patched APK on the device ([android_unpinner/__main__.py:82-105]())
3. **Copies** Frida gadget and unpinning scripts to device ([android_unpinner/__main__.py:170-191]())
4. **Starts** the app with Frida gadget injected ([android_unpinner/__main__.py:193-240]())

The patched APK is saved as `myapp.unpinned.apk` in the same directory.

### Command Flow with Code References

```mermaid
flowchart TD
    CLI["cli()<br/>android_unpinner/__main__.py:247-250"]
    ALL["all_cmd()<br/>:338-356"]
    XAPK["process_xapks()<br/>:156-167"]
    PATCH["patch_apk_files()<br/>:53-72"]
    INSTALL["install_apk()<br/>:82-105"]
    COPY["copy_files()<br/>:170-191"]
    START["start_app_on_device()<br/>:193-240"]
    
    CLI --> ALL
    ALL --> XAPK
    XAPK --> PATCH
    PATCH --> INSTALL
    INSTALL --> COPY
    COPY --> START
```

**Sources:** [android_unpinner/__main__.py:327-356]()

## Common Workflows

android-unpinner provides several commands for different use cases. Commands can be chained manually for more control over the process.

### Workflow 1: Complete Unpinning (One Command)

The `all` command performs all steps automatically:

```console
android-unpinner all app.apk
```

**Function Chain:**
- `all_cmd()` → `process_xapks()` → `patch_apk_files()` → `install_apk()` → `copy_files()` → `start_app_on_device()`

### Workflow 2: Patch Only (Offline)

To patch an APK without installing it:

```console
android-unpinner patch_apks app.apk
```

This creates `app.unpinned.apk`. The patched APK can be distributed or installed later.

**Function:** `patch_apks()` → `patch_apk_files()` → `patch_apk_file()` ([android_unpinner/__main__.py:389-393]())

### Workflow 3: Manual Step-by-Step

For maximum control, execute each step separately:

```console
# Step 1: Patch the APK
android-unpinner patch_apks app.apk

# Step 2: Install the patched APK
android-unpinner install app.unpinned.apk

# Step 3: Copy Frida resources to device
android-unpinner push_resources

# Step 4: Start the app with injection
android-unpinner start_app com.example.app
```

This workflow is useful for debugging or when you need to modify steps.

### Workflow 4: Working with Installed Apps

To unpin an app already installed on your device:

```console
# Step 1: List packages on device
android-unpinner list_packages

# Step 2: Extract APKs from device
android-unpinner get_apks com.example.app ./output_dir

# Step 3: Patch and reinstall
android-unpinner all ./output_dir/*.apk
```

**Sources:** [android_unpinner/__main__.py:327-467](), [README.md:32-46]()

## CLI Commands Overview

The following table maps CLI commands to their implementing functions:

| Command | Function | Purpose |
|---------|----------|---------|
| `all` | `all_cmd()` | Complete workflow: patch, install, and start |
| `patch_apks` | `patch_apks()` | Patch APK to be debuggable |
| `install` | `install_cmd()` | Install APK(s) on device |
| `push_resources` | `push_resources()` | Copy Frida gadget and scripts |
| `start_app` | `start_app()` | Start app and inject gadget |
| `list_packages` | `list_packages()` | List installed packages |
| `get_apks` | `get_apks()` | Extract APKs from device |
| `package_name` | `package_name()` | Get package name from APK |

### Command Aliases

The tool is available under two names:
- `android-unpinner` (full name)
- `aup` (short alias)

Both commands are functionally identical ([pyproject.toml:39-41]()).

### Command Entry Point Diagram

```mermaid
flowchart TB
    ENTRY["cli() entry point<br/>@click.group()<br/>__main__.py:247-250"]
    
    ALL["@cli.command('all')<br/>all_cmd()<br/>:327-356"]
    PATCH["@cli.command()<br/>patch_apks()<br/>:380-393"]
    INSTALL["@cli.command('install')<br/>install_cmd()<br/>:359-377"]
    PUSH["@cli.command()<br/>push_resources()<br/>:396-404"]
    START["@cli.command()<br/>start_app()<br/>:407-415"]
    LIST["@cli.command()<br/>list_packages()<br/>:418-426"]
    GET["@cli.command()<br/>get_apks()<br/>:436-466"]
    PKG["@cli.command()<br/>package_name()<br/>:429-433"]
    
    ENTRY --> ALL
    ENTRY --> PATCH
    ENTRY --> INSTALL
    ENTRY --> PUSH
    ENTRY --> START
    ENTRY --> LIST
    ENTRY --> GET
    ENTRY --> PKG
```

**Sources:** [android_unpinner/__main__.py:247-470]()

## Global Options

All commands support common options for controlling behavior:

### Verbosity (`-v`, `--verbose`)

Controls logging detail level. Can be specified multiple times:

```console
android-unpinner -v all app.apk      # Info level
android-unpinner -vv all app.apk     # Debug level
```

**Implementation:** [android_unpinner/__main__.py:252-279]()

### Force Mode (`-f`, `--force`)

Automatically confirms all prompts (overwrite files, uninstall app):

```console
android-unpinner -f all app.apk
```

**Implementation:** [android_unpinner/__main__.py:282-294]()

### Device Selection (`-d`, `--device`)

Specifies device serial when multiple devices are connected:

```console
android-unpinner -d emulator-5554 all app.apk
```

**Implementation:** [android_unpinner/__main__.py:313-324]()

### Listen Mode (`-l`, `--listen`)

Configures Frida gadget to expose a server instead of running scripts:

```console
android-unpinner -l all app.apk
```

This allows external Frida clients to connect. Uses `gadget_config_file_listen` instead of `gadget_config_file_script_directory` ([android_unpinner/__main__.py:297-310]()).

## Working with XAPK Files

android-unpinner automatically handles XAPK files (split APK bundles):

```console
android-unpinner all app.xapk
```

### XAPK Processing Flow

```mermaid
flowchart LR
    INPUT["XAPK file"]
    DETECT["find_apks_in_xapk()<br/>Check extension<br/>:107-153"]
    EXTRACT["zipfile.ZipFile()<br/>Extract contents<br/>:134-136"]
    FIND["os.walk()<br/>Find .apk files<br/>:139-145"]
    OUTPUT["List of APK paths"]
    
    INPUT --> DETECT
    DETECT -->|".xapk"| EXTRACT
    DETECT -->|".apk"| OUTPUT
    EXTRACT --> FIND
    FIND --> OUTPUT
```

The tool:
1. Detects XAPK files by extension ([android_unpinner/__main__.py:112]())
2. Extracts to `{filename}_extracted/` directory ([android_unpinner/__main__.py:121]())
3. Finds all APK files recursively ([android_unpinner/__main__.py:139-145]())
4. Processes each APK through the normal pipeline

Split APKs are installed together using `adb install-multiple` ([android_unpinner/__main__.py:102]()).

**Sources:** [android_unpinner/__main__.py:107-167](), [README.md:11]()

## Multiple Devices

When multiple devices are connected, specify the target device:

```console
# List connected devices
adb devices

# Use specific device
android-unpinner -d <serial> all app.apk
```

The device serial is passed to `set_device()` which configures all subsequent ADB commands to target that device ([android_unpinner/__main__.py:313-324]()).

**Sources:** [android_unpinner/__main__.py:313-324]()

## File Naming Convention

Patched APKs use the `.unpinned` suffix before the file extension:

| Original | Patched |
|----------|---------|
| `app.apk` | `app.unpinned.apk` |
| `base.apk` | `base.unpinned.apk` |
| `split_config.arm64_v8a.apk` | `split_config.arm64_v8a.unpinned.apk` |

The tool automatically detects and skips files already named with `.unpinned` to prevent double-patching ([android_unpinner/__main__.py:59-63]()).

**Sources:** [android_unpinner/__main__.py:59-72]()

## Next Steps

After successfully unpinning your first application:

- **Understand the Architecture**: See [Architecture](#3) for how components work together
- **Learn About Commands**: See [CLI Interface](#3.1) for detailed command documentation
- **Explore APK Modification**: See [APK Processing Pipeline](#3.2) to understand how APKs are patched
- **Understand JDWP Injection**: See [JDWP Injection System](#4.1) for how gadget injection works
- **Review Scripts**: See [Certificate Unpinning Scripts](#4.4) to understand what gets executed
- **Configure Advanced Options**: See [Advanced Topics](#9) for custom configurations
- **Troubleshoot Issues**: See [Troubleshooting](#10.3) for common problems and solutions

**Sources:** [android_unpinner/__main__.py:1-471](), [README.md:1-94]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This document provides a high-level overview of android-unpinner's system architecture, explaining how the major components work together to bypass certificate pinning on non-rooted Android devices. For detailed information about specific components, see:
- CLI command reference: [CLI Interface](#3.1)
- APK modification internals: [APK Processing Pipeline](#3.2)
- ADB and JDWP protocol details: [Device Communication](#3.3)
- Frida gadget deployment: [Runtime Instrumentation](#3.4)

## Overview

The android-unpinner architecture consists of four major subsystems that work together in a pipeline to patch, deploy, and instrument Android applications:

```mermaid
graph TB
    subgraph "1. User Interface"
        CLI["CLI Entry Point<br/>(android_unpinner.__main__.cli)"]
    end
    
    subgraph "2. APK Modification"
        XAPK["XAPK Processor<br/>(process_xapks)"]
        PATCH["APK Patcher<br/>(patch_apk_file)"]
        FRIDA_TOOLS["frida_tools.apk<br/>(make_debuggable)"]
        BUILD["Build Tools<br/>(zipalign, sign)"]
    end
    
    subgraph "3. Device Operations"
        ADB_WRAPPER["ADB Wrapper<br/>(platform_tools.adb)"]
        INSTALL["APK Installer<br/>(install_apk)"]
        COPY["Resource Copier<br/>(copy_files)"]
    end
    
    subgraph "4. Runtime Injection"
        START["App Launcher<br/>(start_app_on_device)"]
        JDWP["JDWP Client<br/>(jdwplib.JDWPClient)"]
        GADGET["Frida Gadget<br/>(libgadget.so)"]
    end
    
    CLI --> XAPK
    XAPK --> PATCH
    PATCH --> FRIDA_TOOLS
    FRIDA_TOOLS --> BUILD
    BUILD --> INSTALL
    INSTALL --> ADB_WRAPPER
    INSTALL --> COPY
    COPY --> START
    START --> JDWP
    JDWP --> GADGET
```

**Sources:** [android_unpinner/__main__.py:1-471]()

The tool operates in two distinct phases:

1. **Offline Phase**: APK modification, signing, and installation
2. **Runtime Phase**: Process injection and script execution via JDWP

This separation allows the tool to work on non-rooted devices by leveraging Android's debugging infrastructure rather than requiring system-level privileges.

## System Layers

The architecture is organized into distinct layers, each with specific responsibilities:

### Layer Architecture

```mermaid
graph TB
    subgraph "Layer 1: CLI Orchestration"
        L1_CLI["click.group()<br/>Command dispatcher"]
        L1_CMDS["Commands:<br/>all_cmd, install_cmd,<br/>patch_apks, start_app,<br/>push_resources"]
    end
    
    subgraph "Layer 2: Business Logic"
        L2_PATCH["patch_apk_files()<br/>APK modification workflow"]
        L2_INSTALL["install_apk()<br/>Device installation"]
        L2_COPY["copy_files()<br/>Gadget deployment"]
        L2_START["start_app_on_device()<br/>Launch & inject"]
    end
    
    subgraph "Layer 3: Vendor Integrations"
        L3_FRIDA["vendor.frida_tools.apk<br/>AndroidManifest patching"]
        L3_BUILD["vendor.build_tools<br/>zipalign, sign, package_name"]
        L3_PLATFORM["vendor.platform_tools<br/>adb wrapper"]
        L3_GADGET["vendor.gadget_files<br/>Architecture selection"]
    end
    
    subgraph "Layer 4: Protocol Implementation"
        L4_JDWP["jdwplib.JDWPClient<br/>Debug protocol"]
        L4_ADB["subprocess calls<br/>adb commands"]
    end
    
    subgraph "Layer 5: Target Runtime"
        L5_DEVICE["Android Device<br/>Non-rooted"]
        L5_APP["Target Application<br/>Modified APK"]
    end
    
    L1_CLI --> L1_CMDS
    L1_CMDS --> L2_PATCH
    L1_CMDS --> L2_INSTALL
    L1_CMDS --> L2_COPY
    L1_CMDS --> L2_START
    
    L2_PATCH --> L3_FRIDA
    L2_PATCH --> L3_BUILD
    L2_INSTALL --> L3_PLATFORM
    L2_COPY --> L3_PLATFORM
    L2_COPY --> L3_GADGET
    L2_START --> L3_PLATFORM
    L2_START --> L4_JDWP
    
    L3_FRIDA --> L4_ADB
    L3_BUILD --> L4_ADB
    L3_PLATFORM --> L4_ADB
    
    L4_JDWP --> L5_DEVICE
    L4_ADB --> L5_DEVICE
    L5_DEVICE --> L5_APP
```

**Sources:** [android_unpinner/__main__.py:247-470]()

| Layer | Responsibility | Key Components |
|-------|---------------|----------------|
| CLI Orchestration | User interaction, command routing | `cli()`, `all_cmd()`, `install_cmd()` |
| Business Logic | Workflow coordination, error handling | `patch_apk_files()`, `install_apk()`, `start_app_on_device()` |
| Vendor Integrations | Third-party tool abstraction | `frida_tools`, `build_tools`, `platform_tools` |
| Protocol Implementation | Low-level device communication | `jdwplib.JDWPClient`, ADB subprocess calls |
| Target Runtime | Execution environment | Android OS, modified application |

## Component Interaction Flow

### Complete Unpinning Workflow

```mermaid
flowchart TD
    START["User: android-unpinner all app.apk"]
    
    PARSE["CLI Parser<br/>(click decorators)"]
    VALIDATE["Input Validation<br/>(Path.exists)"]
    
    XAPK_CHECK{"XAPK file?<br/>(find_apks_in_xapk)"}
    EXTRACT["zipfile.ZipFile.extractall()<br/>Extract split APKs"]
    
    PATCH_LOOP["For each APK:<br/>(patch_apk_files)"]
    MAKE_DEBUG["frida_tools.apk.make_debuggable()<br/>Modify AndroidManifest.xml"]
    ZIPALIGN["build_tools.zipalign()<br/>Optimize alignment"]
    SIGN["build_tools.sign()<br/>APK signature"]
    
    CHECK_INSTALLED{"Package exists?<br/>(get_packages)"}
    UNINSTALL["adb uninstall<br/>Remove old app"]
    
    INSTALL{"Multiple APKs?"}
    INSTALL_SINGLE["adb install"]
    INSTALL_MULTI["adb install-multiple"]
    
    DETECT_ARCH["adb shell getprop<br/>ro.product.cpu.abi"]
    SELECT_GADGET["Select gadget_files[abi]<br/>(arm/arm64/x86/x86_64)"]
    PUSH_GADGET["adb push libgadget.so<br/>/data/local/tmp/"]
    PUSH_CONFIG["adb push libgadget.config.so<br/>/data/local/tmp/"]
    PUSH_SCRIPTS["adb push scripts/*<br/>/data/local/tmp/android-unpinner/"]
    
    SET_DEBUG["adb shell am set-debug-app -w"]
    RESOLVE["adb shell cmd package resolve-activity"]
    START_APP["adb shell am start -n"]
    
    GET_PID["adb shell pidof<br/>Retry loop (5x)"]
    FORWARD["adb forward tcp:0 jdwp:{pid}<br/>Get local port"]
    
    JDWP_CONNECT["JDWPClient('127.0.0.1', port)"]
    BREAKPOINT["advance_to_breakpoint()<br/>Landroid/app/Activity;.onCreate"]
    
    COPY_GADGET["client.exec()<br/>cp /data/local/tmp/libgadget.so"]
    COPY_CONFIG["client.exec()<br/>cp libgadget.config.so"]
    LOAD_GADGET["client.load()<br/>System.load()"]
    
    RESUME["send_command(RESUME_VM)<br/>Continue execution"]
    DONE["App running with<br/>unpinning active"]
    
    START --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> XAPK_CHECK
    
    XAPK_CHECK -->|Yes| EXTRACT
    XAPK_CHECK -->|No| PATCH_LOOP
    EXTRACT --> PATCH_LOOP
    
    PATCH_LOOP --> MAKE_DEBUG
    MAKE_DEBUG --> ZIPALIGN
    ZIPALIGN --> SIGN
    
    SIGN --> CHECK_INSTALLED
    CHECK_INSTALLED -->|Yes| UNINSTALL
    CHECK_INSTALLED -->|No| INSTALL
    UNINSTALL --> INSTALL
    
    INSTALL -->|Single| INSTALL_SINGLE
    INSTALL -->|Multiple| INSTALL_MULTI
    INSTALL_SINGLE --> DETECT_ARCH
    INSTALL_MULTI --> DETECT_ARCH
    
    DETECT_ARCH --> SELECT_GADGET
    SELECT_GADGET --> PUSH_GADGET
    PUSH_GADGET --> PUSH_CONFIG
    PUSH_CONFIG --> PUSH_SCRIPTS
    
    PUSH_SCRIPTS --> SET_DEBUG
    SET_DEBUG --> RESOLVE
    RESOLVE --> START_APP
    
    START_APP --> GET_PID
    GET_PID --> FORWARD
    FORWARD --> JDWP_CONNECT
    
    JDWP_CONNECT --> BREAKPOINT
    BREAKPOINT --> COPY_GADGET
    COPY_GADGET --> COPY_CONFIG
    COPY_CONFIG --> LOAD_GADGET
    
    LOAD_GADGET --> RESUME
    RESUME --> DONE
```

**Sources:** [android_unpinner/__main__.py:338-356](), [android_unpinner/__main__.py:193-239](), [android_unpinner/__main__.py:170-191]()

This workflow represents the `all` command, which executes the complete pipeline. Other commands expose individual stages for flexibility.

## Core Processing Modules

### Module Dependencies

```mermaid
graph LR
    subgraph "Main Module"
        MAIN["__main__.py<br/>Entry point & orchestration"]
    end
    
    subgraph "Protocol Layer"
        JDWP["jdwplib.py<br/>JDWPClient class<br/>Commands enum<br/>Binary protocol"]
    end
    
    subgraph "Vendor Modules"
        FRIDA["vendor/frida_tools/__init__.py<br/>apk.py (make_debuggable)"]
        BUILD["vendor/build_tools/__init__.py<br/>zipalign(), sign(),<br/>package_name()"]
        PLATFORM["vendor/platform_tools/__init__.py<br/>adb(), set_device()"]
        GADGET_CONFIG["vendor/__init__.py<br/>gadget_config_file_*<br/>gadget_files dict"]
    end
    
    subgraph "Binary Assets"
        ADB_BIN["platform_tools/darwin/<br/>platform_tools/linux/<br/>platform_tools/win32/"]
        BUILD_BIN["build_tools/darwin/<br/>build_tools/linux/<br/>build_tools/win32/"]
        GADGET_BIN["frida/arm/libgadget.so<br/>frida/arm64/libgadget.so<br/>frida/x86/libgadget.so<br/>frida/x86_64/libgadget.so"]
        SCRIPTS["scripts/httptoolkit-unpinner.js<br/>scripts/hide-debugger.js"]
    end
    
    MAIN --> JDWP
    MAIN --> FRIDA
    MAIN --> BUILD
    MAIN --> PLATFORM
    MAIN --> GADGET_CONFIG
    
    PLATFORM --> ADB_BIN
    BUILD --> BUILD_BIN
    GADGET_CONFIG --> GADGET_BIN
    GADGET_CONFIG --> SCRIPTS
```

**Sources:** [android_unpinner/__main__.py:1-21]()

### Key Constants and Configuration

The main module defines critical constants used throughout the system:

| Constant | Value | Purpose |
|----------|-------|---------|
| `LIBGADGET` | `"libgadget.so"` | Frida gadget library name |
| `LIBGADGET_CONF` | `"libgadget.config.so"` | Gadget configuration file name |
| `gadget_config_file` | `gadget_config_file_script_directory` | Default gadget mode (script execution) |
| `force` | `False` | Global flag for skipping confirmation prompts |

**Sources:** [android_unpinner/__main__.py:22-28]()

The `gadget_config_file` can be switched to `gadget_config_file_listen` via the `--listen` flag, which changes the gadget behavior from executing scripts to exposing a Frida server for manual scripting.

## Data Flow and Transformations

### APK Transformation Pipeline

```mermaid
flowchart LR
    INPUT["Original APK<br/>or XAPK"]
    
    subgraph "XAPK Processing"
        DETECT["Detect .xapk extension"]
        UNZIP["zipfile.ZipFile.extractall()"]
        FIND["Walk directory tree<br/>Find *.apk files"]
    end
    
    subgraph "APK Patching"
        READ["Read APK structure"]
        MANIFEST["Parse AndroidManifest.xml<br/>(binary XML format)"]
        INJECT["Inject debuggable=true<br/>application attribute"]
        REPACK["Repackage APK"]
    end
    
    subgraph "Build Processing"
        ALIGN["zipalign -f 4<br/>Align to 4-byte boundaries"]
        SIGN_APK["apksigner sign<br/>--ks android-unpinner.jks"]
        VERIFY["apksigner verify"]
    end
    
    OUTPUT["*.unpinned.apk<br/>Ready for installation"]
    
    INPUT --> DETECT
    DETECT -->|XAPK| UNZIP
    DETECT -->|APK| READ
    UNZIP --> FIND
    FIND --> READ
    
    READ --> MANIFEST
    MANIFEST --> INJECT
    INJECT --> REPACK
    
    REPACK --> ALIGN
    ALIGN --> SIGN_APK
    SIGN_APK --> VERIFY
    VERIFY --> OUTPUT
```

**Sources:** [android_unpinner/__main__.py:30-51](), [android_unpinner/__main__.py:107-153]()

### Runtime Injection Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as __main__.py
    participant ADB as platform_tools.adb()
    participant Device as Android Device
    participant JDWP as jdwplib.JDWPClient
    participant App as Target App Process
    
    User->>CLI: start_app_on_device(package_name)
    CLI->>ADB: shell am set-debug-app -w
    ADB->>Device: Configure debuggable mode
    
    CLI->>ADB: shell cmd package resolve-activity
    ADB->>Device: Get main activity name
    Device-->>CLI: Activity class name
    
    CLI->>ADB: shell am start -n {activity}
    ADB->>Device: Launch app (suspended)
    Device->>App: Create process (waiting for debugger)
    
    CLI->>ADB: shell pidof {package_name}
    ADB->>Device: Query PID
    Device-->>CLI: Process ID
    
    CLI->>ADB: forward tcp:0 jdwp:{pid}
    ADB-->>CLI: Local port number
    
    CLI->>JDWP: JDWPClient("127.0.0.1", port)
    JDWP->>Device: JDWP handshake
    Device-->>JDWP: Connection established
    
    JDWP->>JDWP: advance_to_breakpoint("Activity", "onCreate")
    JDWP->>App: Set breakpoint on Activity.onCreate
    JDWP->>App: Resume VM
    App-->>JDWP: Breakpoint hit event
    
    JDWP->>App: exec("cp /data/local/tmp/libgadget.so ...")
    JDWP->>App: exec("cp /data/local/tmp/libgadget.config.so ...")
    JDWP->>App: load("/data/data/{pkg}/libgadget.so")
    App->>App: System.load() executes
    App->>App: Frida gadget initializes
    App->>App: Load & execute scripts
    
    JDWP->>App: send_command(RESUME_VM)
    App->>App: Continue execution
    App-->>User: App running with unpinning active
```

**Sources:** [android_unpinner/__main__.py:193-239]()

## Architecture-Specific Component Selection

The system automatically selects the correct binary components based on host and target platforms:

### Platform Selection Logic

```mermaid
graph TB
    subgraph "Host Platform Detection"
        HOST["sys.platform"]
        HOST --> HOST_CHECK{"Platform value?"}
    end
    
    subgraph "Darwin (macOS)"
        D_ADB["darwin/adb"]
        D_AAPT["darwin/aapt2"]
        D_ALIGN["darwin/zipalign"]
        D_SIGN["darwin/apksigner"]
    end
    
    subgraph "Linux"
        L_ADB["linux/adb"]
        L_AAPT["linux/aapt2"]
        L_ALIGN["linux/zipalign"]
        L_SIGN["linux/apksigner"]
    end
    
    subgraph "Windows"
        W_ADB["win32/adb.exe"]
        W_AAPT["win32/aapt2.exe"]
        W_ALIGN["win32/zipalign.exe"]
        W_SIGN["win32/apksigner.bat"]
    end
    
    subgraph "Target Architecture Detection"
        TARGET["adb shell getprop<br/>ro.product.cpu.abi"]
        TARGET --> TARGET_CHECK{"ABI value?"}
    end
    
    subgraph "ARM Variants"
        ARM32["armeabi-v7a<br/>→ gadget_files['arm']"]
        ARM64["arm64-v8a<br/>→ gadget_files['arm64']"]
    end
    
    subgraph "x86 Variants"
        X86_32["x86<br/>→ gadget_files['x86']"]
        X86_64["x86_64<br/>→ gadget_files['x86_64']"]
    end
    
    HOST_CHECK -->|darwin| D_ADB
    HOST_CHECK -->|darwin| D_AAPT
    HOST_CHECK -->|darwin| D_ALIGN
    HOST_CHECK -->|darwin| D_SIGN
    
    HOST_CHECK -->|linux| L_ADB
    HOST_CHECK -->|linux| L_AAPT
    HOST_CHECK -->|linux| L_ALIGN
    HOST_CHECK -->|linux| L_SIGN
    
    HOST_CHECK -->|win32| W_ADB
    HOST_CHECK -->|win32| W_AAPT
    HOST_CHECK -->|win32| W_ALIGN
    HOST_CHECK -->|win32| W_SIGN
    
    TARGET_CHECK -->|armeabi-v7a| ARM32
    TARGET_CHECK -->|arm64-v8a| ARM64
    TARGET_CHECK -->|x86| X86_32
    TARGET_CHECK -->|x86_64| X86_64
```

**Sources:** [android_unpinner/__main__.py:176-183]()

The architecture detection happens at runtime during the `copy_files()` function, with a fallback to `arm64` if the detected ABI is not in the `gadget_files` dictionary. The special case mapping `armeabi-v7a` → `arm` ensures compatibility with 32-bit ARM devices.

## Configuration Modes

The system supports two Frida gadget configuration modes:

### Gadget Configuration Selection

```mermaid
graph LR
    subgraph "Configuration Options"
        DEFAULT["Default Mode<br/>--listen not specified"]
        LISTEN["Listen Mode<br/>--listen flag"]
    end
    
    subgraph "Configuration Files"
        SCRIPT_DIR["gadget_config_file_script_directory<br/>Automatically execute scripts<br/>from /data/local/tmp/android-unpinner/"]
        LISTEN_CONF["gadget_config_file_listen<br/>Expose TCP server<br/>Allow external Frida client"]
    end
    
    subgraph "Runtime Behavior"
        AUTO["Auto-execute:<br/>httptoolkit-unpinner.js<br/>hide-debugger.js"]
        MANUAL["Wait for connection:<br/>User controls script execution<br/>via frida CLI"]
    end
    
    DEFAULT --> SCRIPT_DIR
    LISTEN --> LISTEN_CONF
    
    SCRIPT_DIR --> AUTO
    LISTEN_CONF --> MANUAL
```

**Sources:** [android_unpinner/__main__.py:297-310](), [android_unpinner/__main__.py:27]()

| Mode | Configuration File | Use Case |
|------|-------------------|----------|
| Script Directory (default) | `gadget_config_file_script_directory` | Automatic unpinning with bundled scripts |
| Listen | `gadget_config_file_listen` | Manual scripting and interactive debugging |

The configuration mode is set globally via the `--listen` option callback, which modifies the `gadget_config_file` global variable before any operations execute.

## Error Handling and Validation

The system includes several validation points to ensure correct operation:

### Validation Flow

```mermaid
graph TB
    subgraph "Pre-flight Checks"
        FILE_EXISTS["Path.exists()<br/>Validate input files"]
        DEVICE_CHECK["ensure_device_connected()<br/>adb get-state"]
    end
    
    subgraph "APK Validation"
        PKG_CHECK["build_tools.package_name()<br/>Extract package name"]
        MULTI_PKG{"Multiple package names?"}
        PKG_ERROR["RuntimeError:<br/>Different package names"]
    end
    
    subgraph "Installation Validation"
        INSTALLED{"Package in get_packages()?"}
        CONFIRM["click.confirm()<br/>User approval for uninstall"]
    end
    
    subgraph "Runtime Validation"
        PID_RETRY["Retry loop (5 iterations)<br/>Wait for pidof to return"]
        PID_FAIL["CalledProcessError:<br/>Process not started"]
    end
    
    FILE_EXISTS --> DEVICE_CHECK
    DEVICE_CHECK --> PKG_CHECK
    PKG_CHECK --> MULTI_PKG
    MULTI_PKG -->|Yes| PKG_ERROR
    MULTI_PKG -->|No| INSTALLED
    INSTALLED -->|Yes| CONFIRM
    INSTALLED -->|No| PID_RETRY
    CONFIRM --> PID_RETRY
    PID_RETRY -->|Success| Continue
    PID_RETRY -->|5 failures| PID_FAIL
```

**Sources:** [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:344-350](), [android_unpinner/__main__.py:203-213]()

The retry mechanism for obtaining the process ID is critical because there's a race condition between when `am start` returns and when the process actually appears in the process table.

## Key Design Decisions

The architecture reflects several important design decisions:

1. **Self-Contained Distribution**: All dependencies (ADB, build tools, Frida gadgets) are bundled to eliminate external installation requirements.

2. **Two-Phase Approach**: Offline APK modification followed by runtime injection separates concerns and allows partial workflows (e.g., patch-only or inject-only).

3. **Minimal APK Changes**: Only `AndroidManifest.xml` is modified; `classes.dex` remains untouched, reducing detection surface.

4. **JDWP Over Root**: Uses debugging protocol instead of requiring root access, enabling operation on locked-down devices.

5. **Global State via Callbacks**: Click option callbacks modify global variables (`force`, `gadget_config_file`) before command execution, providing a simple configuration mechanism.

6. **Architecture Auto-Detection**: Runtime detection of device CPU architecture ensures correct gadget deployment without user intervention.

**Sources:** [README.md:1-94](), [android_unpinner/__main__.py:282-324]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed documentation of the Click-based command-line interface (CLI) for android-unpinner. It covers all available commands, their arguments and options, global flags, and the internal structure of the CLI implementation.

For information about the underlying operations these commands invoke (APK patching, device communication, etc.), see [APK Processing Pipeline](#3.2), [Device Communication](#3.3), and [Runtime Instrumentation](#3.4).

## CLI Framework

The CLI is built using `rich-click`, a wrapper around Click that provides enhanced terminal formatting with the Rich library. The system provides two equivalent entry points:

| Entry Point | Description |
|-------------|-------------|
| `android-unpinner` | Full command name |
| `aup` | Abbreviated alias |

Both entry points invoke the same `cli()` function and support identical commands and options.

```mermaid
graph LR
    subgraph "Entry Points"
        EP1["android-unpinner<br/>(CLI executable)"]
        EP2["aup<br/>(CLI executable)"]
    end
    
    subgraph "Python Module"
        CLI["cli()<br/>Click group"]
        MAIN["__main__.py"]
    end
    
    EP1 --> CLI
    EP2 --> CLI
    CLI --> MAIN
```

**Sources:** [pyproject.toml:39-41](), [android_unpinner/__main__.py:247-249]()

## Command Architecture

The CLI implements a single-level command structure with a root group and multiple subcommands. Each command is implemented as a decorated Python function that performs a specific operation.

```mermaid
graph TD
    ROOT["cli()<br/>Root command group"]
    
    ROOT --> ALL["all<br/>all_cmd()"]
    ROOT --> INSTALL["install<br/>install_cmd()"]
    ROOT --> PATCH["patch_apks<br/>patch_apks()"]
    ROOT --> PUSH["push_resources<br/>push_resources()"]
    ROOT --> START["start_app<br/>start_app()"]
    ROOT --> LIST["list_packages<br/>list_packages()"]
    ROOT --> PKG["package_name<br/>package_name()"]
    ROOT --> GET["get_apks<br/>get_apks()"]
    
    ALL --> |"Calls"| PATCH_FILES["patch_apk_files()"]
    ALL --> |"Calls"| INST["install_apk()"]
    ALL --> |"Calls"| COPY["copy_files()"]
    ALL --> |"Calls"| START_DEV["start_app_on_device()"]
    
    INSTALL --> INST
    PATCH --> PATCH_FILES
    PUSH --> COPY
    START --> START_DEV
```

**Sources:** [android_unpinner/__main__.py:247-470]()

## Global Options

The CLI provides four global options that can be used with most commands. These options are implemented as reusable Click option decorators that are applied to individual commands.

### Verbosity Option (`-v/--verbose`)

Controls logging output verbosity. Can be specified multiple times for increased verbosity.

| Flag | Level | Behavior |
|------|-------|----------|
| (none) | INFO | Standard informational messages, JDWP logs suppressed |
| `-v` | INFO | All informational messages including JDWP |
| `-vv` | DEBUG | Full debug output |

The verbosity callback configures the Python logging system with `RichHandler` for formatted terminal output.

**Sources:** [android_unpinner/__main__.py:252-279]()

### Force Option (`-f/--force`)

Bypasses all interactive confirmation prompts by automatically answering "yes". This is useful for automated workflows or when user intervention is not available.

When enabled, the following prompts are skipped:
- File overwrite confirmations
- App uninstallation warnings (removes existing app with all data)

**Sources:** [android_unpinner/__main__.py:282-294]()

### Listen Option (`-l/--listen`)

Configures the Frida gadget to operate in "listen" mode instead of "script-directory" mode. In listen mode, the gadget exposes a server that external Frida tools can connect to, rather than automatically executing the bundled unpinning scripts.

This option modifies the global `gadget_config_file` variable to use `gadget_config_file_listen` instead of the default `gadget_config_file_script_directory`.

**Sources:** [android_unpinner/__main__.py:297-310](), [android_unpinner/__main__.py:27]()

### Device Option (`-d/--device`)

Specifies which device to use when multiple Android devices are connected via ADB. The value should be a device serial number as reported by `adb devices`.

The callback invokes `set_device()` from the platform_tools module to configure the ADB wrapper.

**Sources:** [android_unpinner/__main__.py:313-324]()

## Command Reference

### `all` Command

The primary workflow command that performs all steps needed to unpin an application: patch, install, deploy resources, and start with injection.

```mermaid
flowchart TD
    START["all command invoked"] --> XAPK["process_xapks()<br/>Handle XAPK files"]
    XAPK --> VALIDATE["Validate package names"]
    VALIDATE --> PATCH["patch_apk_files()<br/>Make debuggable"]
    PATCH --> INSTALL["install_apk()<br/>Install on device"]
    INSTALL --> COPY["copy_files()<br/>Push gadget & scripts"]
    COPY --> START["start_app_on_device()<br/>Inject & run"]
    START --> DONE["Success"]
```

**Signature:**
```
android-unpinner all [OPTIONS] APK_FILES...
```

**Arguments:**
- `APK_FILES`: One or more APK or XAPK files. Multiple APKs are supported for split APK installations.

**Options:**
- `-v/--verbose`: Verbosity control
- `-f/--force`: Skip confirmation prompts
- `-l/--listen`: Configure gadget in listen mode
- `-d/--device`: Target device serial

**Behavior:**
1. Processes XAPK files by extracting contained APKs
2. Validates that all APKs have the same package name
3. Patches each APK to be debuggable (creates `*.unpinned.apk` files)
4. Uninstalls existing app if present (with confirmation unless forced)
5. Installs patched APK(s) using `adb install` or `adb install-multiple`
6. Copies Frida gadget and unpinning scripts to `/data/local/tmp/`
7. Starts app in debug mode and injects Frida gadget via JDWP

**Sources:** [android_unpinner/__main__.py:327-357]()

### `install` Command

Installs an APK or XAPK package on the device without patching or injection.

**Signature:**
```
android-unpinner install [OPTIONS] APK_FILES...
```

**Arguments:**
- `APK_FILES`: One or more APK or XAPK files

**Options:**
- `-v/--verbose`: Verbosity control
- `-f/--force`: Skip confirmation prompts
- `-d/--device`: Target device serial

**Behavior:**
1. Processes XAPK files if provided
2. Uninstalls existing app if present
3. Installs APK(s) using `adb install` or `adb install-multiple`

**Sources:** [android_unpinner/__main__.py:359-378]()

### `patch_apks` Command

Patches one or more APK files to be debuggable, without installing them.

**Signature:**
```
android-unpinner patch_apks [OPTIONS] APKS...
```

**Arguments:**
- `APKS`: One or more APK or XAPK files to patch

**Options:**
- `-v/--verbose`: Verbosity control
- `-f/--force`: Skip file overwrite prompts

**Behavior:**
1. Processes XAPK files if provided
2. For each APK, creates a patched version named `*.unpinned.apk`
3. Skips APKs already named `*.unpinned.apk`
4. Reuses existing patched files if found

The patching process involves:
- Making the APK debuggable via `frida_tools.apk.make_debuggable()`
- Zipaligning the modified APK via `build_tools.zipalign()`
- Re-signing with the bundled keystore via `build_tools.sign()`

**Sources:** [android_unpinner/__main__.py:380-393](), [android_unpinner/__main__.py:30-51](), [android_unpinner/__main__.py:53-72]()

### `push_resources` Command

Copies the Frida gadget library and unpinning scripts to the device without installing any APK.

**Signature:**
```
android-unpinner push_resources [OPTIONS]
```

**Options:**
- `-v/--verbose`: Verbosity control
- `-f/--force`: Not used by this command
- `-l/--listen`: Configure gadget in listen mode
- `-d/--device`: Target device serial

**Behavior:**
1. Detects device CPU architecture via `adb shell getprop ro.product.cpu.abi`
2. Maps architecture to appropriate gadget binary (arm, arm64, x86, x86_64)
3. Pushes gadget library to `/data/local/tmp/libgadget.so`
4. Pushes gadget config to `/data/local/tmp/libgadget.config.so`
5. Pushes all scripts from `android_unpinner/scripts/` to `/data/local/tmp/android-unpinner/`

**Architecture Mapping:**
- `armeabi-v7a` → `arm`
- `arm64-v8a` → `arm64`
- `x86` → `x86`
- `x86_64` → `x86_64`
- Default fallback: `arm64`

**Sources:** [android_unpinner/__main__.py:396-405](), [android_unpinner/__main__.py:170-191]()

### `start_app` Command

Starts an already-installed application in debug mode and injects the Frida gadget.

**Signature:**
```
android-unpinner start_app [OPTIONS] PACKAGE_NAME
```

**Arguments:**
- `PACKAGE_NAME`: Android package identifier (e.g., `com.example.app`)

**Options:**
- `-v/--verbose`: Verbosity control
- `-f/--force`: Not used by this command
- `-d/--device`: Target device serial

**Behavior:**
1. Configures package as debuggable via `adb shell am set-debug-app -w`
2. Resolves main activity using `adb shell cmd package resolve-activity`
3. Starts activity via `adb shell am start`
4. Obtains process ID via `adb shell pidof`
5. Forwards JDWP port via `adb forward tcp:0 jdwp:{pid}`
6. Establishes JDWP connection to inject gadget
7. Sets breakpoint at `android.app.Activity.onCreate`
8. Copies gadget files from `/data/local/tmp/` to `/data/data/{package}/`
9. Loads gadget via `System.load()`
10. Resumes VM execution

**Sources:** [android_unpinner/__main__.py:407-416](), [android_unpinner/__main__.py:193-240]()

### `list_packages` Command

Lists all packages installed on the connected device.

**Signature:**
```
android-unpinner list_packages [OPTIONS]
```

**Options:**
- `-v/--verbose`: Verbosity control
- `-d/--device`: Target device serial

**Behavior:**
1. Queries installed packages via `adb shell pm list packages`
2. Strips `package:` prefix from each line
3. Sorts and prints package names

**Sources:** [android_unpinner/__main__.py:418-427](), [android_unpinner/__main__.py:242-244]()

### `package_name` Command

Extracts the package name from a local APK file without requiring a device connection.

**Signature:**
```
android-unpinner package_name APK_FILE
```

**Arguments:**
- `APK_FILE`: Path to an APK file

**Behavior:**
- Uses `build_tools.package_name()` to extract the package identifier from the APK's manifest
- Prints the package name to stdout

**Sources:** [android_unpinner/__main__.py:429-433]()

### `get_apks` Command

Retrieves all APK files for an installed package from the device to a local directory.

**Signature:**
```
android-unpinner get_apks [OPTIONS] PACKAGE OUTDIR
```

**Arguments:**
- `PACKAGE`: Package name to retrieve
- `OUTDIR`: Output directory for APK files

**Options:**
- `-v/--verbose`: Verbosity control
- `-f/--force`: Skip file overwrite prompts
- `-d/--device`: Target device serial

**Behavior:**
1. Validates package exists on device
2. Queries APK paths via `adb shell pm path {package}`
3. Creates output directory if needed
4. Pulls each APK file via `adb pull`
5. Prompts for confirmation before overwriting existing files

**Sources:** [android_unpinner/__main__.py:436-467]()

## XAPK Processing

Several commands support XAPK files (a container format for split APKs). When an XAPK file is detected, it is automatically extracted before processing.

```mermaid
flowchart LR
    INPUT["Input file"] --> CHECK{"Extension<br/>.xapk?"}
    CHECK -->|"Yes"| EXTRACT["find_apks_in_xapk()<br/>Extract to directory"]
    CHECK -->|"No"| DIRECT["Use file directly"]
    EXTRACT --> APKS["List of APK paths"]
    DIRECT --> APKS
    APKS --> PROCESS["Continue with<br/>APK processing"]
```

The extraction process:
1. Creates a directory named `{filename}_extracted`
2. Unzips the XAPK file
3. Recursively searches for `.apk` files
4. Returns list of all found APK paths

**Sources:** [android_unpinner/__main__.py:107-154](), [android_unpinner/__main__.py:156-167]()

## Error Handling and Safety Prompts

The CLI includes several safety mechanisms to prevent accidental data loss:

### Interactive Confirmations

Unless `--force` is specified, the following operations require user confirmation:

| Operation | Prompt | Location |
|-----------|--------|----------|
| APK overwrite | "Overwrite existing file: {path}?" | [android_unpinner/__main__.py:35-38]() |
| App uninstall | "About to install patched APK. This removes the existing app with all its data. Continue?" | [android_unpinner/__main__.py:92-95]() |
| Retrieved APK overwrite | "Overwrite existing file: {path}?" | [android_unpinner/__main__.py:460-462]() |

### Device Connection Validation

Commands that require device communication check for connectivity before executing:

```python
def ensure_device_connected() -> None:
    try:
        adb("get-state")
    except subprocess.CalledProcessError:
        raise RuntimeError("No device connected via ADB.")
```

This check is performed by: `install`, `push_resources`, `start_app`, `list_packages`, and `get_apks`.

**Sources:** [android_unpinner/__main__.py:75-79]()

### Package Validation

The `all` command validates that all provided APKs belong to the same package to prevent installation conflicts:

```python
package_names = {build_tools.package_name(apk) for apk in apk_files}
if len(package_names) > 1:
    raise RuntimeError(
        "Detected multiple APKs with different package names, aborting."
    )
```

**Sources:** [android_unpinner/__main__.py:345-349]()

## Option Implementation Pattern

Global options are implemented as reusable Click option decorators with callbacks that modify global state or configure subsystems:

```mermaid
graph LR
    OPT["Option Decorator"] --> CB["Callback Function"]
    CB --> |"Modifies"| GLOBAL["Global Variable<br/>or Subsystem"]
    
    GLOBAL --> CMD["Command Function"]
    
    subgraph "Examples"
        V_OPT["verbosity_option"] --> V_CB["_verbosity()"]
        V_CB --> LOGGING["logging config"]
        
        F_OPT["force_option"] --> F_CB["_force()"]
        F_CB --> F_VAR["force = True"]
        
        L_OPT["listen_option"] --> L_CB["_listen()"]
        L_CB --> G_VAR["gadget_config_file"]
        
        D_OPT["device_option"] --> D_CB["_device()"]
        D_CB --> ADB_CFG["set_device()"]
    end
```

This pattern allows options to configure the environment before the command function executes, without needing to pass option values explicitly through the function signature.

**Sources:** [android_unpinner/__main__.py:252-324]()

## Logging and Output

The CLI uses Python's `logging` module with `RichHandler` for formatted console output. Log levels are controlled by the `-v/--verbose` flag.

**Standard Output:**
- `logging.info()`: Primary user-facing messages
- `logging.warning()`: Non-fatal issues (e.g., reusing existing files)
- `logging.debug()`: Internal details (e.g., PIDs, ports)

**Special Handling:**
- JDWP library logs are suppressed at default verbosity to reduce noise
- Successful completion messages use emoji: "All done! 🎉"
- Rich traceback is enabled for better error display

**Sources:** [android_unpinner/__main__.py:252-269](), [android_unpinner/__main__.py:249]()

---

# Page: APK Processing Pipeline

# APK Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/build_tools/__init__.py](android_unpinner/vendor/build_tools/__init__.py)
- [android_unpinner/vendor/frida_tools/apk.py](android_unpinner/vendor/frida_tools/apk.py)

</details>



## Purpose and Scope

This document describes the APK modification workflow that transforms standard Android Application Packages (APKs) into debuggable versions suitable for Frida gadget injection. The pipeline handles both single APK files and XAPK bundles (which contain split APKs), performs binary manifest modification, and produces signed, aligned output files.

For information about runtime gadget deployment, see [Runtime Instrumentation](#3.4). For details on the binary XML format, see [Binary XML Manipulation](#9.2). For build tool configuration, see [Build Tools Integration](#5.2).

## Pipeline Overview

The APK processing pipeline consists of four sequential stages that transform input files into instrumentation-ready APKs:

```mermaid
flowchart LR
    INPUT["Input<br/>(APK or XAPK)"]
    XAPK["XAPK Extraction<br/>find_apks_in_xapk()"]
    DEBUG["Make Debuggable<br/>frida_tools.apk.make_debuggable()"]
    ALIGN["Zipalign<br/>build_tools.zipalign()"]
    SIGN["Sign APK<br/>build_tools.sign()"]
    OUTPUT["Output<br/>*.unpinned.apk"]
    
    INPUT --> XAPK
    XAPK --> DEBUG
    DEBUG --> ALIGN
    ALIGN --> SIGN
    SIGN --> OUTPUT
```

**Sources:** [android_unpinner/__main__.py:30-72](), [android_unpinner/__main__.py:107-167]()

## Pipeline Stages

### Stage 1: XAPK Extraction

XAPK files are ZIP archives containing multiple split APK files for a single application. The `find_apks_in_xapk()` function extracts these files to a temporary directory.

```mermaid
flowchart TD
    START["XAPK File Input"]
    CHECK{".xapk<br/>extension?"}
    EXTRACT["Extract ZIP<br/>zipfile.ZipFile.extractall()"]
    WALK["Walk Directory Tree<br/>os.walk()"]
    FILTER["Filter .apk Files"]
    RETURN["Return list[Path]"]
    BYPASS["Return [original_path]"]
    
    START --> CHECK
    CHECK -->|Yes| EXTRACT
    CHECK -->|No| BYPASS
    EXTRACT --> WALK
    WALK --> FILTER
    FILTER --> RETURN
```

The extraction process:

| Step | Function | Location |
|------|----------|----------|
| Detection | Check `.xapk` extension | [android_unpinner/__main__.py:112]() |
| Extraction | `zipfile.ZipFile().extractall()` | [android_unpinner/__main__.py:134-136]() |
| Discovery | `os.walk()` to find APKs | [android_unpinner/__main__.py:139-144]() |
| Output | List of APK `Path` objects | [android_unpinner/__main__.py:146]() |

**Sources:** [android_unpinner/__main__.py:107-153](), [android_unpinner/__main__.py:156-167]()

### Stage 2: Debuggable Modification

The core transformation makes APKs debuggable by injecting the `android:debuggable="true"` attribute into the AndroidManifest.xml file's `<application>` tag. This is performed at the binary XML level without decompiling.

```mermaid
flowchart TB
    OPEN["Open APK as ZipFile"]
    ITERATE["Iterate Archive Entries"]
    FIND{{"Filename ==<br/>'AndroidManifest.xml'?"}}
    PARSE["Parse Binary XML<br/>BinaryXML()"]
    
    subgraph "Binary XML Modification"
        POOL["Extract STRING_POOL<br/>StringPool()"]
        APPEND["Append 'debuggable' string<br/>StringPool.append_str()"]
        RESMAP["Update RESOURCE_MAP<br/>ResourceMap.add_debuggable()"]
        ELEMENT["Find application START_ELEMENT<br/>StartElement()"]
        INSERT["Insert debuggable attribute<br/>StartElement.insert_debuggable()"]
    end
    
    REPACK["Repack Modified Manifest"]
    COPY["Copy Other Files Unchanged"]
    OUTPUT["Write New APK"]
    
    OPEN --> ITERATE
    ITERATE --> FIND
    FIND -->|Yes| PARSE
    FIND -->|No| COPY
    PARSE --> POOL
    POOL --> APPEND
    APPEND --> RESMAP
    RESMAP --> ELEMENT
    ELEMENT --> INSERT
    INSERT --> REPACK
    REPACK --> OUTPUT
    COPY --> OUTPUT
```

The modification process operates on binary XML chunks:

| Chunk Type | Class | Operation |
|------------|-------|-----------|
| `STRING_POOL` (0x001) | `StringPool` | Append `"debuggable"` string |
| `RESOURCE_MAP` (0x180) | `ResourceMap` | Add resource ID `0x101000F` |
| `START_ELEMENT` (0x102) | `StartElement` | Insert attribute with value `true` |

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61](), [android_unpinner/__main__.py:40-44]()

#### Binary XML Chunk Structure

The `make_debuggable()` function modifies the binary representation without XML parsing:

```mermaid
graph TB
    subgraph "Binary XML File Structure"
        XML["XML Chunk Header<br/>ChunkType.XML (0x003)"]
        POOL["STRING_POOL Chunk<br/>ChunkType.STRING_POOL (0x001)"]
        RMAP["RESOURCE_MAP Chunk<br/>ChunkType.RESOURCE_MAP (0x180)"]
        START["START_ELEMENT Chunks<br/>ChunkType.START_ELEMENT (0x102)"]
        
        XML --> POOL
        POOL --> RMAP
        RMAP --> START
    end
    
    subgraph "Modification Operations"
        OP1["StringPool.append_str()<br/>Adds 'debuggable' to pool"]
        OP2["ResourceMap.add_debuggable()<br/>Adds 0x101000F resource"]
        OP3["StartElement.insert_debuggable()<br/>Injects BOOL attribute"]
    end
    
    POOL -.-> OP1
    RMAP -.-> OP2
    START -.-> OP3
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:63-80](), [android_unpinner/vendor/frida_tools/apk.py:196-309]()

### Stage 3: Zipalign

The `zipalign` tool optimizes APK file alignment to improve runtime memory mapping efficiency. Uncompressed data in the APK is aligned to 4-byte boundaries.

```mermaid
flowchart LR
    INPUT["Modified APK"]
    ALIGN["zipalign_binary<br/>-p 4"]
    TEMP["*.aligned.apk"]
    REPLACE["Rename to original"]
    OUTPUT["Aligned APK"]
    
    INPUT --> ALIGN
    ALIGN --> TEMP
    TEMP --> REPLACE
    REPLACE --> OUTPUT
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-p` | Flag | Align page boundaries (4KB for memory mapping) |
| `4` | Bytes | Alignment boundary for uncompressed data |

The process creates a temporary `.aligned.apk` file, then replaces the original to maintain the same filename.

**Sources:** [android_unpinner/vendor/build_tools/__init__.py:22-31]()

### Stage 4: Signing

APKs must be cryptographically signed before installation. The pipeline uses a bundled keystore and the `apksigner` tool:

```mermaid
flowchart LR
    ALIGNED["Aligned APK"]
    KEYSTORE["android-unpinner.jks<br/>(RSA 2048-bit)"]
    SIGNER["apksigner_binary<br/>sign --v4-signing-enabled false"]
    OUTPUT["Signed APK<br/>*.unpinned.apk"]
    
    ALIGNED --> SIGNER
    KEYSTORE --> SIGNER
    SIGNER --> OUTPUT
```

Signing configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--ks` | `android-unpinner.jks` | Keystore file path |
| `--ks-pass` | `pass:correcthorsebatterystaple` | Keystore password |
| `--ks-key-alias` | `android-unpinner` | Key alias in keystore |
| `--v4-signing-enabled` | `false` | Disable v4 signatures (compatibility) |

**Note:** The keystore password is hardcoded for convenience. The signing key is not secret since modified APKs are for local testing only.

**Sources:** [android_unpinner/vendor/build_tools/__init__.py:34-49]()

## Implementation Architecture

### Entry Points and Orchestration

The pipeline is invoked through two primary functions:

```mermaid
graph TB
    CMD["CLI Commands<br/>(all, patch_apks, install)"]
    XAPK["process_xapks()<br/>list[Path] → list[Path]"]
    MULTI["patch_apk_files()<br/>list[Path] → list[Path]"]
    SINGLE["patch_apk_file()<br/>Path → Path"]
    
    subgraph "Processing Functions"
        EXTRACT["find_apks_in_xapk()"]
        DEBUG["frida_tools.apk.make_debuggable()"]
        ALIGN["build_tools.zipalign()"]
        SIGN["build_tools.sign()"]
    end
    
    CMD --> XAPK
    XAPK --> MULTI
    MULTI --> SINGLE
    SINGLE --> DEBUG
    DEBUG --> ALIGN
    ALIGN --> SIGN
    
    XAPK -.-> EXTRACT
```

**Sources:** [android_unpinner/__main__.py:30-72](), [android_unpinner/__main__.py:338-393]()

### Function Call Chain

| Function | Responsibility | Input | Output |
|----------|---------------|-------|--------|
| `process_xapks()` | Handle XAPK extraction | `list[Path]` (APK/XAPK) | `list[Path]` (APKs only) |
| `patch_apk_files()` | Batch processing | `list[Path]` (APKs) | `list[Path]` (`.unpinned.apk`) |
| `patch_apk_file()` | Single APK processing | `Path`, `Path` (in, out) | `None` (writes file) |
| `make_debuggable()` | Binary XML modification | `str`, `str` (paths) | `None` (writes file) |
| `zipalign()` | APK alignment | `Path` | `None` (modifies in-place) |
| `sign()` | APK signing | `Path` | `None` (modifies in-place) |

**Sources:** [android_unpinner/__main__.py:30-72](), [android_unpinner/__main__.py:156-167]()

### Output File Naming

The pipeline generates predictable output filenames:

```mermaid
flowchart LR
    INPUT["example.apk"]
    STEM["Check stem ends with<br/>'.unpinned'"]
    SKIP["Skip<br/>(already processed)"]
    NAME["Construct:<br/>stem + '.unpinned' + suffix"]
    OUTPUT["example.unpinned.apk"]
    
    INPUT --> STEM
    STEM -->|Yes| SKIP
    STEM -->|No| NAME
    NAME --> OUTPUT
```

The naming logic at [android_unpinner/__main__.py:59-65]() prevents double-processing by checking if the filename already contains `.unpinned`.

**Sources:** [android_unpinner/__main__.py:53-72]()

## Platform-Specific Build Tools

The pipeline bundles platform-specific binaries to ensure cross-platform compatibility without external SDK dependencies:

```mermaid
graph TB
    DETECT["sys.platform Detection"]
    
    subgraph "Platform Binaries"
        DARWIN["darwin/<br/>aapt2, apksigner,<br/>zipalign"]
        LINUX["linux/<br/>aapt2, apksigner,<br/>zipalign"]
        WIN32["win32/<br/>aapt2.exe, apksigner.bat,<br/>zipalign.exe"]
    end
    
    AAPT2["aapt2_binary<br/>(package name extraction)"]
    APKSIGNER["apksigner_binary<br/>(signing)"]
    ZIPALIGN["zipalign_binary<br/>(alignment)"]
    
    DETECT -->|"darwin"| DARWIN
    DETECT -->|"linux"| LINUX
    DETECT -->|"win32"| WIN32
    
    DARWIN --> AAPT2
    DARWIN --> APKSIGNER
    DARWIN --> ZIPALIGN
    
    LINUX --> AAPT2
    LINUX --> APKSIGNER
    LINUX --> ZIPALIGN
    
    WIN32 --> AAPT2
    WIN32 --> APKSIGNER
    WIN32 --> ZIPALIGN
```

Platform detection logic at [android_unpinner/vendor/build_tools/__init__.py:8-19]() selects the appropriate binaries at module import time.

**Sources:** [android_unpinner/vendor/build_tools/__init__.py:1-60]()

### Package Name Extraction

The `package_name()` function uses `aapt2` to extract the package identifier from APK files:

```mermaid
flowchart LR
    APK["APK File"]
    AAPT2["aapt2 dump packagename"]
    CACHE["@cache Decorator"]
    OUTPUT["Package Name String<br/>(e.g., 'com.example.app')"]
    
    APK --> AAPT2
    AAPT2 --> CACHE
    CACHE --> OUTPUT
```

The function is decorated with `@cache` at [android_unpinner/vendor/build_tools/__init__.py:52]() to avoid redundant subprocess calls for the same APK.

**Sources:** [android_unpinner/vendor/build_tools/__init__.py:52-59]()

## Error Handling and User Interaction

The pipeline includes safety checks and user confirmations:

| Check | Location | Behavior |
|-------|----------|----------|
| Output file exists | [android_unpinner/__main__.py:34-38]() | Prompt or force overwrite |
| Already patched | [android_unpinner/__main__.py:59-62]() | Skip with warning |
| Existing patched file | [android_unpinner/__main__.py:66-67]() | Reuse without reprocessing |
| Invalid XAPK | [android_unpinner/__main__.py:148-150]() | Return `None` and log error |

The global `force` flag (set via `-f`/`--force`) bypasses all confirmations for automation scenarios.

**Sources:** [android_unpinner/__main__.py:30-72](), [android_unpinner/__main__.py:107-153]()

---

# Page: Device Communication

# Device Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/jdwplib.py](android_unpinner/jdwplib.py)
- [android_unpinner/vendor/platform_tools/__init__.py](android_unpinner/vendor/platform_tools/__init__.py)

</details>



This page documents how android-unpinner communicates with Android devices to deploy and inject the Frida gadget. The system uses two primary communication protocols: **ADB (Android Debug Bridge)** for device management and file operations, and **JDWP (Java Debug Wire Protocol)** for runtime injection and debugging. 

For deeper technical details on JDWP injection mechanisms, see [JDWP Injection System](#4.1). For detailed ADB operations and workflows, see [ADB Integration](#4.2). For information about what happens after the gadget is injected, see [Runtime Instrumentation](#3.4).

## Communication Architecture Overview

The device communication layer sits between the CLI orchestration layer and the target Android device. It provides two complementary channels for interacting with the device:

```mermaid
graph TB
    subgraph "Host System"
        CLI["CLI Commands<br/>(__main__.py)"]
        ADB_Wrapper["ADB Wrapper<br/>(platform_tools/__init__.py)"]
        JDWP_Client["JDWP Client<br/>(jdwplib.py)"]
    end
    
    subgraph "Communication Channels"
        ADB_Protocol["ADB Protocol<br/>TCP/USB"]
        JDWP_Protocol["JDWP Protocol<br/>TCP over ADB forward"]
    end
    
    subgraph "Android Device"
        ADB_Daemon["adbd<br/>(ADB Daemon)"]
        VM["Dalvik/ART VM<br/>(Debuggable App)"]
    end
    
    CLI --> ADB_Wrapper
    CLI --> JDWP_Client
    ADB_Wrapper --> ADB_Protocol
    JDWP_Client --> JDWP_Protocol
    ADB_Protocol --> ADB_Daemon
    JDWP_Protocol --> ADB_Daemon
    ADB_Daemon --> VM
```

**Sources:** [android_unpinner/__main__.py:1-471](), [android_unpinner/jdwplib.py:1-494](), [android_unpinner/vendor/platform_tools/__init__.py:1-39]()

## ADB Communication Layer

### Platform-Specific Binary Selection

The system bundles ADB binaries for all supported host platforms and selects the appropriate one at runtime based on `sys.platform`:

| Platform | Binary Path | Detection |
|----------|------------|-----------|
| Windows | `platform_tools/win32/adb.exe` | `sys.platform == "win32"` |
| macOS | `platform_tools/darwin/adb` | `sys.platform == "darwin"` |
| Linux | `platform_tools/linux/adb` | default |

The selection logic is implemented in [android_unpinner/vendor/platform_tools/__init__.py:9-14]():

```python
if sys.platform == "win32":
    adb_binary = here / "win32" / "adb.exe"
elif sys.platform == "darwin":
    adb_binary = here / "darwin" / "adb"
else:
    adb_binary = here / "linux" / "adb"
```

**Sources:** [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

### ADB Wrapper Function

The `adb()` function [android_unpinner/vendor/platform_tools/__init__.py:17-32]() provides a unified interface for executing ADB commands:

```mermaid
flowchart LR
    Input["Command String<br/>(e.g., 'install app.apk')"]
    Device_Check{"Device<br/>Selected?"}
    Build_Cmd["Build Command<br/>(adb or adb -s SERIAL)"]
    Execute["subprocess.run<br/>(shell=True, check=True)"]
    Output["CompletedProcess<br/>(stdout, stderr)"]
    
    Input --> Device_Check
    Device_Check -->|"Yes"| Build_Cmd
    Device_Check -->|"No"| Build_Cmd
    Build_Cmd --> Execute
    Execute --> Output
```

The function automatically:
- Appends `-s {device}` flag if a specific device is targeted via `set_device()` [android_unpinner/vendor/platform_tools/__init__.py:35-38]()
- Captures stdout and stderr for processing
- Raises `CalledProcessError` on failures
- Logs all commands and outputs when debug logging is enabled

**Sources:** [android_unpinner/vendor/platform_tools/__init__.py:17-38]()

### Device Targeting

When multiple devices are connected, the user can specify a target device using the `--device` CLI flag [android_unpinner/__main__.py:318-324]():

```python
def _device(ctx, param, val):
    if val:
        set_device(val)
```

The `set_device()` function stores the device serial globally, affecting all subsequent `adb()` calls [android_unpinner/vendor/platform_tools/__init__.py:35-38]().

**Sources:** [android_unpinner/__main__.py:313-324](), [android_unpinner/vendor/platform_tools/__init__.py:35-38]()

### Common ADB Operations

The following table summarizes the primary ADB operations used throughout the system:

| Operation | ADB Command | Usage Location | Purpose |
|-----------|------------|----------------|---------|
| Check Connection | `get-state` | [__main__.py:77]() | Verify device is connected |
| Install APK | `install --no-incremental {apk}` | [__main__.py:104]() | Install single APK |
| Install Split APKs | `install-multiple --no-incremental {apks}` | [__main__.py:102]() | Install multi-APK packages |
| Uninstall | `uninstall {package}` | [__main__.py:98]() | Remove existing app |
| Push Files | `push {src} {dest}` | [__main__.py:182-186]() | Copy gadget and scripts to device |
| List Packages | `shell pm list packages` | [__main__.py:243]() | Enumerate installed apps |
| Get Package Path | `shell pm path {package}` | [__main__.py:450]() | Locate APK files on device |
| Pull Files | `pull {src} {dest}` | [__main__.py:464]() | Copy APKs from device |
| Get Architecture | `shell getprop ro.product.cpu.abi` | [__main__.py:177]() | Detect CPU architecture |
| Set Debug App | `shell am set-debug-app -w {package}` | [__main__.py:196]() | Configure app for debugging |
| Start Activity | `shell am start -n {activity}` | [__main__.py:200]() | Launch app |
| Get Process ID | `shell pidof {package}` | [__main__.py:206]() | Find running app PID |
| Port Forwarding | `forward tcp:0 jdwp:{pid}` | [__main__.py:215]() | Forward JDWP port to localhost |

**Sources:** [android_unpinner/__main__.py:75-467]()

## JDWP Communication Layer

### Connection Establishment

JDWP communication is established through a multi-step process that leverages ADB port forwarding:

```mermaid
sequenceDiagram
    participant CLI as "__main__.py"
    participant ADB as "adb function"
    participant JDWP as "JDWPClient"
    participant Device as "Android Device"
    
    CLI->>ADB: shell pidof {package}
    ADB->>Device: Get process ID
    Device-->>ADB: PID (e.g., 12345)
    ADB-->>CLI: PID string
    
    CLI->>ADB: forward tcp:0 jdwp:{pid}
    ADB->>Device: Setup port forwarding
    Device-->>ADB: Local port (e.g., 54321)
    ADB-->>CLI: Local port number
    
    CLI->>JDWP: JDWPClient("127.0.0.1", local_port)
    JDWP->>JDWP: __aenter__()
    JDWP->>Device: TCP connection to 127.0.0.1:local_port
    JDWP->>Device: Send JDWP-Handshake
    Device-->>JDWP: Reply JDWP-Handshake
    JDWP-->>CLI: Connected client
```

The connection sequence in [android_unpinner/__main__.py:202-220]():

1. **Obtain PID**: Use `adb shell pidof {package}` to get the process ID
2. **Forward Port**: Use `adb forward tcp:0 jdwp:{pid}` to establish TCP forwarding (port 0 means auto-select)
3. **Connect**: Create `JDWPClient("127.0.0.1", local_port)` to the forwarded port
4. **Handshake**: Client performs JDWP handshake automatically in `__aenter__()`

**Sources:** [android_unpinner/__main__.py:202-220](), [android_unpinner/jdwplib.py:110-134]()

### JDWP Handshake Protocol

The JDWP client implements the complete handshake sequence [android_unpinner/jdwplib.py:110-134]():

```mermaid
flowchart TD
    Start["async with JDWPClient"]
    OpenConn["asyncio.open_connection<br/>(host, port)"]
    SendHS["Write JDWP-Handshake<br/>(14 bytes)"]
    RecvHS["Read 14 bytes"]
    ValidateHS{"Handshake<br/>matches?"}
    StartReader["Start _reader_task<br/>(background coroutine)"]
    GetSizes["Send GET_ID_SIZES<br/>command"]
    GetVersion["Send VERSION<br/>command"]
    Ready["Client Ready"]
    Error["Raise RuntimeError"]
    
    Start --> OpenConn
    OpenConn --> SendHS
    SendHS --> RecvHS
    RecvHS --> ValidateHS
    ValidateHS -->|"Yes"| StartReader
    ValidateHS -->|"No"| Error
    StartReader --> GetSizes
    GetSizes --> GetVersion
    GetVersion --> Ready
```

Key components:
- **Handshake constant**: `b"JDWP-Handshake"` [android_unpinner/jdwplib.py:28]()
- **Background reader**: `_reader_task()` continuously reads packets [android_unpinner/jdwplib.py:140-156]()
- **ID sizes**: `IDSizes` dataclass stores VM-specific type sizes [android_unpinner/jdwplib.py:438-460]()

**Sources:** [android_unpinner/jdwplib.py:28-134](), [android_unpinner/jdwplib.py:438-460]()

### Async Communication Pattern

The JDWP client uses Python's `asyncio` for non-blocking communication:

```mermaid
graph TB
    subgraph "Main Coroutine"
        Send["send_command()"]
        Wait["await reply_event"]
        Process["Process reply"]
    end
    
    subgraph "Background Task"
        Read["_reader_task()"]
        Parse["Parse packet header"]
        ReadData["Read packet data"]
        Route{"Packet type?"}
        StoreReply["Store in _replies dict<br/>Set reply_event"]
        QueueCmd["Put in server_commands<br/>queue"]
    end
    
    Send --> Wait
    Read --> Parse
    Parse --> ReadData
    ReadData --> Route
    Route -->|"Reply"| StoreReply
    Route -->|"Command"| QueueCmd
    StoreReply --> Wait
    Wait --> Process
```

The pattern ensures:
- Non-blocking I/O for all network operations
- Command-reply correlation via packet IDs [android_unpinner/jdwplib.py:61-62]()
- Server-initiated commands queued separately [android_unpinner/jdwplib.py:64]()

**Sources:** [android_unpinner/jdwplib.py:54-169]()

## Integrated Communication Workflow

### Complete Injection Flow

This diagram shows how ADB and JDWP communication channels work together during gadget injection:

```mermaid
sequenceDiagram
    participant Main as "start_app_on_device()"
    participant ADB as "adb()"
    participant JDWP as "JDWPClient"
    participant Device as "Android Device"
    
    Note over Main,Device: Phase 1: Setup via ADB
    Main->>ADB: shell am set-debug-app -w {package}
    ADB->>Device: Configure app as debuggable
    
    Main->>ADB: shell am start -n {activity}
    ADB->>Device: Launch app (suspended)
    
    Main->>ADB: shell pidof {package} (retry up to 5 times)
    ADB->>Device: Query process ID
    Device-->>Main: PID
    
    Main->>ADB: forward tcp:0 jdwp:{pid}
    ADB->>Device: Setup port forwarding
    Device-->>Main: local_port
    
    Note over Main,Device: Phase 2: JDWP Injection
    Main->>JDWP: async with JDWPClient(127.0.0.1, local_port)
    JDWP->>Device: JDWP handshake
    
    Main->>JDWP: advance_to_breakpoint("Landroid/app/Activity;", "onCreate")
    JDWP->>Device: SET_BREAKPOINT at Activity.onCreate
    JDWP->>Device: RESUME_VM
    Device-->>JDWP: EVENT_COMPOSITE (breakpoint hit)
    JDWP-->>Main: thread_id
    
    Main->>JDWP: exec(thread_id, "cp /data/local/tmp/libgadget.so ...")
    JDWP->>Device: Runtime.exec() via INVOKE_METHOD
    Device-->>JDWP: Process completed
    
    Main->>JDWP: load(thread_id, "/data/data/{package}/libgadget.so")
    JDWP->>Device: Runtime.load() via INVOKE_METHOD
    Device-->>JDWP: Library loaded
    
    Main->>JDWP: send_command(RESUME_VM)
    JDWP->>Device: Resume execution
    
    Note over Main,Device: App now running with Frida gadget injected
```

**Sources:** [android_unpinner/__main__.py:193-239]()

### Architecture Detection and Resource Deployment

Before JDWP injection, the system must deploy architecture-appropriate resources via ADB:

```mermaid
flowchart TD
    Start["copy_files()"]
    CheckConn["ensure_device_connected()"]
    GetABI["adb shell getprop<br/>ro.product.cpu.abi"]
    NormalizeABI{"ABI value?"}
    SelectGadget["Select gadget from<br/>gadget_files dict"]
    PushGadget["adb push {gadget}<br/>/data/local/tmp/libgadget.so"]
    PushConfig["adb push {config}<br/>/data/local/tmp/libgadget.config.so"]
    PushScripts["adb push scripts/.<br/>/data/local/tmp/android-unpinner/"]
    ListScripts["adb shell ls<br/>/data/local/tmp/android-unpinner"]
    End["Log active scripts"]
    
    Start --> CheckConn
    CheckConn --> GetABI
    GetABI --> NormalizeABI
    NormalizeABI -->|"armeabi-v7a"| SelectGadget
    NormalizeABI -->|"arm64-v8a"| SelectGadget
    NormalizeABI -->|"x86"| SelectGadget
    NormalizeABI -->|"x86_64"| SelectGadget
    SelectGadget --> PushGadget
    PushGadget --> PushConfig
    PushConfig --> PushScripts
    PushScripts --> ListScripts
    ListScripts --> End
```

Key details:
- **ABI normalization**: `"armeabi-v7a"` → `"arm"` [android_unpinner/__main__.py:178-179]()
- **Fallback gadget**: Defaults to `arm64` if architecture not found [android_unpinner/__main__.py:180]()
- **Gadget files mapping**: `gadget_files` dict contains all four architecture variants

**Sources:** [android_unpinner/__main__.py:170-191]()

### Error Handling and Retries

The communication layer implements retry logic for transient failures:

| Operation | Retry Strategy | Implementation |
|-----------|---------------|----------------|
| Get PID | 5 attempts with 1s sleep | [__main__.py:203-213]() |
| JDWP connection via ADB | 1-3s exponential backoff | [jdwplib.py:89-95]() (in `connect_adb()`) |
| ADB command failures | Immediate exception with logs | [platform_tools/__init__.py:28-30]() |

Example retry loop for obtaining process ID [android_unpinner/__main__.py:203-213]():

```python
for i in range(5):
    try:
        pid = adb(f"shell pidof {package_name}").stdout.strip()
        break
    except subprocess.CalledProcessError:
        if i:
            logging.info("Timeout...")
        if i == 4:
            raise
        sleep(1)
```

**Sources:** [android_unpinner/__main__.py:203-213](), [android_unpinner/jdwplib.py:89-95](), [android_unpinner/vendor/platform_tools/__init__.py:28-30]()

## Connection State Management

### Device Connection Verification

The `ensure_device_connected()` function [android_unpinner/__main__.py:75-79]() provides a simple health check:

```python
def ensure_device_connected() -> None:
    try:
        adb("get-state")
    except subprocess.CalledProcessError:
        raise RuntimeError("No device connected via ADB.")
```

This is called before any device operation that requires connectivity.

**Sources:** [android_unpinner/__main__.py:75-79]()

### JDWP Lifecycle Management

The `JDWPClient` uses Python's async context manager protocol for proper resource cleanup:

```mermaid
graph LR
    Enter["__aenter__()"]
    Connect["Open TCP connection"]
    Handshake["Perform handshake"]
    Ready["Client ready for use"]
    Exit["__aexit__()"]
    Close["Close writer"]
    Cancel["Cancel reader task"]
    
    Enter --> Connect
    Connect --> Handshake
    Handshake --> Ready
    Ready --> Exit
    Exit --> Close
    Close --> Cancel
```

Cleanup ensures:
- TCP writer is closed [android_unpinner/jdwplib.py:137]()
- Background reader task is cancelled [android_unpinner/jdwplib.py:138]()
- Resources released even on exceptions

**Sources:** [android_unpinner/jdwplib.py:110-138]()

---

# Page: Runtime Instrumentation

# Runtime Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/__init__.py](android_unpinner/vendor/__init__.py)
- [android_unpinner/vendor/frida/gadget-config-listen.json](android_unpinner/vendor/frida/gadget-config-listen.json)
- [android_unpinner/vendor/frida/gadget-config-script-directory.json](android_unpinner/vendor/frida/gadget-config-script-directory.json)

</details>



This page explains the runtime instrumentation architecture used by android-unpinner to inject and execute Frida gadget within a running Android application. Runtime instrumentation occurs after the APK has been patched and installed on the device, and is responsible for dynamically modifying the app's behavior to bypass certificate pinning.

For details on the JDWP injection mechanism that enables this instrumentation, see [JDWP Injection System](#4.1). For in-depth coverage of Frida gadget deployment specifics, see [Frida Gadget Deployment](#4.3). For analysis of the unpinning scripts themselves, see [Certificate Unpinning Scripts](#4.4).

## Overview

Runtime instrumentation is the second phase of the unpinning process. After an APK has been made debuggable (see [APK Processing Pipeline](#3.2)), android-unpinner leverages the Java Debug Wire Protocol (JDWP) to inject Frida gadget into the running application process. Once injected, the gadget executes JavaScript-based instrumentation scripts that hook SSL/TLS validation functions at runtime.

The runtime instrumentation system consists of three primary components:

1. **Frida Gadget** - A native library (`libgadget.so`) that embeds a JavaScript runtime into the target process
2. **Gadget Configuration** - A JSON configuration file that controls gadget behavior (listen or script-directory mode)
3. **Unpinning Scripts** - JavaScript files that perform the actual SSL/TLS validation hooking

## Two-Phase Runtime Architecture

```mermaid
flowchart TB
    subgraph "Phase 1: Deployment"
        DETECT["copy_files()<br/>Detect Architecture"]
        SELECT["Select Gadget Variant<br/>arm/arm64/x86/x86_64"]
        PUSH["ADB Push Operations<br/>/data/local/tmp/"]
        
        DETECT --> SELECT
        SELECT --> PUSH
    end
    
    subgraph "Phase 2: Injection & Execution"
        START["start_app_on_device()<br/>Launch with am set-debug-app"]
        JDWP["JDWP Connection<br/>JDWPClient"]
        BREAKPOINT["Advance to Breakpoint<br/>Activity.onCreate"]
        COPY["Copy to App Data Dir<br/>/data/data/package/"]
        LOAD["Load Gadget<br/>System.load()"]
        CONFIG["Gadget Initialization<br/>Read libgadget.config.so"]
        SCRIPTS["Script Execution<br/>Load & run JS files"]
        
        START --> JDWP
        JDWP --> BREAKPOINT
        BREAKPOINT --> COPY
        COPY --> LOAD
        LOAD --> CONFIG
        CONFIG --> SCRIPTS
    end
    
    PUSH --> START
    
    style DETECT fill:#f9f9f9
    style JDWP fill:#f9f9f9
    style CONFIG fill:#f9f9f9
```

**Sources:** [android_unpinner/__main__.py:170-240]()

The runtime instrumentation process occurs in two distinct phases. Phase 1 deploys the necessary files to the device's shared temporary storage. Phase 2 starts the app in debug mode and uses JDWP to inject the gadget library into the app's private data directory, then loads it into the running process.

## Configuration Modes

Frida gadget supports two primary interaction modes, controlled by the configuration file:

| Mode | Configuration File | Behavior | Use Case |
|------|-------------------|----------|----------|
| **script-directory** | `gadget-config-script-directory.json` | Automatically loads all `.js` files from specified directory | Default mode for automated unpinning |
| **listen** | `gadget-config-listen.json` | Exposes TCP server for external Frida client connections | Manual instrumentation and debugging |

### Script-Directory Mode

In script-directory mode, the gadget automatically discovers and executes JavaScript files from a specified path:

```json
{
  "interaction": {
    "type": "script-directory",
    "path": "/data/local/tmp/android-unpinner",
    "on_change": "reload"
  }
}
```

The gadget monitors the directory for changes and can reload scripts dynamically. This mode is used by default as it provides automated unpinning without requiring external connections.

**Sources:** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7]()

### Listen Mode

In listen mode, the gadget starts a TCP server that accepts connections from external Frida clients:

```json
{
  "interaction": {
    "type": "listen"
  }
}
```

This mode is activated via the `--listen` flag and allows users to attach with standard Frida tools (`frida`, `frida-ps`) for custom instrumentation beyond the built-in unpinning scripts.

**Sources:** [android_unpinner/vendor/frida/gadget-config-listen.json:1-5](), [android_unpinner/__main__.py:297-310]()

## Gadget Deployment Workflow

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant CF as "copy_files()"
    participant ADB as "ADB Commands"
    participant DEVICE as "Device Storage"
    
    CLI->>CF: copy_files()
    CF->>ADB: shell getprop ro.product.cpu.abi
    ADB-->>CF: "arm64-v8a"
    
    Note over CF: Map ABI to gadget variant<br/>arm64-v8a → arm64
    
    CF->>ADB: push frida-gadget-16.0.10-android-arm64.so
    ADB->>DEVICE: /data/local/tmp/libgadget.so
    
    CF->>ADB: push gadget-config-*.json
    ADB->>DEVICE: /data/local/tmp/libgadget.config.so
    
    CF->>ADB: push scripts/.
    ADB->>DEVICE: /data/local/tmp/android-unpinner/*.js
    
    Note over DEVICE: Files ready for injection
```

**Sources:** [android_unpinner/__main__.py:170-191]()

The `copy_files()` function orchestrates the deployment of Frida components to the device. The workflow consists of:

1. **Architecture Detection** - Query device ABI via `getprop ro.product.cpu.abi` [177-179]()
2. **Gadget Selection** - Map ABI to appropriate gadget binary from `gadget_files` dict [180]()
3. **File Transfer** - Push gadget, configuration, and scripts to `/data/local/tmp/` [182-186]()

## Architecture Detection and Gadget Selection

The system supports four architecture variants of Frida gadget:

```mermaid
flowchart LR
    ABI["Device ABI<br/>ro.product.cpu.abi"]
    
    ABI -->|"armeabi-v7a"| ARM32["frida-gadget-16.0.10-android-arm.so"]
    ABI -->|"arm64-v8a"| ARM64["frida-gadget-16.0.10-android-arm64.so"]
    ABI -->|"x86"| X86["frida-gadget-16.0.10-android-x86.so"]
    ABI -->|"x86_64"| X8664["frida-gadget-16.0.10-android-x86_64.so"]
    
    ARM32 --> LIBGADGET["Deployed as<br/>/data/local/tmp/libgadget.so"]
    ARM64 --> LIBGADGET
    X86 --> LIBGADGET
    X8664 --> LIBGADGET
```

**Sources:** [android_unpinner/vendor/__init__.py:6-11](), [android_unpinner/__main__.py:176-183]()

The architecture detection mechanism performs the following:

1. Query `ro.product.cpu.abi` system property [177]()
2. Normalize `armeabi-v7a` to `arm` for consistency [178-179]()
3. Select gadget from `gadget_files` dictionary, defaulting to `arm64` if ABI is unknown [180]()
4. Push selected gadget as generic `libgadget.so` filename [182]()

This normalization and fallback strategy ensures compatibility across a wide range of Android devices.

## Injection Process via JDWP

```mermaid
flowchart TD
    START["start_app_on_device(package_name)"]
    DEBUG["am set-debug-app -w<br/>Configure app for debugging"]
    LAUNCH["am start -n activity<br/>Launch main activity"]
    WAIT["Wait for Process<br/>pidof package_name"]
    FORWARD["adb forward tcp:0 jdwp:pid<br/>Establish port forwarding"]
    
    CONNECT["JDWPClient('127.0.0.1', local_port)<br/>Connect via JDWP protocol"]
    BREAKPOINT["advance_to_breakpoint()<br/>Wait for Activity.onCreate"]
    CP1["exec('cp ... libgadget.so')<br/>Copy to app data dir"]
    CP2["exec('cp ... libgadget.config.so')<br/>Copy configuration"]
    LOAD["load(thread_id, path)<br/>System.load() invocation"]
    RESUME["RESUME_VM command<br/>Continue execution"]
    
    START --> DEBUG
    DEBUG --> LAUNCH
    LAUNCH --> WAIT
    WAIT --> FORWARD
    FORWARD --> CONNECT
    CONNECT --> BREAKPOINT
    BREAKPOINT --> CP1
    CP1 --> CP2
    CP2 --> LOAD
    LOAD --> RESUME
    
    style CONNECT fill:#f9f9f9
    style BREAKPOINT fill:#f9f9f9
    style LOAD fill:#f9f9f9
```

**Sources:** [android_unpinner/__main__.py:193-240]()

The injection process leverages JDWP to manipulate the running application:

1. **Debug Mode Setup** - Configure app with `am set-debug-app -w` to make it wait for debugger attachment [196]()
2. **App Launch** - Start the app's main activity, which will suspend waiting for debugger [197-200]()
3. **Process Discovery** - Poll for the app's process ID using `pidof` [202-213]()
4. **Port Forwarding** - Establish ADB forwarding from local port to JDWP socket [215]()
5. **JDWP Connection** - Create `JDWPClient` connection to the debugger [220]()
6. **Breakpoint Advancement** - Wait for `android.app.Activity.onCreate` to execute [221-224]()
7. **File Copy** - Use JDWP `exec()` to copy gadget files from `/data/local/tmp/` to `/data/data/package/` [226-233]()
8. **Gadget Loading** - Invoke `System.load()` via JDWP to load `libgadget.so` into process memory [235]()
9. **Resume Execution** - Send `RESUME_VM` command to continue app execution [237]()

The critical insight is that files in `/data/local/tmp/` are world-readable but the app cannot execute them directly due to SELinux policies. By copying them to the app's private data directory (`/data/data/package/`), the app gains the necessary permissions to load the native library.

## Script Execution Model

Once Frida gadget is loaded and initialized, it follows this execution model:

```mermaid
flowchart TD
    INIT["Gadget Initialization<br/>Read libgadget.config.so"]
    MODE{Configuration Type?}
    
    INIT --> MODE
    
    MODE -->|"script-directory"| DISCOVER["Enumerate Directory<br/>/data/local/tmp/android-unpinner/"]
    MODE -->|"listen"| SERVER["Start TCP Server<br/>Wait for client connection"]
    
    DISCOVER --> LOAD["Load Each .js File"]
    LOAD --> EXEC["Execute in V8/QuickJS Runtime"]
    EXEC --> HOOKS["Install Frida Interceptors<br/>SSL validation hooks"]
    
    SERVER --> CLIENT["External Frida Client<br/>frida -U -n package"]
    CLIENT --> CUSTOM["Custom Instrumentation"]
    
    HOOKS --> MONITOR["Monitor on_change<br/>Reload if modified"]
    MONITOR --> DISCOVER
```

**Sources:** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7](), [android_unpinner/__main__.py:185-190]()

In **script-directory mode**:
1. Gadget reads configuration from `libgadget.config.so` [232-233]()
2. Enumerates all `.js` files in `/data/local/tmp/android-unpinner/` [186]()
3. Executes each script in the embedded JavaScript runtime
4. Monitors directory for changes and reloads on modification (via `"on_change": "reload"`)

In **listen mode**:
1. Gadget starts a TCP server (typically on port 27042)
2. Waits for external Frida client connections
3. Executes scripts sent by the client

The script-directory approach provides zero-configuration unpinning, while listen mode enables advanced use cases like live instrumentation development and interactive debugging.

## File Paths and Constants

The runtime instrumentation system uses standardized file paths and constants:

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `LIBGADGET` | `"libgadget.so"` | [android_unpinner/__main__.py:23]() | Gadget library filename |
| `LIBGADGET_CONF` | `"libgadget.config.so"` | [android_unpinner/__main__.py:24]() | Configuration filename |
| `frida_version` | `"16.0.10"` | [android_unpinner/vendor/__init__.py:5]() | Bundled Frida version |
| Temp Directory | `/data/local/tmp/` | [android_unpinner/__main__.py:182-186]() | World-readable staging area |
| App Data Directory | `/data/data/{package}/` | [android_unpinner/__main__.py:228-235]() | App-private execution directory |
| Script Directory | `/data/local/tmp/android-unpinner/` | [android_unpinner/vendor/frida/gadget-config-script-directory.json:4]() | JavaScript files location |

**Sources:** [android_unpinner/__main__.py:22-24](), [android_unpinner/vendor/__init__.py:5-13]()

The use of `.so` extensions for both the gadget library and its JSON configuration is intentional - Android's package manager and runtime treat `.so` files differently from arbitrary files, which can help with SELinux compatibility and file discovery.

## Integration with Other Components

Runtime instrumentation integrates with other system components:

```mermaid
graph TB
    APK["APK Processing Pipeline<br/>(Section 3.2)"]
    DEVICE_COMM["Device Communication<br/>(Section 3.3)"]
    
    RUNTIME["Runtime Instrumentation<br/>(This Section)"]
    
    JDWP["JDWP Injection System<br/>(Section 4.1)"]
    GADGET["Frida Gadget Deployment<br/>(Section 4.3)"]
    SCRIPTS["Certificate Unpinning Scripts<br/>(Section 4.4)"]
    
    APK -->|"Debuggable APK"| DEVICE_COMM
    DEVICE_COMM -->|"ADB Operations"| RUNTIME
    
    RUNTIME -->|"Uses"| JDWP
    RUNTIME -->|"Deploys"| GADGET
    RUNTIME -->|"Executes"| SCRIPTS
    
    style RUNTIME fill:#f9f9f9
```

**Sources:** [android_unpinner/__main__.py:338-356]()

The `all` command demonstrates the complete integration: it invokes APK patching [352](), installation [353](), file deployment [354](), and finally the runtime instrumentation [355](). Each component builds upon the previous layer to achieve the complete unpinning workflow.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This page provides an overview of the major technical components that implement the certificate unpinning functionality in android-unpinner. These components work together to enable runtime instrumentation on non-rooted Android devices through a combination of APK modification, device communication protocols, and dynamic code injection.

For detailed implementation information about individual components, see the following sub-pages:
- JDWP injection protocol implementation: [JDWP Injection System](#4.1)
- ADB wrapper and device communication: [ADB Integration](#4.2)
- Frida gadget architecture and deployment: [Frida Gadget Deployment](#4.3)
- JavaScript unpinning script mechanics: [Certificate Unpinning Scripts](#4.4)

For information about the overall architecture and how these components fit into the workflow, see [Architecture](#3).

## Component Overview

The android-unpinner system consists of four primary technical components that operate in sequence to achieve certificate unpinning:

| Component | Purpose | Key Technology | Location |
|-----------|---------|----------------|----------|
| JDWP Injection System | Inject Frida gadget into running process | Java Debug Wire Protocol | `jdwplib` module |
| ADB Integration | Communicate with Android devices | Android Debug Bridge | `vendor.platform_tools` |
| Frida Gadget Deployment | Load native instrumentation library | Frida dynamic instrumentation | `vendor.gadget_files` |
| Certificate Unpinning Scripts | Hook SSL validation at runtime | JavaScript/Frida API | `scripts/` directory |

```mermaid
graph TB
    subgraph "Component Layer"
        JDWP["JDWP Injection System<br/>jdwplib module"]
        ADB["ADB Integration<br/>platform_tools.adb()"]
        GADGET["Frida Gadget Deployment<br/>gadget_files dict"]
        SCRIPTS["Certificate Unpinning Scripts<br/>scripts/ directory"]
    end
    
    subgraph "Main Orchestration"
        MAIN["__main__.py<br/>CLI Commands"]
    end
    
    subgraph "Supporting Components"
        BUILD["Build Tools<br/>build_tools module"]
        FRIDA_TOOLS["Frida Tools<br/>frida_tools.apk"]
        CONFIG["Gadget Configuration<br/>gadget_config_file_*"]
    end
    
    MAIN --> ADB
    MAIN --> JDWP
    MAIN --> GADGET
    MAIN --> SCRIPTS
    MAIN --> BUILD
    MAIN --> FRIDA_TOOLS
    
    JDWP --> ADB
    GADGET --> CONFIG
    GADGET --> SCRIPTS
    
    BUILD --> ADB
```

**Diagram: Core Component Dependencies**

Sources: [android_unpinner/__main__.py:1-25]()

## System Architecture

The components interact through a well-defined execution pipeline. The main orchestration logic in `__main__.py` coordinates the components in the following sequence:

```mermaid
sequenceDiagram
    participant CLI as "CLI (all_cmd)"
    participant APK as "frida_tools.apk"
    participant BUILD as "build_tools"
    participant ADB as "adb()"
    participant DEVICE as "Android Device"
    participant JDWP as "JDWPClient"
    participant GADGET as "Frida Gadget"
    participant SCRIPTS as "JS Scripts"
    
    CLI->>APK: make_debuggable()
    APK-->>CLI: Modified APK
    CLI->>BUILD: zipalign(), sign()
    BUILD-->>CLI: Signed APK
    CLI->>ADB: install APK
    ADB->>DEVICE: adb install
    CLI->>ADB: push gadget files
    ADB->>DEVICE: /data/local/tmp/
    CLI->>ADB: start app (suspended)
    ADB->>DEVICE: am set-debug-app -w
    CLI->>ADB: forward jdwp port
    ADB-->>CLI: local_port
    CLI->>JDWP: connect(local_port)
    JDWP->>DEVICE: JDWP protocol
    JDWP->>DEVICE: advance_to_breakpoint()
    JDWP->>DEVICE: exec(cp gadget)
    JDWP->>DEVICE: load(libgadget.so)
    DEVICE->>GADGET: System.load()
    GADGET->>SCRIPTS: Load JS from config
    SCRIPTS->>DEVICE: Hook SSL methods
    JDWP->>DEVICE: RESUME_VM
```

**Diagram: Component Interaction Sequence**

Sources: [android_unpinner/__main__.py:338-356]()

## Component Initialization

The main module initializes each component through imports and module-level variables:

```mermaid
graph LR
    subgraph "Import Phase"
        IMP_JDWP["from . import jdwplib"]
        IMP_BUILD["from .vendor import build_tools"]
        IMP_FRIDA["from .vendor import frida_tools"]
        IMP_ADB["from .vendor.platform_tools import adb"]
        IMP_GADGET["from .vendor import gadget_files"]
        IMP_CONFIG["from .vendor import<br/>gadget_config_file_*"]
    end
    
    subgraph "Module Constants"
        LIBGADGET["LIBGADGET = 'libgadget.so'"]
        LIBGADGET_CONF["LIBGADGET_CONF = 'libgadget.config.so'"]
        HERE["here = Path(__file__).parent"]
    end
    
    subgraph "Runtime Variables"
        FORCE["force: bool"]
        GADGET_CFG["gadget_config_file: Path"]
    end
    
    IMP_JDWP --> LIBGADGET
    IMP_ADB --> FORCE
    IMP_CONFIG --> GADGET_CFG
    IMP_GADGET --> LIBGADGET
```

**Diagram: Component Initialization in __main__.py**

Sources: [android_unpinner/__main__.py:15-28]()

## JDWP Injection System

The JDWP (Java Debug Wire Protocol) Injection System is the cornerstone innovation of android-unpinner. It enables non-rooted device operation by leveraging the debugging protocol to inject native code into a running application process.

### Key Responsibilities

- Establish JDWP connection over ADB port forwarding
- Set breakpoints in Android framework code
- Execute shell commands in the app's security context
- Load native libraries (`System.load()`) via remote invocation
- Resume application execution after injection

### Code Interface

The JDWP client is used asynchronously in the `inject_frida()` coroutine:

```mermaid
graph TB
    START_APP["start_app_on_device()"]
    
    subgraph "JDWP Injection Flow"
        FORWARD["adb forward tcp:0 jdwp:{pid}"]
        CLIENT["async with JDWPClient(host, port)"]
        BREAKPOINT["await client.advance_to_breakpoint()"]
        EXEC_CP1["await client.exec(cp libgadget.so)"]
        EXEC_CP2["await client.exec(cp libgadget.config.so)"]
        LOAD["await client.load(libgadget.so)"]
        RESUME["await client.send_command(RESUME_VM)"]
    end
    
    START_APP --> FORWARD
    FORWARD --> CLIENT
    CLIENT --> BREAKPOINT
    BREAKPOINT --> EXEC_CP1
    EXEC_CP1 --> EXEC_CP2
    EXEC_CP2 --> LOAD
    LOAD --> RESUME
```

**Diagram: JDWP Injection Workflow in Code**

The implementation uses `JDWPClient` as an async context manager with the following key methods:

- `advance_to_breakpoint(class_signature, method_name)` - Waits for specific method execution
- `exec(thread_id, shell_command)` - Executes commands via `Runtime.exec()`
- `load(thread_id, library_path)` - Loads native library via `System.load()`
- `send_command(command)` - Sends raw JDWP protocol commands

Sources: [android_unpinner/__main__.py:218-239]()

For complete JDWP protocol implementation details, see [JDWP Injection System](#4.1).

## ADB Integration

The ADB (Android Debug Bridge) Integration component wraps platform-specific ADB binaries to provide a unified interface for device communication.

### Key Responsibilities

- Execute ADB commands with device targeting
- Handle subprocess management and output capture
- Support cross-platform operation (Windows/Linux/macOS)
- Provide high-level operations: install, push, shell commands

### Code Interface

The `adb()` function is the primary interface used throughout the codebase:

```mermaid
graph LR
    subgraph "ADB Operations"
        ADB_GET_STATE["adb('get-state')"]
        ADB_INSTALL["adb('install --no-incremental')"]
        ADB_PUSH["adb('push src dst')"]
        ADB_SHELL["adb('shell cmd')"]
        ADB_FORWARD["adb('forward tcp:0 jdwp:pid')"]
        ADB_GETPROP["adb('shell getprop')"]
    end
    
    subgraph "Usage Contexts"
        ENSURE["ensure_device_connected()"]
        INSTALL["install_apk()"]
        COPY["copy_files()"]
        START["start_app_on_device()"]
    end
    
    ENSURE --> ADB_GET_STATE
    INSTALL --> ADB_INSTALL
    COPY --> ADB_PUSH
    COPY --> ADB_GETPROP
    START --> ADB_SHELL
    START --> ADB_FORWARD
```

**Diagram: ADB Function Usage Patterns**

The `set_device(serial)` function configures device targeting for multi-device scenarios, automatically appending `-s {serial}` to all ADB commands.

Key operations implemented:
- `adb("get-state")` - Verify device connectivity ([android_unpinner/__main__.py:76-79]())
- `adb("install {apk}")` - Install applications ([android_unpinner/__main__.py:100-104]())
- `adb("push {src} {dst}")` - Transfer files ([android_unpinner/__main__.py:182-186]())
- `adb("shell {cmd}")` - Execute shell commands ([android_unpinner/__main__.py:196-200]())
- `adb("forward tcp:0 jdwp:{pid}")` - Port forwarding ([android_unpinner/__main__.py:215]())

Sources: [android_unpinner/__main__.py:20](), [android_unpinner/__main__.py:75-105](), [android_unpinner/__main__.py:170-191](), [android_unpinner/__main__.py:193-216]()

For platform-specific binary handling, see [ADB Integration](#4.2).

## Frida Gadget Deployment

The Frida Gadget Deployment component manages architecture-specific native libraries and their runtime configuration. The gadget is a self-contained Frida runtime that loads into the target application process.

### Key Responsibilities

- Select correct architecture-specific gadget binary
- Configure gadget operation mode (listen vs. script-directory)
- Deploy gadget and configuration to device
- Enable automatic script loading on gadget initialization

### Architecture Detection and Selection

The system detects the device CPU architecture and selects the appropriate gadget binary:

```mermaid
graph TB
    GETPROP["adb('shell getprop ro.product.cpu.abi')"]
    
    GETPROP --> ABI_CHECK{ABI Value?}
    
    ABI_CHECK -->|"armeabi-v7a"| MAP_ARM["abi = 'arm'"]
    ABI_CHECK -->|"arm64-v8a"| USE_ARM64["abi = 'arm64'"]
    ABI_CHECK -->|"x86"| USE_X86["abi = 'x86'"]
    ABI_CHECK -->|"x86_64"| USE_X86_64["abi = 'x86_64'"]
    
    MAP_ARM --> SELECT["gadget_files.get(abi)"]
    USE_ARM64 --> SELECT
    USE_X86 --> SELECT
    USE_X86_64 --> SELECT
    
    SELECT --> DEFAULT["Default: gadget_files['arm64']"]
    
    DEFAULT --> PUSH["adb push {gadget_file}<br/>/data/local/tmp/libgadget.so"]
```

**Diagram: Architecture Detection and Gadget Selection**

The `gadget_files` dictionary maps architecture identifiers to their respective native library paths:

| Architecture | ABI String | Gadget Binary |
|--------------|------------|---------------|
| ARM 32-bit | `armeabi-v7a` → `arm` | `frida-gadget-arm.so` |
| ARM 64-bit | `arm64-v8a` | `frida-gadget-arm64.so` |
| x86 32-bit | `x86` | `frida-gadget-x86.so` |
| x86 64-bit | `x86_64` | `frida-gadget-x86_64.so` |

Sources: [android_unpinner/__main__.py:175-183]()

### Configuration Modes

The gadget supports two configuration modes, selected via the `--listen` flag:

```mermaid
graph LR
    subgraph "Configuration Selection"
        DEFAULT_MODE["gadget_config_file =<br/>gadget_config_file_script_directory"]
        LISTEN_FLAG["--listen flag?"]
        LISTEN_MODE["gadget_config_file =<br/>gadget_config_file_listen"]
    end
    
    subgraph "Script Directory Mode"
        SD_CONFIG["interaction: 'script-directory'"]
        SD_PATH["path: '/data/local/tmp/android-unpinner'"]
        SD_AUTO["Auto-load all .js files"]
    end
    
    subgraph "Listen Mode"
        L_CONFIG["interaction: 'listen'"]
        L_PORT["address: '0.0.0.0:27042'"]
        L_MANUAL["Manual script injection via frida CLI"]
    end
    
    DEFAULT_MODE --> LISTEN_FLAG
    LISTEN_FLAG -->|No| SD_CONFIG
    LISTEN_FLAG -->|Yes| LISTEN_MODE
    LISTEN_MODE --> L_CONFIG
    
    SD_CONFIG --> SD_PATH
    SD_PATH --> SD_AUTO
    
    L_CONFIG --> L_PORT
    L_PORT --> L_MANUAL
```

**Diagram: Gadget Configuration Mode Selection**

The gadget configuration is deployed as `libgadget.config.so` alongside the gadget binary. In script-directory mode (default), the gadget automatically loads all JavaScript files from `/data/local/tmp/android-unpinner/` upon initialization.

Sources: [android_unpinner/__main__.py:17-18](), [android_unpinner/__main__.py:27](), [android_unpinner/__main__.py:297-310]()

For detailed gadget configuration and deployment workflow, see [Frida Gadget Deployment](#4.3).

## Certificate Unpinning Scripts

The Certificate Unpinning Scripts component contains JavaScript code executed by the Frida gadget within the target application's process. These scripts hook SSL/TLS certificate validation methods to bypass pinning.

### Key Responsibilities

- Hook certificate validation APIs across multiple frameworks
- Override trust manager implementations
- Patch native SSL library functions
- Disable certificate pinning checks

### Script Deployment

Scripts are deployed to the device and automatically loaded by the gadget:

```mermaid
graph TB
    SCRIPTS_DIR["scripts/ directory<br/>(source code)"]
    
    subgraph "Script Files"
        UNPINNER["httptoolkit-unpinner.js<br/>(primary unpinning logic)"]
        HIDE["hide-debugger.js<br/>(anti-debug bypass)"]
    end
    
    SCRIPTS_DIR --> PUSH_CMD["adb push scripts/.<br/>/data/local/tmp/android-unpinner/"]
    
    PUSH_CMD --> DEVICE_DIR["/data/local/tmp/android-unpinner/"]
    
    DEVICE_DIR --> UNPINNER
    DEVICE_DIR --> HIDE
    
    UNPINNER --> GADGET_LOAD["Frida Gadget loads on init"]
    HIDE --> GADGET_LOAD
    
    GADGET_LOAD --> HOOKS["Certificate validation hooks active"]
```

**Diagram: Script Deployment and Loading**

The `copy_files()` function deploys scripts to the device:

```python
# Line 185-190 pseudocode
adb("push {here / 'scripts'}/. /data/local/tmp/android-unpinner/")
active_scripts = adb("shell ls /data/local/tmp/android-unpinner").stdout
# Logs: Active frida scripts: [list of .js files]
```

### Script Execution Context

When the gadget loads, it executes scripts in the context of the target application:

| Context Element | Value |
|-----------------|-------|
| Process | Target application process |
| User | Application UID |
| Working Directory | `/data/data/{package_name}/` |
| Script Directory | `/data/local/tmp/android-unpinner/` |
| JavaScript Engine | V8 or QuickJS (embedded in gadget) |
| Frida API | Full access to Java/Native hooking |

The primary script, `httptoolkit-unpinner.js`, hooks various SSL validation implementations:
- Android framework trust managers
- OkHttp certificate pinners
- Apache HTTP client validators
- Native OpenSSL functions
- Third-party security libraries

Sources: [android_unpinner/__main__.py:185-190](), [README.md:82-83]()

For detailed analysis of hooking strategies and targeted APIs, see [Certificate Unpinning Scripts](#4.4).

## Component Integration

The components are integrated through the main CLI commands, with each command orchestrating a subset of components:

```mermaid
graph TB
    subgraph "CLI Commands"
        ALL["all_cmd()"]
        INSTALL["install_cmd()"]
        PATCH["patch_apks()"]
        PUSH["push_resources()"]
        START["start_app()"]
    end
    
    subgraph "Component Functions"
        PATCH_APK["patch_apk_files()"]
        INSTALL_APK["install_apk()"]
        COPY["copy_files()"]
        START_ON_DEV["start_app_on_device()"]
    end
    
    subgraph "Components Used"
        FRIDA_T["frida_tools.apk"]
        BUILD_T["build_tools"]
        ADB_C["adb()"]
        JDWP_C["JDWPClient"]
    end
    
    ALL --> PATCH_APK
    ALL --> INSTALL_APK
    ALL --> COPY
    ALL --> START_ON_DEV
    
    INSTALL --> INSTALL_APK
    PATCH --> PATCH_APK
    PUSH --> COPY
    START --> START_ON_DEV
    
    PATCH_APK --> FRIDA_T
    PATCH_APK --> BUILD_T
    INSTALL_APK --> ADB_C
    COPY --> ADB_C
    START_ON_DEV --> ADB_C
    START_ON_DEV --> JDWP_C
```

**Diagram: CLI Command to Component Mapping**

The `all` command provides the complete workflow by invoking all components in sequence:

1. **APK Modification**: `patch_apk_files()` → `frida_tools.apk.make_debuggable()` + `build_tools.zipalign()` + `build_tools.sign()`
2. **Device Installation**: `install_apk()` → `adb("install")`
3. **Resource Deployment**: `copy_files()` → `adb("push")` for gadget and scripts
4. **Runtime Injection**: `start_app_on_device()` → `adb("forward")` + `JDWPClient` connection + gadget loading

Sources: [android_unpinner/__main__.py:338-356](), [android_unpinner/__main__.py:359-377](), [android_unpinner/__main__.py:380-393](), [android_unpinner/__main__.py:396-404](), [android_unpinner/__main__.py:407-415]()

## Error Handling and Validation

Each component implements validation and error handling:

```mermaid
graph TB
    subgraph "Device Validation"
        ENSURE["ensure_device_connected()"]
        ADB_STATE["adb('get-state')"]
        CHECK_ERR{CalledProcessError?}
        RAISE_ERR["raise RuntimeError<br/>('No device connected')"]
    end
    
    subgraph "Package Validation"
        PKG_NAME["build_tools.package_name(apk)"]
        GET_PKGS["get_packages()"]
        PKG_EXISTS{"package in packages?"}
        PKG_ERR["raise RuntimeError<br/>('Could not find package')"]
    end
    
    subgraph "JDWP Validation"
        PID_RETRY["for i in range(5)"]
        GET_PID["adb('shell pidof {package}')"]
        PID_ERR{CalledProcessError?}
        SLEEP["sleep(1)"]
        FINAL_ERR["raise (final attempt)"]
    end
    
    ENSURE --> ADB_STATE
    ADB_STATE --> CHECK_ERR
    CHECK_ERR -->|Yes| RAISE_ERR
    
    PKG_NAME --> GET_PKGS
    GET_PKGS --> PKG_EXISTS
    PKG_EXISTS -->|No| PKG_ERR
    
    PID_RETRY --> GET_PID
    GET_PID --> PID_ERR
    PID_ERR -->|Yes, retry < 5| SLEEP
    SLEEP --> GET_PID
    PID_ERR -->|Yes, retry = 5| FINAL_ERR
```

**Diagram: Component-Level Error Handling**

Sources: [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:442-452](), [android_unpinner/__main__.py:202-213]()

## Summary

The four core components work together to enable certificate unpinning on non-rooted devices:

- **JDWP Injection System**: Provides the critical capability to inject native code without root access
- **ADB Integration**: Enables all device communication and file transfer operations
- **Frida Gadget Deployment**: Delivers the runtime instrumentation framework into the app
- **Certificate Unpinning Scripts**: Implements the actual SSL/TLS validation bypasses

This modular architecture allows each component to be developed and tested independently while maintaining clear interfaces between components. The main orchestration in `__main__.py` coordinates these components through well-defined function calls and async workflows.

For implementation details on each component, refer to the respective sub-pages under this section.

Sources: [android_unpinner/__main__.py:1-470](), [README.md:1-94]()

---

# Page: JDWP Injection System

# JDWP Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/jdwplib.py](android_unpinner/jdwplib.py)

</details>



This document describes the Java Debug Wire Protocol (JDWP) client implementation that enables Frida gadget injection into Android applications running on non-rooted devices. This is the core technical innovation that differentiates android-unpinner from root-dependent approaches.

For information about the broader device communication architecture, see [Device Communication](#3.3). For details on what happens after injection (Frida gadget deployment and script execution), see [Frida Gadget Deployment](#4.3) and [Certificate Unpinning Scripts](#4.4).

## Purpose and Architecture

The JDWP injection system provides a custom Python implementation of the Java Debug Wire Protocol, allowing the tool to control debuggable Android applications and inject native libraries without requiring root access. The implementation is minimal but sufficient for the specific operations required: setting breakpoints, invoking methods, and loading the Frida gadget library.

The primary implementation resides in the `JDWPClient` class, which manages the full lifecycle of a debugging session.

```mermaid
graph TB
    subgraph "CLI Layer"
        start_app["start_app_on_device()"]
        inject_frida["inject_frida()<br/>async function"]
    end
    
    subgraph "JDWP Client"
        JDWPClient["JDWPClient class"]
        handshake["__aenter__()<br/>Connection & Handshake"]
        reader_task["_reader_task()<br/>Async packet receiver"]
        send_command["send_command()"]
    end
    
    subgraph "High-Level Operations"
        advance["advance_to_breakpoint()"]
        exec_cmd["exec()<br/>Runtime.exec()"]
        load_lib["load()<br/>System.load()"]
        invoke["invoke_method()"]
    end
    
    subgraph "Low-Level Operations"
        get_class["get_first_class_id()"]
        get_method["get_first_method_id()"]
        create_str["create_string()"]
        get_runtime["get_runtime()"]
    end
    
    subgraph "Protocol Layer"
        Packet["Packet dataclass"]
        Commands["Commands enum"]
        IDSizes["IDSizes dataclass"]
    end
    
    subgraph "Network"
        TCP["TCP Connection<br/>127.0.0.1:port"]
        ADB_Forward["ADB Forward<br/>jdwp:pid"]
    end
    
    start_app --> inject_frida
    inject_frida --> JDWPClient
    JDWPClient --> handshake
    JDWPClient --> reader_task
    JDWPClient --> advance
    advance --> send_command
    exec_cmd --> invoke
    load_lib --> invoke
    invoke --> get_class
    invoke --> get_method
    get_method --> send_command
    get_class --> send_command
    invoke --> create_str
    create_str --> send_command
    exec_cmd --> get_runtime
    send_command --> Packet
    send_command --> Commands
    handshake --> IDSizes
    reader_task --> Packet
    JDWPClient --> TCP
    TCP --> ADB_Forward
```

**Sources:** [android_unpinner/jdwplib.py:1-494](), [android_unpinner/__main__.py:218-239]()

## Connection Establishment

The JDWP connection process involves establishing a TCP connection to a forwarded debugging port, performing a handshake, and querying the VM's data type sizes.

### Connection Workflow

```mermaid
sequenceDiagram
    participant CLI as start_app_on_device()
    participant ADB as adb
    participant JDWPClient
    participant VM as Android VM
    
    CLI->>ADB: set-debug-app -w {package}
    CLI->>ADB: am start -n {activity}
    CLI->>ADB: pidof {package}
    ADB-->>CLI: pid
    CLI->>ADB: forward tcp:0 jdwp:{pid}
    ADB-->>CLI: local_port
    
    CLI->>JDWPClient: JDWPClient("127.0.0.1", local_port)
    JDWPClient->>VM: Connect TCP
    
    JDWPClient->>VM: JDWP-Handshake
    VM-->>JDWPClient: JDWP-Handshake
    
    JDWPClient->>JDWPClient: Start _reader_task()
    
    JDWPClient->>VM: GET_ID_SIZES (0x0107)
    VM-->>JDWPClient: IDSizes data
    
    JDWPClient->>VM: VERSION (0x0101)
    VM-->>JDWPClient: Version info
    
    JDWPClient-->>CLI: Ready
```

The connection establishment is implemented in the `__aenter__` method, which follows Python's async context manager protocol:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Open TCP connection | [android_unpinner/jdwplib.py:112]() |
| 2 | Send/receive handshake | [android_unpinner/jdwplib.py:114-118]() |
| 3 | Start packet reader task | [android_unpinner/jdwplib.py:119]() |
| 4 | Query ID sizes | [android_unpinner/jdwplib.py:121-124]() |
| 5 | Query version info | [android_unpinner/jdwplib.py:126-133]() |

The handshake constant is `b"JDWP-Handshake"` as defined in [android_unpinner/jdwplib.py:28](). The `IDSizes` structure stores the byte sizes for field IDs, method IDs, object IDs, reference IDs, and frame IDs, which are VM-specific and required for correctly encoding subsequent commands.

**Sources:** [android_unpinner/jdwplib.py:110-134](), [android_unpinner/__main__.py:193-216]()

## Protocol Communication

The JDWP protocol uses a binary packet format with separate command and reply packets. The implementation provides asynchronous handling of bidirectional communication.

### Packet Structure

The `Packet` dataclass represents both command and reply packets:

```mermaid
classDiagram
    class Packet {
        +int id
        +int flags
        +int message
        +bytes data
        +bool is_reply
        +__repr__()
        +__bytes__()
    }
    
    class Commands {
        <<enumeration>>
        VERSION = 0x0101
        CLASSES_BY_SIGNATURE = 0x0102
        GET_ID_SIZES = 0x0107
        RESUME_VM = 0x0109
        CREATE_STRING = 0x010B
        METHODS = 0x0205
        INVOKE_STATIC_METHOD = 0x0303
        INVOKE_METHOD = 0x0906
        SET_BREAKPOINT = 0x0F01
        EVENT_COMPOSITE = 0x4064
        STRING_VALUE = 0x0A01
    }
    
    class IDSizes {
        +int field
        +int method
        +int object
        +int reference
        +int frame
    }
    
    Packet --> Commands : uses
    Packet --> IDSizes : sized by
```

**Packet Format (11-byte header + variable data):**

| Bytes | Field | Type | Description |
|-------|-------|------|-------------|
| 0-3 | Length | uint32 | Total packet length including header |
| 4-7 | ID | uint32 | Unique packet identifier |
| 8 | Flags | uint8 | 0x80 if reply, 0x00 if command |
| 9-10 | Message | uint16 | Command code or error code |
| 11+ | Data | bytes | Command-specific payload |

The packet structure is defined in [android_unpinner/jdwplib.py:396-435](), with the binary encoding/decoding handled in `__bytes__` and unpacking in `_reader_task`.

**Sources:** [android_unpinner/jdwplib.py:396-435](), [android_unpinner/jdwplib.py:438-459](), [android_unpinner/jdwplib.py:462-481]()

### Asynchronous Communication

The JDWP client uses Python's `asyncio` for concurrent communication:

```mermaid
graph LR
    subgraph "Command Path"
        send["send_command()"]
        write["writer.write()"]
        wait["asyncio.Event.wait()"]
    end
    
    subgraph "Reply Path"
        reader["_reader_task()"]
        readexactly["reader.readexactly()"]
        parse["Parse packet"]
        route{"Is reply?"}
        signal["Event.set()"]
        queue["server_commands.put()"]
    end
    
    subgraph "Storage"
        reply_waiter["_reply_waiter dict"]
        replies["_replies dict"]
        server_queue["server_commands Queue"]
    end
    
    send --> write
    write --> wait
    wait --> reply_waiter
    
    reader --> readexactly
    readexactly --> parse
    parse --> route
    route -->|Yes| replies
    replies --> signal
    signal --> reply_waiter
    route -->|No| queue
    queue --> server_queue
```

The `_reader_task` continuously reads packets from the socket [android_unpinner/jdwplib.py:140-155](), parsing the header and routing replies to waiting command callers via `asyncio.Event` objects, while server-initiated commands (like breakpoint events) are queued in `server_commands`.

**Sources:** [android_unpinner/jdwplib.py:140-169](), [android_unpinner/jdwplib.py:157-169]()

## Injection Workflow

The complete Frida gadget injection workflow combines several JDWP operations in sequence. This is the core process that enables non-rooted device unpinning.

```mermaid
sequenceDiagram
    participant Main as inject_frida()
    participant Client as JDWPClient
    participant VM as Android VM
    
    Main->>Client: advance_to_breakpoint("Landroid/app/Activity;", "onCreate")
    
    Client->>VM: CLASSES_BY_SIGNATURE
    VM-->>Client: Activity class ID
    
    Client->>VM: METHODS (Activity)
    VM-->>Client: onCreate method ID
    
    Client->>VM: SET_BREAKPOINT (onCreate)
    VM-->>Client: Request ID
    
    Client->>VM: RESUME_VM
    
    VM->>Client: EVENT_COMPOSITE (breakpoint hit)
    Client-->>Main: thread_id
    
    Main->>Client: exec(thread_id, "cp /data/local/tmp/libgadget.so ...")
    Client->>VM: Invoke Runtime.exec()
    VM-->>Client: Process
    Client->>VM: Invoke Process.waitFor()
    VM-->>Client: Exit code 0
    Client-->>Main: 0
    
    Main->>Client: exec(thread_id, "cp /data/local/tmp/libgadget.config.so ...")
    Client-->>Main: 0
    
    Main->>Client: load(thread_id, "/data/data/{package}/libgadget.so")
    Client->>VM: CREATE_STRING (path)
    VM-->>Client: String ID
    Client->>VM: Invoke Runtime.load()
    VM-->>Client: Success (gadget loaded)
    Client-->>Main: Success
    
    Main->>Client: send_command(RESUME_VM)
    Client-->>Main: Complete
```

The injection workflow is orchestrated in the `inject_frida` async function [android_unpinner/__main__.py:218-239]():

1. **Advance to breakpoint**: Pause execution at `Activity.onCreate()` to obtain a valid thread ID
2. **Copy gadget files**: Use `Runtime.exec("cp ...")` to copy files from `/data/local/tmp` to the app's private directory
3. **Load gadget**: Use `System.load()` to dynamically load the Frida gadget native library
4. **Resume VM**: Continue normal app execution with Frida now active

**Sources:** [android_unpinner/__main__.py:218-239](), [android_unpinner/jdwplib.py:223-264]()

## Key Operations

### Breakpoint Management

The `advance_to_breakpoint` method sets a breakpoint at a specific method and resumes the VM until that breakpoint is hit:

```mermaid
flowchart TD
    Start["advance_to_breakpoint(cls_sig, method_name)"]
    
    GetClass["get_first_class_id(cls_sig)"]
    GetMethod["get_first_method_id(cls_id, method_name)"]
    
    SetBP["send_command(SET_BREAKPOINT)<br/>EventKind: 0x02<br/>SuspendPolicy: 0x02<br/>Location modifier"]
    
    Resume["send_command(RESUME_VM)"]
    
    Wait["Wait for server_commands"]
    
    Check{"Command matches<br/>EVENT_COMPOSITE<br/>with request ID?"}
    
    Extract["Extract thread_id<br/>from event data"]
    
    Return["Return thread_id"]
    
    Start --> GetClass
    GetClass --> GetMethod
    GetMethod --> SetBP
    SetBP --> Resume
    Resume --> Wait
    Wait --> Check
    Check -->|No| Wait
    Check -->|Yes| Extract
    Extract --> Return
```

The breakpoint data structure encodes:
- Event kind: `0x02` (Breakpoint)
- Suspend policy: `0x02` (Suspend all threads)
- One modifier: `0x07` (Location-only modifier)
- Location: `0x01` (class type) + class ID + method ID + offset (8 zero bytes for method entry)

This is implemented in [android_unpinner/jdwplib.py:223-264]().

**Sources:** [android_unpinner/jdwplib.py:223-264]()

### Method Invocation

The JDWP client provides both static and instance method invocation:

| Operation | Command | Use Case |
|-----------|---------|----------|
| `invoke_method` | `INVOKE_METHOD` (0x0906) | Instance method calls |
| `get_runtime` | `INVOKE_STATIC_METHOD` (0x0303) | Get Runtime.getRuntime() |

**Method Invocation Arguments Structure:**

```mermaid
graph TD
    subgraph "invoke_method Parameters"
        obj["object_id<br/>(object/reference size bytes)"]
        thread["thread_id<br/>(object size bytes)"]
        class["class_id<br/>(reference size bytes)"]
        method["method_id<br/>(method size bytes)"]
        args["arguments<br/>(variable)"]
        opts["invoke_options<br/>(4 bytes, 0x00000000)"]
    end
    
    subgraph "Argument Encoding"
        count["Argument count<br/>(4 bytes)"]
        tag1["Type tag<br/>(1 byte, e.g. 'L' for object)"]
        val1["Value<br/>(size depends on type)"]
    end
    
    obj --> thread
    thread --> class
    class --> method
    method --> args
    args --> opts
    
    args -.-> count
    count -.-> tag1
    tag1 -.-> val1
```

The invocation returns a response where the last `object_size` bytes represent an exception object reference. If non-zero, the method threw an exception, which is then retrieved and decoded by invoking `Throwable.toString()` [android_unpinner/jdwplib.py:320-347]().

**Sources:** [android_unpinner/jdwplib.py:296-349](), [android_unpinner/jdwplib.py:266-286]()

### Command Execution

The `exec` method wraps `Runtime.exec(String)` to execute shell commands within the app's security context:

```mermaid
sequenceDiagram
    participant Caller
    participant exec as exec(thread_id, cmd)
    participant Runtime
    participant Process
    
    Caller->>exec: "cp /data/local/tmp/libgadget.so ..."
    exec->>Runtime: get_runtime(thread_id)
    Runtime-->>exec: runtime_id
    
    exec->>exec: create_string(cmd)
    exec-->>exec: cmd_str_id
    
    exec->>Runtime: invoke_method(runtime_id, "exec(Ljava/lang/String;)Ljava/lang/Process;")
    Runtime-->>exec: process_id
    
    exec->>Process: invoke_method(process_id, "waitFor()I")
    Process-->>exec: exit_code
    
    exec-->>Caller: exit_code
```

This is implemented in [android_unpinner/jdwplib.py:351-375](). The method:
1. Obtains the Runtime instance via `Runtime.getRuntime()`
2. Creates a string object on the VM with the command
3. Invokes `Runtime.exec(String)` to start the process
4. Waits for the process to complete via `Process.waitFor()`
5. Returns the exit code

**Sources:** [android_unpinner/jdwplib.py:351-375](), [android_unpinner/jdwplib.py:266-286](), [android_unpinner/jdwplib.py:288-294]()

### Library Loading

The `load` method invokes `System.load(String)` to load the Frida gadget native library:

```mermaid
flowchart LR
    load["load(thread_id, path)"]
    get_runtime["get_runtime(thread_id)"]
    create_str["create_string(path)"]
    invoke["invoke_method(runtime_id, 'load(Ljava/lang/String;)V', args)"]
    
    load --> get_runtime
    load --> create_str
    get_runtime --> invoke
    create_str --> invoke
    invoke --> |"Returns 'V' (void)"| success["Library loaded in VM"]
```

The implementation is in [android_unpinner/jdwplib.py:377-393](). The method signature is `load(Ljava/lang/String;)V`, where the `V` return type indicates void. The path must be absolute and accessible to the app's user ID.

**Sources:** [android_unpinner/jdwplib.py:377-393]()

## Class and Method Resolution

The JDWP client maintains caches for resolved classes and methods to avoid redundant protocol round-trips:

```mermaid
graph TB
    subgraph "Caching Strategy"
        cache_classes["_classes_cache<br/>dict[str, bytes]<br/>cls_sig → class_id"]
        cache_methods["_methods_cache<br/>dict[bytes, bytes]<br/>class_id → methods_data"]
    end
    
    subgraph "Resolution Flow"
        get_class["get_first_class_id(cls_sig)"]
        check_cache1{"In _classes_cache?"}
        query1["CLASSES_BY_SIGNATURE"]
        store1["Cache class_id"]
        
        get_method["get_first_method_id(cls_id, method_sig)"]
        check_cache2{"In _methods_cache?"}
        query2["METHODS"]
        store2["Cache methods data"]
        parse["Parse methods data<br/>Match by name/signature"]
    end
    
    get_class --> check_cache1
    check_cache1 -->|Yes| return1["Return cached"]
    check_cache1 -->|No| query1
    query1 --> store1
    store1 --> cache_classes
    
    get_method --> check_cache2
    check_cache2 -->|Yes| parse
    check_cache2 -->|No| query2
    query2 --> store2
    store2 --> cache_methods
    cache_methods --> parse
```

**Method Signature Parsing:**

The `get_first_method_id` accepts signatures in two forms:
- Simple name: `"onCreate"`
- Full signature: `"onCreate(Landroid/os/Bundle;)V"`

The full signature includes parameter types and return type in JNI format [android_unpinner/jdwplib.py:198-204]().

**Sources:** [android_unpinner/jdwplib.py:171-221](), [android_unpinner/jdwplib.py:65-66]()

## Data Type Encoding

JDWP uses specific encoding for various Java types:

| Type | Tag | Size | Example |
|------|-----|------|---------|
| String reference | `L` | `sizes.reference` bytes | [android_unpinner/jdwplib.py:363]() |
| Object reference | `L` | `sizes.object` bytes | Various |
| Integer | `I` | 4 bytes | [android_unpinner/jdwplib.py:371]() |
| Void | `V` | 0 bytes | [android_unpinner/jdwplib.py:393]() |

String encoding uses a 4-byte length prefix followed by UTF-8 bytes:

```python
def _encode_jdwp_str(x: str) -> bytes:
    xb = x.encode()
    return len(xb).to_bytes(4, "big") + xb
```

This is implemented in [android_unpinner/jdwplib.py:490-493]() with the corresponding decoder in [android_unpinner/jdwplib.py:484-487]().

**Sources:** [android_unpinner/jdwplib.py:484-493]()

## Integration with Main Application

The JDWP client integrates with the CLI through the `start_app_on_device` function:

```mermaid
graph TB
    subgraph "CLI Command Handler"
        cmd_all["all_cmd()"]
        cmd_start["start_app()"]
    end
    
    subgraph "App Startup"
        start_fn["start_app_on_device(package_name)"]
        set_debug["adb shell am set-debug-app -w"]
        start_activity["adb shell am start -n"]
        get_pid["adb shell pidof"]
        forward["adb forward tcp:0 jdwp:pid"]
    end
    
    subgraph "JDWP Injection"
        inject["inject_frida()<br/>async function"]
        context["async with JDWPClient"]
        advance["advance_to_breakpoint"]
        copy1["exec: cp libgadget.so"]
        copy2["exec: cp libgadget.config.so"]
        load["load libgadget.so"]
        resume["RESUME_VM"]
    end
    
    cmd_all --> start_fn
    cmd_start --> start_fn
    start_fn --> set_debug
    set_debug --> start_activity
    start_activity --> get_pid
    get_pid --> forward
    forward --> inject
    inject --> context
    context --> advance
    advance --> copy1
    copy1 --> copy2
    copy2 --> load
    load --> resume
```

The function performs these operations in sequence:
1. Configure the app as debuggable via `am set-debug-app -w` (wait for debugger)
2. Start the app's main activity
3. Poll for the process ID using `pidof`
4. Forward the JDWP port via `adb forward`
5. Create an async task that establishes the JDWP connection and performs injection
6. Run the async task with `asyncio.run()`

**Sources:** [android_unpinner/__main__.py:193-239]()

## Error Handling

The JDWP client includes error handling for common failure scenarios:

**Method Invocation Exceptions:**

When a method throws an exception, the response's exception field is non-zero. The client retrieves the exception message by:
1. Checking if the exception reference is non-zero [android_unpinner/jdwplib.py:320-321]()
2. Invoking `Throwable.toString()` on the exception object [android_unpinner/jdwplib.py:322-336]()
3. Retrieving the string value [android_unpinner/jdwplib.py:341-344]()
4. Raising a `RuntimeError` with the exception message [android_unpinner/jdwplib.py:345-347]()

**Command Error Codes:**

Reply packets include an error code in the `message` field. Non-zero values indicate errors, which are logged at ERROR level [android_unpinner/jdwplib.py:154-155]().

**Connection Failures:**

The handshake verification ensures the connection is established correctly [android_unpinner/jdwplib.py:114-118](). Mismatches in the handshake response raise a `RuntimeError`.

**Sources:** [android_unpinner/jdwplib.py:320-347](), [android_unpinner/jdwplib.py:154-155](), [android_unpinner/jdwplib.py:114-118]()

---

# Page: ADB Integration

# ADB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/platform_tools/__init__.py](android_unpinner/vendor/platform_tools/__init__.py)

</details>



The ADB Integration component provides a platform-agnostic wrapper around Android Debug Bridge (ADB) functionality. This system handles platform-specific binary selection, device communication, and exposes common ADB operations used throughout the unpinning workflow. The wrapper abstracts platform differences and provides a unified interface for device operations including APK installation, file transfer, process management, and application control.

For information about the JDWP protocol used for runtime injection over ADB, see [JDWP Injection System](#4.1). For details on the bundled ADB binaries across platforms, see [Platform Tools (ADB)](#6.3).

## Platform-Specific Binary Selection

The ADB wrapper automatically detects the host platform and selects the appropriate ADB binary from the vendored platform tools. The system uses `sys.platform` to distinguish between Windows (`win32`), macOS (`darwin`), and Linux platforms, mapping each to its corresponding binary path.

```mermaid
flowchart TD
    START["sys.platform detection"] --> CHECK{Platform?}
    
    CHECK -->|"win32"| WIN["adb_binary = here / 'win32' / 'adb.exe'"]
    CHECK -->|"darwin"| MAC["adb_binary = here / 'darwin' / 'adb'"]
    CHECK -->|"other"| LINUX["adb_binary = here / 'linux' / 'adb'"]
    
    WIN --> ADB_FUNC["adb() function wrapper"]
    MAC --> ADB_FUNC
    LINUX --> ADB_FUNC
    
    ADB_FUNC --> DEVICE_CHECK{device serial set?}
    DEVICE_CHECK -->|Yes| WITH_DEVICE["Command: adb_binary -s {device} {cmd}"]
    DEVICE_CHECK -->|No| NO_DEVICE["Command: adb_binary {cmd}"]
    
    WITH_DEVICE --> SUBPROCESS["subprocess.run(shell=True)"]
    NO_DEVICE --> SUBPROCESS
```

**Binary Selection by Platform**

| Platform | Binary Path | Platform Identifier |
|----------|-------------|---------------------|
| Windows | `vendor/platform_tools/win32/adb.exe` | `sys.platform == "win32"` |
| macOS | `vendor/platform_tools/darwin/adb` | `sys.platform == "darwin"` |
| Linux | `vendor/platform_tools/linux/adb` | Default (all other platforms) |

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

## Core ADB Wrapper Function

The `adb()` function in [android_unpinner/vendor/platform_tools/__init__.py:17-32]() serves as the primary interface for executing ADB commands. This function constructs command strings, handles device targeting, executes commands via subprocess, and provides debug logging for all operations.

```mermaid
flowchart LR
    INPUT["adb(cmd: str)"] --> BUILD_CMD["Build command string<br/>base = adb_binary"]
    
    BUILD_CMD --> DEVICE_CHECK{Global device<br/>variable set?}
    DEVICE_CHECK -->|Yes| ADD_DEVICE["base += ' -s {device}'<br/>Log device selection"]
    DEVICE_CHECK -->|No| SKIP_DEVICE["Use base as-is"]
    
    ADD_DEVICE --> FULL_CMD["full_cmd = base + ' ' + cmd"]
    SKIP_DEVICE --> FULL_CMD
    
    FULL_CMD --> SUBPROCESS["subprocess.run(<br/>shell=True,<br/>check=True,<br/>capture_output=True,<br/>text=True)"]
    
    SUBPROCESS --> ERROR_CHECK{Success?}
    ERROR_CHECK -->|CalledProcessError| LOG_ERROR["Log stdout/stderr<br/>Re-raise exception"]
    ERROR_CHECK -->|Success| LOG_SUCCESS["Log stdout/stderr<br/>Return CompletedProcess"]
```

**Function Signature and Behavior**

The wrapper returns a `subprocess.CompletedProcess[str]` object, allowing callers to access `.stdout`, `.stderr`, and `.returncode` attributes. All output is captured as text, and the function raises `subprocess.CalledProcessError` on non-zero exit codes due to `check=True`.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:17-32]()

## Device Targeting for Multiple Devices

When multiple Android devices are connected via ADB, the wrapper supports targeting specific devices using the `-s` serial number flag. The global `device` variable stores the selected device serial, which is set via the `set_device()` function and applied to all subsequent ADB commands.

```mermaid
flowchart TD
    CLI_OPTION["CLI --device option"] --> CALLBACK["_device(ctx, param, val)<br/>android_unpinner/__main__.py:313-315"]
    
    CALLBACK --> SET_DEV["set_device(val)<br/>platform_tools/__init__.py:35-38"]
    
    SET_DEV --> GLOBAL["Set global device variable<br/>device = device_serial"]
    
    GLOBAL --> USAGE["All subsequent adb() calls<br/>include -s flag"]
    
    USAGE --> EXAMPLE1["adb('shell pm list packages')<br/>→ adb -s {device} shell pm list packages"]
    USAGE --> EXAMPLE2["adb('install app.apk')<br/>→ adb -s {device} install app.apk"]
    USAGE --> EXAMPLE3["adb('shell getprop')<br/>→ adb -s {device} shell getprop"]
```

**Device Selection Flow**

1. User passes `--device SERIAL` to any CLI command
2. Click callback invokes `set_device(SERIAL)` [android_unpinner/__main__.py:313-315]()
3. Global `device` variable is set [android_unpinner/vendor/platform_tools/__init__.py:37-38]()
4. All `adb()` calls automatically include `-s SERIAL` [android_unpinner/vendor/platform_tools/__init__.py:20-22]()

Sources: [android_unpinner/__main__.py:313-324](), [android_unpinner/vendor/platform_tools/__init__.py:35-38](), [android_unpinner/vendor/platform_tools/__init__.py:6](), [android_unpinner/vendor/platform_tools/__init__.py:20-22]()

## Common ADB Operations

The tool uses a variety of ADB commands throughout the unpinning workflow. These operations are implemented as wrapper functions in `__main__.py` that call the core `adb()` function with specific command strings.

```mermaid
flowchart TB
    subgraph "Device Validation"
        ENSURE["ensure_device_connected()<br/>__main__.py:75-79"]
        ENSURE --> CMD_STATE["adb('get-state')"]
    end
    
    subgraph "Package Management"
        INSTALL["install_apk(apk_files)<br/>__main__.py:82-105"]
        UNINSTALL["Uninstall existing:<br/>adb('uninstall {package}')"]
        INSTALL_SINGLE["Single APK:<br/>adb('install --no-incremental {apk}')"]
        INSTALL_MULTI["Split APKs:<br/>adb('install-multiple --no-incremental ...')"]
        
        INSTALL --> UNINSTALL
        INSTALL --> INSTALL_SINGLE
        INSTALL --> INSTALL_MULTI
        
        LIST_PKG["get_packages()<br/>__main__.py:242-244"]
        LIST_PKG --> CMD_LIST["adb('shell pm list packages')"]
        
        GET_APKS["get_apks(package, outdir)<br/>__main__.py:442-466"]
        GET_APKS --> CMD_PATH["adb('shell pm path {package}')"]
        GET_APKS --> CMD_PULL["adb('pull {apk} {outfile}')"]
    end
    
    subgraph "File Operations"
        COPY["copy_files()<br/>__main__.py:170-191"]
        COPY --> CMD_ARCH["adb('shell getprop ro.product.cpu.abi')"]
        COPY --> CMD_PUSH1["adb('push {gadget} /data/local/tmp/libgadget.so')"]
        COPY --> CMD_PUSH2["adb('push {config} /data/local/tmp/libgadget.config.so')"]
        COPY --> CMD_PUSH3["adb('push scripts/. /data/local/tmp/android-unpinner/')"]
        COPY --> CMD_LS["adb('shell ls /data/local/tmp/android-unpinner')"]
    end
    
    subgraph "Application Control"
        START["start_app_on_device(package)<br/>__main__.py:193-239"]
        START --> CMD_DEBUG["adb('shell am set-debug-app -w {package}')"]
        START --> CMD_RESOLVE["adb('shell cmd package resolve-activity ...')"]
        START --> CMD_START["adb('shell am start -n {activity}')"]
        START --> CMD_PIDOF["adb('shell pidof {package}')"]
        START --> CMD_FORWARD["adb('forward tcp:0 jdwp:{pid}')"]
    end
```

**ADB Command Catalog**

| Operation | ADB Command | Purpose | Implementation |
|-----------|-------------|---------|----------------|
| Device State | `get-state` | Verify device connection | [__main__.py:77]() |
| List Packages | `shell pm list packages` | Enumerate installed apps | [__main__.py:243]() |
| Package Info | `shell pm path {package}` | Get APK paths on device | [__main__.py:450]() |
| Uninstall | `uninstall {package}` | Remove existing app | [__main__.py:98]() |
| Install Single | `install --no-incremental {apk}` | Install standalone APK | [__main__.py:104]() |
| Install Multiple | `install-multiple --no-incremental {apks}` | Install split APKs | [__main__.py:102]() |
| Architecture Detection | `shell getprop ro.product.cpu.abi` | Detect device CPU architecture | [__main__.py:177]() |
| Push File | `push {src} {dst}` | Transfer file to device | [__main__.py:182-186]() |
| List Files | `shell ls {path}` | List directory contents | [__main__.py:187]() |
| Pull File | `pull {src} {dst}` | Transfer file from device | [__main__.py:464]() |
| Set Debug App | `shell am set-debug-app -w {package}` | Configure app for debugging | [__main__.py:196]() |
| Resolve Activity | `shell cmd package resolve-activity --brief {package}` | Find launcher activity | [__main__.py:197-199]() |
| Start Activity | `shell am start -n {activity}` | Launch application | [__main__.py:200]() |
| Get Process ID | `shell pidof {package}` | Find running process | [__main__.py:206]() |
| Port Forwarding | `forward tcp:0 jdwp:{pid}` | Forward JDWP port | [__main__.py:215]() |

Sources: [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:82-105](), [android_unpinner/__main__.py:170-191](), [android_unpinner/__main__.py:193-239](), [android_unpinner/__main__.py:242-244](), [android_unpinner/__main__.py:442-466]()

## Integration with Unpinning Workflow

ADB operations are orchestrated across multiple phases of the unpinning workflow. The wrapper provides the foundation for device communication used by APK installation, Frida gadget deployment, and runtime injection phases.

```mermaid
sequenceDiagram
    participant CLI as CLI Command
    participant Main as __main__.py
    participant ADB as platform_tools.adb()
    participant Device as Android Device
    
    Note over CLI,Device: Phase 1: APK Installation
    CLI->>Main: all_cmd(apk_files)
    Main->>ADB: adb('get-state')
    ADB->>Device: Check connection
    Device-->>ADB: OK
    Main->>ADB: adb('shell pm list packages')
    ADB-->>Main: Package list
    Main->>ADB: adb('uninstall {package}')
    ADB->>Device: Remove existing app
    Main->>ADB: adb('install --no-incremental {apk}')
    ADB->>Device: Install modified APK
    
    Note over CLI,Device: Phase 2: Gadget Deployment
    Main->>ADB: adb('shell getprop ro.product.cpu.abi')
    ADB-->>Main: arm64-v8a
    Main->>ADB: adb('push gadget /data/local/tmp/libgadget.so')
    ADB->>Device: Transfer gadget library
    Main->>ADB: adb('push config /data/local/tmp/libgadget.config.so')
    ADB->>Device: Transfer gadget config
    Main->>ADB: adb('push scripts/. /data/local/tmp/android-unpinner/')
    ADB->>Device: Transfer unpinning scripts
    
    Note over CLI,Device: Phase 3: App Launch & Injection
    Main->>ADB: adb('shell am set-debug-app -w {package}')
    ADB->>Device: Configure debug mode
    Main->>ADB: adb('shell cmd package resolve-activity ...')
    ADB-->>Main: com.example/.MainActivity
    Main->>ADB: adb('shell am start -n {activity}')
    ADB->>Device: Launch app (suspended)
    Main->>ADB: adb('shell pidof {package}')
    ADB-->>Main: 12345
    Main->>ADB: adb('forward tcp:0 jdwp:12345')
    ADB-->>Main: Local port 39871
    Note over Main: JDWP injection proceeds<br/>over forwarded port
```

**Workflow Integration Points**

1. **Device Validation**: `ensure_device_connected()` called before any device operation [__main__.py:75-79]()
2. **APK Installation**: `install_apk()` handles uninstall and install operations [__main__.py:82-105]()
3. **Gadget Deployment**: `copy_files()` detects architecture and pushes resources [__main__.py:170-191]()
4. **Application Launch**: `start_app_on_device()` configures debugging and forwards JDWP port [__main__.py:193-239]()

Each function calls `adb()` multiple times, with the wrapper handling platform-specific binary selection, device targeting, error handling, and debug logging transparently.

Sources: [android_unpinner/__main__.py:338-356](), [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:82-105](), [android_unpinner/__main__.py:170-191](), [android_unpinner/__main__.py:193-239]()

## Error Handling and Logging

The ADB wrapper provides comprehensive error handling and debug logging for all operations. Failed commands raise `subprocess.CalledProcessError` with captured stdout/stderr, while successful operations log command details at debug level.

**Logging Behavior**

- **Debug Level**: All ADB commands, their full command strings, stdout, and stderr are logged [platform_tools/__init__.py:22](), [platform_tools/__init__.py:29](), [platform_tools/__init__.py:31]()
- **Error Propagation**: `subprocess.CalledProcessError` exceptions are re-raised with logged output [platform_tools/__init__.py:28-30]()
- **Device Selection**: When a specific device is targeted, the device serial is logged [platform_tools/__init__.py:22]()

**Exception Handling Pattern**

```python
# From android_unpinner/__main__.py:75-79
def ensure_device_connected() -> None:
    try:
        adb("get-state")
    except subprocess.CalledProcessError:
        raise RuntimeError("No device connected via ADB.")
```

This pattern is used throughout the codebase to convert low-level ADB failures into application-specific errors with clear error messages.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:24-32](), [android_unpinner/__main__.py:75-79]()

---

# Page: Frida Gadget Deployment

# Frida Gadget Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/__init__.py](android_unpinner/vendor/__init__.py)
- [android_unpinner/vendor/frida/gadget-config-listen.json](android_unpinner/vendor/frida/gadget-config-listen.json)
- [android_unpinner/vendor/frida/gadget-config-script-directory.json](android_unpinner/vendor/frida/gadget-config-script-directory.json)

</details>



This document explains the Frida gadget component: its architecture variants, configuration modes, and the deployment workflow that places the gadget on the device and into the target application. For details on how the gadget is injected into the running application process, see [JDWP Injection System](#4.1). For information about the JavaScript scripts executed by the gadget, see [Certificate Unpinning Scripts](#4.4).

## Frida Gadget Overview

The Frida gadget is a native shared library (`.so` file) that embeds the Frida runtime into an application process. Unlike the standard Frida approach which requires a `frida-server` daemon running on the device (typically requiring root access), the gadget operates in-process within the target application itself. This enables instrumentation on non-rooted devices.

The gadget provides a complete JavaScript runtime (V8 or QuickJS depending on architecture) and the Frida instrumentation API, allowing it to hook Java methods, native functions, and modify application behavior at runtime.

**Sources:** [android_unpinner/__main__.py:23-24]()

## Architecture Variants

The Frida gadget is compiled separately for each Android architecture. The system bundles four variants to support all common Android devices:

| Architecture | ABI String | Gadget File | Bit Width |
|--------------|-----------|-------------|-----------|
| ARM | `armeabi-v7a` | `frida-gadget-16.0.10-android-arm.so` | 32-bit |
| ARM64 | `arm64-v8a` | `frida-gadget-16.0.10-android-arm64.so` | 64-bit |
| x86 | `x86` | `frida-gadget-16.0.10-android-x86.so` | 32-bit |
| x86_64 | `x86_64` | `frida-gadget-16.0.10-android-x86_64.so` | 64-bit |

All gadget binaries are stored in the vendored Frida directory and mapped in the `gadget_files` dictionary for runtime selection.

```mermaid
graph TB
    subgraph "Gadget File Selection"
        START["copy_files()"] --> DETECT["adb shell getprop ro.product.cpu.abi"]
        DETECT --> CHECK{ABI Value?}
        CHECK -->|"armeabi-v7a"| MAP1["Map to 'arm'"]
        CHECK -->|"arm64-v8a"| ARM64["Use 'arm64'"]
        CHECK -->|"x86"| X86["Use 'x86'"]
        CHECK -->|"x86_64"| X86_64["Use 'x86_64'"]
        MAP1 --> LOOKUP["gadget_files.get(abi)"]
        ARM64 --> LOOKUP
        X86 --> LOOKUP
        X86_64 --> LOOKUP
        LOOKUP --> DEFAULT["Fallback: gadget_files['arm64']"]
        DEFAULT --> SELECT["Selected gadget file"]
    end
    
    subgraph "Gadget Files Dictionary"
        DICT["gadget_files"]
        ARM_FILE["frida-gadget-16.0.10-android-arm.so"]
        ARM64_FILE["frida-gadget-16.0.10-android-arm64.so"]
        X86_FILE["frida-gadget-16.0.10-android-x86.so"]
        X86_64_FILE["frida-gadget-16.0.10-android-x86_64.so"]
        DICT --> ARM_FILE
        DICT --> ARM64_FILE
        DICT --> X86_FILE
        DICT --> X86_64_FILE
    end
```

**Architecture Detection and Selection Process**

The device architecture is detected at runtime using ADB to query the `ro.product.cpu.abi` system property [android_unpinner/__main__.py:177](). The system handles the special case where older ARM devices report `armeabi-v7a`, mapping this to the `arm` key in the gadget files dictionary [android_unpinner/__main__.py:178-179](). If no matching architecture is found, the system defaults to ARM64 which has the broadest compatibility with modern devices [android_unpinner/__main__.py:180]().

**Sources:** [android_unpinner/vendor/__init__.py:5-11](), [android_unpinner/__main__.py:176-180]()

## Configuration Modes

The Frida gadget behavior is controlled by a JSON configuration file named `libgadget.config.so` that must be deployed alongside the gadget library. The system supports two configuration modes:

### Script Directory Mode (Default)

```json
{
  "interaction": {
    "type": "script-directory",
    "path": "/data/local/tmp/android-unpinner",
    "on_change": "reload"
  }
}
```

In this mode, the gadget automatically loads and executes all JavaScript files from the specified directory. The `on_change: reload` setting enables hot-reloading: scripts are automatically reloaded when files in the directory change, allowing rapid development and testing without restarting the application.

This is the default mode used by android-unpinner [android_unpinner/__main__.py:27]() and is selected via the `gadget_config_file_script_directory` path [android_unpinner/vendor/__init__.py:12]().

**Sources:** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7](), [android_unpinner/__main__.py:27]()

### Listen Mode

```json
{
  "interaction": {
    "type": "listen"
  }
}
```

In this mode, the gadget exposes a TCP server that accepts connections from external Frida clients (e.g., `frida-tools`, `frida-ps`, or custom Python scripts). This enables interactive debugging and dynamic script injection without pre-deploying scripts to the device.

Users can activate listen mode by passing the `--listen` flag to CLI commands [android_unpinner/__main__.py:303-310](), which switches the configuration to `gadget_config_file_listen` [android_unpinner/vendor/__init__.py:13]().

**Sources:** [android_unpinner/vendor/frida/gadget-config-listen.json:1-5](), [android_unpinner/__main__.py:297-310]()

## Deployment Workflow

The gadget deployment process consists of two phases: staging files on the device and injecting them into the application process.

```mermaid
flowchart TD
    START["copy_files()"] --> ARCH["Detect device architecture<br/>adb shell getprop ro.product.cpu.abi"]
    ARCH --> SELECT["Select gadget variant<br/>gadget_files[abi]"]
    
    SELECT --> PUSH1["Push gadget to device<br/>adb push {gadget_file}<br/>/data/local/tmp/libgadget.so"]
    PUSH1 --> PUSH2["Push config to device<br/>adb push {gadget_config_file}<br/>/data/local/tmp/libgadget.config.so"]
    PUSH2 --> PUSH3["Push scripts directory<br/>adb push scripts/.<br/>/data/local/tmp/android-unpinner/"]
    
    PUSH3 --> STAGED["Files staged in /data/local/tmp/"]
    
    STAGED --> JDWP_START["start_app_on_device()"]
    JDWP_START --> BREAKPOINT["Wait for Activity.onCreate<br/>via JDWP"]
    
    BREAKPOINT --> COPY1["Copy gadget to app data dir<br/>cp /data/local/tmp/libgadget.so<br/>/data/data/{package}/libgadget.so"]
    COPY1 --> COPY2["Copy config to app data dir<br/>cp /data/local/tmp/libgadget.config.so<br/>/data/data/{package}/libgadget.config.so"]
    
    COPY2 --> LOAD["Inject gadget<br/>System.load('/data/data/{package}/libgadget.so')"]
    LOAD --> RESUME["Resume app execution"]
    RESUME --> EXECUTE["Gadget loads config<br/>Executes scripts or listens"]
```

### Phase 1: Staging to Device

The `copy_files()` function [android_unpinner/__main__.py:170-191]() handles the initial deployment of Frida resources to the device's shared temporary directory:

1. **Architecture Detection**: Query the device's CPU architecture via `adb shell getprop ro.product.cpu.abi` [android_unpinner/__main__.py:177]()

2. **Gadget Selection**: Map the architecture string to the appropriate gadget file from the `gadget_files` dictionary [android_unpinner/__main__.py:180]()

3. **File Transfers**:
   - Push the selected gadget to `/data/local/tmp/libgadget.so` [android_unpinner/__main__.py:182]()
   - Push the configuration file to `/data/local/tmp/libgadget.config.so` [android_unpinner/__main__.py:183]()
   - Push all JavaScript scripts to `/data/local/tmp/android-unpinner/` [android_unpinner/__main__.py:185-186]()

The `/data/local/tmp/` directory is world-readable but owned by the shell user, making it a suitable staging area for files that will be copied into individual application data directories.

**Sources:** [android_unpinner/__main__.py:170-191]()

### Phase 2: Injection into Application

The `start_app_on_device()` function [android_unpinner/__main__.py:193-240]() coordinates the JDWP-based injection process:

1. **Application Startup**: Launch the application in debug mode with the process suspended [android_unpinner/__main__.py:195-200]()

2. **JDWP Connection**: Establish a Java Debug Wire Protocol connection to the suspended process [android_unpinner/__main__.py:220]()

3. **Breakpoint Wait**: Advance execution until `android.app.Activity.onCreate` is reached [android_unpinner/__main__.py:222-224](). This ensures the application's Java runtime is fully initialized before injection.

4. **Gadget Transfer**: Use JDWP's command execution capability to copy files from `/data/local/tmp/` to the application's private data directory `/data/data/{package}/`:
   - Copy `libgadget.so` [android_unpinner/__main__.py:226-229]()
   - Copy `libgadget.config.so` [android_unpinner/__main__.py:230-233]()

5. **Library Loading**: Execute `System.load()` via JDWP to load the gadget library [android_unpinner/__main__.py:235](). This triggers the gadget's initialization, which reads the configuration file and either starts the listen server or loads scripts from the configured directory.

6. **Resume Execution**: Resume normal application execution [android_unpinner/__main__.py:237]()

**Sources:** [android_unpinner/__main__.py:193-240](), [android_unpinner/__main__.py:218-239]()

## File Naming Convention

The gadget and configuration files use specific names that Frida recognizes:

| Component | Temporary Location | Application Directory |
|-----------|-------------------|----------------------|
| Gadget Library | `/data/local/tmp/libgadget.so` | `/data/data/{package}/libgadget.so` |
| Configuration | `/data/local/tmp/libgadget.config.so` | `/data/data/{package}/libgadget.config.so` |
| Scripts | `/data/local/tmp/android-unpinner/*.js` | Referenced via config path |

The constants `LIBGADGET = "libgadget.so"` and `LIBGADGET_CONF = "libgadget.config.so"` [android_unpinner/__main__.py:23-24]() define these filenames. The `.so` extension on the configuration file is required by Frida's gadget loading mechanism, which looks for a configuration file matching the gadget library name with an additional `.config.so` suffix.

In script-directory mode, scripts remain in `/data/local/tmp/android-unpinner/` where they are readable by all applications, enabling script reuse across multiple instrumented apps without duplicating files.

**Sources:** [android_unpinner/__main__.py:23-24](), [android_unpinner/__main__.py:182-186](), [android_unpinner/__main__.py:226-233]()

## Integration with Other Components

```mermaid
graph TB
    subgraph "CLI Layer"
        ALL_CMD["all command"]
        PUSH_CMD["push_resources command"]
        START_CMD["start_app command"]
    end
    
    subgraph "Deployment Functions"
        COPY["copy_files()"]
        START["start_app_on_device()"]
    end
    
    subgraph "Gadget Selection"
        VENDOR["vendor/__init__.py<br/>gadget_files dict<br/>gadget_config_file_*"]
    end
    
    subgraph "JDWP System"
        JDWP_CLIENT["jdwplib.JDWPClient"]
        EXEC["client.exec()"]
        LOAD["client.load()"]
    end
    
    subgraph "Device"
        TMP["/data/local/tmp/<br/>Staging area"]
        APP_DATA["/data/data/{package}/<br/>Application directory"]
    end
    
    ALL_CMD --> COPY
    PUSH_CMD --> COPY
    ALL_CMD --> START
    START_CMD --> START
    
    COPY --> VENDOR
    VENDOR --> TMP
    
    START --> JDWP_CLIENT
    JDWP_CLIENT --> EXEC
    EXEC --> APP_DATA
    JDWP_CLIENT --> LOAD
    LOAD --> APP_DATA
    TMP -.-> EXEC
```

The gadget deployment system integrates with:

- **CLI Commands**: The `all`, `push_resources`, and `start_app` commands invoke deployment functions [android_unpinner/__main__.py:327-416]()
- **Vendor Module**: Provides gadget file paths and configurations [android_unpinner/vendor/__init__.py:5-13]()
- **JDWP Client**: Enables file copying and library loading within the application process (see [JDWP Injection System](#4.1))
- **ADB Integration**: Handles all device communication for file transfers and command execution (see [ADB Integration](#4.2))

**Sources:** [android_unpinner/__main__.py:170-240](), [android_unpinner/__main__.py:327-416](), [android_unpinner/vendor/__init__.py:5-13]()

---

# Page: Certificate Unpinning Scripts

# Certificate Unpinning Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/scripts/httptoolkit-unpinner.js](android_unpinner/scripts/httptoolkit-unpinner.js)
- [android_unpinner/vendor/frida/gadget-config-listen.json](android_unpinner/vendor/frida/gadget-config-listen.json)
- [android_unpinner/vendor/frida/gadget-config-script-directory.json](android_unpinner/vendor/frida/gadget-config-script-directory.json)

</details>



This page documents the JavaScript Frida scripts that perform runtime SSL/TLS certificate pinning bypass. These scripts execute within the target Android application's process and hook various certificate validation libraries to disable pinning restrictions while preserving normal TLS security.

For information about how these scripts are deployed to the device, see [Frida Gadget Deployment](#4.3). For details on the gadget configuration files that control script loading, see [Configuration Files](#10.2).

## Purpose and Scope

The certificate unpinning scripts are JavaScript modules executed by the Frida gadget embedded in the target application. The primary script, `httptoolkit-unpinner.js`, targets specific methods in common Android TLS libraries and replaces their implementations to bypass certificate pinning while maintaining trust only for a specific proxy certificate.

The scripts do not disable TLS completely—they implement selective trust that:
1. Accepts certificates signed by a specific trusted CA (the proxy certificate)
2. Falls back to standard validation for other certificates
3. Preserves hostname verification where appropriate

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:1-27]()

## Script Architecture

### High-Level Design

The `httptoolkit-unpinner.js` script follows a declarative architecture with three main components:

```mermaid
graph TB
    subgraph "Utility Functions"
        BTM["buildX509CertificateFromBytes()"]
        GTMF["getCustomTrustManagerFactory()"]
        GX509["getCustomX509TrustManager()"]
    end
    
    subgraph "Hook Definitions"
        PF["PINNING_FIXES object<br/>86 entries across 20+ libraries"]
    end
    
    subgraph "Application Logic"
        GJC["getJavaClassIfExists(clsName)"]
        JP["Java.perform() main loop"]
        APPLY["Patch application loop"]
    end
    
    subgraph "Replacement Functions"
        NOOP["NO_OP"]
        RETTRUE["RETURN_TRUE"]
        COTMO["CHECK_OUR_TRUST_MANAGER_ONLY"]
    end
    
    BTM --> GTMF
    GTMF --> GX509
    GX509 --> COTMO
    PF --> APPLY
    GJC --> APPLY
    JP --> APPLY
    NOOP --> PF
    RETTRUE --> PF
    COTMO --> PF
```

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:31-562]()

### Core Components

| Component | Lines | Purpose |
|-----------|-------|---------|
| `buildX509CertificateFromBytes()` | 31-36 | Constructs Java X509Certificate from byte array |
| `getCustomTrustManagerFactory()` | 38-60 | Builds TrustManagerFactory trusting only proxy cert |
| `getCustomX509TrustManager()` | 62-74 | Extracts X509TrustManager from custom factory |
| `PINNING_FIXES` | 86-455 | Declarative mapping of class→methods→replacements |
| `getJavaClassIfExists()` | 457-463 | Safe class loader with error handling |
| `Java.perform()` | 465-562 | Main execution context and patch application |

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:31-562]()

## Custom Trust Manager Implementation

The script creates a custom trust manager that trusts only the proxy's certificate, defined by the `CERT_PEM` constant (injected at runtime):

```mermaid
flowchart TD
    CERT["CERT_PEM constant<br/>(proxy certificate)"]
    BYTES["certBytes<br/>String.getBytes()"]
    X509["trustedCACert<br/>X509Certificate"]
    KS["keyStore<br/>KeyStore instance"]
    TMF["customTrustManagerFactory<br/>TrustManagerFactory"]
    TM["x509TrustManager<br/>X509TrustManager"]
    
    CERT -->|"java.lang.String.$new()"| BYTES
    BYTES -->|"buildX509CertificateFromBytes()"| X509
    X509 -->|"setCertificateEntry('ca', cert)"| KS
    KS -->|"init(keyStore)"| TMF
    TMF -->|"getTrustManagers() + cast"| TM
    
    TM -.->|"Used by"| HOOKS["Hook replacements:<br/>checkServerTrusted(),<br/>verify(), etc."]
```

The `getCustomTrustManagerFactory()` function [android_unpinner/scripts/httptoolkit-unpinner.js:38-60]() performs the following steps:

1. **Line 43**: Converts `CERT_PEM` string to byte array using `java.lang.String.$new(CERT_PEM).getBytes()`
2. **Line 44**: Creates `X509Certificate` from bytes via `buildX509CertificateFromBytes()`
3. **Lines 48-51**: Creates empty `KeyStore` and adds the trusted cert with alias "ca"
4. **Lines 53-57**: Initializes `TrustManagerFactory` with the custom keystore
5. **Line 59**: Returns the factory for use in hooks

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:38-74]()

## Hook Replacement Strategies

The script defines three standard replacement functions used across multiple hooks:

### Replacement Function Types

```mermaid
graph LR
    subgraph "Standard Replacements"
        NO["NO_OP<br/>() => {}"]
        RT["RETURN_TRUE<br/>() => true"]
        CTM["CHECK_OUR_TRUST_MANAGER_ONLY<br/>Validates only against proxy cert"]
    end
    
    subgraph "Custom Replacements"
        ARG["Argument Replacement<br/>Swaps parameters"]
        WRAP["Wrapper Functions<br/>Conditional logic + fallback"]
    end
    
    subgraph "Usage Examples"
        NOUSE["setHostnameVerifier<br/>setSSLSocketFactory"]
        RTUSE["isChainValid<br/>verify methods"]
        CTMUSE["checkServerTrusted<br/>in pinning libraries"]
        ARGUSE["SSLContext.init<br/>Address.$init"]
        WRAPUSE["OkHostnameVerifier.verify"]
    end
    
    NO -.-> NOUSE
    RT -.-> RTUSE
    CTM -.-> CTMUSE
    ARG -.-> ARGUSE
    WRAP -.-> WRAPUSE
```

| Strategy | Definition | Use Case |
|----------|------------|----------|
| `NO_OP` | Empty function `() => {}` | Methods that should be silenced (e.g., `setHostnameVerifier`) |
| `RETURN_TRUE` | Returns `true` | Validation methods that expect boolean success |
| `CHECK_OUR_TRUST_MANAGER_ONLY` | Returns function calling `getCustomX509TrustManager().checkServerTrusted()` | Trust manager methods requiring actual validation |
| Argument Replacement | Wraps original, modifies arguments before calling | Constructors accepting pinning/verification parameters |
| Conditional Wrapper | Checks condition, applies custom logic, may fallback | Complex cases like hostname verification |

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:77-84]()

## Targeted Libraries and Methods

The `PINNING_FIXES` object maps 20+ Java classes to their methods and replacement strategies:

### Library Coverage

```mermaid
graph TB
    subgraph "Standard Android APIs"
        HTTPS["javax.net.ssl.HttpsURLConnection<br/>3 methods"]
        SSL["javax.net.ssl.SSLContext<br/>init() overload"]
        NSC["android.security.net.config.NetworkSecurityConfig<br/>$init constructor"]
        CONS["com.android.org.conscrypt.CertPinManager<br/>2 methods"]
        TM["com.android.org.conscrypt.TrustManagerImpl<br/>checkTrustedRecursive()"]
    end
    
    subgraph "OkHttp Variants"
        AOK["com.android.okhttp<br/>(vendored in Android)"]
        OKHOST["com.android.okhttp.internal.tls.OkHostnameVerifier"]
        OKADDR["com.android.okhttp.Address<br/>2 constructor overloads"]
        OK3["okhttp3.CertificatePinner<br/>4 check() variants"]
        SQOK["com.squareup.okhttp.CertificatePinner<br/>2 check() variants"]
    end
    
    subgraph "Third-Party Libraries"
        TK["Trustkit<br/>com.datatheorem.android.trustkit"]
        APP["Appcelerator<br/>appcelerator.https"]
        PG["PhoneGap sslCertificateChecker<br/>nl.xservices.plugins"]
        WL["IBM WorkLight<br/>3 classes"]
        CWAC["CWAC-Netsecurity<br/>com.commonsware.cwac"]
        NETTY["Netty<br/>io.netty.handler.ssl.util"]
        CORD["Cordova Advanced HTTP<br/>com.silkimen.cordovahttp"]
        APM["Appmattus Cert Transparency<br/>3 classes"]
    end
```

### Method Hook Structure

Each entry in `PINNING_FIXES` follows this structure:

```javascript
'className': [
    {
        methodName: 'methodName',           // Required
        overload: ['arg.type', ...],        // Optional: specific signature
        replacement: (targetMethod) => {},  // Required: new implementation
        getMethod: (cls) => cls.method      // Optional: custom method getter
    }
]
```

**Example from HttpsURLConnection** [android_unpinner/scripts/httptoolkit-unpinner.js:89-102]():
```javascript
'javax.net.ssl.HttpsURLConnection': [
    { methodName: 'setDefaultHostnameVerifier', replacement: () => NO_OP },
    { methodName: 'setSSLSocketFactory', replacement: () => NO_OP },
    { methodName: 'setHostnameVerifier', replacement: () => NO_OP }
]
```

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:86-455]()

### Critical Pinning Bypass Targets

| Library | Class | Method | Strategy | Lines |
|---------|-------|--------|----------|-------|
| Native SSL | `javax.net.ssl.SSLContext` | `init()` | Replace trust managers with custom | 106-123 |
| Conscrypt | `com.android.org.conscrypt.CertPinManager` | `isChainValid()`, `checkChainPinning()` | Return true / NO_OP | 127-136 |
| Network Config | `android.security.net.config.NetworkSecurityConfig` | `$init()` | Replace pins with `EMPTY_PINSET` | 140-154 |
| OkHttp v3 | `okhttp3.CertificatePinner` | `check()` variants | NO_OP all overloads | 263-283 |
| Trustkit | `com.datatheorem.android.trustkit.pinning.PinningTrustManager` | `checkServerTrusted()` | Use custom trust manager | 302-307 |

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:86-455]()

## Advanced Hook Examples

### SSLContext Trust Manager Replacement

The `SSLContext.init()` hook [android_unpinner/scripts/httptoolkit-unpinner.js:106-123]() demonstrates argument replacement:

```mermaid
flowchart LR
    APP["App calls<br/>SSLContext.init(km, tm[], sr)"]
    HOOK["Hook intercepts"]
    CUSTOM["getCustomTrustManagerFactory()<br/>.getTrustManagers()"]
    CALL["Original init() called with:<br/>(km, customTM[], sr)"]
    RESULT["SSLContext now uses<br/>proxy-only trust"]
    
    APP --> HOOK
    HOOK --> CUSTOM
    CUSTOM --> CALL
    CALL --> RESULT
```

The replacement function captures the original method, then returns a wrapper that substitutes the second argument (trust managers) before invoking the original.

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:106-123]()

### OkHostnameVerifier Conditional Bypass

The `OkHostnameVerifier.verify()` hook [android_unpinner/scripts/httptoolkit-unpinner.js:158-190]() implements selective trust:

```mermaid
flowchart TD
    VERIFY["verify(hostname, sslSession) called"]
    GET["getPeerCertificates()"]
    CHECK["trustManager.checkServerTrusted(certs, 'RSA')"]
    SUCCESS{"Validation<br/>passes?"}
    OURS["return true<br/>(cert from proxy CA)"]
    CATCH["catch exception"]
    FALLBACK["targetMethod.call(this, ...arguments)<br/>(standard validation)"]
    
    VERIFY --> GET
    GET --> CHECK
    CHECK --> SUCCESS
    SUCCESS -->|"Yes"| OURS
    SUCCESS -->|"Throws"| CATCH
    CATCH --> FALLBACK
```

This approach:
1. **Line 171**: Gets peer certificates from SSL session
2. **Line 178**: Validates against custom trust manager (proxy CA only)
3. **Line 181**: Returns `true` if cert is from proxy (skipping hostname checks)
4. **Line 182**: Catches validation failures
5. **Line 186**: Falls back to original verification for non-proxy certs

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:158-190]()

### NetworkSecurityConfig Pin Removal

The `NetworkSecurityConfig.$init()` hook [android_unpinner/scripts/httptoolkit-unpinner.js:140-154]() modifies constructor arguments:

```javascript
replacement: (targetMethod) => {
    const PinSet = Java.use('android.security.net.config.PinSet');
    const EMPTY_PINSET = PinSet.EMPTY_PINSET.value;
    return function () {
        arguments[2] = EMPTY_PINSET;  // Replace 'pins' argument
        targetMethod.call(this, ...arguments);
    }
}
```

This replaces the third constructor argument (the `PinSet`) with an empty set, effectively disabling any declared certificate pins.

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:140-154]()

## Patch Application Process

The script applies patches during Frida's initialization within `Java.perform()`:

```mermaid
flowchart TD
    START["Java.perform() begins"]
    KEYS["Object.keys(PINNING_FIXES)<br/>Get all target class names"]
    LOOP["forEach(targetClassName)"]
    LOAD["getJavaClassIfExists(targetClassName)"]
    EXISTS{"Class<br/>exists?"}
    SKIP["Skip (class not present in app)"]
    PATCHES["Get patches array for class"]
    PLOOP["forEach(patch)"]
    RESOLVE["Resolve method + overload"]
    FOUND{"Method<br/>found?"}
    SKIP2["Skip method"]
    IMPLS["Get all implementations<br/>(may be multiple overloads)"]
    ILOOP["forEach(targetMethod)"]
    WRAP["Build replacement wrapper"]
    ASSIGN["targetMethod.implementation = wrapper"]
    DEBUG{"DEBUG_MODE?"}
    LOG["Wrap with console.log()"]
    DONE["Certificate unpinning completed"]
    
    START --> KEYS
    KEYS --> LOOP
    LOOP --> LOAD
    LOAD --> EXISTS
    EXISTS -->|"No"| SKIP
    EXISTS -->|"Yes"| PATCHES
    SKIP --> LOOP
    PATCHES --> PLOOP
    PLOOP --> RESOLVE
    RESOLVE --> FOUND
    FOUND -->|"No"| SKIP2
    FOUND -->|"Yes"| IMPLS
    SKIP2 --> PLOOP
    IMPLS --> ILOOP
    ILOOP --> WRAP
    WRAP --> DEBUG
    DEBUG -->|"Yes"| LOG
    DEBUG -->|"No"| ASSIGN
    LOG --> ASSIGN
    ASSIGN --> ILOOP
    ILOOP --> PLOOP
    PLOOP --> LOOP
    LOOP --> DONE
```

**Key implementation details:**

1. **Lines 470-477**: Iterate through all class names in `PINNING_FIXES`, safely load each class with `getJavaClassIfExists()`
2. **Lines 483-518**: For each patch in the class's array, resolve the method using `overload` specification (`'*'` for all, array for specific, undefined for any)
3. **Lines 524-527**: Skip methods not found (version-specific signatures)
4. **Lines 529-554**: For each method implementation, apply the replacement:
   - Call `replacement(targetMethod)` to build new implementation
   - Optionally wrap with debug logging
   - Assign to `targetMethod.implementation`

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:465-562]()

## Script Loading Mechanism

Scripts are loaded via Frida gadget configurations. The gadget supports two modes:

### Configuration Files

**Listen Mode** [android_unpinner/vendor/frida/gadget-config-listen.json:1-5]():
```json
{
  "interaction": {
    "type": "listen"
  }
}
```
Opens a network port for Frida client connection. Scripts loaded via external Frida client.

**Script Directory Mode** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7]():
```json
{
  "interaction": {
    "type": "script-directory",
    "path": "/data/local/tmp/android-unpinner",
    "on_change": "reload"
  }
}
```
Automatically loads all `.js` files from `/data/local/tmp/android-unpinner/`. The `on_change: reload` watches for file modifications and reloads scripts.

### Loading Flow

```mermaid
sequenceDiagram
    participant App as "Target App Process"
    participant Gadget as "libgadget.so"
    participant Config as "libgadget.config.so"
    participant Scripts as "/data/local/tmp/android-unpinner/"
    
    App->>Gadget: System.load("libgadget.so")
    Gadget->>Config: Read configuration
    Config-->>Gadget: {"interaction": {"type": "script-directory"}}
    Gadget->>Scripts: Scan directory
    Scripts-->>Gadget: httptoolkit-unpinner.js, hide-debugger.js
    Gadget->>Gadget: Load each .js file
    Gadget->>Gadget: Execute Java.perform() blocks
    Gadget->>App: Hooks active, unpinning enabled
```

The script directory mode is used by the `all` command workflow, where:
1. Gadget config is embedded as `libgadget.config.so` in app's lib directory
2. Scripts pushed to `/data/local/tmp/android-unpinner/` via ADB
3. App started, gadget auto-loads and executes scripts
4. File watching allows live updates without app restart

**Sources:** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7](), [android_unpinner/vendor/frida/gadget-config-listen.json:1-5]()

## Debug Mode

The script includes comprehensive debug logging controlled by `DEBUG_MODE` constant [android_unpinner/scripts/httptoolkit-unpinner.js:29]():

When `DEBUG_MODE = true`:

| Event | Output Format | Purpose |
|-------|---------------|---------|
| Class match | `[+] className methodName(args)` | Confirms hook applied |
| Class miss | `[ ] className *` | Class not present in app |
| Method miss | `[ ] className methodName(args)` | Method/overload not found |
| Hook invocation | ` => className methodName(args)` | Logs each time hooked method called |
| Error | `[!] ERROR: ... failed: {error}` | Hook application failure |
| Warning | `[!] Matched class ... but could not patch any methods` | Class found but no methods patched |

Debug output example:
```
=== Disabling all recognized unpinning libraries ===
[+] javax.net.ssl.HttpsURLConnection setDefaultHostnameVerifier
[+] javax.net.ssl.HttpsURLConnection setSSLSocketFactory
[+] okhttp3.CertificatePinner check(String, List)
[ ] com.datatheorem.android.trustkit.pinning.PinningTrustManager *
 => okhttp3.CertificatePinner check(String, List)
== Certificate unpinning completed ==
```

The debug logging is implemented at lines 536-541, wrapping the replacement implementation with a console.log call that fires on each invocation.

**Sources:** [android_unpinner/scripts/httptoolkit-unpinner.js:29](), [android_unpinner/scripts/httptoolkit-unpinner.js:536-541](), [android_unpinner/scripts/httptoolkit-unpinner.js:466](), [android_unpinner/scripts/httptoolkit-unpinner.js:561]()

---

# Page: APK Modification Details

# APK Modification Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/frida_tools/apk.py](android_unpinner/vendor/frida_tools/apk.py)

</details>



This document describes the APK modification pipeline used by android-unpinner to prepare Android applications for certificate unpinning. The modification process transforms standard APK files into debuggable versions that can accept Frida gadget injection via JDWP protocol.

For details on the binary XML manipulation used to make APKs debuggable, see [Making APKs Debuggable](#5.1). For information about the Android build tools that process the modified APK, see [Build Tools Integration](#5.2). For the overall system architecture, see [Architecture](#3).

## Purpose of APK Modification

Android applications must be marked as debuggable to accept JDWP connections, which android-unpinner uses for runtime instrumentation. The APK modification pipeline:

1. Injects the `android:debuggable="true"` attribute into the application manifest
2. Repackages the APK with proper alignment
3. Signs the modified APK with a debug certificate

This process does **not** modify application DEX code or resources. Only the AndroidManifest.xml file is changed to enable debugging capabilities.

**Sources:** [android_unpinner/__main__.py:30-50]()

## APK Modification Workflow

The following diagram shows the complete workflow from input APK to signed, debuggable output:

```mermaid
flowchart TD
    INPUT["Input APK/XAPK"]
    CHECK_XAPK{"XAPK format?"}
    EXTRACT["find_apks_in_xapk()<br/>Extract split APKs"]
    PROCESS["process_xapks()<br/>Convert to APK list"]
    
    CHECK_PATCHED{"Already patched?<br/>*.unpinned.apk"}
    SKIP["Skip patching<br/>Log warning"]
    
    PATCH["patch_apk_file()<br/>Main modification"]
    
    MAKE_DEBUG["frida_tools.apk.make_debuggable()<br/>Modify AndroidManifest.xml"]
    ZIPALIGN["build_tools.zipalign()<br/>Optimize APK structure"]
    SIGN["build_tools.sign()<br/>Sign with android-unpinner.jks"]
    
    OUTPUT["Output: *.unpinned.apk"]
    
    INPUT --> CHECK_XAPK
    CHECK_XAPK -->|Yes| EXTRACT
    CHECK_XAPK -->|No| PROCESS
    EXTRACT --> PROCESS
    
    PROCESS --> CHECK_PATCHED
    CHECK_PATCHED -->|Yes| SKIP
    CHECK_PATCHED -->|No| PATCH
    
    PATCH --> MAKE_DEBUG
    MAKE_DEBUG --> ZIPALIGN
    ZIPALIGN --> SIGN
    SIGN --> OUTPUT
```

**Sources:** [android_unpinner/__main__.py:30-72](), [android_unpinner/vendor/frida_tools/apk.py:12-61]()

## Core Modification Functions

### patch_apk_file()

The `patch_apk_file()` function orchestrates the complete modification workflow for a single APK:

| Step | Function Called | Purpose |
|------|----------------|---------|
| 1 | `frida_tools.apk.make_debuggable()` | Inject debuggable attribute into binary XML manifest |
| 2 | `build_tools.zipalign()` | Align uncompressed data on 4-byte boundaries for memory mapping |
| 3 | `build_tools.sign()` | Sign APK with bundled debug keystore |

The function includes safety checks to prevent accidental overwrites and provides user confirmation prompts unless `--force` flag is used.

**Sources:** [android_unpinner/__main__.py:30-50]()

### patch_apk_files()

The `patch_apk_files()` function handles batch processing of multiple APK files:

```mermaid
flowchart LR
    INPUT["List of APK paths"]
    ITER["Iterate each APK"]
    CHECK{"Filename contains<br/>.unpinned?"}
    WARN["Log warning<br/>Skip APK"]
    EXISTS{"Output file<br/>exists?"}
    REUSE["Reuse existing<br/>Add to result"]
    PATCH["Call patch_apk_file()<br/>Create new"]
    OUTPUT["Return patched paths"]
    
    INPUT --> ITER
    ITER --> CHECK
    CHECK -->|Yes| WARN
    CHECK -->|No| EXISTS
    EXISTS -->|Yes| REUSE
    EXISTS -->|No| PATCH
    WARN --> OUTPUT
    REUSE --> OUTPUT
    PATCH --> OUTPUT
```

This function generates output filenames by inserting `.unpinned` before the file extension (e.g., `app.apk` → `app.unpinned.apk`).

**Sources:** [android_unpinner/__main__.py:53-72]()

## XAPK File Support

XAPK files are ZIP archives containing split APKs used by some app stores. The system automatically detects and extracts these files:

### XAPK Extraction Process

```mermaid
flowchart TD
    INPUT["Input file"]
    CHECK_EXT{"Extension == .xapk?"}
    
    EXTRACT_DIR["Create extraction directory<br/>{filename}_extracted/"]
    UNZIP["zipfile.ZipFile.extractall()"]
    WALK["os.walk() through directory"]
    FIND["Collect all .apk files"]
    
    RETURN_APKS["Return APK paths"]
    RETURN_NONE["Return None<br/>Process as regular APK"]
    
    INPUT --> CHECK_EXT
    CHECK_EXT -->|Yes| EXTRACT_DIR
    CHECK_EXT -->|No| RETURN_NONE
    
    EXTRACT_DIR --> UNZIP
    UNZIP --> WALK
    WALK --> FIND
    FIND --> RETURN_APKS
```

**Implementation Details:**

- **Function:** `find_apks_in_xapk()` [android_unpinner/__main__.py:107-153]()
- **Extraction Location:** `{xapk_name}_extracted/` in same directory as XAPK file
- **Recursive Search:** Uses `os.walk()` to find APKs in nested directories
- **Error Handling:** Validates ZIP file integrity and logs extraction errors

### XAPK Processing Integration

The `process_xapks()` function preprocesses input file lists before patching:

```python
# Pseudo-code representation of process_xapks logic
for each input_file:
    if find_apks_in_xapk(input_file) returns APK list:
        add all extracted APKs to result
    else:
        add input_file as-is to result
```

This allows users to mix XAPK and APK files in a single command invocation.

**Sources:** [android_unpinner/__main__.py:107-167]()

## Binary XML Modification

The core of the APK modification process involves manipulating Android's binary XML format to inject the `android:debuggable="true"` attribute. This is handled by the vendored `frida_tools.apk` module.

### Binary XML Structure

The `make_debuggable()` function processes multiple chunk types in the binary manifest:

```mermaid
graph TB
    MANIFEST["BinaryXML<br/>AndroidManifest.xml"]
    
    POOL["StringPool Chunk<br/>ChunkType.STRING_POOL"]
    RESMAP["ResourceMap Chunk<br/>ChunkType.RESOURCE_MAP"]
    START["StartElement Chunk<br/>ChunkType.START_ELEMENT"]
    
    APPEND["StringPool.append_str()<br/>Add 'debuggable' string"]
    ADD_RES["ResourceMap.add_debuggable()<br/>Add resource 0x101000F"]
    INSERT["StartElement.insert_debuggable()<br/>Add attribute to <application>"]
    
    MANIFEST --> POOL
    MANIFEST --> RESMAP
    MANIFEST --> START
    
    POOL --> APPEND
    RESMAP --> ADD_RES
    START --> INSERT
    
    APPEND -.->|"Returns index"| INSERT
    ADD_RES -.->|"Provides resource map"| INSERT
```

The modification requires coordinated updates across three chunk types:

1. **StringPool:** Add "debuggable" string, get index
2. **ResourceMap:** Add Android resource reference `0x101000F` 
3. **StartElement:** Insert attribute into `<application>` tag

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61]()

## Output Files

### File Naming Convention

Modified APKs follow a consistent naming pattern:

| Input | Output |
|-------|--------|
| `app.apk` | `app.unpinned.apk` |
| `base.apk` | `base.unpinned.apk` |
| `split_config.arm64_v8a.apk` | `split_config.arm64_v8a.unpinned.apk` |

The `.unpinned` marker serves two purposes:
1. Prevents accidental reprocessing (checked by `patch_apk_files()`)
2. Clearly identifies modified APKs in the filesystem

### File Reuse

If an output file already exists, the system behavior depends on context:

- **Batch processing** (`patch_apk_files()`): Reuses existing file and logs warning
- **Single file processing** (`patch_apk_file()`): Prompts user for overwrite confirmation (unless `--force` flag is set)

**Sources:** [android_unpinner/__main__.py:30-72]()

## Integration with Device Deployment

The patched APK files are consumed by the installation and injection pipeline:

```mermaid
flowchart LR
    PATCH["patch_apk_files()<br/>Create *.unpinned.apk"]
    INSTALL["install_apk()<br/>ADB install"]
    COPY["copy_files()<br/>Push Frida resources"]
    START["start_app_on_device()<br/>JDWP injection"]
    
    PATCH --> INSTALL
    INSTALL --> COPY
    COPY --> START
    
    style PATCH fill:#f9f9f9
    style INSTALL fill:#f9f9f9
    style COPY fill:#f9f9f9
    style START fill:#f9f9f9
```

The `all_cmd()` CLI command [android_unpinner/__main__.py:327-356]() orchestrates this complete pipeline, executing all steps in sequence for a single-command unpinning workflow.

**Sources:** [android_unpinner/__main__.py:327-356]()

## Package Name Validation

When processing multiple APK files (e.g., split APKs from XAPK), the system validates that all files belong to the same package:

```python
# Validation logic in all_cmd()
package_names = {build_tools.package_name(apk) for apk in apk_files}
if len(package_names) > 1:
    raise RuntimeError("Detected multiple APKs with different package names")
```

This prevents accidental mixing of APKs from different applications, which would fail during installation.

**Sources:** [android_unpinner/__main__.py:344-350]()

## Command-Line Interface

The APK modification functionality is exposed through two primary CLI commands:

| Command | Function | Purpose |
|---------|----------|---------|
| `patch_apks` | `patch_apks()` [389-393]() | Standalone patching without device interaction |
| `all` | `all_cmd()` [338-356]() | Complete workflow: patch, install, inject |

Both commands support the `--force` flag to bypass safety prompts and automatically handle XAPK extraction.

**Sources:** [android_unpinner/__main__.py:327-393]()

---

# Page: Making APKs Debuggable

# Making APKs Debuggable

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/vendor/frida_tools/apk.py](android_unpinner/vendor/frida_tools/apk.py)

</details>



## Purpose and Scope

This page documents how android-unpinner modifies APK files to enable the `android:debuggable` attribute in their `AndroidManifest.xml`. This modification is a prerequisite for JDWP-based injection, which allows Frida gadget deployment on non-rooted devices. The process involves binary XML manipulation rather than text-based XML editing.

For information about what happens after this modification (zipalign and signing), see [Build Tools Integration](#5.2). For a deeper technical reference on the binary XML format itself, see [Binary XML Manipulation](#9.2). For the reason why debuggable mode is required, see [JDWP Injection System](#4.1).

## Why APKs Must Be Debuggable

Android applications can only be debugged via the Java Debug Wire Protocol (JDWP) if the `android:debuggable="true"` attribute is set in the `<application>` element of `AndroidManifest.xml`. When this attribute is enabled:

- The Android runtime opens a JDWP server socket for the application process
- Debuggers can connect and execute arbitrary code within the process context
- Native libraries can be loaded dynamically via `System.load()`

Android-unpinner exploits this mechanism to inject the Frida gadget library into target applications without requiring root access. However, most production APKs do not have the debuggable attribute set, requiring binary modification of the APK.

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61]()

## Binary AndroidManifest.xml Format

Android does not store `AndroidManifest.xml` as plain text XML within APK files. Instead, it uses a binary XML format (AXML) that offers:

- Smaller file size through string deduplication
- Faster parsing on device
- Resource ID references instead of string literals

The binary format is organized as a series of **chunks**, each with a header indicating its type and size. The key chunk types are:

| Chunk Type | Hex Value | Purpose |
|------------|-----------|---------|
| `XML` | `0x003` | Root container for the entire document |
| `STRING_POOL` | `0x001` | Stores all unique strings referenced in the document |
| `RESOURCE_MAP` | `0x180` | Maps string indices to Android resource IDs |
| `START_ELEMENT` | `0x102` | Represents an opening XML tag with attributes |
| `END_ELEMENT` | `0x103` | Represents a closing XML tag |

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:82-86]()

### Chunk Structure

```mermaid
graph TB
    XML["ChunkType.XML (0x003)<br/>Root Document Chunk"]
    XML --> POOL["ChunkType.STRING_POOL (0x001)<br/>Contains all strings"]
    XML --> RESMAP["ChunkType.RESOURCE_MAP (0x180)<br/>String index → Resource ID mapping"]
    XML --> ELEM1["ChunkType.START_ELEMENT (0x102)<br/>manifest tag"]
    ELEM1 --> ELEM2["ChunkType.START_ELEMENT (0x102)<br/>application tag"]
    ELEM2 --> ATTRS["Attributes:<br/>- namespace ref<br/>- name ref<br/>- resource ID<br/>- value"]
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:63-80]()

## The Modification Process

The `make_debuggable()` function performs a multi-step transformation of the binary XML:

```mermaid
flowchart TD
    START["make_debuggable(path, output_path)"]
    START --> OPEN["Open input APK as ZipFile"]
    OPEN --> ITERATE["Iterate through all files in APK"]
    ITERATE --> CHECK{"Is file<br/>AndroidManifest.xml?"}
    CHECK -->|No| COPY["Copy file unchanged to output"]
    CHECK -->|Yes| PARSE["Parse as BinaryXML"]
    PARSE --> POOL["Find STRING_POOL chunk<br/>Append 'debuggable' string<br/>Returns debuggable_index"]
    POOL --> RESMAP["Find RESOURCE_MAP chunk<br/>Add resource ID 0x101000F"]
    RESMAP --> FIND_APP["Find START_ELEMENT<br/>for 'application' tag"]
    FIND_APP --> INSERT["Insert debuggable attribute<br/>with value True"]
    INSERT --> UPDATE["Update all chunk sizes"]
    UPDATE --> WRITE["Write modified XML to output"]
    COPY --> ITERATE
    WRITE --> ITERATE
    ITERATE --> DONE["Output APK created"]
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61]()

## Implementation: Core Classes and Functions

### Entry Point: `make_debuggable()`

The `make_debuggable()` function at [android_unpinner/vendor/frida_tools/apk.py:12-61]() orchestrates the entire modification:

| Step | Line Range | Action |
|------|------------|--------|
| Open APKs | 13 | Opens input and output APKs as `ZipFile` objects |
| File iteration | 14-60 | Processes each file in the input APK |
| Manifest detection | 16 | Identifies `AndroidManifest.xml` by filename |
| Parse binary XML | 17 | Creates `BinaryXML` instance to parse chunks |
| Modify chunks | 19-40 | Updates STRING_POOL, RESOURCE_MAP, and START_ELEMENT chunks |
| Update sizes | 43-46 | Recalculates and updates chunk size headers |
| Write output | 47-52 | Writes modified manifest to output APK |

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61]()

### `BinaryXML` Class

The `BinaryXML` class at [android_unpinner/vendor/frida_tools/apk.py:63-80]() parses the chunk structure:

- Validates that the root chunk type is `ChunkType.XML`
- Iterates through the binary stream, creating `ChunkHeader` objects
- Stores all chunk headers in `self.chunk_headers` list

```mermaid
classDiagram
    class BinaryXML {
        +BufferedReader stream
        +List~ChunkHeader~ chunk_headers
        +__init__(stream)
        +parse()
    }
    class ChunkHeader {
        +int type
        +int header_size
        +int size
        +bytes chunk_data
        +__init__(stream, consume_data)
    }
    class StringPool {
        +ChunkHeader header
        +int string_count
        +int flags
        +int strings_offset
        +List~int~ offsets
        +get_string(index)
        +append_str(add)
    }
    class ResourceMap {
        +ChunkHeader header
        +add_debuggable(idx)
        +get_resource(index)
    }
    class StartElement {
        +ChunkHeader header
        +int name
        +int attribute_count
        +int namespace
        +insert_debuggable(name, resource_map)
    }
    
    BinaryXML --> ChunkHeader : contains multiple
    StringPool --> ChunkHeader : wraps
    ResourceMap --> ChunkHeader : wraps
    StartElement --> ChunkHeader : wraps
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:63-80](), [android_unpinner/vendor/frida_tools/apk.py:101-112]()

### `StringPool` Class: Adding the "debuggable" String

The `StringPool` class at [android_unpinner/vendor/frida_tools/apk.py:196-310]() manages the string pool chunk:

**Key operations:**
- `get_string(index)` [218-250](): Retrieves a string at the given index, handling both UTF-8 and UTF-16 encodings
- `append_str(add)` [252-309](): Adds a new string to the pool and returns its index

The `append_str()` method performs these steps:
1. Allocates 4 bytes for a new offset entry
2. Encodes the string as UTF-8 or UTF-16 based on pool flags
3. Pads the string data to 4-byte alignment
4. Inserts the offset at the end of the existing offsets array
5. Updates the `string_count` field in the chunk header
6. Updates the `strings_offset` field to account for the new offset entry

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:196-310]()

### `ResourceMap` Class: Adding the Debuggable Resource

The `ResourceMap` class at [android_unpinner/vendor/frida_tools/apk.py:174-194]() maps string indices to Android resource IDs:

The `add_debuggable()` method at [180-189]() adds the debuggable resource:
- Extends the resource map to include index `debuggable_index`
- Inserts the resource ID `0x101000F` (the Android system resource ID for `android:debuggable`)
- Updates the chunk size header

```mermaid
graph LR
    STR["String Index<br/>debuggable_index"]
    RES["Resource ID<br/>0x101000F"]
    STR -->|"ResourceMap.add_debuggable()"| RES
    RES -->|"Used in attribute"| ATTR["Attribute in<br/>application tag"]
```

The constant `DEBUGGING_RESOURCE = 0x101000F` at [175]() is the Android framework's resource ID for the debuggable attribute.

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:174-194]()

### `StartElement` Class: Inserting the Attribute

The `StartElement` class at [android_unpinner/vendor/frida_tools/apk.py:114-172]() represents an opening XML tag:

**Structure (FORMAT = "<HHIIIIIIHHHH"):**
| Field | Type | Purpose |
|-------|------|---------|
| type | uint16 | Must be `ChunkType.START_ELEMENT` |
| header_size | uint16 | Size of the element header |
| size | uint32 | Total size including attributes |
| line_number | uint32 | Source line number |
| comment | uint32 | Comment string index |
| namespace | uint32 | Namespace string index |
| name | uint32 | Element name string index |
| attribute_start | uint16 | Offset to attributes |
| attribute_size | uint16 | Size of each attribute |
| attribute_count | uint16 | Number of attributes |
| id_index | uint16 | Index of id attribute |
| class_index | uint16 | Index of class attribute |
| style_index | uint16 | Index of style attribute |

The `insert_debuggable()` method at [138-171]() inserts the debuggable attribute:

1. Creates an attribute structure with 7 fields (ATTRIBUTE_FORMAT = "<IIiHBBi"):
   - Namespace reference (from previous attribute)
   - Name reference (`debuggable_index`)
   - Raw value (-1, meaning not a string)
   - Resource size (8 bytes)
   - Reserved (0)
   - Resource type (`ResourceType.BOOL`)
   - Resource data (-1, representing boolean `true`)

2. Finds the correct insertion position (attributes must be sorted by resource ID)

3. Inserts the attribute bytes into the chunk data

4. Increments `attribute_count` and updates chunk sizes

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:114-172]()

## Attribute Injection Process

The following diagram shows the data flow through the three major chunk modifications:

```mermaid
graph TB
    subgraph "Phase 1: String Pool"
        SP1["STRING_POOL chunk"]
        SP1 --> SP2["StringPool.append_str('debuggable')"]
        SP2 --> SP3["Returns: debuggable_index"]
    end
    
    subgraph "Phase 2: Resource Map"
        RM1["RESOURCE_MAP chunk"]
        SP3 --> RM1
        RM1 --> RM2["ResourceMap.add_debuggable(debuggable_index)"]
        RM2 --> RM3["Maps debuggable_index → 0x101000F"]
    end
    
    subgraph "Phase 3: Start Element"
        SE1["START_ELEMENT chunk<br/>name='application'"]
        RM3 --> SE1
        SP3 --> SE1
        SE1 --> SE2["StartElement.insert_debuggable(debuggable_index, resource_map)"]
        SE2 --> SE3["Creates attribute:<br/>namespace, name=debuggable_index,<br/>type=BOOL, value=True"]
        SE3 --> SE4["Inserts attribute at correct position<br/>based on resource ID sort order"]
        SE4 --> SE5["Increments attribute_count"]
    end
    
    SE5 --> FINAL["Modified AndroidManifest.xml<br/>with android:debuggable='true'"]
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:23-40]()

## Signature Preservation

The code at [53-58]() handles v1 signature files (`META-INF/MANIFEST.MF`):

```
elif info.filename.upper() == "META-INF/MANIFEST.MF":
    # Historically frida-apk deleted META-INF/ entirely, but that breaks some apps.
    # It turns out that v1 signatures (META-INF/MANIFEST.MF) are not validated at all on
    # modern Android versions, so we can keep them in for now.
    # If this doesn't work for you, try to comment out the following line.
    oz.writestr(info.filename, f.read(), info.compress_type)
```

Modern Android versions (7.0+) prioritize v2/v3/v4 signatures over v1. Since v1 signatures are not validated, keeping the v1 signature files prevents compatibility issues with apps that expect these files to exist, while the APK will be re-signed with a new v2 signature by `apksigner` (see [Build Tools Integration](#5.2)).

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:53-58]()

## Code Entity Reference

The following table maps high-level concepts to specific code entities:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Entry point | `make_debuggable()` function | [android_unpinner/vendor/frida_tools/apk.py:12]() |
| Binary XML parser | `BinaryXML` class | [android_unpinner/vendor/frida_tools/apk.py:63]() |
| Chunk container | `ChunkHeader` class | [android_unpinner/vendor/frida_tools/apk.py:101]() |
| String management | `StringPool` class | [android_unpinner/vendor/frida_tools/apk.py:196]() |
| Resource ID mapping | `ResourceMap` class | [android_unpinner/vendor/frida_tools/apk.py:174]() |
| XML element | `StartElement` class | [android_unpinner/vendor/frida_tools/apk.py:114]() |
| Chunk types | `ChunkType` enum | [android_unpinner/vendor/frida_tools/apk.py:82]() |
| Resource types | `ResourceType` enum | [android_unpinner/vendor/frida_tools/apk.py:89]() |
| Debuggable resource ID | `DEBUGGING_RESOURCE` constant | [android_unpinner/vendor/frida_tools/apk.py:175]() |

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:1-310]()

## Size Update Propagation

After all chunk modifications are complete, the code at [43-50]() updates all size fields:

1. Calculate total size by summing all modified chunk sizes
2. Update the root XML chunk header with new total size
3. Reconstruct the complete binary XML by concatenating all chunk data

```mermaid
graph LR
    C1["STRING_POOL<br/>size += len('debuggable')"]
    C2["RESOURCE_MAP<br/>size += 4 bytes"]
    C3["START_ELEMENT<br/>size += 20 bytes"]
    C4["XML root chunk<br/>size = sum of all chunks"]
    
    C1 --> C4
    C2 --> C4
    C3 --> C4
    C4 --> OUT["Write to output APK"]
```

Each chunk class is responsible for updating its own `header.size` field when modifications are made. The final step updates the root XML chunk to reflect the total document size.

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:43-50]()

## Integration with APK Processing Pipeline

The `make_debuggable()` function is called as part of the larger APK modification workflow:

```mermaid
graph LR
    IN["Input APK"]
    IN --> MD["make_debuggable()<br/>frida_tools/apk.py"]
    MD --> OUT["*.unpinned.apk"]
    OUT --> ZA["zipalign"]
    ZA --> SIGN["apksigner"]
    SIGN --> FINAL["Signed APK"]
```

The output APK from `make_debuggable()` is not immediately installable because:
- The modification invalidates existing signatures
- The APK may not be optimized for runtime performance

These issues are addressed by subsequent build tools (documented in [Build Tools Integration](#5.2)).

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61]()

---

# Page: Build Tools Integration

# Build Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [android_unpinner/__init__.py](android_unpinner/__init__.py)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/build_tools/NOTICE.txt](android_unpinner/vendor/build_tools/NOTICE.txt)
- [android_unpinner/vendor/build_tools/__init__.py](android_unpinner/vendor/build_tools/__init__.py)

</details>



## Purpose and Scope

This page documents how android-unpinner integrates Android SDK build tools (zipalign, apksigner, aapt2) to process APK files during the modification workflow. These tools handle APK optimization, signing, and metadata extraction operations that are required after making an APK debuggable. For information about the APK modification process that precedes build tool usage, see [Making APKs Debuggable](#5.1).

The build tools integration provides platform-specific binary selection, wrapper functions for tool invocation, and cryptographic signing capabilities using a bundled keystore.

## Build Tools Overview

The system bundles three Android SDK build tools across all supported host platforms:

| Tool | Purpose | Invoked By |
|------|---------|-----------|
| `aapt2` | Extract package name from APK manifest | [build_tools.package_name:53-59]() |
| `zipalign` | Optimize APK file alignment for efficient memory mapping | [build_tools.zipalign:22-31]() |
| `apksigner` | Cryptographically sign APK with debug keystore | [build_tools.sign:34-49]() |

These tools execute as subprocesses and operate on APK files via command-line interfaces.

Sources: [android_unpinner/vendor/build_tools/__init__.py:1-60]()

## Platform Detection and Binary Selection

The module selects platform-specific binaries at import time based on `sys.platform`:

```mermaid
flowchart TD
    Import["Module Import<br/>build_tools/__init__.py"] --> Platform{"sys.platform?"}
    
    Platform -->|"darwin"| Darwin["Set Darwin Binaries<br/>darwin/aapt2<br/>darwin/apksigner<br/>darwin/zipalign"]
    Platform -->|"linux"| Linux["Set Linux Binaries<br/>linux/aapt2<br/>linux/apksigner<br/>linux/zipalign"]
    Platform -->|"win32"| Windows["Set Windows Binaries<br/>win32/aapt2.exe<br/>win32/apksigner.bat<br/>win32/zipalign.exe"]
    
    Darwin --> Ready["Binary Paths Ready<br/>aapt2_binary<br/>apksigner_binary<br/>zipalign_binary"]
    Linux --> Ready
    Windows --> Ready
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:8-19]()

The binary selection logic:

- **Darwin (macOS)**: Executables without extension ([build_tools/__init__.py:12-15]())
- **Linux**: Executables without extension ([build_tools/__init__.py:17-19]())  
- **Windows**: `.exe` executables and `.bat` wrapper scripts ([build_tools/__init__.py:8-11]())

Platform-specific binaries are bundled in the vendor directory structure:

```
vendor/build_tools/
├── __init__.py
├── darwin/
│   ├── aapt2
│   ├── apksigner
│   └── zipalign
├── linux/
│   ├── aapt2
│   ├── apksigner
│   └── zipalign
├── win32/
│   ├── aapt2.exe
│   ├── apksigner.bat
│   └── zipalign.exe
└── android-unpinner.jks
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:6-19]()

## Build Tool Operations

### Zipalign Operation

The `zipalign()` function optimizes APK byte alignment for memory-mapped I/O performance:

```mermaid
flowchart LR
    Input["Input APK<br/>app.unpinned.apk"] --> Zipalign["zipalign -p 4<br/>Align to 4-byte boundaries"]
    Zipalign --> Temp["Temporary File<br/>app.unpinned.aligned.apk"]
    Temp --> Replace["Replace Original<br/>unlink() + rename()"]
    Replace --> Output["Output APK<br/>app.unpinned.apk"]
```

Implementation details:
- Alignment boundary: 4 bytes (`-p 4` flag) ([build_tools/__init__.py:24-28]())
- Creates temporary `.aligned.apk` file ([build_tools/__init__.py:23]())
- Atomically replaces original via unlink + rename ([build_tools/__init__.py:30-31]())

The zipalign process ensures all uncompressed data starts at 4-byte boundaries, allowing Android to memory-map the APK directly without decompression.

Sources: [android_unpinner/vendor/build_tools/__init__.py:22-31]()

### Signing Operation

The `sign()` function applies cryptographic signatures using the bundled debug keystore:

```mermaid
flowchart TD
    Input["APK to Sign"] --> ApkSigner["apksigner sign<br/>--v4-signing-enabled false"]
    
    Keystore["android-unpinner.jks<br/>Bundled Keystore"] --> ApkSigner
    Password["Password:<br/>correcthorsebatterystaple"] --> ApkSigner
    Alias["Key Alias:<br/>android-unpinner"] --> ApkSigner
    
    ApkSigner --> Signed["Signed APK<br/>In-place modification"]
```

Signing parameters:
- **Keystore**: `android-unpinner.jks` in build_tools directory ([build_tools/__init__.py:43]())
- **Password**: `correcthorsebatterystaple` ([build_tools/__init__.py:45]())
- **Alias**: `android-unpinner` ([build_tools/__init__.py:47]())
- **V4 signing**: Disabled to ensure compatibility ([build_tools/__init__.py:40-41]())

The keystore was generated with 2048-bit RSA keys valid for 10 years (3650 days) as documented in the source comment ([build_tools/__init__.py:35-36]()).

Sources: [android_unpinner/vendor/build_tools/__init__.py:34-49]()

### Package Name Extraction

The `package_name()` function extracts the application identifier from the APK manifest:

```mermaid
flowchart LR
    APK["Input APK"] --> AAPT2["aapt2 dump packagename"]
    AAPT2 --> Stdout["Capture stdout"]
    Stdout --> Strip["strip() whitespace"]
    Strip --> Cache["@cache decorator<br/>Memoize result"]
    Cache --> Return["Return package name<br/>e.g., 'com.example.app'"]
```

This function:
- Uses `aapt2 dump packagename` command ([build_tools/__init__.py:54-58]())
- Caches results with `@cache` decorator to avoid repeated subprocess calls ([build_tools/__init__.py:52]())
- Returns the package name string (e.g., `com.example.app`)

The package name is used throughout the workflow to identify applications for uninstallation, path construction, and verification.

Sources: [android_unpinner/vendor/build_tools/__init__.py:52-59]()

## Integration with APK Processing Pipeline

Build tools execute sequentially after APK modification in the `patch_apk_file()` workflow:

```mermaid
sequenceDiagram
    participant Main as __main__.py
    participant FridaTools as frida_tools.apk
    participant BuildTools as build_tools
    participant APK as APK File
    
    Main->>FridaTools: make_debuggable(infile, outfile)
    FridaTools->>APK: Modify AndroidManifest.xml<br/>Set debuggable=true
    
    Main->>BuildTools: zipalign(outfile)
    BuildTools->>APK: Optimize byte alignment<br/>-p 4 flag
    
    Main->>BuildTools: sign(outfile)
    BuildTools->>APK: Apply cryptographic signature<br/>android-unpinner.jks
    
    APK-->>Main: Modified, aligned, signed APK
```

The workflow in `patch_apk_file()`:

1. **Make Debuggable**: Binary XML modification ([__main__.py:40-44]())
2. **Zipalign**: Optimization for memory mapping ([__main__.py:47]())
3. **Sign**: Cryptographic signature application ([__main__.py:48]())

All operations modify the APK file in-place or via atomic replacement.

Sources: [android_unpinner/__main__.py:30-51](), [android_unpinner/vendor/build_tools/__init__.py:22-49]()

## Keystore Management

The bundled keystore `android-unpinner.jks` provides debug signing capabilities:

| Property | Value |
|----------|-------|
| Location | `vendor/build_tools/android-unpinner.jks` |
| Format | Java KeyStore (JKS) |
| Password | `correcthorsebatterystaple` |
| Key Alias | `android-unpinner` |
| Algorithm | RSA 2048-bit |
| Validity | 3650 days (10 years) |

The keystore was generated using `keytool`:

```
keytool -genkey -v -keystore android-unpinner.jks \
  -alias android-unpinner -keyalg RSA -keysize 2048 \
  -validity 3650
```

**Security Note**: This is a debug keystore with a hardcoded password, suitable only for development and testing purposes. It should not be used to sign production APKs.

Sources: [android_unpinner/vendor/build_tools/__init__.py:35-48]()

## Tool Invocation Flow

The complete build tools invocation sequence in a typical `android-unpinner all` command:

```mermaid
flowchart TD
    Start["android-unpinner all app.apk"] --> CheckXAPK["process_xapks()"]
    CheckXAPK --> GetPkg["build_tools.package_name(apk)<br/>Extract 'com.example.app'"]
    GetPkg --> Patch["patch_apk_files()"]
    
    Patch --> MakeDebug["frida_tools.apk.make_debuggable()"]
    MakeDebug --> Align["build_tools.zipalign()<br/>4-byte alignment"]
    Align --> Sign["build_tools.sign()<br/>Apply JKS signature"]
    Sign --> Install["install_apk()"]
    
    Install --> Uninstall["adb uninstall com.example.app"]
    Uninstall --> InstallNew["adb install app.unpinned.apk"]
```

Error handling:
- All subprocess calls use `check=True` to raise `CalledProcessError` on failure
- File operations use atomic rename to prevent partial updates
- Package name extraction is cached to avoid repeated subprocess overhead

Sources: [android_unpinner/__main__.py:30-51](), [android_unpinner/__main__.py:338-356]()

## Subprocess Execution Details

Build tools execute as synchronous subprocesses with specific parameters:

### Zipalign Subprocess

```python
subprocess.run([
    zipalign_binary,
    "-p", "4",        # Page-align to 4 bytes
    apk_file,         # Input APK
    apk_aligned       # Output APK
], check=True)
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:24-29]()

### Apksigner Subprocess

```python
subprocess.run([
    apksigner_binary,
    "sign",
    "--v4-signing-enabled", "false",  # Disable v4 signatures
    '--ks', keystore_path,            # Keystore file
    '--ks-pass', 'pass:correcthorsebatterystaple',
    '--ks-key-alias', 'android-unpinner',
    apk_file                          # APK to sign in-place
], check=True)
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:37-49]()

### AAPT2 Subprocess

```python
subprocess.run([
    aapt2_binary,
    "dump",
    "packagename",
    apk_file
], check=True, capture_output=True, text=True)
```

Output is captured and stripped of whitespace before caching.

Sources: [android_unpinner/vendor/build_tools/__init__.py:54-59]()

## Licensing and Distribution

The bundled build tools are part of the Android SDK and are distributed under the Apache License 2.0 and other open-source licenses. See [android_unpinner/vendor/build_tools/NOTICE.txt]() for complete licensing information covering:

- Android Open Source Project components
- Apache Harmony libraries
- ICU (International Components for Unicode)
- Various BSD and MIT-licensed components

Sources: [android_unpinner/vendor/build_tools/NOTICE.txt:1-2936]()

---

# Page: Vendor Dependencies

# Vendor Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [android_unpinner/__init__.py](android_unpinner/__init__.py)
- [android_unpinner/vendor/__init__.py](android_unpinner/vendor/__init__.py)
- [android_unpinner/vendor/build_tools/NOTICE.txt](android_unpinner/vendor/build_tools/NOTICE.txt)

</details>



This page provides an overview of all third-party components bundled within the `android_unpinner/vendor/` directory and explains the vendoring strategy. android-unpinner bundles all its native dependencies to create a self-contained tool that requires no external Android SDK installation.

For detailed documentation of specific vendored components, see:
- Frida-related assets: [Frida Components](#6.1)
- Android SDK build tools: [Android Build Tools](#6.2)  
- ADB binaries: [Platform Tools (ADB)](#6.3)

## Vendoring Strategy

android-unpinner adopts a comprehensive vendoring approach where all external dependencies—including platform-specific binaries, native libraries, and third-party scripts—are bundled within the Python package. This design decision ensures:

1. **Zero external dependencies**: Users do not need to install Android SDK, ADB, or Frida separately
2. **Consistent behavior**: All tools use known, tested versions regardless of user environment
3. **Cross-platform support**: Platform-specific binaries for macOS, Linux, and Windows are included
4. **Architecture coverage**: Native libraries for ARM, ARM64, x86, and x86_64 are pre-packaged

Sources: [README.md:10](), [README.md:74-93]()

## Vendored Components Overview

The following table summarizes all bundled third-party components:

| Component Category | Location | Purpose | License |
|-------------------|----------|---------|---------|
| Frida Gadget | `vendor/frida/frida-gadget-*.so` | Runtime instrumentation engine (4 architectures) | wxWindows Library Licence 3.1 |
| Gadget Configs | `vendor/frida/gadget-config-*.json` | Frida gadget configuration files | - |
| Unpinning Scripts | `vendor/frida/scripts/` | JavaScript hooks for certificate unpinning | AGPL 3.0+ |
| frida-tools | `vendor/frida-tools/` | APK modification utilities | wxWindows Library Licence 3.1 |
| Build Tools | `vendor/build_tools/` | aapt2, zipalign, apksigner (3 platforms) | Android Open Source Project |
| Platform Tools | `vendor/platform_tools/` | ADB binaries (3 platforms) | Android Open Source Project |
| Signing Key | `vendor/android-unpinner.jks` | Java keystore for APK signing | - |

Sources: [README.md:74-93](), [android_unpinner/vendor/__init__.py:1-14]()

## Vendor Directory Structure

```mermaid
graph TB
    vendor["android_unpinner/vendor/"]
    
    subgraph "Runtime Instrumentation"
        frida["frida/"]
        gadget_arm["frida-gadget-16.0.10-android-arm.so"]
        gadget_arm64["frida-gadget-16.0.10-android-arm64.so"]
        gadget_x86["frida-gadget-16.0.10-android-x86.so"]
        gadget_x86_64["frida-gadget-16.0.10-android-x86_64.so"]
        config_listen["gadget-config-listen.json"]
        config_script["gadget-config-script-directory.json"]
        scripts["scripts/"]
        unpinner["httptoolkit-unpinner.js"]
    end
    
    subgraph "APK Modification"
        frida_tools["frida-tools/"]
        apk_py["apk.py"]
    end
    
    subgraph "Android SDK Tools"
        build_tools["build_tools/"]
        platform_tools["platform_tools/"]
        darwin_tools["darwin/"]
        linux_tools["linux/"]
        win32_tools["win32/"]
        aapt2["aapt2"]
        zipalign["zipalign"]
        apksigner["apksigner"]
        adb["adb"]
    end
    
    subgraph "Signing"
        keystore["android-unpinner.jks"]
    end
    
    vendor --> frida
    vendor --> frida_tools
    vendor --> build_tools
    vendor --> platform_tools
    vendor --> keystore
    
    frida --> gadget_arm
    frida --> gadget_arm64
    frida --> gadget_x86
    frida --> gadget_x86_64
    frida --> config_listen
    frida --> config_script
    frida --> scripts
    scripts --> unpinner
    
    frida_tools --> apk_py
    
    build_tools --> darwin_tools
    build_tools --> linux_tools
    build_tools --> win32_tools
    darwin_tools --> aapt2
    darwin_tools --> zipalign
    darwin_tools --> apksigner
    
    platform_tools --> darwin_tools
    platform_tools --> linux_tools
    platform_tools --> win32_tools
    win32_tools --> adb
```

Sources: [android_unpinner/vendor/__init__.py:1-14](), [README.md:84-91]()

## Component Loading Mechanism

The vendored components are resolved at runtime through Python path manipulation and platform detection:

```mermaid
graph LR
    subgraph "Initialization"
        init["android_unpinner/vendor/__init__.py"]
        here["here = Path(__file__).parent"]
    end
    
    subgraph "Version Constants"
        frida_version["frida_version = '16.0.10'"]
    end
    
    subgraph "Gadget Resolution"
        gadget_files["gadget_files dict"]
        arm["'arm': frida-gadget-16.0.10-android-arm.so"]
        arm64["'arm64': frida-gadget-16.0.10-android-arm64.so"]
        x86["'x86': frida-gadget-16.0.10-android-x86.so"]
        x86_64["'x86_64': frida-gadget-16.0.10-android-x86_64.so"]
    end
    
    subgraph "Config Resolution"
        config_script["gadget_config_file_script_directory"]
        config_listen["gadget_config_file_listen"]
    end
    
    init --> here
    here --> frida_version
    frida_version --> gadget_files
    gadget_files --> arm
    gadget_files --> arm64
    gadget_files --> x86
    gadget_files --> x86_64
    here --> config_script
    here --> config_listen
```

The `vendor/__init__.py` module provides the central registry for accessing vendored components. The `frida_version` constant ensures all Frida gadgets use the same version (16.0.10), and the `gadget_files` dictionary maps Android architecture names to their corresponding native library paths.

Sources: [android_unpinner/vendor/__init__.py:1-14]()

## Platform-Specific vs Architecture-Specific Components

Vendored components fall into two categories based on their selection criteria:

### Host Platform Selection

Build tools and platform tools are selected based on the **host machine** where android-unpinner runs:

```mermaid
graph TB
    platform["sys.platform detection"]
    
    darwin["darwin (macOS)"]
    linux["linux"]
    win32["win32 (Windows)"]
    
    darwin_build["vendor/build_tools/darwin/"]
    darwin_platform["vendor/platform_tools/darwin/"]
    
    linux_build["vendor/build_tools/linux/"]
    linux_platform["vendor/platform_tools/linux/"]
    
    win32_build["vendor/build_tools/win32/"]
    win32_platform["vendor/platform_tools/win32/"]
    
    platform --> darwin
    platform --> linux
    platform --> win32
    
    darwin --> darwin_build
    darwin --> darwin_platform
    
    linux --> linux_build
    linux --> linux_platform
    
    win32 --> win32_build
    win32 --> win32_platform
```

### Target Architecture Selection

Frida gadgets are selected based on the **target Android device** architecture:

```mermaid
graph TB
    detection["adb shell getprop ro.product.cpu.abi"]
    
    armeabi["armeabi-v7a"]
    arm64["arm64-v8a"]
    x86_arch["x86"]
    x86_64_arch["x86_64"]
    
    gadget_arm["gadget_files['arm']"]
    gadget_arm64["gadget_files['arm64']"]
    gadget_x86["gadget_files['x86']"]
    gadget_x86_64["gadget_files['x86_64']"]
    
    detection --> armeabi
    detection --> arm64
    detection --> x86_arch
    detection --> x86_64_arch
    
    armeabi --> gadget_arm
    arm64 --> gadget_arm64
    x86_arch --> gadget_x86
    x86_64_arch --> gadget_x86_64
```

This dual-axis selection strategy enables android-unpinner to support any combination of host platform (3 options) and target device architecture (4 options) for a total of 12 possible deployment scenarios.

Sources: [android_unpinner/vendor/__init__.py:6-11]()

## Version Management

### Frida Version Pinning

The Frida gadget version is pinned at the package level:

| Constant | Value | Purpose |
|----------|-------|---------|
| `frida_version` | `"16.0.10"` | Ensures all gadget binaries use identical Frida version |

The version string is embedded in the gadget filenames:
- `frida-gadget-16.0.10-android-arm.so`
- `frida-gadget-16.0.10-android-arm64.so`
- `frida-gadget-16.0.10-android-x86.so`
- `frida-gadget-16.0.10-android-x86_64.so`

Sources: [android_unpinner/vendor/__init__.py:5]()

### Build Tools Versioning

Android SDK build tools are vendored from a specific Android SDK release. The exact versions are not explicitly tracked in code but are frozen at the time of packaging. The `NOTICE.txt` file documents the licensing and attribution for these tools.

Sources: [android_unpinner/vendor/build_tools/NOTICE.txt:1-3]()

## License Compliance

All vendored components maintain their original licenses, which are documented in the main README:

### Open Source Components

| Component | License | Source |
|-----------|---------|--------|
| Frida Gadget | wxWindows Library Licence 3.1 | https://frida.re/ |
| frida-tools | wxWindows Library Licence 3.1 | https://github.com/frida/frida-tools |
| httptoolkit-unpinner.js | AGPL 3.0+ | https://github.com/httptoolkit/frida-android-unpinning/ |
| Android Build Tools | Various (see NOTICE.txt) | Android Open Source Project |
| Android Platform Tools | Various (see NOTICE.txt) | Android Open Source Project |

### License Files

- `vendor/build_tools/NOTICE.txt`: Complete license text for Android SDK build tools
- `vendor/platform_tools/NOTICE.txt`: Complete license text for Android SDK platform tools

The android-unpinner codebase itself uses the MIT license, while carefully preserving all third-party license attributions.

Sources: [README.md:74-93](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

## Packaging Integration

The vendored components are included in the Python package distribution through the build system configuration. All files under `android_unpinner/vendor/` are bundled when the package is installed via pip or uv, ensuring that end users receive a complete, ready-to-run tool without any manual dependency installation.

For details on how the build system includes these vendored files, see [Build and Packaging](#8.1).

Sources: [README.md:10](), [android_unpinner/vendor/__init__.py:3-4]()

---

# Page: Frida Components

# Frida Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/vendor/__init__.py](android_unpinner/vendor/__init__.py)
- [android_unpinner/vendor/frida/frida-gadget-16.0.10-android-arm.so](android_unpinner/vendor/frida/frida-gadget-16.0.10-android-arm.so)
- [android_unpinner/vendor/frida/frida-gadget-16.0.10-android-arm64.so](android_unpinner/vendor/frida/frida-gadget-16.0.10-android-arm64.so)
- [android_unpinner/vendor/frida/frida-gadget-16.0.10-android-x86.so](android_unpinner/vendor/frida/frida-gadget-16.0.10-android-x86.so)
- [android_unpinner/vendor/frida/frida-gadget-16.0.10-android-x86_64.so](android_unpinner/vendor/frida/frida-gadget-16.0.10-android-x86_64.so)
- [android_unpinner/vendor/frida/gadget-config-listen.json](android_unpinner/vendor/frida/gadget-config-listen.json)
- [android_unpinner/vendor/frida/gadget-config-script-directory.json](android_unpinner/vendor/frida/gadget-config-script-directory.json)

</details>



This page documents the Frida-related assets bundled with android-unpinner, including gadget binaries, configuration files, and the Python API for accessing them. For information about how these components are deployed to devices and injected into target applications, see [Runtime Instrumentation](#3.4). For details on the JDWP-based injection mechanism, see [JDWP Injection System](#4.1).

## Overview

android-unpinner bundles all necessary Frida components to eliminate external dependencies. This includes:

- **Frida Gadget**: Native libraries for four Android architectures
- **Configuration Files**: JSON files that control gadget behavior
- **Python Access Layer**: Module providing programmatic access to these assets

All Frida components are located in the `android_unpinner/vendor/frida/` directory and accessed through the `android_unpinner.vendor` module.

Sources: [android_unpinner/vendor/__init__.py:1-14]()

## Version Information

The bundled Frida version is explicitly tracked in code:

```python
frida_version = "16.0.10"
```

This version string is used to construct the filenames for architecture-specific gadget binaries. All gadget files follow the naming pattern: `frida-gadget-{version}-android-{arch}.so`

Sources: [android_unpinner/vendor/__init__.py:5]()

## Gadget Binaries

android-unpinner includes pre-compiled Frida Gadget binaries for all common Android architectures. These are native shared libraries (`.so` files) that get loaded into the target application's process space.

### Architecture Support

```mermaid
graph TB
    subgraph "Gadget Files Dictionary"
        GadgetFiles["gadget_files<br/>(dict)"]
    end
    
    subgraph "ARM Architectures"
        ARM32["arm<br/>frida-gadget-16.0.10-android-arm.so"]
        ARM64["arm64<br/>frida-gadget-16.0.10-android-arm64.so"]
    end
    
    subgraph "x86 Architectures"
        X86["x86<br/>frida-gadget-16.0.10-android-x86.so"]
        X86_64["x86_64<br/>frida-gadget-16.0.10-android-x86_64.so"]
    end
    
    GadgetFiles --> ARM32
    GadgetFiles --> ARM64
    GadgetFiles --> X86
    GadgetFiles --> X86_64
```

Sources: [android_unpinner/vendor/__init__.py:6-11]()

The `gadget_files` dictionary maps architecture identifiers to their respective binary paths:

| Architecture Key | Binary File | Target Devices |
|-----------------|-------------|----------------|
| `arm` | `frida-gadget-16.0.10-android-arm.so` | 32-bit ARM devices (armeabi-v7a) |
| `arm64` | `frida-gadget-16.0.10-android-arm64.so` | 64-bit ARM devices (arm64-v8a) |
| `x86` | `frida-gadget-16.0.10-android-x86.so` | 32-bit x86 emulators |
| `x86_64` | `frida-gadget-16.0.10-android-x86_64.so` | 64-bit x86 emulators |

Sources: [android_unpinner/vendor/__init__.py:6-11]()

### Binary Characteristics

Each gadget binary is an ELF shared object file compiled for its specific architecture:

- **ARM binaries**: Target physical Android devices (most common)
- **x86 binaries**: Target Android emulators running on x86 hosts
- **File sizes**: Approximately 17-26 MB per binary (uncompressed)

Sources: [android_unpinner/vendor/frida/frida-gadget-16.0.10-android-arm.so:1-36](), [android_unpinner/vendor/frida/frida-gadget-16.0.10-android-arm64.so:1-34]()

## Configuration Files

Frida Gadget supports multiple interaction modes controlled by JSON configuration files. android-unpinner includes two pre-configured modes:

### Listen Mode

```json
{
  "interaction": {
    "type": "listen"
  }
}
```

**Purpose**: Configures the gadget to start a Frida server that listens for incoming connections from external Frida tools.

**Use case**: Allows manual interaction with the instrumented application using `frida-tools` or custom scripts after the app has been launched.

Sources: [android_unpinner/vendor/frida/gadget-config-listen.json:1-6]()

### Script Directory Mode

```json
{
  "interaction": {
    "type": "script-directory",
    "path": "/data/local/tmp/android-unpinner",
    "on_change": "reload"
  }
}
```

**Purpose**: Configures the gadget to automatically load and execute all JavaScript files from the specified directory.

**Key parameters**:
- `path`: Location on the device where unpinning scripts are stored
- `on_change`: Behavior when scripts are modified (supports hot-reload)

**Use case**: Automatic execution of unpinning scripts without requiring external Frida tool connections.

Sources: [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7]()

## Python Access API

The `android_unpinner.vendor` module provides a clean interface for accessing Frida components:

```mermaid
graph LR
    subgraph "Vendor Module API"
        VendorInit["__init__.py"]
        Here["here<br/>(Path object)"]
        FridaVer["frida_version<br/>(str)"]
        GadgetFiles["gadget_files<br/>(dict)"]
        ConfigScript["gadget_config_file_script_directory<br/>(Path)"]
        ConfigListen["gadget_config_file_listen<br/>(Path)"]
    end
    
    subgraph "File System"
        VendorDir["vendor/"]
        FridaDir["vendor/frida/"]
        Arm["frida-gadget-*-arm.so"]
        Arm64["frida-gadget-*-arm64.so"]
        X86["frida-gadget-*-x86.so"]
        X8664["frida-gadget-*-x86_64.so"]
        ScriptCfg["gadget-config-script-directory.json"]
        ListenCfg["gadget-config-listen.json"]
    end
    
    VendorInit --> Here
    Here --> VendorDir
    VendorDir --> FridaDir
    
    FridaVer --> VendorInit
    
    GadgetFiles --> Arm
    GadgetFiles --> Arm64
    GadgetFiles --> X86
    GadgetFiles --> X8664
    
    ConfigScript --> ScriptCfg
    ConfigListen --> ListenCfg
```

Sources: [android_unpinner/vendor/__init__.py:1-14]()

### Module Exports

| Export Name | Type | Description |
|-------------|------|-------------|
| `here` | `Path` | Absolute path to the vendor directory |
| `frida_version` | `str` | Version string for bundled Frida components |
| `gadget_files` | `dict[str, Path]` | Architecture-to-binary mapping |
| `gadget_config_file_script_directory` | `Path` | Path to script-directory mode config |
| `gadget_config_file_listen` | `Path` | Path to listen mode config |

### Usage Example

```python
from android_unpinner.vendor import gadget_files, gadget_config_file_script_directory

# Get the ARM64 gadget binary
arm64_gadget = gadget_files["arm64"]

# Get the script-directory configuration
config = gadget_config_file_script_directory
```

Sources: [android_unpinner/vendor/__init__.py:1-14]()

## File Structure

```mermaid
graph TB
    Vendor["android_unpinner/vendor/"]
    Init["__init__.py"]
    FridaDir["frida/"]
    
    ARM["frida-gadget-16.0.10-android-arm.so"]
    ARM64["frida-gadget-16.0.10-android-arm64.so"]
    X86["frida-gadget-16.0.10-android-x86.so"]
    X8664["frida-gadget-16.0.10-android-x86_64.so"]
    
    ListenCfg["gadget-config-listen.json"]
    ScriptCfg["gadget-config-script-directory.json"]
    
    Vendor --> Init
    Vendor --> FridaDir
    
    FridaDir --> ARM
    FridaDir --> ARM64
    FridaDir --> X86
    FridaDir --> X8664
    FridaDir --> ListenCfg
    FridaDir --> ScriptCfg
```

Sources: [android_unpinner/vendor/__init__.py:1-14]()

---

# Page: Android Build Tools

# Android Build Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [android_unpinner/__init__.py](android_unpinner/__init__.py)
- [android_unpinner/vendor/build_tools/NOTICE.txt](android_unpinner/vendor/build_tools/NOTICE.txt)
- [android_unpinner/vendor/build_tools/__init__.py](android_unpinner/vendor/build_tools/__init__.py)
- [android_unpinner/vendor/build_tools/darwin/aapt2](android_unpinner/vendor/build_tools/darwin/aapt2)
- [android_unpinner/vendor/build_tools/darwin/apksigner](android_unpinner/vendor/build_tools/darwin/apksigner)
- [android_unpinner/vendor/build_tools/linux/aapt2](android_unpinner/vendor/build_tools/linux/aapt2)
- [android_unpinner/vendor/build_tools/linux/apksigner](android_unpinner/vendor/build_tools/linux/apksigner)

</details>



This document describes the vendored Android SDK build tools that are bundled with android-unpinner to enable APK modification operations without requiring external SDK installation. For information about how these tools are used in the APK modification workflow, see [APK Processing Pipeline](#3.2). For the frida-tools APK modification implementation, see [Making APKs Debuggable](#5.1).

## Purpose and Scope

The `android_unpinner/vendor/build_tools` module provides a self-contained wrapper around three essential Android SDK command-line tools: `aapt2`, `apksigner`, and `zipalign`. These tools are bundled as platform-specific binaries (macOS, Linux, Windows) to eliminate external dependencies. The module automatically detects the host operating system and invokes the appropriate binary for each operation.

Sources: [android_unpinner/vendor/build_tools/__init__.py:1-60]()

## Module Architecture

### Platform Detection and Binary Selection

The module implements a simple platform detection strategy using Python's `sys.platform` to select the correct binary variant:

```mermaid
flowchart TD
    Start["Module Import"] --> DetectPlatform["Check sys.platform"]
    DetectPlatform -->|"win32"| Windows["Select win32/ binaries<br/>aapt2.exe, apksigner.bat, zipalign.exe"]
    DetectPlatform -->|"darwin"| Darwin["Select darwin/ binaries<br/>aapt2, apksigner, zipalign"]
    DetectPlatform -->|"other"| Linux["Select linux/ binaries<br/>aapt2, apksigner, zipalign"]
    
    Windows --> SetVars["Set module-level variables:<br/>aapt2_binary<br/>apksigner_binary<br/>zipalign_binary"]
    Darwin --> SetVars
    Linux --> SetVars
    
    SetVars --> Ready["Module ready for operations"]
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:8-19]()

### Directory Structure

The build tools are organized by platform in the following structure:

| Platform | Directory | Binary Files |
|----------|-----------|--------------|
| Windows | `win32/` | `aapt2.exe`, `apksigner.bat`, `zipalign.exe` |
| macOS | `darwin/` | `aapt2`, `apksigner`, `zipalign` |
| Linux | `linux/` | `aapt2`, `apksigner`, `zipalign` |

Each platform directory contains the native executables compiled for that operating system.

Sources: [android_unpinner/vendor/build_tools/__init__.py:8-19]()

## Core Operations

The module exposes three primary functions that wrap the underlying Android build tools:

```mermaid
graph TB
    subgraph "Module Functions"
        zipalign_func["zipalign(apk_file: Path)"]
        sign_func["sign(apk_file: Path)"]
        package_name_func["package_name(apk_file: Path) -> str"]
    end
    
    subgraph "Binary Invocations"
        zipalign_bin["zipalign_binary<br/>-p 4<br/>input.apk output.apk"]
        apksigner_bin["apksigner_binary sign<br/>--v4-signing-enabled false<br/>--ks keystore.jks<br/>apk_file"]
        aapt2_bin["aapt2_binary dump<br/>packagename apk_file"]
    end
    
    subgraph "File Operations"
        temp_file["Create *.aligned.apk"]
        replace_file["Replace original with aligned"]
        extract_output["Capture stdout"]
    end
    
    zipalign_func --> zipalign_bin
    zipalign_bin --> temp_file
    temp_file --> replace_file
    
    sign_func --> apksigner_bin
    apksigner_bin --> keystore["android-unpinner.jks<br/>Password: correcthorsebatterystaple"]
    
    package_name_func --> aapt2_bin
    aapt2_bin --> extract_output
    extract_output --> return_name["Return stripped package name"]
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:22-60]()

### Zipalign Operation

The `zipalign()` function optimizes APK file structure by aligning uncompressed data on 4-byte boundaries, which reduces RAM consumption when the APK is loaded on Android devices.

**Implementation details:**
- Creates a temporary file with `.aligned.apk` suffix
- Runs `zipalign -p 4 <input> <output>`
- Replaces the original file with the aligned version
- The `-p` flag ensures page alignment for better memory mapping

Sources: [android_unpinner/vendor/build_tools/__init__.py:22-31]()

### APK Signing Operation

The `sign()` function cryptographically signs APK files using a bundled Java KeyStore (JKS). This is required for Android to accept the modified APK for installation.

**Signing Configuration:**

| Parameter | Value |
|-----------|-------|
| Keystore File | `android-unpinner.jks` |
| Keystore Password | `correcthorsebatterystaple` |
| Key Alias | `android-unpinner` |
| Algorithm | RSA 2048-bit |
| Validity | 3650 days (10 years) |
| V4 Signing | Disabled |

The keystore was generated using the following keytool command (documented in comments):
```bash
keytool -genkey -v -keystore android-unpinner.jks \
  -alias android-unpinner -keyalg RSA -keysize 2048 -validity 3650
```

**Note:** V4 signature scheme is explicitly disabled (`--v4-signing-enabled false`) because it requires additional `.idsig` files that complicate distribution.

Sources: [android_unpinner/vendor/build_tools/__init__.py:34-49]()

### Package Name Extraction

The `package_name()` function uses `aapt2` to extract the Android package identifier from an APK file. This function is cached using Python's `@cache` decorator to avoid repeated subprocess invocations for the same file.

**Process:**
1. Invokes `aapt2 dump packagename <apk_file>`
2. Captures stdout and strips whitespace
3. Returns the package name string (e.g., `com.example.app`)

Sources: [android_unpinner/vendor/build_tools/__init__.py:52-60]()

## Binary Details

### aapt2 (Android Asset Packaging Tool 2)

`aapt2` is the successor to the original `aapt` tool, providing improved performance and features for compiling and inspecting Android resources. In this project, it is used exclusively for the `dump packagename` command to extract package identifiers from APK files.

**Binary locations:**
- Darwin: [android_unpinner/vendor/build_tools/darwin/aapt2]()
- Linux: [android_unpinner/vendor/build_tools/linux/aapt2]()
- Windows: `android_unpinner/vendor/build_tools/win32/aapt2.exe`

Sources: [android_unpinner/vendor/build_tools/__init__.py:9,13,17]()

### apksigner

`apksigner` is the official Android SDK tool for signing and verifying APK files. It's implemented as a Java application wrapped in a shell script (Bash on Unix, Batch on Windows).

**Wrapper script structure** (Unix platforms):
```mermaid
flowchart LR
    Script["apksigner shell script"] --> ResolveSymlinks["Resolve symlinks to find script directory"]
    ResolveSymlinks --> FindJar["Locate apksigner.jar<br/>(checks ./apksigner.jar, ./lib/apksigner.jar, ../framework/apksigner.jar)"]
    FindJar --> ParseJOptions["Parse -J options for JVM flags<br/>(e.g., -JXmx256M)"]
    ParseJOptions --> SetDefaults["Set default max heap: -Xmx1024M"]
    SetDefaults --> ExecJava["exec java $javaOpts -jar apksigner.jar $@"]
```

The script supports passing JVM options via `-J` prefixed arguments and sets a default maximum heap size of 1GB.

Sources: [android_unpinner/vendor/build_tools/darwin/apksigner:1-98](), [android_unpinner/vendor/build_tools/linux/apksigner:1-98]()

### zipalign

`zipalign` is a binary tool that optimizes APK file structure by ensuring all uncompressed files start at 4-byte aligned offsets. This enables Android to memory-map the APK directly, reducing RAM usage.

**Binary locations:**
- Darwin: `android_unpinner/vendor/build_tools/darwin/zipalign`
- Linux: `android_unpinner/vendor/build_tools/linux/zipalign`
- Windows: `android_unpinner/vendor/build_tools/win32/zipalign.exe`

Sources: [android_unpinner/vendor/build_tools/__init__.py:11,15,19]()

## Cross-Platform Execution Flow

```mermaid
flowchart TB
    subgraph UserCode["Calling Code (e.g., APK Processing Pipeline)"]
        CallZipalign["build_tools.zipalign(apk_path)"]
        CallSign["build_tools.sign(apk_path)"]
        CallPackage["pkg = build_tools.package_name(apk_path)"]
    end
    
    subgraph BuildToolsModule["build_tools/__init__.py"]
        PlatformVars["Module-level variables:<br/>aapt2_binary<br/>apksigner_binary<br/>zipalign_binary<br/>(set at import time based on sys.platform)"]
        
        ZipalignFunc["zipalign() function"]
        SignFunc["sign() function"]
        PackageFunc["package_name() function (cached)"]
    end
    
    subgraph Subprocess["subprocess.run()"]
        ExecBinary["Execute platform-specific binary with arguments"]
    end
    
    subgraph FileSystem["Vendored Binaries"]
        DarwinBins["darwin/<br/>aapt2, apksigner, zipalign"]
        LinuxBins["linux/<br/>aapt2, apksigner, zipalign"]
        Win32Bins["win32/<br/>aapt2.exe, apksigner.bat, zipalign.exe"]
    end
    
    CallZipalign --> ZipalignFunc
    CallSign --> SignFunc
    CallPackage --> PackageFunc
    
    ZipalignFunc --> PlatformVars
    SignFunc --> PlatformVars
    PackageFunc --> PlatformVars
    
    PlatformVars --> ExecBinary
    
    ExecBinary -.->|macOS| DarwinBins
    ExecBinary -.->|Linux| LinuxBins
    ExecBinary -.->|Windows| Win32Bins
```

Sources: [android_unpinner/vendor/build_tools/__init__.py:1-60]()

## Integration with APK Processing

The build tools module is used in the following sequence during APK modification:

1. **After making APK debuggable** (via frida-tools): `zipalign()` is called to optimize the modified APK
2. **After zipalign**: `sign()` is called to cryptographically sign the APK with the bundled certificate
3. **For identification**: `package_name()` is called to extract the package identifier for logging and device operations

This sequence ensures modified APKs are properly optimized and signed before installation on Android devices.

Sources: [android_unpinner/vendor/build_tools/__init__.py:22-60]()

## Licensing and Legal

All bundled build tools are part of the Android SDK and are distributed under the Apache License 2.0, along with various other open-source licenses for their dependencies. The complete license information, including notices for:

- Android SDK components (Apache License 2.0)
- ICU (International Components for Unicode) library
- JUnit testing framework (Common Public License 1.0)
- KXML parser (MIT License)
- SQLite Java wrapper
- W3C specifications

is available in the bundled [android_unpinner/vendor/build_tools/NOTICE.txt]() file.

Sources: [android_unpinner/vendor/build_tools/NOTICE.txt:1-440]()

---

# Page: Platform Tools (ADB)

# Platform Tools (ADB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/vendor/platform_tools/__init__.py](android_unpinner/vendor/platform_tools/__init__.py)
- [android_unpinner/vendor/platform_tools/darwin/adb](android_unpinner/vendor/platform_tools/darwin/adb)
- [android_unpinner/vendor/platform_tools/linux/adb](android_unpinner/vendor/platform_tools/linux/adb)

</details>



This document describes the bundled Android Debug Bridge (ADB) platform tools included in the android-unpinner package. It covers the platform-specific binaries, the platform detection mechanism, and the wrapper implementation that provides a unified interface for device communication.

For information about how ADB is used within the broader system architecture, see [ADB Integration](#4.2). For other vendored dependencies, see [Frida Components](#6.1) and [Android Build Tools](#6.2).

## Purpose and Scope

The android-unpinner tool bundles complete ADB binaries for all major platforms (macOS, Linux, Windows) to eliminate external dependencies. This self-contained approach ensures consistent behavior across different development environments without requiring users to install the Android SDK or platform tools separately.

The bundled platform tools include:
- **ADB binary** for device communication
- Platform-specific versions for darwin (macOS), linux, and win32 (Windows)

Sources: [android_unpinner/vendor/platform_tools/__init__.py:1-39]()

## Platform-Specific Binary Organization

### Directory Structure

```mermaid
graph TB
    subgraph vendor["android_unpinner/vendor/platform_tools/"]
        init["__init__.py<br/>(wrapper implementation)"]
        
        subgraph darwin["darwin/"]
            adb_darwin["adb<br/>(macOS binary)"]
        end
        
        subgraph linux["linux/"]
            adb_linux["adb<br/>(Linux binary)"]
        end
        
        subgraph win32["win32/"]
            adb_win["adb.exe<br/>(Windows binary)"]
        end
    end
    
    init --> darwin
    init --> linux
    init --> win32
```

**Directory Structure: Platform-Specific ADB Binaries**

The directory structure organizes ADB binaries by platform, with each subdirectory containing the native binary for that operating system. The `__init__.py` wrapper provides platform detection and a unified interface.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

### Binary Selection Matrix

| Host Platform | sys.platform Value | Binary Path | Binary Name |
|--------------|-------------------|-------------|-------------|
| macOS | `darwin` | `platform_tools/darwin/` | `adb` |
| Linux | `linux` | `platform_tools/linux/` | `adb` |
| Windows | `win32` | `platform_tools/win32/` | `adb.exe` |

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

## Platform Detection Mechanism

### Detection Flow

```mermaid
flowchart TD
    start["Module Import:<br/>import platform_tools"] --> detect["sys.platform<br/>detection"]
    
    detect --> darwin_check{"sys.platform<br/>== 'darwin'?"}
    detect --> win32_check{"sys.platform<br/>== 'win32'?"}
    
    darwin_check -->|yes| darwin["adb_binary =<br/>here / 'darwin' / 'adb'"]
    win32_check -->|yes| win32["adb_binary =<br/>here / 'win32' / 'adb.exe'"]
    darwin_check -->|no| win32_check
    win32_check -->|no| linux["adb_binary =<br/>here / 'linux' / 'adb'"]
    
    darwin --> ready["adb_binary<br/>ready for use"]
    win32 --> ready
    linux --> ready
```

**Platform Detection Flow: Binary Selection at Import Time**

The platform detection occurs at module import time using Python's `sys.platform` value. The `adb_binary` variable is set to point to the appropriate platform-specific binary and remains constant for the lifetime of the process.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

### Implementation Details

The platform detection implementation is straightforward and occurs at the module level:

```python
# Lines 6-14 from __init__.py
here = Path(__file__).absolute().parent

if sys.platform == "win32":
    adb_binary = here / "win32" / "adb.exe"
elif sys.platform == "darwin":
    adb_binary = here / "darwin" / "adb"
else:
    adb_binary = here / "linux" / "adb"
```

Key characteristics:
- **Import-time execution**: Binary path is resolved when the module is first imported
- **Fallback to Linux**: Any platform other than Windows or macOS defaults to the Linux binary
- **Path construction**: Uses `pathlib.Path` for cross-platform path handling
- **Absolute paths**: The `here` variable stores the absolute path to the module directory

Sources: [android_unpinner/vendor/platform_tools/__init__.py:7-14]()

## The ADB Wrapper Function

### Function Signature and Purpose

```mermaid
graph LR
    subgraph input["Input"]
        cmd["cmd: str<br/>(ADB command)"]
        device_var["device: str | None<br/>(module-level variable)"]
    end
    
    subgraph adb_func["adb() Function"]
        construct["Construct command:<br/>adb_binary + device + cmd"]
        execute["subprocess.run():<br/>shell=True, check=True"]
        capture["capture_output=True<br/>text=True"]
    end
    
    subgraph output["Output"]
        result["CompletedProcess[str]<br/>(stdout, stderr, returncode)"]
    end
    
    cmd --> adb_func
    device_var --> adb_func
    adb_func --> result
```

**ADB Wrapper Function: Command Execution Flow**

The `adb()` function wraps subprocess execution, handling device targeting, command construction, and output capture.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:17-32]()

### Command Construction Logic

The `adb()` function constructs the full ADB command with the following pattern:

```
{adb_binary} [-s {device}] {cmd}
```

Components:
- **Base binary**: The platform-specific `adb_binary` path
- **Device selector** (optional): `-s {device_serial}` if `device` variable is set
- **User command**: The command string passed as argument

Example constructed commands:
```bash
# Without device targeting
/path/to/platform_tools/darwin/adb shell getprop ro.product.cpu.abi

# With device targeting
/path/to/platform_tools/darwin/adb -s emulator-5554 install app.apk
```

Sources: [android_unpinner/vendor/platform_tools/__init__.py:17-24]()

### Subprocess Execution Details

The wrapper uses `subprocess.run()` with the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `shell` | `True` | Execute command through system shell |
| `check` | `True` | Raise `CalledProcessError` on non-zero exit |
| `capture_output` | `True` | Capture both stdout and stderr |
| `text` | `True` | Return output as strings, not bytes |

Error handling:
- **Automatic exception**: Non-zero exit codes raise `subprocess.CalledProcessError`
- **Debug logging**: Both successful and failed commands log their output
- **Re-raised exceptions**: Exceptions are logged then re-raised for caller handling

Sources: [android_unpinner/vendor/platform_tools/__init__.py:25-32]()

### Logging Integration

```mermaid
flowchart TD
    call["adb(cmd) called"] --> log_device{"device<br/>variable set?"}
    
    log_device -->|yes| log_dev["logging.debug():<br/>'Using device: {device}'"]
    log_device -->|no| exec
    log_dev --> exec
    
    exec["subprocess.run()<br/>execution"] --> success{"Success?"}
    
    success -->|yes| log_success["logging.debug():<br/>cmd, stdout, stderr"]
    success -->|no| catch["CalledProcessError<br/>caught"]
    
    catch --> log_error["logging.debug():<br/>cmd, stdout, stderr"]
    log_error --> reraise["raise exception"]
    
    log_success --> return["return<br/>CompletedProcess"]
```

**Logging Flow: Debug Output at Every Stage**

All ADB command executions generate debug-level logging output, regardless of success or failure. This facilitates troubleshooting and provides visibility into device communication.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:22-32]()

## Device Targeting Support

### Global Device State

The module maintains a single module-level variable for device targeting:

```python
# Line 6 from __init__.py
device: str | None = None
```

This variable stores the device serial number that should be used for all subsequent ADB commands. When set to `None`, no device targeting is applied and ADB's default device selection behavior is used.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:6]()

### Device Selection Function

```mermaid
graph LR
    subgraph api["Public API"]
        set_dev["set_device(device_serial)"]
    end
    
    subgraph state["Module State"]
        device_var["device: str | None"]
    end
    
    subgraph effect["Effect on Commands"]
        no_device["device = None:<br/>adb {command}"]
        with_device["device = 'serial':<br/>adb -s serial {command}"]
    end
    
    set_dev --> device_var
    device_var --> no_device
    device_var --> with_device
```

**Device Targeting: Global State Management**

The `set_device()` function modifies the module-level `device` variable, affecting all subsequent `adb()` calls. This approach provides stateful device targeting without requiring device serial numbers to be passed to every function call.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:35-38]()

### Usage Pattern

Typical usage pattern in the codebase:

1. **Import the module**: `from android_unpinner.vendor import platform_tools`
2. **Optionally set device**: `platform_tools.set_device("emulator-5554")`
3. **Execute commands**: `platform_tools.adb("install app.apk")`
4. **All subsequent calls use the same device** until `set_device()` is called again

The stateful approach simplifies code that needs to execute multiple ADB commands against the same device, as the device serial only needs to be specified once.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:17-38]()

## Module Interface Summary

### Public API

| Function | Signature | Purpose |
|----------|-----------|---------|
| `adb()` | `adb(cmd: str) -> CompletedProcess[str]` | Execute ADB command and return result |
| `set_device()` | `set_device(device_serial: str \| None) -> None` | Set target device for all commands |

### Module Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `device` | `str \| None` | Currently targeted device serial number |
| `here` | `Path` | Absolute path to platform_tools directory |
| `adb_binary` | `Path` | Platform-specific ADB binary path |

### Module Dependencies

```mermaid
graph TB
    subgraph stdlib["Python Standard Library"]
        logging["logging<br/>(debug output)"]
        subprocess["subprocess<br/>(process execution)"]
        sys["sys<br/>(platform detection)"]
        pathlib["pathlib<br/>(path handling)"]
    end
    
    subgraph module["platform_tools module"]
        init["__init__.py"]
    end
    
    subgraph binaries["Bundled Binaries"]
        adb_bins["ADB executables<br/>(darwin/linux/win32)"]
    end
    
    logging --> init
    subprocess --> init
    sys --> init
    pathlib --> init
    init --> adb_bins
```

**Module Dependencies: Minimal External Requirements**

The platform_tools module depends only on Python standard library modules and the bundled ADB binaries, requiring no third-party Python packages.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:1-5]()

## Design Rationale

### Vendoring Benefits

The decision to bundle ADB binaries provides several advantages:

1. **Zero external dependencies**: Users don't need to install Android SDK or platform tools
2. **Version consistency**: All users run the same ADB version regardless of their environment
3. **Simplified installation**: Single `pip install` command gets everything needed
4. **Reproducible behavior**: Eliminates issues caused by different ADB versions
5. **Cross-platform support**: Works identically on macOS, Linux, and Windows

### Shell Execution Trade-offs

The use of `shell=True` in subprocess execution has implications:

**Advantages**:
- Simplified command construction (string concatenation)
- Shell features available (environment variables, wildcards)
- Consistent with ADB's command-line interface

**Security considerations**:
- Input is controlled (comes from tool internals, not user input)
- No external user data is interpolated into commands
- Risk is minimal in this controlled context

Sources: [android_unpinner/vendor/platform_tools/__init__.py:17-32]()

### Stateful vs Stateless Design

The module uses a stateful approach (module-level `device` variable) rather than requiring device serial in every function call:

**Benefits of stateful approach**:
- Cleaner calling code (device set once, used many times)
- Matches typical usage patterns (target one device for entire operation)
- Reduces parameter passing overhead

**Limitations**:
- Not thread-safe (module-level mutable state)
- Less explicit (device targeting is implicit in calls)
- Harder to use with multiple devices simultaneously

The design choice favors simplicity for the common case (single device operations) over flexibility for concurrent multi-device operations.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:6, 35-38]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/vendor/__init__.py](android_unpinner/vendor/__init__.py)
- [android_unpinner/vendor/platform_tools/__init__.py](android_unpinner/vendor/platform_tools/__init__.py)

</details>



This page documents how android-unpinner supports multiple host operating systems (macOS, Linux, Windows) and target Android device architectures (ARM/x86, 32/64-bit). The tool achieves this through a comprehensive binary bundling strategy and runtime platform detection.

For details on the bundled components themselves, see [Vendor Dependencies](#6). For information on the Frida gadget architecture selection, see [Frida Gadget Deployment](#4.3). For build tool integration specifics, see [Build Tools Integration](#5.2).

## Overview

android-unpinner implements cross-platform support across two independent dimensions:

| Dimension | Variants | Detection Method | Impact |
|-----------|----------|------------------|---------|
| **Host Platform** | macOS, Linux, Windows | `sys.platform` at import time | Determines which ADB and build tool binaries to use |
| **Target Architecture** | arm, arm64, x86, x86_64 | `adb shell getprop ro.product.cpu.abi` at runtime | Determines which Frida gadget binary to inject |

This two-dimensional matrix ensures that the tool can be run from any common development platform and target any Android device architecture without requiring users to install platform-specific dependencies.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14](), [android_unpinner/__main__.py:176-180](), [android_unpinner/vendor/__init__.py:6-11]()

## Host Platform Support Matrix

The tool bundles platform-specific binaries for all Android development tools required during the APK modification and deployment process. This eliminates external dependencies on the Android SDK.

```mermaid
graph TB
    subgraph "Runtime Detection"
        SYS_PLATFORM["sys.platform"]
        SYS_PLATFORM --> PLATFORM_CHECK{"Platform?"}
    end
    
    subgraph "macOS (darwin)"
        DARWIN_ADB["darwin/adb"]
        DARWIN_AAPT2["darwin/aapt2"]
        DARWIN_ZIPALIGN["darwin/zipalign"]
        DARWIN_APKSIGNER["darwin/apksigner"]
    end
    
    subgraph "Linux"
        LINUX_ADB["linux/adb"]
        LINUX_AAPT2["linux/aapt2"]
        LINUX_ZIPALIGN["linux/zipalign"]
        LINUX_APKSIGNER["linux/apksigner"]
    end
    
    subgraph "Windows (win32)"
        WIN32_ADB["win32/adb.exe"]
        WIN32_AAPT2["win32/aapt2.exe"]
        WIN32_ZIPALIGN["win32/zipalign.exe"]
        WIN32_APKSIGNER["win32/apksigner.bat"]
    end
    
    PLATFORM_CHECK -->|"darwin"| DARWIN_ADB
    PLATFORM_CHECK -->|"darwin"| DARWIN_AAPT2
    PLATFORM_CHECK -->|"darwin"| DARWIN_ZIPALIGN
    PLATFORM_CHECK -->|"darwin"| DARWIN_APKSIGNER
    
    PLATFORM_CHECK -->|"linux"| LINUX_ADB
    PLATFORM_CHECK -->|"linux"| LINUX_AAPT2
    PLATFORM_CHECK -->|"linux"| LINUX_ZIPALIGN
    PLATFORM_CHECK -->|"linux"| LINUX_APKSIGNER
    
    PLATFORM_CHECK -->|"win32"| WIN32_ADB
    PLATFORM_CHECK -->|"win32"| WIN32_AAPT2
    PLATFORM_CHECK -->|"win32"| WIN32_ZIPALIGN
    PLATFORM_CHECK -->|"win32"| WIN32_APKSIGNER
```

### Platform Detection Implementation

The platform detection for ADB occurs at module import time in the platform_tools wrapper:

[android_unpinner/vendor/platform_tools/__init__.py:9-14]()

The code uses Python's `sys.platform` to select the appropriate ADB binary:
- `"win32"` → Uses `win32/adb.exe`
- `"darwin"` → Uses `darwin/adb`
- All other values → Uses `linux/adb`

This same pattern is replicated in the build_tools module for selecting the correct versions of `aapt2`, `zipalign`, and `apksigner`.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

### Binary File Naming Conventions

Each platform's binaries follow consistent naming patterns:

| Platform | ADB Binary | AAPT2 Binary | Zipalign Binary | APKSigner Binary |
|----------|-----------|--------------|-----------------|------------------|
| macOS | `darwin/adb` | `darwin/aapt2` | `darwin/zipalign` | `darwin/apksigner` |
| Linux | `linux/adb` | `linux/aapt2` | `linux/zipalign` | `linux/apksigner` |
| Windows | `win32/adb.exe` | `win32/aapt2.exe` | `win32/zipalign.exe` | `win32/apksigner.bat` |

Note that Windows uses `.exe` extensions for executables and `.bat` for batch scripts, while Unix-like systems use no extension.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

## Target Architecture Support

Android devices can run on multiple CPU architectures. android-unpinner bundles four variants of the Frida gadget library to support all common architectures.

```mermaid
graph TB
    subgraph "Architecture Detection"
        ADB_GETPROP["adb shell getprop ro.product.cpu.abi"]
        ADB_GETPROP --> ABI_VALUE["ABI String"]
        ABI_VALUE --> MAPPING{"ABI Mapping"}
    end
    
    subgraph "Bundled Gadget Binaries"
        ARM["frida-gadget-16.0.10-android-arm.so<br/>32-bit ARM"]
        ARM64["frida-gadget-16.0.10-android-arm64.so<br/>64-bit ARM"]
        X86["frida-gadget-16.0.10-android-x86.so<br/>32-bit x86"]
        X86_64["frida-gadget-16.0.10-android-x86_64.so<br/>64-bit x86"]
    end
    
    subgraph "gadget_files Dictionary"
        DICT_ARM["gadget_files['arm']"]
        DICT_ARM64["gadget_files['arm64']"]
        DICT_X86["gadget_files['x86']"]
        DICT_X86_64["gadget_files['x86_64']"]
    end
    
    MAPPING -->|"armeabi-v7a"| DICT_ARM
    MAPPING -->|"arm64-v8a"| DICT_ARM64
    MAPPING -->|"x86"| DICT_X86
    MAPPING -->|"x86_64"| DICT_X86_64
    MAPPING -->|"default"| DICT_ARM64
    
    DICT_ARM --> ARM
    DICT_ARM64 --> ARM64
    DICT_X86 --> X86
    DICT_X86_64 --> X86_64
```

### Gadget Architecture Selection

The architecture selection happens at runtime in the `copy_files()` function:

[android_unpinner/__main__.py:176-183]()

The process:
1. Queries device architecture using `adb shell getprop ro.product.cpu.abi`
2. Maps `"armeabi-v7a"` to `"arm"` for compatibility
3. Looks up the corresponding gadget in the `gadget_files` dictionary
4. Defaults to `arm64` if the architecture is not recognized
5. Copies the selected gadget to `/data/local/tmp/libgadget.so` on the device

### Supported Architecture Matrix

| Android ABI | Internal Key | Gadget Binary | Typical Devices |
|-------------|--------------|---------------|-----------------|
| `armeabi-v7a` | `arm` | `frida-gadget-*-android-arm.so` | Older ARM devices (32-bit) |
| `arm64-v8a` | `arm64` | `frida-gadget-*-android-arm64.so` | Modern ARM devices (64-bit) |
| `x86` | `x86` | `frida-gadget-*-android-x86.so` | x86 emulators (32-bit) |
| `x86_64` | `x86_64` | `frida-gadget-*-android-x86_64.so` | x86 emulators (64-bit) |

The `arm64` variant serves as the default fallback because it is the most common architecture for modern Android devices.

Sources: [android_unpinner/__main__.py:176-183](), [android_unpinner/vendor/__init__.py:6-11]()

## Cross-Platform Workflow Integration

The two dimensions of cross-platform support work together seamlessly during the unpinning workflow:

```mermaid
flowchart TD
    START["User runs android-unpinner"]
    
    subgraph "Import-Time: Host Platform Selection"
        IMPORT_PLATFORM_TOOLS["Import platform_tools module"]
        DETECT_HOST["sys.platform check"]
        SELECT_HOST_BINS["Select host binaries<br/>(darwin/linux/win32)"]
    end
    
    subgraph "Runtime: APK Processing"
        PATCH["patch_apk_file()"]
        ZIPALIGN["build_tools.zipalign()<br/>Uses host-specific binary"]
        SIGN["build_tools.sign()<br/>Uses host-specific binary"]
        INSTALL["install_apk()<br/>Uses host-specific adb"]
    end
    
    subgraph "Runtime: Target Architecture Selection"
        PUSH_RESOURCES["copy_files()"]
        DETECT_TARGET["adb shell getprop ro.product.cpu.abi"]
        MAP_ABI["Map ABI to architecture key"]
        SELECT_GADGET["Select from gadget_files dict"]
        PUSH_GADGET["adb push to /data/local/tmp/"]
    end
    
    subgraph "Runtime: Injection"
        START_APP["start_app_on_device()"]
        JDWP_INJECT["JDWP injection"]
        LOAD_GADGET["System.load(libgadget.so)"]
    end
    
    START --> IMPORT_PLATFORM_TOOLS
    IMPORT_PLATFORM_TOOLS --> DETECT_HOST
    DETECT_HOST --> SELECT_HOST_BINS
    SELECT_HOST_BINS --> PATCH
    
    PATCH --> ZIPALIGN
    ZIPALIGN --> SIGN
    SIGN --> INSTALL
    
    INSTALL --> PUSH_RESOURCES
    PUSH_RESOURCES --> DETECT_TARGET
    DETECT_TARGET --> MAP_ABI
    MAP_ABI --> SELECT_GADGET
    SELECT_GADGET --> PUSH_GADGET
    
    PUSH_GADGET --> START_APP
    START_APP --> JDWP_INJECT
    JDWP_INJECT --> LOAD_GADGET
```

### Key Integration Points

**1. Import-Time Platform Selection**

Host platform detection occurs when Python imports the vendor modules. The selected binaries are then used consistently throughout the tool's execution:

- [android_unpinner/vendor/platform_tools/__init__.py:9-14]() - ADB binary selection
- Similar logic exists in `build_tools` module for other Android tools

**2. Runtime Architecture Detection**

Target architecture detection happens during the `copy_files()` phase, which is typically invoked by:
- The `all` command [android_unpinner/__main__.py:354]()
- The `push_resources` command [android_unpinner/__main__.py:403]()

**3. ADB Device Targeting**

The `adb()` wrapper function supports multi-device scenarios through the `--device` option:

[android_unpinner/vendor/platform_tools/__init__.py:17-32]()

The `set_device()` function [android_unpinner/vendor/platform_tools/__init__.py:35-38]() is called from the `--device` option callback [android_unpinner/__main__.py:313-315](), allowing users to specify which device to target when multiple devices are connected.

Sources: [android_unpinner/__main__.py:170-190](), [android_unpinner/__main__.py:313-324](), [android_unpinner/vendor/platform_tools/__init__.py:17-38]()

## Bundled Binary Versions

The tool bundles specific versions of all required components to ensure consistent behavior:

| Component | Version | Architectures | Purpose |
|-----------|---------|---------------|---------|
| Frida Gadget | 16.0.10 | arm, arm64, x86, x86_64 | Runtime instrumentation |
| ADB | Platform-specific | darwin, linux, win32 | Device communication |
| AAPT2 | Platform-specific | darwin, linux, win32 | APK resource analysis |
| Zipalign | Platform-specific | darwin, linux, win32 | APK optimization |
| APKSigner | Platform-specific | darwin, linux, win32 | APK signing |

The Frida version is explicitly defined in [android_unpinner/vendor/__init__.py:5]() as `frida_version = "16.0.10"`.

Sources: [android_unpinner/vendor/__init__.py:5-11]()

## Self-Contained Design Benefits

The comprehensive binary bundling strategy provides several advantages:

**No External Dependencies**: Users do not need to install the Android SDK, platform-tools, or build-tools packages. The tool works immediately after `pip install`.

**Consistent Behavior**: All users execute the same binary versions regardless of their system configuration, eliminating "works on my machine" issues.

**Version Control**: The tool can control exactly which versions of ADB and build tools are used, avoiding compatibility issues with newer or older SDK versions.

**Portability**: The package can be distributed as a single Python wheel that contains everything needed for operation on any supported platform.

**Offline Operation**: After installation, the tool can function without internet connectivity (aside from the initial `pip install`).

Sources: [android_unpinner/vendor/platform_tools/__init__.py:1-39](), [android_unpinner/vendor/__init__.py:1-14]()

## Platform-Specific Considerations

### Windows Considerations

Windows requires special handling due to its different executable conventions:

- Executables use `.exe` extension
- APKSigner uses `.bat` batch file instead of shell script
- Path separators may differ (handled automatically by Python's `pathlib`)

The code handles these differences transparently through the platform detection mechanism.

### macOS Considerations

macOS binaries require executable permissions, which must be preserved during packaging. The build system ensures these permissions are maintained in the distributed package.

### Linux Considerations

Linux is treated as the default platform for any `sys.platform` value other than `"win32"` or `"darwin"`, making it compatible with various Linux distributions and Unix-like systems.

Sources: [android_unpinner/vendor/platform_tools/__init__.py:9-14]()

## Testing Cross-Platform Support

To verify cross-platform functionality, the tool should be tested on:

1. **Host Platforms**: macOS, Linux (Ubuntu/Debian), Windows 10/11
2. **Target Architectures**: Physical ARM64 device, ARM32 device, x86/x86_64 emulators
3. **Cross-Combinations**: Each host platform should successfully target each device architecture

The architecture detection and binary selection logic ensures that a macOS developer can target an ARM64 device while a Windows developer can target an x86 emulator using identical commands.

Sources: [android_unpinner/__main__.py:176-190]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [android_unpinner/__init__.py](android_unpinner/__init__.py)
- [android_unpinner/vendor/build_tools/NOTICE.txt](android_unpinner/vendor/build_tools/NOTICE.txt)
- [pyproject.toml](pyproject.toml)

</details>



This page provides guidance for developers who want to contribute to or modify the android-unpinner codebase. It covers the project structure, development environment setup, build system, and contribution workflow.

For detailed information about the build and packaging system, see [Build and Packaging](#8.1). For licensing information about bundled components, see [Licensing](#8.2).

## Project Structure

The android-unpinner project follows a standard Python package structure with vendored dependencies bundled within the package distribution.

```mermaid
graph TB
    subgraph "Repository Root"
        PYPROJECT["pyproject.toml<br/>Build configuration"]
        MANIFEST["MANIFEST.in<br/>Package manifest"]
        GITIGNORE[".gitignore<br/>Git exclusions"]
        README["README.md"]
    end
    
    subgraph "Source Package: android_unpinner/"
        INIT["__init__.py<br/>Version: 1.0"]
        MAIN["__main__.py<br/>CLI entry point"]
        
        subgraph "Vendor Directory: vendor/"
            FRIDA_TOOLS["frida-tools/<br/>APK modification"]
            BUILD_TOOLS["build_tools/<br/>Android SDK tools"]
            PLATFORM_TOOLS["platform_tools/<br/>ADB binaries"]
            JDWPLIB["jdwplib.py<br/>JDWP client"]
            GADGET["frida_gadget/<br/>Native libraries"]
            SCRIPTS["scripts/<br/>Unpinning JavaScript"]
        end
    end
    
    PYPROJECT --> INIT
    MANIFEST --> VENDOR
    MAIN --> CLI["cli() function<br/>Entry point"]
```

**Sources:** [pyproject.toml:1-42](), [MANIFEST.in:1-2](), [android_unpinner/__init__.py:1-2]()

### Directory Layout

The codebase is organized into the following key directories:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `android_unpinner/` | Main Python package | `__init__.py`, `__main__.py` |
| `android_unpinner/vendor/` | Bundled third-party components | All vendored dependencies |
| `android_unpinner/vendor/frida-tools/` | APK modification utilities | `apk.py` |
| `android_unpinner/vendor/build_tools/` | Android SDK build tools | `aapt2`, `zipalign`, `apksigner` |
| `android_unpinner/vendor/platform_tools/` | ADB binaries | `adb` for darwin/linux/win32 |
| `android_unpinner/vendor/frida_gadget/` | Frida gadget binaries | `frida-gadget-*.so` for each architecture |
| `android_unpinner/vendor/scripts/` | Frida JavaScript scripts | `httptoolkit-unpinner.js` |

**Sources:** [MANIFEST.in:1-2]()

## Development Environment Setup

### Prerequisites

The project requires:
- **Python 3.10 or higher** as specified in [pyproject.toml:29]()
- **No external dependencies** beyond `rich-click>=1.9.0` for the CLI interface

### Installing for Development

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/mitmproxy/android-unpinner
cd android-unpinner

# Install in editable mode
pip install -e .
```

This installs the package in development mode, allowing you to modify the code without reinstalling. The entry points `android-unpinner` and `aup` will be available in your PATH.

**Sources:** [pyproject.toml:39-41]()

### Development Artifacts

The following files are generated during development and are excluded from version control:

| Pattern | Description |
|---------|-------------|
| `*.egg-info/` | Package metadata directory |
| `__pycache__/` | Python bytecode cache |
| `*.unpinned.apk` | Modified APK output files |
| `*.idsig` | APK signature verification files |
| `uv.lock` | UV package manager lock file |

**Sources:** [.gitignore:1-6]()

## Code Organization

### Entry Points

The CLI is exposed through two entry point aliases that both invoke the same function:

```mermaid
graph LR
    CMD1["android-unpinner<br/>command"] --> CLI
    CMD2["aup<br/>command"] --> CLI
    CLI["android_unpinner.__main__:cli<br/>Main CLI function"]
    
    CLI --> COMMANDS["Click command group<br/>Subcommands:<br/>all, install, patch_apks, etc."]
```

Both `android-unpinner` and `aup` commands are registered as console scripts pointing to `android_unpinner.__main__:cli`.

**Sources:** [pyproject.toml:39-41]()

### Package Metadata

The package version and metadata are defined in `pyproject.toml` and exposed through the top-level `__init__.py`:

- **Package name:** `android-unpinner`
- **Version:** `1.0` (defined in both [pyproject.toml:12]() and [android_unpinner/__init__.py:1]())
- **Author:** Maximilian Hils
- **License:** Not explicitly declared in project metadata

**Sources:** [pyproject.toml:5-12](), [android_unpinner/__init__.py:1-2]()

### Vendored Dependencies

The `vendor/` directory contains all third-party components bundled with the package. This vendoring strategy ensures the tool is fully self-contained and does not require users to install the Android SDK or Frida tools separately.

```mermaid
graph TB
    subgraph "Vendored Components"
        FT["frida-tools/apk.py<br/>APK modification logic"]
        BT["build_tools/<br/>aapt2, zipalign, apksigner<br/>Per-platform binaries"]
        PT["platform_tools/<br/>adb binaries<br/>darwin/linux/win32"]
        JD["jdwplib.py<br/>Custom JDWP client"]
        FG["frida_gadget/<br/>libgadget.so variants<br/>arm/arm64/x86/x86_64"]
        SC["scripts/<br/>JavaScript unpinning scripts"]
    end
    
    MAIN["__main__.py"] --> FT
    MAIN --> BT
    MAIN --> PT
    MAIN --> JD
    MAIN --> FG
    MAIN --> SC
```

The entire `vendor/` directory is included in the distribution via the `MANIFEST.in` graft directive.

**Sources:** [MANIFEST.in:1-2]()

## Build System

The project uses **hatchling** as the PEP 517 build backend, configured in `pyproject.toml`.

### Build Configuration

```mermaid
graph LR
    PYPROJECT["pyproject.toml<br/>[build-system]"] --> HATCHLING["hatchling.build<br/>Build backend"]
    PYPROJECT --> PROJECT["[project]<br/>Package metadata"]
    MANIFEST["MANIFEST.in"] --> INCLUDE["graft android_unpinner/vendor<br/>Include all vendor files"]
    
    HATCHLING --> WHEEL["Built wheel package"]
    INCLUDE --> WHEEL
    PROJECT --> WHEEL
```

**Key configuration sections:**

- **[build-system]**: Specifies `hatchling` as the build backend ([pyproject.toml:1-3]())
- **[project]**: Defines package metadata, dependencies, and entry points ([pyproject.toml:5-41]())
- **[project.scripts]**: Registers CLI entry points ([pyproject.toml:39-41]())

**Sources:** [pyproject.toml:1-42](), [MANIFEST.in:1-2]()

### Building the Package

To build distribution packages:

```bash
# Build wheel and source distribution
python -m build

# Output: dist/android_unpinner-1.0-py3-none-any.whl
#         dist/android_unpinner-1.0.tar.gz
```

The build process:
1. Reads configuration from `pyproject.toml`
2. Collects all Python source files in `android_unpinner/`
3. Includes all files under `android_unpinner/vendor/` via the graft directive
4. Generates package metadata
5. Creates wheel and source distribution archives

For more details on the build process and packaging, see [Build and Packaging](#8.1).

**Sources:** [pyproject.toml:1-3]()

## Contributing Guidelines

### Code Modification Workflow

When modifying the codebase:

1. **Identify the component** to modify based on the system architecture (see [Architecture](#3))
2. **Locate the relevant code:**
   - CLI commands: `__main__.py`
   - APK processing: `vendor/frida-tools/apk.py`
   - JDWP injection: `vendor/jdwplib.py`
   - Device communication: `vendor/platform_tools/`
   - Unpinning logic: `vendor/scripts/`

3. **Test changes:**
   - Install in development mode: `pip install -e .`
   - Test with real APKs and devices
   - Verify modified APKs function correctly

4. **Update documentation** if adding new features or changing behavior

### Dependency Management

The project has minimal external dependencies to maintain portability:

- **Runtime dependency:** Only `rich-click>=1.9.0` ([pyproject.toml:30-32]())
- **Vendored components:** All Android SDK tools, Frida components, and utility libraries are bundled

When adding new functionality, consider whether new dependencies are necessary or if vendoring is more appropriate for maintaining self-contained distribution.

**Sources:** [pyproject.toml:30-32]()

### Updating Vendored Components

To update vendored components:

1. **Frida Gadget binaries** (`vendor/frida_gadget/`):
   - Download from Frida releases for each architecture
   - Replace existing `.so` files

2. **Android Build Tools** (`vendor/build_tools/`):
   - Extract from Android SDK
   - Update for each platform (darwin/linux/win32)
   - Preserve licensing files ([vendor/build_tools/NOTICE.txt]())

3. **JavaScript scripts** (`vendor/scripts/`):
   - Update unpinning logic as certificate pinning techniques evolve
   - Test against various apps and frameworks

**Sources:** [MANIFEST.in:1-2](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

## Platform Compatibility

The package is designed to run on multiple host platforms and target multiple device architectures:

```mermaid
graph TB
    subgraph "Host Platforms"
        MAC["macOS<br/>darwin binaries"]
        LIN["Linux<br/>linux binaries"]
        WIN["Windows<br/>win32 binaries"]
    end
    
    subgraph "Target Architectures"
        ARM32["ARM 32-bit<br/>frida-gadget-arm.so"]
        ARM64["ARM 64-bit<br/>frida-gadget-arm64.so"]
        X86["x86 32-bit<br/>frida-gadget-x86.so"]
        X8664["x86_64<br/>frida-gadget-x86_64.so"]
    end
    
    MAC --> ARM32
    MAC --> ARM64
    MAC --> X86
    MAC --> X8664
    
    LIN --> ARM32
    LIN --> ARM64
    LIN --> X86
    LIN --> X8664
    
    WIN --> ARM32
    WIN --> ARM64
    WIN --> X86
    WIN --> X8664
```

Platform-specific binaries are selected at runtime based on `sys.platform` detection.

**Sources:** [pyproject.toml:16-18]()

## Version Management

The package version is defined in two locations and must be kept in sync:

1. **pyproject.toml:** `version = "1.0"` ([pyproject.toml:12]())
2. **__init__.py:** `__version__ = "1.0"` ([android_unpinner/__init__.py:1]())

When releasing a new version, update both files to maintain consistency.

**Sources:** [pyproject.toml:12](), [android_unpinner/__init__.py:1-2]()

## Project URLs

The project maintains the following official URLs:

| Resource | URL |
|----------|-----|
| Source Code | `https://github.com/mitmproxy/android-unpinner` |
| Documentation | `https://github.com/mitmproxy/android-unpinner` |
| Issue Tracker | `https://github.com/mitmproxy/android-unpinner/issues` |

**Sources:** [pyproject.toml:34-37]()

## Testing Considerations

While the repository does not include a formal test suite, contributors should manually test changes against:

1. **Various APK types:** Regular APKs, split APKs, XAPKs
2. **Different Android versions:** Test across API levels
3. **Multiple device architectures:** ARM, ARM64, x86, x86_64
4. **Pinning implementations:** Various certificate pinning libraries and techniques

Test outputs (modified APKs) are automatically excluded from version control via `.gitignore`.

**Sources:** [.gitignore:3-4]()

## Licensing

The project includes multiple third-party components with different licenses. All license notices are preserved in the `vendor/` directory.

For comprehensive licensing information about all bundled components, see [Licensing](#8.2).

**Sources:** [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the build system, packaging configuration, and distribution mechanism for android-unpinner. It covers how the project uses hatchling to build distributable packages, how vendored dependencies are included, and how the CLI entry points are configured.

For information about the vendored dependencies themselves, see [Vendor Dependencies](#6). For details on how to contribute to the project, see [Development & Contributing](#8).

---

## Overview

The android-unpinner project uses a modern Python packaging setup based on PEP 517/518 standards. The build system is defined in [pyproject.toml:1-42]() and uses `hatchling` as the build backend. The package includes all necessary binary dependencies (ADB, build tools, Frida gadgets) by vendoring them in the distribution, making the tool self-contained and requiring no external SDK installations.

Sources: [pyproject.toml:1-42]()

---

## Build System Architecture

The project uses **hatchling** as its build backend, which is a modern, standards-compliant build system that implements PEP 517 and PEP 660.

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>[build-system]"]
        MANIFEST["MANIFEST.in<br/>Package contents"]
    end
    
    subgraph "Build Backend"
        HATCHLING["hatchling.build<br/>PEP 517 backend"]
        BUILDER["Build Process"]
    end
    
    subgraph "Source Files"
        PY_CODE["Python Source<br/>android_unpinner/*.py"]
        VENDOR["Vendored Dependencies<br/>android_unpinner/vendor/*"]
    end
    
    subgraph "Distribution"
        WHEEL["Wheel Package<br/>*.whl"]
        SDIST["Source Distribution<br/>*.tar.gz"]
    end
    
    PYPROJECT --> HATCHLING
    MANIFEST --> HATCHLING
    HATCHLING --> BUILDER
    PY_CODE --> BUILDER
    VENDOR --> BUILDER
    BUILDER --> WHEEL
    BUILDER --> SDIST
```

**Build System Configuration**

The build system is configured at the top of [pyproject.toml:1-3]():

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `requires` | `["hatchling"]` | Declares hatchling as the build dependency |
| `build-backend` | `"hatchling.build"` | Specifies the PEP 517 build backend module |

This configuration allows standard build tools (`pip`, `build`, etc.) to automatically build the package without needing a `setup.py` file.

Sources: [pyproject.toml:1-3]()

---

## Project Metadata

The project metadata is defined in the `[project]` section of [pyproject.toml:5-32]():

```mermaid
graph LR
    subgraph "Project Identity"
        NAME["name: android-unpinner"]
        VERSION["version: 1.0"]
        AUTHORS["authors:<br/>Maximilian Hils"]
    end
    
    subgraph "Description & URLs"
        DESC["description:<br/>Android Certificate Pinning Unpinner"]
        REPO["url:<br/>github.com/mitmproxy/android-unpinner"]
        README["readme: README.md"]
    end
    
    subgraph "Requirements"
        PYTHON["requires-python:<br/>>=3.10"]
        DEPS["dependencies:<br/>rich-click>=1.9.0"]
    end
    
    subgraph "Classification"
        CLASSIFIERS["classifiers:<br/>- Development Status<br/>- Operating Systems<br/>- Programming Language<br/>- Topics"]
    end
    
    NAME --> WHEEL_NAME["Package Name<br/>android-unpinner"]
    VERSION --> WHEEL_VERSION["Package Version<br/>1.0"]
    PYTHON --> INSTALL_CHECK["Installation Validation"]
    DEPS --> INSTALL_DEPS["Runtime Dependencies"]
```

**Key Metadata Fields**

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"android-unpinner"` | PyPI package name |
| `version` | `"1.0"` | Current version number |
| `requires-python` | `">=3.10"` | Minimum Python version requirement |
| `dependencies` | `["rich-click>=1.9.0"]` | Runtime dependencies (only one!) |

The project has minimal external dependencies, requiring only `rich-click` for enhanced CLI formatting. All other dependencies (ADB, build tools, Frida components) are vendored.

Sources: [pyproject.toml:5-32]()

---

## Platform and Operating System Support

The package declares broad platform support through its classifiers [pyproject.toml:13-27]():

```mermaid
graph TB
    subgraph "Host Platforms"
        MAC["Operating System :: MacOS"]
        POSIX["Operating System :: POSIX"]
        WIN["Operating System :: Microsoft :: Windows"]
    end
    
    subgraph "Target Environments"
        CONSOLE["Environment :: Console"]
        DEV["Intended Audience :: Developers"]
    end
    
    subgraph "Technical Areas"
        SEC["Topic :: Security"]
        HTTP["Topic :: Internet :: WWW/HTTP"]
        PROXY["Topic :: Internet :: Proxy Servers"]
        NET["Topic :: System :: Networking :: Monitoring"]
        TEST["Topic :: Software Development :: Testing"]
    end
    
    MAC --> BINARY_SELECT["Platform-Specific<br/>Binary Selection"]
    POSIX --> BINARY_SELECT
    WIN --> BINARY_SELECT
    
    BINARY_SELECT --> ADB_MAC["vendor/platform_tools/darwin/adb"]
    BINARY_SELECT --> ADB_LINUX["vendor/platform_tools/linux/adb"]
    BINARY_SELECT --> ADB_WIN["vendor/platform_tools/win32/adb.exe"]
```

**Classifier Categories**

The [pyproject.toml:13-27]() classifiers serve multiple purposes:

- **Development Status**: `5 - Production/Stable` indicates the tool is ready for production use
- **Operating Systems**: Declares support for macOS, POSIX (Linux/Unix), and Windows
- **Environment**: Console application
- **Language**: Python 3.10+ with type hints (`Typing :: Typed`)
- **Topic Areas**: Security, HTTP, proxies, network monitoring, and testing

Sources: [pyproject.toml:13-27]()

---

## CLI Entry Points

The package defines two CLI entry points in [pyproject.toml:39-41]():

```mermaid
graph LR
    subgraph "Entry Point Configuration"
        SCRIPTS["[project.scripts]"]
    end
    
    subgraph "Command Names"
        FULL["android-unpinner"]
        SHORT["aup"]
    end
    
    subgraph "Python Module"
        MODULE["android_unpinner.__main__"]
        FUNCTION["cli()"]
    end
    
    SCRIPTS --> FULL
    SCRIPTS --> SHORT
    FULL --> MODULE
    SHORT --> MODULE
    MODULE --> FUNCTION
    
    subgraph "Shell Commands"
        CMD1["$ android-unpinner all app.apk"]
        CMD2["$ aup all app.apk"]
    end
    
    FULL --> CMD1
    SHORT --> CMD2
```

**Entry Point Mapping**

| Command | Module Path | Description |
|---------|-------------|-------------|
| `android-unpinner` | `android_unpinner.__main__:cli` | Full command name |
| `aup` | `android_unpinner.__main__:cli` | Shortened alias for convenience |

Both commands invoke the same `cli()` function from `android_unpinner.__main__`. The shortened `aup` command provides a convenient alias for frequent use. When the package is installed, both commands become available in the user's PATH.

Sources: [pyproject.toml:39-41]()

---

## Package Contents and Vendored Dependencies

The package includes all vendored dependencies through the `MANIFEST.in` file:

**MANIFEST.in Configuration**

[MANIFEST.in:1]() contains a single directive:

```
graft android_unpinner/vendor
```

The `graft` command recursively includes all files and subdirectories within the `android_unpinner/vendor` directory in the distribution package.

```mermaid
graph TB
    subgraph "Source Repository"
        MANIFEST["MANIFEST.in<br/>'graft android_unpinner/vendor'"]
        VENDOR_DIR["android_unpinner/vendor/"]
    end
    
    subgraph "Vendored Components"
        PLATFORM["platform_tools/<br/>ADB binaries"]
        BUILD["build_tools/<br/>Android SDK tools"]
        FRIDA_TOOLS["frida_tools/<br/>APK modification"]
        FRIDA["frida/<br/>Gadget binaries"]
        JDWP["jdwplib.py<br/>JDWP client"]
        SCRIPTS["httptoolkit-unpinner.js<br/>Unpinning scripts"]
        CONFIGS["gadget configs<br/>keystores"]
    end
    
    subgraph "Distribution Package"
        WHEEL_CONTENTS["Wheel Contents:<br/>- Python code<br/>- All vendor files<br/>- Metadata"]
    end
    
    MANIFEST --> VENDOR_DIR
    VENDOR_DIR --> PLATFORM
    VENDOR_DIR --> BUILD
    VENDOR_DIR --> FRIDA_TOOLS
    VENDOR_DIR --> FRIDA
    VENDOR_DIR --> JDWP
    VENDOR_DIR --> SCRIPTS
    VENDOR_DIR --> CONFIGS
    
    PLATFORM --> WHEEL_CONTENTS
    BUILD --> WHEEL_CONTENTS
    FRIDA_TOOLS --> WHEEL_CONTENTS
    FRIDA --> WHEEL_CONTENTS
    JDWP --> WHEEL_CONTENTS
    SCRIPTS --> WHEEL_CONTENTS
    CONFIGS --> WHEEL_CONTENTS
```

**Why Vendoring?**

The vendoring strategy ensures:

1. **Self-Contained Distribution**: Users don't need to install Android SDK, ADB, or other tools separately
2. **Version Consistency**: Ensures specific versions of tools are used across all installations
3. **Cross-Platform Support**: Includes platform-specific binaries for macOS, Linux, and Windows
4. **Architecture Support**: Bundles Frida gadget binaries for ARM, ARM64, x86, and x86_64
5. **Offline Installation**: Package can be installed and used without downloading additional components

The vendor directory structure includes:
- `platform_tools/`: ADB binaries for darwin, linux, win32
- `build_tools/`: aapt2, zipalign, apksigner for all platforms
- `frida/`: Frida gadget `.so` files for all architectures
- `frida_tools/`: Modified frida-tools APK manipulation code
- `jdwplib.py`: Custom JDWP protocol implementation
- JavaScript scripts and configuration files

Sources: [MANIFEST.in:1]()

---

## Build and Installation Workflow

The complete build and installation process follows this workflow:

```mermaid
flowchart TD
    START["Developer:<br/>Prepare Release"] --> BUILD_CMD["Run:<br/>python -m build"]
    
    BUILD_CMD --> HATCH_INIT["hatchling.build<br/>Initialize"]
    
    HATCH_INIT --> READ_CONFIG["Read pyproject.toml<br/>Extract metadata"]
    
    READ_CONFIG --> READ_MANIFEST["Read MANIFEST.in<br/>Identify files to include"]
    
    READ_MANIFEST --> COLLECT["Collect Files:<br/>- Python source<br/>- android_unpinner/vendor/*<br/>- README.md"]
    
    COLLECT --> BUILD_WHEEL["Build Wheel:<br/>android_unpinner-1.0-py3-none-any.whl"]
    
    COLLECT --> BUILD_SDIST["Build Source Dist:<br/>android_unpinner-1.0.tar.gz"]
    
    BUILD_WHEEL --> DIST_DIR["Output to:<br/>dist/"]
    BUILD_SDIST --> DIST_DIR
    
    DIST_DIR --> PUBLISH["Upload to PyPI:<br/>twine upload"]
    
    PUBLISH --> PYPI["PyPI Repository"]
    
    PYPI --> USER_INSTALL["User:<br/>pip install android-unpinner"]
    
    USER_INSTALL --> DOWNLOAD["Download from PyPI"]
    
    DOWNLOAD --> EXTRACT["Extract Package:<br/>- Install Python code<br/>- Install vendor files<br/>- Create entry points"]
    
    EXTRACT --> VERIFY["Verify:<br/>- Python >=3.10<br/>- Install rich-click"]
    
    VERIFY --> COMPLETE["Installation Complete:<br/>android-unpinner and aup<br/>commands available"]
```

**Build Commands**

To build the package locally:

```bash
# Install build tool
pip install build

# Build wheel and source distribution
python -m build

# Output in dist/:
# - android_unpinner-1.0-py3-none-any.whl
# - android_unpinner-1.0.tar.gz
```

**Installation Methods**

| Method | Command | Use Case |
|--------|---------|----------|
| From PyPI | `pip install android-unpinner` | Production installation |
| From Source | `pip install .` | Development from local checkout |
| Editable | `pip install -e .` | Development with live code changes |
| From Wheel | `pip install android_unpinner-1.0-py3-none-any.whl` | Offline or specific version |

Sources: [pyproject.toml:1-42](), [MANIFEST.in:1]()

---

## Package Distribution Details

**Wheel Package Structure**

The built wheel (`android_unpinner-1.0-py3-none-any.whl`) contains:

| Component | Path in Wheel | Description |
|-----------|---------------|-------------|
| Python Code | `android_unpinner/` | Main package code |
| Vendored ADB | `android_unpinner/vendor/platform_tools/` | Platform-specific ADB binaries |
| Vendored Build Tools | `android_unpinner/vendor/build_tools/` | Android SDK build tools |
| Frida Gadgets | `android_unpinner/vendor/frida/` | Architecture-specific Frida libraries |
| Frida Tools | `android_unpinner/vendor/frida_tools/` | APK modification code |
| JDWP Client | `android_unpinner/vendor/jdwplib.py` | Custom JDWP implementation |
| Scripts | `android_unpinner/vendor/*.js` | Unpinning JavaScript code |
| Metadata | `android_unpinner-1.0.dist-info/` | Package metadata and entry points |

**Universal Wheel**

The wheel filename `android_unpinner-1.0-py3-none-any.whl` indicates:
- `py3`: Compatible with Python 3.x
- `none`: No ABI-specific compiled extensions
- `any`: Works on any platform (platform-specific binaries are selected at runtime)

This is a "universal" wheel that works across all platforms because the platform-specific logic happens at runtime through the vendored binary selection mechanism (see [Cross-Platform Support](#7)).

**Package Size Considerations**

The package is relatively large due to bundled binaries:
- ADB binaries for 3 platforms (~2-3 MB each)
- Build tools for 3 platforms (~10-15 MB each)
- Frida gadget for 4 architectures (~20-30 MB each)
- Total package size: approximately 150-200 MB

This trade-off prioritizes ease of installation over package size, eliminating the need for users to download and configure external dependencies.

Sources: [pyproject.toml:1-42](), [MANIFEST.in:1]()

---

## Development Installation

For development work, install the package in editable mode:

```bash
# Clone repository
git clone https://github.com/mitmproxy/android-unpinner.git
cd android-unpinner

# Install in editable mode
pip install -e .

# Now code changes are immediately reflected
# without reinstalling
```

In editable mode, the `android-unpinner` and `aup` commands execute code directly from the source directory, making development iteration faster.

**Verification**

After installation, verify the setup:

```bash
# Check command availability
which android-unpinner
which aup

# Verify version
android-unpinner --version

# Test help output
android-unpinner --help
```

Sources: [pyproject.toml:1-42]()

---

## Build System Dependencies

The build process requires minimal dependencies:

```mermaid
graph TB
    subgraph "Build Time"
        HATCHLING["hatchling<br/>(build backend)"]
        BUILD_PKG["build<br/>(optional: CLI tool)"]
    end
    
    subgraph "Runtime"
        RICH_CLICK["rich-click>=1.9.0<br/>(only dependency)"]
    end
    
    subgraph "Vendored (Bundled)"
        NO_DEPS["No External Dependencies:<br/>- ADB (bundled)<br/>- Build tools (bundled)<br/>- Frida gadget (bundled)<br/>- Frida tools (bundled)<br/>- JDWP client (bundled)"]
    end
    
    HATCHLING --> WHEEL["Build Wheel"]
    BUILD_PKG --> WHEEL
    WHEEL --> INSTALL["pip install"]
    INSTALL --> RICH_CLICK
    RICH_CLICK --> RUNTIME["Runtime Execution"]
    NO_DEPS --> RUNTIME
```

**Dependency Philosophy**

The project intentionally minimizes external dependencies:
- **Build Time**: Only hatchling (declared in `[build-system]`)
- **Runtime**: Only rich-click (declared in `dependencies`)
- **Everything Else**: Vendored to ensure consistency

This approach provides:
1. **Reliability**: No dependency conflicts with other packages
2. **Portability**: Works identically on all systems
3. **Simplicity**: No complex dependency resolution
4. **Offline Capability**: Can be installed and run offline after initial download

Sources: [pyproject.toml:1-32]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [android_unpinner/__init__.py](android_unpinner/__init__.py)
- [android_unpinner/vendor/build_tools/NOTICE.txt](android_unpinner/vendor/build_tools/NOTICE.txt)
- [android_unpinner/vendor/platform_tools/NOTICE.txt](android_unpinner/vendor/platform_tools/NOTICE.txt)

</details>



This page documents all third-party licenses for components bundled with android-unpinner. The project vendors multiple Android SDK tools, Frida components, and unpinning scripts to provide a self-contained installation requiring no external dependencies. Each bundled component carries its own license that users and distributors must comply with.

For technical details about these components and their integration, see [Vendor Dependencies](#6).

## License Overview

android-unpinner bundles binary and source components from multiple upstream projects, each with distinct licensing terms. All bundled licenses are permissive open-source licenses that allow redistribution in both source and binary forms.

```mermaid
graph TD
    UNPINNER["android-unpinner Project"]
    
    subgraph "Platform Tools - Apache 2.0"
        ADB_DARWIN["android_unpinner/vendor/platform_tools/darwin/adb"]
        ADB_LINUX["android_unpinner/vendor/platform_tools/linux/adb"]
        ADB_WIN32["android_unpinner/vendor/platform_tools/win32/adb.exe"]
        ADB_NOTICE["NOTICE.txt"]
    end
    
    subgraph "Build Tools - Multiple Licenses"
        AAPT2["aapt2"]
        ZIPALIGN["zipalign"]
        APKSIGNER["apksigner"]
        BUILD_NOTICE["NOTICE.txt"]
    end
    
    subgraph "Frida Components"
        GADGET_ARM["frida-gadget-arm.so"]
        GADGET_ARM64["frida-gadget-arm64.so"]
        GADGET_X86["frida-gadget-x86.so"]
        GADGET_X86_64["frida-gadget-x86_64.so"]
    end
    
    subgraph "Unpinning Scripts"
        HTTPTOOLKIT["httptoolkit-unpinner.js"]
    end
    
    UNPINNER --> ADB_DARWIN
    UNPINNER --> ADB_LINUX
    UNPINNER --> ADB_WIN32
    UNPINNER --> AAPT2
    UNPINNER --> ZIPALIGN
    UNPINNER --> APKSIGNER
    UNPINNER --> GADGET_ARM
    UNPINNER --> GADGET_ARM64
    UNPINNER --> GADGET_X86
    UNPINNER --> GADGET_X86_64
    UNPINNER --> HTTPTOOLKIT
    
    ADB_NOTICE -.documents.- ADB_DARWIN
    ADB_NOTICE -.documents.- ADB_LINUX
    ADB_NOTICE -.documents.- ADB_WIN32
    BUILD_NOTICE -.documents.- AAPT2
    BUILD_NOTICE -.documents.- ZIPALIGN
    BUILD_NOTICE -.documents.- APKSIGNER
```

**Diagram: Bundled Components and License Documentation Structure**

Sources: [android_unpinner/vendor/platform_tools/NOTICE.txt:1-10](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

## Third-Party Component Licenses

The following table summarizes all bundled third-party components and their licenses:

| Component | Location | License(s) | Notice File |
|-----------|----------|------------|-------------|
| **Android Platform Tools (ADB)** | `android_unpinner/vendor/platform_tools/{darwin,linux,win32}/` | Apache 2.0, MIT, BSD | [platform_tools/NOTICE.txt]() |
| **Android Build Tools** | `android_unpinner/vendor/build_tools/{darwin,linux,win32}/` | Apache 2.0, LGPL 2.1, GPL 2.0, BSD, MIT, CPL 1.0 | [build_tools/NOTICE.txt]() |
| **Frida Gadget** | `android_unpinner/vendor/frida/` | wxWindows Library Licence | (Frida project) |
| **httptoolkit-unpinner.js** | `android_unpinner/vendor/frida/scripts/` | AGPL 3.0 | (HTTP Toolkit project) |
| **frida-tools APK module** | `android_unpinner/vendor/frida-tools/` | wxWindows Library Licence | (Frida project) |

Sources: [android_unpinner/vendor/platform_tools/NOTICE.txt:1-10](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

## Android Platform Tools License

The Android Platform Tools (ADB binaries) are licensed under **Apache License 2.0** with additional components under **MIT** and **BSD** licenses.

```mermaid
graph LR
    NOTICE["platform_tools/NOTICE.txt"]
    
    subgraph "Apache 2.0 Components"
        ANDROID["Android Platform Tools"]
        ADB["ADB Binary"]
    end
    
    subgraph "MIT Licensed"
        BORINGSSL["BoringSSL"]
        BROTLI["Brotli"]
    end
    
    subgraph "BSD Licensed"
        CHROMIUM["Chromium Components"]
        OPENBSD["OpenBSD Code"]
    end
    
    NOTICE -->|"Lines 1-206"| ANDROID
    NOTICE -->|"Lines 208-229"| MIT_SECTION["MIT License Text"]
    NOTICE -->|"Lines 232-253"| BSD_SECTION["BSD License Text"]
    NOTICE -->|"Lines 322-573"| BORINGSSL
    NOTICE -->|"Lines 575-593"| BROTLI
    
    ANDROID --> ADB
    MIT_SECTION --> BORINGSSL
    MIT_SECTION --> BROTLI
    BSD_SECTION --> CHROMIUM
    BSD_SECTION --> OPENBSD
```

**Diagram: Platform Tools License Components**

### Key License Details

**Apache License 2.0** - Main license for ADB and Android components:
- Copyright: The Android Open Source Project
- Permits: Commercial use, modification, distribution, patent use
- Requires: License and copyright notice, state changes
- Full text: [platform_tools/NOTICE.txt:6-206]()

**MIT License** - For BoringSSL and other dependencies:
- Copyright: Multiple contributors including Google Inc.
- Permits: Unrestricted use, modification, distribution
- Requires: Copyright notice in all copies
- Full text: [platform_tools/NOTICE.txt:208-229]()

**BSD Licenses** - Various 2-clause and 3-clause BSD licenses:
- Used for OpenBSD code, Chromium components
- Permits: Redistribution with copyright notice
- Full text: [platform_tools/NOTICE.txt:232-253]()

Sources: [android_unpinner/vendor/platform_tools/NOTICE.txt:1-800]()

## Android Build Tools Licenses

The Android Build Tools bundle includes `aapt2`, `zipalign`, and `apksigner`, which incorporate code under multiple licenses:

```mermaid
graph TD
    BUILD_NOTICE["build_tools/NOTICE.txt"]
    
    subgraph "Copyleft Licenses"
        GPL2["GNU GPL 2.0"]
        LGPL21["GNU LGPL 2.1"]
        CPL["Common Public License 1.0"]
    end
    
    subgraph "Permissive Licenses"
        APACHE["Apache 2.0"]
        BSD_LIC["BSD Licenses"]
        MIT_LIC["MIT License"]
        ICU["ICU License"]
    end
    
    subgraph "Components"
        MKSDCARD["mksdcard"]
        JARS["Framework JARs"]
        NATIVE_LIBS["Native Libraries"]
        JFREECHART["JFreeChart/JCommon"]
        ICU_DATA["ICU Data"]
    end
    
    BUILD_NOTICE --> GPL2
    BUILD_NOTICE --> LGPL21
    BUILD_NOTICE --> CPL
    BUILD_NOTICE --> APACHE
    BUILD_NOTICE --> BSD_LIC
    BUILD_NOTICE --> MIT_LIC
    BUILD_NOTICE --> ICU
    
    APACHE --> MKSDCARD
    APACHE --> JARS
    APACHE --> NATIVE_LIBS
    LGPL21 --> JFREECHART
    ICU --> ICU_DATA
    CPL --> JARS
```

**Diagram: Build Tools License Hierarchy**

### License Breakdown by Component

**mksdcard** - [build_tools/NOTICE.txt:1-28]()
- License: BSD 3-Clause
- Copyright: The Android Open Source Project

**Framework JARs** (conscrypt, core-hostdex, etc.) - [build_tools/NOTICE.txt:32-65]()
- License: Apache License 2.0
- Includes: Android Code, Apache Harmony components
- Notice requirements: Must preserve NOTICE file

**JUnit (JFreeChart/JCommon)** - [build_tools/NOTICE.txt:109-346]()
- License: Common Public License 1.0 (CPL)
- Note: CPL is OSI-approved but has some distribution requirements

**JFreeChart Libraries** - [build_tools/NOTICE.txt:527-1028]()
- License: GNU Lesser General Public License (LGPL) 2.1
- Important: LGPL requires providing source or object files for relinking
- Location: `/framework/jcommon-1.0.12.jar`, `/framework/jfreechart-1.0.9-swt.jar`

**ICU Data** - [build_tools/NOTICE.txt:422-490]()
- License: ICU License (permissive, similar to MIT)
- Location: `/usr/icu/icudt51l.dat`

Sources: [android_unpinner/vendor/build_tools/NOTICE.txt:1-2700]()

## Frida Component Licenses

Frida Gadget binaries and the frida-tools APK modification module are licensed under the **wxWindows Library Licence**, which is LGPL with an exception allowing static linking.

### Frida Gadget Binaries

The four architecture-specific gadget binaries are covered by Frida's wxWindows Library Licence:

| Binary | Architecture | Path |
|--------|--------------|------|
| `libgadget.so` (arm) | ARM 32-bit | `vendor/frida/frida-gadget-arm.so` |
| `libgadget.so` (arm64) | ARM 64-bit | `vendor/frida/frida-gadget-arm64.so` |
| `libgadget.so` (x86) | x86 32-bit | `vendor/frida/frida-gadget-x86.so` |
| `libgadget.so` (x86_64) | x86 64-bit | `vendor/frida/frida-gadget-x86_64.so` |

**License Summary:**
- Base: LGPL 2.0 or later
- Exception: Allows linking into non-free programs without GPL restrictions
- Source: Frida project (https://frida.re/)
- Requires: Attribution and license notice

### frida-tools APK Module

The APK modification code vendored from frida-tools:
- Path: `android_unpinner/vendor/frida-tools/apk.py`
- License: wxWindows Library Licence (LGPL with exception)
- Purpose: Binary manipulation of AndroidManifest.xml

Sources: Based on Frida project documentation (no NOTICE file included in repository for Frida components)

## HTTP Toolkit Unpinner Script License

The `httptoolkit-unpinner.js` script is licensed under **GNU Affero General Public License v3.0 (AGPL-3.0)**.

### AGPL-3.0 Key Requirements

The AGPL-3.0 is a strong copyleft license with network use provisions:

```mermaid
graph TD
    SCRIPT["httptoolkit-unpinner.js"]
    AGPL["AGPL 3.0 License"]
    
    subgraph "License Requirements"
        SOURCE["Provide Source Code"]
        NETWORK["Network Use = Distribution"]
        COPYLEFT["Derivative Works Must Be AGPL"]
        NOTICE["Preserve Copyright Notices"]
    end
    
    subgraph "How android-unpinner Uses It"
        UNMODIFIED["Script Used Unmodified"]
        SEPARATE["Not Linked to Main Code"]
        RUNTIME["Loaded at Runtime by Frida"]
    end
    
    SCRIPT --> AGPL
    AGPL --> SOURCE
    AGPL --> NETWORK
    AGPL --> COPYLEFT
    AGPL --> NOTICE
    
    SCRIPT --> UNMODIFIED
    SCRIPT --> SEPARATE
    SCRIPT --> RUNTIME
```

**Diagram: AGPL Script Integration Model**

### Compliance Notes

**Current Usage:**
- Script is included unmodified from HTTP Toolkit project
- Executed independently by Frida in target application process
- Not linked or compiled with android-unpinner code
- Distribution includes the script in source form (JavaScript)

**Attribution Requirements:**
- Copyright: HTTP Toolkit (Tim Perry)
- License: AGPL-3.0
- Source: https://github.com/httptoolkit/frida-interception-and-unpinning

**Important:** If you modify `httptoolkit-unpinner.js`, any derivative work must also be licensed under AGPL-3.0 and its source must be made available.

Sources: Based on HTTP Toolkit project licensing (script file comments should contain license header)

## License Compliance Guide

### For Users

When using android-unpinner, you automatically comply with all bundled licenses because:

1. **No Source Distribution Required** - Using the tool doesn't trigger distribution obligations
2. **All Components Are Permissive** - No GPL contamination for your applications
3. **AGPL Script Is Separate** - The unpinning script runs independently in target app

### For Distributors

If you redistribute android-unpinner or create derivative works:

**✓ Required Actions:**

1. **Include NOTICE Files**
   - Keep [platform_tools/NOTICE.txt]() with ADB binaries
   - Keep [build_tools/NOTICE.txt]() with build tools
   - Preserve copyright notices in source files

2. **LGPL Components (JFreeChart)**
   - Provide option to relink with modified library versions
   - Or include complete source code for LGPL components
   - See [build_tools/NOTICE.txt:527-1028]()

3. **AGPL Script**
   - Provide source code for `httptoolkit-unpinner.js` (already JavaScript source)
   - If modified, publish modified source under AGPL-3.0

4. **Apache 2.0 Components**
   - Include copy of Apache 2.0 license text
   - Preserve all NOTICE file contents
   - State any changes made to files

**✗ Prohibited Actions:**

1. Remove or obscure copyright notices
2. Claim original authorship of bundled components
3. Use component authors' names to endorse derivatives (without permission)
4. Modify LGPL components without providing source/relinking capability

### For Developers/Contributors

When modifying android-unpinner code:

**Python Code (Main Project):**
- Check project root LICENSE file for main license (likely MIT or Apache 2.0)
- Your contributions will be under same license

**Vendored Components:**
- Do not modify vendored binaries (ADB, build tools, Frida gadgets)
- If updating versions, ensure new versions maintain compatible licenses
- Modifications to `httptoolkit-unpinner.js` must be AGPL-3.0

**Adding New Dependencies:**
- Verify license compatibility before vendoring
- Add license information to this documentation
- Include NOTICE files if required by license

Sources: [android_unpinner/vendor/platform_tools/NOTICE.txt:1-800](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-2700]()

## License File Locations

All license files are bundled within the package structure:

```mermaid
graph TD
    ROOT["android_unpinner/"]
    
    VENDOR["vendor/"]
    
    PLATFORM["platform_tools/"]
    PLATFORM_NOTICE["NOTICE.txt"]
    PLATFORM_BINS["darwin/linux/win32/"]
    
    BUILD["build_tools/"]
    BUILD_NOTICE["NOTICE.txt"]
    BUILD_BINS["darwin/linux/win32/"]
    
    FRIDA["frida/"]
    GADGETS["frida-gadget-*.so"]
    SCRIPTS["scripts/"]
    UNPINNER["httptoolkit-unpinner.js"]
    
    ROOT --> VENDOR
    VENDOR --> PLATFORM
    VENDOR --> BUILD
    VENDOR --> FRIDA
    
    PLATFORM --> PLATFORM_NOTICE
    PLATFORM --> PLATFORM_BINS
    
    BUILD --> BUILD_NOTICE
    BUILD --> BUILD_BINS
    
    FRIDA --> GADGETS
    FRIDA --> SCRIPTS
    SCRIPTS --> UNPINNER
    
    style PLATFORM_NOTICE fill:#f9f9f9
    style BUILD_NOTICE fill:#f9f9f9
```

**Diagram: License Documentation in Package Structure**

### Accessing License Files

**Platform Tools (ADB) License:**
```python
# Programmatic access (if needed)
from pathlib import Path
import android_unpinner.vendor.platform_tools

platform_tools_dir = Path(android_unpinner.vendor.platform_tools.__file__).parent
notice_file = platform_tools_dir / "NOTICE.txt"
```

**Build Tools License:**
```python
# Programmatic access (if needed)
from pathlib import Path
import android_unpinner.vendor.build_tools

build_tools_dir = Path(android_unpinner.vendor.build_tools.__file__).parent
notice_file = build_tools_dir / "NOTICE.txt"
```

**Installed Package:**
When installed via pip, all NOTICE files are included in the package data:
- `site-packages/android_unpinner/vendor/platform_tools/NOTICE.txt`
- `site-packages/android_unpinner/vendor/build_tools/NOTICE.txt`

Sources: Package structure follows Python packaging best practices

## Summary of License Obligations

The following table provides a quick reference for each license type and its key obligations:

| License | Components | Commercial Use | Modification | Distribution | Source Code | Copyleft |
|---------|-----------|----------------|--------------|--------------|-------------|----------|
| **Apache 2.0** | ADB, Build Tools Core | ✓ Yes | ✓ Yes | ✓ Yes | Notice only | No |
| **MIT** | BoringSSL, Brotli | ✓ Yes | ✓ Yes | ✓ Yes | Notice only | No |
| **BSD** | Various Android components | ✓ Yes | ✓ Yes | ✓ Yes | Notice only | No |
| **LGPL 2.1** | JFreeChart, JCommon | ✓ Yes | ✓ Yes | ✓ Yes | Must provide | Weak (library only) |
| **wxWindows** | Frida Gadget, frida-tools | ✓ Yes | ✓ Yes | ✓ Yes | Attribution | No (exception granted) |
| **AGPL 3.0** | httptoolkit-unpinner.js | ✓ Yes | ✓ Yes | ✓ Yes | Must provide | Strong (network use) |

**Legend:**
- **Copyleft**: Whether derivative works must use same license
- **Source Code**: Whether source must be provided with distribution
- **Notice only**: Copyright/license notice required, but not full source

## References

### Official License Texts

The complete, authoritative license texts for all bundled components are included in the following files:

1. **Apache License 2.0**
   - [android_unpinner/vendor/platform_tools/NOTICE.txt:6-206]()
   - [android_unpinner/vendor/build_tools/NOTICE.txt:1271-1446]()

2. **GNU LGPL 2.1**
   - [android_unpinner/vendor/build_tools/NOTICE.txt:527-1028]()

3. **GNU GPL 2.0**
   - [android_unpinner/vendor/build_tools/NOTICE.txt:1596-1935]()

4. **MIT License**
   - [android_unpinner/vendor/platform_tools/NOTICE.txt:208-229]()
   - Multiple instances in build_tools/NOTICE.txt

5. **BSD Licenses**
   - [android_unpinner/vendor/platform_tools/NOTICE.txt:232-253]()
   - [android_unpinner/vendor/build_tools/NOTICE.txt:7-28]()

### External Resources

- **Android Open Source Project**: https://source.android.com/license
- **Frida Project**: https://frida.re/docs/licensing/
- **HTTP Toolkit**: https://github.com/httptoolkit/frida-interception-and-unpinning
- **Open Source Initiative** (license explanations): https://opensource.org/licenses

Sources: [android_unpinner/vendor/platform_tools/NOTICE.txt:1-800](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-2700]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)
- [android_unpinner/jdwplib.py](android_unpinner/jdwplib.py)

</details>



## Purpose and Scope

This section covers advanced technical topics for users who need to understand the internal mechanics of android-unpinner or extend its functionality. The material assumes familiarity with the basic architecture and workflows described in [Architecture](#3).

The advanced topics covered here include:

- **JDWP Protocol Implementation** ([9.1](#9.1)) - Low-level details of the custom Java Debug Wire Protocol client
- **Binary XML Manipulation** ([9.2](#9.2)) - Techniques for parsing and modifying Android's binary AndroidManifest.xml format
- **Additional Scripts** ([9.3](#9.3)) - Auxiliary Frida scripts and customization options

For basic usage patterns and CLI commands, see [Getting Started](#2). For the high-level architecture overview, see [Architecture](#3).

Sources: [android_unpinner/__main__.py:1-470](), [android_unpinner/jdwplib.py:1-494]()

## Gadget Configuration Modes

The Frida gadget can operate in two distinct modes, controlled by the `--listen` flag. Understanding these modes is essential for advanced use cases.

### Configuration Mode Comparison

| Mode | Config File | Behavior | Use Case |
|------|-------------|----------|----------|
| **script-directory** (default) | `gadget_config_file_script_directory` | Automatically loads all `.js` files from `/data/local/tmp/android-unpinner/` | Automated certificate unpinning with built-in scripts |
| **listen** | `gadget_config_file_listen` | Exposes a Frida server that external tools can connect to | Interactive debugging, custom script development, manual instrumentation |

The mode is selected at runtime via the `--listen` flag, which modifies the global `gadget_config_file` variable:

[android_unpinner/__main__.py:297-310]()

```mermaid
flowchart TB
    CLI["CLI Option: --listen"]
    
    subgraph "Configuration Selection"
        CALLBACK["_listen() callback"]
        GLOBAL["Global: gadget_config_file"]
    end
    
    subgraph "Default Mode"
        SCRIPT_DIR["gadget_config_file_script_directory"]
        AUTO_LOAD["Auto-load scripts from<br/>/data/local/tmp/android-unpinner/"]
        BUILTIN["Built-in unpinning scripts"]
    end
    
    subgraph "Listen Mode"
        LISTEN["gadget_config_file_listen"]
        SERVER["Expose Frida server"]
        MANUAL["Connect with frida-tools<br/>or custom clients"]
    end
    
    CLI --> CALLBACK
    CALLBACK -->|"flag=False"| SCRIPT_DIR
    CALLBACK -->|"flag=True"| LISTEN
    SCRIPT_DIR --> GLOBAL
    LISTEN --> GLOBAL
    SCRIPT_DIR --> AUTO_LOAD --> BUILTIN
    LISTEN --> SERVER --> MANUAL
```

**Diagram: Gadget Configuration Mode Selection**

Sources: [android_unpinner/__main__.py:26-27](), [android_unpinner/__main__.py:297-310]()

## Advanced JDWP Injection Workflow

The JDWP-based injection is the core technical innovation enabling non-rooted device operation. This workflow demonstrates how `JDWPClient` coordinates multiple low-level operations to inject Frida.

```mermaid
sequenceDiagram
    participant Main as start_app_on_device()
    participant ADB as adb wrapper
    participant JDWP as JDWPClient
    participant VM as Android VM (JDWP Server)
    
    Main->>ADB: adb shell am set-debug-app -w {package}
    Main->>ADB: adb shell am start -n {activity}
    Note over Main: App starts in suspended state
    
    Main->>ADB: adb shell pidof {package}
    ADB-->>Main: Process ID (pid)
    
    Main->>ADB: adb forward tcp:0 jdwp:{pid}
    ADB-->>Main: local_port
    
    Main->>JDWP: JDWPClient("127.0.0.1", local_port)
    
    JDWP->>VM: HANDSHAKE
    VM-->>JDWP: HANDSHAKE reply
    
    JDWP->>VM: Commands.GET_ID_SIZES
    VM-->>JDWP: IDSizes data
    
    JDWP->>VM: Commands.VERSION
    VM-->>JDWP: Version info
    
    JDWP->>VM: advance_to_breakpoint()<br/>"Landroid/app/Activity;", "onCreate"
    Note over JDWP,VM: Set breakpoint at Activity.onCreate
    
    JDWP->>VM: Commands.RESUME_VM
    Note over VM: VM resumes until breakpoint hit
    
    VM-->>JDWP: EVENT_COMPOSITE (breakpoint hit)
    JDWP-->>Main: thread_id
    
    Main->>JDWP: exec(thread_id, "cp /data/local/tmp/libgadget.so ...")
    JDWP->>VM: get_runtime(thread_id)
    JDWP->>VM: create_string(cmd)
    JDWP->>VM: invoke_method(Runtime.exec)
    VM-->>JDWP: Process object
    JDWP->>VM: invoke_method(Process.waitFor)
    VM-->>JDWP: exit_code
    
    Main->>JDWP: exec(thread_id, "cp /data/local/tmp/libgadget.config.so ...")
    Note over JDWP,VM: Same exec flow
    
    Main->>JDWP: load(thread_id, "/data/data/{package}/libgadget.so")
    JDWP->>VM: get_runtime(thread_id)
    JDWP->>VM: create_string(path)
    JDWP->>VM: invoke_method(Runtime.load)
    Note over VM: Frida gadget loaded into process
    
    Main->>JDWP: send_command(Commands.RESUME_VM)
    Note over VM: App continues execution with Frida active
```

**Diagram: JDWP Injection Sequence**

The key code entities involved:

- `start_app_on_device()` at [android_unpinner/__main__.py:193-239]()
- `inject_frida()` async function at [android_unpinner/__main__.py:218-239]()
- `JDWPClient` class at [android_unpinner/jdwplib.py:31-394]()
- `advance_to_breakpoint()` at [android_unpinner/jdwplib.py:223-264]()
- `exec()` method at [android_unpinner/jdwplib.py:351-375]()
- `load()` method at [android_unpinner/jdwplib.py:377-393]()

Sources: [android_unpinner/__main__.py:193-239](), [android_unpinner/jdwplib.py:31-394]()

## Architecture-Specific Gadget Selection

The tool supports four target architectures by bundling multiple Frida gadget variants. The selection logic maps Android ABI identifiers to the correct gadget binary.

```mermaid
flowchart LR
    subgraph "Detection"
        COPY["copy_files()"]
        ADB_CMD["adb shell getprop<br/>ro.product.cpu.abi"]
        ABI_STR["ABI string"]
    end
    
    subgraph "Normalization"
        MAP{"ABI Mapping"}
    end
    
    subgraph "Gadget Files"
        ARM["gadget_files['arm']<br/>frida-gadget-arm.so"]
        ARM64["gadget_files['arm64']<br/>frida-gadget-arm64.so"]
        X86["gadget_files['x86']<br/>frida-gadget-x86.so"]
        X86_64["gadget_files['x86_64']<br/>frida-gadget-x86_64.so"]
    end
    
    subgraph "Deployment"
        PUSH["adb push {gadget_file}<br/>/data/local/tmp/libgadget.so"]
    end
    
    COPY --> ADB_CMD
    ADB_CMD --> ABI_STR
    ABI_STR --> MAP
    
    MAP -->|"armeabi-v7a"| ARM
    MAP -->|"arm64-v8a"| ARM64
    MAP -->|"x86"| X86
    MAP -->|"x86_64"| X86_64
    
    ARM --> PUSH
    ARM64 --> PUSH
    X86 --> PUSH
    X86_64 --> PUSH
```

**Diagram: Architecture-Specific Gadget Selection**

The special case handling for 32-bit ARM at [android_unpinner/__main__.py:178-179]() converts the Android ABI name `armeabi-v7a` to the internal key `arm`. If the detected ABI is not in the dictionary, the code defaults to `arm64` at [android_unpinner/__main__.py:180]().

Sources: [android_unpinner/__main__.py:170-191]()

## XAPK Multi-APK Processing

XAPK files are ZIP archives containing split APKs. The tool handles these transparently by extracting all APK files before processing.

```mermaid
flowchart TD
    INPUT["Input: apk_files list"]
    
    subgraph "process_xapks()"
        ITERATE["Iterate over inputs"]
        CHECK{"Is XAPK?"}
        EXTRACT["find_apks_in_xapk()"]
        APPEND["Append to result list"]
    end
    
    subgraph "find_apks_in_xapk()"
        VALIDATE{"Check .xapk extension"}
        DIR["Create extraction_dir"]
        UNZIP["zipfile.ZipFile.extractall()"]
        WALK["os.walk() to find *.apk"]
        COLLECT["Collect all APK paths"]
    end
    
    OUTPUT["Output: Expanded APK list"]
    
    INPUT --> ITERATE
    ITERATE --> CHECK
    CHECK -->|"Yes"| EXTRACT
    CHECK -->|"No"| APPEND
    EXTRACT --> VALIDATE
    VALIDATE -->|"Valid"| DIR
    DIR --> UNZIP
    UNZIP --> WALK
    WALK --> COLLECT
    COLLECT --> APPEND
    APPEND --> OUTPUT
```

**Diagram: XAPK Processing Pipeline**

The `find_apks_in_xapk()` function at [android_unpinner/__main__.py:107-153]() performs the extraction, while `process_xapks()` at [android_unpinner/__main__.py:156-167]() integrates it into the workflow. All CLI commands that accept APK files first call `process_xapks()` to normalize the input.

Sources: [android_unpinner/__main__.py:107-167]()

## Method Invocation Internals

Understanding how `JDWPClient` invokes Java methods is crucial for extending the tool's capabilities. The `invoke_method()` function demonstrates the protocol's complexity.

### Method Invocation Flow

```mermaid
flowchart TB
    START["invoke_method(object_id, thread_id,<br/>class_sig, method_sig, arguments)"]
    
    subgraph "Resolution Phase"
        GET_CLASS["get_first_class_id(class_sig)"]
        CLASS_CACHE{"In _classes_cache?"}
        CLASSES_CMD["Commands.CLASSES_BY_SIGNATURE"]
        
        GET_METHOD["get_first_method_id(class_id, method_sig)"]
        METHOD_CACHE{"In _methods_cache?"}
        METHODS_CMD["Commands.METHODS"]
    end
    
    subgraph "Invocation Phase"
        BUILD_PACKET["Build invocation packet:<br/>object_id + thread_id +<br/>class_id + method_id +<br/>arguments + options"]
        SEND["send_command(Commands.INVOKE_METHOD)"]
        RESPONSE["Receive response packet"]
    end
    
    subgraph "Error Handling"
        CHECK_EX{"Exception thrown?"}
        GET_MSG["Invoke Throwable.toString()"]
        RAISE["Raise RuntimeError"]
    end
    
    RETURN["Return result bytes"]
    
    START --> GET_CLASS
    GET_CLASS --> CLASS_CACHE
    CLASS_CACHE -->|"No"| CLASSES_CMD
    CLASSES_CMD --> GET_METHOD
    CLASS_CACHE -->|"Yes"| GET_METHOD
    
    GET_METHOD --> METHOD_CACHE
    METHOD_CACHE -->|"No"| METHODS_CMD
    METHODS_CMD --> BUILD_PACKET
    METHOD_CACHE -->|"Yes"| BUILD_PACKET
    
    BUILD_PACKET --> SEND
    SEND --> RESPONSE
    RESPONSE --> CHECK_EX
    CHECK_EX -->|"Yes"| GET_MSG
    GET_MSG --> RAISE
    CHECK_EX -->|"No"| RETURN
```

**Diagram: Method Invocation Process**

Key implementation details:

- **Caching**: Class and method IDs are cached in `_classes_cache` and `_methods_cache` to avoid redundant lookups [android_unpinner/jdwplib.py:65-66]()
- **Exception Handling**: The last `object`-sized bytes of the response indicate whether an exception was thrown [android_unpinner/jdwplib.py:320-321]()
- **Error Messages**: If an exception occurred, the code invokes `Throwable.toString()` to get a human-readable message [android_unpinner/jdwplib.py:322-347]()

The `exec()` and `load()` methods are high-level wrappers around `invoke_method()` that specifically target `Runtime.exec()` and `Runtime.load()` respectively.

Sources: [android_unpinner/jdwplib.py:296-394]()

## Asynchronous Operation Model

The JDWP client uses Python's `asyncio` for concurrent I/O operations. This design enables efficient packet handling without blocking.

### Key Async Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `JDWPClient.__aenter__()` | [android_unpinner/jdwplib.py:110-134]() | Establishes connection, performs handshake, starts reader task |
| `_reader_task()` | [android_unpinner/jdwplib.py:140-156]() | Continuously reads packets, routes replies to waiters |
| `send_command()` | [android_unpinner/jdwplib.py:157-169]() | Sends command, waits asynchronously for reply |
| `inject_frida()` | [android_unpinner/__main__.py:218-239]() | Top-level async function orchestrating injection |

The reader task runs concurrently, processing incoming packets and notifying waiters via `asyncio.Event` objects stored in `_reply_waiter` [android_unpinner/jdwplib.py:61]().

Sources: [android_unpinner/jdwplib.py:31-169](), [android_unpinner/__main__.py:218-239]()

## Packet Structure and Binary Encoding

All JDWP communication uses a binary packet format defined by the Java Debug Wire Protocol specification. The `Packet` class encapsulates this format.

### Packet Layout

```
Bytes 0-3:   Total length (int32, big-endian)
Bytes 4-7:   Packet ID (int32, big-endian)
Byte 8:      Flags (0x00 for commands, 0x80 for replies)
Bytes 9-10:  Message (command code or error code, int16, big-endian)
Bytes 11+:   Data payload
```

Implementation at [android_unpinner/jdwplib.py:430-435]():

The `message` field has dual meaning:
- For commands: command set (byte 9) and command ID (byte 10), represented as `0xSSCC` in the `Commands` enum
- For replies: error code (0 indicates success)

String encoding uses length-prefixed UTF-8: 4-byte length followed by UTF-8 bytes [android_unpinner/jdwplib.py:490-493]().

Sources: [android_unpinner/jdwplib.py:396-435](), [android_unpinner/jdwplib.py:484-493]()

## IDSizes and Type System

The Java VM uses variable-sized identifiers for objects, methods, classes, etc. The `IDSizes` structure obtained via `Commands.GET_ID_SIZES` specifies these sizes for proper packet construction.

### IDSizes Structure

```mermaid
classDiagram
    class IDSizes {
        +int field
        +int method
        +int object
        +int reference
        +int frame
        __init__(data: bytes)
    }
    
    class JDWPClient {
        +IDSizes sizes
        send_command()
        get_first_class_id()
        get_first_method_id()
    }
    
    JDWPClient --> IDSizes : uses for encoding
    
    note for IDSizes "Obtained during handshake<br/>via Commands.GET_ID_SIZES<br/>All values in bytes"
```

**Diagram: IDSizes Type System**

The sizes are used throughout method invocation to correctly encode IDs:
- `self.sizes.reference` for class IDs [android_unpinner/jdwplib.py:184]()
- `self.sizes.method` for method IDs [android_unpinner/jdwplib.py:213]()
- `self.sizes.object` for object/thread IDs [android_unpinner/jdwplib.py:260](), [android_unpinner/jdwplib.py:320]()

Sources: [android_unpinner/jdwplib.py:438-459](), [android_unpinner/jdwplib.py:122-124]()

## Force Mode and Safety Prompts

The `--force` flag bypasses interactive confirmation prompts, enabling automation. It affects multiple decision points:

| Operation | Without --force | With --force |
|-----------|----------------|--------------|
| Overwrite existing patched APK | Prompt for confirmation | Automatic overwrite |
| Uninstall existing app | Prompt about data loss | Automatic uninstall |
| Overwrite pulled APK files | Prompt for confirmation | Automatic overwrite |

The flag sets a global variable at [android_unpinner/__main__.py:26]() that is checked before destructive operations:
- [android_unpinner/__main__.py:35-38]() - APK patching
- [android_unpinner/__main__.py:91-95]() - App installation
- [android_unpinner/__main__.py:460-463]() - Pulling APKs

Sources: [android_unpinner/__main__.py:26-27](), [android_unpinner/__main__.py:282-294]()

## Next Steps

For detailed information on specific advanced topics, refer to the following sections:

- **JDWP Protocol Deep Dive** ([9.1](#9.1)) - Complete protocol reference, packet structures, and command enumeration
- **Binary XML Manipulation** ([9.2](#9.2)) - AndroidManifest.xml chunk parsing and modification techniques
- **Additional Scripts** ([9.3](#9.3)) - Documentation of auxiliary Frida scripts like `hide-debugger.js`

For troubleshooting advanced scenarios, see [Troubleshooting](#10.3).

---

# Page: JDWP Protocol Deep Dive

# JDWP Protocol Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/jdwplib.py](android_unpinner/jdwplib.py)

</details>



This page provides a technical reference for the Java Debug Wire Protocol (JDWP) implementation used by android-unpinner. It covers packet structure, binary encoding, command formats, and the asynchronous protocol handling that enables Frida gadget injection on non-rooted Android devices.

For information about how JDWP is used within the broader injection workflow, see [4.1](#4.1). For details on the actual gadget deployment process, see [4.3](#4.3).

## Protocol Overview

JDWP is a binary protocol for debugging Java applications. The android-unpinner implementation at [android_unpinner/jdwplib.py]() provides a minimal, asyncio-based Python 3 client that implements just enough functionality to:

1. Connect to debuggable Android applications
2. Set breakpoints and resume execution
3. Invoke methods on Java objects
4. Load native libraries (the Frida gadget)

The implementation is self-contained and does not depend on the full JDI (Java Debug Interface) stack.

**Sources:** [android_unpinner/jdwplib.py:1-14]()

## Packet Structure

All JDWP communication uses a fixed packet format defined in the `Packet` dataclass.

### Packet Format

```mermaid
graph LR
    P["Packet"] --> H["Header<br/>(11 bytes)"]
    P --> D["Data<br/>(variable length)"]
    
    H --> L["Length<br/>bytes 0-3<br/>4 bytes big-endian"]
    H --> I["ID<br/>bytes 4-7<br/>4 bytes big-endian"]
    H --> F["Flags<br/>byte 8<br/>1 byte"]
    H --> M["Message<br/>bytes 9-10<br/>2 bytes big-endian"]
```

**Packet Header Fields:**

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0-3 | 4 bytes | `length` | Total packet length including header (big-endian) |
| 4-7 | 4 bytes | `id` | Unique packet identifier for matching replies to commands |
| 8 | 1 byte | `flags` | Bit 0x80 set indicates this is a reply packet |
| 9-10 | 2 bytes | `message` | For commands: command set + command ID. For replies: error code |
| 11+ | variable | `data` | Command-specific or reply data |

The packet encoding is implemented in [android_unpinner/jdwplib.py:430-435]():

```python
def __bytes__(self):
    total_len = 11 + len(self.data)
    return (
        struct.pack("!IIBH", total_len, self.id, self.flags, self.message)
        + self.data
    )
```

**Sources:** [android_unpinner/jdwplib.py:396-435]()

### Command vs Reply Packets

```mermaid
flowchart TD
    PKT["Packet"] --> CHK{"flags & 0x80"}
    CHK -->|"0x00"| CMD["Command Packet<br/>message = (cmdset << 8) | cmdid"]
    CHK -->|"0x80"| REP["Reply Packet<br/>message = error_code"]
    
    CMD --> SEND["Sent by client<br/>JDWPClient.send_command()"]
    REP --> RECV["Received from VM<br/>_reader_task()"]
```

The `is_reply` property distinguishes packet types:

```python
@property
def is_reply(self) -> bool:
    return bool(self.flags & REPLY_PACKET)
```

**Sources:** [android_unpinner/jdwplib.py:414-428]()

## Connection Establishment

### Handshake Protocol

```mermaid
sequenceDiagram
    participant C as JDWPClient
    participant V as VM (Android App)
    
    Note over C,V: TCP connection established
    C->>V: "JDWP-Handshake" (14 bytes)
    V->>C: "JDWP-Handshake" (14 bytes)
    Note over C: Handshake verified
    
    C->>V: VERSION (0x0101)
    V->>C: VM version info
    
    C->>V: GET_ID_SIZES (0x0107)
    V->>C: IDSizes structure
    Note over C: Store sizes for encoding
```

The handshake sequence is implemented in [android_unpinner/jdwplib.py:110-134]():

1. **TCP Connection**: Open connection to `host:port`
2. **Handshake Exchange**: Both sides send `JDWP-Handshake` constant [android_unpinner/jdwplib.py:28]()
3. **ID Sizes Negotiation**: Query VM for type sizes via `GET_ID_SIZES` command
4. **Version Query**: Optional version information retrieval

**Sources:** [android_unpinner/jdwplib.py:28,110-134]()

### ADB Integration

The `connect_adb` class method automates connection setup via Android Debug Bridge:

```mermaid
flowchart TD
    START["JDWPClient.connect_adb()"] --> ADB_JDWP["Execute: adb jdwp<br/>Read first PID"]
    ADB_JDWP --> FORWARD["Execute: adb forward tcp:0 jdwp:PID<br/>Get local port"]
    FORWARD --> CONNECT["JDWPClient('127.0.0.1', local_port)"]
    CONNECT --> RETURN["Return client instance"]
```

Implementation flow [android_unpinner/jdwplib.py:68-108]():

1. Execute `adb jdwp` to get first debuggable process ID
2. Execute `adb forward tcp:0 jdwp:{pid}` to establish TCP forwarding
3. Parse the allocated local port from stdout
4. Create `JDWPClient` instance with localhost and allocated port

**Sources:** [android_unpinner/jdwplib.py:68-108]()

## ID Sizes and Type System

### IDSizes Structure

JDWP uses variable-length identifiers for different object types. The VM reports these sizes during connection establishment.

```mermaid
graph TB
    IDSIZES["IDSizes dataclass"] --> F["field: int<br/>(4 bytes)"]
    IDSIZES --> M["method: int<br/>(4 bytes)"]
    IDSIZES --> O["object: int<br/>(4 bytes)"]
    IDSIZES --> R["reference: int<br/>(4 bytes)"]
    IDSIZES --> FR["frame: int<br/>(4 bytes)"]
    
    NOTE["Unpacked from 20-byte<br/>response using struct.unpack('!IIIII')"]
```

The `IDSizes` class [android_unpinner/jdwplib.py:438-459]() stores these values and is used throughout the client to correctly encode and decode object references:

| Field | Purpose | Used For |
|-------|---------|----------|
| `field` | Field identifier size | Field access operations |
| `method` | Method identifier size | Method lookups and invocations |
| `object` | Object identifier size | Object references, thread IDs, runtime instances |
| `reference` | Reference type size | Class IDs |
| `frame` | Stack frame size | Stack frame operations |

The sizes are typically 8 bytes on 64-bit VMs and 4 bytes on 32-bit VMs.

**Sources:** [android_unpinner/jdwplib.py:122-124,438-459]()

## Command Set

### Commands Enum

The `Commands` enum [android_unpinner/jdwplib.py:462-481]() defines command constants as 16-bit values where the high byte is the command set and the low byte is the command ID:

```python
class Commands(enum.IntEnum):
    VERSION = 0x0101           # Command Set 1, Command 1
    CLASSES_BY_SIGNATURE = 0x0102  # Command Set 1, Command 2
    GET_ID_SIZES = 0x0107          # Command Set 1, Command 7
    RESUME_VM = 0x0109             # Command Set 1, Command 9
    CREATE_STRING = 0x010B         # Command Set 1, Command 11
    METHODS = 0x0205               # Command Set 2, Command 5
    INVOKE_STATIC_METHOD = 0x0303  # Command Set 3, Command 3
    INVOKE_METHOD = 0x0906         # Command Set 9, Command 6
    SET_BREAKPOINT = 0x0F01        # Command Set 15, Command 1
    EVENT_COMPOSITE = 0x4064       # Command Set 64, Command 100
    STRING_VALUE = 0x0A01          # Command Set 10, Command 1
```

### Command Workflow

```mermaid
sequenceDiagram
    participant U as User Code
    participant C as JDWPClient
    participant W as _reply_waiter dict
    participant R as _reader_task
    participant V as VM
    
    U->>C: send_command(cmd, data)
    C->>C: Create Packet(current_id, 0, cmd, data)
    C->>W: _reply_waiter[id] = Event()
    C->>C: current_id += 1
    C->>V: Write packet bytes
    
    Note over R,V: Async packet reading
    V->>R: Reply packet
    R->>W: _replies[id] = packet
    R->>W: _reply_waiter[id].set()
    
    W->>C: Event triggered
    C->>W: pop reply from _replies
    C->>U: Return packet
```

The `send_command` method [android_unpinner/jdwplib.py:157-169]() handles the request-response cycle:

1. Creates a `Packet` with the next available ID
2. Writes packet to the TCP stream
3. Creates an `asyncio.Event` for this ID in `_reply_waiter`
4. Increments `current_id` for next command
5. Awaits the event (which will be set by `_reader_task`)
6. Returns the reply packet from `_replies` dict

**Sources:** [android_unpinner/jdwplib.py:157-169,462-481]()

## Class and Method Resolution

### Class Lookup by Signature

```mermaid
flowchart TD
    START["get_first_class_id(cls_sig)"] --> CACHE{"cls_sig in<br/>_classes_cache?"}
    CACHE -->|Yes| RETURN["Return cached class_id"]
    CACHE -->|No| CMD["send_command(CLASSES_BY_SIGNATURE,<br/>encode_jdwp_str(cls_sig))"]
    CMD --> PARSE["Parse response:<br/>classes = struct.unpack('!I')<br/>class_id = data[5:5+sizes.reference]"]
    PARSE --> STORE["_classes_cache[cls_sig] = class_id"]
    STORE --> RETURN
```

The caching mechanism [android_unpinner/jdwplib.py:171-186]() avoids redundant lookups:

- Cache key: JNI-style signature (e.g., `"Ljava/lang/Runtime;"`)
- Cache value: Raw bytes of the class ID (length = `sizes.reference`)
- Returns first matching class if multiple exist

**Sources:** [android_unpinner/jdwplib.py:171-186]()

### Method Lookup by Signature

```mermaid
flowchart TD
    START["get_first_method_id(cls_id, method_sig)"] --> PARSE["Parse signature:<br/>name = before '('<br/>signature = from '(' onwards"]
    PARSE --> CACHE{"cls_id in<br/>_methods_cache?"}
    CACHE -->|No| CMD["send_command(METHODS, cls_id)"]
    CMD --> STORE["_methods_cache[cls_id] = response.data"]
    CACHE -->|Yes| ITER["Iterate through methods"]
    STORE --> ITER
    
    ITER --> READ["Read method:<br/>- id (sizes.method bytes)<br/>- name (length-prefixed string)<br/>- signature (length-prefixed string)<br/>- modBits (4 bytes)"]
    READ --> MATCH{"name matches<br/>AND<br/>(sig == None OR sig matches)?"}
    MATCH -->|Yes| RETURN["Return method_id"]
    MATCH -->|No| ITER
```

Method signature formats [android_unpinner/jdwplib.py:188-221]():

- Short form: `"getRuntime"` (matches any signature)
- Full form: `"getRuntime()Ljava/lang/Runtime;"` (exact match)

The method cache stores the raw response data for each class, which is then parsed on-demand to find matching methods.

**Sources:** [android_unpinner/jdwplib.py:188-221]()

## Method Invocation

### Invocation Flow

The `invoke_method` function [android_unpinner/jdwplib.py:296-349]() implements the complete method invocation protocol with exception handling:

```mermaid
flowchart TD
    START["invoke_method(object_id, thread_id,<br/>class_sig, method_sig, arguments)"] --> RESOLVE_CLS["get_first_class_id(class_sig)"]
    RESOLVE_CLS --> RESOLVE_METH["get_first_method_id(class_id, method_sig)"]
    RESOLVE_METH --> INVOKE["send_command(INVOKE_METHOD,<br/>object_id + thread_id + class_id +<br/>method_id + arguments + 0x00000000)"]
    INVOKE --> CHK_ERR{"response.message<br/>== 0?"}
    CHK_ERR -->|No| ERR["Raise RuntimeError"]
    CHK_ERR -->|Yes| CHK_EXC{"exception field<br/>!= 0x0000000000000000?"}
    CHK_EXC -->|No| SUCCESS["Return response.data<br/>(minus exception field)"]
    CHK_EXC -->|Yes| GET_MSG["Invoke Throwable.toString()<br/>on exception object"]
    GET_MSG --> GET_STR["send_command(STRING_VALUE)<br/>to get error message"]
    GET_STR --> ERR
```

### Invocation Packet Structure

For `INVOKE_METHOD` (0x0906), the data payload is constructed as:

| Field | Size | Description |
|-------|------|-------------|
| Object ID | `sizes.object` | Target object instance |
| Thread ID | `sizes.object` | Execution thread |
| Class ID | `sizes.reference` | Declaring class |
| Method ID | `sizes.method` | Method to invoke |
| Arguments | variable | Encoded argument list (see below) |
| Options | 4 bytes | Invocation options (0x00000000) |

### Argument Encoding

Arguments are encoded as a count followed by type-value pairs [android_unpinner/jdwplib.py:363]():

```
[4 bytes: argument count]
[For each argument:]
  [1 byte: JNI type tag ('L' for objects, 'I' for int, etc.)]
  [N bytes: value, size depends on type]
```

Example for a single string argument:
```python
b"\x00\x00\x00\x01"  # 1 argument
b"L"                  # Object type tag
+ cmd_str             # String object ID (sizes.object bytes)
```

**Sources:** [android_unpinner/jdwplib.py:296-349,363]()

### Static Method Invocation

Static methods use `INVOKE_STATIC_METHOD` (0x0303) with a similar structure [android_unpinner/jdwplib.py:277-285]():

| Field | Size | Description |
|-------|------|-------------|
| Class ID | `sizes.reference` | Declaring class (no object instance) |
| Thread ID | `sizes.object` | Execution thread |
| Method ID | `sizes.method` | Static method to invoke |
| Arguments | variable | Same as instance methods |
| Options | 4 bytes | 0x00000000 |

**Sources:** [android_unpinner/jdwplib.py:266-286]()

## Breakpoint Handling

### Breakpoint Setup and Synchronization

The `advance_to_breakpoint` method [android_unpinner/jdwplib.py:223-264]() implements a critical synchronization pattern for obtaining a valid thread ID:

```mermaid
sequenceDiagram
    participant C as JDWPClient
    participant V as VM
    participant Q as server_commands queue
    
    C->>C: Resolve class_id and method_id
    C->>V: SET_BREAKPOINT at class.method:0
    Note over C,V: EventKind=0x02 (Breakpoint)<br/>SuspendPolicy=0x02 (ALL)<br/>Modifier=0x07 (Location)
    V->>C: Reply with request_id
    
    C->>V: RESUME_VM
    Note over V: VM executes until breakpoint
    
    V->>Q: EVENT_COMPOSITE (0x4064)
    C->>Q: Get next server command
    C->>C: Parse event:<br/>- suspend_policy<br/>- event count<br/>- event kind<br/>- request_id<br/>- thread_id
    
    alt Event matches breakpoint
        C->>C: Extract thread_id
        Note over C: Return thread_id for use
    else Event does not match
        C->>Q: Discard, get next event
    end
```

### Breakpoint Event Structure

The `SET_BREAKPOINT` command data [android_unpinner/jdwplib.py:234-241]():

| Offset | Size | Value | Description |
|--------|------|-------|-------------|
| 0 | 1 | 0x02 | Event Kind: Breakpoint |
| 1 | 1 | 0x02 | Suspend Policy: ALL threads |
| 2-5 | 4 | 0x00000001 | Modifier count: 1 |
| 6 | 1 | 0x07 | Modifier kind: Location only |
| 7 | 1 | 0x01 | Type tag: Class |
| 8+ | `sizes.reference` | class_id | Class reference |
| +ref | `sizes.method` | method_id | Method reference |
| +meth | 8 | 0x0000000000000000 | Bytecode index: 0 (method entry) |

The EVENT_COMPOSITE response [android_unpinner/jdwplib.py:250-261]() contains:

| Field | Size | Description |
|-------|------|-------------|
| Suspend policy | 1 | How threads were suspended |
| Event count | 4 | Number of events (typically 1) |
| Event kind | 1 | 0x02 for breakpoint |
| Request ID | 4 | Matches the breakpoint request |
| Thread ID | `sizes.object` | **The thread that hit the breakpoint** |
| Location | variable | Where the breakpoint was hit |

**Sources:** [android_unpinner/jdwplib.py:223-264]()

## High-Level Operations

### Runtime Access Pattern

```mermaid
flowchart LR
    GET_RT["get_runtime(thread_id)"] --> CLS["get_first_class_id<br/>('Ljava/lang/Runtime;')"]
    CLS --> METH["get_first_method_id<br/>('getRuntime()Ljava/lang/Runtime;')"]
    METH --> INVOKE["INVOKE_STATIC_METHOD<br/>Runtime.getRuntime()"]
    INVOKE --> PARSE["Extract object_id<br/>from response[1:1+sizes.object]"]
    PARSE --> RETURN["Return runtime instance ID"]
```

The `get_runtime` method [android_unpinner/jdwplib.py:266-286]() obtains the singleton `Runtime` instance for executing shell commands and loading libraries.

**Sources:** [android_unpinner/jdwplib.py:266-286]()

### String Creation

The `create_string` method [android_unpinner/jdwplib.py:288-294]() allocates a Java String on the VM:

1. Encode Python string as UTF-8
2. Prefix with 4-byte length (big-endian)
3. Send via `CREATE_STRING` (0x010B) command
4. Return the string object ID from response

**Sources:** [android_unpinner/jdwplib.py:288-294]()

### Shell Command Execution

```mermaid
flowchart TD
    EXEC["exec(thread_id, cmd)"] --> GET_RT["get_runtime(thread_id)<br/>→ runtime_id"]
    GET_RT --> CREATE["create_string(cmd)<br/>→ cmd_str_id"]
    CREATE --> INVOKE1["invoke_method(runtime_id,<br/>'Runtime', 'exec',<br/>args=[cmd_str_id])<br/>→ process_id"]
    INVOKE1 --> WAIT["invoke_method(process_id,<br/>'Process', 'waitFor')<br/>→ exit_code"]
    WAIT --> RETURN["Return exit_code"]
```

The `exec` method [android_unpinner/jdwplib.py:351-375]() provides a high-level wrapper for executing shell commands via `Runtime.exec()`.

**Sources:** [android_unpinner/jdwplib.py:351-375]()

### Library Loading

The `load` method [android_unpinner/jdwplib.py:377-393]() is the critical function for Frida gadget injection:

```mermaid
flowchart TD
    LOAD["load(thread_id, path)"] --> GET_RT["get_runtime(thread_id)<br/>→ runtime_id"]
    GET_RT --> CREATE["create_string(path)<br/>→ path_str_id"]
    CREATE --> INVOKE["invoke_method(runtime_id,<br/>'Runtime',<br/>'load(Ljava/lang/String;)V',<br/>args=[path_str_id])"]
    INVOKE --> VERIFY["assert response == b'V'<br/>(void return type)"]
```

This method calls `System.load()` to load a native library by absolute path, which is how the Frida gadget SO file gets injected into the target process.

**Sources:** [android_unpinner/jdwplib.py:377-393]()

## Binary Encoding Utilities

### String Encoding

JDWP uses length-prefixed UTF-8 strings [android_unpinner/jdwplib.py:484-493]():

```python
def _encode_jdwp_str(x: str) -> bytes:
    """Encode a string as length-prefixed UTF8."""
    xb = x.encode()
    return len(xb).to_bytes(4, "big") + xb

def _read_str(buf: io.BytesIO) -> str:
    """Read a length-prefixed UTF8 string from a buffer."""
    (l,) = struct.unpack("!I", buf.read(4))
    return buf.read(l).decode()
```

Format:
```
[4 bytes: UTF-8 byte length (big-endian)]
[N bytes: UTF-8 encoded string data]
```

**Sources:** [android_unpinner/jdwplib.py:484-493]()

## Asynchronous Architecture

### Reader Task Pattern

```mermaid
flowchart TD
    START["_reader_task() loop"] --> READ_HDR["Read 11-byte header:<br/>struct.unpack('!IIBH')"]
    READ_HDR --> READ_DATA["Read (length - 11) bytes<br/>of packet data"]
    READ_DATA --> CREATE["Create Packet object"]
    CREATE --> CHK{"Packet.is_reply?"}
    
    CHK -->|Yes| STORE_REPLY["_replies[packet.id] = packet"]
    STORE_REPLY --> SET_EVENT["_reply_waiter[packet.id].set()"]
    SET_EVENT --> LOG
    
    CHK -->|No| QUEUE["server_commands.put(packet)"]
    QUEUE --> LOG["Log packet"]
    
    LOG --> START
```

The `_reader_task` [android_unpinner/jdwplib.py:140-156]() runs continuously in the background:

- **Reply Packets**: Stored in `_replies` dict and trigger the corresponding `asyncio.Event`
- **Command Packets**: Queued in `server_commands` for event processing (breakpoints, etc.)

This design separates synchronous command-reply pairs from asynchronous server-initiated events.

**Sources:** [android_unpinner/jdwplib.py:140-156]()

### Client Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: JDWPClient(host, port)
    Created --> Connected: __aenter__()
    
    state Connected {
        [*] --> Handshake
        Handshake --> IDSizes: GET_ID_SIZES
        IDSizes --> Ready: VERSION
        Ready --> [*]
    }
    
    Connected --> Operating: Context manager active
    
    state Operating {
        [*] --> Commands
        Commands --> Commands: send_command()
        Commands --> Events: server_commands.get()
        Events --> Commands
    }
    
    Operating --> Closed: __aexit__()
    Closed --> [*]
```

The client uses Python's async context manager protocol [android_unpinner/jdwplib.py:110-138]():

1. `__aenter__`: Open connection, handshake, query sizes
2. Usage: Send commands and handle events
3. `__aexit__`: Close writer, cancel reader task

**Sources:** [android_unpinner/jdwplib.py:31-138]()

## Implementation Notes

### Caching Strategy

The implementation maintains three caches to minimize protocol overhead:

| Cache | Key | Value | Purpose |
|-------|-----|-------|---------|
| `_classes_cache` | Class signature (str) | Class ID (bytes) | Avoid repeated class lookups |
| `_methods_cache` | Class ID (bytes) | Methods response data (bytes) | Cache method lists per class |
| `_reply_waiter` | Packet ID (int) | asyncio.Event | Synchronize command-reply pairs |
| `_replies` | Packet ID (int) | Packet | Store reply packets for retrieval |

**Sources:** [android_unpinner/jdwplib.py:61-66]()

### Error Handling

Error checking occurs at multiple levels:

1. **Handshake validation** [android_unpinner/jdwplib.py:117-118](): Verify reply equals `JDWP-Handshake`
2. **Command error codes** [android_unpinner/jdwplib.py:154-155](): Non-zero `message` field in reply indicates error
3. **Method invocation exceptions** [android_unpinner/jdwplib.py:320-347](): Exception object ID in response triggers exception message retrieval
4. **Missing classes/methods** [android_unpinner/jdwplib.py:182,221](): Raise `ValueError` if not found

**Sources:** [android_unpinner/jdwplib.py:117-118,154-155,182,221,320-347]()

### Logging

The module uses Python's `logging` module with logger name `"jdwplib"` [android_unpinner/jdwplib.py:25]():

- **DEBUG level**: Packet send/receive, event matching
- **INFO level**: Connection phases, ADB operations
- **ERROR level**: Command errors, non-zero exit codes

Enable debug logging to troubleshoot protocol issues:
```python
logging.getLogger("jdwplib").setLevel("DEBUG")
```

**Sources:** [android_unpinner/jdwplib.py:6-9,25]()

## Complete Gadget Injection Sequence

The following diagram shows how the JDWP protocol operations combine to inject the Frida gadget:

```mermaid
sequenceDiagram
    participant A as android-unpinner CLI
    participant J as JDWPClient
    participant V as VM (debuggable app)
    
    A->>J: connect_adb()
    J->>J: adb jdwp → pid
    J->>J: adb forward tcp:0 jdwp:pid → port
    J->>V: TCP connect to port
    
    J->>V: JDWP-Handshake
    V->>J: JDWP-Handshake
    J->>V: GET_ID_SIZES
    V->>J: IDSizes data
    J->>V: VERSION
    V->>J: Version info
    
    A->>J: advance_to_breakpoint("Landroid/app/Activity;", "onCreate")
    J->>V: CLASSES_BY_SIGNATURE("Landroid/app/Activity;")
    V->>J: class_id
    J->>V: METHODS(class_id)
    V->>J: method list
    J->>V: SET_BREAKPOINT(onCreate, index=0)
    V->>J: request_id
    J->>V: RESUME_VM
    
    Note over V: App starts, hits onCreate
    V->>J: EVENT_COMPOSITE(request_id, thread_id)
    J->>A: return thread_id
    
    A->>J: load(thread_id, "/data/local/tmp/libgadget.so")
    J->>V: CLASSES_BY_SIGNATURE("Ljava/lang/Runtime;")
    V->>J: runtime_class_id
    J->>V: INVOKE_STATIC_METHOD(getRuntime)
    V->>J: runtime_id
    J->>V: CREATE_STRING("/data/local/tmp/libgadget.so")
    V->>J: path_str_id
    J->>V: INVOKE_METHOD(runtime_id, "load", path_str_id)
    
    Note over V: Frida gadget loaded and executing
    V->>J: return 'V' (void)
    J->>A: Injection complete
```

**Sources:** [android_unpinner/jdwplib.py:68-393]()

---

# Page: Binary XML Manipulation

# Binary XML Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/vendor/frida_tools/apk.py](android_unpinner/vendor/frida_tools/apk.py)

</details>



## Purpose and Scope

This document provides technical details on how Android's binary XML format is parsed and modified to inject the `android:debuggable="true"` attribute into AndroidManifest.xml files. The binary XML format (AXML) is a compact, indexed representation that Android uses instead of plain text XML for efficiency.

For the high-level process of making APKs debuggable, see [Making APKs Debuggable](#5.1). For information about the JDWP protocol used during runtime, see [JDWP Protocol Deep Dive](#9.1).

## Binary XML Format Overview

Android's binary XML format organizes data into a series of typed chunks. Each chunk has a header containing its type, size, and payload data. The format uses string pooling and resource ID mapping to minimize file size and enable fast parsing.

```mermaid
graph TB
    subgraph "AndroidManifest.xml Binary Structure"
        XML["XML Chunk<br/>ChunkType.XML (0x003)"]
        POOL["STRING_POOL Chunk<br/>ChunkType.STRING_POOL (0x001)"]
        RMAP["RESOURCE_MAP Chunk<br/>ChunkType.RESOURCE_MAP (0x180)"]
        START1["START_ELEMENT Chunk<br/>ChunkType.START_ELEMENT (0x102)<br/>manifest tag"]
        START2["START_ELEMENT Chunk<br/>ChunkType.START_ELEMENT (0x102)<br/>application tag"]
        MORE["...more chunks..."]
    end
    
    XML --> POOL
    POOL --> RMAP
    RMAP --> START1
    START1 --> START2
    START2 --> MORE
    
    note1["Each chunk stores:<br/>- type: 2 bytes<br/>- header_size: 2 bytes<br/>- size: 4 bytes<br/>- payload: variable"]
    note1 -.-> XML
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:63-80](), [android_unpinner/vendor/frida_tools/apk.py:82-87]()

## Chunk Types and Structure

The binary XML format defines several chunk types, each serving a specific purpose in the document structure.

| Chunk Type | Value | Purpose | Key Fields |
|------------|-------|---------|-----------|
| `XML` | 0x003 | Root container for entire document | Total document size |
| `STRING_POOL` | 0x001 | Stores all strings used in the document | String count, offsets array, string data |
| `RESOURCE_MAP` | 0x180 | Maps string indices to Android resource IDs | Array of resource IDs |
| `START_ELEMENT` | 0x102 | Represents an XML element with attributes | Name index, attribute count, attribute array |

### Chunk Header Format

All chunks begin with a standard header structure defined by `ChunkHeader.FORMAT`:

```
<HHI : type (2 bytes) | header_size (2 bytes) | size (4 bytes)
```

The `ChunkHeader` class reads this header and consumes the chunk data from the stream.

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:82-87](), [android_unpinner/vendor/frida_tools/apk.py:101-112]()

## Parsing Process

The `BinaryXML` class orchestrates the parsing of binary XML files into a list of chunk headers.

```mermaid
flowchart TD
    START["BinaryXML.__init__<br/>stream: BufferedReader"]
    READ_ROOT["Read root ChunkHeader<br/>consume_data=False"]
    VALIDATE["Validate type == ChunkType.XML"]
    LOOP_START["Loop while<br/>stream.tell() < size"]
    READ_CHUNK["Read next ChunkHeader<br/>consume_data=True"]
    APPEND["Append to chunk_headers[]"]
    DONE["chunk_headers populated"]
    
    START --> READ_ROOT
    READ_ROOT --> VALIDATE
    VALIDATE --> LOOP_START
    LOOP_START --> READ_CHUNK
    READ_CHUNK --> APPEND
    APPEND --> LOOP_START
    LOOP_START --> DONE
```

The parsing process:

1. **Root Validation**: Reads the first chunk header without consuming data to verify it's a `ChunkType.XML` chunk [android_unpinner/vendor/frida_tools/apk.py:70-73]()
2. **Sequential Reading**: Iterates through the stream, reading each chunk header and its associated data [android_unpinner/vendor/frida_tools/apk.py:77-79]()
3. **Header Storage**: Stores all chunk headers in `self.chunk_headers` for subsequent modification [android_unpinner/vendor/frida_tools/apk.py:66]()

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:63-80]()

## String Pool Structure and Manipulation

The `StringPool` chunk stores all strings used in the XML document. It uses an offset-based indexing system for efficient access.

### String Pool Layout

```mermaid
graph LR
    subgraph "STRING_POOL Chunk Data"
        HEADER["Header<br/>28 bytes<br/>string_count, flags,<br/>strings_offset, styles_offset"]
        OFFSETS["Offsets Array<br/>4 bytes × string_count<br/>Position of each string"]
        STRINGS["String Data<br/>Variable length<br/>UTF-8 or UTF-16LE"]
        STYLES["Style Data<br/>Optional"]
    end
    
    HEADER --> OFFSETS
    OFFSETS --> STRINGS
    STRINGS --> STYLES
```

### String Encoding

The `StringPool` class supports both UTF-8 and UTF-16LE encodings, determined by the `StringType.UTF8` flag [android_unpinner/vendor/frida_tools/apk.py:212]().

**UTF-8 String Format:**
- 1 byte: character count (if < 128)
- 1 byte: byte count (if < 128)
- N bytes: UTF-8 encoded string
- 1 byte: NUL terminator

**UTF-16LE String Format:**
- 2 bytes: character count
- N×2 bytes: UTF-16LE encoded string
- 2 bytes: NUL terminator

### String Appending Process

The `append_str` method adds a new string to the pool, which is necessary to inject the "debuggable" attribute name:

```mermaid
flowchart TD
    START["append_str(add: str)"]
    RESIZE["Reserve 4 bytes for<br/>new offset entry"]
    COPY["Copy existing offsets<br/>to new buffer"]
    ENCODE["Encode string<br/>(UTF-8 or UTF-16LE)"]
    CALC_OFFSET["Calculate offset<br/>offset = len(chunk_data) - 8 -<br/>strings_offset + 4"]
    INSERT_OFFSET["Insert offset at end<br/>of offsets array"]
    UPDATE_HEADER["Update header:<br/>- size<br/>- string_count<br/>- strings_offset<br/>- styles_offset"]
    RETURN["Return new string index"]
    
    START --> RESIZE
    RESIZE --> COPY
    COPY --> ENCODE
    ENCODE --> CALC_OFFSET
    CALC_OFFSET --> INSERT_OFFSET
    INSERT_OFFSET --> UPDATE_HEADER
    UPDATE_HEADER --> RETURN
```

Key operations in `append_str`:

1. **Buffer Expansion**: Adds 4 bytes to accommodate the new offset entry [android_unpinner/vendor/frida_tools/apk.py:253-260]()
2. **String Encoding**: Encodes the string with length prefix and NUL terminator [android_unpinner/vendor/frida_tools/apk.py:265-279]()
3. **Offset Calculation**: Computes the byte offset where the string data begins [android_unpinner/vendor/frida_tools/apk.py:263]()
4. **Header Updates**: Increments `string_count`, adjusts `strings_offset`, and updates chunk `size` [android_unpinner/vendor/frida_tools/apk.py:288-303]()

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:196-310](), [android_unpinner/vendor/frida_tools/apk.py:252-309]()

## Resource Map Manipulation

The `ResourceMap` chunk maps string pool indices to Android resource IDs. When adding the "debuggable" attribute, the resource map must be extended to include the well-known resource ID `0x101000F`.

### Resource Map Structure

```mermaid
graph LR
    subgraph "RESOURCE_MAP Chunk"
        HDR["Header<br/>8 bytes"]
        RES0["Resource ID 0<br/>4 bytes"]
        RES1["Resource ID 1<br/>4 bytes"]
        RESN["...<br/>4 bytes each"]
    end
    
    HDR --> RES0
    RES0 --> RES1
    RES1 --> RESN
```

Each entry in the resource map is a 4-byte resource ID that corresponds to a string at the same index in the string pool.

### Adding the Debuggable Resource

The `add_debuggable` method extends the resource map to include the debuggable attribute:

```python
# Constant defined in ResourceMap class
DEBUGGING_RESOURCE = 0x101000F
```

The method:

1. **Calculates Padding**: Determines how many null bytes are needed to reach the target index [android_unpinner/vendor/frida_tools/apk.py:182-184]()
2. **Appends Resource ID**: Adds the `DEBUGGING_RESOURCE` constant at the appropriate offset [android_unpinner/vendor/frida_tools/apk.py:184]()
3. **Updates Size**: Modifies the chunk size field in the header [android_unpinner/vendor/frida_tools/apk.py:186-189]()

The `get_resource` method retrieves a resource ID by index for comparison during attribute insertion [android_unpinner/vendor/frida_tools/apk.py:191-193]().

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:174-194]()

## Element Attribute Modification

The `StartElement` class represents an XML element tag with its attributes. To make an APK debuggable, the "debuggable" attribute must be inserted into the `<application>` element.

### START_ELEMENT Chunk Structure

```mermaid
graph TB
    subgraph "START_ELEMENT Chunk Format"
        CHUNK_HDR["Chunk Header<br/>8 bytes"]
        ELEM_HDR["Element Header<br/>36 bytes<br/>namespace, name,<br/>attribute_start,<br/>attribute_count, etc."]
        ATTR1["Attribute 1<br/>20 bytes"]
        ATTR2["Attribute 2<br/>20 bytes"]
        ATTRN["...more attributes..."]
    end
    
    CHUNK_HDR --> ELEM_HDR
    ELEM_HDR --> ATTR1
    ATTR1 --> ATTR2
    ATTR2 --> ATTRN
```

The element header format is defined by `StartElement.FORMAT`:

```
<HHIIIIIIHHHH : type, header_size, size, line_number, comment, 
                namespace, name, attribute_start, attribute_size, 
                attribute_count, id_index, class_index, style_index
```

### Attribute Structure

Each attribute occupies 20 bytes with the format defined by `StartElement.ATTRIBUTE_FORMAT`:

```
<IIiHBBi : namespace, name, raw_value, size, res0, data_type, data
```

For the "debuggable" attribute:
- `namespace`: String pool index for "http://schemas.android.com/apk/res/android"
- `name`: String pool index for "debuggable"
- `raw_value`: -1 (no raw string value)
- `size`: 8
- `res0`: 0
- `data_type`: `ResourceType.BOOL` (0x12)
- `data`: -1 (represents `true` in AXML)

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:114-137](), [android_unpinner/vendor/frida_tools/apk.py:116]()

## Debuggable Attribute Injection Workflow

The complete workflow for injecting the debuggable attribute involves coordinating modifications across multiple chunk types.

```mermaid
sequenceDiagram
    participant MF as make_debuggable
    participant BX as BinaryXML
    participant SP as StringPool
    participant RM as ResourceMap
    participant SE as StartElement
    
    MF->>BX: Parse AndroidManifest.xml
    BX-->>MF: chunk_headers[]
    
    loop For each chunk
        alt ChunkType.STRING_POOL
            MF->>SP: Create StringPool(header)
            MF->>SP: append_str("debuggable")
            SP-->>MF: debuggable_index
        else ChunkType.RESOURCE_MAP
            MF->>RM: Create ResourceMap(header)
            MF->>RM: add_debuggable(debuggable_index)
        else ChunkType.START_ELEMENT
            MF->>SE: Create StartElement(header)
            MF->>SP: get_string(start.name)
            alt name == "application"
                MF->>SE: insert_debuggable(debuggable_index, resource_map)
                SE->>SE: Find insertion position<br/>by resource ID
                SE->>SE: Insert attribute struct
                SE->>SE: Update attribute_count
                SE->>SE: Update chunk size
            end
        end
    end
    
    MF->>MF: Rebuild XML with modified chunks
    MF->>MF: Write to output APK
```

### Step-by-Step Process

The `make_debuggable` function orchestrates the modification:

1. **Parse Binary XML**: Creates a `BinaryXML` instance to parse all chunks [android_unpinner/vendor/frida_tools/apk.py:17]()

2. **Add String**: When encountering `STRING_POOL`, appends "debuggable" and stores the index [android_unpinner/vendor/frida_tools/apk.py:23-26]()

3. **Extend Resource Map**: When encountering `RESOURCE_MAP`, adds the `0x101000F` resource ID [android_unpinner/vendor/frida_tools/apk.py:28-33]()

4. **Find Application Element**: Scans `START_ELEMENT` chunks looking for the "application" tag [android_unpinner/vendor/frida_tools/apk.py:35-39]()

5. **Insert Attribute**: Calls `insert_debuggable` to inject the attribute [android_unpinner/vendor/frida_tools/apk.py:39]()

6. **Update Root Size**: Recalculates the total XML chunk size after modifications [android_unpinner/vendor/frida_tools/apk.py:43-46]()

7. **Reassemble**: Concatenates all modified chunk data and writes to the output APK [android_unpinner/vendor/frida_tools/apk.py:47-52]()

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:12-61]()

### Attribute Insertion with Sorted Order

The `insert_debuggable` method ensures attributes remain sorted by resource ID, as some Android components expect this ordering:

```mermaid
flowchart TD
    START["insert_debuggable(name, resource_map)"]
    VALIDATE["Check namespace != -1"]
    BUILD["Build debuggable attribute<br/>struct (20 bytes)"]
    FIND_POS["Loop through existing<br/>attributes"]
    COMPARE["resource_map.get_resource(idx)<br/>> DEBUGGING_RESOURCE?"]
    INSERT["Insert at attr_offset"]
    UPDATE_SIZE["Update chunk size"]
    UPDATE_COUNT["Increment attribute_count"]
    DONE["Modified chunk_data"]
    
    START --> VALIDATE
    VALIDATE --> BUILD
    BUILD --> FIND_POS
    FIND_POS --> COMPARE
    COMPARE -->|Yes| INSERT
    COMPARE -->|No| FIND_POS
    INSERT --> UPDATE_SIZE
    UPDATE_SIZE --> UPDATE_COUNT
    UPDATE_COUNT --> DONE
```

The insertion algorithm:

1. **Determine Namespace**: Uses the namespace from the last existing attribute [android_unpinner/vendor/frida_tools/apk.py:130-136]()
2. **Build Attribute Structure**: Packs the 20-byte attribute using `ATTRIBUTE_FORMAT` [android_unpinner/vendor/frida_tools/apk.py:152-154]()
3. **Find Insertion Point**: Iterates through existing attributes to find where `debuggable` (resource `0x101000F`) should be inserted [android_unpinner/vendor/frida_tools/apk.py:158-162]()
4. **Insert Bytes**: Splices the new attribute into the chunk data at the calculated offset [android_unpinner/vendor/frida_tools/apk.py:163]()
5. **Update Metadata**: Modifies chunk `size` and `attribute_count` fields [android_unpinner/vendor/frida_tools/apk.py:165-169]()

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:138-172]()

## Code Entity Relationships

The following diagram shows how the classes interact during binary XML manipulation:

```mermaid
classDiagram
    class BinaryXML {
        +BufferedReader stream
        +List~ChunkHeader~ chunk_headers
        +parse() None
    }
    
    class ChunkHeader {
        +int type
        +int header_size
        +int size
        +bytes chunk_data
        +BufferedReader stream
    }
    
    class StringPool {
        +ChunkHeader header
        +int string_count
        +int flags
        +int strings_offset
        +int styles_offset
        +List~int~ offsets
        +bool dirty
        +get_string(index) str
        +append_str(add) int
    }
    
    class ResourceMap {
        +ChunkHeader header
        +DEBUGGING_RESOURCE = 0x101000F
        +add_debuggable(idx) None
        +get_resource(index) int
    }
    
    class StartElement {
        +ChunkHeader header
        +int name
        +int attribute_count
        +int namespace
        +insert_debuggable(name, resource_map) None
    }
    
    class ChunkType {
        <<enumeration>>
        STRING_POOL = 0x001
        XML = 0x003
        START_ELEMENT = 0x102
        RESOURCE_MAP = 0x180
    }
    
    class ResourceType {
        <<enumeration>>
        BOOL = 0x12
    }
    
    BinaryXML "1" --> "*" ChunkHeader : contains
    StringPool --> ChunkHeader : wraps
    ResourceMap --> ChunkHeader : wraps
    StartElement --> ChunkHeader : wraps
    StringPool ..> ChunkType : uses
    StartElement ..> ResourceType : uses
```

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:63-310]()

## Binary Format Constraints and Considerations

### Encoding Limitations

The current implementation has the following constraint:

- **UTF-8 Multi-byte Length**: Only supports strings with UTF-8 byte length < 128 [android_unpinner/vendor/frida_tools/apk.py:266]()
- **Namespace Requirement**: The "debuggable" attribute requires an existing attribute to determine the namespace [android_unpinner/vendor/frida_tools/apk.py:142-143]()

### Padding Requirements

Several operations require 4-byte alignment:

- String data in `StringPool` is padded to 4-byte boundaries [android_unpinner/vendor/frida_tools/apk.py:282]()
- Resource map entries are always 4 bytes [android_unpinner/vendor/frida_tools/apk.py:184]()

### Stream State Management

The `StringPool.get_string` method marks the pool as "dirty" after `append_str` is called, requiring an offset adjustment when reading strings [android_unpinner/vendor/frida_tools/apk.py:222-224](). This is because the original stream is not updated, but new offset entries have been added to the in-memory structure.

**Sources:** [android_unpinner/vendor/frida_tools/apk.py:266](), [android_unpinner/vendor/frida_tools/apk.py:222-224](), [android_unpinner/vendor/frida_tools/apk.py:282]()

---

# Page: Additional Scripts

# Additional Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/scripts/hide-debugger.js](android_unpinner/scripts/hide-debugger.js)
- [android_unpinner/vendor/frida/gadget-config-listen.json](android_unpinner/vendor/frida/gadget-config-listen.json)
- [android_unpinner/vendor/frida/gadget-config-script-directory.json](android_unpinner/vendor/frida/gadget-config-script-directory.json)

</details>



This document covers auxiliary Frida scripts included with android-unpinner beyond the primary unpinning functionality. These scripts address specific anti-analysis techniques that applications may employ to detect instrumentation or debugging. For information about the main certificate unpinning script, see [Certificate Unpinning Scripts](#4.4). For details on how scripts are deployed and executed, see [Frida Gadget Deployment](#4.3).

## Overview

android-unpinner includes supplementary Frida scripts in the `android_unpinner/scripts/` directory. These scripts provide additional countermeasures against application self-defense mechanisms. Currently, the tool includes:

| Script | Purpose | Use Case |
|--------|---------|----------|
| `hide-debugger.js` | Hides debuggable state | Apps that check `ro.debuggable` property |
| `httptoolkit-unpinner.js` | Certificate pinning bypass | Primary unpinning (covered in [4.4](#4.4)) |

Sources: [android_unpinner/scripts/hide-debugger.js:1-22]()

## The hide-debugger.js Script

### Purpose

The `hide-debugger.js` script prevents applications from detecting that they are running in a debuggable state. This is necessary because android-unpinner modifies APKs to be debuggable (see [Making APKs Debuggable](#5.1)), which some security-conscious applications actively check for as an anti-tampering measure.

### Implementation Details

The script operates by hooking the Android system property retrieval mechanism:

**Hooking Strategy:**
```mermaid
flowchart TB
    APP["App Code"]
    SYSPROP["SystemProperties.get()"]
    HOOK["Frida Hook"]
    REAL["Real System Property"]
    FAKE["Fake Return Value"]
    
    APP --> SYSPROP
    SYSPROP --> HOOK
    HOOK --> CHECK{"Property == 'ro.debuggable'?"}
    CHECK -->|Yes| FAKE
    CHECK -->|No| REAL
    FAKE --> RET["Return '0'"]
    REAL --> RET2["Return actual value"]
    
    RET --> APP
    RET2 --> APP
```

Sources: [android_unpinner/scripts/hide-debugger.js:8-21]()

**Key Components:**

1. **Native Logging Setup** [android_unpinner/scripts/hide-debugger.js:1-6]()
   - Obtains `__android_log_write` native function
   - Creates a logging wrapper for debugging output
   - Logs to Android logcat with tag "frida"

2. **Java Method Hooking** [android_unpinner/scripts/hide-debugger.js:8-21]()
   - Targets `android.os.SystemProperties.get(String)` method
   - Intercepts property queries before they reach the system
   - Specifically filters for `ro.debuggable` property

3. **Selective Interception** [android_unpinner/scripts/hide-debugger.js:13-18]()
   - Only modifies behavior for `ro.debuggable` queries
   - Returns hardcoded "0" (non-debuggable state)
   - Passes through all other property requests unchanged

### Code Structure

```mermaid
classDiagram
    class NativeFunction {
        +__android_log_write
        +write(level, tag, message)
    }
    
    class JavaHook {
        +SystemProperties
        +get(name) String
    }
    
    class HookImplementation {
        +check_property_name()
        +return_fake_value()
        +passthrough()
    }
    
    NativeFunction --> JavaHook : logs interception
    JavaHook --> HookImplementation : implements
```

Sources: [android_unpinner/scripts/hide-debugger.js:1-22]()

## Script Loading and Execution

### Integration with Gadget Configuration

Scripts are loaded into the application runtime based on the Frida gadget configuration mode:

```mermaid
flowchart LR
    subgraph "Listen Mode"
        LISTEN["gadget-config-listen.json"]
        LISTEN_DESC["External connection required"]
    end
    
    subgraph "Script-Directory Mode"
        SCRIPTDIR["gadget-config-script-directory.json"]
        SCRIPTDIR_PATH["path: /data/local/tmp/android-unpinner"]
        SCRIPTDIR_AUTO["Auto-load all .js files"]
    end
    
    subgraph "Runtime Execution"
        GADGET["Frida Gadget"]
        SCRIPTS["hide-debugger.js<br/>httptoolkit-unpinner.js"]
    end
    
    LISTEN --> GADGET
    SCRIPTDIR --> GADGET
    SCRIPTDIR_PATH --> SCRIPTS
    GADGET --> SCRIPTS
```

Sources: [android_unpinner/vendor/frida/gadget-config-listen.json:1-6](), [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-8]()

### Configuration Modes

**Listen Mode** [android_unpinner/vendor/frida/gadget-config-listen.json:1-6]()
- Gadget waits for external Frida client connection
- Scripts must be injected via `frida` command-line tool
- Provides interactive debugging capabilities
- Requires network connectivity to device

**Script-Directory Mode** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-8]()
- Automatically loads all JavaScript files from `/data/local/tmp/android-unpinner`
- Scripts execute immediately on application startup
- Configuration includes `"on_change": "reload"` for development
- No external connection required for script execution

## Usage Patterns

### When to Use hide-debugger.js

The `hide-debugger.js` script should be deployed when targeting applications that implement these checks:

| Detection Method | hide-debugger.js Effectiveness |
|-----------------|-------------------------------|
| Direct `ro.debuggable` property check | ✓ Fully mitigated |
| `SystemProperties.get("ro.debuggable")` | ✓ Fully mitigated |
| Native-level debuggable checks | ✗ Not mitigated |
| Build fingerprint validation | ✗ Not applicable |

### Deployment Workflow

```mermaid
sequenceDiagram
    participant USER as User
    participant CLI as android-unpinner CLI
    participant ADB as ADB
    participant DEVICE as Device Storage
    participant APP as Target App
    
    USER->>CLI: android-unpinner all app.apk
    CLI->>ADB: push hide-debugger.js
    ADB->>DEVICE: /data/local/tmp/android-unpinner/
    CLI->>ADB: push httptoolkit-unpinner.js
    ADB->>DEVICE: /data/local/tmp/android-unpinner/
    CLI->>ADB: launch app + inject gadget
    Note over APP: Frida gadget loads
    APP->>DEVICE: read script-directory config
    DEVICE->>APP: load hide-debugger.js
    Note over APP: SystemProperties hook active
    DEVICE->>APP: load httptoolkit-unpinner.js
    Note over APP: SSL hooks active
    Note over APP: App running with protections bypassed
```

Sources: [android_unpinner/vendor/frida/gadget-config-script-directory.json:4-5]()

### Manual Script Addition

Advanced users can add custom scripts to the deployment directory:

1. **Create custom script** - Write JavaScript file with Frida API calls
2. **Copy to device** - Use `adb push custom-script.js /data/local/tmp/android-unpinner/`
3. **Script auto-loaded** - Gadget loads on next app restart due to `"on_change": "reload"`

The script-directory configuration monitors for filesystem changes and automatically reloads scripts, enabling rapid iteration during development.

## Script Architecture

### Native Function Integration

The hide-debugger.js script demonstrates the pattern for calling Android native functions from Frida:

```mermaid
flowchart TB
    subgraph "Frida JavaScript Context"
        JS["JavaScript Code"]
        NATIVE["NativeFunction Wrapper"]
        MEMORY["Memory Allocation"]
    end
    
    subgraph "Android Native Layer"
        EXPORT["Module.getExportByName()"]
        LIBC["__android_log_write in libc"]
    end
    
    JS --> NATIVE
    NATIVE --> EXPORT
    EXPORT --> LIBC
    JS --> MEMORY
    MEMORY --> LIBC
```

Sources: [android_unpinner/scripts/hide-debugger.js:1-6]()

**Key API Usage:**

- `Module.getExportByName(null, '__android_log_write')` - Locates exported function in any loaded module
- `new NativeFunction(...)` - Creates callable wrapper with type signature `'int', ['int', 'pointer', 'pointer']`
- `Memory.allocUtf8String()` - Allocates native memory for string parameters

### Java API Interception

The hook implementation follows the standard Frida Java API pattern:

```mermaid
flowchart LR
    subgraph "Java Runtime"
        CLASS["SystemProperties class"]
        METHOD["get(String) method"]
    end
    
    subgraph "Frida Hook"
        USE["Java.use()"]
        OVERLOAD["overload()"]
        IMPL["implementation"]
    end
    
    subgraph "Hook Logic"
        FILTER["Check property name"]
        FAKE["Return fake value"]
        PASSTHROUGH["Call original"]
    end
    
    CLASS --> USE
    USE --> METHOD
    METHOD --> OVERLOAD
    OVERLOAD --> IMPL
    IMPL --> FILTER
    FILTER --> FAKE
    FILTER --> PASSTHROUGH
```

Sources: [android_unpinner/scripts/hide-debugger.js:10-19]()

**Implementation Pattern:**

1. `Java.use('android.os.SystemProperties')` - Obtains Java class wrapper
2. `.get.overload('java.lang.String')` - Selects specific method signature
3. `.implementation = function(name) { ... }` - Replaces method implementation
4. `this.get.call(this, name)` - Invokes original implementation when passthrough needed

## Creating Custom Scripts

### Template Structure

Custom scripts should follow this structure for consistency with existing scripts:

| Section | Purpose | Required |
|---------|---------|----------|
| Native function setup | Access Android logging | Optional |
| `Java.perform()` block | Ensure Java VM is ready | Yes |
| Class lookup | `Java.use()` calls | Yes |
| Hook implementation | Method replacement logic | Yes |
| Logging statements | Debug output | Recommended |

### Best Practices

1. **Always wrap in Java.perform()** - Ensures Java runtime is initialized
2. **Use selective interception** - Only modify behavior when necessary, passthrough otherwise
3. **Include logging** - Use native logging for debugging visibility
4. **Handle edge cases** - Check for null values, exceptions in hooked methods
5. **Test incrementally** - Verify each hook independently before combining

## Script Execution Order

When using script-directory mode, the Frida gadget loads scripts in filesystem order:

```mermaid
flowchart TD
    GADGET["Frida Gadget Initialization"]
    SCAN["Scan /data/local/tmp/android-unpinner/"]
    SORT["Alphabetical Sort"]
    
    GADGET --> SCAN
    SCAN --> SORT
    
    SORT --> SCRIPT1["hide-debugger.js"]
    SORT --> SCRIPT2["httptoolkit-unpinner.js"]
    SORT --> SCRIPTN["... custom scripts"]
    
    SCRIPT1 --> HOOKS1["SystemProperties hooks active"]
    SCRIPT2 --> HOOKS2["SSL validation hooks active"]
    SCRIPTN --> HOOKSN["Custom hooks active"]
```

Sources: [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-8]()

**Ordering Considerations:**
- Scripts execute in alphabetical filename order
- No explicit dependency management between scripts
- Each script's hooks become active immediately upon execution
- Later scripts can potentially conflict with earlier hooks

## Limitations and Considerations

### Detection Bypass Scope

The `hide-debugger.js` script has specific limitations:

| Check Type | Mitigation Status | Notes |
|------------|-------------------|-------|
| Java-layer `SystemProperties` | ✓ Bypassed | Hooked at Java method level |
| Native property reads | ✗ Not bypassed | Would require native hooks |
| `/proc/self/status` inspection | ✗ Not addressed | Different detection method |
| Debugger port checks | ✗ Not addressed | Network-level detection |

### Performance Impact

Each loaded script adds minimal overhead:
- Hook installation occurs once at startup
- Runtime overhead limited to hooked method calls
- `hide-debugger.js` only affects `SystemProperties.get()` calls
- No background threads or polling

### Compatibility

Scripts are compatible with all Android versions supported by Frida gadget:
- Android 5.0 (API 21) and above
- All device architectures (ARM, ARM64, x86, x86_64)
- Both ART and Dalvik runtimes (where applicable)

Sources: [android_unpinner/scripts/hide-debugger.js:1-22]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This page provides quick reference materials for android-unpinner, including constants, file paths, command mappings, and lookup tables. For detailed command documentation, see [Command Reference](#10.1). For configuration file formats, see [Configuration Files](#10.2). For troubleshooting specific issues, see [Troubleshooting](#10.3).

## System Constants

The following constants are defined in [android_unpinner/__main__.py:22-27]() and used throughout the application:

| Constant | Value | Purpose |
|----------|-------|---------|
| `LIBGADGET` | `"libgadget.so"` | Filename for Frida gadget library on device |
| `LIBGADGET_CONF` | `"libgadget.config.so"` | Filename for Frida gadget configuration on device |
| `force` | `False` (default) | Global flag to skip confirmation prompts |
| `gadget_config_file` | `gadget_config_file_script_directory` (default) | Active gadget configuration mode |

Sources: [android_unpinner/__main__.py:22-27]()

## File System Layout

The following diagram shows the complete file structure and key code entities:

```mermaid
graph TB
    ROOT["android_unpinner/"]
    
    MAIN["__main__.py"]
    JDWP["jdwplib.py"]
    
    VENDOR["vendor/"]
    FRIDA["vendor/frida/"]
    BUILD["vendor/build_tools/"]
    PLATFORM["vendor/platform_tools/"]
    FRIDA_TOOLS["vendor/frida-tools/"]
    
    SCRIPTS["scripts/"]
    UNPIN_JS["scripts/httptoolkit-unpinner.js"]
    HIDE_JS["scripts/hide-debugger.js"]
    
    GADGETS["vendor/frida/gadget/"]
    GADGET_ARM["libgadget-arm.so"]
    GADGET_ARM64["libgadget-arm64.so"]
    GADGET_X86["libgadget-x86.so"]
    GADGET_X86_64["libgadget-x86_64.so"]
    
    CONFIGS["vendor/frida/gadget-config/"]
    LISTEN_CFG["listen.config.so"]
    SCRIPT_CFG["script-directory.config.so"]
    
    BUILD_BINS["build_tools/[platform]/"]
    AAPT2["aapt2"]
    ZIPALIGN["zipalign"]
    APKSIGNER["apksigner"]
    
    PLATFORM_BINS["platform_tools/[platform]/"]
    ADB["adb"]
    
    KEYSTORE["build_tools/android-unpinner.jks"]
    
    ROOT --> MAIN
    ROOT --> JDWP
    ROOT --> VENDOR
    ROOT --> SCRIPTS
    
    VENDOR --> FRIDA
    VENDOR --> BUILD
    VENDOR --> PLATFORM
    VENDOR --> FRIDA_TOOLS
    
    SCRIPTS --> UNPIN_JS
    SCRIPTS --> HIDE_JS
    
    FRIDA --> GADGETS
    FRIDA --> CONFIGS
    
    GADGETS --> GADGET_ARM
    GADGETS --> GADGET_ARM64
    GADGETS --> GADGET_X86
    GADGETS --> GADGET_X86_64
    
    CONFIGS --> LISTEN_CFG
    CONFIGS --> SCRIPT_CFG
    
    BUILD --> BUILD_BINS
    BUILD --> KEYSTORE
    
    BUILD_BINS --> AAPT2
    BUILD_BINS --> ZIPALIGN
    BUILD_BINS --> APKSIGNER
    
    PLATFORM --> PLATFORM_BINS
    PLATFORM_BINS --> ADB
```

Sources: [android_unpinner/__main__.py:1-471](), [README.md:74-94]()

## Device File Paths

When deployed to an Android device, files are placed in the following locations:

| Location | Content | Purpose |
|----------|---------|---------|
| `/data/local/tmp/libgadget.so` | Frida gadget native library | Copied during `copy_files()` |
| `/data/local/tmp/libgadget.config.so` | Gadget configuration | Copied during `copy_files()` |
| `/data/local/tmp/android-unpinner/` | Unpinning scripts | Script directory for gadget |
| `/data/data/{package_name}/libgadget.so` | Frida gadget (app-specific) | Copied during JDWP injection |
| `/data/data/{package_name}/libgadget.config.so` | Gadget config (app-specific) | Copied during JDWP injection |

Sources: [android_unpinner/__main__.py:170-191](), [android_unpinner/__main__.py:225-233]()

## Command-to-Function Mapping

```mermaid
graph LR
    subgraph "CLI Commands"
        ALL["all"]
        INSTALL["install"]
        PATCH["patch_apks"]
        PUSH["push_resources"]
        START["start_app"]
        LIST["list_packages"]
        PKG["package_name"]
        GET["get_apks"]
    end
    
    subgraph "Implementation Functions"
        ALL_CMD["all_cmd()"]
        INSTALL_CMD["install_cmd()"]
        PATCH_CMD["patch_apks()"]
        PUSH_CMD["push_resources()"]
        START_CMD["start_app()"]
        LIST_CMD["list_packages()"]
        PKG_CMD["package_name()"]
        GET_CMD["get_apks()"]
    end
    
    subgraph "Core Functions"
        PATCH_FILE["patch_apk_file()"]
        PATCH_FILES["patch_apk_files()"]
        INSTALL_APK["install_apk()"]
        COPY_FILES["copy_files()"]
        START_DEV["start_app_on_device()"]
        GET_PKGS["get_packages()"]
        XAPK["find_apks_in_xapk()"]
        PROC_XAPK["process_xapks()"]
    end
    
    ALL --> ALL_CMD
    INSTALL --> INSTALL_CMD
    PATCH --> PATCH_CMD
    PUSH --> PUSH_CMD
    START --> START_CMD
    LIST --> LIST_CMD
    PKG --> PKG_CMD
    GET --> GET_CMD
    
    ALL_CMD --> PROC_XAPK
    ALL_CMD --> PATCH_FILES
    ALL_CMD --> INSTALL_APK
    ALL_CMD --> COPY_FILES
    ALL_CMD --> START_DEV
    
    INSTALL_CMD --> PROC_XAPK
    INSTALL_CMD --> INSTALL_APK
    
    PATCH_CMD --> PROC_XAPK
    PATCH_CMD --> PATCH_FILES
    
    PUSH_CMD --> COPY_FILES
    
    START_CMD --> START_DEV
    
    LIST_CMD --> GET_PKGS
    
    GET_CMD --> GET_PKGS
    
    PATCH_FILES --> PATCH_FILE
    PROC_XAPK --> XAPK
```

Sources: [android_unpinner/__main__.py:247-470]()

## Command Line Options

The following table maps CLI options to their implementation callbacks and effects:

| Option | Short | Type | Callback | Global Variable | Effect |
|--------|-------|------|----------|-----------------|--------|
| `--verbose` | `-v` | Count | `_verbosity` | N/A | Sets logging level (INFO/DEBUG) |
| `--force` | `-f` | Flag | `_force` | `force` | Skips confirmation prompts |
| `--listen` | `-l` | Flag | `_listen` | `gadget_config_file` | Uses listen mode instead of script-directory |
| `--device` | `-d` | String | `_device` | N/A | Calls `set_device()` for multi-device support |

Sources: [android_unpinner/__main__.py:252-324]()

## Architecture Detection and Mapping

The system detects device architecture and maps it to appropriate Frida gadget files:

| ADB Property Value | Normalized Name | Gadget File |
|-------------------|-----------------|-------------|
| `armeabi-v7a` | `arm` | `libgadget-arm.so` |
| `arm64-v8a` | `arm64` | `libgadget-arm64.so` |
| `x86` | `x86` | `libgadget-x86.so` |
| `x86_64` | `x86_64` | `libgadget-x86_64.so` |

The detection occurs at [android_unpinner/__main__.py:176-180]() using:
```python
abi = adb("shell getprop ro.product.cpu.abi").stdout.strip()
if abi == "armeabi-v7a":
    abi = "arm"
gadget_file = gadget_files.get(abi, gadget_files["arm64"])
```

Default fallback: `arm64` if architecture is not recognized.

Sources: [android_unpinner/__main__.py:176-180]()

## Platform Detection

Host platform detection determines which native binaries to use:

| Python `sys.platform` | Platform Directory | Binary Extensions |
|----------------------|-------------------|------------------|
| `darwin` | `darwin/` | No extension (ELF) |
| `linux` | `linux/` | No extension (ELF) |
| `win32` | `win32/` | `.exe`, `.bat` |

Sources: [README.md:10]()

## JDWP Workflow Constants

The following constants and values are used during JDWP injection:

| Constant | Value | Purpose |
|----------|-------|---------|
| Breakpoint class | `Landroid/app/Activity;` | Target class for breakpoint |
| Breakpoint method | `onCreate` | Method to break at |
| JDWP connection | `127.0.0.1:{local_port}` | Localhost connection via ADB forward |
| Forward type | `jdwp:{pid}` | ADB forward target |

The JDWP injection sequence:
1. Set debug app: `am set-debug-app -w {package_name}`
2. Start activity: `am start -n {activity}`
3. Get PID: `pidof {package_name}`
4. Forward JDWP: `forward tcp:0 jdwp:{pid}`
5. Connect to `127.0.0.1:{local_port}`
6. Set breakpoint on `android.app.Activity.onCreate`
7. Execute shell commands to copy gadget
8. Load gadget via `System.load()`
9. Resume VM

Sources: [android_unpinner/__main__.py:193-239]()

## File Naming Conventions

| Input File | Output File Pattern | Example |
|------------|-------------------|---------|
| `app.apk` | `app.unpinned.apk` | Patched APK |
| `app.xapk` | `app_extracted/*.apk` | Extracted split APKs |
| Split APK | `{name}.unpinned.apk` | Each split is patched |

The naming logic is implemented at [android_unpinner/__main__.py:59-71]():
- Check if filename already ends with `.unpinned` to avoid double-patching
- Append `.unpinned` before the file extension
- XAPK extraction creates `{basename}_extracted/` directory

Sources: [android_unpinner/__main__.py:59-71](), [android_unpinner/__main__.py:107-153]()

## Logging Configuration

Verbosity levels and their effects:

| `-v` Count | Logger Level | JDWP Logger Level | Path Display | Level Display |
|-----------|--------------|------------------|--------------|---------------|
| 0 | INFO | WARNING | Hidden | Hidden |
| 1 | INFO | INFO | Hidden | Shown |
| 2+ | DEBUG | DEBUG | Hidden | Shown |

Configuration: [android_unpinner/__main__.py:252-268]()

Sources: [android_unpinner/__main__.py:252-268]()

## APK Processing Pipeline Flow

```mermaid
flowchart LR
    INPUT["Input: APK/XAPK"]
    
    XAPK_CHECK["find_apks_in_xapk()"]
    PROCESS["process_xapks()"]
    
    PATCH_FILE["patch_apk_file()"]
    PATCH_FILES["patch_apk_files()"]
    
    FRIDA_TOOLS["frida_tools.apk.make_debuggable()"]
    ZIPALIGN["build_tools.zipalign()"]
    SIGN["build_tools.sign()"]
    
    OUTPUT["Output: *.unpinned.apk"]
    
    INPUT --> PROCESS
    PROCESS --> XAPK_CHECK
    XAPK_CHECK --> PATCH_FILES
    PATCH_FILES --> PATCH_FILE
    
    PATCH_FILE --> FRIDA_TOOLS
    FRIDA_TOOLS --> ZIPALIGN
    ZIPALIGN --> SIGN
    SIGN --> OUTPUT
```

**Function Responsibilities:**

- `process_xapks()`: Detects and extracts XAPKs, returns list of APKs
- `find_apks_in_xapk()`: Extracts `.apk` files from `.xapk` ZIP archive
- `patch_apk_files()`: Iterates over APKs, skips already-patched files
- `patch_apk_file()`: Orchestrates single APK patching
- `frida_tools.apk.make_debuggable()`: Modifies AndroidManifest.xml binary
- `build_tools.zipalign()`: Optimizes APK alignment for Android
- `build_tools.sign()`: Signs APK with bundled keystore

Sources: [android_unpinner/__main__.py:30-72](), [android_unpinner/__main__.py:107-167]()

## Error Handling Patterns

Common error conditions and their handling:

| Condition | Check Location | Exception/Action |
|-----------|---------------|------------------|
| No device connected | `ensure_device_connected()` | `RuntimeError("No device connected via ADB.")` |
| File overwrite | `patch_apk_file()`, `get_apks()` | Confirm via `click.confirm()` or use `--force` |
| Multiple package names | `all_cmd()` | `RuntimeError("Detected multiple APKs...")` |
| Package not found | `get_apks()` | `RuntimeError(f"Could not find package: {package}")` |
| App launch timeout | `start_app_on_device()` | Retry 5 times with 1s delay |

Sources: [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:344-349](), [android_unpinner/__main__.py:447-448](), [android_unpinner/__main__.py:203-213]()

## Vendor Module Structure

The vendor modules follow a consistent pattern:

| Module | Key Exports | Platform-Specific |
|--------|-------------|------------------|
| `vendor.platform_tools` | `adb()`, `set_device()` | Yes (darwin/linux/win32) |
| `vendor.build_tools` | `zipalign()`, `sign()`, `package_name()` | Yes (darwin/linux/win32) |
| `vendor.frida_tools` | `apk.make_debuggable()` | No (pure Python) |
| `vendor` (root) | `gadget_files`, `gadget_config_file_*` | Yes (arm/arm64/x86/x86_64) |

All vendored binaries are bundled in the package and automatically selected based on runtime detection.

Sources: [android_unpinner/__main__.py:15-20](), [README.md:84-91]()

## ADB Command Patterns

Common ADB command patterns used throughout the codebase:

| Operation | Command Pattern | Example Location |
|-----------|----------------|------------------|
| Get state | `adb("get-state")` | [__main__.py:77]() |
| Get packages | `adb("shell pm list packages")` | [__main__.py:243]() |
| Get property | `adb("shell getprop {prop}")` | [__main__.py:177]() |
| Install single | `adb("install --no-incremental {apk}")` | [__main__.py:104]() |
| Install multiple | `adb("install-multiple --no-incremental {apks}")` | [__main__.py:102]() |
| Uninstall | `adb("uninstall {package}")` | [__main__.py:98]() |
| Push file | `adb("push {src} {dst}")` | [__main__.py:182-186]() |
| Pull file | `adb("pull {src} {dst}")` | [__main__.py:464]() |
| Shell command | `adb("shell {cmd}")` | [__main__.py:196-200]() |
| Port forward | `adb("forward tcp:0 jdwp:{pid}")` | [__main__.py:215]() |

All commands go through the `adb()` wrapper function which handles platform-specific binary selection and device targeting.

Sources: [android_unpinner/__main__.py:75-239](), [android_unpinner/__main__.py:242-464]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This page provides a complete reference for all CLI commands available in android-unpinner. Each command is documented with its purpose, arguments, options, and usage examples.

For information about the overall CLI architecture and design, see [CLI Interface](#3.1). For conceptual workflows and getting started guides, see [Getting Started](#2).

## Command Structure

The android-unpinner CLI provides two entry points (`android-unpinner` and `aup`) with multiple subcommands that address different stages of the unpinning workflow. The following diagram shows how commands relate to the core operations:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        MAIN["android-unpinner / aup<br/>(cli group)"]
    end
    
    subgraph "Full Workflow Commands"
        ALL["all<br/>Complete end-to-end workflow"]
    end
    
    subgraph "Individual Stage Commands"
        PATCH["patch_apks<br/>APK modification only"]
        INSTALL["install<br/>Device installation only"]
        PUSH["push_resources<br/>Gadget deployment only"]
        START["start_app<br/>Injection only"]
    end
    
    subgraph "Utility Commands"
        LIST["list_packages<br/>Device package enumeration"]
        PKG_NAME["package_name<br/>Local APK inspection"]
        GET["get_apks<br/>Device APK extraction"]
    end
    
    MAIN --> ALL
    MAIN --> PATCH
    MAIN --> INSTALL
    MAIN --> PUSH
    MAIN --> START
    MAIN --> LIST
    MAIN --> PKG_NAME
    MAIN --> GET
    
    ALL -.->|invokes| PATCH
    ALL -.->|invokes| INSTALL
    ALL -.->|invokes| PUSH
    ALL -.->|invokes| START
```

**Sources:** [android_unpinner/__main__.py:247-470]()

## Command-to-Function Mapping

The following diagram maps CLI commands to their implementing functions, showing how user-facing commands translate to internal operations:

```mermaid
graph LR
    subgraph "CLI Commands"
        CMD_ALL["all"]
        CMD_INSTALL["install"]
        CMD_PATCH["patch_apks"]
        CMD_PUSH["push_resources"]
        CMD_START["start_app"]
        CMD_LIST["list_packages"]
        CMD_PKG["package_name"]
        CMD_GET["get_apks"]
    end
    
    subgraph "Handler Functions"
        all_cmd["all_cmd()"]
        install_cmd["install_cmd()"]
        patch_apks_fn["patch_apks()"]
        push_resources_fn["push_resources()"]
        start_app_fn["start_app()"]
        list_packages_fn["list_packages()"]
        package_name_fn["package_name()"]
        get_apks_fn["get_apks()"]
    end
    
    subgraph "Core Operations"
        process_xapks["process_xapks()"]
        patch_apk_files["patch_apk_files()"]
        install_apk["install_apk()"]
        copy_files["copy_files()"]
        start_app_on_device["start_app_on_device()"]
        get_packages["get_packages()"]
    end
    
    CMD_ALL --> all_cmd
    CMD_INSTALL --> install_cmd
    CMD_PATCH --> patch_apks_fn
    CMD_PUSH --> push_resources_fn
    CMD_START --> start_app_fn
    CMD_LIST --> list_packages_fn
    CMD_PKG --> package_name_fn
    CMD_GET --> get_apks_fn
    
    all_cmd --> process_xapks
    all_cmd --> patch_apk_files
    all_cmd --> install_apk
    all_cmd --> copy_files
    all_cmd --> start_app_on_device
    
    install_cmd --> process_xapks
    install_cmd --> install_apk
    
    patch_apks_fn --> process_xapks
    patch_apks_fn --> patch_apk_files
    
    push_resources_fn --> copy_files
    
    start_app_fn --> start_app_on_device
    
    list_packages_fn --> get_packages
```

**Sources:** [android_unpinner/__main__.py:327-470]()

## Global Options

Global options can be applied to most commands and affect their behavior. These options are implemented as Click callbacks that modify global state or logging configuration.

| Option | Short | Type | Description | Applicable Commands |
|--------|-------|------|-------------|---------------------|
| `--verbose` | `-v` | Flag (count) | Increase logging verbosity. Can be passed twice for DEBUG level. | All except `package_name` |
| `--force` | `-f` | Flag | Skip all confirmation prompts and overwrite existing files without asking. | `all`, `install`, `patch_apks`, `push_resources`, `start_app`, `get_apks` |
| `--listen` | `-l` | Flag | Configure Frida gadget in listen mode instead of script execution mode. | `all`, `push_resources` |
| `--device` | `-d` | String | Specify device serial number when multiple devices are connected via ADB. | `all`, `install`, `push_resources`, `start_app`, `list_packages`, `get_apks` |

### Verbosity Levels

The `--verbose` flag controls logging output through three levels:

| Verbosity | Command | Logging Behavior |
|-----------|---------|------------------|
| 0 (default) | (none) | INFO level for main logger, WARNING for `jdwplib` |
| 1 | `-v` | INFO level for all loggers |
| 2 | `-vv` | DEBUG level for all loggers |

**Sources:** [android_unpinner/__main__.py:252-279](), [android_unpinner/__main__.py:282-324]()

## Command Catalog

### `all` - Complete Unpinning Workflow

Executes the full unpinning workflow: patch APK(s), install to device, deploy Frida resources, and inject gadget into running app.

**Syntax:**
```bash
android-unpinner all [OPTIONS] APK_FILES...
```

**Arguments:**
- `APK_FILES` - One or more APK or XAPK files. Multiple files are treated as split APKs for the same package.

**Options:**
- All global options (`-v`, `-f`, `-l`, `-d`)

**Behavior:**
1. Processes XAPK files by extracting contained APKs
2. Validates all APKs have the same package name
3. Patches APKs to make them debuggable (creates `*.unpinned.apk` files)
4. Zipaligns and re-signs patched APKs
5. Uninstalls existing app installation (with confirmation unless `--force`)
6. Installs patched APK(s) via ADB
7. Detects device architecture and copies matching Frida gadget
8. Copies unpinning scripts to `/data/local/tmp/android-unpinner/`
9. Starts app in debug mode (suspended)
10. Establishes JDWP connection and injects Frida gadget
11. Resumes app execution with unpinning active

**Examples:**
```bash
# Basic usage
android-unpinner all myapp.apk

# With split APKs
android-unpinner all base.apk config.arm64_v8a.apk config.en.apk

# Process XAPK file
android-unpinner all myapp.xapk

# Skip confirmations and enable verbose logging
android-unpinner all -f -v myapp.apk

# Use listen mode (expose Frida server instead of running scripts)
android-unpinner all -l myapp.apk

# Target specific device
android-unpinner all -d emulator-5554 myapp.apk
```

**Sources:** [android_unpinner/__main__.py:327-357]()

### `install` - Install APK to Device

Installs one or more APK files to the connected Android device without patching or injecting.

**Syntax:**
```bash
android-unpinner install [OPTIONS] APK_FILES...
```

**Arguments:**
- `APK_FILES` - One or more APK or XAPK files to install

**Options:**
- Global: `-v`, `-f`, `-d`

**Behavior:**
1. Processes XAPK files if provided
2. Extracts package name from first APK
3. Uninstalls existing installation if present (with confirmation)
4. Installs APK(s) using `adb install` or `adb install-multiple` for split APKs
5. Uses `--no-incremental` flag to ensure clean installation

**Examples:**
```bash
# Install single APK
android-unpinner install app.unpinned.apk

# Install split APKs
android-unpinner install base.unpinned.apk config.*.apk

# Force installation without confirmation
android-unpinner install -f app.unpinned.apk
```

**Sources:** [android_unpinner/__main__.py:359-378](), [android_unpinner/__main__.py:82-105]()

### `patch_apks` - Patch APKs for Debugging

Modifies APK files to enable debugging without installing them. Creates new `*.unpinned.apk` files.

**Syntax:**
```bash
android-unpinner patch_apks [OPTIONS] APKS...
```

**Arguments:**
- `APKS` - One or more APK or XAPK files to patch

**Options:**
- Global: `-v`, `-f`

**Behavior:**
1. Processes XAPK files by extracting APKs
2. Skips APKs already ending in `.unpinned.apk`
3. For each APK:
   - Modifies AndroidManifest.xml to set `android:debuggable="true"`
   - Saves as `<original-name>.unpinned.apk`
   - Runs `zipalign` for optimization
   - Re-signs with bundled keystore
4. Reuses existing patched files if present (logs warning)

**Examples:**
```bash
# Patch single APK
android-unpinner patch_apks myapp.apk
# Creates: myapp.unpinned.apk

# Patch multiple APKs
android-unpinner patch_apks base.apk split_config.arm64_v8a.apk

# Overwrite existing patched files
android-unpinner patch_apks -f myapp.apk
```

**Sources:** [android_unpinner/__main__.py:380-394](), [android_unpinner/__main__.py:53-72](), [android_unpinner/__main__.py:30-51]()

### `push_resources` - Deploy Frida Components

Copies Frida gadget library and unpinning scripts to the device without modifying or installing any APK.

**Syntax:**
```bash
android-unpinner push_resources [OPTIONS]
```

**Arguments:** None

**Options:**
- Global: `-v`, `-f`, `-l`, `-d`

**Behavior:**
1. Detects device architecture via `getprop ro.product.cpu.abi`
2. Selects matching Frida gadget binary:
   - `armeabi-v7a` → `frida-gadget-arm.so`
   - `arm64-v8a` → `frida-gadget-arm64.so`
   - `x86` → `frida-gadget-x86.so`
   - `x86_64` → `frida-gadget-x86_64.so`
3. Copies gadget to `/data/local/tmp/libgadget.so`
4. Copies gadget configuration to `/data/local/tmp/libgadget.config.so`
5. Copies all scripts from `scripts/` directory to `/data/local/tmp/android-unpinner/`
6. Lists active scripts for confirmation

**Architecture Mapping:**
```mermaid
graph LR
    ADB["adb shell getprop ro.product.cpu.abi"]
    
    subgraph "Device Architecture"
        ARM32["armeabi-v7a"]
        ARM64["arm64-v8a"]
        X86["x86"]
        X86_64["x86_64"]
    end
    
    subgraph "Gadget Selection"
        G_ARM["frida-gadget-arm.so"]
        G_ARM64["frida-gadget-arm64.so"]
        G_X86["frida-gadget-x86.so"]
        G_X86_64["frida-gadget-x86_64.so"]
    end
    
    ADB --> ARM32
    ADB --> ARM64
    ADB --> X86
    ADB --> X86_64
    
    ARM32 --> G_ARM
    ARM64 --> G_ARM64
    X86 --> G_X86
    X86_64 --> G_X86_64
```

**Examples:**
```bash
# Deploy with default script-directory mode
android-unpinner push_resources

# Deploy with listen mode (Frida server)
android-unpinner push_resources -l

# Deploy to specific device
android-unpinner push_resources -d emulator-5554
```

**Sources:** [android_unpinner/__main__.py:396-405](), [android_unpinner/__main__.py:170-191]()

### `start_app` - Inject Frida into Running App

Starts an installed app in debug mode and injects the Frida gadget via JDWP.

**Syntax:**
```bash
android-unpinner start_app [OPTIONS] PACKAGE_NAME
```

**Arguments:**
- `PACKAGE_NAME` - Android package identifier (e.g., `com.example.app`)

**Options:**
- Global: `-v`, `-f`, `-d`

**Behavior:**
1. Enables debug mode for the package: `am set-debug-app -w`
2. Resolves main activity using `pm resolve-activity`
3. Starts the activity with `am start`
4. Waits for process to appear (up to 5 seconds)
5. Obtains process ID via `pidof`
6. Sets up ADB port forwarding to JDWP port
7. Establishes JDWP connection
8. Sets breakpoint on `android.app.Activity.onCreate`
9. Advances to breakpoint
10. Executes shell commands via JDWP to copy gadget files:
    - `/data/local/tmp/libgadget.so` → `/data/data/{package}/libgadget.so`
    - `/data/local/tmp/libgadget.config.so` → `/data/data/{package}/libgadget.config.so`
11. Loads gadget via `System.load()`
12. Resumes VM execution

**JDWP Injection Sequence:**
```mermaid
sequenceDiagram
    participant CLI as "start_app command"
    participant ADB as "ADB"
    participant Device as "Android Device"
    participant JDWP as "JDWP Client"
    participant App as "Target App"
    
    CLI->>ADB: am set-debug-app -w {package}
    CLI->>ADB: am start {activity}
    CLI->>ADB: pidof {package}
    ADB-->>CLI: PID
    CLI->>ADB: forward tcp:0 jdwp:{pid}
    ADB-->>CLI: local_port
    
    CLI->>JDWP: Connect to 127.0.0.1:{local_port}
    JDWP->>App: Set breakpoint on Activity.onCreate
    
    App-->>JDWP: Breakpoint hit
    JDWP->>App: exec("cp /data/local/tmp/libgadget.so ...")
    JDWP->>App: exec("cp /data/local/tmp/libgadget.config.so ...")
    JDWP->>App: System.load("/data/data/{package}/libgadget.so")
    JDWP->>App: Resume VM
    
    App-->>CLI: Running with Frida active
```

**Examples:**
```bash
# Inject into app
android-unpinner start_app com.example.myapp

# With verbose logging to see JDWP protocol details
android-unpinner start_app -vv com.example.myapp

# Target specific device
android-unpinner start_app -d emulator-5554 com.example.myapp
```

**Sources:** [android_unpinner/__main__.py:407-416](), [android_unpinner/__main__.py:193-240]()

### `list_packages` - Enumerate Device Packages

Lists all packages installed on the connected Android device.

**Syntax:**
```bash
android-unpinner list_packages [OPTIONS]
```

**Arguments:** None

**Options:**
- Global: `-v`, `-d`

**Behavior:**
1. Ensures device is connected
2. Executes `adb shell pm list packages`
3. Parses output to extract package names (removes `package:` prefix)
4. Sorts packages alphabetically
5. Prints one package per line

**Examples:**
```bash
# List all packages
android-unpinner list_packages

# Filter results with grep
android-unpinner list_packages | grep com.example

# Target specific device
android-unpinner list_packages -d emulator-5554
```

**Sources:** [android_unpinner/__main__.py:418-427](), [android_unpinner/__main__.py:242-245]()

### `package_name` - Extract APK Package Name

Extracts and displays the package name from a local APK file without connecting to a device.

**Syntax:**
```bash
android-unpinner package_name APK_FILE
```

**Arguments:**
- `APK_FILE` - Path to local APK file

**Options:** None

**Behavior:**
1. Uses `aapt2 dump badging` to extract package information
2. Parses output to find package name
3. Prints package name to stdout

**Examples:**
```bash
# Get package name
android-unpinner package_name myapp.apk
# Output: com.example.myapp

# Use in scripts
PKG=$(android-unpinner package_name myapp.apk)
echo "Installing $PKG..."
```

**Sources:** [android_unpinner/__main__.py:429-434]()

### `get_apks` - Extract APKs from Device

Retrieves APK files for an installed package from the device and saves them locally.

**Syntax:**
```bash
android-unpinner get_apks [OPTIONS] PACKAGE OUTDIR
```

**Arguments:**
- `PACKAGE` - Package name to extract (e.g., `com.example.app`)
- `OUTDIR` - Output directory for extracted APK files

**Options:**
- Global: `-v`, `-f`, `-d`

**Behavior:**
1. Verifies package is installed on device
2. Queries APK paths using `pm path {package}`
3. Creates output directory if it doesn't exist
4. For each APK path:
   - Pulls file from device using `adb pull`
   - Saves with original filename
   - Prompts before overwriting existing files (unless `--force`)

**Examples:**
```bash
# Extract APKs for a package
android-unpinner get_apks com.example.app ./extracted_apks/

# Force overwrite existing files
android-unpinner get_apks -f com.example.app ./apks/

# Extract from specific device
android-unpinner get_apks -d emulator-5554 com.android.chrome ./chrome_apks/
```

**Sources:** [android_unpinner/__main__.py:436-467]()

## XAPK Handling

Several commands (`all`, `install`, `patch_apks`) automatically detect and process XAPK files. The XAPK processing workflow is transparent to the user:

```mermaid
flowchart TD
    INPUT["APK_FILES argument"]
    CHECK{".xapk extension?"}
    EXTRACT["Extract XAPK<br/>find_apks_in_xapk()"]
    EXTRACTED["List of extracted APK paths"]
    PASSTHROUGH["Use original path"]
    PROCESS["Process APK files"]
    
    INPUT --> CHECK
    CHECK -->|Yes| EXTRACT
    CHECK -->|No| PASSTHROUGH
    EXTRACT --> EXTRACTED
    PASSTHROUGH --> EXTRACTED
    EXTRACTED --> PROCESS
```

**XAPK Processing Details:**
- Detects files with `.xapk` extension (case-insensitive)
- Extracts to `{filename}_extracted/` directory by default
- Recursively searches for all `.apk` files within the archive
- Warns if extraction directory already exists
- Returns list of all found APK paths

**Sources:** [android_unpinner/__main__.py:107-168]()

## Common Command Workflows

The following diagram shows typical command combinations for common use cases:

```mermaid
graph TB
    subgraph "Quick Start (One Command)"
        UC1["android-unpinner all app.apk"]
    end
    
    subgraph "Step-by-Step Workflow"
        UC2A["android-unpinner patch_apks app.apk"]
        UC2B["android-unpinner install app.unpinned.apk"]
        UC2C["android-unpinner push_resources"]
        UC2D["android-unpinner start_app com.example.app"]
        
        UC2A --> UC2B
        UC2B --> UC2C
        UC2C --> UC2D
    end
    
    subgraph "Device APK Modification"
        UC3A["android-unpinner list_packages"]
        UC3B["android-unpinner get_apks com.example.app ./apks"]
        UC3C["android-unpinner all ./apks/*.apk"]
        
        UC3A --> UC3B
        UC3B --> UC3C
    end
    
    subgraph "Re-injection (Already Installed)"
        UC4A["android-unpinner push_resources"]
        UC4B["android-unpinner start_app com.example.app"]
        
        UC4A --> UC4B
    end
```

**Sources:** [android_unpinner/__main__.py:327-470]()

## Error Handling and Validation

Commands perform various validations before executing operations:

| Validation | Commands | Error Behavior |
|------------|----------|----------------|
| Device connected | All except `patch_apks`, `package_name` | Raises `RuntimeError` via `ensure_device_connected()` |
| Single package name | `all` | Raises `RuntimeError` if multiple packages detected in split APKs |
| Package exists on device | `get_apks`, `start_app` (indirect) | Raises `RuntimeError` if package not found |
| File exists | All file operations | Prompts for confirmation if `--force` not set |
| Process startup timeout | `start_app` | Retries `pidof` up to 5 times with 1-second delays |

**Sources:** [android_unpinner/__main__.py:75-80](), [android_unpinner/__main__.py:193-240](), [android_unpinner/__main__.py:442-467]()

## Exit Codes and Success Messages

All commands that complete successfully print `All done! 🎉` and exit with code 0. Failures raise exceptions that result in non-zero exit codes and error tracebacks (enhanced by `rich.traceback`).

**Sources:** [android_unpinner/__main__.py:249](), [android_unpinner/__main__.py:356-467]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_unpinner/vendor/__init__.py](android_unpinner/vendor/__init__.py)
- [android_unpinner/vendor/build_tools/android-unpinner.jks](android_unpinner/vendor/build_tools/android-unpinner.jks)
- [android_unpinner/vendor/frida/gadget-config-listen.json](android_unpinner/vendor/frida/gadget-config-listen.json)
- [android_unpinner/vendor/frida/gadget-config-script-directory.json](android_unpinner/vendor/frida/gadget-config-script-directory.json)
- [httptoolkit-pinning-demo.apk](httptoolkit-pinning-demo.apk)

</details>



This page provides a reference for all configuration files bundled with android-unpinner. These files control the behavior of Frida gadget during runtime instrumentation and provide cryptographic materials for APK signing. For details on how Frida gadget is deployed and configured, see [Frida Gadget Deployment](#4.3). For information about the unpinning scripts that execute within Frida, see [Certificate Unpinning Scripts](#4.4).

## Configuration File Types

android-unpinner bundles three types of configuration files:

| File Type | Count | Purpose | Location |
|-----------|-------|---------|----------|
| Frida Gadget Configurations | 2 | Control Frida gadget interaction mode | `android_unpinner/vendor/frida/` |
| Java Keystore | 1 | Sign modified APKs with debug certificate | `android_unpinner/vendor/build_tools/` |

## Frida Gadget Configuration Files

The Frida gadget requires a configuration file to determine its interaction mode. android-unpinner includes two pre-configured gadget configuration files that are deployed to the target device alongside the gadget binary.

### Configuration Modes

```mermaid
graph TB
    subgraph "Configuration Selection"
        CLI["CLI --listen flag"]
        CLI -->|--listen| LISTEN_MODE["Listen Mode"]
        CLI -->|default| SCRIPT_MODE["Script Directory Mode"]
    end
    
    subgraph "Listen Mode"
        LISTEN_CFG["gadget-config-listen.json"]
        LISTEN_CFG --> WAIT["Frida waits for external client connection"]
        WAIT --> TCP["TCP port available for frida-tools"]
    end
    
    subgraph "Script Directory Mode"
        SCRIPT_CFG["gadget-config-script-directory.json"]
        SCRIPT_CFG --> LOAD["Frida loads scripts from directory"]
        LOAD --> UNPIN["httptoolkit-unpinner.js executed automatically"]
        LOAD --> HIDE["hide-debugger.js executed automatically"]
    end
    
    style LISTEN_MODE fill:#f9f9f9
    style SCRIPT_MODE fill:#f9f9f9
```

**Sources:** [android_unpinner/vendor/__init__.py:12-13](), [android_unpinner/vendor/frida/gadget-config-listen.json:1-5](), [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7]()

### Listen Mode Configuration

The listen mode configuration instructs Frida gadget to wait for an external client to connect via TCP. This mode is selected when the `--listen` flag is passed to any command.

**File:** `android_unpinner/vendor/frida/gadget-config-listen.json`

```json
{
  "interaction": {
    "type": "listen"
  }
}
```

**Characteristics:**
- Frida gadget opens a TCP socket and waits for connection
- Requires manual script injection using external Frida tools (e.g., `frida-ps`, `frida`)
- Provides interactive debugging and script development
- Does not automatically execute unpinning scripts

**Sources:** [android_unpinner/vendor/frida/gadget-config-listen.json:1-5]()

### Script Directory Mode Configuration

The script directory mode configuration instructs Frida gadget to automatically load and execute all JavaScript files from a specified directory. This is the default mode.

**File:** `android_unpinner/vendor/frida/gadget-config-script-directory.json`

```json
{
  "interaction": {
    "type": "script-directory",
    "path": "/data/local/tmp/android-unpinner",
    "on_change": "reload"
  }
}
```

**Field Definitions:**

| Field | Value | Purpose |
|-------|-------|---------|
| `interaction.type` | `"script-directory"` | Specifies automatic script loading mode |
| `interaction.path` | `"/data/local/tmp/android-unpinner"` | Directory path on Android device containing scripts |
| `interaction.on_change` | `"reload"` | Auto-reload scripts if directory contents change |

**Characteristics:**
- Automatically executes all `.js` files in `/data/local/tmp/android-unpinner/`
- Includes `httptoolkit-unpinner.js` and `hide-debugger.js` by default
- Enables file-watching for live script updates during development
- No external client connection required

**Sources:** [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7]()

## Configuration File References in Code

The configuration file paths are centrally defined in the vendor module initialization file:

```mermaid
graph LR
    subgraph "android_unpinner/vendor/__init__.py"
        INIT["Vendor Module"]
        LISTEN_VAR["gadget_config_file_listen"]
        SCRIPT_VAR["gadget_config_file_script_directory"]
    end
    
    subgraph "Configuration Files"
        LISTEN_FILE["frida/gadget-config-listen.json"]
        SCRIPT_FILE["frida/gadget-config-script-directory.json"]
    end
    
    subgraph "Runtime Usage"
        JDWP["JDWP Injection System"]
        DEVICE["Android Device: /data/local/tmp/"]
    end
    
    INIT --> LISTEN_VAR
    INIT --> SCRIPT_VAR
    LISTEN_VAR --> LISTEN_FILE
    SCRIPT_VAR --> SCRIPT_FILE
    LISTEN_FILE --> JDWP
    SCRIPT_FILE --> JDWP
    JDWP --> DEVICE
```

**Sources:** [android_unpinner/vendor/__init__.py:12-13]()

### Code Constants

The configuration file paths are exposed as module-level constants in [android_unpinner/vendor/__init__.py:12-13]():

```python
gadget_config_file_script_directory = here / "frida/gadget-config-script-directory.json"
gadget_config_file_listen = here / "frida/gadget-config-listen.json"
```

These constants are imported by the JDWP injection system to determine which configuration file to deploy based on the `--listen` CLI flag.

**Sources:** [android_unpinner/vendor/__init__.py:1-14]()

## APK Signing Keystore

The Java keystore file contains the debug certificate used to sign modified APKs after making them debuggable.

**File:** `android_unpinner/vendor/build_tools/android-unpinner.jks`

### Keystore Properties

| Property | Value |
|----------|-------|
| Format | Java KeyStore (JKS) |
| Certificate CN | `android-unpinner` |
| Key Type | RSA |
| Usage | Debug signing only |
| Password | (embedded in signing logic) |

### Signing Workflow

```mermaid
flowchart LR
    subgraph "APK Modification"
        MANIFEST["Modified AndroidManifest.xml"]
        ZIPALIGN["Zipaligned APK"]
    end
    
    subgraph "Signing Process"
        KEYSTORE["android-unpinner.jks"]
        APKSIGNER["apksigner tool"]
    end
    
    subgraph "Output"
        SIGNED["Signed APK"]
        INSTALL["Ready for installation"]
    end
    
    MANIFEST --> ZIPALIGN
    ZIPALIGN --> APKSIGNER
    KEYSTORE --> APKSIGNER
    APKSIGNER --> SIGNED
    SIGNED --> INSTALL
```

**Sources:** [android_unpinner/vendor/build_tools/android-unpinner.jks:1-14]()

The keystore is referenced by the build tools wrapper when invoking `apksigner`. Since this is a debug certificate included in the repository, it allows consistent signing across all users without requiring certificate generation. The certificate is **not suitable for production use** and should only be used for security testing purposes.

**Security Note:** The keystore password is embedded in the codebase and is intentionally weak since this is a debug certificate meant for testing purposes only. Applications signed with this certificate should never be distributed to end users.

**Sources:** [android_unpinner/vendor/build_tools/android-unpinner.jks:1-14]()

## Configuration File Deployment

The following diagram shows how configuration files are deployed from the host machine to the Android device during the injection process:

```mermaid
graph TB
    subgraph "Host Machine: Vendored Files"
        LISTEN_SRC["gadget-config-listen.json"]
        SCRIPT_SRC["gadget-config-script-directory.json"]
        GADGET_SRC["frida-gadget-{arch}.so"]
        UNPIN_SRC["httptoolkit-unpinner.js"]
    end
    
    subgraph "Selection Logic"
        FLAG{CLI --listen flag?}
    end
    
    subgraph "Android Device: /data/local/tmp/android-unpinner/"
        CFG_DST["libgadget.config.so"]
        GADGET_DST["libgadget.so"]
        SCRIPTS["*.js files"]
    end
    
    subgraph "Target App Process"
        APP["System.load()"]
        FRIDA["Frida Runtime"]
    end
    
    FLAG -->|Yes| LISTEN_SRC
    FLAG -->|No| SCRIPT_SRC
    LISTEN_SRC --> CFG_DST
    SCRIPT_SRC --> CFG_DST
    GADGET_SRC --> GADGET_DST
    UNPIN_SRC --> SCRIPTS
    
    GADGET_DST --> APP
    CFG_DST --> APP
    SCRIPTS --> FRIDA
    APP --> FRIDA
```

**Sources:** [android_unpinner/vendor/__init__.py:6-13]()

### Deployment Details

1. **Configuration Selection**: Based on CLI flags, either `gadget-config-listen.json` or `gadget-config-script-directory.json` is selected
2. **File Transfer**: Selected configuration file is pushed to device via ADB as `libgadget.config.so` (Frida's expected configuration filename)
3. **Script Deployment**: If using script-directory mode, all `.js` files are pushed to `/data/local/tmp/android-unpinner/`
4. **Gadget Loading**: The configuration file is automatically discovered by Frida gadget when `libgadget.so` is loaded
5. **Execution**: Gadget reads configuration and either listens for connections or loads scripts from the directory

The `.config.so` file extension is intentional—Frida gadget automatically searches for configuration files matching the pattern `libgadget.config.so` in the same directory as `libgadget.so`.

**Sources:** [android_unpinner/vendor/__init__.py:12-13]()

## Summary Table

| Configuration File | Mode | Auto-executes Scripts | Requires External Client | Default |
|-------------------|------|----------------------|-------------------------|---------|
| `gadget-config-listen.json` | Listen | No | Yes | No |
| `gadget-config-script-directory.json` | Script Directory | Yes | No | **Yes** |
| `android-unpinner.jks` | N/A (Signing) | N/A | N/A | N/A |

**Sources:** [android_unpinner/vendor/__init__.py:12-13](), [android_unpinner/vendor/frida/gadget-config-listen.json:1-5](), [android_unpinner/vendor/frida/gadget-config-script-directory.json:1-7](), [android_unpinner/vendor/build_tools/android-unpinner.jks:1-14]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This page provides solutions to common issues encountered when using android-unpinner. It covers error messages, diagnostic procedures, and platform-specific problems organized by the stage of the unpinning workflow where they occur.

For detailed information about system architecture and how components interact, see [Architecture](#3). For command-line usage reference, see [Command Reference](#10.1).

---

## Troubleshooting Workflow

The following diagram maps error categories to the pipeline stages where they typically occur:

```mermaid
flowchart TD
    START["User executes command"] --> CHECK_DEVICE{"Device connected?"}
    
    CHECK_DEVICE -->|No| ERR_DEVICE["Device Connection Errors<br/>RuntimeError: No device connected"]
    CHECK_DEVICE -->|Yes| CHECK_INPUT{"Valid APK/XAPK?"}
    
    CHECK_INPUT -->|No| ERR_INPUT["Input File Errors<br/>BadZipFile, FileNotFoundError"]
    CHECK_INPUT -->|Yes| PATCH["patch_apk_file()"]
    
    PATCH -->|Fails| ERR_PATCH["APK Patching Errors<br/>frida-tools errors"]
    PATCH -->|Success| BUILD["zipalign() + sign()"]
    
    BUILD -->|Fails| ERR_BUILD["Build Tool Errors<br/>CalledProcessError"]
    BUILD -->|Success| INSTALL["install_apk()"]
    
    INSTALL -->|Fails| ERR_INSTALL["Installation Errors<br/>INSTALL_FAILED_*"]
    INSTALL -->|Success| PUSH["copy_files()"]
    
    PUSH -->|Fails| ERR_PUSH["Resource Copy Errors<br/>adb push failures"]
    PUSH -->|Success| START_APP["start_app_on_device()"]
    
    START_APP -->|PID timeout| ERR_PID["Process Detection Errors<br/>Timeout on pidof"]
    START_APP -->|JDWP fails| ERR_JDWP["JDWP Injection Errors<br/>Connection refused"]
    START_APP -->|Success| RUNTIME["Script execution"]
    
    RUNTIME -->|Fails| ERR_RUNTIME["Runtime Errors<br/>Wrong gadget, script failures"]
    RUNTIME -->|Success| SUCCESS["Unpinning active"]
```

**Sources:** [android_unpinner/__main__.py:75-240]()

---

## Device Connection Problems

### No Device Connected

**Error Message:**
```
RuntimeError: No device connected via ADB.
```

**Cause:** The `ensure_device_connected()` function at [android_unpinner/__main__.py:75-79]() fails when `adb get-state` returns a non-zero exit code.

**Solutions:**

| Step | Command | Expected Result |
|------|---------|-----------------|
| 1. Check USB connection | Verify physical cable connection | Device visible in system |
| 2. Verify ADB recognizes device | `adb devices` | Device listed with serial number |
| 3. Check USB debugging enabled | Device Settings → Developer Options → USB Debugging | Setting enabled |
| 4. Authorize computer | Check device screen | "Allow USB debugging?" prompt accepted |
| 5. Restart ADB server | `adb kill-server && adb start-server` | ADB daemon restarted |

**Platform-Specific Notes:**

- **Linux:** User may need to be in `plugdev` group or configure udev rules
- **Windows:** Install device-specific USB drivers from manufacturer
- **macOS:** May require granting Terminal/iTerm security permissions

**Sources:** [android_unpinner/__main__.py:75-79]()

---

### Multiple Devices Connected

**Error:** Commands target wrong device or fail with ambiguous device error.

**Solution:** Use the `--device` flag to specify the target device serial number.

```bash
# List connected devices
adb devices

# Specify device in android-unpinner commands
android-unpinner all --device 1A2B3C4D5E6F app.apk
```

**Code Reference:** The device selection is handled by `set_device()` at [android_unpinner/__main__.py:313-315]() via the `device_option` decorator at [android_unpinner/__main__.py:318-324]().

**Sources:** [android_unpinner/__main__.py:313-324](), [README.md:34-46]()

---

## APK Processing Errors

### XAPK Extraction Failures

**Error Messages:**
```
Error: 'file.xapk' is not a valid ZIP file.
An unexpected error occurred: ...
```

**Cause:** The `find_apks_in_xapk()` function at [android_unpinner/__main__.py:107-153]() encounters invalid XAPK format.

**Solutions:**

1. **Verify XAPK integrity:**
   ```bash
   # Test if XAPK is valid ZIP
   unzip -t file.xapk
   ```

2. **Re-download the XAPK** from a trusted source like [apkpure.com](https://apkpure.com/)

3. **Manual extraction:** Extract XAPK manually and patch individual APKs:
   ```bash
   unzip file.xapk -d extracted/
   android-unpinner patch_apks extracted/*.apk
   ```

**Sources:** [android_unpinner/__main__.py:107-153](), [README.md:44-46]()

---

### Package Name Conflicts

**Error Message:**
```
RuntimeError: Detected multiple APKs with different package names, aborting.
```

**Cause:** When processing split APKs, all must belong to the same package. Check at [android_unpinner/__main__.py:345-349]().

**Solution:** Ensure all APK files passed to the command have the same package name:

```bash
# Check package names of all APKs
android-unpinner package-name base.apk
android-unpinner package-name config.arm64_v8a.apk

# Only pass APKs with matching package names
android-unpinner all base.apk config.arm64_v8a.apk
```

**Sources:** [android_unpinner/__main__.py:345-349](), [android_unpinner/__main__.py:431-433]()

---

### APK Patching Failures

**Error:** Errors from `frida-tools` when modifying `AndroidManifest.xml`.

**Debugging Steps:**

```mermaid
flowchart LR
    START["Patching fails"] --> CHECK_APK{"APK already<br/>debuggable?"}
    
    CHECK_APK -->|Yes| SKIP["Skip already<br/>patched APK"]
    CHECK_APK -->|No| CHECK_CORRUPT{"APK corrupted<br/>or invalid?"}
    
    CHECK_CORRUPT -->|Yes| REDOWNLOAD["Re-download APK"]
    CHECK_CORRUPT -->|No| CHECK_MANIFEST{"AndroidManifest.xml<br/>malformed?"}
    
    CHECK_MANIFEST -->|Yes| UNSUPPORTED["APK uses unsupported<br/>format features"]
    CHECK_MANIFEST -->|No| FORCE["Try --force flag"]
```

**Common Issues:**

1. **APK already patched:** The tool detects `.unpinned` suffix and skips. See [android_unpinner/__main__.py:59-63]().

2. **Corrupted APK:** Verify APK integrity with `aapt2 dump badging app.apk`

3. **Unsupported APK format:** Some APKs use non-standard manifest formats that `frida-tools.apk.make_debuggable()` cannot parse.

**Sources:** [android_unpinner/__main__.py:30-51](), [android_unpinner/__main__.py:53-72]()

---

## Installation Failures

### Installation Error Codes

Common ADB installation errors and their solutions:

| Error Code | Cause | Solution |
|------------|-------|----------|
| `INSTALL_FAILED_ALREADY_EXISTS` | App installed with different signature | Uninstall existing app first |
| `INSTALL_FAILED_INSUFFICIENT_STORAGE` | Low device storage | Free up space on device |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | Signature mismatch | Use `--force` to auto-uninstall |
| `INSTALL_FAILED_INVALID_APK` | Corrupted or invalid APK | Re-patch APK from original |
| `INSTALL_PARSE_FAILED_NO_CERTIFICATES` | APK not signed | Ensure `sign()` completed successfully |

**Force Installation:** The `--force` flag at [android_unpinner/__main__.py:287-294]() automatically answers "yes" to the uninstall prompt at [android_unpinner/__main__.py:91-95]().

```bash
android-unpinner all --force app.apk
```

**Sources:** [android_unpinner/__main__.py:82-105](), [android_unpinner/__main__.py:287-294]()

---

### Split APK Installation Issues

**Error:** Installation fails with multiple APKs.

**Cause:** The `install-multiple` command at [android_unpinner/__main__.py:102]() requires all split APKs.

**Solution:**

1. Ensure all split APKs are provided:
   ```bash
   android-unpinner all base.apk config.arm64_v8a.apk config.en.apk
   ```

2. For XAPK files, let the tool handle extraction:
   ```bash
   android-unpinner all app.xapk
   ```

3. Check available splits on device:
   ```bash
   android-unpinner get-apks com.example.app ./output
   ls output/
   ```

**Sources:** [android_unpinner/__main__.py:100-104](), [android_unpinner/__main__.py:442-466]()

---

## JDWP Injection Problems

### Process ID Timeout

**Error Message:**
```
Timeout...
subprocess.CalledProcessError: Command 'adb shell pidof com.example.app' returned non-zero exit status
```

**Cause:** The `start_app_on_device()` function at [android_unpinner/__main__.py:202-213]() cannot obtain the process ID within 5 attempts.

**Diagnostic Flow:**

```mermaid
flowchart TD
    START["PID timeout"] --> CHECK_START{"App started?"}
    
    CHECK_START -->|No| CHECK_ACTIVITY{"Launch activity<br/>resolved?"}
    CHECK_START -->|Yes| CHECK_NAME{"Package name<br/>correct?"}
    
    CHECK_ACTIVITY -->|No| FIX_ACTIVITY["App has no launchable activity<br/>or activity resolution failed"]
    CHECK_ACTIVITY -->|Yes| CHECK_DEBUGGABLE{"App debuggable?"}
    
    CHECK_DEBUGGABLE -->|No| FIX_PATCH["Re-patch APK"]
    CHECK_DEBUGGABLE -->|Yes| CHECK_LOGS["Check logcat for crashes"]
    
    CHECK_NAME -->|No| FIX_NAME["Verify package name"]
    CHECK_NAME -->|Yes| CHECK_RUNNING{"App running in<br/>background?"}
    
    CHECK_RUNNING -->|Yes| KILL["Kill app and retry"]
    CHECK_RUNNING -->|No| CHECK_LOGS
```

**Solutions:**

1. **Verify activity resolution:**
   ```bash
   adb shell cmd package resolve-activity --brief com.example.app
   ```

2. **Check logcat for crashes:**
   ```bash
   adb logcat -d | grep -i "example.app"
   ```

3. **Manually verify PID:**
   ```bash
   adb shell pidof com.example.app
   ```

4. **Increase verbosity:**
   ```bash
   android-unpinner all -vv app.apk
   ```

**Sources:** [android_unpinner/__main__.py:193-240]()

---

### JDWP Connection Failures

**Error:** Connection refused or timeout when establishing JDWP connection.

**Cause:** Port forwarding fails or JDWP service not available.

**Code Flow:**

```mermaid
sequenceDiagram
    participant CLI as "start_app_on_device()"
    participant ADB as "adb forward"
    participant JDWP as "JDWPClient"
    participant App as "Target App"
    
    CLI->>ADB: forward tcp:0 jdwp:{pid}
    ADB-->>CLI: local_port
    CLI->>JDWP: Connect to 127.0.0.1:local_port
    
    alt Connection Success
        JDWP->>App: Handshake
        App-->>JDWP: JDWP-Handshake
        JDWP->>JDWP: advance_to_breakpoint()
    else Connection Failure
        JDWP--xCLI: ConnectionRefusedError
    end
```

**Solutions:**

1. **Check port forwarding:**
   ```bash
   adb forward --list
   ```

2. **Verify app is debuggable:**
   ```bash
   adb shell run-as com.example.app
   # Should succeed without permission error
   ```

3. **Check ADB server logs:**
   ```bash
   adb kill-server
   ADB_TRACE=all adb start-server
   ```

4. **Verify JDWP process:**
   ```bash
   adb jdwp
   # Should list PID of debuggable processes
   ```

**Sources:** [android_unpinner/__main__.py:214-240]()

---

### Breakpoint Not Reached

**Error:** JDWP connection succeeds but `advance_to_breakpoint()` times out.

**Cause:** The tool waits for `android.app.Activity.onCreate` at [android_unpinner/__main__.py:222-224](), but app doesn't use standard Activity lifecycle.

**Workarounds:**

1. **Check if app uses React Native, Flutter, or Unity:** These frameworks may have different initialization patterns.

2. **Try listen mode:** Configure gadget to expose a server instead:
   ```bash
   android-unpinner all --listen app.apk
   ```
   Then connect with Frida client manually:
   ```bash
   frida -H localhost:27042 -f com.example.app
   ```

3. **Check app architecture:** Some apps use native code only and have no Java Activity.

**Sources:** [android_unpinner/__main__.py:218-238](), [android_unpinner/__main__.py:303-310]()

---

## Runtime and Script Execution Issues

### Wrong Architecture Gadget

**Symptom:** App crashes immediately after gadget injection or fails to load library.

**Cause:** Architecture mismatch between selected gadget and device CPU.

**Diagnostic Decision Tree:**

```mermaid
flowchart TD
    START["App crashes after injection"] --> CHECK_ARCH{"Check device<br/>architecture"}
    
    CHECK_ARCH --> GET_ABI["adb shell getprop ro.product.cpu.abi"]
    GET_ABI --> COMPARE{"Does gadget<br/>match ABI?"}
    
    COMPARE -->|armeabi-v7a| ARM["Should use<br/>frida-gadget-arm.so"]
    COMPARE -->|arm64-v8a| ARM64["Should use<br/>frida-gadget-arm64.so"]
    COMPARE -->|x86| X86["Should use<br/>frida-gadget-x86.so"]
    COMPARE -->|x86_64| X86_64["Should use<br/>frida-gadget-x86_64.so"]
    
    ARM --> VERIFY_COPY["Verify gadget copied:<br/>ls /data/local/tmp/libgadget.so"]
    ARM64 --> VERIFY_COPY
    X86 --> VERIFY_COPY
    X86_64 --> VERIFY_COPY
```

**Automatic Detection:** The `copy_files()` function at [android_unpinner/__main__.py:176-180]() automatically selects the correct gadget, with special handling for `armeabi-v7a` → `arm` mapping.

**Manual Verification:**

```bash
# Check device architecture
adb shell getprop ro.product.cpu.abi

# Check copied gadget size (should be ~20MB)
adb shell ls -lh /data/local/tmp/libgadget.so

# Check app's native libraries
adb shell pm dump com.example.app | grep -i "nativeLibraryPath"
```

**Sources:** [android_unpinner/__main__.py:170-190]()

---

### Certificate Pinning Still Active

**Symptom:** App successfully starts but certificate pinning still blocks proxy traffic.

**Possible Causes:**

| Cause | Check | Solution |
|-------|-------|----------|
| Script not loaded | Check logs for "Active frida scripts" | Verify scripts in `/data/local/tmp/android-unpinner/` |
| Custom pinning library | App uses non-standard SSL library | Add custom hooks to script |
| Native code pinning | Pinning implemented in C/C++ | May require additional native hooks |
| Runtime check | App detects Frida | Use `hide-debugger.js` script |

**Verification Steps:**

1. **Check scripts are active:**
   ```bash
   adb shell ls /data/local/tmp/android-unpinner/
   # Should show httptoolkit-unpinner.js
   ```

2. **Verify gadget configuration:**
   ```bash
   adb shell cat /data/local/tmp/libgadget.config.so
   # Should show script-directory configuration
   ```

3. **Increase verbosity to see Frida output:**
   ```bash
   android-unpinner all -vv app.apk
   ```

4. **Try listen mode for manual debugging:**
   ```bash
   android-unpinner all --listen app.apk
   # Then connect with frida-tools for interactive debugging
   ```

**Sources:** [android_unpinner/__main__.py:185-190](), [android_unpinner/__main__.py:303-310](), [README.md:9]()

---

## Platform-Specific Issues

### Linux: Permission Denied on ADB

**Error:**
```
adb: insufficient permissions for device
```

**Solution:** Configure udev rules for Android devices:

```bash
# Create udev rules file
sudo tee /etc/udev/rules.d/51-android.rules > /dev/null <<EOF
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666", GROUP="plugdev"
EOF

# Reload rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# Reconnect device
```

**Sources:** Platform-specific ADB implementation, referenced in README.md

---

### Windows: APK Path Issues

**Symptom:** Commands fail with path-related errors on Windows.

**Solution:** Use proper path quoting:

```bash
# Avoid spaces in paths
android-unpinner all "C:\Users\Name\Desktop\app.apk"

# Or use forward slashes
android-unpinner all C:/Users/Name/Desktop/app.apk
```

**Sources:** Path handling in [android_unpinner/__main__.py:8]() using `pathlib.Path`

---

### macOS: Unsigned Binary Warnings

**Symptom:** macOS warns about bundled binaries (adb, aapt2, etc.) being from unidentified developer.

**Solution:**

1. Allow binaries in System Preferences:
   - System Preferences → Security & Privacy → General
   - Click "Allow Anyway" for blocked binary

2. Or, use `xattr` to remove quarantine:
   ```bash
   # Find installation directory
   python -c "import android_unpinner; print(android_unpinner.__file__)"
   
   # Remove quarantine from all binaries
   xattr -dr com.apple.quarantine /path/to/android_unpinner/vendor/
   ```

**Sources:** Cross-platform support architecture

---

## Diagnostic Commands

### Quick Health Check

Run these commands to verify system state:

```bash
# 1. Check device connection
adb devices

# 2. Verify android-unpinner is installed
android-unpinner --help

# 3. Test ADB communication
adb shell echo "test"

# 4. Check available packages on device
android-unpinner list-packages | head

# 5. Test package name extraction
android-unpinner package-name your-app.apk

# 6. Verify verbosity and logging
android-unpinner -vv list-packages
```

**Sources:** [android_unpinner/__main__.py:418-426](), [android_unpinner/__main__.py:429-433]()

---

### Verbose Logging

Enable detailed logging to diagnose issues:

```bash
# Level 0 (default): INFO level, hide jdwplib details
android-unpinner all app.apk

# Level 1 (-v): INFO level, show all logs
android-unpinner all -v app.apk

# Level 2 (-vv): DEBUG level, maximum verbosity
android-unpinner all -vv app.apk
```

**Logging Configuration:** The verbosity callback at [android_unpinner/__main__.py:252-268]() controls log levels:
- `-v` count 0: INFO with jdwplib at WARNING
- `-v` count 1: INFO for all loggers
- `-v` count 2+: DEBUG for all loggers

**Sources:** [android_unpinner/__main__.py:252-268](), [android_unpinner/__main__.py:271-279]()

---

### Manual Workflow for Debugging

Break the `all` command into individual steps to isolate problems:

```mermaid
flowchart LR
    PATCH["1. patch_apks<br/>app.apk"] --> INSTALL["2. install<br/>app.unpinned.apk"]
    INSTALL --> PUSH["3. push_resources"]
    PUSH --> START["4. start_app<br/>com.example.app"]
    
    PATCH -.->|"Check output"| PATCH_OUT["app.unpinned.apk"]
    INSTALL -.->|"Verify"| INSTALL_CHECK["adb shell pm list packages"]
    PUSH -.->|"Verify"| PUSH_CHECK["adb shell ls /data/local/tmp/"]
    START -.->|"Verify"| START_CHECK["adb shell pidof"]
```

**Step-by-Step Commands:**

```bash
# Step 1: Patch APK only
android-unpinner patch_apks app.apk
ls -lh app.unpinned.apk

# Step 2: Install patched APK
android-unpinner install app.unpinned.apk
adb shell pm list packages | grep example

# Step 3: Push Frida resources
android-unpinner push_resources
adb shell ls -lh /data/local/tmp/libgadget.so

# Step 4: Start app with injection
android-unpinner start_app com.example.app
adb shell pidof com.example.app
```

**Sources:** [android_unpinner/__main__.py:327-466]()

---

## Getting Help

If troubleshooting steps don't resolve your issue:

1. **Gather diagnostic information:**
   ```bash
   # Device info
   adb shell getprop ro.build.version.release
   adb shell getprop ro.product.cpu.abi
   
   # Package info
   android-unpinner package-name app.apk
   
   # Run with maximum verbosity
   android-unpinner all -vv app.apk 2>&1 | tee debug.log
   ```

2. **Check existing issues:** Search [GitHub issues](https://github.com/mitmproxy/android-unpinner/issues)

3. **File a bug report** with:
   - Full command executed
   - Complete error output with `-vv` flag
   - Device architecture and Android version
   - APK source (if shareable)

**Sources:** [README.md:1-94]()