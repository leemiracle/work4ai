<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/linux/Dockerfile](.ci/linux/Dockerfile)
- [.ci/linux_arm64/Dockerfile](.ci/linux_arm64/Dockerfile)
- [.ci/windows/Dockerfile](.ci/windows/Dockerfile)
- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/reko.yml](.github/workflows/reko.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindDotnet.cmake](cmake/FindDotnet.cmake)
- [cmake/FindSevenZip.cmake](cmake/FindSevenZip.cmake)
- [cmake/FindWix.cmake](cmake/FindWix.cmake)
- [cmake/msbuild2cmake.cmake](cmake/msbuild2cmake.cmake)
- [src/BuildTargets/BuildTargets.csproj](src/BuildTargets/BuildTargets.csproj)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Core/Core.csproj](src/Core/Core.csproj)
- [src/Core/Properties/AssemblyInfo.cs](src/Core/Properties/AssemblyInfo.cs)
- [src/Decompiler/Decompiler.csproj](src/Decompiler/Decompiler.csproj)
- [src/Decompiler/Scanning/Trie.cs](src/Decompiler/Scanning/Trie.cs)
- [src/Drivers/CmdLine/App.config](src/Drivers/CmdLine/App.config)
- [src/Drivers/CmdLine/CmdLine.csproj](src/Drivers/CmdLine/CmdLine.csproj)
- [src/Drivers/Common.items](src/Drivers/Common.items)
- [src/Drivers/CommonBuildProperties.items](src/Drivers/CommonBuildProperties.items)
- [src/Drivers/WebSite/website.csproj](src/Drivers/WebSite/website.csproj)
- [src/Drivers/WindowsDecompiler/App.config](src/Drivers/WindowsDecompiler/App.config)
- [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj](src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj)
- [src/Drivers/reko.config](src/Drivers/reko.config)
- [src/Environments/Windows/Arch/AlphaCallingConvention.cs](src/Environments/Windows/Arch/AlphaCallingConvention.cs)
- [src/Environments/Windows/Arch/M68kCallingConvention.cs](src/Environments/Windows/Arch/M68kCallingConvention.cs)
- [src/Environments/Windows/Arch/MipsCallingConvention.cs](src/Environments/Windows/Arch/MipsCallingConvention.cs)
- [src/Environments/Windows/Arch/PowerPcCallingConvention.cs](src/Environments/Windows/Arch/PowerPcCallingConvention.cs)
- [src/Installers/NuGetPackage/.gitignore](src/Installers/NuGetPackage/.gitignore)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/NuGetPackage.template](src/Installers/NuGetPackage/NuGetPackage.template)
- [src/Installers/NuGetPackage/README.md](src/Installers/NuGetPackage/README.md)
- [src/Installers/NuGetPackage/WixInstallerProduct.template](src/Installers/NuGetPackage/WixInstallerProduct.template)
- [src/Installers/NuGetPackage/pack_nuget.bat](src/Installers/NuGetPackage/pack_nuget.bat)
- [src/Installers/NuGetPackage/reko-64x64.png](src/Installers/NuGetPackage/reko-64x64.png)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Installers/NuGetPackage/update_packagers.py](src/Installers/NuGetPackage/update_packagers.py)
- [src/Installers/Runtime/Runtime.csproj](src/Installers/Runtime/Runtime.csproj)
- [src/Installers/WixInstaller/Components.wxi.template](src/Installers/WixInstaller/Components.wxi.template)
- [src/Installers/WixInstaller/Product.wxs](src/Installers/WixInstaller/Product.wxs)
- [src/Installers/WixInstaller/Properties.wxi](src/Installers/WixInstaller/Properties.wxi)
- [src/Installers/WixInstaller/WixInstaller.wixproj](src/Installers/WixInstaller/WixInstaller.wixproj)
- [src/Native/ArmNative/ArmArchitecture.cpp](src/Native/ArmNative/ArmArchitecture.cpp)
- [src/Native/ArmNative/ArmNative.cpp](src/Native/ArmNative/ArmNative.cpp)
- [src/Native/ArmNative/CMakeLists.txt](src/Native/ArmNative/CMakeLists.txt)
- [src/Native/CMakeLists.txt](src/Native/CMakeLists.txt)
- [src/Native/NativeProxy.csproj](src/Native/NativeProxy.csproj)
- [src/Native/common/CMakeLists.txt](src/Native/common/CMakeLists.txt)
- [src/Native/common/compat.c](src/Native/common/compat.c)
- [src/Native/common/compat.h](src/Native/common/compat.h)
- [src/Native/config.h.in](src/Native/config.h.in)
- [src/Native/reko.cmake](src/Native/reko.cmake)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/WindowsForms.csproj](src/UserInterfaces/WindowsForms/WindowsForms.csproj)
- [src/reko.cmake](src/reko.cmake)
- [src/tests/Typing/ExaUsrGlobals_Structure_SecondField.exp](src/tests/Typing/ExaUsrGlobals_Structure_SecondField.exp)
- [src/tools/makesigs/Properties/AssemblyInfo.cs](src/tools/makesigs/Properties/AssemblyInfo.cs)
- [src/tools/regressionTests/Program.cs](src/tools/regressionTests/Program.cs)
- [src/tools/regressionTests/regressionTests.csproj](src/tools/regressionTests/regressionTests.csproj)
- [src/tools/specGen/Program.cs](src/tools/specGen/Program.cs)
- [src/tools/specGen/ScriptGenerator.cs](src/tools/specGen/ScriptGenerator.cs)
- [src/tools/specGen/WixSpecGen.cs](src/tools/specGen/WixSpecGen.cs)
- [src/tools/xslt/Properties/AssemblyInfo.cs](src/tools/xslt/Properties/AssemblyInfo.cs)
- [subjects/regressionTests.bat](subjects/regressionTests.bat)

