<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 6 Agent Guidelines and Documentation Set · fetched 2026-11-16 -->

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

