<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/list_example.c](contrib/list_example.c)
- [src/Makefile.am](src/Makefile.am)
- [src/flash/Makefile.am](src/flash/Makefile.am)
- [src/flash/nand/Makefile.am](src/flash/nand/Makefile.am)
- [src/flash/nand/driver.c](src/flash/nand/driver.c)
- [src/flash/nand/driver.h](src/flash/nand/driver.h)
- [src/helper/Makefile.am](src/helper/Makefile.am)
- [src/helper/binarybuffer.c](src/helper/binarybuffer.c)
- [src/helper/binarybuffer.h](src/helper/binarybuffer.h)
- [src/helper/command.c](src/helper/command.c)
- [src/helper/command.h](src/helper/command.h)
- [src/helper/list.h](src/helper/list.h)
- [src/helper/log.c](src/helper/log.c)
- [src/helper/log.h](src/helper/log.h)
- [src/helper/options.c](src/helper/options.c)
- [src/helper/startup.tcl](src/helper/startup.tcl)
- [src/jtag/Makefile.am](src/jtag/Makefile.am)
- [src/openocd.c](src/openocd.c)
- [src/pld/Makefile.am](src/pld/Makefile.am)
- [src/server/Makefile.am](src/server/Makefile.am)
- [src/server/gdb_server.c](src/server/gdb_server.c)
- [src/server/gdb_server.h](src/server/gdb_server.h)
- [src/server/server.c](src/server/server.c)
- [src/server/server.h](src/server/server.h)
- [src/server/tcl_server.c](src/server/tcl_server.c)
- [src/server/tcl_server.h](src/server/tcl_server.h)
- [src/server/telnet_server.c](src/server/telnet_server.c)
- [src/server/telnet_server.h](src/server/telnet_server.h)
- [src/svf/Makefile.am](src/svf/Makefile.am)
- [src/target/Makefile.am](src/target/Makefile.am)
- [src/target/openrisc/jsp_server.c](src/target/openrisc/jsp_server.c)
- [src/xsvf/Makefile.am](src/xsvf/Makefile.am)
- [tcl/board/tx27_stk5.cfg](tcl/board/tx27_stk5.cfg)
- [tcl/target/gigadevice/gd32e23x.cfg](tcl/target/gigadevice/gd32e23x.cfg)
- [tcl/target/gigadevice/gd32vf103.cfg](tcl/target/gigadevice/gd32vf103.cfg)

</details>



This document provides an overview of the foundational systems that provide application infrastructure in OpenOCD. These systems form the backbone upon which all debugging and programming functionality is built.

The core architecture consists of three primary subsystems:

1. **Application Lifecycle and Command System** - Jim Tcl-based command interpreter and registration framework
2. **Server Framework and Client Interfaces** - Event-driven server supporting GDB, Telnet, and TCL clients
3. **Build System and Driver Configuration** - Configure-based build system with conditional compilation

These systems provide the infrastructure that higher-level subsystems (JTAG transport, target management, flash programming) depend on.

## System Overview

**Application Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Core Infrastructure"
        main["main()<br/>src/openocd.c"]
        global_cmd_ctx["global_cmd_ctx<br/>command_context"]
    end
    
    subgraph "Command System"
        cmd_init["command_init()<br/>src/helper/command.c"]
        jim_interp["Jim_Interp<br/>Jim Tcl interpreter"]
        cmd_reg["command registration<br/>register_commands()"]
        cmd_dispatch["jim_command_dispatch()<br/>command execution"]
    end
    
    subgraph "Server Framework"
        server_init["server_init()<br/>src/server/server.c"]
        server_loop["server_loop()<br/>event polling"]
        service_drivers["service_driver structs"]
        gdb_srv["gdb_server.c"]
        telnet_srv["telnet_server.c"]
        tcl_srv["tcl_server.c"]
    end
    
    subgraph "Build Configuration"
        configure_ac["configure.ac"]
        makefile_am["Makefile.am"]
        config_h["config.h<br/>feature detection"]
        adapter_drivers["adapter driver selection"]
    end
    
    main --> cmd_init
    main --> global_cmd_ctx
    cmd_init --> jim_interp
    cmd_reg --> jim_interp
    cmd_dispatch --> jim_interp
    
    main --> server_init
    server_init --> service_drivers
    service_drivers --> gdb_srv
    service_drivers --> telnet_srv
    service_drivers --> tcl_srv
    server_loop --> service_drivers
    
    configure_ac --> config_h
    configure_ac --> makefile_am
    makefile_am --> adapter_drivers
    config_h --> cmd_init
    config_h --> server_init
