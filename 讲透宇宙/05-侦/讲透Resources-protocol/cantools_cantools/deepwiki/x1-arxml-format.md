<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · extra page ARXML Format · fetched 2026-11-16 -->

# ARXML Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/arxml/system-3.2.3.arxml](tests/files/arxml/system-3.2.3.arxml)
- [tests/files/arxml/system-4.2.arxml](tests/files/arxml/system-4.2.arxml)
- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/test_convert.py](tests/test_convert.py)
- [tests/test_list.py](tests/test_list.py)

</details>



This document describes the ARXML (AUTOSAR XML) format support in the cantools library. ARXML is the standard exchange format used in AUTOSAR (AUTomotive Open System ARchitecture) that provides a structured way to describe automotive electronic systems, including CAN networks, ECUs, signals, and more. For information about other database formats supported by cantools, see [Database Formats](#2.1).

## Overview

ARXML is an XML-based file format that contains hierarchical definitions of automotive network systems. Cantools supports parsing ARXML files to extract CAN-related information such as messages, signals, nodes (ECUs), and bus properties.

The library supports both AUTOSAR 3.x and 4.x ARXML versions, which have different namespaces and slightly different structures.

```mermaid
graph TD
    Client["User Application"] -->|"load_file('file.arxml')"| Parser["ARXML Parser"]
    Parser --> Loader["Database Loader"]
    Loader --> Database["Database Object"]
    Database --> Messages["Messages"]
    Database --> Signals["Signals"] 
    Database --> Nodes["Nodes"]
    Database --> Buses["Buses"]
```

*Diagram: ARXML parsing flow in cantools*

Sources: [tests/files/arxml/system-4.2.arxml:1-2](tests/files/arxml/system-4.2.arxml:1-2), [tests/test_list.py:107-164](tests/test_list.py:107-164)

## ARXML Structure in Cantools

Cantools extracts CAN-related information from the complex hierarchical structure of ARXML files. Here's a simplified view of the key ARXML elements that cantools processes:

```mermaid
graph TD
    AUTOSAR["AUTOSAR Root"] --> Packages["AR-PACKAGES"]
    Packages --> Cluster["Cluster Package"]
    Packages --> ECU["ECU Package"]
    Packages --> SystemSignals["System Signals"]
    
    Cluster --> CanCluster["CAN-CLUSTER"]
    CanCluster --> PhysicalChannels["PHYSICAL-CHANNELS"]
    PhysicalChannels --> FrameTriggerings["FRAME-TRIGGERINGS"]
    FrameTriggerings --> CanFrames["CAN Frames"]
    
    ECU --> ECUInstances["ECU-INSTANCE"]
    
    SystemSignals --> SignalDefs["Signal Definitions"]
    
    CanFrames --> PDUMappings["PDU-TO-FRAME-MAPPINGS"]
    PDUMappings --> PDUs["PDUs (I-PDUs)"]
    PDUs --> SignalMappings["Signal Mappings"]
    SignalMappings --> ISignals["I-SIGNAL"]
```

*Diagram: Key ARXML elements processed by cantools*

Sources: [tests/files/arxml/system-4.2.arxml:2-395](tests/files/arxml/system-4.2.arxml:2-395)

## Supported Features

### ECU (Node) Information

Cantools extracts ECU/node information from ARXML files, including:
- Node names
- Node comments (potentially in multiple languages)

Example from test files:

```
DJ:
Dancer:
  Comment[FOR-ALL]: Rhythm is a Dancer!
Guard:
```

Sources: [tests/test_list.py:147-164](tests/test_list.py:147-164), [tests/files/arxml/system-4.2.arxml:5-48](tests/files/arxml/system-4.2.arxml:5-48)

### Bus Properties

Cantools can extract bus-level properties:
- Baudrate
- CAN-FD capability
- FD baudrate (if applicable)
- Protocol version

Example from test files:

```
Cluster0:
  Comment[FOR-ALL]: The great CAN cluster
  Baudrate: 500000
  CAN-FD enabled: True
  FD Baudrate: 2000000
```

Sources: [tests/test_list.py:485-503](tests/test_list.py:485-503), [tests/files/arxml/system-4.2.arxml:183-293](tests/files/arxml/system-4.2.arxml:183-293)

### Message Properties

Detailed message properties are extracted from ARXML files:

| Property | Description |
|----------|-------------|
| Name | Message name |
| Frame ID | CAN identifier for the message |
| Size | Message length in bytes |
| Extended frame | Whether the message uses extended CAN ID |
| CAN-FD frame | Whether the message uses CAN-FD format |
| Cycle time | Message transmission interval (if specified) |
| Network management | Whether it's a network management frame |
| Security features | End-to-end protection, authentication |

Sources: [tests/test_list.py:167-225](tests/test_list.py:167-225), [tests/files/arxml/system-4.2.arxml:296-394](tests/files/arxml/system-4.2.arxml:296-394)

### Signal Properties

Cantools extracts detailed signal information:

| Property | Description |
|----------|-------------|
| Name | Signal name |
| Start bit | Bit position where signal starts |
| Length | Size of signal in bits |
| Byte order | Endianness (little_endian/big_endian) |
| Signed | Whether signal is signed |
| Initial value | Default value if specified |
| Scaling | Scaling factor for physical value conversion |
| Offset | Offset for physical value conversion |
| Min/Max | Range limits |
| Unit | Measurement unit |
| Values | Named values (enumeration values) |
| Comments | Signal descriptions |

Sources: [tests/test_list.py:192-222](tests/test_list.py:192-222), [tests/files/arxml/system-4.2.arxml:396-710](tests/files/arxml/system-4.2.arxml:396-710)

### Multiplexed Messages

Cantools supports multiplexed messages defined in ARXML:
- Multiplexer signals (selector signals)
- Dynamically selected signal sets based on multiplexer value
- Static signals that appear in all variants

```mermaid
graph TD
    Message["Multiplexed Message"] --> Static["Static Signals"]
    Message --> Selector["Multiplexer Signal"]
    Message --> Dynamic["Dynamic Signals"]
    
    Selector -->|"value = 0"| DynamicSet0["Signal Set 0"]
    Selector -->|"value = 1"| DynamicSet1["Signal Set 1"]
    Selector -->|"value = n"| DynamicSetN["Signal Set n"]
```

*Diagram: Structure of a multiplexed message in ARXML*

Sources: [tests/files/arxml/system-4.2.arxml:772-780](tests/files/arxml/system-4.2.arxml:772-780)

### Security Features

Cantools can extract security-related features from ARXML files:
- End-to-end protection profiles
- Data IDs for protection
- Authentication information
- Freshness values

Example output from test files:

```
End-to-end properties:
  Category: Profile5
  Data IDs: [321]
  Protected size: 4 bytes
Is secured: True
Security properties:
  Authentication algorithm: KnockKnock
  Freshness algorithm: SmellyCheese
  Data ID: 1337
  Authentication transmit bits: 10
  Freshness counter size: 32 bits
  Freshness counter transmit size: 6 bits
  Secured size: 4 bytes
```

Sources: [tests/test_list.py:407-480](tests/test_list.py:407-480)

## Loading and Using ARXML Files

### Loading ARXML Files

ARXML files can be loaded using the `load_file` or `load_string` functions in the cantools.database module:

```python
import cantools

# Load an ARXML file
db = cantools.database.load_file('path/to/file.arxml')

# List all messages
for message in db.messages:
    print(f"{message.name}: 0x{message.frame_id:x}")
```

### Converting To/From ARXML

Cantools can convert between different CAN database formats:

```python
import cantools

# Load an ARXML file
db = cantools.database.load_file('input.arxml')

# Convert to DBC format
cantools.database.dump_file(db, 'output.dbc')
```

The conversion process preserves most information but may have limitations when converting between formats with different capabilities.

Sources: [tests/test_convert.py:1-235](tests/test_convert.py:1-235)

## ARXML Version Differences

Cantools handles both AUTOSAR 3.x and 4.x ARXML formats:

| Feature | AUTOSAR 3.x | AUTOSAR 4.x |
|---------|-------------|-------------|
| Namespace | `xmlns="http://autosar.org/3.2.3"` | `xmlns="http://autosar.org/schema/r4.0"` |
| Package hierarchy | `TOP-LEVEL-PACKAGES` | `AR-PACKAGES` |
| UUID handling | Less prevalent | More consistent UUID attributes |
| ECU structure | Simpler | More detailed |

Sources: [tests/files/arxml/system-3.2.3.arxml:1-2](tests/files/arxml/system-3.2.3.arxml:1-2), [tests/files/arxml/system-4.2.arxml:1-2](tests/files/arxml/system-4.2.arxml:1-2)

## ARXML to Internal Model Mapping

The following diagram shows how cantools maps ARXML entities to its internal database model:

```mermaid
graph TD
    ARXML["ARXML File"] --> Parser["ARXML Parser"]
    Parser --> Database["Database Object"]
    
    CanCluster["CAN-CLUSTER"] -->|"mapped to"| Bus["Bus Object"]
    ECUInstance["ECU-INSTANCE"] -->|"mapped to"| Node["Node Object"]
    CanFrame["CAN-FRAME"] -->|"mapped to"| Message["Message Object"]
    ISignal["I-SIGNAL"] -->|"mapped to"| Signal["Signal Object"]
    
    FrameTriggering["FRAME-TRIGGERING"] -->|"extracts"| FrameInfo["Frame ID, Properties"]
    PDUtoFrameMapping["PDU-TO-FRAME-MAPPING"] -->|"resolves"| SignalMapping["Signal Layout"]
    
    Database --> Bus
    Database --> Node
    Database --> Message
    Message --> Signal
```

*Diagram: Mapping between ARXML entities and cantools internal model*

Sources: [tests/test_list.py:167-225](tests/test_list.py:167-225), [tests/test_list.py:110-122](tests/test_list.py:110-122)

## Conclusion

Cantools provides robust support for ARXML files, allowing users to extract CAN network information from AUTOSAR specifications. The library handles the complexity of ARXML structures, converting them into a simplified, consistent internal model that can be easily used for CAN bus operations or converted to other formats.

---

