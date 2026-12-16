<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · extra page Serial Connection Setup · fetched 2026-11-12 -->

# Serial Connection Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sersrc/SERSETUP.C
- sersrc/SERSTR.H
- sersrc/SER_FRCH.H

</details>



## Purpose and Scope

This document details the serial connection setup system used by DOOM's multiplayer networking architecture. It covers the initialization, configuration, and establishment of serial and modem connections between two DOOM instances, enabling multiplayer gameplay over serial cables or telephone lines. For information about the low-level serial port communication implementation, see [Serial Port Driver](#2.1.1). For details about the IPX networking system, see [IPX Networking System](#2.2).

## Overview

The Serial Connection Setup system serves as the initialization and connection management component of DOOM's serial networking functionality. It establishes communications between two DOOM instances, negotiates player roles, and then launches the DOOM executable with the appropriate configuration for multiplayer gameplay.

```mermaid
flowchart TD
    subgraph "Serial Connection Setup"
        direction TB
        init["Initialize Port"]
        mode{"Connection Mode?"}
        dial["Dial Remote"]
        answer["Answer Call"]
        connect["Connection Negotiation"]
        launch["Launch DOOM"]
    end

    init --> mode
    mode -->|"Dial (-dial)"| dial
    mode -->|"Answer (-answer)"| answer
    mode -->|"Direct Serial"| connect
    dial --> connect
    answer --> connect
    connect --> launch

    classDef proc fill:#ddd,stroke:#333
    class init,dial,answer,connect,launch proc
```

Sources: [sersrc/SERSETUP.C:613-679]()

## System Components

The Serial Connection Setup system consists of several key components that work together to establish and maintain the multiplayer connection.

```mermaid
graph TD
    subgraph "Serial Connection Setup"
        sersetup["SERSETUP.C<br>Main Control Flow"]
        modemcfg["MODEM.CFG<br>Configuration File"]
        cmdline["Command-line<br>Parameters"]
        strings["String Tables<br>(SERSTR.H/SER_FRCH.H)"]
    end
    
    subgraph "External Systems"
        port["PORT.C<br>Serial Port Driver"]
        doomnet["DOOMNET.C<br>DOOM Interface"]
        doom["DOOM.EXE/DOOM2.EXE"]
        hardware["Physical Hardware<br>(Serial Port/Modem)"]
    end
    
    cmdline --> sersetup
    modemcfg --> sersetup
    strings --> sersetup
    
    sersetup --> port
    port --> hardware
    sersetup --> doomnet
    doomnet --> doom
```

Sources: [sersrc/SERSETUP.C:1-22](), [sersrc/SERSTR.H:1-22](), [sersrc/SER_FRCH.H:1-26]()

## Connection Modes

The system supports three primary connection modes:

1. **Direct Serial Connection**: Direct computer-to-computer connection via null-modem cable
2. **Dial-Out Mode**: Initiates a modem call to another DOOM player
3. **Answer Mode**: Waits for and answers an incoming modem call

The connection mode is determined by command-line parameters:

| Parameter | Description |
|-----------|-------------|
| `-dial <number>` | Dials the specified phone number |
| `-answer` | Waits for and answers an incoming call |
| *(none)* | Assumes direct serial connection |

```mermaid
sequenceDiagram
    participant User as "User"
    participant SerSetup as "SERSETUP.C"
    participant Modem as "Modem"
    participant Remote as "Remote Player"
    
    alt Dial Mode
        User->>SerSetup: Launch with -dial parameter
        SerSetup->>Modem: Send startup command
        Modem-->>SerSetup: OK response
        SerSetup->>Modem: ATDT<number>
        Modem-->>SerSetup: CONNECT response
        SerSetup->>Remote: Begin connection negotiation
    else Answer Mode
        User->>SerSetup: Launch with -answer parameter
        SerSetup->>Modem: Send startup command
        Modem-->>SerSetup: OK response
        Remote->>Modem: Incoming call
        Modem-->>SerSetup: RING response
        SerSetup->>Modem: ATA command
        Modem-->>SerSetup: CONNECT response
        SerSetup->>Remote: Begin connection negotiation
    else Direct Serial
        User->>SerSetup: Launch without modem parameters
        SerSetup->>Remote: Begin connection negotiation directly
    end
```

Sources: [sersrc/SERSETUP.C:491-530](), [sersrc/SERSETUP.C:651-669]()

## Modem Configuration

When using a modem, the system reads configuration settings from a `MODEM.CFG` file, which contains:

1. Modem initialization string (startup command)
2. Modem shutdown string (command to disconnect)
3. Baud rate setting

