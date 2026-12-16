# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [apfsfuse/ApfsFuse.cpp](apfsfuse/ApfsFuse.cpp)

</details>



This document provides a comprehensive overview of the apfs-fuse project, a read-only implementation of Apple File System (APFS) for FUSE (Filesystem in Userspace). The project enables mounting and accessing APFS volumes on Linux and other platforms, with support for encrypted volumes, compression, and various disk image formats.

For detailed information about building and installation, see [Getting Started](#1.1). For information about the individual applications and debugging tools, see [Applications](#3). For details about the underlying APFS implementation, see [Core Architecture](#2).

## Project Purpose and Capabilities

The apfs-fuse project serves as both a practical FUSE driver and a comprehensive APFS analysis toolkit. It provides:

**Primary FUSE Driver**: The `apfs-fuse` executable enables mounting APFS containers and volumes as read-only filesystems, supporting features like transparent decompression, extended attributes, and encrypted volume access.

**Analysis and Debugging Tools**: Multiple utilities (`apfs-dump`, `apfs-dump-quick`, `apfsutil`) provide detailed inspection capabilities for APFS structures, useful for forensics, debugging, and reverse engineering.

**Cross-Platform Device Support**: Abstracted device interface supporting physical drives, disk images (DMG, VDI), sparse images, and fusion drives across Linux, macOS, and Windows platforms.

Sources: [README.md:1-25](), [apfsfuse/ApfsFuse.cpp:1-25](), [CMakeLists.txt:1-15]()

## System Architecture Overview

The following diagram illustrates the high-level architecture and component relationships:

```mermaid
graph TB
    subgraph "Applications"
        FUSE["apfs-fuse<br/>FUSE Driver"]
        DUMP["apfs-dump<br/>Structure Analysis"]
        QUICK["apfs-dump-quick<br/>Fast Analysis"]
        UTIL["apfsutil<br/>Container Inspector"]
    end
    
    subgraph "APFS Core Library"
        CONTAINER["ApfsContainer<br/>Container Management"]
        VOLUME["ApfsVolume<br/>Volume Operations"]
        DIR["ApfsDir<br/>File/Directory Ops"]
        BTREE["BTree<br/>Generic B-tree Engine"]
        KEYMGR["KeyMgmt<br/>Encryption/Keys"]
        OMAP["ApfsNodeMapperBTree<br/>Object Mapping"]
    end
    
    subgraph "Utilities & Support"
        DECMPFS["Decmpfs<br/>File Decompression"]
        CRYPTO["crypto<br/>AES, SHA, DES"]
        UTIL_LIB["Util<br/>Core Utilities"]
        DUMPER["BlockDumper<br/>Structure Analysis"]
    end
    
    subgraph "Device Abstraction"
        DEVICE["Device Interface"]
        GPT["GptPartitionMap<br/>Partition Detection"]
        DEVLINUX["DeviceLinux"]
        DEVMAC["DeviceMac"]
        DEVDMG["DeviceDMG"]
        DEVSPARSE["DeviceSparseImage"]
    end
    
    FUSE --> CONTAINER
    DUMP --> CONTAINER
    QUICK --> CONTAINER
    UTIL --> CONTAINER
    
    CONTAINER --> VOLUME
    CONTAINER --> KEYMGR
    VOLUME --> DIR
    VOLUME --> OMAP
    DIR --> BTREE
    OMAP --> BTREE
    
    VOLUME --> DECMPFS
    KEYMGR --> CRYPTO
    CONTAINER --> UTIL_LIB
    DUMP --> DUMPER
    QUICK --> DUMPER
    
    CONTAINER --> DEVICE
    DEVICE --> GPT
    DEVICE --> DEVLINUX
    DEVICE --> DEVMAC
    DEVICE --> DEVDMG
    DEVICE --> DEVSPARSE
```

Sources: [CMakeLists.txt:58-108](), [apfsfuse/ApfsFuse.cpp:46-52]()

## Application Layer Components

This diagram shows the specific executable applications and their primary code entry points:

```mermaid
graph TD
    subgraph "Executable Applications"
        FUSEMAIN["apfs-fuse<br/>main()"]
        DUMPMAIN["apfs-dump<br/>main()"]
        QUICKMAIN["apfs-dump-quick<br/>main()"]
        UTILMAIN["apfsutil<br/>main()"]
    end
    
    subgraph "FUSE Operations"
        FUSEOPS["fuse_lowlevel_ops<br/>struct"]
        GETATTR["apfs_getattr()"]
        LOOKUP["apfs_lookup()"]
        OPEN["apfs_open()"]
        READ["apfs_read()"]
        READDIR["apfs_readdir()"]
        GETXATTR["apfs_getxattr()"]
    end
    
    subgraph "Core APFS Classes"
        APFSCONTAINER["ApfsContainer"]
        APFSVOLUME["ApfsVolume"] 
        APFSDIR["ApfsDir"]
        BLOCKDUMPER["BlockDumper"]
    end
    
    subgraph "Global State"
        GDISKMAIN["g_disk_main"]
        GCONTAINER["g_container"]
        GVOLUME["g_volume"]
        GVOLID["g_vol_id"]
    end
    
    FUSEMAIN --> FUSEOPS
    FUSEOPS --> GETATTR
    FUSEOPS --> LOOKUP
    FUSEOPS --> OPEN
    FUSEOPS --> READ
    FUSEOPS --> READDIR
    FUSEOPS --> GETXATTR
    
    GETATTR --> APFSDIR
    LOOKUP --> APFSDIR
    READ --> APFSDIR
    
    FUSEMAIN --> GDISKMAIN
    FUSEMAIN --> GCONTAINER
    FUSEMAIN --> GVOLUME
    
    DUMPMAIN --> BLOCKDUMPER
    QUICKMAIN --> BLOCKDUMPER
    UTILMAIN --> APFSCONTAINER
    
    GCONTAINER --> APFSCONTAINER
    GVOLUME --> APFSVOLUME
```

Sources: [apfsfuse/ApfsFuse.cpp:64-78](), [apfsfuse/ApfsFuse.cpp:713-963](), [apfsfuse/ApfsFuse.cpp:252-625]()

## Core APFS Implementation

The APFS implementation is structured around several key classes that mirror the on-disk APFS format:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ApfsContainer` | Container-level operations, manages devices and volumes | `Init()`, `GetVolume()`, `GetBlocksize()` |
| `ApfsVolume` | Volume-level operations, encryption, snapshots | Volume mounting, encryption handling |
| `ApfsDir` | File and directory operations | `GetInode()`, `ReadFile()`, `ListDirectory()`, `GetAttribute()` |
| `BTree` | Generic B-tree engine for APFS metadata | Tree traversal, key-value operations |
| `KeyMgmt` | Encryption key derivation and management | Key derivation, decryption operations |
| `ApfsNodeMapperBTree` | Object ID to physical address mapping | Object resolution and caching |

The system supports several advanced APFS features:

**Encryption Support**: Full software encryption including FileVault, with key derivation through PBKDF2 and AES-XTS encryption.

**Compression**: Transparent decompression of ZLib, LZVN, and LZFSE compressed files through the `Decmpfs` system.

**Multiple Device Types**: Support for fusion drives, disk images (DMG with compression/encryption), sparse images, and VirtualBox VDI files.

**Snapshot Access**: Ability to mount specific snapshots by XID (transaction identifier).

Sources: [ApfsLib/ApfsContainer.h](), [ApfsLib/ApfsVolume.h](), [ApfsLib/ApfsDir.h](), [ApfsLib/BTree.h](), [ApfsLib/KeyMgmt.h]()

## Device Abstraction Layer

The device abstraction enables cross-platform support and multiple image format handling:

```mermaid
graph TD
    subgraph "Device Factory"
        DEVICEOPEN["Device::OpenDevice()"]
        DETECT["File Extension Detection"]
    end
    
    subgraph "Device Implementations"
        DEVICELINUX["DeviceLinux<br/>Block devices, files"]
        DEVICEMAC["DeviceMac<br/>Block devices, ioctl"]
        DEVICEDMG["DeviceDMG<br/>Apple disk images"]
        DEVICESPARSE["DeviceSparseImage<br/>Sparse disk images"]
        DEVICEVDI["DeviceVDI<br/>VirtualBox images"]
    end
    
    subgraph "Storage Support"
        GPT["GptPartitionMap<br/>LoadAndVerify()<br/>FindFirstAPFSPartition()"]
        FUSION["Fusion Drive Support<br/>Main + Tier2 devices"]
    end
    
    DEVICEOPEN --> DETECT
    DETECT --> DEVICELINUX
    DETECT --> DEVICEMAC  
    DETECT --> DEVICEDMG
    DETECT --> DEVICESPARSE
    DETECT --> DEVICEVDI
    
    DEVICEOPEN --> GPT
    DEVICELINUX --> FUSION
    DEVICEMAC --> FUSION
```

The device layer automatically detects partition tables, handles multiple device configurations for fusion drives, and provides unified read operations across all supported formats.

Sources: [ApfsLib/Device.cpp](), [ApfsLib/DeviceLinux.cpp](), [ApfsLib/DeviceDMG.cpp](), [ApfsLib/GptPartitionMap.cpp](), [apfsfuse/ApfsFuse.cpp:818-891]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)

</details>



This document provides installation, building, and basic usage instructions for the apfs-fuse project. It covers the essential steps needed to compile the source code and mount APFS volumes using the FUSE driver.

For detailed information about the core APFS implementation architecture, see [Core Architecture](#2). For comprehensive documentation of debugging and analysis tools, see [Debugging Tools](#3.2).

## System Overview

The apfs-fuse project provides multiple executable applications built on a shared APFS library:

**Main Applications and Entry Points**
```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line Interface"]
        MOUNT["File System Mount Point"]
    end
    
    subgraph "Executable Applications"
        APFSFUSE["apfs-fuse<br/>Main FUSE Driver"]
        APFSUTIL["apfsutil<br/>Container Inspector"]
        APFSDUMP["apfs-dump<br/>Full Structure Analyzer"]
        APFSDUMPQ["apfs-dump-quick<br/>Quick Structure Analyzer"]
    end
    
    subgraph "Core Libraries"
        APFSLIB["libapfs<br/>Core APFS Implementation"]
        CRYPTOLIB["libcrypto<br/>Cryptographic Functions"]
        LZFSE["liblzfse<br/>Compression Support"]
    end
    
    subgraph "System Integration"
        FUSEKERNEL["FUSE Kernel Module"]
        VFS["Linux VFS Layer"]
    end
    
    CLI --> APFSFUSE
    CLI --> APFSUTIL
    CLI --> APFSDUMP
    CLI --> APFSDUMPQ
    
    APFSFUSE --> APFSLIB
    APFSUTIL --> APFSLIB
    APFSDUMP --> APFSLIB
    APFSDUMPQ --> APFSLIB
    
    APFSLIB --> CRYPTOLIB
    APFSLIB --> LZFSE
    
    APFSFUSE --> FUSEKERNEL
    FUSEKERNEL --> VFS
    VFS --> MOUNT
```

Sources: [README.md:1-215](), [CMakeLists.txt:111-143]()

## Prerequisites and Dependencies

### Required System Libraries

| Library | Purpose | Notes |
|---------|---------|-------|
| `FUSE 2.6+` | File system interface | FUSE 3.0+ required on 32-bit systems |
| `zlib` | Compression support | For transparent decompression |
| `bzip2` | Compression support | Additional compression format |
| `libattr` | Extended attributes | Linux distributions only |

### Development Tools

| Tool | Purpose |
|------|---------|
| `cmake` | Build system |
| `gcc-c++` or `clang++` | C++ compiler |
| `git` | Version control and submodule management |

**Installation Example (Ubuntu/Debian)**
```bash
sudo apt update
sudo apt install fuse libfuse3-dev bzip2 libbz2-dev cmake gcc-c++ git libattr1-dev zlib1g-dev
```

Sources: [README.md:26-43]()

## Building the Project

### Source Code Acquisition

**Clone Repository and Initialize Submodules**
```bash
git clone https://github.com/sgan81/apfs-fuse.git
cd apfs-fuse
git submodule init
git submodule update
```

The project includes Apple's `lzfse` library as a submodule for LZFSE compression support.

Sources: [README.md:45-52]()

### Build Configuration and Compilation

**Standard Build Process**
```bash
mkdir build
cd build
cmake ..
make
```

**Advanced Configuration Options**
```bash
ccmake .  # Interactive configuration
```

**Key Build Configuration**
```mermaid
graph LR
    subgraph "Build Options"
        USEFUSE3["USE_FUSE3<br/>(Default: ON)"]
        BUILDTYPE["CMAKE_BUILD_TYPE<br/>(Default: Release)"]
    end
    
    subgraph "Target Libraries"
        APFSLIB["libapfs"]
        CRYPTOLIB["libcrypto"]
        LZFSELIB["liblzfse"]
    end
    
    subgraph "Executables"
        APFSFUSE["apfs-fuse"]
        APFSUTIL["apfsutil"]
        APFSDUMP["apfs-dump"]
        APFSDUMPQ["apfs-dump-quick"]
    end
    
    USEFUSE3 --> APFSFUSE
    BUILDTYPE --> APFSLIB
    BUILDTYPE --> CRYPTOLIB
    BUILDTYPE --> LZFSELIB
    
    APFSLIB --> APFSFUSE
    APFSLIB --> APFSUTIL
    APFSLIB --> APFSDUMP
    APFSLIB --> APFSDUMPQ
    
    CRYPTOLIB --> APFSLIB
    LZFSELIB --> APFSLIB
```

**FUSE Version Selection**: Use `ccmake .` to change `USE_FUSE3` to `OFF` for FUSE 2.6 compatibility (not recommended for 32-bit systems).

Sources: [README.md:54-66](), [CMakeLists.txt:7-11](), [CMakeLists.txt:129-135]()

## Basic Usage

### Mounting APFS Volumes

**Simple Mount Command**
```bash
apfs-fuse <device> <mount-directory>
```

**Common Device Types**

| Device Type | Example | Notes |
|-------------|---------|-------|
| Block device | `/dev/sdb2` | Direct partition access |
| Disk image | `image.dmg` | Automatic DMG detection |
| Container file | `container.img` | Raw APFS container |

### Essential Command-Line Options

| Option | Purpose | Example |
|--------|---------|---------|
| `-v n` | Mount volume n | `-v 1` (mount second volume) |
| `-r key` | Encryption password/PRK | `-r mypassword` |
| `-d n` | Debug output level | `-d 3` (errors + info) |
| `-p n` | Use partition n | `-p 0` (first APFS partition) |
| `-s n` | Container offset | `-s 1048576` (offset in bytes) |

**Mount Options (`-o`)**

| Option | Purpose | Example |
|--------|---------|---------|
| `uid=n` | Override file UID | `uid=1000` |
| `gid=n` | Override file GID | `gid=1000` |
| `vol=n` | Volume selection | `vol=1` |
| `snap=xid` | Mount snapshot | `snap=123456` |
| `allow_other` | Allow other users | Required for root mounts |

Sources: [README.md:68-124]()

### Common Usage Scenarios

**Mounting Encrypted Volume**
```bash
apfs-fuse -r mypassword /dev/sdb2 /mnt/apfs
```

**Mounting DMG File**
```bash
apfs-fuse backup.dmg /mnt/apfs
```

**Mounting Specific Volume as User**
```bash
apfs-fuse -o uid=1000,gid=1000,allow_other -v 1 /dev/sdb2 /mnt/apfs
```

**Mounting Fusion Drive**
```bash
apfs-fuse -f /dev/sdb3 /dev/sdb2 /mnt/apfs
```

### Unmounting Volumes

**As Root**
```bash
umount <mount-directory>
```

**As User**
```bash
fusermount -u <mount-directory>
```

Sources: [README.md:128-137]()

## Debug Output Configuration

The debug system uses bitwise flags for selective output control:

**Debug Flag Values**
```mermaid
graph TD
    subgraph "Debug Flags"
        D1["Flag 1<br/>Error Information"]
        D2["Flag 2<br/>Generic Information"]
        D4["Flag 4<br/>Directory Operations"]
        D8["Flag 8<br/>Compression Info"]
        D16["Flag 16<br/>Cryptographic Operations<br/>(Shows Keys)"]
    end
    
    subgraph "Usage Examples"
        BASIC["apfs-fuse -d 1 device mount"]
        VERBOSE["apfs-fuse -d 7 device mount<br/>(1+2+4 = errors+info+dirs)"]
        CRYPTO["apfs-fuse -d 31 device mount<br/>(All flags enabled)"]
    end
    
    D1 --> BASIC
    D1 --> VERBOSE
    D2 --> VERBOSE
    D4 --> VERBOSE
    D1 --> CRYPTO
    D2 --> CRYPTO
    D4 --> CRYPTO
    D8 --> CRYPTO
    D16 --> CRYPTO
```

**Flag Combination**: Add flag values together for combined output (e.g., `-d 3` enables both error and generic information).

Sources: [README.md:98-106]()

## Quick Verification

After successful build, verify the installation:

**Check Executable Creation**
```bash
ls -la build/apfs-fuse
ls -la build/apfsutil
ls -la build/apfs-dump-quick
```

**Test Container Information**
```bash
./build/apfsutil /dev/your_device
```

**Basic Mount Test**
```bash
mkdir /tmp/test-mount
./build/apfs-fuse -d 1 /dev/your_device /tmp/test-mount
```

For advanced debugging and analysis techniques, see [Debugging & Analysis](#6.2).

Sources: [README.md:211-215](), [CMakeLists.txt:137-143]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)

</details>



This document provides an overview of the apfs-fuse codebase organization, including its modular architecture, core libraries, executable applications, and supporting components. The project is structured as a layered system with a core APFS library, platform-specific device abstractions, cryptographic support, and multiple applications built on top.

For detailed information about specific components, see [Core Architecture](#2) for the APFS implementation details and [Applications](#3) for documentation of the executable tools.

## Project Organization

The apfs-fuse project is organized into distinct modules, each serving a specific purpose in the overall APFS implementation. The codebase follows a layered architecture with clear separation between core functionality, platform abstraction, and application interfaces.

### High-Level Module Structure

```mermaid
graph TD
    subgraph "Applications"
        APFSFUSE["apfs-fuse<br/>FUSE Driver"]
        APFSDUMP["apfs-dump<br/>Full Analysis Tool"]
        DUMPQUICK["apfs-dump-quick<br/>Quick Analysis Tool"] 
        APFSUTIL["apfsutil<br/>Container Inspector"]
    end
    
    subgraph "Core APFS Library (libapfs)"
        CONTAINER["ApfsContainer"]
        VOLUME["ApfsVolume"]
        DIR["ApfsDir"]
        BTREE["BTree"]
        KEYMGMT["KeyMgmt"]
        OMAP["ApfsNodeMapperBTree"]
        DUMPER["BlockDumper"]
    end
    
    subgraph "Device Abstraction"
        DEVICE["Device"]
        DEVLINUX["DeviceLinux"]
        DEVMAC["DeviceMac"]
        DEVWIN["DeviceWin*"]
        DEVDMG["DeviceDMG"]
        DEVSPARSE["DeviceSparseImage"]
        GPT["GptPartitionMap"]
    end
    
    subgraph "Utility Libraries"
        UTIL["Util"]
        DECMPFS["Decmpfs"]
        UNICODE["Unicode"]
        CRC32["Crc32"]
    end
    
    subgraph "Cryptographic Library (libcrypto)"
        AES["AES/AesXts"]
        SHA["SHA1/SHA256"]
        DES["DES/TripleDes"]
        CRYPTO["Crypto"]
    end
    
    subgraph "Third-Party Libraries"
        LZFSE["lzfse"]
        ZLIB["zlib"]
        BZIP2["bzip2"]
    end
    
    APFSFUSE --> CONTAINER
    APFSDUMP --> CONTAINER
    DUMPQUICK --> CONTAINER
    APFSUTIL --> CONTAINER
    
    CONTAINER --> VOLUME
    CONTAINER --> KEYMGMT
    CONTAINER --> DEVICE
    VOLUME --> DIR
    VOLUME --> BTREE
    VOLUME --> OMAP
    DIR --> BTREE
    DIR --> DECMPFS
    DUMPER --> CONTAINER
    
    DEVICE --> DEVLINUX
    DEVICE --> DEVMAC
    DEVICE --> DEVWIN
    DEVICE --> DEVDMG
    DEVICE --> DEVSPARSE
    DEVICE --> GPT
    
    CONTAINER --> UTIL
    VOLUME --> UTIL
    DIR --> UTIL
    BTREE --> UTIL
    DECMPFS --> UTIL
    
    KEYMGMT --> AES
    KEYMGMT --> SHA
    KEYMGMT --> CRYPTO
    
    DECMPFS --> LZFSE
    DECMPFS --> ZLIB
    DECMPFS --> BZIP2
```

**Sources:** [CMakeLists.txt:1-143]()

## Core Library Structure

The main APFS implementation is contained in the `apfs` library, which provides all the core functionality for reading APFS containers and volumes.

### ApfsLib Directory Structure

```mermaid
graph LR
    subgraph "Container Management"  
        AC["ApfsContainer<br/>Container.cpp/h"]
        CPM["CheckPointMap<br/>CheckPointMap.cpp/h"]
    end
    
    subgraph "Volume & File System"
        AV["ApfsVolume<br/>Volume.cpp/h"] 
        AD["ApfsDir<br/>Dir.cpp/h"]
        BT["BTree<br/>BTree.cpp/h"]
        ANM["ApfsNodeMapper<br/>NodeMapper.cpp/h"]
        ANMBT["ApfsNodeMapperBTree<br/>NodeMapperBTree.cpp/h"]
    end
    
    subgraph "File Processing"
        DEC["Decmpfs<br/>Decmpfs.cpp/h"]
        UTIL["Util<br/>Util.cpp/h"]
        UNI["Unicode<br/>Unicode.cpp/h"]
    end
    
    subgraph "Device Abstraction"
        DEV["Device<br/>Device.cpp/h"]
        DL["DeviceLinux<br/>DeviceLinux.cpp/h"]
        DM["DeviceMac<br/>DeviceMac.cpp/h"]
        DDM["DeviceDMG<br/>DeviceDMG.cpp/h"]
        DSI["DeviceSparseImage<br/>DeviceSparseImage.cpp/h"]
        GPT["GptPartitionMap<br/>GptPartitionMap.cpp/h"]
    end
    
    subgraph "Analysis & Debugging"
        BD["BlockDumper<br/>BlockDumper.cpp/h"]
        PL["PList<br/>PList.cpp/h"]
    end
    
    subgraph "Security"
        KM["KeyMgmt<br/>KeyMgmt.cpp/h"]
    end
    
    subgraph "Data Structures"
        DS["DiskStruct.h"]
        END["Endian.h"]
        GLB["Global.h"]
        CRC["Crc32.cpp/h"]
    end
```

**Sources:** [CMakeLists.txt:58-107]()

## Application Executables

The project builds four main executable applications, each serving different use cases for APFS access and analysis.

### Executable Components

| Executable | Source Location | Primary Purpose | Key Dependencies |
|------------|----------------|----------------|------------------|
| `apfs-fuse` | [apfsfuse/ApfsFuse.cpp]() | FUSE filesystem driver | libapfs, FUSE library |
| `apfs-dump` | [ApfsDump/Apfs.cpp](), [ApfsDump/Dumper.cpp]() | Comprehensive volume analysis | libapfs, BlockDumper |
| `apfs-dump-quick` | [ApfsDumpQuick/ApfsDumpQuick.cpp]() | Fast structure analysis | libapfs |
| `apfsutil` | [ApfsUtil/ApfsUtil.cpp]() | Container information tool | libapfs |

```mermaid
graph TD
    subgraph "FUSE Integration"
        AF["apfs-fuse<br/>ApfsFuse.cpp"]
        FUSELOWLEVEL["fuse_lowlevel_ops<br/>• apfs_getattr<br/>• apfs_lookup<br/>• apfs_read<br/>• apfs_readdir"]
    end
    
    subgraph "Analysis Tools"
        AD["apfs-dump<br/>Apfs.cpp"]
        DUMPER["Dumper<br/>Dumper.cpp/h"]
        ADQ["apfs-dump-quick<br/>ApfsDumpQuick.cpp"]
        AU["apfsutil<br/>ApfsUtil.cpp"]
    end
    
    subgraph "Core Library"
        APFSLIB["libapfs<br/>ApfsContainer<br/>ApfsVolume<br/>ApfsDir"]
    end
    
    AF --> FUSELOWLEVEL
    AF --> APFSLIB
    AD --> DUMPER
    AD --> APFSLIB
    ADQ --> APFSLIB
    AU --> APFSLIB
    DUMPER --> APFSLIB
```

**Sources:** [CMakeLists.txt:111-138]()

## Supporting Libraries

The project includes several supporting libraries that provide essential functionality for cryptography, compression, and low-level operations.

### Cryptographic Library

The `crypto` library provides cryptographic primitives required for APFS encryption support.

```mermaid
graph LR
    subgraph "Symmetric Encryption"
        AES["Aes<br/>Aes.cpp/h"]
        AESXTS["AesXts<br/>AesXts.cpp/h"]
        DES["Des<br/>Des.cpp/h"]
        TDES["TripleDes<br/>TripleDes.cpp/h"]
    end
    
    subgraph "Hash Functions"
        SHA1["Sha1<br/>Sha1.cpp/h"]
        SHA256["Sha256<br/>Sha256.cpp/h"]
    end
    
    subgraph "Key Management"
        CRYPTO["Crypto<br/>Crypto.cpp/h"]
        ASN1["Asn1Der<br/>Asn1Der.cpp/h"]
    end
```

**Sources:** [CMakeLists.txt:39-56]()

### Third-Party Dependencies

The project integrates several external libraries for compression and system integration:

| Library | Purpose | Integration Method | Source Location |
|---------|---------|-------------------|-----------------|
| **lzfse** | Apple LZFSE compression | Git submodule | [3rdparty/lzfse/src/]() |
| **zlib** | Standard deflate compression | System package | System-provided |
| **bzip2** | Bzip2 compression | System package | System-provided |
| **FUSE** | Filesystem in userspace | System package | System-provided |

```mermaid
graph TD
    subgraph "Compression Support"
        LZFSE["lzfse library<br/>lzfse_decode.c<br/>lzvn_decode_base.c"]
        ZLIB["zlib<br/>System Library"]
        BZIP2["bzip2<br/>System Library"]
    end
    
    subgraph "APFS Decompression"
        DECMPFS["Decmpfs<br/>Decmpfs.cpp"]
    end
    
    subgraph "Filesystem Interface"
        FUSE["FUSE Library<br/>fuse3/fuse2"]
        APFSFUSE["apfs-fuse<br/>ApfsFuse.cpp"]
    end
    
    DECMPFS --> LZFSE
    DECMPFS --> ZLIB
    DECMPFS --> BZIP2
    APFSFUSE --> FUSE
```

**Sources:** [CMakeLists.txt:22-37](), [CMakeLists.txt:108](), [CMakeLists.txt:129-134]()

## Build System Structure

The project uses CMake for cross-platform build management with configurable options for different FUSE versions and build types.

### Build Configuration

```mermaid
graph TD
    subgraph "Build Options"
        FUSE3["USE_FUSE3<br/>Default: ON"]
        BUILDTYPE["CMAKE_BUILD_TYPE<br/>Default: Release"]
        STANDARDS["C99 + C++11<br/>Standards"]
    end
    
    subgraph "Target Libraries"
        LZFSE_LIB["lzfse<br/>Static Library"]
        CRYPTO_LIB["crypto<br/>Static Library"] 
        APFS_LIB["apfs<br/>Static Library"]
    end
    
    subgraph "Executables"
        TARGETS["apfs-fuse<br/>apfs-dump<br/>apfs-dump-quick<br/>apfsutil"]
    end
    
    subgraph "Dependencies"
        SYSTEMLIBS["z, bz2<br/>System Libraries"]
        FUSE_LIB["fuse3/fuse2<br/>System Library"]
    end
    
    FUSE3 --> APFS_LIB
    BUILDTYPE --> APFS_LIB
    STANDARDS --> APFS_LIB
    
    LZFSE_LIB --> APFS_LIB
    CRYPTO_LIB --> APFS_LIB
    SYSTEMLIBS --> APFS_LIB
    
    APFS_LIB --> TARGETS
    FUSE_LIB --> TARGETS
```

Key build features:
- **Configurable FUSE version**: Supports both FUSE 2.6+ and FUSE 3.0+ via `USE_FUSE3` option
- **Cross-platform support**: Platform-specific device implementations for Linux, macOS, and Windows
- **Standard compliance**: C99 for C code, C++11 for C++ code
- **Release optimization**: Default release build with compiler optimization flags

**Sources:** [CMakeLists.txt:1-143]()

## Directory Layout Summary

```
apfs-fuse/
├── 3rdparty/lzfse/        # Apple LZFSE compression library (submodule)
├── ApfsDump/              # Full analysis tool implementation
├── ApfsDumpQuick/         # Quick analysis tool implementation  
├── ApfsLib/               # Core APFS library implementation
├── ApfsUtil/              # Container inspection utility
├── apfsfuse/              # FUSE driver implementation
├── Crypto/                # Cryptographic library
└── CMakeLists.txt         # Build system configuration
```

This modular structure enables clear separation of concerns, with the core APFS functionality isolated in `ApfsLib`, platform-specific code in device implementations, and application-specific logic in separate directories. The build system ties everything together while allowing for flexible configuration across different platforms and use cases.

**Sources:** [CMakeLists.txt:1-143](), [README.md:1-215]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsContainer.cpp](ApfsLib/ApfsContainer.cpp)
- [ApfsLib/ApfsContainer.h](ApfsLib/ApfsContainer.h)
- [ApfsLib/ApfsVolume.cpp](ApfsLib/ApfsVolume.cpp)

</details>



This document provides a comprehensive overview of the fundamental APFS implementation components and their relationships within the apfs-fuse codebase. The core architecture consists of the container and volume management systems, B-tree engine, encryption handling, and supporting utilities that enable read-only access to APFS file systems.

For detailed information about specific subsystems, see [APFS Container System](#2.1), [APFS Volume Management](#2.2), [File System Operations](#2.3), [B-Tree Engine](#2.4), and [Key Management & Encryption](#2.5). For application-level components that use this core architecture, see [Applications](#3).

## System Overview

The apfs-fuse core architecture implements a layered approach to APFS file system access, with clear separation between container-level operations, volume-level operations, and file system operations. The architecture is designed around the hierarchical nature of APFS, where a single container can hold multiple volumes, each with their own encryption and metadata.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Core APFS Library"
        CONTAINER["ApfsContainer<br/>Container Management"]
        VOLUME["ApfsVolume<br/>Volume Management"]
        DIR["ApfsDir<br/>File Operations"]
        BTREE["BTree<br/>Generic B-tree Engine"]
        KEYMGR["KeyManager<br/>Encryption Management"]
        OMAP["ApfsNodeMapperBTree<br/>Object Mapping"]
    end
    
    subgraph "Supporting Systems"
        CPM["CheckPointMap<br/>Transaction State"]
        SPACEMAN["SpaceManager Data<br/>Free Space Tracking"]
        AES["AES Cipher<br/>Volume Encryption"]
        DECOMP["Decmpfs<br/>File Decompression"]
    end
    
    subgraph "Device Layer"
        DEVICE["Device Interface<br/>Storage Abstraction"]
    end
    
    CONTAINER --> VOLUME
    CONTAINER --> KEYMGR
    CONTAINER --> CPM
    CONTAINER --> SPACEMAN
    CONTAINER --> OMAP
    CONTAINER --> DEVICE
    
    VOLUME --> DIR
    VOLUME --> BTREE
    VOLUME --> AES
    VOLUME --> OMAP
    
    DIR --> BTREE
    DIR --> DECOMP
    
    OMAP --> BTREE
    KEYMGR --> CONTAINER
    
    style CONTAINER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VOLUME fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BTREE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [ApfsLib/ApfsContainer.cpp:33-48](), [ApfsLib/ApfsContainer.h:36-85](), [ApfsLib/ApfsVolume.cpp:31-41]()

## Primary Components

### ApfsContainer Class

The `ApfsContainer` class serves as the primary entry point for APFS container operations and manages the overall container state. It handles device access, checkpoint mapping, space management, and volume enumeration.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Container Initialization | Load and validate nx_superblock_t | `Init()` |
| Volume Management | Create and mount volumes | `GetVolume()`, `GetVolumeInfo()` |
| Block I/O | Read blocks from devices | `ReadBlocks()`, `ReadAndVerifyHeaderBlock()` |
| Encryption Support | Interface with KeyManager | `GetVolumeKey()`, `GetPasswordHint()` |

The constructor initializes member objects including checkpoint map (`m_cpm`), object mapper (`m_omap`), free queue trees (`m_fq_tree_mgr`, `m_fq_tree_vol`), and key manager (`m_keymgr`).

Sources: [ApfsLib/ApfsContainer.cpp:33-48](), [ApfsLib/ApfsContainer.h:38-85]()

### ApfsVolume Class

The `ApfsVolume` class manages individual APFS volumes within a container, handling volume-specific metadata, encryption, and file system trees. Each volume maintains its own object mapping and B-tree structures.

```mermaid
graph TD
    VOLUME["ApfsVolume"]
    FSTREE["m_fs_tree<br/>BTree"]
    EXTREE["m_extentref_tree<br/>BTree"] 
    SNAPTREE["m_snap_meta_tree<br/>BTree"]
    FEXTTREE["m_fext_tree<br/>BTree"]
    OMAP["m_omap<br/>ApfsNodeMapperBTree"]
    AES["m_aes<br/>AESCipher"]
    
    VOLUME --> FSTREE
    VOLUME --> EXTREE
    VOLUME --> SNAPTREE
    VOLUME --> FEXTTREE
    VOLUME --> OMAP
    VOLUME --> AES
    
    FSTREE --> OMAP
    EXTREE --> OMAP
    SNAPTREE --> OMAP
    FEXTTREE --> OMAP
```

The volume initialization process loads the `apfs_superblock_t` structure and initializes B-tree objects for file system operations, extent tracking, and snapshot management.

Sources: [ApfsLib/ApfsVolume.cpp:31-41](), [ApfsLib/ApfsVolume.cpp:47-113]()

### Component Relationships

The relationship between core components follows the APFS hierarchical structure:

```mermaid
graph TB
    subgraph "Container Level"
        NX["nx_superblock_t<br/>Container Metadata"]
        CPM["CheckPointMap<br/>m_cpm"]
        SM["SpaceManager<br/>m_sm"]
        KEYMGR["KeyManager<br/>m_keymgr"]
        CONTAINEROMAP["Container OMAP<br/>m_omap"]
    end
    
    subgraph "Volume Level"  
        APSB["apfs_superblock_t<br/>Volume Metadata"]
        VOLUMEOMAP["Volume OMAP<br/>m_omap"]
        FSTREE["FS Tree<br/>m_fs_tree"]
        EXTREF["Extent Ref Tree<br/>m_extentref_tree"]
        SNAPMETA["Snap Meta Tree<br/>m_snap_meta_tree"]
        FEXT["File Extent Tree<br/>m_fext_tree"]
    end
    
    subgraph "File System Level"
        DIR["ApfsDir<br/>File Operations"]
        DECOMP["Decmpfs<br/>Decompression"]
    end
    
    NX --> APSB
    CPM --> VOLUMEOMAP
    CONTAINEROMAP --> VOLUMEOMAP
    KEYMGR --> APSB
    
    APSB --> FSTREE
    APSB --> EXTREF
    APSB --> SNAPMETA
    APSB --> FEXT
    
    VOLUMEOMAP --> FSTREE
    VOLUMEOMAP --> EXTREF
    VOLUMEOMAP --> SNAPMETA
    VOLUMEOMAP --> FEXT
    
    FSTREE --> DIR
    DIR --> DECOMP
```

Sources: [ApfsLib/ApfsContainer.cpp:54-195](), [ApfsLib/ApfsVolume.cpp:47-113]()

## Initialization Flow

### Container Initialization

The container initialization process in `ApfsContainer::Init()` follows these key steps:

1. **Superblock Loading**: Read and validate the `nx_superblock_t` from block 0
2. **Superblock Scanning**: Scan the checkpoint descriptor area for the most recent superblock
3. **Checkpoint Map**: Initialize `m_cpm` with checkpoint mapping data
4. **Object Mapping**: Initialize container-level `m_omap` for object ID to physical address translation
5. **Space Manager**: Load space manager metadata for free space tracking
6. **Key Manager**: Initialize encryption key management if keylocker is present

Sources: [ApfsLib/ApfsContainer.cpp:54-195]()

### Volume Initialization  

Volume initialization through `ApfsVolume::Init()` or `ApfsVolume::MountSnapshot()` includes:

1. **Volume Superblock**: Load and validate `apfs_superblock_t`
2. **Encryption Setup**: Configure AES cipher if volume is encrypted
3. **Object Mapping**: Initialize volume-specific object mapping
4. **B-tree Initialization**: Set up file system, extent reference, and snapshot metadata trees
5. **Sealed Volume Support**: Initialize file extent tree for sealed volumes

Sources: [ApfsLib/ApfsVolume.cpp:47-113](), [ApfsLib/ApfsVolume.cpp:115-215]()

## Data Flow Architecture

### Block Read Operations

All block read operations flow through the container's device abstraction:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Vol as "ApfsVolume"  
    participant Con as "ApfsContainer"
    participant Dev as "Device"
    
    App->>Vol: ReadBlocks(data, paddr, blkcnt, xts_tweak)
    Vol->>Con: ReadBlocks(data, paddr, blkcnt)
    Con->>Dev: Read(data, offset, size)
    Dev-->>Con: Raw block data
    Con-->>Vol: Raw block data
    Vol->>Vol: AES decrypt if encrypted
    Vol-->>App: Decrypted block data
```

The `ApfsVolume::ReadBlocks()` method handles XTS-AES decryption for encrypted volumes, while `ApfsContainer::ReadBlocks()` manages fusion drive address translation and device selection.

Sources: [ApfsLib/ApfsVolume.cpp:346-368](), [ApfsLib/ApfsContainer.cpp:268-295]()

### Object Resolution

Object ID to physical address resolution uses the hierarchical object mapping system:

1. **Volume Objects**: Resolved through volume-specific `m_omap` (ApfsNodeMapperBTree)
2. **Container Objects**: Resolved through container `m_omap` and checkpoint map
3. **B-tree Navigation**: Uses generic BTree class for all tree operations

Sources: [ApfsLib/ApfsContainer.cpp:141-195](), [ApfsLib/ApfsVolume.cpp:66-69]()

## Error Handling and Verification

The architecture includes comprehensive block verification and error handling:

- **Checksum Verification**: All header blocks verified using `VerifyBlock()`
- **Magic Number Validation**: Container and volume superblocks validated for correct magic values  
- **Graceful Degradation**: Non-critical tree initialization failures logged as warnings
- **Debug Support**: Extensive debug output controlled by global `g_debug` flags

Sources: [ApfsLib/ApfsContainer.cpp:68-81](), [ApfsLib/ApfsVolume.cpp:58-69]()

---

# Page: APFS Container System

# APFS Container System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsContainer.cpp](ApfsLib/ApfsContainer.cpp)
- [ApfsLib/ApfsContainer.h](ApfsLib/ApfsContainer.h)

</details>



The APFS Container System provides the foundational layer for managing APFS containers, handling device abstraction, container initialization, and resource management. This document covers the `ApfsContainer` class and its role in coordinating access to APFS volumes, managing encryption keys, and interfacing with storage devices.

For information about individual volume operations, see [APFS Volume Management](#2.2). For details about the underlying B-tree structures, see [B-Tree Engine](#2.4). For encryption and key management specifics, see [Key Management & Encryption](#2.5).

## Container Architecture Overview

The `ApfsContainer` class serves as the central coordinator for all container-level operations, managing multiple subsystems that work together to provide access to APFS volumes.

```mermaid
graph TD
    subgraph "ApfsContainer Class"
        CONTAINER["ApfsContainer"]
        INIT["Init()"]
        GETVOL["GetVolume()"]
        READBLK["ReadBlocks()"]
    end
    
    subgraph "Device Layer"
        MAINDEV["m_main_disk<br/>Device*"]
        TIER2DEV["m_tier2_disk<br/>Device*"]
        FUSION["Fusion Drive<br/>Support"]
    end
    
    subgraph "Container Metadata"
        NXSB["m_nx<br/>nx_superblock_t"]
        SMDATA["m_sm_data<br/>spaceman_phys_t"]
        PASSPHRASE["m_passphrase<br/>string"]
    end
    
    subgraph "Core Subsystems"
        CPM["m_cpm<br/>CheckPointMap"]
        OMAP["m_omap<br/>ApfsNodeMapperBTree"]
        KEYMGR["m_keymgr<br/>KeyManager"]
        FQMGR["m_fq_tree_mgr<br/>BTree"]
        FQVOL["m_fq_tree_vol<br/>BTree"]
    end
    
    subgraph "Volume Interface"
        VOL1["ApfsVolume 0"]
        VOL2["ApfsVolume 1"]
        VOLN["ApfsVolume N"]
    end
    
    CONTAINER --> INIT
    CONTAINER --> GETVOL
    CONTAINER --> READBLK
    
    INIT --> NXSB
    INIT --> CPM
    INIT --> OMAP
    INIT --> KEYMGR
    
    READBLK --> MAINDEV
    READBLK --> TIER2DEV
    READBLK --> FUSION
    
    GETVOL --> VOL1
    GETVOL --> VOL2
    GETVOL --> VOLN
    
    CPM --> SMDATA
    OMAP --> NXSB
    KEYMGR --> NXSB
    
    style CONTAINER fill:#e1f5fe
    style NXSB fill:#f3e5f5
    style CPM fill:#e8f5e8
    style OMAP fill:#e8f5e8
    style KEYMGR fill:#e8f5e8
```

Sources: [ApfsLib/ApfsContainer.h:36-85](), [ApfsLib/ApfsContainer.cpp:33-48]()

## Container Initialization Process

The container initialization follows a multi-stage process that validates the container structure and loads essential metadata.

### Constructor and Basic Setup

The `ApfsContainer` constructor sets up device references and initializes member objects in a specific order:

```mermaid
sequenceDiagram
    participant Client
    participant ApfsContainer
    participant Device
    participant CheckPointMap
    participant ApfsNodeMapperBTree
    participant KeyManager
    
    Client->>ApfsContainer: "Constructor(disk_main, main_start, main_len, ...)"
    ApfsContainer->>ApfsContainer: "Initialize member variables"
    ApfsContainer->>CheckPointMap: "m_cpm(*this)"
    ApfsContainer->>ApfsNodeMapperBTree: "m_omap(*this)"
    ApfsContainer->>KeyManager: "m_keymgr(*this)"
    ApfsContainer->>ApfsContainer: "m_sm = nullptr"
    
    Client->>ApfsContainer: "Init(req_xid)"
    ApfsContainer->>Device: "Read(blk.data(), m_main_part_start, 0x1000)"
    ApfsContainer->>ApfsContainer: "Validate NX_MAGIC"
    ApfsContainer->>ApfsContainer: "Find most recent superblock"
    ApfsContainer->>CheckPointMap: "Init(nx_xp_desc_base + nx_xp_desc_index, ...)"
    ApfsContainer->>ApfsNodeMapperBTree: "Init(nx_omap_oid, nx_o.o_xid)"
    ApfsContainer->>ApfsContainer: "Load spaceman_phys_t"
    ApfsContainer->>KeyManager: "Init(nx_keylocker, ...)"
```

Sources: [ApfsLib/ApfsContainer.cpp:33-48](), [ApfsLib/ApfsContainer.cpp:54-195]()

### Superblock Discovery and Validation

The initialization process includes sophisticated superblock discovery to handle containers with multiple transaction states:

| Stage | Process | Code Reference |
|-------|---------|---------------|
| **Initial Read** | Read block 0 and validate `NX_MAGIC` | [ApfsLib/ApfsContainer.cpp:60-72]() |
| **Block Size Adjustment** | Resize buffer if block size != 0x1000 | [ApfsLib/ApfsContainer.cpp:74-78]() |
| **Checksum Verification** | Verify block integrity using `VerifyBlock()` | [ApfsLib/ApfsContainer.cpp:80-81]() |
| **XID Scanning** | Scan `nx_xp_desc_base` area for most recent XID | [ApfsLib/ApfsContainer.cpp:85-130]() |
| **Superblock Selection** | Use requested XID or highest available XID | [ApfsLib/ApfsContainer.cpp:105-117]() |

Sources: [ApfsLib/ApfsContainer.cpp:54-195]()

## Device Management

The container system provides abstraction over physical and logical storage devices, with special support for Fusion Drive configurations.

### Device Abstraction Layer

```mermaid
graph TD
    subgraph "ApfsContainer Device Management"
        CONTAINER["ApfsContainer"]
        READBLKS["ReadBlocks(data, paddr, blkcnt)"]
        READVERIFY["ReadAndVerifyHeaderBlock(data, paddr)"]
    end
    
    subgraph "Device Selection Logic"
        FUSIONCHECK["Check paddr &<br/>FUSION_TIER2_DEVICE_BYTE_ADDR"]
        MAINTIER["Main Device Path"]
        TIER2TIER["Tier2 Device Path"]
    end
    
    subgraph "Physical Devices"
        MAINDEV["m_main_disk<br/>Device*"]
        TIER2DEV["m_tier2_disk<br/>Device*"]
    end
    
    subgraph "Address Translation"
        MAINADDR["offs + m_main_part_start"]
        TIER2ADDR["offs - FUSION_TIER2_DEVICE_BYTE_ADDR<br/>+ m_tier2_part_start"]
    end
    
    CONTAINER --> READBLKS
    CONTAINER --> READVERIFY
    READBLKS --> FUSIONCHECK
    
    FUSIONCHECK --> MAINTIER
    FUSIONCHECK --> TIER2TIER
    
    MAINTIER --> MAINDEV
    TIER2TIER --> TIER2DEV
    
    MAINTIER --> MAINADDR
    TIER2TIER --> TIER2ADDR
    
    MAINDEV --> MAINADDR
    TIER2DEV --> TIER2ADDR
```

### Fusion Drive Support

The container handles Fusion Drive configurations by examining the `NX_INCOMPAT_FUSION` flag and routing I/O operations based on address ranges:

- **Address Detection**: Physical addresses with `FUSION_TIER2_DEVICE_BYTE_ADDR` bit are routed to tier2 device
- **Address Translation**: Tier2 addresses are adjusted by subtracting the fusion flag and adding partition offset
- **Device Validation**: Container initialization fails if fusion flag is set but no tier2 device is provided

Sources: [ApfsLib/ApfsContainer.cpp:268-295](), [ApfsLib/ApfsContainer.cpp:135-139]()

## Core Container Components

The container manages several critical subsystems that provide different aspects of APFS functionality.

### Component Initialization Order

```mermaid
graph TD
    subgraph "Initialization Sequence"
        START["Container Init Start"]
        SB["Load nx_superblock_t"]
        CPM_INIT["Initialize CheckPointMap"]
        OMAP_INIT["Initialize ApfsNodeMapperBTree"]
        SM_LOAD["Load SpaceManager Data"]
        FQ_INIT["Initialize Free Queue Trees"]
        KEY_INIT["Initialize KeyManager"]
    end
    
    START --> SB
    SB --> CPM_INIT
    CPM_INIT --> OMAP_INIT
    OMAP_INIT --> SM_LOAD
    SM_LOAD --> FQ_INIT
    FQ_INIT --> KEY_INIT
    
    style START fill:#ffecb3
    style KEY_INIT fill:#c8e6c9
```

### CheckPointMap Integration

The `CheckPointMap` (`m_cpm`) provides transaction-consistent access to container metadata:

- **Initialization**: Uses `nx_xp_desc_base + nx_xp_desc_index` and `nx_xp_desc_len - 1`
- **Purpose**: Maps object IDs to physical addresses for the current transaction
- **Integration**: Used by spaceman lookup and other metadata access operations

### Object Mapping System

The `ApfsNodeMapperBTree` (`m_omap`) handles container-level object-to-address translation:

- **Root Object**: Initialized with `nx_omap_oid` and current transaction XID
- **Function**: Translates logical object identifiers to physical block addresses
- **Usage Pattern**: Primary mechanism for locating metadata structures

### Space Management

Space management data is loaded directly as a binary blob and accessed through a typed pointer:

| Component | Type | Purpose |
|-----------|------|---------|
| `m_sm_data` | `std::vector<uint8_t>` | Raw spaceman data storage |
| `m_sm` | `const spaceman_phys_t*` | Typed access to space manager |
| Free Queue Trees | `BTree m_fq_tree_mgr`, `m_fq_tree_vol` | Free space tracking |

Sources: [ApfsLib/ApfsContainer.cpp:141-180](), [ApfsLib/ApfsContainer.h:73-82]()

## Volume Management Interface

The container provides controlled access to individual APFS volumes through a well-defined interface.

### Volume Access Methods

```mermaid
graph TD
    subgraph "Volume Access Interface"
        GETVOL["GetVolume(fsid, passphrase, snap_xid)"]
        GETINFO["GetVolumeInfo(fsid, apsb)"]
        VOLKEY["GetVolumeKey(key, vol_uuid, password)"]
        HINT["GetPasswordHint(hint, vol_uuid)"]
    end
    
    subgraph "Volume Resolution Process"
        FSIDLOOKUP["nx_fs_oid[fsid]"]
        OMAPLOOKUP["m_omap.Lookup(omr, oid, xid)"]
        VOLCREATE["new ApfsVolume(*this)"]
        VOLINIT["vol->Init(omr.paddr)"]
        SNAPMOUNT["vol->MountSnapshot(omr.paddr, snap_xid)"]
    end
    
    subgraph "Error Handling"
        FSIDCHECK["fsid >= 100 check"]
        OIDCHECK["oid == 0 check"]
        PADDRCHECK["omr.paddr == 0 check"]
        INITFAIL["Delete vol on init failure"]
    end
    
    GETVOL --> FSIDCHECK
    FSIDCHECK --> FSIDLOOKUP
    FSIDLOOKUP --> OIDCHECK
    OIDCHECK --> OMAPLOOKUP
    OMAPLOOKUP --> PADDRCHECK
    PADDRCHECK --> VOLCREATE
    VOLCREATE --> VOLINIT
    VOLCREATE --> SNAPMOUNT
    VOLINIT --> INITFAIL
    SNAPMOUNT --> INITFAIL
    
    GETINFO --> FSIDLOOKUP
    VOLKEY --> HINT
```

### Volume Creation Process

The `GetVolume()` method implements a robust volume creation process with comprehensive error handling:

1. **Filesystem ID Validation**: Ensures `fsid < 100` (maximum supported volumes)
2. **Object ID Resolution**: Looks up volume object ID from `nx_fs_oid[fsid]` array
3. **Physical Address Mapping**: Uses container object map to resolve physical location
4. **Volume Instantiation**: Creates new `ApfsVolume` instance with container reference
5. **Initialization Branch**: Calls either `Init()` for regular volumes or `MountSnapshot()` for snapshots
6. **Cleanup on Failure**: Deletes volume object if initialization fails

### Encryption Integration

The container integrates with the key management system to provide volume-level encryption support:

- **Key Derivation**: `GetVolumeKey()` delegates to `KeyManager` for password-based key derivation
- **Password Hints**: `GetPasswordHint()` retrieves user-friendly password hints for encrypted volumes
- **Passphrase Storage**: Container maintains passphrase for subsequent volume access
- **Unencrypted Detection**: `IsUnencrypted()` method indicates whether container uses encryption

Sources: [ApfsLib/ApfsContainer.cpp:197-235](), [ApfsLib/ApfsContainer.cpp:313-334](), [ApfsLib/ApfsContainer.h:44-56]()

---

# Page: APFS Volume Management

# APFS Volume Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsVolume.cpp](ApfsLib/ApfsVolume.cpp)
- [ApfsLib/ApfsVolume.h](ApfsLib/ApfsVolume.h)
- [ApfsUtil/ApfsUtil.cpp](ApfsUtil/ApfsUtil.cpp)

</details>



## Purpose and Scope

This document covers the `ApfsVolume` class and its role in managing individual APFS volumes within a container. It details volume initialization, B-tree management, encryption handling, and snapshot support. For information about container-level management and device coordination, see [APFS Container System](#2.1). For file system operations performed on volumes, see [File System Operations](#2.3).

## Volume Architecture

The `ApfsVolume` class serves as the primary interface for accessing APFS volumes within a container. Each volume maintains its own set of B-trees and metadata structures while coordinating with the parent `ApfsContainer` for block-level operations.

### Core Components

```mermaid
graph TD
    subgraph "ApfsVolume Class Structure"
        VOLUME["ApfsVolume"]
        CONTAINER_REF["ApfsContainer &m_container"]
        SUPERBLOCK["apfs_superblock_t m_sb"]
        
        OMAP["ApfsNodeMapperBTree m_omap"]
        FSTREE["BTree m_fs_tree"]
        EXTREE["BTree m_extentref_tree"]
        SNAPTREE["BTree m_snap_meta_tree"]
        FEXTTREE["BTree m_fext_tree"]
        
        ENCRYPTION["AesXts m_aes"]
        ENCRYPTED_FLAG["bool m_is_encrypted"]
        PADDR["paddr_t m_apsb_paddr"]
    end
    
    VOLUME --> CONTAINER_REF
    VOLUME --> SUPERBLOCK
    VOLUME --> OMAP
    VOLUME --> FSTREE
    VOLUME --> EXTREE
    VOLUME --> SNAPTREE
    VOLUME --> FEXTTREE
    VOLUME --> ENCRYPTION
    VOLUME --> ENCRYPTED_FLAG
    VOLUME --> PADDR
    
    OMAP --> CONTAINER_REF
    FSTREE --> CONTAINER_REF
    EXTREE --> CONTAINER_REF
    SNAPTREE --> CONTAINER_REF
    FEXTTREE --> CONTAINER_REF
```

**Sources:** [ApfsLib/ApfsVolume.h:32-71](), [ApfsLib/ApfsVolume.cpp:31-41]()

### B-Tree Organization

Each `ApfsVolume` manages multiple specialized B-trees for different aspects of file system metadata:

```mermaid
graph TB
    subgraph "Volume B-Tree Structure"
        VOLUME["ApfsVolume"]
        
        subgraph "Object Mapping"
            OMAP["m_omap<br/>ApfsNodeMapperBTree<br/>Object ID → Physical Address"]
        end
        
        subgraph "File System Trees"
            FSTREE["m_fs_tree<br/>BTree<br/>Inodes, Directory Records, File Extents"]
            EXTREE["m_extentref_tree<br/>BTree<br/>Extent Reference Tracking"]
            FEXTTREE["m_fext_tree<br/>BTree<br/>File Extent Tree (Sealed Volumes)"]
        end
        
        subgraph "Snapshot Management"
            SNAPTREE["m_snap_meta_tree<br/>BTree<br/>Snapshot Metadata"]
        end
    end
    
    VOLUME --> OMAP
    VOLUME --> FSTREE
    VOLUME --> EXTREE
    VOLUME --> FEXTTREE
    VOLUME --> SNAPTREE
    
    FSTREE -.-> OMAP
    EXTREE -.-> OMAP
    FEXTTREE -.-> OMAP
    SNAPTREE -.-> OMAP
```

**Sources:** [ApfsLib/ApfsVolume.h:61-65](), [ApfsLib/ApfsVolume.cpp:34-37]()

## Volume Initialization

The volume initialization process involves loading the volume superblock, setting up B-trees, and handling encryption if present.

### Standard Volume Initialization

```mermaid
sequenceDiagram
    participant Client
    participant ApfsVolume
    participant ApfsContainer
    participant Device
    
    Client->>ApfsVolume: Init(apsb_paddr)
    ApfsVolume->>ApfsContainer: ReadBlocks(apsb_paddr)
    ApfsContainer->>Device: Read superblock
    Device-->>ApfsContainer: Block data
    ApfsContainer-->>ApfsVolume: Block data
    
    ApfsVolume->>ApfsVolume: VerifyBlock()
    ApfsVolume->>ApfsVolume: Parse apfs_superblock_t
    
    alt Volume is encrypted
        ApfsVolume->>ApfsContainer: GetVolumeKey()
        ApfsContainer-->>ApfsVolume: Volume encryption key
        ApfsVolume->>ApfsVolume: m_aes.SetKey()
    end
    
    ApfsVolume->>ApfsVolume: m_omap.Init()
    ApfsVolume->>ApfsVolume: m_fs_tree.Init()
    ApfsVolume->>ApfsVolume: m_extentref_tree.Init()
    ApfsVolume->>ApfsVolume: m_snap_meta_tree.Init()
    
    alt Sealed Volume
        ApfsVolume->>ApfsVolume: m_fext_tree.Init()
    end
```

The `Init()` method performs the following steps:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Read superblock at `apsb_paddr` | [ApfsLib/ApfsVolume.cpp:55-56]() |
| 2 | Verify block integrity | [ApfsLib/ApfsVolume.cpp:58-59]() |
| 3 | Parse `apfs_superblock_t` structure | [ApfsLib/ApfsVolume.cpp:61-64]() |
| 4 | Initialize object mapper | [ApfsLib/ApfsVolume.cpp:66-69]() |
| 5 | Handle encryption setup | [ApfsLib/ApfsVolume.cpp:71-95]() |
| 6 | Initialize B-trees | [ApfsLib/ApfsVolume.cpp:97-112]() |

**Sources:** [ApfsLib/ApfsVolume.cpp:47-113]()

## Encryption Handling

APFS volumes support per-volume encryption using AES-XTS. The `ApfsVolume` class manages encryption keys and handles transparent decryption during block reads.

### Encryption Detection and Setup

The volume checks encryption status through `apfs_fs_flags` and coordinates with the `KeyManager` to obtain volume encryption keys:

```mermaid
graph TD
    subgraph "Encryption Flow"
        CHECK["Check apfs_fs_flags & 3"]
        ENCRYPTED{"Volume Encrypted?"}
        GET_KEY["GetVolumeKey(uuid)"]
        HAS_KEY{"Key Available?"}
        PROMPT["Prompt for Password"]
        DERIVE["Derive Key from Password"]
        SETUP_AES["m_aes.SetKey()"]
        SET_FLAG["m_is_encrypted = true"]
    end
    
    CHECK --> ENCRYPTED
    ENCRYPTED -->|"!= APFS_FS_UNENCRYPTED"| GET_KEY
    ENCRYPTED -->|"== APFS_FS_UNENCRYPTED"| SET_FLAG
    GET_KEY --> HAS_KEY
    HAS_KEY -->|"Yes"| SETUP_AES
    HAS_KEY -->|"No"| PROMPT
    PROMPT --> DERIVE
    DERIVE --> SETUP_AES
    SETUP_AES --> SET_FLAG
```

**Sources:** [ApfsLib/ApfsVolume.cpp:71-95](), [ApfsLib/ApfsVolume.cpp:173-197]()

### Block Decryption

The `ReadBlocks()` method handles transparent decryption for encrypted volumes:

```cpp
bool ApfsVolume::ReadBlocks(uint8_t * data, paddr_t paddr, uint64_t blkcnt, uint64_t xts_tweak)
```

| Parameter | Purpose |
|-----------|---------|
| `data` | Buffer for decrypted data |
| `paddr` | Physical block address |
| `blkcnt` | Number of blocks to read |
| `xts_tweak` | XTS tweak value for encryption |

**Sources:** [ApfsLib/ApfsVolume.cpp:346-368]()

## Snapshot Support

APFS volumes support point-in-time snapshots through the snapshot metadata B-tree and specialized mounting procedures.

### Snapshot Mounting Process

```mermaid
graph TD
    subgraph "Snapshot Mount Flow"
        START["MountSnapshot(apsb_paddr, snap_xid)"]
        LOAD_SB["Load Volume Superblock"]
        INIT_SNAP_TREE["Initialize m_snap_meta_tree"]
        LOOKUP["Lookup Snapshot Metadata"]
        FOUND{"Snapshot Found?"}
        LOAD_SNAP_SB["Load Snapshot Superblock"]
        INIT_TREES["Initialize B-trees with Snapshot XID"]
        SUCCESS["Mount Success"]
        FAIL["Mount Failed"]
    end
    
    START --> LOAD_SB
    LOAD_SB --> INIT_SNAP_TREE
    INIT_SNAP_TREE --> LOOKUP
    LOOKUP --> FOUND
    FOUND -->|"Yes"| LOAD_SNAP_SB
    FOUND -->|"No"| FAIL
    LOAD_SNAP_SB --> INIT_TREES
    INIT_TREES --> SUCCESS
```

The `MountSnapshot()` method uses the `j_snap_metadata_key_t` structure to locate snapshot-specific superblocks and initializes all B-trees with the snapshot's transaction ID (`snap_xid`).

**Sources:** [ApfsLib/ApfsVolume.cpp:115-215]()

### Snapshot Enumeration

Snapshots can be enumerated through the snapshot metadata B-tree:

```cpp
static int CompareSnapMetaKey(const void* skey, size_t skey_len, const void* ekey, size_t ekey_len, void* context)
```

The comparison function handles both `APFS_TYPE_SNAP_METADATA` and `APFS_TYPE_SNAP_NAME` record types for comprehensive snapshot management.

**Sources:** [ApfsLib/ApfsVolume.cpp:370-394](), [ApfsUtil/ApfsUtil.cpp:119-138]()

## Volume Properties

The `ApfsVolume` class exposes several key properties and capabilities:

### Volume Metadata Access

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `name()` | `const char*` | Volume name from superblock |
| `getTextFormat()` | `uint32_t` | Text encoding flags |
| `isSealed()` | `bool` | Check for sealed volume feature |
| `getContainer()` | `ApfsContainer&` | Access parent container |

### Feature Detection

```cpp
// Text format detection
uint32_t text_format = m_sb.apfs_incompatible_features & 0x9;

// Sealed volume detection  
bool sealed = (m_sb.apfs_incompatible_features & APFS_INCOMPAT_SEALED_VOLUME) != 0;

// Case sensitivity detection
bool case_insensitive = (m_sb.apfs_incompatible_features & APFS_INCOMPAT_CASE_INSENSITIVE) != 0;
```

**Sources:** [ApfsLib/ApfsVolume.h:41-52](), [ApfsUtil/ApfsUtil.cpp:109-114]()

## Integration with Container System

The `ApfsVolume` maintains a reference to its parent `ApfsContainer` and coordinates for:

- Block-level I/O operations through `m_container.ReadBlocks()`
- Encryption key management via `m_container.GetVolumeKey()`
- Block size information from `m_container.GetBlocksize()`
- Transaction and checkpoint coordination

### Volume Discovery

Containers enumerate volumes through their volume superblock array, with utilities like `apfsutil` demonstrating the enumeration pattern:

```cpp
for (int k = 0; k < NX_MAX_FILE_SYSTEMS; k++) {
    if (!container->GetVolumeInfo(k, apsb))
        continue;
    // Process volume...
}
```

**Sources:** [ApfsLib/ApfsVolume.cpp:31-33](), [ApfsUtil/ApfsUtil.cpp:97-140]()

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsDir.cpp](ApfsLib/ApfsDir.cpp)
- [ApfsLib/ApfsDir.h](ApfsLib/ApfsDir.h)
- [ApfsLib/Decmpfs.cpp](ApfsLib/Decmpfs.cpp)

</details>



This document covers the `ApfsDir` class and its role in providing file system operations for APFS volumes. The `ApfsDir` class serves as the primary interface for reading files, directories, and extended attributes from APFS volumes. For information about the underlying B-tree structures that store this data, see [B-Tree Engine](#2.4). For details about volume-level operations and initialization, see [APFS Volume Management](#2.2).

## ApfsDir Class Overview

The `ApfsDir` class provides a comprehensive interface for file system operations on APFS volumes. It abstracts the complexity of APFS's B-tree storage format and provides methods for common file system operations like reading files, listing directories, and accessing extended attributes.

```mermaid
graph TD
    subgraph "ApfsDir Core Operations"
        APFSDIR["ApfsDir"]
        GETINODE["GetInode()"]
        LISTDIR["ListDirectory()"]
        LOOKUP["LookupName()"]
        READFILE["ReadFile()"]
        LISTATTR["ListAttributes()"]
        GETATTR["GetAttribute()"]
    end
    
    subgraph "Supporting Components"
        VOL["ApfsVolume"]
        FSTREE["BTree fs_tree"]
        DECOMP["Decmpfs"]
        FEXTTREE["BTree fext_tree"]
    end
    
    subgraph "Data Structures"
        INODE["Inode"]
        DIRREC["DirRec"]
        XATTR["XAttr"]
    end
    
    APFSDIR --> GETINODE
    APFSDIR --> LISTDIR
    APFSDIR --> LOOKUP
    APFSDIR --> READFILE
    APFSDIR --> LISTATTR
    APFSDIR --> GETATTR
    
    GETINODE --> INODE
    LISTDIR --> DIRREC
    LOOKUP --> DIRREC
    GETATTR --> XATTR
    
    APFSDIR --> VOL
    APFSDIR --> FSTREE
    READFILE --> DECOMP
    READFILE --> FEXTTREE
    
    VOL --> FSTREE
    VOL --> FEXTTREE
```

**Sources:** [ApfsLib/ApfsDir.h:30-147](), [ApfsLib/ApfsDir.cpp:166-178]()

## Core Data Structures

The `ApfsDir` class defines three primary data structures that represent file system entities:

### Inode Structure

The `Inode` structure represents file and directory metadata, containing both standard APFS fields and optional extended fields.

| Field Category | Key Fields | Purpose |
|---|---|---|
| Identity | `obj_id`, `parent_id`, `private_id` | Object identification and hierarchy |
| Timestamps | `create_time`, `mod_time`, `change_time`, `access_time` | File system timestamps |
| Permissions | `owner`, `group`, `mode`, `bsd_flags` | Unix-style permissions and flags |
| Size Information | `ds_size`, `ds_alloced_size`, `uncompressed_size` | File size metadata |
| Extended Data | `snap_xid`, `delta_tree_oid`, `document_id` | APFS-specific features |

**Sources:** [ApfsLib/ApfsDir.h:33-93](), [ApfsLib/ApfsDir.cpp:42-88]()

### DirRec Structure

The `DirRec` structure represents directory entries, linking names to file IDs.

| Field | Purpose |
|---|---|
| `parent_id` | Parent directory inode ID |
| `hash` | Filename hash for case-insensitive lookups |
| `name` | Filename string |
| `file_id` | Target file/directory inode ID |
| `date_added` | When entry was added to directory |
| `sibling_id` | Hard link sibling ID (if applicable) |

**Sources:** [ApfsLib/ApfsDir.h:95-110](), [ApfsLib/ApfsDir.cpp:139-164]()

## File System Operation Flow

```mermaid
graph TD
    subgraph "File System API Layer"
        API_LOOKUP["LookupName()"]
        API_GETINO["GetInode()"]
        API_READFILE["ReadFile()"]
        API_LISTDIR["ListDirectory()"]
        API_GETATTR["GetAttribute()"]
    end
    
    subgraph "B-Tree Operations"
        BTREE_LOOKUP["BTree.Lookup()"]
        BTREE_ITER["BTree.GetIterator()"]
        COMPARE_KEY["CompareStdDirKey()"]
        COMPARE_FEXT["CompareFextKey()"]
    end
    
    subgraph "Physical Storage"
        READ_BLOCKS["ApfsVolume.ReadBlocks()"]
        DECRYPT["Encryption/Decryption"]
        DECOMPRESS["DecompressFile()"]
    end
    
    subgraph "APFS Record Types"
        DREC["APFS_TYPE_DIR_REC"]
        INODE_REC["APFS_TYPE_INODE"]
        FEXT["APFS_TYPE_FILE_EXTENT"]
        XATTR_REC["APFS_TYPE_XATTR"]
        FEXT_TREE["fext_tree (sealed)"]
    end
    
    API_LOOKUP --> BTREE_LOOKUP
    API_GETINO --> BTREE_LOOKUP
    API_READFILE --> BTREE_LOOKUP
    API_LISTDIR --> BTREE_ITER
    API_GETATTR --> BTREE_LOOKUP
    
    BTREE_LOOKUP --> COMPARE_KEY
    BTREE_ITER --> COMPARE_KEY
    
    API_LOOKUP --> DREC
    API_GETINO --> INODE_REC
    API_READFILE --> FEXT
    API_READFILE --> FEXT_TREE
    API_GETATTR --> XATTR_REC
    
    API_READFILE --> READ_BLOCKS
    READ_BLOCKS --> DECRYPT
    READ_BLOCKS --> DECOMPRESS
    
    COMPARE_KEY --> COMPARE_FEXT
```

**Sources:** [ApfsLib/ApfsDir.cpp:184-847]()

## Inode Operations

### GetInode Method

The `GetInode()` method retrieves comprehensive metadata for a file or directory by its inode number. It handles both the base inode structure and optional extended fields.

```mermaid
graph LR
    subgraph "GetInode Process"
        INPUT["inode ID"]
        KEY["j_inode_key_t"]
        LOOKUP["BTree.Lookup()"]
        PARSE["Parse j_inode_val_t"]
        XFIELDS["Process Extended Fields"]
        OUTPUT["Inode struct"]
    end
    
    INPUT --> KEY
    KEY --> LOOKUP
    LOOKUP --> PARSE
    PARSE --> XFIELDS
    XFIELDS --> OUTPUT
    
    subgraph "Extended Field Types"
        SNAP_XID["INO_EXT_TYPE_SNAP_XID"]
        DELTA_TREE["INO_EXT_TYPE_DELTRA_TREE_OID"]
        DOC_ID["INO_EXT_TYPE_DOCUMENT_ID"]
        NAME_EXT["INO_EXT_TYPE_NAME"]
        DSTREAM["INO_EXT_TYPE_DSTREAM"]
        FS_UUID["INO_EXT_TYPE_FS_UUID"]
    end
    
    XFIELDS --> SNAP_XID
    XFIELDS --> DELTA_TREE
    XFIELDS --> DOC_ID
    XFIELDS --> NAME_EXT
    XFIELDS --> DSTREAM
    XFIELDS --> FS_UUID
```

**Sources:** [ApfsLib/ApfsDir.cpp:184-296]()

## Directory Operations

### ListDirectory Method

The `ListDirectory()` method enumerates all entries in a directory, handling both case-sensitive and case-insensitive file systems.

The method supports two key formats:
- **Case-sensitive**: Uses `j_drec_key_t` with simple name comparison
- **Case-insensitive**: Uses `j_drec_hashed_key_t` with hash-based lookups

**Sources:** [ApfsLib/ApfsDir.cpp:299-409]()

### LookupName Method

The `LookupName()` method finds a specific file or directory by name within a parent directory. It automatically handles filename hashing for case-insensitive volumes.

**Sources:** [ApfsLib/ApfsDir.cpp:412-474]()

## File Reading Operations

### ReadFile Method

The `ReadFile()` method reads file data by resolving file extents and handling encryption and compression. It supports both regular volumes and sealed volumes with different extent storage mechanisms.

```mermaid
graph TD
    subgraph "File Reading Process"
        START_READ["ReadFile(inode, offset, size)"]
        CHECK_SEALED["Check if Volume Sealed"]
        LOOKUP_EXTENT["Lookup File Extent"]
        CALC_BLOCK["Calculate Block Address"]
        READ_BLOCKS["Read Physical Blocks"]
        DECRYPT_BLOCKS["Decrypt if Encrypted"]
        COPY_DATA["Copy to Output Buffer"]
        END_READ["Return Success"]
    end
    
    subgraph "Extent Types"
        REGULAR_EXTENT["j_file_extent_key/val_t"]
        SEALED_EXTENT["fext_tree_key/val_t"]
    end
    
    subgraph "Block Reading Modes"
        FULL_BLOCK["Full Block Read"]
        PARTIAL_BLOCK["Partial Block Read"]
        SPARSE_BLOCK["Sparse/Zero Block"]
    end
    
    START_READ --> CHECK_SEALED
    CHECK_SEALED --> LOOKUP_EXTENT
    
    LOOKUP_EXTENT --> REGULAR_EXTENT
    LOOKUP_EXTENT --> SEALED_EXTENT
    
    REGULAR_EXTENT --> CALC_BLOCK
    SEALED_EXTENT --> CALC_BLOCK
    
    CALC_BLOCK --> READ_BLOCKS
    READ_BLOCKS --> DECRYPT_BLOCKS
    DECRYPT_BLOCKS --> COPY_DATA
    
    READ_BLOCKS --> FULL_BLOCK
    READ_BLOCKS --> PARTIAL_BLOCK
    READ_BLOCKS --> SPARSE_BLOCK
    
    COPY_DATA --> END_READ
```

**Sources:** [ApfsLib/ApfsDir.cpp:477-596]()

## Extended Attribute Operations

### Extended Attribute Storage

APFS supports two storage modes for extended attributes:
- **Embedded**: Small attributes stored directly in the B-tree
- **Stream**: Large attributes stored as separate file streams

```mermaid
graph LR
    subgraph "Extended Attribute Operations"
        LIST_ATTR["ListAttributes()"]
        GET_ATTR["GetAttribute()"]
        GET_ATTR_INFO["GetAttributeInfo()"]
    end
    
    subgraph "Storage Types"
        EMBEDDED["XATTR_DATA_EMBEDDED"]
        STREAM["XATTR_DATA_STREAM"]
    end
    
    subgraph "Stream Processing"
        XATTR_OBJ["xattr_obj_id"]
        DSTREAM_INFO["j_xattr_dstream_t"]
        READ_FILE_CALL["ReadFile()"]
    end
    
    LIST_ATTR --> GET_ATTR
    GET_ATTR --> EMBEDDED
    GET_ATTR --> STREAM
    
    STREAM --> XATTR_OBJ
    XATTR_OBJ --> DSTREAM_INFO
    DSTREAM_INFO --> READ_FILE_CALL
    
    GET_ATTR --> GET_ATTR_INFO
```

**Sources:** [ApfsLib/ApfsDir.cpp:599-741]()

## File Decompression Integration

The `ApfsDir` class integrates with the decompression system to handle compressed files transparently. When reading files with compression attributes, it automatically decompresses the data.

### Compression Detection and Handling

```mermaid
graph TD
    subgraph "Compression Detection"
        READ_START["ReadFile() Request"]
        CHECK_ATTR["Check com.apple.decmpfs"]
        HAS_COMPRESSION["Has Compression?"]
        GET_DECOMP_ATTR["GetAttribute(com.apple.decmpfs)"]
        CALL_DECOMP["DecompressFile()"]
    end
    
    subgraph "Decompression Algorithms"
        ZLIB_ATTR["Algorithm 3: Zlib (Attribute)"]
        ZLIB_RSRC["Algorithm 4: Zlib (Resource)"]
        LZVN_ATTR["Algorithm 7: LZVN (Attribute)"]
        LZVN_RSRC["Algorithm 8: LZVN (Resource)"]
        LZFSE_ATTR["Algorithm 11: LZFSE (Attribute)"]
        LZFSE_RSRC["Algorithm 12: LZFSE (Resource)"]
    end
    
    subgraph "Resource Fork Processing"
        GET_RSRC["GetAttribute(com.apple.ResourceFork)"]
        PARSE_RSRC["Parse Resource Fork Header"]
        EXTRACT_BLOCKS["Extract Compressed Blocks"]
        DECOMP_BLOCKS["Decompress Each Block"]
    end
    
    READ_START --> CHECK_ATTR
    CHECK_ATTR --> HAS_COMPRESSION
    HAS_COMPRESSION --> GET_DECOMP_ATTR
    GET_DECOMP_ATTR --> CALL_DECOMP
    
    CALL_DECOMP --> ZLIB_ATTR
    CALL_DECOMP --> ZLIB_RSRC
    CALL_DECOMP --> LZVN_ATTR
    CALL_DECOMP --> LZVN_RSRC
    CALL_DECOMP --> LZFSE_ATTR
    CALL_DECOMP --> LZFSE_RSRC
    
    ZLIB_RSRC --> GET_RSRC
    LZVN_RSRC --> GET_RSRC
    LZFSE_RSRC --> GET_RSRC
    
    GET_RSRC --> PARSE_RSRC
    PARSE_RSRC --> EXTRACT_BLOCKS
    EXTRACT_BLOCKS --> DECOMP_BLOCKS
```

**Sources:** [ApfsLib/Decmpfs.cpp:88-341]()

## B-Tree Key Comparison

The `ApfsDir` class implements custom key comparison functions for different APFS record types stored in the file system B-tree.

### CompareStdDirKey Method

This method handles comparison for multiple record types:

| Record Type | Key Structure | Comparison Method |
|---|---|---|
| `APFS_TYPE_DIR_REC` | `j_drec_key_t` / `j_drec_hashed_key_t` | String comparison with hash support |
| `APFS_TYPE_FILE_EXTENT` | `j_file_extent_key_t` | Logical address comparison |
| `APFS_TYPE_XATTR` | `j_xattr_key_t` | String comparison of attribute names |
| `APFS_TYPE_FILE_INFO` | `j_file_info_key_t` | Numeric comparison |

### CompareFextKey Method

This method handles comparison for sealed volume extent trees, comparing by private ID and logical address.

**Sources:** [ApfsLib/ApfsDir.cpp:743-847]()

---

# Page: B-Tree Engine

# B-Tree Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsNodeMapperBTree.cpp](ApfsLib/ApfsNodeMapperBTree.cpp)
- [ApfsLib/BTree.cpp](ApfsLib/BTree.cpp)

</details>



The B-Tree Engine provides the fundamental indexing and data organization system for APFS file system structures. This generic B-tree implementation serves as the foundation for all APFS metadata trees including the file system tree, extent reference tree, snapshot metadata tree, and object mapping system.

For information about how B-trees integrate with specific APFS volume operations, see [APFS Volume Management](#2.2). For details about the on-disk B-tree data structures, see [APFS On-Disk Structures](#5.1).

## Architecture Overview

The B-Tree Engine consists of a generic `BTree` class that handles different node types and provides search, iteration, and traversal capabilities. The system supports both fixed-size and variable-size key-value pairs, with specialized node classes handling the different storage formats.

```mermaid
graph TD
    subgraph "B-Tree Core Classes"
        BTree["BTree<br/>Generic B-tree implementation"]
        BTreeNode["BTreeNode<br/>Abstract node interface"]
        BTreeNodeFix["BTreeNodeFix<br/>Fixed-size key-value nodes"]
        BTreeNodeVar["BTreeNodeVar<br/>Variable-size key-value nodes"]
        BTreeEntry["BTreeEntry<br/>Key-value entry representation"]
        BTreeIterator["BTreeIterator<br/>Tree traversal iterator"]
    end
    
    subgraph "Specialized Implementations"
        ApfsNodeMapperBTree["ApfsNodeMapperBTree<br/>Object ID to physical address mapping"]
        CompareStdKey["CompareStdKey<br/>Standard key comparison function"]
        CompareOMapKey["CompareOMapKey<br/>Object map key comparison"]
    end
    
    subgraph "Storage Backend"
        ApfsContainer["ApfsContainer<br/>Block-level storage"]
        ApfsVolume["ApfsVolume<br/>Volume-level encryption"]
        Device["Device Interface<br/>Raw block access"]
    end
    
    BTree --> BTreeNode
    BTree --> BTreeEntry
    BTree --> BTreeIterator
    BTreeNode --> BTreeNodeFix
    BTreeNode --> BTreeNodeVar
    BTree --> ApfsContainer
    BTree --> ApfsVolume
    ApfsNodeMapperBTree --> BTree
    ApfsNodeMapperBTree --> CompareOMapKey
    BTree --> CompareStdKey
    ApfsContainer --> Device
    ApfsVolume --> Device
```

Sources: [ApfsLib/BTree.cpp:167-183](), [ApfsLib/ApfsNodeMapperBTree.cpp:24-54]()

## Core Classes and Relationships

### BTree Class

The `BTree` class is the main generic B-tree implementation that manages tree structure, node loading, and search operations:

| Member | Purpose | Key Methods |
|--------|---------|-------------|
| `m_container` | Container reference for block access | - |
| `m_volume` | Volume reference for encryption | - |
| `m_root_node` | Root node of the tree | `Init()`, `Lookup()` |
| `m_omap` | Object mapper for node resolution | `GetNode()` |
| `m_treeinfo` | Tree metadata and configuration | - |

The class provides these primary operations:
- `Init()` - Initialize tree with root object ID
- `Lookup()` - Find entries by key with comparison function
- `GetIterator()` - Create iterator for range queries
- `GetIteratorBegin()` - Create iterator from tree beginning

Sources: [ApfsLib/BTree.cpp:167-183](), [ApfsLib/BTree.cpp:185-207]()

### Node Type System

APFS B-tree nodes support two different storage formats determined by the `BTNODE_FIXED_KV_SIZE` flag:

```mermaid
graph TD
    subgraph "Node Creation Factory"
        CreateNode["BTreeNode::CreateNode()"]
        btn_flags["btn_flags & BTNODE_FIXED_KV_SIZE"]
    end
    
    subgraph "Fixed-Size Nodes"
        BTreeNodeFix["BTreeNodeFix"]
        kvoff_t["kvoff_t entries[]<br/>Fixed offset table"]
        FixedKeys["Fixed-size keys"]
        FixedVals["Fixed-size values"]
    end
    
    subgraph "Variable-Size Nodes"
        BTreeNodeVar["BTreeNodeVar"] 
        kvloc_t["kvloc_t entries[]<br/>Variable location table"]
        VarKeys["Variable-size keys"]
        VarVals["Variable-size values"]
    end
    
    CreateNode --> btn_flags
    btn_flags -->|"true"| BTreeNodeFix
    btn_flags -->|"false"| BTreeNodeVar
    BTreeNodeFix --> kvoff_t
    BTreeNodeFix --> FixedKeys
    BTreeNodeFix --> FixedVals
    BTreeNodeVar --> kvloc_t
    BTreeNodeVar --> VarKeys
    BTreeNodeVar --> VarVals
```

Sources: [ApfsLib/BTree.cpp:93-101](), [ApfsLib/BTree.cpp:107-111](), [ApfsLib/BTree.cpp:137-141]()

### BTreeEntry Structure

The `BTreeEntry` class represents a key-value pair extracted from a B-tree node:

```cpp
class BTreeEntry {
    const void* key;           // Pointer to key data
    const void* val;           // Pointer to value data  
    size_t key_len;           // Length of key
    size_t val_len;           // Length of value
    std::shared_ptr<BTreeNode> m_node;  // Reference to containing node
};
```

Sources: [ApfsLib/BTree.cpp:53-73]()

## Search and Lookup Operations

The B-tree engine supports multiple search modes through the `FindBin()` method:

| FindMode | Purpose | Behavior |
|----------|---------|----------|
| `EQ` | Exact match | Returns index if key found, -1 otherwise |
| `LE` | Less than or equal | Returns largest key ≤ search key |
| `LT` | Less than | Returns largest key < search key |
| `GE` | Greater than or equal | Returns smallest key ≥ search key |
| `GT` | Greater than | Returns smallest key > search key |

The search algorithm uses binary search with configurable comparison functions:

```mermaid
graph TD
    subgraph "Search Process"
        Lookup["BTree::Lookup()"]
        FindBin["FindBin() binary search"]
        CompareFunc["BTCompareFunc comparison"]
    end
    
    subgraph "Tree Traversal"
        RootNode["Root node"]
        IndexNodes["Index nodes<br/>(level > 0)"]
        LeafNodes["Leaf nodes<br/>(level = 0)"]
    end
    
    subgraph "Node Resolution"
        GetNode["GetNode()"]
        OmapLookup["Object mapper lookup"]
        BlockRead["Container block read"]
        Decrypt["Volume decryption"]
    end
    
    Lookup --> RootNode
    RootNode --> FindBin
    FindBin --> CompareFunc
    IndexNodes --> GetNode
    GetNode --> OmapLookup
    OmapLookup --> BlockRead
    BlockRead --> Decrypt
    Decrypt --> LeafNodes
    LeafNodes --> FindBin
```

Sources: [ApfsLib/BTree.cpp:209-269](), [ApfsLib/BTree.cpp:563-647]()

## Iterator System

The `BTreeIterator` class provides forward iteration through B-tree entries in sorted order:

### Iterator Operations

| Method | Purpose |
|--------|---------|
| `Setup()` | Initialize iterator at specific node/index |
| `next()` | Advance to next entry in sort order |
| `GetEntry()` | Retrieve current entry |
| `reset()` | Clear iterator state |

### Tree Navigation Algorithm

The iterator handles tree traversal by maintaining parent-child relationships:

```mermaid
graph TD
    subgraph "Iterator State"
        CurrentNode["m_node: current node"]
        CurrentIndex["m_index: current entry"]
        Tree["m_tree: tree reference"]
    end
    
    subgraph "Next Entry Algorithm"
        CheckIndex["index < entries_cnt()?"]
        AdvanceIndex["m_index++"]
        NextNode["next_node()"]
        NavigateUp["Navigate up to parent"]
        NavigateDown["Navigate down to leaf"]
    end
    
    CurrentNode --> CheckIndex
    CheckIndex -->|"Yes"| AdvanceIndex
    CheckIndex -->|"No"| NextNode
    NextNode --> NavigateUp
    NavigateUp --> NavigateDown
    NavigateDown --> CurrentNode
```

Sources: [ApfsLib/BTree.cpp:674-692](), [ApfsLib/BTree.cpp:711-759]()

## Object Mapping Specialization

The `ApfsNodeMapperBTree` class provides a specialized B-tree implementation for mapping object IDs to physical addresses:

### Object Map Structure

```mermaid
graph TD
    subgraph "Object Map Components"
        ApfsNodeMapperBTree["ApfsNodeMapperBTree"]
        omap_phys_t["omap_phys_t<br/>Object map header"]
        BTreeInstance["BTree instance<br/>Generic tree implementation"]
    end
    
    subgraph "Key-Value Format"
        omap_key_t["omap_key_t<br/>oid + xid"]
        omap_val_t["omap_val_t<br/>flags + size + paddr"]
        CompareOMapKey["CompareOMapKey()<br/>Comparison function"]
    end
    
    subgraph "Lookup Process"
        OIDRequest["Object ID + Transaction ID"]
        TreeLookup["BTree::Lookup()"]
        PhysicalAddr["Physical block address"]
    end
    
    ApfsNodeMapperBTree --> omap_phys_t
    ApfsNodeMapperBTree --> BTreeInstance
    BTreeInstance --> omap_key_t
    BTreeInstance --> omap_val_t
    BTreeInstance --> CompareOMapKey
    OIDRequest --> TreeLookup
    TreeLookup --> PhysicalAddr
```

### Object Map Lookup Process

The object mapper resolves logical object IDs to physical block addresses:

1. **Key Construction**: Combine object ID (`oid`) and transaction ID (`xid`) into `omap_key_t`
2. **Tree Search**: Use `BTree::Lookup()` with `CompareOMapKey()` comparison
3. **Result Validation**: Verify exact object ID match in returned entry
4. **Address Extraction**: Extract physical address and metadata from `omap_val_t`

Sources: [ApfsLib/ApfsNodeMapperBTree.cpp:83-137](), [ApfsLib/ApfsNodeMapperBTree.cpp:27-48]()

## Node Loading and Caching

The B-tree engine implements node loading with optional caching through the `GetNode()` method:

### Node Resolution Process

| Step | Operation | Source |
|------|-----------|---------|
| 1 | Check node cache (if enabled) | Cache lookup |
| 2 | Object mapper lookup | `m_omap->Lookup()` |
| 3 | Block read from container/volume | `ReadBlocks()` |
| 4 | Block verification | `VerifyBlock()` |
| 5 | Node object creation | `BTreeNode::CreateNode()` |
| 6 | Cache storage (if enabled) | Cache insertion |

```mermaid
graph TD
    subgraph "Node Loading Pipeline"
        GetNodeRequest["GetNode(oid)"]
        CacheCheck["Check node cache"]
        OmapLookup["Object mapper lookup"]
        BlockRead["Read block from storage"]
        Verify["Verify block integrity"]
        CreateNode["Create BTreeNode object"]
        CacheStore["Store in cache"]
    end
    
    GetNodeRequest --> CacheCheck
    CacheCheck -->|"Miss"| OmapLookup
    CacheCheck -->|"Hit"| CreateNode
    OmapLookup --> BlockRead
    BlockRead --> Verify
    Verify --> CreateNode
    CreateNode --> CacheStore
```

Sources: [ApfsLib/BTree.cpp:419-532]()

## Key Comparison Functions

The B-tree engine uses pluggable comparison functions to support different key formats:

### Standard Key Comparison

`CompareStdKey()` handles simple 64-bit integer keys:
- Treats keys as `uint64_t` values
- Returns -1, 0, or 1 for less than, equal, or greater than

### Object Map Key Comparison  

`CompareOMapKey()` handles compound object map keys:
- Primary comparison on object ID (`ok_oid`)
- Secondary comparison on transaction ID (`ok_xid`)
- Enables lookup of specific object versions

Sources: [ApfsLib/BTree.cpp:34-51](), [ApfsLib/ApfsNodeMapperBTree.cpp:27-48]()

---

# Page: Key Management & Encryption

# Key Management & Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/KeyMgmt.cpp](ApfsLib/KeyMgmt.cpp)
- [ApfsLib/KeyMgmt.h](ApfsLib/KeyMgmt.h)

</details>



This document covers the key management and encryption systems in the APFS FUSE implementation, specifically focusing on the `Keybag` and `KeyManager` classes that handle APFS volume encryption keys and their derivation. For information about the broader APFS container architecture, see [APFS Container System](#2.1). For details about volume management and initialization, see [APFS Volume Management](#2.2).

## Architecture Overview

The key management system consists of two primary components that work together to handle APFS encryption:

```mermaid
graph TD
    subgraph "Container Level"
        CONTAINER["ApfsContainer"]
        KEYMGR["KeyManager"]
        CONTAINER_BAG["Container Keybag"]
    end
    
    subgraph "Volume Level"
        VOLUME_BAG["Volume Keybag"]
        UNLOCK_RECS["Unlock Records"]
        PASSWORD_HINT["Password Hint"]
    end
    
    subgraph "Key Types"
        KEK["KEK (Key Encryption Key)"]
        VEK["VEK (Volume Encryption Key)"]
        DERIVED_KEY["Password-Derived Key"]
    end
    
    subgraph "Cryptographic Operations"
        PBKDF2["PBKDF2 Key Derivation"]
        RFC3394["RFC3394 Key Unwrapping"]
        AES_XTS["AES-XTS Block Encryption"]
    end
    
    CONTAINER --> KEYMGR
    KEYMGR --> CONTAINER_BAG
    KEYMGR --> VOLUME_BAG
    
    VOLUME_BAG --> UNLOCK_RECS
    VOLUME_BAG --> PASSWORD_HINT
    
    UNLOCK_RECS --> KEK
    CONTAINER_BAG --> VEK
    
    DERIVED_KEY --> PBKDF2
    PBKDF2 --> RFC3394
    RFC3394 --> KEK
    KEK --> VEK
    VEK --> AES_XTS
```

Sources: [ApfsLib/KeyMgmt.h:37-68](), [ApfsLib/KeyMgmt.cpp:383-404]()

## Keybag Class

The `Keybag` class manages collections of encryption keys stored in APFS keybag structures. It provides access to individual keys and supports key lookup operations.

### Core Operations

| Method | Purpose | Key Types Handled |
|--------|---------|-------------------|
| `Init()` | Initialize from `media_keybag_t` structure | All keybag types |
| `GetKeyCnt()` | Return number of keys in keybag | N/A |
| `GetKey()` | Get key by index | All types |
| `FindKey()` | Find key by UUID and type | VEK, KEK, Unlock Records |

### Key Types and Constants

The system handles several key types identified by tag values:

```mermaid
graph LR
    subgraph "Key Tags"
        VEK_TAG["KB_TAG_VOLUME_KEY (2)"]
        UNLOCK_TAG["KB_TAG_VOLUME_UNLOCK_RECORDS (3)"]
        HINT_TAG["KB_TAG_VOLUME_PASSPHRASE_HINT (4)"]
    end
    
    subgraph "Object Types"
        CONTAINER_OBJ["Container Keybag (0x6B657973)"]
        VOLUME_OBJ["APFS_VOL_KEYBAG_OBJ"]
    end
    
    VEK_TAG --> CONTAINER_OBJ
    UNLOCK_TAG --> VOLUME_OBJ
    HINT_TAG --> VOLUME_OBJ
```

Sources: [ApfsLib/KeyMgmt.cpp:182-194](), [ApfsLib/KeyMgmt.cpp:398](), [ApfsLib/KeyMgmt.cpp:422]()

### Internal Structure

The keybag implementation uses these key data structures:

- `kb_locker_t` - Main keybag container structure
- `keybag_entry_t` - Individual key entry with UUID, type, and encrypted data
- `prange_t` - Physical range reference for volume keybags

Sources: [ApfsLib/KeyMgmt.h:32-35](), [ApfsLib/KeyMgmt.cpp:83-135]()

## KeyManager Class

The `KeyManager` class orchestrates the entire key management process, from loading keybags to deriving volume encryption keys from user passwords.

### Initialization and State

```mermaid
graph TD
    INIT["KeyManager::Init()"]
    LOAD_CONTAINER["LoadKeybag() - Container"]
    CONTAINER_UUID["Store Container UUID"]
    VALIDATION["Set m_is_valid flag"]
    
    INIT --> LOAD_CONTAINER
    LOAD_CONTAINER --> CONTAINER_UUID
    CONTAINER_UUID --> VALIDATION
    
    LOAD_CONTAINER -.-> ENCRYPTED["Encrypted Keybag"]
    LOAD_CONTAINER -.-> UNENCRYPTED["Unencrypted Keybag"]
    UNENCRYPTED --> SET_FLAG["Set m_is_unencrypted = true"]
```

Sources: [ApfsLib/KeyMgmt.cpp:394-404](), [ApfsLib/KeyMgmt.cpp:610-651]()

### Key Derivation Process

The volume key derivation follows a multi-stage process involving both container and volume-level keybags:

```mermaid
sequenceDiagram
    participant User
    participant KeyManager
    participant ContainerBag
    participant VolumeBag
    participant Crypto
    
    User->>KeyManager: GetVolumeKey(uuid, password)
    KeyManager->>ContainerBag: FindKey(uuid, UNLOCK_RECORDS)
    ContainerBag-->>KeyManager: prange_t reference
    KeyManager->>VolumeBag: LoadKeybag(volume keybag)
    VolumeBag-->>KeyManager: KEK entries
    
    loop For each KEK
        KeyManager->>Crypto: PBKDF2_HMAC_SHA256(password, salt, iterations)
        Crypto-->>KeyManager: derived_key
        KeyManager->>Crypto: RFC3394_KeyUnwrap(wrapped_kek, derived_key)
        Crypto-->>KeyManager: kek (if password correct)
    end
    
    KeyManager->>ContainerBag: FindKey(uuid, VOLUME_KEY)
    ContainerBag-->>KeyManager: VEK entry
    KeyManager->>Crypto: RFC3394_KeyUnwrap(wrapped_vek, kek)
    Crypto-->>KeyManager: vek
    KeyManager-->>User: volume_encryption_key
```

Sources: [ApfsLib/KeyMgmt.cpp:434-565]()

### Key Structure Decoding

The system uses ASN.1 DER encoding for key storage and includes HMAC verification:

#### Key Header Structure
- `key_header_t` - Contains UUID, flags, and metadata
- HMAC verification using SHA-256 with embedded salt
- Support for hardware encryption flags

#### KEK (Key Encryption Key) Structure
- `kek_entry_t` - Wrapped KEK with PBKDF2 parameters
- Iteration count and salt for key derivation
- Support for both AES-128 and AES-256 modes

#### VEK (Volume Encryption Key) Structure  
- `vek_entry_t` - Wrapped volume key
- Special handling for FileVault/CoreStorage converted volumes
- SHA-256 extension for AES-128 keys

Sources: [ApfsLib/KeyMgmt.cpp:673-741](), [ApfsLib/KeyMgmt.cpp:16-49]()

## Block-Level Encryption

The `KeyManager` provides block-level decryption capabilities using AES-XTS mode:

### Decryption Process

```mermaid
graph LR
    BLOCKS["Encrypted Blocks"]
    VEK["Volume Encryption Key"]
    AES_XTS["AesXts::Decrypt()"]
    SECTOR_SIZE["512-byte sectors"]
    DECRYPTED["Decrypted Data"]
    
    BLOCKS --> AES_XTS
    VEK --> AES_XTS
    SECTOR_SIZE --> AES_XTS
    AES_XTS --> DECRYPTED
```

The decryption operates on 512-byte sectors with sequential unit numbers calculated as `block * (blocksize / 0x200)`.

Sources: [ApfsLib/KeyMgmt.cpp:653-671]()

## Password Management

The system provides password hint functionality and supports multiple KEK entries per volume:

### Password Hint Retrieval
- Located in volume unlock records keybag
- Tagged with `KB_TAG_VOLUME_PASSPHRASE_HINT` 
- Stored as plain text string

### Multiple KEK Support
- Volume can have multiple KEK entries for different passwords
- System attempts each KEK until successful unwrapping
- Supports both hardware and software encryption modes

Sources: [ApfsLib/KeyMgmt.cpp:407-432](), [ApfsLib/KeyMgmt.cpp:474-522]()

## Debug and Analysis Support

The key management system includes comprehensive debugging capabilities controlled by the `Dbg_Crypto` flag:

- Raw keybag structure dumping
- Key derivation step logging  
- HMAC verification status
- Unwrapped key display (with security warnings)

Sources: [ApfsLib/KeyMgmt.cpp:139-381](), [ApfsLib/KeyMgmt.cpp:438-511](), [ApfsLib/KeyMgmt.cpp:558-562]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsDump/Apfs.cpp](ApfsDump/Apfs.cpp)
- [ApfsDumpQuick/ApfsDumpQuick.cpp](ApfsDumpQuick/ApfsDumpQuick.cpp)
- [ApfsLib/BlockDumper.h](ApfsLib/BlockDumper.h)
- [ApfsLib/DeviceMac.cpp](ApfsLib/DeviceMac.cpp)
- [apfsfuse/ApfsFuse.cpp](apfsfuse/ApfsFuse.cpp)

</details>



This document covers the executable applications built on top of the APFS library core. These applications provide different interfaces for accessing APFS filesystems: a FUSE driver for mounting volumes, debugging tools for analysis, and block-level inspection utilities.

For detailed information about the underlying APFS implementation, see [Core Architecture](#2). For build system and development details, see [Development](#6).

## Application Architecture Overview

The apfs-fuse project provides four main executable applications, each serving different use cases for APFS filesystem access and analysis.

**Application Layer Architecture**

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI_MOUNT["CLI Mount Interface"]
        CLI_DUMP["CLI Analysis Interface"]
        FUSE_KERNEL["Linux VFS/FUSE Kernel"]
    end
    
    subgraph "Application Executables"
        APFS_FUSE["apfs-fuse<br/>Main FUSE Driver"]
        APFS_DUMP["apfs-dump<br/>Comprehensive Analysis"]
        APFS_DUMP_QUICK["apfs-dump-quick<br/>Quick Analysis"] 
        APFS_UTIL["apfsutil<br/>Volume Inspector"]
    end
    
    subgraph "Application Infrastructure"
        FUSE_OPS["fuse_lowlevel_ops<br/>FUSE Operation Handlers"]
        BLOCK_DUMPER["BlockDumper<br/>Structure Analysis Engine"]
        DUMPER["Dumper<br/>Container Analysis"]
    end
    
    subgraph "Core APFS Library"
        APFS_CONTAINER["ApfsContainer"]
        APFS_VOLUME["ApfsVolume"] 
        APFS_DIR["ApfsDir"]
        DEVICE["Device Abstraction"]
    end
    
    CLI_MOUNT --> APFS_FUSE
    CLI_DUMP --> APFS_DUMP
    CLI_DUMP --> APFS_DUMP_QUICK
    CLI_DUMP --> APFS_UTIL
    FUSE_KERNEL --> APFS_FUSE
    
    APFS_FUSE --> FUSE_OPS
    APFS_DUMP --> DUMPER
    APFS_DUMP_QUICK --> BLOCK_DUMPER
    
    FUSE_OPS --> APFS_CONTAINER
    FUSE_OPS --> APFS_VOLUME
    FUSE_OPS --> APFS_DIR
    
    DUMPER --> APFS_CONTAINER
    BLOCK_DUMPER --> APFS_CONTAINER
    
    APFS_CONTAINER --> DEVICE
    APFS_VOLUME --> DEVICE
    APFS_DIR --> DEVICE
```

Sources: [apfsfuse/ApfsFuse.cpp:1-963](), [ApfsDump/Apfs.cpp:1-483](), [ApfsDumpQuick/ApfsDumpQuick.cpp:1-202]()

## Core Applications

### FUSE Driver (`apfs-fuse`)

The main application provides FUSE-based mounting of APFS volumes as read-only filesystems. The driver implements the complete FUSE low-level interface through function pointers in the `fuse_lowlevel_ops` structure.

| FUSE Operation | Handler Function | Purpose |
|----------------|------------------|---------|
| `getattr` | `apfs_getattr` | File/directory attributes |
| `lookup` | `apfs_lookup` | Name to inode resolution |
| `read` | `apfs_read` | File content reading |
| `readdir` | `apfs_readdir` | Directory listing |
| `open` | `apfs_open` | File opening |
| `getxattr` | `apfs_getxattr` | Extended attributes |
| `readlink` | `apfs_readlink` | Symbolic link resolution |

The driver supports comprehensive command-line configuration including volume selection, encryption passwords, snapshot mounting, and fusion drive handling.

Sources: [apfsfuse/ApfsFuse.cpp:64-753](), [apfsfuse/ApfsFuse.cpp:713-963]()

### Debugging Tools

#### apfs-dump
Comprehensive container and volume analysis tool that performs deep inspection of APFS structures. Uses the `Dumper` class to systematically analyze all container components and generate detailed reports.

#### apfs-dump-quick  
Streamlined analysis tool focused on current filesystem state. Uses `BlockDumper` directly to provide rapid container overview without exhaustive scanning.

Both tools support fusion drive configurations and automatically detect APFS partitions within GPT partition tables.

Sources: [ApfsDump/Apfs.cpp:349-481](), [ApfsDumpQuick/ApfsDumpQuick.cpp:48-202]()

### Block Analysis System

The `BlockDumper` class provides the foundation for APFS structure analysis across all debugging tools. It implements type-specific dump functions for every APFS block type:

| Block Type | Dump Function | Purpose |
|------------|---------------|---------|
| `APSB` | `DumpBlk_APSB` | APFS superblocks |
| `NXSB` | `DumpBlk_NXSB` | Container superblocks |
| `OM` | `DumpBlk_OM` | Object maps |
| `SM` | `DumpBlk_SM` | Space managers |
| B-tree nodes | `DumpBTNode_0` | Filesystem trees |

Sources: [ApfsLib/BlockDumper.h:36-117]()

## Application Integration

**FUSE Driver Integration Flow**

```mermaid
graph TD
    subgraph "FUSE Request Processing"
        KERNEL_REQ["Kernel VFS Request"]
        FUSE_SESSION["fuse_session"]
        FUSE_DISPATCH["fuse_lowlevel_ops dispatch"]
    end
    
    subgraph "APFS FUSE Handlers"
        APFS_GETATTR["apfs_getattr()"]
        APFS_LOOKUP["apfs_lookup()"]
        APFS_READ["apfs_read()"]
        APFS_READDIR["apfs_readdir()"]
    end
    
    subgraph "APFS Core Operations"
        APFS_DIR_GETINODE["ApfsDir::GetInode()"]
        APFS_DIR_LOOKUPNAME["ApfsDir::LookupName()"]
        APFS_DIR_READFILE["ApfsDir::ReadFile()"]
        APFS_DIR_LISTDIRECTORY["ApfsDir::ListDirectory()"]
    end
    
    subgraph "Global State"
        G_CONTAINER["g_container<br/>ApfsContainer*"]
        G_VOLUME["g_volume<br/>ApfsVolume*"]
        G_DISK_MAIN["g_disk_main<br/>Device*"]
    end
    
    KERNEL_REQ --> FUSE_SESSION
    FUSE_SESSION --> FUSE_DISPATCH
    
    FUSE_DISPATCH --> APFS_GETATTR
    FUSE_DISPATCH --> APFS_LOOKUP  
    FUSE_DISPATCH --> APFS_READ
    FUSE_DISPATCH --> APFS_READDIR
    
    APFS_GETATTR --> APFS_DIR_GETINODE
    APFS_LOOKUP --> APFS_DIR_LOOKUPNAME
    APFS_READ --> APFS_DIR_READFILE
    APFS_READDIR --> APFS_DIR_LISTDIRECTORY
    
    APFS_DIR_GETINODE --> G_VOLUME
    APFS_DIR_LOOKUPNAME --> G_VOLUME
    APFS_DIR_READFILE --> G_VOLUME
    APFS_DIR_LISTDIRECTORY --> G_VOLUME
    
    G_VOLUME --> G_CONTAINER
    G_CONTAINER --> G_DISK_MAIN
```

The FUSE driver maintains global state through static variables that persist for the lifetime of the mount. The `main()` function initializes these globals and enters the FUSE event loop, while individual operation handlers access the APFS core library through the global `ApfsVolume` instance.

Sources: [apfsfuse/ApfsFuse.cpp:64-78](), [apfsfuse/ApfsFuse.cpp:252-625](), [apfsfuse/ApfsFuse.cpp:891-908]()

## Command Line Interface

All applications follow consistent patterns for device specification and option handling:

**Common Options Across Applications**

| Option | Applications | Purpose |
|--------|-------------|---------|
| Device path | All | Primary storage device |
| `-f <device>` | All except apfsutil | Secondary device for fusion drives |
| `-v <id>` | apfs-fuse, apfsutil | Volume ID selection |
| `-r <pass>` | apfs-fuse | Volume encryption password |
| `-d <level>` | apfs-fuse | Debug output level |

The applications use different initialization sequences but share common device discovery logic through `Device::OpenDevice()` and GPT partition detection via `GptPartitionMap`.

Sources: [apfsfuse/ApfsFuse.cpp:633-660](), [ApfsDump/Apfs.cpp:342-347](), [ApfsDumpQuick/ApfsDumpQuick.cpp:48-67]()

---

# Page: FUSE Driver

# FUSE Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apfsfuse/ApfsFuse.cpp](apfsfuse/ApfsFuse.cpp)

</details>



The FUSE Driver provides the primary user interface for mounting APFS volumes as read-only filesystems on Linux and macOS systems. It implements FUSE (Filesystem in Userspace) low-level operations that translate filesystem requests into APFS-specific operations using the core APFS library components.

This document covers the `apfs-fuse` executable implementation, command-line interface, and FUSE operation handlers. For details about the underlying APFS data structures, see [APFS On-Disk Structures](#5.1). For information about the core APFS library components used by the driver, see [Core Architecture](#2).

## Architecture Overview

The FUSE driver acts as a bridge between the operating system's VFS layer and the APFS library components. It maintains global state for the mounted container and volume, and translates FUSE callbacks into APFS operations.

### FUSE Integration Architecture

```mermaid
graph TD
    subgraph "Operating System"
        VFS["VFS Layer"]
        FUSE_KERNEL["FUSE Kernel Module"]
    end
    
    subgraph "FUSE Driver Process"
        FUSE_SESSION["fuse_session"]
        FUSE_OPS["fuse_lowlevel_ops"]
        MAIN["main()"]
        GLOBALS["Global State"]
    end
    
    subgraph "FUSE Operation Handlers"
        GETATTR["apfs_getattr()"]
        LOOKUP["apfs_lookup()"]
        READ["apfs_read()"]
        READDIR["apfs_readdir()"]
        OPEN["apfs_open()"]
        OPENDIR["apfs_opendir()"]
        OTHER_OPS["Other Operations..."]
    end
    
    subgraph "APFS Core Components"
        CONTAINER["g_container (ApfsContainer*)"]
        VOLUME["g_volume (ApfsVolume*)"]
        APFS_DIR["ApfsDir"]
        DEVICE["g_disk_main (Device*)"]
    end
    
    subgraph "File/Directory State"
        FILE_STRUCT["File struct"]
        DIR_STRUCT["Directory struct"]
    end
    
    VFS --> FUSE_KERNEL
    FUSE_KERNEL --> FUSE_SESSION
    FUSE_SESSION --> FUSE_OPS
    FUSE_OPS --> GETATTR
    FUSE_OPS --> LOOKUP
    FUSE_OPS --> READ
    FUSE_OPS --> READDIR
    FUSE_OPS --> OPEN
    FUSE_OPS --> OPENDIR
    FUSE_OPS --> OTHER_OPS
    
    MAIN --> GLOBALS
    MAIN --> CONTAINER
    MAIN --> VOLUME
    
    GETATTR --> APFS_DIR
    LOOKUP --> APFS_DIR
    READ --> APFS_DIR
    READDIR --> APFS_DIR
    
    OPEN --> FILE_STRUCT
    OPENDIR --> DIR_STRUCT
    
    APFS_DIR --> VOLUME
    VOLUME --> CONTAINER
    CONTAINER --> DEVICE
```

Sources: [apfsfuse/ApfsFuse.cpp:64-78](), [apfsfuse/ApfsFuse.cpp:733-753]()

## Global State Management

The FUSE driver maintains several global variables that represent the mounted APFS system state:

| Variable | Type | Purpose |
|----------|------|---------|
| `g_container` | `ApfsContainer*` | Primary container instance |
| `g_volume` | `ApfsVolume*` | Mounted volume instance |
| `g_disk_main` | `Device*` | Primary storage device |
| `g_disk_tier2` | `Device*` | Secondary device for Fusion drives |
| `g_vol_id` | `unsigned int` | Selected volume ID |
| `g_uid`, `g_gid` | `uid_t`, `gid_t` | Override user/group IDs |
| `g_password` | `std::string` | Volume encryption password |
| `g_snap_xid` | `xid_t` | Snapshot transaction ID |

Sources: [apfsfuse/ApfsFuse.cpp:65-77]()

## FUSE Operations Implementation

The driver implements the FUSE low-level operations interface through a `fuse_lowlevel_ops` structure. Each operation handler translates FUSE requests into APFS library calls.

### Core FUSE Operations Mapping

```mermaid
graph LR
    subgraph "FUSE Operations"
        GETATTR_OP["getattr"]
        LOOKUP_OP["lookup"]
        OPEN_OP["open"]
        READ_OP["read"]
        READDIR_OP["readdir"]
        OPENDIR_OP["opendir"]
        GETXATTR_OP["getxattr"]
        LISTXATTR_OP["listxattr"]
        READLINK_OP["readlink"]
        STATFS_OP["statfs"]
    end
    
    subgraph "Handler Functions"
        GETATTR_FUNC["apfs_getattr()"]
        LOOKUP_FUNC["apfs_lookup()"]
        OPEN_FUNC["apfs_open()"]
        READ_FUNC["apfs_read()"]
        READDIR_FUNC["apfs_readdir()"]
        OPENDIR_FUNC["apfs_opendir()"]
        GETXATTR_FUNC["apfs_getxattr()"]
        LISTXATTR_FUNC["apfs_listxattr()"]
        READLINK_FUNC["apfs_readlink()"]
        STATFS_FUNC["apfs_statfs()"]
    end
    
    subgraph "APFS Library Calls"
        GET_INODE["dir.GetInode()"]
        LOOKUP_NAME["dir.LookupName()"]
        READ_FILE["dir.ReadFile()"]
        LIST_DIR["dir.ListDirectory()"]
        GET_ATTR["dir.GetAttribute()"]
        LIST_ATTRS["dir.ListAttributes()"]
        DECOMP_FILE["DecompressFile()"]
    end
    
    GETATTR_OP --> GETATTR_FUNC
    LOOKUP_OP --> LOOKUP_FUNC
    OPEN_OP --> OPEN_FUNC
    READ_OP --> READ_FUNC
    READDIR_OP --> READDIR_FUNC
    OPENDIR_OP --> OPENDIR_FUNC
    GETXATTR_OP --> GETXATTR_FUNC
    LISTXATTR_OP --> LISTXATTR_FUNC
    READLINK_OP --> READLINK_FUNC
    STATFS_OP --> STATFS_FUNC
    
    GETATTR_FUNC --> GET_INODE
    LOOKUP_FUNC --> LOOKUP_NAME
    OPEN_FUNC --> GET_INODE
    READ_FUNC --> READ_FILE
    READDIR_FUNC --> LIST_DIR
    GETXATTR_FUNC --> GET_ATTR
    LISTXATTR_FUNC --> LIST_ATTRS
    OPEN_FUNC --> DECOMP_FILE
    READLINK_FUNC --> GET_ATTR
```

Sources: [apfsfuse/ApfsFuse.cpp:734-753]()

### File and Directory Handle Management

The driver uses custom structures to maintain state for open files and directories:

#### File Structure
The `File` struct manages open file state, including compressed file handling:

```cpp
struct File {
    ApfsDir::Inode ino;              // File inode information
    std::vector<uint8_t> decomp_data; // Decompressed data cache
    bool IsCompressed() const;        // Check compression status
};
```

#### Directory Structure
The `Directory` struct caches directory listings to improve performance:

```cpp
struct Directory {
    std::vector<char> dirbuf; // Cached directory entries
};
```

Sources: [apfsfuse/ApfsFuse.cpp:79-96]()

## Command-Line Interface

The FUSE driver supports extensive command-line options for controlling mount behavior and debugging.

### Primary Options

| Option | Parameter | Description |
|--------|-----------|-------------|
| `-d` | level | Enable debug output levels |
| `-f` | device | Secondary device for Fusion drives |
| `-o` | options | Additional mount options |
| `-v` | volume-id | Volume ID to mount |
| `-r` | passphrase | Volume encryption password |
| `-s` | offset | Container byte offset |
| `-p` | partition | Partition ID containing container |
| `-l` | none | Enable lax mode for corrupt data |

### Mount Options (-o)

| Option | Description |
|--------|-------------|
| `uid=N` | Override file owner UID |
| `gid=N` | Override file group GID |
| `vol=N` | Volume ID (same as -v) |
| `blksize=N` | Physical block size |
| `pass=...` | Volume password (same as -r) |
| `xid=N` | Mount specific transaction ID |
| `snap=N` | Mount snapshot by ID |

Sources: [apfsfuse/ApfsFuse.cpp:633-660](), [apfsfuse/ApfsFuse.cpp:676-711]()

## Initialization Process

The driver initialization follows a specific sequence to establish the APFS mount:

### Initialization Flow

```mermaid
graph TD
    START["main() entry"]
    PARSE_ARGS["Parse command-line arguments"]
    SETUP_FUSE_ARGS["Setup FUSE arguments"]
    OPEN_DEVICES["Open storage devices"]
    CHECK_GPT["Check GPT partition table"]
    FIND_PARTITION["Find APFS partition"]
    CREATE_CONTAINER["Create ApfsContainer"]
    INIT_CONTAINER["container->Init(g_xid)"]
    GET_VOLUME["container->GetVolume()"]
    CREATE_SESSION["Create FUSE session"]
    MOUNT["fuse_session_mount()"]
    EVENT_LOOP["fuse_session_loop()"]
    CLEANUP["Cleanup resources"]
    
    START --> PARSE_ARGS
    PARSE_ARGS --> SETUP_FUSE_ARGS
    SETUP_FUSE_ARGS --> OPEN_DEVICES
    OPEN_DEVICES --> CHECK_GPT
    CHECK_GPT --> FIND_PARTITION
    FIND_PARTITION --> CREATE_CONTAINER
    CREATE_CONTAINER --> INIT_CONTAINER
    INIT_CONTAINER --> GET_VOLUME
    GET_VOLUME --> CREATE_SESSION
    CREATE_SESSION --> MOUNT
    MOUNT --> EVENT_LOOP
    EVENT_LOOP --> CLEANUP
```

### Key Initialization Steps

1. **Device Opening**: Uses `Device::OpenDevice()` to access storage
2. **Partition Detection**: `GptPartitionMap` locates APFS partitions
3. **Container Creation**: Instantiates `ApfsContainer` with device parameters
4. **Volume Access**: Retrieves specific volume with optional password
5. **FUSE Setup**: Creates session and registers operation handlers

Sources: [apfsfuse/ApfsFuse.cpp:818-909](), [apfsfuse/ApfsFuse.cpp:932-949]()

## File Operations Implementation

### File Attribute Handling

The `apfs_getattr` function converts APFS inode information to POSIX `stat` structures:

- Handles compressed files through decompression headers
- Manages timestamp conversion from APFS nanosecond format
- Supports user/group ID override options
- Processes special file types (directories, symlinks, devices)

### File Reading

The `apfs_read` function handles both compressed and uncompressed files:

- **Uncompressed files**: Direct `ApfsDir::ReadFile()` calls
- **Compressed files**: Uses cached decompressed data from file handle
- Implements proper bounds checking and partial reads

### Directory Operations

Directory listing is optimized through caching in the `Directory` structure:

- Initial `apfs_readdir` call populates the cache via `ApfsDir::ListDirectory()`
- Subsequent calls serve data from the cached buffer
- Uses `fuse_add_direntry()` for proper FUSE directory format

Sources: [apfsfuse/ApfsFuse.cpp:98-231](), [apfsfuse/ApfsFuse.cpp:394-449](), [apfsfuse/ApfsFuse.cpp:464-495](), [apfsfuse/ApfsFuse.cpp:521-565]()

## Extended Attributes Support

The driver provides comprehensive extended attribute support through three operations:

- `apfs_getxattr`: Retrieves specific attribute values
- `apfs_listxattr`: Lists all available attribute names  
- Platform-specific implementations for Linux and macOS

Special handling for system attributes like:
- `com.apple.decmpfs`: Compression metadata
- `com.apple.ResourceFork`: Resource fork data
- `com.apple.fs.symlink`: Symbolic link targets

Sources: [apfsfuse/ApfsFuse.cpp:276-357](), [apfsfuse/ApfsFuse.cpp:567-578]()

## Error Handling and Debugging

The driver implements comprehensive error handling and debugging features:

### Debug Levels
- Uses global `g_debug` flags for conditional logging  
- Supports multiple debug categories (Info, Compression, etc.)
- Debug output controlled via `-d` command-line option

### Lax Mode
- Optional `-l` flag enables lax mode for handling corrupt data
- Allows partial functionality when strict validation fails
- Useful for forensic analysis of damaged volumes

### Error Responses
- Proper FUSE error codes (ENOENT, EACCES, EIO, etc.)
- Graceful handling of unsupported compression algorithms
- Resource cleanup on initialization failures

Sources: [apfsfuse/ApfsFuse.cpp:174-184](), [apfsfuse/ApfsFuse.cpp:437-443](), [apfsfuse/ApfsFuse.cpp:785-787]()

---

# Page: Debugging Tools

# Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsDump/Apfs.cpp](ApfsDump/Apfs.cpp)
- [ApfsDumpQuick/ApfsDumpQuick.cpp](ApfsDumpQuick/ApfsDumpQuick.cpp)
- [ApfsLib/ApfsVolume.h](ApfsLib/ApfsVolume.h)
- [ApfsLib/BlockDumper.h](ApfsLib/BlockDumper.h)
- [ApfsLib/DeviceMac.cpp](ApfsLib/DeviceMac.cpp)
- [ApfsUtil/ApfsUtil.cpp](ApfsUtil/ApfsUtil.cpp)

</details>



This document covers the debugging and analysis tools built on top of the APFS library for inspecting APFS containers, volumes, and internal structures. These tools provide different levels of detail and functionality for reverse engineering, troubleshooting, and understanding APFS filesystems.

For information about the underlying block analysis infrastructure used by these tools, see [Block Analysis System](#3.3). For details about the core APFS implementation these tools operate on, see [Core Architecture](#2).

## Overview

The apfs-fuse project provides three primary debugging tools, each serving different analysis needs:

| Tool | Purpose | Detail Level | Primary Use Case |
|------|---------|--------------|------------------|
| `apfs-dump` | Comprehensive container analysis | Full | Reverse engineering, complete structure analysis |
| `apfs-dump-quick` | Fast container overview | Moderate | Quick debugging, current state inspection |
| `apfsutil` | Volume information display | Basic | Container info, volume enumeration, snapshot listing |

## Tool Architecture

```mermaid
graph TD
    subgraph "Command Line Tools"
        DUMP[apfs-dump]
        QUICK[apfs-dump-quick] 
        UTIL[apfsutil]
    end
    
    subgraph "Analysis Infrastructure"
        DUMPER["Dumper<br/>(ApfsDump/Dumper.h)"]
        BD["BlockDumper<br/>(ApfsLib/BlockDumper.h)"]
    end
    
    subgraph "Core APFS Library"
        CONTAINER["ApfsContainer"]
        VOLUME["ApfsVolume"]
        GPT["GptPartitionMap"]
        DEVICE["Device"]
    end
    
    subgraph "Output Formats"
        MAPFILE["Block Map Files<br/>(.txt)"]
        DUMPFILE["Structure Dumps<br/>(.txt)"]
        CONSOLE["Console Output"]
    end
    
    DUMP --> DUMPER
    QUICK --> BD
    UTIL --> CONSOLE
    
    DUMPER --> CONTAINER
    BD --> CONTAINER
    UTIL --> CONTAINER
    
    CONTAINER --> VOLUME
    CONTAINER --> GPT
    CONTAINER --> DEVICE
    
    DUMPER --> MAPFILE
    DUMPER --> DUMPFILE
    BD --> DUMPFILE
    
    style DUMP fill:#ffcccc
    style QUICK fill:#ccffcc  
    style UTIL fill:#ccccff
```

Sources: [ApfsDump/Apfs.cpp:1-483](), [ApfsDumpQuick/ApfsDumpQuick.cpp:1-202](), [ApfsUtil/ApfsUtil.cpp:1-156]()

## apfs-dump: Comprehensive Analysis Tool

The `apfs-dump` tool provides the most detailed analysis capabilities, designed for reverse engineering and complete structure examination.

### Command Line Interface

```bash
# Single device analysis
apfs-dump [-map mapfile.txt] file.img output.txt

# Fusion drive analysis  
apfs-dump [-map mapfile.txt] -fusion main.img tier2.img output.txt
```

### Core Implementation

The tool uses the `Dumper` class to orchestrate comprehensive analysis:

```mermaid
graph LR
    subgraph "Command Processing"
        ARGS["Argument Parsing"]
        DEVOPEN["Device::OpenDevice()"]
        DUMPINIT["Dumper::Initialize()"]
    end
    
    subgraph "Analysis Phases"
        MAPGEN["DumpBlockList()<br/>(Optional Map Generation)"]
        CONTAINERANA["DumpContainer()<br/>(Full Analysis)"] 
    end
    
    subgraph "Device Support"
        MAIN["Main Device"]
        TIER2["Tier2 Device<br/>(Fusion)"]
        GPT["GPT Detection"]
    end
    
    ARGS --> DEVOPEN
    DEVOPEN --> MAIN
    DEVOPEN --> TIER2
    MAIN --> GPT
    GPT --> DUMPINIT
    DUMPINIT --> MAPGEN
    MAPGEN --> CONTAINERANA
    
    style MAPGEN fill:#ffffcc
    style CONTAINERANA fill:#ffccff
```

Sources: [ApfsDump/Apfs.cpp:349-481]()

Key features implemented in [ApfsDump/Apfs.cpp:349-481]():
- **Fusion Drive Support**: Handles both main and tier2 devices via `-fusion` flag
- **GPT Partition Detection**: Automatic APFS partition location using `GptPartitionMap`
- **Signal Handling**: Graceful interruption with Ctrl+C via `ctrl_c_handler()` 
- **Map File Generation**: Optional block mapping output with `-map` parameter
- **Debug Mode**: Sets `g_debug = 255` for maximum verbosity

## apfs-dump-quick: Fast Analysis Tool

The `apfs-dump-quick` tool provides rapid container inspection with focused output, optimized for debugging current filesystem state.

### Command Line Interface

```bash
# Single device quick dump
apfs-dump-quick <main-device> <Logfile.txt>

# Fusion drive quick dump
apfs-dump-quick <main-device> -f <fusion-device> <Logfile.txt>
```

### Implementation Flow

```mermaid
graph TD
    subgraph "Initialization"
        DEVOPEN["Device::OpenDevice()"]
        GPTCHECK["GptPartitionMap::LoadAndVerify()"]
        CONTAINERINIT["ApfsContainer::Init()"]
    end
    
    subgraph "Analysis Loop"
        CONTAINERDUMP["container->dump(bd)"]
        VOLLOOP["Volume Loop<br/>(0 to NX_MAX_FILE_SYSTEMS)"]
        VOLDUMP["vol->dump(bd)"]
    end
    
    subgraph "Output"
        BD["BlockDumper(st)"]
        LOGFILE["Output Log File"]
    end
    
    DEVOPEN --> GPTCHECK
    GPTCHECK --> CONTAINERINIT
    CONTAINERINIT --> BD
    BD --> CONTAINERDUMP
    CONTAINERDUMP --> VOLLOOP
    VOLLOOP --> VOLDUMP
    VOLDUMP --> LOGFILE
    
    style CONTAINERDUMP fill:#ccffcc
    style VOLDUMP fill:#ffcccc
```

Sources: [ApfsDumpQuick/ApfsDumpQuick.cpp:32-201]()

Key implementation details from [ApfsDumpQuick/ApfsDumpQuick.cpp:125-158]():
- **Container Dumping**: Calls `container->dump(bd)` for container-level analysis
- **Volume Iteration**: Loops through all possible volumes using `NX_MAX_FILE_SYSTEMS`
- **Volume Dumping**: Calls `vol->dump(bd)` for each discovered volume
- **BlockDumper Integration**: Uses `BlockDumper` class for formatted output

## apfsutil: Volume Inspector

The `apfsutil` tool provides essential container and volume information in a user-friendly format, ideal for quick system inspection.

### Command Line Interface

```bash
apfsutil [device]
```

### Output Information

```mermaid
graph TD
    subgraph "Device Analysis"
        GPT["GPT Partition Detection<br/>gpt.LoadAndVerify()"]
        PARTLIST["Partition Listing<br/>gpt.ListEntries()"]
        APFSPART["APFS Partition Location<br/>gpt.FindFirstAPFSPartition()"]
    end
    
    subgraph "Container Analysis"  
        CONTAINERINIT["ApfsContainer::Init()"]
        VOLINFO["Volume Information Loop<br/>(0 to NX_MAX_FILE_SYSTEMS)"]
    end
    
    subgraph "Volume Details"
        UUID["Volume UUID<br/>print_apfs_uuid()"]
        ROLE["Volume Role<br/>print_role()"]
        NAME["Volume Name"]
        CAPACITY["Capacity Information"]
        FILEVAULT["FileVault Status<br/>print_filevault()"]
        SNAPSHOTS["Snapshot Enumeration<br/>BTree snap_tree"]
    end
    
    GPT --> PARTLIST
    PARTLIST --> APFSPART
    APFSPART --> CONTAINERINIT
    CONTAINERINIT --> VOLINFO
    VOLINFO --> UUID
    UUID --> ROLE
    ROLE --> NAME
    NAME --> CAPACITY
    CAPACITY --> FILEVAULT
    FILEVAULT --> SNAPSHOTS
    
    style UUID fill:#ffffcc
    style SNAPSHOTS fill:#ccffff
```

Sources: [ApfsUtil/ApfsUtil.cpp:55-156]()

### Volume Role Detection

The tool includes comprehensive volume role identification via `print_role()` function [ApfsUtil/ApfsUtil.cpp:17-45]():

| Role Value | Description | Use Case |
|------------|-------------|----------|
| `0x01` | System | macOS system volume |
| `0x02` | User | User data volume |
| `0x04` | Recovery | Recovery partition |
| `0x08` | VM | Virtual machine storage |
| `0x10` | Preboot | Boot support files |
| `0x20` | Installer | Installation media |

### Snapshot Enumeration

For volumes with snapshots, the tool enumerates them using the snapshot metadata tree [ApfsUtil/ApfsUtil.cpp:119-138]():

```mermaid
graph LR
    subgraph "Snapshot Detection"
        SNAPOID["apfs_snap_meta_tree_oid"]
        BTREE["BTree snap_tree"]
        ITERATOR["BTreeIterator it"]
    end
    
    subgraph "Metadata Processing"
        SNAPKEY["j_snap_metadata_key_t"]
        SNAPVAL["j_snap_metadata_val_t"] 
        OBJTYPE["APFS_TYPE_SNAP_METADATA"]
    end
    
    subgraph "Output"
        SNAPID["Snapshot ID"]
        SNAPNAME["Snapshot Name"]
    end
    
    SNAPOID --> BTREE
    BTREE --> ITERATOR
    ITERATOR --> SNAPKEY
    SNAPKEY --> SNAPVAL
    SNAPVAL --> OBJTYPE
    OBJTYPE --> SNAPID
    SNAPID --> SNAPNAME
```

Sources: [ApfsUtil/ApfsUtil.cpp:119-138]()

## Debug Output Control

All debugging tools use the global `g_debug` variable to control verbosity levels:

| Tool | Debug Level | Purpose |
|------|-------------|---------|
| `apfs-dump` | `255` | Maximum verbosity for complete analysis |
| `apfs-dump-quick` | `255` | Maximum verbosity for debugging |
| `apfsutil` | `0` | Minimal output for clean user interface |

Sources: [ApfsDump/Apfs.cpp:416](), [ApfsDumpQuick/ApfsDumpQuick.cpp:69](), [ApfsUtil/ApfsUtil.cpp:64]()

## Integration with Core Library

```mermaid
graph TB
    subgraph "Debugging Tools Layer"
        TOOLSDUMP["apfs-dump"]
        TOOLSQUICK["apfs-dump-quick"]
        TOOLSUTIL["apfsutil"]
    end
    
    subgraph "Analysis Infrastructure"
        DUMPERCLASS["Dumper Class"]
        BLOCKDUMPER["BlockDumper"]
    end
    
    subgraph "APFS Core Library"
        APFSCONTAINER["ApfsContainer"]
        APFSVOLUME["ApfsVolume"]
        BTREE["BTree"]
        DEVICE["Device"]
        GPT["GptPartitionMap"]
    end
    
    subgraph "Device Abstraction"
        DEVLINUX["DeviceLinux"]
        DEVMAC["DeviceMac"] 
        DEVDMG["DeviceDMG"]
    end
    
    TOOLSDUMP --> DUMPERCLASS
    TOOLSQUICK --> BLOCKDUMPER
    TOOLSUTIL --> APFSCONTAINER
    
    DUMPERCLASS --> APFSCONTAINER
    BLOCKDUMPER --> APFSCONTAINER
    
    APFSCONTAINER --> APFSVOLUME
    APFSCONTAINER --> DEVICE
    APFSCONTAINER --> GPT
    APFSVOLUME --> BTREE
    
    DEVICE --> DEVLINUX
    DEVICE --> DEVMAC
    DEVICE --> DEVDMG
    
    style TOOLSDUMP fill:#ffcccc
    style TOOLSQUICK fill:#ccffcc
    style TOOLSUTIL fill:#ccccff
```

Sources: [ApfsDump/Apfs.cpp:1-483](), [ApfsDumpQuick/ApfsDumpQuick.cpp:1-202](), [ApfsUtil/ApfsUtil.cpp:1-156]()

---

# Page: Block Analysis System

# Block Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsDump/Dumper.cpp](ApfsDump/Dumper.cpp)
- [ApfsDump/Dumper.h](ApfsDump/Dumper.h)
- [ApfsLib/BlockDumper.cpp](ApfsLib/BlockDumper.cpp)
- [ApfsLib/CheckPointMap.cpp](ApfsLib/CheckPointMap.cpp)
- [ApfsLib/CheckPointMap.h](ApfsLib/CheckPointMap.h)
- [ApfsLib/DeviceSparseImage.cpp](ApfsLib/DeviceSparseImage.cpp)

</details>



## Purpose and Scope

The Block Analysis System provides comprehensive infrastructure for analyzing, interpreting, and dumping APFS disk structures in human-readable format. This system enables detailed examination of APFS blocks, B-tree nodes, metadata structures, and file system objects for debugging and reverse engineering purposes.

This system is primarily used by debugging tools covered in [Debugging Tools](#3.2). For information about the underlying APFS data structures being analyzed, see [APFS On-Disk Structures](#5.1).

## Core Components

The Block Analysis System consists of several key components that work together to provide detailed block-level analysis:

```mermaid
graph TD
    subgraph "Block Analysis System"
        BD["BlockDumper"]
        D["Dumper"]
        CPM["CheckPointMap"]
        FD["Flag Descriptors"]
    end
    
    subgraph "Applications"
        DUMP["apfs-dump"]
        QUICK["apfs-dump-quick"]
        UTIL["apfsutil"]
    end
    
    subgraph "Core APFS"
        CONTAINER["ApfsContainer"]
        VOL["ApfsVolume"]
        DEVICE["Device"]
    end
    
    subgraph "Output"
        STDOUT["Standard Output"]
        FILES["Output Files"]
    end
    
    DUMP --> D
    QUICK --> D
    UTIL --> BD
    
    D --> BD
    D --> CPM
    D --> CONTAINER
    D --> DEVICE
    
    BD --> FD
    BD --> STDOUT
    BD --> FILES
    
    CPM --> CONTAINER
```

Sources: [ApfsLib/BlockDumper.cpp:1-390](), [ApfsDump/Dumper.h:1-41](), [ApfsDump/Dumper.cpp:1-476]()

### BlockDumper Class

The `BlockDumper` class is the core component responsible for analyzing individual APFS blocks and generating formatted output. It provides block-type-specific analysis and human-readable formatting.

| Method | Purpose | Block Types Handled |
|--------|---------|-------------------|
| `DumpNode` | Main entry point for block analysis | All APFS block types |
| `DumpBTNode` | B-tree node analysis | B-tree nodes and roots |
| `DumpBlk_NXSB` | NX superblock analysis | Container superblocks |
| `DumpBlk_APSB` | APFS superblock analysis | Volume superblocks |
| `DumpBlk_OM` | Object map analysis | Object mapping blocks |
| `DumpBlk_CPM` | Checkpoint map analysis | Checkpoint mapping blocks |

Sources: [ApfsLib/BlockDumper.cpp:263-390](), [ApfsLib/BlockDumper.cpp:409-547]()

### Dumper Class

The `Dumper` class provides higher-level container analysis functionality, orchestrating the examination of entire APFS containers and their block allocation patterns.

```mermaid
graph TD
    subgraph "Dumper Workflow"
        INIT["Initialize()"]
        LOAD["Load NX Superblock"]
        CPM_READ["Read Checkpoint Map"]
        SM_READ["Read Spaceman"]
        SCAN["Scan Block Allocation"]
        DUMP["Dump Individual Blocks"]
    end
    
    INIT --> LOAD
    LOAD --> CPM_READ
    CPM_READ --> SM_READ
    SM_READ --> SCAN
    SCAN --> DUMP
    
    subgraph "Device Layer"
        MAIN["Main Device"]
        TIER2["Tier2 Device"]
    end
    
    INIT --> MAIN
    INIT --> TIER2
    DUMP --> MAIN
    DUMP --> TIER2
```

Sources: [ApfsDump/Dumper.cpp:31-107](), [ApfsDump/Dumper.cpp:109-306]()

## Block Analysis Workflow

The block analysis process follows a structured workflow that identifies block types, verifies integrity, and applies appropriate analysis methods:

```mermaid
flowchart TD
    START["Read Block Data"]
    EMPTY["Check if Empty Block"]
    VERIFY["Verify Block Checksum"]
    DECRYPT["Attempt Decryption"]
    HEADER["Parse Block Header"]
    DISPATCH["Dispatch by Block Type"]
    
    subgraph "Block Type Handlers"
        NXSB["DumpBlk_NXSB()"]
        APSB["DumpBlk_APSB()"]
        BTREE["DumpBTNode()"]
        OMAP["DumpBlk_OM()"]
        CPM["DumpBlk_CPM()"]
        SPACEMAN["DumpBlk_SM()"]
        UNKNOWN["DumpBlockHex()"]
    end
    
    FORMAT["Format Output"]
    OUTPUT["Write to Stream"]
    
    START --> EMPTY
    EMPTY -->|"Not Empty"| VERIFY
    EMPTY -->|"Empty"| OUTPUT
    VERIFY -->|"Valid"| HEADER
    VERIFY -->|"Invalid"| DECRYPT
    DECRYPT --> VERIFY
    HEADER --> DISPATCH
    
    DISPATCH -->|"OBJECT_TYPE_NX_SUPERBLOCK"| NXSB
    DISPATCH -->|"OBJECT_TYPE_FS"| APSB
    DISPATCH -->|"OBJECT_TYPE_BTREE*"| BTREE
    DISPATCH -->|"OBJECT_TYPE_OMAP"| OMAP
    DISPATCH -->|"OBJECT_TYPE_CHECKPOINT_MAP"| CPM
    DISPATCH -->|"OBJECT_TYPE_SPACEMAN"| SPACEMAN
    DISPATCH -->|"Unknown"| UNKNOWN
    
    NXSB --> FORMAT
    APSB --> FORMAT
    BTREE --> FORMAT
    OMAP --> FORMAT
    CPM --> FORMAT
    SPACEMAN --> FORMAT
    UNKNOWN --> FORMAT
    
    FORMAT --> OUTPUT
```

Sources: [ApfsLib/BlockDumper.cpp:275-390](), [ApfsLib/BlockDumper.cpp:302-383]()

## Supported Block Types

The Block Analysis System supports comprehensive analysis of all major APFS block types through specialized dump functions:

### Container-Level Blocks

| Block Type | Constant | Dump Function | Description |
|------------|----------|---------------|-------------|
| NX Superblock | `OBJECT_TYPE_NX_SUPERBLOCK` | `DumpBlk_NXSB` | Container superblock |
| Checkpoint Map | `OBJECT_TYPE_CHECKPOINT_MAP` | `DumpBlk_CPM` | Transaction checkpoint data |
| Spaceman | `OBJECT_TYPE_SPACEMAN` | `DumpBlk_SM` | Free space management |
| Object Map | `OBJECT_TYPE_OMAP` | `DumpBlk_OM` | Object ID to physical address mapping |

### Volume-Level Blocks

| Block Type | Constant | Dump Function | Description |
|------------|----------|---------------|-------------|
| APFS Superblock | `OBJECT_TYPE_FS` | `DumpBlk_APSB` | Volume superblock |
| B-tree Root | `OBJECT_TYPE_BTREE` | `DumpBTNode` | B-tree root nodes |
| B-tree Node | `OBJECT_TYPE_BTREE_NODE` | `DumpBTNode` | B-tree internal/leaf nodes |

### Specialized Blocks

| Block Type | Constant | Dump Function | Description |
|------------|----------|---------------|-------------|
| Fusion WBC | `OBJECT_TYPE_NX_FUSION_WBC` | `DumpBlk_WBC` | Fusion drive write-back cache |
| Integrity Meta | `OBJECT_TYPE_INTEGRITY_META` | `DumpBlk_IntegrityMeta` | File integrity metadata |
| Snap Meta Ext | `OBJECT_TYPE_SNAP_META_EXT` | `DumpBlk_SnapMetaExt` | Snapshot metadata extension |

Sources: [ApfsLib/BlockDumper.cpp:303-383](), [ApfsLib/BlockDumper.cpp:33-260]()

## B-Tree Analysis System

The B-tree analysis system provides detailed examination of APFS B-tree structures, which are fundamental to the file system's organization:

```mermaid
graph TD
    subgraph "B-Tree Analysis"
        BTNODE["DumpBTNode()"]
        HEADER["DumpBTHeader()"]
        INFO["DumpBTreeInfo()"]
        ENTRIES["Entry Analysis"]
    end
    
    subgraph "Entry Type Handlers"
        APFS["DumpBTEntry_APFS_Root()"]
        OMAP["DumpBTEntry_OMap()"]
        EXTENT["DumpBTEntry_APFS_ExtentRef()"]
        SNAP["DumpBTEntry_APFS_SnapMeta()"]
        FUSION["DumpBTEntry_FusionMT()"]
    end
    
    subgraph "APFS Record Types"
        INODE["APFS_TYPE_INODE"]
        XATTR["APFS_TYPE_XATTR"]
        DREC["APFS_TYPE_DIR_REC"]
        FEXT["APFS_TYPE_FILE_EXTENT"]
        CRYPTO["APFS_TYPE_CRYPTO_STATE"]
    end
    
    BTNODE --> HEADER
    BTNODE --> INFO
    BTNODE --> ENTRIES
    
    ENTRIES --> APFS
    ENTRIES --> OMAP
    ENTRIES --> EXTENT
    ENTRIES --> SNAP
    ENTRIES --> FUSION
    
    APFS --> INODE
    APFS --> XATTR
    APFS --> DREC
    APFS --> FEXT
    APFS --> CRYPTO
```

Sources: [ApfsLib/BlockDumper.cpp:409-547](), [ApfsLib/BlockDumper.cpp:642-1005]()

### B-Tree Entry Analysis

The system provides specialized analysis for different types of B-tree entries based on their record type:

| Record Type | Constant | Key Structure | Value Analysis |
|-------------|----------|---------------|----------------|
| Inode | `APFS_TYPE_INODE` | Object ID | Inode metadata, flags, extended fields |
| Extended Attribute | `APFS_TYPE_XATTR` | Object ID + name | Attribute data, compression headers |
| Directory Record | `APFS_TYPE_DIR_REC` | Object ID + filename | File ID, type flags, extended fields |
| File Extent | `APFS_TYPE_FILE_EXTENT` | Object ID + logical address | Physical block, length, crypto ID |
| Crypto State | `APFS_TYPE_CRYPTO_STATE` | Object ID | Encryption state, key information |

Sources: [ApfsLib/BlockDumper.cpp:686-1005](), [ApfsLib/BlockDumper.cpp:650-685]()

## Flag Description System

The Block Analysis System includes comprehensive flag description tables that convert numeric flag values into human-readable descriptions:

```mermaid
graph LR
    subgraph "Flag Descriptor Tables"
        OBJ["fd_obj_type[]"]
        NX["fd_nx_flags[]"]
        APFS["fd_apfs_fs_flags[]"]
        INODE["fd_j_inode_flags[]"]
        XATTR["fd_j_xattr_flags[]"]
        BTREE["fd_bt_flags[]"]
    end
    
    subgraph "Flag Processing"
        FLAGSTR["flagstr()"]
        ENUMSTR["enumstr()"]
        OUTPUT["Human-readable Output"]
    end
    
    OBJ --> FLAGSTR
    NX --> FLAGSTR
    APFS --> FLAGSTR
    INODE --> FLAGSTR
    XATTR --> FLAGSTR
    BTREE --> FLAGSTR
    
    FLAGSTR --> OUTPUT
    ENUMSTR --> OUTPUT
```

Example flag descriptors include:

| Flag Category | Constant | Description |
|---------------|----------|-------------|
| Object Type | `OBJ_ENCRYPTED` | Block is encrypted |
| NX Features | `NX_FEATURE_DEFRAG` | Defragmentation support |
| APFS Features | `APFS_FS_ONEKEY` | Single encryption key |
| Inode Flags | `INODE_HAS_RSRC_FORK` | Has resource fork |
| B-tree Flags | `BTREE_UINT64_KEYS` | Uses 64-bit keys |

Sources: [ApfsLib/BlockDumper.cpp:33-260](), [ApfsLib/BlockDumper.cpp:712-717]()

## Integration with Debugging Tools

The Block Analysis System integrates with debugging applications to provide comprehensive APFS analysis capabilities:

```mermaid
graph TD
    subgraph "Command Line Tools"
        DUMP["apfs-dump"]
        QUICK["apfs-dump-quick"]
        UTIL["apfsutil"]
    end
    
    subgraph "Analysis Operations"
        CONTAINER["Container Analysis"]
        BLOCKLIST["Block List Generation"]
        INDIVIDUAL["Individual Block Dump"]
        STRUCTURED["Structured Output"]
    end
    
    subgraph "Output Formats"
        DETAILED["Detailed Analysis"]
        SUMMARY["Summary Tables"]
        HEX["Hex Dumps"]
        FORMATTED["Formatted Text"]
    end
    
    DUMP --> CONTAINER
    DUMP --> INDIVIDUAL
    QUICK --> BLOCKLIST
    QUICK --> SUMMARY
    UTIL --> STRUCTURED
    
    CONTAINER --> DETAILED
    BLOCKLIST --> SUMMARY
    INDIVIDUAL --> DETAILED
    STRUCTURED --> FORMATTED
    
    DETAILED --> HEX
    SUMMARY --> FORMATTED
```

### Usage Patterns

The system supports multiple analysis patterns:

1. **Full Container Analysis**: Complete examination of all allocated blocks
2. **Targeted Block Analysis**: Analysis of specific blocks by address
3. **Structure-Specific Analysis**: Focus on particular APFS structures
4. **Quick Overview**: High-level block allocation and type summary

Sources: [ApfsDump/Dumper.cpp:109-306](), [ApfsDump/Dumper.cpp:308-417]()

## Output Formatting

The Block Analysis System provides structured, tabular output for easy readability and parsing:

### Block Header Format

```
[paddr]          | cksum            | oid              | xid              | type     | subtype  | description
-----------------+------------------+------------------+------------------+----------+----------+-----------------------
0000000000000001 | 23C2F9C7CA49A9D4 | 0000000000000001 | 0000000000000014 | 80000001 | 00000000 | NX Superblock
```

### B-Tree Node Format

```
Flgs | Levl | Key Cnt  | Table Area  | Free Area   | Key Free L  | Val Free L
-----+------+----------+-------------+-------------+-------------+------------
0004 | 0000 | 00000012 | 0000 L 0060 | 0000 L 0000 | FFFF L 0000 | FFFF L 0000
```

Sources: [ApfsLib/BlockDumper.cpp:392-405](), [ApfsLib/BlockDumper.cpp:549-575]()

---

# Page: Utilities & Support Systems

# Utilities & Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/Decmpfs.cpp](ApfsLib/Decmpfs.cpp)
- [ApfsLib/Device.cpp](ApfsLib/Device.cpp)
- [ApfsLib/Device.h](ApfsLib/Device.h)
- [ApfsLib/GptPartitionMap.cpp](ApfsLib/GptPartitionMap.cpp)
- [ApfsLib/GptPartitionMap.h](ApfsLib/GptPartitionMap.h)
- [ApfsLib/Unicode.h](ApfsLib/Unicode.h)
- [ApfsLib/Util.cpp](ApfsLib/Util.cpp)
- [ApfsLib/Util.h](ApfsLib/Util.h)

</details>



This document covers the utility libraries and support systems that enable APFS functionality within the apfs-fuse project. These systems provide foundational capabilities including data validation, compression/decompression, Unicode handling, device abstraction, and debugging infrastructure.

For information about the core APFS implementation, see [Core Architecture](#2). For details about application-level debugging tools, see [Block Analysis System](#3.3).

## Overview

The utilities and support systems form the foundation layer of the apfs-fuse architecture, providing essential services to the core APFS implementation. These systems are organized into three main categories:

```mermaid
graph TB
    subgraph "Applications"
        FUSE["apfs-fuse"]
        DUMP["apfs-dump"]
        UTIL["apfsutil"]
    end
    
    subgraph "APFS Core"
        CONTAINER["ApfsContainer"]
        VOLUME["ApfsVolume"]
        DIR["ApfsDir"]
        BTREE["BTree"]
    end
    
    subgraph "Utilities & Support Systems"
        UTILS["Util Module<br/>Core Utilities"]
        DECMPFS["Decmpfs Module<br/>File Decompression"]
        DEVICE["Device Abstraction<br/>Storage Access"]
    end
    
    subgraph "Util Module Components"
        CHECKSUM["Fletcher64<br/>VerifyBlock"]
        UNICODE["HashFilename<br/>Utf8toUtf32"]
        DECOMP["DecompressZLib<br/>DecompressLZVN<br/>DecompressLZFSE"]
        DEBUG["DumpHex<br/>log_debug<br/>log_error"]
    end
    
    subgraph "Device Components"
        DEVBASE["Device"]
        GPT["GptPartitionMap"]
        DEVLINUX["DeviceLinux"]
        DEVDMG["DeviceDMG"]
    end
    
    FUSE --> CONTAINER
    DUMP --> CONTAINER
    UTIL --> CONTAINER
    
    CONTAINER --> UTILS
    VOLUME --> UTILS
    DIR --> UTILS
    BTREE --> UTILS
    
    DIR --> DECMPFS
    DECMPFS --> UTILS
    
    CONTAINER --> DEVICE
    VOLUME --> DEVICE
    DEVICE --> GPT
    DEVICE --> DEVLINUX
    DEVICE --> DEVDMG
    
    UTILS --> CHECKSUM
    UTILS --> UNICODE
    UTILS --> DECOMP
    UTILS --> DEBUG
```

Sources: [ApfsLib/Util.h:1-63](), [ApfsLib/Decmpfs.cpp:1-342](), [ApfsLib/Device.h:1-46](), [ApfsLib/GptPartitionMap.h:1-36]()

## Core Utilities Module

The `Util` module provides fundamental utilities used throughout the APFS implementation. These utilities are defined in [ApfsLib/Util.h:1-63]() and implemented in [ApfsLib/Util.cpp:1-793]().

### Data Validation and Checksums

| Function | Purpose | Usage |
|----------|---------|-------|
| `Fletcher64` | Calculate Fletcher-64 checksum | Block integrity verification |
| `VerifyBlock` | Verify APFS block checksum | Block validation during reads |
| `IsZero` | Check if data is all zeros | Empty block detection |
| `IsEmptyBlock` | Check if block is empty | Block allocation verification |

```mermaid
graph TD
    APFS_READ["APFS Block Read"] --> VERIFY["VerifyBlock()"]
    VERIFY --> FLETCHER["Fletcher64()"]
    FLETCHER --> CRC_CHECK["Checksum Validation"]
    CRC_CHECK -->|Valid| BLOCK_OK["Block Valid"]
    CRC_CHECK -->|Invalid| BLOCK_ERR["Block Corrupted"]
    
    ZERO_CHECK["IsZero()"] --> EMPTY_CHECK["IsEmptyBlock()"]
    EMPTY_CHECK --> ALLOC_STATE["Block Allocation State"]
```

Sources: [ApfsLib/Util.cpp:46-82](), [ApfsLib/Util.h:30-33]()

### Unicode and String Processing

The Unicode processing system handles APFS filename normalization and hashing:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `HashFilename` | Generate APFS filename hash | Case folding, NFD normalization |
| `Utf8toUtf32` | Convert UTF-8 to UTF-32 | Unicode string processing |
| `StrCmpUtf8NormalizedFolded` | Compare normalized strings | Case-insensitive comparison |
| `apfs_strncmp` | Compare APFS strings | Length-bounded comparison |

Sources: [ApfsLib/Util.cpp:254-397](), [ApfsLib/Unicode.h:1-11]()

### Compression Algorithm Support

The Util module provides decompression functions for various algorithms used in APFS:

| Algorithm | Function | APFS Usage |
|-----------|----------|------------|
| ZLib | `DecompressZLib` | Compressed files (algo 3, 4) |
| LZVN | `DecompressLZVN` | Apple's LZVN format (algo 7, 8) |
| LZFSE | `DecompressLZFSE` | Apple's LZFSE format (algo 11, 12) |
| LZBITMAP | `DecompressLZBITMAP` | Bitmap compression (algo 13, 14) |

Sources: [ApfsLib/Util.cpp:430-749](), [ApfsLib/Util.h:49-54]()

## File Decompression System

The `Decmpfs` module handles APFS compressed files, implemented in [ApfsLib/Decmpfs.cpp:1-342](). This system supports multiple compression algorithms and handles both attribute-based and resource fork-based compression.

### Compression Algorithm Support Matrix

```mermaid
graph TB
    subgraph "Compression Algorithms"
        ALGO3["Algorithm 3<br/>ZLib (Attr)"]
        ALGO4["Algorithm 4<br/>ZLib (Rsrc)"]
        ALGO7["Algorithm 7<br/>LZVN (Attr)"]
        ALGO8["Algorithm 8<br/>LZVN (Rsrc)"]
        ALGO9["Algorithm 9<br/>Uncompressed (Attr)"]
        ALGO10["Algorithm 10<br/>Uncompressed (Rsrc)"]
        ALGO11["Algorithm 11<br/>LZFSE (Attr)"]
        ALGO12["Algorithm 12<br/>LZFSE (Rsrc)"]
        ALGO13["Algorithm 13<br/>LZBITMAP (Attr)"]
        ALGO14["Algorithm 14<br/>LZBITMAP (Rsrc)"]
    end
    
    subgraph "Storage Location"
        ATTR["Extended Attributes<br/>com.apple.decmpfs"]
        RSRC["Resource Fork<br/>com.apple.ResourceFork"]
    end
    
    subgraph "Processing"
        DECOMP_FUNC["DecompressFile()"]
        SUPPORTED["IsDecompAlgoSupported()"]
        IN_RSRC["IsDecompAlgoInRsrc()"]
    end
    
    ALGO3 --> ATTR
    ALGO7 --> ATTR
    ALGO9 --> ATTR
    ALGO11 --> ATTR
    ALGO13 --> ATTR
    
    ALGO4 --> RSRC
    ALGO8 --> RSRC
    ALGO10 --> RSRC
    ALGO12 --> RSRC
    ALGO14 --> RSRC
    
    DECOMP_FUNC --> SUPPORTED
    DECOMP_FUNC --> IN_RSRC
```

Sources: [ApfsLib/Decmpfs.cpp:53-86](), [ApfsLib/Decmpfs.cpp:88-341]()

### Decompression Process Flow

The `DecompressFile` function [ApfsLib/Decmpfs.cpp:88-341]() implements a sophisticated decompression pipeline:

1. **Header Validation**: Parse `CompressionHeader` structure
2. **Algorithm Detection**: Check if algorithm is supported
3. **Storage Location**: Determine if data is in attributes or resource fork
4. **Decompression**: Apply appropriate algorithm
5. **Block Processing**: Handle 64KB block chunking for resource fork data

Sources: [ApfsLib/Decmpfs.cpp:88-341]()

## Device Abstraction Layer

The device abstraction system provides cross-platform storage access and partition detection. The base `Device` class [ApfsLib/Device.h:24-45]() defines the interface, while platform-specific implementations handle the details.

### Device Factory and Detection

```mermaid
graph TD
    OPEN_REQ["Device::OpenDevice()"] --> EXT_CHECK["File Extension Check"]
    
    EXT_CHECK -->|".dmg"| DMG["DeviceDMG"]
    EXT_CHECK -->|".sparseimage"| SPARSE["DeviceSparseImage"]
    EXT_CHECK -->|Other| PLATFORM["Platform Detection"]
    
    PLATFORM -->|Windows| WIN_PHYS["DeviceWinPhys<br/>DeviceWinFile"]
    PLATFORM -->|Linux| LINUX["DeviceLinux"]
    PLATFORM -->|macOS| MAC["DeviceMac"]
    
    subgraph "Device Interface"
        BASE["Device Base Class"]
        OPEN["Open()"]
        READ["Read()"]
        SIZE["GetSize()"]
        SECTOR["GetSectorSize()"]
    end
    
    DMG --> BASE
    SPARSE --> BASE
    WIN_PHYS --> BASE
    LINUX --> BASE
    MAC --> BASE
```

Sources: [ApfsLib/Device.cpp:41-111](), [ApfsLib/Device.h:24-45]()

### GPT Partition Detection

The `GptPartitionMap` class [ApfsLib/GptPartitionMap.h:14-35]() handles GUID Partition Table parsing and APFS partition detection:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `LoadAndVerify` | Load and validate GPT | CRC32 verification, header parsing |
| `FindFirstAPFSPartition` | Locate APFS partition | GUID matching (`7C3457EF-0000-11AA-AA11-00306543ECAC`) |
| `GetPartitionOffsetAndSize` | Get partition boundaries | LBA to byte offset conversion |

Sources: [ApfsLib/GptPartitionMap.cpp:63-200](), [ApfsLib/GptPartitionMap.h:14-35]()

## System Integration and Dependencies

The utilities and support systems form a dependency hierarchy that supports the core APFS implementation:

```mermaid
graph TB
    subgraph "External Dependencies"
        ZLIB["zlib<br/>ZLib decompression"]
        LZFSE_LIB["lzfse<br/>LZFSE decompression"]
        LZVN_LIB["lzvn_decode_base<br/>LZVN decompression"]
    end
    
    subgraph "Utility Systems"
        UTIL_CORE["Util Core<br/>Checksums, Unicode"]
        UTIL_DECOMP["Util Decompression<br/>Algorithm wrappers"]
        DECMPFS["Decmpfs<br/>File decompression"]
        DEVICE["Device Abstraction<br/>Storage access"]
        GPT["GptPartitionMap<br/>Partition detection"]
    end
    
    subgraph "APFS Core Systems"
        CONTAINER["ApfsContainer"]
        VOLUME["ApfsVolume"]
        DIR["ApfsDir"]
        BTREE["BTree"]
    end
    
    ZLIB --> UTIL_DECOMP
    LZFSE_LIB --> UTIL_DECOMP
    LZVN_LIB --> UTIL_DECOMP
    
    UTIL_DECOMP --> DECMPFS
    UTIL_CORE --> DECMPFS
    UTIL_CORE --> BTREE
    UTIL_CORE --> DIR
    
    DEVICE --> CONTAINER
    GPT --> DEVICE
    DECMPFS --> DIR
    
    CONTAINER --> VOLUME
    VOLUME --> DIR
    DIR --> BTREE
```

Sources: [ApfsLib/Util.cpp:36-42](), [ApfsLib/Decmpfs.cpp:25-30](), [ApfsLib/Device.cpp:20-31]()

The utilities and support systems provide the foundational infrastructure that enables the core APFS implementation to function across different platforms and handle the complex requirements of the APFS file system format.

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/Unicode.h](ApfsLib/Unicode.h)
- [ApfsLib/Util.cpp](ApfsLib/Util.cpp)
- [ApfsLib/Util.h](ApfsLib/Util.h)

</details>



The Core Utilities module provides fundamental support functions used throughout the APFS-FUSE codebase. This system encompasses checksum verification, data decompression, Unicode processing, debugging utilities, and various helper functions that enable APFS functionality across all other components.

For information about file-specific decompression handling, see [File Decompression](#4.2). For device-level utilities, see [Device Abstraction](#4.3).

## Overview

The `Util` module serves as the foundation layer for the entire APFS implementation, providing essential services that other components depend on. The utilities are organized into several functional categories, each addressing specific technical requirements of APFS file system operations.

```mermaid
graph TB
    subgraph "Core Utilities (Util Module)"
        CHECKSUM["Fletcher64<br/>VerifyBlock<br/>Block Integrity"]
        DEBUG["DumpHex<br/>DumpBuffer<br/>Debugging Output"]
        UNICODE["HashFilename<br/>Utf8toUtf32<br/>Unicode Processing"]
        DECOMP["DecompressZLib<br/>DecompressLZVN<br/>DecompressLZFSE<br/>Compression Support"]
        SYSTEM["GetPassword<br/>log_debug/warn/error<br/>System Utilities"]
    end
    
    subgraph "APFS Core Components"
        CONTAINER["ApfsContainer"]
        VOLUME["ApfsVolume"]
        BTREE["BTree"]
        DIR["ApfsDir"]
    end
    
    subgraph "Applications"
        FUSE["apfs-fuse"]
        DUMP["apfs-dump"]
        UTIL_APP["apfsutil"]
    end
    
    CONTAINER --> CHECKSUM
    CONTAINER --> DEBUG
    VOLUME --> UNICODE
    VOLUME --> DECOMP
    BTREE --> CHECKSUM
    DIR --> UNICODE
    DIR --> DECOMP
    
    FUSE --> SYSTEM
    DUMP --> DEBUG
    UTIL_APP --> DEBUG
    
    CHECKSUM --> UNICODE
    DEBUG --> UNICODE
```

Sources: [ApfsLib/Util.h:1-63](), [ApfsLib/Util.cpp:1-793]()

## Checksum and Block Verification

The checksum system provides integrity verification for APFS blocks using the Fletcher64 algorithm, which is the standard checksum method used throughout the APFS specification.

| Function | Purpose | Parameters |
|----------|---------|------------|
| `Fletcher64` | Computes Fletcher64 checksum | `data`, `cnt`, `init` |
| `VerifyBlock` | Verifies APFS block integrity | `block`, `size` |
| `IsZero` | Checks if data is all zeros | `data`, `size` |
| `IsEmptyBlock` | Checks if block is empty | `data`, `blksize` |

### Fletcher64 Implementation

The `Fletcher64` function implements the 64-bit Fletcher checksum algorithm used by APFS for block verification:

```mermaid
flowchart TD
    INPUT["Fletcher64(data, cnt, init)"]
    INIT["Initialize sum1 = init & 0xFFFFFFFF<br/>sum2 = init >> 32"]
    LOOP["For k = 0 to cnt-1"]
    CALC["sum1 += data[k]<br/>sum2 += sum1"]
    MOD["sum1 %= 0xFFFFFFFF<br/>sum2 %= 0xFFFFFFFF"]
    RESULT["Return (sum2 << 32) | sum1"]
    
    INPUT --> INIT
    INIT --> LOOP
    LOOP --> CALC
    CALC --> MOD
    MOD --> RESULT
```

Sources: [ApfsLib/Util.cpp:46-63](), [ApfsLib/Util.h:30-33]()

## Data Visualization and Debugging

The debugging utilities provide formatted output capabilities essential for APFS structure analysis and development.

### Hex Dump Functions

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `DumpHex` | Generic hex dump with ASCII | `0000: 48 65 6C 6C 6F - Hello` |
| `DumpBuffer` | Labeled hex dump | Prefixed with label |
| `hexstr` | Convert bytes to hex string | `48656C6C6F` |
| `uuidstr` | Format UUID with dashes | `12345678-1234-5678-9012-123456789ABC` |

### Debug Output System

The logging system provides conditional debug output based on global debug flags:

```mermaid
graph LR
    GLOBAL["g_debug flags"]
    DEBUG["log_debug()"]
    WARN["log_warn()"]
    ERROR["log_error()"]
    OUTPUT["stderr output"]
    
    GLOBAL --> DEBUG
    GLOBAL --> WARN
    GLOBAL --> ERROR
    
    DEBUG --> OUTPUT
    WARN --> OUTPUT
    ERROR --> OUTPUT
    
    DEBUG -.-> DBG_CMPFS["Dbg_Cmpfs"]
    WARN -.-> DBG_INFO["Dbg_Info"]
    ERROR -.-> DBG_ERRORS["Dbg_Errors"]
```

Sources: [ApfsLib/Util.cpp:107-149](), [ApfsLib/Util.cpp:762-792](), [ApfsLib/Util.h:34-40](), [ApfsLib/Util.h:60-62]()

## Unicode and String Processing

The Unicode processing system handles APFS filename operations, including case-folding and normalization required for directory lookups.

### Filename Processing Pipeline

```mermaid
flowchart TD
    UTF8["UTF-8 Filename"]
    UTF32["Utf8toUtf32()"]
    NORMALIZE["NormalizeFoldString()"]
    HASH["HashFilename()"]
    CRC["CRC32 Calculation"]
    RESULT["Hash Value for B-tree Key"]
    
    UTF8 --> UTF32
    UTF32 --> NORMALIZE
    NORMALIZE --> HASH
    HASH --> CRC
    CRC --> RESULT
    
    NORMALIZE -.-> CASE_FOLD["Case Folding (optional)"]
    NORMALIZE -.-> NFD["Unicode NFD Normalization"]
```

### String Comparison Functions

| Function | Purpose | Features |
|----------|---------|----------|
| `HashFilename` | Generate directory hash key | Unicode normalization, case folding |
| `StrCmpUtf8NormalizedFolded` | Compare normalized strings | NFD normalization, case insensitive |
| `apfs_strncmp` | Length-bounded string comparison | Null-safe comparison |
| `Utf8toUtf32` | Convert UTF-8 to UTF-32 | Error handling, vector output |

Sources: [ApfsLib/Util.cpp:254-397](), [ApfsLib/Util.h:42-47](), [ApfsLib/Unicode.h:1-11]()

## Decompression Algorithms

The decompression system supports multiple compression formats used in APFS, particularly for compressed files and system data.

### Supported Compression Formats

| Algorithm | Function | Usage in APFS |
|-----------|----------|---------------|
| ZLib | `DecompressZLib` | General purpose compression |
| ADC | `DecompressADC` | Apple Data Compression (legacy) |
| LZVN | `DecompressLZVN` | Apple's LZVN algorithm |
| LZFSE | `DecompressLZFSE` | Apple's LZFSE algorithm |
| LZBITMAP | `DecompressLZBITMAP` | Specialized bitmap compression |
| BZ2 | `DecompressBZ2` | Bzip2 compression |

### Decompression Architecture

```mermaid
graph TB
    INPUT["Compressed Data"]
    DETECTOR["Format Detection"]
    
    subgraph "Decompression Functions"
        ZLIB["DecompressZLib<br/>(zlib library)"]
        ADC["DecompressADC<br/>(custom implementation)"]
        LZVN["DecompressLZVN<br/>(lzvn_decode_base)"]
        LZFSE["DecompressLZFSE<br/>(lzfse library)"]
        LZBITMAP["DecompressLZBITMAP<br/>(custom implementation)"]
        BZ2["DecompressBZ2<br/>(bzlib)"]
    end
    
    OUTPUT["Decompressed Data"]
    
    INPUT --> DETECTOR
    DETECTOR --> ZLIB
    DETECTOR --> ADC
    DETECTOR --> LZVN
    DETECTOR --> LZFSE
    DETECTOR --> LZBITMAP
    DETECTOR --> BZ2
    
    ZLIB --> OUTPUT
    ADC --> OUTPUT
    LZVN --> OUTPUT
    LZFSE --> OUTPUT
    LZBITMAP --> OUTPUT
    BZ2 --> OUTPUT
```

Sources: [ApfsLib/Util.cpp:430-749](), [ApfsLib/Util.h:49-54]()

## System Utilities

The system utilities provide platform-specific functionality and mathematical operations needed throughout the APFS implementation.

### Password Input System

The `GetPassword` function provides secure password input with echo disabled on Unix-like systems:

```mermaid
flowchart TD
    START["GetPassword()"]
    PLATFORM{{"Platform Check"}}
    UNIX["Linux/macOS Path"]
    WINDOWS["Windows Path"]
    
    TERMIOS["tcgetattr()<br/>Disable ECHO<br/>tcsetattr()"]
    GETLINE["std::getline(cin, pw)"]
    RESTORE["tcsetattr()<br/>Restore terminal"]
    
    SIMPLE["std::getline(cin, pw)"]
    
    START --> PLATFORM
    PLATFORM -->|"__linux__ || __APPLE__"| UNIX
    PLATFORM -->|"Other"| WINDOWS
    
    UNIX --> TERMIOS
    TERMIOS --> GETLINE
    GETLINE --> RESTORE
    
    WINDOWS --> SIMPLE
```

### Mathematical Utilities

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `log2` | Integer log base 2 | Bit manipulation optimization |

Sources: [ApfsLib/Util.cpp:399-428](), [ApfsLib/Util.cpp:751-761](), [ApfsLib/Util.h:56-58]()

## Integration with APFS Components

The Core Utilities module integrates with all major APFS components, providing essential services:

### Component Dependencies

```mermaid
graph TD
    subgraph "Util Functions"
        UTIL_CHECKSUM["Fletcher64<br/>VerifyBlock"]
        UTIL_UNICODE["HashFilename<br/>Utf8toUtf32"]
        UTIL_DEBUG["DumpHex<br/>log_debug"]
        UTIL_DECOMP["DecompressZLib<br/>DecompressLZVN"]
    end
    
    subgraph "APFS Components"
        CONTAINER["ApfsContainer<br/>Block verification"]
        VOLUME["ApfsVolume<br/>Unicode processing"]
        BTREE["BTree<br/>Checksum validation"]
        DIR["ApfsDir<br/>Filename hashing"]
        DECMPFS["Decmpfs<br/>File decompression"]
    end
    
    CONTAINER --> UTIL_CHECKSUM
    CONTAINER --> UTIL_DEBUG
    VOLUME --> UTIL_UNICODE
    VOLUME --> UTIL_DEBUG
    BTREE --> UTIL_CHECKSUM
    DIR --> UTIL_UNICODE
    DECMPFS --> UTIL_DECOMP
```

Sources: [ApfsLib/Util.cpp:1-793](), [ApfsLib/Util.h:1-63]()

---

# Page: File Decompression

# File Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/Decmpfs.cpp](ApfsLib/Decmpfs.cpp)

</details>



The File Decompression system handles the decompression of compressed files stored in APFS volumes. This system supports multiple compression algorithms used by macOS including ZLib, LZVN, LZFSE, and LZBITMAP, and can retrieve compressed data from both extended attributes and resource forks. For information about file system operations and attribute handling, see [File System Operations](#2.3).

## Overview

APFS uses a sophisticated compression system called `decmpfs` (decompressed file system) that can store compressed file data in two locations:

1. **Extended Attributes** - Small files compressed inline within the `com.apple.decmpfs` attribute
2. **Resource Forks** - Larger files with compression data stored in the `com.apple.ResourceFork` attribute

The system transparently decompresses files when they are accessed, presenting uncompressed data to applications while maintaining space efficiency on disk.

## Compression Architecture

```mermaid
flowchart TD
    ApfsDir["ApfsDir::GetFile()"] --> CheckAttr["Check com.apple.decmpfs attribute"]
    CheckAttr --> HasCompression{Has compression\nheader?}
    HasCompression -->|Yes| ParseHeader["Parse CompressionHeader"]
    HasCompression -->|No| ReturnRaw["Return raw file data"]
    
    ParseHeader --> CheckAlgo["IsDecompAlgoSupported()"]
    CheckAlgo -->|Unsupported| Error["Return error"]
    CheckAlgo -->|Supported| CheckLocation["IsDecompAlgoInRsrc()"]
    
    CheckLocation -->|Attribute| DecompressAttr["Decompress from attribute"]
    CheckLocation -->|Resource Fork| GetRsrc["Get com.apple.ResourceFork"]
    
    GetRsrc --> ParseRsrc["Parse resource fork structure"]
    ParseRsrc --> DecompressRsrc["Decompress from resource fork"]
    
    DecompressAttr --> SelectAlgo1["Select decompression algorithm"]
    DecompressRsrc --> SelectAlgo2["Select decompression algorithm"]
    
    SelectAlgo1 --> Decompress["Apply decompression algorithm"]
    SelectAlgo2 --> Decompress
    
    Decompress --> Validate["Validate decompressed size"]
    Validate --> Success["Return decompressed data"]
```

Sources: [ApfsLib/Decmpfs.cpp:88-341]()

## Supported Compression Algorithms

The system supports multiple compression algorithms, each identified by a numeric algorithm type:

| Algorithm ID | Algorithm | Storage Location | Description |
|--------------|-----------|------------------|-------------|
| 3 | ZLib | Attribute | ZLib compression in extended attribute |
| 4 | ZLib | Resource Fork | ZLib compression in resource fork |
| 7 | LZVN | Attribute | Apple LZVN compression in attribute |
| 8 | LZVN | Resource Fork | Apple LZVN compression in resource fork |
| 9 | Uncompressed | Attribute | Uncompressed data in attribute |
| 10 | Uncompressed | Resource Fork | Uncompressed data in resource fork |
| 11 | LZFSE | Attribute | Apple LZFSE compression in attribute |
| 12 | LZFSE | Resource Fork | Apple LZFSE compression in resource fork |
| 13 | LZBITMAP | Attribute | Apple LZBITMAP compression in attribute |
| 14 | LZBITMAP | Resource Fork | Apple LZBITMAP compression in resource fork |

```mermaid
flowchart LR
    subgraph Algorithms["Compression Algorithms"]
        ZLib["ZLib\n(IDs 3,4)"]
        LZVN["LZVN\n(IDs 7,8)"]
        LZFSE["LZFSE\n(IDs 11,12)"]
        LZBITMAP["LZBITMAP\n(IDs 13,14)"]
        Uncompressed["Uncompressed\n(IDs 9,10)"]
    end
    
    subgraph Storage["Storage Locations"]
        A1["Extended Attribute\n(Odd IDs)"]
        A2["Resource Fork\n(Even IDs)"]
    end
    
    ZLib --> A1
    ZLib --> A2
    LZVN --> A1
    LZVN --> A2
    LZFSE --> A1
    LZFSE --> A2
    LZBITMAP --> A1
    LZBITMAP --> A2
    Uncompressed --> A1
    Uncompressed --> A2
```

Sources: [ApfsLib/Decmpfs.cpp:53-86](), [ApfsLib/Decmpfs.cpp:103-116]()

## Data Structures

### CompressionHeader

The compression header is stored at the beginning of the `com.apple.decmpfs` attribute and contains metadata about the compression:

```mermaid
classDiagram
    class CompressionHeader {
        +uint16_t algo
        +uint32_t size
    }
    
    class RsrcForkHeader {
        +be_uint32_t data_offset
        +be_uint32_t mgmt_offset  
        +be_uint32_t data_size
        +be_uint32_t mgmt_size
    }
    
    class CmpfRsrc {
        +le_uint32_t entries
        +CmpfRsrcEntry[32] entry
    }
    
    class CmpfRsrcEntry {
        +le_uint32_t off
        +le_uint32_t size
    }
    
    RsrcForkHeader --> CmpfRsrc : "points to"
    CmpfRsrc --> CmpfRsrcEntry : "contains"
```

Sources: [ApfsLib/Decmpfs.cpp:32-51]()

### Resource Fork Structure

For resource fork-based compression, the data is organized in 64KB blocks with an index structure:

- **ZLib Resource Fork**: Uses `CmpfRsrc` structure with explicit entry table
- **Other Algorithms**: Use a simple offset list at the beginning of the resource fork

Sources: [ApfsLib/Decmpfs.cpp:145-204](), [ApfsLib/Decmpfs.cpp:206-263]()

## Decompression Process

### Main Decompression Function

The `DecompressFile()` function serves as the primary entry point for file decompression:

```mermaid
flowchart TD
    Start["DecompressFile(ApfsDir, ino, decompressed, compressed)"] --> ValidateSize["Validate compressed size >= CompressionHeader"]
    ValidateSize --> ParseHeader["Parse CompressionHeader from compressed data"]
    ParseHeader --> CheckSupport["IsDecompAlgoSupported()"]
    CheckSupport -->|No| ErrorUnsupported["Return false - unsupported algorithm"]
    CheckSupport -->|Yes| CheckLocation["IsDecompAlgoInRsrc()"]
    
    CheckLocation -->|Attribute| AttributePath["Decompress from attribute data"]
    CheckLocation -->|Resource Fork| ResourcePath["Get ResourceFork attribute"]
    
    ResourcePath --> ValidateRsrc["Validate resource fork structure"]
    ValidateRsrc --> ProcessBlocks["Process 64KB blocks"]
    
    AttributePath --> ApplyAlgorithm1["Apply decompression algorithm"]
    ProcessBlocks --> ApplyAlgorithm2["Apply decompression algorithm per block"]
    
    ApplyAlgorithm1 --> ValidateResult["Validate decompressed size matches header"]
    ApplyAlgorithm2 --> ValidateResult
    
    ValidateResult -->|Match| Success["Return true"]
    ValidateResult -->|Mismatch| ErrorSize["Return false - size mismatch"]
```

Sources: [ApfsLib/Decmpfs.cpp:88-341]()

### Algorithm-Specific Handling

Each compression algorithm has specific handling for detecting uncompressed variants:

- **ZLib**: Detects standard ZLib header (0x78) vs uncompressed marker (0xFF)
- **LZVN**: Detects uncompressed marker (0x06) 
- **LZFSE**: No uncompressed detection implemented
- **LZBITMAP**: Detects uncompressed marker (0xFF)
- **Uncompressed**: Uses specific markers (0xCC for attribute, varies for resource fork)

Sources: [ApfsLib/Decmpfs.cpp:180-189](), [ApfsLib/Decmpfs.cpp:226-249](), [ApfsLib/Decmpfs.cpp:272-314]()

## Integration Points

The decompression system integrates with several other components:

### ApfsDir Integration
- Calls `ApfsDir::GetAttribute()` to retrieve compression attributes and resource forks
- Provides transparent decompression for file read operations

### Utility Functions
- Uses decompression functions from the Util module:
  - `DecompressZLib()`
  - `DecompressLZVN()`
  - `DecompressLZFSE()`
  - `DecompressLZBITMAP()`

### Debug System
- Integrates with global debug flags (`g_debug & Dbg_Cmpfs`) for compression debugging
- Provides detailed logging of algorithm types and decompression results

Sources: [ApfsLib/Decmpfs.cpp:135](), [ApfsLib/Decmpfs.cpp:182](), [ApfsLib/Decmpfs.cpp:99-119]()

---

# Page: Device Abstraction

# Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsDumpQuick/ApfsDumpQuick.cpp](ApfsDumpQuick/ApfsDumpQuick.cpp)
- [ApfsLib/Device.cpp](ApfsLib/Device.cpp)
- [ApfsLib/Device.h](ApfsLib/Device.h)
- [ApfsLib/DeviceMac.cpp](ApfsLib/DeviceMac.cpp)
- [ApfsLib/GptPartitionMap.cpp](ApfsLib/GptPartitionMap.cpp)
- [ApfsLib/GptPartitionMap.h](ApfsLib/GptPartitionMap.h)

</details>



This document covers the device abstraction layer that provides cross-platform storage access for APFS containers. The device abstraction layer handles physical disks, disk images, and partition discovery, creating a uniform interface for the APFS core library to access underlying storage regardless of platform or storage type.

For information about APFS container management that uses these devices, see [APFS Container System](#2.1). For details about the core utilities that support device operations, see [Core Utilities](#4.1).

## Device Interface Overview

The device abstraction is built around the `Device` class, which provides a virtual interface for storage access operations. All device implementations inherit from this base class and implement platform-specific or format-specific storage access.

```mermaid
classDiagram
    class Device {
        <<abstract>>
        #m_sector_size: unsigned int
        +Device()
        +~Device()
        +Open(name: const char*) bool*
        +Close() void*
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool*
        +GetSize() uint64_t*
        +GetSectorSize() unsigned int
        +SetSectorSize(size: unsigned int) void
        +OpenDevice(name: const char*) Device*$
    }
    
    class DeviceLinux {
        +Open(name: const char*) bool
        +Close() void
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    class DeviceMac {
        -m_device: int
        -m_size: uint64_t
        +Open(name: const char*) bool
        +Close() void
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    class DeviceWinFile {
        +Open(name: const char*) bool
        +Close() void  
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    class DeviceWinPhys {
        +Open(name: const char*) bool
        +Close() void
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    Device <|-- DeviceLinux
    Device <|-- DeviceMac
    Device <|-- DeviceWinFile
    Device <|-- DeviceWinPhys
```

The core `Device` interface defines four essential operations:
- `Open()` - Initialize access to the storage device or file
- `Close()` - Clean up and release resources
- `Read()` - Read data from specific offset and length
- `GetSize()` - Return total device size in bytes

Sources: [ApfsLib/Device.h:24-45](), [ApfsLib/DeviceMac.cpp:36-108]()

## Platform-Specific Implementations

Each platform has specialized device implementations to handle the native storage APIs and device types.

### macOS Implementation (DeviceMac)

The `DeviceMac` class handles both regular files and block devices on macOS using POSIX file operations and macOS-specific ioctl calls.

| Feature | Implementation |
|---------|----------------|
| File Access | `open()` with `O_RDONLY` flag |
| Block Device Detection | `S_ISBLK()` and `S_ISCHR()` stat checks |
| Size Determination | `st_size` for files, `DKIOCGETBLOCKCOUNT`/`DKIOCGETBLOCKSIZE` for devices |
| Read Operations | `pread()` for positioned reads |

The implementation automatically detects device types and uses appropriate size calculation methods [ApfsLib/DeviceMac.cpp:63-83]().

### Linux Implementation (DeviceLinux)

The `DeviceLinux` class provides similar functionality for Linux systems, handling both regular files and block devices using Linux-specific device access patterns.

### Windows Implementations

Windows has two separate device classes:
- `DeviceWinFile` - For file-based access using standard Windows file I/O
- `DeviceWinPhys` - For direct physical device access using Windows device paths like `\\.\PhysicalDrive0`

Sources: [ApfsLib/Device.cpp:47-61](), [ApfsLib/DeviceMac.cpp:47-88]()

## Image Format Support

The device abstraction supports multiple disk image formats through specialized device implementations.

```mermaid
classDiagram
    class Device {
        <<abstract>>
    }
    
    class DeviceDMG {
        +Open(name: const char*) bool
        +Close() void
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    class DeviceSparseImage {
        +Open(name: const char*) bool
        +Close() void
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    class DeviceVDI {
        +Open(name: const char*) bool
        +Close() void
        +Read(data: void*, offs: uint64_t, len: uint64_t) bool
        +GetSize() uint64_t
    }
    
    Device <|-- DeviceDMG
    Device <|-- DeviceSparseImage  
    Device <|-- DeviceVDI
```

### Supported Image Formats

| Format | Class | Extension | Description |
|--------|-------|-----------|-------------|
| Apple Disk Image | `DeviceDMG` | `.dmg` | Native macOS disk images with compression and encryption support |
| Sparse Image | `DeviceSparseImage` | `.sparseimage` | Space-efficient images that grow dynamically |
| VirtualBox Image | `DeviceVDI` | `.vdi` | VirtualBox virtual disk format |

Sources: [ApfsLib/Device.cpp:63-87]()

## GPT Partition Discovery

The `GptPartitionMap` class provides GPT (GUID Partition Table) parsing capabilities to locate APFS partitions on storage devices.

```mermaid
flowchart TD
    A["Device::OpenDevice()"] --> B["GptPartitionMap::LoadAndVerify()"]
    B --> C["Read GPT Header"]
    C --> D["Validate Signature 'EFI PART'"]
    D --> E["Verify Header CRC32"]
    E --> F["Read Partition Entries"]
    F --> G["Verify Entries CRC32"]
    G --> H["GptPartitionMap::FindFirstAPFSPartition()"]
    H --> I["Scan for APFS GUID"]
    I --> J["Return Partition Offset/Size"]
```

### GPT Structure Validation

The GPT parser implements comprehensive validation:

| Validation Step | Implementation |
|----------------|----------------|
| Signature Check | Verify `0x5452415020494645` ("EFI PART") |
| Revision Check | Must be `0x00010000` |
| Header CRC32 | Calculated and verified against stored value |
| Entry Array CRC32 | Validates partition table integrity |
| Sector Size Detection | Supports both 512-byte and 4096-byte sectors |

The APFS partition type GUID is `{7C3457EF-0000-11AA-AA11-00306543ECAC}` [ApfsLib/GptPartitionMap.cpp:45]().

### Partition Discovery Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GPT as "GptPartitionMap"
    participant Dev as "Device"
    
    App->>GPT: LoadAndVerify(device)
    GPT->>Dev: Read(sector_size, sector_size)
    GPT->>GPT: Validate GPT Header
    GPT->>Dev: Read partition entries
    GPT->>GPT: Validate entry CRC32
    GPT-->>App: true/false
    
    App->>GPT: FindFirstAPFSPartition()
    GPT->>GPT: Scan entries for APFS GUID
    GPT-->>App: partition_index
    
    App->>GPT: GetPartitionOffsetAndSize(index)
    GPT-->>App: offset, size
```

Sources: [ApfsLib/GptPartitionMap.cpp:63-138](), [ApfsLib/GptPartitionMap.h:14-35]()

## Device Factory Pattern

The `Device::OpenDevice()` static method implements a factory pattern that automatically selects the appropriate device implementation based on the target name and platform.

```mermaid
flowchart TD
    A["Device::OpenDevice(name)"] --> B{"Windows Physical Device?"}
    B -->|Yes| C["DeviceWinPhys"]
    B -->|No| D{"File Extension?"}
    
    D --> E{".dmg"}
    D --> F{".sparseimage"}  
    D --> G{"Other"}
    
    E --> H["DeviceDMG"]
    F --> I["DeviceSparseImage"]
    G --> J{"Platform"}
    
    J --> K["DeviceWinFile (Windows)"]
    J --> L["DeviceLinux (Linux)"]
    J --> M["DeviceMac (macOS)"]
    
    C --> N["Test Open()"]
    H --> N
    I --> N
    K --> N
    L --> N
    M --> N
    
    N --> O{"Success?"}
    O -->|Yes| P["Return Device*"]
    O -->|No| Q["Delete and try next"]
    Q --> R["Return nullptr"]
```

### Factory Selection Logic

The factory method uses this selection hierarchy:

1. **Windows Physical Devices** - Names starting with `\\.\PhysicalDrive` use `DeviceWinPhys`
2. **File Extension Detection** - `.dmg`, `.sparseimage` files use specialized handlers
3. **Platform Default** - Falls back to platform-specific file/device handler

Sources: [ApfsLib/Device.cpp:41-111]()

## Integration with APFS Core

The device abstraction integrates with higher-level APFS components through a standardized workflow.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Dev as "Device"
    participant GPT as "GptPartitionMap"
    participant Container as "ApfsContainer"
    
    App->>Dev: Device::OpenDevice(path)
    Dev-->>App: device*
    
    App->>GPT: LoadAndVerify(*device)
    App->>GPT: FindFirstAPFSPartition()
    App->>GPT: GetPartitionOffsetAndSize()
    GPT-->>App: partition_offset, partition_size
    
    App->>Container: ApfsContainer(device, offset, size)
    Container->>Dev: Read() operations
    Dev-->>Container: APFS data blocks
```

### Usage Pattern

The typical usage pattern combines device access with partition discovery:

1. **Device Creation** - `Device::OpenDevice()` creates appropriate device instance
2. **Partition Discovery** - `GptPartitionMap` locates APFS partitions
3. **Container Initialization** - `ApfsContainer` receives device and partition boundaries
4. **Data Access** - Container uses device `Read()` operations for APFS data

This pattern is demonstrated in the debugging tools [ApfsDumpQuick/ApfsDumpQuick.cpp:71-125]().

Sources: [ApfsDumpQuick/ApfsDumpQuick.cpp:32-135](), [ApfsLib/Device.cpp:41-111](), [ApfsLib/GptPartitionMap.cpp:140-172]()

---

# Page: Data Structures & Formats

# Data Structures & Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsContainer.h](ApfsLib/ApfsContainer.h)
- [ApfsLib/DiskStruct.h](ApfsLib/DiskStruct.h)

</details>



This document covers the on-disk data structures and internal data representations used throughout the APFS-FUSE implementation. It focuses on structure definitions, object layout concepts, and the relationships between different data format categories.

For detailed information about specific APFS on-disk structure layouts and their field meanings, see [APFS On-Disk Structures](#5.1). For information about how these structures are used in the core APFS implementation classes, see [Core Architecture](#2).

## Structure Organization Overview

APFS data structures are organized in a hierarchical manner with distinct categories for different system layers. The primary structure definitions are located in [ApfsLib/DiskStruct.h]() and establish the foundation for all APFS operations.

```mermaid
graph TD
    subgraph "Physical Storage Layer"
        OBJ["obj_phys_t<br/>Universal Object Header"]
        PRANGE["prange_t<br/>Physical Range"]
    end
    
    subgraph "Container Layer Structures"
        NXSB["nx_superblock_t<br/>Container Superblock"]
        CPM["checkpoint_map_phys_t<br/>Checkpoint Mapping"]
        OMAP["omap_phys_t<br/>Object Mapping"]
        SPACEMAN["spaceman_phys_t<br/>Space Management"]
    end
    
    subgraph "Volume Layer Structures"
        APFSSB["apfs_superblock_t<br/>Volume Superblock"]
        JSTRUCTS["j_*_t Structures<br/>File System Records"]
        BTREE["btree_node_phys_t<br/>B-tree Nodes"]
    end
    
    subgraph "Encryption Structures"
        CRYPTO["wrapped_crypto_state_t<br/>Crypto State"]
        KEYBAG["keybag_entry_t<br/>Key Storage"]
        KEYVAL["j_crypto_val_t<br/>Crypto Values"]
    end
    
    OBJ --> NXSB
    OBJ --> CPM
    OBJ --> OMAP
    OBJ --> SPACEMAN
    OBJ --> APFSSB
    OBJ --> BTREE
    
    PRANGE --> SPACEMAN
    PRANGE --> NXSB
    
    CRYPTO --> KEYBAG
    CRYPTO --> KEYVAL
```

Sources: [ApfsLib/DiskStruct.h:78-84](), [ApfsLib/DiskStruct.h:203-255](), [ApfsLib/DiskStruct.h:416-488]()

## Core Object System

All APFS on-disk structures begin with the universal object header `obj_phys_t`, which provides object identification, transaction tracking, and integrity verification.

### Object Header Format

```mermaid
graph LR
    subgraph "obj_phys_t Structure"
        CKSUM["o_cksum[8]<br/>Checksum"]
        OID["o_oid<br/>Object ID"]
        XID["o_xid<br/>Transaction ID"]
        TYPE["o_type<br/>Object Type"]
        SUBTYPE["o_subtype<br/>Object Subtype"]
    end
    
    CKSUM --> OID
    OID --> XID
    XID --> TYPE
    TYPE --> SUBTYPE
```

The object type field uses a combination of base type and flags to identify structure purpose and storage characteristics:

| Object Type Category | Example Types | Storage Flags |
|---------------------|---------------|---------------|
| Container Objects | `OBJECT_TYPE_NX_SUPERBLOCK` | `OBJ_PHYSICAL` |
| B-tree Structures | `OBJECT_TYPE_BTREE_NODE` | `OBJ_PHYSICAL \| OBJ_VIRTUAL` |
| Volume Objects | `OBJECT_TYPE_FS` | `OBJ_VIRTUAL` |
| Key Management | `OBJECT_TYPE_CONTAINER_KEYBAG` | `OBJ_PHYSICAL \| OBJ_ENCRYPTED` |

Sources: [ApfsLib/DiskStruct.h:78-84](), [ApfsLib/DiskStruct.h:91-149]()

## Data Type Foundations

### Endianness and Type Safety

All multi-byte fields use little-endian typed wrappers to ensure cross-platform compatibility:

```mermaid
graph TD
    subgraph "Type System"
        LE_TYPES["le_uint64_t<br/>le_uint32_t<br/>le_uint16_t"]
        SPECIAL_TYPES["le_paddr_t<br/>le_oid_t<br/>le_xid_t"]
        CRYPTO_TYPES["le_crypto_flags_t<br/>le_cp_key_class_t"]
    end
    
    LE_TYPES --> SPECIAL_TYPES
    LE_TYPES --> CRYPTO_TYPES
```

Sources: [ApfsLib/DiskStruct.h:34-52]()

### Structure Packing

All structures use byte-aligned packing to match on-disk layout exactly:

```c
#pragma pack(push)
#pragma pack(1)
// Structure definitions
#pragma pack(pop)
```

Sources: [ApfsLib/DiskStruct.h:27-28](), [ApfsLib/DiskStruct.h:1515]()

## Container-Level Data Structures

### Container Superblock Architecture

The `nx_superblock_t` serves as the root structure for entire APFS containers and references all major subsystems:

```mermaid
graph TD
    subgraph "nx_superblock_t Key Fields"
        MAGIC["nx_magic<br/>Container Identifier"]
        GEOMETRY["nx_block_size<br/>nx_block_count<br/>Storage Geometry"]
        FEATURES["nx_features<br/>nx_incompatible_features<br/>Feature Flags"]
        OBJECTS["nx_spaceman_oid<br/>nx_omap_oid<br/>nx_fs_oid[100]<br/>Object References"]
        CRYPTO["nx_keylocker<br/>nx_mkb_locker<br/>Encryption Areas"]
    end
    
    MAGIC --> GEOMETRY
    GEOMETRY --> FEATURES  
    FEATURES --> OBJECTS
    OBJECTS --> CRYPTO
```

Sources: [ApfsLib/DiskStruct.h:203-255]()

### Object Mapping System

The object mapping system translates virtual object IDs to physical addresses through structured key-value pairs:

| Structure | Purpose | Key Type | Value Type |
|-----------|---------|----------|------------|
| `omap_phys_t` | Object Map Header | - | Tree References |
| `omap_key_t` | Object Lookup Key | Object ID + Transaction ID | - |
| `omap_val_t` | Physical Location | - | Physical Address + Flags |

Sources: [ApfsLib/DiskStruct.h:306-334]()

## Volume-Level Data Structures  

### Volume Superblock Structure

The `apfs_superblock_t` defines individual volume characteristics and references volume-specific B-trees:

```mermaid
graph TD
    subgraph "apfs_superblock_t Core Components"
        VOLMETA["apfs_magic<br/>apfs_fs_index<br/>Volume Identity"]
        FEATURES["apfs_features<br/>apfs_incompatible_features<br/>Volume Features"]
        TREES["apfs_root_tree_oid<br/>apfs_extentref_tree_oid<br/>apfs_snap_meta_tree_oid<br/>B-tree References"]
        STATS["apfs_num_files<br/>apfs_num_directories<br/>File System Statistics"]
        CRYPTO["apfs_meta_crypto<br/>Volume Encryption State"]
    end
    
    VOLMETA --> FEATURES
    FEATURES --> TREES
    TREES --> STATS
    STATS --> CRYPTO
```

Sources: [ApfsLib/DiskStruct.h:416-488]()

### File System Record Types

APFS uses a unified key-value system for all file system metadata with object type encoding in the key:

| Record Type | Key Structure | Value Structure | Purpose |
|-------------|---------------|-----------------|---------|
| `APFS_TYPE_INODE` | `j_inode_key_t` | `j_inode_val_t` | File/Directory Metadata |
| `APFS_TYPE_DIR_REC` | `j_drec_key_t` | `j_drec_val_t` | Directory Entries |
| `APFS_TYPE_XATTR` | `j_xattr_key_t` | `j_xattr_val_t` | Extended Attributes |
| `APFS_TYPE_FILE_EXTENT` | `j_file_extent_key_t` | `j_file_extent_val_t` | File Data Mapping |

Sources: [ApfsLib/DiskStruct.h:583-604](), [ApfsLib/DiskStruct.h:501-531]()

## B-Tree Node Structure

### Node Layout Architecture

B-tree nodes use a sophisticated layout system supporting both fixed and variable-size key-value pairs:

```mermaid
graph TD
    subgraph "btree_node_phys_t Layout"
        HEADER["obj_phys_t<br/>Object Header"]
        NODEINFO["btn_flags<br/>btn_level<br/>btn_nkeys<br/>Node Metadata"]
        SPACES["btn_table_space<br/>btn_free_space<br/>Space Management"]
        FREELISTS["btn_key_free_list<br/>btn_val_free_list<br/>Free Space Lists"]
        DATA["btn_data[]<br/>Variable Data Area"]
    end
    
    HEADER --> NODEINFO
    NODEINFO --> SPACES
    SPACES --> FREELISTS
    FREELISTS --> DATA
```

### Key-Value Location System

B-tree nodes use location descriptors to manage variable-size entries:

| Structure | Purpose | Usage |
|-----------|---------|--------|
| `nloc_t` | Offset + Length Pair | Space Management |
| `kvloc_t` | Key-Value Location Pair | Variable-Size Entries |
| `kvoff_t` | Key-Value Offset Pair | Fixed-Size Entries |

Sources: [ApfsLib/DiskStruct.h:923-934](), [ApfsLib/DiskStruct.h:960-968]()

## Encryption Data Structures

### Cryptographic State Management

APFS encryption uses wrapped key structures that encapsulate cryptographic metadata:

```mermaid
graph TD
    subgraph "Encryption Structure Hierarchy"
        WCS["wrapped_crypto_state_t<br/>Base Crypto State"]
        WMCS["wrapped_meta_crypto_state_t<br/>Metadata Crypto State"]
        KEYBAG["keybag_entry_t<br/>Individual Key Entry"]
        LOCKER["kb_locker_t<br/>Key Container"]
    end
    
    WCS --> WMCS
    KEYBAG --> LOCKER
    WCS --> KEYBAG
```

### Key Management Object Types

The key management system uses specific object types for different key scopes:

| Object Type | Constant Value | Purpose |
|-------------|----------------|---------|
| Container Keybag | `0x7379656B` ('keys') | Container-level Keys |
| Volume Keybag | `0x73636572` ('recs') | Volume-specific Keys |
| Media Keybag | `0x79656B6D` ('mkey') | Media Encryption Keys |

Sources: [ApfsLib/DiskStruct.h:54-73](), [ApfsLib/DiskStruct.h:137-139](), [ApfsLib/DiskStruct.h:1318-1361]()

## Extended Field System

### Variable Extension Framework

APFS uses an extensible field system for optional metadata through the `xf_blob_t` and `x_field_t` structures:

```mermaid
graph TD
    subgraph "Extended Field Architecture"
        BLOB["xf_blob_t<br/>Extension Container"]
        FIELD["x_field_t<br/>Individual Extension"]
        TYPES["Extension Types<br/>INO_EXT_TYPE_*<br/>DREC_EXT_TYPE_*"]
        DATA["Variable Extension Data"]
    end
    
    BLOB --> FIELD
    FIELD --> TYPES
    FIELD --> DATA
```

Common extension types include document IDs, finder info, data streams, and sparse file metadata.

Sources: [ApfsLib/DiskStruct.h:804-844]()

## Structure Validation and Integrity

### Magic Number System

All major structures use magic numbers for type validation:

| Structure | Magic Value | ASCII Representation |
|-----------|-------------|---------------------|
| Container Superblock | `0x4253584E` | 'BSXN' |
| Volume Superblock | `0x42535041` | 'BSPA' |
| EFI Jumpstart | `0x5244534A` | 'RDSJ' |

### Checksum Integration

The universal object header includes an 8-byte checksum field supporting multiple checksum algorithms for data integrity verification.

Sources: [ApfsLib/DiskStruct.h:166](), [ApfsLib/DiskStruct.h:337](), [ApfsLib/DiskStruct.h:152](), [ApfsLib/DiskStruct.h:76]()

---

# Page: APFS On-Disk Structures

# APFS On-Disk Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/DiskStruct.h](ApfsLib/DiskStruct.h)

</details>



This document provides comprehensive documentation of the on-disk data structures used by APFS (Apple File System) as implemented in the apfs-fuse project. These structures define the physical layout of APFS containers, volumes, and file system metadata on storage devices.

The structures documented here are used throughout the APFS implementation for reading and interpreting disk data. For information about the higher-level container and volume management classes that use these structures, see [APFS Container System](#2.1) and [APFS Volume Management](#2.2). For details on the B-tree algorithms that operate on these structures, see [B-Tree Engine](#2.4).

## APFS Container Layout

APFS organizes data in a hierarchical structure starting with containers that hold multiple volumes. The on-disk layout follows a specific organization with well-defined object types and addressing schemes.

```mermaid
graph TD
    subgraph "APFS Container"
        NX["nx_superblock_t<br/>Container Superblock<br/>Block 0"]
        
        subgraph "Container Objects"
            OMAP["omap_phys_t<br/>Object Map"]
            SPACEMAN["spaceman_phys_t<br/>Space Manager"]
            CKPT["checkpoint_map_phys_t<br/>Checkpoint Map"]
        end
        
        subgraph "Volume Superblocks"
            VOL1["apfs_superblock_t<br/>Volume 1"]
            VOL2["apfs_superblock_t<br/>Volume 2"] 
            VOLN["apfs_superblock_t<br/>Volume N"]
        end
        
        subgraph "Volume Trees"
            FSTREE["B-tree Nodes<br/>File System Tree"]
            EXTREE["B-tree Nodes<br/>Extent Reference Tree"]
            SNAPTREE["B-tree Nodes<br/>Snapshot Tree"]
        end
    end
    
    NX --> OMAP
    NX --> SPACEMAN
    NX --> CKPT
    NX --> VOL1
    NX --> VOL2
    NX --> VOLN
    
    VOL1 --> FSTREE
    VOL1 --> EXTREE 
    VOL1 --> SNAPTREE
```

Sources: [ApfsLib/DiskStruct.h:203-255](), [ApfsLib/DiskStruct.h:416-488]()

## Core Object Structure

All APFS on-disk objects begin with a common header defined by `obj_phys_t`. This header provides object identification, integrity checking, and type information.

```mermaid
graph LR
    subgraph "obj_phys_t Header"
        CKSUM["o_cksum[8]<br/>Fletcher Checksum"]
        OID["o_oid<br/>Object ID"]
        XID["o_xid<br/>Transaction ID"]
        TYPE["o_type<br/>Object Type"]
        SUBTYPE["o_subtype<br/>Object Subtype"]
    end
    
    subgraph "Object Types"
        SUPERBLOCK["OBJECT_TYPE_NX_SUPERBLOCK<br/>0x00000001"]
        BTREE["OBJECT_TYPE_BTREE<br/>0x00000002"]
        BTREE_NODE["OBJECT_TYPE_BTREE_NODE<br/>0x00000003"]
        OMAP_TYPE["OBJECT_TYPE_OMAP<br/>0x0000000B"]
        FS["OBJECT_TYPE_FS<br/>0x0000000D"]
    end
    
    TYPE --> SUPERBLOCK
    TYPE --> BTREE
    TYPE --> BTREE_NODE
    TYPE --> OMAP_TYPE
    TYPE --> FS
```

The object header includes several key fields:
- **o_cksum**: 8-byte Fletcher-64 checksum for data integrity
- **o_oid**: 64-bit object identifier, unique within the container
- **o_xid**: 64-bit transaction identifier for consistency
- **o_type**: 32-bit type identifier with flags in upper 16 bits
- **o_subtype**: 32-bit subtype for additional classification

Sources: [ApfsLib/DiskStruct.h:78-84](), [ApfsLib/DiskStruct.h:96-140]()

## Container Structures

### NX Superblock

The `nx_superblock_t` structure serves as the root of an APFS container, located at physical block 0. It contains container-wide metadata and references to all volumes and management structures.

| Field | Type | Description |
|-------|------|-------------|
| `nx_magic` | `le_uint32_t` | Magic number `0x4253584E` ("BSXN") |
| `nx_block_size` | `le_uint32_t` | Block size in bytes (typically 4096) |
| `nx_block_count` | `le_uint64_t` | Total blocks in container |
| `nx_features` | `le_uint64_t` | Feature flags |
| `nx_fs_oid` | `le_oid_t[100]` | Object IDs of volume superblocks |
| `nx_spaceman_oid` | `le_oid_t` | Space manager object ID |
| `nx_omap_oid` | `le_oid_t` | Object map object ID |

### Checkpoint Mapping

The `checkpoint_map_phys_t` structure tracks object locations across transaction checkpoints, enabling crash recovery and consistency.

```mermaid
graph TD
    subgraph "Checkpoint Map"
        HEADER["checkpoint_map_phys_t<br/>Header"]
        ENTRIES["checkpoint_mapping_t[]<br/>Mapping Entries"]
    end
    
    subgraph "Mapping Entry"
        TYPE_MAP["cpm_type<br/>Object Type"]
        SUBTYPE_MAP["cpm_subtype<br/>Object Subtype"] 
        FS_OID["cpm_fs_oid<br/>File System OID"]
        OBJ_OID["cpm_oid<br/>Object OID"]
        PADDR["cpm_paddr<br/>Physical Address"]
    end
    
    HEADER --> ENTRIES
    ENTRIES --> TYPE_MAP
    ENTRIES --> SUBTYPE_MAP
    ENTRIES --> FS_OID
    ENTRIES --> OBJ_OID
    ENTRIES --> PADDR
```

Sources: [ApfsLib/DiskStruct.h:261-276](), [ApfsLib/DiskStruct.h:152-163]()

## Volume Structures

### APFS Superblock

Each volume has its own `apfs_superblock_t` structure containing volume-specific metadata, statistics, and tree references.

| Field | Type | Description |
|-------|------|-------------|
| `apfs_magic` | `le_uint32_t` | Magic number `0x42535041` ("BSPA") |
| `apfs_fs_index` | `le_uint32_t` | Index in container's volume array |
| `apfs_omap_oid` | `le_oid_t` | Volume's object map |
| `apfs_root_tree_oid` | `le_oid_t` | Root of file system B-tree |
| `apfs_extentref_tree_oid` | `le_oid_t` | Extent reference tree |
| `apfs_snap_meta_tree_oid` | `le_oid_t` | Snapshot metadata tree |
| `apfs_num_files` | `le_uint64_t` | Number of files in volume |
| `apfs_num_directories` | `le_uint64_t` | Number of directories in volume |

### Volume Features and Flags

APFS volumes support various features and encryption states controlled by flags:

```mermaid
graph TD
    subgraph "Volume Features"
        DEFRAG["APFS_FEATURE_DEFRAG<br/>0x04"]
        HARDLINK["APFS_FEATURE_HARDLINK_MAP_RECORDS<br/>0x02"]
        STRICTATIME["APFS_FEATURE_STRICTATIME<br/>0x08"]
    end
    
    subgraph "Volume Flags"
        UNENCRYPTED["APFS_FS_UNENCRYPTED<br/>0x01"]
        ONEKEY["APFS_FS_ONEKEY<br/>0x08"]
        SPILLOVER["APFS_FS_SPILLEDOVER<br/>0x10"]
    end
    
    subgraph "Incompatible Features"
        CASE_INSENSITIVE["APFS_INCOMPAT_CASE_INSENSITIVE<br/>0x01"]
        DATALESS_SNAPS["APFS_INCOMPAT_DATALESS_SNAPS<br/>0x02"]
        SEALED_VOLUME["APFS_INCOMPAT_SEALED_VOLUME<br/>0x20"]
    end
```

Sources: [ApfsLib/DiskStruct.h:416-488](), [ApfsLib/DiskStruct.h:342-406]()

## B-Tree Node Structure

APFS uses B-trees extensively for organizing metadata. The `btree_node_phys_t` structure defines the layout of B-tree nodes on disk.

```mermaid
graph TD
    subgraph "B-tree Node Layout"
        HEADER["btree_node_phys_t<br/>Node Header"]
        
        subgraph "Node Header Fields"
            FLAGS["btn_flags<br/>Node Type Flags"]
            LEVEL["btn_level<br/>Tree Level"]
            NKEYS["btn_nkeys<br/>Number of Keys"]
            TABLE_SPACE["btn_table_space<br/>Table of Contents Area"]
            FREE_SPACE["btn_free_space<br/>Free Space Area"]
        end
        
        subgraph "Data Area"
            TOC["Table of Contents<br/>kvloc_t[] or kvoff_t[]"]
            KEYS["Key Data"]
            VALUES["Value Data"]
        end
    end
    
    HEADER --> FLAGS
    HEADER --> LEVEL
    HEADER --> NKEYS
    HEADER --> TABLE_SPACE
    HEADER --> FREE_SPACE
    
    HEADER --> TOC
    TOC --> KEYS
    TOC --> VALUES
```

### B-tree Node Types

B-tree nodes have different types indicated by flags in `btn_flags`:

| Flag | Value | Description |
|------|-------|-------------|
| `BTNODE_ROOT` | `0x0001` | Root node of the tree |
| `BTNODE_LEAF` | `0x0002` | Leaf node (contains actual data) |
| `BTNODE_FIXED_KV_SIZE` | `0x0004` | Fixed-size keys and values |
| `BTNODE_HASHED` | `0x0008` | Uses hashed keys |

Sources: [ApfsLib/DiskStruct.h:923-934](), [ApfsLib/DiskStruct.h:984-991]()

## File System Record Structures

APFS stores file system metadata as key-value pairs in B-trees. The key structure `j_key_t` contains object ID and type information encoded together.

```mermaid
graph TD
    subgraph "Key Structure Hierarchy"
        J_KEY["j_key_t<br/>Base Key"]
        
        subgraph "Object Types in Keys"
            INODE_KEY["APFS_TYPE_INODE<br/>0x3"]
            DREC_KEY["APFS_TYPE_DIR_REC<br/>0x9"] 
            XATTR_KEY["APFS_TYPE_XATTR<br/>0x4"]
            EXTENT_KEY["APFS_TYPE_EXTENT<br/>0x2"]
            FILE_EXTENT_KEY["APFS_TYPE_FILE_EXTENT<br/>0x8"]
        end
        
        subgraph "Specific Key Types"
            J_INODE_KEY["j_inode_key_t"]
            J_DREC_KEY["j_drec_key_t"] 
            J_XATTR_KEY["j_xattr_key_t"]
            J_FILE_EXTENT_KEY["j_file_extent_key_t"]
        end
    end
    
    J_KEY --> INODE_KEY
    J_KEY --> DREC_KEY
    J_KEY --> XATTR_KEY
    J_KEY --> FILE_EXTENT_KEY
    
    INODE_KEY --> J_INODE_KEY
    DREC_KEY --> J_DREC_KEY
    XATTR_KEY --> J_XATTR_KEY
    FILE_EXTENT_KEY --> J_FILE_EXTENT_KEY
```

### Inode Records

The `j_inode_val_t` structure contains file and directory metadata:

| Field | Type | Description |
|-------|------|-------------|
| `parent_id` | `le_uint64_t` | Parent directory object ID |
| `private_id` | `le_uint64_t` | Private object ID for extents |
| `create_time` | `le_uint64_t` | Creation timestamp |
| `mod_time` | `le_uint64_t` | Modification timestamp |
| `internal_flags` | `le_uint64_t` | Internal APFS flags |
| `mode` | `le_uint16_t` | Unix permission bits |
| `owner` | `le_uint32_t` | Owner user ID |
| `group` | `le_uint32_t` | Group ID |

### Directory Records

Directory entries use `j_drec_key_t` for keys and `j_drec_val_t` for values:

```mermaid
graph LR
    subgraph "Directory Record Key"
        OBJ_ID["Object ID<br/>(Parent Directory)"]
        NAME_LEN["name_len<br/>Filename Length"]
        NAME["name[]<br/>Filename Bytes"]
    end
    
    subgraph "Directory Record Value"
        FILE_ID["file_id<br/>Child Object ID"]
        DATE_ADDED["date_added<br/>Addition Timestamp"]
        FLAGS_DREC["flags<br/>Entry Flags"]
    end
```

Sources: [ApfsLib/DiskStruct.h:492-531](), [ApfsLib/DiskStruct.h:538-555](), [ApfsLib/DiskStruct.h:583-604]()

## Object Mapping Structures

The Object Map (omap) translates virtual object IDs to physical block addresses. This indirection enables features like snapshots and space efficiency.

```mermaid
graph TD
    subgraph "Object Map Structure"
        OMAP_PHYS["omap_phys_t<br/>Object Map Header"]
        
        subgraph "Object Map Trees"
            MAIN_TREE["Main Object Map Tree<br/>Current Mappings"]
            SNAPSHOT_TREE["Snapshot Tree<br/>Historical Mappings"]
        end
        
        subgraph "Mapping Records"  
            OMAP_KEY["omap_key_t<br/>Object ID + Transaction ID"]
            OMAP_VAL["omap_val_t<br/>Physical Address + Flags"]
        end
    end
    
    OMAP_PHYS --> MAIN_TREE
    OMAP_PHYS --> SNAPSHOT_TREE
    MAIN_TREE --> OMAP_KEY
    MAIN_TREE --> OMAP_VAL
    SNAPSHOT_TREE --> OMAP_KEY
    SNAPSHOT_TREE --> OMAP_VAL
```

### Object Map Entry

Each object mapping consists of a key-value pair:

| Structure | Field | Description |
|-----------|-------|-------------|
| `omap_key_t` | `ok_oid` | Virtual object ID |
| `omap_key_t` | `ok_xid` | Transaction ID |
| `omap_val_t` | `ov_paddr` | Physical block address |
| `omap_val_t` | `ov_flags` | Status flags (deleted, encrypted, etc.) |
| `omap_val_t` | `ov_size` | Object size in blocks |

Sources: [ApfsLib/DiskStruct.h:306-335](), [ApfsLib/DiskStruct.h:284-302]()

## Space Management Structures

APFS uses sophisticated space management with the `spaceman_phys_t` structure tracking free space allocation across the container.

### Space Manager Organization

```mermaid
graph TD
    subgraph "Space Manager"
        SPACEMAN["spaceman_phys_t<br/>Space Manager Header"]
        
        subgraph "Device Management"
            MAIN_DEV["sm_dev[SD_MAIN]<br/>Main Device"]
            TIER2_DEV["sm_dev[SD_TIER2]<br/>Tier2 Device"]
        end
        
        subgraph "Free Space Tracking"
            FREE_QUEUES["sm_fq[SFQ_COUNT]<br/>Free Space Queues"]
            CHUNK_INFO["chunk_info_t<br/>Chunk Information"]
            BITMAPS["Allocation Bitmaps"]
        end
        
        subgraph "Allocation Zones"
            DATAZONE["sm_datazone<br/>Data Zone Info"]
            ALLOCZONES["Allocation Zone Boundaries"]
        end
    end
    
    SPACEMAN --> MAIN_DEV
    SPACEMAN --> TIER2_DEV
    SPACEMAN --> FREE_QUEUES
    SPACEMAN --> CHUNK_INFO
    SPACEMAN --> BITMAPS
    SPACEMAN --> DATAZONE
    SPACEMAN --> ALLOCZONES
```

### Chunk Information

Space is managed in chunks with detailed tracking:

| Structure | Field | Description |
|-----------|-------|-------------|
| `chunk_info_t` | `ci_xid` | Transaction ID when chunk allocated |
| `chunk_info_t` | `ci_addr` | Starting block address |
| `chunk_info_t` | `ci_block_count` | Total blocks in chunk |
| `chunk_info_t` | `ci_free_count` | Free blocks remaining |
| `chunk_info_t` | `ci_bitmap_addr` | Address of allocation bitmap |

Sources: [ApfsLib/DiskStruct.h:1160-1185](), [ApfsLib/DiskStruct.h:1071-1113]()

## Encryption Structures

APFS supports per-file and volume-level encryption using various cryptographic structures.

```mermaid
graph TD
    subgraph "Encryption Hierarchy"
        CONTAINER_KB["Container Keybag<br/>OBJECT_TYPE_CONTAINER_KEYBAG"]
        VOLUME_KB["Volume Keybag<br/>OBJECT_TYPE_VOLUME_KEYBAG"]
        
        subgraph "Keybag Structure"
            KB_LOCKER["kb_locker_t<br/>Keybag Container"]
            KB_ENTRIES["keybag_entry_t[]<br/>Key Entries"]
        end
        
        subgraph "Crypto State"
            WRAPPED_STATE["wrapped_crypto_state_t<br/>Encrypted Key Material"]
            META_STATE["wrapped_meta_crypto_state_t<br/>Metadata Encryption"]
        end
        
        subgraph "File Encryption"
            CRYPTO_KEY["j_crypto_key_t<br/>Per-file Crypto Key"]
            CRYPTO_VAL["j_crypto_val_t<br/>Crypto State + Refcount"]
        end
    end
    
    CONTAINER_KB --> KB_LOCKER
    VOLUME_KB --> KB_LOCKER
    KB_LOCKER --> KB_ENTRIES
    
    KB_ENTRIES --> WRAPPED_STATE
    KB_ENTRIES --> META_STATE
    
    CRYPTO_KEY --> CRYPTO_VAL
    CRYPTO_VAL --> WRAPPED_STATE
```

### Keybag Entry Types

Keybag entries are tagged by type:

| Tag | Value | Description |
|-----|-------|-------------|
| `KB_TAG_WRAPPING_KEY` | 1 | Key encryption key |
| `KB_TAG_VOLUME_KEY` | 2 | Volume encryption key |
| `KB_TAG_VOLUME_UNLOCK_RECORDS` | 3 | Unlock method records |
| `KB_TAG_VOLUME_PASSPHRASE_HINT` | 4 | Password hint |

Sources: [ApfsLib/DiskStruct.h:1318-1361](), [ApfsLib/DiskStruct.h:54-73](), [ApfsLib/DiskStruct.h:1280-1287]()

## Extended Fields (xfields)

APFS uses a flexible extended field system for storing additional metadata with inodes and directory records.

```mermaid
graph LR
    subgraph "Extended Field Blob"
        XF_BLOB["xf_blob_t<br/>Container Header"]
        XF_DATA["xf_data[]<br/>Field Data"]
    end
    
    subgraph "Individual Fields"
        X_FIELD["x_field_t<br/>Field Header"]
        X_TYPE["x_type<br/>Field Type"]
        X_FLAGS["x_flags<br/>Field Flags"]  
        X_SIZE["x_size<br/>Field Size"]
        DATA["Field Data"]
    end
    
    XF_BLOB --> XF_DATA
    XF_DATA --> X_FIELD
    X_FIELD --> X_TYPE
    X_FIELD --> X_FLAGS
    X_FIELD --> X_SIZE
    X_FIELD --> DATA
```

### Common Extended Field Types

| Type | Value | Description |
|------|-------|-------------|
| `INO_EXT_TYPE_SNAP_XID` | 1 | Snapshot transaction ID |
| `INO_EXT_TYPE_DOCUMENT_ID` | 3 | Document identifier |
| `INO_EXT_TYPE_NAME` | 4 | Additional name information |
| `INO_EXT_TYPE_FINDER_INFO` | 7 | macOS Finder metadata |
| `INO_EXT_TYPE_DSTREAM` | 8 | Data stream information |
| `INO_EXT_TYPE_SPARSE_BYTES` | 13 | Sparse file byte count |

Sources: [ApfsLib/DiskStruct.h:804-845](), [ApfsLib/DiskStruct.h:816-835]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/BlockDumper.cpp](ApfsLib/BlockDumper.cpp)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document provides essential information for developers working on or extending the apfs-fuse project. It covers the build system, debugging infrastructure, and development workflow. For information about using the built applications, see [Applications](#3). For details about the core APFS implementation, see [Core Architecture](#2).

## Build System Architecture

The project uses CMake as its build system, configured through [CMakeLists.txt:1-143](). The build system creates multiple libraries and executables with complex dependency relationships.

### Build Targets Structure

```mermaid
graph TD
    subgraph "External Dependencies"
        ZLIB["zlib"]
        BZIP2["bz2"]  
        FUSE["fuse3/fuse/osxfuse"]
    end
    
    subgraph "Built Libraries"
        LZFSE["lzfse<br/>Compression Library"]
        CRYPTO["crypto<br/>Cryptographic Functions"]
        APFS["apfs<br/>Core APFS Library"]
    end
    
    subgraph "Executable Targets"
        DUMP["apfs-dump"]
        QUICK["apfs-dump-quick"]  
        FUSEMAIN["apfs-fuse"]
        UTIL["apfsutil"]
    end
    
    LZFSE --> APFS
    CRYPTO --> APFS
    ZLIB --> APFS
    BZIP2 --> APFS
    
    APFS --> DUMP
    APFS --> QUICK
    APFS --> FUSEMAIN
    APFS --> UTIL
    
    FUSE --> FUSEMAIN
```

The `lzfse` library [CMakeLists.txt:22-37]() builds Apple's LZFSE compression implementation from `3rdparty/lzfse/src/`. The `crypto` library [CMakeLists.txt:39-56]() provides cryptographic primitives including AES, SHA, and DES implementations. The core `apfs` library [CMakeLists.txt:58-109]() contains all APFS-specific functionality and depends on the compression and crypto libraries.

### Cross-Platform Configuration

The build system handles platform-specific configurations, particularly for FUSE integration:

| Platform | FUSE Library | Configuration |
|----------|--------------|---------------|
| macOS | osxfuse | `/usr/local/lib/libosxfuse.dylib` [CMakeLists.txt:127]() |
| Linux | fuse3/fuse2 | Controlled by `USE_FUSE3` option [CMakeLists.txt:129-134]() |

**Sources:** [CMakeLists.txt:1-143]()

## Debugging Infrastructure

The project includes comprehensive debugging and analysis infrastructure centered around the `BlockDumper` class and related tools.

### Block Analysis System

```mermaid
graph TD
    subgraph "Analysis Entry Points"
        DUMPMAIN["apfs-dump"]
        DUMPQUICK["apfs-dump-quick"]
        UTILMAIN["apfsutil"]
    end
    
    subgraph "Core Analysis Engine"
        BLOCKDUMPER["BlockDumper<br/>Block Analysis"]
        DUMPNODE["DumpNode()<br/>Block Type Dispatch"]
        BTREE_DUMP["DumpBTNode()<br/>B-tree Analysis"]
    end
    
    subgraph "Block Type Handlers"
        NXSB["DumpBlk_NXSB()<br/>Container Superblock"]
        APSB["DumpBlk_APSB()<br/>Volume Superblock"]
        OMAP["DumpBlk_OM()<br/>Object Map"]
        CPM["DumpBlk_CPM()<br/>Checkpoint Map"]
        SM["DumpBlk_SM()<br/>Space Manager"]
    end
    
    subgraph "B-tree Entry Handlers"
        APFS_ROOT["DumpBTEntry_APFS_Root()<br/>File System Entries"]
        OMAP_ENTRY["DumpBTEntry_OMap()<br/>Object Map Entries"]
        EXTENT_REF["DumpBTEntry_APFS_ExtentRef()<br/>Extent References"]
    end
    
    DUMPMAIN --> BLOCKDUMPER
    DUMPQUICK --> BLOCKDUMPER
    UTILMAIN --> BLOCKDUMPER
    
    BLOCKDUMPER --> DUMPNODE
    DUMPNODE --> NXSB
    DUMPNODE --> APSB
    DUMPNODE --> OMAP
    DUMPNODE --> CPM
    DUMPNODE --> SM
    DUMPNODE --> BTREE_DUMP
    
    BTREE_DUMP --> APFS_ROOT
    BTREE_DUMP --> OMAP_ENTRY
    BTREE_DUMP --> EXTENT_REF
```

The `BlockDumper::DumpNode()` method [ApfsLib/BlockDumper.cpp:275-390]() serves as the main dispatch point, using the block's `o_type` field to route to specialized handlers. Each block type has a dedicated dump function that understands the specific structure layout.

### Block Type Detection

The system uses a comprehensive type identification system [ApfsLib/BlockDumper.cpp:2066-2114]():

```cpp
// Block type dispatch in DumpNode()
switch (obj->o_type & OBJECT_TYPE_MASK) {
    case OBJECT_TYPE_NX_SUPERBLOCK:
        DumpBlk_NXSB(); break;
    case OBJECT_TYPE_BTREE:
    case OBJECT_TYPE_BTREE_NODE:
        DumpBTNode_0(); break;
    case OBJECT_TYPE_SPACEMAN:
        DumpBlk_SM(); break;
    // ... additional cases
}
```

### Flag and Enum Interpretation

The debugging system includes extensive flag interpretation capabilities [ApfsLib/BlockDumper.cpp:33-259]() using `FlagDesc` structures to provide human-readable output:

| Flag Category | Usage | Example Flags |
|---------------|-------|---------------|
| `fd_obj_type` | Object header flags | `OBJ_EPHEMERAL`, `OBJ_ENCRYPTED` |
| `fd_nx_feat` | Container features | `NX_FEATURE_DEFRAG`, `NX_FEATURE_LCFD` |
| `fd_apfs_fs_flags` | Volume flags | `APFS_FS_UNENCRYPTED`, `APFS_FS_ONEKEY` |
| `fd_j_inode_flags` | Inode flags | `INODE_HAS_RSRC_FORK`, `INODE_IS_SPARSE` |

**Sources:** [ApfsLib/BlockDumper.cpp:1-2204]()

## Development Workflow

### Compiler Configuration

The build system sets strict compiler flags [CMakeLists.txt:13-14]():
- `-Wall -Wextra` for comprehensive warnings
- C99 standard for C code [CMakeLists.txt:9]()
- C++11 standard for C++ code [CMakeLists.txt:10]()

Optional debugging configurations are available but commented out [CMakeLists.txt:16-18](), including sanitizer support and architecture-specific optimizations.

### Debug Output System

The codebase uses conditional debug output through the `g_debug` global variable system, allowing selective enabling of debug information during development and analysis.

### Build System Integration

```mermaid
graph TD
    subgraph "Build Configuration"
        CMAKE["CMake Configuration"]
        PLATFORM["Platform Detection"]
        DEPS["Dependency Resolution"]
    end
    
    subgraph "Library Build Process"  
        LZFSE_BUILD["Build lzfse"]
        CRYPTO_BUILD["Build crypto"]
        APFS_BUILD["Build apfs"]
    end
    
    subgraph "Executable Build Process"
        DUMP_BUILD["Build apfs-dump"]
        QUICK_BUILD["Build apfs-dump-quick"] 
        FUSE_BUILD["Build apfs-fuse"]
        UTIL_BUILD["Build apfsutil"]
    end
    
    subgraph "Installation"
        INSTALL["Install Targets"]
    end
    
    CMAKE --> PLATFORM
    PLATFORM --> DEPS
    DEPS --> LZFSE_BUILD
    LZFSE_BUILD --> CRYPTO_BUILD
    CRYPTO_BUILD --> APFS_BUILD
    APFS_BUILD --> DUMP_BUILD
    APFS_BUILD --> QUICK_BUILD
    APFS_BUILD --> FUSE_BUILD
    APFS_BUILD --> UTIL_BUILD
    DUMP_BUILD --> INSTALL
    FUSE_BUILD --> INSTALL
    UTIL_BUILD --> INSTALL
```

The installation process [CMakeLists.txt:140-142]() deploys `apfs-fuse` and `apfsutil` to the system binary directory, making them available for end-user execution.

**Sources:** [CMakeLists.txt:1-143]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



This document covers the CMake-based build system used by the apfs-fuse project. It details the build configuration, target definitions, dependency management, and platform-specific compilation settings. For information about the actual development and debugging workflows, see [Debugging & Analysis](#6.2).

## Build Overview

The apfs-fuse project uses CMake as its build system, requiring version 3.0 or higher. The build system is designed to create a modular architecture with separate libraries for different functionality areas and multiple executable targets for various use cases.

The build process creates four main libraries and four executable applications:

```mermaid
graph TD
    subgraph "Third-Party Libraries"
        LZFSE["lzfse<br/>Compression Library"]
    end
    
    subgraph "Internal Libraries"
        CRYPTO["crypto<br/>Cryptographic Functions"]
        APFS["apfs<br/>Main APFS Implementation"]
    end
    
    subgraph "System Libraries"
        ZLIB["z (zlib)<br/>System Library"]
        BZIP2["bz2 (bzip2)<br/>System Library"] 
        FUSE["fuse3/fuse2/osxfuse<br/>Platform FUSE Library"]
    end
    
    subgraph "Executable Targets"
        DUMP["apfs-dump<br/>Full Analysis Tool"]
        QUICK["apfs-dump-quick<br/>Quick Analysis Tool"]
        DRIVER["apfs-fuse<br/>FUSE Driver"]
        UTIL["apfsutil<br/>Utility Tool"]
    end
    
    APFS --> ZLIB
    APFS --> BZIP2
    APFS --> LZFSE
    APFS --> CRYPTO
    
    DUMP --> APFS
    QUICK --> APFS
    DRIVER --> APFS
    DRIVER --> FUSE
    UTIL --> APFS
```

**Sources:** [CMakeLists.txt:1-143]()

## CMake Configuration

### Compiler and Language Standards

The build system enforces specific language standards and compiler configurations:

| Setting | Value | Purpose |
|---------|-------|---------|
| `CMAKE_C_STANDARD` | 99 | C99 standard compliance |
| `CMAKE_CXX_STANDARD` | 11 | C++11 standard compliance |
| `CMAKE_BUILD_TYPE` | Release | Optimized release builds by default |

### Compiler Flags

The build system applies consistent compiler flags across all targets:

- **Warning Flags**: `-Wall -Wextra` for comprehensive warning coverage
- **Preprocessor Definitions**: `_FILE_OFFSET_BITS=64` and `_DARWIN_USE_64_BIT_INODE` for large file support

Additional flags for development builds are available but commented out by default, including architecture-specific optimizations (`-march=native`) and undefined behavior sanitization (`-fsanitize=undefined`).

**Sources:** [CMakeLists.txt:9-18]()

## Build Targets and Dependencies

### Library Targets

#### lzfse Library
A third-party compression library providing LZFSE and LZVN decompression capabilities:

```mermaid
graph LR
    subgraph "lzfse Library Components"
        LZFSE_H["lzfse.h<br/>Public API"]
        DECODE["lzfse_decode.c<br/>LZFSE Decoder"]
        ENCODE["lzfse_encode.c<br/>LZFSE Encoder"]
        FSE["lzfse_fse.c<br/>FSE Implementation"]
        LZVN_DEC["lzvn_decode_base.c<br/>LZVN Decoder"]
        LZVN_ENC["lzvn_encode_base.c<br/>LZVN Encoder"]
        TABLES["lzfse_encode_tables.h<br/>Encoding Tables"]
        INTERNAL["lzfse_internal.h<br/>Internal Structures"]
    end
```

**Sources:** [CMakeLists.txt:22-37]()

#### crypto Library
Internal cryptographic implementation providing AES, SHA, and ASN.1 DER functionality:

```mermaid
graph LR
    subgraph "crypto Library Components"
        AES["Aes.cpp/h<br/>AES Implementation"]
        AESXTS["AesXts.cpp/h<br/>AES-XTS Mode"]
        SHA1["Sha1.cpp/h<br/>SHA-1 Hash"]
        SHA256["Sha256.cpp/h<br/>SHA-256 Hash"]
        DES["Des.cpp/h<br/>DES Encryption"]
        TRIPLE["TripleDes.cpp/h<br/>3DES Encryption"]
        ASN1["Asn1Der.cpp/h<br/>ASN.1 DER Parser"]
        CRYPTO_H["Crypto.cpp/h<br/>Main Interface"]
    end
```

**Sources:** [CMakeLists.txt:39-56]()

#### apfs Library
The main APFS implementation library containing all core functionality:

```mermaid
graph TD
    subgraph "Core APFS Components"
        CONTAINER["ApfsContainer.cpp/h<br/>Container Management"]
        VOLUME["ApfsVolume.cpp/h<br/>Volume Operations"]
        DIR["ApfsDir.cpp/h<br/>File/Directory Operations"]
        BTREE["BTree.cpp/h<br/>B-tree Engine"]
        MAPPER["ApfsNodeMapperBTree.cpp/h<br/>Object Mapping"]
    end
    
    subgraph "Device Abstraction"
        DEVICE["Device.cpp/h<br/>Base Device Interface"]
        LINUX["DeviceLinux.cpp/h<br/>Linux Implementation"]
        MAC["DeviceMac.cpp/h<br/>macOS Implementation"]
        WIN_FILE["DeviceWinFile.cpp/h<br/>Windows File Access"]
        WIN_PHYS["DeviceWinPhys.cpp/h<br/>Windows Physical Access"]
        DMG["DeviceDMG.cpp/h<br/>DMG Image Support"]
        SPARSE["DeviceSparseImage.cpp/h<br/>Sparse Image Support"]
    end
    
    subgraph "Utility Components"
        UTIL["Util.cpp/h<br/>Core Utilities"]
        UNICODE["Unicode.cpp/h<br/>Unicode Processing"]
        DECMPFS["Decmpfs.cpp/h<br/>File Decompression"]
        KEYMGMT["KeyMgmt.cpp/h<br/>Key Management"]
        DUMPER["BlockDumper.cpp/h<br/>Structure Analysis"]
    end
```

The `apfs` library has external dependencies: `z`, `bz2`, `lzfse`, and `crypto` libraries.

**Sources:** [CMakeLists.txt:58-109]()

### Executable Targets

#### apfs-dump
Full-featured APFS analysis tool built from `ApfsDump/Dumper.cpp`, `ApfsDump/Dumper.h`, and `ApfsDump/Apfs.cpp`. Links against the `apfs` library only.

#### apfs-dump-quick  
Lightweight analysis tool built from `ApfsDumpQuick/ApfsDumpQuick.cpp`. Links against the `apfs` library only.

#### apfs-fuse
Main FUSE driver application built from `apfsfuse/ApfsFuse.cpp`. Has platform-specific linking requirements for FUSE libraries.

#### apfsutil
Utility application built from `ApfsUtil/ApfsUtil.cpp`. Links against the `apfs` library only.

**Sources:** [CMakeLists.txt:111-138]()

## Platform-Specific Build Configuration

### FUSE Library Selection

The build system supports multiple FUSE implementations through conditional compilation:

```mermaid
graph TD
    PLATFORM{Platform Detection}
    APPLE["Apple/macOS<br/>Build"]
    LINUX["Linux/Other<br/>Build"]
    
    FUSE3_OPT{USE_FUSE3 Option}
    FUSE3_BUILD["FUSE3 Build<br/>target_link_libraries(apfs-fuse apfs fuse3)"]
    FUSE2_BUILD["FUSE2 Build<br/>target_link_libraries(apfs-fuse apfs fuse)<br/>USE_FUSE2 defined"]
    
    OSX_BUILD["macOS Build<br/>osxfuse headers: /usr/local/include/osxfuse/<br/>osxfuse library: /usr/local/lib/libosxfuse.dylib"]
    
    PLATFORM -->|APPLE| APPLE
    PLATFORM -->|Other| LINUX
    
    APPLE --> OSX_BUILD
    LINUX --> FUSE3_OPT
    FUSE3_OPT -->|ON (default)| FUSE3_BUILD
    FUSE3_OPT -->|OFF| FUSE2_BUILD
```

### Build Options

| Option | Default | Purpose |
|--------|---------|---------|
| `USE_FUSE3` | ON | Controls FUSE library version on non-Apple platforms |

### Platform-Specific Compiler Definitions

The `apfs-fuse` target receives additional platform-specific preprocessor definitions:
- `_FILE_OFFSET_BITS=64`: Enable large file support
- `_DARWIN_USE_64_BIT_INODE`: Use 64-bit inode numbers on Darwin

**Sources:** [CMakeLists.txt:124-135]()

## Installation and Packaging

The build system provides basic installation support using CMake's `GNUInstallDirs` module. Two executable targets are configured for installation:

- `apfs-fuse`: Installed to `${CMAKE_INSTALL_BINDIR}`
- `apfsutil`: Installed to `${CMAKE_INSTALL_BINDIR}`

The analysis tools (`apfs-dump` and `apfs-dump-quick`) are not included in the installation configuration, suggesting they are intended for development use only.

**Sources:** [CMakeLists.txt:140-142]()

---

# Page: Debugging & Analysis

# Debugging & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsDump/Dumper.cpp](ApfsDump/Dumper.cpp)
- [ApfsDump/Dumper.h](ApfsDump/Dumper.h)
- [ApfsLib/BlockDumper.cpp](ApfsLib/BlockDumper.cpp)
- [ApfsLib/CheckPointMap.cpp](ApfsLib/CheckPointMap.cpp)
- [ApfsLib/CheckPointMap.h](ApfsLib/CheckPointMap.h)
- [ApfsLib/DeviceSparseImage.cpp](ApfsLib/DeviceSparseImage.cpp)
- [README.md](README.md)

</details>



This page documents the debugging infrastructure and analysis tools available for developing and troubleshooting the apfs-fuse implementation. It covers the built-in logging system, specialized analysis tools for APFS structures, and debugging workflows for both development and end-user issue diagnosis.

For general build system information, see [Build System](#6.1). For information about APFS data structures being analyzed, see [APFS On-Disk Structures](#5.1).

## Debug Logging System

The apfs-fuse driver includes a comprehensive debug logging system controlled by bitwise flags. Users can enable specific categories of debug output by combining flag values with the `-d` parameter.

### Debug Flag Categories

| Flag Value | Category | Description |
|------------|----------|-------------|
| 1 | Error Information | Display detailed error messages and failure conditions |
| 2 | Generic Information | Show general operational information and status messages |
| 4 | Directory Operations | Log file and directory access operations |
| 8 | Compression | Display information about on-the-fly decompression operations |
| 16 | Cryptographic Operations | Show encryption/decryption details (includes sensitive key material) |

The debug system uses a global `g_debug` variable that applications check before outputting debug information. Debug flags are additive - for example, `-d 7` enables error, generic, and directory operation logging.

**Sources:** [README.md:98-106]()

## Block Analysis Infrastructure

### BlockDumper System

The `BlockDumper` class provides comprehensive analysis and formatted output of APFS disk structures. It serves as the core debugging tool for understanding on-disk data layout and content.

**BlockDumper Architecture**
```mermaid
graph TD
    BD["BlockDumper"] --> DumpNode["DumpNode()"]
    DumpNode --> Header["DumpNodeHeader()"]
    DumpNode --> TypeDispatch["Block Type Dispatch"]
    
    TypeDispatch --> NXSB["DumpBlk_NXSB()"]
    TypeDispatch --> BTREE["DumpBTNode_0()"]
    TypeDispatch --> SM["DumpBlk_SM()"]
    TypeDispatch --> APSB["DumpBlk_APSB()"]
    TypeDispatch --> OM["DumpBlk_OM()"]
    
    BTREE --> BTreeHeader["DumpBTHeader()"]
    BTREE --> BTreeInfo["DumpBTreeInfo()"]
    BTREE --> EntryDump["Entry-specific dumpers"]
    
    EntryDump --> APFSRoot["DumpBTEntry_APFS_Root()"]
    EntryDump --> OMap["DumpBTEntry_OMap()"]
    EntryDump --> ExtentRef["DumpBTEntry_APFS_ExtentRef()"]
    EntryDump --> SnapMeta["DumpBTEntry_APFS_SnapMeta()"]
```

The `BlockDumper` class operates by:

1. **Block Type Detection** - Examines the `obj_phys_t` header to determine block type via `o_type` field
2. **Dispatch to Specialized Handlers** - Routes blocks to appropriate dump functions based on `OBJECT_TYPE_MASK`
3. **Structured Output Generation** - Formats data with consistent hexadecimal alignment and human-readable descriptions

Key methods include:
- `DumpNode()` - Main entry point for dumping any block type [ApfsLib/BlockDumper.cpp:275-390]()
- `DumpBTNode()` - Specialized B-tree node analysis with key/value pair extraction [ApfsLib/BlockDumper.cpp:409-547]()
- `DumpBTEntry_APFS_Root()` - File system tree entry analysis [ApfsLib/BlockDumper.cpp:642-1005]()

**Sources:** [ApfsLib/BlockDumper.cpp:263-390](), [ApfsLib/BlockDumper.cpp:409-547]()

### Container-Level Analysis

The `Dumper` class provides high-level container analysis by scanning space management structures and systematically analyzing allocated blocks.

**Container Dumper Architecture**
```mermaid
graph TD
    Dumper["Dumper"] --> Init["Initialize()"]
    Dumper --> DumpContainer["DumpContainer()"]
    Dumper --> DumpBlockList["DumpBlockList()"]
    
    Init --> GPT["GptPartitionMap"]
    Init --> NXSB["Load NX Superblock"]
    Init --> Verify["VerifyBlock()"]
    
    DumpContainer --> CPM["Load CheckPoint Map"]
    DumpContainer --> SM["Load SpaceManager"]
    DumpContainer --> Bitmap["Process Allocation Bitmaps"]
    
    Bitmap --> CIB["chunk_info_block_t"]
    Bitmap --> CAB["cib_addr_block_t"]
    Bitmap --> BlockScan["Scan Allocated Blocks"]
    
    BlockScan --> BD["BlockDumper.DumpNode()"]
    
    DumpBlockList --> LinearScan["Linear Block Scan"]
    LinearScan --> VerifyCheck["VerifyBlock() Check"]
    VerifyCheck --> BD2["BlockDumper.GetNodeType()"]
```

The `Dumper` class implements two primary analysis modes:

1. **Structured Container Dump** (`DumpContainer()`) - Follows space management metadata to analyze only allocated blocks
2. **Linear Block List** (`DumpBlockList()`) - Scans entire device linearly, identifying valid blocks by checksum verification

**Sources:** [ApfsDump/Dumper.cpp:109-306](), [ApfsDump/Dumper.cpp:308-417]()

## Command-Line Analysis Tools

### apfs-dump and apfs-dump-quick

These utilities provide different approaches to APFS structure analysis:

**Tool Comparison**
| Tool | Approach | Use Case | Performance |
|------|----------|----------|-------------|
| `apfs-dump` | Complete volume scan with checksum verification | Reverse engineering, comprehensive analysis | Slow, generates large output |
| `apfs-dump-quick` | Current state analysis via management structures | Targeted debugging, file-specific issues | Fast, focused output |

Both tools utilize the `Dumper` class but with different scanning strategies. The `-quick` variant follows the current space management structures, while the full version performs exhaustive block-by-block analysis.

**Sources:** [README.md:189-208]()

### apfsutil

The `apfsutil` command provides high-level container inspection without detailed structure dumping:

- **Container Information** - Basic container metadata and configuration
- **Volume Enumeration** - List all volumes within a container  
- **Snapshot Listing** - Display available snapshots with transaction IDs

This tool is designed for quick container overview rather than detailed analysis.

**Sources:** [README.md:209-214]()

## GDB Integration

For runtime debugging and crash analysis, the project supports standard debugging workflows with GDB:

### Debug Build Configuration

1. **Modify Build Type** - Change `CMAKE_BUILD_TYPE` from `Release` to `Debug` in CMakeLists.txt
2. **Rebuild** - Recompile with debug symbols enabled
3. **Launch Under GDB** - Use `gdb apfs-fuse` with appropriate arguments

**Debugging Workflow**
```mermaid
graph LR
    Build["Debug Build"] --> Launch["gdb apfs-fuse"]
    Launch --> SetArgs["set args <options> <device> <mount>"]
    SetArgs --> Run["run"]
    Run --> Crash["Crash/Issue"]
    Crash --> Backtrace["backtrace"]
    Backtrace --> Analysis["Stack Analysis"]
    Analysis --> Report["Bug Report"]
```

The debugging process focuses on capturing stack traces at crash points, which are essential for identifying the exact location and context of failures in the APFS parsing or FUSE interface code.

**Sources:** [README.md:163-186]()

## Debugging Workflows

### File-Specific Issue Analysis

When encountering problems with specific files, the recommended workflow uses `apfs-dump-quick`:

1. **Generate Structure Dump** - `apfs-dump-quick <drive> <logfile.txt>`
2. **Locate File References** - Search for filename in log output to find file ID
3. **Extract Relevant Entries** - Filter log entries matching the file ID
4. **Analyze File Metadata** - Examine inode, extent, and attribute records

This targeted approach avoids generating massive log files while focusing on the problematic file's metadata structures.

### Encryption Debugging

For encrypted volume analysis, the debugging system includes specialized support:

- **Crypto Debug Flag (16)** - Displays key material and encryption operations
- **Key Management Tracing** - Shows key derivation and volume unlock processes  
- **Decryption Verification** - Validates successful block decryption via checksum verification

**Warning:** Crypto debugging flag 16 displays sensitive key material in plaintext and should only be used in secure debugging environments.

**Crypto Debugging Flow**
```mermaid
graph TD
    EncVol["Encrypted Volume"] --> KeyPrompt["Password/PRK Prompt"]
    KeyPrompt --> KeyDeriv["Key Derivation"]
    KeyDeriv --> VolumeUnlock["Volume Unlock"]
    
    VolumeUnlock --> BlockRead["Read Encrypted Block"]
    BlockRead --> Decrypt["AES-XTS Decrypt"]
    Decrypt --> Verify["Checksum Verify"]
    
    Verify --> Success["Debug Output: Decrypted Data"]
    Verify --> Failure["Debug Output: Crypto Error"]
    
    KeyDeriv -.->|Debug Flag 16| KeyDebug["Key Material Display"]
    Decrypt -.->|Debug Flag 16| CryptoDebug["Crypto Operation Details"]
```

**Sources:** [README.md:98-106](), [ApfsDump/Dumper.cpp:227-230]()

## CheckPoint Map Debugging

The `CheckPointMap` class includes debugging support through its `dump()` method, which integrates with the `BlockDumper` system to provide formatted output of checkpoint mapping structures.

The checkpoint map debugging is essential for understanding transaction consistency and object location resolution within the APFS container.

**Sources:** [ApfsLib/CheckPointMap.cpp:83-86]()