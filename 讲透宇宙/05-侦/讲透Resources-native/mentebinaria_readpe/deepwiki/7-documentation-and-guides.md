<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 7 Documentation and Guides · fetched 2026-11-16 -->

# Documentation and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/fdl-1.3.xml](doc/fdl-1.3.xml)
- [doc/manpages/ofs2rva.1](doc/manpages/ofs2rva.1)
- [doc/manpages/pedis.1](doc/manpages/pedis.1)
- [doc/manpages/pehash.1](doc/manpages/pehash.1)
- [doc/manpages/peldd.1](doc/manpages/peldd.1)
- [doc/manpages/pepack.1](doc/manpages/pepack.1)
- [doc/manpages/peres.1](doc/manpages/peres.1)
- [doc/manpages/pescan.1](doc/manpages/pescan.1)
- [doc/manpages/pesec.1](doc/manpages/pesec.1)
- [doc/manpages/pestr.1](doc/manpages/pestr.1)
- [doc/manpages/readpe.1](doc/manpages/readpe.1)
- [doc/manpages/rva2ofs.1](doc/manpages/rva2ofs.1)

</details>



This section provides comprehensive reference documentation for the readpe PE analysis toolkit, including manual pages for all command-line tools, installation procedures, and usage examples. The documentation is organized to support both new users getting started with the toolkit and experienced users seeking detailed reference information.

