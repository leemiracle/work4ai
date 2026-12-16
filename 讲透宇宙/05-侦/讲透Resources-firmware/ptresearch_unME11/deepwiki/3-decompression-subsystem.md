<!-- source: DeepWiki mcp.deepwiki.com · repo ptresearch/unME11 · page 3 Decompression Subsystem · fetched 2026-11-16 -->

# Decompression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HuffDec11.py](HuffDec11.py)
- [unME11.py](unME11.py)

</details>



The decompression subsystem is responsible for restoring firmware modules to their original binary form during extraction. Depending on the compression type specified in the module's metadata, the subsystem routes raw payloads through uncompressed handlers, external LZMA utilities, or the built-in Huffman decoder (`HuffDec11`).

Sources: [unME11.py:102-115](), [HuffDec11.py:45-154]()

---

## Compression Type Dispatch

Firmware modules within Code Partition Directories (CPD) can be stored in different states: uncompressed, Huffman-encoded, or LZMA-compressed. The main orchestrator inspects the compression type identifier and dispatches the payload to the appropriate reconstruction routine via `decompress()`.

```
flowchart TD
    subcode["Natural Language Space"]
    code["Code Entity Space"]

    subcode["Compression Dispatch"] --> code["unME11.py:decompress(data, compType, length)"]
    
    code -->|COMP_TYPE_NOT_COMPRESSED| raw["Return Raw Data\nunME11.py:103-104"]
    code -->|COMP_TYPE_LZMA| lzma["LZMA Decompression\nunME11.py:LZMA_decompress()"]
    code -->|COMP_TYPE_HUFFMAN| huff["Huffman Decoder\nHuffDecoder.decompress()"]
```
*Figure 1: Compression type dispatch bridging natural language concepts to `unME11.py` routines.*

Sources: [unME11.py:102-115](), [unME11.py:135-142]()

---

## Supported Compression Formats

The subsystem supports three primary compression modes defined by `COMP_TYPE_*` constants:

| Compression Constant | Value | Description | Handler / Code Reference |
|----------------------|-------|-------------|--------------------------|
| `COMP_TYPE_NOT_COMPRESSED` | `0` | Raw payload requiring no transformation | `unME11.py:103-104` |
| `COMP_TYPE_HUFFMAN` | `1` | Custom Huffman encoded blocks using internal static/dynamic tables | `HuffDec11.py:HuffDecoder.decompress()` |
| `COMP_TYPE_LZMA` | `2` | Standard LZMA stream requiring an external system binary | `unME11.py:LZMA_decompress()` |

Sources: [unME11.py:102-115](), [unME11.py:135-142]()

---

## Child Pages & Detailed Architecture

For deeper technical implementation details, refer to the following child pages:

- **Huffman Decoder (HuffDec11) (#3.1)**: Covers the `HuffDecoder` lifecycle, table asset loading from `huff11.bin`, `prepareMap` lookup array generation, bitstream traversal via `enumCW`, and 4KB chunk decompression.
- **LZMA and Chunked Module Handling (#3.2)**: Covers external `lzma` tool invocation across platforms, handling of `HUFF_chunks`, and overall compression type dispatch workflows during module extraction.

Sources: [HuffDec11.py:45-154](), [unME11.py:89-115]()

---

