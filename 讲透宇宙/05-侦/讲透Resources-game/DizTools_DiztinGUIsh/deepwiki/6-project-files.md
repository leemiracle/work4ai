<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 6 Project Files · fetched 2026-11-16 -->

# Project Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Core.Interfaces/Enums.cs](Diz.Core.Interfaces/Enums.cs)
- [Diz.Core/app.config](Diz.Core/app.config)
- [Diz.Core/model/Annotation.cs](Diz.Core/model/Annotation.cs)
- [Diz.Core/model/Project.cs](Diz.Core/model/Project.cs)
- [Diz.Core/serialization/ProjectFileManager.cs](Diz.Core/serialization/ProjectFileManager.cs)
- [Diz.Core/serialization/ProjectSerializer.cs](Diz.Core/serialization/ProjectSerializer.cs)
- [Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs](Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs)
- [Diz.Core/serialization/xml_serializer/MigrationRunner.cs](Diz.Core/serialization/xml_serializer/MigrationRunner.cs)
- [Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs](Diz.Core/serialization/xml_serializer/PostSerializeMigrations.cs)
- [Diz.Core/serialization/xml_serializer/XmlSerializerFactory.cs](Diz.Core/serialization/xml_serializer/XmlSerializerFactory.cs)
- [Diz.Core/services/CoreServices.cs](Diz.Core/services/CoreServices.cs)
- [Diz.Core/util/ByteUtil.cs](Diz.Core/util/ByteUtil.cs)
- [Diz.Core/util/ChecksumUtil.cs](Diz.Core/util/ChecksumUtil.cs)
- [Diz.Core/util/Util.cs](Diz.Core/util/Util.cs)
- [Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs](Diz.Test/Tests/RomInterfaceTests/CartTitleTests.cs)
- [Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs](Diz.Test/Tests/SerializationTests/ProjectLoadSaveTest.cs)
- [Diz.Test/Utils/ServiceContainerFixture.cs](Diz.Test/Utils/ServiceContainerFixture.cs)
- [Diz.Test/app.config](Diz.Test/app.config)
- [Diz.Test/bugs/Bug050_JapaneseText.cs](Diz.Test/bugs/Bug050_JapaneseText.cs)

</details>



This page covers the design of DiztinGUIsh's project file system: the file formats used, the interfaces and classes that manage opening and saving, and the process of re-linking an external ROM file at load time. For details on the internal XML serialization format and byte encoding, see [XML Serialization and RomBytes Encoding](#6.1). For the migration system that upgrades older project files, see [Project File Migration System](#6.2).

---

## Overview

A DiztinGUIsh project file stores all disassembly metadata (labels, comments, per-byte flags, CPU state) but **never** the ROM bytes themselves. This is a deliberate copyright protection decision: the ROM must be supplied separately by the user. On load, the manager locates the ROM on disk, verifies it matches stored checksums and cartridge title, then marries the ROM bytes to the loaded metadata.

---

## File Formats

Three file extensions are recognized:

| Extension | Format | Compression |
|-----------|--------|-------------|
| `.diz` | XML | gzip-compressed |
| `.dizraw` | XML | None (plain text) |
| `.dizdir` | XML (multi-file) | None |

The `.diz` extension is the default for saves. `.dizraw` is useful for version control diffs since the XML is human-readable. `.dizdir` routes I/O through a multi-file provider instead of a single file.

Compression detection is handled in `ProjectFileManager` by checking the file extension against a fixed list of uncompressed extensions [Diz.Core/serialization/ProjectFileManager.cs:226-232](). If the extension is not in that list, the raw bytes are passed through `Util.TryUnzip` (GZip) after reading [Diz.Core/serialization/ProjectFileManager.cs:178-187](), and through `Util.TryZip` before writing [Diz.Core/serialization/ProjectFileManager.cs:277-285]().

A legacy **binary serializer** (versions 1–2) also exists in `BinarySerializer`. Loading support for it is compiled in only when the `ENABLE_LEGACY_BINARY_SERIALIZER` preprocessor symbol is defined; saving is disabled unconditionally [Diz.Core/serialization/binary_serializer_old/BinarySerializer.cs:1-5](). Any attempt to open a binary-format file without that flag throws `InvalidDataException` [Diz.Core/serialization/ProjectFileManager.cs:211-224]().

