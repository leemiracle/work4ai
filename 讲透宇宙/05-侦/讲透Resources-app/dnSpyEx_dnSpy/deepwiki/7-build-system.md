<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [Build/AppHostPatcher/AppHostPatcher.csproj](Build/AppHostPatcher/AppHostPatcher.csproj)
- [Build/AppHostPatcher/Program.cs](Build/AppHostPatcher/Program.cs)
- [DnSpyCommon.props](DnSpyCommon.props)
- [DnSpyRoslyn.props](DnSpyRoslyn.props)
- [Extensions/dnSpy.AsmEditor/DnlibDialogs/Converters/BooleanToThicknessConverter.cs](Extensions/dnSpy.AsmEditor/DnlibDialogs/Converters/BooleanToThicknessConverter.cs)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/AppHostInfoGenerator.csproj](Extensions/dnSpy.Debugger/AppHostInfoGenerator/AppHostInfoGenerator.csproj)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/NRT.cs](Extensions/dnSpy.Debugger/AppHostInfoGenerator/NRT.cs)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs](Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ExeUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ExeUtils.cs)
- [build.ps1](build.ps1)
- [dnSpy.sln](dnSpy.sln)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs](dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReference.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReference.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReferenceConverter.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReferenceConverter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/MVVM/DataFieldVM.cs](dnSpy/dnSpy.Contracts.DnSpy/MVVM/DataFieldVM.cs)
- [dnSpy/dnSpy.Contracts.Logic/NRT.cs](dnSpy/dnSpy.Contracts.Logic/NRT.cs)
- [dnSpy/dnSpy/Images/ImageReferenceHelper.cs](dnSpy/dnSpy/Images/ImageReferenceHelper.cs)
- [dnSpy/dnSpy/Search/BooleanToThicknessConverter.cs](dnSpy/dnSpy/Search/BooleanToThicknessConverter.cs)
- [dnSpy/dnSpy/app.config](dnSpy/dnSpy/app.config)

</details>



The dnSpy build system orchestrates the compilation process across multiple target frameworks and architectures, combining PowerShell build scripts, custom MSBuild tasks, and GitHub Actions for CI/CD. It handles the complexity of building for both .NET Framework and modern .NET platforms while managing special requirements for debugging and decompilation capabilities.

## Overview of Build Targets

dnSpy supports multiple build targets to ensure compatibility with various .NET environments. The `DnSpyCommon.props` file defines the `TargetFrameworks` property, which currently includes `net48` for .NET Framework and `net10.0-windows` for modern .NET applications [DnSpyCommon.props:9]().

| Target Name | Framework | Architecture | Build Directory |
|-------------|-----------|--------------|----------------|
| netframework | .NET Framework 4.8 | AnyCPU (x86/x64) | net48 |
| net | .NET 10.0-windows | AnyCPU (x86/x64) | net10.0-windows |
| net-x86 | .NET 10.0-windows | x86 | net10.0-windows\win-x86\publish |
| net-x64 | .NET 10.0-windows | x64 | net10.0-windows\win-x64\publish |

Sources: [build.ps1:8-9](), [.github/workflows/build.yml:22-36](), [DnSpyCommon.props:9]()

## Build Script Architecture

The primary build mechanism is powered by `build.ps1`, a PowerShell script that orchestrates the build process.

