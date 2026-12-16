<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 4 Supporting Data Files · fetched 2026-11-16 -->

# Supporting Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FileTable.dat](FileTable.dat)
- [Huffman.dat](Huffman.dat)
- [README.md](README.md)

</details>



This page describes the three `.dat` files that ME Analyzer requires to operate, explains the distinct role each file plays, and documents why all three must be present alongside `MEA.py`. For a detailed treatment of `MEA.dat` specifically, see [Firmware Database (MEA.dat)](#2). For deeper coverage of `Huffman.dat` see [Huffman.dat](#4.1), and for `FileTable.dat` see [FileTable.dat](#4.2).

---

## Overview

ME Analyzer ships as exactly four files:

| File | Role |
|---|---|
| `MEA.py` | Main analysis script |
| `MEA.dat` | Firmware identity database — unique keys, family/version/SKU/health metadata |
| `Huffman.dat` | Huffman code tables — lossless decompression of CSE firmware payloads |
| `FileTable.dat` | CSE File Table reference data — resolves files within the VFS (FTBL/EFST structures) |

[README.md:134-134]()

All three `.dat` files must reside in the same directory as `MEA.py`. If any file is absent, the functionality that depends on it will be unavailable or `MEA.py` will abort with an error at startup. The three files serve independent functions and are consumed at different stages of the analysis pipeline.

---

## Role of Each File in the Pipeline

The diagram below maps each data file to the pipeline stage it supports and the command-line flag that triggers it.

**Diagram: Data files and their pipeline entry points**

```mermaid
flowchart TD
    FW["Firmware input file"]

    FW --> FamilyDetect["Family Detection\n(always active)"]
    FW --> StructParse["Structural Parsing\n(always active)"]
    FW --> UnpackFlag["Unpacking\n(-unp86 flag)"]

    MEAdat["MEA.dat"] -->|"unique keys + metadata"| FamilyDetect
    MEAdat -->|"RSA / checksum reference"| StructParse

    StructParse --> FTBL["CSE File Table\nFTBL / EFST"]
    FTBL -->|"file ID lookup"| FileTabledat["FileTable.dat"]
    FileTabledat --> VFS["CSE Virtual File System\nVFS output"]

    UnpackFlag --> HuffDecode["Huffman payload decode"]
    HuffDecode -->|"code tables"| Huffmandat["Huffman.dat"]
    Huffmandat --> UnpackedFiles["Unpacked CSE / GSC / IUP files"]
```

Sources: [README.md:38-47](), [README.md:121-134]()

---

## Functional Dependency Summary

The table below shows which operations are blocked when a file is missing.

| Missing file | Operations lost |
|---|---|
| `MEA.dat` | Family detection, firmware classification, unknown-firmware flagging, RSA/checksum validation — effectively the entire analysis |
| `Huffman.dat` | Decompression of CSE/GSC firmware payloads during `-unp86` unpacking |
| `FileTable.dat` | Resolving named files within the CSE Virtual File System (VFS) during `-unp86` unpacking |

All three are required for a complete run with `-unp86`. Without `Huffman.dat` or `FileTable.dat`, basic identification and metadata reporting still works, but unpacking is incomplete or impossible.

---

## MEA.dat

`MEA.dat` is the primary identity database. It stores unique signature keys that allow `MEA.py` to identify every known Engine, Graphics, and Independent firmware variant, together with associated metadata (family, version, SKU, release, SVN, VCN, health status, RSA signature data, and checksums).

It is consulted during the first stage of analysis on every firmware file. See [Firmware Database (MEA.dat)](#2) for a full description.

---

## Huffman.dat

`Huffman.dat` contains the Huffman coding tables used to decompress code partitions inside CSE and GSC firmware images. CSE firmware payloads are compressed with a lossless Huffman scheme; the tables needed to reverse this compression are stored externally in `Huffman.dat` rather than embedded in `MEA.py`.

This file is only accessed when the `-unp86` flag is active. See [Huffman.dat](#4.1) for full details.

---

## FileTable.dat

`FileTable.dat` is a JSON-encoded reference database for CSE File Table (`FTBL`) and Extended File System Table (`EFST`) structures. Each entry in the file maps a numeric file ID (as found in the VFS) to a filesystem path and a set of metadata attributes. `MEA.py` uses this mapping to assign human-readable paths to the binary file records encountered during VFS traversal.

**Diagram: FileTable.dat JSON structure to VFS resolution**

```mermaid
flowchart LR
    VFS_record["VFS binary record\ncontains: file_id hex"]

    VFS_record -->|"lookup by file_id"| FTBLblock["FileTable.dat\nJSON key path:\nversion → variant → FTBL → file_id"]

    FTBLblock -->|"returns"| PathMeta["VFS path string\ne.g. /home/amt/rtfd/UUID\n+ size, owner, permissions flags"]

    PathMeta --> UnpackedFile["Named output file\nunder -unp86"]
```

Sources: [FileTable.dat:1-10]()

### FileTable.dat JSON Schema

The file is organized as a three-level JSON object:

```
{
  "<firmware_version>" : {
    "<firmware_variant>" : {
      "FTBL" : {
        "<file_id_hex>" : "<vfs_path>,<flags...>",
        ...
      }
    }
  }
}
```

A concrete excerpt from the file:

[FileTable.dat:1-15]()

For example, the key path `"01" → "0A" → "FTBL" → "10002000"` resolves to:

```
/home/ish_srv/bios2ish,1,0,0,3592,0,61,256,384
```

The comma-separated value encodes: VFS path, integrity flag, encryption flag, anti-replay flag, maximum size, quota owner, partition owner, file index, and access permissions.

**Diagram: FileTable.dat key hierarchy matched to binary structures**

```mermaid
graph TD
    FTdat["FileTable.dat\n(JSON file)"]

    FTdat --> VersionKey["version key\ne.g. \"01\""]
    VersionKey --> VariantKey["variant key\ne.g. \"0A\""]
    VariantKey --> FTBLKey["structure type key\n\"FTBL\" or \"EFST\""]
    FTBLKey --> FileIDKey["file ID key\ne.g. \"10002000\""]
    FileIDKey --> ValueStr["value string\npath,int_flag,enc_flag,ar_flag,\nmax_size,quota,owner,idx,perms"]

    VFSstruct["CSE_VFS binary\nfile entry in firmware"]
    VFSstruct -->|"file_id field"| FileIDKey
    ValueStr -->|"path field"| OutputPath["output file path\nduring -unp86 extraction"]
```

Sources: [FileTable.dat:1-20](), [README.md:43-45]()

---

## Update Cadence

`MEA.dat` is updated most frequently — independent "DB releases" are published between full tool releases when new firmware variants are discovered. `Huffman.dat` and `FileTable.dat` change only when Intel introduces new compression variants or new VFS file definitions respectively.

The GitHub Releases page lists both "ME Analyzer vX.Y.Z" releases (which include all four files) and "DB rXY" releases (which update `MEA.dat` only).

[README.md:132-135]()

---

