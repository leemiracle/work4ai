<!-- source: DeepWiki mcp.deepwiki.com · repo sleuthkit/sleuthkit · page 2 System Architecture · fetched 2026-11-19 -->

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

