<!-- source: DeepWiki mcp.deepwiki.com · repo figurophobia/gore · page 3 Cryptography and Key Recovery · fetched 2026-11-16 -->

# Cryptography and Key Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto.rs](src/crypto.rs)
- [src/keyfind.rs](src/keyfind.rs)

</details>



## Purpose and Scope

The cryptography and key recovery subsystem in `gore` handles encrypted Godot project packs (`.pck`) and recovers embedded export keys from compiled game binaries. It mirrors the Godot engine's cryptographic implementation, specifically matching `core/io/file_access_encrypted.cpp` and `core/crypto/crypto_core.cpp` [src/crypto.rs:1-3](). 

This parent page provides a high-level summary of how cryptographic primitives and the parallel key search engine operate together. For deep technical specifications, structure layouts, and algorithm mechanics, refer to the child pages.

---

## 3.1 Crypto Primitives

Godot utilizes AES-256 in Cipher Feedback (CFB) mode alongside MD5 hashing for encrypted file access and pack headers. The `src/crypto.rs` module defines core operations including block encryption, CFB stream transformation, and the `EncryptedBlob` framing structure [src/crypto.rs:1-166](). It also provides utility routines to parse 64-character hexadecimal keys or derive keys from password strings using engine-compatible MD5 transformations [src/crypto.rs:168-192]().

For details, see [Crypto Primitives](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["AES-256-CFB Cipher"]
      B["Encrypted Blob Framing"]
      C["Key Derivation"]
    end
    subgraph "Code Entity Space"
      D["src/crypto.rs::cfb_decrypt"]
      E["src/crypto.rs::EncryptedBlob"]
      F["src/crypto.rs::key_from_password"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram: Bridging cryptographic concepts to code structures in `src/crypto.rs`.*

**Sources:** [src/crypto.rs:1-192]()

---

## 3.2 Key Search Engine

When a Godot exporter compiles a project with encryption, the 32-byte AES key (`KEY_LEN`) is embedded somewhere within the target executable binary. Recovering this key involves scanning millions of candidate windows and validating them against the encrypted file table [src/keyfind.rs:1-11](). 

The `src/keyfind.rs` module treats the encrypted file table as an oracle, testing candidates using multiple structural strictness tiers (`Strict`, `Loose`, `Weak`, `Utf8`) [src/keyfind.rs:19-33](). It leverages Rayon for parallel chunked scanning, employs prefilters to discard low-entropy byte sequences, and supports brute-force password evaluation [src/keyfind.rs:13-156]().

For details, see [Key Search Engine](#3.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Oracle Verification"]
      B["Scan Tiers"]
      C["Parallel Chunked Sweep"]
    end
    subgraph "Code Entity Space"
      D["src/keyfind.rs::Oracle"]
      E["src/keyfind.rs::Tier"]
      F["src/keyfind.rs::sweep_chunk"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram: Bridging key search concepts to code structures in `src/keyfind.rs`.*

**Sources:** [src/keyfind.rs:1-186](), [src/crypto.rs:1-9]()

---

