<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 7 Helper Systems · fetched 2026-11-16 -->

# Helper Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/core/__init__.py](HexRaysPyTools/core/__init__.py)
- [HexRaysPyTools/core/common.py](HexRaysPyTools/core/common.py)
- [HexRaysPyTools/core/const.py](HexRaysPyTools/core/const.py)
- [HexRaysPyTools/core/helper.py](HexRaysPyTools/core/helper.py)

</details>



## Purpose and Scope

The Helper Systems in HexRaysPyTools provide a collection of utility functions and tools that support the core functionality of the plugin. These helpers abstract common operations related to IDA Pro's API, making it easier to work with addresses, functions, structures, and other elements of the decompiled code. This page documents the various helper utilities available, their purposes, and how they can be integrated with other components of the plugin.

For information about specific structure handling, see [Temporary Structure System](#3.1).
For information about class reconstruction, see [Class Reconstruction](#4).

## Overview of Helper Structure

```mermaid
graph TD
    subgraph "Helper Systems"
        A["Address and Memory Helpers"]
        B["Function and Argument Helpers"]
        C["Structure Manipulation Helpers"]
        D["Formatting and Naming Helpers"]
        E["IDB Storage Helpers"]
        F["Specialized Visitors"]
        G["Name Conversion Utilities"]
        H["Constant Definitions"]
    end

    A --> AA["is_imported_ea()"]
    A --> AB["is_code_ea()"]
    A --> AC["is_rw_ea()"]
    A --> AD["get_ptr()"]

    B --> BA["get_func_argument_info()"]
    B --> BB["set_func_argument()"]
    B --> BC["get_func_arg_name()"]
    B --> BD["set_func_return()"]

    C --> CA["get_fields_at_offset()"]
    C --> CB["get_member_name()"]
    C --> CC["change_member_name()"]
    C --> CD["import_structure()"]

    D --> DA["to_hex()"]
    D --> DB["to_nice_str()"]
    D --> DC["demangled_name_to_c_str()"]

    E --> EA["save_long_str_to_idb()"]
    E --> EB["load_long_str_from_idb()"]

    F --> FA["FunctionTouchVisitor"]

    G --> GA["demangled_name_to_c_str()"]

    H --> HA["Type Information Constants"]
```

Sources: [HexRaysPyTools/core/helper.py:1-411](), [HexRaysPyTools/core/common.py:1-117](), [HexRaysPyTools/core/const.py:1-61]()

## Address and Memory Helpers

These functions help validate and work with memory addresses in IDA Pro:

| Function | Purpose |
|----------|---------|
| `is_imported_ea(ea)` | Checks if an address is imported from external libraries |
| `is_code_ea(ea)` | Checks if an address belongs to a code segment |
| `is_rw_ea(ea)` | Checks if an address belongs to a readable and writable segment |
| `get_ptr(ea)` | Reads a pointer value at the specified address |
| `get_ordinal(tinfo)` | Returns the non-zero ordinal of a type if it exists in the database |

```mermaid
sequenceDiagram
    participant User as "Caller Function"
    participant Helper as "Helper Functions"
    participant IDA as "IDA API"
    
    User->>Helper: is_imported_ea(address)
    Helper->>IDA: get_segm_name(address)
    IDA-->>Helper: segment name
    alt segment name is ".plt"
        Helper-->>User: true
    else segment not plt
        Helper->>IDA: get_imagebase()
        IDA-->>Helper: image_base
        Helper->>Helper: check if (ea + image_base) in imported_ea cache
        Helper-->>User: result
    end

    User->>Helper: get_ptr(address)
    alt 64-bit architecture
        Helper->>IDA: get_64bit(address)
    else 32-bit architecture
        Helper->>IDA: get_32bit(address)
        alt ARM architecture
            Helper->>Helper: clear thumb bit (ptr &= -2)
        end
    end
    Helper-->>User: pointer value
```

Sources: [HexRaysPyTools/core/helper.py:16-43]()

## Function and Argument Helpers

These functions facilitate working with function signatures, arguments, and return types:

| Function | Purpose |
|----------|---------|
| `get_func_argument_info(function, expression)` | Gets the index and type of an argument in a function call |
| `set_func_argument(func_tinfo, index, arg_tinfo)` | Sets the type of a function argument |
| `get_func_arg_name(func_tinfo, arg_idx)` | Gets the name of a function argument |
| `set_func_arg_name(func_tinfo, arg_idx, name)` | Sets the name of a function argument |
| `set_funcptr_argument(funcptr_tinfo, index, arg_tinfo)` | Sets the type of an argument in a function pointer |
| `set_func_return(func_tinfo, return_tinfo)` | Sets the return type of a function |
| `get_virtual_func_addresses(name, tinfo, offset)` | Gets possible addresses of a virtual function |
| `choose_virtual_func_address(name, tinfo, offset)` | Provides a UI to choose between multiple virtual function addresses |

```mermaid
graph TD
    A["get_func_argument_info()"] -->|"Returns"| B["Argument Index and Type"]
    C["set_func_argument()"] -->|"Modifies"| D["Function Type Info"]
    E["get_func_arg_name()"] -->|"Returns"| F["Argument Name"]
    G["set_func_arg_name()"] -->|"Modifies"| D
    H["set_func_return()"] -->|"Modifies"| D
    I["get_virtual_func_addresses()"] -->|"Returns"| J["Addresses Array"]
    K["choose_virtual_func_address()"] -->|"Displays UI and Returns"| L["Selected Address"]

    M["Function Signature Helper Flow"]
    M -->|"1. Get function type"| N["func_tinfo"]
    N -->|"2. Extract function details"| O["func_data"]
    O -->|"3. Modify argument/return"| P["Update func_data"]
    P -->|"4. Recreate function type"| Q["func_tinfo.create_func(func_data)"]
```

Sources: [HexRaysPyTools/core/helper.py:57-166]()

## Structure Manipulation Helpers

These functions help manipulate and analyze structures and their fields:

| Function | Purpose |
|----------|---------|
| `get_fields_at_offset(tinfo, offset)` | Gets all possible types at specified offset in a structure |
| `get_member_name(tinfo, offset)` | Gets the name of a structure member at specified offset |
| `change_member_name(struct_name, offset, name)` | Changes the name of a structure member |
| `import_structure(name, tinfo)` | Imports a structure to IDA's local types |
| `create_padding_udt_member(offset, size)` | Creates a padding member for a structure |
| `search_duplicate_fields(udt_data)` | Finds duplicate fields in a structure |
| `get_nice_pointed_object(tinfo)` | Gets a nice pointer name if it exists |

```mermaid
graph TD
    A["Structure Analysis"] --> B["get_fields_at_offset()"]
    A --> C["get_member_name()"]
    A --> D["change_member_name()"]
    
    E["Structure Creation/Manipulation"] --> F["import_structure()"]
    E --> G["create_padding_udt_member()"]
    
    H["Field Duplicate Detection"] --> I["search_duplicate_fields()"]
    
    J["Type Discovery"] --> K["get_nice_pointed_object()"]
    
    subgraph "get_fields_at_offset"
        B1["Add tinfo if offset = 0"]
        B2["Get UDT details"]
        B3["Find member at offset"]
        B4["Process each member at offset"]
        B5["Handle special types (pointers, arrays, etc.)"]
        B6["Recursively get fields for nested structures"]
        
        B1 --> B2 --> B3 --> B4 --> B5 --> B6
    end
```

Sources: [HexRaysPyTools/core/helper.py:185-241](), [HexRaysPyTools/core/helper.py:343-362]()

## Formatting and Name Conversion Helpers

These functions help convert and format addresses, names, and types:

| Function | Purpose |
|----------|---------|
| `to_hex(ea)` | Formats an address as a hex string that can be clicked in the console |
| `to_nice_str(ea)` | Shows an address as function name + offset |
| `demangled_name_to_c_str(name)` | Converts demangled C++ names to valid C identifiers |
| `is_legal_type(tinfo)` | Checks if a type is considered legal for scanning |

```mermaid
graph TD
    A["to_hex(ea)"] --> B["Formatted hex address"]
    C["to_nice_str(ea)"] --> D["Function name + offset"]
    
    E["demangled_name_to_c_str(name)"] --> F["C-compatible identifier"]
    
    subgraph "demangled_name_to_c_str"
        G["Check if name needs conversion"]
        H["Replace operator symbols"] 
        I["Remove access specifiers"]
        J["Replace special characters"]
        K["Split by illegal characters"]
        L["Join with underscores"]
        
        G --> H --> I --> J --> K --> L
    end
```

Sources: [HexRaysPyTools/core/helper.py:307-321](), [HexRaysPyTools/core/common.py:7-117](), [HexRaysPyTools/core/helper.py:217-221]()

## IDB Storage Helpers

These functions provide utilities for saving and loading data to/from the IDA database:

| Function | Purpose |
|----------|---------|
| `save_long_str_to_idb(array_name, value)` | Saves a long string to the IDB by splitting it into chunks |
| `load_long_str_from_idb(array_name)` | Loads a long string from the IDB by combining chunks |

```mermaid
sequenceDiagram
    participant User as "Caller"
    participant Helper as "Helper Functions"
    participant IDA as "IDA Database"
    
    User->>Helper: save_long_str_to_idb(array_name, value)
    Helper->>IDA: get_array_id(array_name)
    IDA-->>Helper: array_id
    
    alt array exists
        Helper->>IDA: delete_array(id)
    end
    
    Helper->>IDA: create_array(array_name)
    IDA-->>Helper: new_array_id
    
    loop for each chunk
        Helper->>Helper: Split value into 1024-byte chunks
        Helper->>IDA: set_array_string(id, idx, chunk)
    end
    
    User->>Helper: load_long_str_from_idb(array_name)
    Helper->>IDA: get_array_id(array_name)
    IDA-->>Helper: array_id
    
    alt array exists
        Helper->>IDA: get_last_index(AR_STR, id)
        IDA-->>Helper: max_idx
        
        loop for each index
            Helper->>IDA: get_array_element(AR_STR, id, idx)
            IDA-->>Helper: chunk
            Helper->>Helper: append chunk to result
        end
        
        Helper-->>User: combined string
    else
        Helper-->>User: None
    end
```

Sources: [HexRaysPyTools/core/helper.py:322-341]()

## Specialized Visitor Classes

The plugin includes specialized visitor classes that help process and analyze decompiled code:

### FunctionTouchVisitor

The `FunctionTouchVisitor` class is a subclass of `idaapi.ctree_parentee_t` that traverses the control flow graph of a function to identify and "touch" (decompile) all called functions. This helps ensure that all relevant functions are decompiled and available for analysis.

```mermaid
classDiagram
    class idaapi_ctree_parentee_t {
        +apply_to()
        +visit_expr()
    }
    
    class FunctionTouchVisitor {
        -functions: set
        -cfunc: cfunc_t
        +visit_expr(expression)
        +touch_all()
        +process()
    }
    
    idaapi_ctree_parentee_t <|-- FunctionTouchVisitor
    
    note for FunctionTouchVisitor "Traverses function calls in a decompiled function and recursively decompiles them"
```

```mermaid
sequenceDiagram
    participant Caller
    participant FTV as "FunctionTouchVisitor"
    participant Decompiler as "IDA Decompiler"
    participant Cache as "Touched Cache"
    
    Caller->>FTV: new FunctionTouchVisitor(cfunc)
    Caller->>FTV: process()
    
    alt function not already processed
        FTV->>Cache: Add function to touched_functions
        FTV->>FTV: apply_to(cfunc.body)
        
        loop for each call expression
            FTV->>FTV: Add callee to functions set
        end
        
        FTV->>FTV: touch_all()
        
        loop for each function in set
            alt function not already touched and not imported
                FTV->>Decompiler: decompile(address)
                Decompiler-->>FTV: cfunc
                FTV->>FTV: new FunctionTouchVisitor(cfunc).process()
            end
        end
        
        FTV->>Decompiler: decompile(original_function)
        FTV-->>Caller: true
    else
        FTV-->>Caller: false
    end
```

Sources: [HexRaysPyTools/core/helper.py:273-304]()

## Helper Functions for Working with Code

These functions assist with decompilation and code analysis:

| Function | Purpose |
|----------|---------|
| `decompile_function(address)` | Safely decompiles a function at the given address |
| `find_asm_address(cexpr, parents)` | Finds the closest assembly address corresponding to a decompiled expression |
| `my_cexpr_t(*args, **kwargs)` | Provides a replacement for the buggy `cexpr_t()` function |
| `get_funcs_calling_address(ea)` | Returns all addresses of functions that call a function at the given address |

```mermaid
graph TD
    A["Code Analysis Functions"]
    
    A --> B["decompile_function(address)"]
    A --> C["find_asm_address(cexpr, parents)"]
    A --> D["my_cexpr_t(*args, **kwargs)"]
    A --> E["get_funcs_calling_address(ea)"]
    
    B -->|"Safe decompilation"| F["Handles decompilation failures"]
    
    C -->|"Address resolution"| G["Walks up parent expressions to find valid address"]
    
    D -->|"Expression creation"| H["Workaround for IDA API bugs"]
    
    E -->|"Cross-references"| I["Uses xref functions to find callers"]
```

Sources: [HexRaysPyTools/core/helper.py:365-410](), [HexRaysPyTools/core/helper.py:259-270]()

## Constants and Type Information

The plugin defines various constants and type information to simplify working with the IDA API:

```mermaid
graph TD
    A["const.py Module"] --> B["Architecture Constants"]
    A --> C["Type Information Constants"]
    A --> D["Expression Constants"]
    
    B --> B1["EA64: 64-bit mode flag"]
    B --> B2["EA_SIZE: Address size"]
    
    C --> C1["VOID_TINFO"]
    C --> C2["PVOID_TINFO"]
    C --> C3["BYTE_TINFO"]
    C --> C4["CONST_VOID_TINFO"]
    C --> C5["X_WORD_TINFO"]
    
    D --> D1["COT_ARITHMETIC: Expression types"]
    
    E["init() Function"] -->|"Initializes all constants"| F["Sets up type information based on architecture"]
```

The `init()` function in `const.py` initializes all the type information constants when the plugin is loaded. These constants are used throughout the plugin to simplify type handling.

Sources: [HexRaysPyTools/core/const.py:1-61]()

## Integration with Other Systems

The Helper Systems provide foundational support for other components of HexRaysPyTools:

```mermaid
graph TD
    A["Helper Systems"] --> B["Structure Reconstruction"]
    A --> C["Class Reconstruction"]
    A --> D["Variable Scanning"]
    A --> E["User Interface"]
    
    B -->|"Uses"| B1["Structure Analysis Helpers"]
    B -->|"Uses"| B2["Name Conversion"]
    
    C -->|"Uses"| C1["Virtual Function Helpers"]
    C -->|"Uses"| C2["Type Import Helpers"]
    
    D -->|"Uses"| D1["Type Validation"]
    D -->|"Uses"| D2["Expression Analysis"]
    
    E -->|"Uses"| E1["Formatting Helpers"]
    E -->|"Uses"| E2["Address Conversion"]
```

The Helper Systems provide a common foundation of utility functions that are used by multiple other components of the plugin, reducing code duplication and providing consistent behavior across the plugin.

Sources: [HexRaysPyTools/core/helper.py:1-411]()

## Usage Examples

### Example 1: Working with Function Arguments

```python
# Get information about a function argument
idx, arg_type = get_func_argument_info(call_expr, arg_expr)

# Set the type of a function argument
set_func_argument(func_tinfo, idx, new_type_info)

# Get the name of a function argument
arg_name = get_func_arg_name(func_tinfo, idx)

# Set the name of a function argument
set_func_arg_name(func_tinfo, idx, "new_name")
```

### Example 2: Working with Structures

```python
# Get all possible types at an offset in a structure
field_types = get_fields_at_offset(struct_tinfo, offset)

# Change the name of a structure member
change_member_name("MyStruct", 0x10, "new_field_name")

# Import a structure to IDA's local types
import_structure("MyStruct", struct_tinfo)
```

### Example 3: Address Formatting

```python
# Format an address for display in the console
hex_str = to_hex(address)  # "0x00401000" or "0x0000000000401000" for 64-bit

# Get a nice representation of an address (function name + offset)
nice_str = to_nice_str(address)  # "my_function+0x10"
```

Sources: [HexRaysPyTools/core/helper.py:113-166](), [HexRaysPyTools/core/helper.py:185-241](), [HexRaysPyTools/core/helper.py:307-321]()

---

