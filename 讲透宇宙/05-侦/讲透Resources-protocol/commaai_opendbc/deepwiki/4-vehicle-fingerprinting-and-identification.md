<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 4 Vehicle Fingerprinting and Identification · fetched 2026-11-16 -->

# Vehicle Fingerprinting and Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/can/tests/test_dbc_parser.py](opendbc/can/tests/test_dbc_parser.py)
- [opendbc/car/body/fingerprints.py](opendbc/car/body/fingerprints.py)
- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/chrysler/interface.py](opendbc/car/chrysler/interface.py)
- [opendbc/car/ecu_addrs.py](opendbc/car/ecu_addrs.py)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/fw_versions.py](opendbc/car/fw_versions.py)
- [opendbc/car/honda/carstate.py](opendbc/car/honda/carstate.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/honda/interface.py](opendbc/car/honda/interface.py)
- [opendbc/car/honda/values.py](opendbc/car/honda/values.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/isotp_parallel_query.py](opendbc/car/isotp_parallel_query.py)
- [opendbc/car/mazda/fingerprints.py](opendbc/car/mazda/fingerprints.py)
- [opendbc/car/nissan/fingerprints.py](opendbc/car/nissan/fingerprints.py)
- [opendbc/car/nissan/interface.py](opendbc/car/nissan/interface.py)
- [opendbc/car/subaru/fingerprints.py](opendbc/car/subaru/fingerprints.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/tests/test_can_fingerprint.py](opendbc/car/tests/test_can_fingerprint.py)
- [opendbc/car/tests/test_routes.py](opendbc/car/tests/test_routes.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/uds.py](opendbc/car/uds.py)
- [opendbc/car/vin.py](opendbc/car/vin.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)

</details>



## Purpose and Scope

This document describes the vehicle fingerprinting and identification system in opendbc, which automatically determines the exact car model by querying Electronic Control Units (ECUs) for their firmware versions and matching them against a known database. This system enables the platform to automatically configure itself for the correct vehicle without manual user selection.

For information about how the identified vehicle is used to initialize car-specific parameters and control interfaces, see [Car Interface Architecture]().

## System Overview

Vehicle fingerprinting is a multi-step process that queries ECUs via UDS (Unified Diagnostic Services) protocol, collects firmware version strings, and matches them against a comprehensive database. The system supports both exact matching (for known firmware combinations) and fuzzy matching (for new or unrecorded firmware variants).

### Natural Language to Code Entity Mapping: Identification Flow

The following diagram maps high-level system operations to specific code entities within the `opendbc/car` directory.

| System Name | Code Entity | File Path |
|:---|:---|:---|
| **Query Config** | `FwQueryConfig` | [opendbc/car/fw_query_definitions.py:84-118]() |
| **Parallel Query** | `IsoTpParallelQuery` | [opendbc/car/isotp_parallel_query.py:11-23]() |
| **Exact Matcher** | `match_fw_to_car_exact` | [opendbc/car/fw_versions.py:104-144]() |
| **Fuzzy Matcher** | `match_fw_to_car_fuzzy` | [opendbc/car/fw_versions.py:54-102]() |
| **Firmware DB** | `FW_VERSIONS` | [opendbc/car/hyundai/fingerprints.py:11-12]() |

