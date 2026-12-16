<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 3 Safety Framework · fetched 2026-11-16 -->

# Safety Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/subaru/interface.py](opendbc/car/subaru/interface.py)
- [opendbc/safety/__init__.py](opendbc/safety/__init__.py)
- [opendbc/safety/declarations.h](opendbc/safety/declarations.h)
- [opendbc/safety/helpers.h](opendbc/safety/helpers.h)
- [opendbc/safety/lateral.h](opendbc/safety/lateral.h)
- [opendbc/safety/longitudinal.h](opendbc/safety/longitudinal.h)
- [opendbc/safety/modes/ford.h](opendbc/safety/modes/ford.h)
- [opendbc/safety/safety.h](opendbc/safety/safety.h)
- [opendbc/safety/tests/mutation.py](opendbc/safety/tests/mutation.py)
- [opendbc/safety/tests/test_ford.py](opendbc/safety/tests/test_ford.py)

</details>



This page introduces the C safety firmware that runs on panda hardware, covering its purpose, the concept of safety modes, how the `controls_allowed` flag governs actuator access, and the structure of the global state it maintains. For a detailed breakdown of each hook function and per-OEM mode headers, see [Safety Hooks and Enforcement](#3.1). For test harness and validation details, see [Safety Testing and Validation](#3.2).

---

## Purpose

The safety firmware is a standalone C layer that acts as the final gatekeeper for all CAN messages flowing between openpilot and the vehicle. It runs directly on the panda hardware device, not on the host computer running openpilot. Every CAN message — both incoming from the car and outgoing from openpilot — is evaluated by the safety firmware before it is allowed to pass.

The firmware is written to comply with MISRA C:2012 and is intentionally kept separate from the higher-level Python car API. Even if openpilot crashes or misbehaves, panda continues enforcing safety constraints independently.

**What this layer does:**
- Permits or blocks outgoing actuator commands based on vehicle state.
- Validates incoming CAN messages (checksum, counter, frequency).
- Detects relay malfunctions (ECU conflicts on shared buses).
- Tracks `controls_allowed` — the single boolean that gates all active vehicle control.

**What this layer does not do:**
- Parse high-level drive plans.
- Implement per-brand CAN message structures (that is the car API, covered in [Car Interface Architecture](#5)).

---

## Position in the Data Flow

**Diagram: Safety Firmware Position in the CAN Data Path**

```mermaid
flowchart LR
    V["Vehicle ECUs"]
    subgraph panda["panda hardware"]
        RX["safety_rx_hook()"]
        TX["safety_tx_hook()"]
        FWD["safety_fwd_hook()"]
        TICK["safety_tick()"]
    end
    OP["openpilot / CarController"]

    V -- "raw CAN in" --> RX
    RX -- "validated signals" --> OP
    OP -- "actuator CAN out" --> TX
    TX -- "gated CAN" --> V
    RX -- "inter-bus relay" --> FWD
    TICK -- "1Hz lag check" --> RX
```

Sources: [opendbc/safety/safety.h:186-215](), [opendbc/safety/safety.h:231-243](), [opendbc/safety/safety.h:257-278](), [opendbc/safety/safety.h:311-335]()

---

## Safety Modes

Each supported OEM has a corresponding *safety mode* — a named configuration that defines:

- Which CAN messages are expected on RX (with address, bus, length, frequency, checksum, and counter requirements).
- Which CAN messages may be transmitted (address and bus whitelist).
- OEM-specific TX validation logic (torque limits, angle limits, acceleration limits).

A safety mode is selected at runtime by calling `set_safety_hooks()` with a mode identifier and an optional parameter.

**Diagram: Safety Mode Registry in `set_safety_hooks()`**

```mermaid
flowchart TD
    CALL["set_safety_hooks(mode, param)"]
    subgraph registry["safety_hook_registry[]"]
        S1["SAFETY_SILENT → nooutput_hooks"]
        S2["SAFETY_HONDA_NIDEC → honda_nidec_hooks"]
        S3["SAFETY_HONDA_BOSCH → honda_bosch_hooks"]
        S4["SAFETY_TOYOTA → toyota_hooks"]
        S5["SAFETY_TESLA → tesla_hooks"]
        S6["SAFETY_GM → gm_hooks"]
        S7["SAFETY_FORD → ford_hooks"]
        S8["SAFETY_HYUNDAI → hyundai_hooks"]
        S9["SAFETY_HYUNDAI_CANFD → hyundai_canfd_hooks"]
        S10["SAFETY_CHRYSLER → chrysler_hooks"]
        S11["SAFETY_VOLKSWAGEN_MQB → volkswagen_mqb_hooks"]
        S12["SAFETY_NISSAN → nissan_hooks"]
        S13["SAFETY_MAZDA → mazda_hooks"]
        S14["SAFETY_SUBARU → subaru_hooks"]
        S15["SAFETY_RIVIAN → rivian_hooks"]
        S16["SAFETY_MG → mg_hooks"]
        SDBG["SAFETY_ALLOUTPUT / PSA / VW_MLB / VW_PQ\n(ALLOW_DEBUG only)"]
    end

    CALL --> registry
    registry -- "matched hooks" --> INIT["hooks->init(param)\nproduces safety_config"]
    INIT --> CFG["current_safety_config\n(rx_checks, tx_msgs)"]
```

Sources: [opendbc/safety/safety.h:385-478](), [opendbc/safety/declarations.h:7-37]()

The `safety_hook_registry` maps each `SAFETY_*` mode identifier to a `safety_hooks` struct pointer. After a match, `set_safety_hooks()` calls the mode's `init(param)` to populate `current_safety_config` with the RX check list and TX message whitelist. All accumulated state (torque measurements, speed samples, brake state, etc.) is fully reset on every mode change.

Modes guarded by `#ifdef ALLOW_DEBUG` — `SAFETY_ALLOUTPUT`, `SAFETY_PSA`, `SAFETY_VOLKSWAGEN_MLB`, `SAFETY_VOLKSWAGEN_PQ`, `SAFETY_SUBARU_PREGLOBAL` — are excluded from production firmware builds.

---

## The `controls_allowed` Flag

`controls_allowed` is a single boolean ([opendbc/safety/safety.h:46]()) that determines whether active vehicle control commands (steering torque, acceleration, etc.) may be transmitted. It is the central safety interlock.

**Setting `controls_allowed = true`** happens through one specific mechanism per safety mode — typically the rising edge of the stock cruise control being engaged, captured via `pcm_cruise_check()`:

```c
pcm_cruise_check(bool cruise_engaged)
  → controls_allowed = true  (on rising edge of cruise_engaged)
  → controls_allowed = false (when cruise_engaged drops)
```

**Clearing `controls_allowed = false`** happens automatically on any of the following events, enforced in `generic_rx_checks()` and other hook paths:

| Trigger | Source |
|---|---|
| Rising edge of brake press while moving | `generic_rx_checks()` |
| Rising edge of regen braking while moving | `generic_rx_checks()` |
| Rising edge of steering disengage | `generic_rx_checks()` |
| Cruise control disengages | `pcm_cruise_check()` |
| RX message checksum or counter invalid | `is_msg_valid()` |
| Required RX message lagging or missing | `safety_tick()` |
| Speed mismatch between two sources | `speed_mismatch_check()` |
| Relay malfunction detected | `safety_tx_hook()` return path |

Sources: [opendbc/safety/safety.h:341-361](), [opendbc/safety/safety.h:515-524](), [opendbc/safety/safety.h:101-110](), [opendbc/safety/safety.h:311-335]()

Importantly, gas pedal input alone does **not** clear `controls_allowed`. Gas causes the safety firmware to block longitudinal commands but permits lateral control to remain active. This is the distinction between `controls_allowed` (lateral gate) and `longitudinal_allowed` (which is derived from gas state via `get_longitudinal_allowed()` in [opendbc/safety/longitudinal.h:3-5]()).

---

## Global State Variables

The safety firmware maintains a set of module-level global variables that are shared across all hook functions and reset on each call to `set_safety_hooks()`.

**Diagram: Global State Variables and Their Roles**

```mermaid
flowchart TD
    subgraph lateral["Lateral State"]
        DA["desired_torque_last\nrt_torque_last\ntorque_meas sample_t\ntorque_driver sample_t"]
        AA["desired_angle_last\nangle_meas sample_t\nrt_angle_msgs\nts_angle_check_last"]
        CS["curvature_state CurvatureSteeringState"]
    end
    subgraph longitudinal["Longitudinal / Speed State"]
        VS["vehicle_speed sample_t\nvehicle_speed_2 sample_t\nvehicle_moving"]
    end
    subgraph driver["Driver Input State"]
        DI["gas_pressed / gas_pressed_prev\nbrake_pressed / brake_pressed_prev\nregen_braking / regen_braking_prev\nsteering_disengage / steering_disengage_prev"]
    end
    subgraph cruise["Cruise / Controls State"]
        CI["controls_allowed\ncruise_engaged_prev\nacc_main_on\nheartbeat_engaged"]
    end
    subgraph relay["Relay / Mode State"]
        RI["relay_malfunction\nsafety_mode_cnt\ncurrent_safety_mode\ncurrent_safety_param\ncurrent_hooks\ncurrent_safety_config"]
    end
```

Sources: [opendbc/safety/safety.h:46-96]()

The `sample_t` struct stores the last 6 values of a measurement and tracks running `min` and `max` ([opendbc/safety/declarations.h:75-80]()). This is used for `torque_meas`, `torque_driver`, `vehicle_speed`, and `angle_meas` to smooth out instantaneous noise and prevent bypassing limits via single-frame spikes.

---

## Message Validation

### RX Path

Every incoming CAN packet passes through `safety_rx_hook()`, which performs three checks against the current safety config's `rx_checks` list:

1. **Checksum** — computed via `hooks->get_checksum()` and `hooks->compute_checksum()` and compared ([opendbc/safety/safety.h:167-172]()).
2. **Counter** — rolling counter checked with `update_counter()`; up to `MAX_WRONG_COUNTERS` (5) mismatches are tolerated before `controls_allowed` is cleared ([opendbc/safety/safety.h:175-180]()).
3. **Quality flag** — a per-message signal validity flag, checked via `hooks->get_quality_flag_valid()` ([opendbc/safety/safety.h:183]()).

If any check fails, `is_msg_valid()` returns false and `controls_allowed` is cleared ([opendbc/safety/safety.h:101-110]()). Only messages that pass validation and appear in the RX whitelist are passed to the OEM-specific `hooks->rx()` function.

### TX Path

Every outgoing CAN packet passes through `safety_tx_hook()`:

1. The packet address, bus, and length are checked against `current_safety_config.tx_msgs` (the TX whitelist) ([opendbc/safety/safety.h:217-229]()).
2. If whitelisted, the OEM-specific `hooks->tx()` is called to apply mode-specific limits (torque clamping, angle rate limiting, accel limits).
3. The message is allowed only if all three conditions hold: no relay malfunction, message is whitelisted, and `hooks->tx()` returns true ([opendbc/safety/safety.h:231-243]()).

### Forwarding

`safety_fwd_hook()` controls CAN bus relay (between bus 0 and bus 2). Messages flagged with `check_relay` in the TX message list are blocked from forwarding by default, preventing the original ECU from shadowing openpilot's commands ([opendbc/safety/safety.h:257-278]()). OEM hooks may override forwarding behavior via `hooks->fwd()` for selective AEB passthrough and similar use cases.

---

## Relay Malfunction Detection

The relay malfunction mechanism detects when a stock ECU is still active on a bus that the car harness is supposed to have severed. If a message in the TX whitelist (marked `check_relay = true`) is seen arriving on the *other* bus, it indicates the relay did not engage — `relay_malfunction` is set to true ([opendbc/safety/safety.h:337-375]()).

Once `relay_malfunction` is true:
- `safety_tx_hook()` returns false for all messages ([opendbc/safety/safety.h:242]()).
- `safety_fwd_hook()` returns -1 (block) for all messages ([opendbc/safety/safety.h:260]()).

A 1-second transition timeout (`RELAY_TRNS_TIMEOUT`) prevents false triggers immediately after mode change. The state is cleared only by calling `set_safety_hooks()` again.

---

## Periodic Check: `safety_tick()`

`safety_tick()` is called at 1 Hz. It checks each RX entry in the safety config to determine if any required message has not been received within an expected time window ([opendbc/safety/safety.h:311-335]()).

The lag threshold is: `max(timestep × MAX_MISSED_MSGS, 1s)`, where `MAX_MISSED_MSGS` is 10. If a message is lagging, `controls_allowed` is set to false and `safety_rx_checks_invalid` is set to true.

---

## Supported Safety Modes Summary

| Safety Mode Constant | Hook Struct | OEM |
|---|---|---|
| `SAFETY_SILENT` | `nooutput_hooks` | No output (default) |
| `SAFETY_HONDA_NIDEC` | `honda_nidec_hooks` | Honda/Acura (Nidec) |
| `SAFETY_HONDA_BOSCH` | `honda_bosch_hooks` | Honda/Acura (Bosch) |
| `SAFETY_TOYOTA` | `toyota_hooks` | Toyota/Lexus |
| `SAFETY_TESLA` | `tesla_hooks` | Tesla |
| `SAFETY_GM` | `gm_hooks` | General Motors |
| `SAFETY_FORD` | `ford_hooks` | Ford/Lincoln |
| `SAFETY_HYUNDAI` | `hyundai_hooks` | Hyundai/Kia/Genesis |
| `SAFETY_HYUNDAI_CANFD` | `hyundai_canfd_hooks` | Hyundai CAN FD |
| `SAFETY_HYUNDAI_LEGACY` | `hyundai_legacy_hooks` | Hyundai (legacy) |
| `SAFETY_CHRYSLER` | `chrysler_hooks` | Chrysler/FCA/Stellantis |
| `SAFETY_VOLKSWAGEN_MQB` | `volkswagen_mqb_hooks` | VW/Audi/Seat/Skoda MQB |
| `SAFETY_NISSAN` | `nissan_hooks` | Nissan/Infiniti |
| `SAFETY_MAZDA` | `mazda_hooks` | Mazda |
| `SAFETY_SUBARU` | `subaru_hooks` | Subaru (global) |
| `SAFETY_RIVIAN` | `rivian_hooks` | Rivian |
| `SAFETY_MG` | `mg_hooks` | MG |
| `SAFETY_BODY` | `body_hooks` | comma body |
| `SAFETY_ELM327` | `elm327_hooks` | ELM327 passthrough |
| `SAFETY_NOOUTPUT` | `nooutput_hooks` | No output |
| `SAFETY_ALLOUTPUT` *(debug)* | `alloutput_hooks` | All output allowed |
| `SAFETY_PSA` *(debug)* | `psa_hooks` | PSA |
| `SAFETY_VOLKSWAGEN_MLB` *(debug)* | `volkswagen_mlb_hooks` | VW MLB |
| `SAFETY_VOLKSWAGEN_PQ` *(debug)* | `volkswagen_pq_hooks` | VW PQ |
| `SAFETY_SUBARU_PREGLOBAL` *(debug)* | `subaru_preglobal_hooks` | Subaru pre-global |

Sources: [opendbc/safety/safety.h:10-32](), [opendbc/safety/safety.h:386-478](), [opendbc/safety/declarations.h:7-37]()

---

## Source File Layout

```
opendbc/safety/
├── safety.h                  # Core functions: set_safety_hooks, safety_rx_hook,
│                             # safety_tx_hook, safety_fwd_hook, safety_tick
├── helpers.h                 # Shared utility macros and types (SAFETY_CLAMP, etc.)
├── lateral.h                 # Shared lateral (torque/angle/curvature) check logic
├── longitudinal.h            # Shared longitudinal (accel/gas/brake) check logic
├── declarations.h            # Forward declarations, safety_hooks struct, constants
├── can.h                     # CANPacket_t and CAN utilities
└── modes/
    ├── defaults.h            # nooutput_hooks, alloutput_hooks
    ├── honda.h               # honda_nidec_hooks, honda_bosch_hooks
    ├── toyota.h              # toyota_hooks
    ├── tesla.h               # tesla_hooks
    ├── gm.h                  # gm_hooks
    ├── ford.h                # ford_hooks
    ├── hyundai.h             # hyundai_hooks, hyundai_legacy_hooks
    ├── hyundai_canfd.h       # hyundai_canfd_hooks
    ├── chrysler.h            # chrysler_hooks
    ├── volkswagen_mqb.h      # volkswagen_mqb_hooks
    ├── volkswagen_mlb.h      # volkswagen_mlb_hooks (debug)
    ├── volkswagen_pq.h       # volkswagen_pq_hooks (debug)
    ├── nissan.h              # nissan_hooks
    ├── mazda.h               # mazda_hooks
    ├── subaru.h              # subaru_hooks
    ├── subaru_preglobal.h    # subaru_preglobal_hooks (debug)
    ├── rivian.h              # rivian_hooks
    ├── psa.h                 # psa_hooks (debug)
    ├── mg.h                  # mg_hooks
    ├── body.h                # body_hooks
    └── elm327.h              # elm327_hooks
```

Sources: [opendbc/safety/safety.h:1-32]()

---

