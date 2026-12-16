<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 7 BLE 5 Support · fetched 2026-11-16 -->

# BLE 5 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)

</details>



## Overview

BTLEjack 2.0 and later versions include support for Bluetooth Low Energy (BLE) 5.x. This support focuses specifically on the Channel Selection Algorithm #2 (CSA #2) introduced in BLE 5. Due to hardware limitations, BTLEjack's BLE 5 support has specific constraints you should be aware of when performing security analysis on BLE 5 devices.

This page covers BTLEjack's BLE 5 capabilities, limitations, and usage instructions. For information about core sniffing functionality, see [Core Functionality](#3).

## BLE 5 Support Capabilities & Limitations

BTLEjack's BLE 5 support is currently limited to:

- **Supported**: 1Mbps Uncoded PHY (legacy PHY rate)
- **Supported**: Channel Selection Algorithm #2 (CSA #2)
- **Not Supported**: 2Mbps PHY
- **Not Supported**: Coded PHY (long range)
- **Not Supported**: Channel map updates during active connections

These limitations exist because BTLEjack relies on nRF51822-based hardware (like BBC Micro:Bit), which doesn't support the newer PHYs introduced in BLE 5.

```mermaid
flowchart LR
    subgraph "BTLEjack BLE 5 Support"
        direction TB
        Supported["Supported Features"]
        NotSupported["Unsupported Features"]
        
        Supported --> CSA2["Channel Selection Algorithm #2"]
        Supported --> Legacy["1Mbps Uncoded PHY"]
        Supported --> Sniff["Sniffing BLE 5 Connections"]
        Supported --> Jam["Jamming BLE 5 Connections"]
        
        NotSupported --> PHY2M["2Mbps PHY"]
        NotSupported --> CodedPHY["Coded PHY (Long Range)"]
        NotSupported --> CHMUpdates["Channel Map Updates"]
        NotSupported --> Hijack["Hijacking BLE 5 Connections*"]

        style Hijack stroke-dasharray: 5 5
    end
```

*Hijacking BLE 5 connections is technically implemented but may not work reliably with many devices due to timing constraints.

Sources: [README.rst:320-328]()

## BLE 5 Connection Parameter Recovery

When targeting BLE 5 connections, BTLEjack must recover additional connection parameters compared to BLE 4. In particular, the CSA #2 algorithm requires the recovery of a PRNG (Pseudo-Random Number Generator) counter state.

```mermaid
flowchart TD
    Start["Start Connection Recovery"] --> AccessAddress["Access Address"]
    AccessAddress --> CRCInit["Recover CRCInit"]
    CRCInit --> CHM["Recover Channel Map"]
    CHM --> HopInterval["Recover Hop Interval"]
    
    subgraph "BLE 4.x Flow"
        HopInterval --> HopIncrement["Recover Hop Increment"]
        HopIncrement --> DoneV4["Connected - Following BLE 4.x Connection"]
    end
    
    subgraph "BLE 5.x Flow"
        HopInterval --> PRNGCounter["Recover CSA #2 PRNG Counter"]
        PRNGCounter --> DoneV5["Connected - Following BLE 5.x Connection"]
    end
    
    CHM -- "If BLE 5 && Hop Interval known" --> PRNGCounter
    CHM -- "If BLE 4" --> HopInterval
```

Sources: [supervisors.py:152-198](), [supervisors.py:290-296]()

## Channel Selection Algorithm Differences

BLE 5 introduced Channel Selection Algorithm #2 (CSA #2), which differs significantly from the CSA #1 used in BLE 4. CSA #2 provides better coexistence with other wireless technologies by creating more randomized channel hopping patterns.

```mermaid
flowchart LR
    subgraph "CSA #1 (BLE 4.x)"
        direction TB
        CSA1Input["Inputs"] --> |"Uses"| CSA1Params["Channel Map\nHop Interval\nHop Increment"]
        CSA1Params --> CSA1Calc["Simple Mathematical Formula"]
        CSA1Calc --> CSA1Out["Next Channel"]
    end
    
    subgraph "CSA #2 (BLE 5.x)"
        direction TB
        CSA2Input["Inputs"] --> |"Uses"| CSA2Params["Channel Map\nEvent Counter\nAccess Address"]
        CSA2Params --> CSA2Calc["PRNG-based Algorithm"]
        CSA2Calc --> CSA2Out["Next Channel"]
    end
```

Sources: [README.rst:320-328](), [supervisors.py:292-296]()

## Using BTLEjack with BLE 5 Devices

### Sniffing New BLE 5 Connections

For new connections, BTLEjack automatically detects the channel selection algorithm used. You don't need to specify BLE 5 mode explicitly:

```bash
btlejack -c any
```

BTLEjack will detect whether the connection uses CSA #1 (BLE 4.x) or CSA #2 (BLE 5.x) and follow it accordingly.

Sources: [README.rst:329-333]()

### Sniffing Existing BLE 5 Connections

To sniff an existing BLE 5 connection, you must use the `-5` flag to indicate you're targeting a BLE 5 connection:

```bash
btlejack -f 0x11223344 -5
```

The recovery process will follow this order:
1. CRCInit recovery
2. Channel map recovery
3. Hop interval recovery 
4. CSA2 PRNG counter recovery

Example output:
```
[i] Synchronizing with connection 0x11223344 ...
✓ CRCInit: 0x40d64f
✓ Channel Map = 0x1fffffffff
✓ Hop interval = 160
✓ CSA2 PRNG counter = 5137
[i] Synchronized, packet capture in progress ...
```

Sources: [README.rst:334-368](), [supervisors.py:196-198](), [supervisors.py:292-296]()

### Optimizing BLE 5 Connection Recovery

If you already know some connection parameters, you can provide them to speed up the recovery process:

```bash
btlejack -f 0x11223344 -5 -m 0x1fffffffff -p 160
```

Where:
- `-f 0x11223344` specifies the access address
- `-5` enables BLE 5 mode
- `-m 0x1fffffffff` provides the channel map
- `-p 160` provides the hop interval

When you provide both channel map and hop interval, BTLEjack will skip directly to CSA2 PRNG counter recovery.

Sources: [README.rst:376-379](), [supervisors.py:196-198]()

### Jamming BLE 5 Connections

To jam a BLE 5 connection, use the `-j` flag along with the `-5` flag:

```bash
btlejack -f 0x11223344 -5 -j
```

For faster jamming, provide known connection parameters:

```bash
btlejack -f 0x11223344 -5 -m 0x1fffffffff -p 160 -j
```

Both channel map (`-m`) and hop interval (`-p`) must be provided together for this optimization to work.

Sources: [README.rst:370-379]()

### Hijacking BLE 5 Connections

Hijacking BLE 5 connections is implemented but may not work reliably due to timing constraints. Many BLE 5 devices use a connection latency of 0, which makes this attack challenging:

```bash
btlejack -f 0x11223344 -5 -t
```

You can attempt to optimize with known parameters:

```bash
btlejack -f 0x11223344 -5 -m 0x1fffffffff -p 160 -t
```

Note that hijacking success will vary depending on the target BLE 5 device's timing characteristics.

Sources: [README.rst:381-388]()

## BLE 5 Implementation Details

The BLE 5 support in BTLEjack is implemented across several key components:

```mermaid
classDiagram
    class ConnectionRecovery {
        +v5: bool
        +STATE_RECOVER_PRNG: int
        +recover_prng()
        +on_prng_state()
    }
    
    class CommandLineInterface {
        +--ble5 flag
    }
    
    class MultiSnifferInterface {
        +recover_prng()
    }
    
    class Csa2PrngNotification {
        +prng_state: int
    }
    
    CommandLineInterface --> ConnectionRecovery: creates with v5=True
    ConnectionRecovery --> MultiSnifferInterface: triggers CSA2 recovery
    MultiSnifferInterface --> Csa2PrngNotification: reports PRNG state
    Csa2PrngNotification --> ConnectionRecovery: processes
```

The core handling of BLE 5 specific logic is in the `ConnectionRecovery` class, which has additional states and methods to deal with CSA #2 PRNG recovery. The command-line interface passes the `v5` flag (set by `-5` option) to the supervisor, which alters the recovery flow.

Sources: [__init__.py:62-69](), [__init__.py:332-343](), [supervisors.py:152-198](), [supervisors.py:292-296](), [supervisors.py:370-374]()

## Technical Implementation Details

The BLE 5 support is implemented with special handling in the connection parameter recovery state machine. When the `-5` flag is passed:

1. The `v5` flag is set to `True` in the `ConnectionRecovery` constructor
2. After CRCInit recovery, if channel map and hop interval are provided, it jumps to PRNG recovery 
3. Otherwise, it goes through the normal channel map and hop interval recovery
4. Instead of recovering hop increment (as in BLE 4), it recovers the CSA2 PRNG counter
5. The firmware on the sniffing devices handles the actual CSA #2 algorithm implementation

The key difference in state flow:

| Parameter Recovery Step | BLE 4.x | BLE 5.x |
|-------------------------|---------|---------|
| Access Address | Required | Required |
| CRCInit | Required | Required |
| Channel Map | Required | Required |
| Hop Interval | Required | Required |
| Hop Increment | Required | Not used |
| CSA2 PRNG Counter | Not used | Required |

Sources: [supervisors.py:152-198](), [supervisors.py:292-296](), [supervisors.py:351-356]()

## Practical Considerations

- BLE 5 connections may use different PHYs during a single connection (PHY switching). BTLEjack can only track connections that use the 1Mbps Uncoded PHY.
- When a BLE 5 connection switches to 2Mbps or Coded PHY, BTLEjack will lose the connection.
- Since BTLEjack doesn't support channel map updates for CSA #2, if a BLE 5 connection updates its channel map, BTLEjack will lose synchronization.
- Hijacking attempts on BLE 5 connections may fail more often than with BLE 4.x connections due to stricter timing requirements in many BLE 5 devices.

Sources: [README.rst:320-388]()

---

