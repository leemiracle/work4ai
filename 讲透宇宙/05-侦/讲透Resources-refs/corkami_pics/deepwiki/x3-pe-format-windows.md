<!-- source: DeepWiki mcp.deepwiki.com · repo corkami/pics · extra page PE Format (Windows) · fetched 2026-11-16 -->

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

