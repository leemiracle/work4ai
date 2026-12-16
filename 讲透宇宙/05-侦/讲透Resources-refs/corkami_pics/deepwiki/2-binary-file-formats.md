<!-- source: DeepWiki mcp.deepwiki.com · repo corkami/pics · page 2 Binary File Formats · fetched 2026-11-16 -->

# Binary File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/README.html](binary/README.html)
- [binary/README.md](binary/README.md)
- [binary/bpg.png](binary/bpg.png)
- [binary/bplist.png](binary/bplist.png)
- [binary/pics.html](binary/pics.html)
- [binary/pics.md](binary/pics.md)
- [binary/weird/polymock.png](binary/weird/polymock.png)
- [binary/weird/unidoom.png](binary/weird/unidoom.png)
- [binary/weird/zippng.png](binary/weird/zippng.png)

</details>



This page provides a comprehensive overview of the binary file formats section within the corkami/pics repository. The collection includes detailed visualizations, explanations, and diagrams of various binary file structures, character encodings, and computing basics. This is the most substantial component of the repository, serving as a valuable reference for understanding digital data structures.

For information about other visual resources like posters and tracings, see [Visual Resources](#3).

## Overview

The binary file formats documentation offers a structured approach to understanding how data is stored, processed, and interpreted in digital systems. The repository contains visual representations of file structures with detailed annotations, making it easier to comprehend complex binary formats.

```mermaid
graph TD
    BinaryFormats["Binary File Formats"] --> ComputingBasics["Computing Basics"]
    BinaryFormats --> CharSets["Character Sets & Encodings"]
    BinaryFormats --> FileFormats["File Formats"]
    BinaryFormats --> Educational["Educational 101 Series"]
    BinaryFormats --> Weird["Unusual Formats & Polyglots"]
    
    ComputingBasics --> Hex["Hexadecimal"]
    ComputingBasics --> Colors["Colors"]
    ComputingBasics --> Images["Image Fundamentals"]
    
    CharSets --> ASCII["ASCII (1967)"]
    CharSets --> CodePages["Code Pages"]
    CharSets --> EBCDIC["EBCDIC (1964)"]
    CharSets --> OtherEncodings["Other Encodings"]
    
    FileFormats --> Containers["Container Formats"]
    FileFormats --> Executables["Executable Formats"]
    FileFormats --> ImageFormats["Image Formats"]
    FileFormats --> Archives["Archive Formats"]
    FileFormats --> Documents["Document Formats"]
    FileFormats --> Sound["Sound Formats"]
    FileFormats --> Video["Video Formats"]
    FileFormats --> Other["Other Formats"]
    
    Educational --> PE101["PE 101"]
    Educational --> ELF101["ELF 101"]
    Educational --> OtherTutorials["Other Format Tutorials"]
    
    Weird --> Polyglots["File Polyglots"]
    Weird --> HashCollisions["Hash Collisions"]
    Weird --> OtherUnusual["Other Unusual Files"]
```

Diagram: Binary File Formats Organization

Sources: [binary/README.md](), [binary/pics.md]()

## Computing Basics

The repository begins with fundamental computing concepts that serve as building blocks for understanding more complex file formats.

### Hexadecimal and Colors

Hexadecimal notation is essential for representing binary data in a human-readable format, while understanding color representation is crucial for image and visual file formats.

Resources include:
- Hexadecimal visualization and explanation
- Color representation in digital systems
- Image format fundamentals
- Portable PixMap (PPM) format examples and explanations

Sources: [binary/README.md:1-11](), [binary/pics.md:1-14]()

### Character Sets and Encodings

Character encodings define how text is represented in binary form, forming the foundation of text-based data in computing.

```mermaid
graph LR
    CharEncodings["Character Encodings"] --> ASCII["ASCII (1967)"]
    CharEncodings --> CodePages["Code Pages"]
    CharEncodings --> EBCDIC["EBCDIC (1964)"]
    CharEncodings --> APL["APL - EBCDIC CP293 (1966)"]
    CharEncodings --> PETSCII["PETSCII (1977-)"]
    
    ASCII --> ASCIIPrintable["Printable ASCII"]
    ASCII --> ASCIIComplete["Complete ASCII"]
    
    CodePages --> CP437["IBM PC cp437"]
    CodePages --> CP861_865_737["Icelandic, Nordic, Greek Pages"]
    CodePages --> CP852_KOI8R["Central European, KOI8-R"]
```

Diagram: Character Encodings Hierarchy

Sources: [binary/README.md:14-30](), [binary/pics.md:19-37]()

## File Format Categories

The repository contains extensive documentation on various file formats, organized by type and purpose.

### Container Formats

Container formats serve as wrappers for other file formats, providing a structured framework for embedding different types of data.

Key container formats documented:
- IFF: EA Interchange File Format (1985)
- RIFF: Resource Interchange File Format (1991)
- CFBF/CDFv2: Compound file binary format (1997-2004)
- EBML: Extensible Binary Meta Language (2002)
- ISOBMFF: ISO Base Media File Format (2004?)

Sources: [binary/README.md:34-40](), [binary/pics.md:44-49]()

### Executable Formats

Executable formats contain instructions that can be executed by a computer's processor, structured to facilitate loading and execution by operating systems.

```mermaid
graph TD
    Executables["Executable Formats"] --> Windows["Windows Executables"]
    Executables --> Apple["Apple Executables"]
    Executables --> Other["Other Executables"]
    
    Windows --> COM["COM (DOS commands)"]
    Windows --> MZ["MZ (DOS 1981-)"]
    Windows --> PIF["PIF (Windows 1985-)"]
    Windows --> NE["NE (Windows 1985-2000)"]
    Windows --> LE["LE (DOS 1992)"]
    Windows --> PE["PE (Windows NT 1993-)"]
    
    Apple --> ResourceFork["Resource Fork (1984)"]
    Apple --> PEF["PEF (Mac 1991-1999)"]
    Apple --> MachO["Mach-O (macOS, iOS)"]
    Apple --> FatMachO["Fat/Universal Mach-O"]
    
    Other --> Class["Java Class (1994)"]
    Other --> DEX["DEX - Android (2008?)"]
    Other --> PYC["PYC - Python (1998-)"]
    Other --> SWF["SWF - Flash (1995?)"]
    Other --> Nintendo["Nintendo Formats"]
    Other --> WASM["WebAssembly (2017)"]
```

Diagram: Executable Format Hierarchy

Sources: [binary/README.md:44-87](), [binary/pics.md:52-95]()

### Image Formats

Image formats define how visual data is stored, compressed, and displayed.

Key image formats documented:
- PNG: Portable Network Graphics (1996)
- JPEG/JFIF: Joint Photographic Experts Group (1992)
- BMP: Bitmap formats (multiple versions)
- GIF: Graphics Interchange Format (versions 87 and 89)
- TIFF: Tag Image File Format (little and big endian)
- Many others including PCX, TGA, ICO, and newer formats like QOI

Sources: [binary/README.md:89-130](), [binary/pics.md:97-138]()

### Video Formats

Video formats store moving images, often with synchronized audio.

Documented formats include:
- MP4 (ISOBMFF, 2001)
- MKV: Matroska video (EBML, 2002)
- Y4M: YUV4MPEG (2001)

Sources: [binary/README.md:133-140](), [binary/pics.md:141-147]()

### Archive Formats

Archive formats allow multiple files to be bundled together, often with compression.

```mermaid
graph TD
    Archives["Archive Formats"] --> Compression["Compression Archives"]
    Archives --> Storage["Storage Archives"]
    
    Compression --> ZIP["ZIP (PkZip 1989)"]
    Compression --> GZIP["GZIP (1992)"]
    Compression --> BZIP2["BZIP2 (1996)"]
    Compression --> LZMA["LZMA (1998)"]
    Compression --> Z7ZIP["7ZIP (1999)"]
    Compression --> XAR["XAR (2007)"]
    Compression --> XZ["XZ (2009)"]
    Compression --> ZSTD["ZSTD (2015)"]
    Compression --> LZ4["LZ4 (2011)"]
    
    Storage --> AR["AR (1971)"]
    Storage --> TAR["TAR (1979)"]
    Storage --> CPIO["CPIO (1977)"]
    Storage --> RAR["RAR (versions 1993-2013)"]
    Storage --> WAD["WAD (1993)"]
```

Diagram: Archive Format Hierarchy

Sources: [binary/README.md:142-187](), [binary/pics.md:150-194]()

### Document Formats

Document formats store text and other content for viewing, editing, and printing.

Key document formats documented:
- PDF: Portable Document Format (1992)
- RTF: Rich Text Format (1987)
- EPS: Encapsulated PostScript (1987)
- Microsoft Office formats (various)
- Spreadsheet formats (SYLK, BIFF)
- Help formats (WinHelp, CHM)

Sources: [binary/README.md:189-217](), [binary/pics.md:197-224]()

### Sound Formats

Sound formats store audio data for playback.

Key sound formats documented:
- WAV: Waveform (RIFF, 1991)
- MIDI: Musical Instrument Digital Interface
- AIFF: Audio Interchange File Format (Apple, 1988)
- 8SVX: 8-bit sample voice (Amiga, 1985)

Sources: [binary/README.md:218-228](), [binary/pics.md:225-235]()

### Other Format Categories

Additional categories include:
- Metadata formats (IPTC, EXIF, XMP)
- Serialization formats (ASN.1, Binary Property List, Protobuf)
- Vector Fonts (TTF, OTF, WOFF)
- System formats (MBR, LNK)
- Opcodes tables (x86, x64)

Sources: [binary/README.md:229-258](), [binary/pics.md:237-267]()

## Educational "101" Series

The repository features detailed educational materials on key file formats, designed to provide comprehensive understanding through visual walkthroughs.

```mermaid
graph TD
    Educational101["Educational 101 Series"] --> PE101["PE 101 (Windows)"]
    Educational101 --> ELF101["ELF 101 (Linux)"]
    Educational101 --> ZIP101["ZIP 101"]
    Educational101 --> MachO101["Mach-O 101 (macOS/iOS)"]
    Educational101 --> Class101["Class 101 (Java)"]
    Educational101 --> PDF101["PDF 101"]
    Educational101 --> COM101["COM 101 (DOS)"]
    Educational101 --> WAV101["WAV 101"]
    
    PE101 --> PELight["PE 101 Light"]
    PE101 --> PE64["PE 101 x64"]
    
    subgraph "Additional Resources"
        PE102["PE 102 (Structures)"]
    end
```

Diagram: Educational 101 Series Organization

The "101" series provides:
- Detailed dissections of file formats with descriptive annotations
- Visual walkthroughs of format structures
- Source SVG files and proof-of-concept examples
- Explanations geared toward both beginners and advanced users

Sources: [binary/README.md:260-287](), [binary/pics.md:271-297]()

## Unusual File Formats and Polyglots

The repository includes examples of "weird files" that demonstrate unusual or creative manipulations of file formats.

Key concepts in this section:
- Polyglot files: Single files that are valid in multiple formats simultaneously
- Hash collision demonstrations
- Universal formats (e.g., Universal Doom)
- Format-bending techniques

These examples showcase the flexibility and sometimes unexpected behaviors of binary formats, providing insights into security implications and creative applications.

Sources: [binary/README.md:260](), [binary/weird/unidoom.png](), [binary/weird/zippng.png]()

## Tables of File Format Characteristics

The following tables summarize key characteristics of various file format categories:

### Executable Format Comparison

| Format | Year | Platform | Architecture | Key Features |
|--------|------|----------|--------------|--------------|
| COM | - | DOS | x86 | Simple structure, no header |
| MZ (DOS EXE) | 1981 | DOS | x86 | 'MZ' signature, relocations |
| NE | 1985-2000 | Windows 1-3.x | x86 | 'NE' signature, resources |
| PE | 1993- | Windows NT+ | x86, x64 | 'PE' signature, sections |
| ELF | - | Linux/Unix | Multiple | Segments and sections |
| Mach-O | - | macOS, iOS | x86, ARM, PPC | Commands structure |
| Class | 1994 | Java VM | VM bytecode | Platform independent |
| WASM | 2017 | Web | VM bytecode | Browser execution |

Sources: [binary/README.md:44-87]()

### Image Format Comparison

| Format | Year | Compression | Alpha | Animation | Key Features |
|--------|------|-------------|-------|-----------|--------------|
| BMP | 1987 | None/RLE | Optional | No | Simple structure |
| GIF | 1987 | LZW | Binary | Yes | Limited palette |
| JPEG | 1992 | Lossy DCT | No | No | Photographic images |
| PNG | 1996 | Lossless DEFLATE | Yes | No (PNG+) | Transparency, metadata |
| TIFF | 1986 | Various | Yes | No | Flexible tag system |
| WebP | - | Lossy/Lossless | Yes | Optional | Google-developed |

Sources: [binary/README.md:89-130]()

## Opcodes Tables

The repository also provides comprehensive opcodes tables for:
- DVM (Dalvik Virtual Machine)
- JVM (Java Virtual Machine)
- .NET (Common Language Runtime)

These tables are available in both compact and detailed formats, providing valuable references for understanding bytecode instructions.

Sources: [binary/README.md:288-296]()

## Cryptography

A brief cryptography section includes visualizations of cryptographic modes of operation, providing insights into how encryption algorithms function in different contexts.

Sources: [binary/README.md:299-304]()

---

