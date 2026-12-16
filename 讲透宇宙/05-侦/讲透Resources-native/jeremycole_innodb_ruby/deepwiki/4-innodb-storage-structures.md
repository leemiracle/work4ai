<!-- source: DeepWiki mcp.deepwiki.com · repo jeremycole/innodb_ruby · page 4 InnoDB Storage Structures · fetched 2026-11-16 -->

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

