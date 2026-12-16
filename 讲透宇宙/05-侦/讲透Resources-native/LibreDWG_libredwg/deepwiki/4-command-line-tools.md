<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 4 Command-line Tools · fetched 2026-11-16 -->

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [examples/Makefile.am](examples/Makefile.am)
- [examples/dwgfuzz.c](examples/dwgfuzz.c)
- [programs/Makefile.am](programs/Makefile.am)
- [programs/dwg2SVG.1](programs/dwg2SVG.1)
- [programs/dwg2SVG.c](programs/dwg2SVG.c)
- [programs/dwg2dxf.1](programs/dwg2dxf.1)
- [programs/dwg2dxf.c](programs/dwg2dxf.c)
- [programs/dwg2ps.1](programs/dwg2ps.1)
- [programs/dwg2ps.c](programs/dwg2ps.c)
- [programs/dwgbmp.1](programs/dwgbmp.1)
- [programs/dwgbmp.c](programs/dwgbmp.c)
- [programs/dwggrep.1](programs/dwggrep.1)
- [programs/dwglayers.1](programs/dwglayers.1)
- [programs/dwglayers.c](programs/dwglayers.c)
- [programs/dwgread.1](programs/dwgread.1)
- [programs/dwgread.c](programs/dwgread.c)
- [programs/dwgrewrite.1](programs/dwgrewrite.1)
- [programs/dwgrewrite.c](programs/dwgrewrite.c)
- [programs/dwgwrite.1](programs/dwgwrite.1)
- [programs/dwgwrite.c](programs/dwgwrite.c)
- [programs/dxf2dwg.1](programs/dxf2dwg.1)
- [programs/dxf2dwg.c](programs/dxf2dwg.c)
- [programs/dxfwrite.c](programs/dxfwrite.c)
- [src/Makefile.am](src/Makefile.am)

</details>



LibreDWG provides a comprehensive set of command-line utilities for working with DWG files. These tools enable various operations such as format conversion, file inspection, layer listing, and thumbnail extraction. This page documents the available tools, their options, and usage patterns.

## Overview of Available Tools

LibreDWG's command-line tools are categorized by their primary functions. Most of these tools are defined in the `programs/` directory and are linked against the core `libredwg.la` library.

```mermaid
graph TD
    subgraph "Format Conversion [Child 4.1]"
        dwg2dxf["dwg2dxf\nDWG → DXF/DXFB"]
        dwg2SVG["dwg2SVG\nDWG → SVG"]
        dwg2ps["dwg2ps\nDWG → PostScript"]
        dxf2dwg["dxf2dwg\nDXF → DWG"]
        dwgwrite["dwgwrite\nJSON/DXF → DWG"]
        dwgrewrite["dwgrewrite\nVersion converter"]
    end
    subgraph "Analysis & Inspection [Child 4.2]"
        dwgread["dwgread\nGeneral-purpose reader"]
        dwglayers["dwglayers\nLayer listing"]
        dwggrep["dwggrep\nPattern search"]
        dwgfilter["dwgfilter\njq-based JSON query"]
        dwgbmp["dwgbmp\nThumbnail extractor"]
        dwgadd["dwgadd\nProgrammatic creation"]
    end
    
    DWG((DWG Files)) --> dwg2dxf
    DWG --> dwg2SVG
    DWG --> dwg2ps
    DWG --> dwgread
    DWG --> dwglayers
    DWG --> dwggrep
    DWG --> dwgbmp
    DWG --> dwgrewrite
    
    dwg2dxf --> DXF((DXF Files))
    dwg2SVG --> SVG((SVG Files))
    dwg2ps --> PS((PS Files))
    
    dwgread --> Various["Various\nOutput Formats"]
    
    DXF --> dxf2dwg
    DXF --> dwgwrite
    JSON((JSON Files)) --> dwgwrite
    
    dxf2dwg --> DWG
    dwgwrite --> DWG
    dwgrewrite --> DWG
```

Sources: [programs/Makefile.am:25-65](), [examples/Makefile.am:26-29](), [programs/dwgread.c:13-22](), [programs/dwgwrite.c:13-15](), [programs/dwg2dxf.c:13-18]()

## Common Command-Line Interface Pattern

Most LibreDWG tools follow a consistent interface pattern using `getopt` or `getopt_long` to handle standard options across the suite.

| Option | Description |
|--------|-------------|
| `-v[0-9]`, `--verbose [0-9]` | Set verbosity level (0-9) |
| `--as rNNNN` | Specify output DWG version (e.g., r14, r2000) |
| `-o outfile`, `--file` | Specify output file path |
| `-y`, `--overwrite` | Overwrite existing files without asking |
| `-h`, `--help` | Display help information |
| `--version` | Display version information |

