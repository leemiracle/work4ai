<!-- source: DeepWiki mcp.deepwiki.com · repo sleuthkit/sleuthkit · page 5 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [tools/autotools/tsk_comparedir.cpp](tools/autotools/tsk_comparedir.cpp)
- [tools/autotools/tsk_comparedir.h](tools/autotools/tsk_comparedir.h)
- [tools/autotools/tsk_loaddb.cpp](tools/autotools/tsk_loaddb.cpp)
- [tools/autotools/tsk_recover.cpp](tools/autotools/tsk_recover.cpp)
- [tools/logicalimager/DriveUtil.cpp](tools/logicalimager/DriveUtil.cpp)
- [tools/logicalimager/DriveUtil.h](tools/logicalimager/DriveUtil.h)
- [tools/logicalimager/FileExtractor.cpp](tools/logicalimager/FileExtractor.cpp)
- [tools/logicalimager/FileExtractor.h](tools/logicalimager/FileExtractor.h)
- [tools/logicalimager/RegistryAnalyzer.cpp](tools/logicalimager/RegistryAnalyzer.cpp)
- [tools/logicalimager/RegistryAnalyzer.h](tools/logicalimager/RegistryAnalyzer.h)
- [tools/logicalimager/ReportUtil.cpp](tools/logicalimager/ReportUtil.cpp)
- [tools/logicalimager/ReportUtil.h](tools/logicalimager/ReportUtil.h)
- [tools/logicalimager/TskFindFiles.cpp](tools/logicalimager/TskFindFiles.cpp)
- [tools/logicalimager/TskFindFiles.h](tools/logicalimager/TskFindFiles.h)
- [tools/logicalimager/TskHelper.cpp](tools/logicalimager/TskHelper.cpp)
- [tools/logicalimager/TskHelper.h](tools/logicalimager/TskHelper.h)
- [tools/logicalimager/tsk_logical_imager.cpp](tools/logicalimager/tsk_logical_imager.cpp)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



This page provides an overview of all command-line tools and standalone utilities included in the Sleuth Kit repository, and explains how they are structured and how they consume the `libtsk` C/C++ core library. It serves as an index to the detailed sub-pages.

