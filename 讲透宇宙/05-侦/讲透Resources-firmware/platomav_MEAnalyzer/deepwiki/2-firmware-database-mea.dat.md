<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 2 Firmware Database (MEA.dat) · fetched 2026-11-16 -->

# Firmware Database (MEA.dat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



## Purpose and Scope

`MEA.dat` is the central firmware identity database bundled with ME Analyzer. It holds a record of every known Intel Engine, Graphics, and Independent firmware build. `MEA.py` uses it to:

1. **Identify** a firmware by matching a derived cryptographic key against known entries.
2. **Retrieve** associated metadata (version, SKU, platform, release type, health status).
3. **Flag** any firmware whose key is absent from the database as a candidate for community reporting.

This page documents the on-disk format of `MEA.dat`, the structure of its entry lines, and how `MEA.py` queries it at runtime. For the firmware parsing pipeline that consumes this database, see [Firmware Analysis Pipeline](#3.2). For the two auxiliary data files (`Huffman.dat`, `FileTable.dat`), see [Supporting Data Files](#4).

---

## File Structure

`MEA.dat` is a UTF-8 plain-text file. Three kinds of lines appear in it:

| Line kind | Identification | Role |
|---|---|---|
| File / section header | Starts with `***` | Human-readable label; skipped during lookup |
| Blank line | Empty | Section separator; skipped |
| Firmware entry | Any other non-empty line | Lookup record; one per known firmware build |

### File Header

The first two lines record the database identity and revision:

```
*** ME Analyzer Engine Firmware Repository Database ***
*** Revision r376 (2025-12-22 , 17:33) ***
```

`MEA.py` reads the revision string to check for available database updates. This check can be suppressed with the `-duc` flag, which sets `MEA_Param.upd_dis = True` ([MEA.py:106-156]()).

### Section Organization

Entries are grouped into sections by firmware family, separated by blank lines and section-header comments. Within each section, entries appear in descending version order (newest first), grouped by major·minor version branch.

| Section Header in MEA.dat | Firmware Family | Version Range |
|---|---|---|
| `*** Converged Security Management Engine (CSME) ***` | (CS)ME | v2 – v15 |
| `*** (CS) Trusted Execution Engine ***` | (CS)TXE | v0 – v4 |
| `*** (CS) Server Platform Services ***` | (CS)SPS | v1 – v5 |
| `*** Graphics System Controller (GSC) ***` | GSC | v100 |
| `*** Power Management Controller (PMC) ***` | PMC | APL – DG1 |
| `*** Platform Controller Hub Configuration (PCHC) ***` | PCHC | ICP – MCC |
| `*** USB Type C Physical (PHY) ***` | PHY | ICP – DG1 |
| `*** Graphics Option ROM (OROM) ***` | OROM | DG1 |

Sources: [MEA.dat:1-10]()

---

## Entry Key Anatomy

Each firmware entry is a single `_`-delimited string. The **last 64 characters** are a SHA-256 hash that acts as the lookup key. All preceding fields are human-readable metadata recovered when a match is found.

### Canonical Format

```
{Version}_{SKU}_{Platform}_{Stepping}[_{Interface}]_{Release}_{Type}_{Hash64}
```

The `Interface` field is present only for certain SKU/version combinations (e.g., CSME 13.30.x `LIT` and CSME 15.40.x `SVR`).

### Concrete Examples

```
# Standard 7-field form (no Interface field)
15.0.52.2700_CON_H_B_PRD_EXTR_6CCBF45F1605982D29B9C11873DC05F176DB02179083EC9370EA98C10DBE5684
15.0.52.2700_COR_H_B_PRD_EXTR-Y_F4F38A6BD38216E41E8AB29E53A3CD00E4BFFF350D7AE8ECB86A7B1DE80607BF

# Extended 8-field form (with Interface field)
13.30.0.1065_LIT_LP_B_SPI_PRD_RGN_64E8CBD93CACF6AA64BF12A19B3F16A9777A642F909DA4270C2F34CF4007CE40
13.30.0.1065_LIT_LP_B_UFS_PRD_RGN_483DEBC8BBC02B49648CDD319235E55D10E4573E5516728382747C06756CBA85
```

### Field Reference

| Field | Position | Example Values | Description |
|---|---|---|---|
| `Version` | 1 | `15.0.52.2700`, `12.0.97.3000` | Major.Minor.Hotfix.Build from firmware manifest |
| `SKU` | 2 | `CON`, `COR`, `SVR`, `SLM`, `CHR`, `LIT` | Product variant (see table below) |
| `Platform` | 3 | `H`, `LP`, `N`, `V` | High-power, Low-power, Network/Atom, vPro |
| `Stepping` | 4 | `A`, `B`, `C`, `B0` | Silicon revision letter |
| `Interface` | 5 *(optional)* | `SPI`, `UFS` | Storage interface; only on select SKUs |
| `Release` | 5 or 6 | `PRD`, `PRE` | Production, Pre-Production |
| `Type` | 6 or 7 | `EXTR`, `EXTR-Y`, `EXTR-N`, `RGN` | Image type with optional health suffix |
| `Hash64` | last | 64 hex chars | SHA-256 of the firmware RSA signature (lookup key) |

### SKU Values

| Value | Meaning |
|---|---|
| `CON` | Consumer |
| `COR` | Corporate |
| `SVR` | Server |
| `SLM` | Slim |
| `CHR` | Chromebook |
| `LIT` | Lite (CSME 13.30.x, Gemini Lake / Apollo Lake) |

### Type Field and Health Suffix

The `Type` field identifies the image packaging format. An optional `-Y` / `-N` suffix encodes the firmware's health status as assessed when the entry was catalogued (e.g., whether the production-validity bit in the manifest `Flags` field is set).

| Value | Meaning |
|---|---|
| `EXTR` | Extracted from an IFWI image; health not specifically annotated |
| `EXTR-Y` | Extracted; production-validity confirmed (`Yes`) |
| `EXTR-N` | Extracted; production-validity bit not set (`No`) |
| `RGN` | Full SPI flash region image |

Sources: [MEA.dat:4-465]()

---

## Entry Structure Diagrams

**Diagram: Standard entry field layout (7-field form)**

```mermaid
flowchart LR
    V["Version\n15.0.52.2700"] -->|"_"| SK["SKU\nCON"]
    SK -->|"_"| PL["Platform\nH"]
    PL -->|"_"| ST["Stepping\nB"]
    ST -->|"_"| RE["Release\nPRD"]
    RE -->|"_"| TY["Type\nEXTR-Y"]
    TY -->|"_"| HA["SHA-256 Hash\n(64 hex chars)\nlookup key"]
```

Sources: [MEA.dat:28]()

**Diagram: Extended entry field layout (8-field form, with Interface)**

```mermaid
flowchart LR
    V["Version\n13.30.0.1065"] -->|"_"| SK["SKU\nLIT"]
    SK -->|"_"| PL["Platform\nLP"]
    PL -->|"_"| ST["Stepping\nB"]
    ST -->|"_"| IF["Interface\nSPI"]
    IF -->|"_"| RE["Release\nPRD"]
    RE -->|"_"| TY["Type\nRGN"]
    TY -->|"_"| HA["SHA-256 Hash\n(64 hex chars)\nlookup key"]
```

Sources: [MEA.dat:404-409]()

---

## How MEA.py Uses MEA.dat

### Loading at Startup

`MEA.py` reads `MEA.dat` from disk at startup. The revision header line is parsed separately for update checking. All entry lines are retained in memory for lookup during the analysis of each firmware file.

### Hash-Based Lookup

The lookup key for a firmware file is derived from its RSA signature field. The firmware manifest is parsed using one of two ctypes structures depending on the manifest format:

- `MN2_Manifest_R0` — Pre-CSE manifests ([MEA.py:795-834]())
- `MN2_Manifest_R1` — CSE R1 manifests ([MEA.py:835-887]())

Both structures expose an `RSASignature` field (a 2048-bit / 256-byte array at offset `0x184`). `MEA.py` computes the SHA-256 hash of this field to produce the 64-character hex key, then searches for that key as a suffix in the loaded database lines.

**Diagram: Firmware identification via MEA.dat lookup (bridging code entities)**

```mermaid
flowchart TD
    FW["Firmware binary"] --> PARSE["Parse manifest\nMN2_Manifest_R0 or MN2_Manifest_R1\nMEA.py:795-887"]
    PARSE --> RSA["Extract RSASignature field\n(uint32_t*64, offset 0x184)"]
    RSA --> HASH["SHA-256 of RSASignature\n= 64-char hex key"]

    MEADAT["MEA.dat\nloaded at startup"] --> LINES["In-memory entry lines\none per known firmware build"]

    HASH --> LOOKUP{"Key suffix\nfound in MEA.dat?"}
    LINES --> LOOKUP

    LOOKUP -->|"Match"| SPLIT["Split entry on '_'\nrecover Version, SKU,\nPlatform, Stepping,\nRelease, Type"]
    LOOKUP -->|"No match"| UNKNOWN["Flag as unknown\nor new firmware"]

    SPLIT --> OUTPUT["Emit metadata to\nconsole / HTML / JSON output"]
    UNKNOWN --> REPORT["Candidate for\ncommunity repository submission"]
```

Sources: [MEA.py:795-887](), [README.md:75-77]()

### DB Name Operations

The string formed by all fields **except** the final `Hash64` is known as the firmware's **DB name** — its canonical human-readable identity string. Two `MEA_Param` flags operate on this name:

| CLI Flag | `MEA_Param` Field | Effect |
|---|---|---|
| `-pdb` | `db_print_new` | Writes the DB name to a file for manual inspection or submission |
| `-dbn` | `give_db_name` | Renames the input firmware file to its DB name |

These fields are initialized in `MEA_Param.__init__` ([MEA.py:106-156]()).

**Diagram: MEA_Param flags and their relationship to MEA.dat entries**

```mermaid
flowchart LR
    subgraph "MEA_Param (MEA.py:104-156)"
        DB_PRINT["db_print_new\n(flag: -pdb)"]
        GIVE_DB["give_db_name\n(flag: -dbn)"]
        UPD_DIS["upd_dis\n(flag: -duc)"]
    end

    subgraph "MEA.dat content"
        ENTRY["Entry line\nVersion_SKU_Platform_..._Hash64"]
        DBNAME["DB name\n(entry minus Hash64)"]
        REVISION["Revision header\n*** Revision rXXX ***"]
    end

    DB_PRINT -->|"writes to file"| DBNAME
    GIVE_DB -->|"renames input file to"| DBNAME
    UPD_DIS -->|"suppresses check against"| REVISION
    ENTRY -->|"split at last '_'"| DBNAME
```

Sources: [MEA.py:106-156](), [MEA.dat:1-2]()

---

## Flagging Unknown Firmware

When no entry in `MEA.dat` matches the firmware's derived key, `MEA.py` reports the firmware as unknown. This serves as the primary mechanism for discovering firmware builds not yet catalogued in the community's [Intel Engine/Graphics/Independent Firmware Repositories](https://winraid.level1techs.com/t/intel-cs-me-cs-txe-cs-sps-gsc-pmc-pchc-phy-orom-firmware-repositories/30869).

The `-pdb` workflow is designed specifically for this:

1. Run `MEA.py -pdb <firmware_file>` on an unrecognized firmware.
2. `MEA.py` constructs the correctly-formatted DB name from the firmware's own manifest fields.
3. The DB name is written to a file and can be submitted with the firmware for inclusion in the next database revision.

This process does not require knowledge of Intel tooling (FIT/FITC, FWUpdate) or a hex editor.

Sources: [README.md:75-77](), [MEA.py:106-156]()

---

## Database Versioning and Updates

The database is versioned independently from `MEA.py`. Its revision is encoded in the second line of `MEA.dat`:

```
*** Revision r376 (2025-12-22 , 17:33) ***
```

New database releases are published separately from script releases. On the GitHub Releases page, database-only releases have titles starting with `DB rXY`, while full releases start with `ME Analyzer vX.Y.Z`. Either release type may include an updated `MEA.dat`.

At startup, `MEA.py` compares the local revision against the latest published revision and notifies the user if a newer database is available. This check is bypassed when `MEA_Param.upd_dis` is `True` (set by `-duc`).

Sources: [MEA.dat:1-2](), [MEA.py:106-156](), [README.md:132-134]()

---

