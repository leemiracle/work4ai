# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary/JPG.png](binary/JPG.png)
- [binary/wad.png](binary/wad.png)
- [binary/wad_structure.png](binary/wad_structure.png)
- [binary/y4m_mono.png](binary/y4m_mono.png)
- [binary/y4m_yuv.png](binary/y4m_yuv.png)
- [outline/README.md](outline/README.md)
- [posters/README.md](posters/README.md)
- [tracing/README.md](tracing/README.md)
- [tracing/mk8.pdf](tracing/mk8.pdf)
- [tracing/mk8.png](tracing/mk8.png)
- [tracing/sonic.pdf](tracing/sonic.pdf)
- [tracing/sonic.png](tracing/sonic.png)

</details>



This page provides an introduction to the corkami/pics repository, a comprehensive collection of visual resources primarily focused on binary file formats, character sets, posters, tracings, and outlines. It serves as a guide to understanding what's available and how the repository is organized.

For information about specific sections, see:
- [Binary File Formats](#2)
- [Computing Basics](#2.1)
- [Executable Formats](#2.2)
- [Visual Resources](#3)
- [Posters Collection](#3.1)
- [Tracings Collection](#3.2)

## Repository Purpose and Scope

The corkami/pics repository serves as a visual educational resource library that helps explain technical concepts through diagrams, illustrations, and artistic representations. The primary focus is on binary file formats, providing visual documentation and walkthroughs that make complex formats more accessible and understandable.

The repository contains various types of content:
- Binary file format documentation and visualization
- Educational "101" walkthrough materials for various file formats
- Character sets and encoding visualizations
- Artistic posters, tracings, and outlines related to computing and tech culture

Sources: README.md

## Repository Organization

### High-Level Structure

The following diagram shows the main components and organization of the repository:

```mermaid
graph TD
    Root["corkami/pics Repository"] --> Binary["Binary File Formats"]
    Root --> Visual["Visual Resources"]
    Root --> Unusual["Unusual/Weird Files"]

    Binary --> Education["101 Educational Materials"]
    Binary --> FileFormats["File Format Visualizations"]
    Binary --> Basics["Computing Basics"]
    Binary --> CharSets["Character Sets & Encodings"]

    Education --> PE["PE 101 (Windows)"]
    Education --> ELF["ELF 101 (Linux)"]
    Education --> ZIP["ZIP 101"]
    Education --> MACHO["Mach-O 101"]
    Education --> PDF["PDF 101"]
    Education --> Class["Class 101"]
    Education --> COM["COM 101"]
    Education --> WAV["WAV 101"]

    Visual --> Posters["Posters Collection (25)"]
    Visual --> Tracings["Tracings Collection (59)"]
    Visual --> Outlines["Outlines Collection (9)"]

    Unusual --> Polyglots["File Polyglots"]
    Unusual --> Collisions["Hash Collisions"]
```

Sources: README.md, binary/README.md, posters/README.md, tracing/README.md, outline/README.md

## Binary File Formats

The Binary File Formats section is the most substantial part of the repository, containing detailed visualizations and educational materials about various file formats.

### File Format Visualizations

The repository provides detailed visualizations of various file format structures, showing their internal components and organization:

```mermaid
graph TD
    subgraph "File Format Examples"
        JPG["JPG Format"] --> JPGHeader["JPG Header"]
        JPG --> SOI["Start of Image Marker"]
        JPG --> APP0["APP0 Marker Segment"]
        JPG --> Tables["Quantization/Huffman Tables"]
        JPG --> SOS["Start of Scan"]
        JPG --> EOI["End of Image Marker"]

        WAD["WAD Format"] --> WADHeader["WAD Header"]
        WAD --> Directory["Directory"]
        WAD --> Lumps["Lumps (Data Blocks)"]

        PE["PE Format"] --> MZ["MZ Header (DOS Stub)"]
        PE --> PEHeader["PE Header"]
        PE --> DataDirs["Data Directories"]
        PE --> Sections["Sections (.text, .data, .rsrc)"]
    end
```

Sources: binary/JPG.png, binary/wad.png, binary/wad_structure.png

The visualizations make complex binary structures more understandable through clear visual representations. Examples include:

- JPEG format (`binary/JPG.png`)
- WAD game archive format (`binary/wad.png`, `binary/wad_structure.png`)
- Y4M video format in monochrome (`binary/y4m_mono.png`) and YUV color space (`binary/y4m_yuv.png`)

### Educational 101 Materials

The repository contains several "101" walkthroughs that explain different file formats in a visually accessible way:

| Format | Description | Focus |
|--------|-------------|-------|
| PE 101 | Windows Portable Executable format | Windows executable file structure |
| ELF 101 | Executable and Linkable Format | Linux/Unix executable format |
| ZIP 101 | ZIP archive format | Compression and archive structure |
| Mach-O 101 | Mach Object format | Apple/macOS executable format |
| PDF 101 | Portable Document Format | Document format structure |
| Class 101 | Java class file format | Java bytecode structure |
| COM 101 | DOS COM format | Legacy DOS executable format |
| WAV 101 | Waveform Audio File Format | Audio file structure |

These educational materials break down complex file formats into understandable components, using visual representations to illustrate their structure and organization.

Sources: README.md, binary/README.md

## Visual Resources

Beyond technical visualizations, the repository contains artistic visual resources in several categories.

### Posters Collection

The repository includes 25 posters on various topics:

- Technical diagrams (STM32F40xxx memory map, NeoGeo games)
- "Expectations and Reality" comics
- Peace Flag localizations in multiple languages (Arabic, English, Farsi, French, German)
- Threat Scenarios in different styles (classic, bio, cyber)

Sources: posters/README.md, README.md

### Tracings Collection

The repository contains 59 tracings covering various subjects:

- Internet Protocol Datagram (RFC791)
- Retro gaming characters and scenes (MegaMan, Sonic, Prince of Persia)
- Technical symbols and cultural references
- Floppy disk warning illustrations
- "Keep Calm" meme variations

Examples include tracings like `tracing/mk8.png` (Mario Kart 8) and various retro game characters.

Sources: tracing/README.md, tracing/mk8.png, tracing/mk8.pdf, README.md

### Outlines Collection

The repository includes 9 outlines primarily focused on retro gaming hardware:

- Atari hardware (Atari 400, Atari 800, Atari CX30 paddle, Atari CX40 joystick)
- Nintendo hardware (R.O.B., Super GameBoy, NES pad, SNES pad, Power Glove)

These outlines provide simplified visual representations of classic gaming hardware.

Sources: outline/README.md, README.md

## Content Types and Formats

The repository uses several file formats for its resources:

```mermaid
graph TD
    Content["Repository Content Types"] --> SVG["SVG Diagrams"]
    Content --> PNG["PNG Images"]
    Content --> PDF["PDF Documents"]
    Content --> MD["Markdown Docs"]

    SVG --> FormatDiagrams["File Format Diagrams"]
    SVG --> CharSets["Character Set Visualizations"]
    
    PNG --> FormatExamples["Format Visualizations"]
    PNG --> Screenshots["Screenshots"]
    
    PDF --> CompletePosters["Complete Posters"]
    PDF --> DetailedIllustrations["Detailed Illustrations"]
    
    MD --> ReadmeFiles["README files"]
    MD --> Explanations["Technical Explanations"]
```

Sources: README.md, binary/README.md, posters/README.md, tracing/README.md, outline/README.md

The content types and formats include:

| Format | Purpose | Examples |
|--------|---------|----------|
| SVG    | Vector diagrams and illustrations | File format diagrams, character set visualizations |
| PNG    | Raster images | `binary/JPG.png`, `binary/wad.png`, `binary/y4m_mono.png` |
| PDF    | Document format | `tracing/mk8.pdf`, posters |
| Markdown | Documentation | `README.md` files |

## Content Purpose Analysis

The repository content serves different purposes, as illustrated below:

```mermaid
graph TD
    Root["Repository Content Purpose"] --> Ed["Educational"]
    Root --> Ref["Reference Materials"]
    Root --> Vis["Visualizations"]
    Root --> Art["Artistic Content"]
    
    Ed --> Basics["Computing Basics"]
    Ed --> FileFormats["File Format Walkthroughs"]
    
    Ref --> BinaryFormat["Binary Format Specifications"]
    Ref --> CharEncode["Character Encodings"]
    
    Vis --> FileStructure["File Structure Diagrams"]
    Vis --> FormatIcons["Format Icons/Representations"]
    
    Art --> Posters["Posters"]
    Art --> Tracings["Tracings"]
    Art --> Outlines["Outlines"]
```

Sources: README.md, binary/README.md, posters/README.md, tracing/README.md, outline/README.md

The primary focus is on educational materials and reference documentation, with visualizations and artistic content serving supporting roles.

## Summary

The corkami/pics repository provides a comprehensive collection of visual resources that help make complex technical concepts more accessible and understandable. The repository combines educational materials, reference documentation, and artistic interpretations to create a unique resource for understanding file formats, character encodings, and other technical subjects.

The repository's strength lies in its visual approach to complex technical concepts, making it valuable for both learning and reference purposes. Whether you're interested in understanding binary file formats, exploring character encodings, or appreciating technical art, the repository offers a wealth of resources.

Sources: README.md, binary/README.md, posters/README.md, tracing/README.md, outline/README.md

---

# Page: Binary File Formats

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

# Page: Computing Basics

# Computing Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/basics/colors.pdf](binary/basics/colors.pdf)
- [binary/basics/colors.png](binary/basics/colors.png)
- [binary/basics/examples/smiley.ppm](binary/basics/examples/smiley.ppm)
- [binary/basics/examples/spectrum.ppm](binary/basics/examples/spectrum.ppm)
- [binary/basics/examples/square2x2.ppm](binary/basics/examples/square2x2.ppm)
- [binary/basics/examples/square3x3.ppm](binary/basics/examples/square3x3.ppm)
- [binary/basics/hexadecimal.pdf](binary/basics/hexadecimal.pdf)
- [binary/basics/hexadecimal.png](binary/basics/hexadecimal.png)
- [binary/basics/image.pdf](binary/basics/image.pdf)
- [binary/basics/image.png](binary/basics/image.png)
- [binary/basics/ppm1.pdf](binary/basics/ppm1.pdf)
- [binary/basics/ppm1.png](binary/basics/ppm1.png)
- [binary/basics/ppm2.pdf](binary/basics/ppm2.pdf)

</details>



## Purpose and Scope

This document covers fundamental computing concepts essential for understanding binary file formats. It focuses on hexadecimal notation, color representation in digital systems, and basic image formats. These concepts provide the foundation for exploring more complex binary formats documented elsewhere in this repository.

For information about specific executable formats like PE or ELF, see [Executable Formats](#2.2). For information about character encodings, see [Character Sets and Encodings](#2.5).

## Hexadecimal Representation

Hexadecimal (base-16) is a numbering system commonly used in computing as a more human-friendly representation of binary data. It uses 16 distinct symbols: the numbers 0-9 and the letters A-F (where A=10, B=11, etc.).

**Diagram: Hexadecimal Representation in corkami/pics**
```mermaid
graph TD
    NaturalConcept["Hexadecimal Number System"] --> RepoImplementation["binary/basics/hexadecimal.png"]
    RepoImplementation --> DisplayFormat["Visual Representation Format"]
    
    NaturalConcept --> Concept1["Base-16 Numeral System"]
    NaturalConcept --> Concept2["0-9, A-F Digits"]
    
    RepoImplementation --> Example1["Example: Decimal 42 = Hex 2A"]
    RepoImplementation --> Example2["Example: Decimal 255 = Hex FF"]
    
    Example2 --> Application["Used in RGB Color Representation #RRGGBB"]
```

### Understanding the Numbering System

In hexadecimal:
- Each digit represents 4 binary digits (bits)
- One byte (8 bits) is represented by two hexadecimal digits
- Values are often prefixed with "0x" to distinguish them from decimal (e.g., 0x2A)

### Conversion Between Numeral Systems

The table below shows the relationship between decimal, hexadecimal, and binary for common values:

| Decimal | Hexadecimal | Binary     |
|---------|-------------|------------|
| 0       | 0x0         | 0000       |
| 10      | 0xA         | 1010       |
| 15      | 0xF         | 1111       |
| 16      | 0x10        | 0001 0000  |
| 42      | 0x2A        | 0010 1010  |
| 255     | 0xFF        | 1111 1111  |

### Importance in Computing

Hexadecimal representation is especially useful for:
- Representing binary data in a more compact form
- Specifying memory addresses
- Defining color values
- Examining file contents and structure

Sources: [binary/basics/hexadecimal.pdf](), [binary/basics/hexadecimal.png]()

## Colors in Computing

Digital systems represent colors as numerical values. The most common model is RGB, where colors are composed of different intensities of Red, Green, and Blue.

**Diagram: Color Representation in corkami/pics**
```mermaid
graph TD
    NaturalConcept["Digital Color Theory"] --> RepoImplementation["binary/basics/colors.png"]
    RepoImplementation --> SpectrumExample["binary/basics/examples/spectrum.ppm"]
    
    NaturalConcept --> Concept1["RGB Color Model"]
    NaturalConcept --> Concept2["Color Channels (0-255)"]
    
    RepoImplementation --> RepresentationFormat["Visual Color Representation"]
    RepresentationFormat --> Decimal["Decimal: RGB(255, 0, 0)"]
    RepresentationFormat --> Hexadecimal["Hexadecimal: #FF0000"]
    
    SpectrumExample --> Example["21x1 Pixel Color Gradient"]
```

### RGB Color Model

In the RGB model:
- Each color component (R, G, B) typically ranges from 0 to 255 (8 bits per channel)
- This allows for 16,777,216 (256³) possible colors
- Each component can be represented as a hexadecimal value from 00 to FF

### Common Colors

| Color   | RGB Decimal      | RGB Hexadecimal |
|---------|------------------|-----------------|
| Black   | RGB(0, 0, 0)     | #000000         |
| White   | RGB(255, 255, 255)| #FFFFFF        |
| Red     | RGB(255, 0, 0)   | #FF0000         |
| Green   | RGB(0, 255, 0)   | #00FF00         |
| Blue    | RGB(0, 0, 255)   | #0000FF         |
| Yellow  | RGB(255, 255, 0) | #FFFF00         |
| Cyan    | RGB(0, 255, 255) | #00FFFF         |
| Magenta | RGB(255, 0, 255) | #FF00FF         |

### Color Spectrum Example

The repository includes a color spectrum example in PPM format, demonstrating the transition between different colors:

```
P3 
21 1
255
  0   0   0   53   0  94  80   0 162  74   0 211   40   2 233  14  58 248
  1 141 230    0 206 160   0 210  74   0 188  13    0 183   0   0 188  13
101 210   0  186 214   0 249 183   0 255 122   0  255  68   0 255  37   1
208  14   0  123   2   0   0   0   0
```

This file creates a 21x1 image showing a gradient of colors from black through various hues and back to black.

Sources: [binary/basics/colors.pdf](), [binary/basics/colors.png](), [binary/basics/examples/spectrum.ppm]()

## Portable PixMap (PPM)

PPM is one of the simplest image file formats, making it an excellent starting point for understanding more complex image formats. It represents color images in a human-readable text format.

**Diagram: PPM File Format in corkami/pics**
```mermaid
graph TD
    NaturalConcept["Image File Format"] --> RepoImplementation["PPM (Portable PixMap)"]
    RepoImplementation --> Documentation["binary/basics/ppm1.png and ppm1.pdf"]
    RepoImplementation --> Examples["Example Files"]
    
    Documentation --> Structure["File Structure Documentation"]
    Structure --> Header["Header: Magic Number, Dimensions, Max Value"]
    Structure --> Data["Pixel Data: RGB Values"]
    
    Examples --> Square["binary/basics/examples/square2x2.ppm"]
    Examples --> Spectrum["binary/basics/examples/spectrum.ppm"]
    Examples --> Smiley["binary/basics/examples/smiley.ppm"]
    
    Square --> SquareDesc["2x2 Pixel Grid with Different Colors"]
    Spectrum --> SpectrumDesc["21x1 Pixel Color Gradient"]
    Smiley --> SmileyDesc["16x16 Pixel Smiley Face"]
```

### Format Specification

A PPM file consists of:
1. A magic number ("P3" for ASCII PPM)
2. Width and height in pixels
3. Maximum color value (typically 255)
4. RGB color values for each pixel

### Examples

#### Simple Square (2x2 pixels)

```
P3
2 2
255
255   0   0    0   0 255
  0 127   0  127 127 127
```

This creates a 2x2 image with:
- Top-left: Red (255, 0, 0)
- Top-right: Blue (0, 0, 255)
- Bottom-left: Medium green (0, 127, 0)
- Bottom-right: Medium gray (127, 127, 127)

#### Smiley Face (16x16 pixels)

The repository also includes a more complex example that creates a 16x16 pixel smiley face using just 1-bit color values (0 or 1):

```
P3 16 16 1
0 0 1 0 0 1 0 0 1 0 0 1 0 0 1 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 0 0 1 0 0 1 0 0 1 0 0 1 0 0 1
0 0 1 0 0 1 0 0 1 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 1 1 0 0 0 1 0 0 1 0 0 1
...
```

### Advantages and Limitations of PPM

**Advantages:**
- Simple, human-readable format
- Easy to parse and generate
- Useful for educational purposes
- No compression (raw pixel data)

**Limitations:**
- Very inefficient storage (large file sizes)
- No metadata support
- Limited color depth options
- Rarely used in production environments

Sources: [binary/basics/ppm1.png](), [binary/basics/ppm1.pdf](), [binary/basics/examples/square2x2.ppm](), [binary/basics/examples/spectrum.ppm](), [binary/basics/examples/smiley.ppm]()

## Practical Applications

These basic computing concepts form the foundation for understanding more complex binary file formats:

1. **Hexadecimal representation** is used throughout binary file analysis to represent byte values, memory addresses, and offsets.

2. **Color representation** is essential for understanding image formats and how graphical data is stored and processed.

3. **Simple formats like PPM** illustrate fundamental concepts of file structure, headers, and data organization that appear in more complex formats.

By mastering these basics, you'll be better prepared to understand the more complex file formats covered in other sections of this documentation.

Sources: [binary/basics/image.png](), [binary/basics/image.pdf]()

---

# Page: Executable Formats

# Executable Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/README.html](binary/README.html)
- [binary/README.md](binary/README.md)
- [binary/bpg.png](binary/bpg.png)
- [binary/bplist.png](binary/bplist.png)
- [binary/executables1.pdf](binary/executables1.pdf)
- [binary/executables1.png](binary/executables1.png)
- [binary/executables1.svg](binary/executables1.svg)
- [binary/executables2.pdf](binary/executables2.pdf)
- [binary/executables2.png](binary/executables2.png)
- [binary/executables2.svg](binary/executables2.svg)
- [binary/pics.html](binary/pics.html)
- [binary/pics.md](binary/pics.md)
- [binary/weird/polymock.png](binary/weird/polymock.png)
- [binary/weird/unidoom.png](binary/weird/unidoom.png)
- [binary/weird/zippng.png](binary/weird/zippng.png)

</details>



This page provides an overview of the various executable file formats documented in the corkami/pics repository. It covers native executable formats across different operating systems, virtual machine bytecodes, and specialized formats for gaming consoles and embedded systems. For detailed walkthrough guides of specific formats, see the [101 Educational Materials](#2.6) page.

## Overview of Executable Formats

Executable formats are binary file formats specifically designed to contain executable code and the necessary metadata for operating systems to load and run programs. These formats range from the simple direct memory images like COM files to complex formats with sections, imports, and relocations like PE and ELF.

The repository contains visual documentation of executable formats categorized by platform and historical significance.

```mermaid
graph TD
    subgraph "Executable Formats Overview"
        exec["Executable Formats"]
        
        ms["Microsoft Formats"]
        apple["Apple Formats"]
        unix["Unix/Linux Formats"]
        vm["Virtual Machine Formats"]
        console["Console Formats"]
        other["Other Formats"]
        web["Web Formats"]
        
        exec --> ms
        exec --> apple
        exec --> unix
        exec --> vm
        exec --> console
        exec --> other
        exec --> web
        
        ms --> com["COM (DOS Commands)"]
        ms --> exe["MZ EXE (DOS)"]
        ms --> pif["PIF (Program Information)"]
        ms --> ne["NE (New Executable)"]
        ms --> le["LE (Linear Executable)"]
        ms --> pe["PE (Portable Executable)"]
        
        apple --> rsrc["Rsrc (Resource Fork)"]
        apple --> pef["PEF (Preferred Executable)"]
        apple --> macho["Mach-O (Mach Object)"]
        apple --> fat["FAT/Universal Mach-O"]
        
        unix --> elf["ELF (Executable and Linkable)"]
        
        vm --> class["CLASS (Java/JVM)"]
        vm --> dex["DEX (Dalvik Executable)"]
        vm --> pyc["PYC (Python Compiled)"]
        
        console --> dol["DOL (Nintendo Dolphin)"]
        console --> nro["NRO (Nintendo Switch)"]
        
        other --> off["OFF (OS/360)"]
        other --> tos["TOS (GEMDOS/Atari ST)"]
        other --> hunk["Hunk (Amiga/Commodore)"]
        other --> te["TE (Terse Executable/UEFI)"]
        
        web --> swf["SWF (ShockWave Flash)"]
        web --> wasm["WASM (WebAssembly)"]
    end
```

Sources: [binary/README.md:42-87]()'s section on executables

## Historical Evolution

Executable formats have evolved over time to accommodate more complex operating systems, hardware architectures, and programming needs. The diagram below illustrates the historical progression of major executable formats.

```mermaid
graph LR
    subgraph "Executable Format Timeline"
        direction LR
        
        %% Microsoft line
        com["COM (1981-)"] --> exe["MZ EXE (1981-)"]
        exe --> ne["NE (1985-2000)"]
        ne --> le["LE (1992)"]
        ne --> pe["PE (1993-)"]
        
        %% Apple line
        rsrc["Rsrc (1984)"] --> pef["PEF (1991-1999)"]
        pef --> macho["Mach-O (NeXTSTEP, macOS, iOS)"]
        
        %% Unix line
        off["OFF (1966)"] --> elf["ELF (Linux/Unix)"]
        
        %% Others
        hunk["Amiga Hunk (1985)"]
        tos["TOS (1985)"]
        
        %% VMs
        class["CLASS (1994)"]
        swf["SWF (1995)"]
        pyc["PYC (1998-)"]
        dex["DEX (2008)"]
        wasm["WASM (2017)"]
        te["TE (2017)"]
    end
```

Sources: [binary/README.md:42-87]()

## Microsoft Executable Formats

Microsoft has developed several executable formats over the decades, from the simple COM files to the sophisticated PE format used in modern Windows systems.

### COM (DOS Commands)

COM (Command) files are simple memory images with no header structure, limited to 64KB in size. They were the primary executable format for CP/M and early DOS.

### MZ EXE (DOS Executable)

The MZ executable (named after Mark Zbikowski) adds a header structure allowing programs to exceed 64KB through segmentation. The format contains:
- MZ signature
- Header with file information
- Relocation table
- Program code

### NE (New Executable)

The NE format was introduced for Windows 1.0 to support segmented memory models and resources. It features:
- MZ DOS stub (for backward compatibility)
- NE header
- Segment table
- Resource table
- Import/export tables

### PE (Portable Executable)

The PE format is used in Windows NT systems and has evolved to support 32-bit (PE32) and 64-bit (PE32+) applications. Key components include:
- MZ DOS stub
- PE header
- Section table
- Data directories (imports, exports, resources, etc.)
- Multiple sections (.text, .data, .rdata, etc.)

Sources: [binary/README.md:47-57](), [binary/PE.png]()

## Unix/Linux Executable Format

### ELF (Executable and Linkable Format)

ELF is the standard binary format for Unix-like systems. It supports executables, object code, shared libraries, and core dumps. Key components include:
- ELF header
- Program header table (for executables)
- Section header table (for linking)
- Various sections (.text, .data, .bss, etc.)

Sources: [binary/README.md:45](), [binary/ELF.png]()

## Apple Executable Formats

### Resource Fork (Rsrc)

Resource forks were a mechanism in classic Mac OS to store structured data separately from the data fork. They supported:
- Application resources (icons, menus, dialogs)
- Code segments
- Data templates

### PEF (Preferred Executable Format)

PEF was used in Mac System 7-9 and early Mac OS X. Features include:
- Container header
- Section headers
- Loader section
- Code and data sections

### Mach-O (Mach Object)

Mach-O is the native executable format for macOS, iOS, and other Apple platforms. It supports:
- Different CPU architectures (32/64-bit, Little/Big endian)
- Dynamic linking
- Position-independent code
- Code signing

### FAT/Universal Mach-O

Universal binaries (Fat Mach-O) contain multiple Mach-O files for different architectures, allowing one binary to run on multiple CPU types (like PowerPC and Intel, or Intel and ARM).

Sources: [binary/README.md:59-69](), [binary/MachO.png](), [binary/macho64.png](), [binary/machoppc.png](), [binary/machoppc64.png](), [binary/fatmacho.png]()

## Virtual Machine Formats

### CLASS (Java/JVM)

Java class files contain bytecode for the Java Virtual Machine. Features include:
- Magic number and version information
- Constant pool (symbolic references)
- Method and field information
- Bytecode instructions

### DEX (Dalvik Executable)

DEX is the format used by Android's Dalvik and ART runtimes. It's optimized for mobile devices and features:
- Shared constant pool across classes
- Direct method/field referencing
- Storage optimization for small devices

### PYC (Python Compiled)

PYC files contain compiled Python bytecode. They include:
- Magic number (for version checking)
- Modification timestamp
- Marshalled code objects

Sources: [binary/README.md:72-74](), [binary/CLASS.png](), [binary/DalvikEXecutable.pdf](), [binary/pyc.png]()

## Gaming Console and Specialized Formats

### DOL (Nintendo Dolphin)

DOL is the executable format for Nintendo GameCube and Wii consoles. Features include:
- Section offset table
- Simple header structure
- No dynamic linking

### NRO (Nintendo Switch Relocatable Object)

NRO is a format used by Nintendo Switch applications.

### Other Specialized Formats

- **OFF (OS/360)**: Format used by IBM mainframe systems
- **TOS (GEMDOS)**: Used by Atari ST systems
- **Hunk (Amiga)**: Format for Commodore Amiga systems
- **TE (Terse Executable)**: A compressed executable format used in UEFI environments

Sources: [binary/README.md:77-86](), [binary/dol.png](), [binary/dolhdr.png](), [binary/nro.png](), [binary/off.png](), [binary/tos.png](), [binary/hunk.png](), [binary/te.png]()

## Web and Interactive Formats

### SWF (ShockWave Flash / Small Web File)

SWF was widely used for interactive web applications and animations before being deprecated. It features:
- Header with metadata
- Tag-based structure for content
- ActionScript bytecode

### WASM (WebAssembly)

WebAssembly is a binary instruction format for a stack-based virtual machine, designed as a portable compilation target for high-performance web applications. Features include:
- Compact binary format
- Near-native execution speed
- Type safety
- Integration with JavaScript

Sources: [binary/README.md:75](), [binary/README.md:87](), [binary/SWF.png](), [binary/wasm.png]()

## Format Structure Comparison

The following diagram provides a simplified structural comparison of three major executable formats: PE, ELF, and Mach-O.

```mermaid
graph TD
    subgraph "Executable Format Structures"
        subgraph "PE Format"
            pe_dos["DOS MZ Header"]
            pe_stub["DOS Stub"]
            pe_sig["PE Signature"]
            pe_coff["COFF Header"]
            pe_opt["Optional Header"]
            pe_sections["Section Table"]
            pe_data["Section Data (.text, .data, etc.)"]
            
            pe_dos --> pe_stub
            pe_stub --> pe_sig
            pe_sig --> pe_coff
            pe_coff --> pe_opt
            pe_opt --> pe_sections
            pe_sections --> pe_data
        end
        
        subgraph "ELF Format"
            elf_header["ELF Header"]
            elf_program["Program Header Table"]
            elf_sections["Section Header Table"]
            elf_data["Section Data (.text, .data, etc.)"]
            
            elf_header --> elf_program
            elf_header --> elf_sections
            elf_program --> elf_data
            elf_sections --> elf_data
        end
        
        subgraph "Mach-O Format"
            macho_header["Mach-O Header"]
            macho_load["Load Commands"]
            macho_segments["Segments"]
            macho_sections["Sections"]
            
            macho_header --> macho_load
            macho_load --> macho_segments
            macho_segments --> macho_sections
        end
    end
```

Sources: [binary/PE.png](), [binary/ELF.png](), [binary/MachO.png]()

## Educational "101" Resources

The repository includes detailed educational resources for many executable formats in the "101" series. These provide in-depth explanations with visual guides:

| Format | Description | Link |
|--------|-------------|------|
| PE 101 | Portable Executable walkthrough | [PE 101](/pe101/README.md) |
| ELF 101 | Executable and Linkable Format walkthrough | [ELF 101](/elf101/elf101.pdf) |
| Mach-O 101 | Mach Object format walkthrough | [Mach-O 101](/macho101/macho101.pdf) |
| CLASS 101 | Java class file walkthrough | [CLASS 101](/class101/class101.pdf) |
| COM 101 | DOS COM file walkthrough | [COM 101](/com101/com101.pdf) |

Sources: [binary/README.md:268-280]()

## Unusual Executable Formats

The repository also documents some unusual or specialized executable formats in the "weird files" section, including:

- Polyglot executables (files that are valid in multiple formats)
- Universal Doom (a game executable that works across multiple platforms)
- Format-specific quirks and edge cases

Sources: [binary/README.md:260](), [binary/weird/unidoom.png](), [binary/weird/polymock.png](), [binary/weird/zippng.png]()

## Reference Posters and Materials

In addition to the detailed format documentation, the repository contains reference posters and materials like:

- Structures overview (PE102)
- Opcode tables for various virtual machines (DVM, JVM, .NET)

These resources provide quick reference for developers and researchers working with these executable formats.

Sources: [binary/README.md:282-296]()

---

# Page: PE Format (Windows)

# PE Format (Windows)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/pe101/README.md](binary/pe101/README.md)
- [binary/pe101/pe101-64.png](binary/pe101/pe101-64.png)
- [binary/pe101/pe101.png](binary/pe101/pe101.png)

</details>



## Purpose and Scope

This document provides an overview of the Portable Executable (PE) format resources available in the corkami/pics repository, focusing primarily on the PE101 walkthrough. The PE format is the standard file format for executables, object code, DLLs, and other executable files used in Windows operating systems. For information about other executable formats such as ELF (used in Linux), see [ELF Format (Linux)](#2.2.2).

## PE101 Walkthrough Overview

The PE101 walkthrough is a comprehensive visual guide that explains the structure of a Windows executable file. It was created using Inkscape and started in April 2012, serving as an educational resource for understanding the internals of Windows executable files.

### Available Versions

The repository contains multiple versions of the PE101 walkthrough to accommodate different needs:

```mermaid
graph TD
    PE101["PE101 Walkthrough"] --> Standard["Standard Version"]
    PE101 --> Light["Light Version"]
    PE101 --> x64["64-bit Version"]
    
    Standard --> SVG_S["SVG Format"]
    Standard --> PNG_S["PNG Format"]
    Standard --> PDF_S["PDF Format"]
    
    Light --> SVG_L["SVG Format"]
    Light --> PNG_L["PNG Format"]
    Light --> PDF_L["PDF Format"]
    
    x64 --> SVG_64["SVG Format"]
    x64 --> PNG_64["PNG Format"]
    x64 --> PDF_64["PDF Format"]
```

Sources: [binary/pe101/README.md:9-23]()

1. **Standard version**: The original walkthrough of a PE file
   - Available formats: SVG, PNG, PDF

2. **Light version**: A visually lighter alternative 
   - Available formats: SVG, PNG, PDF

3. **64-bit version**: An adaptation specifically for the PE32+ format
   - Available formats: SVG, PNG, PDF

## PE Format Structure

The PE101 walkthrough illustrates the key components of the Portable Executable format, which typically includes:

```mermaid
graph TD
    PEFile["PE File"] --> Headers["Headers Section"]
    PEFile --> CodeData["Code and Data Sections"]
    
    Headers --> DOSHeader["DOS MZ Header"]
    Headers --> DOSStub["DOS Stub"]
    Headers --> PEHeader["PE Signature Header"]
    Headers --> COFFHeader["COFF File Header"]
    Headers --> OptionalHeader["Optional Header"]
    Headers --> SectionTable["Section Table"]
    
    CodeData --> TextSection[".text (Code)"]
    CodeData --> DataSection[".data (Initialized Data)"]
    CodeData --> BssSection[".bss (Uninitialized Data)"]
    CodeData --> RsrcSection[".rsrc (Resources)"]
    CodeData --> RelocSection[".reloc (Relocations)"]
    CodeData --> ImportSection[".idata (Imports)"]
    CodeData --> ExportSection[".edata (Exports)"]
```

Sources: [binary/pe101/README.md:3-4]()

### Key Components

1. **DOS Header**: Begins with the `MZ` signature (initials of Mark Zbikowski, one of the developers of MS-DOS)
2. **DOS Stub**: A small program that displays a message when the executable is run in MS-DOS
3. **PE Signature**: Contains the `PE\0\0` signature that marks the file as a PE format executable
4. **COFF File Header**: Contains basic information about the file (target machine type, number of sections, etc.)
5. **Optional Header**: Contains more detailed information needed by the loader
6. **Section Table**: Contains information about each section in the file
7. **Sections**: Various sections containing code and data (`.text`, `.data`, `.rsrc`, etc.)

## PE32 vs PE32+ (64-bit)

The repository includes both standard PE32 and PE32+ (64-bit) versions of the walkthrough, highlighting the differences between these two formats:

```mermaid
graph LR
    PE["PE Format"] --> PE32["PE32 (32-bit)"]
    PE --> PE64["PE32+ (64-bit)"]
    
    PE32 --> Addr32["32-bit addressing"]
    PE32 --> Fields32["Standard field sizes"]
    PE32 --> Win32["32-bit Windows compatible"]
    
    PE64 --> Addr64["64-bit addressing"]
    PE64 --> Fields64["Extended field sizes"]
    PE64 --> Win64["Required for 64-bit applications"]
```

Sources: [binary/pe101/README.md:19-23]()

## Translations

The PE101 walkthrough has been translated into multiple languages, making it accessible to a global audience:

| Language | Translator(s) | File Reference |
|----------|--------------|----------------|
| Arabic (العربية) | وليد عصر | pe101ar.* |
| German (Deutsch) | Daniel Plohmann | pe101de.* |
| Spanish (Español) | Gorka Ramírez | pe101es.* |
| French (Français) | [Not specified] | pe101fr.* |
| Japanese (日本語) | 板橋一正 | pe101ja.* |
| Korean (잉글리시) | [Not specified] | pe101ko.* |
| Polish (Polski) | Adam Błaszczyk & Gynvael Coldwind | pe101pl.svg, pe1011pl.* |
| Russian (Русский) | Lyr1k | pe101ru.* |
| Chinese (中文) | 童进 | pe101zh.* |

Sources: [binary/pe101/README.md:25-89]()

Each translation maintains the technical accuracy of the original while adapting the language to be accessible to native speakers. All translations are available in SVG, PNG, and PDF formats, similar to the original versions.

## Educational Value

The PE101 walkthrough serves as a valuable educational resource for:

- Students learning about binary file formats
- Security researchers analyzing Windows executables
- Reverse engineers understanding file structure
- Software developers creating Windows applications
- Malware analysts examining suspicious files

It provides a visual reference that makes the complex PE format more accessible and easier to understand than textual documentation alone.

Sources: [binary/pe101/README.md:1-4]()

## File Organization

The PE101-related files in the repository follow a consistent naming convention:

```mermaid
graph TD
    Root["binary/pe101/"] --> Standard["pe101.*"]
    Root --> Light["pe101l.*"]
    Root --> PE64["pe101-64.*"]
    Root --> Translations["Translated Versions"]
    
    Standard --> StandardSVG["pe101.svg"]
    Standard --> StandardPNG["pe101.png"]
    Standard --> StandardPDF["pe101.pdf"]
    
    Light --> LightSVG["pe101l.svg"]
    Light --> LightPNG["pe101l.png"]
    Light --> LightPDF["pe101l.pdf"]
    
    PE64 --> PE64SVG["pe101-64.svg"]
    PE64 --> PE64PNG["pe101-64.png"]
    PE64 --> PE64PDF["pe101-64.pdf"]
    
    Translations --> TransLang["pe101xx.*"]
    
    TransLang --> TransLangSVG["pe101xx.svg"]
    TransLang --> TransLangPNG["pe101xx.png"]
    TransLang --> TransLangPDF["pe101xx.pdf"]
```

Sources: [binary/pe101/README.md:15-89]()

Where:
- Standard files use the base name `pe101`
- Light version files use the suffix `l` (e.g., `pe101l.svg`)
- 64-bit version files use the suffix `-64` (e.g., `pe101-64.svg`)
- Translated versions use a two-letter language code (e.g., `pe101fr.svg` for French)

## Conclusion

The PE101 walkthrough in the corkami/pics repository provides a comprehensive and accessible visual guide to understanding the PE format used in Windows executables. With multiple versions, formats, and translations, it serves as a valuable resource for anyone looking to understand the structure of Windows executable files.

Sources: [binary/pe101/README.md:1-90]()

---

# Page: ELF Format (Linux)

# ELF Format (Linux)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/ELF101.png](binary/ELF101.png)
- [binary/elf101/64.svg](binary/elf101/64.svg)
- [binary/elf101/arm.svg](binary/elf101/arm.svg)
- [binary/elf101/elf101-64.pdf](binary/elf101/elf101-64.pdf)
- [binary/elf101/elf101.pdf](binary/elf101/elf101.pdf)
- [binary/elf101/elf101arm.pdf](binary/elf101/elf101arm.pdf)
- [binary/elf101/elf101p.pdf](binary/elf101/elf101p.pdf)
- [binary/elf101/p1cover.svg](binary/elf101/p1cover.svg)
- [binary/elf101/p2layout.svg](binary/elf101/p2layout.svg)
- [binary/elf101/p3desc.svg](binary/elf101/p3desc.svg)
- [binary/elf101/p4extra.svg](binary/elf101/p4extra.svg)

</details>



The Executable and Linkable Format (ELF) is the standard binary file format for executable files, object code, shared libraries, and core dumps in Linux and other Unix-like operating systems. This document provides a technical overview of the ELF format structure, components, and how they are used in the Linux ecosystem.

## Purpose and Scope

This document covers:
- The basic structure of ELF files
- ELF headers and their components
- Sections and segments in ELF files
- The relationship between file representation and memory layout
- How ELF files are loaded and executed
- Architecture-specific variations (32-bit, 64-bit, and ARM)

For information on other executable formats, see [PE Format (Windows)](#2.2.1).

Sources: binary/elf101/elf101.pdf, binary/elf101/elf101-64.pdf, binary/elf101/elf101arm.pdf

## ELF File Structure Overview

### ELF File Layout Diagram

```mermaid
graph TD
    subgraph "ELF File Structure"
        A["ELF Header"] --> B["Program Headers Table"]
        A --> C["Section Headers Table"]
        
        B --> D["Loadable Segments"]
        D --> D1[".text Segment (code)"]
        D --> D2[".data Segment (initialized data)"]
        D --> D3[".bss Segment (uninitialized data)"]
        
        C --> E["Sections"]
        E --> E1[".text (code)"]
        E --> E2[".data (initialized data)"]
        E --> E3[".bss (uninitialized data)"]
        E --> E4[".symtab (symbol table)"]
        E --> E5[".strtab (string table)"]
        E --> E6[".dynamic (dynamic linking info)"]
        E --> E7["Other sections"]
    end
```

The ELF format consists of:

1. **ELF Header**: Contains metadata about the file, including file type, target architecture, entry point, and locations of the program and section headers tables.

2. **Program Headers Table**: Describes segments used at runtime, defining how the program should be loaded into memory.

3. **Section Headers Table**: Provides detailed information about each section in the file. Primarily used for linking and debugging.

4. **Sections and Segments**: Contain the actual program code and data. Sections are the basic organizational units and segments are collections of sections with similar attributes.

Sources: binary/elf101/p2layout.svg, binary/elf101/elf101.pdf

## ELF Header

The ELF header appears at the beginning of every ELF file and provides a "road map" describing the file's organization.

### ELF Header Structure

| Offset | Size (32-bit) | Size (64-bit) | Name | Description |
|--------|---------------|---------------|------|-------------|
| 0x00 | 4 bytes | 4 bytes | e_ident | Magic number and identification info |
| 0x10 | 2 bytes | 2 bytes | e_type | Object file type |
| 0x12 | 2 bytes | 2 bytes | e_machine | Target architecture |
| 0x14 | 4 bytes | 4 bytes | e_version | Object file version |
| 0x18 | 4 bytes | 8 bytes | e_entry | Entry point address |
| 0x1C/0x20 | 4 bytes | 8 bytes | e_phoff | Program header table offset |
| 0x20/0x28 | 4 bytes | 8 bytes | e_shoff | Section header table offset |
| 0x24/0x30 | 4 bytes | 4 bytes | e_flags | Processor-specific flags |
| 0x28/0x34 | 2 bytes | 2 bytes | e_ehsize | ELF header size |
| 0x2A/0x36 | 2 bytes | 2 bytes | e_phentsize | Program header table entry size |
| 0x2C/0x38 | 2 bytes | 2 bytes | e_phnum | Program header table entry count |
| 0x2E/0x3A | 2 bytes | 2 bytes | e_shentsize | Section header table entry size |
| 0x30/0x3C | 2 bytes | 2 bytes | e_shnum | Section header table entry count |
| 0x32/0x3E | 2 bytes | 2 bytes | e_shstrndx | Section header string table index |

### Magic Number (e_ident)

The first 16 bytes of an ELF file contain the identification bytes:
- 0x7F followed by "ELF" in ASCII (0x7F, 0x45, 0x4C, 0x46)
- File class (32-bit or 64-bit)
- Data encoding (little or big endian)
- ELF version
- OS ABI identification
- ABI version
- Padding bytes

Sources: binary/elf101/elf101.pdf, binary/elf101/elf101-64.pdf

## Program Headers and Segments

Program headers define segments which are used at runtime when a program is loaded into memory by the operating system.

### Program Header Structure

```mermaid
graph LR
    subgraph "Program Header"
        A["p_type (Segment Type)"] --> |"Specifies how to interpret"| B["p_offset (File Offset)"]
        B --> C["p_vaddr (Virtual Address)"]
        C --> D["p_paddr (Physical Address)"]
        D --> E["p_filesz (Size in File)"]
        E --> F["p_memsz (Size in Memory)"]
        F --> G["p_flags (Segment Flags)"]
        G --> H["p_align (Alignment)"]
    end
```

Common segment types include:

- **PT_LOAD**: Loadable segment, mapped into memory
- **PT_DYNAMIC**: Dynamic linking information
- **PT_INTERP**: Location and size of interpreter path
- **PT_NOTE**: Location of auxiliary information
- **PT_PHDR**: Location and size of program headers table

### Memory Layout vs File Layout

```mermaid
graph LR
    subgraph "File Layout"
        F_ELF["ELF Header"]
        F_PH["Program Headers"]
        F_TEXT[".text section"]
        F_DATA[".data section"]
        F_BSS[".bss section (size only)"]
        F_SHT["Section Headers Table"]
        
        F_ELF --> F_PH --> F_TEXT --> F_DATA --> F_BSS --> F_SHT
    end

    subgraph "Memory Layout"
        M_TEXT[".text segment"]
        M_DATA[".data segment"]
        M_BSS[".bss segment (zeroed)"]
        
        M_TEXT --> M_DATA --> M_BSS
    end
```

Key points about segments:
- Segments are the view of the executable used by the OS loader
- Multiple sections may be merged into a single segment
- The `.bss` section doesn't occupy space in the file but is allocated and zeroed in memory
- Segments have memory permissions (read, write, execute)

Sources: binary/elf101/p2layout.svg, binary/elf101/elf101.pdf

## Section Headers and Sections

Sections contain the actual program data and are primarily used during linking and relocation.

### Section Header Structure

| Offset | Size (32-bit/64-bit) | Name | Description |
|--------|----------------------|------|-------------|
| 0x00 | 4 bytes | sh_name | Section name (index into string table) |
| 0x04 | 4 bytes | sh_type | Section type |
| 0x08 | 4/8 bytes | sh_flags | Section attributes |
| 0x0C/0x10 | 4/8 bytes | sh_addr | Virtual address in memory |
| 0x10/0x18 | 4/8 bytes | sh_offset | Offset in file |
| 0x14/0x20 | 4/8 bytes | sh_size | Section size |
| 0x18/0x28 | 4 bytes | sh_link | Link to another section |
| 0x1C/0x2C | 4 bytes | sh_info | Additional information |
| 0x20/0x30 | 4/8 bytes | sh_addralign | Address alignment |
| 0x24/0x38 | 4/8 bytes | sh_entsize | Entry size if section holds table |

### Common Sections in ELF Files

```mermaid
graph TD
    subgraph "Common ELF Sections"
        S1[".text"] --> |"Contains"| S1D["Executable code"]
        S2[".data"] --> |"Contains"| S2D["Initialized data"]
        S3[".bss"] --> |"Contains"| S3D["Uninitialized data (zeroed at runtime)"]
        S4[".rodata"] --> |"Contains"| S4D["Read-only data (constants)"]
        S5[".symtab"] --> |"Contains"| S5D["Symbol table"]
        S6[".strtab"] --> |"Contains"| S6D["String table"]
        S7[".dynamic"] --> |"Contains"| S7D["Dynamic linking information"]
        S8[".rel.text/.rela.text"] --> |"Contains"| S8D["Relocation entries for .text"]
        S9[".rel.data/.rela.data"] --> |"Contains"| S9D["Relocation entries for .data"]
        S10[".debug"] --> |"Contains"| S10D["Debugging information"]
    end
```

Key section types:
- **SHT_PROGBITS**: Program data with specific semantics
- **SHT_SYMTAB/SHT_DYNSYM**: Symbol tables
- **SHT_STRTAB**: String tables
- **SHT_RELA/SHT_REL**: Relocation entries
- **SHT_NOBITS**: Section that doesn't occupy file space (like .bss)
- **SHT_DYNAMIC**: Dynamic linking information

Sources: binary/elf101/p3desc.svg, binary/elf101/elf101.pdf

## Symbol Tables and Relocation

Symbol tables are crucial for linking and dynamic loading, providing a mapping between symbol names and their addresses.

### Symbol Table Entry

```mermaid
graph TD
    subgraph "Symbol Table Entry Structure"
        A["st_name (Symbol Name Index)"] --> |"Points to"| B["String in .strtab"]
        C["st_value (Symbol Value)"] --> |"Usually"| D["Memory address"]
        E["st_size (Symbol Size)"] 
        F["st_info (Type and Binding)"] --> |"Defines"| G["Symbol Type (Object, Function, etc)"]
        F --> |"Defines"| H["Symbol Binding (Local, Global, Weak)"]
        I["st_other (Symbol Visibility)"]
        J["st_shndx (Section Index)"] --> |"Identifies"| K["Section containing the symbol"]
    end
```

### Relocation Process

```mermaid
sequenceDiagram
    participant Linker
    participant ObjectFile
    participant Symbol
    participant RelocSection
    
    Linker->>ObjectFile: Read object file
    ObjectFile->>RelocSection: Find relocation entries
    loop For each relocation
        RelocSection->>Symbol: Look up symbol
        Symbol->>Linker: Return symbol value
        Linker->>ObjectFile: Apply relocation formula
        Note over Linker,ObjectFile: Patch address or offset
    end
    Linker->>ObjectFile: Write updated addresses
```

Types of relocations:
- **Static relocation**: Performed during linking
- **Dynamic relocation**: Performed at load time or runtime

Sources: binary/elf101/p3desc.svg, binary/elf101/p4extra.svg, binary/elf101/elf101.pdf

## ELF Loading and Execution

### ELF Loading Process

```mermaid
sequenceDiagram
    participant Kernel
    participant Executable
    participant Interpreter
    participant Memory
    
    Kernel->>Executable: Parse ELF header
    Kernel->>Executable: Read program headers
    
    alt Has PT_INTERP segment
        Kernel->>Interpreter: Load dynamic linker
        Interpreter->>Executable: Take control
        Interpreter->>Executable: Map PT_LOAD segments
        Interpreter->>Executable: Perform relocations
        Interpreter->>Executable: Initialize
        Interpreter->>Executable: Jump to entry point
    else Static executable
        Kernel->>Executable: Map PT_LOAD segments
        Kernel->>Memory: Zero .bss sections
        Kernel->>Executable: Jump to entry point
    end
```

Key points about loading:
1. The kernel reads the ELF header to identify the file
2. Program headers are read to determine memory layout
3. Loadable segments are mapped to memory
4. For dynamically linked executables, the dynamic linker (interpreter) is loaded
5. The dynamic linker resolves symbol references
6. Control is transferred to the entry point address

Sources: binary/elf101/p4extra.svg, binary/elf101/elf101.pdf

## Architecture-Specific Variations

### 32-bit vs 64-bit ELF Differences

The main differences between 32-bit and 64-bit ELF formats:

1. **Size of fields**: Address and offset fields are 4 bytes in 32-bit ELF and 8 bytes in 64-bit ELF
2. **Alignment requirements**: 64-bit ELF typically has stricter alignment requirements
3. **ELF header size**: Larger in 64-bit due to expanded fields
4. **Symbol table entries**: Different sizes and slightly different layouts

The 64-bit ELF header format extends the 32-bit format to accommodate larger address spaces.

### ARM Architecture Specific Features

ARM ELF files have specific characteristics:

1. **e_machine**: Set to EM_ARM (40) for 32-bit ARM or EM_AARCH64 (183) for 64-bit ARM
2. **e_flags**: Contains ARM-specific flags:
   - Instruction set flags (ARM, Thumb, etc.)
   - ABI version
   - Float point ABI information
3. **Section alignment**: May differ based on ARM architecture requirements
4. **PLT and GOT**: Structured differently from x86 architectures
5. **Special sections**: May include ARM-specific sections for exception handling, unwind information, etc.

Sources: binary/elf101/64.svg, binary/elf101/arm.svg, binary/elf101/elf101-64.pdf, binary/elf101/elf101arm.pdf

## Tools for Working with ELF Files

Several command-line tools are available for analyzing and manipulating ELF files:

### Analysis Tools

| Tool | Purpose | Common Usage |
|------|---------|-------------|
| `readelf` | Display information about ELF files | `readelf -h binary` to show ELF header |
| `objdump` | Display information from object files | `objdump -d binary` to disassemble |
| `nm` | List symbols from object files | `nm binary` to show symbol table entries |
| `eu-elfclassify` | Determine file type and attributes | `eu-elfclassify binary` |
| `ldd` | Print shared library dependencies | `ldd binary` to show required libraries |

### Manipulation Tools

| Tool | Purpose | Common Usage |
|------|---------|-------------|
| `objcopy` | Copy and translate object files | `objcopy --strip-debug binary output` |
| `strip` | Discard symbols from object files | `strip --strip-all binary` |
| `patchelf` | Modify ELF files | `patchelf --set-interpreter path binary` |
| `chrpath` | Change the rpath in ELF files | `chrpath -r new_path binary` |
| `elfedit` | Update ELF header | `elfedit --output-mach binary` |

Sources: binary/elf101/p4extra.svg, binary/elf101/elf101.pdf

## Conclusion

The ELF format provides a flexible, extensible standard for executable files in Linux systems. Understanding its structure is essential for developers working on compilers, loaders, debuggers, and other tools that interact with binaries. The format's separation between linkable view (sections) and executable view (segments) allows it to efficiently serve both the linking and loading processes with a single file format.

Sources: binary/elf101/elf101.pdf, binary/elf101/p4extra.svg

---

# Page: Image Formats

# Image Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/PNG.png](binary/PNG.png)
- [binary/README.html](binary/README.html)
- [binary/README.md](binary/README.md)
- [binary/bmp1.png](binary/bmp1.png)
- [binary/bmp3.png](binary/bmp3.png)
- [binary/bmp5.png](binary/bmp5.png)
- [binary/bpg.png](binary/bpg.png)
- [binary/bplist.png](binary/bplist.png)
- [binary/cab.png](binary/cab.png)
- [binary/cfb.png](binary/cfb.png)
- [binary/chm.png](binary/chm.png)
- [binary/docx.png](binary/docx.png)
- [binary/pics.html](binary/pics.html)
- [binary/pics.md](binary/pics.md)
- [binary/psd_iptc.png](binary/psd_iptc.png)
- [binary/tiff_exif.png](binary/tiff_exif.png)
- [binary/weird/polymock.png](binary/weird/polymock.png)
- [binary/weird/unidoom.png](binary/weird/unidoom.png)
- [binary/weird/zippng.png](binary/weird/zippng.png)
- [binary/xmp.png](binary/xmp.png)

</details>



This page provides an overview of the image file formats documented in the corkami/pics repository. It covers raster image formats, their structure, characteristics, and evolution. For information about basic image principles and concepts, see [Computing Basics](#2.1).

## Overview of Image Formats

Image file formats are standardized containers for storing digital images. The repository documents a wide range of formats from the 1980s to the present day, showing their binary structure, headers, and key characteristics.

```mermaid
graph TD
    subgraph "Image Format Components"
        Header["Header Section"] --> Metadata["Metadata Section"]
        Metadata --> PixelData["Pixel Data"]
        PixelData --> Footer["Footer/End Markers"]
    end
    
    subgraph "Classification"
        Compression["Compression Type"] --> Lossless["Lossless"]
        Compression --> Lossy["Lossy"]
        ColorDepth["Color Depth"] --> Indexed["Indexed Color"]
        ColorDepth --> DirectColor["Direct Color"]
        Origin["Origin"] --> WebFormats["Web Formats"]
        Origin --> ProfessionalFormats["Professional Formats"]
        Origin --> SystemFormats["OS-Specific Formats"]
    end
```

Sources: [binary/README.md:89-130](), [binary/README.html:109-154]()

## Format Timeline and Evolution

The repository covers image formats spanning over four decades of development, from early PC formats to modern optimized formats.

```mermaid
graph LR
    subgraph "1980s"
        PCX1982["PCX (1982)"] --- TGA1984["TGA (1984)"]
        TGA1984 --- ICO1985["ICO (1985)"]
        ICO1985 --- TIFF1986["TIFF (1986)"]
        TIFF1986 --- GIF1987["GIF (1987)"]
        GIF1987 --- BMP1987["BMP (1987)"]
        BMP1987 --- Netpbm1988["Netpbm (1988)"]
        Netpbm1988 --- XBM1989["XBM (1989)"]
    end
    
    subgraph "1990s"
        PSD1990["PSD (1990)"] --- JPEG1992["JPEG (1992)"]
        JPEG1992 --- PNG1996["PNG (1996)"]
    end
    
    subgraph "2000s-Present"
        BPG2014["BPG (2014)"] --- QOI2021["QOI (2021)"]
        QOI2021 --- PIF2022["PIF (2022)"]
        PIF2022 --- BA2023["1BA (2023)"]
    end
    
    TIFF1986 --> PNG1996
    GIF1987 --> PNG1996
    PCX1982 --> BMP1987
```

Sources: [binary/README.md:89-130](), [binary/README.html:109-154]()

## Common Raster Image Formats

### Web-Oriented Formats

#### PNG (Portable Network Graphics, 1996)

PNG was designed as an improved, non-patented replacement for GIF, offering lossless compression and transparency support. The repository also documents "PNG Plus," a Microsoft variant that includes OLE chunks.

```mermaid
graph TD
    subgraph "PNG Structure"
        PNGSignature["PNG Signature\n(8 bytes)"] --> IHDR["IHDR Chunk\n(Image Header)"]
        IHDR --> OtherChunks["Various Chunks\n(PLTE, tRNS, etc.)"]
        OtherChunks --> IDAT["IDAT Chunk(s)\n(Image Data)"]
        IDAT --> IEND["IEND Chunk\n(End Marker)"]
    end
```

Sources: [binary/README.md:91-92](), [binary/README.html:112-114](), [binary/PNG.png]()

#### JPEG/JFIF (Joint Photographic Experts Group, 1992)

JPEG is a lossy compression format widely used for photographs and complex images where minor loss of quality is acceptable in exchange for smaller file sizes.

```mermaid
graph TD
    subgraph "JPEG Structure"
        SOI["SOI Marker\n(Start of Image)"] --> APP0["APP0 Marker\n(JFIF Header)"]
        APP0 --> DQT["DQT\n(Quantization Tables)"]
        DQT --> SOF["SOF\n(Start of Frame)"]
        SOF --> DHT["DHT\n(Huffman Tables)"]
        DHT --> SOS["SOS\n(Start of Scan)"]
        SOS --> ImageData["Image Data\n(Entropy Encoded)"]
        ImageData --> EOI["EOI\n(End of Image)"]
    end
```

Sources: [binary/README.md:93](), [binary/README.html:116](), [binary/JPG.png]()

#### GIF (Graphics Interchange Format, 1987)

GIF supports up to 256 colors and was one of the first widely-used formats to support animation. The repository documents both GIF87a and GIF89a (which added comment blocks and other features).

Sources: [binary/README.md:110-112](), [binary/README.html:130-134](), [binary/gif87.png](), [binary/gif89.png]()

### Operating System Formats

#### BMP (Bitmap, Windows, 1987)

BMP is the native bitmap format in Windows. The repository documents multiple versions:
- v1: Original version
- v3 (1991): Extended capabilities
- v5 (1998): Added support for alpha channels and ICC profiles

```mermaid
graph TD
    subgraph "BMP Structure"
        FileHeader["File Header"] --> DIBHeader["DIB Header\n(varies by version)"]
        DIBHeader --> ColorTable["Color Table\n(for indexed images)"]
        ColorTable --> PixelArray["Pixel Array"]
    end
```

Sources: [binary/README.md:105-108](), [binary/README.html:125-129](), [binary/bmp1.png](), [binary/bmp3.png](), [binary/bmp5.png]()

#### ICO (Windows Icon, 1985)

ICO is used for Windows icons and can contain multiple images of different sizes and color depths. The repository documents versions with embedded BMP (1995) and versions with embedded PNG (2006).

Sources: [binary/README.md:124-126](), [binary/README.html:146-150](), [binary/ico_bmp.png](), [binary/ico_png.png]()

#### TGA/TARGA (TrueVision Advanced Raster Graphics Adapter, 1984)

TGA was commonly used in imaging and video applications, supporting 24-bit color depth when many other formats were limited to 8-bit.

Sources: [binary/README.md:122](), [binary/README.html:145](), [binary/tga.png]()

### Professional and Specialized Formats

#### TIFF (Tag Image File Format, 1986)

TIFF is a flexible, adaptable format used in professional publishing. The repository documents both little-endian and big-endian variants.

```mermaid
graph TD
    subgraph "TIFF Structure"
        Header["Header\n(including endianness)"] --> IFD["Image File Directory"]
        IFD --> Tags["Tags\n(metadata & structure)"]
        Tags --> ImageData["Image Data"]
        IFD -.-> NextIFD["Next IFD\n(for multi-page)"]
    end
```

Sources: [binary/README.md:114-116](), [binary/README.html:135-139](), [binary/TIFF_LE.png](), [binary/TIFF_BE.png]()

#### PSD (PhotoShop Document, 1990)

PSD is Adobe Photoshop's native file format, supporting layers, masks, and other editing features.

Sources: [binary/README.md:95](), [binary/README.html:118](), [binary/psd.png]()

#### DICOM (Digital Imaging and Communications in Medicine, 1985)

DICOM is a specialized format for medical imaging, supporting various modalities including MRI, CT, and ultrasound.

Sources: [binary/README.md:94](), [binary/README.html:117](), [binary/dicom.png]()

### Simple and Historical Formats

#### PCX (Zsoft Picture Exchange, 1982)

PCX was one of the earliest PC image formats. The repository documents 16-color and 256-color variants.

Sources: [binary/README.md:117-120](), [binary/README.html:140-144](), [binary/pcx16.png](), [binary/pcx256.png]()

#### XBM (X BitMap, 1989)

XBM was developed for the X Window System and defines monochrome bitmaps as C code structures.

Sources: [binary/README.md:97](), [binary/README.html:119](), [binary/XBM.png]()

#### Netpbm Formats (1988)

Netpbm comprises a family of simple, text-based formats:
- PGM (Portable Graymap): For grayscale images
- PPM (Portable Pixmap): For color images

Sources: [binary/README.md:99-101](), [binary/README.html:120-124](), [binary/PGM.png](), [binary/PPM.png]()

#### [I]LBM (Interleaved Bitmap, 1985)

ILBM is part of the IFF (Interchange File Format) family, commonly used on Amiga computers.

Sources: [binary/README.md:103](), [binary/README.html:125](), [binary/lbm.png]()

### Modern Formats

#### BPG (Better/Bellard Portable Graphics, 2014)

BPG is designed as a replacement for JPEG, offering better compression and quality.

Sources: [binary/README.md:90](), [binary/README.html:111](), [binary/bpg.png]()

#### QOI (Quite OK Image, 2021)

QOI aims to provide fast, lossless compression with simple encoding/decoding algorithms.

Sources: [binary/README.md:129](), [binary/README.html:152](), [binary/qoi.png]()

#### PIF (Portable Image Format, 2022)

PIF is a recent format designed for simplicity and efficiency.

Sources: [binary/README.md:128](), [binary/README.html:151](), [binary/pifimg.png]()

#### 1BA (1-bit Animation, 2023)

1BA is a format specifically designed for 1-bit (black and white) animations.

Sources: [binary/README.md:130](), [binary/README.html:153](), [binary/1ba.png]()

## Format Comparison Table

| Format | Year | Compression | Transparency | Animation | Color Depth | Primary Use |
|--------|------|-------------|--------------|-----------|-------------|------------|
| PCX    | 1982 | RLE         | No           | No        | 1-24 bit    | Early PC graphics |
| TGA    | 1984 | Optional RLE | Yes (8-bit)  | No        | 1-32 bit    | Video production |
| ICO    | 1985 | Varies      | Yes          | No        | 1-32 bit    | Application icons |
| TIFF   | 1986 | Multiple    | Yes          | No        | 1-64 bit    | Publishing/Archival |
| GIF    | 1987 | LZW         | Binary       | Yes       | 8 bit       | Web graphics/animations |
| BMP    | 1987 | Optional RLE | Alpha in v5+ | No        | 1-32 bit    | Windows graphics |
| XBM    | 1989 | None        | Binary       | No        | 1 bit       | X11 system graphics |
| PSD    | 1990 | Multiple    | Yes          | No        | 1-32 bit    | Image editing |
| JPEG   | 1992 | DCT (lossy) | No           | No        | 8-24 bit    | Photography |
| PNG    | 1996 | Deflate     | 8-bit alpha  | No        | 1-48 bit    | Web graphics |
| BPG    | 2014 | HEVC (lossy)| Yes          | No        | 8-16 bit    | Photography replacement |
| QOI    | 2021 | Lossless    | Yes          | No        | 24-32 bit   | Fast encoding/decoding |
| PIF    | 2022 | Lossless    | Yes          | No        | 24-32 bit   | Simplified format |
| 1BA    | 2023 | Lossless    | No           | Yes       | 1 bit       | Monochrome animations |

Sources: [binary/README.md:89-130](), [binary/README.html:109-154]()

## Image Metadata Formats

Many image formats support metadata embedding through standardized formats:

### EXIF (Exchangeable Image File Format, 1995)

EXIF is commonly used in JPEG and TIFF files to store camera information, date/time, GPS coordinates, and other technical details.

```mermaid
graph TD
    subgraph "EXIF in TIFF"
        TIFFHeader["TIFF Header"] --> IFD0["IFD0 (Main Image)"]
        IFD0 --> ExifIFD["Exif IFD Pointer"]
        ExifIFD --> ExifData["Exif Data\n(Camera Info, DateTime, etc.)"]
        ExifIFD --> GPSIFD["GPS IFD\n(Optional)"]
    end
```

Sources: [binary/README.md:231](), [binary/README.html:257](), [binary/tiff_exif.png]()

### IPTC IIM (Information Interchange Model, 1991)

IPTC provides fields for descriptive metadata like captions, keywords, and copyright information.

Sources: [binary/README.md:230](), [binary/README.html:256](), [binary/psd_iptc.png]()

### XMP (Extensible Metadata Platform, 2001)

XMP is an XML-based format developed by Adobe that can be embedded in various image formats and provides extensive metadata capabilities.

Sources: [binary/README.md:232](), [binary/README.html:258](), [binary/xmp.png]()

## Unusual Image Files

The repository also documents several unusual or polyglot image files that combine multiple formats or demonstrate interesting properties.

### Universal Doom (PNG-based polyglot)

A file that functions as both a PNG image and a playable Doom WAD file.

Sources: [binary/weird/unidoom.png]()

### ZIP-PNG Polyglot

A file that is simultaneously a valid ZIP archive and a viewable PNG image.

Sources: [binary/weird/zippng.png]()

### Polymock (Multi-format image)

A file engineered to be recognized by multiple image viewers despite using non-standard formatting.

Sources: [binary/weird/polymock.png]()

## Summary

The image formats documented in the repository span the evolution of digital imaging from the 1980s to the present day. Each format has unique characteristics that make it suitable for particular applications, from web graphics to professional publishing. The visualizations provided in the repository help understand the binary structure and organization of these formats.

For further details about specific formats, refer to the corresponding PNG files in the repository, which provide detailed visualizations of their binary structures.

---

# Page: Archive Formats

# Archive Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/7zip.png](binary/7zip.png)
- [binary/README.html](binary/README.html)
- [binary/README.md](binary/README.md)
- [binary/ar.png](binary/ar.png)
- [binary/arj.png](binary/arj.png)
- [binary/bpg.png](binary/bpg.png)
- [binary/bplist.png](binary/bplist.png)
- [binary/dicom.png](binary/dicom.png)
- [binary/mkv.png](binary/mkv.png)
- [binary/pics.html](binary/pics.html)
- [binary/pics.md](binary/pics.md)
- [binary/rar14.png](binary/rar14.png)
- [binary/rar4.png](binary/rar4.png)
- [binary/rar5.png](binary/rar5.png)
- [binary/weird/polymock.png](binary/weird/polymock.png)
- [binary/weird/unidoom.png](binary/weird/unidoom.png)
- [binary/weird/zippng.png](binary/weird/zippng.png)
- [binary/xz.png](binary/xz.png)

</details>



This page provides a comprehensive overview of archive and compression formats documented in the corkami/pics repository. Archive formats are used to package files together (with or without compression) for storage or transmission. This documentation covers their binary structures, historical context, and relationships between different archive formats.

For information about image formats, see [Image Formats](#2.3).

## Archive Format Classifications

Archive formats can be classified into three main categories:

```mermaid
graph TD
    subgraph "Archive Format Types"
        container["Container Formats"]
        compression["Compression Formats"]
        combined["Combined Formats"]
    end
    
    subgraph "Examples"
        tar["TAR (Tape Archive)"]
        ar["AR (Archive)"]
        cpio["CPIO (Copy In/Out)"]
        
        gzip["GZIP (GNU ZIP)"]
        bzip2["BZIP2"]
        lzma["LZMA"]
        
        zip["ZIP"]
        sevenzip["7-ZIP"]
        rar["RAR"]
    end
    
    container --> tar
    container --> ar
    container --> cpio
    
    compression --> gzip
    compression --> bzip2
    compression --> lzma
    
    combined --> zip
    combined --> sevenzip
    combined --> rar
```

Sources: binary/README.md:142-187

## Historical Timeline

Archive formats have evolved significantly since the early 1970s:

```mermaid
graph LR
    ar["ar (1971)"] --> cpio["cpio (1977)"]
    cpio --> tar["tar (1979)"]
    tar --> zip["zip (1989)"]
    zip --> mscompress["MS Compress (1990)"]
    mscompress --> arj["arj (1991)"]
    arj --> gzip["gzip (1992)"]
    gzip --> rar1["rar v1 (1993)"]
    rar1 --> cab["cab (1995)"]
    cab --> bzip2["bzip2 (1996)"]
    bzip2 --> rpm["rpm (1997)"]
    rpm --> lzma["lzma (1998)"]
    lzma --> sevenzip["7zip (1999)"]
    sevenzip --> xar["xar (2007)"]
    xar --> xz["xz (2009)"]
    xz --> lz4["lz4 (2011)"]
    lz4 --> rar5["rar v5 (2013)"]
    rar5 --> zstd["zstd (2015)"]
    zstd --> crx["crx (2017)"]
```

Sources: binary/README.md:142-187

## Container Formats

Container formats focus on packaging files without compression:

| Format | Full Name | Year | Description |
|--------|-----------|------|-------------|
| ar     | Archive   | 1971 | Simple format for creating library files, used in Unix/Linux |
| cpio   | Copy In/Out | 1977 | Available in binary and ASCII variants |
| tar    | Tape Archive | 1979 | Originally designed for tape backups, widely used on Unix/Linux |

Container formats typically feature a simple structure:

```mermaid
graph TD
    subgraph "Container Format Structure"
        header["Global Header"]
        file1["File Entry 1"]
        file1_header["File 1 Header"]
        file1_data["File 1 Content"]
        file2["File Entry 2"]
        file2_header["File 2 Header"]
        file2_data["File 2 Content"]
        end_marker["End Marker (Optional)"]
    end
    
    header --> file1
    file1 --> file1_header
    file1_header --> file1_data
    file1_data --> file2
    file2 --> file2_header
    file2_header --> file2_data
    file2_data --> end_marker
```

Sources: binary/README.md:146-154, binary/ar.png, binary/TAR.png, binary/cpio_bin.png, binary/cpio_ascii.png

## Compression Formats

These formats focus primarily on compression of individual files:

| Format | Full Name | Year | Compression Method | Notable Features |
|--------|-----------|------|-------------------|------------------|
| gzip   | GNU zip   | 1992 | Deflate algorithm | Common Unix compression format |
| bzip2  | bzip2     | 1996 | Burrows-Wheeler Transform | Better compression than gzip, slower |
| lzma   | Lempel-Ziv-Markov chain algorithm | 1998 | LZMA algorithm | High compression ratio |
| xz     | XZ Utils  | 2009 | LZMA2 algorithm | Successor to lzma |
| lz4    | LZ4       | 2011 | LZ4 algorithm | Focused on speed over compression ratio |
| zstd   | Zstandard | 2015 | Zstandard algorithm | Balance of speed and compression efficiency |

```mermaid
graph TD
    subgraph "Compression Format Structure"
        header["Compression Header"]
        metadata["Metadata (Algorithm, Options)"]
        compressed_data["Compressed Data"]
        footer["Footer (Checksums, Size)"]
    end
    
    header --> metadata
    metadata --> compressed_data
    compressed_data --> footer
```

Sources: binary/README.md:144-164, binary/README.md:173-187, binary/GZip.png, binary/BZ2.png, binary/lzma.png, binary/lzma_eos.png, binary/xz.png, binary/lz4.png, binary/zstd.png, binary/zstd_skip.png

## Combined Archive and Compression Formats

These formats provide both file packaging and compression capabilities:

| Format | Full Name | Year | Notable Features |
|--------|-----------|------|-----------------|
| zip    | PkZip     | 1989 | Individual file compression, widely supported |
| arj    | Archived by Robert Jung | 1991? | Popular in DOS era |
| rar    | Roshal Archive | 1993 | Proprietary format with multiple versions (v1.4, v4, v5) |
| cab    | Cabinet File | 1995? | Microsoft format used for software installation |
| 7zip   | 7-Zip     | 1999 | Open source with high compression ratio |
| rpm    | RPM Package Manager | 1997 | Used for software distribution in Linux |
| xar    | eXtensible ARchive | 2007 | XML-based format used by Apple |
| crx    | Chrome Extension | 2017 | Based on ZIP, used for Chrome browser extensions |

Sources: binary/README.md:153-168, binary/README.md:173-174, binary/ZIP.png, binary/arj.png, binary/rar14.png, binary/rar4.png, binary/rar5.png, binary/cab.png, binary/7zip.png, binary/rpm.png, binary/xar.png, binary/crx.png

## Specialized Formats

| Format | Full Name | Year | Purpose |
|--------|-----------|------|---------|
| wad    | Where's All the Data | 1993 | Used in Doom and other games to store game assets |
| mscompress | Microsoft Compress | 1990 | Early Microsoft compression format |

Sources: binary/README.md:165, binary/README.md:177-180, binary/mscompress.png, binary/wad.png, binary/wad_structure.png

## Binary Format Structures

### ZIP Format Structure

The ZIP format is one of the most widely used archive formats. Its structure consists of:

```mermaid
graph TD
    subgraph "ZIP File Structure"
        sig_pk["Signature (PK\\x03\\x04)"]
        local_header["Local File Header"]
        comp_data["Compressed File Data"]
        data_desc["Data Descriptor (optional)"]
        central_dir_sig["Central Directory Signature (PK\\x01\\x02)"]
        central_dir["Central Directory Entries"]
        end_sig["End of Central Directory Signature (PK\\x05\\x06)"]
        end_record["End of Central Directory Record"]
    end
    
    sig_pk --> local_header
    local_header --> comp_data
    comp_data --> data_desc
    data_desc --> central_dir_sig
    central_dir_sig --> central_dir
    central_dir --> end_sig
    end_sig --> end_record
```

The ZIP format uses the Deflate compression algorithm, which combines LZ77 compression with Huffman coding. A key characteristic of ZIP is that each file is compressed individually, allowing for random access to files without decompressing the entire archive.

Sources: binary/README.md:153-154, binary/ZIP.png

### 7-Zip Format Structure

The 7-Zip format provides higher compression ratios than ZIP:

```mermaid
graph TD
    subgraph "7-Zip File Structure"
        sig_7z["Signature Header (7z\\xBC\\xAF\\x27\\x1C)"]
        version["Version"]
        start_header["Start Header CRC"]
        next_header_offset["Next Header Offset"]
        next_header_size["Next Header Size"]
        archive_header["Archive Header"]
        file_info["File Information"]
        comp_info["Compression Information"]
        data_blocks["Compressed Data Blocks"]
    end
    
    sig_7z --> version
    version --> start_header
    start_header --> next_header_offset
    next_header_offset --> next_header_size
    next_header_size --> archive_header
    archive_header --> file_info
    file_info --> comp_info
    comp_info --> data_blocks
```

7-Zip supports multiple compression methods, including LZMA, LZMA2, PPMd, and BCJ2. It also supports "solid" compression, where all files are compressed together, improving compression ratios at the expense of random access.

Sources: binary/README.md:161, binary/7zip.png

### RAR Format Evolution

The RAR format has evolved through several versions:

```mermaid
graph TD
    subgraph "RAR Format Versions"
        rar14["RAR v1.4 (1993)"]
        rar4["RAR v4 (1996)"]
        rar5["RAR v5 (2013)"]
    end
    
    subgraph "RAR v5 Structure"
        sig_rar["Signature (Rar!\\x1A\\x07\\x01\\x00)"]
        header_crc["Header CRC"]
        header_size["Header Size"]
        header_type["Header Type"]
        header_flags["Header Flags"]
        file_headers["File Headers"]
        comp_data["Compressed Data"]
        recovery["Recovery Records (optional)"]
    end
    
    rar14 --> rar4
    rar4 --> rar5
    
    sig_rar --> header_crc
    header_crc --> header_size
    header_size --> header_type
    header_type --> header_flags
    header_flags --> file_headers
    file_headers --> comp_data
    comp_data --> recovery
```

RAR is a proprietary format known for its strong compression, encryption capabilities, and optional recovery records that can help repair damaged archives.

Sources: binary/README.md:169-172, binary/rar14.png, binary/rar4.png, binary/rar5.png

## Compression Algorithms

Different archive formats use various compression algorithms:

```mermaid
graph TD
    subgraph "Compression Algorithms"
        deflate["Deflate (LZ77 + Huffman)"]
        bwt["Burrows-Wheeler Transform"]
        lzma_algo["LZMA"]
        lz4_algo["LZ4 (Fast)"]
        zstd_algo["Zstandard"]
    end
    
    subgraph "Formats Using Algorithms"
        zip["ZIP"]
        gzip["GZIP"]
        bzip2["BZIP2"]
        sevenzip["7-ZIP"]
        xz["XZ"]
        lz4["LZ4"]
        zstd["ZSTD"]
    end
    
    deflate --> zip
    deflate --> gzip
    
    bwt --> bzip2
    
    lzma_algo --> sevenzip
    lzma_algo --> xz
    
    lz4_algo --> lz4
    
    zstd_algo --> zstd
```

Sources: binary/README.md:144-164, binary/README.md:173-187

## Format Relationships

Many archive formats are related or build upon each other:

```mermaid
graph TD
    subgraph "Format Relationships"
        deflate["Deflate Algorithm"]
        zlib["ZLIB Library"]
        zip["ZIP Format"]
        gzip["GZIP Format"]
        
        lzma["LZMA Algorithm"]
        lzma_eos["LZMA with End of Stream marker"]
        sevenzip["7-ZIP Format"]
        xz["XZ Format"]
        
        tar["TAR (Container)"]
        tar_gzip["tar.gz/tgz"]
        tar_bzip2["tar.bz2/tbz2"]
        tar_xz["tar.xz/txz"]
    end
    
    deflate --> zlib
    deflate --> zip
    deflate --> gzip
    
    lzma --> lzma_eos
    lzma --> sevenzip
    lzma --> xz
    
    tar --> tar_gzip
    gzip --> tar_gzip
    
    tar --> tar_bzip2
    bzip2 --> tar_bzip2
    
    tar --> tar_xz
    xz --> tar_xz
```

A common practice in Unix/Linux environments is to combine the container format TAR with a compression format like GZIP, BZIP2, or XZ, resulting in files with extensions like .tar.gz, .tar.bz2, or .tar.xz.

Sources: binary/README.md:143-144, binary/README.md:157-159

## Comparison of Modern Archive Formats

| Format | Compression Ratio | Speed      | Platform Support | Open Standard | Notable Features |
|--------|-------------------|------------|------------------|---------------|------------------|
| zip    | Moderate          | Fast       | Cross-platform   | Yes           | Individual file compression, widespread support |
| 7zip   | High              | Moderate   | Cross-platform   | Yes           | Multiple compression methods, solid compression |
| rar    | High              | Moderate   | Cross-platform   | No (Proprietary) | Recovery records, strong encryption |
| xz     | High              | Slow       | Unix/Linux       | Yes           | LZMA2 compression, common in Linux |
| lz4    | Low               | Very Fast  | Cross-platform   | Yes           | Extreme speed, used where performance is critical |
| zstd   | Moderate to High  | Fast       | Cross-platform   | Yes           | Good balance of speed and compression |

Sources: binary/README.md:142-187

## Educational Resources

For a detailed walkthrough of the ZIP format, see the ZIP 101 documentation available in the repository. This educational material provides an in-depth explanation of the format's structure and functionality.

Other "101" series documents in the repository cover formats like ELF, PE, Mach-O, Class, PDF, COM, and WAV.

Sources: binary/README.md:275-280, binary/zip101/zip101.pdf

---

# Page: Character Sets and Encodings

# Character Sets and Encodings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/README.html](binary/README.html)
- [binary/README.md](binary/README.md)
- [binary/bpg.png](binary/bpg.png)
- [binary/bplist.png](binary/bplist.png)
- [binary/charsets/ASCII-DOS.png](binary/charsets/ASCII-DOS.png)
- [binary/charsets/ASCII.png](binary/charsets/ASCII.png)
- [binary/charsets/ASCIIprintable.png](binary/charsets/ASCIIprintable.png)
- [binary/charsets/EBCDIC.png](binary/charsets/EBCDIC.png)
- [binary/charsets/PETSCII.png](binary/charsets/PETSCII.png)
- [binary/charsets/apl0293.png](binary/charsets/apl0293.png)
- [binary/charsets/codepages1.png](binary/charsets/codepages1.png)
- [binary/charsets/codepages2.png](binary/charsets/codepages2.png)
- [binary/pics.html](binary/pics.html)
- [binary/pics.md](binary/pics.md)
- [binary/weird/polymock.png](binary/weird/polymock.png)
- [binary/weird/unidoom.png](binary/weird/unidoom.png)
- [binary/weird/zippng.png](binary/weird/zippng.png)

</details>



This document provides an overview of the various character sets and encoding systems documented in the corkami/pics repository. It covers historical and foundational encoding standards like ASCII, EBCDIC, and various code pages that form the basis for text representation in computing systems.

For information about binary file formats that use these encodings, see [Binary File Formats](#2).

## Overview of Character Encoding Systems

Character encodings are systems that map characters to numeric values for computer storage and transmission. The repository contains visual representations of several important character encoding standards, each developed for specific computing environments and time periods.

```mermaid
graph LR
    subgraph "Character Encoding Standards"
        ASCII["ASCII (1967)"]
        EBCDIC["EBCDIC (1964)"]
        CodePages["Code Pages"]
        APL["APL CodePage 293 (1966)"]
        PETSCII["PETSCII (1977-)"]
    end

    ASCII -->|"Extended to"| CodePages
    EBCDIC -->|"Used by"| APL
    ASCII -->|"Inspired"| PETSCII
```

Sources: [binary/README.md:14-37](). [binary/README.html:33-50]().

## ASCII (American Standard Code for Information Interchange)

ASCII was developed in 1967 as a 7-bit character encoding standard, providing 128 character codes. It became the foundation for most character encodings used in modern computing.

### ASCII Structure

```mermaid
graph TD
    subgraph "ASCII Character Set"
        ControlChars["Control Characters (0-31)"]
        Printable["Printable Characters (32-126)"]
        Delete["DEL (127)"]
    end

    subgraph "Printable Characters"
        Space["Space & Punctuation"]
        Numbers["Digits (0-9)"]
        UpperCase["Uppercase Letters (A-Z)"]
        LowerCase["Lowercase Letters (a-z)"]
    end

    ControlChars --> Printable
    Printable --> Delete
    Printable --> Space
    Space --> Numbers
    Numbers --> UpperCase
    UpperCase --> LowerCase
```

The repository provides two visual representations of ASCII:
- **Printable ASCII**: Characters with codes 32-126, including letters, numbers, and punctuation
- **Complete ASCII**: All 128 ASCII characters, including control characters

Sources: [binary/README.md:16-18](). [binary/charsets/ASCIIprintable.png](). [binary/charsets/ASCII.png]().

## Code Pages

Code pages extend ASCII to support additional characters for different languages and regions by using the 8th bit, allowing for 256 characters total.

### Notable Code Pages

```mermaid
graph TD
    subgraph "Code Pages"
        CP437["CP437 - IBM PC/DOS"]
        CP861["CP861 - Icelandic"]
        CP865["CP865 - Denmark/Norway"]
        CP737["CP737 - Greek"]
        CP852["CP852 - Central European"]
        KOI8R["KOI8-R - Russian"]
        WIN1252["Windows-1252 - Western European"]
    end

    ASCII["ASCII (0-127)"] --> CP437
    ASCII --> CP861
    ASCII --> CP865
    ASCII --> CP737
    ASCII --> CP852
    ASCII --> KOI8R
    ASCII --> WIN1252
```

Each code page maintains ASCII compatibility for the first 128 characters (0-127) but uses different mappings for the extended range (128-255) to accommodate region-specific characters.

Sources: [binary/README.md:20-23](). [binary/charsets/ASCII-DOS.png](). [binary/charsets/codepages2.png](). [binary/charsets/codepages1.png]().

### Code Page Characteristics

| Code Page | Region/Language | Notable Features |
|-----------|----------------|-----------------|
| CP437     | IBM PC/DOS     | Box drawing characters, Greek letters, math symbols |
| CP861     | Icelandic      | Support for Icelandic characters |
| CP865     | Denmark/Norway | Support for Nordic characters |
| CP737     | Greek          | Support for Modern Greek alphabet |
| CP852     | Central European | Support for Central European languages |
| KOI8-R    | Russian        | Support for Cyrillic alphabet (Russian) |
| Windows-1252 | Western European | Microsoft's extension of ISO-8859-1 |

Sources: [binary/README.md:20-23](). [binary/charsets/ASCII-DOS.png](). [binary/charsets/codepages2.png](). [binary/charsets/codepages1.png]().

## EBCDIC (Extended Binary Coded Decimal Interchange Code)

EBCDIC was developed by IBM in 1964 and was widely used in IBM mainframe systems. Unlike ASCII, EBCDIC is an 8-bit encoding and has a different character arrangement.

```mermaid
graph TD
    subgraph "EBCDIC Structure"
        Controls["Control Characters"]
        LowerCase["Lowercase Letters"]
        UpperCase["Uppercase Letters"]
        Numbers["Numeric Digits"]
        Symbols["Special Symbols"]
    end

    Controls --> LowerCase
    LowerCase --> UpperCase
    UpperCase --> Numbers
    Numbers --> Symbols
```

A key difference from ASCII is that in EBCDIC, letters are not in contiguous code points (alphabetical characters are not in sequence), making string operations more complex.

Sources: [binary/README.md:25](). [binary/charsets/EBCDIC.png]().

## APL (A Programming Language) Character Set

APL uses a specialized character set based on EBCDIC Code Page 293, developed in 1966. It includes numerous mathematical and special symbols required for the APL programming language.

```mermaid
graph LR
    subgraph "APL Character Set"
        Standard["Standard Characters"]
        Math["Mathematical Operators"]
        Special["Special APL Symbols"]
    end

    EBCDIC["EBCDIC Base"] --> Standard
    Standard --> Math
    Math --> Special
```

The APL character set is notable for its rich set of mathematical symbols that enable concise expression of complex operations in the APL programming language.

Sources: [binary/README.md:27](). [binary/charsets/apl0293.png]().

## PETSCII (PET Standard Code of Information Interchange)

PETSCII was created by Commodore for their PET (Personal Electronic Transactor) computers in 1977 and later used in the Commodore 64 and other systems. It's an adaptation of ASCII with modifications to support graphics characters.

```mermaid
graph LR
    subgraph "PETSCII Features"
        ASCII_Base["ASCII Base Characters"]
        Graphics["Graphics Characters"]
        Control["Control Codes"]
        Reversed["Reversed Characters"]
    end

    ASCII_Base --> Graphics
    ASCII_Base --> Control
    ASCII_Base --> Reversed
```

PETSCII is notable for:
- Block and line graphics characters for creating visual interfaces
- Screen control codes embedded in the character set
- Reversed (inverse) versions of standard characters
- Different upper/lowercase character handling than standard ASCII

Sources: [binary/README.md:29](). [binary/charsets/PETSCII.png]().

## Character Set Evolution and Relationships

The following diagram illustrates the chronological development and relationships between the character encodings covered in this document:

```mermaid
graph TB
    subgraph "Character Set Timeline"
        EBCDIC1964["EBCDIC (1964)"]
        APL1966["APL CodePage 293 (1966)"]
        ASCII1967["ASCII (1967)"]
        PETSCII1977["PETSCII (1977)"]
        CP1980s["IBM Code Pages (1980s)"]
        Windows1990s["Windows Code Pages (1990s)"]
    end

    EBCDIC1964 -->|"Influenced"| APL1966
    EBCDIC1964 -.->|"Competed with"| ASCII1967
    ASCII1967 -->|"Extended to"| CP1980s
    ASCII1967 -->|"Adapted for"| PETSCII1977
    CP1980s -->|"Evolved into"| Windows1990s
```

This timeline shows how these character encoding standards evolved from the 1960s through the 1990s, forming the foundation for text representation in computing before Unicode became the dominant standard.

Sources: [binary/README.md:14-30](). [binary/README.html:33-50]().

## Character Set Migration Path to Modern Unicode

```mermaid
graph LR
    subgraph "Legacy Character Sets"
        ASCII["ASCII"]
        EBCDIC["EBCDIC"]
        CP["Code Pages"]
        PETSCII["PETSCII"]
    end

    subgraph "Modern Standards"
        Latin1["ISO 8859-1 (Latin-1)"]
        UTF8["UTF-8"]
        UTF16["UTF-16"]
        Unicode["Unicode"]
    end

    ASCII -->|"Extended to"| Latin1
    Latin1 -->|"Incorporated into"| Unicode
    ASCII -->|"Compatible with"| UTF8
    EBCDIC -->|"Mapping tables to"| Unicode
    CP -->|"Mapped to"| Unicode
    PETSCII -->|"Mapped to"| Unicode
    Unicode -->|"Encoded as"| UTF8
    Unicode -->|"Encoded as"| UTF16
```

This diagram illustrates how legacy character sets relate to modern Unicode standards, showing the migration path from single-byte encodings to the comprehensive Unicode character set.

Sources: [binary/README.md:14-30](). [binary/pics.md:19-37]().

## Practical Implications

Understanding these character sets remains important for:

1. Working with legacy systems and data
2. Binary file format analysis and reverse engineering
3. Character conversion between different systems
4. Internationalization and localization of software
5. Understanding the historical development of computing standards

The visual representations in the repository help clarify the structure and differences between these encoding systems, providing valuable reference material for developers and researchers working with binary data.

Sources: [binary/README.md:14-30](). [binary/pics.md:19-37]().

---

# Page: Unusual File Formats and Polyglots

# Unusual File Formats and Polyglots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binary/weird/README.html](binary/weird/README.html)
- [binary/weird/README.md](binary/weird/README.md)
- [binary/weird/janus-archives.pdf](binary/weird/janus-archives.pdf)
- [binary/weird/janus-commbr.pdf](binary/weird/janus-commbr.pdf)
- [binary/weird/janus-complete.pdf](binary/weird/janus-complete.pdf)
- [binary/weird/janus-elf.pdf](binary/weird/janus-elf.pdf)
- [binary/weird/janus-gmb.pdf](binary/weird/janus-gmb.pdf)
- [binary/weird/janus-map.png](binary/weird/janus-map.png)
- [binary/weird/janus-prg.pdf](binary/weird/janus-prg.pdf)
- [binary/weird/pileup.pdf](binary/weird/pileup.pdf)
- [binary/weird/shattered.pdf](binary/weird/shattered.pdf)

</details>



## Purpose and Scope

This page documents the exploration of unusual file formats and polyglots in the corkami/pics repository. It covers files that challenge traditional format boundaries through techniques like hash collisions, format polyglots, and signature spoofing. These files serve educational purposes by demonstrating format specification quirks, security implications, and creative binary manipulation techniques.

For information about standard binary formats like PE, ELF, and others, see [Binary File Formats](#2).

Sources: [binary/weird/README.md:1-25]()

## What are Polyglots?

In the context of file formats, a polyglot is a single file that conforms to multiple file format specifications simultaneously. Unlike format converters that transform one format to another, a polyglot file is valid when interpreted as any of its target formats without modification. This is achieved by carefully crafting the file's binary structure to satisfy the header, metadata, and content requirements of multiple formats.

### Polyglot Mechanism

```mermaid
flowchart TD
    subgraph "Polyglot File Structure"
        FormatA["Format A Header/Metadata"]
        FormatB["Format B Header/Metadata"]
        SharedData["Shared or Overlapping Data"]
        FormatAExt["Format A-specific Data"]
        FormatBExt["Format B-specific Data"]
    end

    Reader1["Format A Reader/Interpreter"] -->|"Reads as"| FormatA
    Reader2["Format B Reader/Interpreter"] -->|"Reads as"| FormatB
    
    FormatA --> SharedData
    FormatB --> SharedData
    SharedData --> FormatAExt
    SharedData --> FormatBExt
    
    FormatAExt --> AOut["Valid Format A Output"]
    FormatBExt --> BOut["Valid Format B Output"]
```

The key techniques used in polyglot creation include:

- **Header overlap**: Placing headers so they don't interfere with each other
- **Offset manipulation**: Using format-specific offsets to point to appropriate data sections
- **Comment/metadata exploitation**: Using comment/metadata fields to embed other formats
- **Parser behavior exploitation**: Using knowledge of how parsers ignore certain data

Sources: [binary/weird/README.md:3-7]()

## Types of Unusual Files

The repository documents several categories of unusual files:

```mermaid
flowchart TD
    UnusualFiles["Unusual File Formats"]
    UnusualFiles --> HashCollisions["Hash Collisions"]
    UnusualFiles --> Polyglots["Format Polyglots"]
    UnusualFiles --> MockHeaders["Mock Headers"]
    
    HashCollisions --> SHA1["SHA-1 Collisions<br>(Shattered)"]
    HashCollisions --> MD5["MD5 Collisions<br>(Pile-Up)"]
    
    Polyglots --> Binary["Binary Executable<br>Polyglots"]
    Polyglots --> Archive["Archive Polyglots"]
    Polyglots --> Multi["Multi-Format<br>Polyglots"]
    
    Binary --> UniDoom["Universal Doom<br>(DOS+PE)"]
    Binary --> Janus["Janus<br>(COM/MBR/PRG/Multiboot/RAR/ZIP/ELF)"]
    
    Archive --> PNGZip["PNG-ZIP Twist"]
    
    Multi --> PileUp["Pile-Up<br>(PE/PNG/PDF/MP4)"]
    
    MockHeaders --> PolyMock["PolyMock Header"]
```

Sources: [binary/weird/README.md:3-7]()

### Documented Unusual Files

| File Name | Type | Description | Formats |
|-----------|------|-------------|---------|
| Shattered | Hash Collision | Identical prefix SHA1 collision | PDF(JPG) |
| Pile-Up | Multi-Collision | Chosen prefix MD5 multi-collision | PE/PNG/PDF/MP4 |
| Universal Doom | Polyglot | Functional executable polyglot | DOS (DOS4/GW) and PE |
| PolyMock Header | Mock Signatures | File with many format signatures | Multiple mock signatures |
| PNG Zip twist | Archive Polyglot | Polyglot sharing deflate data | ZIP/PNG |
| Janus | Multi-Format Polyglot | 512 bytes polyglot | COM/MBR/PRG/Multiboot/RAR/ZIP/ELF |

Sources: [binary/weird/README.md:3-7]()

## Hash Collision Examples

### Shattered (SHA-1 Collision)

Shattered is a practical demonstration of a SHA-1 collision. It consists of two different PDF files that contain different JPG images but produce identical SHA-1 hash values. This work, published at shattered.io, proved that SHA-1 was no longer secure for digital signatures or file integrity verification.

### Pile-Up (MD5 Multi-Collision)

Pile-Up is a more complex example that demonstrates a chosen-prefix MD5 collision across four different file formats. The same file can be interpreted as a valid:
- Windows Portable Executable (PE)
- PNG image
- PDF document
- MP4 video file

This file was featured in the publication PoC||GTFO issue 0x19 and demonstrates the profound insecurity of MD5 for integrity verification.

Sources: [binary/weird/README.md:3-4]()

## Binary Polyglot Examples

### Universal Doom

Universal Doom, created by Robert Xiao, is a polyglot file that functions as both a DOS executable (using DOS4/GW extender) and a Windows Portable Executable (PE). This means the same binary file can run both in MS-DOS environments and modern Windows systems without modification.

```mermaid
flowchart LR
    subgraph "Universal Doom Structure"
        DOSHeader["DOS MZ Header<br>(Common to PE files)"]
        DOSStub["DOS Executable Code<br>(Runs in DOS)"]
        PEHeader["PE Header<br>(Ignored in DOS)"]
        PECode["PE Code/Data<br>(Windows Code)"]
    end
    
    DOSEnv["DOS Environment"] -->|"Executes"| DOSHeader
    DOSHeader -->|"Jumps to"| DOSStub
    DOSStub -->|"Runs DOOM"| DOSOutput["Game running in DOS"]
    
    WinEnv["Windows Environment"] -->|"Executes"| DOSHeader
    DOSHeader -->|"Points to"| PEHeader
    PEHeader -->|"Loads"| PECode
    PECode -->|"Runs DOOM"| WinOutput["Game running in Windows"]
```

Sources: [binary/weird/README.md:5]()

### PNG-ZIP Twist

The PNG-ZIP twist polyglot, created by Gynvael Coldwind, is particularly clever as it not only functions as both a valid PNG image and ZIP archive but actually shares the deflate-compressed data between the two formats. This means the same compressed data blocks are interpreted as image pixel data by PNG viewers and as file contents by ZIP extractors.

Sources: [binary/weird/README.md:7]()

## Mock Headers: PolyMock

The PolyMock header is a file containing multiple file format signatures designed to confuse or test file format detection tools. Unlike true polyglots that are fully functional in multiple formats, this file focuses on including just enough signature data to be recognized as many different formats by file identification utilities.

Sources: [binary/weird/README.md:6]()

## Janus: A Comprehensive Polyglot

Janus, created by xcellerator, represents the pinnacle of polyglot complexity in the collection. This remarkably compact 512-byte file is simultaneously valid as seven different file types:

```mermaid
flowchart TD
    subgraph "Janus - The 512-byte Polyglot"
        JanusFile["Janus Binary (512 bytes)"]
    end
    
    JanusFile -->|"Interpreted as"| COM["COM<br>(DOS Command)"]
    JanusFile -->|"Interpreted as"| MBR["MBR<br>(Master Boot Record)"]
    JanusFile -->|"Interpreted as"| PRG["PRG<br>(Commodore 64 Program)"]
    JanusFile -->|"Interpreted as"| GMB["GNU Multiboot2"]
    JanusFile -->|"Interpreted as"| RAR["RAR Archive"]
    JanusFile -->|"Interpreted as"| ZIP["ZIP Archive"]
    JanusFile -->|"Interpreted as"| ELF["ELF<br>(Executable and Linkable Format)"]
    
    COM -->|"Runs on"| DOSSystem["DOS Systems"]
    MBR -->|"Boots"| PCSystem["PC BIOS"]
    PRG -->|"Runs on"| C64["Commodore 64"]
    GMB -->|"Boots"| Multiboot["Multiboot Systems"]
    RAR -->|"Extracts with"| RARApp["RAR Extractors"]
    ZIP -->|"Extracts with"| ZIPApp["ZIP Extractors"]
    ELF -->|"Runs on"| Linux["Linux/Unix Systems"]
```

### Janus File Structure Analysis

The Janus polyglot achieves compatibility with seven different formats through careful byte-level structure design. The repository includes detailed visualizations of how this works:

1. **Complete dissection**: Shows the entire binary structure and how it satisfies all format requirements
2. **Format-specific analyses**:
   - GNU Multiboot2 interpretation
   - RAR/ZIP archive structures
   - Commodore 64 PRG format
   - DOS Command (COM) and Master Boot Record (MBR) layout
   - ELF format analysis

Sources: [binary/weird/README.md:9-24](), [binary/weird/janus-map.png:1-284](), [binary/weird/janus-archives.pdf:1-40](), [binary/weird/janus-prg.pdf:1-38](), [binary/weird/janus-elf.pdf:1-39](), [binary/weird/janus-commbr.pdf:1-38](), [binary/weird/janus-gmb.pdf:1-38](), [binary/weird/janus-complete.pdf:1-38]()

### Janus Format Overview

| Format | Description | Key Compatibility Mechanism |
|--------|-------------|------------------------------|
| COM | DOS Command file | Begins with executable code that works in DOS |
| MBR | Master Boot Record | Contains valid boot code and partition table signature |
| PRG | Commodore 64 Program | Contains valid C64 load address and program code |
| GNU Multiboot2 | Boot loader format | Contains valid multiboot header and flags |
| RAR | Archive format | Contains minimal but valid RAR file header |
| ZIP | Archive format | Contains minimal but valid ZIP file structure |
| ELF | Linux/Unix executable | Contains valid ELF header and program segments |

Sources: [binary/weird/README.md:18-23]()

## Technical Implementation Techniques

Creating unusual file formats and polyglots requires an intimate understanding of file format specifications. Common techniques include:

1. **Format header alignment**: Placing headers strategically so they don't interfere with each other
2. **Dual-purpose data**: Creating data sections that serve valid purposes in multiple formats
3. **Exploiting parser leniency**: Using the forgiving nature of some format parsers
4. **Entry point manipulation**: Setting appropriate entry points for executable formats
5. **Metadata/comment exploitation**: Using metadata or comment fields to embed other formats
6. **Magic number management**: Ensuring all required format magic numbers are present

### Example: RAR/ZIP Portion of Janus

The RAR/ZIP portion of Janus demonstrates careful format specification exploitation. The file contains minimal but valid structures for both archive formats, with signature placement that allows both formats to recognize the file. This is achieved through:

- Careful placement of RAR signature (`Rar!`) and ZIP end-of-central-directory record
- Shared file content areas that satisfy both formats
- Strategic placement of essential header fields like version numbers and flags

Sources: [binary/weird/janus-archives.pdf:1-40]()

## Security and Educational Implications

These unusual file formats have important implications in several areas:

### Security Considerations

1. **Hash collisions**: The Shattered and Pile-Up examples demonstrate how cryptographic weaknesses can be exploited, potentially allowing attackers to substitute malicious content while maintaining the same hash value.

2. **Content smuggling**: Format polyglots can be used to bypass content filters or security scanners that only check for one format type.

3. **Signature detection challenges**: Files like PolyMock demonstrate how signature-based detection can be confused or bypassed.

### Educational Value

1. **Format specification understanding**: These examples provide deep insights into file format specifications and their implementation nuances.

2. **Parser behavior exploration**: They demonstrate how different software interprets file formats, including leniency and assumptions in parsing.

3. **Binary manipulation skills**: Creating such files requires and teaches advanced binary manipulation techniques.

Sources: [binary/weird/README.md:1-25]()

## Conclusion

Unusual file formats and polyglots represent the creative exploitation of file format specifications. The examples in the corkami/pics repository demonstrate various techniques for creating files that break traditional format boundaries, whether through hash collisions, format polyglots, or signature spoofing.

The Janus polyglot stands as a particularly impressive demonstration, showing how careful binary crafting can create a single file that functions across seven entirely different computing platforms and formats in just 512 bytes.

These examples serve both as security research demonstrating potential attack vectors and as educational resources for understanding the intricacies of file formats and binary data structures.

Sources: [binary/weird/README.md:1-25](), [binary/weird/janus-map.png:1-284]()

---

# Page: Visual Resources

# Visual Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary/JPG.png](binary/JPG.png)
- [binary/wad.png](binary/wad.png)
- [binary/wad_structure.png](binary/wad_structure.png)
- [binary/y4m_mono.png](binary/y4m_mono.png)
- [binary/y4m_yuv.png](binary/y4m_yuv.png)
- [outline/README.md](outline/README.md)
- [posters/README.md](posters/README.md)
- [tracing/README.md](tracing/README.md)
- [tracing/mk8.pdf](tracing/mk8.pdf)
- [tracing/mk8.png](tracing/mk8.png)
- [tracing/sonic.pdf](tracing/sonic.pdf)
- [tracing/sonic.png](tracing/sonic.png)

</details>



This page provides an overview of the visual resources available in the corkami/pics repository beyond the binary file format documentation. While the [Binary File Formats](#2) section focuses on technical illustrations of file formats and encodings, the visual resources covered here include artistic and educational materials such as posters, tracings, and outlines that complement the technical content.

## Overview

The visual resources are organized into three main collections, each with distinct purposes and styles:

**Diagram: Visual Resources Organization**
```mermaid
graph TD
    VR["Visual Resources"] --> P["Posters Collection<br>25+ posters"]
    VR --> T["Tracings Collection<br>59+ tracings"]
    VR --> O["Outlines Collection<br>9+ outlines"]
    
    P --> P1["General Posters"]
    P --> P2["Threat Scenarios"]
    P --> P3["Peace Flag Localization"]
    P --> P4["Comics"]
    
    T --> T1["General Tracings"]
    T --> T2["Memes"]
    T --> T3["Floppy Disk Warnings"]
    T --> T4["Video Game References"]
    
    O --> O1["Atari Hardware"]
    O --> O2["Nintendo Hardware"]
    O --> O3["Gaming Peripherals"]
```

Sources: `README.md`, `posters/README.md`, `tracing/README.md`, `outline/README.md`

## Posters Collection

The posters collection includes a variety of educational and artistic posters covering technical topics, security concepts, and cultural references. As of the last update (2017-10-30), there are 25+ posters in this collection.

**Diagram: Posters Collection Structure**
```mermaid
graph LR
    P["Posters"] --> G["General<br>Technical illustrations"]
    P --> T["Threat Scenarios<br>Classic/Bio/Cyber styles"]
    P --> F["Peace Flag<br>Multiple languages"]
    P --> C["Comics<br>'Expectations and Reality'"]
    
    G --> G1["Hardware<br>STM32F40xxx, NeoGeo"]
    G --> G2["Vulnerability<br>MS067OldVuln"]
    G --> G3["Memory Maps<br>MegaDrive"]
    G --> G4["Ciphers<br>NORX"]
    
    T --> TS1["Classic style"]
    T --> TS2["Bio style"]
    T --> TS3["Cyber/PCB style"]
    
    F --> FL1["Arabic"]
    F --> FL2["English"]
    F --> FL3["Farsi"]
    F --> FL4["French"]
    F --> FL5["German"]
```

### Types of Posters

1. **General Posters**: Technical illustrations of hardware specifications, memory maps, and security concepts. Examples include:
   - STM32F40xxx memory map
   - NeoGeo games
   - MS067 Vulnerability
   - NORX cipher
   - International Obfuscated C Code Contest (IOCCC)

2. **Threat Scenarios**: Three different stylistic approaches to presenting security threat models:
   - Classic style
   - Bio style
   - Cyber/PCB style

3. **Peace Flag Localization**: The word "peace" presented in multiple languages with consistent visual design:
   - Arabic
   - English
   - Farsi
   - French
   - German

4. **Comics**: Humorous illustrated materials including "Expectations and Reality"

Sources: `posters/README.md`

## Tracings Collection

The tracings collection represents the largest visual resource with approximately 59 traced images (as of 2022-11-28) organized into several categories.

**Diagram: Tracings Collection Structure**
```mermaid
graph TD
    T["Tracings<br>59+ items"] --> G["General Tracings"]
    T --> M["Memes"]
    T --> F["Floppy Disk Warnings"]
    T --> V["Video Game References"]
    T --> L["LaTeX"]
    
    G --> G1["Technical<br>RFC791, Internet Protocol"]
    G --> G2["Cultural<br>Laughing Man, Home Taping"]
    G --> G3["Corporate<br>Clippy, Employee Signs"]
    
    M --> M1["Keep Calm variants"]
    M --> M2["Sudo boo"]
    
    F --> F1["Crocodile"]
    F --> F2["Back pocket"]
    F --> F3["Bird in cage"]
    F --> F4["Bottle"]
    F --> F5["Fire"]
    F --> F6["Others from Beagle Bros & Polarware"]
    
    V --> V1["Game titles<br>Sonic, Ocean, Gumball"]
    V --> V2["Game screenshots<br>Prince of Persia, Batman"]
    V --> V3["Game characters<br>MegaMan"]
```

### Types of Tracings

1. **General Tracings**: Diverse collection including:
   - Technical diagrams (RFC791 Internet Protocol)
   - Cultural references ("Home taping is killing music")
   - Movie references (Laughing Man from Ghost in the Shell)
   - Corporate imagery (Microsoft Clippy)
   - Informational signs ("Employees must wash hands")

2. **Memes**: Traced versions of popular internet memes:
   - "KEEP CALM and..." variants (segfault, calc, broken screen)
   - "Sudo boo!"

3. **Floppy Disk Warnings**: Vintage floppy disk warning icons and labels from Beagle Bros & Polarware:
   - Crocodile
   - Back pocket
   - Bird in cage
   - Bottle
   - Fire
   - Kite
   - Plane
   - Toilet
   - Turntable

4. **Video Game References**: Extensive collection of traced video game imagery:
   - Game titles (Sonic the Hedgehog, Ocean, Gumball)
   - Game logos (Mario Kart 8, Pier Solar)
   - Character illustrations (Mega Man)
   - Game screenshots (Prince of Persia, Batman)
   - Publisher logos (Game Genie)

5. **LaTeX**: Single traced ACLU advertisement formatted for LaTeX

Sources: `tracing/README.md`, `tracing/mk8.png`, `tracing/mk8.pdf`

## Outlines Collection

The outlines collection focuses on retro gaming hardware with simplified outline drawings of consoles, controllers, and peripherals. As of the last update (2016-11-29), there are 9 outlines in this collection.

**Diagram: Outlines Collection Structure**
```mermaid
graph LR
    O["Outlines<br>9 items"] --> A["Atari Hardware"]
    O --> N["Nintendo Hardware"]
    
    A --> A1["Atari 400"]
    A --> A2["Atari 800"]
    A --> A3["Atari CX30 paddle"]
    A --> A4["Atari CX40 joystick"]
    
    N --> N1["NES pad"]
    N --> N2["SNES pad"]
    N --> N3["Super GameBoy"]
    N --> N4["R.O.B."]
    N --> N5["Power Glove"]
```

### Types of Outlines

1. **Atari Hardware**:
   - Atari 400 computer
   - Atari 800 computer
   - Atari CX30 paddle controller
   - Atari CX40 joystick

2. **Nintendo Hardware**:
   - NES controller pad
   - SNES controller pad
   - Super GameBoy
   - R.O.B. (Robotic Operating Buddy)
   - Power Glove

Sources: `outline/README.md`

## File Formats and Usage

The visual resources are available in multiple formats to support different use cases:

| Format | Description | Primary Use Cases |
|--------|-------------|-------------------|
| SVG    | Vector drawings | Scaling, editing, integration |
| PNG    | Raster images | Web display, presentations |
| PDF    | Document format | Printing, document embedding |

These resources are designed for:
- Educational materials and presentations
- Research documentation
- Visual references for technical concepts
- Design inspiration for technical documentation

**Diagram: Resource Workflow and Usage**
```mermaid
graph LR
    Repo["corkami/pics<br>Repository"] --> F["File Formats"]
    F --> SVG["SVG<br>Vector Drawings"]
    F --> PNG["PNG<br>Raster Images"]
    F --> PDF["PDF<br>Print Documents"]
    
    SVG --> U1["Scaling/Editing"]
    PNG --> U2["Web/Presentations"]
    PDF --> U3["Print/Publishing"]
    
    U1 --> Usage["Resource Usage"]
    U2 --> Usage
    U3 --> Usage
    
    Usage --> UC1["Education"]
    Usage --> UC2["Documentation"]
    Usage --> UC3["Research"]
    Usage --> UC4["Design Reference"]
```

Sources: `README.md`, `binary/wad.png`, `binary/wad_structure.png`, `binary/y4m_mono.png`, `binary/y4m_yuv.png`

## Visual Styles and Design Principles

The visual resources follow consistent design principles across collections:

1. **Posters**: 
   - Clean, informative layouts
   - Technical precision
   - Multiple stylistic approaches for different subjects

2. **Tracings**:
   - Detailed line art
   - Faithful reproduction of source material
   - Emphasis on iconic visual elements

3. **Outlines**:
   - Simplified silhouettes
   - Clear, recognizable shapes
   - Focus on hardware form factors

The collections demonstrate how visual design can effectively communicate technical concepts, historical references, and cultural elements in computing.

Sources: `binary/JPG.png`, `posters/README.md`, `tracing/README.md`, `outline/README.md`

## Relationship to Binary File Documentation

While the [Binary File Formats](#2) section provides technical representations of file structures, the visual resources complement this with:

1. Cultural and historical context for technology
2. Artistic interpretations of technical concepts
3. Visual references to computing hardware and software
4. Educational materials in varied visual styles

**Diagram: Repository Content Relationship**
```mermaid
graph TD
    Root["corkami/pics Repository"] --> Binary["Binary File Formats<br>Technical Documentation"]
    Root --> Visual["Visual Resources<br>Artistic & Educational"]
    
    Binary --> B1["File Format Diagrams"]
    Binary --> B2["Character Encodings"]
    Binary --> B3["101 Educational Materials"]
    
    Visual --> V1["Posters<br>Technical & Cultural"]
    Visual --> V2["Tracings<br>Historical & Reference"]
    Visual --> V3["Outlines<br>Hardware Silhouettes"]
    
    B1 -.-> V1["Complementary<br>Relationship"]
    B3 -.-> V1
    B2 -.-> V2
```

Sources: `README.md`

The visual resources section provides valuable complementary material to the technical documentation in the repository, offering different perspectives and approaches to understanding computing concepts through visual means.

---

# Page: Posters Collection

# Posters Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary/JPG.png](binary/JPG.png)
- [binary/wad.png](binary/wad.png)
- [binary/wad_structure.png](binary/wad_structure.png)
- [binary/y4m_mono.png](binary/y4m_mono.png)
- [binary/y4m_yuv.png](binary/y4m_yuv.png)
- [outline/README.md](outline/README.md)
- [posters/README.md](posters/README.md)
- [posters/ThreatScenarios/bio.png](posters/ThreatScenarios/bio.png)
- [posters/ThreatScenarios/classic.png](posters/ThreatScenarios/classic.png)
- [posters/ThreatScenarios/cyber.png](posters/ThreatScenarios/cyber.png)
- [tracing/README.md](tracing/README.md)
- [tracing/mk8.pdf](tracing/mk8.pdf)
- [tracing/mk8.png](tracing/mk8.png)
- [tracing/sonic.pdf](tracing/sonic.pdf)
- [tracing/sonic.png](tracing/sonic.png)

</details>



The Posters Collection is a curated set of visual resources within the corkami/pics repository, featuring 25 posters (as of 2017-10-30) spanning technical, educational, and artistic themes. These posters complement the repository's focus on binary file formats and visualizations while providing both informative and creative content.

For information on traced artwork, see [Tracings Collection](#3.2). For outlines of retro gaming hardware, see [Outlines Collection](#3.3).

## Collection Organization

The posters are organized into several categories within the repository structure:

### Repository Structure Diagram

```mermaid
graph TD
    Root["corkami/pics Repository"] --> README["README.md (Main Index)"]
    Root --> Binary["binary/ (File Format Documentation)"]
    Root --> Posters["posters/ (Artistic Posters)"]
    Root --> Tracing["tracing/ (Traced Artwork)"]
    Root --> Outline["outline/ (Hardware Outlines)"]
    
    Posters --> PostersREADME["README.md (Posters Index)"]
    Posters --> GeneralPosters["General Posters (.pdf/.png files)"]
    Posters --> ThreatDir["ThreatScenarios/ (Security Themes)"]
    Posters --> PeaceFlagDir["PeaceFlag/ (Localized Versions)"]
    Posters --> ComicsDir["Comics/ (Visual Stories)"]
```

Sources: README.md, posters/README.md

## Poster Categories and Content

The collection covers a wide range of topics, from technical references to artistic works. Each category serves different purposes while maintaining the repository's focus on visualization and education.

### Content Categories Diagram

```mermaid
graph TD
    PostersCollection["Posters Collection"] --> Hardware["Hardware Reference"]
    PostersCollection --> Security["Security Topics"]
    PostersCollection --> Gaming["Gaming Systems"]
    PostersCollection --> Programming["Programming"]
    PostersCollection --> Visual["Visual Art & Optical Illusions"]
    PostersCollection --> Localization["Localized Messages"]
    PostersCollection --> Comics["Comic-Style Content"]
    
    Hardware --> STM32F["STM32F40xxx (Microcontroller)"]
    Hardware --> MegaDrive["megadrivemap (Sega Genesis)"]
    
    Security --> MS067["MS067OldVuln (Vulnerability)"]
    Security --> RosettaFlash["RosettaFlash (Security Exploit)"]
    Security --> HashTimeline["hashtimeline (Crypto History)"]
    Security --> ThreatScenarios["Threat Scenarios (3 styles)"]
    
    Gaming --> NeoGeo["NeoGeo (Arcade System)"]
    Gaming --> CPSx["CPSx (Capcom Play System)"]
    Gaming --> StarRaiders["Star Raiders (Game)"]
    
    Programming --> IOCCC["ioccc (Obfuscated Code Contest)"]
    Programming --> NORX["norx (Cipher)"]
    Programming --> Phyriodic["phyriodic (Table of Protocols)"]
    
    Visual --> Sugihara["sugihara (Ambiguous Cylinder)"]
    Visual --> Cyprus["Cyprus (Optical)"]
    
    Localization --> PeaceFlag["Peace Flag (5 languages)"]
    
    Comics --> ExpReal["Expectations and Reality"]
    Comics --> Facepalm["facepalm"]
```

Sources: posters/README.md

### General Posters

The general posters cover a diverse range of topics:

| Poster | Description | Formats |
|--------|-------------|---------|
| MS067OldVuln | MS08-067 vulnerability visualization | PDF, PNG |
| STM32F40xxx | STM32F40xxx microcontroller memory map | PDF, PNG |
| NeoGeo | Neo-Geo gaming system reference | PNG |
| RosettaFlash | Michele Spagnuolo's Rosetta Flash exploit | PDF, PNG |
| hashtimeline | Ryan Sleevi's history of hash functions | PDF, PNG |
| norx | The NORX cipher visualization | PDF, PNG |
| phyriodic | A PHYriodic table (network protocols) | PDF, PNG |
| ioccc | International Obfuscated C Code Contest | PDF, PNG |
| sugihara | Ambiguous cylinder optical illusion | PDF, PNG |
| Cyprus | Amazing Cyprus visual illusion | PDF, PNG |
| CPSx | Capcom Play System games | PNG |
| megadrivemap | Sega Mega Drive/Genesis memory map | PDF, PNG |
| StarRaiders | Star Raiders game reference | PDF, PNG |

Sources: posters/README.md

### Specialized Categories

#### Threat Scenarios

The Threat Scenarios directory contains security-themed posters in three different visual styles:

- **classic.pdf/.png** - Traditional presentation style
- **bio.pdf/.png** - Biological/organic theme
- **cyber.pdf/.png** - PCB/electronic circuit style

#### Peace Flag

The Peace Flag directory contains the same message in five different languages:

- **arabic.pdf/.png** - Arabic version
- **english.pdf/.png** - English version
- **farsi.pdf/.png** - Farsi (Persian) version
- **french.pdf/.png** - French version
- **german.pdf/.png** - German version

#### Comics

The Comics directory contains:

- **Expectations and Reality.pdf/.png** - A comic-style comparison between expectations and real-world experiences

Sources: posters/README.md

## File Formats and Usage

All posters are available in two primary formats:

### Poster File Format Diagram

```mermaid
graph LR
    PosterFile["Poster File"] -->|"Vector Format"| PDF["file.pdf"]
    PosterFile -->|"Raster Format"| PNG["file.png"]
    
    PDF -->|"Used for"| Printing["High-Quality Printing"]
    PDF -->|"Provides"| Vector["Vector Scalability"]
    
    PNG -->|"Used for"| WebDisplay["Web Display"]
    PNG -->|"Included in"| README["README.md Previews"]
```

Sources: README.md, posters/README.md

## Significant Posters

Based on importance scores in the repository analysis, some notable posters include:

1. **Expectations and Reality** (Comics) - Highest importance score among posters (5.37)
2. **Peace Flag Localization** - Notable for its multi-language versions (4.80)
3. **Threat Scenarios** - Unique for presenting security concepts in three visual styles (2.59)

Sources: Repository analysis data

## Relationship to Other Collections

The Posters Collection is one of three visual resource collections in the repository:

| Collection | Description | Count | Last Updated |
|------------|-------------|-------|-------------|
| Posters | Informative and artistic poster designs | 25 | 2017-10-30 |
| Tracings | Traced artwork and diagrams | 59 | 2022-11-28 |
| Outlines | Outlines of retro gaming hardware | 9 | 2016-11-29 |

Together, these collections form the artistic content pillar of the repository, complementing the technical focus of the binary file format documentation.

Sources: README.md, tracing/README.md, outline/README.md

---

# Page: Comics Posters

# Comics Posters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [posters/Comics/Expectations and Reality.pdf](posters/Comics/Expectations and Reality.pdf)
- [posters/Comics/Expectations and Reality.png](posters/Comics/Expectations and Reality.png)

</details>



## Overview

This section documents the comic-style posters found in the corkami/pics repository, with a primary focus on the "Expectations and Reality" comic series. These visual resources illustrate technical concepts using comic-style imagery to contrast idealistic expectations with practical realities in computing and technology.

For information about other poster types in the repository, see [Peace Flag Posters](#3.1.2) or the general [Posters Collection](#3.1).

Sources: [posters/Comics/Expectations and Reality.pdf:1-266]()

## Expectations and Reality Comic

The "Expectations and Reality" comic is the primary resource in the Comics Posters collection. It presents various computing and technology scenarios in a side-by-side comparison format, showing idealized expectations next to actual realities. The comic uses simple illustrations and text to communicate complex technical concepts in an accessible manner.

The poster is formatted as a PDF document with a resolution of 1738.15 × 827.40 pixels, making it suitable for both digital display and physical printing. The font used in the comic is Aracne Regular, a clean typeface that maintains readability in the comic format.

```mermaid
graph TD
    subgraph "Expectations and Reality Comic Structure"
        Comic["Expectations and Reality Comic"] --> Layout["Side-by-Side Panel Layout"]
        Layout --> ExpectationPanels["Idealized Expectation Panels"]
        Layout --> RealityPanels["Practical Reality Panels"]
        Comic --> Format["PDF Format (1738×827 pixels)"]
        Comic --> Typography["Typography: Aracne Regular Font"]
    end
```

Sources: [posters/Comics/Expectations and Reality.pdf:76-78](), [posters/Comics/Expectations and Reality.pdf:211-217]()

## File Organization

The Comics Posters are organized within the repository's poster collection hierarchy. The following diagram illustrates how the Comics Posters fit into the repository's file structure:

```mermaid
graph TD
    Root["GitHub Repository: corkami/pics"] --> Posters["posters/"]
    Posters --> ComicsDir["Comics/"]
    Posters --> OtherPosters["Other Poster Categories/"]
    ComicsDir --> ExpectationsReality["Expectations and Reality.pdf"]
    
    subgraph "File Metadata"
        ExpectationsReality --> PDFVersion["PDF Version: 1.4"]
        ExpectationsReality --> MediaBox["Dimensions: 1738.15 × 827.40"]
        ExpectationsReality --> Resources["Resources: Font and Graphics"]
    end
```

Sources: [posters/Comics/Expectations and Reality.pdf:1-4](), [posters/Comics/Expectations and Reality.pdf:76-87]()

## Technical Implementation

The "Expectations and Reality" comic is implemented as a PDF document with specific technical characteristics:

| Attribute | Value |
|-----------|-------|
| File Format | PDF 1.4 |
| Dimensions | 1738.15 × 827.40 pixels |
| Primary Font | Aracne Regular |
| Font Encoding | WinAnsiEncoding |
| Content Encoding | FlateDecode compression |

The PDF structure uses standard PDF objects to define the content, with the primary content stream compressed using the FlateDecode filter for efficient storage and distribution.

```mermaid
graph LR
    subgraph "PDF Document Structure"
        Catalog["PDF Catalog (Object 14)"] --> Pages["Pages Collection (Object 1)"]
        Pages --> Page["Single Page (Object 2)"]
        Page --> Contents["Content Stream (Object 4)"]
        Page --> Resources["Resources (Object 3)"]
        Resources --> Font["Font Definition (Object 6)"]
        Font --> FontDescriptor["Font Descriptor (Object 11)"]
        FontDescriptor --> FontFile["Font File (Object 7)"]
    end
```

Sources: [posters/Comics/Expectations and Reality.pdf:3-93](), [posters/Comics/Expectations and Reality.pdf:220-240]()

## Relationship to Other Repository Content

The Comics Posters complement the technical documentation in the repository by providing visual explanations of complex concepts. They serve as educational materials that use humor and visual contrast to illustrate technical points.

```mermaid
graph TD
    subgraph "Repository Content Relationships"
        VisualResources["Visual Resources (Section 3)"] --> Posters["Posters Collection (3.1)"]
        Posters --> ComicsPosters["Comics Posters (3.1.1)"]
        Posters --> PeaceFlag["Peace Flag Posters (3.1.2)"]
        
        BinaryDocs["Binary File Formats (Section 2)"] -.Reference.-> ComicsPosters
        ComicsPosters -.Illustrates.-> Concepts["Technical Concepts"]
        Concepts --> ExpectationVsReality["Expectation vs. Reality in Technology"]
    end
```

Sources: [posters/Comics/Expectations and Reality.pdf:1-266]()

## Usage Guidelines

The Comics Posters are designed for educational purposes and can be used in various contexts:

1. **Technical Training** - Illustrating common misconceptions in technology
2. **Documentation Supplements** - Adding visual explanations to technical documentation
3. **Presentation Materials** - Including in slides or handouts for technical presentations

When using these posters, maintain the original aspect ratio to preserve readability, and ensure proper attribution to the corkami/pics repository.

Sources: [posters/Comics/Expectations and Reality.pdf:1-266]()

---

# Page: Peace Flag Posters

# Peace Flag Posters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [posters/PeaceFlag/arabic.pdf](posters/PeaceFlag/arabic.pdf)
- [posters/PeaceFlag/arabic.png](posters/PeaceFlag/arabic.png)
- [posters/PeaceFlag/arabic.svg](posters/PeaceFlag/arabic.svg)
- [posters/PeaceFlag/english.pdf](posters/PeaceFlag/english.pdf)
- [posters/PeaceFlag/english.png](posters/PeaceFlag/english.png)
- [posters/PeaceFlag/english.svg](posters/PeaceFlag/english.svg)
- [posters/PeaceFlag/farsi.pdf](posters/PeaceFlag/farsi.pdf)
- [posters/PeaceFlag/farsi.png](posters/PeaceFlag/farsi.png)
- [posters/PeaceFlag/farsi.svg](posters/PeaceFlag/farsi.svg)
- [posters/PeaceFlag/french.pdf](posters/PeaceFlag/french.pdf)

</details>



## Purpose and Scope

This document describes the Peace Flag localization project, a collection of peace symbol designs available in multiple languages within the corkami/pics repository. These posters maintain a consistent visual design while adapting text for different languages and writing systems. For information about other poster types, see [Comics Posters](#3.1.1) or the parent [Posters Collection](#3.1).

Sources: [posters/PeaceFlag/farsi.svg:1-49](), [posters/PeaceFlag/english.svg:1-59]()

## Overview

The Peace Flag Posters feature a minimalist peace symbol design on a white background. The symbol consists of a circle with the classic peace sign (circle with an inverted Y-shape inside). Each variant uses the same visual design with text in different languages.

### Available Formats and Languages

```mermaid
graph TD
    PF["Peace Flag Collection"] --> Formats
    PF --> Languages
    
    Formats --> SVG["SVG Format\n(Vector Graphics)"]
    Formats --> PNG["PNG Format\n(Raster Graphics)"]
    Formats --> PDF["PDF Format\n(Printable Document)"]
    
    Languages --> EN["English"]
    Languages --> FA["Farsi/Persian"]
    Languages --> AR["Arabic"]
    Languages --> FR["French"]
    
    EN --- SVG
    EN --- PNG
    
    FA --- SVG
    FA --- PNG
    FA --- PDF
    
    AR --- PNG
    AR --- PDF
    
    FR --- PDF
```

The Peace Flag design is available in multiple file formats across several languages:

| Language | SVG | PNG | PDF |
|----------|:---:|:---:|:---:|
| English  | ✓   | ✓   | -   |
| Farsi    | ✓   | ✓   | ✓   |
| Arabic   | -   | ✓   | ✓   |
| French   | -   | -   | ✓   |

Sources: [posters/PeaceFlag/farsi.svg:1](), [posters/PeaceFlag/farsi.png:1](). [posters/PeaceFlag/farsi.pdf:1](), [posters/PeaceFlag/english.svg:1](), [posters/PeaceFlag/english.png:1](), [posters/PeaceFlag/arabic.png:1](), [posters/PeaceFlag/arabic.pdf:1](), [posters/PeaceFlag/french.pdf:1]()

## Technical Details

### Dimensions and Structure

```mermaid
graph TD
    SVG["SVG Document (504×304)"] --> META["Metadata"]
    SVG --> LAYER["Main Layer\n(g element)"]
    
    LAYER --> BG["Background\n(white rectangle)"]
    LAYER --> PEACE["Peace Symbol"]
    LAYER --> TEXT["Language Text"]
    
    PEACE --> CIRCLE["Circle Element\n(r=106)"]
    PEACE --> PATHS["Path Elements\n(vertical + diagonal lines)"]
    
    BG --> RECT["Rectangle\n(width=500, height=300)"]
    
    TEXT --> FONT["Font Properties"]
    TEXT --> CONTENT["Language-specific\nText Content"]
```

All Peace Flag SVGs follow a consistent structure:

- **Canvas dimensions**: 504×304 pixels
- **Main elements**:
  - Background rectangle (width=500, height=300)
  - Peace symbol (circle with radius≈106 units plus internal paths)
  - Language-specific text
- **SVG namespaces**: Standard SVG, Dublin Core, Creative Commons, RDF

Sources: [posters/PeaceFlag/farsi.svg:2-48](). [posters/PeaceFlag/english.svg:2-58]()

### SVG Implementation Details

The SVG implementation consists of several key components:

1. **Document setup**:
   ```xml
   <svg xmlns="http://www.w3.org/2000/svg" width="504" height="304">
   ```

2. **Background layer**: A white rectangle that fills the canvas
   ```xml
   <rect width="500" height="300" fill="#ffffff" />
   ```

3. **Peace symbol**: Constructed from a circle and path elements
   ```xml
   <circle cx="125" cy="125" r="106" fill="#ffffff" stroke="#000000" />
   <path d="m 125,19 0,212 m 0,-106 -75,75 m 75,-75 75,75" />
   ```

4. **Text layer**: Contains language-specific text elements with positioning and font properties

In the English version, the peace symbol is represented using a circle with internal paths creating the classic peace sign. The Farsi version follows a similar structure but includes different text paths for the Farsi characters.

Sources: [posters/PeaceFlag/farsi.svg:26-48](). [posters/PeaceFlag/english.svg:26-58]()

### Peace Symbol Construction

The peace symbol consists of two main components:

1. **Outer circle**: 
   - Circle element with radius 106 units
   - Stroke style: black with width 21 units
   - Fill style: white

2. **Internal lines**:
   - Vertical line from top to bottom of circle
   - Two diagonal lines forming the inverted Y-shape
   - Same stroke style as the circle

The symbol is centered within the poster, with text elements positioned around it.

Sources: [posters/PeaceFlag/english.svg:44-58]()

### Language Text Implementation

Language text is implemented differently based on the writing system:

#### Farsi Implementation
The Farsi version uses a complex text path structure to render right-to-left text properly:

```xml
<g id="text4161" style="font-style:normal;font-variant:normal;font-weight:normal;
font-stretch:normal;font-size:53.77731705px;line-height:100%;
font-family:'Arabic Typesetting';-inkscape-font-specification:'Arabic Typesetting';
text-align:end;letter-spacing:0px;word-spacing:0px;text-anchor:end;
fill:#000000;fill-opacity:1;stroke:none">
```

The text paths are then specified as a series of SVG path elements that form the characters.

Sources: [posters/PeaceFlag/farsi.svg:54-128]() 

#### English Implementation
The English version uses standard SVG text elements positioned appropriately on the canvas:

```xml
<g id="text2987" style="font-style:normal;font-variant:normal;font-weight:normal;
font-stretch:normal;font-size:32px;line-height:170.00000477%;
font-family:'Amiri Quran';-inkscape-font-specification:'Amiri Quran';
text-align:end;letter-spacing:0px;word-spacing:0px;text-anchor:end;
fill:#ff00ff;fill-opacity:1;stroke:none">
```

Sources: [posters/PeaceFlag/english.svg:64-79]()

## File Format Conversion

```mermaid
graph LR
    SVG["SVG Source Files"] --> PNG["PNG Export\n(Raster Graphics)"]
    SVG --> PDF["PDF Export\n(Printable Document)"]
    
    SVG --> EDIT["Editing/Modifications"]
    PNG --> WEB["Web Display"]
    PDF --> PRINT["Printing"]
```

The different file formats serve specific purposes:

- **SVG files**: Source files for editing and modifications
- **PNG files**: Rasterized versions for web display
- **PDF files**: Optimized for printing

The conversion from SVG to PNG and PDF maintains the visual design while adapting it to the requirements of each format.

Sources: [posters/PeaceFlag/farsi.svg:1](). [posters/PeaceFlag/farsi.png:1](). [posters/PeaceFlag/farsi.pdf:1]()

## Usage Considerations

- **SVG files** provide maximum flexibility for modification and scaling
- **PNG files** are suitable for web display and situations requiring raster graphics
- **PDF files** are optimized for printing and distribution

Each language variant maintains the core peace symbol design while accommodating the specific characteristics of the language's writing system.

Sources: [posters/PeaceFlag/farsi.svg:1-49](). [posters/PeaceFlag/english.svg:1-59]()

---

# Page: Tracings Collection

# Tracings Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary/JPG.png](binary/JPG.png)
- [binary/wad.png](binary/wad.png)
- [binary/wad_structure.png](binary/wad_structure.png)
- [binary/y4m_mono.png](binary/y4m_mono.png)
- [binary/y4m_yuv.png](binary/y4m_yuv.png)
- [outline/README.md](outline/README.md)
- [posters/README.md](posters/README.md)
- [tracing/README.md](tracing/README.md)
- [tracing/clippy.pdf](tracing/clippy.pdf)
- [tracing/clippy.png](tracing/clippy.png)
- [tracing/clippy.svg](tracing/clippy.svg)
- [tracing/mk8.pdf](tracing/mk8.pdf)
- [tracing/mk8.png](tracing/mk8.png)
- [tracing/sonic.pdf](tracing/sonic.pdf)
- [tracing/sonic.png](tracing/sonic.png)

</details>



The Tracings Collection consists of 59 vector-based recreations of iconic images, logos, game graphics, and visual cultural references. These tracings serve as high-quality vector illustrations that preserve the distinctive features of the original images while allowing for scalable, clean reproductions. Unlike the [Posters Collection](#3.1) which features original compositions, or the [Outlines Collection](#3.3) which focuses on silhouettes, the Tracings Collection contains faithful vector recreations of existing visual works.

Sources: `README.md`, `tracing/README.md`

## Overview and Purpose

The Tracings Collection provides vector-based reconstructions of notable visual works, allowing for:

- Clean, scalable reproductions of iconic images
- Preservation of distinctive visual features
- Vector-based formats (.svg, .pdf) for editing and scaling
- Pixel-perfect exports (.png) for direct use

Each tracing is available in multiple formats (typically PDF, PNG, and in some cases SVG) to support different use cases, from high-quality printing to web display.

### Collection Organization

```mermaid
graph TD
    subgraph "Tracings Collection"
        Main["Main Tracings"] --> Gaming["Gaming Graphics"]
        Main --> Cultural["Cultural References"]
        Main --> Tech["Technical Diagrams"]
        Main --> Logos["Iconic Logos"]
        
        Special["Special Categories"] --> Memes["Meme Tracings"]
        Special --> Floppy["Floppy Disk Warnings"]
        Special --> Other["Other Categories"]
    end
    
    Gaming --> Retro["Retro Games<br>(Mega Man, Sonic, etc.)"]
    Gaming --> Modern["Modern Games<br>(Mario Kart 8, etc.)"]
    
    Cultural --> Movies["Movie References"]
    Cultural --> Music["Music Industry"]
    
    Tech --> RFC["RFC 791<br>Internet Protocol"]
    
    Logos --> Software["Software Mascots<br>(Clippy, etc.)"]
    Logos --> Brand["Brand Identities"]
    
    Memes --> Keep["KEEP CALM Series"]
    Memes --> Sudo["Sudo Boo"]
    
    Floppy --> BeagleBros["Beagle Bros Warnings"]
    Floppy --> Polarware["Polarware Warnings"]
```

Sources: `tracing/README.md`

## File Organization and Formats

The collection maintains a consistent structure with each tracing available in multiple file formats:

```mermaid
graph LR
    subgraph "File Organization"
        TraceFile["Tracing Name<br>(e.g., clippy)"] --> PDF["filename.pdf<br>Vector Format"]
        TraceFile --> PNG["filename.png<br>Raster Format"]
        TraceFile --> SVG["filename.svg<br>Source Vector<br>(for selected tracings)"]
    end
    
    subgraph "Directory Structure"
        Root["tracing/"] --> MainFiles["Main Tracings<br>(*.pdf, *.png, *.svg)"]
        Root --> MemeDir["meme/<br>Meme Tracings"]
        Root --> FloppyDir["floppy/<br>Floppy Disk Warnings"]
    end
```

Sources: `tracing/README.md`, `tracing/clippy.svg`, `tracing/clippy.pdf`, `tracing/clippy.png`, `tracing/mk8.pdf`, `tracing/mk8.png`

## Content Categories

The Tracings Collection is organized into several thematic categories:

### Main Tracings

The main tracings include a diverse range of cultural, technical, and gaming references:

1. **Technical Diagrams**:
   - RFC 791 Internet Protocol Datagram
   - Standard Japanese spray toilets pictograms

2. **Cultural References**:
   - "Home taping is killing music" logo
   - Laughing Man (Ghost in the Shell)
   - Gracie Films' "shhh" logo
   - "Old man yells at..." meme template
   - "Employees must wash hands" sign

3. **Software & Technology References**:
   - Clippy (Microsoft Office Assistant)
   - "Make Cyber Great Again" (MCGA)
   - Y2K warning ("Remember - Turn off your computer before midnight on 12/31/1999")
   - "Reverse Engineer" emblem

4. **Gaming-Related Tracings**:
   - Numerous classic video games including:
     - Mega Man
     - Sonic the Hedgehog
     - Ocean software logo
     - Gumball
     - Xevious
     - Wings of Fury
     - Prince of Persia
     - Skate or Die
     - Mario Kart 8
     - Game Genie

### Special Categories

#### Meme Tracings

Located in the `meme/` subdirectory:
- "KEEP CALM and..." variations (including segfault, calc, broken screen)
- "Sudo boo!" Halloween reference

#### Floppy Disk Warnings

Located in the `floppy/` subdirectory:
- Various pictographic warnings from Beagle Bros and Polarware showing things not to do with floppy disks
- Includes illustrations of crocodiles, back pockets, birds in cages, bottles, fire, kites, planes, toilets, and turntables

#### LaTeX

- An ACLU advertisement recreated in LaTeX

Sources: `tracing/README.md`

## File Format Details

Each tracing in the collection is available in multiple file formats to serve different use cases:

| Format | Purpose | Features |
|--------|---------|----------|
| PDF | Primary vector format | Preserves vector quality, suitable for printing |
| PNG | Raster image format | Ready for web or application use |
| SVG | Source vector format | Available for some tracings, editable in vector software |

The typical workflow for using these tracings involves:
1. Selecting the appropriate tracing
2. Choosing the file format based on intended use
3. Incorporating into the desired project

Sources: `tracing/clippy.svg`, `tracing/clippy.pdf`, `tracing/clippy.png`, `tracing/mk8.pdf`, `tracing/mk8.png`

## Relationship to Other Collections

The Tracings Collection is one of three major visual resource collections in the repository:

```mermaid
graph TD
    Root["corkami/pics Repository"] --> Binary["Binary File<br>Formats"]
    Root --> VisualRes["Visual Resources"]
    Root --> Specialized["Specialized<br>Resources"]
    
    VisualRes --> Posters["Posters Collection<br>(#3.1)<br>Original compositions"]
    VisualRes --> Tracings["Tracings Collection<br>(#3.2)<br>Vector recreations"]
    VisualRes --> Outlines["Outlines Collection<br>(#3.3)<br>Silhouettes"]
    
    Tracings --> Main["Main Tracings"]
    Tracings --> Memes["Meme Tracings"]
    Tracings --> Floppy["Floppy Disk<br>Warnings"]
    
    classDef current fill:#ddd,stroke:#333,stroke-width:2px;
    class Tracings current;
```

Sources: `README.md`, JSON table of contents from instructions

## Notable Examples

### Clippy (Microsoft Office Assistant)

A faithful vector recreation of Microsoft's iconic Office Assistant, available as:
- Vector PDF: `tracing/clippy.pdf`
- Raster PNG: `tracing/clippy.png`
- Source SVG: `tracing/clippy.svg`

### Mario Kart 8

A vector recreation of the Mario Kart 8 logo:
- Vector PDF: `tracing/mk8.pdf`
- Raster PNG: `tracing/mk8.png`

### RFC 791 (Internet Protocol Datagram)

A precise tracing of the Internet Protocol Datagram from RFC 791:
- Vector PDF: `tracing/rfc791.pdf`
- Raster PNG: `tracing/rfc791.png`

Sources: `tracing/README.md`, `tracing/clippy.svg`, `tracing/clippy.pdf`, `tracing/clippy.png`, `tracing/mk8.pdf`, `tracing/mk8.png`

## Implementation Details

The tracings are organized with a flat file structure in the main `tracing/` directory, with specialized subcategories in subdirectories:

```
tracing/
├── (main tracing files in PDF and PNG formats)
├── meme/
│   └── (meme-related tracings)
└── floppy/
    └── (floppy disk warning tracings)
```

Each tracing typically follows a consistent naming convention:
- Primary name matching the subject (e.g., `clippy`, `mk8`, `sonic`)
- File extension indicating format (`.pdf`, `.png`, `.svg`)

Sources: `tracing/README.md`, file organization in the repository

## Contribution and Growth

The Tracings Collection has grown to 59 tracings as of November 28, 2022, indicating ongoing additions to the collection. The variety of subjects suggests both curated additions and possibly community contributions covering diverse cultural, technical, and gaming references.

Sources: `README.md`

---

# Page: Outlines Collection

# Outlines Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary/JPG.png](binary/JPG.png)
- [binary/wad.png](binary/wad.png)
- [binary/wad_structure.png](binary/wad_structure.png)
- [binary/y4m_mono.png](binary/y4m_mono.png)
- [binary/y4m_yuv.png](binary/y4m_yuv.png)
- [outline/README.md](outline/README.md)
- [posters/README.md](posters/README.md)
- [tracing/README.md](tracing/README.md)
- [tracing/mk8.pdf](tracing/mk8.pdf)
- [tracing/mk8.png](tracing/mk8.png)
- [tracing/sonic.pdf](tracing/sonic.pdf)
- [tracing/sonic.png](tracing/sonic.png)

</details>



The Outlines Collection is a set of vector graphic artworks focusing on retro gaming hardware. This collection features minimalist line drawings (outlines) of classic gaming consoles, controllers, and accessories from the 1980s and early 1990s, primarily from Atari and Nintendo systems.

For information about other visual resources in the repository:
- For binary file format visualizations, see [Binary File Formats](#2)
- For poster-style graphics, see [Posters Collection](#3.1)
- For detailed tracings, see [Tracings Collection](#3.2)

Sources: outline/README.md, README.md

## Collection Overview

The collection consists of 9 outlines as of 2016-11-29, each provided in both vector (PDF) and bitmap (PNG) formats:

| Item | Description | Vector Format | Bitmap Preview |
|------|-------------|---------------|----------------|
| Atari 400 | Home computer (1979) | Atari400.pdf | Atari400.png |
| Atari 800 | Home computer (1979) | Atari800.pdf | Atari800.png |
| Atari CX30 | Paddle controller for Atari 2600 | AtariCX30.pdf | AtariCX30.png |
| Atari CX40 | Joystick controller for Atari 2600 | AtariCX40.pdf | AtariCX40.png |
| R.O.B. | Robotic Operating Buddy (NES, 1985) | rob.pdf | rob.png |
| Super Game Boy | SNES accessory for Game Boy games | SuperGameBoy.pdf | SuperGameBoy.png |
| NES Pad | Nintendo Entertainment System controller | NesPad.pdf | NesPad.png |
| SNES Pad | Super Nintendo Entertainment System controller | SnesPad.pdf | SnesPad.png |
| Power Glove | Motion controller for NES | PowerGlove.pdf | PowerGlove.png |

Sources: outline/README.md

## Repository Structure

The following diagram shows how the Outlines Collection fits within the overall repository structure:

```mermaid
graph TD
    Root["corkami/pics Repository"] --> Binary["binary/ (Binary File Formats)"]
    Root --> Posters["posters/ (Poster Collection)"]
    Root --> Tracings["tracing/ (Tracings Collection)"]
    Root --> Outlines["outline/ (Outlines Collection)"]
    
    Outlines --> PDFFiles["Vector PDF Files (*.pdf)"]
    Outlines --> PNGFiles["Bitmap PNG Previews (*.png)"]
    Outlines --> ReadmeFile["README.md (Documentation)"]
```

Sources: README.md, outline/README.md

## File Organization

The outline directory contains the following files, organized by platform:

```mermaid
graph TD
    OutlineDir["outline/ Directory"] --> ReadmeFile["README.md"]
    
    OutlineDir --> AtariGroup["Atari Systems"]
    OutlineDir --> NintendoGroup["Nintendo Systems"]
    
    AtariGroup --> AtariComputers["Computers"]
    AtariGroup --> AtariControllers["Controllers"]
    
    AtariComputers --> Atari400Files["Atari400.pdf/png"]
    AtariComputers --> Atari800Files["Atari800.pdf/png"]
    
    AtariControllers --> CX30Files["AtariCX30.pdf/png"]
    AtariControllers --> CX40Files["AtariCX40.pdf/png"]
    
    NintendoGroup --> NintendoAccessories["Accessories"]
    NintendoGroup --> NintendoControllers["Controllers"]
    
    NintendoAccessories --> ROBFiles["rob.pdf/png"]
    NintendoAccessories --> SGBFiles["SuperGameBoy.pdf/png"]
    NintendoAccessories --> PowerGloveFiles["PowerGlove.pdf/png"]
    
    NintendoControllers --> NESPadFiles["NesPad.pdf/png"]
    NintendoControllers --> SNESPadFiles["SnesPad.pdf/png"]
```

Sources: outline/README.md

## File Naming Conventions

The Outlines Collection follows specific naming patterns for different categories of hardware:

```mermaid
graph LR
    FileNaming["File Naming Convention"] --> NamingPatterns["Naming Patterns"]
    
    NamingPatterns --> AtariPattern["Atari{ModelNumber}"]
    NamingPatterns --> ControllerPattern["{Console}Pad"]
    NamingPatterns --> AccessoryPattern["{AccessoryName}"]
    
    AtariPattern --> AtariEx1["Example: Atari400.pdf"]
    AtariPattern --> AtariEx2["Example: AtariCX30.png"]
    
    ControllerPattern --> ControllerEx1["Example: NesPad.pdf"]
    ControllerPattern --> ControllerEx2["Example: SnesPad.png"]
    
    AccessoryPattern --> AccessoryEx1["Example: PowerGlove.pdf"]
    AccessoryPattern --> AccessoryEx2["Example: rob.png"]
    AccessoryPattern --> AccessoryEx3["Example: SuperGameBoy.pdf"]
```

Sources: outline/README.md

## File Format Details

Each outline is provided in two complementary formats:

1. **PDF Vector Format**
   - Scalable Vector Graphics encapsulated in PDF
   - Suitable for high-quality printing at any size
   - Contains only line art with no shading or coloring
   - Can be edited with vector graphics software (Illustrator, Inkscape)

2. **PNG Bitmap Format**
   - Bitmap preview for quick viewing and web usage
   - Fixed resolution images
   - Used in the README.md for preview purposes

Sources: outline/README.md

## Comparison with Other Visual Collections

The Outlines Collection has specific characteristics that distinguish it from other visual resources in the repository:

| Collection | Primary Focus | Style | Number of Items | Last Updated |
|------------|--------------|-------|-----------------|--------------|
| Outlines | Retro gaming hardware | Simple vector outlines | 9 | 2016-11-29 |
| Tracings | Various subjects (games, logos, memes) | Detailed tracings | 59 | 2022-11-28 |
| Posters | Technical and cultural subjects | Informative posters | 25 | 2017-10-30 |
| Binary | File formats and data structures | Technical diagrams | Various | Ongoing |

Sources: README.md, outline/README.md, tracing/README.md, posters/README.md

## Content Categories

The outlines can be categorized into three main groups:

```mermaid
graph TD
    Outlines["Outlines Collection"]
    
    Outlines --> AtariComputers["Atari Computers (2)"]
    Outlines --> AtariControllers["Atari Controllers (2)"]
    Outlines --> NintendoHardware["Nintendo Hardware (5)"]
    
    AtariComputers --> Atari400["Atari 400 (Atari400.pdf/png)"]
    AtariComputers --> Atari800["Atari 800 (Atari800.pdf/png)"]
    
    AtariControllers --> CX30["CX30 Paddle (AtariCX30.pdf/png)"]
    AtariControllers --> CX40["CX40 Joystick (AtariCX40.pdf/png)"]
    
    NintendoHardware --> ROB["R.O.B. (rob.pdf/png)"]
    NintendoHardware --> SGB["Super Game Boy (SuperGameBoy.pdf/png)"]
    NintendoHardware --> NESPad["NES Controller (NesPad.pdf/png)"]
    NintendoHardware --> SNESPad["SNES Controller (SnesPad.pdf/png)"]
    NintendoHardware --> PowerGlove["Power Glove (PowerGlove.pdf/png)"]
```

Sources: outline/README.md

## Usage Examples

The Outlines Collection serves several purposes:

1. **Visual References** - Clean representations of iconic gaming hardware
2. **Design Resources** - Simple vector shapes for incorporation into other graphics
3. **Educational Materials** - Visual aids for teaching about video game hardware history
4. **Documentation** - Visual elements for technical or historical documentation about retro gaming

The minimalist design makes these outlines particularly suitable for use as iconography or simplified visual representations where detailed imagery would be distracting or unnecessary.

Sources: outline/README.md, tracing/mk8.png

---

# Page: Specialized Resources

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