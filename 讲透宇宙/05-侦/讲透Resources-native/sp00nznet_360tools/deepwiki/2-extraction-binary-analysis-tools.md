<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/360tools · page 2 Extraction & Binary Analysis Tools · fetched 2026-11-16 -->

# Extraction & Binary Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/extract_iso.py](tools/extract_iso.py)
- [tools/extract_pe.py](tools/extract_pe.py)
- [tools/extract_stfs.py](tools/extract_stfs.py)
- [tools/xex_info.py](tools/xex_info.py)

</details>



The purpose of this section is to provide a high-level overview of the Python utilities and tools located in `tools/` designed for unpacking Xbox 360 container formats (such as STFS packages and XDVDFS disc images), decrypting/decompressing XEX2 executables, and performing initial binary triage. Because this is a parent page, technical deep dives are delegated to dedicated child pages.

```mermaid
graph TD
    Container[""Xbox 360 Containers""] --> STFS[""STFS Package (LIVE/PIRS/CON)""]
    Container --> ISO[""Disc Image (XDVDFS / XGD1 / XGD2)""]
    Container --> XEX[""XEX2 Executable""]
    
    STFS --> ExtSTFS[""tools/extract_stfs.py""]
    ISO --> ExtISO[""tools/extract_iso.py""]
    XEX --> ExtPE[""tools/extract_pe.py""]
    XEX --> XexInfo[""tools/xex_info.py""]

    Sources: [tools/extract_stfs.py:34-43](), [tools/extract_iso.py:25-30](), [tools/extract_pe.py:54-71](), [tools/xex_info.py:11-24]()
```

---

## STFS Package Extraction

Xbox 360 downloadable content, arcade titles (XBLA), and updates are frequently packaged inside STFS containers bearing `LIVE`, `PIRS`, or `CON` magics [tools/extract_stfs.py:34-42](). The toolkit provides `tools/extract_stfs.py` to parse these headers, navigate the internal FAT-like file table situated at `0xC000` or `0xD000`, resolve cluster chains across hash table gaps using `get_cluster()`, and safely extract files onto the host filesystem [tools/extract_stfs.py:16-65]().

For details on magic validation, file table layout parsing, hash-gap calculations, filename sanitization, and the `start_block=0` edge case, see [STFS Package Extraction](#2.1).

Sources: [tools/extract_stfs.py:16-166]()

---

## Disc Image (XDVDFS) Extraction

Physical media and ISO backups employ the Xbox DVD File System (XDVDFS) format. The utility `tools/extract_iso.py` searches for known partition offsets (such as standard XGD2 or XGD1 offsets) or scans raw image chunks to locate the `MICROSOFT*XBOX*MEDIA` magic header [tools/extract_iso.py:21-97](). Once the partition is isolated, it parses the B-tree directory structure to recursively extract files via `extract_tree()` [tools/extract_iso.py:100-176]().

```mermaid
graph TD
    ISOFile[""ISO Binary Stream""] --> FindPart[""find_partition() [tools/extract_iso.py:33-97]""]
    FindPart --> ParseDir[""parse_dir() [tools/extract_iso.py:100-143]""]
    ParseDir --> ExtractTree[""extract_tree() [tools/extract_iso.py:146-176]""]
    ExtractTree --> OutFiles[""Extracted Game Files""]

    Sources: [tools/extract_iso.py:33-176]()
```

For details on XGD offsets, partition base calculation, and B-tree traversal rules, see [Disc Image (XDVDFS) Extraction](#2.2).

Sources: [tools/extract_iso.py:21-176]()

---

## XEX Decryption & Decompression

Xbox 360 executable files (`.xex`) are typically encrypted and compressed. Scripts like `tools/extract_pe.py` implement the XEX2 decryption pipeline—leveraging the hardcoded retail AES key to unlock per-file encryption keys stored within the security info header [tools/extract_pe.py:37-124](). Following decryption, basic blocks or LZX-compressed streams are unpacked to reconstruct the raw PE/COFF image [tools/extract_pe.py:141-189]().

For details on security info headers, AES-CBC decryption with zero IV, LZX decompression via `LZXDecoder`, and PE reconstruction, see [XEX Decryption & Decompression](#2.3).

Sources: [tools/extract_pe.py:37-189]()

---

## XEX Inspection & Triage Utilities

Before attempting static recompilation, titles undergo initial triage using standalone Python scripts. Utilities such as `tools/xex_info.py` dump optional headers, entry points, image base addresses, and imported library names [tools/xex_info.py:11-157](). Other companion helpers assist with parsing imports, discovering ABI addresses, and locating switch tables, though many of these tasks are now handled natively inside ReXGlue's internal analysis pipeline (`docs/binary-analysis.md`).

For details on header parsing scripts, import inventories, and their status relative to ReXGlue, see [XEX Inspection & Triage Utilities](#2.4).

Sources: [tools/xex_info.py:11-157]()

---

