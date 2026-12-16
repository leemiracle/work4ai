<!-- source: DeepWiki mcp.deepwiki.com · repo RIOT-OS/RIOT · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.dep](Makefile.dep)
- [core/Kconfig](core/Kconfig)
- [core/cond.c](core/cond.c)
- [core/include/mbox.h](core/include/mbox.h)
- [core/include/msg.h](core/include/msg.h)
- [core/include/mutex.h](core/include/mutex.h)
- [core/include/sched.h](core/include/sched.h)
- [core/include/thread.h](core/include/thread.h)
- [core/include/thread_flags.h](core/include/thread_flags.h)
- [core/lib/include/priority_queue.h](core/lib/include/priority_queue.h)
- [core/lib/priority_queue.c](core/lib/priority_queue.c)
- [core/mbox.c](core/mbox.c)
- [core/msg.c](core/msg.c)
- [core/mutex.c](core/mutex.c)
- [core/sched.c](core/sched.c)
- [core/thread.c](core/thread.c)
- [core/thread_flags.c](core/thread_flags.c)
- [cpu/native/include/sched.h](cpu/native/include/sched.h)
- [cpu/native/include/util/valgrind.h](cpu/native/include/util/valgrind.h)
- [drivers/Kconfig](drivers/Kconfig)
- [drivers/Makefile.dep](drivers/Makefile.dep)
- [drivers/saul/init_devs/auto_init_saul_adc.c](drivers/saul/init_devs/auto_init_saul_adc.c)
- [drivers/saul/init_devs/auto_init_saul_gpio.c](drivers/saul/init_devs/auto_init_saul_gpio.c)
- [drivers/saul/init_devs/auto_init_saul_nrf_temperature.c](drivers/saul/init_devs/auto_init_saul_nrf_temperature.c)
- [drivers/saul/init_devs/init.c](drivers/saul/init_devs/init.c)
- [makefiles/arch/native.inc.mk](makefiles/arch/native.inc.mk)
- [makefiles/deprecated_modules.inc.mk](makefiles/deprecated_modules.inc.mk)
- [makefiles/pseudomodules.inc.mk](makefiles/pseudomodules.inc.mk)
- [pkg/nimble/netif/Makefile](pkg/nimble/netif/Makefile)
- [pkg/nimble/netif/include/nimble_netif.h](pkg/nimble/netif/include/nimble_netif.h)
- [pkg/nimble/netif/include/nimble_netif_conn.h](pkg/nimble/netif/include/nimble_netif_conn.h)
- [pkg/nimble/netif/nimble_netif.c](pkg/nimble/netif/nimble_netif.c)
- [pkg/nimble/netif/nimble_netif_conn.c](pkg/nimble/netif/nimble_netif_conn.c)
- [sys/Makefile](sys/Makefile)
- [sys/Makefile.dep](sys/Makefile.dep)
- [sys/Makefile.include](sys/Makefile.include)
- [sys/auto_init/auto_init.c](sys/auto_init/auto_init.c)
- [sys/cpp11-compat/condition_variable.cpp](sys/cpp11-compat/condition_variable.cpp)
- [sys/cpp11-compat/include/riot/chrono.hpp](sys/cpp11-compat/include/riot/chrono.hpp)
- [sys/cpp11-compat/include/riot/condition_variable.hpp](sys/cpp11-compat/include/riot/condition_variable.hpp)
- [sys/cpp11-compat/include/riot/detail/thread_util.hpp](sys/cpp11-compat/include/riot/detail/thread_util.hpp)
- [sys/cpp11-compat/include/riot/mutex.hpp](sys/cpp11-compat/include/riot/mutex.hpp)
- [sys/cpp11-compat/include/riot/thread.hpp](sys/cpp11-compat/include/riot/thread.hpp)
- [sys/cpp11-compat/thread.cpp](sys/cpp11-compat/thread.cpp)
- [sys/include/net/gnrc.h](sys/include/net/gnrc.h)
- [sys/include/net/gnrc/icmpv6.h](sys/include/net/gnrc/icmpv6.h)
- [sys/include/net/gnrc/icmpv6/echo.h](sys/include/net/gnrc/icmpv6/echo.h)
- [sys/include/net/gnrc/ipv6/hdr.h](sys/include/net/gnrc/ipv6/hdr.h)
- [sys/include/net/gnrc/netapi.h](sys/include/net/gnrc/netapi.h)
- [sys/include/net/gnrc/netapi/notify.h](sys/include/net/gnrc/netapi/notify.h)
- [sys/include/net/gnrc/netreg.h](sys/include/net/gnrc/netreg.h)
- [sys/include/net/gnrc/nettype.h](sys/include/net/gnrc/nettype.h)
- [sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h](sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h)
- [sys/include/schedstatistics.h](sys/include/schedstatistics.h)
- [sys/net/gnrc/Makefile](sys/net/gnrc/Makefile)
- [sys/net/gnrc/Makefile.dep](sys/net/gnrc/Makefile.dep)
- [sys/net/gnrc/netapi/Makefile](sys/net/gnrc/netapi/Makefile)
- [sys/net/gnrc/netapi/gnrc_netapi.c](sys/net/gnrc/netapi/gnrc_netapi.c)
- [sys/net/gnrc/netapi/notify/Makefile](sys/net/gnrc/netapi/notify/Makefile)
- [sys/net/gnrc/netapi/notify/gnrc_netapi_notify.c](sys/net/gnrc/netapi/notify/gnrc_netapi_notify.c)
- [sys/net/gnrc/netreg/gnrc_netreg.c](sys/net/gnrc/netreg/gnrc_netreg.c)
- [sys/net/gnrc/network_layer/icmpv6/echo/gnrc_icmpv6_echo.c](sys/net/gnrc/network_layer/icmpv6/echo/gnrc_icmpv6_echo.c)
- [sys/net/gnrc/network_layer/ipv6/hdr/gnrc_ipv6_hdr.c](sys/net/gnrc/network_layer/ipv6/hdr/gnrc_ipv6_hdr.c)
- [sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_quic.c](sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_quic.c)
- [sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_reno.c](sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_reno.c)
- [sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_sfr.c](sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_sfr.c)
- [sys/posix/include/arpa/inet.h](sys/posix/include/arpa/inet.h)
- [sys/posix/include/netinet/in.h](sys/posix/include/netinet/in.h)
- [sys/posix/include/sys/bytes.h](sys/posix/include/sys/bytes.h)
- [sys/posix/include/sys/socket.h](sys/posix/include/sys/socket.h)
- [sys/posix/sockets/Makefile](sys/posix/sockets/Makefile)
- [sys/posix/sockets/doc.txt](sys/posix/sockets/doc.txt)
- [sys/posix/sockets/posix_sockets.c](sys/posix/sockets/posix_sockets.c)
- [sys/ps/ps.c](sys/ps/ps.c)
- [sys/schedstatistics/Makefile](sys/schedstatistics/Makefile)
- [sys/schedstatistics/schedstatistics.c](sys/schedstatistics/schedstatistics.c)
- [sys/shell/Makefile.dep](sys/shell/Makefile.dep)
- [sys/shell/cmds/coreclk.c](sys/shell/cmds/coreclk.c)
- [sys/shell/cmds/iw.c](sys/shell/cmds/iw.c)
- [sys/shell/cmds/openthread.c](sys/shell/cmds/openthread.c)
- [sys/shell/cmds/udp.c](sys/shell/cmds/udp.c)
- [sys/shell/cmds/udp.doc.md](sys/shell/cmds/udp.doc.md)
- [sys/shell/cmds/vfs.c](sys/shell/cmds/vfs.c)
- [sys/ztimer64/ztimer64.c](sys/ztimer64/ztimer64.c)

