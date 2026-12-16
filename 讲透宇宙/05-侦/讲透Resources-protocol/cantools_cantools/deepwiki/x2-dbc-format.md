<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · extra page DBC Format · fetched 2026-11-16 -->

# DBC Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/make.bat](docs/make.bat)
- [examples/dbc_io/dbc_input.dbc](examples/dbc_io/dbc_input.dbc)
- [src/cantools/database/can/c_source.py](src/cantools/database/can/c_source.py)
- [src/cantools/database/can/formats/dbc.py](src/cantools/database/can/formats/dbc.py)
- [src/cantools/database/can/message.py](src/cantools/database/can/message.py)
- [src/cantools/subparsers/plot.py](src/cantools/subparsers/plot.py)
- [src/cantools/tester.py](src/cantools/tester.py)
- [tests/files/dbc/issue_636_negative_scaling.dbc](tests/files/dbc/issue_636_negative_scaling.dbc)
- [tests/files/dbc/long_names.dbc](tests/files/dbc/long_names.dbc)

</details>



## Purpose and Scope

This document describes the DBC file format which is a widely used format for CAN bus database files, and how it is handled in the cantools library. The DBC format allows for defining CAN messages, signals, network nodes, and various attributes for automotive and industrial CAN networks. This page covers the structure of DBC files, how cantools parses and generates them, and the key components of the implementation.

