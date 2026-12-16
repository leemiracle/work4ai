<!-- source: DeepWiki mcp.deepwiki.com · repo jeremycole/innodb_ruby · page 3 Command-Line Tools · fetched 2026-11-16 -->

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

