<!-- source: DeepWiki mcp.deepwiki.com · repo RIOT-OS/RIOT · page 6 Application Development · fetched 2026-11-19 -->

# Application Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sys/net/gnrc/pktdump/gnrc_pktdump.c](sys/net/gnrc/pktdump/gnrc_pktdump.c)
- [tests/unittests/Makefile](tests/unittests/Makefile)

</details>



## Purpose and Scope

This document guides developers through creating applications on RIOT OS. It covers application structure, module selection, using RIOT's core services, and common development patterns. For detailed information about specific example applications and their implementation patterns, see [Example Applications](#6.1). For comprehensive testing methodology and framework usage, see [Unit Testing](#6.2).

This page focuses on:
- Application structure and entry points
- Module system and build integration
- Using RIOT's APIs and services
- Common application patterns
- Integration with RIOT's initialization system

For build system details including Makefiles and dependency resolution, see [Build System](#2). For networking specifics, see [Network Stack](#4).

---

## Application Structure Overview

```mermaid
graph TB
    subgraph "Application Files"
        MAIN["main.c<br/>(application entry point)"]
        APP_MAKEFILE["Makefile<br/>(module selection)"]
        APP_HEADERS["Application headers"]
    end
    
    subgraph "Build System Integration"
        MAKEFILE_INCLUDE["Makefile.include"]
        MODULE_DEPS["Makefile.dep files"]
        BOARD_CONFIG["Board configuration"]
    end
    
    subgraph "RIOT Core"
        AUTO_INIT["auto_init<br/>(system initialization)"]
        KERNEL_INIT["kernel_init"]
        MAIN_ENTRY["main() entry"]
    end
    
    subgraph "Runtime Components"
        THREADS["Application threads<br/>(thread_create)"]
        EVENT_LOOPS["Event loops<br/>(msg_receive)"]
        MODULES["Selected modules"]
    end
    
    APP_MAKEFILE --> MAKEFILE_INCLUDE
    APP_MAKEFILE --> MODULE_DEPS
    APP_MAKEFILE --> BOARD_CONFIG
    
    MAKEFILE_INCLUDE --> MODULES
    MODULE_DEPS --> MODULES
    
    KERNEL_INIT --> AUTO_INIT
    AUTO_INIT --> MAIN_ENTRY
    MAIN_ENTRY --> MAIN
    
    MAIN --> THREADS
    MAIN --> EVENT_LOOPS
    THREADS --> EVENT_LOOPS
    
    MODULES --> AUTO_INIT
    MODULES --> THREADS
```

**Sources:** [tests/unittests/Makefile:1-96](), [sys/net/gnrc/pktdump/gnrc_pktdump.c:1-207]()

Applications in RIOT consist of minimal source code paired with a Makefile that declares dependencies. The build system resolves modules, the kernel initializes the system, and the application's `main()` function executes after auto-initialization completes.

---

## Makefile Structure

Every RIOT application requires a Makefile that defines the application name, required modules, and includes the RIOT build system.

### Basic Makefile Template

| Component | Purpose | Example |
|-----------|---------|---------|
| `APPLICATION` | Application name | `APPLICATION = my_app` |
| `BOARD` | Target board (optional) | `BOARD ?= native` |
| `RIOTBASE` | Path to RIOT root | `RIOTBASE ?= $(CURDIR)/../..` |
| `USEMODULE` | Required modules | `USEMODULE += ztimer_msec` |
| `FEATURES_REQUIRED` | Required features | `FEATURES_REQUIRED += periph_gpio` |
| `FEATURES_OPTIONAL` | Optional features | `FEATURES_OPTIONAL += periph_adc` |
| `include` | RIOT build system | `include $(RIOTBASE)/Makefile.include` |

### Module Selection

The `USEMODULE` variable declares dependencies on RIOT modules. The build system automatically resolves transitive dependencies through `Makefile.dep` files.

```makefile
# Core modules
USEMODULE += ztimer_msec        # Millisecond timer
USEMODULE += shell              # Command shell
USEMODULE += ps                 # Process status command

# Network stack
USEMODULE += gnrc_netdev_default   # Default network device
USEMODULE += gnrc_ipv6_default     # IPv6 stack
USEMODULE += gnrc_icmpv6_echo      # ICMPv6 ping
```

**Sources:** [tests/unittests/Makefile:1-96]()

The unit test Makefile demonstrates advanced module selection patterns, including:
- Disabling auto-initialization: `DISABLE_MODULE += auto_init auto_init_%` [tests/unittests/Makefile:44]()
- Conditional module inclusion based on test requirements [tests/unittests/Makefile:8]()
- Feature blacklisting for incompatible configurations [tests/unittests/Makefile:48]()

---

## Application Entry Point and Threading

```mermaid
graph TB
    subgraph "System Boot Sequence"
        RESET["CPU Reset"]
        BOARD_INIT["board_init()"]
        CPU_INIT["cpu_init()"]
        KERNEL_INIT["kernel_init()"]
    end
    
    subgraph "Auto-Initialization"
        AUTO_INIT_MODULES["auto_init modules<br/>(priority ordered)"]
        AUTO_INIT_NETIF["auto_init_netif"]
        AUTO_INIT_SAUL["auto_init_saul"]
    end
    
    subgraph "Application Execution"
        MAIN_FUNC["main() function"]
        THREAD_CREATE["thread_create()"]
        MSG_INIT["msg_init_queue()"]
        EVENT_LOOP["Event loop"]
    end
    
    subgraph "Thread Event Loop Pattern"
        MSG_RECEIVE["msg_receive(&msg)"]
        SWITCH["switch(msg.type)"]
        HANDLER["Message handler"]
        REPLY["msg_reply() if needed"]
    end
    
    RESET --> BOARD_INIT
    BOARD_INIT --> CPU_INIT
    CPU_INIT --> KERNEL_INIT
    KERNEL_INIT --> AUTO_INIT_MODULES
    
    AUTO_INIT_MODULES --> AUTO_INIT_NETIF
    AUTO_INIT_MODULES --> AUTO_INIT_SAUL
    AUTO_INIT_NETIF --> MAIN_FUNC
    AUTO_INIT_SAUL --> MAIN_FUNC
    
    MAIN_FUNC --> THREAD_CREATE
    THREAD_CREATE --> MSG_INIT
    MSG_INIT --> EVENT_LOOP
    
    EVENT_LOOP --> MSG_RECEIVE
    MSG_RECEIVE --> SWITCH
    SWITCH --> HANDLER
    HANDLER --> REPLY
    REPLY --> MSG_RECEIVE
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:161-196]()

### The main() Function

The application's `main()` function executes as the main thread after auto-initialization completes. Typical responsibilities include:
- Creating application threads
- Initializing application-specific state
- Starting event loops or command shells
- Registering with network subsystems

### Thread Creation Pattern

Applications create threads using `thread_create()`:

```c
static char stack[THREAD_STACKSIZE_MAIN];
static msg_t msg_queue[MSG_QUEUE_SIZE];

kernel_pid_t pid = thread_create(
    stack,                    // Stack memory
    sizeof(stack),            // Stack size
    THREAD_PRIORITY_MAIN - 1, // Priority
    THREAD_CREATE_STACKTEST,  // Flags
    event_loop,               // Thread function
    NULL,                     // Argument
    "my_thread"               // Name
);
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:198-206]()