```mermaid
graph TD
    subgraph "Modem Configuration Process"
        read["ReadModemCfg()"]
        cfg["MODEM.CFG<br>File"]
        startvar["startup[]<br>Initialization Command"]
        shutvar["shutdown[]<br>Shutdown Command"]
        baudvar["baudrate[]<br>Baud Rate Setting"]
        setbaud["Set baudbits<br>Based on Baud Rate"]
    end
    
    read --> cfg
    cfg --> startvar
    cfg --> shutvar
    cfg --> baudvar
    baudvar --> setbaud
```

Sources: [sersrc/SERSETUP.C:462-482]()

## Baud Rate Configuration

The serial port can be configured for different baud rates either through the `MODEM.CFG` file or by command-line parameters, which override the configuration file.

| Parameter | Baud Rate | Internal Value (`baudbits`) |
|-----------|-----------|----------------------------|
| `-9600`   | 9600      | 0x0c                       |
| `-14400`  | 14400     | 0x08 (default)             |
| `-19200`  | 19200     | 0x06                       |
| `-38400`  | 38400     | 0x03                       |
| `-57600`  | 57600     | 0x02                       |
| `-115200` | 115200    | 0x01                       |

Sources: [sersrc/SERSETUP.C:648-662]()

## Connection Negotiation Protocol

One of the most critical components of the Serial Connection Setup is the connection negotiation protocol, which determines which player is "Player 1" (console player 0) and which is "Player 2" (console player 1).

```mermaid
sequenceDiagram
    participant C1 as "Computer 1"
    participant C2 as "Computer 2"
    
    Note over C1,C2: Both generate unique ID strings
    
    loop Until Connection Established
        C1->>C2: Send "ID<idstring>_<stage>"
        C2->>C1: Send "ID<idstring>_<stage>"
        
        Note over C1,C2: Update stage based on received messages
    end
    
    Note over C1,C2: Compare ID strings lexicographically
    
    alt Computer 1's ID < Computer 2's ID
        Note over C1: Sets consoleplayer = 0 (Player 1)
        Note over C2: Sets consoleplayer = 1 (Player 2)
    else Computer 1's ID > Computer 2's ID
        Note over C1: Sets consoleplayer = 1 (Player 2)
        Note over C2: Sets consoleplayer = 0 (Player 1)
    end
```

The protocol follows these steps:

1. Each computer generates a unique ID string (based on system time and interrupt table values)
2. Each computer sends its ID with a stage number (starting at 0)
3. When a computer receives an ID from the other computer, it increments its own stage
4. The process continues until both computers reach stage 2
5. The computer with the lexicographically smaller ID becomes Player 1 (consoleplayer = 0)

The ID string format is: `ID<6-digit-number>_<stage>`

Sources: [sersrc/SERSETUP.C:247-355]()

## Packet Framing Mechanism

The Serial Connection Setup uses a simple packet framing mechanism to distinguish between packets in the data stream.

```mermaid
graph LR
    subgraph "Packet Format"
        content["Data Content"]
        frame["FRAMECHAR (0x70)"]
    end
    
    subgraph "Escape Mechanism"
        escchar["FRAMECHAR (0x70)"]
        literal["FRAMECHAR (0x70)<br>Literal Data"]
    end
    
    content --> frame
    escchar --> literal
    
    subgraph "Functions"
        read["ReadPacket()"]
        write["WritePacket()"]
    end
```

The framing mechanism works as follows:

1. Each packet ends with a `FRAMECHAR` (0x70) delimiter
2. To include a literal `FRAMECHAR` in the packet data, it's escaped by sending two consecutive `FRAMECHAR` values
3. `ReadPacket()` processes the incoming bytes and assembles complete packets
4. `WritePacket()` handles the framing and escaping when sending data

Sources: [sersrc/SERSETUP.C:113-201]()

## Network ISR (Interrupt Service Routine)

The system uses a software interrupt to handle communication between the game and the networking code. The `NetISR` function is installed as an interrupt handler and processes commands from the game:

```mermaid
graph TD
    subgraph "Interrupt Service Routine"
        isr["NetISR()"]
        check{"Command?"}
        send["WritePacket()"]
        recv["ReadPacket()"]
        set["Set doomcom data"]
    end
    
    isr --> check
    check -->|"CMD_SEND"| send
    check -->|"CMD_GET"| recv
    recv --> set
    
    subgraph "External Interface"
        doomcom["doomcom_t<br>Shared Structure"]
    end
    
    doomcom --> isr
    isr --> doomcom
```

