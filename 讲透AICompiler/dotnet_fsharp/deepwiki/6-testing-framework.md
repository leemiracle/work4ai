<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/fsharp · page 6 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVGUIDE.md](DEVGUIDE.md)
- [INTERNAL.md](INTERNAL.md)
- [README.md](README.md)
- [TESTGUIDE.md](TESTGUIDE.md)
- [eng/common/core-templates/job/job.yml](eng/common/core-templates/job/job.yml)
- [eng/common/core-templates/steps/generate-sbom.yml](eng/common/core-templates/steps/generate-sbom.yml)
- [eng/common/core-templates/steps/get-delegation-sas.yml](eng/common/core-templates/steps/get-delegation-sas.yml)
- [eng/common/generate-sbom-prep.ps1](eng/common/generate-sbom-prep.ps1)
- [eng/common/generate-sbom-prep.sh](eng/common/generate-sbom-prep.sh)
- [eng/common/internal/Tools.csproj](eng/common/internal/Tools.csproj)
- [eng/common/templates-official/job/job.yml](eng/common/templates-official/job/job.yml)
- [eng/common/templates/steps/generate-sbom.yml](eng/common/templates/steps/generate-sbom.yml)
- [src/Compiler/Driver/CreateILModule.fs](src/Compiler/Driver/CreateILModule.fs)
- [tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Misc.fs](tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Misc.fs)
- [tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Structs02_asNetStandard20.fs](tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Structs02_asNetStandard20.fs)
- [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj](tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj)
- [tests/FSharp.Test.Utilities/Compiler.fs](tests/FSharp.Test.Utilities/Compiler.fs)
- [tests/FSharp.Test.Utilities/CompilerAssert.fs](tests/FSharp.Test.Utilities/CompilerAssert.fs)
- [tests/FSharp.Test.Utilities/DirectoryAttribute.fs](tests/FSharp.Test.Utilities/DirectoryAttribute.fs)
- [tests/FSharp.Test.Utilities/FSharp.Test.Utilities.fsproj](tests/FSharp.Test.Utilities/FSharp.Test.Utilities.fsproj)
- [tests/FSharp.Test.Utilities/ILChecker.fs](tests/FSharp.Test.Utilities/ILChecker.fs)
- [tests/FSharp.Test.Utilities/TestFramework.fs](tests/FSharp.Test.Utilities/TestFramework.fs)
- [tests/FSharp.Test.Utilities/Utilities.fs](tests/FSharp.Test.Utilities/Utilities.fs)
- [tests/FSharp.Test.Utilities/XunitHelpers.fs](tests/FSharp.Test.Utilities/XunitHelpers.fs)
- [tests/fsharp/Compiler/CodeGen/EmittedIL/StaticLinkTests.fs](tests/fsharp/Compiler/CodeGen/EmittedIL/StaticLinkTests.fs)
- [tests/fsharp/FSharpSuite.Tests.fsproj](tests/fsharp/FSharpSuite.Tests.fsproj)
- [tests/fsharp/TypeProviderTests.fs](tests/fsharp/TypeProviderTests.fs)
- [tests/fsharp/single-test.fs](tests/fsharp/single-test.fs)
- [tests/fsharp/tests.fs](tests/fsharp/tests.fs)
- [tests/fsharpqa/run.fsharpqa.test.fsx](tests/fsharpqa/run.fsharpqa.test.fsx)
- [tests/scripts/scriptlib.fsx](tests/scripts/scriptlib.fsx)

</details>



This document provides an overview of the testing framework used in the F# compiler codebase. It covers the architecture of the testing infrastructure, the different types of tests, and how to run and create tests. For detailed instructions on running tests in various configurations, see [TESTGUIDE](#7).

## Testing Framework Architecture

The F# testing framework consists of several components that work together to provide a robust testing environment for the F# compiler, core library, and tools.