The `gnrc_pktdump_init()` function demonstrates the standard initialization pattern:
1. Check if thread already exists [sys/net/gnrc/pktdump/gnrc_pktdump.c:200]()
2. Create thread with dedicated stack [sys/net/gnrc/pktdump/gnrc_pktdump.c:201-203]()
3. Return thread PID [sys/net/gnrc/pktdump.c:205]()

---

## Event Loop Pattern

```mermaid
graph LR
    subgraph "Thread Initialization"
        THREAD_START["Thread starts"]
        MSG_INIT_Q["msg_init_queue()"]
        SETUP["Application setup"]
    end
    
    subgraph "Event Loop Core"
        MSG_RECV["msg_receive(&msg)"]
        TYPE_CHECK["Check msg.type"]
        NETAPI_RCV["GNRC_NETAPI_MSG_TYPE_RCV"]
        NETAPI_SND["GNRC_NETAPI_MSG_TYPE_SND"]
        NETAPI_GET["GNRC_NETAPI_MSG_TYPE_GET"]
        NETAPI_SET["GNRC_NETAPI_MSG_TYPE_SET"]
        CUSTOM["Custom message types"]
    end
    
    subgraph "Message Handling"
        PROCESS["Process message"]
        PKT_RELEASE["gnrc_pktbuf_release()"]
        MSG_REPLY["msg_reply()"]
    end
    
    THREAD_START --> MSG_INIT_Q
    MSG_INIT_Q --> SETUP
    SETUP --> MSG_RECV
    
    MSG_RECV --> TYPE_CHECK
    TYPE_CHECK --> NETAPI_RCV
    TYPE_CHECK --> NETAPI_SND
    TYPE_CHECK --> NETAPI_GET
    TYPE_CHECK --> NETAPI_SET
    TYPE_CHECK --> CUSTOM
    
    NETAPI_RCV --> PROCESS
    NETAPI_SND --> PROCESS
    NETAPI_GET --> MSG_REPLY
    NETAPI_SET --> MSG_REPLY
    CUSTOM --> PROCESS
    
    PROCESS --> PKT_RELEASE
    PKT_RELEASE --> MSG_RECV
    MSG_REPLY --> MSG_RECV
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:161-196]()

### Message Queue Initialization

Before receiving messages, threads must initialize a message queue:

```c
static msg_t msg_queue[MSG_QUEUE_SIZE];

