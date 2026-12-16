<!-- source: DeepWiki mcp.deepwiki.com · repo tihmstar/img4tool · page 1 Overview · fetched 2026-11-16 -->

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

