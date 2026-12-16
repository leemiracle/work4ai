<!-- source: DeepWiki mcp.deepwiki.com · repo d3v1l401/FindCrypt-Ghidra · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)
- [README.md](README.md)
- [Utils/FCExporter/FCExporter/Main.cpp](Utils/FCExporter/FCExporter/Main.cpp)
- [findcrypt_ghidra/database.d3v](findcrypt_ghidra/database.d3v)

</details>



## Purpose and Scope

This page provides precise technical definitions for key terms, data structures, classes, and domain concepts used across the FindCrypt-Ghidra codebase. It serves as a centralized reference linking human-readable project terminology directly to their underlying code implementations, database structures, and Ghidra API integrations.

Sources: [`README.md:1-99`](), [`Utils/FCExporter/FCExporter/Main.cpp:1-163`](), [`FindCrypt.java:1-137`]()

---

## Core Artifacts and Format Terms

### `.d3v`
The custom binary signature database file format utilized by FindCrypt-Ghidra to store cryptographic constants, magic numbers, S-boxes, and initialization vectors [README.md:39-42](). Serialized via `DbManager` [Utils/FCExporter/FCExporter/Main.cpp:12-122](), the file begins with a 4-byte magic number followed by a 2-byte item counter, then sequences of variable-length entries containing algorithm names, compression flags, element sizes, and payload data [Utils/FCExporter/FCExporter/Main.cpp:33-111]().

Sources: [`README.md:39-42`](), [`Utils/FCExporter/FCExporter/Main.cpp:12-122`](), [`findcrypt_ghidra/database.d3v:1-31`]()

### `MAGIC`
The 32-bit signature header constant defined as `0xD3010401` [Utils/FCExporter/FCExporter/Main.cpp:10-10](). Written in big-endian or serialized format at the very beginning of every `database.d3v` archive to validate file integrity upon loading [Utils/FCExporter/FCExporter/Main.cpp:39-42]().

Sources: [`Utils/FCExporter/FCExporter/Main.cpp:1-10`](), [`Utils/FCExporter/FCExporter/Main.cpp:33-47`]()

### Sparse vs. Non-Sparse Constants
* **Sparse Constants (`sparse_consts`):** Cryptographic constant arrays that contain gaps, specific layout constraints, or are processed with specific structural spacing [Utils/FCExporter/FCExporter/Main.cpp:130-140]().
* **Non-Sparse Constants (`non_sparse_consts`):** Dense cryptographic byte sequences, tables, and round constants (e.g., AES sub-keys, SHA hash initial values) iterated during database creation [Utils/FCExporter/FCExporter/Main.cpp:144-154]().

Sources: [`Utils/FCExporter/FCExporter/Main.cpp:130-154`]()

```mermaid
graph TD
    A["MainEntry"] -->|Calls| B["DbManager"]
    B -->|Writes MAGIC 0xD3010401| C["database.d3v"]
    B -->|Iterates sparse_consts| D["AddEntry"]
    B -->|Iterates non_sparse_consts| D
    D -->|Optional Zlib Compress| C
```
*Sources: [`Utils/FCExporter/FCExporter/Main.cpp:10-154`]*

---

## Scanning and Heuristic Terms

### Detection Rate & Detectable Constants
The operational metric representing the breadth of the database signature set. FindCrypt-Ghidra maintains signatures for **79 algorithms** comprising **122 detectable constants** spanning raw primitives, elliptic curves, stream ciphers, block ciphers, hash functions, and compression routines [README.md:42-61]().

Sources: [`README.md:42-61`]()

### Sub-Constants
Fragmented or smaller constituent parts of larger cryptographic constants (e.g., partial round keys or block subsets). The scanning engine evaluates these using heuristics like `SKIP_SMALLER_SUB_CONSTANTS` and `DETECT_THRESHOLD` to prevent false positives while identifying partial matches in stripped binaries [README.md:1-98](), [`FindCrypt.java:1-137`]().

Sources: [`README.md:1-99`](), [`FindCrypt.java:1-137`]()

---

## Code Architecture and UI Terms

### `WorksetManager`
The subsystem responsible for managing remote repository synchronization, local state checks, and version verification for the database and script components against GitHub [README.md:64-82](), [`FindCrypt.java:1-137`].

Sources: [`README.md:64-82`](), [`FindCrypt.java:1-137`]()

### `FoundCryptoEntry` / `ResultRow`
Internal data structures and classes within `FindCrypt.java` used to encapsulate a positive memory match, storing metadata such as the matched algorithm name, memory address, constant type, and associated confidence metrics [README.md:1-38](), [`FindCrypt.java:1-137`].

Sources: [`README.md:1-38`](), [`FindCrypt.java:1-137`]()

### `TableChooserDialog` / `GuiHandler`
Ghidra API integration components [README.md:32-38](), [`FindCrypt.java:1-137`]. `TableChooserDialog` renders the interactive results grid containing detected crypto references, allowing analysts to jump directly to disassembled memory addresses, while `GuiHandler` manages the popup lifecycle and table column bindings.

Sources: [`README.md:32-38`](), [`FindCrypt.java:1-137`]()

```mermaid
graph TD
    A["FindCrypt.java (run)"] -->|Scans Memory| B["FoundCryptoEntry"]
    B -->|Populates Rows| C["GuiHandler"]
    C -->|Instantiates| D["TableChooserDialog"]
    D -->|User Interaction| E["Ghidra Disassembler Window"]
```
*Sources: [`README.md:32-38`]*

---

## Cryptographic Domain Terms

### S-box (Substitution Box)
A fundamental component of symmetric key algorithms (such as AES, Blowfish, Camellia, and GOST) that performs substitution operations [README.md:54-58](). FindCrypt-Ghidra detects these via fixed byte permutations stored in `non_sparse_consts` [Utils/FCExporter/FCExporter/Main.cpp:144-154]().

Sources: [`README.md:54-58`](), [`Utils/FCExporter/FCExporter/Main.cpp:144-154`]()

### IV (Initialization Vector)
A fixed-size input used in conjunction with a secret key for encryption conforming to modes of operation. Common IVs and salt constants are indexed within the `.d3v` database to flag cipher setup routines [README.md:42-61]().

Sources: [`README.md:42-61`]()

### `ge25519` (Curve25519 Group Elements)
Elliptic curve constants associated with high-speed elliptic curve cryptography (Donna32 / EC25519) [README.md:49-50](). These scalar multiplication tables and base point coordinates are tracked under sparse/non-sparse signature definitions [Utils/FCExporter/FCExporter/Main.cpp:130-154]().

Sources: [`README.md:49-50`](), [`Utils/FCExporter/FCExporter/Main.cpp:130-154`]()