msg_init_queue(msg_queue, MSG_QUEUE_SIZE);
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:167]()

### Message Reception and Dispatch

The standard event loop pattern blocks on `msg_receive()` and dispatches based on message type:

```c
while (1) {
    msg_receive(&msg);
    
    switch (msg.type) {
        case GNRC_NETAPI_MSG_TYPE_RCV:
            // Handle received packet
            handle_packet(msg.content.ptr);
            break;
        case GNRC_NETAPI_MSG_TYPE_GET:
        case GNRC_NETAPI_MSG_TYPE_SET:
            // Reply to configuration requests
            msg_reply(&msg, &reply);
            break;
        // ... other cases
    }
}
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:172-191]()

The pktdump example shows a complete GNRC network thread implementation:
- Initializes message queue [sys/net/gnrc/pktdump/gnrc_pktdump.c:167]()
- Prepares standard reply message [sys/net/gnrc/pktdump/gnrc_pktdump.c:169-170]()
- Handles network API messages [sys/net/gnrc/pktdump/gnrc_pktdump.c:175-187]()
- Replies to GET/SET requests [sys/net/gnrc/pktdump/gnrc_pktdump.c:186]()

---

## Using Core Services

### Threading and Scheduling

Applications interact with the RIOT kernel through threading APIs defined in `thread.h`:

| Function | Purpose |
|----------|---------|
| `thread_create()` | Create new thread |
| `thread_getpid()` | Get current thread PID |
| `thread_get()` | Get thread by PID |
| `thread_yield()` | Yield CPU to scheduler |
| `thread_sleep()` | Sleep current thread |

### Inter-Process Communication

RIOT provides multiple IPC mechanisms:

| Mechanism | Use Case | Header |
|-----------|----------|--------|
| `msg_t` | Basic message passing | `msg.h` |
| `mbox_t` | Mailboxes (queued messages) | `mbox.h` |
| `thread_flags_t` | Lightweight signaling | `thread_flags.h` |
| `event_queue_t` | Event-driven programming | `event.h` |

### Synchronization

For thread synchronization, RIOT provides standard primitives:

| Primitive | Header | Features |
|-----------|--------|----------|
| `mutex_t` | `mutex.h` | Basic mutual exclusion |
| `rmutex_t` | `rmutex.h` | Recursive mutexes |
| `condition_variable_t` | `condition_variable.h` | Condition variables |
| `semaphore_t` | `semaphore.h` | Counting semaphores |

### Timers

Applications use `ztimer` for timing operations:

```c
// One-shot timer
ztimer_sleep(ZTIMER_MSEC, 1000);  // Sleep 1 second

