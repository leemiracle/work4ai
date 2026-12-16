<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 5 Protocol Analysis · fetched 2026-11-16 -->

# Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/CompareFrameController.py](src/urh/controller/CompareFrameController.py)
- [src/urh/signalprocessing/Interval.py](src/urh/signalprocessing/Interval.py)
- [src/urh/signalprocessing/Message.py](src/urh/signalprocessing/Message.py)
- [src/urh/signalprocessing/ProtocolAnalyzer.py](src/urh/signalprocessing/ProtocolAnalyzer.py)
- [tests/data/constant_bits.txt](tests/data/constant_bits.txt)

</details>



Protocol Analysis in the Universal Radio Hacker (URH) is the process of examining and interpreting wireless protocol data. This page describes the core components, workflow, and features of URH's protocol analysis system. For information about signal processing before protocol analysis, see [Signal Processing](#4). For details on encoding and decoding methods, see [Encoding/Decoding](#5.3).

## Core Components

The protocol analysis system consists of several key components that work together to help analyze wireless protocols.

```mermaid
classDiagram
    class ProtocolAnalyzer {
        +messages: List[Message]
        +message_types: List[MessageType]
        +decoder: Encoding
        +signal: Signal
        +get_protocol_from_signal()
        +align_messages()
        +convert_range()
        +auto_assign_labels()
    }
    
    class Message {
        +plain_bits: array
        +pause: int
        +decoder: Encoding
        +message_type: MessageType
        +participant: Participant
        +decoded_bits()
        +plain_hex_str()
        +decoded_hex_str()
        +plain_ascii_str()
        +decoded_ascii_str()
    }
    
    class MessageType {
        +name: str
        +assigned_by_ruleset: bool
        +ruleset: MessageTypeRuleset
        +labels: List[ProtocolLabel]
    }
    
    class ProtocolLabel {
        +start: int
        +end: int
        +name: str
        +color_index: int
        +apply_decoding: bool
        +field_type: FieldType
    }
    
    class CompareFrameController {
        +proto_analyzer: ProtocolAnalyzer
        +protocol_model: ProtocolTableModel
        +message_type_table_model: MessageTypeTableModel
        +label_value_model: LabelValueTableModel
        +add_protocol_label()
        +add_message_type()
        +set_decoding()
    }
    
    ProtocolAnalyzer "1" *-- "many" Message: contains
    Message "many" --* "1" MessageType: has type
    MessageType "1" *-- "many" ProtocolLabel: contains
    CompareFrameController --> ProtocolAnalyzer: manages
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-898](), [src/urh/signalprocessing/Message.py:17-658](), [src/urh/controller/CompareFrameController.py:55-193]()

### ProtocolAnalyzer

The `ProtocolAnalyzer` class is the central component of protocol analysis in URH. It manages a collection of messages extracted from a signal and provides functions for protocol manipulation and analysis.

Key responsibilities:
- Converting raw signal data into protocol messages
- Managing message types
- Aligning messages based on patterns
- Exporting protocols to various formats
- Supporting automatic analysis

```python
# Core functionality of ProtocolAnalyzer
class ProtocolAnalyzer:
    def __init__(self, signal: Signal or None, filename=None):
        self.messages = []  # type: list[Message]
        self.signal = signal
        self.message_types = [MessageType("Default")]
        # ...
        
    def get_protocol_from_signal(self):
        # Extracts messages from signal data
        # ...
        
    def align_messages(self, pattern: str, view_type: int, use_decoded=True):
        # Aligns messages based on a common pattern
        # ...
        
    def auto_assign_labels(self):
        # Automatically assigns labels based on pattern recognition
        # ...
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-65](), [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/signalprocessing/ProtocolAnalyzer.py:579-598](), [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840]()

### Message

The `Message` class represents a single line of a protocol (a discrete communication unit). It stores the binary content, pause information, and provides methods to interpret the data in different formats.

Key features:
- Stores raw bits and metadata
- Provides multiple views (binary, hex, ASCII)
- Supports decoding and encoding operations
- Manages message-specific labels
- Handles conversion between different views

```python
class Message:
    def __init__(self, plain_bits, pause: int, message_type: MessageType, ...):
        self.__plain_bits = array.array("B", plain_bits)
        self.pause = pause
        self.message_type = message_type
        self.__decoder = decoder if decoder else Encoding(["Non Return To Zero (NRZ)"])
        # ...
        
    @property
    def decoded_bits(self):
        # Returns the decoded version of the message
        # ...
        
    @property
    def plain_hex_str(self):
        # Returns hexadecimal representation
        # ...
        
    @property
    def decoded_ascii_str(self):
        # Returns ASCII representation of decoded bits
        # ...
```