```

Sources: [src/openocd.c:253-391](), [src/helper/command.c:167-212](), [src/server/server.c:204-345]()

The three core subsystems interact during the application lifecycle:

| Lifecycle Phase | Command System | Server Framework | Build System |
|----------------|----------------|------------------|--------------|
| **Compilation** | - | - | Feature detection, driver selection |
| **Initialization** | Register commands, create Jim Tcl interpreter | Register service drivers | Conditional compilation results |
| **Configuration** | Execute startup scripts, parse config files | - | - |
| **Runtime** | Dispatch commands from servers/scripts | Accept connections, event loop | - |
| **Shutdown** | Clean up command context | Close connections, free services | - |

Sources: [src/openocd.c:282-322](), [src/helper/command.c:253-276](), [src/server/server.c:390-407]()

## Command System Architecture

The command system is built on Jim Tcl and provides a hierarchical command registration and dispatch mechanism. For details, see [Application Lifecycle and Command System](#2.1).

**Command System Key Structures**

```mermaid
graph LR
    subgraph "Command Context"
        cmd_ctx["struct command_context<br/>src/helper/command.h:52-67"]
        jim_interp["Jim_Interp *interp"]
        mode["enum command_mode"]
        current_target["struct target *current_target"]
        output_handler["command_output_handler_t"]
    end
    
    subgraph "Command Registration"
        cmd_registration["struct command_registration<br/>src/helper/command.h:238-253"]
        name["const char *name"]
        handler["command_handler_t handler"]
        cmd_mode["enum command_mode mode"]
        help["const char *help"]
        chain["const struct command_registration *chain"]
    end
    
    subgraph "Command Execution"
        cmd_invocation["struct command_invocation<br/>src/helper/command.h:76-84"]
        current["struct command *current"]
        argc["unsigned int argc"]
        argv["const char **argv"]
    end
    
    cmd_ctx --> jim_interp
    cmd_ctx --> mode
    cmd_ctx --> current_target
    
    cmd_registration --> handler
    cmd_invocation --> current
```

The command subsystem uses these key abstractions:

- `struct command_context` - Maintains the Jim Tcl interpreter state, current command mode (CONFIG vs EXEC), and current target [src/helper/command.h:52-67]().
- `struct command_registration` - Template for registering new commands, including handler function, mode restrictions, and help text [src/openocd.c:194-227]().
- `struct command` - Runtime representation of registered commands, linked to Jim Tcl command objects [src/helper/command.c:140-155]().
- `command_handler_t` - Function pointer type for command implementations [src/helper/command.h:186-193]().

Commands flow from registration through Jim Tcl dispatch to handler execution:

1. Subsystems call `register_commands()` with `command_registration` arrays [src/helper/command.c:214-258]().
2. `register_command()` creates `struct command` and registers with Jim Tcl [src/helper/command.c:167-212]().
3. Jim Tcl invokes `jim_command_dispatch()` when command is executed [src/helper/command.c:39-39]().
4. Dispatcher validates command mode and calls `jim_exec_command()` [src/helper/command.c:424-495]().
5. Handler executes and returns results via `command_print()` [src/helper/command.c:389-398]().

Sources: [src/helper/command.h:52-84](), [src/helper/command.c:167-212](), [src/helper/command.c:39-39]()

## Server Framework Architecture

The server framework provides a unified event loop that manages multiple client connections across different protocols. For details, see [Server Framework and Client Interfaces](#2.2).

**Server Framework Core Structures**

```mermaid
graph TB
    subgraph "Service Registration"
        service_driver["struct service_driver<br/>src/server/server.h:28-36"]
        name["const char *name"]
        new_connection["new_connection_handler"]
        input["input_handler"]
        connection_closed["connection_closed_handler"]
    end
    
    subgraph "Service Instance"
        service["struct service<br/>src/server/server.h:38-52"]
        driver["const struct service_driver *"]
        port["char *port"]
        fd["int fd (listen socket)"]
        connections["struct connection *connections"]
        max_connections["int max_connections"]
    end
    
    subgraph "Connection"
        connection["struct connection<br/>src/server/server.h:54-63"]
        service_ptr["struct service *service"]
        conn_fd["int fd"]
        cmd_ctx["struct command_context *cmd_ctx"]
        priv["void *priv (protocol state)"]
        input_pending["bool input_pending"]
    end
    
    service_driver --> new_connection
    service_driver --> input
    service --> driver
    service --> connections
    connection --> service_ptr
    connection --> cmd_ctx
