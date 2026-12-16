<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · page 4 Compression and Encryption Engines · fetched 2026-11-16 -->

# Compression and Encryption Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.go](crypto.go)
- [fastlz.go](fastlz.go)
- [zlib.go](zlib.go)

</details>



## Purpose and Scope

This page provides a high-level overview of the block-level compression codecs (`Z1` Fast LZ and `Z3–Z9` Zlib) and the password-dependent CRC-16 stream cipher (`CRC16Cipher`) used across both the read and write paths of the `gho` codebase. 

In Norton Ghost GHO disk images, data blocks are either stored raw or compressed using custom variants of LZ77 (Fast LZ) or standard Zlib. When encryption is enabled, blocks and headers are further processed using a CRC-16 keystream.

```
Title: "CompressionAndEncryptionArchitecture"

graph TD
    subgraph "ReadPath"
        Open["gho.Open / DecompressPartition"] --> CheckEnc{"IsEncrypted(header)"}
        CheckEnc -->|Yes| Decrypt["CRC16Cipher.Decrypt"]
        CheckEnc -->|No| ParseBlock["Parse Block Header"]
        Decrypt --> ParseBlock
        ParseBlock -->|Z1| FastDecomp["FastLZDecompress"]
        ParseBlock -->|Z3-Z9| ZlibDecomp["ZlibDecompress"]
    end

    subgraph "WritePath"
        Create["gho.NewWriter / WritePartition"] --> SelectComp{"writeBlock"}
        SelectComp -->|FastLZ| FastComp["FastLZCompress"]
        SelectComp -->|Zlib| ZlibComp["ZlibCompress"]
        FastComp --> CheckWriteEnc{"Password Set?"}
        ZlibComp --> CheckWriteEnc
        CheckWriteEnc -->|Yes| Encrypt["CRC16Cipher.Encrypt"]
        CheckWriteEnc -->|No| FinalWrite["Write to Disk"]
        Encrypt --> FinalWrite
    end

    style Open fill:none,stroke:#000,stroke-width:1px
    style Create fill:none,stroke:#000,stroke-width:1px
```
Sources: [fastlz.go:8-166](), [zlib.go:13-95](), [crypto.go:18-98]()

---

## 4.1 Fast LZ (Z1) Decompressor

The Fast LZ decompressor implements a custom LZ77 compression variant reverse-engineered from Norton Ghost 11.5.1 [fastlz.go:8-23](). It uses a 4096-entry hash table initialized with a sentinel buffer (`fastLZSentinel`) to map literal runs and match references efficiently [fastlz.go:3-48]().

For deep technical details on control words, token packing, and match copying logic, see [Fast LZ (Z1) Decompressor](#4.1).

Sources: [fastlz.go:1-173]()

---

## 4.2 Fast LZ (Z1) Compressor

The Fast LZ compressor mirrors the decompressor's token layout, packing literals and match references into 16-bit control words while maintaining hash-table synchronization [fastlz.go:1-173](). If the compression ratio fails to reduce block size, it falls back to storing the block uncompressed (indicated by `byte[0] == 1`) [zlib.go:15-30]().

For deep technical details on token generation and hash state updates, see [Fast LZ (Z1) Compressor](#4.2).

Sources: [fastlz.go:1-173](), [zlib.go:11-95]()

---

## 4.3 Zlib (Z3–Z9) Codec

The Zlib codec handles standard compression levels `Z3` through `Z9` via `ZlibCompress` and `ZlibDecompress` [zlib.go:13-95](). To minimize heap allocations during bulk extraction operations, `ZlibDecompress` utilizes a global `sync.Pool` (`zlibReaderPool`) for reader reuse [zlib.go:10-64]().

For deep technical details on block header handling, pool management, and error semantics, see [Zlib (Z3–Z9) Codec](#4.3).

Sources: [zlib.go:1-95]()

---

## 4.4 CRC-16 Stream Cipher

Encryption in GHO archives is handled by `CRC16Cipher`, a stream cipher based on the CRC-16/ARC polynomial (`0xA001`) [crypto.go:8-37](). The password initializes the CRC state, and each plaintext or ciphertext byte updates the running state while generating the XOR keystream [crypto.go:39-78](). Header encryption flags are verified using `IsEncrypted` [crypto.go:88-98]().

For deep technical details on state initialization, in-place `Encrypt`/`Decrypt` routines, and header flag detection, see [CRC-16 Stream Cipher](#4.4).

Sources: [crypto.go:1-98]()

---

