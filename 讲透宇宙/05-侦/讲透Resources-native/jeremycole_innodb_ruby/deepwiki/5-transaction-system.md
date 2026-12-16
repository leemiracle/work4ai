<!-- source: DeepWiki mcp.deepwiki.com · repo jeremycole/innodb_ruby · page 5 Transaction System · fetched 2026-11-16 -->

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

