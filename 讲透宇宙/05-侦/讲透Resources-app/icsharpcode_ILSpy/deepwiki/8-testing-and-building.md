<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 8 Testing and Building · fetched 2026-11-16 -->

# Testing and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs](ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/RoslynToolset.cs](ICSharpCode.Decompiler.Tests/Helpers/RoslynToolset.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs](ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs](ICSharpCode.Decompiler.Tests/Helpers/Tester.cs)
- [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj](ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj)
- [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs](ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs)
- [ICSharpCode.Decompiler.Tests/TestTraceListener.cs](ICSharpCode.Decompiler.Tests/TestTraceListener.cs)
- [ICSharpCode.Decompiler.Tests/UglyTestRunner.cs](ICSharpCode.Decompiler.Tests/UglyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs)

</details>



This page documents the testing framework and build processes used in the ILSpy repository. These systems ensure decompilation accuracy across various .NET versions and provide consistent build outputs for multiple platforms, including Windows, Linux, and macOS.

## Build System Overview

ILSpy uses MSBuild with the .NET SDK for building, supporting both Windows-specific components (WPF UI) and cross-platform libraries (Decompiler engine, ILSpyX). The build system utilizes **Central Package Management** via `Directory.Packages.props` to manage dependencies across the solution [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:131-137](), and is pinned to specific SDK versions via `global.json` [global.json:1-6]().

### Build Workflow Diagram

This diagram maps the high-level build stages to the specific scripts and workflows defined in the codebase.

```mermaid
flowchart TD
    subgraph "CI Entry Points"
        GHA_ILSpy[".github/workflows/build-ilspy.yml"]
        GHA_XPlat[".github/workflows/build-frontends.yml"]
        GHA_CodeQL[".github/workflows/codeql-analysis.yml"]
    end

    subgraph "Build Execution"
        Restore["dotnet restore ILSpy.sln"]
        Build["dotnet build ILSpy.sln"]
        Format["dotnet-format whitespace --verify-no-changes"]
    end

    subgraph "Deployment & Packaging"
        PublishScript["publish.ps1"]
        PackNuget["dotnet pack"]
        Installer["ILSpy.Installer.sln\n(WixSharp)"]
        VSExt["ILSpy.VSExtensions.slnx\n(VSIX)"]
    end

    GHA_ILSpy --> Restore
    GHA_XPlat --> Restore
    GHA_CodeQL --> Restore
    Restore --> Build
    Build --> Format
    Format --> PublishScript
    Format --> PackNuget
    PublishScript --> Installer
    PublishScript --> VSExt
```

Sources: [.github/workflows/build-ilspy.yml:84-184](), [.github/workflows/build-frontends.yml:37-45](), [.github/workflows/codeql-analysis.yml:45-47](), [README.md:42-76]().

For details, see [Build System](#8.2).

## Testing Framework

The testing framework validates the decompiler engine (`ICSharpCode.Decompiler`) by comparing decompiled output against "golden" files or by executing decompiled code to ensure semantic parity. The test suite targets `net11.0` and utilizes the `Microsoft.Testing.Platform` [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:5-16]().

### Core Testing Components

The framework relies on the `Tester` utility class [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96](), which manages a multi-toolset environment including various Roslyn versions and IL assemblers/disassemblers [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:52-94]().

| Component | Code Entity | Purpose |
|:---|:---|:---|
| **Pretty Runner** | `PrettyTestRunner` | Golden-file comparison for readable C# [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32](). |
| **Correctness Runner** | `CorrectnessTestRunner` | Compile-Decompile-Execute cycle to verify logic [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:32](). |
| **IL Pretty Runner** | `ILPrettyTestRunner` | Tests specifically for IL-to-C# patterns using `.il` source [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs:32](). |
| **VB Pretty Runner** | `VBPrettyTestRunner` | Golden-file comparison for Visual Basic decompilation [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs:32](). |
| **Ugly Runner** | `UglyTestRunner` | Tests decompilation with specific feature toggles disabled [ICSharpCode.Decompiler.Tests/UglyTestRunner.cs:32](). |
| **Compiler Manager** | `RoslynToolset` | Downloads and manages specific `Microsoft.Net.Compilers` versions [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:144-163](). |

### Testing Pipeline Diagram

This diagram bridges the natural language "Test Process" to the specific classes and directories used in the code.

```mermaid
flowchart LR
    subgraph "Input Space"
        TC["TestCases/"]
        CS_Src["*.cs"]
        IL_Src["*.il"]
        VB_Src["*.vb"]
    end

    subgraph "Execution Space"
        direction TB
        T_Util["Tester.cs\n(CompilerOptions)"]
        R_Tool["RoslynToolset.cs\n(Compiler Fetching)"]
        V_Util["Tester.VB.cs\n(CompileVB)"]
    end

    subgraph "Verification Space"
        PTR["PrettyTestRunner.cs\n(DiffLib Comparison)"]
        CTR["CorrectnessTestRunner.cs\n(CliWrap Execution)"]
        ILP["ILPrettyTestRunner.cs\n(IL Pattern Verification)"]
    end

    TC --> CS_Src
    TC --> IL_Src
    TC --> VB_Src
    CS_Src --> T_Util
    IL_Src --> T_Util
    VB_Src --> V_Util
    R_Tool --> T_Util
    T_Util --> PTR
    T_Util --> CTR
    T_Util --> ILP
```

Sources: [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:53-79](), [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:90-130](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs:34-40]().

For details, see [Testing Framework](#8.1).

## Build Configurations and Targets

The project targets `.net10.0` for the primary application and `.net11.0` for tests [README.md:50-51](). It supports multiple `RuntimeIdentifiers` including `win-x64`, `win-arm64`, `linux-x64`, and `osx-arm64` [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:11]().

### Deployment Artifacts
The build process generates several types of artifacts:
- **Binaries**: Framework-dependent and self-contained zips [.github/workflows/build-ilspy.yml:143-159]().
- **NuGet Packages**: `ICSharpCode.Decompiler`, `ICSharpCode.BamlDecompiler`, and `ICSharpCode.ILSpyX` [.github/workflows/build-ilspy.yml:166-174]().
- **Installers**: Wix-based MSI installers for Windows [.github/workflows/build-ilspy.yml:175-181]().
- **VSIX**: Extensions for Visual Studio 2022/2026 [.github/workflows/build-ilspy.yml:182-184]().

For details, see [Build System](#8.2).

Sources:
- Project Configuration: [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:1-41]()
- Build Workflows: [.github/workflows/build-ilspy.yml:1-190](), [.github/workflows/build-frontends.yml:1-45]()
- Testing Logic: [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-52](), [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:32-50](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-170]()
- Contribution Rules: [README.md:77-83]()

---

