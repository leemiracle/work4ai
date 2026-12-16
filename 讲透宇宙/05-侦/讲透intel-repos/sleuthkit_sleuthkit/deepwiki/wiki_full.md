# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/jni/dataModel_SleuthkitJNI.cpp](bindings/java/jni/dataModel_SleuthkitJNI.cpp)
- [bindings/java/jni/dataModel_SleuthkitJNI.h](bindings/java/jni/dataModel_SleuthkitJNI.h)
- [bindings/java/nbproject/project.properties](bindings/java/nbproject/project.properties)
- [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java](bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java)
- [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java](bindings/java/src/org/sleuthkit/datamodel/Blackboard.java)
- [bindings/java/src/org/sleuthkit/datamodel/Content.java](bindings/java/src/org/sleuthkit/datamodel/Content.java)
- [bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java](bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/DataSource.java](bindings/java/src/org/sleuthkit/datamodel/DataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java](bindings/java/src/org/sleuthkit/datamodel/FileSystem.java)
- [bindings/java/src/org/sleuthkit/datamodel/Image.java](bindings/java/src/org/sleuthkit/datamodel/Image.java)
- [bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java](bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/Report.java](bindings/java/src/org/sleuthkit/datamodel/Report.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java)
- [bindings/java/src/org/sleuthkit/datamodel/Volume.java](bindings/java/src/org/sleuthkit/datamodel/Volume.java)
- [bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java](bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java)
- [test/tsk/fs/test_ffs.cpp](test/tsk/fs/test_ffs.cpp)
- [tsk/auto/auto_db.cpp](tsk/auto/auto_db.cpp)
- [tsk/auto/case_db.cpp](tsk/auto/case_db.cpp)
- [tsk/auto/db_sqlite.cpp](tsk/auto/db_sqlite.cpp)
- [tsk/auto/tsk_case_db.h](tsk/auto/tsk_case_db.h)
- [tsk/auto/tsk_db.cpp](tsk/auto/tsk_db.cpp)
- [tsk/auto/tsk_db.h](tsk/auto/tsk_db.h)
- [tsk/auto/tsk_db_sqlite.h](tsk/auto/tsk_db_sqlite.h)
- [tsk/fs/btrfs.cpp](tsk/fs/btrfs.cpp)
- [tsk/fs/fs_open.c](tsk/fs/fs_open.c)
- [tsk/fs/fs_types.c](tsk/fs/fs_types.c)
- [tsk/fs/ntfs_dent.cpp](tsk/fs/ntfs_dent.cpp)
- [tsk/fs/tsk_btrfs.h](tsk/fs/tsk_btrfs.h)
- [tsk/fs/tsk_fs.h](tsk/fs/tsk_fs.h)
- [tsk/fs/tsk_fs_i.h](tsk/fs/tsk_fs_i.h)
- [tsk/fs/tsk_ntfs.h](tsk/fs/tsk_ntfs.h)
- [tsk/img/aff.c](tsk/img/aff.c)
- [tsk/img/aff.h](tsk/img/aff.h)
- [tsk/img/ewf.cpp](tsk/img/ewf.cpp)
- [tsk/img/ewf.h](tsk/img/ewf.h)
- [tsk/img/img_writer.cpp](tsk/img/img_writer.cpp)
- [tsk/img/img_writer.h](tsk/img/img_writer.h)
- [tsk/img/qcow.cpp](tsk/img/qcow.cpp)
- [tsk/img/vhd.cpp](tsk/img/vhd.cpp)
- [tsk/img/vhd.h](tsk/img/vhd.h)
- [tsk/img/vmdk.cpp](tsk/img/vmdk.cpp)
- [tsk/img/vmdk.h](tsk/img/vmdk.h)

</details>



The Sleuth Kit is organized into three distinct layers that communicate through well-defined interfaces. The C/C++ core handles all low-level disk parsing; the JNI bridge translates between Java types and native pointers; and the Java API provides case management, an object model, and analysis services. For information on building and configuring TSK, see page [6]().

## Key Architectural Components

**Three-layer architecture diagram** — mapping system layers to actual source locations and primary classes:

```mermaid
graph TD
    subgraph "Application Layer"
        APP1["Autopsy / Custom Java Application"]
        APP2["CLI: tsk_loaddb, tsk_recover, tsk_comparedir"]
    end

    subgraph "Java API Layer (bindings/java/src/org/sleuthkit/datamodel/)"
        SC["SleuthkitCase"]
        SJNI["SleuthkitJNI"]
        CDB["SleuthkitJNI.CaseDbHandle"]
        AIP["SleuthkitJNI.CaseDbHandle.AddImageProcess"]
        BRIDGE["TskCaseDbBridge"]
        CONTENT["Content / AbstractContent / Image / FileSystem / AbstractFile"]
        MGR["Blackboard, TimelineManager, CommunicationsManager, TaggingManager, ..."]
    end

    subgraph "JNI Bridge (bindings/java/jni/)"
        JNIC["dataModel_SleuthkitJNI.cpp"]
        ADBJ["auto_db_java.cpp (TskAutoDbJava)"]
    end

    subgraph "C++ Core Library (tsk/)"
        AUTO["TskAutoDb (tsk/auto/tsk_case_db.h)"]
        DB["TskDb / TskDbSqlite (tsk/auto/tsk_db.h)"]
        IMG["TSK_IMG_INFO (tsk/img/)"]
        FS["TSK_FS_INFO (tsk/fs/)"]
        HASH["TSK_HDB_INFO (tsk/hashdb/)"]
    end

    APP1 --> SC
    APP2 --> AUTO

    SC --> SJNI
    SJNI --> CDB
    CDB --> AIP
    AIP --> BRIDGE
    BRIDGE --> JNIC
    SJNI --> JNIC

    JNIC --> ADBJ
    JNIC --> AUTO
    JNIC --> IMG
    JNIC --> FS
    JNIC --> HASH

    AUTO --> DB
    AUTO --> IMG
    AUTO --> FS

    SC --> CONTENT
    SC --> MGR
```

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:45-141]()
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:104-270]()
- [tsk/auto/auto_db.cpp:1-116]()
- [tsk/auto/tsk_case_db.h:16-63]()

**Key classes by layer:**

| Layer | Class / File | Role |
|---|---|---|
| Java API | `SleuthkitCase` | Central case DB access; creates all manager objects |
| Java API | `SleuthkitJNI` | Static native method declarations; loads native library |
| Java API | `SleuthkitJNI.CaseDbHandle` | Wraps a case identity; owns handle/file system caches |
| Java API | `SleuthkitJNI.CaseDbHandle.AddImageProcess` | Multi-step image ingestion controller |
| Java API | `TskCaseDbBridge` | Receives file/folder callbacks from C++ and writes to `SleuthkitCase` |
| JNI Bridge | `dataModel_SleuthkitJNI.cpp` | Implements every `Java_org_sleuthkit_datamodel_SleuthkitJNI_*` function |
| JNI Bridge | `auto_db_java.cpp` | C++ `TskAutoDbJava` class; calls back into `TskCaseDbBridge` |
| C++ Core | `TskAutoDb` | Subclass of `TskAuto`; drives image walk and writes to `TskDb` |
| C++ Core | `TskDb` / `TskDbSqlite` | Abstract DB interface and its SQLite implementation |
| C++ Core | `TSK_IMG_INFO` | Opaque handle to an opened disk image |
| C++ Core | `TSK_FS_INFO` | Opaque handle to an opened file system |

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-120]()
- [bindings/java/jni/dataModel_SleuthkitJNI.cpp:11-52]()
- [tsk/auto/tsk_db.h:28-85]()
- [tsk/auto/tsk_db_sqlite.h:1-40]()

## Core C/C++ Library

The native library forms the foundation of TSK and provides low-level capabilities for digital forensics analysis.

### Image Handling

The image handling subsystem (`tsk/img/*`) allows TSK to read multiple disk image formats including raw (dd), EnCase (E01), AFF, VHD, VMDK, and others. It provides a unified interface for accessing data regardless of the image format.

```mermaid
graph TD
    subgraph "Image Layer"
        TSK_IMG_INFO["TSK_IMG_INFO"]
        IMG_RAW["IMG_RAW_INFO"]
        IMG_EWF["IMG_EWF_INFO"]
        IMG_AFF["IMG_AFF_INFO"]
        IMG_WRITER["TSK_IMG_WRITER"]
    end
    
    TSK_IMG_INFO --> IMG_RAW
    TSK_IMG_INFO --> IMG_EWF
    TSK_IMG_INFO --> IMG_AFF
    
    TSK_IMG_INFO -- "read()" --> APPS["Applications"]
    IMG_WRITER -- "createVHD()" --> DISK["Output Image File"]
```

Sources:
- [tsk/img/img_writer.cpp:11-44]()
- [tsk/img/ewf.cpp:11-76]()
- [tsk/img/aff.c:8-18]()

### Volume System Analysis

This component (`tsk/vs/*`) detects and processes various partitioning schemes like MBR, GPT, APM, and BSD. It identifies partitions within disk images and provides access to them.

```mermaid
graph TD
    subgraph "Volume System Layer"
        TSK_VS_INFO["TSK_VS_INFO"]
        VS_DOS["DOS/MBR Partitioning"]
        VS_GPT["GPT Partitioning"]
        VS_POOL["Pool/Container Systems"]
        
        TSK_VS_PART_INFO["TSK_VS_PART_INFO\n(Partition)"]
    end
    
    TSK_IMG_INFO["TSK_IMG_INFO"] --> TSK_VS_INFO
    TSK_VS_INFO --> VS_DOS
    TSK_VS_INFO --> VS_GPT
    TSK_VS_INFO --> VS_POOL
    
    TSK_VS_INFO -- "part_get()" --> TSK_VS_PART_INFO
```

Sources:
- [tsk/auto/auto_db.cpp:311-322]()
- [tsk/auto/auto_db.cpp:433-460]()

### File System Analysis

This subsystem (`tsk/fs/*`) handles various file system formats including NTFS, FAT, ext2/3/4, HFS+, YAFFS, and ISO9660. It extracts file and directory metadata and provides access to their contents.

```mermaid
graph TD
    subgraph "File System Layer"
        TSK_FS_INFO["TSK_FS_INFO"]
        FS_NTFS["NTFS_INFO"]
        FS_FAT["FAT_INFO"]
        FS_EXT["EXT_INFO"]
        FS_HFS["HFS_INFO"]
        FS_YAFFS["YAFFS_INFO"]
        
        TSK_FS_FILE["TSK_FS_FILE"]
        TSK_FS_DIR["TSK_FS_DIR"]
        TSK_FS_ATTR["TSK_FS_ATTR"]
    end
    
    TSK_IMG_INFO["TSK_IMG_INFO"] --> TSK_FS_INFO
    TSK_VS_PART_INFO["TSK_VS_PART_INFO"] --> TSK_FS_INFO
    
    TSK_FS_INFO --> FS_NTFS
    TSK_FS_INFO --> FS_FAT
    TSK_FS_INFO --> FS_EXT
    TSK_FS_INFO --> FS_HFS
    TSK_FS_INFO --> FS_YAFFS
    
    TSK_FS_INFO -- "file_open()" --> TSK_FS_FILE
    TSK_FS_INFO -- "dir_open()" --> TSK_FS_DIR
    TSK_FS_FILE -- "contains" --> TSK_FS_ATTR
```

Sources:
- [tsk/fs/yaffs.cpp:74-191]()
- [tsk/auto/auto_db.cpp:480-545]()

### Automation Framework

The automation framework (`tsk/auto/*`) provides higher-level functions for common tasks such as recursively analyzing disk images and storing the results in a database.

```mermaid
graph TD
    subgraph "Automation Framework"
        TskAuto["TskAuto"]
        TskAutoDb["TskAutoDb"]
        TskCaseDb["TskCaseDb"]
        TskDb["TskDb"]
        TskDbSqlite["TskDbSqlite"]
    end
    
    TskAuto --> TskAutoDb
    TskAutoDb --> TskDb
    TskDb --> TskDbSqlite
    TskCaseDb --> TskAutoDb
    
    TskAuto -- "processFile()" --> TSK_FS_FILE["TSK_FS_FILE"]
    TskAutoDb -- "addImageInfo()" --> DB["SQLite/PostgreSQL DB"]
```

Sources:
- [tsk/auto/auto_db.cpp:33-69]()
- [tsk/auto/tsk_db.h:28-46]()
- [tsk/auto/tsk_db_sqlite.h:17-33]()
- [tsk/auto/db_sqlite.cpp:9-29]()
- [tsk/auto/tsk_case_db.h:16-63]()

### Database Structure

TSK uses a database schema to store case information, file system structure, and analysis results. The schema includes tables for objects, images, volumes, file systems, files, and artifacts.

```mermaid
graph TD
    subgraph "Key Database Tables"
        tsk_objects["tsk_objects\n(obj_id, par_obj_id, type)"]
        
        tsk_image_info["tsk_image_info\n(obj_id, type, size, etc.)"]
        tsk_vs_info["tsk_vs_info\n(obj_id, offset, block_size)"]
        tsk_fs_info["tsk_fs_info\n(obj_id, fs_type, block_size)"]
        tsk_files["tsk_files\n(obj_id, name, size, etc.)"]
        blackboard_artifacts["blackboard_artifacts\n(artifact_id, obj_id)"]
    end
    
    tsk_objects --> tsk_image_info
    tsk_objects --> tsk_vs_info
    tsk_objects --> tsk_fs_info
    tsk_objects --> tsk_files
    tsk_objects --> blackboard_artifacts
```

Sources:
- [tsk/auto/db_sqlite.cpp:230-487]()
- [tsk/auto/tsk_db.h:129-145]()

## Java API Layer

The Java API provides an object-oriented interface to the C/C++ core functionality and adds additional features such as case management and artifact analysis.

### SleuthkitJNI and Native Bridge

`SleuthkitJNI` declares all native methods as `private static native` and loads the shared library via `LibraryUtils.loadSleuthkitJNI()` in a static initializer [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:68-70](). Each Java native method corresponds to a C function in `dataModel_SleuthkitJNI.cpp` following the JNI naming convention `Java_org_sleuthkit_datamodel_SleuthkitJNI_<methodName>`.

Native pointers (`TSK_IMG_INFO *`, `TSK_FS_INFO *`, etc.) are passed as `jlong` between layers. Type safety is enforced in the C++ layer by checking the `tag` field of each struct before use (e.g., `castImgInfo`, `castFsInfo`, `castJniFileHandle` in [bindings/java/jni/dataModel_SleuthkitJNI.cpp:116-213]()).

**JNI call flow diagram** — method names shown are the actual symbols in source:

```mermaid
graph LR
    subgraph "Java (SleuthkitJNI.java)"
        J1["openImage()"]
        J2["initAddImgNatPassword()"]
        J3["runAddImgNat()"]
        J4["finishAddImgNat()"]
        J5["readImg() / readFs()"]
    end

    subgraph "C++ (dataModel_SleuthkitJNI.cpp)"
        N1["Java_..._openImgNat()"]
        N2["Java_..._initAddImgNatPassword()"]
        N3["Java_..._runAddImgNat()"]
        N4["Java_..._finishAddImgNat()"]
        N5["Java_..._readImgNat() / readFsNat()"]
    end

    subgraph "C++ Core"
        TSK1["tsk_img_open()"]
        TSK2["TskAutoDbJava::openImage()"]
        TSK3["TskAutoDbJava::run()"]
        TSK4["TskAutoDbJava::finishAddImage()"]
        TSK5["tsk_img_read() / tsk_fs_read()"]
    end

    J1 --> N1 --> TSK1
    J2 --> N2 --> TSK2
    J3 --> N3 --> TSK3
    J4 --> N4 --> TSK4
    J5 --> N5 --> TSK5
```

The `HandleCache` inner class in `SleuthkitJNI` maintains per-case maps of image handles, file system handles, and open file handles, keyed by a string `caseDbIdentifier` [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:82-358](). This prevents leaks and enables safe multi-case operation.

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-120]()
- [bindings/java/jni/dataModel_SleuthkitJNI.cpp:11-213]()
- [bindings/java/jni/dataModel_SleuthkitJNI.h:1-232]()

### SleuthkitCase and Database Management

`SleuthkitCase` is created via `SleuthkitCase.newCase()` or `SleuthkitCase.openCase()` (static factory methods). The private constructor sets up a `ConnectionPool` (either `SQLiteConnections` or `PostgreSQLConnections`), then calls `init()` [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466]().

The `init()` method performs all one-time setup: it initializes enum lookup tables in the database, loads the parent-child `hasChildrenBitSetMap`, and instantiates every manager object. Callers access managers through `SleuthkitCase` getter methods (e.g., `getBlackboard()`, `getTimelineManager()`).

**`SleuthkitCase` object structure and init() wiring:**

```mermaid
graph TD
    SC["SleuthkitCase"]

    subgraph "Connection Layer"
        POOL["ConnectionPool (SQLiteConnections | PostgreSQLConnections)"]
        LOCK["ReentrantReadWriteLock (rwLock)"]
    end

    subgraph "Service Managers (instantiated in init())"
        BB["Blackboard"]
        FM["FileManager"]
        CM["CommunicationsManager"]
        TM["TimelineManager"]
        TGM["TaggingManager"]
        SM["ScoringManager"]
        OAR["OsAccountRealmManager"]
        OAM["OsAccountManager"]
        HM["HostManager"]
        PM["PersonManager"]
        HAM["HostAddressManager"]
        DAM["CaseDbAccessManager"]
    end

    subgraph "Caches"
        BS["hasChildrenBitSetMap (SparseBitSet per range)"]
        FC["frequentlyUsedContentMap"]
        RDM["rootDirectoryMap"]
    end

    SC --> POOL
    SC --> LOCK
    SC --> BB
    SC --> FM
    SC --> CM
    SC --> TM
    SC --> TGM
    SC --> SM
    SC --> OAR
    SC --> OAM
    SC --> HM
    SC --> PM
    SC --> HAM
    SC --> DAM
    SC --> BS
    SC --> FC
    SC --> RDM
```

`SleuthkitCase` also holds a `SleuthkitJNI.CaseDbHandle caseHandle` field and a `String caseHandleIdentifier` that is passed to `SleuthkitJNI` methods to route calls to the correct native handle cache [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:209-211]().

The `Blackboard` object is used to post `BlackboardArtifact` results and is covered in detail on page [3.2](). The `TimelineManager` is covered on page [3.3]().

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:199-466]()
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:566-694]()

### Content Hierarchy

The content hierarchy represents the structure of forensic data, with all types inheriting from the `Content` interface.

```mermaid
graph TD
    Content["Content Interface"]
    AbstractContent["AbstractContent"]
    
    Content --> AbstractContent
    
    AbstractContent --> Image["Image"]
    AbstractContent --> VolumeSystem["VolumeSystem"]
    AbstractContent --> Volume["Volume"]
    AbstractContent --> FileSystem["FileSystem"]
    AbstractContent --> AbstractFile["AbstractFile"]
    AbstractContent --> Report["Report"]
    
    AbstractFile --> FsContent["FsContent"]
    AbstractFile --> LayoutFile["LayoutFile"]
    AbstractFile --> DerivedFile["DerivedFile"]
    AbstractFile --> VirtualDirectory["VirtualDirectory"]
    AbstractFile --> LocalFile["LocalFile"]
    
    FsContent --> File["File"]
    FsContent --> Directory["Directory"]
    FsContent --> SlackFile["SlackFile"]
```

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/Content.java:19-64]()
- [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:19-52]()
- [bindings/java/src/org/sleuthkit/datamodel/Image.java:19-40]()
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java:19-37]()
- [bindings/java/src/org/sleuthkit/datamodel/Volume.java:19-35]()

## Data Flow Architecture

This section describes the data flow from disk image to analysis results.

### Image Processing Pipeline

Adding a disk image to a case is the primary end-to-end operation in TSK. Two paths exist:

- **Simple path** — `SleuthkitJNI.CaseDbHandle.addImageInfo()`: calls `initializeAddImgPasswordNat`, `runOpenAndAddImgNat`, `finishAddImgNat` in sequence [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-459]().
- **Multi-step path** — `SleuthkitJNI.CaseDbHandle.AddImageProcess.run()`: allows the caller to cancel mid-flight; used by Autopsy [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:566-592]().

**End-to-end image ingestion flow** — showing actual method names at each layer:

```mermaid
flowchart TD
    subgraph "Java: AddImageProcess.run()"
        J1["addImageToDatabase() → Image object in DB"]
        J2["initAddImgNatPassword() → tskAutoDbPointer jlong"]
        J3["runAddImgNat(tskAutoDbPointer, deviceId, imageHandle, ...)"]
        J4["finishAddImgNat(tskAutoDbPointer) → imageId"]
        J5["TskCaseDbBridge.finish() → flush remaining files"]
    end

    subgraph "JNI: dataModel_SleuthkitJNI.cpp"
        N1["Java_..._initAddImgNatPassword → new TskAutoDbJava(dbHelper)"]
        N2["Java_..._runAddImgNat → TskAutoDbJava::run(imgHandle)"]
        N3["Java_..._finishAddImgNat → TskAutoDbJava::finishAddImage()"]
    end

    subgraph "C++: TskAutoDb (auto_db.cpp)"
        C1["filterVs() → TskDb::addVsInfo()"]
        C2["filterVol() → TskDb::addVolumeInfo()"]
        C3["filterFs() → TskDb::addFsInfo()"]
        C4["processFile() → TskDb::addFsFile()"]
        C5["addUnallocatedBlocksToDb()"]
    end

    subgraph "C++: TskDb / TskDbSqlite (db_sqlite.cpp)"
        D1["addImageInfo() / addImageName()"]
        D2["addVsInfo() / addVolumeInfo()"]
        D3["addFsInfo()"]
        D4["addFsFile() / addFile()"]
    end

    J1 --> J2 --> J3 --> J4 --> J5
    J2 --> N1
    J3 --> N2
    J4 --> N3

    N1 --> C1
    N2 --> C2
    N2 --> C3
    N2 --> C4
    N2 --> C5

    C1 --> D2
    C2 --> D2
    C3 --> D3
    C4 --> D4
    J1 --> D1
```

During the C++ walk, `TskAutoDb` overrides the `TskAuto` callbacks (`filterVs`, `filterVol`, `filterFs`, `filterPool`, `filterPoolVol`, `processFile`). Each callback writes the discovered structure to the database immediately via `TskDb`. For the Java-backed path (`TskAutoDbJava`), these callbacks instead call back into `TskCaseDbBridge` over JNI.

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-641]()
- [tsk/auto/auto_db.cpp:142-307]()
- [tsk/auto/auto_db.cpp:311-545]()
- [tsk/auto/tsk_case_db.h:33-97]()

### File System Access in Java

The `Content` interface declares `read(byte[] buf, long offset, long len)` [bindings/java/src/org/sleuthkit/datamodel/Content.java:33-48](). Each concrete subclass delegates to an appropriate `SleuthkitJNI` native method.

| Java class | `read()` delegates to |
|---|---|
| `Image` | `SleuthkitJNI.readImg(imageHandle, buf, offset, len)` |
| `FileSystem` | `SleuthkitJNI.readFs(fsHandle, buf, offset, len)` |
| `AbstractFile` / `FsContent` | `SleuthkitJNI.readFile(fileHandle, buf, offset, len)` |

`Image.getImageHandle()` lazily opens the native image via `SleuthkitJNI.openImage(paths, ssize, skCase)` and caches the returned `jlong` [bindings/java/src/org/sleuthkit/datamodel/Image.java:122-136](). `FileSystem.getFileSystemHandle()` does the same via `SleuthkitJNI.openFs(imgHandle, offset, skCase)` [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java:99-112]().

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/Content.java:33-48]()
- [bindings/java/src/org/sleuthkit/datamodel/Image.java:122-170]()
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java:76-112]()

## Cross-Layer Communication

Java holds native pointers as `long` (mapped to `jlong` in JNI). The `HandleCache` in `SleuthkitJNI` keeps live sets of these handles per case so that:
- Stale handles are never passed to C++ (validation happens in `castImgInfo`, `castFsInfo`, etc.)
- All handles are released in the correct order when a case closes

**Handle ownership diagram** — actual field names and types shown:

```mermaid
graph TD
    subgraph "Java objects"
        SC["SleuthkitCase\n(caseHandle: CaseDbHandle)\n(caseHandleIdentifier: String)"]
        IMG["Image\n(imageHandle: long)"]
        FS_J["FileSystem\n(filesystemHandle: long)"]
    end

    subgraph "SleuthkitJNI.HandleCache (static)"
        HC["caseHandlesCache: Map(String, CaseHandles)"]
        IHC["CaseHandles.imageHandleCache: Map(String, Long)"]
        FHC["CaseHandles.fsHandleCache: Map(Long, Map(Long, Long))"]
        FLC["CaseHandles.fileHandleCache: Set(Long)"]
    end

    subgraph "Native (C++) structs"
        TSK_IMG["TSK_IMG_INFO*  (tag=TSK_IMG_INFO_TAG)"]
        TSK_FS["TSK_FS_INFO*   (tag=TSK_FS_INFO_TAG)"]
        TSK_FILE["TSK_JNI_FILEHANDLE* (tag=TSK_JNI_FILEHANDLE_TAG)"]
    end

    SC -->|"caseHandleIdentifier"| HC
    HC --> IHC
    HC --> FHC
    HC --> FLC

    IMG -->|"imageHandle (jlong)"| TSK_IMG
    FS_J -->|"filesystemHandle (jlong)"| TSK_FS
    FLC -->|"fileHandle (jlong)"| TSK_FILE
```

When a case closes, `SleuthkitJNI.CaseDbHandle.free()` acquires the write lock on `tskLock` and calls `HandleCache.closeHandlesAndClearCache()`, which closes file handles first, then file system handles, then image handles in dependency order [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:304-357]().

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/Image.java:122-136]()
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java:99-112]()
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:82-357]()
- [bindings/java/jni/dataModel_SleuthkitJNI.cpp:116-213]()

## Thread Safety and Concurrency

| Mechanism | Location | Purpose |
|---|---|---|
| `tskLock` (`ReadWriteLock`) | `SleuthkitJNI` static field | Guards all TSK native calls; write lock taken only in `CaseDbHandle.free()` |
| `cacheLock` (synchronized object) | `SleuthkitJNI.HandleCache` | Serializes access to `caseHandlesCache` maps |
| `rwLock` (`ReentrantReadWriteLock`) | `SleuthkitCase` field | Adds a Java-level read/write lock over SQLite for single-user cases |
| `ConnectionPool` / c3p0 | `SleuthkitCase.connections` | Pools JDBC connections for SQLite and PostgreSQL |
| `childrenBitSetLock` (`ReentrantLock`) + `childrenBitSetInitLatch` | `SleuthkitCase` | Serializes initialization and updates of `hasChildrenBitSetMap` |
| `CaseDbTransaction` | `SleuthkitCase` inner class | Wraps JDBC transactions; `commit()` / `rollback()` used by all mutating operations |

Pool file systems (APFS) are explicitly single-threaded: `poolFsList` tracks which file system handles are inside a pool, and `SleuthkitJNI` acquires a write lock rather than read lock when reading those [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:110-116]().

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:57-64]()
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:199-245]()
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:706-717]()

## Summary

The Sleuth Kit's architecture follows a layered design with clear separation of concerns:

1. **Core C/C++ Library** - Provides low-level forensic capabilities
2. **JNI Bridge** - Connects Java code to the native library
3. **Java API** - Offers an object-oriented interface and additional functionality
4. **Application Layer** - Builds end-user applications using the APIs

This architecture enables flexibility and extensibility, allowing developers to create custom applications while leveraging TSK's powerful forensic capabilities.

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:109-265]()
- [tsk/auto/auto_db.cpp:35-80]()
- [tsk/auto/tsk_db.h:30-48]()

---

# Page: Database and Case Management

# Database and Case Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/jni/dataModel_SleuthkitJNI.cpp](bindings/java/jni/dataModel_SleuthkitJNI.cpp)
- [bindings/java/jni/dataModel_SleuthkitJNI.h](bindings/java/jni/dataModel_SleuthkitJNI.h)
- [bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java](bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java)
- [bindings/java/src/org/sleuthkit/datamodel/Host.java](bindings/java/src/org/sleuthkit/datamodel/Host.java)
- [bindings/java/src/org/sleuthkit/datamodel/HostAddress.java](bindings/java/src/org/sleuthkit/datamodel/HostAddress.java)
- [bindings/java/src/org/sleuthkit/datamodel/HostAddressManager.java](bindings/java/src/org/sleuthkit/datamodel/HostAddressManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/HostManager.java](bindings/java/src/org/sleuthkit/datamodel/HostManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccount.java](bindings/java/src/org/sleuthkit/datamodel/OsAccount.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountInstance.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountInstance.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealm.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountRealm.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/Person.java](bindings/java/src/org/sleuthkit/datamodel/Person.java)
- [bindings/java/src/org/sleuthkit/datamodel/PersonManager.java](bindings/java/src/org/sleuthkit/datamodel/PersonManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/ScoreChange.java](bindings/java/src/org/sleuthkit/datamodel/ScoreChange.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskCaseDbBridge.java](bindings/java/src/org/sleuthkit/datamodel/TskCaseDbBridge.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskEvent.java](bindings/java/src/org/sleuthkit/datamodel/TskEvent.java)
- [bindings/java/src/org/sleuthkit/datamodel/WindowsAccountUtils.java](bindings/java/src/org/sleuthkit/datamodel/WindowsAccountUtils.java)
- [bindings/java/test/org/sleuthkit/datamodel/OsAccountTest.java](bindings/java/test/org/sleuthkit/datamodel/OsAccountTest.java)
- [tsk/auto/auto_db.cpp](tsk/auto/auto_db.cpp)
- [tsk/auto/case_db.cpp](tsk/auto/case_db.cpp)
- [tsk/auto/db_sqlite.cpp](tsk/auto/db_sqlite.cpp)
- [tsk/auto/tsk_case_db.h](tsk/auto/tsk_case_db.h)
- [tsk/auto/tsk_db.cpp](tsk/auto/tsk_db.cpp)
- [tsk/auto/tsk_db.h](tsk/auto/tsk_db.h)
- [tsk/auto/tsk_db_sqlite.h](tsk/auto/tsk_db_sqlite.h)

</details>



## Purpose and Scope

This page describes the relational database used to persist all case data in the Sleuth Kit Java API, and the Java classes that manage it. It covers `SleuthkitCase` as the entry point, the SQLite and PostgreSQL backends, schema creation via `CaseDatabaseFactory`, the `tsk_objects` object hierarchy, connection pooling, and transaction management.

For information on how native C++ image-processing results are fed into the Java case database during ingest, see [JNI Bridge and Native Interface](#2.2). For the content object model that the database supports, see [Content and File Model](#3.1). For the blackboard and artifact tables, see [Blackboard and Artifacts System](#3.2).

---

## SleuthkitCase: Central Case Class

`SleuthkitCase` ([bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java]()) is the single point of access for all case database operations. It owns:

- The JDBC `ConnectionPool` (SQLite or PostgreSQL)
- The `SleuthkitJNI.CaseDbHandle` (identifies the case to the native handle cache)
- A `ReentrantReadWriteLock` for SQLite serialization
- A Guava `EventBus` for post-commit notifications
- Singleton instances of all subsystem managers

**Figure 1: SleuthkitCase composition — manager ownership**

```mermaid
classDiagram
    class SleuthkitCase {
        -ConnectionPool connections
        -DbType dbType
        -CaseDbHandle caseHandle
        -ReentrantReadWriteLock rwLock
        -EventBus eventBus
        +newCase(dbPath) SleuthkitCase
        +openCase(dbPath) SleuthkitCase
        +beginTransaction() CaseDbTransaction
        +getConnection() CaseDbConnection
    }
    class Blackboard
    class CommunicationsManager
    class TimelineManager
    class FileManager
    class TaggingManager
    class ScoringManager
    class OsAccountManager
    class OsAccountRealmManager
    class HostManager
    class PersonManager
    class HostAddressManager
    class CaseDbAccessManager

    SleuthkitCase --> Blackboard
    SleuthkitCase --> CommunicationsManager
    SleuthkitCase --> TimelineManager
    SleuthkitCase --> FileManager
    SleuthkitCase --> TaggingManager
    SleuthkitCase --> ScoringManager
    SleuthkitCase --> OsAccountManager
    SleuthkitCase --> OsAccountRealmManager
    SleuthkitCase --> HostManager
    SleuthkitCase --> PersonManager
    SleuthkitCase --> HostAddressManager
    SleuthkitCase --> CaseDbAccessManager
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:199-258]()

---

## Database Backends

`SleuthkitCase` supports two backends, selected by `TskData.DbType`:

| Backend | `DbType` Constant | Connection Class | Pooling |
|---|---|---|---|
| SQLite | `SQLITE` | `SQLiteConnections` | Single connection per case |
| PostgreSQL | `POSTGRESQL` | `PostgreSQLConnections` | c3p0 `ComboPooledDataSource` |

**Figure 2: Connection pool class hierarchy**

```mermaid
classDiagram
    class ConnectionPool {
        <<interface>>
        +getConnection() CaseDbConnection
    }
    class SQLiteConnections {
        -SQLiteDataSource dataSource
        -boolean useWAL
        +getConnection() CaseDbConnection
    }
    class PostgreSQLConnections {
        -ComboPooledDataSource connectionPool
        +getConnection() CaseDbConnection
    }
    class CaseDbConnection {
        -Connection connection
        -Map preparedStatementMap
        +getPreparedStatement(sql) PreparedStatement
        +executeQuery(stmt, sql) ResultSet
        +executeUpdate(stmt) void
        +commit() void
        +rollback() void
    }

    ConnectionPool <|.. SQLiteConnections
    ConnectionPool <|.. PostgreSQLConnections
    ConnectionPool --> CaseDbConnection
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:199-210](), [bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java:46-72]()

### SQLite Backend

`SQLiteConnections` wraps a `SQLiteDataSource`. It optionally enables Write-Ahead Logging when the `useWAL` constructor parameter is `true`; WAL is only appropriate when all clients share a local filesystem.

Because SQLite does not support concurrent writes, `SleuthkitCase` layers a `ReentrantReadWriteLock` (`rwLock`) on top of SQLite's own locking. All write operations acquire the lock via `acquireSingleUserCaseWriteLock()` and release via `releaseSingleUserCaseWriteLock()`. Reads similarly use `acquireSingleUserCaseReadLock()`.

An optional `LockResources` file lock prevents two processes from opening the same SQLite case simultaneously.

### PostgreSQL Backend

`PostgreSQLConnections` creates a c3p0 `ComboPooledDataSource` using host, port, username, and password from `CaseDbConnectionInfo`. Three SSL connection URL modes are defined in `CaseDatabaseFactory`:

| Constant | SSL Mode |
|---|---|
| `SSL_NONVERIFY_URL` | Encrypted; does not verify server certificate |
| `SSL_VERIFY_DEFAULT_URL` | Verifies server certificate via JRE default truststore |
| `getCustomPostrgesSslVerificationUrl(className)` | Custom `WrappedFactory` subclass for validation |

`SleuthkitCase.tryConnect(CaseDbConnectionInfo)` (static) tests connectivity and maps `SQLException` SQL state codes to human-readable diagnostics before a case is opened.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:121-371](), [bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java:44-72]()

---

## Case Lifecycle: newCase and openCase

`SleuthkitCase` is not instantiated directly. Callers use the static factory methods:

- `SleuthkitCase.newCase(String dbPath)` — SQLite
- `SleuthkitCase.newCase(String caseName, CaseDbConnectionInfo info)` — PostgreSQL
- `SleuthkitCase.openCase(String dbPath)` — SQLite
- `SleuthkitCase.openCase(String databaseName, CaseDbConnectionInfo info, String caseDirPath)` — PostgreSQL

**Figure 3: Case creation and opening flow**

```mermaid
sequenceDiagram
    participant Caller
    participant SleuthkitCase
    participant CaseDatabaseFactory
    participant SleuthkitJNI

    Caller->>SleuthkitCase: "newCase(dbPath)"
    SleuthkitCase->>CaseDatabaseFactory: "new CaseDatabaseFactory(dbPath)"
    SleuthkitCase->>CaseDatabaseFactory: "createCaseDatabase()"
    CaseDatabaseFactory->>CaseDatabaseFactory: "createDatabase()"
    CaseDatabaseFactory->>CaseDatabaseFactory: "initializeSchema()"
    SleuthkitCase->>SleuthkitJNI: "newCaseDb(path)"
    SleuthkitJNI-->>SleuthkitCase: "CaseDbHandle"
    SleuthkitCase->>SleuthkitCase: "new SleuthkitCase(dbPath, handle, ...)"
    SleuthkitCase->>SleuthkitCase: "init()"

    Caller->>SleuthkitCase: "openCase(dbPath)"
    SleuthkitCase->>SleuthkitJNI: "openCaseDb(path)"
    SleuthkitJNI-->>SleuthkitCase: "CaseDbHandle"
    SleuthkitCase->>SleuthkitCase: "new SleuthkitCase(dbPath, handle, ...)"
    SleuthkitCase->>SleuthkitCase: "init()"
    Note over SleuthkitCase: "updateDatabaseSchema() applies migrations"
```

### init()

`init()` is called by both private constructors [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466](). Its responsibilities, in order:

1. **`updateDatabaseSchema(null)`** — applies pending schema migrations if the on-disk schema version is older than `CURRENT_DB_SCHEMA_VERSION`.
2. **Lookup table seeding** — inserts rows for `IngestModuleType`, `IngestJobStatusType`, `BlackboardArtifact.ReviewStatus`, `TskData.EncodingType`, and `TskData.CollectedStatus` (using `ON CONFLICT DO NOTHING` for PostgreSQL, catching `SQLException` and checking count for SQLite).
3. **`initNextArtifactId(connection)`** — reads `MAX(artifact_id)` from `blackboard_artifacts`; initializes `nextArtifactId` to `Long.MIN_VALUE` if the table is empty.
4. **`populateHasChildrenMap(true)`** — asynchronously queries `tsk_objects` for all distinct `par_obj_id` values and populates a `Map<Long, SparseBitSet>` for O(1) `getHasChildren()` lookups.
5. **`updateExaminers(connection)`** — upserts the current OS login name into `tsk_examiners`.
6. **`initDBSchemaCreationVersion(connection)`** — reads `CREATION_SCHEMA_MAJOR_VERSION` and `CREATION_SCHEMA_MINOR_VERSION` from `tsk_db_info_extended`.
7. **Manager instantiation** — creates all manager objects listed in Figure 1.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466]()

---

## Schema Creation: CaseDatabaseFactory

`CaseDatabaseFactory` ([bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java]()) handles DDL for both backends using two helper hierarchies:

- **`DbCreationHelper`**: `SQLiteDbCreationHelper` (creates the `.db` file) vs. `PostgreSQLDbCreationHelper` (creates the server-side database)
- **`SQLHelper`**: `SQLiteHelper` vs. `PostgreSQLHelper` — abstracts type differences like primary key syntax and `BIGINT` vs `INTEGER`.

`createCaseDatabase()` calls `createDatabase()` then `initializeSchema()`. `initializeSchema()` runs all DDL in this order:

| Method | Tables Created |
|---|---|
| `addDbInfo()` | `tsk_db_info`, `tsk_db_info_extended` |
| `createTskObjects()` | `tsk_objects` |
| `createHostTables()` | `tsk_hosts`, `tsk_persons`, host address tables |
| `createAccountTables()` | `tsk_os_accounts`, `tsk_os_account_realms`, `tsk_os_account_attributes`, etc. |
| `createFileTables()` | `tsk_image_info`, `tsk_image_names`, `tsk_vs_info`, `tsk_vs_parts`, `tsk_pool_info`, `data_source_info`, `tsk_fs_info`, `file_collection_status_types`, `tsk_files`, `tsk_files_path`, `tsk_files_derived`, `tsk_files_derived_method`, `tsk_file_layout` |
| `createArtifactTables()` | `blackboard_artifacts`, `blackboard_artifact_types`, `review_statuses` |
| `createAnalysisResultsTables()` | `tsk_analysis_results`, `tsk_score_rules` |
| `createTagTables()` | `tsk_tag_sets`, `tag_names`, `content_tags`, `blackboard_artifact_tags` |
| `createIngestTables()` | `ingest_module_types`, `ingest_job_status_types`, `ingest_modules`, `ingest_jobs`, `ingest_job_modules` |
| `createEventTables()` | `tsk_event_types`, `tsk_event_descriptions`, `tsk_events` |
| `createAttributeTables()` | `blackboard_attribute_types`, `blackboard_attributes`, `file_encoding_types` |
| `createAccountInstancesAndArtifacts()` | `account_types`, `accounts`, `account_relationships`, `tsk_examiners`, `reports` |

The schema version is recorded in `tsk_db_info_extended` as five key-value pairs:

| Key | Content |
|---|---|
| `TSK_VERSION` | Integer Sleuth Kit library version |
| `SCHEMA_MAJOR_VERSION` | Current major schema version |
| `SCHEMA_MINOR_VERSION` | Current minor schema version |
| `CREATION_SCHEMA_MAJOR_VERSION` | Major version at creation time |
| `CREATION_SCHEMA_MINOR_VERSION` | Minor version at creation time |

The Java-side target: `SleuthkitCase.CURRENT_DB_SCHEMA_VERSION = new CaseDbSchemaVersionNumber(9, 6)`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java:105-193](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:114-116]()

---

## The tsk_objects Table and Object Hierarchy

`tsk_objects` is the spine of the entire schema. Every persistent entity — images, volume systems, volumes, file systems, files, artifacts, reports — has exactly one row here. Parent-child relationships are expressed via `par_obj_id`, forming a tree.

```sql
CREATE TABLE tsk_objects (
    obj_id     INTEGER PRIMARY KEY,
    par_obj_id INTEGER,
    type       INTEGER NOT NULL,
    UNIQUE (obj_id),
    FOREIGN KEY (par_obj_id) REFERENCES tsk_objects(obj_id) ON DELETE CASCADE
)
```

The `type` column maps to `TSK_DB_OBJECT_TYPE_ENUM` (C++) / `TskData.ObjectType` (Java):

| Integer | Java Constant | Meaning |
|---|---|---|
| 0 | `ObjectType.IMG` | Disk image |
| 1 | `ObjectType.VS` | Volume system |
| 2 | `ObjectType.VOL` | Volume / partition |
| 3 | `ObjectType.FS` | File system |
| 4 | `ObjectType.ABSTRACTFILE` | File or directory |
| 5 | `ObjectType.ARTIFACT` | Blackboard artifact |
| 6 | `ObjectType.REPORT` | Report |
| 7 | `ObjectType.POOL` | Storage pool |

**Figure 4: tsk_objects parent-child hierarchy and per-type tables**

```mermaid
graph TD
    IMG["tsk_image_info\n(type=IMG)"]
    VS["tsk_vs_info\n(type=VS)"]
    VOL["tsk_vs_parts\n(type=VOL)"]
    FS["tsk_fs_info\n(type=FS)"]
    FILE["tsk_files\n(type=ABSTRACTFILE)"]
    ART["blackboard_artifacts\n(type=ARTIFACT)"]
    POOL["tsk_pool_info\n(type=POOL)"]
    VS2["tsk_vs_info\n(pool virtual VS)"]
    DS["data_source_info\n(linked to image or local)"]

    IMG --> VS
    VS --> VOL
    VOL --> FS
    FS --> FILE
    FILE --> FILE
    FILE --> ART
    IMG --> FS
    IMG --> POOL
    POOL --> VS2
    VS2 --> VOL
    IMG --> DS
```

**Figure 5: Cross-table FK relationships anchored to tsk_objects**

```mermaid
erDiagram
    tsk_objects {
        INTEGER obj_id
        INTEGER par_obj_id
        INTEGER type
    }
    tsk_image_info {
        INTEGER obj_id
        INTEGER type
        INTEGER ssize
        INTEGER size
    }
    tsk_fs_info {
        INTEGER obj_id
        INTEGER data_source_obj_id
        INTEGER fs_type
    }
    tsk_files {
        INTEGER obj_id
        INTEGER fs_obj_id
        INTEGER data_source_obj_id
        TEXT name
    }
    blackboard_artifacts {
        INTEGER artifact_id
        INTEGER obj_id
        INTEGER artifact_obj_id
        INTEGER data_source_obj_id
    }
    data_source_info {
        INTEGER obj_id
        TEXT device_id
        INTEGER host_id
    }

    tsk_objects ||--o{ tsk_objects : "par_obj_id"
    tsk_objects ||--o| tsk_image_info : "obj_id"
    tsk_objects ||--o| tsk_fs_info : "obj_id"
    tsk_objects ||--o{ tsk_files : "obj_id"
    tsk_objects ||--o{ blackboard_artifacts : "obj_id"
    tsk_objects ||--o| data_source_info : "obj_id"
```

`ON DELETE CASCADE` means deleting any object recursively removes all its descendants.

### hasChildren In-Memory Cache

`SleuthkitCase` avoids repeated queries for "does this object have children?" by maintaining `hasChildrenBitSetMap` — a `Map<Long, SparseBitSet>`. Object IDs are split across multiple `SparseBitSet` instances (one per `Integer.MAX_VALUE` range) to handle very large ID spaces. Access is guarded by `childrenBitSetLock` (a `ReentrantLock`) and a `CountDownLatch` (`childrenBitSetInitLatch`) that blocks callers until the async population completes.

- `getHasChildren(Content)` — reads from the bitset
- `setHasChildren(Long objId)` — sets a bit when a new child is added
- `populateHasChildrenMap(boolean async)` — queries `SELECT DISTINCT par_obj_id FROM tsk_objects` at case open

Sources: [tsk/auto/tsk_db.h:38-62](), [tsk/auto/db_sqlite.cpp:289-294](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:229-233](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:505-568](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:948-1009]()

---

## Transaction Management

**Figure 6: CaseDbTransaction lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Active : "beginTransaction()"
    Active --> Committed : "CaseDbTransaction.commit()"
    Active --> RolledBack : "CaseDbTransaction.rollback()"
    Committed --> EventsFired : "fire TskEvent objects"
    EventsFired --> [*]
    RolledBack --> [*]
```

`beginTransaction()` in `SleuthkitCase` calls `connections.getConnection()`, sets `autoCommit = false`, and wraps the connection in a `CaseDbTransaction`. 

`CaseDbTransaction` accumulates lists of added/updated domain objects (hosts, OS accounts, etc.) during the transaction. On `commit()`:
1. Calls `connection.commit()`
2. Iterates deferred event lists and posts each to the `EventBus` via `fireTSKEvent()`

On `rollback()`, calls `connection.rollback()` only — no events are fired.

For SQLite cases, code that writes to the database must hold `rwLock.writeLock()` (via `acquireSingleUserCaseWriteLock()`). Read operations hold `rwLock.readLock()`. PostgreSQL uses its own server-side transaction isolation and does not use `rwLock`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:241-242](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java:97-124](), [bindings/java/src/org/sleuthkit/datamodel/HostManager.java:65-77]()

---

## C++ Database Abstraction Layer

The C++ side of the codebase has a parallel database abstraction used during standalone (non-JNI) image ingest.

**Figure 7: C++ database class hierarchy and relationship to TskAutoDb**

```mermaid
classDiagram
    class TskDb {
        <<abstract>>
        +addObject(type, parObjId, objId) uint8_t
        +addImageInfo(...) uint8_t
        +addVsInfo(vsInfo, imgId, vsId) uint8_t
        +addFsInfo(fsInfo, parObjId, fsId) uint8_t
        +addFile(...) uint8_t
        +isDbOpen() bool
    }
    class TskDbSqlite {
        -sqlite3 m_db
        -sqlite3_stmt m_insertObjectPreparedStmt
        +open(createNew) int
        +close() int
        +initialize() int
        +createIndexes() int
        +addObject(type, parObjId, objId) uint8_t
    }
    class TskAutoDb {
        -TskDb m_db
        -int64_t m_curImgId
        -int64_t m_curVsId
        -int64_t m_curVolId
        -int64_t m_curFsId
        +openImage(...) uint8_t
        +filterVs(vs_info) TSK_FILTER_ENUM
        +filterVol(vs_part) TSK_FILTER_ENUM
        +filterPool(pool_info) TSK_FILTER_ENUM
        +filterFs(fs_info) TSK_FILTER_ENUM
        +processFile(fs_file, path) TSK_RETVAL_ENUM
        +addImageDetails(deviceId) uint8_t
    }

    TskDb <|-- TskDbSqlite
    TskAutoDb --> TskDb : "m_db"
```

`TskDb` ([tsk/auto/tsk_db.h]()) defines the abstract write interface. `TskDbSqlite` ([tsk/auto/db_sqlite.cpp](), [tsk/auto/tsk_db_sqlite.h]()) implements it for SQLite, creating the schema via `TskDbSqlite::initialize()` with the same table structure created by `CaseDatabaseFactory`. `TskAutoDb` ([tsk/auto/tsk_case_db.h](), [tsk/auto/auto_db.cpp]()) uses a `TskDb*` pointer to write image, volume, file system, and file data.

> **Important:** When used through the JNI path (the standard Autopsy/Java usage), the C++ code does **not** write to a real `TskDb`. Instead, `TskAutoDbJava` (a `TskAutoDb` subclass) calls back into the Java `TskCaseDbBridge` object over JNI, which writes to the Java-managed `SleuthkitCase` database. See [JNI Bridge and Native Interface](#2.2) for this path.

**Schema version note:** The C++ defines `TSK_SCHEMA_VER 8`, `TSK_SCHEMA_MINOR_VER 4` ([tsk/auto/tsk_db.h:33-34]()), which is older than the current Java-side version 9.6. When the Java layer opens a C++-created database, `updateDatabaseSchema()` applies the remaining migrations.

Sources: [tsk/auto/tsk_db.h:33-48](), [tsk/auto/tsk_db_sqlite.h:1-55](), [tsk/auto/tsk_case_db.h:33-65](), [tsk/auto/auto_db.cpp:36-80](), [tsk/auto/db_sqlite.cpp:196-499]()

---

## SQLite PRAGMAs (C++ initialization path)

`TskDbSqlite::initialize()` sets these pragmas before creating any tables:

| PRAGMA | Value | Purpose |
|---|---|---|
| `synchronous` | `OFF` | Faster bulk ingest; no crash recovery needed |
| `read_uncommitted` | `True` | Permit reads during active write transaction |
| `encoding` | `UTF-8` | Unicode text storage |
| `page_size` | `4096` | Page cache alignment |
| `foreign_keys` | `ON` | Enforce referential integrity |
| `SQLITE_FCNTL_CHUNK_SIZE` | 1 MB | Pre-allocate space in 1 MB chunks |

The Java `SQLiteConnections` path independently sets WAL mode if `useWAL = true`.

Sources: [tsk/auto/db_sqlite.cpp:196-244]()

---

## Core Database Indexes

Both `CaseDatabaseFactory` and `TskDbSqlite::createIndexes()` create these indexes:

| Index Name | Table | Column(s) |
|---|---|---|
| `parObjId` | `tsk_objects` | `par_obj_id` |
| `layout_objID` | `tsk_file_layout` | `obj_id` |
| `artifact_objID` | `blackboard_artifacts` | `obj_id` |
| `artifact_artifact_objID` | `blackboard_artifacts` | `artifact_obj_id` |
| `artifact_typeID` | `blackboard_artifacts` | `artifact_type_id` |
| `attrsArtifactID` | `blackboard_attributes` | `artifact_id` |
| `mime_type` | `tsk_files` | `dir_type, mime_type, type` |
| `file_extension` | `tsk_files` | `extension` |
| `relationships_account1` | `account_relationships` | `account1_id` |
| `relationships_account2` | `account_relationships` | `account2_id` |
| `relationships_relationship_source_obj_id` | `account_relationships` | `relationship_source_obj_id` |
| `relationships_date_time` | `account_relationships` | `date_time` |
| `relationships_relationship_type` | `account_relationships` | `relationship_type` |
| `relationships_data_source_obj_id` | `account_relationships` | `data_source_obj_id` |
| `events_time` | `tsk_events` | `time` |
| `events_type` | `tsk_events` | `event_type_id` |
| `events_data_source_obj_id` | `tsk_events` | `data_source_obj_id` |
| `events_file_obj_id` | `tsk_events` | `file_obj_id` |
| `events_artifact_id` | `tsk_events` | `artifact_id` |

Sources: [tsk/auto/db_sqlite.cpp:505-545](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:169-188]()

---

## Event Bus

`SleuthkitCase` embeds a Guava `EventBus` instance (`"SleuthkitCase-EventBus"`). External listeners register with `registerForEvents(Object)` and deregister with `unregisterForEvents(Object)`. Internal code posts events with `fireTSKEvent(Object event)`.

Events are fired **after** `CaseDbTransaction.commit()` returns successfully. Event types are defined in `TskEvent`:

| Event Class | Trigger |
|---|---|
| `TskEvent.HostsUpdatedTskEvent` | Host created or modified |
| `TskEvent.HostsDeletedTskEvent` | Host deleted |
| `TskEvent.PersonsAddedTskEvent` | Person created |
| `TskEvent.OsAccountsUpdatedTskEvent` | OS account created or modified |
| `TimelineManager.TimelineEventAddedEvent` | Timeline event added |

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:258-270](), [bindings/java/src/org/sleuthkit/datamodel/TskEvent.java:1-60]()

---

# Page: JNI Bridge and Native Interface

# JNI Bridge and Native Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/jni/auto_db_java.cpp](bindings/java/jni/auto_db_java.cpp)
- [bindings/java/jni/auto_db_java.h](bindings/java/jni/auto_db_java.h)
- [bindings/java/jni/dataModel_SleuthkitJNI.cpp](bindings/java/jni/dataModel_SleuthkitJNI.cpp)
- [bindings/java/jni/dataModel_SleuthkitJNI.h](bindings/java/jni/dataModel_SleuthkitJNI.h)
- [bindings/java/src/org/sleuthkit/datamodel/AddDataSourceCallbacks.java](bindings/java/src/org/sleuthkit/datamodel/AddDataSourceCallbacks.java)
- [bindings/java/src/org/sleuthkit/datamodel/CaseDbAccessManager.java](bindings/java/src/org/sleuthkit/datamodel/CaseDbAccessManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/DefaultAddDataSourceCallbacks.java](bindings/java/src/org/sleuthkit/datamodel/DefaultAddDataSourceCallbacks.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java)
- [tsk/auto/auto_db.cpp](tsk/auto/auto_db.cpp)
- [tsk/auto/case_db.cpp](tsk/auto/case_db.cpp)
- [tsk/auto/db_sqlite.cpp](tsk/auto/db_sqlite.cpp)
- [tsk/auto/tsk_case_db.h](tsk/auto/tsk_case_db.h)
- [tsk/auto/tsk_db.cpp](tsk/auto/tsk_db.cpp)
- [tsk/auto/tsk_db.h](tsk/auto/tsk_db.h)
- [tsk/auto/tsk_db_sqlite.h](tsk/auto/tsk_db_sqlite.h)

</details>



## Purpose and Scope

This page describes the JNI layer that connects the Java data model API to the native C++ libtsk library. It covers the Java-side entry point (`SleuthkitJNI`), the C++ JNI implementation (`dataModel_SleuthkitJNI.cpp`), the JNI-specific automation class (`TskAutoDbJava`), and the Java callback bridge (`TskCaseDbBridge`) that routes C++ discoveries into the case database.

For details on the case database itself and how results are stored, see [Database and Case Management](#2.1). For the underlying C++ automation framework that `TskAutoDbJava` extends, see [Automation Framework](#4.4).

---

## Architecture Overview

The JNI bridge connects three tiers. Java code calls static native methods declared on `SleuthkitJNI`. Those calls are dispatched through JNI into `dataModel_SleuthkitJNI.cpp`. During image ingest, the C++ side drives analysis using `TskAutoDbJava`, which calls back into Java via the `TskCaseDbBridge` object to write results into the case database.

**Diagram: JNI Layer Components**

```mermaid
flowchart TD
    A["SleuthkitCase (Java)"] -->|"creates AddImageProcess"| B["SleuthkitJNI.CaseDbHandle"]
    B -->|"initAddImgNatPassword()"| C["dataModel_SleuthkitJNI.cpp"]
    C -->|"new TskAutoDbJava()"| D["TskAutoDbJava (C++)"]
    D -->|"TskAuto image walk"| E["libtsk C++ Core"]
    D -->|"JNI CallLongMethod / CallVoidMethod"| F["TskCaseDbBridge (Java)"]
    F -->|"JDBC writes"| G["SleuthkitCase DB (SQLite / PostgreSQL)"]
    F -->|"onFilesAdded()"| H["AddDataSourceCallbacks"]
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-722](), [bindings/java/jni/dataModel_SleuthkitJNI.cpp:1-100](), [bindings/java/jni/auto_db_java.cpp:1-135](), [bindings/java/src/org/sleuthkit/datamodel/AddDataSourceCallbacks.java:1-33]()

---

## Native Library Loading

`SleuthkitJNI` has a static initializer that loads the native library:

```
static {
    LibraryUtils.loadSleuthkitJNI();
}
```

This is executed once when the class is first referenced. After it succeeds, all `native` methods declared on `SleuthkitJNI` are bound to their C++ implementations in the shared library.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:67-70]()

---

## SleuthkitJNI — Java Entry Point

`SleuthkitJNI` is a utility class (non-instantiable) in `org.sleuthkit.datamodel`. It has two primary responsibilities:

1. Declaring all `native` method signatures so Java code can call into C++.
2. Maintaining a per-case cache of open native handles.

### Handle Caching

The static inner class `HandleCache` stores all open native handles keyed by a string case identifier. Each case gets its own `CaseHandles` instance.

**Diagram: HandleCache structure**

```mermaid
classDiagram
    class HandleCache {
        +Map cacheLock
        +Map~String,CaseHandles~ caseHandlesCache
        +List~Long~ poolFileHandles
        +createCaseHandleCache(caseIdentifier)
        +getCaseHandles(caseIdentifier)
        +removeCaseHandlesCache(caseIdentifier)
        +addFileHandle(caseIdentifier, fileHandle, fsHandle)
        +removeFileHandle(fileHandle, skCase)
        +isValidFileHandle(fileHandle)
        +closeHandlesAndClearCache(caseIdentifier)
    }
    class CaseHandles {
        +Map~String,Long~ imageHandleCache
        +Map~Long,Map~ fsHandleCache
        +Set~Long~ fileHandleCache
        +Map~Long,List~ fileSystemToFileHandles
        +Map~Long,Map~ poolHandleCache
        +List~Long~ poolImgCache
        +List~Long~ poolFsList
    }
    HandleCache --> CaseHandles
```

The `tskLock` read-write lock in `SleuthkitJNI` protects all native TSK data structures. Any thread entering C++ code acquires the read lock; `CaseDbHandle.free()` acquires the write lock to close all handles safely.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:82-357]()

### CaseDbHandle

`SleuthkitJNI.CaseDbHandle` is the Java object that represents an open case at the native level. It does not hold a pointer itself; instead it holds a `caseDbIdentifier` string used to look up the `CaseHandles` map.

| Method | Purpose |
|---|---|
| `CaseDbHandle(String databaseName)` | Single-user (SQLite) case |
| `CaseDbHandle(String databaseName, CaseDbConnectionInfo info)` | Multi-user (PostgreSQL) case |
| `free()` | Closes all cached handles and removes the case from cache |
| `addImageInfo(...)` | One-shot image add (creates `TskCaseDbBridge`, calls native, returns image object ID) |
| `initAddImageProcess(...)` | Returns an `AddImageProcess` for step-by-step control |

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:364-722]()

### AddImageProcess

`CaseDbHandle.AddImageProcess` manages a cancellable, multi-step image ingestion. Its key fields and methods:

| Field / Method | Role |
|---|---|
| `tskAutoDbPointer` (volatile `long`) | Pointer to the native `TskAutoDbJava` object |
| `dbHelper` (`TskCaseDbBridge`) | Java-side callback target |
| `run(deviceId, image, sectorSize, callbacks)` | Starts ingestion; blocks until complete |
| `stop()` | Sets `isCanceled`, calls `stopAddImgNat(tskAutoDbPointer)` |
| `finishAddImageProcess()` | Calls `dbHelper.finish()`, then `finishAddImgNat()` to free the pointer |
| `currentDirectory()` | Calls `getCurDirNat(tskAutoDbPointer)` for progress reporting |

The `run()` method sequence is:

```mermaid
sequenceDiagram
    participant Java as "AddImageProcess (Java)"
    participant JNI as "dataModel_SleuthkitJNI.cpp"
    participant Cpp as "TskAutoDbJava (C++)"
    participant Bridge as "TskCaseDbBridge (Java)"

    Java->>JNI: "initAddImgNatPassword(dbHelper, tz, flags, password)"
    JNI->>Cpp: "new TskAutoDbJava(); initializeJni(env, dbHelper)"
    JNI-->>Java: "tskAutoDbPointer (jlong)"
    Java->>JNI: "runAddImgNat(ptr, deviceId, imageHandle, imgId, tz, writerPath)"
    JNI->>Cpp: "TskAutoDbJava::startAddImage()"
    loop "For each image structure"
        Cpp->>Bridge: "addImageInfo() / addVsInfo() / addFile() / ..."
        Bridge-->>Cpp: "object ID (jlong)"
    end
    Java->>JNI: "finishAddImgNat(ptr)"
    JNI->>Cpp: "delete TskAutoDbJava"
    JNI-->>Java: "image object ID"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:488-720]()

---

## dataModel_SleuthkitJNI.cpp — JNI Implementation

This file contains every C++ function that Java invokes through JNI. The functions follow the JNI naming convention: `Java_<fully_qualified_class_with_underscores>_<methodName>`.

### JNI Method Naming

All methods are prefixed `Java_org_sleuthkit_datamodel_SleuthkitJNI_`. Examples from the header:

| Java method name | C++ symbol |
|---|---|
| `initAddImgNatPassword` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_initAddImgNatPassword` |
| `runAddImgNat` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_runAddImgNat` |
| `finishAddImgNat` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_finishAddImgNat` |
| `openImgNat` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_openImgNat` |
| `openFsNat` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_openFsNat` |
| `readFileNat` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_readFileNat` |
| `hashDbOpenNat` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_hashDbOpenNat` |
| `hashDbLookup` | `Java_org_sleuthkit_datamodel_SleuthkitJNI_hashDbLookup` |

Sources: [bindings/java/jni/dataModel_SleuthkitJNI.h:1-500]()

### Pointer Validation

`jlong` values are passed between Java and C++ as opaque handles. Every JNI function that accepts a pointer casts and validates it using tag-checking helpers before use:

| Helper | Type validated |
|---|---|
| `castImgInfo(env, ptr)` | `TSK_IMG_INFO` (checks `tag == TSK_IMG_INFO_TAG`) |
| `castVsInfo(env, ptr)` | `TSK_VS_INFO` |
| `castVsPartInfo(env, ptr)` | `TSK_VS_PART_INFO` |
| `castPoolInfo(env, ptr)` | `TSK_POOL_INFO` |
| `castFsInfo(env, ptr)` | `TSK_FS_INFO` |
| `castFsFile(env, ptr)` | `TSK_FS_FILE` |
| `castJniFileHandle(env, ptr)` | `TSK_JNI_FILEHANDLE` |

If the tag is wrong or the parent handle is no longer open, the helper calls `setThrowTskCoreError(env, ...)` and returns null. The JNI function then exits, and the exception is delivered to Java after the native call returns.

The `TSK_JNI_FILEHANDLE` struct bundles `TSK_FS_FILE*` and `TSK_FS_ATTR*` together to support multiple attributes (e.g., alternate data streams) for the same file without opening the file handle multiple times.

Sources: [bindings/java/jni/dataModel_SleuthkitJNI.cpp:44-213]()

### Exception Propagation

Two helpers map C++ errors to Java exceptions:

- `setThrowTskCoreError(env, msg)` — throws `org.sleuthkit.datamodel.TskCoreException`
- `setThrowTskDataError(env, msg)` — throws `org.sleuthkit.datamodel.TskDataException`

These set a pending exception on the JNI environment. The actual throw happens when control returns to Java.

Sources: [bindings/java/jni/dataModel_SleuthkitJNI.cpp:62-96]()

### Image Ingest Entry Points

The two main ingest entry points in `dataModel_SleuthkitJNI.cpp`:

- **`initializeAddImgPasswordNat`** — Used by the simple `addImageInfo()` path. Allocates a `TskAutoDbJava`, calls `initializeJni()`, and returns the pointer as a `jlong`. Accepts a password for decrypting images.
- **`initAddImgNatPassword`** — Used by `AddImageProcess.run()`. Same allocation pattern but the image is pre-opened by the Java layer before calling `runAddImgNat`.

Both paths ultimately return the pointer to `TskAutoDbJava` as a `jlong` which Java stores as `tskAutoDbPointer`.

Sources: [bindings/java/jni/dataModel_SleuthkitJNI.cpp:700-900](), [bindings/java/jni/dataModel_SleuthkitJNI.h:174-232]()

---

## TskAutoDbJava — C++ Automation Class for Java

`TskAutoDbJava` (declared in `auto_db_java.h`, implemented in `auto_db_java.cpp`) extends `TskAuto`. Where `TskAutoDb` writes directly to a C++ `TskDb` object (SQLite), `TskAutoDbJava` calls back into Java via JNI, letting the Java `TskCaseDbBridge` do the database writes.

**Diagram: TskAutoDbJava class relationships**

```mermaid
classDiagram
    class TskAuto {
        +openImage()
        +filterVs()
        +filterVol()
        +filterFs()
        +processFile()
    }
    class TskAutoDbJava {
        -JNIEnv m_jniEnv
        -jobject m_javaDbObj
        -jclass m_callbackClass
        -jmethodID m_addImageMethodID
        -jmethodID m_addVolumeSystemMethodID
        -jmethodID m_addVolumeMethodID
        -jmethodID m_addPoolMethodID
        -jmethodID m_addFileSystemMethodID
        -jmethodID m_addFileMethodID
        -jmethodID m_addLayoutFileMethodID
        -jmethodID m_addLayoutFileRangeMethodID
        -jmethodID m_addUnallocParentMethodID
        +initializeJni(JNIEnv, jobject)
        +filterVs()
        +filterVol()
        +filterPool()
        +filterFs()
        +processFile()
        +addImageInfo()
        +addVsInfo()
        +addVolumeInfo()
        +addFsInfo()
        +addFile()
        +addLayoutFile()
        +addLayoutFileRange()
    }
    class TskAutoDb {
        -TskDb m_db
        +filterVs()
        +filterFs()
        +processFile()
    }
    TskAuto <|-- TskAutoDbJava
    TskAuto <|-- TskAutoDb
```

Sources: [bindings/java/jni/auto_db_java.h:38-200](), [bindings/java/jni/auto_db_java.cpp:33-135]()

### initializeJni

`initializeJni(JNIEnv* jniEnv, jobject jobj)` is called once after the object is constructed. It:

1. Stores the `JNIEnv*` and creates a global reference to the `TskCaseDbBridge` Java object.
2. Calls `FindClass("org/sleuthkit/datamodel/TskCaseDbBridge")` and caches the class as a global reference.
3. Calls `GetMethodID` for each callback method and stores the result in `m_*MethodID` fields.

If any `GetMethodID` call returns null (method not found), `initializeJni` returns `TSK_ERR` and the native ingest setup fails.

Sources: [bindings/java/jni/auto_db_java.cpp:71-133]()

### Callback Methods

Each `filter*` and `process*` override in `TskAutoDbJava` collects the C++ struct fields, converts them to JNI types (`jstring`, `jlong`, etc.), and invokes the corresponding Java method via `CallLongMethod` or `CallVoidMethod`.

| C++ method | Java method called on `TskCaseDbBridge` | Data passed |
|---|---|---|
| `addImageInfo` | `addImageInfo` | type, ssize, timezone, size, md5, sha1, sha256, deviceId, collectionDetails, image paths |
| `addVsInfo` | `addVsInfo` | parent obj ID, vs type, offset, block size |
| `addVolumeInfo` | `addVolume` | parent obj ID, addr, start, length, desc, flags |
| `addPoolInfoAndVS` | `addPool` then `addVsInfo` | parent obj ID, pool type |
| `addFsInfo` | `addFileSystem` | parent obj ID, img offset, fs type, block size, block count, root inum, first inum, last inum |
| `addFile` (via `processFile`) | `addFile` | ~25 fields including name, size, timestamps, flags, meta type, parent path |
| `addUnallocFsBlockFilesParent` | `addUnallocFsBlockFilesParent` | fs obj ID, name |
| `addLayoutFile` | `addLayoutFile` | parent obj ID, fs obj ID, data source obj ID, type, name, size |
| `addLayoutFileRange` | `addLayoutFileRange` | file obj ID, byte start, byte length, sequence |

Each callback returns a `jlong` object ID that `TskAutoDbJava` stores as `m_curImgId`, `m_curVsId`, `m_curFsId`, `m_curFileId`, etc. These IDs are used as parent references for subsequent objects.

Sources: [bindings/java/jni/auto_db_java.cpp:185-600]()

### Object Caching

`TskAutoDbJava` caches discovered objects in `m_savedObjects` (a `vector<TSK_DB_OBJECT>`) via `saveObjectInfo(objId, parObjId, type)`. This cache is used when computing unallocated space at the end of ingest: the saved file system and volume information is traversed to identify gaps and create layout file records.

Sources: [bindings/java/jni/auto_db_java.cpp:142-168]()

---

## TskCaseDbBridge — Java-Side Database Helper

`TskCaseDbBridge` is the Java object passed to `TskAutoDbJava.initializeJni()`. It receives callbacks from C++ during image ingest and translates them into database writes via `SleuthkitCase`.

It is constructed by the Java layer (in `CaseDbHandle.addImageInfo` and `AddImageProcess.run`) before calling any native ingest method:

```java
TskCaseDbBridge dbHelper = new TskCaseDbBridge(skCase, addDataSourceCallbacks, host);
```

At end-of-ingest, `dbHelper.finish()` is called to flush any remaining batched file records and trigger the `AddDataSourceCallbacks`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-460](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:566-641]()

### AddDataSourceCallbacks

`AddDataSourceCallbacks` is an interface with a single method:

```java
void onFilesAdded(List<Long> fileObjectIds);
```

`TskCaseDbBridge` invokes this callback after batches of files are committed to the database, delivering their object IDs to the caller (typically an ingest framework that needs to begin processing newly discovered files). The default no-op implementation is `DefaultAddDataSourceCallbacks`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/AddDataSourceCallbacks.java:1-33](), [bindings/java/src/org/sleuthkit/datamodel/DefaultAddDataSourceCallbacks.java:1-31]()

---

## End-to-End Data Flow: Image Ingest

**Diagram: Full ingest sequence from Java to native and back**

```mermaid
sequenceDiagram
    participant SC as "SleuthkitCase"
    participant AIP as "AddImageProcess"
    participant JNI as "dataModel_SleuthkitJNI.cpp"
    participant TADJ as "TskAutoDbJava"
    participant TCDB as "TskCaseDbBridge"
    participant DB as "Case DB"

    SC->>AIP: "run(deviceId, image, sectorSize, callbacks)"
    AIP->>TCDB: "new TskCaseDbBridge(skCase, callbacks, host)"
    AIP->>JNI: "initAddImgNatPassword(dbHelper, tz, flags, password)"
    JNI->>TADJ: "new TskAutoDbJava()"
    JNI->>TADJ: "initializeJni(env, TskCaseDbBridge)"
    Note over TADJ: "Caches jmethodIDs for all addXxx methods"
    JNI-->>AIP: "tskAutoDbPointer"
    AIP->>JNI: "runAddImgNat(ptr, deviceId, imageHandle, imgId, tz, writerPath)"
    JNI->>TADJ: "startAddImage(img_info, deviceId)"
    TADJ->>TCDB: "addImageInfo(...) -> imgObjId"
    TCDB->>DB: "INSERT tsk_objects, tsk_image_info, data_source_info"
    TADJ->>TCDB: "addVsInfo(...) -> vsObjId"
    TADJ->>TCDB: "addVolume(...) -> volObjId"
    TADJ->>TCDB: "addFileSystem(...) -> fsObjId"
    loop "per file"
        TADJ->>TCDB: "addFile(...) -> fileObjId"
        TCDB->>DB: "INSERT tsk_objects, tsk_files"
    end
    Note over TCDB: "Periodic flush: onFilesAdded(batch)"
    AIP->>TCDB: "finish() — flush remaining files"
    AIP->>JNI: "finishAddImgNat(ptr)"
    JNI->>TADJ: "delete TskAutoDbJava"
    JNI-->>AIP: "image object ID"
    AIP->>SC: "addDataSourceToHasChildrenMap()"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-641](), [bindings/java/jni/auto_db_java.cpp:185-330]()

---

## Content Reading via JNI

In addition to ingest, the JNI layer provides data-reading operations for already-ingested content. These are used by the Java content model (see [Content and File Model](#3.1)) when reading file bytes.

**Diagram: Content read path**

```mermaid
flowchart LR
    A["AbstractFile.read()"] -->|"SleuthkitJNI.readFile()"| B["openFileNat (JNI)"]
    B -->|"TSK_JNI_FILEHANDLE"| C["tsk_fs_file_read()"]
    C --> D["TSK_FS_INFO / TSK_IMG_INFO"]
    D --> E["Image data bytes"]
    E -->|"jbyteArray"| A
```

The relevant JNI methods for reading:

| Java method | C++ function | Reads from |
|---|---|---|
| `openFileNat` | `Java_...openFileNat` | Opens `TSK_FS_FILE` + `TSK_FS_ATTR` |
| `readFileNat` | `Java_...readFileNat` | `tsk_fs_file_read_type()` |
| `readImgNat` | `Java_...readImgNat` | `tsk_img_read()` |
| `readFsNat` | `Java_...readFsNat` | `tsk_fs_read()` |
| `readVsNat` | `Java_...readVsNat` | `tsk_vs_read_block()` |
| `closeFileNat` | `Java_...closeFileNat` | Closes `TSK_FS_FILE`, removes from `fileHandleCache` |

Sources: [bindings/java/jni/dataModel_SleuthkitJNI.h:290-344](), [bindings/java/jni/dataModel_SleuthkitJNI.cpp:1100-1400]()

---

## Summary of Key Files

| File | Language | Role |
|---|---|---|
| `bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java` | Java | Declares native methods; `CaseDbHandle`, `AddImageProcess`, `HandleCache` |
| `bindings/java/jni/dataModel_SleuthkitJNI.h` | C++ header | Auto-generated JNI function declarations |
| `bindings/java/jni/dataModel_SleuthkitJNI.cpp` | C++ | JNI function implementations; handle validation; exception dispatch |
| `bindings/java/jni/auto_db_java.h` | C++ header | `TskAutoDbJava` class declaration |
| `bindings/java/jni/auto_db_java.cpp` | C++ | `TskAutoDbJava` implementation; JNI callbacks into `TskCaseDbBridge` |
| `bindings/java/src/org/sleuthkit/datamodel/AddDataSourceCallbacks.java` | Java | Interface for file-added notifications |
| `bindings/java/src/org/sleuthkit/datamodel/DefaultAddDataSourceCallbacks.java` | Java | No-op implementation of `AddDataSourceCallbacks` |

---

# Page: Java API

# Java API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/jni/dataModel_SleuthkitJNI.cpp](bindings/java/jni/dataModel_SleuthkitJNI.cpp)
- [bindings/java/jni/dataModel_SleuthkitJNI.h](bindings/java/jni/dataModel_SleuthkitJNI.h)
- [bindings/java/nbproject/project.properties](bindings/java/nbproject/project.properties)
- [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java](bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java)
- [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java](bindings/java/src/org/sleuthkit/datamodel/Blackboard.java)
- [bindings/java/src/org/sleuthkit/datamodel/Content.java](bindings/java/src/org/sleuthkit/datamodel/Content.java)
- [bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java](bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/DataSource.java](bindings/java/src/org/sleuthkit/datamodel/DataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java](bindings/java/src/org/sleuthkit/datamodel/FileSystem.java)
- [bindings/java/src/org/sleuthkit/datamodel/Image.java](bindings/java/src/org/sleuthkit/datamodel/Image.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java](bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/Report.java](bindings/java/src/org/sleuthkit/datamodel/Report.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java)
- [bindings/java/src/org/sleuthkit/datamodel/Volume.java](bindings/java/src/org/sleuthkit/datamodel/Volume.java)
- [bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java](bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [tsk/auto/auto_db.cpp](tsk/auto/auto_db.cpp)
- [tsk/auto/case_db.cpp](tsk/auto/case_db.cpp)
- [tsk/auto/db_sqlite.cpp](tsk/auto/db_sqlite.cpp)
- [tsk/auto/tsk_case_db.h](tsk/auto/tsk_case_db.h)
- [tsk/auto/tsk_db.cpp](tsk/auto/tsk_db.cpp)
- [tsk/auto/tsk_db.h](tsk/auto/tsk_db.h)
- [tsk/auto/tsk_db_sqlite.h](tsk/auto/tsk_db_sqlite.h)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)

</details>



The Java API provides object-oriented interfaces to The Sleuth Kit's (TSK) core C/C++ functionality. All Java classes live in the package `org.sleuthkit.datamodel`, located under `bindings/java/src/`. The API is distributed as a JAR file and requires a companion native shared library (loaded at startup via `LibraryUtils`). This page is an overview and index; detailed documentation for each subsystem appears on the sub-pages listed in the [API Areas](#api-areas) section.

For information about the underlying C/C++ core library, see page 4 (Core C/C++ Components). For the JNI bridge that connects this layer to native code, see page 2.2 (JNI Bridge and Native Interface).

## Architecture Overview

The Java API is the top layer of TSK's three-tier architecture. It provides object-oriented abstractions that map to the underlying C/C++ libraries through JNI bindings. `SleuthkitCase` is the central class; all manager objects are owned by it and retrieved via getter methods.

**Java API layer diagram — mapping package structure to key classes**

```mermaid
flowchart TB
    subgraph "org.sleuthkit.datamodel"
        LU["LibraryUtils\n(static initializer)"]
        JNI["SleuthkitJNI\n(JNI bridge)"]
        SC["SleuthkitCase\n(case database)"]
        subgraph "Content Model"
            CO["Content (interface)"]
            AC["AbstractContent"]
            IMG["Image"]
            FS["FileSystem"]
            AF["AbstractFile"]
        end
        subgraph "Manager Classes"
            BB["Blackboard"]
            TM["TimelineManager"]
            CM["CommunicationsManager"]
            TG["TaggingManager"]
            SM["ScoringManager"]
            OAM["OsAccountManager"]
            HM["HostManager"]
        end
    end

    subgraph "Native Layer"
        TSK["libtsk / dataModel_SleuthkitJNI.cpp"]
    end

    LU -->|"System.loadLibrary"| JNI
    SC -->|"init()"| BB
    SC -->|"init()"| TM
    SC -->|"init()"| CM
    SC -->|"init()"| TG
    SC -->|"init()"| SM
    SC -->|"init()"| OAM
    SC -->|"init()"| HM
    SC --> JNI
    AC --> JNI
    JNI --> TSK
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:68-70](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466](), [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:34-105](), [tsk/auto/tsk_case_db.h:1-55]()

## Key Components

### LibraryUtils

`LibraryUtils` ([bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:34-105]()) is a utility class responsible for locating and loading the native shared libraries that the Java API requires. The loading happens automatically via a `static` block in `SleuthkitJNI`:

```java
// SleuthkitJNI.java static initializer
static {
    LibraryUtils.loadSleuthkitJNI();
}
```

`LibraryUtils` searches for libraries with platform-specific extensions (`.so`, `.dylib`, `.dll`, `.jnilib`) as defined in `LibraryUtils.EXTS`. It first checks a custom temp directory set by the `tsk.tmpdir` system property, falling back to `java.io.tmpdir`. The enum `LibraryUtils.Lib` lists each library that may need to be loaded (e.g., `TSK_JNI`, `ZLIB`, `LIBEWF`).

Sources: [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:34-105](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:68-70]()

### SleuthkitCase

`SleuthkitCase` ([bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:110-466]()) is the primary entry point and central hub of the Java API. It is constructed only through static factory methods — never directly via `new`. It represents a case database (SQLite or PostgreSQL) and owns all manager objects.

**`SleuthkitCase` ownership and factory methods**

```mermaid
classDiagram
    class SleuthkitCase {
        -ConnectionPool connections
        -SleuthkitJNI.CaseDbHandle caseHandle
        -Blackboard blackboard
        -TimelineManager timelineMgr
        -CommunicationsManager communicationsMgr
        -FileManager fileManager
        -TaggingManager taggingMgr
        -ScoringManager scoringManager
        -OsAccountManager osAccountManager
        -OsAccountRealmManager osAccountRealmManager
        -HostManager hostManager
        -PersonManager personManager
        -HostAddressManager hostAddressManager
        +newCase(String dbPath) SleuthkitCase
        +newCase(String dbName, CaseDbConnectionInfo info, String caseDirPath) SleuthkitCase
        +openCase(String dbPath) SleuthkitCase
        +openCase(String dbName, CaseDbConnectionInfo info, String caseDirPath) SleuthkitCase
        +getBlackboard() Blackboard
        +getTimelineManager() TimelineManager
        +getCommunicationsManager() CommunicationsManager
        +getFileManager() FileManager
        +getTaggingManager() TaggingManager
        +getScoringManager() ScoringManager
        +getOsAccountManager() OsAccountManager
        +getHostManager() HostManager
        +beginTransaction() CaseDbTransaction
    }
```

The `init()` method ([bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:438-466]()) is called from both private constructors. It updates the database schema, populates lookup caches, and instantiates all manager objects.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:109-466]()

### SleuthkitJNI

`SleuthkitJNI` ([bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-722]()) is the bridge between Java and the native C/C++ libraries. All native method declarations use the `Nat` suffix naming convention (e.g., `openImgNat`, `readImgNat`). Its inner class `CaseDbHandle` wraps a per-case native handle and manages the `AddImageProcess` workflow.

**`SleuthkitJNI` native handle cache structure**

```mermaid
flowchart LR
    SleuthkitJNI -->|"static block"| HandleCache
    subgraph HandleCache["HandleCache (static)"]
        CC["caseHandlesCache\nMap<String, CaseHandles>"]
        subgraph CaseHandles
            IHC["imageHandleCache\nMap<String, Long>"]
            FHC["fsHandleCache\nMap<Long, Map<Long,Long>>"]
            FILHC["fileHandleCache\nSet<Long>"]
            PHC["poolHandleCache\nMap<Long, Map<Long,Long>>"]
        end
    end
    HandleCache -->|"JNI calls"| NativeLib["dataModel_SleuthkitJNI.cpp"]
```

Key responsibilities:
- Image handle lifecycle: `openImage()`, `closeImg()`
- File system handle lifecycle: `openFs()`, `closeFs()`
- File reading: `readFile()`, `readImg()`
- Hash database operations: `hashDbLookup()`, `hashDbAddEntry()`

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-358](), [bindings/java/jni/dataModel_SleuthkitJNI.cpp:1-140](), [bindings/java/jni/dataModel_SleuthkitJNI.h:1-220]()

## Content Model

The Java API provides a hierarchical object model for forensic content, centered around the `Content` interface. Every object in the database — images, volumes, file systems, files, and artifacts — implements `Content`. Full details are covered in page 3.1 (Content and File Model).

**Content hierarchy — class names map directly to `org.sleuthkit.datamodel` types**

```mermaid
classDiagram
    class Content {
        <<interface>>
        +read(byte[], long, long) int
        +getSize() long
        +getName() String
        +getChildren() List~Content~
        +getParent() Content
        +getUniquePath() String
    }

    class AbstractContent {
        +getId() long
        +getSleuthkitCase() SleuthkitCase
        +hasChildren() boolean
        +getChildrenCount() int
    }

    Content <|.. AbstractContent
    AbstractContent <|-- Image
    AbstractContent <|-- VolumeSystem
    AbstractContent <|-- Volume
    AbstractContent <|-- Pool
    AbstractContent <|-- FileSystem
    AbstractContent <|-- AbstractFile
    AbstractContent <|-- BlackboardArtifact

    class AbstractFile {
        +getMd5Hash() String
        +getMIMEType() String
        +getMetaAddr() long
        +getAttrType() TSK_FS_ATTR_TYPE_ENUM
    }

    AbstractFile <|-- FsContent
    AbstractFile <|-- LayoutFile
    AbstractFile <|-- VirtualDirectory
    AbstractFile <|-- LocalFile
    AbstractFile <|-- DerivedFile

    class FsContent {
        +getFileSystem() FileSystem
    }

    FsContent <|-- File
    FsContent <|-- Directory
    FsContent <|-- SlackFile
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/Content.java:33-65](), [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:42-85](), [bindings/java/src/org/sleuthkit/datamodel/Image.java:39-113](), [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java:36-70]()

## Working with the Java API

### Opening or Creating a Case

`SleuthkitCase` is instantiated only through static factory methods. The constructors are private.

| Method | Description |
|--------|-------------|
| `SleuthkitCase.newCase(String dbPath)` | Create a new SQLite case at the given path |
| `SleuthkitCase.newCase(String dbName, CaseDbConnectionInfo, String caseDirPath)` | Create a new PostgreSQL case |
| `SleuthkitCase.openCase(String dbPath)` | Open an existing SQLite case |
| `SleuthkitCase.openCase(String dbName, CaseDbConnectionInfo, String caseDirPath)` | Open an existing PostgreSQL case |
| `SleuthkitCase.tryConnect(CaseDbConnectionInfo)` | Test a PostgreSQL connection without opening a case |

After calling a factory method, `init()` runs automatically and initializes all manager objects.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:394-466]()

### Adding a Disk Image

Adding a disk image is a multi-step process managed through `SleuthkitJNI.CaseDbHandle.AddImageProcess`. The typical flow:

1. Obtain an `AddImageProcess` via `SleuthkitCase.makeAddImageProcess()`
2. Call `AddImageProcess.run(deviceId, imageFilePaths, sectorSize)` to begin ingest
3. The C++ layer calls back into `TskCaseDbBridge` / `JniDbHelper` to persist data

The simpler `CaseDbHandle.addImageInfo()` method ([bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-460]()) wraps all three steps internally.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:437-720]()

### Accessing Content Objects

All content retrieval methods are on `SleuthkitCase`. Common patterns:

| Method | Returns |
|--------|---------|
| `getImages()` | `List<Image>` — all disk images in the case |
| `getImageById(long)` | `Image` — single image by object ID |
| `getAbstractFileById(long)` | `AbstractFile` — file by object ID |
| `getFileSystemById(long, Content)` | `FileSystem` — file system by object ID |
| `getContentById(long)` | `Content` — any content object by object ID |

Reading bytes from a content object is done via the `Content.read(byte[] buf, long offset, long len)` method, which is implemented on every concrete type and delegates to JNI for on-disk reads.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:109-700](), [bindings/java/src/org/sleuthkit/datamodel/Content.java:48-55](), [bindings/java/src/org/sleuthkit/datamodel/Image.java:162-170]()

## Building and Deploying

The Java API is built using Apache Ant (`bindings/java/build.xml`). The build depends on `ivy.xml` for third-party JARs and calls `ant compile` followed by `ant dist` to produce `dist/sleuthkit-<VERSION>.jar`. The JNI shared library (`libtsk_jni`) must be built separately from the C++ side (via `./configure --enable-java && make`).

**Build artifact flow**

```mermaid
flowchart TD
    AC["./configure --enable-java"]
    Make["make (C++ layer)"]
    AntCompile["ant compile\n(build.xml)"]
    AntDist["ant dist\n(build.xml)"]
    CoreLibs["libtsk.so / libtsk.dll"]
    JNILib["libtsk_jni.so / libtsk_jni.dll\n(dataModel_SleuthkitJNI.cpp)"]
    JarFile["dist/sleuthkit-VERSION.jar"]

    AC --> Make
    Make --> CoreLibs
    Make --> JNILib
    AntCompile --> AntDist
    AntDist --> JarFile
    JarFile -.->|"LibraryUtils.loadSleuthkitJNI() at runtime"| JNILib
```

At runtime, `LibraryUtils` extracts the native libraries from the JAR's embedded resource path and loads them with `System.load()`. The version string is defined in `build.xml` as the `VERSION` property and is also encoded in `configure.ac`.

Sources: [bindings/java/build.xml:1-222](), [configure.ac:82-90](), [bindings/java/build-unix.xml:1-40](), [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:34-105]()

## API Areas

Each major functional area of the Java API is documented on a dedicated sub-page. All manager objects are retrieved from `SleuthkitCase` getter methods, as shown below.

| Sub-page | Key Classes | `SleuthkitCase` accessor |
|----------|-------------|--------------------------|
| 3.1 Content and File Model | `Content`, `AbstractContent`, `Image`, `FileSystem`, `Volume`, `VolumeSystem`, `AbstractFile`, `FsContent`, `File`, `Directory`, `DerivedFile`, `LayoutFile`, `VirtualDirectory`, `LocalFile`, `SlackFile` | `getImages()`, `getAbstractFileById()`, `getContentById()` |
| 3.2 Blackboard and Artifacts | `Blackboard`, `BlackboardArtifact`, `BlackboardAttribute`, `AnalysisResult`, `DataArtifact` | `getBlackboard()` |
| 3.3 Timeline Management | `TimelineManager`, `TimelineEvent`, `TimelineEventType`, `TimelineFilter` | `getTimelineManager()` |
| 3.4 OS Account and Host Management | `OsAccountManager`, `OsAccountRealmManager`, `HostManager`, `PersonManager`, `HostAddressManager` | `getOsAccountManager()`, `getHostManager()`, `getPersonManager()`, `getHostAddressManager()` |
| 3.5 Communications Analysis | `CommunicationsManager`, `Account`, `AccountFileInstance`, `AccountDeviceInstance` | `getCommunicationsManager()` |
| 3.6 Tagging and Scoring | `TaggingManager`, `ScoringManager`, `ContentTag`, `BlackboardArtifactTag`, `TagName` | `getTaggingManager()`, `getScoringManager()` |

## Key Classes and Interfaces Reference

| Class / Interface | File | Description |
|-------------------|------|-------------|
| `SleuthkitCase` | `SleuthkitCase.java` | Case database entry point; owns all managers |
| `SleuthkitJNI` | `SleuthkitJNI.java` | JNI bridge; manages native handle caches |
| `LibraryUtils` | `LibraryUtils.java` | Loads native shared libraries at startup |
| `Content` | `Content.java` | Interface implemented by all database objects |
| `AbstractContent` | `AbstractContent.java` | Base implementation: `getId()`, `getParent()`, `getUniquePath()` |
| `Image` | `Image.java` | Disk image; wraps `TSK_IMG_INFO` handle |
| `FileSystem` | `FileSystem.java` | File system; wraps `TSK_FS_INFO` handle |
| `AbstractFile` | `AbstractFile.java` | Base for all file types |
| `Blackboard` | `Blackboard.java` | Posts and queries `BlackboardArtifact` objects |
| `CaseDbAccessManager` | `CaseDbAccessManager.java` | Direct SQL access to the case database |
| `TskData` | `TskData.java` | Enumerations mirroring TSK C constants |

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:109-466](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:53-100](), [bindings/java/src/org/sleuthkit/datamodel/Content.java:33-65](), [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:53-82]()

## Data Sources

The API supports multiple data source types, all accessible through the `DataSource` interface:

| Type | Class | Notes |
|------|-------|-------|
| Disk image | `Image` | Backed by `TSK_IMG_INFO`; paths stored in `tsk_image_names` |
| Local files data source | `LocalFilesDataSource` | Logical files added without a disk image |

Both implement `Content`, so they share the same traversal and read APIs.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Image.java:39-113](), [bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java:1-60]()

## Thread Safety

The Java API is designed to be thread-safe for most common operations. The `SleuthkitCase` class uses read/write locks to ensure thread safety when accessing the database. However, some operations, like adding an image, should be performed in a single thread.

Note that the underlying JNI code maintains caches of native handles (for images, file systems, and files) to improve performance. These caches are also thread-safe.

Sources: [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java:235-250](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java:63-70]()

---

# Page: Content and File Model

# Content and File Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/nbproject/project.properties](bindings/java/nbproject/project.properties)
- [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java](bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java)
- [bindings/java/src/org/sleuthkit/datamodel/AbstractFile.java](bindings/java/src/org/sleuthkit/datamodel/AbstractFile.java)
- [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java](bindings/java/src/org/sleuthkit/datamodel/Blackboard.java)
- [bindings/java/src/org/sleuthkit/datamodel/Content.java](bindings/java/src/org/sleuthkit/datamodel/Content.java)
- [bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java](bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/DataSource.java](bindings/java/src/org/sleuthkit/datamodel/DataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/DerivedFile.java](bindings/java/src/org/sleuthkit/datamodel/DerivedFile.java)
- [bindings/java/src/org/sleuthkit/datamodel/Directory.java](bindings/java/src/org/sleuthkit/datamodel/Directory.java)
- [bindings/java/src/org/sleuthkit/datamodel/File.java](bindings/java/src/org/sleuthkit/datamodel/File.java)
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java](bindings/java/src/org/sleuthkit/datamodel/FileSystem.java)
- [bindings/java/src/org/sleuthkit/datamodel/FsContent.java](bindings/java/src/org/sleuthkit/datamodel/FsContent.java)
- [bindings/java/src/org/sleuthkit/datamodel/Image.java](bindings/java/src/org/sleuthkit/datamodel/Image.java)
- [bindings/java/src/org/sleuthkit/datamodel/LayoutFile.java](bindings/java/src/org/sleuthkit/datamodel/LayoutFile.java)
- [bindings/java/src/org/sleuthkit/datamodel/LocalFile.java](bindings/java/src/org/sleuthkit/datamodel/LocalFile.java)
- [bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java](bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/Report.java](bindings/java/src/org/sleuthkit/datamodel/Report.java)
- [bindings/java/src/org/sleuthkit/datamodel/SlackFile.java](bindings/java/src/org/sleuthkit/datamodel/SlackFile.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/SpecialDirectory.java](bindings/java/src/org/sleuthkit/datamodel/SpecialDirectory.java)
- [bindings/java/src/org/sleuthkit/datamodel/VirtualDirectory.java](bindings/java/src/org/sleuthkit/datamodel/VirtualDirectory.java)
- [bindings/java/src/org/sleuthkit/datamodel/Volume.java](bindings/java/src/org/sleuthkit/datamodel/Volume.java)
- [bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java](bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java)

</details>



This page describes the hierarchy of content objects within The Sleuth Kit (TSK) Java bindings, focusing on the class structure that represents files, directories, and other digital forensic artifacts. It covers the core classes and interfaces that model file system objects and explains how different types of content are represented and related to each other.

## Core Content Hierarchy

At the heart of TSK's data model is the `Content` interface, which defines the basic functionality for all objects that can be found in the case database. This interface establishes methods for reading content, traversing parent-child relationships, and interacting with other components of the system.

```mermaid
classDiagram
    class Content {
        <<interface>>
        +read(byte[] buf, long offset, long len)
        +close()
        +getSize()
        +getName()
        +getUniquePath()
        +getId()
        +getParent()
        +getChildren()
        +hasChildren()
        +getDataSource()
    }

    class AbstractContent {
        #SleuthkitCase db
        #long objId
        #String name
        #long parentId
        +getName()
        +getUniquePath()
        +getId()
        +getParent()
        +getChildren()
        +hasChildren()
    }

    class AbstractFile {
        #TskData.TSK_DB_FILES_TYPE_ENUM fileType
        #long size
        #long ctime, crtime, atime, mtime
        #String md5Hash, sha256Hash, sha1Hash
        +getType()
        +getSize()
        +getMd5Hash()
        +getSha256Hash()
        +read(byte[] buf, long offset, long len)
        +getMIMEType()
        +getExtension()
    }

    Content <|.. AbstractContent
    AbstractContent <|-- AbstractFile
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/Content.java:33-151](), [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:42-75](), [bindings/java/src/org/sleuthkit/datamodel/AbstractFile.java:53-245]()

## File Type Hierarchy

The file type hierarchy builds on the `AbstractFile` class to represent different types of files that may be found in a case. This includes file system files, virtual files, and various specialized file types.

```mermaid
classDiagram
    AbstractFile <|-- FsContent
    AbstractFile <|-- SpecialDirectory
    AbstractFile <|-- LayoutFile
    AbstractFile <|-- DerivedFile
    AbstractFile <|-- LocalFile
    
    FsContent <|-- File
    FsContent <|-- Directory
    FsContent <|-- SlackFile
    
    SpecialDirectory <|-- VirtualDirectory
    VirtualDirectory <|-- LocalFilesDataSource
    
    class FsContent {
        #long fileHandle
        #long getFileSystemId()
        #FileSystem getFileSystem()
        #int readInt(byte[] buf, long offset, long len)
    }
    
    class File {
        "File system file"
    }
    
    class Directory {
        "File system directory"
    }
    
    class SlackFile {
        "File slack space"
    }
    
    class LayoutFile {
        "Virtual file from blocks of data"
        -long imageHandle
        +getNumParts()
    }
    
    class DerivedFile {
        "File derived from another"
        -DerivedMethod derivedMethod
        +getDerivedMethod()
    }
    
    class LocalFile {
        "Local file from user's machine"
    }
    
    class VirtualDirectory {
        "Virtual directory container"
        +NAME_UNALLOC
        +NAME_CARVED
    }
    
    class LocalFilesDataSource {
        "Logical files data source"
        -String deviceId
        -String timezone
    }
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/FsContent.java:40-134](), [bindings/java/src/org/sleuthkit/datamodel/File.java:32-87](), [bindings/java/src/org/sleuthkit/datamodel/Directory.java:31-98](), [bindings/java/src/org/sleuthkit/datamodel/LayoutFile.java:44-100](), [bindings/java/src/org/sleuthkit/datamodel/DerivedFile.java:37-120](), [bindings/java/src/org/sleuthkit/datamodel/VirtualDirectory.java:33-86](), [bindings/java/src/org/sleuthkit/datamodel/LocalFile.java:34-82](), [bindings/java/src/org/sleuthkit/datamodel/SlackFile.java:31-90]()

## Data Sources and Containers

Another important branch of the content hierarchy includes objects that store or contain files, such as disk images, volumes, and file systems.

```mermaid
classDiagram
    AbstractContent <|-- Image
    AbstractContent <|-- VolumeSystem
    AbstractContent <|-- Volume
    AbstractContent <|-- FileSystem
    AbstractContent <|-- Report
    
    class Image {
        -long type, ssize
        -String[] paths
        -String deviceId, timezone
        -String md5, sha1, sha256
        +getImageHandle()
        +getVolumeSystems()
        +getVolumes()
        +getFileSystems()
    }
    
    class DataSource {
        <<interface>>
        +getDeviceId()
        +getTimeZone()
        +setDisplayName(String)
        +getContentSize(SleuthkitCase)
    }
    
    class VolumeSystem {
        -long type, imgOffset, blockSize
        -long volumeSystemHandle
        +getVolumeSystemHandle()
        +getType()
        +getVolumes()
    }
    
    class Volume {
        -long addr
        -long startSector
        -long lengthInSectors
        -long flags
        -String desc
        +getAddr()
        +getStart()
        +getLength()
    }
    
    class FileSystem {
        -long imgOffset, blockSize, blockCount
        -long rootInum, firstInum, lastInum
        -TskData.TSK_FS_TYPE_ENUM fsType
        -long filesystemHandle
        +getFileSystemHandle()
        +getRootDirectory()
    }
    
    class Report {
        -String pathAsString
        -Path pathAsPath
        -long createdTime
        -String sourceModuleName
        -String reportName
        +getPath()
        +getSourceModuleName()
    }
    
    Image ..|> DataSource
    VirtualDirectory ..|> DataSource
    LocalFilesDataSource ..|> DataSource
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/Image.java:39-113](), [bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java:28-60](), [bindings/java/src/org/sleuthkit/datamodel/Volume.java:30-60](), [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java:36-70](), [bindings/java/src/org/sleuthkit/datamodel/Report.java:41-82](), [bindings/java/src/org/sleuthkit/datamodel/DataSource.java:25-53]()

## Content Object Properties

Each content object in the model has a set of common properties, inherited from `AbstractContent`, as well as specialized properties appropriate to its type.

### Common Properties for All Content Objects

All objects implementing the `Content` interface share these common properties:

| Property | Description | Access Methods |
|----------|-------------|----------------|
| Object ID | Unique identifier in the case database | `getId()` |
| Name | The name of the object | `getName()` |
| Parent | The parent object in the hierarchy | `getParent()` |
| Children | Child objects of this content | `getChildren()`, `hasChildren()`, `getChildrenCount()` |
| Unique Path | Full path to this object | `getUniquePath()` |
| Data Source | The root data source of this content | `getDataSource()` |

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:68-136]()

### File-Specific Properties

Files in the system have additional properties for metadata:

| Property | Description | Access Methods |
|----------|-------------|----------------|
| File Type | The type of file (FS, VIRTUAL_DIR, etc.) | `getType()` |
| Size | Size of the file in bytes | `getSize()` |
| Timestamps | Created, modified, accessed, changed times | `getCtime()`, `getMtime()`, etc. |
| Metadata | Meta address, flags, etc. | `getMetaAddr()`, `getMetaFlagsAsString()`, etc. |
| File Attributes | Mode, owner, etc. | `getModesAsString()`, `getUid()`, etc. |
| Hashes | MD5, SHA1, SHA256 hashes | `getMd5Hash()`, `getSha1Hash()`, etc. |
| MIME Type | The MIME type of the file | `getMIMEType()` |
| Extension | The file extension | `getNameExtension()` |

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractFile.java:250-590]()

## File Content Access

The content of files can be accessed through the `read()` method, which is defined in the `Content` interface and implemented differently depending on the file type.

```mermaid
flowchart TD
    API["Application calls read()"]
    Check["Check file type and access method"]
    Local["Read from local file"]
    Remote["Read from remote content"]
    Custom["Use custom file reader"]
    Return["Return bytes read"]
    
    API --> Check
    Check -->|"localPathSet=true"| Local
    Check -->|"tryContentProviderStream=true"| Remote
    Check -->|"Otherwise"| Custom
    Local --> Return
    Remote --> Return
    Custom --> Return
```

The general pattern for file access is:

1. The `read()` method is called on a content object with a buffer, offset, and length.
2. For `AbstractFile`, the implementation checks if:
   - The file has a local path set, in which case it reads directly from the file system
   - The file has a content provider stream, in which case it uses that
   - Otherwise, it calls `readInt()` which is implemented by subclasses

3. The implementation varies by content type:
   - `FsContent` reads through TSK's JNI interface from the file system
   - `LayoutFile` uses multiple ranges to read from an image
   - `LocalFile` reads directly from the file system
   - `DerivedFile` also reads from a local path
   - `Image`, `Volume`, and other container types provide their own implementations

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractFile.java:1130-1144](), [bindings/java/src/org/sleuthkit/datamodel/FsContent.java:180-195](), [bindings/java/src/org/sleuthkit/datamodel/LayoutFile.java:156-197](), [bindings/java/src/org/sleuthkit/datamodel/Image.java:162-170]()

## Data Model Traversal and Visitor Pattern

The content model uses the Visitor pattern to traverse and process content objects in a type-safe manner without explicit type checking.

```mermaid
classDiagram
    class SleuthkitVisitableItem {
        <<interface>>
        +accept(SleuthkitItemVisitor~T~) T
    }

    class Content {
        <<interface>>
        +accept(ContentVisitor~T~) T
    }

    class ContentVisitor~T~ {
        <<interface>>
        +visit(Directory) T
        +visit(File) T
        +visit(FileSystem) T
        +visit(Image) T
        +visit(Volume) T
        +visit(VolumeSystem) T
        +visit(LayoutFile) T
        +visit(LocalFile) T
        +visit(DerivedFile) T
        +visit(VirtualDirectory) T
        +visit(Report) T
    }

    class SleuthkitItemVisitor~T~ {
        <<interface>>
        +visit(Directory) T
        +visit(File) T
        +visit(FileSystem) T
        +visit(Image) T
        +visit(Volume) T
        +visit(VolumeSystem) T
        +visit(LayoutFile) T
        +visit(LocalFile) T
        +visit(DerivedFile) T
        +visit(VirtualDirectory) T
        +visit(BlackboardArtifact) T
        +visit(Report) T
    }

    SleuthkitVisitableItem <|.. Content
    Content ..|> "accept()" ContentVisitor
    SleuthkitVisitableItem ..|> "accept()" SleuthkitItemVisitor
```

The visitor pattern allows for actions to be performed on objects based on their specific type, without having to use instanceof checks. This is used extensively throughout the codebase for operations that need to handle different content types in different ways.

Sources: [bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java:32-60](), [bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java:35-80]()

## File System vs Non-File System Files

The TSK data model distinguishes between files that are part of a file system (represented by `FsContent` subclasses) and files that are not directly part of a file system (such as `LayoutFile`, `DerivedFile`, and `LocalFile`).

### File System Files

These are files that exist within a file system and have attributes specific to that file system:

- `File`: A regular file in a file system
- `Directory`: A directory in a file system
- `SlackFile`: Represents the slack space of a file

File system files use TSK's JNI interface to read content directly from the file system structure.

Sources: [bindings/java/src/org/sleuthkit/datamodel/FsContent.java:40-134](), [bindings/java/src/org/sleuthkit/datamodel/File.java:32-87](), [bindings/java/src/org/sleuthkit/datamodel/Directory.java:31-98]()

### Non-File System Files

These files either don't exist in a file system or are created by the tool:

- `LayoutFile`: Virtual files constructed from blocks of data (e.g., unallocated space)
- `DerivedFile`: Files extracted from other files (e.g., contents of archives)
- `LocalFile`: Files that exist on the analyst's machine
- `VirtualDirectory`: Containers for other files, not actually in a file system

Non-file system files usually read their content from local files, from constructed ranges of data in images, or through other specialized mechanisms.

Sources: [bindings/java/src/org/sleuthkit/datamodel/LayoutFile.java:44-100](), [bindings/java/src/org/sleuthkit/datamodel/DerivedFile.java:37-120](), [bindings/java/src/org/sleuthkit/datamodel/LocalFile.java:34-82](), [bindings/java/src/org/sleuthkit/datamodel/VirtualDirectory.java:33-86]()

## Data Sources

Data sources are special content objects that serve as the root of a content hierarchy. The main types of data sources are:

1. `Image`: Represents a disk image file
2. `LocalFilesDataSource`: Represents a collection of logical files
3. Some `VirtualDirectory` instances can also act as data sources

The `DataSource` interface defines common methods for all data sources:

```java
public interface DataSource extends Content {
    String getDeviceId();
    String getTimeZone();
    void setDisplayName(String newName) throws TskCoreException;
    long getContentSize(SleuthkitCase sleuthkitCase) throws TskCoreException;
    // Other methods...
}
```

Data sources provide metadata about their origin, such as device IDs, time zones, and acquisition information.

Sources: [bindings/java/src/org/sleuthkit/datamodel/DataSource.java:25-53](), [bindings/java/src/org/sleuthkit/datamodel/Image.java:39-113](), [bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java:37-60]()

## Summary

The Content and File Model in The Sleuth Kit provides a comprehensive representation of digital forensic artifacts. The model follows an object-oriented approach with a clear hierarchy starting from the `Content` interface at the root. The model supports a wide range of content types from file system files to virtual constructs and provides a consistent interface for accessing properties and content regardless of the underlying storage mechanism.

---

# Page: Blackboard and Artifacts System

# Blackboard and Artifacts System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/doxygen/artifact_catalog.dox](bindings/java/doxygen/artifact_catalog.dox)
- [bindings/java/nbproject/project.properties](bindings/java/nbproject/project.properties)
- [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java](bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java)
- [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java](bindings/java/src/org/sleuthkit/datamodel/Blackboard.java)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties](bindings/java/src/org/sleuthkit/datamodel/Bundle.properties)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties-MERGED](bindings/java/src/org/sleuthkit/datamodel/Bundle.properties-MERGED)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle_ja.properties](bindings/java/src/org/sleuthkit/datamodel/Bundle_ja.properties)
- [bindings/java/src/org/sleuthkit/datamodel/Content.java](bindings/java/src/org/sleuthkit/datamodel/Content.java)
- [bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java](bindings/java/src/org/sleuthkit/datamodel/ContentVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/DataSource.java](bindings/java/src/org/sleuthkit/datamodel/DataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/FileSystem.java](bindings/java/src/org/sleuthkit/datamodel/FileSystem.java)
- [bindings/java/src/org/sleuthkit/datamodel/Image.java](bindings/java/src/org/sleuthkit/datamodel/Image.java)
- [bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java](bindings/java/src/org/sleuthkit/datamodel/LocalFilesDataSource.java)
- [bindings/java/src/org/sleuthkit/datamodel/OSInfo.java](bindings/java/src/org/sleuthkit/datamodel/OSInfo.java)
- [bindings/java/src/org/sleuthkit/datamodel/OSUtility.java](bindings/java/src/org/sleuthkit/datamodel/OSUtility.java)
- [bindings/java/src/org/sleuthkit/datamodel/Report.java](bindings/java/src/org/sleuthkit/datamodel/Report.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitItemVisitor.java)
- [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java](bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskData.java](bindings/java/src/org/sleuthkit/datamodel/TskData.java)
- [bindings/java/src/org/sleuthkit/datamodel/Volume.java](bindings/java/src/org/sleuthkit/datamodel/Volume.java)
- [bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java](bindings/java/src/org/sleuthkit/datamodel/VolumeSystem.java)
- [bindings/java/src/org/sleuthkit/datamodel/localization/lastupdated.properties](bindings/java/src/org/sleuthkit/datamodel/localization/lastupdated.properties)

</details>



The Blackboard and Artifacts System is a core component of The Sleuth Kit (TSK) that provides a framework for storing, organizing, and retrieving analysis results and extracted data. It serves as a central repository where modules can post findings and other modules can retrieve and build upon those findings. This document explains the architecture and usage of the blackboard system, focusing on artifacts, attributes, and the scoring mechanism used to evaluate content relevance.

For information about the Content and File Model, see [Content and File Model](#3.1).

## 1. Overview

The Blackboard system implements a "blackboard architecture" pattern where different analysis modules can share information through a common repository. This approach allows for decoupled communication between modules that don't need to know about each other directly, but can build upon each other's results.

The system consists of three primary components:

1. **Blackboard** - The central repository that manages artifacts and provides methods for posting and retrieving them
2. **Artifacts** - Typed collections of data that represent either extracted data or analysis results
3. **Attributes** - Name-value pairs that store the actual data within artifacts

**Key classes and relationships in the Blackboard system**

```mermaid
graph TD
    SCase["SleuthkitCase"] --> |"getBlackboard()"| BB["Blackboard"]
    BB --> |"newAnalysisResult()"| AR["AnalysisResult"]
    BB --> |"newDataArtifact()"| DA["DataArtifact"]
    AR --> |"extends"| BArt["BlackboardArtifact"]
    DA --> |"extends"| BArt
    BArt --> |"addAttributes()"| BAttr["BlackboardAttribute"]
    BB --> |"postArtifact() calls"| TM["TimelineManager.addArtifactEvents()"]
    BB --> |"postArtifact() fires"| Evt["ArtifactsPostedEvent"]
    BB --> |"getOrAddArtifactType()"| ArtType["BlackboardArtifact.Type"]
    BB --> |"getAttributeType()"| AttrType["BlackboardAttribute.Type"]
    ArtType --> |"persisted in"| DB1[("blackboard_artifact_types")]
    AttrType --> |"persisted in"| DB2[("blackboard_attribute_types")]
    BArt --> |"persisted in"| DB3[("blackboard_artifacts")]
    BAttr --> |"persisted in"| DB4[("blackboard_attributes")]
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:53-81](), [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:54-113](), [bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java:45-65]()

## 2. Core Components

### 2.1 Blackboard Class

The `Blackboard` class serves as the entry point to the blackboard system. It provides methods for:

- Creating and retrieving artifact types
- Creating and retrieving attribute types
- Posting artifacts to the blackboard
- Retrieving attributes for artifacts

**`Blackboard` class — public API and internal type caches**

```mermaid
classDiagram
    class Blackboard {
        -SleuthkitCase caseDb
        -Map typeIdToArtifactTypeMap
        -Map typeIdToAttributeTypeMap
        -Map typeNameToArtifactTypeMap
        -Map typeNameToAttributeTypeMap
        +postArtifact(BlackboardArtifact, String, Long) void
        +postArtifacts(Collection, String, Long) void
        +getOrAddArtifactType(String, String, Category) BlackboardArtifact.Type
        +getAttributeType(String) BlackboardAttribute.Type
        +getArtifactType(String) BlackboardArtifact.Type
        +getArtifactType(int) BlackboardArtifact.Type
        +getBlackboardAttributes(BlackboardArtifact) ArrayList
        +loadBlackboardAttributes(List) void
        +newDataArtifact(Type, long, long, Collection, Long) DataArtifact
        +newAnalysisResult(Type, long, long, Score, String, String, String, Collection, Transaction) AnalysisResultAdded
    }
```

The `Blackboard` class maintains four `ConcurrentHashMap` caches—keyed by both integer ID and string name—for both artifact types and attribute types. Cache misses fall back to the case database. Standard types are pre-loaded when the case is opened, so misses are rare in practice.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:63-81]()

### 2.2 Artifacts

Artifacts are specialized content objects that store analysis results or extracted data. The `BlackboardArtifact` class is the abstract base class for two concrete artifact types:

1. **Data Artifacts** - Data that was originally embedded in a file or other data container (e.g., web bookmarks, contacts, messages)
2. **Analysis Results** - Results from applying analysis techniques to content with a conclusion about the content's relevance (e.g., keyword hits, hash set matches)

```mermaid
classDiagram
    class BlackboardArtifact {
        -long artifactId
        -long sourceObjId
        -long artifactObjId
        -Long dataSourceObjId
        -int artifactTypeId
        -String artifactTypeName
        -String displayName
        -ReviewStatus reviewStatus
        +getArtifactID()
        +getObjectID()
        +getArtifactTypeID()
        +getAttributes()
        +addAttribute(BlackboardAttribute attribute)
        +addAttributes(Collection~BlackboardAttribute~ attributes)
    }
    
    class DataArtifact {
        -Long osAccountObjId
        +getOsAccountObjectId()
    }
    
    class AnalysisResult {
        -String conclusion
        -Score score
        -String configuration
        -String justification
        -boolean ignoreResult
        +getConclusion()
        +getScore()
        +getConfiguration()
        +getJustification()
    }
    
    BlackboardArtifact <|-- DataArtifact
    BlackboardArtifact <|-- AnalysisResult
```

Each artifact has:
- A unique artifact ID (`artifactId`)
- A reference to its source object via `sourceObjId` (file, data source, or another artifact)
- An artifact object ID in `tsk_objects` (`artifactObjId`)
- An artifact type ID and name
- A `ReviewStatus` (one of `APPROVED`, `REJECTED`, `UNDECIDED`) settable via `setReviewStatus()`
- A collection of `BlackboardAttribute` objects containing the actual data, loaded lazily from the database on first access

Note: artifacts of artifacts are not supported. Calling `newArtifact()` or `newDataArtifact()` on a `BlackboardArtifact` instance throws `TskCoreException`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:56-113](), [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:386-393]()

### 2.3 Attributes

Attributes are name-value pairs that store the actual data within artifacts. The `BlackboardAttribute` class extends `AbstractAttribute` and represents an attribute of an artifact.

```mermaid
classDiagram
    class AbstractAttribute {
        -BlackboardAttribute.Type attributeType
        -int valueInt
        -long valueLong
        -double valueDouble
        -String valueString
        -byte[] valueBytes
        +getAttributeType()
        +getValueInt()
        +getValueLong()
        +getValueDouble()
        +getValueString()
        +getValueBytes()
        +getDisplayString()
    }
    
    class BlackboardAttribute {
        -String context
        -String sources
        -long artifactID
        -BlackboardArtifact parentArtifact
        -Long parentDataSourceID
        +getArtifactID()
        +getSources()
        +addSource(String source)
        +getParentArtifact()
    }
    
    class Attribute {
        -long attributeParentId
        -long id
    }
    
    AbstractAttribute <|-- BlackboardAttribute
    AbstractAttribute <|-- Attribute
```

Attributes store values of different types (integer, long, double, string, or byte array). The attribute's type determines which value field is valid.

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractAttribute.java](bindings/java/src/org/sleuthkit/datamodel/AbstractAttribute.java), [bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java:45-69](bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java), [bindings/java/src/org/sleuthkit/datamodel/Attribute.java](bindings/java/src/org/sleuthkit/datamodel/Attribute.java)

## 3. Artifact and Attribute Types

Artifact and attribute types provide a way to categorize and standardize the data stored in the blackboard.

### 3.1 Artifact Types

Artifact types are defined by the `BlackboardArtifact.Type` class, which includes:
- A type ID
- A type name
- A display name
- A category (DATA_ARTIFACT or ANALYSIS_RESULT)

The system includes many predefined standard artifact types, which are listed in the `BlackboardArtifact.ARTIFACT_TYPE` enumeration. Custom artifact types can also be created through `Blackboard.getOrAddArtifactType()`. Custom type IDs start at `MIN_USER_DEFINED_TYPE_ID = 10000`; all IDs below that are reserved for standard types.

Here's a breakdown of the artifact categories:

```mermaid
graph TD
    subgraph "Artifact Categories"
        DataArtifact["Data Artifacts"]
        AnalysisResult["Analysis Results"]
    end
    
    subgraph "Data Artifact Examples"
        DA1["TSK_WEB_BOOKMARK"]
        DA2["TSK_CONTACT"]
        DA3["TSK_MESSAGE"]
        DA4["TSK_CALLLOG"]
        DA5["TSK_CALENDAR_ENTRY"]
    end
    
    subgraph "Analysis Result Examples"
        AR1["TSK_HASHSET_HIT"]
        AR2["TSK_KEYWORD_HIT"]
        AR3["TSK_INTERESTING_FILE_HIT"]
        AR4["TSK_ENCRYPTION_DETECTED"]
        AR5["TSK_FACE_DETECTED"]
    end
    
    DataArtifact --> DA1
    DataArtifact --> DA2
    DataArtifact --> DA3
    DataArtifact --> DA4
    DataArtifact --> DA5
    
    AnalysisResult --> AR1
    AnalysisResult --> AR2
    AnalysisResult --> AR3
    AnalysisResult --> AR4
    AnalysisResult --> AR5
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:1028-1591](), [bindings/java/doxygen/artifact_catalog.dox:1-50](), [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:69]()

### 3.2 Attribute Types

Attribute types are defined by the `BlackboardAttribute.Type` class, which includes:
- A type ID
- A type name
- A display name
- A value type (INTEGER, LONG, DOUBLE, STRING, BYTE)

The system includes many predefined standard attribute types, which are listed in the `BlackboardAttribute.ATTRIBUTE_TYPE` enumeration. Custom attribute types can also be created.

Some common attribute types include:

| Type ID | Name | Display Name | Value Type |
|---------|------|--------------|------------|
| 1 | TSK_URL | URL | STRING |
| 2 | TSK_DATETIME | Date/Time | DATETIME |
| 3 | TSK_NAME | Name | STRING |
| 4 | TSK_PROG_NAME | Program Name | STRING |
| 14 | TSK_USER_NAME | Username | STRING |
| 15 | TSK_DOMAIN | Domain | STRING |
| 21 | TSK_EMAIL | Email | STRING |
| 22 | TSK_HASH_MD5 | MD5 Hash | STRING |
| 34 | TSK_IP_ADDRESS | IP Address | STRING |
| 35 | TSK_PHONE_NUMBER | Phone Number | STRING |

Sources: [bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java:426-616](), [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties:74-226]()

## 4. Blackboard Workflow

The typical workflow for using the blackboard system involves creating artifacts, adding attributes to them, and posting them to the blackboard.

```mermaid
sequenceDiagram
    participant Module as Analysis Module
    participant BB as Blackboard
    participant SCase as SleuthkitCase
    participant BArt as BlackboardArtifact
    participant BAttr as BlackboardAttribute
    
    Module->>BB: getOrAddArtifactType()
    BB->>SCase: Check for existing type
    SCase-->>BB: Return type or create new one
    BB-->>Module: Return BlackboardArtifact.Type
    
    Module->>SCase: newAnalysisResult() or newDataArtifact()
    SCase->>BArt: Create new artifact
    SCase-->>Module: Return new artifact
    
    Module->>BAttr: Create attribute(s)
    Module->>BArt: addAttribute() or addAttributes()
    BArt->>SCase: Store attribute in database
    
    Module->>BB: postArtifact(artifact, moduleName, ingestJobId)
    BB->>SCase: Add timeline events (if applicable)
    BB->>SCase: Fire artifact posted event
```

When posting an analysis result, the system will calculate the aggregate score for the source content based on the score of the analysis result.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:138-166](), [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:406-489]()

## 5. Scoring System

The scoring system is a mechanism for evaluating the relevance of content to an investigation. Each analysis result can have a score, and the aggregate score of content is calculated based on the scores of its analysis results.

### 5.1 Score Components

A score has two primary components:

1. **Significance** - Measures how notable or relevant the content is:
   - UNKNOWN - No significance assigned yet
   - LIKELY_NONE - Likely not relevant/notable
   - LIKELY_NOTABLE - Likely relevant/notable, but with less confidence
   - NONE - Confirmed not relevant/notable
   - NOTABLE - Confirmed relevant/notable

2. **Priority** - Determines whether the score can override others:
   - NORMAL - Regular priority
   - OVERRIDE - Can override other scores (typically set by users)

```mermaid
graph TD
    subgraph "Score"
        Significance["Significance"]
        Priority["Priority"]
    end
    
    subgraph "Significance Levels"
        UNKNOWN["UNKNOWN (0)"]
        LIKELY_NONE["LIKELY_NONE (8)"]
        LIKELY_NOTABLE["LIKELY_NOTABLE (9)"]
        NONE["NONE (18)"]
        NOTABLE["NOTABLE (19)"]
    end
    
    subgraph "Priority Levels"
        NORMAL["NORMAL (0)"]
        OVERRIDE["OVERRIDE (10)"]
    end
    
    Significance --> UNKNOWN
    Significance --> LIKELY_NONE
    Significance --> LIKELY_NOTABLE
    Significance --> NONE
    Significance --> NOTABLE
    
    Priority --> NORMAL
    Priority --> OVERRIDE
```

The significance levels are ordered from least significant to most significant:
NOTABLE > NONE > LIKELY_NOTABLE > LIKELY_NONE > UNKNOWN

When combining scores, a higher priority (OVERRIDE) takes precedence over NORMAL, and within the same priority, a higher significance takes precedence.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Score.java:64-157](), [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java]()

### 5.2 ScoringManager

The `ScoringManager` class is responsible for managing and calculating scores. It provides methods for:

- Getting the aggregate score for content
- Getting scores for multiple objects
- Updating scores

When an analysis result is created, its score is combined with the existing aggregate score of the source content to determine the new aggregate score.

```mermaid
classDiagram
    class ScoringManager {
        -SleuthkitCase db
        +getAggregateScore(long objId)
        +getAggregateScores(List~Long~ objIds)
        -setAggregateScore(long objId, Long dataSourceObjectId, Score score, boolean updateOnly, CaseDbTransaction transaction)
    }
    
    class ScoreChange {
        -long objId
        -Long dataSourceObjectId
        -Score oldScore
        -Score newScore
        +getObjectId()
        +getDataSourceObjectId()
        +getOldScore()
        +getNewScore()
    }
    
    class AnalysisResultAdded {
        -AnalysisResult analysisResult
        -Score score
        +getAnalysisResult()
        +getAggregateScore()
    }
    
    ScoringManager --> ScoreChange: creates
    ScoringManager --> AnalysisResultAdded: creates
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java:45-77](), [bindings/java/src/org/sleuthkit/datamodel/ScoreChange.java](), [bindings/java/src/org/sleuthkit/datamodel/AnalysisResultAdded.java]()

## 6. Integration with Timeline Events

The Blackboard system integrates with the Timeline system by automatically creating timeline events when artifacts are posted to the blackboard. This allows for chronological analysis of events discovered during the investigation.

When an artifact is posted, the system checks if it can be represented as a timeline event (based on whether it has a timestamp attribute) and creates the appropriate event if possible.

```mermaid
graph TD
    subgraph "Blackboard System"
        Blackboard["Blackboard"]
        BArt["BlackboardArtifact"]
    end
    
    subgraph "Timeline System"
        TEvent["TimelineEvent"]
        TEventTypes["TimelineEventTypes"]
        TManager["TimelineManager"]
    end
    
    Blackboard --> |"postArtifact()"| TManager
    TManager --> |"addArtifactEvents()"| TEvent
    BArt --> |"source for"| TEvent
    TEventTypes --> |"determines event type"| TEvent
```

Different artifact types are mapped to specific timeline event types, allowing for categorization and filtering of events in the timeline view.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:157-166](), [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java]()

## 7. Common Usage Patterns

### 7.1 Creating and Posting an Analysis Result

Analysis results are created via `Content.newAnalysisResult()`, implemented in `AbstractContent` [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:368-381](). This method wraps a call to `Blackboard.newAnalysisResult()` inside a `CaseDbTransaction`. The parameters are:

| Parameter | Type | Description |
|-----------|------|-------------|
| `artifactType` | `BlackboardArtifact.Type` | Type obtained from `Blackboard.getArtifactType()` or `getOrAddArtifactType()` |
| `score` | `Score` | Composed of `Score.Significance` and `Score.Priority` |
| `conclusion` | `String` | Human-readable conclusion |
| `configuration` | `String` | Name of the configuration used (e.g., keyword list name) |
| `justification` | `String` | Explanation of the conclusion |
| `attributesList` | `Collection<BlackboardAttribute>` | Attributes for the artifact |

The return value, `AnalysisResultAdded`, contains both the `AnalysisResult` and the new aggregate `Score` for the source object after combining with prior results.

After creation, call `Blackboard.postArtifact()` [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:138-166]() to trigger timeline event creation via `TimelineManager.addArtifactEvents()` and broadcast `ArtifactsPostedEvent`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:368-397](), [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:138-166]()

### 7.2 Creating and Posting a Data Artifact

Data artifacts are created via `Content.newDataArtifact()`, implemented in `AbstractContent` [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:400-412](). This delegates to `Blackboard.newDataArtifact()`. The artifact type must have category `BlackboardArtifact.Category.DATA_ARTIFACT`. An optional `osAccountId` (OS account object ID) may be associated with the artifact.

After creation, the artifact must be explicitly posted via `Blackboard.postArtifact(artifact, moduleName, ingestJobId)` to trigger timeline events and the notification. Unlike analysis results, data artifact creation and posting are two separate steps.

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:400-412](), [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:138-166]()

### 7.3 Querying for Artifacts

The following methods are the primary ways to retrieve artifacts and their attributes:

| Method | Class | Description |
|--------|-------|-------------|
| `getArtifacts(ARTIFACT_TYPE)` | `AbstractContent` | All artifacts of a given standard type on a content object |
| `getAllArtifacts()` | `AbstractContent` | All artifacts associated with a content object |
| `getAllAnalysisResults()` | `AbstractContent` | All `AnalysisResult` objects for a content object |
| `getAllDataArtifacts()` | `AbstractContent` | All `DataArtifact` objects for a content object |
| `getAttributes()` | `BlackboardArtifact` | All attributes for an artifact (lazy-loaded from DB) |
| `getAttribute(BlackboardAttribute.Type)` | `BlackboardArtifact` | First attribute of a given type on an artifact |
| `loadBlackboardAttributes(List)` | `Blackboard` | Batch-load attributes for many artifacts in a single DB query |

Attribute access on `BlackboardArtifact` is cached: the first call to `getAttributes()` fetches from the database and stores results in `attrsCache`. Subsequent calls return the cache directly [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:421-432]().

For bulk queries across many artifacts, `Blackboard.loadBlackboardAttributes(List)` [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:522-594]() is more efficient than calling `getAttributes()` on each artifact individually.

Sources: [bindings/java/src/org/sleuthkit/datamodel/AbstractContent.java:421-519](), [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:421-468](), [bindings/java/src/org/sleuthkit/datamodel/Blackboard.java:465-594]()

## 8. Summary

The Blackboard and Artifacts System is a powerful framework for storing, organizing, and retrieving analysis results and extracted data in The Sleuth Kit. It provides a flexible way for different analysis modules to share information through a common repository, allowing for decoupled communication and building upon each other's results.

The system's key components include:
- The **Blackboard** class, which serves as the central repository
- **Artifacts** (Data Artifacts and Analysis Results), which store collections of related data
- **Attributes**, which store the actual data as name-value pairs
- The **Scoring System**, which evaluates the relevance of content to an investigation

By understanding how these components work together, developers can effectively use the blackboard system to store and retrieve forensic analysis results in a standardized way.

---

# Page: Timeline Management

# Timeline Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/doxygen/artifact_catalog.dox](bindings/java/doxygen/artifact_catalog.dox)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties](bindings/java/src/org/sleuthkit/datamodel/Bundle.properties)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties-MERGED](bindings/java/src/org/sleuthkit/datamodel/Bundle.properties-MERGED)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle_ja.properties](bindings/java/src/org/sleuthkit/datamodel/Bundle_ja.properties)
- [bindings/java/src/org/sleuthkit/datamodel/OSInfo.java](bindings/java/src/org/sleuthkit/datamodel/OSInfo.java)
- [bindings/java/src/org/sleuthkit/datamodel/OSUtility.java](bindings/java/src/org/sleuthkit/datamodel/OSUtility.java)
- [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java](bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java)
- [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java](bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskData.java](bindings/java/src/org/sleuthkit/datamodel/TskData.java)
- [bindings/java/src/org/sleuthkit/datamodel/localization/lastupdated.properties](bindings/java/src/org/sleuthkit/datamodel/localization/lastupdated.properties)
- [bindings/java/test/org/sleuthkit/datamodel/PublicTagName.java](bindings/java/test/org/sleuthkit/datamodel/PublicTagName.java)
- [bindings/java/test/org/sleuthkit/datamodel/timeline/EventTypeFilterTest.java](bindings/java/test/org/sleuthkit/datamodel/timeline/EventTypeFilterTest.java)
- [bindings/java/test/org/sleuthkit/datamodel/timeline/RootFilterTest.java](bindings/java/test/org/sleuthkit/datamodel/timeline/RootFilterTest.java)
- [bindings/java/test/org/sleuthkit/datamodel/timeline/TimelineTestSuite.java](bindings/java/test/org/sleuthkit/datamodel/timeline/TimelineTestSuite.java)

</details>



## Purpose and Scope

This page documents the timeline subsystem of the Sleuth Kit Java API. It covers how timeline events are created from `AbstractFile` and `BlackboardArtifact` objects, the `TimelineEventType` hierarchy, how `TimelineFilter` instances are composed to restrict query results, and the `TimelineManager` API for creating and querying events by time range.

This page does not cover the broader Blackboard and artifact system — see [3.2](#3.2) for that. The file and content object model (including `AbstractFile`) is described in [3.1](#3.1).

---

## Overview

The timeline subsystem maps forensic evidence (files and artifacts) to discrete time-stamped events stored in the case database. These events can be filtered and queried by time range and various criteria to reconstruct activity chronologies.

**Timeline data lives in three tables:**

| Table | Purpose |
|---|---|
| `tsk_event_types` | Registry of event type definitions with parent–child relationships |
| `tsk_event_descriptions` | Description records linking events to content/artifact objects |
| `tsk_events` | Individual timestamped events referencing a type and a description |

The central Java class is `TimelineManager`, obtained from `SleuthkitCase`. It is not instantiated directly — `SleuthkitCase` constructs it and exposes it via `getTimelineManager()`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:58-144]()

---

## Database Schema

**Event description table (`tsk_event_descriptions`):**

| Column | Type | Description |
|---|---|---|
| `event_description_id` | INTEGER PK | Surrogate key |
| `data_source_obj_id` | INTEGER | Object ID of the data source |
| `content_obj_id` | INTEGER | Object ID of the file or artifact source content |
| `artifact_id` | INTEGER (nullable) | Artifact ID if the event source is an artifact |
| `full_description` | TEXT | Long-form description (e.g., full file path) |
| `med_description` | TEXT | Medium-length description (e.g., folder path) |
| `short_description` | TEXT | Short description (e.g., file name) |
| `hash_hit` | INTEGER (0/1) | Whether the source content has a hash hit |
| `tagged` | INTEGER (0/1) | Whether the source content has been tagged |

**Event table (`tsk_events`):**

| Column | Type | Description |
|---|---|---|
| `event_id` | INTEGER PK | Surrogate key |
| `event_type_id` | INTEGER | Foreign key into `tsk_event_types` |
| `event_description_id` | INTEGER | Foreign key into `tsk_event_descriptions` |
| `time` | INTEGER | Unix epoch time in seconds |

**Event types table (`tsk_event_types`):**

| Column | Type | Description |
|---|---|---|
| `event_type_id` | INTEGER PK | Unique type ID |
| `display_name` | TEXT | Human-readable name |
| `super_type_id` | INTEGER (nullable) | Parent type ID; null for the root type |

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:475-525]()

---

## TimelineEventType Hierarchy

`TimelineEventType` is an interface defined in `TimelineEventType.java`. All built-in event types are declared as static constants on that interface. The type hierarchy has three levels, represented by the `HierarchyLevel` enum: `ROOT`, `CATEGORY`, and `EVENT`.

**Event type hierarchy diagram:**

```mermaid
graph TD
    ROOT_EVENT_TYPE["ROOT_EVENT_TYPE (id=0)\nHierarchyLevel.ROOT"]
    FILE_SYSTEM["FILE_SYSTEM (id=1)\nHierarchyLevel.CATEGORY"]
    WEB_ACTIVITY["WEB_ACTIVITY (id=2)\nHierarchyLevel.CATEGORY"]
    MISC_TYPES["MISC_TYPES (id=3)\nHierarchyLevel.CATEGORY"]

    FILE_MODIFIED["FILE_MODIFIED (id=4)\nFilePathEventType"]
    FILE_ACCESSED["FILE_ACCESSED (id=5)\nFilePathEventType"]
    FILE_CREATED["FILE_CREATED (id=6)\nFilePathEventType"]
    FILE_CHANGED["FILE_CHANGED (id=7)\nFilePathEventType"]

    WEB_DOWNLOADS["WEB_DOWNLOADS (id=8)\nURLArtifactEventType"]
    WEB_COOKIE["WEB_COOKIE (id=9)\nURLArtifactEventType"]
    WEB_BOOKMARK["WEB_BOOKMARK\nURLArtifactEventType"]
    WEB_HISTORY["WEB_HISTORY\nURLArtifactEventType"]
    WEB_SEARCH["WEB_SEARCH\nFilePathArtifactEventType"]
    WEB_CACHE["WEB_CACHE"]
    WEB_OTHER["...more web types"]

    CALL_LOG["CALL_LOG"]
    EMAIL["EMAIL"]
    GPS_TRACKPOINT["GPS_TRACKPOINT"]
    INSTALLED_PROGRAM["INSTALLED_PROGRAM"]
    LOG_ENTRY["LOG_ENTRY"]
    MESSAGE["MESSAGE"]
    PROGRAM_EXECUTION["PROGRAM_EXECUTION"]
    RECENT_DOCUMENTS["RECENT_DOCUMENTS"]
    REGISTRY["REGISTRY"]
    MISC_OTHER["...many more"]

    ROOT_EVENT_TYPE --> FILE_SYSTEM
    ROOT_EVENT_TYPE --> WEB_ACTIVITY
    ROOT_EVENT_TYPE --> MISC_TYPES

    FILE_SYSTEM --> FILE_MODIFIED
    FILE_SYSTEM --> FILE_ACCESSED
    FILE_SYSTEM --> FILE_CREATED
    FILE_SYSTEM --> FILE_CHANGED

    WEB_ACTIVITY --> WEB_DOWNLOADS
    WEB_ACTIVITY --> WEB_COOKIE
    WEB_ACTIVITY --> WEB_BOOKMARK
    WEB_ACTIVITY --> WEB_HISTORY
    WEB_ACTIVITY --> WEB_SEARCH
    WEB_ACTIVITY --> WEB_CACHE
    WEB_ACTIVITY --> WEB_OTHER

    MISC_TYPES --> CALL_LOG
    MISC_TYPES --> EMAIL
    MISC_TYPES --> GPS_TRACKPOINT
    MISC_TYPES --> INSTALLED_PROGRAM
    MISC_TYPES --> LOG_ENTRY
    MISC_TYPES --> MESSAGE
    MISC_TYPES --> PROGRAM_EXECUTION
    MISC_TYPES --> RECENT_DOCUMENTS
    MISC_TYPES --> REGISTRY
    MISC_TYPES --> MISC_OTHER
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java:195-255]()

### TimelineEventType Interface Members

| Method | Description |
|---|---|
| `getTypeID()` | Unique integer ID stored in the database |
| `getDisplayName()` | Human-readable name |
| `getTypeHierarchyLevel()` | `ROOT`, `CATEGORY`, or `EVENT` |
| `getParent()` | Parent type; the root type returns itself |
| `getChildren()` | Sorted set of child types |
| `getCategory()` | Walks up the tree to find the `CATEGORY`-level ancestor |
| `getSiblings()` | All types sharing the same parent |
| `isDeprecated()` | Whether this type is deprecated (no new events created, but still displayed) |

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java:57-144]()

### Implementation Classes

Built-in leaf event types are implemented using concrete classes from `TimelineEventTypes`:

| Implementation class | Purpose |
|---|---|
| `TimelineEventTypeImpl` | Base implementation for category and root types |
| `FilePathEventType` | File system events; descriptions are built from file paths |
| `URLArtifactEventType` | Artifact events where the description comes from a URL attribute |
| `FilePathArtifactEventType` | Artifact events where the description is a file path |
| `GPSTrackArtifactEventType` | GPS track artifact events |
| `TimelineEventArtifactTypeImpl` | Base for artifact-based event types using `AttributeExtractor` |

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java:33-42]()

---

## TimelineEvent Data Model

A `TimelineEvent` object represents a single row from `tsk_events` joined with `tsk_event_descriptions`. Its key fields:

| Field | Source column | Type |
|---|---|---|
| `eventID` | `event_id` | `long` |
| `dataSourceObjId` | `data_source_obj_id` | `long` |
| `contentObjId` | `content_obj_id` | `long` |
| `artifactId` | `artifact_id` | `long` (0 if file-based) |
| `time` | `time` | `long` (epoch seconds) |
| `eventType` | via `event_type_id` | `TimelineEventType` |
| `fullDescription` | `full_description` | `String` |
| `medDescription` | `med_description` | `String` |
| `shortDescription` | `short_description` | `String` |
| `hashHit` | `hash_hit` | `boolean` |
| `tagged` | `tagged` | `boolean` |

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:229-256]()

---

## Event Creation

### From AbstractFile

When a new file is added to the case database, `TimelineManager.addEventsForNewFile()` is called internally. It delegates to `addEventsForNewFileQuiet()`, which extracts the four POSIX timestamps from the `AbstractFile` object and creates one event per non-zero timestamp that does not exceed `MAX_TIMESTAMP_TO_ADD` (12 years into the future from construction time).

**File timestamp to event type mapping:**

| `AbstractFile` method | `TimelineEventType` constant |
|---|---|
| `getCrtime()` | `FILE_CREATED` |
| `getMtime()` | `FILE_MODIFIED` |
| `getAtime()` | `FILE_ACCESSED` |
| `getCtime()` | `FILE_CHANGED` |

The `full_description` is the file's full path. The `med_description` is the parent directory path. The `short_description` is the file name.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:566-620]()

### From BlackboardArtifact

`TimelineManager.addEventsForNewArtifact()` handles artifact-based events. The method is called after a new artifact is posted to the Blackboard. Each concrete `TimelineEventType` for artifacts defines which `BlackboardAttribute` type supplies the timestamp and how to build the three description strings.

For example, `WEB_DOWNLOADS` (a `URLArtifactEventType`) uses `TSK_DATETIME_ACCESSED` as its timestamp and `TSK_URL` as the primary description attribute. Events for artifact types not explicitly mapped fall through to catch-all types (`STANDARD_ARTIFACT_CATCH_ALL` or `CUSTOM_ARTIFACT_CATCH_ALL`).

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:566-573](), [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java:273-278]()

### Event Creation Flow

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "TimelineManager" as TM
    participant "CaseDbConnection" as DB
    participant "caseDB.fireTSKEvent()" as evt

    caller->>TM: "addEventsForNewFile(AbstractFile, CaseDbConnection)"
    TM->>TM: "addEventsForNewFileQuiet()"
    TM->>TM: "Build timeMap: {FILE_CREATED->crtime, FILE_MODIFIED->mtime, ...}"
    loop "for each (eventType, time) in timeMap"
        TM->>TM: "validate time != 0 && time <= MAX_TIMESTAMP_TO_ADD"
        TM->>DB: "addEventDescription(dataSourceObjId, fileObjId, null, ...)"
        DB-->>TM: "event_description_id"
        TM->>DB: "INSERT INTO tsk_events (event_type_id, event_description_id, time)"
    end
    TM->>evt: "TimelineEventAddedEvent per new event"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:566-573](), [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:97-100]()

---

## TimelineFilter Types

Filters are defined as static inner classes of `TimelineFilter`. They are composed into a `RootFilter` before being passed to query methods.

```mermaid
graph TD
    RootFilter["TimelineFilter.RootFilter\n(composite of all filters)"]
    TagsFilter["TimelineFilter.TagsFilter\n'Must be tagged'"]
    HashHitsFilter["TimelineFilter.HashHitsFilter\n'Must have hash hit'"]
    TextFilter["TimelineFilter.TextFilter\n'Must include text'"]
    EventTypeFilter["TimelineFilter.EventTypeFilter\n'Limit event types to'"]
    DataSourcesFilter["TimelineFilter.DataSourcesFilter\n'Limit data sources to'"]
    HideKnownFilter["TimelineFilter.HideKnownFilter\n'Hide Known Files'"]
    FileTypesFilter["TimelineFilter.FileTypesFilter\n'Limit file types to'"]
    DescriptionFilter["TimelineFilter.DescriptionFilter\n(include/exclude by description text)"]

    RootFilter --> TagsFilter
    RootFilter --> HashHitsFilter
    RootFilter --> TextFilter
    RootFilter --> EventTypeFilter
    RootFilter --> DataSourcesFilter
    RootFilter --> HideKnownFilter
    RootFilter --> FileTypesFilter
    RootFilter --> DescriptionFilter
```

| Filter class | SQL effect |
|---|---|
| `HideKnownFilter` | Excludes events whose source file is "known" (in NSRL) |
| `TagsFilter` | Restricts to events where `tagged = 1` in `tsk_event_descriptions` |
| `HashHitsFilter` | Restricts to events where `hash_hit = 1` in `tsk_event_descriptions` |
| `TextFilter` | Applies a `LIKE '%text%'` across description fields |
| `EventTypeFilter` | Restricts to events of a specific `TimelineEventType` subtree |
| `DataSourcesFilter` | Restricts to events from specific data source object IDs |
| `FileTypesFilter` | Restricts to files of specific MIME types |
| `DescriptionFilter` | Includes or excludes events matching a description string |

`EventTypeFilter` is constructed with a `TimelineEventType` and automatically includes all descendant types in the hierarchy.

Each filter exposes a `copyOf()` method for creating independent copies with the same state, used when a snapshot of the current filter configuration is needed.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:277-296](), [bindings/java/test/org/sleuthkit/datamodel/timeline/RootFilterTest.java:57-76](), [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties:391-400]()

---

## TimelineManager API

`TimelineManager` is the entry point for all timeline operations. It is obtained from `SleuthkitCase` (not instantiated directly).

### Initialization

During construction, `TimelineManager` writes all built-in event types to `tsk_event_types` using `INSERT OR IGNORE` (SQLite) or `INSERT ... ON CONFLICT DO NOTHING` (PostgreSQL). The two lists populated on startup are:

- `ROOT_CATEGORY_AND_FILESYSTEM_TYPES` — types that the C++ layer also populates at case creation
- `PREDEFINED_EVENT_TYPES` — child types of `WEB_ACTIVITY` and `MISC_TYPES`, registered at runtime

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:65-144]()

### Query Methods

**Querying by event ID:**

```
TimelineEvent getEventById(long eventID)
```

Returns a single `TimelineEvent` or `null`. Executes a JOIN of `tsk_events` and `tsk_event_descriptions`.

**Querying IDs by time range and filter:**

```
List<Long> getEventIDs(Interval timeRange, TimelineFilter.RootFilter filter)
```

Returns event IDs ordered by time. The `Interval` is a Joda-Time object (milliseconds); internally, times are converted to epoch seconds for the SQL query. The `RootFilter` is translated to SQL using `getSQLWhere()`, and the table expression is built by `getAugmentedEventsTablesSQL()`.

**Querying counts by time range and filter:**

```
Map<EventTypeUtils, Long> getEventCounts(Interval timeRange, TimelineFilter.RootFilter filter, TimelineLevelOfDetail lod)
```

Returns a histogram of event counts grouped by event type. `TimelineLevelOfDetail` (`LOW`, `MEDIUM`, `HIGH`) controls how event types are aggregated in the returned map.

**Spanning interval methods:**

```
Interval getSpanningInterval(Collection<Long> eventIDs)
Interval getSpanningInterval(Interval timeRange, TimelineFilter.RootFilter filter, DateTimeZone timeZone)
```

The first overload finds the tightest interval containing the given events. The second finds the nearest events that bracket a given time range, useful for "zooming to fit" in a UI.

**Time bounds:**

```
Long getMaxEventTime()
Long getMinEventTime()
```

Returns the maximum or minimum `time` value in `tsk_events` (epoch seconds), or `-1` if no events exist.

**Querying by source object:**

```
List<Long> getEventIDsForArtifact(BlackboardArtifact artifact)
Set<Long>  getEventIDsForContent(Content content, boolean includeDerivedArtifacts)
```

Looks up events whose source is a specific artifact or content object. `includeDerivedArtifacts` also includes events sourced from artifacts that are children of the given content.

**Retrieving event types:**

```
Optional<TimelineEventType> getEventType(long eventTypeID)
ImmutableList<TimelineEventType> getEventTypes()
```

`eventTypeIDMap` is the in-memory `Map<Long, TimelineEventType>` that backs these lookups.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:157-455]()

### Mutation Methods

| Method | Trigger |
|---|---|
| `addEventsForNewFile(AbstractFile, CaseDbConnection)` | Called when a new file is ingested |
| `addEventsForNewArtifact(BlackboardArtifact, CaseDbTransaction)` | Called when a new artifact is posted |
| `updateEventsForChangedArtifact(BlackboardArtifact)` | Called when an artifact's attributes change |
| `deleteEventsForArtifact(BlackboardArtifact)` | Called when an artifact is deleted |
| `updateEventForHashSetHit(long contentId)` | Updates `hash_hit = 1` for events of the given content |
| `updateEventsForTag(long contentId, boolean tagged)` | Updates `tagged` column for events of the given content |

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:566-573]()

---

## Internal SQL Construction

Two private methods translate `TimelineFilter.RootFilter` into SQL:

- **`getAugmentedEventsTablesSQL(TimelineFilter.RootFilter)`** — builds the `FROM` clause, joining `tsk_events`, `tsk_event_descriptions`, and any additional tables needed by active filters (e.g., `tsk_files` for `HideKnownFilter` and `FileTypesFilter`).
- **`getSQLWhere(TimelineFilter.RootFilter)`** — builds the `WHERE` clause by recursively converting each sub-filter into a SQL fragment and combining them with `AND`.

This design separates the filter logic from the query structure, allowing the same filter to be applied across different query shapes (ID list, count histogram, spanning interval).

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:189-296]()

---

## Component Relationships

```mermaid
graph LR
    SC["SleuthkitCase"]
    TM["TimelineManager"]
    TET["TimelineEventType\n(interface + constants)"]
    TE["TimelineEvent\n(data class)"]
    TF["TimelineFilter\n(inner filter classes)"]
    AF["AbstractFile"]
    BA["BlackboardArtifact"]
    DB["tsk_events\ntsk_event_descriptions\ntsk_event_types"]

    SC -->|"getTimelineManager()"| TM
    TM -->|"reads/writes"| DB
    TM -->|"creates"| TE
    TM -->|"uses"| TET
    TM -->|"accepts"| TF
    TM -->|"addEventsForNewFile()"| AF
    TM -->|"addEventsForNewArtifact()"| BA
    TET -->|"stored in"| DB
    TE -->|"describes"| AF
    TE -->|"describes"| BA
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:58-144](), [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java:57-115]()

---

## Event Notification

After a successful write, `TimelineManager` fires a `TimelineEventAddedEvent` via `caseDB.fireTSKEvent()` for each new `TimelineEvent`. The quiet variants (`addEventsForNewFileQuiet`, etc.) skip these notifications, leaving the caller responsible for broadcasting an appropriate coarser event (e.g., a data source added event).

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:566-572]()

---

## Timestamp Validation

`TimelineManager` applies the following checks before inserting a timestamp:

1. The timestamp must be non-zero.
2. The timestamp must be less than or equal to `MAX_TIMESTAMP_TO_ADD`, which is set to 12 years from the moment `TimelineManager` is constructed (`Instant.now().getEpochSecond() + 394200000`).

This prevents obviously erroneous far-future timestamps (common in corrupted or synthetic forensic images) from polluting the timeline.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TimelineManager.java:97-100]()

---

# Page: OS Account and Host Management

# OS Account and Host Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java](bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java)
- [bindings/java/src/org/sleuthkit/datamodel/Host.java](bindings/java/src/org/sleuthkit/datamodel/Host.java)
- [bindings/java/src/org/sleuthkit/datamodel/HostAddress.java](bindings/java/src/org/sleuthkit/datamodel/HostAddress.java)
- [bindings/java/src/org/sleuthkit/datamodel/HostAddressManager.java](bindings/java/src/org/sleuthkit/datamodel/HostAddressManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/HostManager.java](bindings/java/src/org/sleuthkit/datamodel/HostManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccount.java](bindings/java/src/org/sleuthkit/datamodel/OsAccount.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountInstance.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountInstance.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealm.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountRealm.java)
- [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java](bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/Person.java](bindings/java/src/org/sleuthkit/datamodel/Person.java)
- [bindings/java/src/org/sleuthkit/datamodel/PersonManager.java](bindings/java/src/org/sleuthkit/datamodel/PersonManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/ScoreChange.java](bindings/java/src/org/sleuthkit/datamodel/ScoreChange.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskCaseDbBridge.java](bindings/java/src/org/sleuthkit/datamodel/TskCaseDbBridge.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskEvent.java](bindings/java/src/org/sleuthkit/datamodel/TskEvent.java)
- [bindings/java/src/org/sleuthkit/datamodel/WindowsAccountUtils.java](bindings/java/src/org/sleuthkit/datamodel/WindowsAccountUtils.java)
- [bindings/java/test/org/sleuthkit/datamodel/OsAccountTest.java](bindings/java/test/org/sleuthkit/datamodel/OsAccountTest.java)

</details>



The OS Account and Host Management subsystem in The Sleuth Kit (TSK) provides capabilities for working with operating system accounts, hosts, and persons. It models and tracks relationships between OS accounts, the hosts they are associated with, and the persons who own those hosts, serving as a foundation for forensic analysis of user activity across multiple data sources.

For communication data between accounts, see page 3.5 (Communications Analysis).

## Overview

The Account Management subsystem consists of several key components that work together to model the relationships between users, computers, and operating system accounts:

```mermaid
graph TD
    subgraph "Account Management Components"
        Person["Person"]
        Host["Host"]
        OSRealm["OS Account Realm"]
        OSAccount["OS Account"]
        OSInstance["OS Account Instance"]
        HostAddress["Host Address"]
    end
    
    Person -->|"has many"| Host
    Host -->|"has many"| OSRealm
    Host -->|"has many"| HostAddress
    OSRealm -->|"contains many"| OSAccount
    OSAccount -->|"has many"| OSInstance
    OSInstance -.->|"appears on"| DataSource["Data Source"]
```

The subsystem provides functionality for:
- Managing OS accounts found on various devices
- Organizing accounts within realms (domains or local systems)
- Tracking account instances across different data sources
- Managing host information and addresses
- Associating hosts with persons

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java](), [bindings/java/src/org/sleuthkit/datamodel/HostManager.java](), [bindings/java/src/org/sleuthkit/datamodel/PersonManager.java](), [bindings/java/src/org/sleuthkit/datamodel/HostAddressManager.java]()

## Entity Model

The subsystem is built around these primary entities and their manager classes:

**Manager and entity class mapping:**

| Manager class | Entity class | Database table | Primary key |
|---|---|---|---|
| `OsAccountManager` | `OsAccount` | `tsk_os_accounts` | `os_account_obj_id` |
| `OsAccountRealmManager` | `OsAccountRealm` | `tsk_os_account_realms` | `id` |
| `HostManager` | `Host` | `tsk_hosts` | `id` |
| `PersonManager` | `Person` | `tsk_persons` | `id` |
| `HostAddressManager` | `HostAddress` | `tsk_host_addresses` | `id` |

All managers are constructed by `SleuthkitCase` and accessed via `getOsAccountManager()`, `getOsAccountRealmManager()`, `getHostManager()`, `getPersonManager()`, and `getHostAddressManager()`.

**Entity relationship diagram (class names and fields from source):**

```mermaid
classDiagram
    class Person {
        +long personId
        +String name
        +setName(String)
    }
    class Host {
        +long hostId
        +String name
        +HostDbStatus status
    }
    class OsAccountRealm {
        +long realmId
        +List~String~ realmNames
        +Optional~String~ realmAddr
        +Optional~Host~ scopeHost
        +ScopeConfidence scopeConfidence
        +RealmDbStatus dbStatus
    }
    class OsAccount {
        +long osAccountObjId
        +long realmId
        +Optional~String~ loginName
        +Optional~String~ addr
        +Optional~String~ fullName
        +Optional~OsAccountType~ osAccountType
        +Optional~OsAccountStatus~ osAccountStatus
        +OsAccountDbStatus osAccountDbStatus
        +Optional~Long~ creationTime
    }
    class OsAccountInstance {
        +long instanceId
        +long accountId
        +long dataSourceId
        +OsAccountInstanceType instanceType
    }
    class HostAddress {
        +long id
        +HostAddressType addressType
        +String address
    }
    Person "1" --> "many" Host : person_id
    Host "1" --> "many" OsAccountRealm : scope_host_id
    Host "1" --> "many" HostAddress : tsk_host_address_map
    OsAccountRealm "1" --> "many" OsAccount : realm_id
    OsAccount "1" --> "many" OsAccountInstance : os_account_obj_id
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccount.java:35-409](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealm.java:39-209](), [bindings/java/src/org/sleuthkit/datamodel/Host.java:26-135](), [bindings/java/src/org/sleuthkit/datamodel/Person.java:26-95](), [bindings/java/src/org/sleuthkit/datamodel/HostAddress.java:27-200](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountInstance.java:29-177]()

## OS Accounts and Realms

### OsAccount

`OsAccount` extends `AbstractContent` and represents a single OS user account. Key fields and inner types:

- **`addr`** — unique identifier within the realm: a Windows SID or Linux UID. May be null if only `loginName` is known.
- **`loginName`** — the user's login name (e.g., `"jdoe"`). May be null if only `addr` is known.
- **`signature`** — a deduplication key stored in the database: set to `addr` if present, otherwise `loginName`. Together with `realm_id`, it must be unique per account.
- **`fullName`** — optional display name (e.g., `"John Doe"`).
- **`creationTime`** — optional epoch timestamp of account creation.
- **`OsAccountType`** — `UNKNOWN`, `SERVICE`, or `INTERACTIVE` (inner enum).
- **`OsAccountStatus`** — `UNKNOWN`, `ACTIVE`, `DISABLED`, or `NON_EXISTENT` (inner enum).
- **`OsAccountDbStatus`** — `ACTIVE`, `MERGED`, or `DELETED`; controls whether an account is returned by queries.
- **`OsAccountAttribute`** — inner class extending `AbstractAttribute`; stores host-specific or realm-wide account metadata using `BlackboardAttribute.Type` types.

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccount.java:35-409]()

### OsAccountRealm

`OsAccountRealm` defines the scope in which an `OsAccount` is unique. A realm can be domain-scoped (spanning multiple hosts) or host-scoped (local to a single host). Key fields:

- **`realmAddr`** — address of the realm, e.g., the domain SID `S-1-5-21-...` extracted from a user SID.
- **`realmName`** — human-readable name, e.g., a Windows domain name or `"local"` for Linux local realms.
- **`scopeHost`** — the `Host` this realm is local to; `null` for domain-scoped realms.
- **`scopeConfidence`** (`ScopeConfidence` enum) — `KNOWN` or `INFERRED`. Newly created realms from an unrecognized SID start as `INFERRED` until the registry is parsed.
- **`dbStatus`** (`RealmDbStatus` enum) — `ACTIVE`, `MERGED`, or `DELETED`.

`RealmScope` is a caller-supplied hint passed to creation methods (`LOCAL`, `DOMAIN`, `UNKNOWN`).

**Realm scope examples:**

```mermaid
graph TD
    subgraph "Domain-scoped realm (scopeHost = null)"
        DR["OsAccountRealm\nrealmAddr=S-1-5-21-111\nrealmName=CORP\nscopeHost=null"]
        DR --> DA1["OsAccount addr=S-1-5-21-111-1001"]
        DR --> DA2["OsAccount addr=S-1-5-21-111-1002"]
        DA1 -.->|"instance on"| H1["Host 1"]
        DA1 -.->|"instance on"| H2["Host 2"]
    end
    subgraph "Host-scoped realm (local)"
        LR["OsAccountRealm\nrealmName=local\nscopeHost=Host3"]
        LR --> LA1["OsAccount loginName=root"]
        LR --> LA2["OsAccount loginName=alice"]
        LA1 -.->|"instance on"| H3["Host 3"]
    end
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealm.java:39-209](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java:80-186]()

## OS Account Instances

`OsAccountInstance` records that a given `OsAccount` was found on a given `DataSource`. It is stored in `tsk_os_account_instances`. Instances are created when:

- A file with a known owner UID/SID is encountered during image ingestion
- A `DataArtifact` is created referencing an account
- Account information is explicitly parsed (e.g., registry hives) and recorded via `OsAccountManager.newOsAccountInstance()`

Each `OsAccountInstance` has an `OsAccountInstanceType` that encodes how significant the evidence is. The enum is ordered from most to least significant (lower ordinal = more significant). When a more-significant instance type is recorded for an (account, data source) pair, any cached lower-significance instance is replaced.

`OsAccountManager` maintains an internal `ConcurrentSkipListMap` cache (`osAccountInstanceCache`) keyed by `OsAccountInstanceKey(osAccountId, dataSourceObjId)` to avoid redundant database inserts.

**`OsAccountInstance` and its relationship to other entities:**

```mermaid
graph LR
    OsAccount["OsAccount\n(os_account_obj_id)"] -->|"1..N"| OsAccountInstance["OsAccountInstance\ntsk_os_account_instances"]
    DataSource["DataSource\n(data_source_obj_id)"] -->|"1..N"| OsAccountInstance
    OsAccountInstance --> InstanceType["OsAccountInstanceType\n(instance_type column)"]
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccountInstance.java:29-177](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java:700-825]()

## Account Management Operations

### Creating OS Accounts

`OsAccountManager` exposes the following public creation methods:

| Method | Purpose |
|---|---|
| `newWindowsOsAccount(sid, loginName, realmName, referringHost, realmScope)` | Create/retrieve a Windows account; resolves or creates the realm automatically |
| `newWindowsOsAccount(sid, loginName, realm)` | Create/retrieve a Windows account given a pre-resolved `OsAccountRealm` |
| `newLocalLinuxOsAccount(uid, loginName, referringHost)` | Create/retrieve a Linux local account; automatically creates a `"local"` realm for the host |

All creation methods follow an upsert pattern: they attempt an `INSERT`, and on `SQLException` (duplicate key) fall back to a `SELECT` by `addr` or `loginName`. This makes them safe to call repeatedly without creating duplicates.

Normalization applied on creation:
- SIDs are stored in **uppercase** (`Locale.ENGLISH`).
- Login names are stored in **lowercase**.
- Realm names are stored in **lowercase**.

For Windows well-known SIDs (e.g., `S-1-5-18` for `LocalSystem`), `WindowsAccountUtils.isWindowsWellKnownSid()` is checked and the canonical English login name and full name are substituted automatically.

### Querying OS Accounts

| Method | Returns |
|---|---|
| `getOsAccountByObjectId(long)` | Single `OsAccount` by TSK object ID |
| `getOsAccounts(Host)` | All active accounts with instances on data sources for a given host |
| `getOsAccountsByDataSourceObjId(long)` | All active accounts with instances on a specific data source |
| `getOsAccounts()` | All active accounts in the case |
| `getWindowsOsAccount(sid, loginName, realmName, host)` | Lookup a Windows account by SID or login/realm |

### Recording Account Instances

`OsAccountManager.newOsAccountInstance(OsAccount, DataSource, OsAccountInstanceType)` inserts a row into `tsk_os_account_instances` if one does not already exist. The internal cache `osAccountInstanceCache` is checked first to avoid redundant database round-trips.

### Account Attributes

`OsAccount.OsAccountAttribute` (an inner class of `OsAccount` extending `AbstractAttribute`) stores additional per-account metadata keyed by a `BlackboardAttribute.Type`. Attributes can optionally be scoped to a specific `Host`. They are stored in `tsk_os_account_attributes` and retrieved via `OsAccountManager.getOsAccountAttributes(OsAccount)` or `OsAccount.getExtendedOsAccountAttributes()`.

`OsAccountManager.updateStandardOsAccountAttributes()` updates the core fields (`fullName`, `OsAccountType`, `OsAccountStatus`, `creationTime`) directly on the `tsk_os_accounts` row.

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java:86-437](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java:638-898](), [bindings/java/src/org/sleuthkit/datamodel/OsAccount.java:418-530]()

## Host and Person Management

### HostManager

`HostManager` manages rows in `tsk_hosts`. Key operations:

| Method | Behavior |
|---|---|
| `newHost(String name)` | Insert host; returns existing host if name already exists (case-insensitive) |
| `newHost(String name, CaseDbTransaction)` | Same, within a supplied transaction; uses a savepoint for safe rollback on duplicate |
| `updateHostName(Host, String newName)` | Updates `name` column for `ACTIVE` hosts only |
| `deleteHost(String name)` | Deletes host if it has no dependent child rows (data sources, realm scopes, account attributes, address maps); throws `TskCoreException` otherwise |
| `getHostByName(String)` | Returns `Optional<Host>` for active hosts by case-insensitive name match |
| `getHostById(long)` | Returns `Optional<Host>` by primary key |
| `getAllHosts()` | Returns all `ACTIVE` hosts |
| `getHostByDataSource(DataSource)` | Returns the `Host` associated with a data source via `data_source_info.host_id` |
| `getDataSourcesForHost(Host)` | Lists all data sources for a host |
| `mergeHosts(Host sourceHost, Host destHost)` | Moves/merges all realms from source into dest; updates all FK references; marks source as `MERGED` |

`Host.HostDbStatus` can be `ACTIVE`, `MERGED`, or `DELETED`. Merged/deleted hosts are invisible to name-based lookups.

### PersonManager

`PersonManager` manages rows in `tsk_persons`. A `Person` is a named real-world individual who may own one or more hosts. Operations:

| Method | Behavior |
|---|---|
| `newPerson(String name)` | Insert person; returns existing if name already exists (case-insensitive) |
| `updatePerson(Person)` | Updates the `name` column |
| `deletePerson(String name)` | Deletes by case-insensitive name match |
| `getPerson(String name)` | Lookup by name |
| `getPerson(long id)` | Lookup by primary key |
| `getPersons()` | List all persons |
| `getHostsForPerson(Person)` | Lists hosts where `tsk_hosts.person_id` matches |
| `getHostsWithoutPersons()` | Lists hosts where `person_id IS NULL` |
| `getPersonForHost(Host)` | Returns `Optional<Person>` for a host's `person_id` |

### HostAddressManager

`HostAddressManager` manages `tsk_host_addresses` and related mapping tables. A `HostAddress` has a `HostAddressType` (`DNS_AUTO`, `IPV4`, `IPV6`, `HOSTNAME`) and a string value. Key operations:

| Method | Purpose |
|---|---|
| `newHostAddress(HostAddressType, String)` | Insert or retrieve an address record |
| `getHostAddress(HostAddressType, String)` | Lookup by type and address |
| `assignHostToAddress(Host, HostAddress, Long time, Content source)` | Inserts a row into `tsk_host_address_map` |
| `addUsage(Content, HostAddress)` | Records that a content item uses an address in `tsk_host_address_usage` |
| `addHostNameAndIpMapping(HostAddress dns, HostAddress ip, Long time, Content source)` | Inserts into `tsk_host_address_dns_ip_map` |
| `getHostsForAddress(HostAddress)` | Lists hosts mapped to a given address |
| `getHostAddressesForHost(Host)` | Lists all addresses mapped to a host |

Two Guava `Cache` instances (`recentHostAddressCache` and `hostAddressUsageCache`) are maintained for performance, each capped at 200,000 entries.

Sources: [bindings/java/src/org/sleuthkit/datamodel/HostManager.java:65-636](), [bindings/java/src/org/sleuthkit/datamodel/PersonManager.java:58-391](), [bindings/java/src/org/sleuthkit/datamodel/HostAddressManager.java:40-500]()

## Advanced Operations

### Account and Realm Merging

Merging occurs when duplicate entities are discovered as more data is parsed. Three triggers exist:

1. **Realm update triggers a merge** — `OsAccountManager.newWindowsOsAccount()` calls `OsAccountRealmManager.getAndUpdateWindowsRealm()`, which returns an `OsRealmUpdateResult`. If the update status is `OsRealmUpdateStatus.UPDATED`, `OsAccountManager` then checks for any other realm with the same name (but no address) or same address (but no name) and calls `OsAccountRealmManager.mergeRealms()` to consolidate.
2. **Explicit realm merge** — `OsAccountRealmManager.mergeRealms(srcRealm, destRealm, trans)` moves or merges all accounts from the source realm into the destination realm, then marks the source realm as `MERGED`.
3. **Host merge** — `HostManager.mergeHosts(sourceHost, destHost)` iterates all realms scoped to the source host and calls `OsAccountRealmManager.moveOrMergeRealm()` for each, then updates all FK columns in `data_source_info`, `tsk_os_account_attributes`, and `tsk_host_address_map`.

**Merge flow for realms:**

```mermaid
flowchart TD
    A["newWindowsOsAccount() called\nwith SID + realmName + referringHost"]
    B["getAndUpdateWindowsRealm()\nreturns OsRealmUpdateResult"]
    C{"OsRealmUpdateStatus\n== UPDATED?"}
    D["Check for anotherRealmWithSameName\nor anotherRealmWithSameAddr"]
    E{"Candidate\nfound?"}
    F["mergeRealms(candidate, updatedRealm, trans)\naccount rows updated:\nrealm_id => destRealm.id\nsrc realm db_status => MERGED"]
    G["Continue with account creation"]

    A --> B --> C
    C -- yes --> D --> E
    E -- yes --> F --> G
    E -- no --> G
    C -- no --> G
```

Account merging within `mergeRealms()`:
1. For each account in the source realm, find a matching account in the destination realm (by `addr` or `loginName`).
2. If a match exists, transfer all `tsk_os_account_instances` and `tsk_os_account_attributes` from the source account to the destination account, then mark the source as `MERGED`.
3. If no match exists, update the source account's `realm_id` to point to the destination realm.

Sources: [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java:154-257](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java:326-458](), [bindings/java/src/org/sleuthkit/datamodel/HostManager.java:486-636]()

### Windows SID Handling

`WindowsAccountUtils` is a package-private utility class that encapsulates all Windows-specific SID logic used by `OsAccountManager` and `OsAccountRealmManager`.

**Key utility methods:**

| Method | Purpose |
|---|---|
| `isWindowsUserSid(String sid)` | Returns `true` if the SID identifies a user (not a group). Checks against `GROUP_SIDS` set and `GROUP_SID_PREFIX` set, and filters known domain group suffixes (`DOMAIN_GROUP_SID_SUFFIX`). |
| `getWindowsRealmAddress(String sid)` | Extracts the domain SID from a user SID by stripping the last `-RID` component. |
| `isWindowsWellKnownSid(String sid)` | Checks if a SID is in the `WELL_KNOWN_SID_INFO` map. |
| `getWindowsWellKnownSidLoginName(String sid)` | Returns the canonical English login name for a well-known SID. |
| `getWindowsWellKnownSidFullName(String sid)` | Returns the full display name for a well-known SID. |
| `getWindowsWellKnownSidRealmName(String sid)` | Returns the realm name associated with a well-known SID. |
| `isWindowsWellKnownAccountName(String loginName, String realmName)` | Checks if a login/realm name pair corresponds to a well-known account. |
| `toWellknownEnglishLoginName(String loginName)` | Translates localized login names for well-known accounts back to canonical English. |
| `toWellknownEnglishRealmName(String realmName)` | Same, for realm names. |

**SID filtering logic:**

The `WINDOWS_NULL_SID` constant (`S-1-0-0`) is treated as blank throughout and excluded from all lookups. Group SIDs are filtered using three sets:

- `GROUP_SIDS` — exact-match SIDs that are always groups (e.g., `S-1-1-0` Everyone)
- `GROUP_SID_PREFIX` — prefix-match group SIDs (e.g., `S-1-5-32` Builtin)
- `DOMAIN_GROUP_SID_SUFFIX` — suffixes that indicate domain group RIDs (e.g., `-512` Domain Admins)

Any SID that matches these is rejected by `isWindowsUserSid()`, causing `OsAccountManager.newWindowsOsAccount()` to throw `NotUserSIDException`.

**`WellKnownSidInfo` inner class** encapsulates `realmAddr`, `realmName`, `loginName`, `description`, and a `isUserSID` flag for each well-known SID entry in the static `WELL_KNOWN_SID_INFO` map.

Sources: [bindings/java/src/org/sleuthkit/datamodel/WindowsAccountUtils.java:43-521](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountManager.java:154-204](), [bindings/java/src/org/sleuthkit/datamodel/OsAccountRealmManager.java:80-161]()

## Event Notifications

All manager classes publish `TskEvent` instances via `SleuthkitCase.fireTSKEvent()` after writes. Events are defined as static inner classes of the `TskEvent` interface:

| Event class | Fired by | Payload |
|---|---|---|
| `TskEvent.OsAccountsAddedTskEvent` | `OsAccountManager` | `List<OsAccount>` |
| `TskEvent.OsAccountsUpdatedTskEvent` | `OsAccountManager` | `List<OsAccount>` |
| `TskEvent.OsAcctInstancesAddedTskEvent` | `OsAccountManager` | `List<OsAccountInstance>` |
| `TskEvent.HostsAddedTskEvent` | `HostManager` (via `CaseDbTransaction.registerAddedHost`) | `List<Host>` |
| `TskEvent.HostsUpdatedTskEvent` | `HostManager` | `List<Host>` |
| `TskEvent.HostsDeletedTskEvent` | `HostManager` | `List<Long>` (host IDs) |
| `TskEvent.PersonsAddedTskEvent` | `PersonManager` | `List<Person>` |
| `TskEvent.PersonsUpdatedTskEvent` | `PersonManager` | `List<Person>` |
| `TskEvent.PersonsDeletedTskEvent` | `PersonManager` | `List<Long>` (person IDs) |

All event classes extend the abstract `TskObjectsEvent<T>` superclass and expose their payload via `getDataModelObjects()` or a type-specific getter.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TskEvent.java:147-400]()

## Database Schema

The Account Management entities are stored in the following database tables:

```mermaid
erDiagram
    tsk_persons ||--o{ tsk_hosts : "has"
    tsk_hosts ||--o{ tsk_os_account_realms : "scopes"
    tsk_hosts ||--o{ tsk_host_addresses : "has"
    tsk_hosts ||--o{ tsk_host_address_map : "maps"
    tsk_os_account_realms ||--o{ tsk_os_accounts : "contains"
    tsk_os_accounts ||--o{ tsk_os_account_attributes : "has"
    tsk_os_accounts ||--o{ tsk_os_account_instances : "appears_as"
    
    tsk_persons {
        long id PK
        string name
    }
    
    tsk_hosts {
        long id PK
        string name
        int db_status
        long person_id FK
        long merged_into FK
    }
    
    tsk_os_account_realms {
        long id PK
        string realm_name
        string realm_addr
        string realm_signature
        long scope_host_id FK
        int scope_confidence
        int db_status
        long merged_into FK
    }
    
    tsk_os_accounts {
        long os_account_obj_id PK
        string login_name
        string full_name
        long realm_id FK
        string addr
        string signature
        int status
        int type
        long created_date
        int db_status
        long merged_into FK
    }
    
    tsk_os_account_instances {
        long id PK
        long os_account_obj_id FK
        long data_source_obj_id FK
        int instance_type
    }
    
    tsk_host_addresses {
        long id PK
        int address_type
        string address
    }
    
    tsk_host_address_map {
        long id PK
        long host_id FK
        long addr_obj_id FK
        long source_obj_id FK
        long time
    }
    
    tsk_os_account_attributes {
        long id PK
        long os_account_obj_id FK
        long host_id FK
        long source_obj_id FK
        int attribute_type_id
        int value_type
        string value_text
        long value_int64
        double value_double
    }
```

These tables are created during case database initialization and are indexed for efficient querying.

Sources: [bindings/java/src/org/sleuthkit/datamodel/CaseDatabaseFactory.java:449-553]()

---

# Page: Communications Analysis

# Communications Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/doxygen/communications.dox](bindings/java/doxygen/communications.dox)
- [bindings/java/src/org/sleuthkit/datamodel/Account.java](bindings/java/src/org/sleuthkit/datamodel/Account.java)
- [bindings/java/src/org/sleuthkit/datamodel/AccountDeviceInstance.java](bindings/java/src/org/sleuthkit/datamodel/AccountDeviceInstance.java)
- [bindings/java/src/org/sleuthkit/datamodel/AccountFileInstance.java](bindings/java/src/org/sleuthkit/datamodel/AccountFileInstance.java)
- [bindings/java/src/org/sleuthkit/datamodel/AccountPair.java](bindings/java/src/org/sleuthkit/datamodel/AccountPair.java)
- [bindings/java/src/org/sleuthkit/datamodel/CommManagerSqlStringUtils.java](bindings/java/src/org/sleuthkit/datamodel/CommManagerSqlStringUtils.java)
- [bindings/java/src/org/sleuthkit/datamodel/CommunicationsFilter.java](bindings/java/src/org/sleuthkit/datamodel/CommunicationsFilter.java)
- [bindings/java/src/org/sleuthkit/datamodel/CommunicationsManager.java](bindings/java/src/org/sleuthkit/datamodel/CommunicationsManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/Relationship.java](bindings/java/src/org/sleuthkit/datamodel/Relationship.java)
- [bindings/java/test/org/sleuthkit/datamodel/CommunicationsManagerTest.java](bindings/java/test/org/sleuthkit/datamodel/CommunicationsManagerTest.java)

</details>



## Purpose and Scope

This document describes The Sleuth Kit's communications analysis system, which models, stores, and analyzes communications data between various entities found during digital forensic investigations. The system enables the representation of accounts (such as email addresses, phone numbers, social media accounts), their relationships (messages, calls, contacts), and provides querying capabilities with sophisticated filtering options. For information about the overall Java API, see [Java API](#3).

## Core Concepts

### Account System

The account system forms the foundation of the communications analysis framework, modeling digital identities found during an investigation.

```mermaid
classDiagram
    class Account {
        -long account_id
        -Account.Type accountType
        -String typeSpecificID
        +getAccountID()
        +getAccountType()
        +getTypeSpecificID()
    }
    
    class "Account.Type" {
        -String typeName
        -String displayName
        +CREDIT_CARD
        +DEVICE
        +PHONE
        +EMAIL
        +FACEBOOK
        +TWITTER
        +getTypeName()
        +getDisplayName()
    }
    
    class AccountFileInstance {
        -BlackboardArtifact artifact
        -Account account
        +getAccount()
        +getFile()
        +getAttribute()
        +addAttribute()
    }
    
    class AccountDeviceInstance {
        -Account account
        -String deviceID
        +getAccount()
        +getDeviceId()
    }
    
    Account -- "Account.Type" : has
    AccountFileInstance -- Account : references
    AccountDeviceInstance -- Account : references
```

**Account**: Represents an entity with a type and unique identifier. The primary unit in the communications model.

**Account.Type**: Represents the category of account, with predefined types including:
- EMAIL - For email addresses
- PHONE - For phone numbers
- DEVICE - For representing the device itself
- CREDIT_CARD - For credit card numbers
- Various social media platforms (FACEBOOK, TWITTER, INSTAGRAM, etc.)

**AccountFileInstance**: Represents an instance of an account found in a specific file or content. Creates a TSK_ACCOUNT blackboard artifact.

**AccountDeviceInstance**: Represents an account associated with a specific device or data source.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Account.java](), [bindings/java/src/org/sleuthkit/datamodel/AccountFileInstance.java](), [bindings/java/src/org/sleuthkit/datamodel/AccountDeviceInstance.java]()

### Relationships Between Accounts

```mermaid
classDiagram
    class Relationship {
    }
    
    class "Relationship.Type" {
        -String displayName
        -String typeName
        -int typeID
        +MESSAGE
        +CALL_LOG
        +CONTACT
        +getTypeID()
        +getTypeName()
        +getDisplayName()
        +isCreatableFrom(BlackboardArtifact)
    }
    
    class AccountPair {
        -AccountDeviceInstance account1
        -AccountDeviceInstance account2
        +getFirst()
        +getSecond()
    }
    
    Relationship -- "Relationship.Type" : has
    AccountPair -- AccountDeviceInstance : contains 2
```

**Relationship**: Represents a connection between two accounts, derived from digital evidence.

**Relationship.Type**: The type of relationship between accounts:
- MESSAGE - Email messages or text messages
- CALL_LOG - Phone call records
- CONTACT - Address book entries

**AccountPair**: Represents an unordered pair of account device instances, used to track relationships. (A→B is the same as B→A)

Sources: [bindings/java/src/org/sleuthkit/datamodel/Relationship.java](), [bindings/java/src/org/sleuthkit/datamodel/AccountPair.java]()

### Account Hierarchical Organization

```mermaid
graph TD
    A["Account<br>(Email, Phone, etc.)"] --- B["AccountDeviceInstance<br>(Account on specific device)"]
    B --- C["AccountFileInstance<br>(Account in specific file)"]
    
    subgraph "1:M Relationship"
        A --- B
    end
    
    subgraph "1:N Relationship"
        B --- C
    end
```

This diagram shows the hierarchical relationship between the account classes:
- One Account can exist on multiple devices (AccountDeviceInstance)
- One AccountDeviceInstance can be found in multiple files (AccountFileInstance)

## Communications Manager

The CommunicationsManager is the central interface for working with accounts and relationships. It provides methods for creating accounts, managing relationships, and querying the communications data.

```mermaid
classDiagram
    class CommunicationsManager {
        -SleuthkitCase db
        -Map accountTypeToTypeIdMap
        -Map typeNameToAccountTypeMap
        +createAccountFileInstance()
        +addAccountType()
        +getAccount()
        +addRelationships()
        +getAccountDeviceInstancesWithRelationships()
        +getRelationshipSources()
        +getRelatedAccountDeviceInstances()
        +getRelationshipCountsPairwise()
    }
    
    class CommunicationsFilter {
        -List~SubFilter~ andFilters
        +addAndFilter()
        +getAndFilters()
    }
    
    class "CommunicationsFilter.SubFilter" {
        <<abstract>>
        +getDescription()
        +getSQL()
    }
    
    CommunicationsFilter -- "CommunicationsFilter.SubFilter" : contains
    CommunicationsManager .. CommunicationsFilter : uses
```

### Key Methods

1. **Account Management**:
   - `createAccountFileInstance()`: Records that an account was used in a specific file
   - `addAccountType()`: Add a custom account type
   - `getAccount()`: Retrieve an account by type and ID

2. **Relationship Management**:
   - `addRelationships()`: Adds relationships between accounts based on artifacts

3. **Query Methods**:
   - `getAccountDeviceInstancesWithRelationships()`: Get accounts with relationships
   - `getRelationshipSources()`: Get evidence sources for relationships
   - `getRelatedAccountDeviceInstances()`: Get accounts related to a specific account
   - `getRelationshipCountsPairwise()`: Count relationships between pairs of accounts

Sources: [bindings/java/src/org/sleuthkit/datamodel/CommunicationsManager.java]()

## Communications Filters

The CommunicationsFilter system allows for sophisticated filtering of communication data. Multiple filters can be combined using AND logic to narrow query results.

```mermaid
graph TD
    CF["CommunicationsFilter"] --> SF["SubFilter<br>(abstract)"]
    SF --> RTF["RelationshipTypeFilter<br>(message, call, contact)"]
    SF --> DRF["DateRangeFilter<br>(time range)"]
    SF --> ATF["AccountTypeFilter<br>(email, phone, etc)"]
    SF --> DF["DeviceFilter<br>(specific devices)"]
    SF --> MRF["MostRecentFilter<br>(limit results)"]
```

### Filter Types

| Filter Type | Purpose | Example Use Case |
|-------------|---------|-----------------|
| RelationshipTypeFilter | Filters by relationship type | Show only messages, exclude calls |
| DateRangeFilter | Filters by date range | Show communications between Jan 1 and Mar 1 |
| AccountTypeFilter | Filters by account type | Show only email accounts |
| DeviceFilter | Filters by device ID | Show only accounts on a specific device |
| MostRecentFilter | Limits to most recent relationships | Show only the 10 most recent communications |

### Using Filters

Filters can be combined to create complex queries:

```java
// Example of combining filters (pseudocode)
CommunicationsFilter filter = new CommunicationsFilter();
filter.addAndFilter(new DeviceFilter(Arrays.asList(deviceId)));
filter.addAndFilter(new AccountTypeFilter(Arrays.asList(Account.Type.EMAIL)));
filter.addAndFilter(new DateRangeFilter(startDate, endDate));
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/CommunicationsFilter.java]()

## Workflow: Adding Communication Data

The process of adding communication data to the database involves three main steps:

```mermaid
sequenceDiagram
    participant Module as "Analysis Module"
    participant CM as "CommunicationsManager"
    participant DB as "Database"
    
    Module->>CM: 1. createAccountFileInstance(accountType, accountID, ...)
    CM->>DB: Create/Get Account
    CM->>DB: Create BlackboardArtifact (TSK_ACCOUNT)
    CM-->>Module: Return AccountFileInstance
    
    Module->>DB: 2. Create source artifact (TSK_MESSAGE, TSK_CALLLOG, etc.)
    
    Module->>CM: 3. addRelationships(sender, recipients, sourceArtifact, ...)
    CM->>DB: Create relationships between accounts
```

### 1. Creating Account Instances

For each account found in a file, call `createAccountFileInstance()` to create or retrieve the Account and create an artifact to document where it was found:

```java
// For normal accounts (email, phone, etc.)
AccountFileInstance emailAccount = commsMgr.createAccountFileInstance(
    Account.Type.EMAIL, 
    "user@example.com", 
    "Module Name", 
    sourceFile,
    attributes,
    ingestJobId
);

// For device accounts
AccountFileInstance deviceAccount = commsMgr.createAccountFileInstance(
    Account.Type.DEVICE,
    dataSource.getDeviceId(), 
    "Module Name", 
    sourceFile
);
```

### 2. Creating Relationship Source Artifacts

Create the appropriate BlackboardArtifact that represents the communication:

- TSK_MESSAGE for text/chat messages
- TSK_EMAIL_MSG for email messages
- TSK_CALLLOG for phone calls
- TSK_CONTACT for address book entries

### 3. Adding Relationships

Finally, call `addRelationships()` to create the relationships between accounts:

```java
commsMgr.addRelationships(
    senderAccountInstance,
    recipientAccountInstances,
    sourceArtifact,
    Relationship.Type.MESSAGE,
    timestamp
);
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/CommunicationsManager.java:263-313](), [bindings/java/doxygen/communications.dox:46-76]()

## Workflow: Querying Communications

The system provides several ways to query the communications data:

```mermaid
graph TD
    subgraph "Query Methods"
        A["getAccountDeviceInstancesWithRelationships()"] 
        B["getRelationshipSources()"]
        C["getRelatedAccountDeviceInstances()"]
        D["getRelationshipCountsPairwise()"]
    end

    subgraph "Parameters"
        E["CommunicationsFilter"]
        F["AccountDeviceInstance(s)"]
    end

    F --> B
    F --> C
    F --> D
    E --> A
    E --> B
    E --> C
    E --> D
```

### Example Queries

1. **Find all accounts with communications**:
   ```java
   List<AccountDeviceInstance> accounts = commsMgr.getAccountDeviceInstancesWithRelationships(filter);
   ```

2. **Find the evidence (sources) of communication between two accounts**:
   ```java
   List<Content> sources = commsMgr.getRelationshipSources(account1, account2, filter);
   ```

3. **Find all accounts related to a specific account**:
   ```java
   List<AccountDeviceInstance> relatedAccounts = commsMgr.getRelatedAccountDeviceInstances(account, filter);
   ```

4. **Count relationships between pairs of accounts**:
   ```java
   Map<AccountPair, Long> counts = commsMgr.getRelationshipCountsPairwise(accountSet, filter);
   ```

Sources: [bindings/java/src/org/sleuthkit/datamodel/CommunicationsManager.java:658-747](), [bindings/java/src/org/sleuthkit/datamodel/CommunicationsManager.java:768-856](), [bindings/java/test/org/sleuthkit/datamodel/CommunicationsManagerTest.java:505-602]()

## Data Model

The communications analysis system is built upon the existing Sleuth Kit database structure, with additional tables to store accounts, account types, and relationships.

```mermaid
erDiagram
    accounts {
        int account_id PK
        int account_type_id FK
        string account_unique_identifier
    }
    
    account_types {
        int account_type_id PK
        string type_name
        string display_name
    }
    
    account_relationships {
        int relationship_id PK
        int account1_id FK
        int account2_id FK
        int relationship_source_obj_id
        long date_time
        int relationship_type FK
        long data_source_obj_id FK
    }
    
    blackboard_artifacts {
        long artifact_id PK
        long obj_id FK
        int artifact_type_id FK
    }
    
    accounts ||--o{ account_relationships : "participates in"
    account_types ||--o{ accounts : "categorizes"
    blackboard_artifacts ||--o{ account_relationships : "documents"
```

The database schema stores:
- Account types (email, phone, social media, etc.)
- Accounts with their unique identifiers
- Relationships between accounts
- Links to the source artifacts that document these relationships

Sources: [bindings/java/doxygen/communications.dox:110-114]()

## Helper APIs

For convenience, a CommunicationArtifactsHelper class exists to simplify the process of creating communication artifacts, accounts, and relationships:

```mermaid
graph TD
    CAH["CommunicationArtifactsHelper"] --> AA["addContact()"]
    CAH --> AB["addCalllog()"]
    CAH --> AC["addMessage()"]
    CAH --> AD["addAttachments()"]
    
    AA --> CA["Create TSK_CONTACT artifact"]
    AA --> CB["Create contact accounts"]
    AA --> CC["Create relationships"]
    
    AB --> CD["Create TSK_CALLLOG artifact"]
    AB --> CE["Create caller/callee accounts"]
    AB --> CF["Create relationships"]
    
    AC --> CG["Create TSK_MESSAGE artifact"]
    AC --> CH["Create sender/recipient accounts"]
    AC --> CI["Create relationships"]
```

The helper APIs handle all the necessary steps (creating artifacts, accounts, and relationships) with a single method call, making it easier to add communication data.

Sources: [bindings/java/doxygen/communications.dox:83-109]()

---

# Page: Tagging and Scoring

# Tagging and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/doxygen/artifact_catalog.dox](bindings/java/doxygen/artifact_catalog.dox)
- [bindings/java/src/org/sleuthkit/datamodel/AnalysisResult.java](bindings/java/src/org/sleuthkit/datamodel/AnalysisResult.java)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifactTag.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifactTag.java)
- [bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java](bindings/java/src/org/sleuthkit/datamodel/BlackboardAttribute.java)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties](bindings/java/src/org/sleuthkit/datamodel/Bundle.properties)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties-MERGED](bindings/java/src/org/sleuthkit/datamodel/Bundle.properties-MERGED)
- [bindings/java/src/org/sleuthkit/datamodel/Bundle_ja.properties](bindings/java/src/org/sleuthkit/datamodel/Bundle_ja.properties)
- [bindings/java/src/org/sleuthkit/datamodel/ContentTag.java](bindings/java/src/org/sleuthkit/datamodel/ContentTag.java)
- [bindings/java/src/org/sleuthkit/datamodel/DataArtifact.java](bindings/java/src/org/sleuthkit/datamodel/DataArtifact.java)
- [bindings/java/src/org/sleuthkit/datamodel/OSInfo.java](bindings/java/src/org/sleuthkit/datamodel/OSInfo.java)
- [bindings/java/src/org/sleuthkit/datamodel/OSUtility.java](bindings/java/src/org/sleuthkit/datamodel/OSUtility.java)
- [bindings/java/src/org/sleuthkit/datamodel/Score.java](bindings/java/src/org/sleuthkit/datamodel/Score.java)
- [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java](bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/Tag.java](bindings/java/src/org/sleuthkit/datamodel/Tag.java)
- [bindings/java/src/org/sleuthkit/datamodel/TagName.java](bindings/java/src/org/sleuthkit/datamodel/TagName.java)
- [bindings/java/src/org/sleuthkit/datamodel/TagSet.java](bindings/java/src/org/sleuthkit/datamodel/TagSet.java)
- [bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java](bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java)
- [bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java](bindings/java/src/org/sleuthkit/datamodel/TimelineEventType.java)
- [bindings/java/src/org/sleuthkit/datamodel/TskData.java](bindings/java/src/org/sleuthkit/datamodel/TskData.java)
- [bindings/java/src/org/sleuthkit/datamodel/localization/lastupdated.properties](bindings/java/src/org/sleuthkit/datamodel/localization/lastupdated.properties)
- [bindings/java/test/org/sleuthkit/datamodel/ArtifactTest.java](bindings/java/test/org/sleuthkit/datamodel/ArtifactTest.java)

</details>



## Overview

This page covers two related subsystems in the Sleuth Kit Java API:

- **Tagging** — annotating `Content` objects and `BlackboardArtifact` objects with named, colored labels (`TagName`) organized into named groups (`TagSet`), managed by `TaggingManager`.
- **Scoring** — assigning relevance scores to objects through `AnalysisResult` artifacts and computing per-object aggregate scores, managed by `ScoringManager`.

Both subsystems operate on top of the artifact and content models. For the blackboard and artifact types, see [Blackboard and Artifacts System](#3.2). For the `Content` hierarchy, see [Content and File Model](#3.1).

---

## Tagging

### Data Model

**Class hierarchy for tags:**

```mermaid
classDiagram
    class Tag {
        +long tagID
        +TagName name
        +String comment
        +String userName
        +getId()
        +getName()
        +getComment()
        +getUserName()
    }

    class ContentTag {
        +Content content
        +long beginByteOffset
        +long endByteOffset
        +getContent()
        +hasByteExtent()
        +getBeginByteOffset()
        +getEndByteOffset()
    }

    class BlackboardArtifactTag {
        +BlackboardArtifact artifact
        +Content content
        +getArtifact()
        +getContent()
    }

    class TagName {
        +long id
        +String displayName
        +String description
        +HTML_COLOR color
        +TskData.TagType tagType
        +long tagSetId
        +int rank
    }

    class TagSet {
        +long id
        +String setName
        +List~TagName~ tagNameList
        +getName()
        +getTagNames()
        +getId()
    }

    Tag <|-- ContentTag
    Tag <|-- BlackboardArtifactTag
    Tag --> TagName : "uses"
    TagName --> TagSet : "belongs to (optional)"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/Tag.java:25-60](), [bindings/java/src/org/sleuthkit/datamodel/ContentTag.java:25-74](), [bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifactTag.java:25-55](), [bindings/java/src/org/sleuthkit/datamodel/TagName.java:30-180](), [bindings/java/src/org/sleuthkit/datamodel/TagSet.java:30-110]()

---

### TagName Properties

A `TagName` is the definition of a label. Each `TagName` has an associated `TskData.TagType` that indicates its forensic significance:

| `TskData.TagType` | Display Name | Meaning |
|---|---|---|
| `unknown` | Unknown | Default, unclassified |
| `known` | Known | Item is known-good |
| `knownBad` | Notable | Item is flagged as notable/bad |
| `suspicious` | Suspicious | Item is suspicious |

Tags are displayed with an `HTML_COLOR` value. The supported colors are: `NONE`, `WHITE`, `SILVER`, `GRAY`, `BLACK`, `RED`, `MAROON`, `YELLOW`, `OLIVE`, `LIME`, `GREEN`, `AQUA`, `TEAL`, `BLUE`, `NAVY`, `FUCHSIA`, `PURPLE`.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TagName.java:34-83](), [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties:287-291]()

---

### TagSet and Exclusivity

A `TagSet` is a named, ordered collection of `TagName` objects. Within a `TagSet`, the `rank` field on each `TagName` determines order.

**TagSet exclusivity rule:** When a `TagName` that belongs to a `TagSet` is applied to an artifact or content item, `TaggingManager` automatically removes any existing tags from that same `TagSet` on the same item before adding the new one. This implements single-choice ("radio button") semantics within a set.

This logic is implemented in `addArtifactTag`:

[bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java:264-350]()

---

### TaggingManager API

`TaggingManager` is the central class for creating, querying, and deleting tags and tag sets. It is obtained via `SleuthkitCase.getTaggingManager()`.

**Tag set operations:**

| Method | Description |
|---|---|
| `getTagSets()` | Returns all `TagSet` objects in the case |
| `addTagSet(String name, List<TagName> tagNames)` | Creates a new `TagSet` and assigns `TagName` ranks |
| `deleteTagSet(TagSet tagSet)` | Deletes a `TagSet`; fails if any of its `TagName`s are in use |
| `getTagSet(TagName tagName)` | Returns the `TagSet` a given `TagName` belongs to, or `null` |
| `getTagSet(long id)` | Returns the `TagSet` by its database ID |

**Artifact tag operations:**

| Method | Return Type | Description |
|---|---|---|
| `addArtifactTag(BlackboardArtifact, TagName, String comment)` | `BlackboardArtifactTagChange` | Applies a tag to a `BlackboardArtifact`; enforces `TagSet` exclusivity |

The `BlackboardArtifactTagChange` return value contains both the newly created `BlackboardArtifactTag` and a list of any tags that were removed due to `TagSet` exclusivity.

Sources: [bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java:41-450]()

---

### Database Schema for Tagging

```mermaid
erDiagram
    tsk_tag_sets {
        int tag_set_id PK
        string name
    }

    tag_names {
        int tag_name_id PK
        string display_name
        string description
        string color
        int knownStatus
        int tag_set_id FK
        int rank
    }

    content_tag {
        int tag_id PK
        int obj_id FK
        int tag_name_id FK
        string comment
        int examiner_id FK
        int begin_byte_offset
        int end_byte_offset
    }

    blackboard_artifact_tags {
        int tag_id PK
        int artifact_id FK
        int tag_name_id FK
        string comment
        int examiner_id FK
    }

    tsk_tag_sets ||--o{ tag_names : "groups"
    tag_names ||--o{ content_tag : "applied via"
    tag_names ||--o{ blackboard_artifact_tags : "applied via"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java:61-250]()

---

### Tagging Flow

**Diagram: How TaggingManager creates an artifact tag**

```mermaid
sequenceDiagram
    participant Caller
    participant TaggingManager
    participant DB as "tsk_aggregate_score / blackboard_artifact_tags"

    Caller->>TaggingManager: "addArtifactTag(artifact, tagName, comment)"
    TaggingManager->>DB: "SELECT existing tags from same TagSet"
    alt "TagName belongs to a TagSet"
        TaggingManager->>DB: "DELETE existing tags from same TagSet"
    end
    TaggingManager->>DB: "INSERT INTO blackboard_artifact_tags"
    TaggingManager-->>Caller: "BlackboardArtifactTagChange (new tag + removed tags)"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java:264-350]()

---

## Scoring

### Score Data Model

A `Score` is a pair of two enumerations: `Significance` and `Priority`.

**`Significance` — how notable the item is:**

| Value | ID | Meaning |
|---|---|---|
| `UNKNOWN` | 0 | No significance assigned yet |
| `LIKELY_NONE` | 8 | Likely not notable (low confidence) |
| `LIKELY_NOTABLE` | 9 | Likely notable / suspicious (low confidence) |
| `NONE` | 18 | Confirmed not notable |
| `NOTABLE` | 19 | Confirmed notable / bad |

The ranking order for aggregate computation is: `NOTABLE > NONE > LIKELY_NOTABLE > LIKELY_NONE > UNKNOWN`

**`Priority` — who set the score:**

| Value | Meaning |
|---|---|
| `NORMAL` | Set by analysis module (default) |
| `OVERRIDE` | Set by user to correct a false positive or false negative |

An `OVERRIDE` priority score takes precedence over all `NORMAL` priority scores when computing the aggregate.

Sources: [bindings/java/src/org/sleuthkit/datamodel/Score.java:64-200](), [bindings/java/src/org/sleuthkit/datamodel/Bundle.properties:420-426]()

---

### AnalysisResult and Individual Scores

Each `AnalysisResult` (a subtype of `BlackboardArtifact`) carries its own `Score`. When an analysis module posts a result, it specifies a score representing how confident it is in the relevance of the finding.

**`AnalysisResult` fields related to scoring:**

| Field | Type | Purpose |
|---|---|---|
| `score` | `Score` | The score assigned by the module that produced this result |
| `conclusion` | `String` | Human-readable interpretation of the result |
| `configuration` | `String` | Module configuration at time of analysis |
| `justification` | `String` | Why this score was chosen |

[bindings/java/src/org/sleuthkit/datamodel/AnalysisResult.java:28-80]()

---

### Aggregate Score

The aggregate score for a `Content` object or `BlackboardArtifact` is the computed combination of the scores from all its `AnalysisResult` children. It is stored in the `tsk_aggregate_score` table and managed by `ScoringManager`.

**Aggregation rules:**
- `OVERRIDE` priority scores take precedence over all `NORMAL` priority scores.
- Among `NORMAL` scores, the highest `Significance` wins.
- If no score is found, `Score.SCORE_UNKNOWN` is returned.

Both `Content` objects and `BlackboardArtifact` objects expose aggregate scores through the `Content` interface:

```java
// From BlackboardArtifact.java
public Score getAggregateScore() throws TskCoreException {
    return sleuthkitCase.getScoringManager().getAggregateScore(artifactObjId);
}
```

[bindings/java/src/org/sleuthkit/datamodel/BlackboardArtifact.java:581-585]()

---

### ScoringManager API

`ScoringManager` is obtained via `SleuthkitCase.getScoringManager()`.

| Method | Description |
|---|---|
| `getAggregateScore(long objId)` | Returns the aggregate `Score` for one object; returns `SCORE_UNKNOWN` if not found |
| `getAggregateScores(List<Long> objIds)` | Batch version; returns `Map<Long, Score>` with `SCORE_UNKNOWN` for missing entries |

The private `setAggregateScore(long objId, Long dataSourceObjectId, Score score, boolean updateOnly, CaseDbTransaction)` method handles both the initial insert and subsequent updates. It uses `INSERT ... ON CONFLICT DO UPDATE` semantics on both SQLite and PostgreSQL.

Sources: [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java:45-221]()

---

### Database Schema for Scoring

```mermaid
erDiagram
    tsk_aggregate_score {
        int obj_id PK_FK
        int data_source_obj_id FK
        int significance
        int priority
    }

    tsk_objects {
        int obj_id PK
    }

    blackboard_artifacts {
        int artifact_obj_id FK
        int obj_id FK
    }

    tsk_objects ||--|| tsk_aggregate_score : "one score per object"
    blackboard_artifacts ||--o{ tsk_aggregate_score : "artifact has aggregate score"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java:88-220]()

---

### Scoring Flow

**Diagram: How scores flow from AnalysisResults to the aggregate**

```mermaid
flowchart TD
    M1["AnalysisModule1"] -- "Score(NOTABLE, NORMAL)" --> AR1["AnalysisResult 1\n(BlackboardArtifact)"]
    M2["AnalysisModule2"] -- "Score(LIKELY_NOTABLE, NORMAL)" --> AR2["AnalysisResult 2\n(BlackboardArtifact)"]
    AR1 --> SM["ScoringManager\n.setAggregateScore()"]
    AR2 --> SM
    SM -- "INSERT/UPDATE" --> TAS["tsk_aggregate_score\n(obj_id, significance, priority)"]
    TAS -- "getAggregateScore(objId)" --> SCORE["Score(NOTABLE, NORMAL)"]
    SCORE --> CLIENT["Caller / UI"]
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java:163-221](), [bindings/java/src/org/sleuthkit/datamodel/AnalysisResult.java:28-60]()

---

## Class and Module Map

**Diagram: How tagging and scoring classes map to the SleuthkitCase facade**

```mermaid
classDiagram
    class SleuthkitCase {
        +getTaggingManager() TaggingManager
        +getScoringManager() ScoringManager
        +getBlackboard() Blackboard
    }

    class TaggingManager {
        -SleuthkitCase skCase
        +getTagSets()
        +addTagSet()
        +deleteTagSet()
        +addArtifactTag()
        +addContentTag()
        +deleteArtifactTag()
        +deleteContentTag()
    }

    class ScoringManager {
        -SleuthkitCase db
        +getAggregateScore(long objId)
        +getAggregateScores(List objIds)
        -setAggregateScore(...)
    }

    class AnalysisResult {
        +Score score
        +String conclusion
        +String configuration
        +String justification
        +getScore()
        +getConclusion()
    }

    class Score {
        +Significance significance
        +Priority priority
    }

    class TagSet {
        +long id
        +String setName
        +List~TagName~ tagNameList
    }

    class TagName {
        +long id
        +String displayName
        +TskData.TagType tagType
        +long tagSetId
        +int rank
    }

    SleuthkitCase --> TaggingManager : "creates"
    SleuthkitCase --> ScoringManager : "creates"
    TaggingManager --> TagSet : "manages"
    TaggingManager --> TagName : "manages"
    ScoringManager --> Score : "reads/writes"
    AnalysisResult --> Score : "carries"
    ScoringManager ..> AnalysisResult : "aggregates scores from"
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/TaggingManager.java:41-55](), [bindings/java/src/org/sleuthkit/datamodel/ScoringManager.java:45-60](), [bindings/java/src/org/sleuthkit/datamodel/AnalysisResult.java:28-60](), [bindings/java/src/org/sleuthkit/datamodel/Score.java:64-200]()

---

## Summary Table

| Concept | Java Class(es) | DB Table(s) |
|---|---|---|
| Tag definition | `TagName` | `tag_names` |
| Tag group | `TagSet` | `tsk_tag_sets` |
| Tag on a file/content | `ContentTag` | `content_tag` |
| Tag on an artifact | `BlackboardArtifactTag` | `blackboard_artifact_tags` |
| Tag CRUD API | `TaggingManager` | — |
| Per-result score | `Score` (on `AnalysisResult`) | `blackboard_artifacts` (via score column) |
| Aggregate score | `Score` (from `ScoringManager`) | `tsk_aggregate_score` |
| Score computation API | `ScoringManager` | — |
| Score significance levels | `Score.Significance` | stored as int (0,8,9,18,19) |
| Score priority levels | `Score.Priority` | stored as int |

---

# Page: Core C/C++ Components

# Core C/C++ Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API-CHANGES.txt](API-CHANGES.txt)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [test/tsk/fs/test_ffs.cpp](test/tsk/fs/test_ffs.cpp)
- [tools/hashtools/hfind.cpp](tools/hashtools/hfind.cpp)
- [tsk/base/mymalloc.c](tsk/base/mymalloc.c)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [tsk/fs/btrfs.cpp](tsk/fs/btrfs.cpp)
- [tsk/fs/fs_open.c](tsk/fs/fs_open.c)
- [tsk/fs/fs_types.c](tsk/fs/fs_types.c)
- [tsk/fs/lzvn.c](tsk/fs/lzvn.c)
- [tsk/fs/lzvn.h](tsk/fs/lzvn.h)
- [tsk/fs/ntfs_dent.cpp](tsk/fs/ntfs_dent.cpp)
- [tsk/fs/rawfs.c](tsk/fs/rawfs.c)
- [tsk/fs/swapfs.c](tsk/fs/swapfs.c)
- [tsk/fs/tsk_btrfs.h](tsk/fs/tsk_btrfs.h)
- [tsk/fs/tsk_ext2fs.h](tsk/fs/tsk_ext2fs.h)
- [tsk/fs/tsk_fs.h](tsk/fs/tsk_fs.h)
- [tsk/fs/tsk_fs_i.h](tsk/fs/tsk_fs_i.h)
- [tsk/fs/tsk_hfs.h](tsk/fs/tsk_hfs.h)
- [tsk/fs/tsk_ntfs.h](tsk/fs/tsk_ntfs.h)
- [tsk/fs/tsk_yaffs.h](tsk/fs/tsk_yaffs.h)
- [tsk/fs/yaffs.cpp](tsk/fs/yaffs.cpp)
- [tsk/hashdb/hashkeeper.c](tsk/hashdb/hashkeeper.c)
- [tsk/hashdb/sqlite_hdb.cpp](tsk/hashdb/sqlite_hdb.cpp)
- [tsk/hashdb/tsk_hashdb.h](tsk/hashdb/tsk_hashdb.h)
- [tsk/hashdb/tsk_hashdb_i.h](tsk/hashdb/tsk_hashdb_i.h)
- [tsk/img/aff.c](tsk/img/aff.c)
- [tsk/img/aff.h](tsk/img/aff.h)
- [tsk/img/ewf.cpp](tsk/img/ewf.cpp)
- [tsk/img/ewf.h](tsk/img/ewf.h)
- [tsk/img/img_writer.cpp](tsk/img/img_writer.cpp)
- [tsk/img/img_writer.h](tsk/img/img_writer.h)
- [tsk/img/qcow.cpp](tsk/img/qcow.cpp)
- [tsk/img/vhd.cpp](tsk/img/vhd.cpp)
- [tsk/img/vhd.h](tsk/img/vhd.h)
- [tsk/img/vmdk.cpp](tsk/img/vmdk.cpp)
- [tsk/img/vmdk.h](tsk/img/vmdk.h)

</details>



This page documents the core native components that form the foundation of The Sleuth Kit (TSK). These components provide the fundamental data structures and algorithms for disk image access, volume management, and file system analysis. The TSK architecture is designed with a layered approach where these C/C++ components serve as the foundation upon which the higher-level functionality is built.

For information about the Java bindings that provide access to these components, see [Java API](#3).

## Architecture Overview

The Core C/C++ Components form the foundation of The Sleuth Kit, providing the essential functionality for digital forensics analysis. These components are organized into several main subsystems:

```mermaid
graph TD
    subgraph "Core C/C++ Library"
        IMG["Image Layer<br>(tsk_img)"]
        VS["Volume System Layer<br>(tsk_vs)"]
        FS["File System Layer<br>(tsk_fs)"]
        BASE["Base Services<br>(tsk_base)"]
        AUTO["Automation<br>(tsk_auto)"]
        HASH["Hash Database<br>(tsk_hashdb)"]
    end
    
    BASE --> IMG
    BASE --> VS
    BASE --> FS
    
    IMG --> VS
    VS --> FS
    
    AUTO --> FS
    AUTO --> IMG
    AUTO --> VS
    
    FS --> HASH
```

Sources: `tsk/fs/fs_open.c`, `tsk/img/img_writer.cpp`, `tsk/fs/tsk_fs_i.h`

## Base Services

The Base Services layer provides fundamental functionality used throughout the toolkit, including error handling, data type definitions, and memory management utilities.

Key components include:

- **Error Handling**: Functions for error reporting and tracking
- **Memory Management**: Custom allocation functions that integrate with error handling
- **Data Types**: Common data type definitions used across the toolkit
- **Utility Functions**: String processing, file handling, and other common operations

```mermaid
classDiagram
    class TSK_ERROR {
        +uint32_t t_errno
        +char t_errstr[512]
        +setErrno(uint32_t)
        +setErrstr(char*)
        +reset()
    }
    
    class MemoryManagement {
        +tsk_malloc(size_t)
        +tsk_realloc(void*, size_t)
    }
```

Sources: `tsk/base/mymalloc.c`

## Image Handling Layer

The Image Handling layer provides a unified interface for reading different disk image formats. It abstracts the underlying image format details, allowing higher layers to access disk content without concern for the specific image format.

### Supported Image Formats

The Image layer supports various disk image formats through both built-in code and external libraries:

| Format | Description | Implementation Files |
|--------|-------------|---------------------|
| Raw    | Raw/dd disk images | Native implementation |
| EWF    | EnCase/Expert Witness Format | `tsk/img/ewf.cpp`, `tsk/img/ewf.h` |
| AFF    | Advanced Forensic Format | `tsk/img/aff.c`, `tsk/img/aff.h` |
| VHD    | Virtual Hard Disk | `tsk/img/vhd.cpp`, `tsk/img/vhd.h` |
| VMDK   | VMware Virtual Disk | `tsk/img/vmdk.cpp`, `tsk/img/vmdk.h` |
| QCOW   | QEMU Copy-On-Write | `tsk/img/qcow.cpp` |

### Image Layer Architecture

The image layer uses a common interface structure with format-specific implementations:

```mermaid
classDiagram
    class TSK_IMG_INFO {
        +TSK_IMG_TYPE_ENUM itype
        +uint8_t sector_size
        +TSK_OFF_T size
        +ssize_t(*read)(TSK_IMG_INFO*, TSK_OFF_T, char*, size_t)
        +void(*close)(TSK_IMG_INFO*)
        +void(*imgstat)(TSK_IMG_INFO*, FILE*)
    }
    
    class IMG_RAW_INFO {
        +TSK_IMG_INFO img_info
        +int num_img
        +TSK_TCHAR** images
        +TSK_IMG_WRITER* img_writer
    }
    
    class IMG_EWF_INFO {
        +TSK_IMG_INFO img_info
        +libewf_handle_t* handle
        +char md5hash[33]
        +int md5hash_isset
        +char sha1hash[41]
        +int sha1hash_isset
        +tsk_lock_t read_lock
    }
    
    class IMG_AFF_INFO {
        +TSK_IMG_INFO img_info
        +AFFILE* af_file
        +tsk_lock_t read_lock
        +TSK_OFF_T seek_pos
        +uint16_t type
    }
    
    class IMG_VMDK_INFO {
        +TSK_IMG_INFO img_info
        +libvmdk_handle_t* handle
        +tsk_lock_t read_lock
    }
    
    TSK_IMG_INFO <|-- IMG_RAW_INFO
    TSK_IMG_INFO <|-- IMG_EWF_INFO
    TSK_IMG_INFO <|-- IMG_AFF_INFO
    TSK_IMG_INFO <|-- IMG_VMDK_INFO
```

Sources: `tsk/img/img_writer.cpp`, `tsk/img/ewf.cpp`, `tsk/img/aff.c`, `tsk/img/vmdk.cpp`, `tsk/img/vhd.cpp`, `tsk/img/qcow.cpp`

### Image Writer

The toolkit includes functionality to create disk images (currently in VHD format) from raw data sources:

```mermaid
graph TD
    subgraph "Image Writer (VHD Implementation)"
        IW["TSK_IMG_WRITER Structure"]
        ADD["tsk_img_writer_add()"]
        CLOSE["tsk_img_writer_close()"]
        FINISH["tsk_img_writer_finish_image()"]
        
        IW --> ADD
        IW --> CLOSE
        IW --> FINISH
        
        ADD --> BLOCKS["Block Management"]
        BLOCKS --> BITMAP["Sector Bitmaps"]
        BLOCKS --> BAT["Block Allocation Table"]
        
        FINISH --> COMPLETE["Complete Missing Blocks"]
    end
```

Sources: `tsk/img/img_writer.cpp`, `tsk/img/img_writer.h`

## File System Layer

The File System layer provides interfaces for analyzing and extracting data from various file systems. It abstracts the underlying file system details, allowing consistent access to file system structures.

### Supported File Systems

The File System layer supports numerous file systems:

| File System | Description | Implementation Files |
|-------------|-------------|---------------------|
| NTFS        | Windows NT File System | `tsk/fs/ntfs_dent.cpp`, `tsk/fs/tsk_ntfs.h` |
| FAT         | FAT12/16/32 and exFAT | `tsk/fs/tsk_fs.h` |
| EXT         | Linux Extended File System 2/3/4 | `tsk/fs/tsk_ext2fs.h` |
| HFS/HFS+    | Apple Hierarchical File System | `tsk/fs/tsk_hfs.h` |
| YAFFS2      | Yet Another Flash File System | `tsk/fs/yaffs.cpp`, `tsk/fs/tsk_yaffs.h` |
| BTRFS       | B-Tree File System | `tsk/fs/btrfs.cpp`, `tsk/fs/tsk_btrfs.h` |
| ISO9660     | CD-ROM File System | `tsk/fs/tsk_fs.h` |
| APFS        | Apple File System | `tsk/fs/tsk_fs.h` |
| XFS         | XFS File System (experimental) | `tsk/fs/tsk_fs.h` |
| UFS/FFS     | Unix File System | `tsk/fs/tsk_fs.h` |
| RAW/SWAP    | Raw data and swap partitions | `tsk/fs/rawfs.c`, `tsk/fs/swapfs.c` |

### File System Layer Architecture

```mermaid
classDiagram
    class TSK_FS_INFO {
        +uint8_t ftype
        +TSK_IMG_INFO* img_info
        +TSK_OFF_T offset
        +TSK_DADDR_T block_size
        +TSK_DADDR_T block_count
        +TSK_INUM_T root_inum
        +TSK_INUM_T first_inum
        +TSK_INUM_T last_inum
        +void(*close)(TSK_FS_INFO*)
        +TSK_RETVAL_ENUM(*inode_walk)(TSK_FS_INFO*, TSK_INUM_T, TSK_INUM_T, TSK_FS_META_FLAG_ENUM, TSK_FS_META_WALK_CB, void*)
        +TSK_RETVAL_ENUM(*block_walk)(TSK_FS_INFO*, TSK_DADDR_T, TSK_DADDR_T, TSK_FS_BLOCK_WALK_FLAG_ENUM, TSK_FS_BLOCK_WALK_CB, void*)
        +TSK_FS_BLOCK_FLAG_ENUM(*block_getflags)(TSK_FS_INFO*, TSK_DADDR_T)
        +uint8_t(*inode_lookup)(TSK_FS_INFO*, TSK_FS_FILE*, TSK_INUM_T)
        +uint8_t(*dir_open_meta)(TSK_FS_INFO*, TSK_FS_DIR**, TSK_INUM_T)
    }
    
    class NTFS_INFO {
        +TSK_FS_INFO fs_info
        +ntfs_sb* fs
        +uint8_t ver
        +TSK_INUM_T root_mft_addr
        +TSK_DADDR_T mft_data_run
        +uint32_t mft_data_run_len
        +TSK_LIST* orphan_map
        +uint8_t(*mft_record_walk)(NTFS_INFO*, TSK_FS_ATTR*, uint8_t(*)(NTFS_INFO*, MFT_RECORD*, unsigned int, void*), void*)
    }
    
    class EXT2FS_INFO {
        +TSK_FS_INFO fs_info
        +ext2fs_sb* fs
        +uint8_t groups_dirty
        +ext2fs_gd* grp_buf
        +uint32_t groups_count
        +uint8_t dedup_blocks_processed
    }
    
    class YAFFSFS_INFO {
        +TSK_FS_INFO fs_info
        +uint32_t page_size
        +uint32_t spare_size
        +uint32_t chunks_per_block
    }
    
    class BTRFS_INFO {
        +TSK_FS_INFO fs_info
        +uint8_t num_bytes_in_csum
        +const char* uuid
        +void* cache_tree_nodes
        +uint8_t fs_state
    }
    
    TSK_FS_INFO <|-- NTFS_INFO
    TSK_FS_INFO <|-- EXT2FS_INFO
    TSK_FS_INFO <|-- YAFFSFS_INFO
    TSK_FS_INFO <|-- BTRFS_INFO
```

Sources: `tsk/fs/tsk_fs_i.h`, `tsk/fs/tsk_ntfs.h`, `tsk/fs/tsk_ext2fs.h`, `tsk/fs/yaffs.cpp`, `tsk/fs/btrfs.cpp`

### File System Opening Process

The file system opening process is designed to autodetect and open the appropriate file system type:

```mermaid
graph TD
    START["tsk_fs_open_img"]
    DETECT["Autodetect?"]
    TRY_ALL["Try all file system types"]
    OPEN_SPECIFIC["Open specific file system"]
    SUCCESS["Return TSK_FS_INFO object"]
    ERROR["Return NULL + set error"]
    
    START --> DETECT
    DETECT -->|"Yes (TSK_FS_TYPE_DETECT)"| TRY_ALL
    DETECT -->|"No (Specific Type)"| OPEN_SPECIFIC
    
    TRY_ALL -->|"Found unique match"| SUCCESS
    TRY_ALL -->|"Multiple matches"| ERROR
    TRY_ALL -->|"No matches"| ERROR
    
    OPEN_SPECIFIC -->|"Success"| SUCCESS
    OPEN_SPECIFIC -->|"Failure"| ERROR
```

Sources: `tsk/fs/fs_open.c`

## Core Data Structures

The Core C/C++ Components define several key data structures that represent the fundamental concepts in digital forensics:

### Block-Related Structures

```mermaid
classDiagram
    class TSK_FS_BLOCK {
        +int tag
        +TSK_FS_INFO* fs_info
        +char* buf
        +TSK_DADDR_T addr
        +TSK_FS_BLOCK_FLAG_ENUM flags
    }
```

### File Content Structures

```mermaid
classDiagram
    class TSK_FS_ATTR {
        +TSK_FS_ATTR* next
        +TSK_FS_FILE* fs_file
        +TSK_FS_ATTR_FLAG_ENUM flags
        +char* name
        +size_t name_size
        +TSK_FS_ATTR_TYPE_ENUM type
        +uint16_t id
        +TSK_OFF_T size
        +non_resident_data nrd
        +resident_data rd
    }
    
    class TSK_FS_ATTR_RUN {
        +TSK_FS_ATTR_RUN* next
        +TSK_DADDR_T offset
        +TSK_DADDR_T addr
        +TSK_DADDR_T len
        +TSK_DADDR_T crypto_id
        +TSK_FS_ATTR_RUN_FLAG_ENUM flags
    }
    
    TSK_FS_ATTR "1" --> "*" TSK_FS_ATTR_RUN : "for non-resident data"
```

### File Metadata and Name Structures

```mermaid
classDiagram
    class TSK_FS_FILE {
        +TSK_FS_INFO* fs_info
        +TSK_FS_META* meta
        +const char* name
        +TSK_FS_NAME* name
        +TSK_FS_DIR* fs_dir
        +TSK_FS_ATTRLIST* meta_attr
        +TSK_FS_ATTR_TYPE_ENUM meta_type
        +uint16_t meta_id
    }
    
    class TSK_FS_META {
        +TSK_INUM_T addr
        +TSK_FS_META_TYPE_ENUM type
        +TSK_FS_META_FLAG_ENUM flags
        +uint32_t mode
        +TSK_FS_META_MODE_ENUM mode_as_is
        +int nlink
        +uint32_t uid
        +uint32_t gid
        +TSK_OFF_T size
        +time_t mtime
        +time_t atime
        +time_t ctime
        +TSK_FS_META_NAME_LIST* name2
        +TSK_FS_META_SEQ seq
    }
    
    class TSK_FS_META_NAME_LIST {
        +TSK_FS_META_NAME_LIST* next
        +char name[512]
        +TSK_INUM_T par_inode
        +uint32_t par_seq
    }
    
    class TSK_FS_NAME {
        +TSK_FS_NAME* next
        +char name[256*4]
        +size_t name_size
        +TSK_INUM_T meta_addr
        +TSK_FS_META_SEQ meta_seq
        +TSK_FS_NAME_TYPE_ENUM type
        +TSK_FS_NAME_FLAG_ENUM flags
        +char shrt_name[256]
        +size_t shrt_name_size
        +uint32_t hash
    }
    
    TSK_FS_FILE "1" --> "1" TSK_FS_META : "metadata"
    TSK_FS_FILE "1" --> "1" TSK_FS_NAME : "name"
    TSK_FS_META "1" --> "*" TSK_FS_META_NAME_LIST : "alternate names"
```

Sources: `tsk/fs/tsk_fs.h`, `tsk/fs/tsk_fs_i.h`

## File Access Workflow

The following diagram illustrates the typical workflow for accessing file content through the Core C/C++ Components:

```mermaid
sequenceDiagram
    participant App as Application
    participant FSL as File System Layer
    participant IL as Image Layer
    
    App->>FSL: tsk_fs_open_img()
    Note over FSL: Detect and open file system
    FSL->>IL: Open image
    IL-->>FSL: Return TSK_IMG_INFO
    FSL-->>App: Return TSK_FS_INFO
    
    App->>FSL: tsk_fs_file_open_meta()
    Note over FSL: Open file by inode
    FSL-->>App: Return TSK_FS_FILE
    
    App->>FSL: tsk_fs_file_read()
    FSL->>FSL: Process file attributes
    FSL->>IL: Read from image
    IL-->>FSL: Return data
    FSL-->>App: Return file content
    
    App->>FSL: tsk_fs_file_close()
    Note over FSL: Clean up file resources
```

Sources: `tsk/fs/fs_open.c`, `tsk/fs/tsk_fs.h`

## Key API Functions

### Image Layer API

| Function | Purpose | Description |
|----------|---------|-------------|
| `tsk_img_open` | Open disk image | Creates a TSK_IMG_INFO object for a specified image |
| `tsk_img_open_utf8` | Open disk image with UTF-8 path | Creates a TSK_IMG_INFO object with UTF-8 path |
| `tsk_img_read` | Read from disk image | Reads data from a specified offset in the image |
| `tsk_img_close` | Close disk image | Frees resources associated with a TSK_IMG_INFO object |
| `tsk_img_writer_create` | Create disk image writer | Initializes a writer to create a VHD image |

### File System Layer API

| Function | Purpose | Description |
|----------|---------|-------------|
| `tsk_fs_open_img` | Open file system | Creates a TSK_FS_INFO object for a file system at a specified offset |
| `tsk_fs_open_vol` | Open file system on volume | Creates a TSK_FS_INFO object for a file system in a volume |
| `tsk_fs_file_open` | Open file by path | Opens a file specified by path |
| `tsk_fs_file_open_meta` | Open file by metadata address | Opens a file specified by its metadata address (inode) |
| `tsk_fs_file_read` | Read file content | Reads content from an open file |
| `tsk_fs_file_attr_walk` | Walk through file attributes | Processes all attributes in a file |
| `tsk_fs_dir_open` | Open directory by path | Opens a directory specified by path |
| `tsk_fs_dir_open_meta` | Open directory by metadata address | Opens a directory specified by its metadata address |
| `tsk_fs_dir_walk` | Walk through directory entries | Processes all entries in a directory |
| `tsk_fs_block_walk` | Walk through file system blocks | Processes blocks in a file system |
| `tsk_fs_inode_walk` | Walk through file system inodes | Processes metadata structures in a file system |

Sources: `tsk/fs/tsk_fs.h`, `tsk/fs/fs_open.c`, `tsk/img/img_writer.h`

## Error Handling

Error handling in the Core C/C++ Components is implemented using a thread-local error structure that stores both an error code and a detailed error message:

```c
// Error codes are defined as an enumeration
typedef enum {
    TSK_ERR_OK = 0,
    TSK_ERR_FS_GENFS,
    TSK_ERR_FS_CORRUPT,
    TSK_ERR_FS_UNSUPTYPE,
    // ... many more error codes ...
    TSK_ERR_MAX
} TSK_ERROR_ENUM;

// Functions to manage errors
void tsk_error_reset();
void tsk_error_set_errno(uint32_t t_errno);
void tsk_error_set_errstr(const char *format, ...);
uint32_t tsk_error_get_errno();
const char *tsk_error_get_errstr();
```

Most TSK functions return either `NULL` or an error code to indicate failure, and additional error details can be retrieved using the error access functions.

Sources: `tsk/base/mymalloc.c`

## Memory Management

The Core C/C++ Components include custom memory management functions that integrate with the error handling system:

```c
void *tsk_malloc(size_t len);
void *tsk_realloc(void *ptr, size_t len);
```

These functions set appropriate error codes and messages when memory allocation fails, making it easier to diagnose out-of-memory conditions.

Sources: `tsk/base/mymalloc.c`

---

# Page: File System Support

# File System Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.txt](NEWS.txt)
- [man/mactime.1](man/mactime.1)
- [test/tsk/fs/test_ffs.cpp](test/tsk/fs/test_ffs.cpp)
- [tools/timeline/mactime.base](tools/timeline/mactime.base)
- [tools/vstools/mmcat.cpp](tools/vstools/mmcat.cpp)
- [tools/vstools/mmstat.cpp](tools/vstools/mmstat.cpp)
- [tsk/base/mymalloc.c](tsk/base/mymalloc.c)
- [tsk/fs/btrfs.cpp](tsk/fs/btrfs.cpp)
- [tsk/fs/fatfs_dent.cpp](tsk/fs/fatfs_dent.cpp)
- [tsk/fs/fatfs_utils.c](tsk/fs/fatfs_utils.c)
- [tsk/fs/fatxxfs_dent.c](tsk/fs/fatxxfs_dent.c)
- [tsk/fs/fs_open.c](tsk/fs/fs_open.c)
- [tsk/fs/fs_types.c](tsk/fs/fs_types.c)
- [tsk/fs/logical_fs.cpp](tsk/fs/logical_fs.cpp)
- [tsk/fs/lzvn.c](tsk/fs/lzvn.c)
- [tsk/fs/lzvn.h](tsk/fs/lzvn.h)
- [tsk/fs/ntfs_dent.cpp](tsk/fs/ntfs_dent.cpp)
- [tsk/fs/rawfs.c](tsk/fs/rawfs.c)
- [tsk/fs/swapfs.c](tsk/fs/swapfs.c)
- [tsk/fs/tsk_btrfs.h](tsk/fs/tsk_btrfs.h)
- [tsk/fs/tsk_exfatfs.h](tsk/fs/tsk_exfatfs.h)
- [tsk/fs/tsk_ext2fs.h](tsk/fs/tsk_ext2fs.h)
- [tsk/fs/tsk_fatfs.h](tsk/fs/tsk_fatfs.h)
- [tsk/fs/tsk_fatxxfs.h](tsk/fs/tsk_fatxxfs.h)
- [tsk/fs/tsk_fs.h](tsk/fs/tsk_fs.h)
- [tsk/fs/tsk_fs_i.h](tsk/fs/tsk_fs_i.h)
- [tsk/fs/tsk_hfs.h](tsk/fs/tsk_hfs.h)
- [tsk/fs/tsk_logical_fs.h](tsk/fs/tsk_logical_fs.h)
- [tsk/fs/tsk_ntfs.h](tsk/fs/tsk_ntfs.h)
- [tsk/fs/tsk_yaffs.h](tsk/fs/tsk_yaffs.h)
- [tsk/fs/yaffs.cpp](tsk/fs/yaffs.cpp)
- [tsk/img/logical_img.cpp](tsk/img/logical_img.cpp)
- [tsk/img/logical_img.h](tsk/img/logical_img.h)

</details>



## Purpose and Scope

This page describes the file system analysis layer of `libtsk`, the Sleuth Kit's core C/C++ library. It covers the `TSK_FS_INFO` interface, the function-pointer dispatch model that all file system parsers implement, and the per-format implementation details for NTFS, FAT12/16/32, exFAT, ext2/3/4, HFS+, YAFFS2, Btrfs, ISO 9660, and the logical file system abstraction.

For the image abstraction layer that sits below this layer, see [Image Format Handling](#4.2). For the automation framework that drives traversal of file systems, see [Automation Framework](#4.4). For the Java data model types that wrap these C structures (e.g., `FsContent`, `AbstractFile`), see [Content and File Model](#3.1).

---

## The TSK_FS_INFO Interface

`TSK_FS_INFO`, declared in [tsk/fs/tsk_fs.h](), is the base structure for all file system handles. Every file system implementation allocates a larger struct with `TSK_FS_INFO` as its first member (the C equivalent of inheritance), populates it with file-system-specific values, and wires in a set of function pointers.

### Key Fields

| Field | Type | Purpose |
|---|---|---|
| `ftype` | `TSK_FS_TYPE_ENUM` | Detected/specified file system type |
| `img_info` | `TSK_IMG_INFO *` | Underlying image layer handle |
| `offset` | `TSK_OFF_T` | Byte offset of FS start within the image |
| `block_size` | `unsigned int` | Block or cluster size in bytes |
| `dev_bsize` | `unsigned int` | Device sector size |
| `first_block` / `last_block` | `TSK_DADDR_T` | Block address range |
| `first_inum` / `last_inum` | `TSK_INUM_T` | Inode address range |
| `root_inum` | `TSK_INUM_T` | Root directory inode |
| `orphan_inum` | `TSK_INUM_T` | Virtual orphan directory inode |
| `endian` | `TSK_ENDIAN_ENUM` | Byte ordering for on-disk reads |
| `duname` | `const char *` | Human-readable name for the data unit (e.g., `"block"`, `"cluster"`) |
| `pool_info` | `TSK_POOL_INFO *` | Pool handle, populated only for APFS |

### Function Pointer Dispatch

Each file system populates the following function pointers in `TSK_FS_INFO`. All public FS API functions (e.g., `tsk_fs_block_walk`, `tsk_fs_dir_open_meta`) forward calls through these pointers.

| Pointer | Purpose |
|---|---|
| `block_walk` | Iterate over blocks in a range, invoking `TSK_FS_BLOCK_WALK_CB` per block |
| `block_getflags` | Return `TSK_FS_BLOCK_FLAG_ENUM` (alloc/unalloc/meta/cont) for a single block |
| `inode_walk` | Iterate over inodes in a range, invoking `TSK_FS_META_WALK_CB` |
| `file_add_meta` | Load inode metadata for an address into a `TSK_FS_FILE` handle |
| `load_attrs` | Populate the `TSK_FS_ATTRLIST` for a file (runs, resident data, named streams) |
| `get_default_attr_type` | Return the default `TSK_FS_ATTR_TYPE_ENUM` for a file's content |
| `dir_open_meta` | Open a directory by inode address, returning `TSK_FS_DIR *` |
| `name_cmp` | File-system-aware name comparison (case-insensitive for FAT/HFS+) |
| `fsstat` | Print file system statistics to a `FILE *` |
| `fscheck` | Consistency check (not implemented for all FS types) |
| `close` | Free all FS resources |
| `jblk_walk` / `jentry_walk` / `jopen` | Journal block/entry traversal (ext2/3/4, NTFS) |

Sources: [tsk/fs/tsk_fs.h](), [tsk/fs/tsk_fs_i.h]()

---

**TSK_FS_INFO — Dispatch Model**

```mermaid
classDiagram
    class TSK_FS_INFO {
        +TSK_IMG_INFO* img_info
        +TSK_FS_TYPE_ENUM ftype
        +TSK_INUM_T root_inum
        +TSK_INUM_T orphan_inum
        +block_walk()
        +inode_walk()
        +file_add_meta()
        +load_attrs()
        +dir_open_meta()
        +close()
    }
    class NTFS_INFO {
        +TSK_FS_INFO fs_info
        +void* orphan_map
        +tsk_lock_t orphan_map_lock
        +uint64_t alloc_file_count
    }
    class FATFS_INFO {
        +TSK_FS_INFO fs_info
        +TSK_DADDR_T firstfatsect
        +TSK_DADDR_T firstclustsect
        +void* inum2par
        +is_cluster_alloc()
        +is_dentry()
        +inode_lookup()
    }
    class EXT2FS_INFO {
        +TSK_FS_INFO fs_info
        +ext2fs_sb* fs
        +TSK_DADDR_T* grp_buf
    }
    class HFS_INFO {
        +TSK_FS_INFO fs_info
        +TSK_FS_FILE* catalog_file
    }
    class YAFFSFS_INFO {
        +TSK_FS_INFO fs_info
        +YaffsCacheObject* cache_objects
        +map~uint,YaffsCacheChunkGroup~* chunkMap
    }
    class LOGICALFS_INFO {
        +TSK_FS_INFO fs_info
        +TSK_TCHAR* base_path
    }
    TSK_FS_INFO <|-- NTFS_INFO
    TSK_FS_INFO <|-- FATFS_INFO
    TSK_FS_INFO <|-- EXT2FS_INFO
    TSK_FS_INFO <|-- HFS_INFO
    TSK_FS_INFO <|-- YAFFSFS_INFO
    TSK_FS_INFO <|-- LOGICALFS_INFO
```

Sources: [tsk/fs/tsk_fs.h](), [tsk/fs/tsk_ntfs.h](), [tsk/fs/tsk_fatfs.h](), [tsk/fs/tsk_hfs.h](), [tsk/fs/tsk_yaffs.h](), [tsk/fs/tsk_logical_fs.h]()

---

## File System Opening and Auto-Detection

The entry point for opening a file system is `tsk_fs_open_img_decrypt` in [tsk/fs/fs_open.c](). It also has wrapper variants `tsk_fs_open_img` (no password) and `tsk_fs_open_vol` (takes a `TSK_VS_PART_INFO` instead of raw offset).

### The FS_OPENERS Table

Auto-detection is driven by a static table of opener functions defined at [tsk/fs/fs_open.c:130-150]():

| Name | Opener Function | Detect Type |
|---|---|---|
| `NTFS` | `ntfs_open` | `TSK_FS_TYPE_NTFS_DETECT` |
| `FAT` | `fatfs_open` | `TSK_FS_TYPE_FAT_DETECT` |
| `EXT2/3/4` | `ext2fs_open` | `TSK_FS_TYPE_EXT_DETECT` |
| `UFS` | `ffs_open` | `TSK_FS_TYPE_FFS_DETECT` |
| `YAFFS2` | `yaffs2_open` | `TSK_FS_TYPE_YAFFS2_DETECT` |
| `XFS` | `xfs_open` | `TSK_FS_TYPE_XFS_DETECT` |
| `HFS` | `hfs_open` (conditional on `TSK_USE_HFS`) | `TSK_FS_TYPE_HFS_DETECT` |
| `ISO9660` | `iso9660_open` | `TSK_FS_TYPE_ISO9660_DETECT` |
| `APFS` | `apfs_open_auto_detect` | `TSK_FS_TYPE_APFS_DETECT` |
| `BTRFS` | `btrfs_open` | `TSK_FS_TYPE_BTRFS_DETECT` |

When `TSK_FS_TYPE_DETECT` is specified, each opener is tried in order. If exactly one succeeds, that file system is returned. If more than one succeeds, `TSK_ERR_FS_MULTTYPE` is set and `NULL` is returned. If none succeed, the code attempts to diagnose the failure (encryption via `detectVolumeEncryption`, or an unsupported container type via `detectUnsupportedImageType`).

If the image is of type `TSK_IMG_TYPE_LOGICAL`, the call bypasses the table entirely and calls `logical_fs_open`.

**Auto-Detection Flow in tsk_fs_open_img_decrypt**

```mermaid
flowchart TD
    A["tsk_fs_open_img_decrypt()"]
    B{"img_info->itype == TSK_IMG_TYPE_LOGICAL?"}
    C["logical_fs_open()"]
    D{"a_ftype == TSK_FS_TYPE_DETECT?"}
    E["Try each opener in FS_OPENERS[]"]
    F{"Exactly 1 match?"}
    G["Return TSK_FS_INFO*"]
    H["TSK_ERR_FS_MULTTYPE"]
    I{"Any match?"}
    J["detectVolumeEncryption()\ndetectUnsupportedImageType()"]
    K["TSK_ERR_FS_UNKTYPE / ENCRYPTED"]
    L["Direct dispatch: ntfs_open / fatfs_open / ..."]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    E --> F
    F -- "yes" --> G
    F -- "multiple" --> H
    F -- "none" --> I
    I -- "no" --> J
    J --> K
    D -- "no (explicit type)" --> L
    L --> G
```

Sources: [tsk/fs/fs_open.c]()

---

## Core Data Structures

### Block: TSK_FS_BLOCK

Holds a single block's data and allocation status. Fields:

| Field | Purpose |
|---|---|
| `addr` | Block address (`TSK_DADDR_T`) |
| `buf` | Content buffer, size = `TSK_FS_INFO::block_size` |
| `flags` | `TSK_FS_BLOCK_FLAG_ENUM`: `ALLOC`/`UNALLOC`, `CONT`/`META`, `COMP`/`SPARSE`/`RAW` |
| `fs_info` | Back-pointer to the owning file system |

### Attribute: TSK_FS_ATTR and TSK_FS_ATTR_RUN

`TSK_FS_ATTR` represents one named data stream (or NTFS attribute). Multiple attributes are chained in a `TSK_FS_ATTRLIST`. Each attribute is either:

- **Resident** (`TSK_FS_ATTR_RES`): small data stored in `rd.buf`.
- **Non-resident** (`TSK_FS_ATTR_NONRES`): data stored in disk blocks described by a linked list of `TSK_FS_ATTR_RUN` structures.

Each `TSK_FS_ATTR_RUN` records a contiguous run: `offset` (position in file, in blocks), `addr` (starting block on disk), and `len` (number of blocks). Runs flagged `TSK_FS_ATTR_RUN_FLAG_SPARSE` are zero-filled without a real disk address; `TSK_FS_ATTR_RUN_FLAG_FILLER` indicates a gap in a partially-recovered attribute list.

`TSK_FS_ATTR_TYPE_ENUM` identifies the type. Key values:

| Constant | Value | Meaning |
|---|---|---|
| `TSK_FS_ATTR_TYPE_DEFAULT` | 1 | Default content (non-NTFS) |
| `TSK_FS_ATTR_TYPE_NTFS_FNAME` | 0x30 | `$FILE_NAME` attribute |
| `TSK_FS_ATTR_TYPE_NTFS_DATA` | 0x80 | `$DATA` attribute (default or named ADS) |
| `TSK_FS_ATTR_TYPE_NTFS_IDXALLOC` | 0xA0 | `$INDEX_ALLOCATION` |
| `TSK_FS_ATTR_TYPE_UNIX_INDIR` | 0x1001 | Indirect blocks (UFS/ext) |
| `TSK_FS_ATTR_TYPE_UNIX_EXTENT` | 0x1002 | Ext4 extents |
| `TSK_FS_ATTR_TYPE_HFS_DATA` | 0x1100 | HFS+ data fork |
| `TSK_FS_ATTR_TYPE_HFS_RSRC` | 0x1101 | HFS+ resource fork |

### Metadata: TSK_FS_META

Represents inode-level metadata (type-agnostic). Key fields:

| Field | Purpose |
|---|---|
| `addr` | Inode number |
| `flags` | `TSK_FS_META_FLAG_ALLOC` / `UNALLOC` / `USED` / `UNUSED` |
| `type` | `TSK_FS_META_TYPE_ENUM`: `REG`, `DIR`, `LNK`, `FIFO`, `SOCK`, etc. |
| `size` | File size in bytes |
| `uid` / `gid` | Owner/group |
| `atime` / `mtime` / `ctime` / `crtime` | Standard timestamps (nanosecond resolution available) |
| `content_ptr` | Opaque pointer to FS-specific inode content |
| `attr` | `TSK_FS_ATTRLIST *` — populated lazily by `load_attrs` |
| `name2` | `TSK_FS_META_NAME_LIST *` — for NTFS multiple `$FILE_NAME` entries |

### File Handle: TSK_FS_FILE

Combines a `TSK_FS_META *` and a `TSK_FS_NAME *` into a single handle. The name pointer may be `NULL` when accessed directly by inode.

### Directory Entry: TSK_FS_NAME

Represents one directory entry in a `TSK_FS_DIR`. Key fields:

| Field | Purpose |
|---|---|
| `name` | UTF-8 name string |
| `shrt_name` | 8.3 short name (FAT/NTFS) |
| `meta_addr` | Inode number this entry points to |
| `meta_seq` | NTFS sequence number |
| `type` | `TSK_FS_NAME_TYPE_ENUM`: `REG`, `DIR`, `LNK`, etc. |
| `flags` | `TSK_FS_NAME_FLAG_ALLOC` / `UNALLOC` |
| `par_addr` | Parent directory inode |

### Directory: TSK_FS_DIR

A container of `TSK_FS_NAME` entries for a given directory inode. Used as the return value from `dir_open_meta`.

**Core Data Structure Relationships**

```mermaid
classDiagram
    class TSK_FS_FILE {
        +TSK_FS_META* meta
        +TSK_FS_NAME* name
        +TSK_FS_INFO* fs_info
    }
    class TSK_FS_META {
        +TSK_INUM_T addr
        +TSK_FS_META_TYPE_ENUM type
        +TSK_FS_META_FLAG_ENUM flags
        +TSK_OFF_T size
        +TSK_FS_ATTRLIST* attr
        +TSK_FS_META_NAME_LIST* name2
    }
    class TSK_FS_ATTRLIST {
        +TSK_FS_ATTR* head
    }
    class TSK_FS_ATTR {
        +TSK_FS_ATTR_TYPE_ENUM type
        +TSK_FS_ATTR_FLAG_ENUM flags
        +char* name
        +TSK_OFF_T size
        +TSK_FS_ATTR_RUN* nrd.run
        +uint8_t* rd.buf
        +TSK_FS_ATTR* next
    }
    class TSK_FS_ATTR_RUN {
        +TSK_DADDR_T offset
        +TSK_DADDR_T addr
        +TSK_DADDR_T len
        +TSK_FS_ATTR_RUN_FLAG_ENUM flags
        +TSK_FS_ATTR_RUN* next
    }
    class TSK_FS_DIR {
        +TSK_INUM_T addr
        +TSK_FS_NAME* names
        +size_t names_used
        +TSK_FS_FILE* fs_file
    }
    class TSK_FS_NAME {
        +char* name
        +char* shrt_name
        +TSK_INUM_T meta_addr
        +uint32_t meta_seq
        +TSK_FS_NAME_TYPE_ENUM type
        +TSK_FS_NAME_FLAG_ENUM flags
    }

    TSK_FS_FILE --> TSK_FS_META
    TSK_FS_FILE --> TSK_FS_NAME
    TSK_FS_META --> TSK_FS_ATTRLIST
    TSK_FS_ATTRLIST --> TSK_FS_ATTR
    TSK_FS_ATTR --> TSK_FS_ATTR_RUN
    TSK_FS_DIR --> TSK_FS_NAME
```

Sources: [tsk/fs/tsk_fs.h]()

---

## File System Implementations

### NTFS

| Source Files | Headers |
|---|---|
| `tsk/fs/ntfs.c`, `tsk/fs/ntfs_dent.cpp` | `tsk/fs/tsk_ntfs.h` |

`NTFS_INFO` extends `TSK_FS_INFO`. NTFS uses the Master File Table (MFT) as its inode table; inode numbers are MFT entry numbers. The root directory is MFT entry `NTFS_MFT_ROOT` (5), stored in `NTFS_ROOTINO`.

**Attributes and ADS**

Each MFT entry holds one or more typed attributes. `load_attrs` populates the file's `TSK_FS_ATTRLIST` from these. Key attribute types:

- `TSK_FS_ATTR_TYPE_NTFS_DATA` (0x80): `$DATA` — default content or named alternate data stream (ADS). A file with an ADS has multiple `TSK_FS_ATTR` entries of this type, distinguished by the `name` field.
- `TSK_FS_ATTR_TYPE_NTFS_FNAME` (0x30): `$FILE_NAME` — there may be several (POSIX, Win32, DOS, Win32+DOS), all chained via `TSK_FS_META::name2`.
- `TSK_FS_ATTR_TYPE_NTFS_IDXALLOC` / `TSK_FS_ATTR_TYPE_NTFS_IDXROOT`: B-tree index for directories (`$I30`).
- Resident data is stored directly in the MFT entry; files below ~700 bytes are typically resident.

**Compression and Encryption**

Compressed attributes carry `TSK_FS_ATTR_COMP` and a `compsize` field indicating the compression unit. Encrypted attributes carry `TSK_FS_ATTR_ENC`; content is returned as zeros.

**Directory Listing and Orphan Detection**

Directory contents are read from the `$I30` index (B-tree), processed by `ntfs_proc_idxentry` in [tsk/fs/ntfs_dent.cpp:382-]().

NTFS separates names from metadata; an MFT entry records its parent in `$FILE_NAME`, not necessarily in the directory index. Some allocated files have valid MFT entries but are missing from the directory B-tree. To handle this, a full `inode_walk` callback (`ntfs_parent_act`) builds a parent map:

- `orphan_map` in `NTFS_INFO` is a `std::unordered_map<TSK_INUM_T, NTFS_PAR_MAP>` (created lazily by `getParentMap`).
- Each `NTFS_PAR_MAP` maps parent sequence numbers to vectors of `NTFS_META_ADDR` (child inode + sequence + hash).
- During directory listing, this map is consulted to add children that are absent from the B-tree index.

**NTFS Name Namespace Handling**

`ntfs_proc_idxentry` sees four name namespace values. DOS (`NTFS_FNAME_DOS`) entries are short 8.3 names that typically follow their parent WIN32 entry in the index. TSK pairs them up: if the entry before a DOS entry has the same `file_ref`, the DOS name is stored in `shrt_name` on the `TSK_FS_NAME`.

```mermaid
flowchart LR
    subgraph "NTFS_INFO"
        OM["void* orphan_map\n(unordered_map&lt;TSK_INUM_T,NTFS_PAR_MAP&gt;)"]
        AFC["uint64_t alloc_file_count"]
    end
    subgraph "NTFS_PAR_MAP"
        S2A["unordered_map&lt;uint32_t,\nvector&lt;NTFS_META_ADDR&gt;&gt; seq2addrs"]
    end
    subgraph "NTFS_META_ADDR"
        ADDR["uint64_t addr (MFT entry)"]
        SEQ["uint32_t seq"]
        HASH["uint32_t hash"]
    end
    OM --> S2A
    S2A --> ADDR
    S2A --> SEQ
    S2A --> HASH
```

Sources: [tsk/fs/ntfs_dent.cpp](), [tsk/fs/tsk_ntfs.h]()

---

### FAT12 / FAT16 / FAT32 and exFAT

| Source Files | Headers |
|---|---|
| `tsk/fs/fatfs.c`, `tsk/fs/fatxxfs.c`, `tsk/fs/exfatfs.c`, `tsk/fs/fatfs_dent.cpp`, `tsk/fs/fatxxfs_dent.c` | `tsk/fs/tsk_fatfs.h`, `tsk/fs/tsk_fatxxfs.h`, `tsk/fs/tsk_exfatfs.h` |

All FAT variants share `FATFS_INFO`, which extends `TSK_FS_INFO`. The FAT subtype (FAT12, FAT16, FAT32, exFAT) is determined during `fatfs_open` and stored in `fs_info.ftype`. A second level of dispatch within `FATFS_INFO` uses internal function pointers:

| Pointer | Purpose |
|---|---|
| `is_cluster_alloc` | Check if a cluster number is allocated in the FAT |
| `is_dentry` | Validate a 32-byte buffer as a valid directory entry |
| `inode_lookup` | Resolve an inode number to a `TSK_FS_FILE` |
| `inode_walk_should_skip_dentry` | Filter directory entries during inode walk |
| `dent_parse_buf` | Parse directory entry buffers into `TSK_FS_DIR` |

**Geometry Fields in FATFS_INFO**

| Field | Meaning |
|---|---|
| `firstfatsect` | Sector of the first FAT copy |
| `firstdatasect` | First sector of the data area (follows FAT and root dir) |
| `firstclustsect` | Sector where cluster #2 starts |
| `csize` | Cluster size in sectors |
| `numfat` | Number of FAT copies |
| `mask` | Bitmask for FAT entries (e.g., `0x0fffffff` for FAT32) |
| `rootsect` | Root directory sector (FAT12/16 only) |
| `numroot` | Max 32-byte entries in root directory (FAT12/16) |

**FAT Cache**

The FAT is read in 4 KB chunks. `FATFS_INFO` holds `FATFS_FAT_CACHE_N` (4) cached FAT sectors in `fatc_buf`, addressed by `fatc_addr`, with LRU ages in `fatc_ttl`. Protected by `cache_lock`.

**Inode Scheme**

FAT does not have a traditional inode table. TSK maps directory entry locations to inode numbers using the formula:

- `FATFS_INODE_2_SECT(fatfs, i)` — converts inode to the sector containing it.
- `FATFS_SECT_2_INODE(fatfs, s)` — converts a data sector to its base inode.
- Virtual inodes `mbr_virt_inum`, `fat1_virt_inum`, `fat2_virt_inum` represent the MBR and FAT copies.

**exFAT Directory Entry Sets**

exFAT uses a different directory structure. A file is described by an entry set consisting of:
1. A `EXFATFS_FILE_DIR_ENTRY` (primary entry, type 0x85).
2. A `EXFATFS_FILE_STREAM_DIR_ENTRY` (stream extension, type 0xC0): holds the first cluster address and data length.
3. One to seventeen `EXFATFS_FILE_NAME_DIR_ENTRY` entries (type 0xC1): hold up to 15 UTF-16 characters each.

Deleted entries have the high bit of the entry type byte cleared (e.g., 0x05, 0x40, 0x41).

**Orphan Files**

FAT orphan file detection is done by scanning all clusters for directory entries with valid fields but no parent in the directory tree. The `inum2par` map in `FATFS_INFO` caches inode-to-parent relationships found during directory listing to avoid redundant scans.

Sources: [tsk/fs/tsk_fatfs.h](), [tsk/fs/tsk_fatxxfs.h](), [tsk/fs/tsk_exfatfs.h](), [tsk/fs/fatfs_dent.cpp](), [tsk/fs/fatxxfs_dent.c](), [tsk/fs/fatfs_utils.c]()

---

### ext2 / ext3 / ext4

| Source Files | Headers |
|---|---|
| `tsk/fs/ext2fs.c`, `tsk/fs/ext2fs_dent.c` | `tsk/fs/tsk_ext2fs.h` |

`EXT2FS_INFO` extends `TSK_FS_INFO`. The file system uses block groups; each group has an inode bitmap, block bitmap, inode table, and data blocks. The superblock (`ext2fs_sb *`) and group descriptor table are read at open time.

**Inode Attributes**

- Standard file content is stored as `TSK_FS_ATTR_TYPE_DEFAULT`.
- Indirect block pointers are represented as `TSK_FS_ATTR_TYPE_UNIX_INDIR` attributes.
- Ext4 extents are stored as `TSK_FS_ATTR_TYPE_UNIX_EXTENT` attributes.
- Extended attributes are stored as `TSK_FS_ATTR_TYPE_UNIX_XATTR` (also used for Btrfs).

**Ext4 Features**

- **Extents**: Replaces indirect blocks with a tree of extent descriptors for better large-file performance.
- **Inline data**: Small files may have their content stored directly in the inode's block pointer area. This is handled in `ext2fs.c` and was added in version 4.10.2.
- **64-bit block addresses**: Enabled via the `EXTFS_FEAT_INCOMPAT_64BIT` feature flag.

Sources: [tsk/fs/tsk_ext2fs.h]()

---

### HFS+

| Source Files | Headers |
|---|---|
| `tsk/fs/hfs.c`, `tsk/fs/hfs_dent.c`, `tsk/fs/hfs_journal.c`, `tsk/fs/lzvn.c` | `tsk/fs/tsk_hfs.h` |

HFS+ is conditionally compiled via `TSK_USE_HFS` (default: 1, defined in [tsk/fs/tsk_fs_i.h:56-58]()). `HFS_INFO` extends `TSK_FS_INFO`.

**Catalog File**

The HFS+ Catalog File is a B-tree that stores all file and directory metadata. It is opened as a `TSK_FS_FILE *` at mount time (`catalog_file` field of `HFS_INFO`). Catalog records come in four types: folder, file, folder thread, and file thread. Thread records enable bidirectional traversal.

**Forks**

HFS+ files have data forks (`TSK_FS_ATTR_TYPE_HFS_DATA`, 0x1100) and resource forks (`TSK_FS_ATTR_TYPE_HFS_RSRC`, 0x1101). Extended attributes are stored as `TSK_FS_ATTR_TYPE_HFS_EXT_ATTR` (0x1102). Compression metadata lives in `TSK_FS_ATTR_TYPE_HFS_COMP_REC` (0x1103).

**Compression**

HFS+ supports transparent compression stored in the resource fork or compression record. TSK supports LZVN-compressed files via `lzvn.c`. The decompression is invoked through the `r` function pointer on the `TSK_FS_ATTR` structure.

**Hard Link Resolution**

HFS+ encodes hard links as special files (type `kHFSAliasFile`) with a finder info link count. `HFS_INFO` caches resolution of these to avoid repeated catalog lookups.

**APFS**

APFS uses the pool layer (`TSK_POOL_INFO`) and is opened via `apfs_open_auto_detect`. APFS volumes share space in an APFS container (pool). The `pool_info` field in `TSK_FS_INFO` is populated for APFS only. APFS attribute types alias the HFS+ type constants (`TSK_FS_ATTR_TYPE_APFS_DATA`, etc.).

Sources: [tsk/fs/tsk_hfs.h](), [tsk/fs/tsk_fs_i.h]()

---

### YAFFS2

| Source Files | Headers |
|---|---|
| `tsk/fs/yaffs.cpp` | `tsk/fs/tsk_yaffs.h` |

YAFFS2 is a log-structured file system designed for raw NAND flash. There is no traditional block allocation table; instead, all data is written sequentially as chunks, each with an out-of-band (OOB) spare area containing object ID, chunk ID, and a sequence number.

**Cache Structure**

`YAFFSFS_INFO` extends `TSK_FS_INFO` and builds an in-memory cache during open:

| Cache Structure | Role |
|---|---|
| `chunkMap` (`std::map<uint32_t, YaffsCacheChunkGroup>`) | All chunks, indexed by object ID, sorted by (seq_num, offset) |
| `YaffsCacheChunkGroup` | Head/tail of the doubly-linked `YaffsCacheChunk` list per object |
| `YaffsCacheChunk` | One NAND chunk: offset, seq_number, obj_id, chunk_id, parent_id |
| `cache_objects` (`YaffsCacheObject *`) | Singly-linked list of all objects, sorted by obj_id |
| `YaffsCacheVersion` | One version of an object, bounded by a header chunk |

**Inode Encoding**

TSK constructs synthetic inode numbers from object ID and version number:

```
inode = obj_id | (version_num << YAFFS_VERSION_NUM_SHIFT)
```

Version 0 is a special alias for "latest version". Requesting inode `obj_id` always retrieves the latest version of that object. Older versions are accessible by specifying the version bits explicitly.

**Versioning**

`yaffscache_versions_compute` walks the chunk list and groups chunks into versions via `yaffscache_versions_insert_chunk`. A new version begins whenever a new sequence number is seen for an object that already has a header chunk. Directory objects with the same name at a new sequence are merged into the same version rather than creating a new one.

**Configuration**

YAFFS2 spare area layout (chunk size, spare size, OOB offset) can vary by device. TSK supports a config file (same path as the image with `.yaffs2_cfg` suffix) to specify these parameters. Loaded by `yaffs_load_config_file`.

```mermaid
flowchart TB
    subgraph "YAFFSFS_INFO"
        CM["chunkMap\nmap&lt;uint32_t,YaffsCacheChunkGroup&gt;"]
        CO["cache_objects\nYaffsCacheObject*"]
    end
    subgraph "YaffsCacheChunkGroup"
        CHead["cache_chunks_head YaffsCacheChunk*"]
        CTail["cache_chunks_tail YaffsCacheChunk*"]
    end
    subgraph "YaffsCacheChunk"
        YCC_OFF["ycc_offset"]
        YCC_SEQ["ycc_seq_number"]
        YCC_OBJ["ycc_obj_id"]
        YCC_CID["ycc_chunk_id"]
        YCC_PAR["ycc_parent_id"]
    end
    subgraph "YaffsCacheObject"
        YCO_ID["yco_obj_id"]
        YCO_LAT["yco_latest YaffsCacheVersion*"]
    end
    subgraph "YaffsCacheVersion"
        YCV_VER["ycv_version"]
        YCV_SEQ["ycv_seq_number"]
        YCV_HDR["ycv_header_chunk"]
        YCV_PRIOR["ycv_prior YaffsCacheVersion*"]
    end
    CM --> CHead
    CHead --> YCC_OFF
    CO --> YCO_ID
    YCO_LAT --> YCV_VER
    YCV_HDR --> YCC_OFF
```

Sources: [tsk/fs/yaffs.cpp](), [tsk/fs/tsk_yaffs.h]()

---

### Btrfs

| Source Files | Headers |
|---|---|
| `tsk/fs/btrfs.cpp` | `tsk/fs/tsk_btrfs.h` |

Btrfs is a B-tree–based copy-on-write file system. Support in TSK is experimental (introduced in 4.13.0, reverted from 4.14.0, planned for a future release per [NEWS.txt:9-10]()).

**B-Tree Structure**

All metadata is stored in B-trees whose nodes contain `BTRFS_KEY` entries:

```c
BTRFS_KEY { object_id, item_type, offset }
```

Key trees include:
- **Root tree**: Contains `BTRFS_ROOT_ITEM` entries pointing to sub-tree roots (filesystem tree, chunk tree, etc.).
- **Filesystem tree**: Contains `BTRFS_INODE_ITEM`, `BTRFS_DIR_ENTRY`, and `BTRFS_INODE_REF` records.
- **Chunk tree**: Maps logical addresses to physical addresses.

**Inode Items**

`BTRFS_INODE_ITEM` contains the standard POSIX metadata: size, link count, uid, gid, mode, rdev, four timestamps (`atime`, `ctime`, `mtime`, `otime`), and generation. Parsed by `btrfs_inode_rawparse`.

**Tree Node Cache**

`btrfs.cpp` maintains a simple LRU cache of `BTRFS_TREENODE_CACHE_SIZE` (50) recently read tree nodes to reduce redundant disk reads. Checksums of tree nodes are verified when `BTRFS_CHECK_TREENODE_CSUM` is defined (enabled by default).

Sources: [tsk/fs/btrfs.cpp](), [NEWS.txt:9-10]()

---

### ISO 9660

| Source Files |
|---|
| `tsk/fs/iso9660.c`, `tsk/fs/iso9660_dent.c` |

ISO 9660 is the standard CD-ROM file system. It has no inode table; TSK synthesizes inode numbers from the byte offset of directory records in the primary volume descriptor's directory tree. Multiple volume descriptors (including Joliet for Unicode names) may coexist; TSK processes all of them to recover the most complete file listing.

---

### Logical File System

| Source Files | Headers |
|---|---|
| `tsk/fs/logical_fs.cpp` | `tsk/fs/tsk_logical_fs.h`, `tsk/img/logical_img.h` |

The logical file system treats a live directory on disk (or any path accessible via the OS) as a TSK file system. It is used primarily by the Logical Imager (see [Logical Imager](#5.1)).

**Entry Points**

- `logical_fs_open(TSK_IMG_INFO*)` — opens the logical FS from an `IMG_LOGICAL_INFO` (image type `TSK_IMG_TYPE_LOGICAL`).
- `IMG_LOGICAL_INFO` extends `TSK_IMG_INFO` and holds `base_path` (the root directory path), an inum-to-path cache, and an open file handle cache.

**Inode Scheme**

Because there is no on-disk inode table, TSK assigns synthetic inums by traversing the directory tree in case-insensitive alphabetical order:

- The 64-bit inode is split: **upper 32 bits** = directory ID (increments by `LOGICAL_INUM_DIR_INC = 0x100000000` per directory), **lower 32 bits** = 1-based file index within that directory (0 for directories themselves).
- Root directory: `LOGICAL_ROOT_INUM = 0x100000000`.
- A file at index 3 in the 5th directory gets inum `(5 * 0x100000000) | 3`.

```mermaid
flowchart LR
    subgraph "64-bit inode (TSK_INUM_T)"
        UP["bits 63-32\nDirectory ID\n(LOGICAL_INUM_DIR_MASK)"]
        LO["bits 31-0\nFile Index in Dir\n(LOGICAL_INUM_FILE_MASK)"]
    end
    ROOT["LOGICAL_ROOT_INUM = 0x100000000\n(dir ID=1, file index=0)"]
    INC["LOGICAL_INUM_DIR_INC = 0x100000000\nper subdirectory"]
    ROOT --> UP
    INC --> UP
```

**Directory Cache**

`IMG_LOGICAL_INFO` holds `LOGICAL_INUM_CACHE_LEN` (3000) entries of type `LOGICAL_INUM_CACHE` (inum + path + age). The cache supports:
- `find_closest_path_match_in_cache` — finds the deepest cached ancestor of a target path.
- `find_closest_sibling_match_in_cache` — finds the alphabetically preceding sibling to skip ahead in a directory scan.
- `add_directory_to_cache` — inserts a directory path with a configurable initial age.

Age-based eviction replaces the oldest entry when the cache is full. Entries used during a lookup have their age reset to `LOGICAL_INUM_CACHE_MAX_AGE` (10000).

**Unsupported Operations**

`logicalfs_inode_walk` and `logicalfs_block_walk` return `TSK_ERR_FS_UNSUPFUNC` — the logical FS has no block-level structure to walk.

**Windows-Specific Behavior**

On Windows, directory listing uses `FindFirstFileW` / `FindNextFileW`. Symbolic links (`FILE_ATTRIBUTE_REPARSE_POINT`) are treated as regular files rather than directories to avoid traversal loops. Paths longer than `MAX_PATH` are handled by prepending the `\\?\` extended-length path prefix via `create_search_path_long_path`.

Sources: [tsk/fs/logical_fs.cpp](), [tsk/fs/tsk_logical_fs.h](), [tsk/img/logical_img.h]()

---

## Walk APIs

Three public walk APIs iterate over file system content. All use a callback + opaque pointer pattern.

### tsk_fs_block_walk

```c
uint8_t tsk_fs_block_walk(TSK_FS_INFO *fs,
    TSK_DADDR_T start, TSK_DADDR_T end,
    TSK_FS_BLOCK_WALK_FLAG_ENUM flags,
    TSK_FS_BLOCK_WALK_CB action, void *ptr);
```

Invokes `action(TSK_FS_BLOCK*, ptr)` for each block in `[start, end]`. The `flags` argument filters by allocation status (`ALLOC`, `UNALLOC`) and content type (`CONT`, `META`). The `AONLY` flag suppresses reading block content (address and flags only) for performance.

### tsk_fs_inode_walk (via inode_walk)

Invokes `TSK_FS_META_WALK_CB` for each inode in a range. Flags allow filtering by `ALLOC`, `UNALLOC`, `USED`, `UNUSED` status.

### tsk_fs_file_walk / tsk_fs_attr_walk

```c
uint8_t tsk_fs_attr_walk(const TSK_FS_ATTR *attr,
    TSK_FS_FILE_WALK_FLAG_ENUM flags,
    TSK_FS_FILE_WALK_CB action, void *ptr);
```

Iterates over the content of one attribute, invoking `action` with successive chunks. Flags:

| Flag | Effect |
|---|---|
| `TSK_FS_FILE_WALK_FLAG_SLACK` | Include slack space after EOF |
| `TSK_FS_FILE_WALK_FLAG_AONLY` | Provide block addresses only, no content |
| `TSK_FS_FILE_WALK_FLAG_NOSPARSE` | Skip sparse (all-zero) blocks |
| `TSK_FS_FILE_WALK_FLAG_NOID` | Ignore attribute ID, use type only |

The callback receives `TSK_FS_BLOCK_FLAG_ENUM` indicating whether each chunk is raw, compressed, sparse, or resident.

Sources: [tsk/fs/tsk_fs.h]()

---

## File System Type Enumeration

`TSK_FS_TYPE_ENUM` values are used throughout the API. Selected values:

| Constant | Value Range | File System |
|---|---|---|
| `TSK_FS_TYPE_NTFS` | 0x01-0x02 | NTFS |
| `TSK_FS_TYPE_FAT12/16/32` | 0x04-0x10 | FAT variants |
| `TSK_FS_TYPE_EXFAT` | 0x1000000 | exFAT |
| `TSK_FS_TYPE_FFS1/2` | 0x40-0x80 | BSD UFS |
| `TSK_FS_TYPE_EXT2/3/4` | 0x200-0x1000 | Linux ext |
| `TSK_FS_TYPE_ISO9660` | 0x8000 | ISO 9660 |
| `TSK_FS_TYPE_HFS` | 0x10000 | HFS+ |
| `TSK_FS_TYPE_APFS` | 0x20000 | APFS |
| `TSK_FS_TYPE_YAFFS2` | 0x40000 | YAFFS2 |
| `TSK_FS_TYPE_BTRFS` | 0x400000 | Btrfs |
| `TSK_FS_TYPE_XFS` | 0x800000 | XFS |
| `TSK_FS_TYPE_LOGICAL` | 0x2000000 | Logical directory |
| `TSK_FS_TYPE_DETECT` | 0x00000000 | Auto-detect |

Each family also has a `_DETECT` variant (e.g., `TSK_FS_TYPE_FAT_DETECT`) that covers all subtypes and is used in the `FS_OPENERS` table.

Type string conversions and validation are implemented in [tsk/fs/fs_types.c]().

Sources: [tsk/fs/fs_types.c](), [tsk/fs/tsk_fs.h]()

---

# Page: Image Format Handling

# Image Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tsk/img/aff.c](tsk/img/aff.c)
- [tsk/img/aff.h](tsk/img/aff.h)
- [tsk/img/ewf.cpp](tsk/img/ewf.cpp)
- [tsk/img/ewf.h](tsk/img/ewf.h)
- [tsk/img/img_writer.cpp](tsk/img/img_writer.cpp)
- [tsk/img/img_writer.h](tsk/img/img_writer.h)
- [tsk/img/qcow.cpp](tsk/img/qcow.cpp)
- [tsk/img/vhd.cpp](tsk/img/vhd.cpp)
- [tsk/img/vhd.h](tsk/img/vhd.h)
- [tsk/img/vmdk.cpp](tsk/img/vmdk.cpp)
- [tsk/img/vmdk.h](tsk/img/vmdk.h)

</details>



This page describes the disk image abstraction layer in the Sleuth Kit C/C++ library (`libtsk`). It covers the `TSK_IMG_INFO` interface, the supported read formats, how format-specific backends are structured, thread safety, and the VHD image writer. For the file system layer that sits on top of this abstraction, see [File System Support](#4.1). For how the automation framework uses image handles, see [Automation Framework](#4.4).

---

## The Core Abstraction: `TSK_IMG_INFO`

All image format backends in the `tsk/img/` directory present a uniform interface to the rest of the library through the `TSK_IMG_INFO` structure (also typedef'd as `IMG_INFO`). The structure carries the total image size, sector size, image type identifier, and a set of function pointers that the rest of the library calls without needing to know the underlying format.

Every format-specific `open` function allocates a larger, format-specific struct whose first member is `IMG_INFO img_info`. This allows safe casting between the base type and the concrete type — a classic C-based polymorphism pattern.

**Conceptual diagram: TSK_IMG_INFO polymorphism**

```mermaid
classDiagram
    class TSK_IMG_INFO {
        +TSK_IMG_TYPE_ENUM itype
        +TSK_OFF_T size
        +unsigned int sector_size
        +unsigned int num_img
        +read()
        +close()
        +imgstat()
    }
    class IMG_RAW_INFO {
        +IMG_INFO img_info
        +TSK_IMG_WRITER* img_writer
    }
    class IMG_EWF_INFO {
        +IMG_INFO img_info
        +libewf_handle_t* handle
        +char md5hash[33]
        +char sha1hash[41]
        +tsk_lock_t read_lock
    }
    class IMG_AFF_INFO {
        +IMG_INFO img_info
        +AFFILE* af_file
        +tsk_lock_t read_lock
        +TSK_OFF_T seek_pos
        +uint16_t type
    }
    class IMG_VMDK_INFO {
        +IMG_INFO img_info
        +libvmdk_handle_t* handle
        +tsk_lock_t read_lock
    }
    class IMG_VHDI_INFO {
        +IMG_INFO img_info
        +libvhdi_file_t* handle
        +tsk_lock_t read_lock
    }
    class IMG_QCOW_INFO {
        +IMG_INFO img_info
        +libqcow_file_t* handle
        +tsk_lock_t read_lock
    }
    TSK_IMG_INFO <|-- IMG_RAW_INFO
    TSK_IMG_INFO <|-- IMG_EWF_INFO
    TSK_IMG_INFO <|-- IMG_AFF_INFO
    TSK_IMG_INFO <|-- IMG_VMDK_INFO
    TSK_IMG_INFO <|-- IMG_VHDI_INFO
    TSK_IMG_INFO <|-- IMG_QCOW_INFO
```

Sources: [tsk/img/ewf.h:36-45](), [tsk/img/aff.h:40-48](), [tsk/img/vmdk.h:33-39](), [tsk/img/vhd.h:34-38]()

---

## Supported Read Formats

| Format | `TSK_IMG_TYPE_ENUM` value | External library | Entry point | File(s) |
|---|---|---|---|---|
| Raw / DD | `TSK_IMG_TYPE_RAW` | None | `raw_open` | `tsk/img/raw.cpp` |
| EWF / E01 | `TSK_IMG_TYPE_EWF_EWF` | `libewf` | `ewf_open` | `tsk/img/ewf.cpp` |
| AFF | `TSK_IMG_TYPE_AFF_AFF` | `afflib` | `aff_open` | `tsk/img/aff.c` |
| AFD | `TSK_IMG_TYPE_AFF_AFD` | `afflib` | `aff_open` | `tsk/img/aff.c` |
| AFM | `TSK_IMG_TYPE_AFF_AFM` | `afflib` | `aff_open` | `tsk/img/aff.c` |
| VMDK | `TSK_IMG_TYPE_VMDK_VMDK` | `libvmdk` | `vmdk_open` | `tsk/img/vmdk.cpp` |
| QCOW / QCOW2 | `TSK_IMG_TYPE_QCOW_QCOW` | `libqcow` | `qcow_open` | `tsk/img/qcow.cpp` |
| VHD | `TSK_IMG_TYPE_VHD_VHD` | `libvhdi` | `vhdi_open` | `tsk/img/vhd.cpp` |

All optional format libraries (libewf, afflib, libvmdk, libqcow, libvhdi) are guarded by compile-time `HAVE_LIBxxx` preprocessor flags. See [Build System](#6.1) for how these are detected.

Sources: [tsk/img/ewf.cpp:1-20](), [tsk/img/aff.c:1-18](), [tsk/img/vmdk.cpp:1-18](), [tsk/img/qcow.cpp:1-20](), [tsk/img/vhd.cpp:1-20]()

---

## Format Open Sequence

Each format's `open` function follows the same pattern:

**Diagram: open function sequence (EWF as representative example)**

```mermaid
sequenceDiagram
    participant "Caller" as C
    participant "ewf_open()" as O
    participant "libewf" as L
    participant "IMG_EWF_INFO" as I

    C->>O: "ewf_open(num_img, images[], ssize)"
    O->>L: "LIBEWF_GLOB(images[0], ...)"
    note over O: "Auto-expands E01/E02/E03... segments"
    O->>L: "libewf_check_file_signature()"
    L-->>O: "signature match result"
    O->>L: "libewf_handle_initialize(&handle)"
    O->>L: "LIBEWF_HANDLE_OPEN(handle, images, LIBEWF_OPEN_READ)"
    O->>L: "libewf_handle_get_media_size(handle, &size)"
    O->>L: "libewf_handle_get_utf8_hash_value_md5()"
    O->>I: "set itype, read, close, imgstat, read_lock"
    O-->>C: "return (TSK_IMG_INFO*) ewf_info"
```

Sources: [tsk/img/ewf.cpp:246-473]()

The same basic flow applies to `vmdk_open`, `vhdi_open`, `qcow_open`, and `aff_open`: allocate the format-specific info struct, verify the file signature, initialize the external library handle, query the media size, populate `itype`/`size`/`sector_size`, assign function pointers, initialize the read lock, and return the base `TSK_IMG_INFO*`.

Notable VMDK difference: `vmdk_open` also calls `libvmdk_handle_open_extent_data_files` to load split extent files referenced by the descriptor [tsk/img/vmdk.cpp:231-244]().

AFF difference: `aff_open` uses `af_identify_file_type` to distinguish AFF, AFD, and AFM sub-types [tsk/img/aff.c:316-341]().

EWF segment globbing: when a single filename is passed, `glob_E01` calls `LIBEWF_GLOB` to automatically discover all sibling segment files (`.E01`, `.E02`, …) [tsk/img/ewf.cpp:214-244]().

---

## Thread Safety

Each format backend embeds a `tsk_lock_t read_lock` in its info struct. All read operations (`ewf_image_read`, `vmdk_image_read`, `vhdi_image_read`, `qcow_image_read`, `aff_read`) acquire this lock before calling into the external library and release it on return or error. This is necessary because the underlying libraries are documented as not fully thread-safe.

Example from EWF [tsk/img/ewf.cpp:113-137]():
```c
tsk_take_lock(&(ewf_info->read_lock));
cnt = LIBEWF_HANDLE_READ_BUFFER_AT_OFFSET(ewf_info->handle, buf, len, offset, &ewf_error);
// ... error handling ...
tsk_release_lock(&(ewf_info->read_lock));
```

The raw format uses `TSK_IMG_INFO`'s built-in `cache_lock` instead, since caching is managed at the `TSK_IMG_INFO` level for raw reads.

---

## VHD Image Writer

The image writer is a Windows-only subsystem that allows the Sleuth Kit to record data read from a **raw image** (physical device or raw file) into a dynamically-expanding VHD file on disk. It is declared in `tsk/img/img_writer.h` and implemented in `tsk/img/img_writer.cpp`.

The writer is **only** available when `TSK_WIN32` is defined. On non-Windows platforms, `tsk_img_writer_create` returns `TSK_ERR` unconditionally [tsk/img/img_writer.cpp:684-690]().

### `TSK_IMG_WRITER` Struct

Defined in [tsk/img/img_writer.h:33-66]():

| Field | Type | Purpose |
|---|---|---|
| `img_info` | `TSK_IMG_INFO*` | Reference back to the source raw image |
| `is_finished` | `int` | Set to 1 when finalization completes |
| `finishProgress` | `int` | 0–100 progress indicator during finalization |
| `cancelFinish` | `int` | Set to 1 to abort finalization |
| `hadErrorExtending` | `int` | Set when a `WriteFile` error occurs; prevents further writes |
| `outputFileHandle` | `HANDLE` | Win32 file handle for the output VHD |
| `footer` | `unsigned char*` | Cached VHD footer bytes (512 bytes) |
| `blockSize` | `uint32_t` | Fixed at `0x200000` (2 MB) |
| `totalBlocks` | `uint32_t` | Total number of blocks for the image |
| `blockStatus` | `IMG_WRITER_BLOCK_STATUS_ENUM*` | Per-block state: UNALLOC / ALLOC / FINISHED |
| `blockToSectorNumber` | `uint32_t*` | Starting sector number for each block in the VHD |
| `blockToSectorBitmap` | `unsigned char**` | Per-block sector write bitmap |
| `add` | function pointer | `tsk_img_writer_add` — write a data buffer into the VHD |
| `close` | function pointer | `tsk_img_writer_close` — close handles and free memory |
| `finish_image` | function pointer | `tsk_img_writer_finish_image` — complete any unwritten blocks |

### VHD Format Constants

From [tsk/img/img_writer.cpp:30-33]():

| Constant | Value | Meaning |
|---|---|---|
| `VHD_MAX_IMAGE_SIZE` | `2 000 000 000 000` | ~2 TB maximum supported source size |
| `VHD_DEFAULT_BLOCK_SIZE` | `0x200000` | 2 MB per VHD block (required by Windows) |
| `VHD_SECTOR_SIZE` | `0x200` | 512 bytes per sector |
| `VHD_FOOTER_LENGTH` | `0x200` | 512-byte VHD footer/header |
| `VHD_DISK_HEADER_LENGTH` | `0x400` | 1024-byte dynamic disk header |

### VHD File Layout

The output VHD is a **dynamic** (sparse) VHD. Its on-disk structure is:

```mermaid
block-beta
    columns 1
    A["Footer (backup copy) — 512 bytes at offset 0x0"]
    B["Dynamic Disk Header — 1024 bytes at offset 0x200"]
    C["Block Allocation Table (BAT) — 4 bytes per block, padded to sector boundary"]
    D["Data Blocks (variable)\nEach block = sector bitmap + 2 MB payload"]
    E["Footer (primary) — 512 bytes at end of file"]
```

Sources: [tsk/img/img_writer.cpp:692-860](), [tsk/img/img_writer.cpp:406-517]()

### Block Lifecycle

Each block progresses through three states tracked by `blockStatus`:

```mermaid
stateDiagram-v2
    [*] --> "IMG_WRITER_BLOCK_STATUS_UNALLOC": "initial state"
    "IMG_WRITER_BLOCK_STATUS_UNALLOC" --> "IMG_WRITER_BLOCK_STATUS_ALLOC": "addNewBlock() called"
    "IMG_WRITER_BLOCK_STATUS_ALLOC" --> "IMG_WRITER_BLOCK_STATUS_FINISHED": "all sectors written\n(checkIfBlockIsFinished)"
    "IMG_WRITER_BLOCK_STATUS_FINISHED" --> "IMG_WRITER_BLOCK_STATUS_FINISHED": "future writes ignored"
```

Sources: [tsk/img/img_writer.cpp:107-130](), [tsk/img/img_writer.cpp:341-364]()

### Public API

| Function | Signature | Description |
|---|---|---|
| `tsk_img_writer_create` | `(TSK_IMG_INFO*, const TSK_TCHAR* outputFileName) → TSK_RETVAL_ENUM` | Allocate writer, write VHD headers, attach to raw image |
| `tsk_img_writer_finish` | `(TSK_IMG_INFO*) → TSK_RETVAL_ENUM` | Read and write any remaining unfinished blocks |

`tsk_img_writer_create` enforces that the source image must be `TSK_IMG_TYPE_RAW` and must consist of exactly one file (no split raws) [tsk/img/img_writer.cpp:711-726]().

`tsk_img_writer_finish` iterates over every block not yet in `IMG_WRITER_BLOCK_STATUS_FINISHED`, reads the source image in `TSK_IMG_INFO_CACHE_LEN` chunks via `tsk_img_read`, which in turn triggers `tsk_img_writer_add` for each chunk [tsk/img/img_writer.cpp:610-672]().

### Write Flow

```mermaid
flowchart TD
    A["tsk_img_read() called by consumer"] --> B["raw_read() invoked"]
    B --> C["cache populated from source"]
    B --> D["img_writer->add() called\nwith buffer and offset"]
    D --> E{"block in VHD?"}
    E -- "no" --> F["addNewBlock()\nwrite sector bitmap + data\nupdate BAT entry\nappend footer"]
    E -- "yes (ALLOC)" --> G["addToExistingBlock()\nseek to block position\nwrite only new sectors\nupdate sector bitmap"]
    E -- "yes (FINISHED)" --> H["no-op"]
    F --> I["checkIfBlockIsFinished()"]
    G --> I
    I -- "all sectors present" --> J["blockStatus = FINISHED\nfree sector bitmap memory"]
    I -- "sectors missing" --> K["blockStatus stays ALLOC"]
```

Sources: [tsk/img/img_writer.cpp:527-563](), [tsk/img/img_writer.cpp:133-336]()

### Error Handling During Extension

If `WriteFile` fails while writing a new block (e.g., disk full), `addNewBlock` sets `writer->hadErrorExtending = 1` and writes the footer at the last valid position so the VHD remains valid and mountable up to that point. All subsequent `add` calls become no-ops [tsk/img/img_writer.cpp:214-336]().

---

## EWF Metadata Extraction

For EWF images, `ewf_get_details` (declared in `tsk/img/ewf.h` and implemented in `tsk/img/ewf.cpp`) returns a string of acquisition metadata read from the E01 header sections, including:

- Description, Case Number, Evidence Number, Examiner Name, Notes
- Device Model, Serial Number, Device Label
- Acquired Date, System Date, Acquiry OS and Software Version

This information is surfaced via `libewf_handle_get_utf8_header_value` calls [tsk/img/ewf.cpp:574-601](). MD5 and SHA1 hash values stored in the E01 are also retrieved during `ewf_open` and stored in `IMG_EWF_INFO.md5hash` / `IMG_EWF_INFO.sha1hash` [tsk/img/ewf.cpp:388-425]().

---

## Format Detection and Platform Notes

- On **Windows**, path separators are normalized from `/` to `\` before passing paths to external libraries. This is handled inside each `_open` function [tsk/img/ewf.cpp:273-278](), [tsk/img/vmdk.cpp:191-196]().
- Wide-character (`wchar_t`) API variants are selected on Windows via preprocessor macros (`LIBEWF_GLOB libewf_glob_wide`, `LIBVMDK_HANDLE_OPEN libvmdk_handle_open_wide`, etc.) [tsk/img/ewf.cpp:36-51](), [tsk/img/vmdk.cpp:27-34]().
- `afflib` does not provide a wide-character API; the AFF open function converts the path from `wchar_t*` to a UTF-8 `char*` and rejects non-Latin characters [tsk/img/aff.c:247-283]().
- Each library's file signature is checked **before** calling the full open function, so an incorrect format returns `TSK_ERR_IMG_MAGIC` quickly [tsk/img/ewf.cpp:328-339](), [tsk/img/vmdk.cpp:217-228](), [tsk/img/vhd.cpp:219-232](), [tsk/img/qcow.cpp:221-234]().

---

# Page: Hash Database Management

# Hash Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API-CHANGES.txt](API-CHANGES.txt)
- [Makefile.am](Makefile.am)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [tools/hashtools/hfind.cpp](tools/hashtools/hfind.cpp)
- [tsk/hashdb/hashkeeper.c](tsk/hashdb/hashkeeper.c)
- [tsk/hashdb/sqlite_hdb.cpp](tsk/hashdb/sqlite_hdb.cpp)
- [tsk/hashdb/tsk_hashdb.h](tsk/hashdb/tsk_hashdb.h)
- [tsk/hashdb/tsk_hashdb_i.h](tsk/hashdb/tsk_hashdb_i.h)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



## Purpose and Scope

This page describes the hash database subsystem in the Sleuth Kit C/C++ library (`tsk/hashdb/`). It covers the `TSK_HDB_INFO` interface, the supported text-format database types (NSRL, md5sum, HashKeeper, EnCase), the native SQLite hash database format, the binary search index mechanism and its index-of-index optimization, and the public C and C++ API (`tsk_hdb_open`, `tsk_hdb_lookup_str`, `tsk_hdb_add_entry`, etc.).

Hash database lookups are used during image analysis to identify known files by their MD5/SHA1/SHA256 hash. For the command-line tool that wraps this API, see [hfind](#5.2). For the automation framework that drives hash lookups during a full image ingest, see [Automation Framework](#4.4).

---

## Subsystem Overview

The hash database subsystem lives under `tsk/hashdb/` and is compiled into `libtskhashdb.la`, which is linked into the main `libtsk` library.

**Component source files:**

| File | Role |
|------|------|
| `tsk/hashdb/tsk_hashdb.h` | Public API header; `TSK_HDB_INFO` struct definition |
| `tsk/hashdb/tsk_hashdb_i.h` | Internal header; declares all format-specific functions |
| `tsk/hashdb/tsk_hashdb.cpp` | Top-level dispatch: `tsk_hdb_open`, `tsk_hdb_create`, all public wrappers |
| `tsk/hashdb/hdb_base.cpp` | Default (stub) implementations of the `TSK_HDB_INFO` function pointer table |
| `tsk/hashdb/binsrch_index.cpp` | Binary search index: creation, sorting, and lookup for text-format databases |
| `tsk/hashdb/nsrl.cpp` | NSRL format parser and index builder |
| `tsk/hashdb/md5sum.cpp` | md5sum format parser and index builder |
| `tsk/hashdb/encase.cpp` | EnCase format parser and index builder |
| `tsk/hashdb/hashkeeper.c` | HashKeeper CSV format parser and index builder |
| `tsk/hashdb/idxonly.cpp` | Allows opening only an index file without the original database |
| `tsk/hashdb/sqlite_hdb.cpp` | Native SQLite database: creation, lookup, and mutation |
| `tsk/hashdb/tsk_hash_info.h` | `TskHashInfo` C++ helper struct for verbose lookup results |

Sources: [tsk/hashdb/tsk_hashdb.h:1-314](), [Makefile.am:299-311]()

---

## Architecture

### Module Hierarchy

```mermaid
graph TD
    PublicAPI["Public API\ntsk_hdb_open / tsk_hdb_lookup_str\ntsk_hdb_add_entry / tsk_hdb_create\n(tsk_hashdb.cpp)"]
    BaseStruct["TSK_HDB_INFO\n(function pointer table)\n(hdb_base.cpp)"]
    BinSrch["TSK_HDB_BINSRCH_INFO\n(binsrch_index.cpp)"]
    SQLite["TSK_SQLITE_HDB_INFO\n(sqlite_hdb.cpp)"]
    NSRL["nsrl.cpp"]
    MD5SUM["md5sum.cpp"]
    EnCase["encase.cpp"]
    HK["hashkeeper.c"]
    IdxOnly["idxonly.cpp"]

    PublicAPI --> BaseStruct
    BaseStruct --> BinSrch
    BaseStruct --> SQLite
    BinSrch --> NSRL
    BinSrch --> MD5SUM
    BinSrch --> EnCase
    BinSrch --> HK
    BinSrch --> IdxOnly
```

Sources: [tsk/hashdb/tsk_hashdb_i.h:57-154](), [tsk/hashdb/tsk_hashdb.h:115-137]()

---

## Supported Database Types

The `TSK_HDB_DBTYPE_ENUM` enumerates all supported types:

| Enum Value | String | File Format | Writable | Uses External Index |
|---|---|---|---|---|
| `TSK_HDB_DBTYPE_NSRL_ID` | `nsrl` | NIST NSRL CSV | No | Yes |
| `TSK_HDB_DBTYPE_MD5SUM_ID` | `md5sum` | md5sum output | No | Yes |
| `TSK_HDB_DBTYPE_HK_ID` | `hk` | HashKeeper CSV | No | Yes |
| `TSK_HDB_DBTYPE_ENCASE_ID` | `encase` | EnCase binary | No | Yes |
| `TSK_HDB_DBTYPE_IDXONLY_ID` | *(index only)* | `.idx` file only | No | Yes |
| `TSK_HDB_DBTYPE_SQLITE_ID` | `.kdb` | SQLite | Yes | No |

The `TSK_HDB_OPEN_ENUM` flag `TSK_HDB_OPEN_IDXONLY` allows opening a pre-built index file (`.idx`) without requiring the original text database to be present.

Sources: [tsk/hashdb/tsk_hashdb.h:78-100]()

---

## The `TSK_HDB_INFO` Interface

`TSK_HDB_INFO` is the base struct for all open hash database handles. It contains both data fields and a table of function pointers, enabling polymorphic behavior across database types.

### Struct Layout

```mermaid
classDiagram
    class TSK_HDB_INFO {
        +TSK_TCHAR* db_fname
        +char db_name[512]
        +TSK_HDB_DBTYPE_ENUM db_type
        +tsk_lock_t lock
        +uint8_t transaction_in_progress
        +get_db_path()
        +get_display_name()
        +uses_external_indexes()
        +get_index_path()
        +has_index()
        +make_index()
        +open_index()
        +lookup_str()
        +lookup_raw()
        +lookup_verbose_str()
        +accepts_updates()
        +add_entry()
        +begin_transaction()
        +commit_transaction()
        +rollback_transaction()
        +close_db()
    }
    class TSK_HDB_BINSRCH_INFO {
        +FILE* hDb
        +TSK_HDB_HTYPE_ENUM hash_type
        +uint16_t hash_len
        +TSK_TCHAR* idx_fname
        +FILE* hIdx
        +FILE* hIdxTmp
        +TSK_TCHAR* uns_fname
        +TSK_OFF_T idx_size
        +uint16_t idx_off
        +size_t idx_llen
        +char* idx_lbuf
        +TSK_TCHAR* idx_idx_fname
        +uint64_t* idx_offsets
        +get_entry()
    }
    class TSK_SQLITE_HDB_INFO {
        +sqlite3* db
        +insert_md5_into_hashes
        +insert_into_file_names
        +insert_into_comments
        +select_from_hashes_by_md5
        +select_from_file_names
        +select_from_comments
    }
    TSK_HDB_INFO <|-- TSK_HDB_BINSRCH_INFO
    TSK_HDB_INFO <|-- TSK_SQLITE_HDB_INFO
```

- `TSK_HDB_BINSRCH_INFO` extends `TSK_HDB_INFO` for all text-format databases. It holds the open file handle to the database, the binary search index state, and a `get_entry` function pointer that each format provides for decoding a matching row once the index finds the correct file offset.
- `TSK_SQLITE_HDB_INFO` extends `TSK_HDB_INFO` for the native SQLite format. It holds a `sqlite3*` handle and a set of pre-compiled `sqlite3_stmt*` prepared statements.

Sources: [tsk/hashdb/tsk_hashdb.h:115-158](), [tsk/hashdb/sqlite_hdb.cpp:35-45]()

### Hash Algorithm Types

```c
TSK_HDB_HTYPE_MD5_ID     = 1   // 32 hex chars
TSK_HDB_HTYPE_SHA1_ID    = 2   // 40 hex chars
TSK_HDB_HTYPE_SHA2_256_ID = 4  // 64 hex chars
```

The lookup functions `tsk_hdb_lookup_str` and `tsk_hdb_lookup_raw` accept hashes as either hex strings (`char *`) or raw binary (`uint8_t *`). Algorithm selection is implied by the hash length.

Sources: [tsk/hashdb/tsk_hashdb.h:41-73]()

---

## Text-Format Databases and the Binary Search Index

### How the Index Works

Text-format databases (NSRL, md5sum, HashKeeper, EnCase) are large flat files that are not natively sorted and are not suitable for real-time lookups. TSK pre-processes them into a sorted external binary search index file (`.idx`).

**Index file structure:**

Each line in the `.idx` file is fixed-length:

```
<hash_hex>,<16-digit-decimal-offset>\r\n
```

- The hash is the hex-encoded value (32 chars for MD5, 40 for SHA1).
- The offset is the byte offset in the original database file where the entry begins.
- Total line length = `TSK_HDB_IDX_LEN(hash_type)` = hash length + 16 + 2.

Two special header lines always appear at the top (they sort before any real entry because their prefix starts with `0000...`):
- `TSK_HDB_IDX_HEAD_TYPE_STR` — records the DB type string.
- `TSK_HDB_IDX_HEAD_NAME_STR` — records the DB display name.

Sources: [tsk/hashdb/tsk_hashdb_i.h:41-56]()

### Index Creation

Index creation follows this sequence for each format:

```mermaid
sequenceDiagram
    participant C as "Caller (hfind / API)"
    participant D as "tsk_hdb_make_index()\n(tsk_hashdb.cpp)"
    participant F as "Format make_index()\n(e.g. hk_makeindex)"
    participant B as "hdb_binsrch_idx_initialize()\nhdb_binsrch_idx_add_entry_str()\nhdb_binsrch_idx_finalize()\n(binsrch_index.cpp)"

    C->>D: tsk_hdb_make_index(hdb_info, htype_str)
    D->>F: hdb_info->make_index(hdb_info, htype_str)
    F->>B: hdb_binsrch_idx_initialize() -- opens temp unsorted file
    loop "each record in DB file"
        F->>F: parse hash + offset from text record
        F->>B: hdb_binsrch_idx_add_entry_str(hash, offset)
    end
    F->>B: hdb_binsrch_idx_finalize() -- sorts temp file, writes final .idx
```

- The unsorted index is written to a temporary file (`uns_fname`).
- `hdb_binsrch_idx_finalize` sorts it and writes the final `.idx` file.
- Consecutive entries with the same hash value are deduplicated in the index (only the first offset is stored); the `get_entry` function walks forward from that offset to return all matching names.

Sources: [tsk/hashdb/tsk_hashdb_i.h:80-98](), [tsk/hashdb/hashkeeper.c:265-352]()

### Index-of-Index Optimization

To avoid a full binary search on every lookup, `TSK_HDB_BINSRCH_INFO` maintains a second-level index:

- `idx_idx_fname` — path of the index-of-index file.
- `idx_offsets` — an in-memory array that maps the **first 3 hex characters** of a hash value (i.e., 12 bits, 4096 possible values) to the byte offset in the `.idx` file where entries with that prefix begin.

On lookup, the 3-character prefix is used to jump directly to the relevant section of the index file, narrowing the binary search range dramatically for large databases.

Sources: [tsk/hashdb/tsk_hashdb.h:142-158]()

### Format-Specific Entry Parsers

Each text format provides a `get_entry` function assigned to `TSK_HDB_BINSRCH_INFO.get_entry`:

| Format | Open Function | make_index | get_entry |
|---|---|---|---|
| NSRL | `nsrl_open` | `nsrl_makeindex` | `nsrl_getentry` |
| md5sum | `md5sum_open` | `md5sum_makeindex` | `md5sum_getentry` |
| HashKeeper | `hk_open` | `hk_makeindex` | `hk_getentry` |
| EnCase | `encase_open` | `encase_make_index` | `encase_get_entry` |
| Index-only | `idxonly_open` | `idxonly_makeindex` | `idxonly_getentry` |

Each `test()` function (e.g., `hk_test`, `nsrl_test`, `encase_test`) is called during `tsk_hdb_open` to auto-detect the format by reading the file header.

Sources: [tsk/hashdb/tsk_hashdb_i.h:100-139](), [tsk/hashdb/hashkeeper.c:26-75]()

---

## SQLite Hash Databases

### Schema

The native SQLite format (`.kdb` files) does not use an external index. The schema is created by `sqlite_hdb_create_tables`:

```mermaid
erDiagram
    "db_properties" {
        TEXT name
        TEXT value
    }
    "hashes" {
        INTEGER id PK
        BINARY_16 md5 UNIQUE
        BINARY_20 sha1
        BINARY_32 sha2_256
    }
    "file_names" {
        TEXT name PK
        INTEGER hash_id PK
    }
    "comments" {
        TEXT comment PK
        INTEGER hash_id PK
    }
    "hashes" ||--o{ "file_names" : "hash_id"
    "hashes" ||--o{ "comments" : "hash_id"
```

- Hash values are stored as **binary blobs** (not hex strings) for compact storage and index efficiency.
- An index `md5_index` on `hashes(md5)` is created at schema time.
- The `db_properties` table stores a `Schema Version` property (currently `"1"`).

Sources: [tsk/hashdb/sqlite_hdb.cpp:76-103]()

### Prepared Statements

On open, `sqlite_hdb_open` calls `prepare_statements`, which compiles and caches six `sqlite3_stmt*` objects in `TSK_SQLITE_HDB_INFO`:

| Statement Field | SQL |
|---|---|
| `insert_md5_into_hashes` | `INSERT OR IGNORE INTO hashes (md5) VALUES (?)` |
| `insert_into_file_names` | `INSERT OR IGNORE INTO file_names (name, hash_id) VALUES (?, ?)` |
| `insert_into_comments` | `INSERT OR IGNORE INTO comments (comment, hash_id) VALUES (?, ?)` |
| `select_from_hashes_by_md5` | `SELECT id, md5 from hashes where md5 = ? limit 1` |
| `select_from_file_names` | `SELECT name from file_names where hash_id = ?` |
| `select_from_comments` | `SELECT comment from comments where hash_id = ?` |

Sources: [tsk/hashdb/sqlite_hdb.cpp:118-146]()

### Transaction Support

Only the SQLite backend implements `accepts_updates()` as true. The `tsk_hdb_begin_transaction`, `tsk_hdb_commit_transaction`, and `tsk_hdb_rollback_transaction` functions wrap SQLite `BEGIN`, `COMMIT`, and `ROLLBACK` and are used by bulk-ingest callers (e.g. `hfind -a`) to improve write throughput.

The `transaction_in_progress` flag in `TSK_HDB_INFO` guards against nested or out-of-order calls.

Sources: [tsk/hashdb/tsk_hashdb.h:115-137](), [tsk/hashdb/sqlite_hdb.cpp:274-311]()

---

## Public C API

All public functions are declared in `tsk/hashdb/tsk_hashdb.h` and dispatch through the `TSK_HDB_INFO` function pointer table.

### Opening and Closing

| Function | Description |
|---|---|
| `tsk_hdb_create(TSK_TCHAR*)` | Create a new empty SQLite `.kdb` database |
| `tsk_hdb_open(TSK_TCHAR*, TSK_HDB_OPEN_ENUM)` | Open an existing database; auto-detects format |
| `tsk_hdb_close(TSK_HDB_INFO*)` | Close and free all resources |

`tsk_hdb_open` with `TSK_HDB_OPEN_IDXONLY` opens an `.idx` file without the original database.

### Index Operations

| Function | Description |
|---|---|
| `tsk_hdb_uses_external_indexes(TSK_HDB_INFO*)` | Returns true for text-format databases |
| `tsk_hdb_has_idx(TSK_HDB_INFO*, TSK_HDB_HTYPE_ENUM)` | Checks whether an index file exists for the given hash type |
| `tsk_hdb_make_index(TSK_HDB_INFO*, TSK_TCHAR*)` | Builds the binary search index |
| `tsk_hdb_open_idx(TSK_HDB_INFO*, TSK_HDB_HTYPE_ENUM)` | Opens an existing index for use in lookups |
| `tsk_hdb_get_idx_path(TSK_HDB_INFO*, TSK_HDB_HTYPE_ENUM)` | Returns the path to the index file |
| `tsk_hdb_is_idx_only(TSK_HDB_INFO*)` | Returns true if opened in index-only mode |

### Lookups

| Function | Signature | Returns |
|---|---|---|
| `tsk_hdb_lookup_str` | `(hdb_info, hash_str, flags, callback, ptr)` | `-1` error, `0` not found, `1` found |
| `tsk_hdb_lookup_raw` | `(hdb_info, hash_bytes, len, flags, callback, ptr)` | same |
| `tsk_hdb_lookup_verbose_str` | `(hdb_info, hash_str, output_ptr)` | same |

The `TSK_HDB_LOOKUP_FN` callback signature is:
```c
TSK_WALK_RET_ENUM callback(TSK_HDB_INFO*, const char *hash, const char *name, void *ptr)
```

With `TSK_HDB_FLAG_QUICK`, the callback is not invoked — only the found/not-found return value is provided.

### Mutations (SQLite only)

| Function | Description |
|---|---|
| `tsk_hdb_accepts_updates(TSK_HDB_INFO*)` | Returns true only for SQLite databases |
| `tsk_hdb_add_entry(hdb_info, name, md5, sha1, sha256, comment)` | Add a hash entry |
| `tsk_hdb_begin_transaction` | Begin a SQLite transaction |
| `tsk_hdb_commit_transaction` | Commit the transaction |
| `tsk_hdb_rollback_transaction` | Roll back the transaction |

Sources: [tsk/hashdb/tsk_hashdb.h:170-191]()

### C++ Wrapper

`TskHdbInfo` is a thin RAII C++ wrapper around `TSK_HDB_INFO*` defined in `tsk_hashdb.h`. Its destructor calls `tsk_hdb_close`. It exposes `open()`, `lookupStr()`, `lookupRaw()`, `createIndex()`, `hasIndex()`, and `getDbType()`.

Sources: [tsk/hashdb/tsk_hashdb.h:205-312]()

---

## Lookup Flow (Text-Format Database)

```mermaid
sequenceDiagram
    participant Caller
    participant API as "tsk_hdb_lookup_str()\n(tsk_hashdb.cpp)"
    participant Binsrch as "hdb_binsrch_lookup_str()\n(binsrch_index.cpp)"
    participant Idx as ".idx file"
    participant DB as "Original DB file"
    participant Fmt as "Format get_entry()\n(e.g. hk_getentry)"
    participant CB as "TSK_HDB_LOOKUP_FN callback"

    Caller->>API: tsk_hdb_lookup_str(hdb, hash, flags, cb, ptr)
    API->>Binsrch: hdb_info->lookup_str(...)
    Binsrch->>Binsrch: Use idx_offsets to find starting position in .idx
    Binsrch->>Idx: Binary search fixed-length lines for hash
    Idx-->>Binsrch: byte offset in original DB
    alt "TSK_HDB_FLAG_QUICK set"
        Binsrch-->>API: return 1 (found)
    else "Full lookup"
        Binsrch->>Fmt: hdb_binsrch_info->get_entry(hdb, hash, offset, flags, cb, ptr)
        Fmt->>DB: fseek to offset, read record(s)
        Fmt->>CB: callback(hdb, hash, name, ptr)
        CB-->>Fmt: TSK_WALK_CONT / STOP / ERROR
        Fmt-->>Binsrch: 0 (success) or 1 (error)
        Binsrch-->>API: 1 (found)
    end
    API-->>Caller: -1 / 0 / 1
```

Sources: [tsk/hashdb/tsk_hashdb_i.h:80-98](), [tsk/hashdb/hashkeeper.c:372-476]()

---

## `hfind` Command-Line Usage

The `tools/hashtools/hfind.cpp` tool exposes the full API via command line. Key operations:

| Mode | Flags | Behavior |
|---|---|---|
| Create SQLite DB | `-c db.kdb` | Calls `tsk_hdb_create` |
| Build index | `-i nsrl-md5 db_file` | Calls `tsk_hdb_make_index` |
| Lookup (quick) | `-q db_file hash` | `TSK_HDB_FLAG_QUICK`; prints `1` or `0` |
| Lookup (names) | `db_file hash` | Calls `tsk_hdb_lookup_str` with `lookup_act` callback |
| Lookup from file | `-f hash_file db_file` | Reads hashes line-by-line from a file |
| Add hash | `-a db.kdb hash` | Calls `tsk_hdb_add_entry`; requires SQLite DB |
| Extended output | `-e db_file hash` | `TSK_HDB_FLAG_EXT`; prints additional metadata |

The supported index types are listed by the macro `TSK_HDB_DBTYPE_SUPPORT_STR`:  
`"nsrl-md5, nsrl-sha1, md5sum, encase, hk"`.

Sources: [tools/hashtools/hfind.cpp:22-44](), [tsk/hashdb/tsk_hashdb.h:92-100]()

---

## Testing

The Catch2-based unit tests for the hash database subsystem live under `test/tsk/hashdb/`:

| Test File | Covers |
|---|---|
| `test_binsrch_index.cpp` | Binary search index creation and lookup |
| `test_hdb_base.cpp` | Base function pointer defaults |
| `test_idxonly.cpp` | Index-only open/lookup |
| `test_incase.cpp` | EnCase format detection, open, and `get_entry` |
| `test_hashkeeper.cpp` | HashKeeper format |
| `test_md5sum.cpp` | md5sum format |
| `test_sqlite_hdb.cpp` | SQLite create, add, lookup, transaction |
| `test_tsk_hashdb.cpp` | Public API `tsk_hdb_open`/`lookup` integration |

Sources: [Makefile.am:776-783]()

---

# Page: Automation Framework

# Automation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/jni/dataModel_SleuthkitJNI.cpp](bindings/java/jni/dataModel_SleuthkitJNI.cpp)
- [bindings/java/jni/dataModel_SleuthkitJNI.h](bindings/java/jni/dataModel_SleuthkitJNI.h)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitCase.java)
- [bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java](bindings/java/src/org/sleuthkit/datamodel/SleuthkitJNI.java)
- [tools/autotools/tsk_comparedir.cpp](tools/autotools/tsk_comparedir.cpp)
- [tools/autotools/tsk_comparedir.h](tools/autotools/tsk_comparedir.h)
- [tools/autotools/tsk_gettimes.cpp](tools/autotools/tsk_gettimes.cpp)
- [tools/autotools/tsk_loaddb.cpp](tools/autotools/tsk_loaddb.cpp)
- [tools/autotools/tsk_recover.cpp](tools/autotools/tsk_recover.cpp)
- [tsk/auto/auto.cpp](tsk/auto/auto.cpp)
- [tsk/auto/auto_db.cpp](tsk/auto/auto_db.cpp)
- [tsk/auto/case_db.cpp](tsk/auto/case_db.cpp)
- [tsk/auto/db_sqlite.cpp](tsk/auto/db_sqlite.cpp)
- [tsk/auto/tsk_auto.h](tsk/auto/tsk_auto.h)
- [tsk/auto/tsk_case_db.h](tsk/auto/tsk_case_db.h)
- [tsk/auto/tsk_db.cpp](tsk/auto/tsk_db.cpp)
- [tsk/auto/tsk_db.h](tsk/auto/tsk_db.h)
- [tsk/auto/tsk_db_sqlite.h](tsk/auto/tsk_db_sqlite.h)
- [tsk/base/tsk_error.c](tsk/base/tsk_error.c)
- [tsk/img/unsupported_types.h](tsk/img/unsupported_types.h)

</details>



The TSK Automation Framework provides a high-level C++ programming interface for analyzing disk images and file systems in a structured manner. It abstracts away many of the low-level complexities of navigating volume systems, file systems, and pools, allowing developers to focus on file processing logic rather than dealing with the intricacies of forensic data structures.

This document explains the architecture and usage of the Automation Framework, which serves as a foundation for building custom forensic applications with The Sleuth Kit. For information about specific tools that utilize this framework, see the Tools and Utilities section [5](#5).

## Architecture Overview

The Automation Framework is built around the `TskAuto` base class, which provides a template method pattern for processing disk images. The framework defines the overall processing flow while allowing customization through virtual methods that can be overridden by subclasses.

**Component relationship — Automation Framework:**

```mermaid
graph TD
    subgraph "tsk/auto"
        TskAuto["TskAuto\n(tsk_auto.h)"]
        TskAutoDb["TskAutoDb\n(tsk_case_db.h)"]
        TskCaseDb["TskCaseDb\n(tsk_case_db.h)"]
        TskDb["TskDb\n(tsk_db.h)"]
        TskDbSqlite["TskDbSqlite\n(tsk_db_sqlite.h)"]

        TskAuto -->|"extends"| TskAutoDb
        TskDb -->|"extends"| TskDbSqlite
        TskCaseDb -->|"owns m_db"| TskDb
        TskAutoDb -->|"writes to m_db"| TskDb
    end

    subgraph "CLI Tools"
        TskRecover["TskRecover\n(tsk_recover.cpp)"]
        TskCompareDir["TskCompareDir\n(tsk_comparedir.cpp)"]
        TskGetTimes["TskGetTimes\n(tsk_gettimes.cpp)"]
    end

    TskAuto -->|"extends"| TskRecover
    TskAuto -->|"extends"| TskCompareDir
    TskAuto -->|"extends"| TskGetTimes

    subgraph "Image Layer"
        IMG["TSK_IMG_INFO"]
        VS["TSK_VS_INFO"]
        FS["TSK_FS_INFO"]
        POOL["TSK_POOL_INFO"]
    end

    TskAuto -->|"opens/reads"| IMG
    TskAuto -->|"traverses"| VS
    TskAuto -->|"analyzes"| FS
    TskAuto -->|"processes"| POOL
```

The framework has two usage patterns:
- **Direct subclassing of `TskAuto`** — used by CLI tools like `tsk_recover`, `tsk_comparedir`, and `tsk_gettimes` to implement custom `processFile()` logic.
- **Via `TskAutoDb` / `TskCaseDb`** — used to populate a SQLite case database with image metadata. `TskCaseDb` manages the database lifecycle; `TskAutoDb` overrides the filter and process callbacks to insert rows.

Sources: [tsk/auto/tsk_auto.h:17-53](), [tsk/auto/tsk_case_db.h:1-60](), [tsk/auto/tsk_db.h:1-60](), [tsk/auto/case_db.cpp:1-46]()

## Processing Flow

The Automation Framework follows a hierarchical processing flow that starts with a disk image and drills down to individual files. The flow is controlled through filter methods that allow customization at each level.

```mermaid
flowchart TD
    Start["Start"] --> OpenImage["openImage()"]
    OpenImage --> FindFilesInImg["findFilesInImg()"]
    
    FindFilesInImg --> FindFilesInVs["findFilesInVs()"]
    FindFilesInVs --> FilterVs{"filterVs()"}
    
    FilterVs -->|"CONT"| VsWalk["Walk Volume System"]
    FilterVs -->|"SKIP/STOP"| End["End"]
    
    VsWalk --> FilterVol{"filterVol()"}
    
    FilterVol -->|"CONT"| HasPool{"hasPool()"}
    FilterVol -->|"SKIP"| NextVol["Next Volume"]
    FilterVol -->|"STOP"| End
    
    HasPool -->|"Yes"| FindFilesInPool["findFilesInPool()"]
    HasPool -->|"No"| FindFilesInFs["findFilesInFs()"]
    
    FindFilesInPool --> FilterPool{"filterPool()"}
    FilterPool -->|"CONT"| WalkPool["Walk Pool Volumes"]
    FilterPool -->|"SKIP"| NextVol
    FilterPool -->|"STOP"| End
    
    WalkPool --> FilterPoolVol{"filterPoolVol()"}
    FilterPoolVol -->|"CONT"| OpenFs["Open File System"]
    FilterPoolVol -->|"SKIP"| NextPoolVol["Next Pool Volume"]
    FilterPoolVol -->|"STOP"| End
    
    FindFilesInFs --> OpenFs
    
    OpenFs --> FilterFs{"filterFs()"}
    FilterFs -->|"CONT"| FsWalk["Walk File System"]
    FilterFs -->|"SKIP"| NextFs["Next File System"]
    FilterFs -->|"STOP"| End
    
    FsWalk --> ProcessFile["processFile()"]
    ProcessFile --> NextFile["Next File"]
    NextFile --> FsWalk
    
    NextFs --> End
    NextPoolVol --> End
    NextVol --> End
```

The typical sequence of operations involves:
1. Opening a disk image
2. Finding and filtering volume systems
3. Processing each volume, checking for storage pools
4. Opening file systems within volumes or pool volumes
5. Walking through the file system hierarchy
6. Processing individual files

Sources: [tsk/auto/auto.cpp:249-318](), [tsk/auto/auto.cpp:329-399](), [tsk/auto/auto.cpp:447-588]()

## TskAuto Class

The `TskAuto` class is the foundation of the Automation Framework. It provides methods for opening disk images, traversing volume systems and file systems, and processing files. It also includes a filtering mechanism to control what gets processed and an error handling system.

**`TskAuto` class interface:**

```mermaid
classDiagram
    class TskAuto {
        +unsigned int m_tag
        #TSK_IMG_INFO* m_img_info
        #bool m_stopAllProcessing
        #std::vector~error_record~ m_errors
        +openImage(int, TSK_TCHAR*[], TSK_IMG_TYPE_ENUM, unsigned int) uint8_t
        +openImageUtf8(int, char*[], TSK_IMG_TYPE_ENUM, unsigned int) uint8_t
        +openImageHandle(TSK_IMG_INFO*) uint8_t
        +closeImage() void
        +findFilesInImg() uint8_t
        +findFilesInVs(TSK_OFF_T) uint8_t
        +findFilesInFs(TSK_OFF_T) uint8_t
        +findFilesInPool(TSK_OFF_T) uint8_t
        +filterVs(TSK_VS_INFO*) TSK_FILTER_ENUM
        +filterVol(TSK_VS_PART_INFO*) TSK_FILTER_ENUM
        +filterFs(TSK_FS_INFO*) TSK_FILTER_ENUM
        +filterPool(TSK_POOL_INFO*) TSK_FILTER_ENUM
        +filterPoolVol(TSK_POOL_VOLUME_INFO*) TSK_FILTER_ENUM
        +processFile(TSK_FS_FILE*, char*)* TSK_RETVAL_ENUM
        +handleError() uint8_t
        +registerError() uint8_t
        +setVolFilterFlags(TSK_VS_PART_FLAG_ENUM) void
        +setFileFilterFlags(TSK_FS_DIR_WALK_FLAG_ENUM) void
        +getStopProcessing() bool
    }
```

Sources: [tsk/auto/tsk_auto.h:68-323]()

### Core Methods

The key methods of the `TskAuto` class include:

| Method Group | Methods | Description |
|--------------|---------|-------------|
| Image Handling | `openImage()`, `closeImage()`, `getImageSize()` | Methods for opening, closing, and getting information about disk images |
| Finding Files | `findFilesInImg()`, `findFilesInVs()`, `findFilesInFs()`, `findFilesInPool()` | Methods for navigating through the image hierarchy |
| File Processing | `processFile()`, `processAttributes()`, `processAttribute()` | Methods for processing files and their attributes |
| Filter Methods | `filterVs()`, `filterVol()`, `filterFs()`, `filterPool()`, `filterPoolVol()` | Methods for controlling which components get processed |
| Utility Methods | `isDotDir()`, `isDir()`, `isFile()`, `isNtfsSystemFiles()`, `isFATSystemFiles()` | Methods for determining file types |
| Error Handling | `registerError()`, `handleError()`, `getErrorList()` | Methods for handling and tracking errors |

Sources: [tsk/auto/auto.cpp:24-226](), [tsk/auto/auto.cpp:977-1157]()

### Extension Points

The most important extension point in the `TskAuto` class is the pure virtual `processFile()` method, which must be implemented by subclasses. It is called for each file and directory found during the file system walk:

```
virtual TSK_RETVAL_ENUM processFile(TSK_FS_FILE * fs_file, const char *path) = 0;
```

The filter methods provide additional extension points that allow subclasses to control which components get processed. Each returns a `TSK_FILTER_ENUM` value:

| Return Value | Meaning |
|---|---|
| `TSK_FILTER_CONT` | Continue processing this component |
| `TSK_FILTER_SKIP` | Skip this component, continue with others |
| `TSK_FILTER_STOP` | Stop all processing immediately |

Default implementations in `TskAuto` return `TSK_FILTER_CONT` for volume systems and file systems, and `TSK_FILTER_SKIP` for pool and pool volumes (since most tools don't support pools by default). Subclasses override the relevant methods to customize behavior.

Utility helper methods available inside `processFile()` and filter callbacks:

| Method | Purpose |
|---|---|
| `isDotDir(fs_file)` | Returns true for `.` and `..` directories |
| `isDir(fs_file)` | Returns true for directories |
| `isFile(fs_file)` | Returns true for regular files |
| `isNtfsSystemFiles(fs_file, path)` | True for NTFS metadata files |
| `isFATSystemFiles(fs_file)` | True for FAT reserved files |

Sources: [tsk/auto/tsk_auto.h:144-157](), [tsk/auto/tsk_auto.h:179-180](), [tsk/auto/auto.cpp:858-917]()

### Error Handling

The `TskAuto` class includes a two-step error handling mechanism:

1. When an error occurs inside a filter or process callback, `registerError()` is called. It records the current TSK error state into an internal `m_errors` list and then calls `handleError()`.
2. The default `handleError()` implementation is a no-op that returns `0`, allowing processing to continue past non-fatal errors.
3. Subclasses override `handleError()` to print, log, or otherwise react to errors. Returning a non-zero value from `handleError()` stops further processing.
4. The collected error list is available via `getErrorList()`.

This design means that by default, `TskAuto` does not abort on errors — it accumulates them. Tools like `TskRecover` and `TskGetTimes` override `handleError()` to print errors to `stderr` immediately while still returning `0` to continue processing.

Sources: [tsk/auto/tsk_auto.h:200-230](), [tsk/auto/auto.cpp:977-1017](), [tools/autotools/tsk_recover.cpp:87-91](), [tools/autotools/tsk_gettimes.cpp:41-51]()

---

## TskAutoDb and TskCaseDb

While `TskAuto` is a general-purpose traversal engine, the framework includes two additional classes specifically for populating a case database during image ingest:

- **`TskAutoDb`** — A concrete subclass of `TskAuto` (`tsk/auto/tsk_case_db.h`) that overrides all filter and process methods to insert rows into a `TskDb` instance.
- **`TskCaseDb`** — A higher-level manager class (`tsk/auto/tsk_case_db.h`) that handles creating or opening a SQLite case database (`TskDbSqlite`) and orchestrating `TskAutoDb` to ingest images into it.
- **`TskDb`** — An abstract C++ interface (`tsk/auto/tsk_db.h`) defining the database operations needed during ingest (e.g., `addImageInfo`, `addVsInfo`, `addFsInfo`, `addFsFile`).
- **`TskDbSqlite`** — The concrete SQLite implementation of `TskDb` (`tsk/auto/tsk_db_sqlite.h`).

**`TskAutoDb` and `TskCaseDb` class structure:**

```mermaid
classDiagram
    class TskAuto {
        +processFile(TSK_FS_FILE*, char*)* TSK_RETVAL_ENUM
        +filterVs(TSK_VS_INFO*) TSK_FILTER_ENUM
        +filterVol(TSK_VS_PART_INFO*) TSK_FILTER_ENUM
        +filterFs(TSK_FS_INFO*) TSK_FILTER_ENUM
        +filterPool(TSK_POOL_INFO*) TSK_FILTER_ENUM
        +filterPoolVol(TSK_POOL_VOLUME_INFO*) TSK_FILTER_ENUM
        +registerError() uint8_t
    }

    class TskAutoDb {
        -TskDb* m_db
        -int64_t m_curImgId
        -int64_t m_curVsId
        -int64_t m_curVolId
        -int64_t m_curFsId
        -int64_t m_curFileId
        -bool m_blkMapFlag
        -bool m_fileHashFlag
        -bool m_noFatFsOrphans
        -bool m_addUnallocSpace
        -TSK_HDB_INFO* m_NSRLDb
        -TSK_HDB_INFO* m_knownBadDb
        +filterVs(TSK_VS_INFO*) TSK_FILTER_ENUM
        +filterVol(TSK_VS_PART_INFO*) TSK_FILTER_ENUM
        +filterFs(TSK_FS_INFO*) TSK_FILTER_ENUM
        +filterPool(TSK_POOL_INFO*) TSK_FILTER_ENUM
        +filterPoolVol(TSK_POOL_VOLUME_INFO*) TSK_FILTER_ENUM
        +processFile(TSK_FS_FILE*, char*) TSK_RETVAL_ENUM
        +addFilesInImgToDb() uint8_t
        +startAddImage(...) uint8_t
        +stopAddImage() void
        +commitAddImage() int64_t
        +revertAddImage() int
        +setNoFatFsOrphans(bool) void
        +setAddUnallocSpace(bool) void
        +createBlockMap(bool) void
        +hashFiles(bool) void
    }

    class TskDb {
        +addImageInfo(...) int
        +addImageName(...) int
        +addVsInfo(...) int
        +addVolumeInfo(...) int
        +addFsInfo(...) int
        +addFsFile(...) int
        +addPoolInfoAndVS(...) int
        +addPoolVolumeInfo(...) int
        +isDbOpen() bool
        +createSavepoint(char*) int
        +revertSavepoint(char*) int
        +releaseSavepoint(char*) int
    }

    class TskDbSqlite {
        -sqlite3* m_db
        +open(bool) int
        +close() int
        +initialize() int
        +createIndexes() int
    }

    class TskCaseDb {
        -TskDb* m_db
        -TSK_HDB_INFO* m_NSRLDb
        -TSK_HDB_INFO* m_knownBadDb
        +newDb(TSK_TCHAR*)$ TskCaseDb*
        +openDb(TSK_TCHAR*)$ TskCaseDb*
        +startAddImage(...) uint8_t
        +stopAddImage() void
        +commitAddImage() int64_t
    }

    TskAuto <|-- TskAutoDb
    TskDb <|-- TskDbSqlite
    TskCaseDb o-- TskDb
    TskAutoDb o-- TskDb
```

Sources: [tsk/auto/tsk_case_db.h:1-175](), [tsk/auto/tsk_db.h:159-240](), [tsk/auto/tsk_db_sqlite.h:1-100](), [tsk/auto/case_db.cpp:1-175]()

### How TskAutoDb Populates the Database

`TskAutoDb` overrides each filter callback to insert the corresponding metadata row into the database before returning `TSK_FILTER_CONT`. Each object ID is tracked in member variables (`m_curImgId`, `m_curVsId`, `m_curVolId`, `m_curFsId`, etc.) and used as parent object IDs for subsequent insertions.

**Filter-to-database-call mapping:**

| `TskAutoDb` Method | `TskDb` Method Called | Table Populated |
|---|---|---|
| `filterVs()` | `m_db->addVsInfo()` | `tsk_vs_info` |
| `filterVol()` | `m_db->addVolumeInfo()` | `tsk_vs_parts` |
| `filterPool()` | `m_db->addPoolInfoAndVS()` | `tsk_pool_info`, `tsk_vs_info` |
| `filterPoolVol()` | `m_db->addPoolVolumeInfo()` | `tsk_vs_parts` |
| `filterFs()` | `m_db->addFsInfo()` | `tsk_fs_info` |
| `processFile()` → `insertFileData()` | `m_db->addFsFile()` | `tsk_files` |

If any database call fails, `TskAutoDb` calls `registerError()` and returns `TSK_FILTER_STOP`, halting the traversal.

The `filterFs()` override also immediately opens the root directory (`/`) and calls `processFile()` on it, since the root directory is not visited by `tsk_fs_dir_walk`. It also sets file walk flags to include both allocated and unallocated files, and optionally adds `TSK_FS_DIR_WALK_FLAG_NOORPHAN` for FAT file systems when `m_noFatFsOrphans` is set.

Sources: [tsk/auto/auto_db.cpp:311-545](), [tsk/auto/tsk_case_db.h:33-175]()

### TskCaseDb

`TskCaseDb` is the entry point for C++ callers that want to create or open a SQLite case database and add images to it. It wraps a `TskDb` (specifically `TskDbSqlite`) and delegates the image traversal to `TskAutoDb`.

Key methods:

| Method | Description |
|---|---|
| `TskCaseDb::newDb(path)` | Creates a new SQLite database at `path`, initializing all schema tables |
| `TskCaseDb::openDb(path)` | Opens an existing SQLite database |
| `startAddImage(paths, ...)` | Creates a `TskAutoDb`, opens the image, begins a savepoint, and starts the traversal |
| `stopAddImage()` | Signals `TskAutoDb` to stop mid-traversal |
| `commitAddImage()` | Releases the savepoint, making the ingest permanent; returns the image object ID |
| `revertAddImage()` | Rolls back the savepoint, undoing the ingest |

The savepoint mechanism (`TSK_ADD_IMAGE_SAVEPOINT` defined as `"ADDIMAGE"`) allows the entire ingest of one image to be treated as an atomic operation.

Sources: [tsk/auto/case_db.cpp:1-175](), [tsk/auto/tsk_case_db.h:27-28](), [tsk/auto/tsk_db.h:200-230]()

### TskDb and TskDbSqlite

`TskDb` is the abstract C++ base class that defines the database interface used by `TskAutoDb`. `TskDbSqlite` is its SQLite implementation, backed by the bundled or system-provided `sqlite3` library.

`TskDbSqlite::initialize()` creates the full database schema including tables for images, volume systems, volumes, file systems, files, layout ranges, artifacts, and timeline events. It also calls `createIndexes()` to set up performance indexes on frequently queried columns.

The schema version is tracked in `tsk_db_info` and `tsk_db_info_extended`. At the time of writing, the C++ layer writes schema version `8.4` (constants `TSK_SCHEMA_VER` and `TSK_SCHEMA_MINOR_VER` in `tsk_db.h`). The Java layer (`SleuthkitCase`) independently manages schema upgrades beyond this initial version.

Sources: [tsk/auto/tsk_db.h:30-240](), [tsk/auto/tsk_db_sqlite.h:36-120](), [tsk/auto/db_sqlite.cpp:197-498]()

## CLI Tool Subclasses

Several CLI applications in The Sleuth Kit are built using the Automation Framework by directly extending `TskAuto`:

### TskRecover

`TskRecover` (`tools/autotools/tsk_recover.cpp`) recovers files from disk images by writing them to the local file system. It overrides:
- `processFile()` — skips dot dirs, system files, empty files; calls `writeFile()` to copy content
- `filterVol()` — sets a volume name prefix for organizing output directories
- `filterFs()` — stores the `TSK_FS_INFO` pointer
- `handleError()` — prints the error to `stderr`, returns `0` to continue

Sources: [tools/autotools/tsk_recover.cpp:54-91]()

### TskCompareDir

`TskCompareDir` (`tools/autotools/tsk_comparedir.cpp`) compares files in a disk image with files in a local directory. It overrides:
- `processFile()` — inserts each found image path into `m_filesInImg` (a `std::set`)
- `filterVol()` — controls which volumes to visit
- `handleError()` — prints errors to `stderr`

After walking the image, `compareDirs()` walks the local directory with `processLclDir()` and checks each local file against `m_filesInImg`.

Sources: [tools/autotools/tsk_comparedir.cpp:15-68](), [tools/autotools/tsk_comparedir.h:15-30]()

### TskGetTimes

`TskGetTimes` (`tools/autotools/tsk_gettimes.cpp`) extracts file MAC timestamps and optionally MD5 hashes from disk images, outputting in body file format. It overrides:
- `processFile()` — formats and prints timestamp and hash data for each file
- `filterVol()`, `filterPool()`, `filterPoolVol()`, `filterFs()` — track volume/pool state for output labeling
- `handleError()` — prints errors to `stderr`

Sources: [tools/autotools/tsk_gettimes.cpp:41-145]()

**Summary of CLI subclass overrides:**

```mermaid
classDiagram
    class TskAuto {
        +processFile()* TSK_RETVAL_ENUM
        +filterVol() TSK_FILTER_ENUM
        +filterFs() TSK_FILTER_ENUM
        +handleError() uint8_t
    }
    class TskRecover {
        +processFile() TSK_RETVAL_ENUM
        +filterVol() TSK_FILTER_ENUM
        +filterFs() TSK_FILTER_ENUM
        +handleError() uint8_t
        -writeFile() uint8_t
    }
    class TskCompareDir {
        +processFile() TSK_RETVAL_ENUM
        +filterVol() TSK_FILTER_ENUM
        +handleError() uint8_t
        +compareDirs() uint8_t
        -processLclDir() uint8_t
    }
    class TskGetTimes {
        +processFile() TSK_RETVAL_ENUM
        +filterVol() TSK_FILTER_ENUM
        +filterPool() TSK_FILTER_ENUM
        +filterPoolVol() TSK_FILTER_ENUM
        +filterFs() TSK_FILTER_ENUM
        +handleError() uint8_t
    }
    TskAuto <|-- TskRecover
    TskAuto <|-- TskCompareDir
    TskAuto <|-- TskGetTimes
```

Sources: [tools/autotools/tsk_recover.cpp:54-91](), [tools/autotools/tsk_comparedir.h:15-30](), [tools/autotools/tsk_gettimes.cpp:41-75]()

## Advanced Features

### Pool Processing

The Automation Framework supports processing of storage pools such as APFS and LVM:

- The `hasPool()` method checks if a volume contains a pool
- The `findFilesInPool()` method processes a pool at a specified offset
- The `filterPool()` and `filterPoolVol()` methods allow selective processing of pools and their volumes
- Currently supported pool types include APFS and LVM (with libvslvm)

Sources: [tsk/auto/auto.cpp:406-423](), [tsk/auto/auto.cpp:447-588]()

### External File Systems

The framework supports using externally opened file systems through the `setExternalFileSystemList()` method. This allows:

- Reusing already opened file systems to avoid redundant operations
- Processing specific file systems without navigating the entire volume hierarchy
- Improving performance for operations that repeatedly access the same file systems

Sources: [tsk/auto/tsk_auto.h:107](), [tsk/auto/auto.cpp:192-198](), [tsk/auto/auto.cpp:609-619]()

### Image Writing

The framework includes support for writing a copy of the image as it's being processed:

- The `enableImageWriter()` method enables image writing to a specified path
- The `disableImageWriter()` method turns off image writing
- This feature is primarily implemented for Windows systems

Sources: [tsk/auto/tsk_auto.h:185-191](), [tsk/auto/auto.cpp:929-975]()

## Typical Usage Patterns

### Direct TskAuto Subclass (CLI tool pattern)

To implement a custom file processor:

1. Subclass `TskAuto` and implement `processFile()`.
2. Optionally override `filterVs()`, `filterVol()`, `filterFs()`, `filterPool()`, `filterPoolVol()` to skip unwanted structures.
3. Optionally override `handleError()` to react to errors.
4. Call `openImage()` or `openImageHandle()`, then one of the `findFilesInXXX()` methods.

The pattern used in all CLI tools follows:

```
MyTool tool;
tool.openImage(numImg, imagePaths, TSK_IMG_TYPE_DETECT, 0);
tool.findFilesInImg();
```

Inside `processFile()`, use helpers like `isDotDir()`, `isDir()`, `isFile()`, `isNtfsSystemFiles()`, and `isFATSystemFiles()` to skip non-target entries.

Sources: [tsk/auto/auto.cpp:858-917](), [tools/autotools/tsk_recover.cpp:54-91]()

### Database Ingest via TskCaseDb (tsk_loaddb pattern)

To ingest an image into a SQLite case database:

1. Call `TskCaseDb::newDb(path)` to create a new database, or `TskCaseDb::openDb(path)` to open an existing one.
2. Call `startAddImage()` with image paths and options.
3. Call `commitAddImage()` to finalize, or `revertAddImage()` to undo.

Configuration options on `TskAutoDb` (set before `startAddImage`):

| Method | Default | Effect |
|---|---|---|
| `createBlockMap(bool)` | `false` | Populate `tsk_file_layout` for all file blocks |
| `hashFiles(bool)` | `false` | Compute MD5 hashes and look up against NSRL/known-bad |
| `setNoFatFsOrphans(bool)` | `false` | Skip orphan file processing on FAT file systems |
| `setAddUnallocSpace(bool)` | `false` | Add virtual files for unallocated disk regions |
| `setAddFileSystems(bool)` | `true` | Whether to descend into file systems |

The `tsk_loaddb` tool (`tools/autotools/tsk_loaddb.cpp`) is the primary user of `TskCaseDb` at the C++ level. The Java layer invokes `TskAutoDb` through JNI — see page [2.2]() for details on the JNI bridge.

Sources: [tsk/auto/case_db.cpp:1-175](), [tsk/auto/tsk_case_db.h:56-128](), [tools/autotools/tsk_loaddb.cpp:1-50]()

## Summary

The Automation Framework provides a powerful foundation for building forensic applications with The Sleuth Kit. By abstracting away the details of disk image analysis, it allows developers to focus on the specific tasks they want to perform. The framework's extensible design, with its filter methods and customizable error handling, makes it suitable for a wide range of applications.

Sources: [tsk/auto/tsk_auto.h:17-53](), [tsk/auto/auto.cpp:11-15]()

---

# Page: Tools and Utilities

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

# Page: Logical Imager

# Logical Imager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

The Logical Imager is a targeted file acquisition tool in The Sleuth Kit (TSK) that allows investigators to extract specific files from live Windows systems based on predefined rules. Unlike full disk imaging, logical imaging collects only files of interest, reducing acquisition time and storage requirements while still preserving forensic metadata.

This page documents the architecture, components, and workflow of the Logical Imager tool. For information about general image handling in TSK, see [Image Handling](#4.2).

## Overview

The Logical Imager operates by scanning locally attached drives for files matching specified criteria defined in a configuration file. When matches are found, it can:

1. Extract the files to a structured output directory
2. Optionally create a VHD (Virtual Hard Disk) containing matched files
3. Generate detailed reports of findings
4. Extract user account information from registry hives

The tool is specifically designed for Windows environments and has built-in handling for BitLocker encrypted drives and Logical Disk Manager (LDM) volumes.

Sources: [tools/logicalimager/tsk_logical_imager.cpp:1-658]()

## Architecture

The Logical Imager follows a modular design with several specialized components working together.

**Component relationships and key code entities:**

```mermaid
graph TD
    main["main()\ntsk_logical_imager.cpp"] --> Config["LogicalImagerConfiguration\n(wraps JSON config)"]
    main --> DriveUtil["DriveUtil\n(static WMI helpers)"]
    main --> TskHelperSingleton["TskHelper::getInstance()\n(singleton)"]
    main --> FindFiles["TskFindFiles\nextends TskAuto"]
    main --> FileExtractor["FileExtractor"]
    main --> RegAnalyzer["RegistryAnalyzer"]
    main --> ReportUtil["ReportUtil\n(static helpers)"]

    Config --> RuleSet["LogicalImagerRuleSet"]
    Config --> MatchedRuleInfo["MatchedRuleInfo\n(per-rule metadata)"]
    Config --> matchCB["matchCallback()\n(function pointer)"]

    FindFiles --> processFile["processFile()\noverride"]
    FindFiles --> filterFs["filterFs()\noverride"]
    processFile --> configMatches["LogicalImagerConfiguration\n::matches()"]
    configMatches --> matchCB

    matchCB --> FileExtractor
    matchCB --> ReportUtil

    RegAnalyzer --> RegistryLoader["RegistryLoader\n(SAM hive)"]
    RegistryLoader --> RegParser["RegParser"]
```

Sources: [tools/logicalimager/tsk_logical_imager.cpp:1-658](), [tools/logicalimager/TskHelper.h:1-111](), [tools/logicalimager/TskFindFiles.h:24-38](), [tools/logicalimager/DriveUtil.h:1-35](), [tools/logicalimager/ReportUtil.h:1-44]()

### Key Components

| Class / File | Role |
|---|---|
| `tsk_logical_imager.cpp` | `main()` — orchestrates all phases |
| `LogicalImagerConfiguration` | Parses JSON config; holds `LogicalImagerRuleSet` objects and the `matchCallback` pointer |
| `LogicalImagerRuleSet` | One rule set; drives `matches()` logic |
| `MatchedRuleInfo` | Per-match metadata passed to `matchCallback` (rule set name, rule name, `shouldSave`, `shouldAlert`) |
| `DriveUtil` | Static WMI-based helpers: BitLocker, LDM, physical drive enumeration |
| `TskHelper` | Singleton; manages open `TSK_FS_INFO` list, path-to-inode cache, image opening |
| `TskFindFiles` | Extends `TskAuto`; overrides `processFile()` and `filterFs()` |
| `FileExtractor` | Reads file data via `tsk_fs_file_read` and writes to directory tree or VHD |
| `RegistryAnalyzer` | Loads SAM hive via `RegistryLoader`, parses V/F records with `RegParser` |
| `ReportUtil` | Static helpers for writing `SearchResults.txt`, `console.txt`, and console alerts |

Sources: [tools/logicalimager/tsk_logical_imager.cpp:34-50](), [tools/logicalimager/TskFindFiles.h:24-38](), [tools/logicalimager/RegistryAnalyzer.h:24-42](), [tools/logicalimager/FileExtractor.h:19-41](), [tools/logicalimager/DriveUtil.h:21-34](), [tools/logicalimager/ReportUtil.h:22-43]()

## Workflow

The operational workflow of the Logical Imager follows these steps:

```mermaid
flowchart TD
    Start["Start"] --> LoadConfig["Load Configuration"]
    LoadConfig --> CheckElevation["Check Admin Privileges"]
    CheckElevation --> EnumerateDrives["Enumerate Drives"]
    EnumerateDrives --> CreateOutputDir["Create Output Directory"]
    
    CreateOutputDir --> DriveLoop["Process Next Drive"]
    
    DriveLoop --> CheckBitLocker["Check for BitLocker"]
    CheckBitLocker -->|"Locked"| SkipDrive["Skip Drive"]
    SkipDrive --> DriveLoopCheck
    
    CheckBitLocker -->|"Unlocked"| OpenDrive["Open Drive Image"]
    
    OpenDrive --> CheckSelfImage["Check if contains
    tsk_logical_imager.exe"]
    CheckSelfImage -->|"Yes"| SkipDrive
    CheckSelfImage -->|"No"| SearchByPath["Search Files by Full Path"]
    
    SearchByPath --> ExtractUsers["Extract User Information"]
    ExtractUsers --> SearchByAttrs["Search Files by Attributes"]
    
    SearchByAttrs --> CreateVHD["Create/Update VHD
    (if enabled)"]
    
    CreateVHD --> DriveLoopCheck["More drives?"]
    DriveLoopCheck -->|"Yes"| DriveLoop
    DriveLoopCheck -->|"No"| FinalizeVHDs["Finalize VHDs
    (if enabled)"]
    
    FinalizeVHDs --> CloseReport["Close Reports"]
    CloseReport --> End["End"]
```

Sources: [tools/logicalimager/tsk_logical_imager.cpp:409-658]()

## Drive Management

The Logical Imager analyzes drives differently depending on system configuration:

1. If BitLocker or LDM drives are detected:
   - Process drives by drive letter (e.g., "C:")
2. Otherwise:
   - Process physical drives (e.g., "PhysicalDrive0")

The tool automatically skips:
- BitLocker-locked drives
- Drives with `tsk_logical_imager.exe` at the root (to avoid processing itself)

Sources: [tools/logicalimager/tsk_logical_imager.cpp:179-224](), [tools/logicalimager/DriveUtil.cpp:186-258]()

### BitLocker and LDM Detection

```mermaid
flowchart TD
    Start["getDrivesToProcess()"] --> CheckElevation["Check if Process is Elevated"]
    CheckElevation -->|"Not Elevated"| Error["Error: Insufficient Privileges"]
    CheckElevation -->|"Elevated"| CheckBitLockerLDM["Check for BitLocker or LDM"]
    
    CheckBitLockerLDM -->|"BitLocker/LDM Found"| EnumerateLetters["Enumerate Drive Letters"]
    CheckBitLockerLDM -->|"No BitLocker/LDM"| EnumeratePhysical["Enumerate Physical Drives"]
    
    EnumerateLetters --> Return["Return Drives to Process"]
    EnumeratePhysical --> Return
```

The Logical Imager detects BitLocker encrypted and LDM volumes using Windows Management Instrumentation (WMI) queries, adapting its approach based on what it finds.

Sources: [tools/logicalimager/tsk_logical_imager.cpp:179-224](), [tools/logicalimager/DriveUtil.cpp:96-174](), [tools/logicalimager/DriveUtil.cpp:395-462]()

## File Searching

File searching occurs in two distinct phases:

1. **Full Path Search**: Looks for specific files at known full paths
2. **Attribute-Based Search**: Recursively scans for files matching rule criteria (extensions, sizes, etc.)

### Full Path Search

```mermaid
flowchart TD
    Start["searchFilesByFullPath()"] --> GetRules["Get Full File Path Rules"]
    GetRules --> ProcessFS["Process File Systems"]
    ProcessFS --> ForEachRule["For Each Rule Set"]
    ForEachRule --> ForEachPath["For Each Path in Set"]
    ForEachPath --> FindFile["Find File by Path"]
    FindFile -->|"Found"| MatchCallback["matchCallback()"]
    FindFile -->|"Not Found"| NextPath["Next Path"]
    MatchCallback --> NextPath
    NextPath -->|"More Paths"| ForEachPath
    NextPath -->|"Done"| NextRule["Next Rule Set"]
    NextRule -->|"More Rules"| ForEachRule
    NextRule -->|"Done"| End["End"]
```

Sources: [tools/logicalimager/tsk_logical_imager.cpp:320-352](), [tools/logicalimager/TskHelper.cpp:193-625]()

### Attribute-Based Search

`TskFindFiles` extends `TskAuto` (see page 4.4) and implements the `processFile()` / `filterFs()` callback pattern to recursively walk every file system found in the image. Each file is tested against the loaded `LogicalImagerConfiguration` via `LogicalImagerConfiguration::matches()`.

**`TskFindFiles` traversal flow:**

```mermaid
flowchart TD
    searchByAttr["searchFilesByAttribute()\ntsk_logical_imager.cpp:360"] --> openHandle["TskFindFiles::openImageHandle()"]
    openHandle --> findFilesInImg["TskFindFiles::findFilesInImg()\n(from TskAuto)"]
    findFilesInImg --> filterFs["TskFindFiles::filterFs()\nsets walk flags, skips FAT orphans"]
    filterFs --> processFile["TskFindFiles::processFile()\nfor each TSK_FS_FILE"]
    processFile --> updateProgress["update NTFS % progress\nvia m_fileCounter"]
    updateProgress --> configMatches["LogicalImagerConfiguration::matches()\nchecks all rule sets"]
    configMatches -->|"match found"| matchCB["matchCallback()\ntsk_logical_imager.cpp:270"]
    configMatches -->|"no match"| nextFile["next file"]
    matchCB --> extract["FileExtractor::extractFile()\nif shouldSave"]
    matchCB --> report["ReportUtil::reportResult()"]
    extract --> nextFile
    report --> nextFile
```

Sources: [tools/logicalimager/tsk_logical_imager.cpp:360-374](), [tools/logicalimager/TskFindFiles.cpp:96-130](), [tools/logicalimager/TskFindFiles.h:24-38](), [tools/logicalimager/TskFindFiles.cpp:63-95]()

## File Extraction

When a file matches the configured rules, the Logical Imager can extract it in two ways:

1. **VHD Creation**: Files are preserved in their original location in a VHD image
2. **Direct Extraction**: Files are copied to a structured output directory

```mermaid
flowchart TD
    Start["extractFile()"] --> CheckMeta["Check File Metadata"]
    CheckMeta -->|"No Metadata"| ReturnError["Return TSK_ERR"]
    
    CheckMeta -->|"Has Metadata"| CheckVHDMode["Check Extraction Mode"]
    
    CheckVHDMode -->|"VHD Mode"| ReadFile["Read File Content"]
    CheckVHDMode -->|"Direct Extract"| PrepareDir["Prepare Directory Structure"]
    
    PrepareDir --> CreateFile["Create Output File"]
    CreateFile --> ReadFile
    
    ReadFile --> WriteLoop["Read/Write Loop"]
    WriteLoop -->|"More Data"| WriteLoop
    WriteLoop -->|"Done"| CloseFile["Close File (if direct extract)"]
    
    CloseFile --> ReturnResult["Return Result"]
```

For direct extraction, files are organized into subdirectories to maintain a manageable structure:

- Root directory named based on host and timestamp
- Drive-specific subdirectory (e.g., "C")
- Numbered subdirectories (d-1, d-2, etc.) containing up to 1000 files each
- Files named with sequential numbers (f-1, f-2, etc.) with original extensions

Sources: [tools/logicalimager/FileExtractor.cpp:42-150]()

## Registry Analysis

`RegistryAnalyzer` is called once per drive via `reportUsers()` in `main()`. It opens the SAM hive using `RegistryLoader::getSAMHive()`, then parses user records using `RegParser`.

**`RegistryAnalyzer::analyzeSAMUsers()` flow:**

```mermaid
flowchart TD
    reportUsers["reportUsers()\ntsk_logical_imager.cpp:381"] --> ctor["RegistryAnalyzer::RegistryAnalyzer()\nopens <drive>_users.txt"]
    ctor --> analyzeSAMUsers["RegistryAnalyzer::analyzeSAMUsers()"]
    analyzeSAMUsers --> getSAMHive["RegistryLoader::getSAMHive()\nlocates SAM hive in filesystem"]
    getSAMHive -->|"not found"| writeNotFound["writes 'SAM HIVE not found'"]
    getSAMHive -->|"found"| getRegParser["RegFileInfo::getRegParser()"]
    getRegParser --> getNamesSubkeys["RegParser::getSubKeys()\nSAM\\Domains\\Account\\Users\\Names\n(collect acctCreationDateMap)"]
    getNamesSubkeys --> getUsersSubkeys["RegParser::getSubKeys()\nSAM\\Domains\\Account\\Users"]
    getUsersSubkeys --> forEachRID["for each RID subkey (0000xxxx)"]
    forEachRID --> getVRecord["RegParser::getValue() 'V'\nparseSAMVRecord() -> userName, acctType"]
    getVRecord --> getFRecord["RegParser::getValue() 'F'\nparseSAMFRecord() -> loginDates, loginCount, acbFlags"]
    getFRecord --> writeRow["fprintf: tab-separated row to _users.txt"]
    writeRow --> forEachRID
```

The output file uses tab-separated columns. Fields extracted per account:

| Field | Source |
|---|---|
| `UserName`, `FullName` | SAM V record (`parseSAMVRecord`) |
| `AccountType`, `AdminPriv` | SAM V record `acctType` byte (`samUserTypeToAccountType`, `samUserTypeToAdminPriv`) |
| `DateCreated` | Key modification time from `Names` subkey |
| `LastLoginDate`, `LastFailedLoginDate`, `LastPasswordResetDate` | SAM F record (`parseSAMFRecord`) |
| `LoginCount` | SAM F record |
| `isDisabled` | `acbFlags & 0x0001` from F record |

Sources: [tools/logicalimager/RegistryAnalyzer.cpp:193-374](), [tools/logicalimager/RegistryAnalyzer.h:24-42](), [tools/logicalimager/tsk_logical_imager.cpp:381-393]()

## Reporting

The Logical Imager generates comprehensive reports of its findings:

1. **Search Results Report**: Tab-delimited file with details of all matched files
2. **User Accounts Report**: Information about local user accounts
3. **Console Output**: Real-time progress and alerts
4. **Console Log**: Copy of all console output

The search results report contains the following fields:
- VHD file/directory
- File system offset
- File metadata address
- Extraction status
- Rule set name and rule name
- File description
- Filename and path
- Extracted file path
- Creation time, modification time, access time, and change time

Sources: [tools/logicalimager/ReportUtil.cpp:63-70](), [tools/logicalimager/ReportUtil.cpp:135-190]()

## Configuration

The Logical Imager is configured through a JSON file (default: `logical-imager-config.json`). At startup, `main()` constructs a `LogicalImagerConfiguration` object, passing the file path and a `matchCallback` function pointer:

```
config = new LogicalImagerConfiguration(configFilename, (LogicalImagerRuleSet::matchCallback)matchCallback);
```

`LogicalImagerConfiguration` parses the JSON and exposes the following to `main()`:

| Method | Type | Purpose |
|---|---|---|
| `getPromptBeforeExit()` | `bool` | Whether to wait for a keypress on exit |
| `getCreateVHD()` | `bool` | Whether to create VHD output |
| `getFinalizeImagerWriter()` | `bool` | Whether to copy remaining sectors after scanning |
| `getFullFilePaths()` | `vector<pair<MatchedRuleInfo*, list<string>>>` | Rules with explicit full-path lists (used by `searchFilesByFullPath`) |
| `matches(fs_file, path)` | `TSK_RETVAL_ENUM` | Called per-file by `TskFindFiles::processFile()`; invokes `matchCallback` on a match |

Each rule is represented by a `MatchedRuleInfo` object that carries the rule set name, rule name, description, and the `shouldSave` / `shouldAlert` flags consulted by `matchCallback()`.

Sources: [tools/logicalimager/tsk_logical_imager.cpp:474-488](), [tools/logicalimager/tsk_logical_imager.cpp:270-278](), [tools/logicalimager/TskFindFiles.cpp:104-130]()

## Command Line Usage

The Logical Imager accepts several command-line options:

```
usage: tsk_logical_imager [-c configPath]
  -c configPath: The configuration file. Default is logical-imager-config.json
  -v: verbose output to stderr
  -V: Print version
```

Sources: [tools/logicalimager/tsk_logical_imager.cpp:398-407]()

## Output Directory Structure

When the Logical Imager runs, it creates a structured output directory:

```
Logical_Imager_<hostname>_<timestamp>/
├── config.json                  # Copy of configuration file
├── console.txt                  # Console output log
├── SearchResults.txt            # Tab-delimited results
├── C_users.txt                  # User information for C: drive
└── root/
    ├── C/                       # Files from C: drive
    │   ├── d-1/                 # Directory for first 1000 files
    │   │   ├── f-1.txt          # Extracted file 1
    │   │   ├── f-2.pdf          # Extracted file 2
    │   │   └── ...
    │   ├── d-2/                 # Directory for next 1000 files
    │   └── ...
    └── D/                       # Files from D: drive
        └── ...
```

Sources: [tools/logicalimager/tsk_logical_imager.cpp:520-535](), [tools/logicalimager/FileExtractor.cpp:42-150]()

## Integration with TSK Core

The Logical Imager builds directly on several core TSK C/C++ components:

| TSK Component | Usage in Logical Imager |
|---|---|
| `TSK_IMG_INFO` / `tsk_img_open` | `TskHelper::addFSFromImage()` opens raw physical drives or image files |
| `TSK_VS_INFO` / `tsk_vs_open` | `TskHelper::enumerateFileAndVolumeSystems()` enumerates partitions |
| `TSK_FS_INFO` / `tsk_fs_open_img` | `TskHelper::openFs()` opens each partition as a file system; results stored in `m_FSInfoList` |
| `TskAuto` | `TskFindFiles` extends `TskAuto` and overrides `processFile()` and `filterFs()` to perform the rule-based attribute walk (see page 4.4) |
| `tsk_fs_file_read` | `FileExtractor::extractFile()` reads file content for extraction |
| `tsk_img_writer_create` / `tsk_img_writer_finish` | VHD output layer; wraps a raw `TSK_IMG_INFO` to copy read sectors into a VHD file |

`TskHelper` is a singleton that caches the open `TSK_FS_INFO` list and a path-to-inode lookup cache (`Path2InumCache`) to speed up full-path searches.

Sources: [tools/logicalimager/tsk_logical_imager.cpp:551-626](), [tools/logicalimager/TskHelper.cpp:753-797](), [tools/logicalimager/TskHelper.h:62-110](), [tools/logicalimager/FileExtractor.cpp:57-150]()

## Limitations and Special Handling

The Logical Imager has several built-in limitations and special handling cases:

1. **FAT Filesystem**: Cannot write output to FAT filesystems (>4GB limitation)
2. **BitLocker Drives**: Automatically detects and skips BitLocker-locked drives
3. **Admin Privileges**: Requires elevated privileges to access physical drives
4. **Self-Protection**: Avoids processing drives with `tsk_logical_imager.exe` at root

Sources: [tools/logicalimager/tsk_logical_imager.cpp:484-494](), [tools/logicalimager/tsk_logical_imager.cpp:548-564]()

---

# Page: Command-Line Forensic Tools

# Command-Line Forensic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API-CHANGES.txt](API-CHANGES.txt)
- [tools/autotools/tsk_comparedir.cpp](tools/autotools/tsk_comparedir.cpp)
- [tools/autotools/tsk_comparedir.h](tools/autotools/tsk_comparedir.h)
- [tools/autotools/tsk_gettimes.cpp](tools/autotools/tsk_gettimes.cpp)
- [tools/autotools/tsk_loaddb.cpp](tools/autotools/tsk_loaddb.cpp)
- [tools/autotools/tsk_recover.cpp](tools/autotools/tsk_recover.cpp)
- [tools/hashtools/hfind.cpp](tools/hashtools/hfind.cpp)
- [tsk/auto/auto.cpp](tsk/auto/auto.cpp)
- [tsk/auto/tsk_auto.h](tsk/auto/tsk_auto.h)
- [tsk/base/tsk_error.c](tsk/base/tsk_error.c)
- [tsk/hashdb/hashkeeper.c](tsk/hashdb/hashkeeper.c)
- [tsk/hashdb/sqlite_hdb.cpp](tsk/hashdb/sqlite_hdb.cpp)
- [tsk/hashdb/tsk_hashdb.h](tsk/hashdb/tsk_hashdb.h)
- [tsk/hashdb/tsk_hashdb_i.h](tsk/hashdb/tsk_hashdb_i.h)
- [tsk/img/unsupported_types.h](tsk/img/unsupported_types.h)

</details>



## Purpose and Scope

This page covers the core command-line tools shipped with the Sleuth Kit that operate on disk images and hash databases. These tools serve as both practical forensic utilities and as reference implementations demonstrating how to use the C/C++ `libtsk` library.

The tools covered here are:
- **`tsk_loaddb`** — ingest a disk image into an SQLite case database
- **`tsk_recover`** — extract files from a disk image to the local filesystem
- **`tsk_comparedir`** — diff the contents of a disk image against a local directory
- **`tsk_gettimes`** — emit body file output (MAC times) from a disk image
- **`hfind`** — create, index, and query hash databases

For the logical imager tool (Windows-only, rule-based extraction), see page [5.1](#5.1). For `fiwalk`, see [5.3](#5.3). For the `mactime` Perl tool that consumes body files, see [5.4](#5.4). For the underlying automation framework that most of these tools build on, see [4.4](#4.4). For the hash database subsystem used by `hfind`, see [4.3](#4.3).

---

## Shared Architecture

Four of the five tools (`tsk_loaddb`, `tsk_recover`, `tsk_comparedir`, `tsk_gettimes`) follow the same pattern: they subclass `TskAuto`, override the appropriate callbacks, open an image, and call one of the `findFilesIn*` methods.

`hfind` is different — it operates entirely through the `TSK_HDB_INFO` hash database API and does not use `TskAuto`.

**Tool inheritance diagram**

```mermaid
classDiagram
    class TskAuto {
        +openImage()
        +findFilesInImg()
        +findFilesInFs()
        +findFilesInVs()
        +setFileFilterFlags()
        +processFile()* abstract
        +filterVol()
        +filterFs()
        +handleError()
    }
    class TskAutoDb {
        +startAddImage()
        +commitAddImage()
        +createBlockMap()
        +hashFiles()
    }
    class TskRecover {
        +processFile()
        +filterVol()
        +filterFs()
        +writeFile()
    }
    class TskCompareDir {
        +processFile()
        +filterVol()
        +compareDirs()
        +processLclDir()
    }
    class TskGetTimes {
        +filterFs()
        +filterVol()
        +filterPool()
        +filterPoolVol()
    }
    TskAuto <|-- TskAutoDb
    TskAuto <|-- TskRecover
    TskAuto <|-- TskCompareDir
    TskAuto <|-- TskGetTimes
```

Sources: [tsk/auto/tsk_auto.h:68-322](), [tools/autotools/tsk_recover.cpp:54-71](), [tools/autotools/tsk_comparedir.h:15-31](), [tools/autotools/tsk_gettimes.cpp:41-57]()

**Common execution flow for image-walking tools**

```mermaid
flowchart TD
    A["main()"] --> B["openImage()"]
    B --> C["setFileFilterFlags()"]
    C --> D["findFilesInImg() / findFilesInFs() / findFilesInVs()"]
    D --> E["filterVs() callback"]
    E --> F["filterVol() callback"]
    F --> G["filterPool() / filterPoolVol()"]
    G --> H["filterFs() callback"]
    H --> I["processFile() callback\n(per file)"]
    I --> J["handleError() on error"]
```

Sources: [tsk/auto/auto.cpp:255-270](), [tsk/auto/auto.cpp:856-884]()

---

## tsk_loaddb

**Source:** [tools/autotools/tsk_loaddb.cpp]()

`tsk_loaddb` walks a disk image and stores all discovered file system metadata into a SQLite database. It uses `TskCaseDb` and `TskAutoDb` rather than a custom `TskAuto` subclass.

### Options

| Flag | Argument | Description |
|------|----------|-------------|
| `-i` | `imgtype` | Image format (`-i list` for all types) |
| `-b` | `dev_sector_size` | Sector size in bytes |
| `-d` | `database` | Output database path (default: `<image>.db`) |
| `-a` | — | Add to an existing database (requires `-d`) |
| `-k` | — | Skip creating the block data table |
| `-h` | — | Calculate MD5 hashes for files |
| `-z` | `ZONE` | Timezone (e.g. `EST5EDT`) |
| `-v` | — | Verbose stderr output |
| `-V` | — | Print version and exit |

### How It Works

```mermaid
flowchart LR
    A["TskCaseDb::newDb()\nor TskCaseDb::openDb()"] --> B["tskCase->initAddImage()"]
    B --> C["TskAutoDb instance"]
    C --> D["autoDb->createBlockMap()"]
    C --> E["autoDb->hashFiles()"]
    C --> F["autoDb->setAddUnallocSpace()"]
    F --> G["autoDb->startAddImage()"]
    G --> H["autoDb->commitAddImage()"]
```

Sources: [tools/autotools/tsk_loaddb.cpp:157-193]()

Key call sequence from `main()`:
1. `TskCaseDb::newDb(database)` or `TskCaseDb::openDb(database)` — creates or opens the SQLite case database
2. `tskCase->initAddImage()` — returns a `TskAutoDb *`
3. Configuration calls: `createBlockMap(blkMapFlag)`, `hashFiles(calcHash)`, `setAddUnallocSpace(true)`
4. `autoDb->startAddImage(argc - OPTIND, &argv[OPTIND], imgtype, ssize)` — starts the image walk and populates the database
5. `autoDb->commitAddImage()` — finalizes the transaction

The resulting `.db` file is an SQLite database compatible with Autopsy and the Java API (see [2.1](#2.1) for the schema).

---

## tsk_recover

**Source:** [tools/autotools/tsk_recover.cpp]()

`tsk_recover` extracts files from a disk image to a local output directory, reconstructing the directory tree. It subclasses `TskAuto` as `TskRecover`.

### Options

| Flag | Argument | Description |
|------|----------|-------------|
| `-i` | `imgtype` | Image format |
| `-b` | `dev_sector_size` | Sector size in bytes |
| `-f` | `fstype` | File system type (`-f list` for all) |
| `-o` | `sector_offset` | Sector offset for a specific volume |
| `-a` | — | Recover allocated files only |
| `-e` | — | Recover all files (allocated + unallocated) |
| `-P` | `pooltype` | Pool container type |
| `-B` | `pool_volume_block` | Starting block for pool volume |
| `-d` | `dir_inum` | Directory inode to start from |
| `-k` | `password` | Decryption password |
| `-v` / `-V` | — | Verbose / version |

Default behavior (no `-a` or `-e`): recovers **unallocated** files only (`TSK_FS_DIR_WALK_FLAG_UNALLOC`).

### TskRecover Class

```mermaid
classDiagram
    class TskRecover {
        -TSK_TCHAR* m_base_dir
        -char m_vsName[FILENAME_MAX]
        -bool m_writeVolumeDir
        -int m_fileCount
        -TSK_FS_INFO* m_fs_info
        +processFile(fs_file, path) TSK_RETVAL_ENUM
        +filterVol(vs_part) TSK_FILTER_ENUM
        +filterFs(fs_info) TSK_FILTER_ENUM
        +openFs(soffset, fstype, pooltype, pvol_block, password)
        +findFiles(dirInum)
        +handleError()
        -writeFile(fs_file, path)
    }
```

Sources: [tools/autotools/tsk_recover.cpp:54-71]()

### processFile Logic

`processFile` skips: dot directories, directories, NTFS system files (`$`-prefixed, inum < 20), FAT system files, and files with zero size or no metadata. For everything else it calls `writeFile()`.

[tools/autotools/tsk_recover.cpp:336-350]()

`writeFile()` builds the full output path, creates any necessary parent directories, then calls `tsk_fs_file_walk()` with `file_walk_cb` to stream the file's contents to disk. Control characters in path components are replaced with `^`.

[tools/autotools/tsk_recover.cpp:128-333]()

When a volume system is detected, `filterVol` sets `m_writeVolumeDir = true`, and `filterFs` prepends a `vol_<offset>/` prefix to all recovered paths so files from different volumes do not collide.

---

## tsk_comparedir

**Source:** [tools/autotools/tsk_comparedir.cpp](), [tools/autotools/tsk_comparedir.h]()

`tsk_comparedir` performs a bidirectional comparison between the files in a disk image and a local directory. It reports files that exist in one but not the other.

### Options

| Flag | Argument | Description |
|------|----------|-------------|
| `-f` | `fstype` | File system type |
| `-i` | `imgtype` | Image format |
| `-b` | `dev_sector_size` | Sector size |
| `-o` | `sector_offset` | Sector offset of file system (required — volume systems are rejected) |
| `-P` | `pooltype` | Pool container type |
| `-B` | `pool_volume_block` | Pool volume starting block |
| `-n` | `start_inum` | Starting inode in image |
| `-v` / `-V` | — | Verbose / version |

### Algorithm

```mermaid
flowchart TD
    A["findFilesInFs()"] --> B["processFile() builds set:\nm_filesInImg"]
    B --> C["processLclDir() walks local dir recursively"]
    C --> D{"File in m_filesInImg?"}
    D -- "Yes" --> E["Remove from m_filesInImg"]
    D -- "No" --> F["Print: file not found in image"]
    E --> G["After walk: print remaining\nm_filesInImg entries\n(in image, not in dir)"]
```

Sources: [tools/autotools/tsk_comparedir.cpp:244-338]()

The `TskCompareDir::processFile` method builds full path strings (`/path/to/file`) from the `a_path` and `fs_file->name->name` arguments and inserts them into `m_filesInImg` (a `std::set<char*, ltstr>`). On Windows, `/` separators are converted to `\`.

`processLclDir` recursively walks the local directory (using `FindFirstFile`/`FindNextFile` on Windows, `opendir`/`readdir` on POSIX) and for each file checks whether its path is in `m_filesInImg`. If found, removes it; if not, prints a message.

A volume system causes `filterVol` to return `TSK_FILTER_STOP` with an error — the user must always specify `-o` to select a specific file system.

---

## tsk_gettimes

**Source:** [tools/autotools/tsk_gettimes.cpp]()

`tsk_gettimes` walks a disk image and emits a body file — a tab-delimited format recording MAC (modified/accessed/changed) times for every file. The output is compatible with the `mactime` tool (see [5.4](#5.4)).

### Options

| Flag | Argument | Description |
|------|----------|-------------|
| `-i` | `imgtype` | Image format |
| `-b` | `dev_sector_size` | Sector size |
| `-m` | — | Compute MD5 hash per file (slow) |
| `-z` | `zone` | Timezone (sets `TZ` environment variable) |
| `-s` | `seconds` | Time skew in seconds |
| `-k` | `password` | Decryption password |
| `-v` / `-V` | — | Verbose / version |

### TskGetTimes Class

`TskGetTimes` overrides `filterFs` to do all actual work. Rather than using `processFile`, it calls `tsk_fs_fls()` directly from `filterFs` and then returns `TSK_FILTER_SKIP` to suppress further traversal through `TskAuto`'s own walk.

```mermaid
sequenceDiagram
    participant main
    participant TskGetTimes
    participant tsk_fs_fls
    main->>TskGetTimes: openImage()
    main->>TskGetTimes: findFilesInImg()
    TskGetTimes->>TskGetTimes: filterVol() sets m_curVolAddr
    TskGetTimes->>TskGetTimes: filterPoolVol() sets m_curPoolVol
    TskGetTimes->>TskGetTimes: filterFs(fs_info)
    TskGetTimes->>tsk_fs_fls: tsk_fs_fls(fs_info, fls_flags, root_inum, walk_flags, volName, sec_skew)
    tsk_fs_fls-->>TskGetTimes: body file lines to stdout
    TskGetTimes-->>TskGetTimes: return TSK_FILTER_SKIP
```

Sources: [tools/autotools/tsk_gettimes.cpp:90-118]()

The `fls_flags` include `TSK_FS_FLS_MAC | TSK_FS_FLS_DIR | TSK_FS_FLS_FILE | TSK_FS_FLS_FULL`. If `-m` is passed, `TSK_FS_FLS_HASH` is added. Walk flags include both `TSK_FS_DIR_WALK_FLAG_ALLOC` and `TSK_FS_DIR_WALK_FLAG_UNALLOC`.

The `volName` prefix is built from the volume address and pool volume index (e.g., `vol2/poolVol0/`) so paths are unique across a multi-volume image.

---

## hfind

**Source:** [tools/hashtools/hfind.cpp]()

`hfind` is a command-line interface to the TSK hash database subsystem (`TSK_HDB_INFO`). It supports creating, indexing, and querying databases in NSRL, md5sum, EnCase, HashKeeper, and SQLite formats.

For the underlying hash database API and data structures, see [4.3](#4.3).

### Options

| Flag | Argument | Description |
|------|----------|-------------|
| `-c` | — | Create a new SQLite database (path must end in `.kdb`) |
| `-i` | `db_type` | Create an index for a text-format database |
| `-a` | — | Add hashes to an updateable database |
| `-e` | — | Extended mode: print extra fields beyond file name |
| `-q` | — | Quick mode: print `1` if found, `0` if not |
| `-f` | `lookup_file` | File of hashes to look up (one per line) |
| `-V` | — | Print version |

Supported index types (for `-i`): `nsrl-md5`, `nsrl-sha1`, `md5sum`, `encase`, `hk`

### Operating Modes

```mermaid
flowchart TD
    A["hfind invoked"] --> B{"-c flag?"}
    B -- "Yes" --> C["tsk_hdb_create(db_file)\nnew .kdb SQLite database"]
    B -- "No" --> D["tsk_hdb_open(db_file, TSK_HDB_OPEN_NONE)"]
    D --> E{"-i flag?"}
    E -- "Yes" --> F["tsk_hdb_make_index(hdb_info, idx_type)"]
    E -- "No" --> G{"hashes on CLI\nor -f file?"}
    G -- "CLI args" --> H["tsk_hdb_lookup_str()\nor tsk_hdb_add_entry()"]
    G -- "file / stdin" --> I["read line-by-line\ntsk_hdb_lookup_str()\nor tsk_hdb_add_entry()"]
    H --> J["lookup_act() prints hash TAB name"]
    I --> J
```

Sources: [tools/hashtools/hfind.cpp:143-378]()

### Lookup Output Formats

| Mode | Output |
|------|--------|
| Default | `<hash>\t<filename>` or `<hash>\tHash Not Found` |
| `-q` (quick) | `1` if found, `0` if not |
| `-e` (extended) | Additional metadata from the database entry |

The `lookup_act` callback [tools/hashtools/hfind.cpp:51-56]() prints `hash\tname` for each matching entry. Multiple file names associated with the same hash each trigger a separate callback invocation.

### Adding Hashes (`-a`)

The `-a` flag calls `tsk_hdb_add_entry(hdb_info, NULL, htmp, NULL, NULL, NULL)` for each hash provided. Only SQLite databases (`TSK_HDB_DBTYPE_SQLITE_ID`) accept updates; text-format databases (NSRL, md5sum, etc.) return false from `tsk_hdb_accepts_updates()`.

[tools/hashtools/hfind.cpp:175-178](), [tools/hashtools/hfind.cpp:251-261]()

---

## Common Flags Across Tools

The following flags appear consistently across the image-walking tools:

| Flag | Tools | Purpose |
|------|-------|---------|
| `-i imgtype` | all image tools | Override image format detection; use `-i list` to enumerate supported formats |
| `-b dev_sector_size` | all image tools | Override sector size (default: autodetect) |
| `-f fstype` | `tsk_recover`, `tsk_comparedir` | Override file system type detection; use `-f list` to enumerate |
| `-o sector_offset` | `tsk_recover`, `tsk_comparedir` | Byte-offset = sector × sector_size, passed to `tsk_fs_open_img_decrypt` |
| `-P pooltype` | `tsk_recover`, `tsk_comparedir` | Pool container type (APFS, LVM) |
| `-B pool_volume_block` | `tsk_recover`, `tsk_comparedir` | Block address of specific pool volume |
| `-v` | all | Increment `tsk_verbose` global |
| `-V` | all | Call `tsk_version_print(stdout)` and exit |

---

## Error Handling Pattern

All `TskAuto`-based tools override `handleError()` with the same one-liner:

```
fprintf(stderr, "%s", tsk_error_get());
return 0;
```

Returning `0` means processing continues after an error. Errors accumulate in the `TskAuto::m_errors` vector (type `std::vector<error_record>`). `tsk_loaddb` additionally iterates `autoDb->getErrorList()` after `startAddImage()` to print each error.

Sources: [tools/autotools/tsk_recover.cpp:87-91](), [tools/autotools/tsk_comparedir.cpp:64-68](), [tools/autotools/tsk_gettimes.cpp:77-81](), [tools/autotools/tsk_loaddb.cpp:176-180](), [tsk/auto/tsk_auto.h:204-219]()

---

# Page: fiwalk Disk Analysis Tool

# fiwalk Disk Analysis Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/fiwalk/src/arff.cpp](tools/fiwalk/src/arff.cpp)
- [tools/fiwalk/src/content.cpp](tools/fiwalk/src/content.cpp)
- [tools/fiwalk/src/content.h](tools/fiwalk/src/content.h)
- [tools/fiwalk/src/dfxml.cpp](tools/fiwalk/src/dfxml.cpp)
- [tools/fiwalk/src/dfxml.h](tools/fiwalk/src/dfxml.h)
- [tools/fiwalk/src/fiwalk.cpp](tools/fiwalk/src/fiwalk.cpp)
- [tools/fiwalk/src/fiwalk.h](tools/fiwalk/src/fiwalk.h)
- [tools/fiwalk/src/fiwalk_main.cpp](tools/fiwalk/src/fiwalk_main.cpp)
- [tools/fiwalk/src/fiwalk_tsk.cpp](tools/fiwalk/src/fiwalk_tsk.cpp)
- [tools/fiwalk/src/hash_t.h](tools/fiwalk/src/hash_t.h)
- [tools/fiwalk/src/plugin.cpp](tools/fiwalk/src/plugin.cpp)
- [tools/fiwalk/src/plugin.h](tools/fiwalk/src/plugin.h)

</details>



## Purpose and Scope

This page covers the `fiwalk` tool, located under `tools/fiwalk/`, which performs a recursive walk of all file systems found in a disk image and emits per-file metadata and cryptographic hashes. Output formats are DFXML (Digital Forensics XML), ARFF (Weka-compatible), and SleuthKit body file.

For details on the underlying libtsk file system and image layer that fiwalk calls into, see the [File System Support](#4.1) and [Image Format Handling](#4.2) pages. For general CLI tools also built on libtsk, see [Command-Line Forensic Tools](#5.2).

---

## Overview

fiwalk was developed at the Naval Postgraduate School. Its stated algorithm is:

1. Find all partitions on the disk image.
2. For each partition, walk the file system.
3. For each file, extract and emit the requested metadata.
4. Optionally compute and emit cryptographic hashes and/or save file content.
5. Optionally pass file content to external plugin commands.

---

## Source Layout

| File | Role |
|---|---|
| `tools/fiwalk/src/fiwalk_main.cpp` | `main()`, option parsing |
| `tools/fiwalk/src/fiwalk.h` | `fiwalk` struct definition (all state) |
| `tools/fiwalk/src/fiwalk.cpp` | `fiwalk::run()` — output initialization and top-level orchestration |
| `tools/fiwalk/src/fiwalk_tsk.cpp` | TSK integration: `process_image_file`, `proc_vs`, `proc_fs`, `process_tsk_file`, `file_act` |
| `tools/fiwalk/src/content.h` | `content` class and `seg` struct declarations |
| `tools/fiwalk/src/content.cpp` | `content` class implementation (hash accumulation, save/temp files) |
| `tools/fiwalk/src/hash_t.h` | Hash type templates: `md5_t`, `sha1_t`, `sha256_t`, `sha512_t`, and their generators |
| `tools/fiwalk/src/dfxml.h` / `dfxml.cpp` | `xml` class — DFXML serialization |
| `tools/fiwalk/src/arff.h` / `arff.cpp` | `arff` class — ARFF serialization for Weka |
| `tools/fiwalk/src/plugin.h` / `plugin.cpp` | Plugin loading, glob matching, DGI execution |

Sources: [tools/fiwalk/src/fiwalk.h:1-243](), [tools/fiwalk/src/fiwalk_main.cpp:1-311](), [tools/fiwalk/src/fiwalk_tsk.cpp:1-557]()

---

## Execution Flow

**Top-level call chain diagram:**

```mermaid
flowchart TD
    main["main()\nfiwalk_main.cpp"] --> parse["parse options\ninto fiwalk struct"]
    parse --> run["fiwalk::run()\nfiwalk.cpp"]
    run --> init["initialize xml/arff/text\noutput objects"]
    init --> process_image_file["fiwalk::process_image_file()\nfiwalk_tsk.cpp"]
    process_image_file --> tsk_img_open["tsk_img_open_utf8()"]
    tsk_img_open --> proc_vs["fiwalk::proc_vs()"]
    proc_vs --> tsk_vs_open["tsk_vs_open()"]
    tsk_vs_open -->|"partition walk"| vs_act["vs_act() callback"]
    vs_act --> proc_fs["fiwalk::proc_fs()"]
    proc_fs --> tsk_fs_open_img["tsk_fs_open_img()"]
    tsk_fs_open_img --> tsk_fs_dir_walk["tsk_fs_dir_walk()"]
    tsk_fs_dir_walk -->|"per-file callback"| dir_act["dir_act() callback"]
    dir_act --> process_tsk_file["fiwalk::process_tsk_file()"]
    process_tsk_file --> tsk_fs_file_walk["tsk_fs_file_walk()"]
    tsk_fs_file_walk -->|"per-block callback"| file_act["file_act() / content::file_act()"]
    file_act --> add_bytes["content::add_bytes()\nhash + save"]
    process_tsk_file --> write_record["content::write_record()\nemit byte_runs + hashes"]
```

Sources: [tools/fiwalk/src/fiwalk_tsk.cpp:69-307](), [tools/fiwalk/src/fiwalk.cpp:328-523](), [tools/fiwalk/src/content.cpp:248-312]()

---

## The `fiwalk` Struct

The `fiwalk` struct (declared in [tools/fiwalk/src/fiwalk.h:111-221]()) is the single state container passed through all processing. There is one instance per run. It holds:

**Option flags:**

| Field | Default | Meaning |
|---|---|---|
| `opt_md5` | `true` | Compute MD5 per file |
| `opt_sha1` | `true` | Compute SHA1 per file |
| `opt_sha256` | `false` | Compute SHA256 per file |
| `opt_sha512` | `false` | Compute SHA512 per file |
| `opt_no_data` | `false` | Skip reading file data (`-g`) |
| `opt_body_file` | `false` | Emit SleuthKit body file format (`-m`) |
| `opt_allocated_only` | `false` | Skip unallocated files (`-O`) |
| `opt_ignore_ntfs_system_files` | `false` | Skip `$`-prefixed NTFS files (`-I`) |
| `opt_magic` | `false` | Run libmagic on each file (`-f`) |
| `opt_sector_hash` | `false` | Hash per-sector blocks (`-S`) |
| `opt_maxgig` | `0` | Skip files larger than N GB (`-G`) |
| `opt_save` | `false` | Save extracted file content to directory |
| `opt_get_fragments` | `true` | Record byte run fragments |

**Output object pointers:**

| Field | Type | Output |
|---|---|---|
| `x` | `xml *` | DFXML output |
| `a` | `arff *` | ARFF output |
| `t` | `FILE *` | Text / body file output |

**Auxiliary state:**

| Field | Meaning |
|---|---|
| `current_partition_num` | Incremented per file system found |
| `current_partition_start` | Byte offset of current partition in image |
| `file_count` / `file_count_max` | File counter, optional early-exit limit (`-C`) |
| `namelist` | Name filter list (`-n` options) |
| `sectorhash_size` | Granularity for sector hashing |

Sources: [tools/fiwalk/src/fiwalk.h:111-221]()

---

## Image and Partition Traversal

`fiwalk::run()` calls `process_image_file()` once (and retries with 512-byte sector size if the first pass finds nothing) [tools/fiwalk/src/fiwalk.cpp:463-467]().

`process_image_file()` [tools/fiwalk/src/fiwalk_tsk.cpp:529-556]() opens the image via `tsk_img_open_utf8()`. It then either:
- Processes a Scalpel audit file via `process_scalpel_audit_file()`, or
- Calls `proc_vs()` to detect and walk the volume system.

`proc_vs()` [tools/fiwalk/src/fiwalk_tsk.cpp:444-482]() calls `tsk_vs_open()`. If no volume system is found, it falls back to probing for a raw file system at offset 0, then `63*512`, then every sector offset up to 63. When a volume system is found, `tsk_vs_part_walk()` calls `vs_act()` for each allocated partition.

`proc_fs()` [tools/fiwalk/src/fiwalk_tsk.cpp:340-410]() opens the file system with `tsk_fs_open_img()`, emits partition-level metadata (`partition_offset`, `block_size`, `ftype`, `block_count`), then calls `tsk_fs_dir_walk()` starting at `fs_info->root_inum` with `TSK_FS_DIR_WALK_FLAG_RECURSE`. The `dir_act()` static callback calls `process_tsk_file()` for each entry.

Sources: [tools/fiwalk/src/fiwalk_tsk.cpp:340-482](), [tools/fiwalk/src/fiwalk_tsk.cpp:529-556]()

---

## Per-File Processing: `process_tsk_file`

`fiwalk::process_tsk_file()` [tools/fiwalk/src/fiwalk_tsk.cpp:81-307]() is the core per-file routine. Steps:

1. **Name filtering** — if a `-n` pattern list is set, skip files not matching.
2. **Open XML/ARFF record** — `x->push("fileobject")` or `a->new_row()`.
3. **File walk** — if content is needed (hashing, saving, magic, fragment extraction), call `tsk_fs_file_walk()` with `file_act` callback.
4. **Body file output** — if `-m` was set, emit the body-file line and return early.
5. **Metadata emission** — emit `filename`, `partition`, `id`, `name_type`, `filesize`, allocation flags, inode, mode, uid, gid, timestamps, link targets.
6. **Special FS handling** — FAT gets `prec` attributes on timestamps; ext2/3/4 emits `dtime`; HFS emits `bkup_time`.
7. **`content::write_record()`** — emits `byte_runs` XML and hash digests.
8. **Plugin execution** — if a plugin glob matched the filename, call `plugin_process()` on the temp file.
9. **Close XML/ARFF record**.

**Metadata emitted per file:**

| Field | Source |
|---|---|
| `filename` | `fs_file->name->name` |
| `partition` | `current_partition_num` |
| `id` | `next_id++` |
| `name_type` | `tsk_fs_name_type_str[...]` |
| `filesize` | `fs_file->meta->size` |
| `alloc_inode` / `alloc_name` | allocation flags |
| `inode` | `fs_file->meta->addr` |
| `mode` | `fs_file->meta->mode` |
| `uid` / `gid` | `fs_file->meta->uid/gid` |
| `mtime` / `ctime` / `atime` / `crtime` | `fs_file->meta->*time` |
| `hashdigest` (MD5/SHA1/SHA256/SHA512) | Computed via `content` |
| `byte_runs` | `content::segs` segment list |

Sources: [tools/fiwalk/src/fiwalk_tsk.cpp:81-307]()

---

## The `content` Class

The `content` class [tools/fiwalk/src/content.h:25-95]() accumulates everything about a single file's data during the `tsk_fs_file_walk` pass. One instance is created per file inside `process_tsk_file`.

**Key fields:**

| Field | Type | Role |
|---|---|---|
| `segs` | `seglist` (vector of `seg`) | Physical disk runs for this file |
| `h_md5` | `md5_generator` | Streaming MD5 accumulator |
| `h_sha1` | `sha1_generator` | Streaming SHA1 accumulator |
| `h_sha256` | `sha256_generator` | Streaming SHA256 accumulator |
| `h_sha512` | `sha512_generator` | Streaming SHA512 accumulator |
| `h_sectorhash` | `md5_generator *` | Per-sector MD5 (sector hashing mode) |
| `fd_save` | `int` | Open file descriptor for file save (`-s`) |
| `fd_temp` | `int` | Temp file for plugin/magic analysis |
| `total_bytes` | `uint64_t` | Total bytes seen |
| `invalid` | `bool` | Set if sparse region exceeds `MAX_SPARSE_SIZE` |

**`content::file_act()`** [tools/fiwalk/src/content.cpp:405-508]() is the TSK block callback:
- Calls `add_bytes()` for non-sparse blocks (or synthesizes zeros for small sparse blocks).
- Tracks physical runs in `segs`, merging contiguous runs where possible.
- In sector-hash mode, accumulates MD5s per `sectorhash_size` bytes and stores them as segment MD5s.

**`content::write_record()`** [tools/fiwalk/src/content.cpp:248-312]() emits:
- `byte_run` XML elements for each segment (with `file_offset`, `fs_offset`, `img_offset`, `len`, and optional per-sector MD5).
- Final hash digests via `fiwalk::file_info(h_md5.finalize())` etc.
- ARFF fragment fields (`fragments`, `frag1startsector`, `frag2startsector`).

**`content` class diagram:**

```mermaid
classDiagram
    class content {
        +TSK_IMG_INFO* img_info
        +bool invalid
        +bool do_plugin
        +int fd_save
        +int fd_temp
        +string tempfile_path
        +string save_path
        +md5_generator h_md5
        +sha1_generator h_sha1
        +sha256_generator h_sha256
        +sha512_generator h_sha512
        +md5_generator* h_sectorhash
        +seglist segs
        +uint64_t total_bytes
        +set_filename(filename)
        +name_filtered() bool
        +need_file_walk() bool
        +add_bytes(buf, file_offset, size)
        +add_seg(img_offset, fs_offset, file_offset, len, flags, md5)
        +write_record()
        +file_act(fs_file, a_off, addr, buf, size, flags) TSK_WALK_RET_ENUM
        +filemagic() string
    }

    class seg {
        +uint64_t fs_offset
        +uint64_t img_offset
        +uint64_t file_offset
        +uint64_t len
        +string md5
        +TSK_FS_BLOCK_FLAG_ENUM flags
        +next_file_offset() uint64_t
    }

    class fiwalk {
        +bool opt_md5
        +bool opt_sha1
        +bool opt_sha256
        +bool opt_sha512
        +bool opt_no_data
        +xml* x
        +arff* a
        +FILE* t
        +run() int
        +process_tsk_file(fs_file, path) uint8_t
        +proc_fs(img_info, start) int
        +proc_vs(img_info) int
    }

    content "1" --> "0..*" seg : "segs vector"
    content --> fiwalk : "holds ref to fiwalk& o"
```

Sources: [tools/fiwalk/src/content.h:1-97](), [tools/fiwalk/src/content.cpp:248-508]()

---

## Hash Infrastructure

Hash types and generators are defined in [tools/fiwalk/src/hash_t.h](). The design uses a two-layer template:

- **Hasher backends** (`md5_hasher`, `sha1_hasher`, `sha256_hasher`, `sha512_hasher`) — thin wrappers over `TSK_MD5_CTX`/`TSK_SHA_CTX` or OpenSSL `EVP_MD_CTX`.
- **`hash_generator__<T>`** — wraps a hasher with streaming `init()`/`update()`/`finalize()` lifecycle and a `hashed_bytes` counter.
- **`hash__<T>`** — the immutable digest value; provides `hexdigest()`, comparison operators, and hex-to-binary conversion.

| Type alias | Size | Backend |
|---|---|---|
| `md5_t` / `md5_generator` | 16 bytes | `TSK_MD5_CTX` |
| `sha1_t` / `sha1_generator` | 20 bytes | `TSK_SHA_CTX` |
| `sha256_t` / `sha256_generator` | 32 bytes | OpenSSL EVP / `SHA256_CTX` |
| `sha512_t` / `sha512_generator` | 64 bytes | OpenSSL EVP / `SHA512_CTX` |

When `HAVE_LIBCRYPTO` is defined, SHA256 and SHA512 use the `libcrypto_hasher` template with `EVP_sha256` / `EVP_sha512`. Otherwise, bundled SHA2 code is used [tools/fiwalk/src/hash_t.h:132-177]().

Sources: [tools/fiwalk/src/hash_t.h:1-366]()

---

## Output Formats

fiwalk supports three output modes simultaneously (though only one XML target at a time):

### DFXML (`xml` class)

Activated by `-x` (stdout, no DTD) or `-X <file>` (file with DTD). `-X0` derives the output filename from the input image filename.

The `xml` class [tools/fiwalk/src/dfxml.h:76-169]() maintains a `tag_stack` for proper nesting, an `out` stream reference, and a `tags` set used to generate the DTD. Key methods:

- `push(tag)` / `pop()` — open/close XML elements with indentation.
- `xmlout(tag, value, attribute, escape)` — emit a leaf element.
- `xmlprintf(tag, attribute, fmt, ...)` — printf-style leaf emission.
- `add_DFXML_creator()` — emits `<creator>`, `<build_environment>`, `<execution_environment>`.

The DFXML structure emitted by fiwalk:

```
<dfxml version="1.1.0+">
  <metadata>...</metadata>
  <creator>...</creator>
  <source>
    <image_filename>...</image_filename>
  </source>
  <volume offset="...">
    <partition_offset>...</partition_offset>
    <block_size>...</block_size>
    <ftype>...</ftype>
    <fileobject>
      <filename>...</filename>
      <filesize>...</filesize>
      <inode>...</inode>
      <mtime>...</mtime>
      <byte_runs facet="data">
        <byte_run file_offset="..." img_offset="..." len="..."/>
      </byte_runs>
      <hashdigest type="md5">...</hashdigest>
      <hashdigest type="sha1">...</hashdigest>
    </fileobject>
    ...
  </volume>
</dfxml>
```

Sources: [tools/fiwalk/src/dfxml.h:76-169](), [tools/fiwalk/src/dfxml.cpp:1-484](), [tools/fiwalk/src/fiwalk.cpp:428-442]()

### ARFF (`arff` class)

Activated by `-A <file>`. The `arff` class [tools/fiwalk/src/arff.cpp](tools/fiwalk/src/arff.cpp) accumulates all rows in memory and writes the complete ARFF file on `arff::write()` at program exit.

Pre-registered attributes for each file row:

```
@ATTRIBUTE id         NUMERIC
@ATTRIBUTE partition  NUMERIC
@ATTRIBUTE filesize   NUMERIC
@ATTRIBUTE mtime      DATE
@ATTRIBUTE ctime      DATE
@ATTRIBUTE atime      DATE
@ATTRIBUTE fragments  NUMERIC
@ATTRIBUTE frag1startsector NUMERIC
@ATTRIBUTE frag2startsector NUMERIC
@ATTRIBUTE filename   STRING
@ATTRIBUTE md5        STRING   (if -M)
@ATTRIBUTE sha1       STRING   (if -1)
```

`arff::write()` [tools/fiwalk/src/arff.cpp:336-394]() scans all values before writing; if a `STRING` attribute always contains numeric values it is promoted to `NUMERIC`, and date-shaped values are promoted to `DATE` (in Weka format `YYYY-MM-DD HH:MM:SS`).

Sources: [tools/fiwalk/src/arff.cpp:1-394](), [tools/fiwalk/src/fiwalk.cpp:409-425]()

### Body File (`-m`)

When `opt_body_file` is set, `t` is set to `stdout` and `opt_md5` is forced on. Each file emits a pipe-delimited line in the format used by SleuthKit's `fls` and `mactime`:

```
md5|filename|inode|ls_mode|uid|gid|filesize|atime|mtime|ctime|crtime
```

This output is compatible with `mactime` for timeline generation (see [mactime Timeline Generation](#5.4)).

Sources: [tools/fiwalk/src/fiwalk_tsk.cpp:151-163](), [tools/fiwalk/src/fiwalk_main.cpp:200-207]()

---

## Plugin System

The plugin system allows external commands to be run against extracted file content. It is configured via a text file (`-c config.txt`).

**Config file format:**

```
<glob>  dgi  /path/to/command
```

- `<glob>` — shell-style glob matched case-insensitively against the evidence filename.
- `dgi` — Digital Forensics Gateway Interface: the command is invoked with the temp file path and must emit `name: value` pairs on stdout.

**Plugin execution flow:**

```mermaid
sequenceDiagram
    participant FW as "fiwalk::run()"
    participant CR as "fiwalk::config_read()"
    participant PL as "plugin_list (vector<plugins*>)"
    participant CT as "content::set_filename()"
    participant PM as "plugin_match()"
    participant PP as "fiwalk::plugin_process()"

    FW->>CR: "config_read(config_file)"
    CR->>PL: "push_back(new plugins(pattern, method, path))"
    note over CR,PL: "builds myglob regex per pattern"
    FW->>CT: "set_filename(fs_file->name->name)"
    CT->>PM: "plugin_match(evidence_filename)"
    PM->>PL: "iterate, myglob::match(fname)"
    PM-->>CT: "returns true, sets current_plugin"
    CT->>CT: "open_tempfile()"
    note over CT: "content::file_act() writes to fd_temp"
    FW->>PP: "plugin_process(tempfile_path)"
    PP->>PP: "popen(command + fname)"
    PP->>FW: "file_info(name, value) per output line"
```

Sources: [tools/fiwalk/src/plugin.cpp:1-274](), [tools/fiwalk/src/content.cpp:88-94](), [tools/fiwalk/src/fiwalk_tsk.cpp:288-306]()

The `myglob` class [tools/fiwalk/src/plugin.cpp:89-123]() converts glob patterns to POSIX extended regular expressions (`?`→`.`, `*`→`.*`, `.`→`[.]`) and uses `std::regex` for matching.

---

## Command-Line Reference

| Option | Meaning |
|---|---|
| `-M` | Enable MD5 (on by default) |
| `-1` | Enable SHA1 (on by default) |
| `-H md5,sha1,sha256,sha512` | Comma-separated hash algorithm selection |
| `-z` | Disable all hashing |
| `-g` | Skip reading file data (metadata only) |
| `-O` | Allocated files only (skip unallocated) |
| `-I` | Ignore NTFS/FAT `$`-prefixed system files |
| `-G nn` | Skip files larger than `nn` gigabytes |
| `-S nnnn` | Sector hashing every `nnnn` bytes |
| `-f` | Enable file type identification via libmagic |
| `-n pattern` | Filter to filenames matching pattern (repeatable) |
| `-C nn` | Stop after processing `nn` files |
| `-c config.txt` | Load plugin configuration |
| `-a audit.txt` | Process a Scalpel audit file instead of the image |
| `-x` | DFXML to stdout (no DTD) |
| `-X <file>` | DFXML to file (with DTD); `-X0` = auto-name from image |
| `-A <file>` | ARFF output to file |
| `-T <file>` | Text walk output to file |
| `-m` | Body file output to stdout |
| `-Y` | Omit variable DFXML sections (`<creator>`, `<usage>`) |
| `-Z` | Zap (overwrite) existing output file |
| `-b` | Suppress byte runs when data is not read |
| `-v` | Enable SleuthKit verbose mode |
| `-d` | Debug mode |
| `-V` | Print version information |

Sources: [tools/fiwalk/src/fiwalk_main.cpp:95-151](), [tools/fiwalk/src/fiwalk_main.cpp:175-288]()

---

## Data Flow Diagram

```mermaid
flowchart LR
    IMG["Disk Image\n(raw/EWF/AFF/VMDK)"] --> TSK_IMG["tsk_img_open_utf8()"]
    TSK_IMG --> TSK_VS["tsk_vs_open()"]
    TSK_VS -->|"TSK_VS_PART_INFO"| TSK_FS["tsk_fs_open_img()"]
    TSK_FS -->|"tsk_fs_dir_walk()"| DENT["dir_act()\nTSK_FS_FILE*"]
    DENT --> PTSK["fiwalk::process_tsk_file()"]
    PTSK --> FW["tsk_fs_file_walk()\nfile_act callback"]
    FW --> CT["content::add_bytes()\n+ add_seg()"]
    CT --> HD["hash_generator__\nh_md5 / h_sha1 / h_sha256 / h_sha512"]
    CT --> SAVE["fd_save\n(optional file save)"]
    CT --> TEMP["fd_temp\n(plugin / libmagic)"]
    CT --> SEGS["seglist segs\nbyte_run records"]
    HD --> WR["content::write_record()"]
    SEGS --> WR
    WR --> XML["xml (DFXML)"]
    WR --> ARFF["arff (ARFF/Weka)"]
    WR --> TXT["FILE* t (body file / text)"]
    PTSK --> META["fiwalk::file_info()\nper-field metadata"]
    META --> XML
    META --> ARFF
    META --> TXT
    TEMP --> PLUG["fiwalk::plugin_process()\nDGI interface"]
    PLUG --> XML
    PLUG --> ARFF
```

Sources: [tools/fiwalk/src/fiwalk_tsk.cpp:1-557](), [tools/fiwalk/src/content.cpp:248-508](), [tools/fiwalk/src/fiwalk.cpp:140-210]()

---

## Scalpel Audit File Mode

When `-a audit.txt` is passed, `process_scalpel_audit_file()` [tools/fiwalk/src/fiwalk_tsk.cpp:484-527]() reads a Scalpel-format carve report and replays each carved file region as if it were a normal file:

1. Parse `filename`, `start` offset, `length` from each line.
2. Read the raw bytes with `tsk_img_read()`.
3. Construct a `content` object, call `add_seg()` and `add_bytes()` directly.
4. Call `content::write_record()` to emit hashes and byte runs.

This enables fiwalk to process carved output without a file system.

Sources: [tools/fiwalk/src/fiwalk_tsk.cpp:484-527]()

---

## Resource Accounting

After the walk completes, `fiwalk::run()` [tools/fiwalk/src/fiwalk.cpp:469-521]() emits:
- Elapsed wall-clock time (via `gettimeofday`).
- `getrusage()` fields (`utime`, `stime`, `maxrss`, `minflt`, `majflt`, `nswap`, `inblock`, `oublock`) under a `<rusage>` element when `opt_variable` is true.

Sources: [tools/fiwalk/src/fiwalk.cpp:469-521]()

---

# Page: mactime Timeline Generation

# mactime Timeline Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.txt](NEWS.txt)
- [man/mactime.1](man/mactime.1)
- [tools/timeline/mactime.base](tools/timeline/mactime.base)

</details>



## Purpose and Scope

This page documents `mactime`, a Perl-based command-line tool in the Sleuth Kit that consumes body files and produces a chronologically sorted, human-readable ASCII timeline of file system activity. It covers the body file input format, command-line options, date range and timezone handling, the internal data structures used for sorting, and the supported output formats (plain text, CSV, ISO 8601).

`mactime` is a post-processing tool: it does not open disk images directly. It consumes output produced by tools like `fls -m`, `ils -m`, or `mac-robber`. For information about the tools that produce body files, see [Command-Line Forensic Tools](#5.2) and [fiwalk Disk Analysis Tool](#5.3). For the Java-side timeline system, see [Timeline Management](#3.3).

---

## Overview

`mactime` is implemented as a single Perl script. The build system generates the final script by substituting a version variable into the template:

- **Template source**: [tools/timeline/mactime.base]()
- **Man page**: [man/mactime.1]()

The tool reads one or more body files (pipe-delimited records), collects four Unix timestamps per file entry (mtime, atime, ctime, crtime), sorts all timestamp-keyed events, and emits them one per line with the date, file size, MACB flags, permissions, UID/GID, inode, and file name.

---

## Body File Format

The input format is the "time machine" format, defined by a pipe (`|`) delimiter with percent-encoded special characters in file names.

**Field layout** (parsed by `tm_split` at [tools/timeline/mactime.base:941-949]()):

| Field Position | Variable | Description |
|---|---|---|
| 0 | `$tmp1` | MD5 hash (ignored by mactime) |
| 1 | `$file` | File path/name |
| 2 | `$st_ino` | Inode number |
| 3 | `$st_ls` | Mode string (e.g., `-rwxr-xr-x`) |
| 4 | `$st_uid` | UID |
| 5 | `$st_gid` | GID |
| 6 | `$st_size` | File size in bytes |
| 7 | `$st_atime` | Last access time (Unix epoch) |
| 8 | `$st_mtime` | Last modification time (Unix epoch) |
| 9 | `$st_ctime` | Metadata change time (Unix epoch) |
| 10 | `$st_crtime` | Creation/born time (Unix epoch) |

Lines beginning with `#` or containing only whitespace are skipped. Percent-encoded bytes in file names are decoded by `tm_split` using a substitution regex.

**Example body file record:**
```
0|/etc/passwd|123456|-rw-r--r--|0|0|2048|1700000000|1700000001|1700000002|1699000000|
```

Sources: [tools/timeline/mactime.base:359-484](), [man/mactime.1:1-75]()

---

## Command-Line Interface

```
mactime [-b body_file] [-p password_file] [-g group_file]
        [-i day|hour idx_file] [-d] [-h] [-V] [-y] [-m]
        [-z TIME_ZONE] [DATE_RANGE]
```

| Flag | Variable | Effect |
|---|---|---|
| `-b body_file` | `$BODY` | Read body file from path instead of STDIN |
| `-d` | `$COMMA` | Output in comma-delimited (CSV) format |
| `-h` | `$header` | Print session header to STDOUT |
| `-V` | — | Print version and exit |
| `-y` | `$iso8601` | Output dates in ISO 8601 (`yyyy-mm-ddThh:mm:ssZ`) |
| `-m` | `$month_num` | Print month as a number instead of a name |
| `-z TIME_ZONE` | `$ENV{TZ}` | Set timezone for date display |
| `-z list` | — | List available timezone names |
| `-p password_file` | `$PASSWD` | Resolve UIDs to usernames |
| `-g group_file` | `$GROUP` | Resolve GIDs to group names |
| `-i day\|hour file` | `$INDEX`, `$INDEX_TYPE` | Write daily or hourly event count index to file |
| `DATE_RANGE` | `$TIME` | Filter events to a date or date range |

Sources: [tools/timeline/mactime.base:60-77](), [man/mactime.1:23-62]()

---

## Date Range Filtering

Date range parsing is handled by `parse_isodate` ([tools/timeline/mactime.base:329-346]()).

**Supported formats:**

| Format | Example |
|---|---|
| Start date only | `2023-06-15` |
| Start and end date | `2023-06-15..2023-07-01` |
| Date with time | `2023-06-15T08:00:00` |
| Date+time range | `2023-06-15T08:00:00..2023-07-01T17:00:00` |

The parsed values are stored as Unix epoch integers in `$in_seconds` and `$out_seconds`. During body file ingestion in `read_body`, each of the four timestamps is tested against these bounds:

- A timestamp must be `>= $in_seconds` to be included.
- If `$out_seconds` is nonzero, the timestamp must also be `< $out_seconds`.

Sources: [tools/timeline/mactime.base:274-300](), [tools/timeline/mactime.base:384-465]()

---

## Timezone Handling

Timezone behavior differs between standard and ISO 8601 output modes:

```mermaid
flowchart TD
    A["Start print_tl"] --> B{"iso8601 == 1?"}
    B -->|"Yes"| C["gmtime(timestamp)"]
    B -->|"No"| D["localtime(timestamp)"]
    C --> E["Format: yyyy-mm-ddThh:mm:ssZ"]
    D --> F["-z flag set?"]
    F -->|"Yes"| G["ENV{TZ} set, localtime uses it"]
    F -->|"No"| H["System local timezone"]
    G --> I["Format: Day Mon DD YYYY HH:MM:SS"]
    H --> I
```

The `-z` flag sets `$ENV{TZ}` at runtime before any `localtime` calls. If the optional `DateTime::TimeZone` Perl module is available (detected at startup via `eval "use DateTime::TimeZone"` at [tools/timeline/mactime.base:107-112]()), timezone names are validated against the module's full timezone list. If the module is absent, the timezone string is accepted without validation.

The `-z list` option prints all available timezone names from `DateTime::TimeZone->all_names()` and `DateTime::TimeZone->links()`.

Sources: [tools/timeline/mactime.base:105-128](), [tools/timeline/mactime.base:218-265](), [tools/timeline/mactime.base:553-561]()

---

## Internal Data Structures

**Data flow from body file to sorted output:**

```mermaid
flowchart LR
    BF["body file (STDIN or -b)"] --> RS["read_body()"]
    RS --> TM["%timestr2macstr\n(key: timestamp,inode,filename\nvalue: macb letters)"]
    RS --> FO["%file2other\n(key: filename\nvalue: ls:uid:gid:size)"]
    RS --> UID["%uid2names\n(uid -> username)"]
    RS --> GID["%gid2names\n(gid -> groupname)"]
    TM --> PT["print_tl()"]
    FO --> PT
    UID --> PT
    GID --> PT
    PT --> OUT["STDOUT (timeline)"]
    PT --> IDX["INDEX file (optional)"]
```

### `%timestr2macstr`

This is the primary sorting structure. The key is a composite string:

```
<10-digit-epoch>,<inode>,<filename>
```

The 10-digit zero-padded epoch ensures correct lexicographic sort order. The value is a string containing any combination of `m`, `a`, `c`, `b` letters, representing which timestamp types (modified, accessed, changed, born) fired at this exact time for this file.

Each letter is appended only once per key per type, preventing duplicates across multiple body file entries for the same file.

### `%file2other`

Stores display metadata per filename:

```
"<ls_mode>:<uid_str>:<gid_str>:<size>"
```

Multiple UIDs or GIDs mapped to the same numeric ID are joined with `/`.

Sources: [tools/timeline/mactime.base:99-101](), [tools/timeline/mactime.base:402-481]()

---

## Processing Pipeline

```mermaid
sequenceDiagram
    participant CLI as "argv parsing"
    participant RB as "read_body()"
    participant PT as "print_tl()"
    participant IDX as "INDEX file"
    participant OUT as "STDOUT"

    CLI->>CLI: "parse flags, set globals"
    CLI->>CLI: "parse_isodate() -> in_seconds, out_seconds"
    CLI->>RB: "call read_body()"
    RB->>RB: "open BODY or STDIN"
    loop "each line"
        RB->>RB: "tm_split() -> fields"
        RB->>RB: "validate fields"
        RB->>RB: "filter by in_seconds"
        RB->>RB: "populate %timestr2macstr"
        RB->>RB: "populate %file2other"
    end
    RB-->>PT: "hashes ready"
    PT->>PT: "sort keys %timestr2macstr"
    loop "each key in sorted order"
        PT->>PT: "decode timestamp via gmtime or localtime"
        PT->>PT: "format date string"
        PT->>PT: "build macb string"
        PT->>OUT: "printf output line"
        PT->>IDX: "update day/hour counts"
    end
    PT->>IDX: "flush final index entry"
```

Sources: [tools/timeline/mactime.base:322-325](), [tools/timeline/mactime.base:349-485](), [tools/timeline/mactime.base:522-771]()

---

## MACB Flag Display

The four-character MACB string in the output indicates which timestamp type(s) an output line represents. A letter is printed if the event fired at that timestamp; a `.` is printed otherwise.

| Position | Letter | Timestamp Type | Variable |
|---|---|---|---|
| 1 | `m` | Modified | `$st_mtime` |
| 2 | `a` | Accessed | `$st_atime` |
| 3 | `c` | Changed (metadata) | `$st_ctime` |
| 4 | `b` | Born (created) | `$st_crtime` |

**Examples:**

| MACB | Meaning |
|---|---|
| `m...` | Only mtime fired at this timestamp |
| `.a..` | Only atime fired |
| `macb` | All four times are identical |
| `m.c.` | mtime and ctime are the same |

The construction of this string occurs at [tools/timeline/mactime.base:697-725]().

Sources: [tools/timeline/mactime.base:697-725]()

---

## Output Formats

### Standard (Default) Output

```
Day Mon DD YYYY HH:MM:SS      SIZE  MACB  MODE      UID      GID      INODE   FILENAME
```

Example:
```
Mon Jun 15 2023 08:00:01      2048  m...  -rw-r--r-- root     root     123456  /etc/passwd
```

The date string is suppressed (replaced with spaces) for consecutive entries sharing the same timestamp, to improve readability.

### ISO 8601 Output (`-y`)

```
yyyy-mm-ddThh:mm:ssZ      SIZE  MACB  MODE      UID      GID      INODE   FILENAME
```

Times are printed in UTC (`gmtime`). The special zero-timestamp is rendered as `0000-00-00T00:00:00Z`.

### CSV Output (`-d`)

```
Date,Size,Type,Mode,UID,GID,Meta,File Name
```

File names containing double-quote characters are escaped by doubling them. The date column always contains the full date string (never blank for repeated timestamps). The column header is printed before the first data row.

Sources: [tools/timeline/mactime.base:530-534](), [tools/timeline/mactime.base:583-605](), [tools/timeline/mactime.base:732-744]()

---

## Index File Generation

The `-i` option writes a summary file alongside the main timeline. This summary counts the number of events per day or per hour.

```mermaid
flowchart TD
    A["New timestamp encountered in print_tl()"] --> B{"Same day as prev_day?"}
    B -->|"Yes, INDEX_TYPE == INDEX_HOUR"| C{"Same hour as prev_hour?"}
    B -->|"No"| D["Write prev_day count to INDEX"]
    C -->|"No"| E["Write prev_hour count to INDEX"]
    C -->|"Yes"| F["Increment prev_cnt"]
    D --> G["Reset prev_day, prev_cnt"]
    E --> H["Reset prev_hour, prev_cnt"]
```

- `$INDEX_DAY` (value `1`): one line per calendar day with event count
- `$INDEX_HOUR` (value `2`): one line per clock hour with event count

The index respects the `-d` (CSV) and `-m` (month as number) flags for its date formatting. Zero-epoch entries (`$prev_time == 0`) are excluded from the index.

Sources: [tools/timeline/mactime.base:86-92](), [tools/timeline/mactime.base:624-690](), [tools/timeline/mactime.base:747-770]()

---

## UID and GID Resolution

When `-p` or `-g` flags are used, `mactime` parses standard Unix passwd/group file formats.

**Subroutines involved:**

| Subroutine | File Location | Role |
|---|---|---|
| `load_passwd_info` | [tools/timeline/mactime.base:893-914]() | Opens passwd file, calls `add_pw_info` per line |
| `add_pw_info` | [tools/timeline/mactime.base:856-870]() | Appends username to `%uid2names` |
| `load_group_info` | [tools/timeline/mactime.base:916-936]() | Opens group file, calls `add_gr_info` per line |
| `add_gr_info` | [tools/timeline/mactime.base:877-891]() | Appends group name to `%gid2names` |

Lines beginning with `+` (NIS/YP stubs) are skipped. Multiple names for the same UID/GID are stored space-separated in `%uid2names` / `%gid2names`, then converted to `/`-separated strings when building `%file2other`.

Sources: [tools/timeline/mactime.base:856-936]()

---

## Session Header (`-h`)

When `-h` is set, `print_header` ([tools/timeline/mactime.base:487-517]()) prints to STDOUT before the timeline:

- Tool name and title
- Input source (file path or `STDIN`)
- Time range (if specified)
- Timezone (if `$ENV{TZ}` is set)
- Passwd and group file paths (if specified)

---

## Notable Historical Fixes

Several mactime bugs were addressed across releases, as recorded in [NEWS.txt]():

| Version | Fix |
|---|---|
| 4.0.1 | Fixed incorrect timezone selection that did not follow daylight savings |
| 4.0.0 | `-y` flag changed to use ISO 8601 format; zero times display as `0` rather than epoch |
| 3.2.1 | File name surrounded in quotes in `-d` CSV output |
| 3.1.0 | Support for reading body files with comment lines added; incorrect date sorting fixed |
| 2.52 | Warning messages for non-numeric data |

Sources: [NEWS.txt:489-490](), [NEWS.txt:513-514](), [NEWS.txt:563-565](), [NEWS.txt:2596-2598]()

---

# Page: Build and Configuration

# Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-unix.yml](.github/workflows/build-unix.yml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/compile-windows.yml](.github/workflows/compile-windows.yml)
- [Makefile.am](Makefile.am)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



This page provides an overview of how The Sleuth Kit (TSK) is built, configured, and released across platforms. It serves as an index for more detailed documentation on the build system, CI/CD pipelines, release management, and testing infrastructure. For information about using the installed tools, see page [5]().

| Sub-page | Topic |
|----------|-------|
| [6.1]() | Build System — Autotools (`configure.ac`, `Makefile.am`), Ant (`build.xml`), Visual Studio project files, library versioning |
| [6.2]() | CI/CD Pipelines — GitHub Actions workflows for Linux, macOS, MinGW, and Windows; code coverage |
| [6.3]() | Release Management — version update scripts, Git tagging, tarball and ZIP packaging |
| [6.4]() | Testing Infrastructure — C/C++ Catch2 tests, Java JUnit suite, gold standard comparison |

## Overview of the Build System

The Sleuth Kit uses three separate build systems whose outputs combine to form the full distribution:

**Build system components and their artifacts**

```mermaid
graph TD
    subgraph "Autotools (Unix / MinGW)"
        configure_ac["configure.ac"]
        makefile_am["Makefile.am"]
        configure_script["./configure"]
        make_cmd["make"]
    end

    subgraph "Windows (MSBuild)"
        vcxproj["win32/libtsk/libtsk.vcxproj"]
        updateAndBuildAll["win32/updateAndBuildAll.py"]
        msbuild["MSBuild"]
    end

    subgraph "Java (Apache Ant)"
        build_xml["bindings/java/build.xml"]
        build_unix_xml["bindings/java/build-unix.xml"]
        build_windows_xml["bindings/java/build-windows.xml"]
        ant_dist["ant dist"]
    end

    subgraph "Artifacts"
        libtsk_la["tsk/libtsk.la"]
        libtsk_jni_la["bindings/java/jni/libtsk_jni.la"]
        cli_tools["CLI tools (fls, mmls, tsk_loaddb, ...)"]
        sleuthkit_jar["sleuthkit-VERSION.jar"]
        caseuco_jar["sleuthkit-caseuco-VERSION.jar"]
    end

    configure_ac --> configure_script
    makefile_am --> make_cmd
    configure_script --> make_cmd
    make_cmd --> libtsk_la
    make_cmd --> libtsk_jni_la
    make_cmd --> cli_tools

    vcxproj --> msbuild
    updateAndBuildAll --> msbuild
    msbuild --> libtsk_la

    libtsk_jni_la --> ant_dist
    build_xml --> ant_dist
    build_unix_xml --> ant_dist
    build_windows_xml --> ant_dist
    ant_dist --> sleuthkit_jar
    ant_dist --> caseuco_jar
```

Sources:
- [configure.ac]()
- [Makefile.am]()
- [win32/libtsk/libtsk.vcxproj]()
- [bindings/java/build.xml]()
- [bindings/java/build-unix.xml]()
- [bindings/java/build-windows.xml]()

## Dependencies

The Sleuth Kit relies on several libraries to support various disk image formats and features. Some are required, while others are optional.

### Required Dependencies

- C/C++ compiler with C++17 support
- libstdc++

### Optional Dependencies

| Dependency | Purpose | Configure Flag | Windows Support |
|------------|---------|----------------|-----------------|
| SQLite3 | Database support | (auto-detected) | Yes |
| libewf | Expert Witness Format support | --with-libewf | Yes |
| libafflib | Advanced Forensic Format support | --with-afflib | Yes |
| libaff4 | AFF4 format support | --with-libaff4 | No |
| libvmdk | VMware disk image support | --with-libvmdk | Yes |
| libvhdi | VHD image support | --with-libvhdi | Yes |
| libvslvm | LVM volume support | --with-libvslvm | No |
| libcrypto (OpenSSL) | Cryptographic functions | --with-libcrypto | Yes (mbedTLS) |
| zlib | Compression support | --with-zlib | Yes |
| Java JDK | Java bindings | --enable-java | Yes |

```mermaid
graph TD
    subgraph "Core Library"
        TSK["The Sleuth Kit<br>(libtsk)"]
    end
    
    subgraph "Image Format Support"
        RAW["Raw Images"]
        EWF["E01 Images<br>(libewf)"]
        AFF["AFF Images<br>(libafflib)"]
        AFF4["AFF4 Images<br>(libaff4)"]
        VMDK["VMDK Images<br>(libvmdk)"]
        VHD["VHD Images<br>(libvhdi)"]
        QCOW["QCOW Images<br>(libqcow)"]
    end
    
    subgraph "Advanced Features"
        CRYPTO["Encryption Support<br>(libcrypto/mbedTLS)"]
        COMPRESS["Compression<br>(zlib)"]
        SQL["Database<br>(SQLite)"]
        JAVA["Java API"]
        LVM["LVM Support<br>(libvslvm)"]
    end
    
    TSK --> RAW
    EWF --> TSK
    AFF --> TSK
    AFF4 --> TSK
    VMDK --> TSK
    VHD --> TSK
    QCOW --> TSK
    
    CRYPTO --> TSK
    COMPRESS --> TSK
    SQL --> TSK
    JAVA --> TSK
    LVM --> TSK
```

Sources:
- [configure.ac:137-177]()
- [win32/libtsk/libtsk.vcxproj:171-172]()
- [win32/libtsk/libtsk.vcxproj:304-305]()

## Building on Unix-like Systems (Linux and macOS)

The Sleuth Kit uses the GNU Autotools build system (autoconf, automake, libtool) on Unix-like systems.

### Prerequisites

Install the necessary build tools and dependencies. For example, on Ubuntu:

```bash
sudo apt update
sudo apt install -y ant autoconf automake g++ libssl-dev afflib-tools libewf-dev libqcow-dev libvhdi-dev libvmdk-dev libmagic-dev libtool make pkg-config zlib1g-dev
```

On macOS using Homebrew:

```bash
brew update
brew install libtool autoconf automake libtool libewf libmagic afflib
```

For Java support, you'll also need:
```bash
# Ubuntu
sudo apt install -y ant openjdk-17-jdk
# macOS
brew install openjdk@17 ant
```

### Building with Bootstrap and Configure

1. Generate the configure script:
   ```bash
   ./bootstrap
   ```

2. Configure the build:
   ```bash
   ./configure [options]
   ```
   
   Common configuration options:
   
   | Option | Description |
   |--------|-------------|
   | --prefix=/path/to/install | Set installation directory |
   | --enable-java | Build Java bindings |
   | --disable-multithreading | Build without multithreading support |
   | --with-libewf=/path/to/libewf | Use specific libewf installation |
   | --with-afflib=/path/to/afflib | Use specific AffLib installation |
   | --enable-address-sanitizer | Enable Address Sanitizer for debugging |
   | --disable-shared | Build static library instead of shared library |

3. Build the project:
   ```bash
   make
   ```

4. Run tests (optional but recommended):
   ```bash
   make check
   ```

5. Install:
   ```bash
   sudo make install
   ```

### Building the Java Bindings

If you've configured with `--enable-java`, the Java bindings are built as part of the main build process. The resulting JAR file will be in `bindings/java/dist/sleuthkit-VERSION.jar` and can be installed with:

```bash
sudo make install
```

This will install the JAR file to `/usr/share/java`.

Sources:
- [configure.ac:80-234]()
- [Makefile.am:802-851]()
- [bindings/java/build.xml:128-146]()
- [.github/workflows/build-unix.yml:164-169]()

## Building on Windows

The Sleuth Kit on Windows is built using Visual Studio.

### Prerequisites

- Visual Studio 2019 or newer
- Windows SDK
- Optional dependencies (via NuGet packages)

### Building with Visual Studio

1. Open `win32/tsk-win.sln` in Visual Studio.
2. Select the desired configuration:
   - **Debug/Release**: Debug contains symbols for debugging, Release is optimized
   - **Win32/x64**: Platform architecture
   - **NoLibs**: Builds without external dependencies

3. Build the solution (F7 or Build → Build Solution).

### Build Configurations

| Configuration | Description |
|---------------|-------------|
| Debug | Debug build with all dependencies |
| Release | Optimized build with all dependencies |
| Debug_NoLibs | Debug build without external dependencies |
| Release_NoLibs | Release build without external dependencies |
| Release_XPNoLibs | Release build for Windows XP without external dependencies |

### External Library Integration

Windows builds can use external libraries via preprocessor definitions:

```
HAVE_LIBEWF    - Expert Witness Format support
HAVE_LIBVMDK   - VMware disk image support
HAVE_LIBVHDI   - VHD image support
HAVE_LIBZ      - Compression support
HAVE_LIBMBEDTLS - Cryptographic functions
```

These are set in the Visual Studio project properties and determine which features are enabled.

### Building Java Bindings on Windows

1. Build the TSK library first as described above
2. Open a command prompt in the `bindings/java` directory
3. Run `ant dist`

The resulting JAR file will be in `bindings/java/dist/sleuthkit-VERSION.jar`.

Sources:
- [win32/libtsk/libtsk.vcxproj:166-392]()
- [bindings/java/build-windows.xml:45-76]()

## Cross-compiling for Windows on Linux (MinGW)

The Sleuth Kit can be cross-compiled for Windows using MinGW on Linux:

```bash
sudo apt install autoconf automake libtool make pkg-config mingw-w64 mingw-w64-tools libz-mingw-w64-dev wine32 wine64
sudo update-alternatives --set x86_64-w64-mingw32-g++ /usr/bin/x86_64-w64-mingw32-g++-posix

./configure --host=x86_64-w64-mingw32 --target=x86_64-w64-mingw32 --disable-java
make
```

For 32-bit Windows:

```bash
./configure --host=i686-w64-mingw32 --target=i686-w64-mingw32 --disable-java
make
```

Sources:
- [.github/workflows/build-unix.yml:69-121]()

## Testing

TSK includes a test suite covering C/C++ unit tests and shell-based integration tests. See page [6.4]() for full details.

`make check` runs all registered test targets defined in `Makefile.am`. The main test programs are:

| Test target | Type | Description |
|-------------|------|-------------|
| `test/catch_runner` | Catch2 C++ | Unit tests for img, fs, hashdb, util subsystems |
| `test/fiwalk/fiwalk_test` | Catch2 C++ | fiwalk integration tests |
| `test/tools/tsk_cli_runner` | Catch2 C++ | CLI tool output tests |
| `test/tools/fstools/test_fls.sh` | Shell | `fls` output comparison |
| `test/tools/vstools/test_mmls.sh` | Shell | `mmls` output comparison |
| `test/tools/autotools/test_loaddb.sh` | Shell | `tsk_loaddb` integration test |
| `test/img_dump/test_imgs.sh` | Shell | Image format read tests |

Tests that require disk images check the `SLEUTHKIT_TEST_DATA_DIR` environment variable. If unset, image-dependent tests are skipped with a warning.

Sources:
- [Makefile.am:705-736]()
- [Makefile.am:748-803]()

## Continuous Integration

The Sleuth Kit uses three GitHub Actions workflows for continuous integration. See page [6.2]() for full details.

**GitHub Actions workflow matrix**

```mermaid
graph TD
    subgraph "build-unix.yml"
        bu_linux_gcc["linux / x86_64 / shared / gcc (with Java, EWF, QCOW, VHD, VMDK)"]
        bu_linux_clang["linux / x86_64 / shared / clang (with Java)"]
        bu_linux_static["linux / x86_64 / static (no external libs)"]
        bu_macos["macos / arm64 / shared / gcc (with Java, EWF)"]
        bu_mingw64_shared["mingw / x86_64 / shared"]
        bu_mingw64_static["mingw / x86_64 / static"]
        bu_mingw32_shared["mingw / i686 / shared"]
        bu_mingw32_static["mingw / i686 / static"]
    end

    subgraph "code-coverage.yml"
        cc_linux["linux + MinGW coverage via lcov"]
        cc_codecov["Upload to Codecov"]
        cc_linux --> cc_codecov
    end

    subgraph "compile-windows.yml"
        cw_x86["Windows / x86 (MSBuild + ant dist)"]
        cw_x64["Windows / x64 (MSBuild + ant dist)"]
        cw_script["win32/updateAndBuildAll.py"]
        cw_script --> cw_x86
        cw_script --> cw_x64
    end
```

| Workflow file | Trigger | Purpose |
|---------------|---------|---------|
| `.github/workflows/build-unix.yml` | push/PR to `main`, `develop` | Multi-platform build and test matrix |
| `.github/workflows/code-coverage.yml` | push/PR to `main`, `develop` | lcov coverage upload to Codecov |
| `.github/workflows/compile-windows.yml` | push/PR to all branches | Native Windows MSBuild + Ant JAR build |

Sources:
- [.github/workflows/build-unix.yml:1-303]()
- [.github/workflows/code-coverage.yml:1-154]()
- [.github/workflows/compile-windows.yml:1-96]()

## Version Management

TSK version information is duplicated across multiple files and must be kept synchronized. The release scripts described in page [6.3]() automate this process.

**Version string locations**

| File | Symbol / Property | Current example |
|------|-------------------|-----------------|
| `configure.ac` | `AC_INIT([sleuthkit], ...)` | `4.15.0-develop` |
| `tsk/base/tsk_base.h` | `TSK_VERSION_NUM`, `TSK_VERSION_STR` | `0x041400ff` / `"4.15.0-develop"` |
| `bindings/java/build.xml` | `<property name="VERSION" ...>` | `4.14.0` |
| `packages/sleuthkit.spec` | `Version:` | `4.15.0-develop` |
| `tsk/docs/Doxyfile` | `PROJECT_NUMBER` | `4.15.0-develop` |
| `bindings/java/doxygen/Doxyfile` | `PROJECT_NUMBER` | `4.14.0` |
| `debian/changelog` | package version header | `4.14.0-1` |

Sources:
- [tsk/base/tsk_base.h:43-47]()
- [bindings/java/build.xml:14]()
- [configure.ac:6]()
- [packages/sleuthkit.spec:2]()
- [tsk/docs/Doxyfile:36]()
- [bindings/java/doxygen/Doxyfile:42]()
- [debian/changelog:1]()

## Common Issues and Troubleshooting

### Missing Dependencies

If a dependency is missing, the configure script will report an error. You can either install the missing dependency or disable the feature that requires it.

Example error:
```
checking for libewf_get_version in -lewf... no
configure: warning: libewf not found; E01 image support disabled
```

Solution: Install libewf or use `--without-libewf` to explicitly disable E01 support.

### Build Failures on Unix

1. **Compiler errors**: Make sure you have a compatible C++ compiler with C++17 support.
2. **Missing header files**: Ensure development packages are installed for all dependencies.
3. **Library path issues**: Use `--with-*=/path/to/lib` options to specify non-standard library locations.

### Java Binding Issues

1. **Missing JNI headers**: Make sure JAVA_HOME is set correctly and JDK is installed.
2. **Library loading failures**: JNI libraries must be in the Java library path or loaded explicitly.

Use the `LibraryUtils` class to resolve JNI loading issues:

```java
boolean loaded = LibraryUtils.loadSleuthkitJNI();
if (!loaded) {
    System.err.println("Failed to load the TSK JNI library");
}
```

### Windows-Specific Issues

1. **Missing DLLs**: Ensure all dependency DLLs are in the system path or application directory.
2. **Visual Studio version compatibility**: Use the Visual Studio version specified in the project files.
3. **NuGet package restoration**: Allow Visual Studio to restore NuGet packages when opening the solution.

Sources:
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:75-84]()
- [win32/libtsk/libtsk.vcxproj:182-187]() and [win32/libtsk/libtsk.vcxproj:314-320]()

## Building Packages

### Debian/Ubuntu Packages

The TSK repository includes Debian packaging files that can be used to build `.deb` packages:

```bash
# Install build dependencies
sudo apt-get install debhelper devscripts build-essential

# Build the package
dpkg-buildpackage -b -us -uc
```

### RPM Packages

An RPM spec file is provided in [packages/sleuthkit.spec]():

```bash
# Build source tarball
make dist

# Copy to RPM build area
cp sleuthkit-VERSION.tar.gz ~/rpmbuild/SOURCES/

# Build RPM
rpmbuild -ba packages/sleuthkit.spec
```

Sources:
- [debian/sleuthkit-java.install]()
- [packages/sleuthkit.spec]()
- [docs/README_debian_package.md]()

## Summary

The Sleuth Kit can be built on multiple platforms using different build systems. The build can be customized to include or exclude features based on available dependencies. The Unix build system is based on GNU Autotools, while Windows builds use Visual Studio. Java bindings are built using Apache Ant.

Configuration options allow for extensive customization of the build, enabling or disabling specific features as needed for your environment. The test suite provides validation that the build is functioning correctly.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



The Sleuth Kit (TSK) build system encompasses the tools and configurations needed to compile the TSK codebase across different platforms. This document explains the build infrastructure for Unix/Linux, macOS, and Windows platforms, as well as the continuous integration setup. For information about the specific configuration options available during the build process, see [Configuration Options](#6.2).

## Overview

The Sleuth Kit uses different build systems depending on the target platform:

1. **Unix/Linux/macOS**: Uses the GNU Build System (Autotools) with configure scripts and makefiles
2. **Windows**: Uses Visual Studio project files for native Windows builds
3. **Windows on Linux**: Cross-compilation using MinGW is supported through Autotools

The build system creates the TSK library (`libtsk`), command-line tools, and optionally the Java bindings.

## Library Components Architecture

The Sleuth Kit library is modular, composed of several components that work together.

**Library Components Diagram**

```mermaid
graph TD
    libtsk["tsk/libtsk.la"] --> auto["tsk/auto/libtskauto.la"]
    libtsk --> base["tsk/base/libtskbase.la"]
    libtsk --> fs["tsk/fs/libtskfs.la"]
    libtsk --> hashdb["tsk/hashdb/libtskhashdb.la"]
    libtsk --> img["tsk/img/libtskimg.la"]
    libtsk --> pool["tsk/pool/libtskpool.la"]
    libtsk --> util["tsk/util/libtskutil.la"]
    libtsk --> bitlocker["tsk/util/Bitlocker/libtskbitlocker.la"]
    libtsk --> vs["tsk/vs/libtskvs.la"]
    
    auto --> auto1["Automation Layer"]
    base --> base1["Base Utilities"]
    fs --> fs1["File System Support"]
    hashdb --> hashdb1["Hash Database"]
    img --> img1["Image Format Support"]
    pool --> pool1["Storage Pool Support"]
    util --> util1["Utility Functions"]
    bitlocker --> bitlocker1["BitLocker Support"]
    vs --> vs1["Volume System Support"]
```

Sources: [Makefile.am:151-395](), [win32/libtsk/libtsk.vcxproj:384-436]()

## Unix/Linux/macOS Build (Autotools)

The Sleuth Kit uses the GNU Autotools (autoconf, automake, libtool) for building on Unix-like systems. This provides a flexible and portable build system.

**Autotools Build Process**

```mermaid
flowchart TD
    bootstrap["./bootstrap\n(Generate configure)"] --> configure["./configure\n(Generate Makefiles)"]
    configure --> make["make\n(Build library and tools)"]
    make --> check["make check\n(Run tests)"]
    make --> install["make install\n(Install library and tools)"]
    make --> distcheck["make distcheck\n(Test distribution)"]
    
    subgraph "Configuration Options"
    config1["--with-libewf: EWF support"]
    config2["--with-afflib: AFF support"]
    config3["--enable-java: Java bindings"]
    config4["--enable-address-sanitizer: ASAN"]
    end
    
    config1 -.-> configure
    config2 -.-> configure
    config3 -.-> configure
    config4 -.-> configure
```

Sources: [Makefile.am:10-15](), [Makefile.am:150-168]()

### Build Steps

1. **Bootstrap**: Generates the configure script
   ```bash
   ./bootstrap
   ```

2. **Configure**: Detects system capabilities and generates makefiles
   ```bash
   ./configure [options]
   ```

3. **Build**: Compiles the code
   ```bash
   make
   ```

4. **Test**: Runs the test suite
   ```bash
   make check
   ```

5. **Install**: Installs the library and tools
   ```bash
   make install
   ```

6. **Distribution Check**: Tests the distribution for completeness
   ```bash
   make distcheck
   ```

Sources: [Makefile.am:639-645](), [.github/workflows/build-unix.yml:192-195](), [.github/workflows/build-unix.yml:274-275]()

### Library Targets

The Sleuth Kit's main library is `libtsk.la`, which is composed of several component libraries:

| Component Library | Description |
|-------------------|-------------|
| `libtskauto.la` | Automation layer for processing disk images |
| `libtskbase.la` | Base functionality (error handling, data structures) |
| `libtskfs.la` | File system support (NTFS, ext, FAT, etc.) |
| `libtskhashdb.la` | Hash database functionality |
| `libtskimg.la` | Disk image format support (raw, E01, AFF, etc.) |
| `libtskpool.la` | Storage pool support (APFS, LVM) |
| `libtskutil.la` | Utility functions |
| `libtskbitlocker.la` | BitLocker volume support |
| `libtskvs.la` | Volume system support (partition tables) |

Sources: [Makefile.am:170-380](), [Makefile.am:383-395]()

### Command-Line Tools

The TSK build system also compiles numerous command-line tools organized into functional categories:

| Tool Category | Examples | Purpose |
|---------------|----------|---------|
| Automation Tools | `tsk_loaddb`, `tsk_recover` | High-level automation |
| File System Tools | `fls`, `icat`, `ifind` | File system analysis |
| Hash Tools | `hfind` | Hash database operations |
| Image Tools | `img_stat`, `img_cat` | Disk image operations |
| Volume System Tools | `mmls`, `mmstat` | Partition analysis |
| Sorter Tools | `sorter` | File sorting and analysis |
| Timeline Tools | `mactime` | Timeline creation |

Sources: [Makefile.am:426-457](), [Makefile.am:540-611]()

### Java Bindings

Java bindings are conditionally built if Java development tools are available:

```mermaid
flowchart TD
    configure["./configure --enable-java"] --> make["make"]
    make --> jar["Create JAR files"]
    jar --> tsk_jar["sleuthkit-VERSION.jar"]
    jar --> tsk_caseuco_jar["sleuthkit-caseuco-VERSION.jar"]
    
    subgraph "Java Build Prerequisites"
    prereq1["JDK"]
    prereq2["Apache Ant"]
    end
    
    prereq1 -.-> configure
    prereq2 -.-> make
```

Sources: [Makefile.am:802-873](), [.github/workflows/build-unix.yml:146-155]()

## Windows Build (Visual Studio)

For Windows, The Sleuth Kit uses Visual Studio project files in the `win32` directory.

**Visual Studio Build Configuration**

```mermaid
flowchart TD
    solution["win32/tsk-win.sln"] --> configs["Build Configurations"]
    
    configs --> debug["Debug"]
    configs --> release["Release"]
    configs --> debug_nolibs["Debug_NoLibs"]
    configs --> release_nolibs["Release_NoLibs"]
    configs --> release_xp["Release_XPNoLibs"]
    
    debug --> platforms["Platforms"]
    release --> platforms
    debug_nolibs --> platforms
    release_nolibs --> platforms
    release_xp --> platforms
    
    platforms --> win32["Win32 (x86)"]
    platforms --> x64["x64"]
    
    win32 --> libtsk["libtsk.lib"]
    x64 --> libtsk
    
    libtsk --> tools["Command-line Tools"]
```

Sources: [win32/libtsk/libtsk.vcxproj:4-44](), [win32/libtsk/libtsk.vcxproj:52-107]()

### Build Configurations

The Windows build system supports multiple configurations:

| Configuration | Description |
|---------------|-------------|
| Debug | Debug build with external library dependencies |
| Release | Release build with external library dependencies |
| Debug_NoLibs | Debug build without external dependencies |
| Release_NoLibs | Release build without external dependencies |
| Release_XPNoLibs | Windows XP compatible release build |

Each configuration can be built for both Win32 (x86) and x64 platforms.

Sources: [win32/libtsk/libtsk.vcxproj:165-391]()

### External Dependencies

The Windows build can use several external libraries through NuGet packages or manual installation:

| Library | Purpose |
|---------|---------|
| libewf | Expert Witness Format support |
| zlib | Compression |
| libvmdk | VMware disk format support |
| libvhdi | VHD image format support |
| mbedtls | Cryptography |

Sources: [win32/libtsk/libtsk.vcxproj:171](), [win32/libtsk/libtsk.vcxproj:183-186]()

### Building in Visual Studio

1. Open `win32/tsk-win.sln` in Visual Studio
2. Select the desired configuration and platform
3. Build the solution
4. The compiled library and tools will be in the appropriate output directory

## Cross-Platform Building with MinGW

The Sleuth Kit can be cross-compiled for Windows using MinGW on Linux systems.

**MinGW Cross-Compilation**

```mermaid
flowchart TD
    linux["Linux Host"] --> mingw["MinGW Cross-Compiler"]
    mingw --> configure["./configure with MinGW options"]
    configure --> make["make"]
    make --> windows_exe["Windows Executables"]
    
    subgraph "MinGW Configure Options"
    option1["--host=x86_64-w64-mingw32"]
    option2["--target=x86_64-w64-mingw32"]
    end
    
    option1 -.-> configure
    option2 -.-> configure
```

Sources: [.github/workflows/build-unix.yml:70-87](), [.github/workflows/build-unix.yml:174-176]()

### MinGW Build Steps

1. Install MinGW on the Linux host:
   ```bash
   sudo apt install mingw-w64
   ```

2. Configure with MinGW options:
   ```bash
   ./configure --host=x86_64-w64-mingw32 --target=x86_64-w64-mingw32 [other options]
   ```

3. Build:
   ```bash
   make
   ```

4. Test with Wine (optional):
   ```bash
   make check LOG_COMPILER=scripts/wine_wrapper.sh
   ```

Sources: [.github/workflows/build-unix.yml:70-87](), [.github/workflows/build-unix.yml:98-107](), [.github/workflows/build-unix.yml:258-260]()

## Continuous Integration

The Sleuth Kit uses GitHub Actions for continuous integration, ensuring the codebase builds and tests correctly across multiple platforms.

**CI Build Matrix**

```mermaid
flowchart TD
    github["GitHub Actions\n.github/workflows/build-unix.yml"] --> matrix["Build Matrix"]
    
    matrix --> linux_gcc["Linux × x86_64 × GCC"]
    matrix --> linux_clang["Linux × x86_64 × Clang"]
    matrix --> macos["macOS × arm64 × GCC"]
    matrix --> mingw64["MinGW × x86_64 × GCC"]
    matrix --> mingw32["MinGW × i686 × GCC"]
    
    linux_gcc --> build_steps["Build Steps"]
    linux_clang --> build_steps
    macos --> build_steps
    mingw64 --> build_steps
    mingw32 --> build_steps
    
    build_steps --> bootstrap["1. Run bootstrap"]
    bootstrap --> configure["2. Configure"]
    configure --> make_check["3. Run make check"]
    make_check --> asan["4. Run with Address Sanitizer"]
    asan --> distcheck["5. Run make distcheck"]
```

Sources: [.github/workflows/build-unix.yml:16-122](), [.github/workflows/build-unix.yml:123-325]()

### Build Matrix

The CI system builds TSK in multiple configurations:

| OS | Architecture | Compiler | Options |
|----|--------------|----------|---------|
| macOS | arm64 | GCC | With libewf, Java |
| Linux | x86_64 | GCC | With libewf, libqcow, libvhdi, libvmdk, Java |
| Linux | x86_64 | Clang | With libewf, libqcow, libvhdi, libvmdk, Java |
| MinGW | x86_64 | GCC | Shared or static linking |
| MinGW | i686 | GCC | Shared or static linking |

Sources: [.github/workflows/build-unix.yml:24-121]()

### CI Build Steps

For each configuration in the build matrix, the CI process:

1. Sets up the build environment and installs dependencies
2. Runs the bootstrap script
3. Configures the build with appropriate options
4. Runs `make check` to build and test
5. Optionally runs with Address Sanitizer
6. Runs `make distcheck` to verify distribution integrity

Sources: [.github/workflows/build-unix.yml:191-325]()

## Testing System

The Sleuth Kit has an extensive testing system integrated with the build process.

**Test Architecture**

```mermaid
flowchart TD
    make_check["make check"] --> test_categories["Test Categories"]
    
    test_categories --> unit_tests["C++ Unit Tests\ntest/catch_runner"]
    test_categories --> img_tests["Image Format Tests\ntest/img_dump/"]
    test_categories --> fs_tests["File System Tests\ntest/legacy/"]
    test_categories --> tool_tests["Tool Tests\ntest/tools/"]
    test_categories --> fiwalk_tests["Fiwalk Tests\ntest/fiwalk/"]
    
    unit_tests --> catch2["Catch2 Framework"]
    img_tests --> img_differ["img_differ.sh"]
    fs_tests --> fs_thread["run_fs_thread_test.sh"]
    tool_tests --> tool_differ["tool_differ.sh"]
```

Sources: [Makefile.am:639-645](), [Makefile.am:723-725](), [Makefile.am:738-788]()

### Test Data

Tests rely on test data, which can be sourced from two locations:

1. **Built-in test data**: Smaller test images in the `test/data` directory
2. **External test data**: Larger test images in the directory specified by the `SLEUTHKIT_TEST_DATA_DIR` environment variable

Sources: [test/img_dump/img_differ.sh:28-32](), [test/legacy/run_fs_thread_test.sh:41-42](), [test/fiwalk/fiwalk_test.cpp:21-26]()

### Running Tests

The standard way to run tests is with `make check`:

```bash
make check
```

To see detailed test output:

```bash
make check VERBOSE=1
```

Sources: [Makefile.am:5-7](), [.github/workflows/build-unix.yml:216]()

## Common Build Issues and Solutions

| Issue | Possible Solution |
|-------|-------------------|
| Missing dependencies | Install required libraries (libewf-dev, libafflib-dev, etc.) |
| Java build errors | Ensure Java JDK and Apache Ant are installed and in PATH |
| MinGW build errors | Update MinGW to the latest version and ensure correct toolchain selection |
| Test failures | Set `SLEUTHKIT_TEST_DATA_DIR` to a directory containing required test images |
| Address Sanitizer errors | Fix memory leaks or undefined behavior identified by ASAN |

Sources: [.github/workflows/build-unix.yml:164-166](), [.github/workflows/build-unix.yml:146-155](), [test/fiwalk/fiwalk_test.cpp:21-26]()

## Conclusion

The Sleuth Kit build system provides a flexible way to compile and test the library and tools across multiple platforms. The Autotools-based system for Unix-like platforms and Visual Studio projects for Windows ensure that TSK can be built in most environments. The extensive testing framework helps maintain code quality across platforms and configurations.

---

# Page: CI/CD Pipelines

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.github/workflows/build-unix.yml](.github/workflows/build-unix.yml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/compile-windows.yml](.github/workflows/compile-windows.yml)
- [.gitignore](.gitignore)
- [appveyor.yml](appveyor.yml)
- [win32/updateAndBuildAll.py](win32/updateAndBuildAll.py)

</details>



This page documents the build-time and runtime configuration options available in The Sleuth Kit (TSK). These options allow you to customize TSK's functionality, control which features are built, and specify how the software behaves at runtime. For information about the general build system, see [Build System](#6.1).

## Build-Time Configuration Options

When building TSK from source, various configuration options can be specified to customize the build according to your needs. These options are primarily set using the `configure` script generated from `configure.ac`.

```mermaid
flowchart TB
    subgraph "Configuration Process"
        Config["configure script\n(generated from configure.ac)"]
        Make["make"]
        Install["make install"]
        
        Config -- "generates Makefiles with\nselected options" --> Make
        Make -- "builds libraries and binaries\nwith selected features" --> Install
    end
    
    subgraph "Configuration Options"
        A["Feature Options\n--enable-feature\n--disable-feature"]
        B["Library Dependencies\n--with-libname\n--without-libname"]
        C["Installation Options\n--prefix=/path"]
        D["Build Type Options\n--enable-debug"]
        
        A --> Config
        B --> Config
        C --> Config
        D --> Config
    end
```

Sources: [configure.ac:73-83](), [configure.ac:137-167]()

### Core Options

These options control fundamental aspects of TSK's build.

| Option | Default | Description |
|--------|---------|-------------|
| `--disable-multithreading` | Enabled if pthreads available | Builds TSK without multithreading support |
| `--enable-java` | No | Builds the Java (JNI) bindings |
| `--enable-offline` | No | Builds in offline mode without downloading dependencies |
| `--enable-shared` | Yes | Builds shared libraries |
| `--enable-static` | No | Builds static libraries |

If multithreading is enabled, TSK will include the `TSK_MULTITHREAD_LIB` define in the `tsk/tsk_incs.h` header, which enables thread-safe operation through platform-specific mutex implementations.

Sources: [configure.ac:73-78](), [configure.ac:80-83](), [configure.ac:178-188](), [configure.ac:324-331](), [tsk/base/tsk_base.h:108-134]()

### Library Dependencies

TSK can be built with various optional library dependencies to support different file and disk image formats. These libraries enhance TSK's capabilities but aren't strictly required for basic functionality.

```mermaid
flowchart LR
    subgraph "Core TSK"
        Base["Base Library\n(Required)"]
    end
    
    subgraph "Image Format Support"
        Raw["Raw Format\n(Built-in)"]
        EWF["EWF/E01 Format\n(libewf)"]
        AFF["AFF Format\n(afflib)"]
        AFF4["AFF4 Format\n(libaff4)"]
        VMDK["VMDK Format\n(libvmdk)"]
        VHD["VHD Format\n(libvhdi)"]
        QCOW["QCOW Format\n(libqcow)"]
        VSLVM["VSLVM Format\n(libvslvm)"]
    end
    
    subgraph "Utility Libraries"
        ZLIB["zlib\n(Compression)"]
        CRYPTO["libcrypto\n(OpenSSL)"]
        BFIO["libbfio\n(Required for libvslvm)"]
    end
    
    Base --- Raw
    Base -.-> EWF
    Base -.-> AFF
    Base -.-> AFF4
    Base -.-> VMDK
    Base -.-> VHD
    Base -.-> QCOW
    Base -.-> VSLVM
    
    ZLIB -.-> EWF
    CRYPTO -.-> AFF
    BFIO -.-> VSLVM
```

Sources: [configure.ac:137-141](), [configure.ac:150-176]()

The following table lists the optional dependencies and corresponding configure options:

| Library | Configure Option | Purpose | Required Headers | Required Library |
|---------|------------------|---------|------------------|------------------|
| OpenSSL | `--with-libcrypto` | Cryptographic functions | `openssl/sha.h` | `crypto` |
| AFF | `--with-afflib` | Advanced Forensic Format support | `afflib/afflib.h` | `afflib` |
| AFF4 | `--with-libaff4` | AFF4 format support | `aff4/libaff4-c.h` | `aff4` |
| zlib | `--with-zlib` | Compression support | `zlib.h` | `z` |
| libbfio | `--with-libbfio` | Basic File IO library | `libbfio.h` | `bfio` |
| libewf | `--with-libewf` | Expert Witness format support | `libewf.h` | `ewf` |
| libqcow | `--with-libqcow` | QEMU Copy-On-Write format | `libqcow.h` | `qcow` |
| libvhdi | `--with-libvhdi` | Virtual Hard Disk format | `libvhdi.h` | `vhdi` |
| libvmdk | `--with-libvmdk` | VMware Virtual Disk format | `libvmdk.h` | `vmdk` |
| libvslvm | `--with-libvslvm` | Linux LVM format | `libvslvm.h` | `vslvm` |

These dependencies are checked automatically by the configure script, but you can explicitly enable or disable them. For example:

```bash
./configure --without-afflib --with-libewf
```

Sources: [configure.ac:137-176]()

### Platform-Specific Options

TSK detects the host platform and adjusts its build configuration accordingly.

```mermaid
flowchart TD
    subgraph "Platform Detection"
        Host["AC_CANONICAL_HOST"]
        
        Host --> Darwin["darwin*\n(macOS)"]
        Host --> Linux["linux*"]
        Host --> Windows["*-*-mingw*\n(Windows)"]
        Host --> Other["Other platforms"]
    end
    
    subgraph "Platform-Specific Configuration"
        Darwin --> DarwinLib["TSK_LIB = libtsk.dylib"]
        Linux --> LinuxLib["TSK_LIB = libtsk.so"]
        Other --> OtherLib["TSK_LIB = libtsk.la"]
        Windows --> NoUndefined["LIBTSK_LDFLAGS = -no-undefined"]
        Windows --> Wine["Use Wine for tests\nwhen cross-compiling"]
    end
```

Sources: [configure.ac:273-322]()

### Debug and Development Options

TSK provides several options for debugging and development:

| Option | Purpose |
|--------|---------|
| `TSK_ADDRESS_SANITIZER` | Enable AddressSanitizer for memory error detection |
| `TSK_THREAD_SANITIZER` | Enable ThreadSanitizer for detecting data races |
| `TSK_UNDEFINED_SANITIZER` | Enable UndefinedBehaviorSanitizer |

Sources: [configure.ac:336-338]()

## Java Bindings Configuration

When the Java bindings are enabled (`--enable-java`), additional configuration options become available.

```mermaid
flowchart TB
    subgraph "Java Bindings Build Process"
        Config["./configure --enable-java"]
        MakeJNI["Build JNI native library"]
        Ant["ant (build.xml)"]
        Jar["Create JAR file"]
        
        Config --> MakeJNI
        Config --> Ant
        MakeJNI --> Jar
        Ant --> Jar
    end
    
    subgraph "Java Configuration Options"
        JDK["JDK Detection\nJAVAC, JAVA"]
        JNI["JNI Headers"]
        Arch["Architecture Detection\nx86, amd64, etc."]
        OS["OS Detection\nlinux, mac, win"]
        
        JDK --> Ant
        JNI --> MakeJNI
        Arch --> Jar
        OS --> Jar
    end
```

Sources: [bindings/java/build.xml:1-22](), [configure.ac:200-227]()

### Offline Mode

The Java build system supports an offline mode where dependencies aren't downloaded from the internet:

```xml
<target name="set-library-path-offline" description="set the library path when the user is offline" if="offline">
    <path id="libraries">
        <fileset dir="${default-jar-location}">
            <include name="*.jar"/>
        </fileset>
        <fileset dir="${lib}">
            <include name="*.jar"/>
        </fileset>
        <pathelement path="${build}"/>
    </path>
</target>
```

This can be enabled by:
1. Using `--enable-offline` with the configure script
2. Setting a custom jar location: `--enable-offline=/path/to/jars`

The default jar location is `/usr/share/java` but can be customized.

Sources: [bindings/java/build.xml:70-91](), [configure.ac:178-195]()

## Runtime Configuration Options

TSK provides several options that can be configured at runtime, particularly for the Java bindings.

### Library Path Configuration

The Java bindings need to locate native libraries at runtime. The `LibraryUtils` class handles this with several configuration options:

```mermaid
flowchart TB
    subgraph "Native Library Loading Process"
        Start["SleuthkitJNI.load()"]
        LoadLib["LibraryUtils.loadSleuthkitJNI()"]
        FindLib["Find library in JAR"]
        ExtractLib["Extract to temp directory"]
        LoadNative["System.load(tempFilePath)"]
        
        Start --> LoadLib
        LoadLib --> FindLib
        FindLib --> ExtractLib
        ExtractLib --> LoadNative
    end
    
    subgraph "Configuration Options"
        TempDir["tsk.tmpdir\nSystem Property"]
        JavaTempDir["java.io.tmpdir\nSystem Property"]
        UserName["user.name\nSystem Property"]
        Platform["Platform Detection\nOS + Architecture"]
        
        TempDir -- "Override temp directory" --> ExtractLib
        JavaTempDir -- "Default temp directory" --> ExtractLib
        UserName -- "Used in filename" --> ExtractLib
        Platform -- "Determines library path in JAR" --> FindLib
    end
```

Sources: [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:34-167]()

The native libraries are loaded from platform-specific directories inside the JAR file. The path structure is:

```
/NATIVELIBS/{architecture}/{os}/{library}{extension}
```

For example:
- `/NATIVELIBS/amd64/linux/libtsk_jni.so` for 64-bit Linux
- `/NATIVELIBS/x86_64/win/libtsk_jni.dll` for 64-bit Windows
- `/NATIVELIBS/amd64/mac/libtsk_jni.jnilib` for 64-bit macOS

Sources: [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:139-156](), [bindings/java/build.xml:37-66]()

### Temporary Directory Configuration

The Java bindings extract native libraries to a temporary directory. You can configure this location using:

1. The `tsk.tmpdir` system property (primary)
2. The `java.io.tmpdir` system property (fallback)

The filename format is: `{library}_{username}{extension}`

Additionally, for multi-application environments, TSK provides a locking mechanism through the `LibraryLock` class to prevent concurrent access to the same library file by different applications.

Sources: [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:163-166](), [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java:37-42]()

## Environment Variables and System Properties

This table summarizes the environment variables and system properties that affect TSK:

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `tsk.tmpdir` | Java System Property | - | Override for temporary directory to store native libraries |
| `java.io.tmpdir` | Java System Property | OS-dependent | Default temporary directory if tsk.tmpdir is not set |
| `user.name` | Java System Property | Current user | Used in temporary library filenames |
| `TSK_HOME` | Environment Variable | - | Used in some sample code to locate native libraries |
| `Path` (Windows) or `PATH` (Unix) | Environment Variable | - | System path for finding native libraries |

Sources: [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java:37-38](), [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java:18-89]()

## Version Configuration

TSK version information is defined in `tsk/base/tsk_base.h`:

```c
#define TSK_VERSION_NUM 0x041300ff
#define TSK_VERSION_STR "4.13.0"
```

The numeric version format is `0xAABBCCFF` where:
- AA = major version
- BB = minor version
- CC = patch version
- FF = 0xff for regular releases, increments from 1 for beta releases

Sources: [tsk/base/tsk_base.h:42-47]()

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [release/VS2015_cygwin.bat](release/VS2015_cygwin.bat)
- [release/VS2019_cygwin.bat](release/VS2019_cygwin.bat)
- [release/release-unix.pl](release/release-unix.pl)
- [release/release-win.pl](release/release-win.pl)
- [test/tsk/hashdb/test_binsrch_index.cpp](test/tsk/hashdb/test_binsrch_index.cpp)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/base/tsk_base_i.h](tsk/base/tsk_base_i.h)
- [tsk/base/tsk_os.h](tsk/base/tsk_os.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [tsk/hashdb/binsrch_index.cpp](tsk/hashdb/binsrch_index.cpp)

</details>



This page describes the release automation scripts used to produce versioned Sleuth Kit releases for Unix/Linux/macOS (source tarballs) and Windows (binary ZIP packages). It covers how version strings are updated across the codebase, how the Git tag is created, and how the final artifacts are built and verified.

For details on the CI/CD pipelines that run on each commit (not release), see [CI/CD Pipelines](#6.2). For the Autotools and Ant build systems themselves, see [Build System](#6.1).

---

## Overview

The release process is split into two independent Perl scripts:

| Script | Platform | Output |
|---|---|---|
| `release/release-unix.pl` | Unix-like (macOS, Linux) | Source tarball (`.tar.gz`) |
| `release/release-win.pl` | Windows (via Cygwin) | Binary ZIP (`sleuthkit-X.Y.Z-win32.zip`) |

The Unix script must be run first. It updates all version strings, commits them, creates the signed Git tag, and packages a verified source tarball. The Windows script subsequently checks out that same tag and produces the compiled Windows binaries.

---

## Version Number Representation

The project version is stored in two forms simultaneously and must be kept in sync across multiple files.

**Integer form** (`TSK_VERSION_NUM` in `tsk/base/tsk_base.h`):

```
0xAABBCCDD
```

| Byte | Meaning |
|---|---|
| `AA` | Major version |
| `BB` | Minor version |
| `CC` | Patch version |
| `DD` | `0xff` for a release, `0x01`–`0x63` for beta, `0xff...` prefix for nightly |

For example, version `4.14.0` encodes as `0x041400ff`. A beta `4.14.0b1` would encode as `0x04140001`.

**String form** (`TSK_VERSION_STR` in `tsk/base/tsk_base.h`):

```
"4.15.0-develop"
```

Both macros are updated by `release-unix.pl`'s `update_hver()` function, which rewrites the file in place.

Sources: [tsk/base/tsk_base.h:43-47](), [release/release-unix.pl:181-237]()

---

## Files Updated at Release Time

`release-unix.pl` uses a read–rewrite pattern: it opens each file, processes it line by line with a regex, writes the updated content to a temporary file, then atomically replaces the original. Every function dies if the expected pattern is not found exactly the expected number of times, ensuring no silent version skew.

**Files and update functions:**

| File | Updated Field | Function in `release-unix.pl` |
|---|---|---|
| `configure.ac` | `AC_INIT([sleuthkit], [X.Y.Z])` | `update_configver()` |
| `tsk/base/tsk_base.h` | `TSK_VERSION_NUM`, `TSK_VERSION_STR` | `update_hver()` |
| `Makefile.am` | `version-info` (libtool ABI triple) | `update_libver()` |
| `packages/sleuthkit.spec` | `Version:` | `update_pkgver()` |
| `bindings/java/build.xml` | `<property name="VERSION" value="..."/>` | `update_buildxml()` |
| `debian/changelog` | package header line | `update_debian_changelog()` |
| `debian/sleuthkit-java.install` | JAR filenames (two entries) | `update_debian_install()` |
| `tsk/docs/Doxyfile` | `PROJECT_NUMBER`, `HTML_OUTPUT` | `update_doxygen_c()` |
| `bindings/java/doxygen/Doxyfile` | `PROJECT_NUMBER`, `HTML_OUTPUT` | `update_doxygen_java()` |
| `case-uco/java/nbproject/project.properties` | `file.reference.sleuthkit-X.Y.Z.jar` | `update_caseuco_project()` |

Sources: [release/release-unix.pl:152-598](), [configure.ac:6](), [tsk/base/tsk_base.h:43-47](), [bindings/java/build.xml:14](), [tsk/docs/Doxyfile:36](), [bindings/java/doxygen/Doxyfile:42](), [packages/sleuthkit.spec:2](), [debian/changelog:1](), [debian/sleuthkit-java.install:1-3](), [case-uco/java/nbproject/project.properties:38-47]()

---

## Unix Release Workflow (`release-unix.pl`)

**Release workflow — `release-unix.pl`:**

```mermaid
flowchart TD
    A["Start: release-unix.pl VERSION"] --> B["verify_precheckin()\nCheck git status -s and push status"]
    B --> C["clone_repo()\ngit clone + git checkout BRANCH into release/clone/"]
    C --> D["update_configver()\nconfigure.ac: AC_INIT version"]
    D --> E["update_hver()\ntsk/base/tsk_base.h: TSK_VERSION_NUM + TSK_VERSION_STR"]
    E --> F["update_libver()\nMakefile.am: version-info triple (interactive)"]
    F --> G["update_pkgver()\npackages/sleuthkit.spec: Version:"]
    G --> H["update_buildxml()\nbindings/java/build.xml: VERSION property"]
    H --> I["update_debian_changelog()\ndebian/changelog: header line"]
    I --> J["update_debian_install()\ndebian/sleuthkit-java.install: JAR paths"]
    J --> K["update_doxygen_c()\ntsk/docs/Doxyfile: PROJECT_NUMBER + HTML_OUTPUT"]
    K --> L["update_doxygen_java()\nbindings/java/doxygen/Doxyfile: PROJECT_NUMBER + HTML_OUTPUT"]
    L --> M["update_caseuco_project()\ncase-uco/java/nbproject/project.properties: sleuthkit JAR ref"]
    M --> N["bootstrap()\n./bootstrap + ./configure"]
    N --> O["checkin_vers()\ngit commit -a + git push origin BRANCH"]
    O --> P{Tag and release?}
    P -- yes --> Q["tag_dir()\ngit tag -s sleuthkit-VERSION + git push origin tag"]
    Q --> R["make_tar()\nmake dist -> sleuthkit-VERSION.tar.gz"]
    R --> S["verify_tar()\nExtract to /tmp, run configure+make+tests+ant"]
    S --> T["copy_tar()\nCopy tarball to release/ directory"]
    P -- no --> U["Exit (version bump only)"]
```

Sources: [release/release-unix.pl:736-829]()

### Library ABI Versioning (`update_libver`)

The `update_libver()` function is interactive. It shows the git log for `Makefile.am` and prompts the user to enter the previous `version-info` triple (`current:revision:age`) and answer yes/no questions about API changes. The rules follow the libtool versioning convention:

| Change type | Action |
|---|---|
| Interface removed or changed | `current++`, `revision=0`, `age=0` |
| Interface added (backwards-compatible) | `current++`, `revision=0`, `age++` |
| Implementation change only | `revision++` |

In CI mode (`release-unix.pl ci`), `update_libver()` returns immediately without prompting.

Sources: [release/release-unix.pl:276-384]()

### Tarball Verification (`verify_tar`)

After `make dist` produces the tarball, `verify_tar()` performs a full end-to-end build check:

1. Copies tarball to `/tmp` and extracts it.
2. Runs `diff -r` between the clone directory and the extracted directory to check for missing files (ignoring `.git`, build artifacts, etc.).
3. Runs `./configure && make` inside the extracted directory and checks that `tools/fstools/fls` was built.
4. Runs `make check` inside `tests/`.
5. Runs `ant` in `bindings/java/` and checks for `dist/sleuthkit-*.jar`.
6. Runs `ant` in `case-uco/java/` and checks for `dist/sleuthkit-caseuco-*.jar`.

Sources: [release/release-unix.pl:643-722]()

---

## Windows Release Workflow (`release-win.pl`)

The Windows script is designed to run after the Unix script has already created and pushed the Git tag. It requires Cygwin with `git` and `zip`, and the correct MSBuild for Visual Studio must be on `PATH`. Helper batch files `release/VS2015_cygwin.bat` and `release/VS2019_cygwin.bat` launch a Cygwin shell with the appropriate Visual Studio environment variables set.

**Release workflow — `release-win.pl`:**

```mermaid
flowchart TD
    A["Start: release-win.pl VERSION"] --> B["update_code()\ngit pull, verify tag exists\ngit checkout sleuthkit-VERSION\nParse VER from configure.ac AC_INIT"]
    B --> C["build_core()\ncd win32/\nnuget restore tsk-win.sln\nmsbuild.exe tsk-win.sln /p:Configuration=Release /p:platform=Win32"]
    C --> D{Build errors?}
    D -- "BuildErrors.txt non-empty" --> E["Die: check win32/BuildErrors.txt"]
    D -- "mmls.exe + fls.exe + hfind.exe present" --> F["package_core()\nCreate sleuthkit-VERSION-win32/ directory tree"]
    F --> G["Copy win32/Release/*.exe -> bin/\nCopy win32/Release/*.dll -> bin/\nCopy win32/Release/*.lib -> lib/"]
    G --> H["Generate bin/mactime.pl from tools/timeline/mactime.base"]
    H --> I["Copy README.md, NEWS.txt, licenses/"]
    I --> J["zip -r sleuthkit-VERSION-win32.zip sleuthkit-VERSION-win32/"]
    J --> K["Output: release/sleuthkit-VERSION-win32.zip"]
```

Sources: [release/release-win.pl:90-234]()

### Windows Output Structure

```
sleuthkit-X.Y.Z-win32/
├── bin/
│   ├── *.exe          (fls, mmls, hfind, etc.)
│   ├── *.dll          (libtsk and dependencies)
│   └── mactime.pl     (generated from mactime.base)
├── lib/
│   └── *.lib          (import libraries)
├── licenses/
│   ├── cpl1.0.txt
│   └── IBM-LICENSE
├── README.txt
├── README-win32.txt
└── NEWS.txt
```

Sources: [release/release-win.pl:177-225]()

---

## Version Propagation Map

This diagram maps the version update functions directly to the source files they modify, grouped by artifact type.

**Version propagation from `release-unix.pl` to source files:**

```mermaid
graph LR
    Script["release-unix.pl"]

    Script --> update_configver["update_configver()"]
    Script --> update_hver["update_hver()"]
    Script --> update_libver["update_libver()"]
    Script --> update_pkgver["update_pkgver()"]
    Script --> update_buildxml["update_buildxml()"]
    Script --> update_debian_changelog["update_debian_changelog()"]
    Script --> update_debian_install["update_debian_install()"]
    Script --> update_doxygen_c["update_doxygen_c()"]
    Script --> update_doxygen_java["update_doxygen_java()"]
    Script --> update_caseuco["update_caseuco_project()"]

    update_configver --> configac["configure.ac\nAC_INIT([sleuthkit],[VER])"]
    update_hver --> tsk_base_h["tsk/base/tsk_base.h\nTSK_VERSION_NUM\nTSK_VERSION_STR"]
    update_libver --> makefile_am["Makefile.am\ntsk_libtsk...version-info C:R:A"]
    update_pkgver --> spec["packages/sleuthkit.spec\nVersion: X.Y.Z"]
    update_buildxml --> build_xml["bindings/java/build.xml\nVERSION property"]
    update_debian_changelog --> deb_chg["debian/changelog\npackage header"]
    update_debian_install --> deb_install["debian/sleuthkit-java.install\nJAR filenames"]
    update_doxygen_c --> doxyfile_c["tsk/docs/Doxyfile\nPROJECT_NUMBER + HTML_OUTPUT"]
    update_doxygen_java --> doxyfile_java["bindings/java/doxygen/Doxyfile\nPROJECT_NUMBER + HTML_OUTPUT"]
    update_caseuco --> proj_props["case-uco/java/nbproject/project.properties\nfile.reference.sleuthkit-VER.jar"]
```

Sources: [release/release-unix.pl:152-598]()

---

## Version String Encoding Detail

The `update_hver()` function encodes the version number into `TSK_VERSION_NUM` by zero-padding each component to two hex digits:

| Version | `TSK_VERSION_NUM` |
|---|---|
| `4.14.0` (release) | `0x041400ff` |
| `4.14.0b1` (beta 1) | `0x04140001` |
| `4.15.0` (release) | `0x041500ff` |

The format check rejects any component over 99. The script matches the `TSK_VERSION_STR` line only if it starts with a digit (i.e., not a development string like `"4.15.0-develop"`), ensuring the pattern `^#define\s+TSK_VERSION_STR\s+\"\d` is used as the trigger.

Sources: [release/release-unix.pl:181-237](), [tsk/base/tsk_base.h:33-47]()

---

## Running the Release Scripts

### Unix Release

```
cd release/
perl release-unix.pl 4.15.0
```

The script must be run from the `release/` directory. It detects the current git branch automatically. Passing `ci` instead of a version number runs in CI/testing mode with no commits, no tags, and a synthetic version of `0.0.0`.

### Windows Release

Prerequisites:
- Cygwin with `git`, `zip`, `perl`
- Visual Studio MSBuild on `PATH` (use `release/VS2019_cygwin.bat` to set this up)
- NuGet CLI on `PATH`

```
cd release/
perl release-win.pl 4.15.0
```

Or for testing without checking out a tag:

```
perl release-win.pl no-tag
```

Sources: [release/release-unix.pl:736-757](), [release/release-win.pl:26-44](), [release/VS2019_cygwin.bat:1-10](), [release/VS2015_cygwin.bat:1-10]()

---

## Relationship to Other Build Files

The `bindings/java/build.xml` `VERSION` property (updated by `update_buildxml`) determines the output JAR filename `dist/sleuthkit-${VERSION}.jar`. The `debian/sleuthkit-java.install` file references this filename path directly when deploying via Debian packaging. Both must stay in sync, which is why `release-unix.pl` updates them in the same run.

The `case-uco/java/nbproject/project.properties` file references the Java bindings JAR as a library dependency (`file.reference.sleuthkit-X.Y.Z.jar`), so it also must be updated to match.

Sources: [bindings/java/build.xml:14,150](), [debian/sleuthkit-java.install:1-3](), [case-uco/java/nbproject/project.properties:38-47](), [release/release-unix.pl:386-598]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [bindings/java/test/org/sleuthkit/datamodel/BottomUpTest.java](bindings/java/test/org/sleuthkit/datamodel/BottomUpTest.java)
- [bindings/java/test/org/sleuthkit/datamodel/CPPtoJavaCompare.java](bindings/java/test/org/sleuthkit/datamodel/CPPtoJavaCompare.java)
- [bindings/java/test/org/sleuthkit/datamodel/CrossCompare.java](bindings/java/test/org/sleuthkit/datamodel/CrossCompare.java)
- [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java](bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java)
- [bindings/java/test/org/sleuthkit/datamodel/ImgTraverser.java](bindings/java/test/org/sleuthkit/datamodel/ImgTraverser.java)
- [bindings/java/test/org/sleuthkit/datamodel/SequentialTraversal.java](bindings/java/test/org/sleuthkit/datamodel/SequentialTraversal.java)
- [bindings/java/test/org/sleuthkit/datamodel/TopDownTraversal.java](bindings/java/test/org/sleuthkit/datamodel/TopDownTraversal.java)
- [test/tsk/fs/test_fatfs.cpp](test/tsk/fs/test_fatfs.cpp)
- [test/tsk/fs/test_ntfs.cpp](test/tsk/fs/test_ntfs.cpp)
- [test/tsk/hashdb/test_idxonly.cpp](test/tsk/hashdb/test_idxonly.cpp)
- [test/tsk/hashdb/test_incase.cpp](test/tsk/hashdb/test_incase.cpp)
- [win32/libtsk/libtsk.vcxproj](win32/libtsk/libtsk.vcxproj)
- [win32/libtsk/libtsk.vcxproj.filters](win32/libtsk/libtsk.vcxproj.filters)

</details>



This page covers the test infrastructure for the Sleuth Kit C/C++ library and Java bindings: how tests are structured, what frameworks are used, what test data is required, and how to run or regenerate test baselines. For information about how the CI/CD pipelines execute these tests automatically, see [CI/CD Pipelines](#6.2).

---

## Overview

The repository uses two parallel test systems:

| Layer | Framework | Entry Point |
|---|---|---|
| C/C++ library | Catch2 (single-header) + shell scripts | `make check` |
| Java bindings | JUnit 4 + Ant | `make check-java` |

The C/C++ tests are registered with Automake's `check_PROGRAMS` and `TESTS` variables in [Makefile.am:748-735](). The Java tests are driven by Ant tasks in `bindings/java/` and invoked via the `check-java` Makefile target at [Makefile.am:922-923]().

---

## C/C++ Unit Tests

### Catch2 Test Runner

All C/C++ unit tests compile into a single binary called `test/catch_runner`, using the Catch2 single-header library at `vendors/catch.hpp`. The runner's main function is in [test/catch_runner.cpp]().

The source files contributing to `test/catch_runner` are listed in `test_catch_runner_SOURCES` at [Makefile.am:760-803](). They are organized by the subsystem they test:

**C/C++ Unit Test Source Files by Subsystem**

| Subsystem | Test Files |
|---|---|
| Base | `test/tsk/base/test_tsk_error.cpp` |
| Image formats | `test/tsk/img/test_img_io.cpp`, `test_img_open.cpp`, `test_raw.cpp`, `test_ewf.cpp`, `test_vhd.cpp`, `test_vmdk.cpp`, `test_qcow.cpp`, `test_aff4.cpp`, `test_mult_files.cpp`, `test_img_types.cpp` |
| File systems | `test/tsk/fs/test_fatfs.cpp`, `test_ntfs.cpp`, `test_ffs.cpp`, `test_fs_name.cpp`, `test_fs_types.cpp`, `test_fs_attr.cpp`, `test_fs_dir.cpp`, `test_fs_file.cpp`, `test_fs_io.cpp`, `test_fs_load.cpp`, `test_unix_misc.cpp`, `test_nofs_misc.cpp`, `test_dcalc_lib.cpp`, `test_dcat_lib.cpp`, `test_dls_lib.cpp`, `test_xfs_dent.cpp` |
| Hash databases | `test/tsk/hashdb/test_binsrch_index.cpp`, `test_hdb_base.cpp`, `test_idxonly.cpp`, `test_incase.cpp`, `test_hashkeeper.cpp`, `test_md5sum.cpp`, `test_sqlite_hdb.cpp`, `test_tsk_hashdb.cpp` |
| Utilities | `test/tsk/util/test_crypto.cpp` |
| CLI tools | `test/tools/test_cli_runner.cpp`, `test/tools/test_utils.cpp` |

Sources: [Makefile.am:758-803]()

**Catch2 runner compile-time organization**

```mermaid
flowchart TD
  R["test/catch_runner (binary)"]
  R --> FS["fs tests\ntest_fatfs.cpp\ntest_ntfs.cpp\ntest_ffs.cpp\n..."]
  R --> HDB["hashdb tests\ntest_binsrch_index.cpp\ntest_incase.cpp\ntest_md5sum.cpp\n..."]
  R --> IMG["img tests\ntest_raw.cpp\ntest_ewf.cpp\ntest_vhd.cpp\n..."]
  R --> BASE["base tests\ntest_tsk_error.cpp"]
  R --> UTIL["util tests\ntest_crypto.cpp"]
  R --> CLI["CLI tests\ntest_cli_runner.cpp\ntsk_tempfile.cpp"]
  R --> CATCH["vendors/catch.hpp"]
  R --> TSK["tsk/libtsk.la"]
```

Sources: [Makefile.am:758-803]()

### Test Data and the `SLEUTHKIT_TEST_DATA_DIR` Environment Variable

Some tests require real disk image files that are not committed to the repository. These tests read the path from the `SLEUTHKIT_TEST_DATA_DIR` environment variable and skip gracefully with a warning when it is unset. For example, [test/tsk/fs/test_fatfs.cpp:22-27]() shows:

```cpp
char* env = getenv("SLEUTHKIT_TEST_DATA_DIR");
if (env == nullptr) {
    WARN("SLEUTHKIT_TEST_DATA_DIR is not set — skipping test");
    return;
}
```

Small bundled test images live under `test/data/` and are listed in the `test_data` variable at [Makefile.am:650-680]().

### fiwalk Test Binary

A separate Catch2 binary, `test/fiwalk/fiwalk_test`, tests the fiwalk tool in isolation. Its sources are declared at [Makefile.am:805-809]().

### CLI Tool Integration Tests

`test/tools/tsk_cli_runner` is a standalone binary that runs CLI tool integration tests. It reads test definitions from `test/tools/cli_tests.txt` (listed in `EXTRA_DIST` at [Makefile.am:55]()). It links against `libtsk` and uses helper utilities in `test/tools/test_utils.cpp` and `test/tools/tsk_tempfile.cpp`.

### Shell Script Tests

Automake's `check_TESTS` variable at [Makefile.am:706-714]() lists shell scripts that run as part of `make check`:

| Script | What It Tests |
|---|---|
| `test/check_static.sh` | Static build artifacts |
| `test/img_dump/test_imgs.sh` | Image format read consistency |
| `test/legacy/run_fs_thread_test.sh` | Multi-threaded file system access |
| `test/test_libraries.sh` | Shared library loading |
| `test/tools/autotools/test_loaddb.sh` | `tsk_loaddb` CLI |
| `test/tools/fstools/test_fls.sh` | `fls` output vs. gold files |
| `test/tools/fstools/test_ils.sh` | `ils` output vs. gold files |
| `test/tools/vstools/test_mmls.sh` | `mmls` output vs. gold files |

Gold output files for the shell-based tool tests are committed to the repository under `test/tools/fstools/fls_output/`, `test/tools/fstools/ils_output/`, and `test/tools/vstools/mmls_output/`.

When E01 support is compiled in, two additional shell tests run ([Makefile.am:720-724]()):
- `test/img_dump/test_imgs_E01.sh`
- `test/tools/vstools/test_mmls_E01.sh`

### Legacy Tests (Not Automatically Executed)

The following programs are compiled as `check_PROGRAMS` but are **not** included in the `TESTS` list, as noted at [Makefile.am:747]():

| Binary | Source |
|---|---|
| `test/legacy/fs_attrlist_apis` | `test/legacy/fs_attrlist_apis.cpp` |
| `test/legacy/fs_fname_apis` | `test/legacy/fs_fname_apis.cpp` |
| `test/legacy/fs_thread_test` | `test/legacy/fs_thread_test.cpp` |
| `test/legacy/read_apis` | `test/legacy/read_apis.cpp` |

They must be run manually from the build directory.

### Running C/C++ Tests

```
# Run all registered tests
make check

# Run with verbose output
make check VERBOSE=1

# Show full build commands and test output
make V=1 check VERBOSE=1
```

---

## Java JUnit Test Suite

### Suite Structure

The Java tests live in `bindings/java/test/org/sleuthkit/datamodel/` and are run via `make check-java` which invokes `ant test` inside `bindings/java/` ([Makefile.am:922-923]()).

The top-level coordinator is `DataModelTestSuite`, annotated with `@RunWith(Suite.class)` and `@Suite.SuiteClasses`. The currently active tests (not requiring external disk images) are declared at [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java:45-59]():

| Test Class | What It Tests |
|---|---|
| `CommunicationsManagerTest` | Account/relationship management |
| `CaseDbSchemaVersionNumberTest` | Database schema version tracking |
| `AttributeTest` | Blackboard attribute operations |
| `ArtifactTest` | Blackboard artifact operations |
| `OsAccountTest` | OS account management |
| `TimelineEventTypesTest` | Timeline event type hierarchy |

The image-dependent traversal tests are commented out in the suite class but can be re-enabled when disk images are available:

| Test Class | What It Tests | Requires |
|---|---|---|
| `TopDownTraversal` | Top-down DFS traversal vs. gold | `nps-2009-canon2-gen6`, `ntfs1-gen`, `small2` |
| `SequentialTraversal` | Sequential `getContentById()` vs. gold | Same images |
| `CrossCompare` | Sorted sequential == sorted top-down | Results from both above |
| `BottomUpTest` | `getParent()` chain == top-down path | Leaf file from `TopDownTraversal` |
| `CPPtoJavaCompare` | Java output == `tsk_gettimes` output | Same images + `tsk_gettimes` binary |

Sources: [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java:44-59]()

### Java Test Class Hierarchy

```mermaid
classDiagram
  class ImgTraverser {
    +List~String~ imagePaths
    +String outputFilePath
    +String goldFilePath
    +String testName
    +basicTest() List~Boolean~
    +traverse(SleuthkitCase, String) OutputStreamWriter
  }
  class TopDownTraversal {
    +testName = "_TD"
    +testTopDownDiff()
    +traverse(SleuthkitCase, String) OutputStreamWriter
    -topDownDF(List~Content~, List~Long~, Appendable, Appendable)
  }
  class SequentialTraversal {
    +testName = "_Seq"
    +testSequentialDiff()
    +traverse(SleuthkitCase, String) OutputStreamWriter
  }
  class CPPtoJavaCompare {
    +testName = "_CPP"
    +testCppToJavaDiff()
    +traverse(SleuthkitCase, String) OutputStreamWriter
    -runTskGetTimes(String, List~String~)
  }
  class CrossCompare {
    +testCrossCompareDiff()
  }
  class BottomUpTest {
    +testBottomUpDiff()
  }
  class DataModelTestSuite {
    +createOutput(String, String, List~String~, ImgTraverser)
    +comparecontent(String, String) boolean
    +runSort(String)
    +main(String[])
  }

  ImgTraverser <|-- TopDownTraversal
  ImgTraverser <|-- SequentialTraversal
  ImgTraverser <|-- CPPtoJavaCompare
  DataModelTestSuite ..> ImgTraverser
  DataModelTestSuite ..> TopDownTraversal
  DataModelTestSuite ..> SequentialTraversal
  CrossCompare ..> DataModelTestSuite
  BottomUpTest ..> DataModelTestSuite
```

Sources: [bindings/java/test/org/sleuthkit/datamodel/ImgTraverser.java](), [bindings/java/test/org/sleuthkit/datamodel/TopDownTraversal.java](), [bindings/java/test/org/sleuthkit/datamodel/SequentialTraversal.java](), [bindings/java/test/org/sleuthkit/datamodel/CPPtoJavaCompare.java](), [bindings/java/test/org/sleuthkit/datamodel/BottomUpTest.java](), [bindings/java/test/org/sleuthkit/datamodel/CrossCompare.java]()

### Directory Layout for Java Tests

| Path | Purpose |
|---|---|
| `bindings/java/test/input/` (configurable via `inpt` property) | Disk image files used as input |
| `bindings/java/test/output/gold/` (configurable via `gold` property) | Gold standard text files |
| `bindings/java/test/output/results/` (configurable via `rslt` property) | Current test run output |

The directory paths are read from Java system properties in `DataModelTestSuite`:

```
inpt  -> test/Input         (disk images)
gold  -> test/output/gold   (gold standards)
rslt  -> test/output/results (current results)
```

Sources: [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java:63-66]()

---

## Gold Standard Comparison Methodology

The image-dependent Java tests follow a generate-then-compare pattern.

**Gold standard test flow**

```mermaid
flowchart TD
  subgraph "Gold Generation (main method)"
    A["DataModelTestSuite.main()"] --> B["getImagePaths() - scan input dir"]
    B --> C["getTestsToRebuild() - TopDownTraversal, SequentialTraversal"]
    C --> D["createOutput() for each image+test combo"]
    D --> E["SleuthkitCase.newCase() - create SQLite DB"]
    E --> F["AddImageProcess.run() - ingest image"]
    F --> G["testType.traverse() - dump DB to text file"]
    G --> H["runSort() - save _SRT.txt sorted copy"]
    H --> I["Save to gold/ directory"]
  end

  subgraph "Test Run (basicTest)"
    J["ImgTraverser.basicTest()"] --> K["createOutput() to results/ dir"]
    K --> L["comparecontent(goldFilePath, outputFilePath)"]
    L --> M["comparecontent(goldExceptionsPath, outputExceptionsPath)"]
    M --> N["JUnit assertEquals passes/fails"]
  end
```

Sources: [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java:96-160](), [bindings/java/test/org/sleuthkit/datamodel/ImgTraverser.java:45-67]()

### How Each Traversal Type Generates Output

**`TopDownTraversal`** ([bindings/java/test/org/sleuthkit/datamodel/TopDownTraversal.java:96-122]()):
- Calls `sk.getRootObjects()`, then recursively calls `getChildren()` depth-first.
- For each `AbstractContent`, appends `toString(false)` (path fields scrubbed).
- For `File` objects, appends an MD5 hash via `DataModelTestSuite.hashContent()`.
- As a side effect, writes a "leaf file" (`_BU.txt`) listing each leaf node's full parent ID chain. This file is consumed by `BottomUpTest`.

**`SequentialTraversal`** ([bindings/java/test/org/sleuthkit/datamodel/SequentialTraversal.java:93-121]()):
- Iterates `sk.getContentById(x)` starting at `x=1` until `null` is returned.
- Appends the same `toString(false)` and MD5 hash per object.

**`BottomUpTest`** ([bindings/java/test/org/sleuthkit/datamodel/BottomUpTest.java:72-122]()):
- Reads the `_BU.txt` leaf file produced by `TopDownTraversal`.
- For each leaf, calls `getParent()` repeatedly and asserts each parent ID matches the stored sequence.
- Does not use gold standard files; validates internal consistency.

**`CrossCompare`** ([bindings/java/test/org/sleuthkit/datamodel/CrossCompare.java:67-76]()):
- Reads the sorted output files (`_Seq_SRT.txt` and `_TD_SRT.txt`) produced by the two traversals.
- Compares them line-by-line using `comparecontent()`. No gold files are needed.

**`CPPtoJavaCompare`** ([bindings/java/test/org/sleuthkit/datamodel/CPPtoJavaCompare.java:74-101]()):
- Runs the compiled `tsk_gettimes` binary on the same image to generate a body file.
- Converts Java `FsContent` objects to the same body file format.
- Sorts both outputs and compares the sorted files.

### File Naming Conventions

| Suffix | Description |
|---|---|
| `_TD.txt` | `TopDownTraversal` output |
| `_Seq.txt` | `SequentialTraversal` output |
| `_CPP.txt` | `CPPtoJavaCompare` C++ output (used as gold) |
| `_BU.txt` | Leaf file written by `TopDownTraversal` for `BottomUpTest` |
| `_SRT.txt` | Sorted copy of the corresponding `.txt` file |
| `_Exc.txt` | Exception log for the corresponding `.txt` file |

Sources: [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java:67-73]()

---

## Regenerating Gold Standards

Gold standards for the Java traversal tests are regenerated by running `DataModelTestSuite.main()` directly (not as a JUnit test). The method at [bindings/java/test/org/sleuthkit/datamodel/DataModelTestSuite.java:388-427]() performs the following steps:

1. Verifies `libtsk` is installed (on Unix/macOS).
2. Clears old exception files from the gold directory.
3. Calls `getTestsToRebuild()` which returns `SequentialTraversal` and `TopDownTraversal` instances.
4. For each image in the input directory, calls `createOutput()` with the gold directory as the destination.

Gold standards for the CLI shell tests (fls, ils, mmls) are stored as flat text files in `test/tools/fstools/fls_output/`, `test/tools/fstools/ils_output/`, and `test/tools/vstools/mmls_output/` and must be updated manually when intentional output changes are made.

---

## Running the Tests

### C/C++ Tests

```bash
# Standard test run
make check

# With verbose test output
make check VERBOSE=1

# Run only the catch_runner tests directly
./test/catch_runner

# Run a specific Catch2 test by tag or name
./test/catch_runner "[ntfs]"
./test/catch_runner "test fatfs_open works as expected"

# Provide external test images
export SLEUTHKIT_TEST_DATA_DIR=/path/to/test/images
make check
```

### Java Tests

```bash
# Build the JAR and run the Java test suite
make check-java

# Equivalent direct Ant invocation (from bindings/java/)
ant test

# Override input/gold/results directories
ant test -Dinpt=/path/to/images -Dgold=/path/to/gold -Drslt=/path/to/results
```

Sources: [Makefile.am:1-8](), [Makefile.am:922-923]()

---

## Code Coverage

The repository uses Codecov for coverage tracking, configured in [.codecov.yml](). Coverage is collected during the `code-coverage.yml` GitHub Actions workflow (see [CI/CD Pipelines](#6.2)). The `m4/` and `vendors/` directories are excluded from coverage reports. Coverage range thresholds are set to 40–60% at [.codecov.yml:4-6]().

`CLEANFILES` in [Makefile.am:17]() includes `*.gcov` to remove gcov coverage data on `make clean`.