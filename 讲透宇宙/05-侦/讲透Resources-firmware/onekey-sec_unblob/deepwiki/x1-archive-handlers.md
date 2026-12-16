<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · extra page Archive Handlers · fetched 2026-11-16 -->

# Archive Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.semgrep/disallow-cstruct-size-shadowing.yml](.semgrep/disallow-cstruct-size-shadowing.yml)
- [docs/handlers.md](docs/handlers.md)
- [python/unblob/handlers/__init__.py](python/unblob/handlers/__init__.py)
- [python/unblob/handlers/archive/_safe_tarfile.py](python/unblob/handlers/archive/_safe_tarfile.py)
- [python/unblob/handlers/archive/ar.py](python/unblob/handlers/archive/ar.py)
- [python/unblob/handlers/archive/arc.py](python/unblob/handlers/archive/arc.py)
- [python/unblob/handlers/archive/arj.py](python/unblob/handlers/archive/arj.py)
- [python/unblob/handlers/archive/cab.py](python/unblob/handlers/archive/cab.py)
- [python/unblob/handlers/archive/cpio.py](python/unblob/handlers/archive/cpio.py)
- [python/unblob/handlers/archive/dlink/encrpted_img.py](python/unblob/handlers/archive/dlink/encrpted_img.py)
- [python/unblob/handlers/archive/dmg.py](python/unblob/handlers/archive/dmg.py)
- [python/unblob/handlers/archive/engeniustech/engenius.py](python/unblob/handlers/archive/engeniustech/engenius.py)
- [python/unblob/handlers/archive/hp/bdl.py](python/unblob/handlers/archive/hp/bdl.py)
- [python/unblob/handlers/archive/hp/ipkg.py](python/unblob/handlers/archive/hp/ipkg.py)
- [python/unblob/handlers/archive/moxa/frm.py](python/unblob/handlers/archive/moxa/frm.py)
- [python/unblob/handlers/archive/par2.py](python/unblob/handlers/archive/par2.py)
- [python/unblob/handlers/archive/rar.py](python/unblob/handlers/archive/rar.py)
- [python/unblob/handlers/archive/sevenzip.py](python/unblob/handlers/archive/sevenzip.py)
- [python/unblob/handlers/archive/stuffit.py](python/unblob/handlers/archive/stuffit.py)
- [python/unblob/handlers/archive/tar.py](python/unblob/handlers/archive/tar.py)
- [python/unblob/handlers/archive/tesla/sbfh.py](python/unblob/handlers/archive/tesla/sbfh.py)
- [python/unblob/handlers/archive/xiaomi/hdr.py](python/unblob/handlers/archive/xiaomi/hdr.py)
- [python/unblob/handlers/filesystem/cramfs.py](python/unblob/handlers/filesystem/cramfs.py)
- [python/unblob/handlers/filesystem/iso9660.py](python/unblob/handlers/filesystem/iso9660.py)
- [tests/handlers/archive/test_arj.py](tests/handlers/archive/test_arj.py)
- [tests/handlers/archive/test_frm.py](tests/handlers/archive/test_frm.py)
- [tests/handlers/archive/test_tar.py](tests/handlers/archive/test_tar.py)
- [tests/handlers/compression/test_xz.py](tests/handlers/compression/test_xz.py)
- [tests/handlers/filesystem/test_jffs2.py](tests/handlers/filesystem/test_jffs2.py)
- [tests/handlers/filesystem/test_squashfs.py](tests/handlers/filesystem/test_squashfs.py)
- [tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm](tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt)
- [tests/integration/archive/par2/__input__/foo.erofs.img.par2](tests/integration/archive/par2/__input__/foo.erofs.img.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol00+01.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol00+01.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol01+02.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol01+02.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol03+04.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol03+04.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol07+08.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol07+08.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol15+16.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol15+16.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol31+20.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol31+20.par2)
- [tests/integration/archive/par2/__output__/.gitkeep](tests/integration/archive/par2/__output__/.gitkeep)
- [tests/integration/archive/tesla/sbfh/__input__/.gitkeep](tests/integration/archive/tesla/sbfh/__input__/.gitkeep)
- [tests/integration/archive/tesla/sbfh/__output__/.gitkeep](tests/integration/archive/tesla/sbfh/__output__/.gitkeep)
- [tests/test_unhex.py](tests/test_unhex.py)

</details>