```mermaid
flowchart TD
    Start["Build Script Entry (build.ps1)"] --> ParseArgs["Parse Arguments\nbuildtfm, NoMsbuild"]
    ParseArgs --> BuildMatrix["Determine Targets to Build\n(e.g., netframework, net, net-x86, net-x64)"]
    
    BuildMatrix -- "if $buildNetFramework" --> CallBuildNetFramework["Call Build-NetFramework"]
    BuildMatrix -- "if $buildNet" --> CallBuildNet["Call Build-Net"]
    BuildMatrix -- "if $buildNetX86" --> CallBuildSelfContainedNetX86["Call Build-SelfContainedNet x86"]
    BuildMatrix -- "if $buildNetX64" --> CallBuildSelfContainedNetX64["Call Build-SelfContainedNet x64"]

    subgraph "Build-NetFramework Function"
        BuildNetFramework["Build .NET Framework x86 and x64 binaries"]
        BuildNetFramework --> FwBuildCmd{"Using MSBuild?"}
        FwBuildCmd -->|Yes| FwMSBuild["msbuild -v:m -m -restore -t:Build -p:Configuration=$configuration"]
        FwBuildCmd -->|No| FwDotNet["dotnet build -v:m -c $configuration"]
        FwMSBuild & FwDotNet --> FwOrganizeOutput["Organize Output Files\n(Rename-Item, New-Item, Move-Item)"]
    end

    subgraph "Build-Net Function"
        BuildNet["Build .NET x86 and x64 binaries"]
        BuildNet --> NetBuildCmd{"Using MSBuild?"}
        NetBuildCmd -->|Yes| NetMSBuild["msbuild -v:m -m -restore -t:Build -p:Configuration=$configuration -p:TargetFramework=$net_tfm"]
        NetBuildCmd -->|No| NetDotNet["dotnet build -v:m -c $configuration -f $net_tfm"]
        NetMSBuild & NetDotNet --> NetOrganizeOutput["Organize Output Files\n(Rename-Item, New-Item, Move-Item)"]
        NetOrganizeOutput --> NetPatchExe["Patch .NET AppHosts\n(& $apphostpatcher_dir\\bin\\...\\AppHostPatcher.exe)"]
    end

    subgraph "Build-SelfContainedNet Function"
        BuildSelfContainedNet["Build self contained .NET binaries\n(for x86 or x64)"]
        BuildSelfContainedNet --> SCNetBuildCmd{"Using MSBuild?"}
        SCNetBuildCmd -->|Yes| SCNetMSBuild["msbuild -v:m -m -restore -t:Publish -p:Configuration=$configuration -p:TargetFramework=$net_tfm -p:RuntimeIdentifier=$rid -p:SelfContained=True"]
        SCNetBuildCmd -->|No| SCNetDotNet["dotnet publish -v:m -c $configuration -f $net_tfm -r $rid --self-contained"]
        SCNetMSBuild & SCNetDotNet --> SCNetOrganizeOutput["Organize Output Files\n(Rename-Item, New-Item, Move-Item)"]
        SCNetOrganizeOutput --> SCNetPatchExe["Patch self contained .NET AppHosts\n(& $apphostpatcher_dir\\bin\\...\\AppHostPatcher.exe)"]
    end

    CallBuildNetFramework --> Complete["Build Complete"]
    CallBuildNet --> Complete
    CallBuildSelfContainedNetX86 --> Complete
    CallBuildSelfContainedNetX64 --> Complete
```

The build script accepts two parameters:
- `buildtfm`: Specifies which target framework to build (`all`, `netframework`, `net`, `net-x86`, or `net-x64`) [build.ps1:3]()
- `NoMsbuild`: Switch to use `dotnet build` instead of `msbuild` command [build.ps1:4]()

Sources: [build.ps1:1-5](), [build.ps1:18-101]()

## Build Process Flow

The build process varies slightly depending on the target framework:

### .NET Framework Build

For .NET Framework builds, the process is straightforward, handled by the `Build-NetFramework` function [build.ps1:18]():

1. Build the solution with MSBuild or dotnet CLI [build.ps1:24-29](). The `msbuild` command is preferred, but `dotnet build` can be used with the `-NoMsbuild` switch.
2. Organize output files, moving most DLLs to a `bin` subdirectory while keeping executable files like `dnSpy-x86.exe`, `dnSpy.exe`, and `dnSpy.Console.exe` in the root output directory [build.ps1:32-40]().

### .NET Core/10 Builds

For modern .NET builds (targeting `net10.0-windows`), additional steps are required.

First, the `AppHostPatcher` utility is built for the `netframework` target [build.ps1:108-116](). This utility is crucial for patching the generated app host executables.

Then, depending on whether it's a framework-dependent deployment (`Build-Net`) or a self-contained deployment (`Build-SelfContainedNet`):

#### Framework-Dependent Deployment (`Build-Net`)
1. The solution is built for the `net10.0-windows` target framework using `msbuild` or `dotnet build` [build.ps1:43-55]().
2. Output files are reorganized, similar to the .NET Framework build, with executables moved to the root and other files into a `bin` subdirectory [build.ps1:59-63]().
3. The `AppHostPatcher.exe` utility is invoked to patch the `dnSpy.exe`, `dnSpy-x86.exe`, and `dnSpy.Console.exe` app hosts. This step modifies the app hosts to correctly locate their managed DLLs within the `bin` subdirectory [build.ps1:64-66]().

