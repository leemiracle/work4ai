<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 2 Database Handling · fetched 2026-11-16 -->

# Database Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/autosar/secoc.py](src/cantools/autosar/secoc.py)
- [src/cantools/database/can/database.py](src/cantools/database/can/database.py)
- [src/cantools/database/can/formats/arxml/system_loader.py](src/cantools/database/can/formats/arxml/system_loader.py)
- [tests/test_database.py](tests/test_database.py)

</details>



## Purpose and Scope

This document provides an overview of the database functionality in cantools, covering how to load, manipulate, and store CAN databases in various formats. It explains the internal representation of CAN databases and the operations available for working with them, such as accessing messages and signals, encoding/decoding CAN frames, and converting between database formats.

For information about specific database formats, see [Database Formats](#2.1). For details on working with messages and signals, see [Working with Messages & Signals](#2.3).

## Database Class Overview

The central component of the database handling system is the `Database` class, which represents a complete CAN network specification. This class maintains collections of messages, signals, nodes, and buses, along with methods for loading, manipulating, and exporting databases.

```mermaid
classDiagram
    class Database {
        -_messages: List[Message]
        -_nodes: List[Node]
        -_buses: List[Bus]
        -_name_to_message: Dict[str, Message]
        -_frame_id_to_message: Dict[int, Message]
        -_version: str
        -_dbc: DbcSpecifics
        -_autosar: AutosarDatabaseSpecifics
        -_frame_id_mask: int
        +messages: List[Message]
        +nodes: List[Node]
        +buses: List[Bus]
        +version: str
        +add_dbc_file(filename)
        +add_kcd_file(filename)
        +add_sym_file(filename)
        +add_arxml_file(filename)
        +as_dbc_string(): str
        +as_kcd_string(): str
        +as_sym_string(): str
        +get_message_by_name(name): Message
        +get_message_by_frame_id(frame_id): Message
        +encode_message(frame_id_or_name, data): bytes
        +decode_message(frame_id_or_name, data): dict
        +refresh()
    }
```

Sources: [src/cantools/database/can/database.py:30-629]()

## Loading Databases

The `Database` class provides various methods for loading CAN databases from different sources and formats. The library supports multiple file formats including DBC, KCD, SYM, ARXML, and CDD.

```mermaid
graph TD
    User[User] --> Factory["Factory Functions<br>(load_file, load_string, load)"]
    User --> Direct["Direct Methods<br>(add_*_file, add_*, add_*_string)"]
    
    Factory --> FormatDetect["Format Detection"]
    FormatDetect --> Parser["Appropriate Parser"]
    Direct --> Parser
    
    Parser --> DB["Database Object"]
    
    subgraph "Supported Formats"
        DBC["DBC Format"]
        KCD["KCD Format"]
        SYM["SYM Format"]
        ARXML["ARXML Format"]
        CDD["CDD Format (Diagnostics)"]
    end
    
    Parser --> DBC
    Parser --> KCD
    Parser --> SYM
    Parser --> ARXML
    Parser --> CDD
```

### Loading Methods

There are two primary approaches to loading databases:

1. **Factory Functions** (from the `cantools.database` module):
   - `load_file(filename)`: Load a database from a file
   - `load_string(string)`: Load a database from a string
   - `load(fp)`: Load a database from a file-like object

2. **Direct Loading Methods** (on a `Database` instance):
   - DBC format: `add_dbc_file()`, `add_dbc()`, `add_dbc_string()`
   - KCD format: `add_kcd_file()`, `add_kcd()`, `add_kcd_string()`
   - SYM format: `add_sym_file()`, `add_sym()`, `add_sym_string()`
   - ARXML format: `add_arxml_file()`, `add_arxml()`, `add_arxml_string()`

### Loading Example

```python
import cantools

# Load a database from a file with automatic format detection
db = cantools.database.load_file('example.dbc')

# Or create an empty database and add files
db = cantools.database.Database()
db.add_dbc_file('example1.dbc')
db.add_kcd_file('example2.kcd')

# Load from a string
with open('example.dbc', 'r') as f:
    dbc_string = f.read()
db = cantools.database.load_string(dbc_string)
```

Sources: [src/cantools/database/can/database.py:232-386]()

## Database Structure

A CAN database in cantools consists of four main components: messages, signals, nodes, and buses.

```mermaid
graph TD
    DB["Database"] --> Messages["Messages Collection"]
    DB --> Nodes["Nodes Collection"]
    DB --> Buses["Buses Collection"]
    
    Messages --> Msg1["Message: id=0x123, name='Msg1'"]
    Messages --> Msg2["Message: id=0x456, name='Msg2'"]
    
    Msg1 --> Sig1["Signal: 'Speed'"]
    Msg1 --> Sig2["Signal: 'Temperature'"]
    Msg2 --> Sig3["Signal: 'Status'"]
    
    Nodes --> Node1["Node: 'ECU1'"]
    Nodes --> Node2["Node: 'ECU2'"]
    
    Buses --> Bus1["Bus: 'CAN1'"]
    
    Node1 -->|"sender"| Msg1
    Node2 -->|"sender"| Msg2
    Sig1 -->|"receiver"| Node2
    
    Msg1 -->|"on bus"| Bus1
    Msg2 -->|"on bus"| Bus1
```

### Messages

Messages represent CAN frames and contain:
- A unique name
- A frame ID (arbitration ID)
- A list of signals that define the data within the frame
- Length in bytes
- A list of sender nodes
- Optional properties like cycle time, send type, etc.

### Signals

Signals represent individual pieces of data within a message and contain:
- Name
- Start bit position
- Length in bits
- Byte order (little_endian or big_endian)
- Sign information (is_signed)
- Scaling parameters (scale and offset)
- Physical value range (minimum and maximum)
- Optional unit, comment, and other properties

### Nodes

Nodes represent Electronic Control Units (ECUs) on the CAN network and contain:
- Name
- Optional comment and other properties

### Buses

Buses represent physical CAN buses and contain:
- Name
- Optional comment
- Optional properties like baudrate

Sources: [src/cantools/database/can/database.py:76-102]()

## Database Operations

The `Database` class provides various operations for working with CAN databases.

### Accessing Database Elements

```python
# Access all messages, nodes, and buses
all_messages = db.messages
all_nodes = db.nodes
all_buses = db.buses

# Find a message by name
message = db.get_message_by_name('EngineStatus')

# Find a message by frame ID
message = db.get_message_by_frame_id(0x123)

# Find a node by name
node = db.get_node_by_name('ECU1')

# Find a bus by name
bus = db.get_bus_by_name('CAN1')
```

Sources: [src/cantools/database/can/database.py:466-500]()

### Encoding and Decoding Messages

One of the primary functions of the database handling system is to encode and decode CAN messages.

```mermaid
graph LR
    subgraph "Encoding Process"
        Data["Signal Values Dictionary"] --> Encode["encode_message()"]
        Encode --> RawData["Raw Message Bytes"]
    end
    
    subgraph "Decoding Process"
        RawData2["Raw Message Bytes"] --> Decode["decode_message()"]
        Decode --> DecodedData["Decoded Signal Values"]
    end
```

#### Encoding Example

```python
# Encode a message by name
signal_values = {
    'Speed': 100.0,
    'Temperature': 25.5
}
encoded_data = db.encode_message('EngineStatus', signal_values)

# Encode a message by frame ID
encoded_data = db.encode_message(0x123, signal_values)
```

#### Decoding Example

```python
# Decode a message by name
decoded_signals = db.decode_message('EngineStatus', encoded_data)

# Decode a message by frame ID
decoded_signals = db.decode_message(0x123, encoded_data)
print(decoded_signals)  # {'Speed': 100.0, 'Temperature': 25.5}
```

Sources: [src/cantools/database/can/database.py:502-593]()

### Dumping Databases

The database can be exported to different formats:

```python
# Export to DBC format
dbc_string = db.as_dbc_string()
with open('output.dbc', 'w') as f:
    f.write(dbc_string)

# Export to KCD format
kcd_string = db.as_kcd_string()

# Export to SYM format
sym_string = db.as_sym_string()
```

Sources: [src/cantools/database/can/database.py:412-464]()

## Advanced Features

### Multiplexed Messages

Multiplexed messages use a special multiplexer signal to indicate how to interpret the other signals in the message. This allows different sets of signals to share the same message ID, providing more efficient use of the CAN bandwidth.

```mermaid
graph TD
    Msg["Multiplexed Message"] --> MuxSig["Multiplexer Signal (Selector)"]
    Msg --> Signals["Other Signals"]
    
    MuxSig -->|"Value=0"| Group1["Signal Group 1"]
    MuxSig -->|"Value=1"| Group2["Signal Group 2"]
    MuxSig -->|"Value=2"| Group3["Signal Group 3"]
    
    Group1 --> Sig1A["Signal A (when mux=0)"]
    Group1 --> Sig1B["Signal B (when mux=0)"]
    
    Group2 --> Sig2A["Signal C (when mux=1)"]
    Group2 --> Sig2B["Signal D (when mux=1)"]
    
    Group3 --> Sig3A["Signal E (when mux=2)"]
    Group3 --> Sig3B["Signal F (when mux=2)"]
```

When encoding or decoding a multiplexed message, the library automatically handles the multiplexer logic based on the provided or extracted multiplexer value.

Sources: [tests/test_database.py:1017-1065]()

### Container Messages

Container messages can hold multiple other messages, with a header that identifies the contained message. This is particularly useful in AUTOSAR systems where different types of data need to be sent with the same frame ID.

```mermaid
graph TD
    Container["Container Message"] --> Header["Container Header (identifies content)"]
    Container --> Payload["Payload (contains the actual message)"]
    
    Header -->|"ID=1"| Msg1["Contained Message 1"]
    Header -->|"ID=2"| Msg2["Contained Message 2"]
    Header -->|"ID=3"| Msg3["Contained Message 3"]
```

Container messages require special handling when encoding and decoding:

```python
# Encoding a container message requires a list of tuples
contained_messages = [
    ('message1', {'signal1': 5.2, 'signal2': 3.14})
]
encoded_data = db.encode_message('ContainerMsg', contained_messages)

# Decoding requires decode_containers=True
decoded_containers = db.decode_message('ContainerMsg', encoded_data, decode_containers=True)
```

Sources: [tests/test_database.py:1067-1168]()

### Security Features

The library supports various security features for CAN communication:

#### Secure OnBoard Communication (SecOC)

SecOC provides message authentication to protect against unauthorized message injection. It works by adding an authenticator to messages calculated from the message content and a freshness value.

```mermaid
graph LR
    Message["Original Message"] --> SecuredMsg["Secured Message"]
    
    SecuredMsg --> Payload["Payload"]
    SecuredMsg --> Freshness["Truncated Freshness Value"]
    SecuredMsg --> Auth["Truncated Authenticator"]
    
    Payload -->|"Input to"| AuthCalc["Authenticator Calculation"]
    Freshness -->|"Input to"| AuthCalc
    DataID["Data ID"] -->|"Input to"| AuthCalc
    
    AuthCalc --> Auth
```

Sources: [src/cantools/autosar/secoc.py:20-103]()

#### End-to-End Protection

End-to-End protection adds checksums or CRCs to detect data corruption during transmission.

## Database Caching

The Database class supports internal caching to improve performance when accessing messages and other elements. When the database is modified, the `refresh()` method must be called to update the internal lookup tables used for encoding and decoding.

```python
# After modifying a message or signal
message.signals.append(new_signal)
db.refresh()  # Update internal lookup tables
```

Sources: [src/cantools/database/can/database.py:595-610]()

## Implementation Details

The Database class in cantools internally maintains several data structures:
- Lists of messages, nodes, and buses
- Dictionaries for efficient lookup of messages by name and frame ID
- Format-specific metadata (DBC and AUTOSAR specifics)

When a database is loaded, the library parses the input format, creates the appropriate objects, and builds the internal lookup tables. When encoding or decoding messages, it uses these lookup tables to quickly find the correct message definition.

Sources: [src/cantools/database/can/database.py:47-74]()

---