Sources: [src/urh/signalprocessing/Message.py:17-66](), [src/urh/signalprocessing/Message.py:115-131](), [src/urh/signalprocessing/Message.py:259-350]()

### Protocol Labels

Protocol labels allow users to mark and categorize specific portions of messages. A label defines a range within a message and assigns meaning to it.

Key aspects:
- Define name, color, and field type
- Specify start and end positions in bits
- Can be applied across multiple messages
- Support special handling during decoding
- Used to visualize protocol structure

## Protocol Analysis Workflow

The following diagram illustrates the typical workflow for protocol analysis in URH:

```mermaid
flowchart TD
    subgraph "Signal Acquisition"
        A["Raw Signal"] --> B["Demodulated Signal"]
        B --> C["Bits with Pauses"]
    end
    
    subgraph "Protocol Extraction"
        C --> D["ProtocolAnalyzer.get_protocol_from_signal()"]
        D --> E["Messages Collection"]
    end
    
    subgraph "Protocol Analysis"
        E --> F["Message Viewing"]
        E --> G["Message Decoding"]
        E --> H["Field Labeling"]
        E --> I["Message Type Assignment"]
        
        F --> J["Binary/Hex/ASCII Views"]
        G --> K["Apply Encoding Schemes"]
        H --> L["Create Protocol Labels"]
        I --> M["Create Message Types"]
        
        L --> N["Label Analysis"]
        M --> O["Type-based Analysis"]
    end
    
    subgraph "Advanced Analysis"
        N --> P["Automatic Field Detection"]
        O --> Q["Protocol Structure Inference"]
        E --> R["Message Alignment"]
    end
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/controller/CompareFrameController.py:695-772]()

### Signal to Protocol Conversion

The process of converting a signal to a protocol involves:

1. Extracting pulses from the demodulated signal
2. Converting pulses to bits based on the modulation scheme
3. Identifying message boundaries based on pauses
4. Creating Message objects with the extracted bits
5. Organizing messages into a cohesive protocol

This is primarily handled by `ProtocolAnalyzer.get_protocol_from_signal()`.

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/signalprocessing/ProtocolAnalyzer.py:290-322](), [src/urh/signalprocessing/ProtocolAnalyzer.py:323-414]()

### Message Representation

Messages in URH can be viewed in multiple formats:

| View | Description | Example |
|------|-------------|---------|
| Binary | Raw bits | `1010101001100111` |
| Hexadecimal | Hex representation | `A9C7` |
| ASCII | Text representation | `©Ç` |

Messages can be viewed in their plain form or after decoding. The decoding process applies an encoding scheme (such as NRZ, Manchester, etc.) to interpret the bits.

Sources: [src/urh/signalprocessing/Message.py:316-350](), [src/urh/signalprocessing/ProtocolAnalyzer.py:161-220]()

### Protocol Labeling

```mermaid
flowchart TD
    A["Select Message Range"] --> B["Create Protocol Label"]
    B --> C["Assign Name & Type"]
    C --> D["Apply to Message Type"]
    
    subgraph "Add Label to Protocol"
        E["CompareFrameController.add_protocol_label()"]
        F["MessageType.add_protocol_label()"]
    end
    
    B --> E
    E --> F
    
    G["Message View"] --> H["Show Labeled Fields"]
    I["Label Value Table"] --> J["Analyze Field Values"]
    
    D --> G
    D --> I
```

Protocol labeling is a crucial part of protocol analysis in URH. It allows users to mark specific parts of messages to identify protocol fields like:

- Headers
- Addresses (source, destination)
- Commands/data
- Checksums/CRCs
- Synchronization sequences

Labels are stored in MessageTypes, allowing them to be applied to multiple messages with the same structure.

Sources: [src/urh/controller/CompareFrameController.py:619-659](), [src/urh/signalprocessing/Message.py:459-657]()

## UI Components

The Protocol Analysis UI is mainly handled by the `CompareFrameController` and consists of several key components:

```mermaid
classDiagram
    class CompareFrameController {
        +ui: Ui_TabAnalysis
        +proto_analyzer: ProtocolAnalyzer
        +protocol_model: ProtocolTableModel
        +message_type_table_model: MessageTypeTableModel
        +label_value_model: LabelValueTableModel
        +proto_tree_model: ProtocolTreeModel
    }
    
    class ProtocolTableModel {
        +protocol: ProtocolAnalyzer
        +display messages
        +handle selection
    }
    
    class MessageTypeTableModel {
        +message_types: List[MessageType]
        +display message types
    }
    
    class LabelValueTableModel {
        +protocol: ProtocolAnalyzer
        +display label values
    }
    
    class ProtocolTreeModel {
        +groups: List[ProtocolGroup]
        +display protocol hierarchy
    }
    
    CompareFrameController --> ProtocolTableModel: uses
    CompareFrameController --> MessageTypeTableModel: uses
    CompareFrameController --> LabelValueTableModel: uses
    CompareFrameController --> ProtocolTreeModel: uses
