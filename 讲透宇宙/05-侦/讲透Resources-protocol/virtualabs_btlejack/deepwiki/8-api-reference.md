<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 8 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btlejack/interface.py](btlejack/interface.py)
- [btlejack/jobs.py](btlejack/jobs.py)
- [btlejack/link.py](btlejack/link.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



This page provides a comprehensive reference for BTLEjack's programming interface. It documents the core classes, methods, and their parameters for developers who want to use BTLEjack programmatically or extend its functionality. For information about command-line usage, see [Core Functionality](#3).

## API Architecture

BTLEjack's API is organized in a layered architecture to separate concerns between interface management, connection supervision, and user interactions.

```mermaid
flowchart TD
    subgraph "User Layer"
        CLI["CLI Classes (ui.py)"]
        PromptThread["PromptThread"]
    end
    
    subgraph "Supervision Layer"
        Supervisors["Supervisor (Base Class)"]
        AccessSniffer["AccessAddressSniffer"]
        ConnRecovery["ConnectionRecovery"]
        ConnSniffer["ConnectionSniffer"]
    end
    
    subgraph "Interface Layer"
        AbstractInterface["AbstractInterface"]
        SingleInterface["SingleSnifferInterface"]
        MultiInterface["MultiSnifferInterface"]
    end
    
    subgraph "Link Layer"
        Link["Link"]
    end
    
    subgraph "Hardware"
        MicroBit["BBC Micro:Bit"]
    end
    
    CLI --> Supervisors
    PromptThread --> Supervisors
    
    Supervisors --> AbstractInterface
    AbstractInterface --> Link
    Link --> MicroBit
    
    SingleInterface -.-> AbstractInterface
    MultiInterface -.-> AbstractInterface
    AccessSniffer -.-> Supervisors
    ConnRecovery -.-> Supervisors
    ConnSniffer -.-> Supervisors
```

Sources: [btlejack/supervisors.py:1-42](), [btlejack/jobs.py:1-19](), [btlejack/interface.py:1-10](), [btlejack/link.py:1-14]()

## Supervisor Classes

Supervisors are the central components of BTLEjack that coordinate BLE operations. They implement state machines to manage sniffing, jamming, and hijacking operations.

### Base Supervisor Class

The `Supervisor` class is the base class for all supervisors in BTLEjack. It handles packet processing and dispatching.

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received(packet)
        +send_packet(packet)
        +on_ll_packet(packet)
        +on_verbose(packet)
        +on_debug(packet)
    }
    
    class AccessAddressSniffer {
        +__init__(devices, baudrate)
        +on_access_address(address, rssi, nb_packets)
    }
    
    class ConnectionRecovery {
        +__init__(access_address, channel_map, hop_interval, crc, devices, ...)
        +jam()
        +hijack()
        +on_crc(crc)
        +on_chm(chm)
        +on_hopinterval(interval)
        +on_hopincrement(increment)
        +on_prng_state(state)
        +on_hijacking_success()
        +on_hijacking_failed()
        +on_connection_lost()
    }
    
    class ConnectionSniffer {
        +__init__(bd_address, devices)
        +sniff()
        +jam()
        +hijack()
        +on_connection(inita, adva, crc_init, interval, increment, channel_map)
        +on_hijacking_success()
        +on_hijacking_failed()
        +on_connection_lost()
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
```

Sources: [btlejack/supervisors.py:25-68](), [btlejack/supervisors.py:71-131](), [btlejack/supervisors.py:134-404](), [btlejack/supervisors.py:407-559]()

#### Supervisor Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `process_packets()` | Processes packets from the interface | None |
| `on_packet_received(packet)` | Handles received packets | `packet`: The packet to process |
| `send_packet(packet)` | Sends a packet to the interface | `packet`: The packet to send |
| `on_ll_packet(packet)` | Called when a BLE Link Layer packet is captured | `packet`: The captured packet |
| `on_verbose(packet)` | Handles verbose messages from the sniffer | `packet`: The verbose packet |
| `on_debug(packet)` | Handles debug messages from the sniffer | `packet`: The debug packet |

Sources: [btlejack/supervisors.py:33-68]()

### AccessAddressSniffer

`AccessAddressSniffer` is used to detect BLE access addresses, signal levels, and packet counts.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(devices=None, baudrate=115200)` | Initializes the sniffer | `devices`: Optional list of device paths<br>`baudrate`: Serial baudrate |
| `on_access_address(address, rssi, nb_packets)` | Called when an access address is detected | `address`: The access address detected<br>`rssi`: Signal strength<br>`nb_packets`: Number of packets received |

Sources: [btlejack/supervisors.py:71-131]()

### ConnectionRecovery

`ConnectionRecovery` is used to recover parameters from existing connections and potentially hijack them.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(access_address, channel_map=None, hop_interval=None, crc=None, devices=None, baudrate=115200, timeout=0, v5=False)` | Initializes connection recovery | `access_address`: Target access address<br>`channel_map`: Optional known channel map<br>`hop_interval`: Optional known hop interval<br>`crc`: Optional known CRC<br>`devices`: Optional list of device paths<br>`baudrate`: Serial baudrate<br>`timeout`: Operation timeout<br>`v5`: Use BLE 5 protocol |
| `jam()` | Enables jamming on the connection | None |
| `hijack()` | Attempts to hijack the connection | None |
| `on_crc(crc)` | Called when CRC is recovered | `crc`: The recovered CRC |
| `on_chm(chm)` | Called when channel map is recovered | `chm`: The recovered channel map |
| `on_hopinterval(interval)` | Called when hop interval is recovered | `interval`: The recovered hop interval |
| `on_hopincrement(increment)` | Called when hop increment is recovered | `increment`: The recovered hop increment |
| `on_prng_state(state)` | Called when CSA2 PRNG state is recovered | `state`: The recovered PRNG state |
| `on_hijacking_success()` | Called when hijacking succeeds | None |
| `on_hijacking_failed()` | Called when hijacking fails | None |
| `on_connection_lost()` | Called when connection is lost | None |

Sources: [btlejack/supervisors.py:134-404]()

### ConnectionSniffer

`ConnectionSniffer` is used to detect and follow new BLE connections.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(bd_address='ff:ff:ff:ff:ff:ff', devices=None)` | Initializes connection sniffing | `bd_address`: Target Bluetooth address<br>`devices`: Optional list of device paths |
| `sniff()` | Start sniffing for new connections | None |
| `jam()` | Enables jamming on the connection | None |
| `hijack()` | Attempts to hijack the connection | None |
| `on_connection(inita, adva, crc_init, interval, increment, channel_map, timeout)` | Called when a connection is detected | `inita`: Initiator address<br>`adva`: Advertiser address<br>`crc_init`: CRC value<br>`interval`: Hop interval<br>`increment`: Hop increment<br>`channel_map`: Channel map<br>`timeout`: Connection timeout |
| `on_hijacking_success()` | Called when hijacking succeeds | None |
| `on_hijacking_failed()` | Called when hijacking fails | None |
| `on_connection_lost()` | Called when connection is lost | None |

Sources: [btlejack/supervisors.py:407-559]()

## Interface Classes

Interface classes manage communication with Micro:Bit devices, handling single devices or multiple devices in parallel.

```mermaid
classDiagram
    class AbstractInterface {
        +MODE_IDLE
        +MODE_SCANNING
        +MODE_RECOVER
        +MODE_SNIFFING
        +is_idling()
        +reset()
        +get_version()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
        +read_packet()
    }
    
    class SingleSnifferInterface {
        +__init__(device, baudrate, v5)
        +get_version()
        +send_packet(packet)
        +set_timeout(timeout)
        +recover_crcinit(access_address)
        +recover_chm(access_address, crcinit, start, stop, timeout)
        +recover_hop(access_address, crcinit, chm)
        +recover_prng(access_address, crcinit, chm, hop_interval)
        +sniff_connection(bd_address, channel)
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +__init__(max_number_sniffers, baudrate, devices, v5)
        +get_version()
        +connect_device(index, baudrate)
        +close()
        +connect(number, baudrate)
        +get(index)
        +get_nb_interfaces()
        +get_free_interface()
        +reset()
        +enable_jamming(enabled)
        +enable_hijacking(enabled)
        +read_packet()
        +send_packet(packet)
    }
    
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
```

Sources: [btlejack/interface.py:1-130](), [btlejack/jobs.py:13-135](), [btlejack/jobs.py:137-365]()

### AbstractInterface

`AbstractInterface` is the base class for all interfaces and defines the common API.

| Method | Description | Parameters |
|--------|-------------|------------|
| `is_idling()` | Checks if interface is idle | None |
| `is_scanning()` | Checks if interface is scanning | None |
| `is_recovering()` | Checks if interface is recovering | None |
| `is_sniffing()` | Checks if interface is sniffing | None |
| `reset()` | Resets the interface | None |
| `get_version()` | Gets firmware version | None |
| `enable_jamming(enabled)` | Enables/disables jamming | `enabled`: Boolean flag |
| `enable_hijacking(enabled)` | Enables/disables hijacking | `enabled`: Boolean flag |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_crcinit()` | Starts CRC recovery | None |
| `recover_chm()` | Starts channel map recovery | None |
| `recover_hop()` | Starts hop parameters recovery | None |
| `recover_prng()` | Starts PRNG state recovery | None |
| `sniff_connection()` | Starts connection sniffing | None |
| `read_packet()` | Reads a packet from the interface | None |

Sources: [btlejack/interface.py:7-130]()

### SingleSnifferInterface

`SingleSnifferInterface` manages a single Micro:Bit device.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(device=None, baudrate=115200, v5=False)` | Initializes the interface | `device`: Serial device path<br>`baudrate`: Serial baudrate<br>`v5`: Use BLE 5 protocol |
| `get_version()` | Gets firmware version | None |
| `send_packet(packet)` | Sends a packet | `packet`: The packet to send |
| `set_timeout(timeout)` | Sets read timeout | `timeout`: Timeout in seconds |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_crcinit(access_address)` | Starts CRC recovery | `access_address`: Target access address |
| `recover_chm(access_address, crcinit, start, stop, timeout)` | Starts channel map recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`start`, `stop`: Channel range<br>`timeout`: Operation timeout |
| `recover_hop(access_address, crcinit, chm)` | Starts hop parameters recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map |
| `recover_prng(access_address, crcinit, chm, hop_interval)` | Starts PRNG state recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map<br>`hop_interval`: Hop interval |
| `sniff_connection(bd_address, channel)` | Starts connection sniffing | `bd_address`: Target Bluetooth address<br>`channel`: BLE channel to sniff |
| `read_packet()` | Reads a packet from the interface | None |

Sources: [btlejack/jobs.py:13-135]()

### MultiSnifferInterface

`MultiSnifferInterface` manages multiple Micro:Bit devices for parallel operations.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(max_number_sniffers=1, baudrate=115200, devices=None, v5=False)` | Initializes the interface | `max_number_sniffers`: Maximum number of sniffers<br>`baudrate`: Serial baudrate<br>`devices`: Optional list of device paths<br>`v5`: Use BLE 5 protocol |
| `get_version()` | Gets firmware versions | None |
| `connect_device(index, baudrate)` | Connects to a device | `index`: Device index<br>`baudrate`: Serial baudrate |
| `close()` | Closes all connections | None |
| `connect(number, baudrate)` | Connects to multiple devices | `number`: Number of devices<br>`baudrate`: Serial baudrate |
| `get(index)` | Gets a specific interface | `index`: Device index |
| `get_nb_interfaces()` | Gets number of interfaces | None |
| `get_free_interface()` | Gets first free interface | None |
| `reset()` | Resets all interfaces | None |
| `enable_jamming(enabled)` | Enables/disables jamming | `enabled`: Boolean flag |
| `enable_hijacking(enabled)` | Enables/disables hijacking | `enabled`: Boolean flag |
| `sniff_connection(bd_address)` | Starts connection sniffing | `bd_address`: Target Bluetooth address |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_crcinit(access_address)` | Starts CRC recovery | `access_address`: Target access address |
| `recover_chm(access_address, crcinit, timeout=0, v5=False)` | Starts channel map recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`timeout`: Operation timeout<br>`v5`: Use BLE 5 protocol |
| `recover_hop(access_address, crcinit, chm)` | Starts hop parameters recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map |
| `recover_prng(access_address, crcinit, chm, hop_interval)` | Starts PRNG state recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map<br>`hop_interval`: Hop interval |
| `read_packet()` | Reads packets from interfaces | None |
| `send_packet(packet)` | Sends a packet on active link | `packet`: The packet to send |

Sources: [btlejack/jobs.py:137-365]()

## Link Layer

The `Link` class handles low-level serial communication with Micro:Bit devices.

```mermaid
classDiagram
    class Link {
        +__init__(interface, baudrate)
        +set_timeout(timeout)
        +close()
        +is_open()
        +readable()
        +write(packet)
        +async_read()
        +read()
        +wait_packet(clazz)
        +reset()
        +get_version()
        +enable_jamming(enabled)
        +enable_hijacking(enabled)
        +scan_access_addresses()
        +recover_connection(access_address, channel_map, hop_interval)
        +sniff_connection(bd_address, channel)
    }
```

Sources: [btlejack/link.py:31-213]()

### Link Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(interface=None, baudrate=115200)` | Initializes the link | `interface`: Serial device path<br>`baudrate`: Serial baudrate |
| `set_timeout(timeout)` | Sets read timeout | `timeout`: Timeout in seconds |
| `close()` | Closes the serial connection | None |
| `is_open()` | Checks if connection is open | None |
| `readable()` | Checks if data is available | None |
| `write(packet)` | Writes a packet | `packet`: The packet to write |
| `async_read()` | Reads a packet (non-blocking) | None |
| `read()` | Reads a packet (blocking) | None |
| `wait_packet(clazz)` | Waits for a specific packet type | `clazz`: Packet class to wait for |
| `reset()` | Resets the sniffer | None |
| `get_version()` | Gets firmware version | None |
| `enable_jamming(enabled)` | Enables/disables jamming | `enabled`: Boolean flag |
| `enable_hijacking(enabled)` | Enables/disables hijacking | `enabled`: Boolean flag |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_connection(access_address, channel_map, hop_interval)` | Recovers connection parameters | `access_address`: Target access address<br>`channel_map`: Optional channel map<br>`hop_interval`: Optional hop interval |
| `sniff_connection(bd_address, channel)` | Starts connection sniffing | `bd_address`: Target Bluetooth address<br>`channel`: BLE channel to sniff |

Sources: [btlejack/link.py:36-213]()

## UI Components

BTLEjack provides CLI wrappers for supervisors and an interactive prompt for hijacked connections.

```mermaid
classDiagram
    class PromptThread {
        +__init__(supervisor)
        +prompt()
        +dispatch_command(command)
        +do_disconnect(parameters)
        +do_ll(parameters)
        +do_write_cmd(parameters)
        +do_write(parameters)
        +do_read(parameters)
        +do_mtu(parameters)
        +do_discover(parameters)
        +on_ll_packet(packet)
        +cancel()
        +run()
    }
    
    class CLIAccessAddressSniffer {
        +__init__(devices, output, verbose)
        +on_ll_packet(packet)
        +on_verbose(packet)
        +on_debug(packet)
    }
    
    class CLIConnectionSniffer {
        +__init__(bd_address, devices, output, verbose, timeout)
        +on_connection(inita, adva, crc_init, interval, increment, channel_map, timeout)
        +on_ll_packet(packet)
        +on_verbose(packet)
        +on_connection_lost()
    }
    
    class CLIConnectionRecovery {
        +__init__(access_address, channel_map, crc, hop_interval, devices, baudrate, hijack, jamming, output, debug, verbose, timeout, v5)
        +on_crc(crc)
        +on_chm(chm)
        +on_hopinterval(interval)
        +on_hopincrement(increment)
        +on_prng_state(state)
        +on_ll_packet(packet)
        +on_hijacking_success()
        +on_hijacking_failed()
        +hijack_done()
        +on_connection_lost()
    }
```

Sources: [btlejack/ui.py:25-330](), [btlejack/ui.py:331-365](), [btlejack/ui.py:366-446](), [btlejack/ui.py:449-678]()

### PromptThread

`PromptThread` provides an interactive prompt for hijacked connections.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(supervisor)` | Initializes the prompt | `supervisor`: The supervisor instance |
| `prompt()` | Displays the prompt and reads input | None |
| `dispatch_command(command)` | Dispatches a command | `command`: The command string |
| `do_disconnect(parameters)` | Disconnects from target | `parameters`: Command parameters |
| `do_ll(parameters)` | Sends raw LL packets | `parameters`: Command parameters |
| `do_write_cmd(parameters)` | Sends a write command | `parameters`: Command parameters |
| `do_write(parameters)` | Sends a write request | `parameters`: Command parameters |
| `do_read(parameters)` | Sends a read request | `parameters`: Command parameters |
| `do_mtu(parameters)` | Sends an MTU exchange request | `parameters`: Command parameters |
| `do_discover(parameters)` | Discovers GATT services | `parameters`: Command parameters |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `cancel()` | Cancels the prompt | None |
| `run()` | Runs the prompt loop | None |

Sources: [btlejack/ui.py:25-330]()

### CLI Supervisors

These classes extend the base supervisors with CLI-specific behaviors.

#### CLIAccessAddressSniffer

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(devices=None, output=None, verbose=None)` | Initializes the sniffer | `devices`: Optional list of device paths<br>`output`: Output file path<br>`verbose`: Verbose mode flag |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `on_verbose(packet)` | Handles verbose messages | `packet`: The verbose packet |
| `on_debug(packet)` | Handles debug messages | `packet`: The debug packet |

Sources: [btlejack/ui.py:331-365]()

#### CLIConnectionSniffer

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(bd_address='ff:ff:ff:ff:ff:ff', devices=None, output=None, verbose=False, timeout=0)` | Initializes the sniffer | `bd_address`: Target Bluetooth address<br>`devices`: Optional list of device paths<br>`output`: Output file path<br>`verbose`: Verbose mode flag<br>`timeout`: Operation timeout |
| `on_connection(inita, adva, crc_init, interval, increment, channel_map, timeout)` | Handles detected connections | `inita`: Initiator address<br>`adva`: Advertiser address<br>`crc_init`: CRC value<br>`interval`: Hop interval<br>`increment`: Hop increment<br>`channel_map`: Channel map<br>`timeout`: Connection timeout |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `on_verbose(packet)` | Handles verbose messages | `packet`: The verbose packet |
| `on_connection_lost()` | Handles lost connections | None |

Sources: [btlejack/ui.py:366-446]()

#### CLIConnectionRecovery

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(access_address, channel_map=None, crc=None, hop_interval=None, devices=None, baudrate=115200, hijack=False, jamming=False, output=None, debug=False, verbose=False, timeout=0, v5=False)` | Initializes recovery | `access_address`: Target access address<br>`channel_map`: Optional channel map<br>`crc`: Optional CRC<br>`hop_interval`: Optional hop interval<br>`devices`: Optional list of device paths<br>`baudrate`: Serial baudrate<br>`hijack`: Hijack flag<br>`jamming`: Jamming flag<br>`output`: Output file path<br>`debug`: Debug mode flag<br>`verbose`: Verbose mode flag<br>`timeout`: Operation timeout<br>`v5`: Use BLE 5 protocol |
| `on_verbose(packet)` | Handles verbose messages | `packet`: The verbose packet |
| `on_debug(packet)` | Handles debug messages | `packet`: The debug packet |
| `on_crc(crc)` | Handles recovered CRC | `crc`: The recovered CRC |
| `on_chm(chm)` | Handles recovered channel map | `chm`: The recovered channel map |
| `on_hopinterval(interval)` | Handles recovered hop interval | `interval`: The recovered hop interval |
| `on_hopincrement(increment)` | Handles recovered hop increment | `increment`: The recovered hop increment |
| `on_prng_state(state)` | Handles recovered PRNG state | `state`: The recovered PRNG state |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `on_hijacking_success()` | Handles successful hijacking | None |
| `on_hijacking_failed()` | Handles failed hijacking | None |
| `hijack_done()` | Handles completed hijacking | None |
| `on_connection_lost()` | Handles lost connections | None |

Sources: [btlejack/ui.py:449-678]()

## API Usage Examples

### Sniffing Access Addresses

```python
from btlejack.supervisors import AccessAddressSniffer

# Create a sniffer
sniffer = AccessAddressSniffer()

# Define a custom handler for detected access addresses
def on_access_address(address, rssi, count):
    print(f"Found: 0x{address:08x} (RSSI: -{rssi} dBm, Count: {count})")

# Override the callback
sniffer.on_access_address = on_access_address

# Process packets in a loop
try:
    while True:
        sniffer.process_packets()
except KeyboardInterrupt:
    pass
```

### Recovering Connection Parameters

```python
from btlejack.supervisors import ConnectionRecovery

# Create a recovery supervisor for a known access address
recovery = ConnectionRecovery(0x12345678)

# Define custom handlers
def on_crc(crc):
    print(f"Recovered CRC: 0x{crc:06x}")

def on_chm(chm):
    print(f"Recovered channel map: 0x{chm:010x}")

def on_hopinterval(interval):
    print(f"Recovered hop interval: {interval}")

def on_hopincrement(increment):
    print(f"Recovered hop increment: {increment}")

# Override callbacks
recovery.on_crc = on_crc
recovery.on_chm = on_chm
recovery.on_hopinterval = on_hopinterval
recovery.on_hopincrement = on_hopincrement

# Process packets in a loop
try:
    while True:
        recovery.process_packets()
except KeyboardInterrupt:
    pass
```

### Hijacking a Connection

```python
from btlejack.supervisors import ConnectionRecovery

# Create a recovery supervisor for a known access address
recovery = ConnectionRecovery(0x12345678)

# Define custom handlers
def on_hijacking_success():
    print("Hijacking successful!")

def on_hijacking_failed():
    print("Hijacking failed!")

def on_ll_packet(packet):
    print(f"Received LL packet: {packet}")

# Override callbacks
recovery.on_hijacking_success = on_hijacking_success
recovery.on_hijacking_failed = on_hijacking_failed
recovery.on_ll_packet = on_ll_packet

# Process packets until parameters are recovered
while recovery.state != ConnectionRecovery.STATE_FOLLOWING:
    recovery.process_packets()

# Hijack the connection
recovery.hijack()

# Continue processing packets to handle the hijacked connection
try:
    while True:
        recovery.process_packets()
except KeyboardInterrupt:
    pass
```

## State Transitions

This diagram shows the state transitions for connection recovery and hijacking:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RECOVER_CRC: recover_crcinit()
    RECOVER_CRC --> RECOVER_CHM: on_crc() if no chm provided
    RECOVER_CRC --> RECOVER_CCHM: on_crc() if multi-sniffer
    RECOVER_CRC --> RECOVER_HOPINTER: on_crc() if chm provided
    RECOVER_CCHM --> RECOVER_HOPINTER: on_chm() multiple times
    RECOVER_CHM --> RECOVER_HOPINTER: on_chm()
    RECOVER_HOPINTER --> RECOVER_HOPINC: on_hopinterval() if not BLE 5
    RECOVER_HOPINTER --> RECOVER_PRNG: on_hopinterval() if BLE 5
    RECOVER_HOPINC --> FOLLOWING: on_hopincrement()
    RECOVER_PRNG --> FOLLOWING: on_prng_state()
    FOLLOWING --> HIJACKING: hijack()
    HIJACKING --> HIJACKED: on_hijacking_success()
    HIJACKING --> IDLE: on_hijacking_failed()
```

Sources: [btlejack/supervisors.py:142-152](), [btlejack/supervisors.py:226-331]()