```

The server framework uses a poll-based event loop:

1. `server_init()` creates listening sockets for each service [src/server/server.c:204-345]().
2. `server_loop()` runs the main event loop with `select()` [src/server/server.c:417-547]().
3. When a socket is readable, the appropriate handler is invoked:
   - Accept handler creates new `struct connection` [src/server/server.c:57-154]().
   - Input handler processes protocol-specific data [src/server/server.c:417-547]().
4. Each connection has its own `command_context` for command execution.
5. Service implementations (GDB, Telnet, TCL) handle protocol translation.

The framework supports three connection types (`CONNECTION_TCP`, `CONNECTION_PIPE`, `CONNECTION_STDINOUT`) and manages lifecycle for all connections uniformly.

Sources: [src/server/server.h:28-103](), [src/server/server.c:204-345](), [src/server/server.c:417-547]()

## Build System and Configuration

OpenOCD uses GNU Autotools (autoconf/automake) for build configuration with extensive conditional compilation. For details, see [Build System and Driver Configuration](#2.3).

**Build System Structure**

```mermaid
graph LR
    subgraph "Configuration Phase"
        configure_ac["configure.ac<br/>autoconf input"]
        config_h_in["config.h.in<br/>template"]
        makefile_am["Makefile.am<br/>automake input"]
    end
    
    subgraph "Configure Execution"
        pkg_check["PKG_CHECK_MODULES<br/>library detection"]
        ac_arg_enable["AC_ARG_ENABLE<br/>feature flags"]
        am_conditional["AM_CONDITIONAL<br/>build conditions"]
    end
    
    subgraph "Build Outputs"
        config_h["config.h<br/>feature macros"]
        makefile["Makefile<br/>build rules"]
        config_status["config.status<br/>configuration"]
    end
    
    configure_ac --> pkg_check
    configure_ac --> ac_arg_enable
    configure_ac --> am_conditional
    
    pkg_check --> config_h
    ac_arg_enable --> config_h
    am_conditional --> makefile
    
    config_h_in --> config_h
    makefile_am --> makefile
```

The build system performs several key functions:

**1. Library Detection**

The configure script checks for external libraries using `PKG_CHECK_MODULES` [configure.ac:34-34]():
- libusb-1.0 (for USB adapters)
- libftdi1 (for FTDI-based adapters)
- hidapi (for HID adapters)
- libjaylink (for J-Link)
- libgpiod (for GPIO bitbang)

Each detected library sets a `HAVE_*` macro in config.h.

**2. Feature Selection**

User-facing `--enable-*` options control adapter driver compilation [configure.ac:114-220]():
- `--enable-ftdi` → `BUILD_FTDI` conditional in Makefile.am
- `--enable-stlink` → `BUILD_HLADAPTER_STLINK` conditional
- `--enable-cmsis-dap` → `BUILD_CMSIS_DAP_CORE` conditional

These conditionals determine which driver source files are compiled [src/jtag/Makefile.am]().

**3. Conditional Compilation**

Code uses feature macros for platform-specific behavior:

```c
#ifdef HAVE_CONFIG_H
#include "config.h"
#endif

