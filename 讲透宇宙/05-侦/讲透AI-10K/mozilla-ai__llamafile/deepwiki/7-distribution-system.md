<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 7 Distribution System · fetched 2026-11-19 -->

# Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/version.h](llamafile/version.h)

</details>



## Purpose and Scope

The Distribution System enables llamafile's core value proposition: **distributing and running Large Language Models as single-file executables**. This system combines three key technologies:

1.  **Cosmopolitan Libc** to create Actually Portable Executables (APE) that run on Linux, macOS, Windows, and FreeBSD without modification [README.md:14-23]().
2.  **ZIP-based model embedding** to package GGUF model weights inside the executable with proper memory alignment [llamafile/llamafile.c:70-182]().
3.  **Multi-Architecture Fat Binaries** containing optimized code paths for both x86_64 and aarch64 in a single file [llamafile/version.h:21-29]().

The result is a truly portable LLM distribution: users download one file, make it executable, and run it—no installation, no dependencies, no platform-specific builds [README.md:44-66]().

For details on the specific mechanisms, see the child pages:
*   For details on cross-platform portability, see [Cosmopolitan Libc Integration](#7.1).
*   For details on GGUF embedding and memory mapping, see [Embedded Model Format](#7.2).
*   For details on fat binary creation, see [Multi-Architecture Support](#7.3).

**Sources:** [README.md:13-24](), [llamafile/version.h:21-29]()

---

## Actually Portable Executable (APE) Format

### Cosmopolitan Libc Integration

Llamafile uses [Cosmopolitan Libc](https://github.com/jart/cosmopolitan), a C library that enables the creation of **Actually Portable Executables (APE)**. An APE is a single binary file that executes natively on multiple operating systems and architectures without requiring recompilation or separate builds [README.md:17-22]().

The APE format works by structuring the executable to be valid in multiple formats simultaneously (PE, ELF, Mach-O). At runtime, a small bootstrap shim detects the host platform and jumps to the appropriate platform-specific code path. Llamafile leverages `cosmo_once` and `cosmo_dlopen` to manage platform-specific initialization and dynamic library loading [llamafile/cuda.c:146-153]().

```mermaid
graph TB
    APE["llamafile Binary<br/>(APE Format)"]
    
    APE --> DETECT["APE Bootstrap<br/>(Platform Detection)"]
    
    subgraph OS_PATHS["Platform Execution Paths"]
        DETECT --> LINUX["Linux<br/>(ELF)"]
        DETECT --> MACOS["macOS<br/>(Mach-O)"]
        DETECT --> WINDOWS["Windows<br/>(PE/EXE)"]
        DETECT --> BSD["FreeBSD<br/>(ELF)"]
    end
    
    LINUX --> COSMO["Cosmopolitan Libc<br/>Unified System Call Interface"]
    MACOS --> COSMO
    WINDOWS --> COSMO
    BSD --> COSMO
    
    COSMO --> APP["llamafile_main()<br/>Inference Engine"]
```
**Diagram: APE Bootstrap and Platform Detection**

For details, see [Cosmopolitan Libc Integration](#7.1).

**Sources:** [README.md:19-22](), [llamafile/llamafile.c:19-24](), [llamafile/cuda.c:36-40]()

---

## ZIP-based Model Embedding

### GGUF in ZIP Archives

Llamafile embeds GGUF model weights inside the executable using the PKZIP format [llamafile/llamafile.c:70-82](). This allows the weights to be memory-mapped directly from the archive without extraction, provided they are stored uncompressed and properly aligned [llamafile/llamafile.c:170-182](). The system searches for the PKZIP End of Central Directory (EOCD) record at the end of the file to locate embedded models [llamafile/llamafile.c:110-136]().

The structure of a llamafile with an embedded model:

```mermaid
graph TD
    subgraph FILE_STRUCTURE["llamafile Single-File Structure"]
        APE_CODE["APE Executable Code<br/>(x86_64 + aarch64)"]
        
        subgraph ZIP_CONTAINER["PKZIP Archive (Appended)"]
            ALIGN["Padding for Alignment<br/>(zipalign)"]
            LHDR["Local File Header<br/>(kZipLfileHdrMagic)"]
            GGUF["GGUF Model Weights<br/>(Uncompressed)"]
            
            CDIR["Central Directory<br/>(kZipCfileHdrMagic)"]
            EOCD["End of Central Directory<br/>(kZipCdirHdrMagic)"]
        end
    end
    
    EOCD -- "ZIP_CDIR_OFFSET" --> CDIR
    CDIR -- "ZIP_CFILE_OFFSET" --> LHDR
    LHDR -- "Immediate" --> GGUF
```
**Diagram: Llamafile Internal File Layout**

### Memory Alignment Requirements

GPU backends require model weights to be aligned on specific boundaries for efficient memory mapping [llamafile/llamafile.c:170-182](). The internal `struct llamafile` manages the file mapping and references to the embedded content [llamafile/llamafile.c:59-68]().

For details, see [Embedded Model Format](#7.2).

**Sources:** [llamafile/llamafile.c:59-182](), [llamafile/zip.h:1-100](), [llamafile/llamafile.h:48-61]()

---

## Multi-Architecture Fat Binaries

### Dual x86_64 and aarch64 Support

Llamafile executables are "fat binaries" containing machine code for both x86_64 and aarch64 architectures. The distribution system ensures that the correct optimized kernels are selected at runtime. For example, on macOS ARM64, the system detects Apple Silicon (`IsXnuSilicon()`) and prioritizes the Metal backend [llamafile/cuda.c:85-88]().

| Feature | x86_64 Path | aarch64 Path |
| :--- | :--- | :--- |
| **Detection** | `!IsXnuSilicon()` | `IsXnuSilicon()` |
| **Backends** | CUDA, ROCm, Vulkan | Metal, Vulkan |
| **Library Extension** | `llamafile_get_dso_extension()` | `llamafile_get_dso_extension()` |

### Build Pipeline for Fat Binaries

The build system facilitates multi-architecture support by embedding source files and headers that can be compiled on the fly if a pre-built binary is not available [llamafile/metal.c:54-91]().

```mermaid
graph LR
    SRC["source.cpp"]
    
    SRC --> CC_X86["cc (x86_64)"]
    SRC --> CC_ARM["cc (aarch64)"]
    
    CC_X86 --> OBJ_X86["o/x86_64/source.o"]
    CC_ARM --> OBJ_ARM["o/aarch64/source.o"]
    
    OBJ_X86 --> FAT_BIN["llamafile (Fat Binary)"]
    OBJ_ARM --> FAT_BIN
```
**Diagram: Fat Binary Concept**

For details, see [Multi-Architecture Support](#7.3).

**Sources:** [llamafile/cuda.c:85-117](), [llamafile/metal.c:54-91](), [llamafile/llamafile.h:101-117]()

---

## Dynamic GPU Backend Loading

Llamafile supports dynamic loading of GPU acceleration backends (CUDA, ROCm, and Metal) at runtime [llamafile/cuda.c:22-31](). These backends are often provided as shared libraries (`.so` or `.dll`) that can be bundled within the llamafile's ZIP store and loaded using `cosmo_dlopen()` [llamafile/cuda.c:26-31]().

*   **CUDA/ROCm Backend:** Uses a shared `GpuBackend` structure and `GpuBackendDesc` to identify whether NVIDIA or AMD hardware is present [llamafile/cuda.c:44-62]().
*   **Metal Backend:** On macOS, the system can extract Metal source files (such as `ggml-metal.metal`) from the internal ZIP and compile a self-contained dylib at runtime using `posix_spawn` and the system compiler [llamafile/metal.c:23-48]().
*   **DSO Resolution:** The function `llamafile_try_load_prebuilt_dso` handles searching for platform-appropriate binaries in `/zip/`, the application directory, or the user's home directory [llamafile/llamafile.h:94-96]().

**Sources:** [llamafile/cuda.c:44-82](), [llamafile/metal.c:20-48](), [llamafile/llamafile.h:85-96]()

---

