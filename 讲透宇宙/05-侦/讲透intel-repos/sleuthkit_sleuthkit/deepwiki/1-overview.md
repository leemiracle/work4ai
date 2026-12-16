<!-- source: DeepWiki mcp.deepwiki.com · repo sleuthkit/sleuthkit · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [NEWS.txt](NEWS.txt)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/jni/dataModel_SleuthkitJNI.cpp](bindings/java/jni/dataModel_SleuthkitJNI.cpp)
- [bindings/java/jni/dataModel_SleuthkitJNI.h](bindings/java/jni/dataModel_SleuthkitJNI.h)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [man/mactime.1](man/mactime.1)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [tools/timeline/mactime.base](tools/timeline/mactime.base)
- [tsk/auto/auto_db.cpp](tsk/auto/auto_db.cpp)
- [tsk/auto/case_db.cpp](tsk/auto/case_db.cpp)
- [tsk/auto/db_sqlite.cpp](tsk/auto/db_sqlite.cpp)
- [tsk/auto/tsk_case_db.h](tsk/auto/tsk_case_db.h)
- [tsk/auto/tsk_db.cpp](tsk/auto/tsk_db.cpp)
- [tsk/auto/tsk_db.h](tsk/auto/tsk_db.h)
- [tsk/auto/tsk_db_sqlite.h](tsk/auto/tsk_db_sqlite.h)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



## Purpose and Scope

This page introduces the Sleuth Kit repository: what it is, what major components it contains, how those components relate to one another, and where to find things in the source tree. It is the entry point for the rest of the wiki.

For detailed architecture documentation, see [System Architecture](#2). For the Java API specifically, see [Java API](#3). For the C/C++ core library, see [Core C/C++ Components](#4).

---

## What is The Sleuth Kit?

The Sleuth Kit (TSK) is an open-source digital forensics framework for analyzing disk images, volumes, and file systems. It is organized around three cooperating layers:

1. **C/C++ core library (`libtsk`)** — parses disk images, partition tables, and file systems; provides C and C++ APIs.
2. **JNI bridge** — connects the Java data model to `libtsk` via the Java Native Interface.
3. **Java data model API** — a high-level Java library for case management, analysis result storage, and querying.

In addition, the repository ships a collection of **command-line tools** that exercise `libtsk` directly.

The current development version is `4.15.0-develop` ([tsk/base/tsk_base.h:47](), [configure.ac:6]()).

---

## Major Components

### C/C++ Core Library: `libtsk`

Located in `tsk/`, built to `tsk/libtsk.la` (Unix) or `libtsk.lib` (Windows). All subsystems are compiled into a single merged library ([Makefile.am:387-402]()).

| Subsystem | Directory | Key Public Header | Responsibility |
|---|---|---|---|
| Base | `tsk/base/` | `tsk/base/tsk_base.h` | Types, errors, Unicode, endianness utilities |
| Image I/O | `tsk/img/` | `tsk/img/tsk_img.h` | Reading raw, EWF, AFF, AFF4, VHD, VMDK, QCOW images |
| Volume System | `tsk/vs/` | `tsk/vs/tsk_vs.h` | MBR, GPT, BSD, Mac, Sun partition tables |
| File System | `tsk/fs/` | `tsk/fs/tsk_fs.h` | NTFS, FAT12/16/32/exFAT, HFS+, ext2/3/4, APFS, YAFFS2, Btrfs, XFS, ISO 9660 |
| Hash Databases | `tsk/hashdb/` | `tsk/hashdb/tsk_hashdb.h` | NSRL, md5sum, HashKeeper, EnCase, SQLite hash DBs |
| Pool Support | `tsk/pool/` | `tsk/pool/tsk_pool.h` | APFS containers, LVM volumes |
| Automation | `tsk/auto/` | `tsk/auto/tsk_auto.h` | `TskAuto`, `TskAutoDb`, `TskCaseDb`, `TskDbSqlite` |
| Utilities | `tsk/util/` | — | Crypto, BitLocker detection, encryption utilities |

The umbrella header is `tsk/libtsk.h`.

Sources: [Makefile.am:173-402](), [tsk/base/tsk_base.h:1-60]()

---

### JNI Bridge

Located in `bindings/java/jni/`, this layer builds to a separate shared library (`libtsk_jni`) that is loaded at runtime by the Java layer via `LibraryUtils.loadSleuthkitJNI()`.

| File | Role |
|---|---|
| `dataModel_SleuthkitJNI.cpp` | Implements all `native` methods declared in `SleuthkitJNI.java`; casts Java `jlong` handles to C++ pointer types |
| `dataModel_SleuthkitJNI.h` | Auto-generated JNI header with C function prototypes |
| `auto_db_java.cpp` | Contains `TskAutoDbJava`, which calls back into Java to write image data (files, directories, volumes) to the case database |
| `auto_db_java.h` | Header for `TskAutoDbJava` |

Sources: [bindings/java/jni/dataModel_SleuthkitJNI.cpp:1-100](), [Makefile.am:880-888]()

---

### Java API

Located in `bindings/java/src/org/sleuthkit/datamodel/`. The JAR is built by Apache Ant ([bindings/java/build.xml:14]()).

| Class | Role |
|---|---|
| `SleuthkitCase` | Central case database handle; factory for all manager objects; supports SQLite and PostgreSQL |
| `SleuthkitJNI` | JNI wrapper; holds `CaseDbHandle`; manages per-case handle caches for images, file systems, and open files |
| `LibraryUtils` | Extracts and loads the platform-appropriate `libtsk_jni` native library from the JAR at startup |
| `Blackboard` | Stores analysis results as `BlackboardArtifact` / `BlackboardAttribute` objects |
| `TimelineManager` | Creates and queries timeline events |
| `CommunicationsManager` | Account types, account instances, and communication relationships |
| `TaggingManager` | Applies `ContentTag` and `BlackboardArtifactTag` annotations |
| `ScoringManager` | Computes aggregate significance scores from analysis results |
| `OsAccountManager` | OS user accounts and realms (Windows SIDs, Linux UIDs) |
| `HostManager` | Hosts and persons grouping data sources |
| `FileManager` | Helper methods for adding local, derived, and carved files to the case |

`SleuthkitCase.init()` constructs all manager objects during case open ([bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466]()).

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:106-270](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-120](), [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:34-50]()