</details>



This page documents the Reko decompiler's build system architecture, which combines MSBuild/dotnet CLI with CMake to create a cross-platform build process. The system handles building managed C# code, native code components, packaging, testing, and deployment across Windows, Linux, and macOS platforms.

## Overview

Reko uses a hybrid build approach that leverages both MSBuild and CMake to manage the complexity of cross-platform managed code and high-performance native disassemblers.

### Build Architecture and Tooling

```mermaid
flowchart TB
    subgraph "Build Tools"
        MSBuild["MSBuild/.NET SDK 8.0"]
        CMake["CMake"]
        WiX["WiX Toolset (Windows)"]
        NuGet["NuGet"]
    end
    
    subgraph "Build Targets"
        CSharp["C# Projects (.csproj)"]
        Native["Native Code (C/C++)"]
        Packaging["Packaging (NuGet/MSI)"]
        Testing["Testing (NUnit)"]
    end
    
    MSBuild --> CSharp
    MSBuild --> Packaging
    MSBuild --> Testing
    
    CMake --> Native
    CMake -.-> CSharp
    
    WiX --> Packaging
    NuGet --> Packaging
    
    subgraph "Special Components"
        BuildTargets["BuildTargets.csproj"]
        CommonItems["Common.items"]
        UpdateGitHash["UpdateGitHash.tasks"]
    end
    
    BuildTargets --> MSBuild
    BuildTargets --> CMake
    CommonItems --> MSBuild
    UpdateGitHash --> CSharp
```

Sources: [src/BuildTargets/BuildTargets.csproj:1-104](), [src/Drivers/Common.items:1-14](), [src/CMakeLists.txt:1-19](), [src/Core/Core.csproj:3-4]()

## Core Build Components

### Solution Structure

The Reko solution contains numerous projects organized by function. Managed projects target `net8.0` [src/Core/Core.csproj:11-11](), while specialized Windows drivers target `net8.0-windows` to support Windows Forms [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:6-6]().

```mermaid
graph TD
    Solution["Reko-decompiler.sln"]
    
    subgraph "Core Libraries"
        Core["Reko.Core.dll"]
        Decompiler["Reko.Decompiler.dll"]
        Gui["Reko.Gui.dll"]
    end
    
    subgraph "Architectures"
        Arch["Arch/X86, Arch/Arm, Arch/Mips, etc."]
    end
    
    subgraph "Environments"
        Env["Environments/Windows, Environments/SysV, etc."]
    end
    
    subgraph "Drivers (Frontends)"
        WindowsUI["WindowsDecompiler.exe"]
        CmdLine["reko.exe (CLI)"]
        Web["Reko.WebSite.dll"]
    end
    
    subgraph "Native"
        NativeProxy["NativeProxy.csproj"]
        ArmNative["ArmNative C++"]
    end
    
    Solution --> Core
    Solution --> Decompiler
    Solution --> Arch
    Solution --> Env
    Solution --> WindowsUI
    Solution --> CmdLine
    Solution --> Web
    Solution --> NativeProxy
    
    Core --> Decompiler
    Decompiler --> Arch
    Decompiler --> Env
    
    WindowsUI --> Gui
    WindowsUI --> WindowsForms["Reko.UserInterfaces.WindowsForms.dll"]
```

Sources: [src/Core/Core.csproj:8-11](), [src/Decompiler/Decompiler.csproj:9-11](), [src/Drivers/CmdLine/CmdLine.csproj:10-14](), [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:10-13](), [src/Drivers/Common.items:20-78]()

### Common Items and Shared Properties

