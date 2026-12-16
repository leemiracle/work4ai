<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 6 File Format Conversions · fetched 2026-11-16 -->

# File Format Conversions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Archive/Archive.cs](GBFRDataTools.Archive/Archive.cs)
- [GBFRDataTools.Archive/ArchiveBruteforcer.cs](GBFRDataTools.Archive/ArchiveBruteforcer.cs)
- [GBFRDataTools/GBFRDataTools.csproj](GBFRDataTools/GBFRDataTools.csproj)
- [GBFRDataTools/Program.cs](GBFRDataTools/Program.cs)
- [GBFRDataTools/filelist.txt](GBFRDataTools/filelist.txt)
- [README.md](README.md)

</details>



## Overview

This page documents the file format conversion capabilities of GBFRDataTools. The tool provides conversions between game-specific binary formats and human-editable formats, enabling data inspection, modification, and modding workflows.

For detailed information on specific format categories:
- UI binary formats (.texb, .viewb, etc.) - see [UI Binary Formats](#6.1)
- Texture formats (.wtb, .tex) - see [Texture Formats](#6.2)  
- Binary XML (.bxm) - see [Binary XML Format](#6.3)
- Database tables (.tbl) - see [Database System](#5) and [SQLite Conversion](#5.2)
- FSM files (.msg) - see [FSM Parsing and Serialization](#8.3)

## Supported Conversions

| Source Format | Target Format | Direction | Primary Command |
|---------------|---------------|-----------|-----------------|
| .listb, .texb, .viewb, .prfb, .matb, .langb, .animb, .imageb | .yaml | Bidirectional | `b-convert` |
| .wtb, .tex, .texture | .dds | One-way (export) | `b-convert` or `tex-to-dds` |
| .bxm | .xml | Bidirectional | `b-convert`, `bxm-to-xml`, `xml-to-bxm` |
| .tbl | .sqlite | Bidirectional | `tbl-to-sqlite`, `sqlite-to-tbl` |
| .msg (FSM) | .json | Read-only* | Programmatic via MessagePack |

*FSM files can be read as JSON for debugging but are not directly converted back. FSM editing requires JSON → .msg conversion through `FSMBuilder`.

Sources: [GBFRDataTools/Program.cs:46-66](), [GBFRDataTools/Program.cs:390-508]()

## Conversion Architecture

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        CLI["CommandLine Parser<br/>Verb Routing"]
        DragDrop["Drag & Drop Handler<br/>args[0] File Check"]
    end
    
    subgraph ConversionCommands["Conversion Commands"]
        BConvert["BConvert()<br/>Lines 390-508"]
        TblToSqlite["TblToSqlite()<br/>Lines 510-536"]
        SqliteToTbl["SqliteToTbl()<br/>Lines 538-566"]
        TexToDds["TexToDds()<br/>Lines 568-583"]
        BxmToXml["BxmToXml()<br/>Lines 585-600"]
        XmlToBxm["XmlToBxm()<br/>Lines 602-617"]
    end
    
    subgraph FormatHandlers["Format Handlers"]
        BulkReader["BulkReader<br/>GBFRDataTools.Files.UI"]
        BulkWriter["BulkWriter<br/>GBFRDataTools.Files.UI"]
        TextureBin["TextureBin<br/>GBFRDataTools.Files.Textures"]
        XmlBin["XmlBin<br/>GBFRDataTools.Files.BinaryXML"]
        GameDatabase["GameDatabase<br/>GBFRDataTools.Database"]
        SQLiteExporter["SQLiteExporter"]
        SQLiteImporter["SQLiteImporter"]
    end
    
    subgraph OutputFormats["Output Formats"]
        YAML["YAML Files<br/>YamlDotNet Library"]
        DDS["DDS Textures<br/>DirectDraw Surface"]
        XML["XML Documents<br/>System.Xml"]
        SQLite["SQLite Database<br/>Microsoft.Data.Sqlite"]
    end
    
    CLI --> BConvert
    CLI --> TblToSqlite
    CLI --> SqliteToTbl
    CLI --> TexToDds
    CLI --> BxmToXml
    CLI --> XmlToBxm
    
    DragDrop --> BConvert
    
    BConvert --> BulkReader
    BConvert --> BulkWriter
    BConvert --> TextureBin
    BConvert --> XmlBin
    
    TblToSqlite --> GameDatabase
    TblToSqlite --> SQLiteExporter
    SqliteToTbl --> GameDatabase
    SqliteToTbl --> SQLiteImporter
    TexToDds --> TextureBin
    BxmToXml --> XmlBin
    XmlToBxm --> XmlBin
    
    BulkReader --> YAML
    YAML --> BulkWriter
    TextureBin --> DDS
    XmlBin --> XML
    XML --> XmlBin
    SQLiteExporter --> SQLite
    SQLite --> SQLiteImporter
```

Sources: [GBFRDataTools/Program.cs:70-99](), [GBFRDataTools/Program.cs:390-617]()

## The BConvert Command

The `b-convert` command is the primary conversion tool, handling multiple format types through unified interface with automatic format detection based on file extension.

### Command Syntax

```
GBFRDataTools.exe b-convert -i <input> [-o <output>]
```

### Drag-and-Drop Support

Files can be dropped directly onto `GBFRDataTools.exe` for automatic conversion. The tool detects the file type and invokes `BConvert` for:
- UI binary formats: `.listb`, `.texb`, `.viewb`, `.prfb`, `.matb`, `.langb`, `.animb`, `.imageb`
- Text formats: `.yaml`, `.xml`
- Binary formats: `.wtb`, `.texture`, `.bxm`

When a folder is dropped, all `.texb` files within are batch-converted.

Sources: [GBFRDataTools/Program.cs:46-66]()

## UI Binary to YAML Conversion

### Conversion Flow

```mermaid
graph LR
    Input[".xxxb File<br/>(binary)"]
    OpenFile["File.OpenRead()<br/>Create BulkReader"]
    ReadRoot["bulk.ReadRootObject()"]
    ResolveRefs["bulk.ResolveHashReferencesRecursive()"]
    BuildYaml["Build YamlMappingNode Tree"]
    WriteYaml["YamlStream.Save()<br/>to .yaml"]
    Output[".yaml File<br/>(human-readable)"]
    
    Input --> OpenFile
    OpenFile --> ReadRoot
    ReadRoot --> ResolveRefs
    ResolveRefs --> BuildYaml
    BuildYaml --> WriteYaml
    WriteYaml --> Output
```

The conversion process:

1. Opens binary file with `BulkReader` stream
2. Calls `ReadRootObject()` to deserialize binary structure
3. Invokes `ResolveHashReferencesRecursive()` to convert hashed property names to readable strings
4. Builds YAML node tree with appropriate root name
5. Writes formatted YAML document

Root object names are assigned based on extension:

| Extension | Root Name |
|-----------|-----------|
| `.listb` | `AssetList` |
| `.prfb` | `Prefab` |
| `.langb` | `LanguageData` |
| `.viewb` | `View` |
| `.texb` | `Texture` |
| `.matb` | `Material` |
| `.animb` | `Animation` |
| `.imageb` | `ImageData` |

Sources: [GBFRDataTools/Program.cs:396-433]()

### YAML to UI Binary Conversion

```mermaid
graph LR
    Input[".yaml File"]
    LoadYaml["File.OpenText()<br/>YamlStream.Load()"]
    GetRoot["yamlStream.Documents[0].RootNode"]
    WriteFile["BulkWriter.Write()<br/>outputPath, rootNode"]
    Output[".xxxb File"]
    
    Input --> LoadYaml
    LoadYaml --> GetRoot
    GetRoot --> WriteFile
    WriteFile --> Output
```

The reverse conversion:
1. Loads YAML document into `YamlStream`
2. Extracts root node from first document
3. Uses `BulkWriter.Write()` to serialize back to binary format

Default output extension is `.xxxb` and must be manually renamed to the correct extension (e.g., `.view.viewb`).

Sources: [GBFRDataTools/Program.cs:473-488]()

## Texture Conversion with Sprite Extraction

### Special Handling for .texb Files

When converting `.texb` files, the tool performs additional sprite extraction if a corresponding `.wtb` file exists in the same directory.

```mermaid
graph TB
    Texb[".texb File<br/>(sprite metadata)"]
    Wtb[".wtb File<br/>(texture atlas)"]
    
    ConvertTexb["Convert .texb to .yaml<br/>(contains Sprites array)"]
    LoadWtb["TextureBin.FromFile(wtb)"]
    GetTexture["textureBin.GetByIndex(0)"]
    GetDDS["texture.GetDDS()"]
    LoadImage["SixLabors.ImageSharp.Textures.Texture.Load()"]
    FlatTexture["FlatTexture.MipMaps[0].GetImage()"]
    
    IterateSprites["For each sprite in root['Sprites']"]
    ReadProps["Read Name, Uv properties"]
    CalcCoords["Calculate pixel coordinates<br/>(flip V coordinate)"]
    CropSprite["img.Clone(e => e.Crop())"]
    SavePNG["Save as sprite.Name.png"]
    
    Texb --> ConvertTexb
    Wtb --> LoadWtb
    LoadWtb --> GetTexture
    GetTexture --> GetDDS
    GetDDS --> LoadImage
    LoadImage --> FlatTexture
    
    ConvertTexb --> IterateSprites
    FlatTexture --> IterateSprites
    IterateSprites --> ReadProps
    ReadProps --> CalcCoords
    CalcCoords --> CropSprite
    CropSprite --> SavePNG
```

The sprite extraction algorithm:

1. Converts `.texb` to YAML (contains `Sprites` array with metadata)
2. Loads associated `.wtb` texture file with `TextureBin.FromFile()`
3. Extracts texture at index 0 and converts to DDS
4. Loads DDS as `SixLabors.ImageSharp.Textures.Texture`
5. Gets first mipmap as `Image` object
6. For each sprite in `Sprites` array:
   - Reads `Name` (string) and `Uv` (Vec4) properties
   - Calculates pixel coordinates from UV (0.0-1.0 range to pixel coordinates)
   - **Flips V coordinate**: `y1 = img.Height - (img.Height * uv.Y)`
   - Crops sprite region from atlas
   - Saves as individual PNG file

Output structure:
```
original_file_name/
  ├── sprite_name_1.png
  ├── sprite_name_2.png
  └── sprite_name_3.png
```

Console output includes sprite coordinates for verification:
```
-> sprite_name (0x12345678) @ 10,20 (100x50)
```

Sources: [GBFRDataTools/Program.cs:435-471]()

## Texture to DDS Conversion

```mermaid
graph LR
    Input[".wtb / .tex / .texture"]
    LoadBin["TextureBin.FromFile(input)"]
    GetCount["texBin.GetNumTextures()"]
    IterateTextures["For i in 0..numTextures"]
    GetTexture["texBin.GetByIndex(i)"]
    GetDDS["texture.GetDDS()"]
    DetermineName["Determine output filename"]
    WriteFile["File.WriteAllBytes()"]
    Output["filename.dds or<br/>filename_0.dds, filename_1.dds, ..."]
    
    Input --> LoadBin
    LoadBin --> GetCount
    GetCount --> IterateTextures
    IterateTextures --> GetTexture
    GetTexture --> GetDDS
    GetDDS --> DetermineName
    DetermineName --> WriteFile
    WriteFile --> Output
```

The texture conversion process:
1. Opens texture container with `TextureBin.FromFile()`
2. Queries number of textures with `GetNumTextures()`
3. Iterates through all textures
4. Converts each to DDS with `GetDDS()`
5. Saves with appropriate naming:
   - **Single texture**: `filename.dds`
   - **Multiple textures**: `filename_0.dds`, `filename_1.dds`, etc.

Sources: [GBFRDataTools/Program.cs:619-660]()

## Binary XML Conversions

### BXM to XML

```mermaid
graph LR
    Input[".bxm File"]
    OpenStream["File.Open(FileMode.Open)"]
    ReadBxm["XmlBin.Read(stream)"]
    XmlDoc["XmlDocument object"]
    SaveXml["doc.Save(outputPath)"]
    Output[".xml File"]
    
    Input --> OpenStream
    OpenStream --> ReadBxm
    ReadBxm --> XmlDoc
    XmlDoc --> SaveXml
    SaveXml --> Output
```

### XML to BXM

```mermaid
graph LR
    Input[".xml File"]
    LoadXml["XmlDocument.Load(input)"]
    XmlDoc["XmlDocument object"]
    OpenOutput["File.OpenWrite(outputPath)"]
    WriteBxm["XmlBin.Write(stream, doc)"]
    Output[".bxm File"]
    
    Input --> LoadXml
    LoadXml --> XmlDoc
    XmlDoc --> OpenOutput
    OpenOutput --> WriteBxm
    WriteBxm --> Output
```

Binary XML conversions use the `XmlBin` class:
- **BXM → XML**: `XmlBin.Read()` deserializes binary to `XmlDocument`, then standard XML save
- **XML → BXM**: `XmlDocument.Load()` reads XML, then `XmlBin.Write()` serializes to binary

Sources: [GBFRDataTools/Program.cs:662-714]()

## Command Reference

### b-convert

**Usage:**
```
GBFRDataTools.exe b-convert -i <input> [-o <output>]
```

**Options:**
- `-i, --input`: Input file path (required)
- `-o, --output`: Output file path (optional, auto-generated if omitted)

**Supported Conversions:**

| Input Extension | Output Format |
|-----------------|---------------|
| `.listb`, `.texb`, `.viewb`, `.prfb`, `.matb`, `.langb`, `.animb`, `.imageb` | `.yaml` |
| `.yaml` | `.xxxb` |
| `.wtb`, `.texture` | `.dds` |
| `.bxm` | `.xml` |
| `.xml` | `.bxm` |

**Examples:**
```bash
# UI binary to YAML
GBFRDataTools.exe b-convert -i ui/layouts/title/title.view.viewb

# YAML back to binary (specify correct extension in output)
GBFRDataTools.exe b-convert -i title.yaml -o title.view.viewb

# Texture to DDS
GBFRDataTools.exe b-convert -i ui/common/tex_common.wtb

# Binary XML to readable XML
GBFRDataTools.exe b-convert -i ba/ba0001/ba0001_socket.bxm
```

Sources: [GBFRDataTools/Program.cs:891-899]()

### tbl-to-sqlite

Converts game data tables to SQLite database.

**Usage:**
```
GBFRDataTools.exe tbl-to-sqlite -i <folder> -v <version> [-o <output>]
```

**Options:**
- `-i, --input`: Folder containing `.tbl` files (required)
- `-v, --version`: Game version string (e.g., "1.0.0", "1.3.1") (required)
- `-o, --output`: Output SQLite database path (optional, defaults to `db.sqlite` in parent folder)

**Process:**
1. Calls `GameDatabase.Load()` with input folder and version
2. Loads all `.tbl` files and corresponding `.headers` schemas
3. Creates `SQLiteExporter` instance
4. Calls `ExportTables()` to generate SQLite database
5. Looks for `ids.txt` in input folder for hash string resolution

**Output:**
- SQLite database file with all game tables
- Each `.tbl` file becomes a table in the database
- Column types mapped according to schema definitions

Sources: [GBFRDataTools/Program.cs:510-536](), [GBFRDataTools/Program.cs:915-927]()

### sqlite-to-tbl

Converts SQLite database back to game data tables.

**Usage:**
```
GBFRDataTools.exe sqlite-to-tbl -i <sqlite_file> -v <version> -o <output_folder>
```

**Options:**
- `-i, --input`: Input SQLite database file (required)
- `-v, --version`: Target game version (required)
- `-o, --output`: Output folder for `.tbl` files (required)

**Process:**
1. Creates `SQLiteImporter` with input database
2. Calls `Import()` to read all tables into `GameDatabase`
3. Calls `GameDatabase.SaveTo()` to generate `.tbl` files
4. Creates `ids.txt` with all encountered hash strings

**Output:**
- Folder containing `.tbl` files (one per table)
- `ids.txt` file with hash-to-string mappings
- Required for proper loading of converted tables

Sources: [GBFRDataTools/Program.cs:538-566](), [GBFRDataTools/Program.cs:901-913]()

### tex-to-dds

Dedicated texture conversion command (alternative to `b-convert` for batch operations).

**Usage:**
```
GBFRDataTools.exe tex-to-dds -i <input> [-o <output>]
```

**Options:**
- `-i, --input`: Input file or folder (required)
- `-o, --output`: Output file path (optional)

**Behavior:**
- **File input**: Converts single texture file
- **Folder input**: Recursively converts all `.wtb`, `.tex`, and `.texture` files

Sources: [GBFRDataTools/Program.cs:568-583](), [GBFRDataTools/Program.cs:929-937]()

### bxm-to-xml

**Usage:**
```
GBFRDataTools.exe bxm-to-xml -i <input> [-o <output>]
```

**Options:**
- `-i, --input`: Input `.bxm` file or folder (required)
- `-o, --output`: Output `.xml` file path (optional)

**Behavior:**
- **File input**: Converts single `.bxm` file
- **Folder input**: Recursively converts all `.bxm` files

Sources: [GBFRDataTools/Program.cs:585-600](), [GBFRDataTools/Program.cs:939-947]()

### xml-to-bxm

**Usage:**
```
GBFRDataTools.exe xml-to-bxm -i <input> [-o <output>]
```

**Options:**
- `-i, --input`: Input `.xml` file or folder (required)
- `-o, --output`: Output `.bxm` file path (optional)

**Behavior:**
- **File input**: Converts single `.xml` file
- **Folder input**: Converts all `.xml` files in folder (non-recursive)

Sources: [GBFRDataTools/Program.cs:602-617](), [GBFRDataTools/Program.cs:949-957]()

## Batch Conversion Scripts

The tool includes batch scripts for drag-and-drop table conversion:

### tbl_sqlite_converter.bat

Handles bidirectional conversion between `.tbl` files and SQLite:
- **Drop folder containing .tbl files**: Creates SQLite database
- **Drop .sqlite file**: Extracts to `.tbl` files in new folder

### tbl_sqlite_converter_db.bat

Alternative batch script with same functionality.

**Requirements:**
- Scripts must be in same directory as `GBFRDataTools.exe`
- Scripts are automatically copied to output directory during build

Sources: [GBFRDataTools/GBFRDataTools.csproj:44-52]()

## Output File Naming Conventions

| Conversion | Output Pattern | Notes |
|------------|----------------|-------|
| `.xxxb` → `.yaml` | `input.yaml` | Replaces extension |
| `.yaml` → `.xxxb` | `input.xxxb` | Must manually rename to correct extension (e.g., `.view.viewb`) |
| `.wtb` → `.dds` (single) | `input.dds` | Single texture in container |
| `.wtb` → `.dds` (multiple) | `input_0.dds`, `input_1.dds`, ... | Multiple textures in container |
| `.bxm` → `.xml` | `input.xml` | Replaces extension |
| `.xml` → `.bxm` | `input.bxm` | Replaces extension |
| `.tbl` folder → `.sqlite` | `db.sqlite` | In parent folder of input |
| `.sqlite` → `.tbl` folder | User-specified folder | Must provide output path |
| `.texb` sprites | `input_name/sprite_name.png` | Folder created for sprite PNGs |

Sources: [GBFRDataTools/Program.cs:425-426](), [GBFRDataTools/Program.cs:482-483](), [GBFRDataTools/Program.cs:640-651](), [GBFRDataTools/Program.cs:674-675](), [GBFRDataTools/Program.cs:699-700](), [GBFRDataTools/Program.cs:527-528]()

## Error Handling

All conversion commands implement error handling:

### Common Error Types

| Error Type | Handling | Console Output |
|------------|----------|----------------|
| Invalid extension | Skip file | `"Skipping {input} - extension is not {expected}"` |
| Parse failure | Skip file, report error | `"Unable to convert {input} - {exception}"` |
| Missing file | Throw exception | `"ERROR: {input} does not exist"` |
| Write failure | Throw exception | `"ERROR: {message}"` |

### Error Reporting Pattern

All conversion methods wrap file operations in try-catch blocks:

```csharp
try
{
    // Conversion logic
}
catch (Exception e)
{
    Console.WriteLine($"ERROR: {e.Message}");
}
```

For batch operations (folder input), errors on individual files do not stop processing of remaining files.

Sources: [GBFRDataTools/Program.cs:504-507](), [GBFRDataTools/Program.cs:656-659](), [GBFRDataTools/Program.cs:682-685](), [GBFRDataTools/Program.cs:710-713]()

## Format-Specific Details

For in-depth documentation on structure and properties:

- **UI Binary Formats**: See [UI Binary Formats](#6.1) for component types, property structures, and YAML representation
- **Texture Formats**: See [Texture Formats](#6.2) for `TextureBin` structure, DDS conversion, and compression formats  
- **Binary XML Format**: See [Binary XML Format](#6.3) for binary structure and XML schema
- **Database Tables**: See [SQLite Conversion](#5.2) for type mappings and schema handling
- **FSM Files**: See [FSM Parsing and Serialization](#8.3) for MessagePack handling and JSON representation

---

