<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 5 C Code Generation · fetched 2026-11-16 -->

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/c_source/choices.h](tests/files/c_source/choices.h)
- [tests/files/c_source/floating_point.c](tests/files/c_source/floating_point.c)
- [tests/files/c_source/floating_point.h](tests/files/c_source/floating_point.h)
- [tests/files/c_source/motohawk.c](tests/files/c_source/motohawk.c)
- [tests/files/c_source/motohawk.h](tests/files/c_source/motohawk.h)
- [tests/files/c_source/no_signals.c](tests/files/c_source/no_signals.c)
- [tests/files/c_source/no_signals.h](tests/files/c_source/no_signals.h)
- [tests/files/c_source/padding_bit_order.c](tests/files/c_source/padding_bit_order.c)
- [tests/files/c_source/padding_bit_order.h](tests/files/c_source/padding_bit_order.h)
- [tests/files/c_source/vehicle.c](tests/files/c_source/vehicle.c)
- [tests/files/c_source/vehicle.h](tests/files/c_source/vehicle.h)
- [tests/test_command_line.py](tests/test_command_line.py)

</details>



## Overview

The C Code Generation system in CANtools translates CAN database definitions into C source code for embedded applications. This enables developers to encode, decode, pack, and unpack CAN messages directly in C, without relying on external libraries or runtime database parsing. The generated code provides a type-safe and memory-efficient interface for working with CAN bus communications.

