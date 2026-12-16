<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 1 Overview · fetched 2026-11-16 -->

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

