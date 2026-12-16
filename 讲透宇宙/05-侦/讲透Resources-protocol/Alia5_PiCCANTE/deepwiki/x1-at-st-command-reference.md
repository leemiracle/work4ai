<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · extra page AT & ST Command Reference · fetched 2026-11-16 -->

# AT & ST Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PiCCANTE.code-workspace](PiCCANTE.code-workspace)
- [src/ELM327/at_commands/commands.cpp](src/ELM327/at_commands/commands.cpp)
- [src/ELM327/at_commands/commands.hpp](src/ELM327/at_commands/commands.hpp)
- [src/ELM327/emulator.cpp](src/ELM327/emulator.cpp)
- [src/ELM327/emulator.hpp](src/ELM327/emulator.hpp)
- [src/ELM327/settings.hpp](src/ELM327/settings.hpp)
- [src/ELM327/st_commands/commands.cpp](src/ELM327/st_commands/commands.cpp)
- [src/ELM327/st_commands/commands.hpp](src/ELM327/st_commands/commands.hpp)

</details>



## Purpose and Scope
This page documents the supported AT (Attention) and ST (ScanTool) diagnostic command sets implemented within the PiCCANTE ELM327 emulator subsystem. It details how command strings are parsed, dispatched, and executed, outlines the configuration parameters and their default values, and explains the runtime reset behavior. 

---

## Command Dispatch & Routing Architecture

When characters or command strings arrive at the ELM327 emulator instance (`piccante::elm327::emulator`), they pass through `emulator::handle()`. If the input consists purely of valid hexadecimal digits, it is processed as an OBD-II PID request; otherwise, it is routed to either the standard AT command handler (`piccante::elm327::at`) or the ST extension handler (`piccante::elm327::st`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Command String Input"]
        A["AT Command String"]
        B["ST Command String"]
        C["Hex PID Request"]
    end

    subgraph CodeEntitySpace ["ELM327 Processing Subsystem"]
        D["piccante::elm327::emulator::handle"] --> E{"is_valid_hex?"}
        E -- "Yes" --> F["piccante::elm327::emulator::handle_pid_request"]
        E -- "No" --> G["piccante::elm327::emulator::handle_command"]
        
        G --> H{"at_h.is_at_command"}
        H -- "Yes" --> I["piccante::elm327::at::handle"]
        H -- "No" --> J{"st_h.is_st_command"}
        J -- "Yes" --> K["piccante::elm327::st::handle"]
        J -- "No" --> L["Error: '?' Output"]
    end

    A --> D
    B --> D
    C --> D

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/ELM327/emulator.cpp:69-100](), [src/ELM327/at_commands/commands.cpp:32-124](), [src/ELM327/st_commands/commands.cpp:36-50]()*

---

## Supported AT Commands

The `at` class handles classic ELM327 configuration and diagnostic commands. Parameters are updated in the shared `elm327::settings` structure.

| Command | Description | Parameters / Options | Default State |
| :--- | :--- | :--- | :--- |
| **`ATZ`** | Reset all settings to defaults and identify device | None | N/A |
| **`ATI`** | Print device identification string (`ELM327 v1.4`) | None | N/A |
| **`ATat1`** | Print OBDLink description (`ODBLink MX`) | None | N/A |
| **`ATD`** | Set/Reset DLC (Data Length Code) printing | `1` (on), `0` (off) | `0` (off) |
| **`ATE`** | Echo control | `1` (on), `0` (off) | `1` (on) |
| **`ATMA`** | Monitor All (sniffer mode) | `1` (on), `0` (off) | `0` (off) |
| **`ATM`** | Memory buffer control | `1` (on), `0` (off) | `0` (off) |
| **`ATL`** | Linefeed control | `1` (on), `0` (off) | `0` (off) |
| **`ATSH`** | Set OBD Header | Hexadecimal string (11-bit or 29-bit) | `0x7DF` (11-bit broadcast) |
| **`ATST`** | Set Timeout | Hex value multiplied by 4ms | `250` ms (`0x32`) |
| **`ATS`** | Spaces control | `1` (on), `0` (off) | `1` (on) |
| **`ATH`** | Headers control (print CAN headers) | `1` (on), `0` (off) | `0` (off) |
| **`ATSP`** | Set Protocol | `6` (11/500), `7` (29/500), `8` (11/250), `9` (29/250) | `6` (ISO 15765-4 11/500) |
| **`ATAT`** | Adaptive Timing control | `0` (off), non-zero (on) | `1` (on) |
| **`ATDP`** | Describe Protocol | Optional `N` for numeric ID | N/A |
| **`ATPC`** | Protocol Close / Disconnect | None | N/A |

