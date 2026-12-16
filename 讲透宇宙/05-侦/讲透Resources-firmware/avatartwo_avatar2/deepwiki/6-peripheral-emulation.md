<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 6 Peripheral Emulation · fetched 2026-11-16 -->

# Peripheral Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/peripherals/__init__.py](avatar2/peripherals/__init__.py)
- [avatar2/peripherals/avatar_peripheral.py](avatar2/peripherals/avatar_peripheral.py)
- [avatar2/peripherals/max32_usart.py](avatar2/peripherals/max32_usart.py)
- [avatar2/peripherals/nucleo_usart.py](avatar2/peripherals/nucleo_usart.py)
- [handbook/0x03_memory.md](handbook/0x03_memory.md)

</details>



Avatar² provides a flexible system for emulating peripherals directly within Python. This system allows users to define custom hardware behavior that can be integrated into the memory layout of any target. When a target performs a memory access to a range marked for emulation, the request is intercepted and dispatched to a Python-based peripheral object.

### System Overview

The peripheral emulation system is built around the `AvatarPeripheral` base class. It utilizes `intervaltree` structures to map specific register offsets to Python handler functions. This allows for fine-grained control over how different registers within a single peripheral address space behave.

The following diagram illustrates the relationship between the memory configuration and the peripheral implementation:

**Peripheral Emulation Architecture**
```mermaid
graph TD
    subgraph "Avatar² Orchestrator"
        A["Avatar Object"] -- "add_memory_range(..., emulate=Class)" --> B["MemoryRange"]
    end

    subgraph "Code Entity Space: avatar2.peripherals"
        B -- "instantiates" --> C["AvatarPeripheral"]
        C -- "contains" --> D["read_handler: IntervalTree"]
        C -- "contains" --> E["write_handler: IntervalTree"]
        
        F["Target Access"] -- "read_memory()" --> C
        C -- "lookup offset" --> D
        D -- "dispatch" --> G["User Defined Callback"]
    end
```
Sources: [avatar2/peripherals/avatar_peripheral.py:12-19](), [handbook/0x03_memory.md:81-93]()

### The AvatarPeripheral Base Class

`AvatarPeripheral` is the foundational class for all custom peripherals. It manages the address space allocated to the peripheral and provides the `read_memory` and `write_memory` dispatchers. These dispatchers calculate the relative offset from the peripheral's base address and query the internal `IntervalTree` to find the appropriate handler.

Key features include:
*   **Offset-based Dispatching**: Handlers are registered for specific byte ranges within the peripheral's memory.
*   **PC-Awareness**: The system can detect if handlers accept a `pc` (Program Counter) argument, allowing the peripheral to change behavior based on which instruction triggered the access.
*   **Shutdown Hooks**: Peripherals can implement a `shutdown()` method to clean up resources (like sockets or file handles) when the simulation ends.

For details, see [AvatarPeripheral Base Class](#6.1).

Sources: [avatar2/peripherals/avatar_peripheral.py:12-41](), [avatar2/peripherals/avatar_peripheral.py:69-94]()

### Built-in Peripherals and Integration

Avatar² includes several pre-implemented peripherals that serve as both utility components and examples for developers. These include serial controllers (USART) and timers (TIM).

| Peripheral Class | Target Hardware | Features |
|---|---|---|
| `NucleoUSART` | STM32 Nucleo | Socket-based I/O, status/data register logic |
| `Max32UART` | Maxim MAX32600 | FIFO emulation, configuration registers |
| `NucleoTIM` | STM32 Timer | Basic NOP (No-Operation) handlers for compatibility |

Beyond internal Python peripherals, Avatar² integrates with `avatar-pyperipheral` for QEMU. This allows QEMU to load these Python classes directly into its address space, providing high-performance emulation without the overhead of the Remote Memory Protocol for every access.

For details, see [Built-in Peripherals & PyPeripheral Integration](#6.2).

**Peripheral Class Hierarchy**
```mermaid
graph BT
    subgraph "avatar2.peripherals"
        direction BT
        B["NucleoUSART"] --> A["AvatarPeripheral"]
        C["NucleoRTC"] --> A["AvatarPeripheral"]
        D["NucleoTIM"] --> A["AvatarPeripheral"]
        E["Max32UART"] --> A["AvatarPeripheral"]
        
        B -- "mixins" --> F["threading.Thread"]
        E -- "mixins" --> F
    end
```
Sources: [avatar2/peripherals/nucleo_usart.py:11-33](), [avatar2/peripherals/max32_usart.py:26-26]()

### Usage in Memory Layout

To use a peripheral, it must be passed to the `emulate` keyword during memory range definition. The Avatar orchestrator then ensures that the selected target(s) route accesses in that range to the Python object.

```python
# Example of attaching a custom peripheral
from avatar2.peripherals import NucleoUSART

# Define the peripheral at 0x40004400 with size 0x100
avatar.add_memory_range(0x40004400, 0x100, name='usart',
                        emulate=NucleoUSART,
                        nucleo_usart_port=1234)
```

Sources: [handbook/0x03_memory.md:126-128](), [avatar2/peripherals/nucleo_usart.py:62-65]()

---

