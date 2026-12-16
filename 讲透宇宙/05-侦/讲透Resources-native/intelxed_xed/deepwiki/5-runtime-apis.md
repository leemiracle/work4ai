<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 5 Runtime APIs · fetched 2026-11-16 -->

# Runtime APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/xed-fields.txt](datafiles/xed-fields.txt)
- [include/public/xed/xed-decoded-inst-api.h](include/public/xed/xed-decoded-inst-api.h)
- [include/public/xed/xed-encode.h](include/public/xed/xed-encode.h)
- [misc/API.NAMES.txt](misc/API.NAMES.txt)
- [src/common/xed-immdis.c](src/common/xed-immdis.c)
- [src/common/xed-operand-values-interface.c](src/common/xed-operand-values-interface.c)
- [src/dec/xed-decoded-inst.c](src/dec/xed-decoded-inst.c)
- [src/enc/xed-encode.c](src/enc/xed-encode.c)
- [src/enc/xed-encoder-hl.c](src/enc/xed-encoder-hl.c)

</details>



This document provides a comprehensive overview of the XED (X86 Encoder Decoder) library's runtime APIs, which allow applications to decode, analyze, and encode x86 instructions. These APIs form the primary interface for interacting with the XED library after it has been initialized.

For information about the build system and code generation, see [Build System](#2). For details on the instruction database that powers XED, see [Instruction Database](#3).

## Overview of XED Runtime API Architecture

XED's runtime APIs are organized around two primary data structures:
- `xed_decoded_inst_t` - For instruction decoding and analysis
- `xed_encoder_request_t` - For instruction encoding

These structures share underlying implementation but serve different purposes in the API.

```mermaid
graph TD
    subgraph "XED Runtime API Architecture"
        DECODED["xed_decoded_inst_t<br/>• Complete instruction representation<br/>• Operand values<br/>• Instruction properties"]
        ENCODER["xed_encoder_request_t<br/>(Same underlying type as xed_decoded_inst_t)<br/>• Encoding parameters<br/>• Operand specifications"]
        
        OPERAND_VALUES["xed_operand_values_t<br/>• Shared operand storage<br/>• Field values<br/>• Mode information"]
        
        INST["xed_inst_t<br/>• Static instruction information<br/>• Operand templates<br/>• Attributes"]
        
        DECODE_API["Decoding APIs<br/>• xed_decode()<br/>• xed_ild_decode()"]
        ENCODE_API["Encoding APIs<br/>• xed_encode()<br/>• xed_encode_nop()"]
        ANALYSIS_API["Analysis APIs<br/>• Operand access<br/>• Flag access<br/>• Instruction properties"]
        PRINT_API["Formatting APIs<br/>• xed_format_context()<br/>• xed_format_generic()"]
        
        DECODE_API --> DECODED
        DECODED --> ANALYSIS_API
        DECODED --> PRINT_API
        DECODED -.-> |"conversion"| ENCODER
        ENCODER --> ENCODE_API
        
        DECODED --> OPERAND_VALUES
        ENCODER --> OPERAND_VALUES
        DECODED --> INST
    end
```

Sources: [src/dec/xed-decoded-inst.c:1-100](). [src/enc/xed-encode.c:1-100](). [include/public/xed/xed-decoded-inst-api.h:1-100]().

## Decoding Instructions

The decoding process converts raw instruction bytes into a structured `xed_decoded_inst_t` representation that can be queried for various properties.

### Decoding Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XED as "XED Library"
    participant DI as "xed_decoded_inst_t"
    
    App->>DI: xed_decoded_inst_zero_set_mode(mode)
    App->>XED: xed_decode(decoded_inst, bytes, length)
    XED->>DI: Populate instruction data
    App->>DI: Query instruction properties
    App->>DI: Access operands
    App->>DI: Analyze flags
    App->>DI: Format for display
```

Sources: [include/public/xed/xed-decoded-inst-api.h:242-270](). [src/dec/xed-decoded-inst.c:30-100]().

### Basic Decoding Example

To decode an instruction:

1. Initialize a `xed_decoded_inst_t` structure with the appropriate machine mode
2. Call `xed_decode()` with the instruction bytes
3. Check for successful decoding
4. Query the decoded instruction for properties

Sources: [include/public/xed/xed-decoded-inst-api.h:242-270]().

### Key Decoding APIs

The primary decoding functions include:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_zero_set_mode()` | Initialize decoder with machine mode |
| `xed_decode()` | Main decoding function |
| `xed_ild_decode()` | Instruction length decoder (faster, less information) |
| `xed_decoded_inst_get_length()` | Get instruction length in bytes |
| `xed_decoded_inst_get_category()` | Get instruction category |
| `xed_decoded_inst_get_iclass()` | Get instruction class |
| `xed_decoded_inst_get_isa_set()` | Get ISA feature set |
| `xed_decoded_inst_get_attribute()` | Check for specific instruction attribute |

Sources: [include/public/xed/xed-decoded-inst-api.h:53-79](). [misc/API.NAMES.txt:48-70]().

## Instruction Analysis

After decoding, XED provides extensive APIs to analyze the instruction's properties, operands, and effects.

### Operand Access

XED provides detailed information about each operand in the instruction:

```mermaid
graph TD
    subgraph "Operand Analysis Flow"
        DECODED["xed_decoded_inst_t"]
        
        NOPERANDS["xed_decoded_inst_noperands()<br/>Get number of operands"]
        
        subgraph "Per-Operand Analysis"
            LENGTH["xed_decoded_inst_operand_length_bits()<br/>Get operand width"]
            ELEMENTS["xed_decoded_inst_operand_elements()<br/>Get vector elements"]
            ELEMENT_SIZE["xed_decoded_inst_operand_element_size_bits()<br/>Get element size"]
            ELEMENT_TYPE["xed_decoded_inst_operand_element_type()<br/>Get element data type"]
            ACTION["xed_decoded_inst_operand_action()<br/>Get read/write action"]
        end
        
        DECODED --> NOPERANDS
        NOPERANDS --> LENGTH
        NOPERANDS --> ELEMENTS
        NOPERANDS --> ELEMENT_SIZE
        NOPERANDS --> ELEMENT_TYPE
        NOPERANDS --> ACTION
    end
```

Sources: [src/dec/xed-decoded-inst.c:500-654](). [include/public/xed/xed-decoded-inst-api.h:158-210]().

### Memory Operand Analysis

For memory operands, XED provides detailed access to addressing components:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_number_of_memory_operands()` | Get count of memory operands |
| `xed_decoded_inst_get_memory_operand_length()` | Get memory access size |
| `xed_decoded_inst_get_base_reg()` | Get base register |
| `xed_decoded_inst_get_index_reg()` | Get index register |
| `xed_decoded_inst_get_scale()` | Get scale factor |
| `xed_decoded_inst_get_seg_reg()` | Get segment register |
| `xed_decoded_inst_get_memory_displacement()` | Get displacement value |
| `xed_decoded_inst_mem_read()` | Check if memory is read |
| `xed_decoded_inst_mem_written()` | Check if memory is written |

Sources: [src/dec/xed-decoded-inst.c:228-360](). [include/public/xed/xed-decoded-inst-api.h:460-493]().

### Immediate and Displacement Values

XED provides access to immediate values and displacements:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_get_unsigned_immediate()` | Get unsigned immediate |
| `xed_decoded_inst_get_signed_immediate()` | Get signed immediate |
| `xed_decoded_inst_get_immediate_width_bits()` | Get immediate width |
| `xed_decoded_inst_get_branch_displacement()` | Get branch displacement |
| `xed_decoded_inst_get_memory_displacement()` | Get memory displacement |

Sources: [src/dec/xed-decoded-inst.c:140-171](). [src/dec/xed-decoded-inst.c:180-227]().

### Flag Analysis

XED provides information about how instructions affect CPU flags:

```mermaid
graph TD
    subgraph "Flag Analysis"
        DECODED["xed_decoded_inst_t"]
        
        USES_FLAGS["xed_decoded_inst_uses_rflags()<br/>Check if instruction uses flags"]
        
        FLAG_INFO["xed_decoded_inst_get_rflags_info()<br/>Get detailed flag information"]
        
        subgraph "Flag Information"
            READ_FLAGS["Read flags"]
            WRITE_FLAGS["Written flags"]
            UNDEF_FLAGS["Undefined flags"]
            COND_WRITE["Conditionally written flags"]
        end
        
        DECODED --> USES_FLAGS
        DECODED --> FLAG_INFO
        FLAG_INFO --> READ_FLAGS
        FLAG_INFO --> WRITE_FLAGS
        FLAG_INFO --> UNDEF_FLAGS
        FLAG_INFO --> COND_WRITE
    end
```

Sources: [src/dec/xed-decoded-inst.c:655-756](). [include/public/xed/xed-decoded-inst-api.h:658-666]().

### Advanced Instruction Properties

XED provides APIs to analyze advanced instruction properties:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_get_attribute()` | Check specific attribute |
| `xed_decoded_inst_get_attributes()` | Get all attributes |
| `xed_decoded_inst_is_xacquire()` | Check for XACQUIRE prefix |
| `xed_decoded_inst_is_xrelease()` | Check for XRELEASE prefix |
| `xed_decoded_inst_has_mpx_prefix()` | Check for MPX prefix |
| `xed_decoded_inst_vector_length_bits()` | Get vector length (128/256/512) |
| `xed_decoded_inst_masking()` | Check for AVX-512 masking |
| `xed_decoded_inst_zeroing()` | Check for AVX-512 zeroing |
| `xed_decoded_inst_is_broadcast()` | Check for broadcast operation |

Sources: [src/dec/xed-decoded-inst.c:83-131](). [src/dec/xed-decoded-inst.c:845-1050]().

## Instruction Encoding

XED provides APIs to encode x86 instructions from a structured representation.

### Encoding Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ER as "xed_encoder_request_t"
    participant XED as "XED Library"
    
    App->>ER: xed_encoder_request_zero_set_mode(mode)
    App->>ER: xed_encoder_request_set_iclass(iclass)
    App->>ER: Set effective widths
    App->>ER: Set operands
    App->>ER: Set operand order
    App->>XED: xed_encode(request, bytes, max_len, &encoded_len)
    XED->>ER: Process encoding request
    XED-->>App: Return encoded bytes
```

Sources: [src/enc/xed-encode.c:199-237](). [include/public/xed/xed-encode.h:45-68]().

### Basic Encoding Example

To encode an instruction:

1. Initialize a `xed_encoder_request_t` structure with the appropriate machine mode
2. Set the instruction class
3. Set operand widths
4. Set operands and their order
5. Call `xed_encode()` to generate instruction bytes

Sources: [src/enc/xed-encode.c:582-617](). [include/public/xed/xed-encode.h:248-268]().

### Key Encoding APIs

The primary encoding functions include:

| Function | Description |
|----------|-------------|
| `xed_encoder_request_zero_set_mode()` | Initialize encoder with machine mode |
| `xed_encoder_request_set_iclass()` | Set instruction class |
| `xed_encoder_request_set_effective_operand_width()` | Set operand width |
| `xed_encoder_request_set_effective_address_size()` | Set address size |
| `xed_encoder_request_set_reg()` | Set register operand |
| `xed_encoder_request_set_mem0()` | Set first memory operand |
| `xed_encoder_request_set_uimm0()` | Set unsigned immediate |
| `xed_encoder_request_set_simm()` | Set signed immediate |
| `xed_encoder_request_set_branch_displacement()` | Set branch displacement |
| `xed_encoder_request_set_operand_order()` | Set operand order |
| `xed_encode()` | Main encoding function |

Sources: [src/enc/xed-encode.c:199-237](). [src/enc/xed-encode.c:260-338](). [include/public/xed/xed-encode.h:45-68]().

### High-Level Encoding Interface

XED also provides a higher-level encoding interface through the `xed_encoder_instruction_t` structure and `xed_convert_to_encoder_request()` function:

```mermaid
graph TD
    subgraph "High-Level Encoding"
        INST["xed_encoder_instruction_t<br/>• High-level instruction representation<br/>• Simplified operand specification"]
        
        CONVERT["xed_convert_to_encoder_request()<br/>Convert to low-level encoder request"]
        
        REQUEST["xed_encoder_request_t<br/>Low-level encoder request"]
        
        ENCODE["xed_encode()<br/>Encode instruction bytes"]
        
        BYTES["Encoded instruction bytes"]
        
        INST --> CONVERT
        CONVERT --> REQUEST
        REQUEST --> ENCODE
        ENCODE --> BYTES
    end
```

Sources: [src/enc/xed-encoder-hl.c:26-173](). [include/public/xed/xed-encode.h:232-236]().

## Instruction Formatting and Display

XED provides APIs to format decoded instructions for display in various assembly syntaxes.

### Formatting APIs

The primary formatting functions include:

| Function | Description |
|----------|-------------|
| `xed_format_context()` | Format instruction with specified syntax |
| `xed_format_generic()` | Format using a print info structure |
| `xed_decoded_inst_dump()` | Dump all instruction information |
| `xed_decoded_inst_dump_xed_format()` | Dump in XED's internal format |

Sources: [include/public/xed/xed-decoded-inst-api.h:405-458]().

### Syntax Options

XED supports multiple assembly syntax formats:

- Intel syntax
- AT&T syntax
- XED's internal format

Sources: [include/public/xed/xed-decoded-inst-api.h:428-447]().

## Operand Value Representation

The `xed_operand_values_t` structure is central to both decoding and encoding, storing the values of all operands and instruction fields.

```mermaid
graph TD
    subgraph "Operand Value System"
        OV["xed_operand_values_t<br/>• Field storage<br/>• Mode information<br/>• Operand values"]
        
        subgraph "Field Categories"
            MODE["Machine Mode Fields<br/>• mode (16/32/64)<br/>• smode (stack addr width)<br/>• eosz/easz (effective sizes)"]
            
            REG["Register Fields<br/>• reg0-reg9<br/>• base0/base1<br/>• index<br/>• seg0/seg1"]
            
            MEM["Memory Fields<br/>• mem0/mem1<br/>• disp/disp_width<br/>• scale"]
            
            IMM["Immediate Fields<br/>• uimm0/uimm1<br/>• imm_width<br/>• imm0signed"]
            
            PREFIX["Prefix Fields<br/>• rep<br/>• lock<br/>• seg_ovd"]
        end
        
        OV --> MODE
        OV --> REG
        OV --> MEM
        OV --> IMM
        OV --> PREFIX
    end
```

Sources: [src/common/xed-operand-values-interface.c:32-103](). [datafiles/xed-fields.txt:40-246]().

### Operand Value Access

XED provides numerous functions to access operand values:

| Function | Description |
|----------|-------------|
| `xed_operand_values_get_effective_operand_width()` | Get operand width |
| `xed_operand_values_get_effective_address_width()` | Get address width |
| `xed_operand_values_get_memory_operand_length()` | Get memory access size |
| `xed_operand_values_get_branch_displacement_int64()` | Get branch displacement |
| `xed_operand_values_get_immediate_int64()` | Get immediate value |
| `xed_operand_values_has_memory_displacement()` | Check for memory displacement |
| `xed_operand_values_has_branch_displacement()` | Check for branch displacement |
| `xed_operand_values_has_immediate()` | Check for immediate |

Sources: [src/common/xed-operand-values-interface.c:133-303](). [src/common/xed-operand-values-interface.c:537-574]().

### Operand Value Modification

For encoding or modifying decoded instructions, XED provides functions to set operand values:

| Function | Description |
|----------|-------------|
| `xed_operand_values_set_effective_operand_width()` | Set operand width |
| `xed_operand_values_set_effective_address_width()` | Set address width |
| `xed_operand_values_set_memory_operand_length()` | Set memory access size |
| `xed_operand_values_set_branch_displacement()` | Set branch displacement |
| `xed_operand_values_set_memory_displacement()` | Set memory displacement |
| `xed_operand_values_set_immediate_signed()` | Set signed immediate |
| `xed_operand_values_set_immediate_unsigned()` | Set unsigned immediate |

Sources: [src/common/xed-operand-values-interface.c:665-792](). [src/dec/xed-decoded-inst.c:777-824]().

## Integration with Instruction Database

The runtime APIs interact with XED's instruction database through the `xed_inst_t` structure, which provides static information about each instruction class.

```mermaid
graph TD
    subgraph "Runtime and Database Integration"
        DECODED["xed_decoded_inst_t"]
        
        INST["xed_inst_t<br/>• Static instruction information<br/>• Operand templates<br/>• Attributes"]
        
        ICLASS["xed_iclass_enum_t<br/>Instruction class enumeration"]
        
        CATEGORY["xed_category_enum_t<br/>Instruction category"]
        
        EXTENSION["xed_extension_enum_t<br/>ISA extension"]
        
        ISA_SET["xed_isa_set_enum_t<br/>ISA feature set"]
        
        DECODED --> INST
        INST --> ICLASS
        INST --> CATEGORY
        INST --> EXTENSION
        INST --> ISA_SET
    end
```

Sources: [include/public/xed/xed-decoded-inst-api.h:46-72](). [src/dec/xed-decoded-inst.c:55-69]().

## Conclusion

XED's runtime APIs provide a comprehensive set of functions for decoding, analyzing, and encoding x86 instructions. The APIs are designed around two primary data structures: `xed_decoded_inst_t` for decoding and analysis, and `xed_encoder_request_t` for encoding. These structures share an underlying implementation through the `xed_operand_values_t` structure, which stores all operand and field values.

The decoding APIs allow applications to convert raw instruction bytes into a structured representation that can be queried for various properties, including operands, flags, and instruction attributes. The encoding APIs allow applications to generate instruction bytes from a structured representation, either through a low-level interface or a higher-level interface.

XED also provides formatting APIs to display decoded instructions in various assembly syntaxes, making it useful for disassemblers and debuggers.

---