// Periodic timer
ztimer_t timer;
ztimer_set(ZTIMER_MSEC, &timer, 100);  // 100ms timer
```

Module selection: `USEMODULE += ztimer_msec` or `USEMODULE += ztimer_usec`

---

## Network Application Development

### GNRC Network Stack Integration

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application code"]
        SOCK_API["sock_udp_t / sock_tcp_t"]
        GCOAP["gcoap_req_send()"]
    end
    
    subgraph "GNRC Registration"
        NETREG_REGISTER["gnrc_netreg_register()"]
        NETREG_ENTRY["gnrc_netreg_entry_t"]
        DEMUX_CTX["Demultiplex context<br/>(port, protocol)"]
    end
    
    subgraph "Message Reception"
        GNRC_NETAPI_RCV["GNRC_NETAPI_MSG_TYPE_RCV"]
        PKT_SNIP["gnrc_pktsnip_t chain"]
        PKT_DATA["Packet data access"]
    end
    
    subgraph "Packet Processing"
        PKT_ITER["Iterate packet snips"]
        TYPE_CHECK["Check snip->type"]
        DATA_EXTRACT["Extract protocol data"]
        PKT_RELEASE["gnrc_pktbuf_release()"]
    end
    
    APP --> SOCK_API
    APP --> GCOAP
    APP --> NETREG_REGISTER
    
    NETREG_REGISTER --> NETREG_ENTRY
    NETREG_ENTRY --> DEMUX_CTX
    
    DEMUX_CTX --> GNRC_NETAPI_RCV
    GNRC_NETAPI_RCV --> PKT_SNIP
    
    PKT_SNIP --> PKT_ITER
    PKT_ITER --> TYPE_CHECK
    TYPE_CHECK --> DATA_EXTRACT
    DATA_EXTRACT --> PKT_DATA
    PKT_DATA --> PKT_RELEASE
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:49-159]()

### Protocol Registration

Network applications register with GNRC to receive packets using `gnrc_netreg_register()`. The registration specifies:
- Protocol type (UDP, TCP, ICMP, etc.)
- Demultiplex context (port number, etc.)
- Target thread PID

### Packet Processing

When packets arrive, they are delivered as `gnrc_pktsnip_t` chains. Each snip represents a protocol layer:

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:142-159]()

The pktdump implementation demonstrates packet chain traversal:
1. Iterate through packet snips [sys/net/gnrc/pktdump/gnrc_pktdump.c:148-155]()
2. Check each snip's type [sys/net/gnrc/pktdump/gnrc_pktdump.c:53]()
3. Process type-specific data [sys/net/gnrc/pktdump/gnrc_pktdump.c:54-134]()
4. Release packet when done [sys/net/gnrc/pktdump/gnrc_pktdump.c:158]()

### Packet Snip Types

The pktdump example handles various network types:

| Type | Constant | Module Required |
|------|----------|-----------------|
| Network interface | `GNRC_NETTYPE_NETIF` | `gnrc_netif_hdr` |
| 6LoWPAN | `GNRC_NETTYPE_SIXLOWPAN` | `gnrc_nettype_sixlowpan` |
| IPv6 | `GNRC_NETTYPE_IPV6` | `gnrc_nettype_ipv6` |
| ICMPv6 | `GNRC_NETTYPE_ICMPV6` | `gnrc_nettype_icmpv6` |
| TCP | `GNRC_NETTYPE_TCP` | `gnrc_nettype_tcp` |
| UDP | `GNRC_NETTYPE_UDP` | `gnrc_nettype_udp` |

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:54-125]()

---

## Auto-Initialization System

RIOT's auto-initialization system automatically initializes modules in priority order before `main()` executes. Applications control this through module selection.

### Disabling Auto-Initialization

Some applications need manual control over initialization:

```makefile
DISABLE_MODULE += auto_init auto_init_%
```

**Sources:** [tests/unittests/Makefile:44]()

The unit test framework disables auto-initialization to:
- Control test environment precisely
- Test individual modules in isolation
- Avoid interference from automatic setup

### Common Auto-Initialized Subsystems

| Subsystem | Module | Initializes |
|-----------|--------|-------------|
| Network interfaces | `auto_init_netif` | Network devices |
| SAUL sensors | `auto_init_saul` | Sensor/actuator registry |
| Storage | `auto_init_storage` | MTD devices, VFS |
| Security | `auto_init_security` | Crypto modules |

Applications include these by selecting the corresponding modules. Auto-initialization handles the setup automatically.

---

## Hardware Access Patterns

### Peripheral APIs

RIOT provides uniform APIs for peripherals across platforms:

```c
// GPIO
gpio_init(GPIO_PIN(0, 5), GPIO_OUT);
gpio_set(GPIO_PIN(0, 5));

