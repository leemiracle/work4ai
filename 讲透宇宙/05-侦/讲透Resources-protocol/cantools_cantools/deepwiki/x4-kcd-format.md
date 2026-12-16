<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · extra page KCD Format · fetched 2026-11-16 -->

# KCD Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/files/kcd/dump.kcd](tests/files/kcd/dump.kcd)
- [tests/test_convert.py](tests/test_convert.py)

</details>



## Purpose and Scope

This document describes the KCD (Kayak CAN Definition) format and how it is handled within the CANtools library. KCD is an XML-based format for defining Controller Area Network (CAN) databases, providing a structured way to define nodes, buses, messages, and signals in a CAN network. For information about other database formats supported by CANtools, see [Database Formats](#2.1).

## Overview of KCD Format

KCD (Kayak CAN Definition) is an XML-based format developed for the Kayak CAN analyzer tool. Unlike the proprietary Vector DBC format ([DBC Format](#2.1.1)), KCD is open and based on XML, making it more accessible and easier to parse with standard XML libraries.

The format organizes CAN networks hierarchically, defining nodes, buses, messages, and signals with their associated attributes and relationships.

```mermaid
graph TD
    subgraph "KCD File Structure"
        ND["NetworkDefinition"] --> DOC["Document"]
        ND --> NODE["Node"]
        ND --> BUS["Bus"]
        BUS --> MSG["Message"]
        MSG --> PROD["Producer"]
        MSG --> SIG["Signal"]
        MSG --> MPX["Multiplex"]
        PROD --> NREF["NodeRef"]
        SIG --> CONS["Consumer"]
        SIG --> VAL["Value"]
        SIG --> LS["LabelSet"]
        CONS --> NREF2["NodeRef"]
        LS --> LBL["Label"]
        MPX --> MGRP["MuxGroup"]
        MGRP --> MSIG["Signal"]
    end
```

Sources: [tests/files/kcd/dump.kcd:1-67]()

## Key Elements in KCD Format

### NetworkDefinition

The root element of a KCD file that contains all definitions for a CAN network. It typically includes the XML namespace declaration and schema reference.

```xml
<NetworkDefinition xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" 
                   xmlns="http://kayak.2codeornot2code.org/1.0" 
                   xsi:noNamespaceSchemaLocation="Definition.xsd">
```

### Node

Represents a physical node (ECU) in the network, with attributes for ID and name.

```xml
<Node id="1" name="Node1" />
```

### Bus

Defines a CAN bus containing multiple messages.

```xml
<Bus name="Bus">
  <!-- Messages defined here -->
</Bus>
```

### Message

Defines a CAN message with attributes for ID, name, length, and optional interval.

```xml
<Message id="0x001" name="Message1" length="5">
  <!-- Signals, producers, etc. defined here -->
</Message>
```

Key attributes include:
- `id`: The CAN message ID (in hexadecimal)
- `name`: A human-readable name for the message
- `length`: The message length in bytes
- `interval`: Optional message transmission interval in ms
- `format`: Optional message format (e.g., "extended" for extended frame format)

### Signal

Defines a signal within a message with attributes for name, offset, length, etc.

```xml
<Signal name="Signal1" offset="0" length="8" />
```

Key attributes include:
- `name`: Signal name
- `offset`: Bit offset within the message
- `length`: Signal length in bits (optional, defaults to 1)
- `endianess`: Byte order ("little" or "big", defaults to "little")

### Value

Defines the characteristics of a signal value including type, scaling, unit, etc.

```xml
<Value min="0" max="100" slope="0.05" intercept="-40" unit="Cel" type="signed" />
```

Key attributes include:
- `type`: Data type (e.g., "signed", "unsigned", "single", "double")
- `min`/`max`: Value range
- `slope`/`intercept`: Scaling parameters
- `unit`: Engineering unit

### LabelSet and Label

Defines value-to-text mappings (enumerations) for a signal.

```xml
<LabelSet>
  <Label name="label1" value="0" />
  <Label name="label2" value="1" />
</LabelSet>
```

### Multiplex and MuxGroup

Defines multiplexed signals, where the content of a message depends on a multiplexer value.

```xml
<Multiplex name="Mux1" offset="16" length="2">
  <MuxGroup count="0">
    <!-- Signals for multiplexer value 0 -->
  </MuxGroup>
  <MuxGroup count="1">
    <!-- Signals for multiplexer value 1 -->
  </MuxGroup>
</Multiplex>
```

Sources: [tests/files/kcd/dump.kcd:1-67]()

## KCD Format in CANtools

CANtools provides seamless integration with KCD files, allowing users to load KCD files into the internal database representation and dump databases back to KCD format.

```mermaid
graph TD
    subgraph "KCD Handling in CANtools"
        USER["User/Application"] --> LOAD["load_file()"]
        USER --> DUMP["dump_file()"]
        
        LOAD --> FMT["Format Detection"]
        FMT -->|"KCD Format"| KCD_PARSER["KCD Parser"]
        KCD_PARSER --> DB["Database Object"]
        
        DB --> MSGS["Messages"]
        DB --> SIGS["Signals"]
        DB --> NODES["Nodes"]
        
        DB --> DUMP
        DUMP -->|"KCD Format"| KCD_OUT["KCD File"]
    end
```

The KCD parser in CANtools handles the conversion between the XML structure of KCD files and the unified internal database representation. This allows for consistent handling of CAN network definitions regardless of the source format.

Sources: [tests/test_convert.py:166-203]()

## Loading and Dumping KCD Files

### Loading KCD Files

To load a KCD file in CANtools:

```python
import cantools

# Load a KCD file
db = cantools.database.load_file('path/to/file.kcd')
```

The `load_file` function automatically detects the file format based on extension and content, and uses the appropriate parser.

### Dumping to KCD Format

To dump a database object to a KCD file:

```python
# Dump a database to KCD format
cantools.database.dump_file(db, 'output.kcd')
```

### Signal Ordering in KCD

Unlike with the DBC format, signals in KCD files are not automatically sorted when dumping. The order of signals in the loaded database is preserved by default. However, custom sorting can be applied:

```python
# Sort signals by name when dumping
def sort_signals(signals):
    return sorted(signals, key=lambda sig: sig.name)

cantools.database.dump_file(db, 'output.kcd', sort_signals=sort_signals)
```

Sources: [tests/test_convert.py:166-203]()

## Comparing KCD with Other Formats

The table below compares key features of KCD with other formats supported by CANtools:

| Feature | KCD | DBC | SYM | ARXML |
|---------|-----|-----|-----|-------|
| Format | XML | Text-based | Text-based | XML |
| Origin | Kayak project | Vector CANdb++ | PEAK-System | AUTOSAR |
| Multiplexed signals | Yes | Yes | Limited | Yes |
| Signal data types | Basic + float | Basic + float | Basic | Comprehensive |
| Node definitions | Explicit | Implicit | Limited | Comprehensive |
| Signal value scaling | Yes | Yes | Yes | Yes |
| Extended frames | Attribute | Implicit in ID | Limited | Yes |
| Open format | Yes | No (proprietary) | Yes | Yes |
| Industry adoption | Medium | High | Medium | High |

KCD's XML structure provides advantages for:
1. Human readability with proper XML formatting
2. Easy parsing using standard XML libraries
3. Clear hierarchical organization of network components
4. Explicit producer/consumer relationships between nodes and signals

Sources: [tests/test_convert.py:79-137]()

## Example KCD File Structure

Here's an annotated example of a simple KCD file structure:

```xml
<NetworkDefinition xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns="http://kayak.2codeornot2code.org/1.0">
  <Document version="1.0" />
  
  <!-- Node definitions -->
  <Node id="1" name="Engine" />
  <Node id="2" name="Transmission" />
  
  <!-- Bus definition -->
  <Bus name="Powertrain">
    <!-- Message definition -->
    <Message id="0x100" name="EngineStatus" length="8">
      <Producer>
        <NodeRef id="1" />
      </Producer>
      
      <!-- Simple signal -->
      <Signal name="EngineSpeed" offset="0" length="16">
        <Consumer>
          <NodeRef id="2" />
        </Consumer>
        <Value min="0" max="16383" slope="1" intercept="0" unit="rpm" />
      </Signal>
      
      <!-- Signal with enumeration -->
      <Signal name="EngineRunning" offset="16" length="1">
        <Value type="unsigned" />
        <LabelSet>
          <Label name="Off" value="0" />
          <Label name="Running" value="1" />
        </LabelSet>
      </Signal>
      
      <!-- Multiplexed signals -->
      <Multiplex name="StatusType" offset="24" length="8">
        <MuxGroup count="0">
          <Signal name="OilPressure" offset="32" length="8">
            <Value slope="0.5" unit="kPa" />
          </Signal>
        </MuxGroup>
        <MuxGroup count="1">
          <Signal name="OilTemperature" offset="32" length="8">
            <Value slope="1" intercept="-40" unit="C" />
          </Signal>
        </MuxGroup>
      </Multiplex>
    </Message>
  </Bus>
</NetworkDefinition>
```

Sources: [tests/files/kcd/dump.kcd:1-67]()

## Conversion Between Formats

CANtools provides functionality to convert between different CAN database formats, including KCD to/from other formats like DBC:

```python
# Load a KCD file
db = cantools.database.load_file('input.kcd')

# Dump to DBC format
cantools.database.dump_file(db, 'output.dbc')

# Command-line conversion
# cantools convert input.kcd output.dbc
```

When converting between formats, CANtools maintains the semantic meaning of the network definition while adapting to the target format's syntax and capabilities.

Sources: [tests/test_convert.py:79-137]()

## Summary

The KCD format provides a structured, XML-based approach to defining CAN networks. Its hierarchical organization and explicit node relationships make it particularly useful for systems where these relationships need to be clearly documented. 

CANtools provides comprehensive support for KCD files, allowing them to be loaded, manipulated, and saved with the same API used for other CAN database formats. This enables seamless integration of KCD files into workflows that might also involve other formats like DBC or ARXML.

For more information about working with CAN databases in CANtools, see [Loading & Dumping](#2.2) and [Working with Messages & Signals](#2.3).

---

