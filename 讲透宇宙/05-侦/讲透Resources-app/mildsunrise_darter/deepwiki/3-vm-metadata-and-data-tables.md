<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · page 3 VM Metadata and Data Tables · fetched 2026-11-16 -->

# VM Metadata and Data Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/constants.py](darter/constants.py)
- [darter/data/class_ids.json](darter/data/class_ids.json)

</details>



The purpose of this page is to provide a high-level overview of the static constants, class identifier tables, base object mappings, and runtime architecture offsets that drive the parsing of Dart VM snapshots in `darter`. 

Because this is a parent page, it summarizes the core metadata structures and links out to detailed child pages for deeper implementation mechanics.

Sources: [darter/constants.py:1-112]()

---

## 3.1 Constants and Class IDs

The parsing engine relies on a set of compile-time constants, magic numbers, version hashes, and class identifier (CID) lists defined in `darter/constants.py` and stored as JSON artifacts under `darter/data/`. 

Key elements include:
- **Version & Magic Values**: `EXPECTED_VERSION` and `MAGIC_VALUE` (`0xdcdcf5f5`) used for header validation [darter/constants.py:7-9]().
- **Class IDs (`kClassId`)**: Loaded from `darter/data/class_ids.json`, establishing the numerical ordering and names of Dart VM classes (e.g., `Object`, `Class`, `Function`, `Instance`) [darter/constants.py:16-21]().
- **Snapshot Kinds (`kKind`)**: Defines the target snapshot variety (`kFull`, `kFullJIT`, `kFullAOT`, `kMessage`, `kNone`) [darter/constants.py:41-49]().
- **Architecture Entry Offsets (`kEntryOffsets`)**: Maps monomorphic and polymorphic dispatch offsets per architecture (`ia32`, `x64`, `arm`, `arm64`, `dbc`) for JIT and AOT modes [darter/constants.py:77-98]().

For details, see [Constants and Class IDs](#3.1).

```mermaid
graph TD
  A["MetadataEntryPoint"] --> B["darter/constants.py"]
  B --> C["EXPECTED_VERSION"]
  B --> D["kClassId"]
  B --> E["kKind"]
  B --> F["kEntryOffsets"]
  D --> G["darter/data/class_ids.json"]
```
Sources: [darter/constants.py:1-112](), [darter/data/class_ids.json:1-1]()

---

## 3.2 Base Objects

During heap initialization, the parser sets up pre-allocated references and stub structures known as base objects. These include stub code lists (`kStubCodeList`), cached inline cache (IC) data arrays, argument descriptors, and predefined base entries that mirror the Dart VM's internal bootstrap process.

For details, see [Base Objects](#3.2).

```mermaid
graph TD
  A["BaseObjectInitialization"] --> B["darter/constants.py"]
  B --> C["kStubCodeList"]
  B --> D["kCachedDescriptorCount"]
  B --> E["kCachedICDataArrayCount"]
```
Sources: [darter/constants.py:62-72]()

---

## 3.3 Runtime Offsets and Type Data

`darter` uses derived runtime offsets (`runtime_offsets.json`) and type structure data to accurately traverse heap layouts across varying Dart SDK versions. These tables are generated via auxiliary pipelines and Jupyter notebooks (`type_data_parsing.ipynb`) that inspect target VM header files and binaries.

For details, see [Runtime Offsets and Type Data](#3.3).

```mermaid
graph TD
  A["RuntimeTypePipeline"] --> B["darter/constants.py"]
  B --> C["kRuntimeOffsets"]
  C --> D["darter/data/runtime_offsets.json"]
```
Sources: [darter/constants.py:65-66]()

---

