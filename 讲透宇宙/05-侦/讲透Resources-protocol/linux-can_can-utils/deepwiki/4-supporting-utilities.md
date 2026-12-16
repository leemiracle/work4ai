<!-- source: DeepWiki mcp.deepwiki.com · repo linux-can/can-utils · page 4 Supporting Utilities · fetched 2026-11-16 -->

# Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asc2log.c](asc2log.c)
- [calc-bit-timing/can-calc-bit-timing.c](calc-bit-timing/can-calc-bit-timing.c)
- [calc-bit-timing/compat.h](calc-bit-timing/compat.h)
- [log2asc.c](log2asc.c)
- [slcan_attach.c](slcan_attach.c)
- [slcand.c](slcand.c)

</details>



This page provides detailed information about the support tools in the linux-can/can-utils repository that enhance CAN bus development and usage. These utilities complement the core CAN utilities by providing additional functionality for log file conversion, serial line CAN interfacing, and parameter calculation. For information about core CAN utilities like candump and cansend, see [Core CAN Utilities](#2).

## Log File Conversion Tools

The SocketCAN utilities include tools for converting between different CAN log formats, which is essential for analyzing and processing CAN bus data with various tools.

### CAN Log Format Conversion

Two complementary utilities handle the conversion between human-readable ASC format (used by many commercial CAN tools) and the compact binary format used by SocketCAN:

```mermaid
flowchart LR
    subgraph "Log Formats"
        asc["ASCII Log\n(.asc)"]
        bin["Binary Log\n(.log)"]
    end
    
    subgraph "Conversion Tools"
        asc2log["asc2log"]
        log2asc["log2asc"]
    end
    
    asc -- "convert to binary" --> asc2log
    asc2log -- "creates" --> bin
    bin -- "convert to ASCII" --> log2asc
    log2asc -- "creates" --> asc
    
    candump["candump\n(with -l option)"] -- "creates" --> bin
    bin -- "replay with" --> canplayer["canplayer"]
```

#### asc2log

This utility converts ASC (ASCII) format log files to the more compact binary format used by SocketCAN.

**Usage:**
```
asc2log [options]
  -I <infile>     (default stdin)
  -O <outfile>    (default stdout)
  -d              (disable direction information R/T)
  -v              (verbose)
```

**Example:**
```
asc2log -I candump.asc -O candump.log
```

The tool can handle various ASC formats, including:
- Classic CAN frames
- CAN FD frames
- CAN XL frames
- Error frames

Sources: [asc2log.c:75-84](), [asc2log.c:149-151](), [asc2log.c:257-259](), [asc2log.c:383-385]()

#### log2asc

This utility performs the reverse operation, converting binary log files into human-readable ASC format.

**Usage:**
```
log2asc [options] [can-interfaces]
  -I <infile>     (default stdin)
  -O <outfile>    (default stdout)
  -4              (reduce decimal place to 4 digits)
  -n              (set newline to cr/lf - default lf)
  -f              (use CANFD format also for CAN CC)
  -x              (use CANXL format also for CAN CC/FD)
  -r              (suppress dlc for RTR frames - pre v8.5 tools)
```

**Example:**
```
log2asc -I candump.log -O candump.asc can0
```

Sources: [log2asc.c:68-80](), [log2asc.c:325-366]()

### Log Format Structure

The conversion tools handle several frame types and formats:

| Format | Description | Tools Support |
|--------|-------------|---------------|
| ASC Format | Human-readable text format with timestamps and frame data | Both tools |
| Binary Log | Compact binary format for efficient storage | Both tools |
| CAN Classic | Standard CAN frames with up to 8 bytes of data | Full support |
| CAN FD | Flexible data rate frames with up to 64 bytes | Full support |
| CAN XL | Extended length frames with up to 2048 bytes | Full support |

Sources: [asc2log.c:57-70](), [log2asc.c:57-64]()

## Serial Line CAN (SLCAN) Tools

The SLCAN utilities provide support for using serial devices as CAN interfaces through the serial line CAN protocol.

```mermaid
flowchart TD
    subgraph "Serial Hardware"
        uart["Serial Device\n(UART/USB)"]
    end
    
    subgraph "Kernel Space"
        ldisc["N_SLCAN\nLine Discipline"]
        socketcan["SocketCAN\nSubsystem"]
    end
    
    subgraph "User Space Tools"
        slcan_attach["slcan_attach\n(Configuration/Setup)"]
        slcand["slcand\n(Daemon)"]
        can_utils["CAN Utilities\n(candump, cansend, etc.)"]
    end
    
    uart <--> ldisc
    ldisc <--> socketcan
    socketcan <--> can_utils
    slcan_attach -- "configures" --> uart
    slcan_attach -- "attaches line discipline" --> ldisc
    slcand -- "manages" --> uart
    slcand -- "attaches/maintains" --> ldisc
```

### slcan_attach

This tool configures and attaches a serial device to the SLCAN line discipline, making it available as a CAN network interface.

**Usage:**
```
slcan_attach [options] <tty> [canif-name]
  -o               (send open command 'O\r')
  -l               (send listen only command 'L\r', overrides -o)
  -c               (send close command 'C\r')
  -f               (read status flags with 'F\r' to reset error states)
  -s <speed>       (set CAN speed 0..8)
  -b <btr>         (set bit time register value)
  -d               (only detach line discipline)
  -w               (attach - wait for keypress - detach)
  -n <name>        (assign created netdevice name)
```

**Example:**
```
slcan_attach -o -s6 /dev/ttyUSB0 can0
```

Sources: [slcan_attach.c:58-90](), [slcan_attach.c:211-224]()

### slcand

This daemon provides a persistent service for maintaining a serial line CAN interface. It's especially useful for systems where you need the CAN interface to be automatically managed.

**Usage:**
```
slcand [options] <tty> [canif-name]
  -o               (send open command 'O\r')
  -c               (send close command 'C\r')
  -f               (read status flags with 'F\r' to reset error states)
  -l               (send listen only command 'L\r', overrides -o)
  -s <speed>       (set CAN speed 0..8)
  -S <speed>       (set UART speed in baud)
  -t <type>        (set UART flow control type 'hw' or 'sw')
  -b <btr>         (set bit time register value)
  -F               (stay in foreground; no daemonize)
```

**Example:**
```
slcand -o -c -f -s6 /dev/ttyUSB0 can0
```

**CAN Speed Settings:**

| Speed Option | Bitrate |
|--------------|---------|
| 0 | 10 Kbit/s |
| 1 | 20 Kbit/s |
| 2 | 50 Kbit/s |
| 3 | 100 Kbit/s |
| 4 | 125 Kbit/s |
| 5 | 250 Kbit/s |
| 6 | 500 Kbit/s |
| 7 | 800 Kbit/s |
| 8 | 1000 Kbit/s |

Sources: [slcand.c:73-91](), [slcan_attach.c:72-83]()

### SLCAN Communication Protocol

The serial line CAN protocol uses ASCII commands sent to the serial device:

| Command | Description |
|---------|-------------|
| `O\r` | Open CAN channel |
| `L\r` | Open CAN channel in listen-only mode |
| `C\r` | Close CAN channel |
| `F\r` | Read status flags |
| `S<n>\r` | Set CAN speed (0-8) |
| `s<btr>\r` | Set bit timing registers directly |

Sources: [slcand.c:328-341](), [slcan_attach.c:173-209]()

## CAN Bit Timing Calculation

The `can-calc-bit-timing` utility helps calculate appropriate bit timing parameters for CAN controllers.

```mermaid
flowchart LR
    subgraph "Input Parameters"
        bitrate["Desired Bitrate"]
        sample_point["Sample Point"]
        clock["Controller Clock"]
        controller["Controller Type"]
    end
    
    subgraph "can-calc-bit-timing"
        algorithms["Bit Timing Algorithms"]
        constraints["Controller Constraints"]
        calculator["Parameter Calculator"]
    end
    
    subgraph "Output Parameters"
        prop_seg["Propagation Segment"]
        phase_seg1["Phase Segment 1"]
        phase_seg2["Phase Segment 2"]
        sjw["Sync Jump Width"]
        brp["Bit Rate Prescaler"]
        register_values["Controller Registers"]
    end
    
    bitrate --> calculator
    sample_point --> calculator
    clock --> calculator
    controller --> constraints
    constraints --> calculator
    algorithms --> calculator
    
    calculator --> prop_seg
    calculator --> phase_seg1
    calculator --> phase_seg2
    calculator --> sjw
    calculator --> brp
    calculator --> register_values
```

### can-calc-bit-timing

This utility calculates appropriate bit timing parameters for a wide range of CAN controllers, helping users configure their CAN hardware correctly.

**Usage:**
```
can-calc-bit-timing [options] [<CAN-controller-name>]
  -q              don't print header line
  -v              verbose output, print bit timing const
  -l              list all support CAN controller names
  -b <bitrate>    arbitration bit-rate in bits/sec
  -d <bitrate>    data bit-rate in bits/sec
  -s <samp_pt>    sample-point in one-tenth of a percent
                  or 0 for CIA recommended sample points
  -c <clock>      real CAN system clock in Hz
  --alg <alg>     choose specified algorithm for bit-timing calculation
```

**Example:**
```
can-calc-bit-timing -b 500000 -c 24000000 mcp251x
```

For manual bit timing parameter specification:
```
can-calc-bit-timing --tq 125 --prop-seg 6 --phase-seg1 7 --phase-seg2 2 --sjw 1 --brp 8
```

Sources: [calc-bit-timing/can-calc-bit-timing.c:96-122](), [calc-bit-timing/can-calc-bit-timing.c:1133-1181]()

### Supported Controllers

The utility supports many different CAN controllers, each with specific constraints on bit timing parameters:

| Controller | Description | CAN FD Support |
|------------|-------------|---------------|
| bxcan | STM32 series | No |
| mcp251x | Microchip SPI CAN controllers | No |
| mcp251xfd | Microchip SPI CAN FD controllers | Yes |
| sja1000 | NXP SJA1000 and compatible | No |
| flexcan | NXP FlexCAN | No |
| flexcan-fd | NXP FlexCAN FD | Yes |
| mcan | Bosch M_CAN | Yes |
| ti_hecc | TI HECC CAN | No |
| c_can | Bosch C_CAN | No |
| *and many more* | | |

The tool will provide relevant register values for the selected controller.

Sources: [calc-bit-timing/can-calc-bit-timing.c:287-1097]()

### Bit Timing Algorithms

The calculator offers several algorithm implementations from different kernel versions:

| Algorithm | Description |
|-----------|-------------|
| v6.3 | Latest algorithm (default) |
| v5.19 | Kernel v5.19 algorithm |
| v5.16 | Kernel v5.16 algorithm |
| v4.8 | Kernel v4.8 algorithm |
| v3.18 | Kernel v3.18 algorithm |
| v2.6.31 | Kernel v2.6.31 algorithm |

Sources: [calc-bit-timing/can-calc-bit-timing.c:1185-1212]()

## Integration with Core CAN Utilities

The supporting utilities work together with the core CAN utilities to form a complete ecosystem for CAN development and analysis.

```mermaid
flowchart TD
    subgraph "Physical Layer"
        can_hw["CAN Hardware"]
        serial["Serial Devices"]
    end
    
    subgraph "Kernel Space"
        socketcan["SocketCAN\nKernel Subsystem"]
        slcan_ldisc["SLCAN\nLine Discipline"]
    end
    
    subgraph "Supporting Utilities"
        slcan_tools["SLCAN Tools\nslcan_attach, slcand"]
        log_conv["Log Conversion\nasc2log, log2asc"]
        timing_calc["Bit Timing Calculation\ncan-calc-bit-timing"]
    end
    
    subgraph "Core CAN Utilities"
        monitor["Monitoring Tools\ncandump, cansniffer"]
        transmit["Transmission Tools\ncansend, cangen"]
        playback["Playback Tool\ncanplayer"]
    end
    
    can_hw <--> socketcan
    serial <--> slcan_ldisc
    slcan_ldisc <--> socketcan
    
    slcan_tools -- "configures" --> slcan_ldisc
    timing_calc -- "helps configure" --> can_hw
    
    socketcan <--> monitor
    socketcan <--> transmit
    socketcan <--> playback
    
    monitor -- "generates logs" --> log_conv
    log_conv -- "converts logs for" --> playback
```

Sources: [asc2log.c:1-44](), [log2asc.c:1-44](), [slcan_attach.c:1-44](), [slcand.c:1-44](), [calc-bit-timing/can-calc-bit-timing.c:1-18]()

---

