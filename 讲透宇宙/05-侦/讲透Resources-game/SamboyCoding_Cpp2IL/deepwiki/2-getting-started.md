<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)

</details>



This page provides guidance on installing and using Cpp2IL to reverse engineer IL2CPP-compiled Unity games back into managed .NET assemblies. It covers installation, basic usage patterns, and supported game formats.

## Installation

Cpp2IL is distributed as self-contained executables for Windows, Linux, and macOS. No installation is required.

### Download Options

You can obtain Cpp2IL through one of the following methods:

1.  **Release Builds**: Download stable milestone releases from the [GitHub Releases page](https://github.com/SamboyCoding/Cpp2IL/releases).
2.  **CI Builds**: For the latest development builds, CI builds for developers can be obtained from the project's NuGet feed [README.md:32-32]().
3.  **NuGet Package**: The core logic is available as `Samboy063.Cpp2IL.Core` on NuGet for integration into other projects [README.md:3-3]().

Sources: [README.md:3-3](), [README.md:32-32]()

## Basic Usage

Cpp2IL works by analyzing IL2CPP-compiled game binaries and their associated metadata to reconstruct the original .NET code structure. 

### High-Level Workflow
The following diagram bridges the user-facing command-line inputs to the internal `Cpp2IlRuntimeArgs` and the primary execution flow in `Program.cs`.

**Title: CLI to Runtime Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        GP["--game-path"]
        OA["--output-as"]
        UP["--use-processor"]
        LMM["--low-memory-mode"]
    end

    subgraph "Code Entity Space (Cpp2IL/Program.cs)"
        CLA["CommandLineArgs"]
        RPA["ResolvePathsFromCommandLine()"]
        CRA["Cpp2IlRuntimeArgs"]
        API["Cpp2IlApi.InitializeLibCpp2Il()"]
    end

    GP --> CLA
    OA --> CLA
    UP --> CLA
    LMM --> CLA
    CLA --> RPA
    RPA --> CRA
    CRA --> API
```
Sources: [Cpp2IL/CommandLineArgs.cs:10-74](), [Cpp2IL/Program.cs:29-53](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:7-26]()

### Command Line Structure

The basic syntax for using Cpp2IL is:
`Cpp2IL --game-path=PATH [options]`

For example, to process a Windows game and generate dummy DLLs:
`Cpp2IL --game-path="C:\Games\MyUnityGame" --output-as=dll`

The simplest usage for a Windows x86 or x64 game involves providing just the `--game-path`, which triggers automatic detection of the Unity version and necessary files [README.md:62-67]().

For a full reference of arguments, see [Command Line Interface](#2.1).

Sources: [README.md:62-67](), [Cpp2IL/CommandLineArgs.cs:12-13]()

## Supported Game Formats

Cpp2IL features a robust path resolution system in `Program.cs` that can handle various platforms and container formats automatically.

**Title: Path Resolution Heuristics**
```mermaid
graph TD
    subgraph "Format Detection (Program.cs)"
        START["ResolvePathsFromCommandLine"]
        MAC["HandleMacOSGamePath"]
        LINUX["HandleLinuxGamePath"]
        WIN["HandleWindowsGamePath"]
        APK["HandleSingleApk"]
        XAPK["HandleXapk"]
        IPA["HandleIpa"]
        PLUGIN["Cpp2IlPluginManager.TryProcessGamePath"]
    end

    subgraph "Target Context (Cpp2IlRuntimeArgs)"
        GA_DLL["PathToAssembly"]
        META["PathToMetadata"]
        UV["UnityVersion"]
    end

    START -->|Contains GameAssembly.dylib| MAC
    START -->|Contains GameAssembly.so| LINUX
    START -->|Directory| WIN
    START -->|.apk extension| APK
    START -->|.xapk extension| XAPK
    START -->|.ipa extension| IPA
    START -->|Unknown| PLUGIN

    MAC --> GA_DLL
    LINUX --> GA_DLL
    WIN --> GA_DLL
    APK --> GA_DLL
    
    MAC --> META
    LINUX --> META
    WIN --> META
    APK --> META
```
Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL/Program.cs:55-120](), [Cpp2IL/Program.cs:122-164](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:13-15]()

For detailed information on how specific formats are extracted and where temporary files are stored, see [Working with Game Files](#2.2).

### Summary of Platform Handling
*   **Windows**: Detects `GameAssembly.dll` and metadata in the `_Data` folder [Cpp2IL/Program.cs:175-200]().
*   **macOS**: Handles `.app` bundles, locating the dylib in `Contents/Frameworks` [Cpp2IL/Program.cs:58-60]().
*   **Linux**: Looks for `GameAssembly.so` and identifies the ELF executable [Cpp2IL/Program.cs:125-130]().
*   **Mobile**: Supports direct processing of `.apk`, `.xapk`/`.apkm`, and `.ipa`/`.tipa` files [Cpp2IL/Program.cs:42-47]().
*   **Plugins**: Third-party formats (like Orbis PKG) are handled via `Cpp2IlPluginManager.TryProcessGamePath` [Cpp2IL/Program.cs:50-51]().

## Processing Layers and Output Formats

The modern version of Cpp2IL uses a flexible system of output formats and processing layers.

### Processing Layers
Layers perform transformations on the code context before output. 
*   **Example**: The `attributeinjector` layer (enabled via `--use-processor`) restores attributes to the generated classes [README.md:42-44]().
*   **Usage**: `--use-processor=attributeinjector` [Cpp2IL/CommandLineArgs.cs:34-35]().

### Output Formats
Formats define the final product of the execution.
*   **Example**: `dll_il_recovery` enables analysis and generates managed assemblies with recovered IL [README.md:40-41]().
*   **Usage**: `--output-as=dll_il_recovery` [Cpp2IL/CommandLineArgs.cs:45-46]().

## Troubleshooting & Performance

*   **Low Memory Mode**: For extremely large games, use `--low-memory-mode`. This instructs the engine to reduce memory usage at the cost of performance [Cpp2IL/CommandLineArgs.cs:56-57](). This flag is passed to the `Cpp2IlApi` and `ApplicationAnalysisContext` [Cpp2IL.Core/Cpp2IlApi.cs:25-25]().
*   **WASM Support**: WebAssembly games may require a framework file to resolve function exports. Use `--wasm-framework-file` to provide the `*.framework.js` path [Cpp2IL/CommandLineArgs.cs:59-60]().
*   **Verbose Logging**: If analysis fails, use `--verbose` to see internal state changes and path resolution details [Cpp2IL/CommandLineArgs.cs:53-54]().
*   **Unity Version Detection**: If automatic detection fails, Cpp2IL attempts to read the version from `globalgamemanagers` or `data.unity3d` via `LibCpp2IlMain` [LibCpp2IL/LibCpp2IlMain.cs:52-77](). You can override this using `--force-unity-version` [Cpp2IL/CommandLineArgs.cs:26-27]().

Sources: [Cpp2IL/CommandLineArgs.cs:26-60](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:25-26](), [LibCpp2IL/LibCpp2IlMain.cs:52-77](), [Cpp2IL.Core/Cpp2IlApi.cs:25-25]()

---

