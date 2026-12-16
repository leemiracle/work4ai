# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)

</details>



AutoProber is a source-available flying-probe automation stack designed to bridge target detection and automated circuit probing (`README.md:1-5`). It integrates a 3018-style CNC machine, a USB microscope, a Siglent oscilloscope, and a web dashboard into a single automated control loop (`README.md:80-90`). The project is distributed under the PolyForm Noncommercial License 1.0.0 (`LICENSE:3-5`).

## Repository Layout and Architecture

The codebase is organized into operator scripts, reusable hardware wrappers, front-end dashboard files, CAD models, and documentation (`README.md:67-78`). Core system control and coordination are separated between application scripts in `apps/` and hardware abstraction modules in `autoprober/` (`docs/architecture.md:1-15`).

```mermaid
flowchart LR
    Dashboard["apps/dashboard.py"] --> CNCWrap["autoprober/cnc.py:CNC"]
    Dashboard --> ScopeWrap["autoprober/scope.py:Scope"]
    Dashboard --> MicroWrap["autoprober/microscope.py:Microscope"]
    ScopeWrap --> ScopeDev["Siglent Scope C1/C4"]
    CNCWrap --> CNCDev["GRBL CNC Controller"]
    MicroWrap --> MicroDev["USB Microscope"]
```
Sources: `README.md:120-136`, `docs/architecture.md:1-15`

## Safety and Motion Architecture

Safety is enforced via independent hardware monitoring rather than relying solely on the CNC controller's internal state (`AGENTS.md:8-22`). Background monitoring polls oscilloscope Channel 4 to detect optical beam breaks or short circuits during execution, invoking an immediate feed hold via the CNC wrapper if a fault condition occurs (`AGENTS.md:47-80`).

```mermaid
flowchart TD
    Monitor["autoprober/safety.py:EndstopMonitor"] -->|poll_interval| Scope["autoprober/scope.py:Scope"]
    Scope -->|Channel 4 Voltage| Monitor
    Monitor -->|hold_callback| CNC["autoprober/cnc.py:CNC.feed_hold"]
    CNC -->|Stop Motion| Hardware["CNC Hardware"]
```
Sources: `AGENTS.md:47-80`, `docs/architecture.md:5-12`

## Child Pages

This parent overview links to the following detailed child pages:

