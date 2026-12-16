<!-- source: DeepWiki mcp.deepwiki.com · repo ptresearch/unME11 · extra page Metadata Extensions · fetched 2026-11-16 -->

# Metadata Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section details the metadata extension parsing subsystem in `unME11`. Intel ME firmware manifests and modules contain extensible metadata blocks (extensions) identified by type IDs. The codebase processes these extensions using an object-oriented design anchored by the `Extension` base class and specialized concrete subclasses like `System_Info_Ext` [unME11.py:148-190]().

---

## Extension Base Class

The `Extension` class [unME11.py:148-167]() serves as the abstract base for all firmware metadata extensions. It standardizes common operations such as formatting extension banners, iterating over structured items, and loading binary payloads using `StructReader`.

- `NAME`: String identifier for the extension type.
- `TYPE`: Numeric identifier corresponding to the extension type field.
- `LIST`: Attribute name storing parsed record lists.
- `Banner(noSize=False)`: Generates a formatted string summary including extension type, name, and item counts [unME11.py:152-154]().
- `PrintItems(flog)`: Iterates and prints loaded extension items to a log file descriptor [unME11.py:156-157]().
- `LoadItems(stR, cls, cnt=None)`: Consumes binary data from a `StructReader` instance (`stR`), instantiating a target class (`cls`) either for a specified count (`cnt`) or until the stream buffer is exhausted [unME11.py:159-166]().

```mermaid
classDiagram
    direction TB
    class Extension {
        +String NAME
        +Int TYPE
        +String LIST
        +Banner(noSize) String
        +PrintItems(flog)
        +LoadItems(stR, cls, cnt)
    }
    class System_Info_Ext {
        +String NAME
        +Int TYPE
        +String LIST
        +Tuple SYSTEM_INFO_EXTENSION
        +__init__(ab)
    }
    Extension <|-- System_Info_Ext : inherits
```
*Sources: [unME11.py:148-190]()*

---

## Concrete Extension Types

### System Info Extension (`System_Info_Ext`)
The `System_Info_Ext` class [unME11.py:176-190]() parses system-level configuration parameters from manifest metadata (Extension Type `0`). It defines the `SYSTEM_INFO_EXTENSION` field mapping structure, which includes:
- `uma_size`: Minimum UMA size required for the SKU in bytes (`L`) [unME11.py:181]().
- `chipset_version`: Chipset version identifier (`L`) [unME11.py:182]().
- `img_default_hash`: SHA-256 hash of the default configuration file (`32s`) [unME11.py:183]().
- `pageable_uma_size`: Size of pageable UMA space in bytes (`L`) [unME11.py:184]().
- Reserved fields for alignment and future expansion (`Q`, `L`) [unME11.py:185-186]().

```mermaid
sequenceDiagram
    participant Main as unME11
    participant Ext as System_Info_Ext
    participant SR as StructReader

    Main->>Ext: __init__(ab)
    Ext->>SR: StructReader(ab)
    SR-->>Ext: stR instance
    Note over Ext,SR: Unpacks SYSTEM_INFO_EXTENSION fields
    Ext->>SR: read(self, SYSTEM_INFO_EXTENSION)
    SR-->>Ext: Populates attributes (uma_size, chipset_version, etc.)
```
*Sources: [unME11.py:34-73](), [unME11.py:148-190]()*

---

## Sources
- [unME11.py:34-73]()
- [unME11.py:148-190]()

---

