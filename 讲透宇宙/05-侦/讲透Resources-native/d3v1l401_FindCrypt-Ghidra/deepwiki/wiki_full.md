# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [FindCrypt.java](FindCrypt.java)
- [LICENSE](LICENSE)
- [Misc/demo.gif](Misc/demo.gif)
- [README.md](README.md)

</details>



FindCrypt Ghidra Edition is a port of Ilfak Guilfanov's signature IDA Pro plugin designed for Ghidra [README.md:6-10](). Written entirely in Java as `FindCrypt.java` [README.md:10](), the tool provides reverse engineers with automated detection of cryptographic constants, hash functions, block and stream ciphers, elliptic curves, and compression algorithms [README.md:45-60]() directly within Ghidra's disassembler [README.md:34](). 

This parent page outlines the repository structure, core components, and governance. For detailed setup instructions, configuration flags (`__FORCE_NO_DBUPDATE`, `__FORCE_NO_SCRIPTUPDATE`), and execution guides, refer to [Installation and Usage](#1.1). For a complete catalog of supported algorithms and constant counts, refer to [Supported Algorithms](#1.2).

```mermaid
graph TD
    Repo["FindCrypt-Ghidra Repository"] --> Script["FindCrypt.java"]
    Repo --> DB["findcrypt_ghidra Directory"]
    Repo --> Exporter["FCExporter C++ Utility"]
    Repo --> Assets["Misc Assets"]

    Script --> |"Loads database.d3v"| DB
    Exporter --> |"Generates database.d3v"| DB
    Assets --> |"Provides resDemo.png / demo.gif"| Doc["Documentation"]
```
Sources: [README.md:1-98]()

## Repository Layout and Components

The codebase is organized into script automation, signature databases, compilation tooling, and media assets. The primary components include:

* **`FindCrypt.java`**: The core Ghidra script containing the memory scanning engine, UI table integration (`TableChooserDialog`), transaction managers, and update checking routines [README.md:21]().
* **`findcrypt_ghidra/`**: The local runtime database directory housing the serialized binary signature file (`database.d3v`) alongside update state tracker files [README.md:22]().
* **`FCExporter/`**: A C++ helper application utilized by developers to compile and serialize constant definitions into the custom `.d3v` format [README.md:62]().
* **`Misc/`**: Contains demonstration GIFs (`demo.gif`) and interface screenshots (`resDemo.png`, `updDemo.png`) used across documentation [README.md:12,37,83].

```mermaid
graph LR
    NL_Project["FindCrypt Ghidra Project"] --> NL_Script["Main Scanner Script"]
    NL_Project --> NL_Storage["Signature Database"]
    NL_Project --> NL_Builder["Exporter Tool"]

    NL_Script ==>|implemented by| CE_Script["FindCrypt.java"]
    NL_Storage ==>|serialized as| CE_DB["findcrypt_ghidra/database.d3v"]
    NL_Builder ==>|compiled via| CE_Exp["FCExporter/"]
```
Sources: [README.md:1-98]()

## Licensing and Contributors

FindCrypt Ghidra Edition is open-source software licensed under the GNU General Public License v3 (GPLv3) [README.md:96, LICENSE:1-134]. Additionally, portions of the project reference cryptographic definitions from Crypto++ (see `Licenses\Crypto++.txt`) [README.md:98]. 

The project was originally created and maintained by `d3vil401`, with significant signature contributions from community developers [README.md:86, CONTRIBUTORS:1-4]:
* Luca Massimiliano Francioni (`d3vil401`) [CONTRIBUTORS:1-1]()
* Pawlos (`pawlos`) [CONTRIBUTORS:2-2]()
* Learath2 (`Learath2`) [CONTRIBUTORS:3-3]()

Sources: [README.md:85-98](), [CONTRIBUTORS:1-3](), [LICENSE:1-134]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Misc/resDemo.png](Misc/resDemo.png)
- [Misc/updDemo.png](Misc/updDemo.png)
- [README.md](README.md)

</details>



### Purpose and Scope
This section details the deployment, execution vectors, and configuration parameters for setting up **FindCrypt-Ghidra**. It covers directory structures for Windows and Linux environments, interactive execution via the Ghidra Script Manager, headless integration, and compile-time control flags such as `__FORCE_NO_DBUPDATE` and `__FORCE_NO_SCRIPTUPDATE` [README.md:1-98]().

---

## Directory Deployment and File Placement

To integrate FindCrypt into a Ghidra instance, two primary components must be positioned correctly within the host filesystem: the main script file (`FindCrypt.java`) and the signature database directory (`findcrypt_ghidra`). 

### Windows Deployment
1. Locate the local Ghidra installation directory (e.g., `E:\Reversing Softwares\ghidra_9.0`) [README.md:18-20]().
2. Move `FindCrypt.java` into the target script repository path: `Ghidra\Features\BytePatterns\ghidra_scripts` [README.md:21]().
3. Move the `findcrypt_ghidra` database folder into the user profile directory: `C:\Users\<username>\` [README.md:22]().
4. Ensure the executing Windows user profile possesses full read and write permissions to `findcrypt_ghidra` for local database caching and update state tracking [README.md:23]().

### Linux Deployment
1. Locate the Ghidra installation root directory (e.g., `~/ghidra`) [README.md:25-27]().
2. Copy `FindCrypt.java` into the script path: `~/ghidra/Features/BytePatterns/ghidra_scripts` [README.md:28]().
3. Place the `findcrypt_ghidra` directory inside the home folder: `~/` (or `$HOME`) [README.md:29]().
4. Confirm standard file system permissions allow the Ghidra process to read and write to `~/findcrypt_ghidra/` [README.md:30]().

```
Sources: [README.md:16-30]()
```

---

## Execution Vectors

FindCrypt can be executed interactively through the graphical user interface or invoked during automated analysis pipelines via headless execution.

### Interactive Execution (Script Manager)
1. Launch Ghidra, open an active project, and load a binary into the disassembler tool [README.md:32-34]().
2. Open the **Script Manager** window from the tool menu (`Window` -> `Script Manager`) [README.md:34]().
3. Search for `FindCrypt.java` in the script filter list [README.md:34]().
4. Double-click the script entry or click the **Run** button [README.md:35](). Upon execution, the scanning engine parses memory blocks, evaluates cryptographic constants, and displays the `GuiHandler` results interface if signatures are matched [README.md:35]().

### Headless Execution
For automated analysis scripts, FindCrypt can be invoked via Ghidra's headless analyzer mode by supplying the script path and parameters through the command line wrapper (`analyzeHeadless`). The engine logs results to standard output and writes detected entries as bookmarks and data types directly into the project database.

```
Sources: [README.md:32-36]()
```

### Diagram: Deployment to Execution Architecture
```mermaid
graph TD
    UserDir["User Home Directory (~/ or C:\Users\user\)"] -->|Contains| DBDir["findcrypt_ghidra/"]
    GhidraDir["Ghidra Installation Root"] -->|Contains| ScriptDir["Features/BytePatterns/ghidra_scripts/"]
    ScriptDir -->|Houses| ScriptFile["FindCrypt.java"]
    
    UserAction["Ghidra Script Manager"] -->|Loads| ScriptFile
    ScriptFile -->|Reads/Writes| DBDir
    ScriptFile -->|Initializes| ScriptEngine["FindCrypt Scan Engine"]
    ScriptEngine -->|Populates| GuiHandler["TableChooserDialog UI"]

    subgraph Code_Entities
        ScriptFile
        ScriptEngine
        GuiHandler
    end

    Sources: [README.md:16-36]()
```

---

## Configuration Flags and Update Controls

FindCrypt integrates an auto-update subsystem managed by `UpdateManager` that synchronizes local state files and prompts users for remote repository updates [README.md:64-82](). Behavior can be modified using internal configuration flags defined within `FindCrypt.java`.

### Database Update Control (`__FORCE_NO_DBUPDATE`)
* **Purpose**: Controls whether the script automatically checks for and downloads newer versions of the signature database (`database.d3v`) from the centralized repository [README.md:64-67]().
* **Default State**: `false` (Auto-update enabled to ensure optimal detection rates) [README.md:66-67]().
* **How to Disable**: Open `FindCrypt.java`, locate `__FORCE_NO_DBUPDATE` (around line 705), and change its boolean value to `true` [README.md:70-71]().

### Script Update Control (`__FORCE_NO_SCRIPTUPDATE`)
* **Purpose**: Controls whether the script checks the repository version against the local runtime version and prompts the user once per session with changelog details when a new release is available [README.md:73-77]().
* **Default State**: `false` (Script update check enabled) [README.md:81]().
* **How to Disable**: Open `FindCrypt.java`, locate `__FORCE_NO_SCRIPTUPDATE` (around line 707), and change its boolean value to `true` [README.md:80-82]().

```
Sources: [README.md:64-84]()
```

### Diagram: Update Manager Configuration Lifecycle
```mermaid
graph TD
    Start["FindCrypt Execution"] --> CheckDB{"__FORCE_NO_DBUPDATE == true?"}
    CheckDB -->|Yes| SkipDB["Bypass Remote DB Check"]
    CheckDB -->|No| FetchDB["UpdateManager Checks GitHub for database.d3v"]
    
    SkipDB --> CheckScript{"__FORCE_NO_SCRIPTUPDATE == true?"}
    FetchDB --> CheckScript
    
    CheckScript -->|Yes| SkipScript["Bypass Script Version Check"]
    CheckScript -->|No| PromptScript["UpdateManager Prompts User Session Once"]
    
    SkipScript --> RunEngine["Proceed to Memory Scanning"]
    PromptScript --> RunEngine

    subgraph Code_Entities
        UpdateManager
        __FORCE_NO_DBUPDATE
        __FORCE_NO_SCRIPTUPDATE
    end

    Sources: [README.md:64-84]()
