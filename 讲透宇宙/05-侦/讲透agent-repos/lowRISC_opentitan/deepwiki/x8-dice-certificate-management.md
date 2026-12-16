<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page DICE Certificate Management · fetched 2026-11-19 -->

# DICE Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/silicon_creator/lib/base/util.c](sw/device/silicon_creator/lib/base/util.c)
- [sw/device/silicon_creator/lib/base/util.h](sw/device/silicon_creator/lib/base/util.h)
- [sw/device/silicon_creator/lib/cert/BUILD](sw/device/silicon_creator/lib/cert/BUILD)
- [sw/device/silicon_creator/lib/cert/cdi_1.hjson](sw/device/silicon_creator/lib/cert/cdi_1.hjson)
- [sw/device/silicon_creator/lib/cert/cert.c](sw/device/silicon_creator/lib/cert/cert.c)
- [sw/device/silicon_creator/lib/cert/dice.c](sw/device/silicon_creator/lib/cert/dice.c)
- [sw/device/silicon_creator/lib/cert/dice.h](sw/device/silicon_creator/lib/cert/dice.h)
- [sw/device/silicon_creator/lib/cert/dice_chain.c](sw/device/silicon_creator/lib/cert/dice_chain.c)
- [sw/device/silicon_creator/lib/cert/dice_chain.h](sw/device/silicon_creator/lib/cert/dice_chain.h)
- [sw/device/silicon_creator/lib/cert/dice_cwt.c](sw/device/silicon_creator/lib/cert/dice_cwt.c)
- [sw/device/silicon_creator/lib/cert/dice_keys.c](sw/device/silicon_creator/lib/cert/dice_keys.c)
- [sw/device/silicon_creator/lib/cert/dice_keys.h](sw/device/silicon_creator/lib/cert/dice_keys.h)
- [sw/device/silicon_creator/lib/cert/tpm.c](sw/device/silicon_creator/lib/cert/tpm.c)
- [sw/device/silicon_creator/lib/cert/tpm.h](sw/device/silicon_creator/lib/cert/tpm.h)
- [sw/host/tests/attestation/BUILD](sw/host/tests/attestation/BUILD)
- [sw/host/tests/attestation/attestation_test.rs](sw/host/tests/attestation/attestation_test.rs)

</details>



## Purpose and Scope

This page describes the DICE (Device Identifier Composition Engine) certificate chain implementation in OpenTitan's silicon creator library. It covers the three-level certificate hierarchy (UDS, CDI_0, CDI_1), how certificates are generated and validated across boot stages, their storage in flash info pages, and the two supported certificate encodings (X.509 and CWT/CBOR).

For the flash controller driver and OTBN boot services that underpin key generation and signing used by this subsystem, see [Flash Controller Driver and OTBN Boot Services](#4.3.1). For the provisioning flow that initially writes the UDS certificate to flash, see [Manufacturing Library and OTP Configuration](#5.1).

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:1-35](), [sw/device/silicon_creator/lib/cert/dice.h:1-26]()

---

## Certificate Chain Overview

OpenTitan's DICE implementation follows the DICE specification by chaining measurements from the factory root through the ROM_EXT bootloader to the owner firmware. Each level produces an attestation key pair derived from the key manager and a certificate binding the new public key to a measurement of the software at that level.

**DICE Chain Hierarchy**

| Level | Certificate Name | Issuer Key | Subject Key | Measurement |
|-------|-----------------|------------|-------------|-------------|
| UDS   | `"UDS"`          | Factory CA | UDS pubkey  | OTP partition hashes |
| CDI_0 | `"CDI_0"`        | UDS key    | CDI_0 pubkey | ROM_EXT hash + security version |
| CDI_1 | `"CDI_1"`        | CDI_0 key  | CDI_1 pubkey | Owner FW + owner config hashes |

The UDS certificate is written once during factory provisioning and stored in `kFlashCtrlInfoPageFactoryCerts`. CDI_0 and CDI_1 are regenerated whenever the measured software changes and are stored in `kFlashCtrlInfoPageDiceCerts`.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:98-102](), [sw/device/silicon_creator/lib/cert/dice_chain.h:20-40]()

---

## Certificate Formats

Two certificate encodings are supported, selected at build time via the `kDiceCertFormat` constant declared in `dice.h` and defined in either `dice.c` or `dice_cwt.c`:

