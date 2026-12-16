<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · extra page Cryptographic Operations · fetched 2026-11-16 -->

# Cryptographic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Crypto/Cipher.js](scripts/Android/Crypto/Cipher.js)
- [scripts/Android/Crypto/Hash.js](scripts/Android/Crypto/Hash.js)

</details>



This section documents the Android cryptographic operations monitoring capabilities within AppMon's instrumentation framework. These scripts provide real-time visibility into cryptographic API usage, algorithm selection, key management, and data transformations performed by Android applications during runtime analysis.

For network-related cryptographic monitoring such as SSL/TLS operations, see [Network and Communication](#6.2.2). For monitoring cryptographic data storage operations, see [Data Storage and File System](#6.2.3).

## Monitoring Architecture

The cryptographic operations monitoring system uses Frida-based JavaScript instrumentation to hook into Android's Java Cryptography Architecture (JCA) APIs. The monitoring captures cryptographic operations in real-time and forwards structured data to the AppMon collection system.

### Cryptographic API Instrumentation Flow

```mermaid
flowchart TD
    subgraph "Android Application Runtime"
        APP["Android App"] --> CIPHER["javax.crypto.Cipher"]
        APP --> DIGEST["java.security.MessageDigest"]
        APP --> RANDOM["java.security.SecureRandom"]
    end
    
    subgraph "AppMon Instrumentation Layer"
        CIPHER_JS["Cipher.js"] --> CIPHER
        HASH_JS["Hash.js"] --> DIGEST
        CIPHER_JS --> RANDOM
    end
    
    subgraph "Method Interception"
        CIPHER_JS --> GET_INSTANCE["getInstance()"]
        CIPHER_JS --> INIT["init()"]
        CIPHER_JS --> DO_FINAL["doFinal()"]
        
        HASH_JS --> MD_DIGEST["digest()"]
        HASH_JS --> MD_UPDATE["update()"]
        CIPHER_JS --> SET_SEED["setSeed()"]
    end
    
    subgraph "Data Processing"
        GET_INSTANCE --> NORM["Data Normalization"]
        INIT --> NORM
        DO_FINAL --> NORM
        MD_DIGEST --> NORM
        MD_UPDATE --> NORM
        SET_SEED --> NORM
        
        NORM --> JSON_PAYLOAD["JSON Payload Creation"]
    end
    
    subgraph "AppMon Framework"
        JSON_PAYLOAD --> SEND_FUNC["send() Function"]
        SEND_FUNC --> APPMON_CORE["AppMon Core"]
        APPMON_CORE --> DATABASE["SQLite Database"]
    end
```

Sources: [scripts/Android/Crypto/Cipher.js:81-889](), [scripts/Android/Crypto/Hash.js:49-203]()

## Cipher Operations Monitoring

The `Cipher.js` script provides comprehensive monitoring of symmetric and asymmetric encryption operations through the `javax.crypto.Cipher` class. It captures all major cipher lifecycle events including instantiation, initialization, and data processing operations.

### Monitored Cipher Methods

| Method | Purpose | Captured Data |
|--------|---------|---------------|
| `getInstance()` | Cipher algorithm selection | Transformation string, provider details |
| `init()` | Cipher initialization | Operation mode, cryptographic keys, random values |
| `doFinal()` | Final encryption/decryption | Algorithm details, IV, block size, output data |

### Cipher Data Extraction Components

```mermaid
graph TB
    subgraph "Helper Functions"
        BYTE_TO_HEX["byteArraytoHexString()"]
        HEX_TO_ASCII["hexToAscii()"]
        NORMALIZE_INPUT["normalizeInput()"]
        GET_MODE["getMode()"]
        NORMALIZE_KEY["normalizeKey()"]
        GET_RANDOM["getRandomValue()"]
    end
    
    subgraph "Cipher Method Hooks"
        GET_INST_HOOK["getInstance() Hook"]
        INIT_HOOK["init() Hook"] 
        DO_FINAL_HOOK["doFinal() Hook"]
    end
    
    subgraph "Data Capture"
        ALGORITHM["Algorithm Detection"]
        OPERATION_MODE["Operation Mode"]
        KEY_MATERIAL["Key Material"]
        IV_DATA["Initialization Vector"]
        OUTPUT_DATA["Encrypted/Decrypted Data"]
    end
    
    GET_INST_HOOK --> ALGORITHM
    INIT_HOOK --> GET_MODE
    INIT_HOOK --> NORMALIZE_KEY
    INIT_HOOK --> GET_RANDOM
    DO_FINAL_HOOK --> BYTE_TO_HEX
    
    GET_MODE --> OPERATION_MODE
    NORMALIZE_KEY --> KEY_MATERIAL
    GET_RANDOM --> KEY_MATERIAL
    BYTE_TO_HEX --> IV_DATA
    BYTE_TO_HEX --> OUTPUT_DATA
```

Sources: [scripts/Android/Crypto/Cipher.js:21-79](), [scripts/Android/Crypto/Cipher.js:87-144](), [scripts/Android/Crypto/Cipher.js:146-492](), [scripts/Android/Crypto/Cipher.js:494-844]()

### Cipher Initialization Monitoring

The `init()` method monitoring captures critical security parameters during cipher setup. The script handles multiple overloads of the `init()` method to ensure comprehensive coverage of different initialization patterns.

**Key Data Points Captured:**
- **Operation Mode**: Determines if cipher is in ENCRYPT (1) or DECRYPT (2) mode via `getMode()` function
- **Key Material**: Extracts and normalizes cryptographic keys using `normalizeKey()` function
- **Random Values**: Captures initialization parameters and secure random seeds via `getRandomValue()`

The monitoring implementation covers 8 different `init()` overloads to handle various parameter combinations used by Android applications.

Sources: [scripts/Android/Crypto/Cipher.js:50-57](), [scripts/Android/Crypto/Cipher.js:70-79](), [scripts/Android/Crypto/Cipher.js:146-492]()

## Hash Operations Monitoring

The `Hash.js` script monitors message digest operations through the `java.security.MessageDigest` class, capturing hash algorithm usage and data processing patterns.

### MessageDigest Method Interception

```mermaid
flowchart LR
    subgraph "Application Calls"
        APP_UPDATE["app.update()"]
        APP_DIGEST["app.digest()"]
    end
    
    subgraph "MessageDigest Hooks"
        UPDATE_HOOK["update() Hook"]
        DIGEST_HOOK["digest() Hook"]
    end
    
    subgraph "Data Extraction"
        RAW_DATA["Raw Input Data"]
        ALGORITHM["Hash Algorithm"]
        DIGEST_OUTPUT["Hash Digest"]
    end
    
    subgraph "Processing Functions"
        UPDATE_INPUT["updateInput()"]
        BYTE_TO_HEX["byteArraytoHexString()"]
    end
    
    APP_UPDATE --> UPDATE_HOOK
    APP_DIGEST --> DIGEST_HOOK
    
    UPDATE_HOOK --> UPDATE_INPUT
    DIGEST_HOOK --> BYTE_TO_HEX
    
    UPDATE_INPUT --> RAW_DATA
    DIGEST_HOOK --> ALGORITHM
    BYTE_TO_HEX --> DIGEST_OUTPUT
```

Sources: [scripts/Android/Crypto/Hash.js:52-114](), [scripts/Android/Crypto/Hash.js:116-202]()

### Hash Data Processing

The hash monitoring system captures both incremental data updates and final digest computation:

**Update Operations**: Monitor calls to `update()` methods that feed data into the hash algorithm
- Handles 4 different overloads for various input types (byte arrays, ByteBuffers, etc.)
- Normalizes input data using `updateInput()` helper function
- Captures raw data before hashing for analysis

**Digest Operations**: Monitor final hash computation via `digest()` methods
- Captures the selected hash algorithm (MD5, SHA-1, SHA-256, etc.)
- Records the final hash digest in hexadecimal format
- Handles both parameterless and input-parameter variants

Sources: [scripts/Android/Crypto/Hash.js:38-47](), [scripts/Android/Crypto/Hash.js:19-28]()

## Data Capture Format

All cryptographic monitoring scripts use a standardized JSON payload format for data transmission to the AppMon framework. This ensures consistent data structure across different cryptographic operation types.

### Standard Payload Structure

```javascript
{
  "time": "2024-01-01T00:00:00.000Z",
  "txnType": "Crypto",
  "lib": "javax.crypto.Cipher",
  "method": "init",
  "artifact": [
    {
      "name": "Operation Mode",
      "value": "ENCRYPT",
      "argSeq": 0
    },
    {
      "name": "Key",
      "value": "a1b2c3d4...",
      "argSeq": 0
    }
  ]
}
```

### Payload Components

| Field | Purpose | Values |
|-------|---------|---------|
| `time` | Timestamp of operation | ISO 8601 format |
| `txnType` | Operation category | Always "Crypto" |
| `lib` | Java library class | `javax.crypto.Cipher`, `java.security.MessageDigest`, etc. |
| `method` | Specific method called | `getInstance`, `init`, `doFinal`, `digest`, `update`, `setSeed` |
| `artifact` | Array of captured data | Key-value pairs with operation-specific details |

Sources: [scripts/Android/Crypto/Cipher.js:90-103](), [scripts/Android/Crypto/Hash.js:58-80]()

## SecureRandom Monitoring

The cipher monitoring script also instruments `java.security.SecureRandom` operations to track entropy and seed management:

**Seed Monitoring**: Captures calls to `setSeed()` methods that initialize the random number generator
- Monitors both long-value and byte-array seed variants
- Records seed values for randomness analysis
- Tracks seed sources and patterns

This monitoring helps identify weak random number generation practices and provides visibility into cryptographic entropy sources used by applications.

Sources: [scripts/Android/Crypto/Cipher.js:846-888]()

## Integration with AppMon Framework

The cryptographic monitoring scripts integrate with the broader AppMon system through the `send()` function, which transmits captured data to the main orchestrator for storage and analysis. The data flows into AppMon's SQLite database where it can be queried and analyzed through the web interface.

The consistent `txnType: 'Crypto'` tagging allows the AppMon system to categorize and filter cryptographic events separately from other monitored operations like network traffic or file system access.

Sources: [scripts/Android/Crypto/Cipher.js:103](), [scripts/Android/Crypto/Hash.js:80]()

---

