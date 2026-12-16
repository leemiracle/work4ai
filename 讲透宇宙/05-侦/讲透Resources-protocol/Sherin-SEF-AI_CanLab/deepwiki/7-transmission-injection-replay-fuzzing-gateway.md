<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 7 Transmission: Injection, Replay, Fuzzing & Gateway · fetched 2026-11-16 -->

# Transmission: Injection, Replay, Fuzzing & Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/fuzzer.py](canlab/core/fuzzer.py)
- [canlab/core/gateway.py](canlab/core/gateway.py)
- [canlab/core/injection.py](canlab/core/injection.py)
- [canlab/core/replay.py](canlab/core/replay.py)
- [canlab/tabs/widgets/bit_editor.py](canlab/tabs/widgets/bit_editor.py)

</details>



This page provides an overview of all active transmission paths within CanLab, detailing how frames, periodic signals, fuzzing payloads, recorded logs, and gatewayed traffic are generated, modified, and safely throttled before reaching a physical CAN bus. All active transmission mechanisms interact directly with the global safety interlock system to prevent unarmable flooding or unauthorized ID transmission.

For comprehensive technical details, see the child pages:
- [Injection, Replay & Fuzzing](#7.1)
- [Safety Scanner, Test Sequences & Gateway](#7.2)

---

## Overview of Transmit Architecture

CanLab treats any bus output as a privileged operation. Whether a user is injecting a single signal via `InjectionWorker` [canlab/core/injection.py:38-96](), fuzzing an unknown arbitration ID using `FuzzWorker` [canlab/core/fuzzer.py:17-90](), replaying a multi-gigabyte capture via `ReplayWorker` [canlab/core/replay.py:9-161](), or bridging two buses through `GatewayWorker` [canlab/core/gateway.py:107-199](), every transmitted frame must traverse the global safety gating system.

```mermaid
graph TD
    sub:Injection[""InjectionWorker (canlab/core/injection.py)""] -->|pack_signal/annotate| SafetyGate[""safety.gated_send (canlab/core/safety.py)""]
    sub:Fuzz[""FuzzWorker (canlab/core/fuzzer.py)""] -->|_next_payload| SafetyGate
    sub:Replay[""ReplayWorker (canlab/core/replay.py)""] -->|apply_overrides| SafetyGate
    sub:Gateway[""GatewayWorker (canlab/core/gateway.py)""] -->|_apply_rule| SafetyGate
    SafetyGate -->|Physical CAN Bus| HardwareInterface[""can.BusABC / socketcan""]
```
*Sources: [canlab/core/injection.py:38-96](), [canlab/core/fuzzer.py:17-90](), [canlab/core/replay.py:9-161](), [canlab/core/gateway.py:107-199]()*

---

## 7.1 Injection, Replay & Fuzzing

The injection, replay, and fuzzing subsystems allow operators to stimulate bench ECUs or live vehicle networks in controlled ways. 

* **Signal Injection & Bit Editor Preview**: The `InjectionWorker` thread periodically packs physical values into CAN frames using `pack_signal()` and stamps OEM-specific counters and checksums via `annotate()` [canlab/core/injection.py:5-96](). Users preview and select bit regions interactively using `BitGridWidget` and `_Grid` [canlab/tabs/widgets/bit_editor.py:27-193]().
* **Log Replay with Overrides**: `ReplayWorker` manages time-synchronized log re-transmission across recorded timestamps [canlab/core/replay.py:9-161](). It supports variable playback speeds, loops, seeking, and real-time signal overrides via `apply_overrides()` [canlab/core/replay.py:164-174]().
* **Fuzzer Workers**: `FuzzWorker` executes automated fuzzing campaigns across strategies such as random bytes, boundary values (`0x00`, `0xFF`, `0x55`, `0xAA`), and bit-flip mutations [canlab/core/fuzzer.py:1-109]().

```mermaid
graph TD
    UI[""BitGridWidget / UI Controls""] -->|signal selections| IW[""InjectionWorker""]
    UI -->|playback parameters| RW[""ReplayWorker""]
    UI -->|strategies & target_id| FW[""FuzzWorker""]
    IW -->|gated_send| Bus[""Physical CAN Bus""]
    RW -->|gated_send| Bus
    FW -->|gated_send| Bus
```
*Sources: [canlab/core/injection.py:38-96](), [canlab/tabs/widgets/bit_editor.py:27-193](), [canlab/core/fuzzer.py:17-90](), [canlab/core/replay.py:9-161]()*

For detailed workflows, bit coordinate mapping, and sub-tab configurations, see [Injection, Replay & Fuzzing](#7.1).

---

## 7.2 Safety Scanner, Test Sequences & Gateway

Beyond single-point injection and replay, CanLab supports automated safety scanning, structured test scripting, and multi-bus bridging.

* **Actuator Boundary Scanning & Test Sequences**: Automated sequences execute structured `INJECT`, `WAIT`, `ASSERT`, and `RECORD` steps to probe actuator response thresholds and verify ECU behaviors under test.
* **Gateway Bus-to-Bus Forwarding**: `GatewayWorker` instantiates two independent CAN interfaces (`bus_a`, `bus_b`) managed by asynchronous reader threads (`_BusReader`) pushing frames onto a shared transmission queue [canlab/core/gateway.py:84-162](). Ordered rules perform `Pass`, `Block`, or `Modify` actions, supporting dynamic byte overwriting and arbitration ID remapping [canlab/core/gateway.py:61-80]().

```mermaid
graph TD
    BusA[""Bus A (socketcan)""] -->|_BusReader A→B| Queue[""shared queue (maxsize=4096)""]
    BusB[""Bus B (socketcan)""] -->|_BusReader B→A| Queue
    Queue --> GW[""GatewayWorker.run()""]
    GW -->|_rule_matches & _apply_rule| Rules[""Ordered Rule Table""]
    Rules -->|Forward / Modify| TargetBus[""Opposite CAN Bus""]
    Rules -->|Block| Drop[""Drop Frame & Emit Blocked Signal""]
```
*Sources: [canlab/core/gateway.py:84-199]()*

For detailed documentation on sequence parsers, boundary scanning algorithms, and rule schemas, see [Safety Scanner, Test Sequences & Gateway](#7.2).

---

