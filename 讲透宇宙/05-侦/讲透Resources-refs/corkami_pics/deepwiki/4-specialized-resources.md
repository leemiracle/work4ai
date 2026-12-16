<!-- source: DeepWiki mcp.deepwiki.com · repo corkami/pics · page 4 Specialized Resources · fetched 2026-11-16 -->

# Specialized Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/dolhdr.png](binary/dolhdr.png)
- [binary/gif87.png](binary/gif87.png)
- [binary/gif89.png](binary/gif89.png)
- [binary/pngplus.png](binary/pngplus.png)
- [binary/ttf-loca1.png](binary/ttf-loca1.png)
- [binary/ttf-loca2.png](binary/ttf-loca2.png)
- [binary/uf2.png](binary/uf2.png)
- [binary/woff.png](binary/woff.png)
- [binary/woff2.png](binary/woff2.png)

</details>



This page describes specialized binary format visualizations and explanations provided in the repository that don't fit cleanly into the main binary format categories. These resources cover less common but important file formats used in specific domains such as gaming consoles, microcontrollers, and web fonts. For general binary file format documentation, see [Binary File Formats](#2).

## Overview of Specialized Format Resources

The repository contains visual resources for several specialized binary formats, organized by their application domain:

| Format | Description | Domain | Key Features |
|--------|-------------|--------|--------------|
| UF2 | USB Flashing Format | Microcontrollers | Designed for flashing microcontrollers from USB drives |
| DOL | Dolphin Executable | GameCube/Wii | Nintendo GameCube and Wii executable format |
| GIF87a | Graphics Interchange Format | Images | Original GIF standard from 1987 |
| GIF89a | Graphics Interchange Format | Images | Extended GIF standard from 1989 with animation support |
| TTF (loca) | TrueType Font location table | Typography | Maps glyph indices to locations |
| WOFF2 | Web Open Font Format 2 | Web Typography | Compressed font format for web use |

Sources: `binary/uf2.png`, `binary/dolhdr.png`, `binary/gif87.png`, `binary/gif89.png`, `binary/ttf-loca1.png`, `binary/ttf-loca2.png`, `binary/woff2.png`

## Format Organization

### Format Taxonomy

```mermaid
graph TD
    SR["Specialized Resources"] --> MC["Microcontroller Formats"]
    SR --> GC["Game Console Formats"]
    SR --> IF["Image Formats"]
    SR --> FF["Font Formats"]
    
    MC --> UF2["UF2 - USB Flashing Format"]
    GC --> DOL["DOL - Dolphin Executable"]
    IF --> GIF87["GIF87a - Original GIF"]
    IF --> GIF89["GIF89a - Extended GIF"]
    FF --> TTF_LOCA["TTF loca table - Glyph locations"]
    FF --> WOFF2["WOFF2 - Web Open Font Format 2"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: `binary/uf2.png`, `binary/dolhdr.png`, `binary/gif87.png`, `binary/gif89.png`, `binary/ttf-loca1.png`, `binary/ttf-loca2.png`, `binary/woff2.png`

### Format Relationships and Applications

```mermaid
graph LR
    subgraph "Domain Space"
        Web["Web Development"]
        Games["Game Development"]
        IoT["IoT & Embedded"]
        Graphics["Graphics Processing"]
    end
    
    subgraph "Format Space"
        UF2["UF2 Format"]
        DOL["DOL Format"]
        GIF87a["GIF87a Format"]
        GIF89a["GIF89a Format"]
        TTF_loca["TTF loca table"]
        WOFF2["WOFF2 Format"]
    end
    
    Web --> WOFF2
    Web --> GIF89a
    Games --> DOL
    Games --> GIF89a
    IoT --> UF2
    Graphics --> GIF87a
    Graphics --> GIF89a
    
    WOFF2 --> TTF_loca
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: `binary/uf2.png`, `binary/dolhdr.png`, `binary/gif87.png`, `binary/gif89.png`, `binary/ttf-loca1.png`, `binary/ttf-loca2.png`, `binary/woff2.png`

## Microcontroller Formats

### UF2 (USB Flashing Format)

UF2 is a file format developed by Microsoft for PXT (Programming Experience Toolkit), designed to flash microcontrollers via USB drives. The format is specifically designed to be simple and robust, allowing for easy flashing by dragging and dropping files onto mounted USB drives.

#### UF2 Block Structure

