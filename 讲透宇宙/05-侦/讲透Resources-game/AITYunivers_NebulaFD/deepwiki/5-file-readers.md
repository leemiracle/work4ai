<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 5 File Readers · fetched 2026-11-16 -->

# File Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.CLI/Program.cs](Nebula.CLI/Program.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/APKFileReader.cs](Nebula.Core/FileReaders/APKFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/EXEFileReader.cs](Nebula.Core/FileReaders/EXEFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)

</details>



The **File Reader** system in NebulaFD provides a polymorphic interface for loading Clickteam Fusion applications from various container formats across multiple platforms. Each reader implementation is responsible for locating the core game data (typically a `.ccn` or `.ccj` payload), extracting platform-specific assets like icons and fonts, and populating a `PackageData` object.

### The IFileReader Interface

All file readers implement the `IFileReader` interface [Nebula.Core/FileReaders/IFileReader.cs:7-17](). This interface ensures that the CLI and other tools can interact with any supported format through a standardized set of methods and properties.

| Member | Description |
| :--- | :--- |
| `Name` | The display name of the reader (e.g., "APK", "Normal EXE"). |
| `Icons` | A dictionary mapping sizes (16, 32, 64, etc.) to `Bitmap` objects extracted from the source. |
| `LoadGame()` | The primary entry point that takes a `ByteReader` and populates the internal `PackageData`. |
| `getPackageData()` | Returns the populated `PackageData` (e.g., `CCNPackageData` or `MFAPackageData`). |

### Reader Selection and Auto-Detection

The Nebula CLI allows users to either manually select a reader or use the `AutoDetectReader()` logic [Nebula.CLI/Program.cs:104-145](). Detection is primarily driven by file extensions, but some readers perform deeper inspection, such as checking for the `wwww` signature to identify unpacked applications [Nebula.Core/FileReaders/CCNFileReader.cs:28-32]().

#### Reader Inheritance and Flow
The following diagram illustrates how the `Program` class interacts with the `IFileReader` implementations to transition from a raw file to a structured `PackageData` entity.

**Reader Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Detect["Format Detection"]
        Load["Game Loading"]
    end

    subgraph "Code Entity Space"
        CLI["Nebula.CLI.Program"]
        IFR["IFileReader Interface"]
        CCN["CCNFileReader"]
        EXE["EXEFileReader"]
        APK["APKFileReader"]
        PKD["PackageData"]
    end

    User --> CLI
    CLI -- "SelectReader()" --> Detect
    Detect -- "instantiates" --> IFR
    IFR <|-- CCN
    IFR <|-- EXE
    IFR <|-- APK
    CLI -- "LoadGame()" --> IFR
    IFR -- "populates" --> PKD
```
Sources: [Nebula.CLI/Program.cs:59-102](), [Nebula.Core/FileReaders/IFileReader.cs:7-17](), [Nebula.Core/FileReaders/CCNFileReader.cs:19-26]()

---

### Desktop File Readers

Desktop readers handle formats targeting Windows and generic runtime environments. These readers often involve complex parsing of executable structures to find embedded data.

*   **CCNFileReader**: The standard reader for standalone `.ccn` or `.ccj` files [Nebula.Core/FileReaders/CCNFileReader.cs:8-46](). It also detects "Unpacked" EXEs where the data is stored in an external `.dat` file.
*   **EXEFileReader**: Parses Windows Portable Executable (PE) files. It calculates the entry point to find the embedded CCN payload [Nebula.Core/FileReaders/EXEFileReader.cs:131-164]() and extracts application icons using the `TsudaKageyu` library [Nebula.Core/FileReaders/EXEFileReader.cs:85-115]().
*   **MFAFileReader**: Specifically for source `.mfa` files, populating `MFAPackageData` instead of the standard runtime data [Nebula.Core/FileReaders/MFAFileReader.cs:9-37]().
*   **KNPFileReader**: Supports Klik & Play games by looking for `.gam` and `.img` file pairs [Nebula.Core/FileReaders/KNPFileReader.cs:9-40]().

For details, see [Desktop File Readers](#5.1).

---

### Mobile File Readers

Mobile readers are designed to traverse compressed archive formats (APK for Android, IPA for iOS) to extract the runtime data and handle platform-specific asset mapping.

*   **APKFileReader**: Opens Android packages as `ZipArchive` objects [Nebula.Core/FileReaders/APKFileReader.cs:30](). It searches for `.ccn` files in `assets/` or `raw/` directories and maps external `.mp3` or `.ogg` files to the `SoundBank.ExternalFiles` dictionary [Nebula.Core/FileReaders/APKFileReader.cs:42-49]().
*   **IPAFileReader**: Handles iOS applications, extracting `.cci` payloads [Nebula.Core/FileReaders/IPAFileReader.cs:29-36](). It includes specialized logic to handle iOS icon color matrix transformations [Nebula.Core/FileReaders/IPAFileReader.cs:51-71]().

**Mobile Asset Resolution**
```mermaid
graph LR
    subgraph "APK/IPA Archive"
        CCN_File[".ccn / .cci"]
        Assets["/assets/sounds/"]
        Fonts["/fonts/*.ttf"]
    end

    subgraph "NebulaCore State"
        APK_Reader["APKFileReader"]
        SB["SoundBank.ExternalFiles"]
        FB["TrueTypeFontBank"]
    end

    APK_Reader -- "Extracts" --> CCN_File
    Assets -- "Populates" --> SB
    Fonts -- "Populates" --> FB
```
Sources: [Nebula.Core/FileReaders/APKFileReader.cs:31-54](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:25-30]()

For details, see [Mobile File Readers](#5.2).

---

### Other Specialized Readers

*   **OpenFileReader**: Designed for HTML5 and XNA exports. It handles ZIP-based structures where resources (images, sounds) are stored as individual files in a `resources/` folder rather than embedded chunks [Nebula.Core/FileReaders/OpenFileReader.cs:9-84]().
*   **ANM / AGMI Readers**: Handle specialized animation and temporary data formats, populating `ANMPackageData` and `AGMIPackageData` respectively [Nebula.Core/FileReaders/ANMFileReader.cs:8-37](), [Nebula.Core/FileReaders/AGMIFileReader.cs:8-37]().

Sources: [Nebula.Core/FileReaders/IFileReader.cs:1-17](), [Nebula.Core/FileReaders/EXEFileReader.cs:12-178](), [Nebula.Core/FileReaders/APKFileReader.cs:12-114](), [Nebula.Core/FileReaders/OpenFileReader.cs:9-84](), [Nebula.CLI/Program.cs:104-145]()

---

