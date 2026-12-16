<!-- source: DeepWiki mcp.deepwiki.com · repo ptresearch/unME11 · page 2 Firmware Parsing Architecture · fetched 2026-11-16 -->

# Firmware Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



The firmware parsing architecture of `unME11` is responsible for ingesting raw Intel ME 11.x firmware images, systematically decoding binary headers, traversing partition tables and directories, validating cryptographic structures, and building an in-memory object graph of partitions, modules, manifests, and metadata extensions. 

The parsing pipeline begins by wrapping the raw binary blob in a `StructReader` instance (`[unME11.py:34-39]()`), which tracks byte offsets and unpacks structured headers using Python's `struct` module. From there, the parser searches for partition markers, extracts code directories, and processes individual firmware components.

Sources: `[unME11.py:1-40]()`

## 2.1 Binary Structure Parsing (StructReader)

The foundation of all binary parsing in `unME11` is the `StructReader` class (`[unME11.py:34-73]()`). It maintains an internal byte array (`ab`), an absolute base offset (`base`), a current cursor offset (`o`), and an endianness specifier (`cE`, defaulting to little-endian `"<"`). `StructReader` provides methods for bounds-checked data slicing (`getData` at `[unME11.py:44-47]()`) and declarative structure unpacking (`read` at `[unME11.py:49-69]()`), which validates unpacked fields against expected constant values or allowed lists.

For comprehensive details on field unpacking conventions, offset tracking, bounds assertions (`sizeLeft` at `[unME11.py:41-42]()`, `done` at `[unME11.py:71-72]()`), and validation helpers like `BitFields` (`[unME11.py:27-29]()`), see [Binary Structure Parsing (StructReader)](#2.1).

Sources: `[unME11.py:27-73]()`

## 2.2 Flash Partition Table (FPT)

Intel ME 11 firmware images are organized around the Flash Partition Table, located by scanning the image for the `$FPT` magic marker. The FPT parser identifies the `FPT_HEADER` and iterates through the `FPT_Entry` array to locate distinct firmware regions and partitions (such as `FTPR`, `NFTP`, `RBEP`, etc.). 

Each entry defines a partition's name, offset, length, and attributes (e.g., `FPT_AREATYPE_CODE` at `[unME11.py:130]()`). The parsing logic extracts these physical regions for subsequent deep-dive analysis. For full details on marker discovery, header layouts, entry structures, and region dumping, see [Flash Partition Table (FPT)](#2.2).

Sources: `[unME11.py:128-133]()`

## 2.3 Code Partition Directory (CPD)

Code and data partitions within the firmware contain a Code Partition Directory (CPD), identified by the `$CPD` marker. The CPD structure consists of a `CPD_HEADER` followed by an array of `CPD_Entry` items that point to individual firmware modules, manifests (`.man`), and metadata (`.met`) blobs.

The CPD parser associates each module entry with its corresponding cryptographic manifest and metadata extensions. For details on CPD marker scanning, header definitions, entry parsing, and module extraction, see [Code Partition Directory (CPD)](#2.3).

Sources: `[unME11.py:17-23]()`

### 2.3.1 Manifests and Cryptographic Verification

Firmware modules in CPD partitions are bound to a `MANIFEST_HEADER` and a `CRYPTO_BLOCK`. These blocks contain RSA public keys, exponents, signatures, and SHA-256 hashes. `unME11` validates these signatures against a built-in array of trusted public key hashes, `aPubKeyHash` (`[unME11.py:74-83]()`).

For details on manifest parsing, cryptographic block layouts, RSA signature verification, and public key hash validation, see [Code Partition Directory (CPD)](#2.3).

Sources: `[unME11.py:74-83]()`

### 2.3.2 Metadata Extensions

Modules and partitions are accompanied by metadata extensions parsed via subclasses of the `Extension` base class (`[unME11.py:148-166]()`). The base class provides standard methods for banner generation (`Banner` at `[unME11.py:152-154]()`), item printing (`PrintItems` at `[unME11.py:156-157]()`), and item loading (`LoadItems` at `[unME11.py:159-166]()`). 

Concrete extension types—such as `System_Info_Ext` (`[unME11.py:176-190]()`)—define specific byte layouts for platform attributes, UMA sizes, and initialization scripts. For a complete list of extension handlers and concrete types, see [Code Partition Directory (CPD)](#2.3).

Sources: `[unME11.py:148-190]()`

## Parsing Architecture Object Graph

Title: "Firmware Parsing Architecture Object Graph"
```mermaid
graph TD
  Image[("FirmwareImageBytes")] -->|PassedTo| StructReader["StructReader"]
  StructReader -->|LocatesMarker| FPT["FlashPartitionTable"]
  FPT -->|Contains| FPTEntry["FPT_Entry"]
  FPTEntry -->|PointsTo| CPD["CodePartitionDirectory"]
  CPD -->|Contains| CPDEntry["CPD_Entry"]
  CPDEntry -->|LinksTo| Module["FirmwareModule"]
  CPDEntry -->|LinksTo| Manifest["MANIFEST_HEADER"]
  CPDEntry -->|LinksTo| Metadata["ExtensionSubclass"]
  Manifest -->|VerifiedAgainst| PubKeyHash["aPubKeyHash"]
  Metadata -->|InheritsFrom| BaseExt["Extension"]
```
Sources: `[unME11.py:34-190]()`

## Parsing Control Flow

Title: "Parsing Control Flow and Class Interactions"
```mermaid
graph LR
  Main["unME11Script"] -->|Init| Globals["Globals"]
  Main -->|WrapBytes| StructReader["StructReader"]
  StructReader -->|UnpackHeader| Header["FPT_CPD_Headers"]
  Header -->|Dispatch| ExtParse["Extension_LoadItems"]
  ExtParse -->|Instantiate| SysInfo["System_Info_Ext"]
  SysInfo -->|Validate| Check["StructReader_done"]
```
Sources: `[unME11.py:17-190]()`

---