#### Self-Contained Deployment (`Build-SelfContainedNet`)
1. The solution is published as a self-contained application for a specific runtime identifier (e.g., `win-x86` or `win-x64`) using `msbuild -t:Publish` or `dotnet publish --self-contained` [build.ps1:70-86]().
2. Output files are reorganized. The `publish` directory is temporarily renamed, a new `publish` directory is created, and the contents are moved back, creating a `bin` subdirectory for most files while keeping the main executables in the root of the `publish` directory [build.ps1:91-96]().
3. The `AppHostPatcher.exe` utility patches the `dnSpy.exe` and `dnSpy.Console.exe` app hosts within the self-contained `publish` directory [build.ps1:97-99]().

Sources: [build.ps1:18-41](), [build.ps1:43-72](), [build.ps1:78-101]()

## Custom MSBuild Tasks

dnSpy uses several custom MSBuild tasks to handle specialized requirements. These tasks are imported via `.props` files, such as `DnSpyCommon.props` [DnSpyCommon.props:66]().

```mermaid
graph TD
    Build["MSBuild Process"] --> ProjectFile["Project File (.csproj/.vbproj)"]
    ProjectFile --> ImportDnSpyCommonProps["Import DnSpyCommon.props"]
    ImportDnSpyCommonProps --> ConditionalImportConvertToNetstandardReferences["Conditional Import: Build\\ConvertToNetstandardReferences\\ConvertToNetstandardReferences.tasks\n(if IsDotNet == true)"]
    
    ConditionalImportConvertToNetstandardReferences --> ConvertToNetstandardReferencesTask["ConvertToNetstandardReferences Task\n(Updates reference assemblies for .NET targets)"]
    
    subgraph "Implicit MSBuild Tasks"
        ResolveAssemblyReferences["ResolveAssemblyReferences"]
        CoreCompile["CoreCompile"]
    end

    ResolveAssemblyReferences --> MakeEverythingPublicTask["MakeEverythingPublic Task\n(Patches InternalsVisibleTo for referenced assemblies)"]
    
    MakeEverythingPublicTask --> UpdateReferencePath["Update ReferencePath\nwith Modified Assemblies"]
    ConvertToNetstandardReferencesTask --> UpdateReferencePath
    
    UpdateReferencePath --> CompileBuild["Continue Build Process"]
```

### MakeEverythingPublic

This MSBuild task modifies referenced assemblies to make internal members accessible to dnSpy. It works by patching the `InternalsVisibleToAttribute` in assemblies, enabling dnSpy to access internal APIs that would otherwise be inaccessible.

The task:
1. Intercepts assembly references after they're resolved.
2. Patches specified assemblies using `IVTPatcher`.
3. Updates reference paths to use the patched assemblies.

Sources: [Build/MakeEverythingPublic/MakeEverythingPublic.tasks:1-22](), [Build/MakeEverythingPublic/IVTPatcher.cs:19-194]()

### ConvertToNetstandardReferences

This task is conditionally imported when building for modern .NET (`IsDotNet == true`) [DnSpyCommon.props:66](). It helps with compatibility by converting assembly references to their netstandard equivalents when needed.

Sources: [Build/ConvertToNetstandardReferences/ConvertToNetstandardReferences.tasks:1-23](), [DnSpyCommon.props:66]()

## Assembly Patching Mechanism

The `IVTPatcher` class is central to dnSpy's ability to access internal APIs. It works by:

1. Searching for `InternalsVisibleToAttribute` in an assembly [Build/MakeEverythingPublic/IVTPatcher.cs:36]().
2. Modifying the attribute's parameters to include dnSpy [Build/MakeEverythingPublic/IVTPatcher.cs:100-104]().
3. Writing the changes back to the assembly in memory [Build/MakeEverythingPublic/IVTPatcher.cs:180-194]().

This approach allows dnSpy to access internal members without recompiling the original assemblies, which is crucial for debugging and decompilation functionality.