For information about other database formats supported by cantools, see:
- [KCD Format](#2.1.2)
- [SYM Format](#2.1.3)
- [ARXML Format](#2.1.4)
- [Diagnostics (CDD)](#2.1.5)

For details on loading and dumping databases, see [Loading & Dumping](#2.2).

Sources: [src/cantools/database/can/formats/dbc.py:1-45]()

## DBC File Format Overview

The DBC format is a text-based file format that originated with Vector Informatik's CANdb++ tool. It has become a de facto standard for describing CAN networks and is widely used in the automotive industry.

A DBC file contains several sections:

- Version information
- Network nodes (ECUs)
- Messages (frames) and their signals
- Value tables (enumerated values)
- Signal multiplexing information
- Attribute definitions and values
- Comments for nodes, messages, and signals

### File Structure

The DBC file follows a specific layout with different sections defined by keywords. The basic structure is represented in the diagram below:

```mermaid
graph TD
    subgraph "DBC File Structure"
        VERSION["VERSION Section"] --> NS["NS_ Section<br/>(New Symbols)"]
        NS --> BS["BS_ Section<br/>(Bus Statistics)"]
        BS --> BU["BU_ Section<br/>(Network Nodes)"]
        BU --> VAL_TABLE["VAL_TABLE_ Section<br/>(Value Tables)"]
        VAL_TABLE --> BO["BO_ Sections<br/>(Messages)"]
        BO --> SG["SG_ Sections<br/>(Signals)"]
        BO --> BO_TX_BU["BO_TX_BU_ Sections<br/>(Message Transmitters)"]
        BO_TX_BU --> CM["CM_ Sections<br/>(Comments)"]
        CM --> BA_DEF["BA_DEF_ Sections<br/>(Attribute Definitions)"]
        BA_DEF --> BA["BA_ Sections<br/>(Attribute Values)"]
        BA --> VAL["VAL_ Sections<br/>(Signal Values)"]
        VAL --> SIG_GROUP["SIG_GROUP_ Sections<br/>(Signal Groups)"]
    end
```

Sources: [src/cantools/database/can/formats/dbc.py:47-103]()

## Key DBC Components

### Messages (BO_)

Messages are defined using the `BO_` keyword followed by the message ID, name, length in bytes, and the sender node name. Each message can contain multiple signals.

Format: `BO_ <id> <name>: <length> <sender>`

### Signals (SG_)

Signals are defined within messages using the `SG_` keyword followed by the signal name and various properties including:
- Start bit
- Length in bits
- Byte order (endianness)
- Value type (signed/unsigned)
- Scale and offset for physical values
- Minimum and maximum values
- Unit
- Receiver nodes

Format: `SG_ <name> [<mux>] : <start>|<length>@<byte_order><sign> (<scale>,<offset>) [<min>|<max>] "<unit>" <receivers>`

### Attribute Definitions (BA_DEF_)

Attribute definitions declare custom attributes that can be assigned to messages, signals, nodes, or the network as a whole.

Format: `BA_DEF_ [BU_|BO_|SG_] "<name>" <type> [<min>|<max>|<enum_values>];`

### Attribute Values (BA_)

Attribute values assign values to the attributes defined by `BA_DEF_` sections.

Format: `BA_ "<name>" [BU_|BO_|SG_] [<id>] [<signal_name>] <value>;`

### Value Tables (VAL_TABLE_)

Value tables define enumeration values for a signal.

Format: `VAL_TABLE_ <name> <value> "<text>" [<value> "<text>"] ... ;`

### Signal Values (VAL_)

Signal values associate enumeration values with specific signals.

Format: `VAL_ <message_id> <signal_name> <value> "<text>" [<value> "<text>"] ... ;`

### Comments (CM_)

Comments provide additional information for nodes, messages, or signals.

Format: `CM_ [BU_|BO_|SG_] [<id>] [<name>] "<comment>";`

Sources: 
- [src/cantools/database/can/formats/dbc.py:285-386]() 
- [src/cantools/database/can/message.py:48-120]()
- [src/cantools/database/can/formats/dbc.py:433-440]()

## DBC Format Implementation in cantools

The cantools library uses a combination of classes and functions to handle DBC files. The following diagram shows the relationship between DBC file elements and corresponding code entities:

```mermaid
classDiagram
    class Parser {
        +tokenize(string)
        +grammar()
    }
    
    class DBC_File {
        VERSION
        NS_
        BS_
        BU_
        BO_
        CM_
        BA_DEF_
        VAL_
    }
    
    class InternalDatabase {
        +messages
        +nodes
        +buses
        +version
        +dbc
    }
    
    class Message {
        +frame_id
        +name
        +length
        +signals
        +comment
        +senders
        +cycle_time
        +is_extended_frame
    }
    
    class Signal {
        +name
        +start
        +length
        +byte_order
        +is_signed
        +scale
        +offset
        +minimum
        +maximum
        +unit
        +receivers
        +comment
    }
    
    class Node {
        +name
        +comment
    }
    
    class DbcSpecifics {
        +attributes
        +attribute_definitions
        +value_tables
    }
    
    DBC_File --> Parser: parsed by
    Parser --> InternalDatabase: creates
    InternalDatabase *-- Message: contains
    InternalDatabase *-- Node: contains
    Message *-- Signal: contains
    InternalDatabase *-- DbcSpecifics: contains
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:187-386]()
- [src/cantools/database/can/message.py:48-102]()

### Loading DBC Files

When loading a DBC file, cantools performs the following steps:

1. The file is tokenized and parsed using the `Parser` class
2. The parser constructs an internal representation of the DBC file
3. The parsed elements are converted into cantools objects (messages, signals, nodes, etc.)
4. Various post-processing steps handle special cases (like long names)

```mermaid
flowchart TD
    A["DBC File"] --> B["Tokenize"]
    B --> C["Parse Grammar"]
    C --> D["Create Messages"]
    C --> E["Create Signals"]
    C --> F["Create Nodes"]
    C --> G["Create Attributes"]
    D --> H["Internal Database"]
    E --> H
    F --> H
    G --> H
    
    subgraph "Parser Class"
        B
        C
    end
    
    subgraph "Object Construction"
        D
        E
        F
        G
    end
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:187-406]()
- [src/cantools/database/can/formats/dbc.py:1018-1344]()

### Dumping to DBC Format

The process of dumping a database to DBC format involves:

1. Converting the internal database representation to DBC format
2. Ensuring all required sections are included
3. Formatting the output according to DBC specifications
4. Writing the formatted output to a file or string

```mermaid
flowchart TD
    A["Internal Database"] --> B["Format Version"]
    A --> C["Format Nodes"]
    A --> D["Format Messages"]
    A --> E["Format Signals"]
    A --> F["Format Attributes"]
    A --> G["Format Comments"]
    B --> H["DBC Formatted Text"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["DBC File"]
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:456-1018]()

## Special Features and Handling

### Long Names

The DBC format has limitations on name lengths (32 characters maximum). Cantools implements a special conversion mechanism for handling names that exceed this limit:

1. Names that are exactly 32 characters are used as-is
2. Longer names are truncated to 27 characters, and a unique 5-character suffix (underscore + 4 digit index) is added
3. The original long names are stored in special attributes (`SystemMessageLongSymbol`, `SystemSignalLongSymbol`, etc.)

This functionality is handled by the `LongNamesConverter` class.

```python
# Example of how long names are stored
# Original name: VeryLongSignalNameThatExceedsThirtyTwoChars
# Stored as: VeryLongSignalNameThatExceed_0000
# With attribute: BA_ "SystemSignalLongSymbol" SG_ ... "VeryLongSignalNameThatExceedsThirtyTwoChars"
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:409-431]()
- [src/cantools/database/can/formats/dbc.py:120-137]()

### Multiplexed Signals

The DBC format supports multiplexed signals, where the presence or interpretation of signals depends on the value of a multiplexer signal:

1. Multiplexer signals are marked with 'M' after the signal name
2. Multiplexed signals are marked with 'm<value>' indicating which multiplexer value enables them

For extended multiplexing (where signals depend on multiple multiplexer values or need complex conditions), cantools uses the `SG_MUL_VAL_` section:

```
SG_MUL_VAL_ <message_id> <signal_name> <multiplexer_signal_name> <multiplexer_value_ranges>;
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:969-1037]()
- [src/cantools/database/can/formats/dbc.py:485-495]()

## Attributes

The DBC format supports various types of attributes for customizing the behavior and properties of CAN elements:

### Standard Attributes

Cantools provides built-in support for common DBC attributes:

| Attribute | Type | Applied To | Description |
|-----------|------|------------|-------------|
| GenMsgCycleTime | INT | Messages | Message cycle time in milliseconds |
| GenSigStartValue | FLOAT | Signals | Initial value for the signal |
| VFrameFormat | ENUM | Messages | Frame format (standard, extended, CAN-FD) |
| CANFD_BRS | ENUM | Messages | Bit rate switching for CAN-FD |
| BusType | STRING | Network | Type of bus (CAN, CAN-FD, etc.) |
| SystemNodeLongSymbol | STRING | Nodes | Original long node name |
| SystemMessageLongSymbol | STRING | Messages | Original long message name |
| SystemSignalLongSymbol | STRING | Signals | Original long signal name |

Sources: 
- [src/cantools/database/can/formats/dbc.py:120-179]()
- [src/cantools/database/can/formats/dbc.py:622-674]()

### Custom Attributes

Cantools allows defining and using custom attributes through the attribute definition and assignment mechanisms:

```
# Definition
BA_DEF_ BO_ "CustomAttribute" INT 0 100;

# Default value
BA_DEF_DEF_ "CustomAttribute" 50;

# Assignment
BA_ "CustomAttribute" BO_ 123 75;
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:715-751]()

## Working with DBC Files in cantools

### Loading a DBC File

To load a DBC file using cantools:

```python
import cantools

# Load from a file
db = cantools.database.load_file('path/to/file.dbc')

# Or load from a string
dbc_string = """
VERSION ""
...
"""
db = cantools.database.load_string(dbc_string)
```

### Accessing DBC Elements

Once loaded, you can access messages, signals, and other elements:

```python
# Get a message by name
message = db.get_message_by_name('EngineSensors')

# Get a message by frame ID
message = db.get_message_by_frame_id(0x123)

# Access message properties
print(f"Message: {message.name}, ID: {message.frame_id}, Length: {message.length}")

# Access signals in a message
for signal in message.signals:
    print(f"Signal: {signal.name}, Start bit: {signal.start}, Length: {signal.length}")
```

### Dumping to DBC Format

To convert a database to DBC format:

```python
# Dump to a file
cantools.database.dump_file(db, 'output.dbc')

# Or dump to a string
dbc_string = cantools.database.dump_string(db)
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:1344-1464]()

## Common DBC Format Issues and Solutions

### Handling Multiplexed Signals

When working with multiplexed signals, ensure that:
1. The multiplexer signal is properly defined with the 'M' suffix
2. Multiplexed signals refer to the correct multiplexer signal and value
3. For complex multiplexing, check the extended multiplexing definitions

### Long Names

When names exceed 32 characters:
1. cantools will automatically handle the truncation and suffix addition
2. The original name is stored in special attributes
3. Be aware that other tools may not support these extended attributes

### Signal Bit Positioning

DBC files use a specific bit numbering scheme that can be confusing:
1. Bit position depends on the endianness (big_endian or little_endian)
2. The start bit represents the least significant bit in little_endian and the most significant bit in big_endian
3. Pay attention to the byte order indicator in the signal definition

Sources:
- [src/cantools/database/can/formats/dbc.py:754-807]()
- [src/cantools/database/can/message.py:724-733]()

## Summary

The DBC format is a powerful and widely used format for CAN network description. Cantools provides comprehensive support for parsing, manipulating, and generating DBC files through its `database.can.formats.dbc` module.

Key points to remember:
1. DBC files contain definitions for messages, signals, nodes, and attributes
2. cantools can load and parse DBC files into a database object
3. Special handling is provided for features like long names and multiplexed signals
4. The library supports both reading from and writing to DBC files

When working with DBC files in cantools, follow the documented API patterns and be aware of the format's limitations and conventions to ensure compatibility with other tools in the CAN ecosystem.

---

