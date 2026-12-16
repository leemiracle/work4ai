# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter.py](blutter.py)

</details>



## Introduction to Blutter

Blutter is a reverse engineering tool for Flutter mobile applications. It analyzes Flutter apps by embedding the Dart AOT runtime as a static library, loading the target application's `libapp.so` into memory, and then traversing the Dart VM's internal data structures to reconstruct the application's object model, type system, and function code.

Currently, Blutter supports Android `libapp.so` files for ARM64 architecture and requires a recent Dart version (Dart 2.15+ for code analysis).

Sources: [README.md:1-7](), [blutter.py:32-37]()

## System Architecture

Blutter operates in two phases: a **build phase** managed by Python scripts, and an **analysis phase** executed by the compiled C++ tool. The Python layer detects the exact Dart version from the target binary, builds a version-matched `blutter` executable if one is not cached, and invokes it. The C++ tool then loads `libapp.so`, reconstructs the Dart object model, runs code analysis, and writes the output files.

**End-to-End Data Flow**

```mermaid
flowchart TD
    userinput["User: blutter.py <indir> <outdir>"]

    subgraph pythonlayer["blutter.py (Python Orchestration)"]
        detect["detect input: APK or arm64-v8a dir"]
        getinfo["get_dart_lib_info()\n→ DartLibInfo"]
        buildrun["build_and_run(BlutterInput)"]
        fetchbuild["dartvm_fetch_build.py\nfetch_and_build()"]
        cmakeblutter["cmake_blutter()\n→ bin/blutter_dartvm{ver}_{os}_{arch}"]
    end

    subgraph cpptool["C++ Blutter Executable"]
        dartloader["DartLoader\n(init VM, load isolate)"]
        dartapp["DartApp::LoadInfo()"]
        codeanalyzer["CodeAnalyzer::AnalyzeAll()"]
        dartdumper["DartDumper"]
        fridawriter["FridaWriter"]
    end

    subgraph outputs["Output Files"]
        asm["asm/ (annotated assembly)"]
        ida["ida_script/"]
        objs["objs.txt + pp.txt"]
        frida["blutter_frida.js"]
    end

    userinput --> detect
    detect --> getinfo
    getinfo --> buildrun
    buildrun -->|"no cached exe"| fetchbuild
    fetchbuild --> cmakeblutter
    cmakeblutter --> buildrun
    buildrun --> dartloader
    dartloader --> dartapp
    dartapp --> codeanalyzer
    codeanalyzer --> dartdumper
    codeanalyzer --> fridawriter
    dartdumper --> asm
    dartdumper --> ida
    dartdumper --> objs
    fridawriter --> frida
```

Sources: [blutter.py:24-47](), [blutter.py:138-210](), [README.md:58-63]()

## Repository Directory Structure

| Directory / File | Purpose |
|-----------------|---------|
| `bin/` | Cached `blutter` executables, named `blutter_dartvm{ver}_{os}_{arch}[_no-compressed-ptrs][_no-analysis]` |
| `blutter/` | C++ source code for the analysis tool; built against the Dart VM static library |
| `build/` | CMake/Ninja build artifacts; safe to delete after a successful build |
| `dartsdk/` | Sparse checkout of the Dart SDK source; safe to delete after building `packages/` |
| `external/` | Third-party libraries (Windows only: capstone, ICU) |
| `packages/include/` | Dart VM header files, one subdirectory per version (e.g., `dartvm3.4.2/`) |
| `packages/lib/` | Compiled Dart VM static libraries (`.a` on Linux/macOS, `.lib` on Windows) |
| `scripts/` | Python helper scripts: `dartvm_create_srclist.py`, `dartvm_make_version.py`, `CMakeLists.txt` template |
| `blutter.py` | Main entry point; orchestrates detection, build, and execution |
| `extract_dart_info.py` | Extracts Dart version and snapshot flags from `libapp.so` and `libflutter.so` |
| `dartvm_fetch_build.py` | Clones and compiles the Dart SDK; defines `DartLibInfo` and `fetch_and_build()` |

Sources: [README.md:65-73](), [blutter.py:14-22]()

## Key Components

### Python Orchestration Layer

Blutter accepts two primary types of input, handled by `blutter.py`:

| Input Type | Handler |
|-----------|---------|
| `.apk` file | `extract_libs_from_apk()` — unzips `lib/arm64-v8a/libapp.so` and `libflutter.so` |
| `arm64-v8a` directory | `find_lib_files()` — locates `libapp.so` (or `App`) and `libflutter.so` (or `Flutter`) |

After locating the libraries, `get_dart_lib_info()` calls `extract_dart_info()` to read the Dart version, snapshot hash, and feature flags from the binaries. These are packaged into a `DartLibInfo` object, which then drives the rest of the process via `BlutterInput` and `build_and_run()`.

**Input Routing to BlutterInput**

```mermaid
flowchart LR
    apk[".apk file"]
    dir["arm64-v8a dir"]
    extractfn["extract_libs_from_apk()"]
    findfn["find_lib_files()"]
    getinfo["get_dart_lib_info()\nextract_dart_info()"]
    dartlibinfo["DartLibInfo\n(version, os, arch,\nhas_compressed_ptrs,\nsnapshot_hash)"]
    blutterinput["BlutterInput\n(libapp_path, dart_info,\nno_analysis, blutter_name)"]
    buildrun["build_and_run()"]

    apk --> extractfn
    dir --> findfn
    extractfn --> getinfo
    findfn --> getinfo
    getinfo --> dartlibinfo
    dartlibinfo --> blutterinput
    blutterinput --> buildrun
```

Sources: [blutter.py:50-78](), [blutter.py:157-165](), [blutter.py:24-47]()

### C++ Analysis Tool Components

The compiled `blutter` executable contains the following major components:

| C++ Component | Role |
|--------------|------|
| `ElfHelper` | Maps `libapp.so` into memory and locates symbols |
| `DartLoader` | Initializes the Dart VM and loads the AOT isolate |
| `DartApp` | Root container for the reconstructed application object model |
| `DartLibrary` | Represents a Dart library with URL-based naming |
| `DartClass` | Represents a Dart class with fields and inheritance |
| `DartFunction` / `DartStub` | Represent callable code units with address and signature |
| `DartTypeDb` | Central cache mapping VM pointers to `DartAbstractType` instances |
| `CodeAnalyzer` | Orchestrates Capstone disassembly and IL pattern matching |
| `FunctionAnalyzer` | Pattern-matches ARM64 instruction sequences into IL instructions |
| `DartDumper` | Writes `asm/`, `objs.txt`, `pp.txt`, and `ida_script/` |
| `FridaWriter` | Writes `blutter_frida.js` |

**C++ Component Relationships**

```mermaid
flowchart TD
    libapp["libapp.so"]
    elfhelper["ElfHelper"]
    dartloader["DartLoader"]
    dartapp["DartApp::LoadInfo()"]
    appmodel["DartLibrary / DartClass\nDartFunction / DartStub\nDartField / DartTypeDb"]
    codeanalyzer["CodeAnalyzer::AnalyzeAll()"]
    capstone["Disassembler (Capstone)"]
    fanaly["FunctionAnalyzer"]
    il["IL (ILInstr hierarchy)"]
    analyzeddata["AnalyzedFnData"]
    dartdumper["DartDumper"]
    fridawriter["FridaWriter"]
    files["asm/ objs.txt pp.txt\nida_script/ blutter_frida.js"]

    libapp --> elfhelper
    elfhelper --> dartloader
    dartloader --> dartapp
    dartapp --> appmodel
    appmodel --> codeanalyzer
    codeanalyzer --> capstone
    capstone --> fanaly
    fanaly --> il
    il --> analyzeddata
    analyzeddata --> dartdumper
    analyzeddata --> fridawriter
    dartapp --> dartdumper
    dartapp --> fridawriter
    dartdumper --> files
    fridawriter --> files
```

Sources: [README.md:43-48]()

### Output Files

| File / Directory | Generator | Description |
|-----------------|-----------|-------------|
| `asm/` | `DartDumper::DumpCode` | Per-library annotated assembly with IL comments and type annotations |
| `blutter_frida.js` | `FridaWriter::Create` | Frida agent with CID constants and class metadata for runtime inspection |
| `objs.txt` | `DartDumper::DumpObjects` | Recursive dump of Dart objects from the object pool |
| `pp.txt` | `DartDumper::DumpObjectPool` | Flat listing of all object pool entries |
| `ida_script/addNames.py` | `DartDumper::Dump4Ida` | IDA Pro script to apply function names |
| `ida_script/ida_dart_struct.h` | `DartDumper::DumpStructHeaderFile` | C struct definitions for IDA type annotations |

Sources: [README.md:58-63]()

## Workflow

The overall sequence from user invocation to output files:

```mermaid
sequenceDiagram
    participant User
    participant blutter_py as "blutter.py"
    participant extract_dart_info_py as "extract_dart_info.py"
    participant dartvm_fetch_build_py as "dartvm_fetch_build.py"
    participant cmake_ninja as "cmake + ninja"
    participant blutter_exe as "blutter (C++ exe)"
    participant outdir as "outdir/"

    User->>blutter_py: "blutter.py <indir> <outdir>"
    blutter_py->>blutter_py: "find_lib_files() or extract_libs_from_apk()"
    blutter_py->>extract_dart_info_py: "extract_dart_info(libapp, libflutter)"
    extract_dart_info_py-->>blutter_py: "DartLibInfo (version, arch, flags)"
    blutter_py->>blutter_py: "build_and_run(BlutterInput)"
    alt "no cached exe in bin/"
        blutter_py->>dartvm_fetch_build_py: "fetch_and_build(dart_info)"
        dartvm_fetch_build_py-->>blutter_py: "packages/lib/libdartvm*.a"
        blutter_py->>cmake_ninja: "cmake_blutter()"
        cmake_ninja-->>blutter_py: "bin/blutter_dartvm{ver}_{os}_{arch}"
    end
    blutter_py->>blutter_exe: "-i libapp.so -o outdir"
    blutter_exe->>blutter_exe: "DartApp::LoadInfo()"
    blutter_exe->>blutter_exe: "CodeAnalyzer::AnalyzeAll()"
    blutter_exe->>outdir: "asm/ objs.txt pp.txt ida_script/ blutter_frida.js"
```

Sources: [blutter.py:167-210](), [README.md:43-56]()

## Installation and Usage

Blutter has specific environment requirements due to its use of C++20 features:
- Linux: g++ >= 13
- Windows: Latest Visual Studio with C++ tools
- macOS: Clang >= 16

Basic usage:
```
python3 blutter.py path/to/app/lib/arm64-v8a out_dir
```