Archive handlers are specialized components within the unblob system responsible for identifying and extracting content from archive file formats embedded in binary blobs. These handlers focus specifically on container formats that bundle multiple files together, as opposed to compression formats ([Compression Handlers](#2.3.2)) or filesystem images ([Filesystem Handlers](#2.3.3)).

## Purpose and Role

Archive handlers serve three primary functions:

1.  **Identifying archive formats** within binary data using signatures and pattern matching.
2.  **Validating the structure** of identified archive chunks through checksums and header verification.
3.  **Extracting contents** safely, handling path traversal protections and metadata reconstruction.

Sources: [python/unblob/handlers/archive/tar.py:103-132](), [python/unblob/handlers/archive/_safe_tarfile.py:146-180]()

## Architecture and Implementation

Archive handlers inherit from `StructHandler` (for fixed-structure formats) or `Handler`. They are registered in the `BUILTIN_HANDLERS` list [python/unblob/handlers/__init__.py:70-158](). Multi-volume archives are handled by `DirectoryHandlers` [python/unblob/handlers/__init__.py:160-165]().

### Code Entity Mapping

The following diagram bridges the archive format names to their specific implementation classes and extractor logic.

```mermaid
graph TD
    subgraph "Archive Handler Space"
        TH["TarUstarHandler"]
        ZH["ZIPHandler"]
        AH["ARJHandler"]
        HH["HDR1Handler"]
        SH["SevenZipHandler"]
    end

    subgraph "Logic Entities"
        TE["TarExtractor"]
        SE["SafeTarFile"]
        GE["HDRExtractor"]
        CE["Command (7z/unzip)"]
    end

    TH -->|"uses"| TE
    TE -->|"wraps"| SE
    HH -->|"uses"| GE
    ZH -->|"uses"| CE
    SH -->|"uses"| CE
    AH -->|"implements"| AH_VAL["_read_arj_main_header"]
```
Sources: [python/unblob/handlers/archive/tar.py:132-178](), [python/unblob/handlers/archive/arj.py:113-113](), [python/unblob/handlers/archive/xiaomi/hdr.py:175-175](), [python/unblob/handlers/__init__.py:113-130]()

## Standard Archive Formats

### TAR (Tape Archive)
The TAR handler supports Unix and USTAR variants. It uses a custom `SafeTarFile` wrapper to mitigate security risks associated with the standard library's `tarfile` module.

*   **Validation**: Calculates both signed and unsigned checksums of the 512-byte header [python/unblob/handlers/archive/tar.py:140-170]().
*   **Safety**: `SafeTarFile` explicitly checks for path traversal attempts [python/unblob/handlers/archive/_safe_tarfile.py:156-162]() and converts absolute paths to relative ones [python/unblob/handlers/archive/_safe_tarfile.py:147-153]().
*   **Padding**: Correctly identifies the end of the archive by looking for the end-of-archive marker (two zero blocks) and subsequent padding [python/unblob/handlers/archive/tar.py:75-93]().

### ARJ
The ARJ handler performs deep validation of the header size and internal checksums.
*   **Validation**: It reads the main header and verifies the CRC [tests/handlers/archive/test_arj.py:71-80]().
*   **Constraints**: Validates that header sizes are within expected bounds (e.g., not exceeding 2600 bytes) [tests/handlers/archive/test_arj.py:51-69]().

## Vendor-Specific Formats

Unblob includes specialized handlers for firmware archives from various vendors.

| Handler | Vendor | Description |
| :--- | :--- | :--- |
| `HDR1Handler` / `HDR2Handler` | Xiaomi | Firmware files with custom headers, CRC32, and blob offsets [python/unblob/handlers/archive/xiaomi/hdr.py:177-209](). |
| `MoxaFRMHandler` | Moxa | FRM firmware archives [python/unblob/handlers/archive/moxa/frm.py:18-18](). |
| `HPBDLHandler` | HP | BDL bundle format [python/unblob/handlers/__init__.py:109-109](). |
| `NetgearCHKHandler` | Netgear | CHK firmware format [python/unblob/handlers/__init__.py:96-96](). |
| `SBFHHandler` | Tesla | Wall Connector SBFH archive format [python/unblob/handlers/__init__.py:157-157](). |

### Example: Xiaomi HDR Implementation
The Xiaomi HDR handler uses a `HDRExtractor` that parses a list of blob offsets [python/unblob/handlers/archive/xiaomi/hdr.py:113-115](). It then iterates through each blob, validates its specific `blob_header_t` [python/unblob/handlers/archive/xiaomi/hdr.py:118-123](), and carves the data into the output directory [python/unblob/handlers/archive/xiaomi/hdr.py:108-108]().

## Data Flow: Archive Extraction

```mermaid
sequenceDiagram
    participant P as Processing Engine
    participant H as Archive Handler
    participant SP as StructParser
    participant E as Extractor
    participant FS as FileSystem/SafeWrapper

    P->>H: calculate_chunk(file, offset)
    H->>SP: parse(HEADER_STRUCT)
    SP-->>H: header_data
    H->>H: validate_checksums()
    H-->>P: ValidChunk(start, end)
    P->>E: extract(inpath, outdir)
    E->>FS: extractall()
    FS->>FS: check_path_safety()
    FS-->>P: ExtractResult(reports)
```
Sources: [python/unblob/handlers/archive/tar.py:134-175](), [python/unblob/handlers/archive/xiaomi/hdr.py:104-109](), [python/unblob/handlers/archive/_safe_tarfile.py:113-120]()

## Multi-Volume Archives
Some archive formats span multiple files. These are handled by `DirectoryHandlers` which operate on a directory level rather than a single blob chunk.
*   **7-Zip**: `MultiVolumeSevenZipHandler` [python/unblob/handlers/__init__.py:161-161]().
*   **Gzip**: `MultiVolumeGzipHandler` [python/unblob/handlers/__init__.py:162-162]().
*   **PAR2**: `MultiVolumePAR2Handler` [python/unblob/handlers/__init__.py:163-163]().

Sources: [python/unblob/handlers/__init__.py:160-165]()

---