#ifdef BUILD_FTDI
extern struct adapter_driver ftdi_adapter_driver;
#endif
```

The `adapter_drivers` array in [src/jtag/interface.c]() is populated based on these macros.

**4. Configuration Headers**

- `config.h` - Generated feature detection macros (HAVE_LIBUSB, etc.)
- Platform-specific headers included via conditional compilation
- Replacement functions for missing system features ([src/helper/replacements.h]())

Sources: [configure.ac](), [src/jtag/Makefile.am](), [src/helper/options.c:19-130]()

## Application Initialization Sequence

OpenOCD initialization proceeds through distinct phases, coordinating the three core subsystems with domain-specific subsystems. For details, see [Application Lifecycle and Command System](#2.1).

**Initialization Flow with Code Symbols**

```mermaid
sequenceDiagram
    participant main as "main()<br/>openocd_main()"
    participant setup as "setup_command_handler()"
    participant registrants as "command_registrants[]"
    participant thread as "openocd_thread()"
    participant parse as "parse_config_file()"
    participant init_cmd as "'init' command<br/>handle_init_command()"
    participant server as "server_loop()"
    
    main->>setup: setup_command_handler(NULL)
    setup->>setup: log_init()
    setup->>setup: command_init(openocd_startup_tcl)
    Note over setup: Creates Jim_Interp
    
    loop for each subsystem
        setup->>registrants: (*command_registrants[i])(cmd_ctx)
        Note over registrants: openocd_register_commands<br/>server_register_commands<br/>gdb_register_commands<br/>target_register_commands<br/>etc.
    end
    
    main->>thread: openocd_thread(argc, argv, cmd_ctx)
    thread->>parse: parse_cmdline_args()
    thread->>server: server_preinit()
    thread->>parse: parse_config_file()
    Note over parse: Executes user .cfg scripts<br/>Defines targets, adapters, etc.
    
    thread->>server: server_init(cmd_ctx)
    Note over server: Creates listening sockets
    
    alt init_at_startup
        thread->>init_cmd: command_run_line("init")
        init_cmd->>init_cmd: target init
        init_cmd->>init_cmd: adapter_init()
        init_cmd->>init_cmd: transport init
        init_cmd->>init_cmd: target_examine()
        init_cmd->>init_cmd: flash init
    end
    
    thread->>server: server_loop(cmd_ctx)
    Note over server: Event loop until shutdown