</details>



This document provides a high-level introduction to RIOT OS, explaining its purpose, architecture, and core components. RIOT is an open-source, real-time operating system designed for Internet of Things (IoT) devices with a focus on resource-constrained microcontrollers.

## What is RIOT OS?

RIOT OS is a microcontroller operating system that emphasizes:

- **Energy efficiency**: Optimized for battery-powered IoT devices
- **Real-time capabilities**: Deterministic behavior with low latency
- **Small memory footprint**: Functions on devices with limited RAM/ROM
- **Modularity**: Components can be included or excluded as needed
- **Uniform API**: Consistent interfaces regardless of underlying hardware
- **Partial POSIX compliance**: For easier application development

RIOT supports a wide range of hardware platforms, from 8-bit to 32-bit microcontrollers, and runs on 200+ boards based on various architectures including AVR, MSP430, ESP8266, ESP32, RISC-V, ARM7, and ARM Cortex-M.

Sources: [README.md:38-53](), [doc/doxygen/riot.doxyfile:46-47]()

## System Architecture

RIOT OS is structured in a modular, layered architecture that separates application logic from system services, networking, and hardware abstraction. This design enables efficient resource usage on constrained devices while maintaining flexibility.

### High-Level Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        APP[Applications & Examples]
        SHELL[Shell Commands]
        TESTS[Unit Tests]
    end
    
    subgraph "High-Level Network Services"
        GCOAP[gcoap]
        NANOCOAP[nanocoap]
        CORD_EP[cord_ep]
        EMCUTE[emcute - MQTT-SN]
    end
    
    subgraph "GNRC Network Stack"
        GNRC_UDP[gnrc_udp]
        GNRC_TCP[gnrc_tcp]
        GNRC_IPV6[gnrc_ipv6]
        GNRC_ICMPV6[gnrc_icmpv6]
        GNRC_SIXLOWPAN[gnrc_sixlowpan]
        GNRC_NETIF[gnrc_netif]
        GNRC_NIB[gnrc_ipv6_nib]
        GNRC_NETAPI[gnrc_netapi]
        GNRC_NETREG[gnrc_netreg]
        GNRC_PKTBUF[gnrc_pktbuf]
    end
    
    subgraph "Core OS Services"
        SCHED[sched - Scheduler]
        THREAD[thread - Thread Management]
        MSG[msg - IPC]
        MUTEX[mutex]
        ZTIMER[ztimer]
    end
    
    subgraph "Hardware Abstraction Layer"
        PERIPH[periph drivers - GPIO, UART, SPI, I2C]
        NETDEV[netdev - Network Device Interface]
        DRIVERS[Radio & Network Drivers]
    end
    
    subgraph "Build Infrastructure"
        MAKEFILE_INC[Makefile.include]
        MAKEFILE_DEP[Makefile.dep]
        AUTO_INIT[auto_init]
    end
    
    APP --> GCOAP
    APP --> SHELL
    APP --> GNRC_UDP
    
    GCOAP --> NANOCOAP
    GCOAP --> GNRC_UDP
    CORD_EP --> GCOAP
    
    GNRC_UDP --> GNRC_IPV6
    GNRC_TCP --> GNRC_IPV6
    GNRC_ICMPV6 --> GNRC_IPV6
    GNRC_IPV6 --> GNRC_SIXLOWPAN
    GNRC_IPV6 -.uses.-> GNRC_NIB
    GNRC_SIXLOWPAN --> GNRC_NETIF
    
    GNRC_UDP -.uses.-> GNRC_NETAPI
    GNRC_IPV6 -.uses.-> GNRC_NETAPI
    GNRC_NETAPI -.uses.-> GNRC_NETREG
    GNRC_NETAPI -.uses.-> GNRC_PKTBUF
    
    GNRC_NETIF --> NETDEV
    NETDEV --> DRIVERS
    
    GNRC_NETAPI --> MSG
    MSG --> SCHED
    MUTEX --> SCHED
    THREAD --> SCHED
    
    DRIVERS --> PERIPH
    
    MAKEFILE_INC -.builds.-> APP
    MAKEFILE_DEP -.resolves.-> GNRC_IPV6
    AUTO_INIT -.initializes.-> GNRC_NETIF
    AUTO_INIT -.initializes.-> ZTIMER
    
    style GNRC_IPV6 fill:#e1f5ff
    style SCHED fill:#ffe1f5
    style MAKEFILE_INC fill:#fff4e1