- [Getting Started & Configuration](#1.1) — Installation using `uv`, Python project dependencies in `pyproject.toml`, environment variables in `config/autoprober.example.env`, runtime/log paths, and launching the Flask dashboard.
- [Hardware Build & Bill of Materials](#1.2) — Physical machine construction details covering the 3018 CNC, USB microscope, Siglent oscilloscope, optical endstop, smart outlets, bill of materials, and 3D-printable toolhead STLs located in `cad/`.

Sources: `README.md:65-95`, `AGENTS.md:173-182`

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [autoprober/paths.py](autoprober/paths.py)
- [config/autoprober.example.env](config/autoprober.example.env)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details the installation, dependency management, environment variable configuration, runtime path layout, and dashboard startup procedure for AutoProber. It acts as the primary operator onboarding reference for establishing a working software runtime environment connected to the physical CNC, oscilloscope, and microscope stack.

---

## Installation & Dependency Management

AutoProber relies on `uv` for lightning-fast deterministic package resolution and virtual environment handling, driven by `pyproject.toml`. The project requires Python `>=3.8` [pyproject.toml:5]() and declares minimal core runtime dependencies (`flask` and `pyserial`) [pyproject.toml:6-9]().

### Dependency Declaration
The core package name is `autoprober-v2` [pyproject.toml:2](), locking versions via `uv.lock` [uv.lock:11-18](). 

To initialize the environment and install dependencies:
```bash
# Clone and enter repository
cd AutoProber

# Create and sync virtual environment using uv
uv sync
```

Sources: `pyproject.toml:1-10`(), `uv.lock:1-18`()

---

## Environment Configuration

Configuration values are decoupled from source code and managed via environment variables. Operators must copy `config/autoprober.example.env` to a local environment file and adjust parameters to match their physical lab topology [config/autoprober.example.env:1-19]().

### Configuration Reference Table

| Variable Name | Default Value / Example | Description |
| :--- | :--- | :--- |
| `AUTOPROBER_DASHBOARD_HOST` | `0.0.0.0` [config/autoprober.example.env:3]() | Flask web dashboard bind interface |
| `AUTOPROBER_DASHBOARD_PORT` | `5000` [config/autoprober.example.env:4]() | Flask web dashboard port |
| `AUTOPROBER_CNC_PORT` | `/dev/ttyUSB0` [config/autoprober.example.env:6]() | Serial device path for GRBL CNC controller |
| `AUTOPROBER_CNC_BAUD` | `115200` [config/autoprober.example.env:7]() | Baud rate for GRBL serial communication |
| `AUTOPROBER_SCOPE_HOST` | `127.0.0.1` [config/autoprober.example.env:9]() | LAN SCPI oscilloscope IP address |
| `AUTOPROBER_SCOPE_PORT` | `5025` [config/autoprober.example.env:10]() | LAN SCPI port for oscilloscope commands |
| `AUTOPROBER_ENDSTOP_CHANNEL` | `4` [config/autoprober.example.env:11]() | Oscilloscope channel monitoring safety endstop |
| `AUTOPROBER_POGO_CHANNEL` | `1` [config/autoprober.example.env:12]() | Oscilloscope channel monitoring contact/pogo pin |
| `AUTOPROBER_MICROSCOPE_DEV` | `/dev/video0` [config/autoprober.example.env:14]() | Video4Linux device path for USB microscope |
| `AUTOPROBER_MICROSCOPE_SNAPSHOT_URL` | `http://127.0.0.1:8080/?action=snapshot` [config/autoprober.example.env:15]() | HTTP snapshot URL from `mjpg_streamer` |
| `AUTOPROBER_MICROSCOPE_STREAM_URL` | `http://127.0.0.1:8080/?action=stream` [config/autoprober.example.env:16]() | MJPEG video stream URL |
| `AUTOPROBER_LOG_PATH` | `~/.local/state/autoprober/autoprober.log` [config/autoprober.example.env:18]() | Structured operational log output file |
| `AUTOPROBER_RUNTIME_ROOT` | `~/.local/share/autoprober` [config/autoprober.example.env:19]() | State directory for calibration & target data |

Sources: `config/autoprober.example.env:1-20`()

---

## Runtime Paths & Directory Layout

AutoProber isolates state, calibration matrices, and target definitions inside a configurable runtime directory rooted at `RUNTIME_ROOT` [autoprober/paths.py:12](). 

### Path Resolution Code Architecture
The module `autoprober/paths.py` evaluates the `AUTOPROBER_RUNTIME_ROOT` environment variable with a fallback to `~/.local/share/autoprober`, constructing absolute `pathlib.Path` handles for runtime artifacts:

```python
RUNTIME_ROOT = Path(os.environ.get("AUTOPROBER_RUNTIME_ROOT", "~/.local/share/autoprober")).expanduser()
CALIBRATION_PATH = RUNTIME_ROOT / "calibration.json"
FLATFIELD_PATH = RUNTIME_ROOT / "flatfield.jpg"
TARGET_INFO_PATH = RUNTIME_ROOT / "target_info.json"
```
*[autoprober/paths.py:12-15]()*

### Diagram: Configuration Loading & Path Resolution Architecture
```mermaid
graph TD
    Env["Environment Variables (config/autoprober.example.env)"] -->|Reads AUTOPROBER_RUNTIME_ROOT| PathsPy["autoprober/paths.py"]
    PathsPy -->|Defines RUNTIME_ROOT| RootDir["~/.local/share/autoprober/"]
    RootDir --> CalJson["CALIBRATION_PATH: calibration.json"]
    RootDir --> FlatJpg["FLATFIELD_PATH: flatfield.jpg"]
    RootDir --> TargetJson["TARGET_INFO_PATH: target_info.json"]

    subgraph "Code Entity Space"
      PathsPy
      CalJson
      FlatJpg
      TargetJson
    end

    subgraph "Natural Language Space"
      Env
      RootDir
    end
```
Sources: `autoprober/paths.py:1-16`(), `config/autoprober.example.env:1-20`()

---

## Starting and Bootstrapping the Dashboard

Once dependencies are installed and environment variables are exported (or placed in a local `.env` file), the web dashboard control plane can be launched.

### Diagram: Installation and Execution Bootstrap Pipeline
```mermaid
graph LR
    PyProj["pyproject.toml"] -->|Parsed by| UV["uv sync"]
    UV -->|Installs| Flask["flask (Dependency)"]
    UV -->|Installs| PySerial["pyserial (Dependency)"]
    EnvFile["autoprober.example.env"] -->|Defines config| Runtime["RUNTIME_ROOT (paths.py)"]
    Flask -->|Runs server on| StartCmd["Dashboard App Start"]

    subgraph "Code Entity Space"
      PyProj
      UV
      Flask
      PySerial
      Runtime
    end

    subgraph "Natural Language Space"
      EnvFile
      StartCmd
    end
```

To run the application stack interactively or via systemd service wrappers, invoke Python with the environment configured:
```bash
export AUTOPROBER_RUNTIME_ROOT=~/.local/share/autoprober
python -m flask run --host=0.0.0.0 --port=5000
```

Sources: `pyproject.toml:1-10`(), `uv.lock:1-24`(), `autoprober/paths.py:1-16`(), `config/autoprober.example.env:1-20`()

---

# Page: Hardware Build & Bill of Materials

# Hardware Build & Bill of Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cad/clamp_fixed_mount.stl](cad/clamp_fixed_mount.stl)
- [cad/endstop_tabs.stl](cad/endstop_tabs.stl)
- [cad/sliding_carriage.stl](cad/sliding_carriage.stl)
- [docs/BOM.md](docs/BOM.md)
- [docs/images/autoprober-assembly-2.jpg](docs/images/autoprober-assembly-2.jpg)

</details>



## Purpose and Scope

This page specifies the physical hardware requirements, mechanical assembly assets, electrical wiring architecture, and comprehensive Bill of Materials (BOM) for the AutoProber flying-probe automation stack. The physical build integrates a 3018 CNC motion platform, a UVC digital microscope, a LAN-connected SCPI oscilloscope, and a dedicated optical endstop circuit to provide safe, automated contact probing.

Sources: `docs/BOM.md:1-14`

---

## Core Hardware Platform

The AutoProber physical machine relies on four primary subsystems:

1. **Motion Platform**: A Genmitsu 3018-PROVer V2 CNC Router (machine-only variant) running GRBL firmware, providing USB serial motion control and hardware limits [docs/BOM.md:7-9]().
2. **Vision Subsystem**: A lightweight USB 2.0 UVC digital microscope exposed at `/dev/video0`, capable of 1600x1200 snapshots for visual anchoring and field-of-view calibration [docs/BOM.md:10]().
3. **Measurement & Safety Readout**: A Siglent SDS1104X-E oscilloscope communicating over LAN via SCPI commands [docs/BOM.md:11](). Channel 4 monitors the optical endstop voltage state, while Channel 1 is reserved for pogo pin electrical measurement [docs/BOM.md:11]().
4. **Power Control**: A Matter-compatible smart power strip controlled via `chip-tool` integration on the dashboard host [docs/BOM.md:12]().

```mermaid
graph TD
    subgraph "Hardware Topography"
        CNC["Genmitsu3018CNC"] -->|"Serial /dev/ttyUSB0"| PyCNC["autoprober/cnc.py"]
        Scope["SiglentSDS1104XE"] -->|"LAN SCPI Socket"| PyScope["autoprober/scope.py"]
        Cam["UVCUSBMicroscope"] -->|"V4L2 /dev/video0"| PyCam["autoprober/microscope.py"]
        Outlet["MatterSmartOutlet"] -->|"CLI chip-tool"| PyApp["Dashboard Control Plane"]
    end
```
*Figure 1: Hardware integration mapping physical devices to core Python modules.*

Sources: `docs/BOM.md:5-13`

---

## Probe and Safety Assembly

The custom toolhead houses both the optical safety endstop and the spring-compliant pogo pin probe. To preserve non-negotiable safety guarantees, the contact detection circuit is completely isolated from the CNC controller's probe header [docs/BOM.md:20, 39]().

- **Contact Detection**: A 5V optical endstop module (G/S/V pinout) powered by an external 5V USB wall charger [docs/BOM.md:20, 24](). Its output signal is routed directly to Oscilloscope Channel 4 [docs/BOM.md:20, 41]().
- **Measurement Path**: Spring-loaded pogo pins with receptacles connected via a BNC female to bare-wire RG316 pigtail to Oscilloscope Channel 1 [docs/BOM.md:19, 22, 42]().
- **Mechanical Compliance**: A small compression spring provides controlled travel within the floating pogo carriage [docs/BOM.md:21]().

```mermaid
graph TD
    subgraph "Probe and Safety Assembly"
        Ext5V["External 5V USB Charger"] -->|"5V/GND Pigtail"| OpticalEndstop["5V Optical Endstop"]
        OpticalEndstop -->|"Signal Voltage"| ScopeC4["Siglent Channel 4"]
        PogoPin["Spring Pogo Pin Probe"] -->|"RG316 BNC Pigtail"| ScopeC1["Siglent Channel 1"]
        Spring["Compression Spring"] -->|Compliance| Carriage["Sliding Carriage"]
    end
```
*Figure 2: Electrical and mechanical routing of probe measurement and optical safety circuits.*

Sources: `docs/BOM.md:15-26, 37-45`

---

## Bill of Materials (BOM)

### Core Hardware
| Category | Part | Notes | Amazon Search |
|---|---|---|---|
| Motion platform | Genmitsu 3018-PROVer V2 CNC Router, machine-only variant | GRBL-compatible CNC platform. Requires USB serial control and working hard limits. | [Search](https://www.amazon.com/s?k=Genmitsu+3018-PROVer+V2+CNC+Router) [docs/BOM.md:7-9]() |
| Vision | Plugable USB Digital Microscope, or similar lightweight UVC microscope | Tested class is a USB 2.0 UVC microscope exposed as `/dev/video0`, 1600x1200 snapshot capable. | [Search](https://www.amazon.com/s?k=Plugable+USB+Digital+Microscope) [docs/BOM.md:10]() |
| Measurement & safety readout | Siglent SDS1104X-E oscilloscope | Used over LAN/SCPI. Channel 4 reads optical endstop voltage; Channel 1 is reserved for pogo measurement. | [Search](https://www.amazon.com/s?k=Siglent+SDS1104X-E) [docs/BOM.md:11]() |
| Power control | UseeLink Matter smart power strip, or compatible controllable outlet strip | Used for lab outlet state/control. Dashboard support assumes Matter `chip-tool` behavior. | [Search](https://www.amazon.com/s?k=UseeLink+Matter+smart+power+strip) [docs/BOM.md:12]() |
| Control host | Linux PC, mini PC, or laptop | Needs USB for CNC/microscope, LAN access to scope, Python runtime, and CPU for image capture/stitching. | [Search](https://www.amazon.com/s?k=linux+mini+pc+usb+ethernet) [docs/BOM.md:13]() |

Sources: `docs/BOM.md:5-14`

### Probe & Safety Assembly
| Category | Part | Notes | Amazon Search |
|---|---|---|---|
| Contact probe | Spring-loaded pogo pins with receptacles | Choose tip shape and travel suitable for target. Record dimensions before editing CAD. | [Search](https://www.amazon.com/s?k=spring+loaded+pogo+pin+receptacle) [docs/BOM.md:17-19]() |
| Contact detection | 5V optical endstop module, G/S/V style | Powered from external 5V supply. Output read by oscilloscope Channel 4. Do not wire into CNC probe header. | [Search](https://www.amazon.com/s?k=5V+optical+endstop+module+G+S+V) [docs/BOM.md:20]() |
| Compliance | Light compression spring | Provides controlled travel for floating pogo carriage. Verify spring force before real boards. | [Search](https://www.amazon.com/s?k=small+compression+spring+assortment) [docs/BOM.md:21]() |
| Pogo signal cable | BNC female to bare-wire RG316 pigtail | Carries pogo measurement path to oscilloscope Channel 1. Keep separate from contact detection. | [Search](https://www.amazon.com/s?k=BNC+female+to+bare+wire+RG316+pigtail) [docs/BOM.md:22]() |
| Scope probes/leads | Oscilloscope probes and ground leads | C4 probe tip to optical endstop output; C4 ground clips to endstop ground. C1 for pogo measurement. | [Search](https://www.amazon.com/s?k=oscilloscope+probe+10x+BNC) [docs/BOM.md:23]() |
| Sensor power | 5V USB wall charger | Powers optical endstop externally. Use stable supply. | [Search](https://www.amazon.com/s?k=5V+USB+wall+charger) [docs/BOM.md:24]() |
| Sensor power pigtail | USB to bare-wire power cable | Feeds 5V/GND to optical endstop from USB charger. | [Search](https://www.amazon.com/s?k=USB+to+bare+wire+power+cable+5V) [docs/BOM.md:25]() |

Sources: `docs/BOM.md:15-26`

### Mechanical & Fixturing
| Category | Part | Notes | Amazon Search |
|---|---|---|---|
| Custom toolhead | Printed fixed mount, sliding carriage, and endstop tabs | Printable STL files in `cad/`. Verify microscope diameter, pogo dimensions, endstop location, and CNC clearance. | Not purchased [docs/BOM.md:29-31]() |
| 3D printer filament | PLA/PETG or suitable engineering filament | PETG or stronger material preferred for parts under repeated stress. | [Search](https://www.amazon.com/s?k=PETG+filament+1.75mm) [docs/BOM.md:32]() |
| Board fixture | PCB clamps, low-profile hold-downs, or fixture plate | Target must not shift during imaging/probing. Keep clamps out of microscope/probe travel path. | [Search](https://www.amazon.com/s?k=CNC+PCB+clamps+hold+down) [docs/BOM.md:33]() |
| Fasteners | M3 screw/nut/washer assortment | For printed mounts and fixture hardware. Confirm sizes against CAD before buying. | [Search](https://www.amazon.com/s?k=M3+screw+nut+washer+assortment) [docs/BOM.md:34]() |
| Wires | Dupont jumper wires / silicone hookup wire | For low-voltage endstop wiring and prototype harnesses. Use strain relief. | [Search](https://www.amazon.com/s?k=dupont+jumper+wires+silicone+hookup+wire) [docs/BOM.md:35]() |

Sources: `docs/BOM.md:27-36`

---

## Mechanical 3D-Printable Components (`cad/`)

The repository includes OpenSCAD-generated STL models in the `cad/` directory for assembling the custom toolhead assembly:

- `cad/clamp_fixed_mount.stl`: Secures the microscope and structural mounting collar to the CNC z-axis carriage.
- `cad/sliding_carriage.stl`: Houses the spring-compliant pogo pin probe mechanism allowing vertical compliance during touch descent.
- `cad/endstop_tabs.stl`: Trigger flags and mounting brackets for the 5V optical endstop used by the safety monitoring loop.

Sources: `cad/clamp_fixed_mount.stl:1-277()`, `cad/sliding_carriage.stl:1-271()`, `cad/endstop_tabs.stl:1-292()`, `docs/BOM.md:31()`

---

## Non-Negotiable Wiring Rules

1. **Isolation of Probe Header**: The CNC controller's native probe header is strictly unused; contact safety is handled independently [docs/BOM.md:39]().
2. **External Power**: The optical endstop must be powered by an isolated external 5V supply [docs/BOM.md:40]().
3. **Channel Assignment**: Oscilloscope Channel 4 reads optical endstop voltages, while Channel 1 handles pogo signal measurement [docs/BOM.md:41-42]().
4. **GRBL Pn:P Ignored**: GRBL pin state flags (`Pn:P`) are untrusted; safety evaluation relies entirely on hardware voltage thresholding via Channel 4 [docs/BOM.md:43]().

Sources: `docs/BOM.md:37-45`

---

# Page: Safety Model

# Safety Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [autoprober/safety.py](autoprober/safety.py)
- [docs/safety.md](docs/safety.md)

</details>



The purpose of this page is to outline the non-negotiable safety architecture of AutoProber. The system prevents catastrophic head crashes and physical damage by decoupling safety-critical sensing from the CNC controller's native probe inputs. Instead, it relies on an independent oscilloscope-based optical endstop monitor, continuous background polling, and an unrecoverable STOP state.

Sources: [AGENTS.md:1-52](), [autoprober/safety.py:1-6](), [docs/safety.md:1-12]()

---

## Non-Negotiable Safety Architecture

AutoProber enforces strict separation between motion execution and safety monitoring. The primary pillars of this architecture are:
1. **Untrusted GRBL `Pn:P`**: The CNC controller's probe input pin flag (`Pn:P`) is ignored for safety decisions. Real axis limit flags (`Pn:X`, `Pn:Y`, `Pn:Z`) or explicit hardware checks are required [AGENTS.md:8-23]().
2. **Independent Channel 4 Optical Endstop**: The optical break-beam endstop is wired directly to an external Siglent oscilloscope on Channel 4. Voltages below `1.0V` indicate a triggered beam, voltages between `1.0V` and `4.5V` indicate a wiring or sensor fault, and voltages `>= 4.5V` indicate a clear path [AGENTS.md:24-46](), [docs/safety.md:3-10]().
3. **Continuous Background Monitoring**: Safety checks cannot be performed as a single pre-move verification. An active polling thread monitors Channel 4 continuously during all movements [AGENTS.md:47-81](), [autoprober/safety.py:53-124]().
4. **Feed Hold and Unrecoverable STOP**: When a trigger or fault occurs, `EndstopMonitor` immediately issues a CNC feed hold, logs the event, and latches into an unrecoverable stop state that requires manual operator clearance [AGENTS.md:82-94](), [autoprober/safety.py:100-111]().

```mermaid
graph TD
    A["Scope"] -->|"measure_mean(4)"| B["classify_endstop_voltage()"]
    B -->|"EndstopState"| C["EndstopMonitor"]
    C -->|"hold_callback"| D["CNC.feed_hold()"]
    C -->|"require_clear()"| E["RuntimeError / STOP"]
```
Sources: [AGENTS.md:8-81](), [autoprober/safety.py:25-124]()

---

## Safety State Machine and Flow

The safety model governs state transitions from a healthy operational baseline into an immediate feed-hold arrest upon encountering ambiguous voltages or beam breaks. 

```mermaid
stateDiagram-v2
    state "EndstopMonitor._loop()" as Loop {
        [*] --> CLEAR
        CLEAR --> TRIGGERED: "voltage < 1.0V"
        CLEAR --> FAULT: "1.0V <= voltage < 4.5V"
        TRIGGERED --> STOP: "_enter_stop()"
        FAULT --> STOP: "_enter_stop()"
    }
    STOP --> LOCKED: "require_clear() raises RuntimeError"
    LOCKED --> [*]: "Manual Operator Recovery"
```
Sources: [AGENTS.md:36-44](), [autoprober/safety.py:19-33](), [autoprober/safety.py:100-124]()

---

## Child Safety Modules

For deeper technical implementation details, refer to the following child pages:

- **[EndstopMonitor and Voltage Classification](#2.1)** — Detailed documentation on `autoprober/safety.py`, covering the `EndstopState` enum, voltage threshold logic (`classify_endstop_voltage`), background thread polling (`EndstopMonitor`), `SafetySnapshot` structures, and `hold_callback` wiring.
- **[KILL Latch and Fault Recovery](#2.2)** — Detailed documentation on `autoprober/kill.py`, covering latch semantics, dashboard KILL endpoints, CNC alarm and limit-pin latching, and manual operator recovery procedures.

Sources: [autoprober/safety.py:1-124](), [docs/safety.md:1-12]()

---

# Page: EndstopMonitor and Voltage Classification

# EndstopMonitor and Voltage Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprober/safety.py](autoprober/safety.py)
- [autoprober/scope.py](autoprober/scope.py)

</details>



## Purpose and Scope

This page provides a deep technical dive into the safety primitives implemented in `autoprober/safety.py` and their integration with the Siglent oscilloscope interface in `autoprober/scope.py`. The safety architecture relies on an independent Channel 4 optical endstop to continuously monitor machine safety, classify sensor voltages, trigger faults, and halt motion via configurable callbacks before hardware damage occurs.

Sources: `autoprober/safety.py:1-6](), [autoprober/scope.py:1-12]()`

---

## 1. Voltage Classification and Endstop States

The safety subsystem models the optical endstop using the `EndstopState` enumeration and the voltage classification function `classify_endstop_voltage()`. 

The optical endstop voltage read from oscilloscope Channel 4 determines the machine's safety posture across three distinct states:
- `EndstopState.CLEAR`: Voltage is $\ge 4.5\text{V}$, indicating normal operation and an open/safe optical path.
- `EndstopState.TRIGGERED`: Voltage is $< 1.0\text{V}$, indicating that the optical beam is broken or the endstop is physically triggered.
- `EndstopState.FAULT`: Voltage is between $1.0\text{V}$ and $4.5\text{V}$ (inclusive of bounds logic errors or ambiguous levels), or `None` (read failure/disabled channel), indicating sensor failure, loose wiring, or an indeterminate electrical state.

```mermaid
graph TD
    VoltageInput["Voltage Measurement (Optional[float])"] --> CheckNone{"voltage is None?"}
    CheckNone -->|Yes| StateFault["EndstopState.FAULT"]
    CheckNone -->|No| CheckTriggered{"voltage < 1.0V"}
    CheckTriggered -->|Yes| StateTriggered["EndstopState.TRIGGERED"]
    CheckTriggered -->|No| CheckFaultRange{"voltage < 4.5V"}
    CheckFaultRange -->|Yes| StateFault
    CheckFaultRange -->|No| StateClear["EndstopState.CLEAR"]
```
*Title: Voltage Classification Logic*

Sources: `autoprober/safety.py:19-33]()`

---

## 2. Safety Snapshots and Guardrails

To capture immutable state snapshots across application layers, the module exposes the `SafetySnapshot` dataclass. Functions or threads requiring active safety verification invoke `require_clear()`.

- `SafetySnapshot`: A frozen dataclass containing `state` (`EndstopState`), `voltage` (`Optional[float]`), and `reason` (`str`).
- `require_clear()`: Inspects the monitor's `triggered` flag and raises a `RuntimeError` populated with `stop_reason` if safety has been compromised.

```mermaid
classDiagram
    class EndstopState {
        <<enumeration>>
        CLEAR
        TRIGGERED
        FAULT
    }
    class SafetySnapshot {
        +EndstopState state
        +Optional[float] voltage
        +str reason
    }
    class EndstopMonitor {
        +scope scope
        +int channel
        +float poll_interval
        +Callable hold_callback
        +bool triggered
        +Optional[float] last_voltage
        +EndstopState stop_state
        +str stop_reason
        +start() None
        +stop() None
        +snapshot() SafetySnapshot
        +require_clear() None
        +_enter_stop(state, voltage) None
        +_loop() None
    }
    SafetySnapshot --> EndstopState : uses
    EndstopMonitor --> SafetySnapshot : produces
    EndstopMonitor --> EndstopState : classifies
```
*Title: Safety Classes and Architecture*

Sources: `autoprober/safety.py:46-99]()`

---

## 3. Background Polling Architecture

The `EndstopMonitor` class runs an independent daemon thread that continuously polls oscilloscope Channel 4 to enforce safety rules asynchronously during probe operations.

### Thread Lifecycle and Polling Loop
- `start()`: Clears stop flags, resets error states, and spawns a daemon thread named `endstop-monitor` targeting `_loop()` [autoprober/safety.py:79-86]().
- `stop()`: Signals the `_stop_event` thread event and joins the thread with a 2-second timeout [autoprober/safety.py:88-92]().
- `_loop()`: Executes a blocking loop every `poll_interval` (default `0.1s`), fetching the mean voltage from the oscilloscope via `scope.measure_mean()` [autoprober/safety.py:112-124](). If an exception occurs during the SCPI query, it logs the error, sets voltage to `None`, and routes it through classification [autoprober/safety.py:114-121]().

```mermaid
sequenceDiagram
    participant Monitor as EndstopMonitor
    participant Thread as _loop() [Thread]
    participant Scope as Scope (scope.py)

    Monitor->>Thread: start() [spawn thread]
    loop While not _stop_event
        Thread->>Scope: measure_mean(channel=4)
        Scope-->>Thread: voltage float or exception
        Thread->>Thread: classify_endstop_voltage(voltage)
        alt State == CLEAR
            Thread->>Thread: sleep(poll_interval)
        else State != CLEAR
            Thread->>Monitor: _enter_stop(state, voltage)
            Note over Monitor: Sets triggered = True, invokes hold_callback
        end
    end
```
*Title: EndstopMonitor Background Polling Sequence*

Sources: `autoprober/safety.py:53-124](), [autoprober/scope.py:58-65]()`

---

## 4. Hold Callback and Fault Response

When any state other than `CLEAR` is detected during background polling, `EndstopMonitor._enter_stop()` executes immediately to lock the system into a safe posture.

1. **State Transition**: Sets `self.triggered = True`, records the fault state, and formats a descriptive failure string using `describe_endstop_state()` [autoprober/safety.py:100-103]().
2. **Logging**: Emits a structured log entry via `log(self.log_source, ...)` [autoprober/safety.py:104]().
3. **Hold Callback Wiring**: If a `hold_callback` was supplied during initialization and `_hold_sent` is false, it executes the callback function (typically wired to trigger a CNC feed hold or system halt) within a defensive try/except wrapper [autoprober/safety.py:105-111]().

Sources: `autoprober/safety.py:100-111]()`

---

# Page: KILL Latch and Fault Recovery

# KILL Latch and Fault Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard.py](apps/dashboard.py)
- [autoprober/kill.py](autoprober/kill.py)
- [docs/safety.md](docs/safety.md)

</details>



## Purpose and Scope
This page details the **KILL Latch** architecture implemented in `autoprober/kill.py` and its integration with the web control plane in `apps/dashboard.py`. The KILL latch represents the non-negotiable safety stop mechanism of the AutoProber system. Unlike a temporary feed hold, a KILL state is persistent, locks out all motion and automation commands, terminates active subprocesses, and requires explicit manual operator intervention to clear.

---

## 1. KILL Latch Semantics and File Persistence (`autoprober/kill.py`)

The AutoProber safety model avoids volatile in-memory boolean flags for critical stop conditions. Instead, the KILL state is persisted to the filesystem via a designated latch file (`KILL_PATH`). This ensures that even if the Flask dashboard server crashes, restarts, or loses power while a fault is active, the system remains locked down upon reboot.

By default, the path is set to `~/.local/state/autoprober/autoprober.kill`, but it can be overridden via the environment variable `AUTOPROBER_KILL_PATH` [autoprober/kill.py:10-10]().

The core interface in `autoprober/kill.py` consists of four functions:
* `latch_kill(reason: str)`: Creates the parent directories and writes an ISO timestamp alongside the descriptive reason string to `KILL_PATH` [autoprober/kill.py:13-18]().
* `clear_kill()`: Removes `KILL_PATH` from the filesystem; handles `FileNotFoundError` gracefully if no latch is present [autoprober/kill.py:21-25]().
* `kill_active()` -> `bool`: Returns `True` if `KILL_PATH` exists on disk [autoprober/kill.py:28-29]().
* `kill_reason()` -> `str`: Returns the contents of `KILL_PATH` if it exists, or an empty string otherwise [autoprober/kill.py:32-35]().

```mermaid
graph TD
    A["OperatorFaultOrAlarm"] --> B["latchingFunction"]
    B --> C["autoprober/kill.py:latch_kill"]
    C --> D["FileSystemState: KILL_PATH"]
    D --> E["autoprober/kill.py:kill_active"]
    D --> F["autoprober/kill.py:kill_reason"]
    E --> G["DashboardAndWorkflowsLocked"]
    
    sub5["Code Entities"]
    sub5 --> C
    sub5 --> E
    sub5 --> F
```
*Sources: [autoprober/kill.py:1-35]*

---

## 2. Dashboard KILL Enforcement and Endpoints (`apps/dashboard.py`)

The Flask dashboard (`apps/dashboard.py`) enforces the KILL latch across REST endpoints and background processes. When a KILL is latched, incoming movement, calibration, or workflow execution requests are immediately rejected.

### Enforcement Mechanisms
* **Request Guard (`_require_no_kill`)**: Intercepts operations by checking `kill.kill_active()`. If active, it invokes `_kill_response()` which returns an HTTP `423 Locked` status code along with the active `kill_reason()` [apps/dashboard.py:91-98]().
* **Subprocess Termination (`_kill_autoprober_jobs`)**: When `_latch_kill(reason)` is called, the dashboard executes a `pkill -f` command via `subprocess.run` to terminate any running workflow scripts (`apps/home.py`, `apps/calibrate.py`, `apps/preflight.py`) immediately [apps/dashboard.py:101-116]().

```mermaid
graph TD
    A["IncomingDashboardRequest"] --> B["apps/dashboard.py:_require_no_kill"]
    B --> C{"autoprober/kill.py:kill_active"}
    C -- "True" --> D["apps/dashboard.py:_kill_response (HTTP 423)"]
    C -- "False" --> E["ProceedWithAPIRequest"]
    
    F["FaultDetected"] --> G["apps/dashboard.py:_latch_kill"]
    G --> H["autoprober/kill.py:latch_kill"]
    G --> I["apps/dashboard.py:_kill_autoprober_jobs"]
    I --> J["TerminateSubprocesses (pkill)"]
```
*Sources: [autoprober/kill.py:28-29](), [apps/dashboard.py:91-116]*

---

## 3. CNC Alarm and Limit-Pin Latching

During runtime, the dashboard polls the CNC controller status. If the CNC transitions into an `Alarm` state or encounters physical limit switch triggers, the system automatically escalates the condition to a full system KILL.

### Alarm & Pin Inspection Logic
* `_status_is_alarm(status)`: Inspects the status dictionary to determine if the state string begins with `alarm` (case-insensitive) [apps/dashboard.py:135-137]().
* `_real_limit_pins(status)`: Filters the active hardware pins reported by GRBL (`Pn:` flags) to isolate genuine axis limits (`X`, `Y`, `Z`) [apps/dashboard.py:128-133]().
* `_maybe_latch_cnc_alarm(status)`: Combines alarm detection and pin validation. If an alarm occurs alongside real limit pins, it latches the kill with a detailed message specifying the pins; otherwise, it latches a generic CNC alarm state [apps/dashboard.py:118-126]().

```mermaid
graph TD
    A["CNCStatusPoll"] --> B["apps/dashboard.py:_maybe_latch_cnc_alarm"]
    B --> C["apps/dashboard.py:_status_is_alarm"]
    B --> D["apps/dashboard.py:_real_limit_pins"]
    C --> E{"IsAlarm?"}
    D --> F{"HasAxisPins X,Y,Z?"}
    E -- "Yes" --> G["apps/dashboard.py:_latch_kill"]
    F -- "Yes" --> G
    G --> H["autoprober/kill.py:latch_kill"]
```
*Sources: [apps/dashboard.py:118-137]*

---

## 4. Manual Operator Recovery Procedure

Because a KILL latch represents a persistent safety lockout, the system **never** attempts automatic recovery (`AGENTS.md` and runtime rules forbid self-clearance). Once a KILL has been triggered, recovery requires deliberate human intervention:

1. **Physical Inspection**: The operator must inspect the physical machine, probe toolhead, wiring, and target area to determine the root cause of the fault (e.g., optical endstop trip, hard limit switch collision, or unexpected CNC alarm).
2. **Resolve Hardware Fault**: Clear any physical obstructions, reset limit switches, or ensure voltage levels on Channel 4 return to a clear state (`>= 4.5V`) [docs/safety.md:5-9]().
3. **Unlock CNC**: Send a GRBL unlock command (`$X`) via the dashboard interface or CLI to clear the CNC controller alarm state.
4. **Clear the KILL Latch**: Remove the persistence file by invoking the dashboard's clear endpoint or calling `autoprober.kill.clear_kill()` programmatically [autoprober/kill.py:21-25]().
5. **Run Preflight Verification**: Execute `apps/preflight.py` to re-verify endstop voltage classifications and communications before resuming any probing operations [apps/preflight.py]().

```mermaid
graph TD
    A["KillLatchedState"] --> B["OperatorInspectsHardware"]
    B --> C["ResolvePhysicalFaultOrEndstopTrip"]
    C --> D["UnlockCNCController ($X)"]
    D --> E["ClearKillFile (autoprober/kill.py:clear_kill)"]
    E --> F["RunPreflightCheck (apps/preflight.py)"]
    F --> G["ResumeOperations"]
```
*Sources: [autoprober/kill.py:21-25](), [docs/safety.md:1-13]*

---

# Page: autoprober Core Library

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

# Page: CNC Motion Control

# CNC Motion Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprober/cnc.py](autoprober/cnc.py)
- [docs/devices/cnc.md](docs/devices/cnc.md)

</details>



## Purpose and Scope
This page details the implementation of CNC motion control within the AutoProber stack, centered on the `autoprober/cnc.py` module [autoprober/cnc.py:1-163](). It covers the serial communication link to GRBL controllers, regular expression-based status string parsing (extracting machine coordinates `MPos` and limit pin flags), motion primitives (`move_absolute`, `move_relative`), and safety/lifecycle controls (`wait_for_idle`, `home`, `unlock`, `feed_hold`).

Sources: [autoprober/cnc.py:1-163](), [docs/devices/cnc.md:1-7]()

---

## GRBL Status Parsing and Protocol
Communication with the GRBL controller relies on synchronous serial line-based message exchange. Status queries (`?`) elicit an immediate status report string from the controller matching the angle-bracketed format `<State|MPos:X,Y,Z|...>` [autoprober/cnc.py:93-100](). 

The module defines a compiled regular expression `STATUS_RE` to parse this wire format [autoprober/cnc.py:13-15]():

```python
STATUS_RE = re.compile(
    r"^<(?P<state>[^|>]+)\|MPos:(?P<x>-?\d+(?:\.\d+)?),(?P<y>-?\d+(?:\.\d+)?),(?P<z>-?\d+(?:\.\d+)?)(?P<rest>.*)>$"
)
```

The function `parse_status(line: str)` processes raw status lines [autoprober/cnc.py:22-43]():
1. Matches the line against `STATUS_RE`.
2. Extracts the execution state (`state`) such as `Idle`, `Run`, or `Alarm`.
3. Parses machine coordinate float values for `mpos` (`x`, `y`, `z`).
4. Inspects the optional `rest` group for `Pn:` flags (pin states). While raw pin flags can be present, AutoProber specifically filters for physical limit axis flags (`X`, `Y`, `Z`) within the remainder string [autoprober/cnc.py:28-32]().

```mermaid
graph TD
    A["RawSerialLine"] -->|"parse_status(line)"| B["STATUS_RE"]
    B --> C["Group: state"]
    B --> D["Group: MPos (x, y, z)"]
    B --> E["Group: rest (Pn flags)"]
    E --> F["Extract Pins (X, Y, Z)"]
    C --> G["Status Dictionary"]
    D --> G
    F --> G

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Status parsing data flow from raw serial text to structured dictionary format via `parse_status()`.*

Sources: [autoprober/cnc.py:13-43]()

---

## The `CNC` Runtime Wrapper Class
The `CNC` class encapsulates the physical serial connection, environment variable configuration fallback, and command serialization [autoprober/cnc.py:46-76]().

### Configuration and Initialization
* `port`: Read from `AUTOPROBER_CNC_PORT` environment variable, defaulting to `/dev/ttyUSB0` [autoprober/cnc.py:50]().
* `baud`: Read from `AUTOPROBER_CNC_BAUD` environment variable, defaulting to `115200` [autoprober/cnc.py:51]().
* `connect()`: Instantiates the `serial.Serial` transport with a 2-second timeout, clears input buffers, sends initialization carriage returns, and logs the link state [autoprober/cnc.py:55-64]().
* `close()`: Safely terminates the underlying serial connection [autoprober/cnc.py:66-70]().

### Low-Level Communication
* `_write(command: str)`: Internal helper that appends a newline (`\n`) to the command string, writes it via ASCII encoding, and logs outgoing traffic using `log()` [autoprober/cnc.py:71-76]().
* `get_status()`: Writes `?` to the serial buffer, scans incoming lines up to a 2-second deadline, validates angle-bracket wrappers, and invokes `parse_status()` [autoprober/cnc.py:90-101]().
* `read_settings()`: Sends `$$` to query GRBL configuration parameters, parsing lines matching `^\$(\d+)=(.+)$` until an `ok` response or timeout is reached [autoprober/cnc.py:103-120]().

Sources: [autoprober/cnc.py:46-120]()

---

## Motion Execution and Control Commands
Motion operations support absolute and relative positioning modes via G-code generation (`G90` for absolute, `G91` for relative, combined with linear interpolation `G1`) [autoprober/cnc.py:131-163]().

```mermaid
graph TD
    A["OperatorScript"] -->|"move_absolute(x, y, z, feed)"| B["CNC.move_absolute"]
    A -->|"move_relative(dx, dy, dz, feed)"| C["CNC.move_relative"]
    B --> D["_write('G90 G1 X... Y... Z... F...')"]
    C --> E["_write('G91 G1 X... Y... Z... F...')"]
    D --> F["GRBL Serial Link"]
    E --> F
    F -->|"wait_for_idle()"| G["CNC.get_status()"]
    G -->|"State == Idle"| H["Motion Complete"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Command interaction model bridging script-level motion calls to GRBL controller execution.*

### Motion and Safety Methods
* `move_absolute(x, y, z, feed)`: Formulates an absolute positioning command (`G90 G1`) with optional coordinate axes and feed rate (`F`) [autoprober/cnc.py:131-147]().
* `move_relative(dx, dy, dz, feed)`: Formulates an incremental positioning command (`G91 G1`) for relative deltas [autoprober/cnc.py:148-163]().
* `wait_for_idle(timeout, poll_interval)`: Polls `get_status()` in a loop until the GRBL `state` returns `Idle`, raising a `CNCError` on timeout [autoprober/cnc.py:121-130]().
* `unlock()`: Sends `$X` to clear alarm states [autoprober/cnc.py:77-80]().
* `home()`: Sends `$H` to initiate the homing cycle [autoprober/cnc.py:81-83]().
* `feed_hold()`: Immediately writes the single-byte feed hold command (`!`) to the serial stream without newline formatting, pausing motion instantly [autoprober/cnc.py:84-89]().

Sources: [autoprober/cnc.py:77-163](), [docs/devices/cnc.md:1-7]()

---

# Page: Oscilloscope (SCPI) Interface

# Oscilloscope (SCPI) Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprober/scope.py](autoprober/scope.py)
- [docs/devices/oscilloscope.md](docs/devices/oscilloscope.md)

</details>



The oscilloscope module (`autoprober/scope.py`) provides a robust LAN-based SCPI (Standard Commands for Programmable Instruments) socket client designed to interface with Siglent oscilloscopes [autoprober/scope.py:1-69](). It handles socket connection lifecycles, configuration via environment variables, automated command querying, parameter extraction via regular expressions, and integrates directly with the safety subsystem to monitor optical endstops and measurement channels.

---

## Channel Roles: Channel 1 vs. Channel 4

The AutoProber hardware setup allocates distinct roles to the oscilloscope channels:

*   **Channel 1 (`C1`)**: Designated as the active pogo pin measurement input [docs/devices/oscilloscope.md:5-5](). It captures voltage signals returned during probing actions and continuity checks.
*   **Channel 4 (`C4`)**: Dedicated to monitoring the optical endstop voltage [docs/devices/oscilloscope.md:5-5](). The voltage level on Channel 4 is continuously evaluated to determine physical boundary conditions and safety clearances.

```
+-------------------------------------------------------+
|                Hardware Channels                      |
+-------------------------------------------------------+
|  Channel 1 (C1)  --> Pogo Measurement Input          |
|  Channel 4 (C4)  --> Optical Endstop Voltage Monitor  |
+-------------------------------------------------------+
```

Sources: [docs/devices/oscilloscope.md:1-7]()

---

## The `Scope` Class Architecture

The primary entry point for interaction with the oscilloscope is the `Scope` class defined in `autoprober/scope.py` [autoprober/scope.py:17-69](). 

### Initialization and Configuration
When instantiated, `Scope` reads environment variables to configure its network parameters if explicit arguments are not provided [autoprober/scope.py:18-24]():
*   `AUTOPROBER_SCOPE_HOST`: Defaults to `127.0.0.1` [autoprober/scope.py:19-19].
*   `AUTOPROBER_SCOPE_PORT`: Defaults to `5025` [autoprober/scope.py:20-20].
*   `timeout`: Socket timeout duration (default `3` seconds) [autoprober/scope.py:18-21].
*   `quiet`: Suppresses logging output when set to `True` [autoprober/scope.py:18-22].

### Context Manager and Socket Lifecycle
The class implements the Python context manager protocol (`__enter__` and `__exit__`), ensuring that network sockets are cleanly opened upon entering a `with` block and closed upon exit [autoprober/scope.py:32-43]().

```
+-----------------------------------------------------------------+
|                  Natural Language to Code Space                 |
+-----------------------------------------------------------------+
| "Connect to Scope"   --> Scope.connect() [autoprober/scope.py:25]
| "Query Identification" --> Scope.idn() [autoprober/scope.py:55]
| "Measure Mean Voltage" --> Scope.measure_mean() [autoprober/scope.py:58]
| "Read Optical Endstop" --> Scope.read_endstop() [autoprober/scope.py:67]
+-----------------------------------------------------------------+
```

Sources: [autoprober/scope.py:17-43]()

---

## SCPI Communication and Measurement Flow

Communication with the hardware is executed over raw TCP sockets using ASCII encoding terminated by newline characters [autoprober/scope.py:44-53]().

### Low-Level Queries
*   `Scope.connect(self)`: Establishes a TCP socket connection using `socket.AF_INET` and `socket.SOCK_STREAM` [autoprober/scope.py:25-31]().
*   `Scope.query(self, command: str) -> str`: Sends the SCPI command string, logs the transaction (unless `quiet=True`), and reads up to 4096 bytes of response data [autoprober/scope.py:44-53]().
*   `Scope.idn(self) -> str`: Queries the instrument identification string using the standard `*IDN?` command [autoprober/scope.py:55-56]().

### Parameter Extraction (`measure_mean`)
To retrieve averaged measurement data from a specific channel, `measure_mean(channel)` sends the SCPI command `C{channel}:PAVA? MEAN` [autoprober/scope.py:58-65](). 

1.  If the instrument response contains `****` (indicating an invalid or out-of-range measurement), the method returns `None` [autoprober/scope.py:60-61]().
2.  Otherwise, it applies the compiled regular expression `MEASURE_RE` (`r",\s*([-+]?\d+(?:\.\d+)?(?:E[-+]?\d+)?)V"`) to extract the floating-point voltage value [autoprober/scope.py:14-14, 62-65]().

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant S as "Scope (autoprober/scope.py)"
    participant Sock as "TCP Socket (Port 5025)"

    App->>S: "measure_mean(channel=1)"
    S->>Sock: "C1:PAVA? MEAN\n"
    Sock-->S: ", +1.234E+00V"
    Note over S: "Match MEASURE_RE regex"
    S-->App: "1.234 (float)"
```

Sources: [autoprober/scope.py:14-66]()

---

## Endstop Voltage Integration

The `read_endstop(channel=4)` method bridges raw oscilloscope telemetry with the safety classification logic [autoprober/scope.py:67-69](). 

It performs the following sequence:
1. Calls `self.measure_mean(channel)` to obtain the floating-point voltage from Channel 4 (default) [autoprober/scope.py:68-68].
2. Passes the resulting voltage to `classify_endstop_voltage(voltage)` (imported from `autoprober.safety`) to evaluate safety thresholds [autoprober/scope.py:11-11, 69-69].
3. Returns a tuple containing the evaluated `EndstopState` enum and the raw voltage value [autoprober/scope.py:69-69].

```mermaid
graph TD
    A["read_endstop(channel=4)"] --> B["measure_mean(4)"]
    B --> C["SCPI Query: C4:PAVA? MEAN"]
    C --> D["Extract Voltage via MEASURE_RE"]
    D --> E["classify_endstop_voltage(voltage)"]
    E --> F["Return (EndstopState, voltage)"]
```

Sources: [autoprober/scope.py:11-69]()

---

# Page: Microscope and Video Streaming

# Microscope and Video Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprober/microscope.py](autoprober/microscope.py)
- [docs/devices/microscope.md](docs/devices/microscope.md)
- [docs/devices/start-streamer.md](docs/devices/start-streamer.md)

</details>



## Purpose and Scope
This page covers the implementation of usb microscope integration and video streaming helpers in `autoprober/microscope.py`. It details the `Microscope` class, environmental configuration variables, `mjpg_streamer` process lifecycle management, snapshot acquisition logic, and hardware device enumeration considerations.

Sources: `autoprober/microscope.py:1-44` [autoprober/microscope.py:1-43](), `docs/devices/microscope.md:1-6` [docs/devices/microscope.md:1-5]()

---

## Microscope Class and Configuration

The core abstraction for interacting with the optical toolhead is the `Microscope` class defined in `autoprober/microscope.py` [autoprober/microscope.py:13-43](). It manages snapshot endpoint configurations and orchestrates capture actions.

During initialization (`__init__`), the class resolves the target snapshot URL using either the provided argument or the `AUTOPROBER_MICROSCOPE_SNAPSHOT_URL` environment variable, which defaults to `http://127.0.0.1:8080/?action=snapshot` [autoprober/microscope.py:14-18]().

```python
class Microscope:
    def __init__(self, snapshot_url: str | None = None):
        self.snapshot_url = snapshot_url or os.environ.get(
            "AUTOPROBER_MICROSCOPE_SNAPSHOT_URL",
            "http://127.0.0.1:8080/?action=snapshot",
        )
```

Sources: `autoprober/microscope.py:13-19` [autoprober/microscope.py:13-19]()

---

## Lifecycle Management and `mjpg_streamer`

To ensure the video feed is accessible for both visual operators and automated target validation, `Microscope` implements the `ensure_streamer_running` method [autoprober/microscope.py:20-35](). 

The method checks if `mjpg_streamer` is currently active by executing `pgrep -x mjpg_streamer` [autoprober/microscope.py:21](). If the return code is non-zero (indicating the service is not running), it spawns a background process using `subprocess.Popen` [autoprober/microscope.py:23-34]().

The streamer process is invoked with specific parameters:
- **Input plugin**: `input_uvc.so` bound to the device path specified by `AUTOPROBER_MICROSCOPE_DEV` (defaulting to `/dev/video0`), configured at 1600x1200 resolution and 15 frames per second [autoprober/microscope.py:28]().
- **Output plugin**: `output_http.so` on port `8080` serving web assets from `/usr/local/share/mjpg-streamer/www` [autoprober/microscope.py:30]().

```mermaid
graph TD
    A["Microscope.ensure_streamer_running"] --> B{"pgrep -x mjpg_streamer"}
    B -- "Running (rc == 0)" --> C["Return Existent Streamer"]
    B -- "Not Running (rc != 0)" --> D["subprocess.Popen(sudo mjpg_streamer)"]
    D --> E["input_uvc.so dev=/dev/video0 1600x1200@15fps"]
    D --> F["output_http.so port=8080"]
    D --> G["log(microscope, started mjpg-streamer)"]
```
Sources: `autoprober/microscope.py:20-35` [autoprober/microscope.py:20-35](), `docs/devices/start-streamer.md:7-11` [docs/devices/start-streamer.md:7-11]()

---

## Snapshot Capture and Validation

Capturing static frames for visual anchor analysis or calibration is performed via the `capture(out_path)` method [autoprober/microscope.py:37-43](). 

The capture sequence operates as follows:
1. Ensures the target parent directory exists using `Path(out_path).parent.mkdir(parents=True, exist_ok=True)` [autoprober/microscope.py:38-39]().
2. Opens an HTTP connection to `self.snapshot_url` with a 5-second timeout using `urllib.request.urlopen` [autoprober/microscope.py:40]().
3. Reads the raw image payload and writes it directly to the destination path [autoprober/microscope.py:41-42]().
4. Validates the resulting file size, returning `True` only if the written file exceeds 1024 bytes to protect against truncated or empty captures [autoprober/microscope.py:43]().

```mermaid
graph TD
    A["Microscope.capture(out_path)"] --> B["Path(out_path).parent.mkdir"]
    B --> C["urllib.request.urlopen(self.snapshot_url, timeout=5)"]
    C --> D["Read Response Data"]
    D --> E["Path.write_bytes(data)"]
    E --> F{"path.stat().st_size > 1024"}
    F -- "Yes" --> G["Return True"]
    F -- "No" --> H["Return False"]
```
Sources: `autoprober/microscope.py:37-44` [autoprober/microscope.py:37-43]()

---

## Architecture to Code Mapping

The following diagram bridges the high-level microscope control concepts to their concrete implementations within `autoprober/microscope.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["USB Microscope Wrapper"]
        NS2["Streamer Daemon Supervision"]
        NS3["Frame Snapshot Acquisition"]
    end

    subgraph "CodeEntitySpace"
        CE1["Microscope class in autoprober/microscope.py"]
        CE2["ensure_streamer_running() method"]
        CE3["capture(out_path: str) method"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
```
Sources: `autoprober/microscope.py:13-44` [autoprober/microscope.py:13-43]()

---

## Device Troubleshooting and Enumeration

If the USB microscope is unresponsive or fails to bind to `/dev/video0`, operators must check format configurations and reset the USB bus controllers on the host machine [docs/devices/start-streamer.md:27-38](). 

- **Format Check**: Supported resolutions and frame rates can be queried using `v4l2-ctl --list-formats-ext` [docs/devices/start-streamer.md:38]().
- **USB Controller Reset**: If the hardware device drops off the bus, iterating through the sysfs tree can re-authorize the controllers:
  ```bash
  for bus in /sys/bus/usb/devices/usb*/authorized; do
    echo 0 | sudo tee "$bus" > /dev/null
    sleep 0.5
    echo 1 | sudo tee "$bus" > /dev/null
  done
  ```
Sources: `docs/devices/start-streamer.md:25-38` [docs/devices/start-streamer.md:25-38]()

---

# Page: Calibration State, Logging and Paths

# Calibration State, Logging and Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprober/calibration.py](autoprober/calibration.py)
- [autoprober/logging.py](autoprober/logging.py)
- [autoprober/paths.py](autoprober/paths.py)

</details>



## Purpose and Scope

This page covers the core utility modules of the `autoprober` package responsible for state persistence, file-system layout, and structured event logging. Specifically, it details `autoprober/paths.py` for environment-driven runtime paths, `autoprober/calibration.py` for mm-per-pixel and camera calibration persistence, and `autoprober/logging.py` for shared subsystem logging helpers.

Sources: [autoprober/paths.py:1-15](), [autoprober/calibration.py:1-17](), [autoprober/logging.py:1-28]()

---

## Runtime Paths Layout (`autoprober/paths.py`)

The `autoprober/paths.py` module defines centralized filesystem paths used across the application stack. To accommodate varying lab hardware hosts and multi-user environments without hardcoding operator accounts, root directories default to standard user locations and can be overridden via environment variables.

### Key Path Constants

- `RUNTIME_ROOT`: Resolves to `AUTOPROBER_RUNTIME_ROOT` from the environment, defaulting to `~/.local/share/autoprober` [autoprober/paths.py:12]().
- `CALIBRATION_PATH`: Resolves to `RUNTIME_ROOT / "calibration.json"` [autoprober/paths.py:13]().
- `FLATFIELD_PATH`: Resolves to `RUNTIME_ROOT / "flatfield.jpg"` [autoprober/paths.py:14]().
- `TARGET_INFO_PATH`: Resolves to `RUNTIME_ROOT / "target_info.json"` [autoprober/paths.py:15]().

```mermaid
graph TD
    Env["AUTOPROBER_RUNTIME_ROOT"] --> Root["RUNTIME_ROOT (Path)"]
    Root --> Calib["CALIBRATION_PATH: calibration.json"]
    Root --> Flat["FLATFIELD_PATH: flatfield.jpg"]
    Root --> Target["TARGET_INFO_PATH: target_info.json"]
```
*Diagram 1: Runtime Paths Layout (Natural Language to Code Entity Space)*

Sources: [autoprober/paths.py:1-15]()

---

## Calibration Persistence (`autoprober/calibration.py`)

Camera calibration parameters—such as millimeter-per-pixel ratios and coordinate transformation matrices—are serialized to JSON via `autoprober/calibration.py`.

### Functions

- `load_calibration(path=CALIBRATION_PATH) -> dict`: Opens the target calibration file specified by `path` in UTF-8 text mode, parses the JSON content, and returns the resulting dictionary [autoprober/calibration.py:10-12]().
- `save_calibration(calibration: dict, path=CALIBRATION_PATH) -> None`: Serializes the `calibration` dictionary to the designated JSON path with an indentation of 2 spaces [autoprober/calibration.py:15-17]().

```mermaid
sequenceDiagram
    participant App as "Calibration Workflow"
    participant Mod as "autoprober/calibration.py"
    participant FS as "CALIBRATION_PATH"

    App->>Mod: load_calibration(path)
    Mod->>FS: open(path, "r")
    FS-->>Mod: JSON data
    Mod-->>App: dict

    App->>Mod: save_calibration(calibration_dict, path)
    Mod->>FS: open(path, "w")
    FS-->>Mod: write JSON (indent=2)
```
*Diagram 2: Calibration State Read/Write Flow*

Sources: [autoprober/calibration.py:1-17](), [autoprober/paths.py:1-15]()

---

## Structured Logging (`autoprober/logging.py`)

The `autoprober/logging.py` module provides standardized logging functions used by workflows, hardware drivers, and the web dashboard backend.

### Configuration and Constants

- `LOG_PATH`: Resolves the log file location via the `AUTOPROBER_LOG_PATH` environment variable, defaulting to `~/.local/state/autoprober/autoprober.log` [autoprober/logging.py:11]().

### Logging Helpers

- `log(source: str, message: str) -> None`: Formats a message with a timestamp (`[%H:%M:%S]`) and the component `source`, appending it to `LOG_PATH`. If file writing fails, it falls back to standard error (`sys.stderr`) [autoprober/logging.py:14-20]().
- `section(source: str, title: str) -> None`: Logs a prominent section divider banner prefixed by the given `source` [autoprober/logging.py:23-24]().
- `progress(source: str, current: int, total: int, description: str = "") -> None`: Formats a standardized progress log line matching `PROGRESS current/total description` [autoprober/logging.py:27-28]().

```mermaid
graph TD
    Caller["Caller / Workflow"] -->|log(source, message)| LogFunc["autoprober/logging.py:log()"]
    Caller -->|section(source, title)| SecFunc["autoprober/logging.py:section()"]
    Caller -->|progress(source, c, t, desc)| ProgFunc["autoprober/logging.py:progress()"]
    
    LogFunc --> Format["Format Timestamp & Source"]
    SecFunc --> Format
    ProgFunc --> Format
    
    Format --> TryWrite{"File Write Successful?"}
    TryWrite -->|Yes| File["LOG_PATH: autoprober.log"]
    TryWrite -->|No| Stderr["sys.stderr"]
```
*Diagram 3: Logging Data Flow and Fallback Architecture*

Sources: [autoprober/logging.py:1-28]()

---

# Page: Operator Applications (apps/)

# Operator Applications (apps/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/home.py](apps/home.py)
- [apps/preflight.py](apps/preflight.py)
- [docs/operations.md](docs/operations.md)

</details>



The `apps/` directory houses the executable command-line interface workflows that operators and automated agents execute sequentially to operate the AutoProber hardware stack safely [docs/operations.md:1-13](). These applications orchestrate the core libraries (`autoprober/cnc.py`, `autoprober/scope.py`, `autoprober/safety.py`) into standardized operational routines including preflight checks, axis homing, field-of-view calibration, and relative dry probing.

```mermaid
graph TD
Title["Operator Workflow Sequence"]
Start["Session Start"] --> Preflight["apps/preflight.py"]
Preflight --> Home["apps/home.py"]
Home --> Calibrate["apps/calibrate.py"]
Calibrate --> Probe["apps/dry_probe_relative.py"]
```
Sources: `docs/operations.md:1-14`, `apps/preflight.py:1-26`, `apps/home.py:1-28`

---

## 4.1 Preflight and Homing

Before any physical motion occurs, the operator must verify that the safety monitoring channel is clear and the machine axes are homed. 

- `apps/preflight.py`: Queries the oscilloscope on Channel 4 to verify that the independent optical endstop / touch circuit is in an un-triggered `CLEAR` state [apps/preflight.py:10-15](). It reports the sampled voltage and exits with status code `0` on success or `1` on safety faults [apps/preflight.py:18-21]().
- `apps/home.py`: Establishes an `EndstopMonitor` background polling thread linked to the CNC's feed hold function (`cnc.feed_hold`) before issuing the GRBL `$H` homing command [apps/home.py:9-18](). This ensures immediate hardware halting if an unexpected contact occurs during homing [apps/home.py:14-18]().

For detailed implementation and state handling, see [Preflight and Homing](#4.1).

```mermaid
graph TD
Title["Preflight and Homing Execution Flow"]
PreflightMain["apps/preflight.py: main"] --> ScopeRead["autoprober/scope.py: Scope.read_endstop"]
ScopeRead --> CheckState{"State == CLEAR?"}
CheckState -->|Yes| PreflightExit0["Exit 0"]
CheckState -->|No| PreflightExit1["Exit 1"]
HomeMain["apps/home.py: main"] --> InitMonitor["autoprober/safety.py: EndstopMonitor"]
InitMonitor --> StartMonitor["EndstopMonitor.start"]
StartMonitor --> CNC在我["autoprober/cnc.py: CNC.home"]
CNC在我 --> RequireClear["EndstopMonitor.require_clear"]
```
Sources: `apps/preflight.py:1-26`, `apps/home.py:1-28`

---

## 4.2 Field-of-View Calibration Workflow

Once the machine is homed, `apps/calibrate.py` aligns the optical coordinate space of the USB microscope with the physical machine motion of the 3018 CNC. This routine evaluates baseline image variance, performs template matching over visual fiducials, executes monitored X/Y translation steps, and computes the exact `mm_per_px` scaling factors, field-of-view dimensions, and axis sign orientations.

For detailed algorithms, matrix computations, and calibration persistence routines, see [Field-of-View Calibration Workflow](#4.2).

Sources: `docs/operations.md:1-14`

---

## 4.3 Relative Dry Probing

The `apps/dry_probe_relative.py` application executes probe candidate evaluation routines without engaging live electrical test instrumentation. It establishes visual anchors against machine coordinates (`MPos`), calculates chunked Cartesian XY deltas, executes safe Z-hops, performs controlled touch descents, and maintains continuous pre- and post-motion safety assertions via `EndstopMonitor`.

For detailed descent logic, visual anchoring mechanics, and safety guards, see [Relative Dry Probing](#4.3).

Sources: `docs/operations.md:1-14`

---

# Page: Preflight and Homing

# Preflight and Homing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/home.py](apps/home.py)
- [apps/preflight.py](apps/preflight.py)

</details>



## Purpose and Scope

This page documents section **4.1** of the AutoProber codebase, detailing the operator application layer responsible for initial system checks and secure motion initialization. Specifically, it covers `apps/preflight.py`, which performs hardware-level endstop verification via oscilloscope reads and defines exit codes, and `apps/home.py`, which executes the GRBL `$H` homing cycle while continuously running background safety monitoring via `EndstopMonitor`.

---

## 1. Preflight Checks (`apps/preflight.py`)

The preflight application serves as an initial sanity check before any machine operations occur. It establishes a connection to the oscilloscope (`Scope`), queries Channel 4 for voltage levels and endstop states, and verifies that the safety circuit is in a `CLEAR` state.

### Key Functions and Control Flow

- `check_endstop()`: Instantiates a `Scope` context manager with `quiet=True`, reads Channel 4 via `scope.read_endstop(4)` [apps/preflight.py:10-12](), and evaluates whether the returned state equals `EndstopState.CLEAR` [apps/preflight.py:13](). Returns a boolean tuple along with a descriptive status string containing the state and measured voltage [apps/preflight.py:14-15]().
- `main()`: Executes `check_endstop()`, prints the detail string to standard output, and returns an integer exit code (`0` on success, `1` on failure) suitable for shell scripts and parent automation wrappers [apps/preflight.py:18-21]().

```
+-------------------------------------------------+
| apps/preflight.py:main()                        |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| apps/preflight.py:check_endstop()               |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| autoprober/scope.py:Scope.__enter__()           |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| autoprober/scope.py:Scope.read_endstop(ch=4)    |
+-------------------------------------------------+
                         |
      +------------------+------------------+
      |                                     |
      v                                     v
[State == CLEAR]                    [State != CLEAR]
      |                                     |
      v                                     v
Returns (True, detail)              Returns (False, detail)
Exit Code: 0                        Exit Code: 1
```

Sources: `apps/preflight.py`, `autoprober/scope.py`, `autoprober/safety.py`

---

## 2. Monitored Homing Lifecycle (`apps/home.py`)

The homing script `apps/home.py` performs the GRBL `$H` homing sequence while wrapping it with active background safety enforcement via `EndstopMonitor`. If an optical endstop trigger or voltage fault occurs during homing, the monitor immediately calls `cnc.feed_hold()` to halt motion.

### Execution Workflow

1. Initializes the oscilloscope and CNC connections (`Scope` and `CNC`) [apps/home.py:10-13]().
2. Instantiates an `EndstopMonitor` bound to the scope, wiring its hold callback to `cnc.feed_hold` [apps/home.py:14]().
3. Starts the background monitoring thread (`monitor.start()`) [apps/home.py:15]().
4. Issues the GRBL home command (`cnc.home()`) [apps/home.py:17]().
5. Asserts that the system remains safe and clear post-homing (`monitor.require_clear()`) [apps/home.py:18]().
6. Guarantees teardown and resource release via `finally` block (`monitor.stop()`, `cnc.close()`, `scope.close()`) [apps/home.py:20-23]().

```
+-----------------------------------------------+
| apps/home.py:main()                           |
+-----------------------------------------------+
        |
        +---> Scope(quiet=True).connect() [apps/preflight.py:10, apps/home.py:10-11]
        +---> CNC().connect() [apps/home.py:12-13]
        +---> EndstopMonitor(scope, hold_callback=cnc.feed_hold) [apps/home.py:14]
        |
        v
+-----------------------------------------------+
| monitor.start() [apps/home.py:15]             |
+-----------------------------------------------+
        |
        v
+-----------------------------------------------+
| cnc.home() [apps/home.py:17]                  |
+-----------------------------------------------+
        |
        v
+-----------------------------------------------+
| monitor.require_clear() [apps/home.py:18]     |
+-----------------------------------------------+
        |
        v
+-----------------------------------------------+
| finally: cleanup resources [apps/home.py:20-23]|
+-----------------------------------------------+
```

Sources: `apps/home.py`, `autoprober/cnc.py`, `autoprober/scope.py`, `autoprober/safety.py`

---

# Page: Field-of-View Calibration Workflow

# Field-of-View Calibration Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/calibrate.py](apps/calibrate.py)
- [autoprober/calibration.py](autoprober/calibration.py)

</details>



## Purpose and Scope

The Field-of-View (FOV) calibration workflow (`apps/calibrate.py`) automates the process of mapping microscope pixel dimensions to physical millimeters on the AutoProber machine [apps/calibrate.py:1-2](). By capturing a baseline image, checking image variance, executing controlled X and Y relative movements with safety monitoring (`apps/calibrate.py:59-65`), and performing template matching (`apps/calibrate.py:36-48`), the system computes `mm_per_px` ratios, physical FOV sizes, and axis direction signs. The resulting parameters are saved to disk via `autoprober/calibration.py` [apps/calibrate.py:160-162] for use by relative probing and visual navigation routines.

Sources: `apps/calibrate.py:1-2`, `apps/calibrate.py:59-65`, `apps/calibrate.py:160-162`, `autoprober/calibration.py:1-18`

---

## Calibration Workflow Execution Architecture

The calibration application is orchestrated by `main()` in `apps/calibrate.py` [apps/calibrate.py:67-177](). It coordinates the initialization of hardware subsystems (`Microscope`, `Scope`, `CNC`, and `EndstopMonitor`), performs pre-check validations, acquires baseline and displaced images, computes spatial shifts, and serializes the final configuration dictionary.

```mermaid
graph TD
    sub5["apps/calibrate.py"]
    sub6["autoprober/calibration.py"]
    
    Start["main()"] --> Init["Microscope() Scope() CNC()"]
    Init --> SafeCheck["scope.measure_mean(4) & EndstopState.CLEAR"]
    SafeCheck --> StateCheck["cnc.get_status() == Idle & no limit pins"]
    StateCheck --> MonitorStart["EndstopMonitor.start()"]
    MonitorStart --> BaseCapture["capture_image(microscope, base_path)"]
    BaseCapture --> VarCheck["image_variance(base) >= 15.0"]
    VarCheck --> XMove["monitored_move(cnc, monitor, dx=+MOVE_MM)"]
    XMove --> XCapture["capture_image(microscope, x_path)"]
    XCapture --> XReturn["monitored_move(cnc, monitor, dx=-MOVE_MM)"]
    XReturn --> YMove["monitored_move(cnc, monitor, dy=+MOVE_MM)"]
    YMove --> YCapture["capture_image(microscope, y_path)"]
    YCapture --> YReturn["monitored_move(cnc, monitor, dy=-MOVE_MM)"]
    YReturn --> Compute["Compute mm_per_px, fov, x_sign, y_sign"]
    Compute --> Save["save_calibration(calibration)"]
    Save --> Cleanup["monitor.stop() cnc.close() scope.close()"]

    Sources: "apps/calibrate.py:67-174", "autoprober/calibration.py:15-18"
```

Sources: `apps/calibrate.py:67-174`, `autoprober/calibration.py:15-18`

---

## Image Analysis and Template Matching Mechanics

Before moving the CNC stage, `apps/calibrate.py` validates that the image contains sufficient visual features to track [apps/calibrate.py:101-105](). 

### Baseline Variance Check
The function `image_variance(img)` converts the captured BGR frame to grayscale using OpenCV (`cv2.cvtColor`) and computes the standard deviation (`gray.std()`) [apps/calibrate.py:31-33](). If the variance is below `MIN_VARIANCE` (15.0), the workflow aborts with a `RuntimeError` to prevent false matches on featureless surfaces [apps/calibrate.py:27](), [apps/calibrate.py:102-105]().

### Template Shift Estimation
Once a valid baseline image is captured, X and Y movements are performed. The spatial shift in pixels is determined by `template_shift(base, moved)` [apps/calibrate.py:36-48]():
1. Grayscale conversion is applied to both `base` and `moved` images [apps/calibrate.py:37-38]().
2. A central template region of size `400x600` pixels is extracted from the base image coordinates (`x0`, `y0`) [apps/calibrate.py:40-45]().
3. OpenCV's normalized coefficient matching (`cv2.matchTemplate` with `cv2.TM_CCOEFF_NORMED`) searches for the template within the moved image [apps/calibrate.py:46]().
4. `cv2.minMaxLoc` retrieves the peak match score and best-fit location offset (`loc`) [apps/calibrate.py:47]().
5. The pixel displacement (`dx_px`, `dy_px`) and match score are returned [apps/calibrate.py:48](). If `score_x` or `score_y` falls below `MIN_MATCH_SCORE` (0.70), calibration fails [apps/calibrate.py:26](), [apps/calibrate.py:113-114](), [apps/calibrate.py:122-123]().

```mermaid
graph TD
    sub7["apps/calibrate.py"]
    
    ImgIn["Captured Image BGR"] --> Gray["cv2.cvtColor(BGR2GRAY)"]
    Gray --> Var["image_variance(): gray.std()"]
    Gray --> Crop["Extract Central Template 400x600"]
    Crop --> Match["cv2.matchTemplate(gray_moved, template, TM_CCOEFF_NORMED)"]
    Match --> Locate["cv2.minMaxLoc() -> loc, score"]
    Locate --> Shift["Compute dx_px = loc[0] - x0, dy_px = loc[1] - y0"]

    Sources: "apps/calibrate.py:31-48"
```

Sources: `apps/calibrate.py:31-48`

---

## Safety-Monitored CNC Motion Loop

During calibration, the CNC stage must move precisely by `MOVE_MM` (2.0 mm) [apps/calibrate.py:28]() along the X and Y axes [apps/calibrate.py:107](), [apps/calibrate.py:116](). To ensure hardware safety, every displacement is wrapped in `monitored_move(cnc, monitor, **kwargs)` [apps/calibrate.py:59-65]():

1. **Pre-move Check**: `monitor.require_clear()` verifies that the optical probe / endstop line connected to Channel 4 is clear [apps/calibrate.py:60]().
2. **Relative Move**: `cnc.move_relative(**kwargs)` transmits the G-code relative motion command [apps/calibrate.py:61]().
3. **Execution Wait**: A short 0.1-second delay is observed before `cnc.wait_for_idle(timeout=30)` blocks until the motion controller finishes the trajectory [apps/calibrate.py:62-63]().
4. **Post-move Check**: `monitor.require_clear()` is executed again to ensure no unexpected contact occurred during transit [apps/calibrate.py:64]().

An `EndstopMonitor` background thread runs concurrently with `feed_hold` wired as the emergency callback [apps/calibrate.py:92-93]().

Sources: `apps/calibrate.py:28`, `apps/calibrate.py:59-65`, `apps/calibrate.py:92-93`

---

## Calibration Computation and Persistence

Upon successful X and Y displacement measurements, `apps/calibrate.py` calculates optical scaling coefficients and movement signs:

* **MM per Pixel (`mm_per_px_x`, `mm_per_px_y`)**: Computed as `MOVE_MM / abs(dx_px)` and `MOVE_MM / abs(dy_y)` [apps/calibrate.py:131-132]().
* **Field of View (`fov_x_mm`, `fov_y_mm`)**: Total physical width and height derived from tile dimensions multiplied by scale factors [apps/calibrate.py:140-141]().
* **Axis Signs (`x_sign`, `y_sign`)**: Set to `-1` if pixel shift is negative, or `1` otherwise [apps/calibrate.py:142-143]().

The resulting metadata dictionary is serialized via `save_calibration(calibration)` [apps/calibrate.py:133-160](), [apps/calibrate.py:160](), which writes the JSON payload to the path defined by `CALIBRATION_PATH` in `autoprober/calibration.py` [autoprober/calibration.py:15-17]().

```mermaid
graph TD
    sub8["apps/calibrate.py"]
    sub9["autoprober/calibration.py"]
    
    Calc["dx_px, dy_y measurements"] --> Math["mm_per_px_x = MOVE_MM / abs(dx_px)"]
    Math --> FOV["fov_x_mm = width * mm_per_px_x"]
    FOV --> Dict["Build calibration dict timestamp, tile_width_px, mm_per_px_x/y, x/y_sign"]
    Dict --> Save["save_calibration(calibration)"]
    Save --> File["Write to CALIBRATION_PATH (JSON)"]

    Sources: "apps/calibrate.py:133-160", "autoprober/calibration.py:15-17"
```

Sources: `apps/calibrate.py:133-160`, `autoprober/calibration.py:15-17`

---

# Page: Relative Dry Probing

# Relative Dry Probing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dry_probe_relative.py](apps/dry_probe_relative.py)
- [autoprober/cnc.py](autoprober/cnc.py)

</details>



## Purpose and Scope
Section 4.3 covers the implementation of `apps/dry_probe_relative.py`, a CLI workflow script that executes relative probing motions starting from a verified visual anchor position [apps/dry_probe_relative.py:1-6](). 

Because absolute machine coordinates (`MPos`) can drift or fail to align with microscopic targets, this utility bypasses raw coordinate trust. It calculates delta vectors (`dx`, `dy`) relative to a known anchor, enforces strict pre- and post-motion safety checks via the Siglent oscilloscope (Channel 4 endstop/touch probe) [apps/dry_probe_relative.py:21-36](), chunks large displacements to prevent mechanical binding [apps/dry_probe_relative.py:56-62](), handles Z-hops [apps/dry_probe_relative.py:98-107](), and manages incremental touch descents [apps/dry_probe_relative.py:113-126]().

Sources: [apps/dry_probe_relative.py:1-137]()

---

## Architecture and Data Flow

The relative dry-probing application bridges high-level operational parameters with low-level hardware routines through functional encapsulation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AnchorVerification"] --> B["DeltaCalculation"]
        B --> C["MotionExecution"]
        C --> D["TouchDescent"]
    end

    subgraph "CodeEntitySpace"
        Main["main()"] --> Chunk["_chunked_delta()"]
        Main --> RunMotion["_run_motion()"]
        RunMotion --> RequireClear["_require_clear()"]
        RunMotion --> RequireLimits["_require_no_real_limits()"]
        RunMotion --> Monitor["EndstopMonitor"]
        RunMotion --> CNC["CNC.move_relative()"]
        CNC --> Wait["CNC.wait_for_idle()"]
    end

    A -.-> Main
    B -.-> Chunk
    C -.-> RunMotion
    D -.-> RunMotion

    style Main fill:#fff,stroke:#333,stroke-width:2px
    style RunMotion fill:#fff,stroke:#333,stroke-width:2px
    style Chunk fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [apps/dry_probe_relative.py:39-126]()

---

## Safety and Pre-Flight Validation Helpers

Before issuing any movement command, `apps/dry_probe_relative.py` executes defensive verification checks on both the oscilloscope (Channel 4 touch sensor state) and the GRBL motion controller [apps/dry_probe_relative.py:21-36]().

### `_require_clear`
Queries the oscilloscope on Channel 4 using `Scope.measure_mean(4)` and passes the result through `classify_endstop_voltage()` [apps/dry_probe_relative.py:21-26](). If the state is not `EndstopState.CLEAR`, it immediately raises a `RuntimeError` to halt execution [apps/dry_probe_relative.py:24-25]().

### `_require_no_real_limits`
Queries GRBL via `CNC.get_status()` to inspect active limit pins and machine states [apps/dry_probe_relative.py:29-36](). If any axis pin (`X`, `Y`, `Z`) is reported active in `pins` or if the controller enters an `Alarm` state, a `RuntimeError` is raised [apps/dry_probe_relative.py:32-35]().

```mermaid
graph TD
    Start["_run_motion()"] --> CheckScope["_require_clear()"]
    CheckScope -->|Voltage < 1.0V or Fault| RaiseScopeErr["Raise RuntimeError (STOP)"]
    CheckScope -->|Voltage >= 4.5V| CheckCNC["_require_no_real_limits()"]
    
    CheckCNC -->|Pins Active or Alarm| RaiseCNCErr["Raise RuntimeError (Limit/Alarm)"]
    CheckCNC -->|Clear| StartMonitor["Start EndstopMonitor Thread"]
    
    StartMonitor --> Move["CNC.move_relative()"]
    Move --> Wait["CNC.wait_for_idle()"]
    Wait --> StopMonitor["Stop EndstopMonitor"]
    StopMonitor --> PostScope["_require_clear()"]
    PostScope --> PostCNC["_require_no_real_limits()"]
    PostCNC --> Done["Motion Complete"]

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style CheckScope fill:#fff,stroke:#333,stroke-width:2px
    style CheckCNC fill:#fff,stroke:#333,stroke-width:2px
    style StartMonitor fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [apps/dry_probe_relative.py:21-54]()

---

## Motion Execution and Chunked Deltas

### `_run_motion`
The core motion wrapper `_run_motion()` orchestrates individual trajectory segments [apps/dry_probe_relative.py:39-54](). It instantiates an `EndstopMonitor` background polling thread configured with `poll_interval=0.1` and wires `hold_callback=cnc.feed_hold` [apps/dry_probe_relative.py:43](). While motion executes, background voltage sampling triggers an immediate GRBL feed hold (`!`) if an endstop contact or fault is detected.

### `_chunked_delta`
To prevent large spatial jumps from overshooting or violating safe kinematic boundaries, `_chunked_delta()` divides total axis deltas into smaller increments based on `--xy-step` [apps/dry_probe_relative.py:56-62]().

```python
def _chunked_delta(delta: float, max_step: float) -> list[float]:
    if delta == 0:
        return []
    steps = int(math.ceil(abs(delta) / max_step))
    whole = delta / steps
    return [whole for _ in range(steps)]
```

Sources: [apps/dry_probe_relative.py:39-62]()

---

## Workflow Sequence (`main`)

The `main()` routine parses command-line arguments, establishes connections to the `Scope` and `CNC` subsystems, and executes the sequence [apps/dry_probe_relative.py:64-137]():

1. **Initialization**: Connects to hardware, verifies initial clear status (`startup`) [apps/dry_probe_relative.py:90-96]().
2. **Z-Hop**: Elevates the Z-axis by `--z-hop` before traversing XY space [apps/dry_probe_relative.py:98-99]().
3. **Chunked XY Traversal**: Splits total `dx` and `dy` into segments via `_chunked_delta()` and executes each via `_run_motion()` [apps/dry_probe_relative.py:101-104]().
4. **Z-Return**: Lowers Z back to focus depth (`-z-hop`) [apps/dry_probe_relative.py:106-107]().
5. **Touch Descent (Optional)**: Unless `--xy-only` is set, iteratively steps Z downwards in `--touch-step` increments up to `--max-touch` depth looking for contact [apps/dry_probe_relative.py:109-126]().

Sources: [apps/dry_probe_relative.py:64-137]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard.py](apps/dashboard.py)
- [dashboard/index.html](dashboard/index.html)

</details>



## Purpose and Scope

The Web Dashboard serves as the central operational control plane for the AutoProber stack, bridging browser-based user interfaces with the underlying hardware, CNC motion systems, optical inspection tools, and background automation scripts. Implemented primarily via a Flask application in `apps/dashboard.py` and a single-page interface in `dashboard/index.html`, it provides real-time telemetry streaming via Server-Sent Events (SSE), safety state monitoring, manual jogging, workflow execution, and target map inspection. 

As a parent page, this document provides a high-level summary of the dashboard architecture and links to specialized child pages for exhaustive endpoint references, review workflows, and UI component specifications.

Sources: [apps/dashboard.py:1-56](), [dashboard/index.html:1-50]()

---

```mermaid
graph TD
    UI["Browser UI\ndashboard/index.html"] -->|HTTP / SSE| Flask["Flask Control Plane\napps/dashboard.py"]
    Flask -->|Serial Commands| CNC["CNC Hardware\nautoprober/cnc.py"]
    Flask -->|TCP SCPI| Scope["Oscilloscope\nautoprober/scope.py"]
    Flask -->|Subprocess Execution| Apps["Operator Workflows\napps/home.py, apps/calibrate.py"]
    Flask -->|File I/O| Artifacts["Probe Review & Maps\nprobe_review/ target_map/"]

    sub-topic-mapping["Natural Language to Code Entity Mapping"]
    style sub-topic-mapping fill:none,stroke:none
```
*Figure 1: Control plane topology mapping UI components to underlying `autoprober` and `apps` code entities.*

Sources: [apps/dashboard.py:21-55](), [dashboard/index.html:1-40]()

---

## 5.1 Dashboard REST & SSE API Reference

The Flask control plane exposes a robust set of REST endpoints and a real-time Server-Sent Events (SSE) stream to communicate machine status, endstop voltages, safety latches, and system logs. Handlers in `apps/dashboard.py` manage incoming commands, enforcing safety checks such as `_require_no_kill()` before dispatching motion or workflow subprocesses.

For detailed request/response schemas, SSE event formats, and endpoint-by-endpoint listings (including status, safety, kill switches, log streams, microscope feeds, scope readings, CNC jogging, and outlet toggles), see [Dashboard REST & SSE API Reference](#5.1).

Sources: [apps/dashboard.py:91-189]()

---

```mermaid
graph TD
    Client["HTTP Client"] -->|POST /api/jog| JogRoute["Route: jog\napps/dashboard.py"]
    JogRoute -->|Check Kill Latency| KillCheck["Function: _require_no_kill\napps/dashboard.py"]
    KillCheck -->|Valid| CNCWrite["Method: CNC.jog\nautoprober/cnc.py"]
    Client -->|GET /api/stream| SSEStream["Route: stream\napps/dashboard.py"]

    style JogRoute fill:none
    style KillCheck fill:none
    style CNCWrite fill:none
    style SSEStream fill:none
```
*Figure 2: Lifecycle of a jog command and SSE stream handling through Flask route handlers.*

Sources: [apps/dashboard.py:91-110](), [apps/dashboard.py:139-165]()

---

## 5.2 Probe Review & Target Map

AutoProber generates inspection artifacts during calibration and probing runs, including candidate positions (`candidates.json`), execution plans (`probe_plan.json`), and visual target maps (`target-map.jpg`, `annotations.json`). The dashboard exposes endpoints to inspect, annotate, and verify these files prior to executing autonomous routines.

For comprehensive documentation on the review lifecycle, annotation structures, coordinate transformations, and UI overlay rendering, see [Probe Review & Target Map](#5.2).

Sources: [apps/dashboard.py:31-45]()

---

## 5.3 Dashboard Frontend UI

The operator interface is structured within `dashboard/index.html`, utilizing a dark-themed CSS grid system with dedicated panels for status telemetry, live microscope video streaming, motion jogging, outlet management, and real-time log consoles. It connects asynchronously to the Flask backend to update UI lamps, coordinate readouts (`MPoS`/`WPos`), and safety states without page reloads.

For structural layouts, panel breakdowns, visual workflow triggers, and interface screenshots, see [Dashboard Frontend UI](#5.3).

Sources: [dashboard/index.html:1-253]()

---

# Page: Dashboard REST & SSE API Reference

# Dashboard REST & SSE API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard.py](apps/dashboard.py)
- [docs/devices/outlet.md](docs/devices/outlet.md)

</details>



## Purpose and Scope
This page provides a comprehensive technical reference for the Flask-based control plane (`apps/dashboard.py`) powering the AutoProber web dashboard. It details the REST API endpoints, Server-Sent Events (SSE) streaming architecture, hardware abstractions (CNC, oscilloscope, microscope, smart outlets), workflow automation triggers, and the non-negotiable safety guardrails implemented within the server process.

Sources: `apps/dashboard.py:1-56`, `docs/devices/outlet.md:1-4`

---

## Architecture and Core Data Flow

The dashboard server acts as the central orchestration bridge between the browser user interface (`dashboard/index.html`) and the low-level hardware libraries (`autoprober.cnc`, `autoprober.scope`, `autoprober.safety`, `autoprober.kill`). 

```mermaid
title "Dashboard Hardware and Process Orchestration"
graph TD
    UI["BrowserUI"] -->|"HTTP/SSE Requests"| FlaskApp["apps/dashboard.py"]
    FlaskApp -->|"Serial Commands"| CNCMod["autoprober.cnc.CNC"]
    FlaskApp -->|"SCPI Commands"| ScopeMod["autoprober.scope.Scope"]
    FlaskApp -->|"Polling & State"| SafetyMod["autoprober.safety.EndstopMonitor"]
    FlaskApp -->|"Latch State"| KillMod["autoprober.kill"]
    FlaskApp -->|"Subprocess Run"| Workflows["apps/* Scripts"]
    FlaskApp -->|"MJPEG Stream"| Streamer["mjpg_streamer"]
    CNCMod -->|"GRBL Serial Port"| HardwareCNC["Physical CNC 3018"]
    ScopeMod -->|"LAN SCPI Socket"| HardwareScope["Siglent Oscilloscope"]
    Streamer -->|"Video Device"| HardwareCam["USB Microscope"]
```
Sources: `apps/dashboard.py:21-50`

---

## REST API Endpoints Reference

The dashboard Flask application exposes a series of REST endpoints designed for status polling, hardware control, safety inspection, and workflow execution.

### Status and Safety Endpoints

* **`GET /api/status`**
  * **Description**: Returns aggregated real-time status of the CNC machine, machine position (`MPos`), work position (`WPos`), current active state (e.g., `Idle`, `Run`, `Alarm`), pin states, and connection parameters.
  * **Implementation**: Invokes `CNC.get_status()` and serializes machine flags [apps/dashboard.py:158-189]().
* **`GET /api/safety`**
  * **Description**: Returns the live voltage classification and trigger states of the Channel 4 optical endstop and system safety interlocks.
  * **Implementation**: Queries `EndstopMonitor` state and voltage thresholds (`classify_endstop_voltage`) [apps/dashboard.py:26]().

Sources: `apps/dashboard.py:21-27`, `apps/dashboard.py:158-189`

### KILL Latch Management

The safety subsystem relies on a hard latch (`kill.py`) that trips upon unsafe conditions (e.g., real limit pin closures during non-homing moves or unexpected CNC alarms).

* **`GET /api/kill`**
  * **Description**: Checks whether the system KILL latch is currently active.
  * **Response Format**: `{"kill_active": bool, "reason": str}`
* **`POST /api/kill`**
  * **Description**: Manually triggers or clears the KILL latch, immediately terminating any active background workflow subprocesses (`apps/home.py`, `apps/calibrate.py`, `apps/preflight.py`).
  * **Implementation**: Invoked via `_latch_kill(reason)` which calls `kill.latch_kill(reason)` and kills child worker processes (`_kill_autoprober_jobs`) [apps/dashboard.py:101-116]().

Sources: `apps/dashboard.py:91-116`

### CNC Motion and Jogging

All CNC jogging and movement endpoints verify that the KILL latch is cleared (`_require_no_kill()`) before issuing serial commands.

* **`POST /api/cnc/jog`**
  * **Description**: Executes a relative distance jog on a specified axis (`X`, `Y`, or `Z`).
  * **Payload**: `{"axis": "X", "distance": 1.0}`
  * **Implementation**: Computes target machine position via `_jog_target_mpos`, checks alarm/limit states via `_maybe_latch_cnc_alarm`, and blocks until movement completion using `_wait_for_jog_complete` [apps/dashboard.py:139-166]().
* **`POST /api/cnc/unlock`**
  * **Description**: Sends the GRBL `$X` unlock command to clear soft alarms.
* **`POST /api/cnc/settings`**
  * **Description**: Updates or retrieves GRBL EEPROM configuration parameters.

Sources: `apps/dashboard.py:95-98`, `apps/dashboard.py:139-166`

### Microscope and Oscilloscope

* **`GET /api/microscope/snapshot`**
  * **Description**: Proxies or returns a single JPEG frame capture from `AUTOPROBER_MICROSCOPE_SNAPSHOT_URL` [apps/dashboard.py:46]().
* **`GET /api/scope/measure`**
  * **Description**: Queries the LAN-connected Siglent oscilloscope for voltage measurements, mean values, or endstop verification via `Scope` [apps/dashboard.py:25]().

Sources: `apps/dashboard.py:25`, `apps/dashboard.py:46`

### Smart Outlets

* **`POST /api/outlets/<int:outlet_id>/toggle`**
  * **Description**: Toggles power on specified Matter smart power strip outlets (`OUTLET_ENDPOINTS = {1, 2, 3, 4, 5}`) [apps/dashboard.py:52](). Power toggles represent operational actions that must be logged [docs/devices/outlet.md:3]().

Sources: `apps/dashboard.py:52`, `docs/devices/outlet.md:1-4`

### Workflow Triggers

* **`POST /api/workflows/<script_name>`**
  * **Description**: Spawns operator CLI workflows as managed subprocesses (e.g., `preflight.py`, `home.py`, `calibrate.py`, `dry_probe_relative.py`).
  * **Implementation**: Validates that no KILL condition is active, then executes `_run_app()` with standard input/output capture and timeout handlers [apps/dashboard.py:168-181]().

Sources: `apps/dashboard.py:168-181`

---

## Server-Sent Events (SSE) Log Stream

The dashboard provides a real-time event stream for system logs, allowing the browser interface to display live output without polling overhead.

* **`GET /api/logs/stream`**
  * **Description**: Opens a persistent HTTP connection using the `text/event-stream` content type.
  * **Implementation Details**: The endpoint tails `autoprober.logging.LOG_PATH`, streaming newly appended log lines formatted with timestamps and source tags (e.g., `[dashboard]`, `[cnc]`, `[safety]`).
  * **Helper Functions**: Log messages are cleaned and truncated using `_clean_log_message` before transmission [apps/dashboard.py:86-89]().

Sources: `apps/dashboard.py:23`, `apps/dashboard.py:79-89`

---

## Safety Interlocks and Guardrails

The dashboard enforces strict safety checks prior to executing any hardware interaction or motion command.

```mermaid
title "Safety Interlock and Alarm Latch Flow"
graph TD
    Req[IncomingAPIRequest] --> CheckKill["_require_no_kill()"]
    CheckKill -->|Kill Active| Err[HTTP 423 Locked]
    CheckKill -->|Clear| Exec[Execute Hardware Command]
    Exec --> PollStatus["CNC.get_status()"]
    PollStatus --> CheckAlarm["_status_is_alarm()"]
    CheckAlarm -->|Alarm Detected| RealPins["_real_limit_pins()"]
    RealPins -->|Pins X/Y/Z Active| LatchKill["_latch_kill()"]
    LatchKill --> KillJobs["_kill_autoprober_jobs()"]
    LatchKill --> WriteLog["_dashboard_log()"]
```
Sources: `apps/dashboard.py:91-137`

### Limit Guards and Operator Protections
* **Axis Limit Guards**: Movement controllers enforce boundary protections such as `Y_OPERATOR_LIMIT_GUARD_MM` (1.0 mm) and `X_HOME_LIMIT_GUARD_MM` (1.0 mm) to prevent mechanical over-travel [apps/dashboard.py:53-54]().
* **Automatic Alarm Latching**: When `_maybe_latch_cnc_alarm` encounters an `Alarm` state coupled with physical limit pin activation (`_real_limit_pins`), it immediately latches the system KILL state and terminates active automation jobs [apps/dashboard.py:118-137]().

Sources: `apps/dashboard.py:53-54`, `apps/dashboard.py:118-137`

---

# Page: Probe Review & Target Map

# Probe Review & Target Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard.py](apps/dashboard.py)
- [docs/images/Public-Release-Images/labels.png](docs/images/Public-Release-Images/labels.png)
- [docs/images/Public-Release-Images/mapview.png](docs/images/Public-Release-Images/mapview.png)

</details>



The purpose of this section is to document the technical implementation of the probe review lifecycle and target map management within the AutoProber control plane. This encompasses the handling of `candidates.json` and `probe_plan.json` artifacts, target map visualization, annotation storage structures (`annotations.json`, `annotation-notes.md`), and UI label overlays managed via `apps/dashboard.py`.

Sources: `apps/dashboard.py:29-55]()`

---

## 1. Probe Review Lifecycle (`candidates.json` & `probe_plan.json`)

AutoProber separates target discovery from execution by generating candidate coordinates (`candidates.json`) and translating verified targets into an execution sequence (`probe_plan.json`). The dashboard and supporting apps coordinate the review lifecycle, allowing operators or automated agents to inspect, filter, and approve probe targets prior to physical execution.

### Data Flow and Artifact Directories
Probe review assets reside under a configurable directory root defined by environment variables or project layout defaults:

* `AUTOPROBER_PROBE_REVIEW_ROOT`: Defaults to `probe_review/` at the project root [apps/dashboard.py:32-32]().
* `AUTOPROBER_MAP_ROOT`: Defaults to `target_map/` at the project root [apps/dashboard.py:33-33]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["Candidate Discovery"] --> B["Probe Review Lifecycle"]
      B --> C["Target Map Visualization"]
    end

    subgraph "CodeEntitySpace"
      PRR["PROBE_ROOT"] --> CJ["candidates.json"]
      PRR --> PPJ["probe_plan.json"]
      MR["MAP_ROOT"] --> AJ["annotations.json"]
      MR --> TM["target-map.jpg"]
      MR --> TMA["target-map-annotated.jpg"]
      MR --> TMAP["target-map-annotated-preview.jpg"]
      MR --> TMN["annotation-notes.md"]
    end

    A --> CJ
    B --> PPJ
    C --> AJ
    C --> TM

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `apps/dashboard.py:29-55]*`

---

## 2. Target Map Annotation and Artifact Architecture

The dashboard manages spatial metadata and visual annotations associated with optical scans of the target PCB or device under test. The storage layer enforces an explicit whitelist of allowed artifact filenames to prevent arbitrary file traversal or write vulnerabilities.

### Whitelisted Artifacts

The backend restricts access and modification to a strict set of target map files defined in `MAP_ALLOWED_ARTIFACTS`:

| Artifact Constant | Filename | Description |
| :--- | :--- | :--- |
| `MAP_ANNOTATIONS_FILE` | `annotations.json` [apps/dashboard.py:34-34]() | Spatial bounding boxes, point markers, and label metadata for targets. |
| `MAP_ANNOTATED_IMAGE` | `target-map-annotated.jpg` [apps/dashboard.py:35-35]() | Fully rendered image containing burned-in overlays and label markers. |
| `MAP_ANNOTATED_PREVIEW` | `target-map-annotated-preview.jpg` [apps/dashboard.py:36-36]() | Compressed/scaled thumbnail version of the annotated map for fast dashboard rendering. |
| `MAP_NOTES_FILE` | `annotation-notes.md` [apps/dashboard.py:37-37]() | Markdown-formatted operator or agent notes corresponding to the map session. |
| Raw Map | `target-map.jpg` [apps/dashboard.py:43-43]() | Base optical orthophoto or stitching output from the microscope camera. |
| Metadata | `target-map-metadata.json` [apps/dashboard.py:44-44]() | Coordinate transform matrix, scale (mm-per-pixel), and capture parameters. |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      UI["Dashboard UI"] -->|HTTP Request| API["Flask Endpoints"]
    end

    subgraph "CodeEntitySpace"
      API -->|Validates against| W["MAP_ALLOWED_ARTIFACTS"]
      W -->|Reads/Writes| AJ["annotations.json"]
      W -->|Reads/Writes| TMA["target-map-annotated.jpg"]
      W -->|Reads/Writes| TMP["target-map-annotated-preview.jpg"]
      W -->|Reads/Writes| NM["annotation-notes.md"]
      W -->|Reads/Writes| TMM["target-map-metadata.json"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `apps/dashboard.py:38-45]*`

---

## 3. UI Label Overlays & Map Rendering

The web dashboard integrates the target map and annotation artifacts into an interactive operator interface. 

### Overlay Rendering Pipeline
1. **Base Image Fetch**: The UI loads `target-map.jpg` or its preview counterpart [apps/dashboard.py:36-44]() scaled to machine workspace coordinates using calibration metadata (`mm_per_px`).
2. **Annotation Sync**: The frontend queries `annotations.json` to overlay interactive DOM elements or SVG vector layers over the canvas.
3. **State Management**: Operators can tag, select, or modify candidate points, which update `candidates.json` or generate a revised `probe_plan.json`.

Sources: `apps/dashboard.py:29-55]`, `docs/images/Public-Release-Images/labels.png]`, `docs/images/Public-Release-Images/mapview.png]`

---

# Page: Dashboard Frontend UI

# Dashboard Frontend UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/index.html](dashboard/index.html)
- [docs/images/Public-Release-Images/MidofDash1.png](docs/images/Public-Release-Images/MidofDash1.png)
- [docs/images/Public-Release-Images/TopofWebDash.png](docs/images/Public-Release-Images/TopofWebDash.png)
- [docs/images/Public-Release-Images/bottomdash.png](docs/images/Public-Release-Images/bottomdash.png)
- [docs/images/Public-Release-Images/midbotdash.png](docs/images/Public-Release-Images/midbotdash.png)

</details>



## Purpose and Scope

This page documents the technical architecture, DOM structure, styling engine, and interactive layout of the AutoProber web dashboard frontend implemented in `dashboard/index.html`. The dashboard serves as the primary browser-based operator console for monitoring machine state, executing manual jog commands, viewing live microscope video feeds, inspecting real-time system logs, and managing probing workflows.

Sources: `dashboard/index.html:1-253`

---

## HTML Document Structure and Theme Engine

The frontend is structured as a single-page application shell inside `dashboard/index.html`, utilizing a custom CSS variable-based dark theme (`color-scheme: dark`) tailored for laboratory and shop-floor machine control environments.

### CSS Theme Variables
The styling engine defines a strict industrial color palette using CSS custom properties (`:root`):
- Background and Chassis: `--bg` (`#080a09`), `--chassis` (`#0b0e0d`), `--module` (`#101412`), and `--well` (`#000000`).
- Text and Readouts: `--text` (`#edf6f2`), `--muted` (`#9caaa4`), and `--dim` (`#66746e`).
- Action Highlights: `--cyan` (`#81ecff`), `--cyan-hot` (`#00e3fd`), `--cyan-ink` (`#002e35`).
- Status Indicators: `--amber` (`#feaa00`), `--red` (`#ff7076`), `--green` (`#57f287`), along with corresponding background containers (`--red-bg`, `--green-bg`).

### Typography and Global Elements
- Monospace telemetry and coordinate readouts use the `.mono` class, applying `"JetBrains Mono"`, `"SFMono-Regular"`, and `tabular-nums` formatting [dashboard/index.html:110-113]().
- Buttons (`button`, `a.button`) are styled with high contrast borders, heavy font weights (`font-weight: 800`), and distinct visual states (`.primary`, `.danger`, `.secondary`) to prevent accidental operator misclicks [dashboard/index.html:40-89]().

```mermaid
graph TD
    Root["HTML Document root<br/>dashboard/index.html"] --> CSS[":root CSS Theme Engine"]
    CSS --> Layout["Layout Containers"]
    
    Layout --> Topbar["Sticky Topbar<br/>.topbar"]
    Layout --> StatusStrip["Status Strip Grid<br/>.status-strip"]
    Layout --> TabRow["Workflow Tabs<br/>.tab-row"]
    
    Topbar --> Brand["Brand Header & Machine State"]
    StatusStrip --> CellGrid["6-Cell Telemetry Array"]
    TabRow --> ControlPanels["Interactive Control Panels"]

    style Root fill:none,stroke:#333,stroke-width:2px
    style CSS fill:none,stroke:#333,stroke-width:2px
    style Layout fill:none,stroke:#333,stroke-width:2px
```
*Sources: `dashboard/index.html:1-253`*

---

## Status Strip & Telemetry Grid

The status strip sits immediately below the sticky topbar (`.topbar`) and provides an at-a-glance telemetry overview via a 6-column CSS grid (`.status-strip`) [dashboard/index.html:175-182]().

### Grid Cell Architecture
Each telemetry cell (`.status-cell`) supports dynamic state modulation (`.good`, `.stop`) driven by asynchronous updates from the Flask control plane:
1. **Machine State**: Displays current GRBL state (`Idle`, `Run`, `Hold`, `Alarm`).
2. **Coordinate Readout (MPos / WPos)**: Monospace numeric display of X, Y, Z axis positions.
3. **Safety / Endstop Status**: Reflects voltage classification and trigger states.
4. **Oscilloscope Status**: LAN SCPI connection and measurement metrics.
5. **Microscope Stream**: MJPG-streamer process health and resolution indicators.
6. **Outlet Control State**: Smart outlet power rail status.

```mermaid
graph LR
    API["Flask REST/SSE API"] -->|JSON Telemetry| DOM["DOM Update Loop"]
    DOM --> Cell1["Status Cell 1<br/>Machine State"]
    DOM --> Cell2["Status Cell 2<br/>Coordinates MPos"]
    DOM --> Cell3["Status Cell 3<br/>Safety / Endstop"]
    DOM --> Cell4["Status Cell 4<br/>Scope Link"]
    DOM --> Cell5["Status Cell 5<br/>Video Stream"]
    DOM --> Cell6["Status Cell 6<br/>Smart Outlets"]

    style API fill:none,stroke:#333,stroke-width:2px
    style DOM fill:none,stroke:#333,stroke-width:2px
    style Cell1 fill:none,stroke:#333,stroke-width:2px
    style Cell2 fill:none,stroke:#333,stroke-width:2px
    style Cell3 fill:none,stroke:#333,stroke-width:2px
    style Cell4 fill:none,stroke:#333,stroke-width:2px
    style Cell5 fill:none,stroke:#333,stroke-width:2px
    style Cell6 fill:none,stroke:#333,stroke-width:2px
    style DOM fill:none,stroke:#333,stroke-width:2px
```
*Sources: `dashboard/index.html:175-227`*

---

## Control Panels, Jog Controls, and Interactive Elements

The dashboard organizes operational commands into tab-driven panels managed by `.tab-row` buttons (`.tab-row button`, `.tab-row button.active`) [dashboard/index.html:234-253]().

### Button Interaction Classes
- **Primary Buttons (`button.primary`)**: Used for high-consequence positive triggers such as homing or cycle starts, styled with `--cyan-hot` backgrounds and `--cyan-ink` text [dashboard/index.html:67-72]().
- **Danger Buttons (`button.danger`)**: Dedicated to emergency overrides, kill switches, and fault clears, utilizing `--red-bg` and `--red` text [dashboard/index.html:73-77]().
- **Secondary & Disabled States**: Inactive or background actions utilize `--well` surfaces with ghost borders, while disabled elements (`button:disabled`) suppress pointer events and drop opacity [dashboard/index.html:78-89]().

### Jog Control Interface
Manual positioning panels expose directional jog controls for X, Y, and Z axes, step-size selectors, and feed rate inputs (`input`). All numeric entry points leverage bottom-bordered input fields (`input`) over dark well backgrounds (`--well`) [dashboard/index.html:95-104]().

Sources: `dashboard/index.html:40-104`, `dashboard/index.html:234-253`

---

## Live Video and Log Panes

The UI integrates specialized panes for visual feedback and diagnostic output:
- **Live Video Pane**: Embeds the MJPG-streamer output from the USB microscope, providing real-time visual tracking during alignment, calibration, and probing operations.
- **Log Pane**: Renders structured log streams piped from the backend logging infrastructure, formatted with monospace typography for rapid diagnosis of GRBL serial responses and SCPI command latency.

Sources: `dashboard/index.html:110-113`

---

## Visual Interface Layout Reference

The compiled frontend layout matches the release interface documentation captured in the project visual assets:
- **Top Dashboard (`docs/images/Public-Release-Images/TopofWebDash.png`)**: Displays the sticky topbar, brand header, and primary telemetry strip.
- **Middle Dashboard Panes (`docs/images/Public-Release-Images/MidofDash1.png`, `docs/images/Public-Release-Images/midbotdash.png`)**: Encompasses the live video stream interface, coordinate readouts, and core jog control matrices.
- **Bottom Console & Log Pane (`docs/images/Public-Release-Images/bottomdash.png`)**: Houses the log output pane, system state logs, and emergency override triggers.

Sources: `docs/images/Public-Release-Images/TopofWebDash.png`, `docs/images/Public-Release-Images/MidofDash1.png`, `docs/images/Public-Release-Images/midbotdash.png`, `docs/images/Public-Release-Images/bottomdash.png`

---

# Page: Agent Guidelines and Documentation Set

# Agent Guidelines and Documentation Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/architecture.md](docs/architecture.md)

</details>



The AutoProber stack controls physical hardware where software errors can result in mechanical collisions or electrical damage. This page provides a high-level overview of the mandatory rules governing agent and operator interaction with the machine, as well as a map of the documentation set. 

For foundational architectural context, see `docs/architecture.md:1-15`. For comprehensive rules, see `AGENTS.md:1-194`.

```mermaid
graph TD
    sub5["Agent and Documentation Architecture"]
    Operator["Operator/AI Agent"] --> Rules["AGENTS.md Operating Rules"]
    Rules --> Safety["EndstopMonitor & Safety"]
    Rules --> Docs["docs/ Documentation Set"]
    Docs --> Devices["docs/devices/*"]
    Docs --> Ops["docs/operations.md"]
```
Sources: `AGENTS.md:1-194`, `docs/architecture.md:1-15`

---

## 6.1 Agent Operating Rules

Operating scripts and AI agents must follow non-negotiable safety rules to prevent hardware damage. Raw serial or SCPI connections are forbidden in application scripts; all device interactions must go through the structured Python wrappers in `autoprober/` (`AGENTS.md:111-114`). 

Key operational principles include:
- **Endstop Trust:** The GRBL controller's `Pn:P` probe flag is untrusted for safety; the true optical endstop signal is read independently via oscilloscope Channel 4 (`AGENTS.md:8-45`).
- **Continuous Monitoring:** Any motion must be governed by an active `EndstopMonitor` polling background thread that issues an immediate feed hold upon voltage drops (`AGENTS.md:47-80`).
- **No Automatic Recovery:** Upon an endstop trigger or fault, motion must stop instantly, and the system must halt without attempting automated recovery or back-off maneuvers (`AGENTS.md:82-94`).
- **Environment Configuration:** All network endpoints, device paths, and runtime roots must be configured via environment variables rather than hardcoded lab values (`AGENTS.md:27-28`, `AGENTS.md:141-142`).

For details, see [Agent Operating Rules](#6.1).

Sources: `AGENTS.md:6-161`

---

## 6.2 Device Documentation Index

The `docs/` directory houses technical specifications, hardware build references, and operational runbooks. Operators must review these documents before connecting to physical hardware (`AGENTS.md:186-194`).

The documentation set covers:
- **Device Runbooks (`docs/devices/*`)**: Specific configuration and wiring references for the CNC machine, USB microscope, Siglent oscilloscope, optical endstops, and smart power outlets (`AGENTS.md:193`).
- **Operations Manual (`docs/operations.md`)**: Standard operating procedures covering daily preflight checks, homing workflows, and calibration steps (`AGENTS.md:191`).

For details, see [Device Documentation Index](#6.2).

Sources: `AGENTS.md:184-194`

---

# Page: Agent Operating Rules

# Agent Operating Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)

</details>



This page outlines the mandatory operational and safety rules for human operators and AI automation scripts controlling the physical AutoProber hardware stack `[AGENTS.md:1-5]()`. Because this codebase drives physical CNC machinery, optical systems, and electrical probing equipment, adherence to these rules is non-negotiable for preventing equipment damage and ensuring operator safety `[AGENTS.md:3-4]()`.

---

## 1. Absolute Safety Architecture & Rules

The AutoProber safety model relies on strict hardware separation and explicit monitoring boundaries. 

### Pn:P vs. Limit Flags
The GRBL controller's probe input (`Pn:P`) is untrusted for safety-critical endstop decisions `[AGENTS.md:8-10]`. AutoProber relies instead on true hardware limit flags (`Pn:X`, `Pn:Y`, `Pn:Z`) and an independent optical sensor `[AGENTS.md:10-12]`. When combined states like `Pn:PX`, `Pn:PY`, or `Pn:PZ` appear in status reports, automation logic must extract and utilize only the axis limit portion (`X`, `Y`, or `Z`) while completely ignoring the embedded probe flag `[AGENTS.md:14-22]`.

### Oscilloscope Channel 4 Endstop Integration
The optical endstop hardware is wired externally and read via oscilloscope Channel 4 rather than controller pins `[AGENTS.md:24-28]`.
* **Wiring Requirements**: Endstop OUT connects to Channel 4 probe tip; Endstop GND connects to Channel 4 ground clip; Endstop VCC connects to an external 5V supply `[AGENTS.md:30-34]`.
* **Voltage Classifications**:
  * `4.5V to 5.2V`: Healthy, clear slot (OK) `[AGENTS.md:38-40]`
  * `1.0V to 4.5V`: Ambiguous wiring or signal fault (STOP) `[AGENTS.md:38-41]`
  * `< 1.0V`: Optical beam broken or carriage compressed (STOP immediately) `[AGENTS.md:38-42]`
  * Unreadable/disabled channel: Scope configuration fault (STOP) `[AGENTS.md:38-43]`

Readings must be queried via `Scope.measure_mean(4)` or `Scope.read_endstop(channel=4)` `[AGENTS.md:45]`.

```mermaid
graph TD
    A["AGENTS.md Rule 1 & 2"] --> B["autoprober.safety.EndstopMonitor"]
    B --> C["autoprober.scope.Scope"]
    B --> D["autoprober.cnc.CNC"]
    C --> E["Scope.measure_mean(4)"]
    D --> F["CNC.feed_hold()"]
```
*Sources: [AGENTS.md:1-80]()*, *[autoprober/safety.py:0-0]*

### Continuous Monitoring and Zero Auto-Recovery
Single pre-move checks are insufficient. All motion sequences must run concurrently with background polling via `EndstopMonitor` `[AGENTS.md:47-52]`. Upon any trigger condition:
1. Issue an immediate feed hold `[AGENTS.md:82-86]`.
2. Log the active state, last known CNC position, and Channel 4 voltage `[AGENTS.md:86-88]`.
3. Halt execution and report the condition `[AGENTS.md:88-90]`.
4. **No Auto-Recovery**: Automation scripts are strictly forbidden from automatically backing off Z, jogging away, retrying, or resuming scans after a trigger event `[AGENTS.md:90-94]`. Human intervention is required `[AGENTS.md:90]`.

Sources: [AGENTS.md:1-94]()

---

## 2. Motion and Driver Abstraction Rules

Direct hardware interaction via raw interfaces is forbidden in application scripts. All control flows must go through formal Python class wrappers `[AGENTS.md:109-115]`:

* **CNC Control**: Must use `autoprober.cnc.CNC` `[AGENTS.md:111]`. Opening raw serial ports in app scripts is prohibited.
* **Oscilloscope Control**: Must use `autoprober.scope.Scope` `[AGENTS.md:112]`. Opening raw SCPI sockets is prohibited.
* **Microscope Streaming**: Must use `autoprober.microscope.Microscope` `[AGENTS.md:113]`. Shelling out for captures is prohibited.

```mermaid
graph TD
    N1["Natural Language Operator Intent"] --> N2["apps/ preflight.py home.py calibrate.py"]
    N2 --> C1["autoprober.cnc.CNC"]
    N2 --> C2["autoprober.scope.Scope"]
    N2 --> C3["autoprober.microscope.Microscope"]
    C1 --> H1["Serial GRBL Link"]
    C2 --> H2["LAN SCPI Socket"]
    C3 --> H3["MJPG Streamer / V4L2"]
```
*Sources: [AGENTS.md:95-136]()*, *[autoprober/cnc.py:0-0]*

### Motion Protocols and Feed Rates
* Homing (`$H`) must complete successfully before any absolute coordinate operations `[AGENTS.md:117-119]`.
* Travel Z-hops must be explicitly applied when traversing targets to avoid mechanical snagging with pogo pins or carriages `[AGENTS.md:130-136]`.
* Approved feed-rate envelopes:
  * Clear travel: `1000` to `1500 mm/min` `[AGENTS.md:125]`
  * Scan-step XY moves: `500` to `800 mm/min` `[AGENTS.md:126]`
  * Z descent near contact: `100` to `200 mm/min` `[AGENTS.md:127]`
  * Calibration moves: Approx `500 mm/min` `[AGENTS.md:128]`

Sources: [AGENTS.md:95-136]()

---

## 3. Configuration and Calibration Runtime Rules

Calibration data and runtime configuration are strictly separated from source control `[AGENTS.md:138-141]`:

* **Environment-Driven Config**: Hardware addresses, hostnames, and ports must never be hardcoded; they are ingested via environment variables `[AGENTS.md:27-28, 169]` (e.g., loaded through `config/autoprober.example.env`).
* **Runtime Calibration**: Calibration metrics (such as `mm_per_px`) reside under `AUTOPROBER_RUNTIME_ROOT` and are managed through project calibration helpers `[AGENTS.md:139-141]`. Remounting, refocusing, or modifying Z-heights invalidates existing calibrations and requires re-execution of `apps/calibrate.py` `[AGENTS.md:141-143]`.

Sources: [AGENTS.md:138-145]()

---

## 4. Logging and Public Release Standards

All significant operational steps must feed into the centralized logging pipeline using `autoprober.logging.log()` directed to `AUTOPROBER_LOG_PATH` `[AGENTS.md:146-149]`.

```mermaid
graph TD
    L1["Structured Actions"] --> L2["autoprober.logging.log()"]
    L2 --> L3["AUTOPROBER_LOG_PATH"]
    L3 --> S1["operator"]
    L3 --> S2["cnc"]
    L3 --> S3["scope"]
    L3 --> S4["microscope"]
    L3 --> S5["calibrate / preflight / dashboard"]
    L3 --> S6["endstop-mon"]
```
*Sources: [AGENTS.md:146-160]()*, *[autoprober/logging.py:0-0]*

### Standard Log Sources
* `operator`: Manual or operator-driven script actions `[AGENTS.md:153]`
* `cnc`: CNC command wrappers and controller responses `[AGENTS.md:154]`
* `scope`: Oscilloscope SCPI socket activity `[AGENTS.md:155]`
* `microscope`: Stream lifecycle and snapshot events `[AGENTS.md:156]`
* `calibrate`, `preflight`, `dashboard`: Application workflow triggers `[AGENTS.md:157]`
* `endstop-mon`: Safety monitor trips and limit conditions `[AGENTS.md:158]`

### Public Release Hygiene
When publishing or contributing code, agents and developers must ensure no lab-specific IP addresses, local filesystem paths, SSH credentials, runtime logs, flat-field images, or proprietary calibration artifacts are committed to version control `[AGENTS.md:162-170]`.

Sources: [AGENTS.md:146-172]()

---

# Page: Device Documentation Index

# Device Documentation Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/devices/cnc.md](docs/devices/cnc.md)
- [docs/devices/microscope.md](docs/devices/microscope.md)
- [docs/devices/oscilloscope.md](docs/devices/oscilloscope.md)
- [docs/devices/outlet.md](docs/devices/outlet.md)
- [docs/devices/start-streamer.md](docs/devices/start-streamer.md)
- [docs/operations.md](docs/operations.md)

</details>



## Purpose and Scope
This page indexes and details the technical documentation for AutoProber hardware peripherals and operational runbooks located in `docs/devices/` and `docs/operations.md`. It bridges physical device interfaces (CNC controllers, USB microscopes, LAN oscilloscopes, smart power outlets, and video streaming utilities) to their corresponding Python classes within the `autoprober/` core library, detailing operational prerequisites, low-level integration constraints, and safety workflows.

Sources: `docs/devices/cnc.md:1-8`[], `docs/devices/microscope.md:1-6`[], `docs/devices/oscilloscope.md:1-8`[], `docs/devices/outlet.md:1-4`[], `docs/devices/start-streamer.md:1-39`[], `docs/operations.md:1-14`[]

---

## 1. Hardware-to-Code Mapping Architecture
The AutoProber system integrates discrete hardware peripherals through dedicated Python abstraction wrappers inside the `autoprober` package.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CNC[""CNC3018Machine""]
        Scope[""SiglentLANOscilloscope""]
        Mic[""USBMicroscopeDevice""]
        Outlet[""MatterPowerStrip""]
    end

    subgraph "CodeEntitySpace"
        CNCClass[""autoprober.cnc.CNC""]
        ScopeClass[""autoprober.scope.Scope""]
        MicClass[""autoprober.microscope.Microscope""]
        MonitorClass[""autoprober.safety.EndstopMonitor""]
    end

    CNC --> CNCClass
    Scope --> ScopeClass
    Mic --> MicClass
    Scope --> MonitorClass
```
*Figure 1: Mapping physical hardware components to `autoprober` package class entities.*

Sources: `docs/devices/cnc.md:1-8`[], `docs/devices/microscope.md:1-6`[], `docs/devices/oscilloscope.md:1-8`[], `docs/devices/outlet.md:1-4`[]

---

## 2. CNC Subsystem (`docs/devices/cnc.md`)
The CNC subsystem interfaces with the 3018 GRBL firmware controller. Script integration must use the `CNC` wrapper class.

* **Controller Link:** Managed via `autoprober.cnc.CNC` [docs/devices/cnc.md:3-3]().
* **Limit Flags:** GRBL's `Pn:P` reporting string is ignored by the driver [docs/devices/cnc.md:5-5](). Real limit detection relies directly on parsed axis state flags: `X`, `Y`, and `Z` [docs/devices/cnc.md:5-5]().
* **Endstop Separation:** The controller's native probe input pin must not be used for the optical endstop [docs/devices/cnc.md:7-7](); the optical endstop is governed independently by the safety subsystem and Channel 4 of the oscilloscope.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CNC[""autoprober.cnc.CNC""]
        Serial[""SerialGRBLLink""]
        Flags[""AxisLimitFlags:X,Y,Z""]
    end
    CNC --> Serial
    Serial --> Flags
```
*Figure 2: CNC command execution and status parsing path.*

Sources: `docs/devices/cnc.md:1-8`[]

---

## 3. Oscilloscope Subsystem (`docs/devices/oscilloscope.md`)
The oscilloscope provides analog measurement and signal monitoring over a LAN SCPI socket client.

* **Interface Class:** Accessed via `autoprober.scope.Scope` [docs/devices/oscilloscope.md:3-3]().
* **Channel Allocation:**
  * **Channel 1:** Configured as the pogo pin measurement input [docs/devices/oscilloscope.md:5-5]().
  * **Channel 4:** Configured as the optical endstop input for safety monitoring [docs/devices/oscilloscope.md:5-5]().
* **Protocol Isolation:** Low-level SCPI socket operations are fully isolated within `autoprober.scope` [docs/devices/oscilloscope.md:7-7](), shielding application workflows from raw socket string formatting.

Sources: `docs/devices/oscilloscope.md:1-8`[]

---

## 4. Microscope Subsystem & Video Streaming (`docs/devices/microscope.md`, `docs/devices/start-streamer.md`)
Visual capture relies on a UVC USB microscope stream and Python frame acquisition helpers.

* **Capture Class:** Use `autoprober.microscope.Microscope` for programmatic snapshots and frame access [docs/devices/microscope.md:3-3]().
* **Calibration Dependency:** Field of view (FOV) and scale parameters must be read directly from the current calibration file [docs/devices/microscope.md:5-5](). Historical pixel-per-millimeter estimates must never be hardcoded as runtime constants [docs/devices/microscope.md:5-5]().
* **Video Streamer Daemon (`mjpg_streamer`):**
  * **Start Command:** Runs on the hardware host attached to the microscope device using UVC input and HTTP output plugins [docs/devices/start-streamer.md:8-10]().
  * **Stop Command:** Terminates the streamer daemon via `pkill` [docs/devices/start-streamer.md:15-17]().
  * **Endpoints:** Web UI (`http://<hardware-host>:8080`), live MJPEG stream (`/?action=stream`), and still snapshots (`/?action=snapshot`) [docs/devices/start-streamer.md:21-23]().
  * **USB Bus Reset:** If the microscope drops or fails enumeration, the host USB power rails can be cycled by iterating over `/sys/bus/usb/devices/usb*/authorized` [docs/devices/start-streamer.md:27-35]().

Sources: `docs/devices/microscope.md:1-6`[], `docs/devices/start-streamer.md:1-39`[]

---

## 5. Smart Outlets (`docs/devices/outlet.md`)
Target board power control is delegated to a Matter-compatible smart power strip.

* **Operational Role:** Used for target power cycling and isolation after the core safety checks are cleared [docs/devices/outlet.md:3-3]().
* **Logging Requirement:** All power toggle actions are classified as operational modifications and must be explicitly recorded in the structured session log [docs/devices/outlet.md:3-3]().

Sources: `docs/devices/outlet.md:1-4`[]

---

## 6. Operations Runbook (`docs/operations.md`)
The operational runbook enforces strict session sequencing and active monitoring constraints during machine movement.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Preflight[""apps/preflight.py""]
        Home[""apps/home.py""]
        Monitor[""autoprober.safety.EndstopMonitor""]
        Motion[""CNC.move_relative / move_absolute""]
    end

    Start([Session Start]) --> Preflight
    Preflight --> CheckC4["Confirm Channel 4 Clear"]
    CheckC4 --> Home
    Home --> InitMonitor["Create EndstopMonitor"]
    InitMonitor --> Motion
    Motion --> ActiveMonitor{Monitor State}
    ActiveMonitor -->|OK| EndMotion([Motion Complete])
    ActiveMonitor -->|Triggered/STOP| Abort([App Exit / Safe Halt])
```
*Figure 3: Operational session sequence and safety monitoring workflow.*

### Session Start Sequence
1. Execute preflight checks via `apps/preflight.py` [docs/operations.md:5-5]().
2. Confirm that Channel 4 (optical endstop) reports a clear voltage state [docs/operations.md:6-6]().
3. Execute machine homing via `apps/home.py` [docs/operations.md:7-7]().
4. Perform calibration over visible surface features [docs/operations.md:8-8]().
5. Execute workflows only if they instantiate and maintain an active `EndstopMonitor` instance throughout motion [docs/operations.md:9-9]().

### Motion Constraints
All motion workflows must initialize an `EndstopMonitor` prior to axis movement and terminate it cleanly upon arrival [docs/operations.md:13-13](). If the monitor trips into a `STOP` state, the application must immediately abort further motion and exit [docs/operations.md:13-13]().

Sources: `docs/operations.md:1-14`[]

---

# Page: Glossary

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