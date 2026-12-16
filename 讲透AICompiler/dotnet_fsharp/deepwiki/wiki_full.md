# Page: F# Compiler Overview

# F# Compiler Overview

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
- [docs/release-notes/.FSharp.Compiler.Service/9.0.200.md](docs/release-notes/.FSharp.Compiler.Service/9.0.200.md)
- [docs/release-notes/.FSharp.Compiler.Service/9.0.300.md](docs/release-notes/.FSharp.Compiler.Service/9.0.300.md)
- [eng/common/core-templates/job/job.yml](eng/common/core-templates/job/job.yml)
- [eng/common/core-templates/steps/generate-sbom.yml](eng/common/core-templates/steps/generate-sbom.yml)
- [eng/common/core-templates/steps/get-delegation-sas.yml](eng/common/core-templates/steps/get-delegation-sas.yml)
- [eng/common/generate-sbom-prep.ps1](eng/common/generate-sbom-prep.ps1)
- [eng/common/generate-sbom-prep.sh](eng/common/generate-sbom-prep.sh)
- [eng/common/internal/Tools.csproj](eng/common/internal/Tools.csproj)
- [eng/common/templates-official/job/job.yml](eng/common/templates-official/job/job.yml)
- [eng/common/templates/steps/generate-sbom.yml](eng/common/templates/steps/generate-sbom.yml)
- [src/Compiler/Checking/ConstraintSolver.fs](src/Compiler/Checking/ConstraintSolver.fs)
- [src/Compiler/Checking/Expressions/CheckExpressions.fs](src/Compiler/Checking/Expressions/CheckExpressions.fs)
- [src/Compiler/Checking/Expressions/CheckExpressionsOps.fs](src/Compiler/Checking/Expressions/CheckExpressionsOps.fs)
- [src/Compiler/Driver/CompilerImports.fs](src/Compiler/Driver/CompilerImports.fs)
- [src/Compiler/Driver/CreateILModule.fs](src/Compiler/Driver/CreateILModule.fs)
- [src/Compiler/Service/BackgroundCompiler.fs](src/Compiler/Service/BackgroundCompiler.fs)
- [src/Compiler/Service/TransparentCompiler.fs](src/Compiler/Service/TransparentCompiler.fs)
- [src/Compiler/Utilities/Cancellable.fs](src/Compiler/Utilities/Cancellable.fs)
- [src/Compiler/Utilities/Cancellable.fsi](src/Compiler/Utilities/Cancellable.fsi)
- [src/Compiler/Utilities/range.fs](src/Compiler/Utilities/range.fs)
- [tests/FSharp.Compiler.ComponentTests/Conformance/BasicGrammarElements/DelegateTypes/DelegateDefinition.fs](tests/FSharp.Compiler.ComponentTests/Conformance/BasicGrammarElements/DelegateTypes/DelegateDefinition.fs)
- [tests/FSharp.Compiler.ComponentTests/Language/Nullness/NullableReferenceTypesTests.fs](tests/FSharp.Compiler.ComponentTests/Language/Nullness/NullableReferenceTypesTests.fs)
- [tests/FSharp.Compiler.ComponentTests/Miscellaneous/FileIndex.fs](tests/FSharp.Compiler.ComponentTests/Miscellaneous/FileIndex.fs)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_net9.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_net9.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_netstandard2.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_netstandard2.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_net9.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_net9.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_netstandard2.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_netstandard2.0.bsl)
- [tests/fsharpqa/run.fsharpqa.test.fsx](tests/fsharpqa/run.fsharpqa.test.fsx)

</details>



This document provides a comprehensive introduction to the F# compiler architecture, its main components, and the compilation pipeline. It serves as an entry point for understanding how the F# compiler transforms source code into executable .NET assemblies.

For information about the build system and dependency management, see [Build System and Dependency Management](#2).

## Architecture Overview

The F# compiler infrastructure consists of several key components that work together to analyze F# source code, perform type inference, and generate executable code.

```mermaid
graph TB
    classDef primary stroke-width:2px
    classDef secondary stroke-width:1px

    SourceCode["F# Source Code"]:::primary
    Compiler["F# Compiler<br>(FSharp.Compiler)"]:::primary
    CoreLib["FSharp.Core Library"]:::primary
    CompilerService["F# Compiler Service<br>(FSharp.Compiler.Service)"]:::primary
    
    VS["Visual Studio Integration<br>(FSharp.Editor)"]:::secondary
    FSI["F# Interactive<br>(FSI)"]:::primary
    
    SourceCode --> Compiler
    Compiler --> CoreLib
    Compiler --> CompilerService
    CompilerService --> VS
    Compiler --> FSI
```

Sources: [README.md:1-134](). These are the primary components of the F# system. 

### Key Components

1. **F# Compiler (FSharp.Compiler)** - The core compiler that implements parsing, type checking, and code generation
2. **FSharp.Core Library** - Contains the fundamental F# types and functions required for F# programs to run
3. **F# Compiler Service (FSharp.Compiler.Service)** - Exposes compiler functionality as a service for editors and other tools
4. **F# Interactive (FSI)** - Provides an interactive REPL environment for F# code
5. **Visual Studio Integration** - Components for integrating F# into development environments

## Compilation Pipeline

The F# compiler follows a multi-stage pipeline to transform source code into executable assemblies:

```mermaid
flowchart LR
    SourceCode["F# Source Code"] --> Parser["Parser"]
    Parser --> SyntaxTree["Syntax Tree"]
    SyntaxTree --> NameResolution["Name Resolution"]
    NameResolution --> TypeChecker["Type Checking"]
    TypeChecker --> ConstraintSolver["Constraint Solver"]
    ConstraintSolver --> TypedTree["Typed Tree"]
    TypedTree --> Optimizer["Optimizer"]
    Optimizer --> CodeGen["Code Generation"]
    CodeGen --> IL["IL Code"]
    IL --> Assembly["Assembly (.dll/.exe)"]
```

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:1-200](), [src/Compiler/Checking/ConstraintSolver.fs:1-50]()

### Phases of Compilation

#### 1. Parsing

The parsing phase transforms F# source code into a syntax tree representation. It handles lexical analysis and syntactic analysis of the code.

Sources: [src/Compiler/Driver/CompilerImports.fs:1-50]()

#### 2. Name Resolution and Type Checking

This phase resolves names and performs type inference, ensuring the code is type-safe:

- **Name Resolution**: Resolves identifiers to their declarations
- **Type Checking**: Infers and checks types of expressions
- **Constraint Solving**: Solves type constraints and performs unification

The F# compiler uses a sophisticated type inference system that combines Hindley-Milner style inference with subtyping and other constraints.

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:52-150](), [src/Compiler/Checking/ConstraintSolver.fs:77-120]()

#### 3. Optimization and Code Generation

After type checking, the compiler:
- Optimizes the typed tree representation
- Generates Intermediate Language (IL) code
- Creates a .NET assembly

Sources: [src/Compiler/Driver/CreateILModule.fs:1-50]()

## Type System and Inference

F# employs a sophisticated static type system with type inference that allows the compiler to deduce types throughout the program.

```mermaid
graph TB
    subgraph "Type Inference System"
        TypeEquation["Type Equations<br>ty1 = ty2"]
        SubtypeRelation["Subtype Relations<br>ty1 :> ty2"]
        TraitConstraints["Trait Constraints<br>tyname: (static member op_Addition)"]
        
        TypeEquation --> ConstraintSolver["Constraint Solver"]
        SubtypeRelation --> ConstraintSolver
        TraitConstraints --> ConstraintSolver
        
        ConstraintSolver --> InferredTypes["Inferred Types"]
    end
```

Sources: [src/Compiler/Checking/ConstraintSolver.fs:5-40]()

### Constraint Solver

The constraint solver is a critical component of the F# compiler that:
- Processes type equations and constraints
- Solves type variables
- Handles trait constraints and method overloads
- Reports type errors

Sources: [src/Compiler/Checking/ConstraintSolver.fs:41-135]()

## F# Compiler Service Architecture

The F# Compiler Service exposes compiler functionality to tools like editors, enabling features such as IntelliSense, refactoring, and real-time error checking.

```mermaid
graph TB
    FCS["FSharpChecker<br>(Main API Entry Point)"]
    BackgroundCompiler["BackgroundCompiler"]
    ParseAndCheck["ParseAndCheckInputs"]
    TransparentCompiler["TransparentCompiler"]
    
    FCS --> BackgroundCompiler
    BackgroundCompiler --> ParseAndCheck
    BackgroundCompiler --> TransparentCompiler
    
    subgraph "Editor Integration Points"
        CompletionProvider["Completion Provider"]
        ErrorProvider["Error Provider"]
        SymbolProvider["Symbol Provider"]
        TooltipProvider["Tooltip Provider"]
    end
    
    BackgroundCompiler --> CompletionProvider
    BackgroundCompiler --> ErrorProvider
    BackgroundCompiler --> SymbolProvider
    BackgroundCompiler --> TooltipProvider
```

Sources: [src/Compiler/Service/BackgroundCompiler.fs:1-50](), [src/Compiler/Service/TransparentCompiler.fs:1-50]()

### Key Components of F# Compiler Service

1. **FSharpChecker** - Main entry point that coordinates parsing and type checking
2. **BackgroundCompiler** - Handles background compilation for editor services
3. **TransparentCompiler** - Provides additional transparency for compiler operations
4. **Project System** - Handles project loading and reference resolution

Sources: [src/Compiler/Service/BackgroundCompiler.fs:50-100](), [src/Compiler/Service/TransparentCompiler.fs:50-100]()

## Cancellation Support

The F# compiler includes robust cancellation support, allowing operations to be canceled during lengthy compilations.

```mermaid
flowchart LR
    Client["Client Code"] -- "Initiates Operation" --> Cancellable["Cancellable Computation"]
    Client -- "Can Cancel" --> CT["CancellationToken"]
    CT -- "Signals" --> Cancellable
    Cancellable -- "Checks" --> CT
```

Sources: [src/Compiler/Utilities/Cancellable.fs:1-45](), [src/Compiler/Utilities/Cancellable.fsi:1-30]()

The cancellation system supports:
- Explicit cancellation checks via `Cancellable.CheckAndThrow()`
- Cancellable computations with the `cancellable` computation expression
- Propagation of cancellation tokens through computation contexts

Sources: [src/Compiler/Utilities/Cancellable.fs:46-90]()

## Error Handling and Diagnostics

The F# compiler has a sophisticated error reporting system that provides detailed error messages and diagnostics.

| Error Type | Description | Handler |
|------------|-------------|---------|
| Syntax Errors | Errors in the syntax of F# code | Reported during parsing |
| Type Errors | Type mismatches and inference failures | Reported during type checking |
| Constraint Solving Errors | Failures in solving type constraints | `ConstraintSolver` module |
| Name Resolution Errors | Unresolved names and ambiguities | `NameResolution` module |

Sources: [src/Compiler/Checking/ConstraintSolver.fs:215-250]()

## Project Structure

The F# compiler codebase is organized into several key directories:

- **src/Compiler/Checking** - Type checking and constraint solving
- **src/Compiler/Driver** - Compiler driver and coordination
- **src/Compiler/Service** - F# Compiler Service implementation
- **src/Compiler/Utilities** - Shared utilities and infrastructure
- **tests** - Test suites for the compiler

Sources: [DEVGUIDE.md:1-50](), [TESTGUIDE.md:1-50]()

## Testing and Verification

The F# compiler is extensively tested using multiple test suites:

1. **FSharpQA Suite** - Comprehensive tests for compiler features
2. **FSharp Suite** - Core compiler tests
3. **FSharp.Compiler.Service.Tests** - Tests for compiler service functionality
4. **FSharp.Core.UnitTests** - Tests for the core library

Sources: [TESTGUIDE.md:98-170]()

## Conclusion

The F# compiler is a sophisticated system that combines advanced type inference with .NET integration. Understanding its architecture is key to working effectively with the codebase, whether for contributing, extending, or simply using its services in tooling.

