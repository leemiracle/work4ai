<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 2 Firmware Core Architecture · fetched 2026-11-16 -->

# Firmware Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [src/CanBus/CanBus.cpp](src/CanBus/CanBus.cpp)
- [src/config/FreeRTOSConfig.h](src/config/FreeRTOSConfig.h)
- [src/config/FreeRTOSFATConfig.h](src/config/FreeRTOSFATConfig.h)
- [src/config/sd_config.c](src/config/sd_config.c)
- [src/main.cpp](src/main.cpp)
- [src/sd_card/sd_card.cpp](src/sd_card/sd_card.cpp)
- [src/sd_card/sd_card.hpp](src/sd_card/sd_card.hpp)

</details>



The firmware core architecture establishes the runtime environment for PiCCANTE on RP2040 and RP2350 microcontrollers. It integrates FreeRTOS for multi-tasking, hardware-accelerated CAN bus communication via `can2040`, USB device stacks via TinyUSB, and various peripheral and protocol layers. 

As a parent page, this section offers a high-level overview of the firmware's foundational layers. Detailed technical specifications are maintained in the respective child pages:
- [Startup & Task Scheduling](#2.1) — `main()`, task creation, `FreeRTOSConfig.h`, priorities, idle handling, and multicore considerations.
- [CAN Bus Subsystem](#2.2) — `can2040`/PIO driver integration, queues, ISRs, frame structures, enabling/disabling, bitrates, and the MITM bridge.
- [Output Streams & Logging](#2.3) — `base_sink`/stream abstraction, USB CDC sink, UART sink, buffered sink, logger levels, format (`fmt`), and hex utilities.
- [Power Management & LED](#2.4) — Idle timeout, dormant sleep, watchdog, wake-on-CAN, and LED modes.
- [Storage, Settings & Stats](#2.5) — LittleFS driver and flash regions, settings persistence files, system/CAN/WiFi settings structs, and stats collection (heap, CPU, ADC, tasks).

---

## High-Level System Architecture

The firmware is structured around specialized FreeRTOS tasks communicating via thread-safe queues, task notifications, and direct hardware integrations. The diagram below illustrates how CAN frames flow from the hardware PIO engines through the receive pipeline into protocol translation layers, user shells, and interfaces.

```mermaid
graph TD
    subgraph "Hardware Layer"
        CAN_HW["CAN Transceiver / Pins"] --> PIO["RP2040 PIO / can2040"]
    end

    subgraph "FreeRTOS Tasks & Core Architecture"
        PIO --> ISR["can2040_cb_can (ISR)"]
        ISR --> RX_QUEUE["can_queues[bus].rx"]
        RX_QUEUE --> CAN_RX_TASK["can_recieveTask\n[src/main.cpp]"]
        
        CAN_RX_TASK --> MITM["piccante::can::mitm::bridge::handle()"]
        CAN_RX_TASK --> ELM["piccante::elm327::emu()"]
        CAN_RX_TASK --> GVRET["gvret_handler->comm_can_frame()"]
        CAN_RX_TASK --> SLCAN["slcan_handler[bus]->comm_can_frame()"]
        
        USB_DEVICE["usbDeviceTask\n[src/main.cpp]"] --> TUD["tud_task() / TinyUSB"]
        MAIN_TASK["main_interface_task\n[src/main.cpp]"] --> SHELL["piccante::sys::shell::handler"]
        MAIN_TASK --> GVRET_PROC["gvret_handler->process_byte()"]
    end

    subgraph "Output & Interfaces"
        GVRET --> OUSTREAM["piccante::out::stream"]
        SHELL --> OUSTREAM
        OUSTREAM --> SINK_MUX["sink_mux / usb_cdc_stream"]
    end

    Sources: ["src/main.cpp:73-202()", "src/CanBus/CanBus.cpp:120-152()"]
```

---

## Boot Sequence and Main Loop

Upon device reset, control enters `main()` in `src/main.cpp`. The initialization sequence prepares fundamental hardware layers, mounts internal storage, and spawns the FreeRTOS scheduler:

1. **UART & Logging**: Initializes diagnostic output via `piccante::uart::sink0.init()` and sets log levels (`src/main.cpp:206-210()`).
2. **Filesystem**: Mounts the LittleFS storage partition (`piccante::fs::init()`, `src/main.cpp:213()`).
3. **Task & Peripheral Launch**: Spawns FreeRTOS tasks responsible for USB management (`usbDeviceTask`), CAN frame processing (`can_recieveTask`), and user command interfaces (`main_interface_task`).
4. **Scheduler Start**: Hands control over to `vTaskStartScheduler()`.

Sources: [`src/main.cpp:205-218()`]

---

## FreeRTOS Task Layout

PiCCANTE runs several concurrent tasks managed by the FreeRTOS kernel configured in `src/config/FreeRTOSConfig.h`. The system task layout is summarized below:

| Task Name / Function | Role & Description | Coded Entity / Source |
| :--- | :--- | :--- |
| **USB Device Task** | Drives TinyUSB stack polls (`tud_task()`) for USB CDC and control requests. | `usbDeviceTask` (`src/main.cpp:73-90()`) |
| **CAN Receive Task** | Polls CAN receive queues, routes frames to the MITM bridge, ELM327 emulator, GVRET, and SLCAN handlers. | `can_recieveTask` (`src/main.cpp:93-129()`) |
| **Main Interface Task** | Processes incoming bytes from USB CDC / Telnet streams, driving both GVRET binary protocols and the interactive shell CLI. | `main_interface_task` (`src/main.cpp:132-202()`) |
| **Timer Task** | FreeRTOS daemon task processing software timers. | Managed by FreeRTOS kernel (`src/config/FreeRTOSConfig.h:109-112()`) |

```mermaid
classDiagram
    class MainApp {
        +int main()
        -usbDeviceTask()
        -can_recieveTask()
        -main_interface_task()
    }
    class CanBusDriver {
        +can2040_cb_can()
        +receive()
        +send()
    }
    class ProtocolHandlers {
        +gvret::handler
        +slcan::handler
        +elm327::emulator
    }
    class SystemShell {
        +sys::shell::handler
    }

    MainApp --> CanBusDriver : "Polls queues via can_recieveTask"
    MainApp --> ProtocolHandlers : "Dispatches frames"
    MainApp --> SystemShell : "Feeds unhandled bytes"
    CanBusDriver --> ProtocolHandlers : "Data Flow"

    Sources: ["src/main.cpp:73-202()", "src/CanBus/CanBus.cpp:120-152()"]
```

For detailed scheduling configurations, priority definitions, tickless idle behavior, and SMP multicore allocations, see [Startup & Task Scheduling](#2.1).

Sources: [`src/main.cpp:73-202()`, `src/config/FreeRTOSConfig.h:43-135()`]

---

## Data Flow: CAN to Protocol Handlers

The path of a CAN frame from physical bus wiring to application protocols follows a low-latency, interrupt-driven pipeline:

1. **Interrupt Capture**: The `can2040` PIO IRQ handler (`can2040_pio_irq_handler`) fires on frame reception.
2. **ISR Dispatch**: `can2040_cb_can` converts the raw hardware message into a internal `piccante::can::frame` struct and posts it to the respective bus RX queue using `xQueueSendFromISR` (`src/CanBus/CanBus.cpp:120-145()`).
3. **Receive Worker**: `can_recieveTask` awakens on queue data or task notifications, pulling frames from all active buses (`src/main.cpp:93-120()`).
4. **Routing**:
   - **MITM Bridge**: Evaluates if the frame should be modified or bridged to another bus (`piccante::can::mitm::bridge::handle`, `src/main.cpp:107()`).
   - **ELM327 Emulator**: If configured as the active OBD bus, passes the frame for PID matching and ISO-TP reassembly (`src/main.cpp:112-114()`).
   - **GVRET & SLCAN**: Feeds the frame into GVRET and SLCAN protocol handlers for transmission over USB or network sockets (`src/main.cpp:116-117()`).

For detailed implementation of the CAN driver, PIO state machine allocation, bitrates, and filtering, see [CAN Bus Subsystem](#2.2).

Sources: [`src/main.cpp:93-129()`, `src/CanBus/CanBus.cpp:120-152()`]

---

