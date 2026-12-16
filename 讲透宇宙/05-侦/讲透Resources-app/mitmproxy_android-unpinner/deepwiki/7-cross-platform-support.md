<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 7 Cross-Platform Support · fetched 2026-11-16 -->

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