For more detailed information about specific subsystems, refer to the related wiki pages on [F# Compiler Core Architecture](#3), [Syntax Analysis and Type Checking](#3.1), and [Visual Studio Integration](#5).

---

# Page: Build System and Dependency Management

# Build System and Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Build.targets](Directory.Build.targets)
- [FSharpTests.Directory.Build.props](FSharpTests.Directory.Build.props)
- [azure-pipelines.yml](azure-pipelines.yml)
- [build.sh](build.sh)
- [eng/Build.ps1](eng/Build.ps1)
- [eng/DotNetBuild.props](eng/DotNetBuild.props)
- [eng/SourceBuildPrebuiltBaseline.xml](eng/SourceBuildPrebuiltBaseline.xml)
- [eng/Version.Details.xml](eng/Version.Details.xml)
- [eng/Versions.props](eng/Versions.props)
- [eng/build-utils.ps1](eng/build-utils.ps1)
- [eng/build.sh](eng/build.sh)
- [eng/common/build.ps1](eng/common/build.ps1)
- [eng/common/build.sh](eng/common/build.sh)
- [eng/common/core-templates/job/source-build.yml](eng/common/core-templates/job/source-build.yml)
- [eng/common/core-templates/steps/source-build.yml](eng/common/core-templates/steps/source-build.yml)
- [eng/common/cross/build-rootfs.sh](eng/common/cross/build-rootfs.sh)
- [eng/common/cross/toolchain.cmake](eng/common/cross/toolchain.cmake)
- [eng/common/generate-locproject.ps1](eng/common/generate-locproject.ps1)
- [eng/common/init-tools-native.ps1](eng/common/init-tools-native.ps1)
- [eng/common/native/init-compiler.sh](eng/common/native/init-compiler.sh)
- [eng/common/post-build/publish-using-darc.ps1](eng/common/post-build/publish-using-darc.ps1)
- [eng/common/sdk-task.ps1](eng/common/sdk-task.ps1)
- [eng/common/sdl/packages.config](eng/common/sdl/packages.config)
- [eng/common/templates/job/job.yml](eng/common/templates/job/job.yml)
- [eng/common/templates/job/onelocbuild.yml](eng/common/templates/job/onelocbuild.yml)
- [eng/common/templates/job/publish-build-assets.yml](eng/common/templates/job/publish-build-assets.yml)
- [eng/common/templates/job/source-build.yml](eng/common/templates/job/source-build.yml)
- [eng/common/templates/job/source-index-stage1.yml](eng/common/templates/job/source-index-stage1.yml)
- [eng/common/templates/jobs/jobs.yml](eng/common/templates/jobs/jobs.yml)
- [eng/common/templates/post-build/common-variables.yml](eng/common/templates/post-build/common-variables.yml)
- [eng/common/templates/post-build/post-build.yml](eng/common/templates/post-build/post-build.yml)
- [eng/common/templates/post-build/setup-maestro-vars.yml](eng/common/templates/post-build/setup-maestro-vars.yml)
- [eng/common/tools.ps1](eng/common/tools.ps1)
- [eng/common/tools.sh](eng/common/tools.sh)
- [eng/release/insert-into-vs.yml](eng/release/insert-into-vs.yml)
- [eng/release/scripts/GetAssemblyVersions.ps1](eng/release/scripts/GetAssemblyVersions.ps1)
- [eng/release/scripts/GetDefaultConfigVersions.ps1](eng/release/scripts/GetDefaultConfigVersions.ps1)
- [eng/release/scripts/GetPublishUrls.ps1](eng/release/scripts/GetPublishUrls.ps1)
- [eng/test-determinism.cmd](eng/test-determinism.cmd)
- [eng/test-determinism.ps1](eng/test-determinism.ps1)
- [global.json](global.json)
- [proto.proj](proto.proj)
- [setup/Swix/Directory.Build.targets](setup/Swix/Directory.Build.targets)
- [tests/AheadOfTime/Trimming/SelfContained_Trimming_Test/SelfContained_Trimming_Test.fsproj](tests/AheadOfTime/Trimming/SelfContained_Trimming_Test/SelfContained_Trimming_Test.fsproj)
- [tests/AheadOfTime/Trimming/StaticLinkedFSharpCore_Trimming_Test/StaticLinkedFSharpCore_Trimming_Test.fsproj](tests/AheadOfTime/Trimming/StaticLinkedFSharpCore_Trimming_Test/StaticLinkedFSharpCore_Trimming_Test.fsproj)
- [tests/AheadOfTime/Trimming/check.ps1](tests/AheadOfTime/Trimming/check.ps1)
- [tests/fsharpqa/Source/KnownFail.txt](tests/fsharpqa/Source/KnownFail.txt)

</details>



This document provides a detailed overview of the build system and dependency management infrastructure used in the F# compiler repository. It explains how the build process works, how dependencies are managed, and how the CI/CD pipeline is configured.

For information about the compiler itself, see [F# Compiler Overview](#1).

## Build System Architecture

The F# repository uses a sophisticated build system based on the .NET Arcade SDK for consistent builds across different environments. The build system orchestrates the entire pipeline from compilation to testing and packaging.

```mermaid
flowchart TD
    subgraph "Entry Points"
        build_cmd["build.cmd (Windows)"]
        build_sh["build.sh (Linux/macOS)"]
    end

    subgraph "Core Build Scripts"
        eng_build_ps1["eng/Build.ps1"]
        eng_build_sh["eng/build.sh"]
    end

    subgraph "Configuration Files"
        global_json["global.json"]
        versions_props["eng/Versions.props"]
        version_details["eng/Version.Details.xml"]
    end

    subgraph "Common Tools"
        common_tools_ps1["eng/common/tools.ps1"]
        common_tools_sh["eng/common/tools.sh"]
        build_utils["eng/build-utils.ps1"]
    end

    build_cmd --> eng_build_ps1
    build_sh --> eng_build_sh
    
    eng_build_ps1 --> common_tools_ps1
    eng_build_ps1 --> build_utils
    eng_build_sh --> common_tools_sh
    
    common_tools_ps1 --> global_json
    common_tools_sh --> global_json
    
    eng_build_ps1 --> versions_props
    eng_build_sh --> versions_props
    eng_build_ps1 --> version_details
    eng_build_sh --> version_details
```

Sources:
- `build.sh`
- `eng/Build.ps1`
- `eng/build.sh`
- `eng/common/tools.ps1`
- `eng/common/tools.sh`
- `eng/build-utils.ps1`
- `global.json`
- `eng/Versions.props`
- `eng/Version.Details.xml`

## Build Process

The F# build process follows a specific sequence of operations to ensure consistent and reliable builds.

```mermaid
flowchart TD
    initTools["Initialize Toolset"]
    restore["Restore Packages"]
    bootstrap["Bootstrap Compiler (Proto)"]
    build["Build Solutions"]
    sign["Sign Assemblies"]
    verify["Verify Versions/Symbols"]
    pack["Create Packages"]
    test["Run Tests"]
    publish["Publish Artifacts"]

    initTools --> restore
    restore --> bootstrap
    bootstrap --> build
    build --> verify
    verify --> sign
    sign --> pack
    pack --> test
    test --> publish
```

Sources:
- `eng/Build.ps1:515-738`
- `eng/build.sh:335-361`

### Entry Points

The build process starts with the appropriate script for your environment:

- **Windows**: `build.cmd`
- **Linux/macOS**: `build.sh`

These entry scripts delegate to the platform-specific build scripts in the `eng` directory.

Sources:
- `build.sh:16`

### Build Arguments

The build scripts accept several arguments to control the build process:

| Argument | Description |
|----------|-------------|
| `--configuration <value>` | Build configuration: Debug or Release |
| `--verbosity <value>` | MSBuild verbosity level |
| `--restore` | Restore dependencies |
| `--build` | Build the solution |
| `--rebuild` | Rebuild the solution |
| `--pack` | Create NuGet packages |
| `--sign` | Sign the binaries |
| `--publish` | Publish build artifacts |
| `--bootstrap` | Force build of bootstrap compiler |
| `--test` | Run tests |
| `--ci` | Indicates running on CI server |
| `--binaryLog` | Enable binary logging |

Sources:
- `eng/Build.ps1:86-142`
- `eng/build.sh:8-44`

### Bootstrap Process

The F# compiler uses a bootstrapping approach where a minimal "Proto" compiler is built first, which is then used to build the full compiler.

The bootstrap compiler is built by:

1. Building tools (fslex, fsyacc)
2. Building a minimal compiler (fsc)
3. Using this to compile the rest of the codebase

Sources:
- `eng/Build.ps1:558-561`
- `proto.proj:18-36`

### Build Targets

The main build targets include:

- **FSharp.sln**: Standard build that includes all F# components
- **VisualFSharp.sln**: Build that includes Visual Studio integration
- **Microsoft.FSharp.Compiler.sln**: Product-only build for compiler components
- **FSharp.Benchmarks.sln**: Used when building benchmarks

Sources:
- `eng/Build.ps1:562-589`
- `eng/build.sh:237-249`

## Dependency Management

The F# repository manages dependencies through multiple mechanisms to ensure consistent versioning across the codebase.

```mermaid
flowchart TD
    subgraph "Dependency Definition Files"
        global_json["global.json"]
        versions_props["eng/Versions.props"]
        version_details["eng/Version.Details.xml"]
    end

    subgraph "Dependency Types"
        sdk["SDK Dependencies"]
        toolset["Toolset Dependencies"]
        product["Product Dependencies"]
        vs["Visual Studio Dependencies"]
        packages["NuGet Packages"]
    end

    global_json --> sdk
    global_json --> toolset
    versions_props --> product
    versions_props --> vs
    versions_props --> packages
    version_details --> product
    version_details --> toolset

    subgraph "Main Toolset Dependencies"
        dotnet["dotnet SDK (9.0.202)"]
        arcade["Arcade SDK (9.0.0-beta.25208.6)"]
        msbuild["MSBuild (17.13.0)"]
        vs_components["VS Components"]
    end

    toolset --> dotnet
    toolset --> arcade
    toolset --> msbuild
    toolset --> vs_components
```

Sources:
- `global.json`
- `eng/Versions.props`
- `eng/Version.Details.xml`

### Global.json Configuration

The `global.json` file defines the primary tooling dependencies:

```json
{
  "sdk": {
    "version": "9.0.202",
    "allowPrerelease": true
  },
  "tools": {
    "dotnet": "9.0.202",
    "vs": {
      "version": "17.8",
      "components": [
        "Microsoft.VisualStudio.Component.FSharp"
      ]
    },
    "xcopy-msbuild": "17.13.0"
  },
  "native-tools": {
    "perl": "5.38.2.2"
  },
  "msbuild-sdks": {
    "Microsoft.DotNet.Arcade.Sdk": "9.0.0-beta.25208.6",
    "Microsoft.DotNet.Helix.Sdk": "8.0.0-beta.23255.2"
  }
}
```

Sources:
- `global.json:1-23`

### Versions.props

The `eng/Versions.props` file defines version numbers for F# components and external dependencies:

- F# language version
- FSharp.Core version
- FSharp.Compiler.Service version
- External dependencies (Roslyn, Visual Studio, MSBuild, etc.)

The file uses properties like:

```xml
<FSMajorVersion>9</FSMajorVersion>
<FSMinorVersion>0</FSMinorVersion>
<FSBuildVersion>300</FSBuildVersion>
<FSRevisionVersion>0</FSRevisionVersion>
```

Sources:
- `eng/Versions.props:11-211`

### Version.Details.xml

The `eng/Version.Details.xml` file specifies detailed dependency information including source repositories, commit SHAs, and version numbers:

```xml
<Dependencies>
  <ProductDependencies>
    <Dependency Name="Microsoft.Build" Version="17.13.24">
      <Uri>https://github.com/dotnet/msbuild</Uri>
      <Sha>7a09d5ee44eb217e9c1ae0bab242c79c70423577</Sha>
    </Dependency>
    <!-- Other dependencies -->
  </ProductDependencies>
  <ToolsetDependencies>
    <Dependency Name="Microsoft.DotNet.Arcade.Sdk" Version="9.0.0-beta.25208.6">
      <Uri>https://github.com/dotnet/arcade</Uri>
      <Sha>aa61e8c20a869bcc994f8b29eb07d927d2bec6f4</Sha>
    </Dependency>
    <!-- Other toolset dependencies -->
  </ToolsetDependencies>
</Dependencies>
```

Sources:
- `eng/Version.Details.xml:1-76`

### NuGet Package References

NuGet package references are centrally managed in `eng/Versions.props` and referenced in project files. This ensures consistent versioning across the codebase. The system supports both direct package references and transitive dependencies.

Sources:
- `eng/Versions.props:86-211`
- `Directory.Build.targets:13-17`

## CI/CD Pipeline

The F# repository uses Azure DevOps for continuous integration and delivery.

```mermaid
flowchart TD
    trigger["Trigger:\n- PR\n- Main\n- Feature/*\n- Release/*"]
    variables["Set Variables:\n- FSharpReleaseBranchName\n- VSInsertionTargetBranchName"]
    
    build_stage["Build Stage"]
    post_build["Post-Build Stage"]
    vs_insertion["VS Insertion Stage"]
    
    subgraph "Build Jobs"
        signed_build["Full Signed Build"]
        one_loc["Localization (conditional)"]
    end
    
    subgraph "Build Steps"
        restore_tools["Restore Internal Tools"]
        ci_build["Run CIBuild.cmd"]
        publish_artifacts["Publish Artifacts"]
        publish_symbols["Publish Symbols"]
        upload_vsts["Upload VSTS Drop"]
    end
    
    trigger --> variables
    variables --> build_stage
    
    build_stage --> one_loc
    build_stage --> signed_build
    
    signed_build --> restore_tools
    restore_tools --> ci_build
    ci_build --> publish_artifacts
    publish_artifacts --> publish_symbols
    publish_symbols --> upload_vsts
    
    signed_build --> post_build
    post_build --> vs_insertion
```

Sources:
- `azure-pipelines.yml:1-241`

### Pipeline Configuration

The Azure Pipelines configuration is defined in `azure-pipelines.yml` and includes:

- **Triggers**: Main branch, feature branches, release branches
- **Variables**: Configuration for release branches and VS insertion
- **Build Stage**: Compiles, tests, and packages the code
- **Post-Build Stage**: Validates and publishes the build artifacts
- **VS Insertion Stage**: Inserts the build into Visual Studio

Sources:
- `azure-pipelines.yml:1-42`
- `azure-pipelines.yml:83-202`
- `azure-pipelines.yml:205-229`
- `azure-pipelines.yml:232-240`

### Build Validation

The CI pipeline performs several validation checks:

- **Binary Verification**: Ensures binaries are correctly signed
- **Assembly Version Checks**: Verifies assembly versions match expected values
- **Test Execution**: Runs unit tests, integration tests, and other test suites
- **Package Validation**: Verifies NuGet packages are correctly formed

Sources:
- `eng/Build.ps1:590-596`
- `azure-pipelines.yml:151-158`

### VS Insertion Process

The F# repository has a specific process for inserting builds into Visual Studio:

1. Build artifacts are uploaded to VSTS Drop
2. A VS insertion PR is created
3. The PR is automatically completed based on configuration

This is controlled through the `eng/release/insert-into-vs.yml` template.

Sources:
- `azure-pipelines.yml:232-240`
- `eng/release/insert-into-vs.yml:1-77`

## Build System Extension Points

The build system provides several extension points for customization:

1. **Directory.Build.props/targets**: Global properties and targets for all projects
2. **Custom MSBuild Targets**: Additional build targets in the `eng` directory
3. **Build Command Arguments**: Command-line arguments for controlling the build

Sources:
- `Directory.Build.props:1-97`
- `Directory.Build.targets:1-43`
- `eng/Build.ps1:17-76`

## Source-Only and Product Builds

The F# repository supports special build modes:

1. **Source-Only Build**: Used when building as part of the .NET source build
2. **Product Build**: Used when building as part of the full .NET product

These modes are controlled by the `--sourceBuild` and `--productBuild` arguments and affect which components are built and how they're configured.

Sources:
- `eng/build.sh:166-172`
- `eng/Build.ps1:71-72`
- `eng/DotNetBuild.props:1-36`

## Build Artifacts

The build process produces several types of artifacts:

| Artifact Type | Description | Location |
|---------------|-------------|----------|
| Binaries | Compiled assemblies | `artifacts/bin/` |
| Packages | NuGet packages | `artifacts/packages/` |
| VSSetup | Visual Studio integration components | `artifacts/VSSetup/` |
| Symbols | Debug symbols | `artifacts/SymStore/` |
| Logs | Build logs | `artifacts/log/` |

Sources:
- `azure-pipelines.yml:159-190`
- `eng/Build.ps1:30-34`

## Common Build Scenarios

### Local Development Build

For local development, the simplest approach is:

Windows:
```
build.cmd -restore -build
```

Linux/macOS:
```
./build.sh --restore --build
```

Sources:
- `build.sh:16`

### Full Build with Tests

To run a full build with tests:

Windows:
```
build.cmd -restore -build -test
```

Linux/macOS:
```
./build.sh --restore --build --test
```

Sources:
- `eng/Build.ps1:159-185`
- `eng/build.sh:337-345`

### Creating NuGet Packages

To create NuGet packages:

Windows:
```
build.cmd -restore -build -pack
```

Linux/macOS:
```
./build.sh --restore --build --pack
```

Sources:
- `eng/Build.ps1:30-31`
- `eng/build.sh:130-132`

## Conclusion

The F# compiler repository uses a sophisticated build system that leverages the .NET Arcade SDK for consistent builds. The dependency management approach ensures that all dependencies are explicitly versioned and tracked. The CI/CD pipeline automates building, testing, and publishing the F# compiler and related tools.

For more information about the F# compiler architecture, see [F# Compiler Core Architecture](#3).

---

# Page: Build Process and Scripts

# Build Process and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVGUIDE.md](DEVGUIDE.md)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Build.targets](Directory.Build.targets)
- [FSharpTests.Directory.Build.props](FSharpTests.Directory.Build.props)
- [INTERNAL.md](INTERNAL.md)
- [README.md](README.md)
- [TESTGUIDE.md](TESTGUIDE.md)
- [azure-pipelines.yml](azure-pipelines.yml)
- [eng/Build.ps1](eng/Build.ps1)
- [eng/DotNetBuild.props](eng/DotNetBuild.props)
- [eng/SourceBuildPrebuiltBaseline.xml](eng/SourceBuildPrebuiltBaseline.xml)
- [eng/Versions.props](eng/Versions.props)
- [eng/build-utils.ps1](eng/build-utils.ps1)
- [eng/build.sh](eng/build.sh)
- [eng/common/core-templates/job/job.yml](eng/common/core-templates/job/job.yml)
- [eng/common/core-templates/job/source-build.yml](eng/common/core-templates/job/source-build.yml)
- [eng/common/core-templates/steps/generate-sbom.yml](eng/common/core-templates/steps/generate-sbom.yml)
- [eng/common/core-templates/steps/get-delegation-sas.yml](eng/common/core-templates/steps/get-delegation-sas.yml)
- [eng/common/core-templates/steps/source-build.yml](eng/common/core-templates/steps/source-build.yml)
- [eng/common/generate-sbom-prep.ps1](eng/common/generate-sbom-prep.ps1)
- [eng/common/generate-sbom-prep.sh](eng/common/generate-sbom-prep.sh)
- [eng/common/internal/Tools.csproj](eng/common/internal/Tools.csproj)
- [eng/common/templates-official/job/job.yml](eng/common/templates-official/job/job.yml)
- [eng/common/templates/steps/generate-sbom.yml](eng/common/templates/steps/generate-sbom.yml)
- [eng/release/insert-into-vs.yml](eng/release/insert-into-vs.yml)
- [eng/release/scripts/GetAssemblyVersions.ps1](eng/release/scripts/GetAssemblyVersions.ps1)
- [eng/release/scripts/GetDefaultConfigVersions.ps1](eng/release/scripts/GetDefaultConfigVersions.ps1)
- [eng/release/scripts/GetPublishUrls.ps1](eng/release/scripts/GetPublishUrls.ps1)
- [eng/test-determinism.cmd](eng/test-determinism.cmd)
- [eng/test-determinism.ps1](eng/test-determinism.ps1)
- [proto.proj](proto.proj)
- [setup/Swix/Directory.Build.targets](setup/Swix/Directory.Build.targets)
- [src/Compiler/Driver/CreateILModule.fs](src/Compiler/Driver/CreateILModule.fs)
- [tests/AheadOfTime/Trimming/SelfContained_Trimming_Test/SelfContained_Trimming_Test.fsproj](tests/AheadOfTime/Trimming/SelfContained_Trimming_Test/SelfContained_Trimming_Test.fsproj)
- [tests/AheadOfTime/Trimming/StaticLinkedFSharpCore_Trimming_Test/StaticLinkedFSharpCore_Trimming_Test.fsproj](tests/AheadOfTime/Trimming/StaticLinkedFSharpCore_Trimming_Test/StaticLinkedFSharpCore_Trimming_Test.fsproj)
- [tests/AheadOfTime/Trimming/check.ps1](tests/AheadOfTime/Trimming/check.ps1)
- [tests/fsharpqa/run.fsharpqa.test.fsx](tests/fsharpqa/run.fsharpqa.test.fsx)
- [tests/fsharpqa/testenv/bin/.gitignore](tests/fsharpqa/testenv/bin/.gitignore)

</details>



This document details the build system and scripts used in the F# compiler repository. It explains how to build the F# compiler from source, describes the key build scripts, and outlines the overall build process. For information on dependency management, see [Toolset Initialization](#2.2).

## Overview of the Build System

The F# compiler repository uses a sophisticated build system that incorporates bootstrapping, multiple build configurations, and cross-platform support. The build process is orchestrated through a set of scripts that handle various aspects like compilation, testing, packaging, and signing.

```mermaid
flowchart TD
    subgraph "Entry Points"
        BuildCmd["build.cmd\n(Windows)"]
        BuildSh["build.sh\n(Linux/macOS)"]
    end

    subgraph "Core Build Scripts"
        BuildPs["eng/Build.ps1\n(Windows)"]
        BuildShell["eng/build.sh\n(Linux/macOS)"]
    end

    subgraph "Build Utils"
        BuildUtils["eng/build-utils.ps1"]
        CommonTools["eng/common/tools.ps1"]
    end

    subgraph "Bootstrap Process"
        ProtoProj["proto.proj"]
        Bootstrap["Bootstrap Compiler"]
    end

    subgraph "Main Build"
        FSharpSln["FSharp.sln"]
        VsFSharpSln["VisualFSharp.sln"]
        CompilerSln["Microsoft.FSharp.Compiler.sln"]
    end

    BuildCmd --> BuildPs
    BuildSh --> BuildShell
    BuildPs --> BuildUtils
    BuildPs --> CommonTools
    BuildPs --> ProtoProj
    ProtoProj --> Bootstrap
    Bootstrap --> FSharpSln
    Bootstrap --> VsFSharpSln
    Bootstrap --> CompilerSln
```

Sources: [build.cmd](), [build.sh](), [eng/Build.ps1](), [eng/build.sh](), [eng/build-utils.ps1](), [proto.proj]()

## Command-Line Build Scripts

### Windows (PowerShell)

On Windows, the primary entry point is `build.cmd`, which forwards to `eng/Build.ps1`. This script accepts numerous parameters to control the build process.

The most common build command is:

```
build.cmd
```

For building without Visual Studio dependency:

```
build.cmd -noVisualStudio
```

### Linux/macOS (Bash)

On Linux or macOS, the primary entry point is `build.sh`, which forwards to `eng/build.sh`.

The most common build command is:

```
./build.sh
```

Sources: [README.md:12-37](), [DEVGUIDE.md:54-103](), [eng/Build.ps1:1-26](), [eng/build.sh:1-44]()

## Build Phases and Parameters

The build system is organized into several phases that can be executed independently or together.

```mermaid
flowchart LR
    subgraph "Build Phases"
        direction TB
        Restore["Restore\n(-restore)"]
        Build["Build\n(-build)"]
        Sign["Sign\n(-sign)"]
        Pack["Pack\n(-pack)"]
        Test["Test\n(-testDesktop, -testCoreClr, etc.)"]
        Publish["Publish\n(-publish)"]
    end

    Restore --> Build --> Sign --> Pack --> Test --> Publish
```

### Common Arguments

| Argument | Description |
|----------|-------------|
| `-configuration <value>` | Build configuration: 'Debug' or 'Release' (default: 'Debug') |
| `-verbosity <value>` | MSBuild verbosity level |
| `-restore` | Restore packages |
| `-build` | Build the solution |
| `-pack` | Create NuGet packages |
| `-sign` | Sign the binaries |
| `-publish` | Publish artifacts |
| `-bootstrap` | Force building a bootstrap compiler |
| `-binaryLog` | Enable binary logging |
| `-noVisualStudio` | Build without Visual Studio dependency |

Sources: [eng/Build.ps1:86-142](), [eng/build.sh:10-43]()

## Bootstrapping Process

The F# compiler build uses a bootstrapping process where a "bootstrap" or "proto" compiler is built first, which is then used to build the actual compiler.

```mermaid
flowchart TD
    subgraph "Bootstrap Process"
        Proto["Proto Build\n(eng/Build.ps1 -bootstrap)"]
        Bootstrap["Bootstrap Compiler\n(artifacts/Bootstrap)"]
        CoreTools["FsLex and FsYacc\n(Language Tools)"]
    end

    subgraph "Main Build"
        FSharpCore["FSharp.Core"]
        Compiler["F# Compiler"]
        Packages["NuGet Packages"]
    end

    Proto --> Bootstrap
    Proto --> CoreTools
    Bootstrap --> FSharpCore
    Bootstrap --> Compiler
    FSharpCore --> Packages
    Compiler --> Packages
```

The bootstrap compiler is built with:

```
build.cmd -bootstrap
```

or on Linux/macOS:

```
./build.sh --bootstrap
```

The bootstrap is stored in `artifacts/Bootstrap` and includes the compiler (`fsc`) and essential tools like `fslex` and `fsyacc` for lexing and parsing.

Sources: [eng/Build.ps1:228-254](), [eng/build-utils.ps1:228-254](), [proto.proj:1-38](), [DEVGUIDE.md:125-140]()

## Test Execution

The build system includes comprehensive testing capabilities with various test categories.

```mermaid
flowchart TD
    subgraph "Test Categories"
        Desktop["Desktop Tests\n(-testDesktop)"]
        CoreClr["CoreCLR Tests\n(-testCoreClr)"]
        Cambridge["Cambridge Tests\n(-testCambridge)"]
        FSharpQA["FSharpQA Tests\n(-testFSharpQA)"]
        FSharpCore["FSharpCore Tests\n(-testFSharpCore)"]
        VS["Visual Studio Tests\n(-testVs)"]
        All["All Tests\n(-testAll)"]
    end

    All --> Desktop
    All --> CoreClr
    All --> Cambridge
    All --> FSharpQA
    All --> FSharpCore
    All --> VS
```

### Common Test Commands

```
build.cmd -testDesktop
build.cmd -testCoreClr
build.cmd -testAll
```

For Linux/macOS:

```
./build.sh --testcoreclr
```

Sources: [TESTGUIDE.md:12-75](), [eng/Build.ps1:606-677](), [eng/build.sh:196-231]()

## Building Solutions

The repository contains several solution files for different purposes:

1. `FSharp.sln` - Core compiler and library (minimal solution, no Visual Studio integration)
2. `VisualFSharp.sln` - Complete solution including Visual Studio integration
3. `Microsoft.FSharp.Compiler.sln` - Compiler-specific solution used for packaging

The solution to build depends on your needs:

```
build.cmd               # Builds VisualFSharp.sln by default
build.cmd -noVisualStudio  # Builds FSharp.sln
```

In product build mode (for official releases), only the compiler solution is built:

```
build.cmd -productBuild
```

Sources: [README.md:26-27](), [eng/Build.ps1:564-589](), [eng/build.sh:233-319]()

## Configuration and Version Management

Version numbers and package dependencies are managed in `eng/Versions.props`. This file defines:

- F# language version
- FSharp.Core version
- FSharp.Compiler.Service version
- Visual Studio integration version
- Dependencies on external packages

Key version properties:

```
FSMajorVersion         # Major version of F#
FSMinorVersion         # Minor version of F#
FSBuildVersion         # Build version number
FSCorePackageVersionValue # FSharp.Core package version
```

Sources: [eng/Versions.props:1-212](), [Directory.Build.props:1-98](), [Directory.Build.targets:1-49]()

## Continuous Integration

The repository uses Azure DevOps Pipelines for continuous integration, defined in `azure-pipelines.yml`. The CI process includes:

1. Building the compiler
2. Running tests
3. Creating NuGet packages
4. Signing binaries (for official builds)
5. Publishing artifacts
6. Visual Studio insertion (for official builds)

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        BuildJob["Build Job"]
        SignJob["Sign Job"]
        TestJob["Test Job"]
        PublishJob["Publish Job"]
        InsertJob["VS Insertion Job"]
    end

    BuildJob --> SignJob --> TestJob --> PublishJob --> InsertJob
```

Sources: [azure-pipelines.yml:1-241](), [eng/release/insert-into-vs.yml:1-78]()

## Special Build Modes

### Source-Build Mode

For certain environments, particularly in the .NET source-build ecosystem, a special source-build mode is available:

```
./build.sh --source-build
```

This mode ensures the build can be completed without relying on pre-built binaries.

### Product Build Mode

For official product builds:

```
build.cmd -productBuild
```

This mode focuses on building only the compiler components needed for product distribution.

Sources: [eng/build.sh:166-169](), [eng/DotNetBuild.props:1-37]()

## Advanced Build Customization

For advanced scenarios, you can pass MSBuild properties directly:

```
build.cmd /p:PropertyName=Value
```

You can also create a `Directory.Build.props.user` file in the repository root to customize your local build settings.

Sources: [Directory.Build.props:45](), [eng/Build.ps1:250-256]()

## Common Build Workflows

### Local Development

```
# Simple build for local development
build.cmd

# Build and run tests
build.cmd -test -c Release

# Build without Visual Studio components
build.cmd -noVisualStudio
```

### Testing Changes

```
# Build and test specific components
build.cmd -testCompiler
build.cmd -testFSharpCore

# Run all tests
build.cmd -testAll -c Release
```

Sources: [DEVGUIDE.md:54-103](), [TESTGUIDE.md:14-75]()

---

# Page: Toolset Initialization

# Toolset Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eng/Version.Details.xml](eng/Version.Details.xml)
- [eng/common/build.ps1](eng/common/build.ps1)
- [eng/common/build.sh](eng/common/build.sh)
- [eng/common/cross/build-rootfs.sh](eng/common/cross/build-rootfs.sh)
- [eng/common/cross/toolchain.cmake](eng/common/cross/toolchain.cmake)
- [eng/common/generate-locproject.ps1](eng/common/generate-locproject.ps1)
- [eng/common/init-tools-native.ps1](eng/common/init-tools-native.ps1)
- [eng/common/native/init-compiler.sh](eng/common/native/init-compiler.sh)
- [eng/common/post-build/publish-using-darc.ps1](eng/common/post-build/publish-using-darc.ps1)
- [eng/common/sdk-task.ps1](eng/common/sdk-task.ps1)
- [eng/common/sdl/packages.config](eng/common/sdl/packages.config)
- [eng/common/templates/job/job.yml](eng/common/templates/job/job.yml)
- [eng/common/templates/job/onelocbuild.yml](eng/common/templates/job/onelocbuild.yml)
- [eng/common/templates/job/publish-build-assets.yml](eng/common/templates/job/publish-build-assets.yml)
- [eng/common/templates/job/source-build.yml](eng/common/templates/job/source-build.yml)
- [eng/common/templates/job/source-index-stage1.yml](eng/common/templates/job/source-index-stage1.yml)
- [eng/common/templates/jobs/jobs.yml](eng/common/templates/jobs/jobs.yml)
- [eng/common/templates/post-build/common-variables.yml](eng/common/templates/post-build/common-variables.yml)
- [eng/common/templates/post-build/post-build.yml](eng/common/templates/post-build/post-build.yml)
- [eng/common/templates/post-build/setup-maestro-vars.yml](eng/common/templates/post-build/setup-maestro-vars.yml)
- [eng/common/tools.ps1](eng/common/tools.ps1)
- [eng/common/tools.sh](eng/common/tools.sh)
- [global.json](global.json)

</details>



This document explains how the toolset is initialized in the F# compiler repository, including resolving and setting up the correct SDK versions, MSBuild, and other dependencies needed for building the F# compiler and related components. This initialization process ensures consistent build environments across development machines and CI systems.

## Key Components

The toolset initialization process revolves around several key configuration files and scripts that work together to establish the build environment.

```mermaid
graph TB
    GlobalJson["global.json"]
    VersionDetails["Version.Details.xml"]
    ToolsPS["tools.ps1"]
    ToolsSH["tools.sh"]
    
    GlobalJson --> |"Defines Required Tools"| ToolsPS
    GlobalJson --> |"Defines Required Tools"| ToolsSH
    VersionDetails --> |"Defines Tool Versions"| ToolsPS
    VersionDetails --> |"Defines Tool Versions"| ToolsSH
    
    ToolsPS --> |"Windows"| InitDotNet["Initialize .NET SDK"]
    ToolsSH --> |"Unix"| InitDotNet
    
    ToolsPS --> |"Windows"| InitMSBuild["Initialize MSBuild"]
    ToolsSH --> |"Unix"| InitMSBuild
    
    InitDotNet --> InitToolset["Initialize Arcade Toolset"]
    InitMSBuild --> InitToolset
    
    InitToolset --> BuildReady["Ready for Build"]
```

Sources: [global.json:1-23](), [eng/Version.Details.xml:1-76](), [eng/common/tools.ps1:1-100](), [eng/common/tools.sh:1-100]()

## Configuration Files

The toolset initialization process relies on two main configuration files:

### 1. Global.json

The `global.json` file at the root of the repository specifies the required SDK versions, tools, and MSBuild SDKs:

```json
{
  "sdk": {
    "version": "9.0.202",
    "allowPrerelease": true
  },
  "tools": {
    "dotnet": "9.0.202",
    "vs": {
      "version": "17.8",
      "components": [
        "Microsoft.VisualStudio.Component.FSharp"
      ]
    },
    "xcopy-msbuild": "17.13.0"
  },
  "native-tools": {
    "perl": "5.38.2.2"
  },
  "msbuild-sdks": {
    "Microsoft.DotNet.Arcade.Sdk": "9.0.0-beta.25208.6",
    "Microsoft.DotNet.Helix.Sdk": "8.0.0-beta.23255.2"
  }
}
```

This file defines:
- The required .NET SDK version (9.0.202)
- Visual Studio version (17.8) and required components
- MSBuild version for xcopy installation (17.13.0)
- Native tools (Perl 5.38.2.2)
- MSBuild SDK versions for build infrastructure

Sources: [global.json:1-23]()

### 2. Version.Details.xml

The `Version.Details.xml` file in the `eng` directory defines external dependencies and their exact versions:

```xml
<Dependencies>
  <ProductDependencies>
    <Dependency Name="Microsoft.Build" Version="17.13.24">
      <Uri>https://github.com/dotnet/msbuild</Uri>
      <Sha>7a09d5ee44eb217e9c1ae0bab242c79c70423577</Sha>
    </Dependency>
    <!-- Other product dependencies -->
  </ProductDependencies>
  <ToolsetDependencies>
    <Dependency Name="Microsoft.DotNet.Arcade.Sdk" Version="9.0.0-beta.25208.6">
      <Uri>https://github.com/dotnet/arcade</Uri>
      <Sha>aa61e8c20a869bcc994f8b29eb07d927d2bec6f4</Sha>
    </Dependency>
    <!-- Other toolset dependencies -->
  </ToolsetDependencies>
</Dependencies>
```

This file ensures precise versioning of dependencies for reproducible builds.

Sources: [eng/Version.Details.xml:1-76]()

## Initialization Process

The toolset initialization process follows these main steps:

```mermaid
flowchart TD
    Start["Build Script Start"] --> ReadGlobalJson["Read global.json"]
    ReadGlobalJson --> InitDotNetCli["Initialize .NET CLI"]
    InitDotNetCli --> CheckSDK{"Required SDK\nInstalled?"}
    CheckSDK -- "No" --> InstallSDK["Download and Install SDK"]
    CheckSDK -- "Yes" --> SetupEnv["Set Up Environment Variables"]
    InstallSDK --> SetupEnv
    SetupEnv --> InitMSBuild["Initialize MSBuild Engine"]
    InitMSBuild --> InitBuildTool["Initialize Build Tool"]
    InitBuildTool --> InitToolset["Initialize Arcade Toolset"]
    InitToolset --> Ready["Toolset Ready for Build"]
```

Sources: [eng/common/tools.ps1:156-234](), [eng/common/tools.ps1:579-630](), [eng/common/tools.ps1:688-731]()

### 1. .NET SDK Resolution and Installation

The initialization process first ensures the correct .NET SDK is available:

```mermaid
flowchart TD
    Start["InitializeDotNetCli"] --> ReadGlobalJson["Read SDK version from global.json"]
    ReadGlobalJson --> CheckEnvVar{"DOTNET_INSTALL_DIR\nset?"}
    CheckEnvVar -- "Yes" --> CheckSDKInDir{"Contains required\nSDK version?"}
    CheckSDKInDir -- "Yes" --> UseFromEnv["Use SDK from DOTNET_INSTALL_DIR"]
    CheckSDKInDir -- "No" --> UseRepoLocal["Use repo local .dotnet dir"]
    CheckEnvVar -- "No" --> CheckInstalled{"SDK already on PATH?"}
    CheckInstalled -- "Yes" --> UseFromPath["Use SDK from PATH"]
    CheckInstalled -- "No" --> UseRepoLocal
    UseRepoLocal --> CheckLocal{"SDK already\nin local dir?"}
    CheckLocal -- "No" --> InstallSDK["Download and install SDK"]
    CheckLocal -- "Yes" --> ConfigureEnv["Configure environment"]
    InstallSDK --> ConfigureEnv
    UseFromEnv --> ConfigureEnv
    UseFromPath --> ConfigureEnv
    ConfigureEnv --> AddToPATH["Add dotnet to PATH"]
    AddToPATH --> DisableML["Disable multilevel lookup"]
    DisableML --> Ready["SDK Ready"]
```

The key function for this is `InitializeDotNetCli` in `tools.ps1` and `tools.sh`. It performs the following steps:

1. Reads the SDK version from `global.json`
2. Checks if a matching SDK is already installed and available on PATH
3. Checks if `DOTNET_INSTALL_DIR` is set and has the required SDK version
4. If necessary, downloads and installs the SDK to the repo's local `.dotnet` directory
5. Sets environment variables and adds the SDK to PATH

Sources: [eng/common/tools.ps1:157-234](), [eng/common/tools.sh:107-170]()

### 2. MSBuild Engine Initialization

For Windows builds, the toolset initialization process locates or installs the appropriate MSBuild engine:

```mermaid
flowchart TD
    Start["InitializeVisualStudioMSBuild"] --> CheckVSEnv{"VS Command Prompt\nenvironment active?"}
    CheckVSEnv -- "Yes" --> CheckVSVersion{"VS version compatible?"}
    CheckVSVersion -- "Yes" --> UseVSFromEnv["Use MSBuild from VS environment"]
    CheckVSVersion -- "No" --> Error1["Error: Incompatible VS version"]
    CheckVSEnv -- "No" --> LocateVS["Locate compatible VS installation"]
    LocateVS --> VSFound{"VS Found?"}
    VSFound -- "Yes" --> UseFoundVS["Use MSBuild from VS installation"]
    VSFound -- "No" --> CheckXCopy{"xcopy-msbuild defined\nin global.json?"}
    CheckXCopy -- "Yes" --> InitXCopy["Initialize xcopy MSBuild"]
    CheckXCopy -- "No" --> Error2["Error: No compatible MSBuild found"]
    InitXCopy --> SetMSBuildExe["Set MSBuild executable path"]
    UseVSFromEnv --> SetMSBuildExe
    UseFoundVS --> SetMSBuildExe
    SetMSBuildExe --> Ready["MSBuild Ready"]
```

The preference order for MSBuild is:
1. MSBuild from an active VS command prompt
2. MSBuild from a compatible VS installation
3. xcopy-msbuild downloaded from NuGet

Sources: [eng/common/tools.ps1:371-470]()

### 3. Build Tool Initialization

After resolving .NET SDK and MSBuild, the process initializes the appropriate build tool:

```mermaid
flowchart TD
    Start["InitializeBuildTool"] --> CheckEngine{"msbuildEngine parameter?"}
    CheckEngine -- "not specified" --> GetDefault["GetDefaultMSBuildEngine"]
    GetDefault --> CheckGlobalJson{"global.json tools?"}
    CheckGlobalJson -- "vs" --> UseVS["Use VS MSBuild engine"]
    CheckGlobalJson -- "dotnet" --> UseDotNet["Use dotnet MSBuild engine"]
    CheckGlobalJson -- "neither" --> Error["Error: No build engine specified"]
    CheckEngine -- "dotnet" --> InitDotNetCli["Initialize .NET CLI"]
    CheckEngine -- "vs" --> InitVSMSBuild["Initialize VS MSBuild"]
    InitDotNetCli --> SetBuildTool["Set build tool properties"]
    InitVSMSBuild --> SetBuildTool 
    UseVS --> InitVSMSBuild
    UseDotNet --> InitDotNetCli
    SetBuildTool --> Ready["Build Tool Ready"]
```

The `InitializeBuildTool` function chooses between two build engines:
- `dotnet` MSBuild engine for cross-platform builds
- Visual Studio MSBuild engine for Windows builds requiring VS features

Sources: [eng/common/tools.ps1:579-630](), [eng/common/tools.sh:332-347]()

### 4. Arcade Toolset Initialization

Finally, the process initializes the Microsoft.DotNet.Arcade.Sdk toolset:

```mermaid
flowchart TD
    Start["InitializeToolset"] --> CheckEnvVar{"_InitializeToolset\nenvironment variable set?"}
    CheckEnvVar -- "Yes" --> UseEnvVar["Use environment variable value"]
    CheckEnvVar -- "No" --> CheckCache{"Toolset already cached?"}
    CheckCache -- "Yes" --> ValidCache{"Cache valid?"}
    ValidCache -- "Yes" --> UseCached["Use cached toolset"]
    ValidCache -- "No" --> RestoreToolset["Restore toolset"]
    CheckCache -- "No" --> RestoreToolset
    RestoreToolset --> GetNuGetCache["Get NuGet cache path"]
    GetNuGetCache --> InitBuildTool["Initialize build tool"]
    InitBuildTool --> CreateProject["Create restore.proj"]
    CreateProject --> RunMSBuild["Run MSBuild to restore toolset"]
    RunMSBuild --> WriteLocation["Write toolset location to cache"]
    WriteLocation --> VerifyPath["Verify toolset path"]
    VerifyPath --> Ready["Toolset Ready"]
    UseEnvVar --> Ready
    UseCached --> Ready
```

The Arcade SDK toolset provides common build infrastructure, targets, and tasks for .NET repositories. It ensures consistent build processes across the .NET ecosystem.

Sources: [eng/common/tools.ps1:688-731](), [eng/common/tools.sh:379-424]()

## Native Tools Initialization

Besides .NET tools, the build process may require native tools specified in `global.json`:

```mermaid
flowchart TD
    Start["InitializeNativeTools"] --> ReadGlobalJson["Read native-tools from global.json"]
    ReadGlobalJson --> ToolsSpecified{"Native tools\nspecified?"}
    ToolsSpecified -- "No" --> Skip["Skip native tools initialization"]
    ToolsSpecified -- "Yes" --> DisableCheck{"Initialization\ndisabled?"}
    DisableCheck -- "Yes" --> Skip
    DisableCheck -- "No" --> CheckCI{"Running on CI?"}
    CheckCI -- "Yes" --> SetToolsDir["Set tools directory"]
    CheckCI -- "No" --> CheckPathPromotion{"Path promotion?"}
    CheckPathPromotion -- "Yes" --> EnablePathPromotion["Enable path promotion"]
    CheckPathPromotion -- "No" --> RunInitScript["Run init-tools-native script"]
    SetToolsDir --> RunInitScript
    EnablePathPromotion --> RunInitScript
    RunInitScript --> Ready["Native Tools Ready"]
    Skip --> Ready
```

Native tools (like Perl) are installed or promoted to the PATH based on settings in `global.json`.

Sources: [eng/common/tools.ps1:668-682](), [eng/common/tools.sh:365-377](), [eng/common/init-tools-native.ps1:40-198]()

## CI Environment Configuration

In continuous integration environments, the toolset initialization process applies special settings:

| Setting | CI Value | Development Value | Purpose |
|---------|----------|-------------------|---------|
| Binary Log | Enabled | Optional | Detailed build logging for debugging |
| Node Reuse | Disabled | Enabled | Prevents locking issues in CI pipelines |
| NuGet Cache | Repository-local | Global | Isolated package caching |
| Telemetry | Disabled | Enabled | Disables telemetry in CI builds |

Sources: [eng/common/tools.ps1:4-14](), [eng/common/tools.sh:6-16]()

## Cross-Platform Considerations

The toolset initialization process works across different platforms with platform-specific implementations:

- **Windows**: Uses PowerShell scripts (`tools.ps1`)
- **Unix-based systems**: Uses Bash scripts (`tools.sh`)

Both implementations follow the same logical flow but use platform-appropriate methods for installing and configuring tools.

For cross-platform compilation, additional toolchain configuration is managed through:
- `eng/common/cross/build-rootfs.sh` for setting up cross-compilation root filesystem
- `eng/common/cross/toolchain.cmake` for CMake toolchain configuration

Sources: [eng/common/cross/build-rootfs.sh:1-50](), [eng/common/cross/toolchain.cmake:1-50]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| SDK version not found | Required .NET SDK not installed | Let the scripts install it or manually install the version specified in global.json |
| MSBuild not found | Compatible Visual Studio not installed | Install the required VS version or let scripts download xcopy-msbuild |
| Build fails with cryptic errors | Missing dependencies | Ensure initialization completes successfully before building |
| Permission denied errors on Unix | Scripts don't have execute permission | Run `chmod +x *.sh` on script files |

## Conclusion

The toolset initialization process establishes a consistent build environment by:

1. Reading configuration from `global.json` and `Version.Details.xml`
2. Resolving and installing the required .NET SDK version
3. Setting up MSBuild (from Visual Studio or xcopy-msbuild)
4. Initializing the Arcade toolset for common build infrastructure
5. Installing or locating required native tools

This process ensures that all developers and CI builds use consistent versions of build tools, reducing "works on my machine" issues and enabling reproducible builds.

---

# Page: F# Compiler Core Architecture

# F# Compiler Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-notes/.FSharp.Compiler.Service/9.0.100.md](docs/release-notes/.FSharp.Compiler.Service/9.0.100.md)
- [docs/release-notes/.FSharp.Compiler.Service/9.0.200.md](docs/release-notes/.FSharp.Compiler.Service/9.0.200.md)
- [docs/release-notes/.FSharp.Compiler.Service/9.0.300.md](docs/release-notes/.FSharp.Compiler.Service/9.0.300.md)
- [src/Compiler/AbstractIL/il.fs](src/Compiler/AbstractIL/il.fs)
- [src/Compiler/AbstractIL/il.fsi](src/Compiler/AbstractIL/il.fsi)
- [src/Compiler/AbstractIL/ilmorph.fs](src/Compiler/AbstractIL/ilmorph.fs)
- [src/Compiler/AbstractIL/ilread.fs](src/Compiler/AbstractIL/ilread.fs)
- [src/Compiler/AbstractIL/ilreflect.fs](src/Compiler/AbstractIL/ilreflect.fs)
- [src/Compiler/Checking/CheckDeclarations.fs](src/Compiler/Checking/CheckDeclarations.fs)
- [src/Compiler/Checking/ConstraintSolver.fs](src/Compiler/Checking/ConstraintSolver.fs)
- [src/Compiler/Checking/Expressions/CheckExpressions.fs](src/Compiler/Checking/Expressions/CheckExpressions.fs)
- [src/Compiler/Checking/Expressions/CheckExpressionsOps.fs](src/Compiler/Checking/Expressions/CheckExpressionsOps.fs)
- [src/Compiler/Checking/NicePrint.fs](src/Compiler/Checking/NicePrint.fs)
- [src/Compiler/Checking/PostInferenceChecks.fs](src/Compiler/Checking/PostInferenceChecks.fs)
- [src/Compiler/Checking/TypeHierarchy.fs](src/Compiler/Checking/TypeHierarchy.fs)
- [src/Compiler/Checking/TypeRelations.fs](src/Compiler/Checking/TypeRelations.fs)
- [src/Compiler/Checking/import.fs](src/Compiler/Checking/import.fs)
- [src/Compiler/Checking/import.fsi](src/Compiler/Checking/import.fsi)
- [src/Compiler/CodeGen/EraseClosures.fs](src/Compiler/CodeGen/EraseClosures.fs)
- [src/Compiler/CodeGen/EraseUnions.fs](src/Compiler/CodeGen/EraseUnions.fs)
- [src/Compiler/CodeGen/IlxGen.fs](src/Compiler/CodeGen/IlxGen.fs)
- [src/Compiler/Driver/CompilerImports.fs](src/Compiler/Driver/CompilerImports.fs)
- [src/Compiler/Driver/StaticLinking.fs](src/Compiler/Driver/StaticLinking.fs)
- [src/Compiler/Optimize/Optimizer.fs](src/Compiler/Optimize/Optimizer.fs)
- [src/Compiler/Service/BackgroundCompiler.fs](src/Compiler/Service/BackgroundCompiler.fs)
- [src/Compiler/Service/ServiceParseTreeWalk.fs](src/Compiler/Service/ServiceParseTreeWalk.fs)
- [src/Compiler/Service/ServiceParsedInputOps.fs](src/Compiler/Service/ServiceParsedInputOps.fs)
- [src/Compiler/Service/TransparentCompiler.fs](src/Compiler/Service/TransparentCompiler.fs)
- [src/Compiler/Symbols/Symbols.fs](src/Compiler/Symbols/Symbols.fs)
- [src/Compiler/Symbols/Symbols.fsi](src/Compiler/Symbols/Symbols.fsi)
- [src/Compiler/SyntaxTree/SyntaxTree.fs](src/Compiler/SyntaxTree/SyntaxTree.fs)
- [src/Compiler/SyntaxTree/SyntaxTree.fsi](src/Compiler/SyntaxTree/SyntaxTree.fsi)
- [src/Compiler/SyntaxTree/SyntaxTrivia.fs](src/Compiler/SyntaxTree/SyntaxTrivia.fs)
- [src/Compiler/SyntaxTree/SyntaxTrivia.fsi](src/Compiler/SyntaxTree/SyntaxTrivia.fsi)
- [src/Compiler/TypedTree/TypedTree.fs](src/Compiler/TypedTree/TypedTree.fs)
- [src/Compiler/TypedTree/TypedTree.fsi](src/Compiler/TypedTree/TypedTree.fsi)
- [src/Compiler/TypedTree/TypedTreeOps.fs](src/Compiler/TypedTree/TypedTreeOps.fs)
- [src/Compiler/TypedTree/TypedTreeOps.fsi](src/Compiler/TypedTree/TypedTreeOps.fsi)
- [src/Compiler/TypedTree/TypedTreePickle.fs](src/Compiler/TypedTree/TypedTreePickle.fs)
- [src/Compiler/Utilities/Cancellable.fs](src/Compiler/Utilities/Cancellable.fs)
- [src/Compiler/Utilities/Cancellable.fsi](src/Compiler/Utilities/Cancellable.fsi)
- [src/Compiler/Utilities/range.fs](src/Compiler/Utilities/range.fs)
- [src/Compiler/pars.fsy](src/Compiler/pars.fsy)
- [tests/FSharp.Compiler.ComponentTests/Conformance/BasicGrammarElements/DelegateTypes/DelegateDefinition.fs](tests/FSharp.Compiler.ComponentTests/Conformance/BasicGrammarElements/DelegateTypes/DelegateDefinition.fs)
- [tests/FSharp.Compiler.ComponentTests/Conformance/Types/UnionTypes/UnionStructTypes.fs](tests/FSharp.Compiler.ComponentTests/Conformance/Types/UnionTypes/UnionStructTypes.fs)
- [tests/FSharp.Compiler.ComponentTests/EmittedIL/Inlining/Inlining.fs](tests/FSharp.Compiler.ComponentTests/EmittedIL/Inlining/Inlining.fs)
- [tests/FSharp.Compiler.ComponentTests/Language/Nullness/NullableReferenceTypesTests.fs](tests/FSharp.Compiler.ComponentTests/Language/Nullness/NullableReferenceTypesTests.fs)
- [tests/FSharp.Compiler.ComponentTests/Miscellaneous/FileIndex.fs](tests/FSharp.Compiler.ComponentTests/Miscellaneous/FileIndex.fs)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.debug.bsl](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.debug.bsl)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.release.bsl](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.release.bsl)
- [tests/FSharp.Compiler.Service.Tests/ModuleReaderCancellationTests.fs](tests/FSharp.Compiler.Service.Tests/ModuleReaderCancellationTests.fs)
- [tests/FSharp.Compiler.Service.Tests/TooltipTests.fs](tests/FSharp.Compiler.Service.Tests/TooltipTests.fs)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_net9.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_net9.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_netstandard2.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_netstandard2.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_net9.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_net9.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_netstandard2.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_netstandard2.0.bsl)

</details>



This document provides an overview of the F# compiler's core architecture, describing its main components, compilation pipeline, and how different parts of the system interact. This page focuses specifically on the internal structure of the compiler itself rather than the broader F# toolchain. For information about the build system, see [Build System and Dependency Management](#2), and for Visual Studio integration, see [Visual Studio Integration](#5).

## Core Architecture Overview

The F# compiler follows a multi-phase pipeline architecture that transforms source code into executable .NET assemblies. The pipeline consists of several distinct phases, each with its own data structures and responsibilities.

```mermaid
flowchart TD
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px

    Source["F# Source Code"] --> Parser["Parser"]:::component
    Parser --> SyntaxTree["Syntax Tree"]
    SyntaxTree --> TypeChecker["Type Checker"]:::component
    TypeChecker --> TypedTree["Typed Tree"]
    
    subgraph typechecker ["Type Checking System"]
        direction TB
        NameRes["Name Resolution"]:::component
        Constraint["Constraint Solver"]:::component
        NameRes --> Constraint
    end
    
    TypeChecker --- typechecker
    
    TypedTree --> Optimizer["Optimizer"]:::component
    Optimizer --> OptimizedTree["Optimized Typed Tree"]
    OptimizedTree --> CodeGen["Code Generation"]:::component
    CodeGen --> ILCode["IL Code"]
    ILCode --> Assembly["Assembly (.dll/.exe)"]
```

Sources: [src/Compiler/pars.fsy:1-6740](src/Compiler/pars.fsy:1-6740), [src/Compiler/SyntaxTree/SyntaxTree.fs:1-20](src/Compiler/SyntaxTree/SyntaxTree.fs:1-20), [src/Compiler/Checking/Expressions/CheckExpressions.fs:1-205](src/Compiler/Checking/Expressions/CheckExpressions.fs:1-205), [src/Compiler/Checking/ConstraintSolver.fs:1-43](src/Compiler/Checking/ConstraintSolver.fs:1-43), [src/Compiler/Optimize/Optimizer.fs:1-34](src/Compiler/Optimize/Optimizer.fs:1-34), [src/Compiler/CodeGen/IlxGen.fs:1-100](src/Compiler/CodeGen/IlxGen.fs:1-100)

## Key Data Structures

The compiler's pipeline is built around several key data structures that serve as the intermediate representations of the program being compiled.

```mermaid
classDiagram
    direction TB
    
    class SyntaxTree {
        "Untyped AST representation"
        +SynExpr
        +SynPat
        +SynType
        +SynModuleDecl
    }
    
    class TypedTree {
        "Typed AST representation"
        +Expr
        +Val
        +TType
        +ModuleOrNamespace
    }
    
    class TypeCheckingState {
        "State during type checking"
        +TcEnv
        +NameResolutionEnv
        +ConstraintSolverState
    }
    
    class ILCode {
        "Abstract IL representation"
        +ILType
        +ILMethodSpec
        +ILFieldSpec
    }
    
    SyntaxTree --> TypedTree: "Type checking"
    TypedTree --> TypedTree: "Optimization"
    TypedTree --> ILCode: "Code generation"
    TypeCheckingState --> TypedTree: "Produces"
```

Sources: [src/Compiler/SyntaxTree/SyntaxTree.fs:1-20](src/Compiler/SyntaxTree/SyntaxTree.fs:1-20), [src/Compiler/TypedTree/TypedTree.fs:1-20](src/Compiler/TypedTree/TypedTree.fs:1-20), [src/Compiler/AbstractIL/il.fs:1-20](src/Compiler/AbstractIL/il.fs:1-20)

### Syntax Tree

The syntax tree represents the raw, untyped abstract syntax tree (AST) of the F# source code. It's created by the parser and is defined in `SyntaxTree.fs`.

Key elements include:
- `SynExpr`: Represents expressions
- `SynPat`: Represents patterns
- `SynType`: Represents type annotations
- `SynModuleDecl`: Represents module declarations

Sources: [src/Compiler/SyntaxTree/SyntaxTree.fs:12-18](src/Compiler/SyntaxTree/SyntaxTree.fs:12-18), [src/Compiler/SyntaxTree/SyntaxTree.fsi:12-17](src/Compiler/SyntaxTree/SyntaxTree.fsi:12-17)

### Typed Tree

The typed tree is the core intermediate representation used throughout most of the compiler. It's the result of type checking and inference, and contains fully resolved type information. Defined in `TypedTree.fs`, it includes:

- `Expr`: Typed expressions
- `Val`: Values (let-bound identifiers)
- `TType`: Represents fully resolved types
- `ModuleOrNamespace`: Typed modules and namespaces

Sources: [src/Compiler/TypedTree/TypedTree.fs:1-3](src/Compiler/TypedTree/TypedTree.fs:1-3), [src/Compiler/TypedTree/TypedTree.fsi:1](src/Compiler/TypedTree/TypedTree.fsi:1)

## Compilation Pipeline

### 1. Parsing

The parser converts F# source code into an untyped syntax tree. It's defined in `pars.fsy`, which is a fsyacc grammar file.

```mermaid
flowchart LR
    SourceCode["F# Source Code"] --> Lexer["Lexer"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Parser (pars.fsy)"]
    Parser --> SyntaxTree["Syntax Tree (SynExpr, SynPat, etc.)"]
```

Sources: [src/Compiler/pars.fsy:157-169](src/Compiler/pars.fsy:157-169), [src/Compiler/pars.fsy:385-404](src/Compiler/pars.fsy:385-404)

### 2. Type Checking

Type checking is one of the most complex phases. It transforms the untyped syntax tree into a typed tree through name resolution, type inference, and constraint solving.

```mermaid
flowchart TD
    SyntaxTree["Syntax Tree"] --> NameRes["Name Resolution (NameResolution.fs)"]
    NameRes --> TypeCheck["Type Checking (CheckExpressions.fs)"]
    TypeCheck --> Constraint["Constraint Solver (ConstraintSolver.fs)"]
    Constraint --> TypedTree["Typed Tree"]
    
    subgraph constraints ["Constraint Types"]
        direction LR
        Equations["Type Equations (ty1 = ty2)"]
        Subtype["Subtype Constraints (ty1 :> ty2)"]
        Trait["Trait Constraints (ty has members)"]
        Other["Other .NET Generic Constraints"]
    end
    
    Constraint --- constraints
```

Type checking consists of several interrelated components:

1. **Name Resolution**: Resolves identifiers to their declarations (modules, types, values).
2. **Type Checking**: Assigns types to expressions and patterns.
3. **Constraint Solver**: Solves type constraints arising from type inference.

The constraint solver handles several types of constraints:
- Type equations (`ty1 = ty2`)
- Subtype constraints (`ty1 :> ty2`)
- Trait constraints (members, interfaces, etc.)
- Other .NET generic constraints

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:52-206](src/Compiler/Checking/Expressions/CheckExpressions.fs:52-206), [src/Compiler/Checking/ConstraintSolver.fs:4-41](src/Compiler/Checking/ConstraintSolver.fs:4-41), [src/Compiler/Checking/CheckDeclarations.fs:51-73](src/Compiler/Checking/CheckDeclarations.fs:51-73)

### 3. Optimization

The optimizer (`Optimizer.fs`) transforms the typed tree to improve performance. It performs optimizations such as:

- Inlining simple functions
- Constant folding
- Dead code elimination
- Beta reduction

Sources: [src/Compiler/Optimize/Optimizer.fs:1-33](src/Compiler/Optimize/Optimizer.fs:1-33)

### 4. Code Generation

Code generation converts the optimized typed tree into IL (Intermediate Language) code that can be executed by the .NET runtime.

```mermaid
flowchart TD
    TypedTree["Typed Tree"] --> IlxGen["IlxGen.fs"]
    IlxGen --> AbstractIL["Abstract IL (IL.fs)"]
    AbstractIL --> ILModule["IL Module"]
    ILModule --> Assembly[".NET Assembly"]
```

The main code generation component is `IlxGen.fs`, which:
- Translates F# expressions to IL instructions
- Handles closures and object expressions
- Implements F# specific features like discriminated unions and pattern matching

Sources: [src/Compiler/CodeGen/IlxGen.fs:3-31](src/Compiler/CodeGen/IlxGen.fs:3-31), [src/Compiler/AbstractIL/il.fs:3-7](src/Compiler/AbstractIL/il.fs:3-7)

## Core Data Types and Their Relationships

The F# compiler relies on several key data types that form the backbone of its architecture. Understanding these types and their relationships is crucial for understanding how the compiler works.

```mermaid
classDiagram
    direction TB
    
    class SynExpr {
        "Untyped expressions"
    }
    
    class Expr {
        "Typed expressions"
        +Expr_const
        +Expr_lambda
        +Expr_app
        +Expr_let
        +Expr_match
    }
    
    class TType {
        "Types after type checking"
        +TType_app
        +TType_fun
        +TType_var
        +TType_tuple
        +TType_forall
    }
    
    class Val {
        "Values (let-bindings)"
        +LogicalName
        +Type: TType
        +IsMember
        +IsModuleBinding
    }
    
    class Tycon {
        "Type constructor"
        +DisplayName
        +TrueDisplayName
        +Typars
    }
    
    class ValRef {
        "Reference to a value"
    }
    
    class TyconRef {
        "Reference to a type constructor"
    }
    
    class ModuleOrNamespace {
        "Module or namespace"
        +ModuleOrNamespaceType
        +ValEnv
        +TyconEnv
    }
    
    Val --> TType: "has type"
    Expr --> Val: "references"
    Expr --> TType: "has type"
    TType --> Tycon: "references"
    Val --> ValRef: "referenced by"
    Tycon --> TyconRef: "referenced by"
    ModuleOrNamespace --> Val: "contains"
    ModuleOrNamespace --> Tycon: "contains"
```

Sources: [src/Compiler/TypedTree/TypedTree.fs:1-3](src/Compiler/TypedTree/TypedTree.fs:1-3), [src/Compiler/TypedTree/TypedTreeOps.fs:1-50](src/Compiler/TypedTree/TypedTreeOps.fs:1-50), [src/Compiler/TypedTree/TypedTreeOps.fsi:1-30](src/Compiler/TypedTree/TypedTreeOps.fsi:1-30)

### Key Data Types

1. **SynExpr/Expr**: Represent expressions before and after type checking.
2. **TType**: Represents types in the typed tree.
3. **Val**: Represents values (let-bound identifiers).
4. **Tycon**: Represents type constructors (classes, records, unions, etc.).
5. **ValRef/TyconRef**: References to values and type constructors.
6. **ModuleOrNamespace**: Represents modules and namespaces.

Sources: [src/Compiler/TypedTree/TypedTree.fs:1-3](src/Compiler/TypedTree/TypedTree.fs:1-3)

## Type Checking and Inference

Type checking and inference are central to the F# compiler. The type checker uses constraint-based inference to determine the types of expressions without requiring explicit type annotations.

```mermaid
flowchart TD
    SynExpr["SynExpr (Untyped)"] --> CheckExpr["CheckExpressions.fs"]
    CheckExpr --> Constraints["Type Constraints"]
    Constraints --> Solver["ConstraintSolver.fs"]
    Solver --> Expr["Expr (Typed)"]
    
    subgraph inference ["Type Inference Process"]
        direction TB
        Generate["1. Generate fresh type variables"]
        Collect["2. Collect constraints"]
        Solve["3. Solve constraints"]
        Generalize["4. Generalize where possible"]
    end
    
    CheckExpr --- inference
```

The type inference process involves:

1. **Generating Fresh Type Variables**: Creating placeholder types for expressions whose types are not explicitly specified.
2. **Collecting Constraints**: Gathering constraints based on how expressions are used.
3. **Solving Constraints**: Using the constraint solver to find a consistent solution.
4. **Generalization**: Making types as generic as possible where appropriate.

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:52-206](src/Compiler/Checking/Expressions/CheckExpressions.fs:52-206), [src/Compiler/Checking/ConstraintSolver.fs:4-41](src/Compiler/Checking/ConstraintSolver.fs:4-41)

### Constraint Solver

The constraint solver (`ConstraintSolver.fs`) is a critical component responsible for solving type constraints. It maintains a state containing:

- Type equations (`ty1 = ty2`)
- Subtype constraints (`ty1 :> ty2`)
- Trait constraints (member constraints)

The solver processes constraints in a specific order to ensure deterministic type inference. It doesn't use general backtracking, which means some complex constraints might not be solvable.

Sources: [src/Compiler/Checking/ConstraintSolver.fs:30-41](src/Compiler/Checking/ConstraintSolver.fs:30-41)

## Code Generation

Code generation converts the typed and optimized F# code into IL (Intermediate Language) code that can be executed by the .NET runtime.

```mermaid
flowchart LR
    TypedTree["Typed Tree"] --> IlxGen["IlxGen.fs"]
    IlxGen --> AbstractIL["Abstract IL"]
    AbstractIL --> ILAssembly["IL Assembly"]
    
    subgraph codegenfeatures ["Code Generation Features"]
        direction TB
        Closures["Closure Conversion"]
        PatternMatch["Pattern Matching"]
        Unions["Discriminated Unions"]
        Records["Record Types"]
        StateMachines["Computation Expressions"]
    end
    
    IlxGen --- codegenfeatures
```

Key aspects of code generation include:

1. **Closure Conversion**: Converting F# closures into IL-compatible structures.
2. **Pattern Matching**: Compiling pattern matching into efficient IL code.
3. **Discriminated Unions and Records**: Implementing F#-specific data types in IL.
4. **Computation Expressions**: Transforming F# computation expressions (e.g., async, seq) into appropriate IL.

Sources: [src/Compiler/CodeGen/IlxGen.fs:44-149](src/Compiler/CodeGen/IlxGen.fs:44-149), [src/Compiler/AbstractIL/il.fs:3-7](src/Compiler/AbstractIL/il.fs:3-7)

## Symbol and Metadata Handling

The F# compiler includes sophisticated handling of symbols and metadata, which is crucial for IDE features like tooltips, autocompletion, and "go to definition".

```mermaid
flowchart LR
    TypedTree["Typed Tree"] --> SymbolUses["Symbol Uses"]
    TypedTree --> XmlDoc["XML Documentation"]
    
    subgraph symbols ["Symbol System"]
        direction TB
        FSharpSymbol["FSharpSymbol"]
        FSharpEntity["FSharpEntity"]
        FSharpMember["FSharpMemberOrFunctionOrValue"]
        FSharpType["FSharpType"]
    end
    
    TypedTree --- symbols
```

The symbol system extracts information from the typed tree to provide rich metadata about F# code, accessible through APIs like `FSharpChecker` in the FSharp.Compiler.Service.

Sources: [src/Compiler/Symbols/Symbols.fs:1-11](src/Compiler/Symbols/Symbols.fs:1-11), [src/Compiler/Service/ServiceParseTreeWalk.fs:1-14](src/Compiler/Service/ServiceParseTreeWalk.fs:1-14)

## Transparent Compiler

The transparent compiler is a newer API designed to provide more direct access to the compiler's internal structures and improve performance.

```mermaid
flowchart TD
    Source["Source Files"] --> Parser["Parser"]
    Parser --> SyntaxTree["Syntax Tree"]
    SyntaxTree --> GraphBased["Graph-Based Checking"]
    GraphBased --> TypedTree["Typed Tree"]
    
    subgraph parallel ["Parallel Processing"]
        direction LR
        FileNodes["File Nodes"]
        Dependencies["Dependency Analysis"]
        ParallelCheck["Parallel Checking"]
    end
    
    GraphBased --- parallel
```

The transparent compiler introduces graph-based checking, which allows for better parallelization and incremental compilation by analyzing the dependencies between different parts of the code.

Sources: [src/Compiler/Service/TransparentCompiler.fs:1-49](src/Compiler/Service/TransparentCompiler.fs:1-49)

## Key Implementation Patterns

The F# compiler uses several important implementation patterns:

### 1. Immutable Data Structures

Most data structures in the compiler are immutable, which facilitates reasoning about the compilation process and enables features like incremental compilation.

### 2. Pattern Matching for Tree Traversal

F#'s pattern matching is heavily used for traversing and transforming the various tree data structures (syntax tree, typed tree).

### 3. Phased Processing

The compiler often performs operations in multiple phases, with each phase building on the results of the previous ones. This is particularly evident in type checking and code generation.

### 4. Environments and State

The compiler uses environment records (`TcEnv`, `NameResolutionEnv`) to track the state during compilation. These are typically passed around through functions rather than using mutable global state.

Sources: [src/Compiler/Checking/CheckDeclarations.fs:186-248](src/Compiler/Checking/CheckDeclarations.fs:186-248)

## Conclusion

The F# compiler is a sophisticated system that transforms F# source code into executable .NET assemblies. Its pipeline architecture, with distinct phases for parsing, type checking, optimization, and code generation, allows for robust and efficient compilation of F# code.

The compiler's core components work together to provide F#'s unique combination of features, including strong type inference, discriminated unions, pattern matching, and computation expressions. Understanding the architecture and flow of the F# compiler provides valuable insights for both users and potential contributors to the F# language ecosystem.

---

# Page: Syntax Analysis and Type Checking

# Syntax Analysis and Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-notes/.FSharp.Compiler.Service/9.0.200.md](docs/release-notes/.FSharp.Compiler.Service/9.0.200.md)
- [docs/release-notes/.FSharp.Compiler.Service/9.0.300.md](docs/release-notes/.FSharp.Compiler.Service/9.0.300.md)
- [src/Compiler/Checking/CheckDeclarations.fs](src/Compiler/Checking/CheckDeclarations.fs)
- [src/Compiler/Checking/ConstraintSolver.fs](src/Compiler/Checking/ConstraintSolver.fs)
- [src/Compiler/Checking/Expressions/CheckExpressions.fs](src/Compiler/Checking/Expressions/CheckExpressions.fs)
- [src/Compiler/Checking/Expressions/CheckExpressionsOps.fs](src/Compiler/Checking/Expressions/CheckExpressionsOps.fs)
- [src/Compiler/Driver/CompilerImports.fs](src/Compiler/Driver/CompilerImports.fs)
- [src/Compiler/Service/BackgroundCompiler.fs](src/Compiler/Service/BackgroundCompiler.fs)
- [src/Compiler/Service/ServiceParseTreeWalk.fs](src/Compiler/Service/ServiceParseTreeWalk.fs)
- [src/Compiler/Service/ServiceParsedInputOps.fs](src/Compiler/Service/ServiceParsedInputOps.fs)
- [src/Compiler/Service/TransparentCompiler.fs](src/Compiler/Service/TransparentCompiler.fs)
- [src/Compiler/Symbols/Symbols.fs](src/Compiler/Symbols/Symbols.fs)
- [src/Compiler/Symbols/Symbols.fsi](src/Compiler/Symbols/Symbols.fsi)
- [src/Compiler/SyntaxTree/SyntaxTree.fs](src/Compiler/SyntaxTree/SyntaxTree.fs)
- [src/Compiler/SyntaxTree/SyntaxTree.fsi](src/Compiler/SyntaxTree/SyntaxTree.fsi)
- [src/Compiler/SyntaxTree/SyntaxTrivia.fs](src/Compiler/SyntaxTree/SyntaxTrivia.fs)
- [src/Compiler/SyntaxTree/SyntaxTrivia.fsi](src/Compiler/SyntaxTree/SyntaxTrivia.fsi)
- [src/Compiler/Utilities/Cancellable.fs](src/Compiler/Utilities/Cancellable.fs)
- [src/Compiler/Utilities/Cancellable.fsi](src/Compiler/Utilities/Cancellable.fsi)
- [src/Compiler/Utilities/range.fs](src/Compiler/Utilities/range.fs)
- [src/Compiler/pars.fsy](src/Compiler/pars.fsy)
- [tests/FSharp.Compiler.ComponentTests/Conformance/BasicGrammarElements/DelegateTypes/DelegateDefinition.fs](tests/FSharp.Compiler.ComponentTests/Conformance/BasicGrammarElements/DelegateTypes/DelegateDefinition.fs)
- [tests/FSharp.Compiler.ComponentTests/Language/Nullness/NullableReferenceTypesTests.fs](tests/FSharp.Compiler.ComponentTests/Language/Nullness/NullableReferenceTypesTests.fs)
- [tests/FSharp.Compiler.ComponentTests/Miscellaneous/FileIndex.fs](tests/FSharp.Compiler.ComponentTests/Miscellaneous/FileIndex.fs)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.debug.bsl](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.debug.bsl)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.release.bsl](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.SurfaceArea.netstandard20.release.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_net9.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_net9.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_netstandard2.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Debug_netstandard2.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_net9.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_net9.0.bsl)
- [tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_netstandard2.0.bsl](tests/ILVerify/ilverify_FSharp.Compiler.Service_Release_netstandard2.0.bsl)

</details>



This document explains the syntax analysis and type checking phases in the F# compiler. These critical stages transform the source code from a raw text file into a fully type-checked abstract syntax tree. This page focuses specifically on how the F# compiler parses source code into an abstract syntax tree and then applies type checking to produce a typed tree. For information about the later stages of compilation (optimization and code generation), see [Typed Tree and Code Generation](#3.2).

## The F# Compilation Pipeline

The F# compiler operates with a multi-stage pipeline. Syntax analysis and type checking form the early critical phases that transform raw text into a verified, typed representation of the program.

```mermaid
flowchart LR
    classDef step fill:#f5f5f5,stroke:#333,stroke-width:1px
    
    Source["Source Code"]
    Lexer["Lexical Analysis"]:::step
    Parser["Parser (pars.fsy)"]:::step
    SyntaxTree["Syntax Tree (SyntaxTree.fs)"]:::step
    NameRes["Name Resolution (NameResolution.fs)"]:::step
    TypeCheck["Type Checking (CheckExpressions.fs)"]:::step
    Constraint["Constraint Solver (ConstraintSolver.fs)"]:::step
    TypedTree["Typed Tree (TypedTree.fs)"]:::step
    
    Source --> Lexer
    Lexer --> Parser
    Parser --> SyntaxTree
    SyntaxTree --> NameRes
    NameRes --> TypeCheck
    TypeCheck --> Constraint
    Constraint --> TypedTree
    
    subgraph "Syntax Analysis"
        Lexer
        Parser
        SyntaxTree
    end
    
    subgraph "Type Checking"
        NameRes
        TypeCheck
        Constraint
        TypedTree
    end
```

Sources: [src/Compiler/pars.fsy:1-741](), [src/Compiler/SyntaxTree/SyntaxTree.fs:1-50](), [src/Compiler/Checking/CheckDeclarations.fs:1-50](), [src/Compiler/Checking/ConstraintSolver.fs:1-50](), [src/Compiler/Checking/Expressions/CheckExpressions.fs:1-50]()

## Syntax Analysis

Syntax analysis transforms F# source code into a structured syntax tree. This stage has two main components: lexical analysis (tokenization) and parsing.

### Lexical Analysis and Parsing

The lexical analyzer breaks the source text into tokens like keywords, identifiers, literals, and operators. The parser then uses these tokens to build a concrete syntax tree according to the F# grammar rules.

The parser is defined in `pars.fsy`, which is a YACC-style grammar file that's processed to generate a parser. The file defines token types, precedence rules, and grammar productions for the F# language.

```mermaid
flowchart TD
    classDef entity fill:#f5f5f5,stroke:#333,stroke-width:1px
    
    Source["Source Code Text"]
    Tokens["Tokens (IDENT, INT32, LET, etc.)"]:::entity
    AST["Abstract Syntax Tree"]:::entity
    
    Source --> |"Lexical Analysis"| Tokens
    Tokens --> |"Parsing\npars.fsy"| AST
    
    subgraph "Parser Rules Examples"
        direction LR
        Expr["expr"] --> LetExpr["letExpr"]
        Expr --> IfExpr["ifExpr"]
        Expr --> FunExpr["funExpr"]
        Expr --> AppExpr["appExpr"]
    end
    
    subgraph "Syntax Tree Nodes"
        direction LR
        SynExpr["SynExpr"] --> SynExprLet["SynExpr.LetOrUse"]
        SynExpr --> SynExprIf["SynExpr.IfThenElse"]
        SynExpr --> SynExprLambda["SynExpr.Lambda"]
        SynExpr --> SynExprApp["SynExpr.App"]
    end
    
    Tokens --> |"Feeds into"| "Parser Rules Examples"
    "Parser Rules Examples" --> |"Produces"| "Syntax Tree Nodes"
    "Syntax Tree Nodes" --> |"Part of"| AST
```

Sources: [src/Compiler/pars.fsy:1-200](), [src/Compiler/SyntaxTree/SyntaxTree.fs:10-100]()

### Syntax Tree Structure

The syntax tree (AST) is a nested structure representing the program's syntax. It's defined mainly in `SyntaxTree.fs` and consists of various node types:

- **Expressions (`SynExpr`)**: Represent computations like function applications, literals, conditionals
- **Patterns (`SynPat`)**: Used in pattern matching and bindings
- **Types (`SynType`)**: Represent type annotations and declarations
- **Modules (`SynModuleOrNamespace`)**: Organize code into namespaces and modules
- **Declarations (`SynModuleDecl`)**: Various declaration forms like values, types, members

Each node carries information about its source code range for error reporting.

Here's a table of important syntax tree node types:

| Node Type | Description | Examples |
|-----------|-------------|----------|
| `SynExpr` | Expression nodes | Function applications, literals, if-then-else |
| `SynPat` | Pattern nodes | Tuple patterns, record patterns, as-patterns |
| `SynType` | Type nodes | Function types, tuple types, named types |
| `SynModuleDecl` | Module declarations | Let bindings, type definitions, open statements |
| `SynModuleOrNamespace` | Module/namespace nodes | Module and namespace declarations |
| `SynTypeDefn` | Type definitions | Record, union, class, interface definitions |
| `SynMemberDefn` | Member definitions | Methods, properties, constructors |

Sources: [src/Compiler/SyntaxTree/SyntaxTree.fs:10-200](), [src/Compiler/SyntaxTree/SyntaxTree.fsi:10-100](), [src/Compiler/Service/ServiceParseTreeWalk.fs:10-50]()

## Type Checking

Type checking validates the program's semantics and infers types for expressions, ensuring type safety. This phase transforms the untyped syntax tree into a typed tree.

### Type Checking Pipeline

The type checking process has several sub-phases, with the central components defined in `CheckExpressions.fs` and constraint solving in `ConstraintSolver.fs`.

```mermaid
flowchart TD
    classDef entity fill:#f5f5f5,stroke:#333,stroke-width:1px
    
    SyntaxTree["Syntax Tree (SynExpr, SynPat, etc.)"]:::entity
    NameResolution["Name Resolution\nNameResolution.fs"]:::entity
    TypeCheck["Type Checking\nCheckExpressions.fs"]:::entity
    ConstraintSolver["Constraint Solver\nConstraintSolver.fs"]:::entity
    TypedTree["Typed Tree (Expr, Val, etc.)"]:::entity
    
    SyntaxTree --> NameResolution
    NameResolution --> TypeCheck
    TypeCheck --> |"Generate Constraints"| ConstraintSolver
    ConstraintSolver --> |"Solve Constraints"| TypeCheck
    TypeCheck --> TypedTree
    
    subgraph "Environment (TcEnv)"
        direction LR
        NameEnv["NameResolutionEnv"]
        AccessRights["AccessRights"]
        UngeneralizableItems["UngeneralizableItems"]
        TypeVarEnv["TypeVariableEnvironment"]
    end
    
    NameResolution <--> "Environment (TcEnv)"
    TypeCheck <--> "Environment (TcEnv)"
```

Sources: [src/Compiler/Checking/CheckDeclarations.fs:50-150](), [src/Compiler/Checking/Expressions/CheckExpressions.fs:50-150](), [src/Compiler/Checking/ConstraintSolver.fs:50-150]()

### Name Resolution

Name resolution (implemented in `NameResolution.fs`) maps identifiers to their declarations, handling:
- Variable and function references
- Module and type references
- Field and method references
- Overload resolution for methods

The resolution process is lexically scoped and respects visibility rules defined by accessibility modifiers.

Sources: [src/Compiler/Checking/CheckDeclarations.fs:212-357]()

### Type Checking Process

The type checking process, centered in `CheckExpressions.fs`, works by:

1. **Environment Tracking**: Maintaining a type checking environment (`TcEnv`) with name bindings, type variables, and accessibility information
2. **Bottom-up Analysis**: Checking sub-expressions before using their types to check parent expressions
3. **Type Inference**: Inferring types of expressions without explicit type annotations
4. **Constraint Generation**: Creating type constraints from expressions and patterns
5. **Constraint Solving**: Using `ConstraintSolver.fs` to solve type constraints

The main type checking functions include:

| Function | Purpose | In File |
|----------|---------|---------|
| `TcExpr` | Check and infer types for expressions | CheckExpressions.fs |
| `TcLetBinding` | Check let bindings | CheckExpressions.fs |
| `TcPattern` | Check and infer types for patterns | CheckPatterns.fs |
| `TcModuleDecl` | Check module declarations | CheckDeclarations.fs |
| `TcTyconDefn` | Check type definitions | CheckDeclarations.fs |
| `UnifyTypes` | Unify two types | ConstraintSolver.fs |
| `SolveTypEqualsType` | Solve type equality constraints | ConstraintSolver.fs |

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:200-400](), [src/Compiler/Checking/ConstraintSolver.fs:100-200]()

### Type Checking Environment

The type checking environment (`TcEnv`) is a critical data structure that accumulates information during type checking. It includes:

- **Name Resolution Environment**: Maps identifiers to their declarations
- **Access Rights**: Tracks which declarations are accessible
- **Type Variable Environment**: Manages type variables and constraints
- **Ungeneralizable Items**: Tracks types that cannot be generalized

Environment management is key for proper scoping, and the compiler uses functions like `AddLocalVal`, `AddLocalTycons`, and `EnterFamilyRegion` to modify the environment as it processes different language constructs.

Sources: [src/Compiler/Checking/CheckDeclarations.fs:212-273]()

### Key Type Checking Functions

The core of the type checking system is composed of specialized functions that handle different kinds of expressions and declarations:

```mermaid
flowchart TD
    classDef entity fill:#f5f5f5,stroke:#333,stroke-width:1px
    
    TcExpr["TcExpr\nMain expression checker"]:::entity
    TcLetBinding["TcLetBinding\nChecks let bindings"]:::entity
    TcModuleDecl["TcModuleDecl\nChecks module declarations"]:::entity
    TcTyconDefn["TcTyconDefn\nChecks type definitions"]:::entity
    TcRecordExpr["TcRecordExpr\nChecks record expressions"]:::entity
    TcPattern["TcPattern\nChecks patterns"]:::entity
    
    TcExpr --> TcLetBinding
    TcExpr --> TcRecordExpr
    TcExpr --> TcPattern
    TcModuleDecl --> TcTyconDefn
    TcLetBinding --> TcPattern
    
    subgraph "Expression Checking Functions"
        direction LR
        TcAppExpr["TcAppExpr\nApplication expressions"]
        TcIfThenElse["TcIfThenElse\nConditional expressions"]
        TcLambdaExpr["TcLambdaExpr\nLambda expressions"] 
        TcMatchExpr["TcMatchExpr\nMatch expressions"]
    end
    
    TcExpr --> "Expression Checking Functions"
```

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:400-600]()

### Type Inference and Constraint Solving

Type inference and constraint solving form the heart of the F# type system. The process involves:

1. **Creating Type Variables**: For expressions without explicit type annotations
2. **Generating Constraints**: Based on how expressions are used
3. **Solving Constraints**: Using unification algorithms in the constraint solver
4. **Type Generalization**: Generalizing types when appropriate (e.g., at let bindings)

The constraint solver handles various kinds of constraints:
- Type equality constraints (`ty1 = ty2`)
- Subtype constraints (`ty1 :> ty2`)
- Trait constraints (e.g., static member requirements)

Sources: [src/Compiler/Checking/ConstraintSolver.fs:75-147]()

## Special Type Checking Cases

### Module and Type Declarations

Module and type declarations are processed in `CheckDeclarations.fs`. The compiler uses a two-phase approach for mutually recursive declarations:

1. **Phase 1**: Establish type definitions but don't check member implementations
2. **Phase 2**: Check member implementations with knowledge of all type definitions

This approach allows handling of mutually recursive type definitions correctly.

Sources: [src/Compiler/Checking/CheckDeclarations.fs:400-600]()

### Pattern Matching

Pattern matching is a central F# feature, with complex type checking requirements:
- Inferring types from patterns
- Verifying exhaustiveness
- Handling nested patterns
- Type-checking guards (when clauses)

The type checker ensures that patterns match the expected type and computes the typing environment for the matched expression.

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:600-800]()

### Records and Unions

Records and discriminated unions have specialized type checking logic:
- Field validation for records
- Case validation for unions
- Checking for missing or duplicate fields
- Validation of field types

Sources: [src/Compiler/Checking/CheckDeclarations.fs:380-507]()

## Typed Tree Output

The output of the type checking process is a typed tree, primarily defined in `TypedTree.fs`. This represents the program with full type information, ready for optimization and code generation.

Key typed tree entities include:
- **`Expr`**: Typed expressions
- **`Val`**: Value declarations with their types
- **`Entity`**: Modules, namespaces, and type definitions
- **`MemberInfo`**: Information about members
- **`TypedTree`**: The fully typed program representation

The typed tree is a more compact and precise representation than the syntax tree, with type information fully resolved and checked.

Sources: [src/Compiler/Checking/Expressions/CheckExpressions.fs:800-1000]()

## Conclusion

The syntax analysis and type checking phases form the foundation of the F# compiler's semantic processing. The syntax analysis builds a structured representation of the program text, while type checking validates and enriches this representation with type information. These phases ensure the program is well-formed and type-safe before proceeding to optimization and code generation.

The F# type system is notable for its sophisticated type inference capabilities, which minimize the need for explicit type annotations while maintaining strong type safety. The constraint-based approach allows for flexible yet safe typing of advanced features like function composition, currying, and higher-order functions.

---

# Page: Typed Tree and Code Generation

# Typed Tree and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-notes/.FSharp.Compiler.Service/9.0.100.md](docs/release-notes/.FSharp.Compiler.Service/9.0.100.md)
- [src/Compiler/AbstractIL/il.fs](src/Compiler/AbstractIL/il.fs)
- [src/Compiler/AbstractIL/il.fsi](src/Compiler/AbstractIL/il.fsi)
- [src/Compiler/AbstractIL/ilmorph.fs](src/Compiler/AbstractIL/ilmorph.fs)
- [src/Compiler/AbstractIL/ilread.fs](src/Compiler/AbstractIL/ilread.fs)
- [src/Compiler/AbstractIL/ilreflect.fs](src/Compiler/AbstractIL/ilreflect.fs)
- [src/Compiler/Checking/NicePrint.fs](src/Compiler/Checking/NicePrint.fs)
- [src/Compiler/Checking/PostInferenceChecks.fs](src/Compiler/Checking/PostInferenceChecks.fs)
- [src/Compiler/Checking/TypeHierarchy.fs](src/Compiler/Checking/TypeHierarchy.fs)
- [src/Compiler/Checking/TypeRelations.fs](src/Compiler/Checking/TypeRelations.fs)
- [src/Compiler/Checking/import.fs](src/Compiler/Checking/import.fs)
- [src/Compiler/Checking/import.fsi](src/Compiler/Checking/import.fsi)
- [src/Compiler/CodeGen/EraseClosures.fs](src/Compiler/CodeGen/EraseClosures.fs)
- [src/Compiler/CodeGen/EraseUnions.fs](src/Compiler/CodeGen/EraseUnions.fs)
- [src/Compiler/CodeGen/IlxGen.fs](src/Compiler/CodeGen/IlxGen.fs)
- [src/Compiler/Driver/StaticLinking.fs](src/Compiler/Driver/StaticLinking.fs)
- [src/Compiler/Optimize/Optimizer.fs](src/Compiler/Optimize/Optimizer.fs)
- [src/Compiler/TypedTree/TypedTree.fs](src/Compiler/TypedTree/TypedTree.fs)
- [src/Compiler/TypedTree/TypedTree.fsi](src/Compiler/TypedTree/TypedTree.fsi)
- [src/Compiler/TypedTree/TypedTreeOps.fs](src/Compiler/TypedTree/TypedTreeOps.fs)
- [src/Compiler/TypedTree/TypedTreeOps.fsi](src/Compiler/TypedTree/TypedTreeOps.fsi)
- [src/Compiler/TypedTree/TypedTreePickle.fs](src/Compiler/TypedTree/TypedTreePickle.fs)
- [tests/FSharp.Compiler.ComponentTests/Conformance/Types/UnionTypes/UnionStructTypes.fs](tests/FSharp.Compiler.ComponentTests/Conformance/Types/UnionTypes/UnionStructTypes.fs)
- [tests/FSharp.Compiler.ComponentTests/EmittedIL/Inlining/Inlining.fs](tests/FSharp.Compiler.ComponentTests/EmittedIL/Inlining/Inlining.fs)
- [tests/FSharp.Compiler.Service.Tests/ModuleReaderCancellationTests.fs](tests/FSharp.Compiler.Service.Tests/ModuleReaderCancellationTests.fs)
- [tests/FSharp.Compiler.Service.Tests/TooltipTests.fs](tests/FSharp.Compiler.Service.Tests/TooltipTests.fs)

</details>



This document explains the F# compiler's typed tree structure and how it is transformed into IL (Intermediate Language) code. The typed tree, also known as TAST (Typed Abstract Syntax Tree), is the central data structure in the F# compiler after type checking has been performed. This page focuses on the structure of the typed tree and the mechanisms used to generate IL code from it. For information about syntax analysis and type checking that produces the typed tree, see [Syntax Analysis and Type Checking](#3.1).

## Typed Tree Structure

The Typed Tree represents F# code after type checking and serves as the input to code generation and optimization phases. It consists of various interconnected components representing types, expressions, values, and more.

```mermaid
graph TD
    TypedTree["TypedTree Structure"]
    TypedTree --> Types["Types (TType)"]
    TypedTree --> Exprs["Expressions (Expr)"]
    TypedTree --> Vals["Values (Val)"]
    TypedTree --> Tycons["Type Constructors (Tycon)"]
    TypedTree --> Modules["Modules/Namespaces (ModuleOrNamespace)"]
    
    Types --> BasicTypes["Basic Types"]
    Types --> FuncTypes["Function Types (TType_fun)"]
    Types --> TupleTypes["Tuple Types (TType_tuple)"]
    Types --> AppTypes["Applied Types (TType_app)"]
    Types --> TypeVars["Type Variables (TType_var)"]
    Types --> ForallTypes["Universal Types (TType_forall)"]
    Types --> MeasureTypes["Measure Types (TType_measure)"]
    Types --> AnonTypes["Anonymous Record Types (TType_anon)"]
    Types --> UnionCaseTypes["Union Case Types (TType_ucase)"]
    
    Exprs --> Consts["Constants (Const)"]
    Exprs --> VarRefs["Variable References (Expr.Val)"]
    Exprs --> Apps["Applications (Expr.App)"]
    Exprs --> Lambdas["Lambda Expressions (Expr.Lambda)"]
    Exprs --> LetBinds["Let Bindings (Expr.Let)"]
    Exprs --> MatchExprs["Match Expressions (Expr.Match)"]
    Exprs --> TryExprs["Try Expressions (Expr.TryWith/TryFinally)"]
    Exprs --> ObjExprs["Object Expressions (Expr.ObjExpr)"]
    Exprs --> SpecialOps["Special Operations (TOp)"]
```

Sources: [src/Compiler/TypedTree/TypedTree.fs](src/Compiler/TypedTree/TypedTree.fs), [src/Compiler/TypedTree/TypedTree.fsi](src/Compiler/TypedTree/TypedTree.fsi)

### Types (TType)

The type system is represented by the `TType` union type, which encapsulates various kinds of types:

- **TType_var**: Type variables (type parameters)
- **TType_app**: Applied types (e.g., `List<int>`)
- **TType_fun**: Function types (e.g., `int -> string`)
- **TType_tuple**: Tuple types (e.g., `int * string`)
- **TType_forall**: Universal types (for polymorphic functions)
- **TType_measure**: Units of measure
- **TType_anon**: Anonymous record types
- **TType_ucase**: Union case types

Types can also have nullness information attached to them, which is relevant for .NET interoperability and null-safety features.

Sources: [src/Compiler/TypedTree/TypedTree.fs:2100-2120](src/Compiler/TypedTree/TypedTree.fs:2100-2120)

### Expressions (Expr)

Expressions represent the executable code in F# programs and are defined by the `Expr` union type:

- **Expr.Const**: Constants (numbers, strings, etc.)
- **Expr.Val**: References to values (variables)
- **Expr.App**: Function applications
- **Expr.Lambda**: Lambda expressions
- **Expr.TyLambda**: Type abstractions
- **Expr.Let**: Let bindings
- **Expr.LetRec**: Recursive let bindings
- **Expr.Match**: Pattern matching
- **Expr.TryWith/TryFinally**: Exception handling
- **Expr.Sequential**: Sequential expressions
- **Expr.ObjExpr**: Object expressions
- **Expr.Op**: Special operations

Each expression carries type information and a source range indicating its location in the source code.

Sources: [src/Compiler/TypedTree/TypedTree.fs:2685-2717](src/Compiler/TypedTree/TypedTree.fs:2685-2717)

### Values (Val)

Values represent bindings introduced by let-expressions, function parameters, member definitions, etc. The `Val` type encapsulates information about a value binding:

- Name and display name
- Type
- Flags (mutability, scope information, etc.)
- Attributes
- Range information
- Definition path

Values are defined in `Val` record type and often referenced through `ValRef` which may be a local or non-local reference.

Sources: [src/Compiler/TypedTree/TypedTree.fs:1875-1950](src/Compiler/TypedTree/TypedTree.fs:1875-1950)

### Type Constructors (Tycon)

Type constructors represent type definitions (classes, records, unions, etc.). The `Tycon` type includes:

- Name and path
- Type parameters
- Member information (methods, properties, etc.)
- Special representation information (for records, unions, etc.)
- Implementation information
- Attributes

Type constructors are often referenced through `TyconRef` which provides a stable reference to a type definition.

Sources: [src/Compiler/TypedTree/TypedTree.fs:2267-2300](src/Compiler/TypedTree/TypedTree.fs:2267-2300)

## Operations on the Typed Tree

The `TypedTreeOps` module provides operations for manipulating and traversing the typed tree. These operations are essential for transformations and analysis throughout the compiler pipeline.

```mermaid
graph LR
    TypedTreeOps["TypedTreeOps Functions"]
    TypedTreeOps --> Remapping["Type Remapping Functions"]
    TypedTreeOps --> ExprBuilders["Expression Builders"]
    TypedTreeOps --> Traversal["Tree Traversal Functions"]
    TypedTreeOps --> TypeUtils["Type Utilities"]
    
    Remapping --> remapType["remapType"]
    Remapping --> instType["instType"]
    Remapping --> stripTyEqns["stripTyEqns"]
    
    ExprBuilders --> mkLambda["mkLambda"]
    ExprBuilders --> mkCond["mkCond"]
    ExprBuilders --> mkLetBind["mkLetBind"]
    ExprBuilders --> mkTupleFieldGet["mkTupleFieldGet"]
    
    Traversal --> accFreeInExpr["accFreeInExpr"]
    Traversal --> accExprOpt["accExprOpt"]
    
    TypeUtils --> mkFunTy["mkFunTy"]
    TypeUtils --> mkIteratedFunTy["mkIteratedFunTy"]
    TypeUtils --> destFunTy["destFunTy"]
```

Key operations include:
- **Type remapping**: Functions like `remapType` and `instType` for applying type variable substitutions
- **Expression builders**: Functions like `mkLambda`, `mkCond`, etc. for building typed expressions
- **Type utilities**: Functions for constructing and deconstructing types
- **Tree traversal**: Functions for collecting free variables, transforming expressions, etc.

Sources: [src/Compiler/TypedTree/TypedTreeOps.fs](src/Compiler/TypedTree/TypedTreeOps.fs), [src/Compiler/TypedTree/TypedTreeOps.fsi](src/Compiler/TypedTree/TypedTreeOps.fsi)

## Optimization

Before code generation, the typed tree undergoes optimization to improve performance. The `Optimizer` module applies various transformations to the typed tree:

- **Inlining**: Small functions are inlined to eliminate function call overhead
- **Dead code elimination**: Unused bindings and expressions with no side effects are removed
- **Constant evaluation**: Constant expressions are evaluated at compile time
- **Pattern match simplification**: Pattern matches are simplified when possible
- **Lambda optimizations**: Optimizations specific to lambda expressions

The optimizer analyzes expressions to determine if they have side effects, which influences whether they can be eliminated or reordered.

Sources: [src/Compiler/Optimize/Optimizer.fs](src/Compiler/Optimize/Optimizer.fs)

## Code Generation Process

The code generation process transforms the typed tree into IL code that can run on the .NET runtime. This transformation involves multiple steps and specialized components.

```mermaid
graph TD
    TypedTree["Typed Tree (TAST)"] --> Optimizer["Optimizer"]
    Optimizer --> IlxGen["IlxGen (Code Generator)"]
    
    IlxGen --> EraseUnions["EraseUnions"]
    IlxGen --> EraseClosures["EraseClosures"]
    
    IlxGen --> ILTypeGen["IL Type Generation"]
    IlxGen --> ILMethodGen["IL Method Generation"]
    IlxGen --> ILFieldGen["IL Field Generation"]
    
    EraseUnions --> ILTypes["IL Types"]
    EraseClosures --> ILTypes
    
    ILTypeGen --> ILAssembly["IL Assembly"]
    ILMethodGen --> ILAssembly
    ILFieldGen --> ILAssembly
```

The main components of the code generation process are:

- **IlxGen**: The main code generator that transforms typed expressions into IL code
- **EraseUnions**: Specialized component for compiling discriminated unions
- **EraseClosures**: Specialized component for compiling function values and closures

Sources: [src/Compiler/CodeGen/IlxGen.fs](src/Compiler/CodeGen/IlxGen.fs)

### IlxGen: The Code Generator

The `IlxGen` module is the heart of the code generation process. It traverses the typed tree and generates IL code for each node. Key aspects include:

- **Environment management**: Keeping track of the compilation environment (type variables, value mappings, etc.)
- **Type generation**: Transforming F# types into IL types
- **Method generation**: Generating IL methods for F# functions and members
- **Expression compilation**: Compiling F# expressions into IL instructions

The code generator handles various F# language features, such as pattern matching, exception handling, and object expressions.

Sources: [src/Compiler/CodeGen/IlxGen.fs:40-220](src/Compiler/CodeGen/IlxGen.fs:40-220)

### Type Translation

The `GenType` and related functions in `IlxGen` translate F# types to IL types:

- Basic types are mapped to corresponding IL types
- Function types are mapped to delegate types or specialized function types
- Tuple types are mapped to the appropriate .NET tuple types
- Union types are mapped based on the union's representation (see EraseUnions)
- Record types are mapped to classes with appropriate fields
- Generic types maintain their generic structure in IL

The type translation process handles erasure of certain type information that exists only at compile time, such as units of measure.

Sources: [src/Compiler/CodeGen/IlxGen.fs:600-700](src/Compiler/CodeGen/IlxGen.fs:600-700)

### Specialized Code Generation

#### EraseUnions: Compilation of Discriminated Unions

The `EraseUnions` module handles the compilation of discriminated unions to .NET types. Unions are represented differently based on their structure:

- **SingleCase**: Unions with a single case are compiled to a simple class
- **IntegerTag**: Unions with multiple cases may use an integer tag to distinguish between cases
- **RuntimeTypes**: Some unions use type tests for discrimination
- **TailOrNull**: Lists use a special representation where the empty list has a null tail field

The representation choice affects performance and interoperability with other .NET languages.

Sources: [src/Compiler/CodeGen/EraseUnions.fs:27-55](src/Compiler/CodeGen/EraseUnions.fs:27-55)

#### EraseClosures: Compilation of Function Values

The `EraseClosures` module handles the compilation of function values and closures to .NET types:

- Function values are compiled to delegate types or specialized function types
- Closures are compiled to classes that capture the environment
- Multiple argument functions use currying or tupled arguments based on their definition

This transformation enables F# function values to interact with .NET code seamlessly.

Sources: [src/Compiler/CodeGen/EraseClosures.fs](src/Compiler/CodeGen/EraseClosures.fs)

### Expression Compilation

Expressions are compiled into IL instructions through a pattern-matching process:

- **Constants** are compiled to load instructions (e.g., `ldc.i4` for integers)
- **Variable references** are compiled to load variable instructions
- **Function applications** are compiled to call instructions
- **Lambda expressions** are compiled to method definitions with appropriate captures
- **Let bindings** are compiled to variable declarations and assignments
- **Pattern matching** is compiled to conditional branching
- **Exception handling** is compiled to try-catch-finally blocks

For complex expressions like pattern matching, the compiler may generate decision trees to optimize the evaluation process.

Sources: [src/Compiler/CodeGen/IlxGen.fs:800-1200](src/Compiler/CodeGen/IlxGen.fs:800-1200)

## Cross-Cutting Concerns

### Debug Information

The code generator includes support for generating debug information, which enables debugging of F# code:

- Source location information is preserved in the IL through sequence points
- Local variable names are preserved for the debugger
- Special naming conventions are used for compiler-generated variables

Sources: [src/Compiler/CodeGen/IlxGen.fs:250-300](src/Compiler/CodeGen/IlxGen.fs:250-300)

### Tailcalls

The F# compiler supports tail call optimization, which allows recursive functions to execute without stack overflow:

- Tail recursive calls are identified during optimization
- The code generator emits `tail.` prefixes for eligible calls
- Tailcalls have certain restrictions (e.g., they can't be used with byref types)

Sources: [src/Compiler/Checking/PostInferenceChecks.fs:231-240](src/Compiler/Checking/PostInferenceChecks.fs:231-240)

### Interop with .NET

The code generation process ensures that F# code interoperates seamlessly with other .NET languages:

- F# types are mapped to standard .NET types
- Special attributes are added to preserve F# semantics
- Nullability information is preserved for C# interop
- IL visibility attributes match F# accessibility declarations

Sources: [src/Compiler/CodeGen/IlxGen.fs:500-550](src/Compiler/CodeGen/IlxGen.fs:500-550)

## Summary

The Typed Tree and Code Generation system is a crucial part of the F# compiler. It provides a rich representation of F# code after type checking and transforms it into efficient IL code that runs on the .NET runtime. The system handles various F# language features, optimizes the code for performance, and ensures seamless interoperability with other .NET languages.

The primary components involved are:
1. **TypedTree**: The typed abstract syntax tree representing F# code
2. **TypedTreeOps**: Operations for manipulating the typed tree
3. **Optimizer**: Optimizations applied to the typed tree
4. **IlxGen**: The code generator that transforms the typed tree into IL code
5. **EraseUnions and EraseClosures**: Specialized components for specific language features

Together, these components enable the F# compiler to produce efficient, interoperable .NET assemblies from F# source code.

Sources: All files cited throughout the document

---

# Page: F# Interactive (FSI)

# F# Interactive (FSI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Compiler/Checking/NameResolution.fs](src/Compiler/Checking/NameResolution.fs)
- [src/Compiler/Checking/NameResolution.fsi](src/Compiler/Checking/NameResolution.fsi)
- [src/Compiler/Checking/infos.fs](src/Compiler/Checking/infos.fs)
- [src/Compiler/Checking/infos.fsi](src/Compiler/Checking/infos.fsi)
- [src/Compiler/Driver/CompilerConfig.fs](src/Compiler/Driver/CompilerConfig.fs)
- [src/Compiler/Driver/CompilerConfig.fsi](src/Compiler/Driver/CompilerConfig.fsi)
- [src/Compiler/Driver/CompilerOptions.fs](src/Compiler/Driver/CompilerOptions.fs)
- [src/Compiler/Driver/CompilerOptions.fsi](src/Compiler/Driver/CompilerOptions.fsi)
- [src/Compiler/Driver/ParseAndCheckInputs.fs](src/Compiler/Driver/ParseAndCheckInputs.fs)
- [src/Compiler/Driver/ParseAndCheckInputs.fsi](src/Compiler/Driver/ParseAndCheckInputs.fsi)
- [src/Compiler/Driver/fsc.fs](src/Compiler/Driver/fsc.fs)
- [src/Compiler/Facilities/BuildGraph.fs](src/Compiler/Facilities/BuildGraph.fs)
- [src/Compiler/Facilities/BuildGraph.fsi](src/Compiler/Facilities/BuildGraph.fsi)
- [src/Compiler/Interactive/fsi.fs](src/Compiler/Interactive/fsi.fs)
- [src/Compiler/Service/BackgroundCompiler.fsi](src/Compiler/Service/BackgroundCompiler.fsi)
- [src/Compiler/Service/FSharpCheckerResults.fs](src/Compiler/Service/FSharpCheckerResults.fs)
- [src/Compiler/Service/FSharpCheckerResults.fsi](src/Compiler/Service/FSharpCheckerResults.fsi)
- [src/Compiler/Service/FSharpProjectSnapshot.fs](src/Compiler/Service/FSharpProjectSnapshot.fs)
- [src/Compiler/Service/IncrementalBuild.fs](src/Compiler/Service/IncrementalBuild.fs)
- [src/Compiler/Service/IncrementalBuild.fsi](src/Compiler/Service/IncrementalBuild.fsi)
- [src/Compiler/Service/ItemKey.fs](src/Compiler/Service/ItemKey.fs)
- [src/Compiler/Service/ItemKey.fsi](src/Compiler/Service/ItemKey.fsi)
- [src/Compiler/Service/ServiceParsedInputOps.fsi](src/Compiler/Service/ServiceParsedInputOps.fsi)
- [src/Compiler/Service/TransparentCompiler.fsi](src/Compiler/Service/TransparentCompiler.fsi)
- [src/Compiler/Service/service.fs](src/Compiler/Service/service.fs)
- [src/Compiler/Service/service.fsi](src/Compiler/Service/service.fsi)
- [tests/FSharp.Compiler.ComponentTests/FSharpChecker/CommonWorkflows.fs](tests/FSharp.Compiler.ComponentTests/FSharpChecker/CommonWorkflows.fs)
- [tests/FSharp.Compiler.ComponentTests/FSharpChecker/FindReferences.fs](tests/FSharp.Compiler.ComponentTests/FSharpChecker/FindReferences.fs)
- [tests/FSharp.Compiler.ComponentTests/FSharpChecker/SymbolUse.fs](tests/FSharp.Compiler.ComponentTests/FSharpChecker/SymbolUse.fs)
- [tests/FSharp.Compiler.ComponentTests/Scripting/Interactive.fs](tests/FSharp.Compiler.ComponentTests/Scripting/Interactive.fs)
- [tests/FSharp.Compiler.Service.Tests/ConsoleOnlyOptionsTests.fs](tests/FSharp.Compiler.Service.Tests/ConsoleOnlyOptionsTests.fs)
- [tests/FSharp.Compiler.Service.Tests/expected-help-output.bsl](tests/FSharp.Compiler.Service.Tests/expected-help-output.bsl)
- [tests/FSharp.Test.Utilities/ProjectGeneration.fs](tests/FSharp.Test.Utilities/ProjectGeneration.fs)
- [vsintegration/tests/FSharp.Editor.Tests/CompletionProviderTests.fs](vsintegration/tests/FSharp.Editor.Tests/CompletionProviderTests.fs)
- [vsintegration/tests/FSharp.Editor.Tests/FsxCompletionProviderTests.fs](vsintegration/tests/FSharp.Editor.Tests/FsxCompletionProviderTests.fs)

</details>



F# Interactive (FSI) is the interactive REPL (Read-Eval-Print Loop) environment for F#. It allows developers to execute F# code interactively, making it valuable for exploratory programming, testing, debugging, and learning. This document covers the internal architecture and implementation of FSI within the F# compiler codebase.

For information about the F# Compiler architecture, see [F# Compiler Overview](#1).

## Architecture Overview

F# Interactive integrates with the F# compiler to provide its functionality. It uses the compiler's parsing, type checking, and code generation capabilities to evaluate user input and display results.

### FSI Architecture Diagram

```mermaid
flowchart TB
    User[/"User"/] --> |"Inputs code"| FSI["F# Interactive Shell\n(FSharp.Compiler.Interactive.Shell)"]
    FSI --> |"Parses code"| Parser["F# Parser"]
    FSI --> |"Type-checks code"| TypeChecker["F# Type Checker"]
    FSI --> |"Compiles to IL"| ILGen["IL Generator"]
    FSI --> |"Emits assembly"| AssemblyEmitter["Assembly Emitter\n(ILMultiInMemoryAssemblyEmitEnv)"]
    FSI --> |"Executes code"| Runtime["Runtime Execution"]
    FSI --> |"Pretty-prints results"| ValuePrinter["Value Printer\n(FsiValuePrinter)"]
    ValuePrinter --> |"Writes to console"| Output["Console Output\n(FsiConsoleOutput)"]
```

Sources: [src/Compiler/Interactive/fsi.fs:1-302](src/Compiler/Interactive/fsi.fs:1-302)

### Core Components Diagram

```mermaid
flowchart TB
    FSI["F# Interactive Shell Module"] --> HostConfig["Host Configuration\n(FsiEvaluationSessionHostConfig)"]
    FSI --> ValueRep["Value Representation"]
    ValueRep --> FsiValue["FsiValue"]
    ValueRep --> FsiBoundValue["FsiBoundValue"]
    FSI --> ValuePrinter["Value Printer\n(FsiValuePrinter)"]
    FSI --> AssemblyEmitter["Assembly Emission"]
    AssemblyEmitter --> ILMultiEmitEnv["ILMultiInMemoryAssemblyEmitEnv"]
    AssemblyEmitter --> ILEmitEnv["ILAssemblyEmitEnv"]
    FSI --> IO["Input/Output"]
    IO --> StdinSyphon["FsiStdinSyphon"]
    IO --> ConsoleOutput["FsiConsoleOutput"]
```

Sources: [src/Compiler/Interactive/fsi.fs:80-144](src/Compiler/Interactive/fsi.fs:80-144), [src/Compiler/Interactive/fsi.fs:490-494](src/Compiler/Interactive/fsi.fs:490-494), [src/Compiler/Interactive/fsi.fs:510-590](src/Compiler/Interactive/fsi.fs:510-590)

## Core Components

### Value Representation

FSI needs to represent and manipulate values resulting from evaluating F# expressions:

```mermaid
classDiagram
    class FsiValue {
        +ReflectionValue: obj
        +ReflectionType: Type
        +FSharpType: FSharpType
    }
    class FsiBoundValue {
        +Name: string
        +Value: FsiValue
    }
    FsiBoundValue --> FsiValue: Contains
```

* `FsiValue`: Represents a value in the FSI environment with its runtime representation and type information
* `FsiBoundValue`: Associates a name with an `FsiValue`, representing a named binding in the FSI session

Sources: [src/Compiler/Interactive/fsi.fs:80-92](src/Compiler/Interactive/fsi.fs:80-92)

### Host Configuration

The `FsiEvaluationSessionHostConfig` abstract class defines the interface for configuring the FSI environment:

```mermaid
classDiagram
    class FsiEvaluationSessionHostConfig {
        +FormatProvider: IFormatProvider
        +FloatingPointFormat: string
        +AddedPrinters: List~Choice~
        +ShowDeclarationValues: bool
        +ShowIEnumerable: bool
        +ShowProperties: bool
        +PrintSize: int
        +PrintDepth: int
        +PrintWidth: int
        +PrintLength: int
        +ReportUserCommandLineArgs(string[]): void
        +GetOptionalConsoleReadLine(bool): Option~func~
        +StartServer(string): void
        +EventLoopRun(): bool
        +EventLoopInvoke~T~(func): T
        +EventLoopScheduleRestart(): void
        +UseFsiAuxLib: bool
        +OnEvaluation: Event~EvaluationEventArgs~
    }
```

This abstract class provides configuration options for:
* Formatting control (providers, formats, display limits)
* Console input handling
* Event loop behavior
* Custom printers for specific types

Sources: [src/Compiler/Interactive/fsi.fs:510-590](src/Compiler/Interactive/fsi.fs:510-590)

### Value Printing

The `FsiValuePrinter` class handles pretty-printing of values in the FSI environment:

| Method | Purpose |
|--------|---------|
| `GetFsiPrintOptions` | Creates format options based on host configuration |
| `PrintValue` | Renders a value with its type into a formatted layout |
| `InvokeDeclLayout` | Generates layout for a type declaration |
| `FormatValue` | Converts a value to a formatted string |
| `InvokeExprPrinter` | Pretty-prints values from an expression |

Sources: [src/Compiler/Interactive/fsi.fs:594-805](src/Compiler/Interactive/fsi.fs:594-805)

### Assembly Emission

FSI compiles F# code to IL and loads it into the current AppDomain using these components:

```mermaid
classDiagram
    class ILMultiInMemoryAssemblyEmitEnv {
        +MapTypeRef(typeRef): ILTypeRef
        +ReverseMapTypeRef(typeRef): ILTypeRef
        +LookupTypeRef(typeRef): Type
        +LookupType(type): Type
        +AddTypeDef(asm, scopeRef, enc, typeDef): void
        +AddModuleDef(asm, scopeRef, moduleDef): void
        +IsLocalInternalType(typeRef): bool
        +IsLocalInternalMethod(methodRef): bool
        +IsLocalInternalField(fieldRef): bool
    }
    class ILAssemblyEmitEnv {
        <<enum>>
        SingleRefEmitAssembly
        MultipleInMemoryAssemblies
    }
    ILAssemblyEmitEnv --> ILMultiInMemoryAssemblyEmitEnv: References
```

* `ILMultiInMemoryAssemblyEmitEnv`: Manages emitting IL into multiple assemblies
* `ILAssemblyEmitEnv`: Represents the assembly emit environment (single vs. multiple)

Sources: [src/Compiler/Interactive/fsi.fs:303-493](src/Compiler/Interactive/fsi.fs:303-493)

### Console Input/Output

FSI interfaces with the console through:

* `FsiStdinSyphon`: Captures stdin input for error reporting and display
* `FsiConsoleOutput`: Manages writing to stdout and stderr, with colorized output

Sources: [src/Compiler/Interactive/fsi.fs:807-873](src/Compiler/Interactive/fsi.fs:807-873)

## Evaluation Process

The evaluation process in FSI follows these steps:

1. Parse the input F# code using the F# parser
2. Type-check the code using the F# type checker
3. Generate IL code using the F# code generator
4. Emit the IL into a dynamic assembly
5. Load and execute the assembly to evaluate the code
6. Capture the results using reflection
7. Pretty-print the results to the console

Sources: [src/Compiler/Interactive/fsi.fs:594-805](src/Compiler/Interactive/fsi.fs:594-805)

## Integration with F# Compiler Services

FSI integrates with the F# compiler services to provide intellisense, completion, and other editor features:

```mermaid
flowchart LR
    FSI["F# Interactive"] <--> FCS["FSharpChecker"]
    FCS --> Parser["Parsing Services"]
    FCS --> TypeChecker["Type Checking Services"]
    FCS --> Completion["Completion Provider"]
    FCS --> Symboluse["Symbol Use Analysis"]
```

The `FSharpChecker` provides services for:
* Parsing F# code
* Type checking
* Code completion
* Symbol information
* Error reporting

Sources: [src/Compiler/Service/FSharpCheckerResults.fs:1-812](src/Compiler/Service/FSharpCheckerResults.fs:1-812), [src/Compiler/Service/service.fs:103-267](src/Compiler/Service/service.fs:103-267)

## Extending FSI

FSI can be extended through the `FsiEvaluationSessionHostConfig` abstract class, which allows customization of:

* Pretty-printing behavior through custom printers
* Console interaction
* Event loop handling
* Custom formatting for specific types

Example extension points include:
* `AddedPrinters` property for custom type printing
* `GetOptionalConsoleReadLine` method for custom input handling
* `EventLoopRun` and related methods for custom event loops

Sources: [src/Compiler/Interactive/fsi.fs:510-590](src/Compiler/Interactive/fsi.fs:510-590)

## Scripting and Project Support

FSI has special handling for F# script files (`.fsx`):

* Script resolution through `#load` directives 
* Reference resolution through `#r` directives
* Package reference support through `#r "nuget:..."` syntax
* Support for custom dependency providers

Sources: [src/Compiler/Driver/CompilerOptions.fs:183-203](src/Compiler/Driver/CompilerOptions.fs:183-203), [src/Compiler/Driver/ParseAndCheckInputs.fs:57-70](src/Compiler/Driver/ParseAndCheckInputs.fs:57-70)

## Diagnostic Handling

FSI captures and reports diagnostics (errors and warnings) during evaluation:

* `FsiStdinSyphon` captures input for error context
* `PrintDiagnostic` method formats and displays errors
* Integration with the F# compiler's diagnostic system

Sources: [src/Compiler/Interactive/fsi.fs:807-850](src/Compiler/Interactive/fsi.fs:807-850)

## Testing Support

The codebase includes tests for FSI functionality:

* Project generation utilities for testing scripting support
* Tests for interactive evaluation
* Tests for command-line options specific to interactive mode

Sources: [tests/FSharp.Test.Utilities/ProjectGeneration.fs:1-45](tests/FSharp.Test.Utilities/ProjectGeneration.fs:1-45), [tests/FSharp.Compiler.ComponentTests/Scripting/Interactive.fs:1-14](tests/FSharp.Compiler.ComponentTests/Scripting/Interactive.fs:1-14)

## Summary

F# Interactive is a powerful REPL environment built on top of the F# compiler. It leverages the compiler's parsing, type checking, and code generation capabilities to provide an interactive coding experience. Its architecture is designed to support rich value printing, dynamic code evaluation, and integration with development tools.

---

# Page: Compiler Localization System

# Compiler Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Compiler/xlf/FSComp.txt.cs.xlf](src/Compiler/xlf/FSComp.txt.cs.xlf)
- [src/Compiler/xlf/FSComp.txt.de.xlf](src/Compiler/xlf/FSComp.txt.de.xlf)
- [src/Compiler/xlf/FSComp.txt.es.xlf](src/Compiler/xlf/FSComp.txt.es.xlf)
- [src/Compiler/xlf/FSComp.txt.fr.xlf](src/Compiler/xlf/FSComp.txt.fr.xlf)
- [src/Compiler/xlf/FSComp.txt.it.xlf](src/Compiler/xlf/FSComp.txt.it.xlf)
- [src/Compiler/xlf/FSComp.txt.ja.xlf](src/Compiler/xlf/FSComp.txt.ja.xlf)
- [src/Compiler/xlf/FSComp.txt.ko.xlf](src/Compiler/xlf/FSComp.txt.ko.xlf)
- [src/Compiler/xlf/FSComp.txt.pl.xlf](src/Compiler/xlf/FSComp.txt.pl.xlf)
- [src/Compiler/xlf/FSComp.txt.pt-BR.xlf](src/Compiler/xlf/FSComp.txt.pt-BR.xlf)
- [src/Compiler/xlf/FSComp.txt.ru.xlf](src/Compiler/xlf/FSComp.txt.ru.xlf)
- [src/Compiler/xlf/FSComp.txt.tr.xlf](src/Compiler/xlf/FSComp.txt.tr.xlf)
- [src/Compiler/xlf/FSComp.txt.zh-Hans.xlf](src/Compiler/xlf/FSComp.txt.zh-Hans.xlf)
- [src/Compiler/xlf/FSComp.txt.zh-Hant.xlf](src/Compiler/xlf/FSComp.txt.zh-Hant.xlf)

</details>



The F# compiler localization system enables the translation of compiler messages, errors, warnings, and other user-facing strings into multiple languages. This infrastructure makes F# more accessible to non-English speaking developers and provides a better experience for users worldwide.

For information about editor localization in Visual Studio, see [Editor Localization](#5.3).

## Overview

The localization system uses the XLIFF (XML Localization Interchange File Format) standard, a widely adopted format for localization interchange. English strings are defined in a resource file (`FSComp.resx`) and translations are stored in XLIFF files for each supported language in the `src/Compiler/xlf/` directory.

When the compiler needs to display a message to a user, it determines the appropriate language based on the system's culture settings and loads the corresponding localized text.

## XLIFF File Structure

Each supported language has its own XLIFF file following the naming pattern `FSComp.txt.[language-code].xlf`, where `[language-code]` is the culture code for the language (e.g., `zh-Hans` for Simplified Chinese).

### Structure Diagram

```mermaid
classDiagram
    class XLIFFDocument {
        +version: "1.2"
        +xmlns: "urn:oasis:names:tc:xliff:document:1.2"
    }
    class FileElement {
        +datatype: "xml"
        +source-language: "en"
        +target-language: "language-code"
        +original: "../FSComp.resx"
    }
    class BodyElement {
    }
    class TranslationUnit {
        +id: "message-id"
    }
    class SourceElement {
        +text: "English message"
    }
    class TargetElement {
        +state: "new|translated"
        +text: "Translated message"
    }
    class NoteElement {
        +text: "Context for translators"
    }
    
    XLIFFDocument --> FileElement
    FileElement --> BodyElement
    BodyElement --> TranslationUnit
    TranslationUnit --> SourceElement
    TranslationUnit --> TargetElement
    TranslationUnit --> NoteElement
```

Sources: `src/Compiler/xlf/FSComp.txt.zh-Hant.xlf`, `src/Compiler/xlf/FSComp.txt.zh-Hans.xlf`

### Example Translation Unit

Here's an example from the Traditional Chinese translation file:

```xml
<trans-unit id="alwaysUseTypedStringInterpolation">
  <source>Interpolated string contains untyped identifiers. Adding typed format specifiers is recommended.</source>
  <target state="translated">差補字串包含不具類型的識別項。建議新增具類型的格式規範。</target>
  <note />
</trans-unit>
```

Each `trans-unit` contains:
- `id`: A unique identifier for the message
- `source`: The original English text
- `target`: The translated text
- `state`: The translation state (new, translated, etc.)
- `note`: Optional notes for translators

Sources: `src/Compiler/xlf/FSComp.txt.zh-Hant.xlf:15-19`

## Message Categories and Naming Conventions

The localization system covers several categories of messages, identifiable by their ID prefixes:

| Prefix | Category | Example |
|--------|----------|---------|
| `build*` | Build-related messages | `buildDuplicateFile` |
| `chk*` | Type checking messages | `chkFeatureNotLanguageSupported` |
| `cs*` | Constraint solving messages | `csUnmanagedConstraintInconsistent` |
| `feature*` | Language feature messages | `featureNameOf` |
| `et*` | Type provider messages | `etProviderHasDesignerAssemblyException` |
| `container*` | Assembly-related messages | `containerDeprecated` |

These naming conventions help organize the thousands of messages in the compiler and make it easier to maintain the localization system.

Sources: `src/Compiler/xlf/FSComp.txt.zh-Hant.xlf:25-169`, `src/Compiler/xlf/FSComp.txt.zh-Hans.xlf:25-169`

## Message Parameters and Formatting

Many compiler messages include placeholders for dynamic content using .NET string formatting syntax with `{0}`, `{1}`, etc. For example:

```xml
<trans-unit id="chkFeatureNotLanguageSupported">
  <source>Feature '{0}' is not available in F# {1}. Please use language version {2} or greater.</source>
  <target state="translated">F# {1} 中無法使用 '{0}' 功能。請使用語言版本 {2} 或更新的版本。</target>
  <note />
</trans-unit>
```

At runtime, these placeholders are replaced with actual values:

```
Feature 'nameof' is not available in F# 4.0. Please use language version 4.1 or greater.
```

This approach allows messages to be translated once but used in many different contexts.

Sources: `src/Compiler/xlf/FSComp.txt.zh-Hant.xlf:80-85`

## Translation States

Each translation unit has a `state` attribute that indicates its status:

1. `new`: The string has not been translated yet
2. `translated`: The string has been translated
3. `needs-review`: The string needs review (e.g., after source changes)

Examples:

```xml
<!-- Translated string -->
<trans-unit id="alwaysUseTypedStringInterpolation">
  <source>Interpolated string contains untyped identifiers. Adding typed format specifiers is recommended.</source>
  <target state="translated">差補字串包含不具類型的識別項。建議新增具類型的格式規範。</target>
  <note />
</trans-unit>

<!-- New string needing translation -->
<trans-unit id="FieldNotContainedTypesDifferNullness">
  <source>Nullness warning: The module contains the field\n    {0}    \nbut its signature specifies\n    {1}    \nThe types differ in their nullness annotations</source>
  <target state="new">Nullness warning: The module contains the field\n    {0}    \nbut its signature specifies\n    {1}    \nThe types differ in their nullness annotations</target>
  <note />
</trans-unit>
```

Sources: `src/Compiler/xlf/FSComp.txt.zh-Hant.xlf:5-19`

## Resource Generation and Integration

The F# compiler localization system converts XLIFF files into .NET resource files and then into satellite assemblies that the compiler loads at runtime based on the user's culture settings.

```mermaid
flowchart TD
    A["XLIFF Files (FSComp.txt.*.xlf)"] --> B["Resource Generation"]
    B --> C["Satellite Assemblies (*.resources.dll)"]
    D["F# Compiler"] --> E["ResourceManager"]
    E --> C
    E --> F["Default Resources"]
    E --> G["Localized Message"]
    H["User's Culture"] --> E
```

When the compiler needs to display a message:
1. It identifies the message ID
2. The `ResourceManager` loads the appropriate resource based on the current culture
3. If a localized resource isn't available, it falls back to the default (English)
4. The message template is formatted with any parameters
5. The final message is displayed to the user

## Supported Languages

The F# compiler supports localization for the following languages:

| Language | Code | XLIFF File |
|----------|------|------------|
| Chinese (Simplified) | zh-Hans | FSComp.txt.zh-Hans.xlf |
| Chinese (Traditional) | zh-Hant | FSComp.txt.zh-Hant.xlf |
| Czech | cs | FSComp.txt.cs.xlf |
| French | fr | FSComp.txt.fr.xlf |
| German | de | FSComp.txt.de.xlf |
| Italian | it | FSComp.txt.it.xlf |
| Japanese | ja | FSComp.txt.ja.xlf |
| Korean | ko | FSComp.txt.ko.xlf |
| Polish | pl | FSComp.txt.pl.xlf |
| Portuguese (Brazil) | pt-BR | FSComp.txt.pt-BR.xlf |
| Russian | ru | FSComp.txt.ru.xlf |
| Spanish | es | FSComp.txt.es.xlf |
| Turkish | tr | FSComp.txt.tr.xlf |

Note that some strings in these languages may still appear in English if they haven't been translated yet (i.e., when their `state` attribute is "new").

Sources: `src/Compiler/xlf/`

## Localization Workflow

The typical workflow for localizing new strings in the F# compiler:

```mermaid
flowchart LR
    A["Add/Modify Strings in FSComp.resx"] --> B["Generate/Update XLIFF Files"]
    B --> C["Translate New/Modified Strings"]
    C --> D["Update Translation States"]
    D --> E["Build Resources into Satellite Assemblies"]
    E --> F["Ship with F# Compiler"]
```

1. Developers add or modify English strings in the primary resource file (`FSComp.resx`)
2. XLIFF files are updated with the new or modified strings (state="new")
3. Translators translate the strings
4. Translation states are updated to "translated"
5. Resources are built into satellite assemblies
6. The satellite assemblies are shipped with the F# compiler

## Adding a New Language

To add support for a new language:

1. Create a new XLIFF file following the naming pattern `FSComp.txt.[language-code].xlf`
2. Copy the structure from an existing XLIFF file
3. Update the `target-language` attribute
4. Initially set all `target` elements with state="new" and copy the source text
5. Translate the strings
6. Update the translation states to "translated"
7. Build the resources into a satellite assembly

## User Experience

The F# compiler automatically determines the appropriate language based on the user's system culture settings. No additional configuration is required. For example, a user with their system set to Japanese would see compiler messages in Japanese (when available) without any special setup.

This approach makes F# more accessible to developers worldwide by providing compiler messages in their preferred language.

---

# Page: FSharp.Core Library

# FSharp.Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/FSharp.Compiler.Service.Tests/SurfaceArea.fs](tests/FSharp.Compiler.Service.Tests/SurfaceArea.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs](tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs](tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs)
- [tests/FSharp.Core.UnitTests/LibraryTestFx.fs](tests/FSharp.Core.UnitTests/LibraryTestFx.fs)

</details>



## Purpose and Scope

The FSharp.Core library is the fundamental library that underpins all F# code. It contains the core types, functions, and modules that define the F# programming language's runtime behavior. This library implements F#'s functional programming model, providing essential constructs like discriminated unions, option types, computation expressions, and a rich set of higher-order functions.

This page provides an overview of the FSharp.Core library structure, its key components, and primary functionality. For more detailed information on specific Visual Studio F# tooling integration, see [Visual Studio Integration](#5) or for compiler-specific details, see [F# Compiler Core Architecture](#3).

## Library Overview

The FSharp.Core library serves several critical purposes in the F# ecosystem:

1. Provides the core types and functions that define F#'s type system
2. Implements F#'s functional programming patterns
3. Offers extensions to the .NET Base Class Library optimized for functional programming
4. Serves as the runtime support for F# language features

```mermaid
graph TD
    FSharpCore["FSharp.Core Library"] --> Core["Microsoft.FSharp.Core"]
    FSharpCore --> Collections["Microsoft.FSharp.Collections"]
    FSharpCore --> Control["Microsoft.FSharp.Control"]
    FSharpCore --> Linq["Microsoft.FSharp.Linq"]
    FSharpCore --> Reflection["Microsoft.FSharp.Reflection"]
    FSharpCore --> Quotations["Microsoft.FSharp.Quotations"]
    
    Core --> CoreTypes["Core Types"]
    Core --> OpsModule["Operators Module"]
    Core --> OptionMod["Option Module"]
    Core --> ValueOptionMod["ValueOption Module"]
    Core --> LangPrimitives["Language Primitives"]
    
    Collections --> SeqModule["Seq Module"]
    Collections --> ListModule["List Module"]
    Collections --> ArrayModule["Array Module"]
    Collections --> MapModule["Map Module"]
    Collections --> SetModule["Set Module"]
    
    Control --> AsyncModule["Async Module"]
    Control --> LazyType["Lazy<'T> Type"]
    Control --> EventModule["Event Module"]
    Control --> ObservableModule["Observable Module"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs]()

## Key Namespaces

The library is organized into several key namespaces:

| Namespace | Purpose |
|-----------|---------|
| Microsoft.FSharp.Core | Core types, operators, and language primitives |
| Microsoft.FSharp.Collections | Collection types and modules (List, Seq, Array, Map, Set) |
| Microsoft.FSharp.Control | Concurrency and control flow (Async, Event, Observable) |
| Microsoft.FSharp.Quotations | Support for code quotations |
| Microsoft.FSharp.Reflection | Runtime reflection extensions for F# types |
| Microsoft.FSharp.Linq | Support for LINQ and expression trees |

## Microsoft.FSharp.Core Namespace

### Core Types

The Microsoft.FSharp.Core namespace defines fundamental types that are central to F# programming:

```mermaid
graph LR
    CoreTypes["Core Types"] --> OptionType["Option<'T>"]
    CoreTypes --> ValueOptionType["ValueOption<'T>"]
    CoreTypes --> FSharpFunc["FSharpFunc<'T,'U>"]
    CoreTypes --> Result["Result<'T,'TError>"]
    CoreTypes --> Unit["Unit"]
    CoreTypes --> Choice["Choice<...>"]
    CoreTypes --> Ref["ref<'T>"]
    CoreTypes --> TypedTags["Typed Tags\n(Structs, Unions)"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs]()

### Option and ValueOption Types

The `Option<'T>` and `ValueOption<'T>` types provide a way to represent values that might not exist, serving as a type-safe alternative to null references:

```mermaid
graph TD
    OptionTypes["Option Types"] --> Option["Option<'T>"]
    OptionTypes --> ValueOption["ValueOption<'T>"]
    
    Option --> Some["Some value"]
    Option --> None["None"]
    
    ValueOption --> ValueSome["ValueSome value"]
    ValueOption --> ValueNone["ValueNone"]
    
    Option --> OptionModule["Option Module"]
    ValueOption --> ValueOptionModule["ValueOption Module"]
    
    subgraph "Option Functions"
        OptionModule --> map["map: ('T -> 'U) -> 'T option -> 'U option"]
        OptionModule --> bind["bind: ('T -> 'U option) -> 'T option -> 'U option"]
        OptionModule --> filter["filter: ('T -> bool) -> 'T option -> 'T option"]
        OptionModule --> defaultValue["defaultValue: 'T -> 'T option -> 'T"]
        OptionModule --> ofObj["ofObj: 'T -> 'T option (when 'T: null)"]
    end
    
    subgraph "ValueOption Functions"
        ValueOptionModule --> vmap["map: ('T -> 'U) -> 'T voption -> 'U voption"]
        ValueOptionModule --> vbind["bind: ('T -> 'U voption) -> 'T voption -> 'U voption"]
        ValueOptionModule --> vfilter["filter: ('T -> bool) -> 'T voption -> 'T voption"]
        ValueOptionModule --> vdefaultValue["defaultValue: 'T -> 'T voption -> 'T"]
        ValueOptionModule --> vofObj["ofObj: 'T -> 'T voption (when 'T: null)"]
    end
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:17-121](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:227-264]()

The Option module provides a rich set of functions for working with optional values:

| Function | Purpose | Example |
|----------|---------|---------|
| map | Transform the value inside Some | `Option.map (fun x -> x * 2) (Some 3)` → `Some 6` |
| bind | Chain option-returning operations | `Option.bind (fun x -> if x > 0 then Some(x*2) else None) (Some 3)` → `Some 6` |
| filter | Keep option value if it satisfies a predicate | `Option.filter (fun x -> x > 5) (Some 3)` → `None` |
| defaultValue | Extract value or use default | `Option.defaultValue 0 (Some 3)` → `3` |
| defaultWith | Extract value or compute default | `Option.defaultWith (fun () -> costly()) (Some 3)` → `3` |
| orElse | Provide a fallback option | `Option.orElse (Some 5) None` → `Some 5` |
| ofObj/toObj | Convert between option and reference types | `Option.ofObj "hello"` → `Some "hello"` |
| flatten | Flatten a nested option | `Option.flatten (Some (Some 1))` → `Some 1` |
| contains | Check if option contains a value | `Option.contains 1 (Some 1)` → `true` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:18-226]()

The ValueOption module provides an analogous set of functions for the ValueOption type, with the benefit of being based on a value type instead of a reference type, which can have performance benefits in certain scenarios.

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:242-470]()

### Operators Module

The Operators module provides a wide range of operators and functions for common operations in F#. This module is automatically opened in F# code, making these functions available without qualification.

```mermaid
graph TD
    OperatorsModule["Operators Module"] --> BasicOps["Basic Operators"]
    OperatorsModule --> MathOps["Mathematical Operators"]
    OperatorsModule --> TypeConvOps["Type Conversion Operators"]
    OperatorsModule --> StringOps["String Operators"]
    OperatorsModule --> CompOps["Comparison Operators"]
    OperatorsModule --> CheckedModule["Checked Submodule"]
    
    BasicOps --> id["id: 'T -> 'T"]
    BasicOps --> ignore["ignore: 'T -> unit"]
    BasicOps --> fst["fst: 'T1 * 'T2 -> 'T1"]
    BasicOps --> snd["snd: 'T1 * 'T2 -> 'T2"]
    BasicOps --> refCell["ref: 'T -> 'T ref"]
    BasicOps --> locks["lock: 'T -> (unit -> 'U) -> 'U"]
    
    MathOps --> abs["abs: ^T -> ^T"]
    MathOps --> sin["sin: float -> float"]
    MathOps --> cos["cos: float -> float"]
    MathOps --> tan["tan: float -> float"]
    MathOps --> exp["exp: ^T -> ^T"]
    MathOps --> log["log: ^T -> ^T"]
    MathOps --> sqrt["sqrt: ^T -> ^T"]
    
    TypeConvOps --> int["int: ^T -> int"]
    TypeConvOps --> float["float: ^T -> float"]
    TypeConvOps --> string["string: ^T -> string"]
    TypeConvOps --> char["char: ^T -> char"]
    TypeConvOps --> byte["byte: ^T -> byte"]
    
    CheckedModule --> checkedInt["int: ^T -> int (checked)"]
    CheckedModule --> checkedByte["byte: ^T -> byte (checked)"]
    CheckedModule --> checkedArithmetic["Checked arithmetic operations"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:20-692](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:36-1175](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs:12-330]()

#### Type Conversion Operators

The Operators module provides a comprehensive set of type conversion functions:

| Function | Purpose | Example |
|----------|---------|---------|
| int, int32 | Convert to Int32 | `int "42"` → `42` |
| int16 | Convert to Int16 | `int16 42` → `42s` |
| int64 | Convert to Int64 | `int64 42` → `42L` |
| float, double | Convert to Double | `float 42` → `42.0` |
| float32, single | Convert to Single | `float32 42` → `42.0f` |
| decimal | Convert to Decimal | `decimal 42` → `42M` |
| byte | Convert to Byte | `byte 42` → `42uy` |
| sbyte | Convert to SByte | `sbyte 42` → `42y` |
| char | Convert to Char | `char 65` → `'A'` |
| string | Convert to String | `string 42` → `"42"` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:264-563](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:38-1129]()

#### Mathematical Functions

The module includes standard mathematical functions:

| Function | Purpose | Example |
|----------|---------|---------|
| abs | Absolute value | `abs -42` → `42` |
| sqrt | Square root | `sqrt 16.0` → `4.0` |
| sin, cos, tan | Trigonometric functions | `sin (Math.PI/2.0)` → `1.0` |
| log, log10 | Logarithmic functions | `log 2.718` → `1.0` |
| exp | Exponential function | `exp 1.0` → `2.718...` |
| ceil | Ceiling function | `ceil 3.14` → `4.0` |
| floor | Floor function | `floor 3.14` → `3.0` |
| round | Rounding function | `round 3.5` → `4.0` |
| pown | Power function | `pown 2.0 3` → `8.0` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:174-590](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:296-603]()

#### Checked Arithmetic Submodule

The `Operators.Checked` submodule provides versions of arithmetic and conversion operations that check for overflow conditions and throw exceptions rather than silently wrapping around:

```csharp
// Regular (wrapping) arithmetic
let a = System.Int32.MaxValue + 1  // Results in Int32.MinValue (-2147483648)

// Checked arithmetic
open Microsoft.FSharp.Core.Operators.Checked
let b = System.Int32.MaxValue + 1  // Throws System.OverflowException
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs:12-329]()

### Runtime Support Types

FSharp.Core includes several types that provide runtime support for F# language features:

1. **FSharpFunc<'T,'U>** - Represents F# function values
2. **Lazy<'T>** - Supports lazy evaluation
3. **FSharpRef<'T>** - Represents mutable reference cells

#### Lazy<'T> Type

The `Lazy<'T>` type implements lazy evaluation, allowing computations to be deferred until their results are needed:

```mermaid
graph LR
    LazyType["Lazy<'T>"] --> Create["Create(fun () -> ...)"]
    LazyType --> CreateFromValue["CreateFromValue(value)"]
    LazyType --> Force["Force()"]
    LazyType --> Value["Value"]
    LazyType --> IsValueCreated["IsValueCreated"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs:14-133]()

The Lazy<'T> type provides the following key operations:

| Operation | Purpose | Example |
|-----------|---------|---------|
| Create | Create a lazy computation | `Lazy.Create(fun () -> expensiveComputation())` |
| CreateFromValue | Create from pre-computed value | `Lazy.CreateFromValue(42)` |
| Force | Force evaluation and get value | `lazyValue.Force()` |
| Value | Get value (forces evaluation if needed) | `lazyValue.Value` |
| IsValueCreated | Check if value is already computed | `if not lazyValue.IsValueCreated then ...` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs:16-102]()

## Dynamic Operators

FSharp.Core provides support for dynamic operations through the `LanguagePrimitives` module:

```mermaid
graph TD
    LangPrimitives["LanguagePrimitives"] --> ExplicitDynamic["ExplicitDynamic<'T,'U>"]
    LangPrimitives --> CheckedExplicitDynamic["CheckedExplicitDynamic<'T,'U>"]
    LangPrimitives --> EqualityDynamic["EqualityDynamic"]
    LangPrimitives --> InequalityDynamic["InequalityDynamic"]
```

These primitives enable dynamic type conversion and comparison, supporting F#'s statically resolved type parameters and operator overloading.

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:31-51](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:1181-1194]()

## Best Practices

When working with FSharp.Core:

1. **Version Compatibility**: Be careful about FSharp.Core versioning in applications and libraries.
2. **Option Types**: Prefer options over null references for better type safety.
3. **Checked Arithmetic**: Use `Operators.Checked` when overflow is a concern.
4. **Higher-Order Functions**: Leverage the rich set of higher-order functions in collection modules.
5. **Lazy Evaluation**: Use `Lazy<'T>` for expensive computations that might not be needed.

## Performance Considerations

1. **ValueOption vs. Option**: Use `ValueOption<'T>` when working with large numbers of optional values to reduce GC pressure.
2. **Inline Functions**: Many FSharp.Core functions are marked `inline` to enable better performance through specialization.
3. **Tail Recursion**: Recursive functions in modules like List and Seq are often tail-recursive to avoid stack overflows.
4. **Lazy Initialization**: Be mindful of thread safety with lazy values; the built-in `Lazy<'T>` type is thread-safe by default.

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:227-470]()

---

# Page: Core Operators and Types

# Core Operators and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/FSharp.Compiler.Service.Tests/SurfaceArea.fs](tests/FSharp.Compiler.Service.Tests/SurfaceArea.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs](tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs](tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs)
- [tests/FSharp.Core.UnitTests/LibraryTestFx.fs](tests/FSharp.Core.UnitTests/LibraryTestFx.fs)

</details>



This document provides a detailed overview of the core operators and fundamental types provided by the FSharp.Core library. These operators and types form the foundation of F# programming, providing essential functionality for data conversion, mathematical operations, comparisons, and other common programming tasks.

## Overview

FSharp.Core contains a rich set of operators and types that are available without explicit module qualification in F# code. These include:

- Type conversion operators (int, float, string, etc.)
- Mathematical operations (sin, cos, log, etc.)
- Comparison operators (compare, max, min, etc.)
- Special values (infinity, nan, etc.)
- Functional operators (id, ignore, etc.)
- Option and ValueOption types and their operations
- Lazy evaluation types and functions

```mermaid
graph TD
    subgraph "FSharp.Core Operators and Types"
        CoreOp["Core Operators"]
        TypeConv["Type Conversion"]
        MathOp["Mathematical Operations"]
        CompOp["Comparison Operators"]
        SpecialVal["Special Values"]
        FuncOp["Functional Operators"]
        CheckedOp["Checked Operators"]
        
        CoreTypes["Core Types"]
        OptionType["Option Types"]
        LazyType["Lazy Evaluation"]
        OtherTypes["Other Core Types"]
        
        CoreOp --> TypeConv
        CoreOp --> MathOp
        CoreOp --> CompOp
        CoreOp --> SpecialVal
        CoreOp --> FuncOp
        CoreOp --> CheckedOp
        
        CoreTypes --> OptionType
        CoreTypes --> LazyType
        CoreTypes --> OtherTypes
    end
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs]()

## Type Conversion Operators

F# provides a comprehensive set of operators for converting between different primitive types. These operators handle type conversions with appropriate overflow behavior depending on whether they're in the default or checked context.

```mermaid
flowchart LR
    subgraph "Type Conversion Operators"
        direction LR
        String["string"]
        Int["int/int32"]
        Int16["int16"]
        Int64["int64"]
        Byte["byte"]
        SByte["sbyte"]
        Float["float/double"]
        Float32["float32/single"]
        Decimal["decimal"]
        Char["char"]
        Bool["bool"]
        NativeInt["nativeint"]
        UNativeInt["unativeint"]
        UInt32["uint32"]
        UInt64["uint64"]
        UInt16["uint16"]
    end
    
    String --"int"--> Int
    String --"float"--> Float
    Int --"string"--> String
    Int --"float"--> Float
    Int --"int64"--> Int64
    Int --"byte"--> Byte
    Int --"char"--> Char
    Float --"int"--> Int
    Float --"string"--> String
    Float --"decimal"--> Decimal
    Decimal --"int"--> Int
    Decimal --"float"--> Float
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:430-490](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:39-438](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:72-562]()