For detailed information about individual tool manual pages and command-line options, see [Manual Pages](#7.1). For installation procedures, dependencies, and platform-specific setup instructions, see [Installation and Setup](#7.2).

## Documentation Structure

The readpe toolkit provides multiple forms of documentation to support different user needs and workflows. The documentation system is designed around three primary components: manual pages for command-line reference, installation guides for system setup, and inline help for immediate assistance.

```mermaid
graph TB
    subgraph "Documentation Root"
        doc["doc/"]
    end
    
    subgraph "Manual Pages"
        manpages["doc/manpages/"]
        readpe_man["readpe.1"]
        pehash_man["pehash.1"]
        pescan_man["pescan.1"]
        pesec_man["pesec.1"]
        pedis_man["pedis.1"]
        pestr_man["pestr.1"]
        peres_man["peres.1"]
        pepack_man["pepack.1"]
        peldd_man["peldd.1"]
        rva2ofs_man["rva2ofs.1"]
        ofs2rva_man["ofs2rva.1"]
    end
    
    subgraph "License Documentation"
        fdl["fdl-1.3.xml"]
    end
    
    subgraph "Executable Tools"
        src_readpe["src/readpe.c"]
        src_pehash["src/pehash.c"]
        src_pescan["src/pescan.c"]
        src_pesec["src/pesec.c"]
        src_pedis["src/pedis.c"]
        src_pestr["src/pestr.c"]
        src_peres["src/peres.c"]
        src_pepack["src/pepack.c"]
        src_peldd["src/peldd.c"]
        src_rva2ofs["src/rva2ofs.c"]
        src_ofs2rva["src/ofs2rva.c"]
    end
    
    doc --> manpages
    doc --> fdl
    manpages --> readpe_man
    manpages --> pehash_man
    manpages --> pescan_man
    manpages --> pesec_man
    manpages --> pedis_man
    manpages --> pestr_man
    manpages --> peres_man
    manpages --> pepack_man
    manpages --> peldd_man
    manpages --> rva2ofs_man
    manpages --> ofs2rva_man
    
    readpe_man -.-> src_readpe
    pehash_man -.-> src_pehash
    pescan_man -.-> src_pescan
    pesec_man -.-> src_pesec
    pedis_man -.-> src_pedis
    pestr_man -.-> src_pestr
    peres_man -.-> src_peres
    pepack_man -.-> src_pepack
    peldd_man -.-> src_peldd
    rva2ofs_man -.-> src_rva2ofs
    ofs2rva_man -.-> src_ofs2rva
```

Sources: [doc/manpages/readpe.1:1-80](), [doc/manpages/pehash.1:1-62](), [doc/manpages/pescan.1:1-47](), [doc/manpages/pesec.1:1-50](), [doc/manpages/pedis.1:1-85](), [doc/manpages/pestr.1:1-50](), [doc/manpages/peres.1:1-62](), [doc/manpages/pepack.1:1-47](), [doc/manpages/peldd.1:1-46](), [doc/manpages/rva2ofs.1:1-44](), [doc/manpages/ofs2rva.1:1-44](), [doc/fdl-1.3.xml:1-560]()

## Manual Page Organization

The manual pages follow standard Unix manual page conventions and are organized by tool functionality. Each manual page provides comprehensive documentation including synopsis, description, options, examples, and cross-references to related tools.

| Tool | Manual Page | Primary Function | Key Options |
|------|-------------|------------------|-------------|
| `readpe` | [doc/manpages/readpe.1]() | Display PE file information | `-A`, `-H`, `-S`, `-f`, `-d`, `-h`, `-i`, `-e` |
| `pehash` | [doc/manpages/pehash.1]() | Calculate PE file hashes | `-a`, `-c`, `-f`, `-h`, `-s`, `--section-index` |
| `pescan` | [doc/manpages/pescan.1]() | Identify suspicious characteristics | `-f`, `-v` |
| `pesec` | [doc/manpages/pesec.1]() | Check security features | `-f`, `-c`, `-o` |
| `pedis` | [doc/manpages/pedis.1]() | Disassemble PE sections | `--att`, `-e`, `-f`, `-m`, `-i`, `-n`, `-o`, `-r`, `-s` |
| `pestr` | [doc/manpages/pestr.1]() | Extract strings | `-n`, `-o`, `-s` |
| `peres` | [doc/manpages/peres.1]() | Analyze resources | `-a`, `-f`, `-i`, `-x`, `-s`, `-v` |
| `pepack` | [doc/manpages/pepack.1]() | Detect packers | `-d`, `-f` |
| `peldd` | [doc/manpages/peldd.1]() | Show library dependencies | `-f`, `-v` |
| `rva2ofs` | [doc/manpages/rva2ofs.1]() | Convert RVA to offset | None (positional arguments) |
| `ofs2rva` | [doc/manpages/ofs2rva.1]() | Convert offset to RVA | None (positional arguments) |

## Tool Relationships and Cross-References

The manual pages maintain extensive cross-references through their `SEE ALSO` sections, creating a comprehensive reference network for related functionality.

```mermaid
graph LR
    subgraph "Primary Analysis Tools"
        readpe["readpe"]
        pehash["pehash"]
        pescan["pescan"]
        pesec["pesec"]
    end
    
    subgraph "Specialized Analysis"
        pedis["pedis"]
        pestr["pestr"]
        peres["peres"]
        pepack["pepack"]
        peldd["peldd"]
    end
    
    subgraph "Address Utilities"
        rva2ofs["rva2ofs"]
        ofs2rva["ofs2rva"]
    end
    
    subgraph "Common Features"
        format_support["Format Support<br/>text|csv|xml|html"]
        version_info["Version Info<br/>-V, --version"]
        help_system["Help System<br/>--help"]
    end
    
    readpe --> format_support
    pehash --> format_support
    pescan --> format_support
    pesec --> format_support
    pedis --> format_support
    peres --> format_support
    pepack --> format_support
    peldd --> format_support
    
    readpe --> version_info
    pehash --> version_info
    pescan --> version_info
    pesec --> version_info
    pedis --> version_info
    pestr --> version_info
    peres --> version_info
    pepack --> version_info
    peldd --> version_info
    rva2ofs --> version_info
    ofs2rva --> version_info
    
    readpe --> help_system
    pehash --> help_system
    pescan --> help_system
    pesec --> help_system
    pedis --> help_system
    pestr --> help_system
    peres --> help_system
    pepack --> help_system
    peldd --> help_system
    rva2ofs --> help_system
    ofs2rva --> help_system
    
    rva2ofs -.-> ofs2rva
    ofs2rva -.-> rva2ofs
```

Sources: [doc/manpages/readpe.1:75](), [doc/manpages/pehash.1:57](), [doc/manpages/pescan.1:42](), [doc/manpages/pesec.1:45](), [doc/manpages/pedis.1:80](), [doc/manpages/pestr.1:45](), [doc/manpages/peres.1:57](), [doc/manpages/pepack.1:42](), [doc/manpages/peldd.1:41](), [doc/manpages/rva2ofs.1:36](), [doc/manpages/ofs2rva.1:36]()

## Common Documentation Patterns

All manual pages follow consistent formatting and content patterns that enhance usability and maintainability:

### Standard Sections
- **NAME**: Brief tool description
- **SYNOPSIS**: Command-line syntax
- **DESCRIPTION**: Detailed functionality explanation
- **OPTIONS**: Complete option reference with descriptions
- **EXAMPLES**: Practical usage demonstrations
- **REPORTING BUGS**: Bug reporting instructions pointing to GitHub issues
- **SEE ALSO**: Cross-references to related tools
- **COPYRIGHT**: License information (GPLv2+)

### Version and Help Options
Every tool provides standard options for version information (`-V`, `--version`) and help display (`--help`), ensuring consistent user experience across the toolkit.

### Output Format Support
Most analysis tools support multiple output formats through the `-f, --format <text|csv|xml|html>` option, enabling integration with various analysis workflows and automation systems.

### Example Usage Patterns
Manual pages include practical examples using common PE files like `putty.exe`, `calc.exe`, and `cards.dll` to demonstrate typical usage scenarios.

Sources: [doc/manpages/readpe.1:16-80](), [doc/manpages/pehash.1:15-62](), [doc/manpages/pescan.1:16-47](), [doc/manpages/pesec.1:15-50](), [doc/manpages/pedis.1:16-85](), [doc/manpages/pestr.1:15-50](), [doc/manpages/peres.1:15-62](), [doc/manpages/pepack.1:16-47](), [doc/manpages/peldd.1:15-46](), [doc/manpages/rva2ofs.1:18-44](), [doc/manpages/ofs2rva.1:17-44]()

## License Documentation

The toolkit includes comprehensive license documentation through the GNU Free Documentation License (FDL) version 1.3, stored in [doc/fdl-1.3.xml](), which governs the distribution and modification of the documentation itself. The software components are licensed under GPLv2+ as indicated in each manual page's copyright section.

Sources: [doc/fdl-1.3.xml:1-560](), [doc/manpages/readpe.1:78-80](), [doc/manpages/pehash.1:60-62]()

---