```

---

## Visual Assets and Reference Artifacts

The repository includes documentation assets under the `Misc/` directory to verify functional deployment and demonstrate the graphical user interface [README.md:12,37,83]().

| File Asset | Description | Target Use |
| :--- | :--- | :--- |
| `Misc/demo.gif` | Animated end-to-end execution walkthrough demonstrating script invocation and results discovery [README.md:12](). | README visualization & repository landing page banner. |
| `Misc/resDemo.png` | Static screenshot of the `TableChooserDialog` (`GuiHandler`) displaying discovered cryptographic algorithms, addresses, and confidence metrics [README.md:37](). | Results window layout reference. |
| `Misc/updDemo.png` | Screenshot of the version prompt dialog generated by `UpdateManager` during remote updates [README.md:83](). | Update notification flow verification. |

```
Sources: [README.md:12,37,83](), [Misc/resDemo.png:1-1](), [Misc/updDemo.png:1-3]()
```

---

# Page: Supported Algorithms

# Supported Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt_ghidra/database.d3v](findcrypt_ghidra/database.d3v)

</details>



## Purpose and Scope
This page provides a comprehensive catalog of the cryptographic algorithm families, primitives, and compression constants detected by the FindCrypt Ghidra Edition engine. The signature database encapsulates **79 cryptographic algorithms** comprising a total of **122 distinct detectable constants** [README.md:39-43](). These constants are serialized into the binary database artifact (`database.d3v`) and matched against memory patterns during script execution.

Sources: [README.md:39-43]()

---

## Algorithm Categories and Catalog
The detectable constants are grouped into seven primary operational families: Raw Primitives, Elliptic Curves, Stream Ciphers, Block Ciphers, Hash Functions, AES Family variants, and Compression algorithms [README.md:45-61]().

| Category | Algorithm Family | Specific Implementations / Identifiers | Sources |
| :--- | :--- | :--- | :--- |
| **Raw Primitives** | Keccak | Keccak (SHA-3), `Keccak_rho8`, `Keccak_rho56`, `KeccakF1600Constants` | [README.md:47-48](), [findcrypt_ghidra/database.d3v:23-28]() |
| **Elliptic Curves** | EC25519 | Donna32, Donna64 | [README.md:49-50]() |
| **Stream Ciphers** | Chacha, Salsa, Sosemanuk | Chacha, Salsa (`Salsa_exp16k`, `Salsa_exp32k`), Sosemanuk (`Sosemanuk_MulTables_B32`, `Sosemanuk_MulTables_B86`) | [README.md:51-52](), [findcrypt_ghidra/database.d3v:1-12]() |
| **Block Ciphers** | General & Lightweight | Blowfish, Camellia, DES, TripleDES, RC2, SHARK, Cast, Square, WAKE, Skipjack, HIGHT, Kalyna (`Kalyna_IS`), LEA (`Lea_delta`), SEED (`SEED_kc`, `SEED_s0`, `SEED_s1`), SCHACAL2 (`SHACAL2_K`), SIMON (`SIMON64_128_3w`), TEA family (`TEA_DELTA`, `TEA_ALTERNATIVE_DELTA`, XTEA, XXTEA) | [README.md:53-54](), [findcrypt_ghidra/database.d3v:1-21]() |
| **Hash Functions** | Message Digests | Whirlpool, MD2, MD4 (`MD4`), MD5 (`MD5`), SHA-1 (`SHA_1`), SHA-256, SHA-384, SHA-512, Tiger, RIPEMD160, HAVAL (`HAVAL`), BLAKE2 | [README.md:55-56](), [findcrypt_ghidra/database.d3v:1-4]() |
| **AES Family** | Rijndael & Variants | AES, RC5/RC6 (`RC5_RC6`), MARS, Twofish, CAST-256, GOST, SAFER | [README.md:57-58](), [findcrypt_ghidra/database.d3v:1-2]() |
| **Compression** | Deflate / ZLib | ZLib | [README.md:59-60]() |

Sources: [README.md:39-61](), [findcrypt_ghidra/database.d3v:1-31]()

---

## Database Signature Identifiers to Code Entities
To bridge natural language algorithm descriptions with the underlying codebase implementation, the mapping between high-level cryptographic families and their literal identifier strings stored inside `database.d3v` is structured below.

### Diagram: Algorithm Category to Binary Database Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_HASH["Hash Algorithms"]
        NL_BLOCK["Block Ciphers"]
        NL_PRIMITIVE["Raw Primitives"]
        NL_STREAM["Stream Ciphers"]
    end

    subgraph CodeEntitySpace["Code Entity Space (.d3v Database Strings)"]
        DB_SHA1["SHA_1"]
        DB_MD5["MD5"]
        DB_TEA["TEA_DELTA"]
        DB_SIMON["SIMON64_128_3w"]
        DB_KECCAK["KeccakF1600Constants"]
        DB_SALSA["Salsa_exp16k"]
        DB_SEED["SEED_kc"]
    end

    NL_HASH --> DB_SHA1
    NL_HASH --> DB_MD5
    NL_BLOCK --> DB_TEA
    NL_BLOCK --> DB_SIMON
    NL_BLOCK --> DB_SEED
    NL_PRIMITIVE --> DB_KECCAK
    NL_STREAM --> DB_SALSA
```
Sources: [README.md:45-61](), [findcrypt_ghidra/database.d3v:1-31]()

---

## Constant Layout and Detection Architecture
The database groups constants into sparse and non-sparse arrays, mapping specific byte sequences or array tables to identifiers parsed by the scanner. 

