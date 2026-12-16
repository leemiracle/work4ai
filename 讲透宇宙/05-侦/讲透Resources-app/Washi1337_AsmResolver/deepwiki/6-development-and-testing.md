<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/AsmResolver · page 6 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-and-publish.yml](.github/workflows/test-and-publish.yml)
- [.github/workflows/test-results-publish.yml](.github/workflows/test-results-publish.yml)
- [src/Directory.Build.props](src/Directory.Build.props)
- [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj](test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj)
- [test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs](test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs)
- [test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs](test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs)
- [test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs)
- [test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs)
- [test/AsmResolver.Benchmarks/Program.cs](test/AsmResolver.Benchmarks/Program.cs)
- [test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs](test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs)
- [test/AsmResolver.Benchmarks/Properties/Resources.resx](test/AsmResolver.Benchmarks/Properties/Resources.resx)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.ManyMethods.deflate](test/AsmResolver.Benchmarks/Resources/HelloWorld.ManyMethods.deflate)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.SingleFile.v6.exe](test/AsmResolver.Benchmarks/Resources/HelloWorld.SingleFile.v6.exe)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.pumped.deflate](test/AsmResolver.Benchmarks/Resources/HelloWorld.pumped.deflate)
- [test/AsmResolver.Benchmarks/Resources/Test.dll](test/AsmResolver.Benchmarks/Resources/Test.dll)
- [test/AsmResolver.Benchmarks/Utilities.cs](test/AsmResolver.Benchmarks/Utilities.cs)
- [test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj](test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj](test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x64.exe](test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x64.exe)
- [test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x86.exe](test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x86.exe)
- [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj](test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj)
- [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj](test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj)
- [test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj](test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj)
- [test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj](test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj)
- [test/AsmResolver.Tests/AsmResolver.Tests.csproj](test/AsmResolver.Tests/AsmResolver.Tests.csproj)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj)
- [test/TestBinaries/DotNet/HelloWorld/HelloWorld.csproj](test/TestBinaries/DotNet/HelloWorld/HelloWorld.csproj)
- [test/TestBinaries/DotNet/TheAnswer/TheAnswer.csproj](test/TestBinaries/DotNet/TheAnswer/TheAnswer.csproj)
- [test/TestBinaries/Native/CallManagedExport/CallManagedExport.vcxproj](test/TestBinaries/Native/CallManagedExport/CallManagedExport.vcxproj)
- [test/TestBinaries/Native/SimpleDll/SimpleDll.vcxproj](test/TestBinaries/Native/SimpleDll/SimpleDll.vcxproj)
- [test/TestBinaries/Native/TlsTest/TlsTest.vcxproj](test/TestBinaries/Native/TlsTest/TlsTest.vcxproj)

</details>



This page provides a high-level overview of the development lifecycle, build systems, and verification strategies used in AsmResolver. It serves as the entry point for understanding how the codebase is maintained, tested, and released.

## Build System and Multi-Targeting

AsmResolver utilizes the .NET SDK build system with a sophisticated multi-targeting strategy to ensure compatibility across a vast range of .NET ecosystems, from legacy .NET Framework 3.5 to the latest .NET 10.0 releases.

Global build configurations are centralized in `Directory.Build.props` files. The root [Directory.Build.props:1-21]() defines versioning and common metadata, while [src/Directory.Build.props:5-12]() specifies the target frameworks for the library projects.

| Category | Target Frameworks |
| :--- | :--- |
| **Modern .NET** | `net10.0`, `net9.0`, `net8.0`, `net6.0` |
| **Legacy .NET** | `net462`, `net472`, `net35`, `netcoreapp3.1` |
| **Standard** | `netstandard2.0`, `netstandard2.1` |

Sources: [src/Directory.Build.props:6-6](), [Directory.Build.props:1-21]()

## Testing Approach

AsmResolver employs a rigorous testing methodology centered around **xUnit**. The test suite is divided into functional units that mirror the library's architectural layers. 

For a deep dive into how tests are structured and how to run them locally, see **[Test Infrastructure](#6.1)**.

### Test Projects Hierarchy
The following diagram maps the relationship between library projects and their corresponding test suites.

**Library to Test Mapping**
```mermaid
graph LR
    subgraph "Source Code (src/)"
        A["AsmResolver.dll"]
        B["AsmResolver.PE.File.dll"]
        C["AsmResolver.PE.dll"]
        D["AsmResolver.DotNet.dll"]
    end

    subgraph "Test Suites (test/)"
        TA["AsmResolver.Tests.csproj"]
        TB["AsmResolver.PE.File.Tests.csproj"]
        TC["AsmResolver.PE.Tests.csproj"]
        TD["AsmResolver.DotNet.Tests.csproj"]
    end

    TA -.->|Tests| A
    TB -.->|Tests| B
    TC -.->|Tests| C
    TD -.->|Tests| D
```

### Test Binaries (TestCases)
Unlike standard unit tests that use mocks, AsmResolver tests against real-world binaries. The `test/TestBinaries` directory contains source code for various .NET and Native "TestCases" (e.g., [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/AsmResolver.DotNet.TestCases.Methods.csproj:1-10]()). These are compiled during the build and loaded by the test runners to verify metadata reading and writing accuracy.

Sources: [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:24-32](), [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj:20-23]()

## CI/CD and Quality Assurance

The project uses **GitHub Actions** for its primary CI/CD pipeline, replacing older AppVeyor configurations. The pipeline automates building, cross-platform testing, and NuGet package publishing.

For details on the pipeline stages and performance monitoring, see **[CI/CD and Benchmarking](#6.2)**.

### CI Pipeline Overview
The workflow defined in [.github/workflows/test-and-publish.yml:1-215]() handles the lifecycle of a contribution.

**GitHub Actions Workflow**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant Env as Test Environment (Win/Linux)

    Dev->>GHA: Push to master/development
    activate GHA
    GHA->>GHA: "Calculating Version Suffix"
    GHA->>GHA: "Build" (Release Config)
    GHA->>Env: Matrix Spawn (x64)
    activate Env
    Env->>Env: "Setup .NET" (Multi-version)
    Env->>Env: "Setup Wine/Mono" (if Linux)
    Env->>Env: "Run Tests"
    Env-->>GHA: Upload .trx Results
    deactivate Env
    GHA->>GHA: "Publish Test Results"
    deactivate GHA
```

### Performance Benchmarking
AsmResolver includes a dedicated benchmarking project [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:1-38]() using **BenchmarkDotNet**. It tracks performance regressions in critical paths like PE image reading and large method body serialization [test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs:1-10]().

Sources: [.github/workflows/test-and-publish.yml:73-135](), [.github/workflows/test-results-publish.yml:1-58](), [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:9-10]()

---

