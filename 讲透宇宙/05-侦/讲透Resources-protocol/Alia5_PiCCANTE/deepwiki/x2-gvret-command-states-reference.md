<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · extra page GVRET Command States Reference · fetched 2026-11-16 -->

# GVRET Command States Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CommProto/gvret/states/get_a_inputs.hpp](src/CommProto/gvret/states/get_a_inputs.hpp)
- [src/CommProto/gvret/states/get_canbus_params_1_2.hpp](src/CommProto/gvret/states/get_canbus_params_1_2.hpp)
- [src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp](src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp)
- [src/CommProto/gvret/states/get_d_inputs.hpp](src/CommProto/gvret/states/get_d_inputs.hpp)
- [src/CommProto/gvret/states/get_dev_info.hpp](src/CommProto/gvret/states/get_dev_info.hpp)
- [src/CommProto/gvret/states/get_fd_settings.hpp](src/CommProto/gvret/states/get_fd_settings.hpp)
- [src/CommProto/gvret/states/get_num_buses.hpp](src/CommProto/gvret/states/get_num_buses.hpp)
- [src/CommProto/gvret/states/idle.hpp](src/CommProto/gvret/states/idle.hpp)
- [src/CommProto/gvret/states/keepalive.hpp](src/CommProto/gvret/states/keepalive.hpp)
- [src/CommProto/gvret/states/send_fd_frame.hpp](src/CommProto/gvret/states/send_fd_frame.hpp)
- [src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp](src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp)
- [src/CommProto/gvret/states/set_sw_mode.hpp](src/CommProto/gvret/states/set_sw_mode.hpp)
- [src/CommProto/gvret/states/set_systype.hpp](src/CommProto/gvret/states/set_systype.hpp)
- [src/CommProto/gvret/states/setup_canbus_1_2.hpp](src/CommProto/gvret/states/setup_canbus_1_2.hpp)
- [src/CommProto/gvret/states/setup_fd.hpp](src/CommProto/gvret/states/setup_fd.hpp)
- [src/CommProto/gvret/states/states.hpp](src/CommProto/gvret/states/states.hpp)
- [src/CommProto/gvret/states/time_sync.hpp](src/CommProto/gvret/states/time_sync.hpp)

</details>



## Purpose and Scope
This page provides comprehensive technical documentation for the GVRET protocol command states implemented within the PiCCANTE firmware. It details the underlying Finite State Machine (FSM) classes, multi-byte parsing logic, hardware interaction points (such as CAN bitrate configurations and bus enable/disable states), device metadata exposure, time synchronization, keepalive procedures, and placeholders for CAN-FD operations.

---