```

Sources: [src/urh/controller/CompareFrameController.py:55-193](), [src/urh/controller/CompareFrameController.py:297-428]()

### Protocol Table View

The central component is the Protocol Table View, which displays messages in a table format:
- Rows represent individual messages
- Columns represent bit positions
- Messages can be viewed in binary, hex, or ASCII
- Labels are highlighted with colors
- Messages can be filtered, searched, and aligned

### Message Type Management

Message types allow grouping similar messages together. The UI provides tools to:
- Create new message types
- Assign messages to message types
- Edit message type labels
- Configure automatic message type assignment rules

### Label Value Analysis

The Label Value Table displays the values of labeled fields across all messages:
- Shows field name, value, and occurrences
- Allows analyzing field distributions
- Helps identify patterns in the protocol
- Supports editing label properties

Sources: [src/urh/controller/CompareFrameController.py:136-158](), [src/urh/controller/CompareFrameController.py:815-857](), [src/urh/controller/CompareFrameController.py:661-673]()

## Advanced Features

### Message Alignment

The message alignment feature helps identify patterns across messages by aligning them based on a common sequence:

```python
def align_messages(self, pattern: str, view_type: int, use_decoded=True):
    # Convert pattern to bits based on view type
    if view_type == 0:
        bit_pattern = pattern
    elif view_type == 1:
        bit_pattern = "".join(map(str, urh_util.hex2bit(pattern)))
    elif view_type == 2:
        bit_pattern = "".join(map(str, urh_util.ascii2bit(pattern)))
    
    # Find pattern in each message
    indices = [msg.decoded_bits_str.find(bit_pattern) if use_decoded
               else msg.plain_bits_str.find(bit_pattern) for msg in self.messages]
    
    # Set alignment offset for each message
    max_index = max(indices)
    for i, msg in enumerate(self.messages):
        msg.alignment_offset = 0 if indices[i] == -1 else max_index - indices[i]
```

This feature makes it easier to:
- Compare similar messages
- Identify protocol fields
- Spot variations in messages
- Analyze protocol structure

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:579-598](), [src/urh/controller/CompareFrameController.py:935-970]()

### Automatic Analysis

URH includes automatic protocol analysis features to help identify:

1. **Field Types**: Analyzes patterns to identify field types (addresses, commands, etc.)
2. **Protocol Structure**: Infers the overall structure of the protocol
3. **Message Types**: Categorizes messages into types based on structural similarities

The automatic analysis is implemented through:
- Pattern recognition algorithms
- Statistical analysis of field values
- Comparison of message structures

```python
def auto_assign_labels(self):
    from urh.awre.FormatFinder import FormatFinder
    format_finder = FormatFinder(self.messages)
    format_finder.run(max_iterations=10)
    
    self.message_types[:] = format_finder.message_types
    for msg_type, indices in format_finder.existing_message_types.items():
        for i in indices:
            self.messages[i].message_type = msg_type
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840](), [src/urh/controller/CompareFrameController.py:373-388]()

### Import and Export

URH supports importing and exporting protocols in various formats:

| Format | Description |
|--------|-------------|
| URH Native (.proto) | XML-based format storing all protocol information |
| Binary (.bin) | Raw binary data |
| Plain text | Text representation of bits |
| PCAP/PCAPNG | Network capture format compatible with Wireshark |

This enables:
- Saving analysis work for later
- Sharing protocols with others
- Integration with other analysis tools
- Testing with actual devices

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:655-729](), [src/urh/signalprocessing/ProtocolAnalyzer.py:798-811]()

## Protocol Analysis in Practice

A typical protocol analysis workflow in URH involves:

1. **Signal Demodulation**: Convert RF signal to bits
2. **Protocol Interpretation**: Group bits into messages
3. **Pattern Identification**: Look for repeating sequences
4. **Field Labeling**: Mark important parts of the protocol
5. **Message Type Creation**: Group similar messages
6. **Decoding Application**: Apply appropriate decoding schemes
7. **Protocol Understanding**: Analyze the complete protocol structure

This process transforms raw radio signals into a structured, understandable protocol representation that can be used for further analysis, development, or documentation.

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-44](), [src/urh/controller/CompareFrameController.py:63-77]()

---