```mermaid
graph TB
    subgraph "Vehicle Hardware"
        EPS["EPS ECU<br/>(0x7d4, 0x7a1, 0x742)"]
        ENGINE["Engine ECU<br/>(0x7e0, 0x700)"]
        ABS["ABS ECU<br/>(0x7b0, 0x747, 0x740)"]
        RADAR["Radar ECU<br/>(0x7d0, 0x750, 0x753)"]
        CAMERA["Camera ECU<br/>(0x7c4, 0x750, 0x707)"]
    end
    
    subgraph "UDS Query Layer"
        FW_QUERY_CONFIG["FwQueryConfig<br/>Brand-specific queries"]
        REQUEST["Request objects<br/>StdQueries + custom"]
        GET_FW["get_fw_versions_ordered()<br/>Sends UDS requests"]
    end
    
    subgraph "Response Collection"
        LIVE_FW["LiveFwVersions<br/>dict[AddrType, set[bytes]]"]
        CAR_FW["CarParams.carFw<br/>List[CarFw]"]
    end
    
    subgraph "Matching Engine"
        BUILD_DICT["build_fw_dict()<br/>Organize responses"]
        MATCH_EXACT["match_fw_to_car_exact()<br/>Exact matching"]
        MATCH_FUZZY["match_fw_to_car_fuzzy()<br/>Fuzzy matching"]
    end
    
    subgraph "Firmware Database"
        FW_VERSIONS_DICT["FW_VERSIONS<br/>dict[CAR, dict[EcuAddrSubAddr, list[bytes]]]"]
    end
    
    subgraph "Output"
        CAR_CANDIDATE["CAR platform enum<br/>(e.g. CAR.HONDA_ACCORD)"]
        CP["CarParams<br/>Configured parameters"]
    end
    
    EPS --> GET_FW
    ENGINE --> GET_FW
    ABS --> GET_FW
    RADAR --> GET_FW
    CAMERA --> GET_FW
    
    FW_QUERY_CONFIG --> REQUEST
    REQUEST --> GET_FW
    
    GET_FW --> LIVE_FW
    LIVE_FW --> CAR_FW
    
    CAR_FW --> BUILD_DICT
    BUILD_DICT --> MATCH_EXACT
    
    FW_VERSIONS_DICT --> MATCH_EXACT
    
    MATCH_EXACT -->|"No match"| MATCH_FUZZY
    MATCH_EXACT -->|"Match found"| CAR_CANDIDATE
    MATCH_FUZZY --> CAR_CANDIDATE
    
    CAR_CANDIDATE --> CP
```

**Sources:** [opendbc/car/fw_versions.py:54-144](), [opendbc/car/fw_query_definitions.py:84-118](), [opendbc/car/isotp_parallel_query.py:11-23]()

## Firmware Version Database Structure

The core of the fingerprinting system is the `FW_VERSIONS` database, maintained separately for each manufacturer in their respective `fingerprints.py` files.

### Database Schema

The structure is a nested dictionary where the top-level keys are members of the brand's `CAR` enum.

```mermaid
graph LR
    subgraph "FW_VERSIONS Dictionary"
        CAR_KEY["CAR.HYUNDAI_AZERA_6TH_GEN<br/>Platform enum"]
        ECU_DICT["ECU Dictionary"]
    end
    
    subgraph "ECU Address Tuple"
        ECU_TYPE["Ecu.eps<br/>ECU type enum"]
        ADDR["0x7d4<br/>CAN address"]
        SUBADDR["None<br/>Sub-address"]
    end
    
    subgraph "Firmware List"
        FW1["b'\xf1\x00IG MDPS C 1.00...'"]
        FW2["b'\xf1\x00IG MDPS C 1.00...'"]
    end
    
    CAR_KEY --> ECU_DICT
    ECU_DICT --> ECU_TYPE
    ECU_TYPE --> ADDR
    ADDR --> SUBADDR
    SUBADDR --> FW1
    SUBADDR --> FW2
```

**Type Definitions:**
- `EcuAddrSubAddr = tuple[Ecu, int, int | None]` - Identifies a specific ECU by type, address, and optional sub-address [opendbc/car/fw_query_definitions.py:11-16]().
- `FW_VERSIONS` - A dictionary mapping `CAR` enum members to a dictionary of `EcuAddrSubAddr` keys and lists of firmware byte strings [opendbc/car/hyundai/fingerprints.py:11-12]().

**Example from Hyundai Azera:**
[opendbc/car/hyundai/fingerprints.py:12-23]()

