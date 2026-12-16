<!-- source: DeepWiki mcp.deepwiki.com · repo contiki-ng/contiki-ng · page 4 Application Layer · fetched 2026-11-19 -->

# Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/platform/cc26x0-cc13x0/launchpad/board-buttons.c](arch/platform/cc26x0-cc13x0/launchpad/board-buttons.c)
- [examples/6tisch/timesync-demo/Makefile](examples/6tisch/timesync-demo/Makefile)
- [examples/6tisch/timesync-demo/README.md](examples/6tisch/timesync-demo/README.md)
- [examples/6tisch/timesync-demo/node.c](examples/6tisch/timesync-demo/node.c)
- [examples/6tisch/timesync-demo/project-conf.h](examples/6tisch/timesync-demo/project-conf.h)
- [examples/libs/logging/Makefile](examples/libs/logging/Makefile)
- [examples/libs/logging/README.md](examples/libs/logging/README.md)
- [examples/libs/logging/logging.c](examples/libs/logging/logging.c)
- [examples/libs/logging/project-conf.h](examples/libs/logging/project-conf.h)
- [examples/libs/timers/Makefile](examples/libs/timers/Makefile)
- [examples/libs/timers/all-timers.c](examples/libs/timers/all-timers.c)
- [examples/libs/trickle-library/Makefile](examples/libs/trickle-library/Makefile)
- [examples/mqtt-client/mqtt-client.c](examples/mqtt-client/mqtt-client.c)
- [examples/mqtt-client/project-conf.h](examples/mqtt-client/project-conf.h)
- [examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/cc26x0-web-demo.c](examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/cc26x0-web-demo.c)
- [examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/mqtt-client.c](examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/mqtt-client.c)
- [os/net/app-layer/mqtt/mqtt-prop.c](os/net/app-layer/mqtt/mqtt-prop.c)
- [os/net/app-layer/mqtt/mqtt-prop.h](os/net/app-layer/mqtt/mqtt-prop.h)
- [os/net/app-layer/mqtt/mqtt.c](os/net/app-layer/mqtt/mqtt.c)
- [os/net/app-layer/mqtt/mqtt.h](os/net/app-layer/mqtt/mqtt.h)
- [os/net/ipv6/sicslowpan.h](os/net/ipv6/sicslowpan.h)
- [os/net/ipv6/uip-debug.h](os/net/ipv6/uip-debug.h)
- [os/net/ipv6/uiplib.c](os/net/ipv6/uiplib.c)
- [os/net/ipv6/uiplib.h](os/net/ipv6/uiplib.h)
- [os/services/lwm2m/lwm2m-queue-mode-object.h](os/services/lwm2m/lwm2m-queue-mode-object.h)
- [os/services/lwm2m/lwm2m-queue-mode.h](os/services/lwm2m/lwm2m-queue-mode.h)
- [os/services/shell/shell-commands.c](os/services/shell/shell-commands.c)
- [os/services/shell/shell-commands.h](os/services/shell/shell-commands.h)
- [os/services/shell/shell.c](os/services/shell/shell.c)
- [os/services/shell/shell.h](os/services/shell/shell.h)
- [os/sys/autostart.c](os/sys/autostart.c)
- [os/sys/autostart.h](os/sys/autostart.h)
- [os/sys/log-conf.h](os/sys/log-conf.h)
- [os/sys/log.c](os/sys/log.c)
- [os/sys/log.h](os/sys/log.h)

</details>



