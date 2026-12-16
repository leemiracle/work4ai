<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 10 Reference · fetched 2026-11-16 -->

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