**Binary format detection** uses a watermark string `"DiztinGUIsh"` stored at offset 1 of the file header [Diz.Core/serialization/ProjectFileManager.cs:199-209]().

---

## Key Interfaces

**File format decision (format detection):**

```mermaid
flowchart TD
    A["Open(filename)"] --> B["ReadAllBytes(filename)"]
    B --> C{"IsLikelyCompressed?"}
    C -- "yes (.diz)" --> D["TryUnzip(bytes)"]
    C -- "no (.dizraw / .dizdir)" --> E["bytes unchanged"]
    D --> F{"IsBinaryFileFormat?"}
    E --> F
    F -- "yes (watermark match)" --> G["BinarySerializer (legacy)"]
    F -- "no" --> H["IProjectXmlSerializer"]
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:170-224]()*

---

### Interface Summary

**Key interfaces and their roles:**

| Interface | Defined in | Purpose |
|-----------|-----------|---------|
| `IProjectFileManager` | `ProjectFileManager.cs` | Top-level Open/Save entry point |
| `IProjectSerializer` | `ProjectFileManager.cs` | Format-agnostic Load/Save of raw bytes |
| `IProjectXmlSerializer` | `ProjectFileManager.cs` | XML-specific serializer; adds `BeforeSerialize` / `AfterDeserialize` events |
| `IAddRomDataCommand` | `ProjectFileManager.cs` | Links ROM bytes to deserialized project metadata |
| `IFileByteProvider` | `ProjectFileManager.cs` | Abstracts raw file I/O (composes `IFileByteReader` + `IFileByteWriter`) |
| `IProjectFileUserPrefs` | `ProjectFileManager.cs` | Load/save the `.dizprefs` user preferences file |
| `IMigrationRunner` | `PostSerializeMigrations.cs` | Runs version upgrade migrations after deserialization |

**Interface hierarchy:**

```mermaid
classDiagram
    class IProjectFileManager {
        +RomPromptFn: Func~string,string~
        +Open(filename) ProjectOpenResult
        +Save(project, filename) string
    }
    class IProjectSerializer {
        +Load(rawBytes) ProjectOpenResult
        +Save(project) byte[]
        +MigrationRunner IMigrationRunner
    }
    class IProjectXmlSerializer {
        +BeforeSerialize event
        +AfterDeserialize event
    }
    class IAddRomDataCommand {
        +ShouldProjectCartTitleMatchRomBytes bool
        +Root ProjectXmlSerializer.Root
        +GetNextRomFileToTry Func~string,string~
        +MigrationRunner IMigrationRunner
        +TryReadAttachedProjectRom()
    }
    class IFileByteProvider {
    }
    class IFileByteReader {
        +ReadAllBytes(filename) byte[]
    }
    class IFileByteWriter {
        +WriteBytes(filename, data)
    }
    class IProjectFileUserPrefs {
        +LoadUserPreferences(filename, project)
        +SaveUserPreferences(filename, settings)
    }

    IProjectXmlSerializer --|> IProjectSerializer
    IFileByteProvider --|> IFileByteReader
    IFileByteProvider --|> IFileByteWriter
    IProjectFileManager ..> IProjectSerializer : uses
    IProjectFileManager ..> IAddRomDataCommand : uses
    IProjectFileManager ..> IFileByteProvider : uses
    IProjectFileManager ..> IProjectFileUserPrefs : uses
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:16-56]()*

---

## ProjectFileManager

`ProjectFileManager` is the concrete implementation of `IProjectFileManager` [Diz.Core/serialization/ProjectFileManager.cs:115-295](). It is constructed with four injected dependencies:

```
Func<IProjectXmlSerializer>    projectXmlSerializerCreate
Func<IAddRomDataCommand>       addRomDataCommandCreate
Func<string, IFileByteProvider> fileByteProviderFactory
IProjectFileUserPrefs?          userPrefsLoader
```