The Application Layer in Contiki-NG provides abstractions, protocols, and utilities for building IoT applications. This document covers the core components that enable application development, including the process and event system, timers, MQTT client, shell interface, and logging system. For information about the network stack that supports these application layer components, see [Network Stack](#3).

## Overview

The Contiki-NG Application Layer sits atop the operating system core and network stack, providing developers with the tools needed to build applications for resource-constrained IoT devices. The key components include:

```mermaid
graph TD
    subgraph "Application Layer"
        Process["Process & Event System"]
        Timers["Timer Subsystems"]
        MQTT["MQTT Client"]
        Shell["Shell Interface"]
        Logging["Logging System"]
    end

    Process --> Timers
    Process --> MQTT
    Process --> Shell
    
    Logging -->|"Used by"| Process
    Logging -->|"Used by"| MQTT
    Logging -->|"Used by"| Shell
    
    MQTT -->|"Uses"| NetworkStack["Network Stack"]
    Shell -->|"Interfaces with"| NetworkStack
    
    style Process fill:#f5f5f5,stroke:#333
    style Timers fill:#f5f5f5,stroke:#333
    style MQTT fill:#f5f5f5,stroke:#333
    style Shell fill:#f5f5f5,stroke:#333
    style Logging fill:#f5f5f5,stroke:#333
    style NetworkStack fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/process.h](), [os/sys/ctimer.h](), [os/net/app-layer/mqtt/mqtt.h](), [os/services/shell/shell.h](), [os/sys/log.h]()

## Process and Event System

The Process and Event System forms the foundation of Contiki-NG's application model, providing a lightweight cooperative threading mechanism based on protothreads.

### Process Abstraction

A process in Contiki-NG is defined using the `PROCESS()` macro, which creates a protothread function that runs when events are delivered to it. Processes are scheduled cooperatively, meaning they must yield control explicitly.

```mermaid
graph TD
    subgraph "Process Lifecycle"
        Init["PROCESS_BEGIN()"]
        Running["Running State"]
        Waiting["Waiting (yield)"]
        Exit["PROCESS_END()"]
    end
    
    Init --> Running
    Running -->|"PROCESS_YIELD()"| Waiting
    Waiting -->|"Event received"| Running
    Running -->|"Task complete"| Exit
    
    subgraph "Event Types"
        NONE["PROCESS_EVENT_NONE"]
        INIT["PROCESS_EVENT_INIT"]
        POLL["PROCESS_EVENT_POLL"]
        EXIT["PROCESS_EVENT_EXIT"]
        CONTINUE["PROCESS_EVENT_CONTINUE"]
        TIMER["PROCESS_EVENT_TIMER"]
    end
    
    style Init fill:#f5f5f5,stroke:#333
    style Running fill:#f5f5f5,stroke:#333
    style Waiting fill:#f5f5f5,stroke:#333
    style Exit fill:#f5f5f5,stroke:#333
    style NONE fill:#f5f5f5,stroke:#333
    style INIT fill:#f5f5f5,stroke:#333
    style POLL fill:#f5f5f5,stroke:#333
    style EXIT fill:#f5f5f5,stroke:#333
    style CONTINUE fill:#f5f5f5,stroke:#333
    style TIMER fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/process.c](), [os/sys/process.h](), [doc/programming/Processes-and-events.md]()

### Process API

The key functions and macros for process management include:

| Function/Macro | Description |
|----------------|-------------|
| `PROCESS(name, strname)` | Defines a process |
| `PROCESS_THREAD(name, ev, data)` | Defines a process thread function |
| `PROCESS_BEGIN()` | Starts a process thread |
| `PROCESS_END()` | Ends a process thread |
| `PROCESS_WAIT_EVENT()` | Waits for any event |
| `PROCESS_WAIT_EVENT_UNTIL(c)` | Waits for an event with a condition |
| `PROCESS_YIELD()` | Yields execution to other processes |
| `process_start(p, data)` | Starts a process |
| `process_exit(p)` | Exits a process |
| `process_post(p, ev, data)` | Posts an event to a process |
| `process_poll(p)` | Polls a process |

Sources: [os/sys/process.c:119-225](), [os/sys/process.h:121-201]()

## Timer Subsystems

Contiki-NG provides several timer abstractions for various timing needs:

### Timer Types