Sources: [Build/MakeEverythingPublic/IVTPatcher.cs:19-30](), [Build/MakeEverythingPublic/IVTPatcher.cs:36-194]()

## AppHostPatcher Utility

The `AppHostPatcher` is a standalone utility located in `Build/AppHostPatcher/` that is built as part of the main build process [build.ps1:108-116](). Its purpose is to modify .NET app host executables.

```mermaid
graph TD
    AppHostPatcherExe["AppHostPatcher.exe"] --> InputExe["Input AppHost Executable\n(e.g., dnSpy.exe)"]
    InputExe --> ReadExeData["Read Executable Data\n(AppHostUtils.ReadBytes)"]
    ReadExeData --> FindSignature["Find AppHost Signature\n(AppHostUtils.AppHostExeSignature)"]
    FindSignature --> LocateRelPathOffset["Locate Relative Path Offset\n(AppHostInfoData.KnownAppHostInfos)"]
    LocateRelPathOffset --> WriteNewRelPath["Write New Relative Path\n(e.g., 'bin')"]
    WriteNewRelPath --> OutputExe["Modified AppHost Executable"]
```

The `AppHostPatcher` is invoked by the `build.ps1` script for both framework-dependent and self-contained .NET builds [build.ps1:64-66](), [build.ps1:97-99](). It takes the path to an app host executable and a relative path as arguments. It modifies the app host to look for its managed DLLs in the specified relative path (e.g., `bin`). This is necessary because the build script moves the managed DLLs into a subdirectory to keep the root output cleaner.

The `AppHostInfoGenerator` project [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs]() is responsible for generating `AppHostInfoData.g.cs` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs](). This generated file contains a static array `KnownAppHostInfos` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:26]() which stores metadata about various .NET app host versions, including offsets for the embedded relative path and hash data. This information is used by `AppHostPatcher` to correctly locate and modify the embedded paths within the app host executables. The `AppHostInfoData` class also defines methods for deserializing this information [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:28-84]().

Sources: [build.ps1:64-66](), [build.ps1:97-99](), [Build/AppHostPatcher/Program.cs:1-100](), [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs:1-135](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:26](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs:24-223565]()

## DnSpyCommon.props Central Property Sheet

`DnSpyCommon.props` is a central MSBuild property sheet that defines common properties and imports shared build logic across all dnSpy projects [DnSpyCommon.props:1]().

Key properties defined in `DnSpyCommon.props` include:
- `TargetFrameworks`: Specifies the target frameworks for multi-targeting (`net48;net10.0-windows`) [DnSpyCommon.props:9]().
- Conditional properties like `IsDotNetFramework` and `IsDotNet` based on the current `TargetFramework` [DnSpyCommon.props:10-14]().
- Language version (`LangVersion`) [DnSpyCommon.props:17-18]().
- Runtime identifiers (`DnSpyRuntimeIdentifiers`) for self-contained deployments [DnSpyCommon.props:24]().
- Assembly versioning information (`DnSpyAssemblyVersion`, `DnSpyAssemblyInformationalVersion`, `DnSpyAssemblyCopyright`) [DnSpyCommon.props:35-40]().
- Common `NoWarn` codes to suppress specific warnings [DnSpyCommon.props:44-45]().
- Versions for various NuGet packages and third-party libraries (e.g., `DiaSymReaderVersion`, `DnlibVersion`, `RoslynVersion`) [DnSpyCommon.props:47-63]().

It also conditionally imports `ConvertToNetstandardReferences.tasks` when building for modern .NET [DnSpyCommon.props:66](). This central file ensures consistency in build settings and dependencies across the entire solution.

Sources: [DnSpyCommon.props:1-68]()

## GitHub CI/CD Pipeline

dnSpy uses GitHub Actions for continuous integration and delivery, defined in `.github/workflows/build.yml`.