### Diagram: Detection Heuristics to Signature Structures
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CON_SBOX["Substitution Boxes (S-boxes)"]
        CON_IV["Initialization Vectors (IV)"]
        CON_CONST["Mathematical Constants (Pi, Phi, Roots)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DB_FILE["database.d3v Binary Stream"]
        ENT_SEED["SEED_s0 / SEED_s1"]
        ENT_KALYNA["Kalyna_IS Table"]
        ENT_SOSE["Sosemanuk_MulTables_B32"]
    end

    CON_SBOX --> ENT_SEED
    CON_SBOX --> ENT_KALYNA
    CON_IV --> DB_FILE
    CON_CONST --> ENT_SOSE
    DB_FILE --> ENT_SEED
```
Sources: [README.md:39-63](), [findcrypt_ghidra/database.d3v:1-31]()

---

# Page: The Ghidra Script (FindCrypt.java)

# The Ghidra Script (FindCrypt.java)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)

</details>



This section provides a high-level overview of `FindCrypt.java`, the core Ghidra script that drives the cryptographic signature scanning process. The script acts as the main entry point for the plugin, coordinating configuration, database loading, memory scanning heuristics, results visualization, and update management. 

Because `FindCrypt.java` is structured around distinct subsystems, its internal classes and execution flow are delegated across specialized child pages. Below is an architectural summary of how these components interact within `FindCrypt.java`.

```mermaid
graph TD
    subgraph "Code Entity Space: FindCrypt.java Architecture"
        A["FindCrypt.java (Script Entry Point)"] --> B["WorksetManager"]
        A --> C["UpdateManager"]
        A --> D["Scanning Engine"]
        A --> E["GuiHandler"]
        
        B -->| "Loads Signatures" | F["database.d3v"]
        C -->| "Checks GitHub" | G["Remote Updates & State Files"]
        D -->| "Scans Memory Blocks" | H["Ghidra Memory API"]
        E -->| "Displays Results" | I["TableChooserDialog"]
    end
```
*Sources: [FindCrypt.java:1-137]()*

---

## Subsystem Summary and Child Pages

The functionality within `FindCrypt.java` is partitioned into three major architectural pillars. Each pillar is fully detailed in its respective child page:

### 1. Scanning Engine and Detection Heuristics
The scanning engine implements the core heuristic algorithms used to identify cryptographic constants, S-boxes, and initialization vectors (IVs) within loaded binary memory blocks. It manages the `run()` lifecycle, iterative memory searching, fragmented sub-constant matching, and score thresholds.
* **Key Concepts:** `run()` lifecycle, memory searching, fragmented sub-constant scanning, `DETECT_THRESHOLD`, `SKIP_SMALLER_SUB_CONSTANTS`, and `CRYPT_COUNTER`.
* **For details, see [Scanning Engine and Detection Heuristics](#2.1).**

*Sources: [FindCrypt.java:1-137]()*

### 2. Results UI and Ghidra Integration
Once signatures are matched, the results integration layer is responsible for presenting findings to the analyst and writing annotations back to the Ghidra database. This includes managing interactive tables, creating bookmarks, applying data types within transaction blocks, and supporting headless execution modes.
* **Key Concepts:** `GuiHandler`, `TableChooserDialog`, `ResultRow`, `FoundCryptoEntry`, bookmarks, data type creation transactions, and headless output.
* **For details, see [Results UI and Ghidra Integration](#2.2).**

*Sources: [FindCrypt.java:1-137]()*

### 3. Workset and Update Managers
The workset and update management components oversee initialization tasks, parse local state files, and communicate with GitHub to check for newer script versions, database updates, and changelogs.
* **Key Concepts:** `WorksetManager` initialization, `UpdateManager` remote version/db/changelog checks, and local state files.
* **For details, see [Workset and Update Managers](#2.3).**

*Sources: [FindCrypt.java:1-137]()*

---

## Execution Flow Overview

The following sequence diagram illustrates the high-level execution flow when `FindCrypt.java` is invoked inside the Ghidra Script Manager or via headless execution.

```mermaid
sequenceDiagram
    participant User as "User / Ghidra Script Manager"
    participant FC as "FindCrypt.java"
    participant WM as "WorksetManager"
    participant UM as "UpdateManager"
    participant SE as "Scanning Engine"
    participant UI as "GuiHandler"

    User->>FC: "run()"
    FC->>UM: "Check for updates & state files"
    FC->>WM: "Initialize and load signature database"
    WM-->>FC: "Parsed crypto signatures"
    FC->>SE: "Execute memory scan heuristics"
    SE-->>FC: "Matched crypto entries"
    FC->>UI: "Populate TableChooserDialog & create bookmarks"
    UI-->>User: "Display results UI"
```
*Sources: [FindCrypt.java:1-137]()*

---

# Page: Scanning Engine and Detection Heuristics

# Scanning Engine and Detection Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)
- [findcrypt_ghidra/last_chlog.txt](findcrypt_ghidra/last_chlog.txt)

</details>



The purpose of this page is to document the internal mechanics of the scanning engine within the FindCrypt Ghidra Edition plugin. This includes the execution lifecycle within the `run()` method, memory block iteration, the implementation of fragmented sub-constant scanning, and key detection parameters such as `DETECT_THRESHOLD`, `SKIP_SMALLER_SUB_CONSTANTS`, and `CRYPT_COUNTER`.

Sources: `[FindCrypt.java:1-137]()`, `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

## 1. The `run()` Lifecycle and Execution Flow

When FindCrypt is invoked from Ghidra's Script Manager or headless environment, entry point execution begins within the main plugin script lifecycle. The engine initializes database parsers, loads signature sets, establishes worksets, and iterates through memory regions looking for cryptographic constants.

The lifecycle bridges high-level script execution with low-level memory querying via Ghidra's FlatProgramAPI and Memory interfaces.

```mermaid
graph TD
    Start["Script Execution"] --> Init["FindCrypt.run()"]
    Init --> LoadDb["Load database.d3v"]
    LoadDb --> ParseSigs["Parse Signatures & Sub-Constants"]
    ParseSigs --> ScanMem["Memory Search Loop"]
    ScanMem --> FragScan["Fragmented Sub-Constant Scan"]
    FragScan --> ThresholdCheck{"Match >= DETECT_THRESHOLD?"}
    ThresholdCheck -->|Yes| RecordMatch["Increment CRYPT_COUNTER & Record Entry"]
    ThresholdCheck -->|No| NextBlock["Advance Pointer"]
    RecordMatch --> UI["Display via GuiHandler / TableChooserDialog"]
```
*Figure 1: Scanning engine execution lifecycle mapping natural language steps to code execution flow.*

Sources: `[FindCrypt.java:1-137]()`, `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

## 2. Memory Searching and Fragmented Sub-Constant Scanning

The scanning engine performs linear and block-based searches across the loaded binary's address space. A significant architectural enhancement introduced by contributor Pawlos enables the detection of fragmented constants [findcrypt_ghidra/last_chlog.txt:3-11]().

### Fragmented Constants Logic
Traditional signature scanners require contiguous byte matches for cryptographic constants (such as AES S-boxes or SHA initialization vectors). FindCrypt's fragmented sub-constant scanning handles partial modifications, compiler-induced scattering, or basic obfuscation:
* **Fragment Splitting:** Constants are broken down into smaller sub-constant blocks.
* **Partial Matching:** Even if portions of the algorithm's constants have been altered or obfuscated, the engine evaluates whether enough sub-constants are present within a sliding window to trigger a positive identification [findcrypt_ghidra/last_chlog.txt:6-11]().
* **Trade-off:** This capability increases detection robustness against modified or embedded crypto implementations at the cost of increased scan execution time [findcrypt_ghidra/last_chlog.txt:10-11]().

```mermaid
graph LR
    MemoryBlock["Target Memory Region"] --> Window["Sliding Window"]
    Window --> SubConst1["Sub-Constant A"]
    Window --> SubConst2["Sub-Constant B (Modified)"]
    Window --> SubConst3["Sub-Constant C"]
    SubConst1 --> MatchEngine["Fragmented Evaluation Engine"]
    SubConst2 --> MatchEngine
    SubConst3 --> MatchEngine
    MatchEngine --> Result["Valid Crypto Family Match"]
```
*Figure 2: Memory searching and fragmented sub-constant matching pipeline.*

Sources: `[FindCrypt.java:1-137](), [findcrypt_ghidra/last_chlog.txt:1-15]()`

---

## 3. Detection Tuning Constants and Thresholds

The scanning heuristic relies on several internal configuration parameters and counters to balance false positives against detection rate:

| Parameter / Constant | Role in Detection Engine |
|----------------------|--------------------------|
| `DETECT_THRESHOLD` | Defines the minimum confidence score or matching weight required for a candidate byte sequence to be classified as a known cryptographic primitive. |
| `SKIP_SMALLER_SUB_CONSTANTS` | Optimization flag that bypasses sub-constant checks below a specific byte length, preventing performance degradation on high-frequency noise. |
| `CRYPT_COUNTER` | Tracks the total number of verified cryptographic matches found during the active `run()` lifecycle session, used for summary logging and UI metrics. |

Sources: `[FindCrypt.java:1-137]()`, `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

# Page: Results UI and Ghidra Integration

# Results UI and Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)
- [Misc/resDemo.png](Misc/resDemo.png)

</details>



## Purpose and Scope
This section covers how `FindCrypt-Ghidra` interacts with Ghidra's user interface and core database APIs once cryptographic constants are identified. It details the classes responsible for presenting scan results in a tabular format (`GuiHandler`, `TableChooserDialog`, `ResultRow`, `FoundCryptoEntry`), managing Ghidra bookmarks, executing data type creation within transactional boundaries, and handling headless execution where graphical components are absent.

Sources: `[FindCrypt.java:1-137]()`

---

## UI Architecture: GuiHandler, TableChooserDialog, and Result Entries

When the scanning engine finishes evaluating memory blocks, the results must be communicated to the analyst. The UI subsystem bridges raw memory addresses with Ghidra's workbench tables via specific data holders and dialog managers.

### Key Classes and Roles
- **`GuiHandler`**: Coordinates the presentation layer, deciding whether to spawn an interactive table dialog or log findings directly to the console based on the execution context (GUI vs. headless mode).
- **`TableChooserDialog`**: A Ghidra API component utilized to display a custom table of discovered cryptographic items, allowing analysts to double-click entries to navigate directly to the address in the Listing or Decompiler.
- **`FoundCryptoEntry`**: Represents a raw matched signature instance, tracking the signature name, the matched constant value, the address (`Address`), and metadata.
- **`ResultRow`**: Encapsulates the table row model displayed inside the `TableChooserDialog`, binding columns such as Address, Signature Name, Constant Value, and Description to Ghidra's table renderer.

```mermaid
graph TD
    A["ScanningEngine"] -->| "Found Matches" | B["GuiHandler"]
    B -->| "Interactive Mode" | C["TableChooserDialog"]
    C -->| "Displays" | D["ResultRow"]
    D -->| "Wraps" | E["FoundCryptoEntry"]
    B -->| "Headless Mode" | F["Console Logger"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
*Figure 1: UI Architecture and Result Flow mapping natural language concepts to Ghidra API wrappers.*

Sources: `[FindCrypt.java:1-137]()`

---

## Ghidra Integration: Bookmarks and Data Type Transactions

To make scan results persistent and actionable within a Ghidra project, `FindCrypt-Ghidra` integrates deeply with Ghidra's program modification APIs.

### Bookmarks
For every detected cryptographic constant, the integration layer creates a bookmark at the target address. Bookmarks are categorized under a dedicated category (typically `FindCrypt`) to allow analysts to filter and review findings easily via Ghidra's Bookmark Table.

### Data Type Creation Transactions
Modifying program memory representations—such as defining arrays, structures, or applying specific scalar data types (e.g., `qword`, `dword`, or custom S-box structures)—requires modifying the program database. Because Ghidra enforces strict transactional safety for database modifications, all data type applications and comment injections are wrapped in program transactions:

1. **Transaction Initialization**: A unique transaction ID is acquired via `currentProgram.startTransaction(...)` before any modifications occur.
2. **Data and Comment Application**: Data types are created or applied at the target `Address`, and repetitive comment fields are updated to reflect the signature name (e.g., `AES S-Box`).
3. **Transaction Closure**: The transaction is committed using `currentProgram.endTransaction(txId, true)` to ensure atomic updates to the Ghidra database.

```mermaid
graph TD
    Start["Start Match Processing"] --> OpenTx["currentProgram.startTransaction"]
    OpenTx --> CreateBm["Create Program Bookmark"]
    CreateBm --> ApplyDt["Apply Data Type / Structure"]
    ApplyDt --> SetComm["Set Plate / Repeatable Comment"]
    SetComm --> CloseTx["currentProgram.endTransaction"]
    CloseTx --> End["Complete Integration"]

    subgraph "Ghidra Database Transaction Flow"
    OpenTx
    CreateBm
    ApplyDt
    SetComm
    CloseTx
    end
```
*Figure 2: Transaction lifecycle for database modification and bookmarking.*

Sources: `[FindCrypt.java:1-137]()`

---

## Headless Output and Automation

When executed via Ghidra's headless analyzer mode (e.g., via `analyzeHeadless`), GUI components such as `TableChooserDialog` cannot be instantiated because no window manager is present. 

- **Execution Detection**: The integration layer inspects the runtime environment to determine if a headless analyzer is active.
- **Fallback Logging**: Instead of opening a table dialog, `GuiHandler` switches to a structured logging format, printing every `FoundCryptoEntry` directly to standard output with its absolute address, signature category, and matched constant name.
- **Persistence**: Bookmarks and data type transactions are still executed normally in headless mode, ensuring that batch-processed binaries retain all annotations when subsequently opened in the full Ghidra GUI.

Sources: `[FindCrypt.java:1-137]()`

---

# Page: Workset and Update Managers

# Workset and Update Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)
- [findcrypt_ghidra/last_chlog.txt](findcrypt_ghidra/last_chlog.txt)
- [findcrypt_ghidra/last_update.txt](findcrypt_ghidra/last_update.txt)
- [findcrypt_ghidra/script_update.txt](findcrypt_ghidra/script_update.txt)

</details>



## Purpose and Scope
This section covers the architecture and implementation of the `WorksetManager` and `UpdateManager` components within FindCrypt-Ghidra. The `WorksetManager` handles local directory initialization and signature database resolution, while the `UpdateManager` manages remote version interrogation, database/script synchronization against GitHub, and the parsing of local version state files.

Sources: `FindCrypt.java:1-137`(), `findcrypt_ghidra/last_update.txt:1-2`()

---

## 1. WorksetManager Initialization

The `WorksetManager` class is responsible for establishing the runtime environment required by the scanning engine. It locates the local `findcrypt_ghidra` working directory, verifies the presence of required assets such as the `.d3v` signature database, and configures the memory structures used during execution.

During startup, the manager resolves absolute paths relative to Ghidra's script directories or user-defined configuration paths, ensuring that signature files can be read correctly regardless of whether the script is invoked via the Ghidra Script Manager or in headless mode.

```mermaid
graph TD
    A["StartInitialization"] --> B["WorksetManager"]
    B --> C["LocateDataDirectory"]
    C --> D["VerifyDatabaseExists"]
    D --> E["InitializeRuntimeState"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `FindCrypt.java:1-137`()

---

## 2. UpdateManager and Remote Version Checks

The `UpdateManager` class handles network-based update checks by querying remote endpoints hosted on GitHub. It evaluates local version tokens against remote version manifests to determine if updates are available for either the signature database (`database.d3v`) or the Ghidra script (`FindCrypt.java`).

### Update Flags and Flow
The update sequence can be controlled via execution flags such as `__FORCE_NO_DBUPDATE` and `__FORCE_NO_SCRIPTUPDATE`, which allow analysts to bypass remote checks in air-gapped or restricted network environments. When active, `UpdateManager` reads local state files exclusively without issuing HTTP requests.

```mermaid
graph TD
    A["UpdateManager.checkForUpdates"] --> B{"CheckFlagsEnabled"}
    B -- "__FORCE_NO_DBUPDATE / __FORCE_NO_SCRIPTUPDATE" --> C["ReadLocalStateFiles"]
    B -- "Normal Execution" --> D["QueryGitHubRemoteEndpoints"]
    D --> E["CompareRemoteAndLocalVersions"]
    E --> F["UpdateChangelogBuffer"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `FindCrypt.java:1-137`()

---

## 3. Local State Files and Semantics

FindCrypt-Ghidra utilizes plaintext state files located within the `findcrypt_ghidra` directory to track version numbers and display release notes to the user.

### State File Overview

| File Path | Description | Example Content |
| :--- | :--- | :--- |
| `findcrypt_ghidra/last_update.txt` | Stores the integer version identifier for the local signature database. | `7` |
| `findcrypt_ghidra/script_update.txt` | Stores the integer version identifier for the script structure. | `7` |
| `findcrypt_ghidra/last_chlog.txt` | Contains the human-readable changelog and warning messages associated with the latest update. | `Hello FC-G people!...` |

The numeric values stored in `last_update.txt` and `script_update.txt` are parsed directly by `UpdateManager` to perform numerical comparisons against remote version manifests. If the remote version exceeds the local integer, a notification prompt or table message is triggered.

Sources: `findcrypt_ghidra/last_update.txt:1-2`(), `findcrypt_ghidra/script_update.txt:1-2`(), `findcrypt_ghidra/last_chlog.txt:1-16`()

---

# Page: Signature Database (.d3v)

# Signature Database (.d3v)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt_ghidra/database.d3v](findcrypt_ghidra/database.d3v)

</details>



## Purpose and Scope

This parent page provides an overview of the `.d3v` signature database artifact, its underlying storage mechanics, and the runtime state files associated with signature management in FindCrypt Ghidra. The `.d3v` database serves as the centralized repository of cryptographic constants, magic values, and S-boxes used by the scanning engine to identify embedded cryptographic algorithms within binary code. 

As a parent documentation node, this page summarizes the high-level architecture. For comprehensive technical details, consult the following child pages:
- For low-level binary layout specifics, endianness, and compression wrappers, see [Binary Format Specification](#3.1).
- For details regarding stored cryptographic signature entries and local update tracking semantics, see [Database Contents and Update State Files](#3.2).

Sources: [findcrypt_ghidra/database.d3v:1-31]()

---

## 3.1 Binary Format Specification Overview

The compiled signature database artifact (`database.d3v`) relies on a structured binary format designed for efficient parsing and decompression during script initialization. The file begins with a distinct magic header value (`0xD3010401`) followed by entry count descriptors, string identifiers for algorithm names, compression flags, element sizes, and serialized payload buffers [findcrypt_ghidra/database.d3v:1-31](). Payloads containing sparse or dense constant arrays are typically compressed using GZIP/zlib layers to minimize storage overhead.

```mermaid
graph TD
  title["Database Binary Structure Mapping"]
  DatabaseArtifact["database.d3v"] --> MagicHeader["Magic_0xD3010401"]
  DatabaseArtifact --> HeaderMetadata["Header_Entry_Count"]
  DatabaseArtifact --> EntryRecords["Algorithm_Entry_Records"]
  EntryRecords --> NameField["Algorithm_Name_String"]
  EntryRecords --> FlagsField["Compression_Flag_Element_Size"]
  EntryRecords --> PayloadBuffer["GZIP_Compressed_Payload_Buffer"]
```

For a granular breakdown of byte offsets, header backpatching mechanics, and element layouts, refer to [Binary Format Specification](#3.1).

Sources: [findcrypt_ghidra/database.d3v:1-31]()

---

## 3.2 Database Contents and Update State Files Overview

The `database.d3v` artifact embeds signatures for a vast catalog of cryptographic primitives, including hashes (e.g., `SHA_1`, `MD5`, `HAVAL`), block/stream ciphers (`RC5_RC6`, `TEA_DELTA`, `Sosemanuk_MulTables_B32`, `SEED_s0`), and advanced structures like `KeccakF1600Constants` [findcrypt_ghidra/database.d3v:1-28](). 

```mermaid
graph TD
  title["Database Contents and State Management Mapping"]
  RuntimeEnvironment["FindCrypt_Ghidra_Runtime"] --> CoreDatabase["database.d3v"]
  RuntimeEnvironment --> StateFiles["Local_State_Registry"]
  CoreDatabase --> CryptoSignatures["Crypto_Signatures_Registry"]
  CryptoSignatures --> HashPrimitives["SHA1_MD5_SHA256"]
  CryptoSignatures --> CipherPrimitives["AES_RC5_TEA_SEED"]
  StateFiles --> LastUpdate["last_update.txt"]
  StateFiles --> ScriptUpdate["script_update.txt"]
  StateFiles --> LastChlog["last_chlog.txt"]
```

In addition to the core signature definitions, the runtime environment utilizes auxiliary state files (`last_update.txt`, `script_update.txt`, and `last_chlog.txt`) stored alongside the database to coordinate remote synchronization, verify script versions, and cache changelogs.

For complete coverage of the stored algorithms and state file semantics, refer to [Database Contents and Update State Files](#3.2).

Sources: [findcrypt_ghidra/database.d3v:1-31]()

---

# Page: Binary Format Specification

# Binary Format Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)
- [Utils/FCExporter/FCExporter/Main.cpp](Utils/FCExporter/FCExporter/Main.cpp)
- [findcrypt_ghidra/database.d3v](findcrypt_ghidra/database.d3v)

</details>



## Purpose and Scope
This section details the binary layout and serialization format of the `.d3v` signature database utilized by FindCrypt-Ghidra [Utils/FCExporter/FCExporter/Main.cpp:10](). The `.d3v` file format packages pre-computed cryptographic constants, S-boxes, initialization vectors (IVs), and sparse/non-sparse byte arrays into a compact, compressed archive. This archive is parsed at runtime by the Ghidra script to match against program memory.

---

## 1. Global Archive Header
The `.d3v` database begins with a fixed global header consisting of a 4-byte magic number followed by a 2-byte item count [Utils/FCExporter/FCExporter/Main.cpp:39-45](). 

| Offset | Size (Bytes) | Field Type | Endianness | Description |
| :--- | :--- | :--- | :--- | :--- |
| `0x00` | 4 | `uint32_t` | Big-Endian (Swapped) | Magic signature value (`0xD3010401`) [Utils/FCExporter/FCExporter/Main.cpp:10]() |
| `0x04` | 2 | `uint16_t` | Big-Endian (Swapped) | Total number of serialized entries (`_writtenItems`) [Utils/FCExporter/FCExporter/Main.cpp:18]() |

During initialization, `DbManager::DbManager()` writes the initial magic number and a placeholder item count of zero [Utils/FCExporter/FCExporter/Main.cpp:33-47](). Upon destruction (`DbManager::~DbManager()`), the file stream seeks back to offset `0x04` to backpatch the final count of written items before closing [Utils/FCExporter/FCExporter/Main.cpp:49-59]().

```mermaid
graph TD
    sub:DbManager["DbManager::DbManager()"] -->|Write Swapped| fld_magic["Magic: 0xD3010401 (4 Bytes)"]
    sub:DbManager -->|Write Swapped| fld_count["Initial Item Count: 0x0000 (2 Bytes)"]
    sub:Destructor["DbManager::~DbManager()"] -->|Seek to 0x04| fld_backpatch["Backpatch Final _writtenItems"]

    style sub:DbManager fill:none,stroke:#000,stroke-width:2px
    style sub:Destructor fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Global Archive Header Lifecycle and Backpatching Mechanism.*

Sources: `Utils/FCExporter/FCExporter/Main.cpp:33-59`

---

## 2. Record Entry Layout
Following the global header, the database contains a sequential array of serialized signature entries [Utils/FCExporter/FCExporter/Main.cpp:133-154](). Each entry adheres to a strict binary layout, handling variable-length names, compression flags, element sizes, and payload data [Utils/FCExporter/FCExporter/Main.cpp:61-102]().

```mermaid
graph TD
    Entry["Signature Entry"] --> NameLen["Name Length (int, Big-Endian)"]
    Entry --> NameStr["Name String (char[], UTF-8)"]
    Entry --> CompFlag["Compression Flag (uint8_t)"]
    Entry --> ElemSize["Element Size (int, Big-Endian)"]
    Entry --> PayloadDecision{"CompFlag == 1?"}
    
    PayloadDecision -->|Yes| CompSize["Compressed Size (int, Big-Endian)"]
    PayloadDecision -->|Yes| CompData["GZIP/Zlib Payload (byte[])"]
    
    PayloadDecision -->|No| RawSize["Raw Buffer Length (int, Big-Endian)"]
    PayloadDecision -->|No| RawData["Raw Buffer Data (char[])"]

    style Entry fill:none,stroke:#000,stroke-width:2px
    style PayloadDecision fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Binary Layout and Data Flow for `DbManager::AddEntry()`.*

### Field Breakdown per Record
1. **Name Length**: A 4-byte integer (`int`) storing the length of the signature name string, stored in big-endian byte order [Utils/FCExporter/FCExporter/Main.cpp:68-70]().
2. **Name String**: A sequence of ASCII/UTF-8 characters representing the signature identifier (e.g., `SHA_1`, `MD5`) [Utils/FCExporter/FCExporter/Main.cpp:71]().
3. **Compression Flag**: A 1-byte unsigned integer (`uint8_t`) where `1` indicates that the payload is compressed, and `0` indicates uncompressed storage [Utils/FCExporter/FCExporter/Main.cpp:72](). In `FCExporter`, arrays exceeding 20 bytes trigger compression (`shouldCompress = sparse_consts[i].size > 20 ? 0x01 : 0x00`) [Utils/FCExporter/FCExporter/Main.cpp:134]().
4. **Element Size**: A 4-byte integer (`int`) specifying the constituent element size of the signature array (e.g., 1-byte, 4-byte) [Utils/FCExporter/FCExporter/Main.cpp:73-74]().
5. **Payload Data**:
   - If compressed (`toCompress == 1`): Prefixed by a 4-byte big-endian integer representing the compressed buffer length, followed by the raw zlib-compressed byte stream [Utils/FCExporter/FCExporter/Main.cpp:87-91]().
   - If uncompressed (`toCompress == 0`): Prefixed by a 4-byte big-endian integer representing the raw buffer length, followed by the uncompressed byte array [Utils/FCExporter/FCExporter/Main.cpp:97-100]().

Sources: `Utils/FCExporter/FCExporter/Main.cpp:61-102`, `Utils/FCExporter/FCExporter/Main.cpp:134`

---

## 3. Endianness and Byte Ordering
The binary format enforces **Big-Endian** byte ordering for all multi-byte numeric fields (integers, lengths, and magic identifiers) regardless of the host architecture [Utils/FCExporter/FCExporter/Main.cpp:21-25](). 

Serialization utilizes the template helper `DbManager::Swap()` to reverse memory allocations using `std::reverse` prior to writing values into the underlying `std::fstream` stream [Utils/FCExporter/FCExporter/Main.cpp:21-25]().

```cpp
template <typename T>
inline void Swap(T* val) {
    unsigned char* memp = reinterpret_cast<unsigned char*>(val);
    std::reverse(memp, memp + sizeof(T));
}
```[Utils/FCExporter/FCExporter/Main.cpp:21-25]()

Sources: `Utils/FCExporter/FCExporter/Main.cpp:21-25`

---

# Page: Database Contents and Update State Files

# Database Contents and Update State Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt_ghidra/database.d3v](findcrypt_ghidra/database.d3v)
- [findcrypt_ghidra/last_chlog.txt](findcrypt_ghidra/last_chlog.txt)
- [findcrypt_ghidra/last_update.txt](findcrypt_ghidra/last_update.txt)
- [findcrypt_ghidra/script_update.txt](findcrypt_ghidra/script_update.txt)

</details>



## Purpose and Scope
This section details the contents stored within the binary signature database (`database.d3v`) and explains the semantic roles of the auxiliary update state files (`last_update.txt`, `script_update.txt`, and `last_chlog.txt`) located in the runtime directory. These files govern local version synchronization, remote update checks, and user-facing changelog notifications.

Sources: `[findcrypt_ghidra/database.d3v:1-31]`, `[findcrypt_ghidra/last_update.txt:1-2]`, `[findcrypt_ghidra/script_update.txt:1-2]`, `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

## Signature Tables and Stored Algorithms in `database.d3v`

The `database.d3v` file contains serialized cryptographic signature tables parsed at runtime by FindCrypt-Ghidra. Each entry within the database corresponds to a specific cryptographic algorithm, variant, S-box, constants table, or sparse constant fragment. 

The binary structure encapsulates multiple signature families:
* **Hashes:** `SHA_1` `[findcrypt_ghidra/database.d3v:1-1]`, `MD5` `[findcrypt_ghidra/database.d3v:1-1]`, `MD4` `[findcrypt_ghidra/database.d3v:1-1]`, `HAVAL` `[findcrypt_ghidra/database.d3v:1-1]`, `Keccak_rho8` `[findcrypt_ghidra/database.d3v:23-23]`, `Keccak_rho56` `[findcrypt_ghidra/database.d3v:24-24]`, `KeccakF1600Constants` `[findcrypt_ghidra/database.d3v:25-25]`.
* **Block and Stream Ciphers:** `RC5_RC6` `[findcrypt_ghidra/database.d3v:1-1]`, `TEA_DELTA` `[findcrypt_ghidra/database.d3v:1-1]`, `TEA_ALTERNATIVE_DELTA` `[findcrypt_ghidra/database.d3v:1-1]`, `Sosemanuk_MulTables_B32` `[findcrypt_ghidra/database.d3v:1-1]`, `Sosemanuk_MulTables_B86` `[findcrypt_ghidra/database.d3v:5-5]`, `SIMON64_128_3w` `[findcrypt_ghidra/database.d3v:13-13]`, `SHACAL2_K` `[findcrypt_ghidra/database.d3v:13-13]`, `SEED_kc` `[findcrypt_ghidra/database.d3v:16-16]`, `SEED_s0` `[findcrypt_ghidra/database.d3v:16-16]`, `SEED_s1` `[findcrypt_ghidra/database.d3v:17-17]`, `Salsa_exp16k` `[findcrypt_ghidra/database.d3v:18-18]`, `Salsa_exp32k` `[findcrypt_ghidra/database.d3v:18-18]`, `Lea_delta` `[findcrypt_ghidra/database.d3v:18-18]`, `Kalyna_IS` `[findcrypt_ghidra/database.d3v:28-28]`.

Each entry stores name strings, compression configuration flags, element dimensions, and compressed GZIP/zlib byte arrays containing raw constant values.

Sources: `[findcrypt_ghidra/database.d3v:1-31]()`

---

## Update State Files Semantics

The runtime directory relies on three plain-text state files to manage updates, force necessary script synchronizations, and display release notes.

### `last_update.txt`
This file stores a single integer representing the local database schema or version index (e.g., `7`) [findcrypt_ghidra/last_update.txt:1](). The `UpdateManager` compares this local integer against the remote version fetched from GitHub to determine if a database refresh is required.

Sources: `[findcrypt_ghidra/last_update.txt:1]()`

### `script_update.txt`
This file stores the expected script version integer (e.g., `7`) [findcrypt_ghidra/script_update.txt:1](). If the remote repository indicates a newer script version is mandatory due to structural or API changes in Ghidra, the plugin halts or warns the user to update `FindCrypt.java`.

Sources: `[findcrypt_ghidra/script_update.txt:1]()`

### `last_chlog.txt`
This file stores the human-readable changelog text associated with the current update [findcrypt_ghidra/last_chlog.txt:1-15](). It includes release notes, developer credits (e.g., contributions by Pawlos and d3vil401), and warnings regarding mandatory structure changes (such as support for fragmented constant scanning) [findcrypt_ghidra/last_chlog.txt:3-11]().

Sources: `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

## Architectural Mapping: State Files and Database Artifacts

```mermaid
graph TD
    A["FindCrypt.java"] --> B["UpdateManager"]
    B --> C["database.d3v"]
    B --> D["last_update.txt"]
    B --> E["script_update.txt"]
    B --> F["last_chlog.txt"]
    
    subgraph "Database Artifacts"
    C
    end
    
    subgraph "Update State Files"
    D
    E
    F
    end
```
Sources: `[findcrypt_ghidra/database.d3v:1-31]`, `[findcrypt_ghidra/last_update.txt:1-2]`, `[findcrypt_ghidra/script_update.txt:1-2]`, `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

## Update State Verification Data Flow

```mermaid
sequenceDiagram
    participant User as "GhidraScript"
    participant UM as "UpdateManager"
    participant LU as "last_update.txt"
    participant SU as "script_update.txt"
    participant CL as "last_chlog.txt"

    User->>UM: "initializeUpdateCheck()"
    UM->>LU: "readLocalDbVersion()"
    LU-->>UM: "ReturnVersion7"
    UM->>SU: "readLocalScriptVersion()"
    SU-->>UM: "ReturnVersion7"
    UM->>CL: "readChangelog()"
    CL-->>UM: "ReturnChlogText"
    UM->>UM: "compareWithRemoteGitHubEndpoints()"
```
Sources: `[findcrypt_ghidra/last_update.txt:1-2]`, `[findcrypt_ghidra/script_update.txt:1-2]`, `[findcrypt_ghidra/last_chlog.txt:1-15]()`

---

# Page: FCExporter Utility

# FCExporter Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Utils/FCExporter/FCExporter/Main.cpp](Utils/FCExporter/FCExporter/Main.cpp)
- [Utils/FCExporter/README.txt](Utils/FCExporter/README.txt)

</details>



## Purpose and Scope

The `FCExporter` utility is a standalone C++ tool responsible for generating the binary signature database (`database.d3v`) utilized by the FindCrypt Ghidra script. By compiling raw cryptographic constant arrays (such as S-boxes, magic numbers, and IVs) directly into the binary database format, `FCExporter` eliminates manual database curation and ensures synchronization between known cryptographic constants and the Ghidra scanning engine.

This parent page provides a high-level summary of the tool's architecture, data pipeline, and build configuration. For in-depth technical breakdowns, refer to the child pages:
- [DbManager Serialization Pipeline](#4.1)
- [Constants and Compression Modules](#4.2)
- [Building FCExporter](#4.3)

Sources: [Utils/FCExporter/FCExporter/Main.cpp:1-163](), [Utils/FCExporter/README.txt:1-30]()

---

## High-Level Architecture

The utility initializes a database file stream, writes the file magic header (`0xD3010401`), iterates through both sparse and non-sparse constant arrays defined in header files, compresses large payloads using zlib (via Crypto++), and serializes the entries with proper endianness handling.

```mermaid
graph TD
    Start["Main.cpp:main()"] --> Init["Main.cpp:DbManager()"]
    Init --> WriteMagic["Write MAGIC 0xD3010401"]
    WriteMagic --> LoopSparse["Loop sparse_consts"]
    LoopSparse --> AddS["DbManager::AddEntry()"]
    AddS --> CheckComp{Size > 20?}
    CheckComp -- Yes --> Compress["compression.h:Compression::Compress()"]
    CheckComp -- No --> WriteRaw["Write Raw Buffer"]
    Compress --> WriteComp["Write Compressed Buffer"]
    LoopSparse --> LoopNonSparse["Loop non_sparse_consts"]
    LoopNonSparse --> AddNS["DbManager::AddEntry()"]
    AddNS --> WriteFile["database.d3v"]
```
Sources: [Utils/FCExporter/FCExporter/Main.cpp:10-163]()

---

## Sub-Topics and Child Pages

### DbManager Serialization Pipeline

The core serialization engine is managed by the `DbManager` class located in `Main.cpp`. It handles file stream opening, item counting, endianness swapping (`Swap`), and dynamic backpatching of the header item count upon destruction. 

For complete details on the serialization lifecycle, `AddEntry` data layout, header backpatching, and endian conversion helpers, see [DbManager Serialization Pipeline](#4.1).

Sources: [Utils/FCExporter/FCExporter/Main.cpp:12-122]()

### Constants and Compression Modules

The utility aggregates constants from `consts.h`, separating them into sparse and non-sparse categories. Buffers exceeding a specific size threshold (20 bytes) are compressed using a zlib wrapper (`compression.cpp`) backed by the Crypto++ library.

For details on sparse versus non-sparse array structures, size thresholds, and the Crypto++ license origin, see [Constants and Compression Modules](#4.2).

Sources: [Utils/FCExporter/FCExporter/Main.cpp:133-154](), [Utils/FCExporter/README.txt:1-3]()

### Building FCExporter

`FCExporter` is designed to be built using Microsoft Visual Studio. It relies on specific solution/project structures, configuration filters, and external library dependencies (Crypto++).

For instructions on project configurations, platform targets, and source file filtering, see [Building FCExporter](#4.3).

Sources: [Utils/FCExporter/README.txt:1-4]()

---

# Page: DbManager Serialization Pipeline

# DbManager Serialization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Utils/FCExporter/FCExporter/Main.cpp](Utils/FCExporter/FCExporter/Main.cpp)

</details>



## Purpose and Scope

This page details the implementation of the `DbManager` class and its serialization pipeline within the `FCExporter` utility (`Utils/FCExporter/FCExporter/Main.cpp`). The pipeline is responsible for constructing the binary signature database (`database.d3v`) consumed by the Ghidra script. Key mechanisms covered include class lifecycle management, endianness conversion, structured entry layout serialization, conditional zlib compression, and header backpatching.

Sources: `Utils/FCExporter/FCExporter/Main.cpp:1-164`

---

## DbManager Lifecycle and Initialization

The `DbManager` class manages the output file stream (`_stream`), tracks written items (`_writtenItems`), and implements RAII-style lifecycle control. Upon instantiation, `DbManager::DbManager` opens the specified file path in binary output mode and immediately writes the file header, consisting of a big-endian magic number (`0xD3010401`) and a 16-bit placeholder for the total item count.

```mermaid
graph TD
    sub5[""main""] -->|"instantiates"| cls1[""DbManager""]
    cls1 -->|"constructor"| meth1[""DbManager::DbManager(_fPath)""]
    meth1 -->|"opens file stream"| stream1[""fstream _stream""]
    stream1 -->|"writes MAGIC (0xD3010401)"| header1[""Binary Header""]
    header1 -->|"writes initial count (0)"| header2[""Item Count Placeholder""]
    
    Sources: Utils/FCExporter/FCExporter/Main.cpp:12-47, Utils/FCExporter/FCExporter/Main.cpp:124-126
```

Sources: `Utils/FCExporter/FCExporter/Main.cpp:12-47`, `Utils/FCExporter/FCExporter/Main.cpp:124-126`

---

## Endianness Handling and Macro Helpers

To ensure cross-platform compatibility and maintain a consistent big-endian binary format in `database.d3v`, `DbManager` defines helper macros (`WRITE` and `SWAP`) alongside a template function `DbManager::Swap`. 

```cpp
template <typename T>
inline void Swap(T* val) {
    unsigned char* memp = reinterpret_cast<unsigned char*>(val);
    std::reverse(memp, memp + sizeof(T));
}
```

The `SWAP` macro calls this template function on integers, sizes, and magic numbers before writing them to disk using the `WRITE` macro, which wraps `std::ostream::write`.

```mermaid
graph TD
    sub6[""Input Data Value""] -->|"passed to pointer"| func1[""DbManager::Swap(T* val)""]
    func1 -->|"casts to"| cast1[""unsigned char* memp""]
    cast1 -->|"reverses bytes"| rev1[""std::reverse()""]
    rev1 -->|"invoked via"| macro1[""SWAP(x) macro""]
    macro1 -->|"persisted via"| macro2[""WRITE(b, s) macro""]
    macro2 -->|"writes to"| file1[""_stream""]

    Sources: Utils/FCExporter/FCExporter/Main.cpp:14-25
```

Sources: `Utils/FCExporter/FCExporter/Main.cpp:14-25`

---

## Entry Serialization Layout (`AddEntry`)

The core serialization logic resides in `DbManager::AddEntry`, which serializes individual cryptographic constants into the output stream. Each entry written by `DbManager::AddEntry` follows a strict layout:

1. **Name Length**: Big-endian `int` representing the length of the algorithm/constant name.
2. **Name String**: Raw characters of the name.
3. **Compression Flag**: A `uint8_t` (`toCompress`) indicating whether the payload is compressed (`1`) or raw (`0`).
4. **Element Size**: Big-endian `int` representing the base element size (`_el_size`).
5. **Payload Length & Data**: 
   - If `toCompress` is active, data is compressed via `Compression::Compress`, and its compressed size/buffer are written.
   - If raw, the buffer length and raw bytes are written.

```mermaid
graph TD
    sub7[""DbManager::AddEntry""] -->|"writes"| field1[""Name Length (int, Big-Endian)""]
    sub7 -->|"writes"| field2[""Name String (char[])""]
    sub7 -->|"writes"| field3[""Compression Flag (uint8_t)""]
    sub7 -->|"writes"| field4[""Element Size (int, Big-Endian)""]
    sub7 -->|"evaluates"| cond1[""toCompress ?""
    cond1 -->|"Yes (1)"| comp1[""Compression::Compress()""]
    comp1 -->|"writes"| compPayload[""Compressed Size & Buffer""]
    cond1 -->|"No (0)"| raw1[""Raw Buffer Length & Bytes""]

    Sources: Utils/FCExporter/FCExporter/Main.cpp:61-111
```

Sources: `Utils/FCExporter/FCExporter/Main.cpp:61-111`

---

## Header Backpatching (`~DbManager`)

Because the total number of items written (`_writtenItems`) is only known after all sparse and non-sparse constants have been processed, `DbManager` employs a backpatching mechanism in its destructor `DbManager::~DbManager`. 

```cpp
DbManager::~DbManager() {
    if (this->isOpen()) {
        this->_stream.flush();

        // Updates content counter.
        this->_stream.seekg(sizeof(int) + 0, ios::beg);
        SWAP(this->_writtenItems);
        WRITE(this->_writtenItems, sizeof(uint16_t));
        this->_stream.close();
    }
}
```

When destruction occurs, the stream is flushed, the file read/write pointer seeks back past the 4-byte magic number to the 2-byte item count position (`sizeof(int) + 0`), and the final swapped `_writtenItems` count is written over the placeholder.

Sources: `Utils/FCExporter/FCExporter/Main.cpp:49-59`

---

## Execution Flow (`main`)

The `main` function orchestrates the export process. It instantiates `DbManager` with the target file name `database.d3v`, iterates over the `sparse_consts` and `non_sparse_consts` arrays defined in constant headers, decides whether compression should be applied based on a size threshold (`size > 20`), and invokes `AddEntry`.

```cpp
int main(int argc, char* argv[]) {
    DbManager* db = new DbManager("database.d3v");
    if (db->isOpen()) {
        // Serializes sparse and non-sparse constants...
        db->~DbManager();
        db = nullptr;
    }
    return 0;
}
```

Sources: `Utils/FCExporter/FCExporter/Main.cpp:124-163`

---

# Page: Constants and Compression Modules

# Constants and Compression Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Licenses/Crypto++.txt](Licenses/Crypto++.txt)
- [Utils/FCExporter/FCExporter/compression.cpp](Utils/FCExporter/FCExporter/compression.cpp)
- [Utils/FCExporter/FCExporter/compression.h](Utils/FCExporter/FCExporter/compression.h)
- [Utils/FCExporter/FCExporter/consts.cpp](Utils/FCExporter/FCExporter/consts.cpp)
- [Utils/FCExporter/FCExporter/consts.h](Utils/FCExporter/FCExporter/consts.h)

</details>



This page covers the technical implementation of the constant storage arrays (`consts.cpp` / `consts.h`), the Gzip compression wrapper (`compression.cpp` / `compression.h`), and the provenance of the underlying Crypto++ library (`Licenses/Crypto++.txt`) within the `FCExporter` utility.

---

## 1. Constant Management: Sparse vs. Non-Sparse Arrays

The `FCExporter` utility maintains internal cryptographic constant signatures in `consts.cpp` and `consts.h`. These signatures are organized using the `array_info_t` structure, which describes metadata for each raw byte sequence or word array before it is serialized and compressed into the `.d3v` database.

### The `array_info_t` Structure
Defined in `consts.h`, `array_info_t` encapsulates pointers to constant data, total byte size, element size, identifier strings, and algorithm classifications:

```cpp
struct array_info_t
{
	const void *array;
	size_t size;
	size_t size_elem;
	const char *name;
	const char *algorithm;
};
```
*Sources: [Utils/FCExporter/FCExporter/consts.h:18-25]()*

To streamline registration of constant arrays, the `ARR(x)` macro calculates `sizeof(x)`, element size `sizeof(x[0])`, and stringifies the variable name:
```cpp
#define ARR(x)  x, sizeof(x), sizeof(x[0]), #x
```
*Sources: [Utils/FCExporter/FCExporter/consts.h:30-30]()*

### Sparse and Non-Sparse Definitions
`consts.cpp` houses explicit `word32` and `word64` arrays representing algorithm initial vectors (IVs), round constants, S-boxes, and deflation/inflation lookup tables:
* **Sparse Constants (`sparse_consts[]`)**: Includes structures such as `SHA_1`, `RC5_RC6`, `MD5`, `MD4`, and `HAVAL` [Utils/FCExporter/FCExporter/consts.cpp:3-115]().
* **Lookups & Tables**: Contains zlib inflation/deflation length/distance start tables (`zinflate_lengthStarts`, `zdefate_lengthCodes`) and wide cipher tables like `Whirlpool_C0` [Utils/FCExporter/FCExporter/consts.cpp:117-197]().

```mermaid
graph TD
    sub5[""consts.cpp""] -->|Defines| arr1[""SHA_1[]""]
    sub5 -->|Defines| arr2[""MD5[]""]
    sub5 -->|Defines| arr3[""RC5_RC6[]""]
    sub5 -->|Defines| arr4[""HAVAL[]""]
    
    subh[""consts.h""] -->|Defines| structDef[""array_info_t""]
    subh -->|Defines| macroARR[""ARR(x)""]

    structDef -->|InstantiatedBy| sparseList[""sparse_consts[]""]
    arr1 -->|ReferencedBy| sparseList
    arr2 -->|ReferencedBy| sparseList
    arr3 -->|ReferencedBy| sparseList
    arr4 -->|ReferencedBy| sparseList

    macroARR -->|Populates| sparseList
```
*Sources: [Utils/FCExporter/FCExporter/consts.cpp:3-115](), [Utils/FCExporter/FCExporter/consts.h:18-30]()*

---

## 2. Compression Pipeline (`compression.cpp` / `compression.h`)

To minimize the disk and memory footprint of the signature database, `FCExporter` compresses signature payload blocks using a `CryptoPP::Gzip` wrapper implemented in `Compression::Compress` [Utils/FCExporter/FCExporter/compression.cpp:4-19]().

### Implementation Details
The compression interface receives a raw byte buffer and its size, piping them into a `CryptoPP::Gzip` object before extracting the compressed byte vector:

```cpp
void Compression::Compress(unsigned char* _input, size_t _inSize, vector<byte>& _out) {
	if (_inSize > 0 && _input != nullptr) {
		CryptoPP::Gzip _compressor;
		_compressor.Put((byte*)_input, _inSize);
		_compressor.MessageEnd();

		auto avail = _compressor.MaxRetrievable();
		if (avail) {
			_out.resize(avail);
			_compressor.Get(&_out[0], _out.size());
		}
	}
}
```
*Sources: [Utils/FCExporter/FCExporter/compression.cpp:4-19]()*

```mermaid
graph TD
    inputData[""RawInputBuffer(_input, _inSize)""] -->|PassedTo| compMethod[""Compression::Compress()""]
    compMethod -->|FeedsInto| gzipObj[""CryptoPP::Gzip _compressor""]
    gzipObj -->|Invokes| putMethod[""_compressor.Put()""]
    putMethod -->|Finalizes| msgEnd[""_compressor.MessageEnd()""]
    msgEnd -->|QueriesSize| maxRet[""_compressor.MaxRetrievable()""]
    maxRet -->|ExtractsBytes| outVec[""vector<byte>& _out""]
```
*Sources: [Utils/FCExporter/FCExporter/compression.cpp:4-19](), [Utils/FCExporter/FCExporter/compression.h:9-16]()*

---

## 3. Crypto++ License and Provenance

The build process for `FCExporter` links against static libraries derived from the **Crypto++** library (`cryptlib.lib`) [Utils/FCExporter/FCExporter/compression.cpp:2](). 

### Licensing Terms
* **Compilation Copyright**: Copyright © 1995–2019 by Wei Dai [Licenses/Crypto++.txt:1-4]().
* **Public Domain Contributions**: Individual source files within the compilation have been placed into the public domain by Wei Dai and numerous contributors (e.g., Joan Daemen for 3way, Colin Plumb for MD5, Andrew M. Kuchling for MD4/MD2) [Licenses/Crypto++.txt:6-29]().
* **Primary License**: As a compilation, Crypto++ is licensed under the **Boost Software License 1.0**, which permits free use, modification, and distribution in binary or source forms subject to retaining copyright notices and disclaimer texts [Licenses/Crypto++.txt:38-63]().
* **Dual-Licensed Components**: Portions utilizing Andy Polyakov's `CRYPTOGAMS` (for Poly1305 and ARM AES) are governed by a permissive BSD-style license [Licenses/Crypto++.txt:31-34, 65-82]().

*Sources: [Licenses/Crypto++.txt:1-82]()*

---

# Page: Building FCExporter

# Building FCExporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Utils/FCExporter/.gitignore](Utils/FCExporter/.gitignore)
- [Utils/FCExporter/FCExporter.sln](Utils/FCExporter/FCExporter.sln)
- [Utils/FCExporter/FCExporter/FCExporter.vcxproj](Utils/FCExporter/FCExporter/FCExporter.vcxproj)
- [Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters](Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters)

</details>



This section details the build infrastructure, project files, configurations, platforms, source filters, and version control exclusion rules for `FCExporter`, the C++ utility responsible for compiling raw cryptographic constants into the binary signature database format (`database.d3v`) utilized by FindCrypt Ghidra.

---

## 1. Visual Studio Solution and Project Structure

`FCExporter` is engineered as a standard Microsoft Visual Studio C++ application. The build system is defined by a solution file (`FCExporter.sln`) and an MSBuild project file (`FCExporter.vcxproj`) located in the `Utils/FCExporter/` directory.

The solution supports multiple build configurations and target architectures (`Debug` and `Release` for both `Win32` (`x86`) and `x64`), ensuring flexible compilation options for developers maintaining signature databases.

```mermaid
graph TD
    subgraph SolutionSpace ["Solution & Project Space"]
        SLN["Utils/FCExporter/FCExporter.sln"] -->|References| PRJ["Utils/FCExporter/FCExporter/FCExporter.vcxproj"]
        PRJ -->|Filters| FLT["Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters"]
        PRJ -->|Exclusions| GIT["Utils/FCExporter/.gitignore"]
    end

    subgraph ConfigSpace ["Configurations & Platforms"]
        PRJ -->|Defines| CFG1["Debug | Win32"]
        PRJ -->|Defines| CFG2["Debug | x64"]
        PRJ -->|Defines| CFG3["Release | Win32"]
        PRJ -->|Defines| CFG4["Release | x64"]
    end

    subgraph SourceFiles ["Source Entity Space"]
        FLT -->|Source| C1["Utils/FCExporter/FCExporter/Main.cpp"]
        FLT -->|Source| C2["Utils/FCExporter/FCExporter/consts.cpp"]
        FLT -->|Source| C3["Utils/FCExporter/FCExporter/compression.cpp"]
        FLT -->|Header| H1["Utils/FCExporter/FCExporter/consts.h"]
        FLT -->|Header| H2["Utils/FCExporter/FCExporter/compression.h"]
    end

    Sources: Utils/FCExporter/FCExporter.sln:1-31, Utils/FCExporter/FCExporter/FCExporter.vcxproj:1-135, Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters:1-36
```

### Solution Configuration Matrix

As specified in `FCExporter.sln`, the project maps solution configurations to project configurations as follows:

| Solution Configuration | Platform | Project Configuration | Target Platform |
| :--- | :--- | :--- | :--- |
| `Debug` | `x64` | `Debug` | `x64` |
| `Debug` | `x86` | `Debug` | `Win32` |
| `Release` | `x64` | `Release` | `x64` |
| `Release` | `x86` | `Release` | `Win32` |

Sources: `Utils/FCExporter/FCExporter.sln:9-24`, `Utils/FCExporter/FCExporter/FCExporter.vcxproj:3-20`

---

## 2. MSBuild Project Settings and Compilation Filters

The project uses Visual Studio platform toolset `v142` (Visual Studio 2019) with Windows Target Platform Version `10.0` (`Utils/FCExporter/FCExporter/FCExporter.vcxproj:25-53`).

### Project Filters Organization

The file filters (`FCExporter.vcxproj.filters`) organize the codebase into three logical MSBuild filters:
1. **Source Files (`.cpp`)**: Contains `Main.cpp`, `compression.cpp`, and `consts.cpp` (`Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters:26-34`).
2. **Header Files (`.h`)**: Contains `consts.h` and `compression.h` (`Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters:18-23`).
3. **Resource Files**: Reserved for icons, manifests, and version resources (`Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters:12-15`).

```mermaid
graph TD
    subgraph BuildFilters ["FCExporter.vcxproj.filters"]
        SF["Source Files"] --> Main["Main.cpp"]
        SF --> CompC["compression.cpp"]
        SF --> ConstC["consts.cpp"]
        
        HF["Header Files"] --> CompH["compression.h"]
        HF --> ConstH["consts.h"]
    end

    Sources: Utils/FCExporter/FCExporter/FCExporter.vcxproj.filters:1-36
```

---

## 3. Version Control and Ignored Build Artifacts

To maintain a clean repository, `Utils/FCExporter/.gitignore` explicitly ignores temporary files, build caches, and compiler outputs generated during local builds of `FCExporter`.

```mermaid
graph TD
    subgraph GitIgnore ["Utils/FCExporter/.gitignore"]
        GI1["Build Outputs: Debug/, Release/, x64/, x86/"]
        GI2["VS Temp & Cache: .vs/, *.aps, *.VC.db"]
        GI3["Compiled Objects: *.obj, *.pdb, *.ilk"]
        GI4["User Specific: *.user, *.suo"]
    end

    Sources: Utils/FCExporter/.gitignore:1-321
```

### Key Ignored Path Patterns
- **Directories**: `Debug/`, `Release/`, `x64/`, `x86/`, `.vs/`, `ipch/` (`Utils/FCExporter/.gitignore:20-34,98`)
- **Intermediate Files**: `*.obj`, `*.pdb`, `*.ilk`, `*.pch` (`Utils/FCExporter/.gitignore:69-74`)
- **User Settings**: `*.user`, `*.suo`, `*.rsuser` (`Utils/FCExporter/.gitignore:7-10`)

Sources: `Utils/FCExporter/.gitignore:1-321`

---

# Page: Project Meta

# Project Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

The Project Meta section outlines the non-code assets, project governance, legal licensing terms, contributor attributions, and documentation media resources associated with the FindCrypt Ghidra codebase. As a parent page, this document provides a high-level overview of project governance structures and links to detailed child pages for specific topics.

For further details on legal terms and authors, see [Licensing and Contributors](#5.1). For documentation configuration and visual assets, see [Site and Media Assets](#5.2).

Sources: `CONTRIBUTORS`, `LICENSE`

---

## 5.1 Licensing and Contributors

The FindCrypt Ghidra project is open-source software distributed under the terms of the GNU General Public License version 3 (GPLv3) [LICENSE:1-134](). The codebase incorporates design principles and cryptographic constant lineage derived from traditional implementations such as the IDA Pro FindCrypt plugin, while utilizing components influenced by the Crypto++ library framework. 

Project development, maintenance, and community contributions are coordinated through GitHub, tracking active authors and contributors as documented in the repository [CONTRIBUTORS:1-3]().

For comprehensive licensing terms, third-party code acknowledgments, and the full contributor roster, see [Licensing and Contributors](#5.1).

Sources: `CONTRIBUTORS`, `LICENSE`

---

## 5.2 Site and Media Assets

Documentation for the FindCrypt Ghidra repository is supported by repository-level configuration files and a collection of visual assets. GitHub Pages integration relies on root configuration files such as `_config.yml` to structure rendered wiki or site views. 

Additionally, demonstration materials, user interface screenshots, and workflow diagrams are maintained under the `Misc/` directory to illustrate scanning execution, TableChooserDialog outputs, and analysis results within the Ghidra environment.

For configuration file parameters and a catalog of repository media assets, see [Site and Media Assets](#5.2).

Sources: `_config.yml`, `Misc/`

---

```mermaid
graph TD
    A["ProjectMeta"] --> B["CONTRIBUTORS"]
    A --> C["LICENSE"]
    A --> D["MiscAssets"]
    
    B --> E["LucaMassimilianoFrancioni(d3vil401)"]
    B --> F["Pawlos"]
    B --> G["Learath2"]
    
    C --> H["GNU_GPLv3"]
    
    D --> I["ConfigYAML(_config.yml)"]
    D --> J["VisualDemos(Misc/)"]
```
*Figure 5.1: Governance and non-code asset hierarchy mapping project metadata files to repository entities.*

Sources: `CONTRIBUTORS`, `LICENSE`

---

# Page: Licensing and Contributors

# Licensing and Contributors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [LICENSE](LICENSE)
- [Licenses/Crypto++.txt](Licenses/Crypto++.txt)

</details>



## Purpose and Scope

This page details the legal governance, licensing terms, and contributor acknowledgments for the FindCrypt-Ghidra repository. FindCrypt-Ghidra is distributed under the terms of the GNU General Public License version 3 (`[LICENSE:1-3]()`), while incorporating third-party cryptographic compilation references, Boost-licensed software, and public-domain contributions governed by `[Licenses/Crypto++.txt:1-82]()`.

---

## Primary License: GNU GPLv3

The FindCrypt-Ghidra project as a collective work is licensed under the GNU General Public License (GPL) version 3 (`[LICENSE:1-3]()`). 

Key terms enforced by `[LICENSE]()` include:
* **Copyleft Protection**: Any modified versions or derivative works distributed to the public must also be licensed under the GPLv3.
* **Source Code Accessibility**: Distributors must provide or make accessible the preferred form of the source code for modifications (`[LICENSE:112-116]()`).
* **No Warranty**: The software is provided without warranty of any kind, to the maximum extent permitted by applicable law (`[LICENSE:44-48]`).

```mermaid
Title: "LicenseArtifactMapping"
graph TD
    RepositoryRoot["FindCrypt-Ghidra Repository"] --> PrimaryLicense["GNU General Public License v3"]
    PrimaryLicense --> LicenseFile["LICENSE"]
    RepositoryRoot --> ThirdPartyLicenses["Third-Party Licenses"]
    ThirdPartyLicenses --> CryptoLicense["Licenses/Crypto++.txt"]
```
Sources: `[LICENSE:1-134]()`, `[Licenses/Crypto++.txt:1-82]()`

---

## Third-Party Component Licenses: Crypto++, Boost, and CRYPTOGAMS

The compilation artifacts and reference algorithms adapted or utilized within the project derive components from the Crypto++ library ecosystem, documented under `[Licenses/Crypto++.txt:1-82]()`.

### Compilation and Public Domain Status
* **Compilation Copyright**: Copyright (c) 1995-2019 by Wei Dai for the compilation package (`[Licenses/Crypto++.txt:1-4]()`).
* **Public Domain Dedication**: Individual files within the compilation are placed in the public domain by Wei Dai and designated contributors (`[Licenses/Crypto++.txt:6-7]()`), including specific algorithm implementers (e.g., Joan Daemen for `3way.cpp`, Steve Reid for `cast.cpp`, Colin Plumb for `md5.cpp`, and Daniel J. Bernstein for `chacha.cpp`) (`[Licenses/Crypto++.txt:12-29]()`).

### Boost Software License 1.0
The Crypto++ Library compilation is licensed under the Boost Software License 1.0 (`[Licenses/Crypto++.txt:38-39]()`):
* Permits use, reproduction, display, and distribution of binary or source forms (`[Licenses/Crypto++.txt:43-48]()`).
* Requires inclusion of copyright notices and the Boost license terms in documentation or distributions of source forms (`[Licenses/Crypto++.txt:50-55]()`).

### CRYPTOGAMS License
Portions of Andy Polyakov's CRYPTOGAMS (used for Poly1305 scalar multiplication and `aes_armv4.S`) are included under a dual-license permissive BSD-style arrangement (`[Licenses/Crypto++.txt:31-33]()`):
* Redistribution and use in source and binary forms require retaining the copyright notice (`[Licenses/Crypto++.txt:70-75]()`).
* Explicitly restricts using the name CRYPTOGAMS or its contributors to endorse derived products without prior written permission (`[Licenses/Crypto++.txt:80-82]()`).

```mermaid
Title: "CryptoDependencyResolution"
graph TD
    CryptoPPComp["Licenses/Crypto++.txt"] --> BoostLicense["Boost Software License 1.0"]
    CryptoPPComp --> CryptogamsLicense["CRYPTOGAMS BSD-style License"]
    CryptoPPComp --> PublicDomainFiles["Individual Public Domain Files"]
    BoostLicense --> CompilationDist["Crypto++ Compilation"]
    CryptogamsLicense --> Poly1305Assembly["Poly1305 & AES ASM Modules"]
```
Sources: `[Licenses/Crypto++.txt:1-82]()`

---

## Project Contributors

FindCrypt-Ghidra is developed and maintained by the following contributors listed in the project registry (`[CONTRIBUTORS:1-3]()`):

| Contributor Name | Identifier / Profile |
| :--- | :--- |
| **Luca Massimiliano Francioni** | `d3vil401 <d3vil401@protonmail.com>` (`[CONTRIBUTORS:1-1]()`) |
| **Pawlos** | `pawlos <https://github.com/pawlos>` (`[CONTRIBUTORS:2-2]()`) |
| **Learath2** | `Learath2 <https://github.com/Learath2>` (`[CONTRIBUTORS:3-3]()`) |

Sources: `[CONTRIBUTORS:1-3]()`

---

# Page: Site and Media Assets

# Site and Site Media Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Misc/demo.gif](Misc/demo.gif)
- [Misc/resDemo.png](Misc/resDemo.png)
- [Misc/updDemo.png](Misc/updDemo.png)
- [_config.yml](_config.yml)

</details>



## Purpose and Scope

This page details the configuration and media assets used for the FindCrypt-Ghidra documentation and project site. This encompasses the GitHub Pages site configuration via `_config.yml` and the static demonstration imagery and animations located within the `Misc/` directory (`resDemo.png`, `updDemo.png`, and `demo.gif`) that illustrate runtime behavior, results UI, and update mechanisms.

Sources: `[_config.yml:1-1]`, `[Misc/resDemo.png:1-1]`, `[Misc/demo.gif:1-1]`, `[Misc/updDemo.png:1-1]`

---

## 1. GitHub Pages Configuration (`_config.yml`)

The documentation site layout and styling are driven by GitHub Pages utilizing Jekyll. The project root contains the Jekyll configuration file `[_config.yml:1-1]()` which specifies the active theme.

### Configuration Details
* **Theme Specification**: `[_config.yml:1-1]()` defines `theme: jekyll-theme-cayman`, which applies the responsive Cayman theme provided by GitHub Pages for documentation rendering.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GitHubPagesDeployment"] --> B["JekyllSiteCompilation"]
    end
    subgraph "CodeEntitySpace"
        B --> C["_config.yml"]
        C --> D["jekyll-theme-cayman"]
    end
```
*Diagram 1: GitHub Pages rendering configuration linking site deployment to `_config.yml`.*

Sources: `[_config.yml:1-1]`

---

## 2. Documentation Media Assets (`Misc/`)

The `Misc/` directory stores visual artifacts referenced in the repository's `README.md` and wiki pages to illustrate user interface components, execution feedback, and automated update notifications.

### Asset Catalog

* **`Misc/resDemo.png`**: Demonstrates the Ghidra integration UI, specifically the `GuiHandler` and `TableChooserDialog` populated with detected cryptographic constants and entropy markers [Misc/resDemo.png:1-1]().
* **`Misc/updDemo.png`**: Illustrates the `UpdateManager` workflow, showing prompt dialogs or status output when checking for remote signature database updates or script version mismatches [Misc/updDemo.png:1-1]().
* **`Misc/demo.gif`**: Provides an animated walkthrough of executing the `FindCrypt.java` script within Ghidra's Script Manager and inspecting the resulting bookmarks and memory structures [Misc/demo.gif:1-1]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        E["DocumentationViewer"] --> F["MarkdownReference"]
    end
    subgraph "CodeEntitySpace"
        F --> G["Misc/resDemo.png"]
        F --> H["Misc/updDemo.png"]
        F --> I["Misc/demo.gif"]
    end
```
*Diagram 2: Mapping documentation markdown references to static media files in `Misc/`.*

Sources: `[Misc/resDemo.png:1-1]`, `[Misc/updDemo.png:1-1]`, `[Misc/demo.gif:1-1]`

---

# Page: Glossary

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