```mermaid
graph TD
    subgraph "Timer Subsystems"
        Timer["Timer - Simple timer"]
        STimer["STimer - Second-level timer"]
        ETimer["ETimer - Event timer"]
        CTimer["CTimer - Callback timer"]
    end
    
    Timer -->|"Basic timing"| App["Applications"]
    STimer -->|"Second-level timing"| App
    ETimer -->|"Event-based timing"| Process["Process system"]
    CTimer -->|"Callback-based timing"| App
    
    CTimer -->|"Uses"| ETimer
    ETimer -->|"Posts events to"| Process
    
    style Timer fill:#f5f5f5,stroke:#333
    style STimer fill:#f5f5f5,stroke:#333
    style ETimer fill:#f5f5f5,stroke:#333
    style CTimer fill:#f5f5f5,stroke:#333
    style App fill:#f5f5f5,stroke:#333
    style Process fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/ctimer.c](), [os/sys/ctimer.h](), [os/sys/etimer.c](), [os/sys/etimer.h](), [os/sys/stimer.c](), [os/sys/stimer.h]()

### Callback Timers (CTimer)

Callback timers execute a specified function when they expire, providing a convenient way to schedule actions.

```c
struct ctimer {
  struct ctimer *next;
  struct etimer etimer;
  struct process *p;
  void (*f)(void *);
  void *ptr;
};
```

Key functions for callback timers:

| Function | Description |
|----------|-------------|
| `ctimer_set(c, t, f, ptr)` | Sets a callback timer |
| `ctimer_reset(c)` | Resets a timer with the same interval |
| `ctimer_restart(c)` | Restarts a timer from current time |
| `ctimer_stop(c)` | Stops a timer |
| `ctimer_expired(c)` | Checks if a timer has expired |

Sources: [os/sys/ctimer.c:84-168](), [os/sys/ctimer.h:62-69]()

## MQTT Client

The MQTT client provides a publish/subscribe messaging protocol implementation for IoT applications. It supports MQTT versions 3.1, 3.1.1, and 5, with various quality of service levels.

### MQTT Architecture

```mermaid
graph TD
    subgraph "MQTT Client Architecture"
        API["MQTT API"]
        Conn["Connection Management"]
        PubSub["Pub/Sub Handling"]
        QoS["QoS Implementation"]
        Will["Last Will & Testament"]
        Auth["Authentication"]
        Props["MQTTv5 Properties"]
    end
    
    App["Application"] -->|"Uses"| API
    API -->|"Manages"| Conn
    API -->|"Uses"| PubSub
    API -->|"Configures"| QoS
    API -->|"Sets"| Will
    API -->|"Provides"| Auth
    API -->|"Sets"| Props
    
    Conn -->|"Sends/Receives"| TCP["TCP Socket"]
    
    subgraph "Event Handling"
        Callbacks["Event Callbacks"]
        Events["MQTT Events"]
    end
    
    Conn -->|"Triggers"| Events
    Events -->|"Call"| Callbacks
    Callbacks -->|"Notify"| App
    
    style API fill:#f5f5f5,stroke:#333
    style Conn fill:#f5f5f5,stroke:#333
    style PubSub fill:#f5f5f5,stroke:#333
    style QoS fill:#f5f5f5,stroke:#333
    style Will fill:#f5f5f5,stroke:#333
    style Auth fill:#f5f5f5,stroke:#333
    style Props fill:#f5f5f5,stroke:#333
    style App fill:#f5f5f5,stroke:#333
    style TCP fill:#f5f5f5,stroke:#333
    style Callbacks fill:#f5f5f5,stroke:#333
    style Events fill:#f5f5f5,stroke:#333
```

Sources: [os/net/app-layer/mqtt/mqtt.c](), [os/net/app-layer/mqtt/mqtt.h](), [examples/mqtt-client/mqtt-client.c]()

### MQTT Connection States

The MQTT client maintains various connection states:

```mermaid
stateDiagram-v2
    [*] --> MQTT_CONN_STATE_NOT_CONNECTED
    MQTT_CONN_STATE_NOT_CONNECTED --> MQTT_CONN_STATE_DNS_LOOKUP: mqtt_connect()
    MQTT_CONN_STATE_DNS_LOOKUP --> MQTT_CONN_STATE_TCP_CONNECTING: DNS resolved
    MQTT_CONN_STATE_TCP_CONNECTING --> MQTT_CONN_STATE_TCP_CONNECTED: TCP connected
    MQTT_CONN_STATE_TCP_CONNECTED --> MQTT_CONN_STATE_CONNECTING_TO_BROKER: Send CONNECT
    MQTT_CONN_STATE_CONNECTING_TO_BROKER --> MQTT_CONN_STATE_CONNECTED_TO_BROKER: CONNACK received
    
    MQTT_CONN_STATE_CONNECTED_TO_BROKER --> MQTT_CONN_STATE_DISCONNECTING: mqtt_disconnect()
    MQTT_CONN_STATE_DISCONNECTING --> MQTT_CONN_STATE_NOT_CONNECTED: Disconnected
    
    MQTT_CONN_STATE_DNS_LOOKUP --> MQTT_CONN_STATE_DNS_ERROR: DNS error
    MQTT_CONN_STATE_TCP_CONNECTING --> MQTT_CONN_STATE_ERROR: TCP error
    MQTT_CONN_STATE_CONNECTING_TO_BROKER --> MQTT_CONN_STATE_ERROR: Connection error
