<!-- source: DeepWiki mcp.deepwiki.com · repo corkami/pics · page 3 Visual Resources · fetched 2026-11-16 -->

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