```mermaid
graph LR
    subgraph "UF2 Block (512 bytes)"
        UF2_MAGIC1["Magic Number 1 (32 bits)"]
        UF2_FLAGS["Flags (32 bits)"]
        UF2_ADDR["Target Address (32 bits)"]
        UF2_SIZE["Payload Size (32 bits)"]
        UF2_BLOCK["Block Number (32 bits)"]
        UF2_NUMBLOCKS["Total Blocks (32 bits)"]
        UF2_FILEID["File Size/Family ID (32 bits)"]
        UF2_DATA["Data (476 bytes)"]
        UF2_MAGIC2["Magic Number 2 (32 bits)"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

UF2 is designed with simple requirements:
- No special drivers needed
- Works even with limited bootloaders
- Safe and robust against partial flashing
- Identifiable file format
- Extensible for various microcontroller families

Sources: `binary/uf2.png`

## Game Console Formats

### DOL (Dolphin Executable)

DOL is the main executable format for Nintendo GameCube and Wii consoles. Named after the codename for the GameCube ("Dolphin"), this format contains code and data sections that are loaded into memory by the console's operating system.

#### DOL Header Structure

```mermaid
graph TD
    subgraph "DOL Header"
        DOL_TEXT_OFFSET["Text Section Offsets (7 × 32 bits)"]
        DOL_DATA_OFFSET["Data Section Offsets (11 × 32 bits)"]
        DOL_TEXT_ADDR["Text Section Addresses (7 × 32 bits)"]
        DOL_DATA_ADDR["Data Section Addresses (11 × 32 bits)"]
        DOL_TEXT_SIZE["Text Section Sizes (7 × 32 bits)"]
        DOL_DATA_SIZE["Data Section Sizes (11 × 32 bits)"]
        DOL_BSS_ADDR["BSS Address (32 bits)"]
        DOL_BSS_SIZE["BSS Size (32 bits)"]
        DOL_ENTRY["Entry Point (32 bits)"]
        DOL_PADDING["Padding (32 bits)"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Key features of the DOL format:
- No compression
- Multiple text (code) and data sections
- BSS (uninitialized data) section information
- Fixed header size of 256 bytes
- Flat memory model with absolute addressing

Sources: `binary/dolhdr.png`

## Image Formats

### GIF Format Evolution: GIF87a and GIF89a

The Graphics Interchange Format (GIF) was developed by CompuServe in 1987. The format evolved from GIF87a to GIF89a, adding support for animation, transparency, and other features.

#### Comparison of GIF87a vs GIF89a

| Feature | GIF87a | GIF89a |
|---------|--------|--------|
| Basic structure | Header, Logical Screen Descriptor, Global Color Table, Image Data | Same as GIF87a |
| Animation | Not supported | Supported through multiple image blocks with timing |
| Transparency | Not supported | Supported through transparency index |
| Extensions | Limited | Application Extensions, Comment Extensions, etc. |
| Interlacing | Supported | Supported |
| Year introduced | 1987 | 1989 |

#### GIF Structure Overview

```mermaid
graph TD
    subgraph "GIF File Structure"
        GIF_HEADER["Header ('GIF87a'/'GIF89a')"]
        GIF_LSD["Logical Screen Descriptor"]
        GIF_GCT["Global Color Table (optional)"]
        
        subgraph "Blocks (repeated)"
            GIF_EXT["Extensions (89a only)"]
            GIF_ID["Image Descriptor"]
            GIF_LCT["Local Color Table (optional)"]
            GIF_DATA["Image Data"]
        end
        
        GIF_TERM["Terminator (0x3B)"]
    end
    
    GIF_HEADER --> GIF_LSD
    GIF_LSD --> GIF_GCT
    GIF_GCT --> GIF_EXT
    GIF_EXT --> GIF_ID
    GIF_ID --> GIF_LCT
    GIF_LCT --> GIF_DATA
    GIF_DATA --> GIF_EXT
    GIF_DATA --> GIF_TERM
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: `binary/gif87.png`, `binary/gif89.png`

## Font Formats

### TTF (TrueType Font) Location Table

The 'loca' table in TrueType fonts maps glyph indices to their locations in the 'glyf' table. This critical table enables the font renderer to quickly locate each glyph's data.

#### TTF loca Table Formats

The loca table comes in two formats:

1. **Short format**: Offsets stored as 16-bit values (multiplied by 2)
2. **Long format**: Offsets stored as 32-bit values

The format used is specified in the 'head' table's indexToLocFormat field.

```mermaid
graph TD
    subgraph "TTF Font Structure"
        TTF_HEAD["head Table (Font Header)"]
        TTF_MAXP["maxp Table (Maximum Profile)"]
        TTF_LOCA["loca Table (Index to Location)"]
        TTF_GLYF["glyf Table (Glyph Data)"]
        
        TTF_HEAD -->|"indexToLocFormat"| TTF_LOCA
        TTF_MAXP -->|"numGlyphs"| TTF_LOCA
        TTF_LOCA -->|"maps glyph indices to offsets"| TTF_GLYF
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: `binary/ttf-loca1.png`, `binary/ttf-loca2.png`

### WOFF2 (Web Open Font Format 2)

WOFF2 is a highly optimized web font format that offers significant compression advantages over its predecessor WOFF and the original font formats (TTF/OTF).

#### WOFF2 Structure

```mermaid
graph TD
    subgraph "WOFF2 File Structure"
        WOFF2_SIG["Signature (4 bytes: 'wOF2')"]
        WOFF2_FLAVOR["Flavor (4 bytes)"]
        WOFF2_LENGTH["Total Length (4 bytes)"]
        WOFF2_TABLES["Number of Tables (2 bytes)"]
        WOFF2_RESERVED["Reserved (2 bytes)"]
        WOFF2_TOTCOMP["Total Compressed Size (4 bytes)"]
        WOFF2_META["Metadata (offset, length, compression)"]
        WOFF2_PRIV["Private Data (offset, length)"]
        WOFF2_TABLEDATA["Table Directory"]
        WOFF2_COMPDATA["Compressed Font Data"]
        WOFF2_EXTDATA["Extended Metadata"]
    end
    
    WOFF2_SIG --> WOFF2_FLAVOR
    WOFF2_FLAVOR --> WOFF2_LENGTH
    WOFF2_LENGTH --> WOFF2_TABLES
    WOFF2_TABLES --> WOFF2_RESERVED
    WOFF2_RESERVED --> WOFF2_TOTCOMP
    WOFF2_TOTCOMP --> WOFF2_META
    WOFF2_META --> WOFF2_PRIV
    WOFF2_PRIV --> WOFF2_TABLEDATA
    WOFF2_TABLEDATA --> WOFF2_COMPDATA
    WOFF2_COMPDATA --> WOFF2_EXTDATA
    
    classDef default stroke:#333,stroke-width:1px;
```

Key WOFF2 features:
- Uses Brotli compression algorithm
- Typically 30-50% smaller than WOFF1
- Special table transformations for additional compression
- Support for font collections (TTC)
- Metadata for licensing and attribution

Sources: `binary/woff2.png`

## Integration with Main Repository Content

These specialized resources complement the main file format documentation provided elsewhere in the repository. The visualizations follow the same design principles and layout conventions as the primary binary format documentation, ensuring consistency across all visual resources.

```mermaid
graph LR
    subgraph "Repository Structure"
        MAIN["Main Documentation"]
        BASIC["Computing Basics (#2.1)"]
        EXE["Executable Formats (#2.2)"]
        IMG["Image Formats (#2.3)"]
        ARCH["Archive Formats (#2.4)"]
        CHAR["Character Sets (#2.5)"]
        SPEC["Specialized Resources (#4)"]
    end
    
    MAIN --> BASIC
    MAIN --> EXE
    MAIN --> IMG
    MAIN --> ARCH
    MAIN --> CHAR
    MAIN --> SPEC
    
    SPEC -->|"Relates to"| EXE
    SPEC -->|"Relates to"| IMG
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: Repository system analysis information provided.

## Usage Considerations

These specialized formats are documented to assist developers working in specific domains:

1. **Embedded systems developers** can use the UF2 documentation to understand how to build firmware update files.

2. **Game developers and console homebrew creators** can use the DOL documentation to understand Nintendo GameCube/Wii executable structure.

3. **Web developers** can leverage the GIF and WOFF2 documentation to optimize web assets and understand format limitations.

4. **Font developers** can use TTF loca table documentation to debug font issues or create custom font tools.

Each format documentation provides sufficient detail to understand the binary structure while focusing on the most important aspects relevant to developers working with these files.