### Common Type Conversion Operators

| Operator | Description | Example Usage |
|----------|-------------|--------------|
| `int` / `int32` | Converts to 32-bit integer | `int "42"` → `42` |
| `int16` | Converts to 16-bit integer | `int16 42` → `42s` |
| `int64` | Converts to 64-bit integer | `int64 42` → `42L` |
| `byte` | Converts to unsigned byte | `byte 42` → `42uy` |
| `sbyte` | Converts to signed byte | `sbyte 42` → `42y` |
| `float` / `double` | Converts to double-precision float | `float 42` → `42.0` |
| `float32` / `single` | Converts to single-precision float | `float32 42` → `42.0f` |
| `decimal` | Converts to decimal | `decimal 42` → `42M` |
| `char` | Converts to character | `char 65` → `'A'` |
| `string` | Converts to string | `string 42` → `"42"` |
| `nativeint` | Converts to native integer | `nativeint 42` → `42n` |
| `unativeint` | Converts to unsigned native integer | `unativeint 42` → `42un` |
| `uint16` | Converts to unsigned 16-bit integer | `uint16 42` → `42us` |
| `uint32` / `uint` | Converts to unsigned 32-bit integer | `uint32 42` → `42u` |
| `uint64` | Converts to unsigned 64-bit integer | `uint64 42` → `42UL` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:39-438](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:72-562]()

