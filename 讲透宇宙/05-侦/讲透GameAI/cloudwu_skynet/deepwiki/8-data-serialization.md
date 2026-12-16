<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 8 Data Serialization · fetched 2026-11-12 -->

# Data Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lsha1.c
- lualib-src/lua-bson.c
- lualib-src/lua-crypt.c
- lualib-src/lua-mongo.c
- lualib-src/sproto/README.md
- lualib-src/sproto/lsproto.c
- lualib-src/sproto/sproto.c
- lualib-src/sproto/sproto.h
- lualib/sprotoparser.lua
- test/testbson.lua
- test/testcrypt.lua
- test/testsha.lua

</details>



This document provides an overview of the data serialization mechanisms in Skynet. Data serialization is the process of converting structured data to a format that can be stored or transmitted and later reconstructed. Skynet provides multiple serialization options to address different use cases, from efficient RPC communications to database interactions.

## Overview of Serialization Formats

Skynet incorporates several serialization formats, each designed for specific purposes:

```mermaid
graph TD
    A["Data Serialization in Skynet"] --> B["BSON"]
    A --> C["Sproto"]
    A --> D["Utility Encodings"]
    
    B --> B1["MongoDB Communication"]
    B --> B2["Document Storage"]
    
    C --> C1["RPC Messages"]
    C --> C2["Efficient Binary Protocol"]
    
    D --> D1["Base64 Encoding"]
    D --> D2["Hex Encoding"]
    D --> D3["Cryptographic Functions"]
```

Sources: [lualib-src/lua-bson.c](), [lualib-src/sproto/lsproto.c](), [lualib-src/lua-crypt.c]()

## BSON Format

BSON (Binary JSON) is a binary-encoded serialization format used primarily for MongoDB communication in Skynet. It provides efficient encoding and type preservation for document-oriented data.

### Type System

BSON supports a rich set of data types:

| BSON Type | Constant | Description |
|-----------|----------|-------------|
| BSON_REAL | 1 | Double/floating-point |
| BSON_STRING | 2 | String |
| BSON_DOCUMENT | 3 | Document/nested object |
| BSON_ARRAY | 4 | Array |
| BSON_BINARY | 5 | Binary data |
| BSON_OBJECTID | 7 | MongoDB ObjectId |
| BSON_BOOLEAN | 8 | Boolean value |
| BSON_DATE | 9 | Date timestamp |
| BSON_NULL | 10 | Null value |
| BSON_REGEX | 11 | Regular expression |
| BSON_INT32 | 16 | 32-bit integer |
| BSON_TIMESTAMP | 17 | MongoDB timestamp |
| BSON_INT64 | 18 | 64-bit integer |

Sources: [lualib-src/lua-bson.c:20-39]()

### BSON Encoding/Decoding Flow

```mermaid
sequenceDiagram
    participant App as "Lua Application"
    participant Encoder as "BSON Encoder"
    participant Decoder as "BSON Decoder"
    participant MongoDB as "MongoDB Driver"
    
    App->>Encoder: bson.encode(table)
    Encoder->>App: BSON binary data
    App->>MongoDB: Send BSON data
    MongoDB->>App: Receive BSON response
    App->>Decoder: bson.decode(data)
    Decoder->>App: Lua table
```

Sources: [lualib-src/lua-bson.c:949-979](), [lualib-src/lua-bson.c:913-927]()

### BSON API Reference

The BSON module provides the following key functions:

- `bson.encode(table)` - Encode a Lua table to BSON
- `bson.encode_order(key1, value1, key2, value2, ...)` - Encode with explicit field order
- `bson.decode(data)` - Decode BSON to a Lua table
- `bson.type(value)` - Return the BSON type of a value
- `bson.objectid([hexstring])` - Generate or parse a MongoDB ObjectId
- `bson.date(timestamp)` - Create a BSON date value
- `bson.timestamp(timestamp[, increment])` - Create a BSON timestamp
- `bson.regex(pattern[, options])` - Create a BSON regex
- `bson.binary(data)` - Create a BSON binary value

BSON ensures that MongoDB-specific types are preserved during serialization and deserialization.

Sources: [lualib-src/lua-bson.c:1324-1344]()

## Sproto Protocol

Sproto is a lightweight and efficient serialization protocol designed specifically for Skynet, with a focus on RPC communications and low overhead. It's similar to Google Protocol Buffers but tailored for Lua and optimized for performance.

### Sproto Architecture

```mermaid
graph TD
    A["Sproto System"] --> B["Schema Definition"]
    A --> C["Protocol Parser"]
    A --> D["Encoder/Decoder"]
    A --> E["RPC Layer"]
    
    B --> B1["Type Definitions"]
    B --> B2["Protocol Definitions"]
    
    C --> C1["sprotoparser.lua"]
    C --> C2["Binary Schema"]
    
    D --> D1["sproto.encode"]
    D --> D2["sproto.decode"]
    
    E --> E1["request_encode/decode"]
    E --> E2["response_encode/decode"]
```

Sources: [lualib-src/sproto/lsproto.c](), [lualib/sprotoparser.lua](), [lualib-src/sproto/sproto.c]()

### Sproto Type System

Sproto supports these basic types:

