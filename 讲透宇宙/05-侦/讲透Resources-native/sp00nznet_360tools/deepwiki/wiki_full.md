# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/README.md](config/README.md)
- [requirements.txt](requirements.txt)

</details>



360tools is a technical toolkit and playbook designed for statically recompiling Xbox 360 games into native x86-64 C++ executables using the **ReXGlue v0.8.0 SDK** [README.md:1-5](). Instead of relying on traditional hardware emulation, dynamic binary translation (JIT), or interpretation, the project maps PowerPC machine code directly to native x86-64 code, allowing titles to execute natively with high performance [README.md:1-5](). 

The toolkit serves as both a manual for runtime integration and a suite of batch automation harnesses, guiding developers through extraction, code generation, stub writing, linking, and runtime debugging [README.md:23-43].

Sources: `README.md:1-21`

---

## Repository Layout

The repository is structured into focused subdirectories separating standalone utilities, project templates, documentation, configuration models, and historical archives [README.md:32-72]:

| Directory | Role and Contents |
| :--- | :--- |
| `tools/` | Standalone Python triage utilities (`extract_stfs.py`, `extract_iso.py`, `xex_info.py`) and the batch-processing harness (`tools/harness/recomp_harness.py`) [README.md:34-58]. |
| `templates/` | The v0.8.0 project overlay providing drop-in kernel/XAM stubs (`stubs.cpp`), lifecycle hooks (`game_app.reference.h`), and manifest overrides [README.md:59-64]. |
| `config/` | Reference configurations and manifest models used by ReXGlue v0.8.0 (`config/README.md:1-10`) [config/README.md:1-10](). |
| `docs/` | Comprehensive workflows, crash diagnostics, speed fixes, and library-wide triage findings (`docs/xbla-triage-findings.md`) [README.md:66-70]. |
| `legacy/` | The archived pre-v0.8.0 XenonRecomp pipeline, retained strictly for historical reference and pattern migration [README.md:66-72]. |

Sources: `README.md:32-72`, `config/README.md:1-10`

---

## End-to-End Recompilation Pipeline

The recompilation workflow flows from a packed Xbox 360 title container (such as an STFS package or XDVDFS ISO image) through binary parsing, target initialization, static translation, native compilation, and runtime execution [README.md:7-21]. 

Title: End-to-End Recompilation Pipeline Architecture
```mermaid
graph TD
    subgraph Input ["Package & Extraction"]
        A["PackageContainer"] -->|"tools/extract_stfs.py or rexglue"| B["XexImage (default.xex)"]
    end

    subgraph Scaffolding ["Initialization & Manifest"]
        B -->|"rexglue init"| C["ProjectManifest (_manifest.toml)"]
    end

    subgraph Translation ["Static Translation"]
        C -->|"rexglue codegen"| D["PowerPCtoCpp (Generated Sources)"]
        D -->|"tools/harness/recomp_harness.py"| E["UnresolvedCall Auto-Resolve"]
    end

    subgraph Build ["Native Build & Link"]
        E -->|"CMake / Ninja"| F["Static Stubs (stubs.cpp)"]
        F -->|"Link Against ReXGlue Runtime"| G["NativeExecutable (mygame.exe)"]
    end

    subgraph Execution ["Runtime & Integration"]
        G -->|"SDL3 + D3D12/Vulkan"| H["NativeExecution"]
    end
```

