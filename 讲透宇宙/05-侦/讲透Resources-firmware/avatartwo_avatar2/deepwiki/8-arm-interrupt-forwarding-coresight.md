<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 8 ARM Interrupt Forwarding & CoreSight · fetched 2026-11-16 -->

# ARM Interrupt Forwarding & CoreSight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)

</details>



The ARM Interrupt Forwarding subsystem is a specialized component of Avatar² designed to synchronize the interrupt state between a hardware target (typically an ARMv7-M microcontroller) and an emulator (typically QEMU). This allows for high-fidelity "hybrid" execution where peripheral interrupts triggered on real hardware can be transparently injected into the emulated environment.

The system relies on two primary mechanisms: **CoreSight** for hardware-side event detection and **POSIX Message Queues** for low-latency Inter-Process Communication (IPC) with QEMU.

### System Architecture Overview

The following diagram illustrates the relationship between the hardware target, the Avatar² orchestrator, and the QEMU emulator.

**Interrupt Forwarding Control Flow**
```mermaid
graph TD
    subgraph "Hardware Target (ARMv7-M)"
        HW_CPU["CPU Core"]
        CS["CoreSight (DWT/ITM/TPIU)"]
        STUB["Monitor Stub (IVT Hijack)"]
    end

    subgraph "Avatar² Orchestrator"
        PLUGIN["armv7m_interrupts Plugin"]
        CSP["CoreSightProtocol"]
        AV7MP["ARMV7MInterruptProtocol"]
    end

    subgraph "Emulator (QEMU)"
        Q_CORE["QEMU V7M Core"]
        Q_MON["QMP Monitor"]
        Q_IPC["QEMU IPC Bridge"]
    end

    HW_CPU -- "Triggers IRQ" --> CS
    CS -- "Trace Stream" --> CSP
    STUB -- "Breakpoint Hit" --> CSP
    CSP -- "RemoteInterruptEnterMessage" --> PLUGIN
    PLUGIN -- "inject_interrupt()" --> AV7MP
    AV7MP -- "POSIX MQ" --> Q_IPC
    Q_IPC -- "NVIC Injection" --> Q_CORE
    Q_MON -- "Enable Command" --> Q_IPC
```
**Sources:** [avatar2/plugins/arm/armv7m_interrupts.py:41-53](), [avatar2/protocols/coresight.py:148-190](), [avatar2/protocols/armv7m_interrupt.py:110-123]()

---

### Hardware Tracing via CoreSight

The `CoreSightProtocol` manages the hardware-side of interrupt detection. It primarily interacts with an `OpenOCDTarget` to configure the ARM CoreSight components (DWT, ITM, and TPIU) or to inject a monitor stub for more reliable event trapping.

Key features include:
*   **Vector Table Manipulation**: Reading and writing the Vector Table Offset Register (`SCB_VTOR`) [avatar2/protocols/coresight.py:102-113]().
*   **Interrupt Injection**: Using the Software Trigger Interrupt Register (`SCB_STIR`) to trigger interrupts on the hardware [avatar2/protocols/coresight.py:83-86]().
*   **Monitor Stub**: A small assembly loop injected into the target's RAM. By hijacking the Interrupt Vector Table (IVT), Avatar² can redirect interrupts to this stub, which then triggers a breakpoint that Avatar² catches to identify the firing IRQ [avatar2/protocols/coresight.py:194-205]().

For a deep dive into bitstream parsing and stub assembly, see **[CoreSight Protocol & Hardware Tracing (#8.1)]**.

**Sources:** [avatar2/protocols/coresight.py:55-78](), [avatar2/protocols/coresight.py:148-190]()

---

### QEMU IPC Bridge

The `ARMV7MInterruptProtocol` facilitates communication with a modified QEMU instance. It uses POSIX message queues to pass structured notifications about interrupt entry and exit events.

*   **Message Structures**: Uses `V7MRemoteInterruptNotification` to communicate IRQ numbers and operation types (ENTER/EXIT) [avatar2/protocols/armv7m_interrupt.py:19-25]().
*   **QMP Integration**: Enables forwarding by sending the `avatar-armv7m-enable-irq` command to the QEMU monitor [avatar2/protocols/armv7m_interrupt.py:116-123]().
*   **Synchronization**: Handles the "magic" PC values used by ARMv7-M for exception return to ensure the emulator and hardware stay in sync during context switches [avatar2/protocols/armv7m_interrupt.py:43-52]().

For details on the message queue implementation and QEMU commands, see **[ARMV7MInterruptProtocol & QEMU IPC Bridge (#8.2)]**.

**Sources:** [avatar2/protocols/armv7m_interrupt.py:36-52](), [avatar2/protocols/armv7m_interrupt.py:166-172]()

---

### The Interrupt Forwarding Plugin

The `armv7m_interrupts` plugin acts as the glue logic. It extends `Avatar` and `Target` objects with the methods necessary to orchestrate the forwarding process.

| Function | Description |
| --- | --- |
| `enable_interrupt_forwarding` | Main entry point to setup source and destination targets for IRQ redirection [avatar2/plugins/arm/armv7m_interrupts.py:61-62](). |
| `forward_interrupt` | Callback that catches hardware breakpoints (from the monitor stub) and triggers injection into the destination [avatar2/plugins/arm/armv7m_interrupts.py:41-53](). |
| `_handle_remote_interrupt_exit_message` | Ensures that when the emulator finishes an ISR, the hardware is also notified or updated [avatar2/plugins/arm/armv7m_interrupts.py:135-153](). |

**Code Entity Mapping**
```mermaid
classDiagram
    class Avatar {
        +enable_interrupt_forwarding()
    }
    class armv7m_interrupts_plugin {
        +forward_interrupt(message)
        +_handle_remote_interrupt_enter_message()
    }
    class CoreSightProtocol {
        +inject_monitor_stub()
        +inject_interrupt(irq_num)
    }
    class ARMV7MInterruptProtocol {
        +inject_interrupt(irq_num)
        +send_interrupt_exit_response()
    }

    Avatar --> armv7m_interrupts_plugin : loads
    armv7m_interrupts_plugin --> CoreSightProtocol : manages HW source
    armv7m_interrupts_plugin --> ARMV7MInterruptProtocol : manages QEMU sink
```
**Sources:** [avatar2/plugins/arm/armv7m_interrupts.py:19-39](), [avatar2/plugins/arm/armv7m_interrupts.py:174-185]()

---

### Child Pages
*   **[CoreSight Protocol & Hardware Tracing](#8.1)**: Details on DWT/ITM configuration and the Monitor Stub assembly.
*   **[ARMV7MInterruptProtocol & QEMU IPC Bridge](#8.2)**: Details on POSIX message queues and QEMU-specific monitor commands.

---

