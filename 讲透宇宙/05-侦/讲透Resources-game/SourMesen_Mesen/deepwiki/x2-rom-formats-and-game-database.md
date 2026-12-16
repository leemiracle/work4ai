<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · extra page ROM Formats and Game Database · fetched 2026-11-16 -->

# ROM Formats and Game Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CNROM.h](Core/CNROM.h)
- [Core/GameDatabase.cpp](Core/GameDatabase.cpp)
- [Core/GameDatabase.h](Core/GameDatabase.h)
- [Core/NsfLoader.h](Core/NsfLoader.h)
- [Core/RomData.h](Core/RomData.h)
- [Core/RomLoader.cpp](Core/RomLoader.cpp)
- [Core/RomLoader.h](Core/RomLoader.h)
- [Core/StudyBox.h](Core/StudyBox.h)
- [Core/VirtualFile.cpp](Core/VirtualFile.cpp)
- [Core/VirtualFile.h](Core/VirtualFile.h)
- [Core/iNesLoader.cpp](Core/iNesLoader.cpp)
- [GUI.NET/Debugger/frmEditHeader.Designer.cs](GUI.NET/Debugger/frmEditHeader.Designer.cs)
- [GUI.NET/Debugger/frmEditHeader.cs](GUI.NET/Debugger/frmEditHeader.cs)
- [GUI.NET/Dependencies/MesenDB.txt](GUI.NET/Dependencies/MesenDB.txt)
- [Libretro/MesenDB.inc](Libretro/MesenDB.inc)
- [Utilities/WavReader.cpp](Utilities/WavReader.cpp)
- [Utilities/WavReader.h](Utilities/WavReader.h)
- [Utilities/ZipReader.cpp](Utilities/ZipReader.cpp)
- [Utilities/ZipReader.h](Utilities/ZipReader.h)

</details>



## Purpose and Scope
This page details the implementation of ROM loading, parsing routines for various NES and Famicom file formats (iNES, NES 2.0, UNIF, NSF/NSFE, FDS, and StudyBox), archive extraction via `VirtualFile`, and game database (`MesenDB`) CRC matching. It covers how raw file buffers are transformed into structured `RomData` objects consumed by the emulation core.

---

## VirtualFile and Archive Handling
The `VirtualFile` class abstracts file access, enabling the core to read ROM images transparently whether they reside loose on disk or compressed inside ZIP, 7z, or other archive formats [Core/VirtualFile.cpp:13-100](). 

### Supported Extensions and Stream Management
`VirtualFile` maintains a static initializer list of recognized ROM extensions:
* `.nes`, `.fds`, `.nsf`, `.nsfe`, `.unf`, `.unif`, `.studybox` [Core/VirtualFile.cpp:13-13]()

When an archive path is provided, `VirtualFile` uses `ArchiveReader` to inspect the archive directory and extract the target entry into a local `std::vector<uint8_t>` buffer [Core/VirtualFile.cpp:78-100](). It also supports patch application (IPS, UPS, and BPS formats) directly on the loaded buffer via `VirtualFile::ApplyPatch` [Core/VirtualFile.cpp:171-196]().

```mermaid
graph TD
  VF["VirtualFile::VirtualFile"] --> CheckArchive{"Is Archive?"}
  CheckArchive -->|Yes| AR["ArchiveReader::GetReader"]
  AR --> Ext["ArchiveReader::ExtractFile"]
  Ext --> Buf["vector uint8_t _data"]
  CheckArchive -->|No| FS["std::ifstream"]
  FS --> Buf
  Buf --> Patch["VirtualFile::ApplyPatch"]
  Patch --> Out["Ready Buffer"]
```
Sources: `Core/VirtualFile.cpp:13-196`, `Core/VirtualFile.h`

---

## ROM Loading and Format Dispatchers
`RomLoader::LoadFile` serves as the master entry point for loading game images into the emulator [Core/RomLoader.cpp:17-96](). It reads the raw file data from a `VirtualFile`, computes the file-level CRC32 hash, and inspects the leading magic bytes to dispatch to the appropriate loader [Core/RomLoader.cpp:32-60]().

### Magic Byte Dispatches
* **`NES\x1a`**: Dispatched to `iNesLoader` [Core/RomLoader.cpp:42-44]()
* **`FDS\x1a` or `\x1*NINTENDO-HVC*`**: Dispatched to `FdsLoader` [Core/RomLoader.cpp:45-47]()
* **`NESM\x1a`**: Dispatched to `NsfLoader` [Core/RomLoader.cpp:48-50]()
* **`NSFE`**: Dispatched to `NsfeLauncher` (`NsfeLoader`) [Core/RomLoader.cpp:51-53]()
* **`UNIF`**: Dispatched to `UnifLoader` [Core/RomLoader.cpp:54-56]()
* **`STBX`**: Dispatched to `StudyBoxLoader` [Core/RomLoader.cpp:57-60]()
* **Headerless ROMs**: If no magic header matches, `RomLoader` queries `GameDatabase::GetiNesHeader` using the file CRC32. If found, it synthesizes an `NESHeader` and invokes `iNesLoader` with the preloaded header [Core/RomLoader.cpp:62-67]().

