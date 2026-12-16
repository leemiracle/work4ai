<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · extra page Access Methods · fetched 2026-11-16 -->

# Access Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/accesses/user_pass/user_pass.h](include/dislocker/accesses/user_pass/user_pass.h)
- [include/dislocker/xstd/xstdio.h](include/dislocker/xstd/xstdio.h)
- [src/accesses/accesses.c](src/accesses/accesses.c)
- [src/accesses/bek/bekfile.c](src/accesses/bek/bekfile.c)
- [src/accesses/rp/recovery_password.c](src/accesses/rp/recovery_password.c)
- [src/accesses/user_pass/check_user_pass.c](src/accesses/user_pass/check_user_pass.c)
- [src/accesses/user_pass/user_pass.c](src/accesses/user_pass/user_pass.c)
- [src/dislocker-bek.c](src/dislocker-bek.c)
- [src/xstd/xstdio.c](src/xstd/xstdio.c)

</details>



This page documents the four key-protector access methods that Dislocker uses to retrieve the Volume Master Key (VMK) from BitLocker metadata: **clear key**, **user password**, **recovery password**, and **BEK file**. The VMK is then used to derive the Full Volume Encryption Key (FVEK). For an overview of the VMK/FVEK key hierarchy and the `dis_get_access` orchestration function that calls into these methods, see [Key Management](#4.3).

---

## Overview

Each access method is responsible for locating the correct encrypted-VMK datum in the BitLocker metadata, deriving or extracting a decryption key from the credential supplied by the user, and calling `get_vmk()` to decrypt the VMK via AES-CCM.

The selection of which method(s) to try is controlled by the `decryption_mean` bitmask in `dis_config_t`. The orchestration loop in `dis_get_access()` ([src/accesses/accesses.c:38-153]()) iterates over enabled flags and stops at the first success.

| Flag constant | Method | Entry point |
|---|---|---|
| `DIS_USE_CLEAR_KEY` | Clear key | `get_vmk_from_clearkey()` |
| `DIS_USE_USER_PASSWORD` | User password | `get_vmk_from_user_pass()` |
| `DIS_USE_RECOVERY_PASSWORD` | Recovery password | `get_vmk_from_rp()` |
| `DIS_USE_BEKFILE` | BEK file | `get_vmk_from_bekfile()` |
| `DIS_USE_FVEKFILE` | FVEK file (bypass VMK) | `build_fvek_from_file()` |
| `DIS_USE_VMKFILE` | VMK file | `get_vmk_from_file()` |

The last two entries (`FVEKFILE`, `VMKFILE`) load raw key material directly from files and are documented in [Key Management](#4.3). This page covers the first four.

**Method selection flow (dis_get_access)**

```mermaid
flowchart TD
    A["dis_get_access()"] --> B{"decryption_mean != 0?"}
    B -- yes --> C{"DIS_USE_CLEAR_KEY set?"}
    C -- yes --> D["get_vmk_from_clearkey()"]
    D -- success --> Z["VMK obtained, break"]
    D -- fail --> E["clear DIS_USE_CLEAR_KEY bit"]
    E --> F{"DIS_USE_USER_PASSWORD set?"}
    C -- no --> F
    F -- yes --> G["get_vmk_from_user_pass()"]
    G -- success --> Z
    G -- fail --> H["clear DIS_USE_USER_PASSWORD bit"]
    H --> I{"DIS_USE_RECOVERY_PASSWORD set?"}
    F -- no --> I
    I -- yes --> J["get_vmk_from_rp()"]
    J -- success --> Z
    J -- fail --> K["clear DIS_USE_RECOVERY_PASSWORD bit"]
    K --> L{"DIS_USE_BEKFILE set?"}
    I -- no --> L
    L -- yes --> M["get_vmk_from_bekfile()"]
    M -- success --> Z
    M -- fail --> N["clear DIS_USE_BEKFILE bit"]
    N --> B
    B -- no --> ERR["DIS_RET_ERROR_VMK_RETRIEVAL"]
    Z --> P["get_fvek() using VMK"]
```

Sources: [src/accesses/accesses.c:38-153]()

---

## Clear Key

**Entry point:** `get_vmk_from_clearkey()` (declared in `include/dislocker/accesses/bek/bekfile.h`)

A clear key is an unencrypted VMK datum stored directly in the BitLocker metadata. This protector is used when a volume has been suspended (e.g., during a Windows Update or BitLocker management operation). When present, `get_vmk_from_clearkey()` locates the datum without requiring any credential — no salt extraction, stretching, or decryption step is needed.

The function scans the metadata dataset for a VMK datum with the appropriate protector type and returns it directly if found.

**When used:** BitLocker-suspended volumes. Not typically present on volumes that are actively protected.

Sources: [src/accesses/accesses.c:50-56]()

---

## User Password

**Entry point:** `get_vmk_from_user_pass()` → `get_vmk_from_user_pass2()`  
**Source:** [src/accesses/user_pass/user_pass.c]()

### Password Acquisition

If `cfg->user_password` is `NULL`, `get_vmk_from_user_pass2()` calls `prompt_up()` ([src/accesses/user_pass/user_pass.c:330-377]()) to obtain the password interactively. `prompt_up()` checks the `DISLOCKER_PASSWORD` environment variable first; if set, it reads from there without prompting. Otherwise it calls `my_getpass()`, which disables terminal echo via `tcsetattr` and reads from `stdin` using `getline()`.

```
DISLOCKER_PASSWORD env var set?
  → yes: read password from environment
  → no:  prompt "Enter the user password:" with echo disabled
```

Sources: [src/accesses/user_pass/user_pass.c:330-377]()

### Key Derivation Pipeline

The function `user_key()` ([src/accesses/user_pass/user_pass.c:248-321]()) computes the intermediate key from the raw UTF-8 password:

```
user_password (UTF-8)
  → toutf16() [or asciitoutf16() fallback]
  → UTF-16 representation
  → SHA-256(UTF-16)
  → SHA-256(result)   ← double-hashed intermediate
  → stretch_user_key(double_hash, salt, result_key)
  → 32-byte stretched key
```

The **salt** (16 bytes) is extracted from the nested `DATUMS_VALUE_STRETCH_KEY` datum inside the VMK datum. The VMK datum itself is found using `get_vmk_datum_from_range()` with a range of `0x2000` exactly ([src/accesses/user_pass/user_pass.c:92]()).

**User password VMK derivation**

```mermaid
flowchart LR
    UP["user_password (UTF-8)"] --> C1["toutf16()"]
    C1 --> U16["UTF-16 string"]
    U16 --> S1["SHA256()"]
    S1 --> S2["SHA256()"]
    S2 --> SK["stretch_user_key(hash, salt)"]
    SALT["salt (16 bytes)\nfrom datum_stretch_key_t"] --> SK
    SK --> IK["32-byte intermediate key"]
    IK --> DECR["get_vmk(datum_aes_ccm_t, key, 32)"]
    AESCCM["datum_aes_ccm_t\nnested in VMK datum"] --> DECR
    DECR --> VMK["decrypted VMK"]
```

Sources: [src/accesses/user_pass/user_pass.c:59-177](), [src/accesses/user_pass/user_pass.c:248-321]()

### Metadata Traversal

| Step | Function called | Result |
|---|---|---|
| Find VMK datum | `get_vmk_datum_from_range(dis_meta, 0x2000, 0x2000, ...)` | outer VMK datum |
| Extract salt | `get_nested_datumvaluetype(..., DATUMS_VALUE_STRETCH_KEY, ...)` | `datum_stretch_key_t` |
| Extract encrypted blob | `get_nested_datumvaluetype(..., DATUMS_VALUE_AES_CCM, ...)` | `datum_aes_ccm_t` |
| Decrypt VMK | `get_vmk(aesccm_datum, user_hash, 32, vmk_datum)` | `datum_key_t*` |

After the VMK is successfully obtained, `dis_get_access()` zeroes and frees `cfg->user_password` via `memclean()` ([src/accesses/accesses.c:76-83]()).

Sources: [src/accesses/user_pass/user_pass.c:59-177](), [src/accesses/accesses.c:63-85]()

---

## Recovery Password

**Entry point:** `get_vmk_from_rp()` → `get_vmk_from_rp2()`  
**Source:** [src/accesses/rp/recovery_password.c]()

### Format

A BitLocker recovery password consists of **8 blocks of 6 decimal digits**, separated by hyphens:

```
XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX
```

Total length: `8 × 6 + 7` = **55 characters** (48 digits + 7 hyphens).

Constants defined in [src/accesses/rp/recovery_password.c:34-36]():

```c
#define NB_RP_BLOCS   8
#define NB_DIGIT_BLOC 6
```

### Block Validation (`valid_block`)

Each 6-digit block must satisfy three checks ([src/accesses/rp/recovery_password.c:196-271]()):

| Check | Condition |
|---|---|
| 1. Divisibility | `block % 11 == 0` |
| 2. Upper bound | `block < 720896` (= 2¹⁶ × 11) |
| 3. Checksum | `(d[0] - d[1] + d[2] - d[3] + d[4]) % 11 == d[5]` (alternating digit sum mod 11) |

If valid, the block is stored as `uint16_t` via `block / 11`. The checksum modulo is handled carefully for negative results in C ([src/accesses/rp/recovery_password.c:246-249]()).

### Intermediate Key Derivation

`intermediate_key()` ([src/accesses/rp/recovery_password.c:336-402]()) performs the following steps:

```
recovery_password (55-char string)
  → is_valid_key()     ← validates all 8 blocks, stores block/11 as uint16_t[8]
  → for each uint16_t: emit little-endian bytes
  → 16-byte "distilled password"
  → stretch_recovery_key(distilled, salt, result_key)
  → 32-byte intermediate key
```

The salt (16 bytes) is extracted from a nested `DATUMS_VALUE_STRETCH_KEY` datum, similar to the user password path. The VMK datum is located with `get_vmk_datum_from_range(dis_meta, 0x800, 0xfff, ...)` ([src/accesses/rp/recovery_password.c:94]()).

**Recovery password key derivation**

```mermaid
flowchart LR
    RP["recovery_password\n(55 chars)"] --> IV["is_valid_key()\nvalidate 8 blocks"]
    IV --> BLK["uint16_t[8]\nblock_i / 11"]
    BLK --> LE["little-endian byte\nsequence (16 bytes)"]
    SALT["salt (16 bytes)\nfrom datum_stretch_key_t"] --> SR["stretch_recovery_key()"]
    LE --> SR
    SR --> IK["32-byte intermediate key"]
    IK --> GV["get_vmk(datum_aes_ccm_t, key, 32)"]
    AESCCM["datum_aes_ccm_t\nnested in VMK datum"] --> GV
    GV --> VMK["decrypted VMK"]
```

Sources: [src/accesses/rp/recovery_password.c:336-402](), [src/accesses/rp/recovery_password.c:62-185]()

### Interactive Prompt (`prompt_rp`)

`prompt_rp()` ([src/accesses/rp/recovery_password.c:411-577]()) opens `/dev/tty` in raw non-canonical mode via `get_input_fd()`. It reads digits one at a time, ignores hyphens, supports backspace across block boundaries, and validates each block in real-time via `valid_block()`. Once all 8 blocks pass, it hides the entered password onscreen (replacing with `XXXXXX` tokens) before returning.

The loop uses `select()` to wait for input on the tty fd ([src/accesses/rp/recovery_password.c:470]()).

Multiple VMK datums in the recovery-password range are tried in sequence: the loop in `get_vmk_from_rp2()` ([src/accesses/rp/recovery_password.c:88-182]()) passes `prev_vmk_datum` to `get_vmk_datum_from_range()` each iteration to advance past already-tried datums.

Sources: [src/accesses/rp/recovery_password.c:411-577](), [src/accesses/rp/recovery_password.c:62-185]()

---

## BEK File

**Entry point:** `get_vmk_from_bekfile()` → `get_vmk_from_bekfile2()`  
**Source:** [src/accesses/bek/bekfile.c]()

A `.bek` (BitLocker Encryption Key) file is a USB-based external key stored on a removable drive. It contains a `bitlocker_dataset_t` structure with a `datum_external_t` datum that holds a GUID and an embedded raw key.

### BEK File Structure

`get_bek_dataset()` ([src/accesses/bek/bekfile.c:265-319]()) reads the BEK file:

1. Read `sizeof(bitlocker_dataset_t)` bytes for the header.
2. Allocate `dataset.size` bytes.
3. Read the remaining `dataset.size - sizeof(bitlocker_dataset_t)` bytes for the payload.

### VMK Decryption Pipeline

`get_vmk_from_bekfile2()` ([src/accesses/bek/bekfile.c:72-255]()) performs:

```mermaid
flowchart TD
    BF["bek_file path"] --> OPEN["dis_open(bek_file, O_RDONLY)"]
    OPEN --> GBD["get_bek_dataset(fd, &bek_dataset)"]
    GBD --> SDT["dis_metadata_set_dataset(dis_meta, bek_dataset)\ntemporarily swap dataset"]
    SDT --> GND["get_next_datum(..., DATUMS_VALUE_EXTERNAL_KEY, ...)"]
    GND --> EXT["datum_external_t\n(contains GUID + nested key)"]
    EXT --> GUID["extract guid from datum_external_t.guid"]
    EXT --> NK["get_nested_datumvaluetype(..., DATUMS_VALUE_KEY, ...)\nextract nested raw key"]
    NK --> PAY["get_payload_safe()\nrecovery_key bytes + rk_size"]
    GUID --> GLK["get_vmk_datum_from_guid(dis_meta, key_guid, vmk_datum)\nlook up matching VMK in volume metadata"]
    GLK --> AESND["get_nested_datumvaluetype(..., DATUMS_VALUE_AES_CCM, ...)\nfrom matched VMK datum"]
    AESND --> DEC["get_vmk(datum_aes_ccm_t, recovery_key, rk_size, vmk_datum)"]
    PAY --> DEC
    DEC --> VMK["decrypted VMK (datum_key_t*)"]
```

The GUID extracted from `datum_external_t` is used to look up the correct VMK datum in the *volume's* metadata (not the BEK file) via `get_vmk_datum_from_guid()`. This ensures that the BEK file is matched to the correct volume.

After extracting the key from the BEK dataset, the `bek_dataset` is zeroed and freed via `memclean()` before the VMK decryption step ([src/accesses/bek/bekfile.c:194]()).

| Step | Function | Datum type |
|---|---|---|
| Parse BEK file | `get_bek_dataset()` | `bitlocker_dataset_t` |
| Find external key datum | `get_next_datum()` | `DATUMS_VALUE_EXTERNAL_KEY` |
| Get GUID | direct field: `datum_external_t.guid` | — |
| Get raw key bytes | `get_payload_safe()` on nested `DATUMS_VALUE_KEY` | `DATUMS_VALUE_KEY` |
| Find VMK in volume | `get_vmk_datum_from_guid()` | VMK datum matched by GUID |
| Decrypt VMK | `get_vmk(datum_aes_ccm_t, recovery_key, rk_size)` | `datum_key_t*` |

Sources: [src/accesses/bek/bekfile.c:72-255](), [src/accesses/bek/bekfile.c:265-319]()

---

## Common Final Step

All four methods conclude by calling `get_vmk()` with a `datum_aes_ccm_t` (the encrypted VMK blob) and the derived or extracted key material. `get_vmk()` performs AES-CCM decryption and writes the resulting `datum_key_t*` into the `vmk_datum` out-parameter. On success, this datum is stored in `dis_ctx->io_data.vmk` ([src/accesses/accesses.c:165]()) and control returns to `dis_get_access()`, which proceeds to call `get_fvek()`.

For details on `get_fvek()`, `stretch_user_key()`, `stretch_recovery_key()`, and the `datum_aes_ccm_t` / `datum_key_t` structures, see [Key Management](#4.3) and [Datum Structures](#4.2.1).

Sources: [src/accesses/accesses.c:165-209]()

---

