# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [img4tool/img4tool.cpp](img4tool/img4tool.cpp)
- [img4tool/main.cpp](img4tool/main.cpp)
- [include/img4tool/img4tool.hpp.in](include/img4tool/img4tool.hpp.in)

</details>



This page introduces `img4tool`: what it does, how it is structured, what it depends on, and how it is licensed. It is the starting point for understanding the project before diving into specifics. For the binary format handled by the tool, see [IMG4 File Format](#2). For the full public API of the library, see [Library Reference](#3). For build instructions, see [Building and Configuration](#5).

---

## What It Is

`img4tool` is an open-source tool and library for reading, writing, and manipulating Apple's **IMG4** firmware image format. IMG4 files are used throughout Apple's firmware ecosystem (iOS, iPadOS, macOS, watchOS, tvOS) to package and authenticate firmware components such as bootloaders, kernels, and restore images.

The project is authored by **tihmstar** and published at `https://github.com/tihmstar/img4tool` under the **GNU Lesser General Public License v3** ([LICENSE]()).

---

## Deliverables

The repository produces two distinct build outputs from a shared set of source files:

| Output | Type | Primary Source | Purpose |
|---|---|---|---|
| `libimg4tool` | Shared library | `img4tool/img4tool.cpp`, `img4tool/ASN1DERElement.cpp`, `img4tool/lzssdec.c` | Reusable C++ API for IMG4 manipulation |
| `img4tool` | CLI executable | `img4tool/main.cpp` | End-user command-line interface |

The executable links against `libimg4tool` and adds optional integrations (e.g. `libfwkeyfetch`) that are not exposed through the library's public headers.

**Diagram: Source-to-output build structure**

```mermaid
graph TD
    subgraph "Source Files"
        main_cpp["main.cpp"]
        img4tool_cpp["img4tool.cpp"]
        asn1_cpp["ASN1DERElement.cpp"]
        lzssdec_c["lzssdec.c"]
    end

    subgraph "Public Headers"
        img4tool_hpp["img4tool.hpp"]
        asn1_hpp["ASN1DERElement.hpp"]
    end

    subgraph "Build Outputs"
        libimg4tool["libimg4tool"]
        img4tool_bin["img4tool (binary)"]
    end

    img4tool_cpp --> libimg4tool
    asn1_cpp --> libimg4tool
    lzssdec_c --> libimg4tool

    main_cpp --> img4tool_bin
    libimg4tool --> img4tool_bin

    img4tool_hpp -.-> libimg4tool
    asn1_hpp -.-> libimg4tool
```

Sources: [img4tool/main.cpp:1-35](), [img4tool/img4tool.cpp:1-21](), [include/img4tool/img4tool.hpp.in:1-93]()

---

## Key Capabilities

The library and CLI together support the following operations:

| Category | Operations |
|---|---|
| **Inspection / Printing** | Print IMG4, IM4P, IM4M, IM4R structures with human-readable field labels |
| **Extraction** | Extract IM4P, IM4M from an IMG4 container; extract raw payload from IM4P |
| **Decryption** | AES-CBC decrypt a payload using an explicit IV + Key pair (requires crypto backend) |
| **Decompression** | Decompress LZSS (`complzss`) and LZFSE/bvx2 payloads automatically |
| **Construction** | Build IMG4, IM4P, IM4R containers from scratch or by assembling components |
| **Renaming** | Change the 4-char type tag inside an IM4P |
| **Verification** | Validate an IM4M signature and match it against a `BuildManifest.plist`; check generator/nonce |
| **SHSH conversion** | Read/write IM4M to/from `.shsh` plist files (requires `libplist`) |
| **Key fetching** | Automatically retrieve IV/Key from an online key database using the KBAG (requires `libfwkeyfetch`) |

Sources: [README.md:1-78](), [img4tool/main.cpp:36-70](), [include/img4tool/img4tool.hpp.in:25-90]()

---

## External Dependencies

**Diagram: Dependency graph mapped to `#define` guards**

```mermaid
graph LR
    libimg4tool["libimg4tool"]
    img4tool_bin["img4tool"]

    libgeneral["libgeneral >= 75\nmacros.h, Mem.hpp, ByteOrder.hpp"]
    openssl["openssl >= 0.9.8\nHAVE_OPENSSL"]
    commcrypto["CommonCrypto\nHAVE_COMMCRYPTO"]
    libplist["libplist-2.0 >= 2.3.0\nHAVE_PLIST"]
    libcompression["libcompression or liblzfse\nHAVE_LIBCOMPRESSION / HAVE_LIBLZFSE"]
    libfwkeyfetch["libfwkeyfetch >= 1\nHAVE_LIBFWKEYFETCH"]

    libimg4tool --> libgeneral
    libimg4tool -->|"crypto ops"| openssl
    libimg4tool -->|"macOS only"| commcrypto
    libimg4tool -->|"plist ops"| libplist
    libimg4tool -->|"bvx2 decompress"| libcompression

    img4tool_bin --> libimg4tool
    img4tool_bin -->|"auto key fetch"| libfwkeyfetch

    openssl -. "replaced by on macOS" .-> commcrypto
```

Sources: [img4tool/img4tool.cpp:23-55](), [img4tool/main.cpp:25-31]()

The dependency table below shows what functionality degrades when each optional library is absent:

| Library | Guard | Degraded behaviour when absent |
|---|---|---|
| `libgeneral` | _(required)_ | Build fails |
| `openssl` / `CommonCrypto` | `HAVE_OPENSSL` / `HAVE_COMMCRYPTO` | No AES decryption, no SHA hashing, no signature verification |
| `libplist-2.0` | `HAVE_PLIST` | No SHSH read/write, no BuildManifest verification |
| `libcompression` or `liblzfse` | `HAVE_LIBCOMPRESSION` / `HAVE_LIBLZFSE` | No bvx2/LZFSE decompression (LZSS still works via bundled `lzssdec.c`) |
| `libfwkeyfetch` | `HAVE_LIBFWKEYFETCH` | No automatic KBAG → IV/Key lookup (`-f` flag unavailable) |

Sources: [img4tool/main.cpp:155-196](), [img4tool/img4tool.cpp:29-55]()

---

## Public API Surface (libimg4tool)

The library's public API is declared in `include/img4tool/img4tool.hpp.in`, which is processed by Autotools at build time to produce `img4tool.hpp`. All symbols live in the `tihmstar::img4tool` namespace.

**Diagram: Public API function groups mapped to source files**

```mermaid
graph TD
    subgraph "img4tool.hpp (tihmstar::img4tool namespace)"
        direction TB

        print_group["Printing\nprintIMG4\nprintIM4P\nprintIM4M\nprintSEPIDesc"]
        inspect_group["Format Detection\nisIMG4\nisIM4P\nisIM4M\nisIM4R\nisIM4C"]
        extract_group["Extraction\ngetIM4PFromIMG4\ngetIM4MFromIMG4\ngetIM4RFromIMG4\ngetPayloadFromIM4P\ngetKBAG\ngetBNCNFromIM4R"]
        build_group["Construction\ngetEmptyIMG4Container\ngetEmptyIM4PContainer\nappendIM4PToIMG4\nappendIM4MToIMG4\nappendIM4RToIMG4\nappendPayloadToIM4P\ngetIM4RFromGenerator"]
        crypto_group["Crypto (HAVE_CRYPTO)\ndecryptPayload\ngetIM4PSHA1\ngetIM4PSHA384\ndgstNameForHash\nim4mContainsHash\nisGeneratorValidForIM4M"]
        plist_group["Plist (HAVE_PLIST)\ndoesIM4MBoardMatchBuildIdentity\nim4mMatchesBuildIdentity\ngetBuildIdentityForIm4m\nisValidIM4M\ngetSHSH2FromIM4M"]
        misc_group["Misc\nrenameIM4P\ngetDescFromIM4P\ngetNameForSequence\ngenPrivTagForNumberWithPayload\nversion"]
    end

    img4tool_cpp["img4tool.cpp"] --> print_group
    img4tool_cpp --> inspect_group
    img4tool_cpp --> extract_group
    img4tool_cpp --> build_group
    img4tool_cpp --> crypto_group
    img4tool_cpp --> plist_group
    img4tool_cpp --> misc_group
```

Sources: [include/img4tool/img4tool.hpp.in:25-90](), [img4tool/img4tool.cpp:364-368]()

---

## Supported File Formats

`img4tool` operates on the following binary structures, all encoded in ASN.1 DER:

| Container | Magic string | Description |
|---|---|---|
| `IMG4` | `"IMG4"` | Top-level container; wraps IM4P + IM4M + optional IM4R |
| `IM4P` | `"IM4P"` | Payload container; holds a typed firmware blob, optional KBAG |
| `IM4M` | `"IM4M"` | Manifest; holds board identity properties, component hashes, and an RSA signature |
| `IM4R` | `"IM4R"` | Restore info; holds a boot nonce (`BNCN`) |

See [IMG4 File Format](#2) for a complete description of the format's internal structure.

---

## Licensing

`img4tool` is licensed under the **GNU Lesser General Public License, version 3** (LGPLv3). The full license text is at [LICENSE](). The LGPL permits linking `libimg4tool` into other applications (including proprietary ones) as a shared library, provided the library itself remains under LGPL terms.

---

# Page: IMG4 File Format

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

# Page: Library Reference

# Library Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img4tool/Makefile.am](img4tool/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [include/img4tool/img4tool.hpp.in](include/img4tool/img4tool.hpp.in)
- [libimg4tool.pc.in](libimg4tool.pc.in)

</details>



This page documents the public API surface of `libimg4tool`, the shared library at the heart of the `img4tool` project. It covers the installed header files, the `pkg-config` integration for consumers, and a functional overview of every namespace and function group exposed by the library.

This page does not document the command-line binary that wraps the library — for that, see the [Command-Line Interface](#4). Build-system details (how `libimg4tool` is compiled and linked) are covered in [Building and Configuration](#5).

---

## What the Library Provides

`libimg4tool` encapsulates all logic for reading, writing, inspecting, decrypting, and verifying Apple IMG4 firmware containers. The `img4tool` executable is simply a thin CLI wrapper that calls into this library.

Three translation units are compiled into the library:

| Source File | Role |
|---|---|
| `img4tool/img4tool.cpp` | Core IMG4/IM4P/IM4M/IM4R operations |
| `img4tool/ASN1DERElement.cpp` | ASN.1 DER parser and builder |
| `img4tool/lzssdec.c` | LZSS decompression and compression |

Sources: [img4tool/Makefile.am:11-13]()

---

## Installed Headers

After installation, two headers are placed under `${includedir}/img4tool/`:

| Header | Purpose |
|---|---|
| `img4tool/img4tool.hpp` | Core API — all IMG4 operations |
| `img4tool/ASN1DERElement.hpp` | ASN.1 DER element class and supporting types |

Sources: [include/Makefile.am:1-3]()

The top-level header `img4tool.hpp` includes `ASN1DERElement.hpp` directly, so most consumers only need to include the single top-level header.

---

## pkg-config Integration

`libimg4tool` ships a `libimg4tool.pc` file generated from [`libimg4tool.pc.in`](). A consumer project can discover the library with:

```sh
pkg-config --cflags --libs libimg4tool
```

The `.pc` file propagates transitive dependencies (`openssl`, `libplist`, `libgeneral`) through its `Requires:` field, so consumers do not need to list them explicitly.

| `.pc` Field | Value (template) |
|---|---|
| `Name` | `libimg4tool` |
| `Description` | A library for manipulating IMG4, IM4M and IM4P files |
| `Version` | `@VERSION_COMMIT_COUNT@` |
| `Libs` | `-L${libdir} -limg4tool` |
| `Cflags` | `-I${includedir}` |
| `Requires` | `openssl libplist libgeneral` (those enabled at build time) |

Sources: [libimg4tool.pc.in:1-12]()

---

## Namespace and Header Structure

All public symbols live inside `tihmstar::img4tool`. The header is generated from a template that conditionally exposes API groups based on compile-time feature flags.

**Title: Conditional API Surface in `img4tool.hpp`**

```mermaid
graph TD
    H["img4tool/img4tool.hpp"]

    H --> Always["Always present\n(unconditional declarations)"]
    H --> CryptoBlock["#if HAVE_CRYPTO\n(openssl or CommonCrypto)"]
    H --> PlistBlock["#if HAVE_PLIST\n(libplist-2.0 >= 2.3.0)"]

    Always --> CoreIO["version()\nprintIMG4() / printIM4P() / printIM4M()\nprintSEPIDesc()"]
    Always --> Extraction["getIM4PFromIMG4()\ngetIM4MFromIMG4()\ngetIM4RFromIMG4()"]
    Always --> Construction["getEmptyIMG4Container()\nappendIM4PToIMG4()\nappendIM4MToIMG4()\nappendIM4RToIMG4()"]
    Always --> Payload["getPayloadFromIM4P()\ngetKBAG()\nim4pContainsKBAG()\nappendPayloadToIM4P()"]
    Always --> Validation["isIMG4() / isIM4P() / isIM4M()\nisIM4R() / isIM4C()\nisIM4MSignatureValid()"]
    Always --> Misc["renameIM4P()\ngetDescFromIM4P()\ngetNameForSequence()\ngenPrivTagForNumberWithPayload()"]

    CryptoBlock --> CryptoFns["decryptPayload()\ngetIM4PSHA1() / getIM4PSHA384()\ndgstNameForHash()\nim4mContainsHash()\nisGeneratorValidForIM4M()"]

    PlistBlock --> PlistFns["doesIM4MBoardMatchBuildIdentity()\nim4mMatchesBuildIdentity()\ngetBuildIdentityForIm4m()\nprintGeneralBuildIdentityInformation()\nisValidIM4M()\ngetSHSH2FromIM4M()"]
```

Sources: [include/img4tool/img4tool.hpp.in:19-93]()

---

## Function Groups

### Always-Available Functions

These are declared unconditionally regardless of optional dependency availability.

**Title: Core function signatures by category**

```mermaid
graph LR
    subgraph "Identification (noexcept)"
        isIMG4["isIMG4(img4)"]
        isIM4P["isIM4P(im4p)"]
        isIM4M["isIM4M(im4m)"]
        isIM4R["isIM4R(im4r)"]
        isIM4C["isIM4C(im4c)"]
    end

    subgraph "Extraction from IMG4"
        getIM4P["getIM4PFromIMG4(img4)"]
        getIM4M["getIM4MFromIMG4(img4)"]
        getIM4R["getIM4RFromIMG4(img4)"]
    end

    subgraph "Container Construction"
        emptyIMG4["getEmptyIMG4Container()"]
        appendIM4P["appendIM4PToIMG4(img4, im4p)"]
        appendIM4M["appendIM4MToIMG4(img4, im4m)"]
        appendIM4R["appendIM4RToIMG4(img4, im4r)"]
        emptyIM4P["getEmptyIM4PContainer(type, desc)"]
        appendPayload["appendPayloadToIM4P(im4p, buf, size, compression)"]
    end

    subgraph "Payload and KBAG"
        getPayload["getPayloadFromIM4P(im4p, iv, key, ...)"]
        getKBAG["getKBAG(im4p, kbagNum)"]
        containsKBAG["im4pContainsKBAG(im4p)"]
    end

    subgraph "Signature"
        sigValid["isIM4MSignatureValid(im4m)"]
    end
```

Sources: [include/img4tool/img4tool.hpp.in:26-80]()

#### Notable function details

| Function | Signature | Notes |
|---|---|---|
| `version` | `const char *version()` | Returns build version string |
| `getPayloadFromIM4P` | `ASN1DERElement getPayloadFromIM4P(im4p, iv, key, outUsedCompression, outHypervisor)` | Optionally decrypts and decompresses; all extra params are nullable |
| `getKBAG` | `tihmstar::Mem getKBAG(im4p, kbagNum)` | Returns raw encrypted KBAG bytes; `kbagNum` selects production (0) or development (1) bag |
| `appendPayloadToIM4P` | `ASN1DERElement appendPayloadToIM4P(im4p, buf, size, compression, buf2Raw, buf2RawSize)` | `compression` may be `NULL`, `"lzss"`, or `"bvx2"` |
| `renameIM4P` | `ASN1DERElement renameIM4P(im4p, type)` | Replaces the 4-char type tag |
| `getIM4RWithElements` | `ASN1DERElement getIM4RWithElements(map<string, Mem>)` | Builds an IM4R from a key-value element map |
| `genPrivTagForNumberWithPayload` | `ASN1DERElement genPrivTagForNumberWithPayload(privnum, payload)` | Wraps an element in an ASN.1 private tag |

Sources: [include/img4tool/img4tool.hpp.in:26-76]()

---

### Crypto-Dependent Functions (`HAVE_CRYPTO`)

Available when `openssl >= 0.9.8` or `CommonCrypto` (macOS) is present at build time.

| Function | Signature | Notes |
|---|---|---|
| `decryptPayload` | `ASN1DERElement decryptPayload(payload, decryptIv, decryptKey)` | AES-CBC decryption using hex-encoded IV and key strings |
| `getIM4PSHA1` | `std::string getIM4PSHA1(im4p)` | SHA-1 hash of the raw payload bytes, hex-encoded |
| `getIM4PSHA384` | `std::string getIM4PSHA384(im4p)` | SHA-384 hash of the raw payload bytes, hex-encoded |
| `dgstNameForHash` | `std::string dgstNameForHash(im4m, hash)` | Looks up which DGST entry in the manifest matches the given hash |
| `im4mContainsHash` | `bool im4mContainsHash(im4m, hash) noexcept` | Returns `true` if a DGST entry matching the hash exists |
| `isGeneratorValidForIM4M` | `bool isGeneratorValidForIM4M(im4m, generator) noexcept` | Validates BNCN nonce against IM4M generator field |

Sources: [include/img4tool/img4tool.hpp.in:56-63]()

---

### plist-Dependent Functions (`HAVE_PLIST`)

Available when `libplist-2.0 >= 2.3.0` is present at build time. These functions work with `plist_t` objects from the `libplist` API.

| Function | Signature | Notes |
|---|---|---|
| `doesIM4MBoardMatchBuildIdentity` | `bool doesIM4MBoardMatchBuildIdentity(im4m, buildIdentity) noexcept` | Checks chip/board fields (CHIP, BORD, ECID) only |
| `im4mMatchesBuildIdentity` | `bool im4mMatchesBuildIdentity(im4m, buildIdentity, ignoreWhitelist) noexcept` | Full manifest-to-BuildIdentity match with optional field whitelist |
| `getBuildIdentityForIm4m` | `const plist_t getBuildIdentityForIm4m(im4m, buildmanifest, ignoreWhitelist)` | Iterates `BuildManifest` to find a matching `BuildIdentity` |
| `printGeneralBuildIdentityInformation` | `void printGeneralBuildIdentityInformation(buildidentity)` | Prints chip/board/restore info from a `BuildIdentity` plist |
| `isValidIM4M` | `bool isValidIM4M(im4m, buildmanifest, forDGSTName)` | Combines signature and manifest identity checks |
| `getSHSH2FromIM4M` | `plist_t getSHSH2FromIM4M(im4m)` | Reconstructs an SHSH2 plist from an IM4M |

Sources: [include/img4tool/img4tool.hpp.in:82-89]()

---

## Subsystem Pages

The subsystem-level detail for each major component of the library is documented in the following child pages:

| Page | Topic |
|---|---|
| [Core IMG4 Operations](#3.1) | All functions in `img4tool.cpp` / `img4tool.hpp` |
| [ASN.1 DER Parsing](#3.2) | The `ASN1DERElement` class and its type system |
| [LZSS Compression](#3.3) | The `lzssdec` module: compress, decompress, checksum |

---

## Dependency Impact on the API

The library's available API surface changes depending on which optional libraries were present at configure time. The diagram below maps optional dependencies to the function groups they enable.

**Title: Optional dependency → enabled API group mapping**

```mermaid
graph LR
    openssl["openssl / CommonCrypto"]
    libplist["libplist-2.0"]
    libcompression["libcompression / liblzfse"]
    libgeneral["libgeneral (required)"]

    openssl --> decryptPayload["decryptPayload()"]
    openssl --> hashFns["getIM4PSHA1()\ngetIM4PSHA384()\ndgstNameForHash()\nim4mContainsHash()"]
    openssl --> generatorFn["isGeneratorValidForIM4M()"]
    openssl --> sigFn["isIM4MSignatureValid()"]

    libplist --> plistFns["doesIM4MBoardMatchBuildIdentity()\nim4mMatchesBuildIdentity()\ngetBuildIdentityForIm4m()\nisValidIM4M()\ngetSHSH2FromIM4M()"]

    libcompression --> bvx2["bvx2 / LZFSE decompression\ninside getPayloadFromIM4P()"]

    libgeneral --> always["All unconditional API\n(memory, error macros,\ntihmstar::Mem type)"]
```

Sources: [include/img4tool/img4tool.hpp.in:56-89](), [libimg4tool.pc.in:9](), [img4tool/Makefile.am:1-3]()

---

# Page: Core IMG4 Operations

# Core IMG4 Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img4tool/img4tool.cpp](img4tool/img4tool.cpp)
- [include/img4tool/img4tool.hpp.in](include/img4tool/img4tool.hpp.in)

</details>



This page documents all public functions implemented in [img4tool/img4tool.cpp]() and declared in [include/img4tool/img4tool.hpp.in](). These functions form the core API of `libimg4tool`, covering structure identification, component extraction and construction, payload decryption and decompression, KBAG retrieval, signature verification, and BuildManifest matching.

For the binary format that these functions operate on, see the IMG4 File Format reference ([2]()). For the ASN.1 parser these functions consume, see ASN.1 DER Parsing ([3.2]()). For the LZSS decompressor called internally, see LZSS Compression ([3.3]()). For the command-line interface that drives these functions, see the CLI reference ([4]()).

All functions reside in the `tihmstar::img4tool` namespace.

---

## Compile-Time Feature Gates

Several functions are conditionally compiled based on the presence of optional libraries. The installed header (`img4tool.hpp`) encodes these gates using substituted preprocessor symbols.

| Gate | Required library | Functions enabled |
|---|---|---|
| `HAVE_CRYPTO` | OpenSSL or CommonCrypto | `decryptPayload`, `getIM4PSHA1`, `getIM4PSHA384`, `dgstNameForHash`, `im4mContainsHash`, `isGeneratorValidForIM4M` |
| `HAVE_PLIST` | libplist-2.0 | `doesIM4MBoardMatchBuildIdentity`, `im4mMatchesBuildIdentity`, `getBuildIdentityForIm4m`, `printGeneralBuildIdentityInformation`, `isValidIM4M`, `getSHSH2FromIM4M` |
| `HAVE_LIBCOMPRESSION` or `HAVE_LIBLZFSE` | libcompression / liblzfse | bvx2 decompression and compression paths inside `uncompressIfNeeded` and `appendPayloadToIM4P` |

`isIM4MSignatureValid` is always declared but internally requires `HAVE_OPENSSL` at link time; it calls `EVP_DigestVerifyFinal` which has no CommonCrypto replacement [img4tool/img4tool.cpp:1381-1433]().

Sources: [include/img4tool/img4tool.hpp.in:56-89](), [img4tool/img4tool.cpp:39-55]()

---

## Function Reference

### Type Identification

These functions validate a buffer's structure and return a `bool`. All are `noexcept`.

| Function | File location | Checks |
|---|---|---|
| `isIMG4(img4)` | [img4tool/img4tool.cpp:1236-1248]() | SEQUENCE, first element string == `"IMG4"` |
| `isIM4P(im4p)` | [img4tool/img4tool.cpp:1250-1270]() | SEQUENCE, `"IM4P"`, type 4 bytes, desc non-empty, payload is OCTET |
| `isIM4M(im4m)` | [img4tool/img4tool.cpp:1272-1301]() | SEQUENCE, `"IM4M"`, version == 0, SET present, OCTET signature, SEQUENCE cert |
| `isIM4R(im4r)` | [img4tool/img4tool.cpp:1303-1320]() | SEQUENCE, `"IM4R"`, SET present |
| `isIM4C(im4c)` | [img4tool/img4tool.cpp:1322-1345]() | SEQUENCE, `"IM4C"`, SET present, OCTET signature |

**Usage pattern:** These functions are called defensively at the top of nearly every other API function via `assure(isXxx(...))` or `retassure(isXxx(...), "message")`.

Sources: [img4tool/img4tool.cpp:1236-1345]()

---

### Printing and Inspection

These write human-readable output to `stdout`. They accept raw `void*` buffers paired with a size, not `ASN1DERElement` objects directly.

**Diagram: Printing call graph**

```mermaid
flowchart TD
    printIMG4["printIMG4(buf,size,printAll,im4pOnly)"]
    printIM4P["printIM4P(buf,size)"]
    printIM4M["printIM4M(buf,size,printAll)"]
    printKBAG["printKBAG(buf,size,indent)\n[private]"]
    printMANB["printMANB(buf,size,printAll,indent)\n[private]"]
    printMANP["printMANP(buf,size,indent)\n[private]"]
    printRecSequence["printRecSequence(buf,size,indent,dontIndentNext)\n[private]"]
    printPAYP["printPAYP(buf,size,indent)\n[private]"]
    printIM4R_priv["printIM4R(buf,size,indent)\n[private]"]
    printWithName["printWithName(name,buf,size,indent)\n[private]"]
    printSEPIDesc["printSEPIDesc(buf,size)\n[public]"]

    printIMG4 --> printIM4P
    printIMG4 --> printIM4M
    printIMG4 --> printIM4R_priv
    printIM4P --> printKBAG
    printIM4P --> printPAYP
    printIM4P --> printSEPIDesc
    printIM4M --> printMANB
    printMANB --> printMANP
    printMANB --> printRecSequence
    printMANP --> printRecSequence
    printPAYP --> printWithName
    printIM4R_priv --> printWithName
    printWithName --> printRecSequence
```

Sources: [img4tool/img4tool.cpp:370-571]()

| Function | Notes |
|---|---|
| `printIMG4` | Delegates to `printIM4P`, `printIM4M`, `printIM4R`. `im4pOnly=true` suppresses IM4M/IM4R output. |
| `printIM4P` | Prints type, description, payload size, KBAG (if present), compression info (bvx2 metadata sequence). |
| `printIM4M` | Prints version, calls `printMANB` for the manifest SET. `printAll=true` shows per-component entries beyond MANP. |
| `printSEPIDesc` | Decodes a hex-encoded ASN.1 SEPI descriptor string into binary and renders it via `printRecSequence`. [img4tool/img4tool.cpp:549-571]() |

`printRecSequence` is a recursive renderer that handles private-tagged elements (calls `parsePrivTag`), nested constructed sequences, and OCTET strings that contain embedded sequences [img4tool/img4tool.cpp:272-317]().

Sources: [img4tool/img4tool.cpp:232-571]()

---

### Component Extraction

These functions extract sub-components from a parent element, returning a new `ASN1DERElement` that aliases or copies the relevant bytes.

| Function | Input | Returns | Location |
|---|---|---|---|
| `getIM4PFromIMG4` | `ASN1DERElement img4` | IM4P element at index `[1]` | [img4tool/img4tool.cpp:583-590]() |
| `getIM4MFromIMG4` | `ASN1DERElement img4` | IM4M unwrapped from context-specific `[0]` container at index `[2]` | [img4tool/img4tool.cpp:592-610]() |
| `getIM4RFromIMG4` | `ASN1DERElement img4` | IM4R unwrapped from context-specific `[1]` container at index `[3]` | [img4tool/img4tool.cpp:612-626]() |
| `getBNCNFromIM4R` | `ASN1DERElement im4r` | OCTET element containing the raw nonce bytes | [img4tool/img4tool.cpp:648-668]() |
| `getPayloadFromIM4P` | `ASN1DERElement im4p`, optional IV/key strings | OCTET element with decrypted, decompressed payload | [img4tool/img4tool.cpp:869-894]() |
| `getValFromIM4M` | `ASN1DERElement im4m`, `uint32_t val` (4-char tag) | Second element of the matching private-tagged entry | [img4tool/img4tool.cpp:896-937]() |
| `getValFromElement` | `ASN1DERElement e`, `uint32_t val` | Second element of the matching private-tagged child | [img4tool/img4tool.cpp:939-952]() |
| `getDescFromIM4P` | `ASN1DERElement im4p` | IA5String description (`im4p[2]`) | [img4tool/img4tool.cpp:1372-1379]() |

`getIM4MFromIMG4` and `getIM4RFromIMG4` unwrap an extra context-specific wrapper tag: the IM4M sits inside a `[0]` EXPLICIT wrapper, the IM4R inside a `[1]` EXPLICIT wrapper [img4tool/img4tool.cpp:592-626]().

`getValFromIM4M` accepts a 4-char string cast to `uint32_t` (e.g. `'ECID'`, `'CHIP'`, `'BORD'`). It searches MANP first, then the broader MANB set [img4tool/img4tool.cpp:916-936]().

Sources: [img4tool/img4tool.cpp:583-952]()

---

### Payload Pipeline

**Diagram: getPayloadFromIM4P data flow**

```mermaid
flowchart TD
    A["getPayloadFromIM4P(im4p,decryptIv,decryptKey,\noutUsedCompression,outHypervisor)"]
    B["im4p[3]\n(raw OCTET payload)"]
    C{"IV and key\nprovided?"}
    D["decryptPayload(payload,decryptIv,decryptKey)\n[HAVE_CRYPTO only]"]
    E["uncompressIfNeeded(compressedOctet,origIM4P,\noutUsedCompression,outHypervisor,outHypervisorSize)"]
    F{"Magic bytes\nat payload start?"}
    G["tryLZSS(payload,payloadSize,\noutLen,outHypervisor,...)\n[lzssdec.h]"]
    H["lzfse_decode_buffer(...)\n[HAVE_LIBCOMPRESSION\nor HAVE_LIBLZFSE]"]
    I["Return as-is\n(already raw)"]
    J["Final OCTET\nASN1DERElement"]

    A --> B
    B --> C
    C -- "yes" --> D
    C -- "no" --> E
    D --> E
    E --> F
    F -- "complzss" --> G
    F -- "bvx2" --> H
    F -- "none" --> I
    G --> J
    H --> J
    I --> J
```

Sources: [img4tool/img4tool.cpp:803-894]()

#### `decryptPayload`
[img4tool/img4tool.cpp:989-1027]()

Requires `HAVE_CRYPTO`. Accepts hex-encoded IV (32 hex chars → 16 bytes) and key (64 hex chars → 32 bytes). Performs AES-256-CBC decryption in-place on a copy of the payload OCTET element. Uses `AES_cbc_encrypt` (OpenSSL) or `CCCrypt` (CommonCrypto).

#### `uncompressIfNeeded`
[img4tool/img4tool.cpp:803-867]()

An internal function (`private` linkage in the anonymous namespace). Detects compression by inspecting the first bytes of the payload:

| Magic | Compression | Decompressor called |
|---|---|---|
| `complzss` | LZSS | `tryLZSS` from `lzssdec.h` |
| `bvx2` | LZFSE | `lzfse_decode_buffer` (libcompression or liblzfse) |
| _(none)_ | None | Input returned unchanged |

For bvx2, the uncompressed size is read from an ASN.1 INTEGER at `origIM4P[4]` or `origIM4P[5]` [img4tool/img4tool.cpp:830-863]().

LZSS payloads may contain a trailing hypervisor image detected by `tryLZSS`; if `outHypervisor` is non-null and a hypervisor is found, it is returned as a separate OCTET element [img4tool/img4tool.cpp:884-891]().

Sources: [img4tool/img4tool.cpp:803-894]()

---

### Container Construction

These functions build new `ASN1DERElement` objects representing complete IMG4 sub-structures.

**Diagram: IMG4 container assembly functions**

```mermaid
flowchart LR
    E1["getEmptyIMG4Container()\nIMG4 SEQUENCE + IA5String IM4R"]
    E2["getEmptyIM4PContainer(type,desc)\nIM4P SEQUENCE + type + desc"]
    E3["getIM4RFromGenerator(generator)\nIM4R with BNCN OCTET"]
    E4["getIM4RWithElements(elements)\nIM4R with arbitrary entries"]

    AP["appendIM4PToIMG4(img4,im4p)"]
    AM["appendIM4MToIMG4(img4,im4m)\nwraps in [0] EXPLICIT"]
    AR["appendIM4RToIMG4(img4,im4r)\nwraps in [1] EXPLICIT"]
    APP["appendPayloadToIM4P(im4p,buf,size,\ncompression,buf2Raw,buf2RawSize)"]

    GEN["genPrivTagForNumberWithPayload(privnum,payload)\nlow-level private tag encoder"]

    E1 --> AP
    E2 --> APP
    APP --> AP
    E3 --> AR
    E4 --> AR
    AP --> AM
    AM --> AR

    GEN --> E3
    GEN --> E4
```

Sources: [img4tool/img4tool.cpp:628-727](), [img4tool/img4tool.cpp:1119-1234]()

#### `getEmptyIMG4Container`
[img4tool/img4tool.cpp:670-676]()

Returns an IMG4 SEQUENCE containing only the `"IMG4"` IA5String. Sub-components are appended with the `append*` functions.

#### `getEmptyIM4PContainer`
[img4tool/img4tool.cpp:1119-1132]()

Returns an IM4P SEQUENCE with `"IM4P"`, a 4-byte type tag, and a description string. Enforces `type` length == 4 at construction time.

#### `appendPayloadToIM4P`
[img4tool/img4tool.cpp:1158-1234]()

Appends a raw data buffer as an OCTET to an IM4P. When `compression` is set:

- `"complzss"` — compresses with `lzss_compress`, optionally appends a raw hypervisor buffer afterward.
- `"bvx2"` — compresses with `lzfse_encode_buffer`, then appends a two-integer metadata SEQUENCE `{version=1, uncompressedSize}` as a sibling element.

#### `getIM4RFromGenerator`
[img4tool/img4tool.cpp:628-646]()

Constructs a well-formed IM4R containing a `BNCN` private-tagged entry whose payload is the 8-byte little-endian generator value.

#### `genPrivTagForNumberWithPayload`
[img4tool/img4tool.cpp:955-985]()

Low-level encoder. Encodes `privnum` as a multi-byte ASN.1 private tag (`0xFF` lead byte followed by base-128 continuation bytes) and prepends the DER length of `payload`. Returns a self-contained `ASN1DERElement`.

#### `renameIM4P`
[img4tool/img4tool.cpp:1347-1370]()

Mutates a copy of an IM4P by overwriting the 4-byte type field in-place using pointer arithmetic over the payload, without re-encoding the entire structure.

Sources: [img4tool/img4tool.cpp:628-727](), [img4tool/img4tool.cpp:955-1234](), [img4tool/img4tool.cpp:1347-1370]()

---

### KBAG Operations

| Function | Description | Location |
|---|---|---|
| `im4pContainsKBAG(im4p)` | Returns `true` if `im4p[4]` is a non-constructed OCTET (the KBAG container) | [img4tool/img4tool.cpp:729-746]() |
| `getKBAG(im4p, kbagNum)` | Returns a `tihmstar::Mem` containing IV (16 bytes) + Key (32 bytes) for the given KBAG index | [img4tool/img4tool.cpp:748-800]() |

KBAG structure inside IM4P is an OCTET wrapping a SEQUENCE of SEQUENCE entries. Each inner SEQUENCE contains: integer index, OCTET IV, OCTET Key. `kbagNum=1` is the production KBAG; `kbagNum=2` is the development KBAG [img4tool/img4tool.cpp:766-798]().

Sources: [img4tool/img4tool.cpp:729-800]()

---

### Crypto Operations (HAVE_CRYPTO)

| Function | Signature | Description |
|---|---|---|
| `getIM4PSHA1` | `(im4p) → string` | SHA1 over the entire IM4P DER bytes |
| `getIM4PSHA384` | `(im4p) → string` | SHA384 over the entire IM4P DER bytes |
| `dgstNameForHash` | `(im4m, hash) → string` | Searches MANB entries for a DGST matching `hash`; returns the component name (e.g. `"ibss"`) |
| `im4mContainsHash` | `(im4m, hash) → bool` noexcept | Wraps `dgstNameForHash` in a try/catch |
| `isGeneratorValidForIM4M` | `(im4m, generator) → bool` noexcept | Hashes the 8-byte generator with SHA1 or SHA384 (based on BNCH size) and compares to the BNCH field |

`isGeneratorValidForIM4M` reads `BNCH` via `getValFromIM4M(im4m, 'BNCH')`. If `payloadSize() == SHA_DIGEST_LENGTH` (20 bytes) it uses SHA1; otherwise SHA384. The generator string is parsed as `"0x%16llx"` [img4tool/img4tool.cpp:1093-1114]().

Sources: [img4tool/img4tool.cpp:1029-1114]()

---

### Signature Verification

#### `isIM4MSignatureValid`
[img4tool/img4tool.cpp:1381-1433]()

Requires `HAVE_OPENSSL` at link time (no CommonCrypto path for X.509 verification).

**Diagram: isIM4MSignatureValid verification flow**

```mermaid
flowchart TD
    A["isIM4MSignatureValid(im4m)"]
    B["data = im4m[2]\n(manifest SET)"]
    C["sig = im4m[3]\n(OCTET signature)"]
    D["certelem = im4m[4][1]\n(tssAuthority)"]
    E{"im4m[4][1]\nexists?"}
    F["useSHA384 = false\n(use SHA1)"]
    G["useSHA384 = true\n(fallback for A9+)"]
    H["d2i_X509(certelem)\nEVP_DigestVerifyInit\nSHA1 or SHA384"]
    I["EVP_DigestVerifyUpdate(data)"]
    J["EVP_DigestVerifyFinal(sig)"]
    K["return true / false"]

    A --> B
    A --> C
    A --> E
    E -- "yes" --> F
    E -- "no (exception)" --> G
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
```

The manifest SET (`im4m[2]`) is what is signed; the certificate chain at `im4m[4]` contains the TSS Authority certificate at index `[1]`. If index `[1]` does not exist the code falls back to SHA384 mode, which applies to devices using A9 or newer [img4tool/img4tool.cpp:1403-1410]().

Sources: [img4tool/img4tool.cpp:1381-1433]()

---

### BuildManifest Operations (HAVE_PLIST)

These functions require `libplist-2.0` and operate on `plist_t` objects representing a parsed `BuildManifest.plist`.

**Diagram: isValidIM4M complete validation chain**

```mermaid
flowchart TD
    isValidIM4M["isValidIM4M(im4m,buildmanifest,forDGSTName)"]
    sigValid["isIM4MSignatureValid(im4m)"]
    getBuildIdentity["getBuildIdentityForIm4m(im4m,buildmanifest,ignoreWhitelist)"]
    im4mMatches["im4mMatchesBuildIdentity(im4m,buildIdentity,ignoreWhitelist)"]
    boardMatch["doesIM4MBoardMatchBuildIdentity(im4m,buildIdentity)"]
    hashCheck["iterate Manifest dict\ncheck DGST entries in MANB\nagainst plist Digest values"]
    printInfo["printGeneralBuildIdentityInformation(buildIdentity)"]

    isValidIM4M --> sigValid
    isValidIM4M --> getBuildIdentity
    getBuildIdentity --> im4mMatches
    im4mMatches --> boardMatch
    im4mMatches --> hashCheck
    isValidIM4M --> printInfo
```

Sources: [img4tool/img4tool.cpp:1437-1734]()

| Function | Description |
|---|---|
| `doesIM4MBoardMatchBuildIdentity` | Compares `BORD`, `CHIP`, and `SDOM` values from `MANP` against `ApBoardID`, `ApChipID`, `ApSecurityDomain` from the plist dict |
| `im4mMatchesBuildIdentity` | Calls `doesIM4MBoardMatchBuildIdentity`, then iterates the plist `Manifest` dict and verifies each component's `Digest` is present in the MANB's DGST entries. Supports an `ignoreWhitelist` of component names to skip, and a `!name` prefix to require a specific component |
| `getBuildIdentityForIm4m` | Iterates the `BuildIdentities` array in a `BuildManifest.plist` and returns the first entry matching `im4mMatchesBuildIdentity` |
| `isValidIM4M` | Calls `isIM4MSignatureValid`, then `getBuildIdentityForIm4m`, then `printGeneralBuildIdentityInformation` |
| `getSHSH2FromIM4M` | Wraps an IM4M (or an IMG4's embedded IM4M) into an SHSH2 plist with keys `ApImg4Ticket` (the raw DER bytes) and optionally `generator` (extracted from the IMG4's IM4R BNCN) |

`doesIM4MBoardMatchBuildIdentity` uses the byte-swapped `uint32_t` comparison trick: `'DROB'` == `htonl('BORD')`, `'PIHC'` == `htonl('CHIP')`, `'MODS'` == `htonl('SDOM')` [img4tool/img4tool.cpp:1481-1495]().

Sources: [img4tool/img4tool.cpp:1437-1786]()

---

## Internal Helpers

These functions are declared in the `tihmstar::img4tool` namespace but are not exposed in the public header.

| Function | Purpose |
|---|---|
| `parsePrivTag(buf, size, outPrivTag)` | Decodes the 7-byte ASN.1 private tag header (`0xFF` + base-128 multi-byte tag number + length), extracts the payload as an `ASN1DERElement`, and writes the big-endian 4-char tag to `outPrivTag`. [img4tool/img4tool.cpp:320-361]() |
| `printKBAG` | Iterates the KBAG SEQUENCE and prints each entry's index, IV, and key as hex. [img4tool/img4tool.cpp:81-121]() |
| `printMANB` | Parses and prints the MANB private-tagged structure. [img4tool/img4tool.cpp:123-170]() |
| `printMANP` | Parses and prints all MANP property entries; special-cases the `love` tag to print it as a string. [img4tool/img4tool.cpp:172-230]() |
| `printRecSequence` | General-purpose recursive DER printer. [img4tool/img4tool.cpp:272-317]() |

`parsePrivTag` is the workhorse used throughout the file to unwrap Apple's custom private-tagged encoding. The first byte must be `0xFF` (`ASN1DERElement::TagPrivate`); the next six bytes encode the tag number in base-128 with the MSB as a continuation bit [img4tool/img4tool.cpp:326-360]().

Sources: [img4tool/img4tool.cpp:63-361]()

---

# Page: ASN.1 DER Parsing

# ASN.1 DER Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img4tool/ASN1DERElement.cpp](img4tool/ASN1DERElement.cpp)
- [include/img4tool/ASN1DERElement.hpp](include/img4tool/ASN1DERElement.hpp)

</details>



## Purpose and Scope

This page documents the `ASN1DERElement` class and its supporting types, which together form the low-level ASN.1 Distinguished Encoding Rules (DER) parsing and construction layer for `libimg4tool`. Every component of the IMG4 format — IMG4, IM4P, IM4M, IM4R, KBAG, MANB, etc. — is encoded as ASN.1 DER, and all format parsing in the library flows through this class.

For a description of how the IMG4 format uses these structures, see the IMG4 File Format page ([2](#2)). For how higher-level operations (extraction, decryption, signature verification) consume `ASN1DERElement`, see Core IMG4 Operations ([3.1](#3.1)).

The relevant source files are:

| File | Role |
|---|---|
| [`include/img4tool/ASN1DERElement.hpp`](include/img4tool/ASN1DERElement.hpp:1-147)() | Public API: class declaration, enums, bit-field structs |
| [`img4tool/ASN1DERElement.cpp`](img4tool/ASN1DERElement.cpp:1-431)() | Implementation |

---

## ASN.1 DER Background

DER encodes each value as a **TLV triplet**: a **T**ag byte (identifying the type and class), a **L**ength field (one or more bytes), and a **V**alue (the payload bytes). Constructed types (e.g., SEQUENCE) contain other TLV elements as their payload.

**DER length encoding** used in this library:

| Payload size range | Encoded as |
|---|---|
| 0–127 | 1 byte (`0x00`–`0x7F`) |
| 128–255 | `0x81` followed by 1 byte |
| 256–65535 | `0x82` followed by 2 bytes |
| 65536–16777215 | `0x83` followed by 3 bytes |
| 16777216–4294967295 | `0x84` followed by 4 bytes |

Sources: [`img4tool/ASN1DERElement.cpp:20-38`](img4tool/ASN1DERElement.cpp:20-38)()

---

## Supporting Bit-Field Types

Three packed structs map directly onto raw bytes in the DER stream.

**`ASN1TAG`** — The first byte of any DER element:

```
Bit 7–6: tagClass (2 bits)
Bit 5:   isConstructed (1 bit)
Bit 4–0: tagNumber (5 bits)
```

**`ASN1Len`** — The first length byte:

```
Bit 7:   isLong (1 bit) — if set, remaining 7 bits give number of subsequent length bytes
Bit 6–0: len (7 bits)
```

**`ASN1PrivateTag`** — Continuation bytes for private/extended tags (tag byte = `0xFF`):

```
Bit 7:   more (1 bit) — if set, another ASN1PrivateTag byte follows
Bit 6–0: num (7 bits)
```

Sources: [`include/img4tool/ASN1DERElement.hpp:69-85`](include/img4tool/ASN1DERElement.hpp:69-85)()

---

## Enumerations

### `TagClass`

| Name | Value | Meaning |
|---|---|---|
| `Universal` | 0 | Standard ASN.1 types |
| `Application` | 1 | Application-specific |
| `ContextSpecific` | 2 | Context-specific |
| `Private` | 3 | Private/vendor-defined (Apple uses this for IMG4 four-char tags) |

### `Primitive` (encoding kind)

| Name | Value |
|---|---|
| `Primitive` | 0 |
| `Constructed` | 1 |

### `TagNumber` (selected values)

| Name | Value | Notes |
|---|---|---|
| `TagBOOLEAN` | 1 | |
| `TagINTEGER` | 2 | |
| `TagOCTET` | 4 | Octet string |
| `TagNULL` | 5 | Used by default constructor |
| `TagSEQUENCE` | 16 | Top-level IMG4 container |
| `TagIA5String` | 22 | ASCII string |
| `TagUTF8String` | 12 | |
| `TagPrivate` | 255 (`0xFF`) | Signals multi-byte private tag |

Sources: [`include/img4tool/ASN1DERElement.hpp:22-66`](include/img4tool/ASN1DERElement.hpp:22-66)()

---

## `ASN1DERElement` Class

### Overview Diagram

**ASN1DERElement class structure and relationships**

```mermaid
classDiagram
    class ASN1DERElement {
        -const ASN1TAG* _buf
        -size_t _bufSize
        -bool _ownsBuffer
        +ASN1DERElement()
        +ASN1DERElement(buf, bufSize, ownsBuffer)
        +ASN1DERElement(tag, payload, payloadLen)
        +ASN1DERElement(ASN1DERElement&& old)
        +ASN1DERElement(const ASN1DERElement& old)
        +buf() const void*
        +payload() const void*
        +tag() ASN1TAG
        +taginfoSize() size_t
        +payloadSize() size_t
        +size() size_t
        +ownsBuffer() bool
        +getStringValue() string
        +getIntegerValue() uint64_t
        +print() void
        +printString() string
        +operator[](i) ASN1DERElement
        +operator+=(add) ASN1DERElement&
        +begin() ASN1DERElementIterator
        +end() ASN1DERElementIterator
        +makeASN1Size(size)$ string
        +makeASN1Integer(num)$ ASN1DERElement
    }

    class ASN1DERElementIterator {
        -const ASN1TAG* _buf
        -size_t _pos
        -size_t _containerSize
        +operator++() ASN1DERElementIterator&
        +operator!=(e) bool
        +operator*() ASN1DERElement
    }

    class ASN1TAG {
        +uint8_t tagNumber : 5
        +uint8_t isConstructed : 1
        +uint8_t tagClass : 2
    }

    class ASN1Len {
        +uint8_t len : 7
        +uint8_t isLong : 1
    }

    class ASN1PrivateTag {
        +uint8_t num : 7
        +uint8_t more : 1
    }

    ASN1DERElement "1" --> "0..*" ASN1DERElementIterator : "begin/end"
    ASN1DERElement --> ASN1TAG : "tag()"
    ASN1DERElement --> ASN1Len : "taginfoSize/payloadSize"
    ASN1DERElement --> ASN1PrivateTag : "private tag extension"
```

Sources: [`include/img4tool/ASN1DERElement.hpp:19-141`](include/img4tool/ASN1DERElement.hpp:19-141)(), [`img4tool/ASN1DERElement.cpp:56-430`](img4tool/ASN1DERElement.cpp:56-430)()

---

### Memory Ownership Model

The `_ownsBuffer` flag controls whether the destructor frees `_buf`. The rules are:

| Constructor / situation | `_ownsBuffer` | Behavior |
|---|---|---|
| Default constructor | `true` | Allocates internal buffer for NULL element |
| `(buf, bufSize, ownsBuffer=false)` with `ownsBuffer=false` | `true` | Makes a copy; caller retains original |
| `(buf, bufSize, ownsBuffer=true)` | `true` | Takes ownership; caller must not free |
| `(tag, payload, payloadLen)` | `true` | Allocates and owns |
| Copy constructor | `true` | Always copies |
| Move constructor, source `_ownsBuffer=true` | `true` | Transfers pointer, source loses ownership |
| Move constructor, source `_ownsBuffer=false` | `true` | Source doesn't own it, so copies anyway |

The move assignment operator (`operator=(&&)`) follows the same logic as the move constructor.

When `operator+=` is called on an element that does not own its buffer, it first promotes itself to an owning copy before mutating.

Sources: [`include/img4tool/ASN1DERElement.hpp:98-113`](include/img4tool/ASN1DERElement.hpp:98-113)(), [`img4tool/ASN1DERElement.cpp:81-168`](img4tool/ASN1DERElement.cpp:81-168)(), [`img4tool/ASN1DERElement.cpp:353-387`](img4tool/ASN1DERElement.cpp:353-387)()

---

### Constructors

#### Default Constructor — `ASN1DERElement()`

Creates a DER-encoded NULL element (`tag=0x05`, `length=0x00`). Allocates its own buffer.

[`img4tool/ASN1DERElement.cpp:81-92`](img4tool/ASN1DERElement.cpp:81-92)()

---

#### Buffer Constructor — `ASN1DERElement(const void *buf, size_t bufSize, bool ownsBuffer = false)`

Wraps an existing raw DER byte buffer. Validates:
- `bufSize >= 2` (at least one tag byte and one length byte)
- `tagNumber <= TagBMPString` (unless tag byte is `0xFF`, indicating a private tag)
- `bufSize >= size()` (buffer large enough to hold the declared element)

If `ownsBuffer` is `false` (the default), a copy is made. If `true`, the pointer is adopted directly.

[`img4tool/ASN1DERElement.cpp:94-113`](img4tool/ASN1DERElement.cpp:94-113)()

---

#### Tag + Payload Constructor — `ASN1DERElement(const ASN1TAG tag, const void *payload, size_t payloadLen)`

Builds a complete DER element from parts: writes the tag byte, then the DER-encoded length (via `makeASN1Size`), then copies the payload bytes into a newly allocated buffer.

[`img4tool/ASN1DERElement.cpp:115-128`](img4tool/ASN1DERElement.cpp:115-128)()

---

### Accessors

| Method | Returns | Notes |
|---|---|---|
| `buf()` | `const void *` | Pointer to the start of the raw TLV bytes |
| `payload()` | `const void *` | Pointer to the value bytes (past tag + length) |
| `tag()` | `ASN1TAG` | The first byte reinterpreted as `ASN1TAG` |
| `taginfoSize()` | `size_t` | Bytes consumed by tag + length fields |
| `payloadSize()` | `size_t` | Decoded payload byte count |
| `size()` | `size_t` | `taginfoSize() + payloadSize()` |
| `ownsBuffer()` | `bool` | Whether destructor will free `_buf` |

`taginfoSize()` handles both short (1-byte) and long-form (multi-byte) length fields, as well as the multi-byte private tag extension using `ASN1PrivateTag`.

Sources: [`img4tool/ASN1DERElement.cpp:170-228`](img4tool/ASN1DERElement.cpp:170-228)()

---

### Value Accessors

#### `getStringValue()`

Returns the payload as a `std::string`. Valid only when `tagNumber` is one of `TagIA5String`, `TagOCTET`, or `TagUTF8String`.

#### `getIntegerValue()`

Returns the payload decoded as a big-endian `uint64_t`. Valid for `TagINTEGER` and `TagBOOLEAN`. Skips leading zero bytes before decoding.

#### `print()` / `printString()`

Human-readable rendering:
- Strings: printed as-is if all bytes are printable ASCII; otherwise as hex.
- Integers: printed as decimal.
- Booleans: printed as `"true"` or `"false"`.

Sources: [`img4tool/ASN1DERElement.cpp:230-334`](img4tool/ASN1DERElement.cpp:230-334)()

---

### Iteration and Indexing

#### `operator[](uint32_t i)` — Child access by index

Requires `isConstructed == 1`. Walks the payload by advancing through child elements, calling `size()` on each, until reaching the `i`-th child. Returns a new `ASN1DERElement` wrapping that child's bytes.

[`img4tool/ASN1DERElement.cpp:338-351`](img4tool/ASN1DERElement.cpp:338-351)()

#### `begin()` / `end()` — Range iteration via `ASN1DERElementIterator`

Returns an `ASN1DERElementIterator` positioned at the start or end of the payload, respectively. This enables standard range-based `for` loops over child elements of a constructed type.

`ASN1DERElementIterator::operator++()` advances `_pos` by the current child's `size()`. `operator*()` returns the child element at the current position as a non-owning `ASN1DERElement`.

[`img4tool/ASN1DERElement.cpp:56-77`](img4tool/ASN1DERElement.cpp:56-77)(), [`img4tool/ASN1DERElement.cpp:424-430`](img4tool/ASN1DERElement.cpp:424-430)()

**Diagram: Traversal of a constructed DER element**

```mermaid
flowchart LR
    subgraph "Raw buffer (_buf)"
        T["Tag byte\n(isConstructed=1)"]
        L["Length bytes\n(taginfoSize)"]
        subgraph "Payload (payloadSize bytes)"
            C0["Child 0\nTLV"]
            C1["Child 1\nTLV"]
            C2["Child 2\nTLV"]
        end
    end

    begin_["begin()\npos=0"] --> C0
    C0 -->|"operator++\npos += child0.size()"| C1
    C1 -->|"operator++\npos += child1.size()"| C2
    C2 -->|"operator++\npos += child2.size()"| end_["end()\npos=payloadSize"]
```

Sources: [`img4tool/ASN1DERElement.cpp:56-77`](img4tool/ASN1DERElement.cpp:56-77)(), [`img4tool/ASN1DERElement.cpp:424-430`](img4tool/ASN1DERElement.cpp:424-430)()

---

### `operator+=` — Appending to Constructed Elements

Appends a child element to a constructed (container) element in place. The operation:

1. If this element does not own its buffer, promotes itself to an owning copy first.
2. Asserts `isConstructed == 1` and `_ownsBuffer == true`.
3. Computes the new payload size and the new DER-encoded length (`makeASN1Size`).
4. If the new length encoding fits in the existing length field bytes, `realloc`s the buffer in place and appends.
5. If the new length encoding needs more bytes (e.g., crossing the 127-byte boundary), allocates a fresh buffer, writes tag + new length + old payload + new child.

[`img4tool/ASN1DERElement.cpp:353-387`](img4tool/ASN1DERElement.cpp:353-387)()

---

### Static Helpers

#### `makeASN1Size(size_t size)` → `std::string`

Encodes a payload size as DER length bytes. Returns a `std::string` containing the raw bytes (1–5 bytes). Sizes ≥ `0x100000000` are rejected. The returned bytes are suitable for direct insertion into a DER buffer after the tag byte.

[`img4tool/ASN1DERElement.cpp:20-38`](img4tool/ASN1DERElement.cpp:20-38)()

#### `makeASN1Integer(uint64_t num)` → `ASN1DERElement`

Constructs a DER INTEGER element from a `uint64_t`. Converts the value to big-endian, strips leading zero bytes, and wraps it using the tag+payload constructor with `TagINTEGER`.

[`img4tool/ASN1DERElement.cpp:40-52`](img4tool/ASN1DERElement.cpp:40-52)()

---

## Data Flow: Parsing to Structured Access

**Diagram: From raw bytes to structured IMG4 child access**

```mermaid
flowchart TD
    raw["Raw file bytes\n(const void* buf, size_t bufSize)"]
    wrap["ASN1DERElement(buf, bufSize)\n(non-owning wrapper or copy)"]
    tag["tag()\nreturns ASN1TAG\n(tagNumber, isConstructed, tagClass)"]
    check{"isConstructed?"}
    scalar["getStringValue()\ngetIntegerValue()\nprintString()"]
    iterate["for child : element\n(begin / end / ASN1DERElementIterator)"]
    index["element[i]\n(operator[])"]
    child["ASN1DERElement\n(child element)"]

    raw --> wrap
    wrap --> tag
    tag --> check
    check -->|"No"| scalar
    check -->|"Yes"| iterate
    check -->|"Yes"| index
    iterate --> child
    index --> child
    child --> tag
```

Sources: [`img4tool/ASN1DERElement.cpp:81-430`](img4tool/ASN1DERElement.cpp:81-430)(), [`include/img4tool/ASN1DERElement.hpp:106-141`](include/img4tool/ASN1DERElement.hpp:106-141)()

---

## API Quick Reference

| Category | Symbol | Signature |
|---|---|---|
| **Construction** | Default | `ASN1DERElement()` |
| | From buffer | `ASN1DERElement(const void*, size_t, bool ownsBuffer=false)` |
| | From parts | `ASN1DERElement(ASN1TAG, const void*, size_t payloadLen)` |
| | Move | `ASN1DERElement(ASN1DERElement&&)` |
| | Copy | `ASN1DERElement(const ASN1DERElement&)` |
| **Raw access** | `buf()` | `const void*` |
| | `payload()` | `const void*` |
| | `tag()` | `ASN1TAG` |
| **Size** | `taginfoSize()` | `size_t` |
| | `payloadSize()` | `size_t` |
| | `size()` | `size_t` |
| **Value** | `getStringValue()` | `std::string` |
| | `getIntegerValue()` | `uint64_t` |
| | `printString()` | `std::string` |
| **Navigation** | `operator[](uint32_t)` | `ASN1DERElement` |
| | `begin()` / `end()` | `ASN1DERElementIterator` |
| **Mutation** | `operator+=(const ASN1DERElement&)` | `ASN1DERElement&` |
| **Static** | `makeASN1Size(size_t)` | `std::string` |
| | `makeASN1Integer(uint64_t)` | `ASN1DERElement` |

Sources: [`include/img4tool/ASN1DERElement.hpp:106-141`](include/img4tool/ASN1DERElement.hpp:106-141)()

---

# Page: LZSS Compression

# LZSS Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img4tool/lzssdec.c](img4tool/lzssdec.c)
- [img4tool/lzssdec.h](img4tool/lzssdec.h)

</details>



This page documents the `lzssdec` module, which provides LZSS compression and decompression for IM4P payload data. It covers the binary format of the `complzss` container, the two public entry points (`tryLZSS` and `lzss_compress`), the Adler-32 integrity check, hypervisor image detection, and the internal LZSS algorithm parameters.

For how decompression is invoked from the broader library (including dispatch between LZSS and bvx2/LZFSE), see [Core IMG4 Operations](#3.1). For the IM4P payload format that wraps this data, see [IMG4 File Format](#2).

---

## Source Files

| File | Role |
|---|---|
| `img4tool/lzssdec.c` | All implementation: format parsing, compression, decompression, checksum |
| `img4tool/lzssdec.h` | Public header declaring `tryLZSS` and `lzss_compress` |

Sources: [img4tool/lzssdec.h:1-18](), [img4tool/lzssdec.c:1-17]()

---

## The `complzss` Container Format

LZSS-compressed IM4P payloads begin with a fixed 400-byte binary header. The `compHeader` struct describes this layout:

**`compHeader` struct layout** — [img4tool/lzssdec.c:75-83]()

| Offset | Field | Size | Description |
|---|---|---|---|
| 0 | `sig` | 8 bytes | ASCII magic string `complzss` |
| 8 | `adler32` | 4 bytes | Adler-32 checksum of the *decompressed* data (big-endian) |
| 12 | `uncompressedSize` | 4 bytes | Expected size of decompressed output (big-endian) |
| 16 | `compressedSize` | 4 bytes | Size of the LZSS-compressed data following the header (big-endian) |
| 20 | `unknown1` | 4 bytes | Always `1` (big-endian) |
| 24 | `pad` | 360 bytes | Zero padding |
| 384 | `data[]` | variable | Compressed payload (zero-length flexible array member) |

> All multi-byte integer fields are stored in **network byte order** (big-endian). The module uses `ntohl()` to read them on both platforms.

The total header size is **400 bytes** (`sizeof(struct compHeader)`).

**Diagram: `compHeader` memory layout**

```mermaid
packet-beta
0-63: "sig[8] = 'complzss'"
64-95: "adler32"
96-127: "uncompressedSize"
128-159: "compressedSize"
160-191: "unknown1 = 1"
192-3391: "pad[360]"
3392-3455: "data[] (compressed stream starts here)"
```

Sources: [img4tool/lzssdec.c:75-83]()

---

## Public API

The header [img4tool/lzssdec.h:13-15]() declares exactly two public functions:

```
char *tryLZSS(const char *compressed, size_t compressedSize,
              size_t *outSize,
              const char **outHypervisor, size_t *outHypervisorSize);

uint32_t lzss_compress(const uint8_t *src, uint32_t src_len,
                       uint8_t *dst, uint32_t dst_len);
```

### `tryLZSS` — Decompression Entry Point

[img4tool/lzssdec.c:85-134]()

`tryLZSS` takes a complete `complzss`-formatted buffer and returns a heap-allocated buffer containing the decompressed data. The caller owns the returned allocation.

**Steps performed:**

1. **Locate the Mach-O start** — Scans the first 1024 bytes after the 64-byte mark for a 64-bit (`0xfeedfacf 0x0100000c`) or 32-bit (`0xfeedface 0x0000000c`) Mach-O magic. The byte immediately before the magic is the start of the LZSS stream.
2. **Decompress** — Calls the internal `decompress_lzss()` with the stream pointer and `compressedSize` from the header.
3. **Size check** — If the number of bytes written does not exactly equal `uncompressedSize`, returns `NULL`.
4. **Adler-32 check** — Calls `lzadler32()` on the decompressed output and compares against the `adler32` field. Returns `NULL` on mismatch.
5. **Hypervisor detection** — If `outHypervisor` is non-NULL, checks for a second Mach-O (`0xfeedfacf`) immediately after the compressed stream. If found, sets `*outHypervisor` and `*outHypervisorSize` (see [Hypervisor Detection](#hypervisor-detection) below).
6. **Return** — Sets `*outSize` and returns the heap buffer.

**Return value:** `char *` to decompressed data on success, `NULL` on any failure.

**Diagram: `tryLZSS` control flow**

```mermaid
flowchart TD
    A["tryLZSS(compressed, compressedSize, ...)"] --> B{"compHeader != NULL?"}
    B -- "no" --> Z1["return NULL"]
    B -- "yes" --> C["memmem: scan for 64-bit Mach-O magic\n0xfeedfacf 0x0100000c"]
    C --> D{"found?"}
    D -- "no" --> E["memmem: scan for 32-bit Mach-O magic\n0xfeedface 0x0000000c"]
    E --> F{"found?"}
    F -- "no" --> Z2["return NULL"]
    F -- "yes" --> G
    D -- "yes" --> G["feed = match - 1\n(byte before Mach-O magic)"]
    G --> H["decompress_lzss(decomp, feed, compressedSize)"]
    H --> I{"rc == uncompressedSize?"}
    I -- "no" --> Z3["return NULL"]
    I -- "yes" --> J["lzadler32(decomp, rc)"]
    J --> K{"checksum matches adler32?"}
    K -- "no" --> Z4["return NULL"]
    K -- "yes" --> L["hypervisor detection"]
    L --> M["*outSize = rc\nreturn decomp"]
```

Sources: [img4tool/lzssdec.c:85-134]()

---

### `lzss_compress` — Compression Entry Point

[img4tool/lzssdec.c:136-156]()

`lzss_compress` writes a complete `complzss`-formatted buffer into a caller-supplied destination buffer.

**Steps performed:**

1. **Zero destination buffer** — `memset(dst, 0, dst_len)`.
2. **Write header fields:**
   - `sig` ← `"complzss"`
   - `adler32` ← `ntohl(lzadler32(src, src_len))`
   - `uncompressedSize` ← `ntohl(src_len)`
   - `unknown1` ← `ntohl(1)`
3. **Compress** — Calls the internal `compress_lzss()` on the data immediately after the header.
4. **Write `compressedSize`** ← `ntohl(compSize)`.
5. **Return** `compSize + sizeof(struct compHeader)` — total bytes written.

The caller must allocate `dst` with sufficient space; a safe upper bound is `sizeof(struct compHeader) + src_len + some_overhead`.

**Diagram: `lzss_compress` data flow**

```mermaid
flowchart LR
    src["src (raw bytes, src_len)"] --> adler["lzadler32(src, src_len)"]
    src --> cmp["compress_lzss(dst+400, dst_len-400, src, src_len)"]
    adler --> hdr["compHeader.adler32"]
    src --> hdr2["compHeader.uncompressedSize"]
    cmp --> hdr3["compHeader.compressedSize"]
    hdr --> out["dst: complzss buffer"]
    hdr2 --> out
    hdr3 --> out
    cmp --> out
```

Sources: [img4tool/lzssdec.c:136-156]()

---

## Adler-32 Checksum

[img4tool/lzssdec.c:166-188]()

The static function `lzadler32` computes an Adler-32 checksum over the decompressed data. This is used both:

- During **compression** (`lzss_compress`) to compute the checksum stored in the header.
- During **decompression** (`tryLZSS`) to verify the header's `adler32` field against the actual output.

The implementation uses 16-byte loop unrolling macros (`DO16`, `DO8`, etc.) with `NMAX = 5000` as the modulo batching interval and `BASE = 65521` as the modulus.

The checksum is stored and read in **big-endian** order via `ntohl`.

Sources: [img4tool/lzssdec.c:158-188]()

---

## Hypervisor Detection

[img4tool/lzssdec.c:109-130]()

Some Apple firmware images append a second Mach-O (a hypervisor) directly after the compressed LZSS stream, at offset:

```
compressed + sizeof(struct compHeader) + compressedSize
```

`tryLZSS` checks for a 64-bit Mach-O magic (`0xfeedfacf`) at that location if and only if the `outHypervisor` parameter is non-NULL. If found:

- `*outHypervisor` is set to a pointer into the original `compressed` buffer at that location.
- `*outHypervisorSize` is set to `compressedSize - (hypervisor - compressed)`.

No separate allocation is made; `*outHypervisor` points into the caller's input buffer.

**Diagram: memory layout when a hypervisor is present**

```mermaid
block-beta
    columns 1
    block:header["compHeader (400 bytes)"]
        sig["sig[8]"]
        meta["adler32 | uncompressedSize | compressedSize | unknown1"]
        pad["pad[360]"]
    end
    block:stream["LZSS compressed stream (compressedSize bytes)"]
        data["compressed kernel data"]
    end
    block:hv["Hypervisor Mach-O (optional)"]
        magic["0xfeedfacf ... (64-bit Mach-O)"]
    end
```

Sources: [img4tool/lzssdec.c:109-130]()

---

## Internal LZSS Algorithm

The compression and decompression implementation is derived from Haruhiko Okumura's classic LZSS.C (1989) and was originally adapted by Jonathan Levin. The internal functions are `static` and not part of the public API.

### Algorithm Parameters

[img4tool/lzssdec.c:201-205]()

| Constant | Value | Meaning |
|---|---|---|
| `N` | `4096` | Ring buffer size (must be a power of 2) |
| `F` | `18` | Maximum match length |
| `THRESHOLD` | `2` | Minimum match length to encode as a back-reference (matches ≤ 2 bytes are emitted literally) |
| `NIL` | `N` (4096) | Sentinel for tree roots / unused nodes |

### `decompress_lzss` (static)

[img4tool/lzssdec.c:224-264]()

Reads a byte-stream of flag bytes and literal/reference pairs, writing decoded bytes into `dst`. Uses a `text_buf[N + F - 1]` ring buffer initialized to spaces (`' '`). Each flag byte controls 8 subsequent tokens:
- Bit = `1` → next byte is a literal; copy to output and ring buffer.
- Bit = `0` → next two bytes are a (position, length) back-reference into the ring buffer.

Returns the number of bytes written.

### `compress_lzss` (static)

[img4tool/lzssdec.c:380-496]()

Uses an `encode_state` struct containing binary search trees over the ring buffer to find the longest match for each input position. The trees are managed by `init_state`, `insert_node`, and `delete_node`.

| Internal function | Role |
|---|---|
| `init_state(sp)` | Zeroes the `encode_state`, initialises ring buffer to spaces, sets all tree nodes to `NIL` |
| `insert_node(sp, r)` | Inserts `text_buf[r..r+F-1]` into the appropriate BST; sets `match_position` and `match_length` |
| `delete_node(sp, p)` | Removes node `p` from its BST |
| `compress_lzss(dst, dstlen, src, srcLen)` | Main encode loop; writes flag+data groups of up to 8 tokens at a time |

**Diagram: internal function call relationships**

```mermaid
flowchart TD
    pub1["tryLZSS()"] --> dL["decompress_lzss()"]
    pub1 --> csum["lzadler32()"]
    pub2["lzss_compress()"] --> csum
    pub2 --> cL["compress_lzss()"]
    cL --> init["init_state()"]
    cL --> ins["insert_node()"]
    cL --> del["delete_node()"]
    dL --> ringbuf["text_buf ring buffer\n(N=4096, F=18)"]
    ins --> es["encode_state\n(lchild, rchild, parent, text_buf)"]
    del --> es
```

Sources: [img4tool/lzssdec.c:200-496]()

---

## Summary: Public vs. Internal Symbols

| Symbol | Visibility | File | Purpose |
|---|---|---|---|
| `compHeader` | internal struct | `lzssdec.c` | Binary layout of the `complzss` container |
| `tryLZSS` | **public** | `lzssdec.h` | Decompress a `complzss` buffer; detect hypervisor |
| `lzss_compress` | **public** | `lzssdec.h` | Compress raw data into a `complzss` buffer |
| `lzadler32` | static | `lzssdec.c` | Adler-32 checksum over a byte buffer |
| `decompress_lzss` | static | `lzssdec.c` | Core LZSS byte-stream decoder |
| `compress_lzss` | static | `lzssdec.c` | Core LZSS encoder using BST match-finding |
| `encode_state` | static struct | `lzssdec.c` | BST + ring buffer state for compression |
| `init_state` | static | `lzssdec.c` | Initialise `encode_state` |
| `insert_node` | static | `lzssdec.c` | Insert position into BST; update best match |
| `delete_node` | static | `lzssdec.c` | Remove position from BST |

Sources: [img4tool/lzssdec.c:70-73](), [img4tool/lzssdec.h:13-15]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img4tool/img4tool.cpp](img4tool/img4tool.cpp)
- [img4tool/main.cpp](img4tool/main.cpp)

</details>



This page documents the `img4tool` binary: its flags, operating modes, and concrete usage patterns. It covers everything implemented in [img4tool/main.cpp]() — argument parsing, dispatch logic, stdin/stdout handling, and optional integrations with `libfwkeyfetch` and `libplist`. For the underlying library functions that the binary calls, see [Library Reference](#3) and [Core IMG4 Operations](#3.1).

---

## Overview

The `img4tool` binary is the user-facing executable built on top of `libimg4tool`. It accepts a single positional file argument (or `-` for stdin) and a set of option flags that select one operating mode. Modes are mutually exclusive in most combinations; the binary enforces this at startup.

The binary announces its version and plist compile-time status on every invocation ([img4tool/main.cpp:202-209]()).

---

## Flags Reference

### Core flags (always available)

| Short | Long | Argument | Description |
|-------|------|----------|-------------|
| `-h` | `--help` | — | Print usage and feature availability |
| `-a` | `--print-all` | — | Print all entries from IM4M (not just MANP) |
| `-i` | `--im4p-only` | — | When printing an IMG4, skip IM4M and IM4R |
| `-e` | `--extract` | — | Enable extract mode |
| `-c` | `--create` | `<PATH>` | Enable create mode; output path for the created file |
| `-o` | `--outfile` | `<PATH>` | Output path for payload extraction or rename |
| `-p` | `--im4p` | `<PATH>` | Path to an IM4P file (create or extract) |
| `-m` | `--im4m` | `<PATH>` | Path to an IM4M file (create or extract) |
| `-t` | `--type` | `<TYPE>` | 4-byte type tag when creating an IM4P from raw data |
| `-d` | `--desc` | `<DESC>` | Description string when creating an IM4P (default: `"Image created by img4tool"`) |
| `-n` | `--rename-payload` | `<NAME>` | Rename the type tag of an IM4P (4 bytes) |
| `-g` | `--generator` | `<GEN>` | Add a generator (e.g. `0x726174736d686974`) as IM4R/BNCN to a created IMG4 |
| — | `--iv` | `<IV>` | AES-CBC IV (hex) for payload decryption during extract |
| — | `--key` | `<KEY>` | AES-CBC key (hex) for payload decryption during extract |
| — | `--compression` | `<TYPE>` | Compression algorithm when creating IM4P (`complzss` or `bvx2`) |

### libfwkeyfetch flags (require `HAVE_LIBFWKEYFETCH`)

| Short | Long | Description |
|-------|------|-------------|
| `-f` | `--fetch` | Automatically look up IV/Key for the KBAG embedded in the IM4P via `libfwkeyfetch` |

### libplist flags (require `HAVE_PLIST`)

| Short | Long | Argument | Description |
|-------|------|----------|-------------|
| `-s` | `--shsh` | `<PATH>` | Path to an SHSH file for reading or writing IM4M |
| `-v` | `--verify` | `[BUILDMANIFEST]` | Verify an IMG4 or IM4M; optionally against a BuildManifest.plist |
| — | `--convert` | — | Convert an IM4M or IMG4 to SHSH format (use with `-s` for output path) |

Sources: [img4tool/main.cpp:36-71](), [img4tool/main.cpp:136-198]()

---

## Internal Flag Bits

The binary tracks active modes with a bitmask `flags` of type `long`. Each mode corresponds to a named constant:

| Constant | Bit | Set by |
|----------|-----|--------|
| `FLAG_ALL` | `1 << 0` | `-a` |
| `FLAG_IM4PONLY` | `1 << 1` | `-i` |
| `FLAG_EXTRACT` | `1 << 2` | `-e` |
| `FLAG_CREATE` | `1 << 3` | `-c` |
| `FLAG_RENAME` | `1 << 4` | `-n` |
| `FLAG_CONVERT` | `1 << 5` | `--convert` |
| `FLAG_VERIFY` | `1 << 6` | `-v` |

Sources: [img4tool/main.cpp:36-42]()

---

## Operating Modes

### Mode dispatch diagram

**Mode Selection and Dispatch in `main_r`**

```mermaid
flowchart TD
    A["main_r(argc, argv)"] --> B["getopt_long loop\nparse flags and options"]
    B --> C{"workingBuf\nloaded?"}

    C -- "yes" --> D{"flags"}
    C -- "no\n(FLAG_CREATE only)" --> E["Create IMG4\nfrom parts"]

    D -- "FLAG_EXTRACT" --> F["Extract mode\nsee extract subgraph"]
    D -- "FLAG_CREATE\n+ im4pType" --> G["getEmptyIM4PContainer\nappendPayloadToIM4P\nsaveToFile"]
    D -- "FLAG_RENAME" --> H["renameIM4P\nsaveToFile"]
    D -- "FLAG_CONVERT\n(HAVE_PLIST)" --> I["isIMG4 check\ngetIM4MFromIMG4\nplist_new_dict\nsaveToFile"]
    D -- "FLAG_VERIFY\n(HAVE_PLIST)" --> J["isValidIM4M\ndgstNameForHash\nisGeneratorValidForIM4M"]
    D -- "none" --> K["Print mode\ngetNameForSequence\nprintIMG4 / printIM4P / printIM4M"]

    E --> L["getEmptyIMG4Container\nappendIM4PToIMG4\nappendIM4MToIMG4\nappendIM4RToIMG4\nsaveToFile"]
```

Sources: [img4tool/main.cpp:379-665]()

---

### Print Mode (default)

When no `FLAG_EXTRACT`, `FLAG_CREATE`, `FLAG_RENAME`, `FLAG_CONVERT`, or `FLAG_VERIFY` flag is set, the tool prints a human-readable summary of the input file.

The file type is identified by `getNameForSequence`, then dispatched to the appropriate print function:

| Detected name | Function called |
|---------------|----------------|
| `IMG4` | `printIMG4(buf, size, FLAG_ALL, FLAG_IM4PONLY)` |
| `IM4P` | `printIM4P(buf, size)` |
| `IM4M` | `printIM4M(buf, size, FLAG_ALL)` |

- `-a` expands IM4M output to include all MANB entries beyond MANP.
- `-i` restricts IMG4 output to the embedded IM4P only.

**Examples:**

```
img4tool infile.img4
img4tool -a infile.img4
img4tool -i infile.img4
```

Sources: [img4tool/main.cpp:612-625](), [README.md:28-31]()

---

### Extract Mode (`-e`)

Extract mode is selected by `FLAG_EXTRACT`. Behavior depends on what combination of output targets is specified:

**Extract dispatch diagram**

```mermaid
flowchart TD
    E["FLAG_EXTRACT set"] --> O{"outFile\n(-o) set?"}

    O -- "yes" --> P["isIMG4?\n-> getIM4PFromIMG4\nelse expect IM4P"]
    P --> FK{"fetchKeys\n(-f) and\nno iv/key?"}
    FK -- "yes (HAVE_LIBFWKEYFETCH)" --> KG["getKBAG(file, i)\nlibfwkeyfetch::getFirmwareKeyForKBAG\nset decryptIv, decryptKey"]
    FK -- "no" --> GP["getPayloadFromIM4P\n(decryptIv, decryptKey)"]
    KG --> GP
    GP --> SV["saveToFile(outFile,\npayload.payload(),\npayload.payloadSize())"]

    O -- "no" --> Q{"isIMG4?"}
    Q -- "yes" --> R["im4pFile (-p)?\n-> getIM4PFromIMG4 + saveToFile\nim4mFile (-m)?\n-> getIM4MFromIMG4 + saveToFile"]
    Q -- "no (isIM4M)" --> S["im4mFile required\nsaveToFile(im4mFile, file)"]
```

**Payload extraction** — `getPayloadFromIM4P` handles optional decryption (via `decryptPayload`) then decompression (via `uncompressIfNeeded`). If keys are not supplied manually but `-f` is set, `getKBAG` iterates KBAG entries starting at index 1 and calls `libfwkeyfetch::getFirmwareKeyForKBAG` for each until one succeeds.

**Examples:**

```
img4tool -e -p out.im4p in.img4
img4tool -e -m out.im4m in.img4
img4tool -e -o out.bin in.im4p
img4tool -e --iv <IV> --key <KEY> -o out.bin in.im4p
img4tool -e -f -o out.bin in.im4p
img4tool -e -p out.im4p -s in.shsh
```

Sources: [img4tool/main.cpp:380-466](), [README.md:34-49]()

---

### Create Mode (`-c`)

`-c <outfile>` sets `FLAG_CREATE` and specifies the destination path. There are two distinct sub-modes:

#### Creating an IM4P from raw data

When `-t <type>` is provided alongside a raw file as the positional argument:

1. `getEmptyIM4PContainer(im4pType, im4pDesc)` builds the IM4P skeleton.
2. `appendPayloadToIM4P(im4p, buf, size, compressionType)` appends the raw payload.
3. Result is written with `saveToFile`.

The `--compression` flag accepts `complzss` (uses `lzss_compress` from [img4tool/lzssdec.h]()) or `bvx2` (uses `lzfse_encode_buffer` from `libcompression`/`liblzfse`).

```
img4tool -c out.im4p -t ibss IBSS.raw
img4tool -c out.im4p -t ibss -d "Pwned iBSS no sigpatches" IBSS.raw
img4tool -c out.im4p -t krnl --compression complzss kernel.raw
```

#### Creating an IMG4 container

When no `-t` flag is given (no `im4pType`), the tool assembles a full IMG4:

1. `getEmptyIMG4Container()` creates the base SEQUENCE.
2. `-p <im4p>` → `appendIM4PToIMG4`
3. `-m <im4m>` or `-s <shsh>` → `appendIM4MToIMG4` (SHSH is unpacked via `im4mFormShshFile`)
4. `-g <generator>` → `getIM4RFromGenerator(bnch)` → `appendIM4RToIMG4`

```
img4tool -c out.img4 -p in.im4p
img4tool -c out.img4 -p in.im4p -m in.im4m
img4tool -c out.img4 -p in.im4p -s in.shsh
img4tool -c out.img4 -p in.im4p -s in.shsh -g 0x726174736d686974
```

Sources: [img4tool/main.cpp:467-661](), [README.md:51-63]()

---

### Rename Mode (`-n`)

`-n <name>` sets `FLAG_RENAME` and the 4-byte `im4pType`. The input file must be an IM4P. The binary calls `renameIM4P(im4p, im4pType)` and writes the result to `-o <outfile>`.

```
img4tool -n rkrn -o renamed.im4p kernel.im4p
```

> **Note from README:** The example `img4tool -n rkrn -p kernel.im4p` uses `-p` but the `-o` flag is what controls output in the source — ensure `-o` is set.

Sources: [img4tool/main.cpp:474-487](), [README.md:65-66]()

---

### Convert Mode (`--convert`, requires `HAVE_PLIST`)

Converts an IM4M binary (or an IMG4 containing one) into an SHSH plist file. The output path is given by `-s <outfile>`.

Process:
1. If the input is an IMG4, attempt to extract a generator from the embedded IM4R via `getIM4RFromIMG4` → `getBNCNFromIM4R`, stored as a hex string.
2. Extract IM4M via `getIM4MFromIMG4`.
3. Build a `plist_dict` with key `ApImg4Ticket` (raw IM4M bytes) and optionally `generator`.
4. Serialize to XML with `plist_to_xml` and save.

```
img4tool --convert -s out.shsh in.im4m
img4tool --convert -s out.shsh in.img4
```

Sources: [img4tool/main.cpp:489-545](), [README.md:67-68]()

---

### Verify Mode (`-v`, requires `HAVE_PLIST`)

`-v [BuildManifest.plist]` sets `FLAG_VERIFY`. The BuildManifest argument is optional.

**Verification steps:**

```mermaid
flowchart TD
    V["FLAG_VERIFY"] --> FI{"File type?"}

    FI -- "IMG4" --> EX["Extract IM4P via getIM4PFromIMG4\nprintIM4P\ngetIM4PSHA1 + getIM4PSHA384\nExtract IM4M via getIM4MFromIMG4"]
    FI -- "IM4M" --> IM4M_["Use directly"]

    EX --> IM4M_
    IM4M_ --> HV{"im4pSHA present\n(HAVE_CRYPTO)?"}
    HV -- "yes" --> DH["dgstNameForHash(im4m, sha1)\ndgstNameForHash(im4m, sha384)\nmust find match"]
    HV -- "no" --> BM{"buildmanifestFile\nprovided?"}
    DH --> BM

    BM -- "yes" --> VM["isValidIM4M(file, buildmanifest,\nim4pElemDgstName)"]
    BM -- "no" --> VM2["isValidIM4M(file, NULL, \"\")"]

    VM --> OUT["Print GOOD or BAD\nif generator: isGeneratorValidForIM4M"]
    VM2 --> OUT
```

The function `isValidIM4M` (defined in `img4tool.cpp`) internally calls `isIM4MSignatureValid` and optionally `im4mMatchesBuildIdentity`. The generator check uses `isGeneratorValidForIM4M`, which computes SHA1 or SHA384 of the generator value and compares it to the BNCH field in the IM4M.

Input can be an IMG4, IM4M file, or an SHSH file (via `-s`).

```
img4tool -v BuildManifest.plist ticket.im4m
img4tool -v BuildManifest.plist -s ticket.shsh
img4tool -v BuildManifest.plist in.img4
```

Sources: [img4tool/main.cpp:546-610](), [README.md:70-77]()

---

## stdin / stdout Support

The positional file argument and the output file argument both accept `-` as a special value:

- **Input `-`**: The binary reads from `STDIN_FILENO` in 4096-byte chunks until EOF, accumulating into `workingBuf`. [img4tool/main.cpp:356-363]()
- **Output `-`**: When `outFile` is `-`, `saveToFile` writes to `STDERR_FILENO` instead of a file. To preserve diagnostic messages, the file descriptors for stdout and stderr are swapped before processing begins, so normal printf output goes to the original stderr and binary payload data goes to the original stdout. [img4tool/main.cpp:329-340](), [img4tool/main.cpp:128-133]()

---

## Optional Integrations

### libfwkeyfetch (`-f`)

When compiled with `HAVE_LIBFWKEYFETCH`, the `-f` flag enables automatic key lookup. During payload extraction, if no `--iv`/`--key` are given:

1. `getKBAG(file, i)` retrieves the KBAG bytes at index `i` (starting from 1).
2. The bytes are hex-encoded into a string.
3. `tihmstar::libfwkeyfetch::getFirmwareKeyForKBAG(kbagstr)` is called, returning a `fw_key` struct with `.iv` and `.key` fields.
4. The loop advances to the next KBAG on failure.

The feature availability is shown at runtime in the `--help` output under `Features:`.

Sources: [img4tool/main.cpp:29-31](), [img4tool/main.cpp:394-431]()

### libplist (`-s`, `-v`, `--convert`)

When compiled with `HAVE_PLIST`, three additional capabilities become available:

| Capability | Description |
|-----------|-------------|
| `im4mFormShshFile` | Reads SHSH plist, extracts `ApImg4Ticket` data as raw IM4M bytes and optionally the `generator` string |
| `--convert` | Produces SHSH plist from IM4M/IMG4 binary |
| `-v` with BuildManifest | Calls `doesIM4MBoardMatchBuildIdentity` and `im4mMatchesBuildIdentity` to cross-reference IM4M identity fields (CHIP, BORD, SDOM) and component hashes against a BuildManifest plist |

Sources: [img4tool/main.cpp:87-117](), [img4tool/main.cpp:304-308]()

---

## Function-to-Flag Cross-Reference

**CLI flags mapped to library function calls**

```mermaid
flowchart LR
    fa["-a / --print-all"] --> fn1["printIM4M(buf, size, true)"]
    fi["-i / --im4p-only"] --> fn2["printIMG4(buf, size, false, true)"]
    fe["-e with -o"] --> fn3["getPayloadFromIM4P\ndecryptPayload\nuncompressIfNeeded"]
    fe2["-e with -p/-m on IMG4"] --> fn4["getIM4PFromIMG4\ngetIM4MFromIMG4"]
    fc_im4p["-c with -t (IM4P)"] --> fn5["getEmptyIM4PContainer\nappendPayloadToIM4P"]
    fc_img4["-c without -t (IMG4)"] --> fn6["getEmptyIMG4Container\nappendIM4PToIMG4\nappendIM4MToIMG4\nappendIM4RToIMG4"]
    fn_r["-n / --rename-payload"] --> fn7["renameIM4P"]
    fv["--convert"] --> fn8["getIM4MFromIMG4\ngetIM4RFromIMG4\ngetBNCNFromIM4R"]
    fvv["-v / --verify"] --> fn9["isValidIM4M\ndgstNameForHash\nisGeneratorValidForIM4M"]
    ff["-f / --fetch"] --> fn10["getKBAG\nlibfwkeyfetch::getFirmwareKeyForKBAG"]
    fg["-g / --generator"] --> fn11["getIM4RFromGenerator\nappendIM4RToIMG4"]
```

Sources: [img4tool/main.cpp:379-665]()

---

## Summary of Usage Examples

| Goal | Command |
|------|---------|
| Print IMG4 | `img4tool infile.img4` |
| Print all IM4M entries | `img4tool -a infile.img4` |
| Print IM4P section only | `img4tool -i infile.img4` |
| Extract IM4P from IMG4 | `img4tool -e -p out.im4p in.img4` |
| Extract IM4M from IMG4 | `img4tool -e -m out.im4m in.img4` |
| Extract payload from IM4P | `img4tool -e -o out.bin in.im4p` |
| Extract and decrypt payload | `img4tool -e --iv IV --key KEY -o out.bin in.im4p` |
| Auto-fetch keys and extract | `img4tool -e -f -o out.bin in.im4p` |
| Extract IM4M from SHSH | `img4tool -e -m out.im4m -s in.shsh` |
| Create IM4P from raw | `img4tool -c out.im4p -t ibss IBSS.raw` |
| Create IM4P with description | `img4tool -c out.im4p -t ibss -d "Custom" IBSS.raw` |
| Create IMG4 with IM4P+IM4M | `img4tool -c out.img4 -p in.im4p -m in.im4m` |
| Create IMG4 with SHSH | `img4tool -c out.img4 -p in.im4p -s in.shsh` |
| Create IMG4 with generator | `img4tool -c out.img4 -p in.im4p -s in.shsh -g 0x726174736d686974` |
| Rename IM4P type tag | `img4tool -n rkrn -o out.im4p in.im4p` |
| Convert IM4M to SHSH | `img4tool --convert -s out.shsh in.im4m` |
| Verify IM4M against manifest | `img4tool -v BuildManifest.plist ticket.im4m` |
| Verify IMG4 | `img4tool -v BuildManifest.plist in.img4` |
| Verify SHSH | `img4tool -v BuildManifest.plist -s ticket.shsh` |

Sources: [README.md:27-77](), [img4tool/main.cpp:136-198]()

---

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [img4tool/Makefile.am](img4tool/Makefile.am)

</details>



This page covers the prerequisites, platform differences, dependency matrix, and high-level build steps required to compile `img4tool` from source. It serves as the entry point for the three sub-pages that cover specific subsystems:

- For the full Autotools setup (`configure.ac`, `Makefile.am`, pkg-config), see [Autotools Build System](#5.1).
- For the GitHub Actions CI/CD workflow, see [CI/CD Pipeline](#5.2).
- For the Xcode project (macOS-native development), see [Xcode Project](#5.3).

---

## Build Outputs

The build system produces two artifacts from a single source tree:

| Artifact | Type | Primary Sources |
|---|---|---|
| `libimg4tool` | Shared library | `ASN1DERElement.cpp`, `lzssdec.c`, `img4tool.cpp` |
| `img4tool` | Executable | `main.cpp` + links against `libimg4tool` |

The library and binary are defined together in [img4tool/Makefile.am:5-19]().

---

## Required Tools

| Tool | Purpose |
|---|---|
| `autoconf` | Generates `configure` from `configure.ac` |
| `automake` | Generates `Makefile.in` from `Makefile.am` |
| `aclocal` | Collects M4 macro definitions from the `m4/` directory |
| `libtool` | Manages shared library creation (`AM_PROG_LIBTOOL`) |
| `pkg-config` | Resolves external library flags at configure time |
| C++11 compiler | Required; `configure.ac` appends `-std=c++11` to `CXXFLAGS` |
| C11 compiler | Required; `configure.ac` appends `-std=c11` to `CFLAGS` |

---

## Dependency Matrix

Dependencies are resolved at configure time using `pkg-config`. One dependency is mandatory; the rest are optional but affect which features are compiled in.

| Library | pkg-config name | Version | Status | Feature Gated By |
|---|---|---|---|---|
| `libgeneral` | `libgeneral` | `>= 75` | **Required** | Always linked |
| `openssl` | `openssl` | `>= 0.9.8` | Optional | `HAVE_OPENSSL`, `HAVE_CRYPTO` |
| `libplist` | `libplist-2.0` | `>= 2.3.0` | Optional | `HAVE_PLIST` |
| `libfwkeyfetch` | `libfwkeyfetch` | `>= 1` | Optional | `HAVE_LIBFWKEYFETCH` |
| `libcompression` or `liblzfse` | — | any | Optional | bvx2/LZFSE decompression |
| `CommonCrypto` | (platform SDK) | macOS only | Auto-detected | `HAVE_COMMCRYPTO`, `HAVE_CRYPTO` |

These version strings are defined as M4 variables in [configure.ac:42-45]().

---

## Platform Differences

The `configure.ac` host-OS check at [configure.ac:25-35]() governs two important platform-specific behaviors:

**Diagram: Platform-Specific Configure Branches**

```mermaid
flowchart TD
    hostcheck["host_os check\n(AC_CANONICAL_HOST)"]
    hostcheck --> darwin["darwin*"]
    hostcheck --> mingw["*mingw32* / *cygwin* / *msys*"]
    hostcheck --> linux["everything else\n(Linux, etc.)"]

    darwin --> commcrypto["Define HAVE_COMMCRYPTO=1\ncrypto_backend = CommCrypto\nCXXFLAGS += -stdlib=libc++"]
    mingw --> win32["win32=true\nLDFLAGS += -no-undefined -lws2_32"]
    linux --> openssl_check["OpenSSL checked via pkg-config\ncrypto_backend = openssl (if found)"]

    commcrypto --> have_crypto_darwin["HAVE_CRYPTO=1\n(no OpenSSL needed)"]
    openssl_check --> have_crypto_linux["HAVE_CRYPTO=1\n(only if openssl present)"]
```

Sources: [configure.ac:22-35](), [configure.ac:116-137]()

- On **macOS**, `CommonCrypto` is always available as part of the platform SDK and is used automatically. OpenSSL is not required for crypto functionality.
- On **Linux**, OpenSSL must be present for AES decryption, SHA hashing, and signature verification. Without it, `crypto_backend` remains `"none"` and `HAVE_CRYPTO` is not defined.
- On **Windows** (`mingw32`/`cygwin`), `-no-undefined` and `-lws2_32` are added to `LDFLAGS` after library checks complete [configure.ac:160-163]().

---

## Bootstrap and Build Steps

**Diagram: Build Invocation Sequence**

```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant autogen as "autogen.sh"
    participant aclocal as "aclocal"
    participant autoconf as "autoconf"
    participant autoheader as "autoheader"
    participant automake as "automake"
    participant configure as "configure"
    participant make as "make"

    dev->>autogen: "./autogen.sh [--without-X ...]"
    autogen->>aclocal: "aclocal -I m4"
    autogen->>autoconf: "autoconf"
    autogen->>autoheader: "autoheader  (generates config.h.in)"
    autogen->>automake: "automake --add-missing"
    autogen->>configure: "autoreconf -i && ./configure [args]"
    configure-->>dev: "prints configuration summary"
    dev->>make: "make"
    make-->>dev: "libimg4tool.la + img4tool binary"
    dev->>make: "make install"
```

Sources: [autogen.sh:1-13]()

The script `autogen.sh` clears `autom4te.cache` before running to ensure version metadata (derived from `git rev-list`) is recalculated correctly on repeated invocations [autogen.sh:4-5]().

---

## Configuration Flags

All flags are passed to `./configure` (or forwarded through `autogen.sh`).

### Feature Disable Flags

| Flag | Default | Effect |
|---|---|---|
| `--without-libfwkeyfetch` | enabled if available | Disables automatic KBAG key/IV lookup via `libfwkeyfetch` |
| `--without-plist` | enabled | Disables BuildManifest and SHSH plist support via `libplist`. Causes a **hard error** if `libplist` is unavailable and this flag is omitted [configure.ac:101-113]() |
| `--without-openssl` | enabled | Disables OpenSSL crypto; causes a **hard error** if OpenSSL is missing and this flag is omitted [configure.ac:116-130]() |
| `--without-compression` | enabled | Disables bvx2/LZFSE decompression (skips `libcompression`/`liblzfse` check) |

### Debug Flag

| Flag | Default | Effect |
|---|---|---|
| `--enable-debug` | disabled | Appends `-g -O0 -DDEBUG=1` to both `CFLAGS` and `CXXFLAGS` [configure.ac:139-143]() |

---

## `config.h` Preprocessor Defines

`configure` generates `config.h` (from `AC_CONFIG_HEADERS`) containing the following defines that gate optional features throughout the source:

| Define | Set When |
|---|---|
| `HAVE_COMMCRYPTO` | Building on macOS |
| `HAVE_OPENSSL` | OpenSSL found and not disabled |
| `HAVE_CRYPTO` | Either `HAVE_COMMCRYPTO` or `HAVE_OPENSSL` is true |
| `HAVE_PLIST` | `libplist` found and not disabled |
| `HAVE_LIBFWKEYFETCH` | `libfwkeyfetch` found and not disabled |
| `VERSION_COMMIT_COUNT` | Always; set from `git rev-list --count HEAD` |
| `VERSION_COMMIT_SHA` | Always; set from `git rev-parse HEAD` |

Sources: [configure.ac:13-16](), [configure.ac:27](), [configure.ac:86](), [configure.ac:103](), [configure.ac:118](), [configure.ac:132-137]()

---

## Compiler Flag Composition

**Diagram: Flag Flow into Build Targets**

```mermaid
flowchart LR
    subgraph inputs["configure.ac outputs"]
        libgeneral_CFLAGS["libgeneral_CFLAGS / _LIBS"]
        libplist_CFLAGS["libplist_CFLAGS / _LIBS"]
        openssl_CFLAGS["openssl_CFLAGS / _LIBS"]
        libfwkeyfetch_CFLAGS["libfwkeyfetch_CFLAGS / _LIBS"]
    end

    subgraph makefile["img4tool/Makefile.am"]
        AM_CFLAGS["AM_CFLAGS\n= -I$(top_srcdir)/include\n+ libplist + openssl + libgeneral"]
        AM_LDFLAGS["AM_LDFLAGS\n= libplist + openssl + libgeneral"]

        libimg4tool_la["libimg4tool_la\n(uses AM_CFLAGS, AM_LDFLAGS)"]
        img4tool_bin["img4tool\n(uses AM_CFLAGS + libfwkeyfetch_CFLAGS\nand AM_LDFLAGS + libfwkeyfetch_LIBS)"]
    end

    libgeneral_CFLAGS --> AM_CFLAGS
    libplist_CFLAGS --> AM_CFLAGS
    openssl_CFLAGS --> AM_CFLAGS
    libgeneral_CFLAGS --> AM_LDFLAGS
    libplist_CFLAGS --> AM_LDFLAGS
    openssl_CFLAGS --> AM_LDFLAGS
    libfwkeyfetch_CFLAGS --> img4tool_bin

    AM_CFLAGS --> libimg4tool_la
    AM_LDFLAGS --> libimg4tool_la
    AM_CFLAGS --> img4tool_bin
    AM_LDFLAGS --> img4tool_bin
    libimg4tool_la --> img4tool_bin
```

Sources: [img4tool/Makefile.am:1-19]()

Note that `libfwkeyfetch` is linked only into the `img4tool` executable, not into `libimg4tool`. This means the shared library itself does not require `libfwkeyfetch` at runtime; only the CLI tool does.

---

## Installed Files

After `make install`, the build system places the following files on the system:

| File | Location | Purpose |
|---|---|---|
| `libimg4tool.so` / `.dylib` | `$(libdir)` | Shared library |
| `img4tool` | `$(bindir)` | CLI executable |
| `img4tool.hpp` | `$(includedir)/img4tool/` | Public library header |
| `ASN1DERElement.hpp` | `$(includedir)/img4tool/` | Public ASN.1 parser header |
| `libimg4tool.pc` | `$(libdir)/pkgconfig/` | pkg-config descriptor |

The pkg-config file and include subdirectory are configured in [Makefile.am:1-6]() and [configure.ac:174-178]().

---

## Configuration Summary Output

After a successful `./configure` run, a summary is printed. For example:

```
Configuration for img4tool-<count>:
-------------------------------------------

  install prefix ..........: /usr/local
  with libfwkeyfetch ......: yes
  with plist ..............: yes
  with bvx2 ...............: yes
  crypto backend ..........: openssl

  compiler ................: gcc

  Now type 'make' to build img4tool-<count>,
  and then 'make install' for installation.
```

If `crypto_backend` is not `openssl` (e.g., on Linux without OpenSSL installed), a warning is printed that some features will be missing [configure.ac:198-200]().

---

# Page: Autotools Build System

# Autotools Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [img4tool/Makefile.am](img4tool/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [libimg4tool.pc.in](libimg4tool.pc.in)

</details>



This page covers the GNU Autotools configuration used to build `img4tool` from source: the bootstrap sequence, every dependency check in `configure.ac`, feature-toggle flags, platform-specific crypto backend selection, and the structure of the generated `Makefile`s. For information about the CI/CD pipeline that invokes this build system, see [CI/CD Pipeline](#5.2). For the Xcode project used for macOS-native development, see [Xcode Project](#5.3).

---

## Bootstrap Sequence

The repository does not commit generated Autotools files (they are excluded in [`.gitignore`](.gitignore:1-33)()). Before running `configure` for the first time, you must generate them by running the bootstrap script.

**`autogen.sh`** — [autogen.sh:1-13]()

The script performs the following steps in order:

| Step | Command | Purpose |
|---|---|---|
| 1 | `rm -rf autom4te.cache` | Clear stale cache to ensure correct version embedding |
| 2 | `aclocal -I m4` | Collect macro definitions from the `m4/` directory |
| 3 | `autoconf` | Generate `configure` from `configure.ac` |
| 4 | `autoheader` | Generate `config.h.in` from `AC_DEFINE` calls |
| 5 | `automake --add-missing` | Generate `Makefile.in` files; install helper scripts |
| 6 | `autoreconf -i` | Re-run the full tool chain for consistency |
| 7 | `./configure "$@"` | Run the generated `configure` script, forwarding any arguments |

Any arguments passed to `autogen.sh` (e.g., `--without-openssl`) are forwarded directly to `./configure`.

Sources: [autogen.sh:1-13]()

---

## configure.ac Structure

`configure.ac` is the central description of the build. It drives compiler selection, platform detection, dependency probing, feature flags, and output file generation.

**Version embedding.** The package version and two preprocessor symbols are set from Git at configure time:

- `VERSION_COMMIT_COUNT` — `git rev-list --count HEAD`
- `VERSION_COMMIT_SHA` — `git rev-parse HEAD`

These are defined via `AC_DEFINE` and `AC_SUBST`, making them available as both C preprocessor macros and Makefile variables. [configure.ac:2-16]()

---

## Platform Detection and Crypto Backend

The build supports three crypto backends. The selection is driven by host OS detection, then by optional `--without-openssl` flag.

**Platform detection block** — [configure.ac:23-35]()

```
host_os == darwin*  →  HAVE_COMMCRYPTO=1, CXXFLAGS += -stdlib=libc++
host_os == *mingw32*|*cygwin*|*msys*  →  win32=true
```

On Windows (`win32=true`), the linker later receives `-no-undefined -lws2_32` — [configure.ac:160-163]().

**Crypto backend selection diagram:**

**Diagram: Crypto Backend Resolution**

```mermaid
flowchart TD
    start["configure starts\ncrypto_backend = none"]
    start --> hostcheck{"host_os == darwin*?"}
    hostcheck -- "yes" --> commcrypto["HAVE_COMMCRYPTO = 1\ncrypto_backend = CommCrypto\nCXXFLAGS += -stdlib=libc++"]
    hostcheck -- "no" --> opensslcheck{"with_openssl == yes\nAND have_openssl == yes?"}
    commcrypto --> finalcheck
    opensslcheck -- "yes" --> openssl_set["HAVE_OPENSSL = 1\ncrypto_backend = openssl"]
    opensslcheck -- "no (requested but missing)" --> openssl_err["AC_MSG_ERROR"]
    opensslcheck -- "no (disabled)" --> none["crypto_backend = none"]
    openssl_set --> finalcheck
    none --> finalcheck
    finalcheck{"crypto_backend != none?"}
    finalcheck -- "yes" --> have_crypto["HAVE_CRYPTO = 1"]
    finalcheck -- "no" --> no_crypto["HAVE_CRYPTO = 0\nWarning printed at end"]
```

Sources: [configure.ac:22-35](), [configure.ac:116-137](), [configure.ac:198-200]()

---

## Dependency Checks

All library probes use `PKG_CHECK_MODULES`. The required string constants are defined at the top of `configure.ac` and also substituted into the generated `libimg4tool.pc`.

**Diagram: Dependency Probe Flow**

```mermaid
flowchart TD
    subgraph required_deps["Required (fatal if missing)"]
        libgeneral["PKG_CHECK_MODULES libgeneral\nLIBGENERAL_REQUIRES_STR\n>= 75"]
    end

    subgraph optional_deps["Optional (degraded if missing)"]
        libfwkeyfetch["PKG_CHECK_MODULES libfwkeyfetch\nLIBFWKEYFETCH_REQUIRES_STR\n>= 1"]
        libplist["PKG_CHECK_MODULES libplist\nLIBPLIST_REQUIRES_STR\nlibplist-2.0 >= 2.3.0"]
        openssl["PKG_CHECK_MODULES openssl\nOPENSSL_REQUIRES_STR\n>= 0.9.8"]
        libcompression["AC_CHECK_LIB compression\nor AC_CHECK_LIB lzfse"]
    end

    libgeneral --> have_libgeneral{"found?"}
    have_libgeneral -- "no" --> fatal["AC_MSG_ERROR / configure fails"]
    have_libgeneral -- "yes" --> ok1["libgeneral_CFLAGS\nlibgeneral_LIBS set"]

    libfwkeyfetch --> have_fwk{"found AND not --without?"}
    have_fwk -- "yes" --> fwk_on["HAVE_LIBFWKEYFETCH = 1"]
    have_fwk -- "no" --> fwk_off["skipped (no error)"]

    libplist --> have_plist{"--without-plist?"}
    have_plist -- "no AND found" --> plist_on["HAVE_PLIST = 1"]
    have_plist -- "no AND missing" --> plist_err["AC_MSG_ERROR"]
    have_plist -- "yes (disabled)" --> plist_off["HAVE_PLIST not set"]

    openssl --> have_ssl{"--without-openssl?"}
    have_ssl -- "no AND found" --> ssl_on["HAVE_OPENSSL = 1\ncrypto_backend = openssl"]
    have_ssl -- "no AND missing" --> ssl_err["AC_MSG_ERROR"]
    have_ssl -- "yes (disabled)" --> ssl_off["HAVE_OPENSSL not set"]

    libcompression --> have_comp{"--without-compression?"}
    have_comp -- "no AND found" --> comp_on["links -lcompression or -llzfse"]
    have_comp -- "no AND both missing" --> comp_err["exit -1"]
    have_comp -- "yes (disabled)" --> comp_off["bvx2 disabled"]
```

Sources: [configure.ac:42-50](), [configure.ac:84-158](), [configure.ac:149-158]()

---

## Feature Flags Reference

All optional features can be controlled at configure time. The table below maps each flag to the `AC_DEFINE` symbol it sets and the `HAVE_*` header substitution it produces.

| `./configure` flag | Default | Sets `AC_DEFINE` | `HEADER_HAVE_*` | Notes |
|---|---|---|---|---|
| `--without-libfwkeyfetch` | enabled if found | `HAVE_LIBFWKEYFETCH` | `HEADER_HAVE_LIBFWKEYFETCH` | Silently skipped if library not installed |
| `--without-plist` | enabled | `HAVE_PLIST` | `HEADER_HAVE_PLIST` | Error if enabled but missing |
| `--without-openssl` | enabled | `HAVE_OPENSSL` | `HEADER_HAVE_OPENSSL` | Error if enabled but missing |
| `--without-compression` | enabled | *(none; links library)* | — | Requires `libcompression` or `liblzfse` |
| `--enable-debug` | disabled | *(none)* | — | Adds `-g -O0 -DDEBUG=1` |

On macOS, `HAVE_COMMCRYPTO` is set unconditionally regardless of the openssl flag. The `HAVE_CRYPTO` symbol is set whenever either `HAVE_COMMCRYPTO` or `HAVE_OPENSSL` is active.

Sources: [configure.ac:54-82](), [configure.ac:84-143]()

---

## Compiler and Linker Flags

Language standards are appended unconditionally after platform detection:

- `CXXFLAGS += -std=c++11` — [configure.ac:37]()
- `CFLAGS += -std=c11` — [configure.ac:38]()
- On macOS: `CXXFLAGS += -stdlib=libc++` — [configure.ac:29]()
- Debug: `CFLAGS += -g -O0 -DDEBUG=1`, `CXXFLAGS += -g -O0 -DDEBUG=1` — [configure.ac:141-142]()

---

## Makefile Structure

The build is organized as an Automake recursive build with three subdirectories.

**Top-level `Makefile.am`** — [Makefile.am:1-6]()

| Directive | Value | Effect |
|---|---|---|
| `AUTOMAKE_OPTIONS` | `foreign` | Suppresses GNU standard file requirements (e.g. `NEWS`, `AUTHORS`) |
| `ACLOCAL_AMFLAGS` | `-I m4` | Points `aclocal` at the local `m4/` macro directory |
| `SUBDIRS` | `img4tool include` | Recurses into both subdirectories during `make` |
| `pkgconfigdir` | `$(libdir)/pkgconfig` | Installation location for the `.pc` file |
| `pkgconfig_DATA` | `libimg4tool.pc` | Installs the generated pkg-config file |

---

**`img4tool/Makefile.am`** — [img4tool/Makefile.am:1-19]()

This file defines both build targets.

**Diagram: Makefile.am Build Targets and Source Assignments**

```mermaid
graph TD
    subgraph lib["lib_LTLIBRARIES = libimg4tool.la"]
        libimg4tool_la_SOURCES["libimg4tool_la_SOURCES\nASN1DERElement.cpp\nlzssdec.c\nimg4tool.cpp"]
        libimg4tool_la_CFLAGS["libimg4tool_la_CFLAGS\nAM_CFLAGS\n-I top_srcdir/include\nlibplist_CFLAGS\nopenssl_CFLAGS\nlibgeneral_CFLAGS"]
        libimg4tool_la_LDFLAGS["libimg4tool_la_LDFLAGS\nAM_LDFLAGS\nlibplist_LIBS\nopenssl_LIBS\nlibgeneral_LIBS"]
    end

    subgraph bin["bin_PROGRAMS = img4tool"]
        img4tool_SOURCES["img4tool_SOURCES\nmain.cpp"]
        img4tool_CFLAGS["img4tool_CFLAGS\nAM_CFLAGS + libfwkeyfetch_CFLAGS"]
        img4tool_LDFLAGS["img4tool_LDFLAGS\nAM_LDFLAGS + libfwkeyfetch_LIBS"]
        img4tool_LDADD["img4tool_LDADD\nlibimg4tool.la"]
    end

    libimg4tool_la_SOURCES --> lib
    img4tool_SOURCES --> bin
    img4tool_LDADD --> bin
    lib --> img4tool_LDADD
```

Key observations:
- `libfwkeyfetch` flags appear only on the `img4tool` binary, not on `libimg4tool.la`. The shared library has no runtime dependency on `libfwkeyfetch`.
- `libimg4tool_la_LDADD` is not used; the library's link dependencies are specified via `libimg4tool_la_LDFLAGS` directly.

Sources: [img4tool/Makefile.am:1-19]()

---

**`include/Makefile.am`** — [include/Makefile.am:1-3]()

Installs two public headers under `$(includedir)/img4tool/`:

- `img4tool/img4tool.hpp` — generated from `include/img4tool/img4tool.hpp.in` (template substituted by `configure`)
- `img4tool/ASN1DERElement.hpp` — installed verbatim

The `nobase_dist_include_HEADERS` directive preserves the `img4tool/` subdirectory prefix in the install path.

Sources: [include/Makefile.am:1-3]()

---

## Generated Output Files

`AC_CONFIG_FILES` in `configure.ac` specifies every file generated by `configure` — [configure.ac:174-178]():

| Template | Generated file | Purpose |
|---|---|---|
| `Makefile.am` | `Makefile` | Top-level recursive make |
| `include/Makefile.am` | `include/Makefile` | Header installation |
| `libimg4tool.pc.in` | `libimg4tool.pc` | pkg-config metadata |
| `include/img4tool/img4tool.hpp.in` | `include/img4tool/img4tool.hpp` | Public header with `HAVE_*` substituted |
| `img4tool/Makefile.am` | `img4tool/Makefile` | Library and binary build |

---

## pkg-config Integration

The generated `libimg4tool.pc` — [libimg4tool.pc.in:1-12]() — allows downstream projects to locate the library using `pkg-config --cflags --libs libimg4tool`.

Key fields substituted at configure time:

| Field | Source variable | Example value |
|---|---|---|
| `Version` | `@VERSION_COMMIT_COUNT@` | Git commit count |
| `Requires` | `@openssl_requires@ @libplist_requires@ @libgeneral_requires@` | Propagates transitive deps |
| `Libs` | `-L${libdir} -limg4tool` | Link flag for consumers |
| `Cflags` | `-I${includedir}` | Include path for consumers |

The `Requires` field is populated only for dependencies that were detected and enabled; disabled features leave the corresponding `@..._requires@` substitution empty. This means a downstream `pkg-config` query will only pull in the transitive dependencies that were actually compiled in.

Sources: [libimg4tool.pc.in:1-12](), [configure.ac:52-53](), [configure.ac:104-107](), [configure.ac:119-122]()

---

## Configuration Summary Output

At the end of a successful `configure` run, a summary is printed. If the crypto backend is not `openssl` (e.g., on macOS using CommCrypto, or when crypto is absent), a warning is emitted — [configure.ac:183-200]():

```
Configuration for img4tool-<N>:
-------------------------------------------

  install prefix ..........: /usr/local
  with libfwkeyfetch ......: yes
  with plist ..............: yes
  with bvx2 ...............: yes
  crypto backend ..........: CommCrypto

  compiler ................: clang

WARNING: crypto_backend is not openssl, some features will be missing
```

The warning appears for CommCrypto as well as for the `none` backend because the condition checks `!= openssl` — [configure.ac:198]().

Sources: [configure.ac:183-200]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This page documents the GitHub Actions workflow that builds, packages, and releases `img4tool`. It covers the build matrix, dependency resolution strategy, platform-specific workarounds, artifact structure, and release publication logic. For information on what is being built, see the [Autotools Build System](#5.1) page. For details on the Xcode project used for local macOS development, see [Xcode Project](#5.3).

---

## Workflow Overview

The pipeline is defined in [`.github/workflows/main.yml`](.github/workflows/main.yml) and is named **Buildrunner**. It triggers on every `push` to any branch and consists of two jobs:

| Job | Runner | Purpose |
|-----|--------|---------|
| `build` | `ubuntu-latest` and `macos-latest` (matrix) | Compile and install into a per-platform buildroot |
| `release` | `ubuntu-latest` | Download both platform artifacts, zip them, and publish a GitHub Release |

The release step only publishes when the push is to the `master` branch [`main.yml:138`](.github/workflows/main.yml:138-138).

---

## Job: `build`

**Pipeline: build job flow**

```mermaid
flowchart TD
    trigger["Push event"] --> matrix["Strategy matrix\nplatform: ubuntu-latest, macos-latest"]
    matrix --> checkout["actions/checkout@v4\nfetch-depth: 0"]
    checkout --> predeps["Step: Install pre-dependencies\n(platform-specific)"]
    predeps --> gitdeps["Step: download dependencies\nresolve GIT_DEPENDENCIES via GitHub API"]
    gitdeps --> mkbuildroot["Step: prepre buildroot\nmkdir -p BUILDROOT"]
    mkbuildroot --> autogen["Step: autogen\n./autogen.sh --enable-static --disable-shared"]
    autogen --> make["Step: make\n(with macOS dylib rename workaround)"]
    make --> install["Step: make install\nDESTDIR=BUILDROOT"]
    install --> upload["actions/upload-artifact@v4\nname: buildroot_PLATFORM"]
```

Sources: [`.github/workflows/main.yml:5-108`](.github/workflows/main.yml:5-108)

---

### Environment Variables

Three environment variables are defined at the job level [`main.yml:13-15`](.github/workflows/main.yml:13-15):

| Variable | Value | Purpose |
|----------|-------|---------|
| `BUILDROOT` | `buildroot_<platform>` | Path prefix for staged install output |
| `GIT_DEPENDENCIES` | `libfragmentzip,libfwkeyfetch,libgeneral,libplist` | Comma-separated list of GitHub-hosted dependency repos |
| `MAC_DYNAMIC_LIBS` | `openssl` | Libraries whose `.dylib` files are temporarily renamed on macOS to force static linking |

---

### Step: Install Pre-Dependencies

The runner OS is detected via `$RUNNER_OS` and different packages are installed for each platform.

**Linux (ubuntu-latest):**

- Installs `jq` and `libssl-dev` via `apt-get` [`main.yml:24-25`](.github/workflows/main.yml:24-25).
- Clones, builds, and installs [`liblzfse`](https://github.com/lzfse/lzfse) into both the buildroot path (`$GITHUB_WORKSPACE/$BUILDROOT/usr/local`) and the system path (`/usr/local`) [`main.yml:27-32`](.github/workflows/main.yml:27-32). `CFLAGS="-fPIC"` is passed to produce position-independent code suitable for linking into a shared library.

**macOS (macos-latest):**

- Installs `autoconf`, `automake`, `libtool`, `jq`, `pkg-config`, and `openssl` via Homebrew [`main.yml:35-36`](.github/workflows/main.yml:35-36).
- Copies `openssl`'s pkg-config files into `/usr/local/lib/pkgconfig/` so that `configure.ac` can find it via `pkg-config` [`main.yml:38-41`](.github/workflows/main.yml:38-41). This is required because Homebrew installs OpenSSL to a non-standard prefix on macOS.

Sources: [`.github/workflows/main.yml:21-46`](.github/workflows/main.yml:21-46)

---

### Step: Download Dependencies (`GIT_DEPENDENCIES`)

This step resolves and installs each library listed in `GIT_DEPENDENCIES`. The resolution algorithm is:

**Dependency resolution flow**

```mermaid
flowchart TD
    deplist["GIT_DEPENDENCIES\nlibfragmentzip,libfwkeyfetch,\nlibgeneral,libplist"]
    deplist --> split["Split on comma\nfor each dep d"]
    split --> qualify["If dep has no slash:\nprefix with github.repository_owner"]
    qualify --> api["GET api.github.com/repos/OWNER/REPO/releases/latest\n(Bearer token auth)"]
    api --> tag["jq .tag_name → strip quotes → tag string"]
    tag --> wget["wget github.com/OWNER/REPO/releases/download/TAG/BUILDROOT.zip"]
    wget --> unzip["unzip BUILDROOT.zip into depdir/BUILDROOT"]
    unzip --> next["Next dependency"]
    next --> copy["sudo cp -r depdir/BUILDROOT/* /\n(install into runner system)"]
```

Key behaviours:

- If a dependency name contains no `/`, it is assumed to belong to the same GitHub owner as `img4tool` (`${{ github.repository_owner }}`) [`main.yml:64-66`](.github/workflows/main.yml:64-66). All four current dependencies (`libfragmentzip`, `libfwkeyfetch`, `libgeneral`, `libplist`) fall into this category.
- Each dependency's pre-built artifact zip is expected to be named identically to `$BUILDROOT` (e.g., `buildroot_ubuntu-latest.zip`). This creates a chain: dependencies must themselves have been published by a compatible pipeline using the same naming convention.
- After all zips are extracted, the merged buildroot is copied into the runner's `/` filesystem, making headers and libraries available to the `configure` and `make` steps.

Sources: [`.github/workflows/main.yml:48-77`](.github/workflows/main.yml:48-77)

---

### Step: autogen

```
./autogen.sh --enable-static --disable-shared
```

Runs the Autotools bootstrap and configuration with static linking enforced [`main.yml:81`](.github/workflows/main.yml:81). This ensures the resulting binary embeds all library code rather than depending on system-installed shared libraries at runtime. For details on what `autogen.sh` does and what `configure.ac` checks, see [Autotools Build System](#5.1).

---

### Step: make — macOS Dynamic Library Rename Workaround

On macOS, even when `--disable-shared` and `--enable-static` are passed to `configure`, the linker will prefer `.dylib` over `.a` when both are present in the same directory. Because Homebrew installs OpenSSL (listed in `MAC_DYNAMIC_LIBS`) as a dynamic library, a workaround is applied:

**macOS static linking workaround sequence**

```mermaid
sequenceDiagram
    participant W as "Workflow step"
    participant B as "brew --prefix openssl"
    participant M as "make"
    W->>B: "find . -name *.dylib -exec mv {} {}.bak"
    Note over B: ".dylib files renamed to .dylib.bak"
    W->>M: "make -j || make"
    Note over M: "linker finds only .a, links statically"
    W->>B: "find . -name *.dylib.bak, strip .bak suffix, mv back"
    Note over B: ".dylib files restored"
```

The rename loop iterates over every library in `MAC_DYNAMIC_LIBS` (currently only `openssl`) [`main.yml:84-99`](.github/workflows/main.yml:84-99). After `make` completes, the `.dylib` files are restored so that any subsequent Homebrew or system tool invocations are unaffected.

On Linux, `make -j || make` is run directly without any workaround [`main.yml:101`](.github/workflows/main.yml:101). The fallback to serial `make` (without `-j`) handles rare parallel build race conditions.

Sources: [`.github/workflows/main.yml:83-102`](.github/workflows/main.yml:83-102)

---

### Step: make install and Artifact Upload

```
make DESTDIR=$GITHUB_WORKSPACE/$BUILDROOT install
```

Installs into the staged buildroot directory [`main.yml:104`](.github/workflows/main.yml:104). The `DESTDIR` mechanism (standard GNU Makefile convention) prepends the path to all install destinations, so headers land in `$BUILDROOT/usr/local/include/`, libraries in `$BUILDROOT/usr/local/lib/`, and the binary in `$BUILDROOT/usr/local/bin/`.

The entire `$BUILDROOT` directory is then uploaded as a named artifact [`main.yml:105-108`](.github/workflows/main.yml:105-108):

| Platform | Artifact name |
|----------|--------------|
| ubuntu-latest | `buildroot_ubuntu-latest` |
| macos-latest | `buildroot_macos-latest` |

These artifact names are what downstream consumers (including the `release` job and dependent projects' `GIT_DEPENDENCIES` steps) must request by name.

Sources: [`.github/workflows/main.yml:103-108`](.github/workflows/main.yml:103-108)

---

## Job: `release`

The `release` job runs on `ubuntu-latest`, declares `needs: build` (i.e., waits for both matrix legs to complete successfully), and only creates a GitHub Release when the push ref is `refs/heads/master`.

**Release job flow**

```mermaid
flowchart TD
    needsbuild["needs: build\n(both matrix legs must pass)"]
    needsbuild --> co["actions/checkout@v4\nfetch-depth: 0"]
    co --> dl_ubuntu["actions/download-artifact@v4\nbuildroot_ubuntu-latest"]
    co --> dl_macos["actions/download-artifact@v4\nbuildroot_macos-latest"]
    dl_ubuntu --> setenv["Set env vars from git\nBUILD_VERSION_NUM\nBUILD_VERSION_SHA\nBUILD_VERSION_STR\nCOMMIT_MSG"]
    dl_macos --> setenv
    setenv --> zip["zip -r buildroot_macos-latest.zip\nzip -r buildroot_ubuntu-latest.zip"]
    zip --> release["softprops/action-gh-release@v2\nif: github.ref == refs/heads/master"]
    release --> files["Attach:\nbuildroot_ubuntu-latest.zip\nbuildroot_macos-latest.zip"]
```

### Version String Computation

Version metadata is derived entirely from git commit history [`main.yml:128-132`](.github/workflows/main.yml:128-132):

| Variable | Command | Example |
|----------|---------|---------|
| `BUILD_VERSION_NUM` | `git rev-list --count HEAD` | `142` |
| `BUILD_VERSION_SHA` | `git rev-parse HEAD` | `a1b2c3d...` |
| `BUILD_VERSION_STR` | `NUM-SHA` concatenated | `142-a1b2c3d...` |
| `COMMIT_MSG` | `git log -1 --pretty=%B` | Last commit message body |

The computed values populate the GitHub Release fields:

| Release field | Value |
|--------------|-------|
| `tag_name` | `BUILD_VERSION_NUM` (integer commit count) |
| `name` | `Build BUILD_VERSION_STR` |
| `body` | `COMMIT_MSG` |
| `prerelease` | `false` |
| `draft` | `false` |

Sources: [`.github/workflows/main.yml:110-148`](.github/workflows/main.yml:110-148)

---

## Dependency Chain and Artifact Naming Convention

Because the `GIT_DEPENDENCIES` step downloads artifacts by the name `$BUILDROOT.zip` from each dependency's GitHub Releases page, the entire ecosystem of `tihmstar`-owned libraries (`libgeneral`, `libplist`, `libfwkeyfetch`, `libfragmentzip`) must follow the same artifact naming convention. This creates a reproducible, self-bootstrapping chain:

```mermaid
graph LR
    libgeneral["libgeneral\nbuildroot_ubuntu-latest.zip\nbuildroot_macos-latest.zip"]
    libplist["libplist\nbuildroot_ubuntu-latest.zip\nbuildroot_macos-latest.zip"]
    libfragmentzip["libfragmentzip\nbuildroot_ubuntu-latest.zip\nbuildroot_macos-latest.zip"]
    libfwkeyfetch["libfwkeyfetch\nbuildroot_ubuntu-latest.zip\nbuildroot_macos-latest.zip"]
    img4tool["img4tool\nbuildroot_ubuntu-latest.zip\nbuildroot_macos-latest.zip"]

    libgeneral --> libfwkeyfetch
    libgeneral --> img4tool
    libplist --> img4tool
    libfragmentzip --> libfwkeyfetch
    libfwkeyfetch --> img4tool
```

Each arrow indicates "is listed in `GIT_DEPENDENCIES` of". Projects that depend on `img4tool` can in turn list it in their own `GIT_DEPENDENCIES`.

Sources: [`.github/workflows/main.yml:14`](.github/workflows/main.yml:14), [`.github/workflows/main.yml:62-73`](.github/workflows/main.yml:62-73)

---

# Page: Xcode Project

# Xcode Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [img4tool.xcodeproj/project.pbxproj](img4tool.xcodeproj/project.pbxproj)

</details>



This page describes the Xcode project included in the repository for macOS-native development of `img4tool`. It covers which source files are compiled, which libraries are linked and embedded in the application bundle, and how the Debug and Release build configurations differ.

For the Autotools-based build (used on Linux and in CI), see [Autotools Build System](#5.1). For the GitHub Actions CI/CD pipeline that builds and packages the binary, see [CI/CD Pipeline](#5.2).

---

## Project File Location

The project is defined in a single file:

[img4tool.xcodeproj/project.pbxproj:1-394]()

The project targets a single native product — the `img4tool` command-line tool — with product type `com.apple.product-type.tool` [img4tool.xcodeproj/project.pbxproj:173]().

---

## Compiled Source Files

All four source files that make up `img4tool` are compiled directly in the Xcode project. There is no separate library target; everything is compiled and linked into a single executable.

**Sources build phase:** [img4tool.xcodeproj/project.pbxproj:207-217]()

| File | Language | Role |
|---|---|---|
| `img4tool/main.cpp` | C++ | CLI entry point |
| `img4tool/img4tool.cpp` | C++ | Core IMG4 logic |
| `img4tool/ASN1DERElement.cpp` | C++ | ASN.1 DER parser |
| `img4tool/lzssdec.c` | C | LZSS decompressor |

The following header files are also present in the Xcode source group but are not compiled directly (they are included by the `.cpp`/`.c` files above):

- `include/img4tool/ASN1DERElement.hpp`
- `include/img4tool/img4tool.hpp`
- `include/img4tool/img4tool.hpp.in`
- `img4tool/lzssdec.h`

Sources: [img4tool.xcodeproj/project.pbxproj:139-153](), [img4tool.xcodeproj/project.pbxproj:207-217]()

---

## Linked Libraries

**Diagram: Build Phase — Frameworks**

```mermaid
graph TD
    target["img4tool\n(PBXNativeTarget)"]

    target --> src["Sources Phase\nmain.cpp\nimg4tool.cpp\nASN1DERElement.cpp\nlzssdec.c"]
    target --> fw["Frameworks Phase\n(PBXFrameworksBuildPhase)"]
    target --> embed["Embed Libraries Phase\n(PBXCopyFilesBuildPhase)"]
    target --> copy["CopyFiles Phase\n/usr/share/man/man1/"]

    fw --> libgeneral["libgeneral.0.dylib\n/usr/local/lib"]
    fw --> libcrypto["libcrypto.3.dylib\n/usr/local/lib"]
    fw --> libplist["libplist-2.0.4.dylib\n/usr/local/lib"]
    fw --> libcompression["libcompression.tbd\nSDKROOT/usr/lib"]
    fw --> libfwkeyfetch["libfwkeyfetch.0.dylib\n/usr/local/lib"]

    embed --> libgeneral
    embed --> libcrypto
    embed --> libplist
    embed --> libfwkeyfetch
```

Sources: [img4tool.xcodeproj/project.pbxproj:82-93](), [img4tool.xcodeproj/project.pbxproj:26-48]()

### Active Linked Libraries

The following libraries are actively referenced in the Frameworks build phase:

| Library | Resolved Path | Provides |
|---|---|---|
| `libgeneral.0.dylib` | `/usr/local/lib/libgeneral.0.dylib` | Memory, error macros, file I/O |
| `libcrypto.3.dylib` | `/usr/local/lib/libcrypto.3.dylib` | AES decryption, SHA hashing (OpenSSL) |
| `libplist-2.0.4.dylib` | `/usr/local/lib/libplist-2.0.4.dylib` | BuildManifest/SHSH plist I/O |
| `libcompression.tbd` | `$(SDKROOT)/usr/lib/libcompression.tbd` | bvx2/LZFSE decompression (system) |
| `libfwkeyfetch.0.dylib` | `/usr/local/lib/libfwkeyfetch.0.dylib` | Automatic KBAG key/IV lookup |

`libcompression.tbd` is a stub that resolves against the macOS system library at runtime. It is **not** embedded in the product. The remaining four dynamic libraries are embedded (see next section).

Sources: [img4tool.xcodeproj/project.pbxproj:51-78](), [img4tool.xcodeproj/project.pbxproj:82-93]()

### Embedded Libraries

Four of the five linked libraries are embedded into the application bundle at the "Embed Libraries" build phase, all with the `CodeSignOnCopy` attribute:

[img4tool.xcodeproj/project.pbxproj:26-39]()

| Library | Embedded | CodeSignOnCopy |
|---|---|---|
| `libgeneral.0.dylib` | Yes | Yes |
| `libcrypto.3.dylib` | Yes | Yes |
| `libplist-2.0.4.dylib` | Yes | Yes |
| `libfwkeyfetch.0.dylib` | Yes | Yes |
| `libcompression.tbd` | **No** | N/A (system library) |

### Historical Library References

The Frameworks group in the project contains several file references for older versions of OpenSSL and libplist that are **not** part of any active build phase. These were used during development with different local Homebrew/Cellar installations and remain in the project as reference entries:

- Multiple versions of `libcrypto.1.0.0.dylib`, `libcrypto.1.1.dylib`
- `libssl.1.0.0.dylib`, `libssl.1.1.dylib`
- `libplist.3.dylib`, `libplist-2.0.3.dylib`

Sources: [img4tool.xcodeproj/project.pbxproj:97-121]()

---

## Build Configurations

The project defines two configuration levels: **project-level** (shared baseline settings) and **target-level** (per-target overrides for `img4tool`).

### Project-Level Settings

Both Debug and Release share the same language standard settings:

| Setting | Value |
|---|---|
| `CLANG_CXX_LANGUAGE_STANDARD` | `gnu++14` |
| `GCC_C_LANGUAGE_STANDARD` | `gnu11` |
| `CLANG_CXX_LIBRARY` | `libc++` |
| `MACOSX_DEPLOYMENT_TARGET` | `10.13` |
| `SDKROOT` | `macosx` |
| `CODE_SIGN_IDENTITY` | `-` (ad-hoc) |

The two project-level configurations differ in optimizer and debug info settings:

| Setting | Debug | Release |
|---|---|---|
| `GCC_OPTIMIZATION_LEVEL` | `0` | *(default, not set)* |
| `DEBUG_INFORMATION_FORMAT` | `dwarf` | `dwarf-with-dsym` |
| `ONLY_ACTIVE_ARCH` | `YES` | *(not set)* |
| `ENABLE_TESTABILITY` | `YES` | *(not set)* |
| `ENABLE_NS_ASSERTIONS` | *(not set)* | `NO` |

Sources: [img4tool.xcodeproj/project.pbxproj:221-331]()

### Target-Level Settings

**Diagram: Preprocessor Definitions per Configuration**

```mermaid
graph LR
    debug["Debug\n(879896B1)"]
    release["Release\n(879896B2)"]

    debug --> d1["DEBUG=1"]
    debug --> d2["HAVE_PLIST=1"]
    debug --> d3["HAVE_CRYPTO=1"]
    debug --> d4["HAVE_OPENSSL=1"]
    debug --> d5["HAVE_LIBCOMPRESSION=1"]
    debug --> d6["XCODE"]
    debug --> d7["HAVE_LIBFWKEYFETCH=1"]

    release --> r1["GCC_PREPROCESSOR_DEFINITIONS\n(empty string)"]
```

Sources: [img4tool.xcodeproj/project.pbxproj:332-369]()

The target-level configurations also share header and library search paths:

| Setting | Value |
|---|---|
| `HEADER_SEARCH_PATHS` | `$(SRCROOT)/include`, `$(SRCROOT)/include/img4tool`, `/usr/local/include` |
| `LIBRARY_SEARCH_PATHS` | `/usr/local/lib` |
| `CODE_SIGN_STYLE` | `Automatic` |

The `XCODE` preprocessor macro defined in the Debug target configuration is used to detect Xcode builds at compile time if needed, in addition to the feature-detection macros (`HAVE_PLIST`, `HAVE_CRYPTO`, etc.) that mirror those produced by `configure.ac` in the Autotools build.

In the Release configuration, `GCC_PREPROCESSOR_DEFINITIONS` is explicitly set to an empty string [img4tool.xcodeproj/project.pbxproj:359](), which means none of the optional feature macros (`HAVE_PLIST`, `HAVE_CRYPTO`, `HAVE_OPENSSL`, `HAVE_LIBCOMPRESSION`, `HAVE_LIBFWKEYFETCH`) are defined at the preprocessor level. Code paths guarded by those macros are therefore excluded from a Release Xcode build unless the settings are manually modified.

Sources: [img4tool.xcodeproj/project.pbxproj:332-369]()

---

## Project Structure Summary

**Diagram: Source Files and Libraries → Product**

```mermaid
flowchart TD
    subgraph sources["Sources Build Phase"]
        main_cpp["img4tool/main.cpp"]
        img4tool_cpp["img4tool/img4tool.cpp"]
        asn1_cpp["img4tool/ASN1DERElement.cpp"]
        lzssdec_c["img4tool/lzssdec.c"]
    end

    subgraph frameworks["Frameworks Build Phase"]
        libgeneral_dylib["libgeneral.0.dylib"]
        libcrypto_dylib["libcrypto.3.dylib"]
        libplist_dylib["libplist-2.0.4.dylib"]
        libcompression_tbd["libcompression.tbd"]
        libfwkeyfetch_dylib["libfwkeyfetch.0.dylib"]
    end

    subgraph embed["Embed Libraries Phase"]
        e_libgeneral["libgeneral.0.dylib\n+ CodeSignOnCopy"]
        e_libcrypto["libcrypto.3.dylib\n+ CodeSignOnCopy"]
        e_libplist["libplist-2.0.4.dylib\n+ CodeSignOnCopy"]
        e_libfwkeyfetch["libfwkeyfetch.0.dylib\n+ CodeSignOnCopy"]
    end

    sources --> product["img4tool\n(compiled.mach-o.executable)"]
    frameworks --> product
    embed --> product
```

Sources: [img4tool.xcodeproj/project.pbxproj:156-174](), [img4tool.xcodeproj/project.pbxproj:207-217](), [img4tool.xcodeproj/project.pbxproj:82-93](), [img4tool.xcodeproj/project.pbxproj:26-39]()

---

## Compatibility Notes

- The project format targets **Xcode 9.3** compatibility (`compatibilityVersion = "Xcode 9.3"`) and was last verified with Xcode 10.1 (`LastUpgradeCheck = 1010`). [img4tool.xcodeproj/project.pbxproj:178-191]()
- The minimum macOS deployment target is **10.13** (High Sierra) for both configurations. [img4tool.xcodeproj/project.pbxproj:272]()
- All external `.dylib` files are expected at `/usr/local/lib/`, which is the default Homebrew prefix on Intel Macs. On Apple Silicon Macs, Homebrew installs to `/opt/homebrew/lib/`; the library search path setting would need to be updated accordingly, or the libraries symlinked.