| Constant | Format | Source File | `perso_tlv_object_type_t` |
|----------|--------|-------------|--------------------------|
| `kDiceCertFormatX509TcbInfo` | X.509 DER with TCG DICE TcbInfo extension | `dice.c` | `kPersoObjectTypeX509Cert` |
| `kDiceCertFormatCWTAndroid`  | CBOR Web Token (COSE_Sign1 / COSE_Key) | `dice_cwt.c` | `kPersoObjectTypeCwtCert` |

Both files implement the same API declared in `dice.h`: `dice_uds_tbs_cert_build`, `dice_cdi_0_cert_build`, `dice_cdi_1_cert_build`, and `dice_cert_check_valid`. Only one is linked into a given firmware image.

Sources: [sw/device/silicon_creator/lib/cert/dice.h:27-126](), [sw/device/silicon_creator/lib/cert/dice.c:32-33](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:28-30]()

---

## Key Data Structures

**Data structure relationships**

```mermaid
classDiagram
    class dice_chain_t {
        "dice_page_t page"
        "hardened_bool_t data_dirty"
        "size_t tail_offset"
        "nvm_info_page_t info_page"
        "cert_key_id_pair_t key_ids"
        "hmac_digest_t endorsement_pubkey_id"
        "hmac_digest_t subject_pubkey_id"
        "ecdsa_p256_public_key_t subject_pubkey"
        "uint8_t scratch_cert[]"
        "perso_tlv_cert_obj_t cert_obj"
        "perso_blob_version_t blob_version"
        "hardened_bool_t cert_valid"
    }
    class dice_page_t {
        "uint8_t data[kDicePageDataSize]"
        "hmac_digest_t digest"
    }
    class cert_key_id_pair_t {
        "hmac_digest_t *endorsement"
        "hmac_digest_t *cert"
    }
    class static_dice_cdi_0_t {
        "hmac_digest_t uds_pubkey_id"
        "ecdsa_p256_public_key_t uds_pubkey"
        "hmac_digest_t cdi_0_pubkey_id"
        "ecdsa_p256_public_key_t cdi_0_pubkey"
        "uint32_t cert_size"
        "uint8_t cert_data[1024]"
    }
    class perso_tlv_cert_obj_t {
        "char name[]"
        "perso_tlv_object_type_t obj_type"
        "uint8_t *cert_body_p"
        "size_t cert_body_size"
        "size_t obj_size"
    }
    dice_chain_t --> dice_page_t : "contains"
    dice_chain_t --> cert_key_id_pair_t : "key_ids"
    dice_chain_t --> perso_tlv_cert_obj_t : "cert_obj"
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:32-96](), [sw/device/silicon_creator/lib/cert/dice_chain.h:33-40]()

- **`dice_chain_t`** (private, defined in `dice_chain.c`) — singleton state managing the in-RAM buffer of the active flash page, the current TLV cursor (`tail_offset`), and the active key IDs.
- **`dice_page_t`** — exactly one flash page in size: TLV-encoded certificate bytes followed by a SHA-256 integrity digest.
- **`cert_key_id_pair_t`** — a pair of pointers to `hmac_digest_t`, one for the endorser key and one for the subject key.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:32-96](), [sw/device/silicon_creator/lib/cert/dice_chain.h:33-40]()

---

## Flash Storage Layout

Two flash info pages hold DICE certificates.

```mermaid
block-beta
    columns 1
    block:factory["kFlashCtrlInfoPageFactoryCerts"]:1
        columns 1
        tlvUDS["TLV: UDS certificate (name=&quot;UDS&quot;, type=X509/CWT)"]
        padFactory["... padding ..."]
        digestFactory["SHA-256 page digest (hmac_digest_t)"]
    end
    block:device["kFlashCtrlInfoPageDiceCerts"]:1
        columns 1
        tlvCDI0["TLV: CDI_0 certificate (name=&quot;CDI_0&quot;)"]
        tlvCDI1["TLV: CDI_1 certificate (name=&quot;CDI_1&quot;)"]
        padDevice["... padding ..."]
        digestDevice["SHA-256 page digest (hmac_digest_t)"]
    end
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:20-39]()

