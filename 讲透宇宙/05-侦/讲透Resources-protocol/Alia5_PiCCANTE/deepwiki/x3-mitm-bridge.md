<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · extra page MITM Bridge · fetched 2026-11-16 -->

# MITM Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fs_files/can_settings](fs_files/can_settings)
- [src/CanBus/frame.hpp](src/CanBus/frame.hpp)
- [src/CanBus/mitm_bridge/bridge.cpp](src/CanBus/mitm_bridge/bridge.cpp)
- [src/CanBus/mitm_bridge/bridge.hpp](src/CanBus/mitm_bridge/bridge.hpp)
- [src/SysShell/handler_can.cpp](src/SysShell/handler_can.cpp)

</details>



## Purpose and Scope

This page documents section 2.2.1, the **Man-in-the-Middle (MITM) Bridge** subsystem of PiCCANTE. The MITM bridge provides bus-to-bus frame forwarding, allowing frames captured on one Controller Area Network (CAN) bus to be transparently retransmitted onto another. This is useful for active protocol analysis, injection, and selective frame modification between isolated vehicle networks (e.g., bridging Infotainment and Powertrain CAN buses).

---

## Architecture & Implementation

The MITM bridge is implemented within the `piccante::can::mitm::bridge` namespace. It coordinates frame forwarding between two selected buses using a FreeRTOS mutex to guarantee thread safety when modifying or reading the active bridge configuration.

### Data Flow

When a frame is received on any CAN bus, the frame handling pipeline evaluates whether a bridge is active between the source bus and its partner. If a match occurs, the frame is duplicated and transmitted to the target bus via `can::send_can()`.

```mermaid
graph TD
    subgraph "CAN Subsystem"
        A["CAN ISR / RX Task"] --> B["can::frame"]
    end
    
    subgraph "piccante::can::mitm::bridge"
        B --> C["bridge::handle(bus, frame)"]
        C --> D{{"xSemaphoreTake(bridge_mtx)"}}
        D -->|Failed| E["Return false"]
        D -->|Success| F{{"bridged.first == bridged.second?"}}
        F -->|Yes (Disabled)| G["Release Mutex & Return false"]
        F -->|No| H{{"bus == bridged.first?"}}
        H -->|Yes| I["can::send_can(bridged.second, frame)"]
        H -->|No| J{{"bus == bridged.second?"}}
        J -->|Yes| K["can::send_can(bridged.first, frame)"]
        I --> L["Release Mutex & Return true"]
        K --> L
    end
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#fbb,stroke:#333,stroke-width:2px
```

*Sources: `src/CanBus/mitm_bridge/bridge.cpp` [src/CanBus/mitm_bridge/bridge.cpp:44-63]()*

---

## Key Functions and Classes

The subsystem exposes two primary functions defined in `src/CanBus/mitm_bridge/bridge.hpp`:

*   `void set_bridge(uint8_t bus1, uint8_t bus2)`: Configures the two bus IDs to be bridged together. If `bus1` equals `bus2`, bridging is effectively disabled. The state is saved to non-volatile storage via `store_bridge_settings()`. Protected by `bridge_mtx`.
*   `bool handle(uint8_t bus, const can::frame& frame)`: Intercepts a `can::frame` arriving from `bus`. If the source bus matches one side of the active bridge configuration, it forwards the frame to the alternate bus using `can::send_can()`. Returns `true` if the frame was bridged, `false` otherwise.

```mermaid
classDiagram
    class bridge {
        <<namespace>>
        -std::pair<uint8_t, uint8_t> bridged
        -SemaphoreHandle_t bridge_mtx
        +set_bridge(uint8_t bus1, uint8_t bus2) void
        +handle(uint8_t bus, const can::frame& frame) bool
    }
    class frame {
        +bool extended
        +bool rtr
        +uint32_t id
        +uint32_t dlc
        +uint8_t data[8]
    }
    bridge ..> frame : inspects / forwards
```

*Sources: `src/CanBus/mitm_bridge/bridge.hpp` [src/CanBus/mitm_bridge/bridge.hpp:22-25](), `src/CanBus/mitm_bridge/bridge.cpp` [src/CanBus/mitm_bridge/bridge.cpp:23-63]()*

---

## Shell Configuration & CLI Commands

The MITM bridge parameters can be inspected and altered interactively via the system command-line interface (CLI). Shell handlers interact with the underlying CAN subsystem and bridge configurations through dedicated commands.

*   `can_enable <bus> <bitrate>`: Enables a specified CAN bus at the given bitrate [src/SysShell/handler_can.cpp:30-63]().
*   `can_disable <bus>`: Disables a running CAN bus [src/SysShell/handler_can.cpp:64-80]().
*   `can_status`: Prints diagnostics, buffer metrics, and error statistics for all configured buses [src/SysShell/handler_can.cpp:113-159]().

*Sources: `src/SysShell/handler_can.cpp` [src/SysShell/handler_can.cpp:30-159]()*

---

