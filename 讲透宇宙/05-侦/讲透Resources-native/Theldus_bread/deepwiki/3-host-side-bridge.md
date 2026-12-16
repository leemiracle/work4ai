<!-- source: DeepWiki mcp.deepwiki.com · repo Theldus/bread · page 3 Host-Side Bridge · fetched 2026-11-16 -->

# Host-Side Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb.c](gdb.c)
- [main.c](main.c)
- [net.c](net.c)

</details>



The host-side bridge is a Linux C program designed to translate the standard GDB Remote Serial Protocol (RSP) into BREAD's custom, compact serial protocol. It acts as an intermediary layer running on the host machine, listening for incoming GDB connections via TCP sockets and communicating with the target machine over a physical serial device (or a bridged socket). 

This page provides a high-level architectural overview of the host bridge components. For deep technical details, refer to the respective child pages linked throughout this document.

---

## 3.1 Entrypoint and CLI Configuration

The application entrypoint initializes execution via `main.c`, which parses command-line options and configures the bridge operation mode (`MODE_SERIAL` or `MODE_SOCKET`) [main.c:31-105](). Depending on the parameters supplied, it sets default ports (e.g., GDB port `1234` and serial socket port `2345`), validates user constraints, wires file descriptors into `handler_fd` structures, and launches the execution flow [main.c:36-166]().

For details, see [Entrypoint and CLI Configuration](#3.1).

```mermaid
graph TD
    A["CLI Arguments"] --> B["parse_args() [main.c:56]"]
    B --> C{{"Mode Check [main.c:86]"}}
    C -->|MODE_SERIAL| D["setup_serial() [main.c:142]"]
    C -->|MODE_SOCKET| E["setup_server() [main.c:147]"]
    B --> F["setup_server() GDB [main.c:152]"]
    D --> G["handle_fds() [main.c:164]"]
    E --> G
    F --> G
```
Sources: `main.c:36-166`

---

## 3.2 Event Loop, Sockets and Serial I/O

Networking and I/O multiplexing are handled by `net.c` and `net.h`. Instead of employing multi-threading, the bridge utilizes a poll-based event loop (`handle_fds`) to monitor file descriptors concurrently [net.c:252-258](). This module provides routines to establish TCP listeners (`setup_server`), configure serial attributes using `termios` (`setup_serial`), guarantee complete writes (`send_all`), and dynamically swap out pending connection file descriptors (`change_handled_fd`) [net.c:73-224]().

For details, see [Event Loop, Sockets and Serial I/O](#3.2).

```mermaid
graph TD
    A["handle_fds() [net.c:252]"] --> B{{"Poll Events [net.c:270]"}}
    B -->|Accept Connection| C["setup_server() [net.c:101]"]
    B -->|Serial Input| D["setup_serial() [net.c:138]"]
    B -->|Write Request| E["send_all() [net.c:73]"]
    B -->|FD Replacement| F["change_handled_fd() [net.c:205]"]
```
Sources: `net.c:73-224`, `net.c:252-258`

---

## 3.3 GDB Remote Protocol Handling

GDB Remote Serial Protocol (RSP) packet parsing, checksum computation, and command dispatching reside in `gdb.c`. This layer translates GDB client commands into BREAD serial opcodes and maps target register layouts (`srm_x86_regs`) into standard GDB register arrays (`sx86_regs`) [gdb.c:99-161](). It also manages memory read/write requests, breakpoint state caches, and stop-reason signaling [gdb.c:195-242]().

For details, see [GDB Remote Protocol Handling](#3.3).

```mermaid
graph TD
    A["GDB Client"] -->|RSP Packet| B["gdb.c Entry"]
    B --> C["send_gdb_cmd() [gdb.c:195]"]
    C --> D["Checksum Validation [gdb.c:203]"]
    D --> E["Command Dispatch"]
    E --> F["x86 Register Mapping [gdb.c:99]"]
```
Sources: `gdb.c:45-242`

---

## 3.4 Utility Layer

Common utility functions and helper macros are provided by `util.c` and `util.h`. This module supplies fundamental routines such as hexadecimal encoding and decoding, string-to-integer conversion (`simple_read_int`), character verification macros (`expect_char`), and robust logging or error termination macros (`errx`).

For details, see [Utility Layer](#3.4).

```mermaid
graph TD
    A["Utility Invocations"] --> B["simple_read_int() [util.c]"]
    A --> C["Hex Encode/Decode [util.c]"]
    A --> D["expect_char [util.h]"]
    A --> E["errx() Logging [util.h]"]
```
Sources: `util.c`, `util.h`

---