Each `dice_page_t` occupies exactly one flash page. The final `sizeof(hmac_digest_t)` bytes of each page store a SHA-256 digest over the preceding bytes.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:20-39]()

---

## `dice_chain` Lifecycle

The `dice_chain` module exposes public functions called at distinct points during the boot sequence.

**Boot stage call sequence**

```mermaid
sequenceDiagram
    participant ROM as "First-stage ROM"
    participant ImmRomExt as "Immutable ROM_EXT"
    participant MutRomExt as "Mutable ROM_EXT"

    ROM->>ImmRomExt: "jump"
    ImmRomExt->>ImmRomExt: "dice_chain_init()"
    ImmRomExt->>ImmRomExt: "dice_chain_attestation_silicon()"
    note over ImmRomExt: "Generates UDS key pair,<br/>advances keymgr to CreatorRootKey"
    ImmRomExt->>ImmRomExt: "dice_chain_attestation_creator()"
    note over ImmRomExt: "Generates CDI_0 key pair,<br/>checks or regenerates CDI_0 cert"
    ImmRomExt->>MutRomExt: "jump (passes static_dice_cdi_0 in RAM)"
    MutRomExt->>MutRomExt: "dice_chain_rom_ext_check()"
    note over MutRomExt: "Verifies page digests,<br/>writes CDI_0 if regenerated"
    MutRomExt->>MutRomExt: "dice_chain_attestation_owner()"
    note over MutRomExt: "Generates CDI_1 key pair,<br/>checks or regenerates CDI_1 cert"
    MutRomExt->>MutRomExt: "dice_chain_flush_nvm()"
    note over MutRomExt: "Seals page and writes to flash<br/>if data_dirty == kHardenedBoolTrue"
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:59-174]()

### Function Descriptions

| Function | Caller Stage | Action |
|----------|-------------|--------|
| `dice_chain_init()` | Immutable ROM_EXT | Zeros the singleton state; configures info page access permissions. |
| `dice_chain_attestation_silicon()` | Immutable ROM_EXT | Initialises entropy, configures KMAC, advances the key manager to creator state, generates the UDS ECC key pair, and saves the UDS private key. |
| `dice_chain_attestation_creator()` | Immutable ROM_EXT | Generates CDI_0 key pair, checks if the cached CDI_0 cert is valid; if not, builds a new one via `dice_cdi_0_cert_build`. |
| `dice_chain_rom_ext_check()` | Mutable ROM_EXT | Verifies page digests for info pages; handles corruption by clearing the DICE page; writes CDI_0 to flash if needed. |
| `dice_chain_attestation_owner()` | Mutable ROM_EXT | Generates CDI_1 key pair, checks if cached CDI_1 cert is valid; if not, builds a new one via `dice_cdi_1_cert_build`. |
| `dice_chain_flush_nvm()` | Mutable ROM_EXT | If `data_dirty == kHardenedBoolTrue`, seals the page (writes digest) and writes the updated page back to flash. |

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:59-174]()

---

## Certificate Generation

### UDS TBS Certificate (`dice_uds_tbs_cert_build`)

The UDS certificate is generated during factory personalisation. The TBS (To-Be-Signed) portion includes OTP measurements, lifecycle debug state, UDS public key coordinates, and subject/authority key IDs. In X.509 mode (`dice.c`), the TBS is assembled using the template engine with `uds_build_tbs`. In CWT mode (`dice_cwt.c`), `dice_uds_tbs_cert_build` emits a COSE_Key structure encoding the UDS public key.

Sources: [sw/device/silicon_creator/lib/cert/dice.c:60-91](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:188-214]()

### CDI_0 Certificate (`dice_cdi_0_cert_build`)

**X.509 path** (`dice.c`):
1. Populate `cdi_0_tbs_values_t` with ROM_EXT measurement, security version, CDI_0 public key coordinates, and key IDs.
2. Call `cdi_0_build_tbs` to render the TBS bytes.
3. SHA-256 hash the TBS buffer and call `otbn_boot_attestation_endorse` (signing with UDS private key).
4. Build final DER-encoded X.509 certificate via `cdi_0_build_cert`.
5. Save CDI_0 private key to OTBN DMEM via `otbn_boot_attestation_key_save`.

**CWT path** (`dice_cwt.c`):
1. Build a COSE_Key for CDI_0 pubkey via `cwt_cose_key_build`.
2. Build configuration descriptor and hash it.
3. Build `DiceChainEntryPayload` and `DiceChainEntryInput`.
4. Hash entry input and sign with `otbn_boot_attestation_endorse`.
5. Build final `DiceChainEntry`.

Sources: [sw/device/silicon_creator/lib/cert/dice.c:93-152](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:216-311]()

### CDI_1 Certificate (`dice_cdi_1_cert_build`)

CDI_1 incorporates owner measurements, owner manifest measurements, owner history hash, security version, and key domain. The signing key is the CDI_0 private key held in OTBN DMEM.

Sources: [sw/device/silicon_creator/lib/cert/dice.c:154-208](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:313-411]()

---

## Certificate Validity Checking

Before regenerating a certificate, `dice_chain` checks whether the cached certificate is still valid for the current key pair using `dice_cert_check_valid` (defined in both `dice.c` and `dice_cwt.c`).

- **X.509 check** (`dice.c`): Calls `cert_x509_asn1_check_serial_number` from `cert.c` to compare serial number bytes against `pubkey_id`.
- **CWT check** (`dice_cwt.c`): Inspects message magic bytes (`0xa5` = COSE_Key, `0x84` = COSE_Sign1) and compares public key coordinates or subject IDs.

Sources: [sw/device/silicon_creator/lib/cert/dice.h:120-125](), [sw/device/silicon_creator/lib/cert/cert.c:22-51]()

---

## In-RAM Buffer and TLV Navigation

The internal `dice_chain_t` singleton acts as a cursor over the TLV-encoded certificate page buffered in RAM.

**TLV page cursor state machine**

```mermaid
stateDiagram-v2
    [*] --> "idle": "dice_chain_init()"
    "idle" --> "page_loaded": "dice_chain_load_flash()"
    "page_loaded" --> "cert_parsed": "dice_chain_load_cert_obj()"
    "cert_parsed" --> "cert_valid_checked": "dice_cert_check_valid()"
    "cert_valid_checked" --> "cert_advanced": "dice_chain_next_cert_obj() [cert valid]"
    "cert_valid_checked" --> "cert_pushed": "dice_chain_push_cert() [cert invalid]"
    "cert_advanced" --> "page_loaded": "next cert"
    "cert_pushed" --> "page_loaded": "data_dirty=true"
    "cert_pushed" --> "flash_written": "dice_chain_flush_nvm()"
    "cert_advanced" --> "flash_written": "dice_chain_flush_nvm()"
    "flash_written" --> "idle"
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:32-195]()

