<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · page 5 Software & Analysis Tools · fetched 2026-11-16 -->

# Software & Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packet_parse/joycon_console_conversation.txt](packet_parse/joycon_console_conversation.txt)
- [packet_parse/joycon_crc.py](packet_parse/joycon_crc.py)
- [packet_parse/nxbt/AUTHORS](packet_parse/nxbt/AUTHORS)
- [packet_parse/nxbt/CMakeLists.txt](packet_parse/nxbt/CMakeLists.txt)
- [packet_parse/nxbt/README.md](packet_parse/nxbt/README.md)
- [packet_parse/nxbt/packet-nxbt.c](packet_parse/nxbt/packet-nxbt.c)

</details>



This page provides a comprehensive overview of the software tools used for reverse engineering the Nintendo Switch Joy-Con controllers. These tools enable capturing, parsing, and analyzing the communication between Joy-Cons and the Nintendo Switch console, facilitating a deeper understanding of the protocols and mechanisms at work.

For information about hardware components, see [Hardware Architecture](#2), and for communication protocol details, see [Communication Protocols](#3).

## 1. Tools Overview

The Joy-Con reverse engineering process relies on several key software tools that work together to capture and analyze data:

```mermaid
graph TD
    subgraph "Capture Tools"
        WireShark["Wireshark + NXBT Plugin"]
        LogicAnalyzer["Logic Analyzer Software"]
        HID_Sniffer["USB HID Sniffers"]
    end
    
    subgraph "Analysis Tools"
        PacketParsing["Packet Parsing Scripts"]
        CRC["CRC Validation"]
        DataVisualizers["Data Visualizers"]
    end
    
    subgraph "Data Sources"
        Bluetooth["Bluetooth HID Traffic"]
        USB["USB Connection"]
        RailConn["Rail Connection"]
    end
    
    Bluetooth --> WireShark
    USB --> HID_Sniffer
    RailConn --> LogicAnalyzer
    
    WireShark --> PacketParsing
    HID_Sniffer --> PacketParsing
    LogicAnalyzer --> PacketParsing
    
    PacketParsing --> CRC
    PacketParsing --> DataVisualizers
```

Sources: [packet_parse/nxbt/packet-nxbt.c:1-805](), [packet_parse/joycon_crc.py:1-77]()

## 2. NXBT Protocol Dissector

The NXBT Protocol Dissector is a Wireshark plugin specifically designed to analyze Bluetooth communication between Nintendo Switch and Joy-Con controllers. It interprets and displays the packet structure in a human-readable format.

```mermaid
graph LR
    subgraph "Wireshark Platform"
        WireShark["Wireshark"]
        NXBT["NXBT Plugin"]
        BTL2CAP["Bluetooth L2CAP Layer"]
    end
    
    subgraph "NXBT Parser Components"
        Header["Header Parser"]
        Rumble["Rumble Data Parser"]
        Subcommand["Subcommand Parser"]
        SubReply["Subcommand Reply Parser"]
        MCU["MCU Data Parser"]
        SPI["SPI Operations Parser"]
    end
    
    BTL2CAP --> NXBT
    NXBT --> dissect_nxbt
    
    dissect_nxbt --> Header
    dissect_nxbt --> Rumble
    dissect_nxbt --> Subcommand
    dissect_nxbt --> SubReply
    dissect_nxbt --> MCU
    
    Subcommand --> SPI
    SubReply --> SPI
```

### 2.1. Key Features

The NXBT dissector can parse and display the following types of data:

- **Direction and packet types** - Distinguishes between input (from controller) and output (to controller) packets
- **Rumble data** - Parses left and right rumble motor values
- **Subcommands** - Interprets various subcommands (e.g., device info, input mode, player lights)
- **SPI flash operations** - Shows memory addresses, lengths, and data for SPI flash read/write operations
- **MCU data** - Parses MCU status, NFC/IR operations, and related data

### 2.2. Installation

The NXBT plugin requires compilation with Wireshark's source code. A simplified installation process:

1. Clone Wireshark repository
2. Copy the NXBT plugin to the Wireshark plugins directory
3. Configure build with CMake including the custom plugin
4. Compile Wireshark with the plugin
5. Run the compiled version or copy the plugin to your Wireshark plugins directory

See detailed installation instructions in the plugin's README file.

Sources: [packet_parse/nxbt/packet-nxbt.c:682-804](), [packet_parse/nxbt/README.md:1-49](), [packet_parse/nxbt/CMakeLists.txt:1-66]()

## 3. Packet Parsing and Validation

In addition to the Wireshark plugin, specialized scripts are used to parse and validate Joy-Con packets, particularly focusing on the CRC (Cyclic Redundancy Check) validation.

### 3.1. CRC Validation

Joy-Con packets use a specific CRC-8 algorithm with polynomial 0x8D to verify data integrity. The `joycon_crc.py` script implements this validation:

```mermaid
graph TD
    subgraph "CRC Validation Process"
        Input["Input: Joy-Con Packet"]
        Extract["Extract Packet Components:<br>Header, Data1, CRC Byte, Data2"]
        Calculate["Calculate CRC on Data1<br>Using Polynomial 0x8D"]
        Compare["Compare Calculated CRC<br>with Packet CRC Byte"]
        Result["Result: Valid/Invalid Packet"]
    end
    
    Input --> Extract
    Extract --> Calculate
    Calculate --> Compare
    Compare --> Result
```

The CRC validation process:

1. **Packet Structure Analysis**: Joy-Con command packets consist of a 4-byte header, 7 bytes of data, a 1-byte CRC, and potentially more data
2. **CRC Calculation**: Uses a lookup table-based approach for the CRC-8 algorithm with polynomial 0x8D and initial value 0x00
3. **Validation**: Compares the calculated CRC with the one included in the packet

The script can be used to validate both incoming and outgoing packets, helping debug communication issues and verify packet integrity.

Sources: [packet_parse/joycon_crc.py:1-77]()

## 4. Logic Analyzer Integration

Logic analyzers are critical tools for capturing and analyzing the physical communication between the Joy-Con and the Switch console, especially for the direct rail connection interface.

### 4.1. Capture Process

```mermaid
graph LR
    subgraph "Hardware Setup"
        JoyCon["Joy-Con"]
        ProbePoints["Rail Connection Probe Points"]
        LogicAnalyzer["Logic Analyzer Hardware"]
    end
    
    subgraph "Software Processing"
        CaptureSoftware["Logic Analyzer Software"]
        Export["Export Data (.logicdata)"]
        CustomParsers["Custom Protocol Parsers"]
    end
    
    JoyCon --- ProbePoints
    ProbePoints --- LogicAnalyzer
    LogicAnalyzer --> CaptureSoftware
    CaptureSoftware --> Export
    Export --> CustomParsers
```

### 4.2. Analysis Process

Logic analyzers are particularly useful for:

1. **UART Communication**: Capturing the UART serial communication over the physical rail connection
2. **SPI Protocol Analysis**: Examining SPI flash memory operations
3. **I2C Protocol Analysis**: Analyzing communication with sensors and other peripherals
4. **Timing Analysis**: Determining timing relationships between commands and responses

Logic capture data is typically exported in a format that can be further processed by custom scripts, which extract and interpret the protocol-specific information.

## 5. Tool Integration Workflow

The reverse engineering process typically involves multiple tools working together in a coordinated workflow:

```mermaid
graph TD
    subgraph "Data Acquisition"
        BT["Bluetooth Capture<br>(Wireshark + NXBT)"]
        USB["USB HID Capture<br>(HID Sniffer)"]
        Logic["Physical Interface Capture<br>(Logic Analyzer)"]
    end
    
    subgraph "Data Processing"
        RawPackets["Raw Packet Data"]
        ParsedData["Parsed Protocol Data"]
        ValidatedData["Validated Data<br>(CRC Check)"]
    end
    
    subgraph "Analysis"
        ProtocolAnalysis["Protocol Structure Analysis"]
        CommandDiscovery["Command/Subcommand Discovery"]
        MemoryMapping["Memory Mapping<br>(SPI Flash)"]
        DataStructures["Data Structure Analysis"]
    end
    
    BT --> RawPackets
    USB --> RawPackets
    Logic --> RawPackets
    
    RawPackets --> ParsedData
    ParsedData --> ValidatedData
    
    ValidatedData --> ProtocolAnalysis
    ValidatedData --> CommandDiscovery
    ValidatedData --> MemoryMapping
    ValidatedData --> DataStructures
    
    ProtocolAnalysis --> Documentation["Documentation"]
    CommandDiscovery --> Documentation
    MemoryMapping --> Documentation
    DataStructures --> Documentation
```

### 5.1. Typical Reverse Engineering Process

1. **Capture Data**: Using Wireshark with NXBT plugin for Bluetooth traffic or logic analyzers for physical connections
2. **Parse Raw Data**: Convert raw binary data to structured format using dissectors or custom scripts
3. **Validate Integrity**: Check CRC values to ensure data integrity
4. **Extract Protocol Information**: Identify packet structures, commands, and data formats
5. **Map Memory**: For SPI flash operations, map the memory addresses to their functions
6. **Document Findings**: Create comprehensive documentation of discovered protocols and structures

Sources: [packet_parse/nxbt/packet-nxbt.c:11-21](), [packet_parse/joycon_crc.py:1-10]()

## 6. Tool Extensibility

The existing tools are designed to be extensible to accommodate new discoveries and protocol changes. 

### 6.1. Extending the NXBT Dissector

The NXBT Wireshark plugin includes clear guidance for extending its functionality:

```
/* How to extend this:
 * Field xyz is not shown in Wireshark:
 * - add a handle
 * - add a register
 * - add the register to the list in proto_register
 * - call proto_tree_add_item at some point
 * - don't fuck up the cursor
 */
```

This allows researchers to add support for new packet types or fields as they are discovered during the reverse engineering process.

### 6.2. Custom Tool Development

Beyond the existing tools, researchers often develop custom tools tailored to specific aspects of the Joy-Con analysis:

- **Calibration Data Extractors**: Scripts that extract and interpret calibration data from SPI flash memory
- **IMU Data Analyzers**: Tools that process and visualize accelerometer and gyroscope data
- **Rumble Pattern Generators**: Software for experimenting with HD rumble patterns
- **Firmware Analysis Tools**: Utilities for analyzing firmware updates and patch mechanisms

Sources: [packet_parse/nxbt/packet-nxbt.c:13-21](), [packet_parse/nxbt/AUTHORS:1-12]()

## 7. Community Contributions

The Joy-Con reverse engineering tools are typically developed and maintained by community contributors. The NXBT plugin, for example, credits several contributors who helped figure out the protocol:

- CTCaer
- riking
- Psyvern
- pbsds
- wormyrocks
- mart1nro

This collaborative approach has been essential to the success of the Joy-Con reverse engineering efforts, with tools and knowledge being shared within the community.

Sources: [packet_parse/nxbt/AUTHORS:1-12]()

---