For a detailed conceptual breakdown of the underlying five-phase pipeline (extraction, scaffolding, codegen, build/link, runtime) and the tiered execution model, see [Recompilation Pipeline Concepts](#1.2).

Sources: `README.md:7-21`, `README.md:74-94`

---

## Getting Started & Pipeline Concepts

To help developers quickly navigate the repository, set up their environment, and understand the core architectural patterns, the documentation is divided into two primary child guides:

- **Getting Started ([#1.1]())**: Covers system prerequisites (Clang 20+, Ninja, CMake, 7-Zip, Python dependencies via `requirements.txt`), repository cloning setup, and the complete end-to-end execution of a first title from extraction to boot [README.md:74-94, requirements.txt:1-2].
- **Recompilation Pipeline Concepts ([#1.2]())**: Provides a conceptual walkthrough of the five extraction and execution phases alongside the toolkit's tier model [README.md:7-21].

Sources: `README.md:7-21`, `README.md:74-94`, `requirements.txt:1-2`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/rexglue-workflow.md](docs/rexglue-workflow.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This section details the prerequisites, repository setup, and the complete end-to-end execution pipeline for statically recompiling Xbox 360 titles using the ReXGlue v0.8.0 SDK and the `360tools` toolkit. By following this guide, developers transition an Xbox 360 binary (STFS container or XEX executable) into a native x86-64 C++ application.

Sources: `README.md:1-30` [README.md:1-30](), `docs/rexglue-workflow.md:1-6` [docs/rexglue-workflow.md:1-6]()

---

## Prerequisites & Environment Setup
Building the ReXGlue SDK and compiling recompiled titles require specific toolchain versions and Python packages.

| Requirement | Minimum Version | Notes |
|---|---|---|
| **Clang** | Clang 20+ | Used to build the ReXGlue SDK and recompiled code (`clang`/`clang++`, not `clang-cl`). |
| **CMake** | CMake 3.25+ | Required for preset-based builds. |
| **Ninja** | Latest | Recommended build generator. |
| **7-Zip** | Latest | Optional, used for handling compressed archives during manual asset extraction. |
| **Visual Studio** | VS2022 | Windows SDK and D3D12 headers required for native Windows targets. |
| **Python** | Python 3.8+ | Required for SDK scripts and `360tools` triage utilities. |
| **Python Packages** | See `requirements.txt` | `pycryptodome>=3.15` for STFS/XEX cryptography [requirements.txt:1](). |

Sources: `README.md:77-79` [README.md:77-79](), `docs/rexglue-workflow.md:9-12` [docs/rexglue-workflow.md:9-12](), `requirements.txt:1-2` [requirements.txt:1]()

---

## Repository Setup & SDK Bootstrapping
The ReXGlue SDK relies on multiple third-party submodules (such as `fmt`, `spdlog`, `sdl3`, `imgui`, and `FFmpeg`). Due to size constraints, a shallow recursive clone and selective submodule initialization are required. On Windows, a known symlink issue in `libmspack` must be manually resolved before compiling.

### SDK Bootstrapping Flow
```mermaid
graph TD
    A["CloneSDKrepo"] --> B["SelectiveSubmoduleInit"]
    B --> C["ResolveLibmspackSymlinks"]
    C --> D["LaunchVsDevShell"]
    D --> E["CMakePresetWinAmd64"]
    E --> F["BuildAndInstallSdk"]

    subgraph "Files"
    C -.->|"thirdparty/libmspack"| F
    end
```
Sources: `docs/rexglue-workflow.md:14-36` [docs/rexglue-workflow.md:14-36]()

### Execution Commands for SDK Setup
1. Clone the ReXGlue SDK repository without triggering a full recursive checkout:
   ```bash
   git clone --branch v0.8.0 --depth 1 --no-recurse-submodules \
     https://github.com/rexglue/rexglue-sdk.git rexglue-sdk
   cd rexglue-sdk
   ```
2. Initialize required submodules for a D3D12 Windows build:
   ```bash
   for m in fmt spdlog snappy utfcpp xxHash simde tomlplusplus cli11 o1heap inja \
            libmspack sdl3 tracy imgui FFmpeg; do
     git submodule update --init --depth 1 thirdparty/$m
   done
   ```
3. Resolve `libmspack` symlinks on Windows (overwriting text stub files):
   ```bash
   cd thirdparty/libmspack
   for f in $(git ls-files -s | awk '$1=="120000"{print $4}'); do
     cp -f "$(cd "$(dirname "$f")" && realpath -m "$(cat "$f")")" "$f"; done
   cd ../..
   ```
4. Configure and install the SDK from a Visual Studio developer command prompt with LLVM/Clang in your `PATH`:
   ```powershell
   & "...\Common7\Tools\Launch-VsDevShell.ps1" -Arch amd64 -HostArch amd64 -SkipAutomaticLocation
   $env:PATH = "C:\Program Files\LLVM\bin;$env:PATH"
   cmake --preset win-amd64
   cmake --build   out/build/win-amd64 --config Release
   cmake --install out/build/win-amd64 --config Release
   ```

Sources: `docs/rexglue-workflow.md:14-48` [docs/rexglue-workflow.md:14-48]()

---

## End-to-End Pipeline Architecture
The workflow moves from raw packages to native executables via extraction, project scaffolding, static translation, stub integration, and execution.

### Pipeline Execution Architecture
```mermaid
graph TD
    Pkg["PackageOrDiscContainer"] --> Ext["tools/extract_stfs.py"]
    Ext --> XEX["default.xex"]
    XEX --> Init["rexglue init"]
    Init --> Manifest["mygame_manifest.toml"]
    Manifest --> Codegen["rexglue codegen"]
    Codegen --> Stubs["templates/overlay/src/stubs.cpp"]
    Stubs --> CMake["CMakeLists.txt"]
    CMake --> Build["cmake --build"]
    Build --> Bin["mygame.exe"]
    Bin --> Boot["FunctionDispatcher"]

    subgraph "Code & Data Entities"
    Ext -->|"get_cluster()"| Pkg
    Codegen -->|"UnresolvedCall"| Manifest
    Stubs -->|"REX_EXPORT"| Build
    Boot -->|"rexruntime.dll"| Bin
    end
```
Sources: `README.md:8-21` [README.md:8-21](), `docs/rexglue-workflow.md:50-115` [docs/rexglue-workflow.md:50-114]()

---

## Step-by-Step Execution Guide

### Step 1: Binary Extraction & Triage
Extract the target package using the Python utility or let `rexglue` read the container directly.
```bash
python tools/extract_stfs.py path/to/PACKAGE extracted/
```
Inspect the extracted binary header to confirm base addresses and entry points:
```bash
python tools/xex_info.py extracted/default.xex
```
*Note*: Standard XBLA binaries use base address `0x82000000`. Non-standard bases require manual manifest adjustments [docs/rexglue-workflow.md:56-60]().

Sources: `README.md:81-82` [README.md:81-82](), `docs/rexglue-workflow.md:50-60` [docs/rexglue-workflow.md:50-60]()

### Step 2: Project Scaffolding & Codegen
Initialize the project structure and execute the static recompiler:
```bash
rexglue init --project-name mygame --xex-path extracted/default.xex \
             --game-root extracted --project-root mygame
cd mygame
rexglue codegen
```
If codegen halts with an `UnresolvedCall: 0xTARGET from 0xSITE` error, register the missing entry point in `mygame_manifest.toml`:
```toml
[entrypoint.functions]
0x8207D730 = {}
```
Re-run `rexglue codegen` or utilize `recomp_harness.py` to auto-resolve boundaries.

Sources: `README.md:84-87` [README.md:84-87](), `docs/rexglue-workflow.md:62-86` [docs/rexglue-workflow.md:62-86]()

### Step 3: Compilation & Kernel Stubs
Configure the project build via CMake:
```powershell
cmake --preset win-amd64-release "-DCMAKE_PREFIX_PATH=...\rexglue-sdk\out\install\win-amd64"
cmake --build out/build/win-amd64-release
```
If linker errors occur due to missing kernel symbols (`undefined symbol: _SomeXboxApi`), copy `templates/overlay/src/stubs.cpp` into `mygame/src/`, add the missing stubs, and register `stubs.cpp` in `CMakeLists.txt`.

Sources: `README.md:89-91` [README.md:89-91](), `docs/rexglue-workflow.md:87-100` [docs/rexglue-workflow.md:87-100]()

### Step 4: Native Boot
Run the compiled executable with the extracted game assets mounted:
```powershell
.\out\build\win-amd64-release\mygame.exe --game_data_root=..\extracted
```
Successful boots output initialization messages for the D3D12 device, `FunctionDispatcher`, SDL3 input subsystem, and XMA audio threads to the `logs/` directory.

Sources: `README.md:93-94` [README.md:93-94](), `docs/rexglue-workflow.md:102-114` [docs/rexglue-workflow.md:102-114]()

---

# Page: Recompilation Pipeline Concepts

# Recompilation Pipeline Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/rexglue-workflow.md](docs/rexglue-workflow.md)
- [templates/README.md](templates/README.md)

</details>



This page provides a deep conceptual walkthrough of the static recompilation pipeline used in the `360tools` toolkit, targeting the self-contained ReXGlue v0.8.0 SDK (`[README.md:23-30]`). It outlines the five core phases—extraction, scaffolding, codegen, build/link, and runtime—along with the tier model used by batch-triage harnesses to scale analysis across a library of Xbox 360 titles (`[README.md:36-42]`).

Sources: `[README.md:1-42]`, `[templates/README.md:1-50]`, `[docs/rexglue-workflow.md:1-115]`

---

## 1. Pipeline Overview & Architecture

The recompilation pipeline transforms closed-source Xbox 360 binary formats (XEX2, STFS, XDVDFS) into native x86-64 C++ source files, which are compiled and linked against the ReXGlue runtime library (`rexruntime.dll`) (`[README.md:3-21]`). Unlike emulators, there is no JIT compiler or interpreter; guest PowerPC instructions are statically translated to C++ functions and compiled ahead-of-time via Clang (`[README.md:5-21]`).

```mermaid
graph TD
    Pkg["XBLA / Disc Package"] --> Ext["Extraction Phase: extract_stfs.py / extract_iso.py"]
    Ext --> Scaf["Scaffolding Phase: rexglue init"]
    Scaf --> Gen["Codegen Phase: rexglue codegen"]
    Gen --> Build["Build/Link Phase: cmake + stubs.cpp"]
    Build --> Run["Runtime Execution Phase: mygame.exe + rexruntime.dll"]

    sub: "Code Entity Space"
    Scaf -.-> Manifest["_manifest.toml"]
    Gen -.-> PPC["PowerPC to C++ Source Translation"]
    Build -.-> RuntimeLib["rexruntime.dll"]
    Run -.-> AppLifecycle["rex::ReXApp Hooks"]
end
```
*Figure 1: End-to-end recompilation pipeline bridging conceptual phases to code and tool entities.*

Sources: `[README.md:7-21]`, `[templates/README.md:2-7]`, `[docs/rexglue-workflow.md:50-106]`

---

## 2. Phase 1: Extraction & Binary Inspection

The first phase prepares the raw package container. Xbox 360 content is typically distributed as STFS containers (LIVE, PIRS, CON) or XDVDFS disc images (XGD1, XGD2) containing encrypted/compressed XEX2 binaries (`[README.md:10-11]`, `[README.md:50-57]`).

- **Container Parsing**: Utilities such as `tools/extract_stfs.py` and `tools/extract_iso.py` parse volume descriptors, cluster allocation tables, and file metadata to extract `default.xex` and game assets (`[README.md:50-53]`).
- **XEX Handling**: ReXGlue natively reads XEX files, handling AES decryption, LZX decompression, security block validation, and import table parsing internally (`[README.md:10-11]`, `[README.md:45-48]`). Triage utilities like `tools/xex_info.py` inspect header properties, image size, entry points, and base addresses (typically `0x82000000` for XBLA titles) (`[docs/rexglue-workflow.md:57-61]`).

Sources: `[README.md:10-11]`, `[README.md:50-58]`, `[docs/rexglue-workflow.md:50-61]`

---

## 3. Phase 2: Scaffolding (`rexglue init`)

Once binaries are extracted, project scaffolding initializes the build tree and configuration manifest (`[README.md:12]`, `[templates/README.md:3-5]`).

- **Project Generation**: Executing `rexglue init` reads the target XEX and generates the directory structure, including `CMakeLists.txt`, `CMakePresets.json`, the title-specific `<name>_manifest.toml`, `src/main.cpp`, and the application entry subclass `src/<name>_app.h` (`[templates/README.md:3-5]`).
- **Manifest-Driven Model**: The generated `<name>_manifest.toml` acts as the single source of truth for the recompiler, dictating memory layout, entry points, import overrides, and translation parameters (`[templates/README.md:17]`, `[docs/rexglue-workflow.md:65-78]`).

Sources: `[templates/README.md:3-6]`, `[docs/rexglue-workflow.md:62-78]`

---

## 4. Phase 3: Codegen & Divergence Guards (`rexglue codegen`)

The code generation phase performs static binary analysis on the PowerPC binary and translates it into native C++ files (`[README.md:14]`, `[templates/README.md:32-35]`).

- **Static Translation**: `rexglue codegen` identifies basic blocks, jump tables, RTTI vtables, and ABI helper routines, emitting C++ source files into the build tree (`[README.md:14]`, `[README.md:25-28]`).
- **UnresolvedCall Resolution**: Codegen fails strictly when encountering ambiguous control flow or branch targets it cannot map to a valid function symbol, emitting an `UnresolvedCall: 0xTARGET from 0xSITE` error (`[docs/rexglue-workflow.md:68-75]`):
  ```toml
  [entrypoint.functions]
  0x8207D730 = {}      # Explicit function entry hint injected into manifest
  ```
- **Harness Automation**: The harness engine (`tools/harness/recomp_harness.py`) automates this loop by capturing unresolved targets from codegen output, injecting function hints into `_manifest.toml`, and retrying up to configured iteration limits (`[README.md:36-42]`).

Sources: `[README.md:14]`, `[README.md:36-42]`, `[docs/rexglue-workflow.md:68-86]`

---

## 5. Phase 4: Build & Link (`cmake`)

The translation outputs are compiled and linked into a native x86-64 executable using CMake and Clang (`[README.md:18-20]`, `[docs/rexglue-workflow.md:87-101]`).

- **Preset Configuration**: Projects configure via presets such as `win-amd64-release`, linking against `rexruntime.dll` and third-party dependencies like SDL3, Dear ImGui, and FFmpeg (`[README.md:90]`, `[docs/rexglue-workflow.md:91]`).
- **Kernel Stubs (`stubs.cpp`)**: When the linker reports undefined symbols (e.g., `undefined symbol: _SomeXboxApi`), it indicates the title invokes kernel or XAM APIs not exported by the default runtime build. Developers incorporate `templates/overlay/src/stubs.cpp` and implement missing wrappers using `REX_EXPORT` macros (`[README.md:38-40]`, `[templates/README.md:12-18]`, `[docs/rexglue-workflow.md:95-100]`).
- **Overwrites and Dispatch Tolerance**: Custom behaviors are linked using `/force:multiple` combined with `REX_HOOK` overrides or `dispatch_tolerance.cpp` to gracefully handle invalid or unregistered guest function pointers (`[templates/README.md:13-14]`).

Sources: `[README.md:87-102]`, `[templates/README.md:10-18]`, `[docs/rexglue-workflow.md:87-101]`

---

## 6. Phase 5: Runtime Execution & App Lifecycle

The final phase involves executing the native binary while managing subsystem initialization, input, graphics, and guest thread scheduling (`[README.md:103-116]`).

```mermaid
graph TD
    Exe["mygame.exe --game_data_root"] --> Init["Subsystem Init: D3D12 / Vulkan + SDL3"]
    Init --> Disp["FunctionDispatcher Initialized"]
    Disp --> HookPre["rex::ReXApp::OnPreSetup"]
    HookPre --> Load["OnPostLoadXexImage / OnPreLaunchModule"]
    Load --> AppRun["Guest Execution Loop"]

    sub: "Code Entity Space"
    Init -.-> SdkRuntime["rexruntime.dll"]
    HookPre -.-> AppHRef["game_app.reference.h"]
    Load -.-> VfsConfig["OnConfigurePaths"]
    AppRun -.-> CrashDiag["crash_diag.cpp VEH Handler"]
end
```
*Figure 2: Runtime initialization and virtual hook lifecycle mapping to concrete SDK classes.*

- **Runtime Initialization**: The execution flow sets up the graphics device (D3D12 or Vulkan), initializes the `FunctionDispatcher`, binds SDL3 input devices, and starts audio/XMA decoder threads (`[README.md:107-111]`, `[docs/rexglue-workflow.md:108-110]`).
- **`ReXApp` Lifecycle Hooks**: Per-title quirks are resolved by overriding virtual methods in a subclass of `rex::ReXApp` (modeled after `templates/overlay/src/game_app.reference.h`) (`[templates/README.md:16]`, `[README.md:112-114]`):
  - `OnPreSetup`: Configures graphics backend settings and window parameters (`[README.md:113-114]`).
  - `OnPostLoadXexImage` / `OnPreLaunchModule`: Applies binary patches or data adjustments prior to execution (`[README.md:113-114]`).
  - `OnConfigurePaths`: Remaps virtual file system (VFS) roots to point to `--game_data_root` assets (`[README.md:113-114]`, `[docs/rexglue-workflow.md:105]`).
- **Crash Diagnostics**: Faults are diagnosed using `overlay/debug/crash_diag.cpp`, which installs a low-priority Vectored Exception Handler (VEH) to capture access violations and generate symbolized stack traces via `dbghelp` (`[templates/README.md:15]`).

Sources: `[README.md:103-116]`, `[templates/README.md:12-16]`, `[docs/rexglue-workflow.md:104-114]`

---

## 7. The Tier Model

Throughout the `360tools` ecosystem—particularly within the batch recompilation harness (`tools/harness/recomp_harness.py`)—titles are classified and processed using a discrete tier model to balance triage depth against compute cost (`[README.md:34-42]`, `[README.md:99-101]`):

| Tier | Pipeline Scope | Objective |
| :--- | :--- | :--- |
| **Tier 0** | Extraction & Metadata | Validate container integrity, extract XEX headers, and log base addresses (`[README.md:99]`). |
| **Tier 1** | Static Analysis & Codegen | Execute `rexglue codegen`, harvest import inventories, and run auto-resolve divergence guards (`[README.md:36-42]`, `[README.md:99]`). |
| **Tier 2** | Build & Compilation | Generate CMake targets, compile sources with Clang, and verify link success against `rexruntime.dll` (`[README.md:90-94]`, `[README.md:99]`). |
| **Tier 3** | Runtime Execution & Boot | Launch executable in headless or interactive mode, monitor VEH crash logs, and validate initialization markers (`[README.md:36-42]`). |

Sources: `[README.md:34-42]`, `[README.md:96-102]`

---

# Page: Extraction & Binary Analysis Tools

# Extraction & Binary Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/extract_iso.py](tools/extract_iso.py)
- [tools/extract_pe.py](tools/extract_pe.py)
- [tools/extract_stfs.py](tools/extract_stfs.py)
- [tools/xex_info.py](tools/xex_info.py)

</details>



The purpose of this section is to provide a high-level overview of the Python utilities and tools located in `tools/` designed for unpacking Xbox 360 container formats (such as STFS packages and XDVDFS disc images), decrypting/decompressing XEX2 executables, and performing initial binary triage. Because this is a parent page, technical deep dives are delegated to dedicated child pages.

```mermaid
graph TD
    Container[""Xbox 360 Containers""] --> STFS[""STFS Package (LIVE/PIRS/CON)""]
    Container --> ISO[""Disc Image (XDVDFS / XGD1 / XGD2)""]
    Container --> XEX[""XEX2 Executable""]
    
    STFS --> ExtSTFS[""tools/extract_stfs.py""]
    ISO --> ExtISO[""tools/extract_iso.py""]
    XEX --> ExtPE[""tools/extract_pe.py""]
    XEX --> XexInfo[""tools/xex_info.py""]

    Sources: [tools/extract_stfs.py:34-43](), [tools/extract_iso.py:25-30](), [tools/extract_pe.py:54-71](), [tools/xex_info.py:11-24]()
```

---

## STFS Package Extraction

Xbox 360 downloadable content, arcade titles (XBLA), and updates are frequently packaged inside STFS containers bearing `LIVE`, `PIRS`, or `CON` magics [tools/extract_stfs.py:34-42](). The toolkit provides `tools/extract_stfs.py` to parse these headers, navigate the internal FAT-like file table situated at `0xC000` or `0xD000`, resolve cluster chains across hash table gaps using `get_cluster()`, and safely extract files onto the host filesystem [tools/extract_stfs.py:16-65]().

For details on magic validation, file table layout parsing, hash-gap calculations, filename sanitization, and the `start_block=0` edge case, see [STFS Package Extraction](#2.1).

Sources: [tools/extract_stfs.py:16-166]()

---

## Disc Image (XDVDFS) Extraction

Physical media and ISO backups employ the Xbox DVD File System (XDVDFS) format. The utility `tools/extract_iso.py` searches for known partition offsets (such as standard XGD2 or XGD1 offsets) or scans raw image chunks to locate the `MICROSOFT*XBOX*MEDIA` magic header [tools/extract_iso.py:21-97](). Once the partition is isolated, it parses the B-tree directory structure to recursively extract files via `extract_tree()` [tools/extract_iso.py:100-176]().

```mermaid
graph TD
    ISOFile[""ISO Binary Stream""] --> FindPart[""find_partition() [tools/extract_iso.py:33-97]""]
    FindPart --> ParseDir[""parse_dir() [tools/extract_iso.py:100-143]""]
    ParseDir --> ExtractTree[""extract_tree() [tools/extract_iso.py:146-176]""]
    ExtractTree --> OutFiles[""Extracted Game Files""]

    Sources: [tools/extract_iso.py:33-176]()
```

For details on XGD offsets, partition base calculation, and B-tree traversal rules, see [Disc Image (XDVDFS) Extraction](#2.2).

Sources: [tools/extract_iso.py:21-176]()

---

## XEX Decryption & Decompression

Xbox 360 executable files (`.xex`) are typically encrypted and compressed. Scripts like `tools/extract_pe.py` implement the XEX2 decryption pipeline—leveraging the hardcoded retail AES key to unlock per-file encryption keys stored within the security info header [tools/extract_pe.py:37-124](). Following decryption, basic blocks or LZX-compressed streams are unpacked to reconstruct the raw PE/COFF image [tools/extract_pe.py:141-189]().

For details on security info headers, AES-CBC decryption with zero IV, LZX decompression via `LZXDecoder`, and PE reconstruction, see [XEX Decryption & Decompression](#2.3).

Sources: [tools/extract_pe.py:37-189]()

---

## XEX Inspection & Triage Utilities

Before attempting static recompilation, titles undergo initial triage using standalone Python scripts. Utilities such as `tools/xex_info.py` dump optional headers, entry points, image base addresses, and imported library names [tools/xex_info.py:11-157](). Other companion helpers assist with parsing imports, discovering ABI addresses, and locating switch tables, though many of these tasks are now handled natively inside ReXGlue's internal analysis pipeline (`docs/binary-analysis.md`).

For details on header parsing scripts, import inventories, and their status relative to ReXGlue, see [XEX Inspection & Triage Utilities](#2.4).

Sources: [tools/xex_info.py:11-157]()

---

# Page: STFS Package Extraction

# STFS Package Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/extract_stfs.py](tools/extract_stfs.py)

</details>



This leaf page provides a deep technical dive into `tools/extract_stfs.py`, the utility responsible for unpacking Xbox 360 Secure Transacted File System (STFS) packages, commonly found in `LIVE`, `PIRS`, and `CON` containers [tools/extract_stfs.py:1-8](). It details container identification, structural offset calculation, file table parsing, hash-gap cluster mapping, and filesystem sanitization.

---

## 1. Container Magic and Structural Offsets

When an STFS package is processed by `extract_live_pirs`, the utility first validates the container magic bytes at the start of the file. Supported container types are `LIVE`, `PIRS`, and `CON ` [tools/extract_stfs.py:38-42](). 

After validating the magic bytes and ensuring the file size meets the minimum threshold of `0xD000` bytes [tools/extract_stfs.py:44-46](), the script inspects offset `0xC032` to read the path indicator of the first entry (`pathind`) [tools/extract_stfs.py:49-51](). This check dictates whether the internal file table and data area begin at `0xC000` or `0xD000` [tools/extract_stfs.py:52-55]().

```mermaid
graph TD
    A["Input File"] --> B["extract_live_pirs()"]
    B --> C["Read Magic bytes at 0x0"]
    C -->|LIVE / PIRS / CON| D["Check file size >= 0xD000"]
    D --> E["Read pathind at 0xC032"]
    E -->|pathind == 0xFFFF| F["Set start = 0xC000, offset = 0x1000"]
    E -->|pathind != 0xFFFF| G["Set start = 0xD000, offset = 0x2000"]
    F --> H["Proceed to File Table Parsing"]
    G --> H
```

*Sources: [tools/extract_stfs.py:38-65]()*

---

## 2. File Table Layout and Edge Cases

STFS stores metadata in a flat array of 64-byte file table entries starting at the determined base offset (`0xC000` or `0xD000`) [tools/extract_stfs.py:87-89](). 

### Handling the `start_block=0` Edge Case
Some packages specify a `start_block` (or `firstclust`) of `0` for initial entries, which could cause naive parsers to read zero blocks. To prevent this, `extract_live_pirs` reads the first cluster hint at `start + 0x2F` and allocates a generous block window (`max_ft_blocks = max(firstclust, 16)`) before reading the entire file table block map [tools/extract_stfs.py:70-76]().

```mermaid
graph TD
    A["File Table Base (start)"] --> B["Read firstclust hint at start + 0x2F"]
    B --> C["Calculate max_ft_blocks = max(firstclust, 16)"]
    C --> D["Read ft_data: 0x1000 * max_ft_blocks"]
    D --> E["Iterate entries in 64-byte chunks"]
    E --> F["Extract name_len, flags, startclust, filelen"]
```

*Sources: [tools/extract_stfs.py:70-98]()*

---

## 3. Cluster Math and Hash-Gap Skipping (`get_cluster`)

STFS volumes interleave data blocks with hash tables to maintain cryptographic integrity across the package. As a result, logical clusters do not map linearly to physical file offsets. 

The function `get_cluster(startclust, offset)` calculates the exact byte offset penalty introduced by the hash table gaps, ported directly from the `wxPirs` block reading algorithm [tools/extract_stfs.py:16-22](). Every 170 clusters, an additional hash block gap (`offset` of `0x1000` for `0xC000` base or `0x2000` for `0xD000` base) is added to the physical seek target [tools/extract_stfs.py:16-22, 58-61]().

```mermaid
graph TD
    A["get_cluster(cur_clust, offset)"] --> B{"cur_clust >= 170?"}
    B -->|Yes| C["cur_clust //= 170"]
    C --> D["rst += (cur_clust + 1) * offset"]
    D --> B
    B -->|No| E["Return accumulated rst offset"]
```

*Sources: [tools/extract_stfs.py:16-22]()*

During extraction, the real physical position of each chunk is computed dynamically [tools/extract_stfs.py:148-164]():

```python
adstart = startclust * 0x1000 + start
# Inside read loop:
realstart = adstart + get_cluster(cur_clust, offset)
infile.seek(realstart)
chunk = infile.read(min(0x1000, remaining))
```

*Sources: [tools/extract_stfs.py:148-164]()*

---

## 4. Filename Sanitization and VFS Reconstruction

STFS filenames can occasionally contain corrupted or binary data, or characters illegal on modern host operating systems (such as Windows) [tools/extract_stfs.py:111-112](). 

The script cleans extracted filenames using an explicit blacklist and sanitization loop [tools/extract_stfs.py:113-115]():

```python
_BAD = '<>:"/\\|?*'
outname = ''.join('_' if (c in _BAD or ord(c) < 0x20 or c == '') else c
                  for c in outname).rstrip(' .') or '_unnamed'
```

*Sources: [tools/extract_stfs.py:113-115]()*

Directory hierarchies are tracked using a dictionary of path indicators (`paths = {0xFFFF: ""}`) which map parent directory indices to accumulated path strings, ensuring nested packages extract into the correct directory structure [tools/extract_stfs.py:78-80, 136-145]().

*Sources: [tools/extract_stfs.py:78-145]()*

---

# Page: Disc Image (XDVDFS) Extraction

# Disc Image (XDVDFS) Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/extract_iso.py](tools/extract_iso.py)
- [tools/extract_pe.py](tools/extract_pe.py)

</details>



## Purpose and Scope
This section provides a technical deep dive into `tools/extract_iso.py`, the utility responsible for parsing Xbox 360 disc images formatted with the Xbox DVD File System (XDVDFS) [tools/extract_iso.py:1-6](). It covers disk layout formats (XGD1, XGD2), partition detection heuristics, B-tree directory parsing algorithms, and recursive tree extraction mechanics.

---

## Partition Detection and Disc Layouts
Xbox 360 optical discs and container images use distinct layout offsets depending on whether they are Xbox Game Disc format 1 (XGD1) or format 2 (XGD2). The filesystem signature is identified by the magic byte sequence `MICROSOFT*XBOX*MEDIA` (`MAGIC`) located at sector 32 (`0x10000`) relative to the game partition start [tools/extract_iso.py:21-39]().

The utility defines several known base offsets in `KNOWN_OFFSETS`:
* `0x0FD90000`: Standard XGD2 partition offset [tools/extract_iso.py:26]()
* `0x0FDA0000`: Variant XGD2 partition offset [tools/extract_iso.py:27]()
* `0x02080000`: XGD1 partition offset [tools/extract_iso.py:28]()
* `0x00000000`: Direct file start (for unpartitioned or extracted image dumps) [tools/extract_iso.py:29]()

The function `find_partition(f)` iterates through these candidate offsets [tools/extract_iso.py:44](). When `MAGIC` is located, it validates the partition by reading the root directory sector and size parameters, computing the expected root directory offset (`adjusted_base + root_sector * SECTOR_SIZE`), and verifying that non-zero data exists [tools/extract_iso.py:48-63](). If standard offsets fail, a brute-force chunk scan (`1MB` chunks up to `0x20000000`) is executed [tools/extract_iso.py:68-96]().

```mermaid
graph TD
    A["Main Execution (main)"] --> B["Open ISO File (open)"]
    B --> C["Partition Scanner (find_partition)"]
    C --> D{"Check KNOWN_OFFSETS"}
    D -->|Match MAGIC| E["Validate Root Sector & Size"]
    D -->|No Match| F["Brute-Force Chunk Scan (1MB chunks)"]
    F -->|Match MAGIC| E
    E -->|Valid Non-Zero Sample| G["Return adjusted_base / magic_off"]
    E -->|Invalid| D
```
*Sources: [tools/extract_iso.py:33-97](), [tools/extract_iso.py:179-199]()*

---

## B-Tree Directory Parsing
XDVDFS structures directories using an in-image binary search tree (B-tree). The function `parse_dir(f, sector, size, base_offset)` reads the directory table data into memory and traverses the tree nodes iteratively using a stack (`stack = [0]`) and a tracking set (`visited`) to prevent cycles [tools/extract_iso.py:100-109]().

Each node entry layout within the buffer consists of:
* `left` (2 bytes): Left child node index (`struct.unpack_from('<H')`) [tools/extract_iso.py:115-]().
* `right` (2 bytes): Right child node index (`struct.unpack_from('<H')`) [tools/extract_iso.py:116-]().
* `sector` (4 bytes): Starting sector of the file or directory (`struct.unpack_from('<I')`) [tools/extract_iso.py:117-]().
* `file_size` (4 bytes): Size of the file in bytes [tools/extract_iso.py:118-]().
* `attrs` (1 byte): File attribute flags (bit `0x10` indicates a directory) [tools/extract_iso.py:119,135]().
* `name_len` (1 byte): Length of the filename string [tools/extract_iso.py:120]().
* `name` (`name_len` bytes): ASCII-encoded filename [tools/extract_iso.py:125]().

```mermaid
graph TD
    A["Directory Reader (parse_dir)"] --> B["Seek to base_offset + sector * SECTOR_SIZE"]
    B --> C["Initialize stack=[0] and visited=set()"]
    C --> D{"Stack Not Empty?"}
    D -->|Yes| E["Pop offset from stack"]
    D -->|No| F["Return entries list"]
    E --> G{"Visited or Bounds Check?"}
    G -->|Yes| D
    G -->|No| H["Unpack Node fields: left, right, sector, size, attrs, name_len"]
    H --> I["Extract ASCII name string"]
    I --> J["Append entry dict to entries"]
    J --> K["Push left child index * 4 to stack if valid"]
    J --> L["Push right child index * 4 to stack if valid"]
    K --> D
    L --> D
```
*Sources: [tools/extract_iso.py:100-143]()*

---

## Recursive Tree Extraction
Once directory entries are returned by `parse_dir`, the recursive function `extract_tree(f, sector, size, base_offset, out_dir, prefix)` traverses the hierarchy [tools/extract_iso.py:146-176]().

* **Directories**: If an entry has the `is_dir` attribute set (`attrs & 0x10`), `os.makedirs` ensures the output subdirectory exists, and `extract_tree` is invoked recursively with an updated path prefix [tools/extract_iso.py:157-160]().
* **Files**: Regular files are written out by seeking to `base_offset + e['sector'] * SECTOR_SIZE` and streaming data in `4MB` chunks (`4 * 1024 * 1024`) until `remaining` bytes reach zero [tools/extract_iso.py:161-174]().

```mermaid
graph TD
    A["Extract Tree (extract_tree)"] --> B["Call parse_dir"]
    B --> C["Iterate entries"]
    C --> D{"Is Directory? (attrs & 0x10)"}
    D -->|Yes| E["Create Directory (os.makedirs)"]
    E --> F["Recursive Call extract_tree"]
    D -->|No| G["Create Parent Directories"]
    G --> H["Seek to file sector offset"]
    H --> I["Stream data in 4MB chunks"]
    I --> J["Write to output file path"]
    F --> C
    J --> C
```
*Sources: [tools/extract_iso.py:146-176]()*

---

# Page: XEX Decryption & Decompression

# XEX Decryption & Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/dump_pe.cpp](tools/dump_pe.cpp)
- [tools/extract_iso.py](tools/extract_iso.py)
- [tools/extract_pe.py](tools/extract_pe.py)
- [tools/extract_xex_direct.py](tools/extract_xex_direct.py)
- [tools/lzx_decompress.py](tools/lzx_decompress.py)

</details>



## Purpose and Scope
This page documents the internal mechanics of Xbox 360 XEX2 binary parsing, decryption, and decompression implemented in the toolkit. It covers the Python utilities `tools/extract_pe.py` [tools/extract_pe.py:1-35](), `tools/extract_xex_direct.py` [tools/extract_xex_direct.py:1-10](), `tools/lzx_decompress.py` [tools/lzx_decompress.py:1-10](), and the C++ helper `tools/dump_pe.cpp` [tools/dump_pe.cpp:1-10](). These tools handle XEX2 header inspection, extraction from STFS/ISO containers, retail AES-CBC key application, block-level and LZX decompression, and final PE/COFF reconstruction.

Sources:
- `tools/extract_pe.py`
- `tools/extract_xex_direct.py`
- `tools/lzx_decompress.py`
- `tools/dump_pe.cpp`

---

## 1. XEX2 Binary Layout & Optional Headers
XEX2 executables encapsulate PE/COFF images wrapped in proprietary headers, security descriptors, and optional header arrays. The primary entry point for parsing these structures is found in `tools/extract_pe.py` [tools/extract_pe.py:58-91]() and `tools/extract_xex_direct.py` [tools/extract_xex_direct.py:42-60]().

An XEX2 file begins with a 24-byte main header:
- **Magic**: `b'XEX2'` (4 bytes) [tools/extract_pe.py:59]()
- **Module Flags**: (4 bytes) [tools/extract_xex_direct.py:51]()
- **PE Data Offset**: (4 bytes, Big-Endian) pointing to the start of the embedded PE payload [tools/extract_pe.py:63]()
- **Security Info Offset**: (4 bytes, Big-Endian) pointing to signatures and encryption keys [tools/extract_pe.py:64]()
- **Optional Header Count**: (4 bytes, Big-Endian) [tools/extract_pe.py:65]()

Optional headers follow immediately at offset `0x18`. Each optional header consists of an 8-byte structure containing a combined identifier/size field and a value or data offset [tools/extract_xex_direct.py:73-87](). Key optional headers identified during extraction include:
- **File Format Info (FFI)** (`0x00020001`): Points to compression and encryption parameters [tools/extract_pe.py:82-83](), [tools/extract_xex_direct.py:91]()
- **Entry Point** (`0x00030000`): The guest execution entry point address [tools/extract_pe.py:84-85](), [tools/extract_xex_direct.py:93]()
- **Image Base Address** (`0x000181FF`): Desired virtual memory load base (commonly `0x82000000` or high-base equivalents) [tools/extract_pe.py:86-87](), [tools/extract_xex_direct.py:99]()
- **Original PE Name** (`0x00080001`) [tools/extract_xex_direct.py:96]()

```mermaid
graph TD
    XEX["XEX2 File Data"] --> MH["Main Header @ 0x00"]
    MH --> Magic["Magic: 'XEX2'"]
    MH --> PEDef["PE Data Offset"]
    MH --> SecOff["Security Info Offset"]
    MH --> OptCnt["Optional Header Count"]
    XEX --> OptHeaders["Optional Headers @ 0x18"]
    OptHeaders --> FFI["File Format Info (FFI)"]
    OptHeaders --> EP["Entry Point"]
    OptHeaders --> Base["Image Base Address"]
    OptHeaders --> OrigName["Original PE Name"]
```
Sources:
- `tools/extract_pe.py`
- `tools/extract_xex_direct.py`

---

## 2. Decryption Pipeline (AES-CBC & Retail Key)
Retail Xbox 360 binaries are encrypted using a two-tier AES-CBC scheme. `tools/extract_pe.py` implements this decryption routine [tools/extract_pe.py:36-138]().

1. **Retail Key**: A hardcoded 128-bit Xbox 360 retail AES key (`XEX2_RETAIL_KEY`) is stored as a constant byte array [tools/extract_pe.py:37-40]().
2. **File Key Decryption**: The security info block contains a per-file AES key at offset `SEC_AES_KEY_OFFSET` (`0x150`) relative to the security info structure [tools/extract_pe.py:44](), [tools/extract_pe.py:113-115](). This encrypted key is decrypted using `XEX2_RETAIL_KEY` via AES-CBC with a blank IV (`AES_BLANK_IV`) [tools/extract_pe.py:118-121]().
3. **PE Payload Decryption**: The decrypted per-file key is then used to decrypt the raw PE data segment (extending from `pe_data_offset` to EOF) using AES-CBC with a zero IV [tools/extract_pe.py:126-135]().

```mermaid
graph TD
    Sub["tools/extract_pe.py:decrypt_xex2"] --> SecInfo["Security Info @ sec_info_offset"]
    SecInfo --> EncKey["Encrypted File Key @ 0x150"]
    Retail["tools/extract_pe.py:XEX2_RETAIL_KEY"] --> AES1["Crypto.Cipher.AES (CBC)"]
    EncKey --> AES1
    AES1 --> FileKey["Decrypted File Key"]
    FileKey --> AES2["Crypto.Cipher.AES (CBC)"]
    RawPE["Raw PE Payload @ pe_data_offset"] --> AES2
    AES2 --> DecryptedPE["Decrypted PE Stream"]
```
Sources:
- `tools/extract_pe.py`

---

## 3. Decompression Engines (Basic Blocks & LZX)
Following decryption, XEX2 payloads may undergo block-level or LZX compression based on the `comp_type` flag read from the File Format Info (FFI) [tools/extract_pe.py:98-105]().

### Basic Block Compression (`comp_type == 1`)
Basic block descriptors are located immediately after the 8-byte FFI header [tools/extract_pe.py:145-149](). Each descriptor consists of:
- `data_size` (4 bytes, BE): Size of the compressed/raw block chunk [tools/extract_pe.py:151]()
- `zero_size` (4 bytes, BE): Number of zero-filled bytes following the block [tools/extract_pe.py:152]()
A descriptor pair of `{0, 0}` terminates the list [tools/extract_pe.py:153-154](). The engine iterates through each block, copying `data_size` bytes from the decrypted stream and padding with `zero_size` null bytes [tools/extract_pe.py:167-183]().

### LZX Compression (`comp_type == 2`)
For compressed executables utilizing Microsoft's LZX algorithm, `tools/lzx_decompress.py` provides a complete stateful decompressor [tools/lzx_decompress.py:216-219](). It includes:
- `_BitBuffer`: An unbounded Python integer bitstream reader consuming 16-bit little-endian words MSB-first [tools/lzx_decompress.py:67-118]().
- Huffman table generators (`_make_decode_table`, `_read_huff_sym`) replicating the WinCE LZX reference implementation [tools/lzx_decompress.py:124-210]().
- `LZXDecoder`: Manages sliding window buffers, window size slots, and translation of match-lengths [tools/lzx_decompress.py:216-219]().

```mermaid
graph TD
    Stream["Decrypted PE Payload"] --> CheckComp{Compression Type}
    CheckComp -->|comp_type == 1| Basic["Basic Block Decompression tools/extract_pe.py"]
    CheckComp -->|comp_type == 2| LZX["LZX Decompression tools/lzx_decompress.py"]
    Basic --> Blocks["Parse {data_size, zero_size} Descriptors"]
    Blocks --> Recon["Reconstructed PE Image"]
    LZX --> Buf["_BitBuffer & LZXDecoder"]
    Buf --> Win["Sliding Window Restoration"]
    Win --> Recon
```
Sources:
- `tools/extract_pe.py`
- `tools/lzx_decompress.py`

---

## 4. PE/COFF Reconstruction & C++ Integration (`dump_pe.cpp`)
To transition from Python-based utility extraction to native processing, `tools/dump_pe.cpp` provides a C++ utility that links directly against XenonRecomp's utility libraries [tools/dump_pe.cpp:1-10]().

The tool performs the following lifecycle:
1. Reads the raw XEX2 file into a standard vector buffer [tools/dump_pe.cpp:18-29]().
2. Invokes `Xex2LoadImage(xex.data(), xex.size())` provided by `xex.h` [tools/dump_pe.cpp:32]() to handle parsing, validation, decryption, and decompression natively.
3. Inspects the resulting `Image` struct (`img.size`, `img.base`, `img.entry_point`, and section headers) [tools/dump_pe.cpp:38-44]().
4. Serializes the fully reconstructed PE/COFF binary image to disk (`output.bin`) [tools/dump_pe.cpp:46-53]().

```mermaid
graph TD
    Main["tools/dump_pe.cpp:main"] --> ReadFile["Read XEX File into Buffer"]
    ReadFile --> LoadImg["XenonUtils: Xex2LoadImage"]
    LoadImg --> Inspect["Inspect Image struct & Sections"]
    Inspect --> WriteBin["Write Reconstructed PE to output.bin"]
```
Sources:
- `tools/dump_pe.cpp`

---

# Page: XEX Inspection & Triage Utilities

# XEX Inspection & Triage Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/binary-analysis.md](docs/binary-analysis.md)
- [tools/extract_switch_tables.py](tools/extract_switch_tables.py)
- [tools/find_abi_addrs.py](tools/find_abi_addrs.py)
- [tools/find_missing_vtable_funcs.py](tools/find_missing_vtable_funcs.py)
- [tools/parse_xex_imports.py](tools/parse_xex_imports.py)
- [tools/xex_info.py](tools/xex_info.py)

</details>



## Purpose and Scope
This page details the Python utility scripts located in `tools/` designed for inspecting, parsing, and triaging Xbox 360 XEX2 binaries and extracted PE images (`tools/xex_info.py`, `tools/parse_xex_imports.py`, `tools/find_abi_addrs.py`, `tools/extract_switch_tables.py`, and `tools/find_missing_vtable_funcs.py`). It also reviews how these scripts correspond to the manual analysis documented in `docs/binary-analysis.md`, and explains which of these functions have been superseded by the automated container, XEX parsing, and function analysis built directly into ReXGlue v0.8.0.

Sources: `tools/xex_info.py:1-157()`, `docs/binary-analysis.md:1-105()`

---

## XEX Header & Metadata Dumping (`tools/xex_info.py`)
`tools/xex_info.py` parses the binary structure of an Xbox 360 XEX2 executable [tools/xex_info.py:1-157](). It reads the main XEX header, verifies the `XEX2` magic bytes, extracts module flags, PE data offsets, and security info (including RSA signatures and SHA1 image hashes), and iterates through optional headers [tools/xex_info.py:11-157]().

### Key Functions and Data Flow
- `read_xex_info(xex_path)`: Opens the binary file, checks `b'XEX2'` magic, and extracts header counts and security block pointers [tools/xex_info.py:11-50]().
- **Optional Header Dispatcher**: Loops through `header_count` optional headers, identifying known structures like `EXECUTION_INFO_TABLE`, `IMAGE_BASE_ADDRESS` (`0x00010201`), `ORIGINAL_BASE_ADDRESS` (`0x000183FF`), `IMPORT_LIBRARIES` (`0x000103FF`), `ENTRY_POINT` (`0x00030000`), `TLS_INFO` (`0x00040006`), and `STATIC_LIBRARIES` (`0x000405FF`) [tools/xex_info.py:51-157]().

```mermaid
graph TD
    A["read_xex_info(xex_path)"] --> B{"data[:4] == XEX2?"}
    B -->|Yes| C["Unpack Header Fields & security_offset"]
    B -->|No| D["Exit: Not a valid XEX2 file"]
    C --> E["Iterate header_count Optional Headers"]
    E --> F{"header_id type"}
    F -->|0x00030000| G["Extract ENTRY_POINT"]
    F -->|0x00010201| H["Extract IMAGE_BASE_ADDRESS"]
    F -->|0x000103FF| I["Parse IMPORT_LIBRARIES & String Table"]
    F -->|0x000405FF| J["Parse STATIC_LIBRARIES & Version info"]
```
Sources: `tools/xex_info.py:1-157()`

---

## Import Table Parsing & Ordinal Resolution (`tools/parse_xex_imports.py`)
`tools/parse_xex_imports.py` extracts the `IMPORT_LIBRARIES` optional header block from an XEX2 file and maps kernel and XAM ordinals to human-readable function names using internal dictionaries (`XBOXKRNL_ORDINALS` and `XAM_ORDINALS`) [tools/parse_xex_imports.py:1-154]().

### Key Dictionaries and Implementation
- `XBOXKRNL_ORDINALS`: Maps numeric ordinals (e.g., `3` for `DbgPrint`, `162` for `NtCreateFile`, `640` for `XInputGetCapabilities`) to symbol names [tools/parse_xex_imports.py:7-66]().
- `XAM_ORDINALS`: Maps XAM system ordinals (e.g., `3` for `XamEnumerate`, `72` for `XamUserGetSigninState`) [tools/parse_xex_imports.py:68-88]().
- `parse_xex_imports(xex_path)`: Locates the `0x000103FF` optional header, parses string tables with 4-byte alignment, and iterates through library descriptors [tools/parse_xex_imports.py:91-154]().

```mermaid
graph TD
    A["parse_xex_imports(xex_path)"] --> B["Locate IMPORT_LIBRARIES Header 0x000103FF"]
    B --> C["Read String Table & Library Count"]
    C --> D["Iterate Each Library Record"]
    D --> E["Lookup Ordinal in XBOXKRNL_ORDINALS & XAM_ORDINALS"]
    E --> F["Output Resolved Symbol Names"]
```
Sources: `tools/parse_xex_imports.py:1-154()`

---

## ABI Register Save/Restore Discovery (`tools/find_abi_addrs.py`)
`tools/find_abi_addrs.py` scans a decompressed PE image (`pe_image.bin`) for standard PowerPC ABI helper routines required by the Xbox 360 runtime [tools/find_abi_addrs.py:1-211]().

### Recognized ABI Helpers
- `__savegprlr_14` / `__restgprlr_14`: Saves/restores GPRs 14–31 and the Link Register using `std`/`ld` instructions relative to `r1` [tools/find_abi_addrs.py:52-146]().
- `__savefpr_14` / `__restfpr_14`: Saves/restores FPRs 14–31 using `stfd`/`lfd` with `r12` as the base register [tools/find_abi_addrs.py:149-211]().
- `__savevmx_14` / `__savevmx_64`: VMX vector register save/restore helpers.

```mermaid
graph TD
    A["find_abi_addrs.py pe_image.bin"] --> B["find_savegprlr_14(data)"]
    A --> C["find_restgprlr_14(data)"]
    A --> D["find_savefpr_14(data)"]
    A --> E["find_restfpr_14(data)"]
    B --> F["Match std r14..r31 sequence + stw r12, -8(r1) + blr"]
    D --> G["Match stfd f14..f31 sequence + blr with r12 base"]
```
Sources: `tools/find_abi_addrs.py:1-211()`

---

## Switch Table Extraction (`tools/extract_switch_tables.py`)
`tools/extract_switch_tables.py` scans `pe_image.bin` for PowerPC switch-dispatch instruction sequences, tracing backward to extract switch tables and generate TOML configuration stubs [tools/extract_switch_tables.py:1-194]().

### Pattern Recognition and Data Flow
- **Dispatch Pattern**: Searches for the sequence `add r12,r12,r0` (`7D8C0214`), `mtctr r12` (`7D8903A6`), `bctr` (`4E800420`) [tools/extract_switch_tables.py:15-17]().
- `find_switch_info(...)`: Walks backward from the dispatch sequence to decode `lis`/`addi` pairs for base address computation, inspects `lhzx`/`lbzx` load instructions for entry types (`u16` or `u8`), detects post-load scaling (`rlwinm`), and locates table bounds to format `[[switch]]` entries [tools/extract_switch_tables.py:56-194]().

```mermaid
graph TD
    A["Scan pe_image.bin for PATTERN: add r12,r12,r0 + mtctr + bctr"] --> B["find_switch_info(data, add_offset)"]
    B --> C["Step 1: Trace backward for base_addr lis/addi pair"]
    C --> D["Step 2: Find table load lhzx/lbzx (u16/u8)"]
    D --> E["Step 3: Check post-load rlwinm scaling factor"]
    E --> F["Step 4: Find table_addr base offset"]
    F --> G["Generate [[switch]] TOML Configuration"]
```
Sources: `tools/extract_switch_tables.py:1-194()`

---

## Missing VTable Function Detection (`tools/find_missing_vtable_funcs.py`)
`tools/find_missing_vtable_funcs.py` scans the data section of a PE image for big-endian 32-bit pointers falling within the code range that are absent from the generated `*_init.cpp` function table [tools/find_missing_vtable_funcs.py:1-174]().

### Analysis Logic
- `detect_pe_sections(...)`: Parses PE headers (`MZ`, `PE\x00\x00`, section headers) to determine code and data boundaries [tools/find_missing_vtable_funcs.py:25-71]().
- `parse_function_table(...)`: Parses existing function addresses out of `*_init.cpp` using regular expressions [tools/find_missing_vtable_funcs.py:74-83]().
- `classify_entry(...)`: Distinguishes between genuine functions (`FUNC`) and 2-instruction C++ virtual adjustor thunks (`THUNK`, using `addi r3,r3,offset; b target`) [tools/find_missing_vtable_funcs.py:86-115]().

```mermaid
graph TD
    A["find_missing_vtable_funcs.py pe_image.bin init.cpp"] --> B["detect_pe_sections() & parse_function_table()"]
    B --> C["Scan data section for 4-byte aligned pointers in code range"]
    C --> D["Filter out pointers already present in recompiled function table"]
    D --> E["classify_entry() -> THUNK vs FUNC"]
    E --> F["Report VTable clusters & missing function candidates"]
```
Sources: `tools/find_missing_vtable_funcs.py:1-174()`

---

## Manual Triage Documentation Reference (`docs/binary-analysis.md`)
`docs/binary-analysis.md` records manual triage notes for titles like *The Simpsons Arcade* (Title ID `0x584111FA`) [docs/binary-analysis.md:1-104](). It details STFS container properties, XEX format parameters (big-endian PowerPC, base address `0x82000000`, entry point `0x8214DB50`), and PE section layouts (`.rdata`, `.pdata`, `.text`, `.data`, `.idata`, etc.) [docs/binary-analysis.md:1-57]().

| Section | Virtual Address | VSize | Raw Size | Flags |
|---|---|---|---|---|
| `.rdata` | `0x82000400` | `0x09414C` | `0x094200` | IDATA, R |
| `.text` | `0x820A0000` | `0x237350` | `0x237400` | CODE, X, R |
| `.data` | `0x822E0000` | `0x0D45D4` | `0x02FC00` | IDATA, R, W |
| `.idata` | `0x823C0000` | `0x0003C4` | `0x000400` | IDATA, R, W |

Sources: `docs/binary-analysis.md:1-105()`

---

## Supersession by ReXGlue v0.8.0 Internal Analysis
While these standalone Python utilities (`tools/xex_info.py`, `tools/extract_switch_tables.py`, etc.) were essential for manual triage and early toolchain versions, ReXGlue v0.8.0 integrates these capabilities directly into its compilation pipeline [docs/binary-analysis.md:3-6]().

```mermaid
graph TD
    subgraph "Legacy Manual Pipeline"
        A1["tools/xex_info.py"] --> B1["Manual Header Inspection"]
        A2["tools/extract_switch_tables.py"] --> B2["Manual TOML Generation"]
        A3["tools/find_abi_addrs.py"] --> B3["ABI Discovery"]
    end
    subgraph "ReXGlue v0.8.0 SDK"
        C1["ReXGlue Internal Analysis Engine"] --> D1["Automated Container & XEX Parsing"]
        C1 --> D2["Automatic Jump Table & Vtable Discovery"]
        C1 --> D3["Built-in Function & Symbol Resolution"]
    end
```
Sources: `docs/binary-analysis.md:3-6()`

---

# Page: Batch Recompilation Harness

# Batch Recompilation Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



The `tools/harness/recomp_harness.py` script provides a library-wide automation framework designed to batch-run the ReXGlue v0.8.0 static recompilation pipeline across an entire Xbox 360 game or XBLA library [tools/harness/recomp_harness.py:1-7](). By generalizing the compilation loop into isolated, resumable, and timed executions, the harness transforms one-off observations into a structured compatibility matrix and a robust catalog of recurring failure modes [tools/harness/recomp_harness.py:4-17](), `[tools/harness/README.md:1-6]()`.

Title Evaluation Tiers & Pipeline Funnel
```mermaid
graph TD
    subgraph "Execution Tiers"
        T1["Tier1ExtractProfile"]
        T2["Tier2Codegen"]
        T3["Tier3Build"]
        T4["Tier4Boot"]
    end
    subgraph "Core Functions"
        SE["stage_extract"]
        SC["stage_codegen"]
        SB["stage_build"]
        SBT["stage_boot"]
    end
    T1 --> SE
    T2 --> SC
    T3 --> SB
    T4 --> SBT
```
Sources: `[tools/harness/recomp_harness.py:9-16]()`, `[tools/harness/README.md:10-15]()`

## 3.1. Harness Pipeline Stages

The harness organizes execution into distinct tiers ranging from rapid metadata extraction to full emulated execution [tools/harness/recomp_harness.py:9-16](). Each stage runs within an isolated workspace directory, leveraging controlled subprocess execution with strict timeouts to prevent hanging binaries or compiler lockups [tools/harness/recomp_harness.py:15-16](), `[tools/harness/recomp_harness.py:55-66]()`.

For details on workspace layout, subprocess handling, timeouts, and individual stage internals (`stage_extract`, `stage_profile`, `stage_codegen`, `stage_build`, and `stage_boot`), see [Harness Pipeline Stages](#3.1).

Sources: `[tools/harness/recomp_harness.py:9-16]`, `[tools/harness/recomp_harness.py:55-66]`, `[tools/harness/README.md:8-16]()`

## 3.2. Auto-Resolve and Divergence Guards

Static analysis of raw XEX binaries frequently encounters unresolved jump targets and unrecognized function boundaries. The harness implements an automated feedback loop that parses `UnresolvedCall` errors from ReXGlue codegen outputs, injects corresponding entry hints into `[entrypoint.functions]` configuration blocks, and re-runs codegen up to a specified iteration limit [tools/harness/README.md:17-22](). Additionally, import inventories are systematically harvested from generated `*_init.h` header files rather than relying solely on legacy ordinal parsing [tools/harness/README.md:24-26]().

For details on hint injection, iteration ceilings, `--max-hints`/`--diverge-round` bail conditions, and header-based import harvesting, see [Auto-Resolve and Divergence Guards](#3.2).

Sources: `[tools/harness/README.md:17-26]()`

## 3.3. Reporting & XBLA Triage Findings

Per-title telemetry, timing metrics, error traces, and import profiles are persisted to structured JSON files under the results workspace [tools/harness/recomp_harness.py:15-16](), `[tools/harness/README.md:45-48]()`. The reporting command aggregates these individual records into a comprehensive dashboard (`REPORT.md`), highlighting global statistics such as extraction success rates, codegen failure catalogs, high-base memory layout distribution, linker cohorts, and runtime boot progressions [tools/harness/README.md:49-53]() setting the baseline for toolkit improvements.

Harness Execution & Aggregation Data Flow
```mermaid
graph LR
    RAR["LibraryRARArchive"] --> EH["stage_extract"]
    EH --> STFS["STFSContainer"]
    STFS --> XEX["default.xex"]
    XEX --> CG["stage_codegen"]
    CG --> JS["results_json"]
    JS --> RP["cmd_report"]
    RP --> REP["REPORT.md"]
```
Sources: `[tools/harness/recomp_harness.py:95-164]`, `[tools/harness/README.md:45-53]()`

For details on aggregate reporting structures, extraction/codegen success metrics, the XUsbcam linker cohort, high-base address anomalies, and identified framework defects, see [Reporting & XBLA Triage Findings](#3.3).

Sources: `[tools/harness/recomp_harness.py:15-16]`, `[tools/harness/README.md:45-53]()`

---

# Page: Harness Pipeline Stages

# Harness Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



This page details the implementation internals of the batch recompilation harness located in `tools/harness/recomp_harness.py`. The harness automates the ReXGlue v0.8.0 pipeline across a large title library, turning one-off observations into a structured compatibility matrix and a catalog of recurring failure modes.

---

## Workspace Layout & Per-Title Isolation

The harness isolates each processed title into a distinct working directory derived from its archive stem. This guarantees that one title's failure, residual file clutter, or workspace corruption never impacts subsequent tasks or aborts the batch.

During execution, temporary staging directories such as `_raw` (for raw archive extraction outputs) and `_stfs` (for unpacked STFS filesystem containers) are initialized and explicitly purged before and after processing phases to maintain minimal disk footprints.

```
Title Isolation & Workspace Layout Flow
----------------------------------------

[rar: Path] --> title_id() --> [work: Path]
                                  |
            +---------------------+---------------------+
            |                     |                     |
     [_raw: Path]          [_stfs: Path]         [default.xex]
     (7-Zip Output)      (STFS Extracted)      (Target Binary)
     (Purged Post-Run)   (Purged for Triage)   (Retained for Codegen)
```
Sources: `tools/harness/recomp_harness.py:68-70`, `tools/harness/recomp_harness.py:95-102`

---

## Subprocess Handling & Timeout Management

To prevent hung compiler processes, infinite loops, or interactive command prompts from stalling a multi-title batch run, all external tool invocations are channeled through a robust helper function, `run()`.

The `run()` function wraps `subprocess.run()`, enforcing strict timeouts, capturing standard output and error streams as text with replacement error handling for invalid encodings, and intercepting exceptions such as `subprocess.TimeoutExpired` or general runtime faults.

```
Subprocess Execution & Timeout Architecture
-------------------------------------------

[run(cmd, timeout, cwd, env)]
           |
           +---> subprocess.run(..., capture_output=True, text=True)
           |         |
           |         +---> [Success / Exit Code != 0] ---> Return (rc, stdout, stderr, duration)
           |         |
           |         +---> [TimeoutExpired] ----------> Return (124, stdout, "TIMEOUT", duration)
           |         |
           |         +---> [Exception] ---------------> Return (-1, "", error_msg, duration)
```
Sources: `tools/harness/recomp_harness.py:55-66`

---

## Stage-by-Stage Pipeline Internals

The recompilation harness breaks execution down into sequential stages with escalating cost and resource demands. Tiers 1 and 2 handle lightweight static triage across the whole library, while Tiers 3 and 4 handle opt-in compilation and boot testing.

### Stage 1: Extraction (`stage_extract`)

The `stage_extract` function handles the initial ingestion of raw container archives (such as `.rar` or `.zip` files) and isolates the primary Xbox 360 executable (`default.xex`).

1. **Archive Ingestion**: Executes 7-Zip via the configured binary path to unpack the archive into a temporary `_raw` directory (`tools/harness/recomp_harness.py:103`).
2. **Container Identification**: Scans extracted files for valid STFS package magic bytes (`LIVE`, `PIRS`, `CON`) to locate the primary container, prioritizing larger files (`tools/harness/recomp_harness.py:116-129`).
3. **STFS Unpacking**: Invokes `tools/extract_stfs.py` as a subprocess to unpack the package contents into an `_stfs` workspace (`tools/harness/recomp_harness.py:134-135`).
4. **Executable Resolution**: Searches the unpacked filesystem for `default.xex` or fallback `.xex` files, copying the target binary to the primary title workspace (`tools/harness/recomp_harness.py:142-155`).

Sources: `tools/harness/recomp_harness.py:95-164`, `tools/harness/README.md:10-12`

### Stage 2: Profiling & Codegen (`stage_profile` & `stage_codegen`)

Following extraction, the harness profiles the binary header properties (such as base address, image size, and entry points) and prepares the ReXGlue project scaffolding.

* **Auto-Resolve Integration**: ReXGlue v0.8.0 code generation can fail fatally on `UnresolvedCall` instances—branches where the static scanner cannot identify a valid target function. The harness includes an auto-resolve mechanism that parses these missing targets, injects `[entrypoint.functions]` hints into the title manifest, and re-runs codegen iteratively up to a defined ceiling (`tools/harness/README.md:17-22`).
* **Import Inventory**: Harvests dependencies directly from ReXGlue's resolved `*_init.h` header files (`__imp__NAME`) rather than relying on raw ordinal-based heuristics (`tools/harness/README.md:24-26`).

Sources: `tools/harness/README.md:13`, `tools/harness/README.md:17-26`

### Stage 3: Build (`stage_build`) — Opt-In

The build stage compiles the generated C++ source tree into a native binary. Because this stage requires heavy compiler toolchains, it is strictly opt-in and executed only when requested.

* **Environment Setup**: Initializes the Visual Studio development shell environment (`vsdevshell`) to configure MSVC paths, include directories, and link flags.
* **CMake Orchestration**: Configures the project build directory via CMake, invoking Ninja or MSBuild alongside LLVM/Clang components to process recompiled translation units.
* **Artifact Retention**: When invoked with `--keep-generated`, build intermediaries and generated source files are preserved for post-mortem debugging.

Sources: `tools/harness/README.md:14`, `tools/harness/README.md:33-35`

### Stage 4: Boot (`stage_boot`) — Opt-In

The final stage attempts a timed execution of the compiled native binary within the host environment.

* **Runtime Launch**: Spawns the executable with a strict time limit to capture early initialization behavior, window creation, and runtime hooks.
* **Furthest Stage Tracking**: Monitors execution output to record the furthest reached lifecycle stage, populating compatibility histograms and identifying crash signatures or missing symbol traps (`tools/harness/README.md:15`, `tools/harness/README.md:52`).

Sources: `tools/harness/README.md:15`, `tools/harness/README.md:52`

---

## Pipeline Architecture & Data Flow

The following diagram illustrates how the batch harness orchestrates files, subprocesses, and pipeline tiers across the codebase entities.

```
Pipeline Stage Data Flow & Code Entities
----------------------------------------

[recomp_harness.py]
       |
       +---> [stage_extract()]
       |         |
       |         +---> run(sevenzip) ----> [archive]
       |         +---> extract_stfs.py --> [stfs_out]
       |         +---> [default.xex]
       |
       +---> [stage_profile()]
       |         |
       |         +---> xex_info.py ------> [Headers / Image Base]
       |
       +---> [stage_codegen()]
       |         |
       |         +---> rexglue init ------> [Scaffolding]
       |         +---> rexglue codegen --> [UnresolvedCall Hints]
       |
       +---> [stage_build()] (Opt-In)
       |         |
       |         +---> vsdevshell.ps1 ---> [MSVC / LLVM Env]
       |         +---> CMake / Ninja ------> [Native Binary]
       |
       +---> [stage_boot()] (Opt-In)
                 |
                 +---> [Runtime Execution] -> [Furthest Stage Metric]
```
Sources: `tools/harness/recomp_harness.py:35-164`, `tools/harness/README.md:10-15`

---

# Page: Auto-Resolve and Divergence Guards

# Auto-Resolve and Divergence Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/overlay/manifest-overrides.example.toml](templates/overlay/manifest-overrides.example.toml)
- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



This page details the implementation and logic behind the auto-resolve loop and divergence guards utilized in the batch recompilation harness (`tools/harness/recomp_harness.py`). These mechanisms automate the discovery and remediation of fatal codegen errors—specifically `UnresolvedCall` faults—and harvest precise import inventories from ReXGlue output artifacts.

---

## 1. The Codegen `UnresolvedCall` Defect

In ReXGlue v0.8.0, the static code analyzer builds function boundaries by scanning control flow graphs from known entrypoints. When the scanner encounters a branch target that does not fall within any detected function boundary, it halts codegen with a fatal error:

```
UnresolvedCall: 0xTARGET from 0xSITE: b 0xTARGET - target not in any function
```

Manually tracking down every missing function boundary across an entire library of Xbox 360 titles is intractable. To solve this, the batch harness automates the detection of these errors and injects entry hints directly into the manifest configuration (`[entrypoint.functions]`) [tools/harness/README.md:17-22]().

```toml
[entrypoint.functions]
0x8207D730 = {}                      # entry-only hint: let discovery seal it
# 0x821A03F8 = { end = 0x821A0500 }  # force an end (e.g. a mis-detected giant fn)
# 0x82173508 = { size = 0x938 }      # force a size
```
*Sources: [templates/overlay/manifest-overrides.example.toml:17-27](), [tools/harness/README.md:17-22]()*

---

## 2. Auto-Resolve Loop & Iteration Guards

The harness implements an iterative auto-resolve loop during the codegen stage (`stage_codegen`). When a codegen run fails due to an `UnresolvedCall`, the harness parses the standard error output, extracts the offending target addresses, injects them into the title's TOML manifest under `[entrypoint.functions]`, and re-runs codegen [tools/harness/README.md:17-22]().

To prevent infinite loops or runaway hint inflation on malformed binaries, the system relies on strict guards:
* **Iteration Limits (`--max-codegen-iters`)**: Bounds the maximum number of auto-resolve repair rounds [tools/harness/README.md:43]().
* **Hint Bails (`--max-hints`)**: Halts auto-resolution if the number of injected hints exceeds a safety threshold, indicating structural disassembly divergence rather than missing entry points.
* **Divergence Rounds (`--diverge-round`)**: Detects cyclic or conflicting hint additions where subsequent iterations fail on new or oscillating targets.

### Auto-Resolve Data Flow

The diagram below illustrates how raw codegen errors flow through the harness parser, update the project manifest, and drive subsequent iteration passes.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A[rexglue_codegen] -->|Emits Error| B[ParseUnresolvedCall]
        B -->|Extracts Address| C[ManifestInjector]
        C -->|Updates TOML| D["[entrypoint.functions]"]
        D -->|Feeds Next Pass| A
    end

    subgraph "Divergence Guard Space"
        B -->|Check Limits| E{Max Iters / Max Hints Reached?}
        E -- Yes --> F[Abort And Flag Divergence]
        E -- No --> A
    end
```
*Sources: [tools/harness/README.md:17-26](), [templates/overlay/manifest-overrides.example.toml:1-33]()*

---

## 3. Import Inventory Harvesting from `*_init.h`

Traditional parsing utilities (such as `parse_xex_imports.py`) often emit raw ordinals or unreliable symbol names when inspecting Xbox 360 executable headers. 

The harness bypasses this limitation by harvesting import inventories directly from ReXGlue's resolved output artifacts. Once codegen completes successfully, the harness inspects the generated `*_init.h` header files for `__imp__NAME` patterns. This extracts authoritative, fully-resolved symbol names (e.g., `XUsbcamCreate`) mapped to their exact usage across the title [tools/harness/README.md:24-26]().

### Harness Execution and Harvesting Pipeline

```mermaid
graph TD
    subgraph "Extraction & Initialization"
        G[STFSArchive] -->|Extracts| H[default.xex]
        H -->|Runs| I[rexglue_init]
    end

    subgraph "Codegen and Harvesting"
        I -->|Generates Manifest| J[ManifestTOML]
        J -->|Executes Codegen| K[CodegenPass]
        K -->|Produces Headers| L["*_init.h"]
        L -->|Harvests Symbols| M[__imp__NAME Inventory]
    end
```
*Sources: [tools/harness/recomp_harness.py:1-164](), [tools/harness/README.md:24-26]()*

---

## Sources
- [tools/harness/README.md:1-55]()
- [tools/harness/recomp_harness.py:1-164]()
- [templates/overlay/manifest-overrides.example.toml:1-33]()

---

# Page: Reporting & XBLA Triage Findings

# Reporting & XBLA Triage Findings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/xbla-triage-findings.md](docs/xbla-triage-findings.md)
- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



## Purpose and Scope

This page details the reporting mechanism, aggregation output structure (`REPORT.md`), and the empirical results gathered from running batch recompilation triage across the Xbox Live Arcade (XBLA) library using ReXGlue v0.8.0. It documents pipeline completion rates, the identification of the pervasive `XUsbcam` linker cohort, architectural anomalies such as high-base titles and emulation-wrapper giant functions, and codegen defects like undeclared labels and divergence loops handled by `tools/harness/recomp_harness.py` [tools/harness/recomp_harness.py:1-22]().

Sources: [tools/harness/recomp_harness.py:1-22](), [tools/harness/README.md:1-8]()

---

## 1. Harness Aggregation & Report Generation

The harness aggregates structured per-title JSON records located in `<out>/results/<id>.json` into a centralized report dashboard (`REPORT.md`) [tools/harness/README.md:45-53](). This dashboard presents library-wide statistics, including image base distribution, import inventories harvested directly from resolved `*_init.h` files (`__imp__NAME`), missing link symbols, and runtime stage progress histograms [tools/harness/README.md:24-26, 45-53]().

```mermaid
graph TD
    subgraph "Natural Language Space: Title Library"
        A["XBLA Title Library Archive"] --> B["Per-Title JSON Results"]
    end
    subgraph "Code Entity Space: Harness & Reporting"
        B --> C["recomp_harness.py"]
        C --> D["load_sdk_ordinals()"]
        C --> E["stage_extract()"]
        C --> F["REPORT.md Aggregator"]
        F --> G["Compatibility Matrix Dashboard"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Harness aggregation data flow from raw titles to the generated report dashboard.*

Sources: [tools/harness/recomp_harness.py:73-91](), [tools/harness/README.md:45-53]()

---

## 2. Pipeline Funnel & Extraction/Codegen Rates

Execution across a sample of 747 XBLA titles yields a well-defined pipeline attrition funnel. Extraction achieves approximately 97% success, where failures are predominantly episodic or DLC packages (e.g., Telltale titles, Minecraft Story Mode) containing content assets but no standalone executable (`default.xex`), categorizing them correctly as non-recompilation targets [docs/xbla-triage-findings.md:13-17]().

| Stage | Success Rate | Failure Characteristics & Notes |
|---|---|---|
| Extract | ~97% | Missing `default.xex`; episodic/DLC content containers without executables. |
| Codegen (Raw) | ~16% | Standard `rexglue codegen` encounters unplaced branch targets (`UnresolvedCall`). |
| Codegen (Auto-Resolve) | **~99%** | Enabled via harness `[entrypoint.functions]` hint injection loop. |

Sources: [docs/xbla-triage-findings.md:13-22]()

---

## 3. The XUsbcam Linker Cohort & Default Stubs

During tier-3 build and link evaluations across the library, empirical analysis revealed a single pervasive missing kernel export dependency: the **XUsbcam (Vision Camera) API** [docs/xbla-triage-findings.md:25-32](). 

* **Prevalence:** Imported by approximately **26% of all XBLA titles** (184 out of 700+ titles).
* **Root Cause:** Titles do not use camera hardware; instead, they pull in the symbol through a shared Microsoft XDK static library linkage.
* **SDK State:** The ReXGlue SDK implements the functions within `src/kernel/xboxkrnl/xboxkrnl_usbcam.cpp`, but they are omitted from the default runtime export build configuration [docs/xbla-triage-findings.md:29-32]().

To resolve this, `templates/overlay/src/stubs.cpp` supplies these stubs by default, successfully unblocking linkage for roughly a quarter of the library without requiring custom per-title patches [docs/xbla-triage-findings.md:33-37]().

Sources: [docs/xbla-triage-findings.md:25-37]()

---

## 4. Title Cohorts: High-Base and Emulation-Wrappers

Specific title architectures deviate from standard layouts, creating distinct behavior profiles during triage:

```mermaid
graph TD
    subgraph "Natural Language Space: Architectural Cohorts"
        H1["High-Base Titles"] --> H2["Hexic HD / Aegis Wing / UNO"]
        E1["Emulation-Wrapper XBLA"] --> E2["Super SF2 Turbo HD / SotN / Ikaruga"]
    end
    subgraph "Code Entity Space: Runtime Manifests & Handlers"
        H2 --> J1["IMAGE_BASE 0x92000000"]
        J1 --> J2["Guest Heap Boundary Check"]
        E2 --> K1["Giant Function Warnings"]
        K1 --> K2["Bundled Emulator Core Scanner"]
    end

    style H1 fill:#fff,stroke:#000,stroke-width:1px
    style H2 fill:#fff,stroke:#000,stroke-width:1px
    style E1 fill:#fff,stroke:#000,stroke-width:1px
    style E2 fill:#fff,stroke:#000,stroke-width:1px
    style J1 fill:#fff,stroke:#000,stroke-width:1px
    style J2 fill:#fff,stroke:#000,stroke-width:1px
    style K1 fill:#fff,stroke:#000,stroke-width:1px
    style K2 fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Classification of architectural title cohorts and their corresponding code entities.*

### High-Base Titles (`0x92000000`)
Identified titles include *Aegis Wing*, *Hexic HD*, *Hexic 2*, and *UNO* [docs/xbla-triage-findings.md:38-44](). While they complete codegen and build phases successfully, they fail at runtime because their function tables calculate to `IMAGE_BASE + IMAGE_SIZE`, placing them outside the valid guest heap range. This requires a dedicated runtime base adjustment [docs/xbla-triage-findings.md:41-44]().

### Emulation-Wrapper XBLA
Titles such as *Super Street Fighter 2 Turbo HD*, *Puzzle Fighter HD*, *Virtual On*, *Castlevania: Symphony of the Night*, and *Ikaruga* bundle internal emulator cores [docs/xbla-triage-findings.md:45-48](). The static recompiler misinterprets these embedded emulation layers as extremely large functions, generating numerous "giant function" warnings during analysis while typically completing the build phase [docs/xbla-triage-findings.md:45-48]().

Sources: [docs/xbla-triage-findings.md:38-48]()

---

## 5. Codegen Defects and Divergence Guards

Two primary code generation defect classes survive standard auto-resolve routines and require dedicated handling:

1. **Undeclared-Label Defect:** Codegen completes successfully but emits uncompilable C++ code containing statements like `error: use of undeclared label 'loc_XXXXXXXX'`, caused by jumps referencing labels that were never declared during code layout analysis (observed in *Minesweeper Flags* and *Scrap Metal*) [docs/xbla-triage-findings.md:49-56]().
2. **Auto-Resolve Divergence:** Certain titles fail to converge during hint injection, generating hundreds of new unresolved calls iteratively (*Earthworm Jim HD*, *Jet Set Radio*, *Super Meat Boy*) [docs/xbla-triage-findings.md:57-61](). The harness implements explicit safety thresholds (`--max-hints` and `--diverge-round`) to terminate non-converging iterations safely [docs/harness/README.md:17-23](), [docs/xbla-triage-findings.md:57-64]().

Sources: [tools/harness/README.md:17-23](), [docs/xbla-triage-findings.md:49-64]()

---

# Page: Project Templates & Overlay

# Project Templates & Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/README.md](templates/README.md)

</details>



The `templates/` directory provides the operational playbook and supplementary source files that sit on top of the base scaffolding generated by the ReXGlue SDK [templates/README.md:1-7](). While `rexglue init` automatically produces the core project structure—including `CMakeLists.txt`, `CMakePresets.json`, the title manifest, `src/main.cpp`, and the primary application header—titles frequently require additional components to compile successfully and execute correctly [templates/README.md:3-6](). 

The overlay assets provide drop-in solutions for missing kernel APIs, SDK function overrides, indirect dispatch safety, runtime crash diagnostics, lifecycle hooks, and manifest configuration hints [templates/README.md:8-19]().

```mermaid
graph TD
    A["rexglue init"] --> B["Generated Scaffold"]
    B --> C["CMakeLists.txt"]
    B --> D["src/main.cpp"]
    B --> E["src/<name>_app.h"]
    
    F["templates/overlay/"] --> G["stubs.cpp"]
    F --> H["overrides.example.cpp"]
    F --> I["dispatch_tolerance.cpp"]
    F --> J["game_app.reference.h"]
    F --> K["manifest-overrides.example.toml"]
    
    G -.->|"Add to Sources"| C
    H -.->|"Hook / Override"| C
    I -.->|"Null Call Safety"| C
    J -.->|"Port Hooks"| E
    K -.->|"Config Hints"| B

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Relationship between ReXGlue initialization output and the `templates/overlay/` extension layer.*

Sources: [templates/README.md:1-19]()

---

## Kernel & XAM Stubs

When recompiling Xbox 360 titles, the generated C++ code may reference kernel or XAM system APIs that are not natively exported by `rexruntime.dll` or the base ReXGlue libraries, leading to linker errors [templates/README.md:10-12](). 

The overlay provides `overlay/src/stubs.cpp` along with the stubbing playbook in `STUBS.md` to handle these missing symbols [templates/README.md:12, 18](). It ships with a default `XUsbcam` stub bundle and patterns for defining custom stub functions using marshaled argument types and standard `__imp__` naming conventions [templates/README.md:10-12]().

For deep technical details on export macros, argument marshaling, and resolving undefined-symbol link errors, see [Kernel & XAM Stubs](#4.1).

Sources: [templates/README.md:10-12](), [templates/README.md:18]()

---

## SDK Overrides and Dispatch Tolerance

Certain titles require modifying or replacing behaviors already implemented within the ReXGlue SDK. The overlay supplies patterns for handling these divergences safely without breaking core runtime assumptions [templates/README.md:13-14]().

`overlay/src/overrides.example.cpp` demonstrates how to override existing SDK logic using `REX_HOOK` macro definitions combined with linker flags like `/force:multiple` [templates/README.md:13](). Meanwhile, `overlay/src/dispatch_tolerance.cpp` provides a `ResolveIndirectFunction` override that logs invocation failures via a `NoopTrap` rather than triggering fatal assertions when encountering unregistered or null guest function pointers [templates/README.md:14]().

For detailed instructions on hook macros, multiple definition linking, and indirect dispatch mechanics, see [SDK Overrides and Dispatch Tolerance](#4.2).

Sources: [templates/README.md:13-14]()

---

## ReXApp Hooks & Manifest Overrides

Titles often depend on custom asset paths, specific initialization ordering, or special image-loading sequences that cannot be inferred automatically during codegen [templates/README.md:47-49](). 

The overlay provides `overlay/src/game_app.reference.h` as an annotated subclass of `rex::ReXApp`, detailing virtual lifecycle hooks such as `OnPreSetup`, `OnPostLoadXexImage`, `OnPreLaunchModule`, and `OnConfigurePaths` [templates/README.md:16](). In addition, `overlay/manifest-overrides.example.toml` illustrates how to configure manifest properties and supply `[entrypoint.functions]` hint structures when codegen requires manual guidance [templates/README.md:17]().

```mermaid
graph TD
    sub:CodeEntitySpace["Code Entity Space"]
    subgraph AppLifecycle["rex::ReXApp Subclass"]
        A[OnPreSetup] --> B[OnPostLoadXexImage]
        B --> C[OnPreLaunchModule]
        C --> D[OnConfigurePaths]
    end

    subgraph ConfigSpace["Manifest & Overrides"]
        E["manifest-overrides.example.toml"] --> F["[entrypoint.functions]"]
        G["stubs.cpp"] --> H["REX_EXPORT"]
        I["overrides.example.cpp"] --> J["REX_HOOK"]
    end

    ConfigSpace --> AppLifecycle

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Mapping configuration hints and stub macros to the `rex::ReXApp` lifecycle execution flow.*

For complete documentation on lifecycle management and manifest-driven configurations, see [ReXApp Hooks & Manifest Overrides](#4.3).

Sources: [templates/README.md:16-17]()

---

# Page: Kernel & XAM Stubs

# Kernel & XAM Stubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/STUBS.md](templates/STUBS.md)
- [templates/overlay/src/stubs.cpp](templates/overlay/src/stubs.cpp)

</details>



This section covers the purpose and implementation of project-level kernel and XAM stubs via `templates/overlay/src/stubs.cpp` and `templates/STUBS.md` [templates/overlay/src/stubs.cpp:1-4] [templates/STUBS.md:1-2]. When a recompiled Xbox 360 title calls kernel or XAM APIs that are not exported by the core `rexruntime` DLL, the build fails at the link stage with undefined symbols. Stubs provide a mechanism to satisfy these linker requirements using registration macros from `<rex/hook.h>` [templates/overlay/src/stubs.cpp:6-10].

```
+-------------------------------------------------------+
| Natural Language Space: Unresolved Linker Error       |
| "The game imports a kernel function missing from runtime"|
+---------------------------+---------------------------+
                            |
                            v mapped via
+-------------------------------------------------------+
| Code Entity Space: Linker & Stub System               |
| - Symbol: __imp__XSomeFunction                        |
| - Macro: REX_EXPORT(__imp__XSomeFunction, entry_fn)   |
| - Source File: templates/overlay/src/stubs.cpp        |
+-------------------------------------------------------+
```
Sources: [templates/overlay/src/stubs.cpp:1-10] [templates/STUBS.md:1-15]

## Macro System and Auto-Marshaled Argument Types

The stub infrastructure relies on macros defined in `<rex/hook.h>` to bind guest-imported symbols to native C++ implementations [templates/overlay/src/stubs.cpp:15-20]:

* `REX_EXPORT(__imp__Name, entry_fn)`: Hooks and registers a custom typed C++ function handler with automatic argument marshaling [templates/overlay/src/stubs.cpp:16-17].
* `REX_EXPORT_STUB(__imp__Name)`: Declares a no-op stub that logs a warning message when invoked by the recompiled guest binary [templates/overlay/src/stubs.cpp:18].
* `REX_EXPORT_STUB_RETURN(__imp__Name, v)`: Declares a stub that returns a fixed constant value (placed in register `r3`) upon invocation [templates/overlay/src/stubs.cpp:19].
* `REX_HOOK_RAW(name)`: Provides raw access to the underlying PowerPC context (`PPCContext`) when low-level register manipulation is required [templates/overlay/src/stubs.cpp:20].

Argument marshaling handles type translation seamlessly between guest expectations and native types. Primitive types like `u32` and `u64` are passed by value, while guest pointers are wrapped in safety types (`mapped_u32`, `mapped_u64`, `mapped_void`, and `ppc_ptr_t<T>`) which automatically perform endianness byte-swapping upon memory access [templates/overlay/src/stubs.cpp:71-73].

```cpp
static u32 Foo_entry(u32 arg, mapped_u32 out_ptr) {
  if (out_ptr) *out_ptr = 0;   // writes byte-swapped value to guest memory
  return X_E_SUCCESS;
}
REX_EXPORT(__imp__Foo, Foo_entry)
```
Sources: [templates/overlay/src/stubs.cpp:15-25] [templates/STUBS.md:25-35]

## The XUsbcam Default Bundle

A prominent feature of `templates/overlay/src/stubs.cpp` is the `XUsbcam` (Xbox 360 Vision Camera) default stub bundle [templates/overlay/src/stubs.cpp:28-36]. Harness sweeps across the XBLA library indicate that approximately 26% of titles (184 out of 700) import `XUsbcam*` symbols, yet they are absent from `rexruntime`'s public export list [templates/overlay/src/stubs.cpp:30-33]. 

Because titles frequently pull these imports in via shared Microsoft XDK utility libraries without actually initializing hardware, `XUsbcamCreate` must return success (`X_STATUS_SUCCESS`), or else titles may abort initialization [templates/overlay/src/stubs.cpp:34-36].

```
+-------------------------------------------------------+
| Natural Language Space: Camera Import Dependency      |
| "Roughly 26% of XBLA titles import Xbox Vision Camera"|
+---------------------------+---------------------------+
                            |
                            v mapped via
+-------------------------------------------------------+
| Code Entity Space: XUsbcam Stubs & Handlers           |
| - rex::kernel::xboxkrnl::XUsbcamCreate_entry          |
| - rex::kernel::xboxkrnl::XUsbcamGetState_entry        |
| - REX_EXPORT(__imp__XUsbcamCreate, ...)               |
| - REX_EXPORT_STUB(__imp__XUsbcamDestroy)              |
+-------------------------------------------------------+
```
Sources: [templates/overlay/src/stubs.cpp:28-61]

The default bundle handles creation, state polling, and safe no-op closures for the remaining functions:

```cpp
namespace rex::kernel::xboxkrnl {

u32 XUsbcamCreate_entry(u32 buffer, u32 buffer_size, mapped_void unk3_ptr) {
  return X_STATUS_SUCCESS;  
}
u32 XUsbcamGetState_entry() { return 0; }  // 0 = camera not connected

}  // namespace rex::kernel::xboxkrnl

REX_EXPORT(__imp__XUsbcamCreate, rex::kernel::xboxkrnl::XUsbcamCreate_entry)
REX_EXPORT(__imp__XUsbcamGetState, rex::kernel::xboxkrnl::XUsbcamGetState_entry)
REX_EXPORT_STUB(__imp__XUsbcamSetCaptureMode);
REX_EXPORT_STUB(__imp__XUsbcamDestroy);
```
Sources: [templates/overlay/src/stubs.cpp:41-61]

## Resolving Undefined-Symbol Link Errors

When building a recompiled project, link failures manifest when the guest binary references imports not covered by the SDK runtime. Developers handle these via a systematic workflow [templates/STUBS.md:6-15]:

1. **Identify the missing symbol**: Observe the linker diagnostic error [templates/STUBS.md:11-14]:
   ```
   lld-link: error: undefined symbol: __declspec(dllimport) _XFooBar
     >>> referenced by ... PPCFuncMappings
   ```
2. **Determine the stub tier**: Decide whether a simple no-op (`REX_EXPORT_STUB`), a constant return (`REX_EXPORT_STUB_RETURN`), or a typed marshaled implementation is needed [templates/overlay/src/stubs.cpp:65-75].
3. **Register in `stubs.cpp`**: Add the implementation and hook registration to `src/stubs.cpp` and ensure the file is included in the target's CMake source list [templates/overlay/src/stubs.cpp:3-9] [templates/STUBS.md:16-18].

Sources: [templates/overlay/src/stubs.cpp:6-10] [templates/STUBS.md:6-40]

---

# Page: SDK Overrides and Dispatch Tolerance

# SDK Overrides and Dispatch Tolerance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/overlay/src/dispatch_tolerance.cpp](templates/overlay/src/dispatch_tolerance.cpp)
- [templates/overlay/src/overrides.example.cpp](templates/overlay/src/overrides.example.cpp)

</details>



## Purpose and Scope

This page covers advanced runtime customization and error mitigation strategies in the ReXGlue v0.8.0 SDK toolkit. Specifically, it examines how to override built-in SDK kernel functions using `REX_HOOK` combined with linker options (`/force:multiple`) [templates/overlay/src/overrides.example.cpp:1-21](), how to intercept and modify generated guest functions, and how to restore legacy runtime tolerance for invalid or unregistered indirect function calls using `dispatch_tolerance.cpp` [templates/overlay/src/dispatch_tolerance.cpp:1-23]().

Sources: [templates/overlay/src/overrides.example.cpp:1-21](), [templates/overlay/src/dispatch_tolerance.cpp:1-23]()

---

## Overriding Existing SDK Symbols with `REX_HOOK`

Unlike stubbing missing symbols (which are handled via `stubs.cpp` for undefined imports), SDK overrides deal with functions that are *already* implemented and exported by `rexruntime.dll` [templates/overlay/src/overrides.example.cpp:1-16](). 

### The Local Multiplayer Sign-in Example
The SDK default behavior for XAM user functions typically reports only user slot 0 as signed in [templates/overlay/src/overrides.example.cpp:1-5](). To enable local multi-player scenarios where all four user slots report active local sign-in states, developers use `overrides.example.cpp` to replace standard XAM handlers [templates/overlay/src/overrides.example.cpp:35-107]().

The mechanism relies on:
1. **Strong Symbol Precedence**: Because project object files are linked before the runtime import libraries, defining an exported symbol locally will cause it to collide with the SDK's version [templates/overlay/src/overrides.example.cpp:8-10]().
2. **Linker Force Flag**: Specifying `"LINKER:/force:multiple"` in CMake forces the linker to accept the project's redefinition over the runtime library's export [templates/overlay/src/overrides.example.cpp:11-16]().
3. **`REX_HOOK` Macro**: Because the SDK has already registered the function names, `REX_HOOK` is used instead of `REX_EXPORT` to bind custom entry points (`_entry` suffixes) directly to the import symbols (`__imp__*`) [templates/overlay/src/overrides.example.cpp:17-20]().

Key entry functions intercepted in this pattern include:
* `XamUserGetSigninState_entry` [templates/overlay/src/overrides.example.cpp:57-59]()
* `XamUserGetXUID_entry` [templates/overlay/src/overrides.example.cpp:61-69]()
* `XamUserGetSigninInfo_entry` [templates/overlay/src/overrides.example.cpp:71-79]()
* `XamUserGetName_entry` [templates/overlay/src/overrides.example.cpp:81-87]()
* `XamShowSigninUI_entry` [templates/overlay/src/overrides.example.cpp:90-99]()

Sources: [templates/overlay/src/overrides.example.cpp:1-108]()

---

## Intercepting Generated Guest Functions

ReXGlue codegen emits guest functions as weak symbols (`DEFINE_REX_FUNC` expanding to `REX_WEAK_FUNC`) [templates/overlay/src/overrides.example.cpp:110-113](). This design allows developers to inject game-specific patches, license bypasses, or telemetry hooks without modifying generated sources directly [templates/overlay/src/overrides.example.cpp:110-125]().

A strong definition of a guest subroutine (such as `sub_823245B0`) overrides the weak codegen symbol without requiring special link flags [templates/overlay/src/overrides.example.cpp:112-115](). Developers can access the original implementation by declaring an extern reference to `__imp__sub_*` and invoking it before or after custom logic [templates/overlay/src/overrides.example.cpp:116-124]().

Sources: [templates/overlay/src/overrides.example.cpp:110-125]()

```mermaid
graph TD
    A["LinkerInput"] --> B["ProjectStrongOverride"]
    B --> C["rexruntime.dllExport"]
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space — Symbol Resolution Precedence via `/force:multiple`.*

Sources: [templates/overlay/src/overrides.example.cpp:1-16]()

---

## Dispatch Tolerance and Indirect Call Resolution

In ReXGlue v0.8.0, `rex::runtime::ResolveIndirectFunction` evaluates guest function pointers during runtime execution [templates/dispatch_tolerance.cpp:3-9](). By default, if an indirect call points to an unregistered or null guest address (such as an uninitialized vtable slot or failed file-open function pointer), the runtime returns a trapping handler that executes `REX_FATAL` [templates/dispatch_tolerance.cpp:3-7]().

### Restoring XenonRecomp Compatibility
Legacy toolkits (like XenonRecomp) handled indirect calls via `PPC_CALL_INDIRECT_FUNC`, which performed null checks and safely skipped unmapped targets [templates/dispatch_tolerance.cpp:6-9](). `dispatch_tolerance.cpp` restores this behavior [templates/dispatch_tolerance.cpp:8-12]():

1. **`NoopTrap` Handler**: Intercepts unmapped calls, logs up to 25 occurrences to `dispatch_tolerance.log`, and returns `0` (`ctx.r3.u64 = 0`) [templates/dispatch_tolerance.cpp:33-45]().
2. **`ResolveIndirectFunction` Override**: Overrides the exported SDK resolver in `namespace rex::runtime` [templates/dispatch_tolerance.cpp:49-60](). It first queries the `FunctionDispatcher` for a valid guest address; if not found, it falls back to `NoopTrap` rather than crashing [templates/dispatch_tolerance.cpp:52-58]().

```mermaid
graph TD
    A["GuestIndirectCall"] --> B["rex::runtime::ResolveIndirectFunction"]
    B --> C["FunctionDispatcher::GetFunction"]
    C -->|Found| D["ValidPPCFunc"]
    C -->|NotFound| E["NoopTrap"]
    E --> F["LogToDispatchToleranceLog"]
    E --> G["ReturnZeroToContext"]
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 2: Natural Language Space to Code Entity Space — Dispatch Tolerance Resolution Flow.*

Sources: [templates/overlay/src/dispatch_tolerance.cpp:1-60]()

---

# Page: ReXApp Hooks & Manifest Overrides

# ReXApp Hooks & Manifest Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/README.md](config/README.md)
- [templates/overlay/manifest-overrides.example.toml](templates/overlay/manifest-overrides.example.toml)
- [templates/overlay/src/game_app.reference.h](templates/overlay/src/game_app.reference.h)

</details>



## Purpose and Scope
This page details the manifest-driven configuration model and lifecycle hook architecture introduced in ReXGlue v0.8.0. It covers how project manifests (`<name>_manifest.toml`) replace legacy hand-written recompiler configurations, how codegen behavior is tuned using override tables in `manifest-overrides.example.toml`, and how custom application logic is injected via `rex::ReXApp` virtual hooks defined in `game_app.reference.h`.

---

## 1. The Manifest-Driven Configuration Model (`config/`)

In ReXGlue v0.8.0, project configuration is entirely manifest-driven. Separate hand-written recompiler configuration files have been retired. When a developer runs `rexglue init`, the tool generates a `<name>_manifest.toml` file containing a `[project]` section and an `[entrypoint]` section, which the codegen pipeline reads directly `[config/README.md:1-5]()`. 

To apply fine-tuning, such as custom function boundary hints, developers append override tables to this generated manifest `[config/README.md:7-8]()`. Legacy standalone configuration formats, such as XenonRecomp's `recompiler_config` and early ReXGlue v0.1 files, are preserved purely for reference under `legacy/config/` `[config/README.md:9-10]()`.

Sources: `[config/README.md:1-10]()`

---

## 2. Manifest Overrides & Codegen Tuning (`manifest-overrides.example.toml`)

When auto-discovery cannot fully resolve function boundaries or when shipping a specific title, developers manually tune codegen by adding override tables beneath the `[entrypoint]` section of `<name>_manifest.toml` `[templates/overlay/manifest-overrides.example.toml:1-12]`.

### Function Boundary Hints (`[entrypoint.functions]`)
The most common override addresses fatal codegen errors of the form `UnresolvedCall: 0xTARGET from 0xSITE: b 0xTARGET - target not in any function`. Declaring the target address under `[entrypoint.functions]` registers it as a known function entry point `[templates/overlay/manifest-overrides.example.toml:17-24]`:

* **Entry-only Hint**: `0x8207D730 = {}` instructs the analyzer that a function begins at this address, allowing automated discovery to determine its size and exit points `[templates/overlay/manifest-overrides.example.toml:24]`.
* **Forced End Boundary**: `0x821A03F8 = { end = 0x821A0500 }` binds an explicit end address, useful for splitting mis-detected giant functions `[templates/overlay/manifest-overrides.example.toml:25]`.
* **Forced Size Boundary**: `0x82173508 = { size = 0x938 }` explicitly defines the byte length of the routine `[templates/overlay/manifest-overrides.example.toml:26]`.

Additional advanced overrides (such as manual switch tables, invalid instruction regions, and midasm hooks) can be added as `[entrypoint.*]` tables, though most titles rely successfully on auto-detection `[templates/overlay/manifest-overrides.example.toml:28-33]`.

Sources: `[templates/overlay/manifest-overrides.example.toml:1-33]()`

---

## 3. Lifecycle Hooks in ReXApp (`game_app.reference.h`)

While `rexglue init` generates a minimal `<name>_app.h`, the `rex::ReXApp` base class built into the SDK already manages window creation, D3D12/Vulkan presentation, ImGui overlays, SDL3 input, structured exception handling (VEH), guest function dispatch, and frame pacing out-of-the-box `[templates/overlay/src/game_app.reference.h:1-16]()`. 

Consequently, most recompiled projects require only a minimal subclass overriding specific virtual hooks `[templates/overlay/src/game_app.reference.h:16-28]()`:

```mermaid
graph TD
    subgraph "Natural Language Space: ReXApp Lifecycle"
        A["Pre-Setup Configuration"] --> B["Configure File Paths"]
        B --> C["Load XEX Image into Guest Memory"]
        C --> D["Pre-Launch Module Hook"]
        D --> E["Main Guest Execution & UI Loop"]
        E --> F["Shutdown & Resource Cleanup"]
    end
    subgraph "Code Entity Space: rex::ReXApp Virtual Methods"
        AA["OnPreSetup(rex::RuntimeConfig& config)"] --> BB["OnConfigurePaths(rex::PathConfig& paths)"]
        BB --> CC["OnPostLoadXexImage()"]
        CC --> DD["OnPreLaunchModule()"]
        DD --> EE["rex::ReXApp::Run()"]
        EE --> FF["OnShutdown()"]
    end
    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
    E -.-> EE
    F -.-> FF
```
*Sources: `[templates/overlay/src/game_app.reference.h:1-58]()`*

### Detailed Virtual Hook Breakdown

* **`OnPreSetup(rex::RuntimeConfig& config)`**: Invoked prior to runtime initialization. Used for GPU CVar workarounds (e.g., toggling fetch-constant error handling or forcing ROV render paths for float/MSAA white-screen issues) `[templates/overlay/src/game_app.reference.h:32-37]()`.
* **`OnConfigurePaths(rex::PathConfig& paths)`**: Redirects data roots (`paths.game_data_root`) to point the runtime to extracted game assets, mirroring command-line `--game_data_root` behavior `[templates/overlay/src/game_app.reference.h:39-44]()`.
* **`OnPostLoadXexImage()` & `OnPreLaunchModule()`**: Executed after the XEX image is mapped into guest memory but before the primary guest thread is spawned. Vital for loose-file or ARK-bypass binary patches `[templates/overlay/src/game_app.reference.h:46-51]()`.
* **`OnCreateDialogs(rex::ui::ImGuiDrawer* drawer)`**: Registers custom ImGui windows and debug panels alongside built-in consoles and settings dialogs `[templates/overlay/src/game_app.reference.h:53-54]()`.
* **`OnShutdown()`**: Releases custom allocated resources upon application termination `[templates/overlay/src/game_app.reference.h:56-57]()`.

Sources: `[templates/overlay/src/game_app.reference.h:1-58]()`

---

## 4. Configuration and Boot Data Flow

The following diagram maps the relationship between manifest creation, codegen ingestion, and runtime initialization inside the compiled module:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Init["Initialize Project CLI"]
        Manifest["Edit Manifest Overrides"]
        Compile["Build x86-64 Binary"]
        Boot["Boot Executable"]
    end
    subgraph "CodeEntitySpace"
        RInit["rexglue init"] --> MFile["<name>_manifest.toml"]
        MFile --> CGen["codegen engine"]
        CGen --> GenSrc["Generated C++ Files"]
        GenSrc --> CMake["CMake Build System"]
        CMake --> Exe["App Executable"]
        Exe --> AppCls["MygameApp : public rex::ReXApp"]
        AppCls --> AppRun["rex::ReXApp::Create"]
    end
    Init --> RInit
    Manifest --> MFile
    Compile --> CMake
    Boot --> AppRun
```
*Sources: `[config/README.md:1-10]()`, `[templates/overlay/manifest-overrides.example.toml:1-12]`, `[templates/overlay/src/game_app.reference.h:22-28]()`*

Sources: `[config/README.md:1-10]()`, `[templates/overlay/manifest-overrides.example.toml:1-34]`, `[templates/overlay/src/game_app.reference.h:1-58]()`

---

# Page: Runtime Debugging & Performance

# Runtime Debugging & Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtime-debugging.md](docs/runtime-debugging.md)

</details>



This page provides a high-level overview of diagnosing Xbox 360 titles that successfully build into native x86-64 binaries via ReXGlue v0.8.0 but misbehave, fault, or crash at runtime. Runtime debugging addresses the complex per-title phase where guest code execution begins encountering unhandled exceptions, invalid function pointers, or missing environment resources [docs/runtime-debugging.md:1-5](). 

For comprehensive technical breakdowns, see the following child pages:
- [Crash Diagnostics (crash_diag.cpp)](#5.1) — Low-priority VEH install, access-violation classification, dbghelp symbolized stack walks, `crash_diag.log`, `RelWithDebInfo` requirement, guest-base address math.
- [Tolerances & Root-Cause Workflow](#5.2) — `--protect_zero=false`, dispatch tolerance, VFS/`NtCreateFile` failures, missing stubs, bad function boundaries; avoiding symptom-chasing.
- [Speed / Timing Fixes](#5.3) — `docs/speed-fix.md`: guest timebase pacing and frame/speed issues in recompiled titles.

---

## 5.1 Crash Diagnostics (`crash_diag.cpp`)

When a recompiled executable terminates abruptly with an unhandled `0xC0000005` Access Violation and an empty log, standard runtime vector exception handling (VEH) typically only handles specific guest-memory fixups, leaving unhandled faults silent [docs/runtime-debugging.md:7-11](). To capture actionable data, developers drop [`templates/overlay/debug/crash_diag.cpp`]() into the project, build under **RelWithDebInfo**, and generate a symbolized stack walk [docs/runtime-debugging.md:11-15]().

Guest addresses are evaluated against the host base address where host `0x100000000` maps to guest `0x0` [docs/runtime-debugging.md:17-17](). A fault at `base + 0` points to a guest NULL dereference, whereas a fault at `base + <guest addr>` indicates a computed bad pointer pointing directly to generated function frames (`sub_XXXXXXXX`) [docs/runtime-debugging.md:17-21]().

```mermaid
graph TD
    A["AccessViolation"] --> B["CrashDiagVEH"]
    B --> C["CheckRelWithDebInfo"]
    C --> D["DbgHelpSymbolWalk"]
    D --> E["OutputCrashDiagLog"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.1: Crash Diagnostics Workflow via `crash_diag.cpp` and DbgHelp.*

Sources: `docs/runtime-debugging.md:7-22`

For deep-dive instructions on configuring `crash_diag.cpp`, setting up `RelWithDebInfo`, and interpreting stack traces, see [Crash Diagnostics (crash_diag.cpp)](#5.1).

---

## 5.2 Tolerances & Root-Cause Workflow

Runtime faults often stem from environment mismatches rather than intrinsic recompilation bugs. Developers can apply blunt tolerances—such as running with `--protect_zero=false` to map the zero page so null reads return `0`, or integrating [`templates/overlay/src/dispatch_tolerance.cpp`]() combined with `/force:multiple` to safely no-op invalid indirect calls instead of fataling—to push execution further [docs/runtime-debugging.md:27-31]().

However, relying entirely on tolerances leads to symptom-chasing [docs/runtime-debugging.md:29-34](). True root-cause analysis requires tracing back to the first upstream failure, which typically manifests as a missing kernel/XAM stub, a failed VFS file or device open (`NtCreateFile FAILED`), or a mis-detected function boundary requiring an `[entrypoint.functions]` hint [docs/runtime-debugging.md:36-49]().

```mermaid
graph TD
    A["RuntimeFault"] --> B{"ApplyTolerances"}
    B -->|"--protect_zero=false"| C["BypassNullRead"]
    B -->|"`dispatch_tolerance.cpp`"| D["NoopInvalidCall"]
    C --> E["IdentifyRootCause"]
    D --> E
    E --> F["MissingStubOrVFSOpen"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.2: Tolerance Bypass vs Root-Cause Traceback Model.*

Sources: `docs/runtime-debugging.md:23-53`

For detailed guidance on root-cause workflows, VFS error handling, and avoiding symptom-chasing traps, see [Tolerances & Root-Cause Workflow](#5.2).

---

## 5.3 Speed / Timing Fixes

Beyond memory faults and missing stubs, recompiled titles frequently exhibit timing irregularities due to differences between Xbox 360 Xenon hardware clocks and native host execution speeds. Guest timebase pacing controls how game loops synchronize with frame rates, affecting physics simulation and audio/video synchronization [docs/runtime-debugging.md:1-5]().

```mermaid
graph TD
    A["RecompiledTitleBoot"] --> B["GuestTimebasePacing"]
    B --> C["HostExecutionSync"]
    C --> D["FrameRateAdjustment"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.3: Timing and Timebase Pacing Architecture.*

Sources: `docs/runtime-debugging.md:1-5`

For specific configuration adjustments, timebase scaling parameters, and remediation strategies for speed/timing defects, see [Speed / Timing Fixes](#5.3).

---

# Page: Crash Diagnostics (crash_diag.cpp)

# Crash Diagnostics (crash_diag.cpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtime-debugging.md](docs/runtime-debugging.md)
- [templates/overlay/debug/crash_diag.cpp](templates/overlay/debug/crash_diag.cpp)

</details>



## Purpose and Scope

When a recompiled Xbox 360 title boots but terminates with a bare `0xC0000005` (Access Violation) exception and no logging output, diagnosing the root cause is challenging `[templates/overlay/debug/crash_diag.cpp:1-8]()`, `[docs/runtime-debugging.md:9-12]()`. The ReXGlue SDK includes a built-in Vectored Exception Handler (VEH), but its primary role is fixing up legitimate guest memory faults; unhandled or unexpected faults fall through silently `[templates/overlay/debug/crash_diag.cpp:3-8]()`, `[docs/runtime-debugging.md:9-12]()`. 

`crash_diag.cpp` acts as a developer-only diagnostic aid that installs a low-priority VEH to catch these unhandled access violations, classify the operation, compute guest-base addresses, and write a fully symbolized stack trace to `crash_diag.log` before allowing the application to terminate `[templates/overlay/debug/crash_diag.cpp:1-20]`, `[docs/runtime-debugging.md:12-16]()`.

Sources: `[templates/overlay/debug/crash_diag.cpp:1-20]()`, `[docs/runtime-debugging.md:1-16]()`

---

## 1. Vectored Exception Handler (VEH) Registration & Routing

The diagnostic mechanism initializes automatically at startup via a global instance of the `Install` struct `[templates/overlay/debug/crash_diag.cpp:93-95]()`. 

```cpp
struct Install {
  Install() { AddVectoredExceptionHandler(0, Veh); }
} g_install;
```

When an exception occurs anywhere in the process, the Windows exception dispatcher invokes registered handlers. `Veh` inspects the incoming `EXCEPTION_POINTERS` record `[templates/overlay/debug/crash_diag.cpp:51-53]`:
- If the exception code is not `EXCEPTION_ACCESS_VIOLATION`, it immediately returns `EXCEPTION_CONTINUE_SEARCH` to bypass handling `[templates/overlay/debug/crash_diag.cpp:53]`.
- If an access violation occurs, it opens `crash_diag.log` in append mode (`"a"`) to capture the fault metadata `[templates/overlay/debug/crash_diag.cpp:55-56]`.
- Regardless of logging success or completion, it returns `EXCEPTION_CONTINUE_SEARCH` so the operating system preserves standard crash behavior after recording diagnostics `[templates/overlay/debug/crash_diag.cpp:90]`.

Sources: `[templates/overlay/debug/crash_diag.cpp:51-97]()`

---

## 2. Symbolication and Stack Walking via `dbghelp`

To translate raw instruction pointers into readable function names and source file lines, `crash_diag.cpp` relies on the Windows `dbghelp` library `[templates/overlay/debug/crash_diag.cpp:21-25]()`, `[docs/runtime-debugging.md:12-15]()`.

### Initialization and Options
The `SymInitialize` routine is invoked once lazily on the first encountered access violation `[templates/overlay/debug/crash_diag.cpp:58-64]()`:
```cpp
SymSetOptions(SYMOPT_UNDNAME | SYMOPT_DEFERRED_LOADS | SYMOPT_LOAD_LINES);
SymInitialize(proc, nullptr, TRUE);
```
This enables undecorated C++ symbol names, deferred symbol loading for performance, and line number resolution (`SYMOPT_LOAD_LINES`) `[templates/overlay/debug/crash_diag.cpp:61]()`.

### Symbol Resolution (`symline`)
The helper function `symline` resolves a given instruction address (`addr`) to a module name, symbol name, and source line `[templates/overlay/debug/crash_diag.cpp:29-49]()`:
1. `SymGetModuleInfo64` retrieves the module name (`modname`) where the address resides `[templates/overlay/debug/crash_diag.cpp:34-36]()`.
2. `SymFromAddr` queries the symbol engine to populate a `SYMBOL_INFO` buffer, yielding the function name (`si->Name`) and displacement (`disp`) `[templates/overlay/debug/crash_diag.cpp:30-40]()`. If unresolved, it falls back to printing a raw hex offset `[templates/overlay/debug/crash_diag.cpp:41-42]`.
3. `SymGetLineFromAddr64` queries the PDB file for the source filename and line number (`line.FileName`, `line.LineNumber`), which maps directly to generated recompiled C++ files (`sub_XXXX`) when built with debug info `[templates/overlay/debug/crash_diag.cpp:43-48]()`.

### Stack Walk Loop
Using the thread context supplied by the exception pointer (`ep->ContextRecord`), `StackWalk64` unwinds the call stack frame by frame up to a maximum depth of 48 frames `[templates/overlay/debug/crash_diag.cpp:69-87]`:
```cpp
STACKFRAME64 sf{};
sf.AddrPC.Offset = ctx->Rip;    sf.AddrPC.Mode = AddrModeFlat;
sf.AddrFrame.Offset = ctx->Rbp; sf.AddrFrame.Mode = AddrModeFlat;
sf.AddrStack.Offset = ctx->Rsp; sf.AddrStack.Mode = AddrModeFlat;
```
For each valid frame returned by `StackWalk64`, `symline` is invoked to dump the symbolized backtrace into `crash_diag.log` `[templates/overlay/debug/crash_diag.cpp:81-87]()`.

> [!IMPORTANT]
> **RelWithDebInfo Requirement**: To successfully resolve `sub_XXXX` function names and source file lines, projects must be built using the `RelWithDebInfo` configuration with `dbghelp` linked `[templates/overlay/debug/crash_diag.cpp:10-15]`, `[docs/runtime-debugging.md:12-15]()`:
> ```cmake
> target_sources(mygame PRIVATE src/crash_diag.cpp)
> target_link_libraries(mygame PRIVATE dbghelp)
> cmake --preset win-amd64-relwithdebinfo && cmake --build out/build/win-amd64-relwithdebinfo
> ```

Sources: `[templates/overlay/debug/crash_diag.cpp:21-89]()`, `[docs/runtime-debugging.md:12-15]()`

---

## 3. Access-Violation Classification & Guest-Base Address Math

When an access violation triggers, `ExceptionInformation` array entries provide details about the faulting memory access `[templates/overlay/debug/crash_diag.cpp:51-71]()`:

* **Operation Type (`ExceptionInformation[0]`)**:
  * `1` = Write operation `[templates/overlay/debug/crash_diag.cpp:66]()`
  * `0` = Read operation `[templates/overlay/debug/crash_diag.cpp:67]()`
  * Other = Execution violation (`exec`) `[templates/overlay/debug/crash_diag.cpp:68]()`
* **Fault Address (`ExceptionInformation[1]`)**: The virtual memory address that triggered the fault `[templates/overlay/debug/crash_diag.cpp:70-71]()`.

### Guest Base Address Arithmetic
Recompiled titles map the Xbox 360 guest address space into host memory, where guest base `0x0` corresponds to host address `0x100000000` (`base + 0`) `[templates/overlay/debug/crash_diag.cpp:16-19]`, `[docs/runtime-debugging.md:16-18]()`:

* **`base + 0` (Host `0x100000000`)**: Indicates a guest **NULL pointer dereference**. This often occurs during failed file operations or uninitialized structures. Developers can test mitigations using the `--protect_zero=false` cvar for reads or `dispatch_tolerance.cpp` for indirect calls `[templates/overlay/debug/crash_diag.cpp:16-19]`, `[docs/runtime-debugging.md:25-34]()`.
* **`base + <guest addr>`**: Indicates the guest computed an invalid pointer offset. The top `sub_XXXX` frame in `crash_diag.log` identifies the exact recompiled function responsible for the fault `[templates/overlay/debug/crash_diag.cpp:16-19]`, `[docs/runtime-debugging.md:16-22]()`.

Sources: `[templates/overlay/debug/crash_diag.cpp:16-19]`, `[templates/overlay/debug/crash_diag.cpp:51-88]`, `[docs/runtime-debugging.md:16-34]()`

---

## 4. Implementation Data Flow

The following diagrams illustrate the relationship between the system components and the execution flow during an unhandled access violation.

### System Component Map
```mermaid
graph TD
    subgraph "Code Entity Space"
        GInstall["Install struct (g_install)"]
        VehFunc["Veh() callback"]
        SymEngine["dbghelp symbols (SymInitialize / SymFromAddr)"]
        StackWalker["StackWalk64 engine"]
        LogWriter["crash_diag.log file output"]
    end

    subgraph "Natural Language Space"
        SysException["Windows SEH Dispatcher"]
        AppCrash["Undeclared/Unhandled Access Violation (0xC0000005)"]
    end

    SysException -->|"Invokes VEH"| VehFunc
    GInstall -->|"Registers via AddVectoredExceptionHandler"| VehFunc
    AppCrash -->|"Triggers"| SysException
    VehFunc -->|"Classifies Fault & Rip"| SymEngine
    VehFunc -->|"Unwinds Context"| StackWalker
    StackWalker -->|"Resolves frames"| SymEngine
    SymEngine -->|"Writes backtrace & fault info"| LogWriter
```
Sources: `[templates/overlay/debug/crash_diag.cpp:21-97]()`

### Exception Handling & Diagnostics Flow
```mermaid
sequenceDiagram
    participant OS as "Windows SEH"
    participant VEH as "Veh() [templates/overlay/debug/crash_diag.cpp:51]"
    participant DBG as "dbghelp.dll [templates/overlay/debug/crash_diag.cpp:22]"
    participant LOG as "crash_diag.log [templates/overlay/debug/crash_diag.cpp:55]"

    OS->>VEH: Exception raised (EXCEPTION_ACCESS_VIOLATION)
    VEH->>VEH: Check exception code == EXCEPTION_ACCESS_VIOLATION
    alt Is Access Violation
        VEH->>LOG: fopen("crash_diag.log", "a")
        VEH->>DBG: SymInitialize (lazy init once)
        VEH->>VEH: Extract read/write op & fault address (ExceptionInformation)
        VEH->>DBG: SymFromAddr / SymGetLineFromAddr64 (Instruction Rip)
        VEH->>DBG: StackWalk64 loop (up to 48 frames)
        loop For Each Stack Frame
            DBG--->VEH: Module, Symbol Name, Source File & Line
            VEH->>LOG: Write symbolized frame entry
        end
        LOG--->VEH: Flush & Close file
    end
    VEH->>OS: EXCEPTION_CONTINUE_SEARCH (allow process termination)
```
Sources: `[templates/overlay/debug/crash_diag.cpp:51-91]()`

---

# Page: Tolerances & Root-Cause Workflow

# Tolerances & Root-Cause Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtime-debugging.md](docs/runtime-debugging.md)
- [templates/overlay/src/dispatch_tolerance.cpp](templates/overlay/src/dispatch_tolerance.cpp)

</details>



This page details the strategies for diagnosing and handling runtime crashes when a recompiled Xbox 360 title successfully builds but fails during execution. It covers blunt tolerances (`--protect_zero=false` and `dispatch_tolerance.cpp`), diagnosing VFS/`NtCreateFile` failures, addressing missing stubs, correcting mis-detected function boundaries, and maintaining a systematic approach to avoid symptom-chasing [docs/runtime-debugging.md:1-52]().

---

## 1. Blunt Tolerances: Zero-Page Mapping and Indirect Calls

When a guest title executes, certain memory access patterns or indirect function calls that succeeded or were tolerated on real Xbox 360 hardware (or under older emulators/recompilers) will trigger immediate faults in the ReXGlue v0.8.0 runtime environment. Blunt tolerances are designed to bypass these non-fatal strictnesses temporarily to allow deeper execution profiling, though they must not be treated as permanent fixes [docs/runtime-debugging.md:31-34]().

### Zero-Page Mapping (`--protect_zero=false`)
A common early fault is an access-violation (AV) read at the guest base address (`base + 0`, corresponding to host `0x100000000`), which represents a guest null-pointer dereference [docs/runtime-debugging.md:17-19, 27](). This usually occurs when a game reads through a null pointer resulting from a failed file open or an uninitialized data structure [docs/runtime-debugging.md:27](). Running the recompiled executable with `--protect_zero=false` instructs the ReXRuntime SDK command-line interface or cvar system to map the zero page, causing null reads to return `0` instead of crashing [docs/runtime-debugging.md:27]().

### Indirect Function Call Tolerance (`dispatch_tolerance.cpp`)
In v0.8.0, `rex::runtime::ResolveIndirectFunction` returns a trap that invokes `REX_FATAL` when the guest attempts an indirect call to an unregistered address (such as an uninitialized vtable slot or a null pointer left by a failed subsystem) [templates/overlay/src/dispatch_tolerance.cpp:3-7](). To restore the lenient behavior of older toolkits (like XenonRecomp's `PPC_CALL_INDIRECT_FUNC`), projects can integrate `templates/overlay/src/dispatch_tolerance.cpp` and apply `/force:multiple` during the linking step [docs/runtime-debugging.md:28](), [templates/overlay/src/dispatch_tolerance.cpp:11-17]().

```mermaid
graph TD
    GuestApp["Guest Application"] -->|Indirect Call| ResolveIndirectFunc["rex::runtime::ResolveIndirectFunction"]
    ResolveIndirectFunc -->|Address Registered?| CheckReg{Found in FunctionDispatcher?}
    CheckReg -->|Yes| ValidFunc["Return Valid PPCFunc*"]
    CheckReg -->|No| NoopTrapCall["NoopTrap(PPCContext& ctx, uint8_t* base)"]
    NoopTrapCall -->|Log Warning| LogFile["dispatch_tolerance.log"]
    NoopTrapCall -->|Zero Out r3| ClearReg["ctx.r3.u64 = 0"]
    ClearReg -->|Continue Execution| GuestApp
```
*Sources: [docs/runtime-debugging.md:1-52](), [templates/overlay/src/dispatch_tolerance.cpp:1-60]()*

`[templates/overlay/src/dispatch_tolerance.cpp:49-60]()` defines the override for `ResolveIndirectFunction`:
```cpp
namespace rex::runtime {
::PPCFunc* ResolveIndirectFunction(uint32_t guest_address) {
  if (Runtime* rt = Runtime::instance())
    if (FunctionDispatcher* d = rt->function_dispatcher())
      if (::PPCFunc* f = d->GetFunction(guest_address))
        return f;
  return &NoopTrap;
}
}
```
`[templates/overlay/src/dispatch_tolerance.cpp:34-45]()` defines the `NoopTrap` implementation which writes up to 25 occurrences to `dispatch_tolerance.log` and zeroes `ctx.r3.u64`:
```cpp
void NoopTrap(PPCContext& ctx, uint8_t* /*base*/) {
  static int logged = 0;
  if (logged < 25) {
    if (std::FILE* f = std::fopen("dispatch_tolerance.log", "a")) {
      std::fprintf(f, "tolerated indirect call to unregistered target 0x%08X\n",
                   (unsigned)ctx.last_indirect_target);
      std::fclose(f);
    }
    ++logged;
  }
  ctx.r3.u64 = 0;
}
```

Sources: [docs/runtime-debugging.md:1-52](), [templates/overlay/src/dispatch_tolerance.cpp:1-60]()

---

## 2. Common Runtime Fault Signatures & Root-Cause Mapping

When blunt tolerances are insufficient or when debugging cascades of failures, identifying the primary failure vector is critical. Recompiled titles frequently fail due to three distinct underlying issues before crashing downstream [docs/runtime-debugging.md:36-52]().

```mermaid
graph TD
    CrashEvent["Runtime Crash / AV"] --> CheckCrashDiag["Check crash_diag.log Stack"]
    CheckCrashDiag --> GuestNull["AV at base+0"]
    CheckCrashDiag --> WildAV["AV at Wild Address"]
    
    GuestNull --> RootCause1["Unchecked File Open / VFS Failure"]
    WildAV --> RootCause2["Missing Kernel or XAM Stub"]
    WildAV --> RootCause3["Mis-Detected Function Boundary"]
    
    RootCause1 --> Fix1["Mount Device / Return Expected Status"]
    RootCause2 --> Fix2["Implement Stub in stubs.cpp"]
    RootCause3 --> Fix3["Add entrypoint.functions Hint"]
```
*Sources: [docs/runtime-debugging.md:1-52]()*

### VFS and `NtCreateFile` Failures
If a title attempts to open a configuration file, asset container, or save device via the Xbox 360 Virtual File System (VFS) and fails without error-handling, subsequent operations consume null pointers or uninitialized buffers [docs/runtime-debugging.md:43-45](). 
* **Symptom:** Warnings in the log output such as `VFS: '...' -> [no device]` or `NtCreateFile FAILED` preceding an access violation [docs/runtime-debugging.md:44-45]().
* **Remediation:** Mount the required device or ensure that expected file paths resolve correctly within the execution workspace [docs/runtime-debugging.md:45]().

### Missing Kernel & XAM Stubs
Titles frequently import kernel or XAM routines that return zero or uninitialized registers when left unimplemented. If the guest relies on the return value of an un-stubbed API call, execution logic diverges rapidly [docs/runtime-debugging.md:41-42]().
* **Remediation:** Inspect link-stage warnings, reference `templates/STUBS.md`, and implement missing APIs using `REX_EXPORT` macros in `stubs.cpp` [docs/runtime-debugging.md:41-42]().

### Mis-Detected Function Boundaries
If codegen incorrectly identifies function entry points or slices basic blocks across sub-routine boundaries, guest instructions will corrupt the PPC context or jump into arbitrary memory [docs/runtime-debugging.md:46-48]().
* **Remediation:** Locate the failing guest frame (`sub_XXXXXXXX`) via `crash_diag.log`, inspect the generated assembly or disassembler output, and enforce correct parsing by adding an explicit override under `[entrypoint.functions]` in the project configuration [docs/runtime-debugging.md:46-48, 50-52]().

Sources: [docs/runtime-debugging.md:1-52]()

---

## 3. Workflow: Avoiding Symptom-Chasing

Symptom-chasing occurs when developers continuously patch downstream access violations (such as adding arbitrary null-checks or expanding tolerance wrappers) without investigating where the invalid data originated [docs/runtime-debugging.md:29, 31-34](). 

The correct root-cause workflow proceeds as follows:
1. **Capture the Stack:** Build with `RelWithDebInfo` and capture the symbolized stack trace via `templates/overlay/debug/crash_diag.cpp` into `crash_diag.log` [docs/runtime-debugging.md:12-15]().
2. **Calculate Guest Offsets:** Convert host addresses to guest space by subtracting the guest base (`0x100000000`) [docs/runtime-debugging.md:17-21]().
3. **Trace Upstream:** Identify the *first* logged error, file open failure, or missing import prior to the crash, rather than fixing the terminal instruction where the AV occurred [docs/runtime-debugging.md:36-40]().
4. **Apply Targeted Fixes:** Implement missing stubs, correct VFS paths, or adjust function boundaries rather than relying permanently on flags like `--protect_zero=false` or `dispatch_tolerance.cpp` [docs/runtime-debugging.md:31-34, 41-48]().

Sources: [docs/runtime-debugging.md:1-52]()

---

# Page: Speed / Timing Fixes

# Speed / Timing Fixes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/speed-fix.md](docs/speed-fix.md)

</details>



This page details guest timebase pacing and frame/speed issues encountered in statically recompiled Xbox 360 titles, focusing on VdSwap frame-limiter bottlenecks and host/guest timebase discrepancies as documented in `docs/speed-fix.md`.

## 1. Frame Pacing and `VdSwap` Bottlenecks

In recompiled titles, frame pacing relies on correct implementation of the video swap function. Historically, a naive implementation of `VdSwap` caused severe frame-rate degradation, running games at half speed (~32 FPS) despite high overlay reported frame rates.

### Implementation and Root Cause

The primary bottleneck stems from Windows timer granularity interacting with `Sleep(16)` inside the video swap stub.

- **File/Symbol:** `[src/kernel_stubs.cpp:14-14]()` defines `PPC_FUNC(__imp__VdSwap)`.
- **The Issue:** The stub executed a `Sleep(16)` call to cap frame rates at ~60 FPS. However, because the default Windows timer resolution is **15.6ms**, `Sleep(16)` rounds up to the next timer tick, sleeping for **~31ms**. 
- **Double-Throttling:** The ReXGlue SDK vsync worker thread independently triggers `MarkVblank()` every 16ms. Combining the vblank wait with the prolonged `Sleep(31)` results in a ~47ms frame time (~21 FPS), or half-speed execution logic.

To resolve this, `Sleep(16)` is replaced with a high-resolution performance counter loop that combines `QueryPerformanceCounter` with a coarse yield for remaining time:

```cpp
// In PPC_FUNC(__imp__VdSwap):
static LARGE_INTEGER s_freq = {}, s_last = {};
if (s_freq.QuadPart == 0) {
    QueryPerformanceFrequency(&s_freq);
    QueryPerformanceCounter(&s_last);
}
const int64_t target_us = 16667; // 16.667ms = 60 Hz
LARGE_INTEGER now;
for (;;) {
    // Pump Win32 message loop / yield
    QueryPerformanceCounter(&now);
    int64_t elapsed_us = (now.QuadPart - s_last.QuadPart) * 1000000 / s_freq.QuadPart;
    if (elapsed_us >= target_us) break;
    if (elapsed_us < target_us - 2000)
        Sleep(1);  // coarse yield if >2ms remain
}
QueryPerformanceCounter(&s_last);
```
*(Source: `[docs/speed-fix.md:20-40]()`)*

```mermaid
graph TD
    A["PPC_FUNC(__imp__VdSwap)"] --> B["QueryPerformanceCounter"]
    B --> C{"Elapsed >= 16667 us?"}
    C -- "No" --> D{"Remaining > 2000 us?"}
    D -- "Yes" --> E["Sleep(1)"]
    E --> B
    D -- "No" --> B
    C -- "Yes" --> F["QueryPerformanceCounter(s_last)"]
    F --> G["Return to Guest Execution"]

    subgraph "Legacy Flaw"
    H["Sleep(16)"] --> I["Windows 15.6ms Timer Tick"]
    I --> J["Actual Sleep ~31ms (~32 FPS)"]
    end
```
**Sources:** `[docs/speed-fix.md:1-43]`, `[src/kernel_stubs.cpp:14-14]()`

---

## 2. Timebase Scaling and `__rdtsc()` Interception

A secondary timing issue affects PowerPC (PPC) instructions that query the timebase register (`mftb` - move from timebase).

### Implementation and Root Cause

- **File/Symbol:** `[ppc/ppc_detail.h:46-46]()` and `[docs/speed-fix.md:46-46]()`.
- **The Issue:** XenonRecomp translates PPC `mftb` instructions into host `__rdtsc()` calls. On the Xbox 360 Xenon CPU, the timebase runs at **49.875 MHz**. On modern host x86-64 CPUs, `__rdtsc()` reflects the core frequency (**~3–4 GHz**), running 60x to 80x faster than expected. This breaks game logic reliant on timebase deltas for profiling, physics timeouts, or scripted delays.
- **The Solution:** The ReXGlue SDK provides `PPC_QUERY_TIMEBASE()`, which delegates to `rex::chrono::Clock::QueryGuestTickCount()`. Since XenonRecomp code generation emits `__rdtsc()` directly, an override macro injected into `ppc_detail.h` intercepts these calls globally without modifying generated translation units.

```cpp
#include <rex/time/clock.h>

inline uint64_t __ppc_query_timebase() {
    return rex::chrono::Clock::QueryGuestTickCount();
}

#define __rdtsc() __ppc_query_timebase()
```
*(Source: `[docs/speed-fix.md:52-62]()`)*

```mermaid
graph TD
    A["PPC mftb Instruction"] --> B["XenonRecomp Codegen Output"]
    B --> C["__rdtsc() Host Call"]
    C --> D["__ppc_query_timebase() Macro Intercept"]
    D --> E["rex::chrono::Clock::QueryGuestTickCount()"]
    E --> F["Scaled 49.875 MHz Guest Ticks"]
```
**Sources:** `[docs/speed-fix.md:44-65]`, `[ppc/ppc_detail.h:46-46]()`

---

## 3. Practical Application & Build Workflow

Applying these timing fixes requires targeted edits to kernel stubs and core compilation headers, followed by a full project recompilation.

1. **VdSwap Update:** Modify `[src/kernel_stubs.cpp]()` inside `PPC_FUNC(__imp__VdSwap)` to integrate the `QueryPerformanceCounter` pacing loop `[docs/speed-fix.md:66-68]()`.
2. **Timebase Macro:** Add the `__rdtsc()` override and `#include <rex/time/clock.h>` to `[ppc/ppc_detail.h]()` `[docs/speed-fix.md:69-71]()`.
3. **Rebuild:** Because `ppc_detail.h` is globally included across all recompiled translation units, a full project clean and rebuild is mandatory `[docs/speed-fix.md:72-73]()`.

```mermaid
graph LR
    A["Edit src/kernel_stubs.cpp"] --> C["Full Clean & Rebuild"]
    B["Edit ppc/ppc_detail.h"] --> C
    C --> D["Accurate 60 Hz Pacing & 50 MHz Timebase"]
```
**Sources:** `[docs/speed-fix.md:66-79]`, `[src/kernel_stubs.cpp:1-1]`, `[ppc/ppc_detail.h:1-1]()`

---

# Page: Legacy XenonRecomp Track

# Legacy XenonRecomp Track

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/README.md](legacy/README.md)

</details>



The `legacy/` directory preserves artifacts from the pre-v0.8.0 pipeline, which integrated with `hedge-dev/XenonRecomp` and an early `ReXGlue v0.1.x` runtime [legacy/README.md:1-4](). With the release of ReXGlue v0.8.0, the project pivoted to a native recompiler (`rexglue codegen`), an integrated extraction/analysis toolchain, and a manifest-driven project layout [legacy/README.md:4-7](). XenonRecomp is no longer a dependency, but these files remain for historical reference and compatibility support [legacy/README.md:7-9]().

```
Title: Transition from Legacy Track to ReXGlue v0.8.0
```
```mermaid
graph TD
    subgraph LegacyTrack ["Legacy Track (pre-v0.8.0)"]
        XenonRecomp["hedge-dev/XenonRecomp"]
        ProjTemplate["legacy/templates/project-xenonrecomp/"]
        PostCodegen["legacy/tools/post_codegen.py"]
        Patches["legacy/patches/"]
    end
    subgraph ModernTrack ["ReXGlue v0.8.0 SDK"]
        RexGlueCodegen["rexglue codegen"]
        ReXApp["rex::ReXApp"]
        FunctionDispatcher["FunctionDispatcher"]
        Builders["src/codegen/builders/"]
    end
    XenonRecomp --> RexGlueCodegen
    ProjTemplate --> ReXApp
    PostCodegen --> FunctionDispatcher
    Patches --> Builders
```
Sources: `legacy/README.md:1-17`

---

## 6.1. Legacy Project Template

The legacy project template provided the initial scaffolding for the v0.1.x runtime, featuring manual VEH handlers, custom input drivers, and manual macro overrides [legacy/README.md:11-14](). These components have been entirely superseded by the modern `ReXApp` architecture and SDK-native features [legacy/README.md:13-14]().

For details on the legacy project template, its files (`main.cpp`, `menu/settings`, `keyboard_driver`, `test_boot`, `stubs.cpp`, `ppc_config.h` macros, and CMake files), and their v0.8.0 replacements, see [Legacy Project Template](#6.1).

Sources: `legacy/README.md:11-14`

---

## 6.2. Legacy Configs, Patches & Post-Codegen

The legacy track relied on external TOML configurations, instruction patches (such as `altivec-vmx`, `missing-instructions`, and `saintsrow`), and python post-processing scripts to re-apply macro modifications after codegen runs [legacy/README.md:15-16]() [legacy/README.md:21-22](). In v0.8.0, instruction coverage is built directly into the core recompiler codebase [legacy/README.md:15-16]().

```
Title: Porting Patterns from Legacy to Modern SDK
```
```mermaid
graph TD
    subgraph LegacyArtifacts ["Legacy Artifacts"]
        LegacyStubs["legacy/templates/project-xenonrecomp/src/stubs.cpp"]
        LegacyPatches["legacy/patches/"]
    end
    subgraph ModernReplacements ["Modern SDK Equivalents"]
        OverridesExample["templates/overlay/src/overrides.example.cpp"]
        StubsDoc["templates/STUBS.md"]
        CodegenBuilders["src/codegen/builders/"]
    end
    LegacyStubs --> OverridesExample
    LegacyStubs --> StubsDoc
    LegacyPatches --> CodegenBuilders
```
Sources: `legacy/README.md:15-16` [legacy/README.md:19-22]()

For details on legacy configuration examples, instruction patches, `post_codegen.py`, and the older workflow documentation, see [Legacy Configs, Patches & Post-Codegen](#6.2).

---

# Page: Legacy Project Template

# Legacy Project Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/templates/ppc_config.h](legacy/templates/ppc_config.h)
- [legacy/templates/project-xenonrecomp/CMakeLists.txt](legacy/templates/project-xenonrecomp/CMakeLists.txt)
- [legacy/templates/project-xenonrecomp/CMakePresets.json](legacy/templates/project-xenonrecomp/CMakePresets.json)
- [legacy/templates/project-xenonrecomp/src/keyboard_driver.cpp](legacy/templates/project-xenonrecomp/src/keyboard_driver.cpp)
- [legacy/templates/project-xenonrecomp/src/keyboard_driver.h](legacy/templates/project-xenonrecomp/src/keyboard_driver.h)
- [legacy/templates/project-xenonrecomp/src/main.cpp](legacy/templates/project-xenonrecomp/src/main.cpp)
- [legacy/templates/project-xenonrecomp/src/menu.cpp](legacy/templates/project-xenonrecomp/src/menu.cpp)
- [legacy/templates/project-xenonrecomp/src/menu.h](legacy/templates/project-xenonrecomp/src/menu.h)
- [legacy/templates/project-xenonrecomp/src/settings.cpp](legacy/templates/project-xenonrecomp/src/settings.cpp)
- [legacy/templates/project-xenonrecomp/src/settings.h](legacy/templates/project-xenonrecomp/src/settings.h)
- [legacy/templates/project-xenonrecomp/src/stubs.cpp](legacy/templates/project-xenonrecomp/src/stubs.cpp)
- [legacy/templates/project-xenonrecomp/src/test_boot.cpp](legacy/templates/project-xenonrecomp/src/test_boot.cpp)

</details>



## Purpose and Scope
This document details the architecture and implementation of the pre-v0.8.0 legacy project template (`legacy/templates/project-xenonrecomp`), which served as the primary scaffolding model for statically recompiling Xbox 360 titles into native x86-64 C++ executables. It covers core modules including build system configurations, PowerPC context translation macros (`ppc_config.h`), Vectored Exception Handling (VEH) crash and fault recovery (`main.cpp`, `test_boot.cpp`), input routing (`keyboard_driver.cpp`), UI menu systems (`menu.cpp`), and kernel/XAM API stubs (`stubs.cpp`). Finally, it contrasts these legacy mechanisms with their modern ReXGlue v0.8.0 equivalents.

---

## 1. Build System and Configuration
The legacy project template relies on CMake (version 3.25 or higher) and presets to configure multi-config Ninja builds targeting x86-64 hosts [`legacy/templates/project-xenonrecomp/CMakeLists.txt:3-8`, `legacy/templates/project-xenonrecomp/CMakePresets.json:3-12`]. 

The build environment locates the ReXGlue SDK via the `REXSDK` environment variable or falls back to a local workspace path [`legacy/templates/project-xenonrecomp/CMakeLists.txt:11-16`]. It defines two primary execution targets:
* `mygame`: A windowed GUI executable incorporating ImGui dialogues, window management, and native input [`legacy/templates/project-xenonrecomp/CMakeLists.txt:33-52`].
* `mygame_test`: A headless console boot test executable designed to isolate runtime initialization failures without GUI overhead [`legacy/templates/project-xenonrecomp/CMakeLists.txt:90-95`].

To ensure symbol precedence over linked libraries (such as `rexkernel.lib`), the template applies the MSVC linker flag `/force:multiple` [`legacy/templates/project-xenonrecomp/CMakeLists.txt:81-87`]. Compile-time options enforce strict floating-point math and disable strict aliasing [`legacy/templates/project-xenonrecomp/CMakeLists.txt:67-75`].

```mermaid
graph TD
    sub5[""CMakePresets.json""] --> sub6[""win-amd64 Preset""]
    sub6 --> sub7[""CMakeLists.txt""]
    sub7 --> sub8[""find_package(rexglue)""]
    sub7 --> sub9[""add_executable(mygame)""]
    sub7 --> sub10[""add_executable(mygame_test)""]
    sub9 --> sub11[""src/main.cpp""]
    sub9 --> sub12[""src/stubs.cpp""]
    sub10 --> sub13[""src/test_boot.cpp""]
```
*Sources: `legacy/templates/project-xenonrecomp/CMakeLists.txt:1-128`, `legacy/templates/project-xenonrecomp/CMakePresets.json:1-41`*

---

## 2. PowerPC Macro Layer and Indirect Calls
Translation of PowerPC execution semantics to x86-64 is heavily mediated by `ppc_config.h` [legacy/templates/ppc_config.h:1-103]. This header defines image layout boundaries (`PPC_IMAGE_BASE`, `PPC_CODE_BASE`) and overrides safety traps [`legacy/templates/ppc_config.h:14-33`].

The `PPC_CALL_INDIRECT_FUNC` macro handles dynamic function pointers by evaluating three runtime branches [`legacy/templates/ppc_config.h:43-96`]:
1. **NULL Target Check**: Intercepts zero-valued targets, logging a rate-limited warning and setting `r3` to `0` [`legacy/templates/ppc_config.h:46-53`].
2. **Import Thunk Decoding**: Detects addresses within the image range below the code base, decoding standard PowerPC thunk patterns (`lis`, `lwz`, `mtctr`, `bctr`) to resolve Import Address Table (IAT) targets [`legacy/templates/ppc_config.h:54-78`].
3. **Direct Code Range Lookup**: Maps valid code range pointers directly to recompiled function pointers [`legacy/templates/ppc_config.h:86-95`].

```mermaid
graph TD
    sub14[""PPC_CALL_INDIRECT_FUNC(x)""] --> sub15{"Target == 0?"}
    sub15 -- Yes --> sub16[""Set r3=0, skip""]
    sub15 -- No --> sub17{"In Import Thunk Range?"}
    sub17 -- Yes --> sub18[""Decode lis/lwz/mtctr/bctr""]
    sub18 --> sub19[""Resolve IAT Entry""]
    sub17 -- No --> sub20{"In Code Range?"}
    sub20 -- Yes --> sub21[""PPC_LOOKUP_FUNC and execute""]
    sub20 -- No --> sub22[""Out-of-range Warning""]
```
*Sources: `legacy/templates/ppc_config.h:9-96`*

---

## 3. Runtime Environment and Exception Handling
The legacy entry point (`src/main.cpp`) and the console test runner (`src/test_boot.cpp`) set up robust Vectored Exception Handling (VEH) to capture crashes, record register dumps, and dynamically commit guest memory pages on demand [`legacy/templates/project-xenonrecomp/src/main.cpp:92-168`, `legacy/templates/project-xenonrecomp/src/test_boot.cpp:18-68`].

* **`CrashVEH`**: Records thread IDs, exception codes, faulting instruction pointers (`RIP`), and general-purpose registers to `mygame_crash.log` [`legacy/templates/project-xenonrecomp/src/main.cpp:92-142`].
* **`GuestPageCommitHandler`**: Catches access violations within the guest memory window (`0x100000000` to `0x200000000`), committing 4KB memory pages via `VirtualAlloc` on first access [`legacy/templates/project-xenonrecomp/src/main.cpp:147-159`].
* **`NullPageHandler`**: Intercepts null-pointer reads in guest memory, decodes x86-64 load instructions (`mov reg, [mem]`), zeros out the destination register, and advances `RIP` to prevent abrupt termination [`legacy/templates/project-xenonrecomp/src/test_boot.cpp:20-64`].

```mermaid
graph TD
    sub23[""CPU Access Violation""] --> sub24{"Exception Code?"}
    sub24 -- STATUS_ACCESS_VIOLATION --> sub25{"Address Range?"}
    sub25 -- Within Guest Memory --> sub26[""GuestPageCommitHandler: VirtualAlloc()""]
    sub25 -- Within Null Page --> sub27[""NullPageHandler: Decode mov & zero reg""]
    sub25 -- Other Unhandled --> sub28[""CrashVEH / CrashHandler log state & abort""]
```
*Sources: `legacy/templates/project-xenonrecomp/src/main.cpp:92-168`, `legacy/templates/project-xenonrecomp/src/test_boot.cpp:18-120`*

---

## 4. Input, UI, and Settings Persistence
User configuration and controls are managed through TOML-backed settings files parsed via `toml++` [`legacy/templates/project-xenonrecomp/src/settings.cpp:8-45`]. 

The input pipeline (`keyboard_driver.cpp` / `.h`) implements a merged driver combining polling via `GetAsyncKeyState` for keyboards and dynamically loaded XInput libraries (`xinput1_4.dll`, `xinput1_3.dll`, `xinput9_1_0.dll`) for real Xbox controllers [`legacy/templates/project-xenonrecomp/src/keyboard_driver.cpp:32-156`]. The menu system (`menu.cpp`) supplies ImGui dialog wrappers (`GraphicsDialog`, `GameDialog`, `DebugDialog`) to modify rendering paths, resolution scales, cheats, and multiplayer sign-in flags at runtime [`legacy/templates/project-xenonrecomp/src/menu.cpp:42-185`].

```mermaid
graph TD
    sub29[""LoadSettings()""] --> sub30[""toml::parse_file()""]
    sub30 --> sub31[""MyGameSettings struct""]
    sub31 --> sub32[""MenuSystem::BuildMenuBar()""]
    sub32 --> sub33[""GraphicsDialog / GameDialog / DebugDialog""]
    sub31 --> sub34[""KeyboardInputDriver""]
    sub34 --> sub35[""PollKeyboard() (GetAsyncKeyState)""]
    sub34 --> sub36[""GetXInputGetState() (XInput DLL)""]
    sub35 & sub36 --> sub37[""Merged Controller State""]
```
*Sources: `legacy/templates/project-xenonrecomp/src/keyboard_driver.cpp:32-173`, `legacy/templates/project-xenonrecomp/src/menu.cpp:40-185`, `legacy/templates/project-xenonrecomp/src/settings.cpp:8-45`*

---

## 5. Kernel Stubs and Overrides
`src/stubs.cpp` implements missing Xbox 360 kernel and XAM APIs [`legacy/templates/project-xenonrecomp/src/stubs.cpp:1-50`]. Because object files link prior to SDK static libraries, these functions override weak symbols or provide stubbed returns for non-essential subsystems such as UI dialogs and USB cameras (`XUsbcam*`) [`legacy/templates/project-xenonrecomp/src/stubs.cpp:32-63`].

Crucially, local multiplayer support is achieved by overriding user sign-in state routines (`__imp__XamUserGetSigninState`, `__imp__XamUserGetSigninInfo`, `__imp__XamUserGetXUID`, `__imp__XamUserGetName`), allowing all four local user slots to report as connected with distinct generated XUIDs [`legacy/templates/project-xenonrecomp/src/stubs.cpp:70-170`]. Additionally, content license validation is bypassed by overriding `sub_823245B0` to populate full entitlement masks [`legacy/templates/project-xenonrecomp/src/stubs.cpp:39-50`].

```mermaid
graph TD
    sub38[""Game Execution""] --> sub39[""XamUserGetSigninState""]
    sub39 --> sub40[""Check g_game_user_connected[user_index]""]
    sub40 --> sub41[""Return local sign-in state (1)""]
    sub38 --> sub42[""XamUserGetSigninInfo""]
    sub42 --> sub43[""Populate kUserXuids & kUserNames""]
    sub38 --> sub44[""sub_823245B0 (Content License)""]
    sub44 --> sub45[""Store 0xFFFFFFFF (Full License Mask)""]
```
*Sources: `legacy/templates/project-xenonrecomp/src/stubs.cpp:39-170`*

---

## 6. Evolution and v0.8.0 Replacements
The legacy project template was retired in favor of the standardized ReXGlue v0.8.0 SDK architecture due to maintenance overhead and tight coupling between game-specific stubs and global compilation units. 

| Legacy Component (`project-xenonrecomp`) | Modern ReXGlue v0.8.0 Replacement |
| :--- | :--- |
| `ppc_config.h` manual macro definitions & thunk decoders | Automated SDK code generation and unified runtime symbol resolution |
| `src/main.cpp` custom VEH crash/null-page handlers | Centralized `crash_diag.cpp` with integrated `dbghelp` symbolization |
| `src/keyboard_driver.cpp` custom XInput/polling bridge | Unified platform input drivers via `rex::input` SDK systems |
| `src/stubs.cpp` manual API overrides & multi-user hooks | Manifest-driven configuration (`manifest.toml`) and automated hook registration |
| Manual CMake boilerplate & `/force:multiple` | Standardized `rexglue` CMake package configuration (`find_package(rexglue)`) |

*Sources: `legacy/templates/project-xenonrecomp/CMakeLists.txt:1-128`, `legacy/templates/project-xenonrecomp/src/main.cpp:1-169`, `legacy/templates/project-xenonrecomp/src/stubs.cpp:1-194`, `legacy/templates/ppc_config.h:1-103`*

---

# Page: Legacy Configs, Patches & Post-Codegen

# Legacy Configs, Patches & Post-Codegen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/config/example-xenonrecomp.toml](legacy/config/example-xenonrecomp.toml)
- [legacy/config/example_rexglue-v0.1.toml](legacy/config/example_rexglue-v0.1.toml)
- [legacy/docs/xenonrecomp-workflow.md](legacy/docs/xenonrecomp-workflow.md)
- [legacy/patches/xenonrecomp-altivec-vmx.patch](legacy/patches/xenonrecomp-altivec-vmx.patch)
- [legacy/patches/xenonrecomp-missing-instructions.patch](legacy/patches/xenonrecomp-missing-instructions.patch)
- [legacy/patches/xenonrecomp-saintsrow-instructions.patch](legacy/patches/xenonrecomp-saintsrow-instructions.patch)
- [legacy/tools/post_codegen.py](legacy/tools/post_codegen.py)

</details>



## Purpose and Scope
This page documents the configuration schemas, instruction patches, and post-processing tools used in the legacy `XenonRecomp` track (`legacy/`). It covers TOML configuration examples for binary analysis and recompilation, instruction patches for Altivec/VMX and missing PowerPC instructions (`altivec-vmx`, `missing-instructions`, `saintsrow`), and the macro re-application logic implemented in `legacy/tools/post_codegen.py` [legacy/tools/post_codegen.py:1-11]() to maintain safety overrides across codegen passes.

---

## 1. Legacy TOML Configuration Models

The legacy recompilation pipeline relies on TOML configuration files to control binary analysis parameters, ABI register save/restore addresses, manual function boundaries, and switch table expansions [legacy/config/example-xenonrecomp.toml:1-88](), [legacy/config/example_rexglue-v0.1.toml:1-62]().

### XenonRecomp Configuration (`example-xenonrecomp.toml`)
The configuration file specifies input/output paths, ABI function entry points for register saving, and manual function overrides to correct `.pdata` analysis errors where switch tables (`bctr`) cause static analysis to incorrectly split functions [legacy/config/example-xenonrecomp.toml:4-65]():
- **ABI Save/Restore Addresses**: Explicit pointers for `savegprlr_14_address`, `restgprlr_14_address`, `savefpr_14_address`, `restfpr_14_address`, `savevmx_14_address`, and `restvmx_14_address` [legacy/config/example-xenonrecomp.toml:11-18]().
- **Manual Function Definitions**: Overrides for auto-detected function splitting. Manual entries define new functions to replace broken boundaries without suppressing adjacent auto-detected functions [legacy/config/example-xenonrecomp.toml:24-65]().
- **Optimization Toggles**: Global flags under `[optimizations]` (`skip_lr`, `skip_msr`, `ctr_as_local`, `xer_as_local`, `cr_as_local`, etc.) defaulted to `false` for initial compilation passes [legacy/config/example-xenonrecomp.toml:67-78]().

### ReXGlue v0.1 Configuration (`example_rexglue-v0.1.toml`)
The transition configuration model refines function sizing and introduces explicit switch table definitions with register mapping and target label arrays [legacy/config/example_rexglue-v0.1.toml:4-219]():
- **Analysis parameters**: `max_jump_extension` bounds indirect jump resolution [legacy/config/example_rexglue-v0.1.toml:19-21]().
- **Function Overrides**: Maps specific code addresses to exact byte sizes or end boundaries (`end = 0x...`), covering C++ `this`-adjustor thunks and missed vtable entries [legacy/config/example_rexglue-v0.1.toml:23-60]().
- **Switch Table Arrays**: `[[switch_tables]]` blocks enumerating `address`, target `register`, and `labels` arrays [legacy/config/example_rexglue-v0.1.toml:64-81]().

```mermaid
title "TOML Configuration Data Flow to Recompiler Entities"
graph TD
    A["example-xenonrecomp.toml"] -->|ParseABI| B["ABI Addresses"]
    A -->|ParseFunctions| C["Manual Function Boundaries"]
    D["example_rexglue-v0.1.toml"] -->|ParseSwitchTables| E["Switch Table Arrays"]
    D -->|ParseOverrides| F["Function Size/End Overrides"]
    B --> G["RecompilerContext"]
    C --> G
    E --> G
    F --> G
```
Sources: [legacy/config/example-xenonrecomp.toml:1-88](), [legacy/config/example_rexglue-v0.1.toml:1-82]()

---

## 2. XenonRecomp Instruction Patches

Because `XenonRecomp` was designed for generic PowerPC architectures, several Xbox 360-specific and Altivec/VMX instructions, as well as complex instruction forms, were missing from upstream releases. Patches modify `XenonRecomp/recompiler.cpp` to add explicit code generation handlers [legacy/docs/xenonrecomp-workflow.md:44-51]().

### Altivec/VMX Extensions (`xenonrecomp-altivec-vmx.patch`)
Adds handlers for vector and condition register manipulation:
- `PPC_INST_CCTPH`: Cell SPE cache touch hint (treated as a no-op) [legacy/patches/xenonrecomp-altivec-vmx.patch:9-11]().
- `PPC_INST_CROR` / `PPC_INST_CRORC`: Condition register logical operations mapping bitfields to `ctx.crN` local or context structures [legacy/patches/xenonrecomp-altivec-vmx.patch:13-50]().
- `PPC_INST_EQV`: Equivalence bitwise operations [legacy/patches/xenonrecomp-altivec-vmx.patch:59-63]().
- Vector arithmetic: `PPC_INST_VADDSBS`, `PPC_INST_VADDSHS`, `PPC_INST_VADDSWS`, `PPC_INST_VAVGUH`, `PPC_INST_VCFPUXWS128`, and `PPC_INST_VCMPEQUH` utilizing `simde` intrinsics [legacy/patches/xenonrecomp-altivec-vmx.patch:81-139]().

### General Missing Instructions (`xenonrecomp-missing-instructions.patch`)
Adds core PowerPC update-form instructions and arithmetic operations:
- Integer arithmetic & carry: `PPC_INST_ADDC`, `PPC_INST_ADDME` [legacy/patches/xenonrecomp-missing-instructions.patch:9-29]().
- Conditional branch variants: `PPC_INST_BDZF`, `PPC_INST_BDNZF`, `PPC_INST_BDNZT` [legacy/patches/xenonrecomp-missing-instructions.patch:38-53]().
- Update-form loads and stores: `PPC_INST_LBZUX`, `PPC_INST_LDUX`, `PPC_INST_LFDU` [legacy/patches/xenonrecomp-missing-instructions.patch:124-155]().

### Title-Specific Patches (`xenonrecomp-saintsrow-instructions.patch`)
Includes specialized optimizations and edge-case instructions required by titles such as *Saints Row*:
- Cache management: `PPC_INST_DCBF`, `PPC_INST_DCBST` [legacy/patches/xenonrecomp-saintsrow-instructions.patch:56-60]().
- Floating-point reciprocals: `PPC_INST_FRSQRTE` [legacy/patches/xenonrecomp-saintsrow-instructions.patch:80-84]().
- High-multiplication: `PPC_INST_MULHDU` using `_umul128` [legacy/patches/xenonrecomp-saintsrow-instructions.patch:93-98]().
- Vector bitwise complement: `PPC_INST_VANDC` mapping to `simde_mm_andnot_si128` [legacy/patches/xenonrecomp-saintsrow-instructions.patch:140-145]().

```mermaid
title "Patch Application to Recompiler Code Generation"
graph TD
    A["XenonRecomp Source Tree"] --> B["recompiler.cpp"]
    C["xenonrecomp-altivec-vmx.patch"] -->|git apply| B
    D["xenonrecomp-missing-instructions.patch"] -->|git apply| B
    E["xenonrecomp-saintsrow-instructions.patch"] -->|git apply| B
    B -->|Generates C++| F["Translated Functions"]
```
Sources: [legacy/patches/xenonrecomp-altivec-vmx.patch:1-144](), [legacy/patches/xenonrecomp-missing-instructions.patch:1-159](), [legacy/patches/xenonrecomp-saintsrow-instructions.patch:1-147]()

---

## 3. Post-Codegen Macro Re-application (`post_codegen.py`)

Running the static recompiler codegen step overwrites generated header files (`*_init.h`). To preserve safety macro overrides without manual editing after every generation pass, `legacy/tools/post_codegen.py` automatically injects validation logic [legacy/tools/post_codegen.py:1-11]().

### Implementation Mechanics
- **Safety Block Generation**: `make_safety_overrides()` generates a C++ preprocessor block that includes the configuration header and re-defines `PPC_CALL_INDIRECT_FUNC` and `PPC_UNIMPLEMENTED` [legacy/tools/post_codegen.py:18-61]().
- **Indirect Call Validation**: `PPC_CALL_INDIRECT_FUNC` verifies that the target address is non-zero, falls within valid code bounds (`{code_start_macro}` to `{code_end_macro}`), and resolves to a valid function slot via `PPCFuncTable::getFunc(target)` before invocation; otherwise, it zeroes `ctx.r3.u64` and breaks [legacy/tools/post_codegen.py:27-46]().
- **Unimplemented Instruction Handling**: `PPC_UNIMPLEMENTED` intercepts missing opcode traps, logging a single warning to `stdout` instead of crashing execution [legacy/tools/post_codegen.py:48-60]().
- **File Injection**: `main()` checks if overrides are already present, locates `#pragma once` in the target header, and inserts the block [legacy/tools/post_codegen.py:66-98]().

```mermaid
title "Post-Codegen Fixup Data Flow in post_codegen.py"
graph TD
    A["rexglue.exe codegen"] -->|Overwrites Header| B["*_init.h"]
    C["post_codegen.py"] -->|Reads Args| D["game_config.h"]
    B -->|Check Existing Overrides| E{Already Present?}
    E -->|Yes| F["Skip Injection"]
    E -->|No| G["Inject Safety Block after #pragma once"]
    D --> G
    G --> H["PPC_CALL_INDIRECT_FUNC & PPC_UNIMPLEMENTED Active"]
```
Sources: [legacy/tools/post_codegen.py:1-105]()

---

## 4. Legacy Workflow & Post-Processing

The legacy workflow documented in `legacy/docs/xenonrecomp-workflow.md` outlines the end-to-end process for building and integrating recompiled binaries [legacy/docs/xenonrecomp-workflow.md:1-20]().

### Header Linkage Fix-Up
Generated headers use `PPC_EXTERN_FUNC` declarations for all functions, including kernel import stubs (`__imp__*`). Because the ReXGlue SDK defines these imports with `extern "C"` linkage (`rexkernel.lib`), post-processing via `sed` is required to convert kernel import declarations to use `PPC_EXTERN_IMPORT`:
```bash
sed -i 's/PPC_EXTERN_FUNC(__imp__/PPC_EXTERN_IMPORT(__imp__/g' ppc_recomp_shared.h
```
This ensures symbol resolution matches between recompiled references and the SDK kernel stubs [legacy/docs/xenonrecomp-workflow.md:92-104]().

Sources: [legacy/docs/xenonrecomp-workflow.md:1-165]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/xbla-triage-findings.md](docs/xbla-triage-findings.md)
- [templates/README.md](templates/README.md)
- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



Purpose and Scope: This page provides definitions for domain-specific terminology, container formats, ReXGlue SDK components, compilation pipeline constructs, and runtime debugging mechanisms used across the `360tools` toolkit.

---

## 1. Container & Storage Formats

* **XEX2**: The Xbox Executable format version 2. It contains encrypted or compressed sections (utilizing AES and LZX), import tables, and security certificates. It is parsed internally by ReXGlue or inspected via triage utilities [README.md:54-55]().
* **STFS**: SecureSignedFileSystem (LIVE, PIRS, CON). The container format utilized for Xbox Live Arcade (XBLA) packages, downloadable content (DLC), and title updates, featuring internal file tables and cluster allocation maps [README.md:52]().
* **XDVDFS**: Xbox Disc Virtual File System. The file system layout used for Xbox and Xbox 360 disc images (ISO/XGD), featuring a B-tree directory structure [README.md:53]().
* **XGD1 / XGD2**: Xbox Game Disc formats (XGD1 for original Xbox, XGD2 for Xbox 360). Handled by disk extraction utilities such as `tools/extract_iso.py` [README.md:53]().
* **LZX**: A compression algorithm employed within XEX2 binaries and package containers, requiring decompression during binary extraction and PE reconstruction [README.md:55]().

```mermaid
title "ContainerFormatsToExtractionTools"
graph TD
  XEX2["XEX2"] --> Harness["recomp_harness.py"]
  STFS["STFS"] --> ExtractSTFS["extract_stfs.py"]
  XDVDFS["XDVDFS_XGD1_XGD2"] --> ExtractISO["extract_iso.py"]
  ExtractSTFS --> Harness
  ExtractISO --> Harness
```
Sources: `README.md`, `tools/harness/recomp_harness.py`

---

## 2. ReXGlue SDK & Tooling Architecture

* **ReXGlue**: The core static recompiler SDK v0.8.0 that translates PowerPC binaries into native x86-64 C++ code [README.md:3]().
* **rexruntime.dll**: The runtime library providing guest memory management, execution context, and hardware abstractions (D3D12/Vulkan, audio, input).
* **ReXApp**: The base application lifecycle class subclassed per project to handle initialization hooks (`OnPreSetup`, `OnPostLoadXexImage`, `OnPreLaunchModule`, `OnConfigurePaths`) [README.md:112-114]().
* **rexglue init / codegen**: Command-line utilities provided by the SDK to scaffold project structure, generate manifests, and execute PowerPC-to-C++ compilation [README.md:12-14]().
* **XenonRecomp**: The legacy pre-v0.8.0 recompilation pipeline retained in `legacy/` for archival reference [README.md:27-28]().
* **manifest**: A TOML-based configuration file governing recompiler parameters, entry points, and project metadata [README.md:12]().
* **Tiers**: The four incremental execution stages defined in the recompilation harness (`extract`, `codegen`, `build`, `boot`) [tools/harness/recomp_harness.py:9-14]().
* **Import Inventory**: The authoritative list of kernel imports harvested directly from ReXGlue's resolved `*_init.h` files (`__imp__NAME`) [tools/harness/README.md:24-26]().
* **High-Base Title**: Titles compiled with an elevated image base (e.g., `0x92000000` such as Aegis Wing or Hexic HD) requiring specialized base-address alignment in the runtime [docs/xbla-triage-findings.md:40-43]().

```mermaid
title "ReXGluePipelineToCodeEntities"
graph TD
  CLIInit["rexglue_init"] --> Manifest["manifest_toml"]
  CLICodegen["rexglue_codegen"] --> AppH["ReXApp"]
  Harness["recomp_harness.py"] --> CLIInit
  Harness --> CLICodegen
  Harness --> Report["REPORT.md"]
```
Sources: `README.md`, `tools/harness/recomp_harness.py`, `docs/xbla-triage-findings.md`

---

## 3. Codegen Analysis & Auto-Resolution

* **UnresolvedCall**: A codegen error triggered when a branch target is not identified as a valid function boundary by the static analysis scanner [tools/harness/README.md:17-18]().
* **Auto-Resolve**: A harness mechanism in `recomp_harness.py` that parses `UnresolvedCall` errors, injects `[entrypoint.functions]` entry hints into the manifest, and retries code generation [tools/harness/README.md:18-22]().
* **Divergence Guard**: A safety feature that halts auto-resolve iteration loops when hint generation diverges or spawns excessive cascading unresolved calls [docs/xbla-triage-findings.md:57-61]().

Sources: `tools/harness/README.md`, `docs/xbla-triage-findings.md`

---

## 4. Runtime, Execution & Debugging

* **PPCContext**: The guest CPU register context structure maintained across native x86-64 execution boundaries.
* **Guest Base 0x100000000**: The virtual memory address space base mapped for guest execution.
* **protect_zero**: A runtime configuration parameter controlling null-pointer dereference detection.
* **VEH**: Vectored Exception Handling utilized by crash diagnostics (`crash_diag.cpp`) to capture and classify access violations [templates/README.md:14]().
* **RelWithDebInfo**: A CMake build configuration required by `crash_diag.cpp` to correctly resolve symbols and generate symbolized stack walks [README.md:69]().
* **Furthest Stage**: The maximum lifecycle phase reached during automated batch boot testing (`extract` → `codegen` → `build` → `boot`) [tools/harness/README.md:14-15]().

Sources: `README.md`, `templates/README.md`, `tools/harness/README.md`

---

## 5. Dispatch & Interop

* **FunctionDispatcher**: The core execution engine managing guest function dispatch and indirect branch resolution.
* **Dispatch Tolerance**: A mechanism overriding strict validation to tolerate calls to null, invalid, or unregistered guest functions [templates/README.md:13-14]().
* **NoopTrap**: A logging mechanism triggered when dispatch tolerance encounters an unhandled or unregistered function invocation [templates/README.md:14]().
* **REX_EXPORT / REX_HOOK**: Macros utilized to export kernel stubs or hook existing SDK API implementations [templates/README.md:12-13]().
* **`/force:multiple`**: A linker flag required when overriding existing SDK symbols or merging custom stubs with runtime modules [templates/README.md:13-14]().
* **Kernel Stub**: Hand-written C++ implementation for unexported or missing kernel/XAM APIs residing in `stubs.cpp` [templates/README.md:12]().
* **XUsbcam**: The Xbox Vision Camera API stub bundle implemented in `templates/overlay/src/stubs.cpp`, resolving link errors for approximately 26% of XBLA titles [docs/xbla-triage-findings.md:24-31]().
* **XAM**: Xbox Application Module, providing system UI, achievements, user profiles, and storage services.

Sources: `templates/README.md`, `docs/xbla-triage-findings.md`