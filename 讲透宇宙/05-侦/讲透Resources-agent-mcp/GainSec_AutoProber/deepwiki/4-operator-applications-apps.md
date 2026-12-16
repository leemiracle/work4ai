<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 4 Operator Applications (apps/) · fetched 2026-11-16 -->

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

