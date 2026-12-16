<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 3 Message Encoding & Decoding · fetched 2026-11-16 -->

# Message Encoding & Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/can/c_source.py](src/cantools/database/can/c_source.py)
- [src/cantools/database/can/formats/dbc.py](src/cantools/database/can/formats/dbc.py)
- [src/cantools/database/can/message.py](src/cantools/database/can/message.py)
- [src/cantools/subparsers/plot.py](src/cantools/subparsers/plot.py)
- [src/cantools/tester.py](src/cantools/tester.py)
- [tests/files/dbc/issue_636_negative_scaling.dbc](tests/files/dbc/issue_636_negative_scaling.dbc)
- [tests/files/dbc/long_names.dbc](tests/files/dbc/long_names.dbc)
- [tests/test_database.py](tests/test_database.py)

</details>



## Introduction

This document explains how to encode and decode CAN messages using the CANtools library. Encoding converts signal values (like temperature, speed, etc.) into CAN frame data (bytes), while decoding performs the reverse operation, transforming CAN frame data back into meaningful signal values.

For information about working with CAN databases, see [Database Handling](#2), and for generating C code from database definitions, see [C Code Generation](#5).

## Core Concepts and Process Flow

The CANtools library provides a robust system for encoding and decoding CAN messages. The encoding and decoding process follows a specific flow to ensure correct data transformation between human-readable values and machine-readable CAN frames.

```mermaid
flowchart LR
    subgraph "Encoding Process"
        SV["Signal Values\n(Dictionary)"] --> |"encode_message()"| VAL["Signal\nValidation"]
        VAL --> CONV["Physical to\nRaw Conversion"]
        CONV --> PACK["Bit Packing"]
        PACK --> CAN["CAN Frame\n(Bytes)"]
    end

    subgraph "Decoding Process"
        CAN2["CAN Frame\n(Bytes)"] --> |"decode_message()"| UNPACK["Bit Unpacking"]
        UNPACK --> DCONV["Raw to Physical\nConversion"]
        DCONV --> SV2["Signal Values\n(Dictionary)"]
    end
```

Sources: [src/cantools/database/can/message.py:717-723](), [src/cantools/database/can/message.py:768-775]()

### Messages and Signals

A CAN message contains multiple signals. Each signal represents a piece of information (like speed or temperature) and has properties such as:

- Position (start bit)
- Length (number of bits)
- Byte order (little_endian/big_endian)
- Value type (signed/unsigned/float)
- Scaling (factor and offset)
- Range (minimum and maximum values)
- Unit
- Choices (enumerated values)

```mermaid
graph TD
    subgraph "Message Structure"
        M["Message"] --> FID["Frame ID"]
        M --> LEN["Length (bytes)"]
        M --> SIG1["Signal 1"]
        M --> SIG2["Signal 2"]
        M --> SIG3["Signal 3"]
        
        SIG1 --> POS1["Position"]
        SIG1 --> LEN1["Length (bits)"]
        SIG1 --> BO1["Byte Order"]
        SIG1 --> SC1["Scaling & Offset"]
        SIG1 --> R1["Range"]
        SIG1 --> CH1["Choices"]
    end
```

Sources: [src/cantools/database/can/message.py:48-140]()

### Signal Value Types

CANtools handles two types of signal values:

1. **Physical values**: Human-readable values with units (e.g., 73.4 mph, 22.5°C)
2. **Raw values**: Integer values as they appear in the CAN frame

The conversion between physical and raw values uses the signal's scaling factor and offset:

- Physical = Raw × Scale + Offset
- Raw = (Physical - Offset) ÷ Scale

Sources: [src/cantools/database/can/message.py:768-775](), [src/cantools/database/can/message.py:717-723]()

## Message Types

CANtools supports three types of CAN messages:

### Regular Messages

Regular messages have a fixed set of signals at fixed positions.

```mermaid
graph LR
    subgraph "Regular Message"
        B1["Byte 0"] --- S1["Signal 1"]
        B2["Byte 1"] --- S1
        B2 --- S2["Signal 2"]
        B3["Byte 2"] --- S2
        B3 --- S3["Signal 3"]
        B4["Byte 3"] --- S3
    end
```

Sources: [src/cantools/database/can/message.py:768-775]()

### Multiplexed Messages

Multiplexed messages contain a multiplexer signal (also called selector) that determines which other signals are present in the message. This allows a single message ID to carry different sets of information based on the multiplexer value.

```mermaid
graph TD
    subgraph "Multiplexed Message"
        MUX["Multiplexer Signal"] --> |"Value = 0"| MS0["Signal Set 0"]
        MUX --> |"Value = 1"| MS1["Signal Set 1"]
        MUX --> |"Value = 2"| MS2["Signal Set 2"]
        
        MS0 --- S01["Signal A"]
        MS0 --- S02["Signal B"]
        
        MS1 --- S11["Signal C"]
        MS1 --- S12["Signal D"]
        
        MS2 --- S21["Signal E"]
        MS2 --- S22["Signal F"]
    end
```

Sources: [src/cantools/database/can/message.py:142-202](), [tests/test_database.py:682-687]()

### Container Messages

Container messages can contain other messages. They have a header that identifies the contained message.

```mermaid
graph TD
    subgraph "Container Message"
        H["Header"] --> |"Header ID 1"| CM1["Contained Message 1"]
        H --> |"Header ID 2"| CM2["Contained Message 2"]
        
        CM1 --> S11["Signal A"]
        CM1 --> S12["Signal B"]
        
        CM2 --> S21["Signal C"]
        CM2 --> S22["Signal D"]
    end
```

Sources: [src/cantools/database/can/message.py:229-252](), [src/cantools/database/can/message.py:570-613]()

## Using the API for Message Encoding & Decoding

### Basic Encoding and Decoding

To encode a message, you need to provide a dictionary of signal values:

```python
# Encode a message
encoded_data = db.encode_message('MessageName', {'SignalA': 123, 'SignalB': 45.6})

# Decode a message
decoded_signals = db.decode_message('MessageName', encoded_data)
```

You can also use the message's frame ID instead of its name:

```python
# Encode using frame ID
encoded_data = db.encode_message(0x123, {'SignalA': 123, 'SignalB': 45.6})

# Decode using frame ID
decoded_signals = db.decode_message(0x123, encoded_data)
```

Sources: [tests/test_database.py:347-351](), [tests/test_database.py:387-391]()

### Encoding Options

The encoding process supports several options:

| Option | Default | Description |
|--------|---------|-------------|
| `scaling` | `True` | Enable/disable signal scaling |
| `padding` | `False` | Enable/disable padding unused bits |
| `strict` | `True` | Enable/disable strict validation of signal values |

```python
# Encode without scaling
encoded_data = db.encode_message('MessageName', {'SignalA': 123}, scaling=False)

# Encode with padding
encoded_data = db.encode_message('MessageName', {'SignalA': 123}, padding=True)

# Encode without strict validation
encoded_data = db.encode_message('MessageName', {'SignalA': 123}, strict=False)
```

Sources: [src/cantools/database/can/message.py:717-723](), [tests/test_database.py:773-782]()

### Decoding Options

Similar options are available for decoding:

| Option | Default | Description |
|--------|---------|-------------|
| `scaling` | `True` | Enable/disable signal scaling |
| `decode_choices` | `True` | Enable/disable decoding of enumerated values |
| `allow_truncated` | `False` | Enable/disable decoding of truncated messages |

```python
# Decode without scaling
decoded_signals = db.decode_message('MessageName', encoded_data, scaling=False)

# Decode without decoding choices
decoded_signals = db.decode_message('MessageName', encoded_data, decode_choices=False)

# Decode truncated message
decoded_signals = db.decode_message('MessageName', encoded_data, allow_truncated=True)
```

Sources: [tests/test_database.py:728-731](), [tests/test_database.py:672-672](), [tests/test_database.py:698-700]()

## Encoding Process in Detail

The encoding process consists of several steps:

1. **Validation**: Ensure that all required signals are present and their values are within allowed ranges.
2. **Conversion**: Convert physical values to raw values using the signal's scaling factor and offset.
3. **Packing**: Pack the raw values into a byte array according to each signal's position and length.

### Signal Validation

Before encoding, CANtools validates that:

- All required signals are present
- Signal values are within their allowed ranges
- No unknown signals are provided (in strict mode)

```mermaid
flowchart TD
    START["Start Validation"] --> GATHER["Gather Required Signals"]
    GATHER --> CHECK["Check All Signals Present"]
    CHECK --> |"Missing Signals"| ERROR1["Raise EncodeError"]
    CHECK --> |"All Present"| RANGE["Check Signal Ranges"]
    RANGE --> |"Out of Range"| ERROR2["Raise EncodeError"]
    RANGE --> |"In Range"| STRICT["Check for Unknown Signals\n(If strict mode)"]
    STRICT --> |"Unknown Signals"| ERROR3["Raise EncodeError"]
    STRICT --> |"No Unknown Signals"| VALID["Signals Valid"]
```

Sources: [src/cantools/database/can/message.py:614-663](), [tests/test_database.py:790-855]()

### Signal Packing

CANtools packs signals into bytes according to their position, length, and byte order:

```mermaid
flowchart TD
    START["Start Packing"] --> INIT["Initialize Byte Array"]
    INIT --> LOOP["For Each Signal"]
    LOOP --> ORDER{"Byte Order?"}
    ORDER --> |"Big Endian"| BE["Pack MSB First"]
    ORDER --> |"Little Endian"| LE["Pack LSB First"]
    BE --> NEXT["Next Signal"]
    LE --> NEXT
    NEXT --> |"More Signals"| LOOP
    NEXT --> |"All Signals Processed"| DONE["Return Packed Data"]
```

Sources: [src/cantools/database/can/message.py:717-723](), [tests/test_database.py:474-513]()

## Decoding Process in Detail

The decoding process reverses the encoding steps:

1. **Unpacking**: Extract raw values from the byte array according to each signal's position and length.
2. **Conversion**: Convert raw values to physical values using the signal's scaling factor and offset.
3. **Choice Decoding**: Convert numeric values to their corresponding enumerated values (if applicable).

### Bit Unpacking

CANtools unpacks signals from bytes according to their position, length, and byte order:

```mermaid
flowchart TD
    START["Start Unpacking"] --> CHECK["Check Message Length"]
    CHECK --> |"Too Short"| ERROR["Raise DecodeError"]
    CHECK --> |"Sufficient Length"| LOOP["For Each Signal"]
    LOOP --> MUX{"Is Multiplexed?"}
    MUX --> |"Yes"| MUXVAL["Check Multiplexer Value"]
    MUX --> |"No"| UNPACK["Unpack Signal"]
    MUXVAL --> |"Signal Applicable"| UNPACK
    MUXVAL --> |"Signal Not Applicable"| SKIP["Skip Signal"]
    UNPACK --> NEXT["Next Signal"]
    SKIP --> NEXT
    NEXT --> |"More Signals"| LOOP
    NEXT --> |"All Signals Processed"| DONE["Return Unpacked Data"]
```

Sources: [src/cantools/database/can/message.py:768-775](), [tests/test_database.py:659-681]()

## Handling Special Cases

### Multiplexed Messages

For multiplexed messages, CANtools:

1. Identifies the multiplexer signal
2. Determines which other signals to encode/decode based on the multiplexer value
3. Handles nested multiplexer signals

```python
# Encoding a multiplexed message
encoded_data = db.encode_message('MultiplexedMessage', {
    'Multiplexor': 2,  # This is the multiplexer signal value
    'SignalA': 123,    # This signal appears when Multiplexor = 2
    'SignalB': 45.6    # This signal appears when Multiplexor = 2
})
```

Sources: [src/cantools/database/can/message.py:724-734](), [tests/test_database.py:674-687]()

### Container Messages

For container messages, CANtools:

1. Identifies the header information
2. Encodes/decodes the contained message based on the header ID

```python
# Encoding a container message
encoded_data = db.encode_message('ContainerMessage', [
    ('ContainedMessage1', {'SignalA': 123, 'SignalB': 45.6}),
    ('ContainedMessage2', {'SignalC': 789, 'SignalD': 12.3})
])
```

Sources: [src/cantools/database/can/message.py:664-687](), [src/cantools/database/can/message.py:570-613]()

## Error Handling

CANtools provides specific error types for encoding and decoding:

- **EncodeError**: Raised when there's an error during encoding (missing signals, invalid values)
- **DecodeError**: Raised when there's an error during decoding (invalid message length, invalid message data)

```python
try:
    encoded_data = db.encode_message('MessageName', {'SignalA': 123})
except cantools.database.EncodeError as e:
    print(f"Encoding error: {e}")

try:
    decoded_signals = db.decode_message('MessageName', encoded_data)
except cantools.database.DecodeError as e:
    print(f"Decoding error: {e}")
```

Sources: [tests/test_database.py:604-606](), [tests/test_database.py:667-668]()

## Using Encoding and Decoding in the Tester Module

The CANtools tester module uses message encoding and decoding to test CAN communication:

```mermaid
flowchart LR
    subgraph "Tester Module"
        SEND["send()"] --> ENCODE["encode_message()"]
        ENCODE --> BUS["CAN Bus"]
        BUS --> DECODE["decode_message()"]
        DECODE --> EXPECT["expect()"]
    end
```

The tester allows you to:

1. Send CAN messages with specific signal values
2. Expect and verify received CAN messages with specific signal values

```python
# Create a tester
tester = cantools.tester.Tester('DeviceName', database, can_bus)

# Send a message with specific signal values
tester.send('MessageName', {'SignalA': 123, 'SignalB': 45.6})

# Expect a message with specific signal values
received = tester.expect('ResponseMessage', {'StatusSignal': 1}, timeout=1.0)
```

Sources: [src/cantools/tester.py:446-454](), [src/cantools/tester.py:456-494]()

## Performance Considerations

When working with message encoding and decoding, keep these performance considerations in mind:

1. **Message Caching**: CANtools caches messages to improve performance for repeated encoding/decoding operations.

2. **Scaling Impact**: Disabling scaling (`scaling=False`) can improve performance if raw values are acceptable.

3. **Strict Mode**: Disabling strict mode (`strict=False`) can improve performance if you're confident in the validity of your signal values.

Sources: [tests/test_database.py:773-782](), [tests/test_database.py:861-866]()

## Conclusion

This document has covered the fundamentals of message encoding and decoding in CANtools. For specific use cases, refer to the relevant sections in this document or explore the other related pages in the wiki.

For more details on working with specific message types, see [Regular Messages](#3.1), [Multiplexed Messages](#3.2), and [Container Messages](#3.3).

---