```

Sources: [Makefile.dep:1-140](), [sys/Makefile.dep:1-130](), [sys/auto_init/auto_init.c:1-359](), [sys/net/gnrc/Makefile.dep:1-60]()

## Core OS Components

### Thread Management and Scheduling

RIOT uses a preemptive, priority-based scheduler with fixed priority levels. The core threading system consists of tightly integrated components for thread management, scheduling, and synchronization.

**Thread Management Architecture**

```mermaid
graph TB
    subgraph "Thread Control"
        thread_create[thread_create]
        thread_t[thread_t - TCB]
        thread_getpid[thread_getpid]
        thread_yield[thread_yield]
        thread_sleep[thread_sleep]
        thread_wakeup[thread_wakeup]
    end
    
    subgraph "Scheduler Core"
        sched_run[sched_run]
        sched_set_status[sched_set_status]
        sched_switch[sched_switch]
        sched_runqueues[sched_runqueues - Priority Queues]
        runqueue_bitcache[runqueue_bitcache]
        sched_active_thread[sched_active_thread]
        sched_threads[sched_threads - Thread Table]
    end
    
    subgraph "Thread States"
        STATUS_STOPPED[STATUS_STOPPED]
        STATUS_SLEEPING[STATUS_SLEEPING]
        STATUS_MUTEX_BLOCKED[STATUS_MUTEX_BLOCKED]
        STATUS_RECEIVE_BLOCKED[STATUS_RECEIVE_BLOCKED]
        STATUS_SEND_BLOCKED[STATUS_SEND_BLOCKED]
        STATUS_PENDING[STATUS_PENDING]
        STATUS_RUNNING[STATUS_RUNNING]
    end
    
    subgraph "IPC & Synchronization"
        msg_send[msg_send]
        msg_receive[msg_receive]
        mutex_lock[mutex_lock]
        mutex_unlock[mutex_unlock]
        thread_flags_set[thread_flags_set]
    end
    
    thread_create --> thread_t
    thread_create --> sched_set_status
    thread_t --> sched_threads
    
    thread_yield --> sched_run
    thread_sleep --> sched_set_status
    thread_wakeup --> sched_set_status
    
    sched_set_status --> sched_runqueues
    sched_set_status --> runqueue_bitcache
    sched_run --> sched_runqueues
    sched_run --> runqueue_bitcache
    sched_run --> sched_active_thread
    
    sched_set_status --> STATUS_PENDING
    sched_set_status --> STATUS_RUNNING
    sched_set_status --> STATUS_SLEEPING
    sched_set_status --> STATUS_STOPPED
    
    msg_send --> STATUS_SEND_BLOCKED
    msg_receive --> STATUS_RECEIVE_BLOCKED
    mutex_lock --> STATUS_MUTEX_BLOCKED
    
    msg_receive --> sched_set_status
    msg_send --> sched_set_status
    mutex_lock --> sched_set_status
    mutex_unlock --> sched_set_status