- For the **Logical Imager** Windows tool, see [Logical Imager](#5.1)
- For the **high-level autotools** (`tsk_loaddb`, `tsk_recover`, `tsk_comparedir`, `tsk_gettimes`, `hfind`), see [Command-Line Forensic Tools](#5.2)
- For the **fiwalk** disk analysis tool, see [fiwalk Disk Analysis Tool](#5.3)
- For the **mactime** Perl timeline tool, see [mactime Timeline Generation](#5.4)
- For the underlying C/C++ library that all tools depend on, see [Core C/C++ Components](#4)

---

## Tool Categories

All tools reside under the `tools/` directory and are organized into functional subdirectories. The Autotools build system defined in [Makefile.am:430-461]() declares them all as `bin_PROGRAMS` or `bin_SCRIPTS`.

| Directory | Tools | Purpose |
|---|---|---|
| `tools/autotools/` | `tsk_loaddb`, `tsk_recover`, `tsk_comparedir`, `tsk_gettimes`, `tsk_imageinfo` | High-level image analysis and database ingestion |
| `tools/fstools/` | `fls`, `ils`, `icat`, `istat`, `ffind`, `ifind`, `fsstat`, `fcat`, `blkcalc`, `blkcat`, `blkls`, `blkstat`, `jcat`, `jls`, `usnjls` | File system inspection (inodes, blocks, journals) |
| `tools/imgtools/` | `img_cat`, `img_stat` | Disk image inspection |
| `tools/vstools/` | `mmls`, `mmcat`, `mmstat` | Volume/partition system inspection |
| `tools/hashtools/` | `hfind` | Hash database lookup |
| `tools/pooltools/` | `pstat` | Pool (APFS, LVM) inspection |
| `tools/srchtools/` | `sigfind`, `srch_strings` | Signature and string search |
| `tools/fiwalk/src/` | `fiwalk` | Full-image walk with DFXML/ARFF output |
| `tools/logicalimager/` | `tsk_logical_imager` (Windows only) | Rule-based live file extraction |
| `tools/sorter/` | `sorter` (Perl) | File sorting by type into categories |
| `tools/timeline/` | `mactime` (Perl) | MAC-time timeline generation from body files |

Sources: [Makefile.am:430-461](), [Makefile.am:617]()

---

## Dependency Architecture

Every binary tool links against `tsk/libtsk.la`, which bundles all C/C++ subsystems. A shared internal helper library `tools/libtsktools.la` is used by the subset of tools that need output formatting utilities (`fls`, `ils`, `mmls`).

**Tool dependency diagram:**

```mermaid
graph TD
    subgraph "tools/autotools"
        tsk_loaddb["tsk_loaddb"]
        tsk_recover["tsk_recover"]
        tsk_comparedir["tsk_comparedir"]
        tsk_gettimes["tsk_gettimes"]
        tsk_imageinfo["tsk_imageinfo"]
    end
    subgraph "tools/fstools"
        fls["fls"]
        ils["ils"]
        icat["icat"]
        istat["istat"]
        blktools["blkcalc/blkcat/blkls/blkstat"]
        fsstat["fsstat"]
        jtools["jcat/jls/usnjls"]
    end
    subgraph "tools/vstools"
        mmls["mmls"]
        mmcat["mmcat"]
        mmstat["mmstat"]
    end
    subgraph "tools/hashtools"
        hfind["hfind"]
    end
    subgraph "tools/imgtools"
        img_cat["img_cat"]
        img_stat["img_stat"]
    end
    subgraph "tools/pooltools"
        pstat["pstat"]
    end

    libtsktools["tools/libtsktools.la\n(tools/util.cpp)"]
    libtsk["tsk/libtsk.la"]

    fls --> libtsktools
    ils --> libtsktools
    mmls --> libtsktools
    libtsktools --> libtsk

    tsk_loaddb --> libtsk
    tsk_recover --> libtsk
    tsk_comparedir --> libtsk
    tsk_gettimes --> libtsk
    tsk_imageinfo --> libtsk
    icat --> libtsk
    istat --> libtsk
    blktools --> libtsk
    fsstat --> libtsk
    jtools --> libtsk
    mmcat --> libtsk
    mmstat --> libtsk
    hfind --> libtsk
    img_cat --> libtsk
    img_stat --> libtsk
    pstat --> libtsk
```

Sources: [Makefile.am:463-615]()

---

## File System Tools (`tools/fstools/`)

These tools expose the `libtsk` file system layer directly to the command line. Each tool wraps a corresponding `_lib.cpp` function in `tsk/fs/`.

**Mapping of tool binaries to library functions:**

| Tool | Source | Library Function |
|---|---|---|
| `fls` | `tools/fstools/fls.cpp` | `tsk/fs/fls_lib.cpp` |
| `ils` | `tools/fstools/ils.cpp` | `tsk/fs/ils_lib.cpp` |
| `icat` | `tools/fstools/icat.cpp` | `tsk/fs/icat_lib.cpp` |
| `ifind` | `tools/fstools/ifind.cpp` | `tsk/fs/ifind_lib.cpp` |
| `ffind` | `tools/fstools/ffind.cpp` | `tsk/fs/ffind_lib.cpp` |
| `blkcalc` | `tools/fstools/blkcalc.cpp` | `tsk/fs/dcalc_lib.cpp` |
| `blkcat` | `tools/fstools/blkcat.cpp` | `tsk/fs/dcat_lib.cpp` |
| `blkls` | `tools/fstools/blkls.cpp` | `tsk/fs/dls_lib.cpp` |
| `blkstat` | `tools/fstools/blkstat.cpp` | `tsk/fs/dstat_lib.cpp` |
| `usnjls` | `tools/fstools/usnjls.cpp` | `tsk/fs/usnjls_lib.cpp` |

The `fls` and `ils` tools also use `tools/libtsktools.la` for shared output formatting helpers defined in `tools/util.cpp`.

Sources: [Makefile.am:544-587]()

---

## Volume System Tools (`tools/vstools/`)

These tools operate on the volume/partition layer, using `TSK_VS_INFO` from `tsk/vs/`.

| Tool | Description |
|---|---|
| `mmls` | Lists partition layout of a disk image |
| `mmstat` | Prints type and metadata of a volume system |
| `mmcat` | Outputs raw bytes of a specific partition |

Sources: [Makefile.am:608-615]()

---

## Image Tools (`tools/imgtools/`)

| Tool | Description |
|---|---|
| `img_cat` | Outputs raw bytes of a disk image |
| `img_stat` | Prints metadata about the image format |

Sources: [Makefile.am:594-598]()

---

## Hash Tools (`tools/hashtools/`)

`hfind` is a command-line interface to `tsk/hashdb/`. It supports lookup against NSRL, md5sum, HashKeeper, EnCase, and SQLite hash databases via the `TSK_HDB_INFO` abstraction. See [Hash Database Management](#4.3) for the underlying subsystem and [Command-Line Forensic Tools](#5.2) for detailed usage.

Sources: [Makefile.am:591-592]()

---

## High-Level Autotools (`tools/autotools/`)

These tools operate at a higher level than the `fstools`, using the automation framework classes from `tsk/auto/`.

**Class relationships:**

```mermaid
classDiagram
    class TskAuto {
        +findFilesInImg()
        +filterFs()
        +filterVol()
        +processFile()
    }
    class TskRecover {
        +processFile()
        +filterVol()
        +filterFs()
        +openFs()
        +findFiles()
        -writeFile()
    }
    class TskCompareDir {
        +compareDirs()
        +processFile()
        +openFs()
        -processLclDir()
        -m_filesInImg
    }
    class TskAutoDb {
        +startAddImage()
        +commitAddImage()
        +createBlockMap()
        +hashFiles()
    }
    class TskCaseDb {
        +newDb()
        +openDb()
        +initAddImage()
    }

    TskAuto <|-- TskRecover
    TskAuto <|-- TskCompareDir
    TskAuto <|-- TskAutoDb
    TskCaseDb --> TskAutoDb : "creates"
```

- **`tsk_recover`** — Subclasses `TskAuto` as `TskRecover` ([tools/autotools/tsk_recover.cpp:54-71]()), walks an image and writes files to a target directory.
- **`tsk_comparedir`** — Subclasses `TskAuto` as `TskCompareDir` ([tools/autotools/tsk_comparedir.h:15-27]()), compares image file listings against a local directory.
- **`tsk_loaddb`** — Uses `TskCaseDb` and `TskAutoDb` ([tools/autotools/tsk_loaddb.cpp:157-188]()) to ingest an image into an SQLite case database.
- **`tsk_gettimes`** — Walks a file system and outputs MAC-time data in body file format (suitable for input to `mactime`).
- **`tsk_imageinfo`** — Prints metadata about a disk image.

Sources: [tools/autotools/tsk_recover.cpp:54-71](), [tools/autotools/tsk_comparedir.h:15-27](), [tools/autotools/tsk_loaddb.cpp:40-193]()

---

## Logical Imager (`tools/logicalimager/`)

`tsk_logical_imager` is a Windows-only tool for live forensic acquisition. It reads a JSON configuration file, traverses all physical drives, and extracts files matching configured rules. It is documented in full at [Logical Imager](#5.1).

Key classes in `tools/logicalimager/`:

| Class | File | Role |
|---|---|---|
| `LogicalImagerConfiguration` | `LogicalImagerConfiguration.h` | Parses JSON config, holds rule sets |
| `TskFindFiles` | `TskFindFiles.h` | Extends `TskAuto`; drives file-system walk |
| `FileExtractor` | `FileExtractor.h` | Writes matched files to disk or VHD |
| `RegistryAnalyzer` | `RegistryAnalyzer.h` | Parses SAM hive for local user accounts |
| `DriveUtil` | `DriveUtil.cpp` | Detects BitLocker and LDM partitions |
| `ReportUtil` | `ReportUtil.h` | Writes `SearchResults.txt` and `console.txt` |
| `TskHelper` | `TskHelper.h` | Singleton; caches `TSK_FS_INFO` handles, path-to-inode lookup |

The main entry point is `tsk_logical_imager.cpp`. It calls `getDrivesToProcess()` to enumerate drives, then for each drive calls `searchFilesByFullPath()`, `reportUsers()`, and `searchFilesByAttribute()` in sequence.

Sources: [tools/logicalimager/tsk_logical_imager.cpp:1-656](), [tools/logicalimager/TskFindFiles.h:1-40](), [tools/logicalimager/RegistryAnalyzer.h:1-37]()

---

## fiwalk (`tools/fiwalk/`)

`fiwalk` walks a disk image and outputs per-file metadata (including MD5/SHA1/SHA256/SHA512 hashes) in DFXML or ARFF format. It is documented in full at [fiwalk Disk Analysis Tool](#5.3).

The tool is built from a static internal library `tools/fiwalk/src/libfiwalk.la` and a thin main entry point `tools/fiwalk/src/fiwalk_main.cpp`.

Sources: [Makefile.am:512-540]()

---

## Perl Scripts

Two tools are generated as Perl scripts by the build system, injecting the install path and version at build time:

| Script | Source Template | Purpose |
|---|---|---|
| `mactime` | `tools/timeline/mactime.base` | Generates ASCII timelines from MAC-time body files |
| `sorter` | `tools/sorter/sorter.base` | Sorts files from an image into categories by extension/type using sort rule files in `tsk/sorter/` |

`mactime` is documented in full at [mactime Timeline Generation](#5.4). `sorter` relies on sort rule definition files installed under `$(datadir)` (e.g., `tsk/sorter/windows.sort`, `tsk/sorter/linux.sort`).

Sources: [Makefile.am:617-641](), [Makefile.am:141-148]()

---

## Search Tools (`tools/srchtools/`)

| Tool | Description |
|---|---|
| `sigfind` | Searches a disk image for a specific binary signature at block boundaries |
| `srch_strings` | Extracts printable ASCII and Unicode strings from binary data (similar to GNU `strings`) |

`sigfind` links against `libtsk`. `srch_strings` is a standalone C program with no `libtsk` dependency ([Makefile.am:603-606]()).

Sources: [Makefile.am:603-606]()

---

## Man Pages

Man pages are installed for the following tools (defined in [Makefile.am:939-967]()):

`blkcalc`, `blkcat`, `blkls`, `blkstat`, `fcat`, `ffind`, `fls`, `fsstat`, `hfind`, `icat`, `ifind`, `ils`, `img_cat`, `img_stat`, `istat`, `jcat`, `jls`, `mactime`, `mmcat`, `mmls`, `mmstat`, `sigfind`, `sorter`, `tsk_comparedir`, `tsk_gettimes`, `tsk_loaddb`, `tsk_recover`, `usnjls`

Sources: [Makefile.am:939-967]()

---

## Platform Notes

- All `tools/logicalimager/` sources are **Windows-only**; they use Win32 APIs (`Wbemidl.h`, `conio.h`, `winbase.h`) and are not compiled on Linux or macOS.
- The `tsk_logical_imager.cpp` checks for process elevation, FAT output volumes, and BitLocker/LDM detection before proceeding ([tools/logicalimager/tsk_logical_imager.cpp:59-224]()).
- All other tools in `tools/` are cross-platform and are built via Autotools on Linux/macOS and via Visual Studio project files (`win32/`) on Windows.
- The `srch_strings` tool has no `libtsk` dependency and can be built independently.

Sources: [tools/logicalimager/tsk_logical_imager.cpp:1-30](), [Makefile.am:430-461]()

---

