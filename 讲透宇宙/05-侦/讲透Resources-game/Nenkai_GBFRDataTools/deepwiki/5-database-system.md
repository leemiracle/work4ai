<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 5 Database System · fetched 2026-11-16 -->

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Database/DBUtils.cs](GBFRDataTools.Database/DBUtils.cs)
- [GBFRDataTools.Database/Entities/TableColumn.cs](GBFRDataTools.Database/Entities/TableColumn.cs)
- [GBFRDataTools.Database/Entities/TableRow.cs](GBFRDataTools.Database/Entities/TableRow.cs)
- [GBFRDataTools.Database/GBFRDataTools.Database.csproj](GBFRDataTools.Database/GBFRDataTools.Database.csproj)
- [GBFRDataTools.Database/GameDatabase.cs](GBFRDataTools.Database/GameDatabase.cs)
- [GBFRDataTools.Database/GameTable.cs](GBFRDataTools.Database/GameTable.cs)
- [GBFRDataTools.Database/IdDatabase.cs](GBFRDataTools.Database/IdDatabase.cs)
- [GBFRDataTools.Database/SQLiteExporter.cs](GBFRDataTools.Database/SQLiteExporter.cs)
- [GBFRDataTools.Database/SQLiteImporter.cs](GBFRDataTools.Database/SQLiteImporter.cs)
- [GBFRDataTools.Database/TableMappingReader.cs](GBFRDataTools.Database/TableMappingReader.cs)
- [GBFRDataTools.Database/Utils.cs](GBFRDataTools.Database/Utils.cs)
- [GBFRDataTools.Files/Textures/TextureBin.cs](GBFRDataTools.Files/Textures/TextureBin.cs)
- [GBFRDataTools.Files/UI/Debug.cs](GBFRDataTools.Files/UI/Debug.cs)

</details>



## Purpose and Scope

The Database System provides bidirectional conversion between Granblue Fantasy: Relink's proprietary `.tbl` (table) files and SQLite databases. It enables modders and developers to extract game data tables into a human-readable, editable format (SQLite), modify the data using standard database tools, and convert the changes back to the game's binary format.

