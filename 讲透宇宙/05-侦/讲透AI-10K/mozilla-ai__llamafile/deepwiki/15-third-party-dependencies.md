<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 15 Third-Party Dependencies · fetched 2026-11-19 -->

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/BUILD.mk](third_party/BUILD.mk)
- [third_party/mbedtls/README.llamafile](third_party/mbedtls/README.llamafile)
- [third_party/mbedtls/include/mbedtls/version.h](third_party/mbedtls/include/mbedtls/version.h)
- [third_party/sqlite/BUILD.mk](third_party/sqlite/BUILD.mk)
- [third_party/sqlite/README.llamafile](third_party/sqlite/README.llamafile)
- [third_party/sqlite/shell.c](third_party/sqlite/shell.c)
- [third_party/sqlite/sqlite3.c](third_party/sqlite/sqlite3.c)
- [third_party/sqlite/sqlite3.h](third_party/sqlite/sqlite3.h)
- [third_party/sqlite/sqlite3ext.h](third_party/sqlite/sqlite3ext.h)

</details>



The llamafile project bundles several mature third-party libraries to provide specialized functionality such as secure networking, persistent storage, image processing, and high-performance number conversion. These dependencies are integrated directly into the build system to ensure the project remains a self-contained, "actually portable" executable.

### Dependency Integration Overview

Llamafile uses a unified build system where third-party packages are included via `BUILD.mk` files [third_party/BUILD.mk:1-4](). This allows the project to apply local patches and specific compiler flags to external code to maintain compatibility with Cosmopolitan Libc. For instance, the SQLite integration uses `-mgcc` and several `SQLITE_ENABLE` flags to tune the engine for the llamafile environment [third_party/sqlite/BUILD.mk:22-54]().

**Dependency to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        HTTPS["HTTPS/TLS Support"]
        DB["Persistent Storage"]
        IMG["Image Decoding"]
        NUM["Number Formatting"]
        ALIGN["Weight Alignment"]
    end

    subgraph "Code Entity Space"
        MBED["mbedTLS (third_party/mbedtls)"]
        SQL["SQLite (third_party/sqlite/sqlite3.c)"]
        STB["STB (third_party/stb)"]
        DC["double-conversion"]
        ZA["zipalign (third_party/zipalign/zipalign.c)"]
    end

    HTTPS --> MBED
    DB --> SQL
    IMG --> STB
    NUM --> DC
    ALIGN --> ZA

    MBED -.-> "sslroot.pem"
    SQL -.-> "sqlite3_open()"
    STB -.-> "stbi_load_from_memory()"
    ZA -.-> "PKZIP_Alignment"
```

**Sources:** [third_party/BUILD.mk:1-12](), [third_party/mbedtls/README.llamafile:1-3](), [third_party/sqlite/README.llamafile:1-3](), [third_party/sqlite/BUILD.mk:22-54]()

---

### TLS and Security Libraries

Llamafile integrates **mbedTLS**, a library developed by ARM Limited, to provide TLS support for its embedded HTTP server [third_party/mbedtls/README.llamafile:1-3](). This enables secure HTTPS communication when running in server mode. The codebase includes a mapping header to ensure standard include paths like `<mbedtls/version.h>` point to the vendored copy [third_party/mbedtls/include/mbedtls/version.h:1-4]().

The integration includes specific performance enhancements for x86-64 architectures [third_party/mbedtls/README.llamafile:14-16](). It also bundles a root certificate store to allow llamafile to verify external connections when acting as a client (e.g., in API mode).

For details, see [TLS and Security Libraries](#15.1).

**Sources:** [third_party/mbedtls/README.llamafile:1-16](), [third_party/mbedtls/include/mbedtls/version.h:1-4]()

---

### SQLite and Media Libraries

For persistence and media handling, llamafile bundles the following:

*   **SQLite**: The world's most widely deployed database engine. Llamafile uses the SQLite amalgamation (version 3.47.1), which combines the entire core library into a single `sqlite3.c` file for maximum compiler optimization [third_party/sqlite/sqlite3.c:1-8](). The library is configured with extensive features enabled, including FTS5, RTREE, and Math functions [third_party/sqlite/BUILD.mk:38-42](). The project also includes the `shell.c` to build a standalone `sqlite3` shell utility [third_party/sqlite/BUILD.mk:16-18]().
*   **STB**: A collection of single-file public domain libraries used primarily for image decoding in multimodal (LLaVA) modes and audio processing in whisperfile via `stb_vorbis`.

**Library Components**

| Library | Primary Files | Purpose |
| :--- | :--- | :--- |
| **SQLite** | `sqlite3.c`, `sqlite3.h` | Persistent storage and SQL query engine [third_party/sqlite/BUILD.mk:6-11]() |
| **STB Image** | `stb_image.h` | Decoding JPG, PNG, etc., for vision models |
| **STB Vorbis** | `stb_vorbis.c` | Audio decoding for whisperfile |

For details, see [SQLite and Media Libraries](#15.2).

**Sources:** [third_party/sqlite/sqlite3.c:1-22](), [third_party/sqlite/shell.c:1-32](), [third_party/sqlite/BUILD.mk:6-12](), [third_party/sqlite/README.llamafile:1-16](), [third_party/sqlite/sqlite3.h:149-151]()

---

### Utility Dependencies

Llamafile also includes specialized utilities to manage its unique distribution format:

*   **double-conversion**: Provides binary-to-text and text-to-binary routines for IEEE doubles, ensuring fast and accurate number formatting in JSON responses.
*   **zipalign**: A utility used during the build process to ensure that model weights embedded within the ZIP-based APE executable are aligned to 64KB boundaries [third_party/BUILD.mk:15-20](). This alignment is critical for memory-mapping weights directly onto GPUs. It is compiled with `zlib` support from the Cosmopolitan toolchain [third_party/BUILD.mk:24-26]().

**Build Integration Diagram**

```mermaid
graph LR
    subgraph "Build Process"
        CC["Compiler (cosmocc)"]
        ZA["zipalign (third_party/zipalign/zipalign.c)"]
    end

    subgraph "Output (APE)"
        EXE["llamafile executable"]
        subgraph "Embedded ZIP"
            GGUF["Model Weights (64KB Aligned)"]
        end
    end

    CC --> EXE
    ZA --> GGUF
    GGUF -- "mmap()" --> EXE
```

**Sources:** [third_party/BUILD.mk:15-30](), [third_party/double-conversion/BUILD.mk:1]()

---

