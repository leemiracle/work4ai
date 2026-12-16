<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · page 5 Technical Reference · fetched 2026-11-16 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [address.hh](address.hh)
- [blc.vcxproj](blc.vcxproj)
- [blc.vcxproj.filters](blc.vcxproj.filters)
- [cast.cc](cast.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This document provides advanced technical details for understanding the internal workings of the blc decompiler plugin system. It covers low-level data structures, algorithms, and implementation details required for developers who need to understand or modify the plugin's core functionality.

For basic usage information, see [Getting Started](#2). For architectural overview, see [Core Architecture](#3). For development setup, see [Development](#4).

## Low-Level Data Structures

### Address Management System

The plugin implements a sophisticated address management system that handles multiple address spaces and provides unique identification for operations and memory locations.

#### Address and AddressSpace Classes

The fundamental `Address` class represents a location in an address space with an offset:

```mermaid
classDiagram
    class Address {
        +AddrSpace* base
        +uintb offset
        +Address(AddrSpace* id, uintb off)
        +bool isInvalid()
        +int4 getAddrSize()
        +bool isBigEndian()
        +AddrSpace* getSpace()
        +uintb getOffset()
    }
    
    class SeqNum {
        +Address pc
        +uintm uniq
        +uintm order
        +SeqNum(Address a, uintm b)
        +Address getAddr()
        +uintm getTime()
        +uintm getOrder()
    }
    
    class Range {
        +AddrSpace* spc
        +uintb first
        +uintb last
        +Range(AddrSpace* s, uintb f, uintb l)
        +bool contains(Address addr)
    }
    
    class RangeList {
        +set~Range~ tree
        +void insertRange(AddrSpace* spc, uintb first, uintb last)
        +void removeRange(AddrSpace* spc, uintb first, uintb last)
        +bool inRange(Address addr, int4 size)
    }
    
    Address --> AddrSpace
    SeqNum --> Address
    Range --> AddrSpace
    RangeList --> Range
```

The `SeqNum` class extends addressing to provide unique identification for PcodeOps within basic blocks, combining address, time, and order fields for precise operation sequencing.

Sources: [address.hh:46-169]()

#### Address Space Types and Constants

The system supports multiple address space types through specialized constants and utility functions:

```mermaid
graph TD
    ADDRESS_CONSTANTS["Address Constants"] --> SPACE_TYPES["Address Space Types"]
    SPACE_TYPES --> CONSTANT_SPACE["IPTR_CONSTANT<br/>Constant values"]
    SPACE_TYPES --> JOIN_SPACE["IPTR_JOIN<br/>Joined memory locations"]
    SPACE_TYPES --> REGULAR_SPACE["Regular spaces<br/>RAM, registers, etc."]
    
    ADDRESS_CONSTANTS --> UTILITY_FUNCS["Utility Functions"]
    UTILITY_FUNCS --> CALC_MASK["calc_mask(size)<br/>Byte masks"]
    UTILITY_FUNCS --> SIGN_EXTEND["sign_extend(val, bit)<br/>Sign extension"]
    UTILITY_FUNCS --> BYTE_SWAP["byte_swap(val, size)<br/>Endian conversion"]
```

Sources: [address.hh:455-578]()

## XML Processing and Marshaling

### Packed XML Format Parser

The plugin processes binary XML data from Ghidra using a custom packed format parser implemented in the `xml_tree.cc` module.

#### XML Element Structure

```mermaid
classDiagram
    class XmlElement {
        +uint32_t tag
        +vector~XmlAttribute*~ attributes
        +XmlList children
        +~XmlElement()
        +string getContent()
        +void addChild(XmlElement* el)
        +void addAttribute(XmlAttribute* attr)
    }
    
    class XmlAttribute {
        +uint32_t id
        +uint8_t type
        +uint64_t val
        +string content
        +XmlAttribute(uint32_t i, uint8_t t, uint64_t v)
        +XmlAttribute(uint32_t i, uint8_t t, string s)
        +string getContent()
    }
    
    XmlElement --> XmlAttribute
    XmlElement --> XmlElement : children
```

#### Packed Format Decoding

The XML parser implements Ghidra's `PackedFormat` protocol for efficient binary XML transmission:

```mermaid
flowchart TD
    PACKED_DATA["Packed Binary Data"] --> PARSE_HEADER["Parse Header Byte"]
    PARSE_HEADER --> CHECK_TAG["Check Tag Type"]
    
    CHECK_TAG --> ELEMENT_START["ELEMENT_START<br/>Create XmlElement"]
    CHECK_TAG --> ELEMENT_END["ELEMENT_END<br/>Close element"]
    CHECK_TAG --> ATTRIBUTE["ATTRIBUTE<br/>Parse attribute"]
    
    ELEMENT_START --> PARSE_ID["Parse Element ID"]
    PARSE_ID --> RECURSIVE_PARSE["Recursive Parse<br/>Children"]
    
    ATTRIBUTE --> ATTR_TYPE["Parse Attribute Type"]
    ATTR_TYPE --> BOOLEAN["TYPECODE_BOOLEAN"]
    ATTR_TYPE --> SIGNED_INT["TYPECODE_SIGNEDINT_*"]
    ATTR_TYPE --> UNSIGNED_INT["TYPECODE_UNSIGNEDINT"]
    ATTR_TYPE --> STRING["TYPECODE_STRING"]
    ATTR_TYPE --> ADDRESS_SPACE["TYPECODE_ADDRESSSPACE"]
```

The core parsing logic handles multiple data types with specific encoding schemes:

- **Boolean values**: Single bit encoding
- **Integers**: Variable-length with sign information  
- **Strings**: Length-prefixed UTF-8 data
- **Address spaces**: Special encoding for memory references

Sources: [xml_tree.cc:469-609]()

### Element and Attribute Mapping

The system maintains extensive mapping tables for XML elements and attributes, enabling efficient lookup and debugging:

```mermaid
graph LR
    ELEMENT_MAP["Element Map<br/>el_map"] --> ELEMENT_IDS["Element IDs<br/>11: addr<br/>115: ast<br/>116: function"]
    ATTRIBUTE_MAP["Attribute Map<br/>attr_map"] --> ATTR_IDS["Attribute IDs<br/>14: name<br/>19: size<br/>20: space"]
    
    ELEMENT_IDS --> XML_PARSING["XML Parsing Logic"]
    ATTR_IDS --> XML_PARSING
    XML_PARSING --> GHIDRA_DATA["Ghidra Data Structures"]
```

Sources: [xml_tree.cc:36-253]()

## Action System Architecture

### Action Hierarchy and Execution

The decompilation process is orchestrated through a sophisticated action system that applies transformations in a controlled manner.

#### Core Action Classes

```mermaid
classDiagram
    class Action {
        +uint4 flags
        +uint4 status
        +uint4 breakpoint
        +string name
        +string basegroup
        +int4 count_tests
        +int4 count_apply
        +Action(uint4 f, string nm, string g)
        +virtual int4 apply(Funcdata data)
        +int4 perform(Funcdata data)
        +void reset(Funcdata data)
    }
    
    class ActionGroup {
        +vector~Action*~ list
        +vector~Action*~::iterator state
        +void addAction(Action* ac)
        +int4 apply(Funcdata data)
        +Action* getSubAction(string specify)
    }
    
    class ActionPool {
        +vector~Rule*~ allrules
        +vector~Rule*~ perop[CPUI_MAX]
        +void addRule(Rule* rl)
        +int4 processOp(PcodeOp* op, Funcdata data)
        +int4 apply(Funcdata data)
    }
    
    class Rule {
        +uint4 flags
        +string name
        +uint4 breakpoint
        +int4 count_tests
        +int4 count_apply
        +virtual int4 applyOp(PcodeOp* op, Funcdata data)
        +virtual void getOpList(vector~uint4~ oplist)
    }
    
    Action <|-- ActionGroup
    Action <|-- ActionPool
    ActionPool --> Rule
    ActionGroup --> Action
```

#### Action State Management

Actions maintain execution state through a finite state machine:

```mermaid
stateDiagram-v2
    [*] --> status_start
    status_start --> status_breakstarthit : Start breakpoint hit
    status_start --> status_mid : Begin execution
    status_breakstarthit --> status_mid : Continue from breakpoint
    status_mid --> status_repeat : Successful application
    status_mid --> status_actionbreak : Action breakpoint hit
    status_repeat --> status_mid : Continue if repeat enabled
    status_repeat --> status_end : Complete if no repeat
    status_actionbreak --> status_repeat : Continue from action break
    status_end --> [*]
```

Sources: [action.cc:299-362](), [action.cc:505-527]()

### Rule Application System

The `ActionPool` class implements a rule-based transformation system where rules are applied to PcodeOps based on their opcodes:

```mermaid
flowchart TD
    FUNCDATA["Funcdata Function"] --> OP_ITERATOR["PcodeOp Iterator"]
    OP_ITERATOR --> GET_OPCODE["Get Operation Code"]
    GET_OPCODE --> RULE_LOOKUP["Lookup Rules for Opcode<br/>perop[opc]"]
    
    RULE_LOOKUP --> RULE_CHECK["Check Rule Enabled"]
    RULE_CHECK --> APPLY_RULE["Apply Rule to PcodeOp"]
    APPLY_RULE --> SUCCESS["Rule Applied?"]
    
    SUCCESS --> YES_APPLIED["Yes: Increment count<br/>Check breakpoints"]
    SUCCESS --> NO_APPLIED["No: Try next rule"]
    
    YES_APPLIED --> BREAKPOINT_CHECK["Breakpoint Hit?"]
    BREAKPOINT_CHECK --> RETURN_BREAK["Return -1<br/>(partial completion)"]
    BREAKPOINT_CHECK --> CONTINUE["Continue to next rule"]
    
    NO_APPLIED --> NEXT_RULE["Next Rule"]
    CONTINUE --> NEXT_RULE
    NEXT_RULE --> RULE_CHECK
    NEXT_RULE --> NEXT_OP["Next PcodeOp"]
```

Sources: [action.cc:822-888]()

## Type Casting System

### Casting Strategy Implementation

The plugin implements multiple casting strategies for different language semantics through the `CastStrategy` hierarchy.

#### C-Style Casting Strategy

```mermaid
classDiagram
    class CastStrategy {
        +TypeFactory* tlst
        +int4 promoteSize
        +setTypeFactory(TypeFactory* t)
        +bool markExplicitUnsigned(PcodeOp* op, int4 slot)
        +bool markExplicitLongSize(PcodeOp* op, int4 slot)
        +virtual Datatype* castStandard(Datatype* reqtype, Datatype* curtype, bool care_uint_int, bool care_ptr_uint)
    }
    
    class CastStrategyC {
        +int4 localExtensionType(Varnode* vn, PcodeOp* op)
        +int4 intPromotionType(Varnode* vn)
        +bool checkIntPromotionForCompare(PcodeOp* op, int4 slot)
        +bool isSubpieceCast(Datatype* outtype, Datatype* intype, uint4 offset)
        +bool isSextCast(Datatype* outtype, Datatype* intype)
        +bool isZextCast(Datatype* outtype, Datatype* intype)
    }
    
    class CastStrategyJava {
        +Datatype* castStandard(Datatype* reqtype, Datatype* curtype, bool care_uint_int, bool care_ptr_uint)
        +bool isZextCast(Datatype* outtype, Datatype* intype)
    }
    
    CastStrategy <|-- CastStrategyC
    CastStrategy <|-- CastStrategyJava
```

#### Integer Promotion Analysis

The C casting strategy implements sophisticated integer promotion analysis:

```mermaid
graph TD
    VARNODE["Input Varnode"] --> SIZE_CHECK["Size >= promoteSize?"]
    SIZE_CHECK --> NO_PROMOTION["NO_PROMOTION"]
    SIZE_CHECK --> ANALYZE_TYPE["Analyze Data Type"]
    
    ANALYZE_TYPE --> CONSTANT["Constant Value"]
    ANALYZE_TYPE --> EXPLICIT["Explicit Variable"]
    ANALYZE_TYPE --> WRITTEN["Written by Operation"]
    
    CONSTANT --> LOCAL_EXT["localExtensionType()"]
    EXPLICIT --> NO_PROMOTION
    WRITTEN --> OP_ANALYSIS["Operation Analysis"]
    
    OP_ANALYSIS --> INT_AND["CPUI_INT_AND<br/>Check operands"]
    OP_ANALYSIS --> INT_RIGHT["CPUI_INT_RIGHT<br/>Zero extension"]
    OP_ANALYSIS --> INT_SRIGHT["CPUI_INT_SRIGHT<br/>Sign extension"]
    OP_ANALYSIS --> ARITHMETIC["Arithmetic ops<br/>Extension depends on operands"]
    
    LOCAL_EXT --> UNSIGNED_EXT["UNSIGNED_EXTENSION"]
    LOCAL_EXT --> SIGNED_EXT["SIGNED_EXTENSION"]
    LOCAL_EXT --> EITHER_EXT["EITHER_EXTENSION"]
    LOCAL_EXT --> UNKNOWN_PROMOTION["UNKNOWN_PROMOTION"]
```

Sources: [cast.cc:174-243](), [cast.cc:137-172]()

## Build System Architecture

### Multi-Platform Compilation

The build system supports multiple platforms and IDA Pro versions through sophisticated platform detection and configuration.

#### Platform Detection Logic

```mermaid
flowchart TD
    MAKEFILE_START["Makefile Execution"] --> DETECT_PLATFORM["uname | cut -f 1 -d _"]
    DETECT_PLATFORM --> LINUX["Linux"]
    DETECT_PLATFORM --> DARWIN["Darwin (macOS)"]
    
    LINUX --> LINUX_CONFIG["Platform: Linux<br/>PLATFORM_CFLAGS: -D__LINUX__ -D__UNIX__<br/>PLATFORM_LDFLAGS: -shared -s"]
    DARWIN --> DARWIN_CONFIG["Platform: Darwin<br/>PLATFORM_CFLAGS: -D__MAC__ -D__UNIX__<br/>PLATFORM_LDFLAGS: -dynamiclib"]
    
    LINUX_CONFIG --> IDA_PATH_LINUX["IDA Path: /opt/ida-VERSION or /opt/idapro-VERSION"]
    DARWIN_CONFIG --> IDA_PATH_DARWIN["IDA Path: /Applications/IDA Pro VERSION"]
    
    IDA_PATH_LINUX --> EXTENSION_LINUX["Extensions: .so/.plx for 32-bit<br/>64.so/.plx64 for 64-bit"]
    IDA_PATH_DARWIN --> EXTENSION_DARWIN["Extensions: .dylib/.pmc for 32-bit<br/>64.dylib/.pmc64 for 64-bit"]
```

#### Version-Specific Configuration

The build system automatically detects IDA SDK versions and adjusts compilation parameters:

```mermaid
graph LR
    SDK_VERSION["SDK Version Detection<br/>SDKVER"] --> VERSION_6["IDA 6.x<br/>32-bit default"]
    SDK_VERSION --> VERSION_7_PLUS["IDA 7.x+<br/>64-bit default"]
    
    VERSION_6 --> FLAGS_V6["CFLAGS: -m32<br/>LDFLAGS: -m32"]
    VERSION_7_PLUS --> FLAGS_V7["CFLAGS: -D__X64__ -m64<br/>LDFLAGS: -m64"]
    
    FLAGS_V6 --> EXTENSIONS_V6[".plx/.plx64 extensions"]
    FLAGS_V7 --> EXTENSIONS_V7[".so/.dylib extensions"]
```

Sources: [Makefile:1-156]()

### Source File Organization

The build system compiles a comprehensive set of source files organized by functionality:

```mermaid
graph TD
    SOURCES["Source Files (93 files)"] --> CORE_FILES["Core Plugin Files"]
    SOURCES --> GHIDRA_FILES["Ghidra Integration"]
    SOURCES --> UTIL_FILES["Utility Components"]
    
    CORE_FILES --> PLUGIN_CC["plugin.cc<br/>IDA plugin interface"]
    CORE_FILES --> RUN_CC["run.cc<br/>Execution engine"]
    CORE_FILES --> AST_CC["ast.cc<br/>AST processing"]
    
    GHIDRA_FILES --> IDA_ARCH_CC["ida_arch.cc<br/>Architecture adaptation"]
    GHIDRA_FILES --> IDA_SCOPE_CC["ida_scope.cc<br/>Symbol management"]
    GHIDRA_FILES --> XML_TREE_CC["xml_tree.cc<br/>XML processing"]
    
    UTIL_FILES --> ACTION_CC["action.cc<br/>Action system"]
    UTIL_FILES --> CAST_CC["cast.cc<br/>Type casting"]
    UTIL_FILES --> ADDRESS_CC["address.cc<br/>Address management"]
```

Sources: [Makefile:75-93](), [blc.vcxproj:152-242]()

---

