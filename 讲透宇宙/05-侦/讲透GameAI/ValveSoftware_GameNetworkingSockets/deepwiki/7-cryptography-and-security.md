<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 7 Cryptography and Security · fetched 2026-11-12 -->

# Cryptography and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/Findsodium.cmake
- src/common/crypto.cpp
- src/common/crypto.h
- src/common/crypto_25519.h
- src/common/crypto_25519_donna.cpp
- src/common/crypto_25519_libsodium.cpp
- src/common/crypto_25519_openssl.cpp
- src/common/crypto_bcrypt.cpp
- src/common/crypto_digest_opensslevp.cpp
- src/common/crypto_libsodium.cpp
- src/common/crypto_openssl.cpp
- src/common/crypto_sha1_wpa.cpp
- src/common/crypto_symmetric_opensslevp.cpp
- src/common/keypair.cpp
- src/common/keypair.h
- src/common/opensslwrapper.cpp
- src/common/steamnetworkingsockets_messages_certs.proto
- src/external/ed25519-donna/ed25519-hash-bcrypt.h
- src/external/ed25519-donna/ed25519-hash-openssl.h
- src/external/ed25519-donna/ed25519-hash-ref.h
- src/external/ed25519-donna/ed25519-hash.h
- src/public/tier0/basetypes.h
- src/public/vstdlib/strtools.h
- src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_certs.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_certstore.h
- src/vstdlib/strtools.cpp
- tests/test_crypto.cpp

</details>



## Purpose and Scope

This document describes the cryptographic and security components of the GameNetworkingSockets library. It covers the library's approach to key management, digital signatures, encryption, and certificates. These systems are essential for establishing secure connections between clients and servers, authenticating messages, and encrypting network traffic.

For information on connection establishment and security protocols, see [Connection Management (2.2)](). For P2P networking security specifics, see [P2P Networking (4)]().

## Overview

GameNetworkingSockets uses industry-standard cryptographic primitives to secure network communications. The library implements a comprehensive security model with:

1.  **Key Management** - Ed25519 and Curve25519 key pairs for authentication and key exchange.
2.  **Certificate System** - Signed certificates for identity verification and authorization scoping.
3.  **Symmetric Encryption** - AES-GCM for encrypted communications.
4.  **Pluggable Backends** - Support for OpenSSL, libsodium, and Windows BCrypt.

```mermaid
flowchart TD
    subgraph "Security Infrastructure"
        KeySystem["Key Management System"]
        CertSystem["CertStore / CertTool"]
        EncSystem["AES-GCM Encryption"]
        AuthSystem["Ed25519 Signatures"]
    end
    
    subgraph "Cryptographic Operations"
        KeyGen["Key Generation"]
        SigGen["Signature Generation"]
        SigVer["Signature Verification"]
        KeyExch["X25519 Key Exchange"]
        SymEnc["Symmetric Encryption"]
        SymDec["Symmetric Decryption"]
    end
    
    KeySystem --> KeyGen
    KeySystem --> SigGen
    KeySystem --> SigVer
    KeySystem --> KeyExch
    
    CertSystem --> KeySystem
    
    EncSystem --> SymEnc
    EncSystem --> SymDec
    EncSystem --> KeyExch
    
    AuthSystem --> SigGen
    AuthSystem --> SigVer
    
    Connection["CSteamNetworkConnectionBase"]
    Connection --> CertSystem
    Connection --> EncSystem
    Connection --> AuthSystem
```

Sources: [src/common/keypair.h:19-35](), [src/common/crypto.h:22-61](), [src/steamnetworkingsockets/steamnetworkingsockets_certstore.h:12-25]()

## Key Management System

### Key Types

GameNetworkingSockets supports multiple cryptographic key types defined in the `ECryptoKeyType` enumeration. Ed25519 is preferred for performance and resistance to side-channel attacks [src/common/keypair.h:19-25]().

```mermaid
classDiagram
    class ECryptoKeyType {
        <<enumeration>>
        k_ECryptoKeyTypeRSAPublic
        k_ECryptoKeyTypeSigningPublic (Ed25519)
        k_ECryptoKeyTypeSigningPrivate (Ed25519)
        k_ECryptoKeyTypeKeyExchangePublic (X25519)
        k_ECryptoKeyTypeKeyExchangePrivate (X25519)
    }
    
    class CCryptoKeyBase {
        <<abstract>>
        +IsValid() bool
        +Wipe()
        +GetRawData(pData) uint32
        +SetRawDataAndWipeInput(pData, cbData) bool
    }
    
    class CEC25519KeyBase {
        #m_evp_pkey (OpenSSL)
        #m_pData (Donna/Sodium)
    }
    
    CCryptoKeyBase <|-- CCryptoKeyBase_RawBuffer
    CCryptoKeyBase_RawBuffer <|-- CEC25519KeyBase
    CEC25519KeyBase <|-- CECSigningPublicKey
    CEC25519KeyBase <|-- CECKeyExchangePrivateKey
```

Sources: [src/common/keypair.h:26-35](), [src/common/keypair.h:115-146]()

### Key Classes and Implementations

