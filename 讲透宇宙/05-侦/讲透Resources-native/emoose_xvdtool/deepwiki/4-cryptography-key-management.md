<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 4 Cryptography & Key Management · fetched 2026-11-16 -->

# Cryptography & Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/AesXtsTests.cs](LibXboxOne.Tests/AesXtsTests.cs)
- [LibXboxOne.Tests/Resources/DataBlobs/xts_cipher.bin](LibXboxOne.Tests/Resources/DataBlobs/xts_cipher.bin)
- [LibXboxOne.Tests/Resources/DataBlobs/xts_plain.bin](LibXboxOne.Tests/Resources/DataBlobs/xts_plain.bin)
- [LibXboxOne/Crypto/AesXts.cs](LibXboxOne/Crypto/AesXts.cs)
- [LibXboxOne/Keys/DurangoKeys.cs](LibXboxOne/Keys/DurangoKeys.cs)
- [LibXboxOne/Keys/KeyEntry.cs](LibXboxOne/Keys/KeyEntry.cs)

</details>



## Purpose & Scope

The `LibXboxOne` cryptography and key management subsystem handles the cryptographic operations, key stores, signature verification, and certificate parsing required to validate, decrypt, and modify Xbox One (Durango) containers, XVD images, and system packages. This page provides a high-level overview of cryptographic primitives (such as AES-XTS block transformations) and Durango key handling, linking to child pages for specialized implementations.

For full implementation details, see the child pages:
- [Durango Key Store](#4.1) — Covers `DurangoKeys`, `DurangoKeyEntry`, `KeyType`, recursive key loading, and default test/red keys [LibXboxOne/Keys/DurangoKeys.cs:1-169]().
- [RSA Signing & BCrypt Blob Import](#4.2) — Covers BouncyCastle-based header signature verification/resigning and `BCryptRsaImport` formats.
- [Certificates](#4.3) — Covers `PspConsoleCert`, `BootCapability`, and `BootCapabilityCert` parsing.

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:1-169]()`, `[LibXboxOne/Keys/KeyEntry.cs:1-56]()`

---

## Cryptographic Architecture & Primitives

The core cryptographic pipeline utilizes symmetric block ciphers for data encryption/decryption and asymmetric primitives for container verification. The library implements AES-XTS (Xor-Ciphertext-Stealing) via `AesXtsTransform` to secure XVD volume data units [LibXboxOne/Crypto/AesXts.cs:7-105]().

```mermaid
graph TD
    sub:CryptoSpace["LibXboxOne Cryptography Space"]
        AesXts["AesXtsTransform<br/>LibXboxOne/Crypto/AesXts.cs"] --> SymAlg["SymmetricAlgorithm / Aes<br/>ECB Mode"]
        AesXts --> Tweak["MultiplyTweak()<br/>Data Unit Tweak Handling"]
        DurangoKeys["DurangoKeys<br/>LibXboxOne/Keys/DurangoKeys.cs"] --> KeyEntry["DurangoKeyEntry<br/>LibXboxOne/Keys/KeyEntry.cs"]
        DurangoKeys --> CikStore["CikStorage / OdkStorage / SignkeyStorage"]
        KeyEntry --> IKeyKey["IKeyEntry Interface"]
    end

    Sources: "LibXboxOne/Crypto/AesXts.cs:7-105, LibXboxOne/Keys/DurangoKeys.cs:1-48, LibXboxOne/Keys/KeyEntry.cs:1-16"
```

### AES-XTS Transformations

Volume data within XVD files is encrypted using AES-XTS with separate data and tweak AES keys [LibXboxOne/Crypto/AesXts.cs:15-36](). The `AesXtsTransform` class manages ECB-mode AES instances to process fixed-size data units:

- **Tweak Construction:** The data unit number is embedded into the tweak buffer (`BitConverter.GetBytes(dataUnit)`) and processed through the tweak encryptor [LibXboxOne/Crypto/AesXts.cs:63-67]().
- **Galois Field Multiplication:** `MultiplyTweak` propagates carry bits across the 16-byte tweak vector, applying the primitive polynomial constant `0x87` when overflow occurs [LibXboxOne/Crypto/AesXts.cs:38-56]().
- **Data Unit Transformation:** `TransformDataUnit` applies the input tweak, performs the AES data block transformation (`_dataTransform.TransformBlock`), and re-applies the output tweak across all blocks in the data unit [LibXboxOne/Crypto/AesXts.cs:58-97]().

Sources: `[LibXboxOne/Crypto/AesXts.cs:7-105]()`, `[LibXboxOne.Tests/AesXtsTests.cs:25-93]()`

---

## Durango Key Store Overview

The Durango key management system centralizes known cryptographic keys used across Xbox One containers, including Content Integrity Keys (CIKs), Online Disk Keys (ODKs), and XVD signing private/public keys [LibXboxOne/Keys/DurangoKeys.cs:8-28](). 

Key entries are wrapped by the `DurangoKeyEntry` class, which implements `IKeyEntry` to track key sizes, SHA-256 hashes, and raw key material [LibXboxOne/Keys/KeyEntry.cs:5-56]().

```mermaid
graph TD
    sub:KeySpace["Key Management Code Space"]
        DK["DurangoKeys<br/>LibXboxOne/Keys/DurangoKeys.cs"] -->|Maintains| SS["SignkeyStorage"]
        DK -->|Maintains| OS["OdkStorage"]
        DK -->|Maintains| CS["CikStorage"]
        CS -->|Stores| KE["DurangoKeyEntry<br/>LibXboxOne/Keys/KeyEntry.cs"]
        KE -->|Implements| IKE["IKeyEntry<br/>LibXboxOne/Keys/KeyEntry.cs"]
    end

    Sources: "LibXboxOne/Keys/DurangoKeys.cs:8-28, LibXboxOne/Keys/KeyEntry.cs:5-56"
```

For details on recursive key loading logic, test CIKs (such as `TestCIK` with GUID `33EC8436-5A0E-4F0D-B1CE-3F29C3955039`), and red private key defaults, see [Durango Key Store](#4.1).

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:8-48](), [LibXboxOne/Keys/KeyEntry.cs:5-56]()`

---

## RSA Signing & BCrypt Blob Import

Image headers and manifests rely on RSA signatures to establish chain of trust. `LibXboxOne` integrates BouncyCastle primitives to verify and generate signatures, handling low-level RSA public/private key representations as well as `BCryptRsaImport` binary blob structures.

For details on BouncyCastle signature verification routines, header resigning workflows, and BCrypt blob parsing, see [RSA Signing & BCrypt Blob Import](#4.2).

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:13-18]()`

---

## Certificates

Xbox One console and boot certificates—such as `PspConsoleCert`, `BootCapability`, and `BootCapabilityCert`—define execution permissions and console ownership boundaries. These binary structures are parsed during container validation and inspection CLIs.

For details on certificate binary layouts, parsing routines, and console capability printing, see [Certificates](#4.3).

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:1-169]()`

---

