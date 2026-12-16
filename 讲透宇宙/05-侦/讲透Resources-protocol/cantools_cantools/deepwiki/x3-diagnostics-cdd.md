<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · extra page Diagnostics (CDD) · fetched 2026-11-16 -->

# Diagnostics (CDD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/cdd/example-diddatarefs.cdd](tests/files/cdd/example-diddatarefs.cdd)
- [tests/files/cdd/invalid-bo-example.cdd](tests/files/cdd/invalid-bo-example.cdd)
- [tests/files/cdd/le-example.cdd](tests/files/cdd/le-example.cdd)
- [tests/test_diagnostics_database.py](tests/test_diagnostics_database.py)

</details>



## Purpose and Scope

This page documents the diagnostics capabilities in CANtools using the CDD (CANdela Diagnostic Description) format. The CANtools library provides functionality for loading, parsing, and working with automotive diagnostic data defined in CDD files, including encoding and decoding of diagnostic data for communication with electronic control units (ECUs).

For information about other supported database formats, see [Database Formats](#2.1).

## Overview of Diagnostic Functionality

CANtools provides a dedicated diagnostics framework that enables working with CDD files to perform diagnostic operations. Unlike the standard CAN message handling, diagnostic data is organized around DIDs (Diagnostic IDs) rather than messages and signals.

```mermaid
graph TD
    CDD["CDD File (.cdd)"] --> |"load_file()"| DB["Diagnostics Database"]
    DB --> |"get_did_by_name()"| DID["Diagnostic ID (DID)"]
    DB --> |"get_did_by_identifier()"| DID
    DID --> |"get_data_by_name()"| DATA["Data Element"]
    DID --> |"encode()"| BIN["Binary Data"]
    BIN --> |"decode()"| DICT["Decoded Dictionary"]
    
    subgraph "Data Element Properties"
        DATA --> NAME["name"]
        DATA --> START["start position"]
        DATA --> LENGTH["length (bits)"]
        DATA --> BYTEORDER["byte_order"]
        DATA --> SCALE["scale"]
        DATA --> OFFSET["offset"]
        DATA --> CHOICES["choices (enum)"]
    end
```

Sources: [tests/test_diagnostics_database.py:11-148](). [tests/test_diagnostics_database.py:173-211]()

## Diagnostic Data Structure

The diagnostic database follows a hierarchical structure where the database contains DIDs, and each DID contains one or more data elements.

```mermaid
classDiagram
    class "DiagnosticsDatabase" {
        dids
        get_did_by_name()
        get_did_by_identifier()
    }
    
    class "Did" {
        name
        identifier
        length
        datas
        encode()
        decode()
        get_data_by_name()
    }
    
    class "Data" {
        name
        start
        length
        byte_order
        scale
        offset
        minimum
        maximum
        unit
        choices
    }
    
    "DiagnosticsDatabase" --> "Did" : contains
    "Did" --> "Data" : contains
```

Sources: [tests/test_diagnostics_database.py:34-58](). [tests/test_diagnostics_database.py:173-197]()

## Loading CDD Files

CANtools provides methods to load CDD files into a diagnostics database.

### Loading a CDD File

```python
import cantools

# Load a CDD file
db = cantools.db.load_file('path/to/file.cdd', encoding='iso-8859-1')

# Or create an empty diagnostics database and add CDD file
db = cantools.db.diagnostics.Database()
db.add_cdd_file('path/to/file.cdd', encoding='iso-8859-1')
```

Both little-endian and big-endian formats are supported. The appropriate format is automatically determined from the file.

Sources: [tests/test_diagnostics_database.py:11-13](). [tests/test_diagnostics_database.py:151-152](). [tests/test_diagnostics_database.py:476-478](). [tests/test_diagnostics_database.py:480-482]()

### Byte Order Handling

CDD files support both little-endian and big-endian byte orders. If an invalid byte order is encountered, a `ParseError` is raised.

```python
# This will raise a ParseError with message "Unknown byte order code: 4321"
try:
    db.add_cdd_file('invalid-bo-example.cdd', encoding='iso-8859-1')
except cantools.database.ParseError as e:
    print(str(e))
```

Sources: [tests/test_diagnostics_database.py:485-491]()

## Working with DIDs (Diagnostic IDs)

Once a CDD file is loaded, you can work with the DIDs (Diagnostic IDs) it contains.

### Accessing DIDs

```python
# Get a list of all DIDs
all_dids = db.dids

# Get a DID by name
did = db.get_did_by_name('ECU_Identification')

# Get a DID by identifier
did = db.get_did_by_identifier(144)  # Decimal identifier
```

Sources: [tests/test_diagnostics_database.py:14-32](). [tests/test_diagnostics_database.py:74-76](). [tests/test_diagnostics_database.py:153-171]()

### DID Properties

Each DID has the following properties:

| Property | Description |
|----------|-------------|
| `name` | Name of the DID |
| `identifier` | Numeric identifier |
| `length` | Length in bytes |
| `datas` | List of data elements |

Sources: [tests/test_diagnostics_database.py:34-46](). [tests/test_diagnostics_database.py:173-185]()

### Accessing Data Elements

Each DID contains one or more data elements that can be accessed by name:

```python
# Get a specific data element
data = did.get_data_by_name('Diagnostic_Identification')
```

Sources: [tests/test_diagnostics_database.py:48-49](). [tests/test_diagnostics_database.py:187-188]()

### Data Element Properties

Data elements have the following properties:

| Property | Description |
|----------|-------------|
| `name` | Name of the data element |
| `start` | Start bit position |
| `length` | Length in bits |
| `byte_order` | Byte order ('little_endian' or 'big_endian') |
| `scale` | Scaling factor |
| `offset` | Offset value |
| `minimum` | Minimum value |
| `maximum` | Maximum value |
| `unit` | Unit of measurement (if applicable) |
| `choices` | Dictionary mapping numeric values to string labels (if applicable) |

Sources: [tests/test_diagnostics_database.py:48-58](). [tests/test_diagnostics_database.py:187-197]()

## Encoding and Decoding

DIDs provide methods to encode Python dictionaries to binary data and decode binary data back to dictionaries.

```mermaid
graph LR
    subgraph "Encoding Process"
        DICT["Python Dictionary"] -->|"did.encode()"| BIN["Binary Data (bytes)"]
    end
    
    subgraph "Decoding Process"
        BIN2["Binary Data (bytes)"] -->|"did.decode()"| DICT2["Python Dictionary"]
    end
```

Sources: [tests/test_diagnostics_database.py:60-72](). [tests/test_diagnostics_database.py:199-211]()

### Encoding Example

```python
# Dictionary with data values
decoded_did = {
    'Ident_Number_7_6': 0x1234,
    'Ident_Number_5_4': 0x5678,
    'Ident_Number_3_2': 0x9012,
    'Ident_Number_1_0': 0x3456,
    'Diagnostic_Identification': 0xabcd
}

# Encode to binary data
encoded = did.encode(decoded_did)  # Results in bytes object
```

Sources: [tests/test_diagnostics_database.py:60-70](). [tests/test_diagnostics_database.py:199-208]()

### Decoding Example

```python
# Binary data (bytes object)
encoded_did = b'\x12\x34\x56\x78\x90\x12\x34\x56\xab\xcd'  # Big-endian example
# or
encoded_did = b'\x34\x12\x78\x56\x12\x90\x56\x34\xcd\xab'  # Little-endian example

# Decode to dictionary
decoded = did.decode(encoded_did)
```

Sources: [tests/test_diagnostics_database.py:70-72](). [tests/test_diagnostics_database.py:209-211]()

## Handling Different Value Types

CANtools supports different types of values in diagnostic data including:

### Numeric Values

Simple numeric values use the `scale` and `offset` properties for conversion.

```python
# Example of numeric values
decoded_did = {
    'ampl': 1,
    'period': 40,  # With scale=20, this represents 40*20 = 800
    'value': 3
}
```

Sources: [tests/test_diagnostics_database.py:78-114](). [tests/test_diagnostics_database.py:215-253]()

### Enumerated Values (Choices)

Some data elements have predefined choices, mapping numeric values to string labels.

```python
# Example with enumerated values
decoded_did = {
    'Country_variant': 'Europe',  # Mapped from numeric value 1
    'Vehicle_type': 'Sedan',      # Mapped from numeric value 2
    'Special_setting': 3          # No mapping, kept as numeric
}
```

When a value has choices defined, encoding accepts the string label and decoding returns the string label.

Sources: [tests/test_diagnostics_database.py:117-148](). [tests/test_diagnostics_database.py:256-287]()

## String Representation

The diagnostics database and its components can be represented as strings for debugging or display purposes:

```python
# Print string representation of the database
print(repr(db))
```

The string representation includes all DIDs with their data elements and properties.

Sources: [tests/test_diagnostics_database.py:289-380](). [tests/test_diagnostics_database.py:382-473]()

## Implementation Details

The diagnostics functionality is implemented separately from the regular CAN database functionality, with specialized classes for handling diagnostic data.

```mermaid
graph TD
    subgraph "CANtools Database System"
        DB_MODULE["cantools.db module"]
        DB_MODULE --> CAN_DB["CAN Database"]
        DB_MODULE --> DIAG_DB["Diagnostics Database"]
        
        DIAG_DB --> DIDS["DIDs (Diagnostic IDs)"]
        DIDS --> DATA["Data Elements"]
        
        CAN_DB --> MSGS["Messages"]
        MSGS --> SIGS["Signals"]
    end
```

Sources: [tests/test_diagnostics_database.py:476-482]()

## Error Handling

CANtools includes proper error handling for diagnostic operations:

```python
try:
    # Attempt to load a CDD file with invalid byte order
    db.add_cdd_file('invalid-bo-example.cdd', encoding='iso-8859-1')
except cantools.database.ParseError as e:
    # Handle the error
    print(f"Error: {str(e)}")  # Outputs: "Error: Unknown byte order code: 4321"
```

Sources: [tests/test_diagnostics_database.py:485-491]()

## Advanced Feature: DID Data References

CANtools supports CDD files with DID data references, allowing for more complex diagnostic data structures.

```python
# Load a CDD file with DID data references
db = cantools.db.load_file('example-diddatarefs.cdd', encoding='iso-8859-1')
```

Sources: [tests/test_diagnostics_database.py:493-495]()

---

