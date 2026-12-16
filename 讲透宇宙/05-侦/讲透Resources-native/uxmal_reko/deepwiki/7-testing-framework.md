<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 7 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/linux/Dockerfile](.ci/linux/Dockerfile)
- [.ci/linux_arm64/Dockerfile](.ci/linux_arm64/Dockerfile)
- [.ci/windows/Dockerfile](.ci/windows/Dockerfile)
- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/reko.yml](.github/workflows/reko.yml)
- [cmake/FindSevenZip.cmake](cmake/FindSevenZip.cmake)
- [src/Core/Core.csproj](src/Core/Core.csproj)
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
- [src/Gui/Forms/SymbolSourceInteractor.cs](src/Gui/Forms/SymbolSourceInteractor.cs)
- [src/ImageLoaders/OdbgScript/OdbgScript.csproj](src/ImageLoaders/OdbgScript/OdbgScript.csproj)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Installers/Runtime/Runtime.csproj](src/Installers/Runtime/Runtime.csproj)
- [src/UnitTests/Arch/ArchTestBase.cs](src/UnitTests/Arch/ArchTestBase.cs)
- [src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs](src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.Designer.cs](src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.cs](src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.cs)
- [src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.resx](src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.resx)
- [src/UserInterfaces/WindowsForms/LabelWrapper.cs](src/UserInterfaces/WindowsForms/LabelWrapper.cs)
- [src/UserInterfaces/WindowsForms/ListViewWrapper.cs](src/UserInterfaces/WindowsForms/ListViewWrapper.cs)
- [src/UserInterfaces/WindowsForms/ListboxWrapper.cs](src/UserInterfaces/WindowsForms/ListboxWrapper.cs)
- [src/WindowsItp/ItpForm.Designer.cs](src/WindowsItp/ItpForm.Designer.cs)
- [src/WindowsItp/ItpForm.cs](src/WindowsItp/ItpForm.cs)
- [src/WindowsItp/RewriterPerformanceDialog.Designer.cs](src/WindowsItp/RewriterPerformanceDialog.Designer.cs)
- [src/WindowsItp/RewriterPerformanceDialog.cs](src/WindowsItp/RewriterPerformanceDialog.cs)
- [src/WindowsItp/RewriterPerformanceDialog.resx](src/WindowsItp/RewriterPerformanceDialog.resx)
- [src/WindowsItp/WindowsItp.csproj](src/WindowsItp/WindowsItp.csproj)
- [src/tests/Analysis/CceAsciiHex.exp](src/tests/Analysis/CceAsciiHex.exp)
- [src/tests/Analysis/CceCmpMock.exp](src/tests/Analysis/CceCmpMock.exp)
- [src/tests/Analysis/CceFrame32.exp](src/tests/Analysis/CceFrame32.exp)
- [src/tests/Analysis/CceWhileLoop.exp](src/tests/Analysis/CceWhileLoop.exp)
- [src/tests/Analysis/Coa3Converge.exp](src/tests/Analysis/Coa3Converge.exp)
- [src/tests/Analysis/CoaAsciiHex.exp](src/tests/Analysis/CoaAsciiHex.exp)
- [src/tests/Analysis/CoaConditionals.exp](src/tests/Analysis/CoaConditionals.exp)
- [src/tests/Analysis/CoaDataConstraint.exp](src/tests/Analysis/CoaDataConstraint.exp)
- [src/tests/Analysis/CoaMemoryTest.exp](src/tests/Analysis/CoaMemoryTest.exp)
- [src/tests/Analysis/CoaReg00002.exp](src/tests/Analysis/CoaReg00002.exp)
- [src/tests/Analysis/CoaSideEffectCalls.exp](src/tests/Analysis/CoaSideEffectCalls.exp)
- [src/tests/Analysis/CoaSmallLoop.exp](src/tests/Analysis/CoaSmallLoop.exp)
- [src/tests/Analysis/CoaWhileGoto.exp](src/tests/Analysis/CoaWhileGoto.exp)
- [src/tests/Analysis/CrwAsciiHex.exp](src/tests/Analysis/CrwAsciiHex.exp)
- [src/tests/Analysis/CrwLeakyLiveness.exp](src/tests/Analysis/CrwLeakyLiveness.exp)
- [src/tests/Analysis/CrwMutual.exp](src/tests/Analysis/CrwMutual.exp)
- [src/tests/Analysis/CrwParameters.exp](src/tests/Analysis/CrwParameters.exp)
- [src/tests/Analysis/Dead3Converge.exp](src/tests/Analysis/Dead3Converge.exp)
- [src/tests/Analysis/DeadCmpMock.exp](src/tests/Analysis/DeadCmpMock.exp)
- [src/tests/Analysis/DeadPushPop.exp](src/tests/Analysis/DeadPushPop.exp)
- [src/tests/Analysis/DfaAsciiHex.exp](src/tests/Analysis/DfaAsciiHex.exp)
- [src/tests/Analysis/DfaMutualTest.exp](src/tests/Analysis/DfaMutualTest.exp)
- [src/tests/Analysis/DfaReg00001.exp](src/tests/Analysis/DfaReg00001.exp)
- [src/tests/Analysis/DfaReg00009.exp](src/tests/Analysis/DfaReg00009.exp)
- [src/tests/Analysis/DfaReg00282.exp](src/tests/Analysis/DfaReg00282.exp)
- [src/tests/Analysis/SltManyIncrements.exp](src/tests/Analysis/SltManyIncrements.exp)
- [src/tests/Analysis/SltWhileGoto.exp](src/tests/Analysis/SltWhileGoto.exp)
- [src/tests/Fragments/regressions/r00013.asm](src/tests/Fragments/regressions/r00013.asm)
- [src/tests/Fragments/regressions/r00282.asm](src/tests/Fragments/regressions/r00282.asm)
- [src/tests/Structure/CccAsciiHex.exp](src/tests/Structure/CccAsciiHex.exp)
- [src/tests/Structure/CccComplexText.exp](src/tests/Structure/CccComplexText.exp)
- [src/tests/Structure/CccTest1.exp](src/tests/Structure/CccTest1.exp)
- [src/tests/Structure/CccTest2.exp](src/tests/Structure/CccTest2.exp)
- [src/tests/Structure/CfgcForkedLoop.exp](src/tests/Structure/CfgcForkedLoop.exp)
- [src/tests/Structure/CfgcIf.exp](src/tests/Structure/CfgcIf.exp)
- [src/tests/Structure/CfgcNestedIf.exp](src/tests/Structure/CfgcNestedIf.exp)
- [src/tests/Structure/StrFactorial.exp](src/tests/Structure/StrFactorial.exp)
- [src/tests/Structure/StrFactorialReg.exp](src/tests/Structure/StrFactorialReg.exp)
- [src/tests/Structure/StrForkInLoop.exp](src/tests/Structure/StrForkInLoop.exp)
- [src/tests/Structure/StrIf.exp](src/tests/Structure/StrIf.exp)
- [src/tests/Structure/StrManyIncrements.exp](src/tests/Structure/StrManyIncrements.exp)
- [src/tests/Structure/StrNestedIf.exp](src/tests/Structure/StrNestedIf.exp)
- [src/tests/Structure/StrNestedLoop.exp](src/tests/Structure/StrNestedLoop.exp)
- [src/tests/Structure/StrReg00006.exp](src/tests/Structure/StrReg00006.exp)
- [src/tests/Structure/StrReg00013.exp](src/tests/Structure/StrReg00013.exp)
- [src/tests/Structure/StrWhileBreak.exp](src/tests/Structure/StrWhileBreak.exp)
- [src/tests/Structure/StrWhileGoto.exp](src/tests/Structure/StrWhileGoto.exp)
- [src/tests/Structure/StrWhileRepeat.exp](src/tests/Structure/StrWhileRepeat.exp)
- [src/tools/regressionTests/Program.cs](src/tools/regressionTests/Program.cs)
- [src/tools/regressionTests/regressionTests.csproj](src/tools/regressionTests/regressionTests.csproj)
- [subjects/Elf/AVR32/ls.reko/ls.h](subjects/Elf/AVR32/ls.reko/ls.h)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis)
- [subjects/Elf/x86-64/ls/ls.reko/ls.h](subjects/Elf/x86-64/ls/ls.reko/ls.h)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.c](subjects/Elf/x86-64/ls/ls.reko/ls_text.c)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.dis](subjects/Elf/x86-64/ls/ls.reko/ls_text.dis)
- [subjects/MZ-x86/BENCHFN.h](subjects/MZ-x86/BENCHFN.h)
- [subjects/MZ-x86/BENCHFN_0800.c](subjects/MZ-x86/BENCHFN_0800.c)
- [subjects/MZ-x86/BENCHFN_0800.dis](subjects/MZ-x86/BENCHFN_0800.dis)
- [subjects/regression.log](subjects/regression.log)
- [subjects/regressionTests.bat](subjects/regressionTests.bat)
- [subjects/regressions/reko-90/PP.reko/PP.h](subjects/regressions/reko-90/PP.reko/PP.h)
- [subjects/regressions/reko-90/PP.reko/PP_0800.c](subjects/regressions/reko-90/PP.reko/PP_0800.c)
- [subjects/regressions/reko-90/PP.reko/PP_0800.dis](subjects/regressions/reko-90/PP.reko/PP_0800.dis)
- [subjects/regressions/reko-90/PP.reko/PP_1483.c](subjects/regressions/reko-90/PP.reko/PP_1483.c)
- [subjects/regressions/reko-90/PP.reko/PP_1483.dis](subjects/regressions/reko-90/PP.reko/PP_1483.dis)