The `Func<>` wrappers allow lazy instantiation of the serializer and ROM command on each operation. `fileByteProviderFactory` receives either `"Single"` or `"Multiple"` as a key to select between `FileByteProviderSingleFile` and `FileByteProviderMultipleFiles` [Diz.Core/services/CoreServices.cs:52-60]().

`RomPromptFn` is a `Func<string, string>` property that the manager calls if it cannot automatically locate the ROM file at load time. The UI layer sets this to a file-picker dialog. If `null`, the auto-locate step is skipped.

---

### Open Lifecycle

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant PFM as "ProjectFileManager"
    participant IO as "IFileByteProvider"
    participant SER as "IProjectXmlSerializer"
    participant ROM as "IAddRomDataCommand"
    participant PREFS as "IProjectFileUserPrefs"

    C->>PFM: "Open(filename)"
    PFM->>IO: "ReadAllBytes(filename)"
    IO-->>PFM: "raw bytes"
    PFM->>PFM: "TryUnzip (if .diz)"
    PFM->>PFM: "GetSerializerForFormat"
    PFM->>SER: "Load(bytes)"
    SER-->>PFM: "ProjectOpenResult (no ROM bytes)"
    PFM->>PFM: "VerifyIntegrityDeserialized"
    PFM->>PREFS: "LoadUserPreferences(filename, project)"
    Note over PREFS: "AttachedRomFilename stored in .dizprefs"
    PFM->>ROM: "TryReadAttachedProjectRom()"
    Note over ROM: "Locate ROM, verify checksum + cart title, copy bytes in"
    PFM-->>C: "ProjectOpenResult"
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:124-161]()*

Integrity verification after deserialization asserts that `Labels`, `Comments`, and `RomBytes` (with `Count > 0`) are all present on the loaded `Data` object [Diz.Core/serialization/ProjectFileManager.cs:163-168]().

---

### Save Lifecycle

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant PFM as "ProjectFileManager"
    participant SER as "IProjectXmlSerializer"
    participant IO as "IFileByteProvider"
    participant PREFS as "IProjectFileUserPrefs"

    C->>PFM: "Save(project, filename)"
    PFM->>SER: "Save(project) → byte[]"
    SER-->>PFM: "XML bytes"
    PFM->>PFM: "TryZip (if .diz)"
    PFM->>IO: "WriteBytes(filename, data)"
    PFM->>PFM: "Update ProjectFileName, clear UnsavedChanges"
    PFM->>PREFS: "SaveUserPreferences(filename, ProjectUserSettings)"
