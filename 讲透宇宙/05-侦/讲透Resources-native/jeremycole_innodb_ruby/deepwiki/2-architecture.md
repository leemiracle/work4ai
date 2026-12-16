<!-- source: DeepWiki mcp.deepwiki.com · repo jeremycole/innodb_ruby · page 2 Architecture · fetched 2026-11-16 -->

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

