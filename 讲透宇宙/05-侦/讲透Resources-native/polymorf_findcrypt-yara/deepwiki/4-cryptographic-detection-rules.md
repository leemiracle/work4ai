<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 4 Cryptographic Detection Rules · fetched 2026-11-16 -->

# Cryptographic Detection Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.rules](findcrypt3.rules)

</details>



This document provides a comprehensive technical reference for the YARA-based cryptographic detection rules that form the core intelligence of the findcrypt-yara plugin. These rules enable automated identification of cryptographic implementations, constants, and library usage patterns within binary executables during reverse engineering analysis.

The detection rules are organized into distinct categories covering mathematical primitives, algorithm constants, library-specific implementations, and platform APIs. For information about how these rules integrate with the IDA Pro plugin architecture, see [Core Plugin Architecture](#3). For guidance on creating custom detection rules, see [Custom Rule Development](#5.2).

## Rule Categories and Organization

The detection system categorizes cryptographic patterns into five primary domains, each targeting different aspects of cryptographic implementation discovery:

```mermaid
graph TB
    A["findcrypt3.rules"] --> B["Mathematical Primitives"]
    A --> C["Algorithm Constants"]
    A --> D["Library Implementations"]
    A --> E["Platform APIs"]
    A --> F["Advanced Patterns"]
    
    B --> B1["Big_Numbers0-5"]
    B --> B2["Prime_Constants_char/long"]
    B --> B3["CRC32/16_table"]
    
    C --> C1["MD5_Constants"]
    C --> C2["SHA1/256/512_Constants"]
    C --> C3["RijnDael_AES_*"]
    C --> C4["BLOWFISH_Constants"]
    C --> C5["TEA_DELTA/SUM"]
    
    D --> D1["Miracl_*"]
    D --> D2["CryptoPP_*"]
    D --> D3["FGint_*"]
    D --> D4["OpenSSL_*"]
    D --> D5["BigDig_*"]
    
    E --> E1["Advapi_Hash_API"]
    E --> E2["Crypt32_*"]
    E --> E3["Delphi_*"]
    E --> E4["VC6/8_Random"]
    
    F --> F1["Sosemanuk"]
    F --> F2["salsa20"]
    F --> F3["BASE64_table"]
```

Sources: [findcrypt3.rules:1-1574]()

## Detection Techniques and Patterns

The rule engine employs four distinct pattern matching techniques to identify cryptographic implementations across different abstraction levels:

```mermaid
graph LR
    A["Detection Techniques"] --> B["Byte Patterns"]
    A --> C["String Patterns"]
    A --> D["Assembly Patterns"]
    A --> E["Regex Patterns"]
    
    B --> B1["{ 67 45 23 01 }"]
    B --> B2["{ A5 63 63 C6 84 7C 7C F8 }"]
    
    C --> C1["advapi32.dll"]
    C --> C2["CryptCreateHash"]
    
    D --> D1["53 56 33 C9 8B DA 4B"]
    D --> D2["55 8B EC 83 C4 E8"]
    
    E --> E1["/[0-9a-fA-F]{32}/"]
    E --> E2["/[0-9a-fA-F]{64}/"]
```

| Technique | Target | Examples | Rule Count |
|-----------|--------|----------|------------|
| Byte Patterns | Binary Constants | MD5 init values, AES S-boxes | 89 |
| String Patterns | API Names | `CryptCreateHash`, `MD5Init` | 23 |
| Assembly Patterns | Function Implementations | Hash computations, modular exponentiation | 45 |
| Regex Patterns | Hex Strings | Large numbers, Base64 tables | 6 |

Sources: [findcrypt3.rules:5-75](), [findcrypt3.rules:100-124](), [findcrypt3.rules:459-951](), [findcrypt3.rules:1259-1284]()

## Mathematical Primitives Detection

The mathematical primitives detection layer identifies low-level cryptographic building blocks commonly used across multiple algorithms and implementations.

### Big Number Detection

The `Big_Numbers0` through `Big_Numbers5` rules detect hexadecimal strings of varying lengths that typically represent large integer constants:

```mermaid
graph TD
    A["Big Number Rules"] --> B["Big_Numbers0<br/>20 hex chars"]
    A --> C["Big_Numbers1<br/>32 hex chars"] 
    A --> D["Big_Numbers2<br/>48 hex chars"]
    A --> E["Big_Numbers3<br/>64 hex chars"]
    A --> F["Big_Numbers4<br/>128 hex chars"]
    A --> G["Big_Numbers5<br/>256 hex chars"]
    
    B --> H["/[0-9a-fA-F]{20}/ fullword ascii"]
    C --> I["/[0-9a-fA-F]{32}/ fullword wide ascii"]
    E --> J["/[0-9a-fA-F]{64}/ fullword wide ascii"]
```

### Prime Number Constants

Two complementary rules detect prime number sequences stored in different data formats:

- `Prime_Constants_char`: Detects byte-packed prime sequences [findcrypt3.rules:82-84]()
- `Prime_Constants_long`: Detects 32-bit little-endian prime arrays [findcrypt3.rules:94-95]()

### CRC Implementation Patterns

Multiple CRC variants are detected through their characteristic polynomials and lookup tables:

| Rule Name | Pattern | Purpose |
|-----------|---------|---------|
| `CRC32_poly_Constant` | `{ 2083B8ED }` | Standard CRC32 polynomial |
| `CRC32c_poly_Constant` | `{ 783BF682 }` | Castagnoli CRC32 variant |
| `CRC32_table` | `{ 00000000 77073096 EE0E612C ... }` | Precomputed lookup table |
| `CRC32_table_lookup` | Assembly pattern | Table-based CRC computation |

Sources: [findcrypt3.rules:77-196]()

## Algorithm Constant Patterns

This category encompasses the initialization vectors, round constants, and S-box values that uniquely identify specific cryptographic algorithms.

### Hash Algorithm Constants

Each major hash algorithm family is detected through its distinctive initialization constants:

```mermaid
graph TB
    A["Hash Constants"] --> B["MD5_Constants"]
    A --> C["SHA1_Constants"] 
    A --> D["SHA256_Constants"]
    A --> E["SHA512_Constants"]
    A --> F["RIPEMD160_Constants"]
    
    B --> B1["{ 67452301 }<br/>{ efcdab89 }<br/>{ 98badcfe }<br/>{ 10325476 }"]
    C --> C1["{ 67452301 }<br/>{ EFCDAB89 }<br/>{ C3D2E1F0 }"]
    D --> D1["{ 6A09E667 }<br/>{ BB67AE85 }<br/>Little/Big Endian"]
```

The `MD5_Constants` rule requires 5 of 10 possible constants for positive identification, reducing false positives while maintaining detection reliability [findcrypt3.rules:262-283]().

### Symmetric Cipher Detection

Symmetric encryption algorithms are identified through their characteristic S-boxes and round constants:

**AES/Rijndael Detection:**
- `RijnDael_AES`: Forward S-box detection [findcrypt3.rules:1054-1057]()
- `RijnDael_AES_CHAR`: Complete S-box byte sequence [findcrypt3.rules:1065-1068]()
- `RijnDael_AES_CHAR_inv`: Inverse S-box pattern [findcrypt3.rules:1077-1080]()
- `RijnDael_AES_RCON`: Round constants array [findcrypt3.rules:1110-1113]()

**Blowfish Constants:**
The `BLOWFISH_Constants` rule detects P-array initialization values, requiring 6 of 12 constants for identification [findcrypt3.rules:239-260]().

**TEA Variants:**
Multiple TEA (Tiny Encryption Algorithm) implementations are detected through their delta constants:
- `TEA_DELTA`: `{ B9 79 37 9E }` and `{ 47 86 C8 61 }` [findcrypt3.rules:1499-1509]()
- `TEAN`: `{ 2037EFC6 }` [findcrypt3.rules:411-420]()

Sources: [findcrypt3.rules:239-435](), [findcrypt3.rules:1048-1113](), [findcrypt3.rules:1487-1521]()

## Cryptographic Library Detection

Library detection rules target the implementation patterns and function signatures of major cryptographic libraries, enabling identification of specific library usage even in statically linked binaries.

### Miracl Library Detection

The Miracl library rules detect big integer arithmetic implementations through assembly patterns:

```mermaid
graph TD
    A["Miracl Functions"] --> B["mirvar<br/>Variable Creation"]
    A --> C["powmod<br/>Modular Exponentiation"]
    A --> D["crt<br/>Chinese Remainder Theorem"]
    A --> E["mirsys_init<br/>System Initialization"]
    
    B --> B1["{ 56 57 E8 ?? ?? ?? ?? 8B F0 8B 86 18 02 00 00 }"]
    C --> C1["{ 53 55 56 57 E8 ?? ?? ?? ?? 8B F0 8B 86 18 02 00 00 }"]
    D --> D1["{ 51 56 57 E8 ?? ?? ?? ?? 8B 74 24 10 8B F8 }"]
```

### Crypto++ Library Patterns

Crypto++ detection focuses on template-based integer arithmetic operations:

- `CryptoPP_a_exp_b_mod_c`: Modular exponentiation templates [findcrypt3.rules:479-489]()
- `CryptoPP_modulo`: Modular reduction implementations [findcrypt3.rules:491-502]()
- `CryptoPP_Integer_constructor`: Big integer initialization [findcrypt3.rules:1035-1046]()

### FGint Library Comprehensive Detection

The FGint library has extensive coverage with rules for RSA, DSA, and ECC operations:

| Function Category | Rules | Purpose |
|------------------|-------|---------|
| RSA Operations | `FGint_RSAEncrypt`, `FGint_RsaDecrypt`, `FGint_RSAVerify` | Public key cryptography |
| DSA Operations | `FGint_DSASign`, `FGint_DSAVerify`, `FGint_DSAPrimeSearch` | Digital signature algorithm |
| ECC Operations | `FGint_ECAddPoints`, `FGint_ECPointKMultiple` | Elliptic curve cryptography |
| Utility Functions | `FGint_Base10StringToGInt`, `FGint_ConvertHexStringToBase256String` | Number conversion |

### OpenSSL BN (Big Number) Operations

OpenSSL detection targets the BN (Big Number) library functions:

- `OpenSSL_BN_mod_exp_mont`: Montgomery modular exponentiation [findcrypt3.rules:821-829]()
- `OpenSSL_BN_mod_exp2_mont`: Dual-base modular exponentiation [findcrypt3.rules:811-819]()
- `OpenSSL_DSA`: DSA method structure detection [findcrypt3.rules:861-879]()

Sources: [findcrypt3.rules:459-951](), [findcrypt3.rules:1115-1235]()

## Platform and API Detection

Platform-specific detection rules identify the usage of operating system cryptographic APIs and compiler-specific implementations.

### Windows Cryptographic APIs

Windows crypto API detection combines DLL names with function imports:

```mermaid
graph LR
    A["Windows Crypto APIs"] --> B["advapi32.dll"]
    A --> C["crypt32.dll"]
    
    B --> B1["CryptCreateHash"]
    B --> B2["CryptHashData"] 
    B --> B3["CryptAcquireContext"]
    
    C --> C1["CryptBinaryToStringA"]
    
    D["Advapi_Hash_API"] --> E["$advapi32 and ($CryptCreateHash and $CryptHashData and $CryptAcquireContext)"]
```

### Delphi Runtime Library

Delphi-specific cryptographic functions are detected through their characteristic assembly patterns:

- `Delphi_Random`: Delphi random number generator [findcrypt3.rules:1271-1283]()
- `DCP_RIJNDAEL_Init`: DCP (Delphi Cryptography Package) AES initialization [findcrypt3.rules:1418-1427]()
- `DCP_BLOWFISH_Init`: DCP Blowfish setup [findcrypt3.rules:1440-1449]()

### Visual C++ Runtime Detection

Compiler-specific random number generators are identified:

- `VC6_Random`: Visual C++ 6.0 `rand()` implementation [findcrypt3.rules:1395-1404]()
- `VC8_Random`: Visual C++ 2005 `rand()` implementation [findcrypt3.rules:1406-1416]()

Sources: [findcrypt3.rules:100-124](), [findcrypt3.rules:1271-1485]()

## Advanced Detection Patterns

### Stream Cipher Detection

**Sosemanuk Stream Cipher:**
The `Sosemanuk` rule detects multiplication tables in both big-endian and little-endian formats, using large 1000+ byte patterns with wildcards [findcrypt3.rules:1534-1562]().

**Salsa20/ChaCha20:**
The `salsa20` rule identifies the characteristic constant string "expand 32-byte k" used in these stream ciphers [findcrypt3.rules:1564-1573]().

### Encoding and Utility Detection

**Base64 Implementation:**
The `BASE64_table` rule detects the standard Base64 alphabet as a consecutive byte sequence [findcrypt3.rules:1259-1269]().

**Well512 Random Number Generator:**
The `WellRNG512` rule identifies constants specific to the Well512 pseudorandom number generator [findcrypt3.rules:1522-1532]().

Sources: [findcrypt3.rules:1259-1574]()

---

