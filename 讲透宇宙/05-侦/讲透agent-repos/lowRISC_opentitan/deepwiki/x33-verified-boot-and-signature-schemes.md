<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Verified Boot and Signature Schemes · fetched 2026-11-19 -->

# Verified Boot and Signature Schemes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apt-requirements.txt](apt-requirements.txt)
- [ci/scripts/show-env.sh](ci/scripts/show-env.sh)
- [doc/getting_started/unofficial/fedora.md](doc/getting_started/unofficial/fedora.md)
- [hw/top_darjeeling/BUILD](hw/top_darjeeling/BUILD)
- [hw/top_darjeeling/dv/verilator/BUILD](hw/top_darjeeling/dv/verilator/BUILD)
- [hw/top_darjeeling/dv/verilator/chip_sim_tb.cc](hw/top_darjeeling/dv/verilator/chip_sim_tb.cc)
- [hw/top_darjeeling/sw/BUILD](hw/top_darjeeling/sw/BUILD)
- [hw/top_darjeeling/sw/dt/BUILD](hw/top_darjeeling/sw/dt/BUILD)
- [hw/top_darjeeling/sw/dt/sim_dv.c](hw/top_darjeeling/sw/dt/sim_dv.c)
- [hw/top_earlgrey/BUILD](hw/top_earlgrey/BUILD)
- [rules/manifest.bzl](rules/manifest.bzl)
- [rules/opentitan/cc.bzl](rules/opentitan/cc.bzl)
- [rules/opentitan/exec_env.bzl](rules/opentitan/exec_env.bzl)
- [rules/opentitan/fpga.bzl](rules/opentitan/fpga.bzl)
- [rules/opentitan/keyutils.bzl](rules/opentitan/keyutils.bzl)
- [rules/opentitan/legacy.bzl](rules/opentitan/legacy.bzl)
- [rules/opentitan/silicon.bzl](rules/opentitan/silicon.bzl)
- [rules/opentitan/sim_dv.bzl](rules/opentitan/sim_dv.bzl)
- [rules/opentitan/sim_verilator.bzl](rules/opentitan/sim_verilator.bzl)
- [rules/opentitan/transform.bzl](rules/opentitan/transform.bzl)
- [rules/ownership.bzl](rules/ownership.bzl)
- [rules/signing.bzl](rules/signing.bzl)
- [signing/BUILD](signing/BUILD)
- [sw/device/silicon_creator/lib/manifest.h](sw/device/silicon_creator/lib/manifest.h)
- [sw/device/silicon_creator/lib/ownership/keys/dummy/BUILD](sw/device/silicon_creator/lib/ownership/keys/dummy/BUILD)
- [sw/device/silicon_creator/lib/ownership/keys/fake/BUILD](sw/device/silicon_creator/lib/ownership/keys/fake/BUILD)
- [sw/device/silicon_creator/lib/ownership/mock_owner_verify.cc](sw/device/silicon_creator/lib/ownership/mock_owner_verify.cc)
- [sw/device/silicon_creator/lib/ownership/mock_owner_verify.h](sw/device/silicon_creator/lib/ownership/mock_owner_verify.h)
- [sw/device/silicon_creator/lib/ownership/owner_verify.h](sw/device/silicon_creator/lib/ownership/owner_verify.h)
- [sw/device/silicon_creator/lib/ownership/testdata/dummy_owner.json5](sw/device/silicon_creator/lib/ownership/testdata/dummy_owner.json5)
- [sw/device/silicon_creator/rom/e2e/BUILD](sw/device/silicon_creator/rom/e2e/BUILD)
- [sw/device/silicon_creator/rom/e2e/presigned_images/BUILD](sw/device/silicon_creator/rom/e2e/presigned_images/BUILD)
- [sw/device/silicon_creator/rom/keys/unauthorized/ecdsa/BUILD](sw/device/silicon_creator/rom/keys/unauthorized/ecdsa/BUILD)
- [sw/device/silicon_creator/rom/keys/unauthorized/spx/BUILD](sw/device/silicon_creator/rom/keys/unauthorized/spx/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/ownership/owner_transfer_inplace.c](sw/device/silicon_creator/rom_ext/e2e/ownership/owner_transfer_inplace.c)
- [sw/device/silicon_creator/rom_ext/sival/keys/BUILD](sw/device/silicon_creator/rom_ext/sival/keys/BUILD)
- [sw/device/silicon_creator/rom_ext/sival/keys/README.md](sw/device/silicon_creator/rom_ext/sival/keys/README.md)
- [sw/device/silicon_creator/rom_ext/sival/keys/appkey_dev_0.der](sw/device/silicon_creator/rom_ext/sival/keys/appkey_dev_0.der)
- [sw/device/silicon_creator/rom_ext/sival/keys/appkey_prod_0.der](sw/device/silicon_creator/rom_ext/sival/keys/appkey_prod_0.der)
- [sw/host/opentitanlib/src/image/image.rs](sw/host/opentitanlib/src/image/image.rs)
- [sw/host/opentitanlib/src/image/manifest.rs](sw/host/opentitanlib/src/image/manifest.rs)
- [sw/host/opentitanlib/src/image/manifest_def.rs](sw/host/opentitanlib/src/image/manifest_def.rs)
- [sw/host/opentitanlib/src/image/manifest_ext.rs](sw/host/opentitanlib/src/image/manifest_ext.rs)
- [sw/host/opentitanlib/src/util/file.rs](sw/host/opentitanlib/src/util/file.rs)
- [sw/host/opentitanlib/testdata/image/manifest.hjson](sw/host/opentitanlib/testdata/image/manifest.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_ext.hjson](sw/host/opentitanlib/testdata/image/manifest_ext.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_missing.hjson](sw/host/opentitanlib/testdata/image/manifest_missing.hjson)
- [sw/host/opentitantool/src/command/bootstrap.rs](sw/host/opentitantool/src/command/bootstrap.rs)
- [sw/host/opentitantool/src/command/ecdsa.rs](sw/host/opentitantool/src/command/ecdsa.rs)
- [sw/host/opentitantool/src/command/image.rs](sw/host/opentitantool/src/command/image.rs)
- [sw/host/opentitantool/src/command/spx.rs](sw/host/opentitantool/src/command/spx.rs)
- [sw/host/provisioning/orchestrator/tests/transition.bzl](sw/host/provisioning/orchestrator/tests/transition.bzl)
- [util/sh/scripts/BUILD](util/sh/scripts/BUILD)
- [yum-requirements.txt](yum-requirements.txt)