### Implementation Details of Key AT Handlers
- **`ATSH`**: Parses headers dynamically. If the input size is $\ge 5$ characters or explicitly extended, it sets `params.use_extended_frames = true` [src/ELM327/at_commands/commands.cpp:108-124]().
- **`ATSP`**: Configures the CAN protocol number, mapping standard IDs to `params.obd_header` (`0x7DF` or `0x18DB33F1`) and bitrates [src/ELM327/at_commands/commands.cpp:157-188]().
- **`ATPC`**: Terminates active sessions and optionally stops the ELM327 task to restore CDC interface access back to PiCCANTE / GVRET [src/ELM327/at_commands/commands.cpp:200-215]().

Sources: [src/ELM327/at_commands/commands.cpp:61-223](), [src/ELM327/at_commands/commands.hpp:26-70]()

---

## Supported ST Commands

ScanTool (ST) proprietary extensions are handled by the `piccante::elm327::st` class.

| Command | Description | Implementation Details |
| :--- | :--- | :--- |
| **`STDI`** | Device Identifier string | Responds with `PiCCANTE ELM327 Emulator` |

Sources: [src/ELM327/st_commands/commands.cpp:31-50](), [src/ELM327/st_commands/commands.hpp:26-50]()

---

## Default Parameters & Reset Mechanics

The ELM327 emulator manages configuration state using the `elm327::settings` struct. When an `ATZ` command is received or a timeout reset is triggered, `emulator::reset()` re-initializes these default values.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Command / Trigger"]
        A["ATZ Command Received"]
        B["Timeout / Error Reset"]
    end

    subgraph CodeEntitySpace ["Reset & Settings State Machine"]
        C["piccante::elm327::emulator::reset"] --> D{"settings == true?"}
        C --> E{"timeout == true?"}
        
        D -- "Yes" --> F["Initialize elm327::settings Defaults"]
        E -- "Yes" --> G["Reset Timeout to 500ms / Adaptive Timing"]
        
        F --> H["Reset current_request State Struct"]
        G --> H
    end

    A --> C
    B --> C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/ELM327/emulator.cpp:183-208](), [src/ELM327/settings.hpp:22-36]()`

### Default Settings Structure Values
- `obd_header`: `0x7DF` (`obd2_11bit_broadcast`) [src/ELM327/emulator.cpp:186]()
- `timeout`: `250` or `500` ms [src/ELM327/emulator.cpp:187,200]()
- `line_feed`: `false` [src/ELM327/emulator.cpp:188]()
- `echo`: `true` [src/ELM327/emulator.cpp:189]()
- `white_spaces`: `true` [src/ELM327/emulator.cpp:190]()
- `dlc`: `false` [src/ELM327/emulator.cpp:191]()
- `monitor_mode`: `false` [src/ELM327/emulator.cpp:192]()
- `memory`: `false` [src/ELM327/emulator.cpp:193]()
- `print_headers`: `false` [src/ELM327/emulator.cpp:194]()
- `use_extended_frames`: `false` [src/ELM327/emulator.cpp:195]()
- `adaptive_timing`: `true` [src/ELM327/emulator.cpp:196]()

Sources: [src/ELM327/emulator.cpp:183-208](), [src/ELM327/settings.hpp:22-36]()

---

