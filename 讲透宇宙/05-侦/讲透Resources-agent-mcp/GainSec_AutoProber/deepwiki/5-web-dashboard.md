<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 5 Web Dashboard · fetched 2026-11-16 -->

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

