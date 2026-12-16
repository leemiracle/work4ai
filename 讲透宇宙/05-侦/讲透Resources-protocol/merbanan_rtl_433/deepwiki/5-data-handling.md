<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 5 Data Handling · fetched 2026-11-16 -->

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitbuffer.h](include/bitbuffer.h)
- [include/data.h](include/data.h)
- [include/r_api.h](include/r_api.h)
- [src/bitbuffer.c](src/bitbuffer.c)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/devices/honeywell_cm921.c](src/devices/honeywell_cm921.c)
- [src/devices/tpms_abarth124.c](src/devices/tpms_abarth124.c)
- [src/r_api.c](src/r_api.c)
- [tests/data-test.c](tests/data-test.c)

</details>



This page describes how rtl_433 handles and processes data internally, from low-level bit manipulations to structured data representations for output. It covers the central data structures, data flow, and manipulation functions that bridge the gap between raw RF signal bits and meaningful decoded information.

For information about specific device decoders that generate the data, see [Device Decoders](#4). For details about outputting the processed data, see [Output Systems](#7).

## Core Data Structures

The rtl_433 project uses two main data structures for handling information:

1. **Bitbuffer**: A two-dimensional bit buffer for storing and manipulating raw bits decoded from RF signals
2. **Data**: A hierarchical structure for representing structured data (typically key-value pairs)

```mermaid
classDiagram
    class bitbuffer_t {
        +uint16_t num_rows
        +uint16_t free_row
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t syncs_before_row[BITBUF_ROWS]
        +bitarray_t bb
    }
    
    class data_t {
        +struct data* next
        +char* key
        +char* pretty_key
        +char* format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    class data_value_t {
        +int v_int
        +double v_dbl
        +void* v_ptr
    }
    
    class data_array_t {
        +int num_values
        +data_type_t type
        +void* values
    }
    
    data_t --> data_t: next
    data_t *-- data_value_t: value
    data_value_t --> data_array_t: v_ptr (if type is DATA_ARRAY)
    data_value_t --> data_t: v_ptr (if type is DATA_DATA)
```

Sources: [include/bitbuffer.h:32-39](), [include/data.h:32-78]()

### Bitbuffer System

The bitbuffer system (`bitbuffer_t`) is designed to store and manipulate binary data extracted from RF signals. For more details, see [Bitbuffer System](#5.1).

```mermaid
classDiagram
    class bitbuffer_t {
        +uint16_t num_rows
        +uint16_t free_row
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t syncs_before_row[BITBUF_ROWS]
        +bitarray_t bb
        +bitbuffer_clear()
        +bitbuffer_add_bit()
        +bitbuffer_add_row()
        +bitbuffer_extract_bytes()
        +bitbuffer_manchester_decode()
    }
```

Key features of the bitbuffer:
- Organized as rows of bits (multiple messages or parts)
- Each row can hold up to `BITBUF_MAX_ROW_BITS` bits
- Contains functions for bit-level manipulation
- Supports specialized decoding like Manchester encoding

Sources: [include/bitbuffer.h:12-168](), [src/bitbuffer.c:17-516]()

### Data Structure System

The data structure system (`data_t`) provides a flexible way to represent hierarchical data extracted from RF signals in a format ready for output. For more details, see [Data Structures and APIs](#5.2).

```mermaid
classDiagram
    class data_t {
        +struct data* next
        +char* key
        +char* pretty_key
        +char* format
        +data_value_t value
        +data_type_t type
        +unsigned retain
    }
    
    class data_type_t {
        <<enumeration>>
        DATA_DATA
        DATA_INT
        DATA_DOUBLE
        DATA_STRING
        DATA_ARRAY
        DATA_COUNT
        DATA_FORMAT
        DATA_COND
    }
    
    class data_value_t {
        +int v_int
        +double v_dbl
        +void* v_ptr
    }
    
    data_t --> data_type_t: type
    data_t *-- data_value_t: value
```

Key features of the data structure:
- Linked list of key-value pairs
- Support for various data types: int, double, string, array, nested data
- Formatting information for output
- Reference counting for memory management

Sources: [include/data.h:44-78](), [src/data.c:33-78]()

## Data Flow

The following diagram illustrates the data flow from RF signals to output:

```mermaid
flowchart LR
    subgraph "RF Signal Processing"
        RF["RF Signal"] --> IQ["I/Q Samples"]
        IQ --> Demod["Demodulation"]
        Demod --> Pulse["Pulse Detection"]
    end
    
    subgraph "Bit Handling"
        Pulse --> BitBuf["bitbuffer_t"]
        BitBuf --> ManchDec["Manchester Decoding"]
        BitBuf --> BitSearch["Pattern Search"]
        BitBuf --> BitExtract["Byte Extraction"]
    end
    
    subgraph "Data Handling"
        BitBuf --> DevDec["Device Decoder"]
        DevDec --> DataStruct["data_t Structure"]
        DataStruct --> DataProc["Data Processing"]
        DataProc --> DataOut["Data Output"]
    end
    
    DataOut --> Out["JSON/CSV/KV/etc."]
```

Sources: [src/r_api.c:686-884](), [src/data.c:119-389]()

### From Bitbuffer to Data Structure

When a device decoder processes a detected signal:

1. The signal is first stored in a bitbuffer
2. The device-specific decoder examines the bits for patterns
3. When a valid signal is found, the decoder extracts meaningful information
4. The decoder creates a data structure with appropriate key-value pairs
5. The data structure is passed to the output system

```mermaid
sequenceDiagram
    participant PD as PulseDetector
    participant Buf as Bitbuffer
    participant Dec as DeviceDecoder
    participant DS as DataStructure
    participant Out as OutputSystem
    
    PD->>Buf: bitbuffer_add_bit()
    Note over Buf: Raw bits stored
    Dec->>Buf: bitbuffer_search()
    Note over Dec: Find pattern
    Dec->>Buf: bitbuffer_extract_bytes()
    Note over Dec: Extract data
    Dec->>DS: data_make()
    Note over DS: Create structured data
    Dec->>DS: data_append()
    Note over DS: Add more fields
    Dec->>Out: data_acquired_handler()
    Note over Out: Process and output data
```

Sources: [src/r_api.c:686-884](), [src/devices/tpms_abarth124.c:39-104]()

## Data Manipulation

### Bitbuffer Operations

The bitbuffer supports various operations for manipulating binary data:

| Function | Description |
| --- | --- |
| `bitbuffer_clear(bits)` | Clear the content of the bitbuffer |
| `bitbuffer_add_bit(bits, bit)` | Add a single bit at the end |
| `bitbuffer_add_row(bits)` | Add a new row to the bitbuffer |
| `bitbuffer_extract_bytes(bits, row, pos, out, len)` | Extract bytes from specific position |
| `bitbuffer_search(bits, row, start, pattern, len)` | Search for a bit pattern |
| `bitbuffer_manchester_decode(inbuf, row, start, outbuf, max)` | Decode Manchester encoded bits |
| `bitbuffer_compare_rows(bits, row_a, row_b, max_bits)` | Compare two rows of bits |

Sources: [src/bitbuffer.c:17-516]()

### Data Structure Manipulation

The data structure API provides functions for creating and manipulating structured data:

| Function | Description |
| --- | --- |
| `data_make(key, pretty_key, ...)` | Create a new data structure with multiple fields |
| `data_prepend(tail, head)` | Prepend data to an existing structure |
| `data_int(first, key, pretty_key, format, val)` | Add an integer field |
| `data_dbl(first, key, pretty_key, format, val)` | Add a double field |
| `data_str(first, key, pretty_key, format, val)` | Add a string field |
| `data_array(num_values, type, ptr)` | Create a data array |
| `data_free(data)` | Release a data structure |

Sources: [src/data.c:159-334]()

## Creating and Using Data Structures

The following example shows how to create a data structure for a decoded device:

```mermaid
flowchart TD
    start["Start Decoding"] --> validate["Validate Signal Pattern"]
    validate -->|"Valid"| extract["Extract Values (ID, Temperature, etc.)"]
    extract --> create["Create Data Structure"]
    create --> output["Output Data"]
    validate -->|"Invalid"| failure["Return 0 (Failure)"]
    
    subgraph "data_make()"
        create --> key1["Set 'model' = 'Device Model'"]
        key1 --> key2["Set 'id' = Device ID"]
        key2 --> key3["Set 'temperature_C' = Temperature Value"]
        key3 --> key4["Set additional fields"]
        key4 --> key5["Set 'mic' = 'Integrity Check'"]
    end
```

A real-world example from the `tpms_abarth124.c` decoder:

```c
data_t *data = data_make(
        "model",            "",             DATA_STRING, "Abarth-124Spider",
        "type",             "",             DATA_STRING, "TPMS",
        "id",               "",             DATA_STRING, id_str,
        "flags",            "",             DATA_STRING, flags,
        "pressure_kPa",     "Pressure",     DATA_FORMAT, "%.0f kPa", DATA_DOUBLE, (float)pressure * 1.38,
        "temperature_C",    "Temperature",  DATA_FORMAT, "%.0f C", DATA_DOUBLE, (float)temperature - 50.0,
        "status",           "",             DATA_INT, status,
        "mic",              "Integrity",    DATA_STRING, "CHECKSUM",
        NULL);
```

Sources: [src/devices/tpms_abarth124.c:69-78]()

## Unit Conversions

The rtl_433 system automatically handles unit conversions based on configuration settings. When a data structure is passed to the output handling system, fields can be automatically converted between different unit systems:

| From | To | Conversion Function |
| --- | --- | --- |
| Fahrenheit | Celsius | `fahrenheit2celsius()` |
| MPH | km/h | `mph2kmph()` |
| Inches | Millimeters | `inch2mm()` |
| inHg | hPa | `inhg2hpa()` |
| PSI | kPa | `psi2kpa()` |

These conversions are handled automatically by the `data_acquired_handler()` function based on the `conversion_mode` setting.

Sources: [src/r_api.c:706-835]()

## Data Output Process

When data is ready to be output, it goes through several processing steps:

```mermaid
flowchart TD
    Data["Device Data"] --> Event["data_acquired_handler()"]
    Event --> Convert["Apply Unit Conversions"]
    Convert --> AddDesc["Add Description/Protocol (if requested)"]
    Convert --> AddMeta["Add Metadata (if requested)"]
    AddDesc --> AddTime["Add Timestamp (if requested)"]
    AddMeta --> AddTime
    AddTime --> ApplyTags["Apply Data Tags"]
    ApplyTags --> Output["Output to Configured Handlers"]
    Output --> JSON["JSON Output"]
    Output --> CSV["CSV Output"]
    Output --> MQTT["MQTT Output"]
    Output --> Other["Other Output Formats"]
```

Sources: [src/r_api.c:686-884]()

## Printing Data

The `data_output_print()` function is responsible for sending data to the appropriate output handler. Each output handler implements specific functions to format the data according to its format:

```mermaid
classDiagram
    class data_output_t {
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_start()
        +output_print()
        +output_free()
        +log_level
    }
    
    class json_output {
        +format_json_array()
        +format_json_object()
        +format_json_string()
        +format_json_double()
        +format_json_int()
    }
    
    class csv_output {
        +csv_data()
        +csv_array()
        +csv_string()
        +csv_double()
        +csv_int()
    }
    
    data_output_t <|-- json_output
    data_output_t <|-- csv_output
```

Sources: [include/data.h:179-191](), [src/data.c:464-606]()

## Example: Data Flow Through the System

The following diagram shows how data flows through a complete decode process:

```mermaid
sequenceDiagram
    participant RF as RF Signal
    participant BBuf as Bitbuffer
    participant Dec as Decoder
    participant DS as Data Structure
    participant API as R_API
    participant Out as Output Handlers
    
    RF->>BBuf: Signal converted to bits
    BBuf->>Dec: Decoder examines bits
    Dec->>BBuf: Extract specific bits/bytes
    Dec->>DS: Create data structure with fields
    DS->>API: Pass data to data_acquired_handler()
    API->>DS: Apply unit conversions
    API->>DS: Add metadata (time, etc.)
    API->>Out: Pass data to all output handlers
    Out->>Out: Format data according to output type
```

Sources: [src/r_api.c:686-884](), [src/data.c:395-447]()

## Working with Bitbuffers in Device Decoders

The following pattern is common in device decoders:

1. Search for a known preamble pattern
2. Extract bytes or decode Manchester encoding
3. Validate the data (checksum, etc.)
4. Create a data structure with the extracted information
5. Return the result

An example from the `tpms_abarth124` decoder:

```mermaid
flowchart TD
    start["tpms_abarth124_callback()"] --> inv["bitbuffer_invert()"]
    inv --> search["bitbuffer_search() - find preamble"]
    search --> decode["tpms_abarth124_decode()"]
    decode --> manchester["bitbuffer_manchester_decode()"]
    manchester --> validate["Validate checksum"]
    validate -->|"Valid"| extract["Extract values"]
    extract --> make["data_make() - Create data structure"]
    make --> output["decoder_output_data()"]
    validate -->|"Invalid"| fail["Return 0 (Failure)"]
```

Sources: [src/devices/tpms_abarth124.c:39-103]()

## Best Practices for Data Handling

When working with rtl_433's data handling:

1. **Use provided functions:** Leverage existing bitbuffer and data structure functions for manipulation
2. **Memory management:** Remember that `data_free()` should be called to release memory (usually handled by the output system)
3. **Consistent field naming:** Follow project conventions for field names (e.g., `temperature_C`)
4. **Include metadata:** Include important metadata like signal quality, checksums, etc.
5. **Use correct data types:** Choose appropriate data types (int, double, string) for values

---

