<!-- source: DeepWiki mcp.deepwiki.com · repo jeremycole/innodb_ruby · page 1 Overview · fetched 2026-11-16 -->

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

