<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 11 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Cpu.65816/src/SampleRomData.cs](Diz.Cpu.65816/src/SampleRomData.cs)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [Diz.Test/Resources/asartestrun.asm](Diz.Test/Resources/asartestrun.asm)
- [Diz.Test/Resources/emptyrom.asm](Diz.Test/Resources/emptyrom.asm)
- [Diz.Test/Resources/serialize-dictionary-test.xml](Diz.Test/Resources/serialize-dictionary-test.xml)
- [Diz.Test/Tests/LogCreatorTests/LogCreator.cs](Diz.Test/Tests/LogCreatorTests/LogCreator.cs)
- [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs](Diz.Test/Tests/RomInterfaceTests/AccessTests.cs)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Tests/SerializationTests/RomByteTests.cs](Diz.Test/Tests/SerializationTests/RomByteTests.cs)
- [Diz.Test/Utils/LogWriterHelper.cs](Diz.Test/Utils/LogWriterHelper.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/Utils/TestUtil.cs](Diz.Test/Utils/TestUtil.cs)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)

</details>



This page documents the `Diz.Test` project: its xUnit-based test suite structure, shared testing infrastructure, sample data factories, embedded resource files, and the patterns used across test categories.

For background on the systems under test, see: [Core Data Model](#3), [XML Serialization](#6.1), [Project File Migration System](#6.2), [65816 CPU Module](#4), and [Assembly Export](#7.2).

---

## Project Setup

`Diz.Test` targets `net9.0` and does not reference any WinForms UI projects, keeping it headless.

**Project references:**

| Dependency | Role in Tests |
|---|---|
| `Diz.Core` | Data model, serialization, migration |
| `Diz.Cpu.65816` | CPU logic, `SnesSampleRomDataFactory` |
| `Diz.LogWriter` | Assembly export logic under test |
| `Diz.Controllers` | Controller-layer integration tests |

**NuGet packages:**

| Package | Purpose |
|---|---|
| `xunit` / `xunit.runner.visualstudio` | Test runner |
| `FluentAssertions` | Assertion DSL |
| `Moq` | Mocking framework |
| `LightInject` | IoC container reused from production code |
| `BenchmarkDotNet` | Performance benchmarks (in separate benchmark files) |

Sources: [Diz.Test/Diz.Test.csproj:1-95]()

---

## Test Infrastructure

### `ContainerFixture` and `[Inject]`

Most test classes inherit from `ContainerFixture` ([Diz.Test/Utils/ServiceContainerFixture.cs:21-91]()). This base class bootstraps the full production IoC container (via `DizCoreServicesDllRegistration.RegisterServicesInDizDlls`) and injects services into private fields annotated with `[Inject]`.

**Fixture lifecycle:**

```mermaid
sequenceDiagram
    participant "Test class constructor" as T
    participant "ContainerFixture" as CF
    participant "DizCoreServicesDllRegistration" as REG
    participant "LightInject Scope" as LI

    T->>CF: "base() call"
    CF->>CF: "ConfigureAndRegisterServiceContainer()"
    CF->>REG: "RegisterServicesInDizDlls(container)"
    REG->>LI: "RegisterAssembly(\"Diz*.dll\")"
    CF->>LI: "BeginScope()"
    CF->>CF: "InjectPrivateFields()"
    LI-->>CF: "resolve [Inject] fields"
    CF-->>T: "fields populated"
```

Sources: [Diz.Test/Utils/ServiceContainerFixture.cs:21-91]()

The `[Inject]` attribute ([Diz.Test/Utils/ServiceContainerFixture.cs:12-17]()) marks which private fields should be populated. Fields of type `ITestOutputHelper` are skipped so xUnit can manage them directly.

Subclasses override `Configure(IServiceRegistry)` to register test-specific fakes before the standard assemblies are scanned:

```
protected override void Configure(IServiceRegistry serviceRegistry)
{
    base.Configure(serviceRegistry);
    serviceRegistry.Register<IReadFromFileBytes>(factory => ...);
}
```

To override a *post-scan* registration (e.g., replace `IProjectXmlSerializer` with a test variant), subclasses override `ConfigureAndRegisterServiceContainer()` and re-register after the base call. See [Diz.Test/bugs/Bug050_JapaneseText.cs:174-197]().

### `FileIoFixture`

A Moq-based mock that intercepts file reads and writes in tests that exercise `ProjectFileManager`. Referenced in `Bug050Fixture` ([Diz.Test/bugs/Bug050_JapaneseText.cs:91-97]()) — the fixture captures serialized bytes in memory and replays them on deserialization without touching the filesystem.

### `TheoryDataGenerator`

A helper in `TestUtil` ([Diz.Test/Utils/TestUtil.cs:39-51]()) that converts an `IEnumerable<Func<T>>` into an xUnit `TheoryData<T>` for parameterized tests.

---

## Test Utilities

### `LogWriterHelper`

[Diz.Test/Utils/LogWriterHelper.cs:1-155]()

Provides two static entry points used throughout assembly-export tests:

| Method | Description |
|---|---|
| `ExportAssembly(Data, Action<LogCreator>)` | Constructs a `LogCreator` with `OutputToString=true` and `SingleFile` structure, invokes an optional post-init hook, and returns `LogCreatorOutput.OutputResult` |
| `AssertAssemblyOutputEquals(string, OutputResult, ITestOutputHelper)` | Parses both expected and actual strings into `ParsedOutput` objects (label, instruction, PC comment, raw bytes comment, IA comment, text comment), asserts element-by-element via `TestUtil.AssertCollectionEqual`, then asserts raw string equality |

The two-pass assertion strategy means failures report *which field* mismatched before falling back to a full string diff for whitespace/newline (`CRLF` vs `LF`) issues.

**`ParsedOutput` fields parsed from each assembly line:**

```mermaid
flowchart LR
    line["raw line"]
    semi["split on ';'"]
    main["main part"]
    comment["comment part"]
    label["ParsedOutput.Label"]
    instr["ParsedOutput.Instr"]
    pipe["split on '|'"]
    pc["ParsedOutput.CommentPc"]
    raw["ParsedOutput.CommentRawBytes"]
    ia_and_text["ia + text part"]
    ia["ParsedOutput.CommentIa"]
    text["ParsedOutput.CommentActualText"]

    line --> semi
    semi --> main
    semi --> comment
    main --> label
    main --> instr
    comment --> pipe
    pipe --> pc
    pipe --> raw
    pipe --> ia_and_text
    ia_and_text --> ia
    ia_and_text --> text
```

Sources: [Diz.Test/Utils/LogWriterHelper.cs:56-154]()

### `TestUtil`

[Diz.Test/Utils/TestUtil.cs:53-86]()

| Member | Description |
|---|---|
| `AssertCollectionEqual<T>` | Iterates both lists in parallel, asserting `BeEquivalentTo` at each index, then checks list lengths. Provides per-element failure messages. |
| `CreateReadFromFileMock(byte[])` | Returns a `Mock<IReadFromFileBytes>` whose `ReadRomFileBytes` always returns the supplied byte array, used to bypass real disk access. |

### `SnesSampleRomDataFactory`

[Diz.Cpu.65816/src/SampleRomData.cs:1-297]()

Registered as `ISampleDataFactory` (and `ISnesSampleProjectFactory` via a separate wrapper). Produces a realistic `Data` object used across many tests. Key characteristics:

- **Map mode**: `LoRom` / `FastRom`
- **ROM bytes**: ~120 hand-crafted bytes covering opcodes, operands, `Data8Bit`, `Data16Bit`, `Pointer16Bit`, `InOutPoint` flags
- **Labels**: Six named labels (`Emulation_RESET`, `FastRESET`, `Test_Indices`, `Pointer_Table`, `First_Routine`, `Test_Data`)
- **Comments**: Four SNES-address-keyed comment strings
- **Cartridge title**: UTF-8 string `"｢ﾎ｣ abcｦｧｨ TEST123"` (mixed ASCII + Shift-JIS half-width katakana) injected via `SetCartridgeTitle`
- **Checksum**: Computed and fixed via `snesApi.FixChecksum()` so the header is consistent
- **Padding**: Padded to 32 KB (0x8000 bytes); `SampleDataGenerationTag` records the original pre-padding size

The static method `GetSampleUtf8CartridgeTitle()` ([Diz.Cpu.65816/src/SampleRomData.cs:18]()) returns the expected title string for assertion in multiple test files.

---

## Embedded Resource Files

The `.csproj` embeds four resource files as `EmbeddedResource` items, loaded in tests via `[EmbeddedResourceData("...")]` attributes.

| Resource file | Used in | Purpose |
|---|---|---|
| `Resources/asartestrun.asm` | `AccessTests.cs` (skipped) | Expected assembly output for the `hirom STA.W` sample |
| `Resources/emptyrom.asm` | `LogCreatorTests.TestEmptyRom` | Expected output when exporting a completely empty `Data` object |
| `Resources/samplerom-a-few-lines.asm` | `LogCreatorTests` (skipped) | Expected multi-line output for a small LoRom sample |
| `Resources/serialize-dictionary-test.xml` | Serialization tests | Fixture XML for `ExtendedXmlSerializer` dictionary round-trip |

Sources: [Diz.Test/Diz.Test.csproj:78-87](), [Diz.Test/Resources/emptyrom.asm:1-7](), [Diz.Test/Resources/asartestrun.asm:1-9]()

---

## Test Categories

**Directory layout:**

```mermaid
graph TD
    root["Diz.Test/"]
    bugs["bugs/"]
    tests["Tests/"]
    utils["Utils/"]
    resources["Resources/"]
    rom["Tests/RomInterfaceTests/"]
    serial["Tests/SerializationTests/"]
    log["Tests/LogCreatorTests/"]
    asar["Tests/AsarTests/ (empty)"]
    ctrl["Tests/Controllers/ (empty)"]

    root --> bugs
    root --> tests
    root --> utils
    root --> resources
    tests --> rom
    tests --> serial
    tests --> log
    tests --> asar
    tests --> ctrl
```

Sources: [Diz.Test/Diz.Test.csproj:88-93]()

### Serialization Round-Trip Tests

**`LoadSaveTest`** ([Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs:14-63]())

Extends `ContainerFixture`. Injects `IProjectXmlSerializer` and `ISnesSampleProjectFactory`.

Steps:
1. Creates a sample `Project` via `sampleProjectCreator.Create()`
2. Serializes it to `byte[]` via `serializer.Save(project)`
3. Deserializes back with `serializer.Load(outputBytes)`
4. Manually re-injects ROM file bytes (which are excluded from the XML by design)
5. Asserts `BeEquivalentTo` on `RomBytes`, `Comments`, `Labels`, and the full `Project`
6. Calls `CartNameTests.TestRomCartTitle` to verify the cartridge title survived the round-trip

**`RomByteTests`** ([Diz.Test/Tests/SerializationTests/RomByteTests.cs:1-86]())

Tests `RomByte` equality semantics: `Equals` (includes the `.Rom` byte value) vs `EqualsButNoRomByte` (ignores the raw byte). Also tests `GetIntermediateAddressOrPointer` and `GetAddressMode` on sample data, including behavior past the `OriginalRomSizeBeforePadding` boundary.

### ROM Interface Tests

**`CpuTests`** ([Diz.Test/Tests/RomInterfaceTests/AccessTests.cs:13-109]())

Constructs a minimal `Data` object inline (HiRom, 3-byte `STA.W` instruction) and tests:
- `GetRomByte` at known offsets
- `GetRomSize`
- `Labels.GetLabel` by SNES address
- `GetIntermediateAddressOrPointer` with different `DataBank` values (`IA1`, `IA2`)

Contains one `[Fact(Skip = "Relies on external tool that isn't yet setup")]` test (`RunTestRom`) that would perform a full round-trip: export to assembly text → `AsarRunner.AssembleToRom` → byte comparison.

**`CartNameTests`** ([Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs:26-147]())

Tests the Shift-JIS ↔ UTF-8 encoding pipeline for SNES cart titles:

| Test | Verifies |
|---|---|
| `TestTitleFilenameConversions` | Raw Shift-JIS bytes → UTF-8 string → back to Shift-JIS round-trips cleanly |
| `TestTitleRead` | `RomUtil.GetCartridgeTitleFromRom` reads the correct title from a fake ROM byte array |
| `TestXmlCycle3` | `ExtendedXmlSerializer` can serialize/deserialize a string containing half-width katakana |
| `CartNameInHeader` | Sample project's `InternalRomGameName` matches `CartridgeTitleName` from the SNES API |
| `TestCartChecksumInHeader` | `RomChecksum` equals `ComputeChecksum()` for the sample project |

Two tests are gated behind `[FactOnlyIfFilePresent]` and require local ROM files at hardcoded paths (`CartNameData.ExampleHiRomFile`, `ExampleLoRomFile`) — these will be automatically skipped if the files are absent.

### Log Creator Tests

**`LogCreatorTests`** ([Diz.Test/Tests/LogCreatorTests/LogCreator.cs:14-119]())

Extends `ContainerFixture`. Injects `IDataFactory`.

| Test | Status | Verifies |
|---|---|---|
| `TestEmptyRom` | Active | Exporting an empty `Data` matches `emptyrom.asm` |
| `TestLabelCount` | Active | Sample `Data` produces exactly 2 labels |
| `TestAFewLines` | Skipped | Multi-line export matches `samplerom-a-few-lines.asm` |
| `TestOneLine` | Skipped | Single-line export matches expected constant string |

The `TestEmptyRom` test constructs a bare `Data` object with a `SnesApi` attached but no ROM bytes, then verifies the header directives (`lorom`, spacing) match the embedded resource exactly.

### Bug Regression Tests

**`Bug050JapaneseText`** ([Diz.Test/bugs/Bug050_JapaneseText.cs:56-287]())

Regression for [GitHub issue #50](https://github.com/Dotsarecool/DiztinGUIsh/issues/50): incorrect `InternalRomGameName` caching when the game uses Shift-JIS characters that contain bytes resembling ANSI control characters.

Uses a parameterized `[Theory]` over a `TheoryData<Bug050Fixture>` with three scenarios:

| Scenario | `forceOlderVersion100` | `overrideGameName` | Expected outcome |
|---|---|---|---|
| 1 | `true` | `null` | Normal load, no exception |
| 2 | `true` | `"BUGGY_NAME"` | Migration detects bad cached name, fixes it |
| 3 | `false` | `"LEGIT_PROB"` | Newer format — mismatched name throws `InvalidOperationException` |

`Bug050Fixture` extends `ContainerFixture` with two customizations:
- Overrides `IProjectXmlSerializer` registration to pin `migrateLoadedXmlToVersion = 101`, ensuring only the v100→v101 migration runs
- Registers a `Mock<IReadFromFileBytes>` that returns the in-memory ROM bytes, bypassing disk I/O

The `Bug50ProjectFileManager` subclass of `ProjectFileManager` exposes `BeforeSerialize` and `AfterDeserialize` events so the fixture can intercept the serialization pipeline to inject a bad game name before writing and capture state before migrations run on load.

---

## Test Architecture Overview

The following diagram maps high-level test concerns to the concrete classes that implement them.

```mermaid
graph LR
    subgraph "Test Infrastructure"
        ContainerFixture["ContainerFixture"]
        InjectAttr["[Inject] attribute"]
        TestUtil["TestUtil"]
        LogWriterHelper["LogWriterHelper"]
        FileIoFixture["FileIoFixture (Moq)"]
        SampleFactory["SnesSampleRomDataFactory"]
    end

    subgraph "Test Classes"
        LoadSaveTest["LoadSaveTest"]
        RomByteTests["RomByteTests"]
        CpuTests["CpuTests"]
        CartNameTests["CartNameTests"]
        LogCreatorTests["LogCreatorTests"]
        Bug050["Bug050JapaneseText"]
    end

    subgraph "Production SUT"
        ProjectXmlSerializer["ProjectXmlSerializer"]
        LogCreator["LogCreator"]
        MigrationRunner["MigrationRunner"]
        ProjectFileManager["ProjectFileManager"]
        SnesApi["SnesApi"]
        RomUtil["RomUtil"]
    end

    ContainerFixture --> LoadSaveTest
    ContainerFixture --> RomByteTests
    ContainerFixture --> CartNameTests
    ContainerFixture --> LogCreatorTests
    ContainerFixture --> Bug050

    InjectAttr --> ContainerFixture
    SampleFactory --> LoadSaveTest
    SampleFactory --> RomByteTests
    SampleFactory --> CartNameTests
    SampleFactory --> Bug050

    LogWriterHelper --> LogCreatorTests
    LogWriterHelper --> CpuTests
    TestUtil --> LogWriterHelper

    FileIoFixture --> Bug050

    LoadSaveTest --> ProjectXmlSerializer
    Bug050 --> MigrationRunner
    Bug050 --> ProjectFileManager
    LogCreatorTests --> LogCreator
    CartNameTests --> SnesApi
    CartNameTests --> RomUtil
    CpuTests --> SnesApi
```

Sources: [Diz.Test/Utils/ServiceContainerFixture.cs:1-92](), [Diz.Test/Utils/TestUtil.cs:1-86](), [Diz.Test/Utils/LogWriterHelper.cs:1-155](), [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs:1-63](), [Diz.Test/bugs/Bug050_JapaneseText.cs:1-287](), [Diz.Test/Tests/LogCreatorTests/LogCreator.cs:1-119](), [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs:1-109](), [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs:1-147]()

---

## Skipped and Conditional Tests

| Test | Class | Reason skipped |
|---|---|---|
| `RunTestRom` | `CpuTests` | Requires `AsarRunner` external assembler binary not yet integrated into CI |
| `TestAFewLines` | `LogCreatorTests` | Embedded `.asm` reference file needs regeneration |
| `TestOneLine` | `LogCreatorTests` | Same as above |
| `TestFamicheckTool` | `CartNameTests` | Requires `SuperFamiCheckTool.Exe` and local ROM file |
| `TestInternalChecksumVsExternal` | `TestChecksums` | Requires `SuperFamiCheckTool.Exe` and local ROM file |

The `[FactOnlyIfFilePresent]` custom attribute skips tests gracefully when required external files are missing, allowing the CI pipeline to pass without those tools present.

Sources: [Diz.Test/Tests/RomInterfaceTests/AccessTests.cs:94-108](), [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs:137-146](), [Diz.Test/Tests/LogCreatorTests/LogCreator.cs:32-43]()