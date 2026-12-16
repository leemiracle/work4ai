<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [apps/dashboard.py](apps/dashboard.py)
- [autoprober/safety.py](autoprober/safety.py)

</details>



## Purpose and Scope
This page defines AutoProber-specific terms, acronyms, runtime artifacts, and hardware abstractions used across the codebase. Each entry details the operational definition, implementation context, and exact code pointers within the repository.

---

## 1. Safety & Hardware States

### GRBL Pn Flags
Status report flags returned by the GRBL motion controller via serial telemetry indicating pin states (e.g., `<Idle|MPos:...|Pn:X|...>`). 
- **Critical Rule**: The probe input flag (`Pn:P`) is untrusted for safety decisions and must be ignored; only real limit flags (`Pn:X`, `Pn:Y`, `Pn:Z`) or independent hardware monitors indicate physical travel limits [AGENTS.md:8-23]().

### C4 / C1 (Oscilloscope Channels)
- **Channel 4 (C4)**: Dedicated safety channel connected to the optical endstop. Reads voltage levels continuously to monitor beam breakage or mechanical blockage [autoprober/safety.py:3-6]().
- **Channel 1 (C1)**: Measurement channel connected to the toolhead pogo pin to detect electrical contact with circuit board targets [README.md:131-134]().

### EndstopState
An enumeration defining the health and trigger state of the optical endstop based on voltage thresholds (`CLEAR`, `TRIGGERED`, `FAULT`) [autoprober/safety.py:19-23](). Thresholds are evaluated by `classify_endstop_voltage()`:
- `< 1.0V`: `TRIGGERED`
- `1.0V - 4.5V`: `FAULT` (ambiguous wiring or sensor degradation)
- `>= 4.5V`: `CLEAR` [autoprober/safety.py:25-32]()

### Feed Hold
A real-time GRBL command (`!`) that causes the CNC controller to decelerate and halt motion immediately while preserving position memory, invoked by safety monitors upon detecting an anomaly [autoprober/safety.py:105-110]().

### STOP
An unrecoverable safety state triggered when Channel 4 detects a beam break/fault, a CNC alarm occurs, or a real limit pin fires. Requires explicit human operator clearance before resuming [autoprober/safety.py:100-111]().

### KILL Latch
A software-enforced global interlock managed by `autoprober/kill.py` and the dashboard server that halts all background automation jobs (`apps/home.py`, `apps/calibrate.py`, `apps/preflight.py`) and blocks further API requests until cleared [apps/dashboard.py:91-115]().

### Limit Guard
Software-imposed safety boundaries (e.g., `Y_OPERATOR_LIMIT_GUARD_MM = 1.0`) preventing the operator or agent from jogging unmonitored into physical machine limits [apps/dashboard.py:53-54]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        EndstopTrigger["Optical Endstop Broken"]
        ScopeSignal["Channel 4 Voltage < 1.0V"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ScopeMeasure["Scope.measure_mean(4)<br/>autoprober/scope.py"] --> Classify["classify_endstop_voltage()<br/>autoprober/safety.py"]
        Classify --> StateCheck{EndstopState}
        StateCheck -->|TRIGGERED| EnterStop["EndstopMonitor._enter_stop()<br/>autoprober/safety.py"]
        EnterStop --> HoldCB["CNC.feed_hold()<br/>autoprober/cnc.py"]
        EnterStop --> KillLatch["kill.latch_kill()<br/>autoprober/kill.py"]
    end

    EndstopTrigger --> ScopeSignal
    ScopeSignal --> ScopeMeasure

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
Sources: [AGENTS.md:8-23](), [README.md:131-134](), [autoprober/safety.py:19-111](), [apps/dashboard.py:53-115]()

---

## 2. Motion & Probe Execution

### Z-Hop
A vertical retraction movement (`dz = +z_hop`) executed prior to XY travel to prevent the pogo pin or toolhead carriage from dragging across sensitive target surfaces [AGENTS.md:130-136]().

### Chunked Delta
The practice of breaking large XY movements into smaller incremental vectors to allow continuous background safety polling via `EndstopMonitor` during transit.

### Visual Anchor
A known reference point established in the USB microscope's image coordinate system and mapped against machine coordinates (`MPos`) to align vision-based targeting with physical motion.

### Pogo Pin
A spring-loaded electrical contact pin mounted on the custom toolhead (`cad/`) used to physically probe pads and measure continuity via oscilloscope Channel 1 [README.md:108-112]().

### Preflight
A mandatory startup check script (`apps/preflight.py`) that verifies USB device enumeration, communication channels, and endstop clear voltage before any hardware operations begin [AGENTS.md:99-102]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PreflightCheck["Preflight Verification"]
        SafeTravel["Z-Hop Travel Sequence"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PreflightScript["apps/preflight.py"] --> ScopeInit["Scope.connect()<br/>autoprober/scope.py"]
        ScopeInit --> CncInit["CNC.connect()<br/>autoprober/cnc.py"]
        SafeTravel --> ZHopUp["CNC.move_relative(dz=+z_hop)<br/>autoprober/cnc.py"]
        ZHopUp --> XYMove["CNC.move_absolute(x, y)<br/>autoprober/cnc.py"]
        XYMove --> ZHopDown["CNC.move_relative(dz=-z_hop)<br/>autoprober/cnc.py"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
Sources: [AGENTS.md:99-136](), [apps/preflight.py:1-25]()

---

## 3. Calibration & Vision

### mm_per_px
The calculated scaling factor (millimeters per pixel) derived during camera calibration, mapping pixel distances in the microscope view to physical CNC movement distances [autoprober/calibration.py]().

### FOV (Field of View)
The physical rectangular area visible through the USB microscope, computed during the calibration workflow [apps/calibrate.py]().

### Flat-Field
An image calibration technique used to normalize optical brightness gradients and uneven illumination across the microscope sensor frame.

### mjpg_streamer
An external service process streaming live video frames and serving HTTP snapshot endpoints from the USB microscope [apps/dashboard.py:46-47]().

### chip-tool
An external command-line utility or protocol handler associated with network-controlled smart power strips and outlets used in the lab build [README.md:108]().

Sources: [README.md:108](), [apps/dashboard.py:46-47](), [autoprober/calibration.py:1-17](), [apps/calibrate.py:1-50]()

---

## 4. Data Structures & Runtime

### Probe Candidate
A discrete target pad, pin, or feature discovered by visual analysis and stored in `candidates.json` awaiting operator review [README.md:33-35]().

### Probe Plan
An approved execution sequence containing target coordinates, approach vectors, and expected offsets stored in `probe_plan.json` [README.md:33-37]().

### RUNTIME_ROOT
The designated base directory path (`AUTOPROBER_RUNTIME_ROOT`) utilized for storing volatile runtime artifacts, calibration JSONs, and structured logs, isolated from source-controlled code [AGENTS.md:141]().

Sources: [AGENTS.md:141](), [README.md:33-37](), [autoprober/paths.py:1-15]()