```

Sources: [os/net/app-layer/mqtt/mqtt.h:274-287](), [os/net/app-layer/mqtt/mqtt.c:278-302]()

### MQTT API

The key functions of the MQTT client API include:

| Function | Description |
|----------|-------------|
| `mqtt_register()` | Initializes the MQTT engine |
| `mqtt_connect()` | Connects to an MQTT broker |
| `mqtt_disconnect()` | Disconnects from a broker |
| `mqtt_publish()` | Publishes a message to a topic |
| `mqtt_subscribe()` | Subscribes to a topic |
| `mqtt_unsubscribe()` | Unsubscribes from a topic |
| `mqtt_set_username_password()` | Sets authentication credentials |
| `mqtt_set_last_will()` | Configures a last will message |

Sources: [os/net/app-layer/mqtt/mqtt.h:591-754](), [os/net/app-layer/mqtt/mqtt.c:376-455]()

### MQTT Events

The client provides event callbacks for various MQTT events:

| Event | Description |
|-------|-------------|
| `MQTT_EVENT_CONNECTED` | Connected to the broker |
| `MQTT_EVENT_DISCONNECTED` | Disconnected from the broker |
| `MQTT_EVENT_PUBLISH` | Received a message from a subscribed topic |
| `MQTT_EVENT_SUBACK` | Subscription acknowledgment received |
| `MQTT_EVENT_UNSUBACK` | Unsubscription acknowledgment received |
| `MQTT_EVENT_PUBACK` | Publish acknowledgment received (QoS 1) |
| `MQTT_EVENT_ERROR` | Generic error occurred |

Sources: [os/net/app-layer/mqtt/mqtt.h:218-236](), [examples/mqtt-client/mqtt-client.c:351-421]()

## Shell Interface

The shell interface provides a command-line interface for interacting with the device. It allows executing commands for system management, diagnostics, and network operations.

### Shell Architecture

```mermaid
graph TD
    subgraph "Shell Architecture"
        Input["Shell Input"]
        Command["Command Processing"]
        Output["Shell Output"]
        Registry["Command Registry"]
    end
    
    Input -->|"Parses"| Command
    Command -->|"Looks up"| Registry
    Command -->|"Executes"| PT["Protothread function"]
    PT -->|"Produces"| Output
    
    subgraph "Command Sets"
        Built["Built-in Commands"]
        User["User Commands"]
    end
    
    Registry -->|"Contains"| Built
    Registry -->|"Contains"| User
    
    subgraph "Built-in Commands"
        Help["help"]
        Ping["ping"]
        IP["ipaddr"]
        Routes["routes"]
        RPL["rpl-*"]
        Log["log"]
    end
    
    style Input fill:#f5f5f5,stroke:#333
    style Command fill:#f5f5f5,stroke:#333
    style Output fill:#f5f5f5,stroke:#333
    style Registry fill:#f5f5f5,stroke:#333
    style Built fill:#f5f5f5,stroke:#333
    style User fill:#f5f5f5,stroke:#333
    style PT fill:#f5f5f5,stroke:#333
    style Help fill:#f5f5f5,stroke:#333
    style Ping fill:#f5f5f5,stroke:#333
    style IP fill:#f5f5f5,stroke:#333
    style Routes fill:#f5f5f5,stroke:#333
    style RPL fill:#f5f5f5,stroke:#333
    style Log fill:#f5f5f5,stroke:#333
