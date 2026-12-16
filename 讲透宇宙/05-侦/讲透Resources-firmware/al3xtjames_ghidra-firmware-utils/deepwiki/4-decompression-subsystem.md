<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 4 Decompression Subsystem · fetched 2026-11-16 -->

# Decompression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [build.gradle](build.gradle)
- [src/efidecompress/c/efidecompress.c](src/efidecompress/c/efidecompress.c)
- [src/efidecompress/c/efidecompress.h](src/efidecompress/c/efidecompress.h)
- [src/main/java/firmware/common/EFIDecompressor.java](src/main/java/firmware/common/EFIDecompressor.java)
- [src/main/java/firmware/common/TianoDecompressor.java](src/main/java/firmware/common/TianoDecompressor.java)
- [src/main/java/util/JNILibraryLoader.java](src/main/java/util/JNILibraryLoader.java)

</details>



The decompression subsystem provides high-performance routines for unpacking firmware images compressed under the EFI and Tiano compression specifications. These compression formats are frequently utilized within UEFI Firmware Filesystem (FFS) sections and Coreboot Filesystem (CBFS) payloads to reduce storage footprint. The subsystem bridges Java-based Ghidra filesystem parsers with a optimized C native library via the Java Native Interface (JNI).

For a complete breakdown of child topics, refer to:
- [Native efidecompress Library](#4.1)
- [Java JNI Bindings](#4.2)

---

## High-Level Architecture

The decompression pipeline integrates Java-side wrapper classes with platform-specific native shared libraries compiled from C source code. When a parser encounters a compressed firmware section or file, it invokes the corresponding Java decompressor, which resolves the native library through Ghidra's runtime application environment and delegates the decoding process.

Title: Decompression Control Flow and Code Entities
```mermaid
graph TD
    subgraph "Java Code Entity Space"
        Parser["FFS / CBFS Parsers"] -->|Calls| EFI["EFIDecompressor.decompress()"]
        Parser -->|Calls| Tiano["TianoDecompressor.decompress()"]
        EFI -->|Delegates to| NativeCall["nativeDecompress()"]
        Tiano -->|Delegates to| NativeCall
        EFI -->|Invokes| JNI["JNILibraryLoader.loadLibrary()"]
        JNI -->|Queries| App["Application.getOSFile()"]
    end
    subgraph "Native Code Entity Space"
        NativeCall -->|Executes| CCode["efidecompress.c (SCRATCH_DATA)"]
        CCode -->|References| CHeader["efidecompress.h"]
    end
```

Sources: [src/main/java/firmware/common/EFIDecompressor.java:25-54](), [src/main/java/firmware/common/TianoDecompressor.java:25-53](), [src/main/java/util/JNILibraryLoader.java:37-40](), [src/efidecompress/c/efidecompress.c:70-92](), [src/efidecompress/c/efidecompress.h:12-59]()

---

## Native Library Build and Staging

The native library is defined and built through Gradle build scripts leveraging Gradle's native C compilation capabilities (`c` plugin). The build configuration configures platform-specific include paths for JNI headers and compiles `efidecompress.c` with the `CONFIG_JNI` preprocessor definition.

Title: Native Library Build and Staging Pipeline
```mermaid
graph LR
    Build["build.gradle"] -->|Applies plugin c| Spec["efidecompress (NativeLibrarySpec)"]
    Spec -->|Compiles sources| Source["src/efidecompress/c/efidecompress.c"]
    Spec -->|Sets compiler args| Flags["-DCONFIG_JNI"]
    Build -->|Task copyLibraries| Staging["os/mac_x86_64 / os/linux_x86_64 / os/win_x86_64"]
    Staging -->|Bundled into| Extension["Ghidra Extension"]
```

Sources: [build.gradle:37-88]()

---

## Subsystem Components

### Native efidecompress Library
The core decompression logic is implemented in C, ported from original Intel OPSD decompression routines (`Decomp.asm`). It manages state through a central `SCRATCH_DATA` structure, performing Huffman table generation, bit-stream manipulation (`FillBuf`, `GetBits`), and LZ sliding window decoding. 

For implementation details, memory management, and build configurations (`CONFIG_UTIL`, `CONFIG_JNI`, `CONFIG_FUZZ`), see [Native efidecompress Library](#4.1).

Sources: [src/efidecompress/c/efidecompress.c:70-289](), [src/efidecompress/c/efidecompress.h:1-59]()

### Java JNI Bindings
Java consumers access the native functions via `EFIDecompressor` and `TianoDecompressor`. Static blocks in these classes invoke `JNILibraryLoader.loadLibrary()`, which locates platform binaries using `Application.getOSFile()`. 

For details on static initialization, error handling, and invocation paths from parser components, see [Java JNI Bindings](#4.2).

Sources: [src/main/java/firmware/common/EFIDecompressor.java:25-34](), [src/main/java/firmware/common/TianoDecompressor.java:25-33](), [src/main/java/util/JNILibraryLoader.java:37-40]()

---