### Checked Operators

F# provides "checked" versions of operators that throw exceptions on overflow, rather than wrapping around. These operators are in the `Operators.Checked` module.

```mermaid
graph TD
    subgraph "Operators"
        Default["Default Operators<br>(Wrap on overflow)"]
        Checked["Checked Operators<br>(Throw on overflow)"]
    end
    
    Default -- "int 2147483648.0 → -2147483648" --> OverflowWrap["Overflow Wraps"]
    Checked -- "Checked.int 2147483648.0 → OverflowException" --> OverflowThrow["Overflow Throws Exception"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs:12-330](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:847-1164]()

## Mathematical Operators

F# includes a full set of mathematical operators for performing calculations.

### Basic Arithmetic

The standard arithmetic operators (`+`, `-`, `*`, `/`, `%`) work on all numeric types.

### Trigonometric Functions

| Function | Description | Example |
|----------|-------------|---------|
| `sin` | Sine of an angle (radians) | `sin 0.5` → `0.479425538604203` |
| `cos` | Cosine of an angle (radians) | `cos 1.0` → `0.54030230586813977` |
| `tan` | Tangent of an angle (radians) | `tan 1.0` → `1.5574077246549023` |
| `asin` | Arc sine (inverse of sine) | `asin 0.5` → `0.52359877559829893` |
| `acos` | Arc cosine (inverse of cosine) | `acos 0.3` → `1.2661036727794992` |
| `atan` | Arc tangent (inverse of tangent) | `atan 1.0` → `0.78539816339744828` |
| `atan2` | Arc tangent of y/x | `atan2 1.0 1.0` → `0.78539816339744828` |
| `sinh` | Hyperbolic sine | `sinh 1.0` → `1.1752011936438014` |
| `cosh` | Hyperbolic cosine | `cosh 1.0` → `1.5430806348152437` |
| `tanh` | Hyperbolic tangent | `tanh 0.8` → `0.66403677026784902` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:188-417](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:728-946]()

### Logarithmic and Exponential Functions

| Function | Description | Example |
|----------|-------------|---------|
| `log` | Natural logarithm (base e) | `log 10.0` → `2.3025850929940459` |
| `log10` | Base 10 logarithm | `log10 10.0` → `1.0` |
| `exp` | Exponential function (e^x) | `exp 2.0` → `7.38905609893065` |
| `pown` | Raise a number to an integer power | `pown 10 2` → `100` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:526-538](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:296-317](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:488-518]()

### Rounding Functions

| Function | Description | Example |
|----------|-------------|---------|
| `round` | Round to the nearest integer | `round 3.7` → `4.0` |
| `ceil` | Round up to the nearest integer | `ceil 3.1` → `4.0` |
| `floor` | Round down to the nearest integer | `floor 3.7` → `3.0` |
| `truncate` | Discard the fractional part | `truncate 3.7` → `3.0` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:319-341](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:578-590](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:550-603](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:948-960]()

### Other Mathematical Functions

| Function | Description | Example |
|----------|-------------|---------|
| `abs` | Absolute value | `abs -10` → `10` |
| `sign` | Sign of a number (-1, 0, or 1) | `sign -10` → `-1` |
| `sqrt` | Square root | `sqrt 25.0` → `5.0` |
| `max` | Maximum of two values | `max 10 20` → `20` |
| `min` | Minimum of two values | `min 10 20` → `10` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:173-187](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:324-417](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:652-726](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:810-819]()

## Special Values

F# includes special values for common mathematical constants and special floating-point values.

| Value | Description | Type |
|-------|-------------|------|
| `infinity` | Positive infinity | `float` |
| `infinityf` | Positive infinity | `float32` |
| `nan` | Not a number | `float` |
| `nanf` | Not a number | `float32` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:656-692](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:359-370]()

## Functional Operators

F# provides functional programming operators that are commonly used in functional code.

```mermaid
flowchart LR
    subgraph "Functional Operators"
        ID["id<br>(Identity)"]
        IGNORE["ignore<br>(Discard results)"]
        BOX["box<br>(Convert to obj)"]
        LOCK["lock<br>(Thread safety)"]
        REF["ref<br>(Create reference)"]
        FSTandSND["fst/snd<br>(Tuple access)"]
        HASH["hash<br>(Compute hash code)"]
    end
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:249-262](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:592-605](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:620-643](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:476-540](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:634-644](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:796-809]()