```

The initialization sequence has these distinct phases:

**Phase 1: Bootstrap (openocd_main → setup_command_handler)**
- Initialize logging system [src/helper/log.c:279-297]().
- Create Jim Tcl interpreter and command context [src/helper/command.c:253-276]().
- Register all subsystem commands via `command_registrants[]` array [src/openocd.c:236-251]().

**Phase 2: Configuration (openocd_thread → parse_config_file)**
- Parse command-line arguments ([src/helper/options.c]()).
- Execute startup scripts (embedded `openocd_startup_tcl` [src/openocd.c:48-51](), [src/helper/startup.tcl](), [src/jtag/startup.tcl](), [src/server/startup.tcl](), [src/flash/startup.tcl](), [src/target/startup.tcl]()).
- Execute user configuration files (.cfg scripts).
- Configuration defines targets, adapters, flash banks.

**Phase 3: Server Setup (server_init → server_preinit)**
- Pre-initialize server framework ([src/server/server.c]()).
- Create listening sockets for enabled services (GDB, Telnet, TCL).
- Services registered via `service_driver` structures.

**Phase 4: Init Command (handle_init_command)**
- Executed automatically unless `noinit` specified [src/openocd.c:97-105]().
- Switches from CONFIG mode to EXEC mode.
- Calls target init → adapter_init() → transport init → target_examine() → flash init [src/openocd.c:108-182]().
- Establishes connection to target hardware.

**Phase 5: Event Loop (server_loop)**
- Accept client connections.
- Poll for events with `select()`.
- Dispatch to protocol handlers.
- Execute commands from clients.
- Continues until shutdown requested.

Sources: [src/openocd.c:253-391](), [src/openocd.c:108-182](), [src/helper/command.c:253-276](), [src/server/server.c:417-547]()

## Runtime Command Dispatch

Commands flow from external clients through the server framework to the command system and finally to handler implementations. For details, see [Application Lifecycle and Command System](#2.1).

**Command Execution Flow with Code Paths**

```mermaid
sequenceDiagram
    participant client as "Client<br/>(GDB/Telnet/TCL)"
    participant server as "Server Framework<br/>server_loop()"
    participant handler as "Protocol Handler<br/>(gdb/telnet/tcl)"
    participant context as "command_context<br/>cmd_ctx"
    participant run_line as "command_run_line()"
    participant jim as "Jim_Eval_Named()"
    participant dispatch as "jim_command_dispatch()"
    participant exec as "jim_exec_command()"
    participant cmd_handler as "COMMAND_HANDLER<br/>(subsystem code)"
    
    client->>server: Send command string
    server->>server: select() detects readable fd
    server->>handler: service->input(connection)
    Note over handler: Protocol-specific parsing
    
    alt GDB Protocol
        handler->>handler: gdb_get_packet()
        handler->>handler: Parse GDB packet format
        handler->>context: Translate to OpenOCD command
    else Telnet/TCL
        handler->>handler: Read line-oriented input
    end
    
    handler->>run_line: command_run_line(ctx, line)
    run_line->>run_line: Setup command_context
    run_line->>jim: Jim_Eval_Named(interp, line)
    jim->>jim: Parse Tcl syntax
    jim->>jim: Lookup command in Jim_Cmd table
    jim->>dispatch: jim_command_dispatch(interp, argc, argv)
    
    dispatch->>dispatch: Check for subcommands
    dispatch->>dispatch: script_debug() - log command
    dispatch->>dispatch: current_command_context(interp)
    dispatch->>dispatch: command_can_run() - check mode
    dispatch->>exec: jim_exec_command(interp, ctx, c, argc, argv)
    
    exec->>exec: Allocate command_invocation
    exec->>exec: Parse arguments to words[]
    exec->>cmd_handler: c->handler(&cmd)
    Note over cmd_handler: Subsystem-specific logic<br/>Uses CMD_ARGC, CMD_ARGV macros
    
    cmd_handler-->>exec: Return ERROR_OK or error code
    exec->>exec: Handle command_print() output
    exec-->>jim: Return JIM_OK or JIM_ERR
    jim-->>run_line: Return Tcl result
    run_line->>context: command_output_text()
    run_line-->>handler: Return status
    handler->>handler: Format protocol response
    handler->>client: Send response
```

Key aspects of command dispatch:

**1. Command Mode Checking**

Commands have mode restrictions (CONFIG, EXEC, ANY) enforced by `command_can_run()` [src/helper/command.c:400-422]():
- CONFIG commands only work before `init` command.
- EXEC commands only work after `init` command.
- ANY commands work in both modes.

**2. Subcommand Handling**

`jim_command_dispatch()` checks for subcommands by concatenating command names with spaces and looking up in Jim Tcl [src/helper/command.c:837-852](). This enables hierarchical commands like `target create` or `flash banks`.

**3. Argument Handling**

The `command_invocation` structure provides:
- `CMD_ARGC` - Argument count [src/helper/command.h:156]().
- `CMD_ARGV` - String arguments [src/helper/command.h:161]().
- `CMD_JIMTCL_ARGV` - Raw Jim objects for Tcl variable access [src/helper/command.h:166]().
- `CMD_CTX` - Command context with mode and target info [src/helper/command.h:151]().

**4. Output Handling**

Commands use `command_print()` which buffers output in the `command_invocation` structure. After handler returns, output is:
- Set as Jim Tcl result string.
- Sent through `command_output_handler` to protocol handler.
- Formatted per protocol (GDB O-packets, Telnet lines, TCL responses).

Sources: [src/helper/command.c:497-551](), [src/helper/command.c:837-889](), [src/helper/command.c:424-495](), [src/server/gdb_server.c:554-565]()

## Logging and Debugging Infrastructure

The core architecture includes a logging system used throughout OpenOCD for diagnostics and user feedback. For details, see [Application Lifecycle and Command System](#2.1).

**Logging System Architecture**

```mermaid
graph TB
    subgraph "Log Producers"
        code["Subsystem Code"]
        log_macros["LOG_ERROR()<br/>LOG_WARNING()<br/>LOG_INFO()<br/>LOG_DEBUG()"]
    end
    
    subgraph "Log Core"
        log_printf["log_printf()<br/>src/helper/log.c"]
        debug_level["debug_level variable<br/>LOG_LVL_*"]
        log_output["log_output FILE*"]
    end
    
    subgraph "Log Consumers"
        log_callbacks["log_callback_fn<br/>callback list"]
        stderr_out["stderr/log file"]
        telnet_log["telnet_log_callback()"]
        gdb_log["gdb_log_callback()"]
    end
    
    code --> log_macros
    log_macros --> log_printf
    log_printf --> debug_level
    
    alt level <= debug_level
        log_printf --> log_output
        log_printf --> log_callbacks
        log_output --> stderr_out
        log_callbacks --> telnet_log
        log_callbacks --> gdb_log
    end
