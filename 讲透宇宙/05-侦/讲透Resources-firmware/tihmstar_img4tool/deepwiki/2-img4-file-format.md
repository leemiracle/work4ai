<!-- source: DeepWiki mcp.deepwiki.com · repo tihmstar/img4tool · page 2 IMG4 File Format · fetched 2026-11-16 -->

# IMG4 File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img4tool/ASN1DERElement.cpp](img4tool/ASN1DERElement.cpp)
- [img4tool/img4tool.cpp](img4tool/img4tool.cpp)
- [include/img4tool/img4tool.hpp.in](include/img4tool/img4tool.hpp.in)

</details>



This page documents the binary structure of the Apple IMG4 format as understood and implemented by `img4tool`. It covers the nested ASN.1 DER layout, each component type and its internal fields, private tag encoding, and how payload encryption and compression are indicated within the format. For documentation of the library API that reads and writes these structures, see [Library Reference](#3). For CLI usage, see [Command-Line Interface](#4).

---

## Overview

IMG4 is Apple's firmware packaging format used in iOS, macOS, and related platforms. Every IMG4 file — and each of its component types — is encoded as ASN.1 DER (Distinguished Encoding Rules). The format nests up to four distinct components inside a top-level SEQUENCE, all sharing the same encoding conventions.

The four component types are:

| Tag  | Full Name       | Role |
|------|-----------------|------|
| `IMG4` | Container       | Top-level wrapper; holds the other three |
| `IM4P` | Image Payload   | The actual firmware binary (possibly compressed and/or encrypted) |
| `IM4M` | Image Manifest  | Cryptographic manifest: hashes, board identity, and RSA signature |
| `IM4R` | Image Restore Info | Nonce data used during signed restore |
| `IM4C` | Image Certificate | (Recognised by `isIM4C`; not always present) |

---

## ASN.1 Encoding Conventions

All structures use standard DER encoding: a 1-byte tag, a length field (1 or more bytes), and a payload. `img4tool` represents every element through the `ASN1DERElement` class ([include/img4tool/ASN1DERElement.hpp]()).

Two tag classes are used throughout:

- **Universal** — standard ASN.1 types (`SEQUENCE`, `SET`, `INTEGER`, `OCTET STRING`, `IA5String`).
- **Private** — Apple-defined 4-character codes such as `MANB`, `MANP`, `BNCN`, `KBAG`, `DGST`, etc. The first byte of a private tag is always `0xFF`; the tag number is then encoded in subsequent bytes using 7-bit groups (base-128), as decoded in `parsePrivTag` ([img4tool/img4tool.cpp:320-361]()).

The `isConstructed` bit follows standard DER rules: `SEQUENCE` and `SET` are always constructed; primitive types (`INTEGER`, `OCTET STRING`, `IA5String`) are not.

---

## Top-Level IMG4 Container

**Diagram: IMG4 SEQUENCE structure (field indices map to ASN1DERElement operator[])**

```mermaid
block-beta
  columns 1
  block:IMG4["IMG4 SEQUENCE (Universal, Constructed)"]
    columns 1
    f0["[0] IA5String: \"IMG4\""]
    f1["[1] IM4P SEQUENCE"]
    f2["[2] [0] ContextSpecific, Constructed → IM4M SEQUENCE"]
    f3["[3] [1] ContextSpecific, Constructed → IM4R SEQUENCE"]
  end
```

Sources: [img4tool/img4tool.cpp:370-418](), [img4tool/img4tool.cpp:592-626]()

The outer `IMG4` element is a Universal SEQUENCE. Its children are accessed by integer index via `ASN1DERElement::operator[]`:

| Index | Tag | Content |
|-------|-----|---------|
| 0 | `IA5String` | Literal string `"IMG4"` — format identifier |
| 1 | `SEQUENCE` | IM4P element |
| 2 | `[0]` ContextSpecific Constructed | Wrapper around IM4M |
| 3 | `[1]` ContextSpecific Constructed | Wrapper around IM4R |

`getIM4MFromIMG4` ([img4tool/img4tool.cpp:592-610]()) unwraps the `[0]` context-specific container to return the inner IM4M SEQUENCE. `getIM4RFromIMG4` ([img4tool/img4tool.cpp:612-626]()) does the same for `[1]`.

---

## IM4P — Image Payload

**Diagram: IM4P SEQUENCE field layout**

```mermaid
flowchart TD
  IM4P["IM4P\nSEQUENCE (Universal, Constructed)"]
  IM4P --> i0["[0] IA5String: &quot;IM4P&quot;"]
  IM4P --> i1["[1] IA5String: 4-char type tag\ne.g. ibss, rkrn, logo, sepi"]
  IM4P --> i2["[2] IA5String: description string"]
  IM4P --> i3["[3] OCTET STRING: payload bytes\n(raw, compressed, or encrypted)"]
  IM4P --> i4["[4] OCTET STRING: KBAG\n(optional, present if encrypted)"]
  IM4P --> i5["[4 or 5] SEQUENCE: bvx2 compression metadata\n(optional, present if bvx2 compressed)"]
  IM4P --> i6["[5 or 6] [0] ContextSpecific: PAYP\n(optional)"]
```

Sources: [img4tool/img4tool.cpp:420-511](), [img4tool/img4tool.hpp.in:65-68]()

| Index | Type | Description |
|-------|------|-------------|
| 0 | `IA5String` | Literal `"IM4P"` |
| 1 | `IA5String` (4 bytes) | Component type code — always exactly 4 characters (enforced at construction) |
| 2 | `IA5String` | Human-readable description; for SEPI components, may be ASN.1-encoded hex |
| 3 | `OCTET STRING` | Raw payload data (may carry a magic prefix for compression detection) |
| 4 | `OCTET STRING` | KBAG structure (optional; present only for encrypted payloads) |
| 4 or 5 | `SEQUENCE` | bvx2 compression metadata: `[version: INTEGER, uncompressedSize: INTEGER]` |
| 5 or 6 | `[0]` ContextSpecific | Optional PAYP sub-structure |

The type field at index 1 is the 4-char tag used throughout Apple's firmware signing system, e.g. `ibss`, `ibec`, `rkrn`, `logo`, `sepi`.

### KBAG — Key Bag

The KBAG field (index 4 of IM4P) is an `OCTET STRING` whose payload is itself a DER-encoded `SEQUENCE`. It holds one or more inner SEQUENCEs, each carrying a keybag entry:

**Diagram: KBAG internal structure**

```mermaid
flowchart TD
  KBAG_OCTET["OCTET STRING (IM4P[4])"]
  KBAG_OCTET --> KBAG_SEQ["SEQUENCE"]
  KBAG_SEQ --> KB1["SEQUENCE (production KBAG)"]
  KBAG_SEQ --> KB2["SEQUENCE (development KBAG)"]
  KB1 --> num1["INTEGER: num = 1"]
  KB1 --> iv1["OCTET STRING: 16-byte AES IV (encrypted)"]
  KB1 --> key1["OCTET STRING: 32-byte AES Key (encrypted)"]
  KB2 --> num2["INTEGER: num = 2"]
  KB2 --> iv2["OCTET STRING: 16-byte AES IV (encrypted)"]
  KB2 --> key2["OCTET STRING: 32-byte AES Key (encrypted)"]
```

Sources: [img4tool/img4tool.cpp:748-800](), [img4tool/img4tool.cpp:81-121]()

- `num = 1` is the production KBAG; `num = 2` is the development KBAG.
- The IV is 16 bytes; the key is 32 bytes. Both are AES-CBC parameters, encrypted by the GID key baked into the Apple SoC.
- `getKBAG(im4p, kbagNum)` ([img4tool/img4tool.cpp:748-800]()) returns the concatenated IV + Key for the requested `kbagNum` as a `tihmstar::Mem` buffer.
- `im4pContainsKBAG` ([img4tool/img4tool.cpp:729-746]()) checks for the presence of the KBAG OCTET at index 4.

### Payload Data and Compression Markers

The raw payload at index 3 of IM4P may be compressed. Compression type is detected by a magic prefix at the start of the payload bytes, checked inside `uncompressIfNeeded` ([img4tool/img4tool.cpp:803-867]()):

| Magic prefix | Compression algorithm | Handler |
|---|---|---|
| `complzss` (8 bytes) | LZSS | `tryLZSS()` from `lzssdec.c` |
| `bvx2` (4 bytes) | LZFSE / bvx2 | `lzfse_decode_buffer()` from libcompression or liblzfse |
| _(none)_ | Uncompressed | Data used as-is |

For `bvx2`-compressed payloads, a companion `SEQUENCE` is embedded in the IM4P at index 4 or 5 (after an optional KBAG) with two INTEGER children: `version` (must equal `1`) and the uncompressed size in bytes.

Payload decryption (AES-256-CBC) is performed by `decryptPayload` ([img4tool/img4tool.cpp:989-1027]()) before decompression. The full pipeline is:

```
IM4P[3] → decryptPayload (AES-CBC, IV+Key from KBAG) → uncompressIfNeeded → raw bytes
```

exposed via `getPayloadFromIM4P` ([img4tool/img4tool.cpp:869-894]()).

---

## IM4M — Image Manifest

**Diagram: IM4M SEQUENCE field layout**

```mermaid
flowchart TD
  IM4M["IM4M SEQUENCE (Universal, Constructed)"]
  IM4M --> m0["[0] IA5String: &quot;IM4M&quot;"]
  IM4M --> m1["[1] INTEGER: version"]
  IM4M --> m2["[2] SET → MANB private tag"]
  IM4M --> m3["[3] RSA signature bytes"]
  IM4M --> m4["[4] Certificate chain (X.509)"]

  m2 --> MANB["MANB private tag\n(private tag number = &quot;MANB&quot;)"]
  MANB --> MANB_seq["SEQUENCE"]
  MANB_seq --> MB0["[0] IA5String: &quot;MANB&quot;"]
  MANB_seq --> MB1["[1] SET of private-tagged entries"]

  MB1 --> MANP["MANP private tag"]
  MB1 --> COMP["Per-component entry\ne.g. DGST, hash data"]

  MANP --> MANP_seq["SEQUENCE"]
  MANP_seq --> MP0["[0] IA5String: &quot;MANP&quot;"]
  MANP_seq --> MP1["[1] SET of board-identity properties\n(CHIP, BORD, ECID, BNCH, ...)"]
```

Sources: [img4tool/img4tool.cpp:514-547](), [img4tool/img4tool.cpp:123-170](), [img4tool/img4tool.cpp:172-230](), [img4tool/img4tool.cpp:896-937]()

### MANB — Manifest Bundle

MANB is a private-tagged element whose tag number encodes the 4-character code `MANB`. Its payload is a SEQUENCE with:

- `[0]` — `IA5String` `"MANB"` (name repeated inside)
- `[1]` — `SET` containing all manifest entries: one `MANP` entry plus one entry per signed firmware component

### MANP — Manifest Properties

MANP is a private-tagged element inside MANB's SET. It holds the board identity constraints used during signing and verification:

| Property tag | Meaning |
|---|---|
| `CHIP` | Chip ID |
| `BORD` | Board ID |
| `ECID` | Unique chip ID |
| `BNCH` | Boot nonce hash (SHA-1 or SHA-384 of the generator) |
| `SDOM` | Security domain |
| `love` | Special-cased: printed as string rather than hex |

Each property inside MANP's SET is itself a private-tagged SEQUENCE: `[0]` is the property name as an `IA5String`, `[1]` is the value. This layout is parsed by `getValFromIM4M` ([img4tool/img4tool.cpp:896-937]()) and `getValFromElement` ([img4tool/img4tool.cpp:939-952]()).

### DGST — Digest Entries

Per-component digest entries sit alongside MANP in MANB's SET. Each component entry is private-tagged with the component name (e.g. `ibss`, `rkrn`). Inside its SEQUENCE's SET, a `DGST` private-tagged entry holds the SHA-1 or SHA-384 hash of the corresponding IM4P. `dgstNameForHash` ([img4tool/img4tool.cpp:1043-1081]()) walks this structure to match a hash to its component name.

### Signature and Certificate

Index 3 of the IM4M SEQUENCE holds the RSA signature bytes. Index 4 holds the certificate chain used to validate it. `isIM4MSignatureValid` uses OpenSSL's `X509` and `EVP` APIs to verify the signature against Apple's CA.

---

## IM4R — Image Restore Info

**Diagram: IM4R structure**

```mermaid
flowchart TD
  IM4R["IM4R SEQUENCE (Universal, Constructed)"]
  IM4R --> r0["[0] IA5String: &quot;IM4R&quot;"]
  IM4R --> r1["[1] SET of private-tagged entries"]
  r1 --> BNCN["BNCN private tag\n(tag number = &quot;BNCN&quot;)"]
  BNCN --> BNCN_seq["SEQUENCE"]
  BNCN_seq --> bn0["[0] IA5String: &quot;BNCN&quot;"]
  BNCN_seq --> bn1["[1] OCTET STRING: 8-byte generator value (big-endian)"]
```

Sources: [img4tool/img4tool.cpp:628-668](), [img4tool/img4tool.cpp:1134-1156]()

IM4R carries the boot nonce generator used during the APTicket signing flow. The single well-known entry is `BNCN` (Boot Nonce), stored as an 8-byte `OCTET STRING`.

- `getIM4RFromGenerator(uint64_t generator)` ([img4tool/img4tool.cpp:628-646]()) constructs a complete IM4R from a raw 64-bit generator value.
- `getBNCNFromIM4R(im4r)` ([img4tool/img4tool.cpp:648-668]()) extracts the BNCN OCTET STRING from an existing IM4R.

During validation, `isGeneratorValidForIM4M` ([img4tool/img4tool.cpp:1093-1114]()) hashes the generator with SHA-1 or SHA-384 and compares it to the `BNCH` value inside MANP.

---

## Private Tag Encoding

Private tags are the primary mechanism for Apple's 4-char codes inside IM4M, IM4R, and nested structures. The encoding scheme:

| Byte offset | Field | Description |
|---|---|---|
| 0 | `0xFF` | Marks this as a private/high-tag-number element |
| 1–N | `ASN1PrivateTag[]` | Tag number in 7-bit groups; `more` bit set on all but last byte |
| N+1 | `ASN1Len` | Length field (short or long form) |
| N+1+L | payload | The element's payload bytes |

This is implemented in `parsePrivTag` ([img4tool/img4tool.cpp:320-361]()) for parsing and `genPrivTagForNumberWithPayload` ([img4tool/img4tool.cpp:955-985]()) for construction. The supporting bit-field types `ASN1PrivateTag` and `ASN1Len` are declared in `ASN1DERElement.hpp`.

---

## Complete Format Hierarchy

**Diagram: Full IMG4 nesting with code symbols**

```mermaid
flowchart TD
  subgraph IMG4Container["IMG4 SEQUENCE"]
    IMG4_str["IA5String: \"IMG4\""]
    subgraph IM4P_block["IM4P SEQUENCE"]
      IM4P_str["IA5String: \"IM4P\""]
      IM4P_type["IA5String: type (4 chars)"]
      IM4P_desc["IA5String: description"]
      IM4P_payload["OCTET STRING: payload\n(magic: complzss | bvx2 | raw)"]
      IM4P_kbag["OCTET STRING: KBAG\n(optional)"]
      IM4P_bvx2["SEQUENCE: bvx2 metadata\n(optional)"]
    end
    subgraph ctx0["[0] ContextSpecific"]
      subgraph IM4M_block["IM4M SEQUENCE"]
        IM4M_str["IA5String: \"IM4M\""]
        IM4M_ver["INTEGER: version"]
        subgraph MANB_block["SET → MANB private tag → SEQUENCE"]
          MANP_block["MANP private tag → SEQUENCE\n(board identity: CHIP, BORD, ECID, BNCH, ...)"]
          DGST_block["Per-component private tags\n(DGST: SHA1 or SHA384 hash)"]
        end
        IM4M_sig["RSA signature"]
        IM4M_cert["Certificate chain"]
      end
    end
    subgraph ctx1["[1] ContextSpecific"]
      subgraph IM4R_block["IM4R SEQUENCE"]
        IM4R_str["IA5String: \"IM4R\""]
        subgraph IM4R_set["SET"]
          BNCN_block["BNCN private tag → SEQUENCE\nOCTET STRING: 8-byte generator"]
        end
      end
    end
  end
```

Sources: [img4tool/img4tool.cpp:370-418](), [img4tool/img4tool.cpp:420-511](), [img4tool/img4tool.cpp:514-547](), [img4tool/img4tool.cpp:628-668]()

---

## Format Identification Functions

`img4tool` provides Boolean predicates for identifying any `ASN1DERElement` by format:

| Function | Checks |
|---|---|
| `isIMG4(elem)` | Is a SEQUENCE whose first child is `IA5String "IMG4"` |
| `isIM4P(elem)` | Is a SEQUENCE whose first child is `IA5String "IM4P"` |
| `isIM4M(elem)` | Is a SEQUENCE whose first child is `IA5String "IM4M"` |
| `isIM4R(elem)` | Is a SEQUENCE whose first child is `IA5String "IM4R"` |
| `isIM4C(elem)` | Is a SEQUENCE whose first child is `IA5String "IM4C"` |

All are declared in [include/img4tool/img4tool.hpp.in:70-74]() and are `noexcept`; they return `false` on any parse error rather than throwing.

---

