<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 8 Supported File Formats · fetched 2026-11-16 -->

# Supported File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



This document provides a comprehensive overview of the file formats supported by Universal Extractor 2. It details the categories of supported formats, how file types are detected, and the extraction mechanisms used for each format type.

Universal Extractor 2 supports over 500 different file formats, ranging from common archives to specialized game formats and proprietary installers. This broad support is enabled through a combination of built-in extraction capabilities, external helper applications, and a plugin system.

For information about the underlying extraction process, see [Extraction Process](#2.2).

## File Format Categories

Universal Extractor 2 organizes supported file formats into several major categories:

| Category | Description | Examples |
|----------|-------------|----------|
| Compressed Archives | General-purpose file compression formats | 7z, ZIP, RAR, TAR |
| Installers | Software installation packages | Inno Setup, NSIS, MSI |
| Disk Images | Virtual disk and optical media images | ISO, BIN, NRG, DMG |
| Multimedia | Audio, video, and image formats | MP3, MP4, GIF |
| Game Archives | Game-specific resource packages | Unity, Unreal Engine, RPG Maker |
| Text-based Files | Document and data formats | PDF, CHM, Databases |
| Other | Miscellaneous formats | Thumbnail caches, executable packers |

Sources: [docs/FORMATS.md:1-167](), [README.md:1-13]()

## File Format Detection System

Universal Extractor employs multiple methods to identify file types before extraction:

```mermaid
flowchart TD
    F["Input File"] --> E["File Extension Analysis"]
    F --> T["TrID Detection"]
    F --> P["Exeinfo PE/PEiD Analysis"]
    F --> C["Content Pattern Matching"]
    
    E --> D["Format Determination"]
    T --> D
    P --> D
    C --> D
    
    D --> EX["Select Extraction Method"]
```

Sources: [docs/helper_binaries_info.txt:95-96]()

### Detection Methods

1. **File Extension Analysis**: Identifies files based on their extension (.zip, .rar, etc.)
2. **TrID Detection**: Uses TrID signatures to identify file types regardless of extension
3. **Exeinfo PE/PEiD**: Specialized analysis for executable files to detect installers and self-extracting archives
4. **Content Pattern Matching**: Examines file contents to identify formats when other methods fail

Sources: [docs/helper_binaries_info.txt:36-39](), [docs/helper_binaries_info.txt:67-68](), [docs/helper_binaries_info.txt:95-96]()

## Extraction Mechanisms

Universal Extractor uses three primary mechanisms to extract files:

```mermaid
flowchart TD
    F["File Format"] --> I["Internal Extractors"]
    F --> H["Helper Binaries"]
    F --> P["Plugin System"]
    
    H --> H1["7-Zip"]
    H --> H2["UnRAR"]
    H --> H3["FFmpeg"]
    H --> H4["GARbro"]
    H --> H5["...Other Helpers"]
    
    P --> PD["Plugin Definitions"]
    PD --> INI["def/*.ini Files"]
```

Sources: [docs/helper_binaries_info.txt:6-186](), [def/sgb.ini:1-10](), [def/sim.ini:1-10]()

### 1. Internal Extractors

Some formats are handled by built-in extraction capabilities directly within Universal Extractor.

### 2. Helper Binaries

Most formats are extracted using specialized external tools integrated into Universal Extractor:

| Helper Binary | Used For | License | Author |
|---------------|----------|---------|--------|
| 7-Zip | Various archives and formats | LGPL + unRAR restriction | Igor Pavlov |
| UnRAR | RAR archives | Freeware | Eugene and Alexander Roshal |
| innounp/innoextract | Inno Setup installers | GPL | Various |
| FFmpeg | Multimedia files | LGPL/GPL | FFmpeg project |
| GARbro | Game archives | MIT | mørkt |
| lessmsi | MSI installers | MIT | Scott Willeke |
| QuickBMS | Various game archives | GPL | Luigi Auriemma |

Sources: [docs/helper_binaries_info.txt:10-130]()

### 3. Plugin System

Some formats use a plugin system with definitions in .ini files:

```
[Plugin]
display=Smart Install Maker %TERM_INSTALLER%
useCmd=1
executable=simdec.exe
parameters=%file% %outdir%
hide=1
log=1
patternSearch=1
initialShow=0
requireNetFramework=4
```

Sources: [def/sim.ini:1-10](), [def/sgb.ini:1-10]()

## Detailed Format Support

### Compressed Archives

| Archive Type | Extensions | Extract Method | Added In |
|--------------|------------|----------------|----------|
| 7-zip | .7z, .exe, .001 | 7-Zip | Original |
| ACE | .ace, .exe | ACE | Original |
| ALZip | .alz | unalz | 2.0 |
| ARJ | .arj, .exe | ARJ | Original |
| Asar | .asar | Asar7z | RC 4 |
| BCM | .bcm | BCM | RC 2 |
| bzip2 | .bz2, .tbz2, .tar.bz2 | 7-Zip | Original |
| gzip | .gz, .tgz, .tar.gz | 7-Zip | Original |
| RAR | .rar, .exe, .001, .r00 | UnRAR | Original |
| ZIP | .zip, .jar, .xpi, .wz, .exe | 7-Zip/UnZip | Original |
| TAR | .tar and variants | 7-Zip | Original |
| XZ | .xz, .txz, .tar.xz | 7-Zip | 1.6.1 |
| LZMA | .lzma | 7-Zip | 1.6 |
| FreeArc | .arc | FreeArc | Beta 1 |
| ZPAQ | .zpaq | ZPAQ | Beta 3 |
| LBR | .lbr, .lzr, .lqr | lbrate | RC 4 |
| LZIP | .lz | lzip | RC 4 |
| Split files | .001, .002,... | 7-Zip | RC 4 |

Sources: [docs/FORMATS.md:7-41](), [docs/changelog.txt:9]()

### Installers

| Installer Type | Extensions | Extract Method | Added In |
|----------------|------------|----------------|----------|
| Inno Setup | .exe | innounp/innoextract | Original |
| NSIS | .exe | 7-Zip | Original |
| InstallShield | .exe, .cab | unshield | Original |
| Windows Installer | .msi, .msm, .msp, .msu | lessmsi | Original/.msu in RC 4 |
| WiX | .exe | dark | RC 1 |
| Wise | .exe | E_WISE | Original |
| Smart Install Maker | .exe | simdec | RC 4 |
| Actual Installer | .exe | Internal | RC 1 |
| Advanced Installer | .exe | Internal | Beta 2 |
| Bitrock Install Builder | .exe | Plugin | RC 4 |
| Clickteam Install Creator | .exe | cicdec | RC 3 |
| InstallAware | .exe | Internal | Beta 4 |
| InstallForge | .exe | Internal | RC 4 |
| MSCF | .exe | Internal | RC 3 |
| Spoon Installer | .exe | spoondec | RC 1 |

Sources: [docs/FORMATS.md:43-75](), [docs/changelog.txt:2-11]()

### Disk Images

| Image Type | Extensions | Extract Method | Added In |
|------------|------------|----------------|----------|
| ISO 9660 | .iso | 7-Zip | Original |
| BIN/CUE | .bin, .cue | 7-Zip | Original |
| Nero | .nrg | 7-Zip | 1.6 |
| DMG | .dmg | 7-Zip | Beta 4 |
| VHD | .vhd | ExFat7z | RC 1 |
| VMDK | .vmdk | 7-Zip | RC 1 |
| WIM | .wim | 7-Zip | 1.6 |
| CloneCD | .ccd, .gdi | Iso7z | RC 4 |
| Compressed ISO | .cso | Iso7z | RC 4 |
| CHD | .chd | chdman | RC 4 |
| ECM | .ecm | Internal | RC 1 |
| Amiga disk format | .adf | unADF | RC 3 |
| PowerISO | .daa | daa2iso | RC 1 |
| DiscJuggler | .cdi | cdirip | 1.6 |

Sources: [docs/FORMATS.md:77-101](), [docs/changelog.txt:14-20]()

### Multimedia Files

| File Type | Extensions | Extract Method | Notes |
|-----------|------------|----------------|-------|
| Video files | .mp4, .mkv, .avi, etc. | FFmpeg | Extracts audio/video tracks |
| Audio files | .mp3, .ogg, .flac, etc. | FFmpeg | Converts to WAV |
| Flash files | .swf, .exe | swfextract | Extracts resources |
| FMOD Sample Bank | .fsb | fsbext | Full support |
| Animated images | .gif, .png | FFmpeg | Extracts frames |
| sfArk soundfonts | .sfark | sfarkxtc | Beta 3 |
| Smacker video | .smk | FFmpeg | RC 1 |

Sources: [docs/FORMATS.md:103-113](), [docs/changelog.txt:12-14]()

### Game Archives

| Game Archive Type | Extensions | Extract Method | Added In |
|-------------------|------------|----------------|----------|
| Bethesda Archives | .bsa, .ba2 | BSA Browser | RC 2 |
| Unity | .assets, .unity3d, .unitypackage | GARbro | RC 1/RC 4 (.unitypackage) |
| Unreal Engine | .pak | GARbro/TotalObserver | RC 1 |
| RPG Maker | .rgssad, .rgss2a, .rpgmvp, etc. | RGSS Decryptor | Beta 1/RC 1 (.rpgmvp) |
| Ren'Py | .rpa | unrpa | Beta 1/RC 4 (newer versions) |
| Telltale | .ttarch | ttarchext | Beta 1 |
| Godot Engine | .pck | godotdec | RC 3 |
| Smile Game Builder | .sgbpack | sgbdec | RC 4 |
| Visionaire Engine | .vis, .vc001 | QuickBMS | RC 1 |
| Wolf RPG Editor | .wolf | WolfDec | RC 2 |
| NScripter | .nsa, .ns2 | ns2dec/GARbro | RC 1 |
| UTAGE | .utage | utagedec | RC 1 |

Sources: [docs/FORMATS.md:115-136](), [docs/changelog.txt:4-8]()

### Text-based Files

| File Type | Extensions | Extract Method | Added In |
|-----------|------------|----------------|----------|
| Microsoft CHM | .chm | 7-Zip | Original |
| Microsoft HLP | .hlp | helpdeco | Original |
| PDF | .pdf | Xpdf tools | RC 3 |
| SQLite database | .sqlite, .db | sqlite3 | Beta 2 |
| MIME HTML | .mht | 7-Zip | Original |
| E-Mail message | .eml | eDecoder | RC 4 |
| GNU Gettext | .mo | msgunfmt | RC 2 |
| Qt Message | .qm | lconvert | RC 2 |
| Encoded files | .b64, .uu, etc. | eDecoder | RC 4 |
| Php archive | .phar | Phar7z | RC 4 |

Sources: [docs/FORMATS.md:139-156](), [docs/changelog.txt:12-13]()

### Other Formats

| File Type | Extensions | Extract Method | Added In |
|-----------|------------|----------------|----------|
| Enigma Virtual Box | .exe | EnigmaVB | Beta 4 |
| MoleBox | .exe | Internal | RC 1 |
| Windows thumbnail cache | Thumbs.db | Thumbs7z | RC 4 |
| Android boot image | .img | bootimg | Beta 3 |

Sources: [docs/FORMATS.md:158-165]()

## Extraction Process

The following diagram illustrates the typical workflow when extracting files with Universal Extractor 2:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant FD as "File Detection"
    participant EE as "Extraction Engine"
    participant HB as "Helper Binary"
    participant PS as "Plugin System"
    
    User->>UI: Select file for extraction
    UI->>FD: Identify file type
    FD-->>UI: Return file type
    
    alt Scan mode only
        UI-->>User: Display file type information
    else Extract mode
        UI->>EE: Request extraction
        
        alt Internal extractor
            EE->>EE: Use built-in extraction
        else Helper binary
            EE->>HB: Call appropriate helper
            HB-->>EE: Return extraction result
        else Plugin
            EE->>PS: Call plugin extractor
            PS-->>EE: Return extraction result
        end
        
        EE-->>UI: Return extraction status
        UI-->>User: Show extraction result
    end
```

Sources: [docs/helper_binaries_info.txt:10-165](), [docs/changelog.txt:1-96]()

## Recent Additions

Universal Extractor 2 continues to add support for new file formats. The most recent version (RC 4) added support for:

- Smart Install Maker installers
- Additional Inno Setup installers
- MSU update packages
- Unity package files
- BitRock InstallBuilder installers
- CP/M LBR archives
- Newer .sgbpack files
- Split files (.001, .002,...)
- InstallForge installers
- Asar (Electron) archives
- Base64, BinHex and MacBinary encoded files
- Web Archive files
- Chromium .pak archives
- Various disk image formats via Iso7z
- CHD disk images

Sources: [docs/changelog.txt:1-21]()

## Limitations and Partial Support

Some file formats have limitations or partial support:

1. **Unity packages**: Some Unity asset formats may not extract completely
2. **Unreal Engine packages**: Complex packages might have extraction issues
3. **PDF files**: Only certain elements can be extracted
4. **Encrypted archives**: Require password or may not extract fully
5. **Custom installers**: Highly customized installers might not extract properly
6. **Game archives**: Some game-specific formats might have limited extraction capabilities

Sources: [docs/FORMATS.md:166-167](), [README.md:7]()

## File Format Detection in Action

The diagram below shows how different detection methods are used to identify file types:

```mermaid
flowchart TD
    subgraph "File Format Detection System"
        I["Input File"] --> E["File Extension Check"]
        I --> T["TrID Detection"]
        I --> P["PEiD/Exeinfo PE Scan"]
        
        E --> HE["Extension Handler"]
        T --> HT["TrID Signature Handler"]
        P --> HP["Executable Analyzer"]
        
        HE --> D["Detection Results"]
        HT --> D
        HP --> D
        
        D --> S["Selection of Appropriate Extractor"]
    end
    
    S --> Z["7-Zip"]
    S --> R["UnRAR"]
    S --> IN["innounp"]
    S --> F["FFmpeg"]
    S --> G["GARbro"]
    S --> PL["Plugins"]
```

Sources: [docs/helper_binaries_info.txt:36-39](), [docs/helper_binaries_info.txt:67-68](), [docs/helper_binaries_info.txt:95-96]()

## Helper Binaries and Plugins

Universal Extractor 2 uses numerous helper binaries to support the wide range of file formats. Each binary is specialized for certain file types and integrated into the extraction workflow.

The main helper binaries include:

- **7-Zip**: Primary extractor for many archive formats
- **UnRAR**: Specialized for RAR archives
- **innounp/innoextract**: For Inno Setup installers
- **FFmpeg**: Handles multimedia file extraction
- **GARbro**: Extracts numerous game archives
- **lessmsi**: Works with Windows Installer packages
- **Dark**: Extracts WiX installers
- **QuickBMS**: General-purpose extraction engine with scripts
- **Format-specific extractors**: Specialized tools for specific formats (sgbdec, cicdec, etc.)

Additionally, several 7-Zip plugins extend the functionality:

- **Asar7z**: For Electron application archives
- **eDecoder**: For encoded files and email formats
- **ExFat7z**: For ExFat disk images
- **Forensic7z**: For forensic file formats
- **Iso7z**: For various disk image formats
- **Phar7z**: For PHP archives
- **Py7z**: For Python/PyInstaller packages
- **Thumbs7z**: For Windows thumbnail cache files

Sources: [docs/helper_binaries_info.txt:10-151](), [docs/changelog.txt:12-19]()

---