```mermaid
graph TD
    classDef util fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef runner fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef suite fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    TestUtils["FSharp.Test.Utilities"]:::util
    TestFrmwk["TestFramework.fs"]:::util
    CompAssert["CompilerAssert.fs"]:::util
    ILCheck["ILChecker.fs"]:::util
    XunitHelp["XunitHelpers.fs"]:::util
    
    TestRunners["Test Runners"]:::runner
    CmdLine["build.cmd/build.sh"]:::runner
    FsharpTests["tests/fsharp/tests.fs"]:::runner
    
    TestSuites["Test Suites"]:::suite
    CompTests["FSharp.Compiler.ComponentTests"]:::suite
    FsharpQA["FSharpQA Tests"]:::suite
    CoreTests["FSharp.Core.UnitTests"]:::suite
    VSTests["VisualFSharp.UnitTests"]:::suite
    
    TestUtils --> TestFrmwk
    TestUtils --> CompAssert
    TestUtils --> ILCheck
    TestUtils --> XunitHelp
    
    TestRunners --> CmdLine
    TestRunners --> FsharpTests
    
    CmdLine --> TestSuites
    FsharpTests --> TestSuites
    
    TestSuites --> CompTests
    TestSuites --> FsharpQA
    TestSuites --> CoreTests
    TestSuites --> VSTests
    
    TestUtils --> TestRunners
```

Sources: [tests/FSharp.Test.Utilities/TestFramework.fs](), [tests/FSharp.Test.Utilities/CompilerAssert.fs](), [tests/FSharp.Test.Utilities/ILChecker.fs](), [tests/FSharp.Test.Utilities/XunitHelpers.fs]()

## Test Types

The F# compiler repository contains several types of tests, each serving different purposes:

```mermaid
graph TD
    classDef testClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    TestTypes["F# Test Types"]
    
    CompilerTests["Compiler Tests"]:::testClass
    ComponentTests["Component Tests<br>(FSharp.Compiler.ComponentTests)"]:::testClass
    FSharpQA["FSharpQA Tests"]:::testClass
    Cambridge["Cambridge Tests"]:::testClass
    CoreTests["FSharp.Core Tests"]:::testClass
    VSTests["Visual Studio Integration Tests"]:::testClass
    ServiceTests["FSharp.Compiler.Service Tests"]:::testClass
    
    TestTypes --> CompilerTests
    TestTypes --> ComponentTests
    TestTypes --> FSharpQA
    TestTypes --> Cambridge
    TestTypes --> CoreTests
    TestTypes --> VSTests
    TestTypes --> ServiceTests
    
    subgraph "Test Coverage Areas"
        CompilerTests --> |"Tests compiler functionality"| CompilerCoverage["Parser, Type Checker, Codegen"]
        ComponentTests --> |"Tests compiler APIs"| ComponentCoverage["Public APIs, Error Messages"]
        FSharpQA --> |"Broad coverage"| FSharpQACoverage["Language features, Runtime behavior"]
        Cambridge --> |"Core language"| CambridgeCoverage["Core language features"]
        CoreTests --> |"Tests FSharp.Core"| CoreCoverage["Core library functionality"]
        VSTests --> |"Tests VS integration"| VSCoverage["Project system, Editor features"]
        ServiceTests --> |"Tests compiler services"| ServiceCoverage["Editor services, Analysis"]
    end
```

Sources: [TESTGUIDE.md:98-113](), [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj]()

### Compiler Component Tests

The `FSharp.Compiler.ComponentTests` project contains tests for various F# compiler components, including conformance tests for language features, error message tests, and IL emission tests. These tests use the `FSharp.Test.Utilities` framework.

Major categories in Component Tests include:
- Conformance tests (language features)
- Error message tests
- Emitted IL tests
- Compiler options tests
- Language feature tests

Sources: [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj:30-339]()

### FSharpQA Suite

The FSharpQA suite contains tests that execute a series of compiler commands and check the results. These tests rely on both the `FSharp.Test.Utilities` framework and Perl scripts.

Sources: [TESTGUIDE.md:129-140](), [tests/fsharpqa/run.fsharpqa.test.fsx]()

### FSharp Core Tests

Tests for the F# core library (`FSharp.Core.dll`) focus on validating the core F# types and the public surface area of the library.

Sources: [TESTGUIDE.md:107]()

### Visual Studio Integration Tests

Tests for the Visual Studio integration components focus on the F# project system and language service.

Sources: [TESTGUIDE.md:111-113]()

## Test Execution Framework

The test execution framework includes utilities for compiling and running F# code, as well as verifying the results.