```

**Key Components:**

- **`thread_t` (TCB)**: Thread Control Block storing stack pointer, status, priority, PID, message queue, and synchronization state ([core/include/thread.h:167-208]())
- **`sched_threads[]`**: Global thread table indexed by PID ([core/sched.c:57]())
- **`sched_runqueues[]`**: Per-priority circular lists of runnable threads ([core/sched.c:76]())
- **`runqueue_bitcache`**: Bitmap for O(1) priority queue selection ([core/sched.c:77]())
- **`sched_run()`**: Core scheduler function that selects the next thread ([core/sched.c:144-222]())
- **`sched_set_status()`**: Changes thread state and updates runqueues ([core/sched.c:262-276]())

The scheduler implements **fixed-priority preemptive scheduling**: lower numerical priority values have higher scheduling priority, and threads run until they yield or are preempted by higher-priority threads.

Sources: [core/sched.c:1-375](), [core/thread.c:1-411](), [core/include/thread.h:1-500](), [core/include/sched.h:1-350]()

### Messaging System (IPC)

RIOT's Inter-Process Communication is built on a message-passing model where threads communicate by sending `msg_t` structures containing a sender PID, message type, and content (32-bit value or pointer).

**Message Passing Architecture**

```mermaid
graph TB
    subgraph "Message API"
        msg_send[msg_send - Blocking Send]
        msg_try_send[msg_try_send - Non-blocking Send]
        msg_receive[msg_receive - Blocking Receive]
        msg_try_receive[msg_try_receive - Non-blocking]
        msg_send_receive[msg_send_receive - RPC]
        msg_reply[msg_reply - Reply to RPC]
        msg_send_int[msg_send_int - From ISR]
    end
    
    subgraph "Message Structure"
        msg_t[msg_t]
        sender_pid[sender_pid]
        type[type - Message Type]
        content[content - value/ptr]
    end
    
    subgraph "Message Queue"
        msg_array[msg_array - Ring Buffer]
        msg_queue[msg_queue - cib_t]
        msg_init_queue[msg_init_queue]
        msg_waiters[msg_waiters - Blocked Senders]
    end
    
    subgraph "Thread States"
        STATUS_RECEIVE_BLOCKED[STATUS_RECEIVE_BLOCKED]
        STATUS_SEND_BLOCKED[STATUS_SEND_BLOCKED]
        STATUS_REPLY_BLOCKED[STATUS_REPLY_BLOCKED]
    end
    
    msg_send --> msg_t
    msg_receive --> msg_t
    msg_send_receive --> msg_t
    msg_send_receive --> msg_reply
    
    msg_t --> sender_pid
    msg_t --> type
    msg_t --> content
    
    msg_init_queue --> msg_array
    msg_init_queue --> msg_queue
    
    msg_send -.queues.-> msg_array
    msg_send -.waits on.-> msg_waiters
    msg_receive -.dequeues.-> msg_array
    msg_receive -.wakes.-> msg_waiters
    
    msg_receive --> STATUS_RECEIVE_BLOCKED
    msg_send --> STATUS_SEND_BLOCKED
    msg_send_receive --> STATUS_REPLY_BLOCKED
