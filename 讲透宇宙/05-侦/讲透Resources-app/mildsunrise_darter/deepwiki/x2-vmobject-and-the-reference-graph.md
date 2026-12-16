<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · extra page VMObject and the Reference Graph · fetched 2026-11-16 -->

# VMObject and the Reference Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/core.py](darter/core.py)
- [darter/other.py](darter/other.py)

</details>



## Purpose and Scope
This section covers the representation of parsed Dart VM heap objects via the `VMObject` class in `darter/core.py`. It details how heap objects store their reference IDs, properties, and cluster associations, how base objects and own objects are distinguished, how incoming and outgoing references form a reference graph, and how structural navigation (`describe()` and `locate()`) allows traversing object hierarchies.

---

## 1. VMObject Representation and Classification

The `VMObject` class represents an individual object instantiated from a snapshot cluster [darter/core.py:42-48](). Each object maintains references to its parent snapshot context (`s`), its reference identifier (`ref`), its cluster definition (`cluster`), its parsed fields (`x`), and a list of source references (`src`) [darter/core.py:43-48]().

Objects are categorized into predefined classifications and Class IDs (CIDs) using dedicated helper methods:
- `is_base()` and `is_own()` check whether an object belongs to the preallocated base object set or the snapshot-specific heap using `s.num_base_objects` [darter/core.py:49-52]().
- `is_cid(*names)` matches the object's cluster CID against expected class names defined in `kkClassId` [darter/core.py:53-54]().
- Specialized type checks include `is_array()` (`Array`, `ImmutableArray`) [darter/core.py:55](), `is_string()` (`OneByteString`, `TwoByteString`) [darter/core.py:56](), `is_instance()` [darter/core.py:57-58](), `is_baseobject()` (`BaseObject`) [darter/core.py:59](), and `is_null()` (where `ref == 1`) [darter/core.py:60]().

```mermaid
graph TD
    sub5["VMObject"] --> sub6["__init__(s, ref, cluster, x)"]
    sub5 --> sub7["is_base() / is_own()"]
    sub5 --> sub8["is_cid(*names)"]
    sub5 --> sub9["is_array() / is_string() / is_instance()"]
    sub5 --> sub10["values()"]
```
*Figure 1: VMObject Core Methods and Classifications [darter/core.py:42-72]()*

Sources: [darter/core.py:42-72]()

---

## 2. Reference Graph and Edge Tracking

The reference graph connects snapshot objects through directed edges. While fields parsed into `x` represent outgoing references from an object, incoming references are monitored via the `src` list [darter/core.py:47](). 

Base objects are initialized early and occupy reference indices up to `num_base_objects` [darter/core.py:50](). Objects with `ref == 4` or specific collection types like `GrowableObjectArray` evaluate their internal structures dynamically through `values()`, asserting valid lengths and unwrapping underlying `Mint` lengths and array data [darter/core.py:61-72]().

```mermaid
graph TD
    VMObject[VMObject] -->|has ref & cluster| Snapshot[Snapshot]
    VMObject -->|contains fields| Fields[x dictionary]
    VMObject -->|tracks incoming paths| Sources[src list]
    Snapshot -->|num_base_objects threshold| BaseCheck[is_base() / is_own()]
```
*Figure 2: Reference Graph Integration in Snapshot Parsing [darter/core.py:43-52]() [darter/core.py:143]*

Sources: [darter/core.py:43-52](), [darter/core.py:61-72](), [darter/core.py:143]()

---

## 3. String Representation and Extra Fields

`VMObject` implements string conversion methods to provide readable summaries of heap objects:
- `__str__()` formats objects based on their CID or special states (e.g., base objects, instances, strings) [darter/core.py:73-84]().
- `format_cid(cid)` maps numeric CIDs to names using `kClassId` [darter/core.py:31-32]().
- `unob_string(str)` extracts unobfuscated string values or falls back to raw values [darter/core.py:34]().
- `get_extra_fields()` extracts type-specific details, such as lengths for arrays, targets for `UnlinkedCall`, parameters for `Function`, field offsets and types for `Field`, and URLs for `Library` or `Script` [darter/core.py:85-126]().

Sources: [darter/core.py:31-34](), [darter/core.py:73-126]()

---

## 4. Navigation, `describe()`, and `locate()`

To understand an object's context within the VM, `VMObject` provides structural traversal via `locate()` and `describe()` [darter/core.py:127-156]().

- `describe()` formats full information about an object including its code location path returned by `locate()` [darter/core.py:127-131]().
- `locate()` returns a list of parent objects or positional descriptors, recursively building ancestry paths via `with_next` [darter/core.py:132-156]().
  - For `Code` objects, it inspects `x['owner']`, checks for allocation stubs (`allocation_stub`), or resolves root sources [darter/core.py:138-145]().
  - For `Function` objects, it resolves `ClosureData` parent functions or general owners [darter/core.py:146-149]().
  - For `PatchClass` and `Field`, it traverses origin classes and owners [darter/core.py:150-154]().
  - For `Class`, it terminates the path recursion [darter/core.py:155-156]().

```mermaid
graph TD
    VMObj[VMObject.describe()] --> Loc[VMObject.locate()]
    Loc -->|Is Code CID| CodeCheck[Check owner or allocation_stub]
    Loc -->|Is Function CID| FuncCheck[Check ClosureData or owner]
    Loc -->|Is Field CID| FieldCheck[Check owner]
    Loc -->|Is PatchClass CID| PatchCheck[Check origin_class]
    CodeCheck --> Parent[Parent VMObject]
    FuncCheck --> Parent
    FieldCheck --> Parent
    PatchCheck --> Parent
```
*Figure 3: Ancestry Traversal Pipeline in locate() [darter/core.py:127-156]()*

Sources: [darter/core.py:127-156]()

---