```

The logging system provides:

**1. Hierarchical Log Levels**

Defined in [src/helper/log.h:41-50]():
- `LOG_LVL_SILENT` (-3) - Suppress all output.
- `LOG_LVL_OUTPUT` (-2) - Raw output, no formatting.
- `LOG_LVL_USER` (-1) - User messages.
- `LOG_LVL_ERROR` (0) - Fatal errors.
- `LOG_LVL_WARNING` (1) - Non-fatal errors.
- `LOG_LVL_INFO` (2) - State information.
- `LOG_LVL_DEBUG` (3) - Debug statements.
- `LOG_LVL_DEBUG_IO` (4) - Verbose I/O trace.

**2. Log Macros**

Defined in [src/helper/log.h:130-195]() for each level and provide:
- Automatic file, line, function tracking.
- Format string with varargs.
- Target-specific variants (LOG_TARGET_ERROR, etc.).

**3. Callback Mechanism**

External code can register log callbacks with `log_add_callback()` [src/helper/log.c:309-332](). Used by:
- Telnet server to echo logs to connected clients [src/server/telnet_server.c:96-132]().
- GDB server to send logs as GDB console output [src/server/gdb_server.c:122-123]().
- Test harnesses to capture output.

**4. Output Redirection**

The `log_output` command redirects logs to files [src/helper/log.c:234-251](). Default output is stderr.

Sources: [src/helper/log.h:41-50](), [src/helper/log.c:90-143](), [src/helper/log.c:309-332]()

## Server Interfaces

OpenOCD provides several server interfaces for external tools. For details, see [Server Framework and Client Interfaces](#2.2).

### GDB Server

The GDB server implements the GDB remote protocol, allowing GDB to control target devices through OpenOCD. It handles protocol messages for breakpoints, memory access, register access, and target control.

Key features:
- **Multiple Connection Support** - Can handle multiple GDB connections.
- **Flash Programming** - Supports programming through GDB's load command [src/server/gdb_server.c:136]().
- **Memory Map** - Provides target memory map information to GDB [src/server/gdb_server.c:134]().
- **Thread Awareness** - Supports debugging of multi-threaded applications with RTOS awareness.

Sources: [src/server/gdb_server.c:125-176]()

### Telnet Server

The Telnet server provides an interactive command-line interface to OpenOCD. It allows for direct execution of OpenOCD commands.

Key features:
- **Command Execution** - Executes OpenOCD commands interactively.
- **Command History** - Supports command history navigation [src/server/telnet_server.c:134-208]().
- **Tab Completion** - Provides command completion.

Sources: [src/server/telnet_server.c]()

### Tcl Server

The Tcl server enables scripted control of OpenOCD. It provides a way for external scripts to execute OpenOCD commands.

Sources: [src/server/tcl_server.c]()

## Conclusion

OpenOCD's architecture is designed to be modular and extensible, with clear interfaces between subsystems. This design allows for the support of a wide range of debug adapters and target devices, making it a versatile tool for embedded development.

The core subsystems (Command, Server, JTAG/Adapter, Target, and Flash) work together to provide a complete debugging and programming solution, while the extension mechanisms allow for easy addition of new features and support for new hardware.

Sources: [src/openocd.c](main entry point), [src/jtag/jtag.h](JTAG interface definitions), [src/target/target.h](target interface definitions)

---