## 1. GVRET State Machine Architecture
The GVRET protocol implementation relies on a state machine framework where individual command bytes transition the parser into specific state classes derived from `fsm::state<uint8_t, Protocol, bool>`. Each state handles either instantaneous response generation (`enter()`) or multi-byte payload accumulation (`tick(uint8_t& byte)`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Idle Protocol Parser"]
        B["CAN Bus 1/2 Setup Handler"]
        C["Device Info Query"]
        D["Time Synchronization"]
    end

    subgraph "Code Entity Space"
        E["piccante::gvret::state::idle"]:::cls
        F["piccante::gvret::state::setup_canbus_1_2"]:::cls
        G["piccante::gvret::state::get_dev_info"]:::cls
        H["piccante::gvret::state::time_sync"]:::cls
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef cls font-family:monospace;
```
*Sources: `src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-34` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-34](), `src/CommProto/gvret/states/get_dev_info.hpp:28-32` [src/CommProto/gvret/states/get_dev_info.hpp:28-32](), `src/CommProto/gvret/states/time_sync.hpp:28-32` [src/CommProto/gvret/states/time_sync.hpp:28-32]()*

---

## 2. CAN Bus Configuration & Parameter States

### Get CAN Bus Parameters (Buses 1 & 2)
The `get_canbus_params_1_2` state reads current configuration flags and bitrates for CAN buses 0 and 1, serializing them directly to the host output stream.

* **Class:** `piccante::gvret::state::get_canbus_params_1_2`
* **Implementation Flow:**
  1. Computes status flags (`enabled + (listen_only << 4)`) for bus 0 and bus 1 [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:35-37]().
  2. Retrieves current bitrates using `can::get_bitrate(0)` and `can::get_bitrate(1)` [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:39-40]().
  3. Writes packet header, flags, and binary-encoded bitrates to `out::stream`, flushes, and returns to `IDLE` [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:38-45]().

*Sources: `src/CommProto/gvret/states/get_canbus_params_1_2.hpp:29-53` [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:29-53]()*

### Setup CAN Bus Parameters (Buses 1 & 2)
The `setup_canbus_1_2` state processes an 8-byte payload streamed from the host across multiple FSM ticks to configure bus speeds, enablement, and listen-only flags.

* **Class:** `piccante::gvret::state::setup_canbus_1_2`
* **State Steps (`tick` execution):**
  * **Steps 0–3:** Accumulates 32-bit integer for Bus 0 configuration [src/CommProto/gvret/states/setup_canbus_1_2.hpp:41-52](). Extracts speed, checks `baudrate_lockout` settings via `sys::settings::get()`, and applies changes via `can::enable`, `can::disable`, and `can::set_listenonly` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:61-75]().
  * **Steps 4–7:** Accumulates 32-bit integer for Bus 1 configuration, executing identical validation and hardware adjustment logic [src/CommProto/gvret/states/setup_canbus_1_2.hpp:87-129]().

*Sources: `src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-140` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-140]()*

### Extended Bus Parameters (Buses 3, 4, 5)
For hardware configurations exceeding two primary buses, auxiliary states handle parameter retrieval and setup:
* `get_canbus_params_3_4_5`: Duplicates parameters from bus 2 across indices 3, 4, and 5 due to hardware limits [src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp:35-41]().
* `set_canbus_params_3_4_5`: Accepts a 12-byte payload, configuring bus 2 while stubbing/ignoring higher indices [src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp:39-113]().

*Sources: `src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp:28-53` [src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp:28-53](), `src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp:31-123` [src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp:31-123]()*

---

## 3. System Information & Control States

### Get Number of Buses
* **Class:** `piccante::gvret::state::get_num_buses`
* **Behavior:** Queries `can::get_num_busses()`, appends the count to the response header, flushes the output stream, and transitions back to `IDLE` [src/CommProto/gvret/states/get_num_buses.hpp:32-37]().

*Sources: `src/CommProto/gvret/states/get_num_buses.hpp:27-44` [src/CommProto/gvret/states/get_num_buses.hpp:27-44]()*

### Device Information
* **Class:** `piccante::gvret::state::get_dev_info`
* **Behavior:** Transmits a hardcoded build number (`0x0001`), system type codes (`0x20`), and mode flags to the host stream upon entry [src/CommProto/gvret/states/get_dev_info.hpp:33-44]().

*Sources: `src/CommProto/gvret/states/get_dev_info.hpp:28-56` [src/CommProto/gvret/states/get_dev_info.hpp:28-56]()*

### Time Synchronization
* **Class:** `piccante::gvret::state::time_sync`
* **Behavior:** Queries the FreeRTOS tick count via `xTaskGetTickCount() * portTICK_PERIOD_MS`, encodes the resulting millisecond timestamp in binary, and sends it to the host [src/CommProto/gvret/states/time_sync.hpp:32-43]().

*Sources: `src/CommProto/gvret/states/time_sync.hpp:28-52` [src/CommProto/gvret/states/time_sync.hpp:28-52]()*

### Keepalive
* **Class:** `piccante::gvret::state::keepalive`
* **Behavior:** Emits the constant keepalive payload bytes (`0xDEAD`, represented as `\xf1\x09\xDE\xAD` with command framing) to maintain session state [src/CommProto/gvret/states/keepalive.hpp:35-39]().

*Sources: `src/CommProto/gvret/states/keepalive.hpp:27-47` [src/CommProto/gvret/states/keepalive.hpp:27-47]()*

---

## 4. Inputs & Specialized States

### Digital Inputs
* **Class:** `piccante::gvret::state::get_d_inputs`
* **Behavior:** Assembles digital input states into a buffer, calculates a checksum via `check_sum()`, outputs the frame, and returns to `IDLE` [src/CommProto/gvret/states/get_d_inputs.hpp:34-49]().

*Sources: `src/CommProto/gvret/states/get_d_inputs.hpp:29-57` [src/CommProto/gvret/states/get_d_inputs.hpp:29-57]()*

### Unsupported / Stubbed States
* `set_systype`: Ignores incoming payload configuration and immediately transitions back to `IDLE` [src/CommProto/gvret/states/set_systype.hpp:25-35]().
* `get_fd_settings` & `send_fd_frame`: Placeholders for future CAN-FD support, currently returning `{IDLE, false}` without side effects [src/CommProto/gvret/states/get_fd_settings.hpp:28-35](), [src/CommProto/gvret/states/send_fd_frame.hpp:25-32]().

*Sources: `src/CommProto/gvret/states/set_systype.hpp:25-35` [src/CommProto/gvret/states/set_systype.hpp:25-35](), `src/CommProto/gvret/states/get_fd_settings.hpp:28-35` [src/CommProto/gvret/states/get_fd_settings.hpp:28-35](), `src/CommProto/gvret/states/send_fd_frame.hpp:25-32` [src/CommProto/gvret/states/send_fd_frame.hpp:25-32]()*

---

## 5. Multi-Byte Tick Data Flow
The sequence below illustrates how incoming bytes stream into multi-step configuration states such as `setup_canbus_1_2`.

```mermaid
sequenceDiagram
    participant Host as "Host Serial/USB"
    participant Parser as "piccante::gvret::gvret"
    participant State as "piccante::gvret::state::setup_canbus_1_2"
    participant CAN as "can::enable / can::set_listenonly"

    Host->>Parser: "Byte Stream (8-byte CAN setup)"
    loop For each byte (steps 0 to 7)
        Parser->>State: tick(byte)
        State->>State: "Accumulate into buff_int"
    end
    Note over State: "Step 3: Apply Bus 0 Config"
    State->>CAN: "can::set_listenonly(0, flag)"
    State->>CAN: "can::enable(0, speed)"
    Note over State: "Step 7: Apply Bus 1 Config"
    State->>CAN: "can::set_listenonly(1, flag)"
    State->>CAN: "can::enable(1, speed)"
    State-->>Parser: "Return {IDLE, true}"
```
*Sources: `src/CommProto/gvret/states/setup_canbus_1_2.hpp:40-134` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:40-134]()*

---