The `NetISR` function:
1. Checks the command in the `doomcom` structure
2. For `CMD_SEND`, calls `WritePacket()` with the data in the `doomcom` structure
3. For `CMD_GET`, calls `ReadPacket()` and, if a packet is received, fills the `doomcom` structure with the data

Sources: [sersrc/SERSETUP.C:211-234]()

## Modem Communication

For modem-based connections, the system provides functions for sending commands to the modem and processing responses.

```mermaid
sequenceDiagram
    participant SerSetup as "SERSETUP.C"
    participant Buffer as "Serial Buffer"
    participant Modem as "Modem Hardware"
    
    par ModemCommand
        SerSetup->>SerSetup: ModemCommand("ATZ")
        SerSetup->>Buffer: write_buffer("A")
        Buffer->>Modem: Send byte
        SerSetup->>SerSetup: Delay 100ms
        SerSetup->>Buffer: write_buffer("T")
        Buffer->>Modem: Send byte
        SerSetup->>SerSetup: Delay 100ms
        SerSetup->>Buffer: write_buffer("Z")
        Buffer->>Modem: Send byte
        SerSetup->>SerSetup: Delay 100ms
        SerSetup->>Buffer: write_buffer("\r")
        Buffer->>Modem: Send byte
    and ModemResponse
        SerSetup->>SerSetup: ModemResponse("OK")
        loop Until "OK" received
            Modem->>Buffer: Send response bytes
            Buffer->>SerSetup: read_byte()
            SerSetup->>SerSetup: Accumulate bytes in response buffer
            SerSetup->>SerSetup: Check for match with expected response
        end
    end
```

Key modem-related functions:
1. `ModemCommand()`: Sends a command to the modem, character by character with delays
2. `ModemResponse()`: Waits for a specific response from the modem

Sources: [sersrc/SERSETUP.C:366-429]()

## Error Handling

The system includes comprehensive error handling to gracefully handle various failure scenarios:

1. Clean modem disconnection when errors occur
2. Timeout handling during connection attempts
3. User abort handling (via Escape key)
4. Error reporting for configuration issues

Sources: [sersrc/SERSETUP.C:67-103](), [sersrc/SERSETUP.C:28-32]()

## Initialization and Launch Process

The complete initialization and launch process follows these steps:

```mermaid
flowchart TD
    start["main()"] --> args["Process Command-line Arguments"]
    args --> resp["Process Response File (if any)"]
    resp --> setbaud["Set Baud Rate"]
    setbaud --> init["InitPort()"]
    init --> mode{"Connection Mode"}
    
    mode -->|"Dial"| dial["Dial Remote System"]
    mode -->|"Answer"| answer["Answer Incoming Call"]
    mode -->|"Direct"| connect
    
    dial --> connect["Connect() - Negotiate Player Roles"]
    answer --> connect
    
    connect --> launch["LaunchDOOM()"]
    launch --> cleanup["Error(NULL) - Clean Exit"]
    
    subgraph "External"
        doom["DOOM.EXE/DOOM2.EXE"]
    end
    
    launch --> doom
```

Sources: [sersrc/SERSETUP.C:613-679]()

## Internationalization Support

The Serial Connection Setup system includes internationalization support for French language through string tables:

1. English strings defined in `SERSTR.H`
2. French strings defined in `SER_FRCH.H`

The system is configured to use the French strings by including `SER_FRCH.H` instead of `SERSTR.H` in the main source file.

Sources: [sersrc/SERSTR.H:1-22](), [sersrc/SER_FRCH.H:1-26](), [sersrc/SERSETUP.C:4-5]()

## Command-Line Parameters

The system supports various command-line parameters to configure the connection:

| Parameter | Description |
|-----------|-------------|
| `-dial <number>` | Dials the specified phone number |
| `-answer` | Waits for and answers an incoming call |
| `-9600`, `-14400`, etc. | Sets the baud rate |
| `-player1`, `-player2` | Forces the local system to be a specific player (overrides automatic negotiation) |
| `@<file>` | Reads parameters from a response file |

Sources: [sersrc/SERSETUP.C:268-272](), [sersrc/SERSETUP.C:537-602](), [sersrc/SERSETUP.C:651-669]()

## Network Configuration

The system sets up the following network configuration for DOOM:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ticdup` | 1 | Number of duplicate packets to send (reliability) |
| `extratics` | 0 | Number of extra tics to buffer (reduces latency effects) |
| `numnodes` | 2 | Number of nodes in the network (always 2 for serial) |
| `numplayers` | 2 | Number of players in the game |
| `drone` | 0 | Whether this node is a drone (non-player) |

Sources: [sersrc/SERSETUP.C:621-625]()

---