```

*Sources: [Diz.Core/serialization/ProjectFileManager.cs:234-285]()*

The session's `UnsavedChanges` flag is only cleared **after** the file has been successfully written to disk [Diz.Core/serialization/ProjectFileManager.cs:268]().

---

## ROM Linking and Verification

Because the ROM bytes are not saved in the project file, every project open operation must locate and validate the original ROM. The `Project` class stores two verification fields that are serialized to XML:

| Field | Type | Purpose |
|-------|------|---------|
| `InternalRomGameName` | `string` | Cart title read from ROM header (Shift-JIS encoded, 21 bytes) |
| `InternalCheckSum` | `uint` | 4-byte checksum+complement stored in ROM header |

These are defined on `Project` [Diz.Core/model/Project.cs:106-116]() and described in comments there:

> "The rom 'Game name' and 'Checksum' are copies of certain bytes from the ROM which get stored with the project file. If we load a ROM, and then its checksum and name don't match what we have stored in the XML, then we have an issue."

The `IAddRomDataCommand` encapsulates the logic of finding the ROM file, performing these checks, and copying the bytes in. Its `GetNextRomFileToTry` delegate is set by `ProjectFileManager` from `RomPromptFn` [Diz.Core/serialization/ProjectFileManager.cs:157](). If the automatically located ROM does not pass verification and no prompt function is provided, the load fails.

The `AttachedRomFilename` is **not** stored in the main project XML. It lives in `ProjectUserSettings.AttachedRomFilename` [Diz.Core/model/Project.cs:55-58](), which is persisted to the separate `.dizprefs` file. This prevents file system paths from leaking into shared repositories.

---

## User Preferences File

The `.dizprefs` file is a separate, user-local XML file. It is stored alongside the project file, named `<projectbasename>.dizprefs` [Diz.Core/serialization/ProjectFileManager.cs:96-100]().

It serializes `ProjectUserSettings`, which contains:

| Property | Purpose |
|----------|---------|
| `CurrentViewOffset` | Last scroll position in the disassembly UI |
| `AttachedRomFilename` | Path to the external ROM on this user's machine |

`ProjectUserSettings` is tagged `[XmlIgnore]` on `Project` [Diz.Core/model/Project.cs:137-143]() so it is never written to the main project XML. The `ProjectFileUserPrefs` class handles both reading and writing using ExtendedXmlSerializer with implicit typing [Diz.Core/serialization/ProjectFileManager.cs:58-106]().

A `StubProjectFileUserPrefs` no-op implementation is provided for unit tests [Diz.Core/serialization/ProjectFileManager.cs:109-112]().

If loading preferences fails for any reason, the error is silently swallowed with a console warning and defaults are used — preferences are considered non-critical [Diz.Core/serialization/ProjectFileManager.cs:61-74]().

---

## Project and Session State

The `Project` class holds a transient `IProjectSession` (never serialized) that tracks the current open file name, working directory, and the `UnsavedChanges` flag [Diz.Core/model/Project.cs:159-181](). `ProjectSession` computes `AttachedRomFileFullPath` dynamically from `ProjectDirectory` + `AttachedRomFilename` [Diz.Core/model/Project.cs:305-307]().

```mermaid
classDiagram
    class Project {
        +InternalRomGameName string
        +InternalCheckSum uint
        +AttachedRomFilename string
        +Data Data
        +ProjectSettings ProjectSettings
        +ProjectUserSettings ProjectUserSettings
        +Session IProjectSession
        +LogWriterSettings LogWriterSettings
    }
    class ProjectSettings {
        +RomBytesOutputFormatSettings RomBytesOutputFormatSettings
        +BsnesUsageMapImportOnlyChangedUnmarked bool
    }
    class ProjectUserSettings {
        +CurrentViewOffset int
        +AttachedRomFilename string
    }
    class ProjectSession {
        +ProjectFileName string
        +UnsavedChanges bool
        +ProjectDirectory string
        +AttachedRomFileFullPath string
    }

    Project "1" *-- "1" ProjectSettings : "serialized with project"
    Project "1" *-- "1" ProjectUserSettings : "serialized to .dizprefs"
    Project "1" o-- "1" ProjectSession : "transient, XmlIgnore"
```

*Sources: [Diz.Core/model/Project.cs:60-264]()*

---

## Dependency Injection Wiring

`ProjectFileManager` is registered in the DI container by `DizCoreServicesCompositionRoot` [Diz.Core/services/CoreServices.cs:23-73](). The relevant registrations are:

| Service | Implementation |
|---------|---------------|
| `IProjectFileManager` | `ProjectFileManager` |
| `IProjectXmlSerializer` | `ProjectXmlSerializer` (with `IXmlSerializerFactory` + `IMigrationRunner`) |
| `IProjectFileUserPrefs` | `ProjectFileUserPrefs` |
| `IFileByteProvider` | `FileByteProviderSingleFile` (default) |
| `Func<string, IFileByteProvider>` | Factory: `"Single"` → `FileByteProviderSingleFile`, `"Multiple"` → `FileByteProviderMultipleFiles` |
| `IMigrationRunner` | `MigrationRunner` |

The `IAddRomDataCommand` is registered separately and injected via `Func<IAddRomDataCommand>` for lazy instantiation per open operation.

---

## Related Pages

- [XML Serialization and RomBytes Encoding](#6.1) — how `RomBytes` are encoded inside the XML, compression of repeated byte sequences, and format versioning.
- [Project File Migration System](#6.2) — how older `.diz` files are upgraded through the `IMigration` / `MigrationRunner` pipeline.
- [Core Data Model](#3) — the `Data`, `RomBytes`, and per-byte metadata that the project file ultimately stores.
- [Application Controllers](#7) — how `ProjectFileManager` is invoked from the controller layer in response to user actions.

---

