<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 5 Compression Subsystem · fetched 2026-11-16 -->

# Compression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/contrib/dell_extract_hdr.py](scripts/contrib/dell_extract_hdr.py)
- [tests/test_compression.py](tests/test_compression.py)
- [uefi_firmware/compression/EfiCompressor.c](uefi_firmware/compression/EfiCompressor.c)
- [uefi_firmware/compression/Include/CompressionTypes.h](uefi_firmware/compression/Include/CompressionTypes.h)

</details>



## Purpose and Scope

The compression subsystem provides high-performance C implementations and Python C-extension bindings for the compression and decompression algorithms mandated by UEFI firmware standards. Firmware volumes frequently contain compressed sections (using UEFI/Tiano Tiano-compressed formats or LZMA) to optimize flash storage utilization. 

This parent page introduces the architecture of the `efi_compressor` extension, the underlying EDKII Tiano/EFI compression sources, and the vendored 7-Zip LZMA SDK wrappers. For detailed implementation mechanics, refer to the child pages:
- [efi_compressor Python Bindings](#5.1)
- [Tiano/EFI Compression Sources](#5.2)
- [LZMA Wrapper and 7-Zip SDK](#5.3)

---

## Subsystem Architecture Overview

The subsystem centers around the C extension module defined in `uefi_firmware/compression/EfiCompressor.c` [uefi_firmware/compression/EfiCompressor.c:1-337](). It exposes Python functions (`UefiCompress`, `UefiDecompress`, `EfiCompress`, `EfiDecompress`, `TianoCompress`, `TianoDecompress`, `LzmaCompress`, `LzmaDecompress`) that wrap low-level EDKII and LZMA routines defined via standard function typedefs in `CompressionTypes.h` [uefi_firmware/compression/Include/CompressionTypes.h:30-58]().

```mermaid
graph TD
    PyCaller["Python Caller (uefi.py)"] --> Ext["efi_compressor C Extension"]
    Ext --> Extract["Extract() (EfiCompressor.c:35)"]
    Extract --> AlgoSwitch{Algorithm Selection}
    AlgoSwitch -->|"Algorithm == 1"| EfiAlgo["EfiGetInfo / EfiDecompress"]
    AlgoSwitch -->|"Algorithm == 2"| TianoAlgo["TianoGetInfo / TianoDecompress"]
    AlgoSwitch -->|"Algorithm == 3"| LzmaAlgo["LzmaGetInfo / LzmaDecompress"]
    EfiAlgo --> TianoDir["Tiano/ Directory C Sources"]
    TianoAlgo --> TianoDir
    LzmaAlgo --> LzmaDir["LZMA/ Directory 7-Zip SDK"]

    subgraph Sources
        TianoDir
        LzmaDir
    end

    classDef default stroke:#000,fill:#fff;
```

**Sources:** `uefi_firmware/compression/EfiCompressor.c:35-100`, `uefi_firmware/compression/Include/CompressionTypes.h:30-58`

---

## 5.1 efi_compressor Python Bindings

The Python bindings expose core decompression and compression routines through `EfiCompressor.c` [uefi_firmware/compression/EfiCompressor.c:1-337](). It implements the central dispatcher function `Extract()` [uefi_firmware/compression/EfiCompressor.c:35-100]() which inspects the `Algorithm` parameter, queries required scratch sizes using `GETINFO_FUNCTION` pointers, allocates memory safely subject to a `MAX_DSTSZ` limit (100MB) [uefi_firmware/compression/EfiCompressor.c:32](), and executes the decompression routine.

The module is built with stable ABI support (`Py_LIMITED_API`/`abi3`) to simplify cross-platform wheel distribution and testing, as validated in `tests/test_compression.py` [tests/test_compression.py:12-28]().

For detailed function signatures, argument parsing rules (`PyArg_ParseTuple`), error handling (`errorHandling`), and ABI configuration, see [efi_compressor Python Bindings](#5.1).

```mermaid
graph TD
    PythonArgs["PyObject *Args"] --> Parse["PyArg_ParseTuple (EfiCompressor.c:132)"]
    Parse --> ExtractCall["Extract(SrcBuf, SrcDataSize, DstBuf, DstDataSize, type)"]
    ExtractCall --> MemCheck{DstSize <= MAX_DSTSZ}
    MemCheck -->|Yes| AllocDst["malloc(*DstSize)"]
    MemCheck -->|No| ErrOut["EFI_OUT_OF_RESOURCES"]
    AllocDst --> Decomp["DecompressFunction(...)"]
    Decomp --> ReturnBytes["PyBytes_FromStringAndSize(...)"]

    classDef default stroke:#000,fill:#fff;
```

**Sources:** `uefi_firmware/compression/EfiCompressor.c:35-150`, `tests/test_compression.py:10-86`

---

## 5.2 Tiano/EFI Compression Sources

The `Tiano/` directory houses the EDKII reference implementation for UEFI and Tiano compression formats. These algorithms rely on custom sliding window LZ77 compression coupled with adaptive Huffman coding. 

Key architectural differences between UEFI and Tiano implementations reside in their symbol table bit-widths (e.g., 4-bit versus 5-bit symbol tables) and header structures. 

For complete documentation on `Decompress.c`, `TianoCompress.c`, `EfiCompress.c`, and bit-stream parsing details, see [Tiano/EFI Compression Sources](#5.2).

**Sources:** `uefi_firmware/compression/Tiano/Decompress.h`

---

## 5.3 LZMA Wrapper and 7-Zip SDK

Modern UEFI firmware images frequently utilize LZMA compression for larger DXE drivers and application sections to achieve higher compression ratios. The subsystem bundles the 7-Zip SDK C sources under the `LZMA/` directory, wrapped via `LzmaCompress` and `LzmaDecompress` entry points (`UefiLzma.h`).

The wrapper handles dictionary size negotiation (`DEFAULT_LZMA_DICTIONARY_SIZE`), stream property encoding/decoding, and buffer reallocation when `EFI_BUFFER_TOO_SMALL` is returned [uefi_firmware/compression/EfiCompressor.c:187-200]().

For specifics regarding `LzmaDec.c`, `LzmaEnc.c`, `LzFind.c`, and buffer management wrappers, see [LZMA Wrapper and 7-Zip SDK](#5.3).

**Sources:** `uefi_firmware/compression/EfiCompressor.c:187-214`

---