For a detailed guide on installation and setup, see [Installation and Setup](#1.1).
For comprehensive usage instructions, see [Usage Guide](#1.2).

Sources: [README.md:10-42](), [README.md:43-56]()

## Additional Features

### Visual Studio Solution Generation
Blutter can generate Visual Studio solutions for development purposes:
```
python blutter.py path/to/lib/arm64-v8a build/vs --vs-sln
```

### Force Rebuilding
You can force Blutter to rebuild its executable:
```
python3 blutter.py path/to/app/lib/arm64-v8a out_dir --rebuild
```

Sources: [README.md:75-79](), [README.md:52-56]()

## Limitations and Future Work

Blutter is currently under active development. Some limitations and planned features include:

1. Only supports Android ARM64 binaries (no iOS support yet)
2. Limited support for obfuscated applications
3. Ongoing work to improve code analysis and Frida script generation

For more detailed information about the system architecture, see [System Architecture](#2).
For an in-depth look at the code analysis system, see [Core Analysis System](#3).

Sources: [README.md:81-91]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter.py](blutter.py)
- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)

</details>



This page documents all prerequisites, platform-specific setup steps, and first-run behavior needed to get Blutter running. It covers what you must install manually and what the tool installs automatically. For how to actually invoke the tool after setup, see [Usage Guide](#1.2). For how the automated build pipeline works internally, see [Python Orchestration](#2.3).

---

## Prerequisites Overview

Blutter uses the C++20 `<format>` library, which requires a recent compiler. The build is driven by CMake and Ninja. Python 3 is required for the orchestration layer.

| Requirement | Minimum Version | Notes |
|---|---|---|
| Python | 3.x | `imp` removed in 3.12; see note below |
| C++ compiler | g++ ≥ 13 **or** Clang ≥ 16 | C++20 `<format>` required |
| CMake | 3.20+ | Used by both dartvm and blutter builds |
| Ninja | Any recent | Build backend for CMake |
| libicu | Any | Unicode support for Dart VM |
| libcapstone | Any | ARM64 disassembly |
| pyelftools | Any | Python ELF parsing |
| requests | Any | HTTP client for Dart commit lookup |

> **Compiler note:** Using a backported `gcc` to an older Debian/Ubuntu release does not work. You must use a distribution that ships `gcc >= 13` in its own main repository (e.g., Debian sid/trixie, Ubuntu 23.10+).

Sources: [README.md:10-50](), [blutter/CMakeLists.txt:15-17]()

---

## Platform-Specific Setup

### Debian / Ubuntu

Install all required packages via `apt`:

```
apt install python3-pyelftools python3-requests git cmake ninja-build \
    build-essential pkg-config libicu-dev libcapstone-dev
```

`python3-pyelftools` and `python3-requests` satisfy both Python dependencies in one step. No separate `pip` invocation is needed.

Sources: [README.md:15-24]()

---

### Windows

1. Install **Git** and **Python 3**.
2. Install **Visual Studio** (latest) with these workloads:
   - _Desktop development with C++_
   - _C++ CMake tools for Windows_
3. Install native library dependencies (libcapstone, libicu4c):

   ```
   python scripts\init_env_win.py
   ```

   This script populates the `external/` directory with prebuilt Windows binaries. The `blutter/CMakeLists.txt` build script expects them at `external/capstone/` [blutter/CMakeLists.txt:29-31]().

4. Run all subsequent commands from an **x64 Native Tools Command Prompt** (not a regular terminal).

For development using Visual Studio's debugger, see the `--vs-sln` flag described in [Usage Guide](#1.2).

Sources: [README.md:27-33](), [blutter/CMakeLists.txt:28-38]()

---

### macOS Sequoia (15+)

```
brew install cmake ninja pkg-config icu4c capstone
pip3 install pyelftools requests
```

The system Clang on Sequoia satisfies the Clang ≥ 16 requirement. No separate LLVM installation is needed. The `blutter.py` script automatically selects the right compiler based on the macOS major version [blutter.py:144-149]().

Sources: [README.md:35-41](), [blutter.py:144-149]()

---

### macOS Ventura and Sonoma (13–14)

The system Clang on these versions is below 16. Install LLVM 16 explicitly:

```
brew install llvm@16 cmake ninja pkg-config icu4c capstone
pip3 install pyelftools requests
```

`blutter.py` detects the macOS version at build time and sets `CC`/`CXX` environment variables to point to the Homebrew `llvm@16` binaries automatically [blutter.py:144-149](). You do not need to set these manually.

Sources: [README.md:43-49](), [blutter.py:143-151]()

---

## Python Dependencies Summary

| Package | Install (Debian/Ubuntu) | Install (macOS/Other) |
|---|---|---|
| `pyelftools` | `apt install python3-pyelftools` | `pip3 install pyelftools` |
| `requests` | `apt install python3-requests` | `pip3 install requests` |

Both packages are consumed by `extract_dart_info.py` and `dartvm_fetch_build.py` during the first-run build process.

Sources: [README.md:10-50]()

---

## First-Run Automatic Build

After environment setup, the first invocation of `blutter.py` will automatically:

1. Extract Dart version info from the target's `libflutter.so`.
2. Clone the matching Dart SDK commit (sparse checkout into `dartsdk/`).
3. Compile a static Dart VM library into `packages/lib/`.
4. Build the versioned Blutter executable and install it into `bin/`.

Subsequent runs for the same Dart version reuse the cached executable in `bin/` and skip all build steps.

**First-run flow diagram:**

```mermaid
flowchart TD
    A["blutter.py invoked"]
    B["extract_dart_info\n(libflutter.so + libapp.so)"]
    C{"bin/blutter_dartvm{ver}\nexists?"}
    D{"packages/lib/lib{ver}.a\nexists?"}
    E["dartvm_fetch_build.py\ncheckout_dart()"]
    F["cmake + ninja\n(dartvm static lib)"]
    G["cmake_blutter()\n(blutter/CMakeLists.txt)"]
    H["install to bin/"]
    I["invoke blutter executable\n-i libapp.so -o outdir"]

    A --> B
    B --> C
    C -->|"yes"| I
    C -->|"no"| D
    D -->|"no"| E
    E --> F
    F --> D
    D -->|"yes"| G
    G --> H
    H --> I
```

Sources: [blutter.py:167-210]()

---

## Key Build Artifacts and Locations

The following directories are created and populated during the setup and build process:

```mermaid
flowchart LR
    dartsdk["dartsdk/\n(sparse git clone,\ndeletable after build)"]
    build["build/\n(CMake build dirs,\ndeletable after build)"]
    packages["packages/\nlib/ - static dartvm .a/.lib\ninclude/ - dartvm headers"]
    bin["bin/\nblutter_dartvm{ver}_{os}_{arch}\n(cached executables)"]
    external["external/\n(Windows only:\ncapstone DLL + ICU)"]

    dartsdk -->|"compiled into"| packages
    build -->|"produces"| bin
    external -->|"linked by"| bin
```

| Directory | Purpose | Safe to Delete |
|---|---|---|
| `dartsdk/` | Dart SDK sparse checkout | Yes, after first build |
| `build/` | CMake intermediate files | Yes, after first build |
| `packages/` | Static Dart VM libraries and headers | No — required for rebuilds |
| `bin/` | Versioned Blutter executables | No — cache for future runs |
| `external/` | Windows prebuilt native libs | No |

Sources: [README.md:73-81](), [blutter.py:17-22]()

---

## Compiler Selection in `blutter.py`

The `cmake_blutter` function in `blutter.py` handles per-platform compiler configuration:

| Platform | Condition | Compiler Used |
|---|---|---|
| Linux | Always | System `g++` (must be ≥ 13) |
| macOS 15+ (Sequoia) | `mac_ver >= 15` | System Clang |
| macOS 13–14 | `mac_ver < 15` | `brew --prefix llvm@16` |
| Windows (Ninja) | `MSVC`, non-VS generator | MSVC via x64 Native Tools prompt |
| Windows (VS solution) | `CMAKE_GENERATOR` matches `Visual Studio` | MSVC, `/MD` runtime |

The detection logic runs inside `cmake_blutter()` [blutter.py:138-155](). On macOS older than 15, the `CC` and `CXX` environment variables are set to the llvm@16 binaries found via `brew --prefix llvm@16` before invoking CMake.

Sources: [blutter.py:138-155](), [blutter/CMakeLists.txt:18-25]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter.py](blutter.py)

</details>



This page documents how to invoke Blutter, what input formats it accepts, what each command-line flag does, and what files are written to the output directory. For information on installing prerequisites before running Blutter, see [Installation and Setup](#1.1). For a deeper explanation of how the Python layer orchestrates the build and analysis pipeline, see [Python Orchestration](#2.3).

---

## Invocation

Blutter is driven entirely through `blutter.py`. The canonical invocation is:

```
python3 blutter.py <indir|apk> <outdir> [options]
```

All logic is contained in the `main`, `main2`, and `main_no_flutter` functions in [blutter.py:223-250]().

---

## Accepted Input Formats

`blutter.py` accepts two forms of input via the positional `indir` argument:

| Input type | Expected contents | Notes |
|---|---|---|
| Directory path | `libapp.so` (or `App`) + `libflutter.so` (or `Flutter`) | Typical after extracting `lib/arm64-v8a/` from an APK |
| `.apk` file | ZIP containing `lib/arm64-v8a/libapp.so` and `lib/arm64-v8a/libflutter.so` | Extracted to a temporary directory automatically |
| `libapp.so` file directly | Single binary, no `libflutter.so` | Requires `--dart-version` flag |

The file-detection logic lives in `find_lib_files` [blutter.py:50-63]() for directories and `extract_libs_from_apk` [blutter.py:65-78]() for APK files. When an APK is given, the libraries are unpacked to a `tempfile.TemporaryDirectory` and then processed normally [blutter.py:224-227]().

---

## Command-Line Flags

### Reference Table

| Flag | Type | Default | Description |
|---|---|---|---|
| `indir` | positional | — | APK file, `arm64-v8a` directory, or (with `--dart-version`) a direct `libapp.so` path |
| `outdir` | positional | — | Directory where all output files are written |
| `--rebuild` | flag | `False` | Force recompilation of the Blutter executable even if a cached binary exists in `bin/` |
| `--vs-sln` | flag | `False` | Generate a Visual Studio solution in `<outdir>` instead of running analysis |
| `--no-analysis` | flag | `False` | Build and run Blutter without ARM64 code analysis (faster, less output) |
| `--dart-version` | string | `None` | Bypass `libflutter.so` detection; `indir` becomes a direct `libapp.so` path; format: `<ver>_<os>_<arch>` (e.g. `3.4.2_android_arm64`) |

Sources: [blutter.py:233-250]()

---

### Flag Details

#### `--rebuild`

By default, `build_and_run` [blutter.py:167-210]() checks whether a cached binary already exists in `bin/` under the name `blutter_{dartvm_ver}_{os}_{arch}[_no-compressed-ptrs][_no-analysis]`. If the file is found, the build step is skipped. Passing `--rebuild` forces the CMake + Ninja build to run regardless.

This is the recommended way to pick up Blutter source changes after a `git pull`.

#### `--vs-sln`

When set, instead of building and executing the Blutter binary, `build_and_run` invokes CMake with a Visual Studio generator and writes the `.sln` to `<outdir>` [blutter.py:182-201](). It also copies any required `.dll` files from `bin/` to `<outdir>/Debug/`. This flag is intended for Windows development workflows only. See [Development Guide](#6) for context.

#### `--no-analysis`

Disables ARM64 code analysis by passing `-DNO_CODE_ANALYSIS=1` to CMake [blutter.py:133-134](). This affects the name of the cached executable (the suffix `_no-analysis` is appended) so both variants can coexist in `bin/`.

**Important:** Dart versions earlier than 2.15 force `no_analysis = True` automatically, regardless of the flag value [blutter.py:32-37]().

#### `--dart-version`

Allows running Blutter when `libflutter.so` is unavailable. The version string must follow the format `<version>_<os>_<arch>`, for example `3.4.2_android_arm64`. When this flag is provided, `indir` is interpreted as a path directly to `libapp.so`, and `main_no_flutter` is called instead of `main` [blutter.py:247-250]().

---

## Invocation Examples

**Typical use — directory input:**
```
python3 blutter.py path/to/lib/arm64-v8a out_dir
```

**APK input:**
```
python3 blutter.py com.example.app.apk out_dir
```

**Force rebuild after updating Blutter source:**
```
python3 blutter.py path/to/lib/arm64-v8a out_dir --rebuild
```

**Skip code analysis (faster, less output):**
```
python3 blutter.py path/to/lib/arm64-v8a out_dir --no-analysis
```

**Specify Dart version manually (no libflutter.so):**
```
python3 blutter.py path/to/libapp.so out_dir --dart-version 3.4.2_android_arm64
```

**Generate a Visual Studio solution (Windows development):**
```
python blutter.py path\to\lib\arm64-v8a build\vs --vs-sln
```

Sources: [README.md:51-65](), [blutter.py:233-250]()

---

## Input-to-Execution Flow

**Diagram: Input Dispatch in `blutter.py`**

```mermaid
flowchart TD
    A["python3 blutter.py indir outdir [flags]"]
    B{"--dart-version\nprovided?"}
    C["main_no_flutter(libapp_path, dart_version, ...)"]
    D["main(indir, outdir, ...)"]
    E{"indir ends\nwith .apk?"}
    F["extract_libs_from_apk(indir, tmp_dir)"]
    G["find_lib_files(indir)"]
    H["main2(libapp_path, libflutter_path, ...)"]
    I["get_dart_lib_info(libapp, libflutter)\n→ DartLibInfo"]
    J["BlutterInput(libapp, dart_info, outdir,\nrebuild, vs_sln, no_analysis)"]
    K["build_and_run(input)"]
    L{"cached exe\nexists?"}
    M["fetch_and_build(dart_info)\nfrom dartvm_fetch_build.py"]
    N["cmake_blutter(input)"]
    O["subprocess: blutter_exe -i libapp -o outdir"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D --> E
    E -- "yes" --> F
    E -- "no" --> G
    F --> H
    G --> H
    C --> J
    H --> I --> J --> K
    K --> L
    L -- "no / --rebuild" --> M --> N --> O
    L -- "yes" --> O
```

Sources: [blutter.py:167-250]()

---

## Executable Naming Convention

The cached executable filename is derived deterministically from the Dart runtime parameters so that multiple versions can coexist in `bin/`:

```
blutter_{dartvm_ver}_{os}_{arch}[_no-compressed-ptrs][_no-analysis][.exe]
```

| Component | Source |
|---|---|
| `dartvm_ver` | Dart semantic version (e.g. `3.4.2`) |
| `os` | Target OS detected from `libflutter.so` (e.g. `android`) |
| `arch` | Target CPU arch (e.g. `arm64`) |
| `_no-compressed-ptrs` | Appended when `DartLibInfo.has_compressed_ptrs` is `False` |
| `_no-analysis` | Appended when `--no-analysis` flag is active |
| `.exe` | Appended on Windows (`os.name == 'nt'`) |

The derivation is in `BlutterInput.__init__` [blutter.py:25-47]().

---

## Output Files

After a successful run the following files and directories are written to `<outdir>`:

| Path | Description |
|---|---|
| `asm/` | Per-library assembly listings with annotated IL and symbol names |
| `blutter_frida.js` | Frida agent script pre-populated with class metadata (CIDs, field offsets) |
| `objs.txt` | Deep recursive dump of all objects reachable from the Object Pool |
| `pp.txt` | Flat listing of all pool entries |
| `ida_script/addNames.py` | IDA Pro Python script that applies Dart symbol names |
| `ida_script/ida_dart_struct.h` | C header with `DartThread` and `DartObjectPool` struct definitions for IDA |

For detailed documentation of how each output file is generated, see:
- Assembly and Object Dump Output — [5.3](#5.3)
- IDA Pro Integration — [5.1](#5.1)
- Frida Script Generation — [5.2](#5.2)

Sources: [README.md:66-71]()

---

## Output File Relationships

**Diagram: Output Generation from `BlutterInput`**

```mermaid
flowchart LR
    EXE["blutter_exe\n(-i libapp.so -o outdir)"]

    subgraph "DartDumper"
        DC["DumpCode()"]
        DO["DumpObjects()"]
        DP["DumpObjectPool()"]
        DI["Dump4Ida()"]
    end

    subgraph "FridaWriter"
        FW["FridaWriter::Create()"]
    end

    subgraph "outdir/"
        ASM["asm/\n(per-library .dart files)"]
        OBJ["objs.txt"]
        PP["pp.txt"]
        IDA1["ida_script/addNames.py"]
        IDA2["ida_script/ida_dart_struct.h"]
        FRIDA["blutter_frida.js"]
    end

    EXE --> DC --> ASM
    EXE --> DO --> OBJ
    EXE --> DP --> PP
    EXE --> DI --> IDA1
    DI --> IDA2
    EXE --> FW --> FRIDA
```

Sources: [README.md:66-80]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter.py](blutter.py)
- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)

</details>



This page provides a comprehensive overview of the Blutter system architecture, detailing how various components work together to analyze Flutter applications. For information about installing and using Blutter, see [Installation and Setup](#1.1) and [Usage Guide](#1.2).

## Overview

Blutter is a reverse engineering tool designed to analyze Flutter applications by decompiling and transforming the ARM64 machine code in `libapp.so` into more human-readable formats. The system employs a multi-stage pipeline that extracts Dart types, disassembles code, generates an intermediate language representation, and produces various outputs for further analysis.

## High-Level Architecture

### Core System Components

```mermaid
graph TD
    blutter_py["blutter.py"] --> dartvm_fetch["dartvm_fetch_build.py"]
    blutter_py --> blutter_bin["blutter executable"]
    
    blutter_bin --> DartLoader["DartLoader"]
    blutter_bin --> DartApp["DartApp"]
    DartApp --> DartTypeDb["DartTypeDb"]
    DartApp --> ObjectPool["Object Pool"]
    
    DartApp --> CodeAnalyzer["CodeAnalyzer"]
    CodeAnalyzer --> Disassembler["Disassembler_arm64"]
    CodeAnalyzer --> IL["Intermediate Language"]
    
    DartApp --> DartDumper["DartDumper"]
    DartDumper --> FridaWriter["FridaWriter"]
    DartDumper --> IDA["IDA Pro Integration"]
    
    subgraph "Input"
        libapp["libapp.so"]
        libflutter["libflutter.so"]
    end
    
    subgraph "Output"
        asm["Assembly with symbols"]
        frida["Frida script"]
        ida_script["IDA Python script"]
        obj_dump["Object Pool dump"]
    end
    
    libapp --> blutter_py
    libflutter --> blutter_py
    
    DartDumper --> asm
    DartDumper --> obj_dump
    FridaWriter --> frida
    DartDumper --> ida_script
```

Sources:
- [blutter.py:1-46]()
- [blutter/src/CodeAnalyzer_arm64.cpp:1-34]()
- [blutter/src/DartDumper.cpp:1-15]()

Blutter consists of these key components:

1. **Python Frontend (`blutter.py`)**: Entry point script that:
   - Extracts libraries from APKs
   - Detects Dart version
   - Builds/uses the appropriate Blutter executable
   - Orchestrates the analysis process

2. **Build System (`dartvm_fetch_build.py`)**: Fetches and builds the appropriate Dart VM libraries needed for analysis.

3. **Core Analysis Engine**:
   - **DartLoader**: Loads Dart application code from the provided libraries
   - **DartApp**: Manages the application structure (classes, functions, types)
   - **DartTypeDb**: Handles Dart type information
   - **ObjectPool**: Manages shared objects used by the application
   - **CodeAnalyzer**: Analyzes code, performing disassembly and IL generation

4. **Output Generation**:
   - **DartDumper**: Generates various outputs
   - **FridaWriter**: Creates Frida scripts for dynamic analysis
   - **IDA Integration**: Produces IDA Pro scripts for static analysis

### Analysis Pipeline and Data Flow

```mermaid
flowchart TD
    Flutter["Flutter Application"] --> libapp["libapp.so"]
    libapp --> blutter_py["blutter.py"]
    
    subgraph "Build Process"
        blutter_py --> dartvm_fetch["dartvm_fetch_build.py"]
        dartvm_fetch --> dartvm_lib["Dart VM Library"]
        dartvm_lib --> build["Build Blutter Executable"]
    end
    
    subgraph "Analysis Process"
        build --> blutter_exe["blutter executable"]
        blutter_exe --> load["Load Dart Application"]
        load --> analyze["Analyze Code"]
        load --> dump["Generate Outputs"]
    end
    
    subgraph "Code Analysis Components"
        analyze --> disassemble["Disassemble ARM64"]
        disassemble --> pattern["Pattern Recognition"]
        pattern --> il_gen["IL Generation"]
        il_gen --> meta["Metadata Extraction"]
    end
    
    subgraph "Output Generation"
        dump --> asm["Assembly with Symbols"]
        dump --> frida["Frida Script"]
        dump --> ida["IDA Pro Scripts"]
        dump --> objects["Object Pool Dump"]
    end
```

Sources:
- [blutter.py:154-199]()
- [blutter/src/CodeAnalyzer_arm64.cpp:211-221]()
- [blutter/src/DartDumper.cpp:279-346]()

The pipeline follows these stages:

1. **Input Handling**: The Python frontend extracts and processes the `libapp.so` and `libflutter.so` files.

2. **Build Process**: 
   - Detects Dart version from the input files
   - Fetches and builds the appropriate Dart VM libraries
   - Builds the Blutter executable with the correct compile-time options

3. **Application Loading**: 
   - Loads Dart application code
   - Creates a representation of classes, functions, and types

4. **Code Analysis**:
   - Disassembles ARM64 machine code
   - Recognizes patterns corresponding to Dart language constructs
   - Generates intermediate language (IL) representation
   - Extracts metadata about functions, parameters, etc.

5. **Output Generation**:
   - Produces annotated assembly listings
   - Creates Frida scripts for dynamic analysis
   - Generates IDA Pro scripts for static analysis
   - Dumps the Object Pool contents

## Intermediate Language System

The Intermediate Language (IL) system provides a higher-level representation of ARM64 code, making it easier to understand the Dart semantics of the disassembled code.

```mermaid
classDiagram
    ILInstr <|-- ControlFlow
    ILInstr <|-- MemoryAccess
    ILInstr <|-- TypeOperations
    ILInstr <|-- StackOperations
    
    ControlFlow <|-- CallInstr
    ControlFlow <|-- ReturnInstr
    ControlFlow <|-- ClosureCallInstr
    ControlFlow <|-- GdtCallInstr
    ControlFlow <|-- BranchIfSmiInstr
    
    MemoryAccess <|-- LoadFieldInstr
    MemoryAccess <|-- StoreFieldInstr
    MemoryAccess <|-- LoadArrayElementInstr
    MemoryAccess <|-- StoreArrayElementInstr
    MemoryAccess <|-- LoadStaticFieldInstr
    MemoryAccess <|-- StoreStaticFieldInstr
    
    TypeOperations <|-- LoadClassIdInstr
    TypeOperations <|-- TestTypeInstr
    TypeOperations <|-- BoxInt64Instr
    TypeOperations <|-- AllocateObjectInstr
    
    StackOperations <|-- EnterFrameInstr
    StackOperations <|-- LeaveFrameInstr
    StackOperations <|-- AllocateStackInstr
    StackOperations <|-- CheckStackOverflowInstr
    
    class ILInstr {
        +Kind() ILKind
        +Start() uint64_t
        +End() uint64_t
        +Range() AddrRange
        +ToString() string
    }
```

Sources:
- [blutter/src/CodeAnalyzer_arm64.cpp:199-206]()
- [blutter/src/CodeAnalyzer_arm64.cpp:296-324]()

The IL system categorizes instructions into four main types:

1. **Control Flow Instructions**: Handle function calls, returns, and branches
   - `CallInstr`: Regular function calls
   - `ReturnInstr`: Function returns
   - `ClosureCallInstr`: Calls to closures
   - `GdtCallInstr`: Calls through dispatch tables
   - `BranchIfSmiInstr`: Conditional branches based on Smi checks

2. **Memory Access Instructions**: Handle field and array access
   - `LoadFieldInstr`/`StoreFieldInstr`: Instance field access
   - `LoadArrayElementInstr`/`StoreArrayElementInstr`: Array element access
   - `LoadStaticFieldInstr`/`StoreStaticFieldInstr`: Static field access

3. **Type Operations**: Handle type-related operations
   - `LoadClassIdInstr`: Loads class identifiers
   - `TestTypeInstr`: Type tests (instanceof)
   - `BoxInt64Instr`: Converts native integers to Dart integers
   - `AllocateObjectInstr`: Creates new objects

4. **Stack Operations**: Handle function frame management
   - `EnterFrameInstr`/`LeaveFrameInstr`: Function entry/exit
   - `AllocateStackInstr`: Stack space allocation
   - `CheckStackOverflowInstr`: Stack overflow checks

## Component Integration

```mermaid
graph TD
    subgraph "User Interface"
        blutter_py["blutter.py"]
    end
    
    subgraph "Native Components"
        CodeAnalyzer["CodeAnalyzer"]
        DartApp["DartApp"]
        DartDumper["DartDumper"]
        FridaWriter["FridaWriter"]
    end
    
    subgraph "External Dependencies"
        DartVM["Dart VM"]
        Capstone["Capstone Library"]
        ICU["ICU Library"]
    end
    
    blutter_py --> DartApp
    DartApp --> DartVM
    DartApp --> CodeAnalyzer
    DartApp --> DartDumper
    DartDumper --> FridaWriter
    
    CodeAnalyzer --> Capstone
    DartVM --> ICU
    
    DartApp --> DartTypeDb["DartTypeDb"]
    DartApp --> ObjectPool["Object Pool"]
    CodeAnalyzer --> ILSystem["IL System"]
```

Sources:
- [blutter.py:24-48]()
- [blutter/src/CodeAnalyzer_arm64.cpp:2-6]()
- [blutter/src/DartDumper.cpp:2-12]()

The integration follows this architecture:

1. **User Interface Layer**:
   - `blutter.py` provides the command-line interface
   - Handles input file processing and command dispatch

2. **Core Analysis Layer**:
   - `DartApp` is the central component that represents the application
   - `CodeAnalyzer` performs the disassembly and code analysis
   - `DartDumper` generates the various output formats

3. **Dependencies**:
   - **Dart VM**: Used to understand Dart types and object layout
   - **Capstone**: Used for ARM64 disassembly
   - **ICU**: Used for Unicode support

## Pattern Recognition System

A key aspect of Blutter is its pattern recognition system, which identifies common code patterns in the ARM64 assembly that correspond to Dart language constructs.

The `FunctionAnalyzer` class in `CodeAnalyzer_arm64.cpp` contains a series of pattern matchers that identify specific instruction sequences:

```
typedef std::unique_ptr<ILInstr>(FunctionAnalyzer::* AsmMatcherFn)(AsmIterator& insn);
static const AsmMatcherFn matcherFns[] = {
    (AsmMatcherFn) &FunctionAnalyzer::processEnterFrameInstr,
    (AsmMatcherFn) &FunctionAnalyzer::processLeaveFrameInstr,
    ...
    (AsmMatcherFn) &FunctionAnalyzer::processLoadStore,
};
```

Sources:
- [blutter/src/CodeAnalyzer_arm64.cpp:297-324]()
- [blutter/src/CodeAnalyzer_arm64.cpp:460-550]() (processEnterFrameInstr and processLeaveFrameInstr examples)

Each matcher:
1. Looks for a specific pattern of ARM64 instructions
2. Extracts relevant information from those instructions
3. Creates an IL instruction representing the high-level operation
4. Returns the IL instruction for further processing

This pattern recognition system is what allows Blutter to transform low-level ARM64 code into a more meaningful representation of Dart operations.

## Output Generation System

The `DartDumper` class generates multiple output formats to support different analysis workflows:

| Output Format | Purpose | Key Method |
|---------------|---------|------------|
| Assembly listings | Code review with symbols and annotations | `DumpCode()` |
| IDA Pro scripts | Static analysis in IDA Pro | `Dump4Ida()` |
| Frida scripts | Dynamic analysis and instrumentation | Via `FridaWriter` |
| Object Pool dumps | Examine shared objects | `DumpObjectPool()` |

Sources:
- [blutter/src/DartDumper.cpp:85-150]() (IDA Pro integration)
- [blutter/src/DartDumper.cpp:279-346]() (Code dumping)
- [blutter/src/DartDumper.cpp:826-845]() (Object Pool dumping)

The output generation system uses the analyzed information to:
1. Add meaningful symbols to the disassembly
2. Annotate code with type information and object references
3. Create structure definitions for Dart objects
4. Generate scripts for dynamic analysis tools

## System Workflow

When Blutter is invoked, the following workflow is executed:

1. The `blutter.py` script processes command-line arguments and input files.
2. It extracts libraries from APKs if needed, or processes them directly.
3. It determines the Dart version and configuration from the input files.
4. If necessary, it builds or uses an existing Blutter executable for that Dart version.
5. It executes the Blutter executable, which:
   - Loads the Dart application
   - Analyzes the code
   - Generates the requested outputs
6. The results are written to the specified output directory.

Sources:
- [blutter.py:211-238]() (Main workflow)
- [blutter.py:165-199]() (Build and run workflow)

## Summary

Blutter's architecture is designed around a pipeline that transforms low-level ARM64 assembly code into higher-level representations that make Flutter application reverse engineering more approachable. It combines:

1. A flexible Python frontend for handling various input formats and configurations
2. A powerful C++ analysis engine with pattern recognition capabilities
3. An intermediate language system that bridges the gap between assembly and semantics
4. Multiple output formats for different analysis needs

This architecture allows Blutter to adapt to different Dart versions and provide valuable insights into Flutter applications without requiring source code access.

For more detailed information about specific components, see:
- [Component Overview](#2.1)
- [Build System](#2.2)
- [Core Analysis System](#3)
- [Dart Runtime Integration](#4)
- [Output Generation](#5)

---

# Page: Component Overview

# Component Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/sourcelist.cmake](blutter/sourcelist.cmake)
- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)

</details>



This page provides a detailed description of the main components in the Blutter system and their respective responsibilities. Blutter is organized as a modular reverse engineering tool that disassembles and analyzes Flutter/Dart applications to produce human-readable and analyzable output.

For information about the high-level architecture, see [System Architecture](#2). For details on the build system, see [Build System](#2.2).

## Core Components Architecture

The Blutter system consists of several key components that work together to load, analyze, and generate useful representations of Flutter applications.

```mermaid
classDiagram
    class "blutter.py" {
        Main entry point
        Detects Dart version
        Manages build process
        Executes analysis
    }
    
    class "DartApp" {
        Application model
        Manages libraries/classes
        Tracks functions
        Contains object pool
    }
    
    class "DartTypeDb" {
        Type system representation
        Type inference
        Type relationships
    }
    
    class "CodeAnalyzer" {
        Disassembly coordination
        Pattern recognition
        IL generation
    }
    
    class "Disassembler_arm64" {
        ARM64 disassembly
        Instruction decoding
    }
    
    class "DartDumper" {
        Output generation
        Symbol naming
        Code formatting
    }
    
    class "FridaWriter" {
        Frida script generation
        Runtime hooking
    }
    
    "blutter.py" --> "DartApp" : creates
    "DartApp" --> "DartTypeDb" : uses
    "DartApp" --> "CodeAnalyzer" : feeds code to
    "CodeAnalyzer" --> "Disassembler_arm64" : uses
    "CodeAnalyzer" --> "IL System" : produces
    "DartApp" --> "DartDumper" : provides data to
    "DartDumper" --> "FridaWriter" : uses
    "DartDumper" --> "IDA Pro Integration" : generates
```

Sources: [blutter.py:1-239](), [blutter/src/DartApp.h:1-87](), [blutter/src/CodeAnalyzer.h:1-220](), [blutter/src/DartDumper.cpp:1-859]()

## Python Command-Line Interface

The Python components provide the command-line interface and manage the overall workflow.

```mermaid
graph TD
    subgraph "Python Layer"
        A["blutter.py"]
        B["dartvm_fetch_build.py"]
        C["extract_dart_info.py"]
    end
    
    A --> B : "Fetches Dart VM"
    A --> C : "Extracts Dart version"
    A --> D["Blutter executable"] : "Builds and executes"
    
    E["Flutter app\n(libapp.so)"] --> A : "Input"
    F["libflutter.so"] --> A : "Input"
    
    D --> G["Analysis outputs"] : "Produces"
```

The Python layer is responsible for:

1. **Input Processing**: Handles APK files, extracting required libraries
2. **Dart Version Detection**: Identifies the Dart version using `extract_dart_info.py`
3. **Build Management**: Fetches the appropriate Dart VM and builds the Blutter executable
4. **Output Management**: Sets up output directories and manages file generation

The main flow is defined in `blutter.py`, which parses command-line arguments, extracts Flutter libraries if needed, and launches the C++ Blutter executable with the appropriate parameters.

Sources: [blutter.py:24-48](), [blutter.py:164-199](), [blutter.py:211-238]()

## Application Model Components

The application model components represent the structure of a Dart application.

```mermaid
classDiagram
    class "DartApp" {
        +LoadInfo()
        +GetClass()
        +GetFunction()
        +GetObjectPool()
    }
    
    class "DartLibrary" {
        +AddClass()
        +CreatePath()
    }
    
    class "DartClass" {
        +Id()
        +Name()
        +Fields()
        +Functions()
    }
    
    class "DartFunction" {
        +Address()
        +Size()
        +Name()
        +FullName()
    }
    
    class "DartField" {
        +Name()
        +Type()
        +IsStatic()
    }
    
    class "DartTypeDb" {
        +FindOrAdd()
        +FindOrAddClass()
    }
    
    "DartApp" o-- "DartLibrary" : contains
    "DartLibrary" o-- "DartClass" : contains
    "DartClass" o-- "DartFunction" : contains
    "DartClass" o-- "DartField" : contains
    "DartApp" o-- "DartTypeDb" : uses
```

The application model provides a structured representation of the Dart application:

1. **DartApp**: The main container for the entire application
   - Loads and manages libraries, classes, functions, and the object pool
   - Provides access to application metadata and type information
   - Maintains mappings from addresses to functions and classes

2. **DartLibrary**: Represents a Dart library
   - Contains classes defined in that library
   - Manages library-level metadata

3. **DartClass**: Represents a Dart class
   - Contains fields and functions
   - Stores class metadata such as class ID and parent class

4. **DartFunction**: Represents a Dart function
   - Stores information about function address, size, and name
   - Links to analyzed code when available

5. **DartField**: Represents a field in a Dart class
   - Stores field name, type, and other metadata

6. **DartTypeDb**: Manages Dart type information
   - Stores and provides access to type arguments and class types
   - Assists in type inference during analysis

Sources: [blutter/src/DartApp.h:8-86]()

## Code Analysis Components

The code analysis components are responsible for disassembling and analyzing the machine code.

```mermaid
graph TD
    A["CodeAnalyzer"] --> B["Disassembler"]
    B --> C["AsmInstructions"]
    A --> D["AsmTexts"]
    A --> E["AnalyzedFnData"]
    E --> F["IL Instructions"]
    
    subgraph "State Management"
        G["AnalyzingState"]
        H["AnalyzingVars"]
        I["FnParams"]
    end
    
    E --> G
    E --> H
    E --> I
```

The code analysis system consists of:

1. **CodeAnalyzer**: The main component for analyzing code
   - Coordinates the disassembly process
   - Converts assembly to intermediate language (IL)
   - Manages analysis state

2. **Disassembler**: Disassembles machine code
   - Supports ARM64 architecture
   - Produces `AsmInstructions` that represent the raw disassembly

3. **AsmTexts**: Enhanced representation of assembly instructions
   - Includes annotations for thread offsets, pool offsets, and function calls
   - Provides access methods for finding instructions by address

4. **AnalyzedFnData**: Stores analysis results for a function
   - Contains the IL instructions generated from analysis
   - Manages state during analysis
   - Tracks function parameters and their information

5. **AnalyzingState**: Manages register and local variable state during analysis
   - Tracks register contents and their semantic meaning
   - Maintains information about local variables

6. **AnalyzingVars**: Manages variable values during analysis
   - Creates and manages variables for parameters and other values
   - Handles pending IL instructions for initialization

7. **FnParams**: Represents function parameters
   - Stores information about parameter registers, offsets, and types
   - Manages fixed and optional parameters

The CodeAnalyzer processes functions by first disassembling them with the Disassembler, then analyzing the instructions to create IL representations, and finally storing the results in AnalyzedFnData.

Sources: [blutter/src/CodeAnalyzer.h:1-220]()

## Intermediate Language System

The Intermediate Language (IL) system provides a higher-level representation of the disassembled code.

```mermaid
classDiagram
    class "ILInstr" {
        +Kind()
        +Start()
        +End()
        +Range()
        +ToString()
    }
    
    ILInstr <|-- "ControlFlowInstr"
    ILInstr <|-- "MemoryAccessInstr"
    ILInstr <|-- "TypeOperationInstr"
    ILInstr <|-- "StackOperationInstr"
    
    ControlFlowInstr <|-- "CallInstr"
    ControlFlowInstr <|-- "ReturnInstr"
    ControlFlowInstr <|-- "BranchInstr"
    
    MemoryAccessInstr <|-- "LoadFieldInstr"
    MemoryAccessInstr <|-- "StoreFieldInstr"
    
    TypeOperationInstr <|-- "AllocateObjectInstr"
    TypeOperationInstr <|-- "TestTypeInstr"
    
    StackOperationInstr <|-- "EnterFrameInstr"
    StackOperationInstr <|-- "LeaveFrameInstr"
```

The IL system translates low-level machine instructions into a more semantic representation:

1. **ILInstr**: Base class for all IL instructions
   - Provides common functionality like address range and string representation
   - Categorizes instructions by kind (e.g., control flow, memory access)

2. **ControlFlowInstr**: Represents control flow operations
   - Includes calls, returns, and branches
   - Simplifies complex control flow patterns in the original code

3. **MemoryAccessInstr**: Represents memory access operations
   - Includes field loads and stores
   - Provides semantic information about the accessed fields

4. **TypeOperationInstr**: Represents type-related operations
   - Includes object allocation and type testing
   - Provides information about Dart types

5. **StackOperationInstr**: Represents stack management operations
   - Includes frame entry and exit
   - Manages stack allocation and overflow checking

The IL system makes the disassembled code easier to understand by providing a higher-level, more semantic representation of the operations being performed.

Sources: [blutter/src/CodeAnalyzer.h:3]()

## Output Generation Components

The output generation components produce various formats for analysis tools.

```mermaid
graph TD
    A["DartDumper"] --> B["Assembly with symbols"]
    A --> C["IDA Pro scripts"]
    A --> D["Object Pool dump"]
    A --> E["FridaWriter"]
    E --> F["Frida scripts"]
    
    G["AnalyzedFnData"] --> A
    H["DartApp"] --> A
```

The output generation system consists of:

1. **DartDumper**: The main component for generating output
   - Produces annotated assembly code
   - Generates IDA Pro scripts
   - Dumps object pools and their contents
   - Manages conversion of objects to string representations

2. **FridaWriter**: Generates Frida scripts for dynamic analysis
   - Creates scripts for hooking functions at runtime
   - Provides access to runtime values

The DartDumper processes the application model and analysis results to produce:

- **Assembly with symbols**: Annotated disassembly with function names, variable names, and comments
- **IDA Pro scripts**: Python scripts for importing symbols and structures into IDA Pro
- **Object Pool dump**: Detailed information about the objects in the object pool
- **Frida scripts**: Scripts for dynamic analysis at runtime

The output formats provide different ways to analyze the application, from static analysis with IDA Pro to dynamic analysis with Frida.

Sources: [blutter/src/DartDumper.cpp:1-859]()

## Component Interaction Flow

The following diagram illustrates how components interact during the analysis process:

```mermaid
sequenceDiagram
    participant User
    participant blutter.py
    participant DartApp
    participant CodeAnalyzer
    participant DartDumper
    
    User->>blutter.py: Execute with input files
    blutter.py->>blutter.py: Detect Dart version
    blutter.py->>blutter.py: Build/fetch Blutter executable
    blutter.py->>DartApp: Create and load application
    
    DartApp->>DartApp: Load classes and functions
    DartApp->>DartApp: Build type database
    DartApp->>DartApp: Load object pool
    
    DartApp->>CodeAnalyzer: Analyze application code
    CodeAnalyzer->>CodeAnalyzer: Disassemble functions
    CodeAnalyzer->>CodeAnalyzer: Generate IL
    
    DartApp->>DartDumper: Generate outputs
    DartDumper->>DartDumper: Create IDA scripts
    DartDumper->>DartDumper: Dump assembly with annotations
    DartDumper->>DartDumper: Dump object pool
    
    DartDumper->>User: Return output files
```

The analysis flow proceeds as follows:

1. The user executes `blutter.py` with input files (APK or extracted libraries)
2. `blutter.py` detects the Dart version and builds or fetches the appropriate Blutter executable
3. The Blutter executable creates a `DartApp` instance and loads the application
4. `DartApp` loads classes, functions, and the object pool
5. `CodeAnalyzer` processes each function to disassemble it and generate IL
6. `DartDumper` produces various outputs based on the analysis results
7. The outputs are written to the specified output directory

This flow enables Blutter to transform a Flutter application into formats that can be analyzed with standard reverse engineering tools.

Sources: [blutter.py:200-218](), [blutter/src/DartDumper.cpp:85-152](), [blutter/src/DartDumper.cpp:279-378]()

## Data Exchange Between Components

The components exchange several key data structures:

1. **DartFunction**: Passes function information from DartApp to CodeAnalyzer and DartDumper
2. **AnalyzedFnData**: Passes analysis results from CodeAnalyzer to DartDumper
3. **AsmTexts**: Represents annotated assembly instructions used by both CodeAnalyzer and DartDumper
4. **IL Instructions**: Represents the intermediate language generated by CodeAnalyzer and used by DartDumper

These data structures enable the components to share information effectively without tight coupling.

Sources: [blutter/src/CodeAnalyzer.h:157-203](), [blutter/src/DartDumper.cpp:307-372]()

## Summary

The Blutter system is composed of several interconnected components that work together to analyze Flutter applications:

1. **Python Layer**: Manages the overall workflow, detects Dart versions, and builds the Blutter executable
2. **Application Model**: Represents the structure of the Dart application, including libraries, classes, and functions
3. **Code Analysis**: Disassembles and analyzes the machine code, generating intermediate language representations
4. **Output Generation**: Produces various formats for analysis tools, including IDA Pro scripts and annotated assembly

These components enable Blutter to transform compiled Flutter applications into formats that are easier to analyze and understand, supporting both static and dynamic analysis approaches.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/src/DartLoader.cpp](blutter/src/DartLoader.cpp)
- [extract_dart_info.py](extract_dart_info.py)
- [scripts/CMakeLists.txt](scripts/CMakeLists.txt)
- [scripts/dartvm_create_srclist.py](scripts/dartvm_create_srclist.py)
- [scripts/dartvm_make_version.py](scripts/dartvm_make_version.py)

</details>



This document describes the build system of Blutter, focusing on how it handles Dart VM integration and compiles the necessary components for analyzing Flutter applications. The build system is responsible for fetching the correct Dart VM version, building it as a library, and then using that library to build the Blutter executable.

For information about general system architecture, see [System Architecture](#2).

## Build Process Overview

The Blutter build process consists of several key stages designed to create a compatible analyzer for any target Flutter application.

```mermaid
flowchart TD
    subgraph "Input"
        libapp["libapp.so"]
        libflutter["libflutter.so"]
    end
    
    subgraph "Version Detection"
        extract["extract_dart_info.py"]
        libapp --> extract
        libflutter --> extract
        extract --> dart_version["Dart Version"]
        extract --> snapshot_hash["Snapshot Hash"]
        extract --> target_os["Target OS"]
        extract --> target_arch["Target Architecture"]
    end
    
    subgraph "Dart VM Build"
        fetch_build["dartvm_fetch_build.py"]
        dart_version --> fetch_build
        snapshot_hash --> fetch_build
        target_os --> fetch_build
        target_arch --> fetch_build
        
        fetch_build --> checkout["Checkout Dart SDK"]
        checkout --> create_srclist["Create Source List"]
        create_srclist --> cmake_dart["Configure CMake"]
        cmake_dart --> build_lib["Build Dart VM Library"]
    end
    
    subgraph "Blutter Build"
        build_lib --> blutter_cmake["Blutter CMakeLists.txt"]
        blutter_cmake --> build_blutter["Build Blutter Executable"]
    end
    
    subgraph "Output"
        build_blutter --> blutter_exe["blutter_dartvm{version}_{os}_{arch}"]
    end
```

Sources: [dartvm_fetch_build.py:49-136](), [extract_dart_info.py:105-127]()

## Dart Version Detection

Before building, the system needs to determine which version of the Dart VM to use. This is extracted from the Flutter application binary files.

### Detection Process

1. The system extracts the Dart snapshot hash and flags from `libapp.so`
2. It identifies the Flutter engine ID and architecture from `libflutter.so`
3. If the Dart version isn't directly available, it retrieves it from the Flutter SDK URL

```mermaid
flowchart TD
    libapp["libapp.so"] --> extract_snapshot["Extract Snapshot Hash & Flags"]
    libflutter["libflutter.so"] --> extract_engine["Extract Engine IDs & Architecture"]
    
    extract_engine --> dart_version_check{"Dart Version\nAvailable?"}
    dart_version_check -->|Yes| dart_version["Use Direct Dart Version"]
    dart_version_check -->|No| fetch_sdk["Get SDK URL from Engine ID"]
    
    fetch_sdk --> get_commit["Extract Dart Commit & Version"]
    get_commit --> dart_version
    
    extract_snapshot --> final_info["Complete Dart Info"]
    dart_version --> final_info
    extract_engine --> final_info
```

Sources: [extract_dart_info.py:105-127]()

| Extracted Information | Source | Purpose |
|-----------------------|--------|---------|
| Dart Version | `libflutter.so` or SDK URL | Determines which Dart SDK to fetch |
| Snapshot Hash | `libapp.so` | Used for version consistency checking |
| Target OS | `libflutter.so` | Determines build target (android/ios) |
| Target Architecture | `libflutter.so` | Determines build architecture (arm64/x64) |

Sources: [extract_dart_info.py:15-28](), [extract_dart_info.py:30-58]()

## Dart VM Fetch and Build

Once the Dart version is determined, the system fetches and builds the corresponding Dart VM as a library.

### Dart SDK Checkout

The system performs a sparse checkout of the Dart SDK repository at the required version:

1. Clones the Dart SDK repository at the specified version tag
2. Uses a sparse checkout to only download necessary files (runtime, tools, and dependencies)
3. Applies patches if needed for compatibility with the current Python version

Sources: [dartvm_fetch_build.py:49-102]()

### Source Files Collection

The build system identifies all required source files for the Dart VM:

1. Extracts source lists from `.gni` files in the Dart SDK
2. Collects sources from VM, platform, heap, FFI, and regexp directories
3. Adds sources for libraries (async, concurrent, core, etc.)
4. Generates a `sourcelist.cmake` file with all required sources

Sources: [scripts/dartvm_create_srclist.py:1-102]()

### Dart VM Library Build

The system builds the Dart VM as a static library:

1. Creates a CMake build configuration tailored for the target OS and architecture
2. Sets appropriate compiler options and definitions
3. Builds the library using Ninja
4. Installs the library to the packages directory

```mermaid
flowchart TD
    subgraph "Dart SDK Source Management"
        checkout["Checkout Dart SDK Repository"]
        sparse["Sparse Checkout\n(runtime, tools, dependencies)"]
        patch["Apply Compatibility Patches"]
        version["Generate Version Info"]
        checkout --> sparse
        sparse --> patch
        patch --> version
    end
    
    subgraph "Source Collection"
        gni["Extract Sources from .gni Files"]
        srclist["Generate sourcelist.cmake"]
        gni --> srclist
    end
    
    subgraph "CMake Configuration"
        cmake_template["CMakeLists.txt Template"]
        cmake_config["Generate CMake Configuration"]
        cmake_template --> cmake_config
        version --> cmake_config
        srclist --> cmake_config
    end
    
    subgraph "Build Process"
        ninja["Build with Ninja"]
        install["Install Library to Packages"]
        cmake_config --> ninja
        ninja --> install
    end
    
    install --> dartvm_lib["dartvm{version}_{os}_{arch}\nStatic Library"]
```

Sources: [dartvm_fetch_build.py:104-131](), [scripts/CMakeLists.txt:1-174]()

## Blutter Tool Build

After the Dart VM library is built, the system builds the Blutter executable.

### CMake Configuration

The Blutter CMake configuration:
1. Accepts a DARTLIB parameter to specify which Dart VM library to link against
2. Sets appropriate compiler options based on the platform
3. Configures various features based on Dart VM version compatibility flags

Sources: [blutter/CMakeLists.txt:1-114]()

### Feature Configuration

The build system can enable or disable various features based on the Dart VM version:

| Feature Flag | Purpose |
|--------------|---------|
| OLD_MAP_SET_NAME | Support for old map naming convention |
| NO_LAST_INTERNAL_ONLY_CID | Compatibility with newer class ID systems |
| HAS_SHARED_CLASS_TABLE | Support for shared class tables |
| HAS_TYPE_REF | Support for type references |
| HAS_RECORD_TYPE | Support for record types |
| NO_CODE_ANALYSIS | Disable code analysis features |

Sources: [blutter/CMakeLists.txt:79-109]()

### Final Executable

The final executable is named according to the Dart VM version, OS, and architecture it supports:

```
blutter_dartvm{version}_{os}_{arch}
```

This naming scheme ensures that the correct Blutter version is used for analyzing Flutter applications built with a specific Dart version.

Sources: [blutter/CMakeLists.txt:11-11]()

## Dart Runtime Integration

The Blutter executable integrates with the Dart runtime to analyze Flutter applications.

### Runtime Initialization

When Blutter runs, it initializes the Dart VM with appropriate flags:

1. Sets VM flags for precompilation mode
2. Initializes the Dart VM with snapshot data
3. Creates and configures an isolate for the Flutter application

```mermaid
flowchart TD
    subgraph "Dart VM Integration"
        init_flags["Initialize VM Flags\n(DartLoader::Load)"]
        init_vm["Initialize Dart VM\n(init_dart)"]
        load_isolate["Load Isolate\n(load_isolate)"]
        init_flags --> init_vm
        init_vm --> load_isolate
    end
    
    subgraph "Blutter Execution"
        load["Load Flutter Application"]
        analyze["Analyze Application Code"]
        dump["Generate Analysis Results"]
        load --> analyze
        analyze --> dump
    end
    
    load_isolate --> load
```

Sources: [blutter/src/DartLoader.cpp:8-78]()

## Build System File Structure

The build system consists of several key files:

| File | Purpose |
|------|---------|
| dartvm_fetch_build.py | Main script for fetching and building the Dart VM |
| extract_dart_info.py | Extracts Dart information from Flutter application files |
| scripts/dartvm_create_srclist.py | Generates source file lists for the Dart VM build |
| scripts/CMakeLists.txt | Template for building the Dart VM library |
| blutter/CMakeLists.txt | Configuration for building the Blutter executable |
| blutter/src/DartLoader.cpp | Code for loading and initializing the Dart VM |

Sources: [dartvm_fetch_build.py](), [extract_dart_info.py](), [scripts/dartvm_create_srclist.py](), [scripts/CMakeLists.txt](), [blutter/CMakeLists.txt](), [blutter/src/DartLoader.cpp]()

## Dependencies

The build system has several dependencies:

1. **External Tools**:
   - Git - For fetching the Dart SDK
   - CMake - For configuring the build
   - Ninja - For building the Dart VM and Blutter
   - Python - For running the build scripts

2. **Libraries**:
   - ICU - Required by the Dart VM
   - Capstone - Used for disassembly in Blutter

Sources: [dartvm_fetch_build.py:7-10](), [scripts/CMakeLists.txt:16-22](), [blutter/CMakeLists.txt:28-38]()

---

# Page: Python Orchestration

# Python Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter.py](blutter.py)
- [blutter/src/DartLoader.cpp](blutter/src/DartLoader.cpp)
- [dartvm_fetch_build.py](dartvm_fetch_build.py)
- [extract_dart_info.py](extract_dart_info.py)
- [scripts/CMakeLists.txt](scripts/CMakeLists.txt)

</details>



This page describes the Python layer that drives Blutter end-to-end: version detection, Dart SDK acquisition, Blutter executable construction, and final invocation. It covers `blutter.py`, `extract_dart_info.py`, and `dartvm_fetch_build.py`. For the CMake build system details (flags, source list generation, Dart VM static library structure) see [Build System](#2.2). For the C++ analysis pipeline that the resulting executable runs, see [Core Analysis System](#3).

---

## Overview

The Python layer has three responsibilities:

| Responsibility | Module | Key entry point |
|---|---|---|
| Detect Dart version from binaries | `extract_dart_info.py` | `extract_dart_info()` |
| Clone + compile the Dart SDK as a static library | `dartvm_fetch_build.py` | `fetch_and_build()` |
| Build the Blutter executable and invoke it | `blutter.py` | `build_and_run()` |

All three are coordinated by `blutter.py`, which is the only script users invoke directly.

Sources: [blutter.py:1-13](), [dartvm_fetch_build.py:1-20](), [extract_dart_info.py:1-13]()

---

## Entry Point: `blutter.py`

The `main` function in `blutter.py` is the top-level dispatcher. It accepts either an APK file or a directory containing `libapp.so` and `libflutter.so`.

**Input resolution diagram:**

```mermaid
flowchart TD
    A["main(indir, outdir, ...)"]
    B{"indir ends with .apk?"}
    C["extract_libs_from_apk(indir, tmp_dir)\nreturns libapp_file, libflutter_file"]
    D["find_lib_files(indir)\nreturns libapp_file, libflutter_file"]
    E["main2(libapp_file, libflutter_file, outdir, ...)"]
    F["main_no_flutter(libapp_path, dart_version, ...)"]
    G{"--dart-version\nflag set?"}

    G -->|"yes"| F
    G -->|"no"| A
    A --> B
    B -->|"yes"| C
    B -->|"no"| D
    C --> E
    D --> E
```

Sources: [blutter.py:223-250]()

When `--dart-version` is supplied, `main_no_flutter` bypasses `libflutter.so` entirely and constructs a `DartLibInfo` directly from the `version_os_arch` string. This is useful when `libflutter.so` is unavailable.

`find_lib_files` also accepts `App` and `Flutter` as filenames (iOS naming conventions), in addition to the standard `.so` names.

Sources: [blutter.py:50-63](), [blutter.py:212-216]()

---

## `DartLibInfo`: The Central Build Descriptor

`DartLibInfo` (defined in `dartvm_fetch_build.py`) is a plain data class that encapsulates all parameters needed to uniquely identify a Dart VM build.

```mermaid
classDiagram
    class DartLibInfo {
        +version: str
        +os_name: str
        +arch: str
        +snapshot_hash: str
        +has_compressed_ptrs: bool
        +lib_name: str
    }
```

The `lib_name` field is derived as `dartvm{version}_{os_name}_{arch}` (e.g. `dartvm3.4.2_android_arm64`). This string is used as:

- The name of the compiled static library (`lib{lib_name}.a` on Unix, `{lib_name}.lib` on Windows)
- The CMake project name inside `dartsdk/v{version}/CMakeLists.txt`
- Part of the Blutter executable name in `bin/`

If `has_compressed_ptrs` is not provided, it defaults to `True` for all platforms except iOS.

Sources: [dartvm_fetch_build.py:35-48]()

---

## Version Detection: `extract_dart_info.py`

Before anything can be built, the exact Dart version and snapshot configuration must be extracted from the binaries. This is handled by `extract_dart_info()`, which calls two lower-level functions.

**Version detection flow:**

```mermaid
flowchart LR
    subgraph "extract_dart_info.py"
        A["extract_dart_info(libapp_file, libflutter_file)"]
        B["extract_snapshot_hash_flags(libapp_file)"]
        C["extract_libflutter_info(libflutter_file)"]
        D["get_dart_sdk_url_size(engine_ids)"]
        E["get_dart_commit(sdk_url)"]
    end

    A --> B
    A --> C
    C -->|"dart_version is None"| D
    D --> E
    B -->|"snapshot_hash, flags"| A
    C -->|"engine_ids, dart_version, arch, os_name"| A
    E -->|"commit_id, dart_version"| A
```

Sources: [extract_dart_info.py:104-125]()

### `extract_snapshot_hash_flags`

Reads `libapp.so` as an ELF using `pyelftools`. It locates the `_kDartVmSnapshotData` symbol in the `.dynsym` section and reads:
- A 32-byte ASCII `snapshot_hash` at offset +20 from the symbol
- A null-terminated flags string immediately after (e.g. `compressed-pointers null-safety`)

The `compressed-pointers` flag in this string determines `DartLibInfo.has_compressed_ptrs`.

Sources: [extract_dart_info.py:15-28](), [blutter.py:164-165]()

### `extract_libflutter_info`

Reads `libflutter.so` to determine:
- **Architecture**: from ELF `e_machine` header (`EM_AARCH64` → `arm64`, `EM_IA_64` → `x64`)
- **Engine IDs**: two 40-character SHA-1 hashes found via regex in `.rodata`
- **Dart version**: a version string embedded in `.rodata` matching the pattern `{version} (stable|beta|dev)`

If the version string is absent (some beta/dev builds), the engine IDs are used to query Google Cloud Storage.

Sources: [extract_dart_info.py:30-57]()

### `get_dart_commit` / `get_dart_sdk_url_size`

When `dart_version` cannot be found directly in `libflutter.so`, these functions query:
```
https://storage.googleapis.com/flutter_infra_release/flutter/{engine_id}/dart-sdk-windows-x64.zip
```
Only the first 4096 bytes of the ZIP are fetched (via an HTTP `Range` header). The `dart-sdk/version` and `dart-sdk/revision` entries are parsed directly from the ZIP local file headers without downloading the full archive.

Sources: [extract_dart_info.py:59-102]()

---

## Dart SDK Acquisition: `dartvm_fetch_build.py`

Once `DartLibInfo` is constructed, `blutter.py` checks whether the compiled Dart VM static library already exists in `packages/lib/`. If not, it calls `fetch_and_build(info)`.

### `checkout_dart`

Performs a minimal git clone of the Dart SDK at the exact version tag:

```
git clone -b {version} --depth 1 --filter=blob:none --sparse {DART_GIT_URL} {clonedir}
git sparse-checkout set runtime tools third_party/double-conversion
```

The clone directory is `dartsdk/v{version}/`. If the clone directory exists but `runtime/vm/version.cc` is missing (indicating a failed previous attempt), the directory is deleted and cloning is retried.

After cloning, `version.cc` is generated by one of two methods:
- If `snapshot_hash` is `None`: the SDK's own `tools/make_version.py` is invoked.
- If `snapshot_hash` is set: `scripts/dartvm_make_version.py` is invoked with the hash, producing a `version.cc` that matches the binary's embedded hash.

**Platform patches applied during `checkout_dart`:**

| Condition | File patched | Change |
|---|---|---|
| Python ≥ 3.12 and old Dart SDK | `tools/utils.py` | Replace `import imp` with `importlib` equivalent |
| Windows + Dart ≥ 3.8 | `runtime/platform/unwinding_records.h` | Comment out `RUNTIME_FUNCTION` declaration for ARM64 |

Sources: [dartvm_fetch_build.py:50-120]()

### `cmake_dart`

Copies the `scripts/CMakeLists.txt` template into the cloned SDK directory, substituting `VERSION_PLACE_HOLDER` with the actual version string. It also writes a `Config.cmake.in` file and runs `scripts/dartvm_create_srclist.py` to generate `sourcelist.cmake`.

Then it runs CMake + Ninja:
```
cmake -GNinja -B {builddir} -DTARGET_OS={os_name} -DTARGET_ARCH={arch}
      -DCOMPRESSED_PTRS={0|1} -DCMAKE_BUILD_TYPE=Release
ninja
cmake --install .
```

The install step copies the static library into `packages/lib/` and the SDK headers into `packages/include/dartvm{version}/`.

Sources: [dartvm_fetch_build.py:122-153]()

---

## `BlutterInput`: Blutter Build Parameters

`BlutterInput` (in `blutter.py`) combines `DartLibInfo` with invocation options and derives the Blutter executable filename.

```mermaid
classDiagram
    class BlutterInput {
        +libapp_path: str
        +dart_info: DartLibInfo
        +outdir: str
        +rebuild_blutter: bool
        +create_vs_sln: bool
        +no_analysis: bool
        +name_suffix: str
        +blutter_name: str
        +blutter_file: str
    }
```

The `name_suffix` and `blutter_name` fields are derived as follows:

| Condition | Suffix appended |
|---|---|
| `not dart_info.has_compressed_ptrs` | `_no-compressed-ptrs` |
| `no_analysis` | `_no-analysis` |
| Dart version < 2.15 | forces `no_analysis = True` |

The final executable path is `bin/blutter_{lib_name}{name_suffix}[.exe]`.

Sources: [blutter.py:24-47]()

---

## Compatibility Macros: `find_compat_macro`

Before invoking CMake for the Blutter executable, `find_compat_macro` inspects the installed SDK headers in `packages/include/dartvm{version}/vm/` to determine which preprocessor macros to pass to the C++ build.

**Macro detection logic:**

```mermaid
flowchart TD
    subgraph "class_id.h"
        A{"V(LinkedHashMap) present?"}
        A -->|"yes"| B["-DOLD_MAP_SET_NAME=1"]
        B --> C{"V(ImmutableLinkedHashMap) absent?"}
        C -->|"yes"| D["-DOLD_MAP_NO_IMMUTABLE=1"]
        A2{"kLastInternalOnlyCid absent?"}
        A2 -->|"yes"| E["-DNO_LAST_INTERNAL_ONLY_CID=1"]
        A3{"V(TypeRef) present?"}
        A3 -->|"yes"| F["-DHAS_TYPE_REF=1"]
        A4{"Dart 3.x + V(RecordType) present?"}
        A4 -->|"yes"| G["-DHAS_RECORD_TYPE=1"]
    end
    subgraph "class_table.h"
        H{"SharedClassTable present?"}
        H -->|"yes"| I["-DHAS_SHARED_CLASS_TABLE=1"]
    end
    subgraph "stub_code_list.h"
        J{"V(InitLateStaticField) absent?"}
        J -->|"yes"| K["-DNO_INIT_LATE_STATIC_FIELD=1"]
    end
    subgraph "object_store.h"
        L{"build_generic_method_extractor_code absent?"}
        L -->|"yes"| M["-DNO_METHOD_EXTRACTOR_STUB=1"]
    end
    subgraph "object.h"
        N{"AsTruncatedInt64Value() absent?"}
        N -->|"yes"| O["-DUNIFORM_INTEGER_ACCESS=1"]
    end
    P{"no_analysis?"}
    P -->|"yes"| Q["-DNO_CODE_ANALYSIS=1"]
```

Sources: [blutter.py:80-136]()

These macros are passed directly to the `cmake_blutter` invocation as `-D` flags.

---

## Blutter Executable Build: `cmake_blutter`

`cmake_blutter` runs CMake + Ninja for the C++ Blutter tool itself (the `blutter/` subdirectory):

```
cmake -GNinja -B {builddir}
      -DDARTLIB={lib_name}
      -DNAME_SUFFIX={name_suffix}
      -DCMAKE_BUILD_TYPE=Release
      {compat_macros...}
ninja
cmake --install .
```

On macOS with a system version older than 15, the LLVM 16 compiler from Homebrew is used explicitly by setting the `CC`/`CXX` environment variables.

The install step places the compiled binary in `bin/`.

Sources: [blutter.py:138-155]()

---

## Cache Check and Execution: `build_and_run`

`build_and_run` is the final coordination step. It ties together the Dart SDK cache, the Blutter executable cache, and the analysis invocation.

**`build_and_run` decision flow:**

```mermaid
flowchart TD
    S["build_and_run(input: BlutterInput)"]
    A{"blutter_file exists\nand not rebuild_blutter?"}
    B{"dartlib .a/.lib\nexists in packages/lib/?"}
    C["fetch_and_build(dart_info)\n= checkout_dart + cmake_dart"]
    D["cmake_blutter(input)"]
    E{"create_vs_sln?"}
    F["cmake with Visual Studio generator\ninto outdir/"]
    G["subprocess.run([blutter_file, '-i', libapp_path, '-o', outdir])"]

    S --> A
    A -->|"no"| B
    B -->|"no"| C
    C --> D
    B -->|"yes"| D
    A -->|"yes"| E
    D --> E
    E -->|"yes"| F
    E -->|"no"| G
```

Sources: [blutter.py:167-210]()

Key points:
- The dartlib static library in `packages/lib/` is checked separately from the Blutter binary. This means the `dartsdk/` checkout and build directories can be deleted after a successful install without affecting future runs.
- `--rebuild` sets `rebuild_blutter = True`, which forces `cmake_blutter` to run even if the binary exists.
- `--vs-sln` skips execution entirely and generates a Visual Studio solution in `outdir/`, copying any `.dll` files from `bin/` into `outdir/Debug/`.
- The final invocation passes only `-i {libapp_path}` and `-o {outdir}` to the Blutter executable; all version detection and build decisions are made at the Python level.

---

## Full Orchestration Sequence

```mermaid
sequenceDiagram
    participant U as "User"
    participant BP as "blutter.py"
    participant EDI as "extract_dart_info.py"
    participant DFB as "dartvm_fetch_build.py"
    participant BIN as "bin/ cache"
    participant EXE as "blutter executable"

    U->>BP: "python3 blutter.py indir outdir [flags]"
    BP->>EDI: "extract_dart_info(libapp, libflutter)"
    EDI-->>BP: "DartLibInfo(version, os, arch, compressed_ptrs, snapshot_hash)"
    BP->>BP: "BlutterInput(dart_info, flags) -> blutter_file path"
    BP->>BIN: "check blutter_file exists?"
    alt "not cached or --rebuild"
        BP->>BIN: "check packages/lib/libdartvm*.a"
        alt "dartlib not built"
            BP->>DFB: "fetch_and_build(dart_info)"
            DFB->>DFB: "checkout_dart() -> dartsdk/v{ver}/"
            DFB->>DFB: "cmake_dart() -> packages/lib/libdartvm*.a"
        end
        BP->>BP: "find_compat_macro(version)"
        BP->>BP: "cmake_blutter(input) -> bin/blutter_*"
    end
    BP->>EXE: "subprocess.run([blutter_file, -i, libapp, -o, outdir])"
    EXE-->>U: "asm/ objs.txt pp.txt ida_script/ blutter_frida.js"
```

Sources: [blutter.py:157-210](), [dartvm_fetch_build.py:151-153](), [extract_dart_info.py:104-125]()

---

# Page: Core Analysis System

# Core Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/CodeAnalyzer.h](blutter/src/CodeAnalyzer.h)
- [blutter/src/CodeAnalyzer_arm64.cpp](blutter/src/CodeAnalyzer_arm64.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)

</details>



This page describes the code analysis pipeline: how Blutter takes raw machine bytes from a `DartFunction`, runs them through the Capstone disassembler, applies ARM64-specific pattern matching, and stores the result as an annotated IL representation attached to each function.

For the disassembler and register abstraction layer beneath this pipeline, see [ARM64 Code Analysis](#3.1). For the IL instruction hierarchy that this system produces, see [Intermediate Language](#3.2). For the disassembler wrapper itself, see [Disassembler](#3.3). For how `DartFunction` and `DartApp` are constructed prior to analysis, see [Dart Application Model](#4.3).

---

## Role in the Overall Pipeline

The analysis system sits between loading and output. `DartApp::LoadInfo()` builds the object model; `CodeAnalyzer::AnalyzeAll()` then iterates every non-internal function and enriches it with structured data. Downstream, `DartDumper` and `FridaWriter` consume that enriched data to produce output files.

**Diagram: Analysis System Context**

```mermaid
flowchart LR
    LOAD["DartApp::LoadInfo()"]
    CA["CodeAnalyzer::AnalyzeAll()"]
    FN["DartFunction::SetAnalyzedData()"]
    DD["DartDumper"]
    FW["FridaWriter"]

    LOAD -->|"populates DartFunction[]"| CA
    CA -->|"AnalyzedFnData"| FN
    FN -->|"per-function IL + AsmTexts"| DD
    FN --> FW
```

Sources: [blutter/src/main.cpp:38-53](), [blutter/src/CodeAnalyzer.cpp:12-34]()

---

## Entry Point: `CodeAnalyzer::AnalyzeAll()`

`CodeAnalyzer` is instantiated in `main.cpp` with a reference to `DartApp` and has a single public method: `AnalyzeAll()`.

[blutter/src/CodeAnalyzer.cpp:12-34]()

The loop structure is:

```
for each lib (skip isInternal):
  for each class:
    for each DartFunction (skip Size() == 0):
      asm_insns = Disassembler::Disasm(...)
      dartFn->SetAnalyzedData(new AnalyzedFnData(..., convertAsm(asm_insns)))
      asm2il(dartFn, asm_insns)
```

- **`Disassembler::Disasm()`** — produces a `AsmInstructions` array (Capstone `cs_insn` wrappers).
- **`convertAsm()`** — converts the raw instruction array into `AsmTexts`, a structure of pre-formatted text strings indexed by address.
- **`AnalyzedFnData`** — allocated per function and immediately attached via `SetAnalyzedData()`.
- **`asm2il()`** — delegates to the architecture-specific `FunctionAnalyzer::asm2il()`.

The `NO_CODE_ANALYSIS` preprocessor gate wraps the entire body; when set, `AnalyzeAll()` is a no-op and the tool still produces stub-level output.

Sources: [blutter/src/CodeAnalyzer.cpp:1-36](), [blutter/src/CodeAnalyzer.h:205-219](), [blutter/src/main.cpp:38-42]()

---

## Per-Function Data: `AnalyzedFnData`

`AnalyzedFnData` is the central accumulator for everything the analyzer learns about one function. It is stored on the `DartFunction` and read by output components.

[blutter/src/CodeAnalyzer.h:157-203]()

| Field | Type | Purpose |
|---|---|---|
| `dartFn` | `DartFunction&` | Back-reference to the owning function |
| `asmTexts` | `AsmTexts` | Annotated, pre-formatted instruction text |
| `il_insns` | `vector<unique_ptr<ILInstr>>` | Ordered sequence of lifted IL |
| `params` | `FnParams` | Recovered parameter list |
| `stackSize` | `uint32_t` | Bytes allocated by the prologue |
| `useFramePointer` | `bool` | Whether FP is set up |
| `firstCheckStackOverflowAddr` | `uint64_t` | Address of first stack-limit check |
| `returnType` | `DartType*` | Inferred return type |
| `closureContextReg` / `closureContextLocalOffset` | `A64::Register` / `int32_t` | Closure context location |
| `typeArgumentReg` / `typeArgumentLocalOffset` | `A64::Register` / `int32_t` | Type argument location |

Methods `AddIL()`, `LastIL()`, and `RemoveLastIL()` manage the `il_insns` vector. `InitState()` / `DestroyState()` and `InitVars()` / `DestroyVars()` create and discard the transient `AnalyzingState` and `AnalyzingVars` objects that exist only during prologue analysis.

Sources: [blutter/src/CodeAnalyzer.h:157-203]()

---

## Annotated Assembly: `AsmTexts` and `AsmText`

`AsmTexts` wraps a `vector<AsmText>` and provides address-indexed lookup.

[blutter/src/CodeAnalyzer.h:10-60]()

Each `AsmText` record holds:

| Field | Type | Meaning |
|---|---|---|
| `addr` | `uint64_t` | Instruction address |
| `text[71]` | `char[]` | Pre-formatted mnemonic + operands |
| `dataType` | `DataType` enum | Annotation kind |
| (union) `threadOffset` | `uint64_t` | Thread-register access offset |
| (union) `poolOffset` | `uint64_t` | Object pool entry offset |
| (union) `boolVal` | `bool` | Inline boolean constant |
| (union) `callAddress` | `uint64_t` | Call target |

The `DataType` enum values are `None`, `ThreadOffset`, `PoolOffset`, `Boolean`, and `Call`. During pattern matching, `FunctionAnalyzer` calls private helpers (`setAsmTextDataPool`, `setAsmTextDataBoolean`, `setAsmTextDataCall`) to stamp annotations onto specific addresses. `DartDumper` later reads these annotations when generating assembly listings.

Sources: [blutter/src/CodeAnalyzer.h:10-60]()

---

## Pattern Matching Engine: `FunctionAnalyzer`

`FunctionAnalyzer` is an internal class defined in `CodeAnalyzer_arm64.cpp`. One instance is created per function inside `asm2il()`.

[blutter/src/CodeAnalyzer_arm64.cpp:212-295]()

**Diagram: FunctionAnalyzer Internal Wiring**

```mermaid
flowchart TD
    CTOR["FunctionAnalyzer(AnalyzedFnData*, DartFunction*, AsmInstructions&, DartApp&)"]
    ASM2IL["asm2il()"]
    PROLOGUE["handlePrologue(insn, endPrologueAddr)"]
    LOOP["matcher dispatch loop"]
    MATCHERS["matcherFns[] array\n(24 entries)"]
    ADDIL["fnInfo->AddIL(il)"]

    CTOR --> ASM2IL
    ASM2IL --> PROLOGUE
    PROLOGUE -->|"EnterFrame + AllocateStack + CheckStackOverflow"| ADDIL
    ASM2IL --> LOOP
    LOOP -->|"try each matcherFn"| MATCHERS
    MATCHERS -->|"non-null result"| ADDIL
    MATCHERS -->|"null = no match, advance insn"| LOOP
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:212-324]()

### Rollback Mechanism: `InsnMarker` and `InsnException`

[blutter/src/CodeAnalyzer_arm64.cpp:11-49]()

Pattern matching must be non-destructive when a pattern does not match. Two mechanisms enforce this:

- **`InsnMarker`** — RAII guard around an `AsmIterator`. On construction it saves the current position; on destruction it restores it unless `Take()` was called (which commits the advance and returns the saved address).
- **`InsnException`** — thrown by the `INSN_ASSERT(cond)` macro. It captures the failed condition string, the current instruction pointer, and the source location. `FunctionAnalyzer` catches it, prints a diagnostic, and continues.

```
INSN_ASSERT(insn.id() == ARM64_INS_LDR);
// if false → throws InsnException, InsnMarker destructor rewinds insn
```

### The `matcherFns` Dispatch Table

[blutter/src/CodeAnalyzer_arm64.cpp:297-324]()

The dispatch table is a static array of 24 member-function pointers, each with signature `unique_ptr<ILInstr>(FunctionAnalyzer::*)(AsmIterator&)`. The main loop tries each in order for every instruction position. The first non-null return wins.

| Index | Method | IL Kind Produced |
|---|---|---|
| 0 | `processEnterFrameInstr` | `EnterFrame` |
| 1 | `processLeaveFrameInstr` | `LeaveFrame` |
| 2 | `processAllocateStackInstr` | `AllocateStack` |
| 3 | `processCheckStackOverflowInstr` | `CheckStackOverflow` |
| 4 | `processCallLeafRuntime` | `CallLeafRuntime` |
| 5 | `processObjectPoolInstr` | pool load/store |
| 6 | `processLoadValueNoObjectPoolInstr` | `LoadValue` |
| 7 | `processDecompressPointerInstr` | `DecompressPointer` |
| 8 | `processClosureCallInstr` | `ClosureCall` |
| 9 | `processSaveRegisterInstr` | `SaveRegister` |
| 10 | `processLoadSavedRegisterInstr` | `RestoreRegister` |
| 11 | `processInitAsyncInstr` | `InitAsync` |
| 12 | `processCallInstr` | `Call` |
| 13 | `processGdtCallInstr` | `GdtCall` |
| 14 | `processReturnInstr` | `Return` |
| 15 | `processInstanceofNoTypeArgumentInstr` | `TestType` |
| 16 | `processBranchIfSmiInstr` | `BranchIfSmi` |
| 17 | `processLoadClassIdInstr` | `LoadClassId` |
| 18 | `processBoxInt64Instr` | `BoxInt64` |
| 19 | `processLoadInt32FromBoxOrSmiInstr` | `LoadInt32` |
| 20 | `processLoadTaggedClassIdMayBeSmiInstr` | `LoadTaggedClassIdMayBeSmi` |
| 21 | `processLoadFieldTableInstr` | field table load |
| 22 | `processTryAllocateObject` | `AllocateObject` |
| 23 | `processWriteBarrierInstr` | `WriteBarrier` |
| 24 | `processLoadStore` | generic load/store |

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:297-324]()

### Prologue Handling

`handlePrologue()` is called before the main dispatch loop. It processes the standardized Dart function preamble in order:

[blutter/src/CodeAnalyzer_arm64.cpp:777-833]()

1. **`processEnterFrameInstr`** — matches `STP FP, LR, [SP, #-n]!` + `MOV FP, SP`. Sets `fnInfo->useFramePointer = true`.
2. **`processAllocateStackInstr`** — matches `SUB SP, SP, #size`. Sets `fnInfo->stackSize`.
3. **`processPrologueParametersInstr`** (conditional on `HAS_INIT_ASYNC`) — parses fixed, optional positional, and optional named parameter loading sequences.
4. **`processCheckStackOverflowInstr`** — matches the `LDR TMP, [THR, #stack_limit_offset]` / `CMP SP, TMP` / `B.LS` sequence.

If `processEnterFrameInstr` returns null (leaf function), prologue handling exits early.

### Object Pool Instruction Resolution

`getObjectPoolInstruction()` is the most complex helper. It handles all ARM64 addressing modes for reading or writing the object pool register (`PP` / `x27`):

[blutter/src/CodeAnalyzer_arm64.cpp:326-437]()

| Encoding | Instructions Matched |
|---|---|
| 12-bit offset | `LDR Xd, [PP, #offset]` |
| Large offset (ADD+LDR) | `ADD Xtmp, PP, #hi<<12` + `LDR/LDP/STR Xd, [Xtmp, #lo]` |
| Very large offset (MOV+MOVK+LDR) | `MOV Xtmp, #lo` + `MOVK Xtmp, #hi, LSL#16` + `LDR Xd, [PP, Xtmp]` |
| Boolean shortcut | `ADD Xd, NULL_REG, #offset` (loads `true`/`false`) |

After determining the offset, `getPoolObject()` is called to resolve it to a typed `VarValue` by inspecting the live Dart VM object pool.

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:51-183](), [blutter/src/CodeAnalyzer_arm64.cpp:326-437]()

---

## State Tracking During Analysis

Two auxiliary classes exist only for the duration of prologue analysis:

**Diagram: State Tracking Class Relationships**

```mermaid
classDiagram
    class AnalyzedFnData {
        +InitState()
        +DestroyState()
        +State() AnalyzingState*
        +InitVars()
        +DestroyVars()
        +Vars() AnalyzingVars*
        +params FnParams
    }

    class AnalyzingState {
        +regs array~VarValue*~
        +local_vars vector~VarValue*~
        +callee_args vector~VarValue*~
        +SetRegister(reg, val)
        +GetValue(reg) VarValue*
        +MoveRegister(dst, src) VarValue*
        +SetLocal(offset, val)
        +GetLocal(offset) VarValue*
    }

    class AnalyzingVars {
        +ValParam(idx) VarValue*
        +ValArgsDesc() VarValue*
        +ValCurrNumNameParam() VarValue*
        +pending_ils vector
    }

    class FnParams {
        +numFixedParam uint8_t
        +isNamedParam bool
        +params vector~FnParamInfo~
        +add(FnParamInfo)
        +ToString() string
    }

    class FnParamInfo {
        +paramReg A64Register
        +valReg A64Register
        +localOffset int32_t
        +type DartType*
        +name string
        +val unique_ptr~VarValue~
    }

    AnalyzedFnData --> AnalyzingState
    AnalyzedFnData --> AnalyzingVars
    AnalyzedFnData --> FnParams
    FnParams --> FnParamInfo
```

- **`AnalyzingState`** — models the machine state during sequential instruction analysis. Tracks which `VarValue*` is held in each ARM64 register (`regs[A64::Register::kNumberOfRegisters]`) and each local stack slot (`local_vars`). `MoveRegister` clears the source register following Dart's conventions.
- **`AnalyzingVars`** — owns the canonical `VarValue` instances for parameters, the arguments descriptor, and the current named-parameter counter. Also holds `pending_ils` for IL that must be emitted after prologue processing completes.

Both are allocated by `fnInfo->InitState()` / `fnInfo->InitVars()` at the start of `processPrologueParametersInstr` and released immediately after.

Sources: [blutter/src/CodeAnalyzer.h:102-155](), [blutter/src/CodeAnalyzer_arm64.cpp:777-833]()

---

## Data Flow Summary

**Diagram: Per-Function Analysis Data Flow**

```mermaid
flowchart TD
    RAW["raw bytes\nDartFunction::MemAddress()"]
    DISASM["Disassembler::Disasm()\nreturns AsmInstructions (cs_insn[])"]
    CONV["CodeAnalyzer::convertAsm()\nreturns AsmTexts"]
    AFND["AnalyzedFnData\n(created, attached to DartFunction)"]
    FA["FunctionAnalyzer::asm2il()\n(ARM64-specific)"]
    PROL["handlePrologue()\nEnterFrame, AllocateStack,\nCheckStackOverflow ILs"]
    MATCH["matcherFns[] loop\nprocessCallInstr,\nprocessObjectPoolInstr, etc."]
    IL["il_insns vector\n(ILInstr subclasses)"]
    ANNOTATED["asmTexts\n(PoolOffset, Call, ThreadOffset\nannotations)"]

    RAW --> DISASM
    DISASM --> CONV
    CONV --> AFND
    DISASM --> FA
    AFND --> FA
    FA --> PROL
    PROL --> IL
    FA --> MATCH
    MATCH --> IL
    MATCH --> ANNOTATED
    IL --> AFND
    ANNOTATED --> AFND
```

Sources: [blutter/src/CodeAnalyzer.cpp:12-34](), [blutter/src/CodeAnalyzer.h:157-219](), [blutter/src/CodeAnalyzer_arm64.cpp:212-324]()

---

# Page: ARM64 Code Analysis

# ARM64 Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/CodeAnalyzer.h](blutter/src/CodeAnalyzer.h)
- [blutter/src/CodeAnalyzer_arm64.cpp](blutter/src/CodeAnalyzer_arm64.cpp)
- [blutter/src/Disassembler_arm64.h](blutter/src/Disassembler_arm64.h)
- [blutter/src/main.cpp](blutter/src/main.cpp)

</details>



This page covers the ARM64-specific analysis pipeline: how Blutter converts raw ARM64 machine bytes into a structured intermediate language (IL) representation that can be dumped as annotated assembly or used for Frida script generation. The scope is the `CodeAnalyzer` and `FunctionAnalyzer` classes and all supporting types in [blutter/src/CodeAnalyzer.h](), [blutter/src/CodeAnalyzer.cpp](), and [blutter/src/CodeAnalyzer_arm64.cpp]().

- For the IL instruction hierarchy produced by this pipeline, see [Intermediate Language](#3.2).
- For the disassembler types (`AsmInstruction`, `A64::Register`, Capstone wrappers) used as input, see [Disassembler](#3.3).
- For how `AnalyzedFnData` is consumed by the dumper, see [Assembly and Object Dump Output](#5.3).

---

## Analysis Pipeline Overview

**Diagram: End-to-end flow from function bytes to annotated IL**

```mermaid
flowchart TD
    DartFn["DartFunction\n(Address, Size, MemAddress)"]
    Disasm["Disassembler::Disasm()\ncs_insn[] array"]
    ConvertAsm["CodeAnalyzer::convertAsm()\nAsmTexts (register aliases)"]
    AnalyzedFnData["AnalyzedFnData\n(asmTexts + il_insns)"]
    FnAnalyzer["FunctionAnalyzer::asm2il()"]
    Prologue["handlePrologue()\nEnterFrame + AllocStack + CheckStackOverflow"]
    MatcherLoop["matcherFns[] dispatch loop"]
    ILInstr["ILInstr subclass instances\nadded to AnalyzedFnData::il_insns"]
    SetAnalyzed["DartFunction::SetAnalyzedData()"]

    DartFn -->|"raw bytes"| Disasm
    Disasm --> ConvertAsm
    ConvertAsm --> AnalyzedFnData
    Disasm -->|"cs_insn[]"| FnAnalyzer
    AnalyzedFnData --> FnAnalyzer
    FnAnalyzer --> Prologue
    Prologue --> MatcherLoop
    MatcherLoop -->|"match"| ILInstr
    ILInstr --> AnalyzedFnData
    AnalyzedFnData --> SetAnalyzed
```

Sources: [blutter/src/CodeAnalyzer.cpp:12-34](), [blutter/src/CodeAnalyzer_arm64.cpp:212-324]()

---

## `CodeAnalyzer::AnalyzeAll`

`AnalyzeAll` is the entry point called from `main.cpp`. It iterates every non-internal library's classes and functions, skips zero-size functions, and for each live `DartFunction`:

1. Calls `Disassembler::Disasm` to produce a `cs_insn[]` array.
2. Calls `convertAsm` to build the `AsmTexts` object (register-aliased text lines).
3. Attaches an `AnalyzedFnData` to the function via `SetAnalyzedData`.
4. Calls `asm2il` (the ARM64-specific implementation) to populate the IL.

[blutter/src/CodeAnalyzer.cpp:12-34]()

The `NO_CODE_ANALYSIS` compile-time gate wraps both `AnalyzeAll` and the entire ARM64 implementation file. When that flag is set, only stub-level metadata is available.

---

## Supporting Infrastructure

### `InsnMarker` — Rollback Semantics

`InsnMarker` is an RAII guard that saves the current position of an `AsmIterator` and automatically rewinds it on destruction if the match was not committed.

| Method | Behaviour |
|---|---|
| Constructor | Saves `insn.Current()` into `mark` |
| Destructor | If `mark != nullptr`, calls `insn.SetCurrent(mark)` to rewind |
| `Take()` | Returns the saved address and sets `mark = nullptr` (commit — no rewind) |
| `Insn()` | Returns the saved `cs_insn*` without committing |

Every pattern-matching method begins by creating an `InsnMarker`. If any `INSN_ASSERT` fires, the exception unwinds the stack, the destructor rewinds the iterator, and the caller tries the next matcher.

[blutter/src/CodeAnalyzer_arm64.cpp:11-33]()

### `InsnException` — Pattern Failure Signal

`InsnException` is thrown by the `INSN_ASSERT` macro when a condition expected by a pattern does not hold.

```
INSN_ASSERT(cond)  →  if (!(cond)) throw InsnException(#cond, insn)
```

It captures: the stringified condition, a pointer to the current `cs_insn`, and the `std::source_location` for diagnostic output. `FunctionAnalyzer::printInsnException` prints the surrounding 4 instructions to `stderr`.

[blutter/src/CodeAnalyzer_arm64.cpp:35-49]()

### `AsmText` and `AsmTexts`

`AsmText` is a fixed-size struct (stored in a `std::vector`) representing one disassembled instruction line. The `dataType` discriminator selects which union member is valid:

| `DataType` | Union field | Usage |
|---|---|---|
| `None` | — | Plain instruction |
| `ThreadOffset` | `threadOffset` | Annotated thread-register load/store |
| `PoolOffset` | `poolOffset` | Annotated object pool access |
| `Boolean` | `boolVal` | `true`/`false` literal from NULL_REG |
| `Call` | `callAddress` | Call target address |

`AsmTexts` wraps the vector and provides `AtAddr(uint64_t)` for O(1) index estimation (exploiting the fixed 4-byte ARM64 instruction width) and `AtIndex(uint64_t)` for linear correction.

[blutter/src/CodeAnalyzer.h:10-60]()

### `AnalyzedFnData`

`AnalyzedFnData` is the per-function container that accumulates all analysis results.

| Field | Type | Purpose |
|---|---|---|
| `asmTexts` | `AsmTexts` | Annotated text lines |
| `il_insns` | `vector<unique_ptr<ILInstr>>` | Emitted IL instructions |
| `stackSize` | `uint32_t` | Stack frame size in bytes |
| `useFramePointer` | `bool` | Whether FP was set up |
| `firstCheckStackOverflowAddr` | `uint64_t` | Address of first overflow check |
| `params` | `FnParams` | Detected parameter info |
| `returnType` | `DartType*` | Inferred return type |
| `closureContextReg` | `A64::Register` | Closure context register |
| `typeArgumentReg` | `A64::Register` | Type argument register |

State is managed through the scoped helpers `InitState`/`DestroyState` (`AnalyzingState`) and `InitVars`/`DestroyVars` (`AnalyzingVars`), which are only alive during prologue analysis.

[blutter/src/CodeAnalyzer.h:157-203]()

---

## `FunctionAnalyzer`

`FunctionAnalyzer` owns one function's analysis pass. It is constructed per-function inside `asm2il` with the `AnalyzedFnData`, `DartFunction`, `AsmInstructions`, and `DartApp` references.

**Diagram: FunctionAnalyzer class structure and key methods**

```mermaid
classDiagram
    class FunctionAnalyzer {
        +asm2il()
        +handlePrologue(insn, endPrologueAddr)
        +processEnterFrameInstr(insn) EnterFrameInstr
        +processAllocateStackInstr(insn) AllocateStackInstr
        +processCheckStackOverflowInstr(insn) CheckStackOverflowInstr
        +processCallInstr(insn) CallInstr
        +processGdtCallInstr(insn) GdtCallInstr
        +processObjectPoolInstr(insn) ILInstr
        +processLoadStore(insn) ILInstr
        +processReturnInstr(insn) ReturnInstr
        +processCallLeafRuntime(insn) CallLeafRuntimeInstr
        +processClosureCallInstr(insn) ClosureCallInstr
        +processMoveRegInstr(insn) MoveRegInstr
        +processDecompressPointerInstr(insn) DecompressPointerInstr
        +processWriteBarrierInstr(insn) WriteBarrierInstr
        +processTryAllocateObject(insn) AllocateObjectInstr
        +processBoxInt64Instr(insn) BoxInt64Instr
        +processLoadClassIdInstr(insn) LoadClassIdInstr
        +processBranchIfSmiInstr(insn) BranchIfSmiInstr
        +getObjectPoolInstruction(insn) ObjectPoolInstr
        -fnInfo AnalyzedFnData*
        -dartFn DartFunction*
        -app DartApp
    }
    class InsnMarker {
        +Take() int64_t
        +Insn() cs_insn*
        -mark cs_insn*
    }
    class InsnException {
        +cond string
        +insn cs_insn*
        +location source_location
    }
    FunctionAnalyzer ..> InsnMarker : "uses"
    FunctionAnalyzer ..> InsnException : "throws/catches"
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:212-295]()

### `asm2il` — Top-Level Function Analysis

`asm2il` is the ARM64-specific entry point called by `CodeAnalyzer::AnalyzeAll`. Its structure:

1. Constructs an `AsmIterator` over the instruction array.
2. Calls `handlePrologue` to consume the function's preamble.
3. Enters the main dispatch loop: while not at end of function, tries each function pointer in `matcherFns[]`.
4. If no matcher succeeds (all return `nullptr`), the instruction is skipped.

### The `matcherFns` Dispatch Table

`matcherFns` is a static array of `FunctionAnalyzer` member function pointers. The dispatch loop calls each in order and stops at the first match (non-null return).

**Diagram: matcherFns[] dispatch order**

```mermaid
flowchart TD
    Loop["asm2il dispatch loop\ncurrent instruction"]
    M1["processEnterFrameInstr"]
    M2["processLeaveFrameInstr"]
    M3["processAllocateStackInstr"]
    M4["processCheckStackOverflowInstr"]
    M5["processCallLeafRuntime"]
    M6["processObjectPoolInstr"]
    M7["processLoadValueNoObjectPoolInstr"]
    M8["processDecompressPointerInstr"]
    M9["processClosureCallInstr"]
    M10["processSaveRegisterInstr"]
    M11["processLoadSavedRegisterInstr"]
    M12["processInitAsyncInstr"]
    M13["processCallInstr"]
    M14["processGdtCallInstr"]
    M15["processReturnInstr"]
    M16["processInstanceofNoTypeArgumentInstr"]
    M17["processBranchIfSmiInstr"]
    M18["processLoadClassIdInstr"]
    M19["processBoxInt64Instr"]
    M20["processLoadInt32FromBoxOrSmiInstr"]
    M21["processLoadTaggedClassIdMayBeSmiInstr"]
    M22["processLoadFieldTableInstr"]
    M23["processTryAllocateObject"]
    M24["processWriteBarrierInstr"]
    M25["processLoadStore"]
    Emit["AddIL(result)\nadvance insn"]
    Skip["advance insn\n(unrecognized)"]

    Loop --> M1
    M1 -->|"nullptr"| M2
    M2 -->|"nullptr"| M3
    M3 -->|"nullptr"| M4
    M4 -->|"..."| M5
    M5 -->|"..."| M6
    M6 -->|"..."| M25
    M25 -->|"nullptr"| Skip
    M1 -->|"match"| Emit
    M6 -->|"match"| Emit
    M25 -->|"match"| Emit
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:297-324]()

---

## Prologue Handling

`handlePrologue` processes the mandatory preamble of a Dart AOT function in a fixed sequence:

```
handlePrologue
  ├── processEnterFrameInstr   (required; if absent → assumed leaf fn, early return)
  ├── processAllocateStackInstr (required for locals; if absent → no local vars)
  ├── [processPrologueParametersInstr] (conditional on HAS_INIT_ASYNC)
  └── processCheckStackOverflowInstr  (always follows stack allocation)
```

### `processEnterFrameInstr`

Matches the canonical Dart frame setup:

```
STP  FP, LR, [SP, #-16]!   ; push FP and LR (writeback)
MOV  FP, SP                 ; set frame pointer
```

Sets `fnInfo->useFramePointer = true` on success. Returns `nullptr` for leaf functions that omit the frame.

[blutter/src/CodeAnalyzer_arm64.cpp:460-476]()

### `processAllocateStackInstr`

Matches:

```
SUB  SP, SP, #<size>
```

Records `stackSize` into `fnInfo` and emits an `AllocateStackInstr` with the immediate value.

[blutter/src/CodeAnalyzer_arm64.cpp:497-507]()

### `processCheckStackOverflowInstr`

Matches the sequence:

```
LDR  TMP, [THR, #stack_limit_offset]
CMP  SP, TMP
B.HI / B.LS  <overflow_target>
[B  <real_target>]           ; optional extra branch
```

Handles two branch-condition variants (`HI` with an intermediate unconditional branch, `LS` direct). Verifies the overflow slow-path target falls within the current function's bounds. Records `firstCheckStackOverflowAddr`.

[blutter/src/CodeAnalyzer_arm64.cpp:509-550]()

---

## Key Pattern Matchers

### `processObjectPoolInstr` and `getObjectPoolInstruction`

Object pool accesses in Dart ARM64 AOT use the PP register (`X27`). `getObjectPoolInstruction` handles three encoding sizes:

| Encoding | Instructions | Offset range |
|---|---|---|
| Small (< 12 bits) | `LDR Xd, [PP, #off]` | Direct displacement |
| Medium (12–24 bits) | `ADD Xt, PP, #hi LSL#12` + `LDR Xd, [Xt, #lo]` | Two-part |
| Large (≥ 20 bits) | `MOV Xt, #lo` + `MOVK Xt, #hi LSL#16` + `LDR Xd, [PP, Xt]` | Three-part |

A special case handles loading `true`/`false` via the NULL_REG (`X22`):

```
ADD  Xd, NULL_REG, #<kTrueOffsetFromNull or kFalseOffsetFromNull>
```

After resolving the offset, `getPoolObject` inspects the `dart::ObjectPool` entry to produce the correct `VarValue` subtype (`VarString`, `VarInteger`, `VarDouble`, `VarBoolean`, `VarType`, `VarNull`, `VarInstance`, etc.).

[blutter/src/CodeAnalyzer_arm64.cpp:326-437](), [blutter/src/CodeAnalyzer_arm64.cpp:51-183]()

### `processCallInstr`

Recognizes Dart call sites. A typical call sequence loads a stub or function code from the object pool and branches via `BLR`:

1. Pool load → target address in a register.
2. Optional `BLR <reg>` or `BL <imm>`.
3. Resolves the callee from `app.GetFunction(address)`.

Emits a `CallInstr` with the resolved `DartFnBase`.

### `processGdtCallInstr`

Handles Global Dispatch Table (GDT) calls used in AOT mode for interface dispatch. The pattern loads from the DISPATCH_TABLE_REG (`X21`) with a scaled offset and branches via `BLR`.

[blutter/src/CodeAnalyzer_arm64.cpp:297-314]()

### `processReturnInstr`

Matches a `RET` instruction (ARM64 return). Stores the position as `last_ret` in `fnInfo`. Emits a `ReturnInstr`.

### `processLoadStore` (generic)

The catch-all for memory accesses not matched by more specific patterns. Uses `IsDartArrayLoad`/`IsDartArrayStore` from `AsmInstruction` to detect element-access patterns. Considers both regular (`LDR`/`STR`) and unscaled (`LDUR`/`STUR`) variants.

---

## `convertAsm` — Register Alias Substitution

`convertAsm` is a `static` method on `CodeAnalyzer`. It converts the raw `AsmInstructions` (Capstone text) into an `AsmTexts` vector, replacing numeric register names with human-readable Dart aliases in the text representation.

**Diagram: CSREG_DART_* constants and their ARM64/Dart register mappings**

```mermaid
flowchart LR
    subgraph "AArch64 Encoding"
        X15["X15"]
        X16["X16"]
        X17["X17"]
        X21["X21"]
        X22["X22"]
        X26["X26"]
        X27["X27"]
        X28["X28"]
        X29["X29"]
    end
    subgraph "CSREG_DART_* Constants"
        SP["CSREG_DART_SP\n(dart::SPREG)"]
        TMP["CSREG_DART_TMP\n(dart::TMP)"]
        TMP2["CSREG_DART_TMP2\n(dart::TMP2)"]
        DT["CSREG_DART_DISPATCH_TABLE\n(dart::DISPATCH_TABLE_REG)"]
        NUL["CSREG_DART_NULL\n(dart::NULL_REG)"]
        THR["CSREG_DART_THR\n(dart::THR)"]
        PP["CSREG_DART_PP\n(dart::PP)"]
        HEAP["CSREG_DART_HEAP\n(dart::HEAP_BITS)"]
        FP["CSREG_DART_FP\n(dart::FPREG)"]
    end
    X15 --> SP
    X16 --> TMP
    X17 --> TMP2
    X21 --> DT
    X22 --> NUL
    X26 --> THR
    X27 --> PP
    X28 --> HEAP
    X29 --> FP
```

Sources: [blutter/src/Disassembler_arm64.h:73-93]()

The substituted aliases appear in `AsmText::text` fields and are what the dumper writes into the `asm/` output files. Thread-register loads (reads from `THR + offset`) additionally annotate the `AsmText` with `ThreadOffset` data so the dumper can append the symbolic offset name (e.g., `Thread::stack_limit_offset`).

---

## Compressed Pointer Handling

When `DART_COMPRESSED_POINTERS` is defined, heap pointers are stored as 32-bit compressed values and must be sign-extended against `HEAP_BITS` (`X28`). Two helpers manage this:

- `handleDecompressPointer(insn, reg)` — asserts and consumes a mandatory `ADD Xr, Xr, HEAP_BITS LSL#32`.
- `handleExtraDecompressPointer(insn, reg)` — optionally consumes the same pattern (no assertion if absent).

These are called inline by load-related matchers after reading a compressed pointer field.

[blutter/src/CodeAnalyzer_arm64.cpp:185-197]()

---

## `ILResult` and `ObjectPoolInstr` Helper Structs

Two lightweight structs communicate match results between helper methods:

| Struct | Fields | Purpose |
|---|---|---|
| `ILResult` | `lastIns`, `il` (`unique_ptr<ILInstr>`) | Returns a matched IL plus the last consumed instruction |
| `ObjectPoolInstr` | `dstReg` (`A64::Register`), `item` (`VarItem`), `isWrite` | Returns a fully resolved pool access (read or write) |

`ILResult::NextAddress()` computes the address after the last consumed instruction, used to advance `AsmIterator` correctly after a sub-match. `ObjectPoolInstr::IsSet()` checks whether a pool instruction was actually matched (non-empty `dstReg`).

[blutter/src/CodeAnalyzer_arm64.cpp:199-210]()

---

## Error Reporting

When a pattern fails during an `asm2il` pass, `printInsnException` writes a diagnostic block to `stderr`:

- The source file line and function name (via `std::source_location`).
- The stringified failing condition.
- Up to 4 preceding instructions plus the current instruction (marked with `*`) and the next instruction.

This is used to debug unrecognized or malformed instruction sequences without crashing the entire analysis run — the exception is caught, the iterator rewinds via `InsnMarker`, and the next matcher is tried.

[blutter/src/CodeAnalyzer_arm64.cpp:439-458]()

---

# Page: Intermediate Language

# Intermediate Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartThreadInfo.h](blutter/src/DartThreadInfo.h)
- [blutter/src/Disassembler_arm64.cpp](blutter/src/Disassembler_arm64.cpp)
- [blutter/src/VarValue.cpp](blutter/src/VarValue.cpp)
- [blutter/src/VarValue.h](blutter/src/VarValue.h)
- [blutter/src/il.cpp](blutter/src/il.cpp)
- [blutter/src/il.h](blutter/src/il.h)

</details>



## Purpose and Scope

The Intermediate Language (IL) system in Blutter serves as an abstraction layer between ARM64 assembly code and higher-level code representations. It transforms low-level machine instructions into semantically meaningful operations that closely resemble Dart runtime behavior. This representation makes it easier to analyze and understand the behavior of Flutter applications without dealing with the complexities of raw assembly code.

This page documents the structure and components of the Intermediate Language system. For information about how the IL is generated from assembly code, see [ARM64 Code Analysis](#3.1).

Sources: [blutter/src/il.h:9-633]()

## IL Architecture Overview

The Intermediate Language in Blutter is implemented as a class hierarchy where each instruction type inherits from a base `ILInstr` class. Each instruction represents a specific operation in the Dart runtime, such as function calls, field access, or memory operations.

```mermaid
classDiagram
    class "ILInstr" {
        +ILKind kind
        +AddrRange addrRange
        +Kind() ILKind
        +Start() uint64_t
        +End() uint64_t
        +Range() AddrRange
        +ToString() string
    }
    
    "ILInstr" <|-- "ControlFlowInstr"
    "ILInstr" <|-- "MemoryAccessInstr"
    "ILInstr" <|-- "TypeOperationInstr"
    "ILInstr" <|-- "StackOperationInstr"
    
    "ControlFlowInstr" <|-- "CallInstr"
    "ControlFlowInstr" <|-- "ReturnInstr"
    "ControlFlowInstr" <|-- "ClosureCallInstr"
    "ControlFlowInstr" <|-- "GdtCallInstr"
    "ControlFlowInstr" <|-- "BranchIfSmiInstr"
    
    "MemoryAccessInstr" <|-- "LoadFieldInstr"
    "MemoryAccessInstr" <|-- "StoreFieldInstr"
    "MemoryAccessInstr" <|-- "LoadArrayElementInstr"
    "MemoryAccessInstr" <|-- "StoreArrayElementInstr"
    "MemoryAccessInstr" <|-- "LoadStaticFieldInstr"
    "MemoryAccessInstr" <|-- "StoreStaticFieldInstr"
    
    "TypeOperationInstr" <|-- "LoadClassIdInstr"
    "TypeOperationInstr" <|-- "TestTypeInstr"
    "TypeOperationInstr" <|-- "BoxInt64Instr"
    "TypeOperationInstr" <|-- "AllocateObjectInstr"
    
    "StackOperationInstr" <|-- "EnterFrameInstr"
    "StackOperationInstr" <|-- "LeaveFrameInstr"
    "StackOperationInstr" <|-- "AllocateStackInstr"
    "StackOperationInstr" <|-- "CheckStackOverflowInstr"
    
    note for "ILInstr" "Base class for all IL instructions"
```

**Note**: The diagram shows a logical grouping of instruction types. In the actual implementation, all instruction classes directly inherit from `ILInstr`.

Sources: [blutter/src/il.h:9-63]()

## IL in the Analysis Pipeline

The Intermediate Language serves as a bridge between low-level assembly code and higher-level analysis components in Blutter.

```mermaid
flowchart TD
    subgraph "Input"
        libapp["libapp.so (ARM64 code)"]
    end
    
    subgraph "Analysis Pipeline"
        disasm["Disassembler_arm64"] --> pattern["Pattern Recognition"]
        pattern --> il_gen["IL Generation"]
        il_gen --> analysis["Higher-level Analysis"]
    end
    
    subgraph "Output"
        analysis --> symbols["Assembly with Symbols"]
        analysis --> frida["Frida Scripts"]
        analysis --> ida["IDA Scripts"]
    end
    
    libapp --> disasm
```

Sources: [blutter/src/il.h:9-633]()

## IL Instruction Categories

The IL instructions in Blutter can be categorized into several functional groups, each representing different aspects of Dart program execution:

| Category | Description | Example Instructions |
|----------|-------------|---------------------|
| Control Flow | Instructions that manage program execution flow | `CallInstr`, `ReturnInstr`, `BranchIfSmiInstr` |
| Memory Access | Instructions that read or write to memory | `LoadFieldInstr`, `StoreFieldInstr`, `LoadArrayElementInstr` |
| Type Operations | Instructions that deal with Dart types | `LoadClassIdInstr`, `TestTypeInstr`, `BoxInt64Instr` |
| Stack Operations | Instructions that manage the execution stack | `EnterFrameInstr`, `LeaveFrameInstr`, `AllocateStackInstr` |
| Runtime Interactions | Instructions that interact with the Dart runtime | `CallLeafRuntimeInstr`, `WriteBarrierInstr` |

Sources: [blutter/src/il.h:11-43]()

## Core IL Instruction Structure

Every IL instruction in Blutter inherits from the base `ILInstr` class, which provides common functionality:

```mermaid
classDiagram
    class "ILInstr" {
        +enum ILKind
        -AddrRange addrRange
        -ILKind kind
        +Kind() ILKind
        +Start() uint64_t
        +End() uint64_t
        +Range() AddrRange
        +virtual ToString() string
    }
    
    note for "ILInstr" "Base class with location and type information"
```

Key components of the `ILInstr` class:

- **ILKind enum**: Identifies the specific type of instruction (43 distinct types)
- **addrRange**: Stores the address range in the original binary where this instruction was found
- **ToString()**: Virtual method to provide a human-readable representation of the instruction

Sources: [blutter/src/il.h:9-63]()

## Common IL Instruction Types

### Control Flow Instructions

Control flow instructions manage the execution flow of Dart programs:

```mermaid
classDiagram
    "ILInstr" <|-- "CallInstr"
    "ILInstr" <|-- "ReturnInstr"
    "ILInstr" <|-- "ClosureCallInstr"
    "ILInstr" <|-- "GdtCallInstr"
    "ILInstr" <|-- "BranchIfSmiInstr"
    
    class "CallInstr" {
        +DartFnBase* fnBase
        +uint64_t addr
        +ToString() string
        +GetFunction() DartFnBase*
        +GetCallAddress() uint64_t
    }
    
    class "ReturnInstr" {
        +ToString() string
    }
    
    class "ClosureCallInstr" {
        +int32_t numArg
        +int32_t numTypeArg
        +ToString() string
    }
    
    class "GdtCallInstr" {
        +int64_t offset
        +ToString() string
    }
    
    class "BranchIfSmiInstr" {
        +A64::Register objReg
        +int64_t branchAddr
        +ToString() string
    }
```

Sources: [blutter/src/il.h:290-354]()

### Memory Access Instructions

Memory access instructions handle reading and writing to fields, arrays, and static storage:

```mermaid
classDiagram
    "ILInstr" <|-- "LoadFieldInstr"
    "ILInstr" <|-- "StoreFieldInstr"
    "ILInstr" <|-- "LoadArrayElementInstr"
    "ILInstr" <|-- "StoreArrayElementInstr"
    "ILInstr" <|-- "LoadStaticFieldInstr"
    "ILInstr" <|-- "StoreStaticFieldInstr"
    
    class "LoadFieldInstr" {
        +A64::Register dstReg
        +A64::Register objReg
        +uint32_t offset
        +ToString() string
    }
    
    class "StoreFieldInstr" {
        +A64::Register valReg
        +A64::Register objReg
        +uint32_t offset
        +ToString() string
    }
    
    class "LoadArrayElementInstr" {
        +A64::Register dstReg
        +A64::Register arrReg
        +VarStorage idx
        +ArrayOp arrayOp
        +ToString() string
    }
    
    class "StoreArrayElementInstr" {
        +A64::Register valReg
        +A64::Register arrReg
        +VarStorage idx
        +ArrayOp arrayOp
        +ToString() string
    }
```

The `ArrayOp` structure provides additional information about array operations, including:
- Array element size (1, 2, 4, or 8 bytes)
- Array type (List, TypedUnknown, TypedSigned, TypedUnsigned, Unknown)
- Operation type (load or store)

Sources: [blutter/src/il.h:438-508](), [blutter/src/il.h:510-600]()

### Type Operation Instructions

Type operation instructions manage Dart's dynamic type system:

```mermaid
classDiagram
    "ILInstr" <|-- "LoadClassIdInstr"
    "ILInstr" <|-- "TestTypeInstr"
    "ILInstr" <|-- "BoxInt64Instr"
    "ILInstr" <|-- "AllocateObjectInstr"
    
    class "LoadClassIdInstr" {
        +A64::Register objReg
        +A64::Register cidReg
        +ToString() string
    }
    
    class "TestTypeInstr" {
        +A64::Register srcReg
        +string typeName
        +ToString() string
    }
    
    class "BoxInt64Instr" {
        +A64::Register objReg
        +A64::Register srcReg
        +ToString() string
    }
    
    class "AllocateObjectInstr" {
        +A64::Register dstReg
        +DartClass& dartCls
        +ToString() string
    }
```

Sources: [blutter/src/il.h:356-436](), [blutter/src/il.h:618-633]()

### Stack Operation Instructions

Stack operation instructions manage function frames and stack memory:

```mermaid
classDiagram
    "ILInstr" <|-- "EnterFrameInstr"
    "ILInstr" <|-- "LeaveFrameInstr"
    "ILInstr" <|-- "AllocateStackInstr"
    "ILInstr" <|-- "CheckStackOverflowInstr"
    
    class "EnterFrameInstr" {
        +ToString() string
    }
    
    class "LeaveFrameInstr" {
        +ToString() string
    }
    
    class "AllocateStackInstr" {
        +uint32_t allocSize
        +ToString() string
        +AllocSize() uint32_t
    }
    
    class "CheckStackOverflowInstr" {
        +uint64_t overflowBranch
        +ToString() string
    }
```

Sources: [blutter/src/il.h:80-135]()

## IL Integration with Other Components

The Intermediate Language system in Blutter is tightly integrated with other components:

```mermaid
flowchart TD
    subgraph "CodeAnalyzer"
        disasm["Disassembler_arm64"] --> pattern["Pattern Matching"]
        pattern --> il_gen["IL Generator"]
    end
    
    subgraph "Dart Runtime Information"
        dart_type["DartTypeDb"] --> il_gen
        dart_thread["DartThreadInfo"] --> il_gen
        object_pool["Object Pool"] --> il_gen
    end
    
    subgraph "Output Generation"
        il_gen --> dump["DartDumper"]
        dump --> frida["FridaWriter"]
        dump --> ida["IDA Integration"]
        dump --> asm["Assembly with Symbols"]
    end
```

The integration with `DartThreadInfo` is especially important for runtime call instructions, where the thread offset is mapped to specific Dart runtime functions:

```cpp
std::string CallLeafRuntimeInstr::ToString()
{
    const auto& name = GetThreadOffsetName(thrOffset);
    const auto info = GetThreadLeafFunction(thrOffset);
    return std::format("CallRuntime_{}({}) -> {}", name, info->params, info->returnType);
}
```

Sources: [blutter/src/il.cpp:11-16](), [blutter/src/DartThreadInfo.h:3-13]()

## Usage Example

To illustrate how IL instructions represent Dart code, here is a simplified example:

Dart code:
```dart
int addAndStore(List<int> numbers, int index, int value) {
  int result = numbers[index] + value;
  numbers[index] = result;
  return result;
}
```

Corresponding IL sequence:
```
EnterFrame
AllocStack(0x10)
CheckStackOverflow
LoadArrayElement: r0 = r0[r1]  ; List_4
r2 = r0 + r2
StoreArrayElement: r0[r1] = r2  ; List_4
ret
```

This example shows how the IL provides a more readable representation of the operations than the equivalent ARM64 assembly while still retaining important details about memory access patterns and types.

Sources: [blutter/src/il.h:80-103](), [blutter/src/il.h:474-508](), [blutter/src/il.h:329-339]()

## Summary

The Intermediate Language system in Blutter provides a crucial abstraction layer between ARM64 assembly code and higher-level analysis. It represents Dart runtime operations in a form that preserves important semantic information while abstracting away the low-level details of assembly instructions.

Key features of the IL system include:
- A comprehensive class hierarchy for different types of instructions
- Rich metadata about operations including type information
- Integration with Dart runtime knowledge
- Human-readable string representations for debugging and analysis

This abstraction enables Blutter to perform sophisticated analysis on Flutter applications and generate useful outputs for reverse engineering tools like IDA Pro and Frida.

---

# Page: Disassembler

# Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/Disassembler_arm64.cpp](blutter/src/Disassembler_arm64.cpp)
- [blutter/src/Disassembler_arm64.h](blutter/src/Disassembler_arm64.h)
- [blutter/src/VarValue.cpp](blutter/src/VarValue.cpp)

</details>



This page documents the ARM64 disassembly layer used during Blutter's code analysis phase. It covers the `Disassembler` class, register representation and conversion utilities, the `AsmInstruction` wrapper over raw Capstone instructions, and the `AsmIterator` navigation helper.

The disassembler is consumed by `FunctionAnalyzer` and `CodeAnalyzer` during pattern-matching analysis — for details on how patterns are matched against disassembled output, see [ARM64 Code Analysis](#3.1). For the IL instructions that result from that analysis, see [Intermediate Language](#3.2).

---

## Role in the Pipeline

The disassembler sits between raw function bytes and the IL-building logic. `CodeAnalyzer` invokes Capstone, then wraps the resulting `cs_insn` array in `AsmInstruction` and `AsmIterator` objects that pattern-matching code consumes.

**Diagram: Disassembler position in the analysis pipeline**

```mermaid
flowchart LR
    FB["raw function bytes\n(DartFunction payload)"]
    CAP["Capstone\ncs_open / cs_disasm\n(CS_ARCH_ARM64)"]
    DA["Disassembler\n(cshandle wrapper)"]
    AI["AsmInstruction[]\n(cs_insn* wrapper)"]
    ITER["AsmIterator\n(sequence navigation)"]
    FA["FunctionAnalyzer\n(pattern matching)"]
    IL["IL Instructions\n(ILInstr hierarchy)"]

    FB --> DA
    DA --> CAP
    CAP --> AI
    AI --> ITER
    ITER --> FA
    FA --> IL
```

Sources: [blutter/src/Disassembler_arm64.cpp:26-33](), [blutter/src/Disassembler_arm64.h:334-428]()

---

## `Disassembler` Class

Defined in `blutter/src/Disassembler_arm64.cpp`, the `Disassembler` constructor opens a Capstone handle for `CS_ARCH_ARM64` / `CS_MODE_LITTLE_ENDIAN`. The `hasDetail` parameter controls whether `CS_OPT_DETAIL` is enabled — detail mode is required for all operand-level access.

A separate singleton Capstone handle (`g_cshandle`) is used by the free function `GetCsRegisterName` for register-name lookups outside of a full disassembly session.

Sources: [blutter/src/Disassembler_arm64.cpp:17-33]()

---

## Register Representation

Three distinct register namespaces appear in Blutter's analysis:

| Namespace | Type | Origin |
|---|---|---|
| Dart VM registers | `dart::Register` | Dart VM headers (e.g., `dart::THR`, `dart::PP`) |
| Capstone registers | `arm64_reg` | Capstone enum (e.g., `ARM64_REG_X26`) |
| Unified registers | `A64::Register` | Blutter's own type merging GPR + SIMD |

### `A64::Register`

Declared in `blutter/src/Disassembler_arm64.h`, `A64::Register` is a value-type class (`alignas(int32_t)`) with a single `Value` enum that covers:

- **R0–R30**: general-purpose registers (matching Dart's R0–R30)
- **V0–V31**: floating-point / vector registers (mapped from ARM64 `Q`, `D`, `S`, `H`, `B` variants)
- **Special entries**: `CSP` (64), `ZR` (65), `NZCV` (66)
- **Aliases**: `TMP` = R16, `TMP2` = R17, `FP` = R29, `LR` = R30

The class has three constructors for cross-namespace construction: from `dart::Register`, from `arm64_reg` (Capstone), and from its own `Value` enum. Comparison operators and `IsSet()` / `IsDecimal()` predicates are provided.

`Register::RegisterNames[]` in `blutter/src/Disassembler_arm64.cpp` maps each enum value to a human-readable Dart-aware alias (e.g., R26 → `"rTHR"`, R27 → `"rPP"`, R22 → `"rNULL"`).

Sources: [blutter/src/Disassembler_arm64.h:106-312](), [blutter/src/Disassembler_arm64.cpp:5-14]()

### Conversion Functions

Three `constexpr` free functions handle bidirectional conversion:

**Diagram: Register namespace conversions**

```mermaid
flowchart LR
    DR["dart::Register\n(e.g. dart::THR = R26)"]
    CS["arm64_reg\n(e.g. ARM64_REG_X26)"]
    A64R["A64::Register\n(e.g. R26 / rTHR)"]

    DR -- "ToCapstoneReg(dart::Register)" --> CS
    CS -- "ToDartReg(arm64_reg)" --> DR
    CS -- "A64::Register(arm64_reg)" --> A64R
    DR -- "A64::Register(dart::Register)" --> A64R
    A64R -- "ToCapstoneReg(A64::Register)" --> CS
```

- `ToCapstoneReg(dart::Register r)` → `arm64_reg`: maps `dart::Register::Rn` to `ARM64_REG_Xn`. Returns `ARM64_REG_INVALID` for unknown inputs.
- `ToCapstoneReg(arm64_reg r)` → `arm64_reg`: normalizes `Wn`/`Xn` pairs to canonical `Xn`. Handles `XZR`/`WZR` → `ARM64_REG_XZR` and `SP` → `ARM64_REG_SP`.
- `ToCapstoneReg(A64::Register r)` → `arm64_reg`: same normalization from the unified type.
- `ToDartReg(arm64_reg r)` → `dart::Register`: maps `ARM64_REG_Xn`/`ARM64_REG_Wn` pairs to `dart::Register::Rn`. `XZR`/`WZR` → `dart::Register::ZR`, `SP` → `dart::Register::CSP`.

Sources: [blutter/src/Disassembler_arm64.h:4-71](), [blutter/src/Disassembler_arm64.h:314-331]()

### `CSREG_DART_*` Constants

A set of `constexpr arm64_reg` constants derived from Dart VM register assignments, computed at compile time using `ToCapstoneReg`:

| Constant | Dart VM symbol | Capstone value |
|---|---|---|
| `CSREG_ARGS_DESC` | `dart::ARGS_DESC_REG` | `ARM64_REG_X4` |
| `CSREG_DART_SP` | `dart::SPREG` | `ARM64_REG_X15` |
| `CSREG_DART_FP` | `dart::FPREG` | `ARM64_REG_X29` |
| `CSREG_DART_LR` | `dart::Register::R30` | `ARM64_REG_X30` |
| `CSREG_DART_DISPATCH_TABLE` | `dart::DISPATCH_TABLE_REG` | `ARM64_REG_X21` |
| `CSREG_DART_NULL` | `dart::NULL_REG` | `ARM64_REG_X22` |
| `CSREG_DART_THR` | `dart::THR` | `ARM64_REG_X26` |
| `CSREG_DART_PP` | `dart::PP` | `ARM64_REG_X27` |
| `CSREG_DART_HEAP` | `dart::HEAP_BITS` | `ARM64_REG_X28` (compressed ptrs only) |
| `CSREG_DART_TMP` | `dart::TMP` | `ARM64_REG_X16` |
| `CSREG_DART_TMP2` | `dart::TMP2` | `ARM64_REG_X17` |
| `CSREG_DART_WB_OBJECT` | `dart::kWriteBarrierObjectReg` | — |
| `CSREG_DART_WB_VALUE` | `dart::kWriteBarrierValueReg` | — |
| `CSREG_DART_WB_SLOT` | `dart::kWriteBarrierSlotReg` | — |

`CSREG_DART_HEAP` is conditionally defined only when `DART_COMPRESSED_POINTERS` is set.

These constants are used throughout `FunctionAnalyzer` to identify specific registers in instruction operands without converting on every comparison.

Sources: [blutter/src/Disassembler_arm64.h:73-93]()

---

## `AsmInstruction`

`AsmInstruction` is a lightweight wrapper (stores a single `cs_insn*`) over a Capstone instruction, providing a typed API used during pattern matching.

**Diagram: `AsmInstruction` structure and key methods**

```mermaid
classDiagram
    class AsmInstruction {
        -cs_insn* insn
        +Operands ops
        +address() uint64_t
        +size() uint16_t
        +NextAddress() uint64_t
        +id() unsigned int
        +cc() arm64_cc
        +writeback() bool
        +op_count() uint8_t
        +mnemonic() const char*
        +op_str() const char*
        +IsMovz() bool
        +IsBranch(arm64_cc) bool
        +IsDartArrayLoad() bool
        +IsDartArrayStore() bool
        +GetLoadSize() int
        +GetStoreSize() int
        +Next() AsmInstruction
        +Prev() AsmInstruction
        +MoveTo(uint64_t) AsmInstruction
    }
    class Operands {
        -cs_arm64_op* operands
        +operator[](size_t) cs_arm64_op
    }
    AsmInstruction --> Operands
```

Notable behaviors:

- **Constructor**: if the `cs_insn*` points to an `ARM64_INS_NOP`, it automatically advances by one — NOPs are skipped transparently.
- **`operator++` / `operator--`**: moves the internal pointer, skipping any encountered `NOP`.
- **`IsMovz()`**: handles the fact that libcapstone 5 emits `MOV` (with immediate operand) instead of `MOVZ`; checks both instruction IDs.
- **`IsDartArrayLoad()`**: returns `true` for `LDUR` and `LDRB` only when writeback is absent — these are the unscaled-offset forms used in Dart array access.
- **`IsDartArrayStore()`**: analogous, for `STUR` and `STRB`.
- **`GetLoadSize()` / `GetStoreSize()`**: return byte width — 1 for byte forms (`LDRB`/`STRB`/`LDURB`/`STURB`), otherwise derived from the destination register width via `GetCsRegSize`.
- **`IsBranch(arm64_cc)`**: tests for `ARM64_INS_B` with an optional condition code (default `ARM64_CC_INVALID` matches unconditional branches).

`GetCsRegSize` (a free `constexpr` function) returns 16 for Q registers, 4 for W/WZR registers, and 8 otherwise.

Sources: [blutter/src/Disassembler_arm64.h:334-428](), [blutter/src/Disassembler_arm64.h:97-104]()

---

## `AsmIterator`

`AsmIterator` provides a stateful cursor over a contiguous `cs_insn` array (a complete disassembled function body). It is the primary interface for `FunctionAnalyzer`'s instruction-by-instruction walk.

| Member | Purpose |
|---|---|
| `insnStart` | pointer to first instruction in the function |
| `insnEnd` | pointer to last instruction |
| `insn` | current position |
| `dummyInsnEnd` | sentinel with `id=0` and `address=end+size`; used by `IsEnd()` |

Key methods:

- **`operator++`**: advances `insn`; on reaching `insnEnd`, switches to `dummyInsnEnd`. Skips any `ARM64_INS_NOP` encountered (assumes no consecutive NOPs).
- **`operator--`**: moves backward without NOP skipping.
- **`IsEnd()`**: returns `true` when the cursor has moved past the last real instruction.
- **`Wrap(int64_t start)`**: constructs an `AddrRange{start, insn->address}` — used to record the machine-code span of a recognized IL instruction.
- **`Current()` / `SetCurrent(cs_insn*)`**: direct pointer access for rollback (used by `InsnMarker` in `FunctionAnalyzer`).
- **`AsmIterator(AsmIterator& rhs, int64_t addr)`**: constructs a new iterator from an existing one, jumping to a specific address using `(addr - current) / 4` as offset — valid for fixed-width ARM64 instructions.

`AsmIterator` duplicates `IsDartArrayLoad`, `IsDartArrayStore`, `GetLoadSize`, `GetStoreSize`, `IsMovz`, and `IsBranch` from `AsmInstruction` so callers do not need to extract the current instruction first.

Sources: [blutter/src/Disassembler_arm64.h:440-539]()

---

## `AddrRange`

A simple plain struct used to tag IL instructions with the half-open machine-code span `[start, end)` that they correspond to.

```
struct AddrRange {
    uint64_t start;
    uint64_t end;
    bool Has(uint64_t addr) const;
};
```

`AsmIterator::Wrap(int64_t start)` is the idiomatic constructor: it captures the starting address before a pattern begins and the current address after matching completes.

Sources: [blutter/src/Disassembler_arm64.h:430-438]()

---

## Relationship Between Types

**Diagram: Type relationships in the disassembly layer**

```mermaid
classDiagram
    class Disassembler {
        -csh cshandle
        +Disassembler(bool hasDetail)
    }
    class AsmIterator {
        -cs_insn* insnStart
        -cs_insn* insnEnd
        -cs_insn* insn
        -cs_insn dummyInsnEnd
        +Current() cs_insn*
        +SetCurrent(cs_insn*)
        +IsEnd() bool
        +Wrap(int64_t) AddrRange
        +operator++()
        +operator--()
    }
    class AsmInstruction {
        -cs_insn* insn
        +ops Operands
        +IsMovz() bool
        +IsDartArrayLoad() bool
        +IsDartArrayStore() bool
        +GetLoadSize() int
        +IsBranch(arm64_cc) bool
    }
    class AddrRange {
        +start uint64_t
        +end uint64_t
        +Has(uint64_t) bool
    }
    class A64_Register {
        +Value reg
        +IsSet() bool
        +IsDecimal() bool
        +Name() const char*
    }

    Disassembler --> AsmIterator : "produces cs_insn[]"
    AsmIterator --> AsmInstruction : "wraps current cs_insn*"
    AsmIterator --> AddrRange : "Wrap() produces"
    AsmInstruction --> A64_Register : "operands converted via"
```

Sources: [blutter/src/Disassembler_arm64.h:106-539](), [blutter/src/Disassembler_arm64.cpp:26-33]()

---

# Page: Dart Runtime Integration

# Dart Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartApp.cpp](blutter/src/DartApp.cpp)
- [blutter/src/DartLoader.cpp](blutter/src/DartLoader.cpp)
- [blutter/src/pch.h](blutter/src/pch.h)
- [extract_dart_info.py](extract_dart_info.py)
- [scripts/CMakeLists.txt](scripts/CMakeLists.txt)

</details>



This page describes how Blutter embeds the Dart VM as a static library, brings up an isolate from a precompiled AOT snapshot, and traverses the VM's internal structures to build the analysis object model. The material here is an overview; deeper details are in sub-pages:

- For VM initialization and `ElfHelper` memory mapping, see [Dart VM Loading](#4.1)
- For the type system (`DartTypeDb`, `DartAbstractType`), see [Dart Type System](#4.2)
- For the full object model (`DartLibrary`, `DartClass`, `DartFunction`), see [Dart Application Model](#4.3)
- For `DartThreadInfo` and runtime entry metadata, see [Dart Thread and Runtime Metadata](#4.4)

---

## Why Embed the Dart VM

Blutter does not write its own Dart object parser. Instead, it compiles the exact Dart VM source that generated the target `libapp.so`, links it as a static library, and uses the VM's own C++ API to read every internal structure. This means field offsets, class IDs, and object layouts are always consistent with the binary being analyzed — they come from the same compiler.

The static library (`dartvm<version>_<os>_<arch>`) is built separately by the Python orchestration layer. This page focuses on how the compiled Blutter executable uses that library at runtime.

Sources: [blutter/src/DartLoader.cpp:1-10](), [scripts/CMakeLists.txt:1-50]()

---

## Dart VM Static Library Compile Flags

The Dart VM is compiled with a specific set of preprocessor defines to match the target snapshot. These are set in `scripts/CMakeLists.txt` and determine which code paths inside the VM headers are active when Blutter includes them.

| Flag | Value / Condition | Purpose |
|---|---|---|
| `DART_PRECOMPILED_RUNTIME` | always set | Enables AOT-only code paths; disables JIT |
| `PRODUCT` | always set | Strips assertions and verbose logging |
| `EXCLUDE_CFE_AND_KERNEL_PLATFORM` | always set | Removes kernel/compiler front-end dependencies |
| `DART_TARGET_OS_ANDROID` | if target is Android | Selects Android-specific paths |
| `DART_TARGET_OS_MACOS_IOS` | if target is iOS | Selects iOS-specific paths |
| `DART_TARGET_OS_WINDOWS_UWP` | always set | Disables native symbol lookup on the host |
| `TARGET_ARCH_ARM64` | if target is arm64 | Activates ARM64 offsets and register layout |
| `TARGET_ARCH_X64` | if target is x64 | Activates x64 offsets |
| `DART_COMPRESSED_POINTERS` | if snapshot uses compressed ptrs | Enables 4-byte compressed pointer handling |
| `NDEBUG` | always set | Releases Dart internal `ASSERT` guards |

Sources: [scripts/CMakeLists.txt:59-84]()

---

## VM Initialization Sequence

The entry point for VM startup is `DartLoader::Load`, called from the `DartApp` constructor. It executes three sequential steps using the Dart embedding C API.

**Diagram: DartLoader initialization call sequence**

```mermaid
sequenceDiagram
    participant DActor as "DartApp constructor"
    participant DL as "DartLoader::Load"
    participant IVF as "init_vm_flags()"
    participant ID as "init_dart()"
    participant LI as "load_isolate()"
    participant API as "Dart C Embedding API"

    DActor->>DL: "Load(libInfo)"
    DL->>IVF: "call"
    IVF->>API: "Dart_SetVMFlags([\"--precompilation\"])"
    DL->>ID: "call(vm_snapshot_data, vm_snapshot_instructions)"
    ID->>API: "Dart_Initialize(&init_params)"
    note over API: "vm_snapshot_data + vm_snapshot_instructions\nstart_kernel_isolate = false"
    DL->>LI: "call(isolate_snapshot_data, isolate_snapshot_instructions)"
    LI->>API: "Dart_IsolateFlagsInitialize(&flags)"
    LI->>API: "Dart_CreateIsolateGroup(..., &flags, ...)"
    DL-->>DActor: "Dart_Isolate handle"
```

After `Dart_CreateIsolateGroup` returns, `dart::Thread::Current()` is valid and `heap_base_` can be read from it. `DartFnBase::SetLibBase(base())` is called so all address calculations are rooted at the mapped library address.

The `--precompilation` VM flag is the only flag set. This is the same flag used by the Flutter engine for AOT mode. `start_kernel_isolate` is `false` because there is no Dart source to compile.

The null-safety flag requires a version probe: `load_isolate` inspects bytes at offset `0x30` of `isolate_snapshot_data` for the string `"null-safety"` to determine whether to set `flags.null_safety`.

Sources: [blutter/src/DartLoader.cpp:8-78]()

---

## The Five LoadInfo Phases

After the isolate is created, `DartApp::LoadInfo` runs five sequential loading phases to build the complete analysis object model. These phases access the live VM state through the Dart C++ internal API.

**Diagram: DartApp::LoadInfo phase pipeline**

```mermaid
flowchart TD
    LI["DartApp::LoadInfo()"]

    P1["1. loadFromClassTable(ig)"]
    P2["2. loadStubs(store)"]
    P3["3. findFunctionInHeap()"]
    P4["4. loadFromObjectPool()"]
    P5["5. finalizeFunctionsInfo()"]

    LI --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5

    P1 --> C1["Populates:\nclasses[]\ntopClasses[]\nlibs[]\ntypeDb\nsuper/interface links"]
    P2 --> C2["Populates:\nstubs[]\nthrowStubAddr\nVM_STUB_CODE_LIST entries"]
    P3 --> C3["Heap scan via HeapCodeVisitor\nAdds missing functions\nAdds allocate/type-test stubs"]
    P4 --> C4["Walks object pool\nAdds static fields\nExpands typeDb via walkObject()"]
    P5 --> C5["Resolves parent function ptrs\nExtracts FunctionType signatures\nBuilds FnParam lists"]
```

Sources: [blutter/src/DartApp.cpp:154-177]()

### Phase 1: `loadFromClassTable`

Reads `dart::IsolateGroup::class_table()` to enumerate all class IDs. For each entry it calls `addLibrary` (which creates a `DartLibrary` and all its `DartClass` and `DartFunction` objects) or `addLibraryClass` for classes discovered out of order.

After the first pass, it resolves `superCls` pointers by looking up class IDs in the `classes[]` vector, and populates well-known CID aliases (`dartIntCid`, `dartDoubleCid`, etc.) used elsewhere in analysis.

Finally, `typeDb` is constructed from the populated `classes` vector, and interface/mixin links are set on each class.

Sources: [blutter/src/DartApp.cpp:179-293]()

### Phase 2: `loadStubs`

Reads pre-defined stub code objects from `dart::ObjectStore` using the `OBJECT_STORE_STUB_CODE_LIST` macro, then reads VM-level stubs via `VM_STUB_CODE_LIST`. Each stub is wrapped in a `DartStub` object and inserted into `stubs[]` keyed by entry-point offset. The `throw` stub address is saved separately as `throwStubAddr`.

Sources: [blutter/src/DartApp.cpp:295-343]()

### Phase 3: `findFunctionInHeap`

Runs a heap walk using `HeapIterationScope` and a `HeapCodeVisitor` that collects all `dart::CodePtr` objects. For each code object found:

- If the owner is `null` → it is an unknown stub; matched to a known stub by size and byte comparison.
- If the owner is a `dart::Class` → creates a `DartAllocateStub`.
- If the owner is an `AbstractType` → creates a `DartTypeStub`.
- If the owner is a `dart::Function` → calls `addFunction` to register it.
- If the owner is `Smi` (obfuscated app) → adds to the native library's top class.

This phase is necessary because newer Dart versions drop function information from the `InstructionsTable`, making the class table scan incomplete.

Sources: [blutter/src/DartApp.cpp:379-510]()

### Phase 4: `loadFromObjectPool`

Iterates all tagged object entries in the global object pool. For each entry it calls `walkObject`, which recursively traverses `Array`, `Map`, `Set`, `TypeArguments`, `Type`, `TypeParameter`, `FunctionType`, `Function`, and `Closure` objects. This enriches both `functions[]` and `typeDb`.

`Field` objects in the pool are specifically handled: each is added to its owning class via `DartClass::AddField`, and static fields are registered in `staticFields[]` keyed by offset.

Sources: [blutter/src/DartApp.cpp:753-785](), [blutter/src/DartApp.cpp:623-751]()

### Phase 5: `finalizeFunctionsInfo`

Two responsibilities:

1. **Parent resolution**: Each `DartFunction` may have a raw `dart::FunctionPtr` stored in `parent`. This phase looks up the corresponding entry-point address in `functions[]`, or lazily calls `addFunctionNoCheck` if the parent hasn't been seen yet. Iterates until no unresolved parents remain.

2. **Signature extraction**: For each function whose `dart::Function` still has an attached `dart::FunctionType` signature, extracts the return type and each parameter type through `DartTypeDb::FindOrAdd`, and builds `FnParam` structs on `DartFunction::Signature()`.

Sources: [blutter/src/DartApp.cpp:512-621]()

---

## Runtime Scope Management

Blutter holds the VM isolate in a "scope" while traversing objects. `DartApp::EnterScope` calls `Dart_EnterScope`, exits the safepoint (`ExitSafepointUsingLock`), and allocates a handle for the global object pool. `DartApp::ExitScope` calls `Dart_ExitScope`. These wrap any code that needs to access Dart handles.

The safepoint exit is required because the handle allocation API creates new symbols inside the zone allocator, which is a GC-controlled operation.

Sources: [blutter/src/DartApp.cpp:55-76]()

---

## Data Flow Through LoadInfo

The diagram below maps each loading phase to the C++ data structures it populates, using the actual field names from `DartApp`.

**Diagram: DartApp internal data model population**

```mermaid
flowchart LR
    subgraph Phase1["loadFromClassTable"]
        CLS["dart::ClassTable::At(i)"]
        LIB["dart::Library::Handle()"]
    end

    subgraph Phase2["loadStubs"]
        STORE["dart::ObjectStore"]
        VMSTUB["dart::StubCode::name()"]
    end

    subgraph Phase3["findFunctionInHeap"]
        HEAP["HeapIterationScope\n+HeapCodeVisitor"]
    end

    subgraph Phase4["loadFromObjectPool"]
        POOL["dart::ObjectPool::ObjectAt(i)"]
        WO["walkObject()"]
    end

    subgraph Phase5["finalizeFunctionsInfo"]
        SIG["dart::FunctionType\n.result_type()\n.ParameterTypeAt(i)"]
    end

    subgraph DartAppFields["DartApp fields"]
        LIBS_F["libs[]"]
        CLASSES_F["classes[]"]
        TOP_F["topClasses[]"]
        FUNS_F["functions[]"]
        STUBS_F["stubs[]"]
        TYPEDB_F["typeDb"]
        STATIC_F["staticFields[]"]
    end

    Phase1 --> LIBS_F
    Phase1 --> CLASSES_F
    Phase1 --> TOP_F
    Phase1 --> FUNS_F
    Phase1 --> TYPEDB_F

    Phase2 --> STUBS_F

    Phase3 --> FUNS_F
    Phase3 --> STUBS_F

    Phase4 --> TYPEDB_F
    Phase4 --> FUNS_F
    Phase4 --> STATIC_F

    Phase5 --> FUNS_F
```

Sources: [blutter/src/DartApp.cpp:154-177](), [blutter/src/DartApp.cpp:179-293](), [blutter/src/DartApp.cpp:295-343](), [blutter/src/DartApp.cpp:394-510](), [blutter/src/DartApp.cpp:753-785](), [blutter/src/DartApp.cpp:512-621]()

---

## Dart VM Headers Used

Blutter includes Dart VM internal headers directly via the precompiled header. These are not public APIs — they expose the raw untagged object layout.

| Header | Key content used |
|---|---|
| `<include/dart_api.h>` | `Dart_Initialize`, `Dart_CreateIsolateGroup`, `Dart_EnterScope` |
| `<vm/object.h>` | `dart::Class`, `dart::Function`, `dart::Library`, `dart::ObjectPool`, `dart::Code` |
| `<vm/object_store.h>` | `dart::ObjectStore`, `OBJECT_STORE_STUB_CODE_LIST` |
| `<vm/dart.h>` | `dart::Dart::vm_isolate_group()` |
| `<vm/dart_entry.h>` | Entry point and frame layout constants |
| `<vm/tagged_pointer.h>` | `dart::CompressedObjectPtr`, `Decompress()` |
| `<vm/compiler/runtime_offsets_extracted.h>` | Pre-extracted field offsets for the target arch |
| `<vm/heap/safepoint.h>` | `SafepointHandler::ExitSafepointUsingLock` |
| `<vm/stub_code.h>` | `dart::StubCode`, `VM_STUB_CODE_LIST` |

Sources: [blutter/src/pch.h:24-38](), [blutter/src/DartApp.cpp:1-8]()

---

## Compatibility Layer

Several Dart VM internal APIs changed across versions. `pch.h` normalizes these with conditional macros so the rest of the codebase compiles against the correct API regardless of version:

- `MintValue(obj)` → expands to either `obj.Value()` or `obj.value()` depending on `UNIFORM_INTEGER_ACCESS`
- `DartGetRecordType(record)` → passes or omits the `TypeVisibility` argument depending on version
- `Map` / `Set` / `ConstMap` / `ConstSet` type aliases → remapped to `LinkedHashMap`/`LinkedHashSet` on older builds via `OLD_MAP_SET_NAME`
- `InitLateStaticFieldStub` → aliased to `InitStaticFieldStub` on builds without `NO_INIT_LATE_STATIC_FIELD`

These macros are set by the CMake build system during the blutter executable build (not during the dartvm static library build) based on the detected Dart version. See [Dart SDK Version Compatibility](#6.1) for the full list of flags.

Sources: [blutter/src/pch.h:40-115]()

---

# Page: Dart VM Loading

# Dart VM Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartApp.cpp](blutter/src/DartApp.cpp)
- [blutter/src/DartApp.h](blutter/src/DartApp.h)
- [blutter/src/DartLoader.cpp](blutter/src/DartLoader.cpp)
- [blutter/src/pch.h](blutter/src/pch.h)
- [extract_dart_info.py](extract_dart_info.py)
- [scripts/CMakeLists.txt](scripts/CMakeLists.txt)

</details>



## Overview

This page describes how Blutter loads and initializes the Dart VM to analyze a compiled Flutter application. The process involves three cooperating components:

- **`ElfHelper`** — maps `libapp.so` into memory and locates the four snapshot symbol pointers.
- **`DartLoader`** — initializes the Dart VM and creates an isolate from the snapshot data.
- **`DartApp`** — drives five sequential loading phases that build the full application object model.

For the type system built during loading, see page 4.2. For the object model produced by loading, see page 4.3.

**Loading sequence overview:**

```mermaid
sequenceDiagram
    participant main as "main.cpp"
    participant DA as "DartApp()"
    participant EH as "ElfHelper::MapLibAppSo"
    participant DL as "DartLoader::Load"
    participant LI as "DartApp::LoadInfo"

    main->>DA: "new DartApp(path)"
    DA->>EH: "MapLibAppSo(path)"
    EH-->>DA: "LibAppInfo (lib_base, snapshot pointers)"
    DA->>DL: "Load(libInfo)"
    DL-->>DA: "dart::Isolate*"
    DA->>DA: "heap_base_ = Thread::Current()->heap_base()"
    main->>LI: "LoadInfo()"
    LI->>LI: "loadFromClassTable"
    LI->>LI: "loadStubs"
    LI->>LI: "findFunctionInHeap"
    LI->>LI: "loadFromObjectPool"
    LI->>LI: "finalizeFunctionsInfo"
```

Sources: [blutter/src/DartApp.cpp:12-38](), [blutter/src/DartLoader.cpp:69-78]()

## Dart Version Detection

Before integrating with the Dart VM, Blutter must determine which Dart version was used to compile the Flutter application being analyzed. This involves extracting information from two key files in the Flutter application package:

1. `libapp.so` - Contains the application's Dart code in snapshot form
2. `libflutter.so` - Contains the Flutter engine, which includes information about the Dart SDK

```mermaid
flowchart LR
    libapp["libapp.so"] --> extract_snapshot["Extract snapshot hash\nand VM flags"]
    libflutter["libflutter.so"] --> extract_engine["Extract engine ID\nand Dart version"]
    
    extract_snapshot --> snapshot_hash["Snapshot Hash"]
    extract_snapshot --> vm_flags["VM Flags"]
    extract_engine --> engine_ids["Engine IDs"]
    extract_engine --> detected_version["Detected Dart Version"]
    extract_engine --> architecture["Architecture (arm64/x64)"]
    extract_engine --> os_name["OS (android/ios)"]
    
    engine_ids --> sdk_url["Dart SDK URL"]
    sdk_url --> get_commit["Get Dart commit hash\nand version"]
    
    subgraph "Output"
        dart_version["Final Dart Version"]
        detected_version --> dart_version
        get_commit --> dart_version
        snapshot_hash
        vm_flags
        architecture
        os_name
    end
```

**Diagram: Dart Version Detection Process**

The version detection process is implemented in `extract_dart_info.py`, which extracts:

- Snapshot hash and flags from `libapp.so`
- Engine IDs, architecture, and OS information from `libflutter.so`
- Dart version directly from `libflutter.so` or by fetching information from the Flutter engine's SDK URL

Sources: [extract_dart_info.py:15-28](), [extract_dart_info.py:30-58](), [extract_dart_info.py:60-103]()

## Dart VM Fetch and Build

Once the exact Dart version is determined, Blutter fetches and builds the appropriate Dart VM library for use in its analysis process.

```mermaid
classDiagram
    class DartLibInfo {
        +version: string
        +os_name: string
        +arch: string
        +has_compressed_ptrs: bool
        +snapshot_hash: string
        +lib_name: string
    }
    
    class dartvm_fetch_build {
        +checkout_dart(info: DartLibInfo)
        +cmake_dart(info: DartLibInfo, target_dir: string)
        +fetch_and_build(info: DartLibInfo)
    }
    
    DartLibInfo --> dartvm_fetch_build: used by
```

**Diagram: Dart VM Build Components**

The build process involves:

1. Creating a `DartLibInfo` object with version, OS, architecture, and snapshot hash information
2. Checking out the specific version of the Dart SDK source code
3. Configuring the build with CMake, specifying the target OS and architecture
4. Building the Dart VM library with the correct configuration flags
5. Installing the built library to the packages directory

This process ensures that Blutter uses exactly the same Dart VM version and configuration as the Flutter application being analyzed.

Sources: [dartvm_fetch_build.py:34-46](), [dartvm_fetch_build.py:49-102](), [dartvm_fetch_build.py:104-135]()

## Dart VM Configuration

The CMake configuration for building the Dart VM is carefully tuned to match the requirements of Blutter:

| Configuration Option | Purpose |
| ---- | ---- |
| `DART_PRECOMPILED_RUNTIME` | Enable precompiled mode for AOT-compiled Flutter apps |
| `TARGET_OS` | Specify target OS (android/ios) |
| `TARGET_ARCH` | Specify target architecture (arm64/x64) |
| `COMPRESSED_PTRS` | Enable pointer compression (used by default in Android) |
| `EXCLUDE_CFE_AND_KERNEL_PLATFORM` | Exclude unnecessary components |

These configuration options ensure that the built Dart VM library can correctly interpret the AOT-compiled Dart code in the Flutter application.

Sources: [scripts/CMakeLists.txt:79-84]()

## Dart VM Loading Process

After building the appropriate Dart VM, Blutter loads the Flutter application's snapshot into the VM for analysis.

```mermaid
sequenceDiagram
    participant Blutter as "Blutter"
    participant DartLoader as "DartLoader"
    participant DartVM as "Dart VM"
    
    Blutter->>DartLoader: Load(libInfo)
    DartLoader->>DartVM: init_vm_flags()
    Note over DartVM: Set VM flags for AOT mode
    DartLoader->>DartVM: init_dart(vm_snapshot_data, vm_snapshot_instructions)
    Note over DartVM: Initialize Dart VM with app snapshots
    DartLoader->>DartVM: load_isolate(isolate_snapshot_data, isolate_snapshot_instructions)
    Note over DartVM: Create isolate from app snapshot
    DartVM-->>DartLoader: Return isolate
    DartLoader-->>Blutter: Return loaded isolate
    
    Blutter->>DartLoader: Unload()
    DartLoader->>DartVM: Dart_ShutdownIsolate()
    DartLoader->>DartVM: Dart_Cleanup()
```

**Diagram: Dart VM Loading Sequence**

The loading process, implemented in `DartLoader.cpp`, involves:

1. Initializing VM flags for AOT mode
2. Initializing the Dart VM with the application's VM snapshot
3. Creating an isolate from the application's isolate snapshot
4. Returning the loaded isolate for further analysis

Sources: [blutter/src/DartLoader.cpp:8-19](), [blutter/src/DartLoader.cpp:21-36](), [blutter/src/DartLoader.cpp:38-67](), [blutter/src/DartLoader.cpp:69-78]()

## Dart VM API Integration

Blutter integrates with various Dart VM APIs to access and analyze the application's structure. The key APIs used include:

| API Component | Purpose in Blutter |
| ---- | ---- |
| `dart_api.h` | Core VM API functions for interacting with the Dart VM |
| `vm/dart.h` | VM internal functions and structures |
| `vm/object.h` | Access to Dart objects and their structure |
| `vm/object_store.h` | Access to globally stored objects |
| `vm/zone_text_buffer.h` | Memory management utilities |
| `vm/tagged_pointer.h` | Handling of Dart's tagged pointers |
| `vm/compiler/runtime_api.h` | Runtime APIs for compiled code |

The integration with these APIs allows Blutter to:
- Access Dart classes, functions, and fields
- Understand the type system and class hierarchy
- Interpret memory layouts and object structures
- Analyze code execution patterns

Sources: [blutter/src/pch.h:24-38]()

## Compatibility Handling

Blutter handles compatibility with different Dart VM versions through conditional compilation and version-specific adaptations:

```mermaid
graph LR
    subgraph "Version Detection"
        detect["Detect Dart Version"]
        detect --> feature_macros["Define Feature Macros"]
    end
    
    subgraph "Compatibility Adaptations"
        feature_macros --> old_map["Map/Set Class Name\nAdaptations"]
        feature_macros --> internal_cid["Internal CID Definitions"]
        feature_macros --> async_impl["Async Implementation\nCompatibility"]
        feature_macros --> integer_access["Integer Access\nCompatibility"]
    end
    
    subgraph "Unified API"
        old_map --> api["Clean API\nAbstraction"]
        internal_cid --> api
        async_impl --> api
        integer_access --> api
    end
```

**Diagram: Dart VM Compatibility Handling**

Blutter uses conditional compilation macros in `pch.h` to handle differences between Dart VM versions, including:

- Class name changes (Map/Set classes)
- Internal class ID definitions
- Async/await implementation changes
- Integer value access methods
- Object field access patterns

This approach allows Blutter to work with multiple Dart versions while maintaining a clean, uniform API.

Sources: [blutter/src/pch.h:40-113]()

## Summary

The Dart VM integration in Blutter is a sophisticated system that:

1. Detects the exact Dart version used in a Flutter application
2. Fetches and builds the matching Dart VM
3. Loads the application's snapshots into the VM
4. Uses VM APIs to access and analyze the application structure

This deep integration with the Dart VM enables Blutter to provide accurate analysis and insights into Flutter applications, forming the foundation for the code analysis and output generation components described in other sections of this documentation.

---

# Page: Dart Type System

# Dart Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartStub.h](blutter/src/DartStub.h)
- [blutter/src/DartTypes.cpp](blutter/src/DartTypes.cpp)
- [blutter/src/DartTypes.h](blutter/src/DartTypes.h)

</details>



This page documents the type representation layer in Blutter: the `DartAbstractType` class hierarchy, the `DartTypeArguments` container, and `DartTypeDb` as the central pointer-keyed cache. The scope is limited to how Blutter mirrors Dart VM type objects in C++, and how those mirrors produce human-readable strings.

For the broader object model that consumes these types (libraries, classes, functions, fields), see [Dart Application Model](#4.3). For how the Dart VM itself is initialized and the isolate loaded, see [Dart VM Loading](#4.1). For version-specific compile-time flags (`HAS_RECORD_TYPE`, `HAS_TYPE_REF`, etc.), see [Dart SDK Version Compatibility](#6.1).

---

## Class Hierarchy

All type representations derive from `DartAbstractType`. Each concrete subclass corresponds to one kind of Dart VM type object.

**Class hierarchy diagram**

```mermaid
classDiagram
    class DartAbstractType {
        +Kind kind
        +bool nullable
        +IsNullable() bool
        +IsType() bool
        +IsTypeParameter() bool
        +AsType() DartType*
        +AsTypeParameter() DartTypeParameter*
        +AsFunctionType() DartFunctionType*
        +ToString() string
    }
    class DartType {
        +DartClass cls
        +DartTypeArguments* args
        +Class() DartClass
        +Arguments() DartTypeArguments
        +ToString() string
        +ToString(showTypeArgs) string
    }
    class DartRecordType {
        +fieldTypes vector~DartAbstractType~
        +fieldNames vector~string~
        +ToString() string
    }
    class DartTypeRef {
        +DartType type
        +ToString() string
    }
    class DartTypeParameter {
        +uint16_t base
        +uint16_t index
        +bool isClassTypeParam
        +DartAbstractType* bound
        +ToString() string
    }
    class DartFunctionType {
        +bool hasImplicitParam
        +bool hasNamedParam
        +resultType DartAbstractType*
        +typeParams vector~DartTypeParameter~
        +params vector~Parameter~
        +optionalParams vector~OptionalParameter~
        +ToString() string
    }
    class DartTypeArguments {
        +args vector~DartAbstractType~
        +Length() size_t
        +ToString() string
        +SubvectorName(from, len) string
    }

    DartAbstractType <|-- DartType
    DartAbstractType <|-- DartRecordType
    DartAbstractType <|-- DartTypeRef
    DartAbstractType <|-- DartTypeParameter
    DartAbstractType <|-- DartFunctionType
    DartType --> DartTypeArguments
```

Sources: [blutter/src/DartTypes.h:18-205]()

---

### `DartAbstractType`

The root of the hierarchy. Stores a `Kind` enum and a `nullable` flag. All subclasses must implement `ToString()`. The `Kind` enum values are:

| `Kind` value | Concrete class | Dart VM pointer type | Version guard |
|---|---|---|---|
| `TypeParam` | `DartTypeParameter` | `dart::TypeParameterPtr` | always |
| `Type` | `DartType` | `dart::TypePtr` | always |
| `RecordType` | `DartRecordType` | `dart::RecordTypePtr` | `HAS_RECORD_TYPE` (Dart ≥ 3.0) |
| `TypeRef` | `DartTypeRef` | `dart::TypeRefPtr` | `HAS_TYPE_REF` (Dart < 3.1) |
| `FunctionType` | `DartFunctionType` | `dart::FunctionTypePtr` | always |

Sources: [blutter/src/DartTypes.h:18-70]()

---

### `DartType`

Represents a concrete class type, e.g. `List<int>` or `String?`. It holds a reference to a `DartClass` and a pointer to a `DartTypeArguments`.

`ToString()` produces output in the form: `ClassName<TypeArg1, TypeArg2>?`. The trailing `?` is appended when nullable, except for the `dynamic` class (CID `dart::kDynamicCid`).

Sources: [blutter/src/DartTypes.h:89-109](), [blutter/src/DartTypes.cpp:31-46]()

---

### `DartTypeArguments`

A flat ordered list of `DartAbstractType*` representing the type arguments to a generic type. The static singleton `DartTypeArguments::Null` is used when a type has no type arguments (avoids null pointer handling throughout the codebase).

`SubvectorName(from_index, len)` renders a sub-range as `<T1, T2, ...>`. Out-of-range positions are rendered as `dynamic`.

Sources: [blutter/src/DartTypes.h:72-87](), [blutter/src/DartTypes.cpp:9-29]()

---

### `DartRecordType` *(Dart ≥ 3.0, `HAS_RECORD_TYPE`)*

Represents a Dart record type such as `(int, String, {bool flag})?`. Fields are split into:
- **positional fields**: `fieldTypes[0..num_positional_fields-1]`
- **named fields**: `fieldTypes[num_positional_fields..N-1]`, with names in `fieldNames`

`ToString()` formats positional fields first, then named fields inside `{}`.

Sources: [blutter/src/DartTypes.h:111-128](), [blutter/src/DartTypes.cpp:49-74]()

---

### `DartTypeRef` *(Dart < 3.1, `HAS_TYPE_REF`)*

A thin wrapper around a `DartType&`, used when a type is self-referential (e.g. a recursive generic bound). `ToString()` delegates to `type.ToString(false)` (type arguments suppressed to avoid infinite recursion).

Sources: [blutter/src/DartTypes.h:130-146](), [blutter/src/DartTypes.cpp:76-81]()

---

### `DartTypeParameter`

Represents a generic type parameter such as `T` or `E`. Two categories exist:

- **Class type parameters** (`isClassTypeParam = true`): bound to a class, encoded as `CbXi` where `b` is `base` and `i` is `index - base`. If `base == 0`, the prefix is omitted, yielding `X0`, `X1`, etc.
- **Function type parameters** (`isClassTypeParam = false`): encoded as `YN` (or `FbYi` when `base != 0`).

The `bound` field points to another `DartAbstractType` (often a `DartType` for `Object`). If the bound class is `dart::kInstanceCid` (i.e., `Object`), it is not printed. Otherwise it is appended as ` bound <BoundStr>`.

Sources: [blutter/src/DartTypes.h:148-166](), [blutter/src/DartTypes.cpp:83-104]()

---

### `DartFunctionType`

Represents a first-class function type, e.g. `<T>(int, {String name}) => T`. It contains:

| Field | Type | Description |
|---|---|---|
| `hasImplicitParam` | `bool` | `true` if first param is `this` (an object method reference) |
| `hasNamedParam` | `bool` | `true` if optional params are named (`{}`); `false` for positional (`[]`) |
| `typeParams` | `vector<DartTypeParameter*>` | generic type parameters in `<>` |
| `resultType` | `DartAbstractType*` | return type |
| `params` | `vector<Parameter>` | fixed positional parameters |
| `optionalParams` | `vector<OptionalParameter>` | optional params (named or positional) |

#### Nested structs

- `Parameter`: holds `name` (`string`) and `type` (`DartAbstractType*`). Positional parameter names are stripped in AOT, so `name` is typically empty.
- `OptionalParameter`: extends `Parameter` with a `defaultValue` pointer. Default values are not decoded from `ObjectPool` at type-build time; this field is a placeholder.

`ToString()` renders the full Dart function type syntax. If the type is nullable, it wraps the whole type in `(…)?`.

Sources: [blutter/src/DartTypes.h:168-205](), [blutter/src/DartTypes.cpp:106-158]()

---

## `DartTypeDb` — Central Type Cache

`DartTypeDb` prevents duplicate objects by mapping native Dart VM pointer values (`intptr_t`) to Blutter type instances. It is a protected-constructor class; only `DartApp` can instantiate it.

**DartTypeDb internal structure**

```mermaid
classDiagram
    class DartTypeDb {
        -typesMap unordered_map~intptr_t, DartAbstractType~
        -typesByCid vector~vector~DartType~~
        -typeArgsMap unordered_map~intptr_t, DartTypeArguments~
        -classes vector~DartClass~
        +Get(cid) DartType*
        +FindOrAdd(TypePtr) DartType*
        +FindOrAdd(RecordTypePtr) DartRecordType*
        +FindOrAdd(TypeParameterPtr) DartTypeParameter*
        +FindOrAdd(FunctionTypePtr) DartFunctionType*
        +FindOrAdd(AbstractTypePtr) DartAbstractType*
        +FindOrAdd(TypeArgumentsPtr) DartTypeArguments*
        +FindOrAdd(DartClass, TypeArgumentsPtr) DartType*
        +FindOrAdd(DartClass, Instance) DartType*
        +FindOrAdd(cid, DartTypeArguments) DartType*
    }
    class DartApp {
    }
    DartApp --> DartTypeDb : "owns (friend)"
```

Sources: [blutter/src/DartTypes.h:207-240]()

### Internal maps

| Field | Key | Value | Purpose |
|---|---|---|---|
| `typesMap` | `intptr_t` (VM pointer) | `DartAbstractType*` | Primary deduplication cache for all type kinds |
| `typesByCid` | CID index | `vector<DartType*>` | Lookup of all `DartType` instances for a given class |
| `typeArgsMap` | `intptr_t` (VM pointer) | `DartTypeArguments*` | Deduplication cache for type argument lists |

Sources: [blutter/src/DartTypes.h:230-237]()

---

### `FindOrAdd` Overloads

All `FindOrAdd` overloads follow the same pattern:
1. Check `typesMap` (or `typeArgsMap`) for the pointer. Return existing object if found.
2. Construct the Blutter object and insert it into the map *before* resolving child types, to prevent infinite recursion on cyclic type graphs.
3. Resolve child types recursively by calling the appropriate `FindOrAdd` overload.

**FindOrAdd dispatch flow**

```mermaid
flowchart TD
    A["FindOrAdd(dart::AbstractTypePtr)"]
    B["GetClassId()"]
    C["FindOrAdd(dart::TypePtr)\nkTypeCid"]
    D["FindOrAdd(dart::RecordTypePtr)\nkRecordTypeCid"]
    E["new DartTypeRef\nkTypeRefCid"]
    F["FindOrAdd(dart::TypeParameterPtr)\nkTypeParameterCid"]
    G["FindOrAdd(dart::FunctionTypePtr)\nkFunctionTypeCid"]
    H["FATAL: Invalid abstract type"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
```

Sources: [blutter/src/DartTypes.cpp:308-331]()

#### `FindOrAdd(dart::TypePtr)`

Looks up in `typesMap`. On miss: creates `DartType` with a temporary `DartTypeArguments::Null`, inserts it, then resolves `args` via `FindOrAdd(type.arguments())`. Also registers the result in `typesByCid` for the class CID.

Sources: [blutter/src/DartTypes.cpp:160-186]()

#### `FindOrAdd(dart::RecordTypePtr)` *(Dart ≥ 3.0)*

Reads field names via `recordType.GetFieldNames(thread)`. Constructs `DartRecordType` with the names, inserts it, then fills `fieldTypes` by iterating `recordType.FieldTypeAt(i)`.

Sources: [blutter/src/DartTypes.cpp:189-220]()

#### `FindOrAdd(dart::TypeParameterPtr)`

Reads `base()`, `index()`, and `IsClassTypeParameter()`. Inserts a partial `DartTypeParameter`, then resolves `bound`. Special-cases Dart 3.5 where `owner()` may be null — in that case, `bound` falls back to `nullable_object_type`.

Sources: [blutter/src/DartTypes.cpp:222-248]()

#### `FindOrAdd(dart::FunctionTypePtr)`

1. If the function type has type parameters (`NumTypeParameters() != 0`), constructs `DartTypeParameter` objects for them via the `TypeParameters` handle.
2. Constructs and inserts `DartFunctionType`.
3. Resolves `resultType` via `FindOrAdd(fnType.result_type())`.
4. Iterates fixed parameters via `fnType.ParameterTypeAt(i)`.
5. Iterates optional parameters; reads names only when `hasNamedParam` is true (named parameter names are retained in AOT, positional ones are not).

Sources: [blutter/src/DartTypes.cpp:250-306]()

#### `FindOrAdd(dart::TypeArgumentsPtr)`

A null VM pointer maps to the singleton `DartTypeArguments::Null`. Otherwise creates a `DartTypeArguments` with a pre-sized `args` vector, inserts it before filling, then resolves each element via `FindOrAdd(AbstractTypePtr)`.

Sources: [blutter/src/DartTypes.cpp:333-358]()

#### `FindOrAdd(DartClass&, TypeArgumentsPtr)` and `FindOrAdd(DartClass&, Instance&)`

Convenience overloads used when constructing types from object pool or instance inspection rather than from a VM `TypePtr`. They look up or create the appropriate `DartType` in `typesByCid` by matching the resolved `DartTypeArguments*` pointer.

The instance variant calls `inst.GetTypeArguments()` to retrieve the raw pointer, then delegates.

Sources: [blutter/src/DartTypes.cpp:360-390]()

#### `Get(uint32_t cid)`

Returns the declaration type for a non-parameterized class. Asserts that `NumTypeParameters() == 0` and delegates to `DartClass::DeclarationType()`.

Sources: [blutter/src/DartTypes.cpp:404-409]()

---

## `ToString` Output Format Summary

| Type | Example output |
|---|---|
| `DartType` (non-nullable, no args) | `String` |
| `DartType` (nullable) | `int?` |
| `DartType` (generic) | `List<int>` |
| `DartType` (generic, nullable) | `Map<String, Object?>?` |
| `DartRecordType` | `(int, String, {bool flag})?` |
| `DartTypeRef` | Same as the referenced type's class name (no type args) |
| `DartTypeParameter` (class, base=0) | `X0`, `X1` |
| `DartTypeParameter` (function, base=0) | `Y0` |
| `DartTypeParameter` (with bound) | `X0 bound SomeClass` |
| `DartFunctionType` | `(int, {String name}) => bool` |
| `DartFunctionType` (nullable) | `((int) => bool)?` |
| `DartTypeArguments` | `<int, String>` |

Sources: [blutter/src/DartTypes.cpp:31-158]()

---

## Version-Conditional Compilation

Two preprocessor flags affect which type classes are compiled:

| Flag | Effect |
|---|---|
| `HAS_RECORD_TYPE` | Enables `DartRecordType` and its `FindOrAdd` overload. Present for Dart ≥ 3.0. |
| `HAS_TYPE_REF` | Enables `DartTypeRef` and the `kTypeRefCid` branch. Present for Dart < 3.1. |

These flags are defined in `blutter/CMakeLists.txt` based on the detected Dart SDK version. See [Dart SDK Version Compatibility](#6.1) for how the flags are set and how `pch.h` propagates them.

Sources: [blutter/src/DartTypes.h:7-13](), [blutter/src/DartTypes.cpp:48-81](), [blutter/src/DartTypes.cpp:235-245]()

---

# Page: Dart Application Model

# Dart Application Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartApp.cpp](blutter/src/DartApp.cpp)
- [blutter/src/DartApp.h](blutter/src/DartApp.h)
- [blutter/src/DartClass.cpp](blutter/src/DartClass.cpp)
- [blutter/src/DartClass.h](blutter/src/DartClass.h)
- [blutter/src/DartDumper.h](blutter/src/DartDumper.h)
- [blutter/src/DartField.cpp](blutter/src/DartField.cpp)
- [blutter/src/DartField.h](blutter/src/DartField.h)
- [blutter/src/DartFnBase.h](blutter/src/DartFnBase.h)
- [blutter/src/DartFunction.cpp](blutter/src/DartFunction.cpp)
- [blutter/src/DartFunction.h](blutter/src/DartFunction.h)
- [blutter/src/DartLibrary.cpp](blutter/src/DartLibrary.cpp)
- [blutter/src/HtArrayIterator.h](blutter/src/HtArrayIterator.h)

</details>



This page describes the in-memory object model that Blutter builds to represent the contents of a loaded `libapp.so`. It covers `DartApp` as the root container, `DartLibrary`, `DartClass`, `DartField`, the `DartFnBase`/`DartFunction`/`DartStub` hierarchy, and `HtArrayIterator`. For how the Dart VM is initialized and the isolate loaded before this model is populated, see [Dart VM Loading](#4.1). For the type representations (`DartAbstractType`, `DartTypeDb`, etc.) that are referenced throughout this model, see [Dart Type System](#4.2).

---

## Overview

After the Dart VM is initialized, `DartApp` orchestrates five sequential loading phases that populate a complete, queryable representation of every library, class, function, stub, and field present in the snapshot. All downstream analysis and output components read from this model exclusively.

**Object model ownership diagram:**

```mermaid
classDiagram
    class DartApp {
        +base() intptr_t
        +heap_base() uintptr_t
        +LoadInfo()
        +GetClass(cid) DartClass*
        +GetFunction(addr) DartFnBase*
        +GetStaticField(offset) DartField*
        +GetObjectPool() dart::ObjectPool
        +TypeDb() DartTypeDb*
        -libs vector~DartLibrary*~
        -classes vector~DartClass*~
        -topClasses vector~DartClass*~
        -functions unordered_map~uint64_t,DartFunction*~
        -stubs unordered_map~uint64_t,DartStub*~
        -staticFields unordered_map~uint64_t,DartField*~
        -nativeLib DartLibrary
        -typeDb unique_ptr~DartTypeDb~
    }
    class DartLibrary {
        +name string
        +url string
        +isInternal bool
        +topClass DartClass*
        +classes vector~DartClass*~
        +GetName() string
        +CreatePath(base_dir) string
        +AddClass(cls) DartClass*
    }
    class DartClass {
        +id uint32_t
        +name string
        +size int32_t
        +type_argument_offset int32_t
        +superCls DartClass*
        +type ClassType
        +unboxed_fields_bitmap UnboxedFieldBitmap
        +fields vector~DartField*~
        +functions vector~DartFunction*~
        +AddFunction(ptr) DartFunction*
        +AddField(ptr) DartField*
        +FindField(offset) DartField*
    }
    class DartFnBase {
        +ep_addr uint64_t
        +size int64_t
        +name string
        +Address() uint64_t
        +MemAddress() uint64_t
        +IsStub() bool
        +AsFunction() DartFunction*
        +AsStub() DartStub*
    }
    class DartFunction {
        +kind FunctionKind
        +is_closure bool
        +is_ffi bool
        +is_static bool
        +payload_addr uint64_t
        +morphic_addr uint64_t
        +parent DartFunction*
        +signature DartFunctionSignature
        +SetAnalyzedData(data)
        +ToCallStatement(args) string
        +PrintHead(ostream)
    }
    class DartStub {
        +kind StubKind
        +Name() string
        +IsStub() bool
    }
    class DartField {
        +offset uint32_t
        +is_static bool
        +is_final bool
        +is_late bool
        +is_const bool
        +type DartAbstractType*
        +Print(ostream)
        +FullName() string
    }

    DartApp "1" --> "*" DartLibrary : owns via libs
    DartApp "1" --> "1" DartLibrary : nativeLib
    DartLibrary "1" --> "*" DartClass : owns via classes
    DartClass "1" --> "*" DartFunction : owns via functions
    DartClass "1" --> "*" DartField : owns via fields
    DartClass --> DartClass : superCls
    DartFnBase <|-- DartFunction
    DartFnBase <|-- DartStub
    DartApp "1" --> "*" DartStub : stubs map
```

Sources: [blutter/src/DartApp.h:1-87](), [blutter/src/DartClass.h:1-92](), [blutter/src/DartFnBase.h:1-46](), [blutter/src/DartFunction.h:1-114](), [blutter/src/DartField.h:1-46]()

---

## DartApp

`DartApp` ([blutter/src/DartApp.h:8-86]()) is the root of the object model. It is constructed with the path to `libapp.so`, which it passes to `ElfHelper::MapLibAppSo` and then to `DartLoader::Load` to obtain an initialized isolate.

### LoadInfo Phases

`LoadInfo()` ([blutter/src/DartApp.cpp:154-177]()) runs five phases in order:

| Phase | Method | Purpose |
|---|---|---|
| 1 | `loadFromClassTable` | Reads every class from the VM class table; populates `libs`, `classes`, `topClasses` |
| 2 | `loadStubs` | Creates `DartStub` entries for object-store stubs and VM stub code |
| 3 | `findFunctionInHeap` | Heap-walks all `Code` objects to find functions not reachable from libraries |
| 4 | `loadFromObjectPool` | Iterates the global object pool; resolves static fields, walks object graphs |
| 5 | `finalizeFunctionsInfo` | Resolves closure parent pointers; extracts function signature types |

**LoadInfo phase sequence:**

```mermaid
flowchart TD
    A["DartApp::LoadInfo()"]
    B["loadFromClassTable\n(ig->class_table())"]
    C["loadStubs\n(store->OBJECT_STORE_STUB_CODE_LIST\nVM_STUB_CODE_LIST)"]
    D["findFunctionInHeap\n(HeapIterationScope\nHeapCodeVisitor)"]
    E["loadFromObjectPool\n(GetObjectPool(), walkObject)"]
    F["finalizeFunctionsInfo\n(resolve parent ptrs,\nextract signatures)"]
    G["typeDb = new DartTypeDb(classes)"]

    A --> B
    B --> G
    G --> C
    C --> D
    D --> E
    E --> F
```

Sources: [blutter/src/DartApp.cpp:154-177](), [blutter/src/DartApp.cpp:179-293]()

### Key Lookup Methods

| Method | Returns | Description |
|---|---|---|
| `GetClass(cid)` | `DartClass*` | Dispatches to `classes[cid]` or `topClasses` for top-level CIDs |
| `GetFunction(addr)` | `DartFnBase*` | Searches `functions` then `stubs`; can split overlapping stubs |
| `GetStaticField(offset)` | `DartField*` | Index into `staticFields` by static table offset |
| `GetObjectPool()` | `dart::ObjectPool&` | The global object pool; requires `EnterScope()` first |
| `TypeDb()` | `DartTypeDb*` | The shared type cache (see [Dart Type System](#4.2)) |

Sources: [blutter/src/DartApp.cpp:78-107](), [blutter/src/DartApp.h:24-29]()

### Built-in Type CIDs

After `loadFromClassTable`, `DartApp` stores the class IDs of common Dart built-ins matched by name:

```
dartIntCid, dartDoubleCid, dartStringCid, dartBoolCid,
dartRecordCid, dartListCid, dartSetCid, dartMapCid,
dartRunesCid, dartFutureCid
```

These are populated at [blutter/src/DartApp.cpp:245-254]() and exposed as accessor methods like `DartIntCid()` and `DartFutureCid()`.

### Scope Management

`EnterScope()` / `ExitScope()` ([blutter/src/DartApp.cpp:55-76]()) wrap Dart's `Dart_EnterScope` / `Dart_ExitScope`. `EnterScope` also exits the safepoint and allocates the handle for `ppool` (the `dart::ObjectPool`). The object pool is only accessible while a scope is active.

### The `nativeLib` Sentinel

Classes that have no associated `dart::Library` (e.g. synthetic classes in obfuscated apps) are placed into `nativeLib`, a `DartLibrary` member that acts as a container of last resort ([blutter/src/DartApp.h:58](), [blutter/src/DartApp.cpp:220]()).

---

## DartLibrary

`DartLibrary` ([blutter/src/DartLibrary.cpp:1-123]()) wraps `dart::Library` and is the owner of all `DartClass` instances belonging to a Dart library.

### Key Fields

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Library name (empty for non-internal libs) |
| `url` | `string` | Full URL (e.g. `package:flutter/src/...`, `dart:core`, `file:///...`) |
| `isInternal` | `bool` | True if `lib.is_dart_scheme()` |
| `topClass` | `DartClass*` | The top-level class for this library (holds top-level functions/fields) |
| `classes` | `vector<DartClass*>` | All non-top-level classes owned by this library |

### URL-Based Name Derivation

`GetName()` ([blutter/src/DartLibrary.cpp:57-81]()) converts the library URL into a safe flat name used for IDA/output naming:

| URL Prefix | Transformation |
|---|---|
| `package:foo/bar.dart` | Returns `foo/bar` → `/` replaced with `$` |
| `file:///.../.dart_tool/...` | Strips path prefix |
| `dart:core` | Returns `dart_core` (`:` → `_`) |

### Path Creation

`CreatePath(base_dir)` ([blutter/src/DartLibrary.cpp:90-118]()) maps a library URL to an output filesystem path under `base_dir/`, creating subdirectories as needed. It mirrors the package layout: `package:foo/src/bar.dart` becomes `base_dir/foo/src/bar.dart`.

---

## DartClass

`DartClass` ([blutter/src/DartClass.h:8-92]()) is constructed from `dart::Class` and holds complete metadata about a Dart class, including fields, functions, and inheritance.

### ClassType Enum

```
CLASS     – normal class
ABSTRACT  – abstract class
ENUM      – enum (parent is _Enum)
```

Set from `cls.is_abstract()` and `cls.is_enum_class()` at [blutter/src/DartClass.cpp:68-72]().

### Inheritance and Generics

| Member | Type | Description |
|---|---|---|
| `superCls` | `DartClass*` | Parent class; resolved after all classes load |
| `num_type_parameters` | `uint32_t` | Number of type parameters declared by this class |
| `num_type_arguments` | `uint32_t` | Total type argument count (including inherited) |
| `type_argument_offset` | `int32_t` | Byte offset of `TypeArguments` slot in instances; `kNoTypeArguments` if absent |
| `typeVectorName` | `string` | `<T, U>` string for this class |
| `parentTypeVectorName` | `string` | Instantiated type arguments passed to super |
| `interfaces` | `vector<DartClass*>` | Implemented interfaces |
| `mixin` | `DartClass*` | Mixin class if `is_transformed_mixin` |

`superCls` is temporarily stored as a raw `intptr_t` CID during class construction and resolved to a real pointer in `loadFromClassTable`'s post-processing loop ([blutter/src/DartApp.cpp:237-292]()).

### Unboxed Field Bitmap

`unboxed_fields_bitmap` (`dart::UnboxedFieldBitmap`) records which word-aligned slots in the instance hold unboxed integers or doubles rather than tagged object pointers. This is read from `shared_class_table->GetUnboxedFieldsMapAt(i)` ([blutter/src/DartApp.cpp:228-232]()) and is used by `walkObject` ([blutter/src/DartApp.cpp:694-750]()) to correctly interpret field values and by the Frida writer to emit field decoders (see [Frida Script Generation](#5.2)).

### Size Semantics

`size` is set from `cls.host_next_field_offset()` ([blutter/src/DartClass.cpp:25]()), which is the byte offset past the last field — not the heap-allocated size (which includes alignment). This value is used to determine where a subclass's own fields begin.

---

## DartFnBase / DartFunction / DartStub

The function hierarchy uses a common base class `DartFnBase` and two concrete subclasses.

**Function class hierarchy:**

```mermaid
classDiagram
    class DartFnBase {
        +ep_addr uint64_t
        +size int64_t
        +name string
        +Address() uint64_t
        +MemAddress() uint64_t
        +Size() int64_t
        +AddressEnd() uint64_t
        +IsStub() bool
        +AsFunction() DartFunction*
        +AsStub() DartStub*
        +SetLibBase(addr)$ void
        -lib_base$ intptr_t
    }
    class DartFunction {
        +kind FunctionKind
        +cls DartClass ref
        +parent DartFunction*
        +ptr dart::FunctionPtr
        +payload_addr uint64_t
        +morphic_addr uint64_t
        +signature DartFunctionSignature
        +analyzedData AnalyzedFnData*
        +is_native bool
        +is_closure bool
        +is_ffi bool
        +is_static bool
        +is_const bool
        +is_abstract bool
        +is_async bool
        +PayloadAddress() uint64_t
        +MonomorphicAddress() uint64_t
        +GetOutermostFunction() DartFunction*
        +SetAnalyzedData(data)
        +ToCallStatement(args) string
        +PrintHead(ostream)
    }
    class DartStub {
        +kind StubKind
        +IsStub() bool
        +Split(addr) DartStub*
    }
    class DartAllocateStub {
        +cid uint32_t
    }
    class DartTypeStub {
        +dartType DartAbstractType ref
    }
    DartFnBase <|-- DartFunction
    DartFnBase <|-- DartStub
    DartStub <|-- DartAllocateStub
    DartStub <|-- DartTypeStub
```

Sources: [blutter/src/DartFnBase.h:1-46](), [blutter/src/DartFunction.h:1-114](), [blutter/src/DartApp.cpp:295-343]()

### DartFnBase

`DartFnBase` ([blutter/src/DartFnBase.h:9-46]()) holds the address (`ep_addr`) and size of any callable code unit. The static `lib_base` is set once via `SetLibBase(base())` ([blutter/src/DartApp.cpp:26]()) so that `Address()` returns a snapshot-relative offset while `MemAddress()` returns the in-process virtual address.

### DartFunction

`DartFunction` ([blutter/src/DartFunction.h:35-113]()) is constructed from a `dart::FunctionPtr`. Key behaviors:

**FunctionKind values:**

| Kind | Source condition |
|---|---|
| `NORMAL` | Default |
| `CONSTRUCTOR` | `func.kind() == kConstructor` |
| `GETTER` | `kGetterFunction`, `kImplicitGetter`, `kImplicitStaticGetter` |
| `SETTER` | `kSetterFunction`, `kImplicitSetter` |

**Address fields:**

| Field | Meaning |
|---|---|
| `ep_addr` | Entry point (relative to lib base) — used for all lookups |
| `payload_addr` | Start of the raw code payload (`code.PayloadStart()`) |
| `morphic_addr` | Monomorphic entry point (`code.MonomorphicEntryPoint()`) — where callers jump to check class ID |

**Closure handling:** When `is_closure` is true, the `parent` field links to the enclosing function. During construction, `parent` is temporarily stored as a raw `dart::FunctionPtr` integer ([blutter/src/DartFunction.cpp:100]()) and resolved to a real `DartFunction*` by `finalizeFunctionsInfo` ([blutter/src/DartApp.cpp:512-578]()). `GetOutermostFunction()` walks the parent chain to find the non-closure ancestor.

**FFI functions:** When `is_ffi` is true (`func.kind() == kFfiTrampoline`), the `is_static`, `is_const`, `is_abstract`, `is_async` flags are all forced to `false` ([blutter/src/DartFunction.cpp:58-66]()).

**Signature:** `DartFunctionSignature` ([blutter/src/DartFunction.h:18-33]()) carries `returnType`, a `vector<FnParam>`, and optional/named parameter counts. It is populated by `finalizeFunctionsInfo` ([blutter/src/DartApp.cpp:580-620]()) only when the VM retains the function's `FunctionType` signature object.

**Analysis data:** `SetAnalyzedData` / `GetAnalyzedData` ([blutter/src/DartFunction.h:85-86]()) attach the `AnalyzedFnData` produced by `CodeAnalyzer` to each function. See [Core Analysis System](#3).

**Output helpers:**
- `PrintHead(ostream)` — emits the Dart-like function signature with address/size comment ([blutter/src/DartFunction.cpp:196-262]())
- `ToCallStatement(args)` — formats a call expression, handling binary operators, instance methods, and static/constructor calls ([blutter/src/DartFunction.cpp:162-194]())

### DartStub

Stubs are non-function code units: runtime helpers, allocation trampolines, type-test stubs, and VM entry points. `loadStubs` ([blutter/src/DartApp.cpp:295-343]()) populates the `stubs` map using two macro lists:

- `OBJECT_STORE_STUB_CODE_LIST` — stubs from the object store (e.g. `throw`, `build_method_extractor`)
- `VM_STUB_CODE_LIST` — VM built-in stubs from `dart::StubCode`

Two specializations are created during `findFunctionInHeap`:
- `DartAllocateStub` — for `Code` objects whose owner is a `dart::Class`
- `DartTypeStub` — for `Code` objects whose owner is a `dart::AbstractType` (type-test stubs, e.g. from `as` casts)

`GetFunction` ([blutter/src/DartApp.cpp:87-107]()) can split an existing stub when a new address falls inside it, creating a new sub-stub entry via `Split`.

---

## DartField

`DartField` ([blutter/src/DartField.h:8-45]()) wraps a `dart::FieldPtr` and represents a single instance or static field.

### Construction Modes

| Constructor | Description |
|---|---|
| `DartField(cls, dart::FieldPtr)` | Full construction from VM field — sets name, offset, modifiers, type name from `dart::AbstractType` |
| `DartField(cls, offset, DartAbstractType*, name)` | Synthetic construction when field type is inferred from object graph traversal (no `dart::FieldPtr`) |

### Fields and Modifiers

| Member | Source |
|---|---|
| `offset` | `field.TargetOffset()` — byte offset in instance (or index in static table) |
| `is_static` | `field.is_static()` |
| `is_late` | `field.is_late()` |
| `is_final` | `field.is_final()` |
| `is_const` | `field.is_const()` |

Static fields are registered in `DartApp::staticFields` during `loadFromObjectPool` ([blutter/src/DartApp.cpp:764-773]()) keyed by their static table offset, making them accessible via `GetStaticField(offset)`.

`Print(ostream)` ([blutter/src/DartField.cpp:32-53]()) emits a Dart-like field declaration with modifiers and either the VM type name (from `dart::AbstractType::PrintName`) or the resolved `DartAbstractType::ToString()` for synthetic fields.

---

## HtArrayIterator

`HtArrayIterator` ([blutter/src/HtArrayIterator.h:3-35]()) provides a uniform way to iterate Dart hash-table arrays. These arrays use index 0 as a used-entry counter and mark empty slots with a sentinel CID.

```mermaid
sequenceDiagram
    participant Caller
    participant HtArrayIterator
    participant "dart::Array" as arr

    Caller->>HtArrayIterator: "HtArrayIterator(data)"
    Note right of HtArrayIterator: "curr_idx = 1\nmax_idx = data.Length()-1"
    Caller->>HtArrayIterator: "Size()"
    HtArrayIterator->>"dart::Array" as arr: "At(0) → Smi (used count)"
    arr-->>HtArrayIterator: "Smi.Value()"
    HtArrayIterator-->>Caller: "uint32_t count"
    loop "MoveNext()"
        Caller->>HtArrayIterator: "MoveNext()"
        HtArrayIterator->>"dart::Array" as arr: "At(++curr_idx)"
        arr-->>HtArrayIterator: "ObjectPtr"
        HtArrayIterator-->>Caller: "true if not kSentinelCid"
    end
    Caller->>HtArrayIterator: "Current()"
    HtArrayIterator-->>Caller: "data.At(curr_idx)"
```

Sources: [blutter/src/HtArrayIterator.h:1-35]()

`HtArrayIterator` is used internally in `DartClass.cpp` for iterating constant instances stored in the class's constants hash-table ([blutter/src/DartClass.cpp:101-130]()) and anywhere Dart's `HashTable`-backed arrays need to be walked.

---

## Object Graph Walking

`walkObject` ([blutter/src/DartApp.cpp:623-751]()) is called during `loadFromObjectPool` on every tagged object in the pool. It recursively:

1. For `dart::Array` — iterates all non-null elements
2. For `dart::Map` / `dart::Set` — iterates keys and values via VM iterators
3. For type objects (`TypeArguments`, `Type`, `TypeParameter`, `FunctionType`) — registers them with `typeDb`
4. For `Function` / `Closure` objects — calls `addFunction` to register any code not yet discovered
5. For user instances (`cid >= kNumPredefinedCids`) — reads each field slot using the `unboxed_fields_bitmap` to determine whether it holds a native number or a compressed object pointer, then calls `DartClass::AddField` with the inferred type

This pass is what gives Blutter concrete field types for user-defined classes: even when the VM drops type signature data, the actual objects in the snapshot reveal what types each field slot holds.

```mermaid
flowchart TD
    POOL["dart::ObjectPool entries"]
    WALK["DartApp::walkObject(obj)"]
    ARR["obj.IsArray()\n→ recurse each element"]
    MAP["obj.IsMap()/IsSet()\n→ MoveNext() + recurse"]
    TYPES["IsTypeArguments/IsType/\nIsTypeParameter/IsFunctionType\n→ typeDb->FindOrAdd(...)"]
    FN["IsFunction/IsClosure\n→ addFunction(ep_addr, func)"]
    INST["IsInstance (cid>=kNumPredefinedCids)\n→ walk fields via unboxed_fields_bitmap"]
    ADDF["DartClass::AddField(offset, inferredType)"]

    POOL --> WALK
    WALK --> ARR
    WALK --> MAP
    WALK --> TYPES
    WALK --> FN
    WALK --> INST
    INST --> ADDF
    ARR --> WALK
    MAP --> WALK
```

Sources: [blutter/src/DartApp.cpp:623-785]()

---

# Page: Dart Thread and Runtime Metadata

# Dart Thread and Runtime Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartThreadInfo.cpp](blutter/src/DartThreadInfo.cpp)
- [blutter/src/DartThreadInfo.h](blutter/src/DartThreadInfo.h)
- [blutter/src/il.cpp](blutter/src/il.cpp)

</details>



## Purpose and Scope

This page documents the `DartThreadInfo` subsystem: a lookup facility that maps byte offsets within the Dart VM's `dart::Thread` structure to human-readable names and, for leaf runtime calls, to full call signatures. This metadata is used during IL-to-text conversion so that instructions that load from the thread register (`THR`) produce annotated output instead of raw numeric offsets.

For details on how the IL instruction hierarchy works and where `CallLeafRuntimeInstr` fits, see [Intermediate Language](#3.2). For how these annotations appear in the final assembly dump, see [Assembly and Object Dump Output](#5.3). For IDA Pro struct generation from thread offset data, see [IDA Pro Integration](#5.1).

---

## Background: The Dart Thread Register

In AOT-compiled Dart code on ARM64, the thread register (`THR`, i.e., `x26`) always points to the current `dart::Thread` object. Instructions that access runtime services, cached constants, or the heap typically do so via fixed offsets from this register. Without a name mapping, these appear in disassembly only as `[x26, #0x1a8]`-style references. The `DartThreadInfo` subsystem resolves those offsets to names.

---

## Data Structures

### `LeafFunctionInfo`

Defined in [blutter/src/DartThreadInfo.h:9-12]():

| Field | Type | Description |
|---|---|---|
| `returnType` | `std::string` | C return type of the leaf runtime function |
| `params` | `std::string` | Comma-separated parameter types of the function |

A *leaf* runtime function is a C function that the Dart VM calls without switching execution state — it does not need a full runtime transition. These are declared via the `LEAF_RUNTIME_ENTRY_LIST` macro.

### Internal Static Maps

Both maps are file-scoped globals in [blutter/src/DartThreadInfo.cpp:4-5]():

| Variable | Type | Key | Value |
|---|---|---|---|
| `threadOffsetNames` | `unordered_map<intptr_t, string>` | Byte offset into `dart::Thread` | Human-readable field name |
| `leafFunctionMap` | `unordered_map<intptr_t, LeafFunctionInfo>` | Byte offset into `dart::Thread` | Return type + parameter string |

Both maps are populated lazily on first access by `initThreadOffsetNames()`.

Sources: [blutter/src/DartThreadInfo.h:1-13](), [blutter/src/DartThreadInfo.cpp:1-6]()

---

## Map Population: `initThreadOffsetNames`

The function `initThreadOffsetNames()` [blutter/src/DartThreadInfo.cpp:7-76]() uses four categories of macro expansions and one block of manually-listed offsets to fully populate `threadOffsetNames`.

**Population via Macros**

| Macro | Offset accessor pattern | Name string |
|---|---|---|
| `CACHED_CONSTANTS_LIST` | `dart::Thread::member_name##offset()` | `member_name` (trailing `_` stripped) |
| `RUNTIME_ENTRY_LIST` | `dart::Thread::name##_entry_point_offset()` | `name` |
| `LEAF_RUNTIME_ENTRY_LIST` | `dart::Thread::name##_entry_point_offset()` | `name` |
| `CACHED_FUNCTION_ENTRY_POINTS_LIST` | `dart::Thread::name##_entry_point_offset()` | `name` (conditionally compiled) |

`CACHED_CONSTANTS_LIST` entries have a trailing underscore in the raw macro expansion (e.g., `true_`, `null_`). The loop at [blutter/src/DartThreadInfo.cpp:13-15]() removes that trailing character to produce clean names.

`CACHED_FUNCTION_ENTRY_POINTS_LIST` is guarded by `#ifdef` because it is not present in all Dart SDK versions.

**Manually Listed Offsets**

After the macro blocks, `initThreadOffsetNames` directly inserts a fixed list of `dart::Thread` field offsets. These correspond to fields that are not covered by any of the four macros:

- Stack management: `stack_limit`, `saved_stack_limit`, `write_barrier_mask`, `stack_overflow_flags`
- Heap: `top`, `end`, `heap_base` (only when `DART_COMPRESSED_POINTERS` is defined)
- GC bookkeeping: `store_buffer_block`
- Execution: `execution_state`, `resume_pc`, `active_exception`, `active_stacktrace`, `vm_tag`
- Isolate references: `isolate`, `isolate_group`, `field_table_values`
- Object pool / dispatch: `global_object_pool`, `dispatch_table_array`
- Other runtime: `safepoint_state`, `api_top_scope`, `exit_through_ffi`, `dart_stream`, `top_exit_frame_info`

Some entries are commented out with notes indicating they were removed in specific Dart SDK versions (e.g., `ffi_callback_code` removed in Dart 3.1.0, `heap` removed in Dart 3.1.0, `marking_stack_block` removed in Dart 3.5.0). These are kept as comments to document version history without breaking compilation.

**`leafFunctionMap` Population**

Immediately after `threadOffsetNames` is fully populated, a separate macro expansion over `LEAF_RUNTIME_ENTRY_LIST` fills `leafFunctionMap` [blutter/src/DartThreadInfo.cpp:72-75]():

```
DEFINE_LEFT_FN_INFO(returntype, name, ...)
→ leafFunctionMap[dart::Thread::name_entry_point_offset()] = LeafFunctionInfo{returntype, __VA_ARGS__}
```

The variadic `__VA_ARGS__` captures the parameter type list as a single string.

Sources: [blutter/src/DartThreadInfo.cpp:7-76]()

---

## Initialization Flow Diagram

**Diagram: `initThreadOffsetNames` population sequence**

```mermaid
flowchart TD
    A["initThreadOffsetNames()"]

    subgraph "threadOffsetNames population"
        B["CACHED_CONSTANTS_LIST macro\nexpands DEFINE_OFFSET_INIT\n→ member_name##offset()"]
        C["strip trailing underscore '_'\nfrom each name string"]
        D["RUNTIME_ENTRY_LIST macro\n→ name##_entry_point_offset()"]
        E["LEAF_RUNTIME_ENTRY_LIST macro\n→ name##_entry_point_offset()"]
        F["#ifdef CACHED_FUNCTION_ENTRY_POINTS_LIST\n→ name##_entry_point_offset()"]
        G["Manual offset list\nstack_limit, top, end,\nisolate, global_object_pool, ..."]
    end

    subgraph "leafFunctionMap population"
        H["LEAF_RUNTIME_ENTRY_LIST macro\nexpands DEFINE_LEFT_FN_INFO\n→ LeafFunctionInfo{returntype, params}"]
    end

    A --> B --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
```

Sources: [blutter/src/DartThreadInfo.cpp:7-76]()

---

## Public API

All four public functions share the same lazy-init pattern: if `threadOffsetNames` is empty, call `initThreadOffsetNames()` first.

| Function | Signature | Returns |
|---|---|---|
| `GetThreadOffsetName` | `(intptr_t offset) → const string&` | Name string for the offset; empty string if not found |
| `GetThreadMaxOffset` | `() → intptr_t` | Largest registered offset (used for struct size bounds) |
| `GetThreadOffsetsMap` | `() → const unordered_map<intptr_t, string>&` | Full offset→name map (used by IDA struct dumper) |
| `GetThreadLeafFunction` | `(intptr_t offset) → const LeafFunctionInfo*` | Pointer to leaf signature info, or `nullptr` |

Sources: [blutter/src/DartThreadInfo.h:1-13](), [blutter/src/DartThreadInfo.cpp:78-110]()

---

## Consumption: `CallLeafRuntimeInstr::ToString`

The primary consumer of this subsystem is the IL instruction `CallLeafRuntimeInstr`, whose `ToString` method is implemented in [blutter/src/il.cpp:11-16]():

```
GetThreadOffsetName(thrOffset)     → name
GetThreadLeafFunction(thrOffset)   → LeafFunctionInfo { returnType, params }
format: "CallRuntime_{name}({params}) -> {returnType}"
```

This produces output such as `CallRuntime_sin(double) -> double` in the annotated assembly listing, replacing the raw thread-register offset with a fully described call.

**Diagram: Data flow from thread offset to IL annotation**

```mermaid
flowchart LR
    INSN["ARM64 instruction\nldr x0, [THR, #offset]"]
    THROFF["thrOffset\n(intptr_t)"]
    GETNAME["GetThreadOffsetName(thrOffset)\n→ name string"]
    GETLEAF["GetThreadLeafFunction(thrOffset)\n→ LeafFunctionInfo*"]
    TOSTR["CallLeafRuntimeInstr::ToString()\nil.cpp:11-16"]
    OUT["CallRuntime_name(params) -> returnType\nannotated IL output"]

    INSN --> THROFF
    THROFF --> GETNAME
    THROFF --> GETLEAF
    GETNAME --> TOSTR
    GETLEAF --> TOSTR
    TOSTR --> OUT
```

Sources: [blutter/src/il.cpp:1-16](), [blutter/src/DartThreadInfo.cpp:78-110]()

---

## Relationship to Other Subsystems

**Diagram: `DartThreadInfo` module relationships**

```mermaid
flowchart TD
    TI["DartThreadInfo.cpp\nthreadOffsetNames\nleafFunctionMap"]

    subgraph "Dart VM (static lib)"
        THR["dart::Thread\n(field offset accessors)"]
        M1["CACHED_CONSTANTS_LIST"]
        M2["RUNTIME_ENTRY_LIST"]
        M3["LEAF_RUNTIME_ENTRY_LIST"]
        M4["CACHED_FUNCTION_ENTRY_POINTS_LIST"]
    end

    subgraph "IL Layer"
        CLRI["CallLeafRuntimeInstr::ToString()\nil.cpp"]
    end

    subgraph "Output Layer"
        IDA["DartDumper::DumpStructHeaderFile\n(DartThread struct generation)"]
        ASM["DumpCode\n(annotated assembly comments)"]
    end

    THR --> TI
    M1 --> TI
    M2 --> TI
    M3 --> TI
    M4 --> TI

    TI -->|"GetThreadOffsetName"| CLRI
    TI -->|"GetThreadLeafFunction"| CLRI
    TI -->|"GetThreadOffsetsMap"| IDA
    TI -->|"GetThreadMaxOffset"| IDA
    CLRI --> ASM
```

- **IDA Pro struct generation** (see [IDA Pro Integration](#5.1)) uses `GetThreadOffsetsMap()` and `GetThreadMaxOffset()` to emit a `DartThread` typedef struct with named fields at their correct offsets.
- **Assembly dump** (see [Assembly and Object Dump Output](#5.3)) surfaces these names through `CallLeafRuntimeInstr::ToString()` as comments alongside disassembled instructions.

Sources: [blutter/src/DartThreadInfo.h:1-13](), [blutter/src/DartThreadInfo.cpp:1-111](), [blutter/src/il.cpp:1-16]()

---

## Version Compatibility Notes

Several offsets are conditionally compiled or commented out in [blutter/src/DartThreadInfo.cpp:39-70]():

| Offset / Field | Condition |
|---|---|
| `heap_base` | Only inserted when `DART_COMPRESSED_POINTERS` is defined |
| `CACHED_FUNCTION_ENTRY_POINTS_LIST` block | Only compiled when that macro is defined (not present in all SDK versions) |
| `ffi_callback_code`, `ffi_callback_stack_return` | Removed in Dart 3.1.0; commented out |
| `heap` | Removed in Dart 3.1.0; commented out |
| `marking_stack_block` | Removed in Dart 3.5.0 (split into old/new variants); commented out |

For the broader version-compatibility mechanism and the CMake flags that control which features are available per SDK version, see [Dart SDK Version Compatibility](#6.1).

Sources: [blutter/src/DartThreadInfo.cpp:27-70]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/DartDumper.cpp](blutter/src/DartDumper.cpp)
- [blutter/src/FridaWriter.cpp](blutter/src/FridaWriter.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)
- [scripts/frida.template.js](scripts/frida.template.js)

</details>



This page covers the three output subsystems that Blutter produces after analyzing a Flutter AOT binary: annotated assembly dumps, IDA Pro integration artifacts, and a Frida dynamic instrumentation agent. For the detailed mechanics of each subsystem, see the sub-pages:

- Assembly and object pool dumps → [Assembly and Object Dump Output](#5.3)
- IDA Pro scripts and struct headers → [IDA Pro Integration](#5.1)
- Frida agent template and class metadata → [Frida Script Generation](#5.2)

For the analysis pipeline that produces the data these outputs consume, see [Core Analysis System](#3).

---

## Role in the Pipeline

Output generation is the final phase of the C++ tool's execution. After `DartApp::LoadInfo` and `CodeAnalyzer::AnalyzeAll` complete, `main.cpp` invokes four output methods in sequence:

**Invocation sequence in `main.cpp`**

```mermaid
sequenceDiagram
    participant M as "main()"
    participant D as "DartDumper"
    participant F as "FridaWriter"

    M->>D: "DumpObjectPool(outDir/pp.txt)"
    M->>D: "DumpObjects(outDir/objs.txt)"
    M->>D: "DumpCode(outDir/asm/)"
    M->>D: "Dump4Ida(outDir/ida_script/)"
    M->>F: "Create(outDir/blutter_frida.js)"
```

Sources: [blutter/src/main.cpp:44-58]()

---

## Output Files at a Glance

| Output path | Producer | Description |
|---|---|---|
| `asm/<library>.dart` | `DartDumper::DumpCode` | Annotated disassembly with IL and pool comments |
| `pp.txt` | `DartDumper::DumpObjectPool` | All object pool entries with resolved descriptions |
| `objs.txt` | `DartDumper::DumpObjects` | Full recursive dump of non-trivial Dart objects |
| `ida_script/addNames.py` | `DartDumper::Dump4Ida` | IDA Python script to name functions and apply structs |
| `ida_script/ida_dart_struct.h` | `DartDumper::DumpStructHeaderFile` | C struct definitions for `DartThread` and `DartObjectPool` |
| `blutter_frida.js` | `FridaWriter::Create` | Self-contained Frida agent with class metadata |

Sources: [blutter/src/main.cpp:44-58](), [blutter/src/DartDumper.cpp:85-150](), [blutter/src/FridaWriter.cpp:11-14]()

---

## Component Relationships

The following diagram maps the major output-related code entities and shows what data flows between them.

**Output subsystem data flow**

```mermaid
flowchart TD
    subgraph "AppModel"
        DA["DartApp"]
        POOL["dart::ObjectPool"]
        LIBS["DartLibrary[]"]
        FNS["DartFunction (with AnalyzedFnData)"]
        STUBS["DartStub[]"]
        TYPEDB["DartTypeDb"]
        CLASSES["DartClass[]"]
    end

    subgraph "DartDumper (DartDumper.cpp)"
        DC["DumpCode()"]
        DOP["DumpObjectPool()"]
        DOBJS["DumpObjects()"]
        D4I["Dump4Ida()"]
        DSH["DumpStructHeaderFile()"]
        A4I["applyStruct4Ida()"]
        OTS["ObjectToString()"]
        DI["dumpInstance()"]
        GPOD["getPoolObjectDescription()"]
        GFN["getFunctionName4Ida()"]
    end

    subgraph "FridaWriter (FridaWriter.cpp)"
        FWC["FridaWriter::Create()"]
    end

    subgraph "Outputs"
        ASM["asm/"]
        PPTXT["pp.txt"]
        OBJSTXT["objs.txt"]
        IDAPY["addNames.py"]
        IDAH["ida_dart_struct.h"]
        FRIDA["blutter_frida.js"]
    end

    DA --> DC --> ASM
    DA --> DOP --> GPOD --> PPTXT
    DA --> DOBJS --> DI --> OTS --> OBJSTXT
    DA --> D4I --> GFN --> IDAPY
    D4I --> DSH --> IDAH
    D4I --> A4I --> IDAPY
    DA --> FWC --> FRIDA

    FNS -->|"asmTexts + il_insns"| DC
    POOL --> DOP
    POOL --> DSH
    LIBS --> DC
    LIBS --> D4I
    STUBS --> D4I
    CLASSES --> FWC
    TYPEDB --> OTS
```

Sources: [blutter/src/DartDumper.cpp:85-876](), [blutter/src/FridaWriter.cpp:11-159](), [blutter/src/main.cpp:44-58]()

---

## DartDumper

`DartDumper` is declared in `blutter/src/DartDumper.h` and implemented in [blutter/src/DartDumper.cpp]() . It holds a reference to `DartApp` and is the single class responsible for all file-based output except the Frida agent.

### Key Static State

`ObjectToString` and `dumpInstance` collaborate to recursively format Dart object graphs. They share a module-level `std::set<intptr_t> knownObjectPtrs` [blutter/src/DartDumper.cpp:390]() that collects instance pointers seen during `DumpObjectPool` and `DumpCode` so that `DumpObjects` can later emit the full field-level detail for each.

### `ObjectToString`

`ObjectToString` [blutter/src/DartDumper.cpp:392-681]() dispatches on the Dart class ID (`cid`) to produce a human-readable string for any `dart::Object`. Coverage includes:

| CID range / type | Representation |
|---|---|
| `kSmiCid`, `kMintCid`, `kDoubleCid` | Hex / decimal value |
| `kBoolCid`, `kNullCid`, `kSentinelCid` | Literal keyword |
| `kOneByteStringCid` | Quoted string (cached in `quoteStringCache`) |
| `kArrayCid`, `kImmutableArrayCid` | `List<T>(len) [elem, ...]` |
| `kConstMapCid`, `kConstSetCid` | `Map<K,V>(len) { k: v, ... }` |
| `kFunctionCid`, `kCodeCid`, `kClosureCid` | Function/stub name and address |
| `kTypedData*` | Element type and values |
| User-defined instances | Delegated to `dumpInstance` |

---

## FridaWriter

`FridaWriter` is declared in `blutter/src/FridaWriter.h` and implemented in [blutter/src/FridaWriter.cpp](). Its single public method, `Create`, performs two steps:

1. **Template copy** — `scripts/frida.template.js` is copied verbatim to the output path [blutter/src/FridaWriter.cpp:13]().
2. **Metadata append** — The output file is reopened in append mode and Dart VM constants plus per-class entries are written as JavaScript [blutter/src/FridaWriter.cpp:15-158]().

The template [scripts/frida.template.js]() contains all runtime JavaScript logic (pointer decompression, object reading, recursive field traversal). The appended section supplies the data the template's functions require.

---

## Operator Name Mapping for IDA

`getFunctionName4Ida` [blutter/src/DartDumper.cpp:28-83]() translates Dart operator symbols to IDA-safe ASCII identifiers using the module-level `OP_MAP` table [blutter/src/DartDumper.cpp:16-26]():

| Dart operator | IDA name suffix |
|---|---|
| `==` | `op_eq` |
| `<`, `>`, `<=`, `>=` | `op_lt`, `op_gt`, `op_lte`, `op_gte` |
| `[]`, `[]=` | `op_at`, `op_at_assign` |
| `+`, `-`, `*`, `~/`, `/` | `op_add`, `op_sub`, `op_mul`, `op_div`, `op_divf` |
| `&`, `\|`, `^`, `~` | `op_LAnd`, `op_LOr`, `op_xor`, `op_not` |

Constructors are mapped to `ctor` or `factory_ctor`, setters/getters to `set_`/`get_` prefixes. Anonymous closures become `_anon_closure`.

---

## `NO_CODE_ANALYSIS` Guard

The assembly dump in `DumpCode` includes IL annotation only when the tool is compiled without `NO_CODE_ANALYSIS`. When that macro is defined, the loop over `asmTexts` and `il_insns` is skipped, and only function signatures and field declarations are written to the `asm/` files [blutter/src/DartDumper.cpp:316-379]().

Sources: [blutter/src/DartDumper.cpp:288-387]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/DartDumper.cpp](blutter/src/DartDumper.cpp)
- [blutter/src/DartDumper.h](blutter/src/DartDumper.h)
- [blutter/src/DartField.cpp](blutter/src/DartField.cpp)
- [blutter/src/DartField.h](blutter/src/DartField.h)

</details>



Blutter generates an `ida_script/` directory in the output folder containing a Python script (`addNames.py`) and a C header file (`ida_dart_struct.h`). Together these enable IDA Pro to display Dart function names, typed structure overlays for the Dart thread and object pool registers, and per-entry comments on pool members.

The entry point is `DartDumper::Dump4Ida` in [blutter/src/DartDumper.cpp:85-150]().

## Overview

**Output files produced:**

| File | Description |
|------|-------------|
| `ida_script/addNames.py` | IDA Python script: names functions, imports structs, applies struct overlays |
| `ida_script/ida_dart_struct.h` | C typedef definitions for `DartThread` and `DartObjectPool` |

**What `addNames.py` does when run inside IDA Pro:**

1. Defines function boundaries for all Dart functions and stubs via `ida_funcs.add_func`.
2. Assigns names to each function entry point (and morphic check/miss variants) via `idaapi.set_name`.
3. Parses `ida_dart_struct.h` using `idaapi.idc_parse_types` to create `DartThread` and `DartObjectPool` structs.
4. Attaches pool entry comments to `DartObjectPool` struct members.
5. Scans every instruction across all non-internal functions and emits `idc.op_stroff` calls to annotate thread-register and pool-register memory operands with the appropriate struct.

**Pipeline diagram:**

```mermaid
flowchart TD
    D4I["DartDumper::Dump4Ida(outDir)"]
    DSH["DartDumper::DumpStructHeaderFile\n→ ida_dart_struct.h"]
    AS4I["DartDumper::applyStruct4Ida\n→ emits idc.op_stroff calls"]
    AddNames["addNames.py"]
    IDA["IDA Pro"]

    D4I -->|"writes"| AddNames
    D4I -->|"calls"| DSH
    DSH -->|"writes"| AddNames
    D4I -->|"calls"| AS4I
    AS4I -->|"appends to"| AddNames
    AddNames -->|"run inside"| IDA
```

Sources: [blutter/src/DartDumper.cpp:85-150](), [blutter/src/DartDumper.h:10-12]()

## `Dump4Ida`: Script Generation

`DartDumper::Dump4Ida` [blutter/src/DartDumper.cpp:85-150]() orchestrates the entire IDA output. It writes `addNames.py` in three stages:

**Stage 1 — Function and stub naming** [blutter/src/DartDumper.cpp:92-121]()

For each `DartFunction` in every library and class, it emits:
```
ida_funcs.add_func(ep, ep + size)
idaapi.set_name(ep, "lib_cls::name_hex")
```
For functions with morphic code, it additionally names the `_miss` and `_check` entry points via `dartFn->PayloadAddress()` and `dartFn->MonomorphicAddress()`.

For stubs, the name undergoes character substitution: `<` and `>` → `@`, `,` → `&`, space → `_`.

**Stage 2 — Struct definition** [blutter/src/DartDumper.cpp:126-143]()

The script embeds an inline `create_Dart_structs()` Python function that:
- Guards against re-creation with `idc.get_struc_id("DartThread")`.
- Calls `idaapi.idc_parse_types(hdr_file, idc.PT_FILE)` on `ida_dart_struct.h`.
- Imports `DartThread` and `DartObjectPool` into the IDB via `idc.import_type`.
- Iterates the `(offset, comment)` pairs returned by `DumpStructHeaderFile` to set member comments with `ida_struct.set_member_cmt`.

**Stage 3 — Struct application**

Calls `applyStruct4Ida(of)`, which appends per-instruction `idc.op_stroff` calls (see the [Structure Application](#structure-application) section).

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro (running addNames.py)"
    participant FS as "ida_dart_struct.h"

    IDA->>IDA: "ida_funcs.add_func / idaapi.set_name for all functions"
    IDA->>IDA: "idaapi.set_name for all stubs"
    IDA->>IDA: "create_Dart_structs()"
    IDA->>FS: "idaapi.idc_parse_types(hdr_file)"
    FS-->>IDA: "DartThread, DartObjectPool typedefs"
    IDA->>IDA: "idc.import_type DartThread / DartObjectPool"
    IDA->>IDA: "ida_struct.set_member_cmt for pool entries"
    IDA->>IDA: "idc.op_stroff for each THR / PP register access"
```

Sources: [blutter/src/DartDumper.cpp:85-150]()

## Function Naming: `getFunctionName4Ida`

`getFunctionName4Ida` [blutter/src/DartDumper.cpp:28-83]() converts a `DartFunction` into an IDA-safe name. The final name emitted into `addNames.py` is formatted as:

```
{lib_prefix}_{cls_prefix}::{name}_{address_hex}
```

### Transformation rules (applied in order)

1. **Anonymous closure** — returns `_anon_closure`.
2. **Extension method** — static `NORMAL` functions whose `Name()` contains `.` are treated as extensions. The prefix up to `.` is extracted; any `#` in that prefix (anonymous extension) is replaced with `@`.
3. **Operator lookup** — if the remaining name is a key in `OP_MAP`, returns `op_` + mapped value.
4. **Trailing suffix** — trailing `=` → `_assign`, `-` → `_neg`, `!` → `_not`.
5. **Kind dispatch**:
   - `CONSTRUCTOR` (non-static) → `ctor` or `ctor_{suffix}` for named constructors.
   - `CONSTRUCTOR` (static) → `factory_ctor` or `factory_ctor_{suffix}`.
   - `SETTER` → `set_{name}`.
   - `GETTER` → `get_{name}`.
   - All others → prefix + name.

### `OP_MAP` operator symbol table

`OP_MAP` is defined at [blutter/src/DartDumper.cpp:16-26]().

| Dart operator | IDA name suffix |
|---------------|-----------------|
| `==` | `op_eq` |
| `<` | `op_lt` |
| `>` | `op_gt` |
| `<=` | `op_lte` |
| `>=` | `op_gte` |
| `=` | `op_assign` |
| `[]` | `op_at` |
| `[]=` | `op_at_assign` |
| `++` | `op_increment` |
| `--` | `op_decrement` |
| `+` | `op_add` |
| `-` | `op_sub` |
| `*` | `op_mul` |
| `~/` | `op_div` |
| `/` | `op_divf` |
| `%` | `op_mod` |
| `&` | `op_LAnd` |
| `\|` | `op_LOr` |
| `^` | `op_xor` |
| `~` | `op_not` |
| `>>` | `op_shar` / `op_shr` |
| `<<` | `op_shal` |

### Name format examples

| Dart function kind | Example Dart name | IDA Pro name (inside `set_name`) |
|--------------------|-------------------|----------------------------------|
| Normal method | `calculate` | `pkg_MyClass::calculate_deadbeef` |
| Instance constructor | `MyClass` | `pkg_MyClass::ctor_deadbeef` |
| Named constructor | `MyClass.fromJson` | `pkg_MyClass::ctor_fromJson_deadbeef` |
| Factory constructor | `MyClass.create` | `pkg_MyClass::factory_ctor_create_deadbeef` |
| Getter | `value` | `pkg_MyClass::get_value_deadbeef` |
| Setter | `value=` | `pkg_MyClass::set_value_deadbeef` |
| Operator | `+` | `pkg_MyClass::op_add_deadbeef` |
| Anonymous closure | `<anonymous closure>` | `pkg_MyClass::_anon_closure_deadbeef` |
| Extension method | `SomeExt.doThing` | `pkg_MyClass::SomeExt.doThing_deadbeef` |

Sources: [blutter/src/DartDumper.cpp:16-83]()

## Struct Header File: `DumpStructHeaderFile`

`DartDumper::DumpStructHeaderFile` [blutter/src/DartDumper.cpp:152-229]() writes `ida_dart_struct.h`. It produces two C `typedef struct` definitions.

### `DartThread`

The struct is built by iterating from offset `0` to `GetThreadMaxOffset()` in steps of 8 bytes. For each offset, `GetThreadOffsetName(i)` is queried (see page 4.4 on `DartThreadInfo`). Named offsets use the canonical thread field name; unnamed offsets get a sequential `pad{n}` placeholder.

```
typedef struct DartThread {
    __int64 <named or padN>;
    ...
} DartThread;
```

The field names come from the macros `CACHED_CONSTANTS_LIST`, `RUNTIME_ENTRY_LIST`, etc., which populate `DartThreadInfo`'s offset map at runtime.

### `DartObjectPool`

The struct begins with two padding fields (`pad0`, `pad1`) and then enumerates pool entries **in reverse index order** using `dart::ObjectPool::OffsetFromIndex`. The offset stored is `OffsetFromIndex(i) + 1` to match the offset as it appears in compiled code (the Dart VM subtracts `kHeapObjectTag`).

Field name format per entry type:

| `EntryType` | Field name pattern |
|-------------|-------------------|
| `kTaggedObject` (UnlinkedCall, immediate target) | `UnlinkedCall_{offset}_{fn_addr}` |
| `kTaggedObject` (UnlinkedCall, tagged target) | `UnlinkedCall_{offset}_tagged_{target}` |
| `kTaggedObject` (other) | `Obj_{offset}` (comment added separately) |
| `kImmediate` | `IMM_{value}_{offset}` |
| `kNativeFunction` | `NativeFn_{value}_{offset}` |
| (other) | `RAW_{value}_{offset}` |

For `kTaggedObject` non-unlinked entries, the return value includes a `(offset, comment)` pair where the comment is the result of `ObjectToString(obj)`. These are used by `Dump4Ida` to emit `ida_struct.set_member_cmt` calls in `addNames.py`.

**`DumpStructHeaderFile` data flow:**

```mermaid
flowchart TD
    TMO["GetThreadMaxOffset()"]
    GTON["GetThreadOffsetName(offset)"]
    OP["app.GetObjectPool()"]
    POOL_ITER["iterate pool entries\n(reverse index order)"]
    HEADER["ida_dart_struct.h"]
    COMMENTS["vector<pair<offset,comment>>\nreturned to Dump4Ida"]

    TMO --> GTON
    GTON -->|"named field or padN"| HEADER
    OP --> POOL_ITER
    POOL_ITER -->|"field name per EntryType"| HEADER
    POOL_ITER -->|"kTaggedObject comment"| COMMENTS
    COMMENTS -->|"set_member_cmt calls\nin addNames.py"| HEADER
```

Sources: [blutter/src/DartDumper.cpp:152-229]()

## Structure Application: `applyStruct4Ida`

`DartDumper::applyStruct4Ida` [blutter/src/DartDumper.cpp:231-275]() appends struct-overlay commands to `addNames.py`. It processes every non-internal function using `Disassembler::Disasm`.

For each instruction, it inspects all operands. An operand qualifies if:
- Its type is `ARM64_OP_REG` and the register equals a target, **or**
- Its type is `ARM64_OP_MEM` and the base register equals a target.

The target registers are:
| Constant | Struct applied | IDA variable |
|----------|---------------|--------------|
| `CSREG_DART_THR` | `DartThread` | `thrs` |
| `CSREG_DART_PP` | `DartObjectPool` | `pps` |

For a matching operand at index `j` of instruction at `address`, the script emits:
```python
ida_ua.decode_insn(insn, <address>)
idc.op_stroff(insn, <j>, thrs_or_pps, 0)
```

This causes IDA Pro to display the struct field name in place of the raw offset for every thread-register and pool-register access in the application code.

**`applyStruct4Ida` instruction scan logic:**

```mermaid
flowchart TD
    FN["iterate non-internal DartFunctions"]
    DIS["Disassembler::Disasm(PayloadAddress, PayloadSize)"]
    OP["iterate operands of each insn"]
    REGCHK["extract register\n(ARM64_OP_REG or ARM64_OP_MEM.base)"]
    THR{"reg ==\nCSREG_DART_THR?"}
    PP{"reg ==\nCSREG_DART_PP?"}
    EMIT_THR["emit decode_insn + op_stroff(thrs)"]
    EMIT_PP["emit decode_insn + op_stroff(pps)"]

    FN --> DIS
    DIS --> OP
    OP --> REGCHK
    REGCHK --> THR
    REGCHK --> PP
    THR -->|"yes"| EMIT_THR
    PP -->|"yes"| EMIT_PP
```

Sources: [blutter/src/DartDumper.cpp:231-275]()

## Object Pool Comments

For `kTaggedObject` pool entries that are not `UnlinkedCall` objects, `DumpStructHeaderFile` calls `ObjectToString(obj)` [blutter/src/DartDumper.cpp:205-207]() to produce a human-readable description and collects the resulting `(offset, comment)` pairs.

`Dump4Ida` [blutter/src/DartDumper.cpp:140-142]() emits one `ida_struct.set_member_cmt` call per pair into the `create_Dart_structs()` block in `addNames.py`, attaching the comment to the corresponding `DartObjectPool` struct member.

`ObjectToString` handles a wide range of Dart object types including strings, integers, doubles, booleans, arrays, maps, sets, function references, closures, types, and user-defined instances. For user instances it delegates to `dumpInstance`, which traverses the inheritance hierarchy.

Sources: [blutter/src/DartDumper.cpp:126-144](), [blutter/src/DartDumper.cpp:392-681]()

## Example Workflow

1. Run Blutter with IDA Pro output enabled
   ```
   ./blutter_py.py path/to/libapp.so --ida-output output_dir
   ```

2. Open `libapp.so` in IDA Pro

3. Run the generated Python script in IDA Pro:
   ```python
   exec(open("output_dir/addNames.py").read())
   ```

4. The script will:
   - Define all Dart functions
   - Apply meaningful names
   - Import structure definitions
   - Apply structures to memory references
   - Add comments to object pool entries

5. Use IDA Pro's navigation and analysis features with enhanced Dart context

## Related Documentation

For information on other output formats generated by Blutter, see [Output Generation](#5).

For details on Frida script generation specifically, see [Frida Script Generation](#5.2).

---

# Page: Frida Script Generation

# Frida Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/FridaWriter.cpp](blutter/src/FridaWriter.cpp)
- [scripts/frida.template.js](scripts/frida.template.js)

</details>



This page documents how Blutter generates `blutter_frida.js`, a Frida instrumentation agent tailored to the specific Dart application being analyzed. The generator combines a static JavaScript template with class metadata extracted at analysis time. For context on the broader output pipeline (assembly dumps, IDA scripts), see [Output Generation](#5). For information on how class and field metadata is structured in the C++ object model, see [Dart Application Model](#4.3).

---

## Overview

The Frida agent is produced by `FridaWriter::Create` ([blutter/src/FridaWriter.cpp:11-159]()). Its job is to produce a single JavaScript file usable directly with Frida that can introspect live Dart heap objects at runtime in the target app.

The output file is assembled in two parts:

| Part | Source | Content |
|------|--------|---------|
| Template body | `scripts/frida.template.js` | Static runtime JS: pointer helpers, object readers, hooks |
| Appended metadata | `FridaWriter::Create` (C++) | CID constants + `Classes[]` array derived from the analyzed app |

**Figure 1: FridaWriter generation flow**

```mermaid
flowchart TD
    FW["FridaWriter::Create(filename)"]
    TMPL["scripts/frida.template.js\n(static template)"]
    DARTAPP["DartApp\n(app.classes[])"]
    COPY["filesystem::copy_file\n(overwrite_existing)"]
    APPEND["ofstream append\n(ios_base::app)"]
    CIDS["CID constants block\nClassIdTagPos, ClassIdTagMask,\nNumPredefinedCids, CidNull, CidSmi ..."]
    CLSARRAY["Classes[] array\nper-class metadata objects"]
    OUTPUT["blutter_frida.js"]

    FW --> COPY
    TMPL --> COPY
    COPY --> OUTPUT
    FW --> APPEND
    DARTAPP --> CIDS
    DARTAPP --> CLSARRAY
    CIDS --> APPEND
    CLSARRAY --> APPEND
    APPEND --> OUTPUT
```

Sources: [blutter/src/FridaWriter.cpp:11-16]()

---

## FridaWriter::Create

`FridaWriter::Create` ([blutter/src/FridaWriter.cpp:11-159]()) performs two sequential operations on the output file:

1. **Copy the template**: `std::filesystem::copy_file` writes `scripts/frida.template.js` to `filename`, overwriting if it exists.
2. **Append metadata**: Opens the same file in append mode and writes two blocks of JavaScript:
   - A set of named `const` declarations for class ID values.
   - A `const Classes = [...]` array indexed by class ID.

The template directory defaults to `"scripts"` but can be overridden at compile time via the `FRIDA_TEMPLATE_DIR` preprocessor define ([blutter/src/FridaWriter.cpp:7-9]()).

---

## Appended Metadata

### CID Constants

The first block of appended content declares JavaScript constants for all well-known Dart class IDs and tag layout values ([blutter/src/FridaWriter.cpp:17-41]()):

| JS Constant | Dart VM Source | Purpose |
|---|---|---|
| `ClassIdTagPos` | `kUntaggedObjectClassIdTagPos` | Bit position of CID in object tag word |
| `ClassIdTagMask` | `kClassIdTagSize` | Bitmask to extract CID from tag |
| `NumPredefinedCids` | `dart::kNumPredefinedCids` | Boundary between built-in and user classes |
| `CidObject` | `dart::kInstanceCid` | Base Object class |
| `CidNull` | `dart::kNullCid` | Null singleton |
| `CidSmi` | `dart::kSmiCid` | Small integer (unboxed) |
| `CidMint` | `dart::kMintCid` | Boxed 64-bit integer |
| `CidDouble` | `dart::kDoubleCid` | Boxed double |
| `CidBool` | `dart::kBoolCid` | Boolean |
| `CidString` | `dart::kOneByteStringCid` | Latin-1 string |
| `CidTwoByteString` | `dart::kTwoByteStringCid` | UTF-16 string |
| `CidArray` | `dart::kArrayCid` | Fixed-length List |
| `CidGrowableArray` | `dart::kGrowableObjectArrayCid` | Growable List |
| `CidSet` | `dart::kSetCid` | Set (LinkedHashBase) |
| `CidMap` | `dart::kMapCid` | Map (LinkedHashBase) |
| `CidClosure` | `dart::kClosureCid` | Closure |
| `CidUint8Array` … `CidInt64Array` | `dart::kTypedData*Cid` | Typed data arrays |

### Classes Array

The second block writes `const Classes = [...]`, an array where index equals class ID ([blutter/src/FridaWriter.cpp:43-158]()). Null slots are emitted for absent class IDs. Each non-null entry is a JavaScript object literal.

**Figure 2: Classes array entry structure by class category**

```mermaid
flowchart TD
    E["app.classes entry\n(DartClass*)"]
    NULL["null,"]
    PREDEF["id < kNumPredefinedCids\n(predefined class)"]
    USER["id >= kNumPredefinedCids\n(user-defined class)"]
    SWITCH["switch(dartCls->Id())"]

    E --> NULL
    E --> PREDEF
    E --> USER

    PREDEF --> SWITCH
    SWITCH --> BOOL["{id, name, valOffset}"]
    SWITCH --> MINT["{id, name, valOffset}"]
    SWITCH --> DOUBLE2["{id, name, valOffset}"]
    SWITCH --> STR["{id, name, lenOffset, dataOffset}"]
    SWITCH --> TWOSTR["{id, name, lenOffset, dataOffset}"]
    SWITCH --> ARR["{id, name, lenOffset, dataOffset, typeOffset}"]
    SWITCH --> GARR["{id, name, lenOffset, dataOffset, typeOffset}"]
    SWITCH --> SETT["{id, name, usedOffset, delOffset, dataOffset, typeOffset}"]
    SWITCH --> MAPP["{id, name, usedOffset, delOffset, dataOffset, typeOffset}"]
    SWITCH --> CLOS["{id, name, fnOffset, contextOffset, epOffset}"]
    SWITCH --> TYPED["{id, name, lenOffset, dataOffset}"]
    SWITCH --> INST["{id, name, size}"]
    SWITCH --> DEF["{id, name}"]

    USER --> USEROBJ["{id, name, fbitmap, sid, size, argOffset}"]
```

Sources: [blutter/src/FridaWriter.cpp:43-158]()

The fields emitted per user-defined class are:

| Field | C++ Source | Runtime Role |
|---|---|---|
| `id` | `dartCls->Id()` | Class ID, matches `getObjectCid()` result |
| `name` | `dartCls->Name()` | Human-readable class name for output |
| `fbitmap` | `dartCls->FieldBitmap()` | Bitmap indicating native (non-pointer) fields |
| `sid` | `dartCls->Parent()->Id()` | Superclass ID for hierarchy traversal |
| `size` | `dartCls->Size()` | Instance size in bytes |
| `argOffset` | `dartCls->TypeArgumentOffset()` | Offset of the type arguments slot |

Sources: [blutter/src/FridaWriter.cpp:148-155]()

---

## Template Runtime Logic

`scripts/frida.template.js` contains all the JavaScript runtime that executes inside Frida. It is not modified by the generator; the appended `Classes[]` array and CID constants are all it needs to operate.

### Initialization and libapp Loading

`tryLoadLibapp` ([scripts/frida.template.js:18-35]()) polls every 500 ms until `libapp.so` is loaded into the process. It tries both `Module.findBaseAddress` and `Process.findModuleByName` to handle different Frida API versions. Once the module is found, it calls `onLibappLoaded`.

`onLibappLoaded` ([scripts/frida.template.js:5-16]()) is intentionally left as a placeholder that the analyst fills in. The template attaches an `Interceptor` to a user-specified function offset (`fn_addr`), calls `init(this.context)` on first entry, and then calls `getTaggedObjectValue` on an argument pointer.

`init` ([scripts/frida.template.js:49-54]()) records the heap base address from register `x28` (`HeapAddressReg`). This only needs to run once; subsequent calls are no-ops because `HeapAddress !== 0`.

**Figure 3: Startup sequence in the agent**

```mermaid
sequenceDiagram
    participant F as "Frida runtime"
    participant TL as "tryLoadLibapp()"
    participant OLL as "onLibappLoaded()"
    participant INIT as "init(context)"
    participant GTV as "getTaggedObjectValue()"

    F->>TL: script loads
    TL-->>TL: Module.findBaseAddress('libapp.so')
    alt "libapp not yet loaded"
        TL->>TL: setTimeout(tryLoadLibapp, 500)
    else "libapp found"
        TL->>OLL: libapp = base address
        OLL->>F: Interceptor.attach(libapp.add(fn_addr), ...)
    end
    F->>INIT: onEnter fires
    INIT->>INIT: HeapAddress = context[x28].shl(32)
    INIT->>GTV: getTaggedObjectValue(objPtr)
```

Sources: [scripts/frida.template.js:5-54]()

### Compressed Pointer Decompression

The agent is written for `PointerCompressedEnabled = true` ([scripts/frida.template.js:38-44]()). All Dart heap pointers in AOT mode are 32-bit compressed values stored relative to a base address held in `x28`.

`decompressPointer` ([scripts/frida.template.js:278-285]()) reconstructs the full 64-bit pointer:

```
full_address = HeapAddress + (compressed_pointer as int32)
```

where `HeapAddress` is `x28 << 32` (the upper 32 bits of all heap addresses).

`isHeapObject` ([scripts/frida.template.js:261-263]()) checks whether a pointer is a heap object by testing the low bit. If the low bit is 0, the value is a Dart Smi (small integer stored as `value << 1`).

Sources: [scripts/frida.template.js:38-54](), [scripts/frida.template.js:261-285]()

### Object Inspection Dispatch

**Figure 4: Object value resolution call chain**

```mermaid
flowchart TD
    GTV["getTaggedObjectValue(tptr, depthLeft)"]
    ISSMI{"isHeapObject(tptr)?"}
    SMI["return [tptr, Classes[CidSmi], tptr.toInt32() >> 1]"]
    DECOMP["decompressPointer(tptr)"]
    GETCID["getObjectCid(ptr)\n(reads tag word, extracts CID bits)"]
    GOV["getObjectValue(ptr, cls, depthLeft)"]
    SWITCH{"cls.id switch"}

    GTV --> ISSMI
    ISSMI -- "no (Smi)" --> SMI
    ISSMI -- "yes (heap)" --> DECOMP
    DECOMP --> GETCID
    GETCID --> GOV
    GOV --> SWITCH

    SWITCH --> NULLRET["return null\n(CidNull)"]
    SWITCH --> GETBOOL["getDartBool(ptr, cls)"]
    SWITCH --> GETSTR["getDartString(ptr, cls)"]
    SWITCH --> GETMINT["getDartMint(ptr, cls)"]
    SWITCH --> GETDOUBLE["getDartDouble(ptr, cls)"]
    SWITCH --> GETARR["getDartArray(ptr, cls, depthLeft)"]
    SWITCH --> GETGARR["getDartGrowableArray(ptr, cls, depthLeft)"]
    SWITCH --> GETTYPED["getDartTypedArrayValues(...)"]
    SWITCH --> GETINST["getInstanceValue (user class)"]
```

`getTaggedObjectValue` ([scripts/frida.template.js:241-253]()) is the primary entry point for reading any Dart value. It handles Smi inline and delegates heap objects to `getObjectValue`.

`getObjectValue` ([scripts/frida.template.js:123-190]()) dispatches on `cls.id`. For predefined types it calls a dedicated reader. For user-defined classes (`id >= NumPredefinedCids`) it walks the superclass chain using `cls.sid` and calls `getInstanceValue` for each level.

Sources: [scripts/frida.template.js:123-253]()

### Per-Type Value Readers

| Function | CID(s) | Reads |
|---|---|---|
| `getDartBool` | `CidBool` | `uint8` at `cls.valOffset` |
| `getDartMint` | `CidMint` | `uint64` at `cls.valOffset` |
| `getDartDouble` | `CidDouble` | `double` at `cls.valOffset` |
| `getDartString` | `CidString` | UTF-8 at `cls.dataOffset`, length from `cls.lenOffset >> 1` |
| `getDartTwoByteString` | `CidTwoByteString` | UTF-16 at `cls.dataOffset` |
| `getDartArray` | `CidArray` | Compressed pointer array at `cls.dataOffset` |
| `getDartGrowableArray` | `CidGrowableArray` | Delegates to `getDartArray` via inner array pointer |
| `getDartTypedArrayValues` | `CidUint8Array` … `CidInt64Array` | Element-sized reads at `cls.dataOffset` |

All length fields are stored by the Dart VM as Smi values (shifted left by 1), so readers divide by 2 with `>> 1`.

Sources: [scripts/frida.template.js:56-114]()

### Instance Field Traversal

`getInstanceValue` ([scripts/frida.template.js:192-237]()) iterates over the byte range `[scls.size, cls.size)` — that is, the fields introduced by `cls` beyond what its superclass `scls` already covers.

For each slot it checks `isFieldNative` ([scripts/frida.template.js:116-119]()), which tests `cls.fbitmap`:

- **Native slot** (`fbitmap` bit set): reads a raw `uint64`. Heuristically determines whether to display as integer or double based on value range. Advances by `CompressedWordSize * 2` (native fields occupy two compressed-pointer slots under pointer compression).
- **Pointer slot**: reads a compressed pointer, calls `getTaggedObjectValue` recursively, and stores the result keyed as `off_<hex>!<ClassName>@<addr>`.
- **Type argument slot** (`offset == cls.argOffset`): skipped for now (noted as TODO).

Null fields are suppressed unless the global `ShowNullField` constant is `true` ([scripts/frida.template.js:1]()).

The superclass chain in `getObjectValue` ([scripts/frida.template.js:173-189]()) builds a `parents[]` stack via repeated `Classes[cls.sid]` lookups, stopping at `CidObject`. It then processes from root superclass down to the actual class, storing each level's fields under the key `parent!<ClassName>`.

Sources: [scripts/frida.template.js:1](), [scripts/frida.template.js:116-119](), [scripts/frida.template.js:172-237]()

---

## Output File Structure

**Figure 5: Layout of the generated blutter_frida.js**

```mermaid
block-beta
    columns 1
    block:TMPL["scripts/frida.template.js contents"]
        A["tryLoadLibapp() + onLibappLoaded() stub"]
        B["init(), HeapAddress, decompressPointer()"]
        C["getDartBool/Mint/Double/String/Array/..."]
        D["getObjectValue(), getInstanceValue(), getTaggedObjectValue()"]
        E["getArg(), isHeapObject(), getObjectTag(), getObjectCid()"]
    end
    block:GEN["Appended by FridaWriter::Create"]
        F["const ClassIdTagPos = ...;"]
        G["const ClassIdTagMask = ...;"]
        H["const NumPredefinedCids = ...; const CidNull = ...; ... (all CID consts)"]
        I["const Classes = [ null, ..., {id,name,fbitmap,sid,size,argOffset}, ... ];"]
    end
```

Sources: [scripts/frida.template.js:1-286](), [blutter/src/FridaWriter.cpp:11-159]()

---

## Analyst Workflow

The generated `blutter_frida.js` is ready to load with Frida immediately, but requires one manual edit before it is functional:

1. **Find a target function address** in the `asm/` output or via `blutter_frida.js`'s companion IDA script (see [IDA Pro Integration](#5.1)).
2. **Edit `onLibappLoaded`**: remove the placeholder `xxx(...)` call and set `fn_addr` to the offset of the function to hook.
3. **Load with Frida**: `frida -U -l blutter_frida.js -f com.example.app`

At runtime the agent:
- Waits for `libapp.so` to appear.
- Attaches to the specified offset.
- On the first call, captures `x28` as the heap base for pointer decompression.
- Reads and JSON-serializes the Dart object passed as argument 0 to the console.

Sources: [scripts/frida.template.js:5-16](), [scripts/frida.template.js:18-36]()

---

# Page: Assembly and Object Dump Output

# Assembly and Object Dump Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.h](blutter/src/CodeAnalyzer.h)
- [blutter/src/DartDumper.cpp](blutter/src/DartDumper.cpp)

</details>



This page covers the three text-output functions produced by `DartDumper`: the annotated assembly listings in `asm/`, the object pool dump in `pp.txt`, and the object graph dump in `objs.txt`. For the IDA Pro integration output (also written by `DartDumper`), see [5.1](#5.1). For the Frida agent output, see [5.2](#5.2).

All three functions are implemented in [blutter/src/DartDumper.cpp]().

---

## Output File Summary

| Function | Output | Contents |
|---|---|---|
| `DartDumper::DumpCode` | `asm/<library>/<class>.asm` | Annotated ARM64 assembly interleaved with IL |
| `DartDumper::DumpObjectPool` | `pp.txt` | One line per object pool entry |
| `DartDumper::DumpObjects` | `objs.txt` | Full recursive dump of user-class instances |

---

## DumpCode — Annotated Assembly Files

`DartDumper::DumpCode` [blutter/src/DartDumper.cpp:288-387]() generates one file per non-internal Dart library under the `asm/` output directory. The path for each library's file is produced by `DartLibrary::CreatePath`.

### Structure of each file

Each library file is structured as:

```
<library comment header>

class <ClassName> {
  <field declarations>

  <function head>
    // <IL instruction>
    //     <addr>: <mnemonic> <operands>  ; <annotation>
    ...
  <function foot>
}
```

Class and function headers and footers are printed by `DartClass::PrintHead`, `DartClass::PrintFoot`, `DartFunction::PrintHead`, and `DartFunction::PrintFoot`. Fields are printed by `DartField::Print`.

### Assembly and IL interleaving

When code analysis is enabled (i.e., not compiled with `NO_CODE_ANALYSIS`), the function body is printed by iterating two parallel sequences from `AnalyzedFnData`:

- `asmTexts` — from `dartFn->GetAnalyzedData()->asmTexts.Data()`, a `vector<AsmText>`
- `il_insns` — from `dartFn->GetAnalyzedData()->il_insns`, a `vector<unique_ptr<ILInstr>>`

The loop advances both iterators together. When an IL instruction's `Start()` address equals the current `AsmText::addr`, the IL instruction's `ToString()` is printed first. `AddrRange` tracks the span of a multi-instruction IL node so that its continuation lines are indented with four extra spaces.

**Annotation resolution** — each `AsmText` carries a `dataType` field that drives the inline comment (the `extra` string appended after `;`):

| `AsmText::dataType` | Annotation source | Output format |
|---|---|---|
| `ThreadOffset` | `GetThreadOffsetName(asmText.threadOffset)` | `THR::<name>` |
| `PoolOffset` | `getPoolObjectDescription(asmText.poolOffset)` | `[pp+<off>] <description>` |
| `Boolean` | `asmText.boolVal` | `true` or `false` |
| `Call` | `app.GetFunction(asmText.callAddress)` | `<fullName> -> <retType> (size=<n>)` |

Sources: [blutter/src/DartDumper.cpp:288-387](), [blutter/src/CodeAnalyzer.h:10-28]()

---

**Diagram: DumpCode data flow**

```mermaid
flowchart TD
    DumpCode["DartDumper::DumpCode(out_dir)"]
    LibLoop["for each non-internal DartLibrary"]
    ClsLoop["for each DartClass"]
    FnLoop["for each DartFunction"]
    PrintHead["dartFn->PrintHead(of)"]
    AsmTexts["asmTexts from AnalyzedFnData"]
    ILInsns["il_insns from AnalyzedFnData"]
    AsmIter["iterate AsmText entries"]
    ILMatch["ILInstr::Start() == AsmText::addr?"]
    PrintIL["print ILInstr::ToString()"]
    Annotate["resolve extra annotation\n(ThreadOffset / PoolOffset / Boolean / Call)"]
    PrintAsm["print addr: mnemonic operands ; extra"]
    PrintFoot["dartFn->PrintFoot(of)"]

    DumpCode --> LibLoop --> ClsLoop --> FnLoop
    FnLoop --> PrintHead
    PrintHead --> AsmTexts
    PrintHead --> ILInsns
    AsmTexts --> AsmIter
    ILInsns --> AsmIter
    AsmIter --> ILMatch
    ILMatch -->|"yes"| PrintIL --> Annotate
    ILMatch -->|"no"| Annotate
    Annotate --> PrintAsm --> AsmIter
    PrintAsm --> PrintFoot
```

Sources: [blutter/src/DartDumper.cpp:288-387]()

---

## DumpObjectPool — pp.txt

`DartDumper::DumpObjectPool` [blutter/src/DartDumper.cpp:843-862]() writes one line per pool entry to the output file.

It first records the pool's heap offset, then iterates from index `0` to `pool.Length() - 1`. For each entry it computes the pool offset as `dart::ObjectPool::OffsetFromIndex(i)` and passes `offset + 1` to `getPoolObjectDescription`. The `+1` adjustment makes the offset match the offset embedded in compiled code, since Dart code accesses the object pool without subtracting `kHeapObjectTag`.

UnlinkedCall entries occupy two consecutive pool slots. When one is detected, the loop skips the next entry (`i++`).

### getPoolObjectDescription

`getPoolObjectDescription` [blutter/src/DartDumper.cpp:792-841]() formats a single pool entry by dispatching on `dart::ObjectPool::EntryType`:

| `EntryType` | Output format |
|---|---|
| `kTaggedObject` (normal) | `[pp+<off>] <ObjectToString result>` |
| `kTaggedObject` (UnlinkedCall + `kImmediate` target) | `[pp+<off>] UnlinkedCall: <addr> - <fullName>` |
| `kTaggedObject` (UnlinkedCall + `kTaggedObject` target) | `[pp+<off>] UnlinkedCall: <ObjectToString>` |
| `kImmediate` (integer) | `[pp+<off>] IMM: <hex>` |
| `kImmediate` (float-like) | `[pp+<off>] IMM: double(<val>) from <hex>` |
| `kNativeFunction` | `[pp+<off>] NativeFn: <symbol> at <addr>` |

Native function names are resolved at dump time through `dart::NativeSymbolResolver::LookupSymbolName`.

Sources: [blutter/src/DartDumper.cpp:792-862]()

---

## DumpObjects — objs.txt

`DartDumper::DumpObjects` [blutter/src/DartDumper.cpp:864-876]() produces a full recursive text representation of every user-class instance encountered during the run. It iterates the static `knownObjectPtrs` set [blutter/src/DartDumper.cpp:390]() and calls `dumpInstance` for each pointer with `simpleForm=false` and `nestedObj=true`.

### Population of knownObjectPtrs

`knownObjectPtrs` is populated inside `ObjectToString` [blutter/src/DartDumper.cpp:679]() whenever an object whose class id is ≥ `dart::kNumPredefinedCids` (i.e., a user-defined class) is formatted. This means every user-class instance encountered while formatting pool objects, array contents, map entries, etc., is recorded and will appear in `objs.txt`.

### ObjectToString

`ObjectToString` [blutter/src/DartDumper.cpp:392-681]() is the central dispatcher. It formats a `dart::Object` as a human-readable string. The `simpleForm` flag suppresses verbose nesting; the `depth` parameter controls indentation for recursive calls.

**Diagram: ObjectToString dispatch**

```mermaid
flowchart TD
    OTS["ObjectToString(obj, simpleForm, nestedObj, depth)"]
    IsString["obj.IsString()"]
    IsTypedData["obj.IsTypedData()"]
    SwitchCid["switch obj.GetClassId()"]

    KSmi["kSmiCid → Smi: 0x..."]
    KMint["kMintCid → Mint: 0x..."]
    KDouble["kDoubleCid → Double: ..."]
    KBool["kBoolCid → true/false"]
    KNull["kNullCid → Null"]
    KSentinel["kSentinelCid → Sentinel"]
    KFunction["kFunctionCid → Function/AnonymousClosure"]
    KClosure["kClosureCid → closure.ToCString()"]
    KCode["kCodeCid → Stub/Code"]
    KArray["kArrayCid/kImmutableArrayCid → List[...]"]
    KMap["kConstMapCid → Map{...}"]
    KSet["kConstSetCid → Set{...}"]
    KTypeArgs["kTypeArgumentsCid → TypeArguments: ..."]
    KType["kTypeCid → Type: ..."]
    KFnType["kFunctionTypeCid → FunctionType: ..."]
    KField["kFieldCid → field + offset"]
    KRecord["kRecordCid → Record(...)"]
    UserInst["cid >= kNumPredefinedCids → dumpInstance()"]

    OTS --> IsString
    IsString -->|"yes"| ReturnQuote["return quoted string"]
    IsString -->|"no"| IsTypedData
    IsTypedData -->|"yes"| ReturnTypedData["return TypedData([...])"]
    IsTypedData -->|"no"| SwitchCid
    SwitchCid --> KSmi & KMint & KDouble & KBool & KNull & KSentinel
    SwitchCid --> KFunction & KClosure & KCode
    SwitchCid --> KArray & KMap & KSet
    SwitchCid --> KTypeArgs & KType & KFnType & KField & KRecord
    SwitchCid --> UserInst
```

Sources: [blutter/src/DartDumper.cpp:392-681]()

---

### dumpInstance

`dumpInstance` [blutter/src/DartDumper.cpp:683-734]() formats a user-defined class instance recursively.

**Process:**
1. Look up the `DartClass` by `obj.GetClassId()`.
2. Resolve the dynamic type via `app.typeDb->FindOrAdd(*dartCls, dart::Instance::Cast(obj))` to get a `DartType*`.
3. If `simpleForm` is set or `depth > 0` with `nestedObj=false`, return a short `Obj!<type>@<ptr>` token.
4. Otherwise, traverse the parent class chain up to (but not including) `dart::kInstanceCid`, collecting a `parents` vector.
5. Iterate parents in reverse (outermost first), printing each parent's fields inside a `Super!<ClassName>: { ... }` block using `dumpInstanceFields`.
6. Print the current class's own fields using `dumpInstanceFields`.

### dumpInstanceFields

`dumpInstanceFields` [blutter/src/DartDumper.cpp:736-790]() iterates memory slots from `offset` up to `dartCls.Size()`, stepping by `dart::kCompressedWordSize`.

It uses `dartCls.UnboxedFieldsBitmap()` to classify each slot:

| Bitmap bit | Interpretation |
|---|---|
| Set | Unboxed integer or double — formatted as `off_<hex>: int(<hex>)` or `off_<hex>: double(<val>)` |
| Clear (at `TypeArgumentsOffset`) | Skipped (type argument slot) |
| Clear (other) | Compressed object pointer — decompressed with `p->Decompress(app.heap_base())` then passed to `ObjectToString` |

Null or zero-valued pointer slots are omitted from the output.

---

**Diagram: dumpInstance call graph**

```mermaid
flowchart TD
    DumpObjects["DartDumper::DumpObjects(filename)"]
    KnownPtrs["iterate knownObjectPtrs"]
    DI["dumpInstance(obj, simpleForm, nestedObj, depth)"]
    TypeDb["app.typeDb->FindOrAdd(dartCls, instance)"]
    ParentChain["build parents[] up to kInstanceCid"]
    ParentFields["dumpInstanceFields(obj, *parent, ptr, offset, ...)"]
    OwnFields["dumpInstanceFields(obj, *dartCls, ptr, offset, ...)"]
    DIF["dumpInstanceFields(obj, dartCls, ptr, offset, ...)"]
    BitmapCheck["dartCls.UnboxedFieldsBitmap().Get(slot)"]
    UnboxedSlot["format as int or double"]
    PtrSlot["Decompress → ObjectToString (recursive)"]

    DumpObjects --> KnownPtrs --> DI
    DI --> TypeDb
    DI --> ParentChain
    ParentChain --> ParentFields --> DIF
    DI --> OwnFields --> DIF
    DIF --> BitmapCheck
    BitmapCheck -->|"set"| UnboxedSlot
    BitmapCheck -->|"clear"| PtrSlot
    PtrSlot -->|"user class"| DI
```

Sources: [blutter/src/DartDumper.cpp:683-790](), [blutter/src/DartDumper.cpp:864-876]()

---

## Key Relationships Between the Three Outputs

The three output functions share the same `ObjectToString` / `getPoolObjectDescription` infrastructure and are coupled through `knownObjectPtrs`:

```mermaid
flowchart LR
    DC["DartDumper::DumpCode()"]
    DOP["DartDumper::DumpObjectPool()"]
    DOB["DartDumper::DumpObjects()"]
    GPOD["getPoolObjectDescription()"]
    OTS["ObjectToString()"]
    DI["dumpInstance()"]
    DIF["dumpInstanceFields()"]
    KOP["knownObjectPtrs (static set)"]

    DC -->|"AsmText::PoolOffset"| GPOD
    DOP --> GPOD
    GPOD --> OTS
    OTS --> DI
    DI --> DIF
    DIF -->|"user class ptr"| OTS
    OTS -->|"cid >= kNumPredefinedCids"| KOP
    KOP -->|"iterated by"| DOB
    DOB --> DI
```

Sources: [blutter/src/DartDumper.cpp:288-387](), [blutter/src/DartDumper.cpp:792-876]()

---

## AsmText Data Type Reference

The `AsmText` struct [blutter/src/CodeAnalyzer.h:10-28]() carries the decoded annotation type and its associated value. The union fields map directly to the annotation strings produced by `DumpCode`:

| `AsmText::DataType` | Union field used | Resolved by | Example output |
|---|---|---|---|
| `None` | — | — | *(no annotation)* |
| `ThreadOffset` | `threadOffset` | `GetThreadOffsetName` | `THR::stack_limit_` |
| `PoolOffset` | `poolOffset` | `getPoolObjectDescription` | `[pp+0x1f] String: "foo"` |
| `Boolean` | `boolVal` | literal | `true` |
| `Call` | `callAddress` | `app.GetFunction` | `pkg.Foo::bar -> String (size=0x18)` |

Sources: [blutter/src/CodeAnalyzer.h:10-28](), [blutter/src/DartDumper.cpp:324-376]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/src/pch.h](blutter/src/pch.h)

</details>



This guide is a practical reference for contributors covering the repository layout, development build workflows, and how to extend or debug the tool.

- For usage instructions, see page 1.2.
- For system architecture details, see page 2.
- For Dart SDK version compatibility details, see page 6.1.
- For adding new analysis patterns, see page 6.2.
- For troubleshooting common failures, see page 6.3.

## Development Environment Setup

Blutter requires C++20, specifically the `<format>` library. Requirements vary by platform:

| Platform | Compiler | Required Version | System Packages |
|----------|----------|------------------|-----------------|
| Linux (Debian/Ubuntu) | GCC | ≥ 13 | `cmake ninja-build pkg-config libicu-dev libcapstone-dev` |
| Windows | MSVC | Latest | Visual Studio "Desktop development with C++" + "C++ CMake tools" |
| macOS Sequoia | Clang (XCode) | Latest | `cmake ninja pkg-config icu4c capstone` (via brew) |
| macOS Ventura/Sonoma | Clang | ≥ 16 | `llvm@16 cmake ninja pkg-config icu4c capstone` (via brew) |

All platforms also require Python 3 with `pyelftools` and `requests`.

> **Note (Linux):** Use only Debian/Ubuntu versions that ship `gcc>=13` from their main repository. Ported GCC on older distributions does not work.

Sources: [README.md:10-50]()

## Repository Layout

**Top-level directory map:**

| Directory | Purpose | Deletable? |
|-----------|---------|------------|
| `bin/` | Cached Blutter executables (`blutter_dartvm<ver>_<os>_<arch>`) | No |
| `blutter/` | C++ source code and `CMakeLists.txt` | No |
| `build/` | CMake build artifacts | Yes |
| `dartsdk/` | Sparse Dart SDK git checkout | Yes |
| `external/` | Windows-only third-party libs (capstone, icu) | No |
| `packages/` | Built static Dart VM libraries | No |
| `scripts/` | Python build orchestration scripts | No |

**Diagram: Repository Files to Code Entities**

```mermaid
graph TD
    subgraph "scripts/"
        BP["blutter.py"]
        EDI["extract_dart_info.py"]
        DFB["dartvm_fetch_build.py"]
        SRCLIST["dartvm_create_srclist.py"]
        VERFILE["dartvm_make_version.py"]
        INITWIN["init_env_win.py"]
    end

    subgraph "blutter/"
        BCMAKE["blutter/CMakeLists.txt"]
        PCH["blutter/src/pch.h"]
        MAIN["blutter/src/main.cpp"]
        DARTAPP["blutter/src/DartApp.cpp"]
        CA["blutter/src/CodeAnalyzer.cpp"]
        DD["blutter/src/DartDumper.cpp"]
        FW["blutter/src/FridaWriter.cpp"]
        SRCLST["blutter/sourcelist.cmake"]
    end

    subgraph "scripts/ (templates)"
        SCMAKE["scripts/CMakeLists.txt"]
        FRIDA_TPL["scripts/frida.template.js"]
    end

    BP --> EDI
    BP --> DFB
    DFB --> SRCLIST
    DFB --> VERFILE
    SRCLIST --> SRCLST
    SCMAKE --> BCMAKE
    BCMAKE --> MAIN
    MAIN --> DARTAPP
    MAIN --> CA
    MAIN --> DD
    MAIN --> FW
    PCH --> DARTAPP
    PCH --> CA
    FRIDA_TPL --> FW
```

Sources: [README.md:65-80](), [blutter/CMakeLists.txt:1-116]()

## Development Build Workflows

### Standard Build

`blutter.py` orchestrates the full pipeline: it detects the Dart version from `libflutter.so`, checks the `bin/` cache, and if necessary clones and compiles the matching Dart SDK before building and running the Blutter executable.

**Diagram: `blutter.py` Development Build Flow**

```mermaid
flowchart TD
    A["python3 blutter.py path/to/arm64-v8a outdir"] --> B["extract_dart_info.py\ndetect version from libapp.so + libflutter.so"]
    B --> C{"bin/ cache hit?"}
    C -- "Yes" --> G["invoke blutter_dartvm{ver}_{os}_{arch}"]
    C -- "No" --> D["dartvm_fetch_build.py\ncheckout_dart()"]
    D --> E["dartvm_create_srclist.py\n→ sourcelist.cmake"]
    E --> F["cmake + ninja\n→ packages/ static lib\n→ blutter/CMakeLists.txt\n→ bin/blutter_dartvm{ver}_{os}_{arch}"]
    F --> G
    G --> H["asm/ objs.txt pp.txt blutter_frida.js"]
```

Sources: [README.md:44-56](), [blutter/CMakeLists.txt:11-13]()

### Force Rebuild

After pulling updates, force a rebuild of the Blutter executable:

```
python3 blutter.py path/to/arm64-v8a out_dir --rebuild
```

Sources: [README.md:52-56]()

### Visual Studio Solution (Windows Development)

On Windows, generate a `.sln` file to enable full debugger support for the C++ tool inside Visual Studio:

```
python blutter.py path\to\lib\arm64-v8a build\vs --vs-sln
```

When the CMake generator detects `Visual Studio`, `blutter/CMakeLists.txt` sets the startup project and debugger command arguments, and enables the `SEMIDBG` define so that `ASSERT` works against the release-mode Dart VM library.

The relevant CMake block is at [blutter/CMakeLists.txt:58-63]().

Sources: [README.md:75-79](), [blutter/CMakeLists.txt:50-76]()

### Compile-Time Feature Flags

`blutter/CMakeLists.txt` passes several `-D` defines that control which code paths are compiled. These are set based on the detected Dart version:

| Define | Effect |
|--------|--------|
| `OLD_MAP_SET_NAME` | Alias `Map`/`Set` to `LinkedHashMap`/`LinkedHashSet` in older SDKs |
| `OLD_MAP_NO_IMMUTABLE` | Also alias `ConstMap`/`ConstSet` for SDKs without immutable variants |
| `HAS_TYPE_REF` | Enable `DartTypeRef` handling |
| `HAS_RECORD_TYPE` | Enable `DartRecordType` handling |
| `NO_INIT_LATE_STATIC_FIELD` | Alias `InitLateStaticFieldStub` → `InitStaticFieldStub` |
| `NO_CODE_ANALYSIS` | Exclude the entire `CodeAnalyzer` module |
| `UNIFORM_INTEGER_ACCESS` | Use `obj.Value()` instead of `obj.value()` for Dart 3.6+ |
| `SEMIDBG` | Re-enable `ASSERT` macro in release+debug builds |

These defines are consumed by compatibility macros in [blutter/src/pch.h:40-113]().

For full details on version compatibility, see page 6.1.

Sources: [blutter/CMakeLists.txt:80-110](), [blutter/src/pch.h:40-113]()

## Extending the Tool

For a step-by-step guide to adding new ARM64 analysis patterns — including writing matcher functions, defining new `ILKind` values, and registering them in `FunctionAnalyzer` — see page 6.2.

For Dart SDK version compatibility mechanisms (`pch.h` macros, CMake feature flags, and version-specific patches in `dartvm_fetch_build.py`), see page 6.1.

## Contributing to Blutter

### Development Workflow

**Diagram: Contributor cycle — scripts and flags involved**

```mermaid
flowchart LR
    A["1. Setup environment\n(platform packages)"] --> B["2. Create feature branch"]
    B --> C["3. Implement changes\n(blutter/src/*.cpp)"]
    C --> D["4. python3 blutter.py ... --rebuild\nor use --vs-sln on Windows"]
    D --> E["5. Test with a sample\nlibapp.so"]
    E -- "Fails" --> C
    E -- "Passes" --> F["6. Submit Pull Request"]
```

Sources: [README.md:52-56](), [README.md:75-79]()

### Key Extension Points

| Component | Primary Files | Extension Area |
|-----------|--------------|----------------|
| `CodeAnalyzer` / `FunctionAnalyzer` | `blutter/src/CodeAnalyzer.cpp` | ARM64 pattern matching (see page 6.2) |
| `ILInstr` hierarchy | `blutter/src/il.h` | New IL instruction kinds |
| `DartDumper` | `blutter/src/DartDumper.cpp` | New output formats |
| `FridaWriter` | `blutter/src/FridaWriter.cpp` | Frida agent enhancements |
| `pch.h` + `CMakeLists.txt` | `blutter/src/pch.h`, `blutter/CMakeLists.txt` | Dart version compatibility (see page 6.1) |

Sources: [README.md:81-91](), [blutter/CMakeLists.txt:1-116]()

## Adding New Features

Key areas for enhancement, as outlined in the TODO section:

### Code Analysis Improvements

```mermaid
graph LR
    code["Code Analysis"] --> func_args["Function arguments\nand return types"]
    code --> patterns["Code pattern\npseudocode generation"]
    code --> obfuscation["Obfuscated app\nsupport"]
```

### Output Generation Enhancements

```mermaid
graph LR
    output["Output System"] --> frida["Better Frida Scripts"]
    frida --> internal["More internal classes"]
    frida --> modification["Object modification"]
    output --> ios["iOS Binary Support"]
    output --> pkg["Direct APK/IPA Input"]
```

Sources: [README.md:81-91]()

## Troubleshooting Development Issues

Common issues and solutions:

| Issue | Possible Solution |
|-------|-------------------|
| Build fails with compiler errors | Ensure you have the correct compiler version (g++>=13, Clang>=16) |
| Dart VM compatibility issues | Check `pch.h` for version-specific macros that may need updating |
| Windows build errors | Use "x64 Native Tools Command Prompt" and run `init_env_win.py` |
| New Dart version not working | Update `dartvm_fetch_build.py` to support the new version |

For Linux users, ensure you're using a distribution with gcc>=13 in its main repository. Using ported gcc versions on older distributions is not supported.

Sources: [README.md:16-19](), [pch.h:9-115]()

## License and Contribution Policy

Blutter is released under the MIT License, which allows for modification and redistribution with minimal restrictions. All contributions should maintain compatibility with this license.

Sources: [LICENSE:1-22]()

---

# Page: Dart SDK Version Compatibility

# Dart SDK Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/src/pch.h](blutter/src/pch.h)
- [dartvm_fetch_build.py](dartvm_fetch_build.py)

</details>



This page describes the mechanisms Blutter uses to remain compatible across multiple Dart SDK versions. It covers compile-time preprocessor flags defined in `blutter/CMakeLists.txt`, the compatibility shims they activate in `blutter/src/pch.h`, and the source-level patches applied to the checked-out Dart SDK by `dartvm_fetch_build.py`. For how these flags are passed into the CMake invocation at build time, see [2.2](#2.2). For the Python orchestration that detects the version and drives the build, see [2.3](#2.3).

---

## Compile-Time Compatibility Flags

The file `blutter/CMakeLists.txt` accumulates a list of preprocessor `defines` and passes them to the compiler via `target_compile_definitions`. Each flag guards a region of the C++ source that is incompatible with some Dart SDK versions.

[blutter/CMakeLists.txt:80-110]()

The flags are additive — only those set on the CMake command line are propagated. The table below summarises every flag, what changed in the Dart SDK that motivated it, and which source files consume it.

| CMake Flag | Macro in C++ | Dart SDK Change | Primary Consumer |
|---|---|---|---|
| `OLD_MAP_SET_NAME` | `OLD_MAP_SET_NAME` | `LinkedHashMap`/`Set` renamed to `Map`/`Set` | `pch.h` type aliases |
| `OLD_MAP_NO_IMMUTABLE` | `OLD_MAP_NO_IMMUTABLE` | `ImmutableLinkedHashMap`/`Set` did not yet exist | `pch.h` `ConstMap`/`ConstSet` aliases |
| `NO_LAST_INTERNAL_ONLY_CID` | `NO_LAST_INTERNAL_ONLY_CID` | `kLastInternalOnlyCid` not yet defined | `pch.h` fallback constant |
| `HAS_SHARED_CLASS_TABLE` | `HAS_SHARED_CLASS_TABLE` | Shared class table introduced | Class table loading code |
| `HAS_TYPE_REF` | `HAS_TYPE_REF` | `TypeRef` type present in VM | Type system code |
| `HAS_RECORD_TYPE` | `HAS_RECORD_TYPE` | Record type introduced | Type system code |
| `NO_INIT_LATE_STATIC_FIELD` | `NO_INIT_LATE_STATIC_FIELD` | `InitLateStaticFieldStub` not yet present (pre-Dart 2.16) | `pch.h` stub alias |
| `NO_METHOD_EXTRACTOR_STUB` | `NO_METHOD_EXTRACTOR_STUB` | `MethodExtractor` stub absent in older SDKs | Stub loading code |
| `UNIFORM_INTEGER_ACCESS` | `UNIFORM_INTEGER_ACCESS` | `dart::Mint::value()` → `Value()` and `BitField` API refactor (≈Dart 3.6) | `pch.h` accessor macros |
| `NO_CODE_ANALYSIS` | `NO_CODE_ANALYSIS` | Feature gate, not a Dart SDK change | Compile-time exclusion of analysis module |

Sources: [blutter/CMakeLists.txt:80-110]()

---

## Compatibility Shims in `pch.h`

`blutter/src/pch.h` is the precompiled header included by every translation unit. It translates the above flags into type aliases, constants, and function-like macros that the rest of the codebase uses without version-specific `#ifdef` blocks scattered throughout.

**Diagram: Flag → Shim → Canonical Name**

```mermaid
flowchart LR
    subgraph "CMake Flags"
        F1["OLD_MAP_SET_NAME"]
        F2["OLD_MAP_NO_IMMUTABLE"]
        F3["NO_LAST_INTERNAL_ONLY_CID"]
        F4["NO_INIT_LATE_STATIC_FIELD"]
        F5["UNIFORM_INTEGER_ACCESS"]
        F6["CACHED_FUNCTION_ENTRY_POINTS_LIST\n(auto-detected from VM headers)"]
    end

    subgraph "pch.h Shims"
        S1["dart::Map = LinkedHashMap\ndart::Set = LinkedHashSet\nClassIdX::kMapCid etc."]
        S2["dart::ConstMap = LinkedHashMap\ndart::ConstSet = LinkedHashSet\nkConstMapCid = kLinkedHashMapCid"]
        S3["dart::kLastInternalOnlyCid\n= kUnwindErrorCid"]
        S4["InitLateStaticFieldStub\n= InitStaticFieldStub\nInitLateFinalStaticFieldStub\n= InitStaticFieldStub"]
        S5["MintValue(obj) = obj.Value()\nkUntaggedObjectClassIdTagPos\n= ClassIdTag::shift()\nDartGetRecordType(r)\n= r.GetRecordType(kUserVisibleType)"]
        S6["HAS_INIT_ASYNC = 1"]
    end

    F1 --> S1
    F2 --> S2
    F3 --> S3
    F4 --> S4
    F5 --> S5
    F6 --> S6
```

Sources: [blutter/src/pch.h:40-113]()

### Map and Set naming (`OLD_MAP_SET_NAME`, `OLD_MAP_NO_IMMUTABLE`)

When `OLD_MAP_SET_NAME` is defined, `pch.h` introduces `using` declarations in the `dart` namespace so that newer-style names (`dart::Map`, `dart::Set`) resolve to their older equivalents (`dart::LinkedHashMap`, `dart::LinkedHashSet`). An inner `ClassIdX` enum maps `kMapCid`/`kSetCid` to `kLinkedHashMapCid`/`kLinkedHashSetCid`.

When the additional flag `OLD_MAP_NO_IMMUTABLE` is also defined, `ConstMap` and `ConstSet` also resolve to the non-immutable linked hash variants, because `ImmutableLinkedHashMap` and `ImmutableLinkedHashSet` did not exist yet in that SDK range.

[blutter/src/pch.h:40-63]()

### Missing `kLastInternalOnlyCid` (`NO_LAST_INTERNAL_ONLY_CID`)

Older Dart VMs did not expose `kLastInternalOnlyCid`. When this flag is set, `pch.h` defines the constant as `kUnwindErrorCid`, which was the last internal CID in those SDK versions.

[blutter/src/pch.h:66-70]()

### Late static field stubs (`NO_INIT_LATE_STATIC_FIELD`)

`InitLateStaticFieldStub` and `InitLateFinalStaticFieldStub` were introduced around Dart 2.16. For earlier SDKs, both are aliased to `InitStaticFieldStub` so the analysis code can reference a single name unconditionally.

[blutter/src/pch.h:91-94]()

### Async/await detection (`HAS_INIT_ASYNC`)

`HAS_INIT_ASYNC` is not passed from CMake — it is derived automatically. If the VM headers define `CACHED_FUNCTION_ENTRY_POINTS_LIST`, the new async/await implementation introduced around Dart 2.16–2.17 is present, and `HAS_INIT_ASYNC` is set to `1`. The analysis prologue handling uses this to select the appropriate code path.

[blutter/src/pch.h:86-88]()

### Uniform integer access (`UNIFORM_INTEGER_ACCESS`)

Around Dart 3.6, several internal API surfaces changed simultaneously:
- `dart::Mint::value()` was renamed to `Value()`.
- The `BitField` API shifted: position/size accessors changed from `kXXXPos`/`kXXXSize` constants to `XXX::shift()`/`XXX::bitsize()` methods.
- `Record::GetRecordType()` gained a `TypeVisibility` argument.

`pch.h` wraps all three under a single `UNIFORM_INTEGER_ACCESS` gate so they track together.

| Accessor | Without flag | With flag |
|---|---|---|
| `MintValue(obj)` | `obj.value()` | `obj.Value()` |
| `kUntaggedObjectClassIdTagPos` | `UntaggedObject::kClassIdTagPos` | `UntaggedObject::ClassIdTag::shift()` |
| `DartGetRecordType(r)` | `r.GetRecordType()` | `r.GetRecordType(TypeVisibility::kUserVisibleType)` |

[blutter/src/pch.h:105-113]()

---

## Source-Level Patches Applied During Checkout

`dartvm_fetch_build.py::checkout_dart` applies patches to the Dart SDK source tree immediately after a fresh sparse clone, before invoking CMake. These patches address issues that cannot be handled with preprocessor guards.

[dartvm_fetch_build.py:78-118]()

**Diagram: Patch Decision Tree in `checkout_dart`**

```mermaid
flowchart TD
    A["checkout_dart(info: DartLibInfo)"]
    B{"clonedir\nexists?"}
    C["sparse git clone\nfrom DART_GIT_URL"]
    D{"info.snapshot_hash\nis None?"}
    E["run tools/make_version.py\n(official Dart script)"]
    F["run scripts/dartvm_make_version.py\n(Blutter custom script)"]
    G{"sys.version_info\n>= (3, 12)?"}
    H{"tools/utils.py\nhas old patterns?"}
    I["patch tools/utils.py:\nreplace 'import imp'\nwith importlib snippet\nfix raw string literals"]
    J{"sys.platform\n== 'win32' AND\nDart >= 3.8?"}
    K["patch runtime/platform/unwinding_records.h:\ncomment out RUNTIME_FUNCTION\ndeclaration conflict"]
    L["return clonedir"]

    A --> B
    B -- "no" --> C
    C --> G
    G -- "yes" --> H
    H -- "yes" --> I
    H -- "no" --> D
    I --> D
    G -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
    E --> J
    F --> J
    J -- "yes" --> K
    K --> L
    J -- "no" --> L
    B -- "yes" --> L
```

Sources: [dartvm_fetch_build.py:78-120]()

### Python 3.12 `imp` module removal

Python 3.12 removed the `imp` standard library module. Older Dart SDK source trees use `import imp` in `tools/utils.py` to load modules dynamically. When Blutter detects `sys.version_info >= (3, 12)`, it patches `tools/utils.py` in-place:

- Replaces `import imp` with an `importlib`-based `load_source` function stored in the `imp_replace_snippet` constant.
- Fixes bare regex strings that produce `SyntaxWarning` in Python 3.12 by converting them to raw strings (`r'...'`).

The patch is skipped if the Dart SDK version is recent enough to have already incorporated the fix (the check inspects a marker string in the file content before patching).

[dartvm_fetch_build.py:24-33]()  
[dartvm_fetch_build.py:79-97]()

### Windows ARM64 `unwinding_records.h` conflict

Since Dart 3.8, the file `runtime/platform/unwinding_records.h` declares `RUNTIME_FUNCTION` when both `DART_HOST_OS_WINDOWS` and `TARGET_ARCH_ARM64` are defined. This clashes with the Windows SDK's own `RUNTIME_FUNCTION` definition when compiling Blutter's host tool on Windows/ARM64. The patch comments out the conflicting declaration using binary `mmap` editing (replacing `||` with `//` or commenting out a `static_assert` in newer variants).

[dartvm_fetch_build.py:103-118]()

---

## Effect on the Executable Name

The Blutter binary is installed into `bin/` with a name that encodes the Dart version, target OS, and target architecture:

```
blutter_dartvm{version}_{os}_{arch}{NAME_SUFFIX}
```

`NAME_SUFFIX` is an optional string appended by CMake callers (e.g., `_noanalysis` when `NO_CODE_ANALYSIS` is set). `DartLibInfo.lib_name` in `dartvm_fetch_build.py` constructs the middle segment `dartvm{version}_{os}_{arch}`, which becomes the `DARTLIB` CMake variable, and the `blutter_` prefix comes from the CMake project name.

**Diagram: Name Construction**

```mermaid
flowchart LR
    subgraph "dartvm_fetch_build.py: DartLibInfo"
        V["info.version\ne.g. '3.3.1'"]
        O["info.os_name\ne.g. 'android'"]
        A["info.arch\ne.g. 'arm64'"]
        CP["info.has_compressed_ptrs\n(passed as -DCOMPRESSED_PTRS)"]
        LN["info.lib_name\n= 'dartvm3.3.1_android_arm64'"]
    end

    subgraph "blutter/CMakeLists.txt"
        DARTLIB["DARTLIB\n= 'dartvm3.3.1_android_arm64'"]
        NS["NAME_SUFFIX\n= '' or e.g. '_noanalysis'"]
        BN["BINNAME\n= 'blutter_dartvm3.3.1_android_arm64'"]
    end

    subgraph "bin/"
        EXE["blutter_dartvm3.3.1_android_arm64\n(installed executable)"]
    end

    V --> LN
    O --> LN
    A --> LN
    LN --> DARTLIB
    DARTLIB --> BN
    NS --> BN
    BN --> EXE
    CP -.->|"-DCOMPRESSED_PTRS=1"| DARTLIB
```

Sources: [dartvm_fetch_build.py:35-47]()  [blutter/CMakeLists.txt:11-13]()

`has_compressed_ptrs` is not encoded in the executable name but does affect the compiled Dart VM library it links against, since pointer compression changes the memory layout of Dart objects. By default it is `True` for all platforms except iOS.

[dartvm_fetch_build.py:40-47]()

---

## Summary: Flag Reference Table

| Flag | Activated when | Effect in `pch.h` / C++ source |
|---|---|---|
| `OLD_MAP_SET_NAME` | SDK uses `LinkedHashMap`/`Set` names | Adds `dart::Map`, `dart::Set` aliases and `ClassIdX` enum |
| `OLD_MAP_NO_IMMUTABLE` | Sub-flag of above; no `ImmutableLinkedHash*` types | `ConstMap`/`ConstSet` alias to mutable variants |
| `NO_LAST_INTERNAL_ONLY_CID` | `kLastInternalOnlyCid` absent | Defines constant as `kUnwindErrorCid` |
| `HAS_SHARED_CLASS_TABLE` | Shared class table API present | Selects shared table access path |
| `HAS_TYPE_REF` | `TypeRef` in VM type system | Enables `TypeRef` handling in type traversal |
| `HAS_RECORD_TYPE` | Record type present in VM | Enables record type handling |
| `NO_INIT_LATE_STATIC_FIELD` | Pre-Dart 2.16 | Aliases late static field stubs to `InitStaticFieldStub` |
| `NO_METHOD_EXTRACTOR_STUB` | `MethodExtractor` stub absent | Skips stub registration |
| `UNIFORM_INTEGER_ACCESS` | Dart ≥ 3.6 API refactors | Switches `MintValue`, `kUntaggedObjectClassIdTagPos`, `DartGetRecordType` macros |
| `NO_CODE_ANALYSIS` | `--no-analysis` CLI flag | Excludes entire `CodeAnalyzer` module at compile time |

Sources: [blutter/CMakeLists.txt:80-110]()  [blutter/src/pch.h:40-113]()  [dartvm_fetch_build.py:1-161]()

---

# Page: Adding New Analysis Patterns

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blutter/src/CodeAnalyzer.h](blutter/src/CodeAnalyzer.h)
- [blutter/src/CodeAnalyzer_arm64.cpp](blutter/src/CodeAnalyzer_arm64.cpp)
- [blutter/src/Disassembler_arm64.h](blutter/src/Disassembler_arm64.h)
- [blutter/src/VarValue.h](blutter/src/VarValue.h)
- [blutter/src/il.h](blutter/src/il.h)

</details>



This guide provides detailed instructions for developers who want to extend Blutter's functionality with new features. It covers how to add new code analysis patterns, intermediate language instructions, and output formats. For information about using existing features, see [Usage Guide](#1.2).

## Understanding the Blutter Extension Architecture

Before adding new features, you should understand how Blutter's modular architecture allows for extension. Blutter processes Flutter applications through a pipeline of components that can be independently enhanced.

```mermaid
flowchart TD
    subgraph "Extension Points"
        E1["1. Code Analysis Patterns"]
        E2["2. IL Instructions"]
        E3["3. Output Formats"]
        E4["4. Dart Runtime Integration"]
    end

    subgraph "Implementation Process"
        I1["Define Interface/Class"]
        I2["Implement Functionality"]
        I3["Register with System"]
        I4["Add Tests"]
    end

    E1 --> I1
    E2 --> I1
    E3 --> I1
    E4 --> I1
    
    I1 --> I2 --> I3 --> I4
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:296-324](). [blutter/src/il.h:9-64]().

## Adding New Code Analysis Patterns

The code analysis system identifies patterns in ARM64 assembly code and translates them to Intermediate Language (IL) instructions. Adding a new pattern requires implementing a pattern matcher function and registering it with the system.

### Pattern Matcher Structure

Each pattern matcher must:
1. Detect a specific instruction pattern
2. Generate the corresponding IL instruction
3. Advance the instruction iterator past the matched pattern

```mermaid
classDiagram
    class FunctionAnalyzer {
        +processXXXInstr(AsmIterator& insn): std::unique_ptr~ILInstr~
    }
    
    class AsmMatcherFn {
        <<typedef>>
    }
    
    class MatcherRegistry {
        -matcherFns[]
    }
    
    FunctionAnalyzer --> AsmMatcherFn: implements
    MatcherRegistry --> AsmMatcherFn: registers
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:212-324]().

### Implementing a New Pattern Matcher

To add a new pattern matcher:

1. Create a new method in `FunctionAnalyzer` class:

```cpp
std::unique_ptr<NewILInstr> FunctionAnalyzer::processNewPatternInstr(AsmIterator& insn)
{
    // Return nullptr if pattern doesn't match
    if (!(insn.id() == ARM64_INS_XXX && ...))
        return nullptr;
    
    // Store starting address for IL range
    const auto ins0_addr = insn.address();
    
    // Validate pattern and extract information
    INSN_ASSERT(insn.ops(0).type == ...);
    ++insn; // Advance to next instruction
    
    // Validate more instructions if pattern spans multiple
    INSN_ASSERT(insn.id() == ...);
    ++insn;
    
    // Create and return IL instruction
    return std::make_unique<NewILInstr>(insn.Wrap(ins0_addr), ...);
}
```

2. Add the new pattern matcher to the `matcherFns` array:

```cpp
static const AsmMatcherFn matcherFns[] = {
    // Existing matchers...
    (AsmMatcherFn) &FunctionAnalyzer::processNewPatternInstr,
};
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:296-324]().

## Extending the Intermediate Language (IL)

The IL system represents code at a higher level of abstraction than assembly. To add a new IL instruction:

### Define a New IL Instruction Class

1. Create a new class in `il.h` that inherits from `ILInstr`:

```cpp
class NewILInstr : public ILInstr {
public:
    NewILInstr(AddrRange addrRange, /* additional parameters */)
        : ILInstr(NewILKind, addrRange), /* initialize members */ {}
    NewILInstr() = delete;
    NewILInstr(NewILInstr&&) = delete;
    NewILInstr& operator=(const NewILInstr&) = delete;

    virtual std::string ToString() {
        return std::format("New IL instruction with {}", /* parameters */);
    }

    // Additional methods and members
protected:
    // Member variables
};
```

2. Add a new kind to the `ILKind` enum in `ILInstr` class:

```cpp
enum ILKind {
    // Existing kinds...
    NewILKind,
};
```

```mermaid
classDiagram
    ILInstr <|-- NewILInstr
    
    class ILInstr {
        +enum ILKind
        +Kind() ILKind
        +Start() uint64_t
        +End() uint64_t
        +Range() AddrRange
        +ToString() string
    }
    
    class NewILInstr {
        +NewILInstr(AddrRange, ...)
        +ToString() string
        -additionalMembers
    }
```

Sources: [blutter/src/il.h:9-64](). [blutter/src/il.h:65-633]().

## Adding New Output Formats

Blutter generates various output formats through the `DartDumper` class. To add a new output format:

### Implementing a New Dumper Method

1. Add a new method to the `DartDumper` class that generates your output format:

```cpp
void DartDumper::DumpNewFormat(const char* output_path)
{
    std::filesystem::create_directory(output_path);
    
    // For each library/class/function in the app
    for (auto lib : app.libs) {
        // Skip internal libraries if needed
        if (lib->isInternal)
            continue;
            
        // Create output files and generate the format
        auto out_file = /* determine output file path */;
        std::ofstream of(out_file);
        
        // Generate the output
        // ...
    }
}
```

2. Add calls to your new dumper method in the appropriate places (usually in `blutter.py` or another high-level component).

```mermaid
flowchart TD
    subgraph "DartDumper Class"
        D1["Dump4Ida()"]
        D2["DumpCode()"] 
        D3["DumpObjectPool()"]
        D4["DumpNewFormat()"]
    end
    
    subgraph "Output Formats"
        O1["IDA Pro Scripts"]
        O2["Annotated Assembly"]
        O3["Object Pool Dump"]
        O4["New Format"]
    end
    
    D1 --> O1
    D2 --> O2
    D3 --> O3
    D4 --> O4
```

Sources: [blutter/src/DartDumper.cpp:85-150](). [blutter/src/DartDumper.cpp:279-378]().

## Workflow for Adding a New Feature

The typical workflow for adding a new feature to Blutter follows these steps:

```mermaid
flowchart LR
    A["1. Understand Target Flutter Code Pattern"] --> B["2. Design IL Representation"]
    B --> C["3. Create New IL Class"]
    C --> D["4. Implement Pattern Matcher"]
    D --> E["5. Register Pattern Matcher"]
    E --> F["6. Extend Output Formats"]
    F --> G["7. Test and Document"]
```

### Step-by-Step Example: Adding Support for a New Instruction Pattern

Let's walk through the process of adding support for a hypothetical "MapAccess" instruction:

1. **Create the IL Instruction**:
   - Add a new enum value to `ILKind`
   - Create a new class `MapAccessInstr` in `il.h`
   - Implement required methods

2. **Implement the Pattern Matcher**:
   - Create `processMapAccessInstr` in `FunctionAnalyzer`
   - Identify the assembly pattern that represents map access
   - Extract necessary information (map object, key, result register)
   - Create and return the IL instruction

3. **Register the Pattern Matcher**:
   - Add the function to the `matcherFns` array

4. **Update Output Formats**:
   - Ensure the dumpers correctly represent the new instruction

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:212-295](). [blutter/src/il.h:9-64]().

## Best Practices for Adding Features

### Testing New Features

When adding new features, ensure they work correctly by:

1. Testing with real Flutter applications
2. Creating test cases that cover both common and edge cases
3. Verifying that the output matches expectations

### Documentation

Document your new features by:

1. Adding comments to the code explaining the purpose and implementation
2. Updating the wiki documentation
3. Providing examples of how the feature works

### Integration Guidelines

- Follow the existing code patterns and naming conventions
- Ensure your feature works with the existing pipeline
- Keep modifications minimal and focused on the specific feature
- Use the assertion system (`INSN_ASSERT`) to validate patterns
- Handle error cases gracefully

## Extending the Analyzer for New Dart/Flutter Versions

As Dart and Flutter evolve, you may need to extend Blutter to support new features:

1. Identify changes in the Dart VM or code generation patterns
2. Update the IL system to represent new constructs
3. Add new pattern matchers for the new code patterns
4. Update the dumpers to correctly represent the new IL

```mermaid
flowchart TD
    subgraph "Dart Version Updates"
        D1["Identify Changes"]
        D2["Update VM Integration"]
        D3["Add New Patterns"]
        D4["Test with New Version"]
    end
    
    D1 --> D2 --> D3 --> D4
```

Sources: [blutter/src/CodeAnalyzer_arm64.cpp:115-152](). [blutter/src/DartDumper.cpp:267-378]().

## Common Extension Points

The most common extension points in Blutter are:

| Extension Point | Implementation Location | Purpose |
|-----------------|-------------------------|---------|
| Code Patterns | `FunctionAnalyzer` class | Recognize new assembly patterns |
| IL Instructions | `il.h` | Represent new code constructs |
| Output Formats | `DartDumper` class | Generate new types of output |
| Type System | `DartTypeDb` class | Support for new Dart types |

By following this guide, you should be able to extend Blutter with new features that enhance its ability to analyze Flutter applications.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter.py](blutter.py)
- [dartvm_fetch_build.py](dartvm_fetch_build.py)

</details>



This page covers common failure modes encountered when running Blutter and describes how to resolve them. It spans both the Python orchestration layer and the C++ build pipeline.

For background on how these components fit together, see [System Architecture](#2) and [Python Orchestration](#2.3). For prerequisites and first-time setup, see [Installation and Setup](#1.1). For all command-line flags, see [Usage Guide](#1.2).

---

## Failure Mode Overview

The diagram below maps each failure category to the code location that raises it.

**Failure Points in the Blutter Pipeline**

```mermaid
flowchart TD
    User["User invokes blutter.py"]

    subgraph Input["Input Handling"]
        FLF["find_lib_files()\nblutter.py:50-63"]
        EXAPK["extract_libs_from_apk()\nblutter.py:65-78"]
    end

    subgraph Version["Version Detection"]
        EDI["extract_dart_info()\nextract_dart_info.py"]
        NOFLUTTER["main_no_flutter()\nblutter.py:212-216"]
    end

    subgraph Build["Build Phase"]
        FAB["fetch_and_build()\ndartvm_fetch_build.py:151-153"]
        CO["checkout_dart()\ndartvm_fetch_build.py:50-120"]
        CB["cmake_blutter()\nblutter.py:138-155"]
        CD["cmake_dart()\ndartvm_fetch_build.py:122-149"]
    end

    subgraph Errors["Common Errors"]
        E1["sys.exit: Cannot find libapp/libflutter file"]
        E2["sys.exit: Cannot find files in APK"]
        E3["Network error: git clone fails"]
        E4["Compiler error: g++ < 13 or Clang < 16"]
        E5["Python error: imp module removed in 3.12"]
        E6["Windows patch: unwinding_records.h"]
        E7["Assert: VSCMD_VER not set"]
    end

    User --> FLF
    User --> EXAPK
    FLF -->|"missing file"| E1
    EXAPK -->|"missing file"| E2
    FLF --> EDI
    EDI -->|"--dart-version flag"| NOFLUTTER
    FAB --> CO
    CO -->|"network unavailable"| E3
    CB -->|"wrong compiler"| E4
    CO -->|"Python>=3.12"| E5
    CO -->|"Windows + Dart>=3.8"| E6
    CB -->|"--vs-sln without VS console"| E7
    FAB --> CD
```

Sources: [blutter.py:50-63](), [blutter.py:65-78](), [blutter.py:138-155](), [blutter.py:212-216](), [dartvm_fetch_build.py:50-120](), [dartvm_fetch_build.py:122-149]()

---

## Missing Input Files

### `libapp.so` or `libflutter.so` Not Found

When given a directory, `find_lib_files()` looks for either `libapp.so` or `App` (iOS), and either `libflutter.so` or `Flutter`. If either is absent it calls `sys.exit` immediately.

[blutter.py:50-63]()

| Expected filename | Fallback | Platform |
|---|---|---|
| `libapp.so` | `App` | Android / iOS |
| `libflutter.so` | `Flutter` | Android / iOS |

**Fix:** Verify the directory contains both files. If extracting from an APK manually, the files live at `lib/arm64-v8a/libapp.so` and `lib/arm64-v8a/libflutter.so`.

### APK Missing `arm64-v8a` Libraries

When given an `.apk` file, `extract_libs_from_apk()` calls `zf.getinfo('lib/arm64-v8a/libapp.so')` and `zf.getinfo('lib/arm64-v8a/libflutter.so')`. If either path is absent the ZIP lookup throws and the script exits.

[blutter.py:65-78]()

**Fix:** Confirm the APK contains an `arm64-v8a` ABI. x86, x86_64, and armeabi-v7a targets are not supported.

---

## Dart Version Detection Failures

### Cannot Determine Dart Version (`libflutter.so` Unavailable)

`get_dart_lib_info()` calls `extract_dart_info()` which reads `libflutter.so` to resolve the engine commit and then queries Google Cloud Storage for the exact Dart version.

[blutter.py:157-165]()

If `libflutter.so` is missing, damaged, or the network request fails, the version cannot be determined automatically.

**Fix — use `--dart-version`:**

```
python3 blutter.py path/to/libapp.so out_dir --dart-version 3.4.2_android_arm64
```

When `--dart-version` is supplied, `blutter.py` routes to `main_no_flutter()` instead of `main()`. The positional `indir` argument becomes the path to `libapp.so` directly, and the version string is parsed as `<version>_<os>_<arch>`.

[blutter.py:212-216](), [blutter.py:247-250]()

The version string format is: `<semver>_<os>_<arch>`, for example:
- `3.4.2_android_arm64`
- `3.2.0_ios_arm64`

### Dart Version Below 2.15

If the detected version has a minor number below 15, Blutter automatically enables `--no-analysis` and prints a notice:

[blutter.py:33-37]()

```
Dart version <2.15, force "no-analysis" option
```

This is not a fatal error. The tool continues but skips `CodeAnalyzer` processing. The resulting executable will have `_no-analysis` in its filename.

---

## Build Failures

### Missing System Packages

The Blutter C++ tool and the Dart VM static library both depend on system libraries. Missing packages produce `cmake` or `ninja` errors.

| Package | Used by | Platform |
|---|---|---|
| `cmake`, `ninja-build` | Both build phases | All |
| `libicu-dev` / `icu4c` | Dart VM library | Linux / macOS |
| `libcapstone-dev` / `capstone` | Blutter executable | Linux / macOS |
| `python3-pyelftools` | `extract_dart_info.py` | All |
| `python3-requests` | `extract_dart_info.py` | All |

**Debian/Ubuntu:**
```
apt install python3-pyelftools python3-requests git cmake ninja-build \
    build-essential pkg-config libicu-dev libcapstone-dev
```

**macOS (Sequoia):**
```
brew install cmake ninja pkg-config icu4c capstone
pip3 install pyelftools requests
```

Sources: [README.md:16-48]()

### Compiler Version Too Old

Blutter uses C++20 `<format>`. The minimum required versions are:

| Compiler | Minimum version |
|---|---|
| GCC (g++) | 13 |
| Clang | 16 |
| MSVC | Latest Visual Studio 2022 / 2026 |

On older Debian/Ubuntu, the system GCC may be too old even if `g++-13` is installable from a backport repo. The README explicitly warns:

> Using ported gcc to old Debian/Ubuntu version does not work.

[README.md:16-19]()

On macOS Ventura/Sonoma, `cmake_blutter()` checks `platform.mac_ver()` and automatically sets `CC`/`CXX` to the Homebrew `llvm@16` clang when the macOS version is below 15.

[blutter.py:144-149]()

### Windows: `VSCMD_VER` Not Set

When `--vs-sln` is passed, `build_and_run()` reads the `VSCMD_VER` environment variable to select the CMake generator. If this variable is absent (i.e., the script is not running inside a Visual Studio Developer Command Prompt), the assertion fails:

[blutter.py:188-189]()

```
assert vscmd_ver is not None, "Need run blutter in Visual Studio Develeper console"
```

**Fix:** Launch from "x64 Native Tools Command Prompt" (Visual Studio 2022 or 2026).

---

## Python Version Incompatibilities

### `imp` Module Removed in Python 3.12

Dart SDK versions before approximately Dart 3.x include a `tools/utils.py` that imports the `imp` module, which was removed in Python 3.12. When `checkout_dart()` clones the SDK, it detects `sys.version_info[:2] >= (3, 12)` and automatically patches `tools/utils.py` to replace the `import imp` statement with an `importlib`-based equivalent.

[dartvm_fetch_build.py:79-97]()

The patch is applied only when `info.snapshot_hash is None` (i.e., not using the snapshot-hash path). The `imp_replace_snippet` string defined at [dartvm_fetch_build.py:24-33]() is inserted in place of the old import.

This patch is automatic. If the process fails mid-patch (e.g., due to a read-only filesystem), delete the incomplete clone directory and retry; `checkout_dart()` detects an incomplete clone by the absence of `runtime/vm/version.cc` and removes the directory before re-cloning.

[dartvm_fetch_build.py:53-60]()

---

## Windows-Specific Patches

### `unwinding_records.h` Conflict (Dart ≥ 3.8)

On Windows, `checkout_dart()` detects Dart 3.8+ and patches `runtime/platform/unwinding_records.h` to remove a conflicting `RUNTIME_FUNCTION` declaration that is gated on `DART_HOST_OS_WINDOWS && TARGET_ARCH_ARM64`.

[dartvm_fetch_build.py:103-118]()

This is automatic. If the patch is not applied (e.g., due to a partial clone), delete the versioned clone directory under `dartsdk/` and re-run.

---

## Forcing a Rebuild

### Stale Blutter Executable

`build_and_run()` checks whether the target executable already exists in `bin/` before triggering a build. If Blutter's C++ source has changed (e.g., after `git pull`), the cached executable will not be rebuilt automatically.

[blutter.py:168]()

**Fix:** Pass `--rebuild`:
```
python3 blutter.py path/to/arm64-v8a out_dir --rebuild
```

This sets `rebuild_blutter = True`, bypassing the existence check and calling `cmake_blutter()` regardless.

The executable name encodes the Dart version and build flags, so a different version or flag combination always produces a fresh build. The naming scheme is:

[blutter.py:41-47]()

```
blutter_dartvm<version>_<os>_<arch>[_no-compressed-ptrs][_no-analysis]
```

**Rebuild decision logic:**

```mermaid
flowchart LR
    A["blutter_file exists?"]
    B["--rebuild flag set?"]
    C["dartlib .a/.lib exists?"]
    D["fetch_and_build()"]
    E["cmake_blutter()"]
    F["Execute blutter binary"]

    A -->|"No"| C
    A -->|"Yes"| B
    B -->|"Yes"| E
    B -->|"No"| F
    C -->|"No"| D
    C -->|"Yes"| E
    D --> E
    E --> F
```

Sources: [blutter.py:167-210]()

---

## Visual Studio Debugging

### Generating a `.sln` for C++ Debugging

To step through the C++ analysis code, `--vs-sln` generates a Visual Studio solution instead of building and running the binary directly.

[blutter.py:182-201]()

```
python blutter.py path\to\lib\arm64-v8a build\vs --vs-sln
```

What happens internally:

1. `find_compat_macro()` detects version-specific feature flags (same as a normal build).
2. CMake is invoked with `-G "Visual Studio 17 2022"` (or 18/2026 depending on `VSCMD_VER`).
3. The generated project sets `DBG_CMD` to `-i <libapp_path> -o <outdir>/out`, which configures the debugger arguments automatically.
4. Any required `.dll` files are copied from `bin/` into the solution's `Debug/` directory.

[blutter.py:186-201]()

The `--vs-sln` flag is mutually exclusive with actually running the analysis in the same invocation — the solution is generated but not built or executed.

**Requirement:** Must be run inside "x64 Native Tools Command Prompt" so that `VSCMD_VER` is set.

---

## Quick Reference

| Symptom | Cause | Fix |
|---|---|---|
| `Cannot find libapp file` | Missing `libapp.so` in input dir | Verify directory or re-extract APK |
| `Cannot find libflutter file` | Missing `libflutter.so` | Use `--dart-version` to bypass |
| `Cannot find libapp.so or libflutter.so in the APK` | APK lacks `arm64-v8a` ABI | Use an arm64 APK build |
| CMake fails: ICU not found | `libicu-dev` not installed | Install system packages |
| CMake fails: Capstone not found | `libcapstone-dev` not installed | Install system packages |
| `std::format` compile error | Compiler too old | Use g++≥13 or Clang≥16 |
| `SyntaxWarning` or `ModuleNotFoundError: imp` | Python 3.12 + old Dart SDK | Patch is automatic; delete partial clone if needed |
| Stale output after `git pull` | Cached binary not rebuilt | Add `--rebuild` flag |
| `Need run blutter in Visual Studio Develeper console` | `VSCMD_VER` not set | Open x64 Native Tools Command Prompt |
| Dart version <2.15 | Old snapshot, analysis unsupported | Forced `_no-analysis` mode; output still produced |

Sources: [blutter.py:1-251](), [dartvm_fetch_build.py:1-162](), [README.md:1-99]()