---

### Command-Line Tools

All tools are in `tools/` and link against `libtsk`. Tools are built by Autotools on Unix and by Visual Studio on Windows.

| Category | Directory | Programs |
|---|---|---|
| File system tools | `tools/fstools/` | `fls`, `istat`, `icat`, `ils`, `blkcat`, `blkls`, `blkstat`, `ffind`, `fsstat`, `ifind`, `jcat`, `jls`, `usnjls` |
| Image tools | `tools/imgtools/` | `img_stat`, `img_cat` |
| Volume/media tools | `tools/vstools/` | `mmls`, `mmstat`, `mmcat` |
| Hash tools | `tools/hashtools/` | `hfind` |
| Automation tools | `tools/autotools/` | `tsk_loaddb`, `tsk_recover`, `tsk_comparedir`, `tsk_gettimes`, `tsk_imageinfo` |
| Fiwalk | `tools/fiwalk/src/` | `fiwalk` (DFXML/ARFF metadata output) |
| Timeline | `tools/timeline/` | `mactime` (Perl) |
| Logical imager | `tools/logicalimager/` | Windows-only rule-based file extraction tool |

Sources: [Makefile.am:430-617]()

---

## Repository Layout

```
sleuthkit/
├── tsk/              # C/C++ core library (libtsk)
│   ├── base/         # Base types, errors, Unicode
│   ├── img/          # Disk image I/O abstraction
│   ├── vs/           # Volume/partition system parsers
│   ├── fs/           # File system parsers
│   ├── hashdb/       # Hash database support
│   ├── pool/         # Pool (APFS, LVM) support
│   ├── auto/         # TskAuto automation + SQLite DB layer
│   └── util/         # Crypto, BitLocker utilities
├── bindings/
│   └── java/
│       ├── jni/      # C++ JNI bridge (libtsk_jni)
│       └── src/      # Java data model API
├── case-uco/java/    # CASE/UCO JSON-LD export JAR
├── tools/            # Command-line tools
├── samples/          # C/C++ API usage examples
├── test/             # Unit and integration tests
├── win32/            # Visual Studio solution and project files
├── configure.ac      # Autotools configuration
└── Makefile.am       # Top-level Automake rules
```

