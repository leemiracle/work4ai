<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 5 HTTP API Reference · fetched 2026-11-16 -->

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document provides a complete reference for the HTTP API endpoints exposed by the Binary Ninja MCP plugin. These endpoints run on `localhost:9009` by default and provide direct programmatic access to Binary Ninja's analysis capabilities.

For information about the MCP bridge tools that wrap these endpoints for LLM clients, see [MCP Bridge Reference](#4). For details about the underlying implementation and request handling, see [HTTP Server Layer](#3.3).

---

## Endpoint Overview

The HTTP API is implemented by the `MCPRequestHandler` class in [plugin/server/http_server.py]() and organized into the following categories:

```mermaid
graph TB
    subgraph "HTTP Server (localhost:9009)"
        Handler["MCPRequestHandler"]
        
        subgraph "Function Analysis"
            Decompile["/decompile"]
            IL["/il"]
            Assembly["/assembly"]
            SearchFunc["/searchFunctions"]
        end
        
        subgraph "Data & Memory"
            Hexdump["/hexdump"]
            HexdumpByName["/hexdumpByName"]
            GetDataDecl["/getDataDecl"]
            Data["/data"]
            Strings["/strings"]
            AllStrings["/allStrings"]
        end
        
        subgraph "Type System"
            LocalTypes["/localTypes"]
            SearchTypes["/searchTypes"]
            GetTypeInfo["/getTypeInfo"]
            DefineTypes["/defineTypes"]
            DeclareCType["/declareCType"]
            GetUserDefinedType["/getUserDefinedType"]
        end
        
        subgraph "Cross-References"
            XrefsTo["/getXrefsTo"]
            XrefsField["/getXrefsToField"]
            XrefsStruct["/getXrefsToStruct"]
            XrefsType["/getXrefsToType"]
            XrefsEnum["/getXrefsToEnum"]
            XrefsUnion["/getXrefsToUnion"]
        end
        
        subgraph "Binary Management"
            Status["/status"]
            Binaries["/binaries"]
            SelectBinary["/selectBinary"]
            EntryPoints["/entryPoints"]
        end
        
        subgraph "Naming & Comments"
            RenameFunction["/rename/function"]
            RenameData["/rename/data"]
            RenameVariable["/renameVariable"]
            RenameVariables["/renameVariables"]
            Comment["/comment"]
            FunctionComment["/comment/function"]
        end
        
        Handler --> Decompile
        Handler --> IL
        Handler --> Assembly
        Handler --> Hexdump
        Handler --> LocalTypes
        Handler --> XrefsTo
        Handler --> Status
        Handler --> RenameFunction
    end
```

**Sources:** [plugin/server/http_server.py:223-2064]()

### Common Request Patterns

All endpoints follow consistent conventions:

| Aspect | Convention |
|--------|-----------|
| **Base URL** | `http://localhost:9009` |
| **Content-Type** | `application/json` for responses |
| **Address Format** | Hexadecimal with `0x` prefix or decimal |
| **Error Responses** | JSON with `error` field and HTTP status 4xx/5xx |
| **Pagination** | `offset` and `limit` (or `count`) parameters |

### Request Flow Through Components

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Handler as "MCPRequestHandler"
    participant Endpoints as "BinaryNinjaEndpoints"
    participant BinOps as "BinaryOperations"
    participant BN as "Binary Ninja API"
    
    Client->>Handler: "GET /decompile?name=main"
    Handler->>Handler: "_check_binary_loaded()"
    Handler->>Handler: "_parse_query_params()"
    Handler->>Handler: "_handle_decompile('main')"
    Handler->>BinOps: "get_function_info('main')"
    BinOps->>BN: "Query function object"
    BN-->>BinOps: "Function object"
    Handler->>BinOps: "decompile_function('main')"
    BinOps->>BN: "Get HLIL representation"
    BN-->>BinOps: "HLIL code"
    BinOps-->>Handler: "Formatted decompilation"
    Handler->>Handler: "_send_json_response()"
    Handler-->>Client: "JSON response"
```

**Sources:** [plugin/server/http_server.py:14-70](), [plugin/server/http_server.py:216-222]()

---

## Function Analysis Endpoints

These endpoints provide access to function-level analysis capabilities including decompilation, intermediate language representations, and assembly code.

### `/decompile` - Decompile Function

Retrieve the high-level IL (HLIL) decompilation of a function.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name or hex address |

**Example Request:**
```
GET /decompile?name=main
GET /decompile?name=0x401000
```

**Response Format:**
```json
{
  "decompiled": "int32_t main(int32_t argc, char** argv) {\n  ...\n}",
  "function": {
    "name": "main",
    "address": "0x401000",
    "size": 256
  }
}
```

**Error Response:**
```json
{
  "error": "Function not found",
  "requested_name": "nonexistent",
  "available_functions": ["main", "sub_401100", ...]
}
```

**Sources:** [plugin/server/http_server.py:663-674](), [plugin/server/http_server.py:1633-1683]()

---

### `/il` - Get Intermediate Language

Retrieve IL representation in HLIL, MLIL, or LLIL formats, with optional SSA form.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `functionName`, or `address` | Yes | Function identifier |
| `view` or `il` | No | IL view: `hlil`, `mlil`, or `llil` (default: `hlil`) |
| `ssa` or `isSSA` | No | Enable SSA form: `0`, `1`, `true`, `false` (default: `0`) |

**Example Request:**
```
GET /il?name=main&view=mlil&ssa=1
GET /il?address=0x401000&view=llil
```

**Response Format:**
```json
{
  "il": "0 @ 00401000  rax = arg1...",
  "function": {
    "name": "main",
    "address": "0x401000"
  },
  "view": "mlil",
  "ssa": true
}
```

**Sources:** [plugin/server/http_server.py:732-791]()

---

### `/assembly` - Get Assembly Code

Retrieve the assembly language representation of a function.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name or address |

**Example Request:**
```
GET /assembly?name=main
```

**Response Format:**
```json
{
  "assembly": "push rbp\nmov rbp, rsp\n...",
  "function": {
    "name": "main",
    "address": "0x401000"
  }
}
```

**Sources:** [plugin/server/http_server.py:676-730]()

---

### `/searchFunctions` - Search Functions by Name

Search for functions whose names contain a given substring.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `query` | Yes | Substring to search for |
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /searchFunctions?query=parse&limit=50
```

**Response Format:**
```json
{
  "matches": [
    {"name": "parse_header", "address": "0x401100"},
    {"name": "parse_body", "address": "0x401200"}
  ]
}
```

**Sources:** [plugin/server/http_server.py:658-661]()

---

### `/functionAt` - Find Function Containing Address

Retrieve the name of the function(s) that contain a specific address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Hex or decimal address |

**Example Request:**
```
GET /functionAt?address=0x401050
```

**Response Format:**
```json
{
  "address": "0x401050",
  "functions": ["main"]
}
```

**Sources:** [plugin/server/http_server.py:793-839]()

---

### `/functions` or `/methods` - List All Functions

Retrieve a paginated list of all function names in the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /functions?offset=0&limit=50
```

**Response Format:**
```json
{
  "functions": ["main", "sub_401100", "parse_header", ...]
}
```

**Sources:** [plugin/server/http_server.py:248-251]()

---

## Data and Memory Endpoints

These endpoints provide direct memory access, hexdump functionality, and data variable inspection.

### `/hexdump` - Hexdump at Address

Generate a formatted hexdump starting at a specific address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Hex or decimal address |
| `length` | No | Bytes to read; `-1` = exact defined size (default: 64) |

**Example Request:**
```
GET /hexdump?address=0x403000&length=128
GET /hexdump?address=0x403000&length=-1
```

**Response Format (text/plain):**
```
403000  data_403000:
403000  48 65 6c 6c 6f 20 57 6f 72 6c 64 21 00 00 00 00  Hello World!....
403010  54 68 69 73 20 69 73 20 61 20 74 65 73 74 00 00  This is a test..
```

**Sources:** [plugin/server/http_server.py:365-464]()

---

### `/hexdumpByName` - Hexdump by Symbol Name

Generate a hexdump for a named symbol or data variable.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `symbol`, or `raw_name` | Yes | Symbol name (supports BN auto-labels like `data_403000`, `byte_`, `dword_`, etc.) |
| `length` | No | Bytes to read; `-1` = exact defined size (default: 64) |

**Example Request:**
```
GET /hexdumpByName?name=data_403000
GET /hexdumpByName?symbol=greeting_str&length=-1
```

**Response Format:** Same as `/hexdump` (text/plain)

**Sources:** [plugin/server/http_server.py:466-539]()

---

### `/getDataDecl` - Get Data Declaration

Retrieve a C-style declaration and hexdump for a data symbol or address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `symbol`, `raw_name`, or `address` | Yes | Data identifier |
| `length` | No | Bytes to read; `-1` = exact defined size |

**Example Request:**
```
GET /getDataDecl?name=greeting_str
GET /getDataDecl?address=0x403000
```

**Response Format:**
```json
{
  "address": "0x403000",
  "name": "greeting_str",
  "size": 13,
  "type": "char [13]",
  "decl": "char [13] greeting_str = \"Hello World!\";",
  "hexdump": "403000  greeting_str:\n403000  48 65 6c 6c ... Hello World!\n"
}
```

**Sources:** [plugin/server/http_server.py:541-639]()

---

### `/data` - List Defined Data Variables

Retrieve a paginated list of defined data variables with type information and previews.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |
| `length` or `previewLen` | No | Preview bytes per item; `-1` = exact size (default: -1) |

**Example Request:**
```
GET /data?offset=0&limit=50&length=32
```

**Response Format:**
```json
{
  "data": [
    {
      "address": "0x403000",
      "name": "greeting_str",
      "type": "char [13]",
      "size": 13,
      "preview": "Hello World!"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:298-314]()

---

### `/strings` - List Strings (Paginated)

Retrieve a paginated list of all strings found in the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /strings?offset=0&limit=100
```

**Response Format:**
```json
{
  "strings": [
    {
      "address": "0x403000",
      "value": "Hello World!",
      "length": 13,
      "type": "ascii"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:346-353]()

---

### `/allStrings` - Get All Strings

Retrieve all strings without pagination (returns entire string table).

**Method:** `GET`

**Example Request:**
```
GET /allStrings
```

**Response Format:** Same as `/strings` but with all results.

**Sources:** [plugin/server/http_server.py:355-363]()

---

### `/strings/filter` - Filter Strings by Substring

Search for strings containing a specific substring.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `filter` | Yes | Substring to search for (case-insensitive) |
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /strings/filter?filter=password&limit=50
```

**Response Format:**
```json
{
  "strings": [...],
  "total": 3
}
```

**Sources:** [plugin/server/http_server.py:641-656]()

---

## Type System Endpoints

These endpoints enable interaction with Binary Ninja's type system, including querying, defining, and applying types.

### Type System Architecture

```mermaid
graph TB
    subgraph "Type Operations"
        LocalTypes["/localTypes"]
        SearchTypes["/searchTypes"]
        GetTypeInfo["/getTypeInfo"]
        GetUserDef["/getUserDefinedType"]
        DefineTypes["/defineTypes"]
        DeclareCType["/declareCType"]
    end
    
    subgraph "Binary Ninja Type System"
        TypeContainer["user_type_container"]
        TypeDB["Type Database"]
        TypeParser["C Parser"]
    end
    
    subgraph "Application"
        SetPrototype["/setFunctionPrototype"]
        SetVarType["/setLocalVariableType"]
        RetypeVar["/retypeVariable"]
    end
    
    LocalTypes --> TypeContainer
    SearchTypes --> TypeContainer
    GetTypeInfo --> TypeDB
    GetUserDef --> TypeContainer
    
    DefineTypes --> TypeParser
    DeclareCType --> TypeParser
    TypeParser --> TypeDB
    
    TypeDB --> SetPrototype
    TypeDB --> SetVarType
    TypeDB --> RetypeVar
```

**Sources:** [plugin/server/http_server.py:316-344](), [plugin/server/http_server.py:842-890]()

---

### `/localTypes` - List Local Types

Retrieve a paginated list of user-defined types in the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |
| `includeLibraries` | No | Include library types: `1`, `true` (default: false) |

**Example Request:**
```
GET /localTypes?offset=0&limit=50
GET /localTypes?includeLibraries=1
```

**Response Format:**
```json
{
  "types": [
    {
      "name": "struct user_data",
      "kind": "struct",
      "declaration": "struct user_data { int32_t id; char name[32]; }"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:316-324]()

---

### `/searchTypes` - Search Types by Name

Search for types whose name or declaration contains a substring.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `query` or `q` | Yes | Search substring |
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results; `-1` for all (default: 100) |
| `includeLibraries` | No | Include library types (default: false) |

**Example Request:**
```
GET /searchTypes?query=user&limit=50
GET /searchTypes?q=config&count=-1
```

**Response Format:**
```json
{
  "types": [...],
  "query": "user",
  "total": 5,
  "offset": 0,
  "limit": 50,
  "includeLibraries": false
}
```

**Sources:** [plugin/server/http_server.py:326-344]()

---

### `/getTypeInfo` - Get Type Details

Resolve a type and return its full declaration and structure details.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `type`, or `typeName` | Yes | Type name to query |

**Example Request:**
```
GET /getTypeInfo?name=struct user_data
```

**Response Format:**
```json
{
  "name": "struct user_data",
  "kind": "struct",
  "declaration": "struct user_data { ... }",
  "size": 36,
  "members": [
    {"name": "id", "type": "int32_t", "offset": 0},
    {"name": "name", "type": "char [32]", "offset": 4}
  ]
}
```

**Sources:** [plugin/server/http_server.py:1455-1468]()

---

### `/getUserDefinedType` - Get User-Defined Type

Retrieve a specific user-defined type (struct, enum, typedef, union).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` | Yes | Type name |

**Example Request:**
```
GET /getUserDefinedType?name=struct config
```

**Response Format:**
```json
{
  "name": "struct config",
  "type": "struct",
  "definition": "struct config { int32_t version; char path[256]; }"
}
```

**Sources:** [plugin/server/http_server.py:842-890]()

---

### `/defineTypes` - Define Types from C Code

Parse and define types from a C code string (supports multiple declarations).

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `cCode` | Yes | C type definitions |

**Example Request:**
```
GET /defineTypes?cCode=struct%20point%20%7B%20int%20x%3B%20int%20y%3B%20%7D%3B
```

**Response Format:**
```json
{
  "success": true,
  "types_defined": ["struct point"],
  "message": "Successfully parsed and defined types"
}
```

**Sources:** [plugin/server/http_server.py:1590-1605]()

---

### `/declareCType` - Define Single Type

Create or update a local type from a single C declaration.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `declaration`, `cDecl`, `cDeclaration`, or `decl` | Yes | Single C type declaration |

**Example Request:**
```
POST /declareCType
Content-Type: application/json
{
  "declaration": "typedef struct { int x; int y; } point_t;"
}
```

**Response Format:**
```json
{
  "success": true,
  "type_name": "point_t",
  "declaration": "typedef struct { ... } point_t;"
}
```

**Sources:** [plugin/server/http_server.py:1606-1625]()

---

### `/setFunctionPrototype` - Set Function Signature

Set or update a function's prototype/signature.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address`, `functionAddress`, `addr`, or `name` | Yes | Function identifier |
| `prototype`, `signature`, or `type` | Yes | Function signature |

**Example Request:**
```
POST /setFunctionPrototype
{
  "address": "0x401000",
  "prototype": "int parse_config(const char* path, struct config* out)"
}
```

**Response Format:**
```json
{
  "success": true,
  "function": "parse_config",
  "address": "0x401000",
  "prototype": "int parse_config(const char*, struct config*)"
}
```

**Sources:** [plugin/server/http_server.py:1157-1184]()

---

### `/setLocalVariableType` - Set Variable Type

Set the type of a local variable in a function.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `functionAddress`, `address`, `function`, `functionName`, or `name` | Yes | Function identifier |
| `variableName`, `variable`, or `nameOrVar` | Yes | Variable name |
| `newType`, `type`, or `signature` | Yes | New type string |

**Example Request:**
```
GET /setLocalVariableType?address=0x401000&variableName=buffer&newType=char*
```

**Response Format:**
```json
{
  "success": true,
  "function": "parse_header",
  "variable": "buffer",
  "new_type": "char*"
}
```

**Sources:** [plugin/server/http_server.py:1213-1240]()

---

## Cross-Reference Endpoints

These endpoints provide cross-reference analysis to track where addresses, types, fields, and enums are used throughout the binary.

### Cross-Reference Types Diagram

```mermaid
graph LR
    subgraph "XRef Sources"
        Code["Code References"]
        Data["Data References"]
        Type["Type Usage"]
    end
    
    subgraph "XRef Targets"
        Address["/getXrefsTo<br/>Address"]
        Field["/getXrefsToField<br/>Struct Field"]
        Struct["/getXrefsToStruct<br/>Struct Type"]
        TypeXRef["/getXrefsToType<br/>Any Type"]
        Enum["/getXrefsToEnum<br/>Enum Values"]
        Union["/getXrefsToUnion<br/>Union Type"]
    end
    
    Code --> Address
    Data --> Address
    Code --> Field
    Type --> Struct
    Type --> TypeXRef
    Code --> Enum
    Type --> Union
```

**Sources:** [plugin/server/http_server.py:1372-1588]()

---

### `/getXrefsTo` - Get Cross-References to Address

Retrieve all code and data references to a specific address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Hex or decimal address |

**Example Request:**
```
GET /getXrefsTo?address=0x403000
```

**Response Format:**
```json
{
  "address": "0x403000",
  "code_references": [
    {
      "from": "0x401050",
      "function": "main",
      "type": "data"
    }
  ],
  "data_references": [
    {
      "from": "0x402000",
      "type": "pointer"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1372-1391]()

---

### `/getXrefsToField` - Get References to Struct Field

Find all code locations that access a specific struct field.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `struct` or `structName` | Yes | Struct type name |
| `field` or `fieldName` | Yes | Field name |

**Example Request:**
```
GET /getXrefsToField?struct=user_data&field=id
```

**Response Format:**
```json
{
  "struct": "user_data",
  "field": "id",
  "references": [
    {
      "address": "0x401100",
      "function": "validate_user",
      "instruction": "mov eax, [rbx+0x0]"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1393-1415]()

---

### `/getXrefsToStruct` - Get References to Struct

Find all usages of a struct type (members, globals, code references).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `struct`, or `structName` | Yes | Struct type name |

**Example Request:**
```
GET /getXrefsToStruct?name=user_data
```

**Response Format:**
```json
{
  "struct": "user_data",
  "member_references": [...],
  "global_references": [...],
  "code_references": [...]
}
```

**Sources:** [plugin/server/http_server.py:1417-1434]()

---

### `/getXrefsToType` - Get References to Type

Find all usages of any type (structs, typedefs, etc.) including in globals and HLIL.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `type`, or `typeName` | Yes | Type name |

**Example Request:**
```
GET /getXrefsToType?name=config_t
```

**Response Format:**
```json
{
  "type": "config_t",
  "globals": [...],
  "code_references": [...],
  "hlil_matches": [...]
}
```

**Sources:** [plugin/server/http_server.py:1436-1453]()

---

### `/getXrefsToEnum` - Get References to Enum

Find usages of enum members by matching their constant values in code.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `enum`, or `enumName` | Yes | Enum type name |

**Example Request:**
```
GET /getXrefsToEnum?name=error_code
```

**Response Format:**
```json
{
  "enum": "error_code",
  "member_references": [
    {
      "member": "ERR_INVALID_INPUT",
      "value": 1,
      "locations": [...]
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1472-1489]()

---

### `/getXrefsToUnion` - Get References to Union

Find all usages of a union type (members, globals, code references).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `union`, or `unionName` | Yes | Union type name |

**Example Request:**
```
GET /getXrefsToUnion?name=variant
```

**Response Format:**
```json
{
  "union": "variant",
  "member_references": [...],
  "global_references": [...],
  "code_references": [...]
}
```

**Sources:** [plugin/server/http_server.py:1571-1588]()

---

## Binary Management Endpoints

These endpoints handle binary lifecycle, status queries, and multi-binary management.

### `/status` - Get Server Status

Check if a binary is loaded and get basic information.

**Method:** `GET`

**Example Request:**
```
GET /status
```

**Response Format:**
```json
{
  "loaded": true,
  "filename": "/path/to/binary"
}
```

**Sources:** [plugin/server/http_server.py:238-246]()

---

### `/binaries` or `/views` - List Open Binaries

List all currently managed/open binaries with their IDs and active status.

**Method:** `GET`

**Example Request:**
```
GET /binaries
```

**Response Format:**
```json
{
  "binaries": [
    {
      "id": "1",
      "filename": "/path/to/binary1",
      "active": true
    },
    {
      "id": "2",
      "filename": "/path/to/binary2",
      "active": false
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:265-267]()

---

### `/selectBinary` - Select Active Binary

Switch the active binary for subsequent operations when multiple binaries are open.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `view`, `binary`, `id`, or `file` | Yes | Binary ID or filename |

**Example Request:**
```
GET /selectBinary?view=1
GET /selectBinary?file=/path/to/binary
```

**Response Format:**
```json
{
  "success": true,
  "active_binary": {
    "id": "1",
    "filename": "/path/to/binary1"
  }
}
```

**Sources:** [plugin/server/http_server.py:269-274]()

---

### `/entryPoints` - Get Entry Points

List all entry points in the currently loaded binary.

**Method:** `GET`

**Example Request:**
```
GET /entryPoints
```

**Response Format:**
```json
{
  "entry_points": [
    {
      "address": "0x401000",
      "name": "_start",
      "type": "program_entry"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:286-292]()

---

### `/platforms` - List Available Platforms

List all available platform/architecture names for use with `/makeFunctionAt`.

**Method:** `GET`

**Example Request:**
```
GET /platforms
```

**Response Format:**
```json
{
  "platforms": [
    "linux-x86_64",
    "windows-x86_64",
    "linux-armv7",
    ...
  ]
}
```

**Sources:** [plugin/server/http_server.py:1207-1212]()

---

### `/makeFunctionAt` - Create Function at Address

Create a function at a specific address (idempotent if function already exists).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` or `addr` | Yes | Hex or decimal address |
| `platform`, `arch`, or `architecture` | No | Platform name or `default` for view default |

**Example Request:**
```
GET /makeFunctionAt?address=0x401500
GET /makeFunctionAt?address=0x401500&platform=default
```

**Response Format:**
```json
{
  "success": true,
  "address": "0x401500",
  "function": "sub_401500",
  "created": true
}
```

**Sources:** [plugin/server/http_server.py:1185-1206]()

---

## Additional Endpoints

### Naming and Renaming

#### `/rename/function` or `/renameFunction` - Rename Function

**Method:** `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `oldName` or `old_name` | Yes | Current function name or address |
| `newName` or `new_name` | Yes | New function name |

**Example Request:**
```
POST /rename/function
{
  "oldName": "sub_401100",
  "newName": "parse_header"
}
```

**Sources:** [plugin/server/http_server.py:1711-1775]()

---

#### `/renameVariable` - Rename Single Variable

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `functionName` | Yes | Function name |
| `variableName` | Yes | Current variable name |
| `newName` | Yes | New variable name |

**Sources:** [plugin/server/http_server.py:1271-1300]()

---

#### `/renameVariables` - Batch Rename Variables

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `functionAddress`, `address`, `function`, `functionName`, or `name` | Yes | Function identifier |
| `renames` | Conditional | JSON array of `{old, new}` objects |
| `mapping` | Conditional | JSON object of `old->new` |
| `pairs` | Conditional | String format: `old1:new1,old2:new2` |

**Example Request:**
```
POST /renameVariables
{
  "functionName": "main",
  "renames": [
    {"old": "var_10", "new": "buffer"},
    {"old": "var_20", "new": "size"}
  ]
}
```

**Response Format:**
```json
{
  "success": true,
  "total_renamed": 2,
  "results": [
    {"old": "var_10", "new": "buffer", "success": true},
    {"old": "var_20", "new": "size", "success": true}
  ]
}
```

**Sources:** [plugin/server/http_server.py:1302-1370]()

---

#### `/rename/data` or `/renameData` - Rename Data Variable

**Method:** `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address of data variable |
| `newName` or `new_name` | Yes | New name |

**Sources:** [plugin/server/http_server.py:1777-1791]()

---

### Comments

#### `/comment` - Get/Set/Delete Address Comment

**Method:** `GET`, `POST`, or `DELETE`

**Parameters (GET/DELETE):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address |

**Parameters (POST):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address |
| `comment` | Yes | Comment text |

**Sources:** [plugin/server/http_server.py:892-995](), [plugin/server/http_server.py:1793-1896]()

---

#### `/comment/function` - Get/Set/Delete Function Comment

**Method:** `GET`, `POST`, or `DELETE`

**Parameters (GET/DELETE):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name |

**Parameters (POST):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name |
| `comment` | Yes | Comment text |

**Sources:** [plugin/server/http_server.py:997-1088](), [plugin/server/http_server.py:1898-1989]()

---

### Utility Endpoints

#### `/formatValue` - Convert and Annotate Value

Compute number/string representations and set as a comment at an address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address to annotate |
| `text` | Yes | Value to convert |
| `size` | No | Size hint (1, 2, 4, 8) |

**Example Request:**
```
GET /formatValue?address=0x401050&text=0x41414141&size=4
```

**Response Format:**
```json
{
  "address": "0x401050",
  "converted": {
    "bases": {
      "hex": "0x41414141",
      "dec": "1094795585"
    },
    "c_literal": "'AAAA'",
    "c_string": "\"AAAA\""
  },
  "applied_comment": true,
  "comment": "Converted: hex=0x41414141, dec=1094795585, char='AAAA', str=\"AAAA\""
}
```

**Sources:** [plugin/server/http_server.py:1493-1548]()

---

#### `/convertNumber` - Convert Number Representations

Compute various representations of a number or string without modifying the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `text` | Yes | Value to convert |
| `size` | No | Size hint (1, 2, 4, 8, or 0 for auto) |

**Example Request:**
```
GET /convertNumber?text=0x41414141&size=4
```

**Response Format:**
```json
{
  "bases": {
    "hex": "0x41414141",
    "dec": "1094795585",
    "oct": "0o10101020501",
    "bin": "0b1000001010000010100000101000001"
  },
  "little_endian": "41 41 41 41",
  "big_endian": "41 41 41 41",
  "c_literal": "'AAAA'",
  "c_string": "\"AAAA\""
}
```

**Sources:** [plugin/server/http_server.py:1550-1569]()

---

### Additional Information Endpoints

#### `/segments` - List Memory Segments

List all memory segments in the binary.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:257-259]()

---

#### `/imports` - List Import Symbols

List all imported symbols.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:261-263]()

---

#### `/exports` - List Export Symbols

List all exported functions/symbols.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:276-278]()

---

#### `/namespaces` - List Namespaces

List all non-global namespaces.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:294-296]()

---

#### `/classes` - List Classes

List all namespace/class names.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:253-255]()

---

## Error Handling

### Error Response Format

All error responses follow a consistent JSON structure:

```json
{
  "error": "Error message",
  "help": "Optional help text",
  "received": {
    "parameter1": "value1"
  }
}
```

### Common HTTP Status Codes

| Status Code | Meaning | Common Causes |
|-------------|---------|---------------|
| `200` | Success | Request completed successfully |
| `400` | Bad Request | Missing/invalid parameters, invalid address format |
| `404` | Not Found | Function/symbol/type not found |
| `500` | Internal Error | Binary Ninja API error, decompilation failure |

**Sources:** [plugin/server/http_server.py:32-69]()

---

## Implementation Details

### Request Handler Class Hierarchy

```mermaid
graph TB
    BaseHTTPRequestHandler["BaseHTTPRequestHandler<br/>(Python stdlib)"]
    MCPRequestHandler["MCPRequestHandler<br/>plugin/server/http_server.py"]
    
    BaseHTTPRequestHandler -->|inherits| MCPRequestHandler
    
    subgraph "Request Handler Methods"
        do_GET["do_GET()<br/>Handle GET requests"]
        do_POST["do_POST()<br/>Handle POST requests"]
        parse_query["_parse_query_params()<br/>Parse URL parameters"]
        parse_post["_parse_post_params()<br/>Parse POST body"]
        send_json["_send_json_response()<br/>Send JSON response"]
        check_binary["_check_binary_loaded()<br/>Verify binary loaded"]
    end
    
    subgraph "Delegate Objects"
        BinaryOps["BinaryOperations<br/>binary_ops"]
        Endpoints["BinaryNinjaEndpoints<br/>endpoints"]
    end
    
    MCPRequestHandler --> do_GET
    MCPRequestHandler --> do_POST
    MCPRequestHandler --> parse_query
    MCPRequestHandler --> parse_post
    MCPRequestHandler --> send_json
    MCPRequestHandler --> check_binary
    
    do_GET --> BinaryOps
    do_GET --> Endpoints
    do_POST --> BinaryOps
    do_POST --> Endpoints
```

**Sources:** [plugin/server/http_server.py:14-28]()

---

### Server Lifecycle

The HTTP server is managed by the `MCPServer` class:

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Starting: server.start()
    Starting --> Running: Thread spawned
    Running --> Stopping: server.stop()
    Stopping --> Stopped: Thread joined
    Stopped --> [*]
    
    Running --> Running: Handle requests
```

**Implementation:**
- Server runs in a daemon thread to avoid blocking the UI
- Listens on `localhost:9009` by default (configurable)
- Thread-safe request handling
- Clean shutdown with thread join

**Sources:** [plugin/server/http_server.py:2066-2111]()

---