```mermaid
graph TD
  SF["RomLoader::LoadFile"] --> RD["Read Raw Data & CRC32"]
  RD --> MB{Inspect Magic Bytes}
  MB -->|"NES\x1a"| IN["iNesLoader::LoadRom"]
  MB -->|"FDS\x1a"| FD["FdsLoader::LoadRom"]
  MB -->|"NESM\x1a"| NS["NsfLoader::LoadRom"]
  MB -->|"NSFE"| NSF["NsfeLoader::LoadRom"]
  MB -->|"UNIF"| UN["UnifLoader::LoadRom"]
  MB -->|"STBX"| SB["StudyBoxLoader::LoadRom"]
  MB -->|Unknown| DB["GameDatabase::GetiNesHeader"]
  DB -->|Found| INH["iNesLoader with Preloaded Header"]
  DB -->|NotFound| ERR["RomData.Error = true"]
```
Sources: `Core/RomLoader.cpp:17-97`, `Core/RomLoader.h`

---

## iNES and NES 2.0 Parsers
`iNesLoader::LoadRom` parses the 16-byte `NESHeader` (or accepts a preloaded one) and extracts PRG ROM, CHR ROM, and trainer data into the `RomData` structure [Core/iNesLoader.cpp:9-132]().

### Header Parsing and Hash Calculation
1. **Header Extraction**: Populates `RomInfo` fields including mapper ID, submapper ID, mirroring, battery presence, system type, VS system attributes, and input type [Core/iNesLoader.cpp:27-37]().
2. **Trainer Handling**: If the header specifies a trainer (`HasTrainer`), a 512-byte block is extracted into `RomData::TrainerData` [Core/iNesLoader.cpp:44-55]().
3. **PRG/CHR Hash Calculation**: Computes the CRC32 (`Hash.PrgChrCrc32`) and MD5 (`Hash.PrgChrMd5`) of the PRG/CHR payload [Core/iNesLoader.cpp:59-62]().
4. **Database Verification**: Checks if the PRG+CHR CRC32 exists in `GameDatabase`. If found, database-defined ROM sizes override or verify header specifications [Core/iNesLoader.cpp:66-70]().
5. **Database Application**: Invokes `GameDatabase::SetGameInfo` to inject verified hardware configs (RAM sizes, mirroring, bus conflicts) into `RomData` [Core/iNesLoader.cpp:130-130]().

Sources: `Core/iNesLoader.cpp:1-132`, `Core/RomData.h`

---

## Specialized Formats: StudyBox and WAV Audio
The Famicom StudyBox (`STBX`) format combines a ROM image with a cassette tape audio track (`.wav`) used for educational data synchronization.

### Implementation Details
* **`StudyBoxData` Struct**: Holds tape metadata, audio stream buffers (`StudyBoxData::AudioFile`), and seek page offsets (`StudyBoxData::Pages`) [Core/RomData.h:102-107]().
* **`WavReader` Integration**: `StudyBox::InitMapper` instantiates a `WavReader` using the embedded audio buffer [Core/StudyBox.h:67-77](), parsing RIFF/WAVE chunks to stream mono 16-bit PCM samples [Utilities/WavReader.cpp:4-52]().
* **Cassette Emulation Loop**: `StudyBox::ProcessCpuClock` tracks tape motor status, seek delays, lead-in tracks, and byte-read intervals, signaling external IRQs to the 6502 CPU when data bytes are ready at register `$4200` [Core/StudyBox.h:104-166]().

Sources: `Core/StudyBox.h:1-339`, `Core/RomData.h:95-107`, `Utilities/WavReader.cpp:1-150`

---

## MesenDB Game Database and CRC Matching
`GameDatabase` manages an in-memory hash map (`_gameDatabase`) linking ROM CRCs to authoritative hardware configurations (`GameInfo`) [Core/GameDatabase.cpp:12-12]().

### Database Format and Parsing
The database is loaded from `MesenDB.txt` (or compiled as an embedded byte array `MesenDatabase` in `Libretro/MesenDB.inc`) [GUI.NET/Dependencies/MesenDB.txt:1-132](), [Libretro/MesenDB.inc:1-3](). Each CSV row contains:
`CRC, System, Board, PCB, Chip, Mapper, PrgRomSize, ChrRomSize, ChrRamSize, WorkRamSize, SaveRamSize, Battery, Mirroring, ControllerType, BusConflicts, SubMapper, VsSystemType, PpuModel` [GUI.NET/Dependencies/MesenDB.txt:12-12]()

### Key Functions
* `GameDatabase::LoadGameDb(std::istream &db)`: Parses CSV lines, stripping carriage returns and comments (`#`), populating `GameInfo` records [Core/GameDatabase.cpp:61-76]().
* `GameDatabase::GetiNesHeader(...)`: Dynamically constructs an `NESHeader` struct from database fields for headerless ROMs [Core/GameDatabase.cpp:146-212]().
* `GameDatabase::SetGameInfo(...)`: Updates `RomData` with precise mapper mapping, RAM constraints, and mirroring rules [Core/GameDatabase.cpp:214-230]().

```mermaid
graph TD
  FL["iNesLoader::LoadRom"] --> CRC["CRC32::GetCRC"]
  CRC --> DBInit["GameDatabase::InitDatabase"]
  DBInit --> MapLookup["GameDatabase::_gameDatabase.find(romCrc)"]
  MapLookup -->|Found| GI["GameInfo struct"]
  GI --> SetInfo["GameDatabase::SetGameInfo"]
  SetInfo --> RD["RomData.Info.DatabaseInfo"]
```
Sources: `Core/GameDatabase.cpp:1-345`, `Core/GameDatabase.h:1-31`

---

