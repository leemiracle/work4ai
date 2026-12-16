<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Cryptographic Drivers and Symmetric Primitives · fetched 2026-11-19 -->

# Cryptographic Drivers and Symmetric Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/base/crc32.h](sw/device/lib/base/crc32.h)
- [sw/device/lib/base/hardened_memory.c](sw/device/lib/base/hardened_memory.c)
- [sw/device/lib/base/hardened_memory.h](sw/device/lib/base/hardened_memory.h)
- [sw/device/lib/base/hardened_memory_unittest.cc](sw/device/lib/base/hardened_memory_unittest.cc)
- [sw/device/lib/base/random_order.c](sw/device/lib/base/random_order.c)
- [sw/device/lib/base/random_order.h](sw/device/lib/base/random_order.h)
- [sw/device/lib/base/random_order_unittest.cc](sw/device/lib/base/random_order_unittest.cc)
- [sw/device/lib/crypto/drivers/BUILD](sw/device/lib/crypto/drivers/BUILD)
- [sw/device/lib/crypto/drivers/aes.c](sw/device/lib/crypto/drivers/aes.c)
- [sw/device/lib/crypto/drivers/aes.h](sw/device/lib/crypto/drivers/aes.h)
- [sw/device/lib/crypto/drivers/aes_test.c](sw/device/lib/crypto/drivers/aes_test.c)
- [sw/device/lib/crypto/drivers/entropy.c](sw/device/lib/crypto/drivers/entropy.c)
- [sw/device/lib/crypto/drivers/entropy.h](sw/device/lib/crypto/drivers/entropy.h)
- [sw/device/lib/crypto/drivers/entropy_kat.c](sw/device/lib/crypto/drivers/entropy_kat.c)
- [sw/device/lib/crypto/drivers/entropy_kat.h](sw/device/lib/crypto/drivers/entropy_kat.h)
- [sw/device/lib/crypto/drivers/entropy_test.c](sw/device/lib/crypto/drivers/entropy_test.c)
- [sw/device/lib/crypto/drivers/hmac.c](sw/device/lib/crypto/drivers/hmac.c)
- [sw/device/lib/crypto/drivers/hmac.h](sw/device/lib/crypto/drivers/hmac.h)
- [sw/device/lib/crypto/drivers/hmac_test.c](sw/device/lib/crypto/drivers/hmac_test.c)
- [sw/device/lib/crypto/drivers/kmac.c](sw/device/lib/crypto/drivers/kmac.c)
- [sw/device/lib/crypto/drivers/kmac.h](sw/device/lib/crypto/drivers/kmac.h)
- [sw/device/lib/crypto/drivers/kmac_test.c](sw/device/lib/crypto/drivers/kmac_test.c)
- [sw/device/lib/crypto/drivers/mock_entropy.cc](sw/device/lib/crypto/drivers/mock_entropy.cc)
- [sw/device/lib/crypto/drivers/mock_rv_core_ibex.cc](sw/device/lib/crypto/drivers/mock_rv_core_ibex.cc)
- [sw/device/lib/crypto/drivers/rv_core_ibex.c](sw/device/lib/crypto/drivers/rv_core_ibex.c)
- [sw/device/lib/crypto/drivers/rv_core_ibex.h](sw/device/lib/crypto/drivers/rv_core_ibex.h)
- [sw/device/lib/crypto/drivers/rv_core_ibex_test.c](sw/device/lib/crypto/drivers/rv_core_ibex_test.c)
- [sw/device/lib/crypto/impl/aes.c](sw/device/lib/crypto/impl/aes.c)
- [sw/device/lib/crypto/impl/aes_gcm.c](sw/device/lib/crypto/impl/aes_gcm.c)
- [sw/device/lib/crypto/impl/aes_gcm/BUILD](sw/device/lib/crypto/impl/aes_gcm/BUILD)
- [sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c](sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c)
- [sw/device/lib/crypto/impl/aes_gcm/aes_gcm.h](sw/device/lib/crypto/impl/aes_gcm/aes_gcm.h)
- [sw/device/lib/crypto/impl/aes_gcm/ghash.c](sw/device/lib/crypto/impl/aes_gcm/ghash.c)
- [sw/device/lib/crypto/impl/aes_gcm/ghash.h](sw/device/lib/crypto/impl/aes_gcm/ghash.h)
- [sw/device/lib/crypto/impl/aes_gcm/ghash_unittest.cc](sw/device/lib/crypto/impl/aes_gcm/ghash_unittest.cc)
- [sw/device/lib/crypto/impl/aes_kwp/BUILD](sw/device/lib/crypto/impl/aes_kwp/BUILD)
- [sw/device/lib/crypto/impl/aes_kwp/aes_kwp.c](sw/device/lib/crypto/impl/aes_kwp/aes_kwp.c)
- [sw/device/lib/crypto/impl/aes_kwp/aes_kwp.h](sw/device/lib/crypto/impl/aes_kwp/aes_kwp.h)
- [sw/device/lib/crypto/impl/cmac.c](sw/device/lib/crypto/impl/cmac.c)
- [sw/device/lib/crypto/impl/cmac_kdf.c](sw/device/lib/crypto/impl/cmac_kdf.c)
- [sw/device/lib/crypto/impl/cmvp.c](sw/device/lib/crypto/impl/cmvp.c)
- [sw/device/lib/crypto/impl/config.c](sw/device/lib/crypto/impl/config.c)
- [sw/device/lib/crypto/impl/drbg.c](sw/device/lib/crypto/impl/drbg.c)
- [sw/device/lib/crypto/impl/entropy_src.c](sw/device/lib/crypto/impl/entropy_src.c)
- [sw/device/lib/crypto/impl/hkdf.c](sw/device/lib/crypto/impl/hkdf.c)
- [sw/device/lib/crypto/impl/hmac.c](sw/device/lib/crypto/impl/hmac.c)
- [sw/device/lib/crypto/impl/integrity.c](sw/device/lib/crypto/impl/integrity.c)
- [sw/device/lib/crypto/impl/kats.c](sw/device/lib/crypto/impl/kats.c)
- [sw/device/lib/crypto/impl/kats.h](sw/device/lib/crypto/impl/kats.h)
- [sw/device/lib/crypto/impl/kdf_ctr.c](sw/device/lib/crypto/impl/kdf_ctr.c)
- [sw/device/lib/crypto/impl/key_transport.c](sw/device/lib/crypto/impl/key_transport.c)
- [sw/device/lib/crypto/impl/key_transport_unittest.cc](sw/device/lib/crypto/impl/key_transport_unittest.cc)
- [sw/device/lib/crypto/impl/keyblob.c](sw/device/lib/crypto/impl/keyblob.c)
- [sw/device/lib/crypto/impl/keyblob.h](sw/device/lib/crypto/impl/keyblob.h)
- [sw/device/lib/crypto/impl/keyblob_unittest.cc](sw/device/lib/crypto/impl/keyblob_unittest.cc)
- [sw/device/lib/crypto/impl/kmac.c](sw/device/lib/crypto/impl/kmac.c)
- [sw/device/lib/crypto/impl/kmac_kdf.c](sw/device/lib/crypto/impl/kmac_kdf.c)
- [sw/device/lib/crypto/impl/mock_state.cc](sw/device/lib/crypto/impl/mock_state.cc)
- [sw/device/lib/crypto/impl/self_integrity.c](sw/device/lib/crypto/impl/self_integrity.c)
- [sw/device/lib/crypto/impl/sha2.c](sw/device/lib/crypto/impl/sha2.c)
- [sw/device/lib/crypto/impl/sha3.c](sw/device/lib/crypto/impl/sha3.c)
- [sw/device/lib/crypto/impl/state.c](sw/device/lib/crypto/impl/state.c)
- [sw/device/lib/crypto/impl/state.h](sw/device/lib/crypto/impl/state.h)
- [sw/device/lib/crypto/impl/status.h](sw/device/lib/crypto/impl/status.h)
- [sw/device/lib/crypto/impl/status_unittest.cc](sw/device/lib/crypto/impl/status_unittest.cc)
- [sw/device/lib/crypto/include/aes.h](sw/device/lib/crypto/include/aes.h)
- [sw/device/lib/crypto/include/aes_gcm.h](sw/device/lib/crypto/include/aes_gcm.h)
- [sw/device/lib/crypto/include/api_config.bzl](sw/device/lib/crypto/include/api_config.bzl)
- [sw/device/lib/crypto/include/cmac.h](sw/device/lib/crypto/include/cmac.h)
- [sw/device/lib/crypto/include/cmvp.h](sw/device/lib/crypto/include/cmvp.h)
- [sw/device/lib/crypto/include/config.h](sw/device/lib/crypto/include/config.h)
- [sw/device/lib/crypto/include/drbg.h](sw/device/lib/crypto/include/drbg.h)
- [sw/device/lib/crypto/include/entropy_src.h](sw/device/lib/crypto/include/entropy_src.h)
- [sw/device/lib/crypto/include/hkdf.h](sw/device/lib/crypto/include/hkdf.h)
- [sw/device/lib/crypto/include/hmac.h](sw/device/lib/crypto/include/hmac.h)
- [sw/device/lib/crypto/include/integrity.h](sw/device/lib/crypto/include/integrity.h)
- [sw/device/lib/crypto/include/kdf_ctr.h](sw/device/lib/crypto/include/kdf_ctr.h)
- [sw/device/lib/crypto/include/key_transport.h](sw/device/lib/crypto/include/key_transport.h)
- [sw/device/lib/crypto/include/kmac.h](sw/device/lib/crypto/include/kmac.h)
- [sw/device/lib/crypto/include/kmac_kdf.h](sw/device/lib/crypto/include/kmac_kdf.h)
- [sw/device/lib/crypto/include/self_integrity.h](sw/device/lib/crypto/include/self_integrity.h)
- [sw/device/lib/crypto/include/sha2.h](sw/device/lib/crypto/include/sha2.h)
- [sw/device/lib/crypto/include/sha3.h](sw/device/lib/crypto/include/sha3.h)
- [sw/device/silicon_creator/lib/drivers/mock_rnd.cc](sw/device/silicon_creator/lib/drivers/mock_rnd.cc)
- [sw/device/silicon_creator/lib/drivers/rnd.c](sw/device/silicon_creator/lib/drivers/rnd.c)
- [sw/device/tests/crypto/aes_functest.c](sw/device/tests/crypto/aes_functest.c)
- [sw/device/tests/crypto/aes_gcm_functest.c](sw/device/tests/crypto/aes_gcm_functest.c)
- [sw/device/tests/crypto/aes_gcm_testutils.c](sw/device/tests/crypto/aes_gcm_testutils.c)
- [sw/device/tests/crypto/aes_gcm_timing_functest.c](sw/device/tests/crypto/aes_gcm_timing_functest.c)
- [sw/device/tests/crypto/aes_kwp_functest.c](sw/device/tests/crypto/aes_kwp_functest.c)
- [sw/device/tests/crypto/aes_kwp_kat_functest.c](sw/device/tests/crypto/aes_kwp_kat_functest.c)
- [sw/device/tests/crypto/aes_kwp_sideload_functest.c](sw/device/tests/crypto/aes_kwp_sideload_functest.c)
- [sw/device/tests/crypto/cmac_functest.c](sw/device/tests/crypto/cmac_functest.c)
- [sw/device/tests/crypto/cryptotest/firmware/aes.c](sw/device/tests/crypto/cryptotest/firmware/aes.c)
- [sw/device/tests/crypto/cryptotest/firmware/aes_gcm.c](sw/device/tests/crypto/cryptotest/firmware/aes_gcm.c)
- [sw/device/tests/crypto/cryptotest/firmware/hkdf.c](sw/device/tests/crypto/cryptotest/firmware/hkdf.c)
- [sw/device/tests/crypto/cryptotest/firmware/hkdf_otbn.c](sw/device/tests/crypto/cryptotest/firmware/hkdf_otbn.c)
- [sw/device/tests/crypto/cryptotest/firmware/hmac.c](sw/device/tests/crypto/cryptotest/firmware/hmac.c)
- [sw/device/tests/crypto/cryptotest/firmware/kdf.c](sw/device/tests/crypto/cryptotest/firmware/kdf.c)
- [sw/device/tests/crypto/cryptotest/firmware/kmac.c](sw/device/tests/crypto/cryptotest/firmware/kmac.c)
- [sw/device/tests/crypto/drbg_functest.c](sw/device/tests/crypto/drbg_functest.c)
- [sw/device/tests/crypto/ecdsa_p256_verify_functest.c](sw/device/tests/crypto/ecdsa_p256_verify_functest.c)
- [sw/device/tests/crypto/hkdf_functest.c](sw/device/tests/crypto/hkdf_functest.c)
- [sw/device/tests/crypto/hkdf_otbn_masked_functest.c](sw/device/tests/crypto/hkdf_otbn_masked_functest.c)
- [sw/device/tests/crypto/hmac_functest.c](sw/device/tests/crypto/hmac_functest.c)
- [sw/device/tests/crypto/hmac_multistream_functest.c](sw/device/tests/crypto/hmac_multistream_functest.c)
- [sw/device/tests/crypto/hmac_sha256_functest.c](sw/device/tests/crypto/hmac_sha256_functest.c)
- [sw/device/tests/crypto/hmac_sha384_functest.c](sw/device/tests/crypto/hmac_sha384_functest.c)
- [sw/device/tests/crypto/hmac_sha512_functest.c](sw/device/tests/crypto/hmac_sha512_functest.c)
- [sw/device/tests/crypto/kats_functest.c](sw/device/tests/crypto/kats_functest.c)
- [sw/device/tests/crypto/kdf_hmac_ctr_functest.c](sw/device/tests/crypto/kdf_hmac_ctr_functest.c)
- [sw/device/tests/crypto/kdf_kmac_functest.c](sw/device/tests/crypto/kdf_kmac_functest.c)
- [sw/device/tests/crypto/kdf_kmac_sideload_functest.c](sw/device/tests/crypto/kdf_kmac_sideload_functest.c)
- [sw/device/tests/crypto/kmac_functest.c](sw/device/tests/crypto/kmac_functest.c)
- [sw/device/tests/crypto/kmac_sideload_functest.c](sw/device/tests/crypto/kmac_sideload_functest.c)
- [sw/device/tests/crypto/rsa_3072_encryption_functest.c](sw/device/tests/crypto/rsa_3072_encryption_functest.c)
- [sw/device/tests/crypto/rsa_4096_encryption_functest.c](sw/device/tests/crypto/rsa_4096_encryption_functest.c)
- [sw/device/tests/crypto/sha256_functest.c](sw/device/tests/crypto/sha256_functest.c)
- [sw/device/tests/crypto/sha384_functest.c](sw/device/tests/crypto/sha384_functest.c)
- [sw/device/tests/crypto/sha512_functest.c](sw/device/tests/crypto/sha512_functest.c)
- [sw/device/tests/crypto/stateful_kats_functest.c](sw/device/tests/crypto/stateful_kats_functest.c)
- [sw/device/tests/crypto/status_functest.c](sw/device/tests/crypto/status_functest.c)
- [sw/device/tests/crypto/symmetric_keygen_functest.c](sw/device/tests/crypto/symmetric_keygen_functest.c)