### Common Functional Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `id` | Identity function | `id 42` → `42` |
| `ignore` | Discard a value | `ignore 42` → `()` |
| `box` | Convert to object type | `box 42` → `42` (as `obj`) |
| `unbox` | Convert from object type | `unbox<int> (box 42)` → `42` |
| `ref` | Create a mutable reference cell | `ref 42` → `{contents = 42}` |
| `incr` | Increment a reference cell | `let r = ref 42; incr r` → `r` is now `{contents = 43}` |
| `decr` | Decrement a reference cell | `let r = ref 42; decr r` → `r` is now `{contents = 41}` |
| `fst` | Get first element of a tuple | `fst (1, 2)` → `1` |
| `snd` | Get second element of a tuple | `snd (1, 2)` → `2` |
| `lock` | Execute code with locking | `lock syncRoot (fun () -> ...)` |
| `hash` | Compute hash code | `hash "hello"` → hash code as `int` |
| `compare` | Compare values | `compare 1 2` → `-1` |
| `typeof` | Get type information | `typeof<int>` → `System.Int32` type |
| `sizeof` | Get size of a type | `sizeof<int>` → `4` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:620-643](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:444-457](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:273-294](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:524-540](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:775-794](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:962-974]()

### Error Handling

F# provides functions for raising exceptions and handling errors.