| Type | ID | Description |
|------|-----|-------------|
| SPROTO_TINTEGER | 0 | Integer (can be fixed-point with precision) |
| SPROTO_TBOOLEAN | 1 | Boolean |
| SPROTO_TSTRING | 2 | String or binary data |
| SPROTO_TDOUBLE | 3 | Double-precision floating point |
| SPROTO_TSTRUCT | 4 | User-defined struct type |

Additionally, any type can be an array by setting the SPROTO_TARRAY (0x80) flag.

Sources: [lualib-src/sproto/sproto.h:13-24]()

### Schema Language

Sproto uses a custom schema language to define data structures and protocols. Here's an example:

```
.Person {
    name 0 : string
    id 1 : integer
    email 2 : string

    .PhoneNumber {
        number 0 : string
        type 1 : integer
    }

    phone 3 : *PhoneNumber
}

.AddressBook {
    person 0 : *Person(id)  # id field as key for map
}

message 1 {
    request Person
    response {
        result 0 : integer
    }
}
```

Sproto schemas are parsed by `sprotoparser.lua` into a binary representation that the C library can efficiently process.

Sources: [lualib/sprotoparser.lua](), [lualib-src/sproto/README.md:10-64]()

### Binary Encoding

Sproto uses an efficient binary encoding with the following characteristics:

1. Little-endian integer encoding
2. Length-prefixed fields
3. Skip encoding for default values (nil in Lua)
4. Compact representation for small integers and booleans
5. Header with field count

The encoding is designed to be fast and produce small message sizes, making it ideal for network communication.

Sources: [lualib-src/sproto/sproto.c:677-696]()

### Sproto API Reference

- `sproto.new(binary_schema)` - Create a new sproto object from binary schema
- `sproto.parse(schema_text)` - Parse schema text and create a sproto object
- `sproto:encode(typename, table)` - Encode a table with the given type
- `sproto:decode(typename, data)` - Decode data to a table with the given type
- `sproto:pencode(typename, table)` - Pack and encode a table
- `sproto:pdecode(typename, data)` - Unpack and decode data

For RPC:
- `sproto:request_encode/decode(protoname, ...)` - Encode/decode RPC requests
- `sproto:response_encode/decode(protoname, ...)` - Encode/decode RPC responses

Sources: [lualib-src/sproto/lsproto.c:414-450](), [lualib-src/sproto/lsproto.c:620-651]()

## Serialization in the Skynet Architecture

```mermaid
flowchart TD
    A["Skynet Service"] --> B["Message System"]
    B --> C["Network System"]
    C --> D["External Systems"]
    
    A --> E["Serialization"]
    E --> E1["BSON"]
    E --> E2["Sproto"]
    E --> E3["Utility Encodings"]
    
    E1 --> F1["MongoDB Client"]
    F1 --> D
    
    E2 --> F2["Skynet RPC"]
    F2 --> B
    
    E3 --> F3["Encryption/Hashing"]
    F3 --> C
    
    B --> G["Other Skynet Services"]
```

Sources: [lualib-src/lua-mongo.c](), [lualib-src/sproto/lsproto.c]()

## Utility Encodings

Beyond the main serialization formats, Skynet provides several utility encoding functions:

### Cryptographic Encodings

- **Base64** - For encoding binary data as ASCII text
- **Hexadecimal** - For human-readable binary representation
- **DES Encryption** - For secure data transmission
- **SHA-1 Hashing** - For data integrity verification
- **HMAC** - For message authentication

These utilities are provided by the `skynet.crypt` module.

Sources: [lualib-src/lua-crypt.c](), [lualib-src/lsha1.c]()

## Choosing a Serialization Format

| Format | Strengths | Use Cases |
|--------|-----------|-----------|
| BSON | - MongoDB compatibility<br>- Rich type system<br>- Document-oriented | - MongoDB communication<br>- Complex document storage |
| Sproto | - High performance<br>- Compact size<br>- Schema validation<br>- RPC support | - Skynet service communication<br>- Network protocols<br>- Game state synchronization |
| Utility Encodings | - Specialized purposes<br>- Standard formats | - Encryption/security<br>- Human-readable formats<br>- External system integration |

## Usage Examples

### BSON Example

```lua
local bson = require "bson"

-- Encoding
local data = {
    name = "Alice",
    age = 30,
    scores = {98, 87, 93},
    created = bson.date(os.time()),
    id = bson.objectid()
}

local encoded = bson.encode(data)

-- Decoding
local decoded = bson.decode(encoded)
print(decoded.name)  -- "Alice"
```

Sources: [test/testbson.lua:60-79]()

### Sproto Example

```lua
local sproto = require "sproto"
local parser = require "sprotoparser"

-- Define schema
local schema = [[
.Person {
    name 0 : string
    age 1 : integer
}

message 1 {
    request Person
    response {
        ok 0 : boolean
    }
}
]]

-- Parse schema
local proto = sproto.parse(schema)

-- Encode
local data = { name = "Bob", age = 42 }
local encoded = proto:encode("Person", data)

-- Decode
local decoded = proto:decode("Person", encoded)
```

Sources: [lualib-src/sproto/README.md:84-90]()

## Conclusion

Skynet provides a versatile set of data serialization options to meet different requirements. BSON offers MongoDB compatibility and a rich type system. Sproto delivers high performance and compact encoding for RPC and network communications. Additional utility functions support various encoding and security needs.

When developing Skynet applications, choose the serialization format that best matches your specific use case, considering factors like compatibility requirements, performance needs, and data complexity.

---