Sources: [programs/dwgread.c:126-130](), [programs/dwgwrite.c:198-203](), [programs/dwg2dxf.c:125-131](), [programs/dwgrewrite.c:168-172]()

## Format Conversion Tools

These tools handle the transformation of data between binary DWG, ASCII/Binary DXF, and other vector or data interchange formats.

- **dwgread**: A general-purpose reader that can output to DXF, DXFB, JSON, minJSON, and GeoJSON [programs/dwgread.c:186-224]().
- **dwgwrite**: Creates a DWG from DXF, DXFB, or JSON inputs [programs/dwgwrite.c:40-45]().
- **dwg2dxf**: Specifically optimized for DWG to DXF/DXFB conversion with a `--minimal` mode for stripped-down headers [programs/dwg2dxf.c:79-81]().
- **dwg2SVG**: Converts 2D geometry to Scalable Vector Graphics, handling coordinate transformations via `transform_X` and `transform_Y` [programs/dwg2SVG.c:115-124]().
- **dwgrewrite**: Performs a round-trip (read then write) to change the DWG version [programs/dwgrewrite.c:13-19]().

For detailed usage and format-specific options, see [Format Conversion Tools](#4.1).

Sources: [programs/dwgread.c:37-45](), [programs/dwgwrite.c:34-45](), [programs/dwg2dxf.c:33-40](), [programs/dwg2SVG.c:54-62](), [programs/dwgrewrite.c:31-34]()

## Analysis and Inspection Tools

These utilities are designed for querying DWG internal structures, extracting metadata, or programmatic generation.

- **dwglayers**: Iterates through the `LAYER_CONTROL` object to list all layers and their states (frozen, locked, off) [programs/dwglayers.c:153-175]().
- **dwggrep**: Uses PCRE2 to perform regex searches across entity text values and DXF group codes [programs/dwggrep.c:50-52]().
- **dwgfilter**: A shell wrapper around `dwgread -O json` and `jq` for advanced structural queries [programs/Makefile.am:30-33]().
- **dwgbmp**: Extracts the binary thumbnail (BMP/WMF) stored in the DWG header [programs/dwgbmp.c:15-22]().
- **dwgadd**: A tool for creating DWG files from a simple command-based script format [examples/Makefile.am:26-27]().

For details on inspection and metadata extraction, see [Analysis and Inspection Tools](#4.2).

Sources: [programs/dwglayers.c:85-88](), [programs/dwgbmp.c:46-47](), [programs/Makefile.am:45-52](), [examples/dwgadd.c:37]()

## Implementation Architecture

The CLI tools bridge the "Natural Language Space" of user commands to the "Code Entity Space" of the LibreDWG library.

```mermaid
classDiagram
    class Tool_Main {
        +main(argc, argv)
        +parse_options()
    }
    class Bit_Chain {
        +unsigned char* chain
        +size_t size
        +Dwg_Version_Type version
    }
    class Dwg_Data {
        +Dwg_Header header
        +Dwg_Object* object
        +BITCODE_BL num_objects
    }
    class Libredwg_API {
        +dwg_read_file(char* filename, Dwg_Data* dwg)
        +dwg_write_file(char* filename, Dwg_Data* dwg)
        +dwg_decode(Bit_Chain* dat, Dwg_Data* dwg)
        +dwg_encode(Dwg_Data* dwg, Bit_Chain* dat)
    }

    Tool_Main ..> Libredwg_API : calls
    Libredwg_API ..> Dwg_Data : populates/serializes
    Libredwg_API ..> Bit_Chain : uses for bitstream
```

Sources: [programs/dwgread.c:114-118](), [programs/dwgwrite.c:126-128](), [programs/dwgrewrite.c:100-102](), [src/dwg.c:1-10]()

## Build and Packaging

The tools are defined in `programs/Makefile.am` and `examples/Makefile.am`. Most tools are installed into the binary directory (`bin_PROGRAMS`), while some experimental or fuzzing tools remain in the build tree (`noinst_PROGRAMS` or `check_PROGRAMS`).

- **Man Pages**: Automated generation of man pages is supported via `help2man` [programs/Makefile.am:135-139]().
- **Fuzzing**: Several tools include AFL (American Fuzzy Lop) persistent loops for security testing [programs/dwgwrite.c:118-125](), [programs/dwgrewrite.c:92-96]().

Sources: [programs/Makefile.am:25-34](), [programs/Makefile.am:113-117](), [examples/Makefile.am:25-29]()

---

