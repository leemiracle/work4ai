<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 6 Vendor Dependencies · fetched 2026-11-16 -->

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