For information about hash-based ID resolution used by this system, see [Hash Resolution System](#4). For details on individual game data tables (items, weapons, quests, etc.), see [Data Table Reference](#5.3).

**Sources:** [GBFRDataTools.Database/GBFRDataTools.Database.csproj:8-9](), [High-Level Diagrams - Diagram 1 & 2]()

---

## Architecture Overview

The Database System consists of several interconnected classes organized into distinct responsibilities:

```mermaid
graph TB
    GameDatabase["GameDatabase<br/>Dictionary&lt;string, DataTable&gt;<br/>Load() / SaveTo()"]
    DataTable["DataTable<br/>List&lt;TableColumn&gt; Columns<br/>List&lt;TableRow&gt; Rows<br/>Read() / Save()"]
    TableColumn["TableColumn<br/>Name, Type, Offset<br/>StringLength"]
    TableRow["TableRow<br/>List&lt;object&gt; Cells<br/>ReadRow()"]
    
    IdDatabase["IdDatabase<br/>Dictionary&lt;uint, string&gt;<br/>Hash → String mapping"]
    TableMappingReader["TableMappingReader<br/>ReadColumnMappings()<br/>GetHeadersFilePath()"]
    
    SQLiteExporter["SQLiteExporter<br/>ExportTables()<br/>.tbl → SQLite"]
    SQLiteImporter["SQLiteImporter<br/>Import()<br/>SQLite → .tbl"]
    
    HeadersFiles[".headers Files<br/>Schema definitions<br/>~170 files"]
    TblFiles[".tbl Files<br/>Binary game tables"]
    SqliteFile["SQLite Database<br/>Human-editable"]
    
    GameDatabase -->|"contains"| DataTable
    DataTable -->|"has"| TableColumn
    DataTable -->|"has"| TableRow
    
    DataTable -->|"reads from"| TblFiles
    DataTable -->|"writes to"| TblFiles
    DataTable -->|"uses"| IdDatabase
    
    TableMappingReader -->|"reads"| HeadersFiles
    TableMappingReader -->|"provides schema to"| DataTable
    
    SQLiteExporter -->|"reads"| GameDatabase
    SQLiteExporter -->|"writes"| SqliteFile
    
    SQLiteImporter -->|"reads"| SqliteFile
    SQLiteImporter -->|"produces"| GameDatabase
    
    IdDatabase -->|"resolves hashes in"| TableRow
```

**Diagram: Database System Class Architecture**

The system operates in three layers:
1. **Data Model Layer**: `GameDatabase`, `DataTable`, `TableColumn`, `TableRow` represent the in-memory structure
2. **Schema Management Layer**: `TableMappingReader` reads `.headers` files to understand table structure
3. **Conversion Layer**: `SQLiteExporter` and `SQLiteImporter` handle bidirectional conversion

**Sources:** [GBFRDataTools.Database/GameDatabase.cs:14-19](), [GBFRDataTools.Database/GameTable.cs:16-31](), [GBFRDataTools.Database/SQLiteExporter.cs:20-30](), [GBFRDataTools.Database/SQLiteImporter.cs:21-36]()

---

## Core Classes

### GameDatabase

The `GameDatabase` class represents an entire database folder containing multiple `.tbl` files. It maintains a dictionary mapping table names to `DataTable` instances.

| Method | Purpose |
|--------|---------|
| `Load(string dir, Version version)` | Loads all `.tbl` files from a directory, parsing them according to the specified game version |
| `SaveTo(string dir)` | Saves all tables as `.tbl` files to the specified directory |

The class automatically loads `ids.txt` from both the tool's `Data/` directory and the input directory (if present) to enable hash resolution.

**Sources:** [GBFRDataTools.Database/GameDatabase.cs:14-69]()

### DataTable

The `DataTable` class represents a single game table file. It contains:

| Property | Type | Description |
|----------|------|-------------|
| `RowSize` | `int` | Size in bytes of each row in the binary format |
| `Columns` | `List<TableColumn>` | Column definitions (name, type, offset) |
| `Rows` | `List<TableRow>` | Actual row data |

Key methods:
- `Read(string path, Version version, IdDatabase? idDatabase)`: Reads a `.tbl` file using schema from `.headers` files
- `Save(string path)`: Writes the table to a `.tbl` file in binary format

**Sources:** [GBFRDataTools.Database/GameTable.cs:16-137]()

### TableColumn

Defines the structure of a single column:

```csharp
public class TableColumn
{
    public string Name { get; set; }
    public DBColumnType Type { get; set; }
    public Version MinVersion { get; set; }
    public Version MaxVersion { get; set; }
    public long Offset { get; set; }
    public int StringLength { get; set; }
}
```

The `Offset` field specifies the byte position within a row, and `StringLength` is used for `RawString` types that store fixed-length strings directly in the row data.

**Sources:** [GBFRDataTools.Database/Entities/TableColumn.cs:9-23]()

### TableRow

Represents a single row of data as a list of typed objects. The `ReadRow()` method deserializes a row from binary data using column definitions:

```mermaid
graph LR
    BinaryRow["Binary Row Data<br/>Span&lt;byte&gt;"]
    SpanReader["SpanReader<br/>Reads at column offsets"]
    TableColumn["TableColumn List<br/>Type, Offset, Length"]
    IdDatabase["IdDatabase<br/>Hash resolution"]
    Cells["List&lt;object&gt; Cells<br/>Typed values"]
    
    BinaryRow --> SpanReader
    TableColumn --> SpanReader
    SpanReader -->|"resolves hashes"| IdDatabase
    SpanReader --> Cells
```

**Diagram: TableRow Deserialization Process**

**Sources:** [GBFRDataTools.Database/Entities/TableRow.cs:11-86]()

### IdDatabase

The `IdDatabase` class maintains a mapping of XXHash32 hashes to their original string IDs. It loads from `ids.txt` files which contain entries like:

```
hash_value|category|actual_id_string
```

The database is used to resolve `HashString` column types back to human-readable strings during `.tbl` reading and to hash string IDs back to integers during SQLite import.

**Sources:** [GBFRDataTools.Database/IdDatabase.cs:15-57]()

---

## File Format Structure

### .tbl Binary Format

The `.tbl` file format is a simple binary structure:

```
+------------------+
| Row Count (int64)|  8 bytes
+------------------+
| Row 0 Data       |  RowSize bytes
+------------------+
| Row 1 Data       |  RowSize bytes
+------------------+
| ...              |
+------------------+
| Row N Data       |  RowSize bytes
+------------------+
| String Pool      |  Variable (for StringPointer columns)
+------------------+
```

String pointer columns use relative offsets from their position in the row to point into the string pool at the end of the file.

**Sources:** [GBFRDataTools.Database/GameTable.cs:47-60](), [GBFRDataTools.Database/GameTable.cs:94-103]()

### .headers Schema Files

Schema files (`.headers`) define table structure using a simple text format:

```
add_column|column_name|type|[optional_offset]
padding|hex_length
set_min_version|version
set_max_version|version
reset_min_version
reset_max_version
include|other_headers_file
```

Example from a headers file:

```
add_column|Id|hash_string
add_column|Name|string_ptr
add_column|Rarity|int8
add_column|MaxLevel|int16
```

The `TableMappingReader` processes these files to build column definitions. It supports:
- **Version gating**: Columns can be conditional based on game version
- **Includes**: Headers can include other headers for shared structures
- **Padding**: Explicit padding bytes for alignment
- **Manual offsets**: Override automatic offset calculation

**Sources:** [GBFRDataTools.Database/TableMappingReader.cs:49-172]()

---

## Type System

### DBColumnType Enumeration

The system supports 13 data types:

| Type | Size | SQLite Type | Description |
|------|------|-------------|-------------|
| `SByte` | 1 | INTEGER | Signed 8-bit integer |
| `Byte` | 1 | INTEGER | Unsigned 8-bit integer |
| `Short` | 2 | INTEGER | Signed 16-bit integer |
| `UShort` | 2 | INTEGER | Unsigned 16-bit integer |
| `Int` | 4 | INTEGER | Signed 32-bit integer |
| `UInt` | 4 | INTEGER | Unsigned 32-bit integer |
| `HexUInt` | 4 | TEXT | 32-bit hex value (displayed as 8-char hex string) |
| `Float` | 4 | REAL | 32-bit floating point |
| `Int64` | 8 | INTEGER | Signed/unsigned 64-bit integer |
| `Double` | 8 | REAL | 64-bit floating point |
| `RawString` | Variable | TEXT | Fixed-length inline string (null-padded) |
| `HashString` | 4 | TEXT | XXHash32 hashed ID (resolved to string via IdDatabase) |
| `StringPointer` | 8 | TEXT | 64-bit relative pointer to string pool |

**Sources:** [GBFRDataTools.Database/Entities/TableColumn.cs:25-42](), [GBFRDataTools.Database/DBUtils.cs:17-29]()

### Type Conversion Utilities

The `DBUtils` class provides helper methods:

```mermaid
graph LR
    ColumnTypeStr["Column Type String<br/>'int32', 'hash_string', etc."]
    DBColumnType["DBColumnType Enum"]
    SQLiteType["SQLite Type<br/>'INTEGER', 'TEXT', 'REAL'"]
    ByteSize["Byte Size<br/>1, 2, 4, 8"]
    
    ColumnTypeStr -->|"ColumnTypeToType()"| DBColumnType
    DBColumnType -->|"TypeToSQLiteTypeName()"| SQLiteType
    DBColumnType -->|"TypeToSize()"| ByteSize
```

**Diagram: Type Conversion Functions in DBUtils**

The `ColumnTypeToType()` method parses headers file type strings and supports aliases (e.g., `"int32"`, `"int"`, and `"4"` all map to `DBColumnType.Int`).

**Sources:** [GBFRDataTools.Database/DBUtils.cs:10-71]()

---

## Conversion Workflows

### .tbl → SQLite Export

The export process is handled by the `SQLiteExporter` class:

```mermaid
graph TB
    Start["Start: GameDatabase in memory"]
    OpenConn["Open SQLite connection"]
    
    ForEachTable["For each table in GameDatabase"]
    DropTable["DROP TABLE IF EXISTS"]
    CreateTable["CREATE TABLE with columns"]
    
    BuildInsert["Build INSERT INTO statement"]
    ForEachRow["For each TableRow"]
    SerializeCell["Serialize cell by DBColumnType"]
    
    ExecuteBatch["Execute INSERT (batched per 100 rows)"]
    
    NextTable{"More tables?"}
    CloseConn["Close SQLite connection"]
    End["End: SQLite database file"]
    
    Start --> OpenConn
    OpenConn --> ForEachTable
    ForEachTable --> DropTable
    DropTable --> CreateTable
    CreateTable --> BuildInsert
    BuildInsert --> ForEachRow
    ForEachRow --> SerializeCell
    SerializeCell --> ExecuteBatch
    ExecuteBatch --> NextTable
    NextTable -->|Yes| ForEachTable
    NextTable -->|No| CloseConn
    CloseConn --> End
```

**Diagram: SQLite Export Workflow**

Key implementation details:
- Tables are dropped and recreated to ensure clean state
- INSERT statements are batched every 100 rows for performance
- String values are escaped using SQL single-quote doubling (`'` → `''`)
- Hash strings and hex values are exported as 8-character hex strings (e.g., `"A3B5C7D9"`)

**Sources:** [GBFRDataTools.Database/SQLiteExporter.cs:46-202]()

### SQLite → .tbl Import

The import process is handled by the `SQLiteImporter` class:

```mermaid
graph TB
    Start["Start: SQLite database file"]
    OpenConn["Open SQLite connection"]
    
    GetTables["SELECT table names from sqlite_schema"]
    CreateEmptyDB["Create empty GameDatabase"]
    
    ForEachTable["For each table"]
    LoadHeaders["Load .headers schema for table"]
    CalcRowSize["Calculate RowSize from schema"]
    
    ExecuteSelect["SELECT * FROM table"]
    ForEachRow["For each result row"]
    ParseCell["Parse cell by DBColumnType"]
    HashStrings["Hash string → uint (for HashString type)"]
    StoreHash["Store hash → string in HashStrings dict"]
    
    AddRow["Add TableRow to DataTable"]
    NextTable{"More tables?"}
    CloseConn["Close SQLite connection"]
    End["End: GameDatabase ready to save"]
    
    Start --> OpenConn
    OpenConn --> GetTables
    GetTables --> CreateEmptyDB
    CreateEmptyDB --> ForEachTable
    ForEachTable --> LoadHeaders
    LoadHeaders --> CalcRowSize
    CalcRowSize --> ExecuteSelect
    ExecuteSelect --> ForEachRow
    ForEachRow --> ParseCell
    ParseCell --> HashStrings
    HashStrings --> StoreHash
    StoreHash --> AddRow
    AddRow --> NextTable
    NextTable -->|Yes| ForEachTable
    NextTable -->|No| CloseConn
    CloseConn --> End
```

**Diagram: SQLite Import Workflow**

Important conversion rules:
- `HashString` columns: If the value is an 8-character hex string, it's used as-is. Otherwise, the string is hashed using XXHash32 and the mapping is stored in `HashStrings` dictionary
- `HexUInt` columns: Must be 8-character hex strings
- All integer types: Read as `Int64` from SQLite then cast to target type with bounds checking

**Sources:** [GBFRDataTools.Database/SQLiteImporter.cs:43-194]()

---

## Schema Management

### Headers File Discovery

The `TableMappingReader.GetHeadersFilePath()` method locates schema files:

1. Gets the current executable directory
2. Looks in `Headers/` subdirectory
3. Matches `{tableName}.headers` (case-sensitive)
4. Returns `null` if not found

The tool ships with ~170 `.headers` files in the package (lines 43-707 of the .csproj file enumerate all included headers).

**Sources:** [GBFRDataTools.Database/TableMappingReader.cs:25-47](), [GBFRDataTools.Database/GBFRDataTools.Database.csproj:53-707]()

### Version Management

Schema files support version-specific columns using directives:

```
set_min_version|1.2.0
add_column|NewColumnAddedInV120|int32
reset_min_version

set_max_version|1.1.5
add_column|RemovedAfterV115|string_ptr
reset_max_version
```

When reading a table, `TableMappingReader.IterativeHeadersReader()` compares the input version against `min_version` and `max_version` constraints and skips columns that don't match.

**Sources:** [GBFRDataTools.Database/TableMappingReader.cs:59-93](), [GBFRDataTools.Database/TableMappingReader.cs:126-153]()

### Include Mechanism

Headers files can include other headers using:

```
include|common_item_base
```

This recursively loads `common_item_base.headers` and adds its columns to the current table. The offset counter continues from where the include was called, allowing shared structures across multiple tables.

**Sources:** [GBFRDataTools.Database/TableMappingReader.cs:154-167]()

---

## Integration with Other Systems

### Hash Resolution via IdDatabase

The database system integrates with the ID Database (see [ID Database](#4.2)) to resolve hashed identifiers:

```mermaid
graph LR
    TblFile[".tbl File<br/>HashString column = 0xA3B5C7D9"]
    DataTable["DataTable.Read()"]
    IdDatabase["IdDatabase<br/>0xA3B5C7D9 → 'IT_POTION_01'"]
    TableRow["TableRow.Cells<br/>'IT_POTION_01'"]
    
    SQLiteFile["SQLite<br/>HashString column = 'IT_POTION_01'"]
    
    TblFile --> DataTable
    DataTable -->|"lookup hash"| IdDatabase
    IdDatabase --> TableRow
    
    TableRow -->|"export"| SQLiteFile
```

**Diagram: Hash Resolution During .tbl Reading**

During import (SQLite → .tbl), the reverse occurs: string values are hashed and the mappings are stored in `SQLiteImporter.HashStrings` for later use.

**Sources:** [GBFRDataTools.Database/GameDatabase.cs:26-41](), [GBFRDataTools.Database/Entities/TableRow.cs:30-36](), [GBFRDataTools.Database/SQLiteImporter.cs:105-116]()

### Command-Line Integration

The CLI (see [Command-Line Interface](#2.1)) exposes database operations through verbs:

- `db-to-sqlite`: Exports `.tbl` files to SQLite
- `sqlite-to-db`: Imports SQLite back to `.tbl` files

These commands instantiate `GameDatabase`, `SQLiteExporter`, and `SQLiteImporter` classes to perform the conversions.

**Sources:** [High-Level Diagrams - Diagram 2]()

---

## Project Dependencies

The `GBFRDataTools.Database` project depends on:

| Dependency | Purpose |
|------------|---------|
| `Microsoft.Data.Sqlite` (v9.0.8) | SQLite database access |
| `Syroot.BinaryData` (v5.2.2) | Binary reading/writing utilities |
| `Syroot.BinaryData.Memory` (v5.2.2) | Span-based binary reading |
| `GBFRDataTools.Hashing` | XXHash32 implementation for ID hashing |

**Sources:** [GBFRDataTools.Database/GBFRDataTools.Database.csproj:33-40]()

---

## Error Handling

The system includes several validation checks:

1. **Row size validation**: After reading all rows, verifies that `8 + (RowSize * rowCount) == fileLength` (except for `_str` tables which have variable-length string pools)
2. **Column count validation**: During import, ensures SQLite column count matches `.headers` column count
3. **Type bounds checking**: When importing integers, validates values fit within target type range
4. **Headers file existence**: Returns helpful error if `.headers` file is missing for a table

**Sources:** [GBFRDataTools.Database/GameTable.cs:52-53](), [GBFRDataTools.Database/SQLiteImporter.cs:92-93](), [GBFRDataTools.Database/SQLiteImporter.cs:160-171]()

---

