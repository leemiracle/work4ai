<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 4 System Shell (CLI) · fetched 2026-11-16 -->

# System Shell (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SysShell/handler.cpp](src/SysShell/handler.cpp)
- [src/SysShell/handler.hpp](src/SysShell/handler.hpp)

</details>



The System Shell provides an interactive command-line interface (CLI) over USB CDC and network streams (such as Telnet). It allows operators to inspect system status, configure CAN parameters, manage network interfaces, adjust logging levels, and persist configuration changes to non-volatile storage. 

The shell engine is implemented by `piccante::sys::shell::handler`, which processes incoming byte streams character by character, handles line editing, manages command cancellation (`Ctrl+C`), and dispatches commands via a static lookup table.

For detailed command breakdowns, refer to the child pages:
- [CAN & System Commands](#4.1)
- [WiFi & Telnet Commands](#4.2)

---

## Architecture & Byte Processing

The shell operates asynchronously as part of the system task layout, consuming incoming bytes through `piccante::sys::shell::handler::process_byte()`. It supports line editing (backspace/delete), input echo, and an asynchronous cancel flag triggered by `Ctrl+C`.

### Byte Ingestion & Stream Control
```mermaid
graph TD
    A[""USB/Telnet Stream input""] --> B[""piccante::sys::shell::handler::process_byte()""]
    B --> C{""Control or Special Key?""}
    C -->|""Backspace (8, 127)""| D[""Buffer Pop & Echo Back""]
    C -->|""Ctrl+C (3)""| E[""Set cancel_requested = true""]
    C -->|""Newline (\n, \r)""| F[""piccante::sys::shell::handler::handle_cmd()""]
    C -->|""Regular Character""| G[""Push to buffer & Echo""]
```
Sources: [`src/SysShell/handler.cpp:42-76`]()

Incoming bytes are evaluated for control codes before being buffered:
- **Backspace / Delete (`\b`, `127`)**: Removes the last character from the internal buffer and emits an ANSI erase sequence if echo is enabled [src/SysShell/handler.cpp:43-52]().
- **Null bytes (`0`)**: Ignored entirely [src/SysShell/handler.cpp:53-55]().
- **Ctrl+C (`3`)**: Sets `cancel_requested` to `true`, which long-running routines can poll using `check_and_reset_cancel()` [src/SysShell/handler.cpp:57-64, src/SysShell/handler.cpp:78-82]().
- **Newlines (`\n`, `\r`)**: Triggers command evaluation on the accumulated buffer contents via `handle_cmd()` and clears the buffer [src/SysShell/handler.cpp:70-75]().

---

## Command Dispatch & Execution

Once a complete command line is received, `handle_cmd()` tokenizes the string into a command name and its argument payload. The command name is converted to lowercase and looked up in the static dispatch table.

### Command Dispatch Mapping
```mermaid
graph TD
    A[""Command String View""] --> B[""piccante::sys::shell::handler::handle_cmd()""]
    B --> C[""Lowercase Transform & Tokenize""]
    C --> D[""std::map commands lookup""]
    D --> E[""CommandInfo struct dispatch""]
    E --> F[""Member Function Pointer Execution""]
```
Sources: [`src/SysShell/handler.hpp:57-64`](), [`src/SysShell/handler.cpp:85-107`]()

The dispatch mechanism relies on `handler::CommandInfo` structures stored within a `std::map`, mapping command names to descriptions and member function pointers [src/SysShell/handler.hpp:57-64]():
- `commands`: A static map associating string keys (e.g., `"can_enable"`, `"settings"`, `"wifi"`) with execution handlers [src/SysShell/handler.cpp:109-178]().
- **Argument Parsing**: Space-delimited arguments are passed as a `std::string_view` to the target member function pointer [src/SysShell/handler.cpp:89-107]().

---

## Command Groups & Child Pages

The shell commands are organized into distinct functional categories. For complete reference documentation, arguments, and usage examples, see the respective child pages:

- **[CAN & System Commands](#4.1)**: Covers bus configuration (`can_enable`, `can_disable`, `can_bitrate`, `can_status`, `can_bridge`), system settings persistence (`settings`, `save`), operational modes (`led_mode`, `log_level`), diagnostics (`sys_stats`), and power/lifecycle controls (`reset`, `sleep`).
- **[WiFi & Telnet Commands](#4.2)**: Covers wireless management (`wifi`), network daemons (`telnet`), and protocol multiplexing interfaces (`elm`).

Sources: [`src/SysShell/handler.cpp:109-178`]()

---

