<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 5 APK Modification Details · fetched 2026-11-16 -->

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