```

**Key Components:**

- **`msg_t`**: Message structure with `sender_pid`, `type`, and `content` union ([core/include/msg.h:300-315]())
- **`msg_send()`**: Blocking send that waits if receiver is not ready ([core/msg.c:63-72]())
- **`msg_receive()`**: Blocking receive that waits for message ([core/msg.c:346-349]())
- **`msg_send_receive()`**: Send and block waiting for reply ([core/msg.c:272-286]())
- **`msg_array[]` and `msg_queue`**: Per-thread ring buffer for asynchronous message queueing ([core/include/thread.h:189-193]())
- **`msg_waiters`**: List of threads blocked on sending to this thread ([core/include/thread.h:186-188]())

The message queue (initialized via `msg_init_queue()`) enables asynchronous message delivery. When a message cannot be delivered immediately (receiver not blocked), it is queued in the receiver's `msg_array[]` if space is available.

Sources: [core/msg.c:1-555](), [core/include/msg.h:1-400](), [core/include/thread.h:180-193]()

### Synchronization Primitives

RIOT provides synchronization primitives with priority inheritance support to prevent priority inversion in real-time systems.

**Synchronization Components**

```mermaid
graph LR
    subgraph "Mutex"
        mutex_t[mutex_t]
        mutex_lock[mutex_lock]
        mutex_trylock[mutex_trylock]
        mutex_unlock[mutex_unlock]
        mutex_queue[queue - Blocked Threads]
        mutex_owner[owner - Current Owner PID]
    end
    
    subgraph "Thread Flags"
        thread_flags_t[thread_flags_t]
        thread_flags_set[thread_flags_set]
        thread_flags_wait_any[thread_flags_wait_any]
        thread_flags_wait_all[thread_flags_wait_all]
        THREAD_FLAG_MSG_WAITING[THREAD_FLAG_MSG_WAITING]
    end
    
    subgraph "Priority Inheritance"
        sched_change_priority[sched_change_priority]
        owner_original_priority[owner_original_priority]
    end
    
    mutex_lock --> mutex_t
    mutex_lock --> mutex_queue
    mutex_lock -.sets.-> mutex_owner
    mutex_unlock --> mutex_queue
    mutex_unlock -.restores.-> owner_original_priority
    
    mutex_lock --> sched_change_priority
    mutex_unlock --> sched_change_priority
    
    thread_flags_set --> thread_flags_t
    thread_flags_wait_any --> STATUS_FLAG_BLOCKED_ANY
    thread_flags_wait_all --> STATUS_FLAG_BLOCKED_ALL
    
    msg_send -.sets.-> THREAD_FLAG_MSG_WAITING