```

Sources: [os/services/shell/shell.c](), [os/services/shell/shell.h](), [os/services/shell/shell-commands.c]()

### Shell Command Structure

Commands are defined using a protothread function that outputs text via a provided output function:

```c
PT_THREAD(cmd_help(struct pt *pt, shell_output_func output, char *args)) {
  PT_BEGIN(pt);
  // Command implementation
  SHELL_OUTPUT(output, "Help text\n");
  PT_END(pt);
}
```

The shell maintains a registry of commands in linked lists of command sets, allowing modular extension of the shell functionality.

Sources: [os/services/shell/shell-commands.c:378-393](), [os/services/shell/shell.c:88-120]()

## Logging System

The logging system provides a flexible and configurable facility for debugging and runtime diagnostics, with module-specific log levels.

### Log Levels

The logging system defines several log levels:

| Level | Value | Description |
|-------|-------|-------------|
| `LOG_LEVEL_NONE` | 0 | No logging |
| `LOG_LEVEL_ERR` | 1 | Error messages |
| `LOG_LEVEL_WARN` | 2 | Warning messages |
| `LOG_LEVEL_INFO` | 3 | Informational messages |
| `LOG_LEVEL_DBG` | 4 | Debug messages |

Sources: [os/sys/log.h:62-66]()

### Module-Specific Logging

The logging system supports per-module log levels, allowing fine-grained control over what gets logged:

```mermaid
graph TD
    subgraph "Logging System"
        LogAPI["LOG_* Macros"]
        ModuleLevel["Module-specific Levels"]
        Output["Output Formatting"]
    end
    
    App["Application"] -->|"Uses"| LogAPI
    LogAPI -->|"Checks"| ModuleLevel
    LogAPI -->|"Formats using"| Output
    
    subgraph "Module Levels"
        RPL["rpl"]
        TCPIP["tcpip"]
        IPV6["ipv6"]
        MAC["mac"]
        App_Module["Application modules"]
    end
    
    ModuleLevel -->|"Controls"| RPL
    ModuleLevel -->|"Controls"| TCPIP
    ModuleLevel -->|"Controls"| IPV6
    ModuleLevel -->|"Controls"| MAC
    ModuleLevel -->|"Controls"| App_Module
    
    style LogAPI fill:#f5f5f5,stroke:#333
    style ModuleLevel fill:#f5f5f5,stroke:#333
    style Output fill:#f5f5f5,stroke:#333
    style App fill:#f5f5f5,stroke:#333
    style RPL fill:#f5f5f5,stroke:#333
    style TCPIP fill:#f5f5f5,stroke:#333
    style IPV6 fill:#f5f5f5,stroke:#333
    style MAC fill:#f5f5f5,stroke:#333
    style App_Module fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/log.c:71-87](), [os/sys/log.h:109-139](), [os/sys/log-conf.h]()

### Log API

The logging API provides various macros for different log levels:

| Macro | Description |
|-------|-------------|
| `LOG_ERR(...)` | Logs an error message |
| `LOG_WARN(...)` | Logs a warning message |
| `LOG_INFO(...)` | Logs an info message |
| `LOG_DBG(...)` | Logs a debug message |
| `LOG_PRINT(...)` | Always prints a message |

The logger also provides special macros for logging data structures:

| Macro | Description |
|-------|-------------|
| `LOG_INFO_LLADDR(lladdr)` | Logs a link-layer address |
| `LOG_INFO_6ADDR(ipaddr)` | Logs an IPv6 address |
| `LOG_INFO_BYTES(data, length)` | Logs a byte array as hex |
| `LOG_INFO_STRING(str, length)` | Logs a string of specific length |

Sources: [os/sys/log.h:204-239](), [os/sys/log.c:92-190]()

## Conclusion

The Application Layer in Contiki-NG provides a comprehensive set of abstractions and utilities for IoT application development. Built on a lightweight event-driven process system, it offers timer services, an MQTT client for network communication, a shell interface for interaction, and a flexible logging system for debugging and diagnostics. These components work together to enable efficient applications on resource-constrained IoT devices.

---

