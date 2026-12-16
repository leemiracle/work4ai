<!-- source: DeepWiki mcp.deepwiki.com · repo ptresearch/unME11 · extra page Manifests and Cryptographic Verification · fetched 2026-11-16 -->

# Manifests and Cryptographic Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section covers the parsing of module manifests, cryptographic blocks, RSA public keys, exponents, signatures, and the SHA-256 public key hash verification mechanism against trusted root hashes (`aPubKeyHash`) within the Intel ME 11.x firmware unpacking pipeline.

Sources: [unME11.py:1-190]()

---

## Trusted Public Key Hash Registry (`aPubKeyHash`)
Intel ME firmware images secure their components using cryptographic signatures verified against known root public keys. The `unME11` script maintains a hardcoded global array of trusted public key hashes, `aPubKeyHash`, containing 256-bit (32-byte) SHA-256 digests encoded as hexadecimal strings [unME11.py:74-83](). 

Each entry in `aPubKeyHash` is decoded from hexadecimal into binary representation upon initialization:
- Array length: 8 entries [unME11.py:74-83]().
- Hash algorithm: SHA-256 (32 bytes per entry).
- Usage: Validates the public key embedded within the firmware manifest against trusted platform roots.

Sources: [unME11.py:74-83]()

### Public Key Hash Verification Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Trusted Root Hashes"]
        B["Firmware Manifest Block"]
        C["SHA-256 Hash Check"]
    end

    subgraph "Code Entity Space"
        D["aPubKeyHash[unME11.py:74-83]"]
        E["StructReader[unME11.py:34-73]"]
        F["hashlib.sha256[unME11.py:2]"]
    end

    A --> D
    B --> E
    C --> F
    D --> C
    E --> C
```
Sources: [unME11.py:2-83]()

---

## Binary Struct Parsing Support (`StructReader`)
Cryptographic headers, manifests, and metadata structures are parsed from binary firmware blobs using the `StructReader` class [unME11.py:34-73](). `StructReader` provides stateful offset tracking, endianness control, and strict field validation against expected magic values or constants.

Key methods and attributes of `StructReader`:
- `__init__(self, ab, base=0, isLE=True)`: Initializes the byte array view `ab`, base offset, and little-endian (`<`) or big-endian (`>`) byte order [unME11.py:35-39]().
- `read(self, obj, stDef, o=None)`: Unpacks binary fields according to struct definitions (`stDef`), performs assertions or warnings if expected values do not match, and updates internal offset `self.o` [unME11.py:49-69]().
- `sizeLeft(self)`: Returns the number of unread bytes remaining in the buffer [unME11.py:41-42]().
- `done(self)`: Asserts that all bytes in the buffer have been successfully consumed [unME11.py:71-72]().

Sources: [unME11.py:34-73]()

### Struct Unpacking and Verification Flow
```mermaid
graph TD
    subgraph "Parsing Flow"
        S1["Initialize StructReader[unME11.py:35-39]"] --> S2["Read Field Definitions[unME11.py:49-55]"]
        S2 --> S3{"Expected Value Provided?[unME11.py:56]"}
        S3 -- Yes --> S4{"Match Expected?[unME11.py:58-62]"}
        S4 -- No --> S5["Log Mismatch Warning[unME11.py:60-65]"]
        S4 -- Yes --> S6["Set Object Attribute[unME11.py:67]"]
        S3 -- No --> S6
        S6 --> S7["Advance Offset[unME11.py:68]"]
        S7 --> S8{"Buffer Complete?[unME11.py:71-72]"}
    end
```
Sources: [unME11.py:34-73]()

---

