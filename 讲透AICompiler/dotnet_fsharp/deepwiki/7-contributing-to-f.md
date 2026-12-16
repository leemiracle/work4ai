<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/fsharp · page 7 Contributing to F# · fetched 2026-11-17 -->

# Contributing to F#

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
- [tests/fsharpqa/run.fsharpqa.test.fsx](tests/fsharpqa/run.fsharpqa.test.fsx)

</details>



This guide provides comprehensive instructions for contributing to the F# compiler, core library, and F# editor tools. It covers the entire contribution process from setting up your development environment to having your pull request accepted.

For information about the F# compiler internals, see [F# Compiler Overview](#1). For information about the build system, see [Build System and Dependency Management](#2).

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Building the Codebase](#building-the-codebase)
- [Contribution Workflow](#contribution-workflow)
- [Testing Your Changes](#testing-your-changes)
- [Coding Conventions](#coding-conventions)
- [Finding Issues to Work On](#finding-issues-to-work-on)
- [Submitting Pull Requests](#submitting-pull-requests)
- [Getting Help](#getting-help)

## Development Environment Setup

Before you can contribute to F#, you'll need to set up your development environment.

### Prerequisites

**All Platforms:**
- .NET SDK (exact version specified in global.json in the repository root)

**Windows:**
- Visual Studio (latest preview recommended) with the following workloads:
  - .NET desktop development (including F# desktop support)
  - Visual Studio extension development

**Linux/macOS:**
- No additional requirements beyond .NET SDK

**For Running FSharpQA Tests:**
- Perl (required on Windows)

Sources: [README.md:6-8](), [DEVGUIDE.md:46-52](), [TESTGUIDE.md:89-95]()

## Building the Codebase

### Diagram: F# Build Process

```mermaid
flowchart TD
    subgraph "Development Environment"
        Clone["Clone Repository"]
        Fork["Fork Repository"]
        Update["Keep Fork Updated"]
    end
    
    subgraph "Build Process"
        BuildCmd["build.cmd/build.sh"]
        Bootstrap["Bootstrap Compiler"]
        CompilerBuild["Build F# Compiler"]
        CoreBuild["Build FSharp.Core"]
        VSBuild["Build VS Integration"]
    end
    
    subgraph "Output Artifacts"
        Compiler["F# Compiler (fsc.exe/fsc.dll)"]
        CoreLib["FSharp.Core.dll"]
        VSTools["Visual Studio Tools"]
    end
    
    Fork --> Clone
    Clone --> Update
    Update --> BuildCmd
    BuildCmd --> Bootstrap
    Bootstrap --> CompilerBuild
    CompilerBuild --> CoreBuild
    CoreBuild --> VSBuild
    CompilerBuild --> Compiler
    CoreBuild --> CoreLib
    VSBuild --> VSTools
```

Sources: [README.md:12-36](), [DEVGUIDE.md:54-103]()

### Windows

```shell
build.cmd
```

After building, you can open either `FSharp.sln` or `VisualFSharp.sln` in Visual Studio. The latter includes the F# tools for Visual Studio and its associated infrastructure.

To build without Visual Studio dependency:

```shell
build.cmd -noVisualStudio
```

### Linux or macOS

```shell
./build.sh
```

After building, open `FSharp.sln` in your editor of choice.

Sources: [README.md:12-36](), [DEVGUIDE.md:54-103]()

## Contribution Workflow

### Diagram: F# Contribution Process

```mermaid
flowchart TD
    Start["Start Contributing"]
    
    subgraph "Repository Setup"
        Fork["Fork dotnet/fsharp"]
        Clone["Clone Your Fork"]
        AddUpstream["Add Upstream Remote"]
        UpdateMain["Keep main Branch Updated"]
    end
    
    subgraph "Development Loop"
        CreateBranch["Create Feature Branch"]
        MakeChanges["Make Changes"]
        BuildTest["Build & Test"]
        Commit["Commit Changes"]
    end
    
    subgraph "Submission & Review"
        CreatePR["Create Pull Request"]
        CLA["Sign CLA (first-time only)"]
        Address["Address Feedback"]
        Merge["PR Merged"]
    end
    
    Start --> Fork
    Fork --> Clone
    Clone --> AddUpstream
    AddUpstream --> UpdateMain
    UpdateMain --> CreateBranch
    CreateBranch --> MakeChanges
    MakeChanges --> BuildTest
    BuildTest -- "Tests Pass" --> Commit
    BuildTest -- "Tests Fail" --> MakeChanges
    Commit --> CreatePR
    CreatePR --> CLA
    CLA --> Address
    Address -- "More Feedback" --> MakeChanges
    Address -- "Approved" --> Merge
```

Sources: [DEVGUIDE.md:9-44](), [CONTRIBUTING.md:80-106]()

### Recommended Workflow

1. **Fork the Repository**:
   - Create your own fork of the repository on GitHub

2. **Clone Your Fork**:
   ```shell
   git clone https://github.com/YOURUSERNAME/fsharp.git
   ```

3. **Set Up Upstream Remote**:
   ```shell
   git remote add upstream https://github.com/dotnet/fsharp.git
   ```

4. **Keep Your Fork Updated**:
   ```shell
   git checkout main
   git clean -xdf
   git fetch upstream
   git rebase upstream/main
   git push
   ```

5. **Create a Feature Branch**:
   ```shell
   git checkout -b my-feature-branch
   ```

6. **Make Changes, Build, and Test**:
   See the building and testing sections

7. **Commit Your Changes**:
   ```shell
   git commit -m "Description of your changes"
   ```

8. **Push to Your Fork**:
   ```shell
   git push origin my-feature-branch
   ```

9. **Create a Pull Request**:
   - Submit your changes for review via GitHub

Sources: [DEVGUIDE.md:9-44](), [CONTRIBUTING.md:80-106]()

## Testing Your Changes

Testing is a critical part of the contribution process. The F# repository has several test suites for different components.

### Diagram: F# Testing Ecosystem

```mermaid
flowchart TD
    subgraph "Test Commands"
        TestAll["build -testAll"]
        TestDesktop["build -testDesktop"]
        TestCoreClr["build -testCoreClr"]
        TestCompiler["build -testCompiler"]
        TestCore["build -testFSharpCore"]
        TestScripting["build -testScripting"]
        TestVS["build -testVs"]
    end
    
    subgraph "Test Suites"
        FSharpSuite["FSharp Suite\n(tests/fsharp)"]
        FSharpQA["FSharpQA Suite\n(tests/fsharpqa)"]
        CoreTests["FSharp.Core.UnitTests"]
        CompilerTests["Compiler Tests"]
        VSTests["VS Integration Tests"]
    end
    
    TestAll --> FSharpSuite
    TestAll --> FSharpQA
    TestAll --> CoreTests
    TestAll --> CompilerTests
    TestAll --> VSTests
    
    TestDesktop --> FSharpSuite
    TestDesktop --> FSharpQA
    
    TestCoreClr --> FSharpSuite
    TestCoreClr --> CoreTests
    
    TestCompiler --> CompilerTests
    TestCore --> CoreTests
    TestScripting --> FSharpSuite
    TestVS --> VSTests
```

Sources: [TESTGUIDE.md:13-47](), [TESTGUIDE.md:97-166]()

### Running Tests

To run tests, use one of the following commands:

```shell
# Run a specific test group
build.cmd -testCompiler -c Release            # Quick compiler tests
build.cmd -testFSharpCore -c Release          # FSharp.Core tests
build.cmd -testFSharpQA -c Release -ci -nobl  # FSharpQA suite tests
build.cmd -testCambridge -c Release -ci -nobl # Cambridge suite tests

# Run all tests
build.cmd -testAll -c Release
```

For Linux/macOS, replace `build.cmd` with `./build.sh`.

> **Note:** Some tests must be run in Release mode with `-c Release`

### Understanding Test Output

Tests write their logs and results to the `tests\TestResults` folder. These files can be invaluable when debugging test failures.

### Updating Baselines

Some tests use "baseline" (`.bsl`) files. If your changes legitimately alter the expected output, you'll need to update these baselines:

```shell
# Windows (CMD)
set TEST_UPDATE_BSL=1

# Windows (PowerShell)
$env:TEST_UPDATE_BSL=1

# Linux/macOS
export TEST_UPDATE_BSL=1
```

Then run the tests that need baseline updates.

Sources: [TESTGUIDE.md:97-243]()

## Coding Conventions

When contributing to the F# codebase, follow these conventions:

1. **General style**: Follow [the F# style guide](https://learn.microsoft.com/dotnet/fsharp/style-guide/)

2. **Naming conventions**:
   - Avoid tick identifiers like `body'`. Use R suffix instead, e.g., `bodyR`
   - Avoid all-lowercase abbreviations like `bodyty`. Use `bodyTy` instead
   - See the compiler docs for common abbreviations

3. **Code structure**:
   - Don't use `List.iter` or `Array.iter` in the compiler; a `for ... do ...` loop is simpler to read and debug

4. **Source code formatting**:
   - Some code is formatted automatically by [Fantomas](https://github.com/fsprojects/fantomas)
   - To format all files: `dotnet fantomas .`
   - To check formatting: `dotnet fantomas . --check`

Sources: [DEVGUIDE.md:356-368](), [DEVGUIDE.md:295-309]()

## Finding Issues to Work On

### Good First Issues

Looking for a place to start? Check out:
- [Good first issues](https://github.com/dotnet/fsharp/labels/good%20first%20issue) - These are specifically marked as appropriate for first-time contributors
- [Help wanted](https://github.com/dotnet/fsharp/labels/help%20wanted) - These are issues that are good candidates for community contributions

### No Contribution Is Too Small

Even fixing a single-character typo is a welcome contribution. The maintainers are happy to help you along as you learn the codebase.

Sources: [README.md:56-64](), [CONTRIBUTING.md:32-40]()

## Submitting Pull Requests

### Contributor License Agreement

You will need to sign a [Contributor License Agreement](https://cla.dotnetfoundation.org/) when submitting your pull request. This only needs to be done once for any .NET Foundation OSS project.

### Pull Request Guidelines

- **DO** ensure submissions pass all Azure DevOps checks and are conflict-free
- **DO** submit language feature requests as issues in the [F# language suggestions repo](https://github.com/fsharp/fslang-suggestions) first
- **DO NOT** submit language features as PRs to this repo first
- **DO** submit issues for other features before implementing them
- **DO NOT** submit large code formatting changes without discussing with the team first

### Review Process

After submitting your PR:
1. It will be reviewed by the maintainers
2. You may need to address feedback and make changes
3. Once approved by at least two core team reviewers with commit access and all checks are green, your PR will be merged

Sources: [CONTRIBUTING.md:80-106]()

## Getting Help

If you need help with your contribution, there are several ways to get assistance:

- **F# Software Foundation Slack**: Members of the [F# Software Foundation](https://fsharp.org) can join the [FSSF Slack](https://fsharp.org/guides/slack/). Look for support in the `#compiler` and `#editor-support` channels.

- **Twitter**: Use the `#fsharp` tag on Twitter for general F# questions.

- **GitHub Discussions**: Start a [discussion](https://github.com/dotnet/fsharp/discussions) on the repository.

Sources: [README.md:121-125]()

## F# Language Evolution

### Diagram: F# Feature Development Process

```mermaid
flowchart LR
    subgraph "Language Evolution"
        Suggestion["fsharp/fslang-suggestions\nSubmit & Vote on Ideas"]
        RFC["fsharp/fslang-design\nRFC Process & Technical Specification"]
        Implementation["dotnet/fsharp\nImplementation & Testing"]
        Release["F# Language Release"]
    end
    
    Suggestion --> RFC
    RFC --> Implementation
    Implementation --> Release
```

The process for evolving the F# language spans multiple repositories:

1. **Suggestion Stage**: 
   - Submit ideas to the [F# language suggestions repo](https://github.com/fsharp/fslang-suggestions/)
   - Community votes and discusses ideas

2. **RFC Stage**:
   - Ideas "approved in principle" move to the [F# language design repo](https://github.com/fsharp/fslang-design)
   - Technical specifications and discussions happen here

3. **Implementation Stage**:
   - Implementations of approved RFCs are submitted to the main [dotnet/fsharp](https://github.com/dotnet/fsharp) repository

Note that language feature PRs submitted directly to the compiler repo without going through this process will likely be declined.

Sources: [README.md:105-112](), [CONTRIBUTING.md:87-89]()