Reko uses shared MSBuild files to maintain consistency across its 100+ projects:
*   **`Common.items`**: Defines the `ProjectReference` list for all architectures (e.g., Alpha, Arm, X86) and environments (e.g., AmigaOS, Msdos, Windows) [src/Drivers/Common.items:20-106]().
*   **`CommonBuildProperties.items`**: Imported by core projects to set global compiler settings [src/Core/Core.csproj:3-3]().
*   **`UpdateGitHash.tasks`**: A custom MSBuild task used by `Reko.Core` to inject the current git commit hash into the assembly metadata via `AssemblyData.Extra.cs` [src/Core/Core.csproj:43-49]().

### Metadata Management

During the build of the `UnitTests` project, a custom target `CopyAllTheFiles` ensures that architecture definitions, decompiler metadata, and external components are copied to the output directory [src/UnitTests/UnitTests.csproj:43-48]().

## BuildTargets Orchestration

The `BuildTargets.csproj` project is the primary entry point for CI/CD and automated workflows. It bypasses MSBuild's limitations regarding generated files and intra-project build orders by providing explicit targets [src/CMakeLists.txt:3-17]().

| Target | Description |
| :--- | :--- |
| `build_solution` | Compiles the managed solution and native components. |
| `run_unit_tests` | Executes NUnit tests using the `Microsoft.NET.Test.Sdk` [src/UnitTests/UnitTests.csproj:30-33](). |
| `run_regressions` | Runs the `regressionTests.exe` tool against the `subjects/` directory. |
| `create_runtime_nupkg` | Packages the decompiler for NuGet consumption. |
| `create_msi_wix` | Generates the Windows Installer using WiX [src/Installers/WixInstaller/WixInstaller.wixproj:1-10](). |
| `create_release` | Bundles the binaries into platform-specific ZIP archives. |

Sources: [.github/workflows/reko.yml:51-70](), [.cirrus.yml:12-20]()

## Native Code and CMake Integration

Reko uses CMake to manage native C++ components, particularly for performance-critical disassembly engines like Capstone integration or custom ARM rewriters.

### MSBuild to CMake Bridge

The `csproj_output_path` function in `src/CMakeLists.txt` is used to synchronize output directories between the .NET `bin/` structure and CMake's build artifacts [src/CMakeLists.txt:56-103]().

```mermaid
flowchart TD
    subgraph "Managed Space"
        NP["NativeProxy.csproj"]
        HdrGen["hdrgen tool"]
    end
    
    subgraph "Native Space (CMake)"
        CM["src/Native/CMakeLists.txt"]
        ArmN["ArmNative/CMakeLists.txt"]
        CommonN["common/CMakeLists.txt"]
    end
    
    NP -- "Executes" --> HdrGen
    HdrGen -- "Produces" --> CHeaders["C++ Interop Headers"]
    
    NP -- "Triggers" --> CM
    CM --> ArmN
    CM --> CommonN
    
    ArmN -- "Compiles" --> ArmDll["ArmNative.dll / .so"]
    CommonN -- "Compiles" --> CommonLib["common.lib"]
```

Sources: [src/Native/NativeProxy.csproj:1-31](), [src/Native/CMakeLists.txt:1-20](), [src/Native/ArmNative/CMakeLists.txt:1-5]()

## CI/CD Pipelines

Reko employs two primary CI providers to ensure cross-platform compatibility:

### GitHub Actions (`reko.yml`)
Targets Windows, Ubuntu, and Intel-based macOS. It executes the full pipeline from `build_solution` to `create_release` [.github/workflows/reko.yml:13-28]().
*   **Windows**: Uses `Release` configuration and builds the `.msi` installer [.github/workflows/reko.yml:28-28]().
*   **Unix**: Uses `UnixRelease` configuration [.github/workflows/reko.yml:21-26]().

### Cirrus CI (`.cirrus.yml`)
Provides coverage for ARM64 architectures:
*   **Linux ARM64**: Uses a custom Dockerfile [.cirrus.yml:9-9]().
*   **macOS ARM64 (Apple Silicon)**: Installs dependencies via Homebrew (capstone, pkg-config, cmake) [.cirrus.yml:54-54]().

Sources: [.github/workflows/reko.yml:1-82](), [.cirrus.yml:1-112]()

## Packaging and Installers

### NuGet Packaging
The system generates a runtime NuGet package based on `NuGetPackage.nuspec` and a file mapping defined in `reko-files.xml` [src/Installers/NuGetPackage/reko-files.xml:2-16](). This mapping translates MSBuild variables like `$SolutionDir$` and `$TargetDir$` into the final package structure.

### Windows Installer (WiX)
The `WixInstaller.wixproj` uses the WiX Toolset to create a Windows MSI. It consumes components defined in `Product.wxs` and `Components.wxi.template`.
*   **Platform Support**: Built for x86, x64, and ARM64 platforms [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:15-15]().
*   **Dependencies**: Bundles architecture-specific design-time assemblies like `Reko.Arch.X86.Design.dll` [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:32-32]().

Sources: [src/Installers/NuGetPackage/reko-files.xml:1-20](), [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:29-35](), [.github/workflows/reko.yml:63-65]()

---