```mermaid
flowchart TD
    Trigger["Trigger Event:\n- Push to master\n- Pull request\n- Release\n- Manual dispatch"] --> Checkout["Checkout Repository\n(actions/checkout@v6.0.2)\nwith submodules: true"]
    
    Checkout --> SetupDotNet["Setup .NET SDK\n(actions/setup-dotnet@v5.2.0)\nversion: 10.0.x"]
    SetupDotNet --> SetupMSBuild["Setup MSBuild\n(microsoft/setup-msbuild@v3.0.0)"]
    
    SetupMSBuild --> BuildMatrix["Build Matrix Strategy:\nplatform: netframework, net, net-x86, net-x64"]
    
    BuildMatrix --> BuildStep["Build dnSpy (${{matrix.platform}})\nRun: .\\build.ps1 ${{matrix.platform}}"]
    BuildStep --> CreateOutputDir["Create Output Directory\nC:\\builtfiles\\dnSpy-${{matrix.platform}}"]
    CreateOutputDir --> CopyReleaseFiles["Copy Release Files\nfrom dnSpy\\dnSpy\\bin\\Release\\${{matrix.build-dir}}"]
    
    CopyReleaseFiles --> UploadArtifacts["Upload Artifacts\n(actions/upload-artifact@v7.0.1)\nname: dnSpy-${{matrix.package-name}}"]
```

The workflow:

1. Is triggered by pushes to master, pull requests, releases, or manual dispatch [build.ps1:2-13]().
2. Uses `actions/checkout@v6.0.2` to clone the repository, including submodules [build.ps1:39-42]().
3. Sets up the .NET 10.0 SDK using `actions/setup-dotnet@v5.2.0` [build.ps1:44-47]() and MSBuild using `microsoft/setup-msbuild@v3.0.0` [build.ps1:49]().
4. Employs a build matrix to compile all target frameworks in parallel, defining `platform`, `package-name`, and `build-dir` for each [build.ps1:22-36]().
5. Runs the `build.ps1` script with appropriate parameters for each target platform [build.ps1:50-51]().
6. Organizes the output by creating a dedicated directory for each platform [build.ps1:53-55]() and copying the built files into it [build.ps1:57-58]().
7. Uploads the built artifacts using `actions/upload-artifact@v7.0.1` [build.ps1:60-64]().

The build matrix maps each platform to its corresponding package name and build directory:

| Platform | Package Name | Build Directory |
|----------|--------------|----------------|
| netframework | netframework | net48 |
| net | net | net10.0-windows |
| net-x86 | net-win32 | net10.0-windows\win-x86\publish |
| net-x64 | net-win64 | net10.0-windows\win-x64\publish |

Sources: [.github/workflows/build.yml:1-64]()

## Building from Source

To build dnSpy from source:

1. Clone the repository with submodules:
   ```
   git clone --recursive https://github.com/dnSpyEx/dnSpy.git
   cd dnSpy
   ```
   The `.gitmodules` file lists all submodules, such as `Extensions/ILSpy.Decompiler/NRefactory` and `Libraries/ICSharpCode.TreeView` [Extensions/ILSpy.Decompiler/NRefactory:1-3](), [Libraries/ICSharpCode.TreeView:4-6]().

2. Run the build script:
   ```powershell
   ./build.ps1
   ```
   
   Or build a specific target:
   ```powershell
   ./build.ps1 netframework
   ./build.ps1 net
   ./build.ps1 net-x86
   ./build.ps1 net-x64
   ```

3. Find the output in `dnSpy\dnSpy\bin\Release\[target]`

The `NoMsbuild` parameter is useful in environments where MSBuild isn't available:
```powershell
./build.ps1 -NoMsbuild
```

Sources: [build.ps1:3](), [build.ps1:4](), [.gitmodules:1-24]()

## Output Cleanup

The build process automatically removes unnecessary files from the output through targets defined in `Directory.Build.targets`. This cleanup removes:

- Unused localization resources
- SQLite-related files
- Unnecessary native files

Sources: [Directory.Build.targets:1-44]()

## Clean Build

For a clean build, you can use:
- The `clean-all.cmd` script on Windows, which cleans all git submodules
- Direct `git clean -xdf` command

Sources: [clean-all.cmd:1-16]()

## Development vs. Release Builds

The `DevBuildWarning` class detects when dnSpy is compiled as a development build and displays a warning. It checks:
- If the output directory is named "Debug" or "Release"
- If .git and .vs directories exist in the expected locations

This helps users identify unofficial development builds that might be missing features.

Sources: [dnSpy/dnSpy/MainApp/DevBuildWarning.cs:27-45]()

---

