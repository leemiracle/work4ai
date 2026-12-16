<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 8 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [data/pdb/num_rows/export.pdb](data/pdb/num_rows/export.pdb)
- [src/main.rs](src/main.rs)
- [tests/test_pdb_num_rows.rs](tests/test_pdb_num_rows.rs)

</details>



## Purpose and Scope

The Command-Line Interface (CLI) provides a standalone binary tool for inspecting Pioneer Rekordbox device exports from the terminal. This page documents the implementation details of the CLI tool itself, including its architecture, command structure, and integration with the rekordcrate library.

For detailed documentation of individual CLI commands and their usage, see [CLI Commands Reference](#8.1). For practical examples of using the CLI, see [CLI Examples](#8.2). For information about using rekordcrate as a library rather than a CLI tool, see [API Reference](#9).

## CLI Architecture and Feature Gating

The rekordcrate CLI is implemented as an optional, feature-gated binary. This design allows users to depend on rekordcrate as a library without pulling in CLI-specific dependencies.

### Feature Configuration

The CLI functionality is controlled by the `cli` Cargo feature, which conditionally includes the `clap` dependency for command-line argument parsing:

| Feature | Dependencies | Default | Purpose |
|---------|-------------|---------|---------|
| `cli` | `clap` (version 4.5) | Enabled | Activates CLI binary compilation |

The binary target is configured to require the `cli` feature at [Cargo.toml:35-37](), ensuring it only compiles when the feature is active. The `clap` dependency is marked as optional at [Cargo.toml:18]() and only included when the feature is enabled.

```mermaid
graph TB
    subgraph "Feature-Gated Build"
        DEFAULT["default feature"]
        CLI_FEATURE["cli feature"]
        CLAP_DEP["clap dependency<br/>(optional)"]
        
        DEFAULT -->|enables| CLI_FEATURE
        CLI_FEATURE -->|activates| CLAP_DEP
    end
    
    subgraph "Build Outputs"
        LIB["rekordcrate library<br/>(always built)"]
        BIN["rekordcrate binary<br/>(required-features = cli)"]
    end
    
    CLI_FEATURE -.->|enables compilation of| BIN
    LIB -.->|used by| BIN
    
    subgraph "Dependencies"
        BINRW["binrw<br/>(binary parsing)"]
        QUICKXML["quick-xml<br/>(XML parsing)"]
        SERDE["serde<br/>(serialization)"]
    end
    
    LIB --> BINRW
    LIB --> QUICKXML
    LIB --> SERDE
    BIN --> CLAP_DEP
```

**CLI Feature Gating Architecture**

Sources: [Cargo.toml:18](), [Cargo.toml:31-37](), [Cargo.lock:150-157]()

## CLI Structure and Command Dispatch

The CLI implementation follows a standard Rust command-line application pattern using `clap`'s derive macros for declarative argument parsing.

### Core CLI Types

The CLI is built around two primary types defined at [src/main.rs:17-60]():

1. **`Cli` struct**: The top-level command parser that contains metadata (author, version, about text) and delegates to subcommands
2. **`Commands` enum**: Defines all available subcommands with their arguments

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MAIN["main()<br/>[src/main.rs:222-238]"]
        CLI_STRUCT["Cli struct<br/>#[derive(Parser)]<br/>[src/main.rs:17-23]"]
        PARSE["Cli::parse()"]
    end
    
    subgraph "Command Routing"
        COMMANDS_ENUM["Commands enum<br/>#[derive(Subcommand)]<br/>[src/main.rs:25-60]"]
        MATCH["match cli.command"]
    end
    
    subgraph "Command Implementations"
        LIST_PL["list_playlists(path)<br/>[src/main.rs:62-129]"]
        DUMP_PDB["dump_pdb(path, typ)<br/>[src/main.rs:139-167]"]
        DUMP_ANLZ["dump_anlz(path)<br/>[src/main.rs:131-137]"]
        DUMP_SETTING["dump_setting(path)<br/>[src/main.rs:169-176]"]
        DUMP_XML["dump_xml(path)<br/>[src/main.rs:178-185]"]
        GUESS_TYPE["guess_db_type(path, db_type)<br/>[src/main.rs:187-220]"]
    end
    
    subgraph "Library Modules"
        PDB_MOD["pdb::Header<br/>pdb::DatabaseType"]
        ANLZ_MOD["anlz::ANLZ"]
        SETTING_MOD["setting::Setting"]
        XML_MOD["xml::Document"]
    end
    
    MAIN --> CLI_STRUCT
    CLI_STRUCT --> PARSE
    PARSE --> COMMANDS_ENUM
    COMMANDS_ENUM --> MATCH
    
    MATCH -->|"ListPlaylists"| LIST_PL
    MATCH -->|"DumpPDB"| DUMP_PDB
    MATCH -->|"DumpANLZ"| DUMP_ANLZ
    MATCH -->|"DumpSetting"| DUMP_SETTING
    MATCH -->|"DumpXML"| DUMP_XML
    
    DUMP_PDB --> GUESS_TYPE
    
    LIST_PL --> PDB_MOD
    DUMP_PDB --> PDB_MOD
    DUMP_ANLZ --> ANLZ_MOD
    DUMP_SETTING --> SETTING_MOD
    DUMP_XML --> XML_MOD
```

**CLI Command Dispatch Flow**

Sources: [src/main.rs:17-60](), [src/main.rs:222-238]()

### Commands Enum Variants

Each variant in the `Commands` enum represents a CLI subcommand with its specific arguments:

| Command | Variant | Primary Argument | Optional Arguments | Purpose |
|---------|---------|------------------|-------------------|---------|
| `list-playlists` | `ListPlaylists` | `path: PathBuf` | None | Display playlist tree structure |
| `dump-anlz` | `DumpANLZ` | `path: PathBuf` | None | Parse and display analysis file |
| `dump-pdb` | `DumpPDB` | `path: PathBuf` | `db_type: Option<String>` | Parse and display database file |
| `dump-setting` | `DumpSetting` | `path: PathBuf` | None | Parse and display settings file |
| `dump-xml` | `DumpXML` | `path: PathBuf` | None | Parse and display XML file |

Sources: [src/main.rs:25-60]()

## Command Implementation Details

Each CLI command is implemented as a separate function that takes command-specific arguments and returns a `rekordcrate::Result<()>`. The functions follow a consistent pattern: open the file, parse using the appropriate library module, and print the results.

### Database Type Detection

The `guess_db_type()` function at [src/main.rs:187-220]() implements intelligent database type detection for PDB files. It combines explicit user input with filename-based heuristics:

```mermaid
graph TD
    START["guess_db_type(path, db_type)"]
    
    CLI_TYPE{"CLI arg<br/>db_type?"}
    FILE_NAME{"Extract<br/>file name"}
    FILE_CHECK{"File name<br/>matches?"}
    
    PLAIN_CLI["db_type_cli = Plain"]
    EXT_CLI["db_type_cli = Ext"]
    NO_CLI["db_type_cli = None"]
    
    PLAIN_FILE["db_type_file = Plain<br/>(export.pdb)"]
    EXT_FILE["db_type_file = Ext<br/>(exportExt.pdb)"]
    NO_FILE["db_type_file = None"]
    
    COMBINE{"Combine<br/>cli + file"}
    ERROR_NONE["Error:<br/>Cannot determine type"]
    USE_GUESS["Use single<br/>determined type"]
    MATCH_OK["Both match:<br/>Use type"]
    WARN_MISMATCH["Warning: Types differ<br/>Use CLI override"]
    
    RETURN["Return DatabaseType"]
    
    START --> CLI_TYPE
    CLI_TYPE -->|"plain"| PLAIN_CLI
    CLI_TYPE -->|"ext"| EXT_CLI
    CLI_TYPE -->|None| NO_CLI
    
    START --> FILE_NAME
    FILE_NAME --> FILE_CHECK
    FILE_CHECK -->|"export.pdb"| PLAIN_FILE
    FILE_CHECK -->|"exportExt.pdb"| EXT_FILE
    FILE_CHECK -->|other| NO_FILE
    
    PLAIN_CLI --> COMBINE
    EXT_CLI --> COMBINE
    NO_CLI --> COMBINE
    PLAIN_FILE --> COMBINE
    EXT_FILE --> COMBINE
    NO_FILE --> COMBINE
    
    COMBINE -->|"None + None"| ERROR_NONE
    COMBINE -->|"None + Some or Some + None"| USE_GUESS
    COMBINE -->|"Same types"| MATCH_OK
    COMBINE -->|"Different types"| WARN_MISMATCH
    
    ERROR_NONE --> RETURN
    USE_GUESS --> RETURN
    MATCH_OK --> RETURN
    WARN_MISMATCH --> RETURN
```

**Database Type Detection Logic**

The function supports three scenarios:
1. **Explicit specification**: User provides `--db-type` flag with value "plain" or "ext"
2. **Filename inference**: Detects "export.pdb" (Plain) or "exportExt.pdb" (Ext) automatically
3. **Conflict resolution**: If both are provided, uses CLI argument but warns if mismatch detected

Sources: [src/main.rs:187-220]()

### list-playlists Command

The `list_playlists()` function at [src/main.rs:62-129]() implements specialized logic for displaying playlist hierarchies as a tree:

```mermaid
graph LR
    subgraph "Input"
        FILE["PDB file<br/>(PathBuf)"]
    end
    
    subgraph "Parsing"
        READER["std::fs::File"]
        HEADER["Header::read_args()<br/>DatabaseType::Plain"]
        FILTER["Filter tables:<br/>PlainPageType::PlaylistTree"]
        PAGES["read_pages()"]
        ROWS["Extract PlainRow::PlaylistTreeNode"]
    end
    
    subgraph "Data Structure"
        HASHMAP["HashMap<br/>&lt;PlaylistTreeNodeId,<br/>Vec&lt;PlaylistTreeNode&gt;&gt;"]
        TREE["parent_id -> children"]
    end
    
    subgraph "Output"
        RECURSIVE["print_children_of()<br/>Recursive tree printer"]
        CONSOLE["Console output<br/>with folder/file icons"]
    end
    
    FILE --> READER
    READER --> HEADER
    HEADER --> FILTER
    FILTER --> PAGES
    PAGES --> ROWS
    ROWS -->|"group by parent_id"| HASHMAP
    HASHMAP --> TREE
    TREE --> RECURSIVE
    RECURSIVE --> CONSOLE
```

**list-playlists Processing Pipeline**

The function uses a `HashMap<PlaylistTreeNodeId, Vec<PlaylistTreeNode>>` to group playlist nodes by their parent ID, then recursively traverses the tree starting from root (ID 0). It prints folder icons (🗀) for folders and file icons (🗎) for playlists, with indentation reflecting hierarchy depth.

Sources: [src/main.rs:62-129]()

### Dump Commands

The dump commands follow a simpler pattern of parsing and pretty-printing:

| Function | Line Range | Key Library Type | Output Format |
|----------|------------|------------------|---------------|
| `dump_anlz()` | [src/main.rs:131-137]() | `ANLZ` | Debug format (`{:#?}`) |
| `dump_pdb()` | [src/main.rs:139-167]() | `Header` | Debug format with nested iteration |
| `dump_setting()` | [src/main.rs:169-176]() | `Setting` | Debug format with hex (`{:#04x?}`) |
| `dump_xml()` | [src/main.rs:178-185]() | `Document` | Debug format (`{:#?}`) |

The `dump_pdb()` function is unique in that it iterates through all tables, pages, and rows, providing the most detailed output:

```mermaid
graph TD
    START["dump_pdb(path, typ)"]
    OPEN["Open file"]
    HEADER["Parse Header"]
    PRINT_HEADER["Print header debug"]
    
    ITER_TABLES["Iterate tables<br/>(for each table)"]
    PRINT_TABLE["Print table index<br/>and page_type"]
    READ_PAGES["read_pages()<br/>(for table)"]
    
    ITER_PAGES["Iterate pages<br/>(for each page)"]
    PRINT_PAGE["Print page debug"]
    ITER_GROUPS["Iterate row_groups<br/>(for each group)"]
    PRINT_GROUP["Print row_group debug"]
    ITER_ROWS["Iterate present_rows()<br/>(for each row)"]
    PRINT_ROW["Print row debug"]
    
    START --> OPEN
    OPEN --> HEADER
    HEADER --> PRINT_HEADER
    PRINT_HEADER --> ITER_TABLES
    ITER_TABLES --> PRINT_TABLE
    PRINT_TABLE --> READ_PAGES
    READ_PAGES --> ITER_PAGES
    ITER_PAGES --> PRINT_PAGE
    PRINT_PAGE --> ITER_GROUPS
    ITER_GROUPS --> PRINT_GROUP
    PRINT_GROUP --> ITER_ROWS
    ITER_ROWS --> PRINT_ROW
```

**dump-pdb Nested Iteration Structure**

Sources: [src/main.rs:139-167]()

## Main Function and Error Handling

The `main()` function at [src/main.rs:222-238]() serves as the entry point and command dispatcher. It returns `rekordcrate::Result<()>`, allowing errors to propagate naturally using the `?` operator:

```mermaid
graph LR
    subgraph "Entry Point"
        MAIN["fn main()<br/>-> rekordcrate::Result&lt;()&gt;"]
        PARSE["Cli::parse()"]
    end
    
    subgraph "Command Dispatch"
        MATCH["match cli.command"]
        LIST["Commands::ListPlaylists"]
        DUMP_PDB["Commands::DumpPDB"]
        DUMP_ANLZ["Commands::DumpANLZ"]
        DUMP_SETTING["Commands::DumpSetting"]
        DUMP_XML["Commands::DumpXML"]
    end
    
    subgraph "Command Execution"
        CALL_LIST["list_playlists(&path)<br/>returns Result"]
        CALL_DUMP_PDB["guess_db_type() then<br/>dump_pdb(&path, db_type)"]
        CALL_DUMP_ANLZ["dump_anlz(&path)"]
        CALL_DUMP_SETTING["dump_setting(&path)"]
        CALL_DUMP_XML["dump_xml(&path)"]
    end
    
    subgraph "Error Handling"
        PROPAGATE["? operator<br/>propagates errors"]
        EXIT["Exit with error code<br/>or Ok(())"]
    end
    
    MAIN --> PARSE
    PARSE --> MATCH
    MATCH --> LIST
    MATCH --> DUMP_PDB
    MATCH --> DUMP_ANLZ
    MATCH --> DUMP_SETTING
    MATCH --> DUMP_XML
    
    LIST --> CALL_LIST
    DUMP_PDB --> CALL_DUMP_PDB
    DUMP_ANLZ --> CALL_DUMP_ANLZ
    DUMP_SETTING --> CALL_DUMP_SETTING
    DUMP_XML --> CALL_DUMP_XML
    
    CALL_LIST --> PROPAGATE
    CALL_DUMP_PDB --> PROPAGATE
    CALL_DUMP_ANLZ --> PROPAGATE
    CALL_DUMP_SETTING --> PROPAGATE
    CALL_DUMP_XML --> PROPAGATE
    
    PROPAGATE --> EXIT
```

**Main Function Control Flow**

The use of `rekordcrate::Result<()>` as the return type ensures that any errors from parsing, I/O operations, or file format issues are properly reported to the user. The Rust runtime automatically converts `Result::Err` returns from `main()` into non-zero exit codes.

Sources: [src/main.rs:222-238](), [src/main.rs:1-16]()

## Integration with Library Modules

Each command function imports and uses specific types from the rekordcrate library modules:

```mermaid
graph TB
    subgraph "CLI Commands"
        LIST["list_playlists()"]
        DUMP_PDB["dump_pdb()"]
        DUMP_ANLZ["dump_anlz()"]
        DUMP_SETTING["dump_setting()"]
        DUMP_XML["dump_xml()"]
    end
    
    subgraph "pdb Module"
        HEADER["pdb::Header"]
        DB_TYPE["pdb::DatabaseType"]
        PAGE_TYPE["pdb::PageType"]
        PLAIN_PAGE["pdb::PlainPageType"]
        PLAIN_ROW["pdb::PlainRow"]
        TREE_NODE["pdb::PlaylistTreeNode"]
        TREE_ID["pdb::PlaylistTreeNodeId"]
        ROW["pdb::Row"]
    end
    
    subgraph "anlz Module"
        ANLZ["anlz::ANLZ"]
    end
    
    subgraph "setting Module"
        SETTING["setting::Setting"]
    end
    
    subgraph "xml Module"
        DOCUMENT["xml::Document"]
    end
    
    subgraph "binrw Crate"
        BINREAD["BinRead trait"]
    end
    
    LIST --> HEADER
    LIST --> DB_TYPE
    LIST --> PAGE_TYPE
    LIST --> PLAIN_PAGE
    LIST --> PLAIN_ROW
    LIST --> TREE_NODE
    LIST --> TREE_ID
    LIST --> ROW
    
    DUMP_PDB --> HEADER
    DUMP_PDB --> DB_TYPE
    DUMP_PDB --> ROW
    
    DUMP_ANLZ --> ANLZ
    DUMP_SETTING --> SETTING
    DUMP_XML --> DOCUMENT
    
    HEADER -.implements.-> BINREAD
    ANLZ -.implements.-> BINREAD
    SETTING -.implements.-> BINREAD
```

**CLI to Library Module Dependencies**

The CLI leverages the library's type system to provide strongly-typed parsing. All binary formats use the `BinRead` trait from the `binrw` crate (imported at [src/main.rs:9]()), while XML uses `quick-xml`'s deserialization (used at [src/main.rs:181]()).

Sources: [src/main.rs:9-15](), [src/main.rs:62-185]()

## Testing

While the CLI itself has minimal direct test coverage (as it primarily orchestrates library functions), the underlying library modules are extensively tested. The CLI's correctness is validated through:

1. **Library module tests**: Comprehensive tests for PDB, ANLZ, Setting, and XML parsing
2. **Integration tests**: Tests like [tests/test_pdb_num_rows.rs:1-107]() verify that the parsing operations used by CLI commands work correctly
3. **Manual testing**: The CLI commands serve as manual integration test tools during development

The test at [tests/test_pdb_num_rows.rs:13-41]() demonstrates the same parsing pattern used by `list_playlists()` and `dump_pdb()`, validating that the approach correctly reads all rows from database files.

Sources: [tests/test_pdb_num_rows.rs:1-107]()

---

