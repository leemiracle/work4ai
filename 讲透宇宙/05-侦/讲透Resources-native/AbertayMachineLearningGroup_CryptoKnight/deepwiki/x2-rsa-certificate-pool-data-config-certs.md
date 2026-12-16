<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · extra page RSA Certificate Pool (data/config/certs) · fetched 2026-11-16 -->

# RSA Certificate Pool (data/config/certs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config/certs/cert_0](data/config/certs/cert_0)
- [data/config/certs/cert_1](data/config/certs/cert_1)
- [data/config/certs/cert_2](data/config/certs/cert_2)
- [data/config/certs/cert_3](data/config/certs/cert_3)
- [data/config/certs/cert_4](data/config/certs/cert_4)
- [data/config/certs/cert_5](data/config/certs/cert_5)
- [data/config/certs/cert_6](data/config/certs/cert_6)
- [data/config/certs/cert_7](data/config/certs/cert_7)
- [data/config/certs/cert_8](data/config/certs/cert_8)
- [data/config/certs/cert_9](data/config/certs/cert_9)

</details>



## Purpose and Scope

The `data/config/certs/` directory serves as a static repository of cryptographic material used exclusively by CryptoKnight's procedural sample generation subsystem. Specifically, it houses ten pre-generated RSA public key C header snippets (`cert_0` through `cert_9`) [data/config/certs/cert_0:1-11](). 

These snippets provide realistic PEM-encoded public key blobs and padding definitions that are randomly selected and embedded into synthetic asymmetric RSA cryptographic C programs. This ensures that generated RSA binaries feature distinct, realistic key structures, preventing the compiler or tracing engine from relying on trivial or empty key constants while introducing valid variations for the deep learning classifier.

Sources: `[data/config/certs/cert_0:1-11]`, `[data/config/certs/cert_1:1-11]`, `[data/config/certs/cert_2:1-11]`, `[data/config/certs/cert_3:1-11]`, `[data/config/certs/cert_4:1-11]`, `[data/config/certs/cert_5:1-11]`, `[data/config/certs/cert_6:1-11]`, `[data/config/certs/cert_7:1-11]`, `[data/config/certs/cert_8:1-11]`, `[data/config/certs/cert_9:1-10]()`

---

## Certificate Snippet Anatomy (`cert_0` through `cert_9`)

Each file within the `data/config/certs/` pool contains two primary C variable definitions required by OpenSSL-based RSA encryption routines:

1. **`publicKey`**: A multi-line string literal containing a standard 2048-bit RSA public key formatted in PEM structure (`-----BEGIN PUBLIC KEY-----` through `-----END PUBLIC KEY-----`) [data/config/certs/cert_0:1-9]().
2. **`padding`**: An integer configuration variable set to `RSA_PKCS1_PADDING` to specify the standard padding scheme [data/config/certs/cert_0:10-10]().

Below is an structural representation derived from the pool elements:

* **`cert_0`**: Contains PEM block starting with `MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAlYSCpBIfPDEiejxcPU+S` and standard PKCS1 padding [data/config/certs/cert_0:1-10]().
* **`cert_1` through `cert_9`**: Contain alternate unique 2048-bit RSA public key blobs (e.g., `cert_9` initializes `publicKey` with `MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAxzXCia2tKyPi7rW4C1bI`) [data/config/certs/cert_9:1-10]().

Sources: `[data/config/certs/cert_0:1-10]`, `[data/config/certs/cert_9:1-10]()`

---

## Pool Integration and Code Mapping

To bridge the conceptual certificate pool with the actual codebase implementation, the following diagram maps the natural language entities to their respective files and variables in the CryptoKnight repository.

```mermaid
graph TD
    A["RSACertificatePool"] --> B["data/config/certs/cert_0"]
    A --> C["data/config/certs/cert_1"]
    A --> D["data/config/certs/cert_9"]
    
    B --> E["publicKey[]"]
    B --> F["RSA_PKCS1_PADDING"]
    
    C --> G["publicKey[]"]
    C --> H["RSA_PKCS1_PADDING"]
    
    D --> I["publicKey[]"]
    D --> J["RSA_PKCS1_PADDING"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[data/config/certs/cert_0:1-10]`, `[data/config/certs/cert_1:1-10]`, `[data/config/certs/cert_9:1-10]()`

---

## Data Flow During Asymmetric Sample Fabrication

When the sample generation subsystem processes asymmetric cryptographic primitives, it queries the certificate pool to populate template placeholders (such as `__key_def__` or equivalent key insertion hooks). 

```mermaid
graph TD
    Subsystem["src/generate.py"] -->|SelectsRandomIndex| Pool["data/config/certs/"]
    Pool -->|LoadsSnippet| CertFile["cert_0..cert_9"]
    CertFile -->|Extracts| Blob["publicKey[] and padding"]
    Blob -->|InjectsInto| Template["Fabrication Template"]
    Template -->|Outputs| CSource["Compiled RSA Binary"]

    style Subsystem fill:#fff,stroke:#000,stroke-width:1px
    style Pool fill:#fff,stroke:#000,stroke-width:1px
    style CertFile fill:#fff,stroke:#000,stroke-width:1px
    style Blob fill:#fff,stroke:#000,stroke-width:1px
    style Template fill:#fff,stroke:#000,stroke-width:1px
    style CSource fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[data/config/certs/cert_0:1-11]`, `[data/config/certs/cert_9:1-10]()`

---

