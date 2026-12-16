<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 7 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)

</details>



This document describes the development practices, testing infrastructure, and continuous integration/deployment (CI/CD) pipelines used in the UELib project. It covers how to run tests, interpret test results, monitor performance through benchmarking, and understand the automated workflows that validate code quality.

For information about the core library architecture and how it processes packages, see [Core Architecture](#2). For details on game-specific customization that tests validate, see [Game-Specific Support](#5).

---

## Overview

UELib employs a multi-layered testing strategy consisting of:

1. **Unit and Integration Tests** - MSTest-based test suite that validates package loading and deserialization across 40+ games
2. **Benchmark Suite** - BenchmarkDotNet performance monitoring for critical operations
3. **CI/CD Workflows** - Three GitHub Actions workflows for automated testing, benchmarking, and publishing

The test infrastructure is designed to validate the library's ability to correctly deserialize and decompile packages from a wide range of Unreal Engine versions (UE1 through UE4) and game-specific modifications.

---

## Test Infrastructure

### Test Project Structure

```mermaid
graph TB
    TestProject["Test/Eliot.UELib.Test.csproj<br/>MSTest project"]
    
    subgraph TestCategories["Test Categories"]
        PackageTests["PackageTests.cs<br/>Game-specific package validation"]
        StreamTests["StreamTests<br/>Binary stream operations"]
        UnitTests["Unit Tests<br/>Component-level validation"]
    end
    
    subgraph TestAssets["Test Assets"]
        TestUC1["TestUC1.u<br/>UE1 test package"]
        TestUC2["TestUC2.u<br/>UE2 test package"]
        TestUC3["TestUC3.u<br/>UE3 test package"]
        GamePackages["Real Game Packages<br/>Environment variable path"]
    end
    
    subgraph TestInfra["Test Infrastructure"]
        TestLogService["TestLogService<br/>Test-specific logging"]
        InitTest["InitializeTest<br/>Setup helpers"]
    end
    
    TestProject --> PackageTests
    TestProject --> StreamTests
    TestProject --> UnitTests
    
    PackageTests --> TestUC1
    PackageTests --> TestUC2
    PackageTests --> TestUC3
    PackageTests --> GamePackages
    
    PackageTests -.uses.- TestLogService
    PackageTests -.uses.- InitTest
```

**Sources:** [Test/upk/Builds/PackageTests.cs:1-580]()

### Test Asset Management

The test suite uses two types of test assets:

| Asset Type | Purpose | Location |
|------------|---------|----------|
| Synthetic Test Packages | `TestUC1.u`, `TestUC2.u`, `TestUC3.u` | Embedded in test project |
| Real Game Packages | Full game packages for validation | External directory via `UEGamesTestDirectory` environment variable |

The environment variable `UEGamesTestDirectory` must be set to the root directory containing game packages organized by game title. Tests check for this variable and mark themselves as inconclusive if the required packages are not found.

**Sources:** [Test/upk/Builds/PackageTests.cs:296-301]()

---

## Package Testing System

### TestPackages Method

The core testing logic is implemented in the `TestPackages` method, which accepts multiple parameters to configure test behavior:

```mermaid
flowchart TD
    Start["TestPackages Invoked"] --> EnvCheck{"Environment<br/>variable set?"}
    EnvCheck -->|No| Inconclusive["Mark test as<br/>Inconclusive"]
    EnvCheck -->|Yes| EnumerateFiles["Enumerate *.u, *.upk,<br/>*.uasset files"]
    
    EnumerateFiles --> CheckCount{"Files found?"}
    CheckCount -->|No| Inconclusive
    CheckCount -->|Yes| SetConfig["Set UnrealConfig.SuppressSignature = true"]
    
    SetConfig --> ParallelLoop["Parallel loop<br/>(3 tasks in Release, 1 in Debug)"]
    
    ParallelLoop --> LoadPackage["Create UPackageStream<br/>Open file"]
    LoadPackage --> CreateLinker["new UnrealPackage(stream)<br/>Set BuildTarget if forced"]
    CreateLinker --> Deserialize["linker.Deserialize(stream)"]
    
    Deserialize --> AssertBuild{"BuildName<br/>matches?"}
    AssertBuild -->|Forced build set| AssertForced["Assert forcedBuild == linker.Build.Name"]
    AssertBuild -->|No force| AssertPlatform
    AssertForced --> AssertPlatform{"Platform<br/>matches?"}
    
    AssertPlatform --> CheckCompression{"Compressed<br/>chunks?"}
    CheckCompression -->|Yes| SkipAnalysis["Skip further analysis"]
    CheckCompression -->|No| InitPackage["InitializePackage<br/>Construct | RegisterClasses"]
    
    InitPackage --> LoadObjects["Load all objects<br/>Deserialize bytecode"]
    LoadObjects --> CollectExceptions["Collect exceptions<br/>from failed objects"]
    
    CollectExceptions --> NextFile{"More files?"}
    NextFile -->|Yes| LoadPackage
    NextFile -->|No| AssertNoExceptions["Assert exceptions.Count == 0"]
    
    SkipAnalysis --> NextFile
```

**Sources:** [Test/upk/Builds/PackageTests.cs:285-379]()

### Test Execution Parameters

The `TestPackages` method signature:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `packagesPath` | `string` | Relative path from `UEGamesTestDirectory` |
| `packagesBuild` | `BuildName` | Expected build name for validation |
| `packagesPlatform` | `BuildPlatform` | Expected cooker platform (PC/Console/Mobile) |
| `forcedBuild` | `BuildName` | Override auto-detection with specific build |
| `forcedGeneration` | `BuildGeneration` | Override generation (UE1/UE2/UE3/UE4) |
| `shouldTestSerialization` | `bool` | Enable serialization round-trip testing |

**Sources:** [Test/upk/Builds/PackageTests.cs:285-294]()

### Game-Specific Test Cases

The test suite includes over 40 game-specific test cases decorated with `[DataRow]` attributes:

```mermaid
graph LR
    subgraph UE1["UE1 Games"]
        Unreal["Unreal<br/>BuildName.Unreal1"]
        UT["UnrealTournament<br/>BuildName.UT"]
        Undying["Clive Barker's Undying<br/>BuildName.Undying"]
    end
    
    subgraph UE2["UE2 Games"]
        UT2004["UT2004<br/>BuildName.UT2004"]
        Unreal2["Unreal 2<br/>BuildName.Unreal2"]
        AA2["America's Army 2<br/>BuildName.AA2_2_5/2_6"]
    end
    
    subgraph UE3Willow["UE3 Willow Branch"]
        BL1["Borderlands<br/>BuildName.Borderlands"]
        BL2["Borderlands2<br/>BuildName.Borderlands2"]
        Battleborn["Battleborn<br/>BuildName.Battleborn"]
    end
    
    subgraph UE3Batman["UE3 Batman Branch"]
        Batman1["Batman Asylum<br/>BuildName.Batman1"]
        Batman2["Batman City<br/>BuildName.Batman2"]
        Batman3["Batman Origins<br/>BuildName.Batman3"]
        Batman4["Batman Knight<br/>BuildName.Batman4"]
    end
    
    subgraph UE3Other["Other UE3 Games"]
        GoW["Gears of War 1-3<br/>BuildName.GoW1/2/3"]
        BioShock["BioShock Infinite<br/>BuildName.Bioshock_Infinite"]
        MirrorsEdge["Mirrors Edge<br/>BuildName.MirrorsEdge"]
    end
```

**Sources:** [Test/upk/Builds/PackageTests.cs:12-284]()

### Object Loading and Validation

The `AssertPackage` method performs comprehensive object validation:

```mermaid
flowchart TD
    Start["AssertPackage(linker, exceptions)"] --> Init["InitializePackage<br/>Construct | RegisterClasses"]
    Init -->|Exception| CatchInit["Add NotSupportedException<br/>to exceptions list"]
    Init -->|Success| FilterObjects["Filter export objects<br/>Exclude imports"]
    
    FilterObjects --> SeparateKnown["Separate known objects<br/>from UnknownObject instances"]
    
    SeparateKnown --> LoadKnown["ForEach compatible object:<br/>TryLoadObject()"]
    
    LoadKnown --> CheckStruct{"Object is<br/>UStruct?"}
    CheckStruct -->|Yes| DeserBytecode["ByteCodeManager.Deserialize()"]
    CheckStruct -->|No| NextObject
    
    DeserBytecode -->|Exception| CatchBytecode["Add DeserializationException<br/>Log to TestLogService"]
    DeserBytecode -->|Success| NextObject{"More objects?"}
    
    NextObject -->|Yes| LoadKnown
    NextObject -->|No| CheckUnknown{"UnknownObject<br/>instances?"}
    
    CheckUnknown -->|Yes| LogUnknown["Log count of unrecognized<br/>classes and exports"]
    CheckUnknown -->|No| CollectExceptions
    
    LogUnknown --> CollectExceptions["Collect all obj.ThrownException<br/>from objects"]
    
    CatchInit --> Return
    CatchBytecode --> NextObject
    CollectExceptions --> Return["Return to caller"]
```

**Sources:** [Test/upk/Builds/PackageTests.cs:381-468]()

### Parallel Test Execution

The test suite uses parallel task execution to improve performance:

```csharp
const int maxTasks = 1;  // DEBUG build
const int maxTasks = 3;  // RELEASE build
```

Files are processed in batches of `maxTasks` size, with each batch running concurrently. This balances test execution speed with resource constraints.

**Sources:** [Test/upk/Builds/PackageTests.cs:320-374]()

---

## UDK-Specific Testing

### UDK Version Matrix

The test suite includes a dedicated `TestUDKPackages` method that validates multiple UDK releases, each with different package format versions:

| UDK Release | Package Version | Notable Games |
|-------------|-----------------|---------------|
| UDK-2009-11 | v648 | The Ball |
| UDK-2010-06 | v727 | BioShock Infinite (base) |
| UDK-2011-01 | v805 | Rock of Ages, Tribes, Batman Asylum (base) |
| UDK-2011-06 | v832 | Remember Me, Borderlands 2 (base), Quantum |
| UDK-2012-07 | v860 | Chivalry: Medieval Warfare, Hawken |
| UDK-2015-02 | v868 | Latest supported UDK |

The method tracks unique package versions encountered during testing and logs them for validation:

```
Unique package versions: [648/0,664/0,706/0,727/0,737/0,...]
```

**Sources:** [Test/upk/Builds/PackageTests.cs:470-578]()

---

## CI/CD Pipeline Architecture

### Workflow Overview

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        PushTrigger["Push to any branch"]
        PRTrigger["Pull Request<br/>open/sync"]
        TagTrigger["Version tag<br/>(X.Y.Z format)"]
        MasterPush["Push to master"]
        ManualDispatch["Manual workflow<br/>dispatch"]
    end
    
    subgraph Workflows["GitHub Actions Workflows"]
        TestWorkflow["test.yml<br/>MSTest runner<br/>ubuntu-latest"]
        BenchWorkflow["benchmark.yml<br/>BenchmarkDotNet<br/>ubuntu-latest"]
        PublishWorkflow["publish.yml<br/>Build & publish<br/>windows-2022"]
    end
    
    subgraph Outputs["Workflow Outputs"]
        TestResults["Test pass/fail<br/>Exception logs"]
        BenchResults["Benchmark results<br/>JSON export<br/>Alert on 200% regression"]
        NuGetPackage["NuGet package<br/>Eliot.UELib.X.Y.Z.nupkg"]
        GitHubArtifact["GitHub artifact<br/>Release attachment"]
        GitHubRelease["GitHub Release<br/>Version page"]
    end
    
    PushTrigger --> TestWorkflow
    PRTrigger --> TestWorkflow
    MasterPush --> BenchWorkflow
    TagTrigger --> PublishWorkflow
    ManualDispatch --> PublishWorkflow
    
    TestWorkflow --> TestResults
    BenchWorkflow --> BenchResults
    PublishWorkflow --> NuGetPackage
    PublishWorkflow --> GitHubArtifact
    PublishWorkflow --> GitHubRelease
```

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

### Test Workflow (test.yml)

The test workflow runs on every push and pull request:

**Trigger Conditions:**
- Push to any branch
- Pull request opened or synchronized

**Execution Steps:**

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `actions/checkout@v6` | Clone repository |
| Setup .NET | `actions/setup-dotnet@v5` | Install .NET 8.0.x SDK |
| Restore | `dotnet restore Test/Eliot.UELib.Test.csproj` | Download dependencies |
| Build | `dotnet build Test/Eliot.UELib.Test.csproj --no-restore` | Compile test project |
| Test | `dotnet test Test/Eliot.UELib.Test.csproj --no-build --verbosity normal` | Execute MSTest suite |

**Runner:** `ubuntu-latest`

**Sources:** [.github/workflows/test.yml:1-29]()

### Benchmark Workflow (benchmark.yml)

The benchmark workflow tracks performance regressions on the master branch:

**Trigger Conditions:**
- Push to master branch only

**Permissions Required:**
```yaml
contents: write      # Store benchmark results
deployments: write   # Update GitHub Pages
```

**Execution Steps:**

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `actions/checkout@v6` | Clone repository |
| Setup .NET | `actions/setup-dotnet@v5` | Install .NET 8.0.x SDK |
| Run Benchmark | `cd Benchmark && dotnet run -c Release --exporters json --filter '*'` | Execute all benchmarks |
| Store Results | `rhysd/github-action-benchmark@v1` | Archive results, check regression threshold |

**Benchmark Configuration:**

| Setting | Value |
|---------|-------|
| Tool | `benchmarkdotnet` |
| Output File | `Benchmark/BenchmarkDotNet.Artifacts/results/Eliot.UELib.Benchmark.Benchmarks-report-full-compressed.json` |
| Alert Threshold | `200%` (2x regression) |
| Auto-push | `true` |
| Comment on Alert | `true` |

**Runner:** `ubuntu-latest`

**Sources:** [.github/workflows/benchmark.yml:1-34]()

### Publish Workflow (publish.yml)

The publish workflow builds and distributes release packages:

**Trigger Conditions:**
- Tag pushed matching `^[0-9]+\.[0-9]+\.[0-9]+$` (semantic versioning)
- Manual workflow dispatch

**Multi-Job Architecture:**

```mermaid
flowchart LR
    subgraph BuildJob["build job (windows-2022)"]
        Restore["dotnet restore<br/>src/Eliot.UELib.csproj"]
        Build["dotnet build<br/>src/Eliot.UELib.csproj"]
        Pack["dotnet pack<br/>--configuration Release"]
        PublishNuGet["Publish to NuGet<br/>alirezanet/publish-nuget@v3.1.0"]
        UploadArtifact["Upload artifact<br/>actions/upload-artifact@v6"]
    end
    
    subgraph ReleaseJob["release job (ubuntu)"]
        CreateRelease["Create GitHub Release<br/>elgohr/Github-Release-Action@v5"]
    end
    
    Restore --> Build --> Pack --> PublishNuGet --> UploadArtifact
    BuildJob -.runs parallel to.- ReleaseJob
```

**Build Job Steps:**

| Step | Platform | Purpose |
|------|----------|---------|
| Restore | Windows 2022 | Restore NuGet packages |
| Build | Windows 2022 | Compile library |
| Pack | Windows 2022 | Create NuGet package |
| Publish to NuGet | Windows 2022 | Upload to nuget.org |
| Upload Artifact | Windows 2022 | Store package for release |

**Release Job Steps:**

| Step | Platform | Purpose |
|------|----------|---------|
| Create Release | Ubuntu | Create GitHub release page with version tag |

**Environment Variables:**
- `VERSION_STATIC`: Set from `${{ github.ref_name }}` (the tag name)
- `NUGET_KEY`: Secret token from `${{ secrets.NUGET_API_KEY }}`

**Sources:** [.github/workflows/publish.yml:1-70]()

---

## Benchmarking System

### Benchmark Project Structure

The benchmarking system uses BenchmarkDotNet to measure performance-critical operations:

```
Benchmark/
├── Eliot.UELib.Benchmark.csproj
├── Benchmarks.cs                    # Benchmark definitions
└── BenchmarkDotNet.Artifacts/       # Output directory
    └── results/
        └── *-report-full-compressed.json
```

### Benchmark Categories

Typical benchmarks include:

| Benchmark Category | Target Operations | Metrics |
|-------------------|------------------|---------|
| Stream Operations | `UPackageStream.Read*()`, `UPackageStream.Write*()` | Throughput, allocations |
| Package Loading | `UnrealLoader.LoadPackage()` | Time, memory |
| Deserialization | `UObject.Load()`, `UStruct.DeserializeScript()` | Time per object |
| Decompilation | `UClass.Decompile()` | Time per class |

### Regression Detection

The benchmark workflow monitors for performance regressions:

```yaml
alert-threshold: '200%'
comment-on-alert: true
```

If any benchmark result exceeds 200% (2x) of the baseline:
1. A comment is automatically added to the commit
2. The regression is flagged for investigation
3. Historical trend data is available on GitHub Pages

**Sources:** [.github/workflows/benchmark.yml:32-33]()

---

## Debugging and Logging

### Test Logging Infrastructure

While the provided files don't show the full `TestLogService` implementation, the test suite uses it for exception logging:

```csharp
LibServices.LogService.Log($"Script deserialization exception {exception} for {obj.GetReferencePath()}");
```

**Key Logging Points:**

| Location | Purpose |
|----------|---------|
| Package validation start | Log file path being validated |
| Build detection | Log detected build vs. expected build |
| Cooker platform detection | Log detected platform |
| Compressed package detection | Log skipped analysis |
| Bytecode deserialization failure | Log exception with object reference path |
| Unrecognized exports | Log count and class names |

**Sources:** [Test/upk/Builds/PackageTests.cs:330-464]()

### Exception Collection Strategy

The test suite uses a "collect-then-assert" pattern rather than failing immediately:

```mermaid
flowchart TD
    Start["Test execution begins"] --> InitList["exceptions = new List<Exception>()"]
    InitList --> ProcessFiles["Process files in parallel"]
    
    ProcessFiles --> LoadFile["Load and validate file"]
    LoadFile -->|Exception| AddToList["exceptions.Add(exception)"]
    LoadFile -->|Success| NextFile
    AddToList --> NextFile{"More files?"}
    
    NextFile -->|Yes| LoadFile
    NextFile -->|No| FinalAssert["Assert.AreEqual(0, exceptions.Count)"]
    
    FinalAssert -->|Failures exist| OutputAll["Output all collected exceptions<br/>with context"]
```

This approach ensures that:
1. All files in a game directory are tested
2. Multiple failures are reported together
3. Test output provides comprehensive failure information

**Sources:** [Test/upk/Builds/PackageTests.cs:303-378]()

### Debug vs. Release Behavior

The test suite adapts its parallelism based on build configuration:

```csharp
#if DEBUG
    const int maxTasks = 1;  // Single-threaded for debugging
#else
    const int maxTasks = 3;  // Parallel execution for speed
#endif
```

**Debug Configuration Benefits:**
- Sequential execution simplifies debugging
- Easier to trace exception call stacks
- Predictable execution order

**Release Configuration Benefits:**
- Faster test execution (3x parallelism)
- Efficient CI/CD pipeline
- Better resource utilization

**Sources:** [Test/upk/Builds/PackageTests.cs:320-324]()

---

## Branch-Specific Testing

### Willow Branch Validation

The Willow branch (Borderlands series) includes custom tokens that require specific validation:

**Custom Tokens Tested:**
- `AttributeVariableToken` (opcodes 0x59, 0x5B, or 0x5E depending on game version)
- `LetAttributeToken` (opcodes 0x5A, 0x5C, or 0x5F depending on game version)
- `LocalVariableToken<T>` with type-specific opcodes (0x4C-0x50)
- `ScriptConversionConstToken` (opcode 0x5B in Battleborn)

**Custom Property Types:**
- `UByteAttributeProperty`
- `UFloatAttributeProperty`
- `UIntAttributeProperty`

Test cases for Borderlands games validate that these custom classes are correctly registered and deserialized.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:1-92](), [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69](), [Test/upk/Builds/PackageTests.cs:81-104]()

### Version Detection Testing

Each test case validates build detection by asserting the detected build name:

```csharp
Console.WriteLine($@"Detected build: {linker.Build} and expected build: {packagesBuild}");

if (forcedBuild != BuildName.Unset)
{
    Assert.AreEqual(forcedBuild, linker.Build.Name);
}
```

This ensures that:
1. Auto-detection correctly identifies game builds
2. Forced build targets override auto-detection
3. Build attributes (see [Build Detection and GameBuild System](#5.1)) are properly configured

**Sources:** [Test/upk/Builds/PackageTests.cs:341-346]()

---

## Running Tests Locally

### Prerequisites

1. .NET 8.0 SDK or later
2. MSTest test runner (included with .NET SDK)
3. (Optional) Game packages directory

### Basic Test Execution

**Run all tests:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj --verbosity normal
```

**Run tests with detailed output:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj --verbosity detailed
```

**Run specific test method:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj --filter "TestPackages"
```

### Game Package Testing

To run tests against real game packages:

**Set environment variable (Windows):**
```powershell
$env:UEGamesTestDirectory = "C:\Games"
```

**Set environment variable (Linux/macOS):**
```bash
export UEGamesTestDirectory="/path/to/games"
```

**Expected directory structure:**
```
$UEGamesTestDirectory/
├── Borderlands/
│   └── *.upk
├── Batman Asylum/
│   └── *.xxx
├── UT2004/
│   └── *.u
└── ...
```

Tests without the environment variable will be marked as `Inconclusive` rather than failing.

**Sources:** [Test/upk/Builds/PackageTests.cs:296-301]()

---

## Contributing Guidelines

### Adding New Game Tests

To add a new game to the test suite:

1. **Add `[DataRow]` attribute** to `TestPackages` or `TestUDKPackages`:
   ```csharp
   [DataRow(@"NewGame\",
       BuildName.NewGame,
       BuildPlatform.PC
   )]
   ```

2. **Register build name** in `BuildName` enum (see [Build Detection and GameBuild System](#5.1))

3. **Create `BuildAttribute`** if version detection is needed

4. **Implement `EngineBranch`** if game has custom serialization (see [Engine Branches](#5.2))

5. **Add custom tokens** if game has modified bytecode (see [Custom Tokens and Properties](#5.4))

### Adding New Benchmarks

To add performance benchmarks:

1. Add method to `Benchmark/Benchmarks.cs`
2. Decorate with `[Benchmark]` attribute
3. Run locally: `cd Benchmark && dotnet run -c Release`
4. Verify results before committing

### Workflow Modifications

When modifying workflows:

1. Test workflow changes on a branch before merging to master
2. Validate YAML syntax using `actionlint` or GitHub's workflow editor
3. Check required secrets are documented if added
4. Verify permissions are minimal for security

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

---

