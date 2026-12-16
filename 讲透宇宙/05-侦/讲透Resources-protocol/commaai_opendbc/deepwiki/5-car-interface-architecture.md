<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 5 Car Interface Architecture · fetched 2026-11-16 -->

# Car Interface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/gm/carcontroller.py](opendbc/car/gm/carcontroller.py)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/car/secoc.py](opendbc/car/secoc.py)
- [opendbc/car/structs.py](opendbc/car/structs.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)

</details>



## Purpose and Scope

This page describes the overall architecture of `opendbc/car/`: the shared data structures, abstract base classes, and standard per-brand package layout that form the high-level car interface layer. This layer sits between the raw CAN bus and openpilot's planning and control logic.

Related pages:
- For full documentation of each type and base class method, see [Base Interfaces and Data Structures](#5.1).
- For how brand-specific `CarState` and `CarController` classes implement the pattern, see [CarState and CarController Pattern](#5.2).
- For the lateral torque TOML calibration files, see [Lateral Tuning Data](#5.3).
- For how the car model is identified before parameters are built, see [Vehicle Fingerprinting and Identification](#4).
- For how CAN messages are parsed and packed, see [CAN Communication and DBC Processing](#2.2).

---

## Per-Brand Package Structure

Each supported manufacturer is a Python package under `opendbc/car/`. Every package follows the same layout:

| File | Primary Symbol(s) | Inherits From | Role |
|------|-------------------|---------------|------|
| `values.py` | `CAR` (enum), `CarControllerParams` | — | Platform configs, brand flags, DBC name map |
| `fingerprints.py` | `FW_VERSIONS` (dict) | — | Firmware bytes → `CAR` member map |
| `carstate.py` | `CarState` | `CarStateBase` | Decodes CAN signals into a `CarState` struct |
| `carcontroller.py` | `CarController` | `CarControllerBase` | Encodes a `CarControl` struct into CAN messages |
| `interface.py` | `CarInterface` | `CarInterfaceBase` | Builds `CarParams`; owns the `CS` and `CC` instances |
| `radar_interface.py` | `RadarInterface` | `RadarInterfaceBase` | Processes radar CAN data into `RadarData` (optional) |

The base classes live in `opendbc/car/interfaces.py` [opendbc/car/interfaces.py:80-371](). All data types are defined as Cap'n Proto schemas in `opendbc/car/car.capnp` [opendbc/car/car.capnp:1-152]() and loaded via `opendbc/car/structs.py` [opendbc/car/structs.py:1-16]().

**Diagram: Package Layout and Class Relationships**

```mermaid
flowchart TD
    subgraph base["opendbc/car/interfaces.py"]
        CIB["CarInterfaceBase"]
        CSB["CarStateBase"]
        CCB["CarControllerBase"]
        RIB["RadarInterfaceBase"]
    end

    subgraph dtypes["opendbc/car/car.capnp + structs.py"]
        CP_t["CarParams"]
        CS_t["CarState"]
        CC_t["CarControl"]
        RD_t["RadarData"]
    end

    subgraph brand["opendbc/car/brand/"]
        CI["CarInterface\ninterface.py"]
        CS["CarState\ncarstate.py"]
        CC["CarController\ncarcontroller.py"]
        RI["RadarInterface\nradar_interface.py"]
        VAL["CAR, DBC, CarControllerParams\nvalues.py"]
        FP["FW_VERSIONS\nfingerprints.py"]
    end

    CIB -->|"subclass"| CI
    CSB -->|"subclass"| CS
    CCB -->|"subclass"| CC
    RIB -->|"subclass"| RI

    CI -->|"CarState ="| CS
    CI -->|"CarController ="| CC
    CI -->|"RadarInterface ="| RI

    VAL -->|"used by"| CI
    VAL -->|"used by"| CS
    VAL -->|"used by"| CC
    FP -->|"used by"| CI

    CI -->|"builds"| CP_t
    CS -->|"produces"| CS_t
    CC -->|"consumes"| CC_t
    RI -->|"produces"| RD_t
```

Sources: [opendbc/car/interfaces.py:95-113](), [opendbc/car/gm/interface.py:23-26](), [opendbc/car/structs.py:1-16]()

---

## Data Structures

The four primary types are defined in `car.capnp` [opendbc/car/car.capnp:1-152]() and exposed as capnp Python objects through `structs.py` [opendbc/car/structs.py:8-11]().

**Diagram: Data Type Flow Through the Interface Layer**

```mermaid
flowchart LR
    CAN["Raw CAN Packets"]
    CSup["CarStateBase.update()"]
    CSout["structs.CarState"]
    OP["openpilot"]
    CCin["structs.CarControl"]
    CCup["CarControllerBase.update()"]
    OUT["structs.CarControl.Actuators\n+ list[CanData]"]
    CP["structs.CarParams\n(built once at startup)"]

    CAN --> CSup --> CSout --> OP
    OP --> CCin --> CCup --> OUT
    CP -->|"configures"| CSup
    CP -->|"configures"| CCup
```

Sources: [opendbc/car/car.capnp:155-220](), [opendbc/car/structs.py:8-11]()

### `CarState`

[opendbc/car/car.capnp:155-220]() — Populated by `CarStateBase.update()` once per frame. Nested types include `WheelSpeeds`, `CruiseState`, `GearShifter` (enum), and `ButtonEvent`.

| Group | Key Fields |
|-------|-----------|
| Speed | `vEgo`, `aEgo`, `vEgoRaw`, `vEgoCluster`, `yawRate`, `standstill` |
| Pedals | `gasPressed`, `brakePressed`, `regenBraking`, `parkingBrake`, `brakeHoldActive` |
| Steering | `steeringAngleDeg`, `steeringTorque`, `steeringTorqueEps`, `steeringPressed`, `steerFaultTemporary`, `steerFaultPermanent` |
| Cruise | `cruiseState.enabled`, `cruiseState.available`, `cruiseState.speed` |
| Gear | `gearShifter` — enum values: park / reverse / neutral / drive / sport / low / eco / manumatic [opendbc/car/interfaces.py:32-42]() |
| Safety | `espDisabled`, `accFaulted`, `stockAeb`, `stockFcw`, `espActive` |
| CAN health | `canValid`, `canTimeout`, `canErrorCounter` |

### `CarControl`

[opendbc/car/car.capnp:342-445]() (Refers to structure in schema) — Sent from openpilot to `CarController.update()` each frame.

| Group | Key Fields |
|-------|-----------|
| State | `enabled`, `latActive`, `longActive` |
| Lateral actuators | `actuators.torque` [-1,1], `actuators.steeringAngleDeg`, `actuators.curvature` |
| Longitudinal actuators | `actuators.accel` (m/s²), `actuators.longControlState` (off/pid/stopping/starting) |
| HUD | `hudControl.setSpeed`, `hudControl.visualAlert` |

### `CarParams`

[opendbc/car/car.capnp:456-736]() (Refers to structure in schema) — Built once during fingerprinting; drives all runtime control behavior.

| Group | Key Fields |
|-------|-----------|
| Identity | `brand`, `carFingerprint`, `carFw` |
| Safety | `safetyConfigs` (list of `SafetyModel` + `safetyParam`), `flags` |
| Dynamics | `mass`, `wheelbase`, `steerRatio`, `centerToFront`, `rotationalInertia`, `tireStiffnessFront`, `tireStiffnessRear` |
| Control | `minEnableSpeed`, `minSteerSpeed`, `steerControlType` (torque/angle), `openpilotLongitudinalControl` |

---

## Abstract Base Classes

All four base classes are defined in [opendbc/car/interfaces.py](). Brand-specific classes subclass exactly one each.

**Diagram: Class Hierarchy and Key Methods**

```mermaid
classDiagram
    class CarInterfaceBase {
        +CS CarStateBase
        +CC CarControllerBase
        +can_parsers dict
        +frame int
        +apply() tuple
        +get_params() CarParams
        +_get_params() CarParams
        +get_std_params() CarParams
        +init()
        +deinit()
    }
    class CarStateBase {
        +CP CarParams
        +out CarState
        +update() CarState
        +get_can_parsers() dict
    }
    class CarControllerBase {
        +CP CarParams
        +frame int
        +update() tuple
    }
    class RadarInterfaceBase {
        +CP CarParams
        +pts dict
        +frame int
        +update() RadarDataT
    }
    CarInterfaceBase --> CarStateBase : "owns self.CS"
    CarInterfaceBase --> CarControllerBase : "owns self.CC"
```

Sources: [opendbc/car/interfaces.py:80-371]()

### `CarInterfaceBase`

[opendbc/car/interfaces.py:95-265]()

The top-level orchestrator for a brand. Brand-specific `CarInterface` implementations must override `_get_params` (abstract, static) to return a fully configured `CarParams` [opendbc/car/interfaces.py:157-161]().

`__init__` [opendbc/car/interfaces.py:102-112]() creates `self.CS = self.CarState(CP)` and `self.CC = self.CarController(dbc_names, CP)`.

### `CarStateBase`

[opendbc/car/interfaces.py:267-360]() (Refers to base class in file)

Subclasses implement the logic to update the `CarState` struct from CAN parsers. The base class provides common utilities for gear mapping [opendbc/car/interfaces.py:32-42]() and speed/steering processing.

### `CarControllerBase`

[opendbc/car/interfaces.py:363-371]()

Subclasses implement `update(CC, CS, now_nanos)` [opendbc/car/interfaces.py:370-371](). This method returns the post-rate-limit `Actuators` and a list of `CanData` packets to be transmitted [opendbc/car/gm/carcontroller.py:40-143]().

---

## `CarParams` Build Pipeline

`get_params` [opendbc/car/interfaces.py:131-155]() is a classmethod that assembles a complete `CarParams` in four stages:

1. **`get_std_params`**: Sets safe default values and basic longitudinal limits.
2. **Platform Specs**: Applies `mass`, `wheelbase`, and `steerRatio` from the `PlatformConfig` defined in `values.py` [opendbc/car/interfaces.py:135-143]().
3. **`_get_params`**: The brand-specific implementation sets safety configs, tuning, and manufacturer-specific flags [opendbc/car/interfaces.py:145]().
4. **Derived Dynamics**: Computes `rotationalInertia` and `tireStiffness` based on the final mass and wheelbase [opendbc/car/interfaces.py:152-153]().

Sources: [opendbc/car/interfaces.py:131-155](), [opendbc/car/gm/interface.py:88-149]()

---

## Torque Parameter Loading

[opendbc/car/interfaces.py:49-75]()

`get_torque_params()` is a `@cache`d function that merges three TOML files:
- `params.toml`: Primary measured data [opendbc/car/interfaces.py:28]().
- `override.toml`: Per-model exceptions [opendbc/car/interfaces.py:29, opendbc/car/torque_data/override.toml:1-115]().
- `substitute.toml`: Aliases one car to another car's entry [opendbc/car/interfaces.py:30, opendbc/car/torque_data/substitute.toml:1-89]().

These parameters are used to configure lateral tuning, specifically determining `LAT_ACCEL_FACTOR`, `MAX_LAT_ACCEL_MEASURED`, and `FRICTION` [opendbc/car/torque_data/override.toml:1]().

Sources: [opendbc/car/interfaces.py:49-75](), [opendbc/car/torque_data/override.toml:1-114](), [opendbc/car/torque_data/substitute.toml:1-88]()

---

## SecOC Module

[opendbc/car/secoc.py:1-49]() — Provides AES-CMAC message authentication for vehicles requiring Secure Onboard Communication. `add_mac` [opendbc/car/secoc.py:7-34]() handles the construction of freshness values and CMAC calculation for authenticated CAN messages.

Sources: [opendbc/car/secoc.py:1-49]()

---