// UART
uart_init(UART_DEV(0), 115200, uart_rx_cb, NULL);
uart_write(UART_DEV(0), data, len);

// SPI
spi_acquire(SPI_DEV(0), CS_PIN, SPI_MODE_0, SPI_CLK_1MHZ);
spi_transfer_bytes(SPI_DEV(0), CS_PIN, false, data, NULL, len);
spi_release(SPI_DEV(0));
```

Module selection: `FEATURES_REQUIRED += periph_gpio periph_uart periph_spi`

### SAUL (Sensor Actuator Uber Layer)

SAUL provides unified sensor/actuator access:

```c
saul_reg_t *dev = saul_reg_find_type(SAUL_SENSE_TEMP);
phydat_t data;
saul_reg_read(dev, &data);
```

Module selection: `USEMODULE += saul_default`

---

## Common Application Patterns

### Shell-Based Applications

Shell applications provide interactive command interfaces:

```makefile
USEMODULE += shell
USEMODULE += shell_cmds_default  # Standard commands (ps, reboot, etc.)
USEMODULE += gnrc_icmpv6_echo    # ping command
```

In code:
```c
#include "shell.h"

int main(void) {
    char line_buf[SHELL_DEFAULT_BUFSIZE];
    shell_run(NULL, line_buf, SHELL_DEFAULT_BUFSIZE);
    return 0;
}
```

### Network Service Applications

Network services create threads that register with GNRC:

1. Create service thread with event loop
2. Register for specific protocols/ports
3. Process incoming packets
4. Send responses through GNRC

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:198-206]()

### Periodic Sensor Applications

Sensor applications typically:
1. Initialize SAUL sensors (auto-init)
2. Create timer for periodic readings
3. Read sensor data
4. Process or transmit data

---

## Compilation and Build Configuration

### Feature Requirements

Applications declare required hardware features:

```makefile
FEATURES_REQUIRED += periph_gpio
FEATURES_REQUIRED += periph_i2c
FEATURES_OPTIONAL += periph_spi  # Optional, warns if unavailable
```

The build system validates features against board capabilities before compilation.

### Platform-Specific Code

Use conditional compilation for platform-specific code:

```c
#ifdef MODULE_PERIPH_ADC
    // ADC-specific code
#endif

#if IS_USED(MODULE_GNRC_IPV6)
    // IPv6-specific code
#endif
```

### Optimization and Debugging

| Makefile Variable | Purpose | Values |
|-------------------|---------|--------|
| `DEVELHELP` | Enable debugging features | `0` or `1` |
| `THREAD_STACKSIZE_MAIN` | Main thread stack size | Bytes (e.g., `THREAD_STACKSIZE_LARGE`) |
| `CFLAGS` | Additional compiler flags | `-DCONFIG_...` defines |

**Sources:** [tests/unittests/Makefile:1](), [tests/unittests/Makefile:63-64]()

The unit test Makefile demonstrates:
- Disabling debug features for production: `DEVELHELP ?= 0` [tests/unittests/Makefile:1]()
- Increasing stack size: `CFLAGS += -DTHREAD_STACKSIZE_MAIN=THREAD_STACKSIZE_LARGE` [tests/unittests/Makefile:63]()
- Enabling sanitizers on native: `CFLAGS += $(CFLAGS_ASAN)` [tests/unittests/Makefile:69]()

---

## Testing and Examples

### Unit Testing

RIOT provides a comprehensive unit testing framework based on embUnit. For details on writing and running unit tests, see [Unit Testing](#6.2).

Unit tests use special patterns:
- Disable auto-initialization for controlled environments [tests/unittests/Makefile:44]()
- Blacklist incompatible features [tests/unittests/Makefile:48]()
- Define test suites via `UNIT_TESTS` variable [tests/unittests/Makefile:15-26]()

### Example Applications

RIOT includes numerous example applications demonstrating best practices and common patterns. For comprehensive documentation of example structure and patterns, see [Example Applications](#6.1).

Examples serve as:
- Reference implementations
- Starting templates for new applications
- Integration tests for RIOT features
- Documentation through working code

---

## Build System Integration Details

### Module Discovery

The build system discovers application modules through:

```makefile
DIRS += $(MODULE_DIRS)  # Add module directories
BASELIBS += $(MODULES:%=%.module)  # Link module libraries
```

**Sources:** [tests/unittests/Makefile:54-58]()

### External Module Support

Applications can reference modules outside the RIOT tree:

```makefile
EXTERNAL_MODULE_DIRS += $(CURDIR)/my_modules
```

The unit test framework demonstrates external test discovery: [tests/unittests/Makefile:11]()

### Dependency Files

Modules declare dependencies in `Makefile.dep` files. The build system automatically includes transitive dependencies.

Custom dependencies for applications:
```makefile
ifneq (,$(filter my_module,$(USEMODULE)))
  USEMODULE += dependency1
  USEMODULE += dependency2
