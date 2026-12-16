<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 7 Cryptography and Security · fetched 2026-11-16 -->

# Cryptography and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto/checksum.cpp](src/crypto/checksum.cpp)
- [src/crypto/checksum.hpp](src/crypto/checksum.hpp)
- [src/crypto/hasher.cpp](src/crypto/hasher.cpp)
- [src/crypto/hasher.hpp](src/crypto/hasher.hpp)
- [src/crypto/iteratedhash.hpp](src/crypto/iteratedhash.hpp)
- [src/crypto/sha256.cpp](src/crypto/sha256.cpp)
- [src/crypto/sha256.hpp](src/crypto/sha256.hpp)
- [src/setup/windows.cpp](src/setup/windows.cpp)
- [src/stream/checksum.hpp](src/stream/checksum.hpp)
- [src/util/enum.hpp](src/util/enum.hpp)
- [src/util/math.hpp](src/util/math.hpp)
- [src/util/output.hpp](src/util/output.hpp)
- [src/util/types.hpp](src/util/types.hpp)

</details>



This document covers the cryptographic and security components of innoextract, focusing on checksum calculation, hash functions, and data integrity verification systems. The cryptography system provides support for multiple hash algorithms (MD5, SHA-1, SHA-256, CRC32, Adler32) and integrates with the stream processing pipeline to verify file integrity during extraction.

