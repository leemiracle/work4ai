<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 6 Manufacturer Implementations · fetched 2026-11-16 -->

# Manufacturer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yaml](.github/labeler.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [opendbc/car/chrysler/values.py](opendbc/car/chrysler/values.py)
- [opendbc/car/docs_definitions.py](opendbc/car/docs_definitions.py)
- [opendbc/car/fw_query_definitions.py](opendbc/car/fw_query_definitions.py)
- [opendbc/car/mg/__init__.py](opendbc/car/mg/__init__.py)
- [opendbc/car/mg/carcontroller.py](opendbc/car/mg/carcontroller.py)
- [opendbc/car/mg/carstate.py](opendbc/car/mg/carstate.py)
- [opendbc/car/mg/fingerprints.py](opendbc/car/mg/fingerprints.py)
- [opendbc/car/mg/interface.py](opendbc/car/mg/interface.py)
- [opendbc/car/mg/mgcan.py](opendbc/car/mg/mgcan.py)
- [opendbc/car/mg/values.py](opendbc/car/mg/values.py)
- [opendbc/car/rivian/values.py](opendbc/car/rivian/values.py)
- [opendbc/car/tests/test_fw_fingerprint.py](opendbc/car/tests/test_fw_fingerprint.py)
- [opendbc/car/values.py](opendbc/car/values.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [setup.sh](setup.sh)
- [test.sh](test.sh)

</details>



This page provides a technical overview of how different vehicle manufacturers are integrated into the OpenDBC framework. Each manufacturer implementation provides vehicle identification, CAN message definitions, safety parameters, and control logic specific to that manufacturer's vehicles. These implementations serve as the foundation for the standardized car interface system described in [Car Interface Architecture](#5).

## Core Implementation Pattern

Each manufacturer implementation follows a standardized pattern with specific Python classes and configuration structures. The implementations are organized under `opendbc/car/` with dedicated directories for each manufacturer.

### Manufacturer Implementation Structure

```mermaid
classDiagram
    class Platforms {
        <<abstract>>
        +create_dbc_map()
    }
    
    class CAR {
        <<Platforms>>
        +MANUFACTURER_MODEL_VARIANT
        +config: PlatformConfig
    }
    
    class PlatformConfig {
        +car_docs: CarDocs[]
        +specs: CarSpecs  
        +dbc_dict: DbcDict
        +flags: IntFlag
    }
    
    class CarControllerParams {
        +STEER_MAX: int
        +STEER_DELTA_UP: int
        +STEER_DELTA_DOWN: int
        +ACCEL_MIN: float
        +ACCEL_MAX: float
        +__init__(CP)
    }
    
    class FwQueryConfig {
        +requests: Request[]
        +non_essential_ecus: dict
        +extra_ecus: list
        +match_fw_to_car_fuzzy: Callable
    }
    
    Platforms <|-- CAR
    CAR --> PlatformConfig
    CAR --> CarControllerParams
    CAR --> FwQueryConfig
```

Sources: [opendbc/car/rivian/values.py:49-63](), [opendbc/car/chrysler/values.py:41-98](), [opendbc/car/fw_query_definitions.py:98-110]()

### Implemented Manufacturers

The following manufacturers have complete implementations in OpenDBC:

| Manufacturer | Key Models | Notable Features |
|--------------|------------|------------------|
| Honda/Acura | Civic, Accord, CR-V, Pilot | Bosch vs Nidec variants |
| Toyota/Lexus | Prius, Camry, RAV4 | TSS 2.0 systems, SecOC |
| Hyundai/Kia | Sonata, Ioniq 5, EV6 | CAN FD vs Legacy CAN |
| Volkswagen | Golf, ID.4, Audi A3 | MQB vs MLB vs MEB platforms |
| Ford | F-150, Mach-E | Co-Pilot360, Curvature limiting |
| Tesla | Model 3, Model Y | Autopark state handling |
| Rivian | R1T, R1S | Gen 2, Torque-based lateral control |
| Chrysler | Pacifica, Ram 1500 | CUSW vs RAM platform support |
| GM | Bolt, Volt, Silverado | SDGM vs Legacy architectures |
| Nissan | Leaf, Ariya | ProPILOT Assist |

Sources: [opendbc/car/values.py:1-22](), [opendbc/car/rivian/values.py:49-63](), [opendbc/car/chrysler/values.py:41-98]()

## Standard Implementation Components

All manufacturer implementations include these core components with manufacturer-specific customizations:

### Core Classes and Their Roles

| Class/Component | Purpose | Implementation Details |
|-----------------|---------|----------------------|
| `CAR(Platforms)` | Vehicle model enumeration | Platform configurations with `CarDocs`, `CarSpecs`, DBC mappings |
| `CarControllerParams` | Control parameter definitions | Steering limits, acceleration bounds, safety thresholds |
| `*Flags(IntFlag)` | Feature and variant flags | Vehicle capabilities, hardware variants (e.g., `RivianFlags.GEN2`) |
| `CarState` | CAN Signal Parsing | Inherits from `CarStateBase` to update vehicle state from CAN |
| `CarInterface` | Interface Wrapper | Inherits from `CarInterfaceBase` to bridge to openpilot |

Sources: [opendbc/car/rivian/values.py:41-42](), [opendbc/car/chrysler/values.py:17-21](), [opendbc/car/docs_definitions.py:28-42]()

### Example: Rivian Implementation Structure

The Rivian implementation uses speed-dependent steering torque limits and VIN-based fuzzy fingerprinting.

```mermaid
graph TB
    subgraph "Rivian Implementation (opendbc/car/rivian/values.py)"
        CAR_Rivian["CAR(Platforms)"]
        RivianFlags["RivianFlags(IntFlag)"]
        CarControllerParams_Rivian["CarControllerParams"]
        
        subgraph "Platform Configurations"
            RivianPlatformConfig["RivianPlatformConfig"]
        end
        
        subgraph "Vehicle Models"
            RIVIAN_R1["RIVIAN_R1"]
        end
        
        CAR_Rivian --> RivianPlatformConfig
        RivianPlatformConfig --> RIVIAN_R1
        
        RivianFlags --> CarControllerParams_Rivian
        CarControllerParams_Rivian --> SteerParams["STEER_MAX_LOOKUP: [9, 17], [350, 250]"]
        CarControllerParams_Rivian --> AccelParams["ACCEL_MIN: -3.5, ACCEL_MAX: 2.0"]
    end
```

Sources: [opendbc/car/rivian/values.py:41-42](), [opendbc/car/rivian/values.py:49-63](), [opendbc/car/rivian/values.py:120-140]()

## Firmware Query and Vehicle Identification

Each manufacturer implements a standardized vehicle identification system using ECU firmware queries. This system enables precise vehicle model identification.

### FW_QUERY_CONFIG Structure

```mermaid
flowchart TB
    subgraph "Vehicle Identification Flow"
        FW_QUERY_CONFIG["FW_QUERY_CONFIG"]
        Request_List["requests: Request[]"]
        UDS_Queries["UDS Query Requests"]
        ECU_Response["ECU Firmware Responses"]
        
        subgraph "Manufacturer-Specific Queries"
            Rivian_UDS["Rivian: RIVIAN_VERSION_REQUEST (0xf1a0)"]
            Chrysler_UDS["Chrysler: CHRYSLER_VERSION_REQUEST (0xf132)"]
        end
        
        FW_QUERY_CONFIG --> Request_List
        Request_List --> Rivian_UDS
        Request_List --> Chrysler_UDS
        
        ECU_Response --> match_fw_to_car["match_fw_to_car()"]
        match_fw_to_car --> CAR_Model["Identified CAR Model"]
    end
```

Sources: [opendbc/car/rivian/values.py:80-109](), [opendbc/car/chrysler/values.py:132-170](), [opendbc/car/fw_query_definitions.py:30-83]()

## Manufacturer-Specific Flags and Parameters

Each manufacturer implements flags systems and control parameters tailored to their specific vehicle architectures.

### CarControllerParams Implementation Examples

**Chrysler Multi-Platform Parameters:**
Chrysler differentiates steering limits based on whether the vehicle is a RAM HD truck, RAM DT truck, or a CUSW platform (Jeep Cherokee).
```python
if CP.carFingerprint in RAM_HD:
  self.STEER_MAX = 361
elif CP.carFingerprint in RAM_DT:
  self.STEER_MAX = 261
elif CP.carFingerprint in CUSW_CARS:
  self.STEER_MAX = 250
```
Sources: [opendbc/car/chrysler/values.py:101-122]()

**Rivian Torque Lookups:**
Rivian uses speed-dependent torque limits to account for steering rack variations and physical dynamics.
```python
STEER_MAX_LOOKUP = [9, 17], [350, 250] # Speed (m/s) to Torque limit
```
Sources: [opendbc/car/rivian/values.py:129-130]()

## CarState Parsing Patterns

Each manufacturer implements a `CarState` class to parse raw CAN signals into the standardized `CarState` struct. Notable deviations include:

| Brand | Notable Parsing Logic |
|-------|-----------------------|
| Rivian | Parsing across `pt`, `adas`, and `cam` buses with Gen 2 support. |
| Chrysler | Differentiates between standard FCA, RAM DT, and RAM HD CAN layouts. |
| MG | Dashcam-only implementation with torque-based steering monitoring. |

Sources: [opendbc/car/rivian/values.py:34-39](), [opendbc/car/chrysler/values.py:86-98]()

## Child Pages for Detailed Implementations

For in-depth technical details on each manufacturer's implementation, see the following child pages:

- [Honda Implementation](#6.1) — Bosch vs Nidec control strategies and HondaFlags.
- [Toyota Implementation](#6.2) — TSS-P vs TSS2, SecOC authentication, and angle control.
- [Hyundai/Kia Implementation](#6.3) — CAN FD support and LKAS11/CLU11 message creation.
- [Volkswagen Implementation](#6.4) — MQB/MLB/MEB platform distinctions and network topology.
- [Ford Implementation](#6.5) — Curvature limiting and RadarInterface cluster points.
- [Tesla Implementation](#6.6) — Model 3/Y Autopark state and gear mapping.
- [Rivian Implementation](#6.7) — Gen 2 R1T/R1S torque-based lateral control and VIN fuzzy matching.
- [Other Manufacturers](#6.8) — GM, Nissan, Chrysler, Subaru, Mazda, PSA, and MG.

---