| Function | Description | Example |
|----------|-------------|---------|
| `raise` | Raise an exception | `raise (InvalidOperationException())` |
| `reraise` | Re-raise the current exception | `try ... with e -> ... reraise()` |
| `failwith` | Raise a generic `System.Exception` | `failwith "Operation failed"` |
| `invalidArg` | Raise an `ArgumentException` | `invalidArg "paramName" "message"` |
| `nullArg` | Raise an `ArgumentNullException` | `nullArg "paramName"` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:540-549](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:270-272](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:484-485](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:520-523](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:541-549]()

## Option Types

F# provides Option types for representing values that might not exist. There are two versions: reference-based (`option`) and value-based (`voption`).

```mermaid
flowchart TD
    subgraph "Option Types"
        Option["Option<'T><br>(Reference type)"]
        ValueOption["ValueOption<'T><br>(Value type)"]
        
        Option -- "Contains" --> SomeOption["Some value<br>or<br>None"]
        ValueOption -- "Contains" --> SomeValueOption["ValueSome value<br>or<br>ValueNone"]
    end
    
    subgraph "Option Module Functions"
        Map["map<br>bind<br>map2<br>map3"]
        Filter["filter<br>contains"]
        Default["defaultValue<br>defaultWith"]
        OrElse["orElse<br>orElseWith"]
        Flatten["flatten"]
        Conversion["ofObj/toObj<br>ofNullable/toNullable<br>ofOption/toOption"]
    end
    
    Option --> Map
    Option --> Filter
    Option --> Default
    Option --> OrElse
    Option --> Flatten
    Option --> Conversion
    
    ValueOption --> Map
    ValueOption --> Filter
    ValueOption --> Default
    ValueOption --> OrElse
    ValueOption --> Flatten
    ValueOption --> Conversion
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:23-470]()

### Option Functions

Both `Option` and `ValueOption` modules provide similar functions:

| Function | Description | Example |
|----------|-------------|---------|
| `map` | Apply function to the value if Some | `Option.map (fun x -> x * 2) (Some 3)` → `Some 6` |
| `bind` | Apply function returning option | `Option.bind (fun x -> Some(x * 2)) (Some 3)` → `Some 6` |
| `map2` | Apply 2-argument function to two options | `Option.map2 (+) (Some 1) (Some 2)` → `Some 3` |
| `map3` | Apply 3-argument function to three options | `Option.map3 (fun x y z -> x + y + z) (Some 1) (Some 2) (Some 3)` → `Some 6` |
| `iter` | Apply action if Some | `Option.iter (printfn "%d") (Some 3)` |
| `filter` | Keep value if predicate is true | `Option.filter (fun x -> x > 0) (Some 3)` → `Some 3` |
| `contains` | Check if option has specific value | `Option.contains 3 (Some 3)` → `true` |
| `defaultValue` | Use default if None | `Option.defaultValue 0 (Some 3)` → `3` |
| `defaultWith` | Compute default if None | `Option.defaultWith (fun () -> 0) (Some 3)` → `3` |
| `orElse` | Use alternate option if None | `Option.orElse (Some 2) (Some 3)` → `Some 3` |
| `orElseWith` | Compute alternate if None | `Option.orElseWith (fun () -> Some 2) (Some 3)` → `Some 3` |
| `flatten` | Flatten nested option | `Option.flatten (Some (Some 3))` → `Some 3` |
| `toObj`/`ofObj` | Convert from/to nullable object | `Option.ofObj "hello"` → `Some "hello"` |
| `toNullable`/`ofNullable` | Convert from/to Nullable<T> | `Option.ofNullable (Nullable 3)` → `Some 3` |
| `toValueOption`/`ofValueOption` | Convert between options | `Option.toValueOption (Some 3)` → `ValueSome 3` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:23-226](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:227-470]()

## Lazy Evaluation

F# provides built-in support for lazy evaluation via the `Lazy<'T>` type and related functions.

```mermaid
stateDiagram-v2
    [*] --> Unforced: "Create lazy value"
    Unforced --> Evaluating: "Force() or Value access"
    Evaluating --> Forced: "Computation completes"
    Evaluating --> Exception: "Computation throws"
    Exception --> [*]
    Forced --> [*]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs:16-133]()

### Lazy Functions

| Function | Description | Example |
|----------|-------------|---------|
| `Lazy.Create` | Create a lazy computation | `Lazy.Create(fun () -> expensiveOp())` |
| `Lazy.CreateFromValue` | Create from existing value | `Lazy.CreateFromValue(42)` |
| `Lazy.Force` | Force evaluation and return value | `lazyValue.Force()` |
| `Value` property | Get value (forces evaluation) | `lazyValue.Value` |
| `IsValueCreated` property | Check if already evaluated | `lazyValue.IsValueCreated` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs:16-133]()

## Standard Input/Output

F# provides easy access to standard input/output streams.

| Stream | Description |
|--------|-------------|
| `stdin` | Standard input stream |
| `stdout` | Standard output stream |
| `stderr` | Standard error stream |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:820-832]()

## Type Testing and Reflection

F# includes operators for type information and reflection.

| Operator | Description | Example |
|----------|-------------|---------|
| `typeof<'T>` | Get the System.Type for a type | `typeof<int>` → `System.Int32` |
| `typedefof<'T>` | Get the type definition | `typedefof<int list>` → type def for List<T> |
| `sizeof<'T>` | Get the size of a value type | `sizeof<int>` → `4` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:775-794](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:962-987]()

## Array and Collection Operators

F# provides operators for working with arrays and collections.

| Operator | Description |
|----------|-------------|
| `Array slice` | Get a slice of an array | `arr.[start..end]` |
| `String slice` | Get a slice of a string | `str.[start..end]` |
| `2D array slice` | Get a slice of a 2D array | `arr2D.[rows, cols]` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:42-142]()

## Summary

The core operators and types in FSharp.Core provide the essential functionality needed for F# programming. They include type conversions, mathematical operations, comparison operators, functional programming constructs, option types, and lazy evaluation. Understanding these core components is fundamental to effective F# programming.

---

# Page: Visual Studio Integration

# Visual Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FSharpBuild.Directory.Build.props](FSharpBuild.Directory.Build.props)
- [buildtools/fslex/fslex.fsproj](buildtools/fslex/fslex.fsproj)
- [buildtools/fsyacc/fsyacc.fsproj](buildtools/fsyacc/fsyacc.fsproj)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj)
- [tests/FSharp.Core.UnitTests/FSharp.Core.UnitTests.fsproj](tests/FSharp.Core.UnitTests/FSharp.Core.UnitTests.fsproj)
- [vsintegration/src/FSharp.Editor/Common/Error.fs](vsintegration/src/FSharp.Editor/Common/Error.fs)
- [vsintegration/src/FSharp.Editor/Common/Vs.fs](vsintegration/src/FSharp.Editor/Common/Vs.fs)
- [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj](vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj)
- [vsintegration/src/FSharp.Editor/FSharp.Editor.resx](vsintegration/src/FSharp.Editor/FSharp.Editor.resx)
- [vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs](vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs)
- [vsintegration/src/FSharp.Editor/Options/EditorOptions.fs](vsintegration/src/FSharp.Editor/Options/EditorOptions.fs)
- [vsintegration/src/FSharp.LanguageService.Base/FSharp.LanguageService.Base.csproj](vsintegration/src/FSharp.LanguageService.Base/FSharp.LanguageService.Base.csproj)
- [vsintegration/src/FSharp.LanguageService/BackgroundRequests.fs](vsintegration/src/FSharp.LanguageService/BackgroundRequests.fs)
- [vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj](vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj)
- [vsintegration/src/FSharp.LanguageService/FSharpSource.fs](vsintegration/src/FSharp.LanguageService/FSharpSource.fs)
- [vsintegration/src/FSharp.LanguageService/IProjectSite.fs](vsintegration/src/FSharp.LanguageService/IProjectSite.fs)
- [vsintegration/src/FSharp.LanguageService/LanguageServiceConstants.fs](vsintegration/src/FSharp.LanguageService/LanguageServiceConstants.fs)
- [vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs](vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs)
- [vsintegration/src/FSharp.UIResources/Strings.Designer.cs](vsintegration/src/FSharp.UIResources/Strings.Designer.cs)
- [vsintegration/src/FSharp.UIResources/Strings.resx](vsintegration/src/FSharp.UIResources/Strings.resx)
- [vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj](vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj)
- [vsintegration/tests/MockTypeProviders/DummyProviderForLanguageServiceTesting/DummyProviderForLanguageServiceTesting.fsproj](vsintegration/tests/MockTypeProviders/DummyProviderForLanguageServiceTesting/DummyProviderForLanguageServiceTesting.fsproj)
- [vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs](vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs)
- [vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj](vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj)
- [vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj](vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj)

</details>



This document provides a technical overview of the F# Visual Studio integration architecture. It covers the main components responsible for providing F# language features in Visual Studio, their relationships, and how they interact with Visual Studio's extensibility system. For information about specific editor features, see [F# Editor Features](#5.1).

## Architecture Overview

The F# Visual Studio integration consists of several interconnected components that collectively provide an F# development environment within Visual Studio. The architecture follows Visual Studio's extensibility model for language services.

```mermaid
graph TB
    subgraph "Visual Studio"
        VS["Host Environment"]
    end
    
    subgraph "F# Integration Components"
        FSharpPackage["FSharpPackage"]
        FSharpLanguageService["FSharpLanguageService"]
        EditorOptions["EditorOptions"]
        FSharpWorkspaceService["IFSharpWorkspaceService"]
        FSharpProjectOptionsManager["FSharpProjectOptionsManager"]
        FSharpChecker["FSharpChecker"]
        MetadataAsSource["FSharpMetadataAsSourceService"]
    end
    
    subgraph "Editor Features"
        Classification["Classification Service"]
        Completion["Completion Provider"]
        QuickInfo["QuickInfo Provider"]
        Navigation["Navigation Services"]
        CodeFixes["Code Fixes"]
        Formatting["Formatting Services"]
        TaskList["Task List Service"]
        StructureGuide["Block Structure Service"]
        Debugging["Debugging Services"]
    end
    
    VS --> FSharpPackage
    FSharpPackage --> FSharpLanguageService
    FSharpLanguageService --> FSharpWorkspaceService
    FSharpWorkspaceService --> FSharpChecker
    FSharpWorkspaceService --> FSharpProjectOptionsManager
    FSharpWorkspaceService --> MetadataAsSource
    FSharpLanguageService --> EditorOptions
    
    FSharpLanguageService --> Classification
    FSharpLanguageService --> Completion
    FSharpLanguageService --> QuickInfo
    FSharpLanguageService --> Navigation
    FSharpLanguageService --> CodeFixes
    FSharpLanguageService --> Formatting
    FSharpLanguageService --> TaskList
    FSharpLanguageService --> StructureGuide
    FSharpLanguageService --> Debugging
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:270-333](), [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:66-155]()

## Primary Components

### FSharpPackage

`FSharpPackage` serves as the main entry point for F# integration with Visual Studio. This class inherits from `AbstractPackage<FSharpPackage, FSharpLanguageService>` and is decorated with Visual Studio-specific attributes that register:

- File extensions (.fs, .fsi, .fsscript, .fsx, .ml, .mli)
- Editor factories
- Language service capabilities
- Option pages
- Tool windows (including F# Interactive)

The package is responsible for initializing components, connecting to Visual Studio services, and handling solution events.

```mermaid
classDiagram
    class FSharpPackage {
        -vfsiToolWindow: FsiToolWindow
        -solutionEventsOpt: Option~FSharpSolutionEvents~
        +InitializeAsync(cancellationToken, progress): Task
        +CreateLanguageService(): FSharpLanguageService
        +CreateEditorFactories(): IVsEditorFactory seq
        +RegisterMiscellaneousFilesWorkspaceInformation(miscFilesWorkspace)
    }
    class AbstractPackage {
        +RoslynLanguageName: string
        +CreateLanguageService()
        +CreateEditorFactories()
    }
    AbstractPackage <|-- FSharpPackage
    FSharpPackage --> FSharpLanguageService : creates
    FSharpPackage --> "FSharpEditorFactory" : creates
    FSharpPackage --> "FsharpWorkspaceProjectContextFactory" : uses
    FSharpPackage --> "SingleFileWorkspaceMap" : creates
    FSharpPackage --> "LegacyProjectWorkspaceMap" : creates
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:271-426]()

### FSharpLanguageService

`FSharpLanguageService` implements the core language functionality, acting as a bridge between Visual Studio and the F# compiler. It extends `AbstractLanguageService<FSharpPackage, FSharpLanguageService>` and handles initialization of features such as:

- Syntax highlighting
- Code completion
- Navigation
- Code fixes
- Tooltips
- Outlining

```csharp
[Guid(FSharpConstants.languageServiceGuidString)]
internal class FSharpLanguageService : AbstractLanguageService<FSharpPackage, FSharpLanguageService>
{
    // Provides language functionality
}
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:428-470]()

### FSharpWorkspaceService

`FSharpWorkspaceService` is a crucial component responsible for creating and providing access to:

1. The F# compiler instance (`FSharpChecker`)
2. Project options management (`FSharpProjectOptionsManager`)
3. Metadata access services

A factory pattern ensures there is only one instance of the F# checker shared across the service to maintain performance.

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:50-236]()

### FSharpChecker

`FSharpChecker` is the core language service from the F# compiler that provides:

- Parsing
- Type checking
- Error reporting
- Symbol information
- Code completions

The checker is configured with various options based on editor settings, such as:

- Parallel reference resolution
- Live buffer usage
- Cross-project references
- Type checking optimizations

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:110-216]()

## Configuration and Options

The F# editor provides extensive configuration options through the `EditorOptions` class. These settings affect the behavior of the language service and editor features.

```mermaid
graph TB
    EditorOptions["EditorOptions"]
    IntelliSense["IntelliSenseOptions"]
    QuickInfo["QuickInfoOptions"]
    CodeFixes["CodeFixesOptions"]
    Performance["LanguageServicePerformanceOptions"]
    Advanced["AdvancedOptions"]
    Formatting["FormattingOptions"]
    
    EditorOptions --> IntelliSense
    EditorOptions --> QuickInfo
    EditorOptions --> CodeFixes
    EditorOptions --> Performance
    EditorOptions --> Advanced
    EditorOptions --> Formatting
    
    subgraph "IntelliSense Settings"
        ShowAfterChar["ShowAfterCharIsTyped"]
        ShowAfterDelete["ShowAfterCharIsDeleted"]
        UnopenedSymbols["IncludeSymbolsFromUnopenedNamespacesOrModules"]
        EnterKey["EnterKeySetting"]
        GenerateMethod["GenerateBodyForOverriddenMethod"]
    end
    
    subgraph "Performance Settings"
        CrossProject["EnableInMemoryCrossProjectReferences"]
        ParallelRef["EnableParallelReferenceResolution"]
        FastFind["EnableFastFindReferencesAndRename"]
        PartialCheck["EnablePartialTypeChecking"]
        LiveBuffers["IsUseLiveBuffersEnabled"]
    end
    
    IntelliSense --> ShowAfterChar
    IntelliSense --> ShowAfterDelete
    IntelliSense --> UnopenedSymbols
    IntelliSense --> EnterKey
    IntelliSense --> GenerateMethod
    
    Performance --> CrossProject
    Performance --> ParallelRef
    Performance --> FastFind
    Performance --> PartialCheck
    Advanced --> LiveBuffers
```

Sources: [vsintegration/src/FSharp.Editor/Options/EditorOptions.fs:14-282]()

### Option Pages

F# options are presented to users through Visual Studio option pages, which are registered through attributes on the `FSharpPackage` class:

```csharp
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.IntelliSenseOptionPage>, "F#", null, "IntelliSense", "6008", "IntelliSensePageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.QuickInfoOptionPage>, "F#", null, "QuickInfo", "6009", "QuickInfoPageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.CodeFixesOptionPage>, "F#", null, "Code Fixes", "6010", "CodeFixesPageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.LanguageServicePerformanceOptionPage>, "F#", null, "Performance", "6011", "PerformancePageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.AdvancedSettingsOptionPage>, "F#", null, "Advanced", "6012", "AdvancedPageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.FormattingOptionPage>, "F#", null, "Formatting", "6014", "FormattingPageKeywords")]
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:286-296]()

## Editor Features

The F# editor provides a comprehensive set of features for editing F# code in Visual Studio. These features are implemented as components in the `FSharp.Editor` project.

### Classification and Syntax Highlighting

F# provides custom syntax highlighting through the `ClassificationService` and related definitions. This includes special colorization for:

- F# functions
- Mutable variables and reference cells
- Printf format strings
- Disposable types and values
- Properties

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:66-68](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:141-274]()

### IntelliSense and Completion

Code completion is provided by a set of providers:

- `CompletionProvider` - Standard code completion
- `HashDirectiveCompletionProvider` - Completion for #directives
- `SignatureHelp` - Method parameter information

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:80-85]()

### Navigation

Navigation features enable moving through code:

- `GoToDefinitionService` - Navigate to symbol definitions
- `NavigableSymbolsService` - Provide navigable symbols
- `NavigationBarItemService` - Show navigation bar
- `NavigateToSearchService` - Search for symbols
- `FindUsagesService` - Find all references

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:88-94]()

### Code Fixes and Refactoring

F# provides numerous code fixes and refactorings through implementers of `IFSharpCodeFix`:

- Add missing elements (parameters, keywords, etc.)
- Change type annotations
- Convert expressions (C# to F# syntax)
- Simplify code
- Remove unused declarations

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:106-147]()

### Diagnostics

Custom diagnostics analyze code for issues:

- `UnnecessaryParenthesesDiagnosticAnalyzer` - Detect redundant parentheses
- `DocumentDiagnosticAnalyzer` - General document diagnostics
- `SimplifyNameDiagnosticAnalyzer` - Find opportunities to simplify names
- `UnusedDeclarationsAnalyzer` - Detect unused declarations
- `UnusedOpensDiagnosticAnalyzer` - Find unused open statements

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:73-77]()

## F# Interactive Integration

F# Interactive (FSI) is integrated into Visual Studio through a tool window registered by the `FSharpPackage`. The integration includes:

- `FsiToolWindow` - The interactive REPL window
- `FsiConsoleWindowPackage` - Package handling integration
- `FsiPropertyPage` - Configuration options

```csharp
[ProvideToolWindow(typeof<FSharp.Interactive.FsiToolWindow>,
                  Orientation = ToolWindowOrientation.Bottom,
                  Style = VsDockStyle.Tabbed,
                  PositionX = 0,
                  PositionY = 0,
                  Width = 360,
                  Height = 120,
                  Window = "34E76E81-EE4A-11D0-AE2E-00A0C90FFFC3")]
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:276-285](), [vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj:22-42]()

## Project System Integration

F# integrates with the Visual Studio project system through several components:

### FSharpProjectOptionsManager

Manages project options for F# projects, handling:

- Project loading and unloading
- File additions and removals
- Reference changes
- Project properties

### Project Site Interface

`IProjectSite` provides an abstraction over the project system, delivering essential information:

```fsharp
type internal IProjectSite = 
    abstract CompilationSourceFiles: string[]
    abstract CompilationOptions: string[]
    abstract CompilationReferences: string []
    abstract CompilationBinOutputPath: string option
    abstract ProjectFileName: string
    abstract AdviseProjectSiteChanges: callbackOwnerKey: string * AdviseProjectSiteChanges -> unit
    abstract AdviseProjectSiteCleaned: callbackOwnerKey: string * AdviseProjectSiteChanges -> unit
    abstract AdviseProjectSiteClosed: callbackOwnerKey: string * AdviseProjectSiteChanges -> unit
    abstract Description: string
    abstract BuildErrorReporter: IVsLanguageServiceBuildErrorReporter2 option with get, set
    abstract IsIncompleteTypeCheckEnvironment: bool
    abstract TargetFrameworkMoniker: string
    abstract ProjectGuid: string
    abstract LoadTime: System.DateTime 
    abstract ProjectProvider: IProvideProjectSite option