```

**Key Components:**

- **`mutex_t`**: Mutex structure with wait queue and owner tracking ([core/include/mutex.h:36-74]())
- **`mutex_lock()`**: Blocking mutex acquisition with priority inheritance ([core/mutex.c:95-133]())
- **Priority Inheritance**: Temporarily elevates owner's priority to prevent inversion ([core/mutex.c:76-85]())
- **`thread_flags_t`**: 16-bit bitmask for lightweight signaling ([core/include/thread_flags.h:1-150]())
- **`thread_flags_set()`**: Set flags and wake waiting threads ([core/thread_flags.c:1-150]())

When `MODULE_CORE_MUTEX_PRIORITY_INHERITANCE` is enabled, `mutex_lock()` elevates the mutex owner's priority to match the highest-priority waiting thread, preventing priority inversion.

Thread flags provide a lightweight alternative to messages for simple signaling, particularly useful for ISR-to-thread communication.

Sources: [core/mutex.c:1-300](), [core/include/mutex.h:1-350](), [core/thread_flags.c:1-150](), [core/include/thread_flags.h:1-150]()

## Build System

RIOT's build system is based on GNU Make with sophisticated module dependency resolution and feature validation. The build process is driven by a hierarchy of Makefiles that resolve dependencies, validate hardware features, and configure compilation.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Input"
        APP_MAKEFILE[Application Makefile]
        USEMODULE[USEMODULE - Requested Modules]
        BOARD[BOARD - Target Board]
    end
    
    subgraph "Core Build Files"
        MAKEFILE_INCLUDE[Makefile.include - Main Orchestrator]
        MAKEFILE_DEP[Makefile.dep - Dependencies]
        MAKEFILE_BOARD[Board Makefile.dep]
        MAKEFILE_CPU[CPU Makefile.dep]
        MAKEFILE_SYS[sys/Makefile.dep]
        MAKEFILE_DRIVERS[drivers/Makefile.dep]
    end
    
    subgraph "Module Types"
        MODULES[MODULES - Real Modules]
        PSEUDOMODULES[PSEUDOMODULES - Virtual Modules]
        DEFAULT_MODULE[DEFAULT_MODULE - Auto-included]
        FEATURES_REQUIRED[FEATURES_REQUIRED]
        FEATURES_OPTIONAL[FEATURES_OPTIONAL]
    end
    
    subgraph "Resolution"
        DEP_RESOLUTION[Dependency Resolution Loop]
        FEATURE_CHECK[Feature Validation]
        MODULE_CONFLICT[Conflict Detection]
    end
    
    subgraph "Output"
        USEMODULE_FINAL[Final USEMODULE List]
        CFLAGS[CFLAGS with -DMODULE_*]
        DIRS[DIRS - Directories to Build]
        ELFFILE[ELFFILE - Compiled Binary]
    end
    
    APP_MAKEFILE --> USEMODULE
    APP_MAKEFILE --> BOARD
    
    USEMODULE --> MAKEFILE_INCLUDE
    BOARD --> MAKEFILE_INCLUDE
    
    MAKEFILE_INCLUDE --> MAKEFILE_DEP
    MAKEFILE_DEP --> MAKEFILE_BOARD
    MAKEFILE_DEP --> MAKEFILE_CPU
    MAKEFILE_DEP --> MAKEFILE_SYS
    MAKEFILE_DEP --> MAKEFILE_DRIVERS
    
    MAKEFILE_DEP --> DEP_RESOLUTION
    DEP_RESOLUTION --> PSEUDOMODULES
    DEP_RESOLUTION --> DEFAULT_MODULE
    DEP_RESOLUTION --> FEATURES_REQUIRED
    
    DEP_RESOLUTION --> FEATURE_CHECK
    FEATURE_CHECK --> MODULE_CONFLICT
    
    DEP_RESOLUTION --> USEMODULE_FINAL
    USEMODULE_FINAL --> CFLAGS
    USEMODULE_FINAL --> DIRS
    DIRS --> ELFFILE
```

**Key Components:**

- **`Makefile.include`**: Main build orchestrator that includes all sub-makefiles
- **`Makefile.dep`**: Root dependency file that includes board, CPU, and subsystem dependencies ([Makefile.dep:1-140]())
- **`sys/Makefile.dep`**: System module dependencies ([sys/Makefile.dep:1-734]())
- **`drivers/Makefile.dep`**: Driver module dependencies ([drivers/Makefile.dep:1-342]())
- **`makefiles/pseudomodules.inc.mk`**: Defines virtual modules that don't have compilation units ([makefiles/pseudomodules.inc.mk:1-638]())

**Module Types:**

1. **Regular Modules**: Directories with code (e.g., `gnrc_ipv6`, `ztimer`)
2. **Pseudomodules**: Flags that trigger conditional compilation (e.g., `ipv6`, `cpp`)
3. **Default Modules**: Auto-included unless explicitly disabled (e.g., `auto_init`)

**Dependency Resolution:**

The build system iteratively resolves dependencies. For example:
```makefile
ifneq (,$(filter gnrc_ipv6_default,$(USEMODULE)))
  USEMODULE += gnrc_ipv6_nib_6ln
  USEMODULE += gnrc_sixlowpan
  USEMODULE += gnrc_sixlowpan_frag
  USEMODULE += gnrc_sixlowpan_iphc
endif
```

This pattern appears throughout `Makefile.dep` files, automatically pulling in required dependencies when a module is selected.

Sources: [Makefile.dep:1-140](), [sys/Makefile.dep:1-734](), [drivers/Makefile.dep:1-342](), [makefiles/pseudomodules.inc.mk:1-638](), [sys/Makefile:1-246]()

### Auto-Initialization System

RIOT's auto-initialization system automatically initializes modules during boot using a priority-ordered sequence. This eliminates manual initialization code in applications.

**Auto-Init Architecture**

