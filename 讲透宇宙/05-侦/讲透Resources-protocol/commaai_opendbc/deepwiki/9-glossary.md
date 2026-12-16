<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [opendbc/car/__init__.py](opendbc/car/__init__.py)
- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/hyundai/carstate.py](opendbc/car/hyundai/carstate.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/car/rivian/carcontroller.py](opendbc/car/rivian/carcontroller.py)
- [opendbc/car/rivian/carstate.py](opendbc/car/rivian/carstate.py)
- [opendbc/car/rivian/fingerprints.py](opendbc/car/rivian/fingerprints.py)
- [opendbc/car/rivian/interface.py](opendbc/car/rivian/interface.py)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/toyota/carcontroller.py](opendbc/car/toyota/carcontroller.py)
- [opendbc/car/toyota/carstate.py](opendbc/car/toyota/carstate.py)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/toyota/toyotacan.py](opendbc/car/toyota/toyotacan.py)
- [opendbc/car/volkswagen/carstate.py](opendbc/car/volkswagen/carstate.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [pyproject.toml](pyproject.toml)
- [setup.sh](setup.sh)
- [test.sh](test.sh)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific patterns used within `opendbc`. It serves as a reference for onboarding engineers to understand the intersection of automotive protocols, safety engineering, and control theory as implemented in this repository.

## CAN Bus & Communication

Terminology related to the Controller Area Network (CAN) and how `opendbc` processes these signals.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **DBC** | Database CAN. A text file format that defines the messages and signals sent over a vehicle's CAN bus. | `opendbc/dbc/` |
| **Bus** | A logical CAN network. Vehicles often have multiple (e.g., `pt` for powertrain, `cam` for camera, `alt` for alternate). | [opendbc/car/interfaces.py:49-55]() |
| **Packer** | A C++ backed utility that converts high-level Python dictionaries/structs into raw CAN byte arrays using a DBC. | [opendbc/car/toyota/carcontroller.py:12-12]() |
| **Parser** | A C++ backed utility that extracts signals from raw CAN byte arrays into usable Python values based on a DBC. | [opendbc/car/volkswagen/carstate.py:1-1]() |
| **Message** | A single frame on the CAN bus, identified by a unique ID (e.g., `0x1D2`). | [opendbc/car/volkswagen/carstate.py:38-46]() |
| **Signal** | A specific piece of data (e.g., Steering Angle) packed within a CAN Message's data bytes. | [opendbc/car/toyota/carstate.py:95-97]() |

**Sources:** [opendbc/car/interfaces.py:49-55](), [opendbc/car/toyota/carcontroller.py:12-12](), [opendbc/car/volkswagen/carstate.py:1-1](), [opendbc/car/toyota/carstate.py:95-97]()

---

## Safety System Concepts

The safety system is a hardware-in-the-loop gatekeeper that ensures `openpilot` commands do not exceed vehicle-specific physical limits.

### Safety Hooks
Functions defined in C that are executed when a CAN message is received (`rx`) or about to be transmitted (`tx`).
*   **`safety_rx_hook`**: Validates incoming data from the car (e.g., checking that the driver has not pressed the gas pedal).
*   **`safety_tx_hook`**: Validates outgoing commands from `openpilot` (e.g., ensuring steer torque is within limits).

### Key Acronyms & Variables
*   **`controls_allowed`**: A global boolean in the safety firmware. When `false`, all `tx` commands that could move the car are blocked.
*   **RT Check (Real Time)**: A safety mechanism that limits the rate of change of control signals over a sliding time window.
*   **MISRA C**: A set of software development guidelines for the C programming language to facilitate code safety and portability, enforced in the `safety/` directory. [opendbc/safety/tests/misra/checkers.txt:1-5]()

### Safety State Machine
The safety system tracks vehicle state to determine if autonomous intervention is permitted.

Map: **Safety State to Implementation**
```mermaid
graph TD
    subgraph "Natural Language State"
        A["Driver overrides with Gas"]
        B["System is Engaged"]
        C["Hardware Malfunction"]
    end

    subgraph "Code Entity (structs.CarState)"
        A --> gasPressed["bool gasPressed"]
        B --> cruiseEnabled["cruiseState.enabled"]
        C --> carFaulted["bool carFaultedNonCritical"]
    end

    subgraph "Logic Enforcement"
        gasPressed -- "If true" --> DISENGAGE["controls_allowed = false"]
        carFaulted -- "If true" --> ALERT["lowSpeedAlert or Fault"]
    end
```
**Sources:** [opendbc/car/car.capnp:155-220](), [opendbc/car/volkswagen/carstate.py:86-92](), [opendbc/car/toyota/carstate.py:119-123]()

---

## Vehicle Fingerprinting

The process of identifying the exact make, model, and year of a vehicle to load the correct DBC and safety parameters.

*   **FW Versions**: A dictionary mapping ECU addresses and descriptors to specific firmware byte strings. [opendbc/car/hyundai/fingerprints.py:11-40]()
*   **Fuzzy Fingerprinting**: Identifying a car based on the presence of certain CAN message IDs when firmware versions are unavailable or ambiguous.
*   **ECU (Electronic Control Unit)**: A generic term for any computer in the car (e.g., `fwdCamera`, `eps`, `fwdRadar`). [opendbc/car/hyundai/fingerprints.py:13-22]()
*   **UDS (Unified Diagnostic Services)**: The protocol used to query ECUs for their firmware versions (`FW_QUERY_CONFIG`).

**Sources:** [opendbc/car/hyundai/fingerprints.py:11-40](), [opendbc/car/volkswagen/fingerprints.py:10-60]()

---

## Control Theory & Vehicle Dynamics

Terms used in the `CarController` and `CarState` implementations to manage vehicle motion.

*   **`vEgo`**: The vehicle's longitudinal velocity, usually estimated using a Kalman Filter from wheel speeds. [opendbc/car/car.capnp:165-165]()
*   **`aEgo`**: The vehicle's longitudinal acceleration. [opendbc/car/car.capnp:166-166]()
*   **Lateral Control**: Managing the steering of the car (Torque-based or Angle-based). [opendbc/car/toyota/carcontroller.py:116-128]()
*   **Longitudinal Control**: Managing the gas and brakes (Acceleration-based). [opendbc/car/toyota/carcontroller.py:15-23]()
*   **`steerTorqueEps`**: The torque measured by the Electric Power Steering (EPS) motor. [opendbc/car/car.capnp:189-189]()
*   **`steeringPressed`**: A boolean indicating if the driver is applying enough torque to the wheel to override the system. [opendbc/car/toyota/carstate.py:119-120]()

### Control Flow Diagram
This diagram bridges the conceptual "Drive Loop" to the specific classes and methods in the `opendbc/car` interface.

Map: **Drive Loop to Code Entities**
```mermaid
graph LR
    subgraph "Input Space (CAN Bus)"
        RAW_CAN["Raw CAN Frames"]
    end

    subgraph "opendbc Car Interface"
        CS["CarState.update()"]
        CC["CarController.update()"]
        CP["CarParams"]
    end

    subgraph "Output Space (Actuators)"
        CMD_CAN["Command CAN Frames"]
    end

    RAW_CAN --> CS
    CS -- "structs.CarState" --> OP["openpilot Planner"]
    OP -- "structs.CarControl" --> CC
    CC --> CMD_CAN
    CP -- "Static Config" --> CS
    CP -- "Static Config" --> CC
```
**Sources:** [opendbc/car/toyota/carstate.py:54-140](), [opendbc/car/toyota/carcontroller.py:78-150](), [opendbc/car/interfaces.py:95-117]()

---

## Manufacturer Specific Jargon

| Term | Manufacturer | Definition |
|:---|:---|:---|
| **TSS2** | Toyota | Toyota Safety Sense 2.0; utilizes different steering (LTA) and longitudinal messages than TSS-P. [opendbc/car/toyota/carcontroller.py:37-40]() |
| **MQB / MLB / MEB** | VW | Modular platforms (Transverse / Longitudinal / Electric) that dictate CAN network topology. [opendbc/car/volkswagen/carstate.py:54-61]() |
| **CAN FD** | Hyundai/Rivian | Controller Area Network Flexible Data-rate; a faster CAN protocol. [opendbc/car/hyundai/carstate.py:76-78]() |
| **SecOC** | Toyota | Secure Onboard Communication; a message authentication protocol used on newer Toyota models to prevent unauthorized CAN commands. [opendbc/car/toyota/carcontroller.py:93-103]() |
| **SCC / MFC** | Hyundai | Smart Cruise Control (Radar) and Multi-Function Camera. [opendbc/car/hyundai/fingerprints.py:7-22]() |

**Sources:** [opendbc/car/toyota/carcontroller.py:37-40](), [opendbc/car/volkswagen/carstate.py:54-61](), [opendbc/car/hyundai/carstate.py:76-78](), [opendbc/car/toyota/carcontroller.py:93-103](), [opendbc/car/hyundai/fingerprints.py:7-22]()