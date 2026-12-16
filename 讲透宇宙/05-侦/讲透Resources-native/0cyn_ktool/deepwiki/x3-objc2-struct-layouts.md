<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · extra page objc2_* Struct Layouts · fetched 2026-11-16 -->

# objc2_* Struct Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/generator.py](src/ktool/generator.py)
- [src/ktool/structs.py](src/ktool/structs.py)

</details>



This page documents section 3.1.2 of the ktool wiki, focusing on the Objective-C 2.0 runtime structure definitions implemented in `src/ktool/structs.py`. These structures mirror the standard layout used by the modern Apple Objective-C runtime (`objc4`), serving as the underlying blueprint for parsing classes, categories, protocols, methods, instance variables, and properties from Mach-O binary images.

---

## Purpose and Scope

The structures defined in `src/ktool/structs.py` utilize the metaprogramming struct framework provided by `lib0cyn.structs` (similarly to Mach-O load commands and headers). They define the exact byte offsets, types, and fields for runtime entities, enabling `ktool` to unpack raw bytes read from a Mach-O `Slice` into structured Python objects during metadata analysis (`src/ktool/objc.py`).

---

## Core ObjC2 Runtime Structures

All structures inherit from the base `Struct` class supplied by `lib0cyn.structs` [src/ktool/structs.py:15-16] and use platform-aware pointer types like `uintptr_t` to handle both 32-bit and 64-bit address spaces correctly.

### Class and Read-Only Class Data (`_ro`)

*   `objc2_class`: Represents an Objective-C class definition pointing to its metadata, metaclass, method caches, and read-only data (`data` pointer) [src/ktool/structs.py:18-34].
*   `objc2_class_ro`: Represents the read-only class data (`class_ro_t`), containing flags, instance variable layout information, base methods, protocols, ivars, and properties [src/ktool/structs.py:36-64].

```mermaid
classDiagram
    class objc2_class {
        +uintptr_t isa
        +uintptr_t superclass
        +uintptr_t cache
        +uintptr_t vtable
        +uintptr_t info
    }
    class objc2_class_ro {
        +uint32_t flags
        +uint32_t ivar_base_start
        +uint32_t ivar_base_size
        +pad_for_64_bit_only(4) reserved
        +uintptr_t ivar_lyt
        +uintptr_t name
        +uintptr_t base_meths
        +uintptr_t base_prots
        +uintptr_t ivars
        +uintptr_t weak_ivar_lyt
        +uintptr_t base_props
    }
    objc2_class --> objc2_class_ro : "Points to data()"
```
> Diagram 1: Relationship between `objc2_class` and `objc2_class_ro`.

Sources: [src/ktool/structs.py:18-64]()

---

### Methods and Method Lists

Objective-C methods are stored in lists consisting of a header (`objc2_meth_list`) followed by individual entries (`objc2_meth` or relative offset entries depending on the runtime variant).

*   `objc2_meth`: Individual method descriptor containing pointers/offsets to the selector, type encoding string, and implementation (IMP) [src/ktool/structs.py:66-78].
*   `objc2_meth_list_entry`: 32-bit compact method list entry format [src/ktool/structs.py:80-92].
*   `objc2_meth_list`: Method list header specifying entry size and method count [src/ktool/structs.py:94-104].

```mermaid
graph TD
    A["objc2_meth_list"] -->|Contains entrysize & count| B["objc2_meth / objc2_meth_list_entry"]
    B --> C["selector (uintptr_t)"]
    B --> D["types (uintptr_t)"]
    B --> E["imp (uintptr_t)"]
```
> Diagram 2: Method list layout structure.

Sources: [src/ktool/structs.py:66-104]()

---

### Properties and Property Lists

*   `objc2_prop_list`: Property list header containing entry size and count [src/ktool/structs.py:106-116].
*   `objc2_prop`: Individual property descriptor defining the property name and attribute string pointers [src/ktool/structs.py:118-129].

Sources: [src/ktool/structs.py:106-129]()

---

### Protocols and Protocol Lists

*   `objc2_prot_list`: Protocol list wrapper starting with a 64-bit count [src/ktool/structs.py:131-139].
*   `objc2_prot`: Full protocol definition including instance/class method lists, optional methods, properties, and flags [src/ktool/structs.py:141-167].

Sources: [src/ktool/structs.py:131-167]()

---

### Instance Variables (`ivars`)

*   `objc2_ivar_list`: Instance variable list header specifying entry size and count [src/ktool/structs.py:169-179].
*   `objc2_ivar`: Individual ivar descriptor containing offset, name, type encoding, alignment, and size [src/ktool/structs.py:181-194].

Sources: [src/ktool/structs.py:169-194]()

---

### Categories

*   `objc2_category`: Represents an Objective-C category extension, linking methods, protocols, and properties to a target class (`s_class`) [src/ktool/structs.py:196-214].

```mermaid
classDiagram
    class objc2_category {
        +uintptr_t name
        +uintptr_t s_class
        +uintptr_t inst_meths
        +uintptr_t class_meths
        +uintptr_t prots
        +uintptr_t props
    }
```
> Diagram 3: Category runtime struct layout.

Sources: [src/ktool/structs.py:196-213]()

---

