<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 5 DBC File Handling · fetched 2026-11-16 -->

# DBC File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbc/dbc_classes.cpp](dbc/dbc_classes.cpp)
- [dbc/dbc_classes.h](dbc/dbc_classes.h)
- [dbc/dbchandler.cpp](dbc/dbchandler.cpp)
- [dbc/dbchandler.h](dbc/dbchandler.h)
- [dbc/dbcloadsavewindow.cpp](dbc/dbcloadsavewindow.cpp)
- [dbc/dbcloadsavewindow.h](dbc/dbcloadsavewindow.h)
- [dbc/dbcmaineditor.cpp](dbc/dbcmaineditor.cpp)
- [dbc/dbcsignaleditor.cpp](dbc/dbcsignaleditor.cpp)
- [ui/dbcloadsavewindow.ui](ui/dbcloadsavewindow.ui)

</details>



## Overview

DBC (Database CAN) files are a standard format used to define the interpretation of CAN bus data. This page documents how SavvyCAN handles DBC files, including loading, saving, and using them to decode CAN messages. For information about editing DBC files through the user interface, see [DBC Editor UI](#5.2).

## DBC Architecture

The DBC handling system in SavvyCAN is built around several key components that work together to load, manage, and utilize CAN database files for decoding CAN messages.

```mermaid
classDiagram
    class DBCHandler {
        -static instance
        -loadedFiles: List~DBCFile~
        +getReference()
        +loadDBCFile()
        +saveDBCFile()
        +findMessage()
        +getFileCount()
    }
    
    class DBCFile {
        -fileName: QString
        -filePath: QString
        -assocBuses: int
        -isDirty: bool
        +dbc_nodes: List~DBC_NODE~
        +dbc_attributes: List~DBC_ATTRIBUTE~
        +messageHandler: DBCMessageHandler
        +loadFile()
        +saveFile()
        +findNodeByName()
    }
    
    class DBCMessageHandler {
        -messages: List~DBC_MESSAGE~
        -matchingCriteria: MatchingCriteria_t
        -filterLabelingEnabled: bool
        +findMsgByID()
        +addMessage()
        +removeMessage()
    }
    
    class DBCSignalHandler {
        -sigs: List~DBC_SIGNAL~
        +findSignalByName()
        +addSignal()
        +removeSignal()
    }
    
    class DBC_NODE {
        +name: QString
        +comment: QString
        +attributes: List~DBC_ATTRIBUTE_VALUE~
    }
    
    class DBC_MESSAGE {
        +ID: uint32_t
        +name: QString
        +len: unsigned int
        +sender: DBC_NODE*
        +sigHandler: DBCSignalHandler*
        +multiplexorSignal: DBC_SIGNAL*
    }
    
    class DBC_SIGNAL {
        +name: QString
        +startBit: int
        +signalSize: int
        +intelByteOrder: bool
        +valType: DBC_SIG_VAL_TYPE
        +factor: double
        +bias: double
        +isMultiplexor: bool
        +isMultiplexed: bool
        +processAsText()
        +processAsInt()
        +processAsDouble()
    }
    
    DBCHandler "1" o-- "*" DBCFile: manages
    DBCFile "1" -- "1" DBCMessageHandler: contains
    DBCFile "1" o-- "*" DBC_NODE: contains
    DBCMessageHandler "1" o-- "*" DBC_MESSAGE: contains
    DBC_MESSAGE "1" -- "1" DBCSignalHandler: contains
    DBCSignalHandler "1" o-- "*" DBC_SIGNAL: contains
    DBC_MESSAGE --> DBC_NODE: sender
    DBC_MESSAGE --> DBC_SIGNAL: multiplexorSignal
    DBC_SIGNAL --> DBC_SIGNAL: multiplexParent
```

**DBC Class Hierarchy**

Sources: [dbc/dbchandler.h:14-143](), [dbc/dbc_classes.h:10-175]()

The system is organized as follows:

1. **DBCHandler** - Singleton that manages all loaded DBC files
2. **DBCFile** - Represents a single DBC file with its content
3. **DBCMessageHandler** - Manages messages within a DBC file
4. **DBCSignalHandler** - Manages signals within a message
5. **Data classes** (DBC_NODE, DBC_MESSAGE, DBC_SIGNAL) - Represent the actual CAN entities

## DBC File Loading and Management

SavvyCAN provides a comprehensive interface for loading, managing, and saving DBC files through the DBCLoadSaveWindow.

```mermaid
sequenceDiagram
    participant User
    participant DW as "DBCLoadSaveWindow"
    participant DH as "DBCHandler"
    participant DF as "DBCFile"
    
    User->>DW: "Load DBC file"
    DW->>DH: loadDBCFile(filename)
    DH->>DF: new DBCFile()
    DH->>DF: loadFile(filename)
    DF-->>DF: Parse file content
    Note over DF: Parse nodes, messages, signals, attributes
    DF-->>DH: Return loaded file
    DH-->>DW: Return file reference
    DW->>DW: Update file list
    DW->>User: Display loaded file
    
    User->>DW: "Save DBC file"
    DW->>DH: saveDBCFile(index)
    DH->>DF: saveFile(filename)
    DF-->>DF: Format data to DBC syntax
    DF-->>DH: Return success/failure
    DH-->>DW: Return result
    DW->>User: Display result
```

**DBC File Loading Process**

Sources: [dbc/dbcloadsavewindow.cpp:155-222](), [dbc/dbchandler.cpp:909-1118]()

DBCHandler supports loading several types of files:
- Traditional DBC files (.dbc)
- Tesla JSON format (.json)
- CSV signal definitions (.csv)

When a file is loaded, it is parsed line by line, interpreting:
- Nodes (BU_ lines)
- Messages (BO_ lines)
- Signals (SG_ lines)
- Value tables (VAL_ lines)
- Attributes (BA_DEF_ lines)
- Comments (CM_ lines)

## DBC Components

### Nodes

Nodes represent ECUs (Electronic Control Units) on the CAN bus. Each node may send multiple messages.

```cpp
class DBC_NODE {
    QString name;         // Node identifier
    QString comment;      // Optional description
    QString sourceFileName; // Source DBC file
    QList<DBC_ATTRIBUTE_VALUE> attributes; // Node-specific attributes
    // Methods to find attributes
};
```

Sources: [dbc/dbc_classes.h:69-84]()

### Messages

Messages represent specific CAN IDs that can be transmitted on the bus.

```cpp
class DBC_MESSAGE {
    uint32_t ID;          // CAN ID
    bool extendedID;      // Standard (11-bit) or Extended (29-bit)
    QString name;         // Message name
    QString comment;      // Optional description
    unsigned int len;     // Data length (bytes)
    DBC_NODE *sender;     // Node that sends this message
    DBCSignalHandler *sigHandler; // Manages signals in this message
    DBC_SIGNAL* multiplexorSignal; // For multiplexed messages
    // Methods to find attributes, etc.
};
```

Sources: [dbc/dbc_classes.h:151-175]()

### Signals

Signals are individual data values within a message. They can be of different types and sizes.

```mermaid
graph TD
    subgraph "DBC Signal Structure"
        SigDef["Signal Definition"]
        SigDef --> Name["Name"]
        SigDef --> Position["Position (startBit, signalSize)"]
        SigDef --> ByteOrder["Byte Order (Intel/Motorola)"]
        SigDef --> DataType["Data Type
        (Unsigned/Signed Int, Float, String)"]
        SigDef --> Conversion["Conversion (factor, bias)"]
        SigDef --> Range["Range (min, max)"]
        SigDef --> Units["Units"]
        SigDef --> Multiplex["Multiplexing
        (if applicable)"]
        SigDef --> ValueTables["Value Tables
        (enumerated values)"]
    end
```

**Signal Structure**

Sources: [dbc/dbc_classes.h:89-147]()

Key signal attributes:
- **Name**: Unique identifier within the message
- **Position**: Start bit and signal size (in bits)
- **Byte Order**: Intel (little-endian) or Motorola (big-endian)
- **Data Type**: Unsigned/signed integers, single/double precision floats, or strings
- **Conversion**: Raw value is processed as `(raw_value * factor) + bias`
- **Range**: Minimum and maximum valid values
- **Multiplexing**: Signals can be multiplexed based on the value of a multiplexor signal

## Message Matching and Signal Decoding

When decoding CAN frames, SavvyCAN can use different matching criteria to find the appropriate DBC message:

```mermaid
flowchart TD
    Start["Receive CAN Frame"] --> Match{"Match Type?"}
    Match -->|"EXACT"| ExactMatch["Match Frame ID exactly"]
    Match -->|"J1939"| J1939Match["Match based on J1939 PGN
    (Parameter Group Number)"]
    Match -->|"GMLAN"| GMLANMatch["Match based on GMLAN
    Arbitration ID bits 14-26"]
    
    ExactMatch --> Found{"Message Found?"}
    J1939Match --> Found
    GMLANMatch --> Found
    
    Found -->|"Yes"| DecodeSignals["Decode Signals"]
    Found -->|"No"| End["Unknown Message"]
    
    DecodeSignals --> CheckMultiplex{"Is Multiplexed?"}
    CheckMultiplex -->|"No"| ProcessAll["Process All Signals"]
    CheckMultiplex -->|"Yes"| ReadMux["Read Multiplexor Value"]
    ReadMux --> SelectSigs["Select Matching Signals"]
    SelectSigs --> ProcessSelected["Process Selected Signals"]
    
    ProcessAll --> End2["Return Decoded Values"]
    ProcessSelected --> End2
```

**Message Matching and Signal Decoding Process**

Sources: [dbc/dbchandler.h:8-13](), [dbc/dbchandler.cpp:105-142]()

### Signal Processing

Signals are processed based on their data type:

1. **Integers**: Extract bits, apply byte order, convert to integer, apply factor and bias
2. **Floats**: Similar to integers, but with additional type conversion
3. **Strings**: Extract bytes directly from the message

For multiplexed signals, the multiplexor signal is processed first to determine which other signals should be processed.

Sources: [dbc/dbc_classes.cpp:226-423]()

## Signal Multiplexing

Multiplexing allows a single CAN message to contain different signals based on the value of a multiplexor signal.

```mermaid
graph TD
    subgraph "Multiplexed Message Structure"
        M["Message (e.g., ID: 0x100)"]
        M --> MS["Multiplexor Signal (e.g., Mode)"]
        M --> S1["Signals for Mode=1"]
        M --> S2["Signals for Mode=2"]
        M --> S3["Signals for Mode=3"]
        
        MS -->|"Value=1"| S1
        MS -->|"Value=2"| S2
        MS -->|"Value=3"| S3
    end
```

**Multiplexed Message Structure**

Sources: [dbc/dbc_classes.cpp:15-196]()

SavvyCAN supports three types of multiplexing:
1. **Regular Multiplexor**: A signal that determines which other signals are present
2. **Multiplexed Signal**: A signal only present when the multiplexor has specific values
3. **Extended Multiplexor**: A multiplexed signal that also acts as a multiplexor for other signals

Multiplexing can use simple values or ranges (e.g., "5-7" means the signal is present when the multiplexor value is 5, 6, or 7).

## DBC File Association with Buses

Each DBC file can be associated with a specific CAN bus:
- `-1`: All buses
- `0`: First bus
- `1`: Second bus
- etc.

This association determines which CAN frames will be decoded using that DBC file.

Sources: [dbc/dbchandler.cpp:405-417](), [dbc/dbcloadsavewindow.cpp:331-343]()

## Conclusion

The DBC handling system in SavvyCAN provides a comprehensive solution for loading, managing, and utilizing CAN database files to decode CAN messages. Through the class hierarchy of DBCHandler, DBCFile, and other related classes, the system parses and represents the complex data structures found in DBC files, making them available for message decoding and editing.

The system supports advanced features like different matching criteria (EXACT, J1939, GMLAN), signal multiplexing, and various data types, making it suitable for a wide range of automotive and industrial CAN networks.

---

