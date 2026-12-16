<!-- source: DeepWiki mcp.deepwiki.com · repo GainSec/AutoProber · page 2 Safety Model · fetched 2026-11-16 -->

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