</details>



## Purpose and Scope

This page details the low-level hardware drivers and symmetric cryptographic primitive implementations that form the foundation of the OpenTitan cryptography library (`cryptolib`). These components provide direct, register-level control over hardware IP blocks (`hmac`, `kmac`, `aes`, `keymgr_dpe`, `entropy`, `otbn`, `rv_core_ibex`) and compose them into robust symmetric primitives and key management pipelines (`hash.c`, `mac.c`, `sha2.c`, `sha3.c`, AES modes, AES-GCM, AES-KWP, HKDF, KDF, key transport, and keyblob handling).

Each driver enforces strict security invariants, including hardware entropy complex verification, key integrity checks, multi-share masking, and side-channel analysis (SCA) / fault injection (FI) countermeasures using hardened memory utilities.

For the higher-level public API (`otcrypto_*`) that wraps these drivers, see [Cryptography Library (cryptolib)](#4.2). For hardware IP specifications, see [Hardware IP Blocks](#3.2). All driver source files reside under `sw/device/lib/crypto/drivers/` and `sw/device/lib/crypto/impl/`.

Sources: 
[sw/device/lib/crypto/drivers/BUILD:1-73](), 
[sw/device/lib/crypto/impl/aes.c:1-53]()

---

## Driver Layer Architecture and Hardened Memory Utilities

The cryptolib architecture separates public interfaces (`include/`), implementation and composition logic (`impl/`), and low-level hardware abstraction (`drivers/`). To protect against fault injection and side-channel leakage, cryptographic state and operations rely heavily on hardened memory utilities (`sw/device/lib/base/hardened_memory.h`) and hardened boolean checks (`sw/device/lib/base/hardened.h`).

### Hardened Memory Utilities
- `hardened_memcpy`: Secure memory copy routine designed to minimize timing variations.
- `hardened_memshred`: Overwrites sensitive memory buffers (such as key shares and intermediate states) with random or zero data.
- `hardened_xor_in_place`: Performs secure in-place XOR operations on blinded key shares or state vectors.

**Diagram: Natural Language to Code Entity Mapping: Cryptolib Stack & Hardened Utilities**

```mermaid
graph TD
    subgraph "Public API Layer (include/)"
        A1["otcrypto_aes_encrypt()\nsw/device/lib/crypto/include/aes.h"]
        A2["otcrypto_kmac()\nsw/device/lib/crypto/include/kmac.h"]
    end

    subgraph "Implementation & Composition Layer (impl/)"
        B1["aes_key_construct()\nsw/device/lib/crypto/impl/aes.c"]
        B2["hmac_key_construct()\nsw/device/lib/crypto/impl/hmac.c"]
        B3["otcrypto_symmetric_keygen()\nsw/device/lib/crypto/impl/key_transport.c"]
    end

    subgraph "Hardware Driver Layer (drivers/)"
        C1["aes_write_key()\nsw/device/lib/crypto/drivers/aes.c"]
        C2["hmac_idle_wait()\nsw/device/lib/crypto/drivers/hmac.c"]
        C3["kmac_base()\nsw/device/lib/crypto/drivers/kmac.c"]
    end

    subgraph "Hardened Base Utilities (base/)"
        D1["hardened_memshred()\nsw/device/lib/base/hardened_memory.h"]
        D2["hardened_memcpy()\nsw/device/lib/base/hardened_memory.h"]
        D3["launder32()\nsw/device/lib/base/hardened.h"]
    end

    A1 --> B1
    A2 --> B2
    B1 --> C1
    B2 --> C2
    B3 --> D1
    C1 --> D2
    C1 --> D3
```

Sources: 
[sw/device/lib/crypto/impl/aes.c:47-138](), 
[sw/device/lib/crypto/drivers/aes.c:100-133](), 
[sw/device/lib/crypto/impl/hmac.c:82-166]()

---

## Low-Level Hardware Drivers

### HMAC Driver
**Files:** `sw/device/lib/crypto/drivers/hmac.c`, `hmac.h`

The HMAC driver controls the `hmac` hardware IP, supporting SHA-2 (SHA-256, SHA-384, SHA-512) and HMAC message authentication. It manages register-level configurations such as key swapping (`HMAC_CFG_KEY_SWAP_BIT`), digest swapping (`HMAC_CFG_DIGEST_SWAP_BIT`), and polling the `HMAC_STATUS` register for idle and error conditions [sw/device/lib/crypto/drivers/hmac.c:129-146].

- `hmac_idle_wait`: Polls `HMAC_STATUS` with a strict timeout (`kNumIterTimeout = 200`) to ensure hardware is idle and free of fatal errors [sw/device/lib/crypto/drivers/hmac.c:129-146].
- `hmac_context_wipe`: Erases sensitive stack context structures using random values fetched via `ibex_rnd32_read` [sw/device/lib/crypto/drivers/hmac.c:310-330].

Sources: 
[sw/device/lib/crypto/drivers/hmac.c:1-146](), 
[sw/device/lib/crypto/drivers/hmac.h:1-91]()

### KMAC Driver
**Files:** `sw/device/lib/crypto/drivers/kmac.c`, `kmac.h`

The KMAC driver interfaces with the Keccak-based `kmac` hardware IP, supporting SHA-3, SHAKE, cSHAKE, and KMAC operations.
- `kmac_base`: Resolves the primary register block address using device table queries (`dt_kmac_primary_reg_block`) [sw/device/lib/crypto/drivers/kmac.c:68-70].
- Key management: Handles two-share blinded keys (`KEY_SHARE0` and `KEY_SHARE1` multi-registers) or sideloaded keys via the key manager [sw/device/lib/crypto/drivers/kmac.c:87-147].

Sources: 
[sw/device/lib/crypto/drivers/kmac.c:1-70](), 
[sw/device/lib/crypto/drivers/kmac.h:1-67]()

### AES Driver
**Files:** `sw/device/lib/crypto/drivers/aes.c`, `aes.h`

The AES driver controls the `aes` block cipher hardware engine supporting ECB, CBC, CFB, OFB, and CTR modes.
- `aes_write_key`: Programs 128-, 192-, or 256-bit two-share keys into `KEY_SHARE0` and `KEY_SHARE1` registers after shredding local buffers with `hardened_memshred` [sw/device/lib/crypto/drivers/aes.c:100-133].
- `compute_ctrl_reg`: Constructs shadow-register configuration values for operation (encrypt/decrypt), sideloading, and cipher mode [sw/device/lib/crypto/drivers/aes.c:142-186].

Sources: 
[sw/device/lib/crypto/drivers/aes.c:1-186](), 
[sw/device/lib/crypto/drivers/aes.h:1-82]()

### Key Manager DPE Driver
**Files:** `sw/device/lib/crypto/drivers/keymgr_dpe.c`, `keymgr_dpe.h`

The Key Manager DPE driver interacts with the `keymgr` IP block to derive, manage, and sideload hardware keys into AES, KMAC, and OTBN. It validates diversification inputs, coordinates key generation states, and provides secure slot clearing (`keymgr_dpe_sideload_clear_aes`, `keymgr_dpe_sideload_clear_kmac`, `keymgr_dpe_sideload_clear_otbn`).

Sources: 
[sw/device/lib/crypto/impl/aes.c:55-63](), 
[sw/device/lib/crypto/impl/config.c:121-123]()

### Entropy Complex Driver
**Files:** `sw/device/lib/crypto/drivers/entropy.c`, `entropy.h`

Manages the `entropy_src`, `csrng`, `edn0`, and `edn1` hardware blocks. It configures health test thresholds (adaptive proportion, repetition count, bucket, markov tests), seeding parameters, and FIPS compliance flags required before cryptographic operations [sw/device/lib/crypto/drivers/entropy.c:152-233].

Sources: 
[sw/device/lib/crypto/drivers/entropy.c:1-233]()

### OTBN and RV Core Ibex Drivers
**Files:** `sw/device/lib/crypto/drivers/otbn.c`, `rv_core_ibex.c`

- **OTBN Driver**: Manages the OpenTitan Big Number Accelerator (`otbn`), loading microcode and data into DMEM/IMEM, starting execution, and polling status registers.
- **RV Core Ibex Driver**: Manages CPU-specific security configurations, such as enabling data-independent timing, dummy instructions, and fetching random entropy words (`ibex_rnd32_read`) [sw/device/lib/crypto/impl/config.c:39-65].

Sources: 
[sw/device/lib/crypto/impl/config.c:24-88](), 
[sw/device/lib/crypto/impl/hmac.c:137]()

---

## Composition and Symmetric Primitives

### Hash and MAC Composition (`hash.c`, `mac.c`, `sha2.c`, `sha3.c`)
Higher-level implementation files compose the low-level `hmac` and `kmac` drivers into standardized cryptographic interfaces:
- `sha2.c`: Wraps the HMAC driver's SHA-2 modes (`hmac_hash_sha256/384/512`) into standard streaming and one-shot hashing APIs [sw/device/lib/crypto/impl/hmac.c:33-65].
- `sha3.c`: Wraps KMAC driver functions for SHA-3 and SHAKE/cSHAKE XOF operations.
- `mac.c`: Implements HMAC authentication modes, utilizing redundant execution paths when security level is set to high to thwart fault injection [sw/device/lib/crypto/impl/hmac.c:125-146].

Sources: 
[sw/device/lib/crypto/impl/hmac.c:1-166]()

### AES Modes and AES-GCM / AES-KWP
- **AES Modes (ECB, CBC, CFB, OFB, CTR)**: Implemented in `sw/device/lib/crypto/impl/aes.c`, which constructs keys (`aes_key_construct`), checks integrity, handles sideloading via Key Manager DPE, and executes block cipher updates [sw/device/lib/crypto/impl/aes.c:47-138].
- **AES-GCM**: Implemented in `sw/device/lib/crypto/impl/aes_gcm/` and `aes_gcm.c`, combining CTR encryption with GHASH authentication. It includes fault-injection countermeasures such as double-encryption verification (encrypt, verify control registers, decrypt, and check equality) [sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c:105-146].
- **AES-KWP (Key Wrap with Padding)**: Implemented in `sw/device/lib/crypto/impl/aes_kwp/aes_kwp.c`, providing NIST SP 800-38F key wrapping and unwrapping services using underlying AES block operations.

Sources: 
[sw/device/lib/crypto/impl/aes.c:1-138](), 
[sw/device/lib/crypto/impl/aes_gcm.c:1-175](), 
[sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c:105-146]()

**Diagram: Natural Language to Code Entity Mapping: AES-GCM & Symmetric Composition**

```mermaid
graph TD
    subgraph "Public API Layer"
        P1["otcrypto_aes_gcm_encrypt()\nsw/device/lib/crypto/include/aes_gcm.h"]
        P2["otcrypto_aes_encrypt()\nsw/device/lib/crypto/include/aes.h"]
    end

    subgraph "Symmetric Implementation Layer"
        S1["aes_encrypt_block()\nsw/device/lib/crypto/impl/aes_gcm/aes_gcm.c"]
        S2["gctr_process_block()\nsw/device/lib/crypto/impl/aes_gcm/aes_gcm.c"]
        S3["aes_key_construct()\nsw/device/lib/crypto/impl/aes.c"]
    end

    subgraph "Hardware Driver Layer"
        D1["aes_encrypt_begin()\nsw/device/lib/crypto/drivers/aes.c"]
        D2["aes_update()\nsw/device/lib/crypto/drivers/aes.c"]
        D3["aes_end()\nsw/device/lib/crypto/drivers/aes.c"]
    end

    P1 --> S1
    P1 --> S2
    P2 --> S3
    S1 --> D1
    S1 --> D2
    S1 --> D3
    S2 --> D1
    S3 --> D1
```

Sources: 
[sw/device/lib/crypto/impl/aes.c:47-138](), 
[sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c:105-167]()

---

## Key Management, Transport, and Keyblob Handling

### Keyblob and Key Transport (`key_transport.c`, `keyblob.c`)
Symmetric and asymmetric keys in cryptolib are wrapped inside `otcrypto_blinded_key_t` structures containing encrypted or shared key material (`keyblob`), configuration metadata, and a checksum for integrity verification.
- `otcrypto_symmetric_keygen`: Uses the DRBG subsystem (`otcrypto_drbg_instantiate`, `otcrypto_drbg_generate`) to populate multi-share keyblobs with fresh pseudorandom bits [sw/device/lib/crypto/impl/key_transport.c:25-72].
- `keyblob_to_shares`: Extracts and unmasks key share pointers after validating key integrity [sw/device/lib/crypto/impl/aes.c:69-73].
- `otcrypto_hw_backed_keygen`: Interacts with Key Manager DPE (`keymgr_dpe_generate_key_sw`) to produce software-accessible or sideloaded hardware-backed keys [sw/device/lib/crypto/impl/key_transport.c:143-182].

Sources: 
[sw/device/lib/crypto/impl/key_transport.c:1-182]()

### HKDF and KDF (Key Derivation Functions)
- **HKDF**: Implemented in `sw/device/lib/crypto/impl/hkdf.c`, providing HMAC-based key derivation (Extract and Expand steps).
- **KDF Counter Mode & KMAC KDF**: Implemented in `sw/device/lib/crypto/impl/kdf_ctr.c` and `kmac_kdf.c`, utilizing underlying HMAC and KMAC drivers to expand keys according to NIST SP 800-56C and NIST SP 800-108 standards.

Sources: 
[sw/device/lib/crypto/impl/drbg.c:1-187]()

---

## Build Targets and Testing

All symmetric drivers and composition libraries are compiled via Bazel under `sw/device/lib/crypto/drivers/BUILD`:
- `:aes`: AES driver and test target `:aes_test` [sw/device/lib/crypto/drivers/BUILD:95-135].
- `:kmac`: KMAC driver and test target `:kmac_test` [sw/device/lib/crypto/drivers/BUILD:180-223].
- `:keymgr_dpe`: Key Manager DPE driver and test target `:keymgr_dpe_test` [sw/device/lib/crypto/drivers/BUILD:137-178].
- Test environments include `EARLGREY_TEST_ENVS` and Verilator simulation targets [sw/device/lib/crypto/drivers/BUILD:33-39].

Sources: 
[sw/device/lib/crypto/drivers/BUILD:33-223]()

---

