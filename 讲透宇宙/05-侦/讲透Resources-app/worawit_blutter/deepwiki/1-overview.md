<!-- source: DeepWiki mcp.deepwiki.com · repo worawit/blutter · page 1 Overview · fetched 2026-11-16 -->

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

