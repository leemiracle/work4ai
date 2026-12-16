<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 3 autoprober Core Library · fetched 2026-11-16 -->

# autoprober Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprober/__init__.py](autoprober/__init__.py)
- [autoprober/logging.py](autoprober/logging.py)
- [autoprober/paths.py](autoprober/paths.py)

</details>



## Purpose and Scope
The `autoprober/` package serves as the hardware abstraction and core control layer for the AutoProber automation stack. It encapsulates low-level communication protocols—such as GRBL serial commands, SCPI network sockets, and video streaming pipelines—alongside state persistence, logging, and filesystem layout management. 

For details on individual sub-modules, see the child pages:
- [CNC Motion Control](#3.1)
- [Oscilloscope (SCPI) Interface](#3.2)
- [Microscope and Video Streaming](#3.3)
- [Calibration State, Logging and Paths](#3.4)

Sources: `autoprober/__init__.py:1-12`

## Core Library Architecture

The core library acts as the bridge between high-level operator workflows (or web dashboards) and physical hardware components. The package initializes sub-modules exposed via `autoprober/__init__.py` [autoprober/__init__.py:1-11](), providing unified modules for motion control (`cnc`), measurement (`scope`), optical inspection (`microscope`), safety (`safety`), and state storage (`calibration`, `logging`, `paths`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["OperatorWorkflowsAndDashboard"]
    end
    subgraph "CodeEntitySpace"
        B["autoprober/__init__.py"] --> C["autoprober/cnc.py"]
        B --> D["autoprober/scope.py"]
        B --> E["autoprober/microscope.py"]
        B --> F["autoprober/safety.py"]
        B --> G["autoprober/calibration.py"]
        B --> H["autoprober/paths.py"]
        B --> I["autoprober/logging.py"]
    end
    A --> B
```
*Figure 3.1: Core Library Module Architecture and Code Entity Mapping*

Sources: `autoprober/__init__.py:1-12`

## 3.1 CNC Motion Control

The CNC motion module (`autoprober/cnc.py`) establishes a serial link to the GRBL motion controller. It manages machine states such as homing (`$H`), axis unlocking (`$X`), relative and absolute positioning (`move_relative`, `move_absolute`), idle synchronization (`wait_for_idle`), and emergency feed holds. Status parsing interprets pin flags (`Pn`) and machine position (`MPos`) reported by GRBL.

For deep technical details, implementation specifics, and command structures, see [CNC Motion Control](#3.1).

Sources: `autoprober/__init__.py:3-4`

## 3.2 Oscilloscope (SCPI) Interface

The oscilloscope module (`autoprober/scope.py`) implements a LAN SCPI socket client to communicate with measurement hardware (such as a Siglent digital oscilloscope). It provides routines for mean voltage measurements (`measure_mean`), reading physical endstop states (`read_endstop`), device identification (`*IDN?`), quiet mode operations, and context management. It distinguishes between Channel 1 (signal probing) and Channel 4 (safety optical endstop monitoring).

For deep technical details, socket configuration, and measurement loops, see [Oscilloscope (SCPI) Interface](#3.2).

Sources: `autoprober/__init__.py:5-5`

## 3.3 Microscope and Video Streaming

The microscope module (`autoprober/microscope.py`) coordinates camera device enumeration, snapshot retrieval URLs, and the lifecycle management of `mjpg_streamer`. It provides capture and streaming helper functions that allow operators and automated agents to inspect probe targets and verify visual alignment.

For deep technical details and stream management routines, see [Microscope and Video Streaming](#3.3).

Sources: `autoprober/__init__.py:6-6`

## 3.4 Calibration State, Logging and Paths

The calibration, logging, and path resolution modules (`autoprober/calibration.py`, `autoprober/paths.py`, `autoprober/logging.py`) manage persistent runtime data and structured logging. 

`autoprober/paths.py` defines standard filesystem locations anchored around `RUNTIME_ROOT` (defaulting to `~/.local/share/autoprober`) [autoprober/paths.py:12-16] including `CALIBRATION_PATH`, `FLATFIELD_PATH`, and `TARGET_INFO_PATH` [autoprober/paths.py:13-15]. `autoprober/logging.py` provides shared logging helpers like `log()`, `section()`, and `progress()` which write structured timestamped entries to `AUTOPROBER_LOG_PATH` (defaulting to `~/.local/state/autoprober/autoprober.log`) [autoprober/logging.py:11-29].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["RuntimeStateAndStorage"]
    end
    subgraph "CodeEntitySpace"
        K["autoprober/paths.py: RUNTIME_ROOT"] --> L["autoprober/paths.py: CALIBRATION_PATH"]
        K --> M["autoprober/paths.py: FLATFIELD_PATH"]
        K --> N["autoprober/paths.py: TARGET_INFO_PATH"]
        O["autoprober/logging.py: log() / section()"] --> P["autoprober/logging.py: LOG_PATH"]
        Q["autoprober/calibration.py"] --> L
    end
    J --> K
    J --> O
```
*Figure 3.2: Runtime Paths and Logging Infrastructure Mapping*

For deep technical details on mm-per-pixel calibration persistence and log routing, see [Calibration State, Logging and Paths](#3.4).

Sources: `autoprober/__init__.py:7-10`, `autoprober/logging.py:1-29`, `autoprober/paths.py:1-16`

---