```mermaid
graph LR
    subgraph "Auto-Init Core"
        auto_init[auto_init function]
        auto_init_xfa[auto_init_xfa - XFA Array]
        AUTO_INIT[AUTO_INIT Macro]
    end
    
    subgraph "Priority-Ordered Initialization"
        ZTIMER[ztimer_init - Priority 50]
        RANDOM[auto_init_random - Priority 100]
        GNRC_PKTBUF[gnrc_pktbuf_init - Priority 200]
        GNRC_NETIF[gnrc_netif_init_devs - Priority 300]
        GNRC_IPV6[gnrc_ipv6_init - Priority 310]
        GNRC_UDP[gnrc_udp_init - Priority 320]
        GCOAP[gcoap_init - Priority 500]
        SAUL[saul_init_devs - Priority 600]
    end
    
    subgraph "Module-Specific Init"
        saul_init_devs_impl[saul_init_devs - Sensors/Actuators]
        auto_init_gpio[auto_init_gpio]
        auto_init_adc[auto_init_adc]
        auto_init_pwm[auto_init_pwm]
    end
    
    auto_init --> auto_init_xfa
    AUTO_INIT -.registers.-> auto_init_xfa
    
    auto_init_xfa --> ZTIMER
    ZTIMER --> RANDOM
    RANDOM --> GNRC_PKTBUF
    GNRC_PKTBUF --> GNRC_NETIF
    GNRC_NETIF --> GNRC_IPV6
    GNRC_IPV6 --> GNRC_UDP
    GNRC_UDP --> GCOAP
    GCOAP --> SAUL
    
    SAUL --> saul_init_devs_impl
    saul_init_devs_impl --> auto_init_gpio
    saul_init_devs_impl --> auto_init_adc
    saul_init_devs_impl --> auto_init_pwm
```

**Key Components:**

- **`auto_init()`**: Main initialization function that iterates through registered init functions ([sys/auto_init/auto_init.c:353-358]())
- **`AUTO_INIT()` macro**: Registers initialization functions with priorities ([sys/auto_init/auto_init.c:45-46]())
- **XFA (Cross-File Array)**: Linker mechanism to collect init functions from different compilation units
- **Priority ordering**: Lower numbers execute first (e.g., timers before network stack)

**Example Initialization Sequence:**

1. `ztimer_init()` - Initialize timing subsystem ([sys/auto_init/auto_init.c:45-46]())
2. `gnrc_pktbuf_init()` - Initialize packet buffer ([sys/auto_init/auto_init.c:99-101]())
3. `gnrc_netif_init_devs()` - Initialize network interfaces ([sys/auto_init/auto_init.c:229-232]())
4. `gnrc_ipv6_init()` - Start IPv6 thread ([sys/auto_init/auto_init.c:113-116]())
5. `saul_init_devs()` - Initialize sensors/actuators ([sys/auto_init/auto_init.c:255-258]())

Modules can disable auto-init by checking `CONFIG_*_NO_AUTO_INIT` flags. For example, gCoAP checks `CONFIG_GCOAP_NO_AUTO_INIT` ([sys/auto_init/auto_init.c:158]()).

Sources: [sys/auto_init/auto_init.c:1-359](), [drivers/saul/init_devs/init.c:1-500]()

## Network Stack (GNRC)

RIOT's primary network stack is **GNRC** (Generic Network Stack), a modular IPv6-focused implementation designed for constrained devices. GNRC uses a message-passing architecture where protocol layers are separate threads communicating via the `gnrc_netapi`.