```

Sources: [vsintegration/src/FSharp.LanguageService/IProjectSite.fs:17-64](), [vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs:15-61]()

### Workspace Integration

Two workspace maps handle different project scenarios:

- `SingleFileWorkspaceMap` - For standalone F# files
- `LegacyProjectWorkspaceMap` - For traditional F# projects

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:399-406]()

## Integration Testing Support

The codebase includes testing infrastructure for Visual Studio integration:

- `VisualFSharp.UnitTests` - Unit tests for VS integration
- `VisualFSharp.Salsa` - Testing framework for language service
- `FSharpLanguageServiceTestable` - Testable implementation

Sources: [vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj:43-53](), [vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj:27-31](), [vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs:24-220]()

## Conclusion

The F# Visual Studio integration provides a comprehensive development environment through a well-structured architecture that follows Visual Studio's extensibility model. The main components work together to provide syntax highlighting, IntelliSense, navigation, refactoring, and other editor features, with the F# compiler at the core providing the necessary language services.

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:1-156](), [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:1-470]()

---

# Page: F# Editor Features

# F# Editor Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FSharpBuild.Directory.Build.props](FSharpBuild.Directory.Build.props)
- [buildtools/fslex/fslex.fsproj](buildtools/fslex/fslex.fsproj)
- [buildtools/fsyacc/fsyacc.fsproj](buildtools/fsyacc/fsyacc.fsproj)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj)
- [tests/FSharp.Core.UnitTests/FSharp.Core.UnitTests.fsproj](tests/FSharp.Core.UnitTests/FSharp.Core.UnitTests.fsproj)
- [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj](vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj)
- [vsintegration/src/FSharp.Editor/FSharp.Editor.resx](vsintegration/src/FSharp.Editor/FSharp.Editor.resx)
- [vsintegration/src/FSharp.LanguageService.Base/FSharp.LanguageService.Base.csproj](vsintegration/src/FSharp.LanguageService.Base/FSharp.LanguageService.Base.csproj)
- [vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj](vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj)
- [vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj](vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj)
- [vsintegration/tests/MockTypeProviders/DummyProviderForLanguageServiceTesting/DummyProviderForLanguageServiceTesting.fsproj](vsintegration/tests/MockTypeProviders/DummyProviderForLanguageServiceTesting/DummyProviderForLanguageServiceTesting.fsproj)
- [vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj](vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj)
- [vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj](vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj)

</details>



This page documents the editor features provided for F# in Visual Studio and other development environments. These features enhance the F# development experience by providing intelligent code completion, syntax highlighting, quick information, navigation, and more. For information about the Language Service and Project System integration, see [Language Service and Project System](#5.2).

## Overview of F# Editor Features

The F# editor features are implemented primarily in the `FSharp.Editor` project, which integrates with Visual Studio using the Roslyn editor APIs. This project provides a rich set of features that make F# development more productive and enjoyable.

```mermaid
graph TB
    subgraph "Visual Studio"
        VS["VS Editor Host"]
        LSP["Language Service Provider"]
        ProjSys["Project System"]
    end
    
    subgraph "F# Integration"
        FE["FSharp.Editor"]
        FLS["FSharp.LanguageService"]
        FPFS["FSharp.ProjectSystem.FSharp"]
    end
    
    subgraph "Core F# Compiler"
        FCS["FSharp.Compiler.Service"]
        FC["FSharp.Core"]
    end
    
    VS --> FE
    LSP --> FLS
    ProjSys --> FPFS
    
    FE --> FCS
    FLS --> FCS
    FPFS --> FCS
    
    FCS --> FC
```

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:1-216](), [vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj:1-88]()

## Architecture of F# Editor Features

The F# editor integration is built around several key components that work together to provide a seamless editing experience:

```mermaid
graph TB
    subgraph "FSharp.Editor Components"
        LS["LanguageService"]
        POM["FSharpProjectOptionsManager"]
        WE["WorkspaceExtensions"]
        AP["AssemblyContentProvider"]
    end
    
    subgraph "Editor Features"
        CLASS["Classification"]
        COMP["Completion"]
        NAV["Navigation"]
        QI["QuickInfo"]
        CF["CodeFixes"]
        DIA["Diagnostics"]
        HINT["Hints"]
        FMT["Formatting"]
    end
    
    LS --> POM
    LS --> WE
    LS --> AP
    
    POM --> CLASS
    POM --> COMP
    POM --> NAV
    POM --> QI
    POM --> CF
    POM --> DIA
    POM --> HINT
    POM --> FMT
```

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:54-65](), [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:80-85]()

### Core Components

The F# editor integration relies on several core components:

1. **Language Service**: Provides the foundation for F# language integration with the editor
2. **Project Options Manager**: Tracks F# project configurations and dependencies
3. **Workspace Extensions**: Handles integration with the editor workspace
4. **Checker**: Uses the F# Compiler Service to analyze F# code

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:49-65]()

## Key Editor Features

The F# editor provides a rich set of features to enhance the development experience. Here's a breakdown of the major feature categories:

### Syntax Highlighting and Classification

F# editor provides custom syntax highlighting for F# code elements, making it easier to read and understand the code.

```mermaid
graph LR
    subgraph "Classification System"
        CD["ClassificationDefinitions"]
        CS["ClassificationService"]
    end
    
    subgraph "F# Specific Classifications"
        FUNC["F# Functions"]
        MUT["F# Mutable Variables"]
        PROPS["F# Properties"]
        DISP["F# Disposable Types"]
        PRINTF["F# Printf Format"]
    end
    
    CD --> FUNC
    CD --> MUT
    CD --> PROPS
    CD --> DISP
    CD --> PRINTF
    
    CS --> CD
```

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:66-67](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:141-273]()

### IntelliSense and Completion

F# editor provides intelligent code completion for F# constructs, including:

- Standard symbol completion
- Path completion for file paths
- Hash directive completion

The completion system is implemented in several components:

| Component | Purpose |
|-----------|---------|
| CompletionUtils | Common utilities for completion |
| CompletionProvider | Main provider for intellisense |
| HashDirectiveCompletionProvider | Specialized provider for #directives |
| CompletionService | Overall completion service |
| SignatureHelp | Parameter info during function calls |

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:80-85](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:159-170]()

### QuickInfo (Tooltips)

The QuickInfo feature provides tooltips with type information and documentation when hovering over symbols in the editor.

```mermaid
graph TB
    subgraph "QuickInfo System"
        WF["WpfFactories"]
        V["Views"]
        QIP["QuickInfoProvider"]
    end
    
    QIP --> WF
    QIP --> V
```

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:95-97](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:174-184]()

### Navigation

The F# editor provides several navigation features:

1. **Go to Definition**: Navigate to the definition of a symbol
2. **Find All References**: Find all usages of a symbol
3. **Navigation Bar**: Structure navigation at the top of the editor
4. **Navigate To**: Quick search for symbols in the solution

| Feature | Implementation |
|---------|---------------|
| Go To Definition | GoToDefinition.fs, GoToDefinitionService.fs |
| Find References | FindUsagesService.fs |
| Navigation Bar | NavigationBarItemService.fs |
| Navigate To | NavigateToSearchService.fs |

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:88-94](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:242-256]()

### Diagnostics and Code Fixes

F# editor provides real-time diagnostics and code fixes for common issues in F# code:

```mermaid
graph TB
    subgraph "Diagnostics"
        UPA["UnnecessaryParenthesesDiagnosticAnalyzer"]
        DDA["DocumentDiagnosticAnalyzer"]
        SNA["SimplifyNameDiagnosticAnalyzer"]
        UDA["UnusedDeclarationsAnalyzer"]
        UOA["UnusedOpensDiagnosticAnalyzer"]
    end
    
    subgraph "Code Fixes"
        ICF["IFSharpCodeFix"]
        CFH["CodeFixHelpers"]
        
        subgraph "Common Fixes"
            AO["AddOpenCodeFixProvider"]
            RUP["RemoveUnnecessaryParentheses"]
            RUO["RemoveUnusedOpens"]
            SN["SimplifyName"]
            RUB["RemoveUnusedBinding"]
            II["ImplementInterface"]
        end
    end
    
    UPA --> RUP
    UDA --> RUB
    UOA --> RUO
    SNA --> SN
    
    ICF --> CFH
    CFH --> AO
    CFH --> RUP
    CFH --> RUO
    CFH --> SN
    CFH --> RUB
    CFH --> II
```

The F# editor provides an extensive list of code fixes (over 30 different fixes) for common F# coding issues, including:

- Add missing keywords (`fun`, `rec`, `new`)
- Convert between different expression forms
- Fix common syntax errors
- Implement interfaces
- Remove unused code
- Simplify code

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:73-77](), [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:106-144](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:120-370]()

### Hints and Inline Annotations

F# editor provides inline hints that show additional information directly in the code editor:

| Hint Type | Description |
|-----------|-------------|
| Inline Type Hints | Shows type information inline |
| Return Type Hints | Shows function return types |
| Parameter Name Hints | Shows parameter names at call sites |

These hints help developers understand the code without having to rely on tooltips or other UI elements.

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:148-155](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:221-231]()

### Formatting and Structure

The F# editor provides features for code formatting and structure visualization:

1. **Brace Matching**: Highlights matching braces, brackets, and parentheses
2. **Indentation**: Automatic indentation for F# code
3. **Block Structure**: Visual guides for code blocks
4. **Outlining**: Code folding for F# constructs

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:68-70](), [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:98](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:236-237]()

### Debugging Support

F# editor integrates with the Visual Studio debugger through:

1. **Breakpoint Resolution**: Maps breakpoints to the correct locations in F# code
2. **Language Debug Info**: Provides debugging information specific to F#

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:71-72]()

## Configuration Options

The F# editor provides various configuration options to customize the editing experience:

```mermaid
graph TB
    subgraph "F# Editor Options"
        IS["IntelliSense"]
        QI["QuickInfo"]
        CF["Code Fixes"]
        PF["Performance"]
        AD["Advanced"]
        FM["Formatting"]
    end
    
    subgraph "Option Settings"
        CC["Completion Configuration"]
        QIC["QuickInfo Configuration"]
        CF1["Simplify Names"]
        CF2["Remove Unused Bindings"]
        CF3["Suggestion Names"]
        PF1["Project Caching"]
        PF2["Stale Data"]
        PF3["Parallelization"]
        AD1["Structure Guides"]
        AD2["Inline Hints"]
        FM1["Formatting on Paste"]
    end
    
    IS --> CC
    QI --> QIC
    CF --> CF1
    CF --> CF2
    CF --> CF3
    PF --> PF1
    PF --> PF2
    PF --> PF3
    AD --> AD1
    AD --> AD2
    FM --> FM1
```

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:45-47](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:159-238]()

## Integration with F# Compiler Service

The F# editor features rely heavily on the F# Compiler Service to analyze F# code:

```mermaid
graph TB
    FE["FSharp.Editor"]
    POM["FSharpProjectOptionsManager"]
    FCS["FSharp.Compiler.Service"]
    
    subgraph "Analysis Flow"
        PC["Parse Code"]
        TC["Type Check"]
        STC["Symbol Tree Creation"]
        ED["Error Detection"]
    end
    
    FE --> POM
    POM --> FCS
    
    FCS --> PC
    PC --> TC
    TC --> STC
    TC --> ED
    
    STC --> FE
    ED --> FE
```

The project options manager tracks project configurations and dependencies, then passes this information to the F# Compiler Service. The compiler service parses and analyzes the code, returning information that the editor features use to provide intellisense, highlighting, navigation, and other features.

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:57](), [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:160-161]()

## Testing

The F# editor features are tested through several test projects:

1. **VisualFSharp.UnitTests**: Tests for the F# Visual Studio integration
2. **FSharp.Editor.Tests**: Tests specifically for the F# editor features
3. **FSharp.Compiler.Service.Tests**: Tests for the underlying compiler service

The tests cover various aspects of the editor, including:

- Language service functionality
- Completion
- Navigation
- QuickInfo
- Code fixes

Sources: [vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj:1-149](), [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj:1-99]()

## Conclusion

The F# editor features provide a rich, integrated development experience for F# in Visual Studio. These features leverage the power of the F# Compiler Service to provide intelligent code analysis, completion, navigation, and refactoring capabilities that make F# development more productive.

---

# Page: Language Service and Project System

# Language Service and Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Compiler/Driver/ScriptClosure.fs](src/Compiler/Driver/ScriptClosure.fs)
- [tests/fsharp/Compiler/Service/MultiProjectTests.fs](tests/fsharp/Compiler/Service/MultiProjectTests.fs)
- [vsintegration/src/FSharp.Editor/Commands/HelpContextService.fs](vsintegration/src/FSharp.Editor/Commands/HelpContextService.fs)
- [vsintegration/src/FSharp.Editor/Commands/XmlDocCommandService.fs](vsintegration/src/FSharp.Editor/Commands/XmlDocCommandService.fs)
- [vsintegration/src/FSharp.Editor/Common/Error.fs](vsintegration/src/FSharp.Editor/Common/Error.fs)
- [vsintegration/src/FSharp.Editor/Common/Extensions.fs](vsintegration/src/FSharp.Editor/Common/Extensions.fs)
- [vsintegration/src/FSharp.Editor/Common/Vs.fs](vsintegration/src/FSharp.Editor/Common/Vs.fs)
- [vsintegration/src/FSharp.Editor/Debugging/BreakpointResolutionService.fs](vsintegration/src/FSharp.Editor/Debugging/BreakpointResolutionService.fs)
- [vsintegration/src/FSharp.Editor/Debugging/LanguageDebugInfoService.fs](vsintegration/src/FSharp.Editor/Debugging/LanguageDebugInfoService.fs)
- [vsintegration/src/FSharp.Editor/Formatting/BraceMatchingService.fs](vsintegration/src/FSharp.Editor/Formatting/BraceMatchingService.fs)
- [vsintegration/src/FSharp.Editor/Formatting/EditorFormattingService.fs](vsintegration/src/FSharp.Editor/Formatting/EditorFormattingService.fs)
- [vsintegration/src/FSharp.Editor/Formatting/IndentationService.fs](vsintegration/src/FSharp.Editor/Formatting/IndentationService.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs](vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/LegacyProjectWorkspaceMap.fs](vsintegration/src/FSharp.Editor/LanguageService/LegacyProjectWorkspaceMap.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/MetadataAsSource.fs](vsintegration/src/FSharp.Editor/LanguageService/MetadataAsSource.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs](vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/WorkspaceExtensions.fs](vsintegration/src/FSharp.Editor/LanguageService/WorkspaceExtensions.fs)
- [vsintegration/src/FSharp.Editor/Options/EditorOptions.fs](vsintegration/src/FSharp.Editor/Options/EditorOptions.fs)
- [vsintegration/src/FSharp.LanguageService/BackgroundRequests.fs](vsintegration/src/FSharp.LanguageService/BackgroundRequests.fs)
- [vsintegration/src/FSharp.LanguageService/FSharpSource.fs](vsintegration/src/FSharp.LanguageService/FSharpSource.fs)
- [vsintegration/src/FSharp.LanguageService/IProjectSite.fs](vsintegration/src/FSharp.LanguageService/IProjectSite.fs)
- [vsintegration/src/FSharp.LanguageService/LanguageServiceConstants.fs](vsintegration/src/FSharp.LanguageService/LanguageServiceConstants.fs)
- [vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs](vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs)
- [vsintegration/src/FSharp.ProjectSystem.PropertyPages/PropertyPages/ApplicationPropPageBase.vb](vsintegration/src/FSharp.ProjectSystem.PropertyPages/PropertyPages/ApplicationPropPageBase.vb)
- [vsintegration/src/FSharp.ProjectSystem.PropertyPages/PropertyPages/DebugPropPage.vb](vsintegration/src/FSharp.ProjectSystem.PropertyPages/PropertyPages/DebugPropPage.vb)
- [vsintegration/src/FSharp.UIResources/Strings.Designer.cs](vsintegration/src/FSharp.UIResources/Strings.Designer.cs)
- [vsintegration/src/FSharp.UIResources/Strings.resx](vsintegration/src/FSharp.UIResources/Strings.resx)
- [vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs](vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs)
- [vsintegration/tests/UnitTests/Tests.RoslynHelpers.fs](vsintegration/tests/UnitTests/Tests.RoslynHelpers.fs)
- [vsintegration/tests/UnitTests/Workspace/WorkspaceTests.fs](vsintegration/tests/UnitTests/Workspace/WorkspaceTests.fs)

</details>



This page describes the architecture and components of the F# language service and project system integration in Visual Studio. It covers how the F# compiler and associated tools integrate with Visual Studio to provide editing features like IntelliSense, syntax highlighting, project management, and building capabilities.

For information about the core F# compiler architecture, see [F# Compiler Core Architecture](#3).

## Overview and Architecture

The F# Language Service provides the bridge between Visual Studio and the F# compiler infrastructure. It enables editor features like IntelliSense, syntax highlighting, code navigation, and error reporting. The Project System manages F# projects, including project loading, reference resolution, and compilation.

```mermaid
graph TB
    subgraph "Visual Studio"
        VSShell["VS Shell"]
        Editor["VS Editor"]
        ProjectSystem["VS Project System"]
    end
    
    subgraph "F# Language Service"
        FSharpPackage["FSharpPackage"]
        FSharpLanguageService["FSharpLanguageService"]
        FSharpWS["FSharpWorkspaceService"]
        ProjectOptsManager["FSharpProjectOptionsManager"]
    end
    
    subgraph "F# Compiler Infrastructure"
        FSharpChecker["FSharpChecker"]
        CompilerServices["Compiler Services"]
    end
    
    VSShell --> FSharpPackage
    Editor --> FSharpLanguageService
    ProjectSystem --> ProjectOptsManager
    
    FSharpPackage --> FSharpLanguageService
    FSharpLanguageService --> FSharpWS
    FSharpWS --> ProjectOptsManager
    FSharpWS --> FSharpChecker
    
    ProjectOptsManager --> FSharpChecker
    FSharpChecker --> CompilerServices
```

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:330-451](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:330-451)
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:568-640](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:568-640)

## Key Components and Their Roles

### FSharpPackage

The `FSharpPackage` class is the entry point for the F# language service integration with Visual Studio. It derives from `AbstractPackage<FSharpPackage, FSharpLanguageService>` and is responsible for:

- Registering the F# language service with Visual Studio
- Setting up F# editor features like syntax highlighting, IntelliSense
- Initializing project system integration
- Handling events from the Visual Studio environment

When Visual Studio loads an F# project, the `FSharpPackage.InitializeAsync` method is called, which sets up the language service and project system.

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:330-413](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:330-413)

### FSharpLanguageService

The `FSharpLanguageService` class provides language-specific functionality to Visual Studio. It's responsible for:

- Initializing the language service
- Setting up editor features like syntax highlighting, code folding
- Managing language service options
- Registering language-specific features with Visual Studio

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:429-470](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:429-470)

### FSharpWorkspaceService

The `FSharpWorkspaceService` manages the workspace containing F# projects and provides access to the core components like `FSharpChecker` and `FSharpProjectOptionsManager`. It's created through the `FSharpWorkspaceServiceFactory` and is responsible for:

- Creating and managing the `FSharpChecker` instance
- Providing access to the `FSharpProjectOptionsManager`
- Handling metadata resolution for referenced assemblies
- Managing document caching and live buffer tracking

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:50-236](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:50-236)

### FSharpProjectOptionsManager

The `FSharpProjectOptionsManager` class is central to the F# project system integration. It converts Visual Studio project information into `FSharpProjectOptions` that the F# compiler can use. Its responsibilities include:

- Converting project information to compiler options
- Handling project reference resolution
- Managing the cache of project options
- Responding to project system events
- Supporting both regular projects and scripts

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:568-640](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:568-640)

## Project System Integration

The project system integration is one of the most complex parts of the F# language service. It bridges the Visual Studio project system with the F# compiler, translating project information into a format that the compiler can understand.

```mermaid
flowchart TD
    subgraph "Visual Studio"
        VSProject["VS Project System"]
        RDT["Running Document Table"]
    end
    
    subgraph "Project Integration"
        IProjectSite["IProjectSite Interface"]
        ProjOptionsManager["FSharpProjectOptionsManager"]
        WorkspaceMaps["SingleFileWorkspaceMap/LegacyProjectWorkspaceMap"]
    end
    
    subgraph "F# Compiler"
        FSharpProjectOptions["FSharpProjectOptions"]
        FSharpChecker["FSharpChecker"]
    end
    
    VSProject --> IProjectSite
    RDT --> WorkspaceMaps
    
    IProjectSite --> ProjOptionsManager
    WorkspaceMaps --> ProjOptionsManager
    
    ProjOptionsManager --> FSharpProjectOptions
    FSharpProjectOptions --> FSharpChecker
```

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:27-117](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:27-117)
- [vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs:127-290](vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs:127-290)
- [vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs:1-227](vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs:1-227)

### IProjectSite Interface

The `IProjectSite` interface is the boundary between the Visual Studio project system and the F# language service. It provides methods to access project information such as:

- Source files in the project
- Compilation options
- Project references
- Output paths
- Project properties

The interface is implemented by the Visual Studio project system and consumed by the `FSharpProjectOptionsManager`.

Sources:
- [vsintegration/src/FSharp.LanguageService/IProjectSite.fs:17-83](vsintegration/src/FSharp.LanguageService/IProjectSite.fs:17-83)
- [vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs:15-29](vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs:15-29)

### Workspace Maps

The F# language service includes two workspace maps to handle different project scenarios:

1. **SingleFileWorkspaceMap**: Manages standalone F# files that aren't part of a project.
2. **LegacyProjectWorkspaceMap**: Handles legacy F# projects from older Visual Studio versions.

These components create workspace contexts for files and projects, allowing them to be parsed and type-checked by the F# compiler.

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs:14-227](vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs:14-227)
- [vsintegration/src/FSharp.Editor/LanguageService/LegacyProjectWorkspaceMap.fs:23-189](vsintegration/src/FSharp.Editor/LanguageService/LegacyProjectWorkspaceMap.fs:23-189)

## FSharpProjectOptionsManager in Detail

The `FSharpProjectOptionsManager` is a critical component in the F# language service architecture. It converts project information from Visual Studio to `FSharpProjectOptions` that the F# compiler can use for parsing and type checking.

```mermaid
flowchart TD
    subgraph "Initialization"
        Init["Constructor"] --> Reactor["FSharpProjectOptionsReactor"]
        Reactor --> Cache["OptionsCache"]
    end
    
    subgraph "Project Options Flow"
        TryGetOptions["TryGetOptionsByProjectAsync/TryGetOptionsByDocumentAsync"]
        --> ProjectCheck{"Is Project/Document Valid?"}
        ProjectCheck -->|Yes| ComputeOptions["ComputeOptions"]
        ProjectCheck -->|No| ReturnCached["ReturnCachedOptions"]
        
        ComputeOptions --> GetProjectSite["GetProjectSite"]
        GetProjectSite --> ConvertToOptions["ConvertToFSharpProjectOptions"]
        ConvertToOptions --> StoreInCache["StoreInCache"]
        StoreInCache --> ReturnOptions["ReturnOptions"]
    end
    
    subgraph "Cache Management"
        ClearCache["ClearOptionsByProjectId"]
        SetOptions["SetCommandLineOptions"]
        ClearScript["ClearSingleFileOptionsCache"]
    end
```

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:568-640](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:568-640)
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:116-567](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:116-567)

Key aspects of `FSharpProjectOptionsManager` include:

1. **Option Caching**: It maintains several caches to avoid recomputing project options:
   - Project cache for full F# projects
   - Single file cache for script files and standalone files
   - Command line options cache

2. **Option Computation**: For projects, it:
   - Gets project site information from Visual Studio
   - Resolves project references
   - Constructs compiler options from project properties
   - Creates `FSharpProjectOptions` with all required information

3. **Script Handling**: For F# script files (.fsx, .fsscript), it:
   - Parses the script to find dependencies (#load, #r directives)
   - Sets up appropriate references and options
   - Handles script-specific features

4. **Project Change Tracking**: It responds to:
   - Project loading/unloading
   - File additions/removals
   - Reference changes
   - Project property changes

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:116-334](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:116-334)
- [vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:335-524](vsintegration/src/FSharp.Editor/LanguageService/FSharpProjectOptionsManager.fs:335-524)

## Editor Features and Options

The F# language service provides various editor features that are customizable through options. These options are managed by the `EditorOptions` class.

```mermaid
classDiagram
    class EditorOptions {
        +IntelliSense: IntelliSenseOptions
        +QuickInfo: QuickInfoOptions
        +CodeFixes: CodeFixesOptions
        +LanguageServicePerformance: LanguageServicePerformanceOptions
        +Advanced: AdvancedOptions
        +Formatting: FormattingOptions
    }
    
    class IntelliSenseOptions {
        +ShowAfterCharIsTyped: bool
        +ShowAfterCharIsDeleted: bool
        +IncludeSymbolsFromUnopenedNamespacesOrModules: bool
        +EnterKeySetting: EnterKeySetting
        +GenerateBodyForOverriddenMethod: bool
    }
    
    class LanguageServicePerformanceOptions {
        +EnableInMemoryCrossProjectReferences: bool
        +EnableParallelReferenceResolution: bool
        +EnableFastFindReferencesAndRename: bool
        +EnablePartialTypeChecking: bool
        +AllowStaleCompletionResults: bool
    }
    
    class AdvancedOptions {
        +IsBlockStructureEnabled: bool
        +IsOutliningEnabled: bool
        +IsInlineTypeHintsEnabled: bool
        +IsUseLiveBuffersEnabled: bool
        +UseTransparentCompiler: bool
        +SolutionBackgroundAnalysis: bool
    }
    
    EditorOptions -- IntelliSenseOptions
    EditorOptions -- LanguageServicePerformanceOptions
    EditorOptions -- AdvancedOptions
```

Sources:
- [vsintegration/src/FSharp.Editor/Options/EditorOptions.fs:20-174](vsintegration/src/FSharp.Editor/Options/EditorOptions.fs:20-174)
- [vsintegration/src/FSharp.UIResources/Strings.resx:120-317](vsintegration/src/FSharp.UIResources/Strings.resx:120-317)

The editor features include:

1. **IntelliSense**: Code completion and member lists
2. **Quick Info**: Tooltips and parameter information
3. **Navigation**: Go to definition, find references
4. **Formatting**: Code formatting and indentation
5. **Outlining**: Code folding and structure visualization
6. **Error Reporting**: Real-time error and warning display
7. **Code Fixes**: Suggestions and automated fixes for common issues

These features leverage the F# compiler through `FSharpChecker` to provide accurate language information.

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:284-328](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:284-328)

## Request Flow in the F# Language Service

Understanding how requests flow through the system helps in comprehending how the language service works.

```mermaid
sequenceDiagram
    participant VS as Visual Studio Editor
    participant LS as FSharpLanguageService
    participant WS as FSharpWorkspaceService
    participant PM as FSharpProjectOptionsManager
    participant FC as FSharpChecker
    
    VS->>LS: Editor event (edit, hover, etc.)
    LS->>WS: Request service
    WS->>PM: Get project options
    PM->>PM: Compute/retrieve from cache
    PM->>WS: Return FSharpProjectOptions
    WS->>FC: Parse/typecheck document
    FC->>WS: Return results
    WS->>LS: Return processed results
    LS->>VS: Display to user
```

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/WorkspaceExtensions.fs:330-472](vsintegration/src/FSharp.Editor/LanguageService/WorkspaceExtensions.fs:330-472)

Different types of requests follow this general pattern:

1. **IntelliSense Requests**:
   - Editor needs completion items at a specific position
   - Request flows through the language service to the checker
   - Checker provides completion items based on the type-checked AST
   - Items are converted to editor format and returned

2. **Error Checking**:
   - Document changes trigger reanalysis
   - Document is parsed and type-checked
   - Errors and warnings are collected
   - Error markers are displayed in the editor

3. **Navigation Requests**:
   - User invokes "Go to Definition" or "Find References"
   - Request flows to the checker
   - Checker identifies the symbol and its definition/references
   - Results are displayed to the user

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/WorkspaceExtensions.fs:330-449](vsintegration/src/FSharp.Editor/LanguageService/WorkspaceExtensions.fs:330-449)

## Special File Types Handling

The F# language service handles several types of files differently:

1. **Regular F# Project Files (.fs)**: These are handled through the standard project system.

2. **F# Script Files (.fsx, .fsscript)**: Script files require special handling:
   - They can have references to other files via `#load` directives
   - They can reference assemblies via `#r` directives
   - The language service needs to process these directives to build the correct compilation environment

3. **F# Signature Files (.fsi)**: Interface files that define the public API of a module or namespace.

4. **Miscellaneous Files**: Standalone F# files not part of a project.

The `SingleFileWorkspaceMap` component specifically manages standalone and script files, creating appropriate project contexts for them.

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs:14-160](vsintegration/src/FSharp.Editor/LanguageService/SingleFileWorkspaceMap.fs:14-160)
- [vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs:64-124](vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs:64-124)

## Extension Points for the Language Service

The F# language service provides several extension points for additional functionality:

1. **MEF Exports**: The language service uses the Managed Extensibility Framework (MEF) to export components that can be discovered by Visual Studio.

2. **Options Pages**: Custom option pages allow users to configure the language service.

3. **Command Handlers**: Custom command handlers can be added for editor commands.

4. **Code Refactorings and Fixes**: New code refactorings and fixes can be added as extensions.

These extension points allow the language service to be extended with new features without modifying the core components.

Sources:
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:266-328](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:266-328)

## Conclusion

The F# Language Service and Project System form a sophisticated bridge between Visual Studio and the F# compiler infrastructure. This integration enables rich editor features while maintaining the high-quality language analysis that F# developers expect.

Key components like `FSharpLanguageService`, `FSharpWorkspaceService`, and `FSharpProjectOptionsManager` work together to provide a seamless editing experience, handling the complexity of project management, reference resolution, and compiler integration.

Understanding these components and their interactions is essential for debugging issues, extending the language service, or implementing new editor features for F#.

---

# Page: Editor Localization

# Editor Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.cs.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.cs.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.de.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.de.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.es.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.es.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.fr.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.fr.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.it.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.it.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ja.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ja.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ko.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ko.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.pl.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.pl.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.pt-BR.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.pt-BR.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ru.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ru.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.tr.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.tr.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf)
- [vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hant.xlf](vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hant.xlf)