| ECU Type | Address | Sub-Addr | Firmware Versions |
|----------|---------|----------|-------------------|
| `Ecu.fwdRadar` | 0x7d0 | None | `b'\xf1\x00IG__ SCC F-CU- 1.00 1.00 99110-G8100 '` |
| `Ecu.eps` | 0x7d4 | None | `b'\xf1\x00IG MDPS C 1.00 1.02 56310G8510\x00 4IGSC103'` |
| `Ecu.fwdCamera` | 0x7c4 | None | `b'\xf1\x00IG MFC AT MES LHD 1.00 1.04 99211-G8100 200511'` |

**Sources:** [opendbc/car/hyundai/fingerprints.py:12-23](), [opendbc/car/honda/fingerprints.py:13-30](), [opendbc/car/toyota/fingerprints.py:7-33](), [opendbc/car/volkswagen/fingerprints.py:10-60]()

## ECU Query Process

The system uses UDS (Unified Diagnostic Services) to query ECUs. Each brand defines a `FW_QUERY_CONFIG` to specify which addresses to query and what data IDs to request.

### Query Configuration

`FwQueryConfig` [opendbc/car/fw_query_definitions.py:84-118]() contains:
- `requests`: A list of `Request` objects defining the UDS service and ID.
- `non_essential_ecus`: ECUs that may be missing without failing an exact match.
- `extra_ecus`: ECUs queried for data collection but not used for fingerprinting.

### Standard UDS Queries
Common queries are encapsulated in the `Request` class [opendbc/car/fw_query_definitions.py:48-69]():
- **Tester Present**: Service `0x3E`.
- **Read Data By Identifier**: Service `0x22`.
- **Standard IDs**: `0xF191` (Hardware Number), `0xF195` (Software Version).

**Sources:** [opendbc/car/fw_query_definitions.py:31-69](), [opendbc/car/honda/values.py:7]()

## Matching Algorithms

### Exact Matching
`match_fw_to_car_exact` [opendbc/car/fw_versions.py:104-144]() iterates through all candidates in `FW_VERSIONS`.
- A candidate is valid if every observed firmware version for an ECU matches one of the entries in the database for that `(Ecu, Address, SubAddress)` key.
- If an ECU is missing, it must be either non-essential or not in the `ESSENTIAL_ECUS` list.

### Fuzzy Matching
`match_fw_to_car_fuzzy` [opendbc/car/fw_versions.py:54-102]() provides a fallback when exact matches fail.
- It builds a lookup table from `(address, sub_address, fw)` to candidate cars.
- It excludes certain common ECUs like `Ecu.fwdCamera` and `Ecu.fwdRadar` to avoid false positives.
- A match is returned if at least 2 ECUs uniquely identify a single car model [opendbc/car/fw_versions.py:96]().

**Sources:** [opendbc/car/fw_versions.py:54-144]()

## Maintenance Tools

### format_fingerprints.py
The `format_fingerprints.py` tool is used to maintain the `fingerprints.py` files across all car folders. It ensures:
- Firmware strings are sorted consistently.
- Duplicates are removed.
- The `FW_VERSIONS` dictionary is pretty-printed for readability.

**Sources:** [opendbc/car/hyundai/fingerprints.py:1](), [opendbc/car/honda/fingerprints.py:1](), [opendbc/car/toyota/fingerprints.py:1](), [opendbc/car/volkswagen/fingerprints.py:1]()

## Identification Summary

The fingerprinting system transitions from raw CAN data and UDS responses to a specific `CarParams` configuration.

| Component | Code Identifier | Role |
|:---|:---|:---|
| **Entry Point** | `fingerprint()` | Orchestrates VIN, ECU, and CAN detection. |
| **Data Struct** | `CarFw` | Cap'n Proto struct storing ECU type, address, and version. |
| **VIN Query** | `get_vin()` | Retrieves the 17-character VIN [opendbc/car/vin.py:75](). |
| **CAN Matcher** | `can_fingerprint()` | Fallback matching using CAN message IDs/lengths. |

**Sources:** [opendbc/car/fw_versions.py:1-200](), [opendbc/car/vin.py:75]()

---