</details>



The Reko testing framework provides a multi-layered infrastructure to ensure the correctness of decompilation logic, architecture implementations, and binary loading. It combines standard unit testing with a comprehensive regression suite that validates end-to-end decompilation against "golden" reference files.

## Overview

Reko's testing strategy is divided into isolated unit tests for internal components and integration-level regression tests that process real-world binaries.

### Testing Architecture

The following diagram maps the testing infrastructure to the codebase entities.

**Testing System to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UT["Unit Tests"]
        RT["Regression Tests"]
        CI["CI Pipeline"]
    end
    
    subgraph "Code Entity Space"
        subgraph "src/UnitTests"
            NUnit["NUnit 3.13.3"]
            Moq["Moq 4.18.4"]
            ArchBase["ArchTestBase.cs"]
            ScannerTests["BlockWorkitem.X86Tests.cs"]
        end
        
        subgraph "src/tools/regressionTests"
            RegRunner["Program.cs (Regression Runner)"]
            RegProj["regressionTests.csproj"]
        end
        
        subgraph "subjects/"
            Binaries["Binary Samples"]
            ExpFiles[".exp Golden Files"]
            Log["regression.log"]
        end

        subgraph ".github/workflows"
            Workflow["reko.yml"]
        end
    end
    
    UT -.-> NUnit
    UT -.-> ArchBase
    RT -.-> RegRunner
    RT -.-> ExpFiles
    CI -.-> Workflow
    Workflow -- "run_unit_tests" --> NUnit
    Workflow -- "run_regressions" --> RegRunner