```mermaid
flowchart TD
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    Start(["Test Execution Start"]):::step
    TestConfig["Configure Test Environment<br>(TestConfig)"]:::step
    CompileCode["Compile Source Code<br>(CompilerAssert.compile)"]:::step
    VerifyErrors["Verify Compilation Errors<br>(if expected)"]:::step
    VerifyCompilation["Verify Successful Compilation<br>(if expected)"]:::step
    RunCode["Execute Compiled Code<br>(if applicable)"]:::step
    VerifyOutput["Verify Output<br>(stdout/stderr)"]:::step
    CompareBaseline["Compare with Baseline<br>(if applicable)"]:::step
    End(["Test Execution End"]):::step
    
    Start --> TestConfig
    TestConfig --> CompileCode
    CompileCode --> VerifyErrors
    CompileCode --> VerifyCompilation
    VerifyCompilation --> RunCode
    RunCode --> VerifyOutput
    VerifyOutput --> CompareBaseline
    VerifyErrors --> CompareBaseline
    CompareBaseline --> End
```

Sources: [tests/FSharp.Test.Utilities/Compiler.fs:32-199](), [tests/FSharp.Test.Utilities/CompilerAssert.fs:66-124]()

### Test Configuration

The `TestConfig` type in `TestFramework.fs` provides configuration information for tests, including:
- Compiler and runtime paths
- Flags for FSC (F# compiler) and FSI (F# interactive)
- Environment variables
- Build configuration

```
TestConfig
├── EnvironmentVariables: Map<string, string>
├── FSC: string (path to F# compiler)
├── fsc_flags: string (default compiler flags)
├── FSI: string (path to F# interactive)
├── fsi_flags: string (default FSI flags)
├── BUILD_CONFIG: string (Debug/Release)
├── Directory: string (test directory)
└── DotNetExe: string (path to dotnet executable)
```

Sources: [tests/FSharp.Test.Utilities/TestFramework.fs:218-246]()

### Compilation Utilities

The `Compiler.fs` file contains utilities for creating and running compilations:

- `CompilationUnit`: Represents a unit of compilation (F#, C#, or IL)
- `FSharpCompilationSource`: Contains source code and compilation options for F#
- `CompilationOutput`: Represents the result of a compilation
- `CompilationResult`: Success or failure result of a compilation

Sources: [tests/FSharp.Test.Utilities/Compiler.fs:54-209]()

### Running Tests

Tests can be run using the `build.cmd` or `build.sh` script with various flags:

```
build -testCompiler           # Run compiler tests
build -testCompilerService    # Run compiler service tests
build -testCambridge          # Run Cambridge tests
build -testFSharpQA           # Run FSharpQA tests
build -testFSharpCore         # Run FSharp.Core tests
build -testVs                 # Run VS integration tests
build -testAll                # Run all tests
```

Sources: [TESTGUIDE.md:14-29](), [TESTGUIDE.md:33-47]()

## Test Utilities

The `FSharp.Test.Utilities` project contains various utilities for testing the F# compiler and related components.

### CompilerAssert

The `CompilerAssert` class provides methods for compiling and verifying F# code:

- `CompileAndVerify`: Compiles source code and verifies it produces expected IL
- `CompileAndRun`: Compiles and executes source code, verifying the output
- `CompileWithErrors`: Compiles source code and verifies it produces expected errors
- `Pass`, `Fail`: Assert compilation success or failure

Sources: [tests/FSharp.Test.Utilities/CompilerAssert.fs]()

### IL Verification

The `ILChecker` and `ILVerifier` components verify the IL code generated by the F# compiler:

- Check specific IL patterns in the generated code
- Compare generated IL with baseline IL files
- Verify IL correctness using PEVerify

```mermaid
flowchart TD
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    Source["F# Source Code"]:::component
    Compiler["F# Compiler (fsc.dll)"]:::component
    Assembly["Compiled Assembly (.dll/.exe)"]:::component
    ILDasm["ILDASM<br>(IL Disassembler)"]:::component
    ILFile["IL File (.il)"]:::component
    ILChecker["ILChecker<br>(tests/FSharp.Test.Utilities/ILChecker.fs)"]:::component
    Baseline["Baseline File (.bsl)"]:::component
    TestResult["Test Result<br>(Pass/Fail)"]:::component
    
    Source --> Compiler
    Compiler --> Assembly
    Assembly --> ILDasm
    ILDasm --> ILFile
    ILFile --> ILChecker
    Baseline --> ILChecker
    ILChecker --> TestResult
```

Sources: [tests/FSharp.Test.Utilities/ILChecker.fs:12-112](), [tests/FSharp.Test.Utilities/CompilerAssert.fs:82-106]()

### Baseline Testing

Many tests in the F# compiler use baseline files (`.bsl`) to verify expected outputs:

- Compiler error messages
- Generated IL code
- Console output

The baseline mechanism allows tests to compare actual output with expected output stored in `.bsl` files. When making changes that affect output, baselines can be updated using environment variables like `TEST_UPDATE_BSL`.

Sources: [DEVGUIDE.md:181-244](), [TESTGUIDE.md:166-183]()

## Creating Tests

To create a new test, you can use the various test utilities provided by the `FSharp.Test.Utilities` project.

### Compiler Component Tests

For compiler component tests, add a new test file to the appropriate directory in `tests/FSharp.Compiler.ComponentTests`:

```fsharp
// Example of a simple compiler test
[<Fact>]
let ``My compiler test``() =
    let source = """
let x = 42
printfn "%d" x
"""
    CompilerAssert.Pass(source)
```

Sources: [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj:30-339]()

### FSharpQA Tests

For FSharpQA tests, create a new `.fs` file in the appropriate directory in `tests/fsharpqa/Source` and update the corresponding `.lst` file.

Sources: [TESTGUIDE.md:129-140](), [TESTGUIDE.md:142-151]()

### Using Test Attributes

Several custom attributes are available for test organization:

- `DirectoryAttribute`: Tests a directory of F# files
- `FileInlineDataAttribute`: Embeds file content in a test
- `StressAttribute`: Runs a test multiple times for stress testing

```fsharp
// Example using DirectoryAttribute
[<Theory>]
[<Directory(__SOURCE_DIRECTORY__, Includes = [|"test.fs"|])>]
let ``Test files in directory``(source: CompilationUnit) =
    CompilerAssert.Pass(source)
```

Sources: [tests/FSharp.Test.Utilities/DirectoryAttribute.fs:15-34](), [tests/FSharp.Test.Utilities/XunitHelpers.fs:22-30]()

## Advanced Features

### Stress Testing

The `StressAttribute` allows running a test case multiple times in parallel for stress testing:

```fsharp
[<Theory; Stress(Count = 1000)>]
let ``My stress test``() =
    // Test code to run 1000 times in parallel
```

Sources: [tests/FSharp.Test.Utilities/XunitHelpers.fs:25-30]()

### Running Tests with Different Options

Tests can be run with different compiler options by modifying the `withOptions` parameter:

```fsharp
CompilerAssert.Pass(source, withOptions=["--optimize"])
```

Sources: [tests/FSharp.Test.Utilities/Compiler.fs:443-446]()

### Testing Emitted IL

To test specific IL patterns in the generated code:

```fsharp
let verifyIL = CompilerAssert.CompileAndVerify(source)
verifyIL 
    [
        ".method public static int32 main() cil managed"
        "ldstr \"Hello, World!\""
        "call void [System.Console]System.Console::WriteLine(string)"
    ]
```

Sources: [tests/FSharp.Test.Utilities/ILChecker.fs:233-250](), [tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Misc.fs:10-15]()

### Updating Baselines

To update baseline files when test output changes:

```shell
# Set environment variable to update baselines
export TEST_UPDATE_BSL=1  # Linux/macOS
set TEST_UPDATE_BSL=1     # Windows CMD
$env:TEST_UPDATE_BSL=1    # PowerShell

# Run tests to update baselines
build -testCompiler -c Release
```

Sources: [DEVGUIDE.md:181-236](), [TESTGUIDE.md:166-183]()

## Test Integration with Build System

The testing framework is integrated with the build system to allow running tests as part of the build process:

```mermaid
flowchart LR
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    BuildCmd["build.cmd/build.sh"]:::component
    TestArgs["Test Arguments<br>(-testAll, -testCompiler, etc.)"]:::component
    TestRunner["Test Runner<br>(MSBuild/dotnet test)"]:::component
    TestFramework["Test Framework<br>(FSharp.Test.Utilities)"]:::component
    XUnit["XUnit Test Engine"]:::component
    TestResults["Test Results"]:::component
    
    BuildCmd --> TestArgs
    TestArgs --> TestRunner
    TestRunner --> TestFramework
    TestFramework --> XUnit
    XUnit --> TestResults
```

Sources: [DEVGUIDE.md:107-125](), [TESTGUIDE.md:14-29]()

## Conclusion

The F# Testing Framework provides a comprehensive set of tools for testing the F# compiler, core library, and related components. By utilizing baseline testing, IL verification, and a variety of test types, the framework ensures the correctness and quality of the F# implementation.

---

