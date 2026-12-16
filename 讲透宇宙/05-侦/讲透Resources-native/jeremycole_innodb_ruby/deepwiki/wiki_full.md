# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [README.md](README.md)
- [innodb_ruby.gemspec](innodb_ruby.gemspec)
- [lib/innodb/version.rb](lib/innodb/version.rb)

</details>



This page provides an introduction to the innodb_ruby repository, a Ruby library designed for parsing and analyzing InnoDB file formats. The library serves as a tool for examining the internal structures of MySQL's InnoDB storage engine, offering insights that are not easily accessible through MySQL's standard interfaces.

## Purpose and Scope

innodb_ruby is a specialized tool designed to expose the internal file structures of InnoDB databases. Its primary purposes are:

1. **Learning tool**: Enhances understanding of InnoDB's internal structures by implementing them in Ruby
2. **Teaching tool**: Enables interactive investigation of on-disk structures
3. **Investigative tool**: Provides detailed information about InnoDB's storage usage and structure
4. **Debugging tool**: Helps validate changes to InnoDB structures or behaviors

This overview covers the high-level architecture, key components, and capabilities of the innodb_ruby library. For specific details about command-line tools, see [Command-Line Tools](#3), and for in-depth coverage of InnoDB storage structures, refer to [InnoDB Storage Structures](#4).

Sources: [README.md:5-15](), [innodb_ruby.gemspec:10-12]()

## System Architecture

The following diagram illustrates the high-level architecture of the innodb_ruby system:

```mermaid
graph TD
    CLI["CLI Tools"] --> Core["Innodb Core Module"]
    
    subgraph "Core Components"
        Core --> Space["Space Management"]
        Core --> Page["Page Parsing"]
        Core --> Index["Index System"]
        Core --> Log["Transaction Logs"]
        Core --> DD["Data Dictionary"]
        Core --> SDI["Serialized Dictionary Information"]
    end
    
    subgraph "Command Line Interfaces"
        CLI --> InnodbSpace["innodb_space"]
        CLI --> InnodbLog["innodb_log"]
    end
    
    Space --> FileSystem["File System Access"]
    Page --> PageTypes["Various Page Types"]
    Index --> Record["Record System"]
    Record --> Field["Field System"]
    Field --> DataType["Data Type System"]
```

The architecture consists of:

1. **CLI Tools**: Command-line interfaces for analyzing InnoDB data
2. **Core Module**: Central component providing access to specialized subsystems
3. **Specialized Components**: Systems for handling specific aspects of InnoDB data structures

Sources: [innodb_ruby.gemspec:18-20]()

## Data Flow

The following diagram shows how data flows through the innodb_ruby system:

```mermaid
flowchart TD
    IBDFile[".ibd File"] --> Space["Innodb::Space"]
    LogFile["Log Files"] --> LogGroup["Innodb::LogGroup"]
    
    Space --> Pages["InnoDB Pages"]
    LogGroup --> LogBlocks["Log Blocks"]
    
    Pages --> PageParser["Page Parser"]
    LogBlocks --> LogReader["Log Reader"]
    
    PageParser --> PageType["Determine Page Type"]
    LogReader --> LogRecords["Log Records"]
    
    PageType --> IndexPage["Index Page"]
    PageType --> FspPage["FSP Page"]  
    PageType --> InodePage["Inode Page"]
    PageType --> OtherTypes["Other Page Types"]
    
    IndexPage --> Records["Records"]
    Records --> Fields["Fields"]
    Fields --> DataTypes["Data Types"]
```

This diagram illustrates how innodb_ruby processes raw InnoDB files:

1. InnoDB data files (.ibd) are processed by `Innodb::Space`
2. InnoDB log files are processed by `Innodb::LogGroup`
3. Raw data is parsed into structured objects (pages, records, fields)
4. Different page types are identified and specialized parsers are used

Sources: [innodb_ruby.gemspec:10-12]()

## Key Components

### Core Module

The core module serves as the foundation of the library, providing classes and methods for accessing and manipulating InnoDB data structures. It includes:

- Space management
- Page parsing
- Index handling
- Record and field processing
- Log analysis

### Command-Line Tools

innodb_ruby provides two main command-line tools:

| Tool | Purpose | Primary Class |
|------|---------|--------------|
| `innodb_space` | Analyze tablespace files (.ibd files) | `Innodb::Space` |
| `innodb_log` | Analyze transaction log files | `Innodb::LogGroup` |

These tools provide various subcommands for different types of analysis, such as page dumps, index traversal, and space summary.

Sources: [innodb_ruby.gemspec:20]()

### Page Hierarchy

InnoDB stores data in pages of various types. innodb_ruby can parse and analyze all these page types:

```mermaid
classDiagram
    class Page {
        +buffer
        +space
        +page_type
        +parse()
    }
    
    class FspHdrXdes {
        +fsp_header()
        +each_xdes()
    }
    
    class Index {
        +page_header()
        +each_record()
    }
    
    class Inode {
        +each_inode()
    }
    
    class TrxSys {
        +trx_sys()
    }
    
    class UndoLog {
        +undo_page_header()
    }
    
    class Blob {
        +blob_header()
    }
    
    Page <|-- FspHdrXdes
    Page <|-- Index
    Page <|-- Inode
    Page <|-- TrxSys
    Page <|-- UndoLog
    Page <|-- Blob
```

This hierarchy shows the base `Page` class and its specialized implementations for different page types.

### Record and Field System

```mermaid
classDiagram
    class Record {
        +key
        +row
        +header
    }
    
    class Field {
        +name
        +data_type
        +value(cursor, record)
    }
    
    class DataType {
        +type_name
        +value(data)
    }
    
    class RecordDescriber {
        +key(name, type)
        +row(name, type)
    }
    
    Record --> Field : contains
    Field --> DataType : uses
    RecordDescriber --> Record : describes
```

The record and field system allows parsing of InnoDB records (rows) and their fields (columns), providing type-aware interpretation of raw data.

## Dependency Structure

innodb_ruby has the following key dependencies:

| Dependency | Purpose |
|------------|---------|
| `bindata` | Reading and writing binary data |
| `digest-crc` | CRC checksum calculation |
| `bigdecimal` | Precise decimal calculations |
| `histogram` | Statistical analysis |
| `getoptlong` | Command-line option parsing |

Sources: [innodb_ruby.gemspec:24-29](), [Gemfile.lock:4-10]()

## Version Information

The current version of innodb_ruby is 0.14.0. The library requires Ruby 2.6 or higher.

Sources: [lib/innodb/version.rb:4](), [innodb_ruby.gemspec:22]()

## Limitations and Caveats

As noted in the project documentation, innodb_ruby is not intended for critical production usage. The code may contain bugs and could potentially be dangerous. Neither its internal APIs nor its output are considered stable and may change at any time.

Different components of the library may have varying levels of maturity, as development is primarily driven by the immediate needs of the authors.

Sources: [README.md:6-15]()

## Resources

For more detailed information, users can refer to:

- The [innodb_ruby wiki](https://github.com/jeremycole/innodb_ruby/wiki)
- The [RubyGems page for innodb_ruby](http://rubygems.org/gems/innodb_ruby), which provides online documentation
- The individual wiki pages linked in this overview for specific components and functionality

Sources: [README.md:17-20]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb.rb](lib/innodb.rb)
- [lib/innodb/data_dictionary.rb](lib/innodb/data_dictionary.rb)
- [lib/innodb/system.rb](lib/innodb/system.rb)
- [lib/innodb/undo_record.rb](lib/innodb/undo_record.rb)
- [spec/innodb/page_spec.rb](spec/innodb/page_spec.rb)
- [spec/innodb/system_spec.rb](spec/innodb/system_spec.rb)

</details>



This document outlines the high-level architecture of the `innodb_ruby` library, explaining the core components and their interactions. It focuses on the static structure of the codebase rather than runtime behavior. For information about using the command-line tools, see [Command-Line Tools](#3).

## System Overview

The `innodb_ruby` library is designed to parse and analyze InnoDB storage structures from MySQL database files. It provides programmatic access to internal InnoDB structures like tablespaces, pages, indexes, and transaction logs without requiring a running MySQL server.

```mermaid
graph TD
    subgraph "Library Entry Points"
        Space["Innodb::Space"]
        System["Innodb::System"]
        LogGroup["Innodb::LogGroup"]
    end
    
    subgraph "File Types"
        IBD[".ibd files"]
        IBDATA["ibdata files"]
        LOG["ib_logfile* files"]
    end
    
    IBD --> Space
    IBDATA --> Space
    Space --> System
    LOG --> LogGroup
    
    Space --> Page["Innodb::Page hierarchy"]
    LogGroup --> LogBlock["Innodb::LogBlock"]
    
    Page --> Index["Innodb::Page::Index"]
    Page --> FspHdr["Innodb::Page::FspHdrXdes"]
    Page --> Inode["Innodb::Page::Inode"]
    Page --> Other["Other page types..."]
    
    Index --> Record["Innodb::Record"]
    Record --> Field["Innodb::Field"]
    Field --> DataType["Innodb::DataType"]
```

Sources: [lib/innodb.rb:5-15](), [lib/innodb/system.rb:5-24]()

## Core Components

### Module Structure

The `innodb_ruby` codebase is organized into a main `Innodb` module with various classes representing different aspects of InnoDB storage. The core components and their dependencies are loaded in [lib/innodb.rb]().

```mermaid
classDiagram
    class Innodb {
        +debug?()
        +debug=(value)
    }
    
    class System {
        -spaces
        -data_dictionary
        +system_space()
        +space(space_id)
        +add_space(space)
        +index_by_name(table_name, index_name)
    }
    
    class Space {
        -system
        -pages
        +page(page_number)
        +index(root_page_number, describer)
    }
    
    class Page {
        +buffer
        +parse()
        +cursor(position)
        +fil_header
    }
    
    class Index {
        +root
        +describer
        +each_record_in_page()
    }
    
    class Record {
        +key
        +row
        +header
    }
    
    class Field {
        +name
        +position
        +type
        +value(cursor, record)
    }
    
    class DataType {
        +parse_value(data)
    }
    
    Innodb <-- System
    System --> Space : contains
    Space --> Page : contains
    Space --> Index : contains
    Index --> Record : contains
    Record --> Field : contains
    Field --> DataType : uses
```

Sources: [lib/innodb.rb:5-84](), [lib/innodb/system.rb:5-187]()

### System Class

The `Innodb::System` class represents an entire InnoDB database system, including the system tablespace and any attached single-table tablespaces. It serves as the highest-level container for accessing InnoDB data structures.

Key responsibilities:
- Managing connections to tablespace files
- Providing access to the data dictionary
- Locating and loading individual tables and indexes

```ruby
# Example of how the System class is used:
system = Innodb::System.new("path/to/ibdata1")
index = system.index_by_name("my_table", "PRIMARY")
```

Sources: [lib/innodb/system.rb:5-187]()

### Space Class

The `Innodb::Space` class represents a single tablespace file (either system tablespace or individual table tablespace). It manages access to pages within the tablespace and provides methods to access different structural elements.

Key responsibilities:
- Reading and caching pages from the tablespace file
- Parsing different page types
- Accessing indexes, extents, and other structures

Sources: [lib/innodb/system.rb:41-46](), [lib/innodb/system.rb:76-88]()

### Page Hierarchy

Pages are the fundamental storage unit in InnoDB. The `Innodb::Page` base class provides common functionality for all page types, with specialized subclasses handling specific page formats.

```mermaid
classDiagram
    class Page {
        +buffer
        +space
        +fil_header
        +fil_trailer
        +page_type
        +cursor()
        +parse()
    }
    
    class FspHdrXdes {
        +fsp_header()
        +each_xdes()
    }
    
    class Index {
        +page_header()
        +record_cursor()
        +each_record()
    }
    
    class Inode {
        +each_inode()
    }
    
    class TrxSys {
        +trx_sys()
    }
    
    class UndoLog {
        +undo_page_header()
    }
    
    class Blob {
        +blob_header()
    }
    
    Page <|-- FspHdrXdes
    Page <|-- Index
    Page <|-- Inode
    Page <|-- TrxSys
    Page <|-- UndoLog
    Page <|-- Blob
```

Sources: [lib/innodb/page.rb](), [spec/innodb/page_spec.rb:5-137]()

## Data Processing Flow

The typical flow of data processing in innodb_ruby starts with opening a tablespace file and then traversing through various structures to extract and analyze data.

```mermaid
flowchart TD
    subgraph "Input Files"
        IBDFile[".ibd File"]
        LogFile["Log File"]
    end
    
    subgraph "Initial Parsing"
        IBDFile --> Space["Innodb::Space"]
        LogFile --> LogGroup["Innodb::LogGroup"]
    end
    
    subgraph "Page Level"
        Space --> FetchPage["space.page(number)"]
        FetchPage --> ParsePage["Innodb::Page.parse"]
        ParsePage --> PageType{"Determine Page Type"}
    end
    
    PageType -->|"INDEX"| IndexPage["Innodb::Page::Index"]
    PageType -->|"FSP_HDR/XDES"| FspPage["Innodb::Page::FspHdrXdes"]
    PageType -->|"INODE"| InodePage["Innodb::Page::Inode"]
    PageType -->|"Other"| OtherPage["Other Page Types"]
    
    subgraph "Record Level"
        IndexPage --> Records["page.each_record"]
        Records --> Fields["record.key/row fields"]
    end
    
    subgraph "System Level"
        System["Innodb::System"] --> SpaceById["system.space(id)"]
        System --> IndexByName["system.index_by_name"]
        SpaceById --> FetchPage
        IndexByName --> BtreeTraversal["index.cursor"]
    end
```

Sources: [lib/innodb/system.rb:25-55](), [spec/innodb/system_spec.rb:5-115]()

## Data Dictionary

The data dictionary manages metadata about database objects. In innodb_ruby, there are two implementations:

1. `SysDataDictionary` - Parses the traditional InnoDB data dictionary stored in system tables
2. `SdiDataDictionary` - Parses the newer Serialized Dictionary Information (SDI) format

```mermaid
classDiagram
    class DataDictionary {
        +tablespaces
        +tables
        +indexes
        +columns
        +refresh()
    }
    
    class SysDataDictionary {
        +populate_data_dictionary()
    }
    
    class SdiDataDictionary {
        +populate_data_dictionary()
    }
    
    class System {
        -internal_data_dictionary
        +data_dictionary
    }
    
    DataDictionary <|-- SysDataDictionary
    DataDictionary <|-- SdiDataDictionary
    System --> DataDictionary : contains
```

Sources: [lib/innodb/data_dictionary.rb:7-47](), [lib/innodb/system.rb:51-58]()

## Record and Field System

Records and fields represent the actual data stored in InnoDB tables. The library parses these structures to expose the data in a readable format.

```mermaid
classDiagram
    class Record {
        +key
        +row
        +header
    }
    
    class Field {
        +name
        +position
        +data_type
        +value(cursor, record)
    }
    
    class DataType {
        +type_name
        +value(data)
    }
    
    class RecordDescriber {
        +key(name, type)
        +row(name, type)
    }
    
    Record --> Field : contains
    Field --> DataType : uses
    RecordDescriber --> Record : describes
```

Sources: [lib/innodb/undo_record.rb:25-46]()

## Transaction System and Undo Logs

InnoDB's transaction system is represented by several components that handle undo logs, redo logs, and transaction history.

```mermaid
classDiagram
    class UndoRecord {
        +header
        +undo_no
        +table_id
        +trx_id
        +key
        +row
        +prev_by_history()
    }
    
    class UndoLog {
        +undo_page
        +each_record()
    }
    
    class LogGroup {
        +logs
    }
    
    class LogBlock {
        +header
        +parse_record()
    }
    
    class LogRecord {
        +type
        +space_id
        +page_number
        +payload
    }
    
    UndoLog --> UndoRecord : contains
    LogGroup --> LogBlock : contains
    LogBlock --> LogRecord : contains
```

Sources: [lib/innodb/undo_record.rb:7-315]()

## Integration with External Tools

The library can be used directly as a Ruby library or through the command-line interfaces `innodb_space` and `innodb_log`.

| Tool | Purpose | Primary Class |
|------|---------|--------------|
| `innodb_space` | Analyze tablespace files | `Innodb::Space` |
| `innodb_log` | Analyze transaction log files | `Innodb::LogGroup` |

For more information about the command-line tools, see [Command-Line Tools](#3).

Sources: [lib/innodb.rb:76-84]()

## Overall Class Hierarchy

The following table summarizes the main classes in the library and their relationships:

| Class | Responsibility | Contains | Used By |
|-------|----------------|----------|---------|
| `Innodb::System` | Manage entire InnoDB system | Spaces, DataDictionary | CLI tools |
| `Innodb::Space` | Manage a tablespace file | Pages, Indexes | System |
| `Innodb::Page` | Base class for page types | - | Space |
| `Innodb::Page::Index` | Index page structure | Records | Space |
| `Innodb::Record` | Record structure | Fields | Page::Index |
| `Innodb::Field` | Field structure | - | Record |
| `Innodb::DataType` | Data type parsing | - | Field |
| `Innodb::LogGroup` | Manage log files | LogBlocks | CLI tools |
| `Innodb::UndoLog` | Manage undo logs | UndoRecords | System |

Sources: [lib/innodb.rb:38-84](), [lib/innodb/system.rb:5-187]()

## Configuration

The `innodb_ruby` library has minimal configuration options. The main system-wide setting is debug mode, which can be enabled to get more verbose output:

```ruby
Innodb.debug = true  # Enable debug output
Innodb.debug?        # Check if debug mode is enabled
```

Sources: [lib/innodb.rb:6-14]()

For more detailed information on specific components, refer to the respective pages in this wiki:
- [Core Components](#2.1) for details on the main modules
- [Data Types and Fields](#2.2) for information on data type handling
- [InnoDB Storage Structures](#4) for deeper explanations of storage formats

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb.rb](lib/innodb.rb)
- [lib/innodb/data_dictionary.rb](lib/innodb/data_dictionary.rb)
- [lib/innodb/stats.rb](lib/innodb/stats.rb)
- [lib/innodb/system.rb](lib/innodb/system.rb)
- [lib/innodb/undo_record.rb](lib/innodb/undo_record.rb)
- [spec/innodb/page_spec.rb](spec/innodb/page_spec.rb)
- [spec/innodb/stats_spec.rb](spec/innodb/stats_spec.rb)
- [spec/innodb/system_spec.rb](spec/innodb/system_spec.rb)

</details>



This page documents the fundamental building blocks of the innodb_ruby library that form the foundation for all InnoDB storage structure analysis. These core components provide a comprehensive framework for parsing and analyzing InnoDB tablespaces, pages, records, and logs.

For information about data types and field representation, see [Data Types and Fields](#2.2).

## Core Module Structure

The `Innodb` module serves as the top-level namespace for all components in the library. It provides basic debugging functionality and includes all the submodules and classes.

```mermaid
classDiagram
    class Innodb {
        +debug?()
        +debug=(value)
    }
    Innodb --> System
    Innodb --> Space
    Innodb --> Page
    Innodb --> Index
    Innodb --> Record
    Innodb --> Field
    Innodb --> DataDictionary
    Innodb --> LogGroup
    Innodb --> Stats
    
    class System {
        +spaces
        +data_dictionary
        +orphans
        +config
        +system_space()
        +mysql_space()
        +add_space()
        +space(space_id)
        +space_by_table_name()
        +index_by_name()
    }
    
    class Space {
        +space_id
        +pages
        +page(page_number)
        +each_page()
        +each_xdes()
        +index(root_page_number)
    }
    
    class Page {
        +buffer
        +space
        +page_type
        +parse()
        +cursor()
        +fil_header
    }
    
    class DataDictionary {
        +tablespaces
        +tables
        +indexes
        +columns
        +refresh()
        +populated?()
    }
    
    class LogGroup {
        +logs
        +read_log_block()
        +log_block_at_lsn()
    }
    
    class Stats {
        +data
        +increment()
        +get()
        +reset()
        +print_report()
    }
```

Sources: [lib/innodb.rb:1-85](), [lib/innodb/system.rb:1-187](), [lib/innodb/data_dictionary.rb:1-48](), [lib/innodb/stats.rb:1-45]()

## Primary Component Relationships

The following diagram shows how the core components interact to analyze InnoDB data structures:

```mermaid
flowchart TD
    subgraph "System Management"
        System["Innodb::System"]
        Space["Innodb::Space"]
        DD["Innodb::DataDictionary"]
    end
    
    subgraph "Page Management"
        Page["Innodb::Page"]
        FspPage["Page::FspHdrXdes"]
        IndexPage["Page::Index"]
        InodePage["Page::Inode"]
        TrxSysPage["Page::TrxSys"]
        UndoLogPage["Page::UndoLog"]
        BlobPage["Page::Blob"]
    end
    
    subgraph "Record Management"
        Index["Innodb::Index"]
        Record["Innodb::Record"]
        Field["Innodb::Field"]
    end
    
    subgraph "Log Management"
        LogGroup["Innodb::LogGroup"]
        Log["Innodb::Log"]
        LogBlock["Innodb::LogBlock"]
        LogRecord["Innodb::LogRecord"]
    end
    
    System -->|"manages"| Space
    System -->|"contains"| DD
    Space -->|"contains"| Page
    Page -->|"specialized as"| FspPage
    Page -->|"specialized as"| IndexPage
    Page -->|"specialized as"| InodePage
    Page -->|"specialized as"| TrxSysPage
    Page -->|"specialized as"| UndoLogPage
    Page -->|"specialized as"| BlobPage
    Space -->|"provides"| Index
    Index -->|"contains"| Record
    Record -->|"contains"| Field
    System -->|"manages"| LogGroup
    LogGroup -->|"contains"| Log
    Log -->|"contains"| LogBlock
    LogBlock -->|"contains"| LogRecord
```

Sources: [lib/innodb.rb:35-82](), [lib/innodb/system.rb:5-186](), [spec/innodb/page_spec.rb:5-137](), [spec/innodb/system_spec.rb:5-115]()

## System Component

The `Innodb::System` class represents an entire InnoDB database system, providing access to the system tablespace, individual table tablespaces, and the data dictionary. It serves as the main entry point for analyzing an InnoDB database.

Key responsibilities:
- Managing tablespaces (system tablespace and individual table tablespaces)
- Providing access to the data dictionary
- Handling orphaned tablespaces (tables defined in the data dictionary but missing their tablespace files)
- Creating and providing access to indexes

```mermaid
classDiagram
    class System {
        +config: Hash
        +spaces: Hash[space_id → Space]
        +orphans: Array
        +data_dictionary: DataDictionary
        +system_space(): Space
        +mysql_space(): Space
        +add_space(space): void
        +add_space_file(filename): void
        +add_table(table_name): void
        +space(space_id): Space
        +space_by_table_name(table_name): Space
        +index_by_name(table_name, index_name): Index
        +each_space(): Enumerator
        +each_orphan(): Enumerator
    }
```

The System class is initialized with a path to the system tablespace file (ibdata1) and optional data directory path:

```ruby
system = Innodb::System.new("path/to/ibdata1", data_directory: "path/to/data_dir")
```

The System maintains references to all tablespaces by their space ID and provides methods to locate tablespaces by table name or space ID:

```ruby
system.space(7)                      # Get space with ID 7
system.space_by_table_name("my_table") # Get space for table "my_table"
```

Sources: [lib/innodb/system.rb:3-186](), [spec/innodb/system_spec.rb:5-115]()

## Space Component

The `Innodb::Space` class represents a single tablespace file (either the system tablespace or an individual table tablespace). It provides methods to access pages within the tablespace and creates specialized page objects based on page type.

Key responsibilities:
- Reading and caching tablespace pages
- Creating appropriate page type objects
- Providing access to indexes
- Managing extent descriptors (XDES)

```mermaid
classDiagram
    class Space {
        +space_id: Integer
        +size: Integer
        +page_size: Integer
        +pages: Hash[page_number → Page]
        +page(page_number): Page
        +page_data(page_number): String
        +each_page(): Enumerator
        +each_xdes(): Enumerator
        +index(root_page, describer): Index
    }
```

When a page is requested, the Space class reads the page data, determines the page type, and creates the appropriate specialized page object:

```ruby
space = Innodb::Space.new("path/to/tablespace.ibd")
page0 = space.page(0)  # Returns a FspHdrXdes page
page3 = space.page(3)  # Returns an Index page if page 3 is an index page
```

Sources: [lib/innodb/system.rb:68-69](), [lib/innodb.rb:68]()

## Page Component

The `Innodb::Page` class is the base class for all InnoDB page types. It provides common functionality for page parsing and access. Specialized subclasses exist for different page types, such as `FspHdrXdes`, `Index`, `Inode`, `TrxSys`, `UndoLog`, and `Blob`.

Key responsibilities:
- Parsing page headers and trailers
- Calculating and verifying checksums
- Creating cursors for navigating page content
- Providing access to page metadata

```mermaid
classDiagram
    class Page {
        +buffer: String
        +space: Space
        +fil_header: Hash
        +fil_trailer: Hash
        +page_type: Symbol
        +cursor(pos): BufferCursor
        +parse(): Page
        +checksum_innodb(): Integer
        +corrupt?(): Boolean
    }
    
    Page <|-- FspHdrXdes: extends
    Page <|-- Index: extends
    Page <|-- Inode: extends
    Page <|-- TrxSys: extends
    Page <|-- UndoLog: extends
    Page <|-- Blob: extends
    
    class FspHdrXdes {
        +fsp_header(): Hash
        +each_xdes(): Enumerator
    }
    
    class Index {
        +page_header(): Hash
        +record_cursor(): BufferCursor
        +each_record(): Enumerator
    }
    
    class Inode {
        +each_inode(): Enumerator
    }
    
    class TrxSys {
        +trx_sys(): Hash
    }
    
    class UndoLog {
        +undo_page_header(): Hash
        +undo_segment_header(): Hash
    }
    
    class Blob {
        +blob_header(): Hash
        +blob_data(): String
    }
```

Page types are determined by values in the page header, and the `Page.parse` method creates the appropriate specialized page object:

```ruby
page = Innodb::Page.parse(space, page_data)  # Returns the appropriate page subclass
```

Sources: [lib/innodb.rb:39-49](), [spec/innodb/page_spec.rb:5-137]()

## Data Dictionary Component

The `Innodb::DataDictionary` class provides access to metadata about tablespaces, tables, indexes, and columns. It's populated either from the system tablespace (for pre-MySQL 8.0) or from Serialized Dictionary Information (SDI) for MySQL 8.0+.

Key responsibilities:
- Storing and providing access to tablespace metadata
- Storing and providing access to table metadata
- Storing and providing access to index metadata
- Storing and providing access to column metadata

```mermaid
classDiagram
    class DataDictionary {
        +tablespaces: Tablespaces
        +tables: Tables
        +indexes: Indexes
        +columns: Columns
        +refresh(): void
        +populated?(): Boolean
    }
    
    DataDictionary --> Tablespaces: contains
    DataDictionary --> Tables: contains
    DataDictionary --> Indexes: contains
    DataDictionary --> Columns: contains
    
    class Tablespaces {
        +add(tablespace): void
        +find(criteria): Tablespace
        +count(): Integer
    }
    
    class Tables {
        +add(table): void
        +find(criteria): Table
        +count(): Integer
    }
    
    class Indexes {
        +add(index): void
        +find(criteria): Index
        +count(): Integer
    }
    
    class Columns {
        +add(column): void
        +find(criteria): Column
        +count(): Integer
    }
```

The Data Dictionary is used by the System class to provide a mapping between logical database objects (tables, indexes) and physical storage structures (tablespaces, pages).

Sources: [lib/innodb/data_dictionary.rb:1-48](), [lib/innodb/system.rb:17-57]()

## Record Management Components

Record management is handled by several interrelated classes:

1. `Innodb::Index`: Represents an InnoDB index structure and provides navigation through the B+tree
2. `Innodb::Record`: Represents a single record in an index page
3. `Innodb::Field`: Represents a field within a record
4. `Innodb::RecordDescriber`: Defines the structure of records (key and non-key fields)

```mermaid
classDiagram
    class Index {
        +root_page: IndexPage
        +record_describer: RecordDescriber
        +levels: Integer
        +root_page_number: Integer
        +space: Space
        +node_size_limit(): Integer
        +leaf_size_limit(): Integer
        +recurse(): void
        +each_record(): Enumerator
    }
    
    class Record {
        +key: Array
        +row: Array
        +sys: Hash
        +header: Hash
        +page: IndexPage
        +key_string(): String
        +row_string(): String
        +compare_key(other_key): Integer
    }
    
    class Field {
        +name: Symbol
        +position: Integer
        +data_type: DataType
        +nullable: Boolean
        +value(cursor, record): Object
        +length(record): Integer
        +extern(cursor, record): Boolean
    }
    
    class RecordDescriber {
        +key(name, *type): void
        +row(name, *type): void
        +type(type_symbol): DataType
        +field_names(): Array
    }
    
    Index --> IndexPage: uses
    Index --> Record: contains
    Record --> Field: contains
    Index --> RecordDescriber: uses
```

These components work together to interpret the binary data in index pages and convert it into structured records with typed fields.

Sources: [lib/innodb.rb:65-76](), [lib/innodb/undo_record.rb:7-315]()

## Log Management Components

Transaction log management is handled by several classes:

1. `Innodb::LogGroup`: Represents a group of InnoDB log files
2. `Innodb::Log`: Represents a single InnoDB log file
3. `Innodb::LogBlock`: Represents a single block within a log file
4. `Innodb::LogRecord`: Represents a single log record
5. `Innodb::LogReader`: Provides functionality for reading and iterating through log records

```mermaid
classDiagram
    class LogGroup {
        +logs: Array[Log]
        +read_log_block(lsn): LogBlock
        +log_block_at_lsn(lsn): LogBlock
    }
    
    class Log {
        +size: Integer
        +start_lsn: Integer
        +end_lsn: Integer
        +read_block(offset): LogBlock
    }
    
    class LogBlock {
        +block_number: Integer
        +data_length: Integer
        +first_rec_offset: Integer
        +record_at_offset(offset): LogRecord
        +each_record(): Enumerator
    }
    
    class LogRecord {
        +type: Symbol
        +space_id: Integer
        +page_number: Integer
        +payload: String
        +parse(): Hash
    }
    
    class LogReader {
        +start_lsn: Integer
        +current_lsn: Integer
        +each_record(): Enumerator
    }
    
    LogGroup --> Log: contains
    Log --> LogBlock: contains
    LogBlock --> LogRecord: contains
    LogGroup --> LogReader: uses
```

These components allow the analysis of InnoDB transaction logs for recovery, debugging, and auditing purposes.

Sources: [lib/innodb.rb:76-81]()

## Statistics Component

The `Innodb::Stats` class provides a simple mechanism for collecting statistics during operation of the innodb_ruby library. It's useful for debugging, comparison, and correctness checking.

```mermaid
classDiagram
    class Stats {
        +data: Hash[Symbol → Integer]
        +increment(name, value): void
        +get(name): Integer
        +reset(): void
        +print_report(io): void
    }
```

The Stats class collects counts for named statistics (typically symbols) and provides methods to increment, retrieve, and reset these statistics. It also provides a method to print a report of all collected statistics.

```ruby
Innodb::Stats.increment(:pages_read)         # Increment a statistic by 1
Innodb::Stats.increment(:bytes_read, 16384)  # Increment a statistic by a specific amount
Innodb::Stats.get(:pages_read)              # Get the current value of a statistic
Innodb::Stats.print_report                  # Print a report of all statistics
```

Sources: [lib/innodb/stats.rb:1-45](), [spec/innodb/stats_spec.rb:1-45]()

## Component Initialization Flow

The following diagram shows the typical initialization flow when using the innodb_ruby library:

```mermaid
sequenceDiagram
    participant Client
    participant System as "Innodb::System"
    participant Space as "Innodb::Space"
    participant Page as "Innodb::Page"
    participant DD as "Innodb::DataDictionary"
    
    Client->>System: new("path/to/ibdata1")
    activate System
    System->>Space: new("path/to/ibdata1")
    activate Space
    Space-->>System: space object
    System->>DD: new()
    activate DD
    DD-->>System: data_dictionary object
    
    System->>Space: page(0)
    Space->>Page: parse(space, page_data)
    activate Page
    Page-->>Space: specialized page object
    deactivate Page
    Space-->>System: page object
    
    System->>System: add_all_ibd_files()
    loop for each .ibd file
        System->>Space: new("path/to/table.ibd")
        Space-->>System: space object
    end
    
    System->>System: populate_data_dictionary()
    System->>DD: refresh()
    DD-->>System: refreshed data_dictionary
    
    System-->>Client: system object
    deactivate DD
    deactivate Space
    deactivate System
```

Sources: [lib/innodb/system.rb:25-62]()

## Summary

The core components of innodb_ruby provide a comprehensive framework for analyzing InnoDB storage structures:

- **System**: Entry point managing multiple tablespaces and the data dictionary
- **Space**: Representing a single tablespace file and its pages
- **Page**: Base class for all page types with specialized subclasses
- **Data Dictionary**: Metadata about tablespaces, tables, indexes, and columns
- **Record Management**: Components for parsing and interpreting records and fields
- **Log Management**: Components for parsing and interpreting transaction logs
- **Statistics**: Tools for collecting and reporting operational statistics

Together, these components allow for deep analysis and inspection of InnoDB data at various levels of granularity, from the entire system down to individual fields within records.

---

# Page: Data Types and Fields

# Data Types and Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/innodb_ruby_generate_mysql_collations](bin/innodb_ruby_generate_mysql_collations)
- [lib/innodb/data_type.rb](lib/innodb/data_type.rb)
- [lib/innodb/field.rb](lib/innodb/field.rb)
- [lib/innodb/mysql_collation.rb](lib/innodb/mysql_collation.rb)
- [lib/innodb/mysql_collations.rb](lib/innodb/mysql_collations.rb)
- [lib/innodb/page/index.rb](lib/innodb/page/index.rb)
- [spec/innodb/data_type_spec.rb](spec/innodb/data_type_spec.rb)
- [spec/innodb/mysql_collation_spec.rb](spec/innodb/mysql_collation_spec.rb)

</details>



## Overview

This page documents the data type system in innodb_ruby, which enables the library to interpret raw bytes from InnoDB storage files into meaningful data values. The data type system is essential for accurately parsing and displaying record data within index pages and other storage structures.

For information about record structures and indexes that use these data types, see [Indexes and Records](#4.2).

Sources: [lib/innodb/data_type.rb:1-122](), [lib/innodb/field.rb:1-112]()

## Data Type System Architecture

The data type system in innodb_ruby is designed to handle the variety of data types supported by InnoDB. It provides a flexible framework for interpreting binary data according to MySQL's type definitions.

### Class Hierarchy

```mermaid
classDiagram
    class DataType {
        +type_name
        +modifiers
        +properties
        +value(data)
        +length()
        +variable?()
        +blob?()
        +name()
    }
    
    class Integer {
        +TINYINT
        +SMALLINT
        +MEDIUMINT
        +INT
        +BIGINT
        +value(data)
    }
    
    class Character {
        +CHAR
        +VARCHAR
        +value(data)
    }
    
    class Binary {
        +BINARY
        +VARBINARY
        +BLOB
        +value(data)
    }
    
    class DateTime {
        +DATE
        +TIME
        +DATETIME
        +TIMESTAMP
        +value(data)
    }
    
    class Decimal {
        +DECIMAL
        +value(data)
    }
    
    class HasNumericModifiers {
        +coerce_modifiers(modifiers)
    }
    
    class HasStringListModifiers {
        +coerce_modifiers(modifiers)
        +formatted_modifiers()
    }
    
    DataType <|-- Integer
    DataType <|-- Character
    DataType <|-- Binary
    DataType <|-- DateTime
    DataType <|-- Decimal
    
    Integer --|> HasNumericModifiers
    Character --|> HasStringListModifiers
```

The base `DataType` class provides common functionality for all data types, while specialized subclasses handle specific type behaviors.

Sources: [lib/innodb/data_type.rb:6-120]()

### Type Registration Mechanism

```mermaid
flowchart TD
    A["Innodb::DataType.parse(type_string)"] --> B{"Is type registered?"}
    B -->|"Yes"| C["Find specialized class"]
    B -->|"No"| D["Raise error"]
    C --> E["Create data type instance"]
    E --> F["Return typed object"]
    
    subgraph "Registration Process"
        G["DataType.register_specialization(type, class)"] --> H["Add to specialized_classes hash"]
        I["class Integer < DataType\nspecialization_for :INTEGER"] --> G
    end
```

Data types are registered using a specialization mechanism that maps type symbols (like `:INT` or `:VARCHAR`) to their implementing classes.

Sources: [lib/innodb/data_type.rb:11-25](), [lib/innodb/data_type.rb:101-119]()

## Core Data Types

innodb_ruby implements several data type categories to handle the various types of data stored in InnoDB tables.

### Integer Types

Integer types in InnoDB have different sizes and can be signed or unsigned:

| Type | Size (bytes) | Range (Signed) | Range (Unsigned) |
|------|--------------|----------------|------------------|
| TINYINT | 1 | -128 to 127 | 0 to 255 |
| SMALLINT | 2 | -32,768 to 32,767 | 0 to 65,535 |
| MEDIUMINT | 3 | -8,388,608 to 8,388,607 | 0 to 16,777,215 |
| INT | 4 | -2,147,483,648 to 2,147,483,647 | 0 to 4,294,967,295 |
| BIGINT | 8 | -9,223,372,036,854,775,808 to 9,223,372,036,854,775,807 | 0 to 18,446,744,073,709,551,615 |

InnoDB stores signed integers using a special encoding where the sign bit is reversed, requiring conversion during reading.

Sources: [spec/innodb/data_type_spec.rb:29-153]()

### Character Types

Character data types handle text with various character sets and collations:

| Type | Storage | Description |
|------|---------|-------------|
| CHAR | Fixed-length | Fixed size padded with spaces |
| VARCHAR | Variable-length | Prefixed with length information |
| TEXT (TINYTEXT, TEXT, MEDIUMTEXT, LONGTEXT) | Variable-length | Stored with length prefix |

Character type handling leverages MySQL's collation system for proper interpretation.

Sources: [spec/innodb/data_type_spec.rb:7-26](), [lib/innodb/mysql_collation.rb:1-62]()

### Binary Types

Binary types store raw byte data without character set interpretation:

| Type | Storage | Description |
|------|---------|-------------|
| BINARY | Fixed-length | Fixed size padded with null bytes |
| VARBINARY | Variable-length | Prefixed with length information |
| BLOB (TINYBLOB, BLOB, MEDIUMBLOB, LONGBLOB) | Variable-length | Can be stored externally (off-page) |

BLOB data that exceeds a certain size is stored in separate pages and referenced from the record.

## Field System

Fields combine data types with additional metadata to represent columns in InnoDB tables.

### Field Structure

```mermaid
classDiagram
    class Field {
        +position: Integer
        +name: String
        +data_type: DataType
        +nullable: Boolean
        +nullable?()
        +null?(record)
        +extern?(record)
        +variable?()
        +fixed?()
        +blob?()
        +length(record)
        +value(cursor, record)
    }
    
    class ExternReference {
        +space_id: Integer
        +page_number: Integer
        +offset: Integer
        +length: Integer
    }
    
    class DataType {
        +type_name
        +modifiers
        +properties
        +value(data)
        +length()
    }
    
    Field --> DataType: uses
    Field --> ExternReference: creates for\nexternally stored data
```

Each field has a position, name, data type, and nullability flag. The field is responsible for interpreting raw data using its data type.

Sources: [lib/innodb/field.rb:8-110]()

### Data Flow: From Raw Bytes to Typed Values

```mermaid
flowchart TD
    A["Raw byte buffer"] --> B["Cursor positioned at field"]
    B --> C{"Is field NULL?"}
    C -->|"Yes"| D["Return :NULL"]
    C -->|"No"| E{"Is data external?"}
    E -->|"Yes"| F["Read local part + external reference"]
    E -->|"No"| G["Read field data"]
    F --> H["Interpret with DataType"]
    G --> H
    H --> I["Typed value"]
    
    subgraph "Field.value method"
        C
        D
        E
        F
        G
    end
    
    subgraph "DataType.value method"
        H
    end
```

When reading a field's value, innodb_ruby first checks if the field is NULL. If not, it reads the appropriate number of bytes and passes them to the data type for interpretation.

Sources: [lib/innodb/field.rb:78-93]()

## External Data References

For large values (particularly BLOBs and long TEXT fields), InnoDB may store the data outside the record, in separate pages.

### External Data Structure

```mermaid
classDiagram
    class ExternReference {
        +space_id: Integer
        +page_number: Integer
        +offset: Integer
        +length: Integer
    }
    
    class Field {
        +extern?(record)
        +extern(cursor, record)
    }
    
    class Page_Blob {
        +blob_header()
        +blob_data()
        +next_blob_page()
    }
    
    Field --> ExternReference: creates
    ExternReference --> Page_Blob: points to
```

An external reference contains the space ID, page number, offset, and length of the externally stored data.

Sources: [lib/innodb/field.rb:10-16](), [lib/innodb/field.rb:98-109]()

## Record Integration

Data types and fields are integrated with the record parsing system to read actual data from InnoDB pages.

### Record, Field and Data Type Relationships

```mermaid
flowchart TD
    A["Innodb::Page::Index"] --> B["UserRecord"]
    B --> C["Record Header"]
    B --> D["Field Descriptors"]
    D --> E["Field"]
    E --> F["DataType"]
    
    subgraph "Page Structure"
        A
    end
    
    subgraph "Record Structure"
        B
        C
        D
    end
    
    subgraph "Field System"
        E
        F
    end
    
    G["Record Describer"] --> E
```

When parsing records from index pages, innodb_ruby uses field definitions to interpret the record data into properly typed values.

Sources: [lib/innodb/page/index.rb:62-76](), [lib/innodb/page/index.rb:627-661]()

## Character Set and Collation Support

innodb_ruby includes support for MySQL's character sets and collations to properly interpret string data.

### Collation Registry

The MySQL collation system is represented by the `MysqlCollation` class, which maintains a registry of collations with their properties.

```mermaid
classDiagram
    class MysqlCollation {
        +id: Integer
        +name: String
        +character_set_name: String
        +mbminlen: Integer
        +mbmaxlen: Integer
        +fixed?()
        +variable?()
    }
    
    class MysqlCollations {
        +collations: Array
        +collations_by_id: Hash
        +collations_by_name: Hash
        +by_id(id)
        +by_name(name)
    }
    
    MysqlCollations --> MysqlCollation: contains
```

The library includes a comprehensive list of MySQL collations, each with information about minimum and maximum byte length per character.

Sources: [lib/innodb/mysql_collation.rb:4-61](), [lib/innodb/mysql_collations.rb:3-293]()

## Usage in Code

To use the data type system, you typically:

1. Parse a type definition into a DataType object:
   ```ruby
   type = Innodb::DataType.parse("VARCHAR(255)")
   ```

2. Create fields with data types:
   ```ruby
   field = Innodb::Field.new(position, name, type_definition, *properties)
   ```

3. Use fields to read values from record data:
   ```ruby
   value = field.value(cursor, record)
   ```

Sources: [lib/innodb/data_type.rb:101-119](), [lib/innodb/field.rb:26-31](), [lib/innodb/field.rb:78-87]()

## Summary

The data types and fields system in innodb_ruby provides a robust framework for interpreting the raw binary data stored in InnoDB files. By understanding the different data types and how they're represented, the library can accurately extract and display the content of database records.

This system is a critical part of the library's ability to parse and analyze InnoDB storage structures, working in conjunction with the page and record parsing components to provide a complete view of the stored data.

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/innodb_log](bin/innodb_log)
- [bin/innodb_space](bin/innodb_space)
- [lib/innodb/inode.rb](lib/innodb/inode.rb)
- [lib/innodb/log_group.rb](lib/innodb/log_group.rb)
- [lib/innodb/log_reader.rb](lib/innodb/log_reader.rb)
- [lib/innodb/page.rb](lib/innodb/page.rb)
- [lib/innodb/space.rb](lib/innodb/space.rb)

</details>



This page documents the command-line tools provided by the innodb_ruby library for analyzing and inspecting InnoDB storage structures. innodb_ruby comes with two primary command-line utilities: `innodb_space` for examining tablespace files and `innodb_log` for examining transaction log files. These tools offer powerful diagnostic capabilities for database administrators, developers, and anyone interested in understanding the internals of InnoDB storage.

For general architecture information about the innodb_ruby library, see [Architecture](#2).

## Overview of Available Tools

```mermaid
flowchart LR
    subgraph "Command-Line Tools"
        innodb_space["bin/innodb_space"]
        innodb_log["bin/innodb_log"]
    end

    subgraph "Core Library Components"
        Space["Innodb::Space"]
        Page["Innodb::Page"]
        Index["Innodb::Index"]
        LogGroup["Innodb::LogGroup"]
        LogReader["Innodb::LogReader"]
    end

    innodb_space --> Space
    innodb_space --> Page
    innodb_space --> Index
    
    innodb_log --> LogGroup
    innodb_log --> LogReader
```

Sources: [bin/innodb_space:1-11](), [bin/innodb_log:1-6]()

## innodb_space

The `innodb_space` tool allows you to examine and analyze InnoDB tablespace files (both system tablespaces like `ibdata1` and individual tablespace files with `.ibd` extension).

### Usage

```
innodb_space <options> <mode>
```

The tool can be invoked in two primary ways:

1. **Using system tablespace mode**:
   ```
   innodb_space -s ibdata1 [-T table-name [-I index-name [-R record-offset]]] [options] <mode>
   ```
   This approach uses the data dictionary within the system tablespace to automatically generate record describers for tables and indexes.

2. **Using individual tablespace file mode**:
   ```
   innodb_space -f file-name.ibd [-r ./describer.rb -d DescriberClass] [options] <mode>
   ```
   This approach works directly with `.ibd` files, optionally allowing custom record describers.

Sources: [bin/innodb_space:1214-1226]()

### Common Options

| Option | Description |
|--------|-------------|
| `--help`, `-?` | Print usage information |
| `--trace`, `-t` | Enable tracing of data reads |
| `--system-space-file`, `-s <arg>` | Load the system tablespace file(s) |
| `--table-name`, `-T <name>` | Use the specified table name |
| `--index-name`, `-I <name>` | Use the specified index name |
| `--space-file`, `-f <file>` | Load the specified tablespace file |
| `--page`, `-p <page>` | Operate on the specified page |
| `--record`, `-R <offset>` | Operate on the record at the specified offset |
| `--level`, `-l <level>` | Operate on the specified B-tree level |
| `--list`, `-L <list>` | Operate on the specified list |
| `--fseg-id`, `-F <fseg_id>` | Operate on the specified file segment |
| `--require`, `-r <file>` | Load a Ruby file (useful for record describers) |
| `--describer`, `-d <describer>` | Use the specified record describer |

Sources: [bin/innodb_space:1228-1286]()

### Available Modes

The `innodb_space` tool supports numerous modes for different types of analysis. Here are some of the most important ones:

```mermaid
graph TD
    innodb_space["bin/innodb_space"]
    
    subgraph "Space Analysis Modes"
        space_summary["space-summary"]
        space_index_pages_summary["space-index-pages-summary"]
        space_page_type_summary["space-page-type-summary"]
        space_lists["space-lists"]
        space_extents["space-extents"]
        space_extents_illustrate["space-extents-illustrate"]
        space_indexes["space-indexes"]
    end
    
    subgraph "Page Analysis Modes"
        page_dump["page-dump"]
        page_validate["page-validate"]
        page_illustrate["page-illustrate"]
        page_records["page-records"]
    end
    
    subgraph "Index Analysis Modes"
        index_recurse["index-recurse"]
        index_digraph["index-digraph"]
        index_record_offsets["index-record-offsets"]
    end
    
    subgraph "Data Dictionary Modes"
        data_dictionary_tables["data-dictionary-tables"]
        data_dictionary_columns["data-dictionary-columns"]
        data_dictionary_indexes["data-dictionary-indexes"]
    end
    
    innodb_space --> space_summary
    innodb_space --> space_index_pages_summary
    innodb_space --> space_page_type_summary
    innodb_space --> space_lists
    innodb_space --> space_extents
    innodb_space --> space_extents_illustrate
    innodb_space --> space_indexes
    
    innodb_space --> page_dump
    innodb_space --> page_validate
    innodb_space --> page_illustrate
    innodb_space --> page_records
    
    innodb_space --> index_recurse
    innodb_space --> index_digraph
    innodb_space --> index_record_offsets
    
    innodb_space --> data_dictionary_tables
    innodb_space --> data_dictionary_columns
    innodb_space --> data_dictionary_indexes
```

Sources: [bin/innodb_space:245-301](), [bin/innodb_space:1289-1409]()

#### Space Analysis Modes

| Mode | Description |
|------|-------------|
| `space-summary` | Summarize all pages within a tablespace |
| `space-index-pages-summary` | Summarize all 'INDEX' pages within a tablespace |
| `space-page-type-summary` | Summarize page types and their counts |
| `space-lists` | Print information about the lists in the space |
| `space-extents` | Print information about extents in the space |
| `space-extents-illustrate` | Visual representation of extent usage |
| `space-indexes` | List all indexes in the space |

Sources: [bin/innodb_space:245-426]()

#### Page Analysis Modes

| Mode | Description |
|------|-------------|
| `page-dump` | Dump details about a specific page |
| `page-validate` | Validate a page for corruption |
| `page-illustrate` | Visual representation of page content |
| `page-records` | List all records on a page |

Sources: [bin/innodb_space:814-924]()

#### Index Analysis Modes

| Mode | Description |
|------|-------------|
| `index-recurse` | Recursively print B-tree structure |
| `index-digraph` | Generate a graphviz digraph of the B-tree |
| `index-record-offsets` | List record offsets in an index |

Sources: [bin/innodb_space:1065-1144]()

### Example Commands

**Examining a tablespace overview:**
```
innodb_space -f example.ibd space-summary
```

**Looking at the structure of an index:**
```
innodb_space -f example.ibd -p 3 index-recurse
```

**Visualizing page content:**
```
innodb_space -f example.ibd -p 4 page-illustrate
```

**Analyzing the data dictionary:**
```
innodb_space -s ibdata1 data-dictionary-tables
```

Sources: [bin/innodb_space:175-242](), [bin/innodb_space:1065-1094](), [bin/innodb_space:925-1001](), [bin/innodb_space:195-208]()

## innodb_log

The `innodb_log` tool allows you to examine and analyze InnoDB transaction log files (typically named `ib_logfile0`, `ib_logfile1`, etc.). It provides capabilities for examining log block headers, reading individual log records, and following the log as new entries are added.

### Usage

```
innodb_log [-d] [-l <lsn>] -f <log file> <mode>
```

Sources: [bin/innodb_log:64]()

### Common Options

| Option | Description |
|--------|-------------|
| `--help`, `-?` | Print usage information |
| `--log-file`, `-f` | Load an InnoDB redo log file (repeat for multiple files) |
| `--dump-blocks`, `-d` | Dump block header, trailer, and record |
| `--lsn <number>`, `-l` | Use the specified log sequence number |

Sources: [bin/innodb_log:66-77]()

### Available Modes

```mermaid
graph TD
    innodb_log["bin/innodb_log"]
    
    subgraph "Log Analysis Modes"
        log_summary["log-summary"]
        log_follow_tail_summary["log-follow-tail-summary"]
        log_record_summary["log-record-summary"]
        record_dump["record-dump"]
    end
    
    innodb_log --> log_summary
    innodb_log --> log_follow_tail_summary
    innodb_log --> log_record_summary
    innodb_log --> record_dump
```

Sources: [bin/innodb_log:79-90]()

| Mode | Description |
|------|-------------|
| `log-summary` | Display a summary of each block within the logs |
| `log-follow-tail-summary` | Follow the tail of the log and print newly logged records |
| `log-record-summary` | Print a summary of each log record following a given LSN |
| `record-dump` | Dump the contents of a specific log record |

Sources: [bin/innodb_log:8-56]()

### Example Commands

**Viewing a summary of log blocks:**
```
innodb_log -f ib_logfile0 log-summary
```

**Following new log entries (similar to `tail -f`):**
```
innodb_log -f ib_logfile0 log-follow-tail-summary
```

**Examining records from a specific LSN:**
```
innodb_log -f ib_logfile0 -l 12345678 log-record-summary
```

**Dumping a specific log record:**
```
innodb_log -f ib_logfile0 -l 12345678 record-dump
```

Sources: [bin/innodb_log:8-56]()

## Internal Structure and Data Flow

The following diagram illustrates how the command-line tools interact with the innodb_ruby library components to read and analyze InnoDB storage files:

```mermaid
flowchart TD
    subgraph "Command-Line Interface"
        space_cli["bin/innodb_space"]
        log_cli["bin/innodb_log"]
    end
    
    subgraph "File Formats"
        ibd_files[".ibd Tablespace Files"]
        log_files["ib_logfile* Transaction Logs"]
    end
    
    subgraph "Core Components"
        Space["Innodb::Space"]
        Page["Innodb::Page and Subtypes"]
        Index["Innodb::Index"]
        Record["Innodb::Record"]
        
        LogGroup["Innodb::LogGroup"]
        LogReader["Innodb::LogReader"]
        LogRecord["Innodb::LogRecord"]
    end
    
    space_cli --> Space
    Space --> Page
    Space --> Index
    Index --> Record
    
    log_cli --> LogGroup
    LogGroup --> LogReader
    LogReader --> LogRecord
    
    ibd_files --> Space
    log_files --> LogGroup
```

Sources: [lib/innodb/space.rb:1-5](), [lib/innodb/page.rb:5-9](), [bin/innodb_space:6](), [bin/innodb_log:6](), [lib/innodb/log_group.rb:1-4](), [lib/innodb/log_reader.rb:1-3]()

The data flow within the tools works as follows:

1. **For innodb_space**:
   - The tool opens the specified tablespace file(s) using `Innodb::Space`
   - It navigates the space structure using `Innodb::Page` objects for different page types
   - For index analysis, it uses `Innodb::Index` to traverse B-tree structures
   - Specific page types (Index, FspHdr, Inode, etc.) are handled by specialized subclasses of `Innodb::Page`

2. **For innodb_log**:
   - The tool opens the specified log file(s) using `Innodb::LogGroup`
   - It creates a `LogReader` to access log records at specific LSNs
   - Log blocks and records are parsed to extract transaction information

Sources: [lib/innodb/space.rb:6-27](), [lib/innodb/page.rb:67-99](), [lib/innodb/log_group.rb:5-37](), [lib/innodb/log_reader.rb:4-27]()

## Common Use Cases

The innodb_ruby command-line tools are particularly valuable in the following scenarios:

1. **Database Forensics**:
   - Recovering data from corrupt databases when normal MySQL utilities fail
   - Analyzing database structure without access to a running MySQL instance

2. **Performance Analysis**:
   - Examining page fill rates and record counts
   - Identifying fragmentation issues

3. **Educational Purposes**:
   - Learning about InnoDB storage structures
   - Understanding B-tree implementation details

4. **Troubleshooting**:
   - Diagnosing corrupt pages
   - Analyzing transaction logs to understand crash recovery

Sources: [bin/innodb_space:146-171](), [bin/innodb_space:814-888](), [bin/innodb_log:25-40]()

For a deeper understanding of how these tools relate to InnoDB storage structures, see [InnoDB Storage Structures](#4).

---

# Page: innodb_space CLI

# innodb_space CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/innodb_space](bin/innodb_space)
- [lib/innodb/page.rb](lib/innodb/page.rb)
- [lib/innodb/space.rb](lib/innodb/space.rb)
- [spec/innodb/checksum_spec.rb](spec/innodb/checksum_spec.rb)
- [spec/innodb/space_spec.rb](spec/innodb/space_spec.rb)
- [spec/innodb/xdes_spec.rb](spec/innodb/xdes_spec.rb)
- [spec/innodb_spec.rb](spec/innodb_spec.rb)
- [spec/spec_helper.rb](spec/spec_helper.rb)

</details>



The `innodb_space` CLI is a command-line tool for analyzing and exploring InnoDB tablespace files. It provides various commands to examine the internal structure of InnoDB storage, including tablespaces, pages, indexes, and records. This tool is invaluable for database administrators, developers, and anyone troubleshooting InnoDB storage issues or wanting to understand how InnoDB organizes data.

For information about analyzing InnoDB transaction logs, see [innodb_log CLI](#3.2).

## Architecture Overview

The `innodb_space` CLI is built on top of the core `innodb_ruby` library, which provides the underlying functionality for parsing and interpreting InnoDB storage structures. The CLI provides a user-friendly interface to access this functionality.

```mermaid
flowchart TD
    CLI["innodb_space CLI"]
    Core["Innodb Core Library"]
    
    subgraph "Command Line Interface"
        CLI --> CommandParser["Command & Options Parser"]
        CommandParser --> Commands["Commands (space-summary, page-dump, etc.)"]
    end
    
    subgraph "Core Library Components"
        Core --> Space["Innodb::Space"]
        Core --> Page["Innodb::Page"]
        Core --> Index["Innodb::Index"]
        Core --> System["Innodb::System"]
    end
    
    Commands --> Space
    Commands --> Page
    Commands --> Index
    Commands --> System
    
    Space --> FileParsing["File Parsing"]
    Page --> PageParsing["Page Type Detection & Parsing"]
    Index --> IndexTraversal["Index Structure Traversal"]
    System --> DataDictionary["Data Dictionary Access"]
```

Sources: [bin/innodb_space:1-205](), [lib/innodb/space.rb:1-50](), [lib/innodb/page.rb:1-30]()

## Basic Usage

The `innodb_space` CLI can be invoked with various options and commands to analyze different aspects of InnoDB storage.

### Command Syntax

```
innodb_space [options] <mode>
```

### Common Invocation Patterns

There are two main ways to use the tool:

1. Analyzing a system tablespace with data dictionary support:
   ```
   innodb_space -s ibdata1 [-T table-name [-I index-name]] [options] <mode>
   ```

2. Analyzing a single-table tablespace:
   ```
   innodb_space -f file-name.ibd [-r ./describer.rb -d DescriberClass] [options] <mode>
   ```

Sources: [bin/innodb_space:1212-1226]()

### Key Options

| Option | Description |
|--------|-------------|
| `--system-space-file, -s <file>` | Load system tablespace file(s) |
| `--space-file, -f <file>` | Load a tablespace file |
| `--table-name, -T <name>` | Specify table name (with -s) |
| `--index-name, -I <name>` | Specify index name (with -T) |
| `--page, -p <page>` | Operate on specific page number |
| `--record, -R <offset>` | Operate on record at specific offset |
| `--level, -l <level>` | Operate on specific B-tree level |
| `--fseg-id, -F <fseg_id>` | Operate on specific file segment |
| `--require, -r <file>` | Load Ruby file with record describers |
| `--describer, -d <class>` | Use specific record describer class |

Sources: [bin/innodb_space:1228-1286]()

## Available Modes

The CLI offers a wide range of analysis modes for different purposes. They can be grouped into several categories:

```mermaid
classDiagram
    class "innodb_space CLI" {
        +Command Modes
    }
    
    class "System Information" {
        +system-spaces
        +data-dictionary-tables
        +data-dictionary-columns
        +data-dictionary-indexes
    }
    
    class "Space Analysis" {
        +space-summary
        +space-index-pages-summary
        +space-page-type-summary
        +space-lists
        +space-indexes
        +space-extents
        +space-extents-illustrate
        +space-lsn-age-illustrate
    }
    
    class "Page Analysis" {
        +page-dump
        +page-account
        +page-validate
        +page-directory-summary
        +page-records
        +page-illustrate
    }
    
    class "Index Analysis" {
        +index-recurse
        +index-record-offsets
        +index-level-summary
        +index-digraph
    }
    
    class "Record Analysis" {
        +record-dump
        +record-history
    }
    
    "innodb_space CLI" --> "System Information"
    "innodb_space CLI" --> "Space Analysis"
    "innodb_space CLI" --> "Page Analysis"
    "innodb_space CLI" --> "Index Analysis"
    "innodb_space CLI" --> "Record Analysis"
```

Sources: [bin/innodb_space:1288-1464]()

### System Information Modes

These modes provide information about the system tablespace and data dictionary:

| Mode | Description |
|------|-------------|
| `system-spaces` | Lists all tablespaces in the InnoDB system |
| `data-dictionary-tables` | Shows tables defined in the data dictionary |
| `data-dictionary-columns` | Shows columns defined in the data dictionary |
| `data-dictionary-indexes` | Shows indexes defined in the data dictionary |

Sources: [bin/innodb_space:176-243]()

### Space Analysis Modes

These modes analyze entire tablespaces:

| Mode | Description |
|------|-------------|
| `space-summary` | Shows page type, LSN, and pointers for all pages |
| `space-index-pages-summary` | Shows details of index pages |
| `space-page-type-summary` | Shows statistics about different page types |
| `space-lists` | Shows file space lists (free, free_frag, etc.) |
| `space-indexes` | Lists all indexes in the tablespace |
| `space-extents` | Shows extent descriptors |
| `space-extents-illustrate` | Visual illustration of extents |
| `space-lsn-age-illustrate` | Visual illustration of page LSN ages |

Sources: [bin/innodb_space:245-580]()

### Page Analysis Modes

These modes analyze individual pages:

| Mode | Description |
|------|-------------|
| `page-dump` | Dumps raw page contents |
| `page-account` | Shows which structure owns a page |
| `page-validate` | Validates page structure integrity |
| `page-directory-summary` | Shows page directory entries |
| `page-records` | Lists all records in a page |
| `page-illustrate` | Visual illustration of page layout |

Sources: [bin/innodb_space:642-1011]()

### Index Analysis Modes

These modes analyze index structures:

| Mode | Description |
|------|-------------|
| `index-recurse` | Recursively traverses an index B-tree |
| `index-record-offsets` | Lists record offsets in an index |
| `index-level-summary` | Shows pages at a specific B-tree level |
| `index-digraph` | Generates Graphviz DOT representation |

Sources: [bin/innodb_space:1042-1171]()

### Record Analysis Modes

These modes analyze individual records:

| Mode | Description |
|------|-------------|
| `record-dump` | Dumps a specific record's contents |
| `record-history` | Shows history of an index record |

Sources: [bin/innodb_space:1013-1041]()

## Data Flow and Processing

The following diagram shows the data flow through the `innodb_space` CLI when processing InnoDB storage structures:

```mermaid
flowchart TD
    subgraph "Input"
        IBD[".ibd File"]
        IBDATA["ibdata File"]
    end
    
    subgraph "innodb_space CLI"
        CLI["Command Parser"]
        CLI -->|"-f file.ibd"| SpaceFile["Space File Mode"]
        CLI -->|"-s ibdata1"| SystemSpace["System Space Mode"]
        
        SpaceFile --> SpaceObj["Innodb::Space Object"]
        SystemSpace --> SysObj["Innodb::System Object"]
        SysObj --> SpaceObj
        
        SpaceObj --> PageAccess["Page Access"]
        PageAccess --> PageParsing["Page Type Detection & Parsing"]
        
        PageParsing -->|"FIL Header"| PageType{"Page Type"}
        
        PageType -->|"FSP_HDR/XDES"| FspPage["File Space Page"]
        PageType -->|"INDEX"| IndexPage["Index Page"]
        PageType -->|"INODE"| InodePage["Inode Page"]
        PageType -->|"Other"| OtherPage["Other Page Types"]
    end
    
    subgraph "Analysis & Output"
        FspPage --> ExtentInfo["Extent Information"]
        IndexPage --> RecordInfo["Record Information"]
        IndexPage --> BTreeInfo["B-Tree Structure"]
        InodePage --> SegmentInfo["File Segment Information"]
        
        ExtentInfo --> SpaceOutput["Space Analysis Output"]
        RecordInfo --> RecordOutput["Record Analysis Output"]
        BTreeInfo --> IndexOutput["Index Analysis Output"]
        SegmentInfo --> SegmentOutput["Segment Analysis Output"]
    end
```

Sources: [bin/innodb_space:245-314](), [lib/innodb/page.rb:74-99](), [lib/innodb/space.rb:226-244]()

## Key Commands and Examples

### Space Summary

The `space-summary` command provides a high-level overview of all pages in a tablespace:

```
innodb_space -f example.ibd space-summary
```

This outputs a table showing page number, type, previous/next page pointers, and LSN for each page in the tablespace.

Sources: [bin/innodb_space:245-262]()

### Page Illustration

The `page-illustrate` command provides a visual representation of the internal layout of a page:

```
innodb_space -f example.ibd -p 3 page-illustrate
```

This shows a byte-by-byte map of the page, with different regions highlighted differently.

Sources: [bin/innodb_space:925-1011]()

### Index Traversal

The `index-recurse` command recursively traverses an index B-tree:

```
innodb_space -f example.ibd -p 3 index-recurse
```

This outputs the hierarchical structure of the index, showing nodes, pointers, and record contents.

Sources: [bin/innodb_space:1065-1093]()

### Space Extent Illustration

The `space-extents-illustrate` command visualizes the allocation of extents in a tablespace:

```
innodb_space -f example.ibd space-extents-illustrate
```

This creates a visual map of the tablespace, showing which pages are allocated to which indexes.

Sources: [bin/innodb_space:465-512]()

## Page and Space Structures

The CLI interacts with various InnoDB storage structures. Here's a diagram showing the hierarchy of these structures:

```mermaid
classDiagram
    class Space {
        +space_id
        +size
        +pages
        +page_size
        +system_space?()
        +page(page_number)
        +each_page()
        +each_index()
    }
    
    class Page {
        +offset
        +type
        +lsn
        +prev
        +next
        +fil_header
        +fil_trailer
        +checksum_valid?()
    }
    
    class FspHdrXdes {
        +fsp_header
        +each_xdes()
        +each_list()
    }
    
    class Index {
        +id
        +root
        +recurse()
        +each_page_at_level()
    }
    
    class Record {
        +key
        +row
        +header
        +offset
        +string
    }
    
    class Xdes {
        +start_page
        +end_page
        +state
        +fseg_id
        +each_page_status()
    }
    
    Space "1" --> "*" Page: contains
    Page <|-- FspHdrXdes
    Page <|-- IndexPage
    Page <|-- InodePage
    IndexPage "*" --> "*" Record: contains
    Space "1" --> "*" Index: contains
    Space "1" --> "*" Xdes: contains
```

Sources: [lib/innodb/space.rb:1-100](), [lib/innodb/page.rb:1-100]()

## Command Execution Flow

When you run an `innodb_space` command, it follows this general execution flow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "innodb_space CLI"
    participant Space as "Innodb::Space"
    participant Page as "Innodb::Page"
    participant Index as "Innodb::Index"
    
    User->>CLI: Run command with options
    CLI->>CLI: Parse options
    
    alt System space mode
        CLI->>Space: Create system space
        Space->>CLI: Return space object
        CLI->>Space: Load data dictionary
    else File space mode
        CLI->>Space: Create file space
        Space->>CLI: Return space object
    end
    
    alt Page analysis
        CLI->>Space: Get page(page_number)
        Space->>Page: Parse page data
        Page->>Space: Return page object
        Space->>CLI: Return page object
        CLI->>Page: Execute page command
        Page->>CLI: Return results
    else Index analysis
        CLI->>Space: Get index(root_page)
        Space->>Index: Create index
        Index->>Space: Return index object
        Space->>CLI: Return index object
        CLI->>Index: Execute index command
        Index->>CLI: Return results
    else Space analysis
        CLI->>Space: Execute space command
        Space->>CLI: Return results
    end
    
    CLI->>User: Format and display results
```

Sources: [bin/innodb_space:1-100]()

## Error Handling

The CLI includes various error-handling mechanisms to deal with invalid inputs or corrupted pages:

- If a page doesn't exist, it returns `nil`
- If a page is corrupted, it can detect this with `page.corrupt?`
- If a command requires a specific page type, it validates this before proceeding
- Invalid options or commands show usage information

Sources: [bin/innodb_space:1205-1212](), [lib/innodb/page.rb:492-496]()

## Extending the CLI

The `innodb_space` CLI can be extended with custom record describers to parse application-specific table structures:

```
innodb_space -f example.ibd -r ./my_describer.rb -d MyDescriberClass index-recurse
```

This allows the tool to understand and properly display the contents of your specific tables.

Sources: [bin/innodb_space:1280-1286]()

## Summary

The `innodb_space` CLI is a powerful tool for analyzing InnoDB storage structures. It provides a wide range of commands to examine tablespaces, pages, indexes, records, and other internal structures. Whether you're troubleshooting database issues, performing forensic analysis, or just learning about InnoDB internals, this tool provides valuable insights into how InnoDB organizes and stores data.

---

# Page: innodb_log CLI

# innodb_log CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/innodb_log](bin/innodb_log)
- [lib/innodb/inode.rb](lib/innodb/inode.rb)
- [lib/innodb/log.rb](lib/innodb/log.rb)
- [lib/innodb/log_block.rb](lib/innodb/log_block.rb)
- [lib/innodb/log_group.rb](lib/innodb/log_group.rb)
- [lib/innodb/log_reader.rb](lib/innodb/log_reader.rb)
- [lib/innodb/log_record.rb](lib/innodb/log_record.rb)
- [lib/innodb/util/buffer_cursor.rb](lib/innodb/util/buffer_cursor.rb)
- [spec/innodb/log_block_spec.rb](spec/innodb/log_block_spec.rb)
- [spec/innodb/log_spec.rb](spec/innodb/log_spec.rb)
- [spec/innodb/util/buffer_cursor_spec.rb](spec/innodb/util/buffer_cursor_spec.rb)

</details>



The `innodb_log` CLI is a command-line tool within the innodb_ruby suite designed for analyzing and interpreting InnoDB transaction log files. It provides various modes to extract meaningful information from InnoDB's redo logs, making it useful for database administrators, developers, and anyone investigating InnoDB transaction logs for troubleshooting, forensics, or educational purposes. For information about analyzing InnoDB tablespace files, see the [innodb_space CLI](#3.1).

## Overview

The `innodb_log` CLI reads InnoDB redo log files (`ib_logfile*`) and provides several ways to parse and display their contents. The tool can handle multiple log files that make up a log group and provides functionality for summarizing log blocks, following log tail changes, summarizing log records, and dumping detailed record contents.

```mermaid
flowchart TD
    subgraph "innodb_log CLI"
        CLI["bin/innodb_log"] --> CommandLine["Parse Command Line"]
        CommandLine --> CreateLogGroup["Create Log Group"]
        CreateLogGroup --> ChooseMode["Choose Analysis Mode"]
        
        ChooseMode -->|"log-summary"| LogSummary["Log Block Summary"]
        ChooseMode -->|"log-follow-tail-summary"| FollowTail["Follow Log Tail"]
        ChooseMode -->|"log-record-summary"| RecordSummary["Log Record Summary"]
        ChooseMode -->|"record-dump"| RecordDump["Dump Log Record"]
    end
    
    subgraph "Underlying Components"
        CLI --> LogGroup["Innodb::LogGroup"]
        LogGroup --> Log["Innodb::Log"]
        Log --> LogBlock["Innodb::LogBlock"]
        LogGroup --> LogReader["Innodb::LogReader"]
        LogReader --> LogRecord["Innodb::LogRecord"]
    end
```

Sources: [bin/innodb_log:152-165](), [lib/innodb/log_group.rb:1-73]()

## Architecture

The `innodb_log` CLI is built on top of a hierarchical structure of classes that represent different aspects of InnoDB log files:

```mermaid
classDiagram
    class LogGroup {
        +each_log()
        +each_block()
        +log(log_no)
        +record(lsn)
        +reader(lsn_coordinates)
        +max_checkpoint_lsn()
    }
    
    class Log {
        +header
        +checkpoint
        +each_block()
        +block(block_index)
    }
    
    class LogBlock {
        +header
        +trailer
        +data(offset)
        +corrupt?()
        +calculate_checksum()
    }
    
    class LogReader {
        +seek(lsn_no)
        +record()
        +each_record(follow)
    }
    
    class LogRecord {
        +lsn
        +preamble
        +payload
        +read(cursor)
    }
    
    LogGroup --> "1..*" Log : contains
    Log --> "many" LogBlock : contains
    LogGroup --> LogReader : creates
    LogReader --> "many" LogRecord : reads
    LogReader --> LogBlock : accesses
```

Sources: [lib/innodb/log_group.rb:1-73](), [lib/innodb/log.rb:1-155](), [lib/innodb/log_block.rb:1-128](), [lib/innodb/log_reader.rb:1-117](), [lib/innodb/log_record.rb:1-366]()

### Component Descriptions

1. **LogGroup**: Represents a collection of log files that form a complete redo log. Provides methods to access logs, blocks, records, and create readers.

2. **Log**: Represents a single log file. Contains methods for accessing the log file header, checkpoints, and individual blocks.

3. **LogBlock**: Represents a 512-byte block within a log file. Has header, trailer, and data sections, and methods for verifying checksums.

4. **LogReader**: Provides a stream-like interface to read records from a log group starting at a specified LSN (Log Sequence Number).

5. **LogRecord**: Represents a single record within the transaction log, containing metadata and payload specific to the record type.

Sources: [lib/innodb/log_group.rb:4-5](), [lib/innodb/log.rb:3-4](), [lib/innodb/log_block.rb:5-6](), [lib/innodb/log_reader.rb:3-4](), [lib/innodb/log_record.rb:3-4]()

## Command-Line Options

The `innodb_log` CLI provides several options to control its behavior:

| Option | Short | Description |
|--------|-------|-------------|
| `--help` | `-?` | Print usage text |
| `--log-file` | `-f` | Specify an InnoDB redo log file (can be repeated for multiple files) |
| `--dump-blocks` | `-d` | Dump block header, trailer, and record details |
| `--lsn` | `-l` | Specify a Log Sequence Number to start processing from |

Sources: [bin/innodb_log:62-91](), [bin/innodb_log:110-115]()

## Operation Modes

The `innodb_log` CLI supports four main operation modes:

### 1. Log Summary (`log-summary`)

This mode provides a summary of each block within the specified log files. It shows the LSN, block number, data length, first record group position, and checkpoint number for each block.

```
Usage: innodb_log -f <log_file> log-summary
```

Example output:
```
lsn                  block          length    first_rec   checkpoint
123456789            17             512       12          5
123456789            18             512       12          5
...
```

Sources: [bin/innodb_log:8-23](), [bin/innodb_log:155-156]()

### 2. Log Follow Tail Summary (`log-follow-tail-summary`)

This mode continuously follows the tail of the log and prints a summary of each newly logged record. It's useful for monitoring log activity in real-time.

```
Usage: innodb_log -f <log_file> log-follow-tail-summary
```

Example output:
```
time      lsn       type                length    space     page      
10:15:20  87654321  COMP_REC_INSERT     120       3         45        
10:15:21  87654456  WRITE_STRING        88        3         46        
...
```

Sources: [bin/innodb_log:42-46](), [bin/innodb_log:157-158]()

### 3. Log Record Summary (`log-record-summary`)

This mode prints a summary of each log record following a given LSN. This requires specifying a starting LSN with the `-l` option.

```
Usage: innodb_log -f <log_file> -l <lsn> log-record-summary
```

Example output (same format as log-follow-tail-summary):
```
time      lsn       type                length    space     page      
10:15:20  87654321  COMP_REC_INSERT     120       3         45        
10:15:21  87654456  WRITE_STRING        88        3         46        
...
```

Sources: [bin/innodb_log:48-52](), [bin/innodb_log:159-160]()

### 4. Record Dump (`record-dump`)

This mode dumps the detailed contents of a specific log record, using Ruby's pretty-print module. This requires specifying the LSN of the record with the `-l` option.

```
Usage: innodb_log -f <log_file> -l <lsn> record-dump
```

Example output:
```
{:lsn=>[87654321, 87654441],
 :size=>120,
 :preamble=>#<struct Innodb::LogRecord::Preamble type=:COMP_REC_INSERT, single_record=true, space=3, page_number=45>,
 :payload=>{:index=>{:n_cols=>4, :n_uniq=>1, :cols=>[...]}, :record=>{...}}}
```

Sources: [bin/innodb_log:54-56](), [bin/innodb_log:161-162]()

## Log Data Structure

InnoDB log files have a hierarchical structure which the CLI is designed to parse:

```mermaid
flowchart TD
    LogFile["Log File (.ib_logfile*)"] --> Header["File Header"]
    LogFile --> LogBlocks["Log Blocks (512 bytes each)"]
    
    Header --> GroupID["Group ID"]
    Header --> StartLSN["Start LSN"]
    Header --> FileNo["File Number"]
    Header --> Checkpoints["Checkpoints"]
    
    LogBlocks --> BlockHeader["Block Header"]
    LogBlocks --> BlockData["Block Data"]
    LogBlocks --> BlockTrailer["Block Trailer (Checksum)"]
    
    BlockData --> LogRecords["Log Records"]
    
    LogRecords --> RecordPreamble["Record Preamble (Type, Space, Page)"]
    LogRecords --> RecordPayload["Record Payload (Type-specific)"]
```

Sources: [lib/innodb/log.rb:40-52](), [lib/innodb/log_block.rb:24-46](), [lib/innodb/log_record.rb:38-86]()

### Log Sequence Numbers (LSNs)

Log Sequence Numbers (LSNs) are central to InnoDB's recovery system. An LSN is a monotonically increasing number that identifies a position in the redo log. The `innodb_log` CLI uses LSNs in several ways:

1. To identify the starting point for reading records
2. To keep track of the current position in the log
3. To report the position of each record in the output

The CLI can start reading from any valid LSN position using the `-l` option.

Sources: [lib/innodb/log_reader.rb:29-34](), [lib/innodb/log_group.rb:53-71]()

### Log Record Types

The CLI can parse and display many different types of log records. Some common types include:

| Record Type | Description |
|-------------|-------------|
| `MLOG_1BYTE`, `MLOG_2BYTE`, etc. | Simple value modifications |
| `REC_INSERT`, `COMP_REC_INSERT` | Record insertions |
| `REC_UPDATE_IN_PLACE`, `COMP_REC_UPDATE_IN_PLACE` | In-place record updates |
| `REC_DELETE`, `COMP_REC_DELETE` | Record deletions |
| `FILE_CREATE`, `FILE_RENAME`, `FILE_DELETE` | File operations |
| `WRITE_STRING` | Writing string data |
| `PAGE_CREATE`, `COMP_PAGE_CREATE` | Page creation |

And many more. The CLI parses the record type and displays appropriate information based on the type.

Sources: [lib/innodb/log_record.rb:38-86](), [lib/innodb/log_record.rb:228-364]()

## Example Use Cases

### Analyzing Transaction Log Blocks

To get a summary of all blocks in a log file:

```
innodb_log -f /path/to/ib_logfile0 log-summary
```

This is useful for understanding the structure of the log file and identifying the LSNs of interest.

### Monitoring Real-time Log Activity

To follow the tail of the log and see new records as they are written:

```
innodb_log -f /path/to/ib_logfile0 -f /path/to/ib_logfile1 log-follow-tail-summary
```

This is helpful for real-time monitoring during performance testing or troubleshooting.

### Investigating a Specific Log Record

To dump a detailed view of a specific log record:

```
innodb_log -f /path/to/ib_logfile0 -l 1234567 record-dump
```

This is useful when you need to understand the detailed structure and content of a specific log operation.

Sources: [bin/innodb_log:80-90]()

## Integration with Other Tools

The `innodb_log` CLI is part of the broader innodb_ruby suite, which includes the `innodb_space` CLI for analyzing tablespace files. These tools can be used together to perform comprehensive analysis of InnoDB storage structures:

- Use `innodb_space` to analyze the structure and content of tablespace files
- Use `innodb_log` to analyze the transaction logs that record changes to those tablespaces

Sources: [bin/innodb_log:1-166]()

## Limitations

- The tool primarily focuses on reading and displaying log data, not on modifying it
- The `--dump-blocks` option only works with the `log-summary` mode
- Some complex record types may not have detailed parsing implemented

Sources: [bin/innodb_log:20](), [bin/innodb_log:146-148]()

---

# Page: InnoDB Storage Structures

# InnoDB Storage Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/data_type.rb](lib/innodb/data_type.rb)
- [lib/innodb/field.rb](lib/innodb/field.rb)
- [lib/innodb/fseg_entry.rb](lib/innodb/fseg_entry.rb)
- [lib/innodb/index.rb](lib/innodb/index.rb)
- [lib/innodb/list.rb](lib/innodb/list.rb)
- [lib/innodb/lsn.rb](lib/innodb/lsn.rb)
- [lib/innodb/page/fsp_hdr_xdes.rb](lib/innodb/page/fsp_hdr_xdes.rb)
- [lib/innodb/page/index.rb](lib/innodb/page/index.rb)
- [lib/innodb/page/index_compressed.rb](lib/innodb/page/index_compressed.rb)
- [lib/innodb/page/inode.rb](lib/innodb/page/inode.rb)
- [lib/innodb/record.rb](lib/innodb/record.rb)
- [lib/innodb/record_describer.rb](lib/innodb/record_describer.rb)
- [lib/innodb/xdes.rb](lib/innodb/xdes.rb)
- [spec/innodb/data_type_spec.rb](spec/innodb/data_type_spec.rb)
- [spec/innodb/index_spec.rb](spec/innodb/index_spec.rb)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the InnoDB storage structures that can be parsed and analyzed using the innodb_ruby library. It covers the physical organization of data within InnoDB tablespaces, the various page types, records, indexes, and space management mechanisms. For information about analyzing these structures using the command-line tools, see [Command-Line Tools](#3), and for details on specific data types and fields, see [Data Types and Fields](#2.2).

## Physical Storage Organization

InnoDB stores data in tablespace files (typically with `.ibd` extension). The fundamental unit of storage is a page, typically 16KB in size. Pages are organized into extents, which are contiguous runs of pages (typically 64 pages per extent, totaling 1MB).

```mermaid
graph TD
    Tablespace["Tablespace (.ibd file)"] -->|"contains"| Extent1["Extent 1 (64 pages)"]
    Tablespace -->|"contains"| Extent2["Extent 2 (64 pages)"]
    Tablespace -->|"contains"| ExtentN["... more extents"]
    
    Extent1 -->|"contains"| Page1["Page 1 (16KB)"]
    Extent1 -->|"contains"| Page2["Page 2 (16KB)"]
    Extent1 -->|"contains"| PageN["... more pages (total 64)"]
    
    Page1 -->|"structure"| FilHeader["FIL Header"]
    Page1 -->|"structure"| PageBody["Page Body (type-specific)"]
    Page1 -->|"structure"| FilTrailer["FIL Trailer"]
```

Sources: [lib/innodb/space.rb](), [lib/innodb/page/fsp_hdr_xdes.rb:60-72]()

## Page Structure

All InnoDB pages share a common structure regardless of their type:

1. **FIL Header** (File Header) - Contains page metadata such as page number, previous/next page pointers, page type, etc.
2. **Page Body** - Content specific to the page type (INDEX, INODE, etc.)
3. **FIL Trailer** - Contains a checksum for page integrity verification

The most common types of pages in an InnoDB tablespace are:

| Page Type | Purpose | Key Structures |
|-----------|---------|----------------|
| INDEX | Store table data in B+tree format | Records, directory, system records |
| FSP_HDR/XDES | Space management | File space header, extent descriptors |
| INODE | File segment management | Inode array |
| TRX_SYS | Transaction system | System information |
| BLOB | Overflow data storage | Blob data |
| UNDO_LOG | Transaction rollback | Undo records |

Sources: [lib/innodb/page/index.rb:8-14](), [lib/innodb/page/fsp_hdr_xdes.rb:6-14](), [lib/innodb/page/inode.rb:5-8]()

## B+Tree Index Structure

InnoDB organizes data in B+tree indexes. Each index has a root page, which may point to internal (non-leaf) pages or directly to leaf pages. Leaf pages contain the actual table data and are linked together to facilitate sequential scanning.

```mermaid
graph TD
    Root["Root Page (Level 2)"] -->|"points to"| Internal1["Internal Page (Level 1)"]
    Root -->|"points to"| Internal2["Internal Page (Level 1)"]
    
    Internal1 -->|"points to"| Leaf1["Leaf Page (Level 0)"]
    Internal1 -->|"points to"| Leaf2["Leaf Page (Level 0)"]
    Internal2 -->|"points to"| Leaf3["Leaf Page (Level 0)"]
    Internal2 -->|"points to"| Leaf4["Leaf Page (Level 0)"]
    
    Leaf1 -.->|"previous"| null1["null"]
    Leaf1 -.->|"next"| Leaf2
    Leaf2 -.->|"previous"| Leaf1
    Leaf2 -.->|"next"| Leaf3
    Leaf3 -.->|"previous"| Leaf2
    Leaf3 -.->|"next"| Leaf4
    Leaf4 -.->|"previous"| Leaf3
    Leaf4 -.->|"next"| null2["null"]
```

The `Innodb::Index` class provides various methods to traverse and search this structure, including:
- `linear_search` - Linear search through records
- `binary_search` - Binary search using the page directory
- `cursor` - Create a cursor to traverse the index sequentially
- `min_record` and `max_record` - Get the minimum and maximum records

Sources: [lib/innodb/index.rb:3-332](), [spec/innodb/index_spec.rb:17-203]()

## INDEX Pages

INDEX pages are the most common type of page in InnoDB tablespaces. They contain table data organized in a structured way.

### Structure of an INDEX Page

```mermaid
graph TD
    IndexPage["INDEX Page"] -->|"contains"| FilHeader["FIL Header"]
    IndexPage -->|"contains"| IndexHeader["INDEX Header"]
    IndexPage -->|"contains"| FsegHeader["FSEG Header"]
    IndexPage -->|"contains"| Infimum["Infimum Record"]
    IndexPage -->|"contains"| Supremum["Supremum Record"]
    IndexPage -->|"contains"| UserRecords["User Records (ascending offsets)"]
    IndexPage -->|"contains"| FreeSpace["Free Space"]
    IndexPage -->|"contains"| PageDirectory["Page Directory (descending offsets)"]
    IndexPage -->|"contains"| FilTrailer["FIL Trailer"]
```

The key components of an INDEX page are:

- **INDEX Header** - Contains page-specific information such as the number of records, heap top, free space, etc.
- **FSEG Header** - Contains file segment information for the index
- **Infimum Record** - A system record representing the smallest possible value
- **Supremum Record** - A system record representing the largest possible value
- **User Records** - The actual table data (or node pointers in non-leaf pages)
- **Page Directory** - An array of pointers to records, used for binary search

Sources: [lib/innodb/page/index.rb:11-14](), [lib/innodb/page/index.rb:92-108](), [lib/innodb/page/index.rb:219-254]()

### Record Structure

Records in InnoDB INDEX pages have a complex structure that varies based on record format (compact or redundant) and whether the page is a leaf or non-leaf page.

```mermaid
graph LR
    Record["Record"] -->|"contains"| Header["Record Header"]
    Record -->|"contains"| Data["Record Data"]
    
    Header -->|"has"| NextPtr["Next Record Pointer"]
    Header -->|"has"| TypeInfo["Type & Info Flags"]
    Header -->|"has"| FieldOffsets["Field Offsets/Lengths"]
    
    Data -->|"for leaf page"| KeyFields["Key Fields"]
    Data -->|"for leaf clustered"| SysFields["System Fields (TRX_ID, ROLL_PTR)"]
    Data -->|"for leaf"| RowFields["Row Fields"]
    Data -->|"for non-leaf"| ChildPtr["Child Page Pointer"]
```

Each record can have different types:
- **Conventional** - Regular user record in a leaf page
- **Node Pointer** - A pointer to a child page in a non-leaf page
- **Infimum/Supremum** - System records defining the boundaries

Records are linked in a singly-linked list, allowing traversal from infimum to supremum.

Sources: [lib/innodb/page/index.rb:22-76](), [lib/innodb/record.rb:6-167]()

### Record Fields and Data Types

The `Innodb::Field` and `Innodb::DataType` classes are used to interpret the bytes of a record into meaningful data. Each field has:

- A position in the record
- A name
- A data type
- Various properties (nullable, fixed/variable length, etc.)

InnoDB supports various data types including integers, characters, datetimes, and blobs. Each data type has specific handling for decoding the raw binary data.

The `Innodb::RecordDescriber` class is used to define the structure of records in a specific index, mapping field names to data types.

Sources: [lib/innodb/field.rb:8-111](), [lib/innodb/data_type.rb:6-121](), [lib/innodb/record_describer.rb:56-120]()

## Space Management

InnoDB manages space allocation through extents and file segments. Each tablespace begins with an FSP_HDR page (page 0) that contains space management information.

```mermaid
graph TD
    FSP_HDR["FSP_HDR Page"] -->|"contains"| FSP_Header["File Space Header"]
    FSP_HDR -->|"contains"| XDESArray["XDES Array (256 entries)"]
    
    FSP_Header -->|"maintains"| FreeList["Free Extents List"]
    FSP_Header -->|"maintains"| FragList["Fragment Extents List"] 
    FSP_Header -->|"maintains"| FullFragList["Full Fragment Extents List"]
    FSP_Header -->|"maintains"| FreeInodeList["Free Inodes List"]
    FSP_Header -->|"maintains"| FullInodeList["Full Inodes List"]
    
    INODE["INODE Page"] -->|"contains"| InodeListEntry["Inode List Entry"]
    INODE -->|"contains"| Inodes["Inode Array"]
    
    Inodes -->|"each has"| FSeg["File Segment"]
    FSeg -->|"has lists of"| Extents["Extents"]
```

### Extent Descriptors (XDES)

Each extent is tracked by an extent descriptor (XDES) entry, which contains:
- File segment ID (if allocated to a segment)
- State (free, free_frag, full_frag, or fseg)
- A bitmap indicating which pages are free or used
- List pointers to maintain various linked lists

The most important states are:
- **free** - The extent is completely free
- **free_frag** - Some pages in the extent are used individually
- **full_frag** - All pages in the extent are used individually
- **fseg** - The entire extent is allocated to a file segment

Sources: [lib/innodb/xdes.rb:9-168](), [lib/innodb/page/fsp_hdr_xdes.rb:186-195]()

### File Segments (FSEG)

File segments are groups of pages used for a specific purpose, such as storing the leaf pages of an index. Each file segment has:
- Inode entry (stored in INODE pages)
- Lists of extents (fully used, partially used, free)
- Array of fragment pages

File segments allow InnoDB to manage space efficiently by allocating and releasing extents as needed.

Sources: [lib/innodb/fseg_entry.rb:5-32](), [lib/innodb/page/index.rb:86-90]()

### Lists

InnoDB uses linked lists extensively for space management. These lists link various structures like extents, inodes, and undo logs.

Each list has:
- A base node (with length, first, and last pointers)
- Nodes (with previous and next pointers)

The list implementation is abstract, with specialized subclasses for different types of lists:
- `Innodb::List::Xdes` - Lists of extent descriptors
- `Innodb::List::Inode` - Lists of inode pages
- `Innodb::List::UndoPage` - Lists of undo log pages
- `Innodb::List::History` - History lists for undo logs

Sources: [lib/innodb/list.rb:6-246]()

## Compressed Pages

InnoDB supports page compression to reduce disk space usage. The `Innodb::Page::IndexCompressed` class handles compressed INDEX pages, though support in the innodb_ruby library is currently incomplete.

Compressed pages have some specific characteristics:
- Different page size (configurable, smaller than default 16KB)
- Modified directory structure
- Compressed column data (except for certain system fields)

Sources: [lib/innodb/page/index_compressed.rb:3-46]()

## Conclusion

The innodb_ruby library provides comprehensive tools for analyzing and understanding InnoDB storage structures. These structures form a complex but well-designed system for efficiently storing and retrieving data while maintaining ACID properties.

Understanding these storage structures is essential for database administrators and developers who need to optimize, troubleshoot, or recover InnoDB databases.

For information on how to use the command-line tools to explore these structures, see [Command-Line Tools](#3).

---

# Page: Pages and Page Types

# Pages and Page Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/data_type.rb](lib/innodb/data_type.rb)
- [lib/innodb/field.rb](lib/innodb/field.rb)
- [lib/innodb/page/blob.rb](lib/innodb/page/blob.rb)
- [lib/innodb/page/ibuf_bitmap.rb](lib/innodb/page/ibuf_bitmap.rb)
- [lib/innodb/page/index.rb](lib/innodb/page/index.rb)
- [lib/innodb/page/sys.rb](lib/innodb/page/sys.rb)
- [lib/innodb/page/sys_data_dictionary_header.rb](lib/innodb/page/sys_data_dictionary_header.rb)
- [lib/innodb/page/sys_ibuf_header.rb](lib/innodb/page/sys_ibuf_header.rb)
- [lib/innodb/page/sys_rseg_header.rb](lib/innodb/page/sys_rseg_header.rb)
- [lib/innodb/page/trx_sys.rb](lib/innodb/page/trx_sys.rb)
- [lib/innodb/page/undo_log.rb](lib/innodb/page/undo_log.rb)
- [spec/innodb/data_type_spec.rb](spec/innodb/data_type_spec.rb)
- [spec/innodb/page/fsp_hdr_xdes_spec.rb](spec/innodb/page/fsp_hdr_xdes_spec.rb)
- [spec/innodb/page/index_spec.rb](spec/innodb/page/index_spec.rb)
- [spec/innodb/page/inode_spec.rb](spec/innodb/page/inode_spec.rb)
- [spec/innodb/page/trx_sys_spec.rb](spec/innodb/page/trx_sys_spec.rb)

</details>



## Introduction

In InnoDB storage engine, data is organized into fixed-size units called "pages," which form the basic storage and retrieval unit. This document details the structure of these pages and the different specialized page types that InnoDB uses for various purposes. Understanding page structure is essential for analyzing InnoDB data files and debugging database issues.

For information on how indexes and records are structured within pages, see [Indexes and Records](#4.2). For details on file space management across pages, see [File Space Management](#4.3).

## Basic Page Structure

All InnoDB pages share a common basic structure consisting of a FIL header, page-specific content (body), and a FIL trailer. The page size is configurable (typically 16KB) but fixed for a given database instance.

```mermaid
graph TD
    subgraph "Generic Page Structure"
        FILHeader["FIL Header (38 bytes)"]
        PageBody["Page Body (variable)"]
        FILTrailer["FIL Trailer (8 bytes)"]
        
        FILHeader --> PageBody --> FILTrailer
    end
```

Sources: [lib/innodb/page/index.rb:167-194](), [lib/innodb/page/index.rb:237-254]()

### FIL Header

The FIL header is common to all page types and contains metadata about the page:

| Field | Size (bytes) | Description |
|-------|--------------|-------------|
| Checksum | 4 | Page checksum for integrity verification |
| Page Number | 4 | ID of this page |
| Previous Page | 4 | Page number of the previous page in a linked list |
| Next Page | 4 | Page number of the next page in a linked list |
| LSN | 8 | Log Sequence Number for crash recovery |
| Page Type | 2 | Type of the page (INDEX, BLOB, etc.) |
| Flush LSN | 8 | Only in the first page of system tablespace |
| Space ID | 4 | ID of the tablespace this page belongs to |

### FIL Trailer

The FIL trailer appears at the end of every page and contains a checksum to verify page integrity.

## Page Types Overview

InnoDB uses different specialized page types to store different kinds of data and metadata. Each page type has a specific structure and purpose within the database.

```mermaid
classDiagram
    class "Page" {
        +buffer
        +space
        +fil_header
        +fil_trailer
        +page_type
        +cursor()
        +parse()
    }
    
    class "INDEX" {
        +page_header
        +fseg_header
        +infimum/supremum
        +user_records
        +page_directory
    }
    
    class "FSP_HDR/XDES" {
        +fsp_header
        +xdes_entries
    }
    
    class "INODE" {
        +inode_entries
    }
    
    class "TRX_SYS" {
        +trx_sys_header
        +rsegs
        +doublewrite
    }
    
    class "BLOB" {
        +blob_header
        +blob_data
    }
    
    class "UNDO_LOG" {
        +undo_page_header
        +undo_segment_header
        +undo_logs
    }
    
    class "SYS" {
        +specialized subtypes
    }
    
    class "IBUF_BITMAP" {
        +bitmap_data
    }
    
    Page <|-- INDEX
    Page <|-- "FSP_HDR/XDES"
    Page <|-- INODE
    Page <|-- TRX_SYS
    Page <|-- BLOB
    Page <|-- UNDO_LOG
    Page <|-- SYS
    Page <|-- IBUF_BITMAP
    
    SYS <|-- "SysDataDictionaryHeader"
    SYS <|-- "SysRsegHeader" 
    SYS <|-- "SysIbufHeader"
```

Sources: [lib/innodb/page/index.rb:7-15](), [lib/innodb/page/blob.rb](), [lib/innodb/page/trx_sys.rb:8-14](), [lib/innodb/page/undo_log.rb](), [lib/innodb/page/sys.rb]()

### Page Type Summary

| Page Type | Description | Location |
|-----------|-------------|----------|
| INDEX | Stores user data and index entries | Most common type, found throughout tablespaces |
| FSP_HDR | File space header, appears at the beginning of a tablespace | First page (page 0) of tablespaces |
| XDES | Extent descriptor page, contains extent metadata | At fixed intervals in tablespaces |
| INODE | Contains file segment inode information | Throughout tablespaces |
| TRX_SYS | Transaction system page, contains transaction metadata | Page 5 of system tablespace |
| BLOB | Stores data for large text or BLOB fields | Throughout tablespaces as needed |
| UNDO_LOG | Stores undo information for transaction rollback | In rollback segments |
| SYS | System pages for various metadata | In system tablespace |
| IBUF_BITMAP | Insert buffer bitmap | At fixed intervals in tablespaces |

## Detailed Page Types

### INDEX Pages

INDEX pages are the most common page type, containing user data and index entries. They implement B+tree nodes (both leaf and non-leaf) in InnoDB's indexing system.

#### Structure of an INDEX Page

```mermaid
graph TD
    subgraph "INDEX Page"
        FILHeader["FIL Header (38 bytes)"]
        INDEXHeader["INDEX Header (36 bytes)"]
        FSEGHeader["FSEG Header (2x10 bytes)"]
        Infimum["Infimum Record"]
        Supremum["Supremum Record"]
        UserRecords["User Records (variable)"]
        FreeSpace["Free Space (variable)"]
        PageDirectory["Page Directory (variable)"]
        FILTrailer["FIL Trailer (8 bytes)"]
        
        FILHeader --> INDEXHeader --> FSEGHeader --> Infimum --> Supremum --> UserRecords
        UserRecords --> FreeSpace
        FreeSpace --> PageDirectory
        PageDirectory --> FILTrailer
    end
```

Sources: [lib/innodb/page/index.rb:7-15](), [lib/innodb/page/index.rb:165-285]()

#### INDEX Page Header

The INDEX page header immediately follows the FIL header and contains information specific to INDEX pages:

| Field | Size (bytes) | Description |
|-------|--------------|-------------|
| n_dir_slots | 2 | Number of slots in page directory |
| heap_top | 2 | Pointer to top of record heap |
| n_heap | 2 | Number of records in heap (includes format flag) |
| garbage_offset | 2 | Offset to first garbage record |
| garbage_size | 2 | Total garbage space in bytes |
| last_insert_offset | 2 | Offset to last inserted record |
| direction | 2 | Direction of last insert (ascending/descending) |
| n_direction | 2 | Number of consecutive inserts in same direction |
| n_recs | 2 | Number of user records |
| max_trx_id | 8 | Maximum transaction ID for this page |
| level | 2 | Level within B+tree (0 for leaf pages) |
| index_id | 8 | ID of the index this page belongs to |

Sources: [lib/innodb/page/index.rb:92-108](), [lib/innodb/page/index.rb:300-321]()

#### Record Structure

Records in INDEX pages have the following general format:

```mermaid
graph TD
    subgraph "Record Structure"
        RecordHeader["Record Header"]
        KeyFields["Key Fields"]
        SystemFields["System Fields (in clustered index leaf pages)"]
        RowFields["Row Fields"]
        
        RecordHeader --> KeyFields
        KeyFields --> SystemFields
        SystemFields --> RowFields
    end
    
    subgraph "Record Header Format"
        NextPointer["Next Record Pointer"]
        InfoBits["Information Bits"]
        NOwned["Number of Records Owned"]
        NullBitmap["Null Bitmap (if any)"]
        VarLengths["Variable-Length Field Sizes (if any)"]
        
        NextPointer --> InfoBits --> NOwned --> NullBitmap --> VarLengths
    end
```

The record header contains:
- Pointer to the next record (linked list)
- Record type (conventional, node pointer, infimum, supremum)
- Heap number
- Number of records "owned" by this record in the page directory
- Information flags (including deletion mark)

Sources: [lib/innodb/page/index.rb:22-60](), [lib/innodb/page/index.rb:356-510]()

#### System Records

Each INDEX page contains two special system records:

1. **Infimum** - A record with a value lower than any possible user record, always the first in the linked list.
2. **Supremum** - A record with a value higher than any possible user record, always the last in the linked list.

These records serve as anchors for the linked list of records within the page.

Sources: [lib/innodb/page/index.rb:214-248](), [lib/innodb/page/index.rb:537-546]()

#### Page Directory

The page directory is an array of pointers to records within the page, used to speed up record search operations. It is stored at the end of the page and grows backward.

Each slot in the directory points to a record that "owns" multiple records that follow it in the linked list. This enables binary search on the page directory to quickly locate the approximate position of a record.

Sources: [lib/innodb/page/index.rb:664-699](), [lib/innodb/page/index.rb:152-158]()

#### Record Formats

InnoDB supports two record formats:

1. **Compact format** - More space-efficient, used by default in newer MySQL versions.
2. **Redundant format** - Legacy format used in older MySQL versions.

The format affects how field data is stored and how the record header is structured.

Sources: [lib/innodb/page/index.rb:110-125](), [lib/innodb/page/index.rb:392-466]()

### FSP_HDR and XDES Pages

FSP_HDR (File Space Header) pages appear at the beginning of tablespaces and contain metadata about the tablespace. XDES (Extent Descriptor) pages store information about extents (groups of contiguous pages).

#### Structure of FSP_HDR/XDES Pages

```mermaid
graph TD
    subgraph "FSP_HDR/XDES Page"
        FILHeader["FIL Header"]
        FSPHeader["FSP Header"]
        XDESEntries["XDES Entries (256 entries, each 40 bytes)"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> FSPHeader --> XDESEntries --> FreeSpace --> FILTrailer
    end
    
    subgraph "XDES Entry"
        FileSegID["File Segment ID"]
        ListNode["List Node"]
        State["State (FREE/USED/etc.)"]
        Bitmap["Page Bitmap (16 pages)"]
        
        FileSegID --> ListNode --> State --> Bitmap
    end
```

FSP_HDR pages contain a file space header with information such as:
- Size of the tablespace
- Free space information
- List base nodes for various extent lists (free, full, etc.)

XDES entries describe the allocation status of each extent (group of 64 consecutive pages) in the tablespace.

Sources: [spec/innodb/page/fsp_hdr_xdes_spec.rb]()

### INODE Pages

INODE pages store file segment inode information. File segments are used to manage space for various parts of the database (indexes, data, etc.).

#### Structure of INODE Pages

```mermaid
graph TD
    subgraph "INODE Page"
        FILHeader["FIL Header"]
        ListNode["List Node"]
        InodeEntries["Inode Entries (85 entries)"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> ListNode --> InodeEntries --> FreeSpace --> FILTrailer
    end
    
    subgraph "Inode Entry"
        FSEGId["FSEG ID"]
        NotFullNUsed["Not Full N Used"]
        Lists["Free/Not Full/Full Lists"]
        FragArray["Fragment Page Array"]
        
        FSEGId --> NotFullNUsed --> Lists --> FragArray
    end
```

Each inode entry manages a file segment and contains:
- File segment ID
- List of free extents
- List of not-full extents
- List of full extents
- Array of fragment page numbers

Sources: [spec/innodb/page/inode_spec.rb]()

### TRX_SYS Pages

The TRX_SYS (Transaction System) page contains various transaction-related information. Only one TRX_SYS page exists in the database, located at page 5 of the system tablespace.

#### Structure of TRX_SYS Page

```mermaid
graph TD
    subgraph "TRX_SYS Page"
        FILHeader["FIL Header"]
        TRXSysHeader["TRX_SYS Header"]
        RSEGArray["Rollback Segment Array"]
        BinlogInfo["Binary Log Info"]
        MasterLogInfo["Master Log Info"]
        DoublewriteInfo["Doublewrite Buffer Info"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> TRXSysHeader --> RSEGArray --> FreeSpace
        FreeSpace --> BinlogInfo --> MasterLogInfo --> DoublewriteInfo --> FILTrailer
    end
```

The TRX_SYS header contains:
- Current transaction ID
- File segment information for transaction system
- Pointers to rollback segments
- Binary log information
- Doublewrite buffer information

Sources: [lib/innodb/page/trx_sys.rb:8-14](), [lib/innodb/page/trx_sys.rb:59-171](), [spec/innodb/page/trx_sys_spec.rb]()

### BLOB Pages

BLOB pages store data for large text fields or BLOB (Binary Large Object) columns that don't fit within the standard record format.

#### Structure of BLOB Pages

```mermaid
graph TD
    subgraph "BLOB Page"
        FILHeader["FIL Header"]
        BLOBHeader["BLOB Header"]
        BLOBData["BLOB Data"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> BLOBHeader --> BLOBData --> FreeSpace --> FILTrailer
    end
    
    subgraph "BLOB Header"
        Length["Data Length"]
        NextPage["Next Page Number"]
        
        Length --> NextPage
    end
```

The BLOB header contains:
- Length of BLOB data on this page
- Pointer to the next BLOB page (if the BLOB spans multiple pages)

BLOB pages are linked together for large objects that span multiple pages.

Sources: [lib/innodb/page/blob.rb]()

### UNDO_LOG Pages

UNDO_LOG pages store information needed to undo operations during transaction rollback or for consistent reads.

#### Structure of UNDO_LOG Pages

```mermaid
graph TD
    subgraph "UNDO_LOG Page"
        FILHeader["FIL Header"]
        UndoPageHeader["Undo Page Header"]
        UndoSegmentHeader["Undo Segment Header"]
        UndoLogs["Undo Logs"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> UndoPageHeader --> UndoSegmentHeader --> UndoLogs --> FreeSpace --> FILTrailer
    end
```

The undo page header contains:
- Undo page type (insert or update)
- Latest log record offset
- Free space offset
- Page list node pointers

The undo segment header contains:
- Segment state (active, cached, to_free, etc.)
- Last log offset
- File segment information
- Page list information

Sources: [lib/innodb/page/undo_log.rb]()

### System (SYS) Pages

SYS pages store various system metadata. There are multiple specialized SYS page types:

1. **SysDataDictionaryHeader** - Contains data dictionary metadata
2. **SysRsegHeader** - Contains rollback segment information
3. **SysIbufHeader** - Contains insert buffer metadata

#### Data Dictionary Header Page

```mermaid
graph TD
    subgraph "Data Dictionary Header Page"
        FILHeader["FIL Header"]
        DictHeader["Dictionary Header"]
        IndexInfo["System Table Index Information"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> DictHeader --> IndexInfo --> FreeSpace --> FILTrailer
    end
```

The dictionary header contains:
- Maximum row/table/index/space IDs
- Index information for system tables (SYS_TABLES, SYS_COLUMNS, etc.)
- File segment information

Sources: [lib/innodb/page/sys_data_dictionary_header.rb]()

#### Rollback Segment Header Page

```mermaid
graph TD
    subgraph "Rollback Segment Header Page"
        FILHeader["FIL Header"]
        RsegHeader["Rollback Segment Header"]
        UndoSegmentSlots["Undo Segment Slots (1024)"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> RsegHeader --> UndoSegmentSlots --> FreeSpace --> FILTrailer
    end
```

The rollback segment header contains:
- Maximum size of the rollback segment
- History size
- History list information
- File segment information
- Array of undo segment slots

Sources: [lib/innodb/page/sys_rseg_header.rb]()

### IBUF_BITMAP Pages

IBUF_BITMAP pages contain bitmap information for the insert buffer, which is used to optimize random insertions into secondary indexes.

```mermaid
graph TD
    subgraph "IBUF_BITMAP Page"
        FILHeader["FIL Header"]
        BitmapData["Bitmap Data"]
        FreeSpace["Free Space"]
        FILTrailer["FIL Trailer"]
        
        FILHeader --> BitmapData --> FreeSpace --> FILTrailer
    end
```

The bitmap data tracks which pages have pending changes in the insert buffer.

Sources: [lib/innodb/page/ibuf_bitmap.rb]()

## How Pages Are Parsed

The `innodb_ruby` library provides a comprehensive framework for parsing and analyzing InnoDB pages. The basic workflow is:

1. Open a tablespace file using `Innodb::Space`
2. Retrieve a page using `space.page(page_number)`
3. The appropriate page type handler is automatically selected
4. Access page contents through methods specific to that page type

For example, to analyze an INDEX page:

```ruby
space = Innodb::Space.new("path/to/file.ibd")
page = space.page(3)  # Assuming page 3 is an INDEX page
page.page_header      # Access the INDEX page header
page.each_record { |record| ... }  # Iterate through records
```

## Records and Fields

Records within INDEX pages consist of fields, which are mapped to database table columns. Each field has a data type that determines how its binary data is interpreted.

```mermaid
graph TD
    Record["Record"] --> Header["Record Header"]
    Record --> KeyPart["Key Part"]
    Record --> DataPart["Data Part"]
    
    KeyPart --> KeyFields["Key Fields"]
    DataPart --> SystemFields["System Fields"]
    DataPart --> RowFields["Row Fields"]
    
    KeyFields --> Field1["Field"]
    RowFields --> Field2["Field"]
    
    Field1 --> DataType1["DataType"]
    Field2 --> DataType2["DataType"]
```

Sources: [lib/innodb/field.rb](), [lib/innodb/data_type.rb]()

### Field Data Types

InnoDB supports various data types for fields:

| Data Type | Description |
|-----------|-------------|
| INTEGER | Various sizes (TINYINT, SMALLINT, INT, BIGINT) |
| CHARACTER | Fixed-length character data |
| VARCHAR | Variable-length character data |
| BLOB | Binary large object |
| TEXT | Text large object |
| DATETIME | Date and time values |
| DECIMAL | Fixed-point numbers |

Each data type has its own encoding format and parsing rules.

Sources: [lib/innodb/data_type.rb](), [spec/innodb/data_type_spec.rb]()

## External References and Blob Storage

For large field values (such as TEXT or BLOB), InnoDB stores a reference in the main record and the actual data in BLOB pages:

```mermaid
graph LR
    Record["Record"] --> ExternPointer["Extern Pointer"]
    ExternPointer --> BLOBPage1["BLOB Page 1"]
    BLOBPage1 --> BLOBPage2["BLOB Page 2"]
    BLOBPage2 --> BLOBPage3["BLOB Page 3"]
```

The external reference contains:
- Space ID
- Page number
- Offset
- Length

This allows InnoDB to efficiently handle large data values without fragmenting the main index pages.

Sources: [lib/innodb/field.rb:10-16](), [lib/innodb/field.rb:97-109]()

---

# Page: Indexes and Records

# Indexes and Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [lib/innodb/data_type.rb](lib/innodb/data_type.rb)
- [lib/innodb/field.rb](lib/innodb/field.rb)
- [lib/innodb/index.rb](lib/innodb/index.rb)
- [lib/innodb/lsn.rb](lib/innodb/lsn.rb)
- [lib/innodb/page/index.rb](lib/innodb/page/index.rb)
- [lib/innodb/page/index_compressed.rb](lib/innodb/page/index_compressed.rb)
- [lib/innodb/record.rb](lib/innodb/record.rb)
- [lib/innodb/record_describer.rb](lib/innodb/record_describer.rb)
- [lib/innodb/undo_log.rb](lib/innodb/undo_log.rb)
- [spec/data/t_record_describer.ibd](spec/data/t_record_describer.ibd)
- [spec/innodb/data_type_spec.rb](spec/innodb/data_type_spec.rb)
- [spec/innodb/index_spec.rb](spec/innodb/index_spec.rb)
- [spec/innodb/record_describer_spec.rb](spec/innodb/record_describer_spec.rb)

</details>



This document explains how InnoDB indexes and records are structured and accessed within the `innodb_ruby` library. It covers the B+tree organization of indexes, the structure of index pages, record formats, and the field and data type system that interprets the raw data.

For information about specific storage management aspects like extents and segments, see [File Space Management](#4.3).

## Index Structure Overview

InnoDB uses B+tree data structures for all its indexes. Each index is represented by an `Innodb::Index` object, which provides methods to navigate and search the tree structure.

```mermaid
graph TD
    subgraph "B+tree Index Structure"
        Root["Root Page (Level 2)"] --> N1["Non-leaf Page (Level 1)"]
        Root --> N2["Non-leaf Page (Level 1)"]
        N1 --> L1["Leaf Page (Level 0)"]
        N1 --> L2["Leaf Page (Level 0)"]
        N2 --> L3["Leaf Page (Level 0)"]
        N2 --> L4["Leaf Page (Level 0)"]
        
        L1 -- "prev/next" --> L2
        L2 -- "prev/next" --> L3
        L3 -- "prev/next" --> L4
    end
    
    subgraph "Non-leaf Page Contents"
        N1 --- NR1["Key1 → Page#"]
        N1 --- NR2["Key2 → Page#"]
        N1 --- NR3["Key3 → Page#"]
    end
    
    subgraph "Leaf Page Contents"
        L1 --- R1["Key1 → Row Data"]
        L1 --- R2["Key2 → Row Data"]
        L1 --- R3["Key3 → Row Data"]
    end
```

Key characteristics of the B+tree structure:
- All leaf nodes are at the same level (level 0)
- Non-leaf nodes contain keys and pointers to child pages
- Leaf nodes contain the actual data records
- Leaf pages are linked together via prev/next pointers for efficient range scans
- The root page is the only page at its level when the tree is balanced

Sources: [lib/innodb/index.rb:1-40](), [lib/innodb/index.rb:78-108]()

## Index Implementation

The `Innodb::Index` class represents a B+tree index and provides methods to work with it:

```mermaid
classDiagram
    class Index {
        +space: Space
        +root: Page::Index
        +record_describer
        +id()
        +min_record()
        +max_record()
        +linear_search(key)
        +binary_search(key)
        +cursor(record, direction)
        +recurse(page_proc, link_proc)
        +each_record()
    }
    
    class IndexCursor {
        +record()
        +each_record()
        -next_record()
        -prev_record()
    }
    
    Index --> IndexCursor: creates
    
    class Space {
        +page(page_number)
    }
    
    Index --> Space: references
    
    class Page::Index {
        +page_header
        +level
        +index_id
        +record(offset)
        +min_record()
        +max_record()
        +each_record()
    }
    
    Index --> "1" Page::Index: has root
```

The `Innodb::Index` class is initialized with a space (tablespace) and a root page number. It provides several key methods:

- `id`: Returns the index ID from the root page header
- `min_record`/`max_record`: Find the minimum/maximum record in the index
- `cursor`: Creates an `IndexCursor` to navigate through records
- `linear_search`/`binary_search`: Find records by key using different algorithms
- `recurse`: Walk the B+tree structure depth-first
- `each_record`: Iterate through all records in the index

Sources: [lib/innodb/index.rb:1-171]()

## Index Page Structure

Each page in an index is an `Innodb::Page::Index` object. These pages have a specific structure:

```mermaid
graph TD
    subgraph "INDEX Page Structure"
        FIL_Header["FIL Header"] --> INDEX_Header["INDEX Header"]
        INDEX_Header --> FSEG_Header["FSEG Header"]
        FSEG_Header --> Infimum["Infimum Record"]
        Infimum --> Supremum["Supremum Record"]
        Supremum --> User_Records["User Records"]
        User_Records --> Free_Space["Free Space"]
        Free_Space --> Page_Directory["Page Directory"]
        Page_Directory --> FIL_Trailer["FIL Trailer"]
    end
```

Key components of an INDEX page:
- **FIL Header**: Common header for all page types (page number, type, etc.)
- **INDEX Header**: Specific to INDEX pages (level, index ID, record count, etc.)
- **FSEG Header**: File segment information for space management
- **System Records**: Infimum and Supremum anchor the record chain
- **User Records**: The actual data records, growing upward from infimum
- **Page Directory**: Slots pointing to records, growing downward from trailer
- **FIL Trailer**: Common trailer for all page types (checksum, etc.)

The `Innodb::Page::Index` class provides methods to access all these components and work with records within the page:

- `page_header`: Access the INDEX header
- `infimum`/`supremum`: Access the system records
- `each_record`: Iterate through records
- `record(offset)`: Get a record at a specific offset
- `record_cursor`: Create a cursor to navigate through records
- `directory`: Access the page directory for binary searching

Sources: [lib/innodb/page/index.rb:1-50](), [lib/innodb/page/index.rb:166-270]()

## Record Structure

Records in InnoDB are the actual data containers. The structure of a record depends on its format (compact or redundant) and type (conventional, node pointer, etc.).

```mermaid
graph TD
    subgraph "Record Structure"
        Record["Record"] --> Header["Record Header"]
        Record --> Data["Record Data"]
        
        Header --> Next["Next Record Pointer"]
        Header --> Type["Record Type"]
        Header --> HeapNumber["Heap Number"]
        Header --> NOwnedFlags["N-Owned + Flags"]
        Header --> VarHeader["Variable Header"]
        
        VarHeader --> NullBitmap["Null Bitmap"]
        VarHeader --> VarLengths["Variable Lengths"]
        
        Data --> KeyFields["Key Fields"]
        Data --> SystemFields["System Fields<br>(Transaction ID, Roll Pointer)"]
        Data --> NonKeyFields["Non-Key Fields"]
        Data --> ChildPageNumber["Child Page Number<br>(node pointers only)"]
    end
```

The record header contains metadata about the record:
- **Next Record Pointer**: Points to the next record in the page
- **Type**: Conventional (leaf), node pointer (non-leaf), infimum, or supremum
- **Heap Number**: Position in the page's heap
- **N-Owned**: Number of records "owned" by this record in the page directory
- **Flags**: Additional flags (deleted, minimum record, etc.)
- **Variable Header**: Format-specific data (nullable fields, variable lengths)

The record data contains the actual fields:
- **Key Fields**: Fields that form the index key
- **System Fields**: For clustered indexes in leaf pages (transaction ID, roll pointer)
- **Non-Key Fields**: Additional data fields
- **Child Page Number**: For node pointers in non-leaf pages

Sources: [lib/innodb/page/index.rb:22-76](), [lib/innodb/record.rb:1-30]()

## Record Formats

InnoDB supports two record formats:

### Compact Format (Newer)
- More space-efficient
- Next pointer is a relative offset
- Type and heap number packed in 16 bits
- Null bitmap for nullable fields
- Variable field lengths stored before the data

### Redundant Format (Older)
- Next pointer is an absolute offset
- Type and heap number packed differently
- Field end offsets stored for each field
- Less space-efficient but simpler structure

```mermaid
graph LR
    subgraph "Compact Format Record"
        C_Next["Next Pointer<br>(relative)"] --> C_TypeHeap["Type & Heap #<br>(16 bits)"]
        C_TypeHeap --> C_NOwnedFlags["N-Owned & Flags<br>(8 bits)"]
        C_NOwnedFlags --> C_NullBitmap["Null Bitmap"]
        C_NullBitmap --> C_VarLengths["Variable Lengths"]
        C_VarLengths --> C_Data["Field Data"]
    end
    
    subgraph "Redundant Format Record"
        R_Next["Next Pointer<br>(absolute)"] --> R_OffsetNFields["Offset Size & N Fields<br>(24 bits)"]
        R_OffsetNFields --> R_NOwnedFlags["N-Owned & Flags<br>(8 bits)"]
        R_NOwnedFlags --> R_FieldOffsets["Field End Offsets"]
        R_FieldOffsets --> R_Data["Field Data"]
    end
```

The record format is determined by the `format` field in the page header.

Sources: [lib/innodb/page/index.rb:110-133](), [lib/innodb/page/index.rb:357-416]()

## Field and Data Type System

Fields within records are represented by the `Innodb::Field` class:

```mermaid
classDiagram
    class Field {
        +position: Integer
        +name: String
        +data_type: DataType
        +nullable: Boolean
        +nullable?()
        +null?(record)
        +extern?(record)
        +variable?()
        +fixed?()
        +blob?()
        +length(record)
        +value(cursor, record)
        +extern(cursor, record)
    }
    
    class DataType {
        +type_name: Symbol
        +modifiers: Array
        +properties: Array
        +variable?()
        +blob?()
        +value(data)
        +length()
        +name()
    }
    
    Field --> "1" DataType: has
    
    class Integer {
        +value(data)
        +length()
    }
    
    class Character {
        +value(data)
        +length()
    }
    
    class DateTime {
        +value(data)
        +length()
    }
    
    class Blob {
        +value(data)
        +length()
        +variable?()
        +blob?()
    }
    
    DataType <|-- Integer
    DataType <|-- Character
    DataType <|-- DateTime
    DataType <|-- Blob
```

The `Innodb::DataType` hierarchy provides specialized classes for different data types:
- Integer types: TINYINT, SMALLINT, INT, BIGINT, etc.
- Character types: CHAR, VARCHAR
- Binary types: BINARY, VARBINARY
- Date and time types
- BLOB and TEXT types
- And more

Each data type knows how to:
- Interpret raw bytes as meaningful values
- Determine storage length
- Handle variable-length data
- Deal with special properties (unsigned, nullable, etc.)

Sources: [lib/innodb/field.rb:1-111](), [lib/innodb/data_type.rb:1-121]()

## Record Navigation and Searching

InnoDB provides efficient ways to navigate and search through records:

### Cursors

Two types of cursors are available:

1. **Page Record Cursor**: Works within a single page
   - Created by `page.record_cursor(offset, direction)`
   - Moves through the linked list of records in a page

2. **Index Cursor**: Works across multiple pages
   - Created by `index.cursor(record, direction)`
   - Can navigate through the entire index

Both cursors support forward and backward movement.

```mermaid
graph TD
    subgraph "Index Navigation"
        IC["index.cursor()"] --> IPF["Iterate Forward"]
        IC --> IPB["Iterate Backward"]
        IPF --> IR1["Record 1<br>(Page A)"]
        IR1 --> IR2["Record 2<br>(Page A)"]
        IR2 --> IR3["Record 3<br>(Page B)"]
        
        IPB -.-> IR3
        IR3 -.-> IR2
        IR2 -.-> IR1
    end
    
    subgraph "Page Navigation"
        PC["page.record_cursor()"] --> PPF["Iterate Forward"]
        PC --> PPB["Iterate Backward"]
        PPF --> PR1["Record 1"]
        PR1 --> PR2["Record 2"]
        PR2 --> PR3["Record 3"]
        
        PPB -.-> PR3
        PR3 -.-> PR2
        PR2 -.-> PR1
    end
```

### Searching Algorithms

Two main search algorithms are provided:

1. **Linear Search**: Sequential scan through records
   - `index.linear_search(key)` or `page.linear_search_from_cursor(cursor, key)`
   - Simple but less efficient for many records

2. **Binary Search**: Uses the page directory for faster searching
   - `index.binary_search(key)` or `page.binary_search_by_directory(directory, key)`
   - Much more efficient for pages with many records

The binary search algorithm recursively divides the directory to find the closest record, then performs a short linear scan if needed.

Sources: [lib/innodb/page/index.rb:718-958](), [lib/innodb/index.rb:178-239]()

## Working with Records using Record Describers

To interpret the binary data in records, `innodb_ruby` uses Record Describers:

```mermaid
classDiagram
    class RecordDescriber {
        +description: Hash
        +type(type)
        +key(name, *type)
        +row(name, *type)
        +field_names()
    }
    
    class Space {
        +record_describer
    }
    
    class Index {
        +record_describer
    }
    
    class Page::Index {
        +record_describer
        +record_format
        +record_fields
    }
    
    RecordDescriber --> Space: describes records in
    RecordDescriber --> Index: describes records in
    Space --> Index: contains
    Index --> Page::Index: contains pages
```

The `Innodb::RecordDescriber` class describes the structure of records:
- Defines the index type (`clustered` or `secondary`)
- Specifies key fields (column name and data type)
- Specifies non-key fields (column name and data type)
- Helps interpret the binary data as meaningful values

Record describers can be defined:
1. **Statically**: By creating a subclass with the structure defined in the class
2. **Dynamically**: By instantiating the class and adding fields at runtime

Example of a static record describer:

```ruby
class MyTablePrimaryKey < Innodb::RecordDescriber
  type :clustered
  key "id", :INT, :UNSIGNED, :NOT_NULL
  row "name", "VARCHAR(50)", :NOT_NULL
  row "created_at", :DATETIME
end
```

Sources: [lib/innodb/record_describer.rb:1-120](), [lib/innodb/page/index.rb:548-601]()

## Putting It All Together

Working with InnoDB indexes and records typically follows this flow:

1. Create a space object for the tablespace file
2. Create or assign a record describer
3. Access an index by its ID
4. Search or iterate through records
5. Access fields within the records

```mermaid
sequenceDiagram
    participant Client
    participant Space
    participant Index
    participant Page
    participant Record
    participant Field
    
    Client->>Space: new(filename)
    Client->>Space: record_describer = RecordDescriber
    Client->>Space: index(index_id)
    Space->>Index: new(space, root_page)
    Client->>Index: binary_search([key])
    Index->>Page: binary_search_by_directory()
    Page->>Record: record(offset)
    Client->>Record: fields["column_name"]
    Record->>Field: value()
```

This document provides an overview of how InnoDB indexes and records are structured and accessed in the `innodb_ruby` library. For more information about specific storage management topics, refer to the other sections of this documentation.

Sources: [lib/innodb/index.rb:14-40](), [lib/innodb/page/index.rb:603-661](), [spec/innodb/index_spec.rb:10-96](), [spec/innodb/record_describer_spec.rb:5-164]()

---

# Page: File Space Management

# File Space Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/fseg_entry.rb](lib/innodb/fseg_entry.rb)
- [lib/innodb/list.rb](lib/innodb/list.rb)
- [lib/innodb/page/fsp_hdr_xdes.rb](lib/innodb/page/fsp_hdr_xdes.rb)
- [lib/innodb/page/inode.rb](lib/innodb/page/inode.rb)
- [lib/innodb/xdes.rb](lib/innodb/xdes.rb)
- [spec/innodb/checksum_spec.rb](spec/innodb/checksum_spec.rb)
- [spec/innodb/page/fsp_hdr_xdes_spec.rb](spec/innodb/page/fsp_hdr_xdes_spec.rb)
- [spec/innodb/page/index_spec.rb](spec/innodb/page/index_spec.rb)
- [spec/innodb/page/inode_spec.rb](spec/innodb/page/inode_spec.rb)
- [spec/innodb/page/trx_sys_spec.rb](spec/innodb/page/trx_sys_spec.rb)
- [spec/innodb/space_spec.rb](spec/innodb/space_spec.rb)
- [spec/innodb/xdes_spec.rb](spec/innodb/xdes_spec.rb)
- [spec/innodb_spec.rb](spec/innodb_spec.rb)
- [spec/spec_helper.rb](spec/spec_helper.rb)

</details>



This page documents how InnoDB manages file space allocation, including extents, segments, and the data structures used to track them. For information about page types and their internal structure, see [Pages and Page Types](#4.1). For details on indexes and how they relate to space management, see [Indexes and Records](#4.2).

## Overview of InnoDB Space Management

InnoDB organizes data storage in a hierarchical structure:

- **Tablespaces**: The highest level container (either system tablespace or individual .ibd files)
- **Segments**: Logical grouping of extents for a specific purpose (e.g., index leaf pages)
- **Extents**: Fixed-size groups of contiguous pages (usually 64 pages or 1MB)
- **Pages**: Fixed-size blocks (typically 16KB) that contain the actual data

```mermaid
graph TD
    subgraph "Hierarchy"
        TS["Tablespace"]
        SEG["Segments (Index Segments)"]
        EXT["Extents (1MB/64 pages)"]
        PAGE["Pages (16KB)"]
        
        TS --> SEG
        SEG --> EXT
        EXT --> PAGE
    end
    
    subgraph "Space Management Pages"
        FSP["FSP_HDR (Page 0)"]
        XDES["XDES Pages"]
        INODE["INODE Pages"]
        
        FSP --- XDES
        FSP --- INODE
    end
```

Sources: [lib/innodb/space_spec.rb:60-64](), [lib/innodb/page/fsp_hdr_xdes.rb:5-15]()

## Tablespace Structure

A tablespace in InnoDB is divided into pages, with each page typically 16KB in size (though this can be configured). The pages are numbered sequentially starting from 0. For every 16,384 pages, InnoDB places special pages to manage the file space:

- **Page 0**: Always an FSP_HDR (File Space Header) page
- **Pages 16384, 32768, etc.**: XDES (Extent Descriptor) pages
- **Other special pages**: INODE pages, index pages, etc.

```mermaid
graph LR
    subgraph "Tablespace Layout"
        P0["Page 0\n(FSP_HDR)"]
        P1["Page 1\n(IBUF_BITMAP)"]
        P2["Page 2\n(INODE)"]
        P3-P16383["Pages 3-16383\n(Various types)"]
        P16384["Page 16384\n(XDES)"]
        
        P0 --- P1
        P1 --- P2
        P2 --- P3-P16383
        P3-P16383 --- P16384
    end
```

Sources: [lib/innodb/page/fsp_hdr_xdes.rb:6-14](), [lib/innodb/space_spec.rb:72-82]()

## FSP and XDES Pages

### FSP_HDR Page Structure

The FSP_HDR page (Page 0) contains critical information about the tablespace:

```mermaid
classDiagram
    class "FSP_HDR Page" {
        +FIL header
        +FSP header
        +XDES entries array (256)
        +Encryption header
        +SDI header
        +Unused space
        +FIL trailer
    }
    
    class "FSP Header" {
        +space_id: uint32
        +size: uint32
        +free_limit: uint32
        +flags: uint32
        +frag_n_used: uint32
        +list[free]: List
        +list[free_frag]: List
        +list[full_frag]: List
        +first_unused_seg: uint64
        +list[full_inodes]: List
        +list[free_inodes]: List
    }
    
    class "XDES Entry" {
        +file segment ID
        +list node pointers
        +state (free/frag/etc)
        +page bitmap (64 pages)
    }
    
    "FSP_HDR Page" --> "FSP Header" : contains
    "FSP_HDR Page" --> "XDES Entry" : contains array
```

Sources: [lib/innodb/page/fsp_hdr_xdes.rb:34-48](), [lib/innodb/page/fsp_hdr_xdes.rb:107-121]()

### XDES Pages

XDES pages appear every 16,384 pages in the tablespace. They have the same structure as FSP_HDR pages but with an empty (zero-filled) FSP header. Each XDES page can track the allocation status of 16,384 pages (256 extents of 64 pages each).

Sources: [lib/innodb/page/fsp_hdr_xdes.rb:6-14](), [lib/innodb/space_spec.rb:162-183]()

## Extent Management

### Extent Structure

An extent is a group of contiguous pages, typically 64 pages (1MB). Extents are the basic units of space allocation in InnoDB. Each extent is tracked by an XDES (Extent Descriptor) entry, which is stored in FSP_HDR or XDES pages.

The XDES entry contains:
- File segment ID (if the extent is allocated to a segment)
- List node pointers (for linking in various lists)
- State (free, free_frag, full_frag, or fseg)
- Page bitmap (2 bits per page, indicating free/used status)

```mermaid
classDiagram
    class Xdes {
        +offset: int
        +start_page: int
        +end_page: int
        +fseg_id: uint64
        +list: List::Node
        +state: Symbol
        +bitmap: Bytes
        +free_pages()
        +used_pages()
        +page_status(page_number)
    }
    
    class PageStatus {
        +free: Boolean
        +clean: Boolean
    }
    
    Xdes --> PageStatus : provides
```

Sources: [lib/innodb/xdes.rb:12-13](), [lib/innodb/xdes.rb:34-49](), [lib/innodb/xdes.rb:81-95]()

### Extent States

Extents can be in one of four states:

1. **Free**: The extent is completely free and on the space's FREE list
2. **Free_Frag**: The extent has some free pages and is on the FREE_FRAG list
3. **Full_Frag**: All pages in the extent are used individually and the extent is on the FULL_FRAG list
4. **Fseg**: The entire extent is allocated to a file segment

Sources: [lib/innodb/xdes.rb:34-49]()

### Extent Lists

InnoDB maintains several lists of extents in the FSP header:

- **FREE list**: Completely unused extents
- **FREE_FRAG list**: Extents with some free pages
- **FULL_FRAG list**: Extents with all pages used (but not assigned to a segment)

```mermaid
graph TD
    FSP["FSP Header"]
    
    subgraph "Extent Lists"
        FREE["FREE: Completely free extents"]
        FREE_FRAG["FREE_FRAG: Partially used extents"]
        FULL_FRAG["FULL_FRAG: Fully used extents"]
    end
    
    FSP --> FREE
    FSP --> FREE_FRAG
    FSP --> FULL_FRAG
    
    subgraph "XDES Entries"
        XDES1["XDES Entry (state: free)"]
        XDES2["XDES Entry (state: free_frag)"]
        XDES3["XDES Entry (state: full_frag)"]
    end
    
    FREE --> XDES1
    FREE_FRAG --> XDES2
    FULL_FRAG --> XDES3
```

Sources: [lib/innodb/page/fsp_hdr_xdes.rb:164-169](), [lib/innodb/list.rb:206-215]()

## File Segments

### Segment Structure

A file segment is a logical group of pages used for a specific purpose, like storing the leaf pages of an index. A segment consists of:

1. An inode entry (stored in an INODE page)
2. A list of extents fully allocated to the segment
3. Individual pages allocated from shared extents
4. Fragment array pages (the first few pages may be allocated individually)

```mermaid
graph TD
    INODE["Inode Entry"]
    
    subgraph "Segment Lists"
        FREE["FREE: Free extents"]
        NOT_FULL["NOT_FULL: Partially used extents"]
        FULL["FULL: Fully used extents"]
    end
    
    INODE --> FREE
    INODE --> NOT_FULL
    INODE --> FULL
    
    INODE --> FRAG["Fragment Array (32 pages)"]
```

Sources: [lib/innodb/page/inode.rb:4-7](), [lib/innodb/page/inode.rb:58-71]()

### INODE Pages

INODE pages contain arrays of inode entries, each describing a file segment. Each inode entry contains:

- File segment ID
- Three lists of extents (FREE, NOT_FULL, FULL)
- Fragment array (up to 32 individual pages)
- Number of used pages in the NOT_FULL list

```mermaid
classDiagram
    class "INODE Page" {
        +FIL header
        +List entry
        +Inode array
        +FIL trailer
    }
    
    class "Inode Entry" {
        +fseg_id: uint64
        +not_full_n_used: uint32
        +list[free]: List
        +list[not_full]: List
        +list[full]: List
        +magic_n: uint32
        +frag_array[32]: Array
    }
    
    "INODE Page" --> "Inode Entry" : contains array
```

Sources: [lib/innodb/page/inode.rb:4-7](), [lib/innodb/page/inode_spec.rb:44-59]()

### File Segment Entry

File segment entries (FSEG entries) are pointers to inode entries. They appear in various places:

- In the header of INDEX pages (for index segment tracking)
- In the TRX_SYS page (for system segments)

Each FSEG entry contains:
- Space ID
- Page number of the INODE page
- Offset within that page

Sources: [lib/innodb/fseg_entry.rb:4-32]()

## List Management

InnoDB uses a doubly-linked list structure to track various entities like extents and inodes. The `Innodb::List` class implements this functionality. Lists are used throughout the space management system:

- FSP header contains five lists (FREE, FREE_FRAG, FULL_FRAG, FULL_INODES, FREE_INODES)
- Each inode entry contains three lists (FREE, NOT_FULL, FULL)

A list consists of:
- Base node (stored in the containing structure)
- Linked nodes (each node contains prev/next pointers)

```mermaid
classDiagram
    class "List::BaseNode" {
        +length: uint32
        +first: Address
        +last: Address
    }
    
    class "List::Node" {
        +prev: Address
        +next: Address
    }
    
    class "Page::Address" {
        +page: uint32
        +offset: uint16
    }
    
    "List::BaseNode" --> "Page::Address" : points to
    "List::Node" --> "Page::Address" : contains
```

Sources: [lib/innodb/list.rb:9-20](), [lib/innodb/list.rb:53-66]()

### Specialized List Types

The library implements several specialized list types:

- `List::Xdes`: For extent descriptor entries
- `List::Inode`: For inode pages
- `List::UndoPage`: For undo log pages
- `List::History`: For history lists

Each specialized list knows how to convert an address to the appropriate object.

Sources: [lib/innodb/list.rb:206-244]()

## Space Management in the Code

The `Innodb::Space` class is the main entry point for working with tablespaces. It provides methods to:

- Access pages by number
- Find the appropriate XDES page for a given page
- Find the appropriate XDES entry for a given page
- Iterate through all XDES pages or entries

```mermaid
graph TD
    Space["Innodb::Space"]
    
    Space --> Page["page(page_number)"]
    Space --> FSP["fsp()"]
    Space --> XDES["xdes_for_page(page_number)"]
    
    Page --> FspHdrXdes["Innodb::Page::FspHdrXdes"]
    Page --> InodePage["Innodb::Page::Inode"]
    Page --> IndexPage["Innodb::Page::Index"]
    
    FspHdrXdes --> Fsp["fsp_header()"]
    FspHdrXdes --> XdesEntries["each_xdes()"]
    
    InodePage --> InodeEntries["each_inode()"]
    IndexPage --> FsegHeader["fseg_header"]
```

Sources: [spec/innodb/space_spec.rb:72-82](), [spec/innodb/space_spec.rb:209-218]()

## Summary

InnoDB's file space management system is a hierarchical structure of tablespaces, segments, extents, and pages. Special page types (FSP_HDR, XDES, INODE) and data structures (lists, XDES entries, inodes) track space allocation and usage. Understanding this system is essential for efficient database operation and troubleshooting.

The innodb_ruby library provides tools to examine and analyze these structures, allowing database administrators and developers to gain insights into the low-level storage organization of InnoDB databases.

---

# Page: Dictionary and System Pages

# Dictionary and System Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/page/blob.rb](lib/innodb/page/blob.rb)
- [lib/innodb/page/ibuf_bitmap.rb](lib/innodb/page/ibuf_bitmap.rb)
- [lib/innodb/page/sys_data_dictionary_header.rb](lib/innodb/page/sys_data_dictionary_header.rb)
- [lib/innodb/page/sys_ibuf_header.rb](lib/innodb/page/sys_ibuf_header.rb)
- [lib/innodb/page/sys_rseg_header.rb](lib/innodb/page/sys_rseg_header.rb)
- [lib/innodb/page/trx_sys.rb](lib/innodb/page/trx_sys.rb)
- [lib/innodb/sdi.rb](lib/innodb/sdi.rb)
- [lib/innodb/sdi/sdi_object.rb](lib/innodb/sdi/sdi_object.rb)
- [lib/innodb/sdi/table.rb](lib/innodb/sdi/table.rb)
- [lib/innodb/sdi/table_column.rb](lib/innodb/sdi/table_column.rb)
- [lib/innodb/sdi/table_index.rb](lib/innodb/sdi/table_index.rb)
- [lib/innodb/sdi/table_index_element.rb](lib/innodb/sdi/table_index_element.rb)
- [spec/innodb/log_group_spec.rb](spec/innodb/log_group_spec.rb)
- [spec/innodb/log_reader_spec.rb](spec/innodb/log_reader_spec.rb)
- [spec/innodb/log_record_spec.rb](spec/innodb/log_record_spec.rb)

</details>



This page provides a technical overview of the dictionary and system pages in InnoDB storage engine as represented in the innodb_ruby library. These specialized pages contain critical metadata that governs how InnoDB manages tables, indexes, transactions, and other system structures. For information about other page types such as index pages or file space management pages, see [Pages and Page Types](#4.1) and [File Space Management](#4.3).

## 1. Overview of System Pages

InnoDB maintains several types of system pages that are essential for database operation. Each serves a specific purpose in maintaining the internal state of the storage engine.

```mermaid
graph TD
    subgraph "System Pages"
        SDD["SysDataDictionaryHeader<br/>Page #7 in ibdata1"] --> Tables["System Tables<br/>SYS_TABLES, SYS_COLUMNS, etc."]
        TRX["TrxSys<br/>Page #5 in ibdata1"] --> RSEGS["Rollback Segments"]
        TRX --> DWB["Doublewrite Buffer Info"]
        TRX --> BLOG["Binary Log Info"]
        
        IBUFH["SysIbufHeader<br/>Insert Buffer Header"] --> IBUFT["Insert Buffer Tree"]
        
        RSEG["SysRsegHeader<br/>Rollback Segment"] --> UNDO["Undo Logs"]
        
        BLOB["BLOB Pages"] --> BDATA["Binary Large Object Data"]
    end
    
    subgraph "Data Dictionary"
        Tables --> Table["Table Definitions"]
        Tables --> Index["Index Definitions"]
        Tables --> Column["Column Definitions"]
        Tables --> Field["Field Definitions"]
    end
    
    subgraph "Serialized Dictionary Information"
        SDI["SDI Structure"] --> SDITable["Table Metadata"]
        SDI --> SDIIndex["Index Metadata"]
        SDI --> SDIColumn["Column Metadata"]
    end
```

Sources: [lib/innodb/page/sys_data_dictionary_header.rb](), [lib/innodb/page/trx_sys.rb](), [lib/innodb/page/blob.rb](), [lib/innodb/page/sys_rseg_header.rb](), [lib/innodb/page/sys_ibuf_header.rb]()

## 2. Data Dictionary Header

The data dictionary header contains critical metadata about the InnoDB database, including maximum IDs for various objects and pointers to system tables. It's located in a fixed page in the system tablespace (typically `ibdata1`).

### 2.1 Structure of the Data Dictionary Header

The `SysDataDictionaryHeader` class in the innodb_ruby library represents this structure:

```mermaid
classDiagram
    class SysDataDictionaryHeader {
        +max_row_id
        +max_table_id
        +max_index_id
        +max_space_id
        +unused_mix_id_low
        +indexes
        +unused_space
        +fseg
    }
    
    class SystemIndexes {
        +SYS_TABLES
        +SYS_COLUMNS
        +SYS_INDEXES
        +SYS_FIELDS
    }
    
    SysDataDictionaryHeader --> SystemIndexes: contains
```

The header contains the following key information:
- Maximum ID values for rows, tables, indexes, and tablespaces
- References to system tables and their indexes
- File segment information for the data dictionary

Sources: [lib/innodb/page/sys_data_dictionary_header.rb:6-16](), [lib/innodb/page/sys_data_dictionary_header.rb:29-66]()

### 2.2 System Tables

The data dictionary header points to several critical system tables that store metadata about all objects in the database:

| System Table | Purpose | Primary Key Structure |
|--------------|---------|------------------------|
| SYS_TABLES   | Stores table definitions | Table ID |
| SYS_COLUMNS  | Stores column definitions | Table ID, Column Position |
| SYS_INDEXES  | Stores index definitions | Index ID |
| SYS_FIELDS   | Stores field definitions for indexes | Index ID, Field Position |

These system tables are themselves stored as InnoDB tables and can be accessed through the data dictionary header.

Sources: [lib/innodb/page/sys_data_dictionary_header.rb:37-60]()

## 3. Transaction System Page

The transaction system (TRX_SYS) page is a specialized page that contains information critical for InnoDB's transaction processing. It is always located at page 5 of the system tablespace.

### 3.1 TRX_SYS Page Structure

```mermaid
classDiagram
    class TrxSys {
        +trx_id: Current transaction ID
        +fseg: File segment for TRX_SYS
        +rsegs: Rollback segment array
        +binary_log: Local binary log info
        +master_log: Master binary log info
        +doublewrite: Doublewrite buffer info
    }
    
    class RsegSlot {
        +offset: Position in page
        +space_id: Tablespace ID
        +page_number: Page number
    }
    
    class MysqlLogInfo {
        +magic_n: Identification marker
        +offset: Log position
        +name: Log file name
    }
    
    class DoublewriteInfo {
        +fseg: File segment
        +page_info: Page information
        +space_id_stored: Boolean flag
    }
    
    TrxSys --> RsegSlot: contains[128]
    TrxSys --> MysqlLogInfo: contains
    TrxSys --> DoublewriteInfo: contains
```

The TRX_SYS page contains:
- The current transaction ID
- An array of up to 128 rollback segment references
- Binary log positioning information
- Doublewrite buffer information

Sources: [lib/innodb/page/trx_sys.rb:21-55](), [lib/innodb/page/trx_sys.rb:161-172]()

### 3.2 Page Layout

The TRX_SYS page has a specific layout with different sections located at fixed offsets:

| Section | Location | Content |
|---------|----------|---------|
| TRX_SYS Header | After FIL header | Transaction ID and file segment information |
| Rollback Segments Array | After TRX_SYS header | Array of 128 slots for rollback segments |
| Master Binary Log Info | 2000 bytes from end | Position in master's binary log |
| Local Binary Log Info | 1000 bytes from end | Position in local binary log |
| Doublewrite Buffer Info | 200 bytes from end | Doublewrite buffer information |

Sources: [lib/innodb/page/trx_sys.rb:58-95]()

### 3.3 Rollback Segments

Rollback segments are a critical part of InnoDB's MVCC (Multi-Version Concurrency Control) implementation. The TRX_SYS page contains references to up to 128 rollback segments spread across the tablespace.

```mermaid
graph TD
    TRX["TRX_SYS Page"] --> RSA["Rollback Segment Array"]
    RSA --> RS1["Rollback Segment 1<br/>{space_id, page_number}"]
    RSA --> RS2["Rollback Segment 2<br/>{space_id, page_number}"]
    RSA --> RSN["Rollback Segment N<br/>{space_id, page_number}"]
    
    RS1 --> UL1["Undo Logs"]
    RS2 --> UL2["Undo Logs"]
    RSN --> ULN["Undo Logs"]
```

Sources: [lib/innodb/page/trx_sys.rb:109-122]()

## 4. Rollback Segment Header Pages

Rollback segment header pages (SYS_RSEG_HEADER) manage undo logs, which are essential for transaction rollback and MVCC.

### 4.1 Structure of Rollback Segment Header

```mermaid
classDiagram
    class SysRsegHeader {
        +max_size: Maximum size
        +history_size: Size of history list
        +history_list: List of undo logs
        +fseg: File segment information
    }
    
    class UndoSegmentSlot {
        +page_number: Page containing undo log
    }
    
    SysRsegHeader --> UndoSegmentSlot: contains[1024]
```

Each rollback segment header contains:
- Size parameters
- A history list of undo logs
- An array of 1024 slots for undo segments

Sources: [lib/innodb/page/sys_rseg_header.rb:6-12](), [lib/innodb/page/sys_rseg_header.rb:36-46]()

## 5. BLOB Pages

BLOB (Binary Large Object) pages are specialized pages used to store large values that don't fit within a normal record.

### 5.1 BLOB Page Structure

```mermaid
classDiagram
    class BlobPage {
        +length: Data length
        +next: Next BLOB page number
        +data: Actual BLOB data
    }
```

BLOB pages contain:
- A header with the length of the stored data
- A pointer to the next BLOB page (if the data spans multiple pages)
- The actual BLOB data

Sources: [lib/innodb/page/blob.rb:6-39]()

### 5.2 BLOB Page Chains

Large BLOBs can span multiple pages, forming a linked list:

```mermaid
graph LR
    BP1["BLOB Page 1<br/>length=16384<br/>next=Page 2"] --> BP2["BLOB Page 2<br/>length=8192<br/>next=NULL"]
    
    Record["Table Record"] --> |"extern pointer"| BP1
```

Sources: [lib/innodb/page/blob.rb:35-39]()

## 6. Insert Buffer Pages

The Insert Buffer (InnoDB Change Buffer in newer versions) is an optimization to batch secondary index updates. It uses several specialized page types.

### 6.1 Insert Buffer Header

The `SysIbufHeader` class represents the insert buffer header which contains file segment information for the insert buffer:

```mermaid
classDiagram
    class SysIbufHeader {
        +fseg: File segment information
    }
```

Sources: [lib/innodb/page/sys_ibuf_header.rb:6-9](), [lib/innodb/page/sys_ibuf_header.rb:19-25]()

### 6.2 Insert Buffer Bitmap

The insert buffer bitmap tracks which pages have changes buffered in the insert buffer:

```mermaid
classDiagram
    class IbufBitmap {
        +bitmap: Bitmap data
    }
```

Sources: [lib/innodb/page/ibuf_bitmap.rb:6-16]()

## 7. Serialized Dictionary Information (SDI)

Serialized Dictionary Information (SDI) is a more recent addition to InnoDB that stores table and tablespace metadata directly within the tablespace files.

### 7.1 SDI Structure

```mermaid
classDiagram
    class Sdi {
        +space: Tablespace
        +version: SDI version
        +root_page_number: Root page of SDI index
        +valid?: Checks if SDI is valid
        +index: Access to SDI index
        +each_object(): Enumerates objects
    }
    
    class SdiObject {
        +type: Object type
        +id: Object ID
        +data: Object data
        +name: Object name
    }
    
    class Table {
        +name: Table name
        +columns: Column definitions
        +indexes: Index definitions
        +space_id: Tablespace ID
    }
    
    class TableColumn {
        +name: Column name
        +type: Data type
        +nullable?: Is column nullable
        +hidden?: Is column hidden
    }
    
    class TableIndex {
        +name: Index name
        +type: Index type (PRIMARY, UNIQUE, etc.)
        +elements: Index elements
        +root_page_number: Root page of index
    }
    
    class TableIndexElement {
        +column: Related column
        +ordinal_position: Position in index
        +length: Length of indexed field
        +type: Element type (key, row, sys)
    }
    
    Sdi --> SdiObject: contains
    SdiObject <|-- Table
    Table --> TableColumn: has many
    Table --> TableIndex: has many
    TableIndex --> TableIndexElement: has many
    TableIndexElement --> TableColumn: references
```

SDI contains detailed metadata about tables and indexes in a JSON-like format, stored in compressed form within special records in the tablespace.

Sources: [lib/innodb/sdi.rb](), [lib/innodb/sdi/sdi_object.rb](), [lib/innodb/sdi/table.rb](), [lib/innodb/sdi/table_column.rb](), [lib/innodb/sdi/table_index.rb](), [lib/innodb/sdi/table_index_element.rb]()

### 7.2 SDI vs. Data Dictionary

The SDI is designed to make tablespaces self-describing, unlike the traditional data dictionary which is centralized in the system tablespace. This allows for easier transportability of tablespace files between MySQL instances.

| Feature | Data Dictionary | SDI |
|---------|----------------|-----|
| Location | System tablespace (ibdata1) | Within each tablespace file |
| Scope | All database objects | Only objects in the tablespace |
| Format | InnoDB tables | Compressed JSON-like data |
| Accessibility | Via system tables | Via SDI parser |
| Purpose | System operation | Metadata portability |

Sources: [lib/innodb/sdi.rb:29-74](), [lib/innodb/sdi/sdi_object.rb:14-26]()

## 8. Relationships Between System Pages

The various system pages work together to provide the metadata framework that InnoDB uses to manage database objects and operations.

```mermaid
graph TD
    DD["Data Dictionary"] -->|"defines"| Tables["User Tables"]
    DD -->|"defines"| Indexes["User Indexes"]
    
    TRX["TRX_SYS Page"] -->|"references"| RSEG["Rollback Segments"]
    RSEG -->|"maintains"| Undo["Undo Logs"]
    
    Tables -->|"large values"| BLOB["BLOB Pages"]
    
    SDI["Serialized Dictionary Information"] -->|"describes"| Tables
    SDI -->|"describes"| Indexes
    
    IB["Insert Buffer"] -->|"optimizes"| Indexes
    IBM["IBUF_BITMAP"] -->|"tracks"| IB
```

Sources: [lib/innodb/page/sys_data_dictionary_header.rb](), [lib/innodb/page/trx_sys.rb](), [lib/innodb/sdi.rb]()

---

# Page: Transaction System

# Transaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/log.rb](lib/innodb/log.rb)
- [lib/innodb/log_block.rb](lib/innodb/log_block.rb)
- [lib/innodb/log_record.rb](lib/innodb/log_record.rb)
- [lib/innodb/page/blob.rb](lib/innodb/page/blob.rb)
- [lib/innodb/page/ibuf_bitmap.rb](lib/innodb/page/ibuf_bitmap.rb)
- [lib/innodb/page/sys_data_dictionary_header.rb](lib/innodb/page/sys_data_dictionary_header.rb)
- [lib/innodb/page/sys_ibuf_header.rb](lib/innodb/page/sys_ibuf_header.rb)
- [lib/innodb/page/sys_rseg_header.rb](lib/innodb/page/sys_rseg_header.rb)
- [lib/innodb/page/trx_sys.rb](lib/innodb/page/trx_sys.rb)
- [lib/innodb/util/buffer_cursor.rb](lib/innodb/util/buffer_cursor.rb)
- [spec/innodb/log_block_spec.rb](spec/innodb/log_block_spec.rb)
- [spec/innodb/log_spec.rb](spec/innodb/log_spec.rb)
- [spec/innodb/util/buffer_cursor_spec.rb](spec/innodb/util/buffer_cursor_spec.rb)

</details>



The InnoDB Transaction System is a critical component that ensures the ACID properties (Atomicity, Consistency, Isolation, Durability) of database operations. The `innodb_ruby` library provides tools to analyze and understand the on-disk structures that implement this transaction system. This document explains how the transaction system is represented in the library, including transaction logs, system pages, and rollback segments.

For information about transaction log structure specifically, see [Log Structure](#5.1). For details about undo logs, see [Undo Logs](#5.2).

## Overview of InnoDB Transaction System

InnoDB's transaction system ensures that database operations are atomic and durable, even in the event of crashes or power failures. This is achieved through several key components:

1. **Transaction Logs (Redo Logs)** - Sequential logs that record changes to data pages
2. **Rollback Segments** - Contain undo logs for transaction rollback and MVCC (Multi-Version Concurrency Control)
3. **Transaction System Pages** - Special system pages storing transaction state
4. **Doublewrite Buffer** - Prevents partial page writes during crashes

The `innodb_ruby` library provides classes to parse and analyze these structures, helping database administrators and developers understand InnoDB's internal workings.

```mermaid
flowchart TD
    subgraph "Transaction System Components"
        TRX["Transaction"]
        REDO["Redo Logs"]
        UNDO["Undo Logs"]
        TRX_SYS["Transaction System Page"]
        DWB["Doublewrite Buffer"]
    end

    TRX -->|"records changes in"| REDO
    TRX -->|"stores old versions in"| UNDO
    TRX -->|"updates state in"| TRX_SYS
    TRX_SYS -->|"manages"| DWB
    
    subgraph "innodb_ruby Classes"
        LogClass["Innodb::Log"]
        LogBlockClass["Innodb::LogBlock"]
        LogRecordClass["Innodb::LogRecord"]
        TrxSysClass["Innodb::Page::TrxSys"]
        RsegClass["Innodb::Page::SysRsegHeader"]
    end
    
    REDO -.->|"parsed by"| LogClass
    REDO -.->|"contains"| LogBlockClass
    LogBlockClass -.->|"contains"| LogRecordClass
    TRX_SYS -.->|"parsed by"| TrxSysClass
    UNDO -.->|"managed by"| RsegClass
```

Sources: [lib/innodb/log.rb](), [lib/innodb/log_block.rb](), [lib/innodb/log_record.rb](), [lib/innodb/page/trx_sys.rb](), [lib/innodb/page/sys_rseg_header.rb]()

## Transaction Log Structure

InnoDB transaction logs (also called redo logs) are sequential files that record all changes made to database pages. These logs are used during crash recovery to replay changes that might not have been flushed to disk.

In `innodb_ruby`, transaction logs are represented by the `Innodb::Log` class, which parses the log file structure:

```mermaid
classDiagram
    class LogFile {
        +header
        +checkpoint
        +blocks
    }
    
    class LogHeader {
        +group_id
        +start_lsn
        +file_no
        +created_by
    }
    
    class CheckpointSet {
        +checkpoint_1
        +checkpoint_2
    }
    
    class Checkpoint {
        +number
        +lsn
        +lsn_offset
        +buffer_size
        +archived_lsn
        +group_array
        +checksum_1
        +checksum_2
        +fsp_free_limit
        +fsp_magic
    }
    
    class LogBlock {
        +header
        +data
        +trailer
        +checksum
        +calculate_checksum()
        +corrupt?()
    }
    
    LogFile --> LogHeader: contains
    LogFile --> CheckpointSet: contains
    LogFile o-- LogBlock: contains many
    CheckpointSet --> Checkpoint: contains 2
```

The log file consists of:

1. A header with metadata
2. Two redundant checkpoints (for crash safety)
3. A series of fixed-size log blocks (512 bytes each)

The `Innodb::LogBlock` class parses individual blocks within the log file:

### Log Block Structure

Each log block has the following structure:

```
+----------------+----------------+---------------------+
| Header (12B)   | Data (496B)    | Trailer (4B)        |
+----------------+----------------+---------------------+
```

The log block header contains:
- A flush bit (indicating if the block has been flushed to disk)
- Block number (for tracking sequence)
- Data length
- First record group offset
- Checkpoint number

Sources: [lib/innodb/log.rb:5-154](), [lib/innodb/log_block.rb:5-128]()

## Transaction Log Records

Within log blocks are individual log records that describe specific changes to database pages. The `Innodb::LogRecord` class parses these records, which can represent various operations such as record inserts, updates, deletes, page creations, and more.

```mermaid
classDiagram
    class LogRecord {
        +lsn
        +size
        +preamble
        +payload
        +read(cursor)
        +dump()
    }
    
    class Preamble {
        +type
        +single_record
        +space
        +page_number
    }
    
    LogRecord --> Preamble: contains
    
    class RecordTypes {
        <<enumeration>>
        MLOG_1BYTE
        MLOG_2BYTE
        REC_INSERT
        REC_UPDATE_IN_PLACE
        REC_DELETE
        PAGE_CREATE
        UNDO_INSERT
        ...many more...
    }
    
    Preamble --> RecordTypes: has type
```

Log records vary in structure depending on their type, but generally contain:
1. A preamble indicating the record type and affected page
2. Operation-specific payload data

The library supports over 50 different record types, as defined in the `RECORD_TYPES` constant in `LogRecord`. Some of the most common include:
- Insert operations (`REC_INSERT`, `COMP_REC_INSERT`)
- Update operations (`REC_UPDATE_IN_PLACE`, `COMP_REC_UPDATE_IN_PLACE`)
- Delete operations (`REC_DELETE`, `COMP_REC_DELETE`)
- Page management operations (`PAGE_CREATE`, `PAGE_REORGANIZE`)
- Undo log operations (`UNDO_INSERT`, `UNDO_INIT`)

Sources: [lib/innodb/log_record.rb:5-366]()

## Transaction System Page

The Transaction System Page is a special page in the system tablespace (space 0, page 5) that contains critical transaction system information. In `innodb_ruby`, this page is parsed by the `Innodb::Page::TrxSys` class.

```mermaid
classDiagram
    class TrxSysPage {
        +trx_sys_header
        +rsegs_array
        +binary_log_info
        +master_log_info
        +doublewrite_info
    }
    
    class Header {
        +trx_id
        +fseg
        +rsegs
        +binary_log
        +master_log
        +doublewrite
    }
    
    class RsegSlot {
        +offset
        +space_id
        +page_number
    }
    
    class DoublewriteInfo {
        +fseg
        +page_info
        +space_id_stored
    }
    
    TrxSysPage --> Header: contains
    Header --> RsegSlot: contains many
    Header --> DoublewriteInfo: contains
```

The Transaction System Page contains:

1. **Transaction ID** - The next transaction ID to be assigned
2. **Rollback Segment Array** - Pointers to rollback segment pages
3. **Binary Log Information** - MySQL binary log position information
4. **Doublewrite Buffer Information** - Metadata for the doublewrite buffer
   
The doublewrite buffer is a special area where InnoDB writes pages twice to prevent corruption from partial page writes during crashes.

### Page Layout

The Transaction System Page has the following structure:

```
+------------------+---------------------+
| FIL Header       | TRX_SYS Header      |
+------------------+---------------------+
| Rollback Segment | Empty Space         |
| Array            |                     |
+------------------+---------------------+
| Master Log Info  | Binary Log Info     |
+------------------+---------------------+
| Doublewrite Info | FIL Trailer         |
+------------------+---------------------+
```

Sources: [lib/innodb/page/trx_sys.rb:5-237]()

## Rollback Segments

Rollback segments contain undo logs that store the previous versions of modified records. These are used both for transaction rollback and for MVCC (providing consistent reads for transactions).

In `innodb_ruby`, rollback segments are handled by the `Innodb::Page::SysRsegHeader` class:

```mermaid
classDiagram
    class RsegHeader {
        +max_size
        +history_size
        +history_list
        +fseg
    }
    
    class UndoSegmentSlot {
        +page_number
    }
    
    class HistoryList {
        +base_node
        +first
        +last
        +len
    }
    
    RsegHeader --> UndoSegmentSlot: contains 1024
    RsegHeader --> HistoryList: contains
    
    class UndoPage {
        +undo_page_header
        +undo_segment_header
        +undo_log
    }
    
    UndoSegmentSlot -->|"points to"| UndoPage: references
```

Each rollback segment can track up to 1024 undo logs, organized as slots in an array. The history list maintains a list of undo logs with data needed for purge operations (cleanup of old versions).

The Rollback Segment Header page contains:
1. A header with segment metadata
2. An array of undo segment slots
3. A file segment pointer for space management

Sources: [lib/innodb/page/sys_rseg_header.rb:5-106]()

## Reading Transaction Logs with `innodb_ruby`

The `innodb_ruby` library provides tools to analyze transaction logs through the following classes:

| Class | Purpose |
|-------|---------|
| `Innodb::Log` | Parses the overall log file structure |
| `Innodb::LogBlock` | Handles individual 512-byte log blocks |
| `Innodb::LogRecord` | Decodes individual log records within blocks |
| `Innodb::Page::TrxSys` | Parses the transaction system page |
| `Innodb::Page::SysRsegHeader` | Reads rollback segment information |

To read a transaction log file with `innodb_ruby`, you would typically:

1. Create an instance of `Innodb::Log` with the path to a log file
2. Iterate through blocks using `each_block`
3. For each block, extract records and decode their contents

The library also provides the `innodb_log` command-line tool for analyzing transaction logs directly. For more details, see [innodb_log CLI](#3.2).

Sources: [lib/innodb/log.rb](), [lib/innodb/log_block.rb](), [lib/innodb/log_record.rb]()

## Transaction System in Action

To understand how the transaction system works together, consider the following flow of a typical database modification:

```mermaid
sequenceDiagram
    participant C as Client
    participant S as InnoDB Server
    participant BP as Buffer Pool
    participant RL as Redo Log
    participant UL as Undo Log
    participant DS as Disk Storage
    
    C->>S: BEGIN TRANSACTION
    C->>S: UPDATE row
    S->>UL: Write old row version
    S->>BP: Modify page in memory
    S->>RL: Write change record
    Note over RL: Ensures durability
    C->>S: COMMIT
    S->>RL: Write commit record
    S-->>DS: Eventually flush modified page
    Note over S,DS: Write-ahead logging
```

When a transaction modifies data:
1. The old versions are written to undo logs (for rollback capability)
2. Changes are made in the buffer pool
3. Change records are written to the redo log
4. On commit, a commit record is written to the redo log
5. Modified pages are eventually flushed to disk

This write-ahead logging ensures that even if the system crashes before data pages are written to disk, the changes can be recovered from the redo logs.

Sources: [lib/innodb/log.rb](), [lib/innodb/log_block.rb](), [lib/innodb/log_record.rb](), [lib/innodb/page/trx_sys.rb]()

## Conclusion

The transaction system is one of the most complex and important parts of InnoDB. It ensures that transactions are atomic and durable, providing the foundation for reliable database operations.

The `innodb_ruby` library's implementation provides valuable insights into how these structures are organized and can be a useful tool for database administrators and developers who need to work with InnoDB at a low level, especially for tasks like data recovery or performance analysis.

For more detailed information about specific components, refer to the related pages on [Log Structure](#5.1) and [Undo Logs](#5.2).

---

# Page: Log Structure

# Log Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/log.rb](lib/innodb/log.rb)
- [lib/innodb/log_block.rb](lib/innodb/log_block.rb)
- [lib/innodb/log_record.rb](lib/innodb/log_record.rb)
- [lib/innodb/util/buffer_cursor.rb](lib/innodb/util/buffer_cursor.rb)
- [spec/innodb/log_block_spec.rb](spec/innodb/log_block_spec.rb)
- [spec/innodb/log_group_spec.rb](spec/innodb/log_group_spec.rb)
- [spec/innodb/log_reader_spec.rb](spec/innodb/log_reader_spec.rb)
- [spec/innodb/log_record_spec.rb](spec/innodb/log_record_spec.rb)
- [spec/innodb/log_spec.rb](spec/innodb/log_spec.rb)
- [spec/innodb/util/buffer_cursor_spec.rb](spec/innodb/util/buffer_cursor_spec.rb)

</details>



This document describes the structure of InnoDB transaction logs as implemented in the innodb_ruby library. It covers the organization of log files, the internal structure of log blocks, log records, and how these components are parsed and processed by the library. For information about undo logs, which are a different part of the transaction system, see [Undo Logs](#5.2).

## Overview of InnoDB Transaction Logs

Transaction logs (also known as redo logs) are a critical component of InnoDB's durability guarantee. They record all changes made to data, allowing the database to recover from crashes by replaying uncommitted transactions that were in progress at the time of failure.

The innodb_ruby library provides classes for parsing and analyzing these log files through a hierarchical structure:

```mermaid
graph TD
    subgraph "Log File Organization"
        LG["LogGroup"] --> L1["Log #1"]
        LG --> L2["Log #2"]
        LG --> L3["Log #n"]
    end

    subgraph "Log Components"
        L1 --> LB["LogBlocks"]
        LB --> LR["LogRecords"]
    end

    subgraph "Processing Components"
        LG --> LReader["LogReader"]
        LReader --> LR
        LR --> Payload["Record Payload"]
    end
```

Sources: [lib/innodb/log.rb:1-156](), [lib/innodb/log_block.rb:1-130](), [lib/innodb/log_record.rb:1-367]()

## Log File Organization

### Log Groups

InnoDB organizes transaction logs in groups, where each group consists of multiple log files. The `Innodb::LogGroup` class manages these log files collectively, providing a unified view of the entire log space.

```mermaid
classDiagram
    class LogGroup {
        +logs
        +log_size
        +size
        +capacity
        +each_log()
        +each_block()
        +reader()
        +record()
    }
    
    class Log {
        +size
        +capacity
        +blocks
        +header
        +checkpoint
        +block(block_index)
        +each_block()
    }
    
    LogGroup "1" --> "n" Log : contains
```

Sources: [lib/innodb/log.rb:1-156](), [spec/innodb/log_group_spec.rb:1-83]()

### Log File Structure

Each log file has a structured header section followed by data blocks. The header section consists of:

1. **Log File Header**: Contains metadata about the log file
2. **Checkpoint Information**: Two checkpoint blocks with redundant information
3. **Empty Space**: Reserved for future use

```mermaid
graph TD
    subgraph "Log File Structure"
        direction LR
        Header["Log File Header\n(Block 0)"] --> CP1["Checkpoint 1\n(Block 1)"]
        CP1 --> Empty["Empty\n(Block 2)"]
        Empty --> CP2["Checkpoint 2\n(Block 3)"]
        CP2 --> LB1["Log Block 0"]
        LB1 --> LB2["Log Block 1"]
        LB2 --> LBN["..."]
    end
```

The log header structure is defined in the `LOG_HEADER_BLOCK_MAP` constant which maps the specific blocks of the header section:

```
LOG_FILE_HEADER: Block 0
LOG_CHECKPOINT_1: Block 1
EMPTY: Block 2
LOG_CHECKPOINT_2: Block 3
```

Sources: [lib/innodb/log.rb:40-52]()

### Checkpoint Information

Checkpoints are crucial for database recovery. InnoDB stores two copies of checkpoint information for redundancy. Each checkpoint contains:

- Checkpoint number
- LSN (Log Sequence Number)
- LSN offset within the log file
- Buffer size
- Other recovery-related data

This information is parsed in the `read_checkpoint` method:

```ruby
Checkpoint.new(
  number: cursor.read_uint64,
  lsn: cursor.read_uint64,
  lsn_offset: cursor.read_uint32,
  buffer_size: cursor.read_uint32,
  archived_lsn: cursor.read_uint64,
  # Additional fields...
)
```

Sources: [lib/innodb/log.rb:14-26](), [lib/innodb/log.rb:100-125]()

## Log Blocks

### Block Structure

Log blocks are the fundamental storage units within log files. Each block is a fixed size of 512 bytes, divided into three sections:

```mermaid
graph LR
    subgraph "Log Block (512 bytes)"
        direction LR
        Header["Header\n(12 bytes)"] --> Data["Data\n(496 bytes)"] 
        Data --> Trailer["Trailer\n(4 bytes)"]
    end
```

This structure is defined by constants in the `LogBlock` class:

```
BLOCK_SIZE = 512
HEADER_SIZE = 12  # 4 + 2 + 2 + 4
DATA_SIZE = 496   # 512 - 12 - 4
TRAILER_SIZE = 4
```

Sources: [lib/innodb/log_block.rb:24-43]()

### Block Header and Trailer

The header of each log block contains critical metadata:

```mermaid
classDiagram
    class LogBlockHeader {
        +flush: boolean
        +block_number: uint32
        +data_length: uint16
        +first_rec_group: uint16
        +checkpoint_no: uint32
    }
    
    class LogBlockTrailer {
        +checksum: uint32
    }
```

- **flush**: A flag indicating if the block has been flushed to disk
- **block_number**: The sequence number of the block within the log
- **data_length**: The amount of data used in the block
- **first_rec_group**: Offset to the first record group in the block
- **checkpoint_no**: The checkpoint number associated with this block

The trailer contains a checksum to verify the block's integrity.

Sources: [lib/innodb/log_block.rb:10-22](), [lib/innodb/log_block.rb:62-72](), [lib/innodb/log_block.rb:92-96]()

### Block Data Access

The `LogBlock` class provides methods to access the data within a block:

- `data(offset)`: Returns a slice of the data area starting at the given offset
- `calculate_checksum()`: Calculates the block checksum to verify integrity
- `corrupt?`: Checks if the block is corrupted by comparing stored and calculated checksums

Sources: [lib/innodb/log_block.rb:80-116]()

## Log Records

### Record Structure

Log records within blocks represent actual database operations. Each record consists of:

```mermaid
classDiagram
    class LogRecord {
        +lsn: [start, end]
        +size: int
        +preamble: Preamble
        +payload: Object
        +read(cursor)
        +dump()
    }
    
    class Preamble {
        +type: Symbol
        +single_record: boolean
        +space: int
        +page_number: int
    }
    
    LogRecord --> Preamble : contains
```

Sources: [lib/innodb/log_record.rb:6-12](), [lib/innodb/log_record.rb:94-99]()

### Record Types

The log record type determines what operation was performed and how to interpret the payload. The `RECORD_TYPES` constant defines over 50 types of log records, including:

| Type Code | Symbol | Description |
|-----------|--------|-------------|
| 1 | MLOG_1BYTE | 1-byte value change |
| 2 | MLOG_2BYTE | 2-byte value change |
| 9 | REC_INSERT | Record insertion |
| 14 | REC_DELETE | Record deletion |
| 19 | PAGE_CREATE | Page creation |
| 29 | INIT_FILE_PAGE | File page initialization |
| 38 | COMP_REC_INSERT | Compressed record insertion |
| 51 | ZIP_PAGE_COMPRESS | Page compression |

Sources: [lib/innodb/log_record.rb:39-86]()

### Record Parsing

The `read_preamble` method extracts the record type and metadata:

```ruby
type_and_flag = cursor.read_uint8
type = type_and_flag & RECORD_TYPE_MASK
single_record = (type_and_flag & SINGLE_RECORD_MASK).positive?
```

The `read_payload` method then interprets the record data based on its type. Different record types have different payload structures. For example:

- For `MLOG_1BYTE`, `MLOG_2BYTE`, `MLOG_4BYTE`: Page offset and value
- For `REC_INSERT`: Record insertion data
- For `FILE_CREATE`: File name and length

Sources: [lib/innodb/log_record.rb:111-127](), [lib/innodb/log_record.rb:228-364]()

## Reading and Navigating Logs

### Log Group Reader

The `LogGroup` class provides a `reader` method that returns a `LogReader` instance. This reader allows sequential access to log records across multiple log files.

```mermaid
sequenceDiagram
    participant Client
    participant LogGroup
    participant LogReader
    participant LogRecord
    
    Client->>LogGroup: reader()
    LogGroup->>LogReader: create
    Client->>LogReader: seek(lsn)
    Client->>LogReader: record()
    LogReader->>LogRecord: read(cursor)
    LogRecord-->>LogReader: record
    LogReader-->>Client: record
```

Sources: [spec/innodb/log_reader_spec.rb:1-44](), [spec/innodb/log_group_spec.rb:71-81]()

### Buffer Cursor

The `BufferCursor` class is used for reading data from binary buffers with precise control over position and direction. It provides methods for:

- Seeking to specific positions
- Reading various data types (uint8, uint16, uint32, etc.)
- Reading compressed integers (InnoDB uses special compression formats)
- Naming fields for debugging purposes

```mermaid
classDiagram
    class BufferCursor {
        +position(): int
        +seek(position): BufferCursor
        +adjust(relative_position): BufferCursor
        +read_bytes(length): String
        +read_uint8(): int
        +read_uint16(): int
        +read_uint32(): int
        +read_uint64(): int
        +read_ic_uint32(): int
        +read_ic_uint64(): int
    }
```

The cursor is particularly important for reading InnoDB's compressed integers, which are used extensively in log records:

- `read_ic_uint32`: Reads InnoDB-compressed 32-bit integers (1-5 bytes)
- `read_ic_uint64`: Reads InnoDB-compressed 64-bit integers (5-9 bytes)
- `read_imc_uint64`: Reads InnoDB "much compressed" 64-bit integers (1-11 bytes)

Sources: [lib/innodb/util/buffer_cursor.rb:1-409](), [lib/innodb/util/buffer_cursor.rb:333-399]()

## Command-Line Log Analysis

The `innodb_log` command-line tool leverages these classes to analyze InnoDB log files. It can:

- Display log summary information
- Show log record details
- Dump individual log records

```mermaid
graph TD
    CLI["innodb_log CLI"] --> Summary["log_summary command"]
    CLI --> RecSummary["log_record_summary command"] 
    CLI --> Dump["record_dump command"]
    
    Summary --> LogGroup["LogGroup"]
    RecSummary --> LogGroup
    Dump --> LogGroup
    
    LogGroup --> Log["Log"]
    Log --> LogBlock["LogBlock"]
    LogGroup --> LogReader["LogReader"]
    LogReader --> LogRecord["LogRecord"]
```

Sources: [spec/innodb/log_group_spec.rb:1-83](), [spec/innodb/log_spec.rb:1-97]()

## Example Log Record Flow

To illustrate the complete process of reading a log record:

```mermaid
flowchart TD
    start["Start log record read"] --> openGroup["Open LogGroup with log files"]
    openGroup --> createReader["Create LogReader"]
    createReader --> seekLSN["Seek to LSN position"]
    seekLSN --> readRecord["Read LogRecord"]
    readRecord --> readPreamble["Read record preamble"]
    readPreamble --> identifyType["Identify record type"]
    identifyType --> readPayload["Read type-specific payload"]
    readPayload --> processRecord["Process record based on type"]
    processRecord --> end["End"]
```

Sources: [lib/innodb/log_record.rb:94-99](), [spec/innodb/log_record_spec.rb:1-86]()

## Summary

The InnoDB log structure in innodb_ruby consists of:

1. **Log Groups**: Collections of log files treated as a circular buffer
2. **Log Files**: Individual files with headers and data blocks
3. **Log Blocks**: Fixed-size (512 byte) containers with headers, data, and trailers
4. **Log Records**: Variable-sized records representing database operations

This architecture allows for efficient, durable transaction logging while enabling recovery after system crashes.

---

# Page: Undo Logs

# Undo Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/innodb/page/sys.rb](lib/innodb/page/sys.rb)
- [lib/innodb/page/undo_log.rb](lib/innodb/page/undo_log.rb)
- [lib/innodb/system.rb](lib/innodb/system.rb)
- [lib/innodb/undo_record.rb](lib/innodb/undo_record.rb)
- [spec/innodb/system_spec.rb](spec/innodb/system_spec.rb)

</details>



Undo logs are a critical component of InnoDB's transaction system that enable rollback operations and Multi-Version Concurrency Control (MVCC). This document explains how the innodb_ruby library represents and interacts with InnoDB undo logs. For information about transaction logs in general, see [Log Structure](#5.1).

## Undo Log Overview

Undo logs store the original values of modified records so that transactions can be rolled back if needed. They also enable consistent reads by allowing InnoDB to reconstruct earlier versions of records. The innodb_ruby library provides classes to parse and navigate these undo log structures.

```mermaid
flowchart TD
    subgraph "Transaction System"
        System["Innodb::System"] --> Space["Innodb::Space"]
        Space --> UndoLogPage["Innodb::Page::UndoLog"]
        UndoLogPage --> UndoRecord["Innodb::UndoRecord"]
    end
    
    subgraph "Rollback Operations"
        UndoRecord --> PrevRecord["Previous Record"]
        UndoRecord --> RowData["Record Data"]
    end
    
    UndoRecord -- "prev_by_history()" --> OlderVersion["Older Version"]
```

Sources: [lib/innodb/page/undo_log.rb:1-110](), [lib/innodb/undo_record.rb:1-316](), [lib/innodb/system.rb:1-188]()

## Undo Log Page Structure

Undo logs are stored in pages of type `UNDO_LOG`. Each undo log page contains header information and a series of undo records.

```mermaid
classDiagram
    class "UndoLogPage" {
        +fil_header
        +undo_page_header
        +undo_segment_header
        +undo_records
        +fil_trailer
    }
    
    class "UndoPageHeader" {
        +type: :insert|:update
        +latest_log_record_offset
        +free_offset
        +page_list_node
    }
    
    class "UndoSegmentHeader" {
        +state: :active|:cached|:to_free|:to_purge|:prepared
        +last_log_offset
        +fseg
        +page_list
    }
    
    class "UndoRecord" {
        +header
        +undo_no
        +table_id
        +info_bits
        +trx_id
        +roll_ptr
        +data
    }
    
    "UndoLogPage" -- "UndoPageHeader" : contains
    "UndoLogPage" -- "UndoSegmentHeader" : contains
    "UndoLogPage" -- "UndoRecord" : contains multiple
```

Sources: [lib/innodb/page/undo_log.rb:8-42]()

### Undo Page and Segment Headers

The undo log page contains two header structures:

1. **Undo Page Header**: Provides information about the page itself
2. **Undo Segment Header**: Contains information about the undo segment

These headers are defined as Ruby structs in the `Page::UndoLog` class:

| Header | Fields | Description |
|--------|--------|-------------|
| PageHeader | type | Either `:insert` or `:update` |
| | latest_log_record_offset | Offset to the most recent log record |
| | free_offset | Offset where free space begins |
| | page_list_node | Links to previous and next pages in the list |
| SegmentHeader | state | State of the segment (`:active`, `:cached`, etc.) |
| | last_log_offset | Offset to the last log record |
| | fseg | File segment information |
| | page_list | List of pages in this undo segment |

Sources: [lib/innodb/page/undo_log.rb:8-23](), [lib/innodb/page/undo_log.rb:44-55]()

## Undo Records

Undo records are the core of the undo log system. Each record stores information needed to undo a modification to a database record.

```mermaid
classDiagram
    class "UndoRecord" {
        +header: Header
        +undo_no: uint64
        +table_id: uint64
        +info_bits: uint8
        +trx_id: uint64
        +roll_ptr: RollPointer
        +key: Field[]
        +row: Field[]
    }
    
    class "Header" {
        +prev: uint16
        +next: uint16
        +type: :insert|:update_existing|:update_deleted|:delete
        +extern_flag: boolean
        +info: HeaderInfo
    }
    
    class "HeaderInfo" {
        +order_may_change: boolean
        +size_may_change: boolean
    }
    
    class "Field" {
        +name: string
        +type: string
        +value: any
    }
    
    "UndoRecord" -- "Header" : has
    "Header" -- "HeaderInfo" : has
    "UndoRecord" -- "Field" : contains
```

Sources: [lib/innodb/undo_record.rb:10-45]()

### Undo Record Types

Undo records have different types based on the operation they need to undo:

| Type | Value | Description |
|------|-------|-------------|
| `:insert` | 11 | Undo an insert operation |
| `:update_existing` | 12 | Undo an update to an existing record |
| `:update_deleted` | 13 | Undo an update to a deleted record |
| `:delete` | 14 | Undo a delete operation |

Sources: [lib/innodb/undo_record.rb:93-98]()

### Undo Record Layout

The undo record has a specific memory layout:

1. **Header** (starts 2 bytes before the record position)
   - Previous record offset (2 bytes)
   - Next record offset (2 bytes)
   - Type and flags (1 byte)

2. **Record data** (varies by type)
   - Undo number
   - Table ID
   - Info bits (for update/delete)
   - Transaction ID (for update/delete)
   - Roll pointer (for update/delete)
   - Field data

Sources: [lib/innodb/undo_record.rb:69-77](), [lib/innodb/undo_record.rb:154-221]()

## Accessing and Navigating Undo Records

The library provides several methods to navigate the undo log chain:

### Record Traversal Within a Page

```mermaid
flowchart LR
    subgraph "UndoLogPage"
        direction LR
        Record1["Undo Record"] -- "next()" --> Record2["Undo Record"]
        Record2 -- "next()" --> Record3["Undo Record"]
        Record3 -- "prev()" --> Record2
        Record2 -- "prev()" --> Record1
    end
```

The `prev()` and `next()` methods allow traversal between records within the same page, following the linked list structure defined by the header pointers.

Sources: [lib/innodb/undo_record.rb:139-152]()

### Record Version History Traversal

```mermaid
flowchart TD
    subgraph "Transaction Timeline"
        direction TB
        CurrentVersion["Current Record"] -- "prev_by_history()" --> PreviousVersion["Previous Version"]
        PreviousVersion -- "prev_by_history()" --> OlderVersion["Older Version"]
    end
```

The `prev_by_history()` method follows the roll pointer to find earlier versions of a record, potentially across different undo log pages.

Sources: [lib/innodb/undo_record.rb:253-272]()

## Reading Undo Record Data

Undo records store both the key fields (identifying the record) and the non-key fields (the data that changed). The library provides methods to access this data and interpret it using the record format from the index page.

```ruby
# Key fields access example
undo_record.key          # Returns array of field structures
undo_record.key_string   # Returns formatted string of key fields

# Row fields access example
undo_record.row          # Returns array of field structures  
undo_record.row_string   # Returns formatted string of row fields
```

Sources: [lib/innodb/undo_record.rb:187-217](), [lib/innodb/undo_record.rb:232-246]()

## Debugging Undo Records

The `UndoRecord` class provides a `dump` method that outputs a human-readable representation of the record for debugging purposes:

```
Undo record at offset [offset]

Header:
  Previous record offset    : [prev]
  Next record offset        : [next]
  Type                      : [type]

System fields:
  Transaction ID: [trx_id]
  Roll Pointer:
    Undo Log: page [page], offset [offset]
    Rollback Segment ID: [rseg_id]

Key fields:
  [field_name]: [value]
  ...

Non-key fields:
  [field_name]: [value]
  ...
```

Sources: [lib/innodb/undo_record.rb:274-313]()

## System Integration

Undo logs are part of InnoDB's transaction system and are accessed through the `Innodb::System` class, which provides methods to navigate the database structures.

The `Innodb::History` class (referenced in [lib/innodb/system.rb:183-185]()) likely provides higher-level methods to work with the transaction history using undo logs, though its implementation is not shown in the provided files.

Sources: [lib/innodb/system.rb:183-185]()

---

# Page: Development and Usage

# Development and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rspec.yml](.github/workflows/rspec.yml)
- [.github/workflows/rubocop.yml](.github/workflows/rubocop.yml)
- [examples/describer/.rubocop.yml](examples/describer/.rubocop.yml)
- [examples/describer/employees_db.rb](examples/describer/employees_db.rb)
- [examples/describer/hello_world.rb](examples/describer/hello_world.rb)
- [examples/describer/simple_describer.rb](examples/describer/simple_describer.rb)
- [spec/data/hello_world.ibd](spec/data/hello_world.ibd)

</details>



This page provides detailed information for developers who want to use the innodb_ruby library in their own projects or contribute to its development. It covers usage patterns, how to create record describers, development workflows, and contribution guidelines. For specific information about command-line tools, see [Command-Line Tools](#3).

## Installation and Basic Usage

To use innodb_ruby in your project, you need to add it to your Gemfile or install it manually:

```ruby
# In your Gemfile
gem 'innodb_ruby'

# Or install manually
gem install innodb_ruby
```

After installation, you can use the library to analyze InnoDB files in your Ruby code:

```ruby
require 'innodb'

# Open an InnoDB tablespace file
space = Innodb::Space.new("path/to/your/table.ibd")

# Access pages
page = space.page(0)

# Analyze indexes
index = space.index(3) # Primary index is usually index 3
```

The main workflow for using innodb_ruby involves:

```mermaid
flowchart TD
    A["Require innodb_ruby"] --> B["Open Space/LogGroup"]
    B --> C["Access Pages/Logs"]
    C --> D["Read/Parse Data"]
    D --> E["Access Records"]
    
    subgraph "Optional"
        F["Create Custom Record Describers"]
        F --> E
    end
```

Sources: `examples/describer/hello_world.rb`, `examples/describer/simple_describer.rb`

## Creating Record Describers

Record describers are classes that tell innodb_ruby how to interpret the data in InnoDB tables. They define the structure of keys and rows in your database schema.

### Basic Record Describer Structure

A record describer is a Ruby class that inherits from `Innodb::RecordDescriber`. It specifies:
- Index type (clustered or secondary)
- Key fields (columns in the index)
- Row fields (additional stored columns)

Here's a simple example:

```ruby
class SimpleDescriber < Innodb::RecordDescriber
  type :clustered
  key "i", :INT, :NOT_NULL
  row "s", "VARCHAR(100)", :NOT_NULL
end
```

The relationship between MySQL tables, InnoDB structures, and record describers is illustrated below:

```mermaid
flowchart TD
    A["MySQL Table"] --> B["InnoDB Storage Files"]
    B --> C["Pages"]
    C --> D["Records"]
    
    E["Record Describer"] --> |"Interprets"| D
    
    subgraph "Record Describer Components"
        F["type declaration"] 
        G["key fields"]
        H["row fields"]
    end
    
    E --- F
    E --- G
    E --- H
```

### Record Describer Example

For a table with the following schema:

```sql
CREATE TABLE hello_world (
  id          INT             NOT NULL,
  message     VARCHAR(100)    NOT NULL,
  author      VARCHAR(100)    NOT NULL,
  PRIMARY KEY (id),
  KEY message (message)
);
```

You would create two record describers:

```ruby
class HelloWorld_PRIMARY < Innodb::RecordDescriber
  type :clustered
  key "id",             :INT, :NOT_NULL
  row "message",        "VARCHAR(100)", :NOT_NULL
  row "author",         "VARCHAR(100)", :NOT_NULL
end

class HelloWorld_message < Innodb::RecordDescriber
  type :secondary
  key "message",        "VARCHAR(100)", :NOT_NULL
  row "id",             :INT, :NOT_NULL
end
```

The naming convention for record describers is `TableName_IndexName`.

### Field Types and Modifiers

Record describers support various field types and modifiers:

| Type | Description | Example Usage |
|------|-------------|--------------|
| INT | Integer | `:INT, :NOT_NULL` |
| CHAR | Fixed-length character | `"CHAR(4)", :NOT_NULL` |
| VARCHAR | Variable-length character | `"VARCHAR(100)", :NOT_NULL` |
| MEDIUMINT | Medium-sized integer | `:MEDIUMINT, :NOT_NULL` |
| TINYINT | 1-byte integer | `:TINYINT, :UNSIGNED, :NOT_NULL` |

See the Employees example for a comprehensive demonstration of complex schemas.

Sources: `examples/describer/hello_world.rb`, `examples/describer/simple_describer.rb`, `examples/describer/employees_db.rb`

## Development Workflow

If you want to contribute to innodb_ruby or develop your own features, this section covers the development workflow.

### Setting Up Development Environment

1. Clone the repository
2. Install dependencies with `bundle install`
3. Run tests with `bundle exec rspec`
4. Check code style with `bundle exec rubocop`

### Testing Framework

The project uses RSpec for testing. Tests can be found in the `spec` directory and are automatically run via GitHub Actions when changes are pushed.

```mermaid
flowchart LR
    A["Code Changes"] --> B["Local Tests"]
    B --> C["Push to GitHub"]
    C --> D["GitHub Actions"]
    D --> E["RSpec Tests"]
    D --> F["Rubocop Style Check"]
    
    E --> |"Pass/Fail"| G["Build Status"]
    F --> |"Pass/Fail"| G
```

### Continuous Integration

The project has CI set up through GitHub Actions, which runs:

1. RSpec tests on multiple Ruby versions (3.0-3.3)
2. Rubocop style checks on multiple Ruby versions (3.0-3.3)

The workflow configurations define what happens when code is pushed or pull requests are made.

Sources: `.github/workflows/rspec.yml`, `.github/workflows/rubocop.yml`

## Contributing Guidelines

If you'd like to contribute to innodb_ruby, here are some guidelines:

### Code Style

The project follows Ruby community style guidelines, enforced by Rubocop. Some exceptions are defined in `.rubocop.yml` files.

Notable style guidelines:
- Use double quotes for strings
- Use frozen_string_literal comment
- Some special naming conventions are allowed for record describers (see `.rubocop.yml` in the examples directory)

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass
6. Submit a pull request

### Documentation

When contributing new features or changes, consider:
- Updating docstrings in the code
- Adding examples to show usage
- Updating wiki pages if necessary

Sources: `.github/workflows/rubocop.yml`, `examples/describer/.rubocop.yml`

## Advanced Usage

### Working with Complex Schemas

For complex database schemas with multiple related tables (like the Employees example), you'll need to create multiple record describers for:
- Each table's primary key
- Each secondary index

The `examples/describer/employees_db.rb` file demonstrates this approach with a complete set of related tables.

### Using Record Describers with CLI Tools

Record describers can be used with the CLI tools by specifying them when examining tables:

```bash
# Using innodb_space with a record describer
innodb_space -f table.ibd -r MyTableDescriber index records
```

This allows for more meaningful interpretation of the data than raw parsing.

Sources: `examples/describer/employees_db.rb`

## Troubleshooting

### Common Issues

1. **Incorrect record parsing**: Usually caused by mismatched record describers. Ensure your record describer matches the exact table schema.

2. **Ruby version compatibility**: The library is tested on Ruby 3.0-3.3. If you encounter issues, check your Ruby version.

3. **InnoDB version differences**: Different MySQL/InnoDB versions may have subtle differences in file formats. Be aware of the InnoDB version your files were created with.

### Debugging Tips

- Use the `-d` or `--debug` flag with CLI tools for verbose output
- Examine page dumps to verify file structures
- Compare record describers with actual `SHOW CREATE TABLE` output

---

# Page: Using Record Describers

# Using Record Describers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/describer/.rubocop.yml](examples/describer/.rubocop.yml)
- [examples/describer/employees_db.rb](examples/describer/employees_db.rb)
- [examples/describer/hello_world.rb](examples/describer/hello_world.rb)
- [examples/describer/simple_describer.rb](examples/describer/simple_describer.rb)
- [lib/innodb/undo_log.rb](lib/innodb/undo_log.rb)
- [spec/data/hello_world.ibd](spec/data/hello_world.ibd)
- [spec/data/t_record_describer.ibd](spec/data/t_record_describer.ibd)
- [spec/innodb/record_describer_spec.rb](spec/innodb/record_describer_spec.rb)

</details>



## Purpose and Scope

This document explains how to create and use Record Describers in innodb_ruby to parse and interpret InnoDB records. Record Describers provide a mapping between raw InnoDB data structures and meaningful field values, enabling the extraction of structured data from InnoDB tablespace files. For information about the general Record system, see [Indexes and Records](#4.2).

Sources: [examples/describer/hello_world.rb:1-27](), [spec/innodb/record_describer_spec.rb:1-164]()

## Introduction to Record Describers

Record Describers are an essential component of innodb_ruby that allows users to define the structure of records in InnoDB tables. By describing the schema of a table, Record Describers enable the library to properly interpret and extract data from InnoDB storage files without requiring access to the MySQL data dictionary.

```mermaid
graph TD
    subgraph "InnoDB Binary Data Flow"
        TablespaceFile["InnoDB .ibd File"]
        Pages["InnoDB Pages"]
        RawRecords["Raw Binary Records"]
        StructuredData["Structured Data"]
    end
    
    subgraph "innodb_ruby Components"
        Space["Innodb::Space"]
        Index["Innodb::Index"]
        RecordDescriber["Innodb::RecordDescriber"]
        Record["Innodb::Record"]
        Field["Field System"]
        DataType["Data Type System"]
    end

    TablespaceFile --> Space
    Space --> Pages
    Pages --> Index
    Index --> RawRecords
    RawRecords --> Record
    Record --> Field
    Field --> DataType
    
    RecordDescriber --> Record
    RecordDescriber --> Field
    RecordDescriber --> DataType
    
    Record --> StructuredData
```

Sources: [spec/innodb/record_describer_spec.rb:5-24](), [examples/describer/hello_world.rb:16-27]()

## Creating a Record Describer

A Record Describer is defined by subclassing `Innodb::RecordDescriber` and then specifying the table's structure using three main components:

1. The index type (clustered or secondary)
2. Key fields (columns that form the index)
3. Row fields (non-key columns)

### Basic Structure

```ruby
class MyTablePrimary < Innodb::RecordDescriber
  type :clustered  # or :secondary for secondary indexes
  key "id", :INT, :NOT_NULL
  row "name", "VARCHAR(50)", :NOT_NULL
  row "description", :TEXT
end
```

Sources: [examples/describer/hello_world.rb:16-21](), [examples/describer/simple_describer.rb:3-7]()

### Index Types

Record Describers support two types of indexes:

1. **Clustered Indexes** (`type :clustered`): The primary index of an InnoDB table, containing all table data.
2. **Secondary Indexes** (`type :secondary`): Additional indexes that provide alternative access paths to the data.

```mermaid
classDiagram
    class "Innodb::RecordDescriber" {
        +type(index_type)
        +key(name, *type_modifiers)
        +row(name, *type_modifiers)
    }
    
    class "ClusteredIndexDescriber" {
        +type: clustered
        +key fields
        +row fields
    }
    
    class "SecondaryIndexDescriber" {
        +type: secondary
        +key fields
        +row fields
    }
    
    "Innodb::RecordDescriber" <|-- "ClusteredIndexDescriber"
    "Innodb::RecordDescriber" <|-- "SecondaryIndexDescriber"
```

Sources: [spec/innodb/record_describer_spec.rb:5-24](), [examples/describer/hello_world.rb:16-27]()

## Field Definitions

Fields in Record Describers are defined using the `key` and `row` methods:

### Key Fields

Key fields define the index columns:

```ruby
key "column_name", :DATA_TYPE, [:MODIFIER1, :MODIFIER2, ...]
```

For clustered indexes, this represents the primary key. For secondary indexes, this represents the indexed columns.

### Row Fields

Row fields define non-key columns that are stored with the record:

```ruby
row "column_name", :DATA_TYPE, [:MODIFIER1, :MODIFIER2, ...]
```

For clustered indexes, these are all non-primary key columns. For secondary indexes, these typically include primary key columns (if not already part of the key).

### Supported Data Types and Modifiers

The following data types and modifiers are supported:

| Data Type     | Description                           |
|---------------|---------------------------------------|
| `:INT`        | Integer (4 bytes)                     |
| `:BIGINT`     | Large integer (8 bytes)               |
| `:MEDIUMINT`  | Medium-sized integer (3 bytes)        |
| `:TINYINT`    | Small integer (1 byte)                |
| `"VARCHAR(n)"` | Variable-length character string      |
| `"CHAR(n)"`    | Fixed-length character string         |
| `:TEXT`       | Text blob                             |
| `:BLOB`       | Binary blob                           |
| `:DATE`       | Date value                            |
| `:DATETIME`   | Date and time value                   |

Common modifiers include:

| Modifier      | Description                           |
|---------------|---------------------------------------|
| `:NOT_NULL`   | Field cannot contain NULL values      |
| `:UNSIGNED`   | Numeric field is unsigned             |
| `:BINARY`     | String comparison is binary (case-sensitive) |

Sources: [spec/innodb/record_describer_spec.rb:5-24](), [examples/describer/employees_db.rb:15-155]()

## Example Record Describers

### Simple Table Example

For a simple "hello_world" table:

```sql
CREATE TABLE hello_world (
  id          INT             NOT NULL,
  message     VARCHAR(100)    NOT NULL,
  author      VARCHAR(100)    NOT NULL,
  PRIMARY KEY (id),
  KEY message (message)
);
```

You would create two Record Describers:

```ruby
# For the clustered (primary) index
class HelloWorld_PRIMARY < Innodb::RecordDescriber
  type :clustered
  key "id",             :INT, :NOT_NULL
  row "message",        "VARCHAR(100)", :NOT_NULL
  row "author",         "VARCHAR(100)", :NOT_NULL
end

# For the secondary index on 'message'
class HelloWorld_message < Innodb::RecordDescriber
  type :secondary
  key "message",        "VARCHAR(100)", :NOT_NULL
  row "id",             :INT, :NOT_NULL
end
```

Sources: [examples/describer/hello_world.rb:5-27]()

### Complex Schema Example

For more complex tables like those in the employees database, Record Describers can represent multiple indexes and complex relationships:

```ruby
# Employees table - primary key
class Employees_employees_PRIMARY < Innodb::RecordDescriber
  type :clustered
  key "emp_no",         :INT, :NOT_NULL
  row "birth_date",     :MEDIUMINT, :NOT_NULL
  row "first_name",     "VARCHAR(14)", :NOT_NULL
  row "last_name",      "VARCHAR(16)", :NOT_NULL
  row "gender",         :TINYINT, :UNSIGNED, :NOT_NULL
  row "hire_date",      :MEDIUMINT, :NOT_NULL
end

# Department table - primary key
class Employees_departments_PRIMARY < Innodb::RecordDescriber
  type :clustered
  key "dept_no",        "CHAR(4)", :NOT_NULL
  row "dept_name",      "VARCHAR(40)", :NOT_NULL
end

# Department table - secondary index
class Employees_departments_dept_name < Innodb::RecordDescriber
  type :secondary
  key "dept_name",      "VARCHAR(40)", :NOT_NULL
  row "dept_no",        "CHAR(4)", :NOT_NULL
end
```

Sources: [examples/describer/employees_db.rb:5-42]()

## Using Record Describers with innodb_ruby

Once you have defined your Record Describers, you can use them with the innodb_ruby tools to extract data from InnoDB tablespace files.

### Associating a Record Describer with a Space

To use a Record Describer, you need to associate it with an InnoDB tablespace:

```ruby
# Create a space object
space = Innodb::Space.new("path/to/table.ibd")

# Associate a Record Describer with the space
space.record_describer = MyTablePrimary.new

# Now you can access records with proper field interpretation
index = space.index(3)  # Get the index with ID 3 (usually the primary index)
index.each_record do |record|
  puts "ID: #{record.fields['id']}, Name: #{record.fields['name']}"
end
```

Sources: [spec/innodb/record_describer_spec.rb:28-44]()

### Record Describer Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Space as "Innodb::Space"
    participant Index as "Innodb::Index"
    participant RD as "RecordDescriber"
    participant Record as "Innodb::Record"
    participant Field as "Field System"
    
    User->>Space: new("table.ibd")
    User->>RD: new()
    User->>Space: record_describer = RD
    User->>Space: index(3)
    Space->>Index: create
    User->>Index: each_record
    loop For each physical record
        Index->>Record: parse raw record
        Record->>RD: interpret schema
        RD->>Field: define field types
        Field->>Record: extract typed values
        Record-->>User: return structured record
    end
```

Sources: [spec/innodb/record_describer_spec.rb:40-44](), [spec/innodb/record_describer_spec.rb:70-85]()

## Accessing Record Data

Once a record is parsed using a Record Describer, you can access its data in several ways:

### Key and Row Fields

Records distinguish between key and row fields:

```ruby
# Iterate through key fields
record.key.each do |field|
  puts "#{field[:name]}: #{field[:value]}"
end

# Iterate through row fields
record.row.each do |field|
  puts "#{field[:name]}: #{field[:value]}"
end
```

### Direct Field Access

You can also access fields directly by name:

```ruby
# Access a field by name
id_value = record.fields["id"]
```

Sources: [spec/innodb/record_describer_spec.rb:70-85](), [spec/innodb/record_describer_spec.rb:119-121]()

## Best Practices for Record Describers

### Naming Conventions

It's helpful to follow a consistent naming convention for your Record Describers to distinguish between different tables and indexes:

```ruby
# [Database]_[Table]_[IndexName]
class MyDatabase_customers_PRIMARY < Innodb::RecordDescriber
  # ...
end

class MyDatabase_customers_email_idx < Innodb::RecordDescriber
  # ...
end
```

Sources: [examples/describer/employees_db.rb:15-155]()

### Match MySQL Schema Exactly

Ensure your Record Describer accurately reflects the MySQL schema, including:

1. Correct data types and sizes
2. NOT NULL constraints where applicable
3. Proper order of columns in keys and rows

### Secondary Index Describers

For secondary indexes, remember to include the primary key columns in the `row` section if they're not already part of the key:

```ruby
# For a table with PRIMARY KEY(id) and INDEX(name)
class MyTable_name_idx < Innodb::RecordDescriber
  type :secondary
  key "name", "VARCHAR(50)", :NOT_NULL
  row "id", :INT, :NOT_NULL  # Include primary key in row
end
```

Sources: [examples/describer/hello_world.rb:22-27](), [examples/describer/employees_db.rb:37-42]()

## Handling Special Data Types

### External (BLOB/TEXT) Fields

For BLOB and TEXT fields, InnoDB may store the data externally. Record Describers handle this automatically, providing access to the externally stored data:

```ruby
# For a record with a BLOB field
if record.row.last[:extern]
  extern = record.row.last[:extern]
  puts "External data at space #{extern[:space_id]}, page #{extern[:page_number]}, offset #{extern[:offset]}"
end
```

Sources: [spec/innodb/record_describer_spec.rb:87-93]()

### Date and Time Fields

Date and time fields are stored as integers in InnoDB. The Record Describer system converts them to appropriate representations:

```ruby
# For a table with date fields
class MyTable_PRIMARY < Innodb::RecordDescriber
  type :clustered
  key "id", :INT, :NOT_NULL
  row "created_at", :DATETIME, :NOT_NULL
  row "date_only", :DATE, :NOT_NULL
end
```

Sources: [examples/describer/employees_db.rb:15-23]()

## Troubleshooting Record Describers

### Common Issues

1. **Field Types Don't Match**: If your Record Describer's field types don't match the actual table schema, you may get unexpected or incorrect values.

2. **Missing NOT_NULL Modifiers**: Ensure you specify `:NOT_NULL` for fields that don't allow NULL values.

3. **Wrong Index Type**: Make sure you specify the correct index type (`:clustered` or `:secondary`).

4. **Missing Primary Key Columns in Secondary Indexes**: For secondary indexes, ensure you include the primary key columns in the row definition if they're not part of the key.

## Summary

Record Describers are a powerful mechanism in innodb_ruby for interpreting and accessing data in InnoDB tablespace files. By defining the structure of your tables, you can extract meaningful data from raw InnoDB storage files without needing direct access to the MySQL server or data dictionary.

The key components to remember when creating Record Describers are:

1. Specify the correct index type (`:clustered` or `:secondary`)
2. Define key fields using the `key` method
3. Define row fields using the `row` method
4. Use appropriate data types and modifiers

With properly defined Record Describers, you can navigate and extract data from InnoDB tablespace files with ease, making it an invaluable tool for database forensics, data recovery, and educational purposes.

---

# Page: Testing and Continuous Integration

# Testing and Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rspec.yml](.github/workflows/rspec.yml)
- [.github/workflows/rubocop.yml](.github/workflows/rubocop.yml)
- [.rubocop.yml](.rubocop.yml)

</details>



This document describes the testing infrastructure and continuous integration setup for the innodb_ruby project. It outlines how automated testing is configured, what tools are used, and how the CI pipeline works to ensure code quality. For guidelines on contributing to the project, see [Contributing](#6.3).

## Testing Framework

The innodb_ruby project uses RSpec as its primary testing framework. Tests are organized in the `spec` directory and cover various components of the library.

### Test Running

Tests can be executed locally using:

```bash
bundle exec rspec spec
```

This command runs all tests in the project. Individual test files can also be run by specifying the file path.

Sources: [.github/workflows/rspec.yml:22-23]()

## Code Quality Tools

The project uses Rubocop for static code analysis and style checking. Rubocop enforces coding standards and identifies potential issues in the codebase.

### Rubocop Configuration

Rubocop is configured via the `.rubocop.yml` file, which specifies various rules and exceptions for the project. Notable configurations include:

- Target Ruby version: 2.6
- Line length limit: 120 characters
- Disabled metrics for method length and complexity to accommodate the complex parsing logic
- Specific style rules for string literals, trailing commas, and more

The configuration balances code quality concerns with the practical needs of the codebase, which deals with complex binary file parsing and structure analysis.

To run Rubocop locally:

```bash
bundle exec rubocop
```

Sources: [.rubocop.yml:4-50]()

## Continuous Integration Setup

The project uses GitHub Actions for continuous integration, automatically running tests and style checks whenever code is pushed or pull requests are submitted.

### CI Workflow

```mermaid
flowchart TD
    PR["Pull Request or Push to main"] --> Actions["GitHub Actions"]
    
    subgraph "CI Process"
        Actions --> Parallel["Parallel Jobs"]
        Parallel --> RSpec["RSpec Tests"]
        Parallel --> Rubocop["Rubocop Style Check"]
        
        RSpec --> Matrix["Test Matrix:
        Ruby 3.0, 3.1, 3.2, 3.3"]
        Rubocop --> StyleMatrix["Style Check Matrix: 
        Ruby 3.0, 3.1, 3.2, 3.3"]
        
        Matrix --> TestResults["Test Results"]
        StyleMatrix --> StyleResults["Style Check Results"]
    end
    
    TestResults --> Status["Status Report"]
    StyleResults --> Status
    
    Status --> Pass["Pass ✓"]
    Status --> Fail["Fail ✗"]
```

The CI pipeline runs two primary jobs:

1. **RSpec Tests**: Executes the test suite to ensure functional correctness
2. **Rubocop**: Performs static code analysis to maintain code quality and style consistency

Both jobs run across multiple Ruby versions to ensure compatibility.

Sources: [.github/workflows/rspec.yml:1-24](), [.github/workflows/rubocop.yml:1-24]()

### Test Matrix

The CI system tests the codebase against multiple Ruby versions to ensure compatibility and catch version-specific issues early.

| Ruby Version | RSpec Tests | Rubocop Check |
|--------------|------------|---------------|
| 3.0          | ✓          | ✓             |
| 3.1          | ✓          | ✓             |
| 3.2          | ✓          | ✓             |
| 3.3          | ✓          | ✓             |

Sources: [.github/workflows/rspec.yml:12-14](), [.github/workflows/rubocop.yml:12-14]()

## Integration with innodb_ruby Components

```mermaid
classDiagram
    class "GitHub Actions" {
        rspec workflow
        rubocop workflow
    }
    
    class "Test Components" {
        Space Tests
        Page Tests
        Index Tests
        Record Tests
        CLI Tests
    }
    
    class "Innodb::Space" {
        +parse()
        +page()
    }
    
    class "Innodb::Page" {
        +parse_page_body()
        +each_record()
    }
    
    class "Innodb::Index" {
        +record_cursor()
        +each_record()
    }
    
    class "CLI Tools" {
        innodb_space
        innodb_log
    }
    
    "GitHub Actions" --> "Test Components" : runs
    "Test Components" --> "Innodb::Space" : validates
    "Test Components" --> "Innodb::Page" : validates
    "Test Components" --> "Innodb::Index" : validates
    "Test Components" --> "CLI Tools" : validates
```

The testing suite validates core components of the innodb_ruby system, including space management, page parsing, index structures, and record processing. The tests ensure that these components correctly interpret InnoDB data structures.

Sources: [.github/workflows/rspec.yml:22-23]()

## CI Pipeline Components

```mermaid
flowchart LR
    subgraph "Repository"
        Code["Source Code"]
        Tests["RSpec Tests"]
        StyleConfig[".rubocop.yml"]
    end
    
    subgraph "GitHub Actions"
        RSpecWorkflow[".github/workflows/rspec.yml"]
        RuboCopWorkflow[".github/workflows/rubocop.yml"]
    end
    
    subgraph "CI Execution"
        TestRunner["RSpec Runner"]
        LintRunner["Rubocop Runner"]
    end
    
    Code --> RSpecWorkflow
    Tests --> RSpecWorkflow
    RSpecWorkflow --> TestRunner
    
    Code --> RuboCopWorkflow
    StyleConfig --> RuboCopWorkflow
    RuboCopWorkflow --> LintRunner
    
    TestRunner --> TestResults["Test Results"]
    LintRunner --> StyleResults["Style Check Results"]
```

The CI pipeline integrates multiple components:

1. Source code and test files within the repository
2. GitHub Actions workflow configuration files
3. Test and style check execution environments
4. Results reporting back to GitHub

This ensures that every change to the codebase is automatically validated before being merged.

Sources: [.github/workflows/rspec.yml:1-24](), [.github/workflows/rubocop.yml:1-24](), [.rubocop.yml:1-50]()

## Development Workflow

When contributing to innodb_ruby, the CI process plays a critical role in maintaining code quality:

1. Developer creates a branch and makes changes
2. Pull request is submitted to merge changes to main
3. GitHub Actions automatically runs the CI workflows
4. Tests and style checks are executed across all supported Ruby versions
5. Results are reported on the pull request
6. Maintainers review both the code and the CI results before approving

This process ensures that all contributions maintain the quality standards of the project and don't introduce regressions.

Sources: [.github/workflows/rspec.yml:3-7](), [.github/workflows/rubocop.yml:3-7]()

## Local Development Setup

For local development, it's recommended to run the same tests and style checks that will be executed in CI:

```bash
# Install dependencies
bundle install

# Run tests
bundle exec rspec spec

# Run style checks
bundle exec rubocop
```

This allows developers to catch and fix issues before submitting pull requests.

Sources: [.github/workflows/rspec.yml:22-23](), [.github/workflows/rubocop.yml:22-23]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rspec.yml](.github/workflows/rspec.yml)
- [.github/workflows/rubocop.yml](.github/workflows/rubocop.yml)
- [AUTHORS.md](AUTHORS.md)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [innodb_ruby.gemspec](innodb_ruby.gemspec)
- [lib/innodb/version.rb](lib/innodb/version.rb)

</details>



This page provides guidelines for contributing to the `innodb_ruby` project, a Ruby library for parsing and analyzing InnoDB data files. For information about how to use the library as a developer, see [Development and Usage](#6) and [Using Record Describers](#6.1). For details about the testing framework, see [Testing and Continuous Integration](#6.2).

## Setting Up the Development Environment

Before contributing to `innodb_ruby`, you'll need to set up your development environment.

### Prerequisites

- Ruby (version 2.6 or higher)
- Git
- Bundler gem

### Initial Setup

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/innodb_ruby.git
   cd innodb_ruby
   ```
3. Install dependencies:
   ```bash
   bundle install
   ```

Sources: [innodb_ruby.gemspec:22-34]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to the `innodb_ruby` project:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        A["Fork Repository"] --> B["Clone Fork"]
        B --> C["Install Dependencies"]
    end
    
    subgraph "Development Phase"
        C --> D["Create Feature Branch"]
        D --> E["Make Changes"]
        E --> F["Run Tests"]
        F --> G["Ensure Style Compliance"]
        G --> H{Tests Pass?}
        H -->|No| E
        H -->|Yes| I["Commit Changes"]
    end
    
    subgraph "Submission Phase"
        I --> J["Push to Fork"]
        J --> K["Create Pull Request"]
        K --> L["Address Review Feedback"]
        L --> M{Changes Requested?}
        M -->|Yes| E
        M -->|No| N["PR Merged"]
    end
```

Sources: [.github/workflows/rspec.yml:1-24](), [.github/workflows/rubocop.yml:1-24]()

## Code Style and Standards

`innodb_ruby` follows Ruby community code style guidelines and uses Rubocop for enforcement.

### Style Guidelines

1. Follow the Ruby Style Guide
2. Use 2 spaces for indentation
3. Add `frozen_string_literal: true` to new Ruby files
4. Include meaningful documentation comments

### Running Style Checks

Run Rubocop to ensure your changes comply with the project's style guidelines:

```bash
bundle exec rubocop
```

The CI will also run Rubocop on your pull request and report issues.

Sources: [.github/workflows/rubocop.yml:1-24]()

## Testing

`innodb_ruby` uses RSpec for testing. All new code should include appropriate tests.

### Running Tests

Run the entire test suite with:

```bash
bundle exec rspec
```

Run specific tests with:

```bash
bundle exec rspec spec/path/to/specific_test.rb
```

### Test Coverage

Ensure your contributions maintain or improve test coverage. The project aims to have comprehensive test coverage of all functionality.

```mermaid
flowchart LR
    subgraph "Local Testing"
        A["Write Code"] --> B["Write Tests"]
        B --> C["Run RSpec"]
        C --> D{Tests Pass?}
        D -->|No| A
        D -->|Yes| E["Push Changes"]
    end
    
    subgraph "CI Testing"
        E --> F["GitHub Actions"]
        F --> G["Run Tests on Multiple Ruby Versions"]
        G --> H{CI Pass?}
        H -->|No| A
        H -->|Yes| I["Ready for Review"]
    end
```

Sources: [.github/workflows/rspec.yml:1-24]()

## Dependencies and Versioning

The project has specific dependencies as defined in the gemspec. Be mindful of these when adding new features or making changes.

### Runtime Dependencies

| Dependency | Version Constraint |
|------------|-------------------|
| bigdecimal | ~> 3.1.8 |
| bindata | >= 1.4.5, < 3.0 |
| csv | ~> 3.3 |
| digest-crc | ~> 0.4, >= 0.4.1 |
| getoptlong | ~> 0.2.1 |
| histogram | ~> 0.2 |

### Development Dependencies

| Dependency | Version Constraint |
|------------|-------------------|
| gnuplot | ~> 2.6.0 |
| rspec | ~> 3.11.0 |
| rubocop | ~> 1.18 |
| rubocop-rspec | ~> 2.4 |

Sources: [innodb_ruby.gemspec:24-34](), [Gemfile.lock:4-10](), [Gemfile.lock:78-82]()

## Versioning and Release Process

`innodb_ruby` follows semantic versioning (MAJOR.MINOR.PATCH). The version is defined in [lib/innodb/version.rb:4]().

When contributing changes that would warrant a version change:
- Bug fixes: Patch level increment
- New features (backward compatible): Minor level increment
- Breaking changes: Major level increment

Note that version changes should be suggested in PRs but not implemented, as the maintainers will handle version increments.

## Pull Request Process

When you're ready to submit your changes:

1. Ensure all tests pass
2. Ensure your code complies with style guidelines
3. Create a pull request with a clear description of:
   - What the change does
   - Why it's needed
   - Any potential side effects or considerations

### PR Description Template

```
## Description
[Describe the change and its purpose]

## Related Issues
[Link to any related issues]

## Testing
[Describe how you tested this change]

## Additional Notes
[Any additional information that might be helpful]
```

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant PR as "Pull Request"
    participant CI as "CI System"
    participant M as "Maintainer"
    participant R as "Repository"
    
    C->>PR: Submit Pull Request
    PR->>CI: Trigger CI Workflows
    CI->>CI: Run RSpec Tests
    CI->>CI: Run Rubocop Style Check
    CI->>PR: Report Results
    
    alt CI Failed
        PR->>C: Request Changes
        C->>PR: Push Fixes
    else CI Passed
        PR->>M: Ready for Review
        M->>PR: Review Code
        
        alt Changes Requested
            M->>PR: Request Changes
            PR->>C: Notify of Requested Changes
            C->>PR: Push Fixes
        else Approved
            M->>R: Merge PR
            R->>C: Notify of Merged PR
        end
    end
```

Sources: [.github/workflows/rspec.yml:1-24](), [.github/workflows/rubocop.yml:1-24]()

## Issues and Bug Reports

When reporting issues:

1. Check existing issues to avoid duplicates
2. Use the issue template if provided
3. Include clear steps to reproduce the issue
4. Mention your environment (Ruby version, OS, etc.)
5. If possible, include a minimal code example that demonstrates the issue

## Project Structure

Understanding the project structure is important for effective contributions:

```mermaid
graph TD
    subgraph "Repository Structure"
        A["innodb_ruby"] --> B["lib/"]
        A --> C["bin/"]
        A --> D["spec/"]
        
        B --> E["lib/innodb/"]
        E --> F["Core Classes"]
        
        C --> G["innodb_space"]
        C --> H["innodb_log"]
        
        D --> I["Unit Tests"]
        D --> J["Integration Tests"]
    end
```

The main components are:
- `lib/innodb/`: Core library code
- `bin/`: Command-line tools
- `spec/`: Test files

Sources: [innodb_ruby.gemspec:19-20]()

## Code of Conduct

Contributors are expected to adhere to the general Ruby community standards of conduct:

1. Be respectful and inclusive
2. Focus on constructive criticism
3. Assume good intentions
4. Follow the technical guidelines

## Getting Help

If you need help with your contribution:

1. Check existing documentation
2. Look at related tests for examples
3. Open an issue with specific questions
4. Be clear and concise in communications

## License

By contributing to `innodb_ruby`, you agree that your contributions will be licensed under the project's BSD-3-Clause license.

Sources: [innodb_ruby.gemspec:11]()

## Credit and Recognition

Contributors who make significant contributions may be recognized in the [AUTHORS.md]() file of the project.

Sources: [AUTHORS.md:1-14]()