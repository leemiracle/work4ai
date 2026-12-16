<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Asymmetric Cryptography and OTBN Programs · fetched 2026-11-19 -->

# Asymmetric Cryptography and OTBN Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/crypto/drivers/otbn.c](sw/device/lib/crypto/drivers/otbn.c)
- [sw/device/lib/crypto/drivers/otbn.h](sw/device/lib/crypto/drivers/otbn.h)
- [sw/device/lib/crypto/drivers/otbn_test.c](sw/device/lib/crypto/drivers/otbn_test.c)
- [sw/device/lib/crypto/impl/ecc/BUILD](sw/device/lib/crypto/impl/ecc/BUILD)
- [sw/device/lib/crypto/impl/ecc/curve25519.c](sw/device/lib/crypto/impl/ecc/curve25519.c)
- [sw/device/lib/crypto/impl/ecc/curve25519.h](sw/device/lib/crypto/impl/ecc/curve25519.h)
- [sw/device/lib/crypto/impl/ecc/p256.c](sw/device/lib/crypto/impl/ecc/p256.c)
- [sw/device/lib/crypto/impl/ecc/p256.h](sw/device/lib/crypto/impl/ecc/p256.h)
- [sw/device/lib/crypto/impl/ecc/p384.c](sw/device/lib/crypto/impl/ecc/p384.c)
- [sw/device/lib/crypto/impl/ecc/p384.h](sw/device/lib/crypto/impl/ecc/p384.h)
- [sw/device/lib/crypto/impl/ecc_curve25519.c](sw/device/lib/crypto/impl/ecc_curve25519.c)
- [sw/device/lib/crypto/impl/ecc_p256.c](sw/device/lib/crypto/impl/ecc_p256.c)
- [sw/device/lib/crypto/impl/ecc_p384.c](sw/device/lib/crypto/impl/ecc_p384.c)
- [sw/device/lib/crypto/impl/hash.c](sw/device/lib/crypto/impl/hash.c)
- [sw/device/lib/crypto/impl/rsa.c](sw/device/lib/crypto/impl/rsa.c)
- [sw/device/lib/crypto/impl/rsa/BUILD](sw/device/lib/crypto/impl/rsa/BUILD)
- [sw/device/lib/crypto/impl/rsa/rsa_encryption.c](sw/device/lib/crypto/impl/rsa/rsa_encryption.c)
- [sw/device/lib/crypto/impl/rsa/rsa_encryption.h](sw/device/lib/crypto/impl/rsa/rsa_encryption.h)
- [sw/device/lib/crypto/impl/rsa/rsa_padding.c](sw/device/lib/crypto/impl/rsa/rsa_padding.c)
- [sw/device/lib/crypto/impl/rsa/rsa_padding.h](sw/device/lib/crypto/impl/rsa/rsa_padding.h)
- [sw/device/lib/crypto/impl/rsa/rsa_signature.c](sw/device/lib/crypto/impl/rsa/rsa_signature.c)
- [sw/device/lib/crypto/impl/rsa/rsa_signature.h](sw/device/lib/crypto/impl/rsa/rsa_signature.h)
- [sw/device/lib/crypto/impl/rsa/run_rsa.c](sw/device/lib/crypto/impl/rsa/run_rsa.c)
- [sw/device/lib/crypto/impl/rsa/run_rsa.h](sw/device/lib/crypto/impl/rsa/run_rsa.h)
- [sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.c](sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.c)
- [sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.h](sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.h)
- [sw/device/lib/crypto/impl/sha2/BUILD](sw/device/lib/crypto/impl/sha2/BUILD)
- [sw/device/lib/crypto/impl/sha2/sha256.c](sw/device/lib/crypto/impl/sha2/sha256.c)
- [sw/device/lib/crypto/impl/sha2/sha512.c](sw/device/lib/crypto/impl/sha2/sha512.c)
- [sw/device/lib/crypto/include/datatypes.h](sw/device/lib/crypto/include/datatypes.h)
- [sw/device/lib/crypto/include/ecc_curve25519.h](sw/device/lib/crypto/include/ecc_curve25519.h)
- [sw/device/lib/crypto/include/ecc_p256.h](sw/device/lib/crypto/include/ecc_p256.h)
- [sw/device/lib/crypto/include/ecc_p384.h](sw/device/lib/crypto/include/ecc_p384.h)
- [sw/device/lib/crypto/include/rsa.h](sw/device/lib/crypto/include/rsa.h)
- [sw/device/tests/crypto/ed25519_functest.c](sw/device/tests/crypto/ed25519_functest.c)
- [sw/device/tests/crypto/rsa_2048_encryption_functest.c](sw/device/tests/crypto/rsa_2048_encryption_functest.c)
- [sw/device/tests/crypto/rsa_2048_key_from_cofactor_functest.c](sw/device/tests/crypto/rsa_2048_key_from_cofactor_functest.c)
- [sw/device/tests/crypto/rsa_2048_keygen_functest.c](sw/device/tests/crypto/rsa_2048_keygen_functest.c)
- [sw/device/tests/crypto/rsa_2048_signature_functest.c](sw/device/tests/crypto/rsa_2048_signature_functest.c)
- [sw/device/tests/crypto/rsa_3072_key_from_cofactor_functest.c](sw/device/tests/crypto/rsa_3072_key_from_cofactor_functest.c)
- [sw/device/tests/crypto/rsa_4096_key_from_cofactor_functest.c](sw/device/tests/crypto/rsa_4096_key_from_cofactor_functest.c)
- [sw/device/tests/crypto/x25519_functest.c](sw/device/tests/crypto/x25519_functest.c)
- [sw/device/tests/crypto/x25519_sideload_functest.c](sw/device/tests/crypto/x25519_sideload_functest.c)
- [sw/device/tests/otbn_ecdsa_op_irq_test.c](sw/device/tests/otbn_ecdsa_op_irq_test.c)
- [sw/otbn/crypto/25519.s](sw/otbn/crypto/25519.s)
- [sw/otbn/crypto/25519_scalar.s](sw/otbn/crypto/25519_scalar.s)
- [sw/otbn/crypto/BUILD](sw/otbn/crypto/BUILD)
- [sw/otbn/crypto/boot.s](sw/otbn/crypto/boot.s)
- [sw/otbn/crypto/mldsa87/BUILD](sw/otbn/crypto/mldsa87/BUILD)
- [sw/otbn/crypto/mldsa87/README.md](sw/otbn/crypto/mldsa87/README.md)
- [sw/otbn/crypto/mldsa87/mldsa87.inc](sw/otbn/crypto/mldsa87/mldsa87.inc)
- [sw/otbn/crypto/mldsa87/mldsa87_arith.s](sw/otbn/crypto/mldsa87/mldsa87_arith.s)
- [sw/otbn/crypto/mldsa87/mldsa87_encoding.s](sw/otbn/crypto/mldsa87/mldsa87_encoding.s)
- [sw/otbn/crypto/mldsa87/mldsa87_expand.s](sw/otbn/crypto/mldsa87/mldsa87_expand.s)
- [sw/otbn/crypto/mldsa87/mldsa87_gadgets.s](sw/otbn/crypto/mldsa87/mldsa87_gadgets.s)
- [sw/otbn/crypto/mldsa87/mldsa87_mem.s](sw/otbn/crypto/mldsa87/mldsa87_mem.s)
- [sw/otbn/crypto/mldsa87/mldsa87_ntt.s](sw/otbn/crypto/mldsa87/mldsa87_ntt.s)
- [sw/otbn/crypto/mldsa87/mldsa87_ops.s](sw/otbn/crypto/mldsa87/mldsa87_ops.s)
- [sw/otbn/crypto/mldsa87/mldsa87_rounding.s](sw/otbn/crypto/mldsa87/mldsa87_rounding.s)
- [sw/otbn/crypto/mldsa87/mldsa87_sample.s](sw/otbn/crypto/mldsa87/mldsa87_sample.s)
- [sw/otbn/crypto/mldsa87/mldsa87_sign.s](sw/otbn/crypto/mldsa87/mldsa87_sign.s)
- [sw/otbn/crypto/mldsa87/mldsa87_utils.s](sw/otbn/crypto/mldsa87/mldsa87_utils.s)
- [sw/otbn/crypto/mldsa87/mldsa87_verify.s](sw/otbn/crypto/mldsa87/mldsa87_verify.s)
- [sw/otbn/crypto/mldsa87/tests/BUILD](sw/otbn/crypto/mldsa87/tests/BUILD)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.s)
- [sw/otbn/crypto/modexp.s](sw/otbn/crypto/modexp.s)
- [sw/otbn/crypto/p256_a2b.s](sw/otbn/crypto/p256_a2b.s)
- [sw/otbn/crypto/p256_base.s](sw/otbn/crypto/p256_base.s)
- [sw/otbn/crypto/p256_sign.s](sw/otbn/crypto/p256_sign.s)
- [sw/otbn/crypto/p256_verify.s](sw/otbn/crypto/p256_verify.s)
- [sw/otbn/crypto/p384_a2b.s](sw/otbn/crypto/p384_a2b.s)
- [sw/otbn/crypto/p384_b2a.s](sw/otbn/crypto/p384_b2a.s)
- [sw/otbn/crypto/p384_base_mult.s](sw/otbn/crypto/p384_base_mult.s)
- [sw/otbn/crypto/p384_curve_point_valid.s](sw/otbn/crypto/p384_curve_point_valid.s)
- [sw/otbn/crypto/p384_ecdsa_sca.s](sw/otbn/crypto/p384_ecdsa_sca.s)
- [sw/otbn/crypto/p384_isoncurve.s](sw/otbn/crypto/p384_isoncurve.s)
- [sw/otbn/crypto/p384_isoncurve_proj.s](sw/otbn/crypto/p384_isoncurve_proj.s)
- [sw/otbn/crypto/p384_keygen.s](sw/otbn/crypto/p384_keygen.s)
- [sw/otbn/crypto/p384_keygen_from_seed.s](sw/otbn/crypto/p384_keygen_from_seed.s)
- [sw/otbn/crypto/p384_scalar_mult.s](sw/otbn/crypto/p384_scalar_mult.s)
- [sw/otbn/crypto/p384_sign.s](sw/otbn/crypto/p384_sign.s)
- [sw/otbn/crypto/p384_verify.s](sw/otbn/crypto/p384_verify.s)
- [sw/otbn/crypto/rsa_key_from_cofactor.s](sw/otbn/crypto/rsa_key_from_cofactor.s)
- [sw/otbn/crypto/rsa_keygen.s](sw/otbn/crypto/rsa_keygen.s)
- [sw/otbn/crypto/rsa_modinv_f4.s](sw/otbn/crypto/rsa_modinv_f4.s)
- [sw/otbn/crypto/rsa_primality.s](sw/otbn/crypto/rsa_primality.s)
- [sw/otbn/crypto/run_curve25519.s](sw/otbn/crypto/run_curve25519.s)
- [sw/otbn/crypto/run_p256.s](sw/otbn/crypto/run_p256.s)
- [sw/otbn/crypto/run_p384.s](sw/otbn/crypto/run_p384.s)
- [sw/otbn/crypto/run_rsa.s](sw/otbn/crypto/run_rsa.s)
- [sw/otbn/crypto/run_rsa_key_from_cofactor.s](sw/otbn/crypto/run_rsa_key_from_cofactor.s)
- [sw/otbn/crypto/run_rsa_key_from_cofactor_mem.s](sw/otbn/crypto/run_rsa_key_from_cofactor_mem.s)
- [sw/otbn/crypto/run_rsa_mem.s](sw/otbn/crypto/run_rsa_mem.s)
- [sw/otbn/crypto/tests/BUILD](sw/otbn/crypto/tests/BUILD)
- [sw/otbn/crypto/tests/p256_proj_double_test.exp](sw/otbn/crypto/tests/p256_proj_double_test.exp)
- [sw/otbn/crypto/tests/p256_proj_double_test.s](sw/otbn/crypto/tests/p256_proj_double_test.s)
- [sw/otbn/crypto/tests/p384_boolean_to_arithmetic_test.hjson](sw/otbn/crypto/tests/p384_boolean_to_arithmetic_test.hjson)
- [sw/otbn/crypto/tests/p384_ecdh_shared_key_test.hjson](sw/otbn/crypto/tests/p384_ecdh_shared_key_test.hjson)
- [sw/otbn/crypto/tests/p384_ecdh_shared_key_test.s](sw/otbn/crypto/tests/p384_ecdh_shared_key_test.s)
- [sw/otbn/crypto/tests/p384_keygen_from_seed_test.hjson](sw/otbn/crypto/tests/p384_keygen_from_seed_test.hjson)
- [sw/otbn/crypto/tests/p384_scalar_mult_test.hjson](sw/otbn/crypto/tests/p384_scalar_mult_test.hjson)
- [sw/otbn/crypto/tests/p384_scalar_mult_test.s](sw/otbn/crypto/tests/p384_scalar_mult_test.s)
- [sw/otbn/crypto/tests/rsa_2048_check_modulus_negative_test.hjson](sw/otbn/crypto/tests/rsa_2048_check_modulus_negative_test.hjson)
- [sw/otbn/crypto/tests/rsa_2048_check_modulus_test.hjson](sw/otbn/crypto/tests/rsa_2048_check_modulus_test.hjson)
- [sw/otbn/crypto/tests/rsa_2048_check_modulus_test.s](sw/otbn/crypto/tests/rsa_2048_check_modulus_test.s)
- [sw/otbn/crypto/tests/x25519_test.s](sw/otbn/crypto/tests/x25519_test.s)
- [util/BUILD](util/BUILD)
- [util/dtgen/BUILD](util/dtgen/BUILD)
- [util/dtgen/__init__.py](util/dtgen/__init__.py)
- [util/dtgen/ipgen_ext.py](util/dtgen/ipgen_ext.py)
- [util/otbn_build.py](util/otbn_build.py)