```
Sources: [src/UnitTests/UnitTests.csproj:30-33](), [src/tools/regressionTests/Program.cs:1-10](), [.github/workflows/reko.yml:52-57](), [src/UnitTests/Arch/ArchTestBase.cs:1-10]()

## Unit Testing Infrastructure

The unit testing project `Reko.UnitTests` targets `.NET 8.0` and serves as the primary validation for individual class behaviors.

### Key Frameworks and Dependencies
*   **NUnit**: The primary test runner and assertion framework [src/UnitTests/UnitTests.csproj:32]().
*   **Moq**: Used for mocking interfaces like `IProcessorArchitecture` or `IImageReader` to isolate components during testing [src/UnitTests/UnitTests.csproj:31]().
*   **Coverlet**: Integrated for code coverage metrics [src/UnitTests/UnitTests.csproj:34]().

### Specialized Test Bases
Reko uses base classes to simplify testing complex components:
*   **ArchTestBase**: Provides a foundation for testing architecture-specific rewriters and disassemblers [src/UnitTests/Arch/ArchTestBase.cs:1-10]().
*   **Architecture Metadata**: The `CopyAllTheFiles` MSBuild target ensures that `.reko` metadata and architecture plugins are available in the test execution directory [src/UnitTests/UnitTests.csproj:43-48]().

Sources: [src/UnitTests/UnitTests.csproj:1-49](), [src/UnitTests/Arch/ArchTestBase.cs]()

## Regression Testing System

The regression system validates the entire decompilation pipeline by comparing current output against known good "golden" files.

### Data Flow and Validation
The regression runner (located in `src/tools/regressionTests`) iterates through the `subjects/` directory, which contains binaries for every supported architecture and format.

**Regression Execution Flow**
```mermaid
flowchart LR
    Binary["subjects/Elf/x86-64/ls"] --> Decompiler["Reko.Decompiler"]
    Decompiler --> ActualOutput["Actual: ls_text.c / ls.h"]
    GoldenFiles["subjects/.../ls.reko/*.exp"] --> Comparator["Regression Runner"]
    ActualOutput --> Comparator
    Comparator --> Result{"Match?"}
    Result -- No --> Fail["Update regression.log"]
    Result -- Yes --> Pass["Success"]