This page covers the main aspects of the C code generation feature. For general information about working with CAN databases, see [Database Handling](#2).

Sources: [tests/files/c_source/motohawk.h:1-225](), [tests/files/c_source/vehicle.h:1-265]()

## Architecture

The following diagram shows how the C code generation system fits into the overall CANtools architecture:

```mermaid
graph TD
    subgraph "C Code Generation Process"
        DB["Database Object"] --> CodeGen["generate_c_source()"]
        Options["Generator Options"] --> CodeGen
        CodeGen --> HeaderFile[".h Header File"]
        CodeGen --> SourceFile[".c Source File"]
        CodeGen -->|Optional| FuzzerCode["Fuzzer Code"]
    end

    subgraph "Generated Code Structure"
        HeaderFile --> Constants["Constants<br>(Frame IDs, lengths)"]
        HeaderFile --> Types["Message Structs"]
        HeaderFile --> FunctionDecl["Function Declarations"]
        
        SourceFile --> HelperFunctions["Bit Manipulation Helpers"]
        SourceFile --> PackFunctions["Pack Functions"]
        SourceFile --> UnpackFunctions["Unpack Functions"]
        SourceFile --> InitFunctions["Initialization Functions"]
        SourceFile --> EncodeFunctions["Encode/Decode Functions"]
        SourceFile --> CheckFunctions["Range Checking Functions"]
    end

    subgraph "Usage in Application"
        AppCode["Application Code"] --> PackMsg["Pack Message"]
        AppCode --> UnpackMsg["Unpack Message"]
        PackMsg --> CANDriver["CAN Driver/Hardware"]
        CANDriver --> UnpackMsg
    end
```

Sources: [tests/files/c_source/motohawk.h:1-225](), [tests/files/c_source/motohawk.c:1-186]()

## Generated Code Structure

The C code generator creates two files for each database:

1. Header file (`.h`) - Contains declarations and constants
2. Source file (`.c`) - Contains implementation code

### Header File Structure

The header file includes:

1. **Frame constants** - IDs, lengths, and extended/standard format flags
2. **Signal choice enumerations** - Named constants for enumerated values
3. **Message structures** - C structs for each message with signal fields
4. **Function declarations** - For packing, unpacking, encoding, decoding, etc.

For example, a generated header will contain:

```mermaid
classDiagram
    class MessageStructure {
        +signal1 uint8_t
        +signal2 uint16_t
        +signal3 float
    }
    
    class FrameConstants {
        +MESSAGE_FRAME_ID uint32_t
        +MESSAGE_LENGTH uint8_t
        +MESSAGE_IS_EXTENDED uint8_t
    }
    
    class SignalChoices {
        +MESSAGE_SIGNAL_CHOICE1 uint8_t
        +MESSAGE_SIGNAL_CHOICE2 uint8_t
    }
    
    class Functions {
        +message_pack() int
        +message_unpack() int
        +message_init() int
        +message_signal1_encode() uint8_t
        +message_signal1_decode() double
        +message_signal1_is_in_range() bool
    }
```

Sources: [tests/files/c_source/motohawk.h:32-224](), [tests/files/c_source/vehicle.h:32-484]()

### Source File Structure

The source file provides implementations for all functions declared in the header:

1. **Helper functions** - For bit manipulation operations
2. **Pack functions** - Convert message structs to CAN frame data
3. **Unpack functions** - Convert CAN frame data to message structs
4. **Init functions** - Initialize message structs with default values
5. **Encode/decode functions** - Handle scaling and offset for signals
6. **Range checking functions** - Validate signal values are within specified ranges

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Pack as "Pack Function"
    participant Unpack as "Unpack Function"
    participant Encode as "Encode Function"
    participant Decode as "Decode Function"
    
    App->>Encode: Convert physical value to raw
    Encode-->>App: Return encoded value
    App->>Pack: Pack message struct to bytes
    Pack-->>App: Return packed CAN data
    
    App->>Unpack: Unpack raw CAN data
    Unpack-->>App: Return message struct
    App->>Decode: Convert raw value to physical
    Decode-->>App: Return decoded value
```

Sources: [tests/files/c_source/motohawk.c:32-186](), [tests/files/c_source/vehicle.c:32-299]()

## Function Types

The generated code includes several types of functions:

### Pack/Unpack Functions

These functions convert between C structs and raw CAN frame data:

- **Pack**: Takes a message struct and converts it to a byte array
- **Unpack**: Takes a byte array and populates a message struct

Pack/unpack functions handle:
- Bit-level operations
- Proper byte ordering
- Signed/unsigned conversions
- Handling of special values

### Encode/Decode Functions

These functions convert between physical values and raw signal values:

- **Encode**: Converts a physical value (typically `double`) to a raw integer
- **Decode**: Converts a raw integer to a physical value (typically `double`)

These functions handle:
- Scaling factors
- Offsets
- Type conversions

### Range Checking Functions

These functions validate that signal values are within their specified ranges:

- Checks min/max boundaries
- Returns boolean indicating validity

### Initialization Functions

These initialize message structs with default values:

- Sets all fields to zero or their specified default values

Sources: [tests/files/c_source/motohawk.h:98-217](), [tests/files/c_source/motohawk.c:84-185]()

## Data Types

The generated code supports various data types for signals:

| Data Type | C Type | Description |
|-----------|--------|-------------|
| Integer | `int8_t`, `uint8_t`, `int16_t`, etc. | Fixed-width integers of various sizes |
| Floating Point | `float`, `double` | Single or double precision floating point |
| Boolean | `uint8_t` (0/1) | Boolean values represented as 0 or 1 |
| Enumerated | Integer types | Named constants for specific values |

For floating point signals, the generator can use either:
- Floating point types directly (`float`, `double`)
- Fixed-point representation with integer types and scaling/offset

Sources: [tests/files/c_source/floating_point.h:79-107](), [tests/files/c_source/motohawk.h:78-99]()

## Customization Options

The C code generator supports several customization options:

| Option | Description |
|--------|-------------|
| `--bit-fields` | Generate bit fields for signals |
| `--node` | Generate code for signals received/sent by the specified node |
| `--database-name` | Set the database name |
| `--generate-fuzzer` | Generate fuzzer source code |
| `--use-float` | Use floating point types for signals with scaling/offset |
| `--no-floating-point-numbers` | Use integer types for all signals |

### Bit Fields Support

When the `--bit-fields` option is used, the generator will use C bit fields in structs for signals. This can make the code more compact and readable but may have performance implications on some platforms.

Without bit fields:
```c
struct message_t {
    uint8_t signal1;
    uint16_t signal2;
};
```

With bit fields:
```c
struct message_t {
    uint8_t signal1 : 1;
    uint16_t signal2 : 10;
};
```

Sources: [tests/files/c_source/padding_bit_order.h:101-129]()

## Memory Management

The generated code is designed to be efficient for embedded systems:

1. No dynamic memory allocation
2. Fixed buffer sizes based on CAN frame sizes
3. Stack-only memory usage
4. No external dependencies

This ensures the code can run on resource-constrained systems without memory management issues.

Sources: [tests/files/c_source/motohawk.c:84-131]()

## Error Handling

The generated functions return error codes to indicate success or failure:

- Success: Return value ≥ 0 (typically the number of bytes packed)
- Failure: Return value < 0 (typically -EINVAL for invalid arguments)

These error codes can be checked to ensure operations completed successfully.

Sources: [tests/files/c_source/motohawk.c:84-131](), [tests/files/c_source/motohawk.h:110-127]()

## Usage Example

The following example shows how to use the generated code in an application:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Gen as "Generated Code"
    participant CAN as "CAN Hardware"
    
    Note over App,Gen: Sending a message
    App->>App: Create message struct
    App->>Gen: Call encode functions for signals
    App->>Gen: Call pack function
    App->>CAN: Send packed data on CAN bus
    
    Note over App,Gen: Receiving a message
    CAN->>App: Receive CAN frame
    App->>Gen: Call unpack function
    App->>Gen: Call decode functions for signals
    App->>App: Process decoded data
```

### Sending a Message

1. Initialize a message struct
2. Set signal values (either raw or using encode functions)
3. Pack the message into a byte array
4. Send the byte array on the CAN bus

### Receiving a Message

1. Receive a CAN frame from the bus
2. Unpack the message into a struct
3. Process signal values (either directly or using decode functions)

Sources: [tests/files/c_source/motohawk.h:98-127](), [tests/files/c_source/motohawk.c:84-131]()

## Command-Line Interface

C code generation can be performed using the CANtools command-line interface:

```
cantools generate_c_source [options] database.dbc output_directory
```

For more information on the command-line usage, see [Generate C Source Command](#4.4).

Sources: [tests/test_command_line.py:1-50]()

## Performance Considerations

The generated code is optimized for:

1. **Speed**: Direct bit manipulation without runtime parsing
2. **Memory usage**: Minimal overhead, suitable for embedded systems
3. **Determinism**: No dynamic memory allocation or unpredictable behavior

These characteristics make the generated code suitable for real-time systems and safety-critical applications.

Sources: [tests/files/c_source/vehicle.c:36-146]()

## Limitations

The C code generator has some limitations to be aware of:

1. **Static nature**: Changes to the CAN database require regeneration of code
2. **No runtime database loading**: Unlike the Python API, the C code cannot load databases at runtime
3. **Limited error recovery**: Error handling is minimal compared to the Python API
4. **Platform dependencies**: Some features may depend on platform-specific implementations (e.g., endianness handling)

## Summary

The C code generation feature of CANtools provides a powerful way to work with CAN messages in C code. It generates type-safe, efficient code that can be used in embedded systems without additional dependencies.

The generated code includes comprehensive functionality for packing/unpacking CAN frames, encoding/decoding signal values, and validating data ranges.

For more details on specific aspects, refer to the subsections:
- [Generated Code Structure](#5.1)
- [Using Generated C Code](#5.2)
- [Bit Fields Support](#5.3)
- [Customization Options](#5.4)

---