</details>



This document describes the localization system for the F# Editor in Visual Studio. It covers how UI strings are internationalized, the structure of translation files, supported languages, and the workflow for managing translations.

## Localization System Overview

The F# Editor uses XLIFF (XML Localization Interchange File Format) files for localizing UI text, error messages, code fixes, and feature descriptions. These files enable the F# editor to present its interface in multiple languages based on the user's Visual Studio language settings.

The localization files are stored in the `vsintegration/src/FSharp.Editor/xlf/` directory, with one file per supported language. Each XLIFF file references a primary resource file (`FSharp.Editor.resx`) that contains the original English strings.

## Translation File Architecture

The following diagram illustrates the relationship between source resources and language-specific translation files:

```mermaid
graph TD
    SourceResx["FSharp.Editor.resx<br>Original English Strings"] --> XliffFiles["XLIFF Translation Files<br>vsintegration/src/FSharp.Editor/xlf/"]
    XliffFiles --> ZhHans["FSharp.Editor.zh-Hans.xlf<br>Simplified Chinese"]
    XliffFiles --> Cs["FSharp.Editor.cs.xlf<br>Czech"]
    XliffFiles --> Ko["FSharp.Editor.ko.xlf<br>Korean"]
    XliffFiles --> Ja["FSharp.Editor.ja.xlf<br>Japanese"]
    XliffFiles --> Others["Other Language Files..."]
    
    ZhHans & Cs & Ko & Ja & Others --> BuildProcess["Build Process"]
    BuildProcess --> SatelliteAssemblies["Satellite Assemblies<br>FSharp.Editor.resources.dll"]
    SourceResx --> BuildProcess
    BuildProcess --> MainAssembly["Main Assembly<br>FSharp.Editor.dll<br>(Default English Resources)"]
    
    SatelliteAssemblies & MainAssembly --> Runtime["Runtime Resource Resolution"]
    Runtime --> EditorUI["F# Editor UI<br>In Visual Studio"]
```

Sources: `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.cs.xlf`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ko.xlf`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.ja.xlf`

## XLIFF File Structure

Each XLIFF file contains translation units that map resource keys to language-specific strings:

```mermaid
graph TD
    XliffDocument["XLIFF Document<br>xmlns=urn:oasis:names:tc:xliff:document:1.2"] --> FileElement["file Element<br>source-language=en<br>target-language={language-code}<br>original=../FSharp.Editor.resx"]
    FileElement --> BodyElement["body Element"]
    BodyElement --> TransUnit1["trans-unit<br>id=AddMissingEqualsToTypeDefinition"]
    BodyElement --> TransUnit2["trans-unit<br>id=RemoveUnnecessaryParentheses"]
    BodyElement --> TransUnitN["trans-unit<br>id=IntelliSense"]
    
    TransUnit1 --> Source1["source<br>Add missing '=' to type definition"]
    TransUnit1 --> Target1["target<br>Translated text<br>state=translated"]
    TransUnit1 --> Note1["note<br>Context information"]
    
    TransUnit2 --> Source2["source<br>Remove unnecessary parentheses"]
    TransUnit2 --> Target2["target<br>Translated text<br>state=translated"]
    TransUnit2 --> Note2["note<br>Context information"]
    
    TransUnitN --> SourceN["source<br>IntelliSense"]
    TransUnitN --> TargetN["target<br>Translated text<br>state=translated"]
    TransUnitN --> NoteN["note<br>Context information"]
```

Sources: `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:1-40`

Each translation unit contains:
- A unique `id` attribute that matches the resource key in the source RESX file
- A `source` element containing the original English text
- A `target` element containing the translated text
- A `state` attribute indicating the translation status
- An optional `note` element for translator context

Example from the Chinese translation file:

```xml
<trans-unit id="AddMissingEqualsToTypeDefinition">
  <source>Add missing '=' to type definition</source>
  <target state="translated">将缺少的 "=" 添加到类型定义</target>
  <note />
</trans-unit>
```

## Resource Categories

The F# editor localization resources are organized into several categories:

### UI Element Labels

These are used for naming interface components:

| Resource Key | Description | Example In XLIFF |
|-------------|------------|-----------------|
| `IntelliSense` (ID: 6008) | IntelliSense feature name | `<source>IntelliSense</source>` |
| `QuickInfo` (ID: 6009) | QuickInfo tooltip feature | `<source>QuickInfo</source>` |
| `CodeFixes` (ID: 6010) | Code fixes feature name | `<source>Code Fixes</source>` |
| `Performance` (ID: 6011) | Performance settings | `<source>Performance</source>` |
| `Advanced` (ID: 6012) | Advanced settings | `<source>Advanced</source>` |
| `Formatting` (ID: 6014) | Formatting options | `<source>Formatting</source>` |

### Code Fix Messages

These messages appear in the light bulb menu for code fixes:

| Resource Key | Description | Example In XLIFF |
|-------------|------------|-----------------|
| `AddMissingEqualsToTypeDefinition` | Fix for missing equals in type definition | `<source>Add missing '=' to type definition</source>` |
| `AddMissingFunKeyword` | Fix for missing fun keyword | `<source>Add missing 'fun' keyword</source>` |
| `RemoveUnnecessaryParentheses` | Suggestion to remove unneeded parentheses | `<source>Remove unnecessary parentheses</source>` |
| `SimplifyName` | Suggestion to simplify a qualified name | `<source>Simplify name</source>` |
| `UseNameof` | Suggestion to use nameof operator | `<source>Use 'nameof'</source>` |

### Error and Warning Messages

These are shown in error lists and tooltips:

| Resource Key | Description | Example In XLIFF |
|-------------|------------|------------------|
| `UnexpectedEqualsInFieldExpectedColon` | Error for incorrect field syntax | `<source>Unexpected symbol '=' in field declaration. Expected ':' or other token.</source>` |
| `TheValueIsUnused` | Warning for unused value | `<source>The value is unused</source>` |
| `CannotDetermineSymbol` | Error for symbol resolution failure | `<source>Cannot determine the symbol under the caret</source>` |

Sources: `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:5-40`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:226-255`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:296-305`

## Supported Languages

The F# editor supports the following languages, listed with their importance scores (higher scores indicate more frequently updated files):

| Language | Code | File | Importance Score |
|----------|------|------|-----------------|
| Simplified Chinese | zh-Hans | FSharp.Editor.zh-Hans.xlf | 28.90 |
| Czech | cs | FSharp.Editor.cs.xlf | 28.61 |
| Korean | ko | FSharp.Editor.ko.xlf | 28.26 |
| Japanese | ja | FSharp.Editor.ja.xlf | 27.83 |
| Russian | ru | FSharp.Editor.ru.xlf | 27.83 |
| Brazilian Portuguese | pt-BR | FSharp.Editor.pt-BR.xlf | 27.71 |
| Spanish | es | FSharp.Editor.es.xlf | 27.71 |
| Turkish | tr | FSharp.Editor.tr.xlf | 27.12 |
| Traditional Chinese | zh-Hant | FSharp.Editor.zh-Hant.xlf | 27.00 |
| German | de | FSharp.Editor.de.xlf | 26.51 |
| French | fr | FSharp.Editor.fr.xlf | 26.51 |
| Italian | it | FSharp.Editor.it.xlf | 25.95 |
| Polish | pl | FSharp.Editor.pl.xlf | 25.95 |

Sources: All XLIFF files in `vsintegration/src/FSharp.Editor/xlf/`

## Translation States

Each translation unit in the XLIFF files has a `state` attribute that indicates its translation status:

- `new` - String has been added but not yet translated
- `translated` - String has been translated
- `needs-review-translation` - Translation exists but needs review (e.g., after source changed)

Example of a newly added string not yet translated:

```xml
<trans-unit id="AddMissingSeq">
  <source>Add missing 'seq'</source>
  <target state="new">Add missing 'seq'</target>
  <note />
</trans-unit>
```

Example of a fully translated string:

```xml
<trans-unit id="AddMissingEqualsToTypeDefinition">
  <source>Add missing '=' to type definition</source>
  <target state="translated">将缺少的 "=" 添加到类型定义</target>
  <note />
</trans-unit>
```

Sources: `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:20-24`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:5-9`

## Translation Workflow

The process for adding or updating translations follows this workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Resx as "FSharp.Editor.resx"
    participant Xlf as "XLIFF Files"
    participant Trans as "Translator"
    participant Build as "Build System"
    
    Dev->>Resx: 1. Add/Update string in source resource
    Resx->>Xlf: 2. Update XLIFF files with new string (state="new")
    Xlf->>Trans: 3. Send XLIFF files for translation
    Trans->>Xlf: 4. Translate strings and update XLIFF (state="translated")
    Xlf->>Build: 5. Build with updated translations
    Build->>Dev: 6. Updated localized editor
```

Sources: `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.cs.xlf`

## Resource Resolution at Runtime

At runtime, the F# editor resolves localized strings based on the current UI culture settings in Visual Studio:

```mermaid
graph TD
    CodeRequest["F# Editor Code Requests String<br>ResourceManager.GetString(key)"] --> CultureCheck["Check Current UI Culture<br>CultureInfo.CurrentUICulture"]
    CultureCheck -- "en-US" --> DefaultResources["Load from Default Resources<br>FSharp.Editor.dll"]
    CultureCheck -- "Other Language" --> CheckSatellite["Check for Satellite Assembly<br>FSharp.Editor.resources.dll"]
    CheckSatellite -- "Found" --> LoadSatellite["Load from Satellite Assembly"]
    CheckSatellite -- "Not Found" --> DefaultResources
    LoadSatellite -- "String Found" --> ReturnLocalized["Return Localized String"]
    LoadSatellite -- "String Not Found" --> DefaultResources
    DefaultResources --> ReturnDefault["Return Default (English) String"]
    ReturnLocalized --> DisplayUI["Display in Visual Studio UI"]
    ReturnDefault --> DisplayUI
```

The resolution process:

1. Editor code requests a string using a resource key
2. The system checks the current UI culture from Visual Studio settings
3. If the culture is English (en-US), it loads from the default resources
4. For other cultures, it looks for a matching satellite assembly
5. If the satellite assembly exists and contains the string, the localized version is used
6. Otherwise, it falls back to the default English string
7. The resolved string is displayed in the Visual Studio UI

## Localized Feature Example: Code Fixes

Here's an example of how localization applies to code fixes in the F# editor:

```mermaid
graph TD
    CodeIssue["Code Issue Detected<br>(e.g., Missing '=' in type definition)"] --> CodeFix["Code Fix Provider Creates Fix"]
    CodeFix --> GetLocalizedTitle["Get Localized Title<br>ResourceManager.GetString('AddMissingEqualsToTypeDefinition')"]
    GetLocalizedTitle --> CultureCheck["Culture-Based Resolution"]
    CultureCheck -- "English" --> EnglishTitle["'Add missing '=' to type definition'"]
    CultureCheck -- "Chinese" --> ChineseTitle["'将缺少的 \"=\" 添加到类型定义'"]
    CultureCheck -- "Czech" --> CzechTitle["'Přidejte do definice typu chybějící ='"]
    EnglishTitle & ChineseTitle & CzechTitle --> DisplayInLightbulb["Display in Light Bulb Menu<br>in Visual Studio"]
```

Sources: `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.zh-Hans.xlf:5-9`, `vsintegration/src/FSharp.Editor/xlf/FSharp.Editor.cs.xlf:5-9`

## Conclusion

The F# editor localization system uses standard XLIFF-based resources to provide UI text in multiple languages. The system integrates with Visual Studio's localization infrastructure, allowing the editor to automatically use the appropriate language based on the user's settings. The modular structure of the XLIFF files makes it straightforward to add new strings and update translations as the editor evolves.

---

# Page: Testing Framework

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

# Page: Compiler Testing

# Compiler Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [tests/scripts/scriptlib.fsx](tests/scripts/scriptlib.fsx)

</details>



This page documents the compiler testing framework and approaches used in the F# compiler repository. It covers the test architecture, utilities, and patterns used to validate the compiler's functionality.

## Overview

The F# compiler has a comprehensive test suite designed to verify correctness across multiple areas:

- Syntax and semantics validation
- Type checking and inference
- IL code generation
- Error messages and diagnostics
- Integration with .NET frameworks

The testing system comprises several components working together, including test utilities, baseline comparison tools, and specialized assertion libraries.

Sources: [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj:1-374](), [tests/FSharp.Test.Utilities/Compiler.fs:1-15]()

## Test Framework Architecture

The F# compiler testing infrastructure consists of multiple projects and utilities that work together to provide comprehensive test coverage.

```mermaid
graph TB
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px

    TestUtils["FSharp.Test.Utilities"]:::component
    ComponentTests["FSharp.Compiler.ComponentTests"]:::component
    FSharpSuite["FSharp.Tests.FSharpSuite"]:::component
    TestRunner["xUnit Test Runner"]:::component
    CompilerService["FSharp.Compiler.Service"]:::component
    ILChecker["IL Checker"]:::component
    
    TestUtils --> ComponentTests
    TestUtils --> FSharpSuite
    TestRunner --> ComponentTests
    TestRunner --> FSharpSuite
    CompilerService --> TestUtils
    ILChecker --> TestUtils
    
    subgraph "Core Test Utilities"
        CompilerAssert["CompilerAssert"]
        Compiler["Compiler"]
        TestFramework["TestFramework"]
        DirectoryAttribute["DirectoryAttribute"]
        FileInlineData["FileInlineDataAttribute"]
    end
    
    TestUtils --> CompilerAssert
    TestUtils --> Compiler
    TestUtils --> TestFramework
    TestUtils --> DirectoryAttribute
    TestUtils --> FileInlineData
```

Sources: [tests/FSharp.Test.Utilities/FSharp.Test.Utilities.fsproj:1-134](), [tests/FSharp.Test.Utilities/CompilerAssert.fs:1-20](), [tests/FSharp.Test.Utilities/Compiler.fs:1-40]()

## Test Execution Flow

The following diagram illustrates how compiler tests are typically executed:

```mermaid
flowchart TD
    A["Test Source Code"] --> B["Compilation"]
    B --> C{"Compile Success?"}
    C -->|Yes| D["Check Output"]
    C -->|No| E["Check Expected Errors"]
    
    D --> F["IL Verification"]
    D --> G["Runtime Execution"]
    D --> H["Baseline Comparison"]
    
    E --> I["Error Baseline Comparison"]
    
    subgraph "Verification Steps"
        F
        G
        H
        I
    end
```

Sources: [tests/FSharp.Test.Utilities/CompilerAssert.fs:471-507](), [tests/FSharp.Test.Utilities/ILChecker.fs:125-186]()

## Test Utilities and Components

### Compiler Component

The `Compiler` module is the core component that manages compilation for tests. It provides:

- Source code management
- Compilation unit creation
- Output and error handling
- IL and error baseline management

The key types in the Compiler module include:

- `CompilationUnit`: Represents a compilation unit (F#/C#/IL)
- `FSharpCompilationSource`: Contains F# source code and compilation options
- `CSharpCompilationSource`: Contains C# source code and compilation options
- `CompilationOutput`: Represents the results of a compilation
- `CompilationResult`: Success or failure of a compilation with output

Sources: [tests/FSharp.Test.Utilities/Compiler.fs:33-200]()

### CompilerAssert

`CompilerAssert` provides assertion helpers for testing the compiler. It offers methods for:

- Compiling code and verifying success/failure
- Executing compiled code
- Verifying IL output
- Checking error messages
- Comparing against baseline files

```mermaid
classDiagram
    class CompilerAssert {
        +Compile(compilationUnit)
        +CompileAndRun(compilationUnit)
        +CompileExeAndRun(compilationUnit)
        +Pass(compilationUnit)
        +RunAndVerify(compilationUnit)
        +CompileLibraryAndVerifyIL(compilationUnit, expectedIL)
        +ParseAndCheckFile(filename, source)
        +Fail(compilationUnit, expectedErrors)
        +VerifyErrorsAndWarnings(compilationUnit, expectedErrors)
    }
    
    class ILVerifier {
        +VerifyIL(expectedIL)
    }
    
    CompilerAssert --> ILVerifier: uses
```

Sources: [tests/FSharp.Test.Utilities/CompilerAssert.fs:300-507]()

### IL Checking

The `ILChecker` module verifies the IL code generated by the compiler against expected patterns. It provides:

- IL normalization and formatting
- Comparison against expected IL patterns
- Detailed error reporting for IL mismatches
- Support for baseline files

Sources: [tests/FSharp.Test.Utilities/ILChecker.fs:12-192]()

## Test Patterns and Approaches

### Baseline Testing

A common pattern in the F# compiler tests is baseline testing, where test output is compared against stored baseline files.

```mermaid
flowchart LR
    A["Source Code"] --> B["Compiler"]
    B --> C["Output (IL/Errors)"]
    C --> D{"Compare with Baseline"}
    D --> E["Test Passes"]
    D --> F["Test Fails"]
    G["Baseline File (.bsl)"] --> D
```

Baseline files are stored with `.bsl` extensions and contain expected outputs for tests. When IL code is checked, it's normalized to remove irrelevant differences (like comments, whitespace, etc.).

Sources: [tests/FSharp.Test.Utilities/Compiler.fs:231-275](), [tests/FSharp.Test.Utilities/ILChecker.fs:31-95]()

### Test Categories

The F# compiler tests are organized into several categories:

1. **Conformance Tests**: Verify the compiler's conformance to F# language specifications
2. **Error Message Tests**: Validate error messages and their formatting
3. **IL Emission Tests**: Check the IL code generated by the compiler
4. **Compiler Options Tests**: Test various compiler options and their effects
5. **Component Tests**: Test specific compiler components in isolation
6. **Static Linking Tests**: Validate static linking features

Sources: [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj:33-139](), [tests/fsharp/Compiler/CodeGen/EmittedIL/StaticLinkTests.fs:14-242]()

## Writing Tests

Tests are typically written using xUnit with custom attributes to improve testing efficiency and readability.

### DirectoryAttribute

The `DirectoryAttribute` helps load entire directories of test files:

```csharp
[<Theory; Directory("YourTestDirectory")>]
let ``Your test name`` compilation =
    compilation
    |> getCompilation
    |> asExe
    |> verifyILBaseline
```

Sources: [tests/FSharp.Test.Utilities/DirectoryAttribute.fs:1-34]()

### Single Test Helper

For simple tests, the `singleTest` helpers provide a straightforward way to compile and validate code:

```csharp
[<Fact>]
let ``Your test name`` () = 
    singleTestBuildAndRun "path/to/test/directory" FSC_OPTIMIZED
```

Sources: [tests/fsharp/single-test.fs:12-39](), [tests/fsharp/single-test.fs:214-325]()

### Component Tests

Component tests target specific compiler components with specialized tests:

```mermaid
graph TB
    CompTests["FSharp.Compiler.ComponentTests"]
    Conformance["Conformance Tests"]
    EmittedIL["EmittedIL Tests"]
    ErrorMsgs["Error Messages Tests"]
    Language["Language Tests"]
    Interop["Interop Tests"]
    TypeChecks["Type Checks Tests"]
    
    CompTests --> Conformance
    CompTests --> EmittedIL
    CompTests --> ErrorMsgs
    CompTests --> Language
    CompTests --> Interop
    CompTests --> TypeChecks
    
    subgraph "Conformance Areas"
        Basic["Basic Grammar Elements"]
        PatternMatch["Pattern Matching"]
        Types["Types"]
        UOM["Units of Measure"]
    end
    
    Conformance --> Basic
    Conformance --> PatternMatch
    Conformance --> Types
    Conformance --> UOM
```

Sources: [tests/FSharp.Compiler.ComponentTests/FSharp.Compiler.ComponentTests.fsproj:33-139]()

## Running Tests

### Running Tests Locally

Tests can be run using standard .NET testing commands:

```bash
dotnet test tests/FSharp.Compiler.ComponentTests
```

For more specific test runs:

```bash
dotnet test --filter "FullyQualifiedName~EmittedIL"
```

### Test Execution Pipeline

The test execution pipeline uses a combination of the compiler service and assertion helpers:

```mermaid
flowchart TD
    A["Test Method"] --> B["Create CompilationUnit"]
    B --> C["Call CompilerAssert"]
    C --> D["FSharpChecker"]
    D --> E["Process Compilation Results"]
    E --> F{"Check Results"}
    F -->|"Success"| G["Verify Output (e.g., IL)"]
    F -->|"Expected Failure"| H["Verify Error Messages"]
    G --> I["Test Completion"]
    H --> I
```

Sources: [tests/FSharp.Test.Utilities/CompilerAssertHelpers.fs:310-395](), [tests/FSharp.Test.Utilities/CompilerAssert.fs:800-900]()

## Testing Specialized Compiler Features

### Static Linking Tests

Special tests exist for verifying static linking functionality, where dependencies are embedded into the output assembly:

```csharp
[<Fact>]
let ``Static link simple library``() =
    let module1 = // Define library
        Compilation.Create(source, Library)

    let module2 = // Define executable with static link reference
        Compilation.Create(source, Exe, 
            cmplRefs=[CompilationReference.CreateFSharp(module1, staticLink=true)])

    CompilerAssert.Execute(module2)
```

Sources: [tests/fsharp/Compiler/CodeGen/EmittedIL/StaticLinkTests.fs:14-156]()

### IL Testing

Many tests focus on IL code generation to ensure the compiler produces correct and efficient IL:

```csharp
[<Theory; FileInlineData("Structs02_asNetStandard20.fs")>]
let ``Structs as NetStandard 2.0`` compilation =
    compilation
    |> getCompilation
    |> asExe
    |> withTargetFramework TargetFramework.NetStandard20
    |> verifyILBaseline
```

Sources: [tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Misc.fs:9-18](), [tests/FSharp.Compiler.ComponentTests/EmittedIL/Misc/Structs02_asNetStandard20.fs:1-18]()

## Conclusion

The F# compiler testing framework provides a comprehensive set of tools and patterns for testing various aspects of the compiler. By using a combination of baseline testing, IL verification, and targeted component tests, it ensures the compiler functions correctly across a wide range of scenarios.

For more information about the testing framework and the F# compiler architecture, see the [F# Compiler Overview](#1) page.

---

# Page: Project Analysis Testing

# Project Analysis Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/service/data/CSharp_Analysis/CSharpClass.cs](tests/service/data/CSharp_Analysis/CSharpClass.cs)

</details>



## Purpose and Scope

Project Analysis Testing in the F# compiler ecosystem focuses on verifying the F# Compiler Service's ability to correctly analyze complete projects, particularly how it handles cross-language references and project-wide analysis. This testing area ensures that the compiler can correctly analyze:

- Projects with multiple files and references
- Cross-language references (especially F# to C# and vice versa)
- Type checking across project boundaries
- External symbols and types from referenced assemblies

This testing is critical because the FSharp.Compiler.Service powers Visual Studio integration and other development tools that depend on accurate project analysis for features like IntelliSense, error detection, and code navigation.

For information about general compiler functionality testing, see [Compiler Testing](#6.1).

## Test Data Organization

The project analysis tests use a structured set of test files organized in the repository:

- `tests/service/data/CSharp_Analysis/` - Contains C# code used to test F#'s ability to analyze C# types
- Other test directories contain F# projects with various configurations to test different project analysis scenarios

### C# Analysis Test Data

The C# test files like `CSharpClass.cs` contain carefully crafted language constructs that the F# compiler must correctly analyze when F# code references C# libraries:

| C# Construct | Example in Test File | Purpose |
|--------------|----------------------|---------|
| Interfaces | `ICSharpInterface` | Test interface member resolution |
| Explicit interfaces | `ICSharpExplicitInterface` | Test explicit implementation resolution |
| Class with documentation | `CSharpClass` | Test doc comment extraction |
| Multiple constructors | `CSharpClass(int)`, `CSharpClass(int, string)` | Test overload resolution |
| Methods with special parameters | `MethodWithOutref`, `MethodWithInref` | Test special parameter handling |
| Optional parameters | `Method2(string optParameter = "empty")` | Test optional parameter support |
| Generic methods | `GenericMethod<T>` with various constraints | Test generic type resolution |
| Nested types | `CSharpOuterClass.InnerClass` | Test nested type resolution |
| Generic classes | `CSharpGenericOuterClass<T>` | Test generic class analysis |

Sources: [tests/service/data/CSharp_Analysis/CSharpClass.cs:13-157]()

## Project Analysis Testing Architecture

The project analysis testing system integrates several components to validate the F# compiler service's ability to analyze projects with complex structures and cross-language references.

```mermaid
graph TD
    subgraph "Test Infrastructure"
        TestRunner["Test Runner"]
        ProjectAnalysisTests["Project Analysis Test Cases"]
        TestAssertions["Test Assertions"]
    end
    
    subgraph "FSharpCompilerService"
        FCS["FSharp.Compiler.Service"]
        ProjectLoader["Project Loading Component"]
        SymbolTable["Symbol Resolution Component"]
        TypeChecker["Type Checking Component"]
    end
    
    subgraph "TestAssets"
        FSharpProjects["F# Test Projects"]
        CSharpAssets["C# Test Assets"]
        CSharpClassFile["CSharpClass.cs"]
    end
    
    TestRunner --> ProjectAnalysisTests
    ProjectAnalysisTests --> FCS
    ProjectAnalysisTests --> TestAssertions
    
    FCS --> ProjectLoader
    FCS --> SymbolTable
    FCS --> TypeChecker
    
    ProjectLoader --> FSharpProjects
    FSharpProjects --> CSharpAssets
    CSharpAssets --> CSharpClassFile
    
    TestAssertions --> SymbolTable
    TestAssertions --> TypeChecker
```

Sources: Repository high-level architecture and structure

## Cross-language Analysis Testing Process

The cross-language testing flow verifies that F# code can correctly interoperate with C# code and libraries.

```mermaid
flowchart TD
    Start["Start Test"] --> LoadFSharp["Load F# Test Project"]
    LoadFSharp --> ResolveCSharp["Resolve C# Reference"]
    ResolveCSharp --> ReadMetadata["Read Referenced Assembly Metadata"]
    ReadMetadata --> ExtractTypes["Extract C# Type Information"]
    ExtractTypes --> PerformAnalysis["Analyze F# Code with References"]
    
    PerformAnalysis --> VerifyClasses["Verify C# Class Resolution"]
    PerformAnalysis --> VerifyInterfaces["Verify Interface Implementation"]
    PerformAnalysis --> VerifyMethods["Verify Method Signatures"]
    PerformAnalysis --> VerifyGenerics["Verify Generic Type Handling"]
    PerformAnalysis --> VerifySpecialParams["Verify Special Parameters"]
    
    subgraph "CSharpTestTypes"
        CSharpClass["CSharpClass"]
        ICSharpInterface["ICSharpInterface"]
        CSharpGenerics["GenericMethod<T>"]
        SpecialParams["out/ref/optional parameters"]
        NestedTypes["CSharpOuterClass.InnerClass"]
    end
    
    VerifyClasses --> CSharpClass
    VerifyInterfaces --> ICSharpInterface
    VerifyGenerics --> CSharpGenerics
    VerifySpecialParams --> SpecialParams
    VerifyMethods --> NestedTypes
```

Sources: [tests/service/data/CSharp_Analysis/CSharpClass.cs:13-157]()

## C# Construct Mapping to F#

When F# code references C# libraries, the compiler must map C# constructs to their F# equivalents. The following table shows key mappings that are tested:

| C# Construct | F# Equivalent | Testing Considerations |
|--------------|---------------|------------------------|
| Class | Class/Type | Inheritance, interface implementation |
| Interface | Interface | Method and property signatures |
| Property with get/set | Property with get/set | Accessibility, type resolution |
| Event | Event | Event handler type, add/remove methods |
| Generic method | Generic function | Type constraints, inference |
| Explicit interface implementation | Explicit interface implementation | Member resolution through interface |
| Optional parameter | Optional parameter | Default value correctness |
| out parameter | outref parameter | Parameter direction handling |
| in parameter | inref parameter | Read-only reference handling |
| Nested types | Nested types | Proper qualification, accessibility |

Sources: [tests/service/data/CSharp_Analysis/CSharpClass.cs:13-157]()

## Key Test Scenarios

Based on the test data, project analysis tests verify these key scenarios:

1. **Basic Type Resolution**: Ensuring that C# types are correctly represented in the F# type system
   - Example: `CSharpClass` should be resolvable with correct inheritance and interfaces

2. **Member Resolution**: Verifying that methods, properties, and events from C# are accessible with correct signatures
   - Examples: `Method`, `Property`, `Event` from `CSharpClass`

3. **Special Parameter Handling**: Testing how F# handles C# methods with special parameter types
   - Examples: `MethodWithOutref`, `MethodWithInref`, `Method2` (optional parameter), `Method3` (params array)

4. **Generic Resolution**: Validating that generic types and methods with constraints are correctly represented
   - Examples: `GenericMethod<T>`, `GenericMethod2<T> where T : class`, `CSharpGenericOuterClass<T>`

5. **Nested Type Accessibility**: Ensuring that nested types can be correctly accessed
   - Example: `CSharpOuterClass.InnerClass`, `CSharpOuterClass.InnerEnum`

6. **Interface Implementation Analysis**: Verifying correct analysis of interface implementations
   - Examples: Normal implementation of `ICSharpInterface` and explicit implementation of `ICSharpExplicitInterface`

Sources: [tests/service/data/CSharp_Analysis/CSharpClass.cs:13-157]()

## Implementation Verification

Project analysis tests don't just verify that types can be resolved - they must also verify that the resolved types accurately represent the original code. For example:

- An explicitly implemented interface method in C# should be correctly identified as such in F#
- Generic type constraints should be preserved and enforced
- XML documentation from C# should be available when accessing types from F#
- Method overloads should be correctly distinguished
- Parameter modifiers (ref, out, in, params) should be preserved

The comprehensive nature of the `CSharpClass.cs` test file suggests that these tests systematically verify the F# compiler's ability to analyze and represent external code with all its nuances.

Sources: [tests/service/data/CSharp_Analysis/CSharpClass.cs:13-157]()

## Test Execution and Extension

While the specific test runner implementation isn't provided, these tests would typically:

1. Load an F# project that references C# code (either directly or through an assembly)
2. Use the FSharp.Compiler.Service to analyze the project
3. Make assertions about the analysis results (symbol table, type information, etc.)
4. Verify that cross-language references are correctly resolved

To extend these tests, you would typically:
1. Add new C# language constructs to test files
2. Create new F# projects that reference those constructs
3. Add test cases that verify correct analysis

This systematic approach ensures that the F# compiler service can correctly handle the wide variety of constructs that appear in real-world .NET projects, which is critical for IDE tooling and cross-language development.

---

# Page: Contributing to F#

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