<!-- source: DeepWiki mcp.deepwiki.com · repo d3v1l401/FindCrypt-Ghidra · page 3 Signature Database (.d3v) · fetched 2026-11-16 -->

# Signature Database (.d3v)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt_ghidra/database.d3v](findcrypt_ghidra/database.d3v)

</details>



## Purpose and Scope

This parent page provides an overview of the `.d3v` signature database artifact, its underlying storage mechanics, and the runtime state files associated with signature management in FindCrypt Ghidra. The `.d3v` database serves as the centralized repository of cryptographic constants, magic values, and S-boxes used by the scanning engine to identify embedded cryptographic algorithms within binary code. 

As a parent documentation node, this page summarizes the high-level architecture. For comprehensive technical details, consult the following child pages:
- For low-level binary layout specifics, endianness, and compression wrappers, see [Binary Format Specification](#3.1).
- For details regarding stored cryptographic signature entries and local update tracking semantics, see [Database Contents and Update State Files](#3.2).

Sources: [findcrypt_ghidra/database.d3v:1-31]()

---

## 3.1 Binary Format Specification Overview

The compiled signature database artifact (`database.d3v`) relies on a structured binary format designed for efficient parsing and decompression during script initialization. The file begins with a distinct magic header value (`0xD3010401`) followed by entry count descriptors, string identifiers for algorithm names, compression flags, element sizes, and serialized payload buffers [findcrypt_ghidra/database.d3v:1-31](). Payloads containing sparse or dense constant arrays are typically compressed using GZIP/zlib layers to minimize storage overhead.

```mermaid
graph TD
  title["Database Binary Structure Mapping"]
  DatabaseArtifact["database.d3v"] --> MagicHeader["Magic_0xD3010401"]
  DatabaseArtifact --> HeaderMetadata["Header_Entry_Count"]
  DatabaseArtifact --> EntryRecords["Algorithm_Entry_Records"]
  EntryRecords --> NameField["Algorithm_Name_String"]
  EntryRecords --> FlagsField["Compression_Flag_Element_Size"]
  EntryRecords --> PayloadBuffer["GZIP_Compressed_Payload_Buffer"]
```

For a granular breakdown of byte offsets, header backpatching mechanics, and element layouts, refer to [Binary Format Specification](#3.1).

Sources: [findcrypt_ghidra/database.d3v:1-31]()

---

## 3.2 Database Contents and Update State Files Overview

The `database.d3v` artifact embeds signatures for a vast catalog of cryptographic primitives, including hashes (e.g., `SHA_1`, `MD5`, `HAVAL`), block/stream ciphers (`RC5_RC6`, `TEA_DELTA`, `Sosemanuk_MulTables_B32`, `SEED_s0`), and advanced structures like `KeccakF1600Constants` [findcrypt_ghidra/database.d3v:1-28](). 

```mermaid
graph TD
  title["Database Contents and State Management Mapping"]
  RuntimeEnvironment["FindCrypt_Ghidra_Runtime"] --> CoreDatabase["database.d3v"]
  RuntimeEnvironment --> StateFiles["Local_State_Registry"]
  CoreDatabase --> CryptoSignatures["Crypto_Signatures_Registry"]
  CryptoSignatures --> HashPrimitives["SHA1_MD5_SHA256"]
  CryptoSignatures --> CipherPrimitives["AES_RC5_TEA_SEED"]
  StateFiles --> LastUpdate["last_update.txt"]
  StateFiles --> ScriptUpdate["script_update.txt"]
  StateFiles --> LastChlog["last_chlog.txt"]
```

In addition to the core signature definitions, the runtime environment utilizes auxiliary state files (`last_update.txt`, `script_update.txt`, and `last_chlog.txt`) stored alongside the database to coordinate remote synchronization, verify script versions, and cache changelogs.

For complete coverage of the stored algorithms and state file semantics, refer to [Database Contents and Update State Files](#3.2).

Sources: [findcrypt_ghidra/database.d3v:1-31]()

---