**GNRC Stack Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        gcoap[gcoap - CoAP Client/Server]
        nanocoap[nanocoap - Minimal CoAP]
        sock_udp[sock_udp - Socket API]
        sock_tcp[sock_tcp - TCP Socket API]
    end
    
    subgraph "Transport Layer"
        gnrc_udp[gnrc_udp Thread]
        gnrc_tcp[gnrc_tcp Thread]
        gnrc_icmpv6[gnrc_icmpv6 Thread]
    end
    
    subgraph "Network Layer"
        gnrc_ipv6[gnrc_ipv6 Thread]
        gnrc_ipv6_nib[gnrc_ipv6_nib - Neighbor Info Base]
        gnrc_ipv6_hdr[gnrc_ipv6_hdr - Header Building]
    end
    
    subgraph "Adaptation Layer"
        gnrc_sixlowpan[gnrc_sixlowpan - 6LoWPAN]
        gnrc_sixlowpan_frag[Fragmentation/Reassembly]
        gnrc_sixlowpan_iphc[IPHC Compression]
    end
    
    subgraph "Link Layer"
        gnrc_netif[gnrc_netif - Network Interface]
        netdev_t[netdev_t - Device Abstraction]
    end
    
    subgraph "Cross-Cutting"
        gnrc_netapi[gnrc_netapi - Message Dispatch]
        gnrc_netreg[gnrc_netreg - Protocol Registry]
        gnrc_pktbuf[gnrc_pktbuf - Packet Buffer]
        gnrc_pkt[gnrc_pkt - Packet Snip Chain]
    end
    
    gcoap --> sock_udp
    sock_udp --> gnrc_udp
    sock_tcp --> gnrc_tcp
    
    gnrc_udp -.msg.-> gnrc_netapi
    gnrc_tcp -.msg.-> gnrc_netapi
    gnrc_icmpv6 -.msg.-> gnrc_netapi
    
    gnrc_netapi --> gnrc_netreg
    gnrc_netreg -.dispatches to.-> gnrc_ipv6
    
    gnrc_ipv6 --> gnrc_ipv6_hdr
    gnrc_ipv6 -.queries.-> gnrc_ipv6_nib
    gnrc_ipv6 --> gnrc_sixlowpan
    
    gnrc_sixlowpan --> gnrc_sixlowpan_iphc
    gnrc_sixlowpan --> gnrc_sixlowpan_frag
    gnrc_sixlowpan --> gnrc_netif
    
    gnrc_netif --> netdev_t
    
    gnrc_netapi -.uses.-> gnrc_pktbuf
    gnrc_pktbuf --> gnrc_pkt
```

**Key Components:**

- **`gnrc_netapi`**: Message-based inter-layer communication API ([sys/net/gnrc/netapi/gnrc_netapi.c:1-200]())
- **`gnrc_netreg`**: Protocol demultiplexing registry mapping types to thread PIDs ([sys/net/gnrc/netreg/gnrc_netreg.c:1-250]())
- **`gnrc_pktbuf`**: Shared packet buffer with reference counting for zero-copy ([sys/net/gnrc/pktbuf]())
- **`gnrc_pkt`**: Linked list of packet "snips" representing protocol headers ([sys/net/gnrc/pkt]())
- **`gnrc_ipv6_nib`**: Neighbor Information Base for NDP, SLAAC, routing ([sys/net/gnrc/network_layer/ipv6/nib]())
- **`gnrc_netif`**: Network interface abstraction managing device state ([sys/net/gnrc/netif]())

Each protocol layer typically runs as a separate thread. Messages are dispatched via `gnrc_netapi` using `gnrc_netreg` for protocol multiplexing. The `gnrc_pktbuf` enables efficient zero-copy packet processing through reference counting.

**Module Dependencies:**

The GNRC stack uses automatic dependency resolution. For example, enabling `gnrc_ipv6_default` automatically pulls in `gnrc_ipv6`, `gnrc_icmpv6`, `gnrc_ipv6_nib`, and related modules ([sys/net/gnrc/Makefile.dep:146-174]()).

Sources: [sys/net/gnrc/Makefile.dep:1-400](), [sys/net/gnrc/Makefile:1-100](), [sys/net/gnrc/netapi/gnrc_netapi.c:1-200](), [sys/net/gnrc/netreg/gnrc_netreg.c:1-250](), [sys/include/net/gnrc/nettype.h:1-200]()

## Hardware Abstraction Layer (HAL)

The Hardware Abstraction Layer provides a uniform interface to hardware peripherals and devices:

- **Board Support Packages**: Configuration for specific hardware boards
- **CPU Support**: Drivers and configuration for different microcontrollers
- **Peripheral Drivers**: Abstractions for hardware interfaces like UART, SPI, I2C, etc.
- **Network Device Drivers**: Support for radio transceivers and network interfaces

The HAL makes it possible to write portable applications that can run on different hardware platforms with minimal changes.

Sources: [drivers/Makefile.dep:1-50](), [sys/Makefile:1-30]()

## Summary

RIOT OS is a comprehensive operating system for resource-constrained IoT devices. Its modular design, real-time capabilities, and support for a wide range of hardware platforms make it a versatile choice for IoT development. The system's architecture with clear separation between layers provides both flexibility and performance, while its build system simplifies the configuration and compilation process for different application needs.

For more detailed information about specific subsystems, please refer to the relevant wiki pages:
- For build system details, see [Build System](#2)
- For core OS architecture details, see [Core OS Architecture](#3)
- For network stack details, see [Network Stack](#4)
- For hardware support details, see [Hardware Support](#5)

---