The library abstracts the underlying crypto provider using specific key classes:
*   `CECSigningPublicKey` / `CECSigningPrivateKey`: Used for Ed25519 digital signatures [src/common/keypair.h:157-158]().
*   `CECKeyExchangePublicKey` / `CECKeyExchangePrivateKey`: Used for Curve25519 (X25519) Diffie-Hellman key exchange [src/common/keypair.h:155-156]().

The implementation varies based on the selected backend:
*   **OpenSSL**: Uses `EVP_PKEY` handles and `EVP_PKEY_new_raw_private_key` [src/common/crypto_25519_openssl.cpp:84-116]().
*   **Donna**: Uses raw buffers and calls `curve25519_donna` or `ed25519_sign` [src/common/crypto_25519_donna.cpp:144-170]().
*   **libsodium**: Uses `crypto_aead_aes256gcm_beforenm` for pre-calculating shared keys [src/common/crypto_libsodium.cpp:60-65]().

Sources: [src/common/crypto_25519_openssl.cpp:27-70](), [src/common/crypto_25519_donna.cpp:133-156]()

## Certificate System

The certificate system binds an identity (e.g., SteamID) to a public key and is used during the cryptographic handshake.

### CertStore and Trust

The `CertStore` manages a cache of certificates and their trust status. Trust levels are defined in `ETrust`:
*   `k_ETrust_Trusted`: Explicitly trusted (e.g., via a CA) [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:133]().
*   `k_ETrust_Hardcoded`: Root CA keys compiled into the library [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:134]().
*   `k_ETrust_Revoked`: Specifically blacklisted keys [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:129]().

### Certificate Scoping

Certificates can be restricted using `CertAuthScope` [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:148]():
*   **AppIDs**: Restricts the certificate to specific games [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:210-218]().
*   **POPs**: Restricts usage to specific data centers (Points of Presence) [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:201-209]().
*   **Expiry**: All certificates must have an expiry timestamp [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:194-199]().

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:141-229](), [src/steamnetworkingsockets/steamnetworkingsockets_certs.cpp:173-185]()

## Symmetric Encryption

The library uses AES-256-GCM for authenticated encryption of all data packets.

### AES-GCM Contexts

Encryption is handled through context classes to avoid re-initializing keys for every packet:
*   `AES_GCM_EncryptContext`: Used for outbound traffic [src/common/crypto.h:74-91]().
*   `AES_GCM_DecryptContext`: Used for inbound traffic [src/common/crypto.h:94-111]().

| Feature | Requirement | Code Reference |
| :--- | :--- | :--- |
| **Key Size** | 256-bit (32 bytes) | [src/common/crypto_libsodium.cpp:45-49]() |
| **IV/Nonce** | 96-bit (12 bytes) | [src/common/crypto_libsodium.cpp:50-54]() |
| **Auth Tag** | 128-bit (16 bytes) | [src/common/crypto_libsodium.cpp:67-68]() |

### Pluggable Backends

| Backend | Implementation File | Details |
| :--- | :--- | :--- |
| **OpenSSL** | `crypto_symmetric_opensslevp.cpp` | Uses `EVP_CIPHER_CTX` [src/common/crypto_openssl.cpp:20-40]() |
| **libsodium** | `crypto_libsodium.cpp` | Requires hardware AES (CLMUL) [src/common/crypto_libsodium.cpp:35-44]() |
| **BCrypt** | `crypto_bcrypt.cpp` | Windows-native `BCRYPT_AES_ALGORITHM` [src/common/crypto_bcrypt.cpp:141-150]() |

Sources: [src/common/crypto.h:65-71](), [src/common/crypto_bcrypt.cpp:172-197](), [src/common/crypto_libsodium.cpp:89-106]()

## Digital Signatures and Key Exchange

### Ed25519 Signatures
Used to verify the authenticity of certificates and handshake messages. `CECSigningPrivateKey::GenerateSignature` produces a 64-byte signature [src/common/keypair.h:16-17]().

### X25519 Key Exchange
`CCrypto::PerformKeyExchange` takes a local private key and a remote public key to produce a `SHA256Digest_t` shared secret [src/common/crypto_25519_openssl.cpp:118-152](). This secret is then used to derive the AES-GCM session keys.

Sources: [src/common/crypto_25519_donna.cpp:133-156](), [src/common/crypto_25519_openssl.cpp:155-194]()

## CertTool Utility

The `steamnetworkingsockets_certtool` is a standalone utility for managing the certificate ecosystem.

### Key Commands
*   `gen_keypair`: Generates Ed25519 keys for signing [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:118]().
*   `create_cert`: Creates a certificate blob signed by a CA [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:122]().
*   `gen_keyexchange_keypair`: Generates X25519 keys for DH [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:131]().
*   `create_hostedserver_ticket`: (SDR only) Creates tickets for relay authorization [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:137]().

### Output Formats
The tool can output keys and certificates in:
*   **Base64**: Standard protobuf-encoded blobs [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:241-247]().
*   **OpenSSH**: `authorized_keys` compatible format for public keys [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:195-201]().
*   **JSON**: For integration with web-based configuration tools [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:168]().

Sources: [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:111-176](), [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:332-419]()

---