Sources: [Makefile.am:1-400](), [configure.ac:1-10]()

---

## Component Relationships

The following diagram maps the major named components to their code entities and shows how control flows between layers.

**Three-Layer Architecture: Code Entities**

```mermaid
flowchart TD
    subgraph JavaLayer["Java API Layer  (bindings/java/src/)"]
        LU["LibraryUtils\nloads libtsk_jni at startup"]
        SC["SleuthkitCase\ncase DB factory and manager hub"]
        JNIJ["SleuthkitJNI\nJNI wrapper and handle cache"]
        MGRS["Blackboard · TimelineManager\nCommunicationsManager · TaggingManager\nScoringManager · OsAccountManager\nHostManager · FileManager"]
    end

    subgraph JNIBridge["JNI Bridge  (bindings/java/jni/)"]
        JNIC["dataModel_SleuthkitJNI.cpp\nimplements SleuthkitJNI native methods"]
        ADBJ["auto_db_java.cpp\nTskAutoDbJava: callbacks into Java"]
    end

    subgraph CoreLib["C/C++ Core  (tsk/)"]
        AUTO["tsk/auto/\nTskAuto · TskAutoDb · TskCaseDb · TskDbSqlite"]
        FS["tsk/fs/\nNTFS · FAT · HFS+ · ext · APFS · Btrfs · ISO9660"]
        IMG["tsk/img/\nraw · EWF · AFF · VHD · VMDK · QCOW"]
        VS["tsk/vs/\nMBR · GPT · BSD · Sun · Mac"]
        HDB["tsk/hashdb/\nNSRL · md5sum · SQLite index"]
        POOL["tsk/pool/\nAPFS pool · LVM"]
    end

    DB[("Case DB\nSQLite or PostgreSQL")]

    LU -->|"System.loadLibrary"| JNIC
    SC -->|"delegates native calls via"| JNIJ
    JNIJ -->|"JNI calls into C++"| JNIC
    JNIC -->|"constructs and runs"| AUTO
    ADBJ -->|"callback: addFile addDir addVs"| SC
    SC -->|"JDBC"| DB
    SC --- MGRS
    AUTO --> FS
    AUTO --> IMG
    AUTO --> VS
    AUTO --> HDB
    AUTO --> POOL
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:67-70](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466](), [bindings/java/jni/dataModel_SleuthkitJNI.cpp:1-50](), [tsk/auto/auto_db.cpp:36-70]()

---

**Image Ingestion Data Flow**

When a disk image is added to a case, control passes through all three layers. The C++ automation layer parses the image and calls back into Java for each discovered object, which Java then writes to the case database.

```mermaid
sequenceDiagram
    participant Caller as "Caller (Java)"
    participant SC as "SleuthkitCase"
    participant JNIJ as "SleuthkitJNI"
    participant JNIC as "dataModel_SleuthkitJNI.cpp"
    participant ADBJ as "TskAutoDbJava (auto_db_java.cpp)"
    participant LibTSK as "TskAutoDb (tsk/auto/)"
    participant DB as "Case DB"

    Caller->>SC: "newCase() or openCase()"
    SC->>JNIJ: "CaseDbHandle(databasePath)"
    Caller->>JNIJ: "initAddImageProcess()"
    JNIJ->>JNIC: "initAddImgNatPassword(TskCaseDbBridge)"
    JNIC->>LibTSK: "TskAutoDb::openImage()"
    LibTSK->>LibTSK: "parse image / volumes / file systems"
    LibTSK-->>ADBJ: "processFile() callback per file"
    ADBJ->>SC: "addFileToDb() via JNI callback"
    SC->>DB: "INSERT INTO tsk_files / tsk_objects"
    JNIJ->>JNIC: "finishAddImgNat()"
    JNIC-->>Caller: "image object ID"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-460](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:544-592](), [tsk/auto/auto_db.cpp:142-260](), [tsk/auto/db_sqlite.cpp:289-340]()

---

## Supported Platforms

| Platform | Build System | Notes |
|---|---|---|
| Linux | Autotools (`configure.ac`, `Makefile.am`) | Shared library `libtsk.so` |
| macOS | Autotools | Shared library `libtsk.dylib` |
| Windows (MinGW) | Autotools with `-no-undefined` flag | DLL via cross-compile or native MinGW |
| Windows (MSVC) | Visual Studio 2019 (`win32/libtsk/libtsk.vcxproj`) | Static `libtsk.lib` |

