<!-- source: DeepWiki mcp.deepwiki.com · repo rscloura/Doldrums · page 4 Dart Structure Resolution & Output · fetched 2026-11-16 -->

# Dart Structure Resolution & Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/v2_10/Resolver.py](src/v2_10/Resolver.py)
- [src/v2_12/Resolver.py](src/v2_12/Resolver.py)

</details>



The purpose of this section is to provide an overview of how raw deserialized snapshot references and class tables are translated into readable Dart class definitions. Once the snapshot deserialization engine reconstructs the object graph, the structure resolution layer maps these internal VM references into structured Python objects representing classes, functions, fields, types, and strings, subsequently formatting them into recognizable Dart syntax with absolute code offsets.

For detailed information, see the child pages:
- [Resolver Object Model](#4.1)
- [Dump Formatting and Code Offsets](#4.2)

---

## 4.1 Resolver Object Model

The resolver object model bridges low-level snapshot reference IDs to high-level Python classes (`DartClass`, `DartFunction`, `DartType`, `DartField`, `DartString`, and `DartArray`). In version-specific modules such as `src/v2_12/Resolver.py` and `src/v2_10/Resolver.py`, these wrapper classes dereference the snapshot's internal dictionary and reference tables to expose attributes like class names, supertypes, type parameters, interface lists, methods, and field descriptors.

For instance, `DartClass` initializes its metadata by resolving names, supertypes, and collections of interfaces, fields, and functions through auxiliary wrappers [src/v2_12/Resolver.py:6-14](). Similarly, `DartFunction` resolves result types, parameter signatures, and code entry points [src/v2_12/Resolver.py:36-43]().

### Diagram: Resolver Object Model Architecture

```mermaid
graph TD
    Snapshot["Snapshot Reference Table"] --> DartClass["DartClass (src/v2_12/Resolver.py:6-14)"]
    Snapshot --> DartFunction["DartFunction (src/v2_12/Resolver.py:36-43)"]
    Snapshot --> DartType["DartType (src/v2_12/Resolver.py:54-90)"]
    Snapshot --> DartField["DartField (src/v2_12/Resolver.py:94-98)"]
    DartClass --> DartString["DartString (src/v2_12/Resolver.py:103-105)"]
    DartClass --> DartArray["DartArray (src/v2_12/Resolver.py:110-115)"]
```
Sources: `src/v2_12/Resolver.py:6-115`, `src/v2_10/Resolver.py:6-74`

For full technical details, see [Resolver Object Model](#4.1).

---

## 4.2 Dump Formatting and Code Offsets

Once the object model has resolved the class hierarchy, formatting functions implement the `__str__` magic method across `DartClass`, `DartFunction`, and related entities to reconstruct Dart-compatible syntax strings. This includes formatting generic type parameters (`<T>`), inheritance (`extends`), interface implementations (`implements`), field declarations, and method signatures.

Additionally, `DartFunction` computes absolute assembly instruction offsets by combining the base instruction address of the ELF binary with the relative entry point offset retrieved from the deserialized code object [src/v2_12/Resolver.py:42](). These calculated offsets allow reverse engineers to map high-level Dart methods directly to their native machine code addresses within `libapp.so`.

### Diagram: Dump Formatting & Offset Calculation Flow

```mermaid
graph TD
    ClassObj["DartClass.__str__ (src/v2_12/Resolver.py:15-34)"] --> Syntax["Dart Syntax String Generation"]
    FuncObj["DartFunction.__str__ (src/v2_12/Resolver.py:44-52)"] --> OffsetCalc["Code Offset Computation (src/v2_12/Resolver.py:42)"]
    OffsetCalc --> AbsoluteOffset["Absolute Instruction Address"]
    Syntax --> ConsoleOutput["Formatted Class Dump Output"]
    AbsoluteOffset --> ConsoleOutput
```
Sources: `src/v2_12/Resolver.py:15-52`, `src/v2_10/Resolver.py:15-52`

For full technical details, see [Dump Formatting and Code Offsets](#4.2).

---

