# Page: Overview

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.base](Makefile.base)
- [Makefile.features](Makefile.features)
- [Makefile.include](Makefile.include)
- [dist/Makefile](dist/Makefile)
- [dist/testbed-support/Makefile.iotlab](dist/testbed-support/Makefile.iotlab)
- [dist/testbed-support/README.iotlab.md](dist/testbed-support/README.iotlab.md)
- [dist/tools/buildsystem_sanity_check/check.sh](dist/tools/buildsystem_sanity_check/check.sh)
- [dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py](dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py)
- [examples/basic/hello-world/README.md](examples/basic/hello-world/README.md)
- [makefiles/application.inc.mk](makefiles/application.inc.mk)
- [makefiles/arch/avr8.inc.mk](makefiles/arch/avr8.inc.mk)
- [makefiles/boards.inc.mk](makefiles/boards.inc.mk)
- [makefiles/cargo-settings.inc.mk](makefiles/cargo-settings.inc.mk)
- [makefiles/cargo-targets.inc.mk](makefiles/cargo-targets.inc.mk)
- [makefiles/cflags.inc.mk](makefiles/cflags.inc.mk)
- [makefiles/color.inc.mk](makefiles/color.inc.mk)
- [makefiles/docker.inc.mk](makefiles/docker.inc.mk)
- [makefiles/info-global.inc.mk](makefiles/info-global.inc.mk)
- [makefiles/info.inc.mk](makefiles/info.inc.mk)
- [makefiles/scan-build.inc.mk](makefiles/scan-build.inc.mk)
- [makefiles/toolchain/afl.inc.mk](makefiles/toolchain/afl.inc.mk)
- [makefiles/toolchain/gnu.inc.mk](makefiles/toolchain/gnu.inc.mk)
- [makefiles/toolchain/llvm.inc.mk](makefiles/toolchain/llvm.inc.mk)
- [makefiles/tools/gdb.inc.mk](makefiles/tools/gdb.inc.mk)
- [makefiles/tools/riotgen.inc.mk](makefiles/tools/riotgen.inc.mk)
- [makefiles/utils/ansi.mk](makefiles/utils/ansi.mk)
- [makefiles/utils/ansi_special.mk](makefiles/utils/ansi_special.mk)
- [makefiles/vars.inc.mk](makefiles/vars.inc.mk)
- [sys/rust_riotmodules/Cargo.toml](sys/rust_riotmodules/Cargo.toml)
- [sys/rust_riotmodules/src/lib.rs](sys/rust_riotmodules/src/lib.rs)

</details>



## Purpose and Scope

RIOT's build system is a sophisticated GNU Make-based infrastructure that handles cross-compilation for embedded targets, dependency resolution, module management, and toolchain abstraction. This document provides a high-level overview of the build system architecture, configuration, and build flow.

For detailed information about specific subsystems:
- For Makefile structure and orchestration, see [Makefile Infrastructure](#2.1)
- For module definitions and dependency resolution, see [Module and Dependency System](#2.2)
- For board and CPU configuration mechanisms, see [Board and CPU Support](#2.3)
- For documentation generation and CI integration, see [Documentation and CI](#2.4)

For core OS components that are built by this system, see [Core OS Architecture](#3). For hardware platform support, see [Hardware Support](#5).

---

## Build System Architecture

The build system follows a multi-stage pipeline that transforms application code and configuration into executable binaries for embedded targets.

**Build System Flow**

```mermaid
graph TD
    subgraph "Input"
        AppMakefile["Application Makefile<br/>(APPLICATION, BOARD, USEMODULE)"]
        BoardConfig["Board Configuration<br/>(BOARDDIR/Makefile.features)"]
        CPUConfig["CPU Configuration<br/>(RIOTCPU/*/Makefile.features)"]
        CmdLine["Command Line<br/>(make BOARD=x)"]
    end
    
    subgraph "Configuration Resolution"
        BoardSelect["Board Selection<br/>board_alias.inc.mk"]
        FeatureCheck["Feature Validation<br/>features_check.inc.mk"]
        DepResolution["Dependency Resolution<br/>dependency_resolution.inc.mk"]
        ToolchainSelect["Toolchain Selection<br/>toolchain/*.inc.mk"]
    end
    
    subgraph "Build Configuration Files"
        MakefileInc["Makefile.include"]
        MakefileDep["Makefile.dep"]
        MakefileFeatures["Makefile.features"]
        Pseudomodules["pseudomodules.inc.mk"]
        DefaultModules["defaultmodules_regular.inc.mk"]
    end
    
    subgraph "Compilation"
        AutoInit["Auto-Init Discovery<br/>MODULE_LIST_DIR"]
        ModuleBuild["Module Compilation<br/>Makefile.base"]
        ApplicationBuild["Application Build<br/>application.inc.mk"]
        PackageBuild["Package Build<br/>pkg-build target"]
    end
    
    subgraph "Linking"
        CollectObjects["Collect Objects<br/>BASELIBS"]
        Link["Link Binary<br/>_LINK command"]
        GenerateOutputs["Generate Outputs<br/>HEXFILE, BINFILE"]
    end
    
    subgraph "Outputs"
        ELFFILE["ELFFILE<br/>(debug binary)"]
        HEXFILE["HEXFILE<br/>(flash image)"]
        BINFILE["BINFILE<br/>(raw binary)"]
        CompileCommands["compile_commands.json"]
    end
    
    AppMakefile --> BoardSelect
    BoardConfig --> FeatureCheck
    CPUConfig --> FeatureCheck
    CmdLine --> BoardSelect
    
    BoardSelect --> FeatureCheck
    FeatureCheck --> DepResolution
    DepResolution --> ToolchainSelect
    
    ToolchainSelect --> MakefileInc
    MakefileInc --> MakefileDep
    MakefileDep --> MakefileFeatures
    MakefileFeatures --> Pseudomodules
    Pseudomodules --> DefaultModules
    
    DefaultModules --> AutoInit
    AutoInit --> ModuleBuild
    ModuleBuild --> ApplicationBuild
    ApplicationBuild --> PackageBuild
    
    PackageBuild --> CollectObjects
    CollectObjects --> Link
    Link --> GenerateOutputs
    
    GenerateOutputs --> ELFFILE
    GenerateOutputs --> HEXFILE
    GenerateOutputs --> BINFILE
    ModuleBuild --> CompileCommands
```

Sources: [Makefile.include:1-1063](), [Makefile.base:1-198](), [makefiles/application.inc.mk:1-24]()

---

## Entry Point: Makefile.include

The build system's main entry point is `$(RIOTBASE)/Makefile.include`, which must be included at the end of every application Makefile. This file orchestrates the entire build process.

**Key Responsibilities of Makefile.include:**

| Stage | File/Section | Responsibility |
|-------|--------------|----------------|
| Initialization | [Makefile.include:1-162]() | Set up directory variables, validate paths |
| Board Resolution | [Makefile.include:245-260]() | Find `BOARDDIR` from `BOARD` name |
| Feature Processing | [Makefile.include:386-409]() | Load and validate features |
| Module Resolution | [Makefile.include:395-418]() | Resolve module dependencies |
| Toolchain Setup | [Makefile.include:465-467]() | Include toolchain-specific configuration |
| Build Orchestration | [Makefile.include:702-767]() | Define build rules and targets |

**Critical Variables Defined:**

```mermaid
graph LR
    subgraph "Directory Variables"
        RIOTBASE["RIOTBASE<br/>(RIOT root)"]
        RIOTCPU["RIOTCPU<br/>(CPU directory)"]
        RIOTBOARD["RIOTBOARD<br/>(boards directory)"]
        BOARDDIR["BOARDDIR<br/>(specific board)"]
        BINDIR["BINDIR<br/>(build output)"]
    end
    
    subgraph "Configuration Variables"
        BOARD["BOARD"]
        CPU["CPU"]
        CPU_MODEL["CPU_MODEL"]
        TOOLCHAIN["TOOLCHAIN"]
        APPLICATION["APPLICATION"]
    end
    
    subgraph "Module Variables"
        USEMODULE["USEMODULE"]
        DISABLE_MODULE["DISABLE_MODULE"]
        DEFAULT_MODULE["DEFAULT_MODULE"]
        FEATURES_REQUIRED["FEATURES_REQUIRED"]
        FEATURES_PROVIDED["FEATURES_PROVIDED"]
    end
    
    RIOTBASE --> RIOTCPU
    RIOTBASE --> RIOTBOARD
    RIOTBOARD --> BOARDDIR
    RIOTBASE --> BINDIR
    
    BOARD --> BOARDDIR
    BOARDDIR --> CPU
    CPU --> CPU_MODEL
    
    USEMODULE --> FEATURES_REQUIRED
    FEATURES_PROVIDED --> FEATURES_REQUIRED
```

Sources: [Makefile.include:44-161](), [makefiles/vars.inc.mk:1-160]()

---

## Application Makefile Structure

Every RIOT application must define a minimal Makefile that sets required variables and includes `Makefile.include`.

**Minimal Application Makefile:**

```makefile
APPLICATION = my_app
BOARD ?= native
RIOTBASE ?= $(CURDIR)/../..

USEMODULE += shell
USEMODULE += ztimer_msec

include $(RIOTBASE)/Makefile.include
```

**Required Variables:**

| Variable | Purpose | Example |
|----------|---------|---------|
| `APPLICATION` | Application name (must not be empty) | `my_app` |
| `BOARD` | Target board (typically `?=` for override) | `native`, `samr21-xpro` |
| `RIOTBASE` | Absolute path to RIOT root | `$(CURDIR)/../..` |

**Common Optional Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `USEMODULE` | Modules to include | Empty |
| `USEPKG` | External packages to include | Empty |
| `FEATURES_REQUIRED` | Required hardware/software features | Empty |
| `DISABLE_MODULE` | Default modules to exclude | Empty |
| `CFLAGS` | Additional compiler flags | See [makefiles/cflags.inc.mk]() |
| `DEVELHELP` | Enable development helpers | `0` |
| `QUIET` | Suppress build output | `1` |

Sources: [dist/Makefile:1-55](), [Makefile.include:355-357](), [examples/basic/hello-world/README.md:1-21]()

---

## Build Configuration Variables

The build system uses a hierarchical variable system to configure compilation, linking, and flashing.

**Variable Categories and Export Status**

```mermaid
graph TB
    subgraph "Application-Level Variables"
        APP_VAR["APPLICATION<br/>BOARD<br/>USEMODULE<br/>USEPKG"]
    end
    
    subgraph "Board/CPU Variables (exported)"
        BOARD_VAR["CPU (exported)<br/>CPU_MODEL (exported)<br/>CPU_ARCH (exported)<br/>CPU_FAM (exported)"]
    end
    
    subgraph "Toolchain Variables (exported)"
        TOOL_VAR["CC (exported)<br/>CXX (exported)<br/>LINK (exported)<br/>TOOLCHAIN (exported)"]
    end
    
    subgraph "Build Flags (exported)"
        FLAG_VAR["CFLAGS (exported)<br/>INCLUDES (exported)<br/>LINKFLAGS (not exported)"]
    end
    
    subgraph "Directory Variables (exported)"
        DIR_VAR["RIOTBASE (exported)<br/>BINDIR (exported)<br/>APPDIR (exported)"]
    end
    
    subgraph "Feature Variables"
        FEAT_VAR["FEATURES_REQUIRED<br/>FEATURES_PROVIDED<br/>FEATURES_USED"]
    end
    
    APP_VAR --> BOARD_VAR
    BOARD_VAR --> TOOL_VAR
    TOOL_VAR --> FLAG_VAR
    DIR_VAR --> APP_VAR
    BOARD_VAR --> FEAT_VAR
```

**Variables That Must NOT Be Exported:**

The build system explicitly prevents certain variables from being exported to avoid unintended side effects and performance issues. These are enforced by [dist/tools/buildsystem_sanity_check/check.sh:99-173]():

| Variable | Reason Not Exported |
|----------|---------------------|
| `FLASHFILE`, `TERMPROG`, `FLASHER` | Only needed in top-level targets, not submakes |
| `LINKFLAGS`, `LINKER_SCRIPT` | Evaluated late; exporting causes performance issues |
| `USEMODULE_INCLUDES` | Built incrementally; exporting would fix value too early |
| `APPDEPS`, `BUILDDEPS`, `DEBUGDEPS` | Target-specific dependencies |

Sources: [makefiles/vars.inc.mk:1-160](), [dist/tools/buildsystem_sanity_check/check.sh:99-173]()

---

## Build Process Stages

### Configuration Resolution

Before compilation begins, the build system resolves board, CPU, features, and module dependencies.

**Configuration Resolution Order:**

```mermaid
graph TD
    Start["Application Makefile<br/>includes Makefile.include"]
    
    ResolveBoard["Board Alias Resolution<br/>board_alias.inc.mk"]
    
    LoadBoardFeatures["Load Board Features<br/>BOARDDIR/Makefile.features"]
    
    LoadCPUFeatures["Load CPU Features<br/>RIOTCPU/CPU/Makefile.features"]
    
    CheckArch["Add Architecture Features<br/>arch_*, cpu_core_*"]
    
    LoadPseudo["Load Pseudomodules<br/>pseudomodules.inc.mk"]
    
    LoadDefault["Load Default Modules<br/>defaultmodules_regular.inc.mk"]
    
    ResolveModules["Resolve Module Dependencies<br/>dependency_resolution.inc.mk"]
    
    ValidateFeatures["Validate Features<br/>features_check.inc.mk"]
    
    CheckConflicts["Check for Conflicts<br/>FEATURES_CONFLICT"]
    
    SelectToolchain["Select Toolchain<br/>TOOLCHAIN (gnu/llvm)"]
    
    SetupCompiler["Setup Compiler Flags<br/>cflags.inc.mk"]
    
    Start --> ResolveBoard
    ResolveBoard --> LoadBoardFeatures
    LoadBoardFeatures --> LoadCPUFeatures
    LoadCPUFeatures --> CheckArch
    CheckArch --> LoadPseudo
    LoadPseudo --> LoadDefault
    LoadDefault --> ResolveModules
    ResolveModules --> ValidateFeatures
    ValidateFeatures --> CheckConflicts
    CheckConflicts --> SelectToolchain
    SelectToolchain --> SetupCompiler
```

Sources: [Makefile.include:386-535](), [Makefile.features:1-46]()

### Module Compilation

Each module is compiled using `Makefile.base`, which discovers source files and compiles them into object files.

**Module Compilation Flow (Makefile.base):**

| Step | Code Reference | Description |
|------|----------------|-------------|
| 1. Auto-discovery | [Makefile.base:40-72]() | Find `*.c`, `*.cpp`, `*.s`, `*.S` files unless `NO_AUTO_SRC=1` |
| 2. Submodule handling | [Makefile.base:40-56]() | If `SUBMODULES=1`, select sources based on `USEMODULE` |
| 3. Dependency generation | [Makefile.base:162-193]() | Generate `.d` files with header dependencies |
| 4. Compilation | [Makefile.base:162-183]() | Compile to `$(BINDIR)/$(MODULE)/*.o` |
| 5. LTO handling | [Makefile.base:156]() | Add `LTOFLAGS` to objects in `OBJC_LTO` |

**Object File Organization:**

```
$(BINDIR)/
└── $(MODULE)/
    ├── file1.o
    ├── file1.d       # dependency file
    ├── file2.o
    ├── file2.d
    └── subdir/
        ├── file3.o
        └── file3.d
```

Sources: [Makefile.base:1-198](), [makefiles/application.inc.mk:1-24]()

### Linking

The linking stage collects all compiled modules and links them into the final executable.

**Link Command Construction:**

The link command is defined in [Makefile.include:706-711]():

```makefile
_LINK = $(if $(CPPMIX),$(LINKXX),$(LINK)) \
        $$(find $(BASELIBS:%.module=$(BINDIR)/%/) -name "*.o" | sort) \
        $(ARCHIVES_GROUP) \
        $(LINKFLAGS) \
        $(LINKFLAGPREFIX)-Map=$(BINDIR)/$(APPLICATION).map
```

**Link Inputs:**

| Input | Variable | Description |
|-------|----------|-------------|
| Object files | `BASELIBS` → `*.o` | All `.o` files from compiled modules |
| Archives | `ARCHIVES` | Static libraries (`.a` files) |
| Link flags | `LINKFLAGS` | Linker flags from CPU, board, toolchain |
| Linker script | `LD_SCRIPTS` | Memory layout definition |

Sources: [Makefile.include:702-734]()

---

## Toolchain Support

RIOT supports multiple toolchains through abstraction in `makefiles/toolchain/*.inc.mk`.

**Toolchain Selection and Variables:**

```mermaid
graph LR
    subgraph "Toolchain Selection"
        TOOLCHAIN_VAR["TOOLCHAIN variable<br/>(default: gnu)"]
        GCC_Alias["'gcc' → 'gnu'"]
        Clang_Alias["'clang' → 'llvm'"]
    end
    
    subgraph "GNU Toolchain"
        GNU_CC["CC = PREFIX-gcc"]
        GNU_CXX["CXX = PREFIX-g++"]
        GNU_LINK["LINK = PREFIX-gcc"]
        GNU_AR["AR = PREFIX-ar"]
    end
    
    subgraph "LLVM Toolchain"
        LLVM_CC["CC = clang"]
        LLVM_CXX["CXX = clang++"]
        LLVM_LINK["LINK = PREFIX-gcc"]
        LLVM_AR["AR = llvm-ar"]
    end
    
    TOOLCHAIN_VAR --> GCC_Alias
    TOOLCHAIN_VAR --> Clang_Alias
    GCC_Alias --> GNU_CC
    GNU_CC --> GNU_CXX
    GNU_CXX --> GNU_LINK
    GNU_LINK --> GNU_AR
    
    Clang_Alias --> LLVM_CC
    LLVM_CC --> LLVM_CXX
    LLVM_CXX --> LLVM_LINK
    LLVM_LINK --> LLVM_AR
```

**Toolchain Files:**

| File | Toolchain | Key Settings |
|------|-----------|--------------|
| [makefiles/toolchain/gnu.inc.mk:1-51]() | GNU (GCC) | `CC=PREFIX-gcc`, `AR=PREFIX-ar`, GDB debugging |
| [makefiles/toolchain/llvm.inc.mk:1-102]() | LLVM (Clang) | `CC=clang`, cross-compilation via `-target`, GCC includes |
| [makefiles/toolchain/afl.inc.mk:1-7]() | AFL (fuzzing) | Wraps GNU with `afl-gcc` |

**LLVM-Specific Considerations:**

LLVM/Clang uses GCC's standard library on Linux, requiring extraction of include paths from GCC [makefiles/toolchain/llvm.inc.mk:45-76]().

Sources: [makefiles/toolchain/gnu.inc.mk:1-51](), [makefiles/toolchain/llvm.inc.mk:1-102](), [Makefile.include:217-227]()

---

## Docker Integration

RIOT supports building inside Docker containers for reproducible builds with consistent toolchains.

**Docker Build Flow:**

```mermaid
graph TD
    HostMake["Host: make all"]
    CheckDocker["Check BUILD_IN_DOCKER"]
    InDocker{"Inside Docker?"}
    
    MountDirs["Mount Directories:<br/>RIOTBASE → DOCKER_RIOTBASE<br/>APPDIR → DOCKER_APPDIR"]
    
    SetEnv["Set Environment:<br/>DOCKER_ENV_VARS<br/>DOCKER_OVERRIDE_CMDLINE"]
    
    RunContainer["docker run with riotbuild image"]
    
    ContainerMake["Container: make all<br/>(BUILD_IN_DOCKER=0)"]
    
    ActualBuild["Execute Build<br/>(compilation, linking)"]
    
    CopyArtifacts["Artifacts in mounted<br/>BINDIR available on host"]
    
    HostMake --> CheckDocker
    CheckDocker -->|BUILD_IN_DOCKER=1| InDocker
    InDocker -->|No| MountDirs
    MountDirs --> SetEnv
    SetEnv --> RunContainer
    RunContainer --> ContainerMake
    ContainerMake --> ActualBuild
    ActualBuild --> CopyArtifacts
    
    InDocker -->|Yes| ActualBuild
```

**Docker Configuration Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `BUILD_IN_DOCKER` | `0` | Enable Docker build |
| `DOCKER_IMAGE` | `riot/riotbuild@sha256:...` | Docker image to use |
| `DOCKER_BUILD_ROOT` | `/data/riotbuild` | Base directory in container |
| `DOCKER_RIOTBASE` | `$(DOCKER_BUILD_ROOT)/riotbase` | RIOT location in container |

**Directory Mapping:**

The build system maps host directories to container paths [makefiles/docker.inc.mk:213-243]():
- Directories inside `RIOTBASE` are mapped relative to `DOCKER_RIOTBASE`
- External directories (e.g., `EXTERNAL_MODULE_DIRS`) are mounted to `$(DOCKER_BUILD_ROOT)/external/`

Sources: [makefiles/docker.inc.mk:1-396](), [Makefile.include:724-726]()

---

## Common Build Targets

The build system provides numerous targets for building, flashing, debugging, and testing.

**Primary Build Targets:**

| Target | Definition | Purpose |
|--------|------------|---------|
| `all` | [Makefile.include:243]() | Default target; builds binary (depends on `link`) |
| `link` | [Makefile.include:728-731]() | Links all modules into `ELFFILE` |
| `clean` | [Makefile.include:809-814]() | Remove build artifacts from `BINDIR` |
| `flash` | [Makefile.include:841-842]() | Build and flash to hardware |
| `term` | [Makefile.include:868-870]() | Open serial terminal |
| `debug` | [Makefile.include:893-895]() | Start debugger |

**Intermediate Targets:**

```mermaid
graph LR
    all["all"] --> link["link"]
    link --> BUILD_FILES["BUILD_FILES<br/>(ELFFILE, BINFILE, HEXFILE)"]
    BUILD_FILES --> ELFFILE["ELFFILE<br/>($(BINDIR)/$(APPLICATION).elf)"]
    BUILD_FILES --> BINFILE["BINFILE<br/>(*.bin)"]
    BUILD_FILES --> HEXFILE["HEXFILE<br/>(*.hex)"]
    
    link --> BASELIBS["BASELIBS<br/>(compiled modules)"]
    BASELIBS --> APP_MODULE["$(APPLICATION_MODULE).module"]
    BASELIBS --> SYS_MODULES["sys/*.module"]
    BASELIBS --> DRIVER_MODULES["drivers/*.module"]
    
    APP_MODULE --> pkg-build["pkg-build<br/>(external packages)"]
    pkg-build --> BUILDDEPS["BUILDDEPS<br/>(headers, generated files)"]
```

**Information Targets:**

| Target | Output | Reference |
|--------|--------|-----------|
| `info-build` | Complete build configuration | [makefiles/info.inc.mk:33-128]() |
| `info-boards-supported` | Boards compatible with app | [makefiles/info-global.inc.mk:151-152]() |
| `info-modules` | List of `USEMODULE` | [makefiles/info.inc.mk:231-232]() |
| `info-features-missing` | Missing required features | [makefiles/info.inc.mk:246-247]() |

Sources: [Makefile.include:601-603](), [makefiles/info.inc.mk:1-280]()

---

## Build Outputs and Artifacts

The build system generates multiple output files in `$(BINDIR)` for different purposes.

**Build Artifact Directory Structure:**

```
$(BINDIR)/                              # Usually $(APPDIR)/bin/$(BOARD)/
├── $(APPLICATION).elf                  # ELFFILE: Debug binary with symbols
├── $(APPLICATION).hex                  # HEXFILE: Intel HEX format
├── $(APPLICATION).bin                  # BINFILE: Raw binary
├── $(APPLICATION).map                  # MAPFILE: Linker map
├── $(APPLICATION).lst                  # LSTFILE: Disassembly listing
├── riotbuild/
│   └── riotbuild.h                     # RIOTBUILD_CONFIG_HEADER_C
├── $(MODULE)/
│   ├── *.o                             # Object files
│   └── *.d                             # Dependency files
├── target/                             # CARGO_TARGET_DIR (Rust)
└── compile_commands.json               # For IDE/clangd
```

**Output File Variables and Generation:**

| Variable | Default | Generated By | Purpose |
|----------|---------|--------------|---------|
| `ELFFILE` | `$(BINDIR)/$(APPLICATION).elf` | Linker | Executable with debug symbols |
| `HEXFILE` | `$(ELFFILE:.elf=.hex)` | [Makefile.include:756-757]() | Flash programming (Intel HEX) |
| `BINFILE` | `$(ELFFILE:.elf=.bin)` | [Makefile.include:759-760]() | Flash programming (raw binary) |
| `LSTFILE` | `$(ELFFILE:.elf=.lst)` | [Makefile.include:762-765]() | Disassembly for debugging |
| `FLASHFILE` | Board/programmer-specific | Various | Actual file used for flashing |

**compile_commands.json Generation:**

The `compile-commands` target [Makefile.include:715-722]() generates a compilation database for IDE integration (clangd, etc.). It collects compilation flags from all modules.

Sources: [Makefile.include:631-669](), [Makefile.include:715-722]()

---

## Build System Sanity Checks

The build system includes extensive sanity checks to prevent common configuration errors.

**Sanity Check Categories:**

```mermaid
graph TB
    subgraph "Variable Export Checks"
        NoExport["FLASHFILE, TERMPROG, LINKFLAGS<br/>must not be exported"]
        OnlyVars["CPU_ARCH, TOOLCHAIN<br/>exported only in vars.inc.mk"]
    end
    
    subgraph "Feature Checks"
        NoFeatureParsing["Modules must not check<br/>FEATURES_PROVIDED/REQUIRED"]
        FeaturesInMakefile["FEATURES_PROVIDED only in<br/>Makefile.features"]
    end
    
    subgraph "Structure Checks"
        BoardNoInclude["Boards must not include<br/>CPU Makefiles directly"]
        CPUInFeatures["CPU/CPU_MODEL defined in<br/>Makefile.features only"]
        NoPseudoInDep["No PSEUDOMODULES in<br/>Makefile.dep"]
    end
    
    subgraph "Application Checks"
        BoardQMark["Use BOARD ?= not BOARD ="]
        NoInsufficient["BOARD_INSUFFICIENT_MEMORY<br/>in Makefile.ci not Makefile"]
        NoDevelhelp["Use DEVELHELP=1 not<br/>CFLAGS+=-DDEVELHELP"]
    end
    
    NoExport --> OnlyVars
    NoFeatureParsing --> FeaturesInMakefile
    BoardNoInclude --> CPUInFeatures
    CPUInFeatures --> NoPseudoInDep
    BoardQMark --> NoInsufficient
    NoInsufficient --> NoDevelhelp
```

**Enforcement Mechanism:**

The sanity check script [dist/tools/buildsystem_sanity_check/check.sh:1-450]() runs in CI and performs git grep searches for violations:

- **Check functions** (e.g., `check_not_exporting_variables` [dist/tools/buildsystem_sanity_check/check.sh:146-173]())
- **Pattern matching** using `git grep` with line numbers
- **GitHub annotations** for CI integration [dist/tools/buildsystem_sanity_check/check.sh:28-44]()

**Example: Preventing Feature Parsing in Modules**

[dist/tools/buildsystem_sanity_check/check.sh:50-75]() prevents modules from checking `FEATURES_PROVIDED`/`REQUIRED` because:
1. Modules should check `USEMODULE` instead
2. Feature handling is centralized in the build system
3. Prevents circular dependencies

Sources: [dist/tools/buildsystem_sanity_check/check.sh:1-450]()

---

## Rust Integration

RIOT supports Rust modules through Cargo integration, with careful environment setup to use the same compilation flags as C code.

**Rust Build Integration:**

```mermaid
graph TD
    AppWithRust["Application with<br/>APPLICATION_RUST_MODULE"]
    
    AddFeature["FEATURES_REQUIRED += rust_target"]
    
    AddToBaselibs["BASELIBS += $(APPLICATION_RUST_MODULE).module"]
    
    CargoSettings["Configure Cargo:<br/>CARGO_PROFILE, CARGO_TARGET_DIR"]
    
    CompileCommands["Generate compile_commands.json<br/>for C headers"]
    
    CargoBuild["cargo build with<br/>RIOT_COMPILE_COMMANDS_JSON"]
    
    ExtractObjects["Extract .o files from .a<br/>using $(AR) x"]
    
    LinkWithC["Link with C code<br/>as part of BASELIBS"]
    
    AppWithRust --> AddFeature
    AddFeature --> AddToBaselibs
    AddToBaselibs --> CargoSettings
    CargoSettings --> CompileCommands
    CompileCommands --> CargoBuild
    CargoBuild --> ExtractObjects
    ExtractObjects --> LinkWithC
```

**Cargo Configuration:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `CARGO_PROFILE` | `release` | Cargo build profile |
| `CARGO_TARGET_DIR` | `$(BINDIR)/target` | Cargo output directory |
| `CARGO_LIB` | `$(CARGO_TARGET_DIR)/$(RUST_TARGET)/.../lib*.a` | Rust library output |
| `CARGO_OPTIONS` | Set by modules | Feature flags, build-std, etc. |

**Environment Variables for Rust Build:**

The Rust build uses:
- `RIOT_COMPILE_COMMANDS_JSON` → path to `compile_commands.json`
- `CARGO_BUILD_TARGET` → `$(RUST_TARGET)` (e.g., `thumbv7em-none-eabi`)
- `RUSTFLAGS` → includes `-Cpanic=abort` [makefiles/cargo-settings.inc.mk:45]()

**Object File Extraction:**

[makefiles/cargo-targets.inc.mk:80-93]() extracts `.o` files from the Rust archive:
```makefile
cd $(BINDIR)/$(APPLICATION_RUST_MODULE)/ && $(AR) x $(CARGO_LIB)
```

This allows linking Rust code with C code using the standard linker.

Sources: [makefiles/cargo-settings.inc.mk:1-60](), [makefiles/cargo-targets.inc.mk:1-96](), [sys/rust_riotmodules/Cargo.toml:1-20]()

---

# Page: Makefile Infrastructure

# Makefiles and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.base](Makefile.base)
- [Makefile.features](Makefile.features)
- [Makefile.include](Makefile.include)
- [dist/Makefile](dist/Makefile)
- [dist/testbed-support/Makefile.iotlab](dist/testbed-support/Makefile.iotlab)
- [dist/testbed-support/README.iotlab.md](dist/testbed-support/README.iotlab.md)
- [dist/tools/buildsystem_sanity_check/check.sh](dist/tools/buildsystem_sanity_check/check.sh)
- [dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py](dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py)
- [examples/basic/hello-world/README.md](examples/basic/hello-world/README.md)
- [makefiles/application.inc.mk](makefiles/application.inc.mk)
- [makefiles/arch/avr8.inc.mk](makefiles/arch/avr8.inc.mk)
- [makefiles/boards.inc.mk](makefiles/boards.inc.mk)
- [makefiles/cargo-settings.inc.mk](makefiles/cargo-settings.inc.mk)
- [makefiles/cargo-targets.inc.mk](makefiles/cargo-targets.inc.mk)
- [makefiles/cflags.inc.mk](makefiles/cflags.inc.mk)
- [makefiles/color.inc.mk](makefiles/color.inc.mk)
- [makefiles/docker.inc.mk](makefiles/docker.inc.mk)
- [makefiles/info-global.inc.mk](makefiles/info-global.inc.mk)
- [makefiles/info.inc.mk](makefiles/info.inc.mk)
- [makefiles/scan-build.inc.mk](makefiles/scan-build.inc.mk)
- [makefiles/toolchain/afl.inc.mk](makefiles/toolchain/afl.inc.mk)
- [makefiles/toolchain/gnu.inc.mk](makefiles/toolchain/gnu.inc.mk)
- [makefiles/toolchain/llvm.inc.mk](makefiles/toolchain/llvm.inc.mk)
- [makefiles/tools/gdb.inc.mk](makefiles/tools/gdb.inc.mk)
- [makefiles/tools/riotgen.inc.mk](makefiles/tools/riotgen.inc.mk)
- [makefiles/utils/ansi.mk](makefiles/utils/ansi.mk)
- [makefiles/utils/ansi_special.mk](makefiles/utils/ansi_special.mk)
- [makefiles/vars.inc.mk](makefiles/vars.inc.mk)
- [sys/rust_riotmodules/Cargo.toml](sys/rust_riotmodules/Cargo.toml)
- [sys/rust_riotmodules/src/lib.rs](sys/rust_riotmodules/src/lib.rs)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the RIOT OS build system's Makefile infrastructure and dependency resolution mechanisms. It explains how the build system processes application requirements, resolves module dependencies, and coordinates the build process. For information about the module system itself and how to create modules, see [Module System](#2.2).

## Build System Overview

The RIOT OS build system is based on GNU Make and employs a sophisticated hierarchy of makefiles that handle everything from module dependencies to feature requirements, board configurations, and compilation settings. The system is designed to be flexible, supporting cross-platform development for various IoT boards and CPUs while maintaining a consistent build interface.

### Key Components

The build system consists of these primary components:

- **Application Makefile**: Defines application-specific settings like modules to include
- **Makefile.include**: Main entry point that coordinates the entire build process
- **Makefile.dep**: Handles module dependencies and requirements
- **pseudomodules.inc.mk**: Defines virtual modules that enable functionality
- **Board and CPU-specific Makefiles**: Define hardware capabilities and requirements

### Basic Build System Flow

```mermaid
flowchart TB
    subgraph "Application"
        app_makefile["Application Makefile"]
    end
    
    subgraph "Build System"
        makefile_include["Makefile.include"]
        makefile_dep["Makefile.dep"]
        pseudomodules["pseudomodules.inc.mk"]
        dependency_resolution["dependency_resolution.inc.mk"]
        features_check["features_check.inc.mk"]
        modules_inc["modules.inc.mk"]
    end
    
    subgraph "Board & CPU"
        board_makefile["Board Makefile.include"]
        cpu_makefile["CPU Makefile.include"]
        board_features["Board Makefile.features"]
        cpu_features["CPU Makefile.features"]
    end
    
    app_makefile -->|"Sets APPLICATION, BOARD, USEMODULE"| makefile_include
    makefile_include --> makefile_dep
    makefile_include --> pseudomodules
    makefile_include --> dependency_resolution
    makefile_include --> features_check
    makefile_include --> modules_inc
    makefile_include --> board_makefile
    board_makefile --> cpu_makefile
    makefile_include --> board_features
    board_features --> cpu_features
```

Sources: [Makefile.include:1-10](), [Makefile.dep:1-5](), [makefiles/pseudomodules.inc.mk:1-10]()

## Make Include Hierarchy

The build system follows a specific order of inclusion to ensure that all dependencies and configurations are properly resolved. The entry point is the main `Makefile.include`, which orchestrates the inclusion of other makefiles.

### Make Include Flow

```mermaid
flowchart TD
    app_makefile["Application Makefile"] --> makefile_include
    
    subgraph "Core Build Files"
        makefile_include["Makefile.include\n(Entry point)"]
        makefile_dep["Makefile.dep\n(Dependencies)"]
        makefile_features["Makefile.features\n(Board capabilities)"]
        pseudomodules["pseudomodules.inc.mk\n(Virtual modules)"]
        defaultmodules["defaultmodules_regular.inc.mk\n(Default modules)"]
    end
    
    subgraph "Target Configuration"
        board_include["BOARD/Makefile.include"] 
        cpu_include["CPU/Makefile.include"]
        board_features["BOARD/Makefile.features"]
        cpu_features["CPU/Makefile.features"]
    end
    
    subgraph "Specialized Makefiles"
        toolchain["toolchain/$(TOOLCHAIN).inc.mk"]
        dependency_resolution["dependency_resolution.inc.mk"]
        features_check["features_check.inc.mk"]
        modules_inc["modules.inc.mk"]
        app_inc["application.inc.mk"]
    end
    
    makefile_include --> makefile_features
    makefile_include --> pseudomodules
    makefile_include --> defaultmodules
    makefile_include --> makefile_dep
    makefile_include --> board_include
    board_include --> cpu_include
    makefile_features --> board_features
    board_features --> cpu_features
    makefile_include --> dependency_resolution
    makefile_include --> features_check
    makefile_include --> toolchain
    makefile_include --> modules_inc
    modules_inc --> app_inc
```

Sources: [Makefile.include:405-407](), [Makefile.include:415-419](), [Makefile.include:435-437](), [Makefile.include:443-447]()

### Key Include Files

| File | Purpose |
|------|---------|
| **Makefile.include** | Main entry point that coordinates the build process |
| **Makefile.dep** | Resolves module dependencies and requirements |
| **Makefile.features** | Processes board and CPU features |
| **pseudomodules.inc.mk** | Defines virtual modules with no code |
| **defaultmodules_regular.inc.mk** | Specifies modules included by default |
| **dependency_resolution.inc.mk** | Handles recursive module dependency resolution |
| **features_check.inc.mk** | Checks feature requirements against available features |
| **modules.inc.mk** | Manages module compilation and linking |

Sources: [Makefile.include:174-176](), [Makefile.include:405-407](), [Makefile.include:415-419](), [Makefile.include:435-437]()

## Module System

RIOT's module system allows applications to specify which components they need via the `USEMODULE` variable. The build system then automatically resolves dependencies and includes all required modules.

### Module Resolution Process

The module resolution process starts with the modules listed in `USEMODULE` by the application, then recursively resolves dependencies through `Makefile.dep` files.

```mermaid
flowchart TD
    app["Application"] -->|"USEMODULE += module_a"| init["Initial USEMODULE list"]
    init --> dep_res["Dependency Resolution\n(dependency_resolution.inc.mk)"]
    dep_res --> dep_check["Check dependencies in\nMakefile.dep files"]
    dep_check -->|"Add required modules"| update["Updated USEMODULE list"]
    update --> check_loop{"All dependencies\nresolved?"}
    check_loop -->|"No"| dep_check
    check_loop -->|"Yes"| final["Final USEMODULE list"]
    final --> compile["Compile modules"]
    
    subgraph "Sources of Dependencies"
        board_dep["BOARD/Makefile.dep"]
        cpu_dep["CPU/Makefile.dep"]
        sys_dep["sys/Makefile.dep"]
        drivers_dep["drivers/Makefile.dep"]
        pkg_dep["pkg/*/Makefile.dep"]
    end
    
    dep_check --> board_dep
    dep_check --> cpu_dep
    dep_check --> sys_dep
    dep_check --> drivers_dep
    dep_check --> pkg_dep
```

Sources: [Makefile.dep:10-32](), [Makefile.include:435-437](), [sys/Makefile.dep:1-20]()

### Dependency Resolution Files

Dependencies are defined in various `Makefile.dep` files throughout the RIOT codebase:

1. **Application-specific**: `$(APPDIR)/Makefile.board.dep` and `$(APPDIR)/Makefile.$(TOOLCHAIN).dep`
2. **Board-specific**: `$(BOARDDIR)/Makefile.dep`
3. **CPU-specific**: `$(RIOTCPU)/$(CPU)/Makefile.dep`
4. **System-wide**: `$(RIOTBASE)/sys/Makefile.dep` and `$(RIOTBASE)/drivers/Makefile.dep`
5. **Package-specific**: Package directories' `Makefile.dep` files

These files define which additional modules are needed when a specific module is used.

Sources: [Makefile.dep:1-32]()

### Example Dependency Chain

When an application includes a specific module, all its dependencies are recursively included:

```
Application includes gnrc_udp
  -> gnrc_udp requires gnrc_pktbuf
    -> gnrc_pktbuf requires core_msg
      -> core_msg is a core module
```

Sources: [sys/Makefile.dep:97-101](), [sys/net/gnrc/Makefile.dep:97-101]()

## Pseudomodules

Pseudomodules are virtual modules that don't have corresponding directories with source code. They serve as markers to enable certain features or as dependencies that can be used to pull in specific functionality.

### Types of Pseudomodules

1. **Feature enablers**: Enable specific functionality without adding code
2. **Architecture-specific modules**: Enable hardware-specific features
3. **Build system helpers**: Influence the build process itself
4. **Conflict resolution**: Help resolve conflicts between modules

Pseudomodules are defined in `makefiles/pseudomodules.inc.mk` and can be used in `USEMODULE` just like regular modules, but they don't add any code to compile.

Sources: [makefiles/pseudomodules.inc.mk:1-22]()

### Common Pseudomodules

```mermaid
graph TD
    pseudo["Pseudomodules"] --> features["Feature Enablers"]
    pseudo --> arch["Architecture Specific"]
    pseudo --> build["Build System Helpers"]
    
    features --> log["log\n(Enable logging)"]
    features --> cpp["cpp\n(C++ support)"]
    features --> stdio_uart_onlcr["stdio_uart_onlcr\n(DOS line endings)"]
    
    arch --> cortexm_fpu["cortexm_fpu\n(FPU support)"]
    arch --> periph_gpio_irq["periph_gpio_irq\n(GPIO interrupts)"]
    
    build --> auto_init["auto_init_%\n(Auto-initialize modules)"]
    build --> newlib_nano["newlib_nano\n(Use newlib-nano libc)"]
```

Sources: [makefiles/pseudomodules.inc.mk:23-60](), [makefiles/pseudomodules.inc.mk:275-300](), [makefiles/pseudomodules.inc.mk:480-510]()

## Feature System

RIOT OS implements a feature system to describe hardware capabilities and software requirements. This system ensures that applications can only be built for boards that provide the required hardware capabilities.

### Feature Categories

- **FEATURES_PROVIDED**: Hardware capabilities provided by a board/CPU
- **FEATURES_REQUIRED**: Features that must be available for the application
- **FEATURES_OPTIONAL**: Features that are used if available
- **FEATURES_CONFLICT**: Features that cannot be used together

Sources: [Makefile.features:22-30](), [Makefile.include:421-425](), [makefiles/info-global.inc.mk:27-33]()

### Feature Resolution Process

```mermaid
flowchart TD
    app["Application"] -->|"FEATURES_REQUIRED"| feat_check["Feature Check\n(features_check.inc.mk)"]
    board["Board"] -->|"FEATURES_PROVIDED"| feat_check
    feat_check --> match{"Features match?"}
    match -->|"Yes"| build["Build application"]
    match -->|"No"| error["Error: Missing features"]
    
    subgraph "Feature Categories"
        required["FEATURES_REQUIRED\n(Must have)"]
        provided["FEATURES_PROVIDED\n(Board provides)"]
        optional["FEATURES_OPTIONAL\n(Nice to have)"]
        conflict["FEATURES_CONFLICT\n(Cannot be used together)"]
    end
```

Sources: [Makefile.include:955-1029](), [Makefile.include:421-429]()

## Build Process Workflow

The full build workflow coordinates all the components to transform application source code into a flashable binary for the target board.

### Build Process Steps

```mermaid
flowchart TD
    app_mk["Application Makefile\nSets APPLICATION, BOARD, USEMODULE"] --> include["Process Makefile.include"]
    include --> features["Process board/CPU features"]
    features --> pseudo["Process pseudomodules"]
    pseudo --> deps["Resolve dependencies"]
    deps --> check_features["Check feature requirements"]
    check_features --> board_config["Load board configuration"]
    board_config --> build_modules["Build all modules"]
    build_modules --> link["Link application"]
    link --> generate["Generate binary outputs\n(ELF, HEX, BIN)"]
    
    subgraph "Build Outputs"
        elf["$(ELFFILE)\nELF binary"]
        hex["$(HEXFILE)\nIntel HEX format"]
        bin["$(BINFILE)\nBinary format"]
    end
    
    generate --> elf
    generate --> hex
    generate --> bin
```

Sources: [Makefile.include:650-686](), [Makefile.include:722-784]()

## Key Make Variables

Important variables that control the build process:

| Variable | Purpose | Set By |
|----------|---------|--------|
| **APPLICATION** | Name of the application | Application Makefile |
| **BOARD** | Target board to build for | Application Makefile or command line |
| **USEMODULE** | List of modules to include | Application Makefile |
| **USEPKG** | External packages to include | Application Makefile |
| **FEATURES_REQUIRED** | Hardware features needed | Application Makefile |
| **FEATURES_PROVIDED** | Features provided by board/CPU | Board/CPU Makefile.features |
| **CFLAGS** | C compiler flags | Build system and toolchain files |
| **ELFFILE** | Path to output ELF file | Build system |
| **RIOTBASE** | Path to RIOT OS root directory | Makefile.include or environment |

Sources: [Makefile.include:43-59](), [makefiles/vars.inc.mk:1-107]()

## Automatic Module Initialization

RIOT uses an automatic initialization system for modules that need to be initialized at boot time. This is handled through the `auto_init` module and its submodules.

```mermaid
flowchart LR
    boot["System Boot"] --> auto_init["auto_init()\nMain initialization function"]
    
    auto_init --> ztimer["ztimer_init()"]
    auto_init --> random["auto_init_random()"]
    auto_init --> netif["gnrc_netif_init_devs()"]
    auto_init --> saul["saul_init_devs()"]
    
    subgraph "Initialization Priorities"
        prio_timer["PRIO_MOD_ZTIMER"]
        prio_random["PRIO_MOD_RANDOM"]
        prio_netif["PRIO_MOD_GNRC_NETIF"]
        prio_saul["PRIO_MOD_SAUL"]
    end
    
    ztimer --> prio_timer
    random --> prio_random
    netif --> prio_netif
    saul --> prio_saul
```

Sources: [sys/auto_init/auto_init.c:42-62](), [sys/auto_init/auto_init.c:229-233](), [sys/auto_init/auto_init.c:255-259]()

## Advanced Build System Features

### Docker Integration

The build system includes Docker support for reproducible builds across different development environments.

Sources: [makefiles/docker.inc.mk:1-10](), [makefiles/docker.inc.mk:142-166]()

### CI/Testing Support

Special variables and targets are available for continuous integration and testing:

- **RIOT_CI_BUILD**: Flag to enable CI-specific settings
- **BOARD_INSUFFICIENT_MEMORY**: List of boards known to have insufficient memory
- **info-buildsizes**: Target to display binary size information

Sources: [Makefile.include:513-539]()

### Cross-compilation Toolchains

The build system supports multiple toolchains through a flexible abstraction layer:

- **TOOLCHAIN**: Specifies which toolchain to use (gnu, llvm)
- **TOOLCHAINS_SUPPORTED**: Lists supported toolchains for a CPU

Sources: [Makefile.include:482-485]()

## Common Build Targets

| Target | Description |
|--------|-------------|
| **all** | Default target that builds the application |
| **flash** | Build and flash the application to the board |
| **term** | Open a terminal connection to the board |
| **debug** | Start a debugging session |
| **clean** | Remove build artifacts |
| **info-build** | Display information about the build configuration |

Sources: [Makefile.include:243](), [Makefile.include:814-865]()

## Conclusion

The RIOT OS build system provides a robust and flexible framework for building IoT applications across diverse hardware platforms. By understanding the Makefile hierarchy and dependency resolution process, developers can effectively customize builds, add new modules, and ensure hardware compatibility.

---

# Page: Module and Dependency System

# Module and Dependency System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.base](Makefile.base)
- [Makefile.dep](Makefile.dep)
- [Makefile.features](Makefile.features)
- [Makefile.include](Makefile.include)
- [dist/Makefile](dist/Makefile)
- [dist/testbed-support/Makefile.iotlab](dist/testbed-support/Makefile.iotlab)
- [dist/testbed-support/README.iotlab.md](dist/testbed-support/README.iotlab.md)
- [dist/tools/buildsystem_sanity_check/check.sh](dist/tools/buildsystem_sanity_check/check.sh)
- [dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py](dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py)
- [drivers/Kconfig](drivers/Kconfig)
- [drivers/Makefile.dep](drivers/Makefile.dep)
- [drivers/saul/init_devs/auto_init_saul_adc.c](drivers/saul/init_devs/auto_init_saul_adc.c)
- [drivers/saul/init_devs/auto_init_saul_gpio.c](drivers/saul/init_devs/auto_init_saul_gpio.c)
- [drivers/saul/init_devs/auto_init_saul_nrf_temperature.c](drivers/saul/init_devs/auto_init_saul_nrf_temperature.c)
- [drivers/saul/init_devs/init.c](drivers/saul/init_devs/init.c)
- [examples/basic/hello-world/README.md](examples/basic/hello-world/README.md)
- [makefiles/application.inc.mk](makefiles/application.inc.mk)
- [makefiles/arch/avr8.inc.mk](makefiles/arch/avr8.inc.mk)
- [makefiles/boards.inc.mk](makefiles/boards.inc.mk)
- [makefiles/cargo-settings.inc.mk](makefiles/cargo-settings.inc.mk)
- [makefiles/cargo-targets.inc.mk](makefiles/cargo-targets.inc.mk)
- [makefiles/cflags.inc.mk](makefiles/cflags.inc.mk)
- [makefiles/color.inc.mk](makefiles/color.inc.mk)
- [makefiles/deprecated_modules.inc.mk](makefiles/deprecated_modules.inc.mk)
- [makefiles/docker.inc.mk](makefiles/docker.inc.mk)
- [makefiles/info-global.inc.mk](makefiles/info-global.inc.mk)
- [makefiles/info.inc.mk](makefiles/info.inc.mk)
- [makefiles/pseudomodules.inc.mk](makefiles/pseudomodules.inc.mk)
- [makefiles/scan-build.inc.mk](makefiles/scan-build.inc.mk)
- [makefiles/toolchain/afl.inc.mk](makefiles/toolchain/afl.inc.mk)
- [makefiles/toolchain/gnu.inc.mk](makefiles/toolchain/gnu.inc.mk)
- [makefiles/toolchain/llvm.inc.mk](makefiles/toolchain/llvm.inc.mk)
- [makefiles/tools/gdb.inc.mk](makefiles/tools/gdb.inc.mk)
- [makefiles/tools/riotgen.inc.mk](makefiles/tools/riotgen.inc.mk)
- [makefiles/utils/ansi.mk](makefiles/utils/ansi.mk)
- [makefiles/utils/ansi_special.mk](makefiles/utils/ansi_special.mk)
- [makefiles/vars.inc.mk](makefiles/vars.inc.mk)
- [pkg/nimble/netif/Makefile](pkg/nimble/netif/Makefile)
- [pkg/nimble/netif/include/nimble_netif.h](pkg/nimble/netif/include/nimble_netif.h)
- [pkg/nimble/netif/include/nimble_netif_conn.h](pkg/nimble/netif/include/nimble_netif_conn.h)
- [pkg/nimble/netif/nimble_netif.c](pkg/nimble/netif/nimble_netif.c)
- [pkg/nimble/netif/nimble_netif_conn.c](pkg/nimble/netif/nimble_netif_conn.c)
- [sys/Makefile](sys/Makefile)
- [sys/Makefile.dep](sys/Makefile.dep)
- [sys/Makefile.include](sys/Makefile.include)
- [sys/auto_init/auto_init.c](sys/auto_init/auto_init.c)
- [sys/include/net/gnrc.h](sys/include/net/gnrc.h)
- [sys/include/net/gnrc/icmpv6.h](sys/include/net/gnrc/icmpv6.h)
- [sys/include/net/gnrc/icmpv6/echo.h](sys/include/net/gnrc/icmpv6/echo.h)
- [sys/include/net/gnrc/ipv6/hdr.h](sys/include/net/gnrc/ipv6/hdr.h)
- [sys/include/net/gnrc/netapi.h](sys/include/net/gnrc/netapi.h)
- [sys/include/net/gnrc/netapi/notify.h](sys/include/net/gnrc/netapi/notify.h)
- [sys/include/net/gnrc/netreg.h](sys/include/net/gnrc/netreg.h)
- [sys/include/net/gnrc/nettype.h](sys/include/net/gnrc/nettype.h)
- [sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h](sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h)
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
- [sys/rust_riotmodules/Cargo.toml](sys/rust_riotmodules/Cargo.toml)
- [sys/rust_riotmodules/src/lib.rs](sys/rust_riotmodules/src/lib.rs)
- [sys/shell/Makefile.dep](sys/shell/Makefile.dep)
- [sys/shell/cmds/coreclk.c](sys/shell/cmds/coreclk.c)
- [sys/shell/cmds/iw.c](sys/shell/cmds/iw.c)
- [sys/shell/cmds/openthread.c](sys/shell/cmds/openthread.c)
- [sys/shell/cmds/udp.c](sys/shell/cmds/udp.c)
- [sys/shell/cmds/udp.doc.md](sys/shell/cmds/udp.doc.md)
- [sys/shell/cmds/vfs.c](sys/shell/cmds/vfs.c)
- [sys/ztimer64/ztimer64.c](sys/ztimer64/ztimer64.c)

</details>



The RIOT OS module and dependency system provides a flexible, declarative approach to organizing and including functionality in applications. This document explains how modules are defined, how dependencies between modules are declared, and how the build system resolves these dependencies to determine which code to compile.

For information about creating new modules, see [Creating Modules](#X.X) (this would link to another wiki page).

## Core Concepts

### Modules Overview

```mermaid
graph TD
    subgraph "Module Types"
        regular["Regular Modules"]
        pseudo["Pseudomodules"]
        default["Default Modules"]
    end
    
    subgraph "Module Management"
        app["Application Makefile"] -->|"USEMODULE +="|selection["Module Selection"]
        app -->|"DISABLE_MODULE +="|disable["Disable Modules"]
        selection --> resolution["Dependency Resolution"]
        disable -->|"Remove from DEFAULT_MODULE"|resolution
        resolution --> final["Final Module List"]
        final --> build["Build Process"]
    end
    
    regular --> selection
    pseudo --> selection
    default -->|"Unless in DISABLE_MODULE"| resolution
```

Sources:
- [Makefile.include:430-436]()
- [makefiles/pseudomodules.inc.mk:1-20]()

### Module Types

RIOT OS uses several types of modules to organize functionality:

| Module Type | Description | Storage | Example |
|-------------|-------------|---------|---------|
| Regular Modules | Have source code that gets compiled | Directory with .c files | `shell`, `gnrc_netif` |
| Pseudomodules | No source files, enable features or pull in dependencies | Defined in pseudomodules.inc.mk | `log_color`, `ztimer_auto_adjust` |
| Default Modules | Included automatically unless disabled | Set via DEFAULT_MODULE | `auto_init`, `core` |

Regular modules provide actual functionality through their source code, while pseudomodules serve as feature flags or dependency collection points without adding source code of their own.

Sources:
- [makefiles/pseudomodules.inc.mk:1-20]()
- [sys/Makefile.dep:343-347]()

## Module Selection and Dependencies

### Module Selection Process

Module Selection and Dependency Resolution Flow

```mermaid
flowchart TD
    app["Application Makefile\nUSEMODULE += ..."] -->|"Initial"| initial["USEMODULE variable"]
    initial --> default["Add DEFAULT_MODULE\n(filtered by DISABLE_MODULE)"]
    default --> sort["sort and deduplicate\nMakefile.include:415"]
    sort --> dep_res["Dependency Resolution\nmakefiles/dependency_resolution.inc.mk"]
    
    subgraph "Dependency Sources (Makefile.dep files)"
        app_dep["Makefile.dep:2-3\nApplication deps"]
        board_dep["Makefile.dep:11\nBoard deps"]
        cpu_dep["Makefile.dep:14\nCPU deps"]
        ext_dep["Makefile.dep:18\nExternal module deps"]
        sys_dep["Makefile.dep:21\nsys/Makefile.dep"]
        drivers_dep["Makefile.dep:22\ndrivers/Makefile.dep"]
        pkg_dep["Makefile.dep:32\nPackage deps"]
    end
    
    dep_res -->|"Include and process"| app_dep
    dep_res --> board_dep
    dep_res --> cpu_dep
    dep_res --> ext_dep
    dep_res --> sys_dep
    dep_res --> drivers_dep
    dep_res --> pkg_dep
    
    app_dep -->|"Add to USEMODULE"| dep_res
    sys_dep -->|"Add to USEMODULE"| dep_res
    drivers_dep -->|"Add to USEMODULE"| dep_res
    
    dep_res -->|"Iterate until stable"| dep_res
    dep_res --> final["Final USEMODULE list"]
    final --> modules_inc["modules.inc.mk\nAdds -DMODULE_* flags"]
```

Sources:
- [Makefile.include:415-418]()
- [Makefile.dep:1-33]()
- [sys/Makefile.dep:1-50]()

### Dependency Resolution Process

Dependencies between modules are declared in `Makefile.dep` files using conditional Make statements. The build system includes these files and iteratively processes them until `USEMODULE` stabilizes (no new modules are added).

Dependency Declaration Patterns

```makefile
# Pattern 1: Direct module dependency (sys/Makefile.dep:44-46)
ifneq (,$(filter cpp,$(USEMODULE)))
  USEMODULE += cpp_new_delete
endif

# Pattern 2: Feature requirement (drivers/Makefile.dep:295-297)
ifneq (,$(filter saul_gpio,$(USEMODULE)))
  FEATURES_REQUIRED += periph_gpio
endif

# Pattern 3: Default module addition (sys/Makefile.dep:338-342)
ifneq (,$(filter saul_default,$(USEMODULE)))
  DEFAULT_MODULE += auto_init_saul
  DEFAULT_MODULE += saul_init_devs
  USEMODULE += saul
  USEMODULE += saul_reg
endif

# Pattern 4: Package dependency (Makefile.dep:92-94)
ifneq (,$(filter nimble_%,$(USEMODULE)))
  USEPKG += nimble
endif
```

The dependency resolution happens at [Makefile.include:418](), which includes `makefiles/dependency_resolution.inc.mk`. This file iteratively processes all `Makefile.dep` files until `USEMODULE` doesn't change between iterations.

Sources:
- [Makefile.dep:1-140]()
- [sys/Makefile.dep:44-47, 295-297, 338-342]()
- [Makefile.include:418]()

### Dependency File Processing Order

Dependency File Inclusion Order (from Makefile.dep)

```mermaid
flowchart TD
    start["Makefile.dep included at\nMakefile.include:418"] --> app_dep["Line 2-3:\n-include $(APPDIR)/Makefile.board.dep\n-include $(APPDIR)/Makefile.$(TOOLCHAIN).dep"]
    app_dep --> board_dep["Line 11:\n-include $(BOARDDIR)/Makefile.dep"]
    board_dep --> cpu_dep["Line 14:\n-include $(RIOTCPU)/$(CPU)/Makefile.dep"]
    cpu_dep --> ext_dep["Line 18:\n-include $(EXTERNAL_MODULE_PATHS:%=%Makefile.dep)"]
    ext_dep --> sys_dep["Line 21:\ninclude $(RIOTBASE)/sys/Makefile.dep"]
    sys_dep --> drivers_dep["Line 22:\ninclude $(RIOTBASE)/drivers/Makefile.dep"]
    drivers_dep --> boards_dep["Line 23:\ninclude $(RIOTBASE)/boards/Makefile.dep"]
    boards_dep --> module_dep["Line 26-29:\n-include $(USEMODULE:%=$(RIOTBASE)/drivers/%/Makefile.dep)\n-include $(USEMODULE:%=$(RIOTBASE)/sys/%/Makefile.dep)"]
    module_dep --> pkg_dep["Line 32:\n-include $(PKG_PATHS:%=%Makefile.dep)"]
    
    pkg_dep --> rules["Lines 34-140:\nDirect dependency rules"]
```

Each `Makefile.dep` file can add to `USEMODULE`, which triggers re-evaluation of all dependency files in subsequent resolution passes. The `-include` directive silently ignores missing files, while `include` fails if the file doesn't exist.

Sources:
- [Makefile.dep:1-140]()
- [Makefile.include:418]()

## Pseudomodules

Pseudomodules are special modules that don't have their own source code. They serve three main purposes:
1. **Feature flags**: Enable specific behavior in existing modules via `#ifdef MODULE_name` checks
2. **Dependency aggregators**: Pull in multiple related modules as a group
3. **Configuration options**: Control compile-time behavior without adding code

### Pseudomodule Definition and Usage

Pseudomodules are defined by adding their names to the `PSEUDOMODULES` variable in [makefiles/pseudomodules.inc.mk:1-638]():

```makefile
# Feature flag examples (pseudomodules.inc.mk:23-24)
PSEUDOMODULES += atomic_utils
PSEUDOMODULES += base64url

# Configuration option (pseudomodules.inc.mk:497-503)
PSEUDOMODULES += stdio_uart_onlcr
```

Pseudomodules are used in applications identically to regular modules:

```makefile
USEMODULE += stdio_uart_onlcr  # Enable DOS-style line endings in UART output
```

They can declare dependencies just like regular modules [sys/Makefile.dep:87-89]():

```makefile
ifneq (,$(filter base64url,$(USEMODULE)))
  USEMODULE += base64  # base64url requires base64
endif
```

The build system treats pseudomodules identically to regular modules in `USEMODULE`, but [Makefile.base:139-141]() filters them out when looking for source directories since they have no code to compile.

Sources:
- [makefiles/pseudomodules.inc.mk:1-638]()
- [sys/Makefile.dep:87-89]()
- [Makefile.base:139-141]()

### Common Pseudomodule Categories

Pseudomodules in makefiles/pseudomodules.inc.mk organized by purpose:

| Category | Examples | Purpose |
|----------|----------|---------|
| **Stdio Options** | `stdio_uart_onlcr` (line 502)<br>`stdio_cdc_acm` (line 485) | Configure standard I/O behavior |
| **Auto-init** | `auto_init_%` (line 625)<br>Exceptions at lines 626-633 | Control automatic module initialization |
| **Network Types** | `gnrc_nettype_ipv6` (line 157)<br>`gnrc_nettype_udp` (line 187) | Enable specific GNRC network protocol types |
| **Peripheral Features** | `periph_%` (line 602)<br>Exception: `periph_common` (line 603) | Enable peripheral driver submodules |
| **Protocol Features** | `nanocoap_%` (line 293)<br>`gcoap_dns` (line 90) | Enable optional protocol features |
| **Hardware Security** | `mpu_stack_guard` (line 272)<br>`mpu_noexec_ram` (line 280) | Hardware-based security features |
| **Logging/Debug** | `log` (line 255)<br>`dbgpin` (line 64) | Debugging and logging options |

The `NO_PSEUDOMODULES` variable [pseudomodules.inc.mk:586-603]() excludes certain names from being treated as pseudomodules even if they match wildcard patterns.

Sources:
- [makefiles/pseudomodules.inc.mk:23-638]()

## Auto-initialization System

Auto-initialization is a pseudomodule-controlled system that allows modules to register initialization functions to be called at system startup. While not strictly part of dependency resolution, it's tightly integrated with the module system.

### Auto-init Module Registration

Auto-init Registration for Module Initialization

```mermaid
flowchart TD
    module_enabled["IS_USED(MODULE_AUTO_INIT_ZTIMER)\nsys/auto_init/auto_init.c:43"] -->|"Compile-time check"| register["AUTO_INIT(ztimer_init,\n  AUTO_INIT_PRIO_MOD_ZTIMER)"]
    
    register -->|"Creates entry in"| xfa_array["XFA_INIT_CONST(auto_init_module_t,\n  auto_init_xfa)\nsys/auto_init/auto_init.c:33"]
    
    startup["System Boot"] --> auto_init_fn["auto_init()\nsys/auto_init/auto_init.c:353"]
    auto_init_fn -->|"for i=0 to XFA_LEN()"| iterate["_auto_init_module(&auto_init_xfa[i])\nsys/auto_init/auto_init.c:35-41"]
    
    iterate -->|"Calls"| init_fns["module->init()"]
    xfa_array -.->|"Sorted by priority"| iterate
```

Auto-init modules are pseudomodules [makefiles/pseudomodules.inc.mk:625]() with the pattern `auto_init_%`. Each one compiles a section in [sys/auto_init/auto_init.c:43-351]() that registers an initialization function via the `AUTO_INIT` macro.

The registration system uses XFA (cross-file arrays) to collect initialization functions at link time and sorts them by priority value.

Sources:
- [sys/auto_init/auto_init.c:33-358]()
- [makefiles/pseudomodules.inc.mk:625-633]()

### Integration with Module Dependencies

Auto-init modules are added as `DEFAULT_MODULE` entries when their parent modules are used. For example:

```makefile
# From sys/Makefile.dep:338-342
ifneq (,$(filter saul_default,$(USEMODULE)))
  DEFAULT_MODULE += auto_init_saul      # Auto-init pseudomodule
  DEFAULT_MODULE += saul_init_devs      # Actual init code
  USEMODULE += saul
  USEMODULE += saul_reg
endif
```

This pattern ensures initialization code is only included when the corresponding functionality is used, keeping binaries small.

Sources:
- [sys/Makefile.dep:338-342]()
- [drivers/saul/init_devs/init.c:28-140]()

## Build System Integration

### How Modules Are Integrated into the Build

Module to Build Artifact Flow

```mermaid
flowchart TD
    usemodule["USEMODULE (sorted, deduped)\nMakefile.include:415"] --> baselibs["BASELIBS list\nMakefile.include:562-563"]
    usemodule --> cflags["Add -DMODULE_xxx\nmodules.inc.mk"]
    
    baselibs --> dirs["DIRS = sys/ drivers/ etc.\nsys/Makefile:1-245"]
    dirs -->|"For each module dir"| makefile_base["Makefile.base\ncompiles module"]
    
    makefile_base --> src_discover["SRC discovery\nMakefile.base:61-72"]
    src_discover -->|"*.c files"| objc["OBJC (object files)\nMakefile.base:111-112"]
    
    subgraph "Module-specific Files"
        dep_file["module/Makefile.dep\nadds dependencies"]
        inc_file["module/Makefile.include\nadds CFLAGS, INCLUDES"]
    end
    
    dep_file -.->|"Already processed"| usemodule
    inc_file -->|"Included at lines 573-579"| cflags_final["Final CFLAGS"]
    inc_file --> includes["USEMODULE_INCLUDES\nMakefile.include:567-591"]
    
    cflags_final --> compile["Compile .c to .o\nMakefile.base:162-167"]
    includes --> compile
    objc --> compile
    
    compile --> module_a["module.a archive"]
    module_a --> link["Link ELFFILE\nMakefile.include:706-734"]
```

The build process:
1. `USEMODULE` determines which module directories to build [sys/Makefile:1-245]()
2. Each module's `Makefile.base` finds source files [Makefile.base:61-72]()
3. Module `Makefile.include` files add to `CFLAGS` and `INCLUDES` [Makefile.include:573-579]()
4. Sources compile to object files with module-specific flags [Makefile.base:162-167]()
5. Object files link into the final `ELFFILE` [Makefile.include:706-734]()

Sources:
- [Makefile.include:415, 562-563, 573-579, 706-734]()
- [Makefile.base:61-72, 111-112, 162-167]()
- [sys/Makefile:1-245]()

### Module Source Discovery and Submodules

Modules can organize their source code in two ways:

**1. Direct Discovery** [Makefile.base:61-63](): All `*.c` files in the module directory are automatically included if `SRC` is not set:

```makefile
ifeq ($(strip $(SRC))$(NO_AUTO_SRC),)
  SRC := $(filter-out $(SRC_NOLTO), $(wildcard *.c))
endif
```

**2. Submodule Pattern** [Makefile.base:40-56](): For modules with multiple submodules (e.g., `periph_uart`, `periph_spi`), the `SUBMODULES=1` flag enables selective source inclusion:

```makefile
ifeq (1, $(SUBMODULES))
  NO_AUTO_SRC := 1
  BASE_MODULE ?= $(MODULE)
  # For each periph_<name> in USEMODULE, add <name>.c to SRC
  SRC += $(wildcard \
           $(filter-out $(SUBMODULES_NO_SRC),\
             $(patsubst $(BASE_MODULE)_%,%.c,\
               $(filter $(BASE_MODULE)_%,$(USEMODULE)))))
endif
```

For example, if `USEMODULE` contains `periph_uart periph_spi`, and the module has `SUBMODULES=1` with `BASE_MODULE=periph`, then `uart.c` and `spi.c` are automatically added to `SRC`.

This pattern is used extensively in:
- Peripheral drivers (e.g., `drivers/periph_common/`)
- Network protocol submodules (e.g., `gnrc_nettype_%` pseudomodules)

Sources:
- [Makefile.base:40-72]()
- [makefiles/pseudomodules.inc.mk:602]()

## Practical Usage

### Using Modules in an Application

To use modules in an application, add them to the `USEMODULE` variable in your application's Makefile:

```makefile
APPLICATION = my_app
BOARD ?= native

# Include modules you want to use
USEMODULE += shell
USEMODULE += shell_cmds_default
USEMODULE += xtimer

# Disable default modules you don't want
DISABLE_MODULE += auto_init_random

include $(RIOTBASE)/Makefile.include
```

The build system will automatically resolve dependencies and include all necessary modules.

Sources:
- [dist/Makefile:9-14]()
- [Makefile.include:430-436]()

### Checking Module Usage

You can see which modules are being used with the `info-modules` target:

```bash
make info-modules
```

This will show:
- Modules directly requested by the application
- Modules added through dependencies
- Default modules included
- Modules that were explicitly disabled

Sources:
- [makefiles/info.inc.mk:49-51]()

## Advanced Module System Features

### Conditional Module Usage with Features

Modules can depend on hardware features, which are provided by specific boards and CPUs:

```makefile
# Module requiring a feature
ifneq (,$(filter saul_gpio,$(USEMODULE)))
  FEATURES_REQUIRED += periph_gpio
endif

# Feature provided by a board
FEATURES_PROVIDED += periph_gpio periph_uart
```

If a required feature isn't available, the build will either fail or skip the module, depending on configuration.

Sources:
- [Makefile.features:1-27]()
- [drivers/Makefile.dep:281-283]()

### Module Conflicts and Blacklisting

The module system can detect and handle conflicts between modules:

```makefile
# Example of detecting conflicting modules
ifneq (,$(filter auto_init_wdt_event auto_init_wdt_thread,$(USEMODULE)))
  $(error auto_init_wdt_event and auto_init_wdt_thread are mutually exclusive)
endif
```

Boards can also blacklist features they don't support, preventing modules that depend on those features from being used.

Sources:
- [sys/Makefile.dep:10-14]()
- [makefiles/info-global.inc.mk:67-70]()

## Conclusion

The RIOT OS module system provides a flexible, dependency-based approach to building applications. By selecting modules and letting the dependency resolution handle the details, developers can easily compose complex applications while ensuring all requirements are met.

This design allows RIOT OS to maintain a small core while offering a wide range of optional functionality through modules, keeping the resulting binaries efficient and tailored to the application's needs.

---

# Page: Board and CPU Support

# Board and CPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.base](Makefile.base)
- [Makefile.features](Makefile.features)
- [Makefile.include](Makefile.include)
- [cpu/esp32/Kconfig](cpu/esp32/Kconfig)
- [cpu/esp32/Kconfig.common](cpu/esp32/Kconfig.common)
- [cpu/esp32/Kconfig.esp32](cpu/esp32/Kconfig.esp32)
- [cpu/esp32/Kconfig.esp32c3](cpu/esp32/Kconfig.esp32c3)
- [cpu/esp32/Kconfig.esp32s2](cpu/esp32/Kconfig.esp32s2)
- [cpu/esp32/Kconfig.esp32s3](cpu/esp32/Kconfig.esp32s3)
- [cpu/esp32/Kconfig.esp32x](cpu/esp32/Kconfig.esp32x)
- [cpu/esp32/Makefile](cpu/esp32/Makefile)
- [cpu/esp32/Makefile.dep](cpu/esp32/Makefile.dep)
- [cpu/esp32/Makefile.features](cpu/esp32/Makefile.features)
- [cpu/esp32/Makefile.include](cpu/esp32/Makefile.include)
- [cpu/esp32/esp_ztimer.c](cpu/esp32/esp_ztimer.c)
- [cpu/esp32/include/adc_arch.h](cpu/esp32/include/adc_arch.h)
- [cpu/esp32/include/adc_arch_private.h](cpu/esp32/include/adc_arch_private.h)
- [cpu/esp32/include/can_esp.h](cpu/esp32/include/can_esp.h)
- [cpu/esp32/include/gpio_arch.h](cpu/esp32/include/gpio_arch.h)
- [cpu/esp32/include/irq_arch.h](cpu/esp32/include/irq_arch.h)
- [cpu/esp32/include/periph_cpu.h](cpu/esp32/include/periph_cpu.h)
- [cpu/esp32/include/periph_cpu_esp32.h](cpu/esp32/include/periph_cpu_esp32.h)
- [cpu/esp32/include/periph_cpu_esp32c3.h](cpu/esp32/include/periph_cpu_esp32c3.h)
- [cpu/esp32/include/periph_cpu_esp32s2.h](cpu/esp32/include/periph_cpu_esp32s2.h)
- [cpu/esp32/include/periph_cpu_esp32s3.h](cpu/esp32/include/periph_cpu_esp32s3.h)
- [cpu/esp32/include/sdkconfig.h](cpu/esp32/include/sdkconfig.h)
- [cpu/esp32/include/sdkconfig_esp32.h](cpu/esp32/include/sdkconfig_esp32.h)
- [cpu/esp32/include/sdkconfig_esp32c3.h](cpu/esp32/include/sdkconfig_esp32c3.h)
- [cpu/esp32/include/sdkconfig_esp32s2.h](cpu/esp32/include/sdkconfig_esp32s2.h)
- [cpu/esp32/include/sdkconfig_esp32s3.h](cpu/esp32/include/sdkconfig_esp32s3.h)
- [cpu/esp32/irq_arch.c](cpu/esp32/irq_arch.c)
- [cpu/esp32/periph/Kconfig](cpu/esp32/periph/Kconfig)
- [cpu/esp32/periph/adc.c](cpu/esp32/periph/adc.c)
- [cpu/esp32/periph/adc_arch_esp32h2.c](cpu/esp32/periph/adc_arch_esp32h2.c)
- [cpu/esp32/periph/adc_arch_esp32s3.c](cpu/esp32/periph/adc_arch_esp32s3.c)
- [cpu/esp32/periph/can.c](cpu/esp32/periph/can.c)
- [cpu/esp32/periph/dac.c](cpu/esp32/periph/dac.c)
- [cpu/esp32/periph/gpio.c](cpu/esp32/periph/gpio.c)
- [cpu/esp32/periph/gpio_arch_esp32h2.c](cpu/esp32/periph/gpio_arch_esp32h2.c)
- [cpu/esp32/periph/gpio_arch_esp32s3.c](cpu/esp32/periph/gpio_arch_esp32s3.c)
- [cpu/esp32/periph/i2c_hw.c](cpu/esp32/periph/i2c_hw.c)
- [cpu/esp32/periph/pm.c](cpu/esp32/periph/pm.c)
- [cpu/esp32/periph/pwm.c](cpu/esp32/periph/pwm.c)
- [cpu/esp32/periph/rtt.c](cpu/esp32/periph/rtt.c)
- [cpu/esp32/periph/rtt_hw_rtc.c](cpu/esp32/periph/rtt_hw_rtc.c)
- [cpu/esp32/periph/rtt_hw_sys.c](cpu/esp32/periph/rtt_hw_sys.c)
- [cpu/esp32/periph/spi.c](cpu/esp32/periph/spi.c)
- [cpu/esp32/periph/timer.c](cpu/esp32/periph/timer.c)
- [cpu/esp32/periph/uart.c](cpu/esp32/periph/uart.c)
- [cpu/esp32/startup.c](cpu/esp32/startup.c)
- [cpu/esp32/stdatomic.c](cpu/esp32/stdatomic.c)
- [cpu/esp32/syscalls.c](cpu/esp32/syscalls.c)
- [cpu/esp32/usb_reset.c](cpu/esp32/usb_reset.c)
- [cpu/esp8266/include/gpio_arch.h](cpu/esp8266/include/gpio_arch.h)
- [cpu/esp_common/include/gpio_arch_common.h](cpu/esp_common/include/gpio_arch_common.h)
- [cpu/esp_common/periph/i2c_sw.c](cpu/esp_common/periph/i2c_sw.c)
- [cpu/esp_common/periph/uart.c](cpu/esp_common/periph/uart.c)
- [cpu/native/Makefile](cpu/native/Makefile)
- [cpu/native/Makefile.include](cpu/native/Makefile.include)
- [cpu/native/include/c11_atomics_compat_cpu.hpp](cpu/native/include/c11_atomics_compat_cpu.hpp)
- [cpu/native/include/cpu.h](cpu/native/include/cpu.h)
- [cpu/native/include/native_internal.h](cpu/native/include/native_internal.h)
- [cpu/native/include/util/ucontext.h](cpu/native/include/util/ucontext.h)
- [cpu/native/mtd/Makefile](cpu/native/mtd/Makefile)
- [cpu/native/netdev_tap/Makefile](cpu/native/netdev_tap/Makefile)
- [cpu/native/socket_zep/Makefile](cpu/native/socket_zep/Makefile)
- [cpu/native/startup.c](cpu/native/startup.c)
- [cpu/native/syscalls.c](cpu/native/syscalls.c)
- [dist/Makefile](dist/Makefile)
- [dist/testbed-support/Makefile.iotlab](dist/testbed-support/Makefile.iotlab)
- [dist/testbed-support/README.iotlab.md](dist/testbed-support/README.iotlab.md)
- [dist/tools/buildsystem_sanity_check/check.sh](dist/tools/buildsystem_sanity_check/check.sh)
- [dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py](dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py)
- [examples/basic/hello-world/README.md](examples/basic/hello-world/README.md)
- [makefiles/application.inc.mk](makefiles/application.inc.mk)
- [makefiles/arch/avr8.inc.mk](makefiles/arch/avr8.inc.mk)
- [makefiles/boards.inc.mk](makefiles/boards.inc.mk)
- [makefiles/cargo-settings.inc.mk](makefiles/cargo-settings.inc.mk)
- [makefiles/cargo-targets.inc.mk](makefiles/cargo-targets.inc.mk)
- [makefiles/cflags.inc.mk](makefiles/cflags.inc.mk)
- [makefiles/color.inc.mk](makefiles/color.inc.mk)
- [makefiles/docker.inc.mk](makefiles/docker.inc.mk)
- [makefiles/info-global.inc.mk](makefiles/info-global.inc.mk)
- [makefiles/info.inc.mk](makefiles/info.inc.mk)
- [makefiles/scan-build.inc.mk](makefiles/scan-build.inc.mk)
- [makefiles/toolchain/afl.inc.mk](makefiles/toolchain/afl.inc.mk)
- [makefiles/toolchain/gnu.inc.mk](makefiles/toolchain/gnu.inc.mk)
- [makefiles/toolchain/llvm.inc.mk](makefiles/toolchain/llvm.inc.mk)
- [makefiles/tools/gdb.inc.mk](makefiles/tools/gdb.inc.mk)
- [makefiles/tools/riotgen.inc.mk](makefiles/tools/riotgen.inc.mk)
- [makefiles/utils/ansi.mk](makefiles/utils/ansi.mk)
- [makefiles/utils/ansi_special.mk](makefiles/utils/ansi_special.mk)
- [makefiles/vars.inc.mk](makefiles/vars.inc.mk)
- [sys/rust_riotmodules/Cargo.toml](sys/rust_riotmodules/Cargo.toml)
- [sys/rust_riotmodules/src/lib.rs](sys/rust_riotmodules/src/lib.rs)
- [sys/shell/Makefile](sys/shell/Makefile)

</details>



This page documents how RIOT's build system manages board and CPU configurations, including board selection, CPU identification, feature validation, and toolchain support. It explains the mechanisms that allow RIOT to support diverse hardware platforms through a unified build system interface.

For information about the module and dependency resolution that builds on top of board/CPU configuration, see [Module and Dependency System](#2.2). For details on the core Makefile infrastructure, see [Makefile Infrastructure](#2.1).

---

## Overview

Board and CPU support in RIOT is implemented through a hierarchical configuration system where:

1. **Boards** define the hardware platform (e.g., `samr21-xpro`, `native`, `esp32-wroom-32`)
2. **CPUs** define the processor family and model (e.g., `samd21`, `native`, `esp32`)
3. **Features** describe capabilities provided by hardware or required by applications
4. **Toolchains** provide the compilation tools for the target architecture

The build system validates that the selected board provides all required features and supports the chosen toolchain before compilation begins.

---

## Board Selection and Location

### Board Selection

The `BOARD` variable specifies the target hardware platform. It is typically set in the application's `Makefile` or via the command line:

```make
BOARD ?= native
```

The build system searches for the board definition in multiple directories defined by `BOARDSDIRS`:

```make
BOARDSDIRS := $(EXTERNAL_BOARD_DIRS) $(RIOTBOARD)
```

where `RIOTBOARD` defaults to `$(RIOTBASE)/boards` and `EXTERNAL_BOARD_DIRS` allows adding external board directories.

**Sources:** [Makefile.include:44-260]()

### Board Directory Resolution

The build system locates the board directory using the first match:

```make
BOARDDIR := $(word 1,$(foreach dir,$(BOARDSDIRS),$(wildcard $(dir)/$(BOARD)/.)))
```

If no matching directory is found, the build fails with an error message listing the searched directories.

**Sources:** [Makefile.include:246-260]()

### Board Resolution Flow Diagram

```mermaid
graph TD
    START["Application sets BOARD variable"]
    ALIAS["board_alias.inc.mk resolves aliases"]
    SEARCH["Search BOARDSDIRS for board"]
    FOUND{"Board<br/>directory<br/>found?"}
    ERROR["Error: Board does not exist"]
    LOAD["Load board Makefile.features"]
    
    START --> ALIAS
    ALIAS --> SEARCH
    SEARCH --> FOUND
    FOUND -->|No| ERROR
    FOUND -->|Yes| LOAD
    
    style ERROR fill:#f99
```

**Sources:** [Makefile.include:63-260](), [makefiles/board_alias.inc.mk]()

---

## CPU Configuration Variables

### CPU Hierarchy

RIOT uses a multi-level CPU identification system:

| Variable | Description | Example |
|----------|-------------|---------|
| `CPU` | CPU family | `esp32`, `samd21`, `native` |
| `CPU_MODEL` | Specific CPU model | `esp32`, `samd21g18a` |
| `CPU_FAM` | Sub-family within CPU | `esp32s3`, `esp32c3` |
| `CPU_ARCH` | Architecture | `xtensa`, `arm`, `rv32` |
| `CPU_CORE` | Core type | `xtensa-lx6`, `cortex-m0plus`, `rv32imc` |

These variables are defined in `boards/*/Makefile.features` and `cpu/*/Makefile.features` files, not in application Makefiles.

**Sources:** [Makefile.features:1-13](), [dist/tools/buildsystem_sanity_check/check.sh:209-223]()

### CPU Definition Example: ESP32

The ESP32 family demonstrates the hierarchical CPU definition:

```mermaid
graph LR
    subgraph "ESP32 Family"
        CPU["CPU = esp32"]
        
        subgraph "Variants"
            ESP32["CPU_FAM = esp32<br/>CPU_ARCH = xtensa<br/>CPU_CORE = xtensa-lx6"]
            ESP32C3["CPU_FAM = esp32c3<br/>CPU_ARCH = rv32<br/>CPU_CORE = rv32imc"]
            ESP32S3["CPU_FAM = esp32s3<br/>CPU_ARCH = xtensa<br/>CPU_CORE = xtensa-lx7"]
            ESP32C6["CPU_FAM = esp32c6<br/>CPU_ARCH = rv32<br/>CPU_CORE = rv32imac"]
        end
    end
    
    CPU --> ESP32
    CPU --> ESP32C3
    CPU --> ESP32S3
    CPU --> ESP32C6
```

**Sources:** [cpu/esp32/Makefile.features:1-18](), [cpu/esp32/Kconfig:1-46]()

### Where CPU Variables Are Set

CPU variables **must** be defined in `Makefile.features` files, not in `Makefile.include` or application `Makefile`:

- **Board's Makefile.features**: `boards/$(BOARD)/Makefile.features` sets `CPU` and optionally `CPU_MODEL`
- **CPU's Makefile.features**: `cpu/$(CPU)/Makefile.features` derives `CPU_ARCH`, `CPU_CORE`, `CPU_FAM`

The sanity check enforces this:

**Sources:** [dist/tools/buildsystem_sanity_check/check.sh:209-223]()

---

## Feature System

### Feature Types

The build system uses several feature-related variables:

| Variable | Set By | Purpose |
|----------|--------|---------|
| `FEATURES_PROVIDED` | Board/CPU/modules | Capabilities available on the platform |
| `FEATURES_REQUIRED` | Application/modules | Capabilities that must be present |
| `FEATURES_OPTIONAL` | Application/modules | Nice-to-have capabilities |
| `FEATURES_USED` | Build system | Actually used features after resolution |
| `FEATURES_MISSING` | Build system | Required features not available |
| `FEATURES_BLACKLIST` | Board/CPU | Features not supported on this platform |
| `FEATURES_USED_BLACKLISTED` | Build system | Used features that are blacklisted |

**Sources:** [Makefile.include:386-409](), [makefiles/vars.inc.mk:58-61]()

### Feature Validation Flow

```mermaid
graph TD
    LOAD_BOARD["Load board Makefile.features"]
    LOAD_CPU["Load CPU Makefile.features"]
    AUTO_ARCH["Auto-add arch_* features to FEATURES_REQUIRED"]
    AUTO_CORE["Auto-add cpu_core_* features to FEATURES_REQUIRED"]
    CHECK["features_check.inc.mk validates"]
    MISSING{"FEATURES_MISSING<br/>not empty?"}
    BLACKLIST{"FEATURES_USED_BLACKLISTED<br/>not empty?"}
    CONFLICT{"FEATURES_CONFLICTING<br/>not empty?"}
    ERROR["Build fails with error message"]
    CONTINUE["Continue build"]
    
    LOAD_BOARD --> LOAD_CPU
    LOAD_CPU --> AUTO_ARCH
    AUTO_ARCH --> AUTO_CORE
    AUTO_CORE --> CHECK
    CHECK --> MISSING
    MISSING -->|Yes| ERROR
    MISSING -->|No| BLACKLIST
    BLACKLIST -->|Yes| ERROR
    BLACKLIST -->|No| CONFLICT
    CONFLICT -->|Yes| ERROR
    CONFLICT -->|No| CONTINUE
```

**Sources:** [Makefile.include:401-409](), [Makefile.include:964-1037]()

### Feature Provision Rules

Features **must** be provided only in `Makefile.features` files:

```make
# Correct: In boards/samr21-xpro/Makefile.features
FEATURES_PROVIDED += periph_uart
FEATURES_PROVIDED += periph_spi

# Wrong: In boards/samr21-xpro/Makefile.include
FEATURES_PROVIDED += periph_uart  # Sanity check will fail
```

The sanity check enforces this rule to ensure features are known before dependency resolution.

**Sources:** [dist/tools/buildsystem_sanity_check/check.sh:78-91]()

---

## Board and CPU Makefile Structure

### File Organization

Each board and CPU has three key Makefiles:

```mermaid
graph LR
    subgraph "Board Directory"
        BF["Makefile.features<br/>(defines CPU, features)"]
        BI["Makefile.include<br/>(build configuration)"]
        BD["Makefile.dep<br/>(module dependencies)"]
    end
    
    subgraph "CPU Directory"
        CF["Makefile.features<br/>(defines arch, features)"]
        CI["Makefile.include<br/>(toolchain, CFLAGS)"]
        CD["Makefile.dep<br/>(module dependencies)"]
    end
    
    subgraph "Include Order"
        O1["1. Makefile.features"]
        O2["2. features_check.inc.mk"]
        O3["3. dependency_resolution.inc.mk"]
        O4["4. Makefile.include"]
    end
    
    BF -.loaded before.-> CF
    CF -.loaded before.-> O2
    O2 --> O3
    O3 --> BI
    BI -.loaded before.-> CI
```

**Sources:** [Makefile.include:386-429](), [Makefile.features:1-13]()

### Makefile.features

Defines CPU identification and provided features:

**Example: `boards/samr21-xpro/Makefile.features`**
```make
CPU = samd21
CPU_MODEL = samd21g18a

FEATURES_PROVIDED += periph_gpio
FEATURES_PROVIDED += periph_uart
```

**Example: `cpu/esp32/Makefile.features`**
```make
CPU_ARCH = xtensa
CPU_CORE = xtensa-lx6
FEATURES_PROVIDED += periph_flashpage
```

**Sources:** [cpu/esp32/Makefile.features:1-64](), [Makefile.features:1-13]()

### Makefile.include

Configures toolchain, compiler flags, and board-specific build settings:

**Example: `cpu/esp32/Makefile.include`**
```make
TARGET_ARCH ?= xtensa-$(CPU_FAM)-elf

INCLUDES += -I$(ESP32_SDK_DIR)/components
CFLAGS += -DCPU_FAM_$(call uppercase_and_underscore,$(CPU_FAM))

LINKFLAGS += -T$(BINDIR)/memory.ld
```

Key responsibilities:
- Set `TARGET_ARCH` for toolchain selection
- Define `INCLUDES` for header paths
- Configure `CFLAGS`, `LINKFLAGS`, `ARCHIVES`
- Specify flasher and debugger tools

**Sources:** [cpu/esp32/Makefile.include:1-485](), [Makefile.include:425-429]()

### Makefile.dep

Defines module dependencies (covered in [Module and Dependency System](#2.2)):

**Sources:** [cpu/esp32/Makefile.dep:1-217]()

---

## Toolchain Support and Validation

### Toolchain Selection

The `TOOLCHAIN` variable selects the compilation toolchain:

```make
TOOLCHAIN ?= gnu  # Default
# Alternatives: llvm, afl
```

Aliases are supported:
- `TOOLCHAIN=gcc` → `gnu`
- `TOOLCHAIN=clang` → `llvm`

**Sources:** [Makefile.include:208-228]()

### Toolchain Validation

CPUs define supported toolchains in `TOOLCHAINS_SUPPORTED`:

```make
# cpu/native/Makefile.include
TOOLCHAINS_SUPPORTED = gnu llvm afl
```

The build system validates the selected toolchain:

```make
ifeq (,$(filter $(TOOLCHAIN),$(TOOLCHAINS_SUPPORTED)))
  $(error The selected TOOLCHAIN=$(TOOLCHAIN) is not supported)
endif
```

**Sources:** [Makefile.include:463-467](), [Makefile.include:1016-1019](), [cpu/native/Makefile.include:19]()

### Toolchain Configuration Files

Each toolchain has a configuration file that defines compiler variables:

```mermaid
graph LR
    TOOLCHAIN["TOOLCHAIN variable"]
    GNU["makefiles/toolchain/gnu.inc.mk"]
    LLVM["makefiles/toolchain/llvm.inc.mk"]
    VARS["Sets: CC, CXX, AS, AR,<br/>LINK, CFLAGS, etc."]
    
    TOOLCHAIN -->|"gnu"| GNU
    TOOLCHAIN -->|"llvm"| LLVM
    GNU --> VARS
    LLVM --> VARS
```

**Sources:** [Makefile.include:467](), [makefiles/toolchain/gnu.inc.mk:1-74](), [makefiles/toolchain/llvm.inc.mk:1-147]()

---

## External Board Support

### EXTERNAL_BOARD_DIRS

Applications can add external board directories without modifying RIOT:

```make
# In application Makefile
EXTERNAL_BOARD_DIRS += $(CURDIR)/boards
BOARD = my_custom_board
```

Requirements:
- Must be set as an **environment variable**, not a command-line argument
- Will be searched before `$(RIOTBOARD)`
- External boards follow the same structure as in-tree boards

**Sources:** [Makefile.include:46-154](), [Makefile.include:98-109]()

### External Board Resolution

```mermaid
graph TD
    SET["Set EXTERNAL_BOARD_DIRS"]
    CHECK{"Origin is<br/>command line?"}
    ERROR["Error: Must be environment variable"]
    ABS["Convert to absolute paths"]
    SEARCH["Prepend to BOARDSDIRS"]
    RESOLVE["Standard board resolution"]
    
    SET --> CHECK
    CHECK -->|Yes| ERROR
    CHECK -->|No| ABS
    ABS --> SEARCH
    SEARCH --> RESOLVE
    
    style ERROR fill:#f99
```

**Sources:** [Makefile.include:98-109](), [Makefile.include:146-154]()

---

## Key Configuration Variables

### Board-Specific Variables

These variables are commonly set in board `Makefile.include` files:

| Variable | Purpose | Example |
|----------|---------|---------|
| `PROGRAMMER` | Default programmer for flashing | `jlink`, `openocd`, `esptool` |
| `PROGRAMMERS_SUPPORTED` | List of supported programmers | `openocd jlink` |
| `FLASHER` | Flash tool command | `$(RIOTTOOLS)/jlink/jlink.sh` |
| `DEBUGGER` | Debugger command | `$(RIOTTOOLS)/jlink/jlink.sh` |
| `PORT` | Serial port for terminal | `/dev/ttyUSB0` |
| `INCLUDES` | Board-specific include paths | `-I$(BOARDDIR)/include` |

**Sources:** [makefiles/vars.inc.mk:102-129](), [Makefile.include:426-427]()

### CPU-Specific Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `TARGET_ARCH` | GCC target triple | `arm-none-eabi`, `xtensa-esp32-elf` |
| `CFLAGS` | CPU-specific compiler flags | `-mcpu=cortex-m0plus` |
| `LINKFLAGS` | Linker flags | `-T$(RIOTBASE)/cpu/sam0_common/ldscripts/sam0.ld` |
| `ARCHIVES` | Additional libraries to link | `-lc -lgcc` |

**Sources:** [makefiles/vars.inc.mk:66-97](), [cpu/esp32/Makefile.include:114-120]()

---

## Board and CPU Integration Flow

### Complete Build Configuration Flow

```mermaid
graph TD
    START["make BOARD=xyz"]
    ALIAS["Resolve board aliases"]
    LOCATE["Locate BOARDDIR"]
    LOAD_BF["Load board Makefile.features<br/>(sets CPU, CPU_MODEL)"]
    LOAD_CF["Load CPU Makefile.features<br/>(sets CPU_ARCH, CPU_CORE, features)"]
    AUTO_FEAT["Auto-add arch_* and cpu_core_*<br/>to FEATURES_REQUIRED"]
    FEAT_CHECK["features_check.inc.mk<br/>(validates features)"]
    DEFAULT_MOD["Load default modules"]
    DEP_RES["dependency_resolution.inc.mk<br/>(resolve module dependencies)"]
    LOAD_BI["Load board Makefile.include"]
    LOAD_CI["Load CPU Makefile.include<br/>(sets toolchain variables)"]
    TOOLCHAIN["Load toolchain/*.inc.mk"]
    BUILD["Compile modules"]
    
    START --> ALIAS
    ALIAS --> LOCATE
    LOCATE --> LOAD_BF
    LOAD_BF --> LOAD_CF
    LOAD_CF --> AUTO_FEAT
    AUTO_FEAT --> FEAT_CHECK
    FEAT_CHECK --> DEFAULT_MOD
    DEFAULT_MOD --> DEP_RES
    DEP_RES --> LOAD_BI
    LOAD_BI --> LOAD_CI
    LOAD_CI --> TOOLCHAIN
    TOOLCHAIN --> BUILD
```

**Sources:** [Makefile.include:63-467](), [Makefile.features:1-13]()

### Variable Availability Timeline

Different variables become available at different stages of the build:

| Stage | Available Variables | Source |
|-------|---------------------|--------|
| Application Makefile | `BOARD`, `FEATURES_REQUIRED`, `USEMODULE` | User-defined |
| After board Makefile.features | `CPU`, `CPU_MODEL` | Board definition |
| After CPU Makefile.features | `CPU_ARCH`, `CPU_CORE`, `CPU_FAM`, `FEATURES_PROVIDED` | CPU definition |
| After features_check | `FEATURES_USED`, `FEATURES_MISSING` | Build system |
| After dependency_resolution | Final `USEMODULE` | Build system |
| After Makefile.include | `CC`, `CFLAGS`, `LINKFLAGS`, `TARGET_ARCH` | Board/CPU/toolchain |

**Sources:** [Makefile.include:386-467]()

---

## Platform-Specific Examples

### Native Platform

The native "CPU" allows running RIOT applications on the host system:

```make
# cpu/native/Makefile.include
TOOLCHAINS_SUPPORTED = gnu llvm afl

ifeq ($(OS) $(OS_ARCH),Linux x86_64)
  RUST_TARGET = x86_64-unknown-linux-gnu
endif
```

**Key characteristics:**
- No `CPU_MODEL` (defaults to `CPU`)
- Supports multiple toolchains including AFL (fuzzing)
- Uses host system's libc and syscalls
- Provides emulated peripherals

**Sources:** [cpu/native/Makefile.include:1-40](), [cpu/native/syscalls.c:1-530]()

### ESP32 Platform

ESP32 demonstrates complex multi-variant CPU support:

```make
# cpu/esp32/Makefile.include
ifeq (esp32,$(CPU_FAM))
  export FLASH_MODE ?= dout
  RAM_LEN = 176K
else ifeq (esp32c3,$(CPU_FAM))
  export FLASH_MODE ?= dio
  RAM_LEN = 320K
endif

TARGET_ARCH ?= $(if $(filter xtensa,$(CPU_ARCH)),\
                    xtensa-$(CPU_FAM)-elf,\
                    riscv32-esp-elf)
```

**Key characteristics:**
- Multiple `CPU_FAM` variants with different architectures (Xtensa, RISC-V)
- Integrates ESP-IDF SDK components
- Complex memory layout configuration
- Family-specific flash and RAM parameters

**Sources:** [cpu/esp32/Makefile.include:1-485](), [cpu/esp32/Makefile.features:1-64]()

---

## Querying Board and CPU Information

### Info Targets

The build system provides several targets for querying configuration:

| Target | Purpose |
|--------|---------|
| `info-build` | Shows complete build configuration |
| `info-boards-supported` | Lists boards that satisfy feature requirements |
| `info-boards-features-missing` | Shows why boards are unsupported |
| `info-cpu` | Displays CPU-related variables |
| `info-features-provided` | Lists features provided by board/CPU |

**Example:**
```bash
make BOARD=samr21-xpro info-build
make info-boards-supported
```

**Sources:** [makefiles/info.inc.mk:1-283](), [makefiles/info-global.inc.mk:1-131]()

### Programmatic Feature Checking

The build system evaluates each board against application requirements:

```make
$(foreach board,$(BOARDS),$(eval $(call board_unsatisfied_features,$(board))))
```

This allows filtering boards by capability, used in CI and tooling.

**Sources:** [makefiles/info-global.inc.mk:20-108]()

---

## Summary

Board and CPU support in RIOT is managed through:

1. **Hierarchical identification**: `BOARD` → `CPU` → `CPU_MODEL`/`CPU_FAM` → `CPU_ARCH`/`CPU_CORE`
2. **Feature-based validation**: `FEATURES_PROVIDED` vs `FEATURES_REQUIRED` determines build success
3. **Structured Makefiles**: `Makefile.features` defines capabilities, `Makefile.include` configures build
4. **Toolchain abstraction**: `TOOLCHAIN` selects compiler suite, validated against `TOOLCHAINS_SUPPORTED`
5. **External board support**: `EXTERNAL_BOARD_DIRS` enables custom boards without modifying RIOT

This architecture allows RIOT to support diverse hardware platforms from microcontrollers to emulated native targets while maintaining a consistent build interface.

**Sources:** [Makefile.include:1-1055](), [Makefile.features:1-13](), [makefiles/vars.inc.mk:1-160]()

---

# Page: Documentation and CI

# Documentation and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [dist/tools/doccheck/check.sh](dist/tools/doccheck/check.sh)
- [dist/tools/doccheck/exclude_patterns](dist/tools/doccheck/exclude_patterns)
- [dist/tools/doccheck/exclude_simple](dist/tools/doccheck/exclude_simple)
- [dist/tools/doccheck/generic_exclude_patterns](dist/tools/doccheck/generic_exclude_patterns)
- [dist/tools/doxygen/.gitignore](dist/tools/doxygen/.gitignore)
- [dist/tools/doxygen/Makefile](dist/tools/doxygen/Makefile)
- [dist/tools/zsh-completion/README.md](dist/tools/zsh-completion/README.md)
- [dist/tools/zsh-completion/zsh-riot.zsh](dist/tools/zsh-completion/zsh-riot.zsh)
- [doc/.gitignore](doc/.gitignore)
- [doc/doxygen/.gitignore](doc/doxygen/.gitignore)
- [doc/doxygen/Makefile](doc/doxygen/Makefile)
- [doc/doxygen/RIOTDoxygenLayout.xml](doc/doxygen/RIOTDoxygenLayout.xml)
- [doc/doxygen/footer.html](doc/doxygen/footer.html)
- [doc/doxygen/generate-changelog.py](doc/doxygen/generate-changelog.py)
- [doc/doxygen/header.html](doc/doxygen/header.html)
- [doc/doxygen/riot.doxyfile](doc/doxygen/riot.doxyfile)
- [doc/doxygen/src/changelog.md.tmp](doc/doxygen/src/changelog.md.tmp)
- [doc/doxygen/src/css/jquery.smartmenus.bootstrap.css](doc/doxygen/src/css/jquery.smartmenus.bootstrap.css)
- [doc/doxygen/src/css/riot.css](doc/doxygen/src/css/riot.css)
- [doc/doxygen/src/css/riot.less](doc/doxygen/src/css/riot.less)
- [doc/doxygen/src/favicon.png](doc/doxygen/src/favicon.png)
- [doc/doxygen/src/js/jquery.scrollTo.min.js](doc/doxygen/src/js/jquery.scrollTo.min.js)
- [doc/doxygen/src/js/jquery.smartmenus.bootstrap.min.js](doc/doxygen/src/js/jquery.smartmenus.bootstrap.min.js)
- [doc/doxygen/src/js/jquery.smartmenus.min.js](doc/doxygen/src/js/jquery.smartmenus.min.js)
- [doc/doxygen/src/js/menu.js](doc/doxygen/src/js/menu.js)
- [doc/doxygen/src/js/riot-doxy.js](doc/doxygen/src/js/riot-doxy.js)
- [doc/doxygen/src/mainpage.md](doc/doxygen/src/mainpage.md)
- [doc/guides/build-system/advanced_build_system_tricks.md](doc/guides/build-system/advanced_build_system_tricks.md)
- [doc/guides/getting-started/building_example.mdx](doc/guides/getting-started/building_example.mdx)
- [doc/guides/getting-started/installing.mdx](doc/guides/getting-started/installing.mdx)
- [doc/guides/misc/release_cycle.md](doc/guides/misc/release_cycle.md)
- [doc/starlight/templates/GOVERNANCE.template.md](doc/starlight/templates/GOVERNANCE.template.md)
- [drivers/pir/include/pir_params.h](drivers/pir/include/pir_params.h)
- [makefiles/app_dirs.inc.mk](makefiles/app_dirs.inc.mk)
- [tests/build_system/external_unittests/Makefile](tests/build_system/external_unittests/Makefile)
- [tests/build_system/external_unittests/README.md](tests/build_system/external_unittests/README.md)
- [tests/build_system/external_unittests/external_tests_dir/tests-out_of_tree/Makefile](tests/build_system/external_unittests/external_tests_dir/tests-out_of_tree/Makefile)
- [tests/build_system/external_unittests/external_tests_dir/tests-out_of_tree/tests-out-of-tree.c](tests/build_system/external_unittests/external_tests_dir/tests-out_of_tree/tests-out-of-tree.c)
- [tests/build_system/external_unittests/main.c](tests/build_system/external_unittests/main.c)
- [tests/build_system/external_unittests/map.h](tests/build_system/external_unittests/map.h)
- [tests/build_system/external_unittests/tests-in_tree/Makefile](tests/build_system/external_unittests/tests-in_tree/Makefile)
- [tests/build_system/external_unittests/tests-in_tree/tests-in-tree.c](tests/build_system/external_unittests/tests-in_tree/tests-in-tree.c)
- [tests/unittests/Makefile](tests/unittests/Makefile)

</details>



This document describes RIOT's documentation generation system and continuous integration infrastructure. It covers Doxygen-based API documentation, quality validation tools, and the unit testing framework. For information about the general build system, see [Build System](#2). For details on running specific tests, see [Unit Testing](#6.2).

## Overview

RIOT's documentation and CI system consists of three major components:

1. **Doxygen Documentation Generation**: API documentation extracted from source code comments
2. **Documentation Quality Checks**: Validation tools that enforce documentation standards
3. **Unit Testing Framework**: Embedded unit tests with automated discovery and execution

All components integrate with the build system and are designed to run both locally and in CI environments.

## Doxygen Documentation System

### Configuration and Build Targets

The Doxygen system is configured through `doc/doxygen/riot.doxyfile` and controlled via Make targets defined in the root `Makefile` and `doc/doxygen/Makefile`.

```mermaid
graph TB
    subgraph "Make Targets"
        doc["make doc<br/>(HTML output)"]
        doc_man["make doc-man<br/>(man pages)"]
        doc_latex["make doc-latex<br/>(LaTeX output)"]
        doc_ci["make doc-ci<br/>(CI build)"]
    end
    
    subgraph "Doxygen Configuration"
        doxyfile["riot.doxyfile"]
        layout["RIOTDoxygenLayout.xml"]
        header["header.html"]
        footer["footer.html"]
    end
    
    subgraph "Source Processing"
        features_yaml["features.yaml"]
        features_script["features_yaml2mx.py"]
        feature_md["feature_list.md"]
        changelog_gen["generate-changelog.py"]
        changelog_md["changelog.md"]
    end
    
    subgraph "Output"
        html["HTML Documentation"]
        man["Man Pages"]
        latex["LaTeX Output"]
    end
    
    doc --> doxyfile
    doc_man --> doxyfile
    doc_latex --> doxyfile
    doc_ci --> version_check["Doxygen Version Check"]
    
    doxyfile --> layout
    doxyfile --> header
    doxyfile --> footer
    
    features_yaml --> features_script
    features_script --> feature_md
    feature_md --> doxyfile
    
    changelog_gen --> changelog_md
    changelog_md --> doxyfile
    
    doxyfile --> html
    doxyfile --> man
    doxyfile --> latex
```

**Sources**: [Makefile:9-13](), [doc/doxygen/Makefile:49-50](), [doc/doxygen/Makefile:80-110]()

### Key Build Targets

| Target | Description | Output Location |
|--------|-------------|-----------------|
| `doc` | Generate HTML documentation | `doc/doxygen/html/` |
| `doc-man` | Generate man pages | `doc/doxygen/man/` |
| `doc-latex` | Generate LaTeX output | `doc/doxygen/latex/` |
| `doc-ci` | Build with CI-specific Doxygen version | Same as `doc` |
| `docclean` | Remove generated documentation | N/A |

**Sources**: [Makefile:9-20](), [doc/doxygen/Makefile:49-95]()

### Doxygen Version Management

The CI build system can automatically download and build a specific Doxygen version to ensure consistency across different environments.

```mermaid
graph LR
    subgraph "Version Selection"
        pkg_version["DOXYGEN_VERSION<br/>env variable"]
        min_version["DOXYGEN_MIN_VERSION<br/>= 1.15.0"]
    end
    
    subgraph "Platform Detection"
        platform_check{"Linux x86_64?"}
        binary_available{"Binary<br/>available?"}
    end
    
    subgraph "Build Methods"
        download_binary["download_binary:<br/>Download prebuilt"]
        build_source["build_source:<br/>Clone and compile"]
    end
    
    subgraph "Doxygen Executable"
        doxygen_bin["dist/tools/doxygen/doxygen"]
    end
    
    pkg_version --> platform_check
    platform_check -->|Yes| binary_available
    platform_check -->|No| build_source
    binary_available -->|Yes| download_binary
    binary_available -->|No| build_source
    
    download_binary --> doxygen_bin
    build_source --> doxygen_bin
    
    doxygen_bin --> doc_generation["Documentation<br/>Generation"]
```

**Sources**: [doc/doxygen/Makefile:30-43](), [dist/tools/doxygen/Makefile:9-103]()

The version check in `doc/doxygen/Makefile` warns developers if their local Doxygen version is older than `DOXYGEN_MIN_VERSION`:

**Sources**: [doc/doxygen/Makefile:52-63]()

### Doxygen Configuration Details

The main configuration file `doc/doxygen/riot.doxyfile` specifies key settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `PROJECT_NAME` | "RIOT OS" | Documentation title |
| `PROJECT_BRIEF` | "The friendly Operating System for the Internet of Things" | Tagline |
| `OPTIMIZE_OUTPUT_FOR_C` | YES | C-specific optimizations |
| `JAVADOC_AUTOBRIEF` | YES | First line is brief description |
| `EXTRACT_STATIC` | YES | Include static functions |
| `LAYOUT_FILE` | RIOTDoxygenLayout.xml | Custom page layout |
| `MARKDOWN_SUPPORT` | YES | Enable Markdown in comments |

**Sources**: [doc/doxygen/riot.doxyfile:45-57](), [doc/doxygen/riot.doxyfile:208](), [doc/doxygen/riot.doxyfile:291](), [doc/doxygen/riot.doxyfile:353](), [doc/doxygen/riot.doxyfile:566](), [doc/doxygen/riot.doxyfile:847]()

### Custom Aliases and Styling

RIOT defines custom Doxygen aliases for common documentation patterns:

```c
// In source code, you can use:
/**
 * @experimental
 * This feature is experimental and may change
 */
```

This expands to a styled warning box in the generated documentation.

**Sources**: [doc/doxygen/riot.doxyfile:283]()

The documentation uses a custom Bootstrap-based theme with RIOT branding:

- Custom CSS: `doc/doxygen/src/css/riot.less` compiled to `riot.css`
- Color scheme variables: `doc/doxygen/src/css/variables.less`
- Custom JavaScript: `doc/doxygen/src/js/riot-doxy.js`
- Bootstrap integration: `doc/doxygen/src/js/jquery.smartmenus.bootstrap.min.js`

**Sources**: [doc/doxygen/Makefile:96-101](), [doc/doxygen/src/css/riot.less:1-474]()

## Documentation Quality Checks

### The doccheck Tool

The `dist/tools/doccheck/check.sh` script validates generated documentation for warnings and errors. It is executed by the `make doc` target when `DOCUMENTATION_FORMAT=check`.

```mermaid
graph TB
    subgraph "Execution Flow"
        trigger["make doc<br/>or make doc-ci"]
        set_format["DOCUMENTATION_FORMAT=check"]
        run_doxygen["Execute Doxygen"]
        capture_output["Capture stderr/stdout"]
    end
    
    subgraph "Filtering"
        raw_output["Raw Doxygen Output"]
        exclude_simple["Filter via<br/>exclude_simple"]
        exclude_patterns["Filter via<br/>exclude_patterns"]
        generic_exclude["Filter via<br/>generic_exclude_patterns"]
        filtered_output["Filtered Output"]
    end
    
    subgraph "Validation Checks"
        check_warnings["Check for warnings"]
        check_groups["Validate @defgroup<br/>definitions"]
        check_ingroups["Validate @ingroup<br/>references"]
        undefined_groups["Find undefined<br/>groups"]
        duplicate_groups["Find duplicate<br/>definitions"]
    end
    
    subgraph "Results"
        github_annotate["GitHub Annotations<br/>(if in CI)"]
        error_output["Error Messages"]
        exit_code["Exit Code<br/>(0=success, 2=failure)"]
    end
    
    trigger --> set_format
    set_format --> run_doxygen
    run_doxygen --> capture_output
    capture_output --> raw_output
    
    raw_output --> exclude_simple
    exclude_simple --> exclude_patterns
    exclude_patterns --> generic_exclude
    generic_exclude --> filtered_output
    
    filtered_output --> check_warnings
    filtered_output --> check_groups
    check_groups --> check_ingroups
    check_ingroups --> undefined_groups
    check_ingroups --> duplicate_groups
    
    check_warnings --> github_annotate
    undefined_groups --> github_annotate
    duplicate_groups --> github_annotate
    
    github_annotate --> error_output
    error_output --> exit_code
```

**Sources**: [dist/tools/doccheck/check.sh:1-174]()

### Exclusion Patterns

Three exclusion files filter out known acceptable warnings:

1. **`exclude_simple`**: Exact string matches for known false positives
   - Example: `warning: explicit link request to 'esp32_application_specific_board_configuration' could not be resolved`
   
**Sources**: [dist/tools/doccheck/exclude_simple:1-21]()

2. **`exclude_patterns`**: Board-specific regex patterns
   - Example: `cpu/esp32/include/periph_cpu_esp32\.h:[0-9]+: warning: Member GPIO[0-9]+ \(macro definition\)`
   
**Sources**: [dist/tools/doccheck/exclude_patterns:1-21]()

3. **`generic_exclude_patterns`**: Generic patterns for acceptable warnings
   - Example: `warning: Member ADC_NUMOF \(macro definition\) of`
   
**Sources**: [dist/tools/doccheck/generic_exclude_patterns:1-80]()

### Group Validation

The script validates Doxygen groups to ensure:

1. All `@ingroup` references point to defined `@defgroup` tags
2. No `@defgroup` is defined multiple times
3. Groups are consistently documented

```bash
# Example validation logic
DEFINED_GROUPS=$(echo "${ALL_RAW_DEFGROUP}" | \
                    grep -oE '@defgroup[ ]+[^ ]+' | \
                    grep -oE '[^ ]+$' | \
                    sort)
```

**Sources**: [dist/tools/doccheck/check.sh:87-171]()

### GitHub Annotations

When running in CI, the script generates GitHub annotations for errors:

```bash
github_annotate_error "${FILENAME}" "${LINENR}" "${DETAILS}"
```

This creates inline comments in pull requests pointing to the exact location of documentation issues.

**Sources**: [dist/tools/doccheck/check.sh:62-72]()

## Unit Testing Framework

### Test Discovery and Structure

RIOT uses the embUnit framework for unit testing. Tests are automatically discovered and compiled from directories matching the pattern `tests-*`.

```mermaid
graph TB
    subgraph "Test Discovery"
        search_dirs["UNIT_TEST_SEARCH_DIRS<br/>= CURDIR + EXTERNAL_UNITTEST_DIRS"]
        find_tests["Find tests-*/Makefile"]
        unit_tests_var["UNIT_TESTS variable"]
    end
    
    subgraph "Test Directories"
        in_tree["tests/unittests/<br/>tests-*/<br/>(in-tree)"]
        external["EXTERNAL_UNITTEST_DIRS<br/>tests-*/<br/>(out-of-tree)"]
    end
    
    subgraph "Build Process"
        each_test["For each test:"]
        module_build["Build as module"]
        link_baselibs["Link to BASELIBS"]
        main_c["main.c with<br/>TEST_SUITES macro"]
    end
    
    subgraph "Execution"
        run_test["Execute binary"]
        embunit["embUnit framework"]
        test_output["Test results"]
    end
    
    search_dirs --> in_tree
    search_dirs --> external
    in_tree --> find_tests
    external --> find_tests
    find_tests --> unit_tests_var
    
    unit_tests_var --> each_test
    each_test --> module_build
    module_build --> link_baselibs
    link_baselibs --> main_c
    
    main_c --> run_test
    run_test --> embunit
    embunit --> test_output
```

**Sources**: [tests/unittests/Makefile:10-58]()

### Test Directory Structure

Unit tests can be located in two places:

1. **In-tree tests**: Located in `tests/unittests/tests-*/`
2. **External tests**: Specified via `EXTERNAL_UNITTEST_DIRS`

Each test directory must contain:
- `Makefile` (typically just includes `Makefile.base`)
- `*.c` source files with test implementation
- Optional `Makefile.include` for additional configuration

**Sources**: [tests/unittests/Makefile:10-13](), [tests/build_system/external_unittests/Makefile:6]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Make as Make System
    participant Discovery as Test Discovery
    participant Build as Build System
    participant Main as main.c
    participant embUnit as embUnit Framework
    participant Tests as Test Suites
    
    Make->>Discovery: Execute with UNIT_TESTS=<br/>or auto-discover
    Discovery->>Discovery: Find tests-*/Makefile
    Discovery->>Make: Return UNIT_TESTS list
    Make->>Build: Compile each test as module
    Build->>Build: Link modules to BASELIBS
    Build->>Main: Define TEST_SUITES macro
    Main->>Main: Generate RUN_TEST_SUITE calls
    Main->>embUnit: Initialize framework
    Main->>Tests: Call tests_<suite>() for each
    Tests->>embUnit: Execute test fixtures
    embUnit->>Main: Return results
    Main->>Make: Exit with status code
```

**Sources**: [tests/unittests/Makefile:15-89](), [tests/build_system/external_unittests/main.c:14-50]()

### Main Test Entry Point

The unittest main is generated with a macro that expands test suite names:

```c
#define TEST_SUITES 'tests-foo,tests-bar'

// Expands to:
void tests_foo(void);
void tests_bar(void);

tests_foo();
tests_bar();
```

**Sources**: [tests/unittests/Makefile:88](), [tests/build_system/external_unittests/main.c:14-20]()

### Test Configuration

Key configuration options in `tests/unittests/Makefile`:

| Option | Purpose |
|--------|---------|
| `DISABLE_MODULE += auto_init auto_init_%` | Prevent automatic initialization |
| `FEATURES_BLACKLIST += highlevel_stdio` | Exclude boards needing USB stdio |
| `CFLAGS_ASAN` | Enable AddressSanitizer on native boards |
| `THREAD_STACKSIZE_MAIN=THREAD_STACKSIZE_LARGE` | Increase main thread stack |

**Sources**: [tests/unittests/Makefile:44-64]()

### Address Sanitizer Support

On native platforms, tests can be built with AddressSanitizer for detecting memory errors:

```makefile
ASAN_BOARDS ?= native32 native64
ifneq (, $(filter $(ASAN_BOARDS), $(BOARD)))
  CFLAGS += $(CFLAGS_ASAN)
  LINKFLAGS += $(LINKFLAGS_ASAN)
endif
```

**Sources**: [tests/unittests/Makefile:66-71]()

## CI Integration

### CI-Specific Targets

The documentation system provides special targets for CI environments:

```mermaid
graph LR
    subgraph "CI Trigger"
        ci_make["make doc-ci"]
    end
    
    subgraph "Doxygen Download"
        pkg_version["PKG_VERSION=<br/>DOXYGEN_MIN_VERSION"]
        pkg_sha512["PKG_SHA512=<br/>archive checksum"]
        download["Download/Build<br/>Doxygen"]
    end
    
    subgraph "Build"
        doc_build["make doc with<br/>DOXYGEN=dist/tools/doxygen/doxygen"]
    end
    
    subgraph "Validation"
        doccheck["dist/tools/doccheck/check.sh"]
        github_api["GitHub Annotations API"]
    end
    
    ci_make --> pkg_version
    pkg_version --> pkg_sha512
    pkg_sha512 --> download
    download --> doc_build
    doc_build --> doccheck
    doccheck --> github_api
```

**Sources**: [doc/doxygen/Makefile:74-77]()

### Platform Detection

The build system optimizes for CI environments by downloading pre-built binaries on Linux x86_64:

**Sources**: [dist/tools/doxygen/Makefile:40-72]()

### GitHub Annotations Integration

The doccheck script integrates with GitHub's annotation API when running in CI:

```bash
github_annotate_setup() {
    # Detect if running in GitHub Actions
    # Initialize annotation system
}

github_annotate_error() {
    local FILENAME=$1
    local LINENR=$2
    local DETAILS=$3
    # Create annotation
}
```

**Sources**: [dist/tools/doccheck/check.sh:27](), [dist/tools/doccheck/check.sh:61-72]()

### Reproducible Builds

When `RIOT_CI_BUILD=1` is set, the build system:
- Reduces verbosity
- Ensures reproducible output
- Disables timestamps in documentation

**Sources**: [doc/doxygen/riot.doxyfile:528]()

## Web Interface Customization

### Bootstrap-Based Theme

RIOT's documentation uses a heavily customized Bootstrap theme for the web interface.

```mermaid
graph TB
    subgraph "Style Sources"
        config_json["config.json<br/>(color variables)"]
        variables_less["variables.less<br/>(generated)"]
        riot_less["riot.less<br/>(custom styles)"]
    end
    
    subgraph "Compilation"
        lessc["lessc compiler"]
        riot_css["riot.css"]
    end
    
    subgraph "JavaScript"
        jquery["jquery.min.js"]
        smartmenus["jquery.smartmenus.min.js"]
        bootstrap_sm["jquery.smartmenus.bootstrap.min.js"]
        riot_doxy["riot-doxy.js<br/>(custom behavior)"]
    end
    
    subgraph "HTML Templates"
        header["header.html"]
        footer["footer.html"]
    end
    
    subgraph "Output"
        html_pages["Generated HTML<br/>Documentation"]
    end
    
    config_json --> variables_less
    variables_less --> riot_less
    riot_less --> lessc
    lessc --> riot_css
    
    riot_css --> html_pages
    jquery --> html_pages
    smartmenus --> html_pages
    bootstrap_sm --> html_pages
    riot_doxy --> html_pages
    header --> html_pages
    footer --> html_pages
```

**Sources**: [doc/doxygen/Makefile:96-101](), [doc/doxygen/header.html:1-99](), [doc/doxygen/footer.html:1-14]()

### Custom Responsive Behavior

The `riot-doxy.js` script implements responsive behavior for the navigation sidebar:

- Hides sidebar on narrow screens (< 750px)
- Adjusts table of contents styling
- Manages sidebar resizing

**Sources**: [doc/doxygen/src/js/riot-doxy.js:41-83]()

### Navigation Menu Integration

SmartMenus provides the dropdown navigation system with Bootstrap integration:

**Sources**: [doc/doxygen/src/js/menu.js:1-45](), [doc/doxygen/src/js/jquery.smartmenus.bootstrap.min.js:1-4]()

### Custom Layout

The `RIOTDoxygenLayout.xml` file defines the page structure, including:

- Navigation tabs (Boards, Modules, Classes, Files, Examples)
- Custom ordering of sections
- Visibility of inherited members and other features

**Sources**: [doc/doxygen/RIOTDoxygenLayout.xml:1-196]()

## Command Reference

### Documentation Build Commands

```bash
# Generate HTML documentation
make doc

# Generate with CI-specific Doxygen version
make doc-ci

# Generate man pages
make doc-man

# Generate LaTeX output
make doc-latex

# Clean documentation
make docclean
```

### Unit Test Commands

```bash
# Run all discovered tests
cd tests/unittests
make BOARD=native all flash term

# Run specific tests
make UNIT_TESTS="tests-foo tests-bar" BOARD=native all

# List available tests
make info-unittests

# Run with Address Sanitizer
make BOARD=native64 all
```

### Quality Check Commands

```bash
# Run documentation checks manually
./dist/tools/doccheck/check.sh

# Check in CI mode
DOCUMENTATION_FORMAT=check make doc
```

**Sources**: [Makefile:9-20](), [tests/unittests/Makefile:79-89](), [dist/tools/doccheck/check.sh:19-21]()

---

# Page: Core OS Architecture

# Core OS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [makefiles/arch/native.inc.mk](makefiles/arch/native.inc.mk)
- [sys/cpp11-compat/condition_variable.cpp](sys/cpp11-compat/condition_variable.cpp)
- [sys/cpp11-compat/include/riot/chrono.hpp](sys/cpp11-compat/include/riot/chrono.hpp)
- [sys/cpp11-compat/include/riot/condition_variable.hpp](sys/cpp11-compat/include/riot/condition_variable.hpp)
- [sys/cpp11-compat/include/riot/detail/thread_util.hpp](sys/cpp11-compat/include/riot/detail/thread_util.hpp)
- [sys/cpp11-compat/include/riot/mutex.hpp](sys/cpp11-compat/include/riot/mutex.hpp)
- [sys/cpp11-compat/include/riot/thread.hpp](sys/cpp11-compat/include/riot/thread.hpp)
- [sys/cpp11-compat/thread.cpp](sys/cpp11-compat/thread.cpp)
- [sys/include/schedstatistics.h](sys/include/schedstatistics.h)
- [sys/ps/ps.c](sys/ps/ps.c)
- [sys/schedstatistics/Makefile](sys/schedstatistics/Makefile)
- [sys/schedstatistics/schedstatistics.c](sys/schedstatistics/schedstatistics.c)

</details>



## Purpose and Scope

This document describes the core operating system components of RIOT, including the threading model, scheduler implementation, inter-process communication (IPC) mechanisms, and synchronization primitives. It provides an architectural overview of how threads are created and managed, how the scheduler makes scheduling decisions, and how threads communicate and synchronize.

For detailed information about specific subsystems, see:
- Thread lifecycle and management details: [Thread Management](#3.1)
- Message passing and IPC mechanisms: [Messaging and IPC](#3.2)
- Mutex, condition variable, and semaphore implementation: [Synchronization Primitives](#3.3)

## Overview

RIOT's core OS implements a **tickless, preemptive, priority-based scheduler** with support for multi-threading. The design emphasizes minimal overhead and real-time responsiveness for resource-constrained embedded systems. Key characteristics include:

- **Fixed priority scheduling**: Lower numeric priority values indicate higher priority (0 is highest)
- **Preemptive multitasking**: Higher-priority threads preempt lower-priority threads
- **Tickless operation**: No periodic timer interrupts for context switching
- **O(1) scheduling**: Constant-time scheduler decisions using a bitcache
- **Multiple IPC mechanisms**: Messages, mailboxes, and thread flags for inter-thread communication
- **Priority inheritance**: Mutex implementation supports priority inheritance to prevent priority inversion

The core OS is implemented primarily in [core/]() directory, with key components in [core/sched.c](), [core/thread.c](), [core/msg.c](), [core/mutex.c](), and related files.

## Thread Control Block Architecture

### Thread Structure

The `thread_t` structure (defined in [core/include/thread.h:167-208]()) serves as the Thread Control Block (TCB) for each thread in the system. It contains all state necessary to manage a thread's lifecycle and execution context.

**Diagram: Thread Control Block Structure**

```mermaid
graph TB
    subgraph thread_t["thread_t (Thread Control Block)"]
        sp["sp: char*<br/>Stack Pointer"]
        status["status: thread_status_t<br/>Thread State"]
        priority["priority: uint8_t<br/>Scheduling Priority"]
        pid["pid: kernel_pid_t<br/>Process ID"]
        flags["flags: thread_flags_t<br/>Thread Flags (optional)"]
        rq_entry["rq_entry: clist_node_t<br/>Runqueue Entry"]
        wait_data["wait_data: void*<br/>Wait Condition Data"]
        msg_waiters["msg_waiters: list_node_t<br/>Message Send Waiters"]
        msg_queue["msg_queue: cib_t<br/>Message Queue Index"]
        msg_array["msg_array: msg_t*<br/>Message Queue Buffer"]
        stack_start["stack_start: char*<br/>Stack Base Address"]
        name["name: const char*<br/>Thread Name (optional)"]
        stack_size["stack_size: int<br/>Stack Size (optional)"]
    end
    
    sp --> |"points to"| StackMemory["Thread Stack Memory"]
    msg_array --> |"points to"| MsgBuffer["msg_t array[N]"]
    rq_entry --> |"linked in"| RunQueue["sched_runqueues[priority]"]
    msg_waiters --> |"list of"| WaitingThreads["Blocked Sender Threads"]
```

Sources: [core/include/thread.h:167-208](), [core/thread.c:236-378]()

### Thread States

Threads transition through a well-defined state machine during their lifecycle. The `thread_status_t` enumeration (defined in [core/include/sched.h:158-174]()) defines all possible thread states:

| State | Value | Description |
|-------|-------|-------------|
| `STATUS_STOPPED` | 0 | Thread has terminated |
| `STATUS_ZOMBIE` | 1 | Thread terminated but TCB kept |
| `STATUS_SLEEPING` | 2 | Thread sleeping until woken |
| `STATUS_MUTEX_BLOCKED` | 3 | Waiting for mutex lock |
| `STATUS_RECEIVE_BLOCKED` | 4 | Waiting for message |
| `STATUS_SEND_BLOCKED` | 5 | Waiting for message delivery |
| `STATUS_REPLY_BLOCKED` | 6 | Waiting for message reply |
| `STATUS_FLAG_BLOCKED_ANY` | 7 | Waiting for any flag in mask |
| `STATUS_FLAG_BLOCKED_ALL` | 8 | Waiting for all flags in mask |
| `STATUS_MBOX_BLOCKED` | 9 | Waiting for mailbox operation |
| `STATUS_COND_BLOCKED` | 10 | Waiting for condition variable |
| `STATUS_RUNNING` | 11 | Currently executing |
| `STATUS_PENDING` | 12 | Ready to run, waiting to be scheduled |

The constant `STATUS_ON_RUNQUEUE` is defined as `STATUS_RUNNING` [core/include/sched.h:180-181](), meaning threads with status ≥ `STATUS_RUNNING` are on the runqueue.

**Diagram: Thread State Transitions**

```mermaid
stateDiagram-v2
    [*] --> STATUS_STOPPED: thread_create()
    STATUS_STOPPED --> STATUS_PENDING: sched_set_status(PENDING)
    STATUS_STOPPED --> STATUS_SLEEPING: THREAD_CREATE_SLEEPING flag
    
    STATUS_PENDING --> STATUS_RUNNING: sched_run() selects thread
    STATUS_RUNNING --> STATUS_PENDING: Preempted by higher priority
    STATUS_RUNNING --> STATUS_SLEEPING: thread_sleep()
    STATUS_RUNNING --> STATUS_MUTEX_BLOCKED: mutex_lock() blocks
    STATUS_RUNNING --> STATUS_RECEIVE_BLOCKED: msg_receive() blocks
    STATUS_RUNNING --> STATUS_SEND_BLOCKED: msg_send() blocks
    STATUS_RUNNING --> STATUS_REPLY_BLOCKED: msg_send_receive()
    STATUS_RUNNING --> STATUS_FLAG_BLOCKED_ANY: thread_flags_wait_any()
    STATUS_RUNNING --> STATUS_FLAG_BLOCKED_ALL: thread_flags_wait_all()
    STATUS_RUNNING --> STATUS_MBOX_BLOCKED: mbox_get() blocks
    STATUS_RUNNING --> STATUS_COND_BLOCKED: cond_wait()
    STATUS_RUNNING --> STATUS_ZOMBIE: thread_zombify()
    STATUS_RUNNING --> STATUS_STOPPED: sched_task_exit()
    
    STATUS_SLEEPING --> STATUS_PENDING: thread_wakeup()
    STATUS_MUTEX_BLOCKED --> STATUS_PENDING: mutex_unlock() from owner
    STATUS_RECEIVE_BLOCKED --> STATUS_PENDING: msg_send() delivers
    STATUS_SEND_BLOCKED --> STATUS_PENDING: msg_receive() accepts
    STATUS_REPLY_BLOCKED --> STATUS_PENDING: msg_reply() responds
    STATUS_FLAG_BLOCKED_ANY --> STATUS_PENDING: thread_flags_set()
    STATUS_FLAG_BLOCKED_ALL --> STATUS_PENDING: All flags set
    STATUS_MBOX_BLOCKED --> STATUS_PENDING: mbox operation completes
    STATUS_COND_BLOCKED --> STATUS_PENDING: cond_signal()/broadcast()
    
    STATUS_ZOMBIE --> STATUS_STOPPED: thread_kill_zombie()
    STATUS_STOPPED --> [*]
```

Sources: [core/include/sched.h:158-174](), [core/sched.c:262-276](), [core/thread.c:380-410]()

## Scheduler Architecture

### Runqueue Design

The scheduler maintains one runqueue per priority level using a circular linked list (`clist_node_t`) structure. The global `sched_runqueues` array [core/include/sched.h:248]() provides O(1) access to each priority's runqueue:

```c
clist_node_t sched_runqueues[SCHED_PRIO_LEVELS];
```

To enable O(1) determination of the highest-priority non-empty runqueue, a `runqueue_bitcache` variable [core/sched.c:77]() maintains a bitmask where each bit represents whether the corresponding priority level has runnable threads.

**Diagram: Scheduler Data Structures**

```mermaid
graph TB
    subgraph "Global Scheduler State"
        sched_active_thread["sched_active_thread<br/>volatile thread_t*<br/>(currently running thread)"]
        sched_active_pid["sched_active_pid<br/>volatile kernel_pid_t<br/>(currently running PID)"]
        sched_threads["sched_threads[KERNEL_PID_LAST+1]<br/>volatile thread_t*<br/>(PID to TCB mapping)"]
        sched_context_switch_request["sched_context_switch_request<br/>volatile unsigned int<br/>(context switch flag)"]
        sched_num_threads["sched_num_threads<br/>volatile int<br/>(active thread count)"]
    end
    
    subgraph "Runqueue Management"
        runqueue_bitcache["runqueue_bitcache<br/>uint32_t<br/>(bit N = runqueue[N] not empty)"]
        sched_runqueues["sched_runqueues[SCHED_PRIO_LEVELS]<br/>clist_node_t array<br/>(one circular list per priority)"]
    end
    
    subgraph "Priority Level 0 (Highest)"
        rq0["sched_runqueues[0]<br/>clist_node_t"]
        rq0 --> t0_1["thread_t->rq_entry"]
        t0_1 --> t0_2["thread_t->rq_entry"]
        t0_2 --> rq0
    end
    
    subgraph "Priority Level N"
        rqN["sched_runqueues[N]<br/>clist_node_t"]
        rqN --> tN_1["thread_t->rq_entry"]
        tN_1 --> rqN
    end
    
    runqueue_bitcache -.-> |"bit 0 set"| rq0
    runqueue_bitcache -.-> |"bit N set"| rqN
    sched_runqueues --> rq0
    sched_runqueues --> rqN
    sched_active_thread --> |"points to"| CurrentThread["Currently Executing thread_t"]
    sched_threads --> |"PID index"| AllThreads["All thread_t pointers"]
```

Sources: [core/sched.c:56-77](), [core/include/sched.h:233-248]()

### Scheduling Algorithm

The `sched_run()` function [core/sched.c:144-222]() implements the core scheduling algorithm:

1. **Find highest-priority runnable thread**: Use `_get_prio_queue_from_runqueue()` [core/sched.c:109-116]() to identify the highest-priority non-empty runqueue in O(1) time by finding the MSB (most significant bit) or LSB (least significant bit) of `runqueue_bitcache`, depending on CPU architecture
2. **Select next thread**: Retrieve the first thread from that runqueue's circular list
3. **Update thread state**: Set selected thread to `STATUS_RUNNING`
4. **Context switch if needed**: If the selected thread differs from the previously active thread, update `sched_active_thread` and `sched_active_pid`

**Diagram: Scheduler Operation Flow**

```mermaid
flowchart TD
    Start["sched_run() called"] --> DisableIRQ["Disable interrupts"]
    DisableIRQ --> ClearFlag["sched_context_switch_request = 0"]
    ClearFlag --> GetPrio["nextrq = _get_prio_queue_from_runqueue()<br/>(examine runqueue_bitcache)"]
    
    GetPrio --> |"CLZ available"| MSB["bitarithm_msb(runqueue_bitcache)<br/>Priority = 31 - MSB"]
    GetPrio --> |"CLZ not available"| LSB["bitarithm_lsb(runqueue_bitcache)<br/>Priority = LSB"]
    
    MSB --> GetThread["next_thread = container_of(<br/>sched_runqueues[nextrq].next->next,<br/>thread_t, rq_entry)"]
    LSB --> GetThread
    
    GetThread --> SetRunning["next_thread->status = STATUS_RUNNING"]
    SetRunning --> CompareThread{"previous_thread<br/>== next_thread?"}
    
    CompareThread --> |"Yes (same thread)"| NoSwitch["Return next_thread<br/>(no context switch needed)"]
    CompareThread --> |"No (different thread)"| UpdateActive["sched_active_pid = next_thread->pid<br/>sched_active_thread = next_thread"]
    
    UpdateActive --> UnschedPrev["If previous_thread:<br/>_unschedule(previous_thread)"]
    UnschedPrev --> MPU{"MODULE_MPU_STACK_GUARD<br/>enabled?"}
    MPU --> |"Yes"| ConfigMPU["mpu_configure() for<br/>next_thread stack guard"]
    MPU --> |"No"| RestoreIRQ["Restore interrupts"]
    ConfigMPU --> RestoreIRQ
    RestoreIRQ --> Return["Return next_thread"]
    NoSwitch --> Return
    Return --> End["Context switch to next_thread"]
```

Sources: [core/sched.c:144-222](), [core/sched.c:91-116]()

### Runqueue Operations

The scheduler provides inline functions to manipulate runqueues:

- **`_runqueue_push(thread, priority)`** [core/sched.c:227-243](): Adds a thread to the tail of a runqueue and sets the corresponding bit in `runqueue_bitcache`
- **`_runqueue_pop(thread)`** [core/sched.c:248-260](): Removes a thread from its runqueue and clears the bit if the runqueue becomes empty
- **`sched_set_status(process, status)`** [core/sched.c:262-276](): Changes thread status and manages runqueue membership accordingly

When a thread becomes runnable (`status >= STATUS_ON_RUNQUEUE`), it is added to the appropriate runqueue. When it blocks or stops, it is removed.

Sources: [core/sched.c:227-276]()

## IPC Mechanisms

RIOT provides three primary IPC mechanisms for inter-thread communication: messages, mailboxes, and thread flags. Each serves different use cases with varying tradeoffs between simplicity, flexibility, and resource usage.

### Message Passing

The messaging system allows threads to exchange `msg_t` structures [core/include/msg.h:192-200]() containing a sender PID, a type field, and a content union (pointer or 32-bit value).

**Diagram: Message Structure and Paths**

```mermaid
graph TB
    subgraph "msg_t Structure"
        sender_pid["sender_pid: kernel_pid_t<br/>(sending thread's PID)"]
        type["type: uint16_t<br/>(message type)"]
        content_union["content: union<br/>├─ ptr: void*<br/>└─ value: uint32_t"]
    end
    
    subgraph "Sending Paths"
        msg_send["msg_send(msg_t *m, kernel_pid_t target)"]
        msg_try_send["msg_try_send(msg_t *m, kernel_pid_t target)"]
        msg_send_int["msg_send_int(msg_t *m, kernel_pid_t target)"]
        msg_send_receive["msg_send_receive(msg_t *m, msg_t *reply, kernel_pid_t target)"]
        msg_send_to_self["msg_send_to_self(msg_t *m)"]
    end
    
    subgraph "Receiving Paths"
        msg_receive["msg_receive(msg_t *m)<br/>(blocking)"]
        msg_try_receive["msg_try_receive(msg_t *m)<br/>(non-blocking)"]
        msg_reply["msg_reply(msg_t *m, msg_t *reply)"]
    end
    
    subgraph "Message Queue (Optional)"
        msg_init_queue["msg_init_queue(msg_t *array, int num)"]
        thread_msg_array["thread_t->msg_array<br/>(msg_t buffer)"]
        thread_msg_queue["thread_t->msg_queue<br/>(cib_t index)"]
    end
    
    msg_send --> _msg_send["_msg_send(msg_t *m, kernel_pid_t target,<br/>bool block, unsigned state)"]
    msg_try_send --> _msg_send
    msg_send_receive --> _msg_send
    msg_send_to_self --> queue_msg["queue_msg(thread_t *target, msg_t *m)"]
    
    _msg_send --> DirectCopy{"Target in<br/>STATUS_RECEIVE_BLOCKED?"}
    DirectCopy --> |"Yes"| DirectDeliver["Copy msg_t to target->wait_data<br/>sched_set_status(target, STATUS_PENDING)"]
    DirectCopy --> |"No"| TryQueue{"Target has<br/>msg_queue?"}
    TryQueue --> |"Yes"| queue_msg
    TryQueue --> |"No, blocking=true"| BlockSender["sched_set_status(me, STATUS_SEND_BLOCKED)<br/>thread_add_to_list(&target->msg_waiters, me)"]
    TryQueue --> |"No, blocking=false"| ReturnFail["Return 0 (message dropped)"]
    
    queue_msg --> AddToQueue["msg_array[cib_put(&msg_queue)] = *m"]
    AddToQueue --> SetFlag["thread_flags_set_internal(target,<br/>THREAD_FLAG_MSG_WAITING)"]
    
    msg_receive --> _msg_receive["_msg_receive(msg_t *m, int block)"]
    msg_try_receive --> _msg_receive
    
    _msg_receive --> CheckQueue{"msg_queue has<br/>messages?"}
    CheckQueue --> |"Yes"| DequeueMsg["*m = msg_array[cib_get(&msg_queue)]<br/>Wake blocked sender from msg_waiters"]
    CheckQueue --> |"No"| CheckWaiters{"msg_waiters has<br/>blocked senders?"}
    CheckWaiters --> |"Yes"| CopySender["Copy msg from sender->wait_data<br/>sched_set_status(sender, STATUS_PENDING)"]
    CheckWaiters --> |"No, block=1"| BlockReceiver["me->wait_data = m<br/>sched_set_status(me, STATUS_RECEIVE_BLOCKED)<br/>thread_yield_higher()"]
    CheckWaiters --> |"No, block=0"| ReturnNoMsg["Return -1 (no message)"]
```

Sources: [core/msg.c:63-438](), [core/include/msg.h:192-429]()

### Message Queue Mechanism

Threads can optionally initialize a message queue by calling `msg_init_queue()` [core/msg.c:495-501](), which allocates an array of `msg_t` structures and initializes a circular buffer index (`cib_t`) in the thread's TCB [core/include/thread.h:189-193](). This enables:

- **Asynchronous message delivery**: Senders don't block if the receiver isn't waiting
- **Buffering**: Multiple messages can be queued for later retrieval
- **Non-blocking sends**: `msg_try_send()` succeeds if there's queue space

The `cib_t` structure provides O(1) enqueue/dequeue operations using a circular index with power-of-two size requirement.

Sources: [core/msg.c:495-501](), [core/include/msg.h:402-414]()

### Thread Flags

Thread flags [core/include/thread_flags.h:1-208]() provide a lightweight notification mechanism where each thread has a 16-bit bitmask (`thread_t->flags`). Flags can be set from any context (including ISRs) without allocation or blocking, making them ideal for simple signaling.

**Key operations:**
- `thread_flags_set(thread_t *thread, thread_flags_t mask)` [core/thread_flags.c:143-157](): Set flags and wake thread if waiting
- `thread_flags_wait_any(thread_flags_t mask)` [core/thread_flags.c:100-106](): Block until any flag in mask is set
- `thread_flags_wait_all(thread_flags_t mask)` [core/thread_flags.c:119-135](): Block until all flags in mask are set
- `thread_flags_clear(thread_flags_t mask)` [core/thread_flags.c:77-85](): Clear specified flags

The messaging system automatically sets `THREAD_FLAG_MSG_WAITING` [core/include/thread_flags.h:93]() when a message becomes available, allowing threads to wait on both flags and messages simultaneously.

Sources: [core/thread_flags.c:1-158](), [core/include/thread_flags.h:1-208](), [core/msg.c:57-59]()

### Mailboxes

Mailboxes (`mbox_t`) [core/include/mbox.h:37-42]() combine message passing with blocking synchronization. Unlike the per-thread message queue, a mailbox is a standalone object that can be shared among multiple threads.

**Diagram: Mailbox Structure and Operation**

```mermaid
graph TB
    subgraph "mbox_t Structure"
        readers["readers: list_node_t<br/>(threads blocked in mbox_get)"]
        writers["writers: list_node_t<br/>(threads blocked in mbox_put)"]
        cib["cib: cib_t<br/>(circular buffer index)"]
        msg_array["msg_array: msg_t*<br/>(message buffer)"]
    end
    
    subgraph "mbox_put Operations"
        mbox_put["mbox_put(mbox_t *mbox, msg_t *msg)<br/>(blocking)"]
        mbox_try_put["mbox_try_put(mbox_t *mbox, msg_t *msg)<br/>(non-blocking)"]
    end
    
    subgraph "mbox_get Operations"
        mbox_get["mbox_get(mbox_t *mbox, msg_t *msg)<br/>(blocking)"]
        mbox_try_get["mbox_try_get(mbox_t *mbox, msg_t *msg)<br/>(non-blocking)"]
    end
    
    mbox_put --> _mbox_put["_mbox_put(mbox_t *mbox, msg_t *msg, int blocking)"]
    mbox_try_put --> _mbox_put
    
    _mbox_put --> CheckReaders{"readers list<br/>has waiters?"}
    CheckReaders --> |"Yes"| WakeReader["Remove head from readers<br/>Copy msg to thread->wait_data<br/>sched_set_status(thread, STATUS_PENDING)"]
    CheckReaders --> |"No"| CheckFull{"cib_full(&mbox->cib)?"}
    CheckFull --> |"No"| EnqueueMsg["msg_array[cib_put_unsafe(&cib)] = *msg"]
    CheckFull --> |"Yes, blocking=1"| BlockWriter["sched_set_status(me, STATUS_MBOX_BLOCKED)<br/>thread_add_to_list(&writers, me)"]
    CheckFull --> |"Yes, blocking=0"| PutFail["Return 0"]
    
    mbox_get --> _mbox_get["_mbox_get(mbox_t *mbox, msg_t *msg, int blocking)"]
    mbox_try_get --> _mbox_get
    
    _mbox_get --> CheckAvail{"cib_avail(&mbox->cib)<br/>> 0?"}
    CheckAvail --> |"Yes"| DequeueMbox["*msg = msg_array[cib_get_unsafe(&cib)]<br/>Wake blocked writer from writers list"]
    CheckAvail --> |"No, blocking=1"| BlockReader["me->wait_data = msg<br/>sched_set_status(me, STATUS_MBOX_BLOCKED)<br/>thread_add_to_list(&readers, me)"]
    CheckAvail --> |"No, blocking=0"| GetFail["Return 0"]
```

Sources: [core/mbox.c:1-125](), [core/include/mbox.h:1-200]()

## Synchronization Primitives

### Mutex Implementation

The `mutex_t` structure [core/include/mutex.h:36-74]() provides mutual exclusion with optional priority inheritance. The basic structure consists of:

- `queue`: A `list_node_t` that serves dual purpose:
  - `NULL` = unlocked
  - `MUTEX_LOCKED` (-1) = locked with no waiters
  - Otherwise = head of priority-ordered waiter list
- `owner`: PID of owning thread (if priority inheritance enabled)
- `owner_original_priority`: Original priority of owner (if priority inheritance enabled)

**Diagram: Mutex Lock Flow with Priority Inheritance**

```mermaid
flowchart TD
    Start["mutex_lock(mutex_t *mutex)"] --> CallInternal["mutex_lock_internal(mutex, true)"]
    CallInternal --> DisableIRQ["irq_disable()"]
    DisableIRQ --> CheckUnlocked{"mutex->queue.next<br/>== NULL?"}
    
    CheckUnlocked --> |"Yes (unlocked)"| AcquireLock["mutex->queue.next = MUTEX_LOCKED<br/>mutex->owner = thread_getpid()<br/>mutex->owner_original_priority = me->priority"]
    AcquireLock --> RestoreIRQ1["irq_restore()"]
    RestoreIRQ1 --> ReturnSuccess["Return (mutex acquired)"]
    
    CheckUnlocked --> |"No (locked)"| BlockCall["_block(mutex, irq_state, pc)"]
    BlockCall --> SetBlocked["sched_set_status(me, STATUS_MUTEX_BLOCKED)"]
    SetBlocked --> AddToQueue["thread_add_to_list(&mutex->queue, me)<br/>(priority-ordered insertion)"]
    
    AddToQueue --> CheckPI{"MODULE_CORE_MUTEX_<br/>PRIORITY_INHERITANCE?"}
    CheckPI --> |"Yes"| GetOwner["owner = thread_get(mutex->owner)"]
    GetOwner --> ComparePI{"owner->priority<br/>> me->priority?"}
    ComparePI --> |"Yes (owner lower prio)"| BoostPrio["sched_change_priority(owner, me->priority)<br/>(priority inheritance)"]
    ComparePI --> |"No"| RestoreIRQ2["irq_restore()"]
    CheckPI --> |"No"| RestoreIRQ2
    BoostPrio --> RestoreIRQ2
    
    RestoreIRQ2 --> YieldHigher["thread_yield_higher()"]
    YieldHigher --> WokenUp["(Woken by mutex_unlock)"]
    WokenUp --> AcquiredAfterWait["mutex->owner = me->pid<br/>mutex->owner_calling_pc = pc"]
    AcquiredAfterWait --> Return2["Return (mutex acquired)"]
```

Sources: [core/mutex.c:48-133](), [core/include/mutex.h:36-74]()

### Mutex Unlock and Priority Restoration

When a mutex is unlocked via `mutex_unlock()` [core/mutex.c:184-231](), the implementation:

1. Checks if the mutex has waiting threads in `mutex->queue`
2. If waiters exist, removes the highest-priority waiter (head of the priority-ordered list)
3. Sets the waiter to `STATUS_PENDING` (runnable)
4. If priority inheritance is enabled, restores the owner's original priority
5. Calls `sched_switch()` to potentially schedule the newly-runnable thread

```c
// Key logic from core/mutex.c:204-230
list_node_t *next = list_remove_head(&mutex->queue);
thread_t *process = container_of((clist_node_t *)next, thread_t, rq_entry);
sched_set_status(process, STATUS_PENDING);

#if IS_USED(MODULE_CORE_MUTEX_PRIORITY_INHERITANCE)
    thread_t *owner = thread_get(mutex->owner);
    if ((owner) && (owner->priority != mutex->owner_original_priority)) {
        sched_change_priority(owner, mutex->owner_original_priority);
    }
#endif
```

Sources: [core/mutex.c:184-231]()

### Condition Variables

Condition variables (`cond_t`) [core/include/cond.h]() enable threads to wait for complex predicates. The implementation in [core/cond.c:27-86]() maintains a priority-ordered queue of waiting threads.

**Key operations:**
- `cond_wait(cond_t *cond, mutex_t *mutex)` [core/cond.c:32-48](): Atomically unlocks mutex, blocks on condition, and re-locks mutex when signaled
- `cond_signal(cond_t *cond)` [core/cond.c:77-80](): Wakes one waiting thread
- `cond_broadcast(cond_t *cond)` [core/cond.c:82-85](): Wakes all waiting threads

The critical atomicity is achieved in `cond_wait()` by:
1. Adding the thread to the condition's wait queue with interrupts disabled
2. Calling `mutex_unlock_and_sleep()` [core/include/mutex.h:273-279](), which unlocks the mutex and blocks the thread atomically
3. Re-locking the mutex after being woken

Sources: [core/cond.c:27-86]()

### Cancelable Mutex Locks

RIOT provides `mutex_lock_cancelable()` [core/mutex.c:135-182]() for scenarios requiring timeout or external cancellation of lock attempts. This uses a `mutex_cancel_t` structure [core/include/mutex.h:103-107]() containing:

- `mutex`: The mutex being locked
- `thread`: The thread attempting the lock
- `cancelled`: Cancellation flag

The `mutex_cancel()` function [core/mutex.c:263-293]() can be called from any context (including ISRs) to cancel a pending lock attempt. If the thread is blocked waiting for the mutex, it is removed from the wait queue and woken with error code `-ECANCELED`.

This enables building higher-level primitives like timed mutex locks:

```c
// Example pattern from core/include/mutex.h:309-326
mutex_cancel_t mc = mutex_cancel_init(mutex);
ztimer_t t = { .callback = timeout_cb, .arg = &mc };
ztimer_set(clock, &t, timeout);
if (mutex_lock_cancelable(&mc)) {
    return -ECANCELED; // Timeout occurred
}
ztimer_remove(clock, &t);
return 0; // Mutex acquired
```

Sources: [core/mutex.c:135-182](), [core/mutex.c:263-293](), [core/include/mutex.h:98-342]()

## Thread Creation and Lifecycle

### Thread Creation Process

Thread creation via `thread_create()` [core/thread.c:236-378]() involves several steps:

1. **Stack alignment**: Align the provided stack buffer to word boundaries [core/thread.c:252-257]()
2. **TCB allocation**: Reserve space for `thread_t` at the top of the stack [core/thread.c:260-272]()
3. **Stack initialization**: Fill stack with canary values for stack overflow detection (if `DEVELHELP` enabled) [core/thread.c:291-309]()
4. **PID allocation**: Find an available PID from the `sched_threads` array [core/thread.c:313-320]()
5. **TCB initialization**: Initialize all `thread_t` fields [core/thread.c:328-355]()
6. **Stack pointer setup**: Call platform-specific `thread_stack_init()` to prepare CPU context [core/thread.c:331]()
7. **Message queue initialization**: Clear message-related fields [core/thread.c:350-355]()
8. **Scheduling**: Add thread to scheduler with initial state (`STATUS_SLEEPING` or `STATUS_PENDING`) [core/thread.c:362-373]()

**Diagram: Thread Creation Memory Layout**

```mermaid
graph TB
    subgraph "Memory Layout After thread_create()"
        StackBase["Stack Base<br/>(stack parameter)<br/>─────────────"]
        CanaryArea["Canary Values<br/>(if DEVELHELP)<br/>─────────────"]
        UsableStack["Usable Stack Space<br/>(grows downward)<br/>─────────────"]
        Reserved["Reserved for<br/>thread_t TCB<br/>─────────────"]
        StackTop["Stack Top<br/>(stack + stacksize)"]
    end
    
    StackBase --> |"Aligned to word boundary"| AlignedBase["Aligned Base"]
    Reserved --> |"Contains"| TCB["thread_t structure<br/>All thread metadata"]
    TCB --> |"thread->sp"| InitialSP["Initial Stack Pointer<br/>(from thread_stack_init)"]
    TCB --> |"thread->stack_start"| StackBase
    InitialSP --> |"Points into"| UsableStack
    
    sched_threads_array["sched_threads[pid]"] --> |"Points to"| TCB
    sched_runqueues_entry["sched_runqueues[priority]"] --> |"Contains"| TCB
```

Sources: [core/thread.c:236-378]()

### Thread Termination

Threads can terminate in two ways:

1. **Normal exit**: Thread function returns, leading to `sched_task_exit()` [core/sched.c:304-323]()
   - Clears thread from `sched_threads[pid]`
   - Decrements `sched_num_threads`
   - Sets status to `STATUS_STOPPED`
   - Calls `cpu_switch_context_exit()` (never returns)

2. **Zombie state**: `thread_zombify()` [core/thread.c:66-79]() sets `STATUS_ZOMBIE`
   - Thread TCB remains in `sched_threads[]`
   - Must be cleaned up later via `thread_kill_zombie()` [core/thread.c:81-107]()

Sources: [core/sched.c:304-323](), [core/thread.c:66-107]()

## Context Switching

### Context Switch Triggers

Context switches occur in three scenarios:

1. **Preemption from ISR**: When `sched_context_switch_request` is set during interrupt handling [core/include/sched.h:230-233]()
2. **Voluntary yield**: Thread calls `thread_yield()` or `thread_yield_higher()` [core/include/thread.h:327-358]()
3. **Implicit blocking**: Thread blocks on IPC primitive (message, mutex, condition variable, etc.)

The actual context switch is performed by platform-specific code after `sched_run()` determines the next thread to execute.

### Stack Overflow Detection

When compiled with `DEVELHELP` or `SCHED_TEST_STACK`, RIOT fills thread stacks with canary values where each word equals its own address [core/thread.c:299-307]():

```c
uintptr_t *stackp = (uintptr_t *)(uintptr_t)stack;
while (stackp < stackmax) {
    *stackp = (uintptr_t)stackp;  // Canary pattern
    stackp++;
}
```

The scheduler checks the stack guard on every context switch [core/sched.c:124-136]():

```c
if (*((uintptr_t *)(uintptr_t)active_thread->stack_start) !=
    (uintptr_t)active_thread->stack_start) {
    core_panic(PANIC_STACK_OVERFLOW, "STACK OVERFLOW");
}
```

Stack usage can be measured at any time via `thread_measure_stack_free()` [core/include/thread.h:657-663](), which counts consecutive canary values from the stack base.

Sources: [core/thread.c:299-307](), [core/sched.c:124-136](), [core/thread.c:207-234]()

## Integration with Higher-Level Systems

The core OS provides the foundation for RIOT's higher-level subsystems:

- **Network stack (GNRC)**: Uses messages and mailboxes for packet processing and protocol demultiplexing. See [GNRC Architecture](#4.1) for details.
- **Timer subsystems**: `ztimer` uses thread flags to wake threads on timer expiration via `THREAD_FLAG_TIMEOUT` [core/include/thread_flags.h:93-112]()
- **Shell and CLI**: Runs in its own thread, uses messages for command processing
- **Device drivers**: Communicate with application threads via messages or thread flags for event notification

The modular design allows applications to select only needed IPC mechanisms. For example, an application not using messages can exclude `MODULE_CORE_MSG`, reducing code size.

Sources: [core/include/thread_flags.h:93-112]()

---

**Summary**: RIOT's core OS architecture provides a lightweight, priority-based threading system with O(1) scheduling, multiple IPC mechanisms (messages, mailboxes, thread flags), and synchronization primitives (mutexes with priority inheritance, condition variables). The design emphasizes deterministic behavior, minimal overhead, and portability across diverse embedded platforms while maintaining POSIX-like semantics where practical.

---

# Page: Thread Management

# Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [makefiles/arch/native.inc.mk](makefiles/arch/native.inc.mk)
- [sys/cpp11-compat/condition_variable.cpp](sys/cpp11-compat/condition_variable.cpp)
- [sys/cpp11-compat/include/riot/chrono.hpp](sys/cpp11-compat/include/riot/chrono.hpp)
- [sys/cpp11-compat/include/riot/condition_variable.hpp](sys/cpp11-compat/include/riot/condition_variable.hpp)
- [sys/cpp11-compat/include/riot/detail/thread_util.hpp](sys/cpp11-compat/include/riot/detail/thread_util.hpp)
- [sys/cpp11-compat/include/riot/mutex.hpp](sys/cpp11-compat/include/riot/mutex.hpp)
- [sys/cpp11-compat/include/riot/thread.hpp](sys/cpp11-compat/include/riot/thread.hpp)
- [sys/cpp11-compat/thread.cpp](sys/cpp11-compat/thread.cpp)
- [sys/include/schedstatistics.h](sys/include/schedstatistics.h)
- [sys/ps/ps.c](sys/ps/ps.c)
- [sys/schedstatistics/Makefile](sys/schedstatistics/Makefile)
- [sys/schedstatistics/schedstatistics.c](sys/schedstatistics/schedstatistics.c)

</details>



This document explains RIOT's thread management system, which is the foundation for concurrency and multitasking in the RIOT operating system. It covers how threads are created, scheduled, and how they transition between states. For information about inter-thread communication, see [Messaging System](#3.2), and for details on thread synchronization mechanisms, see [Synchronization Primitives](#3.3).

## Thread Structure and Data Types

At the core of RIOT's thread system is the `thread_t` structure, which serves as a Thread Control Block (TCB), containing all the information needed to manage a thread.

```mermaid
classDiagram
    class thread_t {
        char *sp
        thread_status_t status
        uint8_t priority
        kernel_pid_t pid
        thread_flags_t flags
        clist_node_t rq_entry
        void *wait_data
        list_node_t msg_waiters
        cib_t msg_queue
        msg_t *msg_array
        char *stack_start
        const char *name
        int stack_size
        void *tls
    }
    
    class thread_status_t {
        <<enumeration>>
        STATUS_STOPPED
        STATUS_ZOMBIE
        STATUS_SLEEPING
        STATUS_MUTEX_BLOCKED
        STATUS_RECEIVE_BLOCKED
        STATUS_SEND_BLOCKED
        STATUS_REPLY_BLOCKED
        STATUS_FLAG_BLOCKED_ANY
        STATUS_FLAG_BLOCKED_ALL
        STATUS_MBOX_BLOCKED
        STATUS_COND_BLOCKED
        STATUS_RUNNING
        STATUS_PENDING
    }
```

The key fields of the `thread_t` structure include:

| Field | Description |
|-------|-------------|
| `sp` | Stack pointer - points to the thread's current stack position |
| `status` | Current thread state (running, blocked, etc.) |
| `priority` | Thread priority (lower value means higher priority) |
| `pid` | Process ID - unique identifier for the thread |
| `rq_entry` | Used for organizing the thread in scheduler's run queues |
| `wait_data` | Used when thread is blocked, e.g., waiting for a message |
| `msg_waiters` | List of threads waiting to send messages to this thread |
| `msg_queue` | Circular buffer for the thread's message queue (if used) |
| `stack_start` | Pointer to the start of the thread's stack |
| `name` | Human-readable name (only available with `CONFIG_THREAD_NAMES`) |
| `stack_size` | Size of the thread's stack (only with `DEVELHELP`) |

Sources: [core/include/thread.h:170-211](core/include/thread.h:170-211), [core/include/sched.h:162-177](core/include/sched.h:162-177)

## Thread States and Transitions

Threads in RIOT can exist in various states throughout their lifecycle, defined by the `thread_status_t` enumeration.

```mermaid
stateDiagram-v2
    [*] --> PENDING: thread_create
    
    PENDING --> RUNNING: scheduled by scheduler
    RUNNING --> PENDING: preempted or thread_yield
    
    RUNNING --> SLEEPING: thread_sleep
    SLEEPING --> PENDING: thread_wakeup
    
    RUNNING --> MUTEX_BLOCKED: mutex_lock
    MUTEX_BLOCKED --> PENDING: mutex_unlock
    
    RUNNING --> RECEIVE_BLOCKED: msg_receive
    RECEIVE_BLOCKED --> PENDING: msg received
    
    RUNNING --> SEND_BLOCKED: msg_send
    SEND_BLOCKED --> PENDING: msg delivered
    
    RUNNING --> REPLY_BLOCKED: msg_send_receive
    REPLY_BLOCKED --> PENDING: msg_reply
    
    RUNNING --> FLAG_BLOCKED_ANY: thread_flags_wait_any
    RUNNING --> FLAG_BLOCKED_ALL: thread_flags_wait_all
    FLAG_BLOCKED_ANY --> PENDING: flag set
    FLAG_BLOCKED_ALL --> PENDING: all flags set
    
    RUNNING --> ZOMBIE: thread_zombify
    ZOMBIE --> STOPPED: thread_kill_zombie
    
    RUNNING --> STOPPED: sched_task_exit
    
    STOPPED --> [*]
```

Thread states are broadly categorized as:

1. **Active states**:
   - `STATUS_RUNNING`: Thread is currently executed
   - `STATUS_PENDING`: Thread is ready to run

2. **Blocked states**:
   - `STATUS_SLEEPING`: Thread is sleeping
   - `STATUS_MUTEX_BLOCKED`: Thread is waiting for a mutex
   - `STATUS_RECEIVE_BLOCKED`: Thread is waiting for a message
   - `STATUS_SEND_BLOCKED`: Thread is waiting to send a message
   - `STATUS_REPLY_BLOCKED`: Thread is waiting for a message reply
   - `STATUS_FLAG_BLOCKED_ANY`/`STATUS_FLAG_BLOCKED_ALL`: Thread is waiting for thread flags
   - `STATUS_MBOX_BLOCKED`: Thread is waiting for a mailbox operation
   - `STATUS_COND_BLOCKED`: Thread is waiting on a condition variable

3. **Terminated states**:
   - `STATUS_ZOMBIE`: Thread has terminated but resources not yet freed
   - `STATUS_STOPPED`: Thread has fully terminated

The standard lifecycle of a thread:
1. Created via `thread_create()` → `STATUS_PENDING`
2. Scheduled to run → `STATUS_RUNNING`
3. May block or yield → Various blocked states or back to `STATUS_PENDING`
4. Eventually terminates → `STATUS_STOPPED`

Thread state transitions are handled primarily by the scheduler through the `sched_set_status()` function.

Sources: [core/include/sched.h:162-177](core/include/sched.h:162-177), [core/thread.c:46-108](core/thread.c:46-108), [core/thread.c:108-148](core/thread.c:108-148), [core/sched.c:265-279](core/sched.c:265-279)

## Thread Creation and Initialization

Creating a thread in RIOT involves several steps, from allocating stack space to registering the thread with the scheduler.

```mermaid
sequenceDiagram
    participant App as Application
    participant TC as thread_create()
    participant Stack as Stack Initialization
    participant TSI as thread_stack_init()
    participant Sched as Scheduler
    
    App->>TC: Create thread
    TC->>TC: Verify parameters & allocate TCB
    TC->>Stack: Align stack & prepare stack space
    TC->>TSI: Initialize stack (architecture-specific)
    TSI-->>TC: Return prepared stack pointer
    TC->>TC: Initialize TCB (priority, status, etc.)
    TC->>Sched: Add thread to sched_threads array
    TC->>Sched: Set status (PENDING or SLEEPING)
    
    alt THREAD_CREATE_WOUT_YIELD not set
        TC->>Sched: sched_switch (yield to new thread if higher priority)
    end
    
    TC-->>App: Return thread PID
```

To create a thread, the following is required:

1. Pre-allocated stack space
2. Thread priority (0-15, with 0 being highest)
3. Thread function and argument
4. Thread name (optional but useful for debugging)

Example usage:
```c
char thread_stack[THREAD_STACKSIZE_DEFAULT];

void *thread_func(void *arg) {
    // Thread code here
    return NULL;
}

// Create thread
thread_create(thread_stack, sizeof(thread_stack),
              THREAD_PRIORITY_MAIN - 1, 0,
              thread_func, NULL, "thread_name");
```

The thread creation process:

1. Stack memory is aligned and the Thread Control Block (TCB) is placed at the top of the stack.
2. The architecture-specific `thread_stack_init()` function prepares the stack for the thread function.
3. Thread status is set to `STATUS_PENDING` (or `STATUS_SLEEPING` if `THREAD_CREATE_SLEEPING` flag is set).
4. The thread is added to the scheduler's thread list and may be scheduled immediately.

Thread creation flags:
- `THREAD_CREATE_SLEEPING`: Thread starts in sleeping state and must be woken up
- `THREAD_CREATE_WOUT_YIELD`: Don't yield immediately after creation
- `THREAD_CREATE_NO_STACKTEST`: Disable stack usage measurement

Sources: [core/thread.c:235-377](core/thread.c:235-377), [core/include/thread.h:252-282](core/include/thread.h:252-282)

## Thread Scheduling

RIOT uses a priority-based, preemptive scheduling algorithm. The scheduler maintains run queues for each priority level and always executes the highest priority thread that is ready to run.

```mermaid
flowchart TB
    subgraph Scheduler ["Scheduler"]
        direction TB
        sched_run["sched_run()"]
        runqueues["sched_runqueues[16]"]
        sched_switch["sched_switch()"]
        yield["thread_yield()"]
        yield_higher["thread_yield_higher()"]
    end
    
    subgraph Threads ["Thread States"]
        running["Running Thread"]
        pending["Pending Threads"]
        blocked["Blocked Threads"]
    end
    
    sched_run --> runqueues
    runqueues --> running
    
    running --> yield
    yield --> sched_run
    
    running --> yield_higher
    yield_higher --> sched_run
    
    sched_switch --> sched_run
    
    running --> blocked
    blocked --> pending
    pending --> running
```

### Run Queues

Each priority level (0-15) has its own run queue, implemented as a circular list. The scheduler tracks active priorities using a bitcache for quick determination of the highest-priority non-empty queue.

### Context Switching

Context switching happens when:

1. **Voluntarily**: When a thread calls `thread_yield()` or `thread_yield_higher()`
2. **Involuntarily**: When a higher-priority thread becomes ready (preemption)
3. **Blocking**: When a thread blocks waiting for a resource (mutex, message, etc.)

The `sched_run()` function is the heart of the scheduler. It:
1. Finds the highest-priority non-empty queue
2. Gets the next thread to run from that queue
3. Updates the thread's status to `STATUS_RUNNING`
4. Performs the context switch if needed

### Thread Priorities

RIOT uses 16 priority levels by default (configurable via `SCHED_PRIO_LEVELS`). Priority 0 is highest, and `THREAD_PRIORITY_IDLE` (15) is lowest. Lower numerical values mean higher actual priority.

Some common priority values:
- `THREAD_PRIORITY_MAIN`: Default priority for the main thread
- `THREAD_PRIORITY_IDLE`: Lowest priority, used for the idle thread

### Idle Thread and Yielding

When no thread is ready to run, the system can either:
1. Enter a low-power idle mode (via `sched_arch_idle()`)
2. Run a dedicated idle thread if `MODULE_CORE_IDLE_THREAD` is used

Threads can yield execution in two ways:
- `thread_yield()`: Yields to another thread with the same priority (moves current thread to end of its run queue)
- `thread_yield_higher()`: Yields only to higher-priority threads

Sources: [core/sched.c:76-226](core/sched.c:76-226), [core/sched.c:265-305](core/sched.c:265-305), [core/thread.c:149-161](core/thread.c:149-161), [core/include/sched.h:92-120](core/include/sched.h:92-120)

## Thread Sleep and Wakeup

Threads can be put to sleep and later woken up. This is useful for implementing delays or waiting for external events.

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant Sched as "Scheduler"
    participant T2 as "Thread 2"
    
    T1->>T1: thread_sleep()
    activate T1
    T1->>Sched: sched_set_status(STATUS_SLEEPING)
    T1->>Sched: thread_yield_higher()
    deactivate T1
    
    Note over T1,Sched: Thread 1 is now sleeping
    
    T2->>T2: thread_wakeup(Thread 1 PID)
    activate T2
    T2->>Sched: sched_set_status(Thread 1, STATUS_PENDING)
    T2->>Sched: sched_switch()
    deactivate T2
    
    Note over T1,Sched: Thread 1 is now back in the run queue
```

To put a thread to sleep:
```c
/* Makes the current thread sleep */
thread_sleep();
```

To wake up a sleeping thread:
```c
/* Wakes up the thread with the given PID */
thread_wakeup(pid);
```

The `thread_sleep()` function:
1. Sets the current thread's status to `STATUS_SLEEPING`
2. Yields to other threads

The `thread_wakeup()` function:
1. Sets the target thread's status to `STATUS_PENDING`
2. Calls `sched_switch()` which may schedule the woken thread immediately if it has higher priority

Sources: [core/thread.c:108-148](core/thread.c:108-148)

## Thread Termination

When a thread finishes its execution or explicitly wants to terminate, it can either exit completely or enter a zombie state.

### Normal Termination

When a thread function returns, it's automatically terminated through the `sched_task_exit()` function, which:
1. Removes the thread from the scheduler's thread list
2. Sets the thread's status to `STATUS_STOPPED`
3. Performs a final context switch

### Zombie State

Sometimes a thread needs to terminate but keep its resources available. This is done through zombification:

```c
/* Makes the current thread a zombie */
thread_zombify();
```

A zombie thread:
1. Has its status set to `STATUS_ZOMBIE`
2. Is no longer scheduled
3. But retains its TCB and stack

To clean up a zombie thread:
```c
/* Removes a zombie thread completely */
thread_kill_zombie(pid);
```

Sources: [core/thread.c:65-106](core/thread.c:65-106), [core/sched.c:307-333](core/sched.c:307-333)

## Thread Flags

Thread flags provide a lightweight notification mechanism between threads without the overhead of message passing. Each thread has 16 flags that can be set by other threads or from interrupt context.

```mermaid
flowchart LR
    subgraph Thread1["Thread 1 (Sender)"]
        set_flags["thread_flags_set()"]
    end
    
    subgraph Thread2["Thread 2 (Receiver)"]
        flags["thread_t.flags"]
        wait_any["thread_flags_wait_any()"]
        wait_all["thread_flags_wait_all()"]
        wait_one["thread_flags_wait_one()"]
        clear["thread_flags_clear()"]
    end
    
    set_flags -->|"Set flags"| flags
    flags -->|"Check and clear"| wait_any
    flags -->|"Check and clear"| wait_all
    flags -->|"Check and clear one bit"| wait_one
    flags -->|"Clear specific flags"| clear
```

### Setting Flags

```c
/* Sets specified flags on target thread */
thread_flags_set(thread, flags);
```

This function:
1. Atomically sets the specified flags in the target thread's flags field
2. If the thread is blocked waiting for these flags, it's woken up

### Waiting for Flags

Several functions are available for waiting on flags:

```c
/* Wait for any of the specified flags, block if none set */
thread_flags_wait_any(flags);

/* Wait for all specified flags, block if any not set */
thread_flags_wait_all(flags);

/* Wait for any flag, but only return one flag at a time */
thread_flags_wait_one(flags);
```

Each of these functions:
1. Blocks if the flag condition isn't met
2. Clears the flags it waited for before returning
3. Returns the flags that caused it to wake up

### Reserved Flags

Some flags are reserved for system use:
- `THREAD_FLAG_MSG_WAITING`: Set when a message is pending for the thread
- `THREAD_FLAG_TIMEOUT`: Set when a timeout occurs

Sources: [core/include/thread_flags.h:59-204](core/include/thread_flags.h:59-204), [core/thread_flags.c:20-159](core/thread_flags.c:20-159)

## Practical Example

Here's a simple example demonstrating thread creation, synchronization, and messaging:

```c
#include "thread.h"
#include "msg.h"

#define WORKER_PRIO (THREAD_PRIORITY_MAIN - 1)
#define WORKER_STACKSIZE (THREAD_STACKSIZE_DEFAULT)

static char worker_stack[WORKER_STACKSIZE];
static kernel_pid_t worker_pid;
static msg_t msg_queue[8];

/* Worker thread function */
static void *worker_thread(void *arg)
{
    (void) arg;
    msg_t msg;
    
    /* Initialize message queue for this thread */
    msg_init_queue(msg_queue, 8);
    
    while (1) {
        /* Wait for incoming message */
        msg_receive(&msg);
        
        /* Process message */
        printf("Worker received message: type=%u\n", msg.type);
        
        /* Reply if sender is waiting */
        if (msg.sender_pid != KERNEL_PID_UNDEF) {
            msg.content.value++;
            msg_reply(&msg, &msg);
        }
    }
    
    return NULL;
}

int main(void)
{
    /* Create worker thread */
    worker_pid = thread_create(worker_stack, WORKER_STACKSIZE, 
                              WORKER_PRIO, 0,
                              worker_thread, NULL, "worker");
    
    /* Send a message to worker */
    msg_t msg, reply;
    msg.type = 42;
    msg.content.value = 123;
    
    /* Send message and wait for reply */
    msg_send_receive(&msg, &reply, worker_pid);
    
    printf("Main received reply: value=%lu\n", (unsigned long)reply.content.value);
    
    return 0;
}
```

This example demonstrates:
1. Creating a worker thread with higher priority than main
2. Setting up a message queue for the worker
3. The worker waiting for messages in a loop
4. The main thread sending a message and waiting for a reply
5. The worker processing the message and replying

Sources: [core/include/thread.h:66-91](core/include/thread.h:66-91), [core/include/msg.h:52-91](core/include/msg.h:52-91)

## Stack Usage and Monitoring

RIOT provides functions to measure stack usage, which is especially useful for debugging and optimizing resource-constrained applications.

```mermaid
flowchart TD
    subgraph Stack ["Thread Stack"]
        direction TB
        top["Top of Stack (Low Address)"]
        bottom["Bottom of Stack (High Address)"]
        tcb["Thread Control Block (TCB)"]
        used["Used Stack Space"]
        unused["Unused Stack Space (Filled with Markers)"]
    end
    
    bottom --> tcb
    tcb --> used
    used --> unused
    unused --> top
    
    measure["thread_measure_stack_free()"] --> unused
    ps["ps command"] --> measure
```

Stack monitoring works by filling the stack with marker values (the address of each stack location) during thread creation. When measuring stack usage, the system checks how many of these markers remain untouched.

Functions for stack monitoring:
- `thread_measure_stack_free()`: Returns the number of unused bytes in a thread's stack
- `thread_stack_print()`: Prints stack usage information for debugging

The `ps` command provides a comprehensive view of all threads, including their stack usage when `DEVELHELP` is enabled.

Sources: [core/thread.c:206-233](core/thread.c:206-233), [sys/ps/ps.c:41-152](sys/ps/ps.c:41-152)

## Thread IDs and Names

Each thread is identified by a unique Process ID (PID), which is a small integer value.

- `KERNEL_PID_UNDEF` (0): Represents an invalid or undefined PID
- `KERNEL_PID_FIRST` (1): The first valid PID
- `KERNEL_PID_LAST`: The maximum valid PID (depends on `MAXTHREADS`)

Thread names are optional but useful for debugging. They're enabled by default when `DEVELHELP` is defined, or can be explicitly enabled with `CONFIG_THREAD_NAMES`.

Thread-related utility functions:
- `thread_getpid()`: Get PID of current thread
- `thread_get_active()`: Get pointer to current thread's TCB
- `thread_getname(pid)`: Get name of thread with given PID
- `thread_get()`: Get pointer to thread's TCB by PID

Sources: [core/include/sched.h:109-125](core/include/sched.h:109-125), [core/include/thread.h:396-465](core/include/thread.h:396-465), [core/Kconfig:10-14](core/Kconfig:10-14)

---

# Page: Messaging and IPC

# Messaging and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [makefiles/arch/native.inc.mk](makefiles/arch/native.inc.mk)
- [sys/cpp11-compat/condition_variable.cpp](sys/cpp11-compat/condition_variable.cpp)
- [sys/cpp11-compat/include/riot/chrono.hpp](sys/cpp11-compat/include/riot/chrono.hpp)
- [sys/cpp11-compat/include/riot/condition_variable.hpp](sys/cpp11-compat/include/riot/condition_variable.hpp)
- [sys/cpp11-compat/include/riot/detail/thread_util.hpp](sys/cpp11-compat/include/riot/detail/thread_util.hpp)
- [sys/cpp11-compat/include/riot/mutex.hpp](sys/cpp11-compat/include/riot/mutex.hpp)
- [sys/cpp11-compat/include/riot/thread.hpp](sys/cpp11-compat/include/riot/thread.hpp)
- [sys/cpp11-compat/thread.cpp](sys/cpp11-compat/thread.cpp)
- [sys/include/schedstatistics.h](sys/include/schedstatistics.h)
- [sys/ps/ps.c](sys/ps/ps.c)
- [sys/schedstatistics/Makefile](sys/schedstatistics/Makefile)
- [sys/schedstatistics/schedstatistics.c](sys/schedstatistics/schedstatistics.c)

</details>



RIOT OS provides several Inter-Process Communication (IPC) mechanisms for threads to communicate and synchronize. This page documents the core IPC mechanisms: messages, thread flags, and mailboxes. These mechanisms are implemented in the kernel and provide the foundation for higher-level communication patterns.

For synchronization primitives (mutexes, semaphores, condition variables), see page 3.3.

## Messages

### Message Structure (`msg_t`)

The `msg_t` structure defined in [core/include/msg.h:192-200]() is the fundamental unit of message-based IPC:

```mermaid
classDiagram
    class msg_t {
        kernel_pid_t sender_pid
        uint16_t type
        union content
    }
    class content_union {
        void* ptr
        uint32_t value
    }
    msg_t --> content_union
```

Fields:
- `sender_pid`: Automatically set by `msg_send()` to the calling thread's PID, or `KERNEL_PID_ISR` when sent from an interrupt
- `type`: User-defined 16-bit message type for demultiplexing
- `content.ptr`: Pointer to data (for passing references)
- `content.value`: 32-bit value (for passing small data inline)

Sources: [core/include/msg.h:192-200](), [core/msg.c:96]()

### Message Queues

Threads can optionally enable asynchronous message reception by initializing a message queue. The queue storage is part of the thread's TCB:

Thread Control Block message queue fields ([core/include/thread.h:180-193]()):
- `msg_waiters`: List of threads blocked trying to send to this thread
- `msg_queue`: Circular buffer index (`cib_t`) tracking queue positions
- `msg_array`: Pointer to user-allocated array of `msg_t` structures

To initialize a message queue, call `msg_init_queue()` ([core/msg.c:495-501]()):

```c
msg_t msg_array[8];  // Must be power of 2
msg_init_queue(msg_array, 8);
```

Queue behavior:
- When queue has space: `msg_send()` enqueues and returns immediately
- When queue is full: sender blocks (if using `msg_send()`) or fails (if using `msg_try_send()`)
- When receiver calls `msg_receive()`: messages dequeued in FIFO order

Sources: [core/include/thread.h:180-193](), [core/msg.c:495-501](), [core/msg.c:43-61]()

### Message Send Functions

Message Send API Overview:

| Function | Blocks Sender? | Can Call from ISR? | Use Case |
|----------|----------------|-------------------|----------|
| `msg_send()` | Yes | No (auto-converts to `msg_send_int()`) | Normal thread-to-thread send |
| `msg_try_send()` | No | No | Non-blocking send |
| `msg_send_int()` | N/A | Yes | Send from interrupt handler |
| `msg_send_to_self()` | No | No | Send to own message queue |
| `msg_send_receive()` | Yes (until reply) | No | RPC-style request/reply |

Diagram: Message Sending Flow in `_msg_send()`

```mermaid
flowchart TD
    start["_msg_send(m, target_pid, block)"]
    start --> check_target["thread_get_unchecked(target_pid)"]
    check_target --> set_sender["m->sender_pid = thread_getpid()"]
    set_sender --> check_status{"target->status == STATUS_RECEIVE_BLOCKED?"}
    
    check_status -->|Yes| direct["Copy msg to target->wait_data"]
    direct --> wake["sched_set_status(target, STATUS_PENDING)"]
    wake --> yield["thread_yield_higher()"]
    
    check_status -->|No| try_queue["queue_msg(target, m)"]
    try_queue -->|Success| return_success["return 1"]
    try_queue -->|Fail: No queue or full| check_block{"block == true?"}
    
    check_block -->|No| return_fail["return 0"]
    check_block -->|Yes| add_waiter["thread_add_to_list(&target->msg_waiters, me)"]
    add_waiter --> set_blocked["sched_set_status(me, STATUS_SEND_BLOCKED)"]
    set_blocked --> yield_wait["thread_yield_higher()"]
    yield_wait --> return_success
```

Sources: [core/msg.c:85-179](), [core/msg.c:63-72](), [core/msg.c:74-83]()

### Message Receive Functions

Diagram: Message Receiving Flow in `_msg_receive()`

```mermaid
flowchart TD
    start["_msg_receive(m, block)"]
    start --> check_queue["queue_index = cib_get(&me->msg_queue)"]
    
    check_queue -->|"queue_index >= 0"| dequeue["*m = me->msg_array[queue_index]"]
    dequeue --> check_waiters["next = list_remove_head(&me->msg_waiters)"]
    
    check_waiters -->|"Has waiter"| copy_waiter["Copy waiter's message to queue"]
    copy_waiter --> wake_waiter["sched_set_status(sender, STATUS_PENDING)"]
    wake_waiter --> return_success["return 1"]
    
    check_waiters -->|"No waiters"| return_success
    
    check_queue -->|"queue_index < 0"| check_waiters2["Check msg_waiters list"]
    check_waiters2 -->|"Has waiter"| get_waiter["Get message from waiter"]
    get_waiter --> wake_waiter
    
    check_waiters2 -->|"No waiters"| check_block{"block == 1?"}
    check_block -->|No| return_fail["return -1"]
    check_block -->|Yes| set_wait["me->wait_data = m"]
    set_wait --> set_blocked["sched_set_status(me, STATUS_RECEIVE_BLOCKED)"]
    set_blocked --> yield["thread_yield_higher()"]
    yield --> return_success
```

Key functions:
- `msg_receive(msg_t *m)`: Blocks until message available ([core/msg.c:346-349]())
- `msg_try_receive(msg_t *m)`: Returns -1 if no message available ([core/msg.c:341-344]())

Sources: [core/msg.c:351-438](), [core/msg.c:341-349]()

### Request/Reply Pattern

The `msg_send_receive()` and `msg_reply()` functions implement synchronous RPC:

Diagram: Request/Reply Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Client: msg_send_receive(&req, &reply, server_pid)
    Client->>Client: sched_set_status(me, STATUS_REPLY_BLOCKED)
    Client->>Server: Send request message
    Server->>Server: msg_receive(&req)
    Server->>Server: Process request
    Server->>Client: msg_reply(&req, &reply)
    Client->>Client: Wake up, copy reply
    Client->>Client: Continue with reply
```

Implementation details:
- Client sets its status to `STATUS_REPLY_BLOCKED` ([core/msg.c:278]())
- Server receives message normally via `msg_receive()`
- Server calls `msg_reply()` which copies reply and wakes client ([core/msg.c:288-317]())
- Client must use `msg_reply()`, not `msg_send()`, to respond

Sources: [core/msg.c:272-286](), [core/msg.c:288-317]()

### Thread States Related to Messaging

Diagram: Message-Related Thread State Transitions

```mermaid
stateDiagram-v2
    [*] --> STATUS_RUNNING
    STATUS_RUNNING --> STATUS_RECEIVE_BLOCKED: msg_receive() no msg
    STATUS_RECEIVE_BLOCKED --> STATUS_PENDING: msg arrives
    
    STATUS_RUNNING --> STATUS_SEND_BLOCKED: msg_send() receiver not ready
    STATUS_SEND_BLOCKED --> STATUS_PENDING: receiver calls msg_receive()
    
    STATUS_RUNNING --> STATUS_REPLY_BLOCKED: msg_send_receive()
    STATUS_REPLY_BLOCKED --> STATUS_PENDING: msg_reply() called
    
    STATUS_PENDING --> STATUS_RUNNING: scheduled by sched_run()
```

Thread states defined in [core/include/sched.h:158-174]():
- `STATUS_RECEIVE_BLOCKED`: Thread waiting for message in `msg_receive()`
- `STATUS_SEND_BLOCKED`: Thread waiting to deliver message in `msg_send()`
- `STATUS_REPLY_BLOCKED`: Thread waiting for reply in `msg_send_receive()`

Sources: [core/include/sched.h:158-174](), [core/thread.c:380-393](), [core/msg.c:148-151]()

### Message Bus

The message bus provides publish/subscribe messaging for broadcasting to multiple threads.

Diagram: Message Bus Architecture

```mermaid
flowchart TD
    subgraph msg_bus_t
        subs["list_node_t subs"]
    end
    
    subgraph "Subscribers"
        entry1["msg_bus_entry_t"]
        entry2["msg_bus_entry_t"]
        entry3["msg_bus_entry_t"]
    end
    
    publisher["Publisher Thread"] -->|"msg_send_bus(m, bus)"| msg_bus_t
    msg_bus_t --> entry1
    msg_bus_t --> entry2
    msg_bus_t --> entry3
    
    entry1 -->|"event_mask matches"| thread1["Thread PID 1"]
    entry2 -->|"event_mask matches"| thread2["Thread PID 2"]
    entry3 -->|"event_mask matches"| thread3["Thread PID 3"]
```

Key data structures ([core/include/msg_bus.h]()):
- `msg_bus_t`: Contains linked list of subscribers
- `msg_bus_entry_t`: Contains PID and 32-bit event mask

Message bus operation ([core/msg.c:240-270]()):
1. Publisher calls `msg_send_bus(msg, bus)`
2. Function iterates subscriber list
3. For each subscriber, checks if `(subscriber->event_mask & (1 << msg->type))` matches
4. Calls `_msg_send_oneway()` to deliver to matching subscribers
5. Returns count of messages delivered

The message type field's lower 5 bits select one of 32 event types that can be filtered via the event mask.

Sources: [core/include/msg_bus.h:52-77](), [core/msg.c:240-270]()

## Thread Flags

Thread flags provide a lightweight notification mechanism where each thread has a 16-bit flags field. Flags can be set from ISRs without risk of failure.

### Thread Flags Data Structure

Each thread has a `flags` field in its TCB ([core/include/thread.h:175]()):

```c
typedef uint16_t thread_flags_t;

struct _thread {
    // ...
    thread_flags_t flags;  // 16 flag bits
    // ...
};
```

Predefined flags ([core/include/thread_flags.h:93-99]()):
- `THREAD_FLAG_MSG_WAITING` (bit 15): Set when message arrives
- `THREAD_FLAG_TIMEOUT` (bit 14): Set by `xtimer_set_timeout_flag()`

### Thread Flags API

Diagram: Thread Flags Operations

```mermaid
flowchart LR
    subgraph "Set Operations"
        set["thread_flags_set(thread, mask)"]
        set_int["From ISR or other thread"]
    end
    
    subgraph "Wait Operations"
        wait_any["thread_flags_wait_any(mask)"]
        wait_all["thread_flags_wait_all(mask)"]
        wait_one["thread_flags_wait_one(mask)"]
    end
    
    subgraph "Thread State"
        blocked_any["STATUS_FLAG_BLOCKED_ANY"]
        blocked_all["STATUS_FLAG_BLOCKED_ALL"]
        pending["STATUS_PENDING"]
    end
    
    set --> pending
    wait_any --> blocked_any
    wait_all --> blocked_all
    blocked_any --> pending
    blocked_all --> pending
```

Key functions:
- `thread_flags_set(thread, mask)`: Set flags and wake thread if waiting ([core/thread_flags.c:143-157]())
- `thread_flags_wait_any(mask)`: Block until any flag in mask is set ([core/thread_flags.c:100-106]())
- `thread_flags_wait_all(mask)`: Block until all flags in mask are set ([core/thread_flags.c:119-135]())
- `thread_flags_clear(mask)`: Clear specified flags ([core/thread_flags.c:77-85]())

Implementation detail: `THREAD_FLAG_MSG_WAITING` is automatically set by the messaging system when a message is queued ([core/msg.c:58]()).

Sources: [core/include/thread_flags.h:1-208](), [core/thread_flags.c:25-157](), [core/msg.c:58]()

## Mailboxes

Mailboxes (`mbox_t`) provide a higher-level abstraction over messages with a fixed-size queue and blocking put/get operations.

### Mailbox Structure

Diagram: Mailbox Components

```mermaid
classDiagram
    class mbox_t {
        list_node_t readers
        list_node_t writers
        cib_t cib
        msg_t* msg_array
    }
    
    class thread_lists {
        Blocked readers
        Blocked writers
    }
    
    class storage {
        msg_t[] array
        cib_t indices
    }
    
    mbox_t --> thread_lists
    mbox_t --> storage
```

Structure definition ([core/include/mbox.h:37-42]()):
- `readers`: List of threads blocked in `mbox_get()`
- `writers`: List of threads blocked in `mbox_put()` when full
- `cib`: Circular index buffer for queue management
- `msg_array`: User-allocated storage for messages

### Mailbox Operations

Diagram: Mailbox Put/Get Flow

```mermaid
flowchart TD
    put_start["mbox_put(mbox, msg)"]
    put_start --> check_readers{"readers list empty?"}
    
    check_readers -->|No| wake_reader["Wake first reader, copy msg"]
    wake_reader --> put_done["Return"]
    
    check_readers -->|Yes| check_full{"cib_full()?"}
    check_full -->|No| enqueue["cib_put(), copy msg to array"]
    enqueue --> put_done
    
    check_full -->|Yes| block_writer["Add to writers list, block"]
    block_writer --> put_done
    
    get_start["mbox_get(mbox, msg)"]
    get_start --> check_avail{"cib_avail() > 0?"}
    
    check_avail -->|Yes| dequeue["cib_get(), copy msg from array"]
    dequeue --> check_writers{"writers list empty?"}
    check_writers -->|No| wake_writer["Wake first writer"]
    wake_writer --> get_done["Return"]
    check_writers -->|Yes| get_done
    
    check_avail -->|No| block_reader["Add to readers list, block"]
    block_reader --> get_done
```

Key functions:
- `mbox_init(mbox, queue, size)`: Initialize mailbox ([core/include/mbox.h:58-64]())
- `mbox_put(mbox, msg)`: Blocking put ([core/include/mbox.h:107-110]())
- `mbox_try_put(mbox, msg)`: Non-blocking put ([core/include/mbox.h:123-126]())
- `mbox_get(mbox, msg)`: Blocking get ([core/include/mbox.h:137-140]())
- `mbox_try_get(mbox, msg)`: Non-blocking get ([core/include/mbox.h:153-156]())

Implementation: Both put and get operations first check for waiting threads on the opposite side (readers for put, writers for get) and wake them directly. Only when no one is waiting does the operation use the queue. This minimizes latency for synchronized communication.

Sources: [core/include/mbox.h:1-200](), [core/mbox.c:57-124]()

## Conclusion

The messaging system in RIOT OS provides a versatile mechanism for inter-thread communication. It supports both synchronous and asynchronous messaging patterns, with blocking and non-blocking variants to accommodate different needs. The message queue feature enables threads to handle messages at their own pace, while the message bus extends the system to support broadcast communication patterns.

By integrating closely with the thread scheduler, the messaging system provides efficient thread synchronization capabilities that form the foundation for many higher-level communication patterns in RIOT OS applications.

---

# Page: Synchronization Primitives

# Synchronization Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [makefiles/arch/native.inc.mk](makefiles/arch/native.inc.mk)
- [sys/cpp11-compat/condition_variable.cpp](sys/cpp11-compat/condition_variable.cpp)
- [sys/cpp11-compat/include/riot/chrono.hpp](sys/cpp11-compat/include/riot/chrono.hpp)
- [sys/cpp11-compat/include/riot/condition_variable.hpp](sys/cpp11-compat/include/riot/condition_variable.hpp)
- [sys/cpp11-compat/include/riot/detail/thread_util.hpp](sys/cpp11-compat/include/riot/detail/thread_util.hpp)
- [sys/cpp11-compat/include/riot/mutex.hpp](sys/cpp11-compat/include/riot/mutex.hpp)
- [sys/cpp11-compat/include/riot/thread.hpp](sys/cpp11-compat/include/riot/thread.hpp)
- [sys/cpp11-compat/thread.cpp](sys/cpp11-compat/thread.cpp)
- [sys/include/schedstatistics.h](sys/include/schedstatistics.h)
- [sys/ps/ps.c](sys/ps/ps.c)
- [sys/schedstatistics/Makefile](sys/schedstatistics/Makefile)
- [sys/schedstatistics/schedstatistics.c](sys/schedstatistics/schedstatistics.c)

</details>



This page documents the synchronization primitives available in RIOT OS for thread coordination and inter-thread communication. These primitives help manage concurrent access to shared resources and enable threads to safely communicate with each other.

For information about thread creation and management, see [Thread Management](#3.1). For details about the message passing system, see [Messaging System](#3.2).

## Overview of Synchronization Primitives

RIOT OS provides several synchronization primitives to handle different concurrency needs:

| Primitive | Purpose | Key Features |
|-----------|---------|--------------|
| Mutex | Protect shared resources | Simple locking, priority inheritance option |
| Messaging | Thread communication | Direct thread-to-thread communication |
| Thread Flags | Lightweight signaling | Up to 16 binary flags per thread |
| Condition Variables | Wait for conditions | Mesa-style semantics with mutex integration |
| Mailbox | Message queue | Multiple producers/consumers |

## Thread States and Synchronization

Synchronization primitives interact with the RIOT OS scheduler by changing thread states. Understanding these state transitions is crucial for effective use of these primitives.

### Thread State Diagram

```mermaid
graph TD
    Running["Thread (RUNNING)"]
    Pending["Thread (PENDING)"]
    MutexBlocked["Thread (MUTEX_BLOCKED)"]
    RecvBlocked["Thread (RECEIVE_BLOCKED)"]
    SendBlocked["Thread (SEND_BLOCKED)"]
    ReplyBlocked["Thread (REPLY_BLOCKED)"]
    FlagBlocked["Thread (FLAG_BLOCKED)"]
    CondBlocked["Thread (COND_BLOCKED)"]
    
    Running --> MutexBlocked["STATUS_MUTEX_BLOCKED"]
    Running --> RecvBlocked["STATUS_RECEIVE_BLOCKED"]
    Running --> SendBlocked["STATUS_SEND_BLOCKED"]
    Running --> ReplyBlocked["STATUS_REPLY_BLOCKED"]
    Running --> FlagBlocked["STATUS_FLAG_BLOCKED"]
    Running --> CondBlocked["STATUS_COND_BLOCKED"]
    
    MutexBlocked --> Pending
    RecvBlocked --> Pending
    SendBlocked --> Pending
    ReplyBlocked --> Pending
    FlagBlocked --> Pending
    CondBlocked --> Pending
    
    Pending --> Running
```

Sources: [core/include/sched.h:162-177](), [core/thread.c:46-62]()

## Mutexes

Mutexes provide mutual exclusion, allowing only one thread at a time to access a shared resource.

### Mutex States

```mermaid
graph TD
    Unlocked["Mutex (Unlocked)\nqueue.next = NULL"]
    Locked["Mutex (Locked, no waiters)\nqueue.next = MUTEX_LOCKED"]
    LockedWithWaiters["Mutex (Locked, with waiters)\nqueue.next -> list of threads"]
    
    Unlocked -- "mutex_lock()" --> Locked
    Locked -- "mutex_lock() by another thread" --> LockedWithWaiters
    LockedWithWaiters -- "mutex_unlock()" --> Locked
    Locked -- "mutex_unlock()" --> Unlocked
```

Sources: [core/include/mutex.h:39-77](), [core/mutex.c:51-96](), [core/mutex.doc.md:14-48]()

### Mutex Implementation

A `mutex_t` structure contains a queue for threads waiting to acquire the mutex. When locked with no waiters, the queue.next pointer is set to the special value MUTEX_LOCKED.

```mermaid
graph TD
    subgraph "Mutex Internal Structure"
        MutexStruct["mutex_t"]
        Queue["queue (list_node_t)"]
        
        MutexStruct --> Queue
    end
    
    subgraph "Thread Control Block"
        ThreadStruct["thread_t"]
        RQEntry["rq_entry (for queuing)"]
        
        ThreadStruct --> RQEntry
    end
    
    Queue -. "when locked with waiters" .-> RQEntry
```

Sources: [core/include/mutex.h:39-77](), [core/mutex.c:98-136]()

### Mutex API

- `mutex_init(&mutex)`: Initialize mutex (use `MUTEX_INIT` for static initialization)
- `mutex_lock(&mutex)`: Acquire mutex (blocking)
- `mutex_trylock(&mutex)`: Try to acquire mutex (non-blocking)
- `mutex_unlock(&mutex)`: Release mutex

Example usage:

```c
mutex_t resource_mutex = MUTEX_INIT;

void thread_func(void *arg) {
    while (1) {
        mutex_lock(&resource_mutex);
        // Access protected resource
        mutex_unlock(&resource_mutex);
    }
}
```

Sources: [core/include/mutex.h:144-147](), [core/include/mutex.h:205-227](), [core/mutex.c:187-205]()

### Priority Inheritance

When the `core_mutex_priority_inheritance` module is enabled, RIOT OS implements priority inheritance to prevent priority inversion. When a high-priority thread is blocked waiting for a mutex held by a lower-priority thread, the lower-priority thread temporarily inherits the higher priority.

Sources: [core/mutex.c:79-87](), [core/include/mutex.h:69-76](), [core/mutex.c:219-227]()

## Message Queues

Message passing is the primary inter-thread communication mechanism in RIOT OS. Each thread can have its own message queue.

### Message Structure and Queue

```mermaid
graph TD
    subgraph "Message Structure"
        Msg["msg_t"]
        SenderPID["sender_pid"]
        Type["type"]
        Content["content (union)"]
        
        Msg --> SenderPID
        Msg --> Type
        Msg --> Content
    end
    
    subgraph "Thread Structure"
        Thread["thread_t"]
        MsgQueue["msg_queue (cib_t)"]
        MsgArray["msg_array"]
        MsgWaiters["msg_waiters (list)"]
        
        Thread --> MsgQueue
        Thread --> MsgArray
        Thread --> MsgWaiters
    end
    
    MsgQueue -- "indexes into" --> MsgArray
```

Sources: [core/include/msg.h:195-203](), [core/include/thread.h:189-196](), [core/msg.c:46-65]()

### Message API

- `msg_init_queue(array, size)`: Initialize message queue
- `msg_send(&msg, pid)`: Send message (blocking if necessary)
- `msg_try_send(&msg, pid)`: Try to send message (non-blocking)
- `msg_receive(&msg)`: Receive message (blocking)
- `msg_try_receive(&msg)`: Try to receive message (non-blocking)
- `msg_send_receive(&msg, &reply, pid)`: Send message and wait for reply
- `msg_reply(&msg, &reply)`: Reply to a message

Example usage:

```c
msg_t msg_queue[8];

void thread_func(void *arg) {
    msg_t msg;
    msg_init_queue(msg_queue, 8);
    
    while (1) {
        msg_receive(&msg);
        // Process message
        
        // If message requires a reply
        msg_t reply = { .content.value = 42 };
        msg_reply(&msg, &reply);
    }
}
```

Sources: [core/include/msg.h:417-418](), [core/msg.c:67-87](), [core/msg.c:351-354](), [core/msg.c:345-349](), [core/msg.c:277-291](), [core/msg.c:293-322]()

## Thread Flags

Thread flags provide a lightweight signaling mechanism between threads. Each thread has up to 16 flags that can be set by any thread but can only be read or cleared by the thread itself.

### Thread Flags Structure

```mermaid
graph TD
    Thread["thread_t"]
    Flags["flags (16-bit bitmask)"]
    
    Thread --> Flags
    
    subgraph "Operations"
        Set["thread_flags_set()"]
        Clear["thread_flags_clear()"]
        WaitAny["thread_flags_wait_any()"]
        WaitAll["thread_flags_wait_all()"]
    end
    
    Set -- "sets bits in" --> Flags
    Clear -- "clears bits in" --> Flags
    Flags -- "checked by" --> WaitAny
    Flags -- "checked by" --> WaitAll
```

Sources: [core/include/thread_flags.h:121](), [core/include/thread.h:177-179](), [core/thread_flags.c:145-159]()

### Thread Flags API

- `thread_flags_set(thread, mask)`: Set flags on a thread
- `thread_flags_clear(mask)`: Clear flags on the current thread
- `thread_flags_wait_any(mask)`: Wait for any of the specified flags
- `thread_flags_wait_all(mask)`: Wait for all of the specified flags
- `thread_flags_wait_one(mask)`: Wait for exactly one flag

Example usage:

```c
void thread_func(void *arg) {
    while (1) {
        thread_flags_t flags = thread_flags_wait_any(0x0003);
        if (flags & 0x0001) {
            // Handle flag 1
        }
        if (flags & 0x0002) {
            // Handle flag 2
        }
    }
}

// In another thread:
thread_flags_set(thread_pid, 0x0001);
```

Sources: [core/include/thread_flags.h:130](), [core/include/thread_flags.h:140](), [core/include/thread_flags.h:155](), [core/include/thread_flags.h:170](), [core/include/thread_flags.h:182]()

### Reserved Thread Flags

Some thread flags are reserved for system use:

- `THREAD_FLAG_MSG_WAITING` (bit 15): Set when a message is available
- `THREAD_FLAG_TIMEOUT` (bit 14): Set by xtimer when a timeout expires

Sources: [core/include/thread_flags.h:96-102](), [core/include/thread_flags.h:115]()

## Condition Variables

Condition variables allow threads to wait for a specific condition to occur. They are typically used with mutexes to ensure that condition checking is race-free.

### Condition Variable Structure

```mermaid
graph TD
    CondVar["cond_t"]
    Queue["queue (list of threads)"]
    
    CondVar --> Queue
    
    subgraph "Operations"
        Wait["cond_wait()"]
        Signal["cond_signal()"]
        Broadcast["cond_broadcast()"]
    end
    
    Wait -- "adds thread to" --> Queue
    Signal -- "removes one thread from" --> Queue
    Broadcast -- "removes all threads from" --> Queue
```

Sources: [core/include/cond.h](), [core/cond.c:30-51]()

### Condition Variable API

- `cond_init(&cond)`: Initialize condition variable
- `cond_wait(&cond, &mutex)`: Wait for condition, releasing mutex
- `cond_signal(&cond)`: Signal one thread waiting on condition
- `cond_broadcast(&cond)`: Signal all threads waiting on condition

Example usage:

```c
mutex_t mutex = MUTEX_INIT;
cond_t cond = COND_INIT;
int data_ready = 0;

void producer(void *arg) {
    while (1) {
        mutex_lock(&mutex);
        // Produce data
        data_ready = 1;
        cond_signal(&cond);
        mutex_unlock(&mutex);
    }
}

void consumer(void *arg) {
    while (1) {
        mutex_lock(&mutex);
        while (!data_ready) {
            cond_wait(&cond, &mutex);
        }
        // Consume data
        data_ready = 0;
        mutex_unlock(&mutex);
    }
}
```

Sources: [core/cond.c:30-33](), [core/cond.c:35-51](), [core/cond.c:53-74]()

## Mailboxes

Mailboxes provide a more flexible message queue that can be shared between multiple threads. Unlike thread-specific message queues, any thread can put messages into or get messages from a mailbox.

### Mailbox Structure

```mermaid
graph TD
    Mbox["mbox_t"]
    Readers["readers (list of threads)"]
    Writers["writers (list of threads)"]
    CIB["cib (circular index buffer)"]
    MsgArray["msg_array"]
    
    Mbox --> Readers
    Mbox --> Writers
    Mbox --> CIB
    Mbox --> MsgArray
    
    CIB -- "indexes" --> MsgArray
```

Sources: [core/include/mbox.h:40-45](), [core/mbox.c:60-95](), [core/mbox.c:97-127]()

### Mailbox API

- `mbox_init(&mbox, msg_array, size)`: Initialize mailbox
- `mbox_put(&mbox, &msg)`: Put message in mailbox (blocking)
- `mbox_try_put(&mbox, &msg)`: Try to put message in mailbox (non-blocking)
- `mbox_get(&mbox, &msg)`: Get message from mailbox (blocking)
- `mbox_try_get(&mbox, &msg)`: Try to get message from mailbox (non-blocking)

Example usage:

```c
msg_t msg_array[8];
mbox_t mbox;

void init(void) {
    mbox_init(&mbox, msg_array, 8);
}

void producer(void *arg) {
    while (1) {
        msg_t msg = { .content.value = 42 };
        mbox_put(&mbox, &msg);
    }
}

void consumer(void *arg) {
    while (1) {
        msg_t msg;
        mbox_get(&mbox, &msg);
        // Process message
    }
}
```

Sources: [core/include/mbox.h:61-67](), [core/include/mbox.h:110-113](), [core/include/mbox.h:126-129](), [core/include/mbox.h:140-143](), [core/include/mbox.h:156-159]()

## Message Bus

The message bus module provides a publish-subscribe pattern for broadcast messaging. Threads can subscribe to specific event types on a bus, and messages posted to the bus will be delivered to all subscribers.

```mermaid
graph TD
    Bus["msg_bus_t"]
    Subscribers["subscribers (list)"]
    
    Bus --> Subscribers
    
    Thread1["Thread 1 (subscriber)"]
    Thread2["Thread 2 (subscriber)"]
    Thread3["Thread 3 (publisher)"]
    
    Subscribers --> Thread1
    Subscribers --> Thread2
    
    Thread3 -- "posts message" --> Bus
    Bus -- "delivers to subscribers" --> Thread1
    Bus -- "delivers to subscribers" --> Thread2
```

Sources: [core/include/msg_bus.h:52-66](), [core/msg_bus.c:26-33](), [core/msg_bus.c:33-54]()

### Message Bus API

- `msg_bus_init(&bus)`: Initialize message bus
- `msg_bus_attach(&bus, &entry)`: Attach thread to bus
- `msg_bus_detach(&bus, &entry)`: Detach thread from bus
- `msg_bus_subscribe(&entry, type)`: Subscribe to event type
- `msg_bus_unsubscribe(&entry, type)`: Unsubscribe from event type
- `msg_bus_post(&bus, type, arg)`: Post message to bus

Sources: [core/include/msg_bus.h:84](), [core/include/msg_bus.h:198-202](), [core/include/msg_bus.h:212-216](), [core/include/msg_bus.h:250-260]()

## Choosing the Right Primitive

| Primitive | Best For | Considerations |
|-----------|----------|----------------|
| Mutex | Protecting shared resources | Keep critical sections short |
| Message Queue | One-to-one thread communication | Sender knows receiver's PID |
| Thread Flags | Lightweight signaling | Limited to 16 flags per thread |
| Condition Variables | Waiting for conditions to change | Always use with mutex |
| Mailbox | Many-to-many thread communication | Separate from thread structure |
| Message Bus | One-to-many broadcasting | Event-based communication |

When selecting a synchronization primitive, consider:

1. The relationship between threads (one-to-one, many-to-many)
2. The type of data being shared or communicated
3. The blocking behavior needed
4. The performance requirements

Sources: [core/mutex.doc.md]()

## Best Practices

1. **Avoid Deadlocks**: Always acquire multiple mutexes in the same order
2. **Keep Critical Sections Small**: Minimize the code between mutex lock/unlock
3. **Use Thread Flags for Signaling**: Prefer thread flags over mutexes for simple signaling
4. **Check Return Values**: Always check the return values of synchronization functions
5. **Consider Priority Inheritance**: Enable the `core_mutex_priority_inheritance` module when using mutexes in time-critical applications

Sources: [core/mutex.doc.md](), [core/include/mutex.h:5-9]()

---

# Page: Network Stack

# Network Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.dep](Makefile.dep)
- [drivers/Kconfig](drivers/Kconfig)
- [drivers/Makefile.dep](drivers/Makefile.dep)
- [drivers/saul/init_devs/auto_init_saul_adc.c](drivers/saul/init_devs/auto_init_saul_adc.c)
- [drivers/saul/init_devs/auto_init_saul_gpio.c](drivers/saul/init_devs/auto_init_saul_gpio.c)
- [drivers/saul/init_devs/auto_init_saul_nrf_temperature.c](drivers/saul/init_devs/auto_init_saul_nrf_temperature.c)
- [drivers/saul/init_devs/init.c](drivers/saul/init_devs/init.c)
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
- [sys/include/net/gnrc.h](sys/include/net/gnrc.h)
- [sys/include/net/gnrc/icmpv6.h](sys/include/net/gnrc/icmpv6.h)
- [sys/include/net/gnrc/icmpv6/echo.h](sys/include/net/gnrc/icmpv6/echo.h)
- [sys/include/net/gnrc/ipv6/hdr.h](sys/include/net/gnrc/ipv6/hdr.h)
- [sys/include/net/gnrc/netapi.h](sys/include/net/gnrc/netapi.h)
- [sys/include/net/gnrc/netapi/notify.h](sys/include/net/gnrc/netapi/notify.h)
- [sys/include/net/gnrc/netreg.h](sys/include/net/gnrc/netreg.h)
- [sys/include/net/gnrc/nettype.h](sys/include/net/gnrc/nettype.h)
- [sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h](sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h)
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
- [sys/shell/Makefile.dep](sys/shell/Makefile.dep)
- [sys/shell/cmds/coreclk.c](sys/shell/cmds/coreclk.c)
- [sys/shell/cmds/iw.c](sys/shell/cmds/iw.c)
- [sys/shell/cmds/openthread.c](sys/shell/cmds/openthread.c)
- [sys/shell/cmds/udp.c](sys/shell/cmds/udp.c)
- [sys/shell/cmds/udp.doc.md](sys/shell/cmds/udp.doc.md)
- [sys/shell/cmds/vfs.c](sys/shell/cmds/vfs.c)
- [sys/ztimer64/ztimer64.c](sys/ztimer64/ztimer64.c)

</details>



The Network Stack in RIOT OS provides a modular, layered architecture for network communication, from hardware device drivers to application-layer protocols. This document explains the overall structure and components of the networking subsystem, focusing on the GNRC (Generic Network Stack) implementation, which is the default networking stack in RIOT OS.

For information about network device drivers specifically, see [Hardware Support](#5). For details about specific networking applications, see [Applications](#1).

## Architecture Overview

The RIOT OS network stack follows a layered approach, similar to the traditional OSI model, but with some adaptations for constrained IoT devices. The main components are organized as follows:

```mermaid
graph TB
    subgraph "Application Layer"
        app["Applications"]
        gcoap["gCoAP"]
        nanocoap["nanoCoAP"]
        mqttsn["MQTT-SN"]
    end
    
    subgraph "Socket API"
        sock["SOCK API"]
        sock_udp["SOCK UDP"]
        sock_tcp["SOCK TCP"]
        sock_dtls["SOCK DTLS"]
    end
    
    subgraph "Network Layer"
        ipv6["IPv6 Stack"]
        nib["Neighbor Information Base"]
        rpl["RPL Routing"]
        sixlowpan["6LoWPAN Adaptation"]
    end
    
    subgraph "Link Layer"
        gnrc_netif["GNRC Network Interfaces"]
    end
    
    subgraph "Device Layer"
        netdev["netdev API"]
        drivers["Device Drivers"]
    end
    
    app --> gcoap
    app --> nanocoap
    app --> mqttsn
    
    gcoap --> sock_udp
    nanocoap --> sock_udp
    mqttsn --> sock_udp
    
    sock_udp --> ipv6
    sock_tcp --> ipv6
    sock_dtls --> sock_udp
    
    ipv6 --> nib
    ipv6 --> rpl
    ipv6 --> sixlowpan
    
    sixlowpan --> gnrc_netif
    ipv6 --> gnrc_netif
    
    gnrc_netif --> netdev
    
    netdev --> drivers
```

Sources:
- [sys/net/gnrc/netif/gnrc_netif.c]()
- [sys/include/net/gnrc/netif.h]()
- [sys/include/net/gnrc/ipv6/nib.h]()
- [sys/include/net/nanocoap.h]()
- [sys/include/net/gcoap.h]()

## Network Interfaces (gnrc_netif)

Network interfaces in RIOT OS are represented by the `gnrc_netif` module, which provides an abstraction layer over physical network interfaces. Each network interface runs in its own thread, processing packets and events.

```mermaid
classDiagram
    class gnrc_netif_t {
        +netif_t netif
        +rmutex_t mutex
        +netdev_t *dev
        +const gnrc_netif_ops_t *ops
        +netdev_type_t device_type
        +kernel_pid_t pid
        +uint8_t flags
        +uint16_t max_pkt_size
        +ipv6_t ipv6
    }
    
    class ipv6_t {
        +ipv6_addr_t addrs[]
        +uint8_t addrs_flags[]
        +ipv6_addr_t groups[]
        +uint16_t mtu
        +uint8_t cur_hl
    }
    
    gnrc_netif_t --> ipv6_t : "contains"
```

The `gnrc_netif` module handles:
- Network interface initialization and management
- Address configuration (IPv6 addresses, multicast groups)
- Packet reception and transmission
- Interface capabilities and options via `netopt` API

Key functions:
- `gnrc_netif_create()`: Creates a new network interface
- `gnrc_netif_iter()`: Iterates over available interfaces
- `gnrc_netif_get_by_pid()`: Retrieves interface by thread ID
- `gnrc_netif_ipv6_addr_add_internal()`: Adds IPv6 address to interface

Sources:
- [sys/net/gnrc/netif/gnrc_netif.c:64-104]() - Interface creation
- [sys/net/gnrc/netif/gnrc_netif.c:138-167]() - Interface iteration
- [sys/net/gnrc/netif/gnrc_netif.c:477-487]() - Interface lookup
- [sys/net/gnrc/netif/gnrc_netif.c:594-685]() - IPv6 address management

## IPv6 Stack

RIOT OS implements a full IPv6 stack, including header processing, Neighbor Discovery Protocol (NDP), and packet forwarding. The IPv6 stack is centered around the Network Information Base (NIB), which replaces the traditional neighbor cache, prefix list, and routing table.

### Network Information Base (NIB)

The NIB stores information about neighbors, prefixes, and routes in a unified data structure. It's designed to be memory-efficient for constrained devices.

```mermaid
graph TD
    subgraph "NIB Components"
        nc["Neighbor Cache"]
        pl["Prefix List"]
        drl["Default Router List"]
        dc["Destination Cache"]
    end
    
    subgraph "NIB Data Structures"
        onl["_nib_onl_entry_t - On-link entries"]
        offl["_nib_offl_entry_t - Off-link entries"]
        dr["_nib_dr_entry_t - Default router entries"]
    end
    
    subgraph "NIB Operations"
        nd["Neighbor Discovery"]
        ar["Address Resolution"]
        dar["Destination Address Resolution"]
        ra["Router Advertisement Processing"]
        dad["Duplicate Address Detection"]
    end
    
    nc --> onl
    pl --> offl
    drl --> dr
    dc --> offl
    
    onl --> nd
    onl --> ar
    offl --> dar
    dr --> ra
    onl --> dad
```

Key NIB features:
- Neighbor cache for address resolution (IPv6-to-L2 mapping)
- Prefix list for on-link determination and SLAAC
- Default router list for off-link routes
- Destination cache for next-hop caching

Sources:
- [sys/net/gnrc/network_layer/ipv6/nib/nib.c:115-127]() - NIB initialization
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:41-44]() - NIB data structures
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c]() - Address resolution state machine

## Routing Protocols

### RPL (Routing Protocol for Low-Power and Lossy Networks)

RPL is the primary routing protocol supported by RIOT OS for low-power IoT networks. It builds a Destination Oriented Directed Acyclic Graph (DODAG) for routing.

```mermaid
graph TD
    subgraph "RPL Control Messages"
        dio["DIO - DODAG Information Object"]
        dao["DAO - Destination Advertisement Object"]
        dis["DIS - DODAG Information Solicitation"]
    end
    
    subgraph "RPL Data Structures"
        instance["gnrc_rpl_instance_t"]
        dodag["gnrc_rpl_dodag_t"]
        parent["gnrc_rpl_parent_t"]
    end
    
    subgraph "RPL Mechanisms"
        of["Objective Function"]
        rank["Rank Calculation"]
        ps["Parent Selection"]
        repair["Local & Global Repair"]
    end
    
    instance --> dodag
    dodag --> parent
    
    dio --> dodag
    dao --> instance
    dis --> instance
    
    of --> rank
    rank --> ps
    ps --> parent
    repair --> dodag
```

Key RPL components:
- DODAG (Destination Oriented Directed Acyclic Graph) structure
- RPL Instance containing one or more DODAGs
- Objective Function for parent selection and rank calculation
- Control messages: DIO, DAO, DIS

RPL in RIOT OS primarily implements storing mode, where each node maintains routes to its sub-DODAG.

Sources:
- [sys/net/gnrc/routing/rpl/gnrc_rpl.c:81-104]() - RPL initialization
- [sys/net/gnrc/routing/rpl/gnrc_rpl_dodag.c:80-111]() - Instance creation
- [sys/net/gnrc/routing/rpl/gnrc_rpl_control_messages.c:186-244]() - Message sending

## Socket API

RIOT OS provides a Berkeley-like socket API for application communication, abstracting the underlying network stack implementation.

```mermaid
graph TD
    subgraph "Socket Types"
        sock_udp["sock_udp_t - UDP Sockets"]
        sock_tcp["sock_tcp_t - TCP Sockets"]
        sock_dtls["sock_dtls_t - DTLS Sockets"]
        sock_ip["sock_ip_t - Raw IP Sockets"]
    end
    
    subgraph "Socket Operations"
        create["create/open"]
        bind["bind"]
        connect["connect"]
        send["send"]
        recv["receive"]
        close["close"]
    end
    
    subgraph "Application Wrappers"
        nanocoap_sock["nanocoap_sock_*"]
        gcoap["gcoap_*"]
    end
    
    sock_udp --> create
    sock_udp --> bind
    sock_udp --> send
    sock_udp --> recv
    sock_udp --> close
    
    sock_tcp --> create
    sock_tcp --> bind
    sock_tcp --> connect
    sock_tcp --> send
    sock_tcp --> recv
    sock_tcp --> close
    
    nanocoap_sock --> sock_udp
    gcoap --> sock_udp
```

Key socket functions:
- `sock_udp_create()`: Creates a UDP socket
- `sock_udp_send()`: Sends a UDP datagram
- `sock_udp_recv()`: Receives a UDP datagram
- `sock_tcp_connect()`: Establishes a TCP connection
- `sock_dtls_create()`: Creates a DTLS socket for secure communication

For CoAP applications, higher-level APIs are provided:
- `nanocoap_sock_request()`: Sends a CoAP request and waits for response
- `gcoap_req_send()`: Sends a CoAP request with callback for response

Sources:
- [sys/net/application_layer/nanocoap/sock.c:239-418]() - nanoCoAP socket implementation
- [sys/include/net/nanocoap_sock.h:68-101]() - nanoCoAP socket API documentation

## Application Layer Protocols

### CoAP (Constrained Application Protocol)

RIOT OS provides two main implementations of CoAP:

```mermaid
graph TD
    subgraph "CoAP Features"
        reqresp["Request/Response"]
        blockwise["Block-wise Transfer"]
        observe["Resource Observation"]
        options["Options Handling"]
        security["DTLS Security"]
    end
    
    subgraph "CoAP Implementations"
        nanocoap["nanoCoAP
        - Lightweight
        - Minimal resources
        - Simple API"]
        
        gcoap["gCoAP
        - Feature-rich
        - Built on nanoCoAP
        - Thread-based"]
    end
    
    nanocoap --> reqresp
    nanocoap --> blockwise
    nanocoap --> options
    
    gcoap --> nanocoap
    gcoap --> observe
    gcoap --> security
```

#### nanoCoAP

A minimal, lightweight CoAP implementation designed for constrained devices with limited resources. It provides:
- CoAP message parsing and creation
- URI path matching
- Options handling
- Block-wise transfer support
- Simple request/response API

#### gCoAP

A more comprehensive CoAP implementation built on top of nanoCoAP that adds:
- Resource observation (RFC 7641)
- DTLS for transport security
- Proxy support
- Request/response handling in a dedicated thread
- Convenient resource registration

Sources:
- [sys/net/application_layer/nanocoap/nanocoap.c:80-186]() - CoAP message parsing
- [sys/net/application_layer/gcoap/gcoap.c:173-223]() - gCoAP event loop
- [sys/include/net/nanocoap.h:12-67]() - nanoCoAP documentation
- [sys/include/net/gcoap.h:11-139]() - gCoAP documentation

## Network Stack Configuration

The network stack components can be configured through various compile-time options:

| Component | Configuration Options | Description |
|-----------|----------------------|-------------|
| Network Interfaces | `CONFIG_GNRC_NETIF_IPV6_ADDRS_NUMOF` | Number of IPv6 addresses per interface |
| | `CONFIG_GNRC_NETIF_IPV6_GROUPS_NUMOF` | Number of multicast groups per interface |
| IPv6 NIB | `CONFIG_GNRC_IPV6_NIB_NUMOF` | Size of neighbor cache |
| | `CONFIG_GNRC_IPV6_NIB_OFFL_NUMOF` | Size of prefix list/route info |
| | `CONFIG_GNRC_IPV6_NIB_DEFAULT_ROUTER_NUMOF` | Maximum number of default routers |
| RPL | `CONFIG_GNRC_RPL_DEFAULT_MIN_HOP_RANK_INCREASE` | Minimum rank increase |
| | `CONFIG_GNRC_RPL_DEFAULT_DIO_INTERVAL_DOUBLINGS` | Trickle timer interval doublings |
| CoAP | `CONFIG_GCOAP_PDU_BUF_SIZE` | Size of buffer for CoAP PDUs |
| | `CONFIG_NANOCOAP_URI_MAX` | Maximum URI length |

Sources:
- [sys/include/net/gnrc/ipv6/nib/conf.h]() - NIB configuration
- [sys/include/net/gnrc/rpl.h:57-59]() - RPL configuration
- [sys/include/net/nanocoap.h:134-164]() - nanoCoAP configuration

## Network Stack Initialization

The network stack components are initialized in a specific order:

1. Network devices via `netdev` drivers
2. Network interfaces via `gnrc_netif_create()`
3. IPv6 stack and NIB via `gnrc_ipv6_nib_init()`
4. RPL routing (if used) via `gnrc_rpl_init()`
5. Application-layer protocols (CoAP, etc.)

Sources:
- [sys/net/gnrc/netif/gnrc_netif.c:64-104]() - Network interface creation
- [sys/net/gnrc/network_layer/ipv6/nib/nib.c:115-127]() - NIB initialization
- [sys/net/gnrc/routing/rpl/gnrc_rpl.c:81-104]() - RPL initialization

---

# Page: GNRC Architecture

# GNRC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.dep](Makefile.dep)
- [drivers/Kconfig](drivers/Kconfig)
- [drivers/Makefile.dep](drivers/Makefile.dep)
- [drivers/saul/init_devs/auto_init_saul_adc.c](drivers/saul/init_devs/auto_init_saul_adc.c)
- [drivers/saul/init_devs/auto_init_saul_gpio.c](drivers/saul/init_devs/auto_init_saul_gpio.c)
- [drivers/saul/init_devs/auto_init_saul_nrf_temperature.c](drivers/saul/init_devs/auto_init_saul_nrf_temperature.c)
- [drivers/saul/init_devs/init.c](drivers/saul/init_devs/init.c)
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
- [sys/include/net/gnrc.h](sys/include/net/gnrc.h)
- [sys/include/net/gnrc/icmpv6.h](sys/include/net/gnrc/icmpv6.h)
- [sys/include/net/gnrc/icmpv6/echo.h](sys/include/net/gnrc/icmpv6/echo.h)
- [sys/include/net/gnrc/ipv6/hdr.h](sys/include/net/gnrc/ipv6/hdr.h)
- [sys/include/net/gnrc/netapi.h](sys/include/net/gnrc/netapi.h)
- [sys/include/net/gnrc/netapi/notify.h](sys/include/net/gnrc/netapi/notify.h)
- [sys/include/net/gnrc/netreg.h](sys/include/net/gnrc/netreg.h)
- [sys/include/net/gnrc/nettype.h](sys/include/net/gnrc/nettype.h)
- [sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h](sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h)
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
- [sys/shell/Makefile.dep](sys/shell/Makefile.dep)
- [sys/shell/cmds/coreclk.c](sys/shell/cmds/coreclk.c)
- [sys/shell/cmds/iw.c](sys/shell/cmds/iw.c)
- [sys/shell/cmds/openthread.c](sys/shell/cmds/openthread.c)
- [sys/shell/cmds/udp.c](sys/shell/cmds/udp.c)
- [sys/shell/cmds/udp.doc.md](sys/shell/cmds/udp.doc.md)
- [sys/shell/cmds/vfs.c](sys/shell/cmds/vfs.c)
- [sys/ztimer64/ztimer64.c](sys/ztimer64/ztimer64.c)

</details>



## Purpose and Scope

This document describes the architectural design of GNRC (Generic Network Stack), RIOT's modular default IPv6/6LoWPAN network stack. It covers the core infrastructure components that enable GNRC's layered design:

- **Layered architecture** and thread-per-layer model
- **netapi** messaging system for inter-layer communication
- **netreg** protocol registry for packet demultiplexing
- **Packet buffer management** with zero-copy snip chains

For details on specific protocol implementations (IPv6, NIB, 6LoWPAN), see [Network Interface and IPv6 NIB](#4.2). For application-layer protocols built on GNRC, see [CoAP Implementation](#4.3).

Sources: [sys/include/net/gnrc.h:1-60]()

## Architectural Overview

GNRC implements a **thread-per-layer** architecture where each protocol layer runs in its own thread. Layers communicate via message passing using the kernel's IPC primitives, with the `gnrc_netapi` providing a unified interface and `gnrc_netreg` handling protocol demultiplexing.

### GNRC Layer Stack

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Threads"]
        SOCK["sock_udp / sock_tcp"]
    end
    
    subgraph "Transport Layer Threads"
        UDP["gnrc_udp Thread"]
        TCP["gnrc_tcp Thread"]
    end
    
    subgraph "Network Layer Thread"
        IPV6["gnrc_ipv6 Thread"]
        ICMPV6["gnrc_icmpv6 Handler"]
    end
    
    subgraph "Adaptation Layer Thread"
        SIXLOWPAN["gnrc_sixlowpan Thread"]
    end
    
    subgraph "Link Layer Thread"
        NETIF["gnrc_netif Thread"]
    end
    
    subgraph "Cross-Cutting Infrastructure"
        NETAPI["gnrc_netapi<br/>IPC Dispatch"]
        NETREG["gnrc_netreg<br/>Protocol Registry"]
        PKTBUF["gnrc_pktbuf<br/>Packet Buffer"]
    end
    
    APP --> SOCK
    SOCK --> UDP
    SOCK --> TCP
    
    UDP --> NETAPI
    TCP --> NETAPI
    NETAPI --> NETREG
    
    NETREG --> IPV6
    IPV6 --> ICMPV6
    IPV6 --> SIXLOWPAN
    SIXLOWPAN --> NETIF
    
    UDP -.uses.-> PKTBUF
    IPV6 -.uses.-> PKTBUF
    SIXLOWPAN -.uses.-> PKTBUF
    NETIF -.uses.-> PKTBUF
```

Sources: [sys/include/net/gnrc.h:39-60](), [sys/net/gnrc/Makefile:1-150]()

### Module Organization

GNRC modules are organized by layer in the directory structure:

| Layer | Directory | Key Modules |
|-------|-----------|-------------|
| **Application** | `sys/net/gnrc/application_layer/` | `gnrc_uhcpc` |
| **Transport** | `sys/net/gnrc/transport_layer/` | `gnrc_udp`, `gnrc_tcp` |
| **Network** | `sys/net/gnrc/network_layer/` | `gnrc_ipv6`, `gnrc_icmpv6`, `gnrc_ndp` |
| **Adaptation** | `sys/net/gnrc/network_layer/sixlowpan/` | `gnrc_sixlowpan`, `gnrc_sixlowpan_iphc` |
| **Link** | `sys/net/gnrc/netif/` | `gnrc_netif` |
| **Infrastructure** | `sys/net/gnrc/` | `gnrc_netapi`, `gnrc_netreg`, `gnrc_pktbuf` |

Sources: [sys/net/gnrc/Makefile:1-150]()

## Threading and Priority Model

GNRC implements a **priority-based scheduling model** where lower layers have higher thread priorities to minimize interrupt latency and reduce packet loss. Each layer thread follows an event loop pattern.

### Priority Hierarchy

```mermaid
graph TB
    subgraph "Priority Levels (High to Low)"
        direction TB
        NETIF_PRI["gnrc_netif<br/>Highest Priority<br/>(GNRC_NETIF_PRIO)"]
        SIXLO_PRI["gnrc_sixlowpan<br/>High Priority"]
        IPV6_PRI["gnrc_ipv6<br/>Medium Priority"]
        UDP_PRI["gnrc_udp<br/>Low Priority"]
        APP_PRI["Application<br/>Lowest Priority"]
    end
    
    NETIF_PRI --> SIXLO_PRI
    SIXLO_PRI --> IPV6_PRI
    IPV6_PRI --> UDP_PRI
    UDP_PRI --> APP_PRI
```

**Rationale**: Higher-priority lower layers can preempt upper layers to quickly process incoming packets from hardware, preventing buffer overflows in network devices.

Sources: [sys/include/net/gnrc.h:43-50](), [pkg/nimble/netif/nimble_netif.c:56-58]()

### Event Loop Pattern

Each GNRC layer thread implements a standard event loop:

1. **Initialize message queue** (size must be power of 2)
2. **Initialize module** (register with `gnrc_netreg`, set up state)
3. **Event loop**: Wait for messages via `msg_receive()` or `msg_try_receive()`
4. **Handle message** based on type (`GNRC_NETAPI_MSG_TYPE_*`)

Sources: [sys/include/net/gnrc.h:57-60]()

## netapi Communication System

The `gnrc_netapi` module provides a **unified IPC interface** for communication between GNRC layers. It abstracts the underlying message-passing mechanism and provides type-safe operations for sending packets and configuring protocol parameters.

### Message Types

```mermaid
graph LR
    subgraph "gnrc_netapi Message Types"
        SND["GNRC_NETAPI_MSG_TYPE_SND<br/>Send packet down stack"]
        RCV["GNRC_NETAPI_MSG_TYPE_RCV<br/>Receive packet up stack"]
        GET["GNRC_NETAPI_MSG_TYPE_GET<br/>Get configuration option"]
        SET["GNRC_NETAPI_MSG_TYPE_SET<br/>Set configuration option"]
        ACK["GNRC_NETAPI_MSG_TYPE_ACK<br/>Acknowledge get/set"]
    end
    
    GET --> ACK
    SET --> ACK
```

**Message Structure**:
- **msg_t.type**: One of `GNRC_NETAPI_MSG_TYPE_*`
- **msg_t.content.ptr**: Pointer to `gnrc_pktsnip_t` (for SND/RCV) or `gnrc_netapi_opt_t` (for GET/SET)

Sources: [sys/include/net/gnrc/netapi.h:1-80]()

### Core Functions

| Function | Purpose | Blocking |
|----------|---------|----------|
| `gnrc_netapi_send()` | Send packet down stack | No (try-send) |
| `gnrc_netapi_receive()` | Send packet up stack | No (try-send) |
| `gnrc_netapi_dispatch()` | Dispatch to all registered handlers | No |
| `gnrc_netapi_get()` | Get configuration option | Yes (synchronous) |
| `gnrc_netapi_set()` | Set configuration option | Yes (synchronous) |

**Dispatch Mechanism**: `gnrc_netapi_dispatch()` looks up all handlers registered with `gnrc_netreg` for a given protocol type and demux context, then sends the packet to each handler.

Sources: [sys/include/net/gnrc/netapi.h:80-200](), [sys/net/gnrc/netapi/gnrc_netapi.c:123-175]()

### Dispatch Variants

GNRC supports three dispatch mechanisms (selected at compile time):

```mermaid
graph TB
    DISPATCH["gnrc_netapi_dispatch()"]
    
    subgraph "Dispatch Types"
        DEFAULT["GNRC_NETREG_TYPE_DEFAULT<br/>msg_send() to PID"]
        MBOX["GNRC_NETREG_TYPE_MBOX<br/>mbox_put() to mailbox"]
        CB["GNRC_NETREG_TYPE_CB<br/>Direct function callback"]
    end
    
    DISPATCH --> DEFAULT
    DISPATCH --> MBOX
    DISPATCH --> CB
```

- **DEFAULT**: Standard IPC via `msg_send()` to thread PID
- **MBOX** (module `gnrc_netapi_mbox`): Centralized mailbox IPC
- **CB** (module `gnrc_netapi_callbacks`): Direct function callbacks without thread context switch

Sources: [sys/include/net/gnrc/netreg.h:38-75](), [sys/net/gnrc/netapi/gnrc_netapi.c:87-121]()

## netreg Protocol Registry

The `gnrc_netreg` module implements a **protocol registry** that maps protocol types and demultiplexing contexts to handlers (thread PIDs, mailboxes, or callbacks). It enables dynamic registration/unregistration and supports wildcard lookups.

### Registry Structure

```mermaid
graph TB
    subgraph "netreg Global Array"
        ARRAY["netreg[GNRC_NETTYPE_NUMOF]<br/>Indexed by gnrc_nettype_t"]
    end
    
    subgraph "Registry Entries per Protocol"
        IPV6_HEAD["netreg[GNRC_NETTYPE_IPV6]"]
        UDP_HEAD["netreg[GNRC_NETTYPE_UDP]"]
        ICMPV6_HEAD["netreg[GNRC_NETTYPE_ICMPV6]"]
    end
    
    subgraph "Entry Linked Lists"
        IPV6_ENTRY1["gnrc_netreg_entry_t<br/>demux_ctx=GNRC_NETREG_DEMUX_CTX_ALL<br/>target.pid=ipv6_thread_pid"]
        
        UDP_ENTRY1["gnrc_netreg_entry_t<br/>demux_ctx=5683 (CoAP port)<br/>target.pid=coap_thread_pid"]
        UDP_ENTRY2["gnrc_netreg_entry_t<br/>demux_ctx=1234<br/>target.pid=app_thread_pid"]
    end
    
    ARRAY --> IPV6_HEAD
    ARRAY --> UDP_HEAD
    ARRAY --> ICMPV6_HEAD
    
    IPV6_HEAD --> IPV6_ENTRY1
    UDP_HEAD --> UDP_ENTRY1
    UDP_ENTRY1 --> UDP_ENTRY2
```

**Key Fields**:
- **demux_ctx**: Demultiplexing context (e.g., UDP port, ICMP type, or `GNRC_NETREG_DEMUX_CTX_ALL`)
- **target**: Handler (PID, mailbox, or callback depending on type)
- **next**: Pointer to next entry in linked list

Sources: [sys/include/net/gnrc/netreg.h:75-150](), [sys/net/gnrc/netreg/gnrc_netreg.c:34-36]()

### Registration API

```mermaid
graph LR
    REG["gnrc_netreg_register()<br/>type, demux_ctx, entry"]
    UNREG["gnrc_netreg_unregister()<br/>type, entry"]
    LOOKUP["gnrc_netreg_lookup()<br/>type, demux_ctx<br/>→ entry list"]
    NUM["gnrc_netreg_num()<br/>type, demux_ctx<br/>→ count"]
    
    REG --> REGISTRY["netreg[] array"]
    UNREG --> REGISTRY
    LOOKUP --> REGISTRY
    NUM --> REGISTRY
```

**Demux Context Usage**:
- **Transport Layer**: Port numbers (e.g., UDP port 5683)
- **Network Layer**: Next header protocol number
- **ICMPv6**: ICMP type/code
- **Wildcard**: `GNRC_NETREG_DEMUX_CTX_ALL` matches all contexts

Sources: [sys/include/net/gnrc/netreg.h:150-300](), [sys/net/gnrc/netreg/gnrc_netreg.c:132-180]()

### Locking Mechanism

The registry uses a **shared/exclusive locking** scheme:

- **Shared locks** (readers): Multiple threads can look up registry entries simultaneously via `gnrc_netreg_acquire_shared()` / `gnrc_netreg_release_shared()`
- **Exclusive lock** (writers): Registration/unregistration acquires exclusive access via internal `_gnrc_netreg_acquire_exclusive()`

This allows high-concurrency reads (packet dispatch) while ensuring safe modifications.

Sources: [sys/net/gnrc/netreg/gnrc_netreg.c:37-130]()

## Packet Buffer Management

GNRC uses `gnrc_pktbuf` for **zero-copy packet handling** through a **snip chain** abstraction. Packets are represented as linked lists of `gnrc_pktsnip_t` structures, where each snip represents a protocol header or payload.

### Packet Snip Chain

```mermaid
graph LR
    subgraph "gnrc_pktsnip_t Chain (Outgoing Packet)"
        APP_DATA["gnrc_pktsnip_t<br/>type=GNRC_NETTYPE_UNDEF<br/>data='Hello'<br/>size=5"]
        
        UDP_HDR["gnrc_pktsnip_t<br/>type=GNRC_NETTYPE_UDP<br/>data=udp_hdr_t*<br/>size=8"]
        
        IPV6_HDR["gnrc_pktsnip_t<br/>type=GNRC_NETTYPE_IPV6<br/>data=ipv6_hdr_t*<br/>size=40"]
        
        NETIF_HDR["gnrc_pktsnip_t<br/>type=GNRC_NETTYPE_NETIF<br/>data=gnrc_netif_hdr_t*<br/>size=variable"]
    end
    
    NETIF_HDR -->|next| IPV6_HDR
    IPV6_HDR -->|next| UDP_HDR
    UDP_HDR -->|next| APP_DATA
```

**Key Properties**:
- **Head of chain**: Lowest layer (link layer header)
- **Tail of chain**: Highest layer (application payload)
- **Zero-copy**: Snips reference existing memory; layers prepend headers without copying payload

Sources: [sys/include/net/gnrc/pkt.h:1-100]() (referenced in multiple files)

### Buffer Implementations

GNRC supports two packet buffer implementations:

| Module | Allocation | Use Case |
|--------|------------|----------|
| `gnrc_pktbuf_static` | Static pre-allocated pool | Default, predictable memory usage |
| `gnrc_pktbuf_malloc` | Dynamic heap allocation | Testing, flexible memory |

**Selection**: If neither is explicitly chosen, `gnrc_pktbuf_static` is used by default.

Sources: [sys/net/gnrc/Makefile.dep:503-515](), [sys/Makefile.include:21-27]()

### Core Operations

```mermaid
graph TB
    ADD["gnrc_pktbuf_add()<br/>Prepend header snip"]
    MARK["gnrc_pktbuf_mark()<br/>Split existing snip"]
    HOLD["gnrc_pktbuf_hold()<br/>Increment refcount"]
    RELEASE["gnrc_pktbuf_release()<br/>Decrement refcount, free if 0"]
    REALLOC["gnrc_pktbuf_realloc_data()<br/>Resize snip data"]
    
    ADD --> PKTBUF["gnrc_pktbuf"]
    MARK --> PKTBUF
    HOLD --> PKTBUF
    RELEASE --> PKTBUF
    REALLOC --> PKTBUF
```

**Reference Counting**: Each snip has a reference count. When a packet is dispatched to multiple handlers, `gnrc_pktbuf_hold()` increments the count. Handlers call `gnrc_pktbuf_release()` when done; the snip is freed when count reaches zero.

Sources: [sys/net/gnrc/pktbuf/gnrc_pktbuf.c]() (referenced), [sys/include/net/gnrc/pkt.h]() (referenced)

## Protocol Type System

GNRC uses `gnrc_nettype_t` to identify protocols throughout the stack. Protocol types are defined as an enum and used consistently in netapi, netreg, and packet snips.

### Common Protocol Types

```mermaid
graph TB
    subgraph "gnrc_nettype_t Enum"
        NETIF["GNRC_NETTYPE_NETIF<br/>Link layer headers"]
        SIXLOWPAN["GNRC_NETTYPE_SIXLOWPAN<br/>6LoWPAN frames"]
        IPV6["GNRC_NETTYPE_IPV6<br/>IPv6 packets"]
        ICMPV6["GNRC_NETTYPE_ICMPV6<br/>ICMPv6 messages"]
        UDP["GNRC_NETTYPE_UDP<br/>UDP datagrams"]
        TCP["GNRC_NETTYPE_TCP<br/>TCP segments"]
    end
```

**Pseudomodules**: Each protocol type has a corresponding pseudomodule (e.g., `gnrc_nettype_ipv6`) that must be included to enable the type. This allows selective compilation of only needed protocols.

Sources: [sys/include/net/gnrc/nettype.h:1-155](), [makefiles/pseudomodules.inc.mk:139-189]()

### Type Conversion Utilities

GNRC provides conversion functions between protocol types and standard identifiers:

- `gnrc_nettype_from_ethertype()`: EtherType → `gnrc_nettype_t`
- `gnrc_nettype_to_ethertype()`: `gnrc_nettype_t` → EtherType  
- `gnrc_nettype_from_protnum()`: IP Protocol Number → `gnrc_nettype_t`
- `gnrc_nettype_to_protnum()`: `gnrc_nettype_t` → IP Protocol Number

Sources: [sys/include/net/gnrc/nettype.h:156-280]()

## Message Flow Examples

### Outgoing Packet Flow (Send)

```mermaid
sequenceDiagram
    participant App as Application Thread
    participant UDP as gnrc_udp Thread
    participant IPv6 as gnrc_ipv6 Thread
    participant 6LoWPAN as gnrc_sixlowpan Thread
    participant NetIF as gnrc_netif Thread
    
    App->>App: gnrc_pktbuf_add() payload
    App->>UDP: gnrc_netapi_send(GNRC_NETTYPE_UDP)
    
    UDP->>UDP: Add UDP header via gnrc_pktbuf_add()
    UDP->>IPv6: gnrc_netapi_send(GNRC_NETTYPE_IPV6)
    
    IPv6->>IPv6: Add IPv6 header via gnrc_pktbuf_add()
    IPv6->>6LoWPAN: gnrc_netapi_send(GNRC_NETTYPE_SIXLOWPAN)
    
    6LoWPAN->>6LoWPAN: Compress headers (IPHC)
    6LoWPAN->>NetIF: gnrc_netapi_send(netif_pid)
    
    NetIF->>NetIF: Add link layer header
    NetIF->>NetIF: Send to netdev driver
```

**Key Points**:
- Each layer prepends its header using `gnrc_pktbuf_add()`
- Messages use `gnrc_netapi_send()` which calls `msg_try_send()`
- Packet snip chain grows from tail (payload) to head (link header)

Sources: [sys/include/net/gnrc.h:57-90](), [sys/net/gnrc/netapi/gnrc_netapi.c:56-69]()

### Incoming Packet Flow (Receive)

```mermaid
sequenceDiagram
    participant NetIF as gnrc_netif Thread
    participant 6LoWPAN as gnrc_sixlowpan Thread
    participant IPv6 as gnrc_ipv6 Thread
    participant Netreg as gnrc_netreg
    participant UDP as gnrc_udp Thread
    participant App as Application Thread
    
    NetIF->>NetIF: netdev ISR → event
    NetIF->>NetIF: Parse link header
    NetIF->>NetIF: gnrc_pktbuf_add() for frame
    NetIF->>6LoWPAN: gnrc_netapi_receive(GNRC_NETTYPE_SIXLOWPAN)
    
    6LoWPAN->>6LoWPAN: Decompress IPHC headers
    6LoWPAN->>IPv6: gnrc_netapi_dispatch(GNRC_NETTYPE_IPV6)
    
    IPv6->>IPv6: Parse IPv6 header
    IPv6->>Netreg: gnrc_netreg_lookup(GNRC_NETTYPE_UDP, dst_port)
    Netreg-->>IPv6: udp_thread_pid
    IPv6->>UDP: gnrc_netapi_receive()
    
    UDP->>UDP: Parse UDP header
    UDP->>Netreg: gnrc_netreg_lookup(GNRC_NETTYPE_UDP, dst_port)
    Netreg-->>UDP: app_thread_pid
    UDP->>App: gnrc_netapi_receive()
    
    App->>App: Process payload
    App->>App: gnrc_pktbuf_release()
```

**Key Points**:
- Each layer strips its header using `gnrc_pktbuf_mark()` or similar
- `gnrc_netapi_dispatch()` uses `gnrc_netreg_lookup()` to find handlers
- Multiple handlers can receive the same packet (reference counting)
- Final handler releases packet with `gnrc_pktbuf_release()`

Sources: [sys/net/gnrc/netapi/gnrc_netapi.c:123-175](), [sys/net/gnrc/netreg/gnrc_netreg.c:180-250]()

## Initialization and Auto-Init

GNRC modules are initialized automatically through the `auto_init` system when the corresponding module is included.

### Auto-Init Sequence

```mermaid
graph TB
    BOOT["Boot / main()"]
    
    AUTO_INIT["auto_init()"]
    
    PKTBUF_INIT["auto_init_gnrc_pktbuf<br/>Priority: AUTO_INIT_PRIO_MOD_GNRC_PKTBUF"]
    
    SIXLOWPAN_INIT["auto_init_gnrc_sixlowpan<br/>Priority: AUTO_INIT_PRIO_MOD_GNRC_SIXLOWPAN"]
    
    IPV6_INIT["auto_init_gnrc_ipv6<br/>gnrc_ipv6_init()<br/>Priority: AUTO_INIT_PRIO_MOD_GNRC_IPV6"]
    
    UDP_INIT["auto_init_gnrc_udp<br/>gnrc_udp_init()<br/>Priority: AUTO_INIT_PRIO_MOD_GNRC_UDP"]
    
    NETIF_INIT["auto_init_gnrc_netif<br/>gnrc_netif_init_devs()<br/>Priority: AUTO_INIT_PRIO_MOD_GNRC_NETIF"]
    
    BOOT --> AUTO_INIT
    AUTO_INIT --> PKTBUF_INIT
    PKTBUF_INIT --> SIXLOWPAN_INIT
    SIXLOWPAN_INIT --> IPV6_INIT
    IPV6_INIT --> UDP_INIT
    UDP_INIT --> NETIF_INIT
```

**Initialization Priorities**: Lower-priority numbers initialize first. Packet buffer initializes before protocol layers, and network interfaces initialize last after all protocol threads are ready.

Sources: [sys/auto_init/auto_init.c:98-233](), [sys/Makefile.dep:130-133]()

### Module Dependencies

Module dependencies are declared in `Makefile.dep` files and automatically resolved by the build system:

```makefile
# From sys/net/gnrc/Makefile.dep
ifneq (,$(filter gnrc_ipv6,$(USEMODULE)))
  DEFAULT_MODULE += auto_init_gnrc_ipv6
  USEMODULE += inet_csum
  USEMODULE += ipv6_addr
  USEMODULE += gnrc_ipv6_hdr
  USEMODULE += gnrc_ipv6_nib
  USEMODULE += gnrc_netif
  USEMODULE += gnrc_netif_ipv6
  USEMODULE += gnrc_nettype_ipv6
endif
```

Sources: [sys/net/gnrc/Makefile.dep:374-383]()

## Integration with External Stacks

GNRC can integrate with external network stacks like NimBLE (BLE) by implementing the `gnrc_netif` interface.

### NimBLE Integration Example

```mermaid
graph TB
    subgraph "NimBLE (BLE Stack)"
        NIMBLE_HOST["NimBLE Host Thread"]
        L2CAP["L2CAP CoC<br/>(Connection-oriented Channel)"]
    end
    
    subgraph "nimble_netif Adapter"
        NETIF_OPS["gnrc_netif_ops_t<br/>init/send/recv"]
        NETDEV_DUMMY["netdev_t dummy<br/>(minimal impl)"]
    end
    
    subgraph "GNRC Stack"
        GNRC_NETIF["gnrc_netif Thread"]
        GNRC_IPV6["gnrc_ipv6"]
        GNRC_SIXLOWPAN["gnrc_sixlowpan"]
    end
    
    NIMBLE_HOST --> L2CAP
    L2CAP --> NETIF_OPS
    
    NETIF_OPS --> NETDEV_DUMMY
    NETDEV_DUMMY --> GNRC_NETIF
    
    GNRC_NETIF --> GNRC_SIXLOWPAN
    GNRC_SIXLOWPAN --> GNRC_IPV6
```

The `nimble_netif` module creates a `gnrc_netif` instance backed by a minimal `netdev_t` implementation. Received BLE packets are passed directly to GNRC via `gnrc_netapi_dispatch()` from the NimBLE thread, while outgoing packets are sent from the `gnrc_netif` thread through BLE L2CAP channels.

Sources: [pkg/nimble/netif/nimble_netif.c:88-199](), [pkg/nimble/netif/include/nimble_netif.h:1-78]()

---

**Summary**: GNRC's architecture achieves modularity and composability through three key abstractions: (1) `gnrc_netapi` provides a uniform IPC interface between layers, (2) `gnrc_netreg` enables dynamic protocol demultiplexing, and (3) `gnrc_pktbuf` manages zero-copy packet buffers. This design allows GNRC to support diverse network configurations (IPv6, 6LoWPAN, BLE/IPSP) while maintaining clean separation between protocol implementations.

---

# Page: Network Interface and IPv6 NIB

# Network Interface and IPv6 NIB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sys/include/net/gnrc/ipv6/nib.h](sys/include/net/gnrc/ipv6/nib.h)
- [sys/include/net/gnrc/ipv6/nib/abr.h](sys/include/net/gnrc/ipv6/nib/abr.h)
- [sys/include/net/gnrc/ipv6/nib/conf.h](sys/include/net/gnrc/ipv6/nib/conf.h)
- [sys/include/net/gnrc/ipv6/nib/ft.h](sys/include/net/gnrc/ipv6/nib/ft.h)
- [sys/include/net/gnrc/ipv6/nib/nc.h](sys/include/net/gnrc/ipv6/nib/nc.h)
- [sys/include/net/gnrc/ipv6/nib/pl.h](sys/include/net/gnrc/ipv6/nib/pl.h)
- [sys/include/net/gnrc/lorawan/region.h](sys/include/net/gnrc/lorawan/region.h)
- [sys/include/net/gnrc/netif.h](sys/include/net/gnrc/netif.h)
- [sys/include/net/gnrc/netif/conf.h](sys/include/net/gnrc/netif/conf.h)
- [sys/include/net/gnrc/netif/internal.h](sys/include/net/gnrc/netif/internal.h)
- [sys/include/net/gnrc/netif/ipv6.h](sys/include/net/gnrc/netif/ipv6.h)
- [sys/include/net/gnrc/netif/lorawan.h](sys/include/net/gnrc/netif/lorawan.h)
- [sys/include/net/gnrc/sixlowpan/ctx.h](sys/include/net/gnrc/sixlowpan/ctx.h)
- [sys/net/gnrc/netif/Kconfig](sys/net/gnrc/netif/Kconfig)
- [sys/net/gnrc/netif/gnrc_netif.c](sys/net/gnrc/netif/gnrc_netif.c)
- [sys/net/gnrc/netif/gnrc_netif_device_type.c](sys/net/gnrc/netif/gnrc_netif_device_type.c)
- [sys/net/gnrc/netif/pktq/Kconfig](sys/net/gnrc/netif/pktq/Kconfig)
- [sys/net/gnrc/network_layer/ipv6/nib/Kconfig](sys/net/gnrc/network_layer/ipv6/nib/Kconfig)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c](sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.h](sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.h)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.c](sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.c)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.h](sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.h)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c](sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.h](sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.h)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c](sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h](sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c](sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.h](sys/net/gnrc/network_layer/ipv6/nib/_nib-router.h)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c](sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c)
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.h](sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.h)
- [sys/net/gnrc/network_layer/ipv6/nib/nib.c](sys/net/gnrc/network_layer/ipv6/nib/nib.c)
- [sys/net/gnrc/network_layer/ipv6/nib/nib_abr.c](sys/net/gnrc/network_layer/ipv6/nib/nib_abr.c)
- [sys/net/gnrc/network_layer/ipv6/nib/nib_ft.c](sys/net/gnrc/network_layer/ipv6/nib/nib_ft.c)
- [sys/net/gnrc/network_layer/ipv6/nib/nib_nc.c](sys/net/gnrc/network_layer/ipv6/nib/nib_nc.c)
- [sys/net/gnrc/network_layer/ipv6/nib/nib_pl.c](sys/net/gnrc/network_layer/ipv6/nib/nib_pl.c)
- [tests/unittests/tests-gnrc_ipv6_nib/Makefile](tests/unittests/tests-gnrc_ipv6_nib/Makefile)
- [tests/unittests/tests-gnrc_ipv6_nib/Makefile.include](tests/unittests/tests-gnrc_ipv6_nib/Makefile.include)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-abr.c](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-abr.c)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-ft.c](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-ft.c)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-internal.c](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-internal.c)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-nc.c](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-nc.c)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-pl.c](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib-pl.c)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib.c](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib.c)
- [tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib.h](tests/unittests/tests-gnrc_ipv6_nib/tests-gnrc_ipv6_nib.h)

</details>



This document describes RIOT's network interface management (`gnrc_netif`) and IPv6 Neighbor Information Base (NIB), which together provide comprehensive IPv6 network interface functionality including address management, neighbor discovery, routing, and 6LoWPAN features.

For information about the broader GNRC network stack architecture, see [GNRC Architecture](#4.1). For CoAP-level networking, see [CoAP Implementation](#4.3).

## Purpose and Scope

The network interface layer (`gnrc_netif`) provides a unified abstraction over physical network devices, managing link-layer addresses, IPv6 addresses, and multicast group memberships. The IPv6 NIB maintains neighbor relationships, routing information, and prefix lists according to RFC 4861 (Neighbor Discovery) and RFC 6775 (6LoWPAN Neighbor Discovery).

Together, these components handle:
- IPv6 address assignment and autoconfiguration (SLAAC)
- Neighbor discovery and reachability tracking
- Default router selection and prefix management
- 6LoWPAN-specific neighbor registration and context management
- Router advertisement generation (when configured as router)

## System Architecture

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Network Interface Layer"
        NETIF["gnrc_netif_t<br/>Interface Instance"]
        NETIF_OPS["gnrc_netif_ops_t<br/>Operations"]
        NETIF_IPV6["gnrc_netif_ipv6_t<br/>IPv6 State"]
    end
    
    subgraph "IPv6 NIB"
        NIB_API["NIB Public API<br/>gnrc_ipv6_nib_*"]
        NIB_CORE["NIB Core<br/>_nib_onl_entry_t<br/>_nib_offl_entry_t<br/>_nib_dr_entry_t"]
        NIB_NC["Neighbor Cache"]
        NIB_DRL["Default Router List"]
        NIB_PL["Prefix List"]
        NIB_FT["Forwarding Table"]
    end
    
    subgraph "NDP and ARSM"
        ARSM["Address Resolution<br/>State Machine"]
        NDP_NS["NS/NA Handling"]
        NDP_RS["RS/RA Handling"]
    end
    
    subgraph "6LoWPAN Extensions"
        SIXLN["6LN Features<br/>Address Registration"]
        SIXLR["6LR Features<br/>Registration Proxy"]
        SIXLBR["6LBR Features<br/>Context Distribution"]
    end
    
    subgraph "Hardware Abstraction"
        NETDEV["netdev_t<br/>Device Driver"]
    end
    
    APP --> NETIF
    APP --> NIB_API
    
    NETIF --> NETIF_OPS
    NETIF --> NETIF_IPV6
    NETIF_IPV6 --> NIB_API
    
    NIB_API --> NIB_CORE
    NIB_CORE --> NIB_NC
    NIB_CORE --> NIB_DRL
    NIB_CORE --> NIB_PL
    NIB_CORE --> NIB_FT
    
    NIB_CORE --> ARSM
    ARSM --> NDP_NS
    ARSM --> NDP_RS
    
    NIB_CORE -.6LoWPAN.-> SIXLN
    SIXLN --> SIXLR
    SIXLR --> SIXLBR
    
    NETIF_OPS --> NETDEV
```

Sources: [sys/include/net/gnrc/netif.h:1-221](), [sys/include/net/gnrc/ipv6/nib.h:1-42](), [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h:1-259]()

## Network Interface Management

### Interface Structure and Threading

Each network interface is represented by `gnrc_netif_t` and runs in its own thread to handle device events and network messages.

```mermaid
graph LR
    subgraph "gnrc_netif_t Structure"
        BASE["netif_t netif<br/>Base interface"]
        OPS["gnrc_netif_ops_t *ops"]
        DEV["netdev_t *dev"]
        MUTEX["rmutex_t mutex"]
        IPV6["gnrc_netif_ipv6_t ipv6"]
        FLAGS["uint32_t flags"]
        EVQ["event_queue_t evq[]"]
        L2["uint8_t l2addr[]<br/>uint8_t l2addr_len"]
        PID["kernel_pid_t pid"]
    end
    
    subgraph "gnrc_netif_ipv6_t"
        ADDRS["ipv6_addr_t addrs[]"]
        ADDR_FLAGS["uint8_t addrs_flags[]"]
        GROUPS["ipv6_addr_t groups[]"]
        MTU["uint16_t mtu"]
        RETRANS["uint32_t retrans_time"]
        REACH["uint32_t reach_time"]
    end
    
    IPV6 --> ADDRS
    IPV6 --> ADDR_FLAGS
    IPV6 --> GROUPS
    IPV6 --> MTU
    IPV6 --> RETRANS
    IPV6 --> REACH
```

Sources: [sys/include/net/gnrc/netif.h:132-221](), [sys/include/net/gnrc/netif/ipv6.h:1-100]()

### Interface Creation and Initialization

Interfaces are created with `gnrc_netif_create()` which spawns a dedicated thread:

**Key Functions:**
- `gnrc_netif_create()` - Creates interface thread [sys/net/gnrc/netif/gnrc_netif.c:64-104]()
- `_gnrc_netif_thread()` - Main event loop for interface thread [sys/net/gnrc/netif/gnrc_netif.c:55-56]()
- `gnrc_ipv6_nib_init_iface()` - Initializes NIB state for interface [sys/net/gnrc/network_layer/ipv6/nib/nib.c:288-304]()
- `gnrc_ipv6_nib_iface_up()` - Brings interface up, joins multicast groups, configures addresses [sys/net/gnrc/network_layer/ipv6/nib/nib.c:219-250]()

### IPv6 Address Management

The interface maintains up to `CONFIG_GNRC_NETIF_IPV6_ADDRS_NUMOF` (default: 2) unicast/anycast addresses and `GNRC_NETIF_IPV6_GROUPS_NUMOF` multicast groups.

**Address Operations:**

```mermaid
graph TD
    ADD_REQ["gnrc_netif_ipv6_addr_add()"]
    ADD_INT["gnrc_netif_ipv6_addr_add_internal()"]
    FIND_SLOT["Find free slot in<br/>netif->ipv6.addrs[]"]
    JOIN_SOL["Join solicited-nodes<br/>multicast group"]
    SET_FLAGS["Set address flags<br/>TENTATIVE or VALID"]
    DAD["Trigger DAD if TENTATIVE<br/>GNRC_IPV6_NIB_DAD"]
    PL_ADD["Add to prefix list<br/>gnrc_ipv6_nib_pl_set()"]
    
    ADD_REQ --> ADD_INT
    ADD_INT --> FIND_SLOT
    FIND_SLOT --> JOIN_SOL
    JOIN_SOL --> SET_FLAGS
    SET_FLAGS --> DAD
    SET_FLAGS --> PL_ADD
```

Sources: [sys/net/gnrc/netif/gnrc_netif.c:624-715](), [sys/include/net/gnrc/netif/internal.h:97-99]()

**Address State Machine:**

Addresses have flags indicating their state:
- `GNRC_NETIF_IPV6_ADDRS_FLAGS_STATE_TENTATIVE` - Undergoing Duplicate Address Detection
- `GNRC_NETIF_IPV6_ADDRS_FLAGS_STATE_DEPRECATED` - Valid but not preferred
- `GNRC_NETIF_IPV6_ADDRS_FLAGS_STATE_VALID` - Fully usable

Sources: [sys/include/net/gnrc/netif/ipv6.h:1-150]()

### Multicast Group Management

**Key Functions:**
- `gnrc_netif_ipv6_group_join_internal()` - Joins IPv6 multicast group [sys/net/gnrc/netif/gnrc_netif.c:843-890]()
- `gnrc_netif_ipv6_group_leave_internal()` - Leaves multicast group [sys/net/gnrc/netif/gnrc_netif.c:892-951]()
- `gnrc_netif_ipv6_group_to_l2_group()` - Maps IPv6 multicast to L2 address [sys/net/gnrc/netif/ipv6.c:1-100]()

The interface automatically joins:
- All-nodes multicast address (`ff02::1`)
- Solicited-nodes addresses for each configured unicast address
- All-routers (`ff02::2`) if configured as router

Sources: [sys/net/gnrc/network_layer/ipv6/nib/nib.c:228-234](), [sys/net/gnrc/netif/gnrc_netif.c:843-951]()

## IPv6 Neighbor Information Base

### NIB Components and Entry Types

The NIB maintains several logical tables using two main entry structures:

```mermaid
graph TB
    subgraph "On-Link Entries (_nib_onl_entry_t)"
        ONL_IPV6["ipv6_addr_t ipv6"]
        ONL_L2["uint8_t l2addr[]<br/>uint8_t l2addr_len"]
        ONL_INFO["uint16_t info<br/>(NUD state, AR state, iface)"]
        ONL_MODE["uint8_t mode<br/>(_NC | _DRL | _DST)"]
        ONL_TIMERS["evtimer_msg_event_t<br/>nud_timeout, snd_na"]
    end
    
    subgraph "Off-Link Entries (_nib_offl_entry_t)"
        OFFL_NEXT["_nib_onl_entry_t *next_hop"]
        OFFL_PFX["ipv6_addr_t pfx<br/>uint8_t pfx_len"]
        OFFL_MODE["uint8_t mode<br/>(_PL | _FT | _DC)"]
        OFFL_FLAGS["uint16_t flags<br/>(_PFX_ON_LINK | _PFX_SLAAC)"]
        OFFL_VALID["uint32_t valid_until<br/>uint32_t pref_until"]
        OFFL_TIMERS["evtimer_msg_event_t<br/>pfx_timeout, route_timeout"]
    end
    
    subgraph "Default Router Entry (_nib_dr_entry_t)"
        DR_NEXT["_nib_onl_entry_t *next_hop"]
        DR_TIMER["evtimer_msg_event_t<br/>rtr_timeout"]
    end
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h:94-224]()

### NIB Entry Modes

The `mode` field indicates which "views" an entry belongs to:

| Mode Flag | Meaning | Entry Type |
|-----------|---------|------------|
| `_EMPTY` | Unused entry | - |
| `_NC` | Neighbor Cache entry | On-link |
| `_DC` | Destination Cache entry | Off-link |
| `_PL` | Prefix List entry | Off-link |
| `_DRL` | Default Router List entry | On-link |
| `_FT` | Forwarding Table entry | Off-link |
| `_DAD` | Duplicate Address Detection | On-link |
| `_DST` | Referenced by off-link entry | On-link |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h:50-64]()

### Neighbor Cache (NC)

The Neighbor Cache tracks on-link neighbors with their link-layer addresses and reachability state.

**NUD (Neighbor Unreachability Detection) States:**

```mermaid
stateDiagram-v2
    [*] --> INCOMPLETE: Initial NS sent
    INCOMPLETE --> REACHABLE: NA received
    INCOMPLETE --> UNREACHABLE: Max retrans
    REACHABLE --> STALE: Timeout
    STALE --> DELAY: Traffic sent
    DELAY --> PROBE: Timeout
    PROBE --> REACHABLE: NA received
    PROBE --> UNREACHABLE: Max retrans
    UNREACHABLE --> PROBE: Traffic sent
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:1-500](), [sys/include/net/gnrc/ipv6/nib/nc.h:1-300]()

**Neighbor Cache Operations:**

| Function | Purpose |
|----------|---------|
| `_nib_nc_add()` | Add neighbor to cache [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:178-205]() |
| `_nib_nc_set_reachable()` | Mark neighbor as REACHABLE [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:243-264]() |
| `_nib_nc_remove()` | Remove neighbor from cache [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:266-286]() |
| `gnrc_ipv6_nib_nc_get_next()` | Iterate neighbor cache [sys/net/gnrc/network_layer/ipv6/nib/nib_nc.c:1-200]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:178-331](), [sys/net/gnrc/network_layer/ipv6/nib/nib_nc.c:1-200]()

### Default Router List (DRL)

The DRL maintains routers from which Router Advertisements have been received, with router lifetime tracking.

**Router Selection Algorithm:**

```mermaid
graph TD
    START["Get default router<br/>_nib_drl_get_dr()"]
    CHECK_PRIME["_prime_def_router != NULL<br/>and reachable?"]
    RETURN_PRIME["Return _prime_def_router"]
    SEARCH["Search for reachable router<br/>_nib_drl_iter()"]
    FOUND["Found reachable?"]
    SELECT["Select as _prime_def_router"]
    WRAP["Wrap to first router<br/>or select next"]
    
    START --> CHECK_PRIME
    CHECK_PRIME -->|Yes| RETURN_PRIME
    CHECK_PRIME -->|No| SEARCH
    SEARCH --> FOUND
    FOUND -->|Yes| SELECT
    FOUND -->|No| WRAP
    SELECT --> RETURN_PRIME
    WRAP --> RETURN_PRIME
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:430-464]()

**DRL Operations:**

| Function | Purpose |
|----------|---------|
| `_nib_drl_add()` | Add router to list [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:333-367]() |
| `_nib_drl_get_dr()` | Select default router [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:430-464]() |
| `_nib_drl_remove()` | Remove router [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:369-394]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:333-476]()

### Prefix List (PL)

The Prefix List stores on-link prefixes learned from Router Advertisements or configured manually.

**Prefix Flags:**
- `_PFX_ON_LINK` - Prefix is on-link (L-flag in PIO)
- `_PFX_SLAAC` - Prefix can be used for SLAAC (A-flag in PIO)

**Prefix Operations:**

| Function | Purpose |
|----------|---------|
| `gnrc_ipv6_nib_pl_set()` | Add/update prefix [sys/net/gnrc/network_layer/ipv6/nib/nib_pl.c:29-100]() |
| `gnrc_ipv6_nib_pl_del()` | Remove prefix [sys/net/gnrc/network_layer/ipv6/nib/nib_pl.c:102-120]() |
| `gnrc_ipv6_nib_pl_iter()` | Iterate prefix list [sys/net/gnrc/network_layer/ipv6/nib/nib_pl.c:122-150]() |
| `_nib_pl_add()` | Internal prefix add [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:700-750]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/nib_pl.c:1-200](), [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:700-800]()

### Forwarding Table (FT)

The Forwarding Table stores off-link routes, typically learned from Router Advertisements' Route Information Options (RIO).

**Route Lookup Process:**

```mermaid
graph TD
    LOOKUP["_nib_get_route(dst)"]
    CHECK_ONLINK["_on_link(dst)?"]
    RETURN_ONLINK["Return on-link,<br/>next_hop = dst"]
    SEARCH_FT["Search off-link entries<br/>best prefix match"]
    FOUND_FT["Found route?"]
    RETURN_FT["Return route with next_hop"]
    CHECK_DEFAULT["Has default router?"]
    RETURN_DEFAULT["Return default route"]
    ERROR["Return -ENETUNREACH"]
    
    LOOKUP --> CHECK_ONLINK
    CHECK_ONLINK -->|Yes| RETURN_ONLINK
    CHECK_ONLINK -->|No| SEARCH_FT
    SEARCH_FT --> FOUND_FT
    FOUND_FT -->|Yes| RETURN_FT
    FOUND_FT -->|No| CHECK_DEFAULT
    CHECK_DEFAULT -->|Yes| RETURN_DEFAULT
    CHECK_DEFAULT -->|No| ERROR
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:850-950](), [sys/net/gnrc/network_layer/ipv6/nib/nib.c:306-328]()

**FT Operations:**

| Function | Purpose |
|----------|---------|
| `gnrc_ipv6_nib_ft_add()` | Add route [sys/net/gnrc/network_layer/ipv6/nib/nib_ft.c:37-100]() |
| `gnrc_ipv6_nib_ft_del()` | Delete route [sys/net/gnrc/network_layer/ipv6/nib/nib_ft.c:102-130]() |
| `gnrc_ipv6_nib_ft_get()` | Get route for destination [sys/net/gnrc/network_layer/ipv6/nib/nib_ft.c:25-35]() |
| `_nib_get_route()` | Internal route lookup [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:850-950]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/nib_ft.c:1-150]()

## Address Resolution and NDP

### Address Resolution State Machine (ARSM)

When packets need to be sent to an on-link neighbor, the ARSM manages the neighbor discovery process.

**Resolution Flow:**

```mermaid
sequenceDiagram
    participant App
    participant NIB
    participant ARSM
    participant NDP
    participant Neighbor
    
    App->>NIB: gnrc_ipv6_nib_get_next_hop_l2addr()
    NIB->>NIB: _nib_onl_nc_get(dst)
    NIB->>ARSM: _resolve_addr()
    
    alt NCE exists and REACHABLE
        ARSM->>App: Return L2 address
    else NCE doesn't exist or not REACHABLE
        ARSM->>NIB: _nib_nc_add(INCOMPLETE)
        ARSM->>NDP: _snd_ns(multicast)
        ARSM->>ARSM: Queue packet
        ARSM->>App: Return -EHOSTUNREACH
        
        Note over ARSM: Wait for NA...
        
        Neighbor->>NDP: Neighbor Advertisement
        NDP->>ARSM: _handle_tl2ao()
        ARSM->>NIB: _nib_nc_set_reachable()
        ARSM->>ARSM: Dequeue and send packets
    end
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/nib.c:342-450](), [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:1-300]()

**Neighbor Solicitation/Advertisement Handling:**

| Function | Purpose |
|----------|---------|
| `_snd_ns()` | Send Neighbor Solicitation [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:37-66]() |
| `_handle_nbr_sol()` | Process received NS [sys/net/gnrc/network_layer/ipv6/nib/nib.c:87-89]() |
| `_handle_nbr_adv()` | Process received NA [sys/net/gnrc/network_layer/ipv6/nib/nib.c:89-91]() |
| `_handle_sl2ao()` | Process Source Link-Layer Address Option [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:93-164]() |
| `_snd_uc_ns()` | Send unicast NS (probing) [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:68-91]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:37-500]()

### Packet Queueing During Resolution

When `CONFIG_GNRC_IPV6_NIB_QUEUE_PKT` is enabled, packets awaiting address resolution are queued:

**Queue Management:**

```mermaid
graph LR
    PKT1["Packet 1"]
    PKT2["Packet 2"]
    PKT3["Packet 3"]
    NCE["_nib_onl_entry_t"]
    QUEUE["gnrc_pktqueue_t *pktqueue"]
    
    PKT1 --> QUEUE
    PKT2 --> QUEUE
    PKT3 --> QUEUE
    NCE --> QUEUE
```

- Maximum `CONFIG_GNRC_IPV6_NIB_NBR_QUEUE_CAP` (default: 16) packets per neighbor
- When queue full, oldest packet is replaced (FIFO)
- Packets dequeued and sent when NA received

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:1-100](), [sys/include/net/gnrc/ipv6/nib/conf.h:305-314]()

## Router Functionality

### Router Solicitation and Advertisement

When configured with `CONFIG_GNRC_IPV6_NIB_ROUTER=1`, the interface can send Router Advertisements.

**Router Advertisement Generation:**

```mermaid
graph TD
    TRIGGER["Trigger RA"]
    UNSOL["Unsolicited<br/>(periodic)"]
    SOL["Solicited<br/>(RS received)"]
    
    BUILD_RA["_snd_ra()"]
    ADD_PIO["Add PIOs for<br/>prefix list entries"]
    ADD_RIO["Add RIOs for<br/>off-link routes"]
    ADD_MTU["Add MTU option"]
    ADD_6LO["Add 6LoWPAN options<br/>(ABRO, 6CO)"]
    SEND["gnrc_ndp_rtr_adv_send()"]
    
    TRIGGER --> UNSOL
    TRIGGER --> SOL
    UNSOL --> BUILD_RA
    SOL --> BUILD_RA
    
    BUILD_RA --> ADD_PIO
    ADD_PIO --> ADD_RIO
    ADD_RIO --> ADD_MTU
    ADD_MTU --> ADD_6LO
    ADD_6LO --> SEND
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:38-250]()

**RA Options Construction:**

| Function | Purpose |
|----------|---------|
| `_snd_ra()` | Build and send Router Advertisement [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:38-250]() |
| `_offl_to_pio()` | Convert prefix to PIO [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:103-144]() |
| `_add_rio()` | Add Route Information Options [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:180-250]() |
| `_handle_snd_mc_ra()` | Handle periodic RA event [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:53-85]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:1-400]()

### Router Solicitation Handling

Routers respond to RS messages:

```mermaid
sequenceDiagram
    participant Host
    participant Router
    participant NIB
    
    Host->>Router: Router Solicitation
    Router->>NIB: _handle_rtr_sol()
    NIB->>NIB: Validate RS (HL=255, etc)
    NIB->>NIB: Process SL2AO if present
    
    alt Unicast RS (source != ::)
        NIB->>NIB: Schedule unicast RA<br/>GNRC_IPV6_NIB_REPLY_RS
    else Multicast RS
        NIB->>NIB: Schedule/send multicast RA<br/>with rate limiting
    end
    
    Note over NIB: After delay...
    NIB->>Host: Router Advertisement
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-router.c:1-400](), [sys/net/gnrc/network_layer/ipv6/nib/nib.c:613-713]()

## SLAAC (Stateless Address Autoconfiguration)

When `CONFIG_GNRC_IPV6_NIB_SLAAC=1`, the node automatically configures addresses from received PIOs.

**SLAAC Process:**

```mermaid
graph TD
    RA_RX["Router Advertisement<br/>with PIO (A=1)"]
    CHECK_PFX["Valid prefix?<br/>Not link-local,<br/>multicast, etc."]
    HAVE_ADDR["Already have address<br/>in this prefix?"]
    GEN_IID["Generate IID from<br/>interface identifier"]
    BUILD_ADDR["Combine prefix + IID"]
    ADD_ADDR["gnrc_netif_ipv6_addr_add_internal()<br/>state=TENTATIVE"]
    DAD["Trigger DAD<br/>GNRC_IPV6_NIB_DAD"]
    VALID["Mark VALID on<br/>DAD success"]
    
    RA_RX --> CHECK_PFX
    CHECK_PFX -->|Valid| HAVE_ADDR
    CHECK_PFX -->|Invalid| END[Ignore]
    HAVE_ADDR -->|No| GEN_IID
    HAVE_ADDR -->|Yes| END
    GEN_IID --> BUILD_ADDR
    BUILD_ADDR --> ADD_ADDR
    ADD_ADDR --> DAD
    DAD --> VALID
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c:33-100](), [sys/net/gnrc/network_layer/ipv6/nib/nib.c:598-603]()

**SLAAC Functions:**

| Function | Purpose |
|----------|---------|
| `_auto_configure_addr()` | Configure address from prefix [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c:33-70]() |
| `_handle_pio()` | Process Prefix Information Option [sys/net/gnrc/network_layer/ipv6/nib/nib.c:598-603]() |
| `_handle_dad()` | Handle DAD completion [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c:100-150]() |
| `_handle_valid_addr()` | Mark address valid [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c:150-200]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-slaac.c:1-250]()

## 6LoWPAN Features

### Node Types and Modes

RIOT supports three 6LoWPAN node types:

| Type | Flag | Description |
|------|------|-------------|
| 6LN | `GNRC_NETIF_FLAGS_6LN` | 6LoWPAN Node - registers addresses with router |
| 6LR | `CONFIG_GNRC_IPV6_NIB_6LR=1` | 6LoWPAN Router - proxies registrations |
| 6LBR | `CONFIG_GNRC_IPV6_NIB_6LBR=1` | 6LoWPAN Border Router - manages contexts |

Sources: [sys/include/net/gnrc/netif/internal.h:382-429](), [sys/include/net/gnrc/ipv6/nib/conf.h:89-145]()

### 6LN: Address Registration

6LoWPAN nodes register their addresses with routers using Address Registration Option (ARO) in NS/NA.

**Address Registration Flow:**

```mermaid
sequenceDiagram
    participant Node
    participant NIB
    participant Router
    
    Node->>NIB: gnrc_ipv6_nib_iface_up()
    NIB->>NIB: _auto_configure_addr()
    NIB->>Node: Add tentative address
    
    NIB->>Router: NS with ARO<br/>(EUI-64, lifetime)
    
    alt Registration Success
        Router->>NIB: NA with ARO<br/>(status=0)
        NIB->>NIB: _handle_aro(status=0)
        NIB->>NIB: Mark address VALID
        NIB->>NIB: Schedule re-registration
    else Registration Failed
        Router->>NIB: NA with ARO<br/>(status!=0)
        NIB->>NIB: _handle_aro(status!=0)
        NIB->>NIB: Remove address or retry
    end
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c:103-200](), [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:37-66]()

**ARO Handling:**

| Function | Purpose |
|----------|---------|
| `_handle_aro()` | Process ARO in NA [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c:103-180]() |
| `_handle_rereg_address()` | Re-register before timeout [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c:200-250]() |
| `_snd_ns()` with ARO | Send NS with ARO [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:42-66]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c:1-300]()

### 6LR: Registration Proxy

6LoWPAN routers maintain a registration table for downstream nodes.

**Registration Handling:**

```mermaid
graph TD
    NS_RX["NS with ARO received"]
    VALIDATE["Validate ARO<br/>Check EUI-64"]
    CHECK_DUP["Check for duplicate<br/>address (DAD)"]
    TENTATIVE["Create NCE<br/>AR_STATE_TENTATIVE"]
    WAIT_DAD["Wait for DAD result"]
    
    SUCCESS["Send NA<br/>ARO status=0"]
    REGISTERED["Set AR_STATE_REGISTERED<br/>Start registration timer"]
    
    DUPLICATE["Send NA<br/>ARO status=1 (duplicate)"]
    
    NS_RX --> VALIDATE
    VALIDATE --> CHECK_DUP
    CHECK_DUP -->|No duplicate| TENTATIVE
    CHECK_DUP -->|Duplicate| DUPLICATE
    TENTATIVE --> WAIT_DAD
    WAIT_DAD --> SUCCESS
    SUCCESS --> REGISTERED
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.c:1-300](), [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c:124-136]()

**6LR Functions:**

| Function | Purpose |
|----------|---------|
| `_handle_aro_6lr()` | Process ARO in NS (router side) [sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.c:50-150]() |
| `_reg_addr_upstream()` | Proxy registration upstream [sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.c:150-250]() |
| `_nib_nc_remove()` with 6LR | Clean up registrations [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:266-286]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-6lr.c:1-300]()

### 6LBR: Context and Prefix Distribution

Border routers distribute 6LoWPAN compression contexts and prefixes using ABRO (Authoritative Border Router Option).

**Context Distribution:**

```mermaid
graph LR
    subgraph "Border Router"
        ABR["_nib_abr_entry_t"]
        ADDR["ipv6_addr_t addr"]
        VERSION["uint32_t version"]
        PFXS["Bitfield pfxs[]"]
        CTXS["Bitfield ctxs[]"]
    end
    
    subgraph "Router Advertisement"
        ABRO["ABRO<br/>(version, lifetime)"]
        PIO["PIOs<br/>(prefixes)"]
        SIXCO["6CO<br/>(contexts)"]
    end
    
    ABR --> ADDR
    ABR --> VERSION
    ABR --> PFXS
    ABR --> CTXS
    
    ABR -.generates.-> ABRO
    PFXS -.generates.-> PIO
    CTXS -.generates.-> SIXCO
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h:230-247](), [sys/net/gnrc/network_layer/ipv6/nib/nib.c:727-803]()

**ABR Operations:**

| Function | Purpose |
|----------|---------|
| `_handle_abro()` | Process ABRO in RA [sys/net/gnrc/network_layer/ipv6/nib/nib.c:792-803]() |
| `_nib_abr_add()` | Add/update ABR entry [sys/net/gnrc/network_layer/ipv6/nib/_nib-6ln.c:1-100]() |
| `_nib_abr_iter()` | Iterate ABR entries [sys/net/gnrc/network_layer/ipv6/nib/nib_abr.c:1-100]() |

Sources: [sys/net/gnrc/network_layer/ipv6/nib/nib.c:766-811](), [sys/net/gnrc/network_layer/ipv6/nib/nib_abr.c:1-100]()

## Timer Events and Event Processing

The NIB uses a centralized event timer (`evtimer_msg_t _nib_evtimer`) to manage all time-based actions.

**Event Types:**

| Event Type | Purpose | Handler |
|------------|---------|---------|
| `GNRC_IPV6_NIB_SND_UC_NS` | Unicast NS retransmission | `_handle_snd_ns()` |
| `GNRC_IPV6_NIB_SND_MC_NS` | Multicast NS retransmission | `_handle_snd_ns()` |
| `GNRC_IPV6_NIB_SND_NA` | Delayed NA send | `_handle_snd_na()` |
| `GNRC_IPV6_NIB_SEARCH_RTR` | Router solicitation | `_handle_search_rtr()` |
| `GNRC_IPV6_NIB_REACH_TIMEOUT` | Reachability timeout | `_handle_state_timeout()` |
| `GNRC_IPV6_NIB_DELAY_TIMEOUT` | DELAY state timeout | `_handle_state_timeout()` |
| `GNRC_IPV6_NIB_PFX_TIMEOUT` | Prefix expiration | `_handle_pfx_timeout()` |
| `GNRC_IPV6_NIB_RTR_TIMEOUT` | Router lifetime expiration | `_handle_rtr_timeout()` |
| `GNRC_IPV6_NIB_DAD` | Duplicate Address Detection | `_handle_dad()` |
| `GNRC_IPV6_NIB_VALID_ADDR` | Address becomes valid | `_handle_valid_addr()` |
| `GNRC_IPV6_NIB_REREG_ADDRESS` | Address re-registration (6LN) | `_handle_rereg_address()` |

Sources: [sys/include/net/gnrc/ipv6/nib.h:45-130](), [sys/net/gnrc/network_layer/ipv6/nib/nib.c:492-563]()

**Event Processing Loop:**

```mermaid
graph LR
    EVTIMER["evtimer_msg_t<br/>_nib_evtimer"]
    MSG_RECV["msg_receive()"]
    HANDLER["gnrc_ipv6_nib_handle_timer_event()"]
    SWITCH["Switch on event type"]
    ACTIONS["Execute handler<br/>Update NIB state<br/>Send packets<br/>Reschedule events"]
    
    EVTIMER --> MSG_RECV
    MSG_RECV --> HANDLER
    HANDLER --> SWITCH
    SWITCH --> ACTIONS
    ACTIONS --> EVTIMER
```

Sources: [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.h:250-252](), [sys/net/gnrc/network_layer/ipv6/nib/nib.c:492-563]()

## Configuration Parameters

Key configuration macros affecting NIB behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `CONFIG_GNRC_IPV6_NIB_NUMOF` | 4 | Number of on-link entries (neighbors) |
| `CONFIG_GNRC_IPV6_NIB_OFFL_NUMOF` | 8 | Number of off-link entries (routes/prefixes) |
| `CONFIG_GNRC_IPV6_NIB_DEFAULT_ROUTER_NUMOF` | 1 | Number of default routers |
| `CONFIG_GNRC_IPV6_NIB_ABR_NUMOF` | 1 | Number of authoritative border routers |
| `CONFIG_GNRC_IPV6_NIB_L2ADDR_MAX_LEN` | 8 | Maximum L2 address length |
| `CONFIG_GNRC_IPV6_NIB_ARSM` | 1 | Enable address resolution state machine |
| `CONFIG_GNRC_IPV6_NIB_QUEUE_PKT` | 1 | Queue packets during address resolution |
| `CONFIG_GNRC_IPV6_NIB_NBR_QUEUE_CAP` | 16 | Packets per neighbor queue capacity |
| `CONFIG_GNRC_IPV6_NIB_SLAAC` | 1 | Enable SLAAC |
| `CONFIG_GNRC_IPV6_NIB_6LN` | 0 | Enable 6LN features |
| `CONFIG_GNRC_IPV6_NIB_6LR` | 0 | Enable 6LR features |
| `CONFIG_GNRC_IPV6_NIB_6LBR` | 0 | Enable 6LBR features |
| `CONFIG_GNRC_NETIF_IPV6_ADDRS_NUMOF` | 2 | Addresses per interface |
| `GNRC_NETIF_IPV6_GROUPS_NUMOF` | 3+ | Multicast groups per interface |

Sources: [sys/include/net/gnrc/ipv6/nib/conf.h:1-342](), [sys/include/net/gnrc/netif/conf.h:115-130]()

---

# Page: CoAP Implementation

# CoAP Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/networking/coap/nanocoap_server/coap_handler.c](examples/networking/coap/nanocoap_server/coap_handler.c)
- [examples/wasm/hello.wasm](examples/wasm/hello.wasm)
- [sys/include/net/coap.h](sys/include/net/coap.h)
- [sys/include/net/cord/epsim.h](sys/include/net/cord/epsim.h)
- [sys/include/net/gcoap.h](sys/include/net/gcoap.h)
- [sys/include/net/gcoap/dns.h](sys/include/net/gcoap/dns.h)
- [sys/include/net/gcoap/forward_proxy.h](sys/include/net/gcoap/forward_proxy.h)
- [sys/include/net/nanocoap.h](sys/include/net/nanocoap.h)
- [sys/include/net/nanocoap/cache.h](sys/include/net/nanocoap/cache.h)
- [sys/include/net/nanocoap/fileserver.h](sys/include/net/nanocoap/fileserver.h)
- [sys/include/net/nanocoap/fs.h](sys/include/net/nanocoap/fs.h)
- [sys/include/net/nanocoap_sock.h](sys/include/net/nanocoap_sock.h)
- [sys/include/net/nanocoap_vfs.h](sys/include/net/nanocoap_vfs.h)
- [sys/net/application_layer/cord/ep/cord_ep.c](sys/net/application_layer/cord/ep/cord_ep.c)
- [sys/net/application_layer/cord/epsim/cord_epsim.c](sys/net/application_layer/cord/epsim/cord_epsim.c)
- [sys/net/application_layer/cord/lc/cord_lc.c](sys/net/application_layer/cord/lc/cord_lc.c)
- [sys/net/application_layer/gcoap/Kconfig](sys/net/application_layer/gcoap/Kconfig)
- [sys/net/application_layer/gcoap/Makefile](sys/net/application_layer/gcoap/Makefile)
- [sys/net/application_layer/gcoap/dns.c](sys/net/application_layer/gcoap/dns.c)
- [sys/net/application_layer/gcoap/forward_proxy.c](sys/net/application_layer/gcoap/forward_proxy.c)
- [sys/net/application_layer/gcoap/gcoap.c](sys/net/application_layer/gcoap/gcoap.c)
- [sys/net/application_layer/gcoap/include/forward_proxy_internal.h](sys/net/application_layer/gcoap/include/forward_proxy_internal.h)
- [sys/net/application_layer/nanocoap/Kconfig](sys/net/application_layer/nanocoap/Kconfig)
- [sys/net/application_layer/nanocoap/cache.c](sys/net/application_layer/nanocoap/cache.c)
- [sys/net/application_layer/nanocoap/fileserver.c](sys/net/application_layer/nanocoap/fileserver.c)
- [sys/net/application_layer/nanocoap/fs.c](sys/net/application_layer/nanocoap/fs.c)
- [sys/net/application_layer/nanocoap/nanocoap.c](sys/net/application_layer/nanocoap/nanocoap.c)
- [sys/net/application_layer/nanocoap/sock.c](sys/net/application_layer/nanocoap/sock.c)
- [sys/net/application_layer/nanocoap/vfs.c](sys/net/application_layer/nanocoap/vfs.c)
- [tests/net/emcute/Makefile](tests/net/emcute/Makefile)
- [tests/net/nanocoap_cli/Makefile](tests/net/nanocoap_cli/Makefile)
- [tests/net/nanocoap_cli/main.c](tests/net/nanocoap_cli/main.c)
- [tests/net/nanocoap_cli/nanocli_client.c](tests/net/nanocoap_cli/nanocli_client.c)
- [tests/net/nanocoap_cli/nanocli_server.c](tests/net/nanocoap_cli/nanocli_server.c)
- [tests/pkg/edhoc_c/initiator.c](tests/pkg/edhoc_c/initiator.c)
- [tests/unittests/tests-gcoap/tests-gcoap.c](tests/unittests/tests-gcoap/tests-gcoap.c)
- [tests/unittests/tests-nanocoap/Makefile](tests/unittests/tests-nanocoap/Makefile)
- [tests/unittests/tests-nanocoap/Makefile.include](tests/unittests/tests-nanocoap/Makefile.include)
- [tests/unittests/tests-nanocoap/tests-nanocoap.c](tests/unittests/tests-nanocoap/tests-nanocoap.c)
- [tests/unittests/tests-nanocoap/tests-nanocoap.h](tests/unittests/tests-nanocoap/tests-nanocoap.h)
- [tests/unittests/tests-nanocoap_cache/Makefile](tests/unittests/tests-nanocoap_cache/Makefile)
- [tests/unittests/tests-nanocoap_cache/Makefile.include](tests/unittests/tests-nanocoap_cache/Makefile.include)
- [tests/unittests/tests-nanocoap_cache/tests-nanocoap_cache.c](tests/unittests/tests-nanocoap_cache/tests-nanocoap_cache.c)
- [tests/unittests/tests-nanocoap_cache/tests-nanocoap_cache.h](tests/unittests/tests-nanocoap_cache/tests-nanocoap_cache.h)

</details>



This document provides an overview of the Constrained Application Protocol (CoAP) implementation in RIOT OS. CoAP is a specialized web transfer protocol designed for constrained nodes and networks in the Internet of Things (IoT), standardized in RFC 7252. RIOT OS provides two CoAP implementations: nanocoap, a lightweight core implementation, and gcoap, a higher-level feature-rich layer built on top of nanocoap.

For information about the network stack that CoAP builds upon, see [Network Stack](#4).

## Architecture Overview

RIOT's CoAP implementation is structured in layers, with gcoap providing a high-level, feature-rich API on top of the minimal nanocoap core. This design allows applications to choose between a lightweight, minimal implementation or a more comprehensive one with enhanced features.

```mermaid
graph TD
    subgraph "Application Layer"
        app["Application Code"]
    end
    
    subgraph "CoAP Implementations" 
        gcoap["gcoap (High-level CoAP)"]
        nanocoap["nanocoap (Core CoAP)"]
        gcoap --> nanocoap
    end
    
    subgraph "Transport Layer"
        sock["SOCK API"]
        dtls["DTLS (Optional)"]
        sock_dtls["SOCK DTLS API"]
        dtls --> sock_dtls
    end
    
    subgraph "Network Layer"
        netstack["Network Stack (e.g., GNRC)"]
    end
    
    app --> gcoap
    app --> nanocoap
    gcoap --> sock
    gcoap --> sock_dtls
    nanocoap --> sock
    sock --> netstack
    sock_dtls --> netstack
```

Sources: [sys/net/application_layer/gcoap/gcoap.c:1-45](), [sys/include/net/nanocoap.h:1-69](), [sys/include/net/gcoap.h:1-24]()

## CoAP Implementation Components

The CoAP implementation in RIOT consists of several key components:

```mermaid
graph TD
    subgraph "gcoap"
        g_server["Server Interface"]
        g_client["Client API"]
        g_listener["Listener Registry"]
        g_observe["Observe Extension"]
        g_block["Block-wise Transfer"]
        g_proxy["Forward Proxy"]
        g_dtls["DTLS Integration"]
        g_cache["Response Cache"]
        
        g_server --> g_listener
        g_client --> g_observe
        g_client --> g_block
        g_client --> g_proxy
        g_client --> g_dtls
        g_client --> g_cache
    end
    
    subgraph "nanocoap"
        n_pdu["Packet Parser/Builder"]
        n_hdr["Header Processing"]
        n_opt["Option Handling"]
        n_resource["Resource Management"]
        n_msg["Message Processing"]
        
        n_pdu --> n_hdr
        n_pdu --> n_opt
        n_msg --> n_resource
    end
    
    g_server --> n_pdu
    g_client --> n_pdu
    g_observe --> n_opt
    g_block --> n_opt
```

Sources: [sys/net/application_layer/gcoap/gcoap.c:110-155](), [sys/net/application_layer/nanocoap/nanocoap.c:1-43]()

## NanoCoAP - Core Implementation

NanoCoAP provides the foundation for CoAP functionality in RIOT. It is a minimal, lightweight implementation that handles the basic CoAP protocol mechanisms.

### Key Features

- Parsing and building CoAP messages
- Managing options and payloads
- Resource registration and matching
- Support for different message types (CON, NON, ACK, RST)

### Data Structures

The core data structure in nanocoap is the `coap_pkt_t` structure, which represents a CoAP packet:

```mermaid
classDiagram
    class coap_pkt_t {
        coap_hdr_t *hdr
        uint8_t *payload
        iolist_t *snips
        uint16_t payload_len
        uint16_t options_len
        coap_optpos_t options[CONFIG_NANOCOAP_NOPTS_MAX]
        bitfield opt_crit[CONFIG_NANOCOAP_NOPTS_MAX]
        uint32_t observe_value
    }
    
    class coap_hdr_t {
        uint8_t ver_t_tkl
        uint8_t code
        uint16_t id
    }
    
    class coap_optpos_t {
        uint16_t opt_num
        uint16_t offset
    }
    
    coap_pkt_t --> coap_hdr_t
    coap_pkt_t --> coap_optpos_t
```

Sources: [sys/include/net/nanocoap.h:191-233]()

### Message Processing

NanoCoAP handles parsing incoming CoAP messages and building outgoing messages:

1. **Parsing**: `coap_parse()` takes a raw buffer and builds a structured `coap_pkt_t`
2. **Header Processing**: Functions like `coap_get_code_class()`, `coap_get_type()`, etc.
3. **Option Handling**: `coap_opt_add_string()`, `coap_opt_get_uint()`, etc.
4. **Resource Matching**: `coap_match_path()` to find the appropriate resource handler

Sources: [sys/net/application_layer/nanocoap/nanocoap.c:80-186](), [sys/net/application_layer/nanocoap/nanocoap.c:203-217](), [sys/net/application_layer/nanocoap/nanocoap.c:803-889]()

## GCoAP - High-Level Implementation

GCoAP builds on nanocoap to provide a more comprehensive CoAP implementation with enhanced features. It simplifies application development by handling the complexities of the CoAP protocol.

### Architecture

GCoAP runs a dedicated thread for CoAP message processing, using an event loop to handle requests and responses asynchronously.

```mermaid
graph TD
    subgraph "GCoAP Thread"
        thread["_event_loop()"]
        queue["Event Queue"]
        event["Event Handling"]
        
        thread --> queue
        queue --> event
    end
    
    subgraph "Listeners"
        listener["gcoap_listener_t"]
        resources["coap_resource_t[]"]
        handler["Resource Handlers"]
        
        listener --> resources
        resources --> handler
    end
    
    subgraph "Client Requests"
        req["gcoap_request()"]
        req_memo["Request Memos"]
        resp_cb["Response Callbacks"]
        
        req --> req_memo
        req_memo --> resp_cb
    end
    
    event --> listener
    event --> req_memo
```

Sources: [sys/net/application_layer/gcoap/gcoap.c:174-223](), [sys/net/application_layer/gcoap/gcoap.c:114-155]()

### Server Operation

GCoAP server functionality allows applications to register resources and handle incoming requests:

1. **Resource Registration**: Applications register resources using `gcoap_register_listener()`
2. **Request Handling**: Incoming requests are matched to resources and the appropriate handler is called
3. **Response Generation**: Resource handlers generate responses using gcoap helper functions

```mermaid
sequenceDiagram
    participant Client
    participant GCoAP
    participant App as Application Handler
    
    Client->>GCoAP: CoAP Request
    GCoAP->>GCoAP: _process_coap_pdu()
    GCoAP->>GCoAP: _handle_req()
    GCoAP->>GCoAP: _find_resource()
    GCoAP->>App: Call Resource Handler
    App->>GCoAP: Return Response
    GCoAP->>Client: CoAP Response
```

Sources: [sys/net/application_layer/gcoap/gcoap.c:407-601](), [sys/net/application_layer/gcoap/gcoap.c:679-814]()

### Client Operation

GCoAP client functionality allows applications to send CoAP requests and handle responses:

1. **Request Creation**: Applications create requests using `gcoap_request()` or `gcoap_req_init()`
2. **Request Sending**: Requests are sent using `gcoap_req_send()`
3. **Response Handling**: Responses are processed by a callback function provided by the application

```mermaid
sequenceDiagram
    participant App as Application
    participant GCoAP
    participant Server
    
    App->>GCoAP: gcoap_req_init()
    App->>GCoAP: coap_opt_add_xxx()
    App->>GCoAP: coap_opt_finish()
    App->>GCoAP: gcoap_req_send()
    GCoAP->>Server: CoAP Request
    Server->>GCoAP: CoAP Response
    GCoAP->>App: Call Response Callback
```

Sources: [sys/include/net/gcoap.h:104-147](), [sys/net/application_layer/gcoap/gcoap.c:928-1001]()

### Observe Extension

GCoAP supports the CoAP Observe extension (RFC 7641), allowing clients to "observe" resources and receive notifications when the resource state changes:

```mermaid
graph TD
    subgraph "Server"
        obs_reg["Observer Registration"]
        obs_memo["Observe Memos"]
        obs_not["Notification Builder"]
        
        obs_reg --> obs_memo
        obs_memo --> obs_not
    end
    
    subgraph "Client"
        client_reg["Register for Observe"]
        client_cb["Notification Callback"]
        
        client_reg --> client_cb
    end
    
    client_reg --> obs_reg
    obs_not --> client_cb
```

Sources: [sys/net/application_layer/gcoap/gcoap.c:704-792](), [sys/include/net/gcoap.h:154-209]()

### Block-wise Transfer

GCoAP supports CoAP Block-wise transfers (RFC 7959), allowing large resources to be transferred in smaller, manageable blocks:

```mermaid
graph TD
    subgraph "Block2 (Server to Client)"
        block2_init["coap_block2_init()"]
        block2_build["Block2 Response Builder"]
        block2_finish["coap_block2_finish()"]
        
        block2_init --> block2_build
        block2_build --> block2_finish
    end
    
    subgraph "Block1 (Client to Server)"
        block1_init["coap_get_block1()"]
        block1_handle["Block1 Request Handler"]
        block1_resp["Block1 Response"]
        
        block1_init --> block1_handle
        block1_handle --> block1_resp
    end
```

Sources: [sys/include/net/gcoap.h:210-308]()

### Forward Proxy

GCoAP includes support for CoAP forward proxying, allowing clients to request resources from other CoAP servers through the proxy:

```mermaid
graph LR
    client["CoAP Client"]
    proxy["GCoAP Proxy"]
    server["Origin Server"]
    
    client -- "Request with\nProxy-Uri option" --> proxy
    proxy -- "New Request to\nOrigin Server" --> server
    server -- "Response" --> proxy
    proxy -- "Response to\nClient" --> client
```

Sources: [sys/net/application_layer/gcoap/forward_proxy.c:144-162](), [sys/include/net/gcoap.h:309-334]()

### DTLS Support

GCoAP optionally supports DTLS for transport security:

```mermaid
graph TD
    gcoap["GCoAP"]
    dtls["SOCK DTLS"]
    session["DTLS Session Management"]
    credman["Credential Management"]
    
    gcoap --> dtls
    dtls --> session
    dtls --> credman
```

Sources: [sys/net/application_layer/gcoap/gcoap.c:106-108](), [sys/net/application_layer/gcoap/gcoap.c:225-323](), [sys/include/net/gcoap.h:343-357]()

## Configuration Options

GCoAP and nanoCoAP have several configuration options that can be adjusted to fit application requirements:

| Option | Default | Description |
|--------|---------|-------------|
| `CONFIG_GCOAP_PORT` | 5683 | Server port for CoAP |
| `CONFIG_GCOAPS_PORT` | 5684 | Server port for CoAPS (DTLS) |
| `CONFIG_GCOAP_REQ_WAITING_MAX` | - | Maximum number of concurrent requests |
| `CONFIG_GCOAP_PDU_BUF_SIZE` | - | Size of buffer for PDUs |
| `CONFIG_GCOAP_OBS_CLIENTS_MAX` | - | Maximum number of observable clients |
| `CONFIG_NANOCOAP_NOPTS_MAX` | 16 | Maximum number of options in a message |
| `CONFIG_NANOCOAP_URI_MAX` | 64 | Maximum length of a resource path |
| `CONFIG_NANOCOAP_BLOCK_SIZE_EXP_MAX` | 6 | Maximum block size as power of 2 |
| `CONFIG_NANOCOAP_BLOCKSIZE_DEFAULT` | 64 | Default block size for transfers |

Sources: [sys/include/net/gcoap.h:425-458](), [sys/include/net/nanocoap.h:134-165](), [sys/net/application_layer/gcoap/Kconfig:13-71]()

## Implementation Status

The CoAP implementation in RIOT supports:

- Message types: Confirmable (CON) and Non-confirmable (NON)
- Response types: Piggybacked ACK and separate response
- Request methods: GET, POST, PUT, DELETE, etc.
- Options: Content-Format, Accept, Block, Observe, etc.
- Observe extension: Registration and notifications
- Block extension: Both Block1 and Block2
- Forward proxy: Proxy-Uri handling
- Transport security: Optional DTLS support
- Caching: Optional response caching

Sources: [sys/include/net/gcoap.h:370-387]()

## Conclusion

RIOT OS provides a comprehensive CoAP implementation with nanocoap as the core library and gcoap as a higher-level, feature-rich layer. This design allows applications to choose between a lightweight, minimal implementation or a more comprehensive one with enhanced features.

The modular architecture facilitates easy extension and customization, making it suitable for a wide range of IoT applications with different requirements regarding features, memory constraints, and performance.

---

# Page: BLE with NimBLE

# BLE with NimBLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.dep](Makefile.dep)
- [drivers/Kconfig](drivers/Kconfig)
- [drivers/Makefile.dep](drivers/Makefile.dep)
- [drivers/saul/init_devs/auto_init_saul_adc.c](drivers/saul/init_devs/auto_init_saul_adc.c)
- [drivers/saul/init_devs/auto_init_saul_gpio.c](drivers/saul/init_devs/auto_init_saul_gpio.c)
- [drivers/saul/init_devs/auto_init_saul_nrf_temperature.c](drivers/saul/init_devs/auto_init_saul_nrf_temperature.c)
- [drivers/saul/init_devs/init.c](drivers/saul/init_devs/init.c)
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
- [sys/include/net/gnrc.h](sys/include/net/gnrc.h)
- [sys/include/net/gnrc/icmpv6.h](sys/include/net/gnrc/icmpv6.h)
- [sys/include/net/gnrc/icmpv6/echo.h](sys/include/net/gnrc/icmpv6/echo.h)
- [sys/include/net/gnrc/ipv6/hdr.h](sys/include/net/gnrc/ipv6/hdr.h)
- [sys/include/net/gnrc/netapi.h](sys/include/net/gnrc/netapi.h)
- [sys/include/net/gnrc/netapi/notify.h](sys/include/net/gnrc/netapi/notify.h)
- [sys/include/net/gnrc/netreg.h](sys/include/net/gnrc/netreg.h)
- [sys/include/net/gnrc/nettype.h](sys/include/net/gnrc/nettype.h)
- [sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h](sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h)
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
- [sys/shell/Makefile.dep](sys/shell/Makefile.dep)
- [sys/shell/cmds/coreclk.c](sys/shell/cmds/coreclk.c)
- [sys/shell/cmds/iw.c](sys/shell/cmds/iw.c)
- [sys/shell/cmds/openthread.c](sys/shell/cmds/openthread.c)
- [sys/shell/cmds/udp.c](sys/shell/cmds/udp.c)
- [sys/shell/cmds/udp.doc.md](sys/shell/cmds/udp.doc.md)
- [sys/shell/cmds/vfs.c](sys/shell/cmds/vfs.c)
- [sys/ztimer64/ztimer64.c](sys/ztimer64/ztimer64.c)

</details>



This document describes how NimBLE, a BLE (Bluetooth Low Energy) stack, is integrated as a network interface within the GNRC network stack. NimBLE netif enables IPv6-over-BLE communication according to RFC 7668 and IPSP (Internet Protocol Support Profile), allowing RIOT applications to use BLE as a transport for IP-based protocols.

For general GNRC architecture, see [GNRC Architecture](#4.1). For other radio drivers, see [Radio Drivers](#5.3).

## Overview

NimBLE netif provides a GNRC network interface wrapper that integrates the NimBLE BLE stack into RIOT's GNRC networking subsystem. It exposes multiple point-to-point BLE connections as a single network device, handling packet routing transparently based on destination addresses.

### Key Characteristics

- **Multiple Concurrent Connections**: Supports multiple simultaneous BLE connections (configured via `MYNEWT_VAL_BLE_MAX_CONNECTIONS`)
- **Point-to-Point Model**: Each BLE connection is treated as a point-to-point link
- **L2CAP CoC Transport**: Uses L2CAP Connection-oriented Channels for data transfer
- **Asynchronous Operation**: Event-driven architecture matching NimBLE's design
- **Transparent Integration**: Applications use standard GNRC/socket APIs

**Sources:** [pkg/nimble/netif/include/nimble_netif.h:1-78]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        SOCK["Socket API<br/>(sock_udp, sock_tcp)"]
    end
    
    subgraph "GNRC Network Stack"
        GNRC_IPV6["gnrc_ipv6"]
        GNRC_6LO["gnrc_sixlowpan<br/>(optional)"]
        GNRC_NETIF["gnrc_netif<br/>(nimble_netif wrapper)"]
        NETAPI["gnrc_netapi"]
        NETREG["gnrc_netreg"]
        PKTBUF["gnrc_pktbuf"]
    end
    
    subgraph "NimBLE Network Interface"
        NETIF_THREAD["nimble_netif thread"]
        NETDEV_DUMMY["netdev_t dummy<br/>(_nimble_netdev_driver)"]
        CONN_MGR["nimble_netif_conn<br/>(connection contexts)"]
        EVENTCB["Event callback<br/>(_eventcb)"]
    end
    
    subgraph "NimBLE Host Stack"
        BLE_THREAD["NimBLE host thread"]
        L2CAP["BLE L2CAP CoC"]
        GAP["BLE GAP"]
        HCI["BLE HCI"]
    end
    
    subgraph "BLE Controller"
        CONTROLLER["BLE Radio Controller"]
    end
    
    APP --> SOCK
    SOCK --> GNRC_IPV6
    GNRC_IPV6 --> GNRC_6LO
    GNRC_6LO --> GNRC_NETIF
    GNRC_NETIF --> NETAPI
    NETAPI --> NETREG
    
    GNRC_NETIF -.operates on.-> NETIF_THREAD
    NETIF_THREAD --> NETDEV_DUMMY
    NETIF_THREAD --> CONN_MGR
    NETDEV_DUMMY -.uses.-> CONN_MGR
    
    CONN_MGR --> L2CAP
    L2CAP -.runs in.-> BLE_THREAD
    EVENTCB -.notifies.-> NETIF_THREAD
    
    L2CAP --> GAP
    GAP --> HCI
    HCI --> CONTROLLER
    
    PKTBUF -.packet storage.-> GNRC_IPV6
    PKTBUF -.packet storage.-> GNRC_NETIF
```

**Sources:** [pkg/nimble/netif/nimble_netif.c:1-46](), [pkg/nimble/netif/include/nimble_netif.h:17-66]()

## Module Dependencies

```mermaid
graph LR
    subgraph "Application Modules"
        APP_MOD["Application"]
    end
    
    subgraph "Network Stack Modules"
        GNRC_IPV6_MOD["gnrc_ipv6"]
        GNRC_6LO_MOD["gnrc_sixlowpan"]
        GNRC_NETIF_MOD["gnrc_netif"]
    end
    
    subgraph "NimBLE Integration"
        NIMBLE_NETIF["nimble_netif"]
        NIMBLE_NETIF_CONN["nimble_netif_conn"]
        NIMBLE_RIOT["nimble_riot"]
    end
    
    subgraph "NimBLE Package"
        NIMBLE_PKG["USEPKG += nimble"]
        NIMBLE_HOST["NimBLE Host"]
    end
    
    subgraph "Optional Features"
        NIMBLE_ADV_EXT["nimble_adv_ext"]
        NIMBLE_NETIF_EXT["nimble_netif_ext"]
        NIMBLE_AUTOCONN["nimble_autoconn_%"]
    end
    
    APP_MOD --> GNRC_IPV6_MOD
    GNRC_IPV6_MOD --> GNRC_6LO_MOD
    GNRC_6LO_MOD --> GNRC_NETIF_MOD
    GNRC_NETIF_MOD --> NIMBLE_NETIF
    
    NIMBLE_NETIF --> NIMBLE_NETIF_CONN
    NIMBLE_NETIF --> NIMBLE_RIOT
    NIMBLE_NETIF --> NIMBLE_PKG
    NIMBLE_PKG --> NIMBLE_HOST
    
    NIMBLE_ADV_EXT -.extends.-> NIMBLE_NETIF
    NIMBLE_NETIF_EXT -.extends.-> NIMBLE_NETIF
    NIMBLE_AUTOCONN -.extends.-> NIMBLE_NETIF
```

The `nimble_%` module pattern triggers the NimBLE package inclusion automatically.

**Sources:** [Makefile.dep:92-94](), [makefiles/pseudomodules.inc.mk:315-322]()

## Network Interface Implementation

### GNRC Netif Integration

NimBLE netif implements the GNRC network interface operations through `gnrc_netif_ops_t`:

| Operation | Function | Purpose |
|-----------|----------|---------|
| `init` | `_netif_init` | Initialize network interface and thread |
| `send` | `_netif_send` | Transmit packets via BLE connections |
| `recv` | `_netif_recv` | (Not used - packets passed directly from NimBLE thread) |
| `get` | `gnrc_netif_get_from_netdev` | Get network options |
| `set` | `gnrc_netif_set_from_netdev` | Set network options |

```mermaid
graph TB
    subgraph "GNRC Netif Layer"
        GNRC_NETIF_T["gnrc_netif_t _netif"]
        NETIF_OPS["gnrc_netif_ops_t<br/>_nimble_netif_ops"]
    end
    
    subgraph "Dummy Netdev Layer"
        NETDEV_T["netdev_t<br/>_nimble_netdev_dummy"]
        NETDEV_DRIVER["netdev_driver_t<br/>_nimble_netdev_driver"]
    end
    
    subgraph "Operation Handlers"
        INIT["_netif_init()<br/>Setup interface, save thread"]
        SEND["_netif_send()<br/>Route to BLE connections"]
        GET["_netdev_get()<br/>Return interface properties"]
        SET["_netdev_set()<br/>Configure NETOPT_PROTO"]
    end
    
    subgraph "Thread Context"
        NETIF_THREAD["_netif_thread<br/>(thread_t*)"]
        TX_FLAGS["Thread flags:<br/>FLAG_TX_UNSTALLED<br/>FLAG_TX_NOTCONN"]
    end
    
    GNRC_NETIF_T --> NETIF_OPS
    GNRC_NETIF_T --> NETDEV_T
    NETDEV_T --> NETDEV_DRIVER
    
    NETIF_OPS --> INIT
    NETIF_OPS --> SEND
    NETDEV_DRIVER --> GET
    NETDEV_DRIVER --> SET
    
    INIT -.saves.-> NETIF_THREAD
    SEND -.uses.-> TX_FLAGS
```

**Sources:** [pkg/nimble/netif/nimble_netif.c:88-108, 154-183, 192-199, 201-285]()

### Network Type Handling

The interface supports dynamic protocol type configuration:

```mermaid
graph LR
    subgraph "Protocol Type Selection"
        NETTYPE["gnrc_nettype_t _nettype"]
    end
    
    subgraph "Available Types"
        SIXLOWPAN["GNRC_NETTYPE_SIXLOWPAN<br/>(if MODULE_GNRC_SIXLOWPAN)"]
        IPV6["GNRC_NETTYPE_IPV6<br/>(if MODULE_GNRC_IPV6)"]
        UNDEF["GNRC_NETTYPE_UNDEF<br/>(fallback)"]
    end
    
    NETTYPE -.default.-> SIXLOWPAN
    NETTYPE -.or.-> IPV6
    NETTYPE -.or.-> UNDEF
```

The network type is determined at compile-time based on enabled modules (lines 48-54), with 6LoWPAN preferred when available.

**Sources:** [pkg/nimble/netif/nimble_netif.c:48-54, 242-275]()

## Connection Management

### Connection Context Structure

Each BLE connection is tracked using `nimble_netif_conn_t`:

```mermaid
graph TB
    subgraph "Connection Pool"
        CONN_ARRAY["nimble_netif_conn_t _conn[]<br/>(NIMBLE_NETIF_MAX_CONN)"]
        MUTEX["mutex_t _lock"]
    end
    
    subgraph "Connection Context Fields"
        STATE["uint16_t state<br/>(state flags)"]
        GAPHANDLE["uint16_t gaphandle<br/>(GAP connection handle)"]
        COC["struct ble_l2cap_chan* coc<br/>(L2CAP channel)"]
        ADDR["uint8_t addr[BLE_ADDR_LEN]<br/>(peer address)"]
        ITVL["uint16_t itvl<br/>(connection interval)"]
    end
    
    subgraph "State Flags"
        UNUSED["NIMBLE_NETIF_UNUSED (0x0000)"]
        GAP_MASTER["NIMBLE_NETIF_GAP_MASTER"]
        GAP_SLAVE["NIMBLE_NETIF_GAP_SLAVE"]
        L2CAP_CLIENT["NIMBLE_NETIF_L2CAP_CLIENT"]
        L2CAP_SERVER["NIMBLE_NETIF_L2CAP_SERVER"]
        CONNECTING["NIMBLE_NETIF_CONNECTING"]
        ADV["NIMBLE_NETIF_ADV"]
    end
    
    CONN_ARRAY --> STATE
    CONN_ARRAY --> GAPHANDLE
    CONN_ARRAY --> COC
    CONN_ARRAY --> ADDR
    CONN_ARRAY --> ITVL
    
    STATE -.can be.-> UNUSED
    STATE -.can be.-> GAP_MASTER
    STATE -.can be.-> GAP_SLAVE
    STATE -.can be.-> L2CAP_CLIENT
    STATE -.can be.-> L2CAP_SERVER
    STATE -.can be.-> CONNECTING
    STATE -.can be.-> ADV
    
    MUTEX -.protects.-> CONN_ARRAY
```

**Sources:** [pkg/nimble/netif/include/nimble_netif_conn.h:1-50](), [pkg/nimble/netif/nimble_netif_conn.c:29-32]()

### Connection State Machine

```mermaid
stateDiagram-v2
    [*] --> UNUSED: Initial state
    
    UNUSED --> GAP_MASTER_CONNECTING: nimble_netif_connect()
    UNUSED --> ADV: nimble_netif_accept()
    
    GAP_MASTER_CONNECTING --> GAP_MASTER_L2CAP_CLIENT: L2CAP connected
    GAP_MASTER_CONNECTING --> UNUSED: Connection failed
    
    ADV --> GAP_SLAVE_CONNECTING: GAP connection accepted
    GAP_SLAVE_CONNECTING --> GAP_SLAVE_L2CAP_SERVER: L2CAP connected
    GAP_SLAVE_CONNECTING --> UNUSED: Connection failed
    
    GAP_MASTER_L2CAP_CLIENT --> UNUSED: Disconnect
    GAP_SLAVE_L2CAP_SERVER --> UNUSED: Disconnect
    
    note right of GAP_MASTER_L2CAP_CLIENT
        NIMBLE_NETIF_GAP_MASTER |
        NIMBLE_NETIF_L2CAP_CLIENT
    end note
    
    note right of GAP_SLAVE_L2CAP_SERVER
        NIMBLE_NETIF_GAP_SLAVE |
        NIMBLE_NETIF_L2CAP_SERVER
    end note
```

**Sources:** [pkg/nimble/netif/nimble_netif.c:360-434](), [pkg/nimble/netif/include/nimble_netif_conn.h:51-100]()

### Connection Management API

| Function | Purpose | Return |
|----------|---------|--------|
| `nimble_netif_conn_get()` | Get connection by handle | `nimble_netif_conn_t*` |
| `nimble_netif_conn_get_by_addr()` | Find connection by BLE address | `int` handle |
| `nimble_netif_conn_get_by_gaphandle()` | Find connection by GAP handle | `int` handle |
| `nimble_netif_conn_get_next()` | Iterate connections by state filter | `int` handle |
| `nimble_netif_conn_start_connection()` | Allocate and start connection | `int` handle |
| `nimble_netif_conn_start_adv()` | Start advertising for slave role | `int` handle |
| `nimble_netif_conn_free()` | Release connection context | `void` |

**Sources:** [pkg/nimble/netif/include/nimble_netif_conn.h:102-200]()

## Data Transfer

### Packet Transmission Flow

```mermaid
graph TB
    subgraph "Upper Layer"
        IPV6["IPv6/6LoWPAN Layer"]
    end
    
    subgraph "GNRC Netif"
        SEND["_netif_send()"]
        HDR_CHECK["Check gnrc_netif_hdr_t"]
    end
    
    subgraph "Routing Logic"
        BCAST["Broadcast/Multicast?"]
        UNICAST["Unicast"]
        FIND_ALL["Get all L2CAP_CONNECTED"]
        FIND_ONE["Get by dest address"]
    end
    
    subgraph "Connection Layer"
        SEND_PKT["_send_pkt()"]
        MBUF["Allocate os_mbuf"]
        COPY["Copy pkt to mbuf"]
    end
    
    subgraph "L2CAP"
        BLE_L2CAP_SEND["ble_l2cap_send()"]
        BUSY_WAIT["Wait if BLE_HS_EBUSY"]
        TX_FLAG["FLAG_TX_UNSTALLED"]
    end
    
    IPV6 --> SEND
    SEND --> HDR_CHECK
    HDR_CHECK --> BCAST
    BCAST -->|Yes| FIND_ALL
    BCAST -->|No| UNICAST
    UNICAST --> FIND_ONE
    
    FIND_ALL --> SEND_PKT
    FIND_ONE --> SEND_PKT
    
    SEND_PKT --> MBUF
    MBUF --> COPY
    COPY --> BLE_L2CAP_SEND
    
    BLE_L2CAP_SEND -->|BLE_HS_EBUSY| BUSY_WAIT
    BUSY_WAIT --> TX_FLAG
    TX_FLAG --> BLE_L2CAP_SEND
    
    BLE_L2CAP_SEND -->|Success| IPV6
```

**Sources:** [pkg/nimble/netif/nimble_netif.c:110-183]()

### Packet Reception Flow

```mermaid
graph TB
    subgraph "BLE Host Thread"
        L2CAP_EVT["BLE_L2CAP_EVENT_COC_DATA_RECEIVED"]
        ON_DATA["_on_data()"]
    end
    
    subgraph "Packet Processing"
        MBUF["struct os_mbuf* rxb"]
        ALLOC_HDR["gnrc_netif_hdr_build()"]
        SET_NETIF["gnrc_netif_hdr_set_netif()"]
        ALLOC_PAYLOAD["gnrc_pktbuf_add()"]
        COPY_DATA["os_mbuf_copydata()"]
    end
    
    subgraph "GNRC Dispatch"
        DISPATCH["gnrc_netapi_dispatch_receive()"]
        NETREG["gnrc_netreg lookup"]
        UPPER_LAYER["Upper layer threads"]
    end
    
    subgraph "Buffer Management"
        FREE_MBUF["os_mbuf_free_chain()"]
        ALLOC_NEW["os_msys_get_pkthdr()"]
        RECV_READY["ble_l2cap_recv_ready()"]
    end
    
    L2CAP_EVT --> ON_DATA
    ON_DATA --> MBUF
    MBUF --> ALLOC_HDR
    ALLOC_HDR --> SET_NETIF
    SET_NETIF --> ALLOC_PAYLOAD
    ALLOC_PAYLOAD --> COPY_DATA
    
    COPY_DATA --> DISPATCH
    DISPATCH --> NETREG
    NETREG --> UPPER_LAYER
    
    COPY_DATA --> FREE_MBUF
    FREE_MBUF --> ALLOC_NEW
    ALLOC_NEW --> RECV_READY
```

Reception happens directly in the NimBLE host thread, bypassing the netif thread for efficiency. The received packet is immediately dispatched to GNRC.

**Sources:** [pkg/nimble/netif/nimble_netif.c:291-334]()

## Event Callbacks and Notifications

### L2CAP Event Handling

NimBLE netif registers two L2CAP event handlers:

| Handler | Role | Events Handled |
|---------|------|----------------|
| `_on_l2cap_client_evt` | BLE Master (client) | `COC_CONNECTED`, `COC_DISCONNECTED`, `COC_DATA_RECEIVED`, `COC_TX_UNSTALLED` |
| `_on_l2cap_server_evt` | BLE Slave (server) | Same as above |

```mermaid
graph TB
    subgraph "L2CAP Events"
        COC_CONNECTED["BLE_L2CAP_EVENT_COC_CONNECTED"]
        COC_DISCONNECTED["BLE_L2CAP_EVENT_COC_DISCONNECTED"]
        COC_DATA_RX["BLE_L2CAP_EVENT_COC_DATA_RECEIVED"]
        COC_TX_UNSTALLED["BLE_L2CAP_EVENT_COC_TX_UNSTALLED"]
    end
    
    subgraph "Client Handler"
        CLIENT_CB["_on_l2cap_client_evt()"]
        CLIENT_CONN["Update state:<br/>NIMBLE_NETIF_L2CAP_CLIENT"]
        CLIENT_NOTIFY["_notify() CONNECTED_MASTER"]
    end
    
    subgraph "Server Handler"
        SERVER_CB["_on_l2cap_server_evt()"]
        SERVER_CONN["Update state:<br/>NIMBLE_NETIF_L2CAP_SERVER"]
        SERVER_NOTIFY["_notify() CONNECTED_SLAVE"]
    end
    
    subgraph "Common Handlers"
        DATA_HANDLER["_on_data()"]
        UNSTALL["thread_flags_set()<br/>FLAG_TX_UNSTALLED"]
    end
    
    subgraph "Application Callback"
        EVENTCB["nimble_netif_eventcb_t _eventcb"]
        NOTIFY_FUNC["_notify()"]
    end
    
    COC_CONNECTED -->|Master| CLIENT_CB
    COC_CONNECTED -->|Slave| SERVER_CB
    CLIENT_CB --> CLIENT_CONN
    SERVER_CB --> SERVER_CONN
    CLIENT_CONN --> CLIENT_NOTIFY
    SERVER_CONN --> SERVER_NOTIFY
    
    COC_DATA_RX --> DATA_HANDLER
    COC_TX_UNSTALLED --> UNSTALL
    
    CLIENT_NOTIFY --> NOTIFY_FUNC
    SERVER_NOTIFY --> NOTIFY_FUNC
    NOTIFY_FUNC --> EVENTCB
```

**Sources:** [pkg/nimble/netif/nimble_netif.c:80-86, 359-398, 400-476]()

### GNRC Network Notifications

When connections are established or terminated, NimBLE netif can notify the network stack:

```mermaid
graph LR
    subgraph "Connection Events"
        CONNECTED["BLE connection established"]
        DISCONNECTED["BLE connection lost"]
    end
    
    subgraph "NimBLE Netif"
        DISPATCH_CONN["_dispatch_connection_event()"]
    end
    
    subgraph "GNRC Notification"
        NETAPI_NOTIFY["gnrc_netapi_notify()"]
        L2_DISCOVERY["GNRC_NETTYPE_L2_DISCOVERY"]
        NETREG["gnrc_netreg subscribers"]
    end
    
    subgraph "Notification Types"
        NEIGH_CONNECTED["NETAPI_NOTIFY_L2_NEIGH_CONNECTED"]
        NEIGH_DISCONNECTED["NETAPI_NOTIFY_L2_NEIGH_DISCONNECTED"]
    end
    
    CONNECTED --> DISPATCH_CONN
    DISCONNECTED --> DISPATCH_CONN
    DISPATCH_CONN --> NETAPI_NOTIFY
    
    NETAPI_NOTIFY -.type.-> L2_DISCOVERY
    NETAPI_NOTIFY -.notify.-> NEIGH_CONNECTED
    NETAPI_NOTIFY -.notify.-> NEIGH_DISCONNECTED
    
    L2_DISCOVERY --> NETREG
```

This mechanism allows upper layers (e.g., RPL routing) to be informed about topology changes.

**Sources:** [pkg/nimble/netif/nimble_netif.c:336-357](), [sys/include/net/gnrc/nettype.h:126-142]()

## Configuration Options

### Compile-Time Configuration

| Module | Purpose |
|--------|---------|
| `nimble_netif` | Core NimBLE network interface |
| `nimble_netif_ext` | Extended features (pseudomodule) |
| `nimble_adv_ext` | Extended advertising support |
| `nimble_phy_coded` | Coded PHY support |
| `nimble_phy_2mbit` | 2 Mbit/s PHY support |
| `nimble_autoconn_%` | Automatic connection patterns |
| `nimble_autoadv_shell` | Shell commands for auto-advertising |

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `MYNEWT_VAL_BLE_MAX_CONNECTIONS` | Varies | Maximum concurrent BLE connections |
| `MYNEWT_VAL_BLE_L2CAP_COC_MPS` | Varies | L2CAP CoC Maximum PDU Size |
| `NIMBLE_NETIF_PRIO` | `GNRC_NETIF_PRIO` | netif thread priority |
| `CONFIG_NIMBLE_NETIF_ADV_INSTANCE` | 0 | Advertising instance to use |
| `NIMBLE_NETIF_MTU` | Runtime | Maximum transmission unit |
| `NIMBLE_NETIF_CONN_ITVL_SPACING` | 0 | Connection interval spacing enforcement |

**Sources:** [pkg/nimble/netif/nimble_netif.c:56-62](), [makefiles/pseudomodules.inc.mk:316-323]()

### Shell Command Integration

When `shell_cmds_default` is enabled, NimBLE-specific commands are available:

| Shell Module | Command |
|-------------|---------|
| `shell_cmd_nimble_netif` | `nimble_netif` - Manage NimBLE connections |
| `shell_cmd_nimble_statconn` | `nimble_statconn` - Static connection management |

**Sources:** [sys/shell/Makefile.dep:87-92]()

## Initialization and Auto-Init

### Auto-Initialization Flow

```mermaid
graph TB
    subgraph "System Startup"
        BOOT["System boot"]
        AUTO_INIT["auto_init()"]
    end
    
    subgraph "NimBLE Init Order"
        MYNEWT_CORE["mynewt_core_init()<br/>PRIO: AUTO_INIT_PRIO_MOD_MYNEWT_CORE"]
        NIMBLE["nimble_riot_init()<br/>PRIO: AUTO_INIT_PRIO_MOD_NIMBLE"]
    end
    
    subgraph "Network Init"
        GNRC_NETIF["gnrc_netif_init_devs()<br/>PRIO: AUTO_INIT_PRIO_MOD_GNRC_NETIF"]
    end
    
    subgraph "NimBLE Netif Thread"
        NETIF_INIT["_netif_init()"]
        THREAD_READY["nimble_netif thread ready"]
    end
    
    BOOT --> AUTO_INIT
    AUTO_INIT --> MYNEWT_CORE
    MYNEWT_CORE --> NIMBLE
    NIMBLE --> GNRC_NETIF
    GNRC_NETIF --> NETIF_INIT
    NETIF_INIT --> THREAD_READY
```

NimBLE is auto-initialized if the module is included, with the netif thread starting as part of GNRC netif initialization.

**Sources:** [sys/auto_init/auto_init.c:148-211, 229-233]()

### Manual Initialization

For applications requiring custom initialization, auto-init can be disabled:

```c
// In application Makefile
CFLAGS += -DCONFIG_NIMBLE_NO_AUTO_INIT

// Then manually initialize:
void my_nimble_setup(void) {
    nimble_riot_init();
    // Configure connections, etc.
}
```

**Sources:** [sys/auto_init/auto_init.c:207-211]()

## Integration with 6LoWPAN

When both `gnrc_sixlowpan` and `nimble_netif` are enabled, the integration follows this structure:

```mermaid
graph TB
    subgraph "IPv6 Layer"
        IPV6_PKT["IPv6 Packet<br/>(up to 1280 bytes)"]
    end
    
    subgraph "6LoWPAN Layer"
        SIXLO["gnrc_sixlowpan"]
        IPHC["IPHC Compression"]
        FRAG["Fragmentation<br/>(disabled for BLE)"]
    end
    
    subgraph "NimBLE Netif"
        NETIF["nimble_netif"]
        MAX_FRAG["sixlo.max_frag_size = 0"]
    end
    
    subgraph "L2CAP Layer"
        L2CAP_COC["L2CAP CoC<br/>(handles fragmentation)"]
        MPS["Maximum PDU Size<br/>(MYNEWT_VAL_BLE_L2CAP_COC_MPS)"]
    end
    
    IPV6_PKT --> SIXLO
    SIXLO --> IPHC
    IPHC --> FRAG
    FRAG -.disabled.-> NETIF
    
    NETIF -.sets.-> MAX_FRAG
    NETIF --> L2CAP_COC
    L2CAP_COC -.fragments at.-> MPS
```

6LoWPAN fragmentation is disabled (`max_frag_size = 0`) because BLE L2CAP CoC handles fragmentation at the link layer.

**Sources:** [pkg/nimble/netif/nimble_netif.c:100-104]()

## Thread Model and Synchronization

### Thread Architecture

```mermaid
graph TB
    subgraph "GNRC Netif Thread"
        NETIF_THREAD["nimble_netif thread<br/>(NIMBLE_NETIF_PRIO)"]
        SEND_OP["Send operations"]
        GET_SET_OP["Get/Set operations"]
    end
    
    subgraph "NimBLE Host Thread"
        HOST_THREAD["NimBLE host thread<br/>(higher priority)"]
        RX_HANDLER["Receive packet handler"]
        L2CAP_CB["L2CAP callbacks"]
    end
    
    subgraph "Upper Layer Threads"
        IPV6_THREAD["gnrc_ipv6 thread<br/>(lower priority)"]
        UDP_THREAD["gnrc_udp thread<br/>(lower priority)"]
    end
    
    subgraph "Synchronization"
        FLAGS["Thread flags:<br/>FLAG_TX_UNSTALLED<br/>FLAG_TX_NOTCONN"]
        MUTEX["Connection pool mutex"]
    end
    
    IPV6_THREAD -.send packets.-> NETIF_THREAD
    NETIF_THREAD --> SEND_OP
    SEND_OP -.waits on.-> FLAGS
    
    HOST_THREAD --> RX_HANDLER
    RX_HANDLER -.dispatch directly.-> IPV6_THREAD
    HOST_THREAD --> L2CAP_CB
    L2CAP_CB -.sets.-> FLAGS
    
    SEND_OP -.locks.-> MUTEX
    L2CAP_CB -.locks.-> MUTEX
```

Key design decisions:
- **Receive path bypasses netif thread**: For efficiency, received packets are dispatched directly from the NimBLE host thread to GNRC
- **Send path uses netif thread**: Maintains GNRC's standard architecture
- **Thread flags for flow control**: TX_UNSTALLED signals when blocked sends can retry

**Sources:** [pkg/nimble/netif/nimble_netif.c:64-67, 71, 98, 186-190]()

---

This document covers the NimBLE network interface integration with GNRC. For BLE-specific radio operations and controller details, refer to the NimBLE package documentation. For general network stack operations, see [GNRC Architecture](#4.1).

---

# Page: Hardware Support

# Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu/esp32/Kconfig](cpu/esp32/Kconfig)
- [cpu/esp32/Kconfig.common](cpu/esp32/Kconfig.common)
- [cpu/esp32/Kconfig.esp32](cpu/esp32/Kconfig.esp32)
- [cpu/esp32/Kconfig.esp32c3](cpu/esp32/Kconfig.esp32c3)
- [cpu/esp32/Kconfig.esp32s2](cpu/esp32/Kconfig.esp32s2)
- [cpu/esp32/Kconfig.esp32s3](cpu/esp32/Kconfig.esp32s3)
- [cpu/esp32/Kconfig.esp32x](cpu/esp32/Kconfig.esp32x)
- [cpu/esp32/Makefile](cpu/esp32/Makefile)
- [cpu/esp32/Makefile.dep](cpu/esp32/Makefile.dep)
- [cpu/esp32/Makefile.features](cpu/esp32/Makefile.features)
- [cpu/esp32/Makefile.include](cpu/esp32/Makefile.include)
- [cpu/esp32/esp_ztimer.c](cpu/esp32/esp_ztimer.c)
- [cpu/esp32/include/adc_arch.h](cpu/esp32/include/adc_arch.h)
- [cpu/esp32/include/adc_arch_private.h](cpu/esp32/include/adc_arch_private.h)
- [cpu/esp32/include/can_esp.h](cpu/esp32/include/can_esp.h)
- [cpu/esp32/include/gpio_arch.h](cpu/esp32/include/gpio_arch.h)
- [cpu/esp32/include/irq_arch.h](cpu/esp32/include/irq_arch.h)
- [cpu/esp32/include/periph_cpu.h](cpu/esp32/include/periph_cpu.h)
- [cpu/esp32/include/periph_cpu_esp32.h](cpu/esp32/include/periph_cpu_esp32.h)
- [cpu/esp32/include/periph_cpu_esp32c3.h](cpu/esp32/include/periph_cpu_esp32c3.h)
- [cpu/esp32/include/periph_cpu_esp32s2.h](cpu/esp32/include/periph_cpu_esp32s2.h)
- [cpu/esp32/include/periph_cpu_esp32s3.h](cpu/esp32/include/periph_cpu_esp32s3.h)
- [cpu/esp32/include/sdkconfig.h](cpu/esp32/include/sdkconfig.h)
- [cpu/esp32/include/sdkconfig_esp32.h](cpu/esp32/include/sdkconfig_esp32.h)
- [cpu/esp32/include/sdkconfig_esp32c3.h](cpu/esp32/include/sdkconfig_esp32c3.h)
- [cpu/esp32/include/sdkconfig_esp32s2.h](cpu/esp32/include/sdkconfig_esp32s2.h)
- [cpu/esp32/include/sdkconfig_esp32s3.h](cpu/esp32/include/sdkconfig_esp32s3.h)
- [cpu/esp32/irq_arch.c](cpu/esp32/irq_arch.c)
- [cpu/esp32/periph/Kconfig](cpu/esp32/periph/Kconfig)
- [cpu/esp32/periph/adc.c](cpu/esp32/periph/adc.c)
- [cpu/esp32/periph/adc_arch_esp32h2.c](cpu/esp32/periph/adc_arch_esp32h2.c)
- [cpu/esp32/periph/adc_arch_esp32s3.c](cpu/esp32/periph/adc_arch_esp32s3.c)
- [cpu/esp32/periph/can.c](cpu/esp32/periph/can.c)
- [cpu/esp32/periph/dac.c](cpu/esp32/periph/dac.c)
- [cpu/esp32/periph/gpio.c](cpu/esp32/periph/gpio.c)
- [cpu/esp32/periph/gpio_arch_esp32h2.c](cpu/esp32/periph/gpio_arch_esp32h2.c)
- [cpu/esp32/periph/gpio_arch_esp32s3.c](cpu/esp32/periph/gpio_arch_esp32s3.c)
- [cpu/esp32/periph/i2c_hw.c](cpu/esp32/periph/i2c_hw.c)
- [cpu/esp32/periph/pm.c](cpu/esp32/periph/pm.c)
- [cpu/esp32/periph/pwm.c](cpu/esp32/periph/pwm.c)
- [cpu/esp32/periph/rtt.c](cpu/esp32/periph/rtt.c)
- [cpu/esp32/periph/rtt_hw_rtc.c](cpu/esp32/periph/rtt_hw_rtc.c)
- [cpu/esp32/periph/rtt_hw_sys.c](cpu/esp32/periph/rtt_hw_sys.c)
- [cpu/esp32/periph/spi.c](cpu/esp32/periph/spi.c)
- [cpu/esp32/periph/timer.c](cpu/esp32/periph/timer.c)
- [cpu/esp32/periph/uart.c](cpu/esp32/periph/uart.c)
- [cpu/esp32/startup.c](cpu/esp32/startup.c)
- [cpu/esp32/stdatomic.c](cpu/esp32/stdatomic.c)
- [cpu/esp32/syscalls.c](cpu/esp32/syscalls.c)
- [cpu/esp32/usb_reset.c](cpu/esp32/usb_reset.c)
- [cpu/esp8266/include/gpio_arch.h](cpu/esp8266/include/gpio_arch.h)
- [cpu/esp_common/include/gpio_arch_common.h](cpu/esp_common/include/gpio_arch_common.h)
- [cpu/esp_common/periph/i2c_sw.c](cpu/esp_common/periph/i2c_sw.c)
- [cpu/esp_common/periph/uart.c](cpu/esp_common/periph/uart.c)
- [cpu/native/Makefile](cpu/native/Makefile)
- [cpu/native/Makefile.include](cpu/native/Makefile.include)
- [cpu/native/include/c11_atomics_compat_cpu.hpp](cpu/native/include/c11_atomics_compat_cpu.hpp)
- [cpu/native/include/cpu.h](cpu/native/include/cpu.h)
- [cpu/native/include/native_internal.h](cpu/native/include/native_internal.h)
- [cpu/native/include/util/ucontext.h](cpu/native/include/util/ucontext.h)
- [cpu/native/mtd/Makefile](cpu/native/mtd/Makefile)
- [cpu/native/netdev_tap/Makefile](cpu/native/netdev_tap/Makefile)
- [cpu/native/socket_zep/Makefile](cpu/native/socket_zep/Makefile)
- [cpu/native/startup.c](cpu/native/startup.c)
- [cpu/native/syscalls.c](cpu/native/syscalls.c)
- [sys/shell/Makefile](sys/shell/Makefile)

</details>



This document provides an overview of the hardware platforms supported by RIOT OS and how the system abstracts hardware differences through a common interface. For information about specific board configurations, see the relevant board-specific documentation pages.

## Supported Hardware Platforms

RIOT OS supports a diverse range of hardware platforms, from microcontrollers to emulated environments. The architecture is designed to provide consistent APIs across different hardware while still allowing access to platform-specific features.

### CPU Architecture Support

```mermaid
graph TD
    A["RIOT OS CPU Support"] --> B1["ESP32 Family"]
    A --> B2["SAM0 Family"]
    A --> B3["Native CPU"]
    A --> B4["Other CPU Families"]
    
    B1 --> C1["ESP32 (Xtensa LX6)"]
    B1 --> C2["ESP32-S2/S3 (Xtensa LX7)"]
    B1 --> C3["ESP32-C3 (RISC-V)"]
    
    B2 --> D1["SAMD21"]
    B2 --> D2["SAML21"]
    B2 --> D3["SAMR21"]
    
    B3 --> E1["Linux Process"]
    B3 --> E2["macOS Process"]
```

Sources: [cpu/esp32/Makefile.features:1-32](). [cpu/esp32/Kconfig:1-40](). [cpu/sam0_common/Makefile.features:1-52](). [cpu/native/include/cpu.h:1-10]().

### Hardware Abstraction Layer Architecture

The RIOT OS hardware abstraction follows a layered architecture that provides consistent APIs while allowing specific implementations for different hardware platforms:

```mermaid
graph TD
    A["Application Code"] --> B["Hardware Abstraction Layer"]
    
    B --> C1["periph_gpio"]
    B --> C2["periph_uart"]
    B --> C3["periph_spi"]
    B --> C4["periph_i2c"]
    B --> C5["periph_timer"]
    B --> C6["periph_adc/dac"]
    
    C1 --> D1["esp32_gpio_implementation"]
    C1 --> D2["sam0_gpio_implementation"]
    C1 --> D3["native_gpio_implementation"]
    
    C2 --> E1["esp32_uart_implementation"]
    C2 --> E2["sam0_uart_implementation"]
    C2 --> E3["native_uart_implementation"]
    
    D1 --> F1["Physical Hardware"]
    D2 --> F1
    D3 --> F2["Host OS"]
    E1 --> F1
    E2 --> F1
    E3 --> F2
```

Sources: [cpu/esp32/periph/gpio.c:1-50](). [cpu/sam0_common/periph/gpio.c:1-60](). [cpu/sam0_common/include/periph_cpu_common.h:1-50](). [cpu/native/periph/timer.c:1-30]().

## ESP32 Family Support

RIOT OS supports multiple variants of the ESP32 platform with different CPU architectures:

```mermaid
graph TD
    A["cpu/esp32/"] --> B1["ESP32 (Xtensa-LX6)"]
    A --> B2["ESP32-C3 (RISC-V)"]
    A --> B3["ESP32-S2 (Xtensa-LX7)"]
    A --> B4["ESP32-S3 (Xtensa-LX7)"]
    
    B1 --> C1["Peripherals"]
    B2 --> C1
    B3 --> C1
    B4 --> C1
    
    C1 --> D1["gpio_module"]
    C1 --> D2["adc_module"]
    C1 --> D3["i2c_module"]
    C1 --> D4["spi_module"]
    C1 --> D5["uart_module"]
    
    B1 --> E1["Network Interfaces"]
    B2 --> E1
    B3 --> E1
    B4 --> E1
    
    E1 --> F1["wifi_module"]
    E1 --> F2["ble_module"]
    E1 --> F3["ethernet_module"]
```

Sources: [cpu/esp32/Makefile.dep:1-35](). [cpu/esp32/doc.txt:1-100](). [cpu/esp32/Makefile.include:1-100]().

### ESP32 Configuration

The ESP32 family in RIOT OS offers extensive configuration options for various peripherals and features. These configurations can be specified through board definitions or application-specific overrides.

```
# Example of ESP32 configuration options
CONFIG_ESP_CONSOLE_UART_NUM=0    # UART device used for console
FLASH_MODE=dio                   # Flash mode (dio, dout, qio, qout)
FLASH_FREQ=80m                   # Flash frequency (40m, 80m)
FLASH_SIZE=4                     # Flash size in MB
```

Sources: [cpu/esp32/Makefile.include:10-30](). [cpu/esp32/doc.txt:80-150]().

## SAM0 Family Support

The SAM0 family includes Atmel/Microchip ARM Cortex-M0+ microcontrollers, with shared peripheral implementations and specific adaptations for each variant:

```mermaid
graph TD
    A["cpu/sam0_common/"] --> B1["Peripheral APIs"]
    A --> B2["CPU Features"]
    
    B1 --> C1["gpio.c"]
    B1 --> C2["uart.c"]
    B1 --> C3["spi.c"]
    B1 --> C4["i2c.c"]
    B1 --> C5["adc.c"]
    B1 --> C6["timer.c"]
    
    B2 --> D1["DMA Support"]
    B2 --> D2["RTC Support"]
    B2 --> D3["Flash Support"]
    B2 --> D4["USB Support"]
```

Sources: [cpu/sam0_common/periph/uart.c:1-30](). [cpu/sam0_common/periph/gpio.c:1-30](). [cpu/sam0_common/Makefile.features:1-30]().

### Peripheral Driver Implementation

The SAM0 peripheral drivers are structured to provide a unified API while accommodating hardware differences between SAM0 variants:

```
/* Example of GPIO initialization in SAM0 */
int gpio_init(gpio_t pin, gpio_mode_t mode)
{
    PortGroup* port = _port(pin);
    int pin_pos = _pin_pos(pin);
    int pin_mask = _pin_mask(pin);

    /* set pin direction */
    if (mode & 0x2) {
        port->DIRCLR.reg = pin_mask;  // Input mode
    }
    else {
        port->DIRSET.reg = pin_mask;  // Output mode
    }

    /* configure the pin pull-up/pull-down */
    if (mode == GPIO_IN_PU) {
        port->OUTSET.reg = pin_mask;  // Enable pull-up
    }
    else if (mode == GPIO_IN_PD) {
        port->OUTCLR.reg = pin_mask;  // Enable pull-down
    }

    return 0;
}
```

Sources: [cpu/sam0_common/periph/gpio.c:157-193](). [cpu/sam0_common/include/periph_cpu_common.h:67-95]().

## Native CPU Support

The Native CPU implementation allows running RIOT OS as a process on Linux or macOS, which is particularly useful for development and testing without physical hardware:

```mermaid
graph TD
    A["cpu/native/"] --> B1["syscalls.c"]
    A --> B2["startup.c"]
    A --> B3["periph/"]
    
    B3 --> C1["timer.c"]
    B3 --> C2["uart.c"]
    B3 --> C3["gpio.c"]
    
    B1 --> D1["System Call Wrappers"]
    B2 --> D2["Initialization Process"]
    
    D1 --> E1["Host OS System Calls"]
    D2 --> E2["RIOT Kernel"]
```

Sources: [cpu/native/syscalls.c:1-50](). [cpu/native/startup.c:1-50](). [cpu/native/periph/timer.c:1-50]().

### Native CPU Initialization

The Native CPU implementation provides a special initialization process that handles command-line arguments and sets up virtual peripherals:

```
/* Simplified native CPU startup sequence */
__attribute__((constructor)) static void startup(int argc, char **argv, char **envp)
{
    _native_init_syscalls();
    /* Parse command line args */
    /* Initialize virtual peripherals */
    native_cpu_init();
    native_interrupt_init();
    periph_init();
    board_init();
    /* Start RIOT kernel */
    kernel_init();
}
```

Sources: [cpu/native/startup.c:137-175](). [cpu/native/include/native_internal.h:63-81]().

## Peripheral Interfaces

RIOT OS provides a unified API for peripheral access across different platforms, allowing application code to be portable while still accessing hardware-specific features.

### GPIO Interface

```mermaid
graph TD
    A["periph/gpio.h"] --> B1["gpio_init()"]
    A --> B2["gpio_read()"]
    A --> B3["gpio_write()"]
    A --> B4["gpio_set()/clear()"]
    A --> B5["gpio_irq_enable()"]
    
    B1 --> C1["ESP32 Implementation"]
    B1 --> C2["SAM0 Implementation"]
    B1 --> C3["Native Implementation"]
    
    B2 --> C1
    B2 --> C2
    B2 --> C3
    
    C1 --> D1["hardware_gpio_registers"]
    C2 --> D2["port_registers"]
    C3 --> D3["simulated_gpio"]
```

Sources: [cpu/sam0_common/periph/gpio.c:157-193](). [cpu/esp32/include/periph_cpu.h:70-90]().

### UART Interface

```mermaid
graph TD
    A["periph/uart.h"] --> B1["uart_init()"]
    A --> B2["uart_write()"]
    A --> B3["uart_poweron()/off()"]
    
    B1 --> C1["ESP32 Implementation"]
    B1 --> C2["SAM0 Implementation"]
    B1 --> C3["Native Implementation"]
    
    C2 --> D1["sercom_usart_configuration"]
    C3 --> D2["file_descriptors"]
```

Sources: [cpu/sam0_common/periph/uart.c:179-299](). [cpu/native/syscalls.c:165-193]().

## Configuration System

Hardware configurations in RIOT OS are managed through various mechanisms:

### Board and CPU Configuration

```mermaid
graph LR
    A["Application Makefile"] --> B["RIOT Build System"]
    B --> C1["Board Configuration"]
    B --> C2["CPU Configuration"]
    
    C1 --> D1["Board-specific Peripherals"]
    C1 --> D2["Pin Mappings"]
    
    C2 --> E1["CPU-specific Features"]
    C2 --> E2["Peripheral Implementations"]
    
    D1 --> F["Final Binary"]
    D2 --> F
    E1 --> F
    E2 --> F
```

Sources: [cpu/esp32/Makefile.include:1-30](). [cpu/sam0_common/Makefile.features:1-30](). [cpu/native/Makefile.include:1-30]().

### ESP32 Configuration Example

```
# ESP32 specific configurations
FLASH_MODE=dio                 # Flash mode (dio/dout/qio/qout)
FLASH_FREQ=80m                 # Flash frequency (40m/80m/120m)
FLASH_SIZE=4                   # Flash size in MB
CPU_ARCH=xtensa               # Architecture (xtensa/rv32)
FEATURES_PROVIDED=periph_gpio  # Provided features
```

Sources: [cpu/esp32/Makefile.features:1-30](). [cpu/esp32/Makefile.include:12-30]().

## Flashing and Debugging Tools

RIOT OS includes tools for flashing and debugging different hardware platforms:

### ESP32 Toolchain

The ESP32 toolchain includes specialized tools for building, flashing, and debugging ESP32 devices:

```
# ESP32 toolchain components
ESP32_GCC_RELEASE="esp-14.2.0_20241119"
ESP32_OPENOCD_VERSION="v0.12.0-esp32-20241016"
ESP32_QEMU_VERSION="esp-develop-9.0.0-20240606"
```

Sources: [dist/tools/esptools/install.sh:1-30](). [dist/tools/esptools/export.sh:1-30]().

## Conclusion

RIOT OS provides a comprehensive hardware support system with a layered architecture that enables portability across different platforms while still allowing access to platform-specific features. The hardware abstraction layer provides a consistent API for peripheral access, while platform-specific implementations handle the details of interacting with the hardware.

The supported platforms include a wide range of microcontrollers like the ESP32 family and SAM0 family, as well as a Native CPU implementation for development and testing on desktop systems. Each platform has specific features and configurations, but the unified API allows applications to be written in a portable manner.

Sources: [cpu/esp32/doc.txt:80-150](). [cpu/sam0_common/periph_cpu_common.h:30-60](). [cpu/native/include/cpu.h:1-30]().

---

# Page: Native Platform

# Native Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu/native/Makefile](cpu/native/Makefile)
- [cpu/native/Makefile.include](cpu/native/Makefile.include)
- [cpu/native/include/c11_atomics_compat_cpu.hpp](cpu/native/include/c11_atomics_compat_cpu.hpp)
- [cpu/native/include/cpu.h](cpu/native/include/cpu.h)
- [cpu/native/include/native_internal.h](cpu/native/include/native_internal.h)
- [cpu/native/include/util/ucontext.h](cpu/native/include/util/ucontext.h)
- [cpu/native/mtd/Makefile](cpu/native/mtd/Makefile)
- [cpu/native/netdev_tap/Makefile](cpu/native/netdev_tap/Makefile)
- [cpu/native/socket_zep/Makefile](cpu/native/socket_zep/Makefile)
- [cpu/native/startup.c](cpu/native/startup.c)
- [cpu/native/syscalls.c](cpu/native/syscalls.c)
- [sys/shell/Makefile](sys/shell/Makefile)

</details>



The Native Platform is RIOT's CPU implementation for running RIOT OS on Linux and BSD host systems. It enables development, testing, and debugging of RIOT applications without physical hardware by emulating CPU functionality through host operating system facilities.

For information about other platform implementations, see [ESP32 Platform](#5.2). For radio driver integration with the native platform, see [Radio Drivers](#5.3).

## Purpose and Scope

The native platform allows RIOT to execute as a regular user-space process on Linux and BSD systems. It provides:

- **Development Environment**: Test RIOT applications on developer workstations without hardware
- **Syscall Emulation**: Wraps host system calls to maintain RIOT's threading semantics
- **Context Switching**: Uses `ucontext` to implement cooperative multithreading
- **Signal-based Interrupts**: Translates POSIX signals into RIOT interrupt events
- **Hardware Simulation**: Supports virtual network interfaces (TAP), file-backed storage (MTD, EEPROM), and CAN/SPI/GPIO via Linux device files

Sources: [cpu/native/include/cpu.h:9-17](), [cpu/native/syscalls.c:1-16]()

## Architecture Overview

### System Components

```mermaid
graph TB
    subgraph "RIOT Application Space"
        APP["Application Code"]
        KERNEL["RIOT Kernel"]
        THREADS["Thread Scheduler"]
    end
    
    subgraph "Native CPU Implementation"
        SYSCALL_WRAP["Syscall Wrappers<br/>_native_syscall_enter/leave"]
        CTX_SWITCH["Context Switching<br/>ucontext_t management"]
        SIG_HANDLER["Signal Handlers<br/>_native_sig_set"]
        STARTUP["Startup Logic<br/>startup()"]
    end
    
    subgraph "Host OS Interface"
        LIBC["Host libc<br/>real_read/write/malloc"]
        SIGNALS["POSIX Signals<br/>SIGUSR1, etc"]
        UCONTEXT["ucontext API<br/>swapcontext/makecontext"]
    end
    
    subgraph "Native Peripherals"
        TAP["netdev_tap"]
        MTD["mtd_native"]
        UART["tty_uart"]
        VFS["native_vfs"]
    end
    
    APP --> KERNEL
    KERNEL --> THREADS
    THREADS --> CTX_SWITCH
    
    KERNEL --> SYSCALL_WRAP
    SYSCALL_WRAP --> LIBC
    
    CTX_SWITCH --> UCONTEXT
    SIG_HANDLER --> SIGNALS
    
    STARTUP -.initializes.-> SYSCALL_WRAP
    STARTUP -.initializes.-> SIG_HANDLER
    STARTUP -.initializes.-> TAP
    STARTUP -.initializes.-> MTD
    
    TAP --> LIBC
    MTD --> LIBC
    UART --> LIBC
    VFS --> LIBC
```

Sources: [cpu/native/include/native_internal.h:60-332](), [cpu/native/syscalls.c:56-88](), [cpu/native/startup.c:462-734]()

### Key Design Principles

| Principle | Implementation | Purpose |
|-----------|---------------|---------|
| **Syscall Atomicity** | `_native_pending_syscalls` counter | Prevents context switches during host system calls |
| **Signal-based IRQs** | `_native_sig_set` and handlers | Converts POSIX signals to RIOT interrupts |
| **User/ISR Context Separation** | `_native_isr_context` and `_native_user_context()` | Maintains RIOT's interrupt model |
| **Real Function Delegation** | `real_*` function pointers via `dlsym()` | Allows wrapping without infinite recursion |

Sources: [cpu/native/syscalls.c:56-88](), [cpu/native/include/native_internal.h:159-204]()

## Startup and Initialization

### Startup Flow

```mermaid
sequenceDiagram
    participant HOST as Host OS
    participant STARTUP as startup()
    participant SYSCALLS as _native_init_syscalls()
    participant INIT as Init Array
    participant CPU as native_cpu_init()
    participant KERNEL as kernel_init()
    
    HOST->>STARTUP: Execute constructor
    STARTUP->>SYSCALLS: Initialize syscall pointers
    Note over SYSCALLS: dlsym(RTLD_NEXT, "read")<br/>dlsym(RTLD_NEXT, "write")<br/>etc.
    STARTUP->>STARTUP: Parse cmdline args
    STARTUP->>STARTUP: Setup stdin/stdout/stderr
    STARTUP->>INIT: Call remaining constructors
    Note over INIT: Execute __init_array_start<br/>through __init_array_end
    STARTUP->>CPU: Initialize native CPU
    STARTUP->>KERNEL: Enter RIOT kernel
    Note over KERNEL: Never returns
```

The `startup()` function is declared with the `__attribute__((constructor))` annotation, making it execute before `main()`. This allows native to intercept program initialization.

Sources: [cpu/native/startup.c:462-734](), [cpu/native/syscalls.c:465-529]()

### Initialization Functions

**`_native_init_syscalls()`** [cpu/native/syscalls.c:465-529]()
- Uses `dlsym(RTLD_NEXT, ...)` to get real libc function pointers
- Stores them in `real_*` globals (e.g., `real_read`, `real_write`, `real_malloc`)
- Enables syscall wrappers to call actual host functions without recursion

**`startup()`** [cpu/native/startup.c:462-734]()
- Parses command-line arguments for device configuration
- Sets up I/O redirection (`_native_input()`, `_native_log_output()`)
- Supports daemonization with `-d` flag
- Executes remaining C++ constructors from `__init_array`
- Initializes peripherals (TAP interfaces, MTD devices, UART TTYs)
- Calls `kernel_init()` which never returns

### Command-line Argument Processing

```mermaid
graph LR
    CMDLINE["Command Line Args"]
    GETOPT["getopt_long()"]
    
    CMDLINE --> GETOPT
    
    GETOPT --> ID["-i: Set _native_id"]
    GETOPT --> SEED["-s: Set RNG seed"]
    GETOPT --> DAEMON["-d: Daemonize"]
    GETOPT --> TAP["-w: TAP interface"]
    GETOPT --> MTD["-m: MTD file"]
    GETOPT --> UART["-c: UART TTY"]
    GETOPT --> GPIO["-g: GPIO chip"]
    GETOPT --> CAN["-n: CAN interface"]
    GETOPT --> ZEP["-z: ZEP endpoint"]
    GETOPT --> SPI["-p: SPI device"]
    
    ID --> NATIVE_ID["_native_id"]
    SEED --> RNG["_native_rng_seed<br/>_native_rng_mode"]
    DAEMON --> DAEMONIZE["daemonize()"]
    TAP --> TAPPARAMS["netdev_tap_params[]"]
    MTD --> MTDDEV["mtd_dev_get(0)->fname"]
    UART --> TTYUART["tty_uart_setup()"]
```

Sources: [cpu/native/startup.c:121-152](), [cpu/native/startup.c:534-645]()

## System Call Wrapping

### Syscall Lifecycle

System calls in native are wrapped to ensure that RIOT thread scheduling does not occur during host OS operations. This maintains consistency between RIOT's threading model and the host OS.

```mermaid
graph TB
    RIOT_CODE["RIOT Code<br/>Calls malloc/read/write"]
    
    WRAPPER_ENTER["_native_syscall_enter()<br/>++_native_pending_syscalls"]
    
    REAL_CALL["real_malloc()<br/>real_read()<br/>real_write()"]
    
    WRAPPER_LEAVE["_native_syscall_leave()<br/>--_native_pending_syscalls"]
    
    CHECK{"Pending signals?<br/>!_native_in_isr?<br/>_native_pending_syscalls==0?<br/>IRQs enabled?"}
    
    HANDLE_SIG["swapcontext to ISR<br/>_native_call_sig_handlers_and_switch()"]
    
    RETURN["Return to RIOT Code"]
    
    RIOT_CODE --> WRAPPER_ENTER
    WRAPPER_ENTER --> REAL_CALL
    REAL_CALL --> WRAPPER_LEAVE
    WRAPPER_LEAVE --> CHECK
    CHECK -->|Yes| HANDLE_SIG
    CHECK -->|No| RETURN
    HANDLE_SIG --> RETURN
```

Sources: [cpu/native/syscalls.c:56-88]()

### Wrapped Functions

**Memory Management** [cpu/native/syscalls.c:93-160]()
- `malloc()`, `free()`, `calloc()`, `realloc()`
- Only wrapped when not using TLSF or when using Valgrind
- Dynamically loads real functions via `dlsym()` on first use

**I/O Functions** [cpu/native/syscalls.c:162-282]()
- `_native_read()`, `_native_write()`, `_native_writev()`
- Redirects `STDIN/STDOUT/STDERR` to RIOT's stdio system when applicable
- Other file descriptors use real syscalls

**Formatted I/O** [cpu/native/syscalls.c:226-368]()
- `printf()`, `fprintf()`, `vfprintf()`, `puts()`, `putchar()`
- Implemented using `make_message()` helper and `_native_write()`

### Syscall Enter/Leave Logic

```c
// Pseudocode from cpu/native/syscalls.c:56-88
void _native_syscall_enter(void) {
    _native_pending_syscalls++;
    // Debug output if enabled
}

void _native_syscall_leave(void) {
    _native_pending_syscalls--;
    
    if ((_native_pending_signals > 0) &&
        (_native_in_isr == 0) &&
        (_native_pending_syscalls == 0) &&
        (_native_interrupts_enabled) &&
        (thread_get_active() != NULL))
    {
        _native_in_isr = 1;
        _native_interrupts_enabled = false;
        
        // Make ISR context and switch to it
        _native_isr_context_make(_native_call_sig_handlers_and_switch);
        swapcontext(_native_user_context(), _native_isr_context);
    }
}
```

Sources: [cpu/native/syscalls.c:56-88]()

## Context Management

### Thread Context Structure

Native uses the host OS's `ucontext_t` structure to implement RIOT threads. Each thread's stack pointer (`thread->sp`) points to its `ucontext_t`.

```mermaid
graph TB
    subgraph "RIOT Thread"
        TCB["thread_t"]
        SP["sp (stack pointer)"]
        TCB --> SP
    end
    
    subgraph "Native Context"
        UCONTEXT["ucontext_t"]
        UC_STACK["uc_stack<br/>(stack info)"]
        UC_MCONTEXT["uc_mcontext<br/>(registers)"]
        UC_LINK["uc_link<br/>(next context)"]
        
        UCONTEXT --> UC_STACK
        UCONTEXT --> UC_MCONTEXT
        UCONTEXT --> UC_LINK
    end
    
    subgraph "Context Operations"
        MAKECONTEXT["makecontext()<br/>Set entry point"]
        SWAPCONTEXT["swapcontext()<br/>Switch contexts"]
        GETCONTEXT["getcontext()<br/>Save current"]
        SETCONTEXT["setcontext()<br/>Restore and jump"]
    end
    
    SP -.points to.-> UCONTEXT
    
    MAKECONTEXT -.modifies.-> UC_MCONTEXT
    SWAPCONTEXT -.saves/restores.-> UC_MCONTEXT
```

Sources: [cpu/native/include/native_internal.h:207-265](), [cpu/native/include/util/ucontext.h:1-131]()

### Context Accessor Functions

**`_native_user_context()`** [cpu/native/include/native_internal.h:260-264]()
```c
static inline ucontext_t* _native_user_context(void) {
    return (ucontext_t *)(uintptr_t)thread_get_active()->sp;
}
```
Returns the currently running thread's context.

**`_native_isr_context_make()`** [cpu/native/include/native_internal.h:247-254]()
```c
static inline void _native_isr_context_make(void (*func)(void)) {
    _native_isr_context->uc_stack.ss_sp = _isr_stack;
    _native_isr_context->uc_stack.ss_size = sizeof(_isr_stack);
    _native_isr_context->uc_stack.ss_flags = 0;
    makecontext(_native_isr_context, func, 0);
}
```
Configures the ISR context to execute `func` when switched to.

### 64-bit Context Creation

The `makecontext64()` function works around a limitation in the standard `makecontext()` API, which only accepts `int` arguments. On 64-bit platforms, this truncates pointer arguments.

```mermaid
graph LR
    subgraph "32-bit Platform"
        MC32["makecontext(ctx, func, 1, arg)"]
        FUNC32["func(int arg)"]
        MC32 --> FUNC32
    end
    
    subgraph "64-bit Platform"
        MC64["makecontext(ctx, _start_task_func64, 0)"]
        REG["Set R14=func, R15=arg<br/>(via uc_mcontext)"]
        TRAMP["_start_task_func64()"]
        FUNC64["func(void* arg)"]
        
        MC64 --> REG
        MC64 --> TRAMP
        TRAMP --> FUNC64
    end
```

Sources: [cpu/native/include/util/ucontext.h:86-124]()

**Implementation Details** [cpu/native/include/util/ucontext.h:106-123]()
- On 64-bit: Places function pointer in `R14` register, argument in `R15`
- Entry point is `_start_task_func64` (defined in assembly)
- On 32-bit: Uses standard `makecontext()` with `int` argument

## Signal and Interrupt Handling

### Signal-to-Interrupt Translation

Native translates POSIX signals into RIOT interrupt events. This enables timers, I/O events, and user signals to trigger RIOT's interrupt service routines.

```mermaid
sequenceDiagram
    participant HOST as Host OS
    participant SIG as Signal Handler
    participant PIPE as _signal_pipe_fd
    participant ISR as ISR Context
    participant SCHED as Scheduler
    
    HOST->>SIG: Deliver signal (e.g., SIGALRM)
    Note over SIG: Signal handler runs<br/>in host context
    SIG->>PIPE: Write to pipe
    SIG->>SIG: ++_native_pending_signals
    
    Note over PIPE: Application polls pipe<br/>or syscall_leave checks
    
    PIPE->>ISR: swapcontext to ISR
    Note over ISR: _native_in_isr = 1
    ISR->>ISR: _native_call_sig_handlers_and_switch()
    ISR->>ISR: Call registered handlers
    ISR->>SCHED: cpu_switch_context_exit()
    Note over SCHED: May switch to different thread
```

Sources: [cpu/native/include/native_internal.h:77-150](), [cpu/native/syscalls.c:72-87]()

### Signal Management Functions

**`native_interrupt_init()`**
- Sets up signal handlers for native platform
- Configures `_native_sig_set` with maskable signals
- Registers handlers via `sigaction()`

**`native_register_interrupt()`** [cpu/native/include/native_internal.h:115-122]()
- Associates a RIOT callback with a POSIX signal number
- Example: `native_register_interrupt(SIGUSR1, _reset_handler)` for reset

**`_native_call_sig_handlers_and_switch()`** [cpu/native/include/native_internal.h:135-142]()
- Executed in ISR context
- Processes all pending signals
- Calls registered callbacks
- Exits ISR context via `cpu_switch_context_exit()`

### Interrupt Enable/Disable

| State Variable | Purpose |
|----------------|---------|
| `_native_interrupts_enabled` | Boolean flag indicating if interrupts are allowed |
| `_native_in_isr` | Boolean indicating if currently executing in ISR context |
| `_native_pending_signals` | Count of signals waiting to be processed |
| `_native_pending_syscalls` | Count of active system calls (blocks signal processing) |

Sources: [cpu/native/include/native_internal.h:84-107]()

## Platform-Specific Features

### Network Devices

**TAP Interfaces** [cpu/native/startup.c:58-62]()
- Command-line option: `-w <interface>` for wireless, positional args for wired
- Stored in `netdev_tap_params[]` array
- Each TAP interface creates a virtual network device accessible to RIOT

**ZEP (ZigBee Encapsulation Protocol)** [cpu/native/startup.c:79-83]()
- Command-line option: `-z [<laddr>:<lport>,]<raddr>:<rport>`
- Enables 802.15.4 radio simulation over UDP
- Stored in `socket_zep_params[]` array

### Storage Devices

**MTD (Memory Technology Device)** [cpu/native/startup.c:63-66]()
- Command-line option: `-m <filename>`
- File-backed flash storage simulation
- Configured via `mtd_dev_get(0)->fname`

**EEPROM** [cpu/native/startup.c:84-87]()
- Command-line option: `-M <filename>`
- Persistent EEPROM storage backed by file
- Path stored in `eeprom_file[]`

### Linux Device Integration

**GPIO** [cpu/native/startup.c:73-75]()
- Command-line option: `-g <gpiochip>`
- Maps RIOT GPIO to Linux gpiochip devices
- Example: `-g /dev/gpiochip0` for hardware GPIO access

**SPI** [cpu/native/startup.c:70-72]()
- Command-line option: `-p <bus>:<cs>:<spidev>`
- Maps RIOT SPI bus/CS to Linux spidev
- Example: `-p 0:1:/dev/spidev0.0`

**CAN** [cpu/native/startup.c:67-69]()
- Command-line option: `-n <ifnum>:<ifname>`
- Binds RIOT CAN device to Linux SocketCAN interface
- Stored in `candev_conf[].interface_name`

### TTY UART

Command-line option: `-c <tty>` [cpu/native/startup.c:575-577]()
- Maps RIOT UART to a TTY device
- Can specify multiple times (up to `UART_NUMOF`)
- Enables serial communication with external programs

Sources: [cpu/native/startup.c:271-377](), [cpu/native/Makefile:1-40]()

## Build System Integration

### Toolchain Support

The native platform supports multiple toolchains specified in [cpu/native/Makefile.include:19]():
```makefile
TOOLCHAINS_SUPPORTED = gnu llvm afl
```

- **gnu**: GCC compiler
- **llvm**: Clang compiler  
- **afl**: American Fuzzy Lop (fuzzing)

### Platform Dependencies

**libucontext** [cpu/native/Makefile.include:32-37]()
```makefile
USE_LIBUCONTEXT := $(shell pkg-config libucontext 2> /dev/null && echo 1 || echo 0)
ifeq ($(USE_LIBUCONTEXT),1)
  CFLAGS += $(pkg-config libucontext --cflags) -DUSE_LIBUCONTEXT=1
  LINKFLAGS += $(shell pkg-config libucontext --libs)
endif
```
- Portable ucontext implementation for systems lacking native support
- Detected automatically via `pkg-config`

**Peripheral-specific Libraries** [cpu/native/Makefile.include:1-17]()
```makefile
# SocketCAN for CAN peripherals
ifneq (,$(filter periph_can,$(USEMODULE)))
  LINKFLAGS += -lsocketcan
endif

# Real-time library for timers
ifneq (,$(filter periph_timer,$(USEMODULE)))
  LINKFLAGS += -lrt
endif
```

### Module Structure

The native CPU includes subdirectories for optional features [cpu/native/Makefile:3-35]():

| Directory | Module | Purpose |
|-----------|--------|---------|
| `periph/` | (always) | Peripheral implementations |
| `vfs/` | `native_vfs` | Virtual file system support |
| `netdev_tap/` | `netdev_tap` | TAP network device driver |
| `socket_zep/` | `socket_zep` | ZEP radio simulation |
| `stdio_native/` | `stdio_native` | Native stdio implementation |
| `mtd/` | `mtd_native` | MTD flash simulation |
| `fs/` | `fs_native` | File system simulation |
| `backtrace/` | `backtrace` | Stack backtrace support |
| `cli_eui_provider/` | `native_cli_eui_provider` | EUI-64 provider for ZEP |

Sources: [cpu/native/Makefile:1-40](), [cpu/native/Makefile.include:1-38]()

## Usage Patterns

### Basic Execution

```bash
# Compile for native
make BOARD=native

# Run with default configuration
./bin/native/application.elf

# Run with specific network configuration
./bin/native/application.elf tap0 -z 127.0.0.1:17754,127.0.0.1:17755
```

### Development Workflows

**Interactive Debugging**
```bash
# Run with GDB
make BOARD=native all term
gdb bin/native/application.elf

# Run with Valgrind for memory checking
make BOARD=native VALGRIND=1
valgrind ./bin/native/application.elf
```

**Daemonization** [cpu/native/startup.c:220-246]()
```bash
# Run as background daemon
./bin/native/application.elf -d

# Daemon automatically:
# - Forks to background
# - Redirects stdio to files in /tmp
# - Detaches from terminal
# - Prints PID before exiting parent
```

**I/O Redirection** [cpu/native/startup.c:160-218]()
```bash
# Redirect stderr to file
./bin/native/application.elf -e

# Keep stderr to console (override daemon default)
./bin/native/application.elf -d -E

# Redirect stdout to file
./bin/native/application.elf -o
```

Sources: [cpu/native/startup.c:271-377]()

---

# Page: ESP32 Platform

# ESP32 Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu/esp32/Kconfig](cpu/esp32/Kconfig)
- [cpu/esp32/Kconfig.common](cpu/esp32/Kconfig.common)
- [cpu/esp32/Kconfig.esp32](cpu/esp32/Kconfig.esp32)
- [cpu/esp32/Kconfig.esp32c3](cpu/esp32/Kconfig.esp32c3)
- [cpu/esp32/Kconfig.esp32s2](cpu/esp32/Kconfig.esp32s2)
- [cpu/esp32/Kconfig.esp32s3](cpu/esp32/Kconfig.esp32s3)
- [cpu/esp32/Kconfig.esp32x](cpu/esp32/Kconfig.esp32x)
- [cpu/esp32/Makefile](cpu/esp32/Makefile)
- [cpu/esp32/Makefile.dep](cpu/esp32/Makefile.dep)
- [cpu/esp32/Makefile.features](cpu/esp32/Makefile.features)
- [cpu/esp32/Makefile.include](cpu/esp32/Makefile.include)
- [cpu/esp32/esp_ztimer.c](cpu/esp32/esp_ztimer.c)
- [cpu/esp32/include/adc_arch.h](cpu/esp32/include/adc_arch.h)
- [cpu/esp32/include/adc_arch_private.h](cpu/esp32/include/adc_arch_private.h)
- [cpu/esp32/include/can_esp.h](cpu/esp32/include/can_esp.h)
- [cpu/esp32/include/gpio_arch.h](cpu/esp32/include/gpio_arch.h)
- [cpu/esp32/include/irq_arch.h](cpu/esp32/include/irq_arch.h)
- [cpu/esp32/include/periph_cpu.h](cpu/esp32/include/periph_cpu.h)
- [cpu/esp32/include/periph_cpu_esp32.h](cpu/esp32/include/periph_cpu_esp32.h)
- [cpu/esp32/include/periph_cpu_esp32c3.h](cpu/esp32/include/periph_cpu_esp32c3.h)
- [cpu/esp32/include/periph_cpu_esp32s2.h](cpu/esp32/include/periph_cpu_esp32s2.h)
- [cpu/esp32/include/periph_cpu_esp32s3.h](cpu/esp32/include/periph_cpu_esp32s3.h)
- [cpu/esp32/include/sdkconfig.h](cpu/esp32/include/sdkconfig.h)
- [cpu/esp32/include/sdkconfig_esp32.h](cpu/esp32/include/sdkconfig_esp32.h)
- [cpu/esp32/include/sdkconfig_esp32c3.h](cpu/esp32/include/sdkconfig_esp32c3.h)
- [cpu/esp32/include/sdkconfig_esp32s2.h](cpu/esp32/include/sdkconfig_esp32s2.h)
- [cpu/esp32/include/sdkconfig_esp32s3.h](cpu/esp32/include/sdkconfig_esp32s3.h)
- [cpu/esp32/irq_arch.c](cpu/esp32/irq_arch.c)
- [cpu/esp32/periph/Kconfig](cpu/esp32/periph/Kconfig)
- [cpu/esp32/periph/adc.c](cpu/esp32/periph/adc.c)
- [cpu/esp32/periph/adc_arch_esp32h2.c](cpu/esp32/periph/adc_arch_esp32h2.c)
- [cpu/esp32/periph/adc_arch_esp32s3.c](cpu/esp32/periph/adc_arch_esp32s3.c)
- [cpu/esp32/periph/can.c](cpu/esp32/periph/can.c)
- [cpu/esp32/periph/dac.c](cpu/esp32/periph/dac.c)
- [cpu/esp32/periph/gpio.c](cpu/esp32/periph/gpio.c)
- [cpu/esp32/periph/gpio_arch_esp32h2.c](cpu/esp32/periph/gpio_arch_esp32h2.c)
- [cpu/esp32/periph/gpio_arch_esp32s3.c](cpu/esp32/periph/gpio_arch_esp32s3.c)
- [cpu/esp32/periph/i2c_hw.c](cpu/esp32/periph/i2c_hw.c)
- [cpu/esp32/periph/pm.c](cpu/esp32/periph/pm.c)
- [cpu/esp32/periph/pwm.c](cpu/esp32/periph/pwm.c)
- [cpu/esp32/periph/rtt.c](cpu/esp32/periph/rtt.c)
- [cpu/esp32/periph/rtt_hw_rtc.c](cpu/esp32/periph/rtt_hw_rtc.c)
- [cpu/esp32/periph/rtt_hw_sys.c](cpu/esp32/periph/rtt_hw_sys.c)
- [cpu/esp32/periph/spi.c](cpu/esp32/periph/spi.c)
- [cpu/esp32/periph/timer.c](cpu/esp32/periph/timer.c)
- [cpu/esp32/periph/uart.c](cpu/esp32/periph/uart.c)
- [cpu/esp32/startup.c](cpu/esp32/startup.c)
- [cpu/esp32/stdatomic.c](cpu/esp32/stdatomic.c)
- [cpu/esp32/syscalls.c](cpu/esp32/syscalls.c)
- [cpu/esp32/usb_reset.c](cpu/esp32/usb_reset.c)
- [cpu/esp8266/include/gpio_arch.h](cpu/esp8266/include/gpio_arch.h)
- [cpu/esp_common/include/gpio_arch_common.h](cpu/esp_common/include/gpio_arch_common.h)
- [cpu/esp_common/periph/i2c_sw.c](cpu/esp_common/periph/i2c_sw.c)
- [cpu/esp_common/periph/uart.c](cpu/esp_common/periph/uart.c)

</details>



This document describes RIOT's support for the ESP32 family of System-on-Chips (SoCs) from Espressif Systems. It covers the integration architecture with ESP-IDF (Espressif IoT Development Framework), platform-specific initialization, memory configuration, and peripheral driver implementations.

For information about radio driver architecture including ESP32 WiFi/BLE capabilities, see [Radio Drivers](#5.3). For general hardware abstraction concepts, see [Hardware Support](#5).

## Platform Overview

RIOT supports multiple ESP32 SoC families spanning two CPU architectures:

| CPU Family | Architecture | Core | Features |
|------------|-------------|------|----------|
| ESP32 | Xtensa | LX6 | WiFi, BLE, Dual-core capable (RIOT uses single core) |
| ESP32-S2 | Xtensa | LX7 | WiFi, USB OTG |
| ESP32-S3 | Xtensa | LX7 | WiFi, BLE, USB OTG |
| ESP32-C3 | RISC-V | RV32IMC | WiFi, BLE |
| ESP32-C6 | RISC-V | RV32IMAC | WiFi, BLE, IEEE 802.15.4 |
| ESP32-H2 | RISC-V | RV32IMAC | BLE, IEEE 802.15.4 |

All variants operate in single-core mode within RIOT, even though some SoCs have dual-core capability. This simplifies the threading model and reduces complexity.

**Sources:** [cpu/esp32/Kconfig:1-46](), [cpu/esp32/Makefile.features:1-80]()

### Architecture Detection and Configuration

```mermaid
graph TB
    CPU_FAM["CPU_FAM<br/>(esp32, esp32s3, etc.)"]
    
    CPU_FAM -->|"esp32, esp32s2, esp32s3"| XTENSA["CPU_ARCH = xtensa"]
    CPU_FAM -->|"esp32c3, esp32c6, esp32h2"| RISCV["CPU_ARCH = rv32"]
    
    XTENSA --> XTENSA_LX6["ESP32:<br/>CPU_CORE = xtensa-lx6"]
    XTENSA --> XTENSA_LX7["ESP32-S2/S3:<br/>CPU_CORE = xtensa-lx7"]
    
    RISCV --> RV32IMC["ESP32-C3:<br/>CPU_CORE = rv32imc"]
    RISCV --> RV32IMAC["ESP32-C6/H2:<br/>CPU_CORE = rv32imac"]
    
    XTENSA_LX6 --> TOOLCHAIN_X["TARGET_ARCH =<br/>xtensa-esp32-elf"]
    XTENSA_LX7 --> TOOLCHAIN_X
    RV32IMC --> TOOLCHAIN_R["TARGET_ARCH =<br/>riscv32-esp-elf"]
    RV32IMAC --> TOOLCHAIN_R
```

**Sources:** [cpu/esp32/Makefile.features:1-18](), [cpu/esp32/Makefile.include:114-120]()

## ESP-IDF Integration Architecture

RIOT integrates with ESP-IDF to leverage Espressif's hardware abstraction layers (HAL) and ROM code while maintaining RIOT's own kernel and driver model.

### Integration Layers

```mermaid
graph TB
    subgraph "RIOT Layer"
        RIOT_PERIPH["RIOT Peripheral Drivers<br/>periph/gpio.c, periph/uart.c, etc."]
        RIOT_KERNEL["RIOT Kernel<br/>thread, mutex, msg"]
        RIOT_SYS["RIOT syscalls.c<br/>System Call Tables"]
    end
    
    subgraph "Adaptation Layer"
        GPIO_ARCH["gpio_arch.h"]
        IRQ_ARCH["irq_arch.c<br/>Interrupt Routing"]
        STARTUP["startup.c<br/>System Initialization"]
    end
    
    subgraph "ESP-IDF HAL"
        HAL_GPIO["hal/gpio_hal.h"]
        HAL_UART["hal/uart_ll.h"]
        HAL_SPI["hal/spi_hal.h"]
        HAL_TIMER["hal/timer_hal.h"]
    end
    
    subgraph "ESP-IDF Low-Level"
        SOC_CAPS["soc/soc_caps.h<br/>Chip Capabilities"]
        SOC_REG["soc/gpio_struct.h<br/>Register Definitions"]
        ROM["ROM Functions<br/>esp_rom_*"]
    end
    
    subgraph "ESP32 SDK Package"
        ESP_SDK["esp32_sdk<br/>$(ESP32_SDK_DIR)"]
    end
    
    RIOT_PERIPH --> GPIO_ARCH
    RIOT_PERIPH --> HAL_GPIO
    RIOT_PERIPH --> HAL_UART
    
    GPIO_ARCH --> HAL_GPIO
    IRQ_ARCH --> HAL_TIMER
    STARTUP --> ROM
    
    HAL_GPIO --> SOC_REG
    HAL_UART --> SOC_CAPS
    HAL_SPI --> SOC_REG
    
    SOC_CAPS --> ESP_SDK
    SOC_REG --> ESP_SDK
    ROM --> ESP_SDK
    
    RIOT_SYS -.provides.-> ROM
```

The integration uses ESP-IDF primarily for:
- **Hardware Abstraction Layer (HAL)**: Low-level register access and timing-critical operations
- **ROM Functions**: Pre-compiled routines in chip ROM (UART, timing, etc.)
- **SoC Capabilities**: Compile-time feature detection via `soc/soc_caps.h`

RIOT provides its own:
- **Threading and Scheduling**: Independent of ESP-IDF's FreeRTOS
- **Peripheral APIs**: Standard RIOT interfaces backed by ESP-IDF HAL
- **System Calls**: Custom implementation in `syscalls.c`

**Sources:** [cpu/esp32/Makefile.include:137-178](), [cpu/esp32/include/sdkconfig.h:1-31](), [cpu/esp32/syscalls.c:236-304]()

### ESP-IDF Component Usage

The build system selectively includes ESP-IDF components based on enabled modules:

```mermaid
graph LR
    subgraph "RIOT Modules"
        ESP_BLE["esp_ble"]
        ESP_WIFI["esp_wifi_any"]
        ESP_SPI_RAM["esp_spi_ram"]
        PERIPH_SDMMC["periph_sdmmc"]
    end
    
    subgraph "ESP-IDF Components"
        BT["components/bt"]
        WIFI["components/esp_wifi"]
        PSRAM["components/esp_psram"]
        SDMMC["components/sdmmc"]
        PHY["components/esp_phy"]
    end
    
    subgraph "Binary Libraries"
        LIB_BT["esp32_sdk_lib_bt"]
        LIB_WIFI["esp32_sdk_lib_wifi"]
        LIB_PHY["esp32_sdk_lib_phy"]
    end
    
    ESP_BLE --> BT
    ESP_BLE --> LIB_BT
    ESP_BLE --> LIB_PHY
    
    ESP_WIFI --> WIFI
    ESP_WIFI --> LIB_WIFI
    ESP_WIFI --> LIB_PHY
    
    ESP_SPI_RAM --> PSRAM
    PERIPH_SDMMC --> SDMMC
```

**Sources:** [cpu/esp32/Makefile.dep:19-31](), [cpu/esp32/Makefile.dep:55-77](), [cpu/esp32/Makefile.include:180-266]()

## Build System Configuration

### Flash and RAM Configuration

Each ESP32 variant has specific flash and RAM parameters configured in the build system:

```mermaid
graph TB
    CPU_FAM_CHECK{CPU_FAM?}
    
    CPU_FAM_CHECK -->|esp32| ESP32_CFG["FLASH_MODE = dout<br/>FLASH_FREQ = 40m<br/>RAM_LEN = 176K (or 120K if BLE)<br/>RAM_START = 0x3FFB0000<br/>BOOTLOADER_POS = 0x1000"]
    
    CPU_FAM_CHECK -->|esp32s2| ESP32S2_CFG["FLASH_MODE = qio<br/>FLASH_FREQ = 80m<br/>RAM_LEN = 176K<br/>RAM_START = 0x3FFB4000<br/>BOOTLOADER_POS = 0x1000"]
    
    CPU_FAM_CHECK -->|esp32s3| ESP32S3_CFG["FLASH_MODE = dio<br/>FLASH_FREQ = 80m<br/>RAM_LEN = 264K<br/>RAM_START = 0x3FC88000<br/>BOOTLOADER_POS = 0x0000"]
    
    CPU_FAM_CHECK -->|esp32c3| ESP32C3_CFG["FLASH_MODE = dio<br/>FLASH_FREQ = 80m<br/>RAM_LEN = 320K<br/>RAM_START = 0x3FC80000<br/>BOOTLOADER_POS = 0x0000"]
    
    CPU_FAM_CHECK -->|esp32c6| ESP32C6_CFG["FLASH_MODE = dio<br/>FLASH_FREQ = 80m<br/>RAM_LEN = 441K<br/>RAM_START = 0x40800000<br/>BOOTLOADER_POS = 0x0000"]
    
    CPU_FAM_CHECK -->|esp32h2| ESP32H2_CFG["FLASH_MODE = dio<br/>FLASH_FREQ = 48m<br/>RAM_LEN = 250K<br/>RAM_START = 0x40800000<br/>BOOTLOADER_POS = 0x0000"]
```

RAM configuration accounts for cache usage and, on ESP32, potential sharing with the Bluetooth controller. The linker scripts `memory.ld` and `sections.ld` are generated at build time from templates using these parameters.

**Sources:** [cpu/esp32/Makefile.include:12-75](), [cpu/esp32/Makefile.include:475-482]()

### Pseudomodules and Module Dependencies

The ESP32 platform defines numerous pseudomodules for optional features:

| Pseudomodule | Purpose |
|--------------|---------|
| `esp_ble` | Enable BLE radio interface |
| `esp_bootloader` | Include custom bootloader |
| `esp_gdbstub` | Enable GDB stub for debugging |
| `esp_hw_counter` | Use hardware performance counters (Xtensa only) |
| `esp_i2c_hw` | Use hardware I2C controller (default: software bitbang) |
| `esp_spi_ram` | Enable external SPI RAM support |
| `esp_wifi_enterprise` | Enable WPA2 Enterprise WiFi |

Dependencies are automatically resolved. For example, enabling `esp_ble` triggers:

```mermaid
graph TD
    USER["User enables<br/>esp_ble"]
    
    USER --> ESP_BLE["USEMODULE += esp_ble"]
    
    ESP_BLE --> FEAT_REQ["FEATURES_REQUIRED += esp_ble"]
    ESP_BLE --> IDF_BLE["USEMODULE += esp_idf_ble"]
    ESP_BLE --> IDF_NVS["USEMODULE += esp_idf_nvs_flash"]
    ESP_BLE --> IDF_PHY["USEMODULE += esp_idf_phy"]
    
    IDF_NVS --> MBEDTLS["USEPKG += mbedtls"]
    IDF_NVS --> IDF_SPI_FLASH["USEMODULE += esp_idf_spi_flash"]
    
    ESP_BLE --> LIB_PHY["USEPKG += esp32_sdk_lib_phy"]
    ESP_BLE --> LIB_BT["USEPKG += esp32_sdk_lib_bt_$(CPU_FAM)"]
```

**Sources:** [cpu/esp32/Makefile.include:122-135](), [cpu/esp32/Makefile.dep:19-31](), [cpu/esp32/Makefile.dep:83-90]()

### Linker Configuration

The linker process uses multiple linker scripts from ESP-IDF:

```mermaid
graph LR
    subgraph "Generated"
        MEM_LD["memory.ld<br/>(generated from .in)"]
        SEC_LD["sections.ld<br/>(generated from .in)"]
    end
    
    subgraph "ESP-IDF ROM Scripts"
        ROM_LD["$(CPU_FAM).rom.ld"]
        ROM_API["$(CPU_FAM).rom.api.ld"]
        ROM_LIBGCC["$(CPU_FAM).rom.libgcc.ld"]
        ROM_NEWLIB["$(CPU_FAM).rom.newlib.ld"]
    end
    
    subgraph "ESP-IDF SoC Scripts"
        PERIPH_LD["$(CPU_FAM).peripherals.ld"]
    end
    
    LINK["Linker<br/>(xtensa-esp32-elf-ld<br/>or riscv32-esp-elf-ld)"]
    
    MEM_LD --> LINK
    SEC_LD --> LINK
    ROM_LD --> LINK
    ROM_API --> LINK
    ROM_LIBGCC --> LINK
    ROM_NEWLIB --> LINK
    PERIPH_LD --> LINK
    
    LINK --> ELF["ELFFILE<br/>(application.elf)"]
```

ROM linker scripts define symbols for functions pre-compiled in the chip's ROM, reducing flash usage.

**Sources:** [cpu/esp32/Makefile.include:347-386](), [cpu/esp32/Makefile.include:470-482]()

## System Startup and Initialization

### Boot Sequence

The ESP32 boot sequence involves multiple stages from hardware reset to RIOT kernel start:

```mermaid
graph TB
    RESET["Hardware Reset"]
    
    RESET --> BOOT1["1st Stage Bootloader<br/>(ROM)"]
    BOOT1 --> BOOT2["2nd Stage Bootloader<br/>(Optional: bootloader.bin)"]
    BOOT2 --> ENTRY["Entry Point:<br/>g_startup_fn[0] =<br/>system_startup_cpu0()"]
    
    ENTRY --> PUF["Optional: PUF SRAM Init<br/>puf_sram_init()"]
    PUF --> HEAP_INIT["ESP-IDF Heap Init<br/>heap_caps_init()"]
    HEAP_INIT --> SYSCALL_INIT["System Call Tables<br/>syscalls_init()"]
    SYSCALL_INIT --> UART_INIT["UART System Init<br/>uart_system_init()"]
    UART_INIT --> STDIO["Early STDIO<br/>early_init()"]
    
    STDIO --> RTC_CHECK["Check Reset Reason<br/>rtc_get_reset_reason()"]
    RTC_CHECK --> TIMER_INIT["ESP Timer Early Init<br/>esp_timer_early_init()"]
    TIMER_INIT --> SYS_INIT["System Init<br/>system_init()"]
    
    SYS_INIT --> CACHE["Enable Flash Cache<br/>Cache_Read_Enable()"]
    CACHE --> ISR_STACK["ISR Stack Init<br/>thread_isr_stack_init()"]
    ISR_STACK --> EXCEPTIONS["Exception Handlers<br/>init_exceptions()"]
    EXCEPTIONS --> WDT["Watchdog Init<br/>system_wdt_init()"]
    WDT --> IRQ_INIT["IRQ System Init<br/>esp_irq_init()"]
    
    IRQ_INIT --> PERIPH["Peripheral Init<br/>periph_init()"]
    PERIPH --> BOARD["Board Init<br/>board_init()"]
    BOARD --> EVT_LOOP["ESP Event Loop<br/>esp_event_handler_init()"]
    EVT_LOOP --> KERNEL["Kernel Init<br/>kernel_init()"]
    
    KERNEL --> SCHED["Scheduler Starts<br/>(Never Returns)"]
```

**Sources:** [cpu/esp32/startup.c:138-226](), [cpu/esp32/startup.c:228-352]()

### Critical Initialization Functions

The `system_startup_cpu0()` function coordinates early initialization:

```c
// Key operations in startup.c:138-226
static NORETURN void IRAM system_startup_cpu0(void)
{
    // 1. PUF SRAM initialization (if MODULE_PUF_SRAM)
    puf_sram_init((uint8_t *)&_sheap, SEED_RAM_LEN);
    
    // 2. ESP-IDF heap initialization (if MODULE_ESP_IDF_HEAP)
    heap_caps_init();
    heap_caps_enable_nonos_stack_heaps();
    
    // 3. System call table setup
    syscalls_init();
    
    // 4. UART initialization for all UARTs
    uart_system_init();
    
    // 5. Early STDIO
    esp_rom_output_tx_wait_idle(CONFIG_ESP_CONSOLE_UART_NUM);
    early_init();
    
    // 6. Check reset reason and initialize RTC data if needed
    RESET_REASON reset_reason = rtc_get_reset_reason(PRO_CPU_NUM);
    if (reset_reason == POWERON_RESET || reset_reason == RTCWDT_RTC_RESET) {
        memset(&_rtc_bss_rtc_start, 0, ...);
    }
    
    // 7. ESP timer initialization
    esp_timer_early_init();
    
    // 8. Continue to system_init()
    system_init();
}
```

**Sources:** [cpu/esp32/startup.c:138-226]()

### System Call Table Initialization

RIOT implements ESP-IDF's newlib system call interface to integrate with ROM code:

```mermaid
graph TB
    subgraph "RIOT Implementation"
        MALLOC["_malloc_r()"]
        FREE["_free_r()"]
        OPEN["_open_r()"]
        WRITE["_write_r()"]
        GETTIMEOFDAY["_gettimeofday_r()"]
        LOCK["_lock_*() functions"]
    end
    
    subgraph "System Call Table"
        STUB_TABLE["struct syscall_stub_table<br/>s_stub_table"]
    end
    
    subgraph "ESP-IDF/ROM Usage"
        ROM_PRINTF["ROM printf functions"]
        ROM_MALLOC["ROM-based memory ops"]
        ESP_IDF_COMP["ESP-IDF components"]
    end
    
    MALLOC --> STUB_TABLE
    FREE --> STUB_TABLE
    OPEN --> STUB_TABLE
    WRITE --> STUB_TABLE
    GETTIMEOFDAY --> STUB_TABLE
    LOCK --> STUB_TABLE
    
    STUB_TABLE -.registered.-> ROM_PRINTF
    STUB_TABLE -.registered.-> ROM_MALLOC
    STUB_TABLE -.registered.-> ESP_IDF_COMP
```

The `syscalls_init_arch()` function sets up pointers to RIOT's system call implementations:

**Sources:** [cpu/esp32/syscalls.c:236-304](), [cpu/esp32/syscalls.c:406-467]()

## Memory Architecture

### Memory Regions

ESP32 SoCs have complex memory layouts with different characteristics:

| Region | ESP32 Example | Purpose | Characteristics |
|--------|---------------|---------|-----------------|
| IRAM | 0x40080000 - 0x400A0000 | Instruction RAM | Fast, directly executable |
| DRAM | 0x3FFB0000 - 0x3FFF0000 | Data RAM | Fast, data storage |
| Flash | 0x3F400000 (via cache) | Program storage | Large, cached |
| RTC RAM | 0x50000000 (varies) | RTC memory | Retained in deep sleep |
| External RAM | Configured | PSRAM | Large, slower |

The `IRAM_ATTR` and `DRAM_ATTR` macros place functions/data in specific regions:

```c
// Example from startup.c
static NORETURN void IRAM system_startup_cpu0(void)

// This ensures the function is in IRAM for fast execution
// and availability before flash cache is enabled
```

**Sources:** [cpu/esp32/Makefile.include:36-75]()

### Watchdog Timer System

ESP32 has multiple watchdog timers that must be managed:

```mermaid
graph TB
    subgraph "Watchdog Configuration"
        MWDT["Main Watchdog (MWDT)<br/>Timer Group 0"]
        RWDT["RTC Watchdog (RWDT)"]
    end
    
    subgraph "MWDT Stages"
        STAGE0["Stage 0: 2 seconds<br/>Action: Interrupt"]
        STAGE1["Stage 1: 2 seconds<br/>Action: System Reset"]
        STAGE2["Stage 2: Disabled"]
        STAGE3["Stage 3: Disabled"]
    end
    
    MWDT --> STAGE0
    STAGE0 --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    
    STAGE0 -.triggers.-> INT_HANDLER["system_wdt_int_handler()<br/>Feeds watchdog"]
    
    FEED["system_wdt_feed()<br/>Called periodically"]
    FEED -.resets.-> MWDT
```

The watchdog provides a two-stage protection: first an interrupt (allowing feed), then a system reset if not serviced.

**Sources:** [cpu/esp32/syscalls.c:503-545](), [cpu/esp32/syscalls.c:488-494]()

### Time Management

The platform provides microsecond-precision timing through a hardware timer:

```mermaid
graph LR
    subgraph "Timer Configuration"
        TIMER["TIMG0 Timer<br/>sys_timer"]
        CLK_SRC["Clock Source<br/>GPTIMER_CLK_SRC_DEFAULT"]
        PRESCALE["Prescaler<br/>clk_freq / 1 MHz"]
    end
    
    TIMER --> CLK_SRC
    TIMER --> PRESCALE
    
    subgraph "API Functions"
        GET_TIME["system_get_time_64()<br/>Returns microseconds"]
        GET_TIME_MS["system_get_time_ms()<br/>Returns milliseconds"]
    end
    
    GET_TIME -.reads.-> TIMER
    GET_TIME_MS -.reads.-> TIMER
    
    subgraph "Users"
        GETTIMEOFDAY["_gettimeofday_r()"]
        CLOCK_GETTIME["clock_gettime()"]
    end
    
    GETTIMEOFDAY --> GET_TIME
    CLOCK_GETTIME --> GET_TIME
```

**Sources:** [cpu/esp32/syscalls.c:406-467](), [cpu/esp32/syscalls.c:469-483]()

## Peripheral Driver Architecture

### GPIO Implementation

The GPIO driver integrates RIOT's GPIO API with ESP-IDF's HAL:

```mermaid
graph TB
    subgraph "RIOT GPIO API"
        GPIO_INIT["gpio_init(pin, mode)"]
        GPIO_READ["gpio_read(pin)"]
        GPIO_WRITE["gpio_write(pin, val)"]
        GPIO_IRQ["gpio_init_int(...)"]
    end
    
    subgraph "Implementation Paths"
        USE_HAL{MODULE_ESP_IDF_GPIO_HAL?}
    end
    
    GPIO_INIT --> USE_HAL
    GPIO_READ --> USE_HAL
    GPIO_WRITE --> USE_HAL
    
    USE_HAL -->|Yes| HAL_PATH["gpio_hal_context_t<br/>gpio_hal_set_level()"]
    USE_HAL -->|No| REG_PATH["Direct Register Access<br/>GPIO.out_w1ts, GPIO.in"]
    
    GPIO_IRQ --> ESP_ISR["ESP-IDF ISR Service<br/>gpio_install_isr_service()"]
    ESP_ISR --> ESP_HANDLER["gpio_isr_handler_add(pin, cb, arg)"]
    
    subgraph "Pin Configuration"
        CONFIG["gpio_config_t"]
        PIN_MASK["pin_bit_mask"]
        MODE["mode (input/output/OD)"]
        PULL["pull_up_en, pull_down_en"]
    end
    
    GPIO_INIT --> CONFIG
    CONFIG --> PIN_MASK
    CONFIG --> MODE
    CONFIG --> PULL
```

The driver supports two implementation paths:
1. **ESP-IDF GPIO HAL**: Uses `gpio_hal_context_t` and HAL functions
2. **Direct Register Access**: Faster, accesses registers directly

**Sources:** [cpu/esp32/periph/gpio.c:213-274](), [cpu/esp32/periph/gpio.c:359-425](), [cpu/esp32/periph/gpio.c:276-356]()

### UART Driver

The UART driver provides a common implementation for all ESP32 variants:

```mermaid
graph TB
    subgraph "UART Configuration"
        UART_HW["struct uart_hw_t<br/>_uarts[] array"]
        UART0["UART0<br/>Default console"]
        UART1["UART1<br/>Optional"]
        UART2["UART2<br/>Optional"]
    end
    
    UART_HW --> UART0
    UART_HW --> UART1
    UART_HW --> UART2
    
    subgraph "Hardware Access"
        REGS["uart_dev_t* regs<br/>(UART0, UART1, UART2)"]
        LL["Low-Level HAL<br/>uart_ll_*() functions"]
    end
    
    UART0 --> REGS
    REGS --> LL
    
    subgraph "Signal Routing"
        GPIO_MATRIX["GPIO Matrix Routing"]
        TXD["esp_rom_gpio_connect_out_signal()<br/>TXD signal"]
        RXD["esp_rom_gpio_connect_in_signal()<br/>RXD signal"]
    end
    
    LL --> GPIO_MATRIX
    GPIO_MATRIX --> TXD
    GPIO_MATRIX --> RXD
    
    subgraph "Interrupt Handling"
        ISR["_uart_intr_handler()"]
        RX_ISR["RX callback on RXFIFO_FULL"]
    end
    
    LL -.triggers.-> ISR
    ISR --> RX_ISR
```

Key features:
- **Pin flexibility**: GPIOs routed through matrix, not fixed
- **Interrupt-driven RX**: Callback on FIFO threshold
- **Polled TX**: Waits for FIFO space
- **Shared interrupt**: All UARTs share `CPU_INUM_UART`

**Sources:** [cpu/esp_common/periph/uart.c:94-159](), [cpu/esp_common/periph/uart.c:173-222](), [cpu/esp_common/periph/uart.c:289-320]()

### SPI Driver

The SPI driver uses ESP-IDF's HAL for efficient transfers:

```mermaid
graph TB
    subgraph "SPI Bus Descriptor"
        BUS_DESC["struct _spi_bus_t<br/>_spi[] array"]
        HOSTID["spi_host_device_t hostid<br/>(SPI2_HOST, SPI3_HOST)"]
        PERIPH["spi_signal_conn_t* periph"]
        TIMING["spi_hal_timing_conf_t timing"]
        LOCK["mutex_t lock"]
    end
    
    BUS_DESC --> HOSTID
    BUS_DESC --> PERIPH
    BUS_DESC --> TIMING
    BUS_DESC --> LOCK
    
    subgraph "Pin Configuration"
        PINS["GPIO Matrix Routing"]
        SCK["SCK: esp_rom_gpio_connect_out_signal()"]
        MOSI["MOSI: esp_rom_gpio_connect_out_signal()"]
        MISO["MISO: esp_rom_gpio_connect_in_signal()"]
        CS["CS: Software controlled"]
    end
    
    PERIPH --> PINS
    PINS --> SCK
    PINS --> MOSI
    PINS --> MISO
    
    subgraph "Transfer Operations"
        ACQUIRE["spi_acquire()<br/>Configure mode, clock"]
        SET_MODE["spi_ll_master_set_mode()"]
        SET_CLK["spi_ll_set_clk_source()<br/>Calculate timing"]
        TRANSFER["spi_transfer_bytes()"]
        HAL["spi_hal_context_t<br/>HAL operations"]
    end
    
    ACQUIRE --> SET_MODE
    ACQUIRE --> SET_CLK
    TRANSFER --> HAL
    
    HAL -.uses.-> PERIPH
```

The driver supports two SPI controllers (SPI2 and SPI3) on most variants. SPI0/SPI1 are reserved for flash memory.

**Sources:** [cpu/esp32/periph/spi.c:64-100](), [cpu/esp32/periph/spi.c:112-163](), [cpu/esp32/periph/spi.c:294-363]()

### I2C Driver: Software vs Hardware

RIOT provides two I2C implementations for ESP32:

```mermaid
graph TB
    USEMODULE{periph_i2c module?}
    
    USEMODULE --> DEFAULT["Default Path:<br/>esp_i2c_sw"]
    USEMODULE --> HW["Optional:<br/>esp_i2c_hw<br/>(if explicitly enabled)"]
    
    subgraph "Software Implementation"
        SW_BB["Bit-banging<br/>i2c_sw.c"]
        SW_GPIO["GPIO toggling<br/>_i2c_scl_high/low()"]
        SW_DELAY["Timing delays<br/>_i2c_delay()"]
    end
    
    DEFAULT --> SW_BB
    SW_BB --> SW_GPIO
    SW_BB --> SW_DELAY
    
    subgraph "Hardware Implementation"
        HW_HAL["I2C HAL<br/>i2c_hal_context_t"]
        HW_CMD["Command Pipeline<br/>I2C_LL_CMD_*"]
        HW_INT["Interrupt-driven"]
    end
    
    HW --> HW_HAL
    HW_HAL --> HW_CMD
    HW_HAL --> HW_INT
    
    NOTE["Note: Software implementation<br/>used by default due to<br/>hardware reliability issues"]
```

The software implementation is preferred due to known issues with ESP32's I2C hardware implementation, which can exhibit sporadic ACK errors and timeouts.

**Sources:** [cpu/esp32/Makefile.dep:109-120](), [cpu/esp_common/periph/i2c_sw.c:92-261](), [cpu/esp32/periph/i2c_hw.c:14-23]()

### PWM via LEDC

PWM is implemented using the LED Controller (LEDC) peripheral:

```mermaid
graph TB
    subgraph "PWM Device Configuration"
        PWM_CONFIG["pwm_config_t"]
        GROUP["ledc_mode_t group<br/>(LOW_SPEED/HIGH_SPEED)"]
        TIMER["ledc_timer_t timer<br/>(TIMER_0...TIMER_3)"]
        CHANNELS["uint8_t ch_numof<br/>gpio_t* gpios"]
    end
    
    PWM_CONFIG --> GROUP
    PWM_CONFIG --> TIMER
    PWM_CONFIG --> CHANNELS
    
    subgraph "LEDC Channel Groups"
        LS_GROUP["Low-Speed Group<br/>Always available"]
        HS_GROUP["High-Speed Group<br/>(ESP32 only)"]
    end
    
    GROUP --> LS_GROUP
    GROUP --> HS_GROUP
    
    subgraph "PWM Device Mapping"
        PWM0["PWM_DEV(0)<br/>PWM0_GPIOS"]
        PWM1["PWM_DEV(1)<br/>PWM1_GPIOS"]
        PWM2["PWM_DEV(2)<br/>PWM2_GPIOS"]
        PWM3["PWM_DEV(3)<br/>PWM3_GPIOS"]
    end
    
    PWM0 -.maps to.-> LS_GROUP
    PWM1 -.maps to.-> HS_GROUP
    PWM2 -.maps to.-> LS_GROUP
    PWM3 -.maps to.-> HS_GROUP
    
    subgraph "Operations"
        SET["pwm_set(dev, channel, value)"]
        HAL_SET["ledc_hal_set_duty()"]
        UPDATE["ledc_hal_set_sig_out_en()"]
    end
    
    SET --> HAL_SET
    HAL_SET --> UPDATE
```

Each PWM device can have multiple channels (GPIOs), all sharing the same frequency and resolution. Up to 4 PWM devices are supported.

**Sources:** [cpu/esp32/periph/pwm.c:41-80](), [cpu/esp32/include/periph_cpu.h:484-591]()

### ADC Implementation

The ADC driver handles two SAR ADC units with varying channel counts:

```mermaid
graph TB
    subgraph "Board Configuration"
        ADC_GPIOS["ADC_GPIOS macro<br/>(board-specific)"]
        GPIO_LIST["{ GPIO0, GPIO2, GPIO4, ... }"]
    end
    
    ADC_GPIOS --> GPIO_LIST
    
    subgraph "ADC Units"
        ADC1["ADC1<br/>Unit 0"]
        ADC2["ADC2<br/>Unit 1"]
    end
    
    GPIO_LIST -.mapped to.-> ADC1
    GPIO_LIST -.mapped to.-> ADC2
    
    subgraph "Driver Layer"
        ADC_INIT["adc_init(line)"]
        ADC_SAMPLE["adc_sample(line, res)"]
        ADC_ATTEN["adc_set_attenuation(line, atten)"]
    end
    
    ADC_INIT -.configures.-> ADC1
    ADC_INIT -.configures.-> ADC2
    ADC_SAMPLE -.reads.-> ADC1
    ADC_SAMPLE -.reads.-> ADC2
    
    subgraph "ESP-IDF HAL"
        HAL_ONESHOT["adc_oneshot_unit_handle_t"]
        HAL_CALI["adc_cali_handle_t<br/>(calibration)"]
    end
    
    ADC_INIT --> HAL_ONESHOT
    ADC_SAMPLE --> HAL_CALI
    
    subgraph "Attenuation Levels"
        ATTEN_0["0 dB: 0-1.1V"]
        ATTEN_2_5["2.5/3 dB: 0-1.5V"]
        ATTEN_6["6 dB: 0-2.2V"]
        ATTEN_11["11/12 dB: 0-3.3V (default)"]
    end
    
    ADC_ATTEN --> ATTEN_0
    ADC_ATTEN --> ATTEN_2_5
    ADC_ATTEN --> ATTEN_6
    ADC_ATTEN --> ATTEN_11
```

Each ADC channel can have independent attenuation settings to adjust the input voltage range.

**Sources:** [cpu/esp32/include/periph_cpu.h:284-350](), [cpu/esp32/periph/adc.c:1-15]()

## Interrupt System

### Interrupt Allocation

ESP32 uses a fixed interrupt allocation scheme mapping peripheral sources to CPU interrupt numbers:

```mermaid
graph LR
    subgraph "Peripheral Sources"
        GPIO_SRC["ETS_GPIO_INTR_SOURCE"]
        UART0_SRC["ETS_UART0_INTR_SOURCE"]
        I2C0_SRC["ETS_I2C_EXT0_INTR_SOURCE"]
        TIMER_SRC["ETS_TG0_T1_LEVEL_INTR_SOURCE"]
        WDT_SRC["ETS_TG0_WDT_LEVEL_INTR_SOURCE"]
        BLE_SRC["ETS_RWBLE_INTR_SOURCE"]
    end
    
    subgraph "Interrupt Matrix"
        MATRIX["intr_matrix_set(cpu, src, inum)"]
    end
    
    GPIO_SRC --> MATRIX
    UART0_SRC --> MATRIX
    I2C0_SRC --> MATRIX
    TIMER_SRC --> MATRIX
    WDT_SRC --> MATRIX
    BLE_SRC --> MATRIX
    
    subgraph "CPU Interrupts"
        CPU_GPIO["CPU_INUM_GPIO = 2"]
        CPU_UART["CPU_INUM_UART = 13"]
        CPU_I2C["CPU_INUM_I2C = 12"]
        CPU_TIMER["CPU_INUM_TIMER = 22"]
        CPU_WDT["CPU_INUM_WDT = 23"]
        CPU_BLE["CPU_INUM_BLE = 5"]
    end
    
    MATRIX --> CPU_GPIO
    MATRIX --> CPU_UART
    MATRIX --> CPU_I2C
    MATRIX --> CPU_TIMER
    MATRIX --> CPU_WDT
    MATRIX --> CPU_BLE
    
    subgraph "Handlers"
        HANDLER["esp_cpu_intr_set_handler(inum, handler, arg)"]
    end
    
    CPU_GPIO --> HANDLER
    CPU_UART --> HANDLER
    CPU_I2C --> HANDLER
```

Each peripheral interrupt source is routed through the interrupt matrix to a specific CPU interrupt number, then a handler is registered for that CPU interrupt.

**Sources:** [cpu/esp32/irq_arch.c:46-129](), [cpu/esp32/include/irq_arch.h:27-65](), [cpu/esp32/irq_arch.c:177-229]()

### Interrupt Handler Registration

The `esp_intr_alloc()` function provides ESP-IDF compatible interrupt allocation:

```c
// From irq_arch.c:177-229
esp_err_t esp_intr_alloc(int source, int flags, intr_handler_t handler,
                         void *arg, intr_handle_t *ret_handle)
{
    // 1. Find interrupt table entry for source
    for (i = 0; i < IRQ_DATA_TABLE_SIZE; i++) {
        if (_irq_data_table[i].src == source) break;
    }
    
    // 2. Route source to CPU interrupt via matrix
    intr_matrix_set(PRO_CPU_NUM, source, inum);
    
    // 3. Set handler
    esp_cpu_intr_set_handler(inum, handler, arg);
    
    // 4. Configure priority and type
    esp_cpu_intr_set_priority(inum, level);
    esp_cpu_intr_set_type(inum, type);
    
    // 5. Enable interrupt
    esp_cpu_intr_enable(BIT(inum));
}
```

**Sources:** [cpu/esp32/irq_arch.c:177-229]()

## Power Management

The ESP32 platform supports multiple power modes:

| Mode | Description | Wake Sources |
|------|-------------|--------------|
| `ESP_PM_MODEM_SLEEP` | CPU active, RF off | N/A (automatic) |
| `ESP_PM_LIGHT_SLEEP` | CPU paused, RAM retained | GPIO, Timer, UART, etc. |
| `ESP_PM_DEEP_SLEEP` | CPU off, only RTC domain active | GPIO, Timer, ULP |

```mermaid
graph TB
    subgraph "Power Mode Selection"
        PM_SET["pm_set(mode)"]
        LAYERED{MODULE_PM_LAYERED?}
    end
    
    PM_SET --> LAYERED
    
    LAYERED -->|No| SIMPLE["pm_set_lowest()<br/>WFI instruction"]
    LAYERED -->|Yes| MODES{mode?}
    
    MODES -->|ESP_PM_MODEM_SLEEP| MODEM["WiFi stop<br/>WFI"]
    MODES -->|ESP_PM_LIGHT_SLEEP| LIGHT["gpio_pm_sleep_enter()<br/>esp_light_sleep_start()"]
    MODES -->|ESP_PM_DEEP_SLEEP| DEEP["gpio_pm_sleep_enter()<br/>esp_deep_sleep_start()"]
    
    subgraph "GPIO Wake Configuration"
        WUP_PINS["ESP_PM_WUP_PINS<br/>(board config)"]
        WUP_LEVEL["ESP_PM_WUP_LEVEL"]
    end
    
    DEEP --> WUP_PINS
    DEEP --> WUP_LEVEL
    
    subgraph "Wake Sources"
        EXT1["ext1: Multiple GPIOs<br/>(ESP32, ESP32-S2/S3)"]
        GPIO_WUP["gpio_wakeup:<br/>Individual GPIOs<br/>(ESP32-C3/C6/H2)"]
        TIMER_WUP["esp_sleep_enable_timer_wakeup()"]
    end
    
    WUP_PINS --> EXT1
    WUP_PINS --> GPIO_WUP
```

Deep sleep configuration requires careful GPIO setup to maintain pin states and configure wake sources.

**Sources:** [cpu/esp32/periph/pm.c:1-245](), [cpu/esp32/periph/gpio.c:503-656]()

## Platform-Specific Features

### ESP-NOW Support

ESP-NOW provides peer-to-peer communication without WiFi association:

- Requires `esp_now` module and WiFi libraries
- Uses ESP-IDF's `esp_now_*` API
- Integrated with RIOT's network stack via `esp_now_netdev`

### IEEE 802.15.4 Radio (ESP32-C6/H2)

These variants include hardware IEEE 802.15.4 radios:

```mermaid
graph TB
    NETDEV["netdev_ieee802154_t"]
    ESP_IEEE["esp_ieee802154 module"]
    IDF_IEEE["ESP-IDF IEEE802154 component"]
    SUBMAC["netdev_ieee802154_submac"]
    
    NETDEV --> ESP_IEEE
    ESP_IEEE --> IDF_IEEE
    ESP_IEEE --> SUBMAC
    
    IDF_IEEE --> HAL["hal/ieee802154_ll.h"]
```

**Sources:** [cpu/esp32/Makefile.dep:33-44](), [cpu/esp32/Makefile.features:70-72]()

### SPI RAM (PSRAM)

Models with embedded SPI RAM can use it for heap expansion:

```mermaid
graph TB
    CONFIG["esp_spi_ram module"]
    
    CONFIG --> IDF_PSRAM["esp_idf_spi_ram"]
    CONFIG --> HEAP_ADD["esp_psram_extram_add_to_heap_allocator()"]
    
    HEAP_ADD --> MALLOC["heap_caps_malloc()<br/>Can allocate from PSRAM"]
    
    FEAT["FEATURES_PROVIDED += esp_spi_ram<br/>(ESP32-WROVER, ESP32-S2/S3 R2/R8)"]
```

PSRAM is slower than internal RAM but provides significantly more memory for applications.

**Sources:** [cpu/esp32/Makefile.features:74-79](), [cpu/esp32/Makefile.dep:127-137](), [cpu/esp32/startup.c:254-260]()

### USB Serial JTAG (ESP32-C3/S3/C6/H2)

Recent ESP32 variants include a USB Serial JTAG peripheral for debugging and console:

```c
// Module: stdio_usb_serial_jtag
// Provides STDIO over USB without external UART converter
// Supports both output and optional RX (with stdio_usb_serial_jtag_rx)
```

**Sources:** [cpu/esp32/Makefile.include:135](), [cpu/esp32/Makefile.dep:198-207]()

## Summary

The ESP32 platform integration in RIOT demonstrates a layered architecture:

1. **ESP-IDF Integration**: Selective use of ESP-IDF HAL and ROM functions while maintaining RIOT's kernel
2. **Multi-Architecture Support**: Unified codebase supporting both Xtensa and RISC-V variants
3. **Flexible Peripherals**: Software and hardware implementations where appropriate (e.g., I2C)
4. **Build System**: Sophisticated configuration managing flash, RAM, and feature dependencies
5. **Interrupt Management**: Fixed allocation scheme mapping peripheral sources to CPU interrupts
6. **Power Management**: Multiple sleep modes with configurable wake sources

The platform maintains compatibility with ESP-IDF while providing RIOT's portable APIs and efficient resource usage suitable for IoT applications.

**Sources:** [cpu/esp32/Makefile.include:1-485](), [cpu/esp32/Makefile.dep:1-217](), [cpu/esp32/startup.c:1-353](), [cpu/esp32/syscalls.c:1-573]()

---

# Page: Radio Drivers

# Radio Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drivers/at86rf2xx/at86rf2xx.c](drivers/at86rf2xx/at86rf2xx.c)
- [drivers/at86rf2xx/at86rf2xx_getset.c](drivers/at86rf2xx/at86rf2xx_getset.c)
- [drivers/at86rf2xx/at86rf2xx_internal.c](drivers/at86rf2xx/at86rf2xx_internal.c)
- [drivers/at86rf2xx/at86rf2xx_netdev.c](drivers/at86rf2xx/at86rf2xx_netdev.c)
- [drivers/at86rf2xx/include/at86rf2xx_internal.h](drivers/at86rf2xx/include/at86rf2xx_internal.h)
- [drivers/at86rf2xx/include/at86rf2xx_params.h](drivers/at86rf2xx/include/at86rf2xx_params.h)
- [drivers/at86rf2xx/include/at86rf2xx_registers.h](drivers/at86rf2xx/include/at86rf2xx_registers.h)
- [drivers/enc28j60/Makefile](drivers/enc28j60/Makefile)
- [drivers/enc28j60/enc28j60.c](drivers/enc28j60/enc28j60.c)
- [drivers/enc28j60/include/enc28j60_params.h](drivers/enc28j60/include/enc28j60_params.h)
- [drivers/enc28j60/include/enc28j60_regs.h](drivers/enc28j60/include/enc28j60_regs.h)
- [drivers/encx24j600/Makefile](drivers/encx24j600/Makefile)
- [drivers/encx24j600/encx24j600.c](drivers/encx24j600/encx24j600.c)
- [drivers/encx24j600/include/encx24j600_defines.h](drivers/encx24j600/include/encx24j600_defines.h)
- [drivers/encx24j600/include/encx24j600_internal.h](drivers/encx24j600/include/encx24j600_internal.h)
- [drivers/include/at86rf2xx.h](drivers/include/at86rf2xx.h)
- [drivers/include/enc28j60.h](drivers/include/enc28j60.h)
- [drivers/include/encx24j600.h](drivers/include/encx24j600.h)
- [drivers/include/sdcard_spi.h](drivers/include/sdcard_spi.h)
- [drivers/sdcard_spi/Makefile](drivers/sdcard_spi/Makefile)
- [drivers/sdcard_spi/Makefile.dep](drivers/sdcard_spi/Makefile.dep)
- [drivers/sdcard_spi/include/sdcard_spi_internal.h](drivers/sdcard_spi/include/sdcard_spi_internal.h)
- [drivers/sdcard_spi/include/sdcard_spi_params.h](drivers/sdcard_spi/include/sdcard_spi_params.h)
- [drivers/sdcard_spi/sdcard_spi.c](drivers/sdcard_spi/sdcard_spi.c)
- [sys/auto_init/Makefile](sys/auto_init/Makefile)
- [sys/auto_init/loramac/Makefile](sys/auto_init/loramac/Makefile)
- [sys/auto_init/loramac/auto_init_loramac.c](sys/auto_init/loramac/auto_init_loramac.c)
- [sys/auto_init/security/Makefile](sys/auto_init/security/Makefile)
- [sys/auto_init/security/auto_init_atca.c](sys/auto_init/security/auto_init_atca.c)
- [sys/timex/Makefile](sys/timex/Makefile)

</details>



## Purpose and Scope

Radio drivers in RIOT OS provide hardware abstraction for wireless communication devices, enabling the network stack to communicate with various radio transceivers through a unified interface. This page documents the architecture and implementation of radio drivers, with a focus on IEEE 802.15.4 transceivers.

For information about the network stack that uses these drivers, see [Network Stack](#4). For BLE-specific radio integration, see [BLE with NimBLE](#4.4). For hardware platform details, see [Hardware Support](#5).

## Radio Driver Architecture

Radio drivers in RIOT implement the `netdev` interface, providing a standardized API for network communication regardless of the underlying hardware. The architecture creates a clear separation between hardware-specific driver code and protocol-independent network stack code.

### Layering and Abstraction

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Applications"]
    end
    
    subgraph "Network Stack Layer"
        GNRC_NETIF["gnrc_netif<br/>Network Interface"]
        GNRC_STACK["GNRC Protocol Stack<br/>(IPv6, 6LoWPAN, etc.)"]
    end
    
    subgraph "Device Abstraction Layer"
        NETDEV["netdev_t<br/>Generic Network Device"]
        NETDEV_IEEE["netdev_ieee802154_t<br/>IEEE 802.15.4 Extension"]
    end
    
    subgraph "Radio Driver Layer"
        AT86RF2XX["at86rf2xx_driver<br/>AT86RF2xx Driver"]
        NIMBLE["NimBLE BLE Driver"]
        ESP_WIFI["ESP WiFi Driver"]
        OTHER["Other Radio Drivers"]
    end
    
    subgraph "Hardware Interface Layer"
        SPI["SPI Interface"]
        GPIO["GPIO Interface"]
        PERIPH["Other Peripherals"]
    end
    
    subgraph "Physical Hardware"
        AT86RF2XX_HW["AT86RF2xx<br/>IEEE 802.15.4 Radio"]
        BLE_HW["BLE Radio Hardware"]
        WIFI_HW["WiFi Radio Hardware"]
    end
    
    APP --> GNRC_NETIF
    GNRC_NETIF --> GNRC_STACK
    GNRC_STACK --> NETDEV
    NETDEV --> NETDEV_IEEE
    NETDEV_IEEE --> AT86RF2XX
    NETDEV --> NIMBLE
    NETDEV --> ESP_WIFI
    
    AT86RF2XX --> SPI
    AT86RF2XX --> GPIO
    NIMBLE --> PERIPH
    ESP_WIFI --> PERIPH
    
    SPI --> AT86RF2XX_HW
    GPIO --> AT86RF2XX_HW
    PERIPH --> BLE_HW
    PERIPH --> WIFI_HW
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:1-963](), [drivers/include/at86rf2xx.h:1-598]()

### The netdev Interface

All radio drivers implement the `netdev_driver_t` structure, which defines a set of function pointers for device operations. This creates a polymorphic interface where the network stack can interact with any radio driver through the same API.

```mermaid
graph LR
    subgraph "netdev_driver_t Structure"
        SEND["send()"]
        RECV["recv()"]
        INIT["init()"]
        ISR["isr()"]
        GET["get()"]
        SET["set()"]
    end
    
    subgraph "AT86RF2xx Implementation"
        AT_SEND["_send()"]
        AT_RECV["_recv()"]
        AT_INIT["_init()"]
        AT_ISR["_isr()"]
        AT_GET["_get()"]
        AT_SET["_set()"]
    end
    
    subgraph "Driver Instance"
        DRIVER["at86rf2xx_driver<br/>(const netdev_driver_t)"]
    end
    
    SEND -.implements.-> AT_SEND
    RECV -.implements.-> AT_RECV
    INIT -.implements.-> AT_INIT
    ISR -.implements.-> AT_ISR
    GET -.implements.-> AT_GET
    SET -.implements.-> AT_SET
    
    DRIVER --> SEND
    DRIVER --> RECV
    DRIVER --> INIT
    DRIVER --> ISR
    DRIVER --> GET
    DRIVER --> SET
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:62-69]()

The driver structure is defined as:

```c
const netdev_driver_t at86rf2xx_driver = {
    .send = _send,
    .recv = _recv,
    .init = _init,
    .isr = _isr,
    .get = _get,
    .set = _set,
};
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:62-69]()

## AT86RF2xx Driver Implementation

The AT86RF2xx family includes IEEE 802.15.4 radio transceivers (AT86RF231, AT86RF232, AT86RF233, AT86RF212B) and System-on-Chip variants with integrated MCU (AT86RFA1, AT86RFR2). The driver provides a unified implementation for all variants with compile-time selection.

### Device Descriptor Structure

```mermaid
graph TB
    subgraph "at86rf2xx_t Device Descriptor"
        NETDEV["netdev_ieee802154_t netdev<br/>(extends netdev_t)"]
        PARAMS["at86rf2xx_params_t params<br/>(SPI, GPIO configuration)"]
        FLAGS["uint16_t flags<br/>(device options)"]
        STATE["uint8_t state<br/>(current radio state)"]
        TX_LEN["uint8_t tx_frame_len"]
        PAGE["uint8_t page<br/>(channel page, AT86RF212B only)"]
        IDLE["uint8_t idle_state"]
        PENDING["uint8_t pending_tx"]
        RETRIES["int8_t tx_retries<br/>(if supported)"]
    end
    
    subgraph "netdev_ieee802154_t Extension"
        BASE_NETDEV["netdev_t netdev"]
        SHORT_ADDR["short_addr[2]"]
        LONG_ADDR["long_addr[8]"]
        PAN["pan"]
        CHAN["chan"]
        TXPOWER["txpower"]
    end
    
    NETDEV --> BASE_NETDEV
    NETDEV --> SHORT_ADDR
    NETDEV --> LONG_ADDR
```

Sources: [drivers/include/at86rf2xx.h:282-312]()

### Initialization and Setup

Radio driver initialization follows a multi-stage process involving hardware setup, peripheral configuration, and state initialization.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Setup as "at86rf2xx_setup()"
    participant Init as "_init()"
    participant HW as "Hardware"
    participant Reset as "at86rf2xx_reset()"
    
    App->>Setup: Call with params
    Setup->>Setup: Set netdev.driver
    Setup->>Setup: Initialize state fields
    Setup->>Setup: Register with netdev
    
    Note over App,HW: Later: netdev initialization
    
    App->>Init: netdev->init()
    
    alt AT86RF2XX_IS_PERIPH (SoC variant)
        Init->>Init: Store netdev reference
    else External SPI radio
        Init->>Init: at86rf2xx_spi_init()
        Init->>HW: Configure SPI, GPIO
        Init->>HW: Setup IRQ handler
    end
    
    Init->>HW: at86rf2xx_hardware_reset()
    Init->>HW: Read PART_NUM register
    Init->>Init: Verify device
    Init->>Reset: netdev_ieee802154_reset()
    Init->>HW: Set addresses
    Init->>HW: Set default channel
    Init->>HW: Configure options
    Init->>Reset: at86rf2xx_reset()
    Init->>HW: Set CSMA seed
    Init->>App: Signal LINK_UP event
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:153-205](), [drivers/at86rf2xx/at86rf2xx_netdev.c:939-962]()

The initialization process performs several critical tasks:

1. **Hardware Reset**: Forces the radio into a known state
2. **Device Verification**: Reads the part number register to confirm correct device
3. **Address Configuration**: Sets short and long IEEE 802.15.4 addresses
4. **Channel Setup**: Configures the default operating channel
5. **Option Configuration**: Enables auto-ACK, CSMA if configured
6. **State Transition**: Moves radio to RX state for receiving

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:153-205]()

## Hardware Communication

The AT86RF2xx driver supports two hardware configurations:
1. **External SPI Radio**: Communication via SPI bus with GPIO control lines
2. **Memory-Mapped Peripheral**: Direct register access for SoC variants (AT86RFA1, AT86RFR2)

### SPI-Based Communication

```mermaid
graph TB
    subgraph "Driver Functions"
        REG_WRITE["at86rf2xx_reg_write()"]
        REG_READ["at86rf2xx_reg_read()"]
        SRAM_WRITE["at86rf2xx_sram_write()"]
        SRAM_READ["at86rf2xx_sram_read()"]
        FB_START["at86rf2xx_fb_start()"]
        FB_READ["at86rf2xx_fb_read()"]
        FB_STOP["at86rf2xx_fb_stop()"]
    end
    
    subgraph "SPI Operations"
        SPI_ACQUIRE["spi_acquire()"]
        SPI_TRANSFER["spi_transfer_*()"]
        SPI_RELEASE["spi_release()"]
    end
    
    subgraph "Hardware Pins"
        CS["CS (Chip Select)"]
        MOSI["MOSI"]
        MISO["MISO"]
        SCK["SCK"]
        IRQ["IRQ (Interrupt)"]
        SLP["SLP_TR (Sleep)"]
        RST["RST (Reset)"]
    end
    
    REG_WRITE --> SPI_ACQUIRE
    REG_WRITE --> SPI_TRANSFER
    REG_WRITE --> SPI_RELEASE
    
    REG_READ --> SPI_ACQUIRE
    REG_READ --> SPI_TRANSFER
    REG_READ --> SPI_RELEASE
    
    SRAM_WRITE --> SPI_TRANSFER
    FB_READ --> SPI_TRANSFER
    
    SPI_TRANSFER --> CS
    SPI_TRANSFER --> MOSI
    SPI_TRANSFER --> MISO
    SPI_TRANSFER --> SCK
```

Sources: [drivers/at86rf2xx/at86rf2xx_internal.c:35-105]()

For external radios, all register and memory access goes through SPI transactions:

**Register Access** uses command bytes with address encoding:
- Read: `AT86RF2XX_ACCESS_REG | AT86RF2XX_ACCESS_READ | addr`
- Write: `AT86RF2XX_ACCESS_REG | AT86RF2XX_ACCESS_WRITE | addr`

**SRAM Access** for packet buffer manipulation:
- Command byte followed by offset and data
- Used for loading TX frames and reading RX frames

**Frame Buffer Access** for special RX operations:
- Provides additional metadata (LQI, RSSI, timestamp on SoC variants)
- Requires sequence: `fb_start()` → `fb_read()` → `fb_stop()`

Sources: [drivers/at86rf2xx/at86rf2xx_internal.c:40-104]()

### Memory-Mapped Communication

For SoC variants (AT86RFA1, AT86RFR2), registers are memory-mapped and accessed directly:

```c
static inline uint8_t at86rf2xx_reg_read(const at86rf2xx_t *dev, volatile uint8_t *addr) {
    (void) dev;
    return *addr;
}

static inline void at86rf2xx_reg_write(const at86rf2xx_t *dev, volatile uint8_t *addr,
                                       const uint8_t value) {
    (void) dev;
    *addr = value;
}
```

Sources: [drivers/at86rf2xx/include/at86rf2xx_internal.h:89-110]()

## Packet Transmission and Reception

### Transmission Path

```mermaid
sequenceDiagram
    participant Stack as "Network Stack"
    participant Send as "_send()"
    participant Prep as "at86rf2xx_tx_prepare()"
    participant Load as "at86rf2xx_tx_load()"
    participant Exec as "at86rf2xx_tx_exec()"
    participant HW as "Radio Hardware"
    participant ISR as "_isr()"
    
    Stack->>Send: send(iolist)
    Send->>Prep: Prepare TX
    Prep->>HW: Set state to TX_ARET_ON
    Prep->>Prep: Increment pending_tx
    
    loop For each iolist entry
        Send->>Load: Load data chunk
        Load->>HW: Write to SRAM
    end
    
    alt Preloading disabled
        Send->>Exec: Execute transmission
        Exec->>HW: Write frame length
        Exec->>HW: Trigger TX_START
        Send->>Stack: NETDEV_EVENT_TX_STARTED
    end
    
    Note over HW: Radio transmits frame
    
    HW->>ISR: IRQ: TRX_END
    ISR->>ISR: Read TRAC status
    
    alt TX Success
        ISR->>Stack: NETDEV_EVENT_TX_COMPLETE
    else No ACK
        ISR->>Stack: NETDEV_EVENT_TX_NOACK
    else Channel busy
        ISR->>Stack: NETDEV_EVENT_TX_MEDIUM_BUSY
    end
    
    ISR->>HW: Return to idle_state
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:207-239](), [drivers/at86rf2xx/at86rf2xx.c:143-174](), [drivers/at86rf2xx/at86rf2xx_netdev.c:803-850]()

The transmission process involves:

1. **Preparation** ([drivers/at86rf2xx/at86rf2xx.c:143-153]()):
   - Transition to TX state
   - Track pending transmissions
   - Initialize frame length counter

2. **Loading** ([drivers/at86rf2xx/at86rf2xx.c:155-161]()):
   - Write frame data to radio SRAM
   - Accumulate total length
   - Support scatter-gather via iolist

3. **Execution** ([drivers/at86rf2xx/at86rf2xx.c:163-174]()):
   - Write final frame length to SRAM offset 0
   - Issue TX_START command to trigger transmission
   - Hardware handles CSMA-CA and retransmissions automatically

4. **Completion Handling** ([drivers/at86rf2xx/at86rf2xx_netdev.c:803-850]()):
   - ISR processes TRX_END interrupt
   - Reads TRAC (Transaction Status) bits
   - Reports appropriate event to network stack
   - Returns radio to idle state

### Reception Path

```mermaid
sequenceDiagram
    participant HW as "Radio Hardware"
    participant ISR as "_isr()"
    participant Stack as "Network Stack"
    participant Recv as "_recv()"
    participant FB as "Frame Buffer"
    
    Note over HW: Radio receives frame
    
    HW->>ISR: IRQ: RX_START
    ISR->>Stack: NETDEV_EVENT_RX_STARTED
    
    HW->>ISR: IRQ: TRX_END (RX complete)
    
    alt Basic Mode
        ISR->>HW: Read PHY_RSSI (CRC valid?)
        alt CRC valid
            ISR->>Stack: NETDEV_EVENT_RX_COMPLETE
        else CRC error
            ISR->>Stack: NETDEV_EVENT_CRC_ERROR
        end
    else Extended Mode (default)
        ISR->>Stack: NETDEV_EVENT_RX_COMPLETE
    end
    
    Stack->>Recv: recv(buf, len)
    Recv->>HW: Set state to PLL_ON
    Recv->>FB: fb_start()
    Recv->>FB: Read PHR (frame length)
    
    alt buf != NULL
        Recv->>FB: Read payload
        alt info != NULL
            Recv->>FB: Read LQI
            Recv->>HW: Read ED level
            alt SoC variant with timestamp
                Recv->>HW: Read symbol counter
                Recv->>Recv: Convert to timestamp
            end
        end
    end
    
    Recv->>FB: fb_stop()
    Recv->>HW: Return to idle_state
    Recv->>Stack: Return packet length
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:241-352](), [drivers/at86rf2xx/at86rf2xx_netdev.c:852-874](), [drivers/at86rf2xx/at86rf2xx_netdev.c:876-937]()

Reception involves several stages:

1. **RX Start Notification**: Radio signals preamble detection
2. **RX Complete**: Frame fully received, CRC checked in hardware
3. **Frame Retrieval**:
   - Transition to PLL_ON to freeze frame buffer
   - Read PHR (length byte)
   - Read frame payload
   - Read metadata (LQI, RSSI, timestamp if available)
   - Return to RX state

The driver supports both "peek" mode (buf == NULL, returns length only) and "drop" mode (len > 0 with buf == NULL, discards frame).

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:241-352]()

## Radio State Management

The AT86RF2xx radios have multiple operational states. The driver manages transitions between these states for different operations.

### State Definitions and Transitions

```mermaid
stateDiagram-v2
    [*] --> P_ON: Power applied
    P_ON --> TRX_OFF: Reset/Init
    
    TRX_OFF --> SLEEP: Sleep command
    SLEEP --> TRX_OFF: Wake (clear SLPTR)
    
    TRX_OFF --> RX_AACK_ON: Enable RX (extended mode)
    TRX_OFF --> RX_ON: Enable RX (basic mode)
    
    RX_AACK_ON --> BUSY_RX_AACK: Receiving frame
    BUSY_RX_AACK --> RX_AACK_ON: RX complete
    
    RX_AACK_ON --> PLL_ON: Prepare TX
    RX_ON --> PLL_ON: Prepare TX
    TRX_OFF --> PLL_ON: Direct TX prep
    
    PLL_ON --> TX_ARET_ON: Extended mode TX
    PLL_ON --> PLL_ON: Basic mode TX ready
    
    TX_ARET_ON --> BUSY_TX_ARET: Transmitting
    BUSY_TX_ARET --> TX_ARET_ON: TX complete
    
    TX_ARET_ON --> PLL_ON: Return via PLL
    PLL_ON --> RX_AACK_ON: Return to RX
    
    note right of SLEEP: Lowest power<br/>~0.2 µA
    note right of TRX_OFF: Idle state<br/>~400 µA
    note right of RX_AACK_ON: Active RX<br/>~12 mA
    note right of TX_ARET_ON: Active TX<br/>~14 mA
```

Sources: [drivers/include/at86rf2xx.h:207-256](), [drivers/at86rf2xx/at86rf2xx_getset.c:440-493]()

State transitions are handled by `at86rf2xx_set_state()` which:
- Waits for any ongoing operation to complete
- Handles special transitions (e.g., RX_AACK_ON ↔ TX_ARET_ON requires intermediate PLL_ON)
- Manages sleep/wake sequences
- Verifies state transition completion

Sources: [drivers/at86rf2xx/at86rf2xx_getset.c:440-493]()

## Device Options and Configuration

The driver supports various runtime configuration options through the `_get()` and `_set()` netdev operations.

### Supported Network Options

| Option | Type | Description | Reference |
|--------|------|-------------|-----------|
| `NETOPT_ADDRESS` | network_uint16_t | Short IEEE 802.15.4 address | [drivers/at86rf2xx/at86rf2xx_netdev.c:624-634]() |
| `NETOPT_ADDRESS_LONG` | eui64_t | Extended 64-bit address | [drivers/at86rf2xx/at86rf2xx_netdev.c:635-640]() |
| `NETOPT_NID` | uint16_t | PAN ID | [drivers/at86rf2xx/at86rf2xx_netdev.c:641-645]() |
| `NETOPT_CHANNEL` | uint16_t | Radio channel (11-26 for 2.4 GHz) | [drivers/at86rf2xx/at86rf2xx_netdev.c:646-664]() |
| `NETOPT_CHANNEL_PAGE` | uint16_t | Channel page (0 or 2 for AT86RF212B) | [drivers/at86rf2xx/at86rf2xx_netdev.c:666-687]() |
| `NETOPT_TX_POWER` | int16_t | Transmit power in dBm | [drivers/at86rf2xx/at86rf2xx_netdev.c:689-698]() |
| `NETOPT_STATE` | netopt_state_t | Device state (sleep, standby, idle, tx) | [drivers/at86rf2xx/at86rf2xx_netdev.c:700-703]() |
| `NETOPT_AUTOACK` | netopt_enable_t | Automatic acknowledgment | [drivers/at86rf2xx/at86rf2xx_netdev.c:705-712]() |
| `NETOPT_RETRANS` | uint8_t | Max frame retransmissions (0-7) | [drivers/at86rf2xx/at86rf2xx_netdev.c:722-728]() |
| `NETOPT_CSMA` | netopt_enable_t | CSMA-CA enable/disable | [drivers/at86rf2xx/at86rf2xx_netdev.c:744-750]() |
| `NETOPT_CSMA_RETRIES` | uint8_t | Max CSMA retries (0-5) | [drivers/at86rf2xx/at86rf2xx_netdev.c:752-765]() |
| `NETOPT_CCA_THRESHOLD` | int8_t | CCA threshold in dBm | [drivers/at86rf2xx/at86rf2xx_netdev.c:767-771]() |
| `NETOPT_PROMISCUOUS` | netopt_enable_t | Promiscuous mode | [drivers/at86rf2xx/at86rf2xx_netdev.c:736-742]() |
| `NETOPT_PRELOADING` | netopt_enable_t | Frame preloading for TX | [drivers/at86rf2xx/at86rf2xx_netdev.c:730-734]() |

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:604-801]()

### Option Implementation Example

The CSMA option demonstrates how device features are configured:

```c
case AT86RF2XX_OPT_CSMA:
    if (state) {
        DEBUG("[at86rf2xx] opt: enabling CSMA mode"
              "(4 retries, min BE: 3 max BE: 5)\n");
        at86rf2xx_set_csma_max_retries(dev, 4);
        at86rf2xx_set_csma_backoff_exp(dev, 3, 5);
    }
    else {
        DEBUG("[at86rf2xx] opt: disabling CSMA mode\n");
        /* setting retries to -1 means CSMA disabled */
        at86rf2xx_set_csma_max_retries(dev, -1);
    }
    break;
```

Sources: [drivers/at86rf2xx/at86rf2xx_getset.c:360-372]()

## PHY Configuration and Channel Management

The driver supports configuration of PHY parameters including channel, page, and transmit power. This is particularly important for the AT86RF212B which supports sub-GHz operation.

### Channel and PHY Configuration

```mermaid
graph TB
    subgraph "Configuration Function"
        CONFIGURE["at86rf2xx_configure_phy()"]
    end
    
    subgraph "Steps"
        SAVE_STATE["Save current state"]
        SET_TRX_OFF["Set state to TRX_OFF"]
        CONFIG_SUBGHZ["Configure sub-GHz parameters<br/>(AT86RF212B only)"]
        SET_CHANNEL["Set channel register"]
        SET_POWER["Configure TX power"]
        RESTORE["Restore original state"]
    end
    
    subgraph "AT86RF212B Sub-GHz"
        FREQ_MODE["Set frequency mode bit"]
        BPSK_OQPSK["Select BPSK or O-QPSK"]
        GC_TX_OFFS["Set GC_TX_OFFS<br/>(+1dB or +2dB)"]
    end
    
    CONFIGURE --> SAVE_STATE
    SAVE_STATE --> SET_TRX_OFF
    SET_TRX_OFF --> CONFIG_SUBGHZ
    CONFIG_SUBGHZ --> FREQ_MODE
    CONFIG_SUBGHZ --> BPSK_OQPSK
    CONFIG_SUBGHZ --> GC_TX_OFFS
    CONFIG_SUBGHZ --> SET_CHANNEL
    SET_CHANNEL --> SET_POWER
    SET_POWER --> RESTORE
```

Sources: [drivers/at86rf2xx/at86rf2xx_getset.c:161-215]()

The PHY configuration process:

1. **State Management**: Must be in TRX_OFF for PHY reconfiguration
2. **Sub-GHz Configuration** (AT86RF212B only):
   - Set frequency mode bits for 868/915 MHz bands
   - Select modulation (BPSK for page 0, O-QPSK for page 2)
   - Configure gain offset based on modulation
3. **Channel Programming**: Write to PHY_CC_CCA register
4. **Power Adjustment**: TX power may need adjustment when switching bands
5. **State Restoration**: Return to previous operational state

Sources: [drivers/at86rf2xx/at86rf2xx_getset.c:161-215]()

## Security Features

The AT86RF2xx driver supports IEEE 802.15.4 security when both hardware AES and security module are enabled.

### Hardware AES Integration

```mermaid
graph TB
    subgraph "IEEE 802.15.4 Security Layer"
        SEC_CTX["ieee802154_sec_ctx"]
        SEC_OPS["ieee802154_radio_cipher_ops_t"]
    end
    
    subgraph "AT86RF2xx Crypto Operations"
        SET_KEY["_at86rf2xx_set_key()"]
        ECB["_at86rf2xx_ecb()<br/>(ECB encryption)"]
        CBC["_at86rf2xx_cbc()<br/>(CBC-MAC)"]
    end
    
    subgraph "Hardware Interface"
        AES_KEY["at86rf2xx_aes_key_write_encrypt()"]
        AES_ECB["at86rf2xx_aes_ecb_encrypt()"]
        AES_CBC["at86rf2xx_aes_cbc_encrypt()"]
    end
    
    SEC_CTX --> SEC_OPS
    SEC_OPS --> SET_KEY
    SEC_OPS --> ECB
    SEC_OPS --> CBC
    
    SET_KEY --> AES_KEY
    ECB --> AES_ECB
    CBC --> AES_CBC
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:74-143](), [drivers/at86rf2xx/at86rf2xx_netdev.c:190-194]()

When security is enabled, the driver:
1. Registers cipher operations with the security context
2. Provides hardware-accelerated AES-128 operations
3. Supports CCM* mode required by IEEE 802.15.4 security

The security module handles key management, nonce generation, and security header construction, while the radio driver provides the cryptographic primitives.

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:74-194]()

## Interrupt Handling

Radio drivers use interrupts to signal events to the network stack asynchronously. The AT86RF2xx driver handles several interrupt sources.

### Interrupt Flow

```mermaid
sequenceDiagram
    participant HW as "Radio Hardware"
    participant GPIO_ISR as "GPIO ISR"
    participant Trigger as "netdev_trigger_event_isr()"
    participant ISR as "_isr()<br/>(thread context)"
    participant Callback as "event_callback()"
    participant Stack as "Network Stack"
    
    Note over HW: Event occurs
    HW->>GPIO_ISR: Assert IRQ pin
    GPIO_ISR->>Trigger: Wake netdev thread
    Note over ISR: Switch to thread context
    
    ISR->>HW: Read IRQ_STATUS register
    ISR->>HW: Read TRX_STATUS register
    ISR->>HW: Read TRX_STATE (TRAC bits)
    
    alt RX_START interrupt
        ISR->>Callback: NETDEV_EVENT_RX_STARTED
    end
    
    alt TRX_END interrupt
        alt In RX state
            ISR->>Callback: NETDEV_EVENT_RX_COMPLETE
        else In TX state
            ISR->>HW: Return to idle_state
            alt TRAC_SUCCESS
                ISR->>Callback: NETDEV_EVENT_TX_COMPLETE
            else TRAC_NO_ACK
                ISR->>Callback: NETDEV_EVENT_TX_NOACK
            else TRAC_CHANNEL_ACCESS_FAILURE
                ISR->>Callback: NETDEV_EVENT_TX_MEDIUM_BUSY
            end
        end
    end
    
    Callback->>Stack: Process event
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:876-937]()

The interrupt system operates in two stages:

1. **Hardware ISR** (interrupt context):
   - Triggered by GPIO edge detection
   - Calls `netdev_trigger_event_isr()` to wake netdev thread
   - Minimal processing, returns quickly

2. **Driver ISR** (thread context):
   - `_isr()` function called by netdev thread
   - Reads interrupt status and device state
   - Determines event type
   - Invokes registered callback with appropriate event
   - Performs state management

This design keeps actual ISR code minimal while allowing complex processing in thread context.

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:148-151](), [drivers/at86rf2xx/at86rf2xx_netdev.c:876-937]()

## Driver Variants and Conditional Compilation

The AT86RF2xx driver supports multiple radio variants through conditional compilation, adapting to different hardware capabilities.

### Hardware Variant Features

| Variant | Part Number | Frequency | Special Features | Compile Flag |
|---------|-------------|-----------|------------------|--------------|
| AT86RF231 | 0x03 | 2.4 GHz | ED register | `MODULE_AT86RF231` |
| AT86RF232 | 0x0a | 2.4 GHz | Retry reporting | `MODULE_AT86RF232` |
| AT86RF233 | 0x0b | 2.4 GHz | Smart idle, RNG, retry reporting | `MODULE_AT86RF233` |
| AT86RF212B | 0x07 | 868/915 MHz | Sub-GHz, multi-page | `MODULE_AT86RF212B` |
| AT86RFA1 | 0x83 | 2.4 GHz | SoC, memory-mapped | `MODULE_AT86RFA1` |
| AT86RFR2 | 0x94 | 2.4 GHz | SoC, memory-mapped, smart idle | `MODULE_AT86RFR2` |

Sources: [drivers/at86rf2xx/include/at86rf2xx_registers.h:36-60](), [drivers/include/at86rf2xx.h:112-201]()

### Feature Flags and Conditional Code

The driver uses compile-time flags to enable/disable features:

```c
#if AT86RF2XX_HAVE_SUBGHZ
    /* Sub-GHz band support for AT86RF212B */
    dev->page = page;
    at86rf2xx_configure_phy(dev, chan, page, txpower);
#endif

#if AT86RF2XX_HAVE_RETRIES
    /* Frame retry counter for AT86RF232/233 */
    dev->tx_retries = -1;
#endif

#if AT86RF2XX_IS_PERIPH
    /* Memory-mapped access for SoC variants */
    return *addr;
#else
    /* SPI access for external radios */
    spi_transfer_reg(SPIDEV, CSPIN, reg, value);
#endif

#if AT86RF2XX_RANDOM_NUMBER_GENERATOR
    /* RNG support for AT86RF231/233/RFA1/RFR2 */
    at86rf2xx_get_random(dev, buffer, length);
#endif
```

Sources: [drivers/include/at86rf2xx.h:112-201](), [drivers/at86rf2xx/include/at86rf2xx_internal.h:89-110]()

This allows a single driver codebase to support all variants efficiently, with unused code eliminated at compile time.

## Integration with Network Stack

Radio drivers integrate with the GNRC network stack through the netdev interface and auto-initialization system.

### Auto-Initialization

```mermaid
graph LR
    subgraph "Build System"
        PARAMS["at86rf2xx_params[]<br/>(board-specific)"]
    end
    
    subgraph "Auto-Init"
        NETIF_INIT["gnrc_netif_init"]
        SETUP["at86rf2xx_setup()"]
        REGISTER["netdev_register()"]
    end
    
    subgraph "GNRC"
        GNRC_NETIF["gnrc_netif_t"]
        GNRC_NETIF_IEEE["gnrc_netif_ieee802154"]
    end
    
    subgraph "Device"
        DEVICE["at86rf2xx_t"]
        NETDEV["netdev_t"]
    end
    
    PARAMS --> SETUP
    SETUP --> DEVICE
    SETUP --> REGISTER
    REGISTER --> NETDEV
    NETIF_INIT --> GNRC_NETIF
    GNRC_NETIF --> GNRC_NETIF_IEEE
    GNRC_NETIF_IEEE --> NETDEV
```

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:939-962](), [drivers/at86rf2xx/include/at86rf2xx_params.h:75-101]()

The auto-initialization process:

1. **Parameter Definition**: Board defines `at86rf2xx_params[]` with SPI bus, GPIO pins
2. **Setup**: `at86rf2xx_setup()` initializes device descriptor, sets driver pointer
3. **Registration**: `netdev_register()` assigns device index, type identifier
4. **Network Interface**: GNRC creates interface wrapper around netdev
5. **Initialization**: Network stack calls `init()` to configure hardware

This automatic setup requires no application code - the radio is ready when the network stack starts.

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:939-962](), [drivers/at86rf2xx/include/at86rf2xx_params.h:75-101]()

## Code Organization

The AT86RF2xx driver is organized into several files with clear separation of concerns:

| File | Purpose | Key Functions |
|------|---------|---------------|
| `at86rf2xx_netdev.c` | netdev interface implementation | `_init`, `_send`, `_recv`, `_isr`, `_get`, `_set` |
| `at86rf2xx.c` | Core driver functions | `at86rf2xx_reset`, `at86rf2xx_tx_prepare/load/exec`, `at86rf2xx_cca` |
| `at86rf2xx_getset.c` | Configuration functions | `at86rf2xx_set_*`, `at86rf2xx_get_*`, `at86rf2xx_configure_phy` |
| `at86rf2xx_internal.c` | Hardware access functions | `at86rf2xx_reg_read/write`, `at86rf2xx_sram_read/write`, `at86rf2xx_fb_*` |
| `at86rf2xx.h` | Public API | Device descriptor, function declarations, constants |
| `at86rf2xx_internal.h` | Internal API | Low-level access functions, inline helpers |
| `at86rf2xx_registers.h` | Register definitions | All register addresses and bit masks |
| `at86rf2xx_params.h` | Default parameters | Board configuration defaults |

Sources: [drivers/at86rf2xx/at86rf2xx_netdev.c:1-963](), [drivers/at86rf2xx/at86rf2xx.c:1-204](), [drivers/at86rf2xx/at86rf2xx_getset.c:1-494](), [drivers/at86rf2xx/at86rf2xx_internal.c:1-206]()

This modular organization:
- Separates hardware access from network interface
- Groups related configuration functions
- Provides clean public/internal API boundaries
- Allows conditional compilation per file

---

# Page: Application Development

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

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sys/net/gnrc/pktdump/gnrc_pktdump.c](sys/net/gnrc/pktdump/gnrc_pktdump.c)

</details>



## Purpose and Scope

This document describes the structure, organization, and common patterns of example applications in RIOT OS. Example applications serve multiple purposes: they demonstrate how to use specific features, provide starting templates for new projects, and act as integration tests for the system. This page focuses on application-level structure and patterns.

For information about the unit testing framework used to validate RIOT components, see [Unit Testing](#6.2). For details on the build system that compiles examples, see [Build System](#2). For network stack implementation details, see [Network Stack](#4).

---

## Example Application Architecture

RIOT example applications follow a consistent structure that separates application logic, build configuration, and runtime initialization. All examples reside in the `examples/` directory and share common architectural patterns.

### Directory Structure

Each example application contains:

| File/Directory | Purpose |
|----------------|---------|
| `main.c` | Application entry point and core logic |
| `Makefile` | Build configuration, module selection, board compatibility |
| `README.md` | Documentation including build instructions and usage |
| `Makefile.ci` (optional) | CI-specific build configurations and test boards |
| `app.config.test` (optional) | Kconfig test configuration |

### Application Initialization Flow

```mermaid
graph TB
    subgraph "Build Time"
        Makefile["Makefile<br/>(MODULE selection)"]
        DepResolution["Dependency Resolution<br/>Makefile.dep"]
        AutoInitGen["auto_init module<br/>discovery"]
    end
    
    subgraph "Runtime Initialization"
        KernelInit["kernel_init()<br/>CPU & board setup"]
        AutoInit["auto_init_modules()<br/>Priority-based init"]
        MainThread["main() thread<br/>Application logic"]
    end
    
    subgraph "Module Initialization (auto_init)"
        AutoInitNetif["auto_init_netif<br/>(network interfaces)"]
        AutoInitSaul["auto_init_saul<br/>(sensors)"]
        AutoInitStorage["auto_init_storage<br/>(filesystem)"]
        AutoInitSec["auto_init_security<br/>(crypto)"]
    end
    
    subgraph "Application Components"
        ShellInit["shell_run()<br/>(if USEMODULE_SHELL)"]
        PktdumpInit["gnrc_pktdump_init()<br/>(if USEMODULE_GNRC_PKTDUMP)"]
        GcoapInit["gcoap_init()<br/>(if USEMODULE_GCOAP)"]
        CustomLogic["Application-specific<br/>initialization"]
    end
    
    Makefile --> DepResolution
    DepResolution --> AutoInitGen
    
    AutoInitGen --> KernelInit
    KernelInit --> AutoInit
    AutoInit --> MainThread
    
    AutoInit --> AutoInitNetif
    AutoInit --> AutoInitSaul
    AutoInit --> AutoInitStorage
    AutoInit --> AutoInitSec
    
    MainThread --> ShellInit
    MainThread --> PktdumpInit
    MainThread --> GcoapInit
    MainThread --> CustomLogic
```

**Sources:** Build system architecture (Diagram 3), Application services integration (Diagram 6), [sys/auto_init/]()

---

## Example Categories and Common Patterns

### Basic System Examples

These examples demonstrate core RIOT functionality without networking components.

| Example | Purpose | Key Modules |
|---------|---------|-------------|
| `hello-world` | Minimal application skeleton | Core kernel only |
| `default` | Interactive shell with basic commands | `shell`, `shell_cmds` |
| `thread_basic` | Threading and synchronization | `xtimer`, thread API |
| `ipc_pingpong` | Message passing between threads | Message queue, IPC |
| `saul` | Sensor/actuator abstraction layer | `saul`, `saul_reg` |

### Networking Examples

```mermaid
graph TB
    subgraph "examples/gnrc_networking"
        GnrcMain["main.c"]
        GnrcMakefile["Makefile<br/>USEMODULE += gnrc_netdev_default<br/>USEMODULE += auto_init_gnrc_netif<br/>USEMODULE += gnrc_ipv6_default<br/>USEMODULE += gnrc_icmpv6_echo<br/>USEMODULE += shell<br/>USEMODULE += shell_cmds_default<br/>USEMODULE += ps"]
    end
    
    subgraph "Runtime Components"
        ShellThread["Shell Thread<br/>shell_run()"]
        NetifThread["Network Interface Thread<br/>gnrc_netif_*"]
        IPv6Thread["IPv6 Thread<br/>gnrc_ipv6_*"]
        PktdumpThread["Packet Dump Thread<br/>gnrc_pktdump_*<br/>(optional)"]
    end
    
    subgraph "Shell Commands"
        Ifconfig["ifconfig<br/>(network interface config)"]
        Ping["ping<br/>(ICMPv6 echo)"]
        Txtsnd["txtsnd<br/>(UDP send)"]
        Udp["udp<br/>(UDP server)"]
    end
    
    GnrcMakefile --> NetifThread
    GnrcMakefile --> IPv6Thread
    GnrcMakefile --> ShellThread
    
    GnrcMain --> ShellThread
    
    ShellThread --> Ifconfig
    ShellThread --> Ping
    ShellThread --> Txtsnd
    ShellThread --> Udp
    
    Ifconfig -.configures.-> NetifThread
    Ping -.uses.-> IPv6Thread
    Txtsnd -.uses.-> IPv6Thread
```

**Sources:** [examples/gnrc_networking/](), [examples/default/](), GNRC architecture (Diagram 2)

### CoAP Protocol Examples

CoAP (Constrained Application Protocol) examples demonstrate client-server communication patterns.

| Example | Purpose | Implementation |
|---------|---------|----------------|
| `gcoap` | CoAP server with resources | `gcoap` module, resource handlers |
| `nanocoap_server` | Minimal CoAP server | `nanocoap` module, synchronous API |
| `cord_ep` | CoRE Resource Directory endpoint | `cord_ep`, resource registration |
| `gcoap_fileserver` | File serving over CoAP | `gcoap`, `vfs` integration |

### Border Router Examples

```mermaid
graph TB
    subgraph "examples/gnrc_border_router"
        BrMain["main.c"]
        BrMakefile["Makefile<br/>USEMODULE += gnrc_ipv6_default<br/>USEMODULE += gnrc_ipv6_router_default<br/>USEMODULE += gnrc_sixlowpan_border_router_default<br/>USEMODULE += gnrc_uhcpc"]
    end
    
    subgraph "Network Threads"
        RadioNetif["IEEE 802.15.4 Interface<br/>gnrc_netif (radio)"]
        EthNetif["Ethernet Interface<br/>gnrc_netif (ethos/slip)"]
        IPv6Router["IPv6 Router Thread<br/>gnrc_ipv6 (forwarding enabled)"]
        SixlowpanBr["6LoWPAN Border Router<br/>gnrc_sixlowpan_br"]
    end
    
    subgraph "Prefix Management"
        UHCPC["Upstream DHCPv6 Client<br/>gnrc_uhcpc"]
        PrefixDelegation["Prefix Delegation<br/>(to radio network)"]
    end
    
    BrMakefile --> RadioNetif
    BrMakefile --> EthNetif
    BrMakefile --> IPv6Router
    BrMakefile --> SixlowpanBr
    BrMakefile --> UHCPC
    
    BrMain --> IPv6Router
    
    RadioNetif -.packets.-> IPv6Router
    EthNetif -.packets.-> IPv6Router
    IPv6Router -.routes between.-> RadioNetif
    IPv6Router -.routes between.-> EthNetif
    
    SixlowpanBr -.manages.-> RadioNetif
    UHCPC -.obtains prefix from.-> EthNetif
    UHCPC --> PrefixDelegation
    PrefixDelegation -.configures.-> RadioNetif
```

**Sources:** [examples/gnrc_border_router/](), [sys/net/gnrc/routing/](), Network stack (Diagram 2)

---

## Common Application Patterns

### Pattern 1: Shell-Based Interactive Application

Most RIOT examples include an interactive shell for runtime control and debugging.

**Makefile Module Selection:**
```makefile
USEMODULE += shell
USEMODULE += shell_cmds_default
USEMODULE += ps
```

**Main Function Pattern:**
```c
int main(void)
{
    /* Application-specific initialization */
    puts("RIOT application starting");
    
    /* Start shell (blocks in event loop) */
    char line_buf[SHELL_DEFAULT_BUFSIZE];
    shell_run(NULL, line_buf, SHELL_DEFAULT_BUFSIZE);
    
    return 0;
}
```

**Sources:** [examples/default/main.c](), [sys/shell/]()

### Pattern 2: Network Stack Integration with Packet Dumping

The `gnrc_pktdump` module is commonly used in networking examples to visualize received packets.

```mermaid
graph LR
    subgraph "Application Thread"
        Main["main()<br/>Register pktdump"]
        PktdumpInit["gnrc_pktdump_init()"]
        NetregRegister["gnrc_netreg_register()"]
    end
    
    subgraph "GNRC Network Stack"
        IPv6Thread["IPv6 Thread"]
        UDPThread["UDP Thread"]
        NetAPI["gnrc_netapi_dispatch()"]
    end
    
    subgraph "Pktdump Thread"
        PktdumpEventloop["_eventloop()<br/>(sys/net/gnrc/pktdump/gnrc_pktdump.c:161-196)"]
        MsgReceive["msg_receive()"]
        DumpFunction["_dump()<br/>(gnrc_pktdump.c:142-159)"]
        DumpSnip["_dump_snip()<br/>(gnrc_pktdump.c:49-140)"]
    end
    
    Main --> PktdumpInit
    PktdumpInit --> PktdumpEventloop
    PktdumpInit --> NetregRegister
    
    IPv6Thread --> NetAPI
    UDPThread --> NetAPI
    NetAPI -.GNRC_NETAPI_MSG_TYPE_RCV.-> MsgReceive
    
    MsgReceive --> DumpFunction
    DumpFunction --> DumpSnip
    DumpSnip -.parses & prints.-> DumpSnip
```

**Packet Dump Implementation Details:**

The `gnrc_pktdump` module [sys/net/gnrc/pktdump/gnrc_pktdump.c:161-196]() runs an event loop that receives packets via GNRC's messaging system. When a packet arrives:

1. **Message Reception:** [gnrc_pktdump.c:173]() receives `GNRC_NETAPI_MSG_TYPE_RCV` or `GNRC_NETAPI_MSG_TYPE_SND` messages
2. **Packet Iteration:** [gnrc_pktdump.c:148-155]() walks the packet snip chain, counting snips and total size
3. **Protocol Parsing:** [gnrc_pktdump.c:53-134]() switches on `pkt->type` to parse headers:
   - `GNRC_NETTYPE_NETIF`: Network interface headers
   - `GNRC_NETTYPE_SIXLOWPAN`: 6LoWPAN headers
   - `GNRC_NETTYPE_IPV6`: IPv6 headers
   - `GNRC_NETTYPE_ICMPV6`: ICMPv6 headers
   - `GNRC_NETTYPE_UDP`: UDP headers
   - `GNRC_NETTYPE_TCP`: TCP headers
4. **Hex Dump:** [gnrc_pktdump.c:138]() displays remaining payload data
5. **Buffer Release:** [gnrc_pktdump.c:158]() releases packet buffer back to `pktbuf`

**Registration Example:**
```c
/* Initialize pktdump thread */
gnrc_pktdump_pid = gnrc_pktdump_init();

/* Register for all IPv6 packets */
gnrc_netreg_entry_t dump_entry = GNRC_NETREG_ENTRY_INIT_PID(
    GNRC_NETREG_DEMUX_CTX_ALL,
    gnrc_pktdump_pid
);
gnrc_netreg_register(GNRC_NETTYPE_IPV6, &dump_entry);
```

**Sources:** [sys/net/gnrc/pktdump/gnrc_pktdump.c](), [sys/net/gnrc/netreg/]()

### Pattern 3: Auto-Initialization

RIOT's `auto_init` system automatically initializes modules based on compile-time configuration. Applications rarely need manual initialization.

**Automatic Network Interface Initialization:**

```mermaid
graph TB
    subgraph "Build Configuration"
        Makefile["USEMODULE += gnrc_netdev_default<br/>USEMODULE += auto_init_gnrc_netif"]
    end
    
    subgraph "auto_init Sequence"
        AutoInit["auto_init_modules()<br/>(called before main)"]
        AutoInitNetif["auto_init_netif()<br/>Priority: 50"]
    end
    
    subgraph "Network Interface Creation"
        NetdevEnum["Enumerate netdev devices"]
        NetifCreate["gnrc_netif_create()<br/>for each device"]
        NetifThread["gnrc_netif thread<br/>per interface"]
    end
    
    subgraph "Default Configuration"
        IPv6Auto["IPv6 autoconfiguration"]
        LinkLocalAddr["Link-local address<br/>(fe80::)"]
        MulticastJoin["Join ff02::1<br/>(all-nodes)"]
    end
    
    Makefile --> AutoInit
    AutoInit --> AutoInitNetif
    AutoInitNetif --> NetdevEnum
    NetdevEnum --> NetifCreate
    NetifCreate --> NetifThread
    
    NetifThread --> IPv6Auto
    IPv6Auto --> LinkLocalAddr
    IPv6Auto --> MulticastJoin
```

**Auto-Init Priority Levels:**

| Priority | Module Type | Examples |
|----------|-------------|----------|
| 10-20 | Board/CPU initialization | Clock, GPIO setup |
| 30-40 | Peripheral drivers | SPI, I2C, UART |
| 50 | Network interfaces | `auto_init_netif` |
| 60-70 | Network protocols | IPv6 stack |
| 80-90 | Application services | SAUL, storage |

**Sources:** [sys/auto_init/](), [sys/net/gnrc/netif/init_devs/]()

---

## Building and Running Examples

### Build Process

```mermaid
graph LR
    subgraph "Developer Actions"
        CD["cd examples/gnrc_networking"]
        Make["make BOARD=native"]
    end
    
    subgraph "Build System Processing"
        BoardSelect["Select board config<br/>(boards/native/Makefile.include)"]
        ModuleDeps["Resolve dependencies<br/>(Makefile.dep files)"]
        Compile["Compile modules<br/>(*.c -> *.o)"]
        Link["Link application<br/>(*.o -> *.elf)"]
    end
    
    subgraph "Build Outputs"
        BinDir["bin/native/"]
        ElfFile["gnrc_networking.elf"]
    end
    
    CD --> Make
    Make --> BoardSelect
    BoardSelect --> ModuleDeps
    ModuleDeps --> Compile
    Compile --> Link
    Link --> BinDir
    BinDir --> ElfFile
```

### Common Build Targets

| Target | Purpose | Example |
|--------|---------|---------|
| `all` (default) | Build application | `make BOARD=samr21-xpro` |
| `flash` | Build and flash to hardware | `make BOARD=samr21-xpro flash` |
| `term` | Open serial terminal | `make BOARD=samr21-xpro term` |
| `debug` | Start GDB debug session | `make BOARD=samr21-xpro debug` |
| `clean` | Remove build artifacts | `make clean` |

### Running on Native (Host Emulation)

The `native` board allows running RIOT applications on Linux/macOS for development and testing.

**Build and Run:**
```bash
cd examples/gnrc_networking
make BOARD=native
bin/native/gnrc_networking.elf
```

**With TAP Interface (for networking):**
```bash
# Requires root for TAP interface creation
sudo bin/native/gnrc_networking.elf tap0
```

**Native Platform Features:**
- Network emulation via TAP interfaces
- Multiple RIOT instances on one host
- GDB debugging support
- Fast compilation and iteration

**Sources:** [examples/README.md](), [cpu/native/](), Native Platform documentation (#5.1)

### Running on Hardware

**Example: AT86RF2xx Radio on SAMR21-Xpro:**
```bash
cd examples/gnrc_networking
make BOARD=samr21-xpro flash term

# In terminal:
> ifconfig
Iface  6  HWaddr: 3E:1F  Channel: 26  NID: 0x23
          Long HWaddr: 02:00:00:00:00:00:3E:1F
          TX-Power: 0dBm  State: IDLE  max. Retrans.: 3
          AUTOACK  ACK_REQ  CSMA  L2-PDU:102
          Source address length: 8
          Link type: wireless
          inet6 addr: fe80::ff:fe00:3e1f  scope: link  VAL
          inet6 group: ff02::1
          inet6 group: ff02::1:ff00:3e1f

> ping fe80::ff:fe00:1234
12 bytes from fe80::ff:fe00:1234: icmp_seq=0 ttl=64 time=5.432 ms
```

**Sources:** [examples/gnrc_networking/README.md](), Board-specific documentation (#2.3)

---

## Example Application Reference

### Comprehensive Example List

```mermaid
graph TB
    subgraph "Basic Examples"
        HelloWorld["hello-world<br/>(minimal)"]
        Default["default<br/>(shell)"]
        ThreadBasic["thread_basic<br/>(threading)"]
    end
    
    subgraph "Networking Examples"
        GnrcNet["gnrc_networking<br/>(IPv6 + shell)"]
        GnrcBorder["gnrc_border_router<br/>(6LoWPAN BR)"]
        EmcuteEx["emcute_mqttsn<br/>(MQTT-SN)"]
        RPLudp["rpl_udp<br/>(RPL routing)"]
    end
    
    subgraph "Protocol Examples"
        Gcoap["gcoap<br/>(CoAP server)"]
        NanocoapSrv["nanocoap_server<br/>(minimal CoAP)"]
        CordEP["cord_ep<br/>(RD client)"]
    end
    
    subgraph "Hardware Examples"
        SaulEx["saul<br/>(sensors)"]
        SDcardEx["filesystem<br/>(SD card)"]
        LoRaMAC["lorawan<br/>(LoRa)"]
    end
    
    subgraph "Advanced Examples"
        CCNliteRelay["ccn-lite-relay<br/>(NDN/CCN)"]
        Lwm2m["lwm2m<br/>(LwM2M client)"]
        SuitUpdate["suit_update<br/>(OTA updates)"]
    end
    
    HelloWorld -.uses.-> Default
    Default -.extends.-> GnrcNet
    GnrcNet -.extends.-> GnrcBorder
    GnrcNet -.uses network.-> Gcoap
    GnrcNet -.uses network.-> EmcuteEx
```

### Key Examples by Use Case

| Use Case | Example | Key Features |
|----------|---------|--------------|
| Getting started | `hello-world` | Minimal, no dependencies |
| Interactive debugging | `default` | Shell with system commands |
| IPv6 networking | `gnrc_networking` | Full IPv6 stack, ICMPv6 echo, UDP |
| 6LoWPAN gateway | `gnrc_border_router` | Radio-to-Ethernet routing, prefix delegation |
| CoAP client/server | `gcoap` | Resource handlers, observe, block transfer |
| MQTT-SN pub/sub | `emcute_mqttsn` | MQTT-SN over UDP, topic registration |
| Sensor reading | `saul` | Generic sensor/actuator interface |
| File storage | `filesystem` | VFS, FAT filesystem on SD card |
| BLE networking | `nimble_*` | BLE peripheral/central, GATT services |
| LoRaWAN | `lorawan` | OTAA/ABP join, uplink/downlink |

**Sources:** [examples/]() directory structure, example README files

---

## Application Makefile Patterns

### Typical Example Makefile

```makefile
# Application name
APPLICATION = gnrc_networking

# Board selection (can be overridden)
BOARD ?= native

# RIOT base directory
RIOTBASE ?= $(CURDIR)/../..

# Core modules
USEMODULE += auto_init_gnrc_netif
USEMODULE += gnrc_ipv6_default
USEMODULE += gnrc_icmpv6_echo

# Shell and commands
USEMODULE += shell
USEMODULE += shell_cmds_default
USEMODULE += ps

# Optional: packet dumping
USEMODULE += gnrc_pktdump

# Include RIOT build system
include $(RIOTBASE)/Makefile.include
```

### Conditional Module Selection

```makefile
# Enable 6LoWPAN only for IEEE 802.15.4 boards
ifneq (,$(filter gnrc_netdev_default,$(USEMODULE)))
  USEMODULE += gnrc_sixlowpan_default
endif

# Enable gcoap server for CoAP examples
ifneq (,$(filter gcoap,$(USEMODULE)))
  USEMODULE += fmt
  USEMODULE += od
endif
```

### Board Compatibility

```makefile
# Features required by this application
FEATURES_REQUIRED += periph_uart
FEATURES_REQUIRED += periph_timer

# Optional features
FEATURES_OPTIONAL += periph_gpio
FEATURES_OPTIONAL += periph_spi

# Boards without required features will fail build
# with helpful error message
```

**Sources:** [examples/*/Makefile](), [makefiles/](), Build system (#2)

---

## Summary

RIOT example applications provide practical demonstrations of system features ranging from minimal kernel usage to complex protocol implementations. Key takeaways:

1. **Consistent Structure:** All examples follow the same directory layout and Makefile patterns
2. **Auto-Initialization:** Most module setup happens automatically based on `USEMODULE` declarations
3. **Shell Integration:** Interactive shells enable runtime control and debugging
4. **Layered Complexity:** Examples range from `hello-world` (kernel only) to `gnrc_border_router` (full network stack)
5. **Protocol Dumping:** The `gnrc_pktdump` module provides essential packet inspection capabilities
6. **Native Support:** Host emulation enables rapid development without hardware

Example applications serve as living documentation and are the recommended starting point for new RIOT projects.

**Sources:** [examples/]() directory, build system documentation (#2), application services architecture (Diagram 6)

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unittests/Makefile](tests/unittests/Makefile)

</details>



RIOT OS provides a unit testing framework for testing individual modules in isolation. The framework is built on embUnit, a lightweight unit testing library designed for embedded systems. Tests are automatically discovered from `tests-*/` directories and compiled into a single test application. For information about continuous integration infrastructure, see page 2.4.

## Overview

The unit testing system consists of:
- **embUnit module**: Provides test runner, assertions, and test fixtures
- **Test discovery**: Automatic detection of test suites in `tests-*/` directories
- **Build integration**: Test compilation via [tests/unittests/Makefile:1-96]()
- **Test suites**: Individual test modules in `tests/unittests/tests-*/` directories

Tests execute on the `native` board for development or on hardware boards for validation. The `embunit` module is included via `USEMODULE += embunit` at [tests/unittests/Makefile:8]().

```mermaid
graph TB
    subgraph "Test Discovery Phase"
        UNIT_TEST_SEARCH_DIRS["UNIT_TEST_SEARCH_DIRS variable"]
        UNIT_TESTS_MAKEFILES["UNIT_TESTS_MAKEFILES\n(wildcard tests-*/Makefile)"]
        UNIT_TESTS["UNIT_TESTS\n(list of test suite names)"]
    end
    
    subgraph "Build Configuration"
        DIRS["DIRS variable\n(directories to build)"]
        BASELIBS["BASELIBS\n(test .module files)"]
        TEST_SUITES_CFLAGS["TEST_SUITES CFLAGS\n(defines test list)"]
    end
    
    subgraph "Runtime Components"
        embunit_module["embunit module"]
        test_main["main() function"]
        test_runner["embUnit test runner"]
    end
    
    UNIT_TEST_SEARCH_DIRS --> UNIT_TESTS_MAKEFILES
    UNIT_TESTS_MAKEFILES --> UNIT_TESTS
    UNIT_TESTS --> DIRS
    UNIT_TESTS --> BASELIBS
    UNIT_TESTS --> TEST_SUITES_CFLAGS
    
    TEST_SUITES_CFLAGS --> test_main
    test_main --> test_runner
    test_runner --> embunit_module
```

Sources: [tests/unittests/Makefile:11-58]()

## Test Discovery and Build Process

The [tests/unittests/Makefile:1-96]() implements automatic test discovery and compilation. The process operates in several phases:

### Discovery Phase

1. **Search directories**: `UNIT_TEST_SEARCH_DIRS` defaults to `$(CURDIR)` but can include `EXTERNAL_UNITTEST_DIRS` for out-of-tree tests [tests/unittests/Makefile:11-13]()

2. **Test suite detection**: 
   - If `UNIT_TESTS` is unspecified and no `tests-*` goal is provided, all `tests-*/Makefile` files are discovered via wildcard [tests/unittests/Makefile:18-22]()
   - If specific test names are provided on command line, they are extracted from goals [tests/unittests/Makefile:24]()

3. **Makefile location**: For named tests, the system searches all `UNIT_TEST_SEARCH_DIRS` for matching `tests-*/Makefile` files [tests/unittests/Makefile:29-36]()

```mermaid
flowchart TD
    START["Build invoked"]
    CHECK_UNIT_TESTS{"UNIT_TESTS\ndefined?"}
    CHECK_GOALS{"tests-* in\nMAKECMDGOALS?"}
    WILDCARD["Wildcard search:\ntests-*/Makefile"]
    EXTRACT_GOALS["Extract tests-*\nfrom goals"]
    LOCATE["Search all\nUNIT_TEST_SEARCH_DIRS"]
    MAKEFILES["UNIT_TESTS_MAKEFILES\nset"]
    
    START --> CHECK_UNIT_TESTS
    CHECK_UNIT_TESTS -->|No| CHECK_GOALS
    CHECK_UNIT_TESTS -->|Yes| LOCATE
    CHECK_GOALS -->|Yes| EXTRACT_GOALS
    CHECK_GOALS -->|No| WILDCARD
    WILDCARD --> MAKEFILES
    EXTRACT_GOALS --> LOCATE
    LOCATE --> MAKEFILES
```

Sources: [tests/unittests/Makefile:15-36]()

### Build Configuration Phase

After discovery, the build system configures compilation:

1. **Module directories**: `UNIT_TEST_DIRS` is extracted from `UNIT_TESTS_MAKEFILES` and added to `DIRS` [tests/unittests/Makefile:51-54]()

2. **Test suite inclusion**: Each test directory's `Makefile.include` is included if present [tests/unittests/Makefile:57]()

3. **Library list**: Test suite modules are added to `BASELIBS` as `<testname>.module` [tests/unittests/Makefile:58]()

4. **Test list macro**: The `TEST_SUITES` C macro is defined with comma-separated test names [tests/unittests/Makefile:88]()

Sources: [tests/unittests/Makefile:51-58](), [tests/unittests/Makefile:88]()

## Test Suite Structure

Test suites are organized in `tests/unittests/tests-*/` directories. Each test suite directory must contain:

- Test source files (`.c` files with test implementations)
- Optional `Makefile.include` for suite-specific build configuration

The common header files are accessible via `-I$(RIOTBASE)/tests/unittests/common` [tests/unittests/Makefile:60]().

### Directory Layout

```
tests/unittests/
├── Makefile                       # Main unittest orchestration
├── common/                        # Shared test utilities
│   └── tests-*.h                  # Common test headers
├── tests-<component>/             # Individual test suite
│   ├── tests-<component>.c        # Test implementation
│   └── Makefile.include           # Optional build config
└── tests-<another>/               # Another test suite
```

Each `tests-*` directory is compiled as a separate module, with the module name derived from the directory name. The modules are linked into `BASELIBS` as `<dirname>.module` [tests/unittests/Makefile:58]().

Sources: [tests/unittests/Makefile:51-60]()

## embUnit Integration

The `embunit` module provides the core testing infrastructure. It is included via `USEMODULE += embunit` at [tests/unittests/Makefile:8]().

### embUnit Components

| Component | Purpose | Usage |
|-----------|---------|-------|
| Test fixtures | Setup/teardown functions | Called before/after each test |
| Test assertions | Condition verification | `TEST_ASSERT`, `TEST_ASSERT_EQUAL_INT`, etc. |
| Test runner | Executes registered tests | Invoked from `main()` |
| Test registry | Tracks all test suites | Populated via `TEST_SUITE` macros |

The framework provides macros for defining test suites and test cases. Test suites are registered at compile time, and the list of active suites is passed to the test runner via the `TEST_SUITES` preprocessor definition [tests/unittests/Makefile:88]().

When no test suites are configured, the `NO_TEST_SUITES` macro is defined [tests/unittests/Makefile:85]().

Sources: [tests/unittests/Makefile:8](), [tests/unittests/Makefile:85-88]()

## Build System Configuration

### Module Disabling

Auto-initialization modules are disabled to ensure controlled test environment [tests/unittests/Makefile:44]():

```
DISABLE_MODULE += auto_init auto_init_%
```

### Feature Blacklisting

The `highlevel_stdio` feature is blacklisted because boards using stdio via CDC ACM require `auto_init` to initialize USB [tests/unittests/Makefile:48]().

### Stack Size Configuration

The main thread stack size is increased for unit tests [tests/unittests/Makefile:63]():

```
CFLAGS += -DTHREAD_STACKSIZE_MAIN=THREAD_STACKSIZE_LARGE
```

The main thread is also configured to terminate when returning from `main()` [tests/unittests/Makefile:64]():

```
CFLAGS += -DCONFIG_CORE_EXIT_WITH_MAIN=1
```

### Address Sanitizer Support

For `native32` and `native64` boards, Address Sanitizer (ASAN) flags are added if the board is in `ASAN_BOARDS` [tests/unittests/Makefile:66-71]():

```
ASAN_BOARDS ?= native32 native64
ifneq (, $(filter $(ASAN_BOARDS), $(BOARD)))
  CFLAGS += $(CFLAGS_ASAN)
  LINKFLAGS += $(LINKFLAGS_ASAN)
endif
```

### Toolchain-Specific Blacklisting

When using the LLVM toolchain, `native32` and `native64` are blacklisted from CI due to floating-point exception bugs [tests/unittests/Makefile:38-42]().

Sources: [tests/unittests/Makefile:38-71]()

## Running Tests

### Execution Commands

Build and run all discovered test suites:
```
make -C tests/unittests all term
```

Build and run specific test suites:
```
make -C tests/unittests tests-<name> tests-<other> all term
```

Query available test suites:
```
make -C tests/unittests info-unittests
```

The `info-unittests` target outputs the value of `UNIT_TESTS` [tests/unittests/Makefile:79-80]().

### Test Selection Logic

```mermaid
flowchart TD
    START["make invoked"]
    CHECK_VAR{"UNIT_TESTS\nvariable set?"}
    CHECK_GOAL{"tests-* in\nMAKECMDGOALS?"}
    WILDCARD_SEARCH["Wildcard:\ntests-*/Makefile"]
    GOAL_FILTER["Filter tests-*\nfrom MAKECMDGOALS"]
    RESOLVE["Resolve makefiles\nin search dirs"]
    SET_TESTS["UNIT_TESTS set"]
    
    START --> CHECK_VAR
    CHECK_VAR -->|Yes| RESOLVE
    CHECK_VAR -->|No| CHECK_GOAL
    CHECK_GOAL -->|Yes| GOAL_FILTER
    CHECK_GOAL -->|No| WILDCARD_SEARCH
    GOAL_FILTER --> RESOLVE
    WILDCARD_SEARCH --> SET_TESTS
    RESOLVE --> SET_TESTS
```

Sources: [tests/unittests/Makefile:15-36](), [tests/unittests/Makefile:79-80]()

### Phony Targets

Each test suite name is declared as a `.PHONY` target [tests/unittests/Makefile:75](), allowing invocation as:
```
make -C tests/unittests tests-core
```

These phony targets depend on the `all` target [tests/unittests/Makefile:82](), ensuring the application is built before attempting to run tests.

Sources: [tests/unittests/Makefile:75](), [tests/unittests/Makefile:82]()

## External Test Directories

The `EXTERNAL_UNITTEST_DIRS` variable allows including out-of-tree test suites [tests/unittests/Makefile:11](). This enables:

- Tests maintained in separate repositories
- Application-specific test suites
- Third-party module testing

External directories are canonicalized (absolute path with trailing slash) and added to `UNIT_TEST_SEARCH_DIRS` [tests/unittests/Makefile:13](). The test discovery process treats external and in-tree tests identically.

Example usage:
```
EXTERNAL_UNITTEST_DIRS=/path/to/external/tests make -C tests/unittests
```

Sources: [tests/unittests/Makefile:11-13]()

## Special Build Considerations

### GNRC Socket Headers

When `gnrc_sock` is not in `USEMODULE`, the build system still adds the GNRC sock include path to allow building nanocoap tests [tests/unittests/Makefile:92-95]():

```
ifeq (,$(filter gnrc_sock,$(USEMODULE)))
  CFLAGS +=-I$(RIOTBASE)/sys/net/gnrc/sock/include
endif
```

This ensures `sock_types.h` is accessible for standalone nanocoap testing.

Sources: [tests/unittests/Makefile:92-95]()

## Makefile Hierarchy

The unit test Makefile includes files in this order:

1. `../Makefile.tests_common` - Common test infrastructure [tests/unittests/Makefile:6]()
2. Individual test suite `Makefile.include` files [tests/unittests/Makefile:57]()
3. `$(RIOTBASE)/Makefile.include` - Main RIOT build system [tests/unittests/Makefile:73]()

This layering ensures test-specific configuration overrides common test settings, which in turn override base RIOT settings.

Sources: [tests/unittests/Makefile:6](), [tests/unittests/Makefile:57](), [tests/unittests/Makefile:73]()

## Best Practices for Unit Testing in RIOT OS

1. **Test in isolation**: Mock dependencies to isolate the component being tested
2. **Keep tests small**: Each test should verify a single aspect of functionality
3. **Descriptive test names**: Use clear naming that describes what is being tested
4. **Check edge cases**: Test boundary conditions and error handling
5. **Avoid hardware-specific assumptions**: Make tests portable across different boards
6. **Add new tests when fixing bugs**: Each bug fix should include a test case that would have caught the bug

## Adding New Test Suites

To add a new test suite:

1. Create a new directory under `tests/unittests/` named `tests-<component>`
2. Create test source files implementing your test cases
3. Create a Makefile.include if special build configuration is needed
4. The main unit test Makefile will automatically discover and include your new test suite

Sources: [tests/unittests/Makefile:10-13](), [tests/unittests/Makefile:29-31]()