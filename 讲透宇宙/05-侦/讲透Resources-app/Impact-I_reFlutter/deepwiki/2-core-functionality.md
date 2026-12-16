<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 2 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)

</details>



This page provides a high-level technical overview of reFlutter's primary operations. reFlutter is a framework designed to facilitate the reverse engineering of Flutter applications by patching them to enable traffic interception, SSL bypassing, and metadata extraction.

## Overview of Core System

reFlutter's core functionality is divided into two execution paths controlled by the CLI entry point:

1.  **Application Patching**: The default flow which modifies an existing APK or IPA by replacing its internal Flutter engine with a pre-patched version.
2.  **Engine Building**: A specialized flow (triggered by `-b`) used to generate new patched engine binaries from source for specific Flutter versions.

The system relies on a mapping between Flutter Engine commits and Snapshot Hashes to ensure compatibility between the patched engine and the application's ahead-of-time (AOT) compiled Dart code.

### High-Level Execution Flow
The following diagram illustrates how the `main()` function in `reflutter/__init__.py` routes execution based on user input.

```mermaid
flowchart TD
    Start["main()"] --> CheckBuild{"args.build_engine?"}
    CheckBuild -- "Yes (-b)" --> CallBuild["_build_engine()"]
    CheckBuild -- "No" --> CheckTarget{"args.target?"}
    CheckTarget -- "APK/IPA" --> CallPatch["_patch_file()"]
    CheckTarget -- "None" --> ShowUsage["print_usage()"]

    subgraph "Engine Space"
    CallBuild --> PatchSource["utils.patch_source()"]
    end

    subgraph "Application Space"
    CallPatch --> Extract["Extract libapp.so/App"]
    Extract --> GetHash["utils.elff()"]
    GetHash --> Replace["utils.replace_flutter_lib()"]
    end
```
Sources: [reflutter/__init__.py:112-143](), [reflutter/__init__.py:22-74](), [reflutter/__init__.py:77-109]()

## Patching Flutter Applications

The patching process is the most common use case. It automates the extraction of a Flutter app, identifies its version, and injects a modified `libflutter.so` (Android) or `Flutter.framework` (iOS).

### The Patching Workflow
1.  **Extraction**: The `_patch_file` function extracts the contents of the target archive into a `release` directory [reflutter/__init__.py:32-34]().
2.  **Version Detection**: It searches for the Dart AOT snapshot (e.g., `libapp.so`) and uses `utils.elff()` to extract the 32-character Snapshot Hash [reflutter/__init__.py:35-63]().
3.  **Library Replacement**: `utils.replace_flutter_lib()` is called to download the matching patched engine from GitHub Releases and overwrite the original engine files in the extracted folder [reflutter/utils.py:187-210]().
4.  **Repackaging**: The modified files are zipped back into a new archive using `utils.zip_dir()`, preserving compression settings where necessary (e.g., `ZIP_STORED` for certain Android configurations) [reflutter/utils.py:34-69]().

For a deep dive into the extraction logic and proxy injection, see [Patching Flutter Applications](#2.1).

Sources: [reflutter/__init__.py:22-74](), [reflutter/utils.py:102-118](), [reflutter/utils.py:187-210]()

## Building Custom Flutter Engines

When a specific Flutter version is not yet supported or a custom patch is required, reFlutter can build the engine from source. This process is managed by the `_build_engine` function.

### Engine Building Logic
1.  **Commit Resolution**: The tool looks up the `Engine_commit` associated with the provided snapshot hash in `enginehash.csv` [reflutter/__init__.py:85-99]().
2.  **Source Patching**: `utils.patch_source()` modifies the Flutter engine source code. It targets files like `dart.cc` for class dumping and `socket.cc` for traffic redirection [reflutter/utils.py:419-425]().
3.  **Compilation**: The engine is compiled using the standard Flutter `gn` and `ninja` build system, often within a controlled environment like the provided `Dockerfile` [README.md:153-188]().

For details on the specific code transformations applied during the build, see [Building Custom Flutter Engines](#2.2).

Sources: [reflutter/__init__.py:77-109](), [reflutter/utils.py:419-567]()

## Command Line Interface

The CLI serves as the primary interface for users. It supports flags for enabling the "dump" mode (which outputs class metadata to `dump.dart` at runtime) and for specifying whether to patch an existing file or build a new engine.

### CLI Mapping to Code Entities
The following diagram maps CLI arguments to the internal variables and functions they control.

```mermaid
flowchart LR
    subgraph "CLI Inputs"
    ARG_B["-b / --build-engine"]
    ARG_P["-p / --patch-dump"]
    ARG_T["target (pos. arg)"]
    end

    subgraph "Internal State (reflutter/__init__.py)"
    VAR_BE["build_engine (bool)"]
    VAR_PD["patch_dump (bool)"]
    end

    subgraph "Core Functions"
    FN_BE["_build_engine()"]
    FN_PF["_patch_file()"]
    end

    ARG_B --> VAR_BE
    ARG_P --> VAR_PD
    ARG_T --> FN_PF
    VAR_BE -- "True" --> FN_BE
    VAR_PD -- "Passed to" --> FN_BE
    VAR_PD -- "Passed to" --> FN_PF
```
Sources: [reflutter/__init__.py:17-19](), [reflutter/__init__.py:112-143]()

For a complete list of commands and environment variables used in Docker builds, see [Command Line Interface](#2.3).

## Key Capabilities

Through the core processes described above, reFlutter enables:
*   **Traffic Monitoring**: Redirecting internal Flutter `HttpClient` traffic to a proxy like Burp Suite by patching `socket.cc` [README.md:11-12](), [reflutter/utils.py:12-13]().
*   **Metadata Extraction**: Printing classes, functions, and fields to a `dump.dart` file [README.md:12-13](), [reflutter/utils.py:454-536]().
*   **Offset Identification**: Calculating absolute code offsets for functions to facilitate Frida hooking [README.md:13]().
*   **SSL Pinning Bypass**: Modifying the engine's verification logic to ignore certificate errors [README.md:54]().

Sources: [reflutter/utils.py:419-567](), [README.md:9-15]()

---

