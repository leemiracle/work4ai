<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 7 Encryption · fetched 2026-11-16 -->

# Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handshake/keyExchange.js](src/handshake/keyExchange.js)
- [src/rak.js](src/rak.js)
- [src/relay.js](src/relay.js)
- [src/transforms/encryption.js](src/transforms/encryption.js)

</details>



This document describes the encryption system used to secure connections between Minecraft Bedrock clients and servers. It covers the key exchange protocol, encryption algorithms, packet format, and implementation details.

For information about the authentication process that precedes encryption setup, see [Authentication](#4.1). For details about the overall connection lifecycle, see [Connection Lifecycle](#4.2).

---

## Overview

The bedrock-protocol library implements end-to-end encryption for all Minecraft Bedrock connections after the initial authentication phase. The encryption system uses:

- **ECDH (Elliptic Curve Diffie-Hellman)** for key exchange using the `secp384r1` curve. [src/handshake/keyExchange.js:7-13]()
- **AES-256** for symmetric encryption with two supported modes:
  - **CFB8 mode** for protocol versions < 1.16.220. [src/transforms/encryption.js:29-30]()
  - **GCM mode** for protocol versions >= 1.16.220. [src/transforms/encryption.js:31-32]()
- **SHA256 checksums** for packet integrity verification. [src/transforms/encryption.js:16-25]()
- **Per-packet counters** to prevent replay attacks. [src/transforms/encryption.js:33-44]()

The encryption is enabled after successful JWT verification during the login handshake and remains active for the duration of the connection.

Sources: [src/transforms/encryption.js:1-104](), [src/handshake/keyExchange.js:1-93]()

---

## Encryption Algorithms

### Version-Based Algorithm Selection

The library automatically selects the appropriate encryption algorithm based on the protocol version:

| Protocol Version | Cipher Algorithm | IV Length | Notes |
|-----------------|------------------|-----------|-------|
| < 1.16.220 | `aes-256-cfb8` | Full IV (16 bytes) | Legacy cipher mode |
| >= 1.16.220 | `aes-256-gcm` | 12 bytes | Modern AEAD cipher |

**Algorithm Selection Logic:**

```javascript
if (client.versionLessThan('1.16.220')) {
  client.cipher = createCipher(client.secretKeyBytes, iv, 'aes-256-cfb8')
} else {
  client.cipher = createCipher(client.secretKeyBytes, iv.slice(0, 12), 'aes-256-gcm')
}
```

Sources: [src/transforms/encryption.js:27-32](), [src/transforms/encryption.js:55-60]()

---

## Encryption Handshake Flow

The encryption handshake occurs after authentication, with both client and server performing ECDH key exchange to establish a shared secret.

### Handshake Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "Client (src/client.js)"
    participant KeyEx as "KeyExchange (src/handshake/keyExchange.js)"
    participant Server as "ServerPlayer (src/serverPlayer.js)"
    
    Note over Client, KeyEx: Client generates ECDH Key Pair
    Client->>Server: login packet (with clientPublicKey in JWT)
    
    Note over Server: Server extracts clientPublicKey
    Note over Server, KeyEx: Server generates ECDH Key Pair
    Note over KeyEx: Compute sharedSecret = ECDH(serverPrivate, clientPublic)
    Note over KeyEx: Derive secretKeyBytes and IV from sharedSecret
    
    KeyEx->>Client: server_to_client_handshake (with serverPublicKey in JWT)
    Note over Server: startEncryption(iv)
    
    Note over KeyEx: Client extracts serverPublicKey
    Note over KeyEx: Compute sharedSecret = ECDH(clientPrivate, serverPublic)
    Note over KeyEx: Derive secretKeyBytes and IV from sharedSecret
    Note over Client: startEncryption(iv)
    
    Client->>Server: client_to_server_handshake
    
    Note over Client,Server: All subsequent packets are encrypted
```

Sources: [src/handshake/keyExchange.js:11-87](), [src/transforms/encryption.js:27-100]()

### Handshake Packet Types

The handshake involves three specific packet types managed by `KeyExchange`:

1. **`login`** - Handled during the initial connection phase.
2. **`server_to_client_handshake`** - Sent by the server containing a JWT with the server's public key and a salt. [src/handshake/keyExchange.js:42]()
3. **`client_to_server_handshake`** - Sent by the client to acknowledge that encryption is now active on its end. [src/handshake/keyExchange.js:80]()

Sources: [src/handshake/keyExchange.js:11-87]()

---

## Packet Encryption Format

### Encrypted Packet Structure

When encryption is enabled, each outbound packet batch follows this format:

```
┌──────────────────────────────────────────────────────────────┐
│  Batch Header (0xFE)                                         │ 1 byte
├──────────────────────────────────────────────────────────────┤
│  Encrypted Payload:                                          │
│    ┌─────────────────────────────────────────────────────┐  │
│    │ Compression Header (optional)                       │  │ 1 byte
│    ├─────────────────────────────────────────────────────┤  │
│    │ Compressed Packet Data                              │  │ Variable
│    └─────────────────────────────────────────────────────┘  │
│  + SHA256 Checksum (first 8 bytes)                          │ 8 bytes
└──────────────────────────────────────────────────────────────┘
```

### Encryption Process Flow

```mermaid
graph TB
    subgraph "Outbound Encryption (createEncryptor)"
        A["Packet Batch Data"] --> B["Zlib.deflateRawSync"]
        B --> C{"compressorInHeader?"}
        C -->|Yes| D["Prepend compression byte (0x00)"]
        C -->|No| E["Use compressed data"]
        D --> F["computeCheckSum"]
        E --> F
        F --> G["Append 8-byte checksum"]
        G --> H["Increment sendCounter"]
        H --> I["AES Encrypt (cipher.write)"]
        I --> J["onEncryptedPacket callback"]
    end
    
    subgraph "Inbound Decryption (createDecryptor)"
        L["Encrypted Data"] --> M["AES Decrypt (decipher.write)"]
        M --> N["Split: packet + checksum"]
        N --> O["computeCheckSum"]
        O --> P{"Checksum match?"}
        P -->|No| Q["Emit error + disconnect"]
        P -->|Yes| R["Increment receiveCounter"]
        R --> S{"compressorInHeader?"}
        S -->|Yes| T["Check compression byte"]
        S -->|No| U["Zlib.inflateRawSync"]
        T --> V{"Byte == 0?"}
        V -->|Yes| U
        V -->|No (255)| W["Uncompressed"]
        U --> X["onDecryptedPacket callback"]
        W --> X
    end
```

Sources: [src/transforms/encryption.js:27-53](), [src/transforms/encryption.js:55-100]()

---

## Checksum Computation

### SHA256 Checksum Algorithm

Each encrypted packet includes an 8-byte checksum computed via `computeCheckSum`. The digest is formed by updating a SHA256 hash with the counter, the packet plaintext, and the secret key bytes. [src/transforms/encryption.js:16-25]()

```
checksum = SHA256(
    counter (8 bytes, little-endian) +
    packet_data +
    secretKeyBytes
)[0:8]
```

The counter is a 64-bit little-endian integer that increments for each packet:
- **`sendCounter`** - Incremented after encrypting each outbound packet. [src/transforms/encryption.js:44]()
- **`receiveCounter`** - Incremented after decrypting each inbound packet. [src/transforms/encryption.js:68]()

Sources: [src/transforms/encryption.js:16-25](), [src/transforms/encryption.js:64-74]()

---

## ECDH Implementation

The `KeyExchange` function manages the generation and exchange of elliptic curve keys.

### Key Derivation Process

1. **Key Generation:** A `secp384r1` key pair is generated using `crypto.generateKeyPairSync`. [src/handshake/keyExchange.js:13]()
2. **Shared Secret:** Computed using `crypto.diffieHellman` with the local private key and the remote public key (extracted from JWT). [src/handshake/keyExchange.js:23](), [src/handshake/keyExchange.js:67]()
3. **Secret Key Bytes:** Derived by hashing a salt and the shared secret with SHA256. [src/handshake/keyExchange.js:31-35](), [src/handshake/keyExchange.js:70-74]()
4. **IV Generation:** The first 16 bytes of the `secretKeyBytes` are used as the initialization vector. [src/handshake/keyExchange.js:47](), [src/handshake/keyExchange.js:75]()

Sources: [src/handshake/keyExchange.js:11-87]()

---

## Cipher Initialization

### createEncryptor Function

The `createEncryptor` function sets up the encryption pipeline for outbound packets.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `client.cipher` | Node.js cipher stream | [src/transforms/encryption.js:29-31]() |
| `client.sendCounter` | Packet counter (BigInt) | [src/transforms/encryption.js:33]() |
| `client.secretKeyBytes` | AES key material | [src/handshake/keyExchange.js:35]() |
| `process(chunk)` | Compression + checksum + encryption | [src/transforms/encryption.js:38-46]() |

Sources: [src/transforms/encryption.js:27-53]()

### createDecryptor Function

The `createDecryptor` function sets up the decryption pipeline for inbound packets.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `client.decipher` | Node.js decipher stream | [src/transforms/encryption.js:57-59]() |
| `client.receiveCounter` | Packet counter (BigInt) | [src/transforms/encryption.js:62]() |
| `verify(chunk)` | Decryption + checksum verification + decompression | [src/transforms/encryption.js:64-93]() |

Sources: [src/transforms/encryption.js:55-100]()

---

## Compression Integration

### Compression Before Encryption

All encrypted packets are compressed with Zlib deflate before encryption.

**Compression Header:** For versions supporting `compressorInHeader` feature, a 1-byte header indicates compression type:
- `0x00` - Zlib deflate (compressed). [src/transforms/encryption.js:79-81]()
- `0xFF` - Uncompressed. [src/transforms/encryption.js:82-84]()

Sources: [src/transforms/encryption.js:38-42](), [src/transforms/encryption.js:76-90]()

---

## Relay and Proxy Considerations

When using the `Relay` class, encryption must be handled for both the downstream (Client to Proxy) and upstream (Proxy to Backend) connections.

- **RelayPlayer:** Inherits from `Player` and manages the downstream encryption state. [src/relay.js:9-11]()
- **Upstream Client:** Created via `openUpstreamConnection`, managing encryption with the backend server. [src/relay.js:186-210]()

Sources: [src/relay.js:1-210]()

---

## Error Handling

### Checksum Mismatch

When a checksum verification fails during decryption:

1. An `error` event is emitted: `Error('Checksum mismatch ...')`. [src/transforms/encryption.js:71]()
2. The connection is immediately disconnected with reason `disconnectionScreen.badPacket`. [src/transforms/encryption.js:72]()

### Unsupported Compression

If an unknown compression header byte is encountered, an error is emitted: `Error('Unsupported compressor: ...')`. [src/transforms/encryption.js:86]()

Sources: [src/transforms/encryption.js:70-74](), [src/transforms/encryption.js:85-87]()

---

