<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · extra page Fabrication Templates (data/config/fab) · fetched 2026-11-16 -->

# Fabrication Templates (data/config/fab)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config/fab/aes.json](data/config/fab/aes.json)
- [data/config/fab/blowfish.json](data/config/fab/blowfish.json)
- [data/config/fab/md5.json](data/config/fab/md5.json)
- [data/config/fab/rc4.json](data/config/fab/rc4.json)
- [data/config/fab/rsa.json](data/config/fab/rsa.json)

</details>



## Purpose and Scope
This section details the JSON markup templates stored under `data/config/fab/` [data/config/fab/aes.json:1-4](). These templates define the primitive-specific C header inclusions and core cryptographic execution routines utilized by the procedural generator (`src/generate.py`). Each template supplies two primary JSON keys: `"import"` (containing necessary C header `#include` statements) and `"encrypt"` (containing the target cryptographic operation implementation). Crucially, symmetric primitives leverage string placeholders (`__key_def__` and `__iv_def__`) that are dynamically populated during source code synthesis.

Sources: [data/config/fab/aes.json:1-4](), [data/config/fab/blowfish.json:1-4](), [data/config/fab/md5.json:1-4](), [data/config/fab/rc4.json:1-4](), [data/config/fab/rsa.json:1-4]()

---

## JSON Markup Schema and Placeholder Mechanics
The procedural generator parses these JSON files to construct valid C source files. During the fabrication phase, templates undergo string replacement where:
- `__key_def__` is replaced with the generated key variable or byte array.
- `__iv_def__` is replaced with the generated Initialization Vector (IV) variable or byte array.