For information about stream processing and data decompression, see [Stream Processing Pipeline](#5).

## Checksum Types and Data Structures

The cryptography system supports multiple checksum algorithms through a unified type system defined in `crypto::checksum_type` enumeration.

### Supported Checksum Algorithms

| Algorithm | Type | Output Size | Use Case |
|-----------|------|-------------|----------|
| None | `crypto::None` | 0 bytes | No verification |
| Adler32 | `crypto::Adler32` | 4 bytes | Fast checksum |
| CRC32 | `crypto::CRC32` | 4 bytes | Error detection |
| MD5 | `crypto::MD5` | 16 bytes | Legacy hash |
| SHA-1 | `crypto::SHA1` | 20 bytes | Legacy hash |
| SHA-256 | `crypto::SHA256` | 32 bytes | Secure hash |
| PBKDF2+XChaCha20 | `crypto::PBKDF2_SHA256_XChaCha20` | 4 bytes | Encrypted archives |

### Checksum Data Structure

```mermaid
classDiagram
    class checksum {
        +union data
        +checksum_type type
        +operator==(checksum) bool
        +operator!=(checksum) bool
    }
    
    class checksum_data {
        <<union>>
        +uint32_t adler32
        +uint32_t crc32
        +char md5[16]
        +char sha1[20]
        +char sha256[32]
        +char check[4]
    }
    
    class checksum_type {
        <<enumeration>>
        None
        Adler32
        CRC32
        MD5
        SHA1
        SHA256
        PBKDF2_SHA256_XChaCha20
    }
    
    checksum --> checksum_data : contains
    checksum --> checksum_type : uses
```

**Sources:** [src/crypto/checksum.hpp:41-67](), [src/crypto/checksum.cpp:32-47]()

## Hash Calculation System

The hash calculation system provides a unified interface for computing checksums through the `crypto::hasher` class and underlying algorithm implementations.

### Hasher Architecture

```mermaid
graph TD
    subgraph "Unified Interface"
        hasher["crypto::hasher"]
    end
    
    subgraph "Algorithm Implementations"
        adler32_impl["crypto::adler32"]
        crc32_impl["crypto::crc32"]
        md5_impl["crypto::md5"]
        sha1_impl["crypto::sha1"]
        sha256_impl["crypto::sha256"]
    end
    
    subgraph "Template Framework"
        iterated_hash["iterated_hash&lt;T&gt;"]
        checksum_base["checksum_base&lt;Impl&gt;"]
    end
    
    hasher --> adler32_impl
    hasher --> crc32_impl
    hasher --> md5_impl
    hasher --> sha1_impl
    hasher --> sha256_impl
    
    md5_impl --> iterated_hash
    sha1_impl --> iterated_hash
    sha256_impl --> iterated_hash
    
    iterated_hash --> checksum_base
    adler32_impl --> checksum_base
    crc32_impl --> checksum_base
```

**Sources:** [src/crypto/hasher.hpp:41-63](), [src/crypto/iteratedhash.hpp:44-90]()

### Hash Calculation Workflow

```mermaid
sequenceDiagram
    participant Client
    participant hasher as "crypto::hasher"
    participant impl as "Algorithm Implementation"
    
    Client->>hasher: hasher(checksum_type)
    hasher->>impl: init()
    
    loop Data Processing
        Client->>hasher: update(data, size)
        hasher->>impl: update(data, size)
    end
    
    Client->>hasher: finalize()
    hasher->>impl: finalize()
    impl-->>hasher: hash result
    hasher-->>Client: crypto::checksum
```

**Sources:** [src/crypto/hasher.cpp:25-70]()

## Iterated Hash Framework

The system implements a generic framework for Merkle-Damgård construction hash algorithms through the `iterated_hash` template class.

### Template Structure

```mermaid
classDiagram
    class iterated_hash~T~ {
        +typedef transform T
        +typedef hash_word
        +typedef byte_order
        +enum block_size
        +enum hash_size
        +init()
        +update(data, length)
        +finalize(result)
        +prepare_state(data, count, state)
        -hash(state, input, length) size_t
        -pad(last_block_size, pad_first)
        -buffer[block_size]
        -state_t state
        -hash_word count_lo
        -hash_word count_hi
    }
    
    class transform_interface {
        <<interface>>
        +typedef hash_word
        +typedef byte_order
        +enum offset
        +enum block_size
        +enum hash_size
        +init(state) static
        +transform(state, data) static
    }
    
    class sha256_transform {
        +typedef uint32_t hash_word
        +typedef big_endian byte_order
        +enum offset = 1
        +enum block_size = 64
        +enum hash_size = 32
        +init(state) static
        +transform(state, data) static
    }
    
    iterated_hash~T~ --> transform_interface : requires
    sha256_transform ..|> transform_interface : implements
    iterated_hash~sha256_transform~ : "typedef sha256"
```

**Sources:** [src/crypto/iteratedhash.hpp:44-194](), [src/crypto/sha256.hpp:36-53]()

## Stream Processing Integration

The cryptography system integrates with the boost::iostreams framework through the `checksum_filter` class, enabling transparent checksum calculation during data streaming.

### Stream Filter Architecture

```mermaid
graph LR
    subgraph "Stream Pipeline"
        source["Data Source"]
        checksum_filter["stream::checksum_filter"]
        destination["Processed Data"]
    end
    
    subgraph "Checksum Calculation"
        hasher_instance["crypto::hasher"]
        checksum_result["crypto::checksum*"]
    end
    
    source --> checksum_filter
    checksum_filter --> destination
    checksum_filter --> hasher_instance
    hasher_instance --> checksum_result
    
    checksum_filter -.->|"read() calls update()"| hasher_instance
    checksum_filter -.->|"EOF calls finalize()"| checksum_result
```

**Sources:** [src/stream/checksum.hpp:43-84]()

### Checksum Filter Implementation

The `stream::checksum_filter` class implements the boost::iostreams multichar input filter interface:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `checksum_filter(dest, type)` | Constructor | Initializes hasher with specified algorithm |
| `read(src, dest, n)` | Data processing | Updates hasher and forwards data |
| End-of-stream handling | Finalization | Calls `hasher.finalize()` and stores result |

**Sources:** [src/stream/checksum.hpp:58-76]()

## SHA-256 Implementation Details

The SHA-256 implementation follows the FIPS 180-4 standard and uses the iterated hash framework for consistent memory management and data processing.

### SHA-256 Transform Function

```mermaid
graph TD
    subgraph "SHA-256 Processing"
        input_block["64-byte Input Block"]
        message_schedule["Message Schedule W[0..63]"]
        working_variables["Working Variables a-h"]
        round_function["Round Function (64 rounds)"]
        state_update["State Update"]
    end
    
    subgraph "Round Operations"
        maj["Maj(a,b,c)"]
        ch["Ch(e,f,g)"]
        sigma0["Σ0(a)"]
        sigma1["Σ1(e)"]
        k_constant["K[i] Constant"]
    end
    
    input_block --> message_schedule
    message_schedule --> round_function
    working_variables --> round_function
    round_function --> maj
    round_function --> ch
    round_function --> sigma0
    round_function --> sigma1
    round_function --> k_constant
    round_function --> state_update
    state_update --> working_variables
```

**Sources:** [src/crypto/sha256.cpp:53-135]()

### Constants and Mathematical Operations

The SHA-256 implementation includes:
- 64 round constants `sha256_k[]` array
- Bitwise rotation functions (`rotr_fixed`)
- Logical functions (Ch, Maj, Σ0, Σ1, σ0, σ1)
- Message schedule expansion

**Sources:** [src/crypto/sha256.cpp:31-40](), [src/util/math.hpp:99-137]()

## Output and Display Utilities

The system provides comprehensive output formatting for checksums and cryptographic data through specialized stream operators and utility functions.

### Hexadecimal Display Functions

```mermaid
classDiagram
    class print_hex~T~ {
        +T value
        +print_hex(data)
        +operator==(print_hex) bool
        +operator!=(print_hex) bool
    }
    
    class print_hex_string {
        +const char* data
        +size_t size
        +print_hex_string(string, length)
    }
    
    class checksum_output {
        +operator<<(ostream, checksum)
        +format_by_type()
        +hex_formatting()
    }
    
    print_hex~T~ --> checksum_output : used by
    print_hex_string --> checksum_output : used by
```

**Sources:** [src/util/output.hpp:124-183](), [src/crypto/checksum.cpp:61-109]()

---

