<!-- source: DeepWiki mcp.deepwiki.com · repo tobefuturer/restore-symbol · page 4 Symbol Processing System · fetched 2026-11-16 -->

# Symbol Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/RSScanMethodVisitor.m](source/RSScanMethodVisitor.m)
- [source/RSSymbol.m](source/RSSymbol.m)
- [source/RSSymbolCollector.m](source/RSSymbolCollector.m)

</details>



## Purpose and Scope

The Symbol Processing System manages the collection, representation, and binary generation of symbols for injection into Mach-O binaries. This system bridges the gap between symbol sources (JSON files, Objective-C runtime analysis) and the binary format required for Mach-O symbol table restoration.

This document covers the core symbol processing components. For information about the main binary modification engine, see [Core Symbol Restoration Engine](#3). For details about IDA Pro integration and external tool workflows, see [External Tool Integration](#5).

## System Architecture

The Symbol Processing System consists of three primary components that work together in a processing pipeline:

### Symbol Processing Pipeline

```mermaid
flowchart TD
    JSONSource["JSON Symbol Files<br/>(IDA Pro output)"] --> RSSymbol["RSSymbol<br/>symbolsWithJson:"]
    OCSource["Objective-C Methods<br/>(Runtime analysis)"] --> RSScanMethodVisitor["RSScanMethodVisitor<br/>visitClassMethod:<br/>visitInstanceMethod:"]
    
    RSSymbol --> RSSymbolCollector["RSSymbolCollector<br/>addSymbol:<br/>addSymbols:"]
    RSScanMethodVisitor --> RSSymbolCollector
    
    RSSymbolCollector --> BinaryGen["generateAppendStringTable:<br/>appendSymbolTable:"]
    BinaryGen --> StringTable["NSData*<br/>String Table"]
    BinaryGen --> SymbolTable["NSData*<br/>Symbol Table (nlist)"]
    
    StringTable --> MachO["Mach-O Binary<br/>LC_SYMTAB update"]
    SymbolTable --> MachO
```

Sources: [source/RSSymbol.m:14-36](), [source/RSScanMethodVisitor.m:75-100](), [source/RSSymbolCollector.m:30-42](), [source/RSSymbolCollector.m:45-94]()

## Core Components

### RSSymbol - Symbol Data Model

The `RSSymbol` class represents individual symbols with two primary properties:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `NSString*` | Symbol name (e.g., "+[ClassName methodName]") |
| `address` | `uint64` | Memory address of the symbol |

The class provides factory methods for creation and JSON deserialization:
- `symbolWithName:address:` - Creates individual symbols
- `symbolsWithJson:` - Batch creation from JSON data with `RS_JSON_KEY_SYMBOL_NAME` and `RS_JSON_KEY_ADDRESS` keys

### RSSymbolCollector - Aggregation and Binary Generation

The `RSSymbolCollector` maintains a `NSMutableArray` of `RSSymbol` instances and provides the critical binary generation functionality:

```mermaid
graph TB
    RSSymbolCollector["RSSymbolCollector"] --> symbols["_symbols<br/>NSMutableArray<RSSymbol*>"]
    RSSymbolCollector --> machOFile["_machOFile<br/>CDMachOFile*"]
    
    addSymbol["addSymbol:"] --> symbols
    addSymbols["addSymbols:"] --> symbols
    
    symbols --> generateTables["generateAppendStringTable:<br/>appendSymbolTable:"]
    machOFile --> generateTables
    
    generateTables --> stringTable["String Table<br/>NSData*"]
    generateTables --> symbolTable["Symbol Table<br/>nlist/nlist_64"]
    
    generateTables --> n_sectForAddress["n_sectForAddress:<br/>Section index calculation"]
```

The binary generation process at [source/RSSymbolCollector.m:45-94]() handles:
- 32-bit vs 64-bit ABI detection
- ARM Thumb instruction handling (address bit masking)
- Mach-O nlist structure population
- Section index calculation for symbol addresses

### RSScanMethodVisitor - Objective-C Method Extraction

The `RSScanMethodVisitor` extends the class-dump visitor pattern to extract Objective-C method symbols:

```mermaid
graph TB
    CDVisitor["CDVisitor<br/>(class-dump base)"] --> RSScanMethodVisitor["RSScanMethodVisitor"]
    
    RSScanMethodVisitor --> context["_context<br/>CDOCProtocol*"]
    RSScanMethodVisitor --> collector["_collector<br/>RSSymbolCollector*"]
    
    willVisitClass["willVisitClass:"] --> setContext["setContext:"]
    willVisitCategory["willVisitCategory:"] --> setContext  
    willVisitProtocol["willVisitProtocol:"] --> setContext
    
    setContext --> context
    
    visitClassMethod["visitClassMethod:"] --> getCurrentClassName["getCurrentClassName"]
    visitInstanceMethod["visitInstanceMethod:"] --> getCurrentClassName
    
    getCurrentClassName --> context
    getCurrentClassName --> symbolName["+[ClassName method]<br/>-[ClassName method]"]
    
    symbolName --> RSSymbol["RSSymbol<br/>symbolWithName:address:"]
    RSSymbol --> addSymbol["collector addSymbol:"]
```

The visitor handles three Objective-C constructs:
- Classes: `CDOCClass` - produces `+[ClassName method]` and `-[ClassName method]`
- Categories: `CDOCCategory` - produces `+[ClassName(CategoryName) method]` format
- Protocols: `CDOCProtocol` - uses protocol name directly

Sources: [source/RSScanMethodVisitor.m:47-73](), [source/RSScanMethodVisitor.m:75-100]()

## Data Flow and Integration Points

### Symbol Sources Integration

```mermaid
flowchart LR
    IDAScript["ida_search_block.py"] --> JSONFile["JSON Symbol File"]
    ObjectiveCRuntime["Objective-C Runtime<br/>CDClassDump analysis"] --> RSScanMethodVisitor["RSScanMethodVisitor"]
    
    JSONFile --> RSSymbol["RSSymbol.symbolsWithJson:"]
    RSScanMethodVisitor --> RSSymbolMethod["RSSymbol instances<br/>(method symbols)"]
    
    RSSymbol --> RSSymbolCollector["RSSymbolCollector"]
    RSSymbolMethod --> RSSymbolCollector
    
    RSSymbolCollector --> BinaryTables["Binary Symbol Tables<br/>nlist + string data"]
    BinaryTables --> RestoreSymbolCore["restore-symbol.m<br/>Mach-O modification"]
```

### Binary Table Generation Process

The `generateAppendStringTable:appendSymbolTable:` method at [source/RSSymbolCollector.m:45-94]() performs several critical operations:

1. **ABI Detection**: Uses `_machOFile.uses64BitABI` to determine structure sizes
2. **String Table Construction**: Concatenates symbol names with null terminators
3. **Symbol Table Construction**: Populates `nlist`/`nlist_64` structures with:
   - `n_strx`: String table offset (original size + new offset)
   - `n_type`: `N_PEXT | N_SECT` (private external symbol in section)
   - `n_sect`: Section index via `n_sectForAddress:`
   - `n_value`: Symbol address (with ARM Thumb bit masking for 32-bit)
   - `n_desc`: ARM Thumb definition flag for 32-bit binaries

4. **Section Index Resolution**: The `n_sectForAddress:` method at [source/RSSymbolCollector.m:96-122]() iterates through `CDLCSegment` load commands to find the containing section for each symbol address.

Sources: [source/RSSymbolCollector.m:45-94](), [source/RSSymbolCollector.m:96-122](), [source/RSSymbol.m:14-36](), [source/RSScanMethodVisitor.m:35-43]()

---