```mermaid
graph TD
    A["FabricationJSON"] -->|Load| B["src/generate.py"]
    B -->|Substitute| C["__key_def__"]
    B -->|Substitute| D["__iv_def__"]
    B -->|Inject| E["Synthesized C Source"]

    sub: "Template Pipeline"
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping the fabrication process.*

Sources: [data/config/fab/aes.json:1-4](), [data/config/fab/rc4.json:1-4]()

---

## Primitive Template Implementations

### AES Template (`aes.json`)
The AES template targets OpenSSL's EVP high-level cryptographic API. It loads error strings, initializes algorithms, creates an `EVP_CIPHER_CTX` context, and applies `EVP_aes_256_cbc()` using `__key_def__` and `__iv_def__` [data/config/fab/aes.json:1-4]().

```json
{
	"import": "#include <openssl/conf.h>\n#include <openssl/evp.h>\n#include <openssl/err.h>\n#include <string.h>\n",
	"encrypt": "ERR_load_crypto_strings();\n\tOpenSSL_add_all_algorithms();\n\tOPENSSL_config(NULL);\n\tEVP_CIPHER_CTX *aes_ctx = EVP_CIPHER_CTX_new();\n\tEVP_EncryptInit_ex(aes_ctx, EVP_aes_256_cbc(), NULL, __key_def__, __iv_def__);\n\tEVP_EncryptUpdate(aes_ctx, ciphertext, &len, plaintext, strlen ((char *)plaintext));\n\tciphertext_len = len;\n\tEVP_EncryptFinal_ex(aes_ctx, ciphertext + len, &len);\n\tciphertext_len += len;\n\tEVP_CIPHER_CTX_free(aes_ctx);\n\tBIO_dump_fp (stdout, (const char *)ciphertext, ciphertext_len);\n\t"
}
```

Sources: [data/config/fab/aes.json:1-4]()

### Blowfish Template (`blowfish.json`)
The Blowfish template utilizes the low-level OpenSSL Blowfish API (`BF_KEY`, `BF_set_key`, and `BF_cbc_encrypt`) with `__key_def__` and `__iv_def__` parameters [data/config/fab/blowfish.json:1-4]().

```json
{
	"import": "#include <openssl/err.h>\n#include <openssl/blowfish.h>\n#include <string.h>\n",
	"encrypt": "BF_KEY bkey;\n\tBF_set_key(&bkey, strlen(__key_def__), __key_def__);\n\tBF_cbc_encrypt (plaintext, ciphertext, strlen((char *) plaintext), &bkey, __iv_def__, BF_ENCRYPT);\n\tBIO_dump_fp (stdout, (const char *)ciphertext, strlen ((char *) plaintext));\n\t"
}
```

Sources: [data/config/fab/blowfish.json:1-4]()

### RC4 Template (`rc4.json`)
The RC4 template leverages OpenSSL's EVP streaming cipher interface with `EVP_rc4()`, configuring the context via `EVP_EncryptInit_ex` using `__key_def__` and `__iv_def__` [data/config/fab/rc4.json:1-4]().

```json
{
	"import": "#include <openssl/evp.h>\n#include <string.h>\n",
	"encrypt": "EVP_CIPHER_CTX *ctx_rc4;\n\tctx_rc4 = EVP_CIPHER_CTX_new();\n\tEVP_EncryptInit_ex(ctx_rc4, EVP_rc4(), NULL, __key_def__, __iv_def__);\n\tEVP_EncryptUpdate(ctx_rc4, ciphertext, &len, plaintext, strlen((char *)plaintext));\n\tciphertext_len = len;\n\tEVP_EncryptFinal_ex(ctx_rc4, ciphertext + len, &len);\n\tciphertext_len += len;\n\tEVP_CIPHER_CTX_free(ctx_rc4);\n\tBIO_dump_fp (stdout, (const char *)ciphertext, ciphertext_len);\n\t"
}
```

Sources: [data/config/fab/rc4.json:1-4]()

### MD5 Template (`md5.json`)
The MD5 hashing template initializes an `MD5_CTX` structure, updates it with plaintext data, and finalizes the digest computation [data/config/fab/md5.json:1-4]().

```json
{
	"import": "#include <openssl/md5.h>\n#include <openssl/conf.h>\n#include <string.h>\n",
	"encrypt": "MD5_CTX md5_ctx;\n\tMD5_Init(&md5_ctx);\n\tMD5_Update(&md5_ctx, plaintext, strlen(plaintext));\n\tMD5_Final(digest, &md5_ctx);\n\tBIO_dump_fp (stdout, (const char *)digest, 16);\n\t"
}
```

Sources: [data/config/fab/md5.json:1-4]()

### RSA Template (`rsa.json`)
The RSA template handles asymmetric encryption by reading an in-memory public key PEM buffer (`publicKey`) using `BIO_new_mem_buf` and `PEM_read_bio_RSA_PUBKEY`, followed by `RSA_public_encrypt` [data/config/fab/rsa.json:1-4]().

```json
{
	"import": "#include <openssl/pem.h>\n#include <openssl/ssl.h>\n#include <openssl/rsa.h>\n#include <openssl/evp.h>\n#include <openssl/bio.h>\n#include <openssl/err.h>\n#include <stdio.h>\n",
	"encrypt": "RSA *rsa = NULL;\n\tBIO *keybio;\n\tkeybio = BIO_new_mem_buf(publicKey, -1);\n\trsa = PEM_read_bio_RSA_PUBKEY(keybio, &rsa, NULL, NULL);\n\tRSA_public_encrypt(strlen(plaintext), plaintext, rivest, rsa, padding);\n\tBIO_dump_fp (stdout, (const char *)rivest, strlen(plaintext));\n\t"
}
```

Sources: [data/config/fab/rsa.json:1-4]()

---

## Template Integration Flow
The following diagram illustrates how template files are read from disk and integrated into the generated C source files prior to compilation.

```mermaid
graph TD
    sub: "Filesystem"
    A["data/config/fab/aes.json"]
    B["data/config/fab/blowfish.json"]
    C["data/config/fab/rc4.json"]
    D["data/config/fab/md5.json"]
    E["data/config/fab/rsa.json"]
    
    sub: "Generator Engine"
    F["src/generate.py"]
    
    sub: "Output Artifacts"
    G["Generated C Source Files"]

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Data flow of template ingestion and source generation.*

Sources: [data/config/fab/aes.json:1-4](), [data/config/fab/blowfish.json:1-4](), [data/config/fab/md5.json:1-4](), [data/config/fab/rc4.json:1-4](), [data/config/fab/rsa.json:1-4]()

---