endif
```

---

## Configuration Management

### Compile-Time Configuration

Applications configure behavior through preprocessor defines:

```makefile
CFLAGS += -DCONFIG_MY_BUFFER_SIZE=256
CFLAGS += -DCONFIG_ENABLE_FEATURE=1
```

**Sources:** [tests/unittests/Makefile:63-64]()

### Kconfig Integration

RIOT supports Kconfig for configuration management:

```makefile
# Enable Kconfig
SHOULD_RUN_KCONFIG := 1

# Kconfig selections available in code as CONFIG_* defines
```

### Feature-Based Configuration

Use feature requirements for portable configuration:

```makefile
FEATURES_REQUIRED += periph_rtc  # Requires RTC
FEATURES_OPTIONAL += periph_adc  # Uses ADC if available
```

The build system automatically selects appropriate implementations based on available features.

---

## Advanced Patterns

### Custom Message Types

Applications define custom message types:

```c
#define MY_MSG_TYPE_SENSOR_DATA  (0x1234)
#define MY_MSG_TYPE_TIMER_EVENT  (0x1235)
```

Use values above `0x1000` to avoid conflicts with RIOT's internal types.

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:175-187]()

### Multi-Threading Coordination

Applications coordinate threads using:
- Message passing for data transfer
- Thread flags for signaling
- Mutexes for shared resource protection
- Event queues for asynchronous events

### Memory Management

Applications manage packet memory explicitly:

```c
gnrc_pktsnip_t *pkt = gnrc_pktbuf_add(...);
// Use packet
gnrc_pktbuf_release(pkt);  // Must release when done
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c:158]()

Failure to release packets causes memory leaks in the packet buffer.

---

## Platform Considerations

### Native Platform

The native platform runs RIOT applications on the host system:

```bash
make BOARD=native all term
```

Benefits:
- Fast development cycle
- GDB debugging support
- AddressSanitizer available [tests/unittests/Makefile:66-71]()
- No hardware required

### Embedded Platforms

Real hardware requires:
- Board selection: `BOARD=samr21-xpro`
- Toolchain configuration (automatic)
- Flash interface: `make flash`
- Serial terminal: `make term`

### Cross-Platform Code

Write portable applications by:
- Using RIOT's peripheral APIs instead of direct register access
- Testing feature availability with `IS_USED(MODULE_...)`
- Declaring features in Makefile, not assuming presence
- Using standard C without platform extensions

---

## Summary

RIOT application development follows these principles:

1. **Minimal Code, Maximum Configuration**: Applications are primarily Makefiles that select modules
2. **Event-Driven Architecture**: Threads use message queues and event loops
3. **Explicit Resource Management**: Applications must release packets and manage memory
4. **Auto-Initialization by Default**: System setup happens automatically unless disabled
5. **Feature-Based Portability**: Applications declare requirements, build system validates

For detailed examples and patterns, see [Example Applications](#6.1). For testing methodology, see [Unit Testing](#6.2). For build system details, see [Build System](#2).

---

