<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · extra page Datum Structures · fetched 2026-11-16 -->

# Datum Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/accesses/accesses.h](include/dislocker/accesses/accesses.h)
- [include/dislocker/metadata/datums.h](include/dislocker/metadata/datums.h)
- [include/dislocker/metadata/guid.h](include/dislocker/metadata/guid.h)
- [include/dislocker/metadata/metadata.priv.h](include/dislocker/metadata/metadata.priv.h)
- [src/metadata/datums.c](src/metadata/datums.c)
- [src/metadata/guid.c](src/metadata/guid.c)

</details>



This page describes the datum type system that BitLocker uses to store metadata entries, and how Dislocker parses and traverses them. Datums are the individual records embedded inside a `bitlocker_dataset_t` — they hold keys, encryption parameters, GUIDs, and layout information. For the surrounding metadata pipeline that reads and validates the dataset as a whole, see [Metadata Subsystem](#4.2). For how key-protector datums are used to recover the VMK and FVEK, see [Key Management](#4.3).

---

## The Datum Header

Every datum on disk begins with an 8-byte fixed-layout header, regardless of its type.

**`datum_header_safe_t`** — defined in [include/dislocker/metadata/datums.h:101-113]()

| Field | Type | Size | Description |
|---|---|---|---|
| `datum_size` | `uint16_t` | 2 | Total size of the datum including header and payload |
| `entry_type` | `dis_datums_entry_type_t` | 2 | Role of this datum within the dataset |
| `value_type` | `dis_datums_value_type_t` | 2 | Structural type, selects which concrete struct to cast to |
| `error_status` | `uint16_t` | 2 | Status flag; expected to be 0 for valid datums |

A `static_assert` enforces that `sizeof(struct _header_safe) == 8`.

The `datum_size` field spans the entire datum — header plus any type-specific fields plus any payload bytes that follow. When iterating through a dataset, the next datum begins at `current_datum + datum_size`.

Sources: [include/dislocker/metadata/datums.h:101-113]()

---

## Value Type Enumeration

`dis_datums_value_type_t` is a `uint16_t` typedef. The `value_types` enum defines 20 named constants (`NB_DATUMS_VALUE_TYPES = 20`):

[include/dislocker/metadata/datums.h:45-72]()

| Value | Constant | Concrete struct | Notes |
|---|---|---|---|
| 0 | `DATUMS_VALUE_ERASED` | `datum_erased_t` | Should be zero-filled |
| 1 | `DATUMS_VALUE_KEY` | `datum_key_t` | Raw key material with cipher algo |
| 2 | `DATUMS_VALUE_UNICODE` | `datum_unicode_t` | UTF-16 string payload |
| 3 | `DATUMS_VALUE_STRETCH_KEY` | `datum_stretch_key_t` | Password-derived key with salt; has nested datum |
| 4 | `DATUMS_VALUE_USE_KEY` | `datum_use_key_t` | Key-usage record; has nested datum |
| 5 | `DATUMS_VALUE_AES_CCM` | `datum_aes_ccm_t` | AES-CCM encrypted blob with nonce and MAC |
| 6 | `DATUMS_VALUE_TPM_ENCODED` | `datum_tpm_enc_t` | TPM-wrapped data |
| 7 | `DATUMS_VALUE_VALIDATION` | `datum_generic_type_t` | SHA-256 hash validation record |
| 8 | `DATUMS_VALUE_VMK` | `datum_vmk_t` | Volume Master Key protector; has nested datum(s) |
| 9 | `DATUMS_VALUE_EXTERNAL_KEY` | `datum_external_t` | External/BEK file key; has nested datum |
| 10 | `DATUMS_VALUE_UPDATE` | `datum_generic_type_t` | Has nested datum |
| 11 | `DATUMS_VALUE_ERROR` | `datum_generic_type_t` | |
| 12 | `DATUMS_VALUE_ASYM_ENC` | `datum_generic_type_t` | Windows 7+ only |
| 13 | `DATUMS_VALUE_EXPORTED_KEY` | `datum_generic_type_t` | Windows 7+ only |
| 14 | `DATUMS_VALUE_PUBLIC_KEY` | `datum_generic_type_t` | Windows 7+ only |
| 15 | `DATUMS_VALUE_VIRTUALIZATION_INFO` | `datum_virtualization_t` | NTFS boot sector backup info; Windows 7+ |
| 16–19 | `DATUMS_VALUE_SIMPLE_*` / `DATUMS_VALUE_CONCAT_HASH_KEY` | `datum_generic_type_t` | Windows 7+ only |

Sources: [include/dislocker/metadata/datums.h:45-72](), [src/metadata/datums.c:34-57]()

---

## Entry Type Enumeration

`dis_datums_entry_type_t` is also a `uint16_t` typedef. `NB_DATUMS_ENTRY_TYPES = 12`.

[include/dislocker/metadata/datums.h:76-94]()

| Value | Constant | Role |
|---|---|---|
| 0 | `DATUMS_ENTRY_UNKNOWN1` | |
| 1 | `DATUMS_ENTRY_UNKNOWN2` | |
| 2 | `DATUMS_ENTRY_VMK` | VMK protector record |
| 3 | `DATUMS_ENTRY_FVEK` | FVEK record (`FveDatasetVmkGetFvek`) |
| 4–10 | `DATUMS_ENTRY_UNKNOWN3`–`UNKNOWN9` | |
| 6 | `DATUMS_ENTRY_STARTUP_KEY` | |
| 7 | `DATUMS_ENTRY_ENCTIME_INFORMATION` | |
| 11 | `DATUMS_ENTRY_FVEK_2` | FVEK record (`TryObtainKey`) |

The combination of `entry_type` and `value_type` uniquely identifies how a datum should be used. For example, the VMK protector for a password will have `entry_type == DATUMS_ENTRY_VMK` and `value_type == DATUMS_VALUE_VMK`.

Sources: [include/dislocker/metadata/datums.h:76-94](), [src/metadata/datums.c:62-76]()

---

## The `datum_value_types_prop` Table

A static constant array maps each value type index to two properties used at runtime:

[include/dislocker/metadata/datums.h:235-278]()

```
value_types_properties_t {
    uint16_t size_header;       // total header size (including datum_header_safe_t)
    uint8_t  has_nested_datum;  // 1 if nested datum follows header, 0 otherwise
    uint8_t  zero;              // padding
}
```

**`datum_value_types_prop[]`** — summary:

| Type | `size_header` | `has_nested_datum` |
|---|---|---|
| ERASED | `0x08` | 0 |
| KEY | `0x0c` | 0 |
| UNICODE | `0x08` | 0 |
| STRETCH_KEY | `0x1c` | 1 |
| USE_KEY | `0x0c` | 1 |
| AES_CCM | `0x24` | 0 |
| TPM_ENCODED | `0x0c` | 0 |
| VALIDATION | `0x08` | 0 |
| VMK | `0x24` | 1 |
| EXTERNAL_KEY | `0x20` | 1 |
| UPDATE | `0x2c` | 1 |
| ERROR | `0x34` | 0 |
| VIRTUALIZATION_INFO | `0x18` | 0 |

`size_header` is used by `get_payload_safe` to compute the payload offset and size. `has_nested_datum` is checked by `get_nested_datum` before computing the pointer to the embedded sub-datum.

Sources: [include/dislocker/metadata/datums.h:235-278]()

---

## Concrete Datum Structures

All structures are declared with `#pragma pack(1)` to prevent padding. Each begins with an embedded `datum_header_safe_t header`.

**Datum type layout overview:**

```mermaid
classDiagram
    class "datum_header_safe_t" {
        uint16_t datum_size
        uint16_t entry_type
        uint16_t value_type
        uint16_t error_status
    }

    class "datum_key_t" {
        datum_header_safe_t header
        cipher_t algo
        uint16_t padd
        uint8_t key_bytes[]
    }

    class "datum_stretch_key_t" {
        datum_header_safe_t header
        cipher_t algo
        uint16_t padd
        uint8_t salt[16]
        datum_key_t nested
    }

    class "datum_aes_ccm_t" {
        datum_header_safe_t header
        uint8_t nonce[12]
        uint8_t mac[16]
        uint8_t ciphertext[]
    }

    class "datum_vmk_t" {
        datum_header_safe_t header
        guid_t guid
        uint8_t nonce[12]
        datum nested_datums[]
    }

    class "datum_external_t" {
        datum_header_safe_t header
        guid_t guid
        ntfs_time_t timestamp
        datum nested_datums[]
    }

    class "datum_virtualization_t" {
        datum_header_safe_t header
        uint64_t ntfs_boot_sectors
        uint64_t nb_bytes
        extended_info_t xinfo
    }

    class "datum_use_key_t" {
        datum_header_safe_t header
        cipher_t algo
        uint16_t padd
        datum nested
    }

    class "datum_tpm_enc_t" {
        datum_header_safe_t header
        uint32_t unknown
        uint8_t payload[]
    }

    "datum_key_t" --> "datum_header_safe_t" : "starts with"
    "datum_stretch_key_t" --> "datum_header_safe_t" : "starts with"
    "datum_aes_ccm_t" --> "datum_header_safe_t" : "starts with"
    "datum_vmk_t" --> "datum_header_safe_t" : "starts with"
    "datum_external_t" --> "datum_header_safe_t" : "starts with"
    "datum_virtualization_t" --> "datum_header_safe_t" : "starts with"
    "datum_use_key_t" --> "datum_header_safe_t" : "starts with"
    "datum_tpm_enc_t" --> "datum_header_safe_t" : "starts with"
```

Sources: [include/dislocker/metadata/datums.h:134-223]()

### `datum_key_t` (type 1)

[include/dislocker/metadata/datums.h:142-147]()

Stores a raw cryptographic key. The `algo` field is a `cipher_t` value (e.g., `AES_128_DIFFUSER`, `AES_XTS_256`). The key bytes follow immediately after the struct. `cipherstr()` in [src/metadata/datums.c:90-158]() converts `cipher_t` to a human-readable string.

### `datum_stretch_key_t` (type 3)

[include/dislocker/metadata/datums.h:158-164]()

Used for password-derived keys. Contains a 16-byte `salt` field. A nested `datum_key_t` follows at offset `0x1c` (the `size_header` of this type). The key-stretching algorithm uses this salt in SHA-256 iterations (documented in [Access Methods](#4.3.1)).

### `datum_aes_ccm_t` (type 5)

[include/dislocker/metadata/datums.h:177-182]()

Wraps an AES-CCM encrypted payload. Contains:
- `nonce[12]` — the 12-byte nonce used in AES-CCM
- `mac[16]` — the 16-byte authentication tag

The ciphertext follows the struct. This is the primary wrapper used to encrypt the VMK under a key derived from a password, recovery key, or BEK file.

### `datum_vmk_t` (type 8)

[include/dislocker/metadata/datums.h:194-199]()

A Volume Master Key protector record. Contains:
- `guid[16]` — uniquely identifies this VMK protector
- `nonce[12]` — used for the outer AES-CCM layer

One or more nested datums follow at offset `0x24`. Typically, the nested datums contain a `datum_aes_ccm_t` wrapping the VMK, possibly preceded by a `datum_stretch_key_t`. `is_recvoery_key()` in [src/metadata/datums.c:428-449]() scans nested datums to detect whether a VMK is a recovery-key protector (checking for value type `0x15`).

### `datum_external_t` (type 9)

[include/dislocker/metadata/datums.h:204-208]()

An External Key (BEK file) protector record. Contains:
- `guid[16]` — must match the GUID stored in the `.bek` file
- `timestamp` — NTFS `ntfs_time_t` encoding of creation time

Nested datums follow at offset `0x20`.

### `datum_virtualization_t` (type 15)

[include/dislocker/metadata/datums.h:212-223]()

Describes the layout of the NTFS virtualized region:
- `ntfs_boot_sectors` — byte offset of the backed-up NTFS boot sectors
- `nb_bytes` — how many bytes are backed up

An `extended_info_t xinfo` field follows the two 64-bit fields. For Windows 8+ volumes, `xinfo` contains additional layout data and is considered present when `datum_size > 0x18` (the `size_header` for this type).

Sources: [include/dislocker/metadata/datums.h:134-223](), [src/metadata/datums.c:534-557]()

---

## Datum Traversal Functions

These functions are defined in [src/metadata/datums.c]() and declared in [include/dislocker/metadata/datums.h:288-331]().

**Traversal function relationships:**

```mermaid
flowchart TD
    A["get_next_datum(dis_meta, entry_type, value_type, datum_begin, datum_result)"]
    B["get_header_safe(data, header)"]
    C["get_nested_datum(datum, datum_nested)"]
    D["get_nested_datumvaluetype(datum, value_type, datum_nested)"]
    E["datum_value_type_must_be(datum, value_type)"]
    F["get_payload_safe(data, payload, size_payload)"]
    G["datum_value_types_prop[]"]

    A -->|"calls per iteration"| B
    C -->|"reads"| G
    C -->|"calls"| B
    D -->|"calls"| C
    D -->|"iterates calling"| B
    E -->|"calls"| B
    F -->|"calls"| B
    F -->|"reads"| G
```

Sources: [src/metadata/datums.c:607-776](), [include/dislocker/metadata/datums.h:317-329]()

### `get_header_safe`

[src/metadata/datums.c:192-209]()

Copies the first 8 bytes of a memory pointer into a `datum_header_safe_t`. Returns `FALSE` if `datum_size < sizeof(datum_header_safe_t)`.

### `get_payload_safe`

[src/metadata/datums.c:220-248]()

Allocates and returns a copy of the bytes after the datum's type-specific header. Uses `datum_value_types_prop[value_type].size_header` to compute the payload start. The caller must `free()` the returned pointer.

### `get_next_datum`

[src/metadata/datums.c:607-674]()

Iterates forward through the `bitlocker_dataset_t` looking for a datum matching `entry_type` and `value_type`. The search starts after `datum_begin` (or from the start of the dataset if `datum_begin` is NULL). Passing `UINT16_MAX` for either type acts as a wildcard.

Key logic:
- The dataset boundary `limit` is computed as `dataset + dataset->size`.
- Iteration advances by `header.datum_size` each step.
- Stops and returns `FALSE` if `datum + 8 >= limit`.

### `get_nested_datum`

[src/metadata/datums.c:684-705]()

For datum types where `has_nested_datum == 1`, returns a pointer to the byte immediately after the type-specific header (at offset `size_header` within the parent datum). Returns `FALSE` if the type does not have a nested datum.

### `get_nested_datumvaluetype`

[src/metadata/datums.c:716-751]()

Extends `get_nested_datum` by walking through successive nested datums until one with the requested `value_type` is found, or the parent datum's boundary is exceeded.

### `datum_value_type_must_be`

[src/metadata/datums.c:761-776]()

Convenience validator: calls `get_header_safe` and returns `TRUE` only if `header.value_type == value_type`.

### `dis_metadata_has_clear_key`

[src/metadata/datums.c:786-796]()

Searches the dataset for a VMK datum covering the protector range `0x00`–`0xff`, which indicates an unencrypted (clear) key. Delegates to `get_vmk_datum_from_range` in `vmk.c`.

---

## Dataset Iteration Pattern

The following diagram shows how `get_next_datum` is used in context — the typical call sequence for extracting a VMK followed by its nested AES-CCM blob.

```mermaid
sequenceDiagram
    participant "caller" as "caller (e.g. get_vmk_from_clearkey)"
    participant "get_next_datum" as "get_next_datum()"
    participant "get_nested_datumvaluetype" as "get_nested_datumvaluetype()"
    participant "dataset" as "bitlocker_dataset_t*"

    "caller"->>+"get_next_datum": "entry_type=VMK, value_type=VMK, begin=NULL"
    "get_next_datum"->>+"dataset": "iterate from dataset+header_size"
    "dataset"-->>-"get_next_datum": "datum_vmk_t* found"
    "get_next_datum"-->>-"caller": "datum_result = datum_vmk_t*"

    "caller"->>+"get_nested_datumvaluetype": "datum=datum_vmk_t*, value_type=AES_CCM"
    "get_nested_datumvaluetype"->>+"get_nested_datum": "datum=datum_vmk_t*"
    "get_nested_datum"-->>-"get_nested_datumvaluetype": "ptr at offset 0x24"
    "get_nested_datumvaluetype"-->>-"caller": "datum_aes_ccm_t* found"
```

Sources: [src/metadata/datums.c:607-674](), [src/metadata/datums.c:716-751]()

---

## GUID Utilities

GUIDs appear in `datum_vmk_t`, `datum_external_t`, `volume_header_t`, and `bitlocker_dataset_t`. They are 16-byte arrays typed as `guid_t`.

Defined in [include/dislocker/metadata/guid.h]() and [src/metadata/guid.c]().

### `format_guid`

[src/metadata/guid.c:51-80]()

Converts a raw `uint8_t[16]` into the canonical `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX` string format (upper-case hex, 37 bytes including the null terminator). The byte-order conversion follows Windows GUID little-endian conventions for the first three groups.

### `check_match_guid`

[src/metadata/guid.c:90-110]()

Performs a byte-by-byte equality check of two `guid_t` values. Returns `TRUE` if all 16 bytes match.

### Predefined GUIDs

[src/metadata/guid.c:32-40]()

| Constant | Value (hex) | Purpose |
|---|---|---|
| `INFORMATION_OFFSET_GUID` | `4967d63b-2e29-4ad8-8399-f6a339e3d001` | Identifies a standard BitLocker metadata block |
| `EOW_INFORMATION_OFFSET_GUID` | `92a84d3b-dd80-4d0e-9e4e-b1e3284eaed8` | Identifies an EOW (Encrypt-on-Write) metadata block |

The metadata parser uses `check_match_guid` against these two constants to decide how to interpret each of the three metadata copies referenced by `volume_header_t.information_off[]`.

Sources: [src/metadata/guid.c:32-110](), [include/dislocker/metadata/guid.h:31-39]()

---

## Print Dispatch Table

[include/dislocker/metadata/datums.h:333-356]()

A static function pointer table `print_datum_tab[NB_DATUMS_VALUE_TYPES]` maps each value type index to its corresponding print function:

```
print_datum_tab[value_type](level, datum_ptr)
```

Called by `print_one_datum()` in [src/metadata/datums.c:257-266](), which first prints the common header via `print_header()` and then dispatches to the type-specific function. Types without a dedicated printer fall back to `print_datum_generic`, which hex-dumps the payload.

The same dispatch pattern is replicated in the optional Ruby bindings via `rb_datum_to_s_tab` in [src/metadata/datums.c:1266-1288]().

Sources: [include/dislocker/metadata/datums.h:333-356](), [src/metadata/datums.c:257-266]()

---

