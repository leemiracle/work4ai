<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 3 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)

</details>



## Purpose and Scope

This document provides an overview of the main capabilities of BTLEjack, a Bluetooth Low Energy (BLE) Swiss-army knife for security analysis and penetration testing. It explains the core functions of scanning for connections, sniffing existing connections, recovering connection parameters, jamming, and hijacking. For detailed usage instructions for each feature, see the respective sub-pages [BLE Connection Sniffing](#3.1), [Connection Parameter Recovery](#3.2), [BLE Connection Jamming](#3.3), and [BLE Connection Hijacking](#3.4).

Sources: [README.rst:1-10](), [btlejack/__init__.py:1-10]()

## Key Capabilities Overview

BTLEjack provides five main capabilities that form its core functionality:

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    
    CLI --> Scan["Scan BLE Connections"]
    CLI --> Follow["Follow Existing Connection"]
    CLI --> Sniff["Sniff New Connections"]
    CLI --> Jam["Jam Connection"]
    CLI --> Hijack["Hijack Connection"]
    
    Scan --> Display["Display Active Connections"]
    
    Follow --> RecoverParams["Recover Connection Parameters"]
    RecoverParams --> PassiveSniff["Passive Sniffing"]
    
    Follow -.-> Jam
    Follow -.-> Hijack
    
    Hijack --> Interactive["Interactive Mode"]
    Interactive --> ServiceDiscovery["Service Discovery"]
    Interactive --> ReadValue["Read Values"]
    Interactive --> WriteValue["Write Values"]
    Interactive --> SendLL["Send Raw LL Packets"]
    
    Sniff --> CaptureConn["Capture New Connections"]
    
    subgraph "Output Options"
        PassiveSniff --> PCAP["PCAP Export"]
        CaptureConn --> PCAP
        PCAP --> Files["File Output"]
        PCAP --> Wireshark["Wireshark FIFO"]
    end
```

Sources: [README.rst:43-54](), [btlejack/__init__.py:48-188]()

## Scanning for BLE Connections

The connection scanning capability allows BTLEjack to identify existing BLE connections in the environment by scanning for access addresses currently in use.

**Command**: `-s` or `--scan-connections`

When executed, BTLEjack scans for BLE packets in the environment and displays a list of detected access addresses, along with signal strength and packet counts. This provides a starting point for further analysis.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Supervisor as "AccessAddressSniffer"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    
    User->>CLI: btlejack -s
    CLI->>Supervisor: Create AccessAddressSniffer
    Supervisor->>Interface: scan_access_addresses()
    Interface->>Sniffer: Send scan command
    
    loop Scanning
        Sniffer->>Interface: Report access address
        Interface->>Supervisor: on_access_address()
        Supervisor->>CLI: Display access address, RSSI, packet count
    end
```

Sources: [README.rst:70-88](), [btlejack/__init__.py:296-301]()

## Following Existing Connections

Once an access address is identified, BTLEjack can follow an existing connection to recover all connection parameters and sniff the communication between devices.

**Command**: `-f <access_address>` or `--follow <access_address>`

When following a connection, BTLEjack performs the following steps:
1. Synchronizes with the specified access address
2. Recovers the CRCInit value 
3. Recovers the channel map
4. Recovers hop interval and hop increment values
5. Begins passive sniffing of the connection

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Supervisor as "ConnectionRecovery"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    participant Cache as "Session Cache"
    
    User->>CLI: btlejack -f 0xAABBCCDD
    CLI->>Cache: Check for cached parameters
    
    alt Parameters in cache
        Cache->>CLI: Return cached parameters
    end
    
    CLI->>Supervisor: Create ConnectionRecovery
    Supervisor->>Interface: recover_crcinit(access_address)
    Interface->>Sniffer: Command to recover CRCInit
    Sniffer-->>Interface: CRCInit value
    Interface-->>Supervisor: on_crc(crc)
    
    Supervisor->>Interface: recover_chm()
    Interface->>Sniffer: Command to recover Channel Map
    Sniffer-->>Interface: Channel Map
    Interface-->>Supervisor: on_chm(chm)
    
    Supervisor->>Interface: recover_hop()
    Interface->>Sniffer: Command to recover Hop parameters
    Sniffer-->>Interface: Hop interval and increment
    Interface-->>Supervisor: on_hopinterval/on_hopincrement
    
    Supervisor->>Cache: Store connection parameters
    
    loop Sniffing
        Sniffer-->>Interface: BLE packets
        Interface-->>Supervisor: on_ll_packet(packet)
        Supervisor-->>CLI: Display packet data
    end
```

Sources: [README.rst:90-110](), [btlejack/__init__.py:303-347]()

## Sniffing New Connections

BTLEjack can monitor for new BLE connections being established between devices.

**Command**: `-c <bd_address>` or `--connreq <bd_address>` (use "any" to capture any new connection)

When sniffing for new connections, BTLEjack:
1. Monitors BLE advertising channels for connection requests
2. When a connection request is detected, extracts all connection parameters
3. Automatically follows the new connection

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Supervisor as "ConnectionSniffer"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    
    User->>CLI: btlejack -c any
    CLI->>Supervisor: Create ConnectionSniffer
    Supervisor->>Interface: sniff_connection()
    Interface->>Sniffer: Command to monitor advertising channels
    
    loop Monitoring
        Sniffer-->>Interface: CONNECT_REQ packet
        Interface-->>Supervisor: on_connection(parameters)
        Supervisor-->>CLI: Display connection details
        
        Note over Supervisor,Interface: Begin sniffing the new connection
    end
```

Sources: [README.rst:114-146](), [btlejack/__init__.py:352-370]()

## Connection Jamming

BTLEjack allows jamming an existing BLE connection, disrupting the communication between devices.

**Command**: `-f <access_address> -j` (must be used with the follow command)

When jamming a connection, BTLEjack:
1. First recovers all connection parameters (as in the "follow" mode)
2. Activates the jamming feature on the sniffer
3. The sniffer transmits interference on the connection's frequency hopping sequence

This feature is useful for testing device behavior when connections are disrupted or for denial-of-service testing.

Sources: [README.rst:148-155]()

## Connection Hijacking

One of BTLEjack's most powerful features is its ability to hijack an existing BLE connection, allowing the user to interact with a connected device.

**Command**: `-f <access_address> -t` (must be used with the follow command)

The hijacking process:
1. Recovers all connection parameters (as in the "follow" mode)
2. Takes over the connection from the master device
3. Provides an interactive prompt for controlling the connection

The interactive prompt supports several commands:
- `discover`: Enumerate services and characteristics
- `read`: Read values from specific handles
- `write`: Write values to specific handles
- `ll`: Send raw link-layer packets

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Recovery as "ConnectionRecovery"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    participant Slave as "BLE Slave Device"
    
    User->>CLI: btlejack -f 0xAABBCCDD -t
    CLI->>Recovery: Create ConnectionRecovery(hijack=True)
    Recovery->>Interface: recover_connection_parameters()
    
    Note over Recovery,Interface: After parameters recovered
    
    Recovery->>Interface: enable_hijacking(True)
    Interface->>Sniffer: Enable hijacking mode
    Sniffer->>Slave: Take over connection
    
    alt Hijacking successful
        Sniffer-->>Interface: Hijacking confirmed
        Interface-->>Recovery: Hijacking successful
        Recovery-->>CLI: Display interactive prompt
        
        loop Interactive session
            User->>CLI: discover/read/write/ll commands
            CLI->>Recovery: Process command
            Recovery->>Interface: send_packet()
            Interface->>Sniffer: Forward command
            Sniffer->>Slave: Send BLE packets
            Slave-->>Sniffer: Response
            Sniffer-->>Interface: Response packets
            Interface-->>Recovery: process_response()
            Recovery-->>CLI: Display result
        end
    end
```

Sources: [README.rst:157-257](), [btlejack/__init__.py:303-347]()

## PCAP Export and Wireshark Integration

BTLEjack supports exporting captured BLE packets to PCAP files for later analysis or sending them directly to Wireshark via a FIFO (named pipe).

**Commands**:
- `-o <filename>` or `--output <filename>`: Specify output file
- `-w <fifo_path>` or `--wireshark-fifo <fifo_path>`: Specify FIFO path for Wireshark
- `-x <format>` or `--output-format <format>`: Specify output format (ll_phdr, nordic, or pcap)

These capabilities enable integration with existing Bluetooth analysis tools and can assist in extracting encryption keys from captured connection data using tools like Crackle.

For more detailed information on PCAP export and Wireshark integration, see [PCAP Export and Wireshark Integration](#3.5).

Sources: [README.rst:260-315](), [btlejack/__init__.py:280-293]()

## Command Options Summary

The following table summarizes the core command options available in BTLEjack:

| Option | Long Option | Description | Required Parameters |
|--------|-------------|-------------|---------------------|
| `-s` | `--scan-connections` | Scan for active BLE connections | None |
| `-f` | `--follow` | Follow an existing connection | Access Address (hex) |
| `-c` | `--connreq` | Sniff for new connections | BD Address or "any" |
| `-j` | `--jamming` | Jam an active connection | Used with `-f` |
| `-t` | `--hijack` | Hijack an active connection | Used with `-f` |
| `-o` | `--output` | Save captured packets to file | Filename |
| `-w` | `--wireshark-fifo` | Send packets to Wireshark | FIFO path |
| `-x` | `--output-format` | Specify PCAP format | "ll_phdr", "nordic", or "pcap" |
| `-d` | `--device` | Specify a sniffer device | Device path |
| `-m` | `--channel-map` | Set channel map | Channel map (hex) |
| `-p` | `--hop-interval` | Set hop interval | Interval (decimal) |
| `-k` | `--crc` | Set CRCInit value | CRCInit (hex) |
| `-z` | `--clear` | Clear cached connections | None |
| `-i` | `--install` | Install firmware on sniffers | None |

Sources: [btlejack/__init__.py:52-187]()

## Core Components and Code Structure

The core functionality of BTLEjack is implemented through several key components:

```mermaid
classDiagram
    class CommandLineInterface {
        parse_arguments()
        setup_supervisor()
        process_packets()
    }
    
    class Supervisor {
        +process_packets()
        +on_packet_received()
    }
    
    class AccessAddressSniffer {
        +on_access_address()
    }
    
    class ConnectionRecovery {
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
        +jam()
        +hijack()
    }
    
    class ConnectionSniffer {
        +on_connection()
        +sniff()
    }
    
    class AbstractInterface {
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        +send_packet()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +enable_jamming()
        +enable_hijacking()
    }
    
    class PcapWriter {
        +write_packet()
    }
    
    class SessionCache {
        +store_connection()
        +find_connection()
        +clear()
    }
    
    CommandLineInterface --> Supervisor
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
    
    Supervisor --> AbstractInterface
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    
    ConnectionRecovery --> PcapWriter
    CommandLineInterface --> SessionCache
    ConnectionRecovery --> SessionCache
```

Sources: [btlejack/__init__.py:1-397]()

---

