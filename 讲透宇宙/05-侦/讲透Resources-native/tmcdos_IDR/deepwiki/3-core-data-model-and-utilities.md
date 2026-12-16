<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · page 3 Core Data Model and Utilities · fetched 2026-11-16 -->

# Core Data Model and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_main.pas](Def_main.pas)
- [Misc.pas](Misc.pas)

</details>



The core data model and utilities layer provides shared type definitions, analysis flags, foundational enumerations, and a robust library of global helper routines that underpin all analysis engines, decompilers, and the VCL user interface shell of IDR [Misc.pas:1-132](), [Def_main.pas:1-122](). 

---

## 3.1 Definition Units (`Def_*`)

The definition units establish the universal vocabulary and metadata structures used across the entire IDR codebase [Def_main.pas:1-221](). At the heart of this system is the `LKind` enumeration, which classifies every recognized Delphi data type—from primitive integers and strings to complex constructs like classes, dynamic arrays, variants, and interfaces [Def_main.pas:24-76](). Accompanying `LKind` is the `TCFlags` set, which flags code blocks, data boundaries, procedure prologues/epilogues, exception handling regions (`cfTry`, `cfFinally`, `cfExcept`), and control flow structures [Def_main.pas:78-112](). Additional structures define binary metadata, including export/import records, segment maps, VMT layouts, and unit headers (`UnitRec`) [Def_main.pas:130-180]().

For deep technical details, structural layouts, and version-specific tables, see [Definition Units (Def_*)](#3.1).

Title: Definition Units Entity Mapping
```mermaid
graph TD
    DefMain["Def_main.pas"] --> LKindEnum["LKind Type System"]
    DefMain --> TCFlagsSet["TCFlags Analysis Flags"]
    DefMain --> StructRecs["Structural Records"]
    
    LKindEnum --> IkTypes["ikInteger, ikClass, ikRecord, ikUString"]
    TCFlagsEnum --> CfFlags["cfCode, cfProcStart, cfTry, cfLoop"]
    StructRecs --> UnitRecStruct["UnitRec (Address Ranges & Names)"]
    StructRecs --> TypeRecStruct["TypeRec (Kind & Adr Bindings)"]
    StructRecs --> ExportStruct["ExportNameRec & ImportNameRec"]
```
*Sources: [Def_main.pas:1-180]()*

---

## 3.2 Misc Helper API

The miscellaneous helper API, centralized primarily within `Misc.pas`, exposes hundreds of global functions responsible for address translation, string formatting, record field resolution, register comparison, and instruction graph navigation [Misc.pas:11-114](). Functions such as `Adr2Pos` and `Pos2Adr` translate between raw file offsets and virtual memory addresses, while type-resolution utilities (`GetRecordField`, `GetTypeKind`, `GetClassField`) query type hierarchies and offset layouts [Misc.pas:15-17](), [Misc.pas:79](), [Misc.pas:112-114](). It also provides robust stack/register context helpers and instruction traversal routines (`GetNearestUpInstruction`, `GetNearestDownInstruction`) that aid both the decompiler and the disassembler layers [Misc.pas:51-57](), [Misc.pas:72-73]().

For detailed function signatures, argument parsing specifications, and navigation workflows, see [Misc Helper API](#3.2).

Title: Misc Helper API Entity Mapping
```mermaid
graph TD
    MiscPas["Misc.pas Utility API"] --> AddrTrans["Address Translation"]
    MiscPas --> TypeResolvers["Type & Field Resolution"]
    MiscPas --> InstNav["Instruction Navigation"]
    
    AddrTrans --> AdrFuncs["Adr2Pos and Pos2Adr"]
    TypeResolvers --> FieldFuncs["GetRecordField, GetClassField, GetTypeKind"]
    InstNav --> NavFuncs["GetNearestUpInstruction and GetNearestDownInstruction"]
```
*Sources: [Misc.pas:11-114]()*

---

## 3.3 Low-level Text and Scan Helpers

Low-level text parsing and file-handling utilities handle C-style string tokenization, formatting (`Scanf`/`Scanf_c`), and drag-and-drop file ingestion support (`UFileDropper`). These routines are frequently invoked during project workspace initialization, symbol importing, and KB signature parsing where fast, lightweight text manipulation is required without heavy VCL overhead.

For comprehensive parsing rules, helper implementation details, and drop-target integration, see [Low-level Text and Scan Helpers](#3.3).

*Sources: [Misc.pas:128-131]()*

---