```
Sources: [src/tools/regressionTests/Program.cs:1-10](), [subjects/regression.log:1-21](), [subjects/Elf/x86-64/ls/ls.reko/ls.h:1-10]()

### Golden File (.exp) Tests
Reko uses `.exp` files to store expected output for specific analysis phases. These are often found in `src/tests/` for specific subsystems:
*   **Structure Analysis**: Validates loop and conditional reconstruction (e.g., `StrNestedLoop.exp`) [src/tests/Structure/StrNestedLoop.exp:1-5]().
*   **Condition Code Elimination (CCE)**: Validates that architecture-specific flags are correctly optimized away (e.g., `CceFrame32.exp`) [src/tests/Analysis/CceFrame32.exp:1-5]().

### Regression Log Analysis
The `regression.log` file tracks the status of the entire suite. It captures warnings that don't necessarily fail the test but indicate degradation in analysis quality, such as:
*   **Array Sizing**: `warning: Expected sizes of arrays to have been determined by now` [subjects/regression.log:8-13]().
*   **Structure Progress**: `warning: Structure analysis stopped making progress` [subjects/regression.log:87-88]().
*   **Invalid Targets**: `warning: Call target address XXXX is invalid` [subjects/regression.log:79-81]().

Sources: [subjects/regression.log:1-151](), [src/tests/Analysis/CceFrame32.exp](), [src/tests/Structure/StrNestedLoop.exp]()

## Continuous Integration (CI)

Reko utilizes GitHub Actions to automate the testing process across Windows, Linux, and macOS.

### Workflow Configuration (`reko.yml`)
The CI pipeline executes the following sequence:
1.  **Build**: Compiles the solution using `BuildTargets.csproj` [ .github/workflows/reko.yml:51]().
2.  **Unit Tests**: Runs `dotnet msbuild -t:run_unit_tests` [ .github/workflows/reko.yml:54]().
3.  **Regression Tests**: Runs `dotnet msbuild -t:run_regressions` [ .github/workflows/reko.yml:57]().
4.  **Artifact Upload**: Uploads the `regression.log` for debugging failures [ .github/workflows/reko.yml:81]().

### Build Matrices
The framework is tested against multiple platforms:
| OS | Build Configuration |
| :--- | :--- |
| `ubuntu-latest` | `UnixRelease` |
| `windows-latest` | `Release` |
| `macos-15-intel` | `UnixRelease` |

Sources: [.github/workflows/reko.yml:12-28](), [.github/workflows/reko.yml:51-82]()

## Mocking and MockGenerator

To handle the high complexity of the `IProcessorArchitecture` and `IProgram` interfaces, Reko uses `Moq` extensively.

*   **MockGenerator**: While not explicitly a standalone tool in the provided snippets, the `UnitTests.csproj` includes references to `Moq` to dynamically generate implementations of internal interfaces [src/UnitTests/UnitTests.csproj:31]().
*   **Subject-Based Testing**: The decompiler's scanner is tested by providing mock memory streams and verifying the resulting `BlockWorkitem` instances in architecture-specific tests like `BlockWorkitem.X86Tests.cs` [src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs:1-10]().

Sources: [src/UnitTests/UnitTests.csproj:31](), [src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs]()

---

