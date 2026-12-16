<!-- source: DeepWiki mcp.deepwiki.com · repo tihmstar/img4tool · page 3 Library Reference · fetched 2026-11-16 -->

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