</details>



This page details the asymmetric cryptography subsystem in OpenTitan, located within `sw/device/lib/crypto/` for host-side C implementations and driver wrappers, and `sw/otbn/crypto/` for OpenTitan Big Number Accelerator (OTBN) assembly programs and standalone applications. It covers RSA (2048/3072/4096), elliptic curve cryptography (ECDSA/ECDH P-256 and P-384, Curve25519/Ed25519), the ML-DSA-87 post-quantum signature scheme, and the associated OTBN build and simulation tooling.

---

## 1. Architecture Split: Ibex Host vs. OTBN Coprocessor

Asymmetric cryptographic operations are divided between the Ibex RIS-V host processor and the OTBN hardware coprocessor. The Ibex processor manages top-level API entry points, key normalization, integrity verification, padding schemes (such as PKCS#1 v1.5, PSS, and OAEP), and host-to-coprocessor data marshalling via Data Memory (DMEM) and Instruction Memory (IMEM). The OTBN coprocessor executes constant-time bignum arithmetic, field operations, scalar multiplications, and curve point validations.

```mermaid
graph TD
    subgraph "Ibex Host CPU"
        A["otcrypto_rsa_* / otcrypto_ecdsa_*"] --> B["rsa.c / ecc_p256.c / ecc_p384.c"]
        B --> C["rsa_padding.c / keyblob.c"]
        B --> D["otbn.c Driver API"]
    end

    subgraph "OTBN Coprocessor"
        D -->|"otbn_load_app()"| E["run_rsa / run_p256 / run_curve25519"]
        E --> F["IMEM / DMEM Buffers"]
        F --> G["Arith / Montmul / Modexp Units"]
    end

    Sources: [sw/device/lib/crypto/impl/rsa.c:1-165](), [sw/device/lib/crypto/impl/ecc_p256.c:1-167](), [sw/device/lib/crypto/impl/ecc/p256.c:1-110]()
```

Sources: [sw/device/lib/crypto/impl/rsa.c:1-165](), [sw/device/lib/crypto/impl/ecc_p256.c:1-167](), [sw/device/lib/crypto/impl/ecc/p256.c:1-110]()

---

## 2. RSA Implementations (2048, 3072, 4096)

RSA encryption, decryption, signature generation, and verification are implemented across `sw/device/lib/crypto/impl/rsa.c`, `sw/device/lib/crypto/impl/rsa/run_rsa.c`, and the OTBN application `run_rsa` (`sw/otbn/crypto/run_rsa.s`). 

### Host-Side Orchestration and Padding
The host driver `sw/device/lib/crypto/impl/rsa.c` maps public API types to internal sizes using `rsa_size_to_params()` and `rsa_size_from_num_words()` [sw/device/lib/crypto/impl/rsa.c:83-144]. Padding verification and encoding (such as PKCS#1 v1.5) are handled by `sw/device/lib/crypto/impl/rsa/rsa_padding.c`, which performs DER encoding lookup via `digest_info_length_get()` and constant-time comparisons using `hardened_memeq()` [sw/device/lib/crypto/impl/rsa/rsa_padding.c:29-145].

### OTBN Modexp Execution
The OTBN application `run_rsa` provides routines for modular exponentiation (`MODE_RSA_2048_MODEXP`, `MODE_RSA_3072_MODEXP`, `MODE_RSA_4096_MODEXP`) and specialized public exponent routines like exponent `F4` (`65537`) [sw/device/lib/crypto/impl/rsa/run_rsa.c:35-88]. The host waits for completion via `rsa_modexp_wait()` and checks execution status flags [sw/device/lib/crypto/impl/rsa/run_rsa.c:92-114].

```mermaid
sequenceDiagram
    participant App as Application Layer
    participant Host as rsa.c / run_rsa.c
    participant OTBN as OTBN run_rsa App

    App->>Host: otcrypto_rsa_sign() / encrypt()
    Host->>Host: rsa_padding_pkcs1v15_encode()
    Host->>OTBN: otbn_load_app(run_rsa)
    Host->>OTBN: otbn_dmem_write(n, d0/d1, inout)
    Host->>OTBN: otbn_execute()
    Note over OTBN: Constant-time Montgomery Modexp
    OTBN-->>Host: otbn_busy_wait_for_done()
    Host->>OTBN: rsa_check_otbn_status()
    OTBN-->>Host: Status OK (dmem: ok)
    Host-->>App: Operation Result
```

Sources: [sw/device/lib/crypto/impl/rsa.c:83-144](), [sw/device/lib/crypto/impl/rsa/run_rsa.c:35-114](), [sw/device/lib/crypto/impl/rsa/rsa_padding.c:29-145]()

---

## 3. Elliptic Curve Implementations

OpenTitan supports NIST curves P-256 and P-384, as well as Curve25519 (for X25519 ECDH and Ed25519 signatures).

### Curve P-256 and P-384
P-256 and P-384 implementations are structured around blinded private scalar management and OTBN app coordination:
* **P-256**: Managed by `sw/device/lib/crypto/impl/ecc_p256.c` and `sw/device/lib/crypto/impl/ecc/p256.c` [sw/device/lib/crypto/impl/ecc_p256.c:1-167], [sw/device/lib/crypto/impl/ecc/p256.c:1-118]. It loads the `run_p256` application [sw/device/lib/crypto/impl/ecc/p256.c:20-98] to perform key generation, ECDSA signing/verification, and ECDH shared secret derivation.
* **P-384**: Managed by `sw/device/lib/crypto/impl/ecc_p384.c` and `sw/device/lib/crypto/impl/ecc/p384.c` [sw/device/lib/crypto/impl/ecc_p384.c:1-89], [sw/device/lib/crypto/impl/ecc/p384.c:1-110]. It utilizes the `run_p384` OTBN application [sw/device/lib/crypto/impl/ecc/p384.c:19-110]. Hardware-backed keys use Key Manager DPE sideloading (`keymgr_dpe_generate_key_otbn`) [sw/device/lib/crypto/impl/ecc_p256.c:62-68].

```mermaid
graph TD
    subgraph "Host Drivers"
        A["ecc_p256.c"] -->|Load Shares| B["p256.c"]
        C["ecc_p384.c"] -->|Load Shares| D["p384.c"]
    end

    subgraph "OTBN Applications"
        B -->|otbn_load_app| E["run_p256 (run_p256.s)"]
        D -->|otbn_load_app| F["run_p384 (run_p384.s)"]
    end

    subgraph "OTBN Subroutines"
        E --> G["p256_base / p256_sign / p256_verify"]
        F --> H["p384_base / p384_sign / p384_verify"]
    end

    Sources: [sw/device/lib/crypto/impl/ecc_p256.c:40-68](), [sw/device/lib/crypto/impl/ecc/p256.c:90-98](), [sw/device/lib/crypto/impl/ecc/p384.c:19-110]()
```

Sources: [sw/device/lib/crypto/impl/ecc_p256.c:40-68](), [sw/device/lib/crypto/impl/ecc/p384.c:39-89](), [sw/device/lib/crypto/impl/ecc/p256.c:90-98](), [sw/device/lib/crypto/impl/ecc/p384.c:19-110]()

### Curve25519 and Ed25519
Curve25519 and Ed25519 routines are implemented in `sw/device/lib/crypto/impl/ecc_curve25519.c` and `sw/device/lib/crypto/impl/ecc/curve25519.c`, interfacing with the `run_curve25519` OTBN binary [sw/device/lib/crypto/impl/ecc/curve25519.c:18-58]. Masked scalar shares ($s_0, s_1$) and point coordinates are written to DMEM, and execution modes include `MODE_KEYGEN`, `MODE_SIGN_STAGE1`, `MODE_SIGN_STAGE2`, `MODE_VERIFY`, and `MODE_X25519` [sw/device/lib/crypto/impl/ecc/curve25519.c:50-58]. Instruction counts are verified against expected constant-time thresholds (e.g., `kModeKeygenInsCnt`) to mitigate timing side-channel attacks [sw/device/lib/crypto/impl/ecc/curve25519.c:60-78].

Sources: [sw/device/lib/crypto/impl/ecc_curve25519.c:40-109](), [sw/device/lib/crypto/impl/ecc/curve25519.c:18-78]()

---

## 4. Post-Quantum Cryptography: ML-DSA-87

OpenTitan includes preliminary post-quantum cryptographic support via an ML-DSA-87 (Module-Lattice-Based Digital Signature Algorithm, security category 5) implementation located in `sw/otbn/crypto/mldsa87/`. 

The ML-DSA-87 architecture includes:
* **Routines and Gadgets**: Polynomial arithmetic, NTT (Number Theoretic Transform), INTT, rejection sampling (`mldsa87_rej_ntt_poly`), challenge hashing, and encoding/decoding routines in `sw/otbn/crypto/mldsa87/` [sw/otbn/crypto/mldsa87/tests/BUILD:14-31].
* **Unit and NIST ACVP Tests**: Comprehensive test targets in `sw/otbn/crypto/mldsa87/tests/BUILD` validating common polynomial operations, key generation NIST ACVP vectors, and randomized NTT tests via `mldsa87_ntt_testgen` [sw/otbn/crypto/mldsa87/tests/BUILD:1-216].

Sources: [sw/otbn/crypto/mldsa87/tests/BUILD:1-216]()

---

## 5. OTBN Build Tooling and Simulation Framework

OTBN programs are built and tested using Bazel rules defined in `rules:otbn.bzl` and supported by Python build and simulation tooling (`util/otbn_build.py`).

### Testing Infrastructure
OTBN programs are validated through two primary mechanisms:
1. **Simulation Tests (`otbn_sim_test`)**: Executes assembly binaries against expected output trace files (`.exp`) or HJSON testcases [sw/otbn/crypto/tests/BUILD:9-41].
2. **Constant-Time Tests (`otbn_consttime_test`)**: Verifies that execution timing and branch paths do not depend on secret data stored in DMEM or register files [sw/otbn/crypto/tests/BUILD:42-51].

```mermaid
graph LR
    A[".s Assembly Files"] --> B["otbn_library / otbn_binary"]
    B --> C["otbn_sim_test"]
    B --> D["otbn_consttime_test"]
    C --> E["otbnsim / Verilator DV"]
    D --> F["Timing / Leakage Analysis"]

    Sources: [sw/otbn/crypto/tests/BUILD:9-51](), [sw/otbn/crypto/BUILD:9-30]()
```

Sources: [sw/otbn/crypto/tests/BUILD:9-51](), [sw/otbn/crypto/BUILD:9-30]()

---