</details>



## Purpose and Scope

This page documents the verified boot process and cryptographic signature schemes used by `ROM_EXT` (the second-stage bootloader) to authenticate owner firmware before execution. It covers signature verification algorithms (ECDSA P-256, RSA, SPHINCS+, and ML-DSA-87 post-quantum extensions), key management through the owner application keyring, hardware acceleration via OTBN, and the integration with the manifest system.

For information about the `ROM_EXT` boot policy and slot selection, see [First-Stage ROM](#4.1.1) [sw/device/silicon_creator/rom/e2e/BUILD]()]. For details on the cryptography library's API and key blinding, see [Cryptography Library (cryptolib)](#4.2). For OTBN boot services in general (including attestation key generation), see [Silicon Creator Libraries and Drivers](#4.3).

Sources: [sw/device/silicon_creator/lib/manifest.h](), [sw/host/opentitanlib/src/image/manifest.rs]()

## Signature Verification Overview

`ROM_EXT` supports multiple signature schemes to balance security, performance, and quantum-resistance:

| Scheme | Algorithm | Key Size | Signature Size | Use Case |
|--------|-----------|----------|----------------|----------|
| **ECDSA P-256** | Elliptic Curve DSA | 256-bit | 512-bit (r,s) | Primary scheme, OTBN-accelerated |
| **RSA** | RSA PKCS#1 v1.5 | 3072-bit | 3072-bit | Alternative primary scheme |
| **Hybrid ECDSA/SPX+** | ECDSA + SPHINCS+ | 256-bit + 1056-bit | 512-bit + 17088-bit | Post-quantum resistant (SHAKE/SHA2) |
| **Hybrid ECDSA/ML-DSA** | ECDSA + ML-DSA-87 | 256-bit + 2592-bit | 512-bit + 4627-bit | Post-quantum resistant (FIPS-204) |

The verification process validates both the signature and that the signing key is present in the owner application keyring configured in OTP or flash info pages.

Sources: [sw/device/silicon_creator/lib/manifest.h](), [sw/host/opentitantool/src/command/image.rs:117-170]()

## Signature Verification Flow

Diagram: Signature Verification Code Execution Flow
```mermaid
graph TD
    Start["rom_ext_main() / rom_ext_verify()"] --> ComputeKeyID["ComputeKeyIDFromManifest()"]
    ComputeKeyID --> CheckExt["manifest_ext_get_spx_key() / mldsa"]
    CheckExt --> FindKey["owner_keyring_find_key()"]
    
    FindKey --> HashConstraints["hmac_sha256_init() / usage_constraints"]
    HashConstraints --> HashImage["hmac_sha256_update(digest_region)"]
    HashImage --> Finalize["hmac_sha256_final(&act_digest)"]
    
    Finalize --> CheckAlg{Key Algorithm Type}
    CheckAlg -->|ECDSA| ECDSAVerify["sigverify_ecdsa_p256_verify()"]
    CheckAlg -->|RSA| RSAVerify["sigverify_rsa_verify()"]
    CheckAlg -->|Hybrid| StartOTBN["sigverify_ecdsa_p256_start()"]
    
    StartOTBN --> RunIbex["rom_ext_spx_verify() / mldsa_verify()"]
    RunIbex --> FinishOTBN["sigverify_ecdsa_p256_finish()"]
    FinishOTBN --> CombineResult["Check both verifications == OK"]
    
    ECDSAVerify --> Result[Return Verification Status]
    RSAVerify --> Result
    CombineResult --> Result
    
    style Start fill:none
    style Result fill:none
    style FindKey fill:none
    style CheckAlg fill:none
```

Sources: [sw/device/silicon_creator/lib/manifest.h](), [sw/host/opentitanlib/src/image/manifest.rs:1-73]()

## Key Data Structures

### Manifest Signature Fields

The `manifest_t` structure contains the signature and public key information as defined in `sw/device/silicon_creator/lib/manifest.h` and mirrored in `sw/host/opentitanlib/src/image/manifest.rs`.

```mermaid
graph LR
    subgraph "manifest_t"
        Sig["signature (SigverifyBuffer)"]
        ResSig["reserved_signature (160B)"]
        Usage["usage_constraints (ManifestUsageConstraints)"]
        PubKey["pub_key (SigverifyBuffer)"]
        Exts["extensions (ManifestExtTable)"]
    end
    
    subgraph "Manifest Extensions"
        SPXKey["MANIFEST_EXT_ID_SPX_KEY"]
        SPXSig["MANIFEST_EXT_ID_SPX_SIGNATURE"]
        MLDSAKey["MANIFEST_EXT_ID_MLDSA87_KEY"]
        MLDSASig["MANIFEST_EXT_ID_MLDSA87_SIGNATURE"]
    end
    
    Exts --> SPXKey
    Exts --> SPXSig
    Exts --> MLDSAKey
    Exts --> MLDSASig
```

Sources: [sw/device/silicon_creator/lib/manifest.h:1-208](), [sw/host/opentitanlib/src/image/manifest.rs:93-120]()

## ECDSA P-256 Signature Verification

ECDSA signature verification is a primary authentication mechanism, hardware-accelerated by OTBN.

### Verification Process

The verification operates in two phases:
1. **Start Phase** (`sigverify_ecdsa_p256_start`): Loads the OTBN boot app, writes signature components `r` and `s`, public key coordinates `x` and `y`, and the message digest into OTBN DMEM, then starts execution [sw/host/opentitanlib/src/image/image.rs:79-106]().
2. **Finish Phase** (`sigverify_ecdsa_p256_finish`): Polls for completion, reads the recovered `r` value from DMEM, and performs a constant-time comparison against the signature `r` value [sw/host/opentitanlib/src/image/image.rs:97-106]().

Sources: [sw/host/opentitanlib/src/image/image.rs:79-135]()

## Hybrid and Post-Quantum Signature Verification

Hybrid signatures combine ECDSA with post-quantum algorithms such as SPHINCS+ or ML-DSA-87 (FIPS-204). 

### Verification Execution Model

During hybrid verification, the Ibex CPU executes the post-quantum signature check (`rom_ext_spx_verify` or `mldsa87_verify`) concurrently while OTBN computes the ECDSA P-256 verification. Both verifications must succeed for the image to be authenticated.

Sources: [sw/host/opentitanlib/src/image/image.rs:108-135]()

## OTBN Boot Services Integration

Diagram: OTBN Boot Services Data Flow
```mermaid
graph TB
    subgraph "Host Code / ROM_EXT"
        LoadApp["otbn_boot_app_load()"] --> WriteData["Write mode, msg, keys, sig to DMEM"]
        WriteData --> ExecStart["sc_otbn_execute_start()"]
    end
    
    subgraph "OTBN Hardware"
        ExecStart --> IMEM["IMEM Instruction Memory"]
        ExecStart --> DMEM["DMEM Data Memory"]
        IMEM --> Core["OTBN Execution Core"]
        DMEM --> Core
    end
    
    subgraph "Output Collection"
        Core --> Poll["Poll OTBN_INTR_STATE"]
        Poll --> ReadResults["Read ok flag and recovered r"]
    end
```

Sources: [sw/host/opentitantool/src/command/image.rs:1-80](), [sw/host/opentitanlib/src/image/image.rs:1-135]()

## Presigned Images and Signing Workflow

The build system can generate presigned images which embed manifests and public keys while leaving signature fields blank for offline or HSM signing.

```mermaid
graph TD
    Build["opentitan_binary Build"] --> Unsigned["Unsigned Binary (.bin)"]
    Unsigned --> PreUpdate["opentitantool image manifest update"]
    PreUpdate --> PreSign["Pre-signing Image (.pre-signing)"]
    PreSign --> Digest["opentitantool image digest"]
    Digest --> DigestFile["Digest File (.digest)"]
    
    DigestFile --> HSM["Offline HSM / hsmtool sign"]
    HSM --> Sig["Signature File (.sig)"]
    
    Sig --> Embed["opentitantool image manifest update"]
    Embed --> Final["Final Signed Firmware Image"]
```

Sources: [sw/host/opentitantool/src/command/image.rs:117-170](), [sw/host/opentitanlib/src/image/image.rs:135-205]()

---

