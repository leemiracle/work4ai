<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 7 QAPI, QMP, and Monitor · fetched 2026-11-24 -->

# QAPI, QMP, and Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/monitor/block-hmp-cmds.c](block/monitor/block-hmp-cmds.c)
- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [hmp-commands-info.hx](hmp-commands-info.hx)
- [include/block/block-hmp-cmds.h](include/block/block-hmp-cmds.h)
- [include/monitor/hmp.h](include/monitor/hmp.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/monitor/qmp-helpers.h](include/monitor/qmp-helpers.h)
- [include/qemu/id.h](include/qemu/id.h)
- [include/qemu/readline.h](include/qemu/readline.h)
- [monitor/hmp-cmds.c](monitor/hmp-cmds.c)
- [monitor/hmp.c](monitor/hmp.c)
- [monitor/monitor-internal.h](monitor/monitor-internal.h)
- [monitor/monitor.c](monitor/monitor.c)
- [monitor/qmp-cmds-control.c](monitor/qmp-cmds-control.c)
- [monitor/qmp-cmds.c](monitor/qmp-cmds.c)
- [monitor/qmp.c](monitor/qmp.c)
- [monitor/trace-events](monitor/trace-events)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/pragma.json](qapi/pragma.json)
- [qapi/replay.json](qapi/replay.json)
- [qapi/stats.json](qapi/stats.json)
- [qapi/transaction.json](qapi/transaction.json)
- [qapi/yank.json](qapi/yank.json)
- [qom/qom-qobject.c](qom/qom-qobject.c)
- [replay/replay-input.c](replay/replay-input.c)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [stubs/monitor-core.c](stubs/monitor-core.c)
- [stubs/qdev.c](stubs/qdev.c)
- [stubs/qtest.c](stubs/qtest.c)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [ui/ui-hmp-cmds.c](ui/ui-hmp-cmds.c)
- [ui/ui-qmp-cmds.c](ui/ui-qmp-cmds.c)
- [util/id.c](util/id.c)
- [util/readline.c](util/readline.c)

</details>



This section provides a high-level overview of the QEMU API (QAPI) framework, the JSON-based QEMU Monitor Protocol (QMP), and the Human Monitor Interface (HMP). These systems form the primary management and control plane for the emulator, allowing users and external tools to inspect and modify the state of the guest and the emulator itself.

## Architecture Overview

QEMU's management stack is built on a tiered architecture that separates the machine-readable interface (QMP) from the human-readable interface (HMP), both of which are grounded in a formal schema (QAPI).

### Natural Language to Code Entity Mapping

| System Name | Code Entity / File | Role |
|:---|:---|:---|
| **QAPI Schema** | `*.json` (e.g., `qapi/machine.json`) | Formal definition of types, commands, and events. |
| **QAPI Generator** | `scripts/qapi/` | Python scripts that translate JSON schema to C code. |
| **QMP Server** | `monitor/qmp.c` | Handles JSON-RPC style communication over sockets. |
| **HMP Implementation** | `monitor/hmp.c`, `monitor/hmp-cmds.c` | Human-friendly wrapper around QMP commands. |
| **Monitor Core** | `monitor/monitor.c` | Common infrastructure for both QMP and HMP. |

The following diagram illustrates the flow from a developer-defined schema to the runtime execution of a command.

**QAPI Command Execution Flow**
```mermaid
graph TD
    subgraph "Build Time (Code Generation)"
        Schema["QAPI JSON Schema"] --> Parser["scripts/qapi/parser.py"]
        Parser --> Gen["scripts/qapi/commands.py"]
        Gen --> Marshal["Generated: qmp_marshal_...()"]
    end

    subgraph "Run Time (Monitor Execution)"
        Client["External Client (JSON)"] --> QMP["monitor/qmp.c"]
        User["Human User (Text)"] --> HMP["monitor/hmp-cmds.c"]
        HMP --> QMP_Impl["qmp_...() C Implementation"]
        QMP --> Dispatch["qapi/qmp-dispatch.c"]
        Dispatch --> Marshal
        Marshal --> QMP_Impl
    end
```
Sources: [docs/devel/qapi-code-gen.rst:13-29](), [scripts/qapi/commands.py:1-20](), [monitor/qmp-cmds.c:192-210]()

## QAPI Schema and Code Generation

The QAPI framework is the foundation of the QEMU management layer. It uses a JSON-based schema language to define data types, commands, and asynchronous events. A set of Python scripts processes this schema to generate C structures, visitors for serialization, and dispatching logic.

*   **Schema Language**: Supports basic types (`int`, `str`, `bool`), complex structs, enums, and unions [docs/devel/qapi-code-gen.rst:31-46]().
*   **Code Generator**: The scripts in `scripts/qapi/` generate C headers and implementation files (e.g., `qapi-types.h`, `qapi-visit.h`) [scripts/qapi/schema.py:72-115]().
*   **Introspection**: Allows clients to query the supported features and commands of the running QEMU instance via a generated data structure [scripts/qapi/introspect.py:172-182]().

For details on schema syntax and the generation process, see **[QAPI Schema and Code Generation (#7.1)]**.

## QMP Server and HMP Monitor

QEMU provides two primary monitor interfaces for interacting with the engine at runtime.

### QEMU Monitor Protocol (QMP)
QMP is a JSON-based protocol used for automated control of QEMU. It is the interface used by management tools like `libvirt`.
*   **Transport**: Typically runs over Unix sockets or TCP, managed by the `Chardev` layer [include/monitor/monitor.h:22-25]().
*   **Command Dispatch**: QMP commands are registered in `qmp_commands` and dispatched via generated marshal functions [monitor/qmp-cmds.c:192-205]().

### Human Monitor Interface (HMP)
HMP is a text-based interface intended for direct human use.
*   **Implementation**: Most HMP commands are simple wrappers that call their corresponding QMP C implementation [monitor/hmp-cmds.c:85-89]().
*   **Readline**: Supports command history and tab completion via the `readline` utility [util/readline.c:1-20](), [monitor/hmp-cmds.c:231-249]().

**Monitor Entity Relationship**
```mermaid
classDiagram
    class Monitor {
        +Chardev chr
        +bool is_qmp
        +monitor_flush()
    }
    class MonitorHMP {
        +ReadLineState rs
        +handle_hmp_command()
    }
    class MonitorQMP {
        +QmpCommandList commands
        +handle_qmp_command()
    }
    Monitor <|-- MonitorHMP
    Monitor <|-- MonitorQMP
    MonitorHMP ..> QMP_Commands : "Wraps"
```
Sources: [include/monitor/monitor.h:9-25](), [monitor/monitor-internal.h:1-30](), [monitor/hmp-cmds.c:61-70]()

For details on monitor initialization and command implementation, see **[QMP Server and HMP Monitor (#7.2)]**.

## Monitor Core Infrastructure

The `monitor/` directory contains the core logic shared between QMP and HMP:
*   **Initialization**: `monitor_init_globals()` sets up the initial monitor state [monitor/monitor.c:1-50]().
*   **I/O Handling**: Manages buffers and output formatting through functions like `monitor_printf()` [include/monitor/monitor.h:34-39]().
*   **FD Passing**: Mechanisms for passing file descriptors from the host process to QEMU via the monitor [monitor/hmp-cmds.c:171-188]().

Sources: [monitor/monitor.c:1-100](), [include/monitor/monitor.h:1-65](), [monitor/hmp-cmds.c:1-100](), [scripts/qapi/schema.py:1-100](), [docs/devel/qapi-code-gen.rst:1-100]()

---