Sources: [configure.ac:276-331](), [win32/libtsk/libtsk.vcxproj:52-107]()

---

## Optional Dependencies

The feature set of `libtsk` is controlled by optional third-party libraries detected at configure time. The Java bindings require JDK and Apache Ant.

| Library | Enables | `configure` check |
|---|---|---|
| libewf | E01/EWF forensic image reading | `TSK_OPT_DEP_CHECK` for `libewf` |
| afflib | AFF image reading | `TSK_OPT_DEP_CHECK` for `afflib` |
| libaff4 | AFF4 image reading | `TSK_OPT_DEP_CHECK` for `libaff4` |
| libvhdi | VHD image reading | `TSK_OPT_DEP_CHECK` for `libvhdi` |
| libvmdk | VMDK image reading | `TSK_OPT_DEP_CHECK` for `libvmdk` |
| libqcow | QCOW image reading | `TSK_OPT_DEP_CHECK` for `libqcow` |
| libvslvm | LVM pool support | requires `libbfio` |
| OpenSSL/libcrypto | Hash computation (MD5, SHA1, SHA256) | `TSK_OPT_DEP_CHECK` for `libcrypto` |
| zlib | Decompression (HFS+ LZVN, etc.) | `TSK_OPT_DEP_CHECK` for `zlib` |
| JDK + Ant | Java bindings and JAR | `--enable-java` |

The configure summary printed at the end of `./configure` lists which optional components were found ([configure.ac:354-372]()).

Sources: [configure.ac:138-235](), [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:43-55]()

---

## Case Database Schema Overview

The case database is created by `TskDbSqlite::initialize()` (C++) and extended by `SleuthkitCase` (Java) when the Java layer is used. Core tables include:

| Table | Populated By | Content |
|---|---|---|
| `tsk_objects` | C++ (`TskDbSqlite`) | Object hierarchy: images, volumes, file systems, files |
| `tsk_image_info` | C++ (`TskAutoDb`) | Disk image metadata |
| `tsk_fs_info` | C++ (`TskAutoDb`) | File system metadata |
| `tsk_files` | C++ / Java bridge | File and directory entries |
| `blackboard_artifacts` | Java (`Blackboard`) | Analysis results and data artifacts |
| `blackboard_attributes` | Java (`Blackboard`) | Artifact key-value attributes |
| `tsk_events` | Java (`TimelineManager`) | Timeline events derived from files and artifacts |
| `accounts`, `account_relationships` | Java (`CommunicationsManager`) | Communication accounts and links |
| `tsk_os_accounts` | Java (`OsAccountManager`) | OS user accounts |

Sources: [tsk/auto/db_sqlite.cpp:197-430](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:132-188]()

---

## Further Reading

| Topic | Wiki Page |
|---|---|
| Three-layer architecture, end-to-end flow | [System Architecture](#2) |
| `SleuthkitCase`, SQLite/PostgreSQL, schema management | [Database and Case Management](#2.1) |
| `SleuthkitJNI`, `dataModel_SleuthkitJNI.cpp`, `TskAutoDbJava` | [JNI Bridge and Native Interface](#2.2) |
| Java data model overview | [Java API](#3) |
| Content object hierarchy (`Image`, `FileSystem`, `AbstractFile`, etc.) | [Content and File Model](#3.1) |
| `Blackboard`, `BlackboardArtifact`, artifact types | [Blackboard and Artifacts System](#3.2) |
| `libtsk` subsystems in depth | [Core C/C++ Components](#4) |
| File system parsers, `TSK_FS_INFO` | [File System Support](#4.1) |
| Image format handlers, `TSK_IMG_INFO` | [Image Format Handling](#4.2) |
| Hash database API, `TSK_HDB_INFO` | [Hash Database Management](#4.3) |
| `TskAuto`, `TskAutoDb` automation framework | [Automation Framework](#4.4) |
| `tsk_loaddb`, `tsk_recover`, `hfind`, `fiwalk` | [Tools and Utilities](#5) |
| Autotools and Ant build configuration | [Build System](#6.1) |

---

