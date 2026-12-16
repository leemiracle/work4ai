<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [SNAPSHOT_HASH](SNAPSHOT_HASH)
- [enginehash.csv](enginehash.csv)
- [frida.js](frida.js)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)
- [scripts/enginehash.tmp.csv](scripts/enginehash.tmp.csv)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the **reFlutter** framework. It serves as a technical reference for engineers onboarding to the project to understand how Flutter's internal structures are mapped and modified.

## Core Concepts

### Snapshot Hash
A unique 32-character hexadecimal identifier extracted from the Flutter application binary (`libapp.so` or `App`). It represents the specific version of the Dart VM snapshot used by the application. reFlutter uses this hash to identify the correct engine version and matching patches.
*   **Implementation**: The `elff()` function in `reflutter/utils.py` performs a regex search `([a-f\d]{32})` on the binary to find this hash.
*   **Code Pointers**: 
    *   [reflutter/utils.py:102-118]() (Extraction logic)
    *   [enginehash.csv:1-66]() (Mapping of hashes to engine commits)

### Engine Commit
The specific Git commit hash of the Flutter engine source code. This is required to synchronize the engine source to the exact state used by a target application before applying reFlutter patches.
*   **Implementation**: Mapped in `enginehash.csv` against the `Snapshot_Hash`.
*   **Code Pointers**:
    *   [reflutter/__init__.py:96-99]() (Usage in `_build_engine`)
    *   [enginehash.csv:1-5]() (Data definition)

### libapp.so / App
The compiled Dart application code. On Android, this is typically `libapp.so` (found in `lib/arm64-v8a/` or `lib/armeabi-v7a/`). On iOS, it is a Mach-O binary named `App` inside the `App.framework`.
*   **Implementation**: reFlutter extracts these from APK/IPA files to determine the snapshot hash.
*   **Code Pointers**:
    *   [reflutter/__init__.py:36-63]() (Extraction logic in `_patch_file`)
    *   [frida.js:10-22]() (Module resolution in Frida)

### _kDartIsolateSnapshotInstructions
A symbol in the `libapp.so` or `App` binary that marks the start of the Dart isolate's executable instructions. Code offsets found in `dump.dart` are relative to this address.
*   **Usage**: Used in Frida scripts to calculate the absolute memory address of a function for hooking.
*   **Code Pointers**:
    *   [README.md:122-128]() (Instructions for finding via `readelf`)
    *   [frida.js:4-4]() (Reference in `dumpOffset` comment)

## Technical Terms & Jargon

### Patch Dump (-p)
A specific build mode that modifies the Flutter engine to output class information, function signatures, and code offsets to a file named `dump.dart` upon application execution.
*   **Implementation**: Triggered by the `-p` flag in the CLI, which passes `patch_dump=True` to `utils.patch_source()`.
*   **Code Pointers**:
    *   [reflutter/__init__.py:120-126]() (CLI Argument definition)
    *   [reflutter/__init__.py:109-109]() (Passing to `patch_source`)

### Invisible Proxying
A Burp Suite configuration required for reFlutter network interception. Since reFlutter patches the socket layer to redirect traffic to a specific IP/Port (default `8083`), Burp must handle the requests without standard proxy headers.
*   **Implementation**: Patched in `socket.cc`.
*   **Code Pointers**:
    *   [README.md:44-52]() (Configuration instructions)
    *   [reflutter/utils.py:128-176]() (IP encoding logic via `convert_ip_fix`)

### Gclient Sync
A tool from Google's `depot_tools` used to manage dependencies for the Flutter engine build. reFlutter uses it to ensure the environment is ready for a custom engine compilation.
*   **Implementation**: Executed during the Docker build or GitHub Actions workflow after resetting the engine to a specific commit.
*   **Code Pointers**:
    *   [.github/workflows/main.yml:43-44]() (CI implementation)
    *   [Dockerfile:24-24]() (Docker implementation)

## System Architecture Mapping

The following diagram bridges the high-level reverse engineering workflow with the specific code entities responsible for each stage.

### Workflow to Code Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Extract Hash"]
        B["Download Patched Engine"]
        C["Repackage App"]
        D["Runtime Analysis"]
    end

    subgraph "Code Entity Space"
        A1["utils.elff()"]
        A2["reflutter.utils.check_libapp_hash()"]
        
        B1["reflutter.utils.replace_flutter_lib()"]
        B2["GitHub Releases (ios-v2-HASH)"]
        
        C1["reflutter.utils.zip_dir()"]
        C2["uber-apk-signer.jar"]
        
        D1["frida.js"]
        D2["dump.dart"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 -- "Downloads from" --> B2
    C --> C1
    C1 -- "Requires" --> C2
    D --> D1
    D1 -- "Uses offsets from" --> D2
```
**Sources:** 
*   [reflutter/utils.py:102-118]()
*   [reflutter/utils.py:71-99]()
*   [reflutter/utils.py:34-69]()
*   [.github/workflows/main.yml:60-68]()
*   [frida.js:1-80]()

### Engine Build Data Flow

This diagram illustrates how a Snapshot Hash is transformed into a custom-built engine artifact.

```mermaid
graph LR
    subgraph "Input"
        SH["Snapshot Hash"]
        EC["Engine_commit"]
    end

    subgraph "Processing (reflutter/__init__.py)"
        BE["_build_engine()"]
        PS["utils.patch_source()"]
    end

    subgraph "Compilation (Dockerfile / CI)"
        GN["gn --android-cpu=arm64"]
        NJ["ninja -C out/android_release_arm64"]
    end

    subgraph "Output"
        SO["libflutter.so"]
        FR["Flutter.framework"]
    end

    SH --> BE
    EC --> BE
    BE --> PS
    PS -- "Modify C++ source" --> GN
    GN --> NJ
    NJ --> SO
    NJ --> FR
```
**Sources:**
*   [reflutter/__init__.py:77-111]()
*   [Dockerfile:24-24]()
*   [.github/workflows/main.yml:46-51]()

## Abbreviations Table

| Abbreviation | Full Name | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **ABI** | Application Binary Interface | Refers to target architectures like `arm64-v8a` or `armeabi-v7a`. | [Dockerfile:14-16]() |
| **ELF** | Executable and Linkable Format | The binary format for `libapp.so`. | [reflutter/utils.py:102]() |
| **IPA** | iOS App Store Package | The target file format for iOS patching. | [reflutter/__init__.py:127]() |
| **APK** | Android Package Kit | The target file format for Android patching. | [reflutter/__init__.py:127]() |
| **GN** | Generate Ninja | Meta-build system used by the Flutter engine. | [Dockerfile:24-24]() |

**Sources:**
*   [reflutter/utils.py:102-118]()
*   [reflutter/__init__.py:120-143]()
*   [Dockerfile:1-28]()