---

## Static DICE RAM Section

The immutable and mutable ROM_EXT halves communicate DICE state through a dedicated RAM region (`.static_dice`).

- `static_dice_cdi_0` stores UDS and CDI_0 public keys, key IDs, and certificate buffers passed between ROM_EXT stages.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:13-13]()

---

## TPM Endorsement Key Certificate

`tpm.c` provides `tpm_ek_tbs_cert_build` for generating a TPM Endorsement Key X.509 TBS certificate using an owner-stage key derived from the key manager.

Sources: [sw/device/silicon_creator/lib/cert/tpm.c:56-85]()

---

## Certificate Template Engine

All certificate formats use a compile-time template system to separate static ASN.1/CBOR structures from variable fields filled at runtime.

**Template pipeline**

```mermaid
flowchart LR
    hjson["*.hjson template\n(e.g. cdi_0.hjson)"] --> |"certificate_template() Bazel rule"| genH["Generated header\n(e.g. cdi_0.h)"]
    genH --> |"Cdi0ConstBytes[], cdi_0_build_tbs()"| runtime["Runtime: template.c"]
    runtime --> |"template_init / template_push_const / template_push_bytes / template_finalize"| output["Encoded certificate bytes"]
```

Sources: [sw/device/silicon_creator/lib/cert/BUILD:16-40](), [sw/device/silicon_creator/lib/cert/template.h:1-99]()

---

## Build Targets

All sources reside under `sw/device/silicon_creator/lib/cert/`. Key Bazel targets include `:cert`, `:asn1`, `:template`, `:dice_api`, `:dice`, `:dice_cwt`, `:dice_chain`, `:tpm`, `:cbor`, and `:dice_keys`.

Sources: [sw/device/silicon_creator/lib/cert/BUILD:70-240]()

---

